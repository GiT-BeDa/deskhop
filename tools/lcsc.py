#!/usr/bin/env python3
"""LCSC-Abfrage: Preisstaffel, Lager, Bauform. Nur lesend.
Aufruf: lcsc.py C2040 [C...]   |   lcsc.py -s "Suchbegriff"
"""
import json, sys, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (parts-check)"}
def get(url, data=None):
    req = urllib.request.Request(url, headers={**UA, "Content-Type": "application/json"}, data=data)
    return json.load(urllib.request.urlopen(req, timeout=30))
def detail(c):
    r = get(f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}")["result"]
    if not r: return {"lcsc": c, "error": "nicht gefunden"}
    return {"lcsc": c, "mpn": r.get("productModel"), "brand": r.get("brandNameEn"), "pkg": r.get("encapStandard"),
            "stock": r.get("stockNumber"), "minbuy": r.get("minBuyNumber"),
            "prices": [(p["ladder"], p["usdPrice"]) for p in (r.get("productPriceList") or [])],
            "desc": r.get("productIntroEn") or r.get("productNameEn")}
def search(q):
    body = json.dumps({"keyword": q, "currentPage": 1, "pageSize": 15}).encode()
    try:
        r = get("https://wmsc.lcsc.com/ftps/wm/search/v2/global", body)
    except Exception as e:
        r = get("https://wmsc.lcsc.com/ftps/wm/search/global?keyword=" + urllib.parse.quote(q))
    res = r.get("result") or {}
    lst = (res.get("productSearchResultVO") or {}).get("productList") or res.get("productList") or []
    out = []
    for p in lst:
        out.append({"lcsc": p.get("productCode"), "mpn": p.get("productModel"), "brand": p.get("brandNameEn"),
                    "pkg": p.get("encapStandard"), "stock": p.get("stockNumber"),
                    "p1": (p.get("productPriceList") or [{}])[0].get("usdPrice")})
    return out
if __name__ == "__main__":
    if sys.argv[1] == "-s":
        for x in search(sys.argv[2]): print(json.dumps(x, ensure_ascii=False))
    else:
        for c in sys.argv[1:]: print(json.dumps(detail(c), ensure_ascii=False))
