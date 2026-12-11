#!/usr/bin/env python3
"""Kostenaufstellung Bauteile (aus hw/design.py und build/preise.json). Schreibt docs/kosten.md.
Es wird bewusst keine Gesamtsumme inkl. Leiterplatte/Bestückung/Versand gebildet: diese Posten sind nicht abgefragt."""
import json, os, sys, collections, math
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "hw"))
import design
pre = json.load(open(os.path.join(ROOT, "build", "preise.json")))
cnt = collections.Counter(c["part"] for c in design.COMPONENTS)
SERIEN = [5, 10, 20, 30]

def unit(prices, qty):
    best = prices[0][1]
    for start, pr in prices:
        if qty >= start:
            best = pr
    return best

L = ["# Kostenaufstellung DeskHop-C (Rev. C3)\n",
     f"Bauteilpreise: JLCPCB-Teilekatalog, abgefragt {pre['abgefragt']} (Momentaufnahme, USD, ohne Steuern/Zoll/Versand). "
     "Staffelpreis jeweils für die Gesamtmenge der Serie. Status: **berechnet aus abgefragten Katalogpreisen**.\n",
     "| Teil | Hersteller-Nr. | LCSC | JLC-Typ | Lager | Stk/Platine | " + " | ".join(f"USD je Platine bei {n} Stk" for n in SERIEN) + " |",
     "|---|---|---|---|---:|---:|" + "---:|" * len(SERIEN)]
sums = [0.0] * len(SERIEN)
ext = []
for key, n in sorted(cnt.items(), key=lambda kv: -kv[1]):
    p = design.PARTS[key]
    lc = p[5]
    if not lc:
        L.append(f"| {key} | – | – | – | – | {n} | " + " | ".join("–" for _ in SERIEN) + " |")
        continue
    x = pre["teile"][lc]
    per = []
    for i, s in enumerate(SERIEN):
        u = unit(x["price"], n * s)
        sums[i] += u * n
        per.append(f"{u * n:.3f}")
    if x.get("lib") != "base":
        ext.append(lc)
    L.append(f"| {p[2]} | {x['mpn']} | {lc} | {'Basic' if x.get('lib') == 'base' else 'Extended'} | {x['stock']} | {n} | " + " | ".join(per) + " |")
L.append(f"| **Summe Bauteile je Platine** | | | | | {sum(n for k, n in cnt.items() if design.PARTS[k][5])} | " + " | ".join(f"**{v:.2f}**" for v in sums) + " |")
L.append("")
L.append("## Weitere Kostenposten (nicht abgefragt, daher ohne Betrag)\n")
L.append(f"- Rüstgebühr für Extended-Teile: {len(ext)} verschiedene Extended-Teile ({', '.join(ext)}). JLC berechnet je Extended-Teil und Auftrag eine Rüstgebühr; Höhe im Angebot prüfen.")
L.append("- Leiterplatte 2 Lagen, 60 × 54 mm, 1,6 mm FR-4, HASL bleifrei: Preis laut JLC-Angebot.")
L.append("- Bestückung einseitig (Oberseite), inkl. THT-Teile (Module PS301/PS302, USB-A-Schirmlaschen je nach Bauteil): Preis laut Angebot; THT-Löten kann gesondert berechnet werden.")
L.append("- Versand, Einfuhrumsatzsteuer, Zoll: nicht bestimmt.")
L.append("")
L.append("## Einordnung\n")
L.append("Kostentreiber sind RP2040 + Flash (×2), die beiden isolierten Wandler und der Digitalisolator. "
         "Mögliche Einsparung: ME6211C33 durch den Basic-Typ XC6206P332MR (C5446) ersetzen (spart je eine Extended-Rüstgebühr, erfordert anderes Gehäuse SOT-23-3 und neue Leiterbahnführung) – nicht umgesetzt.")
open(os.path.join(ROOT, "docs", "kosten.md"), "w").write("\n".join(L) + "\n")
print(sums, len(ext))
