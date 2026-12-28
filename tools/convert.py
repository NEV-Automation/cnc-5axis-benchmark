# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes a Program as a LinuxCNC program for the benchmark machine: the tip X Y Z with B and C on every line.

Line n of the output is line n of the NC program, so the line numbers LinuxCNC reports are the same. The kinematics
module holds the tip on the path, no G43 is needed."""
from program import STOP

ROTARY_FEED = 1e6  # LinuxCNC reads F as degrees per minute on a line where only the tool turns


def write(program, file, p_share, q_share, with_direction):
    """p_share, q_share: G64 P and Q as parts of the path tolerance; with_direction: write G64 E as well"""
    out = [""] * program.lines
    if program.tolerance == STOP:
        s = ["G61.1"]
    else:
        s = ["G64 P%.6f Q%.6f" % (program.tolerance * p_share, program.tolerance * q_share)]
        if with_direction:
            s.append("E%.6f" % program.direction_tolerance)
    feed = None
    for b in program.blocks:
        s.append("G%d X%.6f Y%.6f Z%.6f B%.9f C%.9f" % (b.g, *b.end, *b.bc1))
        wanted = ROTARY_FEED if b.start == b.end else b.feed
        if b.g and wanted != feed:
            feed = wanted
            s.append("F%.6f" % feed)
        out[b.line - 1] = " ".join(s)
        s = []
    with open(file, "w") as f:
        f.write("\n".join(out + ["M2"]) + "\n")
