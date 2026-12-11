"""Custom ADG5207 (TSSOP-28) symbol, pinout from ADI datasheet Table 10."""

def pin(ptype, x, y, ang, name, num, hide=False):
    return (f'(pin {ptype} line (at {x} {y} {ang}) (length 2.54){" hide" if hide else ""}\n'
            f'  (name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'  (number "{num}" (effects (font (size 1.27 1.27)))))')


def symbol_text(name='ADG5207'):
    pins = []
    # left: S1A..S8A (19..26), S1B..S8B (11..4)
    for i in range(8):
        pins.append(pin('passive', -12.7, 20.32 - 2.54 * i, 0, f'S{i+1}A', 19 + i))
    for i in range(8):
        pins.append(pin('passive', -12.7, -2.54 - 2.54 * i, 0, f'S{i+1}B', 11 - i))
    # right
    pins.append(pin('passive', 12.7, 20.32, 180, 'DA', 28))
    pins.append(pin('passive', 12.7, 17.78, 180, 'DB', 2))
    pins.append(pin('input', 12.7, -12.7, 180, 'A0', 17))
    pins.append(pin('input', 12.7, -15.24, 180, 'A1', 16))
    pins.append(pin('input', 12.7, -17.78, 180, 'A2', 15))
    pins.append(pin('input', 12.7, -20.32, 180, 'EN', 18))
    # power
    pins.append(pin('power_in', -5.08, 27.94, 270, 'VDD', 1))
    pins.append(pin('power_in', 5.08, 27.94, 270, 'VSS', 27))
    pins.append(pin('power_in', 0, -27.94, 90, 'GND', 12))
    # NC
    pins.append(pin('no_connect', -5.08, -25.4, 90, 'NC', 3, True))
    pins.append(pin('no_connect', 5.08, -25.4, 90, 'NC', 13, True))
    pins.append(pin('no_connect', 7.62, -25.4, 90, 'NC', 14, True))
    body = ('(rectangle (start -10.16 25.4) (end 10.16 -25.4)\n'
            '  (stroke (width 0.254) (type default)) (fill (type background)))')
    props = (
        f'(property "Reference" "U" (at -10.16 26.67 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'(property "Value" "{name}" (at 3.81 26.67 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'(property "Footprint" "Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'(property "Datasheet" "https://www.analog.com/media/en/technical-documentation/data-sheets/ADG5206_5207.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'(property "ki_description" "Mux diferencial 8:1, +/-22 V, latch-up proof" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n')
    return (f'(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)\n{props}'
            f'(symbol "{name}_0_1"\n{body})\n'
            f'(symbol "{name}_1_1"\n' + '\n'.join(pins) + '))')
