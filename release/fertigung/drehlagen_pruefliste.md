# Drehlagen-Prüfliste für die JLC-Bestückungsvorschau

Erzeugt von `tools/gen_fab.py`. Die CPL-Drehung = KiCad-Drehung + Korrektur aus `tools/jlc_korrekturen.csv`.
Die Korrekturen sind Erfahrungswerte bzw. ungeprüft (Spalte Sicherheit); **jede Zeile in der JLC-Vorschau abhaken**:
Pin-1-Markierung des Bauteilbilds muss auf der Pin-1-Markierung des Bestückungsdrucks/Pads liegen, gepolte Teile
(LED: Kathode, Module: Pin 1 = eckiges Pad) richtig herum. Falsche Teile in der Vorschau drehen oder in
`tools/jlc_korrekturen.csv` korrigieren und `tools/export.sh` erneut ausführen.

| ✓ | Bauteile (KiCad-Drehung → CPL-Drehung) | Footprint | Korrektur | Sicherheit | Quelle |
|---|---|---|---|---|---|
| ☐ | C101 (90°→90°), C103 (90°→90°), C104 (90°→90°), C110 (90°→90°), C111 (90°→90°), C112 (0°→0°), C113 (90°→90°), C114 (90°→90°), C115 (90°→90°), C116 (90°→90°), C117 (90°→90°), C118 (90°→90°), C119 (90°→90°), C120 (0°→0°), C121 (90°→90°), C122 (90°→90°), C123 (90°→90°), C124 (90°→90°), C127 (0°→0°), C201 (270°→270°), C203 (270°→270°), C204 (270°→270°), C210 (270°→270°), C211 (270°→270°), C212 (180°→180°), C213 (270°→270°), C214 (270°→270°), C215 (270°→270°), C216 (270°→270°), C217 (270°→270°), C218 (270°→270°), C219 (270°→270°), C220 (180°→180°), C221 (270°→270°), C222 (270°→270°), C223 (270°→270°), C224 (270°→270°), C227 (180°→180°), C301 (90°→90°), C302 (270°→270°) | C_0402_1005Metric | 0° | unkritisch | ungepolt |
| ☐ | C102 (0°→0°), C125 (90°→90°), C126 (90°→90°), C128 (90°→90°), C202 (180°→180°), C225 (270°→270°), C226 (270°→270°), C228 (270°→270°) | C_0805_2012Metric | 0° | unkritisch | ungepolt |
| ☐ | D101 (90°→90°), D201 (270°→270°) | LED_0603_1608Metric | 0° | Polarität in Vorschau prüfen | kein Eintrag |
| ☐ | J101 (180°→0°), J201 (0°→180°) | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | 180° | Erfahrungswert | JLCKicadTools cpl_rotations_db |
| ☐ | J102 (0°→0°), J202 (180°→180°) | USB_A_Receptacle_XKB_U231-091N-4BLRA00-S | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
| ☐ | PS301 (0°→0°), PS302 (180°→180°) | SIP7_F_S-1WR3 | 0° | unbekannt – in Vorschau prüfen | eigener Footprint |
| ☐ | R101 (90°→90°), R102 (90°→90°), R103 (90°→90°), R104 (90°→90°), R105 (0°→0°), R106 (0°→0°), R107 (90°→90°), R108 (90°→90°), R109 (90°→90°), R110 (90°→90°), R111 (90°→90°), R112 (90°→90°), R113 (90°→90°), R114 (90°→90°), R115 (90°→90°), R116 (90°→90°), R117 (0°→0°), R118 (0°→0°), R119 (90°→90°), R120 (90°→90°), R121 (0°→0°), R122 (90°→90°), R201 (270°→270°), R202 (270°→270°), R203 (270°→270°), R204 (270°→270°), R205 (180°→180°), R206 (180°→180°), R207 (270°→270°), R208 (270°→270°), R209 (270°→270°), R210 (270°→270°), R211 (270°→270°), R212 (270°→270°), R213 (270°→270°), R214 (270°→270°), R215 (270°→270°), R216 (270°→270°), R217 (180°→180°), R218 (180°→180°), R219 (270°→270°), R220 (270°→270°), R221 (180°→180°), R222 (270°→270°) | R_0402_1005Metric | 0° | unkritisch | ungepolt |
| ☐ | R123 (90°→90°), R124 (90°→90°), R223 (270°→270°), R224 (270°→270°) | R_1206_3216Metric | 0° | unkritisch | ungepolt |
| ☐ | U101 (0°→270°), U107 (0°→270°), U201 (180°→90°), U207 (180°→90°) | SOT-23-6 | -90° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOT-23) |
| ☐ | U102 (0°→0°), U202 (180°→180°) | SOT-583-8 | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
| ☐ | U103 (90°→0°), U106 (0°→270°), U108 (0°→270°), U109 (0°→270°), U203 (270°→180°), U206 (180°→90°), U208 (180°→90°), U209 (180°→90°) | SOT-23-5 | -90° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOT-23) |
| ☐ | U104 (0°→270°), U204 (180°→90°) | QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm | 270° | übertragen – in Vorschau prüfen | JLCKicadTools (^RP2040-QFN-56) übertragen auf gleiches Pinbild |
| ☐ | U105 (90°→0°), U205 (270°→180°) | SOIC-8_3.9x4.9mm_P1.27mm | 270° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOIC-) |
| ☐ | U301 (0°→270°) | SOIC-8_3.9x4.9mm_P1.27mm_Iso4mm | 270° | Erfahrungswert | JLCKicadTools cpl_rotations_db (^SOIC-) |
| ☐ | Y101 (270°→270°), Y201 (90°→90°) | Crystal_SMD_3225-4Pin_3.2x2.5mm | 0° | unbekannt – in Vorschau prüfen | kein Eintrag |
