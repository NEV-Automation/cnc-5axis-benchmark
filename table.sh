#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# table.sh [FOLDER]: the results in results (or runs, results/slow_linear_axes, runs/slow_linear_axes) as Markdown tables.
# NEVOS always comes from results: it cannot be run from here.
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) folder=${1:-results}
docker run --rm --network none -e PYTHONDONTWRITEBYTECODE=1 -v "$here":/bench:ro -w /bench cnc5x-bench:mainline \
  python3 tools/table.py "$folder" "${folder/#runs/results}"
