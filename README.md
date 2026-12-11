# DeskHop-C (Rev. C3)

Tastatur-/Maus-Umschalter für zwei PCs auf Basis von [hrvach/deskhop](https://github.com/hrvach/deskhop) –
neu entworfen als eine Platine mit **USB-C**, **galvanischer Trennung** und **Betrieb mit nur einem PC**.

> *English:* A redesign of the DeskHop keyboard/mouse switch as a single 2-layer board with USB-C,
> two discrete RP2040s, galvanic isolation (3 kV) and the ability to run both sides from just one PC.
> Firmware is upstream DeskHop 0.80 plus a small patch. Documentation is in German.

> **Status: Entwurf, noch nicht gefertigt.** Alle Angaben sind berechnet, simuliert, kompiliert oder per DRC
> geprüft – nichts ist an echter Hardware gemessen. Vor einer Serie erst Erstmuster bauen und den Prüfplan
> [`docs/inbetriebnahme.md`](docs/inbetriebnahme.md) abarbeiten.

Dies ist ein eigenständiges Projekt und nicht mit dem DeskHop-Autor verbunden.

| Oberseite | Unterseite |
|---|---|
| ![Oberseite](release/doku/ansicht_oben.png) | ![Unterseite](release/doku/ansicht_unten.png) |

## Funktion

Wie beim DeskHop: Maus über den Bildschirmrand schieben wechselt den PC, die Tastatur folgt; Tastenkürzel,
Bildschirmschoner, Spielmodus und Web-Konfiguration bleiben unverändert, weil die Original-Firmware läuft.

| | Original-DeskHop | DeskHop-C |
|---|---|---|
| Anschluss zum PC | Micro-USB (Pico) | USB-C (5,1 kΩ an CC1/CC2) |
| Aufbau | zwei Raspberry Pi Pico auf Träger | eine Platine, zwei RP2040 + Flash |
| Nur ein PC an | andere Seite stromlos, ihr Gerät fällt aus | isolierter Wandler versorgt die andere Seite mit |
| Wechsel auf ausgeschalteten PC | möglich (Zeiger „verschwindet“) | gesperrt, solange der PC nicht enumeriert ist |
| USB-A-Anschlüsse | ungeschaltet | Schalter mit Strombegrenzung 0,45 A, 2 × 22 µF |
| Trennabstand | ≈ 1,6 mm | ≥ 3,5 mm Kupfer (4-mm-Trennstreifen) |
| Status-LED | Pico-LED an GP25 | rote LED an GP25 (470 Ω) je Seite |

## Architektur

- Zwei Domänen A und B auf einer Leiterplatte (60 × 54 mm, 2 Lagen). Beide PC-Anschlüsse (USB-C, „PC A“/„PC B“)
  liegen an der Oberkante, beide USB-A für Tastatur/Maus an der Unterkante. B ist das Spiegelbild von A; nur der
  RP2040-Block (Chip, Flash, Quarz, USB-C-Eingang) ist auf B verschoben statt gespiegelt, weil sich der Chip auf
  derselben Lage nicht spiegeln lässt.
- Je Domäne: USB-C zum PC, RP2040 + W25Q16JV, USB-A als PIO-USB-Host (GP14/15), LED an GP25,
  Prüfpunkte SWD/RUN/BOOT/GND.
- Verbindung der Domänen: Digitalisolator ISO7721, UART wie Upstream (A: GP12/13, B: GP16/17).
- Versorgung: TPS2116 wählt den VBUS des eigenen PCs (Vorrang) oder AUX aus der anderen Domäne. AUX kommt über
  einen isolierten 1-W-Wandler F0505S-1WR3 (3 kV DC, Grundlast 2 × 470 Ω für die Mindestlast) und einen
  5-V-Klemmregler ME6211C50. Jeder Wandler wird nur aus dem VBUS **seiner** Domäne gespeist und per SY6280
  zugeschaltet → keine Rückspeisung in einen PC, keine Schleife.
- Firmware: Upstream 0.80 + [`firmware/deskhop-c.patch`](firmware/UPSTREAM.txt): Stromsteuerung (Wandler nur,
  wenn eigener PC enumeriert und die Gegenseite keinen hat; Port-Freigabe mit Spannungsfenster), Umschaltsperre,
  TinyUSB-Fix aus hrvach/deskhop#373.

Grenzen: Versorgt ein PC beide Seiten, reicht das Budget rechnerisch für Tastatur und Maus mit je ≤ 100 mA
(ungünstig ≈ 4,1 V am mitversorgten Gerät). Details: [`docs/leistungsbilanz.md`](docs/leistungsbilanz.md).

## Verzeichnisse

| Pfad | Inhalt |
|---|---|
| `hw/design.py` | Entwurfsquelle: Teile (MPN, LCSC-Nummer), Netzliste |
| `hw/placement.py` | Bauteilplatzierung |
| `hw/deskhop-c.kicad_*` | KiCad-9-Projekt (Schaltplan, Leiterplatte, Regeln) |
| `hw/lib/` | eigene Symbole/Footprints (SY6280, F0505S, SOIC-8 mit 4 mm Isolationsabstand) |
| `tools/` | Generatoren: Schaltplan, Leiterplatte, Router, Export, Preise, Leistungsbilanz, Prüfbericht |
| `firmware/` | Patch gegen Upstream, `get_upstream.sh`, `build.sh`, Hosttests |
| `release/fertigung/` | Gerber/Bohr-ZIP, BOM und CPL im JLCPCB-Format, Drehlagen-Prüfliste |
| `release/doku/` | Schaltplan, Kupferlagen, Bestückung (PDF), 3D-Ansichten, STEP |
| `release/firmware/` | `deskhop.uf2` (zum Flashen), `.bin`, `.elf` |
| `docs/` | Bestellanleitung, Inbetriebnahme/Prüfplan, Prüfbericht, Leistungsbilanz, Kosten, 2 vs. 4 Lagen |

## Dokumentation

- [`docs/bestellung_jlc.md`](docs/bestellung_jlc.md) – Bestellung bei JLCPCB Schritt für Schritt (bestückt)
- [`docs/inbetriebnahme.md`](docs/inbetriebnahme.md) – Lage der Anschlüsse, Flashen, Prüfplan M1–M18
- [`gehaeuse/LIESMICH.md`](gehaeuse/LIESMICH.md) – 3D-druckbares Gehäuse (OpenSCAD, STL), Ports und LED-Fenster
- [`docs/pruefbericht.md`](docs/pruefbericht.md) – ERC/DRC, Netzvergleich, Firmware-Build, Teileverfügbarkeit
- [`docs/leistungsbilanz.md`](docs/leistungsbilanz.md) – Strom- und Spannungsbudget
- [`docs/kosten.md`](docs/kosten.md) – Bauteilkosten je Stückzahl (Abrufstand)
- [`docs/lagen.md`](docs/lagen.md) – Begründung 2 statt 4 Lagen
- [`release/doku/schaltplan.pdf`](release/doku/schaltplan.pdf) – Schaltplan

## Bestellen

Die Dateien in `release/fertigung/` (`gerber_jlc.zip`, `bom_jlc.csv`, `cpl_jlc.csv`) sind für JLCPCB
(2 Lagen, 1,6 mm, Standard-PCBA, alle Teile mit LCSC-Nummer). Einige Drehlagen sind nicht belegt –
in der Bestückungsvorschau prüfen bzw. „Confirm Parts Placement“ wählen
([`drehlagen_pruefliste.md`](release/fertigung/drehlagen_pruefliste.md)). Empfehlung: erst wenige Erstmuster.

## Firmware

```
firmware/build.sh     # holt Upstream 7c1e7b2, wendet den Patch an, baut im Container debian:trixie
firmware/test.sh      # Hosttests der Stromlogik (29 Prüfungen)
```

Der Build ist reproduzierbar; `release/firmware/deskhop.uf2` hat SHA256
`fe040011b396bad3a638bdf7b27c59d3bbcfbb80e5cbf289f09d80cd7ac5674b`. Flashen: BOOT-Prüfpunkt beim Einstecken
gegen GND halten, UF2 auf das Laufwerk `RPI-RP2` kopieren – beide Seiten bekommen dieselbe Datei.

## Hardware neu erzeugen

Benötigt Docker (Container `kicad/kicad:9.0`, `debian:trixie`) und gcc für den Router-Kern.

```
tools/build_pcb.sh                                  # Schaltplan, ERC, Netzliste, Platzierung, Routing, Masse, DRC
PF_VARIANTS=7 GND_ROUNDS=6 PF_ITERS2=60 tools/route_parallel.sh   # mehrere Routing-Varianten, beste wird übernommen
tools/export.sh                                     # Gerber, Bohrdaten, BOM, CPL, PDFs, 3D
firmware/build.sh > build/firmware_build.log 2>&1   # Firmware, Protokoll für den Prüfbericht
python3 tools/pruefbericht.py && python3 tools/paket.py
```

Die Entflechtung hängt von der Netzreihenfolge ab (`PF_SEED`); die veröffentlichte Platine ist Variante v4 des letzten Laufs
(siehe `docs/pruefbericht.md`).
Wer neu routet, muss die DRC wieder auf 0 Fehler / 0 offene Verbindungen bringen. Für reine Änderungen ist das
KiCad-Projekt in `hw/` direkt editierbar.

## Lizenz

GPL-3.0 wie das Upstream-Projekt (siehe [`LICENSE`](LICENSE)). Die Firmware ist ein Patch gegen
[hrvach/deskhop](https://github.com/hrvach/deskhop) (GPL-3.0, © Hrvoje Cavrak).
