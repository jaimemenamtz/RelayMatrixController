import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexp import parse, find

NET, OUT = sys.argv[1], sys.argv[2]
FPLIB = '/usr/share/kicad/footprints'
OX, OY = 50.0, 50.0
W, H = 160.0, 100.0

def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

t = parse(open(NET).read())[0]
board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)   # solid GNDA plane, no tracks
netmap, pinnet = {}, {}
for n in find(find(t, 'nets')[0], 'net'):
    name = str(find(n, 'name')[0][1])
    ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); netmap[name] = ni
    for node in find(n, 'node'):
        pinnet[(str(find(node, 'ref')[0][1]), str(find(node, 'pin')[0][1]))] = ni
FPS = {}
for c in find(find(t, 'components')[0], 'comp'):
    ref = str(find(c, 'ref')[0][1]); fpid = str(find(c, 'footprint')[0][1])
    lib, name = fpid.split(':')
    fp = pcbnew.FootprintLoad(f'{FPLIB}/{lib}.pretty', name)
    fp.SetReference(ref); fp.SetValue(str(find(c, 'value')[0][1]))
    sp = str(find(find(c, 'sheetpath')[0], 'tstamps')[0][1]); ts = str(find(c, 'tstamps')[0][1])
    fp.SetPath(pcbnew.KIID_PATH(sp + ts))
    for pad in fp.Pads():
        ni = pinnet.get((ref, pad.GetNumber()))
        if ni:
            pad.SetNet(ni)
    board.Add(fp); FPS[ref] = fp

def place(ref, x, y, rot=0):
    fp = FPS[ref]; fp.SetOrientationDegrees(rot); fp.SetPosition(P(x, y))

def place_bbox(ref, rot, cx=None, top=None, bottom=None, left=None):
    fp = FPS[ref]; fp.SetOrientationDegrees(rot); fp.SetPosition(P(0, 0))
    bb = fp.GetBoundingBox(False, False)
    l, tp, r, b = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
    dx = (OX + cx - (l + r) / 2) if cx is not None else (OX + left - l)
    dy = (OY + top - tp) if top is not None else (OY + bottom - b)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + dx), pcbnew.FromMM(OY + dy)))


# ---- DIN 41612 on the rear edge (x = 160), pins centred on y = 50 ----
J = FPS['J1']; J.SetOrientationDegrees(270); J.SetPosition(P(0, 0))
pa = {p.GetNumber(): p.GetPosition() for p in J.Pads()}
ax, a1y, a32y = pcbnew.ToMM(pa['a1'].x), pcbnew.ToMM(pa['a1'].y), pcbnew.ToMM(pa['a32'].y)
cx = pcbnew.ToMM(pa['c1'].x)
edge_dir = 1 if ax > cx else -1          # row a is the row closest to the edge
dx = (OX + 160 - 5.3) - ax
dy = (OY + 50) - (a1y + a32y) / 2
J.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + dx), pcbnew.FromMM(OY + dy)))
print('J1 a1 y', round(a1y + dy - OY, 2), 'a32 y', round(a32y + dy - OY, 2), 'edge_dir', edge_dir)

# ---- 8 output rows: 3 mux (near the connector) -> buffer -> register ----
for k in range(1, 9):
    y = 8.6 + 11.2 * (k - 1)
    for jj, mx in enumerate((133.0, 120.5, 108.0)):
        place(f'U{k}0{jj+1}', mx, y, 0)
        place(f'C{k}0{2*jj+1}', mx - 6.25, y - 2.6, 90); place(f'C{k}0{2*jj+2}', mx - 6.25, y + 2.6, 90)
    place(f'U{k}04', 91, y, 90)
    place(f'C{k}07', 84.6, y - 2.6); place(f'C{k}08', 84.6, y + 2.6)
    place(f'R{k}01', 79.6, y - 1.6); place(f'R{k}02', 79.6, y + 1.6)
    place(f'R{k}03', 76.2, y - 1.6); place(f'R{k}04', 76.2, y + 1.6)
    place(f'U{k}05', 67, y, 90)
    place(f'C{k}09', 60, y - 2.6); place(f'R{k}05', 60, y + 2.6)
    place(f'R{k}06', 56.6, y - 2.6); place(f'R{k}07', 56.6, y + 2.6)
    place(f'R{k}08', 12, y); place(f'D{k}01', 6.2, y)

# ---- card logic and local regulators (x 20..60) ----
place('R1', 26, 12); place('R2', 26, 15); place('R3', 26, 18)
place('U1', 36, 14); place('U2', 36, 22); place('U4', 36, 30)
place('C1', 41, 14, 90); place('C2', 41, 22, 90); place('C3', 41, 30, 90)
place('U3', 46, 22, 90); place('C4', 46, 28.5)
place('U5', 36, 62); place('U6', 36, 74)
place('C5', 44, 60, 90); place('C6', 44, 72, 90); place('C7', 28, 62, 90); place('C8', 28, 74, 90)
place('C9', 46, 40, 90)
place('R4', 12, 92); place('D1', 6.2, 92)
for i, (x, y) in enumerate(((4, 3.2), (4, 96.8))):
    place(f'H{i+1}', x, y); FPS[f'H{i+1}'].Reference().SetVisible(False)
rect = pcbnew.PCB_SHAPE(board); rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetStart(P(0, 0)); rect.SetEnd(P(W, H)); rect.SetLayer(pcbnew.Edge_Cuts); rect.SetWidth(pcbnew.FromMM(0.1))
board.Add(rect)

def text(s, x, y, size=1.2, layer=pcbnew.F_SilkS, mirror=False):
    tx = pcbnew.PCB_TEXT(board); tx.SetText(s); tx.SetPosition(P(x, y)); tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    tx.SetTextThickness(pcbnew.FromMM(size * 0.15))
    if mirror:
        tx.SetMirrored(True)
    board.Add(tx)
for k in range(8):
    text(f'S{k+1}', 17.5, 8.6 + 11.2 * k, 1.0)
text('PWR', 17.5, 92, 1.0)
text('DPB-MX24 v0.1 - matriz 24x8 - DPB Rack', 80, 50, 2.0, pcbnew.B_SilkS, True)
text('FRENTE', 2.5, 50, 1.0)
text('DIN 41612 -> backplane', 140, 96, 0.9)

def zone(layer, netname):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(netmap[netname])
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(P(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z)
zone(pcbnew.In1_Cu, 'GNDA')
zone(pcbnew.F_Cu, 'GNDD')
zone(pcbnew.B_Cu, 'GNDA')

tb = board.GetTitleBlock(); tb.SetTitle('DPB-MX24 matriz 24x8 - DPB Rack'); tb.SetRevision('0.1'); tb.SetDate('2026-12-10')
pcbnew.SaveBoard(OUT, board)
print('placed', len(FPS))
