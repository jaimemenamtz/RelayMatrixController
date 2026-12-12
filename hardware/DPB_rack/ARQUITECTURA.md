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

### Reparto de pines estándar del rack (v1, definido con la DPB-MX24 y el backplane DPB-BP)
- **Fila b, igual en todas las ranuras:**

| b | Señal | b | Señal |
|---|---|---|---|
| 1–12, 15, 18–20 | GNDA | 21–22 | +3V3 |
| 13–14 | +15 V | 23–25, 32 | GNDD |
| 16–17 | −15 V | 26 / 27 / 28 | SCLK / MOSI / MISO |
| | | 29 | **SEL_N de la ranura** |
| | | 30 / 31 | OE_N / RESET_N |

- **Filas a y c** (a = vivo, c = frío), según el tipo de ranura:

| Ranura | Uso de las filas a/c |
|---|---|
| Matriz (MX-A, MX-B, MX-C, AUX) | 1–24: fuentes SRC01–24 (en paralelo en todas las matrices) · 25–32: las 8 salidas de esa ranura |
| CPU | a1–a7: SEL1_N…SEL7_N hacia cada ranura |
| PSU | a/c 1–2: entrada 24 VDC · a/c 3–4: retorno · a/c 32: +48 V hacia PH |
| PH | 1–8: micrófonos de entrada · 9–16: micrófonos hacia los pres · a/c 32: +48 V |

- AGND y DGND van separados en todas las tarjetas y se unen en **un solo punto**, en la fuente.
- La DPB-MX8 v0.1 se diseñó con un reparto preliminar; para usarla en este backplane hay que actualizarla a este estándar.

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
