#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Runs inside an image: checks the program reader, the converter, the kinematics, the clock and the measurement."""
import json
import sys
import tempfile

import numpy as np

from measure import Path, follow, rotation, tool_tip
from program import STOP, Refused, read
from run import SETTINGS, linuxcnc

BENCH = "/bench/"
work = tempfile.mkdtemp()
passed = True

REFUSED = {
    "drilling cycle": ("G81 X1 Y1 Z-3 R1 F100", "line 3: G81"),
    "cutter compensation": ("G41 D1 G1 X1 F100", "line 3: G41"),
    "dwell in the cut": ("G1 X1 F100\nG4 P100\nX2", "line 4: G4"),
    "macro": ("#1=3\nG1 X#1 F100", "line 3: cannot read"),
    "M8 in the cut": ("G1 X1 F100\nM8\nX2", "line 4: M8"),
    "subprogram": ("M98 P1000", "line 3: M98"),
    "A axis": ("G1 X1 A3 F100", "line 3: the word A"),
    "arc": ("G2 X1 Y1 R1 F100", "line 3: G2"),
    "inch": ("G20\nG1 X1 F100", "line 3: G20"),
    "second work offset": ("G54 G1 X1 F100\nG55\nX2", "line 4: G55"),
    "block skip": ("/G1 X1 F100", "line 3: block skip"),
    "tool pointing below the table": ("G1 X1 I0 J1 K-0.5 F100", "line 3: the tool direction"),
    "feed missing": ("G1 X1", "line 3: G1 without F"),
}


def check(good, text):
    global passed
    passed = passed and bool(good)
    print("ok    " if good else "FAILED", text, flush=True)


def store(name, text):
    with open(work + "/" + name, "w") as f:
        f.write(text)
    return work + "/" + name


def piece(first, last):
    """header, first approach and end of the turbine blade program around its lines first to last"""
    with open(BENCH + "programs/turbine_blade.nc") as f:
        lines = f.read().split("\n")
    approach = next(n for n, s in enumerate(lines) if "G43.5" in s) + 2
    end = max(n for n, s in enumerate(lines) if s.endswith("G28 G91 Z0."))
    return "\n".join(lines[:approach] + lines[first - 1:last] + lines[end:])


def with_rotary_words(program):
    """the same moves written with B and C under G43.4"""
    out = ["G90 G54", "G43.4 H01"]
    out += ["G%d X%.9f Y%.9f Z%.9f B%.12f C%.12f F%.6f" % (b.g, *b.end, *b.bc1, b.feed) for b in program.blocks]
    return "\n".join(out + ["G49", "M30"])


def at_block_ends(path, joints, tool_length):
    """largest distance of the commanded joints X Y Z B C from the converted ones at the block ends"""
    first, _, s, _ = follow(path, tool_tip(joints, tool_length))
    q, s = joints[first:], np.maximum.accumulate(s)
    end, (b, c) = path.chord[:, 3:], path.bc[:, 2:].T
    wanted = np.column_stack([np.einsum("nji,nj->ni", rotation(b, c), end) + [0.0, 0.0, tool_length], b, c])
    off = np.zeros((len(wanted), 5))
    for n, w in enumerate(wanted):
        # the nearest point of the joints' way past this block end
        i, j = np.searchsorted(s, [path.s[n + 1] - 1.0, path.s[n + 1] + 1.0])
        near = np.asarray(q[max(0, i - 2):j + 2])
        a, d = near[:-1], np.diff(near, axis=0)
        l = (d * d).sum(axis=1)
        t = np.clip(((w - a) * d).sum(axis=1) / np.where(l > 0, l, 1.0), 0, 1)
        e = np.abs(a + d * t[:, None] - w)
        off[n] = e[e.max(axis=1).argmin()]
    return off.max(axis=0)


def run(program, machine, setting, real_time=False):
    return linuxcnc(program, machine, setting, tempfile.mkdtemp() + "/run", real_time)[0]


def difference(a, b):
    return float(np.abs(a - b).max()) if len(a) == len(b) else float("inf")


def main(image):
    with open(BENCH + "machine.json") as f:
        machine = json.load(f)
    pieces = {"first rows": piece(20, 600), "rows with links": piece(57115, 57500)}

    if image == "mainline":
        for name, (text, expected) in REFUSED.items():
            try:
                read(store("refused.nc", "G90\nG43.5 H1\n%s\nG49\nM30\n" % text), 0.1)
                said = "accepted"
            except Refused as e:
                said = str(e)
            check(said.startswith(expected), "refused, %s: %s" % (name, said))
        p = read(store("a.nc", pieces["first rows"]), 0.1)
        q = read(store("b.nc", with_rotary_words(p)), 0.1)
        far = max(np.abs(np.subtract(a.end + a.bc1, b.end + b.bc1)).max() for a, b in zip(p.blocks, q.blocks))
        check(len(p.blocks) == len(q.blocks) and far < 1e-8, "G43.4 with B C reads like G43.5 with I J K: %d blocks" % len(p.blocks))

    for setting in SETTINGS:
        if not setting.startswith(image):
            continue
        for name, text in pieces.items():
            p = read(store("stops.nc", text), STOP)
            off = at_block_ends(Path(p), run(p, machine, setting), machine["tool_length"])
            check(off.max() < 1e-3, "%s, %s, exact stop at the end of all %d blocks: joints off by at most X %.1e Y %.1e Z %.1e mm, B %.1e C %.1e degrees"
                  % (setting, name, len(p.blocks), *off))
        p = read(store("rounded.nc", pieces["first rows"]), 0.1, 0.5)
        once, again, real = (run(p, machine, setting, real_time) for real_time in (False, False, True))
        check(difference(once, again) == 0, "%s, second run: %d and %d cycles, joints differ by at most %g" % (setting, len(once), len(again), difference(once, again)))
        check(difference(once, real) == 0, "%s, real clock: %d and %d cycles, joints differ by at most %g" % (setting, len(once), len(real), difference(once, real)))
    return passed


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
