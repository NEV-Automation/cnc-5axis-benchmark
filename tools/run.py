#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Runs inside the image: one program at one tolerance with one LinuxCNC setting, measured. Called by ../run.sh."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

import config
import convert
from evenness import evenness
from measure import Path, Unmeasurable, follow, measure, tool_tip
from program import Refused, read

LINUXCNC = "/opt/linuxcnc"
# planner type, and G64 P and Q as parts of the path tolerance; the first part of the name is the image
SETTINGS = {
    "tpnext_half": (1, 0.5, 0.5),
    "tpnext_full": (1, 1.0, 0.0),
    "scurvemod_half": (1, 0.5, 0.5),
    "scurvemod_full": (1, 1.0, 0.0),
    "mainline_jerk": (1, 0.5, 0.5),
    "mainline_default": (0, 0.5, 0.5),
}


class Failed(Exception):
    pass


def linuxcnc(program, machine, setting, folder, real_time=False):
    """one run in LinuxCNC: joints X Y Z B C and queue length of every cycle"""
    planner_type, p_share, q_share = SETTINGS[setting]
    tree = setting.split("_")[0]
    os.makedirs(folder)
    convert.write(program, folder + "/bench.ngc", p_share, q_share, with_direction=tree == "tpnext")
    config.write(folder, machine, planner_type, tree, real_time)
    clock = "" if real_time else "LD_PRELOAD=%s/lib/virtual_clock.so " % LINUXCNC
    start = "cd %s && . scripts/rip-environment > /dev/null && cd %s && %slinuxcnc -r %s/bench.ini" % (LINUXCNC, folder, clock, folder)
    with open(folder + "/linuxcnc.log", "w") as log:
        subprocess.call(["bash", "-c", start], stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, HOME=folder, DISPLAY="", BENCH_FOLDER=folder))
    try:
        with open(folder + "/end.json") as f:
            end = json.load(f)
    except (OSError, ValueError):
        end = {"problem": "LinuxCNC did not start", "messages": []}
    if end["problem"]:
        with open(folder + "/linuxcnc.log", errors="replace") as log:
            raise Failed("\n  ".join([end["problem"], *end["messages"]]) + "\n" + log.read()[-2500:])
    rows = np.memmap(folder + "/trace.bin", float, "r").reshape(-1, 7)
    return rows[:, :5], rows[:, 6]


def shortest_queue(queue):
    """the least the reader was ahead of the planner between the first and the last time the queue was full"""
    full = np.flatnonzero(queue >= config.QUEUE - 1)
    return int(queue[full[0]:full[-1] + 1].min()) if len(full) else None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("program")
    a.add_argument("setting", choices=SETTINGS)
    a.add_argument("tolerance", help="a name in tolerances.json")
    a.add_argument("machine")
    a.add_argument("out")
    a.add_argument("--keep", action="store_true", help="also keep the trace and LinuxCNC's program, INI, HAL and log")
    o = a.parse_args()
    with open(o.machine) as f:
        machine = json.load(f)
    with open(os.path.dirname(os.path.abspath(__file__)) + "/../tolerances.json") as f:
        tolerances = json.load(f)
    if o.tolerance not in tolerances:
        sys.exit("tolerance %s is not in tolerances.json: %s" % (o.tolerance, ", ".join(tolerances)))
    tolerance = tolerances[o.tolerance]
    name = "%s %s mm %s" % (os.path.basename(o.program).rsplit(".", 1)[0], o.tolerance, o.setting)
    folder = tempfile.mkdtemp() + "/" + o.setting
    began = time.time()
    try:
        program = read(o.program, tolerance["path_mm"], tolerance["direction_deg"])
        joints, queue = linuxcnc(program, machine, o.setting, folder)
        queue = shortest_queue(queue)
        if queue is not None and queue < config.QUEUE - 50:
            raise Failed("the PC is overloaded, the program reader fell behind the planner: repeat the run")
        path, tip = Path(program), tool_tip(joints, machine["tool_length"])
        followed = follow(path, tip)
        planner_type, p_share, q_share = SETTINGS[o.setting]
        result = {"setting": {"planner_type": planner_type, "path_tolerance_mm": tolerance["path_mm"],
                              "direction_tolerance_deg": tolerance["direction_deg"], "p_share": p_share, "q_share": q_share}}
        result.update(measure(path, machine, joints, tip, followed))
        result.update(evenness(path, machine, followed))
    except (Refused, Failed, Unmeasurable) as e:
        sys.exit("%s: %s" % (name, e))
    finally:
        if o.keep and os.path.exists(folder):
            shutil.copytree(folder, o.out + "/" + o.setting, dirs_exist_ok=True)
    file = "%s/%s.json" % (o.out, o.setting)
    with open(file + ".part", "w") as f:  # benchmark.sh takes a .json that is there for a finished run
        json.dump(result, f, indent=1)
    os.replace(file + ".part", file)
    print("%s: %.3f s, run and measured in %.0f s" % (name, result["time_s"], time.time() - began))


if __name__ == "__main__":
    main()
