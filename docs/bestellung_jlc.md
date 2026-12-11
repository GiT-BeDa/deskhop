# Bestellung bei JLCPCB – DeskHop-C Rev. C3 (bestückt)

**Empfehlung: zweistufig bestellen.** Der Entwurf ist noch nie gebaut worden. Stufe 1: 5 bestückte Erstmuster
(PCB Qty 5, PCBA Qty 5), Prüfplan `docs/inbetriebnahme.md` abarbeiten, insbesondere M8a (Modulspannung beim
Umschalten < 6,0 V) und M10 (Spannung am Eingabegerät). Stufe 2: 20 Stück mit denselben Dateien, sofern die
Messungen passen. Wer sofort 20 bestellt, trägt das Risiko, dass ein Fehler alle 20 betrifft.

Die Bestellung und Bezahlung erfolgt durch den Betreiber im eigenen JLCPCB-Konto. Alle Dateien liegen in `release/fertigung/`.
Optionen und Preise der JLC-Seite können sich ändern; maßgeblich ist, was die Seite beim Bestellen anzeigt.

Abgleich mit der echten Seite: Bestellung der Erstmuster am 10.12.2026 (englische Seite, Preise in EUR).

## 1. Leiterplatte

1. jlcpcb.com → „Order Now“ → **`gerber_jlc.zip`** hochladen. Bei einem bestehenden Projekt: „My Account → Projects“, Projekt öffnen.
2. Kontrolle: „Detected 2 layer board of 54×60mm“. In der Vorschau „PC A“/„PC B“ oben, „Tastatur/Maus“ unten, Trennstreifen in der Mitte, Unterseite „DeskHop-C C3“ (in der Vorschau gespiegelt, das ist richtig).
3. Einstellungen (nur die fett gedruckten weichen von der Vorauswahl ab):

| Feld | Wert | Begründung |
|---|---|---|
| Base Material / Layers | FR-4 / 2 | |
| Dimensions | 60 × 54 mm | aus der Kontur erkannt |
| PCB Qty | 5 (Erstmuster) bzw. 20 | |
| Product Type | Industrial/Consumer electronics | |
| Different Design / Delivery Format | 1 / Single PCB | |
| PCB Thickness | 1.6 mm | |
| PCB Color / Silkscreen | Green / White | Grün ist am günstigsten und schnellsten |
| Material Type | FR4 TG135 | |
| **Surface Finish** | **LeadFree HASL** (vorausgewählt ist OSP) | OSP lagert schlecht und ist schlecht nachzulöten; HASL ca. +1,10 € |
| Outer Copper Weight | 1 oz | |
| Via Covering | Tented | |
| Min via hole size | 0.3mm/(0.4/0.45mm) | Vias 0,3 mm Bohrung, ohne Aufpreis |
| Board Outline Tolerance | ±0.2mm | Gehäuse hat 0,4 mm Luft |
| **Confirm Production file** | **Yes** (ca. 0,96 €) | JLC setzt Randleisten an (siehe 2.), die geänderte Datei wird zur Freigabe vorgelegt |
| Mark on PCB | Remove Mark | ohne Aufpreis angeboten |
| Electrical Test | Flying Probe Fully Test | |
| übrige High-spec-Optionen | No | |

## 2. Bestückung (PCB Assembly)

Schalter **PCB Assembly** einschalten. Vorausgewählt ist „Economic“; Felder ändern sich nach dem Umstellen auf Standard.

| Feld | Wert | Begründung |
|---|---|---|
| **PCBA Type** | **Standard** | Wandler PS301/PS302 sind Durchsteckteile (Handlöten) |
| Assembly Side | Top Side | |
| PCBA Qty | 5 bzw. 20 | |
| Edge Rails/Fiducials | Added by JLCPCB | Standard-PCBA verlangt ≥ 70 mm je Seite, JLC vergrößert auf 70 × 70 mm |
| **Confirm Parts Placement** | **Yes** (ca. 0,41 €) | Drehlagen werden vor dem Löten zur Freigabe vorgelegt |
| Stencil/Fixture Storage | No | |
| Parts Selection | By Customer (Self-Service) | LCSC-Nummern stehen in der BOM |
| **Depanel boards & edge rail before delivery** | **Yes** (ca. 3 €, nachberechnet) | saubere Einzelplatinen fürs Gehäuse |
| **Assembly remark** | **Yes**, Text siehe unten (Preis „Quote after review“) | USB-Buchsen ragen über die Kante, die Randleiste darf sie nicht treffen |
| übrige Advanced Options | No (Packaging: Antistatic bubble film, Solder Paste: High temp.) | |

Text für „Assembly remark“:

```
USB connectors J101/J201 (top edge) and J102/J202 (bottom edge) overhang the board edge by up to 1.5 mm. Please leave a gap/milled slot between board and edge rails at these connectors. Please remove edge rails before delivery.
```

Stencil-Schalter aus lassen. Haken bei den Assembly-Bedingungen setzen → **NEXT**.

## 3. Stückliste und Bestückungsdaten

1. Reiter „Bill of Materials“: **`bom_jlc.csv`** und **`cpl_jlc.csv`** hochladen („Upload BOM/CPL“).
2. Erwartet: „28 parts detected“. Alle LCSC-Nummern mit der BOM vergleichen.
3. **J102/J202 USB-A (C2880618)** erscheint mit Menge 0, gelbem ⓘ und **ohne Haken**: Hinweis „The processing of this component is difficult. A special component fee of €0.0275 per piece will be charged.“ (Assembly difficulty: High). **Haken setzen** – Menge springt auf 10. Ohne Haken werden die Buchsen nicht bestückt. Das darunter angebotene Einzelteil eines Fremdverkäufers nicht kaufen.
4. Reiter **„Component Placements“: Pflichtprüfung vor dem Bezahlen** (siehe Abschnitt 3a). Bleibt die Vorschau leer,
   wird **nicht** weiterbestellt: Seite neu laden, anderen Browser nehmen oder später wiederkommen.

## 3a. Prüfung der Bestückungsvorschau vor dem Bezahlen (Pflicht, seit 10.12.2026)

Anlass: Rev. C2 wurde am 10.12.2026 bestellt, obwohl diese Vorschau leer geblieben war. In der später geladenen Vorschau
überlappten sich die Wandler PS301/PS302 um 3,5 mm (eigener Footprint ohne Datenblattabgleich). Der Auftrag wurde
storniert. Die Vorschau ist die einzige Ansicht mit JLCs eigenen Bauteilmodellen und damit die einzige unabhängige
Gegenprüfung unserer Footprints, Drehlagen und Versätze.

1. Gesamtansicht Oberseite in 2D und 3D als Screenshot.
2. Je Zeile der Liste rechts anklicken und vergrößert (Lupe, mindestens 3 Schritte) einen Screenshot machen, mindestens für:
   U104/U204, U102/U202, U101/U201, U103/U203, U105/U205, U106–U109/U206–U209, U301, PS301/PS302, J101/J201, J102/J202,
   D101/D201, Y101/Y201.
3. Prüfen (Claude mit `drehlagen_pruefliste.md` und Pad-Overlay):
   - Pin-1-Punkt des JLC-Modells auf unserem Pad 1 (eckiges Pad bzw. Dreieck im Bestückungsdruck),
   - Modell sitzt mittig auf den Pads (kein Versatz),
   - **keine Überlappung von Bauteilkörpern (pinke Umrisse)**,
   - Buchsen mit der Steckseite zur Kante, LED-Kathode laut Druck.
4. Erst wenn jede Position abgehakt ist: „Quote & Order“. Abweichungen: `tools/jlc_korrekturen.csv` bzw. Footprint
   korrigieren, `tools/export.sh`, neu hochladen und erneut prüfen.

## 4. Angebot, Warenkorb, Kasse

Stand Erstmuster (5 Stück, 10.12.2026):

| Posten | € |
|---|---|
| Leiterplatten (inkl. HASL, Confirm Production file) | 5,73 |
| Rüstkosten 23,62 + Schablone 7,59 | 31,21 |
| Bauteile (28 Positionen) | 47,57 |
| Feeder-Gebühr (Extended-Teile) | 38,39 |
| SMT, Handlöten, Manual Assembly, Verpackung, Confirm Placement, Sondergebühr USB-A | 9,47 |
| **Ware** | **132,37** |
| Versand DHL Express (2–4 Werktage) | 25,24 |
| Zoll & Steuern (an der Kasse erhoben, an der Tür fällt nichts mehr an) | 29,95 |
| Zahlungsgebühr (PayPal 2,82; Google Pay/Klarna 1,87; Karte ohne Angabe) | 1,87–2,82 |
| **Gesamt** | **ca. 190 €** + nachberechnet Depanel ca. 3 € und ggf. Remark |

Rund 70 € sind Fixkosten je Auftrag (Rüsten, Schablone, Feeder); 20 Stück kosten daher deutlich weniger als das Vierfache.

1. „Product Description“ für den Zoll wählen (z. B. Research/Education/DIY) → **SAVE TO CART**.
2. Warenkorb: Position **anhaken**, sonst zeigt die Summe 0 € → **Secure Checkout**.
3. Adresse → Continue → Versand DHL Express → Zahlungsart. Vorher unter „Promotional Code“ bzw. Coupons prüfen, ob ein Gutschein gilt (angeboten wurden 18,35 € und 13,76 €).
4. „Order refunds to your JLC Balance“ leer lassen (Erstattung auf dem Zahlungsweg).

## 5. Freigaben nach der Zahlung (Pflicht)

JLC legt zwei Freigaben vor (Mail und „Order History“). Nicht ungeprüft bestätigen:

1. **Production file:** Nutzen mit Randleisten. Prüfen: Spalt bzw. Fräsung an den überstehenden USB-Buchsen oben und unten.
2. **Parts Placement:** Drehlagen nach **`drehlagen_pruefliste.md`**, jede Zeile abhaken. Besonders:

| Bauteil | Worauf achten |
|---|---|
| U104/U204 RP2040 | Punkt des Gehäuses auf Pin-1-Ecke (Bestückungsdruck-Dreieck); Korrektur ist übertragen, nicht belegt |
| U102/U202 TPS2116 (SOT-583) | kein Erfahrungswert; Pin 1 = Markierung im Druck |
| U101/U107/U201/U207, U103/U106/U108/U109 (+2xx) SOT-23 | Erfahrungswert −90°; Pin-1-Seite prüfen |
| U105/U205 Flash, U301 ISO7721 (SOIC-8) | Erfahrungswert 270° |
| J101/J201 USB-C | Steckseite zur Platinenkante |
| J102/J202 USB-A | Steckseite zur Kante (ragt bewusst über) |
| PS301/PS302 Module | Pin 1 auf dem eckigen Pad; PS302 (oben) ist gegenüber PS301 (darunter) um 180° gedreht; **die Körper zeigen voneinander weg** (PS302 nach oben, PS301 nach unten) und überlappen nicht |
| D101/D201 LED | Kathode laut Druck |
| Y101/Y201 Quarz | Pin 1 laut Druck (Quarz mit 4 Pads, 2 davon Masse) |

Falsch liegende Teile in der Freigabe beanstanden. Dauerhaft korrigieren: `tools/jlc_korrekturen.csv` anpassen, `tools/export.sh` ausführen.

## 6. Nach Lieferung

Prüfplan `docs/inbetriebnahme.md` (M1–M18) zuerst an **einem** Stück: Isolationsprüfung, Spannungen ohne Last, Flashen, dann Ein-PC-Betrieb mit Tastatur/Maus.
