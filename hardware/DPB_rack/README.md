# DPB Rack

Es el sistema modular en gabinete Eurocard 3U: tarjetas de 100 × 160 mm que entran por el frente y se conectan atrás a un backplane con DIN 41612.

| Tarjeta | Carpeta | Estado |
|---|---|---|
| **DPB-MX24**, matriz 24 fuentes × 8 salidas (la principal; 3 iguales) | `DPB_MX24/` | v0.1: esquemático listo; PCB de 4 capas colocada, ruteo en proceso |
| **DPB-MX8**, matriz 8 × 8 (versión sencilla) | `DPB_MX8/` | v0.1 ruteada, con reparto de pines preliminar (hay que actualizarla al estándar) |
| **DPB-BP**, backplane | `DPB_BP/` | v0.1: esquemático (7 ranuras, 9 DB25 Tascam, SEL_N por ranura); PCB de 342 × 128 mm acomodada, sin rutear |
| **DPB-CPU**, ESP32-S3 + Ethernet W5500 | (pendiente) | RJ45 y USB-C de servicio |
| **DPB-PSU**, fuente | (pendiente) | ±15 V, +5 V, +3.3 V, +48 V |
| **DPB-PH**, phantom y encendido | (pendiente) | |

La arquitectura y el reparto de pines del bus están en `ARQUITECTURA.md`.
