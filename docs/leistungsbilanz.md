# Leistungsbilanz DeskHop-C (Rev. C1)

Status: **berechnet** (Skript `tools/leistungsbilanz.py`), **nicht gemessen**. Annahmen siehe Tabelle; Messplan in `docs/inbetriebnahme.md`.

Betrachtet wird der kritische Fall: nur PC A ist angeschlossen und versorgt beide Domänen; an jedem USB-A-Anschluss hängt ein Gerät (Tastatur an A, Maus an B oder umgekehrt).

| Größe | typisch | ungünstig | Quelle/Annahme |
|---|---:|---:|---|
| RP2040 inkl. PIO-USB, 120 MHz [mA] | 30 | 50 | Annahme nach RP2040-Datenblatt (Kap. Stromaufnahme) + Reserve |
| Flash W25Q16JV aktiv [mA] | 4 | 15 | Datenblatt W25Q16JV, Lesen 4–15 mA |
| ISO7721 eine Seite bei 3,7 Mbit/s [mA] | 3 | 5 | Datenblatt ISO7721 (Versorgungsstrom je Seite) |
| LED (3,3 V − 1,9 V)/470 Ω [mA] | 3.0 | 3.0 | berechnet |
| Gerät am USB-A (Tastatur bzw. Maus) [mA] | 50 | 100 | Annahme; 100 mA = eine USB-Lasteinheit |
| Wirkungsgrad F0505S-1WR3 bei Teillast | 0.8 | 0.7 | Datenblatt: 85–88 % bei Volllast, Teillast schlechter → Annahme |
| VBUS am Eingang [V] | 5.0 | 4.75 | USB 2.0: 4,75–5,25 V am Host |
| Modulausgang vor Klemmregler [V] | 5.0 | 5.4 | Datenblatt: ±15 % Toleranz, Lastregelung bis 12 % |
| 3,3-V-Strom je Domäne [mA] | 40 | 73 | berechnet |
| Last Domäne B aus Modul [mA] | 90 | 173 | berechnet |
| Grundlast 2×470 Ω [mA] | 21 | 23 | berechnet |
| Leistung Modulausgang [W] | 0.56 | 1.06 | berechnet |
| Leistung Moduleingang [W] | 0.70 | 1.51 | berechnet |
| Strom Moduleingang aus VBUS A [mA] | 139 | 318 | berechnet |
| **Gesamtstrom aus PC A [mA]** | 229 | 491 | berechnet |
| **Reserve bis 500 mA [mA]** | 271 | 9 | berechnet |

Bewertung: typisch reichlich Reserve; im ungünstigen Fall (beide Geräte 100 mA, schlechter Wirkungsgrad, 4,75 V) bleiben rechnerisch nur ~9 mA. Geräte mit mehr als 100 mA (z. B. beleuchtete Tastaturen) sind im Ein-PC-Betrieb nicht abgedeckt.

## Strombegrenzung und Schutz

- SY6280AAC: I_lim = 6800 V / R_ISET; mit 15 kΩ → 0,45 A (Datenblatt-Formel, Toleranz laut Datenblatt). Je Domäne begrenzt einer den USB-A-Anschluss, einer die Modulspeisung.
- Ein PC-Port kann damit rechnerisch höchstens ~0,45 A (Port) + 0,45 A (Modul) liefern müssen, bevor die Schalter begrenzen; die Firmware schaltet zusätzlich bei SYS < 4,3 V für > 100 ms den Port ab (Wiederversuch nach 2 s).
- Rückspeisung: TPS2116 blockiert Rückstrom zu VIN1/VIN2 (RCB), SY6280 blockiert im ausgeschalteten Zustand Rückstrom; der Wandler wird nur aus dem eigenen VBUS gespeist, nie aus AUX → keine Schleife A→B→A.
- Überspannung aus dem Modul: ME6211C50 klemmt AUX auf ≤ 5,0 V (+2 % Toleranz), verträgt am Eingang aber höchstens 6,5 V (absolutes Maximum). Unterhalb der Mindestlast (F0505S-1WR3: 20 mA) ist die Modulspannung nicht spezifiziert; deshalb Grundlast 2 × 470 Ω ≈ 21 mA bei 5 V, auch wenn die versorgte Domäne gerade auf ihren eigenen PC umschaltet. Leerlaufspannung am Modulausgang beim Erstmuster messen (M8a).

## Spannung am USB-A-Gerät der gespeisten Domäne (ungünstig)

Modul 4,25 V (−15 %) → Klemmregler (Dropout ~0,1 V) → TPS2116 (~50 mΩ) → SY6280 (~0,1 Ω) → Gerät: ca. 4,1 V. Das liegt unter 4,4 V (USB-Mindestwert am Gerät für Low-Power). Typisch (Modul 5,0 V) ergeben sich ca. 4,85 V. Die Exemplarstreuung der Module ist deshalb beim Erstmuster zu messen (Messpunkt M4/M5 im Prüfplan). Gegenmaßnahme bei zu niedrigen Werten: offen (geregeltes isoliertes Modul gleicher Bauform suchen; nicht geprüft).

## Zwei-PC-Betrieb

Jede Domäne versorgt sich selbst aus ihrem PC (TPS2116 bevorzugt VIN1); beide Wandler sind aus (Firmware), Strom je PC ≈ 3,3-V-Last + eigenes Gerät (typ. ~90 mA, ungünstig ~170 mA).
