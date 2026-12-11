"""Platzierung (mm, Platinenursprung links oben, y nach unten). Domäne A links, Domäne B rechts.

Anschlusslage (seit Rev. C2): beide USB-C zu den PCs an der Oberkante (hinten), beide USB-A für Tastatur/Maus an der
Unterkante (vorne). Domäne B ist deshalb das Spiegelbild von A an der Mittelachse (x' = W - x, y gleich).
Bauteile selbst lassen sich auf derselben Seite nicht spiegeln; gen_pcb.py wählt für jedes B-Bauteil die
günstigere der beiden Drehungen, die die Gehäuseabmessungen erhalten (-r oder 180 - r).
"""
W, H = 60.0, 54.0
XC = W / 2
ISO_GAP = 4.0          # Freihaltestreifen in der Mitte (Kupferabstand der Domänen >= 4,0 mm)

# Domäne A (Referenzen mit 1xx); 'r' = Drehung in Grad (KiCad: positiv = gegen den Uhrzeigersinn)
A = {
    # USB-C zum PC, Öffnung zur Oberkante (Front 0,3 mm über der Kante)
    "J01": (9.0, 3.4, 180),
    "U01": (9.0, 11.0, 0), "R01": (12.4, 10.0, 90), "R02": (6.2, 9.9, 90),
    "R03": (9.0, 14.4, 90), "R04": (10.1, 14.4, 90),
    "C01": (15.4, 3.0, 90),
    # Modulspeisung (Primärseite des Moduls zur anderen Domäne)
    "U08": (19.0, 4.0, 0), "R21": (19.0, 6.4, 0), "R22": (16.2, 6.8, 90),
    # EMV-Eingangsfilter zwischen den Stiftreihen der Wandler (kurze Schleife Modul - Lin - Cin - GND):
    # L01 = Lin (Pad 1 MODIN rechts, Pad 2 MODIN_L links über PS301 Pin 1), C27 = Cin, Masse-Pad an PS-Pin GND_A
    "L01": (23.15, 15.65, 180), "C27": (26.45, 15.65, 0),
    # Quellenwahl, 3,3 V
    "U02": (16.0, 10.8, 0), "R05": (13.6, 12.6, 0), "R06": (13.6, 13.6, 0), "R07": (17.9, 8.6, 90),
    "C02": (16.3, 14.4, 0), "C03": (17.9, 11.4, 90),
    "U03": (16.9, 17.6, 90), "C04": (15.6, 21.4, 90),
    "R17": (15.4, 23.8, 0), "R18": (15.4, 25.0, 0),
    # RP2040 und Umgebung
    "U04": (8.5, 22.5, 0),
    "U05": (2.8, 14.2, 90), "R11": (6.4, 14.0, 90), "R09": (7.5, 14.0, 90), "C24": (6.4, 16.6, 90),
    "C21": (8.3, 16.9, 90), "C16": (11.6, 16.9, 90), "C18": (12.8, 16.9, 90), "C19": (14.0, 16.4, 90),
    "C15": (11.6, 14.6, 90), "C14": (13.3, 18.9, 90), "C17": (14.5, 19.2, 90),
    "C13": (13.6, 24.6, 90), "C11": (3.4, 23.6, 90), "C10": (3.4, 19.4, 90),
    "C12": (9.9, 27.6, 0), "C20": (11.9, 27.4, 0), "R08": (12.6, 29.6, 90),
    "Y01": (8.1, 30.8, 270), "R10": (10.4, 30.0, 90), "C22": (5.6, 29.0, 90), "C23": (10.8, 32.4, 90),
    "TP01": (1.3, 24.4, 0), "TP02": (1.3, 26.6, 0), "TP04": (1.3, 31.0, 0), "TP05": (3.45, 28.9, 0),
    "TP03": (14.8, 31.0, 0),
    "R12": (22.0, 47.0, 90), "D01": (22.0, 50.6, 90),
    # USB-A für Tastatur/Maus, Öffnung zur Unterkante (Flansch an der Kante)
    "J02": (9.0, 47.5, 0),
    "U07": (8.0, 36.4, 0), "R15": (4.0, 33.4, 90), "R16": (5.1, 33.4, 90),
    "C25": (2.0, 37.8, 90), "C26": (2.0, 33.9, 90),
    "U06": (14.2, 36.4, 0), "R13": (17.2, 37.2, 90), "R14": (17.2, 35.0, 90),
    "R19": (19.0, 34.2, 90), "R20": (19.0, 36.4, 90),
    # Modulausgang (Sekundärseite des Moduls von der anderen Domäne)
    # L02 = Lout (Pad 1 an PS302 Pin 7, Pad 2 MODOUT), C28 = Cout direkt dahinter
    "L02": (19.9, 15.65, 90), "C28": (19.9, 19.2, 90),
    "R23": (18.4, 25.8, 90), "R24": (23.9, 25.5, 0), "U09": (21.9, 28.8, 0),
}

# Mitte: Trennbauteile (spiegelsymmetrisch zur Mittelachse)
X = {
    "U301": (XC, H / 2, 0),
    "C301": (XC - 4.4, H / 2 + 1.4, 90),
    "C302": (XC + 4.4, H / 2 + 1.4, 90),
    # Module: Trennachse zwischen Pin 2 und Pin 5 liegt 1,27 mm links der Footprintmitte.
    # Beide Eingänge liegen oben (Modulspeisung U08 je Domäne an der Oberkante), daher beide Module oben.
    # Rev. C3: Stiftreihe sitzt 0,7 mm vor der Rückseite, der Körper ragt 5,3 mm zur Pin-1-links-Seite (+y bei 0°).
    # Die Drehung ist durch die Trennachse festgelegt (PS301 Eingang links = 0°, PS302 Eingang rechts = 180°),
    # deshalb muss PS302 OBEN liegen (Körper nach oben) und PS301 darunter (Körper nach unten). In Rev. C2 war
    # es umgekehrt: die Körper hätten sich um 3,5 mm überlappt.
    # Abstand der Stiftreihen 5,6 mm: dazwischen liegen die EMV-Filter (Lin/Cin bzw. Lout) beider Seiten.
    "PS302": (XC - 1.27, 12.85, 180),       # B -> A, Eingang rechts, Körper y 7,55..13,55
    "PS301": (XC + 1.27, 18.45, 0),         # A -> B, Eingang links, Körper y 17,75..23,75
    # Y-Kondensator GND_A-GND_B, nur Platz (nicht bestückt), Raster 7,5 mm über den Trennstreifen
    "C303": (XC - 3.75, 33.5, 0),          # Footprint-Ursprung = Pad 1 -> Pads bei XC -+ 3,75 (außerhalb des Streifens)
    "H301": (XC, 3.6, 0),
    "H302": (XC, H - 3.6, 0),
}


# RP2040-Kern: auf Seite B verschoben statt gespiegelt. Der Chip selbst lässt sich auf derselben Lage nicht spiegeln;
# mit gespiegeltem Umfeld (Quarz, Flash, Entkopplung) kreuzen sich XIN/XOUT und die QSPI-Leitungen, die Masse um den
# Chip zerfällt in Inseln. Verschoben bleibt die erprobte Verdrahtung von Seite A erhalten.
CORE = ["U04", "U05", "R11", "R09", "C24", "C21", "C16", "C18", "C19", "C15", "C14", "C17", "C13", "C11", "C10",
        "C12", "C20", "R08", "Y01", "R10", "C22", "C23", "TP01", "TP02", "TP04", "TP05", "TP03", "R03", "R04",
        "J01", "U01", "R01", "R02"]        # USB-C-Eingang gehört mit dazu (USB-Leitungen zum Chip wie auf A)
CORE_DX = 44.0                         # so weit rechts wie möglich (C217 an der Kante), Platz für die Spannungsgruppe
# Seite B: Verschiebungen gespiegelter Gruppen, um dem verschobenen Kern Platz zu machen (dx, dy in mm)
B_SHIFT = {}
# Absolute Lagen einzelner B-Teile (x, y, r), gesetzt nach Freiflächenplan (tools/plot_boxes.py)
B_POS = {
    # Quellenwahl und 3,3 V in der Spalte zwischen Modul PS301/PS302 und Flash
    "R07": (44.9, 8.3, 90), "U02": (42.65, 9.6, 180), "R05": (43.1, 11.6, 180), "R06": (43.1, 12.6, 180),
    "C03": (42.5, 13.9, 0),
    # Rev. C3: LDO mit Ein-/Ausgangskondensator rechts neben/unter PS301 (dessen Körper reicht bis x 41,5)
    "U03": (43.3, 20.1, 90), "C02": (45.1, 23.2, 0), "C04": (42.25, 23.4, 90),
    # Cout der B-Seite: das Spiegelbild läge im Körper von PS301 (asymmetrisch versetzt) -> rechts daneben
    "C28": (42.6, 16.25, 90),
    # zweiter Grundlastwiderstand der B-Seite: Spiegelbild läge unter PS301 -> freie Fläche über J202
    "R23": (37.5, 38.5, 0),
    # Spannungsteiler SYS_SENSE (unkritisch) in die freie Fläche unter U209
    "R17": (38.0, 31.4, 0), "R18": (38.0, 32.4, 0),
    # Prüfpunkte und Pull-ups der USB-A-Seite in freie Flächen
    "TP01": (43.9, 26.0, 0), "TP02": (43.9, 28.2, 0), "TP04": (43.9, 30.4, 0), "TP03": (47.0, 32.6, 0),
    "R15": (55.6, 36.6, 0), "R16": (55.6, 37.6, 0),
}
B_FIXED = set()                        # B-Referenzen mit fester Drehung (gen_pcb.py optimiert sie nicht)


def mirror(x, y, r, ref=""):
    """Domäne B = Spiegelbild von A an der Mittelachse. Steckverbinder behalten ihre Öffnungsrichtung (-r);
    für alle anderen Teile ist 180 - r der Startwert, gen_pcb.py prüft zusätzlich -r."""
    rr = (-r) % 360 if ref.startswith("J") else (180 - r) % 360
    return W - x, y, rr


def all_positions():
    pos = {}
    for k, (x, y, r) in A.items():
        letter, num = k.rstrip("0123456789"), k[len(k.rstrip("0123456789")):]
        pos[f"{letter}1{num}"] = (x, y, r)
        if k in B_POS:
            pos[f"{letter}2{num}"] = B_POS[k]
            if k in CORE:
                B_FIXED.add(f"{letter}2{num}")
        elif k in CORE:
            pos[f"{letter}2{num}"] = (x + CORE_DX, y, r)
            B_FIXED.add(f"{letter}2{num}")
        else:
            mx, my, mr = mirror(x, y, r, letter)
            dx, dy = B_SHIFT.get(k, (0.0, 0.0))
            pos[f"{letter}2{num}"] = (mx + dx, my + dy, mr)
    pos.update(X)
    return pos
