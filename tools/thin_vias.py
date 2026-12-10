#!/usr/bin/env python3
"""Masse-Rastervias ausdünnen (KiCad-Container): Ein Rastervia (Masse-Via ohne Leitungsanschluss) bleibt nur,
wenn im Umkreis MIN_D kein anderes Masse-Via derselben Domäne steht. Entstehen dadurch Masseinseln, werden die
entfernten Vias im Bereich der Insel wieder gesetzt. Leitungen bleiben unverändert. Danach DRC laufen lassen.
Aufruf: python3 tools/thin_vias.py [Datei] [MIN_D]"""
import os, sys
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish as F
from router import VIA_D, VIA_DRILL, mm, tomm

PCB = sys.argv[1] if len(sys.argv) > 1 else "hw/deskhop-c.kicad_pcb"
MIN_D = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
b = pcbnew.LoadBoard(PCB)
ends = set()
for t in b.GetTracks():
    if not isinstance(t, pcbnew.PCB_VIA):
        for p in (t.GetStart(), t.GetEnd()):
            ends.add((t.GetNetname(), p.x // 10000, p.y // 10000))
vias = [t for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname().startswith("GND")]
grid = [v for v in vias if (v.GetNetname(), v.GetPosition().x // 10000, v.GetPosition().y // 10000) not in ends]
anchor = [(v.GetNetname(), tomm(v.GetPosition().x), tomm(v.GetPosition().y)) for v in vias if v not in grid]
def islands():
    F.fill(b)
    res = []
    for net in ("GND_A", "GND_B"):
        frags, comps, extra = F.zone_components(b, net)
        for c in comps[1:]:
            if not any(k >= len(frags) and extra[k][0] == "pad" for k in c):
                continue          # Kupferrest ohne Pad: für die DRC ohne Belang
            bbs = [frags[k][1].BBox() for k in c if k < len(frags)]
            bbs += [extra[k][1].GetBoundingBox() for k in c if k >= len(frags)]
            res.append((net, min(tomm(q.GetLeft()) for q in bbs), min(tomm(q.GetTop()) for q in bbs),
                        max(tomm(q.GetRight()) for q in bbs), max(tomm(q.GetBottom()) for q in bbs)))
    return res

base = islands()          # Vergleich: Befund der Prüfung im Ausgangszustand (DRC dort 0 offen)
print(f"Ausgangszustand: Inseln laut Prüfung {len(base)}", flush=True)

def new_islands():
    return [i for i in islands() if not any(i[0] == q[0] and i[1] < q[3] and q[1] < i[3] and i[2] < q[4] and q[2] < i[4] for q in base)]

grid.sort(key=lambda v: (v.GetPosition().y, v.GetPosition().x))
kept, removed = list(anchor), []
for v in grid:
    n, x, y = v.GetNetname(), tomm(v.GetPosition().x), tomm(v.GetPosition().y)
    if any(k[0] == n and (k[1] - x) ** 2 + (k[2] - y) ** 2 < MIN_D ** 2 for k in kept):
        removed.append((n, x, y, tomm(v.GetWidth(pcbnew.F_Cu)), tomm(v.GetDrill())))
        b.Delete(v)
    else:
        kept.append((n, x, y))
print(f"Rastervias: {len(grid)}, entfernt {len(removed)}, Masse-Vias mit Leitung {len(anchor)}", flush=True)

for rnd in range(6):
    isl = new_islands()
    print(f"Runde {rnd}: Inseln {len(isl)}", flush=True)
    if not isl:
        break
    back = [r for r in removed if any(r[0] == n and x0 - 1 <= r[1] <= x1 + 1 and y0 - 1 <= r[2] <= y1 + 1 for n, x0, y0, x1, y1 in isl)]
    if not back:          # Insel ohne entfernte Vias in der Nähe: alle zurück (Ausgangszustand)
        back = list(removed)
    for r in back:
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(r[1]), mm(r[2])))
        v.SetWidth(mm(r[3])); v.SetDrill(mm(r[4])); v.SetNet(b.FindNet(r[0])); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        b.Add(v); removed.remove(r)
    print(f"  zurückgesetzt {len(back)}", flush=True)
else:
    sys.exit("Inseln bleiben – Datei nicht gespeichert")
b.Save(PCB)
print(f"Ergebnis: {len(removed)} Rastervias entfernt, gespeichert", flush=True)
