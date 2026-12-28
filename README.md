# Five-axis motion benchmark: LinuxCNC and NEVOS

This repository runs a five-axis G-code program through the trajectory planners of LinuxCNC, records the commanded position of every axis in every control cycle, and measures the commands: how long the program takes, how far the tool leaves the programmed path, and how hard the axes accelerate. The results of the same programs on the NEVOS controller, measured with the same tool, are included.

The findings are summed up in a three-page report: [report/NEVOS_1.5_LinuxCNC_5-axis_report.pdf](report/NEVOS_1.5_LinuxCNC_5-axis_report.pdf).

NEVOS has a closed-source planner. Its runs cannot be repeated from this repository; only their results are here (`results/*/nevos.json`). The LinuxCNC runs of `programs/turbine_blade.nc` can be repeated.

This project is not affiliated with or endorsed by the LinuxCNC project. The benchmark was made by the makers of NEVOS.

## What is compared

| Name in the tables | Version | Settings |
| --- | --- | --- |
| NEVOS | NEVOS 1.5.0 | High-speed contouring with tool center point control, at the same path and tool direction tolerances |
| NEVOS, lower jerk limit | NEVOS 1.5.0 | The same with the axis jerk limits set to 0.357 of the machine's |
| LinuxCNC tpnext | [grandixximo/linuxcnc](https://github.com/grandixximo/linuxcnc), branch `tpnext-ma`, commit `b3d8f0e5f6bc56bf9a875f4eb489e9671df63682` (2026-12-11) | `TPMOD = tpnextmod`, `PLANNER_TYPE = 1`, `ORIENT_SMOOTH = 1` |
| LinuxCNC scurvemod | [MetalMusings/linuxcnc](https://github.com/MetalMusings/linuxcnc), branch `scurve`, commit `8c84978bcec621c105ffab8cc0769f1beb124452` (2026-12-13) | `TPMOD = scurvemod`, `PLANNER_TYPE = 1` |
| LinuxCNC jerk-limited | [LinuxCNC/linuxcnc](https://github.com/LinuxCNC/linuxcnc), commit `183369e52b6361abc377fe79a9d0750d68629a97` (2026-12-25, 2.10.0~pre2) | `PLANNER_TYPE = 1`, look-ahead 50 moves |
| LinuxCNC default | the same commit | `PLANNER_TYPE = 0`, look-ahead 50 moves. This planner has no jerk limit and is here as a reference |

The three LinuxCNC trees are development code, not releases, and none of them was modified. scurvemod smooths runs of short lines only where no rotary axis moves, so in these programs it works mostly without that smoothing. Settings not named here or in `tools/config.py` are at LinuxCNC's defaults.

Each program runs at three path tolerances, each with a tolerance for the tool direction:

| Path tolerance | Name | Tool direction tolerance |
| ---: | --- | ---: |
| 0.1 mm | `0.1` | 0.5° |
| 0.0129155 mm | `0.013` | 0.18° |
| 0.001 mm | `0.001` | 0.05° |

LinuxCNC gets the path tolerance as `G64 P Q`: P for rounding corners, Q for joining moves. All its planners run with P and Q at half the tolerance each (`tpnext_half`, `scurvemod_half`, `mainline_jerk`, `mainline_default`), so that both together stay within it. tpnext and scurvemod also run with P at the whole tolerance and Q at 0 (`tpnext_full`, `scurvemod_full`), and the faster of the two runs counts. Only tpnext can be given the tool direction tolerance as well, as `G64 E`.

The machine has the linear axes X Y Z, a table B that turns about an axis tilted by 45 degrees, and a table C on it. The tool is 100 mm long and the control cycle is 1 ms. There are two sets of axis limits:

| File | X Y Z | B C |
| --- | --- | --- |
| `machine.json` | 700 mm/s, 5000 mm/s², 50000 mm/s³ | 180 °/s, 1200 °/s², 12000 °/s³ |
| `slow_linear_axes.json` | 50 mm/s, 1000 mm/s², 10000 mm/s³ | the same |

The programs are finishing passes with a ball end mill:

| Program | Moves | In this repository |
| --- | ---: | --- |
| `turbine_blade` | 58,364 | yes, `programs/turbine_blade.nc` |
| `impeller_blade` | 139,285 | results only |
| `impeller_hub` | 26,835 | results only |

`turbine_blade.nc` is the output of Autodesk Fusion with its Fanuc post processor. The lines for tool change, spindle, coolant and the control's smoothing mode were taken out; every move is as posted. `cam/` has the two Fusion scripts it was made with, one for the model and one for the toolpath, tidied up for publication. They are there to show the shape and the CAM settings; the benchmark does not need them.

The two impeller programs are left out because of the usage rights of the part model they were made from. Their results are here, but these runs cannot be repeated without the programs.

## What is not measured

- Servo drives, mechanics, cutting and surface quality. Only the commands that leave the controller are measured.
- How fast a controller reads the program. The program reader is always given the time it needs.
- Any machine geometry other than the one above.

## Build and run

Needed: Linux on x86-64, Bash and Docker. Nothing else is installed on the computer. The build needs the network, the runs do not have it.

```
./build.sh
./selftest.sh
./benchmark.sh
```

`build.sh` downloads the three LinuxCNC trees at the commits above, checks their SHA-256 sums and builds the images `cnc5x-bench:mainline`, `cnc5x-bench:tpnext` and `cnc5x-bench:scurvemod`. With 8 processor threads it takes about 4 minutes. Each image is 1.1 GB, 0.9 GB of which they share. The Debian packages in them are those of the day of the build.

`selftest.sh` takes about 5 minutes. It must end with `all checks passed`.

`benchmark.sh` runs every program in `programs/` at the three path tolerances with the six LinuxCNC settings, three runs at a time (`-j N` changes that), and prints the tables below with your LinuxCNC results next to the stored NEVOS results. The 18 runs of the turbine blade took about 5 minutes on a PC with 20 processor threads. A run needs up to 1 GB of memory and 0.4 GB of disk while it lasts. The results go to `runs/`. A run whose result is already there is not repeated.

Other uses:

```
./benchmark.sh --machine slow_linear_axes.json
./run.sh programs/turbine_blade.nc tpnext_full 0.013 --keep
./table.sh results
```

The second command is a single run with the path tolerance in mm; `--keep` also keeps the axis positions and the files LinuxCNC was given. The last one prints the tables of the stored results. The tolerances are in `tolerances.json`.

A program of your own can be put into `programs/`. It has to use tool center point control, with the tool direction as I J K or as B and C, and straight moves. The path tolerance is not in the program: it is an option of the run. The reader refuses what it does not know and names the line.

LinuxCNC runs with a virtual clock: the control thread does not wait for the next millisecond, so 40 minutes of motion take less than a minute. Time is the number of control cycles. The self-test checks that a run with the real clock gives the same positions. If the computer is too busy to read the program ahead of the planner, the run stops with a message and has to be repeated.

### Do the numbers repeat?

The mainline planners and scurvemod repeat exactly: every number is the same in each run. tpnext does not repeat exactly. Eight runs of each of its six turbine blade cases gave times up to 0.2 s apart, less than 0.01 % of the time; the slowdowns per metre varied by up to 0.2 %, and the largest deviations, accelerations and jerks were the same. The likely reason is that tpnext plans back from the last move waiting in its queue, and how many moves wait there at a given moment depends on the timing of the program reader. The tpnext results in this repository are from one run each.

## Results

Time in seconds; in brackets as a multiple of the NEVOS time.

| Program | Path tolerance | NEVOS | NEVOS, lower jerk limit | LinuxCNC tpnext | LinuxCNC scurvemod | LinuxCNC jerk-limited | LinuxCNC default |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| impeller_blade | 0.1 mm | 2694 | 3497 (1.30) | 7299 (2.71) | 8864 (3.29) | 15151 (5.62) | 5666 (2.10) |
| impeller_blade | 0.013 mm | 2832 | 3709 (1.31) | 7183 (2.54) | 8912 (3.15) | 15131 (5.34) | 5740 (2.03) |
| impeller_blade | 0.001 mm | 4038 | 5540 (1.37) | 8858 (2.19) | 10450 (2.59) | 15191 (3.76) | 7164 (1.77) |
| impeller_hub | 0.1 mm | 1135 | 1509 (1.33) | 2010 (1.77) | 2305 (2.03) | 3120 (2.75) | 1363 (1.20) |
| impeller_hub | 0.013 mm | 1276 | 1702 (1.33) | 2056 (1.61) | 2342 (1.84) | 3090 (2.42) | 1386 (1.09) |
| impeller_hub | 0.001 mm | 1514 | 2038 (1.35) | 2190 (1.45) | 2506 (1.66) | 3108 (2.05) | 1573 (1.04) |
| turbine_blade | 0.1 mm | 729 | 846 (1.16) | 2272 (3.12) | 2918 (4.00) | 6824 (9.36) | 2645 (3.63) |
| turbine_blade | 0.013 mm | 748 | 899 (1.20) | 2284 (3.05) | 2919 (3.90) | 6824 (9.12) | 2646 (3.54) |
| turbine_blade | 0.001 mm | 804 | 989 (1.23) | 2339 (2.91) | 2933 (3.65) | 6823 (8.49) | 2776 (3.45) |

With the slower linear axes (`slow_linear_axes.json`):

| Program | Path tolerance | NEVOS | LinuxCNC tpnext | LinuxCNC scurvemod | LinuxCNC jerk-limited |
| --- | --- | ---: | ---: | ---: | ---: |
| impeller_blade | 0.1 mm | 4008 | 8266 (2.06) | 10176 (2.54) | 16366 (4.08) |
| impeller_blade | 0.013 mm | 4198 | 8178 (1.95) | 10260 (2.44) | 16337 (3.89) |
| impeller_blade | 0.001 mm | 5621 | 10013 (1.78) | 12246 (2.18) | 16552 (2.94) |
| impeller_hub | 0.1 mm | 1699 | 2631 (1.55) | 2988 (1.76) | 3743 (2.20) |
| impeller_hub | 0.013 mm | 1867 | 2715 (1.45) | 3032 (1.62) | 3693 (1.98) |
| impeller_hub | 0.001 mm | 2209 | 2923 (1.32) | 3276 (1.48) | 3725 (1.69) |
| turbine_blade | 0.1 mm | 786 | 2314 (2.94) | 2965 (3.77) | 7005 (8.91) |
| turbine_blade | 0.013 mm | 810 | 2329 (2.88) | 2967 (3.66) | 7005 (8.65) |
| turbine_blade | 0.001 mm | 882 | 2386 (2.70) | 2984 (3.38) | 7007 (7.94) |

All measures of the same runs are in [results/table.md](results/table.md) and [results/slow_linear_axes/table.md](results/slow_linear_axes/table.md). The JSON files beside them hold everything that was measured, for each run.

Beyond the times, these tables show:

- **Axis jerk.** The jerk of NEVOS exceeds the axis limit: its peaks are 1.9 to 2.8 times the limit, and the worst axis is over it in 2 to 21 % of the cycles. These are measured values, not a guaranteed bound: the jerk of accelerating along the path, the jerk of the curve, the interaction of the two and the transitions between moves are each held to the limit, their sum is not limited. With the machine's own limits this is almost only on B and C, X, Y and Z are over the limit in at most 1.7 % of the cycles; with the slower linear axes Y is over it in up to 11.6 % of them. With its jerk limits lowered to 0.357 NEVOS takes 1.16 to 1.37 times as long as with the full limits. It then stays below the limit of every axis, except in `turbine_blade` at 0.1 mm, where C is over it in 24 of 846474 cycles, by up to 6 %. In every run it is still faster than tpnext, scurvemod and the mainline jerk-limited planner; the default planner is faster than it on `impeller_hub`. scurvemod stays within the jerk limit of every axis in all runs. tpnext goes over it only in isolated cycles: in at most 49 cycles of a run on any axis, with peaks up to 10.2 times the limit. With the mainline jerk-limited planner the axis jerk peaks at 22 to 44 times the limit. The default planner has no jerk limit.
- **Path deviation.** NEVOS, tpnext and scurvemod stay within the path tolerance in all runs. NEVOS uses more of it: on average the other two are closer to the path. The mainline planners go over the tolerance in some runs, up to 2.0 times it.
- **Evenness.** NEVOS has fewer slowdowns than the LinuxCNC planners in every run. Its speed differs less between neighbouring passes on the two blades; on `impeller_hub` it differs slightly more than with tpnext, and in most runs more than with scurvemod and the default planner.
- **Tool direction.** In 99.9 % of the cycles tpnext is within the tool direction tolerance. So is NEVOS, except in `impeller_hub` at 0.001 mm, where it is at 1.01 and, with the slower axes, 1.06 times the tolerance. scurvemod and the default planner, which are not given this tolerance, are at up to 1.8 and 1.3 times it. In single places the deviation is larger with every controller: in `impeller_blade` at 0.001 mm it reaches 0.7° (14 times the tolerance), with scurvemod 1.2°.

## What the numbers mean

| Column | Meaning |
| --- | --- |
| Time | From the end of the first move, which brings the tool to the part, to the end of the last |
| Slowdowns per metre | How often the speed along the cut falls below 70 % of its last peak and rises again by as much, per metre of cut |
| Speed difference between neighbouring passes | The speed at a place of the cut against the speed at the nearest place of the pass beside it, in percent of their mean; averaged over the cut in steps of 0.1 mm |
| Path deviation | Distance of the commanded tool tip from the programmed path during cutting moves |
| Tool direction deviation | Angle between the commanded and the programmed tool direction. A shift along the path within the path tolerance does not count. 99.9 % of the cycles are at or below the first number |
| Axis acceleration, axis jerk | The largest value of any axis, as a multiple of its limit. Taken from the differences of the commanded positions of successive cycles |
| Cycles over the jerk limit | Share of all cycles, for the axis with the most |

The JSON files give speed, acceleration and jerk for each axis (`max`, `p999` for 99.9 % of the cycles, `cycles_over`, `places_over`), the deviations with the program line of the largest one, and the time spent on cuts and links, with and without rotary motion, on short and long moves.

## Limits of the comparison

- One machine geometry, three programs, one tool length.
- LinuxCNC gets the tool direction as B and C angles, worked out by `tools/convert.py`, and a kinematics module that keeps the tool tip on the path (`modules/benchkins.c`). Its own codes for tool center point control are not used.
- LinuxCNC has more settings than were tried. For example, tpnext can leave out short speed-ups (`SPEED_HUMP_TIME`, off by default), which would change its number of slowdowns.
- The versions are those of December 2026. The LinuxCNC trees are development code and will change.

## Contents

| Path | Content |
| --- | --- |
| `machine.json`, `slow_linear_axes.json`, `tolerances.json` | Axis limits and tolerances |
| `build.sh`, `docker/` | Builds the three images |
| `run.sh`, `benchmark.sh`, `table.sh`, `selftest.sh` | One run, all runs, the tables, the checks |
| `modules/benchkins.c` | Kinematics of the machine for LinuxCNC |
| `modules/benchlog.c` | Writes the axis commands of every cycle to a file, and keeps the program reader ahead |
| `modules/virtual_clock.c` | The virtual clock |
| `tools/program.py`, `convert.py` | Read the NC program and write it for LinuxCNC |
| `tools/config.py`, `driver.py`, `run.py` | Write LinuxCNC's INI and HAL files, start the program, carry out one run |
| `tools/measure.py`, `follow.c` | Deviation from the path, speed, acceleration and jerk of the axes |
| `tools/evenness.py` | Slowdowns and speed difference between neighbouring passes |
| `tools/table.py`, `selftest.py` | The tables and the checks |
| `report/` | The report as PDF |
| `programs/` | The turbine blade program |
| `cam/` | The Fusion scripts that draw the blade and make its toolpath |
| `results/` | Results of all runs: `<program>_<tolerance>mm/<setting>.json`; `slow_linear_axes/` with the slower axes |

## License

GPL-2.0-or-later, see [LICENSE](LICENSE). The C modules are built against LinuxCNC, which is under the GPL.
