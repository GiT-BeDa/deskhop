#!/usr/bin/env python3
"""Einfacher, reproduzierbarer Zweilagen-Gitterrouter für DeskHop-C (läuft im KiCad-Container).

Verfahren: Raster 0,05 mm je Lage; Fremdkupfer wird um Abstand + halbe Leiterbreite + halbe Rasterweite
dilatiert; A* (8 Richtungen + Lagenwechsel über Via) verbindet Pads eines Netzes baumartig; anschließend
Sichtlinienglättung. GND-Netze werden nicht geroutet, sondern über Flächen und Anbindungsvias versorgt.
Ergebnis wird mit KiCad-DRC geprüft – der Router selbst ist kein Nachweis.
"""
import os, sys, math, heapq, time, json
import numpy as np
import pcbnew
import ctypes

_lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "astar.so"))
ASTAR = _lib.astar
ASTAR.restype = ctypes.c_int
ASTAR.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int,
                  ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long, ctypes.c_void_p, ctypes.c_int]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.environ.get("PCB_FILE") or os.path.join(ROOT, "hw", "deskhop-c.kicad_pcb")   # Varianten: eigene Datei
G = 0.05                     # Rasterweite mm
CLR = 0.15                   # Abstand mm
EDGE = 0.55                  # Mittellinie zum Rand: 0,3 mm Regel + halbe Bahnbreite (max. 0,2) + Raster
VIA_D, VIA_DRILL = 0.6, 0.3
VIA_COST = 30                # in Rasterschritten (1,5 mm)
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
B_LAYER_PENALTY = 1.15       # Unterseite leicht teurer (Massefläche schonen)

mm = lambda v: pcbnew.FromMM(float(v))
tomm = pcbnew.ToMM


def width_for(net):
    """Leiterbahnbreiten (mm). Versorgung 0,3 mm reicht für ≤ 0,5 A bei 1 oz Außenlage deutlich;
    USB Full-Speed (12 Mbit/s) braucht keine Impedanzführung."""
    if net.startswith("GND"):
        return None
    tail = net.split("_", 1)[1]
    if tail in ("VBUS", "SYS", "VPORT", "MODIN", "MODOUT", "MODIN_L", "MODOUT_L", "AUX"):
        return 0.3
    if tail == "3V3":
        return 0.25        # 1V1 (Kernspannung, ~20 mA) läuft mit 0,2 mm
    return 0.2


ORDER = ["XIN", "XO", "XOUT", "QSPI_SS", "QSPI_SCLK", "QSPI_SD0", "QSPI_SD1", "QSPI_SD2", "QSPI_SD3",
         "UDP", "UDM", "USB_DP", "USB_DM", "HDP_R", "HDM_R", "HDP", "HDM", "CC1", "CC2", "PR1", "PORT_ISET", "MOD_ISET",
         "LED_R", "LED_A", "BOOT", "RUN", "SWCLK", "SWDIO", "1V1", "MODIN_L", "MODOUT_L", "MODIN", "MODOUT", "AUX", "SYS", "VBUS", "VPORT", "3V3",
         "LOCAL_PWR", "SYS_SENSE", "PORT_SENSE", "PORT_EN", "MOD_EN", "UART_TX", "UART_RX"]


class Grid:
    def __init__(self, board):
        bb = board.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = tomm(bb.GetLeft()), tomm(bb.GetTop())
        self.nx = int(round(tomm(bb.GetWidth()) / G)) + 1
        self.ny = int(round(tomm(bb.GetHeight()) / G)) + 1
        # Besitzer je Lage: -1 frei, -2 hart gesperrt, sonst Netzcode
        self.own = np.full((2, self.ny, self.nx), -1, dtype=np.int32)
        self.hard_via = np.zeros((self.ny, self.nx), dtype=bool)
        self.W, self.H = tomm(bb.GetWidth()), tomm(bb.GetHeight())

    def ij(self, x, y):
        return int(round((y - self.y0) / G)), int(round((x - self.x0) / G))

    def xy(self, i, j):
        return float(self.x0 + j * G), float(self.y0 + i * G)

    def mark_rect(self, L, xa, ya, xb, yb, val, inner=False):
        if inner:   # nur Zellen, deren Mittelpunkt im Rechteck liegt
            i0 = int(math.ceil((ya - self.y0) / G - 1e-6)); i1 = int(math.floor((yb - self.y0) / G + 1e-6))
            j0 = int(math.ceil((xa - self.x0) / G - 1e-6)); j1 = int(math.floor((xb - self.x0) / G + 1e-6))
        else:
            i0, j0 = self.ij(xa, ya); i1, j1 = self.ij(xb, yb)
        i0, i1 = max(0, min(i0, i1)), min(self.ny - 1, max(i0, i1))
        j0, j1 = max(0, min(j0, j1)), min(self.nx - 1, max(j0, j1))
        sl = (slice(i0, i1 + 1), slice(j0, j1 + 1))
        for l in ([0, 1] if L is None else [L]):
            self.own[l][sl] = np.where(self.own[l][sl] == -2, -2, val)

    def mark_disk(self, L, cx, cy, r, val):
        i0, j0 = self.ij(cx - r, cy - r); i1, j1 = self.ij(cx + r, cy + r)
        i0, j0 = max(0, i0), max(0, j0); i1, j1 = min(self.ny - 1, i1), min(self.nx - 1, j1)
        if i1 < i0 or j1 < j0:
            return
        ii, jj = np.mgrid[i0:i1 + 1, j0:j1 + 1]
        xs, ys = self.x0 + jj * G, self.y0 + ii * G
        m = (xs - cx) ** 2 + (ys - cy) ** 2 <= r * r
        for l in ([0, 1] if L is None else [L]):
            sub = self.own[l][i0:i1 + 1, j0:j1 + 1]
            sub[m & (sub != -2)] = val

    def mark_seg(self, L, xa, ya, xb, yb, w, val):
        r = w / 2
        n = max(1, int(math.hypot(xb - xa, yb - ya) / (G / 2)))
        i0, j0 = self.ij(min(xa, xb) - r, min(ya, yb) - r); i1, j1 = self.ij(max(xa, xb) + r, max(ya, yb) + r)
        i0, j0 = max(0, i0), max(0, j0); i1, j1 = min(self.ny - 1, i1), min(self.nx - 1, j1)
        ii, jj = np.mgrid[i0:i1 + 1, j0:j1 + 1]
        px, py = self.x0 + jj * G, self.y0 + ii * G
        dx, dy = xb - xa, yb - ya
        L2 = dx * dx + dy * dy
        t = np.clip(((px - xa) * dx + (py - ya) * dy) / L2, 0, 1) if L2 > 0 else 0
        d2 = (px - (xa + t * dx)) ** 2 + (py - (ya + t * dy)) ** 2
        m = d2 <= r * r
        sub = self.own[L][i0:i1 + 1, j0:j1 + 1]
        sub[m & (sub != -2)] = val


def disk_offsets(r_cells):
    R = int(math.ceil(r_cells))
    return [(di, dj) for di in range(-R, R + 1) for dj in range(-R, R + 1) if di * di + dj * dj <= r_cells * r_cells]


def dilate(mask, r_mm):
    """Binäre Dilatation mit Kreis (Radius in mm, bezogen auf Zellmitten)."""
    r = r_mm / G
    out = mask.copy()
    ny, nx = mask.shape
    R = int(math.ceil(r))
    # zeilenweise Schritte über Spannbreiten (schneller als jede Einzelverschiebung)
    for di in range(-R, R + 1):
        if di * di > r * r:
            continue
        span = int(math.floor(math.sqrt(r * r - di * di)))
        # horizontale Dilatation um span
        if di >= 0:
            src = mask[0:ny - di, :]; dst_sl = slice(di, ny)
        else:
            src = mask[-di:ny, :]; dst_sl = slice(0, ny + di)
        h = src.copy()
        for s in range(1, span + 1):
            h[:, s:] |= src[:, :-s]
            h[:, :-s] |= src[:, s:]
        out[dst_sl, :] |= h
    return out


class Router:
    def __init__(self, board):
        self.board = board
        self.g = Grid(board)
        self.netcode = {}
        self.pads = {}           # net -> list of pad info
        self.log = []
        self.routes = {}          # net -> {"w":, "tracks": [(l,xa,ya,xb,yb)], "vias": [(x,y)]}
        self._prepare()
        self.base_own = self.g.own.copy()
        self.base_hard_via = self.g.hard_via.copy()

    def rebuild(self):
        g = self.g
        g.own = self.base_own.copy(); g.hard_via = self.base_hard_via.copy()
        for net, r in self.routes.items():
            code = self.netcode[net]
            for (l, xa, ya, xb, yb) in r["tracks"]:
                g.mark_seg(l, xa, ya, xb, yb, r["w"], code)
            for (x, y) in r["vias"]:
                g.mark_disk(None, x, y, VIA_D / 2, code)

    def victims(self, net, w, segs):
        """Netze, deren Leiterbahnen/Vias einem (ohne Fremdbahnen gefundenen) Pfad im Weg liegen."""
        g = self.g
        code = self.netcode[net]
        res = set()
        for l in (0, 1):
            m = np.zeros((g.ny, g.nx), dtype=bool)
            via_m = np.zeros((g.ny, g.nx), dtype=bool)
            for cells in segs:
                for k, (ll, i, j) in enumerate(cells):
                    if ll == l:
                        m[i, j] = True
                    if k + 1 < len(cells) and cells[k + 1][0] != ll:
                        via_m[i, j] = True
            if not m.any() and not via_m.any():
                continue
            reach = dilate(m, CLR + w / 2 + 0.4 / 2 + G) | dilate(via_m, CLR + VIA_D / 2 + 0.4 / 2 + G)
            trk = (self.base_own[l] == -1) & (g.own[l] >= 0) & (g.own[l] != code)
            res |= set(np.unique(g.own[l][reach & trk]).tolist())
        inv = {v: k for k, v in self.netcode.items()}
        return {inv[c] for c in res if c in inv}

    def _prepare(self):
        g = self.g
        self.items = []          # feste Kupferobjekte (Pads, vorhandene Vias) mit exakter Geometrie
        # Rand
        e = int(math.ceil(EDGE / G))
        for l in (0, 1):
            g.own[l][:e, :] = -2; g.own[l][-e:, :] = -2; g.own[l][:, :e] = -2; g.own[l][:, -e:] = -2
        # Sperrflächen (Trennstreifen): Leiterbahnen und Vias verboten
        for z in self.board.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
                bb = z.GetBoundingBox()
                g.mark_rect(None, tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom()), -2)
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                net = pad.GetNetname()
                code = pad.GetNetCode() if net else -3   # unbeschaltete Pads: fremd, mit Abstand
                pos = pad.GetPosition(); cx, cy = tomm(pos.x), tomm(pos.y)
                bb = pad.GetBoundingBox()
                layers = []
                if pad.IsOnLayer(pcbnew.F_Cu): layers.append(0)
                if pad.IsOnLayer(pcbnew.B_Cu): layers.append(1)
                shape = pad.GetShape(pcbnew.F_Cu) if hasattr(pad, "GetShape") else None
                sx, sy = tomm(pad.GetSize(pcbnew.F_Cu).x) if False else tomm(pad.GetSize().x), tomm(pad.GetSize().y)
                is_circle = shape == pcbnew.PAD_SHAPE_CIRCLE
                self.items.append({"code": code, "layers": layers, "circle": is_circle, "cx": cx, "cy": cy, "r": sx / 2,
                                   "bb": (tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom()))})
                for l in layers:
                    if is_circle:
                        g.mark_disk(l, cx, cy, sx / 2, code)
                    else:
                        g.mark_rect(l, tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom()), code, inner=True)
                if pad.HasHole():
                    d = tomm(max(pad.GetDrillSize().x, pad.GetDrillSize().y))
                    # Löcher: Vias müssen Lochabstand einhalten
                    i, j = g.ij(cx, cy)
                    g.hard_via[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = True
                    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                        g.mark_disk(None, cx, cy, d / 2 + 0.25 + 0.2 + G, -2)   # Lochabstand 0,25 mm + halbe Bahn
                if net:
                    self.netcode[net] = code
                    self.pads.setdefault(net, []).append({"ref": fp.GetReference(), "num": pad.GetNumber(),
                                                          "x": cx, "y": cy, "layers": layers, "bb": (tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom()))})
        # vorhandene Vias (z. B. im Exposed Pad) als feste Kupferflächen beider Lagen
        for t in self.board.GetTracks():
            if isinstance(t, pcbnew.PCB_VIA):
                p = t.GetPosition(); cx, cy = tomm(p.x), tomm(p.y)
                g.mark_disk(None, cx, cy, tomm(t.GetWidth(pcbnew.F_Cu)) / 2, t.GetNetCode())
                rv = tomm(t.GetWidth(pcbnew.F_Cu)) / 2
                self.items.append({"code": t.GetNetCode(), "layers": [0, 1], "circle": True, "cx": cx, "cy": cy, "r": rv,
                                   "bb": (cx - rv, cy - rv, cx + rv, cy + rv)})
                i, j = g.ij(cx, cy)
                g.hard_via[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = True
        # Montagelöcher: großzügig sperren
        for fp in self.board.GetFootprints():
            if fp.GetReference().startswith("H"):
                p = fp.GetPosition()
                g.mark_disk(None, tomm(p.x), tomm(p.y), 2.0, -2)
                i, j = g.ij(tomm(p.x), tomm(p.y)); R = int(2.6 / G)
                g.hard_via[max(0, i - R):i + R, max(0, j - R):j + R] = True

    # ----------------------------------------------------------------------------------
    def pad_cells(self, pad, code):
        g = self.g
        xa, ya, xb, yb = pad["bb"]
        i0, j0 = g.ij(xa, ya); i1, j1 = g.ij(xb, yb)
        cells = []
        for l in pad["layers"]:
            sub = g.own[l][i0:i1 + 1, j0:j1 + 1]
            ii, jj = np.nonzero(sub == code)
            for a, b in zip(ii, jj):
                cells.append((l, i0 + a, j0 + b))
        return cells

    def route_net(self, net, w, margin=4.0, ignore_tracks=False):
        g = self.g
        own_all = self.base_own if ignore_tracks else g.own
        code = self.netcode[net]
        pads = self.pads[net]
        xs = [p["x"] for p in pads]; ys = [p["y"] for p in pads]
        wx0, wy0 = max(g.x0, min(xs) - margin), max(g.y0, min(ys) - margin)
        wx1, wy1 = min(g.x0 + g.W, max(xs) + margin), min(g.y0 + g.H, max(ys) + margin)
        I0, J0 = g.ij(wx0, wy0); I1, J1 = g.ij(wx1, wy1)
        I0, J0 = max(0, I0), max(0, J0); I1, J1 = min(g.ny - 1, I1), min(g.nx - 1, J1)
        win = (slice(I0, I1 + 1), slice(J0, J1 + 1))
        r = CLR + w / 2 + G / 2
        blocked = []
        foreign_any = []
        for l in (0, 1):
            o = own_all[l][win]
            foreign = (o != -1) & (o != code)
            hard = o == -2
            foreign_any.append(foreign)
            blocked.append(dilate(foreign & ~hard, r) | hard)
        rv = CLR + VIA_D / 2 + G / 2
        via_block = dilate(foreign_any[0] & ~(own_all[0][win] == -2), rv) | dilate(foreign_any[1] & ~(own_all[1][win] == -2), rv)
        via_block |= (g.own[0][win] == -2) | (g.own[1][win] == -2)
        via_block |= dilate((self.base_hard_via if ignore_tracks else g.hard_via)[win], VIA_DRILL / 2 + 0.25 + 0.5)
        # Rand für Vias zusätzlich
        ny, nx = blocked[0].shape
        # Baum: zuerst Pad 0
        pend = list(range(len(pads)))
        tree = np.zeros((2, ny, nx), dtype=bool)
        first = pend.pop(0)

        def add_cells(cells):
            for (l, i, j) in cells:
                if I0 <= i <= I1 and J0 <= j <= J1:
                    tree[l, i - I0, j - J0] = True
        add_cells(self.pad_cells(pads[first], code))
        segs = []
        while pend:
            # nächstes Pad: geringster Abstand zum bisherigen Baum (über Pads angenähert)
            ti, tj = np.nonzero(tree.any(axis=0))
            tx, ty = g.x0 + (tj + J0) * G, g.y0 + (ti + I0) * G
            best = min(pend, key=lambda k: np.min((tx - pads[k]["x"]) ** 2 + (ty - pads[k]["y"]) ** 2))
            pend.remove(best)
            src = [(l, i - I0, j - J0) for (l, i, j) in self.pad_cells(pads[best], code) if I0 <= i <= I1 and J0 <= j <= J1]
            if any(tree[c] for c in src):
                add_cells([(l, i + I0, j + J0) for (l, i, j) in src]); continue
            path = self.astar(src, tree, blocked, via_block, pads[best])
            if path is None:
                return False, segs
            cells = [(l, i + I0, j + J0) for (l, i, j) in path]
            segs.append(cells)
            add_cells(cells)
            add_cells([(l, i + I0, j + J0) for (l, i, j) in src])
            # Pads, die der Pfad berührt, gelten als verbunden
            for k in list(pend):
                pc = self.pad_cells(pads[k], code)
                if any(tree[l, i - I0, j - J0] for (l, i, j) in pc if I0 <= i <= I1 and J0 <= j <= J1):
                    pend.remove(k); add_cells(pc)
        return True, segs

    def astar(self, src, tree, blocked, via_block, pad):
        ny, nx = blocked[0].shape
        ti, tj = np.nonzero(tree.any(axis=0))
        if len(ti) == 0 or not src:
            return None
        cy = np.mean([c[1] for c in src]); cx = np.mean([c[2] for c in src])
        k = int(np.argmin((ti - cy) ** 2 + (tj - cx) ** 2))
        bl = np.ascontiguousarray(np.stack(blocked).astype(np.uint8))
        vb = np.ascontiguousarray(via_block.astype(np.uint8))
        tr = np.ascontiguousarray(tree.astype(np.uint8))
        sa = np.ascontiguousarray(np.array(src, dtype=np.int32).reshape(-1))
        out_max = 4 * (ny + nx) * 8
        out = np.zeros(3 * out_max, dtype=np.int32)
        n = ASTAR(ny, nx, bl.ctypes.data, vb.ctypes.data, tr.ctypes.data, sa.ctypes.data, len(src),
                  int(ti[k]), int(tj[k]), VIA_COST * 10, int(B_LAYER_PENALTY * 10), 4000000, out.ctypes.data, out_max)
        if n <= 0:
            return None
        return [tuple(int(v) for v in out[3 * q:3 * q + 3]) for q in range(n)]

    # ----------------------------------------------------------------------------------
    def simplify(self, cells, blocked_full, keep=frozenset()):
        """Sichtlinienglättung je Lage; liefert Liste (Lage, [(x,y),...]) und Via-Positionen.
        Zellen in keep (Anschlusspunkte anderer Pfade) bleiben als Stützpunkte erhalten."""
        g = self.g
        keep_param = keep
        runs, cur = [], [cells[0]]
        for c in cells[1:]:
            if c[0] != cur[-1][0]:
                runs.append(cur); cur = [c]
            else:
                cur.append(c)
        runs.append(cur)
        out, vias = [], []
        for k, run in enumerate(runs):
            l = run[0][0]
            pts = [(i, j) for (_, i, j) in run]
            self._allow = set(pts)          # Rohpfadzellen sind geprüft und immer zulässig
            keep_set = keep_param
            keep = [pts[0]]
            a = 0
            forced = [q for q in range(1, len(pts) - 1) if (l,) + pts[q] in keep_set]
            while a < len(pts) - 1:
                lim = next((q for q in forced if q > a), len(pts) - 1)
                b = lim
                while b > a + 1 and not self.los(l, pts[a], pts[b], blocked_full):
                    b -= 1
                keep.append(pts[b]); a = b
            out.append((l, [g.xy(i, j) for (i, j) in keep]))
            if k < len(runs) - 1:
                vias.append(g.xy(*pts[-1]))
        return out, vias

    def los(self, l, p, q, blocked_full):
        (i0, j0), (i1, j1) = p, q
        n = int(max(abs(i1 - i0), abs(j1 - j0)) * 2) + 1
        allow = getattr(self, "_allow", ())
        for t in np.linspace(0, 1, n):
            fi, fj = i0 + (i1 - i0) * t, j0 + (j1 - j0) * t
            i = int(round(fi)); j = int(round(fj))
            if blocked_full[l][i, j]:
                # geprüfte Rohpfadzelle nur, wenn die Bahn praktisch durch ihre Mitte läuft
                if (i, j) not in allow or math.hypot(fi - i, fj - j) * G > 0.012:
                    return False
        return True

    def commit(self, net, w, segs):
        g = self.g
        code = self.netcode[net]
        r = CLR + w / 2 + G / 2
        blocked_full = []
        for l in (0, 1):
            o = g.own[l]
            blocked_full.append(dilate((o != -1) & (o != code) & (o != -2), r) | (o == -2))
        rec = {"w": w, "tracks": [], "vias": []}
        for cells in segs:
            parts, vias = self.simplify(cells, blocked_full)
            for l, pts in parts:
                for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                    rec["tracks"].append((l, xa, ya, xb, yb))
                    g.mark_seg(l, xa, ya, xb, yb, w, code)
            for (x, y) in vias:
                rec["vias"].append((x, y))
                g.mark_disk(None, x, y, VIA_D / 2, code)
        self.routes[net] = rec
        return len(rec["tracks"]), len(rec["vias"])

    def write_board(self):
        for net, rec in self.routes.items():
            ni = self.board.FindNet(net)
            for tr in rec["tracks"]:
                (l, xa, ya, xb, yb), tw = tr[:5], (tr[5] if len(tr) > 5 else rec["w"])
                t = pcbnew.PCB_TRACK(self.board)
                t.SetStart(pcbnew.VECTOR2I(mm(xa), mm(ya))); t.SetEnd(pcbnew.VECTOR2I(mm(xb), mm(yb)))
                t.SetWidth(mm(tw)); t.SetLayer(LAYERS[l]); t.SetNet(ni)
                self.board.Add(t)
            for (x, y) in rec["vias"]:
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
                v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNet(ni)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                self.board.Add(v)


def net_key(net):
    tail = net.split("_", 1)[1] if "_" in net else net
    return (ORDER.index(tail) if tail in ORDER else len(ORDER), net)


def main():
    board = pcbnew.LoadBoard(PCB)
    for t in list(board.GetTracks()):
        board.Remove(t)
    R = Router(board)
    nets = sorted([n for n in R.pads if width_for(n) and len(R.pads[n]) > 1], key=net_key)
    queue = list(nets)
    ripped = {}
    failed = []
    t0 = time.time()
    steps = 0
    while queue and steps < 1500:
        steps += 1
        net = queue.pop(0)
        w = width_for(net)
        ok = False
        for ww, mg in ((w, 4.0), (w, 10.0), (min(w, 0.25), 10.0), (0.2, 40.0)):
            ok, segs = R.route_net(net, ww, mg)
            if ok:
                R.commit(net, ww, segs); break
        if not ok:
            # ohne Fremdbahnen suchen und die im Weg liegenden Netze aufreißen
            for ww in (min(w, 0.25), 0.2):
                ok, segs = R.route_net(net, ww, 40.0, ignore_tracks=True)
                if ok:
                    break
            if not ok:
                failed.append(net); print(f"{net:16s} UNLÖSBAR (auch ohne Fremdbahnen)", flush=True); continue
            vic = R.victims(net, ww, segs)
            vic = {v for v in vic if ripped.get(v, 0) < 6}
            for v in vic:
                R.routes.pop(v, None); ripped[v] = ripped.get(v, 0) + 1
                if v not in queue:
                    queue.append(v)
            R.rebuild()
            ok, segs = R.route_net(net, ww, 40.0)
            if ok:
                R.commit(net, ww, segs)
            else:
                ripped[net] = ripped.get(net, 0) + 1
                if ripped[net] < 8:
                    queue.append(net)
                else:
                    failed.append(net)
            print(f"{net:16s} {'ok' if ok else 'neu einreihen'} nach Aufreißen von {sorted(vic)}  {time.time() - t0:.0f}s", flush=True)
            continue
        print(f"{net:16s} ok w={ww} {time.time() - t0:.0f}s", flush=True)
    failed = sorted(set(failed + queue) - set(R.routes))
    R.write_board()
    board.Save(PCB)
    stats = {n: {"width": r["w"], "tracks": len(r["tracks"]), "vias": len(r["vias"])} for n, r in R.routes.items()}
    json.dump({"failed": failed, "nets": stats, "ripped": ripped}, open(os.path.join(ROOT, "build", "routing.json"), "w"), indent=1)
    print("nicht geroutet:", failed, "Vias:", sum(len(r["vias"]) for r in R.routes.values()))


if __name__ == "__main__":
    main()
