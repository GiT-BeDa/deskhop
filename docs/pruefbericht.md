# Prüfbericht DeskHop-C (Rev. C2)

Erstellt: 2026-12-10 durch `tools/pruefbericht.py` aus den Prüfausgaben im Ordner `build/`.

Evidenzstufen: **berechnet** · **simuliert** · **kompiliert** · **geometrisch geprüft** (KiCad ERC/DRC) · **gemessen**. Gemessen wurde nichts; es existiert keine Hardware.

| Prüfung | Werkzeug | Ergebnis | Stufe |
|---|---|---|---|
| Schaltplan-ERC (alle Schweregrade) | KiCad 9.0.9 `sch erc --severity-all` | 0 Verstöße | geometrisch/logisch geprüft |
| Netzliste Schaltplan ↔ Entwurfsquelle `hw/design.py` | `tools/check_netlist.py` | Pins verglichen: 494 Abweichungen: 0 | geprüft |
| Leiterplatten-DRC Fehler | KiCad 9.0.9 `pcb drc --schematic-parity --severity-all` | 0 Fehler | geometrisch geprüft |
| Leiterplatten-DRC Warnungen | dto. | 27 (silk_overlap 15, silk_edge_clearance 8, silk_over_copper 4) | geometrisch geprüft |
| Nicht verbundene Elemente | dto. | 0 | geometrisch geprüft |
| Parität Leiterplatte ↔ Schaltplan | dto. | 0 Abweichungen | geprüft |
| Domänentrennung ≥ 3,5 mm (Kupfer und Bohrungen A↔B) | eigene DRC-Regel `hw/deskhop-c.kicad_dru`, Wirksamkeit mit 30-mm-Gegenprobe nachgewiesen | in DRC enthalten | geometrisch geprüft |
| Entflechtung | eigener Router `tools/router2.py` (PathFinder) | 88 Netze, 295 Vias, Konflikte laut Router: 6 | Werkzeugaussage, maßgeblich ist die DRC |
| Firmware-Stromlogik, Hosttests | `firmware/tests/test_power_logic.c`, gcc -Wall -Wextra -Werror | 29 Prüfungen, 0 Fehler | simuliert (Logik auf dem PC) |
| Firmware-Build | `firmware/build.sh` (Debian trixie, arm-none-eabi-gcc (15:14.2.rel1-1) 14.2.1 20241119) | deskhop.uf2 erzeugt, SHA256 fe040011b396bad3…, 0 Compilerwarnungen, 0 Fehlerzeilen laut `build/firmware_build.log` | kompiliert |
| Leistungsbilanz | `tools/leistungsbilanz.py` | siehe `docs/leistungsbilanz.md` | berechnet |
| Teileverfügbarkeit für 20 Stück | JLC-Teilesuche (nur lesend), `tools/bom_prices.py` | alle 28 Positionen lagernd; knappster Posten USB-A C2880618: 564 Stück (Bedarf 40) | abgefragt (Momentaufnahme) |
| BOM ↔ CPL ↔ Entwurf | Abgleich der Referenzen | 125 bestückte Teile in BOM und CPL identisch; nicht bestückt: 2 Befestigungslöcher, 10 Testpunkt-Pads | geprüft |
| 3D-Ansicht / STEP | `kicad-cli pcb render` / `export step` | erzeugt, **ohne Bauteilkörper** (Container-Image ohne 3D-Modellbibliothek); Kollisionsprüfung mit Gehäuse damit nicht möglich | exportiert |
| Funktion an Hardware, Spannungen, Ströme, Isolation | – | **nicht durchgeführt** (keine Hardware) | – |

## Bewertung der DRC-Warnungen

- `silk_over_copper` / `silk_overlap` / `silk_edge_clearance`: Bestückungsdruck berührt Kupfer oder Kontur; der Fertiger schneidet Druck über Pads frei. Kein Einfluss auf Funktion.
- `text_height`: Texte der Bibliotheks-Footprints unter 0,8 mm (nur F.Fab/Bestückungszeichnung bzw. ausgeblendet).
- Andere Warnungstypen, falls vorhanden, sind oben einzeln gezählt und vor einer Bestellung zu bewerten.

## Entstehung der Leiterplatte

- Entflechtung mit eigenem Router (`tools/router2.py`): Massepads erhalten zuerst kurze Stichleitungen zu Vias, danach werden die Signale per PathFinder verhandelt; abgetrennte Masse-Teilflächen werden über Brücken angebunden und die Signale darum herum neu verhandelt.
- Rev. C2: Domäne B ist das Spiegelbild von A (beide PCs oben, Tastatur/Maus unten). Der RP2040-Kern mit Flash, Quarz, Entkopplung und USB-C-Eingang ist auf B verschoben statt gespiegelt, weil sich der Chip auf derselben Lage nicht spiegeln lässt; mit gespiegeltem Umfeld kreuzten sich XIN/XOUT und QSPI, die Masse zerfiel in Inseln.
- Mit dieser Platzierung wurden 8 Varianten (unterschiedliche Netzreihenfolge, `tools/route_parallel.sh`) gerechnet; übernommen wurde Variante v4 mit 0 Fehlern, 0 offenen Verbindungen und 0 Paritätsabweichungen.
- Masseflächen: Abstand 0,2 mm, Mindestbreite 0,15 mm, Wärmefallen 0,2/0,25 mm; Masse-Vias zunächst im 2-mm-Raster je Domäne, danach auf mindestens 3,5 mm Abstand ausgedünnt (`tools/thin_vias.py`; 238 von 303 Rastervias entfernt, nur wo keine Masseinsel entsteht).

## Nicht geprüft

- Drehlagen in der CPL gegenüber der JLC-Bibliothek: korrigiert nach Erfahrungswerten (`tools/jlc_korrekturen.csv`), für SOT-583, QFN-56, USB-A, Quarz, Module ohne Beleg; Abgleich mit den EasyEDA-Footprints war nicht abrufbar. Kontrolle nach `release/fertigung/drehlagen_pruefliste.md` in der JLC-Vorschau, Bestelloption „Confirm Parts Placement“.
- Signalqualität USB/QSPI, EMV, thermisches Verhalten, Isolationsfestigkeit der gefertigten Platine.
- Firmware auf echter DeskHop-C-Hardware (Rollenerkennung, PIO-USB, Stromsteuerung).
- Mechanik: Passung der Buchsen J101/J102/J201/J202 an der Kontur nur über Footprint-Lage geprüft; J102/J202 ragen bewusst über die Kante.
