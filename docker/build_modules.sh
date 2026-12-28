#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# build_modules.sh: the kinematics, the logger and the virtual clock into /opt/linuxcnc. Runs inside the image build.
set -e
cd /opt/linuxcnc && . scripts/rip-environment > /dev/null
src=$PWD/src work=$(mktemp -d)
# halcompile looks for headers beside the source: motion's private ones are linked there, its neighbours one folder up
mkdir "$work/motion" && cp /build/*.c "$work/motion"
for d in kinematics tp nml_intf ini rs274ngc; do ln -s "$src/emc/$d" "$work/$d"; done
for h in "$src"/emc/{motion,tp,kinematics,nml_intf}/*.h "$src"/rtapi/*.h; do
  [ -e "include/$(basename "$h")" ] || ln -sf "$h" "$work/motion/"
done
cd "$work/motion"
for m in benchkins benchlog; do halcompile --install $m.c > $m.log 2>&1 || { tail -25 $m.log; exit 1; }; done
gcc -O2 -shared -fPIC -o /opt/linuxcnc/lib/virtual_clock.so virtual_clock.c -ldl
rm -rf "$work"
