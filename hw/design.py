"""DeskHop-C – maßgebliche Entwurfsbeschreibung (einzige Quelle für Schaltplan, PCB und Stückliste).

Zwei gleich aufgebaute Domänen A und B (je ein RP2040, eine USB-C-Buchse zum PC, eine USB-A-Buchse
für Tastatur bzw. Maus). Galvanische Trennung zwischen den Domänen; Datenpfad über ISO7721,
Energiepfad über je ein 3-kV-Isolationsmodul F0505S-1WR3 pro Richtung.

Versorgungskonzept je Domäne d:
  d_VBUS (eigener PC)  --TPS2116 VIN1 (Vorrang)--+
  d_AUX  (vom Modul)   --TPS2116 VIN2------------+--> d_SYS --> ME6211C33 --> d_3V3 --> RP2040, Flash, ISO
                                                         +--> SY6280 (PORT_EN) --> d_VPORT --> USB-A
  d_VBUS --SY6280 (MOD_EN)--> d_MODIN --> Modul --> (andere Domäne) e_MODOUT --> ME6211C50 --> e_AUX
Das Modul wird nur aus dem eigenen PC-Eingang gespeist, nie aus d_SYS: keine Selbstspeiseschleife.
"""

PROJECT = "DeskHop-C"
REVISION = "C3"

# --------------------------------------------------------------------------------------------
# Bauteilkatalog: Schlüssel -> (Symbol, Footprint, Wert, Hersteller-Teilenummer, Hersteller, LCSC)
# --------------------------------------------------------------------------------------------
R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"

PARTS = {
    "R27":   ("Device:R", R0402, "27R", "0402WGF270JTCE", "UNI-ROYAL", "C25100"),
    "R1k":   ("Device:R", R0402, "1k", "0402WGF1001TCE", "UNI-ROYAL", "C11702"),
    "R470":  ("Device:R", R0402, "470R", "0402WGF4700TCE", "UNI-ROYAL", "C25117"),   # LED-Vorwiderstand wie Pico (GP25, 470 Ohm)
    "R5k1":  ("Device:R", R0402, "5.1k", "0402WGF5101TCE", "UNI-ROYAL", "C25905"),
    "R10k":  ("Device:R", R0402, "10k", "0402WGF1002TCE", "UNI-ROYAL", "C25744"),
    "R15k":  ("Device:R", R0402, "15k", "0402WGF1502TCE", "UNI-ROYAL", "C25756"),
    "R22k":  ("Device:R", R0402, "22k", "0402WGF2202TCE", "UNI-ROYAL", "C25768"),
    "R100k": ("Device:R", R0402, "100k", "0402WGF1003TCE", "UNI-ROYAL", "C25741"),
    "R470_1206": ("Device:R", R1206, "470R 0.25W", "1206W4F4700T5E", "UNI-ROYAL", "C4502"),   # Grundlast: Mindestlast F0505S 20 mA
    "C33p":  ("Device:C", C0402, "33pF C0G", "0402CG330J500NT", "FH", "C1562"),
    "C100n": ("Device:C", C0402, "100nF", "CL05B104KO5NNNC", "Samsung", "C1525"),
    "C1u":   ("Device:C", C0402, "1uF", "CL05A105KA5NQNC", "Samsung", "C52923"),
    "C4u7":  ("Device:C", C0402, "4.7uF 10V", "CL05A475MP5NRNC", "Samsung", "C23733"),
    "C10u":  ("Device:C", C0805, "10uF 25V", "CL21A106KAYNNNE", "Samsung", "C15850"),
    "C22u":  ("Device:C", C0805, "22uF 25V", "CL21A226MAQNNNE", "Samsung", "C45783"),
    # EMV-Filter der Wandler nach YLPTEC F_S-1WR3 Datenblatt S. 4, Bild 2 / Tabelle 2: Lin = Lout = 4,7 uH
    "L4u7":  ("Device:L", "deskhop:L_FTC252012", "4.7uH 1.8A", "FTC252012S4R7MBCA", "cjiang", "C5832374"),
    # Y-Kondensator ueber die Trennung: nur Platz vorgesehen, NICHT bestueckt (kein LCSC-Teil -> nicht in BOM/CPL)
    "CY":    ("Device:C", "Capacitor_THT:C_Disc_D8.0mm_W5.0mm_P7.50mm", "Y1 1nF 400VAC DNP", None, None, None),
    "LED":   ("Device:LED", "LED_SMD:LED_0603_1608Metric", "rot", "KT-0603R", "Hubei KENTO", "C2286"),
    "XTAL":  ("Device:Crystal_GND24", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "12MHz 20pF", "X322512MSB4SI", "YXC", "C9002"),
    "RP2040": ("MCU_RaspberryPi:RP2040", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm", "RP2040", "RP2040", "Raspberry Pi", "C2040"),
    "FLASH": ("Memory_Flash:W25Q16JVSS", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "W25Q16JVSNIQ", "W25Q16JVSNIQ", "Winbond", "C2456211"),
    "MUX":   ("Power_Management:TPS2116DRL", "Package_TO_SOT_SMD:SOT-583-8", "TPS2116DRLR", "TPS2116DRLR", "TI", "C3235557"),
    "LDO33": ("Regulator_Linear:ME6211C33M5", "Package_TO_SOT_SMD:SOT-23-5", "ME6211C33M5G-N", "ME6211C33M5G-N", "MICRONE", "C82942"),
    "LDO50": ("Regulator_Linear:ME6211C33M5", "Package_TO_SOT_SMD:SOT-23-5", "ME6211C50M5G-N", "ME6211C50M5G-N", "MICRONE", "C236670"),
    "SW":    ("deskhop:SY6280AAC", "Package_TO_SOT_SMD:SOT-23-5", "SY6280AAC", "SY6280AAC", "Silergy", "C55136"),
    "ESD":   ("Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6", "USBLC6-2SC6", "TECH PUBLIC", "C2687116"),
    "USBC":  ("Connector:USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "USB-C (zum PC)", "TYPE-C-31-M-12", "Korean Hroparts", "C165948"),
    "USBA":  ("Connector:USB3_A", "Connector_USB:USB_A_Receptacle_XKB_U231-091N-4BLRA00-S", "USB-A (Eingabegerät)", "U231-091N-4BLRA00-S", "XKB", "C2880618"),
    "ISO":   ("Isolator:ISO7721D", "deskhop:SOIC-8_3.9x4.9mm_P1.27mm_Iso4mm", "ISO7721DR", "ISO7721DR", "TI", "C366164"),
    "MOD":   ("deskhop:F0505S-1WR3", "deskhop:SIP7_F_S-1WR3", "F0505S-1WR3 3kVDC", "F0505S-1WR3", "YLPTEC", "C2992398"),
    "TP":    ("Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm", "TP", None, None, None),
    "HOLE":  ("Mechanical:MountingHole", "MountingHole:MountingHole_3.2mm_M3", "M3 isolierend", None, None, None),
}

# --------------------------------------------------------------------------------------------
# Netzliste
# --------------------------------------------------------------------------------------------
COMPONENTS = []   # dict(ref, part, nets={pin: net}, domain, block)


def add(ref, part, nets, domain, block):
    COMPONENTS.append({"ref": ref, "part": part, "nets": nets, "domain": domain, "block": block})


def domain(d):
    """Eine Domäne: d in ('A','B'). Referenzen 1xx (A) bzw. 2xx (B)."""
    p = "1" if d == "A" else "2"
    o = "B" if d == "A" else "A"
    G = "GND_" + d
    n = lambda s: f"{d}_{s}"
    r = lambda i: f"R{p}{i:02d}"
    c = lambda i: f"C{p}{i:02d}"
    u = lambda i: f"U{p}{i:02d}"
    tx, rx = ("GPIO12", "GPIO13") if d == "A" else ("GPIO16", "GPIO17")

    # --- USB-C zum Rechner -------------------------------------------------------------
    blk = "USB-C Eingang"
    add(f"J{p}01", "USBC", {"A1": G, "B1": G, "A12": G, "B12": G, "S1": G,
                            "A4": n("VBUS"), "A9": n("VBUS"), "B4": n("VBUS"), "B9": n("VBUS"),
                            "A5": n("CC1"), "B5": n("CC2"), "A6": n("UDP"), "B6": n("UDP"),
                            "A7": n("UDM"), "B7": n("UDM"), "A8": None, "B8": None}, d, blk)
    add(r(1), "R5k1", {"1": n("CC1"), "2": G}, d, blk)
    add(r(2), "R5k1", {"1": n("CC2"), "2": G}, d, blk)
    add(u(1), "ESD", {"1": n("UDP"), "6": n("UDP"), "3": n("UDM"), "4": n("UDM"), "5": n("VBUS"), "2": G}, d, blk)
    add(r(3), "R27", {"1": n("UDP"), "2": n("USB_DP")}, d, blk)
    add(r(4), "R27", {"1": n("UDM"), "2": n("USB_DM")}, d, blk)
    add(c(1), "C4u7", {"1": n("VBUS"), "2": G}, d, blk)

    # --- Quellenwahl und Versorgung ----------------------------------------------------------
    blk = "Quellenwahl und 3,3 V"
    add(u(2), "MUX", {"3": n("VBUS"), "6": n("AUX"), "2": n("SYS"), "7": n("SYS"), "5": n("VBUS"),
                      "4": n("PR1"), "8": n("LOCAL_PWR"), "1": G}, d, blk)
    add(r(5), "R22k", {"1": n("VBUS"), "2": n("PR1")}, d, blk)
    add(r(6), "R10k", {"1": n("PR1"), "2": G}, d, blk)
    add(r(7), "R10k", {"1": n("3V3"), "2": n("LOCAL_PWR")}, d, blk)
    add(c(2), "C22u", {"1": n("SYS"), "2": G}, d, blk)
    add(c(3), "C1u", {"1": n("AUX"), "2": G}, d, blk)
    add(u(3), "LDO33", {"1": n("SYS"), "3": n("SYS"), "2": G, "5": n("3V3"), "4": None}, d, blk)
    add(c(4), "C4u7", {"1": n("3V3"), "2": G}, d, blk)
    add(r(17), "R22k", {"1": n("SYS"), "2": n("SYS_SENSE")}, d, blk)
    add(r(18), "R22k", {"1": n("SYS_SENSE"), "2": G}, d, blk)

    # --- RP2040 ---------------------------------------------------------------------------
    blk = "RP2040"
    rp = {"1": n("3V3"), "10": n("3V3"), "22": n("3V3"), "33": n("3V3"), "42": n("3V3"), "49": n("3V3"),
          "43": n("3V3"), "44": n("3V3"), "48": n("3V3"), "45": n("1V1"), "23": n("1V1"), "50": n("1V1"),
          "57": G, "19": G, "20": n("XIN"), "21": n("XOUT"), "24": n("SWCLK"), "25": n("SWDIO"), "26": n("RUN"),
          "46": n("USB_DM"), "47": n("USB_DP"),
          "51": n("QSPI_SD3"), "52": n("QSPI_SCLK"), "53": n("QSPI_SD0"), "54": n("QSPI_SD2"),
          "55": n("QSPI_SD1"), "56": n("QSPI_SS"),
          "4": n("PORT_EN"), "5": n("MOD_EN"), "17": n("HDP_R"), "18": n("HDM_R"),
          "36": n("LOCAL_PWR"), "37": n("LED_R"), "38": n("SYS_SENSE"), "39": n("PORT_SENSE")}
    gp = {"GPIO%d" % i: str(pin) for i, pin in zip(range(0, 16), [2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18])}
    gp.update({"GPIO%d" % i: str(pin) for i, pin in zip(range(16, 30), [27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41])})
    rp[gp[tx]] = n("UART_TX")
    if d == "A":
        rp[gp[rx]] = n("UART_RX")
    else:
        rp[gp[rx]] = n("UART_RX")
    for pin in range(1, 57):
        rp.setdefault(str(pin), None)
    add(u(4), "RP2040", rp, d, blk)
    for i in range(10, 16):
        add(c(i), "C100n", {"1": n("3V3"), "2": G}, d, blk)          # IOVDD
    add(c(16), "C100n", {"1": n("3V3"), "2": G}, d, blk)              # USB_VDD
    add(c(17), "C100n", {"1": n("3V3"), "2": G}, d, blk)              # ADC_AVDD
    add(c(18), "C1u", {"1": n("3V3"), "2": G}, d, blk)                # VREG_VIN
    add(c(19), "C1u", {"1": n("1V1"), "2": G}, d, blk)                # VREG_VOUT
    add(c(20), "C100n", {"1": n("1V1"), "2": G}, d, blk)              # DVDD 23
    add(c(21), "C100n", {"1": n("1V1"), "2": G}, d, blk)              # DVDD 50
    add(r(8), "R10k", {"1": n("3V3"), "2": n("RUN")}, d, blk)
    add(f"Y{p}01", "XTAL", {"1": n("XIN"), "3": n("XO"), "2": G, "4": G}, d, blk)
    add(r(10), "R1k", {"1": n("XOUT"), "2": n("XO")}, d, blk)
    add(c(22), "C33p", {"1": n("XIN"), "2": G}, d, blk)
    add(c(23), "C33p", {"1": n("XO"), "2": G}, d, blk)
    add(u(5), "FLASH", {"1": n("QSPI_SS"), "2": n("QSPI_SD1"), "3": n("QSPI_SD2"), "4": G, "5": n("QSPI_SD0"),
                        "6": n("QSPI_SCLK"), "7": n("QSPI_SD3"), "8": n("3V3")}, d, blk)
    add(c(24), "C100n", {"1": n("3V3"), "2": G}, d, blk)
    add(r(11), "R10k", {"1": n("3V3"), "2": n("QSPI_SS")}, d, blk)
    add(r(9), "R1k", {"1": n("QSPI_SS"), "2": n("BOOT")}, d, blk)
    add(f"TP{p}01", "TP", {"1": n("SWCLK")}, d, blk)
    add(f"TP{p}02", "TP", {"1": n("SWDIO")}, d, blk)
    add(f"TP{p}03", "TP", {"1": n("RUN")}, d, blk)
    add(f"TP{p}04", "TP", {"1": G}, d, blk)
    add(f"TP{p}05", "TP", {"1": n("BOOT")}, d, blk)
    add(r(12), "R470", {"1": n("LED_R"), "2": n("LED_A")}, d, blk)
    add(f"D{p}01", "LED", {"2": n("LED_A"), "1": G}, d, blk)

    # --- USB-A für Tastatur/Maus ------------------------------------------------------------
    blk = "USB-A Peripherie"
    add(u(6), "SW", {"5": n("SYS"), "4": n("PORT_EN"), "3": n("PORT_ISET"), "1": n("VPORT"), "2": G}, d, blk)
    add(r(13), "R15k", {"1": n("PORT_ISET"), "2": G}, d, blk)
    add(r(14), "R100k", {"1": n("PORT_EN"), "2": G}, d, blk)
    add(c(25), "C22u", {"1": n("VPORT"), "2": G}, d, blk)
    add(c(26), "C22u", {"1": n("VPORT"), "2": G}, d, blk)
    add(r(15), "R27", {"1": n("HDP_R"), "2": n("HDP")}, d, blk)
    add(r(16), "R27", {"1": n("HDM_R"), "2": n("HDM")}, d, blk)
    add(u(7), "ESD", {"1": n("HDP"), "6": n("HDP"), "3": n("HDM"), "4": n("HDM"), "5": n("VPORT"), "2": G}, d, blk)
    add(f"J{p}02", "USBA", {"1": n("VPORT"), "2": n("HDM"), "3": n("HDP"), "4": G, "7": G, "10": G,
                            "5": None, "6": None, "8": None, "9": None}, d, blk)
    add(r(19), "R22k", {"1": n("VPORT"), "2": n("PORT_SENSE")}, d, blk)
    add(r(20), "R22k", {"1": n("PORT_SENSE"), "2": G}, d, blk)

    # --- Energie zur anderen Domäne: Einspeisung (Primärseite) -------------------------------
    blk = "Modulspeisung"
    add(u(8), "SW", {"5": n("VBUS"), "4": n("MOD_EN"), "3": n("MOD_ISET"), "1": n("MODIN"), "2": G}, d, blk)
    add(r(21), "R15k", {"1": n("MOD_ISET"), "2": G}, d, blk)
    add(r(22), "R100k", {"1": n("MOD_EN"), "2": G}, d, blk)
    # EMV-Eingangsfilter (Datenblatt Bild 2): Cin an der Quelle, Lin in Reihe zu +Vin des Moduls.
    # Cin 10 uF/25 V 0805 statt 4,7 uF: bei 5 V Vorspannung bleiben wirksam >= 4,7 uF (Datenblatt: 4,7 uF).
    add(c(27), "C10u", {"1": n("MODIN"), "2": G}, d, blk)
    add(f"L{p}01", "L4u7", {"1": n("MODIN"), "2": n("MODIN_L")}, d, blk)

    # --- Energie von der anderen Domäne: Sekundärseite ----------------------------------------
    blk = "Modulausgang"
    # EMV-Ausgangsfilter (Datenblatt Bild 2): Lout in Reihe zu +Vout, danach Cout 10 uF (Tabelle 1).
    add(f"L{p}02", "L4u7", {"1": n("MODOUT_L"), "2": n("MODOUT")}, d, blk)
    add(c(28), "C10u", {"1": n("MODOUT"), "2": G}, d, blk)
    add(r(23), "R470_1206", {"1": n("MODOUT"), "2": G}, d, blk)
    add(r(24), "R470_1206", {"1": n("MODOUT"), "2": G}, d, blk)
    add(u(9), "LDO50", {"1": n("MODOUT"), "3": n("MODOUT"), "2": G, "5": n("AUX"), "4": None}, d, blk)


domain("A")
domain("B")

# --- Domänenübergreifend ------------------------------------------------------------------------
blk = "Trennung"
# USB-USB über ISO7721: Seite 1 = Domäne A, Seite 2 = Domäne B
add("U301", "ISO", {"1": "A_3V3", "4": "GND_A", "3": "A_UART_TX", "2": "A_UART_RX",
                    "8": "B_3V3", "5": "GND_B", "7": "B_UART_TX", "6": "B_UART_RX"}, "X", blk)
add("C301", "C100n", {"1": "A_3V3", "2": "GND_A"}, "A", blk)
add("C302", "C100n", {"1": "B_3V3", "2": "GND_B"}, "B", blk)
# Isolationsmodule: Pin 1 +Vin, 2 -Vin, 5 -Vout, 7 +Vout
add("PS301", "MOD", {"1": "A_MODIN_L", "2": "GND_A", "7": "B_MODOUT_L", "5": "GND_B"}, "X", blk)   # A -> B
add("PS302", "MOD", {"1": "B_MODIN_L", "2": "GND_B", "7": "A_MODOUT_L", "5": "GND_A"}, "X", blk)   # B -> A
# Y-Kondensator GND_A - GND_B (Platz fuer EMV-Nachbesserung, nicht bestueckt; Rastermass 7,5 mm ueberbrueckt den Trennstreifen)
add("C303", "CY", {"1": "GND_A", "2": "GND_B"}, "X", blk)
add("H301", "HOLE", {}, "X", "Mechanik")
add("H302", "HOLE", {}, "X", "Mechanik")

# Netze, die eine PWR_FLAG im Schaltplan brauchen (Einspeisung über passive Steckerpins)
PWR_FLAGS = ["GND_A", "GND_B", "A_VBUS", "B_VBUS",
             # hinter den EMV-Drosseln (passiv) gelten die Netze sonst als ungespeist
             "A_MODIN_L", "B_MODIN_L", "A_MODOUT", "B_MODOUT"]


def net_domain(net):
    if net.startswith("GND_"):
        return net[-1]
    return net[0]


def nets():
    out = {}
    for c in COMPONENTS:
        for pin, net in c["nets"].items():
            if net:
                out.setdefault(net, []).append((c["ref"], pin))
    return out


def check():
    """Grundprüfungen der Netzliste: Domänenreinheit (außer Trennbauteilen), Einzelpin-Netze."""
    errs = []
    for c in COMPONENTS:
        if c["domain"] in ("A", "B"):
            for pin, net in c["nets"].items():
                if net and net_domain(net) != c["domain"]:
                    errs.append(f"{c['ref']}.{pin} {net} liegt nicht in Domäne {c['domain']}")
    for net, pins in nets().items():
        if len(pins) < 2:
            errs.append(f"Netz {net} hat nur einen Anschluss {pins}")
    refs = [c["ref"] for c in COMPONENTS]
    dup = {r for r in refs if refs.count(r) > 1}
    if dup:
        errs.append(f"doppelte Referenzen {dup}")
    return errs


if __name__ == "__main__":
    e = check()
    print("Bauteile:", len(COMPONENTS), "Netze:", len(nets()))
    print("\n".join(e) if e else "Netzliste ok")
