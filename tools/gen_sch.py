#!/usr/bin/env python3
"""Erzeugt hw/deskhop-c.kicad_sch aus hw/design.py.

Darstellung: jedes Bauteil unrotiert; jeder angeschlossene Pin erhält einen kurzen Drahtstummel
und ein globales Netzlabel (elektrisch eindeutige Label-Darstellung). Unbenutzte Pins erhalten
No-Connect-Marker. Bauteile werden nach Funktionsblöcken gruppiert.
"""
import os, sys, uuid, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "hw"))
from sexp import parse, dump, find, find1, Sym
import design

LIBDIRS = {"deskhop": os.path.join(ROOT, "hw", "lib", "deskhop.kicad_sym")}
CACHE = os.path.join(ROOT, ".cache")
NS = uuid.UUID("6f1b6c1e-6a4e-4d0f-9a0c-5e0d5ad0c001")


def uid(*k):
    return str(uuid.uuid5(NS, "/".join(map(str, k))))


ROOT_UUID = uid("root")
_libcache = {}


def load_lib(lib):
    if lib not in _libcache:
        path = LIBDIRS.get(lib) or os.path.join(CACHE, lib + ".kicad_sym")
        _libcache[lib] = {s[1]: s for s in find(parse(open(path).read()), "symbol")}
    return _libcache[lib]


def flat_symbol(lib_id):
    """Symboldefinition (ggf. 'extends' aufgelöst) mit Namen lib:sym für lib_symbols."""
    lib, name = lib_id.split(":")
    syms = load_lib(lib)
    s = syms[name]
    ext = find1(s, "extends")
    if ext:
        base = syms[ext[1]]
        out = [Sym("symbol"), lib_id]
        props = {p[1]: p for p in find(s, "property")}
        for e in base[2:]:
            if isinstance(e, list) and e and e[0] == "property" and e[1] in props:
                out.append(props.pop(e[1]))
            elif isinstance(e, list) and e and e[0] == "symbol":
                sub = list(e); sub[1] = e[1].replace(ext[1], name, 1); out.append(sub)
            else:
                out.append(e)
        out.extend(props.values())
        return out
    out = list(s); out[1] = lib_id
    return out


def pins_of(symdef):
    res = []
    def walk(x, unit):
        for e in x:
            if isinstance(e, list) and e and e[0] == "symbol" and isinstance(e[1], str):
                parts = e[1].rsplit("_", 2)
                u = int(parts[-2]) if len(parts) >= 3 and parts[-2].isdigit() else 0
                walk(e, u)
            elif isinstance(e, list) and e and e[0] == "pin":
                at = find1(e, "at"); ln = find1(e, "length")
                hidden = any(isinstance(z, Sym) and z == "hide" for z in e) or \
                    any(isinstance(z, list) and z and z[0] == "hide" and (len(z) < 2 or z[1] in ("yes", Sym("yes"))) for z in e)
                res.append({"num": find1(e, "number")[1], "name": find1(e, "name")[1], "type": str(e[1]),
                            "x": float(at[1]), "y": float(at[2]), "rot": float(at[3]) if len(at) > 3 else 0.0,
                            "len": float(ln[1]) if ln else 2.54, "hidden": hidden, "unit": unit})
    walk(symdef, 0)
    return res



def glabel(net, x, y, ang, just, u):
    """Globales Label: Netzname ohne Blattpräfix, damit Leiterplatte und Schaltplan gleich heißen."""
    return [Sym("global_label"), net, [Sym("shape"), Sym("passive")], [Sym("at"), x, y, ang],
            [Sym("fields_autoplaced"), Sym("yes")],
            [Sym("effects"), [Sym("font"), [Sym("size"), 1.0, 1.0]], [Sym("justify"), just]],
            [Sym("uuid"), u],
            [Sym("property"), "Intersheetrefs", "${INTERSHEET_REFS}", [Sym("at"), x, y, 0],
             [Sym("effects"), [Sym("font"), [Sym("size"), 1.0, 1.0]], [Sym("hide"), Sym("yes")]]]]

def bbox(pins, labels):
    xs = [p["x"] for p in pins] or [0]; ys = [-p["y"] for p in pins] or [0]
    pad = 2.54 + max([len(l) for l in labels] + [4]) * 1.0 + 1.5
    return min(xs) - pad, min(ys) - 5, max(xs) + pad, max(ys) + 6


G = 2.54


def snap(v):
    return round(v / 1.27) * 1.27


def main():
    comps = design.COMPONENTS
    libsyms, items, symbols = {}, [], []
    # Blockreihenfolge und Bereiche (x0, y0, Breite) auf A1 quer (841 x 594 mm)
    blocks = {}
    for c in comps:
        key = (c["domain"] if c["domain"] in "AB" else "X", c["block"])
        blocks.setdefault(key, []).append(c)
    order_A = ["USB-C Eingang", "Quellenwahl und 3,3 V", "RP2040", "USB-A Peripherie", "Modulspeisung", "Modulausgang", "Trennung"]
    columns = {"A": 25.4, "X": 381.0, "B": 469.9}
    widths = {"A": 345.0, "X": 80.0, "B": 345.0}
    texts = []
    for dom in ("A", "X", "B"):
        x0, wmax = columns[dom], widths[dom]
        y = 38.1
        title = {"A": "Domäne A (PC A, Tastaturseite)", "B": "Domäne B (PC B, Mausseite)", "X": "Trennstelle"}[dom]
        texts.append((title, x0, 27.94, 3.0))
        for bname in order_A + ["Mechanik"]:
            group = blocks.get((dom, bname))
            if not group:
                continue
            texts.append((bname, x0, y, 2.0))
            y += 7.62
            cx, rowh = x0, 0
            for c in group:
                lib_id, fp, value = design.PARTS[c["part"]][:3]
                if lib_id not in libsyms:
                    libsyms[lib_id] = flat_symbol(lib_id)
                pins = pins_of(libsyms[lib_id])
                labels = [n for n in c["nets"].values() if n]
                bx0, by0, bx1, by1 = bbox(pins, labels)
                w, h = bx1 - bx0, by1 - by0
                if cx + w > x0 + wmax and cx > x0:
                    cx = x0; y += rowh; rowh = 0
                ox, oy = snap(cx - bx0), snap(y - by0)
                c["_at"] = (ox, oy); c["_pins"] = pins; c["_lib"] = lib_id; c["_fp"] = fp; c["_val"] = value
                cx += w + 2.54; rowh = max(rowh, h)
            y += rowh + 7.62
    # Symbole, Drähte, Labels
    used_pos = {}
    for c in comps:
        ox, oy = c["_at"]
        lib_id = c["_lib"]
        part = design.PARTS[c["part"]]
        mpn, mfr, lcsc = part[3], part[4], part[5]
        su = uid("sym", c["ref"])
        c["_uuid"] = su
        props = [("Reference", c["ref"], ox, oy - 3.81, False), ("Value", c["_val"], ox, oy + 3.81, False),
                 ("Footprint", c["_fp"], ox, oy, True), ("Datasheet", "", ox, oy, True)]
        if mpn:
            props += [("MPN", mpn, ox, oy, True), ("Hersteller", mfr, ox, oy, True), ("LCSC", lcsc, ox, oy, True)]
        sym = [Sym("symbol"), [Sym("lib_id"), lib_id], [Sym("at"), ox, oy, 0], [Sym("unit"), 1],
               [Sym("exclude_from_sim"), Sym("no")], [Sym("in_bom"), Sym("yes" if mpn else "no")],
               [Sym("on_board"), Sym("yes")], [Sym("dnp"), Sym("no")], [Sym("uuid"), su]]
        for k, v, px, py, hide in props:
            eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
            if hide:
                eff.append([Sym("hide"), Sym("yes")])
            sym.append([Sym("property"), k, v, [Sym("at"), px, py, 0], eff])
        seen_pin = set()
        for p in c["_pins"]:
            if p["unit"] not in (0, 1):
                continue
            if p["num"] in seen_pin:
                continue
            seen_pin.add(p["num"])
            sym.append([Sym("pin"), p["num"], [Sym("uuid"), uid("pin", c["ref"], p["num"])]])
        sym.append([Sym("instances"), [Sym("project"), design.PROJECT,
                    [Sym("path"), "/" + ROOT_UUID, [Sym("reference"), c["ref"]], [Sym("unit"), 1]]]])
        symbols.append(sym)
        for p in c["_pins"]:
            if p["unit"] not in (0, 1):
                continue
            net = c["nets"].get(p["num"], "__missing__")
            px, py = ox + p["x"], oy - p["y"]
            # Pin zeigt von (px,py) Richtung Körper mit Winkel rot; Stummel in Gegenrichtung
            ang = math.radians(p["rot"])
            dx, dy = -round(math.cos(ang)), round(math.sin(ang))
            key = (round(px, 2), round(py, 2))
            if key in used_pos:
                if used_pos[key] != net:
                    raise SystemExit(f"Gestapelte Pins mit verschiedenen Netzen an {c['ref']}: {used_pos[key]} / {net}")
                continue
            used_pos[key] = net
            if net == "__missing__":
                if p["type"] == "no_connect" or p["hidden"]:
                    continue
                raise SystemExit(f"{c['ref']} Pin {p['num']} ({p['name']}) fehlt in design.py")
            if net is None:
                items.append([Sym("no_connect"), [Sym("at"), px, py], [Sym("uuid"), uid("nc", c["ref"], p["num"])]])
                continue
            ex, ey = px + dx * G, py + dy * G
            items.append([Sym("wire"), [Sym("pts"), [Sym("xy"), px, py], [Sym("xy"), ex, ey]],
                          [Sym("stroke"), [Sym("width"), 0], [Sym("type"), Sym("default")]],
                          [Sym("uuid"), uid("w", c["ref"], p["num"])]])
            lang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[(dx, dy)]
            just = Sym("right") if lang in (180, 270) else Sym("left")
            items.append(glabel(net, ex, ey, lang, just, uid("l", c["ref"], p["num"])))
    # PWR_FLAGs
    fx, fy = 393.7, 520.7
    if "power:PWR_FLAG" not in libsyms:
        libsyms["power:PWR_FLAG"] = flat_symbol("power:PWR_FLAG")
    texts.append(("Versorgungsmarken (ERC)", fx, fy - 10.16, 2.0))
    for i, net in enumerate(design.PWR_FLAGS):
        x = fx + (i % 2) * 30.48; y = fy + (i // 2) * 15.24
        ref = f"#FLG{i + 1:02d}"
        symbols.append([Sym("symbol"), [Sym("lib_id"), "power:PWR_FLAG"], [Sym("at"), x, y, 0], [Sym("unit"), 1],
                        [Sym("exclude_from_sim"), Sym("no")], [Sym("in_bom"), Sym("yes")], [Sym("on_board"), Sym("yes")],
                        [Sym("dnp"), Sym("no")], [Sym("uuid"), uid("flg", net)],
                        [Sym("property"), "Reference", ref, [Sym("at"), x, y - 5, 0], [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]], [Sym("hide"), Sym("yes")]]],
                        [Sym("property"), "Value", "PWR_FLAG", [Sym("at"), x, y - 3.5, 0], [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]],
                        [Sym("property"), "Footprint", "", [Sym("at"), x, y, 0], [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]], [Sym("hide"), Sym("yes")]]],
                        [Sym("property"), "Datasheet", "", [Sym("at"), x, y, 0], [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]], [Sym("hide"), Sym("yes")]]],
                        [Sym("pin"), "1", [Sym("uuid"), uid("flgpin", net)]],
                        [Sym("instances"), [Sym("project"), design.PROJECT, [Sym("path"), "/" + ROOT_UUID, [Sym("reference"), ref], [Sym("unit"), 1]]]]])
        items.append([Sym("wire"), [Sym("pts"), [Sym("xy"), x, y], [Sym("xy"), x, y + G]],
                      [Sym("stroke"), [Sym("width"), 0], [Sym("type"), Sym("default")]], [Sym("uuid"), uid("flgw", net)]])
        items.append(glabel(net, x, y + G, 270, Sym("right"), uid("flgl", net)))
    for i, (t, x, y, s) in enumerate(texts):
        items.append([Sym("text"), t, [Sym("exclude_from_sim"), Sym("no")], [Sym("at"), x, y, 0],
                      [Sym("effects"), [Sym("font"), [Sym("size"), s, s], [Sym("bold"), Sym("yes")]], [Sym("justify"), Sym("left"), Sym("bottom")]],
                      [Sym("uuid"), uid("txt", i)]])
    notes = [
        "Erzeugt aus hw/design.py (tools/gen_sch.py). Netzlabels verbinden gleichnamige Netze; A_* und GND_A gehören zu Domäne A, B_* und GND_B zu Domäne B.",
        "Energie A->B: A_VBUS -> U108 (MOD_EN) -> PS301 -> B_MODOUT -> U209 (5,0-V-Begrenzer) -> B_AUX -> U202 VIN2. Gegenrichtung entsprechend über PS302.",
        "Jedes Isolationsmodul wird nur aus dem eigenen PC-Eingang (d_VBUS) gespeist, nie aus d_SYS: keine Selbstspeiseschleife.",
        "Seitenerkennung der Firmware wie Upstream: Domäne A nutzt GPIO12/13 zum ISO7721, bei Domäne B bleibt GPIO13 offen.",
    ]
    for i, t in enumerate(notes):
        items.append([Sym("text"), t, [Sym("exclude_from_sim"), Sym("no")], [Sym("at"), 25.4, 560 + i * 5.08, 0],
                      [Sym("effects"), [Sym("font"), [Sym("size"), 1.5, 1.5]], [Sym("justify"), Sym("left"), Sym("bottom")]],
                      [Sym("uuid"), uid("note", i)]])
    sch = [Sym("kicad_sch"), [Sym("version"), 20250114], [Sym("generator"), "eeschema"], [Sym("generator_version"), "9.0"],
           [Sym("uuid"), ROOT_UUID], [Sym("paper"), "A1"],
           [Sym("title_block"), [Sym("title"), "DeskHop-C – zwei RP2040, USB-C, Versorgung aus einem PC"],
            [Sym("date"), "2026-12-10"], [Sym("rev"), design.REVISION],
            [Sym("comment"), 1, "Grundlage: github.com/hrvach/deskhop (GPL-3.0). Digitaler Entwurf, nicht am Gerät gemessen."]],
           [Sym("lib_symbols")] + list(libsyms.values())]
    sch += items + symbols
    sch += [[Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]], [Sym("embedded_fonts"), Sym("no")]]
    out = os.path.join(ROOT, "hw", "deskhop-c.kicad_sch")
    open(out, "w").write(dump(sch) + "\n")
    print("geschrieben:", out, "Symbole:", len(symbols), "Elemente:", len(items))


if __name__ == "__main__":
    main()
