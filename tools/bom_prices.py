#!/usr/bin/env python3
"""Fragt für jede LCSC-Nummer aus hw/design.py Lagerstand, Bibliothekstyp und Staffelpreise bei JLCPCB ab
(nur lesend) und schreibt build/preise.json. Preise sind Momentaufnahmen, keine Zusagen."""
import json, os, sys, time, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hw"))
sys.path.insert(0, os.path.dirname(__file__))
import design, jlc
out = {"abgefragt": datetime.datetime.now().isoformat(timespec="seconds"), "teile": {}}
for key, p in design.PARTS.items():
    c = p[5]
    if not c:
        continue
    hit = None
    for x in jlc.search(c, 5):
        if x["c"] == c:
            hit = x; break
    out["teile"][c] = hit or {"c": c, "fehlt": True}
    print(c, (hit or {}).get("lib"), (hit or {}).get("stock"), (hit or {}).get("mpn"), (hit or {}).get("price"))
    time.sleep(0.5)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "build", "preise.json"), "w"), indent=1, ensure_ascii=False)
