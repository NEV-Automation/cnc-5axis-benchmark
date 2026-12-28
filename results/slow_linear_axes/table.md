Time in seconds; in brackets as a multiple of the NEVOS time.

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

Every measure of the same runs.

| Program | Path tolerance | Planner | Time (s) | Slowdowns per metre | Speed difference between neighbouring passes, mean (%) | Path deviation, largest / mean (µm) | Tool direction deviation, 99.9 % / largest (°) | Axis acceleration, largest (× limit) | Axis jerk, largest (× limit) | Cycles over the jerk limit, worst axis (%) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| impeller_blade | 0.1 mm | NEVOS | 4008 | 77 | 5.3 | 97.6 / 4.65 | 0.400 / 0.505 | 0.94 | 2.45 | 2.26 |
| impeller_blade | 0.1 mm | LinuxCNC tpnext | 8266 | 124 | 13.1 | 50.5 / 0.93 | 0.248 / 0.338 | 0.80 | 7.01 | < 0.01 |
| impeller_blade | 0.1 mm | LinuxCNC scurvemod | 10176 | 128 | 11.3 | 64.5 / 0.81 | 0.042 / 0.147 | 0.66 | 1.00 | 0 |
| impeller_blade | 0.1 mm | LinuxCNC jerk-limited | 16366 | 1456 | 28.2 | 49.9 / 0.52 | 0.000 / 0.024 | 0.87 | 27.04 | 40.67 |
| impeller_blade | 0.013 mm | NEVOS | 4198 | 89 | 6.3 | 12.7 / 1.37 | 0.155 / 0.261 | 0.95 | 2.29 | 3.85 |
| impeller_blade | 0.013 mm | LinuxCNC tpnext | 8178 | 126 | 12.7 | 12.3 / 0.35 | 0.103 / 0.735 | 0.80 | 4.86 | < 0.01 |
| impeller_blade | 0.013 mm | LinuxCNC scurvemod | 10260 | 137 | 11.4 | 12.2 / 0.39 | 0.082 / 1.045 | 0.68 | 0.94 | 0 |
| impeller_blade | 0.013 mm | LinuxCNC jerk-limited | 16337 | 1454 | 28.2 | 6.3 / 0.02 | 0.000 / 0.285 | 0.87 | 27.04 | 40.77 |
| impeller_blade | 0.001 mm | NEVOS | 5621 | 157 | 11.4 | 1.0 / 0.22 | 0.045 / 0.681 | 0.95 | 2.25 | 11.61 |
| impeller_blade | 0.001 mm | LinuxCNC tpnext | 10013 | 234 | 12.9 | 1.0 / 0.08 | 0.031 / 0.673 | 0.80 | 10.21 | < 0.01 |
| impeller_blade | 0.001 mm | LinuxCNC scurvemod | 12246 | 220 | 12.4 | 1.0 / 0.08 | 0.036 / 1.219 | 0.68 | 1.00 | 0 |
| impeller_blade | 0.001 mm | LinuxCNC jerk-limited | 16552 | 1451 | 28.1 | 1.6 / 0.00 | 0.001 / 0.715 | 0.87 | 27.04 | 40.47 |
| impeller_hub | 0.1 mm | NEVOS | 1699 | 129 | 19.9 | 98.3 / 4.64 | 0.422 / 0.495 | 0.98 | 2.27 | 2.75 |
| impeller_hub | 0.1 mm | LinuxCNC tpnext | 2631 | 159 | 19.4 | 49.1 / 0.55 | 0.248 / 0.342 | 0.71 | 0.99 | 0 |
| impeller_hub | 0.1 mm | LinuxCNC scurvemod | 2988 | 192 | 20.5 | 49.3 / 0.54 | 0.105 / 0.245 | 0.65 | 1.00 | 0 |
| impeller_hub | 0.1 mm | LinuxCNC jerk-limited | 3743 | 766 | 33.1 | 49.2 / 0.43 | 0.001 / 0.014 | 0.87 | 43.81 | 13.75 |
| impeller_hub | 0.013 mm | NEVOS | 1867 | 191 | 23.2 | 12.5 / 0.68 | 0.155 / 0.209 | 0.98 | 2.18 | 3.97 |
| impeller_hub | 0.013 mm | LinuxCNC tpnext | 2715 | 224 | 22.4 | 9.2 / 0.20 | 0.097 / 0.160 | 0.78 | 0.99 | 0 |
| impeller_hub | 0.013 mm | LinuxCNC scurvemod | 3032 | 213 | 21.2 | 6.4 / 0.24 | 0.164 / 0.374 | 0.65 | 0.85 | 0 |
| impeller_hub | 0.013 mm | LinuxCNC jerk-limited | 3693 | 766 | 32.0 | 6.4 / 0.02 | 0.001 / 0.022 | 0.87 | 43.81 | 13.78 |
| impeller_hub | 0.001 mm | NEVOS | 2209 | 354 | 28.5 | 1.0 / 0.11 | 0.053 / 0.072 | 1.00 | 2.24 | 5.56 |
| impeller_hub | 0.001 mm | LinuxCNC tpnext | 2923 | 422 | 27.2 | 1.0 / 0.04 | 0.029 / 0.041 | 0.76 | 0.99 | 0 |
| impeller_hub | 0.001 mm | LinuxCNC scurvemod | 3276 | 371 | 25.7 | 1.0 / 0.06 | 0.088 / 0.307 | 0.65 | 1.00 | 0 |
| impeller_hub | 0.001 mm | LinuxCNC jerk-limited | 3725 | 766 | 32.1 | 0.9 / 0.01 | 0.001 / 0.149 | 0.87 | 43.81 | 13.99 |
| turbine_blade | 0.1 mm | NEVOS | 786 | 35 | 3.2 | 97.1 / 4.23 | 0.380 / 0.494 | 0.98 | 1.93 | 4.64 |
| turbine_blade | 0.1 mm | LinuxCNC tpnext | 2314 | 101 | 16.6 | 48.9 / 0.12 | 0.248 / 0.280 | 0.99 | 0.99 | 0 |
| turbine_blade | 0.1 mm | LinuxCNC scurvemod | 2965 | 102 | 13.0 | 94.4 / 0.12 | 0.049 / 0.340 | 0.77 | 1.00 | 0 |
| turbine_blade | 0.1 mm | LinuxCNC jerk-limited | 7005 | 1243 | 38.2 | 49.9 / 0.01 | 0.000 / 0.004 | 0.99 | 23.90 | 20.39 |
| turbine_blade | 0.013 mm | NEVOS | 810 | 38 | 3.8 | 12.7 / 1.08 | 0.160 / 0.259 | 0.99 | 1.89 | 8.89 |
| turbine_blade | 0.013 mm | LinuxCNC tpnext | 2329 | 109 | 14.6 | 6.3 / 0.10 | 0.096 / 0.109 | 0.99 | 2.00 | < 0.01 |
| turbine_blade | 0.013 mm | LinuxCNC scurvemod | 2967 | 102 | 13.0 | 12.2 / 0.10 | 0.057 / 0.355 | 0.77 | 1.00 | 0 |
| turbine_blade | 0.013 mm | LinuxCNC jerk-limited | 7005 | 1243 | 38.2 | 6.4 / 0.00 | 0.000 / 0.004 | 0.99 | 23.90 | 20.39 |
| turbine_blade | 0.001 mm | NEVOS | 882 | 52 | 5.7 | 1.0 / 0.24 | 0.046 / 0.135 | 1.00 | 2.23 | 16.87 |
| turbine_blade | 0.001 mm | LinuxCNC tpnext | 2386 | 127 | 13.7 | 1.0 / 0.07 | 0.027 / 0.038 | 0.99 | 8.02 | < 0.01 |
| turbine_blade | 0.001 mm | LinuxCNC scurvemod | 2984 | 103 | 12.9 | 1.0 / 0.07 | 0.082 / 0.357 | 0.77 | 1.00 | 0 |
| turbine_blade | 0.001 mm | LinuxCNC jerk-limited | 7007 | 1243 | 38.3 | 1.1 / 0.00 | 0.000 / 0.011 | 0.99 | 23.90 | 20.38 |
