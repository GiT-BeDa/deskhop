#!/usr/bin/env python3
"""PathFinder-Router (Negotiated Congestion) für DeskHop-C, läuft im KiCad-Container.

Vorgehen:
 1. Raster und feste Hindernisse wie tools/router.py (Pads, Rand, Trennstreifen, Bohrungen).
 2. Alle Netze (auch GND, damit die Masse sicher verbunden ist) werden geroutet; Überlappungen zwischen Netzen sind
    zunächst erlaubt, kosten aber. Pro Durchgang steigen die Kosten für aktuell und früher umkämpfte Zellen,
    bis kein Netz mehr den Abstand zu einem anderen verletzt.
 3. Sichtlinienglättung, Ausgabe als Leiterbahnen/Vias; danach füllt tools/finish.py die Masseflächen.
Nachweis der Regeln erfolgt ausschließlich über KiCad-DRC.
"""
import os, sys, time, json, math, ctypes
import numpy as np
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import router as R0
from router import G, CLR, VIA_D, VIA_DRILL, VIA_COST, dilate, mm

ROOT = R0.ROOT
LIB = ctypes.CDLL(os.path.join(ROOT, "build", "astar.so"))
AC = LIB.astar_cost
AC.restype = ctypes.c_int
AC.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 5 + [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                                                         ctypes.c_long, ctypes.c_void_p, ctypes.c_int]
MARGIN = 6.0
NARROW = 0.2      # Verjüngung an engen Pads
LOSM = 0.04       # Reserve bei der Glättung
EPS = 0.003       # Rundungsreserve gegenüber der DRC
SAFE = float(os.environ.get("PF_SAFE", 0.95 * G))   # Rastersicherheit: Zellmitten liegen bis zu einer Rasterweite innerhalb der Kupferkante
PRES_MAX = float(os.environ.get("PF_PRES_MAX", 5000.0))
GND_W = 0.25


def width(net):
    if net.startswith("GND"):
        return GND_W
    return R0.width_for(net)


class PF:
    def __init__(self, board):
        self.R = R0.Router(board)        # Raster, Pads, Netcodes, feste Hindernisse
        self.g = self.R.g
        g = self.g
        skip_gnd = os.environ.get("PF_GND", "0") != "1"
        self.nets = [n for n in self.R.pads if len(self.R.pads[n]) > 1 and not (skip_gnd and n.startswith("GND"))]
        self.occ = np.zeros((2, g.ny, g.nx), dtype=np.int16)      # Anzahl Netze, deren Halo die Zelle belegt
        self.hist = np.zeros((2, g.ny, g.nx), dtype=np.float32)
        self.route = {}      # net -> dict(cells=[[(l,i,j),...],...], win=(I0,J0,I1,J1), halo=[idx0, idx1], cu=[idx0, idx1])
        self.win = {}
        self.static = {}
        for n in self.nets:
            self.win[n] = self._window(n)

    def _window(self, net):
        g = self.g
        pads = self.R.pads[net]
        xs = [p["x"] for p in pads]; ys = [p["y"] for p in pads]
        m = MARGIN if not net.startswith("GND") else 3.0
        I0, J0 = g.ij(max(g.x0, min(xs) - m), max(g.y0, min(ys) - m))
        I1, J1 = g.ij(min(g.x0 + g.W, max(xs) + m), min(g.y0 + g.H, max(ys) + m))
        return max(0, I0), max(0, J0), min(g.ny - 1, I1), min(g.nx - 1, J1)

    def exact_block(self, win, code, layer, r):
        """Zellen, deren Mittelpunkt näher als r an fremdem festen Kupfer (exakte Pad-/Via-Geometrie) liegt.
        layer None: beliebige Lage."""
        g = self.g
        I0, J0, I1, J1 = win
        m = np.zeros((I1 - I0 + 1, J1 - J0 + 1), bool)
        for it in self.R.items:
            if it["code"] == code or it["code"] == -2:
                continue
            if layer is not None and layer not in it["layers"]:
                continue
            xa, ya, xb, yb = it["bb"]
            a0, b0 = g.ij(xa - r, ya - r); a1, b1 = g.ij(xb + r, yb + r)
            a0, b0 = max(a0 - 1, I0), max(b0 - 1, J0); a1, b1 = min(a1 + 1, I1), min(b1 + 1, J1)
            if a0 > a1 or b0 > b1:
                continue
            ii, jj = np.mgrid[a0:a1 + 1, b0:b1 + 1]
            x = g.x0 + jj * G; y = g.y0 + ii * G
            if it["circle"]:
                d = np.hypot(x - it["cx"], y - it["cy"]) - it["r"]
            else:
                dx = np.maximum(np.maximum(xa - x, 0), x - xb); dy = np.maximum(np.maximum(ya - y, 0), y - yb)
                d = np.hypot(dx, dy)
            m[a0 - I0:a1 - I0 + 1, b0 - J0:b1 - J0 + 1] |= d < r + EPS
        return m

    def static_maps(self, net):
        if net in self.static:
            return self.static[net]
        g = self.g; R = self.R
        code = R.netcode[net]; w = width(net)
        win = self.win[net]
        I0, J0, I1, J1 = win
        sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
        blocked, wide = [], []
        wn = min(w, NARROW)
        for l in (0, 1):
            hard = R.base_own[l][sl] == -2
            blocked.append(self.exact_block(win, code, l, CLR + wn / 2) | hard)
            wide.append(self.exact_block(win, code, l, CLR + w / 2) | hard if w > wn else np.zeros_like(hard))
        vb = self.exact_block(win, code, None, CLR + VIA_D / 2)
        e = int(math.ceil((0.3 + VIA_D / 2 + G) / G))      # Via-Mitte zum Rand: 0,3 mm Regel + Radius
        edge = np.zeros((g.ny, g.nx), bool); edge[:e, :] = True; edge[-e:, :] = True; edge[:, :e] = True; edge[:, -e:] = True
        vb |= edge[sl]
        vb |= dilate((R.base_own[0][sl] == -2) | (R.base_own[1][sl] == -2), VIA_D / 2 + G)
        vb |= dilate(R.base_hard_via[sl], VIA_DRILL / 2 + 0.25 + 0.5)
        res = (np.ascontiguousarray(np.stack(blocked).astype(np.uint8)), np.ascontiguousarray(vb.astype(np.uint8)), np.stack(wide))
        self.static[net] = res
        return res

    # Kupfer- und Mittellinienmasken eines Pfadsatzes im Fenster
    def masks(self, net, paths):
        I0, J0, I1, J1 = self.win[net]
        ny, nx = I1 - I0 + 1, J1 - J0 + 1
        w = width(net)
        cl = [np.zeros((ny, nx), bool), np.zeros((ny, nx), bool)]
        vi = np.zeros((ny, nx), bool)
        for cells in paths:
            for k, (l, i, j) in enumerate(cells):
                cl[l][i - I0, j - J0] = True
                if k + 1 < len(cells) and cells[k + 1][0] != l:
                    vi[i - I0, j - J0] = True
        wide = self.static_maps(net)[2]
        # Zellen innerhalb eigener Pads: dort ist Kupfer ohnehin Pad, Abstände dazu regelt die feste Hinderniskarte exakt
        g = self.g
        inpad = [np.zeros((ny, nx), bool), np.zeros((ny, nx), bool)]
        for p in self.R.pads[net]:
            xa, ya, xb, yb = p["bb"]
            a0 = max(int(math.ceil((ya - g.y0) / G - 1e-6)), I0); a1 = min(int(math.floor((yb - g.y0) / G + 1e-6)), I1)
            b0 = max(int(math.ceil((xa - g.x0) / G - 1e-6)), J0); b1 = min(int(math.floor((xb - g.x0) / G + 1e-6)), J1)
            if a0 > a1 or b0 > b1:
                continue
            for l in p["layers"]:
                inpad[l][a0 - I0:a1 - I0 + 1, b0 - J0:b1 - J0 + 1] = True
        cu, cw, cn = [], [], []
        for l in (0, 1):
            if w > NARROW:
                cw.append(cl[l] & ~wide[l]); cn.append(cl[l] & wide[l])
            else:
                cw.append(cl[l]); cn.append(np.zeros_like(cl[l]))
            c = dilate(cw[l], w / 2) | dilate(cn[l], min(w, NARROW) / 2) | dilate(vi, VIA_D / 2)
            cu.append(c & ~inpad[l])
            cw[l] = cw[l] & ~inpad[l]; cn[l] = cn[l] & ~inpad[l]
        return {"cu": cu, "cw": cw, "cn": cn, "vi": vi}

    def apply(self, net, sign):
        r = self.route.get(net)
        if not r:
            return
        I0, J0, I1, J1 = self.win[net]
        sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
        for l in (0, 1):
            self.occ[l][sl] += sign * r["cu"][l].astype(np.int16)

    def conf_maps(self, net, other):
        """Zellen, auf denen Mittellinie (schmal/breit) bzw. ein Via mit fremdem Routing-Kupfer kollidieren würde."""
        w = width(net); wn = min(w, NARROW)
        cw = [dilate(other[l], w / 2 + CLR + SAFE) for l in (0, 1)]
        cn = [dilate(other[l], wn / 2 + CLR + SAFE) for l in (0, 1)] if w > wn else cw
        cv = dilate(other[0] | other[1], VIA_D / 2 + CLR + SAFE)
        return cw, cn, cv

    def route_net(self, net, pres, strict=False):
        g = self.g; R = self.R
        code = R.netcode[net]; w = width(net)
        I0, J0, I1, J1 = self.win[net]
        ny, nx = I1 - I0 + 1, J1 - J0 + 1
        sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
        blocked, vb, wide = self.static_maps(net)
        cost = np.empty((2, ny, nx), dtype=np.uint16)
        cw, cn, vconf = self.conf_maps(net, [self.occ[l][sl] > 0 for l in (0, 1)])
        for l in (0, 1):
            conf = np.where(wide[l], cn[l], cw[l])
            c = (10.0 + self.hist[l][sl]) * (1.0 + pres * conf) * (1.0 + 2.0 * wide[l])
            if l == 1:
                c *= R0.B_LAYER_PENALTY
            cost[l] = np.clip(c, 10, 60000).astype(np.uint16)
        hv = (self.hist[0][sl] + self.hist[1][sl]) / 2
        vcost = np.clip((VIA_COST * 10 + hv) * (1.0 + pres * vconf), 10, 60000).astype(np.uint16)
        if strict:
            blocked = np.ascontiguousarray(np.stack([blocked[l].astype(bool) | np.where(wide[l], cn[l], cw[l]) for l in (0, 1)]).astype(np.uint8))
            vb = np.ascontiguousarray((vb.astype(bool) | vconf).astype(np.uint8))
        cost = np.ascontiguousarray(cost); vcost = np.ascontiguousarray(vcost)
        pads = R.pads[net]
        tree = np.zeros((2, ny, nx), dtype=np.uint8)

        wn = min(w, NARROW)

        def padcells(p):
            out = []
            xa, ya, xb, yb = p["bb"]
            m = wn / 2 - 0.001          # Bahn liegt am Startpunkt vollständig im Pad
            for (l, i, j) in R.pad_cells(p, code):
                x, y = g.xy(i, j)
                if min(x - xa, xb - x, y - ya, yb - y) < m - 1e-6:
                    continue
                if I0 <= i <= I1 and J0 <= j <= J1:
                    out.append((l, i - I0, j - J0))
            if not out:   # Padmitte erzwingen
                i, j = g.ij(p["x"], p["y"])
                out = [(l, i - I0, j - J0) for l in p["layers"]]
            return out
        pc = [padcells(p) for p in pads]
        for (l, i, j) in pc[0]:
            tree[l, i, j] = 1
        pend = list(range(1, len(pads)))
        paths = []
        out_max = (ny + nx) * 40
        out = np.zeros(3 * out_max, dtype=np.int32)
        while pend:
            ti, tj = np.nonzero(tree.any(axis=0))
            best = min(pend, key=lambda k: np.min((ti - pc[k][0][1]) ** 2 + (tj - pc[k][0][2]) ** 2))
            pend.remove(best)
            src = pc[best]
            if any(tree[c] for c in src):
                continue
            cy = np.mean([c[1] for c in src]); cx = np.mean([c[2] for c in src])
            k = int(np.argmin((ti - cy) ** 2 + (tj - cx) ** 2))
            sa = np.ascontiguousarray(np.array(src, dtype=np.int32).reshape(-1))
            n = AC(ny, nx, blocked.ctypes.data, vb.ctypes.data, tree.ctypes.data, cost.ctypes.data, vcost.ctypes.data,
                   sa.ctypes.data, len(src), int(ti[k]), int(tj[k]), 8000000, out.ctypes.data, out_max)
            if n <= 0:
                return None
            cells = [(int(out[3 * q]), int(out[3 * q + 1]) + I0, int(out[3 * q + 2]) + J0) for q in range(n)]
            paths.append(cells)
            for (l, i, j) in cells:
                tree[l, i - I0, j - J0] = 1
            for (l, i, j) in src:
                tree[l, i, j] = 1
            # Pads, die der Pfad schon berührt, gelten als verbunden
            for kk in list(pend):
                if any(tree[c] for c in pc[kk]):
                    pend.remove(kk)
                    for c in pc[kk]:
                        tree[c] = 1
        return paths

    def conflicts(self, net):
        r = self.route.get(net)
        if not r:
            return 0, None
        I0, J0, I1, J1 = self.win[net]
        sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
        other = [(self.occ[l][sl] - r["cu"][l].astype(np.int16)) > 0 for l in (0, 1)]
        cw, cn, cv = self.conf_maps(net, other)
        cells = []
        tot = 0
        for l in (0, 1):
            bad = (r["cw"][l] & cw[l]) | (r["cn"][l] & cn[l]) | (r["vi"] & cv)
            tot += int(bad.sum())
            cells.append(bad)
        return tot, cells

    def todo_with_partners(self, order):
        """Konfliktnetze plus die Netze, deren Kupfer an den Konfliktstellen liegt (Prüfung ist bei
        unterschiedlichen Breiten nicht symmetrisch)."""
        bad = {}
        for n in order:
            if n not in self.route:
                bad[n] = None
                continue
            c, cells = self.conflicts(n)
            if c:
                bad[n] = cells
        todo = set(bad)
        for n, cells in bad.items():
            if cells is None:
                continue
            I0, J0, I1, J1 = self.win[n]
            reach = [dilate(cells[l], width(n) / 2 + CLR + 0.3) for l in (0, 1)]
            for o, ro in self.route.items():
                if o in todo:
                    continue
                K0, L0, K1, L1 = self.win[o]
                a0, b0, a1, b1 = max(I0, K0), max(J0, L0), min(I1, K1), min(J1, L1)
                if a0 > a1 or b0 > b1:
                    continue
                for l in (0, 1):
                    if (reach[l][a0 - I0:a1 - I0 + 1, b0 - J0:b1 - J0 + 1] & ro["cu"][l][a0 - K0:a1 - K0 + 1, b0 - L0:b1 - L0 + 1]).any():
                        todo.add(o)
                        break
        return [n for n in order if n in todo]

    def partners(self, n, cells):
        I0, J0, I1, J1 = self.win[n]
        reach = [dilate(cells[l], width(n) / 2 + CLR + 0.3) for l in (0, 1)]
        out = []
        for o, ro in self.route.items():
            if o == n or o.startswith("GND"):
                continue                 # Massefanouts sind fest
            K0, L0, K1, L1 = self.win[o]
            a0, b0, a1, b1 = max(I0, K0), max(J0, L0), min(I1, K1), min(J1, L1)
            if a0 > a1 or b0 > b1:
                continue
            if any((reach[l][a0 - I0:a1 - I0 + 1, b0 - J0:b1 - J0 + 1] & ro["cu"][l][a0 - K0:a1 - K0 + 1, b0 - L0:b1 - L0 + 1]).any() for l in (0, 1)):
                out.append(o)
        return out

    def cleanup(self, rounds=40, log=print):
        """Strenges Aufreißen und Neuverlegen für verbleibende Konflikte."""
        import itertools, random
        rnd = random.Random(1)
        for rd in range(rounds):
            bad = [(n, self.conflicts(n)) for n in self.route]
            bad = [(n, c[1]) for n, c in bad if c[0] > 0]
            if not bad:
                return True
            n, cells = bad[rd % len(bad)]
            group = ([] if n.startswith("GND") else [n]) + self.partners(n, cells)
            if not group:
                log(f"Nacharbeit {rd + 1}: {n} ohne verlegbare Partner"); continue
            snap = {k: self.route[k] for k in group}
            orders = [group, group[1:] + group[:1]]
            for _ in range(4):
                g2 = group[:]; rnd.shuffle(g2); orders.append(g2)
            done = False
            for order in orders:
                for k in group:
                    if k in self.route:
                        self.apply(k, -1); self.route.pop(k)
                ok = True
                for k in order:
                    paths = self.route_net(k, 1.0, strict=True)
                    if paths is None:
                        ok = False; break
                    m = self.masks(k, paths); m["cells"] = paths
                    self.route[k] = m; self.apply(k, +1)
                if ok and all(self.conflicts(k)[0] == 0 for k in group + ([n] if n not in group else [])):
                    done = True; break
                # zurücksetzen
                for k in group:
                    if k in self.route:
                        self.apply(k, -1); self.route.pop(k)
                for k, m in snap.items():
                    self.route[k] = m; self.apply(k, +1)
            log(f"Nacharbeit {rd + 1}: {n} mit {len(group) - 1} Partnern {'gelöst' if done else 'ungelöst'}")
        return not any(self.conflicts(n)[0] for n in self.route)

    def fanout_gnd(self, log=print, only=None, ignore_signals=False):
        """Nach dem Signalrouting: jedes SMD-Massepad bekommt streng (ohne Konflikte) eine kurze Verbindung zu einem
        Via, das an die Masseflächen beider Lagen anbindet."""
        g = self.g; R = self.R
        for net in ("GND_A", "GND_B"):
            if net not in R.pads:
                continue
            code = R.netcode[net]
            self.win[net] = self._window(net)
            I0, J0, I1, J1 = self.win[net]
            ny, nx = I1 - I0 + 1, J1 - J0 + 1
            sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
            blocked_s, vb_s, wide = self.static_maps(net)
            # vorhandene eigene Vias (z. B. Exposed Pad): Loch-zu-Loch-Abstand
            own_v = np.zeros((ny, nx), bool)
            for it in R.items:
                if it["code"] == code and it["layers"] == [0, 1] and it["circle"]:
                    i, j = g.ij(it["cx"], it["cy"])
                    if I0 <= i <= I1 and J0 <= j <= J1:
                        own_v[i - I0, j - J0] = True
            # keine Vias in oder direkt an Pads
            padzone = self.exact_block(self.win[net], -999, None, 0.35)
            if not hasattr(self, "gnd_paths"):
                self.gnd_paths, self.gnd_done, self.gnd_failed = {}, set(), set()
            paths = list(self.gnd_paths.get(net, []))     # neue Liste: Schnappschüsse bleiben unverändert
            done = fail = 0
            for p in sorted(R.pads[net], key=lambda p: (p["x"], p["y"])):
                key = (net, round(p["x"], 3), round(p["y"], 3))
                if p["layers"] != [0] or key in self.gnd_done or (only is not None and key not in only):
                    continue
                if net in self.route:
                    self.apply(net, -1)
                other = [self.occ[l][sl] > 0 for l in (0, 1)]
                if ignore_signals:
                    other = [np.zeros_like(o) for o in other]
                if net in self.route:
                    self.apply(net, +1)
                w = width(net); wn = min(w, NARROW)
                cn = [dilate(other[l], wn / 2 + CLR + SAFE) for l in (0, 1)]
                cv = dilate(other[0] | other[1], VIA_D / 2 + CLR + SAFE)
                blocked = np.ascontiguousarray(np.stack([blocked_s[l].astype(bool) | cn[l] for l in (0, 1)]).astype(np.uint8))
                via_ok = ~(vb_s.astype(bool) | cv | padzone | dilate(own_v, VIA_DRILL + 0.25 + 0.05))
                tree = np.stack([via_ok & ~blocked[0].astype(bool), via_ok & ~blocked[1].astype(bool)])
                # bisherige Fanouts (führen alle zu einem Via) sind ebenfalls Ziel
                for cl_ in paths:
                    for (l, i, j) in cl_:
                        tree[l, i - I0, j - J0] = True
                tree = np.ascontiguousarray(tree.astype(np.uint8))
                code_ = code
                src = []
                m = wn / 2 - 0.001
                xa, ya, xb, yb = p["bb"]
                for (l, i, j) in R.pad_cells(p, code_):
                    x, y = g.xy(i, j)
                    if min(x - xa, xb - x, y - ya, yb - y) >= m - 1e-6 and I0 <= i <= I1 and J0 <= j <= J1:
                        src.append((l, i - I0, j - J0))
                if not src:
                    i, j = g.ij(p["x"], p["y"]); src = [(0, i - I0, j - J0)]
                cost = np.full((2, ny, nx), 10, dtype=np.uint16); cost[1] = 15
                vcost = np.full((ny, nx), 60000, dtype=np.uint16)     # keine Lagenwechsel unterwegs
                vbl = np.ones((ny, nx), dtype=np.uint8)
                sa = np.ascontiguousarray(np.array(src, dtype=np.int32).reshape(-1))
                out_max = 4000
                out = np.zeros(3 * out_max, dtype=np.int32)
                ci, cj = src[0][1], src[0][2]
                n = AC(ny, nx, blocked.ctypes.data, vbl.ctypes.data, tree.ctypes.data, cost.ctypes.data, vcost.ctypes.data,
                       sa.ctypes.data, len(src), ci, cj, 300000, out.ctypes.data, out_max)
                if n <= 0:
                    fail += 1
                    self.gnd_failed.add(key)
                    continue
                cells = [(int(out[3 * q]), int(out[3 * q + 1]) + I0, int(out[3 * q + 2]) + J0) for q in range(n)]
                l_end, ie, je = cells[-1]
                on_cu = any((l_end, ie, je) in set(c_) for c_ in paths)
                if not on_cu:
                    cells.append((1 - l_end, ie, je))      # Via am Ende
                    own_v[ie - I0, je - J0] = True
                paths.append(cells)
                if net in self.route:
                    self.apply(net, -1)
                mm_ = self.masks(net, paths); mm_["cells"] = list(paths)
                self.route[net] = mm_
                self.apply(net, +1)
                self.gnd_done.add(key); self.gnd_failed.discard(key)
                done += 1
            self.gnd_paths[net] = paths
            log(f"Massefanout {net}: {done} Pads angebunden, {fail} ohne Weg")

    def run(self, iters=60, log=print, resume=False):
        order = sorted(self.nets, key=lambda n: (n.startswith("GND"), R0.net_key(n)))
        seed = int(os.environ.get("PF_SEED", "0"))
        if seed:                                   # Varianten für parallele Läufe: andere Netzreihenfolge
            import random
            random.Random(seed).shuffle(order)
        pres = 0.5
        t0 = time.time()
        for it in range(iters):
            todo = order if (it == 0 and not resume) else [n for n in order if self.conflicts(n)[0] > 0 or n not in self.route]
            failed = []
            for net in todo:
                self.apply(net, -1)
                paths = self.route_net(net, pres)
                if paths is None:
                    failed.append(net)
                    self.route.pop(net, None)
                    continue
                m = self.masks(net, paths)
                m["cells"] = paths
                self.route[net] = m
                self.apply(net, +1)
            # Historie erhöhen
            bad_nets = []
            for net in order:
                n, cells = self.conflicts(net)
                if n:
                    bad_nets.append(net)
                    I0, J0, I1, J1 = self.win[net]
                    sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
                    for l in (0, 1):
                        self.hist[l][sl] += 4.0 * cells[l]
            log(f"Durchgang {it + 1}: neu geroutet {len(todo)}, Konflikt-Netze {len(bad_nets)}, unroutbar {failed}, pres={pres:.1f}, {time.time() - t0:.0f}s")
            if not bad_nets and not failed:
                return True, []
            pres = min(PRES_MAX, pres * 1.6)
        return False, sorted(set(bad_nets + failed))

    # ------------------------------------------------------------------------------------------------
    def finalize(self, board):
        """Glätten gegen feste Hindernisse (exakt) und das Routing-Kupfer aller anderen Netze; schreibt Bahnen/Vias."""
        g = self.g; R = self.R
        trk = np.full((2, g.ny, g.nx), -1, dtype=np.int32)       # nur Routing-Kupfer
        for net, r in self.route.items():
            code = R.netcode[net]
            I0, J0, I1, J1 = self.win[net]
            sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
            for l in (0, 1):
                trk[l][sl][r["cu"][l]] = code
        stats = {}
        own_saved = g.own
        for net in sorted(self.route, key=R0.net_key):
            r = self.route[net]
            code = R.netcode[net]; w = width(net); wn = min(w, NARROW)
            I0, J0, I1, J1 = self.win[net]
            sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
            for l in (0, 1):
                sub = trk[l][sl]
                sub[sub == code] = -1          # eigenes Rohkupfer entfernen
            # Glättung: Sichtlinien werden nur auf Rasterzellen geprüft, eine schräge Bahn kann dazwischen bis zu
            # ~0,035 mm näher kommen -> zusätzliche Reserve LOSM (Rohpfad selbst bleibt immer zulässig)
            win = self.win[net]
            hard = [R.base_own[l][sl] == -2 for l in (0, 1)]
            other = [(trk[l][sl] != -1) & (trk[l][sl] != code) for l in (0, 1)]
            blocked_n = [self.exact_block(win, code, l, CLR + wn / 2 + LOSM) | hard[l] | dilate(other[l], CLR + wn / 2 + SAFE + LOSM) for l in (0, 1)]
            blocked_w = [self.exact_block(win, code, l, CLR + w / 2 + LOSM) | hard[l] | dilate(other[l], CLR + w / 2 + SAFE + LOSM) for l in (0, 1)] if w > wn else blocked_n
            padset = set()
            for p in R.pads[net]:
                for c in R.pad_cells(p, code):
                    padset.add(c)
            keep = set()
            for cells in r["cells"]:
                keep.add(cells[0]); keep.add(cells[-1])
                for c in cells:
                    if c in padset:
                        keep.add(c)
            keep_loc = frozenset((l, i - I0, j - J0) for (l, i, j) in keep)
            rec = {"w": w, "tracks": [], "vias": []}
            g.own = trk
            ox, oy = J0 * G, I0 * G
            for cells in r["cells"]:
                loc = [(l, i - I0, j - J0) for (l, i, j) in cells]
                parts, vias = R.simplify(loc, blocked_n, keep_loc)
                for l, pts in parts:
                    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                        pa = (int(round((ya - g.y0) / G)), int(round((xa - g.x0) / G)))
                        pb = (int(round((yb - g.y0) / G)), int(round((xb - g.x0) / G)))
                        saved, R._allow = R._allow, ()      # Breitenprüfung ohne Rohpfad-Ausnahme
                        ww = w if (w == wn or R.los(l, pa, pb, blocked_w)) else wn
                        R._allow = saved
                        X0, Y0, X1, Y1 = xa + ox, ya + oy, xb + ox, yb + oy
                        rec["tracks"].append((l, X0, Y0, X1, Y1, ww))
                        g.mark_seg(l, X0, Y0, X1, Y1, ww, code)
                for (x, y) in vias:
                    rec["vias"].append((x + ox, y + oy))
                    g.mark_disk(None, x + ox, y + oy, VIA_D / 2, code)
            g.own = own_saved
            R.routes[net] = rec
            stats[net] = {"width": w, "tracks": len(rec["tracks"]), "vias": len(rec["vias"])}
        R.write_board()
        return stats

def gnd_connect(pf, board, fixed_vias, rounds=4):
    """Massezusammenhang sichern: Probeweise Stitching + Flächenfüllung auf einer Kopie; abgetrennte Teilflächen
    erhalten eine Brücke zur Hauptfläche, die Signale werden darum herum neu verhandelt. Gelingt das nicht
    konfliktfrei, wird die Brücke zurückgenommen."""
    import finish
    g = pf.g
    tmp = os.path.join(os.path.dirname(os.environ["PCB_FILE"]) if os.environ.get("PCB_FILE") else os.path.join(ROOT, "build"),
                       f"gnd_probe_{os.getpid()}.kicad_pcb")
    for rnd in range(rounds):
        board.Save(tmp)
        b2 = pcbnew.LoadBoard(tmp)
        finish.stitch(b2)
        changed = False
        rest = 0
        for net in ("GND_A", "GND_B"):
            frags, comps, extra = finish.zone_components(b2, net)
            if len(comps) <= 1:
                continue
            I0, J0, I1, J1 = pf.win[net]
            sl = (slice(I0, I1 + 1), slice(J0, J1 + 1))
            ny, nx = I1 - I0 + 1, J1 - J0 + 1
            blocked_s, vb_s, _ = pf.static_maps(net)
            mainr = [finish.raster(g, [frags[k][1] for k in comps[0] if k < len(frags) and frags[k][0] == L])[sl] for L in (pcbnew.F_Cu, pcbnew.B_Cu)]
            for comp in comps[1:]:
                srcm = [m_[sl] for m_ in finish.comp_masks(g, frags, comp, extra)]
                src = []
                for l in (0, 1):
                    ii, jj = np.nonzero(srcm[l] & ~blocked_s[l].astype(bool))
                    src += [(l, int(a_), int(b_)) for a_, b_ in zip(ii[::2], jj[::2])]
                if not src:
                    rest += 1; continue
                snap = (dict(pf.route), pf.occ.copy(), pf.hist.copy(), {k: list(v) for k, v in pf.gnd_paths.items()})
                sig_before = sum(pf.conflicts(k)[0] for k in pf.route if not k.startswith("GND"))
                if net in pf.route:
                    pf.apply(net, -1)
                other = [pf.occ[l][sl] > 0 for l in (0, 1)]
                if net in pf.route:
                    pf.apply(net, +1)
                cost = np.full((2, ny, nx), 10, dtype=np.uint16)
                for l in (0, 1):
                    cost[l][dilate(other[l], CLR + GND_W / 2 + SAFE)] = 400     # Signale möglichst wenig kreuzen
                vcost = np.full((ny, nx), 150, dtype=np.uint16)
                blocked = np.ascontiguousarray(np.stack([blocked_s[l].astype(bool) for l in (0, 1)]).astype(np.uint8))
                tree = np.ascontiguousarray(np.stack([mainr[l] & ~blocked[l].astype(bool) & ~srcm[l] for l in (0, 1)]).astype(np.uint8))
                vb = np.ascontiguousarray(vb_s.astype(np.uint8))
                sa = np.ascontiguousarray(np.array(src, dtype=np.int32).reshape(-1))
                out_max = 20000
                out = np.zeros(3 * out_max, dtype=np.int32)
                n = AC(ny, nx, blocked.ctypes.data, vb.ctypes.data, tree.ctypes.data, cost.ctypes.data, vcost.ctypes.data,
                       sa.ctypes.data, len(src), src[0][1], src[0][2], 3000000, out.ctypes.data, out_max)
                if n <= 0:
                    print(f"  Massebrücke {net}: kein Weg", flush=True); rest += 1; continue
                cells = [(int(out[3 * q]), int(out[3 * q + 1]) + I0, int(out[3 * q + 2]) + J0) for q in range(n)]
                if net in pf.route:
                    pf.apply(net, -1)
                paths = pf.gnd_paths.setdefault(net, []) + [cells]
                pf.gnd_paths[net] = paths
                m = pf.masks(net, paths); m["cells"] = list(paths)
                pf.route[net] = m; pf.apply(net, +1)
                ok2, _ = pf.run(iters=int(os.environ.get("PF_ITERS2", "40")), log=lambda s: None, resume=True)
                if not ok2:
                    pf.cleanup(rounds=20, log=lambda s: None)
                sig_after = sum(pf.conflicts(k)[0] for k in pf.route if not k.startswith("GND"))
                ok2 = sig_after <= sig_before          # keine zusätzlichen Signalkonflikte
                if ok2:
                    print(f"  Massebrücke {net}: {len(cells)} Zellen, Signale konfliktfrei", flush=True)
                    changed = True
                else:
                    print(f"  Massebrücke {net}: zurückgenommen", flush=True)
                    pf.route, pf.occ, pf.hist, pf.gnd_paths = snap
                    rest += 1
        print(f"Massezusammenhang Runde {rnd + 1}: {'Brücken gesetzt' if changed else 'keine Änderung'}, offen {rest}", flush=True)
        if not changed:
            return rest
        for t in list(board.GetTracks()):
            if isinstance(t, pcbnew.PCB_VIA):
                p = t.GetPosition()
                if (p.x, p.y) in fixed_vias:
                    continue
            board.Remove(t)
        pf.R.routes = {}
        pf.finalize(board)
    return None


def main():
    board = pcbnew.LoadBoard(R0.PCB)
    for t in list(board.GetTracks()):
        if not isinstance(t, pcbnew.PCB_VIA):
            board.Remove(t)
    fixed_vias = {(t.GetPosition().x, t.GetPosition().y) for t in board.GetTracks()}
    pf = PF(board)
    if os.environ.get("PF_GND_FIRST", "1") == "1":
        # Massepads zuerst: kurze Stichleitungen zu Vias (wie bei Abblockkondensatoren üblich), danach Signale
        pf.fanout_gnd(log=lambda s: print(s, flush=True), ignore_signals=True)
    ok, bad = pf.run(iters=int(os.environ.get("PF_ITERS", "60")), log=lambda s: print(s, flush=True))
    if not ok:
        ok = pf.cleanup(log=lambda s: print(s, flush=True))
        bad = sorted(n for n in pf.route if pf.conflicts(n)[0])
    if not ok:
        for net in bad:
            r = pf.route.get(net)
            if not r:
                continue
            I0, J0, I1, J1 = pf.win[net]
            for other, ro in pf.route.items():
                if other == net:
                    continue
                K0, L0, K1, L1 = pf.win[other]
                a0, b0, a1, b1 = max(I0, K0), max(J0, L0), min(I1, K1), min(J1, L1)
                if a0 > a1 or b0 > b1:
                    continue
                for l in (0, 1):
                    m = r["cu"][l][a0 - I0:a1 - I0 + 1, b0 - J0:b1 - J0 + 1] & dilate(ro["cu"][l], CLR + 0.2)[a0 - K0:a1 - K0 + 1, b0 - L0:b1 - L0 + 1]
                    if m.any():
                        ii, jj = np.nonzero(m)
                        x, y = pf.g.xy(a0 + int(ii.mean()), b0 + int(jj.mean()))
                        print(f"  Konflikt {net} / {other} Lage {l} bei ({x - 50:.2f}, {y - 50:.2f}) Zellen {int(m.sum())}", flush=True)
    pf.fanout_gnd(log=lambda s: print(s, flush=True))
    # Massepads ohne Weg: einzeln gegen nur statische Hindernisse erzwingen, Signale neu verhandeln;
    # gelingt das nicht konfliktfrei, wird genau dieser Schritt zurückgenommen
    for key in sorted(pf.gnd_failed) if ok else []:
        if key in pf.gnd_done:
            continue
        print(f"Erzwungener Massefanout {key}", flush=True)
        snap = (dict(pf.route), pf.occ.copy(), pf.hist.copy(), {k: list(v) for k, v in pf.gnd_paths.items()}, set(pf.gnd_done))
        pf.fanout_gnd(log=lambda s: print(s, flush=True), only={key}, ignore_signals=True)
        ok2 = key in pf.gnd_done
        if ok2:
            ok2, _ = pf.run(iters=int(os.environ.get("PF_ITERS2", "40")), log=lambda s: None, resume=True)
            if not ok2:
                ok2 = pf.cleanup(rounds=20, log=lambda s: None)
        if ok2:
            print("  angebunden, Signale konfliktfrei", flush=True)
            pf.fanout_gnd(log=lambda s: None)        # neue Lage eröffnet evtl. weitere Wege
        else:
            print("  zurückgenommen", flush=True)
            pf.route, pf.occ, pf.hist, pf.gnd_paths, pf.gnd_done = snap
    pf.gnd_failed = {k for k in pf.gnd_failed if k not in pf.gnd_done}
    print("Massepads ohne Anbindung:", sorted(pf.gnd_failed), flush=True)
    stats = pf.finalize(board)
    if os.environ.get("PF_GNDCONN", "1") == "1":
        gnd_connect(pf, board, fixed_vias, rounds=int(os.environ.get("GND_ROUNDS", "4")))
        stats = {n: {"width": r["w"], "tracks": len(r["tracks"]), "vias": len(r["vias"])} for n, r in pf.R.routes.items()}
        ok = not any(pf.conflicts(n)[0] for n in pf.route if not n.startswith("GND"))
    board.Save(R0.PCB)
    json.dump({"ok": ok, "konflikte": bad, "nets": stats}, open(os.environ.get("ROUTING_JSON") or os.path.join(ROOT, "build", "routing.json"), "w"), indent=1)
    print("Ergebnis:", "konfliktfrei" if ok else f"Konflikte in {bad}",
          "Vias:", sum(s["vias"] for s in stats.values()), flush=True)


if __name__ == "__main__":
    main()
