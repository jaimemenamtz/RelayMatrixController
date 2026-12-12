# DPB mini · Archivos de fabricación (v0.1)

| Archivo | Para qué |
|---|---|
| `DPB_mini_gerbers.zip` | **Esto es lo que se sube al fabricante.** Contiene los Gerbers de las 2 capas, máscara, serigrafía, pasta y contorno, más los taladros PTH y NPTH. |
| `gerbers/` | Los mismos archivos sueltos, más los mapas de taladros en PDF. |
| `DPB_mini_lista_materiales.csv` | Lista de materiales: cantidad, valor, designadores, huella y parte sugerida. |
| `DPB_mini_posiciones_smd.csv` | Posición y rotación de cada pieza SMD (solo cara superior). Se usa si pides ensamble. |

## Datos para cotizar
| Parámetro | Valor |
|---|---|
| Capas | 2 |
| Tamaño | 160 × 130 mm |
| Material y espesor | FR-4, 1.6 mm |
| Cobre | 1 oz (35 µm) |
| Pista / separación mínimas | 0.25 mm / 0.15 mm |
| Taladro mínimo | 0.30 mm (vías de 0.6 / 0.3 mm) |
| Acabado | ENIG recomendado (los TSSOP de paso 0.65 mm se sueldan mejor); HASL sin plomo también sirve |
| Máscara y serigrafía | El color que quieras |

## Ensamble
- **Piezas SMD:** todas van en la cara superior: mux, op-amps, registros, reguladores, resistencias, capacitores, LEDs y ferritas.
- **Piezas de agujero pasado, a mano:** los 14 jacks, los 2 zócalos de 1×22 del ESP32, los 2 headers IDC, el convertidor TMA-0515D y el botón MUTE.
- **Tarjeta esclava** (sin ESP32): no pobles PS1, FB1–FB2, U1–U2 ni C1–C5.

## Antes de mandar a fabricar
1. **Revisa la separación de los pines del ESP32.** Imprime `gerbers/DPB_mini-F_Cu.gtl` a escala 1:1 (o la vista de la placa) y pon el ESP32-S3-DevKitC-1 encima. En la placa las filas están a 25.4 mm.
2. **Revisa los jacks.** Confirma que los NRJ6HF-1 que consigas coincidan con la huella; si compras otro modelo, avísame para cambiarla.
3. **DRC final:** 0 conexiones sin rutear y 0 errores de separación con las reglas del proyecto. Quedan avisos menores de serigrafía, que no afectan la placa.
