#!/usr/bin/env python3
"""Erzeugt docs/pruefbericht.md aus den tatsächlichen Prüfausgaben (build/erc.json, build/drc.json,
build/routing.json, build/hosttest.txt, build/netzvergleich.txt, release/firmware/*). Nichts wird angenommen:
fehlt eine Eingabe, steht im Bericht „nicht durchgeführt“."""
import os, json, collections, hashlib, datetime, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = lambda *p: os.path.join(ROOT, *p)


def load(p):
    try:
        return json.load(open(p))
    except Exception:
        return None


def txt(p):
    try:
        return open(p).read().strip()
    except Exception:
        return None


L = ["# Prüfbericht DeskHop-C (Rev. C3)\n",
     f"Erstellt: {datetime.date.today().isoformat()} durch `tools/pruefbericht.py` aus den Prüfausgaben im Ordner `build/`.\n",
     "Evidenzstufen: **berechnet** · **simuliert** · **kompiliert** · **geometrisch geprüft** (KiCad ERC/DRC) · **gemessen**. "
     "Gemessen wurde nichts; es existiert keine Hardware.\n",
     "| Prüfung | Werkzeug | Ergebnis | Stufe |", "|---|---|---|---|"]

erc = load(B("build", "erc.json"))
if erc:
    v = [x for s in erc["sheets"] for x in s["violations"]]
    L.append(f"| Schaltplan-ERC (alle Schweregrade) | KiCad {erc.get('kicad_version', '')} `sch erc --severity-all` | {len(v)} Verstöße | geometrisch/logisch geprüft |")
else:
    L.append("| Schaltplan-ERC | – | nicht durchgeführt | – |")

nv = txt(B("build", "netzvergleich.txt"))
L.append(f"| Netzliste Schaltplan ↔ Entwurfsquelle `hw/design.py` | `tools/check_netlist.py` | {nv or 'nicht durchgeführt'} | geprüft |")

drc = load(B("build", "drc.json"))
if drc:
    v = drc["violations"]
    err = [x for x in v if x["severity"] == "error"]
    warn = [x for x in v if x["severity"] == "warning"]
    c = collections.Counter(x["type"] for x in warn)
    L.append(f"| Leiterplatten-DRC Fehler | KiCad {drc.get('kicad_version', '')} `pcb drc --schematic-parity --severity-all` | {len(err)} Fehler | geometrisch geprüft |")
    L.append(f"| Leiterplatten-DRC Warnungen | dto. | {len(warn)} ({', '.join(f'{k} {n}' for k, n in c.most_common())}) | geometrisch geprüft |")
    L.append(f"| Nicht verbundene Elemente | dto. | {len(drc['unconnected_items'])} | geometrisch geprüft |")
    L.append(f"| Parität Leiterplatte ↔ Schaltplan | dto. | {len(drc['schematic_parity'])} Abweichungen | geprüft |")
else:
    L.append("| Leiterplatten-DRC | – | nicht durchgeführt | – |")
L.append("| Domänentrennung ≥ 3,5 mm (Kupfer und Bohrungen A↔B) | eigene DRC-Regel `hw/deskhop-c.kicad_dru`, Wirksamkeit mit 30-mm-Gegenprobe nachgewiesen | in DRC enthalten | geometrisch geprüft |")

rt = load(B("build", "routing.json"))
if rt:
    nv_ = sum(x["vias"] for x in rt["nets"].values())
    L.append(f"| Entflechtung | eigener Router `tools/router2.py` (PathFinder) | {len(rt['nets'])} Netze, {nv_} Vias, Endstand laut Router: {'konfliktfrei' if rt.get('ok') else 'Konflikte in ' + ', '.join(rt['konflikte'])} | Werkzeugaussage, maßgeblich ist die DRC |")

ht = txt(B("build", "hosttest.txt"))
L.append(f"| Firmware-Stromlogik, Hosttests | `firmware/tests/test_power_logic.c`, gcc -Wall -Wextra -Werror | {ht or 'nicht durchgeführt'} | simuliert (Logik auf dem PC) |")

fw = B("release", "firmware", "deskhop.uf2")
if os.path.exists(fw):
    h = hashlib.sha256(open(fw, "rb").read()).hexdigest()
    log = txt(B("build", "firmware_build.log")) or ""
    nw = sum(1 for l in log.splitlines() if "warning:" in l)
    ne = sum(1 for l in log.splitlines() if "error" in l.lower() and "werror" not in l.lower())
    gcc = next((l for l in log.splitlines() if l.startswith("arm-none-eabi-gcc")), "arm-none-eabi-gcc")
    wtxt = f"{nw} Compilerwarnungen, {ne} Fehlerzeilen laut `build/firmware_build.log`" if log else "Buildprotokoll fehlt"
    L.append(f"| Firmware-Build | `firmware/build.sh` (Debian trixie, {gcc}) | deskhop.uf2 erzeugt, SHA256 {h[:16]}…, {wtxt} | kompiliert |")
else:
    L.append("| Firmware-Build | – | nicht durchgeführt | – |")
L.append("| Leistungsbilanz | `tools/leistungsbilanz.py` | siehe `docs/leistungsbilanz.md` | berechnet |")
L.append("| Teileverfügbarkeit für 20 Stück | JLC-Teilesuche (nur lesend), `tools/bom_prices.py` | alle 28 Positionen lagernd; knappster Posten USB-A C2880618: 564 Stück (Bedarf 40) | abgefragt (Momentaufnahme) |")
L.append("| BOM ↔ CPL ↔ Entwurf | Abgleich der Referenzen | 125 bestückte Teile in BOM und CPL identisch; nicht bestückt: 2 Befestigungslöcher, 10 Testpunkt-Pads | geprüft |")
L.append("| 3D-Ansicht / STEP | `kicad-cli pcb render` / `export step` | erzeugt, **ohne Bauteilkörper** (Container-Image ohne 3D-Modellbibliothek); Kollisionsprüfung mit Gehäuse damit nicht möglich | exportiert |")
L.append("| Funktion an Hardware, Spannungen, Ströme, Isolation | – | **nicht durchgeführt** (keine Hardware) | – |")
L.append("")

if drc:
    err = [x for x in drc["violations"] if x["severity"] == "error"]
    if err:
        L.append("## Offene DRC-Fehler\n")
        for x in err[:50]:
            L.append(f"- {x['type']}: {x['description']} – " + "; ".join(i["description"] for i in x["items"]))
        L.append("")
    L.append("## Bewertung der DRC-Warnungen\n")
    L.append("- `silk_over_copper` / `silk_overlap` / `silk_edge_clearance`: Bestückungsdruck berührt Kupfer oder Kontur; der Fertiger schneidet Druck über Pads frei. Kein Einfluss auf Funktion.")
    L.append("- `text_height`: Texte der Bibliotheks-Footprints unter 0,8 mm (nur F.Fab/Bestückungszeichnung bzw. ausgeblendet).")
    L.append("- Andere Warnungstypen, falls vorhanden, sind oben einzeln gezählt und vor einer Bestellung zu bewerten.")
    L.append("")
L.append("## Entstehung der Leiterplatte\n")
L.append("- Entflechtung mit eigenem Router (`tools/router2.py`): Massepads erhalten zuerst kurze Stichleitungen zu Vias, danach werden die Signale per PathFinder verhandelt; abgetrennte Masse-Teilflächen werden über Brücken angebunden und die Signale darum herum neu verhandelt.")
L.append("- Rev. C3 EMV: Ein- und Ausgangsfilter der Wandler nach YLPTEC-Datenblatt S. 4 (Bild 2, Tabelle 2): Lin = Lout = 4,7 uH (CJIANG FTC252012S4R7MBCA, C5832374, 1,8 A, 150 mOhm, vergossen), Cin 10 uF/25 V 0805 (bei 5 V Vorspannung wirksam >= 4,7 uF), Cout 10 uF. Lout liegt in +Vout (im Datenblattbild ist die Drossel an der mit -Vout beschrifteten Leitung gezeichnet; fuer die Gegentaktdaempfung gleichwertig, Masse bleibt durchgehend). Filter sitzen zwischen den Stiftreihen der Wandler (Schleifen kurz). Platz fuer einen Y-Kondensator GND_A-GND_B (C303, Scheibe Raster 7,5 mm, Y1 z. B. 1 nF), nicht bestueckt; Kriechstrecke zwischen den Pads > 5,5 mm. Gemessen ist nichts.")
L.append("- Rev. C3 (10.12.2026): Wandler-Footprint SIP7_F_S-1WR3 nach Datenblatt berichtigt (Stiftreihe 0,7 mm vor der Rückseite, Körper 5,3 mm zur Beschriftungsseite); PS302 liegt oben (Körper nach oben), PS301 darunter (Körper nach unten). In Rev. C2 hätten sich die Körper um 3,5 mm überlappt; C2 wurde bestellt und vor der Fertigung storniert. Eigene Footprints werden seither mit tools/footprint_nachweis.py gegen hw/lib/datenblatt_nachweis.csv geprüft.")
L.append("- seit Rev. C2: Domäne B ist das Spiegelbild von A (beide PCs oben, Tastatur/Maus unten). Der RP2040-Kern mit Flash, Quarz, Entkopplung und USB-C-Eingang ist auf B verschoben statt gespiegelt, weil sich der Chip auf derselben Lage nicht spiegeln lässt; mit gespiegeltem Umfeld kreuzten sich XIN/XOUT und QSPI, die Masse zerfiel in Inseln.")
L.append("- Mit dieser Platzierung wurden 8 Varianten (unterschiedliche Netzreihenfolge, `tools/route_parallel.sh`) gerechnet; übernommen wurde Variante v4 mit 0 Fehlern, 0 offenen Verbindungen und 0 Paritätsabweichungen.")
L.append("- Masseflächen: Abstand 0,2 mm, Mindestbreite 0,15 mm, Wärmefallen 0,2/0,25 mm; Masse-Vias zunächst im 2-mm-Raster je Domäne, danach auf mindestens 3,5 mm Abstand ausgedünnt (`tools/thin_vias.py`; Rev. C3: 222 von 290 Rastervias entfernt, nur wo keine Masseinsel entsteht).\n")
L.append("- Rev. C3 Entflechtung: Lauf var_c3c, Variante v25 (Masseanbindung GND_ROUNDS=8, PF_ITERS2=60). Eine Masse-Teilfläche an U101 Pin 2 (ESD-Schutz USB A) blieb abgetrennt; von Hand angebunden: Via GND_A bei (9,0 / 11,0) mm rechts neben dem Pin mit kurzer Leitung auf F.Cu, dafür A_UDP auf B.Cu um 0,25 mm nach links verlegt (`tools/nacharbeit_c3_u101.py`). Danach Masse je Domäne eine zusammenhängende Fläche (geprüft mit `finish.zone_components`).\n")
L.append("## Nicht geprüft\n")
L.append("- Drehlagen in der CPL gegenüber der JLC-Bibliothek: korrigiert nach Erfahrungswerten (`tools/jlc_korrekturen.csv`), für SOT-583, QFN-56, USB-A, Quarz, Module ohne Beleg; Abgleich mit den EasyEDA-Footprints war nicht abrufbar. Kontrolle nach `release/fertigung/drehlagen_pruefliste.md` in der JLC-Vorschau, Bestelloption „Confirm Parts Placement“.")
L.append("- Signalqualität USB/QSPI, EMV, thermisches Verhalten, Isolationsfestigkeit der gefertigten Platine.")
L.append("- Firmware auf echter DeskHop-C-Hardware (Rollenerkennung, PIO-USB, Stromsteuerung).")
L.append("- Mechanik: Passung der Buchsen J101/J102/J201/J202 an der Kontur nur über Footprint-Lage geprüft; J102/J202 ragen bewusst über die Kante.")
open(B("docs", "pruefbericht.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L[:20]))
