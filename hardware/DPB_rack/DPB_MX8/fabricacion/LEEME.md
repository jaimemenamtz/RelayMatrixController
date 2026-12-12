# DPB-MX8 · Archivos de fabricación (v0.1)

| Archivo | Para qué |
|---|---|
| `DPB_MX8_gerbers.zip` | Lo que se sube al fabricante: 4 capas de cobre, máscara, serigrafía, pasta, contorno y taladros |
| `gerbers/` | Los mismos archivos sueltos, más los mapas de taladros en PDF |
| `DPB_MX8_lista_materiales.csv` | Lista de materiales con la parte sugerida |
| `DPB_MX8_posiciones_smd.csv` | Posiciones SMD, todas en la cara superior; solo se usa si pides ensamble |

## Datos para cotizar
| Parámetro | Valor |
|---|---|
| Capas | **4**: F.Cu señales · In1 plano GNDA · In2 señales · B.Cu señales y GNDA |
| Tamaño | 160 × 100 mm (Eurocard) |
| Material y espesor | FR-4, 1.6 mm (necesario para la guía Eurocard y el DIN 41612) |
| Cobre | 1 oz exterior, 0.5 oz interior (estándar) |
| Pista / separación mínimas | 0.25 mm / 0.15 mm |
| Taladro mínimo | 0.30 mm |
| Acabado | ENIG recomendado |

## Ensamble
- **SMD:** todo va en la cara superior.
- **A mano:** el DIN 41612 de ángulo recto (96 pines de agujero pasado).
- **Revisión de diseño:** DRC con 0 conexiones sin rutear y 0 errores de separación.
