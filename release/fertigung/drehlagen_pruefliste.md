# Drehlagen-Prüfliste für die JLC-Bestückungsvorschau

Erzeugt von `tools/gen_fab.py`. Die CPL-Drehung = KiCad-Drehung + Korrektur aus `tools/jlc_korrekturen.csv`.
Die Korrekturen sind Erfahrungswerte bzw. ungeprüft (Spalte Sicherheit); **jede Zeile in der JLC-Vorschau abhaken**:
Pin-1-Markierung des Bauteilbilds muss auf der Pin-1-Markierung des Bestückungsdrucks/Pads liegen, gepolte Teile
(LED: Kathode, Module: Pin 1 = eckiges Pad) richtig herum. Falsche Teile in der Vorschau drehen oder in
`tools/jlc_korrekturen.csv` korrigieren und `tools/export.sh` erneut ausführen.

| ✓ | Bauteile (KiCad-Drehung → CPL-Drehung) | Footprint | Korrektur | Sicherheit | Quelle |
|---|---|---|---|---|---|
| ☐ | C101 (90°→90°), C103 (90°→90°), C104 (90°→90°), C110 (90°→90°), C111 (90°→90°), C112 (0°→0°), C113 (90°→90°), C114 (90°→90°), C115 (90°→90°), C116 (90°→90°), C117 (90°→90°), C118 (90°→90°), C119 (90°→90°), C120 (0°→0°), C121 (90°→90°), C122 (90°→90°), C123 (90°→90°), C124 (90°→90°), C201 (90°→90°), C203 (0°→0°), C204 (90°→90°), C210 (90°→90°), C211 (90°→90°), C212 (0°→0°), C213 (90°→90°), C214 (90°→90°), C215 (90°→90°), C216 (90°→90°), C217 (90°→90°), C218 (90°→90°), C219 (90°→90°), C220 (0°→0°), C221 (90°→90°), C222 (90°→90°), C223 (90°→90°), C224 (90°→90°), C301 (90°→90°), C302 (90°→90°) | C_0402_1005Metric | 0° | unkritisch | ungepolt |
| ☐ | C102 (0°→0°), C125 (90°→90°), C126 (90°→90°), C127 (0°→0°), C128 (90°→90°), C202 (0°→0°), C225 (90°→90°), C226 (90°→90°), C227 (180°→180°), C228 (90°→90°) | C_0805_2012Metric | 0° | unkritisch | ungepolt |
| ☐ | D101 (90°→90°), D201 (90°→90°) | LED_0603_1608Metric | 0° | Polarität in Vorschau prüfen | kein Eintrag |
| ☐ | J101 (180°→0°), J201 (180°→0°) | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | 180° | Erfahrungswert | JLCKicadTools cpl_rotations_db |
| ☐ | J102 (0°→0°), J202 (0°→0°) | USB_A_Receptacle_XKB_U231-091N-4BLRA00-S | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
| ☐ | L101 (180°→180°), L102 (90°→90°), L201 (0°→0°), L202 (90°→90°) | L_FTC252012 | 0° | unkritisch | ungepolt (Drossel) |
| ☐ | PS301 (0°→0°), PS302 (180°→180°) | SIP7_F_S-1WR3 | 0° | unbekannt – in Vorschau prüfen | eigener Footprint |
| ☐ | R101 (90°→90°), R102 (90°→90°), R103 (90°→90°), R104 (90°→90°), R105 (0°→0°), R106 (0°→0°), R107 (90°→90°), R108 (90°→90°), R109 (90°→90°), R110 (90°→90°), R111 (90°→90°), R112 (90°→90°), R113 (90°→90°), R114 (90°→90°), R115 (90°→90°), R116 (90°→90°), R117 (0°→0°), R118 (0°→0°), R119 (90°→90°), R120 (90°→90°), R121 (0°→0°), R122 (90°→90°), R201 (90°→90°), R202 (90°→90°), R203 (90°→90°), R204 (90°→90°), R205 (180°→180°), R206 (180°→180°), R207 (90°→90°), R208 (90°→90°), R209 (90°→90°), R210 (90°→90°), R211 (90°→90°), R212 (90°→90°), R213 (90°→90°), R214 (90°→90°), R215 (0°→0°), R216 (0°→0°), R217 (0°→0°), R218 (0°→0°), R219 (90°→90°), R220 (90°→90°), R221 (180°→180°), R222 (90°→90°) | R_0402_1005Metric | 0° | unkritisch | ungepolt |
| ☐ | R123 (90°→90°), R124 (0°→0°), R223 (0°→0°), R224 (180°→180°) | R_1206_3216Metric | 0° | unkritisch | ungepolt |
| ☐ | U101 (0°→270°), U107 (0°→270°), U201 (0°→270°), U207 (0°→270°) | SOT-23-6 | -90° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOT-23) |
| ☐ | U102 (0°→0°), U202 (0°→0°) | SOT-583-8 | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
| ☐ | U103 (90°→0°), U106 (0°→270°), U108 (0°→270°), U109 (0°→270°), U203 (90°→0°), U206 (0°→270°), U208 (0°→270°), U209 (0°→270°) | SOT-23-5 | -90° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOT-23) |
| ☐ | U104 (0°→270°), U204 (0°→270°) | QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm | 270° | übertragen – in Vorschau prüfen | JLCKicadTools (^RP2040-QFN-56) übertragen auf gleiches Pinbild |
| ☐ | U105 (90°→0°), U205 (90°→0°) | SOIC-8_3.9x4.9mm_P1.27mm | 270° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOIC-) |
| ☐ | U301 (0°→270°) | SOIC-8_3.9x4.9mm_P1.27mm_Iso4mm | 270° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOIC-) |
| ☐ | Y101 (270°→270°), Y201 (270°→270°) | Crystal_SMD_3225-4Pin_3.2x2.5mm | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
