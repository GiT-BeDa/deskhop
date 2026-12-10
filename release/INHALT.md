# DeskHop-C Rev. C1 – Paketinhalt

Stand: 2026-12-10. Prüfsummen: `SHA256SUMS` (prüfen mit `sha256sum -c SHA256SUMS`).

## Status

- Leiterplatte: DRC 0 Fehler, 0 nicht verbundene Elemente, 0 Paritätsabweichungen (KiCad 9, Details `docs/pruefbericht.md`).
- Bestellreife: **Erstmuster-bestellfähig nur, wenn die drei Werte oben 0 sind** und die Drehlagen in der JLC-Vorschau geprüft wurden.
- Gemessen: nichts. Keine Hardware gefertigt; alle Aussagen sind berechnet, simuliert, kompiliert oder geometrisch geprüft.
- Bestellung: nicht ausgelöst.

## Dateien

| Datei | Größe | SHA256 (Anfang) | Zweck | Stand |
|---|---|---|---|---|
| `doku/ansicht_oben.png` | 509.592 B | `5b71560f7143` | 3D-Ansichten | gerendert |
| `doku/ansicht_unten.png` | 416.839 B | `13945482ee36` | 3D-Ansichten | gerendert |
| `doku/bestueckung_oben.pdf` | 247.448 B | `10490d0ec383` | Bestückungsansicht | exportiert |
| `doku/deskhop-c.step` | 98.072 B | `076fa149ad88` | 3D-Modell | exportiert |
| `doku/kupfer_oben.pdf` | 374.029 B | `6519877500e0` | Kupferlagen als PDF | exportiert |
| `doku/kupfer_unten.pdf` | 224.559 B | `a96f7288761e` | Kupferlagen als PDF | exportiert |
| `doku/schaltplan.pdf` | 802.692 B | `5cec38bb7970` | Schaltplan | ERC geprüft |
| `fertigung/bom_jlc.csv` | 2.480 B | `8a1ceca60f69` | Stückliste im JLC-Format (LCSC-Nummern) | aus Entwurfsquelle erzeugt |
| `fertigung/cpl_jlc.csv` | 4.182 B | `1c52df42a486` | Bestückungsdaten (Pick&Place) | erzeugt; Drehlagen in JLC-Vorschau prüfen |
| `fertigung/drehlagen_pruefliste.md` | 4.648 B | `6a1cb2191c35` |  |  |
| `fertigung/gerber/deskhop-c-B_Cu.gbl` | 291.463 B | `df6c313f7713` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Mask.gbs` | 1.501 B | `9ffe409a2417` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Paste.gbp` | 452 B | `4a69a71b4fdb` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-B_Silkscreen.gbo` | 6.767 B | `47aa2552da56` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-Edge_Cuts.gm1` | 606 B | `ef29d8c209e9` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Cu.gtl` | 659.158 B | `6d1df4779d1f` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Mask.gts` | 20.801 B | `10238ae09750` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Paste.gtp` | 19.624 B | `997b735330f4` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-F_Silkscreen.gto` | 89.087 B | `70fc0272a715` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH-drl_map.gbr` | 40.017 B | `fef15ffe34fe` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-NPTH.drl` | 475 B | `c83d083f83d7` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH-drl_map.gbr` | 108.144 B | `a9905ee7a23d` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-PTH.drl` | 10.713 B | `f2ff16def31d` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber/deskhop-c-job.gbrjob` | 2.700 B | `f82cee194319` | Einzeldateien Gerber/Excellon/Bohrplan | exportiert |
| `fertigung/gerber_jlc.zip` | 280.968 B | `844bc65d30fb` | Gerber + Bohrdaten für JLCPCB (Upload) | aus KiCad exportiert. DRC siehe Prüfbericht |
| `firmware/deskhop.bin` | 262.144 B | `43cc1efa3f90` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.elf` | 386.308 B | `d4d4dc4c3867` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
| `firmware/deskhop.uf2` | 524.288 B | `fe040011b396` | Firmware-Abbilder (UF2/BIN/ELF) | kompiliert. nicht auf Hardware getestet |
