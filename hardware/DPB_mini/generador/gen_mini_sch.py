import os, sys, json
os.environ.setdefault('DPB_OUT', '/home/claude/kicad_dpb/DPB_mini')
os.environ.setdefault('DPB_PROJ', 'DPB_mini')
os.environ['DPB_NCH'] = '6'
sys.path.insert(0, os.path.dirname(__file__))
from schcore import *

NIN = 8
GND = ('power', 'power:GND')

# ===================== channel sheet (x6) =====================
ch = Sheet([(f'/{ROOT}/{s}', k + 1) for k, s in enumerate(CH_SHEETS)])
def refs(prefix, n):
    return [f'{prefix}{k}{n:02d}' for k in range(1, NCH + 1)]

m = ch.symbol('DPB:ADG5207', refs('U', 1), 'ADG5207', 90, 95)
for i in range(8):
    ch.conn(m, 19 + i, 'global_label', f'SRC{i+1:02d}_P', 'input')
    ch.conn(m, 11 - i, 'global_label', f'SRC{i+1:02d}_N', 'input')
ch.conn(m, 28, 'label', 'MUX_P'); ch.conn(m, 2, 'label', 'MUX_N')
for num, nm in ((17, 'A0'), (16, 'A1'), (15, 'A2'), (18, 'EN')):
    ch.conn(m, num, 'label', nm)
ch.conn(m, 1, 'power', 'power:+12V'); ch.conn(m, 27, 'power', 'power:-12V'); ch.conn(m, 12, 'power', 'power:GND')

oa = 'Amplifier_Operational:OPA2134'
u1 = ch.symbol(oa, refs('U', 2), 'OPA1642', 200, 70, unit=1)
u2 = ch.symbol(oa, refs('U', 2), 'OPA1642', 200, 105, unit=2)
u3 = ch.symbol(oa, refs('U', 2), 'OPA1642', 240, 88, unit=3)
ch.conn(u1, 3, 'label', 'MUX_P'); ch.conn(u1, 2, 'label', 'BUF_P'); ch.conn(u1, 1, 'label', 'BUF_P')
ch.conn(u2, 5, 'label', 'MUX_N'); ch.conn(u2, 6, 'label', 'BUF_N'); ch.conn(u2, 7, 'label', 'BUF_N')
ch.conn(u3, 8, 'power', 'power:+12V', stub=7.62); ch.conn(u3, 4, 'power', 'power:-12V', stub=7.62)

cnt = {'R': 1, 'C': 1}
def two(lid, prefix, x, y, value, top, bot, fp):
    s = ch.symbol(lid, refs(prefix, cnt[prefix]), value, x, y, fp=fp); cnt[prefix] += 1
    ch.conn(s, 1, *top); ch.conn(s, 2, *bot)
R0603 = 'Resistor_SMD:R_0603_1608Metric'; C0603 = 'Capacitor_SMD:C_0603_1608Metric'
two('Device:R', 'R', 180, 140, '100', ('label', 'BUF_P'), ('hierarchical_label', 'OUT_P', 'output'), R0603)
two('Device:R', 'R', 195, 140, '100', ('label', 'BUF_N'), ('hierarchical_label', 'OUT_N', 'output'), R0603)
two('Device:R', 'R', 215, 140, '100k', ('label', 'MUX_P'), GND, R0603)
two('Device:R', 'R', 230, 140, '100k', ('label', 'MUX_N'), GND, R0603)

sr = ch.symbol('74xx:74HC595', refs('U', 3), '74HC595', 90, 200)
for num, nm in ((15, 'A0'), (1, 'A1'), (2, 'A2'), (3, 'EN'), (4, 'ACT')):
    ch.conn(sr, num, 'label', nm)
for num in (5, 6, 7):
    ch.conn(sr, num, 'nc')
ch.conn(sr, 14, 'hierarchical_label', 'SER_IN', 'input')
ch.conn(sr, 9, 'hierarchical_label', 'SER_OUT', 'output')
ch.conn(sr, 11, 'global_label', 'SRCLK', 'input')
ch.conn(sr, 12, 'global_label', 'RCLK', 'input')
ch.conn(sr, 13, 'global_label', 'OE_N', 'input')
ch.conn(sr, 10, 'power', 'power:+3V3', stub=20.32); ch.conn(sr, 16, 'power', 'power:+3V3'); ch.conn(sr, 8, 'power', 'power:GND')
two('Device:R', 'R', 150, 200, '10k', ('label', 'EN'), GND, R0603)
two('Device:R', 'R', 165, 195, '1k', ('label', 'ACT'), ('label', 'ACT_LED'), R0603)
led = ch.symbol('Device:LED', refs('D', 1), 'verde', 165, 215)
ch.conn(led, 2, 'label', 'ACT_LED'); ch.conn(led, 1, 'power', 'power:GND')
x = 200
for net in ('+12V', '-12V', '+12V', '-12V', '+3V3'):
    two('Device:C', 'C', x, 200, '100n', ('power', f'power:{net}'), GND, C0603); x += 15

notes = (f'(text "Salida: elige 1 de 8 entradas balanceadas (ADG5207).\\n'
         f'74HC595: QA-QC = direccion, QD = habilitacion, QE = LED de salida activa.\\n'
         f'Al encender OE_N esta en alto: EN queda en 0 por la 10k y la salida en silencio." '
         f'(at 40 250 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {U()}))')
ch.write(f'{OUT}/canal.kicad_sch', CH_FILE_UUID, 'DPB mini - salida', notes)

# ===================== root sheet =====================
rt = Sheet([(f'/{ROOT}', 0)])
JACK = 'Connector_Audio:AudioJack3'
for n in range(NIN):
    j = rt.symbol(JACK, [f'J{n+1}'], f'IN{n+1}', 30, 30 + 35 * n)
    rt.conn(j, 'T', 'label', f'IN{n+1}_T'); rt.conn(j, 'R', 'label', f'IN{n+1}_R'); rt.conn(j, 'S', *GND, stub=10.16)
for n in range(NIN):
    for k, (src, dst) in enumerate(((f'IN{n+1}_T', f'SRC{n+1:02d}_P'), (f'IN{n+1}_R', f'SRC{n+1:02d}_N'))):
        s = rt.symbol('Device:R', [f'R{2*n+k+1}'], '1k', 80 + 22 * k, 30 + 35 * n, fp=R0603)
        rt.conn(s, 1, 'label', src); rt.conn(s, 2, 'global_label', dst, 'input')
for k in range(NCH):
    j = rt.symbol(JACK, [f'J{11+k}'], f'OUT{k+1}', 160, 30 + 35 * k)
    rt.conn(j, 'T', 'label', f'OUT{k+1}_P'); rt.conn(j, 'R', 'label', f'OUT{k+1}_N'); rt.conn(j, 'S', *GND, stub=10.16)

# ESP32-S3-DevKitC-1 headers
CONN = 'Connector_Generic:Conn_01x22'
jl = rt.symbol(CONN, ['J21'], 'ESP32-S3 J1', 250, 70)
jr = rt.symbol(CONN, ['J22'], 'ESP32-S3 J3', 320, 70)
J1MAP = {1: ('power', 'power:+3V3'), 2: ('power', 'power:+3V3'), 16: ('global_label', 'RCLK', 'output'),
         17: ('label', 'SER_IN'), 18: ('global_label', 'SRCLK', 'output'), 19: ('global_label', 'OE_N', 'output'),
         20: ('label', 'MUTE'), 21: ('power', 'power:+5V'), 22: GND}
for p in range(1, 23):
    t = J1MAP.get(p)
    if t is None:
        rt.conn(jl, p, 'nc')
    else:
        rt.conn(jl, p, *t, stub=15.24 if t[0] == 'power' else 2.54)
for p in range(1, 23):
    if p in (1, 21, 22):
        rt.conn(jr, p, *GND, stub=15.24)
    else:
        rt.conn(jr, p, 'nc')

def rtwo(lid, ref, x, y, value, top, bot, fp):
    s = rt.symbol(lid, [ref], value, x, y, fp=fp)
    rt.conn(s, 1, *top); rt.conn(s, 2, *bot)
    return s
sw = rt.symbol('Switch:SW_Push', ['SW1'], 'MUTE', 250, 160)
rt.conn(sw, 1, 'label', 'MUTE'); rt.conn(sw, 2, *GND)
rtwo('Device:R', 'R17', 290, 160, '10k', ('power', 'power:+3V3'), ('global_label', 'OE_N', 'input'), R0603)


# control bus: CTRL_IN (from a separate control card) and CTRL_OUT (to the next matrix card)
CTRL = {1: ('power', 'power:+12V'), 2: ('power', 'power:-12V'), 3: GND, 4: GND, 5: ('power', 'power:+3V3'), 6: GND,
        8: ('global_label', 'SRCLK', 'input'), 9: ('global_label', 'RCLK', 'input'), 10: ('global_label', 'OE_N', 'input')}
for ref, val, x, ser in (('J23', 'CTRL_IN', 250, ('label', 'SER_IN')), ('J24', 'CTRL_OUT', 330, ('label', 'SER_END'))):
    j = rt.symbol('Connector_Generic:Conn_02x05_Odd_Even', [ref], val, x, 215)
    for p in range(1, 11):
        t = ser if p == 7 else CTRL[p]
        rt.conn(j, p, *t, stub=17.78 if t[0] == 'power' else 5.08)

# power: USB 5 V (from DevKit) -> TMA-0515D -> ferrite -> 78L12 / 79L12
ps = rt.symbol('Converter_DCDC:TMA-0515D', ['PS1'], 'TMA-0515D', 250, 300)
rt.conn(ps, 1, 'power', 'power:+5V'); rt.conn(ps, 2, *GND)
rt.conn(ps, 6, 'label', 'V15P_RAW'); rt.conn(ps, 5, *GND); rt.conn(ps, 4, 'label', 'V15N_RAW')
fb1 = rtwo('Device:FerriteBead', 'FB1', 300, 290, '600R@100MHz', ('label', 'V15P_RAW'), ('label', 'V15P_F'), 'Inductor_SMD:L_0805_2012Metric')
fb2 = rtwo('Device:FerriteBead', 'FB2', 320, 290, '600R@100MHz', ('label', 'V15N_RAW'), ('label', 'V15N_F'), 'Inductor_SMD:L_0805_2012Metric')
u1 = rt.symbol('Regulator_Linear:L78L12_SOT89', ['U1'], 'L78L12', 370, 290)
rt.conn(u1, 3, 'label', 'V15P_F'); rt.conn(u1, 2, *GND); rt.conn(u1, 1, 'power', 'power:+12V')
u2 = rt.symbol('Regulator_Linear:L79L12_SOT89', ['U2'], 'L79L12', 370, 325)
rt.conn(u2, 2, 'label', 'V15N_F'); rt.conn(u2, 1, *GND); rt.conn(u2, 3, 'power', 'power:-12V')
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
x = 250
for i, (top, val) in enumerate(((('power', 'power:+5V'), '47u 10V'), (('label', 'V15P_RAW'), '10u 25V'), (('label', 'V15N_RAW'), '10u 25V'),
                                (('label', 'V15P_F'), '10u 25V'), (('label', 'V15N_F'), '10u 25V'),
                                (('power', 'power:+12V'), '10u 25V'), (('power', 'power:-12V'), '10u 25V'))):
    rtwo('Device:C', f'C{i+1}', x, 370, val, top, GND, C1206); x += 18
# rail LEDs
rtwo('Device:R', 'R18', 430, 290, '10k', ('power', 'power:+12V'), ('label', 'LEDP'), R0603)
d1 = rt.symbol('Device:LED', ['D1'], '+12V', 430, 320)
rt.conn(d1, 2, 'label', 'LEDP'); rt.conn(d1, 1, *GND)
rtwo('Device:R', 'R19', 470, 290, '10k', ('label', 'LEDN'), ('power', 'power:-12V'), R0603)
d2 = rt.symbol('Device:LED', ['D2'], '-12V', 470, 320)
rt.conn(d2, 2, *GND); rt.conn(d2, 1, 'label', 'LEDN')
for i, net in enumerate(('power:+5V', 'power:+3V3', 'power:GND')):
    px, py = 40 + 25 * i, 340
    rt.power(net, (px, py)); rt.wire((px, py), (px + 7.62, py)); rt.power('power:PWR_FLAG', (px + 7.62, py))
for i in range(4):
    rt.symbol('Mechanical:MountingHole', [f'H{i+1}'], 'M3', 40 + 15 * i, 370)

sheets_txt = []
for k in range(NCH):
    sx, sy = 420 + (k % 2) * 75, 30 + (k // 2) * 60
    w, h = 30, 28
    pins = [('SER_IN', 'input', sx, sy + 7.62, 180), ('SER_OUT', 'output', sx + w, sy + 7.62, 0),
            ('OUT_P', 'output', sx + w, sy + 15.24, 0), ('OUT_N', 'output', sx + w, sy + 20.32, 0)]
    pin_txt = ''.join(f'\n  (pin "{n}" {t} (at {px} {py} {a}) (effects (font (size 1.27 1.27)) (justify {"left" if a == 180 else "right"})) (uuid {U()}))'
                      for n, t, px, py, a in pins)
    sheets_txt.append(
        f'(sheet (at {sx} {sy}) (size {w} {h}) (fields_autoplaced) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {CH_SHEETS[k]})\n'
        f'  (property "Sheetname" "Salida {k+1}" (at {sx} {sy - 0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'  (property "Sheetfile" "canal.kicad_sch" (at {sx} {sy + h + 0.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))'
        f'{pin_txt}\n  (instances (project "{PROJ}" (path "/{ROOT}" (page "{k+2}")))))')
    ser_in = 'SER_IN' if k == 0 else f'SER_{k}_{k+1}'
    ser_out = 'SER_END' if k == NCH - 1 else f'SER_{k+1}_{k+2}'
    for (n, t, px, py, a), lab in zip(pins, (ser_in, ser_out, f'OUT{k+1}_P', f'OUT{k+1}_N')):
        out = (-1, 0) if a == 180 else (1, 0)
        end = (px + out[0] * 2.54, py)
        rt.wire((px, py), end)
        rt._lab('label', lab, end, out)

note = (f'(text "DPB mini - caja de prueba: 8 entradas TRS balanceadas -> 6 salidas TRS.\\n'
        f'Control: ESP32-S3-DevKitC-1 en zocalos (GPIO11 SER, GPIO12 SRCLK, GPIO10 RCLK, GPIO13 OE_N, GPIO14 MUTE).\\n'
        f'Alimentacion: USB-C del ESP32 (5 V) -> TMA-0515D -> 78L12/79L12 = +/-12 V para audio.\\n'
        f'Entradas con 1k en serie: protegen los mux al conectar en caliente o con la caja apagada.\\n'
        f'J23 CTRL_IN / J24 CTRL_OUT: bus de control para tarjeta de control aparte o para encadenar matrices.\\n'
        f'Tarjeta esclava (sin ESP32): no poblar PS1, FB1-2, U1-U2, C1-C5; los +/-12 V y 3V3 llegan por CTRL_IN." '
        f'(at 30 405 0) (effects (font (size 2 2)) (justify left bottom)) (uuid {U()}))')
rt.write(f'{OUT}/{PROJ}.kicad_sch', ROOT, 'DPB mini - matriz de prueba 8x6', '\n'.join(sheets_txt) + '\n' + note, root=True, paper='A2')

open(f'{OUT}/sym-lib-table', 'w').write('(sym_lib_table\n  (lib (name "DPB")(type "KiCad")(uri "${KIPRJMOD}/DPB.kicad_sym")(options "")(descr "Simbolos DPB"))\n)\n')
json.dump({"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
           "sheets": [[ROOT, ""]] + [[s, f"Salida {k+1}"] for k, s in enumerate(CH_SHEETS)],
           "boards": [], "text_variables": {}}, open(f'{OUT}/{PROJ}.kicad_pro', 'w'), indent=2)
print('ok')
