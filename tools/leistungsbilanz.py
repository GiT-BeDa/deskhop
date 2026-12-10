#!/usr/bin/env python3
"""Leistungsbilanz DeskHop-C (berechnet, nicht gemessen). Schreibt docs/leistungsbilanz.md.
Alle Eingangswerte sind Annahmen bzw. Datenblattwerte; jede Zeile nennt ihre Quelle."""
import os

def domain_3v3(rp, flash, iso, led):
    return rp + flash + iso + led

FALL = {
    "typisch": dict(rp=30, flash=4, iso=3, led=3.0, dev=50, eta=0.80, vbus=5.0, mod_vout=5.0),
    "ungünstig": dict(rp=50, flash=15, iso=5, led=3.0, dev=100, eta=0.70, vbus=4.75, mod_vout=5.4),
}
PRELOAD_R = 235.0       # 2 x 470 Ohm parallel am Modulausgang (Mindestlast F0505S-1WR3: 20 mA)
LIMIT = 500.0           # mA, USB-2.0-Port nach Enumeration

rows = []
for name, f in FALL.items():
    i3 = domain_3v3(f["rp"], f["flash"], f["iso"], f["led"])
    # Domäne B (ohne eigenen PC) aus dem Modul: 3V3-Last (Linearregler: gleicher Strom) + Gerät am USB-A
    ib = i3 + f["dev"]
    ipre = f["mod_vout"] / PRELOAD_R * 1000
    p_out = f["mod_vout"] * (ib + ipre) / 1000      # W am Modulausgang (vor dem 5-V-Klemmregler)
    p_in = p_out / f["eta"]
    i_mod_in = p_in / f["vbus"] * 1000
    ia = i3 + f["dev"] + i_mod_in
    rows.append((name, f, i3, ib, ipre, p_out, p_in, i_mod_in, ia, LIMIT - ia))

L = []
L.append("# Leistungsbilanz DeskHop-C (Rev. C2)\n")
L.append("Status: **berechnet** (Skript `tools/leistungsbilanz.py`), **nicht gemessen**. Annahmen siehe Tabelle; Messplan in `docs/inbetriebnahme.md`.\n")
L.append("Betrachtet wird der kritische Fall: nur PC A ist angeschlossen und versorgt beide Domänen; an jedem USB-A-Anschluss hängt ein Gerät (Tastatur an A, Maus an B oder umgekehrt).\n")
L.append("| Größe | typisch | ungünstig | Quelle/Annahme |\n|---|---:|---:|---|")
names = [("RP2040 inkl. PIO-USB, 120 MHz [mA]", "rp", "Annahme nach RP2040-Datenblatt (Kap. Stromaufnahme) + Reserve"),
         ("Flash W25Q16JV aktiv [mA]", "flash", "Datenblatt W25Q16JV, Lesen 4–15 mA"),
         ("ISO7721 eine Seite bei 3,7 Mbit/s [mA]", "iso", "Datenblatt ISO7721 (Versorgungsstrom je Seite)"),
         ("LED (3,3 V − 1,9 V)/470 Ω [mA]", "led", "berechnet"),
         ("Gerät am USB-A (Tastatur bzw. Maus) [mA]", "dev", "Annahme; 100 mA = eine USB-Lasteinheit"),
         ("Wirkungsgrad F0505S-1WR3 bei Teillast", "eta", "Datenblatt: 85–88 % bei Volllast, Teillast schlechter → Annahme"),
         ("VBUS am Eingang [V]", "vbus", "USB 2.0: 4,75–5,25 V am Host"),
         ("Modulausgang vor Klemmregler [V]", "mod_vout", "Datenblatt: ±15 % Toleranz, Lastregelung bis 12 %")]
for label, k, src in names:
    L.append(f"| {label} | {rows[0][1][k]} | {rows[1][1][k]} | {src} |")
labels = [("3,3-V-Strom je Domäne [mA]", 2), ("Last Domäne B aus Modul [mA]", 3), ("Grundlast 2×470 Ω [mA]", 4),
          ("Leistung Modulausgang [W]", 5), ("Leistung Moduleingang [W]", 6), ("Strom Moduleingang aus VBUS A [mA]", 7),
          ("**Gesamtstrom aus PC A [mA]**", 8), ("**Reserve bis 500 mA [mA]**", 9)]
for label, idx in labels:
    a, b = rows[0][idx], rows[1][idx]
    fmt = (lambda v: f"{v:.2f}") if idx in (5, 6) else (lambda v: f"{v:.0f}")
    L.append(f"| {label} | {fmt(a)} | {fmt(b)} | berechnet |")
L.append("")
L.append(f"Bewertung: typisch reichlich Reserve; im ungünstigen Fall (beide Geräte 100 mA, schlechter Wirkungsgrad, 4,75 V) bleiben rechnerisch nur ~{rows[1][9]:.0f} mA. Geräte mit mehr als 100 mA (z. B. beleuchtete Tastaturen) sind im Ein-PC-Betrieb nicht abgedeckt.\n")
L.append("## Strombegrenzung und Schutz\n")
L.append("- SY6280AAC: I_lim = 6800 V / R_ISET; mit 15 kΩ → 0,45 A (Datenblatt-Formel, Toleranz laut Datenblatt). Je Domäne begrenzt einer den USB-A-Anschluss, einer die Modulspeisung.")
L.append("- Ein PC-Port kann damit rechnerisch höchstens ~0,45 A (Port) + 0,45 A (Modul) liefern müssen, bevor die Schalter begrenzen; die Firmware schaltet zusätzlich bei SYS < 4,3 V für > 100 ms den Port ab (Wiederversuch nach 2 s).")
L.append("- Rückspeisung: TPS2116 blockiert Rückstrom zu VIN1/VIN2 (RCB), SY6280 blockiert im ausgeschalteten Zustand Rückstrom; der Wandler wird nur aus dem eigenen VBUS gespeist, nie aus AUX → keine Schleife A→B→A.")
L.append("- Überspannung aus dem Modul: ME6211C50 klemmt AUX auf ≤ 5,0 V (+2 % Toleranz), verträgt am Eingang aber höchstens 6,5 V (absolutes Maximum). Unterhalb der Mindestlast (F0505S-1WR3: 20 mA) ist die Modulspannung nicht spezifiziert; deshalb Grundlast 2 × 470 Ω ≈ 21 mA bei 5 V, auch wenn die versorgte Domäne gerade auf ihren eigenen PC umschaltet. Leerlaufspannung am Modulausgang beim Erstmuster messen (M8a).")
L.append("")
L.append("## Spannung am USB-A-Gerät der gespeisten Domäne (ungünstig)\n")
L.append("Modul 4,25 V (−15 %) → Klemmregler (Dropout ~0,1 V) → TPS2116 (~50 mΩ) → SY6280 (~0,1 Ω) → Gerät: ca. 4,1 V. "
         "Das liegt unter 4,4 V (USB-Mindestwert am Gerät für Low-Power). Typisch (Modul 5,0 V) ergeben sich ca. 4,85 V. "
         "Die Exemplarstreuung der Module ist deshalb beim Erstmuster zu messen (Messpunkt M4/M5 im Prüfplan). "
         "Gegenmaßnahme bei zu niedrigen Werten: offen (geregeltes isoliertes Modul gleicher Bauform suchen; nicht geprüft).")
L.append("")
L.append("## Zwei-PC-Betrieb\n")
L.append("Jede Domäne versorgt sich selbst aus ihrem PC (TPS2116 bevorzugt VIN1); beide Wandler sind aus (Firmware), Strom je PC ≈ 3,3-V-Last + eigenes Gerät (typ. ~90 mA, ungünstig ~170 mA).")
open(os.path.join(os.path.dirname(__file__), "..", "docs", "leistungsbilanz.md"), "w").write("\n".join(L) + "\n")
for r in rows:
    print(r[0], f"A gesamt {r[8]:.0f} mA, Reserve {r[9]:.0f} mA, Modul-Eingang {r[7]:.0f} mA")
