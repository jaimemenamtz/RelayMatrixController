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

## Estado del ruteo (11 dic 2026): TERMINADO
- Primero se ruteó con Freerouting 1.9; las 2 conexiones que dejó abiertas (+3V3 y OE_N) se cerraron con un ruteador propio (`generador/finish_route.py`).
- DRC con las reglas del proyecto: **0 sin conectar, 0 errores de separación**. Quedan avisos menores de serigrafía (texto de los jacks sobre el borde) y 2 alivios térmicos con pocos rayos (PS1 pad 2 y J24 pad 3), que ya están conectados por pista.
- Los archivos de fabricación están en `fabricacion/`.
