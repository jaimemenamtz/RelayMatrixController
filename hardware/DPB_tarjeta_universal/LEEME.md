# DPB · Tarjeta universal de multiplexores (v0.1)

Abre `DPB_mux.kicad_pro` en KiCad 7 o posterior. Si usas KiCad 8 o 9, te pedirá actualizar el formato al guardar.

## Qué es
- Una tarjeta que se usa en las tres posiciones del sistema. Tiene 8 canales y cada canal elige 1 de 24 fuentes balanceadas.
- Usa la misma PCB en las tres posiciones; solo cambia qué chips pones:
  - **EQ**: solo el primer ADG5207 de cada canal (Ux01). Fuentes 1–8 = pres.
  - **COMP**: Ux01 y Ux02. Fuentes 1–8 = pres, 9–16 = EQ.
  - **SALIDAS**: los tres (Ux01–Ux03). Fuentes 1–8 = pres, 9–16 = EQ, 17–24 = comp.
  - Las fuentes que no uses van a GND en el backplane.

## Por canal (hoja `canal.kicad_sch`, se usa 8 veces)
- 3 × ADG5207 (TSSOP-28). Sus salidas DA y DB van unidas.
- 1 × OPA2134 (SOIC-8) como seguidor en cada pata, con 100 Ω de salida y 100 k a GND para que la entrada no quede flotando.
- 1 × 74HC595 (TSSOP-16) alimentado a 3.3 V:
  - QA–QC: dirección común A0–A2.
  - QD–QF: habilitación de cada mux.
  - QG–QH: libres.
- 3 × 10 k de pull-down en los EN. Con OE_N en alto, que es como arranca la tarjeta gracias a R1, los 595 quedan en alta impedancia y todos los mux apagados: la tarjeta enciende en silencio.
- Cada chip lleva sus capacitores de 100 nF.

## Conectores (borde del backplane)
| Ref | Tipo | Señales |
|---|---|---|
| J1 | IDC 2×25 | 1–2 GND; 3–50 SRC01_P/N … SRC24_P/N (cada fuente en un par de pines vecinos) |
| J2 | IDC 2×10 | 1–2 y 19–20 GND; 3–18 OUT1_P/N … OUT8_P/N |
| J3 | IDC 2×6 | 1 +15 V, 2 −15 V, 5 +3V3, 7 SER_IN, 8 SER_OUT, 9 SRCLK, 10 RCLK, 11 OE_N; resto GND |

La cadena es SER_IN → canal 1 … canal 8 → SER_OUT, que va a la siguiente tarjeta. Las tres tarjetas usan 24 registros y 192 bits por la misma línea SPI del ESP32.

## PCB
- Eurocard de 160 × 100 mm, 4 capas:
  - F.Cu: señales.
  - In1: plano de GND.
  - In2: GND; se puede dividir para ±15 V.
  - B.Cu: señales.
- Las piezas están colocadas pero **sin rutear**. Las fuentes forman un bus de 48 líneas que pasa por los 8 canales, por eso conviene usar 4 capas. Presiona **B** para rellenar las zonas.
- 179 componentes y 4 barrenos M3 en las esquinas.

## Para regenerar
La carpeta `generador/` tiene los scripts en Python que crearon el proyecto:
1. Corre `gen_sch.py`.
2. Exporta el netlist con `kicad-cli sch export netlist`.
3. Corre `gen_pcb.py`.
