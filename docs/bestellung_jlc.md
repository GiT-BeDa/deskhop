# Bestellung bei JLCPCB – DeskHop-C Rev. C2 (bestückt)

**Empfehlung: zweistufig bestellen.** Der Entwurf ist noch nie gebaut worden. Stufe 1: 5 bestückte Erstmuster
(PCB Qty 5, PCBA Qty 5), Prüfplan `docs/inbetriebnahme.md` abarbeiten, insbesondere M8a (Modulspannung beim
Umschalten < 6,0 V) und M10 (Spannung am Eingabegerät). Stufe 2: 20 Stück mit denselben Dateien, sofern die
Messungen passen. Wer sofort 20 bestellt, trägt das Risiko, dass ein Fehler alle 20 betrifft.

Die Bestellung und Bezahlung erfolgt durch den Betreiber im eigenen JLCPCB-Konto. Alle Dateien liegen in `release/fertigung/`.
Optionen und Preise der JLC-Seite können sich ändern; maßgeblich ist, was die Seite beim Bestellen anzeigt.

## 1. Leiterplatte

1. jlcpcb.com → „Order now“ → **`gerber_jlc.zip`** hochladen.
2. Kontrolle in der Gerber-Vorschau: 60 × 54 mm, 2 Lagen, Beschriftung „PC A“ oben links, „PC B“ oben rechts, „Tastatur/Maus“ unten links und rechts, Trennstreifen in der Mitte ohne Kupfer.
3. Einstellungen:

| Feld | Wert | Begründung |
|---|---|---|
| Base Material | FR-4 | |
| Layers | 2 | Entwurf ist 2-lagig (`docs/lagen.md`) |
| Dimensions | 60 × 54 mm (wird aus der Kontur erkannt) | |
| PCB Qty | 5 (Erstmuster) bzw. 20 | bestückt werden kann auch eine kleinere Teilmenge (Feld „PCBA Qty“) |
| Different Design | 1 | |
| Delivery Format | Single PCB | keine Nutzenbildung vorbereitet |
| PCB Thickness | 1.6 mm | Steckkräfte USB-A, Standard |
| Surface Finish | **LeadFree HASL** oder ENIG | RP2040-QFN mit 0,4 mm Raster: ENIG ist ebener, kostet mehr; HASL ist bei JLC für QFN üblich |
| Outer Copper Weight | 1 oz | Ströme < 0,5 A |
| Via Covering | Tented | keine Vias in Pads |
| Min via hole / Leiterbahn | Standard (Vias 0,3/0,6 mm, Bahnen ≥ 0,2 mm, Abstände ≥ 0,15 mm) | liegt in JLC-Standardfähigkeiten |
| Remove Order Number | nach Wunsch | ohne diese Option druckt JLC eine Auftragsnummer an eine selbst gewählte Stelle |

## 2. Bestückung (PCB Assembly)

1. Schalter **PCB Assembly** einschalten.
2. **PCBA Type: Standard** (nicht Economic): Die Isolationsmodule PS301/PS302 (F0505S-1WR3) sind Durchsteckteile; die USB-Buchsen haben Haltelaschen in Bohrungen.
3. Assembly Side: **Top Side** (alle Bauteile oben).
4. PCBA Qty: 5 (Erstmuster) bzw. 20.
5. Tooling holes: „Added by JLCPCB“.
6. **Confirm Parts Placement: Yes** – JLC-Techniker kontrollieren die Lagen vor der Fertigung und legen sie zur Freigabe vor (siehe Abschnitt 3).
7. Weiter → **`bom_jlc.csv`** und **`cpl_jlc.csv`** hochladen.
8. Teilezuordnung kontrollieren: Jede der 28 Zeilen muss mit der LCSC-Nummer aus der BOM belegt sein (Lagerstand zuletzt geprüft 10.12.2026: alle lieferbar, knappster Posten USB-A-Buchse C2880618 mit 564 Stück, Bedarf 40). Nicht bestückt und daher nicht in der BOM: H301/H302 (Bohrungen), TP101–TP205 (Prüfpads).

## 3. Drehlagen in der Bestückungsvorschau (Pflicht)

Liste: **`drehlagen_pruefliste.md`** – jede Zeile abhaken. Besonders:

| Bauteil | Worauf achten |
|---|---|
| U104/U204 RP2040 | Punkt des Gehäuses auf Pin-1-Ecke (Bestückungsdruck-Dreieck); Korrektur ist übertragen, nicht belegt |
| U102/U202 TPS2116 (SOT-583) | kein Erfahrungswert; Pin 1 = Markierung im Druck |
| U101/U107/U201/U207, U103/U106/U108/U109 (+2xx) SOT-23 | Erfahrungswert −90°; Pin-1-Seite prüfen |
| U105/U205 Flash, U301 ISO7721 (SOIC-8) | Erfahrungswert 270° |
| J101/J201 USB-C | Steckseite zur Platinenkante |
| J102/J202 USB-A | Steckseite zur Kante (ragt bewusst über) |
| PS301/PS302 Module | Pin 1 auf dem eckigen Pad; PS302 ist gegenüber PS301 um 180° gedreht (Eingang jeweils auf der speisenden Seite) |
| D101/D201 LED | Kathode laut Druck |
| Y101/Y201 Quarz | Pin 1 laut Druck (Quarz mit 4 Pads, 2 davon Masse) |

Falsch liegende Teile direkt in der JLC-Vorschau drehen. Dauerhaft korrigieren: `tools/jlc_korrekturen.csv` anpassen, `tools/export.sh` ausführen.

## 4. Vor dem Bezahlen

- Positionen im Warenkorb: Platine, Bestückung, Rüstgebühren für „Extended“-Teile (13 Positionen), Durchsteckmontage, Bauteile, Versand, ggf. Zoll. Bauteile allein: siehe `docs/kosten.md` (Staffel 5/10/20/30 Stück, Abrufstand).
- DFM-Hinweise von JLC nicht ungelesen bestätigen; Rückfragen zu Drehlagen bei Bedarf hier nachvollziehen.

## 5. Nach Lieferung

Prüfplan `docs/inbetriebnahme.md` (M1–M18) zuerst an **einem** Stück: Isolationsprüfung, Spannungen ohne Last, Flashen, dann Ein-PC-Betrieb mit Tastatur/Maus.
