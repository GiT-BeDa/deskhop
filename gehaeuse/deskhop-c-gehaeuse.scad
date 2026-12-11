// DeskHop-C Rev. C3 – 3D-druckbares Gehäuse (Wanne + Deckel), OpenSCAD.
// Koordinaten der Platine wie in KiCad: Ursprung oben links, x nach rechts, y nach unten (y = 0: Kante mit den PCs).
// Im Modell liegt y = 0 hinten (große Y-Werte), die Tastatur/Maus-Kante vorne.
// Maße der Buchsen: Datenblätter HRO TYPE-C-31-M-12 (LCSC C165948) und XKB U231-091N-4BLRA00-S (C2880618).
// Höhe der Wandler F0505S-1WR3: 10 mm (LCSC C2992398). Alle Werte unten sind Einstellgrößen; nach dem ersten
// Probedruck prüfen (Stecker ganz einstecken, Deckel schließt, LED sichtbar).
//
// Ausgabe:  openscad -D 'teil="wanne"'  -o wanne.stl  deskhop-c-gehaeuse.scad
//           openscad -D 'teil="deckel"' -o deckel.stl deskhop-c-gehaeuse.scad
//           teil="alles" zeigt beides zusammen (Deckel angehoben), teil="platine" nur die Platinenhülle.

teil = "alles";

// Platine
PW = 60; PH = 54; PT = 1.6;          // Größe und Dicke (JLC 1,6 mm)
// Gehäuse
SPALT  = 0.4;    // Luft Platine – Innenwand
WAND   = 2.0;
BODEN  = 1.6;
DECKE  = 1.6;
UNTEN  = 4.0;    // Raum unter der Platine (Lötstifte der Module/USB-A ragen durch)
OBEN   = 12.0;   // Raum über der Platine (Wandler 10 mm hoch)
ABSATZ = 1.0;    // Randauflage unter der Platinenkante
$fn = 48;

// Befestigung: Löcher H301/H302 (M3, ohne Kupfer) in der Mitte des Trennstreifens
LOECHER = [[30, 3.6], [30, 50.4]];
SCHRAUBE_D = 3.4; KOPF_D = 6.4; KOPF_T = 2.2; VORBOHR_D = 2.6;   // M3 x 10, selbstschneidend in den Deckel
SAEULE_D = 6.5;                                                    // Sperrfläche um die Löcher: 7 mm

// LEDs D101/D201 (0603, rot), Mitte; Lichtschacht bis knapp über die LED
LEDS = [[22.0, 50.6], [38.0, 50.6]];
LICHT_D = 3.1;   // passend für 3-mm-Acrylstab (optional), sonst offenes Loch
LICHT_WAND = 0.8;
LICHT_ABSTAND = 1.2;   // Unterkante Schacht über der Platinenoberseite (LED 0603 ca. 0,8 mm hoch)

// Ports: [x-Mitte, Kante ("hinten" = y 0, "vorne" = y 54), Mittenhöhe über Platinenoberseite, Breite, Höhe]
// USB-C: Buchse 8,94 x 3,26 mm; Stecker-Umspritzung nach USB-C-Spezifikation höchstens 12,35 x 6,5 mm.
// USB-A: Buchse 14,5 x 7,0 mm, Öffnung 12,5 x 5,7 mm; übliche Steckerkörper bis ca. 16 x 8 mm.
PORTS = [
    [ 9.0, "hinten", 1.63, 13.0, 7.0, "PC A"],
    [53.0, "hinten", 1.63, 13.0, 7.0, "PC B"],
    [ 9.0, "vorne",  3.50, 17.0, 9.0, "Tastatur/Maus"],
    [51.0, "vorne",  3.50, 17.0, 9.0, "Tastatur/Maus"],
];

// abgeleitete Größen
AW = PW + 2 * (SPALT + WAND);            // Außenmaß x
AH = PH + 2 * (SPALT + WAND);            // Außenmaß y
Z_PU = BODEN + UNTEN;                    // Platinenunterseite
Z_PO = Z_PU + PT;                        // Platinenoberseite = Trennebene Wanne/Deckel
Z_TOP = Z_PO + OBEN + DECKE;             // Gesamthöhe
O = SPALT + WAND;                        // Versatz Platinenursprung im Gehäuse
function P(x, y) = [O + x, O + (PH - y)];   // Platinen- in Gehäusekoordinaten (y gespiegelt)

module port_ausschnitte() {
    for (p = PORTS) {
        c = P(p[0], p[1] == "hinten" ? 0 : PH);
        yy = p[1] == "hinten" ? AH - WAND - SPALT - 1 : -1;
        translate([c[0] - p[3] / 2, yy, Z_PO + p[2] - p[4] / 2])
            cube([p[3], WAND + SPALT + 2, p[4]]);
    }
}

module wanne() {
    difference() {
        union() {
            difference() {
                cube([AW, AH, Z_PO]);
                translate([WAND, WAND, BODEN]) cube([AW - 2 * WAND, AH - 2 * WAND, Z_PO]);
            }
            // Randauflage unter der Platinenkante
            difference() {
                translate([WAND, WAND, BODEN]) cube([AW - 2 * WAND, AH - 2 * WAND, UNTEN]);
                translate([O + ABSATZ, O + ABSATZ, BODEN - 1]) cube([PW - 2 * ABSATZ, PH - 2 * ABSATZ, UNTEN + 2]);
            }
            for (h = LOECHER) translate([each P(h[0], h[1]), 0]) cylinder(d = SAEULE_D, h = Z_PU);
        }
        for (h = LOECHER) translate([each P(h[0], h[1]), -1]) {
            cylinder(d = SCHRAUBE_D, h = Z_PU + 2);
            cylinder(d = KOPF_D, h = KOPF_T + 1);
        }
        port_ausschnitte();
    }
}

module deckel() {
    difference() {
        union() {
            difference() {
                translate([0, 0, Z_PO]) cube([AW, AH, OBEN + DECKE]);
                translate([WAND, WAND, Z_PO - 1]) cube([AW - 2 * WAND, AH - 2 * WAND, OBEN + 1]);
            }
            // Druckdome auf die Platine über den Befestigungslöchern
            for (h = LOECHER) translate([each P(h[0], h[1]), Z_PO]) cylinder(d = SAEULE_D, h = OBEN + 0.01);
            // Lichtschächte über den LEDs (schirmen Fremdlicht ab, führen das LED-Licht zur Deckeloberseite)
            for (l = LEDS) translate([each P(l[0], l[1]), Z_PO + LICHT_ABSTAND])
                cylinder(d = LICHT_D + 2 * LICHT_WAND, h = OBEN - LICHT_ABSTAND + 0.01);
        }
        for (h = LOECHER) translate([each P(h[0], h[1]), Z_PO - 1]) cylinder(d = VORBOHR_D, h = OBEN - 0.5);
        for (l = LEDS) translate([each P(l[0], l[1]), Z_PO]) cylinder(d = LICHT_D, h = OBEN + DECKE + 1);
        port_ausschnitte();
        // Beschriftung (0,6 mm vertieft) auf der Deckeloberseite
        for (p = PORTS) {
            c = P(p[0], p[1] == "hinten" ? 5 : PH - 7);
            translate([c[0], c[1], Z_TOP - 0.6])
                linear_extrude(1) text(p[5], size = p[5] == "Tastatur/Maus" ? 2.4 : 4.0, halign = "center", valign = "center",
                                       font = "Liberation Sans:style=Bold");
        }
        for (k = [0, 1]) {
            c = P(LEDS[k][0] + (k == 0 ? 3.6 : -3.6), LEDS[k][1]);
            translate([c[0], c[1], Z_TOP - 0.6]) linear_extrude(1)
                text(k == 0 ? "A" : "B", size = 3.0, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
        }
    }
}

// Hüllkörper der Platine mit Buchsen und Wandlern (nur zur Kontrolle)
module platine() {
    color("darkgreen") translate([O, O, Z_PU]) cube([PW, PH, PT]);
    color("silver") for (p = PORTS) {
        usbc = p[3] < 15;
        w = usbc ? 8.94 : 14.5; h = usbc ? 3.26 : 7.0; l = usbc ? 7.35 : 14.2; vor = usbc ? 0.55 : 1.14;
        c = P(p[0], p[1] == "hinten" ? 0 : PH);
        translate([c[0] - w / 2, p[1] == "hinten" ? c[1] - l + vor : c[1] - vor, Z_PO]) cube([w, l, h]);
    }
    // Wandlerkörper nach Datenblatt (Stiftreihe 0,7 mm vor der Rückseite), Rev. C3: PS302 oben, PS301 darunter
    color("black") for (m = [[18.98, 7.55, 38.48, 13.55], [21.52, 17.75, 41.02, 23.75]]) {
        a = P(m[0], m[3]);
        translate([a[0], a[1], Z_PO]) cube([m[2] - m[0], m[3] - m[1], 10]);
    }
    color("red") for (l = LEDS) translate([each P(l[0], l[1]), Z_PO]) cylinder(d = 1.2, h = 0.8);
}

// Steckerkörper bis an die Buchsenfront (USB-C 12,35 x 6,5; USB-A 16 x 8), 15 mm lang – zur Kollisionsprüfung
module stecker() {
    for (p = PORTS) {
        usbc = p[3] < 15;
        w = usbc ? 12.35 : 16.0; h = usbc ? 6.5 : 8.0; vor = usbc ? 0.55 : 1.14;
        c = P(p[0], p[1] == "hinten" ? 0 : PH);
        translate([c[0] - w / 2, p[1] == "hinten" ? c[1] + vor : c[1] - vor - 15, Z_PO + p[2] - h / 2]) cube([w, 15, h]);
    }
}

if (teil == "pruefung_platine") intersection() { union() { wanne(); deckel(); } platine(); }
else if (teil == "pruefung_stecker") intersection() { union() { wanne(); deckel(); } stecker(); }
else if (teil == "wanne") wanne();
else if (teil == "deckel") deckel();
else if (teil == "platine") platine();
else { wanne(); platine(); translate([0, 0, 15]) deckel(); }
