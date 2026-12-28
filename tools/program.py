# SPDX-License-Identifier: GPL-2.0-or-later
"""Reads a five-axis NC program (G43.5 with I J K, or G43.4 with B C) into straight moves of the tool tip.

What the reader does not know it refuses by line and name (class Refused); nothing is skipped silently. Codes it knows
but does not run (tool change, spindle, G28 before and after the cut) are listed in Program.skipped."""
import math
import re
from collections import namedtuple

DEG = math.pi / 180.0
STOP = "stop"  # as the path tolerance: the machine comes to rest at the end of every line


class Refused(Exception):
    def __init__(self, line, what):
        super().__init__("line %d: %s" % (line, what) if line else what)


# one move of the tip: NC line, 0 or 1 for G0 or G1, tip X Y Z and (B, C) at start and end, mm/min
Block = namedtuple("Block", "line g start end bc0 bc1 feed")


class Program:
    def __init__(self, tolerance, direction_tolerance):
        self.blocks, self.skipped, self.lines = [], [], 0
        self.tolerance, self.direction_tolerance = tolerance, direction_tolerance  # mm or STOP, degrees


def rotary_angles(v, last, line):
    """B and C in degrees that point the tool along v, the pose nearest to `last`; C counts on over the turns"""
    n = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    if n < 1e-6:
        raise Refused(line, "I J K are zero, there is no tool direction")
    x, y, k = v[0] / n, v[1] / n, v[2] / n
    if k < -1e-9:
        raise Refused(line, "the tool direction points below the table (K %.4f), this machine cannot turn there" % k)
    if math.hypot(x, y) < 1e-9:
        return (0.0, last[1])
    b0 = math.acos(max(-1.0, min(1.0, 2.0 * max(k, 0.0) - 1.0))) / DEG
    best = None
    for b in (b0, -b0):
        u = (math.sqrt(0.5) * math.sin(b * DEG), -0.5 * (1.0 - math.cos(b * DEG)))
        c = (math.atan2(u[1], u[0]) - math.atan2(y, x)) / DEG
        c += 360.0 * round((last[1] - c) / 360.0)
        cost = abs(b - last[0]) + abs(c - last[1])
        if best is None or cost < best[0] - 1e-9:
            best = (cost, b, c)
    return best[1:]


WORD = re.compile(r"([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))")
NO_EFFECT = {"17", "18", "19", "21", "40", "80", "94"}


def read(file, tolerance, direction_tolerance=None):
    """tolerance: path tolerance in mm, or STOP; direction_tolerance in degrees"""
    with open(file, encoding="latin-1") as f:
        raw = f.read().split("\n")
    if raw[-1] == "":
        raw.pop()
    p = Program(tolerance, direction_tolerance)
    p.lines = len(raw)
    text = []
    for n, s in enumerate(raw, 1):
        s = re.sub(r"\(.*?\)", " ", s).split(";")[0].strip().upper()
        if "(" in s:
            raise Refused(n, "a bracket that is not closed")
        text.append(s)
    last_cut = max((n for n, s in enumerate(text, 1) if re.search(r"[XYZ]", s) and not re.search(r"G(28|53|68)", s)), default=0)

    position, bc = (0.0, 0.0, 0.0), (0.0, 0.0)
    g = feed = offset = None
    tcp, tcp_done = None, False  # tool center point control: None, "43.4" or "43.5"
    incremental = cutting = ended = False

    for n, s in enumerate(text, 1):
        if not s or s == "%" or re.fullmatch(r"[ON]?\d+", s) and not ended:
            continue
        if ended:
            raise Refused(n, "text after the end of the program: %s" % s[:40])
        if s[0] == "/":
            raise Refused(n, "block skip (/)")
        rest = WORD.sub(" ", s).strip()
        if rest:
            raise Refused(n, "cannot read '%s'" % rest[:30])
        words, g_codes, m_codes = {}, [], []
        for letter, value in WORD.findall(s):
            if letter == "G":
                g_codes.append("%g" % float(value))
            elif letter == "M":
                m_codes.append(int(float(value)))
            elif letter in words:
                raise Refused(n, "%s is written twice" % letter)
            else:
                words[letter] = float(value)
        words.pop("N", None)
        in_cut = cutting and n < last_cut

        positioning = None  # G28, G53.1, G68.2, G69 outside the cut
        for k in g_codes:
            if k in ("0", "1"):
                g = int(k)
            elif k in ("90", "91"):
                incremental = k == "91"
            elif k in NO_EFFECT:
                pass
            elif k in ("54", "55", "56", "57", "58", "59"):
                if offset not in (None, k):
                    raise Refused(n, "G%s: a second work offset" % k)
                offset = k
            elif k == "43":
                words.pop("H", None)
                p.skipped.append((n, "G43"))
            elif k in ("43.4", "43.5"):
                if tcp or tcp_done:
                    raise Refused(n, "a second G43.4 / G43.5 section")
                words.pop("H", None)
                tcp = k
            elif k == "49":
                if tcp:
                    tcp, tcp_done = None, True
            elif k in ("28", "53.1", "68.2", "69"):
                if tcp and n <= last_cut:
                    raise Refused(n, "G%s under tool center point control before the end of the cut" % k)
                positioning = "G" + k
            else:
                raise Refused(n, "G%s is not supported" % k)
        for k in m_codes:
            if k in (2, 30, 99):
                ended = True
            elif 3 <= k <= 9:
                if in_cut:
                    raise Refused(n, "M%d in the middle of the cut: the machine would stop there" % k)
                p.skipped.append((n, "M%d" % k))
            else:
                raise Refused(n, "M%d is not supported" % k)
        for k in ("S", "T"):
            if words.pop(k, None) is not None:
                if in_cut:
                    raise Refused(n, "%s in the middle of the cut" % k)
                p.skipped.append((n, k))
        feed = words.pop("F", feed)
        if positioning:
            if in_cut:
                raise Refused(n, "%s in the middle of the cut" % positioning)
            p.skipped.append((n, positioning))
            continue

        for k in words:
            if k not in "XYZIJKBC":
                raise Refused(n, "the word %s is not supported" % k)
        if not words:
            continue
        if not tcp:
            if g == 1:
                raise Refused(n, "G1 without tool center point control (G43.4 / G43.5)")
            if in_cut:
                raise Refused(n, "motion without tool center point control in the middle of the cut")
            p.skipped.append((n, "positioning without tool center point control"))
            continue
        if g is None:
            raise Refused(n, "a position before any G0 or G1")

        new = tuple(words[h] + (position[i] if incremental else 0.0) if h in words else position[i] for i, h in enumerate("XYZ"))
        new_bc = bc
        vector = [words[h] for h in "IJK" if h in words]
        if tcp == "43.5":
            if "B" in words or "C" in words:
                raise Refused(n, "B or C under G43.5")
            if vector:
                new_bc = rotary_angles([words.get(h, 0.0) for h in "IJK"], bc, n)
        else:
            if vector:
                raise Refused(n, "I J K under G43.4")
            new_bc = tuple(words[h] + (bc[i] if incremental else 0.0) if h in words else bc[i] for i, h in enumerate("BC"))
        if g and not (feed or 0) > 0:
            raise Refused(n, "G1 without F")
        if g or position != new or bc != new_bc:
            p.blocks.append(Block(n, g, position, new, bc, new_bc, feed))
        position, bc, cutting = new, new_bc, cutting or g == 1
    if not p.blocks:
        raise Refused(0, "no motion under tool center point control (G43.4 / G43.5)")
    return p
