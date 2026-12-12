# DPB · Hardware

| Carpeta | Qué es |
|---|---|
| `DPB_mini/` | Matriz de prueba 8 → 6 TRS con ESP32 integrado, bus de control (CTRL_IN/OUT) y firmware en `firmware/` |
| `DPB_rack/` | Sistema en rack Eurocard (DPB Rack): arquitectura y tarjetas, empezando por la matriz DPB-MX8 |
| `DPB_tarjeta_universal/` | Tarjeta universal de multiplexores (Eurocard 100 × 160, 8 canales × 24 fuentes) |

Abre el `.kicad_pro` de cada carpeta en KiCad 7 o posterior. Cada una trae su `LEEME.md`, los PDF y vistas en `docs/` y los scripts que la generaron en `generador/`.

Flujo de trabajo:
1. Los cambios se suben a la rama `hardware`.
2. En tu PC, ejecuta `git pull` con KiCad cerrado y vuelve a abrir el proyecto.
3. Si tú editas algo en KiCad, haz commit y push antes de pedir el siguiente cambio, para no pisarnos.
