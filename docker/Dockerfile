# SPDX-License-Identifier: GPL-2.0-or-later
# One LinuxCNC tree, built to run in place without a screen and without a real-time kernel. Build with ../build.sh.
FROM debian:trixie
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      autoconf automake build-essential ca-certificates curl gettext intltool kmod libboost-python-dev libcap-dev \
      libedit-dev libfmt-dev libglib2.0-dev libmodbus-dev libtirpc-dev libudev-dev libusb-1.0-0-dev pkgconf procps \
      psmisc pybind11-dev python3-dev python3-numpy python3-pybind11 python3-scipy yapps2 \
  && rm -rf /var/lib/apt/lists/*
ARG REPOSITORY
ARG COMMIT
ARG SHA256
COPY docker/build_linuxcnc.sh /build/
RUN /build/build_linuxcnc.sh "$REPOSITORY" "$COMMIT" "$SHA256"
COPY docker/build_modules.sh modules/*.c /build/
RUN /build/build_modules.sh
