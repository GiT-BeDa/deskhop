#!/bin/sh
# Rendert die Platine als PNG. $1 Ausgabestamm, $2 Ebenen, $3 dpi
P=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:-$P/build/ansicht}
LAYERS=${2:-F.Cu,B.Cu,F.CrtYd,F.Fab,F.SilkS,Edge.Cuts}
R=${3:-300}
"$P/tools/kicad.sh" "kicad-cli pcb export pdf --mode-single --sketch-pads-on-fab-layers -l $LAYERS -o /p/build/_r.pdf hw/deskhop-c.kicad_pcb" >/dev/null 2>&1
px() { python3 -c "print(int($1*$R/25.4))"; }
pdftoppm -r $R -png -singlefile -x $(px 48) -y $(px 48) -W $(px 64) -H $(px 54) "$P/build/_r.pdf" "$OUT"
echo "$OUT.png"
