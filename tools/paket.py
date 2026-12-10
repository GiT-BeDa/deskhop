#!/usr/bin/env python3
"""Erzeugt release/SHA256SUMS und release/INHALT.md (Inventar mit Größe, Prüfsumme, Zweck und Evidenzstufe)."""
import os, hashlib, json, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, "release")

ZWECK = [
    ("fertigung/gerber_jlc.zip", "Gerber + Bohrdaten für JLCPCB (Upload)", "aus KiCad exportiert, DRC siehe Prüfbericht"),
    ("fertigung/gerber/", "Einzeldateien Gerber/Excellon/Bohrplan", "exportiert"),
    ("fertigung/bom_jlc.csv", "Stückliste im JLC-Format (LCSC-Nummern)", "aus Entwurfsquelle erzeugt"),
    ("fertigung/cpl_jlc.csv", "Bestückungsdaten (Pick&Place)", "erzeugt; Drehlagen in JLC-Vorschau prüfen"),
    ("doku/schaltplan.pdf", "Schaltplan", "ERC geprüft"),
    ("doku/bestueckung_oben.pdf", "Bestückungsansicht", "exportiert"),
    ("doku/kupfer_", "Kupferlagen als PDF", "exportiert"),
    ("doku/ansicht_", "3D-Ansichten", "gerendert"),
    ("doku/deskhop-c.step", "3D-Modell", "exportiert"),
    ("firmware/", "Firmware-Abbilder (UF2/BIN/ELF)", "kompiliert, nicht auf Hardware getestet"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


files = []
for d, _, fs in os.walk(REL):
    for f in fs:
        p = os.path.join(d, f)
        r = os.path.relpath(p, REL)
        if r in ("SHA256SUMS", "INHALT.md"):
            continue
        files.append(r)
files.sort()
sums = [(r, sha(os.path.join(REL, r)), os.path.getsize(os.path.join(REL, r))) for r in files]
open(os.path.join(REL, "SHA256SUMS"), "w").write("".join(f"{h}  {r}\n" for r, h, _ in sums))

drc = json.load(open(os.path.join(ROOT, "build", "drc.json")))
err = sum(1 for x in drc["violations"] if x["severity"] == "error")
unc = len(drc["unconnected_items"]); par = len(drc["schematic_parity"])
L = ["# DeskHop-C Rev. C1 – Paketinhalt\n",
     f"Stand: {datetime.date.today().isoformat()}. Prüfsummen: `SHA256SUMS` (prüfen mit `sha256sum -c SHA256SUMS`).\n",
     "## Status\n",
     f"- Leiterplatte: DRC {err} Fehler, {unc} nicht verbundene Elemente, {par} Paritätsabweichungen (KiCad 9, Details `docs/pruefbericht.md`).",
     "- Bestellreife: **Erstmuster-bestellfähig nur, wenn die drei Werte oben 0 sind** und die Drehlagen in der JLC-Vorschau geprüft wurden.",
     "- Gemessen: nichts. Keine Hardware gefertigt; alle Aussagen sind berechnet, simuliert, kompiliert oder geometrisch geprüft.",
     "- Bestellung: nicht ausgelöst.\n",
     "## Dateien\n", "| Datei | Größe | SHA256 (Anfang) | Zweck | Stand |", "|---|---|---|---|---|"]
for r, h, s in sums:
    z = next(((a, b) for k, a, b in ZWECK if r.startswith(k)), ("", ""))
    L.append(f"| `{r}` | {s:,} B | `{h[:12]}` | {z[0]} | {z[1]} |".replace(",", "."))
open(os.path.join(REL, "INHALT.md"), "w").write("\n".join(L) + "\n")
print(f"{len(sums)} Dateien, DRC-Fehler {err}, nicht verbunden {unc}, Parität {par}")
