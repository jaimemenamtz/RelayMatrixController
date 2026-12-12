"""Route a board: export DSN without zones/tracks, run Freerouting 1.9, import the SES, refill zones.
usage: route_board.py board.kicad_pcb [passes]"""
import sys, os, subprocess, re
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexp import parse, find

PCB = os.path.abspath(sys.argv[1])
PASSES = sys.argv[2] if len(sys.argv) > 2 else '100'
work = os.path.join(os.path.dirname(PCB), '_route'); os.makedirs(work, exist_ok=True)
dsn, ses = os.path.join(work, 'in.dsn'), os.path.join(work, 'out.ses')
GRAVE = []

b = pcbnew.LoadBoard(PCB)
for t in list(b.GetTracks()):
    t.SetLocked(True)          # pre-placed fanout: keep it fixed
for z in list(b.Zones()):
    if not z.GetIsRuleArea() and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
        b.Remove(z); GRAVE.append(z)
assert pcbnew.ExportSpecctraDSN(b, dsn)
if os.path.exists(ses):
    os.remove(ses)
log = open(os.path.join(work, 'fr.log'), 'w')
subprocess.run(['xvfb-run', '-a', 'java', '-jar', '/opt/freerouting/fr19.jar', '-de', dsn, '-do', ses, '-mp', PASSES],
               stdout=log, stderr=subprocess.STDOUT, timeout=2700)
assert os.path.exists(ses), 'no SES'

b = pcbnew.LoadBoard(PCB)
for t in list(b.GetTracks()):
    if not t.IsLocked():           # locked = pre-placed fanout, not in the SES
        b.Remove(t); GRAVE.append(t)
T = parse(open(ses).read())[0]
res = find(find(T, 'routes')[0], 'resolution')[0]
U = 1e-3 / float(res[2]) if str(res[1]) == 'um' else None   # mm per unit
def V(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(float(x) * U), pcbnew.FromMM(-float(y) * U))
LAY = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu}
nw = nv = 0
for net in find(find(find(T, 'routes')[0], 'network_out')[0], 'net'):
    ni = b.FindNet(str(net[1]))
    for w in find(net, 'wire'):
        p = find(w, 'path')[0]
        lay, width, pts = LAY[str(p[1])], float(p[2]) * U, p[3:]
        pts = [V(pts[i], pts[i + 1]) for i in range(0, len(pts) - 1, 2)]
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(lay); t.SetNet(ni); b.Add(t); nw += 1
    for v in find(net, 'via'):
        dia, drill = map(int, re.search(r'_(\d+):(\d+)_um', str(v[1])).groups())
        via = pcbnew.PCB_VIA(b); via.SetPosition(V(v[2], v[3]))
        via.SetWidth(pcbnew.FromMM(dia / 1000)); via.SetDrill(pcbnew.FromMM(drill / 1000))
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); via.SetNet(ni); b.Add(via); nv += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
b = pcbnew.LoadBoard(PCB); b.BuildConnectivity()
print('segmentos', nw, 'vias', nv, 'sin conectar', b.GetConnectivity().GetUnconnectedCount(True))
