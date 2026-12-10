#!/usr/bin/env python3
"""Ausschnitt der Leiterplatte als PNG (Prüfhilfe): plotgeo.py x0 y0 x1 y1 out.png [scale]"""
import json, sys
from PIL import Image, ImageDraw
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]; S=float(sys.argv[6]) if len(sys.argv)>6 else 60
d=json.load(open("build/geo.json"))
W,H=int((x1-x0)*S),int((y1-y0)*S)
P=lambda x,y:((x-x0)*S,(y-y0)*S)
imgs=[]
for L in (0,1):
    im=Image.new("RGB",(W,H),(20,20,20)); dr=ImageDraw.Draw(im)
    for l,pts,net in d["zone"]:
        if l==L: dr.polygon([P(*p) for p in pts],fill=(20,20,20) if net=="HOLE" else ((40,90,40) if net=="GND_A" else (40,40,110)))
    for l,xa,ya,xb,yb,w,net in d["trk"]:
        if l==L:
            c=(230,200,60) if net.startswith("GND") else (200,80,60)
            dr.line([P(xa,ya),P(xb,yb)],fill=c,width=max(1,int(w*S)))
            r=w*S/2; 
            for (x,y) in ((xa,ya),(xb,yb)):
                X,Y=P(x,y); dr.ellipse([X-r,Y-r,X+r,Y+r],fill=c)
    for ls,pts,net,name in d["pad"]:
        if L in ls: dr.polygon([P(*p) for p in pts],fill=(230,200,60) if net.startswith("GND") else (180,180,180))
    for x,y,w,net in d["via"]:
        X,Y=P(x,y); r=w*S/2; dr.ellipse([X-r,Y-r,X+r,Y+r],fill=(255,255,0) if net.startswith("GND") else (255,255,255))
    for ls,pts,net,name in d["pad"]:
        if L in ls:
            cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
            if x0<cx<x1 and y0<cy<y1: dr.text(P(cx,cy),name,fill=(0,0,0))
    dr.text((5,5),"F.Cu" if L==0 else "B.Cu",fill=(255,255,255))
    imgs.append(im)
o=Image.new("RGB",(2*W+10,H),(255,255,255)); o.paste(imgs[0],(0,0)); o.paste(imgs[1],(W+10,0)); o.save(out)
