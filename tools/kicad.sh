#!/bin/sh
# Führt einen Befehl im KiCad-9-Container aus (Projektordner unter /p, Konfiguration unter .kicadcfg).
P=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$P/.kicadcfg"
exec docker run --rm -u 0 -e HOME=/p/.kicadcfg/home -v "$P":/p -w /p kicad/kicad:9.0 bash -c '
mkdir -p $HOME/.config/kicad/9.0
[ -f $HOME/.config/kicad/9.0/sym-lib-table ] || cp /usr/share/kicad/template/sym-lib-table $HOME/.config/kicad/9.0/
[ -f $HOME/.config/kicad/9.0/fp-lib-table ] || cp /usr/share/kicad/template/fp-lib-table $HOME/.config/kicad/9.0/
'"$*"
