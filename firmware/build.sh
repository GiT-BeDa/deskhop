#!/bin/bash
# Baut die DeskHop-C-Firmware reproduzierbar in einem Debian-Container (nichts wird auf dem Host installiert).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
[ -d "$HERE/deskhop" ] || "$HERE/get_upstream.sh"
docker run --rm -v "$HERE":/fw -w /fw debian:trixie bash -c '
  set -e
  apt-get update -qq >/dev/null
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      cmake make gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib \
      gcc g++ python3 ca-certificates >/dev/null
  arm-none-eabi-gcc --version | head -1
  cmake --version | head -1
  rm -rf build && mkdir build && cd build
  cmake ../deskhop -DCMAKE_BUILD_TYPE=Release >/dev/null
  make -j"$(nproc)" 2>&1 | grep -E "warning|error|Built target" || true
  ls -l *.uf2 *.bin *.elf 2>/dev/null
'
