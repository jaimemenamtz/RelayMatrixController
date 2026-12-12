import uuid, os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, dump, find, lib_symbol, pins_of, Q
import adg5207

OUT = os.environ['DPB_OUT']
PROJ = os.environ['DPB_PROJ']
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
    'Connector_Generic:Conn_01x22': ('Connector_Generic', 'Conn_01x22'),
    'Connector_Generic:Conn_02x05_Odd_Even': ('Connector_Generic', 'Conn_02x05_Odd_Even'),
    'Connector_Audio:AudioJack3': ('Connector_Audio', 'AudioJack3'),
    'Switch:SW_Push': ('Switch', 'SW_Push'),
    'Device:LED': ('Device', 'LED'),
    'Device:FerriteBead': ('Device', 'FerriteBead'),
    'Converter_DCDC:TMA-0515D': ('Converter_DCDC', 'TMA-0515D'),
    'Regulator_Linear:L78L12_SOT89': ('Regulator_Linear', 'L78L12_SOT89'),
    'Regulator_Linear:L79L12_SOT89': ('Regulator_Linear', 'L79L12_SOT89'),
    'power:+12V': ('power', '+12V'),
    'power:-12V': ('power', '-12V'),
    'power:+5V': ('power', '+5V'),
    'power:GNDA': ('power', 'GNDA'),
    'power:+48V': ('power', '+48V'),
    'Connector:DB25_Receptacle_MountingHoles': ('Connector', 'DB25_Receptacle_MountingHoles'),
    'Connector:Barrel_Jack': ('Connector', 'Barrel_Jack'),
    'Connector:Screw_Terminal_01x02': ('Connector', 'Screw_Terminal_01x02'),
    'power:GNDD': ('power', 'GNDD'),
    '74xx:74HC165': ('74xx', '74HC165'),
    '74xGxx:74LVC1G32': ('74xGxx', '74LVC1G32'),
    '74xGxx:74LVC1G04': ('74xGxx', '74LVC1G04'),
    '74xGxx:74LVC1G125': ('74xGxx', '74LVC1G125'),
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
import din96
open(f'{OUT}/DPB.kicad_sym', 'w').write(
    '(kicad_symbol_lib (version 20220914) (generator dpb_gen)\n' + adg5207.symbol_text() + '\n' + din96.symbol_text() + '\n)\n')
adg_tree[1] = Q('DPB:ADG5207')
SYMS['DPB:ADG5207'] = adg_tree
din_tree = parse(din96.symbol_text())[0]
din_tree[1] = Q('DPB:DIN41612_C_96')
SYMS['DPB:DIN41612_C_96'] = din_tree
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
    'Connector_Generic:Conn_01x22': 'Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical',
    'Connector_Generic:Conn_02x05_Odd_Even': 'Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical',
    '74xx:74HC165': 'Package_SO:TSSOP-16_4.4x5mm_P0.65mm',
    '74xGxx:74LVC1G32': 'Package_TO_SOT_SMD:SOT-23-5',
    '74xGxx:74LVC1G04': 'Package_TO_SOT_SMD:SOT-23-5',
    '74xGxx:74LVC1G125': 'Package_TO_SOT_SMD:SOT-23-5',
    'DPB:DIN41612_C_96': 'Connector_DIN:DIN41612_C_3x32_Male_Horizontal_THT',
    'Connector:DB25_Receptacle_MountingHoles': 'Connector_Dsub:DSUB-25_Female_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm',
    'Connector:Barrel_Jack': 'Connector_BarrelJack:BarrelJack_CUI_PJ-063AH_Horizontal',
    'Connector:Screw_Terminal_01x02': 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal',
    'Connector_Audio:AudioJack3': 'Connector_Audio:Jack_6.35mm_Neutrik_NRJ6HF-1_Horizontal',
    'Switch:SW_Push': 'Button_Switch_THT:SW_PUSH_6mm',
    'Device:LED': 'LED_SMD:LED_0805_2012Metric',
    'Device:FerriteBead': 'Inductor_SMD:L_0805_2012Metric',
    'Converter_DCDC:TMA-0515D': 'Converter_DCDC:Converter_DCDC_TRACO_TMA-05xxD_12xxD_Dual_THT',
    'Regulator_Linear:L78L12_SOT89': 'Package_TO_SOT_SMD:SOT-89-3',
    'Regulator_Linear:L79L12_SOT89': 'Package_TO_SOT_SMD:SOT-89-3',
}

ROOT = U()
NCH = int(os.environ.get('DPB_NCH', '8'))
CH_SHEETS = [U() for _ in range(NCH)]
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
