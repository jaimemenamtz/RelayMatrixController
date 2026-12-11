# Rutear la DPB mini con Freerouting

La placa ya trae las reglas de diseño para JLCPCB, dentro de `DPB_mini.kicad_pro`:

| Clase | Pista | Separación | Vía |
|---|---|---|---|
| Default (señales) | 0.25 mm | 0.20 mm | 0.6 / 0.3 mm |
| Power (±12 V, +5 V, +3V3, GND, V15*) | 0.60 mm | 0.25 mm | 0.8 / 0.4 mm |

También trae una zona de exclusión bajo la antena del ESP32 y un plano de GND en B.Cu.

## Opción A: plugin dentro de KiCad (la más fácil)
1. Abre KiCad → **Gestor de plugins y contenido** → busca **Freerouting** → Instalar. Necesita Java instalado en tu PC.
2. Haz `git pull` y abre `DPB_mini.kicad_pcb`.
3. En el editor de PCB: **Herramientas → Plugins externos → Freerouting**. Ruteará solo y al terminar importa las pistas.

## Opción B: manual
1. Descarga Freerouting desde freerouting.app o desde la sección Releases de GitHub.
2. Abre en Freerouting el archivo `DPB_mini.dsn`, que ya está en esta carpeta. Si moviste algo, expórtalo de nuevo desde KiCad con **Archivo → Exportar → Specctra DSN**.
3. Deja que termine los pases y guarda la sesión (`.ses`).
4. En KiCad: **Archivo → Importar → Specctra Session**.

## Después de rutear
1. Presiona **B** para rellenar el plano de GND.
2. Abre **Inspeccionar → Verificador de reglas (DRC)**. Lo ideal es 0 errores y 0 conexiones sin rutear.
3. Haz commit y push, y yo reviso el DRC y genero los archivos de fabricación (Gerbers, taladros y, si pides ensamble, BOM y CPL).

## Estado del ruteo (10 dic 2026)
Freerouting ruteó la placa completa en 2 capas, con plano de GND en ambas caras. El DRC no marca errores de separación. Quedan **11 conexiones por terminar a mano** (Inspeccionar → DRC → 'Sin conectar' te lleva a cada una):

- @(127.8088 mm, 126.5639 mm): Track [/OUT5_P] on F.Cu, length 1.2073 mm  ↔  @(143.7850 mm, 155.1250 mm): PTH pad T [/OUT5_P] of J15
- @(105.3942 mm, 129.5731 mm): Track [/SER_3_4] on F.Cu, length 0.7437 mm  ↔  @(118.8625 mm, 128.0250 mm): Pad 14 [/SER_3_4] of U403 on F.Cu
- @(118.8625 mm, 131.2750 mm): Pad 9 [/SER_4_5] of U403 on F.Cu  ↔  @(129.0384 mm, 129.2094 mm): Track [/SER_4_5] on F.Cu, length 1.3031 mm
- @(78.0000 mm, 136.1750 mm): Pad 2 [/Salida 2/ACT_LED] of R206 on F.Cu  ↔  @(82.0000 mm, 136.0625 mm): Pad 2 [/Salida 2/ACT_LED] of D201 on F.Cu
- @(90.0018 mm, 117.6000 mm): Via [/Salida 3/A2] on F.Cu - B.Cu  ↔  @(95.1375 mm, 127.3750 mm): Pad 2 [/Salida 3/A2] of U303 on F.Cu
- @(100.8625 mm, 106.2250 mm): Pad 15 [/Salida 3/A2] of U301 on F.Cu  ↔  @(90.0018 mm, 117.6000 mm): Via [/Salida 3/A2] on F.Cu - B.Cu
- @(95.1375 mm, 98.4250 mm): Track [/Salida 3/MUX_N] on F.Cu, length 0.9720 mm  ↔  @(94.0528 mm, 102.8855 mm): Track [/Salida 3/MUX_N] on B.Cu, length 0.6388 mm
- @(77.1375 mm, 101.6750 mm): Track [SRC05_N] on F.Cu, length 0.6375 mm  ↔  @(95.1375 mm, 101.6750 mm): Track [SRC05_N] on F.Cu, length 1.4902 mm
- @(100.8625 mm, 100.3750 mm): Pad 24 [SRC06_P] of U301 on F.Cu  ↔  @(118.8625 mm, 100.3750 mm): Track [SRC06_P] on F.Cu, length 6.0662 mm
- @(64.8625 mm, 100.3750 mm): Pad 24 [SRC06_P] of U101 on F.Cu  ↔  @(82.8625 mm, 100.3750 mm): Pad 24 [SRC06_P] of U201 on F.Cu
- @(100.8625 mm, 100.3750 mm): Pad 24 [SRC06_P] of U301 on F.Cu  ↔  @(82.8625 mm, 100.3750 mm): Pad 24 [SRC06_P] of U201 on F.Cu

Después de cerrarlas: presiona B, corre el DRC (0 sin conectar) y haz push. Con eso genero los Gerbers.
