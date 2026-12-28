#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# benchmark.sh [-j N] [--tolerance MM] [--machine FILE.json]: every program in programs/ with the six LinuxCNC settings at the
# path tolerances 0.1, 0.013 and 0.001 mm, or at one of them, N runs at a time (3). Writes the table to runs/table.md.
# A run whose result is there is not repeated: delete runs/ for that.
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); export here
tolerances="0.1 0.013 0.001"; export jobs=3 machine=$here/machine.json
while [ $# -gt 0 ]; do case "$1" in
  -j) jobs=$2; shift 2;;
  --tolerance) tolerances=$2; shift 2;;
  --machine) machine=$(realpath "$2"); shift 2;;
  *) sed -n '3,5s/^# //p' "$0"; exit 1;;
esac; done
limits=$(basename "$machine" .json); [ "$limits" = machine ] && limits=
export runs=$here/runs/$limits
one() { [ -f "$runs/$(basename "$1" .nc)_$3mm/$2.json" ] || "$here/run.sh" "$1" "$2" "$3" --machine "$machine"; }
export -f one
for program in "$here"/programs/*.nc; do for tolerance in $tolerances; do
  for setting in tpnext_half tpnext_full scurvemod_half scurvemod_full mainline_jerk mainline_default; do printf '%s\n' "$program" "$setting" "$tolerance"; done
done; done | xargs -d '\n' -n 3 -P "$jobs" bash -c 'one "$@"' _
failed=$?
"$here/table.sh" "runs${limits:+/$limits}" | tee "$runs/table.md"
exit $failed
