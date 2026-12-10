#!/bin/bash
# Routing in mehreren Varianten parallel (je ein CPU-Kern): unterschiedliche Netzreihenfolge (PF_SEED).
# Jede Variante: router2 -> finish (Massevias, Füllung) -> DRC -> Nacharbeit offener Masseanbindungen -> DRC.
# Übernommen wird die Variante mit den wenigsten DRC-Fehlern, dann den wenigsten offenen Verbindungen.
# Voraussetzung: hw/deskhop-c.kicad_pcb frisch aus gen_pcb.py (unverlegt).
set -euo pipefail
cd "$(dirname "$0")/.."
N=${PF_VARIANTS:-6}
V=${VAR:-build/var}            # Arbeitsordner der Varianten
B=${BASE:-hw/deskhop-c.kicad_pcb}   # unverlegte Basis
OFF=${SEED_OFF:-0}
[ "$OFF" = 0 ] && rm -rf $V
mkdir -p $V
cp $B $V/basis.kicad_pcb 2>/dev/null || true
for k in $(seq $OFF $((OFF + N - 1))); do
  d=$V/v$k; mkdir -p $d
  cp $V/basis.kicad_pcb $d/deskhop-c.kicad_pcb
  cp hw/deskhop-c.kicad_pro hw/deskhop-c.kicad_dru hw/deskhop-c.kicad_sch hw/fp-lib-table hw/sym-lib-table $d/
  ln -s ../../../hw/lib $d/lib
  (
    E="PCB_FILE=/p/$d/deskhop-c.kicad_pcb ROUTING_JSON=/p/$d/routing.json DRC_JSON=/p/$d/drc.json PF_SEED=$k PF_ITERS=${PF_ITERS:-120} GND_ROUNDS=${GND_ROUNDS:-4} PF_ITERS2=${PF_ITERS2:-40}"
    tools/kicad.sh "$E python3 -u tools/router2.py > $d/router2.log 2>&1; $E python3 tools/finish.py > $d/finish.log 2>&1;
      kicad-cli pcb drc --schematic-parity --severity-all --format json --output $d/drc.json $d/deskhop-c.kicad_pcb >/dev/null 2>&1;
      for r in 1 2; do $E python3 tools/finish.py --fanout >> $d/finish.log 2>&1;
        kicad-cli pcb drc --schematic-parity --severity-all --format json --output $d/drc.json $d/deskhop-c.kicad_pcb >/dev/null 2>&1; done" >/dev/null 2>&1 || true
    echo "Variante $k fertig"
  ) &
done
wait
[ -n "${NO_PICK:-}" ] && exit 0
V=$V python3 - <<'PY'
import json, sys, shutil, glob, os
best = None
for d in sorted(glob.glob(os.environ["V"] + "/v*"), key=lambda x: int(x.rsplit("v", 1)[1])):
    k = int(d.rsplit("v", 1)[1])
    try:
        j = json.load(open(f"{d}/drc.json"))
    except Exception:
        print(f"v{k}: kein DRC-Ergebnis"); continue
    err = sum(1 for x in j["violations"] if x["severity"] == "error")
    warn = sum(1 for x in j["violations"] if x["severity"] == "warning")
    unc = len(j["unconnected_items"]); par = len(j["schematic_parity"])
    print(f"v{k}: Fehler {err}, nicht verbunden {unc}, Parität {par}, Warnungen {warn}")
    sc = (err + par, unc, warn)
    if best is None or sc < best[0]:
        best = (sc, k)
if best is None:
    sys.exit("keine Variante auswertbar")
k = best[1]; d = f"{os.environ['V']}/v{k}"
shutil.copy(f"{d}/deskhop-c.kicad_pcb", "hw/deskhop-c.kicad_pcb")
for f in ("drc.json", "routing.json", "router2.log"):
    shutil.copy(f"{d}/{f}", f"build/{f}")
print(f"übernommen: Variante v{k}")
PY
