#!/usr/bin/env python3
"""JLCPCB-Teilesuche (nur lesend): Code, MPN, Bauform, basic/extended, Lager, Preise.
Aufruf: jlc.py "Suchbegriff" [Anzahl]"""
import json, sys, urllib.request
def search(q, n=15):
    body = json.dumps({"keyword": q, "currentPage": 1, "pageSize": n}).encode()
    req = urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",
        data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    L = ((d.get("data") or {}).get("componentPageInfo") or {}).get("list") or []
    return [{"c": x.get("componentCode"), "mpn": x.get("componentModelEn"), "pkg": x.get("componentSpecificationEn"),
             "lib": x.get("componentLibraryType"), "pref": x.get("preferredComponentFlag"), "stock": x.get("stockCount"),
             "brand": x.get("componentBrandEn"), "desc": (x.get("describe") or "")[:90],
             "price": [(p.get("startNumber"), p.get("productPrice")) for p in (x.get("componentPrices") or [])][:3]} for x in L]
if __name__ == "__main__":
    for x in search(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15):
        print(f'{x["c"]:9} {x["lib"]:6} {"P" if x["pref"] else " "} {str(x["stock"]):>7} {x["mpn"][:28]:28} {x["pkg"][:18]:18} {x["price"][:2]} | {x["desc"]}')
