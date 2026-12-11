# Gehäuse DeskHop-C Rev. C3 (3D-Druck)

Zwei Teile: **Wanne** (`wanne.stl`) und **Deckel** (`deckel.stl`), Quelle `deskhop-c-gehaeuse.scad` (OpenSCAD, alle Maße
als Einstellgrößen oben in der Datei). Außenmaß 64,8 × 58,8 × 20,8 mm.

![Deckel von oben](vorschau_deckel_oben.png)

## Was das Gehäuse berücksichtigt

| Punkt | Umsetzung | Grundlage |
|---|---|---|
| USB-C „PC A“/„PC B“ (hinten) | Ausschnitt 13,0 × 7,0 mm je Port, mittig auf die Buchse | Buchse HRO TYPE-C-31-M-12: 8,94 × 3,26 mm; Steckerkörper laut USB-C-Spezifikation höchstens 12,35 × 6,5 mm |
| USB-A „Tastatur/Maus“ (vorne) | Ausschnitt 17,0 × 9,0 mm je Port | Buchse XKB U231-091N: 14,5 × 7,0 mm, Öffnung 12,5 × 5,7 mm; übliche Steckerkörper bis ca. 16 × 8 mm |
| Stecker ganz einsteckbar | Ausschnitte sind größer als der Steckerkörper, der Körper darf bis an die Buchsenfront in die Wand eintauchen | geprüft: Schnittmenge Steckerkörper/Gehäuse leer |
| Platine passt | Luft 0,4 mm rundum; Platine liegt auf 1 mm Randabsatz und zwei Säulen | geprüft: Schnittmenge Platinenhülle/Gehäuse 0 mm³ (nur Auflageflächen) |
| Bauhöhe | 12 mm über der Platine (Wandler F0505S 10 mm hoch), 4 mm darunter (Lötstifte) | LCSC-Angaben C2992398 |
| **LED sichtbar** | Lichtschacht Ø 3,1 mm über D101/D201 von 1,2 mm über der LED bis durch den Deckel, außen „A“/„B“ | LEDs an der Vorderkante in der Mitte, Blick von oben |
| Beschriftung | „PC A“, „PC B“, 2 × „Tastatur/Maus“, „A“/„B“ 0,6 mm vertieft im Deckel | wie Bestückungsdruck |
| Befestigung | 2 × M3 × 10 von unten durch die Platinenlöcher H301/H302 in den Deckel (selbstschneidend, Vorbohrung 2,6 mm) | Löcher ohne Kupfer im Trennstreifen: die Schrauben überbrücken die galvanische Trennung nicht |

## Drucken

- Material PLA oder PETG, Schichthöhe 0,2 mm, 3 Wandlinien, 20 % Füllung.
- **Wanne** mit dem Boden auf das Druckbett, **Deckel** mit der Oberseite (Beschriftung) auf das Druckbett.
  So brauchen beide Teile keine Stützen (Ausschnitte liegen oben bzw. öffnen nach oben).
- LED: Das offene Loch reicht, die rote LED ist von oben direkt sichtbar. Für einen hellen Punkt in der
  Deckelfläche einen klaren Acrylstab Ø 3 mm, 12,4 mm lang, einstecken (optional).
- Kein Metallgehäuse und keine Metallteile, die beide Hälften berühren: Die Abschirmungen der USB-Buchsen
  von Seite A und B dürfen nicht verbunden werden.

## Zusammenbau

1. Erstes Flashen geht auch im geschlossenen Gehäuse (leerer Flash startet den USB-Bootloader von selbst),
   Updates per Tastenkombination (`docs/inbetriebnahme.md`). Nur die Notfall-Wiederherstellung über die
   BOOT-Prüfpunkte TP105/TP205 braucht das offene Gehäuse – deshalb das erste Flashen und die Messungen am
   Erstmuster vor dem Einbau.
2. Platine in die Wanne legen (USB-C nach hinten), Deckel aufsetzen, zwei Schrauben M3 × 10 von unten.
3. Je einen Stecker in alle vier Ports stecken: rastet er ganz ein, passt der Ausschnitt.

## Stand

Die Passung ist **am Modell geprüft, nicht am Druck**. Die Maße der Buchsen stammen aus den Datenblättern,
nicht aus 3D-Modellen. Ein Probedruck mit einem Erstmuster klärt den Rest. Typische Stellschrauben in der
SCAD-Datei sind `PORTS` (Lage und Größe der Ausschnitte), `SPALT` (Luft um die Platine), `OBEN`/`UNTEN`
und `LICHT_D`.
