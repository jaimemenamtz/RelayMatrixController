import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexp import parse, find

NET, OUT = sys.argv[1], sys.argv[2]
FPLIB = '/usr/share/kicad/footprints'
OX, OY = 50.0, 50.0
W, H = 342.0, 128.4

def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

t = parse(open(NET).read())[0]
board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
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


def place_flip_bbox(ref, cx, cy):
    fp = FPS[ref]; fp.SetPosition(P(0, 0)); fp.Flip(fp.GetPosition(), False)
    bb = fp.GetBoundingBox(False, False)
    l, t, r, b = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + (OX + cx) - (l + r) / 2), pcbnew.FromMM(OY + (OY + cy) - (t + b) / 2)))

# 7 slots, 6HP pitch, DIN 41612 female vertical, pins centred on the board height
for k in range(1, 8):
    place(f'J{k}', 15 + 30.48 * (k - 1), 64.2 - 39.37, 0)
# DB25 on the rear face (bottom side), two columns
pos = [(250, 14), (250, 34), (250, 54), (250, 74), (250, 94), (310, 14), (310, 34), (310, 54), (310, 74)]
for i, (x, y) in enumerate(pos):
    place_flip_bbox(f'P{i+1}', x, y)
place_flip_bbox("J10", 310, 104)
for i, (x, y) in enumerate(((5, 5), (337, 5), (5, 123.4), (337, 123.4), (218, 5), (218, 123.4))):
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
for k, nm in enumerate(['PSU', 'CPU', 'MX-A EQ', 'MX-B COMP', 'MX-C INTERFAZ', 'PH', 'AUX']):
    text(f'{k+1}: {nm}', 18 + 30.48 * k, 18, 1.2)
text('DPB-BP backplane v0.1 - DPB Rack - DB25 por detras', 110, 118, 1.6)
DB=['PRE OUT','EQ OUT','COMP OUT','A EQ IN','A COMP IN','A INTERFAZ','MIC IN','MIC A PRES','AUX OUT']
for (x, y), nm in zip(pos, DB):
    text(nm, x, y + 9.5, 1.3, pcbnew.B_SilkS, True)
text("24 VDC  1:+  2:-", 310, 114, 1.3, pcbnew.B_SilkS, True)

def zone(layer, netname):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(netmap[netname])
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(P(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z)
zone(pcbnew.In1_Cu, 'GNDA')

tb = board.GetTitleBlock(); tb.SetTitle('DPB-BP backplane - DPB Rack'); tb.SetRevision('0.1'); tb.SetDate('2026-12-10')
pcbnew.SaveBoard(OUT, board)
print('placed', len(FPS))
