# SPDX-License-Identifier: GPL-2.0-or-later
"""How even the speed is: slowdowns along the cut, and the speed difference between neighbouring passes.

Places are taken every 0.1 mm of the PROGRAMMED cut, each with the nearest place of another pass, so every run is
judged at the same places."""
import numpy as np
from scipy.spatial import cKDTree

from measure import CUT_FEED

STEP, NEIGHBOUR = 0.1, 0.7  # mm: between places, farthest neighbouring pass


def cut_places(path):
    """arc lengths of the places, and the blocks they are on"""
    s = np.arange(path.s[1] + STEP, path.s[-1] - STEP, STEP)
    which = np.clip(np.searchsorted(path.s, s, side="right") - 1, 0, len(path.chord) - 1)
    cut = path.feed[which] <= CUT_FEED
    return s[cut], which[cut]


def neighbours(path, s, which):
    """index pairs: a place and the nearest place of another pass; and the number of places looked at"""
    length = np.maximum(path.s[which + 1] - path.s[which], 1e-12)
    along = np.clip((s - path.s[which]) / length, 0.0, 1.0)[:, None]
    a, b = path.chord[which, :3], path.chord[which, 3:]
    point, direction = a + (b - a) * along, (b - a) / length[:, None]
    tree, n = cKDTree(point), len(point)
    looked, own, other = np.arange(0, n, max(1, n // 250000)), [], []
    for c in np.array_split(looked, max(1, len(looked) // 20000)):
        r, j = tree.query(point[c], k=64, distance_upper_bound=NEIGHBOUR)
        there = j < n
        j = np.where(there, j, 0)
        gap = point[j] - point[c][:, None, :]
        # another pass: well away along the path, parallel to it, straight beside, and not the same line cut again
        m = there & (np.abs(s[j] - s[c][:, None]) > 3.0) & (np.abs(np.einsum("ij,ikj->ik", direction[c], direction[j])) > 0.94) \
            & (np.abs(np.einsum("ikj,ij->ik", gap, direction[c])) < 0.12) & (r > 0.005)
        found = m.any(1)
        own.append(c[found])
        other.append(j[np.arange(len(c)), m.argmax(1)][found])
    return np.concatenate(own), np.concatenate(other), len(looked)


def slowdowns(v, share=0.7):
    """falls below `share` of the last peak that come back up by as much"""
    n, peak, low, falling = 0, v[0], v[0], False
    for x in v.tolist():
        if falling:
            low = min(low, x)
            if low < share * x:
                n, falling, peak = n + 1, False, x
        else:
            peak = max(peak, x)
            if x < share * peak:
                falling, low = True, x
    return n


def evenness(path, machine, followed):
    s, which = cut_places(path)
    reached = np.maximum.accumulate(followed[2])
    # speed over 0.2 mm around every place, from the time the tool gets there
    new = np.r_[True, np.diff(reached) > 0]
    at, time = reached[new], np.flatnonzero(new) * (machine["cycle_ms"] / 1000.0)
    v = 2 * STEP / np.maximum(np.interp(s + STEP, at, time) - np.interp(s - STEP, at, time), 1e-9)
    own, other, looked = neighbours(path, s, which)
    difference = np.abs(v[own] - v[other]) / (0.5 * (v[own] + v[other])) * 100
    return {
        "slowdowns_per_metre": slowdowns(v) / (len(s) * STEP / 1000),
        "pass_speed_difference_percent": {
            "mean": float(difference.mean()), "median": float(np.median(difference)), "p95": float(np.percentile(difference, 95)),
            "p99": float(np.percentile(difference, 99)), "share_over_20": float((np.abs(v[own] - v[other]) > 0.2 * 0.5 * (v[own] + v[other])).mean() * 100),
            "pairs": len(own), "share_of_places_with_a_neighbour": len(own) / looked},
    }
