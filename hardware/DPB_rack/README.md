# DPB Rack

Es el sistema modular en gabinete Eurocard 3U: tarjetas de 100 × 160 mm que entran por el frente y se conectan atrás a un backplane con DIN 41612.

| Tarjeta | Carpeta | Estado |
|---|---|---|
| **DPB-MX8**, matriz 8 × 8 | `DPB_MX8/` | v0.1: esquemático, PCB de 4 capas ruteada (DRC limpio) y archivos de fabricación |
| **DPB-BP**, backplane | (pendiente) | DIN 41612 hembra por ranura, DB25 Tascam, SEL_N por ranura |
| **DPB-CPU**, ESP32-S3 + Ethernet W5500 | (pendiente) | RJ45 y USB-C de servicio |
| **DPB-PSU**, fuente | (pendiente) | ±15 V, +5 V, +3.3 V, +48 V |
| **DPB-PH**, phantom y encendido | (pendiente) | |

La arquitectura y el reparto de pines del bus están en `ARQUITECTURA.md`.
