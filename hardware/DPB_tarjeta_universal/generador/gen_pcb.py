import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexp import parse, find

NET = sys.argv[1]
OUT = sys.argv[2]
FPLIB = '/usr/share/kicad/footprints'
OX, OY = 50.0, 50.0          # board top-left in page coordinates
W, H = 160.0, 100.0           # Eurocard

def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

t = parse(open(NET).read())[0]
comps = find(find(t, 'components')[0], 'comp')
nets = find(find(t, 'nets')[0], 'net')

board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
netmap = {}
pinnet = {}
for n in nets:
    name = str(find(n, 'name')[0][1])
    ni = pcbnew.NETINFO_ITEM(board, name)
    board.Add(ni)
    netmap[name] = ni
    for node in find(n, 'node'):
        pinnet[(str(find(node, 'ref')[0][1]), str(find(node, 'pin')[0][1]))] = ni

FPS = {}
for c in comps:
    ref = str(find(c, 'ref')[0][1])
    fpid = str(find(c, 'footprint')[0][1])
    lib, name = fpid.split(':')
    fp = pcbnew.FootprintLoad(f'{FPLIB}/{lib}.pretty', name)
    fp.SetReference(ref)
    fp.SetValue(str(find(c, 'value')[0][1]))
    fp.SetFPIDAsString(fpid) if hasattr(fp, 'SetFPIDAsString') else None
    sp = str(find(find(c, 'sheetpath')[0], 'tstamps')[0][1])
    ts = str(find(c, 'tstamps')[0][1])
    fp.SetPath(pcbnew.KIID_PATH(sp + ts))
    for pad in fp.Pads():
        ni = pinnet.get((ref, pad.GetNumber()))
        if ni:
            pad.SetNet(ni)
    board.Add(fp)
    FPS[ref] = fp

def place(ref, x, y, rot=0, side='F'):
    fp = FPS[ref]
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)

# ---- channel columns ----
for k in range(1, 9):
    cx = 17 + 18 * (k - 1)
    for j in range(3):
        ym = 16 + 18 * j
        place(f'U{k}0{j+1}', cx, ym)
        place(f'C{k}0{2*j+1}', cx - 2.5, ym - 8.6, 0)   # VDD (pin 1 is top-left)
        place(f'C{k}0{2*j+2}', cx + 2.5, ym - 8.6, 0)   # VSS (pin 27 is top-right)
    place(f'U{k}04', cx, 64)                           # OPA2134
    place(f'C{k}07', cx - 6.4, 64, 90)
    place(f'C{k}08', cx + 6.4, 64, 90)
    for i, r in enumerate(('R101', 'R102', 'R103', 'R104')):
        place(f'R{k}{r[2:]}', cx - 5.4 + 3.6 * i, 70.5, 90)
    place(f'U{k}05', cx, 77.5)                          # 74HC595
    place(f'C{k}09', cx + 6.4, 77.5, 90)
    for i in range(3):
        place(f'R{k}0{5+i}', cx - 4 + 4 * i, 83.5, 90)

# ---- connectors on the backplane edge ----
def place_box(ref, x_left, y_center):
    fp = FPS[ref]
    fp.SetOrientationDegrees(90)
    fp.SetPosition(P(0, 0))
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if hasattr(fp, 'GetCourtyard') else fp.GetBoundingBox(False, False)
    dx = OX + x_left - pcbnew.ToMM(bb.GetLeft())
    dy = OY + y_center - pcbnew.ToMM(bb.GetCenter().y)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + dx), pcbnew.FromMM(OY + dy)))
place_box('J1', 9.5, 93)
place_box('J2', 84, 93)
place_box('J3', 123, 93)
place('R1', 151, 89, 90)
place('C1', 151, 84.5, 90)
place('C2', 154, 84.5, 90)
place('C3', 154, 89, 90)
for i, (x, y) in enumerate(((4, 4), (156, 4), (4, 96), (156, 96))):
    place(f'H{i+1}', x, y); FPS[f'H{i+1}'].Reference().SetVisible(False)

# ---- outline ----
rect = pcbnew.PCB_SHAPE(board)
rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetStart(P(0, 0)); rect.SetEnd(P(W, H))
rect.SetLayer(pcbnew.Edge_Cuts); rect.SetWidth(pcbnew.FromMM(0.1))
board.Add(rect)

def text(s, x, y, size=1.2, layer=pcbnew.F_SilkS):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(s); tx.SetPosition(P(x, y)); tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    tx.SetTextThickness(pcbnew.FromMM(size * 0.15))
    board.Add(tx)
for k in range(8):
    text(f'CH{k+1}', 17 + 18 * k, 2.2)
text('DPB - tarjeta mux universal v0.1 - 160x100 mm', 80, 87.3, 1.0)

# ---- GND plane on In1, power on In2 ----
def zone(layer, netname, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(netmap[netname])
    z.SetAssignedPriority(prio) if hasattr(z, 'SetAssignedPriority') else z.SetPriority(prio)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(P(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.3))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z)
zone(pcbnew.In1_Cu, 'GND')
zone(pcbnew.In2_Cu, 'GND')
# zones filled after reload

tb = board.GetTitleBlock()
tb.SetTitle('DPB tarjeta universal de multiplexores'); tb.SetRevision('0.1'); tb.SetDate('2026-12-10')
pcbnew.SaveBoard(OUT, board)
print('placed', len(FPS))
