# SPDX-License-Identifier: GPL-2.0-or-later
"""Measures the axis commands of a run, one row X Y Z B C per control cycle, against the program they came from."""
import ctypes
import os
import subprocess
import tempfile

import numpy as np

from program import STOP

DEG = np.pi / 180.0
OVER = 1.001        # share of a limit from which it counts as exceeded, give or take the rounding of the measurement
CUT_FEED = 10000.0  # mm/min: a feed above it is a link between cuts, not a cut
SLICE = 200000      # rows worked on at once: a long trace does not fit into memory several times over


class Unmeasurable(Exception):
    pass


_library = None


def call(name, *arguments):
    """a function of follow.c, compiled at the first call"""
    global _library
    if _library is None:
        so = os.path.join(tempfile.mkdtemp(), "follow.so")
        source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "follow.c")
        subprocess.check_call(["gcc", "-O2", "-shared", "-fPIC", "-o", so, source, "-lm"])
        _library = ctypes.CDLL(so)
    kinds = {int: ctypes.c_long, float: ctypes.c_double, np.ndarray: lambda a: a.ctypes.data_as(ctypes.c_void_p)}
    getattr(_library, name)(*(kinds[type(a)](a) for a in arguments))


def rotation(b, c):
    """R = Rz(-C) Rw(-B), one matrix per row: machine coordinates to the work, see modules/benchkins.c"""
    wy, wz = -np.sqrt(0.5), np.sqrt(0.5)
    a = -b * DEG
    sb, cb = np.sin(a), np.cos(a)
    v = 1 - cb
    t = np.empty((len(b), 3, 3))
    t[:, 0, 0], t[:, 0, 1], t[:, 0, 2] = cb, -wz * sb, wy * sb
    t[:, 1, 0], t[:, 1, 1], t[:, 1, 2] = wz * sb, cb + wy * wy * v, wy * wz * v
    t[:, 2, 0], t[:, 2, 1], t[:, 2, 2] = -wy * sb, wy * wz * v, cb + wz * wz * v
    z = np.zeros_like(t)
    sc, cc = np.sin(c * DEG), np.cos(c * DEG)
    z[:, 0, 0], z[:, 0, 1], z[:, 1, 0], z[:, 1, 1], z[:, 2, 2] = cc, sc, -sc, cc, 1
    return z @ t


def tool_axis(b, c):
    """tool direction in the work, the third column of rotation()"""
    vx, vy, k = np.sqrt(0.5) * np.sin(b * DEG), -0.5 * (1 - np.cos(b * DEG)), 0.5 * (1 + np.cos(b * DEG))
    sc, cc = np.sin(c * DEG), np.cos(c * DEG)
    return np.stack([cc * vx + sc * vy, -sc * vx + cc * vy, k], axis=1)


def tool_tip(joints, tool_length):
    """tip X Y Z in the work"""
    tip = np.empty((len(joints), 3))
    for i in range(0, len(joints), SLICE):
        q = np.asarray(joints[i:i + SLICE])
        r = rotation(q[:, 3], q[:, 4])
        tip[i:i + SLICE] = np.einsum("nij,nj->ni", r, q[:, :3]) - tool_length * r[:, :, 2]
    return tip


class Path:
    """the programmed path, one straight chord per block"""

    def __init__(self, program):
        blocks = program.blocks
        self.chord = np.array([b.start + b.end for b in blocks])
        self.bc = np.array([b.bc0 + b.bc1 for b in blocks])
        self.length = np.linalg.norm(self.chord[:, 3:] - self.chord[:, :3], axis=1)
        self.s = np.concatenate([[0.0], np.cumsum(self.length)])  # arc length at the start of every block, and the end
        self.line = np.array([b.line for b in blocks])
        self.feed = np.array([b.feed if b.g else np.inf for b in blocks])  # mm/min, G0 without limit
        self.tolerance = 0.0 if program.tolerance == STOP else program.tolerance


def follow(path, tip):
    """first cycle of the run, at the end of the first block, and the trace followed from there:
    distance from the path, arc length and block of every cycle"""
    # the first approach to the first point: the path may come by there again later, and nearer
    away, found = np.linalg.norm(tip - path.chord[0, 3:], axis=1), None
    # LinuxCNC may round the corner after a rapid by more than G64 P: a start that does not lead to the end was a later pass
    for reach in (max(0.5, 5.0 * path.tolerance), 2.0, 5.0, 10.0):
        near = np.flatnonzero(away < reach)
        if len(near) == 0:
            continue
        first = int(near[0])
        while first + 1 < len(away) and away[first + 1] <= away[first]:
            first += 1
        t = tip[first:]
        d, s, which = np.empty(len(t)), np.empty(len(t)), np.empty(len(t), dtype=np.int64)
        call("follow", len(t), t, len(path.chord), path.chord, path.s, float(path.s[1]), 1.0, 6.0, d, s, which)
        found = first, d, s, which
        if s.max() >= path.s[-1] - 0.5:
            break
    if found is None:
        raise Unmeasurable("the trace does not pass the first point of the program (nearest %.3f mm)" % away.min())
    return found


def direction_error(path, joints, s, which, reach):
    """tool direction off the programmed one in degrees: at the nearest point, and the least within `reach` mm of it"""
    at, near = np.empty(len(s)), np.empty(len(s))
    for i in range(0, len(s), SLICE):
        k = slice(i, i + SLICE)
        axis = np.ascontiguousarray(tool_axis(joints[k, 3], joints[k, 4]))
        call("direction", len(axis), axis, s[k], which[k], path.bc, path.s, len(path.bc), reach, at[k], near[k])
    return at, near


def places(share, line):
    """every place over the limit: NC line of its peak, first cycle, cycles over, peak share; within 20 cycles it is one place"""
    i = np.flatnonzero(share > OVER)
    if len(i) == 0:
        return []
    groups = np.split(i, np.flatnonzero(np.diff(i) > 20) + 1)
    peaks = [g[int(share[g].argmax())] for g in groups]
    return [{"line": int(line[k]), "cycle": int(g[0]), "cycles_over": len(g), "share": float(share[k])} for g, k in zip(groups, peaks)]


def time_by_block(path, which, dt):
    """the time by kind of block: cut or link, with or without rotary motion, shorter or longer than 0.5 mm"""
    turn = np.abs(path.bc[:, 2:] - path.bc[:, :2]).max(axis=1) > 1e-6
    names, kind = [], []
    for link, t, short in zip(path.feed > CUT_FEED, turn, path.length < 0.5):
        name = ("link" if link else "cut") + (", B C turning" if t else "") + (", shorter than 0.5 mm" if short else ", 0.5 mm or longer")
        if name not in names:
            names.append(name)
        kind.append(names.index(name))
    kind = np.array(kind)
    time = np.bincount(kind[which], minlength=len(names)) * dt
    length, at_feed, k = np.diff(path.s)[1:], (np.diff(path.s) / (path.feed / 60.0))[1:], kind[1:]
    return {name: {"blocks": int((k == n).sum()), "path_mm": float(length[k == n].sum()),
                   "time_at_feed_s": float(at_feed[k == n].sum()), "time_s": float(time[n])} for n, name in enumerate(names)}


def measure(path, machine, joints, tip, followed):
    """the results; time and peaks count from the end of the first block, the approach, to the end of the last"""
    dt = machine["cycle_ms"] / 1000.0
    first, d, s, which = followed
    left = int(np.argmax(which > 0))  # the rounding between the approach and the next line belongs to the approach
    first, d, s, which = first + left, d[left:], s[left:], which[left:]
    if s.max() < path.s[-1] - 0.5:
        raise Unmeasurable("the trace ends before the path does: %.3f of %.3f mm" % (s.max(), path.s[-1]))
    n = int(np.argmax(s >= min(path.s[-1], s.max()) - 1e-6)) + 1
    d, s, which = d[:n], s[:n], which[:n]
    q, t = joints[first:first + n], tip[first:first + n]
    miss = np.empty(len(path.chord) - 1)
    call("points", len(miss), np.ascontiguousarray(path.chord[1:, 3:]), path.s[2:], n, t, s, 2.0, miss)
    at, near = direction_error(path, q, s, which, max(path.tolerance, 1e-3))
    # the path tolerance binds cutting moves; what is cut off between two rapids is told apart
    g1 = np.isfinite(path.feed)
    on, ends = g1[which], g1[1:]
    d_cut, miss_cut = np.where(on, d, 0.0), np.where(ends, miss, 0.0)
    line = path.line[which]
    axes = {}
    for i, h in enumerate("XYZBC"):
        x, axes[h] = q[:, i], {}
        for k in ("velocity", "acceleration", "jerk"):
            x = np.diff(x) / dt
            share = np.abs(x) / machine["axes"][h][k]
            over = np.flatnonzero(share > OVER)
            axes[h][k] = {"max": float(share.max()), "p999": float(np.quantile(share, 0.999)), "cycles_over": len(over),
                          "places_over": 1 + int(np.count_nonzero(np.diff(over) > 20)) if len(over) else 0}
            if k == "acceleration":
                axes[h][k]["places"] = places(share, line[1:-1])
    return {
        "time_s": n * dt, "cycles": n, "first_cycle": first, "path_mm": float(path.s[-1] - path.s[1]), "blocks": len(path.chord),
        "path_deviation_mm": {"max": float(d_cut.max()), "p999": float(np.quantile(d[on], 0.999)), "mean": float(d[on].mean()),
                              "line_of_max": int(line[d_cut.argmax()]), "max_in_rapids": float(d[~on].max()) if not on.all() else 0.0},
        "point_deviation_mm": {"max": float(miss_cut.max()), "p999": float(np.quantile(miss[ends], 0.999)),
                               "line_of_max": int(path.line[1:][miss_cut.argmax()])},
        "direction_deviation_deg": {"max": float(near.max()), "p999": float(np.quantile(near, 0.999)), "line_of_max": int(line[near.argmax()]),
                                    "max_at_nearest_point": float(at.max()), "p999_at_nearest_point": float(np.quantile(at, 0.999))},
        "tip_speed_max_mm_s": max(float(np.linalg.norm(np.diff(t[i:i + SLICE + 1], axis=0), axis=1).max()) for i in range(0, n - 1, SLICE)) / dt,
        "axes": axes,
        "time_by_block": time_by_block(path, which, dt),
    }
