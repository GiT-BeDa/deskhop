#!/usr/bin/env python3
"""Abschluss der Leiterplatte (KiCad-Container): Masse-Durchkontaktierungen je Domäne setzen, Flächen füllen, speichern.
Durchkontaktierungen werden nur dort gesetzt, wo auf beiden Lagen kein fremdes Kupfer im Abstand liegt."""
import os, sys
import numpy as np
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import router as R0
from router import G, CLR, VIA_D, VIA_DRILL, dilate, mm, tomm
sys.path.insert(0, os.path.join(R0.ROOT, "hw"))
import placement as P

STEP = 2.0      # Raster der Masse-Durchkontaktierungen in mm


def build_grid(board):
    R = R0.Router(board)
    g = R.g
    for t in board.GetTracks():
        code = t.GetNetCode()
        if isinstance(t, pcbnew.PCB_VIA):
            continue      # schon in Router._prepare enthalten
        l = 0 if t.GetLayer() == pcbnew.F_Cu else 1
        s_, e = t.GetStart(), t.GetEnd()
        g.mark_seg(l, tomm(s_.x), tomm(s_.y), tomm(e.x), tomm(e.y), tomm(t.GetWidth()), code)
    return R, g


def via_bad(R, g, board, code):
    bad = np.zeros((g.ny, g.nx), bool)
    for l in (0, 1):
        o = g.own[l]
        bad |= dilate((o != -1) & (o != code) & (o != -2), CLR + VIA_D / 2 + 2 * G) | dilate(o == -2, VIA_D / 2 + G)
    vc = np.zeros_like(bad)
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            p = t.GetPosition(); i, j = g.ij(tomm(p.x), tomm(p.y)); vc[i, j] = True
    bad |= dilate(vc, VIA_DRILL + 0.25 + 0.1)
    bad |= dilate(R.base_hard_via, VIA_DRILL / 2 + 0.25 + 0.55)
    e = int(np.ceil((0.3 + VIA_D / 2 + G) / G))
    bad[:e, :] = True; bad[-e:, :] = True; bad[:, :e] = True; bad[:, -e:] = True
    return bad


def add_via(board, g, X, Y, net):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pcbnew.VECTOR2I(mm(X), mm(Y)))
    v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNet(board.FindNet(net))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    board.Add(v)
    return v


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def island_vias(board):
    """Jede gefüllte Teilfläche einer Massezone ohne eigenes Via/THT-Pad bekommt ein Via (falls Platz)."""
    R, g = build_grid(board)
    vias = [(t.GetPosition(), t.GetNetname()) for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.HasHole():
                vias.append((pd.GetPosition(), pd.GetNetname()))
    n = 0
    for z in board.Zones():
        if z.GetIsRuleArea() or not z.GetNetname().startswith("GND"):
            continue
        net = z.GetNetname(); code = z.GetNetCode()
        bad = via_bad(R, g, board, code)
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not z.IsOnLayer(layer):
                continue
            ps = z.GetFilledPolysList(layer)
            for k in range(ps.OutlineCount()):
                ol = Frag(ps, k)
                if any(ol.PointInside(p, 0) for p, nn in vias if nn == net):
                    continue
                bb = ol.BBox()
                best = None
                cx, cy = (bb.GetLeft() + bb.GetRight()) / 2, (bb.GetTop() + bb.GetBottom()) / 2
                for y in np.arange(tomm(bb.GetTop()), tomm(bb.GetBottom()), 0.1):
                    for x in np.arange(tomm(bb.GetLeft()), tomm(bb.GetRight()), 0.1):
                        i, j = g.ij(x, y)
                        if not (0 <= i < g.ny and 0 <= j < g.nx) or bad[i, j]:
                            continue
                        P = pcbnew.VECTOR2I(mm(x), mm(y))
                        if not ol.PointInside(P, 0) or not ol.outline.PointInside(P, mm(0.2)):
                            continue
                        d = (mm(x) - cx) ** 2 + (mm(y) - cy) ** 2
                        if best is None or d < best[0]:
                            best = (d, x, y)
                if best:
                    add_via(board, g, best[1], best[2], net)
                    i, j = g.ij(best[1], best[2])
                    g.mark_disk(None, best[1], best[2], VIA_D / 2, code)
                    vias.append((pcbnew.VECTOR2I(mm(best[1]), mm(best[2])), net))
                    bad = via_bad(R, g, board, code)
                    n += 1
    return n


def zone_components(board, net):
    """Zusammenhang der Masse wie KiCad: Knoten sind Flächen-Teilstücke (je Lage), Pads, Vias und Bahnen.
    Pads gelten als verbunden mit jedem Teilstück, das ihren Rand berührt (Wärmefallen-Stege).
    Rückgabe: frags [(Lage, Umriss)], comps (Listen von Knotennummern; Teilstücke = Nummern < len(frags)),
    extra {Knotennummer: (Art, Objekt)}. comps[0] ist die Komponente mit den meisten Pads."""
    frags = []
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != net:
            continue
        for L in [l for l in (pcbnew.F_Cu, pcbnew.B_Cu) if z.IsOnLayer(l)]:
            ps = z.GetFilledPolysList(L)
            for k in range(ps.OutlineCount()):
                frags.append((L, Frag(ps, k)))
    nodes = {}
    extra = {}
    nid = len(frags)
    pads = [pd for fp in board.GetFootprints() for pd in fp.Pads() if pd.GetNetname() == net]
    vias = [t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == net]
    trks = [t for t in board.GetTracks() if not isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == net]
    for kind, lst in (("pad", pads), ("via", vias), ("trk", trks)):
        for o in lst:
            extra[nid] = (kind, o); nid += 1
    par = list(range(nid))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a

    def union(a, b):
        par[find(a)] = find(b)

    tol = mm(0.02)

    def frags_at(L, P):
        return [k for k, (l, ol) in enumerate(frags) if l == L and ol.PointInside(P, tol)]

    padn = [(n, o) for n, (k, o) in extra.items() if k == "pad"]
    vian = [(n, o) for n, (k, o) in extra.items() if k == "via"]
    for n, pd in padn:
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not pd.IsOnLayer(L):
                continue
            ol = pd.GetEffectivePolygon(L).Outline(0)
            pts = []
            for q in range(ol.PointCount()):
                a, b = ol.CPoint(q), ol.CPoint((q + 1) % ol.PointCount())
                steps = max(1, int(np.hypot(b.x - a.x, b.y - a.y) / mm(0.05)))
                for t in range(steps):
                    pts.append(pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * t / steps), int(a.y + (b.y - a.y) * t / steps)))
            for k, (l, fo) in enumerate(frags):
                if l == L and any(fo.PointInside(P, mm(0.03)) for P in pts):
                    union(n, k)
    for n, v in vian:
        P = v.GetPosition()
        for k in frags_at(pcbnew.F_Cu, P) + frags_at(pcbnew.B_Cu, P):
            union(n, k)
        for m, pd in padn:
            if pd.HitTest(P):
                union(n, m)
    for n, (kind, t) in list(extra.items()):
        if kind != "trk":
            continue
        L = t.GetLayer()
        for P in (t.GetStart(), t.GetEnd()):
            for k in frags_at(L, P):
                union(n, k)
            for m, pd in padn:
                if pd.IsOnLayer(L) and pd.HitTest(P):
                    union(n, m)
            for m, v in vian:
                if v.HitTest(P):
                    union(n, m)
    ends = {}
    for n, (kind, t) in extra.items():
        if kind == "trk":
            for P in (t.GetStart(), t.GetEnd()):
                key = (t.GetLayer(), P.x // 1000, P.y // 1000)
                if key in ends:
                    union(n, ends[key])
                ends[key] = n
    comps = {}
    for k in range(nid):
        comps.setdefault(find(k), []).append(k)
    comps = [c for c in comps.values() if any(k < len(frags) or extra[k][0] == "pad" for k in c)]
    comps.sort(key=lambda c: (-sum(1 for k in c if k >= len(frags) and extra[k][0] == "pad"),
                              -sum(abs(frags[k][1].Area()) for k in c if k < len(frags))))
    return frags, comps, extra


def comp_masks(g, frags, comp, extra):
    """Rastermasken (F, B) einer Komponente: Teilflächen, Pads, Vias."""
    m = [np.zeros((g.ny, g.nx), bool), np.zeros((g.ny, g.nx), bool)]
    for k in comp:
        if k < len(frags):
            L, ol = frags[k]
            m[0 if L == pcbnew.F_Cu else 1] |= raster(g, [ol])
        else:
            kind, o = extra[k]
            if kind == "pad":
                for l, L in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu)):
                    if o.IsOnLayer(L):
                        m[l] |= raster(g, [o.GetEffectivePolygon(L).Outline(0)])
            elif kind == "via":
                P = o.GetPosition(); i, j = g.ij(tomm(P.x), tomm(P.y))
                m[0][i, j] = m[1][i, j] = True
    return m


def connect_components(board):
    """Verbindet abgetrennte Teilflächen einer Masse per Via mit der Hauptfläche der anderen Lage."""
    R, g = build_grid(board)
    n = 0
    for net in ("GND_A", "GND_B"):
        code = board.FindNet(net).GetNetCode()
        frags, comps, extra = zone_components(board, net)
        if len(comps) <= 1:
            continue
        main = set(k for k in comps[0] if k < len(frags))
        bad = via_bad(R, g, board, code)
        for comp in comps[1:]:
            done = False
            for k in [k for k in comp if k < len(frags)]:
                L, ol = frags[k]
                others = [frags[m][1] for m in main if frags[m][0] != L]
                bb = ol.BBox()
                for y in np.arange(tomm(bb.GetTop()), tomm(bb.GetBottom()), 0.05):
                    for x in np.arange(tomm(bb.GetLeft()), tomm(bb.GetRight()), 0.05):
                        i, j = g.ij(x, y)
                        if not (0 <= i < g.ny and 0 <= j < g.nx) or bad[i, j]:
                            continue
                        P = pcbnew.VECTOR2I(mm(x), mm(y))
                        if ol.PointInside(P, 0) and any(o.PointInside(P, 0) for o in others):
                            add_via(board, g, x, y, net)
                            g.mark_disk(None, x, y, VIA_D / 2, code)
                            bad = via_bad(R, g, board, code)
                            done = True; n += 1
                            break
                    if done:
                        break
                if done:
                    break
            if not done:
                bb = frags[comp[0]][1].BBox() if comp[0] < len(frags) else extra[comp[0]][1].GetBoundingBox()
                print("Teilfläche nicht anbindbar:", net, round(tomm(bb.GetLeft()), 2), round(tomm(bb.GetTop()), 2), flush=True)
    return n


class Frag:
    """Ein Teilstück einer gefüllten Zone einschließlich seiner Aussparungen (Löcher)."""
    def __init__(self, ps, k):
        self.ps, self.k = ps, k
        self.outline = ps.Outline(k)
        self.holes = [ps.Hole(k, h) for h in range(ps.HoleCount(k))]

    def PointInside(self, P, tol=0):
        return self.ps.Contains(P, self.k, tol)

    def BBox(self):
        return self.outline.BBox()

    def Area(self):
        return abs(self.outline.Area()) - sum(abs(h.Area()) for h in self.holes)


def raster(g, polys):
    """Polygone (SHAPE_LINE_CHAIN) auf das Routingraster bringen."""
    from PIL import Image, ImageDraw
    im = Image.new("1", (g.nx, g.ny), 0)
    dr = ImageDraw.Draw(im)
    def chain(ol, v):
        pts = [((tomm(ol.CPoint(k).x) - g.x0) / G, (tomm(ol.CPoint(k).y) - g.y0) / G) for k in range(ol.PointCount())]
        if len(pts) > 2:
            dr.polygon(pts, fill=v)
    for ol in polys:
        if isinstance(ol, Frag):
            chain(ol.outline, 1)
            for h in ol.holes:
                chain(h, 0)
        else:
            chain(ol, 1)
    return np.array(im, dtype=bool)


def bridge_components(board):
    """Abgetrennte Masse-Teilflächen über eine kurze geroutete Verbindung (Bahn 0,25 mm, ggf. Vias) an die
    Hauptfläche anschließen."""
    import router2 as R2
    R, g = build_grid(board)
    w = float(os.environ.get("BRIDGE_W", "0.25"))   # schmaler nur gezielt (JLC-Minimum 0,127 mm)
    n = 0
    for net in ("GND_A", "GND_B"):
        code = board.FindNet(net).GetNetCode()
        frags, comps, extra = zone_components(board, net)
        if len(comps) <= 1:
            continue
        foreign = [((g.own[l] != -1) & (g.own[l] != code)) for l in (0, 1)]
        blk = [dilate(foreign[l], CLR + w / 2 + 2 * G) | dilate(g.own[l] == -2, w / 2 + G) for l in (0, 1)]
        vbad = via_bad(R, g, board, code)
        main = [[frags[k][1] for k in comps[0] if k < len(frags) and frags[k][0] == L] for L in (pcbnew.F_Cu, pcbnew.B_Cu)]
        tree = np.stack([raster(g, main[l]) & ~blk[l] for l in (0, 1)])
        for comp in comps[1:]:
            src = []
            for l, m in enumerate(comp_masks(g, frags, comp, extra)):
                ii, jj = np.nonzero(m & ~blk[l])
                src += [(l, int(a), int(b)) for a, b in zip(ii[::3], jj[::3])]
            if not src:
                print("Brücke: keine Startzellen", net, flush=True); continue
            ny, nx = g.ny, g.nx
            blocked = np.ascontiguousarray(np.stack(blk).astype(np.uint8))
            cost = np.full((2, ny, nx), 10, dtype=np.uint16)
            vcost = np.full((ny, nx), 200, dtype=np.uint16)
            vb = np.ascontiguousarray(vbad.astype(np.uint8))
            tr = np.ascontiguousarray(tree.astype(np.uint8))
            sa = np.ascontiguousarray(np.array(src, dtype=np.int32).reshape(-1))
            out_max = 20000
            out = np.zeros(3 * out_max, dtype=np.int32)
            ci, cj = src[0][1], src[0][2]
            r = R2.AC(ny, nx, blocked.ctypes.data, vb.ctypes.data, tr.ctypes.data, cost.ctypes.data, vcost.ctypes.data,
                      sa.ctypes.data, len(src), ci, cj, 4000000, out.ctypes.data, out_max)
            if r <= 0:
                bb = (frags[comp[0]][1].BBox() if comp[0] < len(frags) else extra[comp[0]][1].GetBoundingBox())
                print("Brücke nicht möglich:", net, round(tomm(bb.GetLeft()) - 50, 2), round(tomm(bb.GetTop()) - 50, 2), flush=True)
                continue
            cells = [(int(out[3 * q]), int(out[3 * q + 1]), int(out[3 * q + 2])) for q in range(r)]
            runs, vias = R.simplify(cells, [b_.astype(bool) for b_ in blk])
            for (x, y) in vias:
                add_via(board, g, x, y, net); g.mark_disk(None, x, y, VIA_D / 2, code)
            for l, pts in runs:
                for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(xa), mm(ya))); t.SetEnd(pcbnew.VECTOR2I(mm(xb), mm(yb)))
                    t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu if l == 0 else pcbnew.B_Cu); t.SetNet(board.FindNet(net))
                    board.Add(t); g.mark_seg(l, xa, ya, xb, yb, w, code)
            n += 1
            print(f"Brücke {net}: {len(cells)} Zellen", flush=True)
    return n


def fanout(board, pads):
    """Kurze Stichleitung (0,25 mm) vom Pad zu einem Via, für Pads ohne Flächenanbindung."""
    R, g = build_grid(board)
    n = 0
    for ref, num in pads:
        fp = board.FindFootprintByReference(ref)
        pad = [p for p in fp.Pads() if p.GetNumber() == num][0]
        net = pad.GetNetname(); code = pad.GetNetCode()
        bad = via_bad(R, g, board, code)
        w = 0.25
        blk = [dilate((g.own[l] != -1) & (g.own[l] != code) & (g.own[l] != -2), CLR + w / 2 + G + 0.04) | (g.own[l] == -2) for l in (0, 1)]
        c = pad.GetPosition(); cx, cy = tomm(c.x), tomm(c.y)
        best = None
        for r in np.arange(0.5, 3.0, 0.05):
            for a in np.arange(0, 2 * np.pi, np.pi / 24):
                x, y = cx + r * np.cos(a), cy + r * np.sin(a)
                i, j = g.ij(x, y)
                if not (0 <= i < g.ny and 0 <= j < g.nx) or bad[i, j]:
                    continue
                ok = True
                for t in np.linspace(0, 1, int(r / 0.02) + 2):
                    qi, qj = g.ij(cx + (x - cx) * t, cy + (y - cy) * t)
                    if blk[0][qi, qj]:
                        ok = False; break
                if ok:
                    best = (x, y); break
            if best:
                break
        if not best:
            print("keine Anbindung möglich:", ref, num, flush=True)
            continue
        x, y = best
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(mm(cx), mm(cy))); t.SetEnd(pcbnew.VECTOR2I(mm(x), mm(y)))
        t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(board.FindNet(net))
        board.Add(t)
        add_via(board, g, x, y, net)
        g.mark_seg(0, cx, cy, x, y, w, code); g.mark_disk(None, x, y, VIA_D / 2, code)
        n += 1
    return n


def main():
    board = pcbnew.LoadBoard(R0.PCB)
    added = stitch(board)
    board.Save(R0.PCB)
    print("Masse-Vias:", added)


def stitch(board):
    # Voraussetzung: frisch erzeugte und geroutete Platine (gen_pcb.py + router2.py), daher keine Altlasten
    print("Start", flush=True)
    R = R0.Router(board)
    print("Raster ok", flush=True)
    g = R.g
    for t in board.GetTracks():
        code = t.GetNetCode()
        if isinstance(t, pcbnew.PCB_VIA):
            p = t.GetPosition()
            g.mark_disk(None, tomm(p.x), tomm(p.y), tomm(t.GetWidth(pcbnew.F_Cu)) / 2, code)
        else:
            l = 0 if t.GetLayer() == pcbnew.F_Cu else 1
            s, e = t.GetStart(), t.GetEnd()
            g.mark_seg(l, tomm(s.x), tomm(s.y), tomm(e.x), tomm(e.y), tomm(t.GetWidth()), code)
    added = {}
    ox = tomm(board.GetBoardEdgesBoundingBox().GetLeft())
    oy = tomm(board.GetBoardEdgesBoundingBox().GetTop())
    for dom in ("A", "B"):
        net = "GND_" + dom
        code = R.netcode[net]
        ni = board.FindNet(net)
        bad = np.zeros((g.ny, g.nx), bool)
        for l in (0, 1):
            o = g.own[l]
            bad |= dilate((o != -1) & (o != code) & (o != -2), CLR + VIA_D / 2 + 2 * G) | (o == -2)
        bad |= dilate(R.base_hard_via, VIA_DRILL / 2 + 0.25 + 0.55)
        vc = np.zeros_like(bad)
        for t in board.GetTracks():
            if isinstance(t, pcbnew.PCB_VIA):
                p = t.GetPosition(); i, j = g.ij(tomm(p.x), tomm(p.y)); vc[i, j] = True
        bad |= dilate(vc, VIA_DRILL + 0.25 + 0.1)
        n = 0
        xs = np.arange(1.5, P.XC - 2.0 - 0.8, STEP) if dom == "A" else np.arange(P.XC + 2.0 + 0.8 + (P.W - P.XC - 2.8 - 1.5) % STEP, P.W - 1.4, STEP)
        for x in xs:
            for y in np.arange(1.5, P.H - 1.4, STEP):
                X, Y = ox + x, oy + y
                i, j = g.ij(X, Y)
                if bad[i, j]:
                    continue
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(mm(X), mm(Y)))
                v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNet(ni)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
                g.mark_disk(None, X, Y, VIA_D / 2, code)
                n += 1
        added[net] = n
    print("Vias gesetzt", added, flush=True)
    fill(board)
    added["Inseln"] = island_vias(board)
    fill(board)
    return added


def main_fanout():
    import json, re
    board = pcbnew.LoadBoard(R0.PCB)
    d = json.load(open(os.environ.get("DRC_JSON") or os.path.join(R0.ROOT, "build", "drc.json")))
    pads = set()
    for u in d["unconnected_items"]:
        for it in u["items"]:
            m = re.match(r"Pad (\S+) \[(GND_[AB])\] of (\S+)", it["description"])
            if m:
                pads.add((m.group(3), m.group(1)))
    n = fanout(board, sorted(pads))
    fill(board)
    k = island_vias(board)
    fill(board)
    for _ in range(3):
        c = connect_components(board)
        fill(board)
        c += bridge_components(board)
        fill(board)
        k += c
        if not c:
            break
    board.Save(R0.PCB)
    print("Stichleitungen:", n, "Inselvias:", k)


if __name__ == "__main__":
    main_fanout() if "--fanout" in sys.argv else main()
