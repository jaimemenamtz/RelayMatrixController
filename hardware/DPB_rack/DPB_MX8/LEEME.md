# DPB-MX8 · Matriz 8 × 8 (DPB Rack) v0.1

Es una tarjeta Eurocard de **100 × 160 mm** y 2 capas que entra por el frente al gabinete de 3U y se conecta atrás al backplane **DPB-BP** con un **DIN 41612 tipo C de 3 × 32** (macho de ángulo recto).

## Qué hace
- **Matriz:** 8 entradas balanceadas y 8 salidas balanceadas. Cada salida elige cualquiera de las 8 entradas o queda apagada; varias salidas pueden tomar la misma entrada.
- **Por salida** (hoja `canal.kicad_sch`, que se usa 8 veces):
  - ADG5207 como mux diferencial de 8:1.
  - OPA1642 como seguidor en cada pata, con 100 Ω de salida y 100 k a tierra.
  - 74HC595: QA–QC dirección, QD habilitación, QE LED frontal.
- **Rieles de audio locales:** el backplane trae ±15 V y la tarjeta los baja a **±12 V** con 78L12 y 79L12.
- **Tierras:** GNDA para audio, en el plano inferior, y GNDD para lógica, en el plano superior. Se unen solo en la fuente DPB-PSU.

## Interfaz de bus
| Señal | Pin DIN | Función |
|---|---|---|
| SCLK | a26 | Reloj SPI (común) |
| MOSI | b26 | Datos hacia la tarjeta (común) |
| MISO | c26 | Datos desde la tarjeta (común, solo maneja la línea cuando está seleccionada) |
| SEL_N | a27 | Selección **de esta ranura** (el backplane la cablea distinta en cada ranura). Tiene pull-up. |
| OE_N | b27 | Bajo = salidas activas. Tiene pull-up, así que arranca en silencio. |
| RESET_N | c27 | Borra los registros. Tiene pull-up. |

La lógica de bus usa un 74LVC1G32, un 74LVC1G04, un 74LVC1G125 y un 74HC165.

## Protocolo (SPI modo 0)
1. La CPU baja **SEL_N** de la ranura.
2. Envía **64 bits** por MOSI: primero el byte de la **salida 8** y al final el de la salida 1. Cada byte va en el formato `000L E A2 A1 A0`, donde L es el LED y E la habilitación, y el MSB va primero.
3. Al mismo tiempo, por MISO recibe primero el **byte de ID** (`0x11` = tipo 1 MX8, revisión 1) y después los 64 bits que había antes en los registros, que sirven para verificar.
4. Sube **SEL_N**: los nuevos valores se fijan en las salidas al mismo tiempo.

Con SEL_N en alto la tarjeta ignora SCLK, así que las demás ranuras no se ven afectadas.

## Distribución
| Zona | Qué hay |
|---|---|
| Frente (x = 0) | 8 LEDs de salida activa (S1–S8) y el LED de alimentación |
| Centro (x ≈ 20–60) | Lógica de bus, registro de ID y reguladores |
| Filas de canal (x ≈ 65–135) | 74HC595 → OPA1642 → ADG5207, una fila por salida |
| Fondo (x = 160) | DIN 41612 |

Tiene 2 barrenos M2.5 al frente para el panel.

## Para regenerar
Desde `generador/`:
1. Corre `gen_mx8_sch.py`.
2. Exporta el netlist con `kicad-cli sch export netlist`.
3. Corre `gen_mx8_pcb.py`.
4. Rutea con `route_board.py` o importa la sesión con `import_ses.py`.
5. Cierra lo que quede con `finish_route.py`.
