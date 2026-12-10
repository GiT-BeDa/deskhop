#!/usr/bin/env python3
"""Bestückungsflächen aus build/boxes.json (gen_pcb.py) als Bild: plot_boxes.py out.png [x0 x1]"""
import json, sys
from PIL import Image, ImageDraw
b = json.load(open("build/boxes.json")); out = sys.argv[1]
x0, x1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, 60)
S = 22; W, H = int((x1 - x0) * S), 54 * S
im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
for x in range(int(x0), int(x1) + 1):
    d.line([((x - x0) * S, 0), ((x - x0) * S, H)], fill=(235, 235, 235) if x % 5 else (190, 190, 190))
for y in range(0, 55):
    d.line([(0, y * S), (W, y * S)], fill=(235, 235, 235) if y % 5 else (190, 190, 190))
d.rectangle([((28 - x0) * S, 0), ((32 - x0) * S, H)], fill=(255, 230, 230))
for r, a0, b0, a1, b1 in b:
    if a1 < x0 or a0 > x1: continue
    col = (40, 120, 40) if r[-3:-2] == "2" and r[:1] in "UCRYT" else (60, 60, 160)
    d.rectangle([((a0 - x0) * S, b0 * S), ((a1 - x0) * S, b1 * S)], outline=col, width=2)
    d.text(((a0 - x0) * S + 2, b0 * S + 2), r, fill=(0, 0, 0))
im.save(out)
