#!/bin/bash
# Fertigungs- und Dokumentationsexport (KiCad 9 im Container). Aufruf aus dem Projektverzeichnis.
set -euo pipefail
python3 "$(dirname "$0")/footprint_nachweis.py" || { echo "Abbruch: Footprint-Nachweis fehlgeschlagen"; exit 1; }
cd "$(dirname "$0")/.."
tools/kicad.sh '
set -e
R=release; F=$R/fertigung; D=$R/doku
rm -rf $F $D; mkdir -p $F/gerber $D
kicad-cli pcb export gerbers --output $F/gerber/ --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
   --subtract-soldermask --use-drill-file-origin hw/deskhop-c.kicad_pcb >/dev/null
kicad-cli pcb export drill --output $F/gerber/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2 \
   --drill-origin plot hw/deskhop-c.kicad_pcb >/dev/null
python3 tools/gen_fab.py
kicad-cli sch export pdf --output $D/schaltplan.pdf hw/deskhop-c.kicad_sch >/dev/null
kicad-cli pcb export pdf --output $D/bestueckung_oben.pdf --layers F.Fab,F.SilkS,Edge.Cuts --mode-single --include-border-title hw/deskhop-c.kicad_pcb >/dev/null
kicad-cli pcb export pdf --output $D/kupfer_oben.pdf --layers F.Cu,Edge.Cuts --mode-single hw/deskhop-c.kicad_pcb >/dev/null
kicad-cli pcb export pdf --output $D/kupfer_unten.pdf --layers B.Cu,Edge.Cuts --mode-single --mirror hw/deskhop-c.kicad_pcb >/dev/null
kicad-cli pcb render --output $D/ansicht_oben.png --side top --width 1600 --height 1400 --quality high hw/deskhop-c.kicad_pcb >/dev/null 2>&1 || echo "3D-Ansicht oben: Fehler"
kicad-cli pcb render --output $D/ansicht_unten.png --side bottom --width 1600 --height 1400 --quality high hw/deskhop-c.kicad_pcb >/dev/null 2>&1 || echo "3D-Ansicht unten: Fehler"
kicad-cli pcb export step --output $D/deskhop-c.step --subst-models --no-dnp hw/deskhop-c.kicad_pcb >/dev/null 2>&1 || echo "STEP: Fehler"
cd $F && rm -f gerber.zip && python3 -c "
import zipfile,os
z=zipfile.ZipFile(\"gerber_jlc.zip\",\"w\",zipfile.ZIP_DEFLATED)
for f in sorted(os.listdir(\"gerber\")): z.write(os.path.join(\"gerber\",f),f)
z.close()"
'
ls -la release/fertigung release/fertigung/gerber release/doku
