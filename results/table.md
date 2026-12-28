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

Every measure of the same runs.

| Program | Path tolerance | Planner | Time (s) | Slowdowns per metre | Speed difference between neighbouring passes, mean (%) | Path deviation, largest / mean (µm) | Tool direction deviation, 99.9 % / largest (°) | Axis acceleration, largest (× limit) | Axis jerk, largest (× limit) | Cycles over the jerk limit, worst axis (%) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| impeller_blade | 0.1 mm | NEVOS | 2694 | 73 | 6.1 | 96.4 / 4.33 | 0.401 / 0.492 | 0.99 | 2.51 | 12.30 |
| impeller_blade | 0.1 mm | NEVOS, lower jerk limit | 3497 | 73 | 7.7 | 97.4 / 3.94 | 0.402 / 0.494 | 0.75 | 0.87 | 0 |
| impeller_blade | 0.1 mm | LinuxCNC tpnext | 7299 | 132 | 14.8 | 50.3 / 0.82 | 0.249 / 0.336 | 0.72 | 2.89 | < 0.01 |
| impeller_blade | 0.1 mm | LinuxCNC scurvemod | 8864 | 131 | 11.5 | 64.0 / 0.67 | 0.041 / 0.146 | 0.66 | 1.00 | 0 |
| impeller_blade | 0.1 mm | LinuxCNC jerk-limited | 15151 | 1458 | 28.3 | 49.9 / 0.27 | 0.000 / 0.025 | 0.97 | 22.22 | 13.57 |
| impeller_blade | 0.1 mm | LinuxCNC default | 5666 | 162 | 10.9 | 102.3 / 0.78 | 0.052 / 0.310 | 1.13 | 89.53 | 13.61 |
| impeller_blade | 0.013 mm | NEVOS | 2832 | 83 | 7.1 | 12.4 / 1.36 | 0.156 / 0.635 | 0.99 | 2.61 | 16.05 |
| impeller_blade | 0.013 mm | NEVOS, lower jerk limit | 3709 | 83 | 9.1 | 12.6 / 1.35 | 0.156 / 0.638 | 0.75 | 0.99 | 0 |
| impeller_blade | 0.013 mm | LinuxCNC tpnext | 7183 | 134 | 14.2 | 12.3 / 0.34 | 0.103 / 0.736 | 0.72 | 4.43 | < 0.01 |
| impeller_blade | 0.013 mm | LinuxCNC scurvemod | 8912 | 140 | 11.6 | 12.2 / 0.37 | 0.082 / 1.045 | 0.66 | 0.94 | 0 |
| impeller_blade | 0.013 mm | LinuxCNC jerk-limited | 15131 | 1449 | 28.2 | 6.4 / 0.01 | 0.001 / 0.285 | 0.77 | 22.22 | 13.59 |
| impeller_blade | 0.013 mm | LinuxCNC default | 5740 | 167 | 11.0 | 17.6 / 0.51 | 0.064 / 0.377 | 1.13 | 89.49 | 13.90 |
| impeller_blade | 0.001 mm | NEVOS | 4038 | 154 | 12.2 | 1.0 / 0.21 | 0.045 / 0.679 | 1.00 | 2.64 | 21.34 |
| impeller_blade | 0.001 mm | NEVOS, lower jerk limit | 5540 | 156 | 13.1 | 1.0 / 0.22 | 0.045 / 0.680 | 0.73 | 0.95 | 0 |
| impeller_blade | 0.001 mm | LinuxCNC tpnext | 8858 | 261 | 14.4 | 1.0 / 0.08 | 0.031 / 0.669 | 0.73 | 3.74 | < 0.01 |
| impeller_blade | 0.001 mm | LinuxCNC scurvemod | 10450 | 233 | 13.0 | 1.0 / 0.08 | 0.036 / 1.220 | 0.66 | 1.00 | 0 |
| impeller_blade | 0.001 mm | LinuxCNC jerk-limited | 15191 | 1454 | 28.2 | 1.8 / 0.00 | 0.001 / 0.715 | 0.77 | 22.22 | 13.54 |
| impeller_blade | 0.001 mm | LinuxCNC default | 7164 | 747 | 14.8 | 1.9 / 0.05 | 0.028 / 0.635 | 1.04 | 107.06 | 16.69 |
| impeller_hub | 0.1 mm | NEVOS | 1135 | 137 | 21.6 | 97.2 / 5.59 | 0.425 / 0.493 | 0.98 | 2.19 | 10.65 |
| impeller_hub | 0.1 mm | NEVOS, lower jerk limit | 1509 | 135 | 23.0 | 98.2 / 5.37 | 0.426 / 0.494 | 0.71 | 0.86 | 0 |
| impeller_hub | 0.1 mm | LinuxCNC tpnext | 2010 | 178 | 20.8 | 49.1 / 0.57 | 0.252 / 0.340 | 0.74 | 0.99 | 0 |
| impeller_hub | 0.1 mm | LinuxCNC scurvemod | 2305 | 206 | 21.0 | 49.2 / 0.53 | 0.107 / 0.240 | 0.55 | 1.00 | 0 |
| impeller_hub | 0.1 mm | LinuxCNC jerk-limited | 3120 | 764 | 31.6 | 49.1 / 0.26 | 0.001 / 0.011 | 0.77 | 43.81 | 11.05 |
| impeller_hub | 0.1 mm | LinuxCNC default | 1363 | 199 | 20.3 | 88.0 / 0.62 | 0.140 / 0.393 | 1.06 | 89.58 | 11.21 |
| impeller_hub | 0.013 mm | NEVOS | 1276 | 185 | 24.3 | 12.5 / 0.83 | 0.156 / 0.221 | 0.98 | 2.33 | 12.39 |
| impeller_hub | 0.013 mm | NEVOS, lower jerk limit | 1702 | 187 | 25.5 | 12.5 / 0.84 | 0.156 / 0.223 | 0.73 | 0.87 | 0 |
| impeller_hub | 0.013 mm | LinuxCNC tpnext | 2056 | 259 | 24.1 | 9.2 / 0.22 | 0.098 / 0.158 | 0.78 | 0.99 | 0 |
| impeller_hub | 0.013 mm | LinuxCNC scurvemod | 2342 | 226 | 21.7 | 6.3 / 0.26 | 0.168 / 0.374 | 0.55 | 0.85 | 0 |
| impeller_hub | 0.013 mm | LinuxCNC jerk-limited | 3090 | 763 | 31.2 | 6.4 / 0.01 | 0.001 / 0.015 | 0.61 | 43.81 | 11.15 |
| impeller_hub | 0.013 mm | LinuxCNC default | 1386 | 219 | 20.6 | 14.1 / 0.28 | 0.173 / 0.466 | 1.06 | 89.58 | 11.18 |
| impeller_hub | 0.001 mm | NEVOS | 1514 | 334 | 29.4 | 1.0 / 0.12 | 0.050 / 0.068 | 1.00 | 2.47 | 12.44 |
| impeller_hub | 0.001 mm | NEVOS, lower jerk limit | 2038 | 352 | 30.7 | 1.0 / 0.13 | 0.050 / 0.062 | 0.73 | 0.86 | 0 |
| impeller_hub | 0.001 mm | LinuxCNC tpnext | 2190 | 443 | 28.7 | 1.0 / 0.04 | 0.028 / 0.041 | 0.76 | 0.99 | 0 |
| impeller_hub | 0.001 mm | LinuxCNC scurvemod | 2506 | 392 | 26.4 | 1.0 / 0.07 | 0.092 / 0.310 | 0.55 | 1.00 | 0 |
| impeller_hub | 0.001 mm | LinuxCNC jerk-limited | 3108 | 767 | 31.6 | 1.3 / 0.00 | 0.001 / 0.141 | 0.64 | 43.81 | 11.09 |
| impeller_hub | 0.001 mm | LinuxCNC default | 1573 | 448 | 24.2 | 2.0 / 0.05 | 0.063 / 0.216 | 1.06 | 107.03 | 13.78 |
| turbine_blade | 0.1 mm | NEVOS | 729 | 36 | 3.3 | 96.8 / 2.79 | 0.378 / 0.491 | 0.99 | 2.80 | 6.99 |
| turbine_blade | 0.1 mm | NEVOS, lower jerk limit | 846 | 38 | 5.7 | 97.3 / 2.82 | 0.376 / 0.494 | 0.77 | 1.06 | < 0.01 |
| turbine_blade | 0.1 mm | LinuxCNC tpnext | 2272 | 102 | 17.0 | 48.7 / 0.11 | 0.248 / 0.280 | 0.99 | 0.99 | 0 |
| turbine_blade | 0.1 mm | LinuxCNC scurvemod | 2918 | 104 | 13.0 | 94.6 / 0.11 | 0.042 / 0.341 | 0.87 | 1.00 | 0 |
| turbine_blade | 0.1 mm | LinuxCNC jerk-limited | 6824 | 1244 | 38.6 | 49.9 / 0.01 | 0.000 / 0.003 | 0.99 | 33.69 | 21.41 |
| turbine_blade | 0.1 mm | LinuxCNC default | 2645 | 119 | 12.7 | 109.7 / 0.15 | 0.035 / 0.380 | 1.06 | 87.24 | 13.95 |
| turbine_blade | 0.013 mm | NEVOS | 748 | 38 | 3.8 | 12.0 / 0.78 | 0.158 / 0.260 | 0.99 | 2.06 | 12.25 |
| turbine_blade | 0.013 mm | NEVOS, lower jerk limit | 899 | 50 | 6.0 | 12.5 / 0.81 | 0.159 / 0.260 | 0.73 | 0.81 | 0 |
| turbine_blade | 0.013 mm | LinuxCNC tpnext | 2284 | 111 | 15.0 | 6.1 / 0.10 | 0.096 / 0.108 | 0.99 | 3.93 | < 0.01 |
| turbine_blade | 0.013 mm | LinuxCNC scurvemod | 2919 | 104 | 13.0 | 6.1 / 0.10 | 0.052 / 0.356 | 0.89 | 1.00 | 0 |
| turbine_blade | 0.013 mm | LinuxCNC jerk-limited | 6824 | 1244 | 38.7 | 6.4 / 0.00 | 0.000 / 0.003 | 0.99 | 33.69 | 21.41 |
| turbine_blade | 0.013 mm | LinuxCNC default | 2646 | 119 | 12.7 | 13.5 / 0.15 | 0.047 / 0.395 | 1.27 | 87.24 | 13.94 |
| turbine_blade | 0.001 mm | NEVOS | 804 | 52 | 4.9 | 1.0 / 0.25 | 0.046 / 0.135 | 1.00 | 2.41 | 19.73 |
| turbine_blade | 0.001 mm | NEVOS, lower jerk limit | 989 | 56 | 6.5 | 1.0 / 0.25 | 0.046 / 0.135 | 0.73 | 0.91 | 0 |
| turbine_blade | 0.001 mm | LinuxCNC tpnext | 2339 | 130 | 14.0 | 1.0 / 0.07 | 0.027 / 0.038 | 0.99 | 7.42 | < 0.01 |
| turbine_blade | 0.001 mm | LinuxCNC scurvemod | 2933 | 106 | 12.9 | 1.0 / 0.07 | 0.081 / 0.359 | 0.90 | 1.00 | 0 |
| turbine_blade | 0.001 mm | LinuxCNC jerk-limited | 6823 | 1244 | 38.6 | 1.8 / 0.00 | 0.000 / 0.009 | 0.99 | 33.69 | 21.41 |
| turbine_blade | 0.001 mm | LinuxCNC default | 2776 | 187 | 12.2 | 1.4 / 0.08 | 0.050 / 0.398 | 1.20 | 96.56 | 15.60 |
