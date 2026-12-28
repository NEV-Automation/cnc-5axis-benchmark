#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Takes the place of LinuxCNC's screen: switches the machine on, homes it, runs bench.ngc and writes how it ended."""
import json
import os
import sys
import time

import linuxcnc

LONGEST_S = 7200
FOLDER = os.environ["BENCH_FOLDER"]
command, status, errors = linuxcnc.command(), linuxcnc.stat(), linuxcnc.error_channel()
messages = []


def listen():
    status.poll()
    m = errors.poll()
    while m:
        messages.append(m[1])
        m = errors.poll()


def finish(problem=None):
    listen()
    with open(FOLDER + "/end.json", "w") as f:
        json.dump({"problem": problem, "messages": messages}, f)
    sys.exit(1 if problem else 0)


def wait(condition, seconds, what):
    end = time.time() + seconds
    while time.time() < end:
        listen()
        if condition():
            return
        time.sleep(0.005)
    finish("%s did not happen within %g s" % (what, seconds))


command.state(linuxcnc.STATE_ESTOP_RESET)
command.wait_complete(30)
command.state(linuxcnc.STATE_ON)
command.wait_complete(30)
wait(lambda: status.task_state == linuxcnc.STATE_ON, 30, "switching on")
command.home(-1)
wait(lambda: all(status.homed[i] for i in range(status.joints)), 30, "homing")
command.teleop_enable(1)
command.wait_complete(30)
command.mode(linuxcnc.MODE_AUTO)
command.wait_complete(30)
command.program_open(FOLDER + "/bench.ngc")
command.wait_complete(60)
command.auto(linuxcnc.AUTO_RUN, 0)
wait(lambda: status.interp_state != linuxcnc.INTERP_IDLE or messages, 30, "the start of the program")
end = time.time() + LONGEST_S
while time.time() < end:
    listen()
    if messages:
        command.abort()
        finish("LinuxCNC reported an error")
    if status.interp_state == linuxcnc.INTERP_IDLE and status.queue == 0 and status.inpos:
        time.sleep(0.2)  # benchlog records 50 more cycles, with the real clock they take 50 ms
        finish()
    time.sleep(0.02)
command.abort()
finish("the program did not end within %d s" % LONGEST_S)
