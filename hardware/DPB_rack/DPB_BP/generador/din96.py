"""DIN 41612 type C, 3 rows x 32 (a/b/c) as a 3-unit symbol; pin numbers match KiCad footprint pads (a1..c32)."""
def symbol_text(name='DIN41612_C_96'):
    units = []
    for u, row in enumerate('abc', 1):
        pins = []
        for i in range(32):
            y = 39.37 - 2.54 * i
            pins.append(f'(pin passive line (at 7.62 {y:.2f} 180) (length 2.54)\n  (name "{row}{i+1}" (effects (font (size 1.27 1.27))))\n  (number "{row}{i+1}" (effects (font (size 1.27 1.27)))))')
        body = '(rectangle (start -2.54 41.91) (end 5.08 -41.91) (stroke (width 0.254) (type default)) (fill (type background)))'
        units.append(f'(symbol "{name}_{u}_1"\n{body}\n' + '\n'.join(pins) + ')')
    props = (f'(property "Reference" "J" (at -2.54 43.18 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
             f'(property "Value" "{name}" (at -2.54 -43.18 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
             f'(property "Footprint" "Connector_DIN:DIN41612_C_3x32_Male_Horizontal_THT" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
             f'(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n')
    return f'(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)\n{props}' + '\n'.join(units) + ')'
