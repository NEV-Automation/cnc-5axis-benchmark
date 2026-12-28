#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# build_linuxcnc.sh REPOSITORY COMMIT SHA256: one LinuxCNC tree into /opt/linuxcnc, stripped to what a run without a
# screen and the building of our modules need. Runs inside the image build.
set -e
curl -fsSL --retry 3 -o /tmp/linuxcnc.tar.gz "https://github.com/$1/archive/$2.tar.gz"
echo "$3  /tmp/linuxcnc.tar.gz" | sha256sum -c
mkdir /opt/linuxcnc
tar xzf /tmp/linuxcnc.tar.gz -C /opt/linuxcnc --strip-components=1 --exclude='*/docs/po'
rm /tmp/linuxcnc.tar.gz
cd /opt/linuxcnc/src
{ ./autogen.sh \
  && ./configure --with-realtime=uspace --disable-check-runtime-deps --disable-gtk --disable-gui --disable-manpages \
  && nice make -j"$(nproc)" build-software; } > /tmp/build.log 2>&1 || { tail -40 /tmp/build.log; exit 1; }
rm /tmp/build.log
cd /opt/linuxcnc
find configs -mindepth 1 -maxdepth 1 ! -name common -exec rm -rf {} + # common/ holds the messages every start needs
rm -rf docs tests debian nc_files unit_tests src/objects src/po src/autom4te.cache share/doc share/man share/locale
find src -type f ! -name '*.h' ! -name '*.hh' ! -name 'Makefile*' ! -name 'config*' -delete
