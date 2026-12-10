"""Platzierung (mm, Platinenursprung links oben, y nach unten). Domäne A links; Domäne B wird gespiegelt.

Einträge: Referenz ohne Domänenziffer -> (x, y, Drehung in Grad). Referenzen der Domäne A beginnen mit 1,
Domäne B entsteht durch Spiegelung x' = W - x; die Drehung wird so angepasst, dass Bauteile zur Mitte zeigen.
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
    "U08": (19.0, 4.0, 0), "R21": (19.0, 6.8, 0), "R22": (16.2, 6.8, 90), "C27": (23.6, 7.0, 0),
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
    "C28": (21.1, 23.8, 90), "R23": (18.4, 25.8, 90), "R24": (24.4, 24.6, 90), "U09": (21.9, 28.8, 0),
}

# Mitte: Trennbauteile (unverändert, nicht gespiegelt)
X = {
    # Mittenteile punktsymmetrisch (Drehung um 180° um die Platinenmitte)
    "U301": (XC, H / 2, 0),
    "C301": (XC - 4.4, H / 2 + 1.4, 90),
    "C302": (XC + 4.4, H / 2 - 1.4, 270),
    # Module: Trennachse zwischen Pin 2 und Pin 5 liegt 1,27 mm links der Footprintmitte
    "PS301": (XC + 1.27, 11.5, 0),          # A -> B, Eingang links (oben)
    "PS302": (XC - 1.27, H - 11.5, 180),    # B -> A, Eingang rechts (unten)
    "H301": (XC, 3.6, 0),
    "H302": (XC, H - 3.6, 0),
}


def rot180(x, y, r):
    """Domäne B ist die um 180° um die Platinenmitte gedrehte Kopie von Domäne A.
    Eine Drehung erhält (anders als eine Spiegelung ohne gespiegelte Bauteile) die Pinreihenfolge,
    daher lässt sich B genauso entflechten wie A."""
    return W - x, H - y, (r + 180) % 360


def all_positions():
    pos = {}
    for k, (x, y, r) in A.items():
        letter, num = k.rstrip("0123456789"), k[len(k.rstrip("0123456789")):]
        pos[f"{letter}1{num}"] = (x, y, r)
        pos[f"{letter}2{num}"] = rot180(x, y, r)
    pos.update(X)
    return pos
