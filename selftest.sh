#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# selftest.sh: short pieces of programs/turbine_blade.nc through the three images. Must end with "all checks passed".
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) failed=0
for image in mainline tpnext scurvemod; do
  docker run --rm --network none --cpu-shares 256 -u "$(id -u):$(id -g)" -e PYTHONDONTWRITEBYTECODE=1 -v "$here":/bench:ro \
    "cnc5x-bench:$image" nice -n 10 /bench/tools/selftest.py "$image" || failed=1
done
[ $failed = 0 ] && echo "all checks passed" || { echo "SOME CHECKS FAILED"; exit 1; }
