# DeskHop-C Rev. C3 – Paketinhalt

Stand: 2026-12-11. Prüfsummen: `SHA256SUMS` (prüfen mit `sha256sum -c SHA256SUMS`).

## Status

- Leiterplatte: DRC 0 Fehler, 0 nicht verbundene Elemente, 0 Paritätsabweichungen (KiCad 9, Details `docs/pruefbericht.md`).
- Bestellreife: **Erstmuster-bestellfähig nur, wenn die drei Werte oben 0 sind** und die Drehlagen in der JLC-Vorschau geprüft wurden.
- Gemessen: nichts. Keine Hardware gefertigt; alle Aussagen sind berechnet, simuliert, kompiliert oder geometrisch geprüft.
- Bestellung: nicht ausgelöst.

## Dateien

| Datei | Größe | SHA256 (Anfang) | Zweck | Stand |
|---|---|---|---|---|
| `doku/ansicht_oben.png` | 481.215 B | `0c8c068d561a` | 3D-Ansichten | gerendert |
| `doku/ansicht_unten.png` | 391.140 B | `048701291146` | 3D-Ansichten | gerendert |
| `doku/bestueckung_oben.pdf` | 255.822 B | `7826e8bfd42e` | Bestückungsansicht | exportiert |
| `doku/deskhop-c.step` | 101.256 B | `5efea5d19284` | 3D-Modell | exportiert |
| `doku/kupfer_oben.pdf` | 352.935 B | `9b9540d5fc55` | Kupferlagen als PDF | exportiert |
| `doku/kupfer_unten.pdf` | 204.502 B | `2b1e0de29d3c` | Kupferlagen als PDF | exportiert |
| `doku/schaltplan.pdf` | 829.812 B | `d14316cbfa67` | Schaltplan | ERC geprüft |
| `fertigung/bom_jlc.csv` | 2.562 B | `3b04e2c6f2d0` | Stückliste im JLC-Format (LCSC-Nummern) | aus Entwurfsquelle erzeugt |
| `fertigung/cpl_jlc.csv` | 4.262 B | `058352d9f354` | Bestückungsdaten (Pick&Place) | erzeugt; Drehlagen in JLC-Vorschau prüfen |
| `fertigung/drehlagen_pruefliste.md` | 4.665 B | `76f0dbf4d363` |  |  |
| `fertigung/gerber/deskhop-c-B_Cu.gbl` | 282.347 B | `83b6395a8d6a` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Mask.gbs` | 1.591 B | `8cf926f02359` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Paste.gbp` | 452 B | `d07e1980f701` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Silkscreen.gbo` | 7.241 B | `3dc0bdec821e` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-Edge_Cuts.gm1` | 606 B | `087552f22dee` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Cu.gtl` | 655.858 B | `42b0f2861db0` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Mask.gts` | 20.105 B | `495524bea1ed` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Paste.gtp` | 18.727 B | `db6f5258f366` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Silkscreen.gto` | 99.577 B | `e8cf224546c4` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH-drl_map.gbr` | 40.019 B | `6ff16dcd978b` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH.drl` | 476 B | `611593ad774e` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH-drl_map.gbr` | 85.836 B | `f87b9ff7225f` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH.drl` | 6.813 B | `f1a81c890bf9` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-job.gbrjob` | 2.700 B | `8fb3b11d1687` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber_jlc.zip` | 278.097 B | `705091f60465` | Gerber + Bohrdaten für JLCPCB (Upload) | aus KiCad exportiert. DRC siehe Prüfbericht |
| `firmware/deskhop.bin` | 262.144 B | `43cc1efa3f90` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.elf` | 386.308 B | `d4d4dc4c3867` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.uf2` | 524.288 B | `fe040011b396` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
