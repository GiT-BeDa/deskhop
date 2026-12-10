#!/usr/bin/env python3
"""Erzeugt JLC-BOM und CPL aus der Leiterplatte (läuft im KiCad-Container).
Drehungen werden nach tools/jlc_korrekturen.csv an die Lage der JLC-Bibliotheksfootprints angepasst (Erfahrungswerte,
Quelle je Zeile); zusätzlich entsteht release/fertigung/drehlagen_pruefliste.md für die Kontrolle in der JLC-Vorschau."""
import os, sys, csv, re, math, collections
import pcbnew
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import design
OUT = os.path.join(ROOT, "release", "fertigung")
os.makedirs(OUT, exist_ok=True)
board = pcbnew.LoadBoard(os.path.join(ROOT, "hw", "deskhop-c.kicad_pcb"))
part_of = {c["ref"]: c["part"] for c in design.COMPONENTS}
ox = board.GetDesignSettings().GetAuxOrigin()
bb = board.GetBoardEdgesBoundingBox()
x0, y1 = bb.GetLeft(), bb.GetBottom()
groups = collections.OrderedDict()
cpl = []
pruef = []
KORR = list(csv.DictReader(open(os.path.join(ROOT, "tools", "jlc_korrekturen.csv"))))
for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
    ref = fp.GetReference()
    key = part_of.get(ref)
    if key is None:
        continue
    sym, foot, val, mpn, maker, lcsc = design.PARTS[key]
    if not lcsc:
        continue          # Prüfpunkte, Bohrungen: nicht bestückt
    groups.setdefault(key, []).append(ref)
    p = fp.GetPosition()
    fpname = str(fp.GetFPID().GetLibItemName())
    k = next((r for r in KORR if re.search(r["Muster"], fpname)), None)
    if k is None:
        sys.exit(f"keine Drehlagenregel für {ref} ({fpname}) – tools/jlc_korrekturen.csv ergänzen")
    rot_k = fp.GetOrientationDegrees()
    a = math.radians(rot_k)
    dx, dy = float(k["Versatz X"]), float(k["Versatz Y"])
    X = pcbnew.ToMM(p.x - x0) + dx * math.cos(a) - dy * math.sin(a)
    Y = pcbnew.ToMM(y1 - p.y) + dx * math.sin(a) + dy * math.cos(a)
    rot = (rot_k + float(k["Drehung"])) % 360
    cpl.append([ref, f"{X:.3f}mm", f"{Y:.3f}mm", "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom", f"{rot:.1f}"])
    pruef.append((ref, fpname, rot_k % 360, rot, k))
with open(os.path.join(OUT, "bom_jlc.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Manufacturer", "MPN", "Quantity"])
    for key, refs in groups.items():
        sym, foot, val, mpn, maker, lcsc = design.PARTS[key]
        # JLC liest die BOM nicht als UTF-8 (aus „ä“ wurde „盲“): nur ASCII schreiben
        val = val.translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss", "Ω": "R"}))
        assert val.isascii(), f"Nicht-ASCII im BOM-Kommentar: {val!r}"
        w.writerow([val, ",".join(refs), foot.split(":")[1], lcsc, maker, mpn, len(refs)])
with open(os.path.join(OUT, "cpl_jlc.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(cpl)
print("BOM-Zeilen", len(groups), "CPL-Zeilen", len(cpl))
L = ["# Drehlagen-Prüfliste für die JLC-Bestückungsvorschau\n",
     "Erzeugt von `tools/gen_fab.py`. Die CPL-Drehung = KiCad-Drehung + Korrektur aus `tools/jlc_korrekturen.csv`.",
     "Die Korrekturen sind Erfahrungswerte bzw. ungeprüft (Spalte Sicherheit); **jede Zeile in der JLC-Vorschau abhaken**:",
     "Pin-1-Markierung des Bauteilbilds muss auf der Pin-1-Markierung des Bestückungsdrucks/Pads liegen, gepolte Teile",
     "(LED: Kathode, Module: Pin 1 = eckiges Pad) richtig herum. Falsche Teile in der Vorschau drehen oder in",
     "`tools/jlc_korrekturen.csv` korrigieren und `tools/export.sh` erneut ausführen.\n",
     "| ✓ | Bauteile (KiCad-Drehung → CPL-Drehung) | Footprint | Korrektur | Sicherheit | Quelle |", "|---|---|---|---|---|---|"]
grp = collections.OrderedDict()
for ref, fpn, rk, rc, k in pruef:
    grp.setdefault((fpn, k["Drehung"], k["Sicherheit"], k["Quelle"]), []).append((ref, rk, rc))
for (fpn, kd, si, q), lst in grp.items():
    refs = ", ".join(f"{r} ({rk:.0f}°→{rc:.0f}°)" for r, rk, rc in lst)
    L.append(f"| ☐ | {refs} | {fpn} | {kd}° | {si} | {q} |")
open(os.path.join(OUT, "drehlagen_pruefliste.md"), "w").write("\n".join(L) + "\n")

