#!/usr/bin/env python3
"""Vergleicht die aus dem Schaltplan exportierte Netzliste mit hw/design.py (Pin für Pin)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "hw")]
from sexp import parse, find, find1
import design
net = parse(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "netlist.net")).read())
got = {}
for n in find(find1(net, "nets"), "net"):
    name = find1(n, "name")[1].lstrip("/")
    for nd in find(n, "node"):
        ref, pin = find1(nd, "ref")[1], find1(nd, "pin")[1]
        if ref.startswith("#"): continue
        got[(ref, pin)] = None if name.startswith("unconnected-") else name
want = {(c["ref"], p): n for c in design.COMPONENTS for p, n in c["nets"].items()}
err = [f"{k}: Schaltplan {got.get(k, '-')} / Entwurf {v}" for k, v in want.items() if got.get(k, "fehlt") != v and not (v is None and k not in got)]
err += [f"{k}: nur im Schaltplan ({v})" for k, v in got.items() if k not in want and v]
print("Pins verglichen:", len(want), "Abweichungen:", len(err)); print("\n".join(err[:30]))
sys.exit(1 if err else 0)
