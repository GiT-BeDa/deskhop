#!/bin/bash
# Hosttests der Stromlogik (laufen auf dem Entwicklungsrechner, kein RP2040 nötig).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
[ -d "$HERE/deskhop" ] || "$HERE/get_upstream.sh"
mkdir -p "$HERE/build"
gcc -O2 -Wall -I "$HERE/deskhop/src/include" -o "$HERE/build/test_power_logic" \
    "$HERE/tests/test_power_logic.c" "$HERE/deskhop/src/power_logic.c"
"$HERE/build/test_power_logic"
