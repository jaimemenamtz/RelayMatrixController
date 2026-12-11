import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexp import parse, find

NET, OUT = sys.argv[1], sys.argv[2]
FPLIB = '/usr/share/kicad/footprints'
OX, OY = 50.0, 50.0
W, H = 160.0, 130.0

def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

t = parse(open(NET).read())[0]
board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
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

# inputs on the back edge (plug enters from the top), outputs on the front edge
for n in range(8):
    place_bbox(f'J{n+1}', 90, cx=17 + 18 * n, top=-1.5)
    place(f'R{2*n+1}', 17 + 18 * n - 2, 35.5, 90)
    place(f'R{2*n+2}', 17 + 18 * n + 2, 35.5, 90)
for k in range(6):
    place_bbox(f'J{11+k}', 270, cx=16 + 18 * k, bottom=131.5)

# output channel columns
for k in range(1, 7):
    cx = 12 + 18 * (k - 1)
    place(f'C{k}01', cx - 2.5, 43.6); place(f'C{k}02', cx + 2.5, 43.6)
    place(f'U{k}01', cx, 52)
    place(f'U{k}02', cx, 65)
    place(f'C{k}03', cx - 6.4, 65, 90); place(f'C{k}04', cx + 6.4, 65, 90)
    for i in range(4):
        place(f'R{k}0{i+1}', cx - 5.4 + 3.6 * i, 71.5, 90)
    place(f'U{k}03', cx, 79)
    place(f'R{k}05', cx - 6.4, 79, 90); place(f'C{k}05', cx + 6.4, 79, 90)
    place(f'R{k}06', cx - 2, 87, 90); place(f'D{k}01', cx + 2, 87, 90)

# power section
place('PS1', 121, 41)
place('FB1', 113, 42, 90); place('FB2', 113, 47.5, 90)
place('C2', 113, 53, 90); place('C3', 113, 58.5, 90)
place('C1', 126, 50, 90)
place('U1', 114.5, 64.5); place('U2', 114.5, 71.5)
place('C4', 120.5, 64, 90); place('C5', 120.5, 71, 90)
place('C6', 124.5, 64, 90); place('C7', 124.5, 71, 90)
place('R18', 113, 78, 90); place('D1', 116, 78, 90)
place('R19', 120, 78, 90); place('D2', 123, 78, 90)
place('R17', 126.5, 84, 90)
place('SW1', 114, 85)
place_bbox('J23', 90, cx=143, top=37.3)
place_bbox('J24', 90, cx=143, top=47.7)
# ESP32-S3-DevKitC-1 sockets: J1 left, J3 right, 25.4 mm apart, USB toward the front edge
place('J21', 130, 72); place('J22', 155.4, 72)
for i, (x, y) in enumerate(((4, 4), (156, 4), (4, 126), (121.5, 126))):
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
for n in range(8):
    text(f'IN{n+1}', 17 + 18 * n, 31.6, 1.0)
for k in range(6):
    text(f'OUT{k+1}', 16 + 18 * k, 95.2, 1.0)
text('ESP32-S3-DevKitC-1', 142.7, 66, 1.0)
text('USB', 142.7, 127.5, 1.0)
text('MUTE', 117.3, 94, 1.0)
text('DPB mini v0.1 - matriz de prueba 8x6 - 160x130 mm', 80, 65, 2.0, pcbnew.B_SilkS, True)

def zone(layer, netname):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(netmap[netname])
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(P(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z)
zone(pcbnew.B_Cu, 'GND')
# keep copper away from the ESP32 antenna
ko = pcbnew.ZONE(board); ko.SetIsRuleArea(True)
ko.SetDoNotAllowCopperPour(True); ko.SetDoNotAllowTracks(True); ko.SetDoNotAllowVias(True)
ko.SetDoNotAllowPads(False); ko.SetDoNotAllowFootprints(False)
ls = pcbnew.LSET(); [ls.AddLayer(l) for l in (pcbnew.F_Cu, pcbnew.B_Cu)]
ko.SetLayerSet(ls)
ol = ko.Outline(); ol.NewOutline()
for x, y in ((127.5, 57), (159.5, 57), (159.5, 69.5), (127.5, 69.5)):
    ol.Append(P(x, y))
board.Add(ko)

tb = board.GetTitleBlock(); tb.SetTitle('DPB mini - matriz de prueba 8x6'); tb.SetRevision('0.1'); tb.SetDate('2026-12-10')
pcbnew.SaveBoard(OUT, board)
print('placed', len(FPS))
