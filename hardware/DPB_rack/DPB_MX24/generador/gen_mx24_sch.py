import os, sys, json
os.environ.setdefault('DPB_OUT', '/home/claude/kicad_dpb/DPB_MX24')
os.environ.setdefault('DPB_PROJ', 'DPB_MX24')
os.environ['DPB_NCH'] = '8'
sys.path.insert(0, os.path.dirname(__file__))
from schcore import *

GA = ('power', 'power:GNDA')     # audio ground
GD = ('power', 'power:GNDD')     # digital ground
R0603 = 'Resistor_SMD:R_0603_1608Metric'; C0603 = 'Capacitor_SMD:C_0603_1608Metric'; C1206 = 'Capacitor_SMD:C_1206_3216Metric'

# ===================== output channel sheet (x8) =====================
ch = Sheet([(f'/{ROOT}/{s}', k + 1) for k, s in enumerate(CH_SHEETS)])
def refs(prefix, n):
    return [f'{prefix}{k}{n:02d}' for k in range(1, NCH + 1)]

ui = 1
for j in range(3):
    x = 60 + 95 * j
    m = ch.symbol('DPB:ADG5207', [f'U{k}{ui:02d}' for k in range(1, NCH + 1)], 'ADG5207', x, 85); ui += 1
    for i in range(8):
        n = 8 * j + i + 1
        ch.conn(m, 19 + i, 'global_label', f'SRC{n:02d}_P', 'input')
        ch.conn(m, 11 - i, 'global_label', f'SRC{n:02d}_N', 'input')
    ch.conn(m, 28, 'label', 'MUX_P'); ch.conn(m, 2, 'label', 'MUX_N')
    for num, nm in ((17, 'A0'), (16, 'A1'), (15, 'A2'), (18, f'EN{j+1}')):
        ch.conn(m, num, 'label', nm)
    ch.conn(m, 1, 'power', 'power:+12V'); ch.conn(m, 27, 'power', 'power:-12V'); ch.conn(m, 12, *GD)

oa = 'Amplifier_Operational:OPA2134'
u1 = ch.symbol(oa, refs('U', 4), 'OPA1642', 345, 62, unit=1)
u2 = ch.symbol(oa, refs('U', 4), 'OPA1642', 345, 95, unit=2)
u3 = ch.symbol(oa, refs('U', 4), 'OPA1642', 385, 78, unit=3)
ch.conn(u1, 3, 'label', 'MUX_P'); ch.conn(u1, 2, 'label', 'BUF_P'); ch.conn(u1, 1, 'label', 'BUF_P')
ch.conn(u2, 5, 'label', 'MUX_N'); ch.conn(u2, 6, 'label', 'BUF_N'); ch.conn(u2, 7, 'label', 'BUF_N')
ch.conn(u3, 8, 'power', 'power:+12V', stub=7.62); ch.conn(u3, 4, 'power', 'power:-12V', stub=7.62)

cnt = {'R': 1, 'C': 1}
def two(lid, prefix, x, y, value, top, bot, fp):
    s = ch.symbol(lid, refs(prefix, cnt[prefix]), value, x, y, fp=fp); cnt[prefix] += 1
    ch.conn(s, 1, *top); ch.conn(s, 2, *bot)
two('Device:R', 'R', 330, 135, '100', ('label', 'BUF_P'), ('hierarchical_label', 'OUT_P', 'output'), R0603)
two('Device:R', 'R', 345, 135, '100', ('label', 'BUF_N'), ('hierarchical_label', 'OUT_N', 'output'), R0603)
two('Device:R', 'R', 365, 135, '100k', ('label', 'MUX_P'), GA, R0603)
two('Device:R', 'R', 380, 135, '100k', ('label', 'MUX_N'), GA, R0603)

sr = ch.symbol('74xx:74HC595', refs('U', 5), '74HC595', 90, 205)
for num, nm in ((15, 'A0'), (1, 'A1'), (2, 'A2'), (3, 'EN1'), (4, 'EN2'), (5, 'EN3'), (6, 'ACT')):
    ch.conn(sr, num, 'label', nm)
ch.conn(sr, 7, 'nc')
ch.conn(sr, 14, 'hierarchical_label', 'SER_IN', 'input')
ch.conn(sr, 9, 'hierarchical_label', 'SER_OUT', 'output')
ch.conn(sr, 11, 'global_label', 'SRCLK_G', 'input')
ch.conn(sr, 12, 'global_label', 'SEL_N', 'input')
ch.conn(sr, 13, 'global_label', 'OE_N', 'input')
ch.conn(sr, 10, 'global_label', 'RESET_N', 'input', stub=10.16)
ch.conn(sr, 16, 'power', 'power:+3V3'); ch.conn(sr, 8, *GD)
for e in range(3):
    two('Device:R', 'R', 150 + 15 * e, 205, '10k', ('label', f'EN{e+1}'), GD, R0603)
two('Device:R', 'R', 200, 200, '1k', ('label', 'ACT'), ('label', 'ACT_LED'), R0603)
led = ch.symbol('Device:LED', refs('D', 1), 'verde', 200, 220)
ch.conn(led, 2, 'label', 'ACT_LED'); ch.conn(led, 1, *GD)
x = 225
for net, gnd in (('+12V', GA), ('-12V', GA)) * 4 + (('+3V3', GD),):
    two('Device:C', 'C', x, 200, '100n', ('power', f'power:{net}'), gnd, C0603); x += 15

notes = (f'(text "Salida de la matriz: elige 1 de 24 fuentes balanceadas (3 x ADG5207 + seguidor OPA1642).\\n'
         f'74HC595: QA-QC direccion, QD-QF habilitacion de cada mux, QG LED frontal. Se carga con SRCLK_G y se fija al soltar SEL_N.\\n'
         f'Al arrancar OE_N esta en alto (pull-up): EN en 0 por la 10k, salida en silencio." '
         f'(at 40 250 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {U()}))')
ch.write(f'{OUT}/canal.kicad_sch', CH_FILE_UUID, 'DPB-MX24 - salida', notes)

# ===================== root sheet =====================
rt = Sheet([(f'/{ROOT}', 0)])
DIN = 'DPB:DIN41612_C_96'
PIN = {}
for p in range(1, 25):                                   # 24 sources: a = +, c = -
    PIN[f'a{p}'] = ('global_label', f'SRC{p:02d}_P', 'input'); PIN[f'c{p}'] = ('global_label', f'SRC{p:02d}_N', 'input')
for p in range(25, 33):                                  # 8 outputs
    PIN[f'a{p}'] = ('label', f'OUT{p-24}_P'); PIN[f'c{p}'] = ('label', f'OUT{p-24}_N')
B = {13: ('power', 'power:+15V'), 14: ('power', 'power:+15V'), 16: ('power', 'power:-15V'), 17: ('power', 'power:-15V'),
     21: ('power', 'power:+3V3'), 22: ('power', 'power:+3V3'), 23: GD, 24: GD, 25: GD, 32: GD,
     26: ('global_label', 'SCLK', 'input'), 27: ('label', 'MOSI'), 28: ('label', 'MISO'),
     29: ('global_label', 'SEL_N', 'input'), 30: ('global_label', 'OE_N', 'input'), 31: ('global_label', 'RESET_N', 'input')}
for p in range(1, 33):
    PIN[f'b{p}'] = B.get(p, GA)
for u, row in enumerate('abc', 1):
    j = rt.symbol(DIN, ['J1'], 'DIN41612 C 3x32', 30 + 70 * (u - 1), 75, unit=u)
    for p in range(1, 33):
        t = PIN[f'{row}{p}']
        if t[0] == 'nc':
            rt.conn(j, f'{row}{p}', 'nc')
        else:
            rt.conn(j, f'{row}{p}', *t, stub=12.7 if t[0] == 'power' else 2.54)

def rtwo(lid, ref, x, y, value, top, bot, fp):
    s = rt.symbol(lid, [ref], value, x, y, fp=fp)
    rt.conn(s, 1, *top); rt.conn(s, 2, *bot)
    return s

# bus interface: slot select, clock gating, ID / readback register
P3 = ('power', 'power:+3V3')
rtwo('Device:R', 'R1', 230, 30, '10k', P3, ('global_label', 'SEL_N', 'input'), R0603)
rtwo('Device:R', 'R2', 250, 30, '10k', P3, ('global_label', 'OE_N', 'input'), R0603)
rtwo('Device:R', 'R3', 270, 30, '10k', P3, ('global_label', 'RESET_N', 'input'), R0603)
g = rt.symbol('74xGxx:74LVC1G32', ['U1'], '74LVC1G32', 240, 70)          # SRCLK_G = SCLK OR SEL_N
rt.conn(g, 1, 'global_label', 'SCLK', 'input'); rt.conn(g, 2, 'global_label', 'SEL_N', 'input')
rt.conn(g, 4, 'global_label', 'SRCLK_G', 'output'); rt.conn(g, 5, *P3); rt.conn(g, 3, *GD)
inv = rt.symbol('74xGxx:74LVC1G04', ['U2'], '74LVC1G04', 240, 100)       # SEL = NOT SEL_N
rt.conn(inv, 2, 'global_label', 'SEL_N', 'input'); rt.conn(inv, 4, 'label', 'SEL')
rt.conn(inv, 5, *P3); rt.conn(inv, 3, *GD)
idr = rt.symbol('74xx:74HC165', ['U3'], '74HC165', 310, 90)            # ID + readback of the 595 chain
rt.conn(idr, 1, 'label', 'SEL')                    # PL: load while idle, shift while selected
rt.conn(idr, 2, 'global_label', 'SCLK', 'input')
rt.conn(idr, 15, 'global_label', 'SEL_N', 'input')  # CE: clock only while selected
rt.conn(idr, 10, 'label', 'SER_END')
ID = 0x21                                            # type 2 (MX24), revision 1
for bit, pin in enumerate((11, 12, 13, 14, 3, 4, 5, 6)):
    rt.conn(idr, pin, *(P3 if (ID >> bit) & 1 else GD), stub=7.62)
rt.conn(idr, 9, 'label', 'ID_Q'); rt.conn(idr, 7, 'nc')
rt.conn(idr, 16, *P3); rt.conn(idr, 8, *GD)
buf = rt.symbol('74xGxx:74LVC1G125', ['U4'], '74LVC1G125', 240, 130)     # MISO only while selected
rt.conn(buf, 2, 'label', 'ID_Q'); rt.conn(buf, 1, 'global_label', 'SEL_N', 'input'); rt.conn(buf, 4, 'label', 'MISO')
rt.conn(buf, 5, *P3); rt.conn(buf, 3, *GD)
x = 300
for i in range(4):
    rtwo('Device:C', f'C{i+1}', x, 150, '100n', P3, GD, C0603); x += 15
# power LED
rtwo('Device:R', 'R4', 230, 170, '1k', P3, ('label', 'PWR_LED'), R0603)
d = rt.symbol('Device:LED', ['D1'], 'PWR', 230, 190)
rt.conn(d, 2, 'label', 'PWR_LED'); rt.conn(d, 1, *GD)

# local audio rails: +-15 V from the backplane -> +-12 V
u5 = rt.symbol('Regulator_Linear:L78L12_SOT89', ['U5'], 'L78L12', 270, 215)
rt.conn(u5, 3, 'power', 'power:+15V'); rt.conn(u5, 2, *GA); rt.conn(u5, 1, 'power', 'power:+12V')
u6 = rt.symbol('Regulator_Linear:L79L12_SOT89', ['U6'], 'L79L12', 270, 250)
rt.conn(u6, 2, 'power', 'power:-15V'); rt.conn(u6, 1, *GA); rt.conn(u6, 3, 'power', 'power:-12V')
x = 300
for i, (net, val) in enumerate((('+15V', '10u 25V'), ('-15V', '10u 25V'), ('+12V', '10u 25V'), ('-12V', '10u 25V'), ('+3V3', '10u'))):
    rtwo('Device:C', f'C{i+5}', x, 230, val, ('power', f'power:{net}'), GD if net == '+3V3' else GA, C1206); x += 15
# power flags (supplies come from the backplane)
for i, net in enumerate(('power:+15V', 'power:-15V', 'power:+3V3', 'power:GNDA', 'power:GNDD')):
    px, py = 230 + 22 * i, 275
    rt.power(net, (px, py)); rt.wire((px, py), (px + 7.62, py)); rt.power('power:PWR_FLAG', (px + 7.62, py))
for i in range(2):
    rt.symbol('Mechanical:MountingHole', [f'H{i+1}'], 'M2.5 panel', 360 + 15 * i, 30, fp='MountingHole:MountingHole_2.7mm_M2.5')

sheets_txt = []
for k in range(NCH):
    sx, sy = 340 + (k % 2) * 40, 45 + (k // 2) * 50
    w, h = 22, 26
    pins = [('SER_IN', 'input', sx, sy + 7.62, 180), ('SER_OUT', 'output', sx + w, sy + 7.62, 0),
            ('OUT_P', 'output', sx + w, sy + 15.24, 0), ('OUT_N', 'output', sx + w, sy + 20.32, 0)]
    pin_txt = ''.join(f'\n  (pin "{n}" {t} (at {px} {py} {a}) (effects (font (size 1.27 1.27)) (justify {"left" if a == 180 else "right"})) (uuid {U()}))'
                      for n, t, px, py, a in pins)
    sheets_txt.append(
        f'(sheet (at {sx} {sy}) (size {w} {h}) (fields_autoplaced) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {CH_SHEETS[k]})\n'
        f'  (property "Sheetname" "Salida {k+1}" (at {sx} {sy - 0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'  (property "Sheetfile" "canal.kicad_sch" (at {sx} {sy + h + 0.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))'
        f'{pin_txt}\n  (instances (project "{PROJ}" (path "/{ROOT}" (page "{k+2}")))))')
    ser_in = 'MOSI' if k == 0 else f'SER_{k}_{k+1}'
    ser_out = 'SER_END' if k == NCH - 1 else f'SER_{k+1}_{k+2}'
    for (n, t, px, py, a), lab in zip(pins, (ser_in, ser_out, f'OUT{k+1}_P', f'OUT{k+1}_N')):
        out = (-1, 0) if a == 180 else (1, 0)
        end = (px + out[0] * 2.54, py)
        rt.wire((px, py), end)
        rt._lab('label', lab, end, out)

note = (f'(text "DPB-MX24 - matriz 24 fuentes x 8 salidas, Eurocard 100 x 160 (DPB Rack). DIN 41612 C 3x32.\\n'
        f'Bus: SCLK/MOSI/MISO comunes; SEL_N propio de la ranura. Al bajar SEL_N se cargan 64 bits por MOSI;\\n'
        f'al subir SEL_N se fijan. MISO entrega primero el byte de ID (0x21 = MX24 rev 1, MSB primero) y luego\\n'
        f'el contenido anterior de los registros (verificacion). OE_N y RESET_N con pull-up: arranque en silencio.\\n'
        f'Tierras: GNDA (audio) y GNDD (logica) separadas; se unen solo en la fuente DPB-PSU." '
        f'(at 30 150 0) (effects (font (size 1.8 1.8)) (justify left bottom)) (uuid {U()}))')
rt.write(f'{OUT}/{PROJ}.kicad_sch', ROOT, 'DPB-MX24 matriz 24x8 (DPB Rack)', '\n'.join(sheets_txt) + '\n' + note, root=True, paper='A3')

open(f'{OUT}/sym-lib-table', 'w').write('(sym_lib_table\n  (lib (name "DPB")(type "KiCad")(uri "${KIPRJMOD}/DPB.kicad_sym")(options "")(descr "Simbolos DPB"))\n)\n')
json.dump({"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
           "sheets": [[ROOT, ""]] + [[s, f"Salida {k+1}"] for k, s in enumerate(CH_SHEETS)],
           "boards": [], "text_variables": {}}, open(f'{OUT}/{PROJ}.kicad_pro', 'w'), indent=2)
print('ok')
