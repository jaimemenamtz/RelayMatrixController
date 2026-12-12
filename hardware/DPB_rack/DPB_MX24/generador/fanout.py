"""Connect SMD pads of a plane net (e.g. GNDA on In1) to the plane with a short track + via.
usage: fanout.py board.kicad_pcb NET"""
import sys, math, heapq, itertools
NET = sys.argv[2]
sys.argv = [sys.argv[0], sys.argv[1]]
import numpy as np
import finish_route as R
import pcbnew
b = R.b
b.BuildConnectivity()
ni = b.FindNet(NET); code = ni.GetNetCode()
infl = R.CLR + R.TRACK_W / 2
obst = R.obstacles(code, infl)[pcbnew.F_Cu]
allcu = [L for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu) if b.IsLayerEnabled(L)]
vm = R.obstacles(code, R.CLR + R.VIA_D / 2, allcu)
viaok = np.ones(obst.shape, bool)
for L in allcu:
    if L == pcbnew.In1_Cu:
        continue            # the plane itself is this net
    viaok &= (vm[L] == 0)

def connected_to_plane(pad):
    # pad touches a via/track of the net that reaches a via, or is a through-hole pad
    return pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH

# own-net copper on F (tracks/vias) to detect pads already fanned out
own_vias = [t for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetCode() == code]
def pad_has_via(pad):
    comps = R.components(code)
    for grp in comps:
        if pad in grp or any(it is pad for it in grp):
            return any(isinstance(it, pcbnew.PCB_VIA) or (isinstance(it, pcbnew.PAD) and it.GetAttribute() == pcbnew.PAD_ATTRIB_PTH) for it in grp)
    return False

comps = R.components(code)
added = fails = 0
for grp in comps:
    if any(isinstance(it, pcbnew.PCB_VIA) or (isinstance(it, pcbnew.PAD) and it.GetAttribute() == pcbnew.PAD_ATTRIB_PTH) for it in grp):
        continue
    pads = [it for it in grp if isinstance(it, pcbnew.PAD)]
    if not pads:
        continue
    pad = pads[0]
    c = pad.GetPosition(); px, py = pcbnew.ToMM(c.x), pcbnew.ToMM(c.y)
    sx, sy = R.to_cell(px, py)
    obst[sy, sx] = 0
    # Dijkstra on F.Cu until a cell where a via fits
    best = {(sx, sy): 0.0}; prev = {}; cnt = itertools.count(); h = [(0.0, next(cnt), (sx, sy))]
    goal = None
    while h:
        d, _, (x, y) = heapq.heappop(h)
        if d > 9.0 / R.G:
            break
        if viaok[y, x] and math.hypot(x - sx, y - sy) * R.G > 0.6:
            goal = (x, y); break
        for dx, dy, cc in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)):
            nx, ny = x + dx, y + dy
            if obst[ny, nx]:
                continue
            nd = d + cc
            if nd < best.get((nx, ny), 1e18):
                best[(nx, ny)] = nd; prev[(nx, ny)] = (x, y); heapq.heappush(h, (nd, next(cnt), (nx, ny)))
    if goal is None:
        print('  sin lugar para via:', pad.GetParent().GetReference(), pad.GetNumber()); fails += 1; continue
    path = [goal]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    path = path[::-1]
    pts = R.simplify([(x, y, 0) for x, y in path])
    coords = [R.to_mm(p[0], p[1]) for p in pts]; coords[0] = (px, py)
    for a, q in zip(coords, coords[1:]):
        if a == q:
            continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(R.iu(a[0]), R.iu(a[1]))); t.SetEnd(pcbnew.VECTOR2I(R.iu(q[0]), R.iu(q[1])))
        t.SetWidth(R.iu(0.3)); t.SetLayer(pcbnew.F_Cu); t.SetNet(ni); b.Add(t)
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(R.iu(coords[-1][0]), R.iu(coords[-1][1])))
    v.SetWidth(R.iu(R.VIA_D)); v.SetDrill(R.iu(R.VIA_DRILL)); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(ni); b.Add(v)
    # block this via + track for the next pads
    import cv2
    vx, vy = goal; cv2.circle(viaok.view(np.uint8), (vx, vy), int((R.VIA_D + R.CLR) / R.G), 0, -1)
    for x, y in path:
        cv2.circle(obst, (x, y), int((R.TRACK_W + R.CLR) / R.G), 1, -1)
    for x, y in path[-3:]:
        pass
    added += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(R.PCB, b)
b2 = pcbnew.LoadBoard(R.PCB); b2.BuildConnectivity()
print(f'vias agregadas {added}, fallas {fails}, sin conectar {b2.GetConnectivity().GetUnconnectedCount(True)}')
