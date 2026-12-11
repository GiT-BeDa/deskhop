# Rev. C3, einmalige Handnacharbeit nach Lauf var_c3c/v25: Masse-Teilfläche an U101 Pin 2 anbinden.
# Aufruf im Container: python3 tools/nacharbeit_c3_u101.py <platine>. Bricht ab, wenn die erwartete A_UDP-Leitung fehlt.
import sys, pcbnew
sys.path.insert(0, "/p/tools")
from router import VIA_D, VIA_DRILL
pcb = sys.argv[1]
b = pcbnew.LoadBoard(pcb)
O = 50.0
M = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x + O), pcbnew.FromMM(y + O))
def near(p, x, y): return abs(pcbnew.ToMM(p.x) - O - x) < 0.01 and abs(pcbnew.ToMM(p.y) - O - y) < 0.01
hit = [t for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == "A_UDP" and t.GetLayer() == pcbnew.B_Cu
       and ((near(t.GetStart(), 8.425, 10.225) and near(t.GetEnd(), 8.975, 11.975)) or (near(t.GetEnd(), 8.425, 10.225) and near(t.GetStart(), 8.975, 11.975)))]
assert len(hit) == 1, hit
net_udp = hit[0].GetNet(); w = hit[0].GetWidth()
b.Delete(hit[0])
def trk(L, a, c, net, width):
    t = pcbnew.PCB_TRACK(b); t.SetStart(M(*a)); t.SetEnd(M(*c)); t.SetLayer(L); t.SetNet(net); t.SetWidth(width); b.Add(t)
trk(pcbnew.B_Cu, (8.425, 10.225), (8.425, 11.6), net_udp, w)
trk(pcbnew.B_Cu, (8.425, 11.6), (8.975, 11.975), net_udp, w)
gnd = b.FindNet("GND_A")
v = pcbnew.PCB_VIA(b); v.SetPosition(M(9.0, 11.0)); v.SetWidth(pcbnew.FromMM(VIA_D)); v.SetDrill(pcbnew.FromMM(VIA_DRILL)); v.SetNet(gnd); b.Add(v)
trk(pcbnew.F_Cu, (8.2, 11.0), (9.0, 11.0), gnd, pcbnew.FromMM(0.25))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print("ok", VIA_D, VIA_DRILL)
