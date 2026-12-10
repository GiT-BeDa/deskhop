# DeskHop-C Rev. C2 – Paketinhalt

Stand: 2026-12-10. Prüfsummen: `SHA256SUMS` (prüfen mit `sha256sum -c SHA256SUMS`).

## Status

- Leiterplatte: DRC 0 Fehler, 0 nicht verbundene Elemente, 0 Paritätsabweichungen (KiCad 9, Details `docs/pruefbericht.md`).
- Bestellreife: **Erstmuster-bestellfähig nur, wenn die drei Werte oben 0 sind** und die Drehlagen in der JLC-Vorschau geprüft wurden.
- Gemessen: nichts. Keine Hardware gefertigt; alle Aussagen sind berechnet, simuliert, kompiliert oder geometrisch geprüft.
- Bestellung: nicht ausgelöst.

## Dateien

| Datei | Größe | SHA256 (Anfang) | Zweck | Stand |
|---|---|---|---|---|
| `doku/ansicht_oben.png` | 478.695 B | `ebf2c55c5e28` | 3D-Ansichten | gerendert |
| `doku/ansicht_unten.png` | 382.500 B | `93f7fdab790e` | 3D-Ansichten | gerendert |
| `doku/bestueckung_oben.pdf` | 247.590 B | `6d843fe5a6f7` | Bestückungsansicht | exportiert |
| `doku/deskhop-c.step` | 98.041 B | `9ef0783d4840` | 3D-Modell | exportiert |
| `doku/kupfer_oben.pdf` | 346.963 B | `014b6222b9ab` | Kupferlagen als PDF | exportiert |
| `doku/kupfer_unten.pdf` | 195.086 B | `76a47a893ebb` | Kupferlagen als PDF | exportiert |
| `doku/schaltplan.pdf` | 802.724 B | `6eb9ac95eddb` | Schaltplan | ERC geprüft |
| `fertigung/bom_jlc.csv` | 2.480 B | `8a1ceca60f69` | Stückliste im JLC-Format (LCSC-Nummern) | aus Entwurfsquelle erzeugt |
| `fertigung/cpl_jlc.csv` | 4.132 B | `c064dcbb436b` | Bestückungsdaten (Pick&Place) | erzeugt; Drehlagen in JLC-Vorschau prüfen |
| `fertigung/drehlagen_pruefliste.md` | 4.526 B | `5b3e9d955b58` |  |  |
| `fertigung/gerber/deskhop-c-B_Cu.gbl` | 263.031 B | `5853ece64d85` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Mask.gbs` | 1.500 B | `56d60161a238` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Paste.gbp` | 452 B | `45194637980b` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Silkscreen.gbo` | 7.006 B | `c8824f1217fc` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-Edge_Cuts.gm1` | 606 B | `1219b590a373` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Cu.gtl` | 644.083 B | `6e5fd7a82088` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Mask.gts` | 19.186 B | `087237aee8a2` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Paste.gtp` | 17.899 B | `c842f5ac1351` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Silkscreen.gto` | 97.537 B | `1963b8aab540` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH-drl_map.gbr` | 40.019 B | `e478525ef355` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH.drl` | 476 B | `d043b0a54968` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH-drl_map.gbr` | 86.202 B | `2c182ad59cf3` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH.drl` | 6.767 B | `68f1f48d1590` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-job.gbrjob` | 2.700 B | `3870623e6005` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber_jlc.zip` | 269.924 B | `98ff23862a4f` | Gerber + Bohrdaten für JLCPCB (Upload) | aus KiCad exportiert. DRC siehe Prüfbericht |
| `firmware/deskhop.bin` | 262.144 B | `43cc1efa3f90` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.elf` | 386.308 B | `d4d4dc4c3867` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.uf2` | 524.288 B | `fe040011b396` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
