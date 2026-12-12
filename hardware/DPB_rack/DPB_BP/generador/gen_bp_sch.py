import os, sys, json
os.environ.setdefault('DPB_OUT', '/home/claude/kicad_dpb/DPB_BP')
os.environ.setdefault('DPB_PROJ', 'DPB_BP')
os.environ['DPB_NCH'] = '0'
sys.path.insert(0, os.path.dirname(__file__))
from schcore import *

GA = ('power', 'power:GNDA'); GD = ('power', 'power:GNDD')
DIN = 'DPB:DIN41612_C_96'
FEM = 'Connector_DIN:DIN41612_C_3x32_Female_Vertical_THT'
rt = Sheet([(f'/{ROOT}', 0)])

SLOTS = [  # ref, name, kind
    ('J1', 'PSU', 'psu'), ('J2', 'CPU', 'cpu'), ('J3', 'MX-A (a EQ)', 'mx'), ('J4', 'MX-B (a COMP)', 'mx'),
    ('J5', 'MX-C (a INTERFAZ)', 'mx'), ('J6', 'PH (phantom)', 'ph'), ('J7', 'AUX (monitoreo V2)', 'mx')]
OUTNAME = {'J3': 'EQIN', 'J4': 'COMPIN', 'J5': 'IFACE', 'J7': 'AUX'}

def common_b(k):
    B = {13: ('power', 'power:+15V'), 14: ('power', 'power:+15V'), 16: ('power', 'power:-15V'), 17: ('power', 'power:-15V'),
         21: ('power', 'power:+3V3'), 22: ('power', 'power:+3V3'), 23: GD, 24: GD, 25: GD, 32: GD,
         26: ('global_label', 'SCLK', 'bidirectional'), 27: ('global_label', 'MOSI', 'bidirectional'), 28: ('global_label', 'MISO', 'bidirectional'),
         29: ('global_label', f'SEL{k}_N', 'bidirectional'), 30: ('global_label', 'OE_N', 'bidirectional'), 31: ('global_label', 'RESET_N', 'bidirectional')}
    return {f'b{p}': B.get(p, GA) for p in range(1, 33)}

def slot_map(ref, kind, k):
    m = common_b(k)
    if kind == 'psu':
        for p in (1, 2):
            m[f'a{p}'] = m[f'c{p}'] = ('global_label', 'VIN', 'bidirectional')
        for p in (3, 4):
            m[f'a{p}'] = m[f'c{p}'] = ('global_label', 'VIN_GND', 'bidirectional')
        m['a32'] = m['c32'] = ('power', 'power:+48V')
    elif kind == 'cpu':
        for s in range(1, 8):
            m[f'a{s}'] = ('global_label', f'SEL{s}_N', 'bidirectional')
    elif kind == 'mx':
        for p in range(1, 25):
            m[f'a{p}'] = ('global_label', f'SRC{p:02d}_P', 'bidirectional'); m[f'c{p}'] = ('global_label', f'SRC{p:02d}_N', 'bidirectional')
        o = OUTNAME[ref]
        for p in range(25, 33):
            m[f'a{p}'] = ('global_label', f'{o}{p-24}_P', 'bidirectional'); m[f'c{p}'] = ('global_label', f'{o}{p-24}_N', 'bidirectional')
    elif kind == 'ph':
        for n in range(1, 9):
            m[f'a{n}'] = ('global_label', f'MICIN{n}_P', 'bidirectional'); m[f'c{n}'] = ('global_label', f'MICIN{n}_N', 'bidirectional')
            m[f'a{n+8}'] = ('global_label', f'MICPRE{n}_P', 'bidirectional'); m[f'c{n+8}'] = ('global_label', f'MICPRE{n}_N', 'bidirectional')
        m['a32'] = m['c32'] = ('power', 'power:+48V')
    return m

for k, (ref, name, kind) in enumerate(SLOTS, 1):
    m = slot_map(ref, kind, k)
    bx = 30 + ((k - 1) % 4) * 205
    by = 75 + ((k - 1) // 4) * 120
    for u, row in enumerate('abc', 1):
        j = rt.symbol(DIN, [ref], f'Ranura {k}: {name}', bx + 65 * (u - 1), by, unit=u, fp=FEM)
        for p in range(1, 33):
            t = m.get(f'{row}{p}', ('nc',))
            if t[0] == 'nc':
                rt.conn(j, f'{row}{p}', 'nc')
            else:
                rt.conn(j, f'{row}{p}', *t, stub=10.16 if t[0] == 'power' else 2.54)

# DB25 (Tascam analog pinout): channel n -> (+, -, ground)
TASCAM = {1: (24, 12, 25), 2: (10, 23, 11), 3: (21, 9, 22), 4: (7, 20, 8), 5: (18, 6, 19), 6: (4, 17, 5), 7: (15, 3, 16), 8: (1, 14, 2)}
DB = [('P1', 'PRE OUT (fuentes 1-8)', lambda n: f'SRC{n:02d}'), ('P2', 'EQ OUT (fuentes 9-16)', lambda n: f'SRC{n+8:02d}'),
      ('P3', 'COMP OUT (fuentes 17-24)', lambda n: f'SRC{n+16:02d}'), ('P4', 'A EQ IN', lambda n: f'EQIN{n}'),
      ('P5', 'A COMP IN', lambda n: f'COMPIN{n}'), ('P6', 'A INTERFAZ', lambda n: f'IFACE{n}'),
      ('P7', 'MIC IN', lambda n: f'MICIN{n}'), ('P8', 'MIC A PRES', lambda n: f'MICPRE{n}'), ('P9', 'AUX OUT', lambda n: f'AUX{n}')]
for i, (ref, name, f) in enumerate(DB):
    x, y = 40 + i * 92, 330
    d = rt.symbol('Connector:DB25_Receptacle_MountingHoles', [ref], name, x, y, fp='Connector_Dsub:DSUB-25_Female_Vertical_P2.77x2.84mm_MountingHoles')
    for n, (pp, pn, pg) in TASCAM.items():
        rt.conn(d, pp, 'global_label', f(n) + '_P', 'bidirectional')
        rt.conn(d, pn, 'global_label', f(n) + '_N', 'bidirectional')
        rt.conn(d, pg, *GA, stub=7.62)
    rt.conn(d, 13, 'nc'); rt.conn(d, 0, *GA, stub=7.62)

pj = rt.symbol('Connector:Screw_Terminal_01x02', ['J10'], '24 VDC (a jack del panel trasero)', 60, 430)
rt.conn(pj, 1, 'global_label', 'VIN', 'bidirectional'); rt.conn(pj, 2, 'global_label', 'VIN_GND', 'bidirectional')
for i, net in enumerate(('power:+15V', 'power:-15V', 'power:+3V3', 'power:+48V', 'power:GNDA', 'power:GNDD')):
    px, py = 120 + 25 * i, 430
    rt.power(net, (px, py)); rt.wire((px, py), (px + 7.62, py)); rt.power('power:PWR_FLAG', (px + 7.62, py))
for i in range(6):
    rt.symbol('Mechanical:MountingHole', [f'H{i+1}'], 'M3', 300 + 15 * i, 430)

note = (f'(text "DPB-BP - backplane pasivo del DPB Rack (7 ranuras DIN 41612 C 3x32 hembra, paso 6HP).\\n'
        f'Fila b igual en todas las ranuras: +-15 V, +3V3, GNDA, GNDD y bus (SCLK, MOSI, MISO, OE_N, RESET_N);\\n'
        f'b29 = SEL_N propio de cada ranura, generado por la CPU en su fila a (a1..a7 = SEL1_N..SEL7_N).\\n'
        f'Fuentes SRC01-24 (pres, EQ, comps) en paralelo a MX-A, MX-B, MX-C y AUX. Salidas de cada MX a su DB25.\\n'
        f'Phantom: +48 V solo entre PSU (a32/c32) y PH (a32/c32). Entrada 24 VDC por bornera J10 (cables al jack del panel trasero) hacia la PSU. GNDA y GNDD se unen en la PSU.\\n'
        f'DB25 con pinout Tascam analogico (8 canales balanceados por conector)." '
        f'(at 400 430 0) (effects (font (size 2.5 2.5)) (justify left bottom)) (uuid {U()}))')
rt.write(f'{OUT}/{PROJ}.kicad_sch', ROOT, 'DPB-BP backplane (DPB Rack)', note, root=True, paper='A0')
open(f'{OUT}/sym-lib-table', 'w').write('(sym_lib_table\n  (lib (name "DPB")(type "KiCad")(uri "${KIPRJMOD}/DPB.kicad_sym")(options "")(descr "Simbolos DPB"))\n)\n')
json.dump({"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1}, "sheets": [[ROOT, ""]], "boards": [], "text_variables": {}},
          open(f'{OUT}/{PROJ}.kicad_pro', 'w'), indent=2)
print('ok')
