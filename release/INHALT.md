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
| `doku/ansicht_oben.png` | 506.488 B | `810e555cdd57` | 3D-Ansichten | gerendert |
| `doku/ansicht_unten.png` | 412.820 B | `839ef29d2691` | 3D-Ansichten | gerendert |
| `doku/bestueckung_oben.pdf` | 247.590 B | `3de3c2367af9` | Bestückungsansicht | exportiert |
| `doku/deskhop-c.step` | 98.041 B | `722e74a66d81` | 3D-Modell | exportiert |
| `doku/kupfer_oben.pdf` | 370.261 B | `5f5fda40b790` | Kupferlagen als PDF | exportiert |
| `doku/kupfer_unten.pdf` | 219.780 B | `b5c3ae169a64` | Kupferlagen als PDF | exportiert |
| `doku/schaltplan.pdf` | 802.724 B | `789459ec4cc2` | Schaltplan | ERC geprüft |
| `fertigung/bom_jlc.csv` | 2.480 B | `8a1ceca60f69` | Stückliste im JLC-Format (LCSC-Nummern) | aus Entwurfsquelle erzeugt |
| `fertigung/cpl_jlc.csv` | 4.132 B | `c064dcbb436b` | Bestückungsdaten (Pick&Place) | erzeugt; Drehlagen in JLC-Vorschau prüfen |
| `fertigung/drehlagen_pruefliste.md` | 4.526 B | `5b3e9d955b58` |  |  |
| `fertigung/gerber/deskhop-c-B_Cu.gbl` | 269.940 B | `d3ef4d11b4b5` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Mask.gbs` | 1.500 B | `4dc183266b7d` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Paste.gbp` | 452 B | `cb6086084aaa` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Silkscreen.gbo` | 7.006 B | `30a63908b886` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-Edge_Cuts.gm1` | 606 B | `f6fdad4a4ddb` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Cu.gtl` | 649.854 B | `574e07582b51` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Mask.gts` | 19.186 B | `f6567842c785` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Paste.gtp` | 17.899 B | `ddb4a4c7a0cb` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Silkscreen.gto` | 97.537 B | `f21517f07dae` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH-drl_map.gbr` | 40.019 B | `0a0b8e489df2` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH.drl` | 476 B | `5afcbe8b8825` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH-drl_map.gbr` | 106.876 B | `8b6151a5d3a1` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH.drl` | 10.618 B | `b25acb0a7491` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-job.gbrjob` | 2.700 B | `2ab6534eb1b9` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber_jlc.zip` | 274.966 B | `09d494297780` | Gerber + Bohrdaten für JLCPCB (Upload) | aus KiCad exportiert. DRC siehe Prüfbericht |
| `firmware/deskhop.bin` | 262.144 B | `43cc1efa3f90` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.elf` | 386.308 B | `d4d4dc4c3867` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.uf2` | 524.288 B | `fe040011b396` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
