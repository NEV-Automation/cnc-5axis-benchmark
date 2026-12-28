#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# run.sh PROGRAM.nc SETTING TOLERANCE [--machine FILE.json] [--keep]
#   SETTING    tpnext_half, tpnext_full, scurvemod_half, scurvemod_full, mainline_jerk or mainline_default
#   TOLERANCE  path tolerance in mm: 0.1, 0.013 or 0.001, see tolerances.json
#   --machine  axis limits, machine.json if not given
#   --keep     also keep the trace and the files LinuxCNC was given, up to 0.4 GB
# Writes runs/<program>_<tolerance>mm/<setting>.json, with another machine runs/<machine>/<program>_<tolerance>mm/<setting>.json.
set -e
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ $# -ge 3 ] || { sed -n '3,8s/^# //p' "$0"; exit 1; }
program=$(realpath "$1") setting=$2 tolerance=$3 machine=$here/machine.json keep=()
shift 3
while [ $# -gt 0 ]; do case "$1" in
  --machine) machine=$(realpath "$2"); shift 2;;
  --keep) keep=(--keep); shift;;
  *) echo "unknown option: $1"; exit 1;;
esac; done
name=$(basename "$program" .nc) limits=$(basename "$machine" .json)
[ "$limits" = machine ] && limits=
out=$here/runs/$limits/${name}_${tolerance}mm
mkdir -p "$out"
docker run --rm --network none --cpu-shares 256 -u "$(id -u):$(id -g)" -e PYTHONDONTWRITEBYTECODE=1 \
  -v "$here":/bench:ro -v "$program":"/in/$name.nc":ro -v "$machine":/in/machine.json:ro -v "$out":/out \
  "cnc5x-bench:${setting%%_*}" nice -n 10 /bench/tools/run.py "/in/$name.nc" "$setting" "$tolerance" /in/machine.json /out "${keep[@]}"
