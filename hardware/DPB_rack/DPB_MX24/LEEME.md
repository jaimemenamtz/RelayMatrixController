# DPB-MX24 · Matriz 24 fuentes × 8 salidas (DPB Rack) v0.1

Es la tarjeta de matriz principal del rack, una evolución de la tarjeta universal. Es una Eurocard de **100 × 160 mm y 4 capas**, con el **DIN 41612 tipo C de 3 × 32** atrás (el mismo estándar que el backplane DPB-BP).

## Uso en el rack (mismo diseño, 3 tarjetas)
| Ranura | Alimenta | Fuentes que usa |
|---|---|---|
| MX-A | Entradas de los 8 EQ | 1–8 (pres) |
| MX-B | Entradas de los 8 compresores | 1–16 (pres + EQ) |
| MX-C | 8 salidas a la interfaz | 1–24 (pres + EQ + comps) |

**Recomendación:** pobla las 3 tarjetas completas, para que sean intercambiables y una sola de repuesto cubra cualquier ranura.

## Por salida (hoja `canal.kicad_sch` × 8)
- **Mux:** 3 × ADG5207 con salidas unidas. Las fuentes 1–8 van al primero, las 9–16 al segundo y las 17–24 al tercero.
- **Buffer:** OPA1642 como seguidor en cada pata, con 100 Ω de salida y 100 k a tierra.
- **Registro:** 74HC595. QA–QC dan la dirección, QD–QF la habilitación de cada mux y QG el LED frontal.

## Bus (igual que la MX8, ver `../ARQUITECTURA.md`)
- **Selección:** con SEL_N bajo se cargan **64 bits**: primero la salida 8 y al final la salida 1. Cada byte va en el formato `0 L E3 E2 E1 A2 A1 A0`, con el MSB primero.
- **Fijado:** al subir SEL_N los valores se fijan en las salidas.
- **MISO:** entrega primero el ID **0x21** (tipo 2 = MX24, revisión 1) y luego los 64 bits que había antes, para verificar.
- **Regla de seguridad del firmware:** en cada salida, **como máximo una** de E1/E2/E3 puede estar activa.
- **Arranque:** OE_N y RESET_N tienen pull-up, así que la tarjeta arranca en silencio.

## Pines del DIN 41612
- **a/c 1–24:** fuentes SRC01–24 (+ en a, − en c).
- **a/c 25–32:** salidas 1–8.
- **Fila b:** alimentación y bus estándar del rack.
