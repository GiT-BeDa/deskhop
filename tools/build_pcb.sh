#!/bin/bash
# Gesamte Leiterplatte reproduzierbar neu erzeugen: Schaltplan/Netzliste, Platzierung, Routing, Masse, DRC.
set -euo pipefail
python3 "$(dirname "$0")/footprint_nachweis.py" || { echo "Abbruch: Footprint-Nachweis fehlgeschlagen"; exit 1; }
cd "$(dirname "$0")/.."
mkdir -p build
gcc -O2 -Wall -shared -fPIC -o build/astar.so tools/astar.c
K() { tools/kicad.sh "$1" 2>&1 | grep -v -i "warn\|libeval" || true; }
drc() {
  tools/kicad.sh 'kicad-cli pcb drc --schematic-parity --severity-all --format json --output build/drc.json hw/deskhop-c.kicad_pcb' >/dev/null 2>&1 || true
  python3 - <<'PY'
import json, collections
d = json.load(open("build/drc.json"))
v = d.get("violations", []); u = d.get("unconnected_items", []); p = d.get("schematic_parity", [])
print("DRC:", dict(collections.Counter((x["type"], x["severity"]) for x in v)), "| nicht verbunden:", len(u), "| Parität:", len(p))
PY
}
K 'python3 tools/gen_sch.py && kicad-cli sch erc --severity-all --format json --output build/erc.json hw/deskhop-c.kicad_sch >/dev/null && kicad-cli sch export netlist --output build/netlist.net hw/deskhop-c.kicad_sch >/dev/null'
K 'python3 tools/gen_pcb.py >/dev/null && PF_ITERS=${PF_ITERS:-120} python3 -u tools/router2.py > build/router2.log 2>&1; tail -1 build/router2.log'
K 'python3 tools/finish.py'
drc
for r in 1 2 3; do
  n=$(python3 -c 'import json;print(len(json.load(open("build/drc.json"))["unconnected_items"]))')
  [ "$n" = "0" ] && break
  K 'python3 tools/finish.py --fanout'
  drc
done
