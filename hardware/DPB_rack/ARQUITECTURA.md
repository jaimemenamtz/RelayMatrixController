# DPB Rack · Arquitectura del sistema (propuesta v0)

Nombres de las tarjetas: **DPB-MX8** (matriz 8×8), **DPB-BP** (backplane), **DPB-CPU**, **DPB-PSU** (fuente), **DPB-PH** (phantom y encendido de módulos).

> Esta es la evolución de la DPB mini. Se diseña cuando las pruebas de la mini confirmen el sonido del mux (ADG5207 con buffer).

## Idea general
Es un gabinete Eurocard de 3U con un **backplane pasivo** atrás y **tarjetas de 100 × 160 mm** que entran por el frente.

- **El backplane** solo lleva cobre, sin componentes activos. Tiene una ranura por tarjeta y por detrás los **DB25 Tascam** (8 canales balanceados por conector) hacia snakes comerciales o a un panel de conectores propio.
- **Las tarjetas** tienen una sola función cada una. Llevan su panel frontal con nombre, LEDs y la tira de canales.
- **El mantenimiento** es simple: apagar, sacar la tarjeta, meter la de repuesto. Sin cables internos ni configuración.

```
 Frente                                   Atrás
┌────────┬────────┬────────┬────────┬────────┐
│ FUENTE │  CPU   │MATRIZ 1│MATRIZ 2│ CTRL   │──┐
│        │ ESP32  │  8×8   │  8×8   │ANALOG. │  │ DIN 41612 en cada ranura
└────────┴────────┴────────┴────────┴────────┘  │
════════════════ BACKPLANE ═════════════════════┘
     DB25 IN/OUT por ranura de matriz · DB25 de micrófonos en la ranura de control analógico
```

## Tarjetas
| Tarjeta | Función | Panel frontal |
|---|---|---|
| **Fuente** | ±15 V audio (con regulación lineal a ±12 V en cada tarjeta), +5 V / +3.3 V lógica, +48 V phantom. Arranque suave. | LED por voltaje, fusible |
| **CPU** | ESP32-S3 + **W5500** (Ethernet por SPI): control por red cableada o Wi-Fi, presets, página web de configuración, **actualización de firmware por red (OTA)**. Genera la selección de cada ranura. | **RJ45** con transformador integrado (uso diario y actualizaciones), **USB-C** (programación inicial, recuperación y consola serie), LED de estado, botón MUTE general |
| **Matriz 8 × 8** | 8 ADG5207 + buffers OPA1642 + 74HC595 (la mini sin jacks). | LED por salida, tira de canales |
| **Control analógico** | Phantom de 48 V por canal (PhotoMOS AQW214 + 6.81 kΩ 0.1 %), encendido de módulos con retardo anti-golpe (prepara la V3 con lunchbox propio). | LED de phantom por canal |
| **Monitoreo (V2)** | Mezclas de audífonos y envío/retorno de efecto (necesita sumar señales). | Perillas o LEDs por mezcla |

## Conector: DIN 41612
- **Tarjeta:** macho de **ángulo recto**, de agujeros pasados, en el borde trasero (lado corto de 100 mm). Sin contactos dorados.
- **Backplane:** hembra **recta**, de agujeros pasados, alineada con las guías del gabinete.
- **Formato propuesto:** tipo C, 3 filas × 32 (96 pines). Para tarjetas sencillas sirve la versión de medio tamaño.

### Reparto de pines (propuesta; las filas son a/b/c y las posiciones 1–32)
| Posición | a | b | c | Uso |
|---|---|---|---|---|
| 1–8 | IN n + | AGND | IN n − | 8 entradas balanceadas (n = posición) |
| 9 | AGND | AGND | AGND | Blindaje entre grupos |
| 10–17 | OUT n + | AGND | OUT n − | 8 salidas balanceadas (n = posición − 9) |
| 18 | AGND | AGND | AGND | Blindaje |
| 19 | +15 V | +15 V | +15 V | Audio |
| 20 | AGND | AGND | AGND | Retorno de audio |
| 21 | −15 V | −15 V | −15 V | Audio |
| 22–23 | DGND | DGND | DGND | Tierra digital |
| 24 | +5 V | +5 V | +5 V | Lógica / relés |
| 25 | +3V3 | +3V3 | +3V3 | Lógica |
| 26 | SCLK | MOSI | MISO | Bus SPI común |
| 27 | SEL_N | OE_N | RESET_N | SEL_N distinto por ranura (cableado en el backplane); OE_N bajo = salidas activas |
| 28 | DGND | DGND | DGND | Retorno del bus |
| 29–30 | — | — | — | Reservados |
| 31 | PGND | PGND | PGND | Retorno de phantom |
| 32 | +48 V | PGND | +48 V | Phantom (lejos del audio de línea) |

- AGND y DGND van separados en todas las tarjetas y se unen en **un solo punto**, en la fuente.
- Las tarjetas de matriz ignoran +48 V. Solo la de control analógico lo usa.

## Direccionamiento: selección por ranura
- **Bus común:** SCLK, MOSI y MISO pasan por todas las ranuras.
- **SEL por ranura:** el backplane cablea una línea **SEL distinta a cada ranura**, que viene de un decodificador 74HC138 en la CPU. Cada tarjeta solo acepta datos cuando su SEL está activo: SEL hace de latch de sus 74HC595.
- **Identificación:** cada tarjeta tiene un 74HC165 con su **tipo y versión** fijos por puentes, y la CPU lo lee por MISO al arrancar. Así sabe qué hay en cada ranura.
- **Ventajas:** una ranura vacía no afecta a nadie, las tarjetas son intercambiables sin configurar nada, y todo es lógica simple y reparable, sin microcontroladores en las tarjetas.
- **Arranque y emergencia:** OE_N (OE de los 595, con pull-up en cada tarjeta) mantiene todo apagado durante el arranque y sirve de mute de emergencia desde el botón frontal.
- **Detalle de la primera tarjeta:** ver `DPB_MX8/LEEME.md` (protocolo SPI, byte de ID y verificación por MISO).

## Orden de desarrollo
1. **DPB mini:** pruebas de sonido con el equipo real.
2. **Matriz 8 × 8 Eurocard** con DIN 41612 (la mini sin jacks, con SEL y 74HC165).
3. **Backplane** con DB25 Tascam y cableado de SEL por ranura.
4. **CPU y fuente.**
5. **Control analógico** (phantom y encendido de módulos).
6. **Monitoreo** (V2).
