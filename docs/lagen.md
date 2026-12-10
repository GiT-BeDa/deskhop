# 2 oder 4 Lagen?

Entscheidung für Rev. C1/C2: **2 Lagen** (1,6 mm FR-4, 1 oz). Status: Abwägung, nicht durch Messung belegt.

| Kriterium | 2 Lagen | 4 Lagen |
|---|---|---|
| Signale | nur USB Full-Speed (12 Mbit/s), QSPI ~60 MHz kurz, UART 3,7 Mbit/s – kein Impedanzzwang | durchgehende Massefläche, bessere Rückstrompfade |
| Isolation | Trennstreifen nur auf zwei Lagen freihalten, gut prüfbar | Innenlagen müssen ebenfalls getrennt werden; Abstand durch Prepreg (Innenlage-zu-Innenlage) zusätzlich zu bewerten |
| EMV | Masseflächen je Domäne auf beiden Seiten + Durchkontaktierungen; ausreichend für Low-/Full-Speed-Geräte (Erfahrungswert Original-DeskHop, ebenfalls 2 Lagen) | besser, v. a. für Störabstrahlung |
| Kosten | günstigste JLC-Klasse | Aufpreis für Leiterplatte; Bestückung gleich |
| Fertigung | Standardregeln (0,15/0,15 mm, Via 0,3/0,6 mm) | gleich |

Folgerung: 4 Lagen bringen für diese Signale keinen notwendigen Vorteil, verteuern aber das Erstmuster und erschweren den Nachweis der Isolationsabstände. Falls beim Erstmuster EMV- oder Signalprobleme auftreten (z. B. PIO-USB-Fehler bei langen Kabeln), wäre eine 4-Lagen-Variante der erste Schritt.
