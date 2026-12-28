# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the INI and HAL files of the simulated machine. Whatever is not named here is left at LinuxCNC's default."""
import math
import os

QUEUE = 1200  # moves the program reader has to keep ahead of the planner

INI = """[EMC]
VERSION = 1.1
MACHINE = cnc5x-bench

[DISPLAY]
DISPLAY = {driver}

[RS274NGC]
PARAMETER_FILE = bench.var
RS274NGC_STARTUP_CODE = G17 G21 G40 G49 G54 G64 P0.001 G80 G90 G91.1 G92.1 G94 G97

[KINS]
KINEMATICS = benchkins
JOINTS = 5

[HAL]
HALFILE = bench.hal

[EMCMOT]
EMCMOT = motmod
SERVO_PERIOD = {period}
COMM_TIMEOUT = 60

[TASK]
TASK = milltask
CYCLE_TIME = 0.001

[EMCIO]
TOOL_TABLE = tool.tbl

[TRAJ]
COORDINATES = X Y Z B C
LINEAR_UNITS = mm
ANGULAR_UNITS = deg
DEFAULT_LINEAR_VELOCITY = {velocity:.6f}
MAX_LINEAR_VELOCITY = {velocity:.6f}
DEFAULT_LINEAR_ACCELERATION = {acceleration:.6f}
MAX_LINEAR_ACCELERATION = {acceleration:.6f}
MAX_LINEAR_JERK = {jerk:.6f}
PLANNER_TYPE = {planner_type}
ARC_BLEND_OPTIMIZATION_DEPTH = 50
"""

# lines for [TRAJ] that load the planner of the tree; mainline runs its own
PLANNER = {"mainline": "", "tpnext": "TPMOD = tpnextmod\nORIENT_SMOOTH = 1\n", "scurvemod": "TPMOD = scurvemod\n"}

LIMITS = """MIN_LIMIT = -1e9
MAX_LIMIT = 1e9
MAX_VELOCITY = {velocity:.6f}
MAX_ACCELERATION = {acceleration:.6f}
MAX_JERK = {jerk:.6f}
"""

JOINT = """FERROR = 1e6
MIN_FERROR = 1e6
HOME = 0
HOME_OFFSET = 0
HOME_SEARCH_VEL = 0
HOME_LATCH_VEL = 0
HOME_SEQUENCE = 0
"""

HAL = """loadrt kins_single_core
loadrt [KINS]KINEMATICS
loadrt [EMCMOT]EMCMOT servo_period_nsec=[EMCMOT]SERVO_PERIOD num_joints=[KINS]JOINTS
loadrt benchlog file={trace} fast={fast} fill={fill}{queue}
addf benchlog.gate servo-thread
addf motion-command-handler servo-thread
addf motion-controller servo-thread
addf benchlog.record servo-thread
setp benchkins.tool-length {tool_length:.9g}
net estop-loop iocontrol.0.user-enable-out iocontrol.0.emc-enable-in
net tool-prep-loop iocontrol.0.tool-prepare iocontrol.0.tool-prepared
net tool-change-loop iocontrol.0.tool-change iocontrol.0.tool-changed
"""


def write(folder, machine, planner_type, tree, real_time):
    axes = machine["axes"]
    # along a diagonal X Y Z may all use their full share: the path limit must not hold them back
    path = {k: math.sqrt(sum(axes[h][k] ** 2 for h in "XYZ")) for k in ("velocity", "acceleration", "jerk")}
    ini = INI.format(driver=os.path.join(os.path.dirname(os.path.abspath(__file__)), "driver.py"),
                     period=round(machine["cycle_ms"] * 1e6), planner_type=planner_type, **path) + PLANNER[tree]
    hal = HAL.format(trace=folder + "/trace.bin", fast=0 if real_time else 1, fill=QUEUE,
                     queue=" from_depth=1" if tree == "scurvemod" else "", tool_length=machine["tool_length"])
    for n, h in enumerate("XYZBC"):
        limits = LIMITS.format(**axes[h])
        ini += "\n[AXIS_%s]\n%s" % (h, limits)
        ini += "\n[JOINT_%d]\nTYPE = %s\n%s%s" % (n, "ANGULAR" if h in "BC" else "LINEAR", limits, JOINT)
        hal += "net j%dpos joint.%d.motor-pos-cmd => joint.%d.motor-pos-fb\n" % (n, n, n)
    for name, text in (("bench.ini", ini), ("bench.hal", hal), ("tool.tbl", "T1 P1 D1.0 Z0.0\n")):
        with open(os.path.join(folder, name), "w") as f:
            f.write(text)
