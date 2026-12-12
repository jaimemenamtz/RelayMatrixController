"""Close the unconnected items left by Freerouting with a small grid A* router (2 layers)."""
import sys, math, heapq, itertools
import numpy as np, cv2, pcbnew

PCB = sys.argv[1]
G = 0.05                       # grid, mm
TRACK_W, VIA_D, VIA_DRILL = 0.25, 0.6, 0.3
CLR = 0.16                      # clearance used by the router (rule: 0.15)
EDGE = 0.4
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)
VIA_COST = 25.0
GRAVE = []
BOX_MARGIN = 35.0

b = pcbnew.LoadBoard(PCB)
bb = b.GetBoardEdgesBoundingBox()
X0, Y0 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
W = int(math.ceil(pcbnew.ToMM(bb.GetWidth()) / G)) + 1
H = int(math.ceil(pcbnew.ToMM(bb.GetHeight()) / G)) + 1

def to_cell(x, y):
    return int(round((x - X0) / G)), int(round((y - Y0) / G))

def to_mm(cx, cy):
    return X0 + cx * G, Y0 + cy * G

def iu(mm):
    return pcbnew.FromMM(mm)

def copper_items():
    for fp in b.GetFootprints():
        for p in fp.Pads():
            yield p
    for t in b.GetTracks():
        yield t

def fill_poly(mask, ps):
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        pts = np.array([[(pcbnew.ToMM(ol.CPoint(j).x) - X0) / G, (pcbnew.ToMM(ol.CPoint(j).y) - Y0) / G]
                        for j in range(ol.PointCount())], np.float64)
        if len(pts) >= 3:
            cv2.fillPoly(mask, [np.round(pts * 4).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=2)

def item_on(item, layer):
    return item.IsOnLayer(layer)

def obstacles(netcode, infl, layers=None):
    masks = {}
    for L in (layers or LAYERS):
        m = np.zeros((H, W), np.uint8)
        for it in copper_items():
            if it.GetNetCode() == netcode and netcode != 0:
                continue
            if not item_on(it, L) and not (isinstance(it, pcbnew.PAD) and it.GetDrillSizeX() > 0):
                continue
            if isinstance(it, pcbnew.PAD):
                ps = pcbnew.SHAPE_POLY_SET()
                it.TransformShapeToPolygon(ps, L if item_on(it, L) else LAYERS[0], iu(infl), iu(0.01))
                fill_poly(m, ps)
            elif isinstance(it, pcbnew.PCB_VIA):
                c = it.GetPosition(); cx, cy = to_cell(pcbnew.ToMM(c.x), pcbnew.ToMM(c.y))
                cv2.circle(m, (cx, cy), int(math.ceil((pcbnew.ToMM(it.GetWidth()) / 2 + infl) / G)), 1, -1)
            else:
                s0, e0 = it.GetStart(), it.GetEnd()
                p0 = to_cell(pcbnew.ToMM(s0.x), pcbnew.ToMM(s0.y)); p1 = to_cell(pcbnew.ToMM(e0.x), pcbnew.ToMM(e0.y))
                r = int(math.ceil((pcbnew.ToMM(it.GetWidth()) / 2 + infl) / G))
                cv2.line(m, p0, p1, 1, 2 * r + 1)
                cv2.circle(m, p0, r, 1, -1); cv2.circle(m, p1, r, 1, -1)
            if isinstance(it, pcbnew.PAD) and it.GetDrillSizeX() > 0 and not item_on(it, L):
                pass
        # holes of NPTH / any drill on both layers
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetDrillSizeX() > 0 and (p.GetNetCode() != netcode or netcode == 0):
                    c = p.GetPosition(); r = pcbnew.ToMM(max(p.GetDrillSizeX(), p.GetDrillSizeY())) / 2 + infl
                    cx, cy = to_cell(pcbnew.ToMM(c.x), pcbnew.ToMM(c.y))
                    cv2.circle(m, (cx, cy), int(math.ceil(r / G)), 1, -1)
        # rule areas (keepouts)
        for z in b.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowTracks() and z.IsOnLayer(L):
                ps = z.Outline().CloneDropTriangulation() if hasattr(z.Outline(), 'CloneDropTriangulation') else z.Outline()
                km = np.zeros_like(m); fill_poly(km, ps)
                k = int(math.ceil((infl + 0.05) / G)) * 2 + 1
                m |= cv2.dilate(km, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        e = int(math.ceil((EDGE + infl - CLR) / G))
        m[:e, :] = 1; m[-e:, :] = 1; m[:, :e] = 1; m[:, -e:] = 1
        masks[L] = m
    return masks

def item_points(it):
    if isinstance(it, pcbnew.PAD):
        c = it.GetPosition()
        return [((pcbnew.ToMM(c.x), pcbnew.ToMM(c.y)), [L for L in LAYERS if it.IsOnLayer(L)])]
    if isinstance(it, pcbnew.PCB_VIA):
        c = it.GetPosition()
        return [((pcbnew.ToMM(c.x), pcbnew.ToMM(c.y)), list(LAYERS))]
    s, e = it.GetStart(), it.GetEnd()
    return [((pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), [it.GetLayer()]), ((pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)), [it.GetLayer()])]

class Island:
    def __init__(self, chain, layer):
        self.chain, self.layer = chain, layer
def zone_islands(netcode):
    out = []
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetCode() != netcode:
            continue
        for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            if not b.IsLayerEnabled(L) or not z.IsOnLayer(L):
                continue
            fp = z.GetFilledPolysList(L)
            for i in range(fp.OutlineCount()):
                out.append(Island(fp.Outline(i), L))
    return out
def touches_island(it, isl):
    if not it.IsOnLayer(isl.layer):
        return False
    for (p, ls) in item_points(it):
        if isl.chain.PointInside(pcbnew.VECTOR2I(iu(p[0]), iu(p[1]))):
            return True
    return False

def components(netcode):
    items = [it for it in copper_items() if it.GetNetCode() == netcode]
    isl = zone_islands(netcode)
    parent = list(range(len(items)))
    def f(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    def u(i, j):
        parent[f(i)] = f(j)
    for i, a in enumerate(items):
        for j in range(i + 1, len(items)):
            bi = items[j]
            ALL = [L for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu) if b.IsLayerEnabled(L)]
            if any(a.IsOnLayer(L) and bi.IsOnLayer(L) for L in ALL):
                for L in ALL:
                    if a.IsOnLayer(L) and bi.IsOnLayer(L):
                        sa = a.GetEffectiveShape(L); sb = bi.GetEffectiveShape(L)
                        if sa.Collide(sb, 0):
                            u(i, j); break
    for zi in isl:
        hit = [i for i, it in enumerate(items) if touches_island(it, zi)]
        for i in hit[1:]:
            u(hit[0], i)
    groups = {}
    for i, it in enumerate(items):
        groups.setdefault(f(i), []).append(it)
    gl = list(groups.values())
    # a net with a filled inner-layer plane: every group holding a via or a through-hole pad is joined by the plane
    plane = any((not z.GetIsRuleArea()) and z.GetNetCode() == netcode and z.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu) for z in b.Zones())
    if plane:
        joined = [g for g in gl if any(isinstance(it, pcbnew.PCB_VIA) or (isinstance(it, pcbnew.PAD) and it.GetAttribute() == pcbnew.PAD_ATTRIB_PTH) for it in g)]
        rest = [g for g in gl if g not in joined]
        if joined:
            gl = [sum(joined, [])] + rest
    return gl

def astar(starts, goals, obst, viaok, box):
    x0, y0, x1, y1 = box
    goalset = set(goals)
    gx = sum(g[0] for g in goals) / len(goals); gy = sum(g[1] for g in goals) / len(goals)
    def h(x, y):
        dx, dy = abs(x - gx), abs(y - gy)
        return max(dx, dy) + 0.414 * min(dx, dy)
    openh = []; best = {}; prev = {}
    cnt = itertools.count()
    for s in starts:
        best[s] = 0.0; heapq.heappush(openh, (h(s[0], s[1]), next(cnt), s))
    D = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    n = 0
    while openh:
        _, _, cur = heapq.heappop(openh)
        x, y, l = cur
        if cur in goalset:
            path = [cur]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1], n
        n += 1
        if n > 8_000_000:
            return None, n
        g0 = best[cur]
        for dx, dy, c in D:
            nx, ny = x + dx, y + dy
            if nx < x0 or ny < y0 or nx > x1 or ny > y1:
                continue
            nb = (nx, ny, l)
            if obst[l][ny, nx] and nb not in goalset:
                continue
            ng = g0 + c
            if ng < best.get(nb, 1e18):
                best[nb] = ng; prev[nb] = cur
                heapq.heappush(openh, (ng + h(nx, ny), next(cnt), nb))
        if viaok[y, x]:
            nb = (x, y, 1 - l)
            ng = g0 + VIA_COST
            if ng < best.get(nb, 1e18):
                best[nb] = ng; prev[nb] = cur
                heapq.heappush(openh, (ng + h(x, y), next(cnt), nb))
    return None, n

def simplify(path):
    out = [path[0]]
    for i in range(1, len(path) - 1):
        a, p, c = out[-1], path[i], path[i + 1]
        if p[2] != a[2] or p[2] != c[2]:
            out.append(p); continue
        d1 = (p[0] - a[0], p[1] - a[1]); d2 = (c[0] - p[0], c[1] - p[1])
        n1 = max(abs(d1[0]), abs(d1[1])) or 1; n2 = max(abs(d2[0]), abs(d2[1])) or 1
        if (d1[0] * n2 != d2[0] * n1) or (d1[1] * n2 != d2[1] * n1):
            out.append(p)
    out.append(path[-1])
    return out

def route_net(netcode, name):
    comps = components(netcode)
    if len(comps) < 2:
        return 0, 0
    infl = CLR + TRACK_W / 2
    obst_m = obstacles(netcode, infl)
    allcu = [L for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu) if b.IsLayerEnabled(L)]
    via_m = obstacles(netcode, CLR + VIA_D / 2, allcu)
    viaok = np.ones((H, W), bool)
    for L in allcu:
        viaok &= (via_m[L] == 0)
    obst = [obst_m[LAYERS[0]], obst_m[LAYERS[1]]]
    done = fails = 0
    main = comps[0]
    rest = comps[1:]
    while rest:
        # nearest pair of points between the main group and any other group
        bestp = None
        for gi, grp in enumerate(rest):
            for a in main:
                for (pa, la) in item_points(a):
                    la = [L for L in la if L in LAYERS]
                    if not la:
                        continue
                    for bi in grp:
                        for (pb, lb) in item_points(bi):
                            lb = [L for L in lb if L in LAYERS]
                            if not lb:
                                continue
                            d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                            if bestp is None or d < bestp[0]:
                                bestp = (d, gi, pa, la, pb, lb)
        if bestp is None:
            main = main + rest.pop(0); continue
        d, gi, pa, la, pb, lb = bestp
        sa, sb = to_cell(*pa), to_cell(*pb)
        starts = [(sa[0], sa[1], LAYERS.index(L)) for L in la]
        goals = [(sb[0], sb[1], LAYERS.index(L)) for L in lb]
        for (x, y, l) in starts:
            obst[l][y, x] = 0
        m = int(BOX_MARGIN / G)
        box = (max(0, min(sa[0], sb[0]) - m), max(0, min(sa[1], sb[1]) - m), min(W - 1, max(sa[0], sb[0]) + m), min(H - 1, max(sa[1], sb[1]) + m))
        path, n = astar(starts, goals, obst, viaok, box)
        if path is None:
            print(f'  FALLA {name}: {pa} -> {pb} ({n} nodos)'); fails += 1
            main = main + rest.pop(gi)
            continue
        pts = simplify(path)
        ni = b.FindNet(name)
        coords = [to_mm(p[0], p[1]) for p in pts]
        coords[0] = pa; coords[-1] = pb
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            if p[2] != q[2]:
                v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(iu(coords[i][0]), iu(coords[i][1])))
                v.SetWidth(iu(VIA_D)); v.SetDrill(iu(VIA_DRILL)); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(ni); b.Add(v)
                continue
            if coords[i] == coords[i + 1]:
                continue
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(iu(coords[i][0]), iu(coords[i][1])))
            t.SetEnd(pcbnew.VECTOR2I(iu(coords[i + 1][0]), iu(coords[i + 1][1])))
            t.SetWidth(iu(TRACK_W)); t.SetLayer(LAYERS[p[2]]); t.SetNet(ni); b.Add(t)
        print(f'  {name}: {d:.1f} mm, {len(pts)-1} tramos, {n} nodos')
        done += 1
        main = main + rest.pop(gi)
    return done, fails

def remove_dangling():
    """remove tracks with both ends free and vias touching nothing of their net (Freerouting leftovers)"""
    removed = 0
    changed = True
    while changed:
        changed = False
        bynet = {}
        for it in copper_items():
            bynet.setdefault(it.GetNetCode(), []).append(it)
        for t in list(b.GetTracks()):
            hits = []
            for (p, ls) in item_points(t):
                pv = pcbnew.VECTOR2I(iu(p[0]), iu(p[1]))
                hit = False
                for it in bynet.get(t.GetNetCode(), []):
                    if it is t:
                        continue
                    if any(it.IsOnLayer(L) and it.GetEffectiveShape(L).Collide(pcbnew.SEG(pv, pv), iu(0.01)) for L in ls):
                        hit = True; break
                hits.append(hit)
            if not any(hits):
                b.Remove(t); GRAVE.append(t); removed += 1; changed = True
    return removed

if __name__ == '__main__':
    b.BuildConnectivity()
    before = b.GetConnectivity().GetUnconnectedCount(True)
    print('sin conectar antes:', before)
    print('restos eliminados:', remove_dangling())
    import re as _re, tempfile
    rpt = tempfile.mktemp(suffix='.rpt')
    pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
    bad = set(_re.findall(r'\[unconnected_items\][^\n]*\n[^\n]*\n[^\n]*\[([^\]]+)\]', open(rpt).read()))
    nets = {}
    for code, ni in b.GetNetInfo().NetsByNetcode().items():
        if ni.GetNetname() in bad:
            nets[code] = ni.GetNetname()
    print('redes a completar:', list(nets.values()))
    tot_f = 0
    for code, name in nets.items():
        d, f = route_net(code, name); tot_f += f
    for z in b.Zones():
        z.UnFill() if hasattr(z, 'UnFill') else None
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)
    b = pcbnew.LoadBoard(PCB); b.BuildConnectivity()
    print('sin conectar despues:', b.GetConnectivity().GetUnconnectedCount(True), 'fallas:', tot_f)
