#!/usr/bin/env python3
"""Prüft jeden eigenen Footprint (hw/lib/deskhop.pretty) gegen die Datenblattmaße in hw/lib/datenblatt_nachweis.csv.

Hintergrund: Rev. C2 wurde mit einem Wandler-Footprint bestellt, dessen Körper mittig um die Stiftreihe lag;
laut Datenblatt sitzt die Reihe 0,7 mm vor der Rückseite. Die DRC prüft nur gegen den Footprint selbst und
konnte den Fehler deshalb nicht finden. Dieses Skript ist die unabhängige Gegenprüfung.

Geprüft: Eintrag vorhanden, F.Fab-Körper = Datenblattkörper (±0,05), F.CrtYd umschließt Körper und Pads mit
≥ 0,25 mm, Padnummern/-lagen/-bohrungen = Datenblatt. Exitcode 1 bei jeder Abweichung.
"""
import csv, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "hw", "lib", "deskhop.pretty")
TAB = os.path.join(ROOT, "hw", "lib", "datenblatt_nachweis.csv")
TOL = 0.05

def rects(txt, layer):
    out = []
    for m in re.finditer(r'\(fp_rect \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\).*?\(layer "%s"\)' % re.escape(layer), txt):
        x0, y0, x1, y1 = map(float, m.groups())
        out.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
    return out

def pads(txt):
    res = {}
    for m in re.finditer(r'\(pad "(\w+)" (\w+) \w+ \(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\) \(size ([\d.]+) ([\d.]+)\)(?: \(drill ([\d.]+)\))?', txt):
        n, kind, x, y, sx, sy, dr = m.groups()
        res[n] = (float(x), float(y), float(sx), float(sy), float(dr) if dr else None)
    return res

fehler = []
tab = {r["footprint"]: r for r in csv.DictReader(open(TAB, encoding="utf-8"))}
for f in sorted(os.listdir(LIB)):
    if not f.endswith(".kicad_mod"):
        continue
    name = f[:-10]; txt = open(os.path.join(LIB, f), encoding="utf-8").read()
    r = tab.get(name)
    if not r:
        fehler.append(f"{name}: kein Datenblattnachweis in datenblatt_nachweis.csv"); continue
    if not r["quelle"].strip() or not r["geprueft"].strip():
        fehler.append(f"{name}: Quelle oder Prüfdatum fehlt")
    body = tuple(float(r[k]) for k in ("koerper_x0", "koerper_y0", "koerper_x1", "koerper_y1"))
    fab = rects(txt, "F.Fab")
    if not any(all(abs(a - b) <= TOL for a, b in zip(fr, body)) for fr in fab):
        fehler.append(f"{name}: F.Fab-Körper {fab} ≠ Datenblatt {body}")
    soll = {}
    for p in r["pads"].split(";"):
        n, v = p.split(":"); v = [float(x) for x in v.split(",")]
        soll[n] = v
    ist = pads(txt)
    if set(soll) != set(ist):
        fehler.append(f"{name}: Pads {sorted(ist)} ≠ Datenblatt {sorted(soll)}")
    for n, v in soll.items():
        if n not in ist: continue
        x, y, sx, sy, dr = ist[n]
        if abs(x - v[0]) > TOL or abs(y - v[1]) > TOL:
            fehler.append(f"{name}: Pad {n} bei ({x},{y}) statt ({v[0]},{v[1]})")
        if len(v) > 2 and (dr is None or abs(dr - v[2]) > TOL):
            fehler.append(f"{name}: Pad {n} Bohrung {dr} statt {v[2]}")
    cy = rects(txt, "F.CrtYd")
    if len(cy) != 1:
        fehler.append(f"{name}: genau ein F.CrtYd-Rechteck erwartet, gefunden {len(cy)}")
    else:
        c = cy[0]; m = 0.25 - 1e-6
        pts = [(body[0], body[1]), (body[2], body[3])]
        for x, y, sx, sy, _ in ist.values():
            pts += [(x - sx / 2, y - sy / 2), (x + sx / 2, y + sy / 2)]
        for x, y in pts:
            if not (c[0] <= x - m and x + m <= c[2] and c[1] <= y - m and y + m <= c[3]):
                fehler.append(f"{name}: F.CrtYd {c} umschließt ({x},{y}) nicht mit 0,25 mm"); break
    print(f"{name}: geprüft gegen {r['quelle'][:60]}…")
if fehler:
    print("FEHLER:"); [print("  " + x) for x in fehler]; sys.exit(1)
print("Footprint-Nachweis: alle eigenen Footprints stimmen mit dem Datenblatt überein.")
