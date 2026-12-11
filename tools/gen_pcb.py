#!/usr/bin/env python3
"""Erzeugt hw/deskhop-c.kicad_pcb (unverdrahtet) aus design.py + placement.py. Läuft im KiCad-Container."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "hw")]
import pcbnew
import design, placement
from gen_sch import uid

OX, OY = 50.0, 50.0          # Lage der Platine auf dem Blatt
FPDIR = "/usr/share/kicad/footprints"
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = os.path.join(ROOT, "hw", "lib", "deskhop.pretty") if lib == "deskhop" else os.path.join(FPDIR, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("Footprint fehlt: " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def rect_zone(board, net, layer, x0, y0, x1, y1, name, rule=False, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    if rule:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(pcbnew.LSET.AllCuMask())
    else:
        z.SetNet(net)
        z.SetLocalClearance(mm(0.2))
        z.SetMinThickness(mm(0.15))
        z.SetThermalReliefGap(mm(0.2))
        z.SetThermalReliefSpokeWidth(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetAssignedPriority(prio)
    z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        o.Append(P(x, y))
    board.Add(z)
    return z


def optimize_b_rotations(board, pos):
    """Domäne B ist gespiegelt platziert. Je B-Bauteil (außer Steckverbindern/Prüfpunkten) die Drehung aus
    {-r, 180-r} der A-Vorlage wählen, die die Luftlinien zu den Partnerpads minimiert (gleiche Gehäusefläche).
    Zweipolige Bauteile bleiben bei 180-r: das ist ihr exaktes Spiegelbild (ROT_MINPADS=2 bezieht sie ein)."""
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    def cost(fp):
        c = 0.0
        for pad in fp.Pads():
            net = pad.GetNetname()
            if not net or net.startswith("GND") or net.startswith("unconnected"):
                continue
            p = pad.GetPosition(); best = None
            for other in board.GetPads():
                if other.GetNetname() != net or other.GetParentFootprint() is fp:
                    continue
                q = other.GetPosition(); d = ((p.x - q.x) ** 2 + (p.y - q.y) ** 2) ** 0.5
                best = d if best is None or d < best else best
            c += best or 0.0
        return c
    changed = 0
    for _ in range(2):
        for ref, fp in sorted(fps.items()):
            if not (len(ref) > 1 and ref.rstrip("0123456789")[-1:].isalpha()):
                continue
            num = ref[len(ref.rstrip("0123456789")):]
            letter = ref.rstrip("0123456789")
            if ref in placement.B_FIXED:
                continue
            if not num.startswith("2") or letter in ("J", "TP", "H") or len(fp.Pads()) < int(os.environ.get("ROT_MINPADS", "3")):
                continue
            ra = placement.all_positions()[letter + "1" + num[1:]][2]
            opts = sorted({(-ra) % 360, (180 - ra) % 360})
            res = []
            for o in opts:
                fp.SetOrientationDegrees(o); res.append((cost(fp), o))
            c, o = min(res)
            if o != pos[ref][2]:
                changed += 1
            fp.SetOrientationDegrees(o); pos[ref] = (pos[ref][0], pos[ref][1], o)
    print("B-Drehungen angepasst:", changed)


def main():
    out = os.path.join(ROOT, "hw", "deskhop-c.kicad_pcb")
    board = pcbnew.NewBoard(out)
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    pos = placement.all_positions()
    nets = {}
    for name in sorted(design.nets()):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    # unbeschaltete Pins: Netznamen wie im Schaltplan ("unconnected-(...)"), damit der Paritätsabgleich passt
    nc = {}
    nl = os.path.join(ROOT, "build", "netlist.net")
    if os.path.exists(nl):
        import sexp
        tree = sexp.parse(open(nl).read())
        for net in sexp.find(sexp.find1(tree, "nets"), "net"):
            name = sexp.find1(net, "name")[1]
            if str(name).startswith("unconnected-"):
                for node in sexp.find(net, "node"):
                    nc[(str(sexp.find1(node, "ref")[1]), str(sexp.find1(node, "pin")[1]))] = str(name)
    for name in sorted(set(nc.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    missing = []
    for c in design.COMPONENTS:
        lib_id, fpid, value = design.PARTS[c["part"]][:3]
        fp = load_fp(fpid)
        fp.SetReference(c["ref"])
        fp.SetValue(value)
        if c["ref"] not in pos:
            missing.append(c["ref"]); continue
        x, y, r = pos[c["ref"]]
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(r)
        fp.SetPath(pcbnew.KIID_PATH("/" + uid("sym", c["ref"])))
        # Bestückungsdruck: nur Steckverbinder, Prüfpunkte und LED beschriftet (0402-Dichte); alle Referenzen
        # stehen in der Bestückungszeichnung (F.Fab)
        show = c["ref"][:1] in ("J", "D") or c["ref"].startswith("TP")
        fp.Reference().SetVisible(show)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fp.Reference().SetTextThickness(mm(0.12))
        part = design.PARTS[c["part"]]
        if part[3] is None:
            fp.SetBoardOnly(False)
            fp.SetExcludedFromBOM(True)
        board.Add(fp)
        for pad in fp.Pads():
            n = c["nets"].get(pad.GetNumber())
            if not n:
                n = nc.get((c["ref"], pad.GetNumber()))
            if n:
                pad.SetNet(nets[n])
    if missing:
        raise SystemExit("ohne Platzierung: " + ", ".join(missing))
    optimize_b_rotations(board, pos)
    # Massevias im Exposed Pad der RP2040 (4 Stück in den Ecken, 0,6/0,3 mm) – vor dem Routing, damit der Router sie kennt.
    # Die Mitte bleibt auf der Unterseite als Entflechtungskanal frei.
    for ref, gnd in (("U104", "GND_A"), ("U204", "GND_B")):
        x, y, r = pos[ref]
        for dx in (-1.1, 1.1):
            for dy in (-1.1, 1.1):
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(P(x + dx, y + dy))
                v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(nets[gnd])
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
    # Kontur
    W, H = placement.W, placement.H
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(0, 0)); s.SetEnd(P(W, H))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.05))
    board.Add(s)
    # Freihaltestreifen in der Mitte (Trennung)
    g = placement.ISO_GAP / 2
    rect_zone(board, None, pcbnew.F_Cu, placement.XC - g, 0, placement.XC + g, H, "Trennstreifen", rule=True)
    # Masseflächen je Domäne, beide Lagen
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        rect_zone(board, nets["GND_A"], layer, 0.3, 0.3, placement.XC - g, H - 0.3, "GND_A")
        rect_zone(board, nets["GND_B"], layer, placement.XC + g, 0.3, W - 0.3, H - 0.3, "GND_B")
    # Beschriftung
    for txt, x, y, layer, size, ang in [
        ("DeskHop-C " + design.REVISION, placement.XC, 20.0, pcbnew.B_SilkS, 1.0, 90),
        ("Trennung 4 mm", placement.XC, 41.6, pcbnew.F_SilkS, 0.8, 90),   # frei zwischen C303 und H302 (C3: Wandler queren y 20)
        ("PC A", 16.6, 1.2, pcbnew.F_SilkS, 0.9, 0), ("PC B", 45.4, 1.2, pcbnew.F_SilkS, 0.9, 0),
        ("Tastatur/Maus", 18.4, 47.6, pcbnew.F_SilkS, 0.8, 90), ("Tastatur/Maus", W - 18.4, 47.6, pcbnew.F_SilkS, 0.8, 90),
    ]:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt); t.SetPosition(P(x, y)); t.SetLayer(layer); t.SetTextAngleDegrees(ang)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15))
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        board.Add(t)
    board.Save(out)
    # Überlappungsprüfung der Bestückungsflächen (Courtyard-Hüllrechteck, grob)
    fps = list(board.GetFootprints())
    boxes = []
    for fp in fps:
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False, False)
        boxes.append((fp.GetReference(), pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
                      pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY))
    import json as _j
    _j.dump(boxes, open(os.path.join(ROOT, "build", "boxes.json"), "w"))
    issues = []
    for i in range(len(boxes)):
        r, a0, b0, a1, b1 = boxes[i]
        if a0 < -1.0 or b0 < -1.0 or a1 > W + 1.0 or b1 > H + 1.0:
            issues.append(f"{r} ragt über die Kontur: ({a0:.2f},{b0:.2f})-({a1:.2f},{b1:.2f})")
        for j in range(i + 1, len(boxes)):
            q, c0, d0, c1, d1 = boxes[j]
            if a0 < c1 and c0 < a1 and b0 < d1 and d0 < b1:
                ov = min(a1, c1) - max(a0, c0), min(b1, d1) - max(b0, d0)
                if ov[0] > 0.05 and ov[1] > 0.05:
                    issues.append(f"Überlappung {r} / {q}: {ov[0]:.2f} x {ov[1]:.2f}")
    print("Bauteile:", len(fps), "Hinweise:", len(issues))
    print("\n".join(issues))


if __name__ == "__main__":
    main()
