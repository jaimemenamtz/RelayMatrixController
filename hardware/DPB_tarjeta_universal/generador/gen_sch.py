import uuid, os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, dump, find, lib_symbol, pins_of, Q
import adg5207

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kicad_dpb/DPB_mux'
PROJ = 'DPB_mux'
SYMDIR = '/usr/share/kicad/symbols'
os.makedirs(OUT, exist_ok=True)

def U():
    return str(uuid.uuid4())

# ---------------- library symbols ----------------
LIBS = {
    'Device:R': ('Device', 'R'),
    'Device:C': ('Device', 'C'),
    '74xx:74HC595': ('74xx', '74HC595'),
    'Amplifier_Operational:OPA2134': ('Amplifier_Operational', 'OPA2134'),
    'Connector_Generic:Conn_02x25_Odd_Even': ('Connector_Generic', 'Conn_02x25_Odd_Even'),
    'Connector_Generic:Conn_02x10_Odd_Even': ('Connector_Generic', 'Conn_02x10_Odd_Even'),
    'Connector_Generic:Conn_02x06_Odd_Even': ('Connector_Generic', 'Conn_02x06_Odd_Even'),
    'Mechanical:MountingHole': ('Mechanical', 'MountingHole'),
    'power:GND': ('power', 'GND'),
    'power:+15V': ('power', '+15V'),
    'power:-15V': ('power', '-15V'),
    'power:+3V3': ('power', '+3V3'),
    'power:PWR_FLAG': ('power', 'PWR_FLAG'),
}
SYMS = {}
for lid, (lib, name) in LIBS.items():
    s = lib_symbol(f'{SYMDIR}/{lib}.kicad_sym', name)
    s[1] = Q(lid)
    SYMS[lid] = s
adg_tree = parse(adg5207.symbol_text())[0]
open(f'{OUT}/DPB.kicad_sym', 'w').write(
    '(kicad_symbol_lib (version 20220914) (generator dpb_gen)\n' + adg5207.symbol_text() + '\n)\n')
adg_tree[1] = Q('DPB:ADG5207')
SYMS['DPB:ADG5207'] = adg_tree
PINS = {lid: pins_of(s) for lid, s in SYMS.items()}
PROPS = {lid: {str(p[1]): p for p in find(s, 'property')} for lid, s in SYMS.items()}

FP = {
    'DPB:ADG5207': 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm',
    '74xx:74HC595': 'Package_SO:TSSOP-16_4.4x5mm_P0.65mm',
    'Amplifier_Operational:OPA2134': 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    'Connector_Generic:Conn_02x25_Odd_Even': 'Connector_IDC:IDC-Header_2x25_P2.54mm_Vertical',
    'Connector_Generic:Conn_02x10_Odd_Even': 'Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical',
    'Connector_Generic:Conn_02x06_Odd_Even': 'Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical',
    'Mechanical:MountingHole': 'MountingHole:MountingHole_3.2mm_M3',
}

ROOT = U()
CH_SHEETS = [U() for _ in range(8)]
CH_FILE_UUID = U()

def r2(v):
    return round(v, 4)

class Sheet:
    def __init__(self, paths):
        # paths: list of (path string, ref suffix index) for every instance of this sheet
        self.paths = paths
        self.items = []
        self.pwr = 0

    def symbol(self, lid, refs, value, x, y, unit=1, fp=None, hide_ref=False, extra=None):
        """refs: list of references, one per instance path"""
        uid = U()
        props = PROPS[lid]
        def prop(name, val, hide=False):
            p = props.get(name)
            if p is not None:
                at = find(p, 'at')[0]
                px, py, pa = float(at[1]), float(at[2]), at[3] if len(at) > 3 else 0
                eff = find(p, 'effects')[0]
                eff = dump(eff)
            else:
                px, py, pa, eff = 0, 0, 0, '(effects (font (size 1.27 1.27)))'
            if hide and 'hide' not in eff:
                eff = eff[:-1] + ' hide)'
            return f'(property "{name}" "{val}" (at {r2(x+px)} {r2(y-py)} {pa}) {eff})'
        fpv = fp if fp is not None else FP.get(lid, '')
        lines = [f'(symbol (lib_id "{lid}") (at {r2(x)} {r2(y)} 0) (unit {unit}) (in_bom yes) (on_board yes) (dnp no) (uuid {uid})',
                 prop('Reference', refs[0], hide=hide_ref), prop('Value', value),
                 prop('Footprint', fpv, hide=True), prop('Datasheet', str(props['Datasheet'][2]) if 'Datasheet' in props else '', hide=True)]
        for k, v in (extra or {}).items():
            lines.append(f'(property "{k}" "{v}" (at {r2(x)} {r2(y)} 0) (effects (font (size 1.27 1.27)) hide))')
        for p in PINS[lid]:
            if p['unit'] in (0, unit):
                lines.append(f'(pin "{p["number"]}" (uuid {U()}))')
        inst = ' '.join(f'(path "{path}" (reference "{ref}") (unit {unit}))' for (path, _), ref in zip(self.paths, refs))
        lines.append(f'(instances (project "{PROJ}" {inst}))')
        self.items.append('\n  '.join(lines) + ')')
        return dict(lid=lid, x=x, y=y, unit=unit)

    def pin_pos(self, s, num):
        for p in PINS[s['lid']]:
            if p['number'] == str(num) and p['unit'] in (0, s['unit']):
                ang = p['angle']
                out = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[ang]
                return (s['x'] + p['x'], s['y'] - p['y']), out
        raise KeyError((s['lid'], num))

    def wire(self, a, b):
        self.items.append(f'(wire (pts (xy {r2(a[0])} {r2(a[1])}) (xy {r2(b[0])} {r2(b[1])})) (stroke (width 0) (type default)) (uuid {U()}))')

    def _lab(self, kind, name, pt, out, shape=None):
        ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[out]
        just = 'left' if ang in (0, 90) else 'right'
        if kind == 'label':
            self.items.append(f'(label "{name}" (at {r2(pt[0])} {r2(pt[1])} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))')
        elif kind == 'global_label':
            self.items.append(f'(global_label "{name}" (shape {shape or "passive"}) (at {r2(pt[0])} {r2(pt[1])} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}) '
                              f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {r2(pt[0])} {r2(pt[1])} 0) (effects (font (size 1.27 1.27)) hide)))')
        else:
            self.items.append(f'(hierarchical_label "{name}" (shape {shape or "passive"}) (at {r2(pt[0])} {r2(pt[1])} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')

    def power(self, lid, pt):
        self.pwr += 1
        refs = [f'#PWR{idx}{self.pwr:03d}' if idx else f'#PWR{self.pwr:03d}' for (_, idx) in self.paths]
        if lid == 'power:PWR_FLAG':
            refs = [r.replace('#PWR', '#FLG') for r in refs]
        self.symbol(lid, refs, lid.split(':')[1], pt[0], pt[1], fp='', hide_ref=True)

    def conn(self, s, num, kind, name=None, shape=None, stub=2.54):
        pt, out = self.pin_pos(s, num)
        if kind == 'nc':
            self.items.append(f'(no_connect (at {r2(pt[0])} {r2(pt[1])}) (uuid {U()}))')
            return
        end = (pt[0] + out[0] * stub, pt[1] + out[1] * stub)
        self.wire(pt, end)
        if kind == 'power':
            self.power(name, end)
        else:
            self._lab(kind, name, end, out, shape)
        return end

    def write(self, path, file_uuid, title, page_items='', root=False, paper='A3'):
        libs = '\n'.join(dump(SYMS[l], 2) for l in sorted({it for it in USED}))
        txt = (f'(kicad_sch (version 20230121) (generator eeschema)\n (uuid {file_uuid})\n (paper "{paper}")\n'
               f' (title_block (title "{title}") (date "2026-12-10") (rev "0.1") (company "DPB - Digital Patch Bay"))\n'
               f' (lib_symbols\n{libs}\n )\n' + '\n'.join(self.items) + '\n' + page_items)
        if root:
            txt += '\n (sheet_instances (path "/" (page "1")))\n'
        txt += ')\n'
        open(path, 'w').write(txt)

USED = set(SYMS.keys())

# ===================== channel sheet =====================
ch = Sheet([(f'/{ROOT}/{s}', k + 1) for k, s in enumerate(CH_SHEETS)])
def refs(prefix, n):
    return [f'{prefix}{k}{n:02d}' for k in range(1, 9)]

ui = 1
for j in range(3):
    x, y = 70 + 105 * j, 85
    m = ch.symbol('DPB:ADG5207', refs('U', ui), 'ADG5207', x, y); ui += 1
    for i in range(8):
        n = 8 * j + i + 1
        ch.conn(m, 19 + i, 'global_label', f'SRC{n:02d}_P', 'input')
        ch.conn(m, 11 - i, 'global_label', f'SRC{n:02d}_N', 'input')
    ch.conn(m, 28, 'label', 'MUX_P'); ch.conn(m, 2, 'label', 'MUX_N')
    for num, nm in ((17, 'A0'), (16, 'A1'), (15, 'A2'), (18, f'EN{j+1}')):
        ch.conn(m, num, 'label', nm)
    ch.conn(m, 1, 'power', 'power:+15V'); ch.conn(m, 27, 'power', 'power:-15V'); ch.conn(m, 12, 'power', 'power:GND')

# op-amp buffer
oa = 'Amplifier_Operational:OPA2134'
u1 = ch.symbol(oa, refs('U', 4), 'OPA2134', 355, 62, unit=1)
u2 = ch.symbol(oa, refs('U', 4), 'OPA2134', 355, 95, unit=2)
u3 = ch.symbol(oa, refs('U', 4), 'OPA2134', 390, 78, unit=3)
ch.conn(u1, 3, 'label', 'MUX_P'); ch.conn(u1, 2, 'label', 'BUF_P'); ch.conn(u1, 1, 'label', 'BUF_P')
ch.conn(u2, 5, 'label', 'MUX_N'); ch.conn(u2, 6, 'label', 'BUF_N'); ch.conn(u2, 7, 'label', 'BUF_N')
ch.conn(u3, 8, 'power', 'power:+15V', stub=7.62); ch.conn(u3, 4, 'power', 'power:-15V', stub=7.62)

ri, ci = 1, 1
def res(x, y, value, top, bot):
    global ri
    s = ch.symbol('Device:R', refs('R', ri), value, x, y, fp='Resistor_SMD:R_0603_1608Metric'); ri += 1
    for num, t in ((1, top), (2, bot)):
        ch.conn(s, num, *t)
def cap(x, y, value, top, bot, fp='Capacitor_SMD:C_0603_1608Metric'):
    global ci
    s = ch.symbol('Device:C', refs('C', ci), value, x, y, fp=fp); ci += 1
    for num, t in ((1, top), (2, bot)):
        ch.conn(s, num, *t)

GND = ('power', 'power:GND')
# output build-out resistors and input bias
res(330, 130, '100', ('label', 'BUF_P'), ('hierarchical_label', 'OUT_P', 'output'))
res(345, 130, '100', ('label', 'BUF_N'), ('hierarchical_label', 'OUT_N', 'output'))
res(365, 130, '100k', ('label', 'MUX_P'), GND)
res(380, 130, '100k', ('label', 'MUX_N'), GND)

# shift register
sr = ch.symbol('74xx:74HC595', refs('U', 5), '74HC595', 90, 210)
for num, nm in ((15, 'A0'), (1, 'A1'), (2, 'A2'), (3, 'EN1'), (4, 'EN2'), (5, 'EN3')):
    ch.conn(sr, num, 'label', nm)
ch.conn(sr, 6, 'nc'); ch.conn(sr, 7, 'nc')
ch.conn(sr, 14, 'hierarchical_label', 'SER_IN', 'input')
ch.conn(sr, 9, 'hierarchical_label', 'SER_OUT', 'output')
ch.conn(sr, 11, 'global_label', 'SRCLK', 'input')
ch.conn(sr, 12, 'global_label', 'RCLK', 'input')
ch.conn(sr, 13, 'global_label', 'OE_N', 'input')
ch.conn(sr, 10, 'power', 'power:+3V3', stub=20.32); ch.conn(sr, 16, 'power', 'power:+3V3'); ch.conn(sr, 8, 'power', 'power:GND')
for k in range(3):
    res(150 + 15 * k, 210, '10k', ('label', f'EN{k+1}'), GND)

# decoupling
x = 215
for j in range(3):
    cap(x, 210, '100n', ('power', 'power:+15V'), GND); x += 15
    cap(x, 210, '100n', ('power', 'power:-15V'), GND); x += 15
cap(x, 210, '100n', ('power', 'power:+15V'), GND); x += 15
cap(x, 210, '100n', ('power', 'power:-15V'), GND); x += 15
cap(x, 210, '100n', ('power', 'power:+3V3'), GND); x += 15

notes = (f'(text "Canal de salida: elige 1 de 24 fuentes balanceadas (3 x ADG5207).\\n'
         f'74HC595: QA-QC = direccion comun, QD-QF = habilitacion de cada mux.\\n'
         f'Con OE_N alto (arranque) los EN quedan en 0 por las 10k: todo en silencio." '
         f'(at 40 250 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {U()}))')
ch.write(f'{OUT}/canal.kicad_sch', CH_FILE_UUID, 'DPB tarjeta mux - canal', notes)

# ===================== root sheet =====================
rt = Sheet([(f'/{ROOT}', 0)])
J1 = rt.symbol('Connector_Generic:Conn_02x25_Odd_Even', ['J1'], 'Fuentes 24x bal', 60, 120)
for p in (1, 2):
    rt.conn(J1, p, 'power', 'power:GND', stub=22.86)
for n in range(24):
    rt.conn(J1, 3 + 2 * n, 'global_label', f'SRC{n+1:02d}_P', 'input')
    rt.conn(J1, 4 + 2 * n, 'global_label', f'SRC{n+1:02d}_N', 'input')
J2 = rt.symbol('Connector_Generic:Conn_02x10_Odd_Even', ['J2'], 'Salidas 8x bal', 160, 60)
for p in (1, 2, 19, 20):
    rt.conn(J2, p, 'power', 'power:GND', stub=22.86)
for n in range(8):
    rt.conn(J2, 3 + 2 * n, 'label', f'OUT{n+1}_P')
    rt.conn(J2, 4 + 2 * n, 'label', f'OUT{n+1}_N')
J3 = rt.symbol('Connector_Generic:Conn_02x06_Odd_Even', ['J3'], 'Alimentacion y control', 160, 150)
for p, t in ((1, ('power', 'power:+15V')), (2, ('power', 'power:-15V')), (3, GND), (4, GND), (5, ('power', 'power:+3V3')), (6, GND),
             (7, ('label', 'SER_IN')), (8, ('label', 'SER_OUT')), (9, ('global_label', 'SRCLK', 'input')),
             (10, ('global_label', 'RCLK', 'input')), (11, ('global_label', 'OE_N', 'input')), (12, GND)):
    rt.conn(J3, p, *t, stub=22.86 if t[0] == 'power' else 5.08)

ch_refs_root = {}
def rres(ref, x, y, value, top, bot, fp='Resistor_SMD:R_0603_1608Metric', lid='Device:R'):
    s = rt.symbol(lid, [ref], value, x, y, fp=fp)
    rt.conn(s, 1, *top); rt.conn(s, 2, *bot)
rres('R1', 150, 200, '10k', ('power', 'power:+3V3'), ('global_label', 'OE_N', 'input'))
rres('C1', 165, 200, '10u 25V', ('power', 'power:+15V'), GND, fp='Capacitor_SMD:C_0805_2012Metric', lid='Device:C')
rres('C2', 180, 200, '10u 25V', ('power', 'power:-15V'), GND, fp='Capacitor_SMD:C_0805_2012Metric', lid='Device:C')
rres('C3', 195, 200, '10u', ('power', 'power:+3V3'), GND, fp='Capacitor_SMD:C_0805_2012Metric', lid='Device:C')
# power flags
for i, net in enumerate(('power:+15V', 'power:-15V', 'power:+3V3', 'power:GND')):
    px, py = 150 + 20 * i, 240
    rt.power(net, (px, py)); rt.wire((px, py), (px + 7.62, py)); rt.power('power:PWR_FLAG', (px + 7.62, py))
for i in range(4):
    rt.symbol('Mechanical:MountingHole', [f'H{i+1}'], 'M3', 150 + 15 * i, 270)

# sheet symbols
sheets_txt = []
for k in range(8):
    sx, sy = 250 + (k % 2) * 80, 30 + (k // 2) * 60
    w, h = 40, 30
    pins = [('SER_IN', 'input', sx, sy + 7.62, 180), ('SER_OUT', 'output', sx + w, sy + 7.62, 0),
            ('OUT_P', 'output', sx + w, sy + 17.78, 0), ('OUT_N', 'output', sx + w, sy + 22.86, 0)]
    pin_txt = ''.join(f'\n  (pin "{n}" {t} (at {px} {py} {a}) (effects (font (size 1.27 1.27)) (justify {"left" if a == 180 else "right"})) (uuid {U()}))'
                      for n, t, px, py, a in pins)
    sheets_txt.append(
        f'(sheet (at {sx} {sy}) (size {w} {h}) (fields_autoplaced) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {CH_SHEETS[k]})\n'
        f'  (property "Sheetname" "Canal {k+1}" (at {sx} {sy - 0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'  (property "Sheetfile" "canal.kicad_sch" (at {sx} {sy + h + 0.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))'
        f'{pin_txt}\n  (instances (project "{PROJ}" (path "/{ROOT}" (page "{k+2}")))))')
    # labels on sheet pins
    ser_in = 'SER_IN' if k == 0 else f'SER_{k}_{k+1}'
    ser_out = 'SER_OUT' if k == 7 else f'SER_{k+1}_{k+2}'
    for (n, t, px, py, a), lab in zip(pins, (ser_in, ser_out, f'OUT{k+1}_P', f'OUT{k+1}_N')):
        out = (-1, 0) if a == 180 else (1, 0)
        end = (px + out[0] * 2.54, py)
        rt.wire((px, py), end)
        rt._lab('label', lab, end, out)

note = (f'(text "Tarjeta universal de multiplexores DPB - Eurocard 100 x 160 mm.\\n'
        f'Misma tarjeta para las 3 posiciones: EQ (poblar solo el 1er mux de cada canal),\\n'
        f'COMP (1o y 2o) y SALIDAS (los 3). Fuentes sin usar: a GND en el backplane.\\n'
        f'Cadena SPI: SER_IN -> canal 1 ... canal 8 -> SER_OUT (a la siguiente tarjeta)." '
        f'(at 40 270 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {U()}))')
rt.write(f'{OUT}/{PROJ}.kicad_sch', ROOT, 'DPB tarjeta universal de multiplexores', '\n'.join(sheets_txt) + '\n' + note, root=True)

open(f'{OUT}/sym-lib-table', 'w').write('(sym_lib_table\n  (lib (name "DPB")(type "KiCad")(uri "${KIPRJMOD}/DPB.kicad_sym")(options "")(descr "Simbolos DPB"))\n)\n')
json.dump({"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
           "sheets": [[ROOT, ""]] + [[s, f"Canal {k+1}"] for k, s in enumerate(CH_SHEETS)],
           "boards": [], "text_variables": {}}, open(f'{OUT}/{PROJ}.kicad_pro', 'w'), indent=2)
print('ok')
