# SPDX-License-Identifier: GPL-2.0-or-later
"""table.py RUNS STORED: the results in the folder RUNS as Markdown tables, NEVOS taken from the folder STORED."""
import glob
import json
import os
import re
import sys

# where a planner has two settings the faster one counts
PLANNERS = {
    "NEVOS": ["nevos"],
    "NEVOS, lower jerk limit": ["nevos_low_jerk"],
    "LinuxCNC tpnext": ["tpnext_half", "tpnext_full"],
    "LinuxCNC scurvemod": ["scurvemod_half", "scurvemod_full"],
    "LinuxCNC jerk-limited": ["mainline_jerk"],
    "LinuxCNC default": ["mainline_default"],
}
COLUMNS = ["Time (s)", "Slowdowns per metre", "Speed difference between neighbouring passes, mean (%)",
           "Path deviation, largest / mean (µm)", "Tool direction deviation, 99.9 % / largest (°)",
           "Axis acceleration, largest (× limit)", "Axis jerk, largest (× limit)", "Cycles over the jerk limit, worst axis (%)"]


def load(folder):
    """{(program, tolerance): {setting: result}}, the widest tolerance first"""
    found = {}
    for f in glob.glob(folder + "/*mm/*.json"):
        program, tolerance = re.fullmatch(r"(.+)_([\d.]+)mm", os.path.basename(os.path.dirname(f))).groups()
        with open(f) as g:
            found.setdefault((program, tolerance), {})[os.path.basename(f)[:-5]] = json.load(g)
    return dict(sorted(found.items(), key=lambda x: (x[0][0], -float(x[0][1]))))


def measures(r):
    axes, path, direction = r["axes"].values(), r["path_deviation_mm"], r["direction_deviation_deg"]
    over = 100.0 * max(a["jerk"]["cycles_over"] for a in axes) / r["cycles"]
    even = ["%.0f" % r["slowdowns_per_metre"], "%.1f" % r["pass_speed_difference_percent"]["mean"]] if "slowdowns_per_metre" in r else ["", ""]
    return ["%.0f" % r["time_s"], *even, "%.1f / %.2f" % (path["max"] * 1e3, path["mean"] * 1e3),
            "%.3f / %.3f" % (direction["p999"], direction["max"]), "%.2f" % max(a["acceleration"]["max"] for a in axes),
            "%.2f" % max(a["jerk"]["max"] for a in axes), "0" if over == 0 else "< 0.01" if over < 0.01 else "%.2f" % over]


def markdown(head, rows, texts):
    """texts: how many columns from the left are text"""
    lines = [head, ["---"] * texts + ["---:"] * (len(head) - texts), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def main():
    runs, stored = load(sys.argv[1]), load(sys.argv[2])
    best = {}
    for key, results in runs.items():
        results = {**{k: r for k, r in stored.get(key, {}).items() if k.startswith("nevos")}, **results}
        best[key] = {p: min((results[s] for s in names if s in results), key=lambda r: r["time_s"])
                     for p, names in PLANNERS.items() if any(s in results for s in names)}
    shown = [p for p in PLANNERS if any(p in b for b in best.values())]
    times, rows = [], []
    for (program, tolerance), b in best.items():
        cells = []
        for p in shown:
            cells.append("" if p not in b else "%.0f" % b[p]["time_s"] if p == "NEVOS" or "NEVOS" not in b
                         else "%.0f (%.2f)" % (b[p]["time_s"], b[p]["time_s"] / b["NEVOS"]["time_s"]))
        times.append([program, tolerance + " mm", *cells])
        rows += [[program, tolerance + " mm", p, *measures(b[p])] for p in shown if p in b]
    print("Time in seconds; in brackets as a multiple of the NEVOS time.\n")
    print(markdown(["Program", "Path tolerance", *shown], times, 2))
    print("\nEvery measure of the same runs.\n")
    print(markdown(["Program", "Path tolerance", "Planner", *COLUMNS], rows, 3))


if __name__ == "__main__":
    main()
