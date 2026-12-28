#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# build.sh [docker build options]: builds the images cnc5x-bench:mainline, :tpnext and :scurvemod. Needs the network.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"
image() {
  docker build "${@:5}" -t "cnc5x-bench:$1" -f docker/Dockerfile \
    --build-arg "REPOSITORY=$2" --build-arg "COMMIT=$3" --build-arg "SHA256=$4" .
}
image mainline LinuxCNC/linuxcnc 183369e52b6361abc377fe79a9d0750d68629a97 \
  37da7a67601002702e1db1299460b09eaa907edf80dbce630bf4bafee51ee6b2 "$@"
image tpnext grandixximo/linuxcnc b3d8f0e5f6bc56bf9a875f4eb489e9671df63682 \
  0c1cdd36d3277ecb0bfdb0969abd89e7e835e92dfa9b4fba2ca4b4c01e5f61e0 "$@"
image scurvemod MetalMusings/linuxcnc 8c84978bcec621c105ffab8cc0769f1beb124452 \
  2f9d2e3660f36b69f8e1dd85ceb1b11f537363f37c917c7021829eba2df8dcee "$@"
