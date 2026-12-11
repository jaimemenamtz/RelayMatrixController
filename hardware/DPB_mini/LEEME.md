# DPB mini · matriz de prueba 8 → 6 (v0.1)

Es una sola placa de 160 × 130 mm, de 2 capas. Tiene 8 entradas y 6 salidas TRS balanceadas, el ESP32 montado en zócalos y se alimenta solo por el USB-C del ESP32. Puede ser un cargador de teléfono o un power bank.

## Cómo se conecta con el equipo de tu hermano
Usa cables TRS normales. Si su lunchbox tiene XLR, usa cables de XLR a TRS.

| Entrada | Se conecta a la salida de | Salida | Va a la entrada de |
|---|---|---|---|
| IN1 | Pre 1 | OUT1 | EQ 1 |
| IN2 | Pre 2 | OUT2 | EQ 2 |
| IN3 | EQ 1 | OUT3 | Comp 1 |
| IN4 | EQ 2 | OUT4 | Comp 2 |
| IN5 | Comp 1 | OUT5 | Interfaz canal 1 |
| IN6 | Comp 2 | OUT6 | Interfaz canal 2 |
| IN7–IN8 | libres (efecto, otro módulo) | | |

Con esto tienes dos cadenas completas y puedes probar todo: cruzar módulos (pre 1 → EQ 2), hacer bypass (OUT3 = IN1 manda el pre directo al comp) y apagar una salida.

Los micrófonos siguen entrando directo a los pres, que ponen el phantom. La caja solo maneja nivel de línea.

## Control
1. En Arduino IDE instala **esp32 by Espressif** desde el Gestor de tarjetas y elige **ESP32S3 Dev Module**.
2. Abre `firmware/DPB_mini_firmware/DPB_mini_firmware.ino` y súbelo al ESP32.
3. Conéctate desde la tablet a la red Wi-Fi **DPB-mini** (contraseña `patchbay123`; cámbiala en el código) y abre **http://192.168.4.1**.
4. Toca un botón para elegir qué entrada va a cada salida. Los nombres se editan tocándolos y se guardan en la tablet.
5. La última configuración queda guardada en el ESP32.

**Qué hace al encender:** todo empieza en silencio. El LED queda en ámbar 3 segundos mientras se estabilizan los ±12 V. Después restaura la configuración y el LED pasa a verde.

**Botón MUTE:** apaga todas las salidas y el LED se pone rojo. Pulsando otra vez regresa a como estaba.

**Pines:**
| Señal | GPIO del ESP32 |
|---|---|
| SER | 11 |
| SRCLK | 12 |
| RCLK | 10 |
| OE_N | 13 |
| MUTE | 14 |

## Bus de control (J23 CTRL_IN / J24 CTRL_OUT, IDC 2×5)
| Pin | Señal | Pin | Señal |
|---|---|---|---|
| 1 | +12 V | 2 | −12 V |
| 3 | GND | 4 | GND |
| 5 | +3V3 | 6 | GND |
| 7 | SER (en J23 entra, en J24 sale hacia la siguiente) | 8 | SRCLK |
| 9 | RCLK | 10 | OE_N |

La misma placa se puede usar de tres formas:
- **Sola (para la prueba):** con el ESP32 montado y alimentada por USB. J23 y J24 quedan libres.
- **Maestra:** con el ESP32 montado. Por J24 manda el control y los ±12 V a la siguiente matriz.
- **Esclava:** sin ESP32 y sin la fuente. **No pobles PS1, FB1–FB2, U1–U2 ni C1–C5.** Todo le llega por J23 desde la maestra o desde una tarjeta de control aparte.

En el firmware, cambia `N_BOARDS` por el número de matrices encadenadas. La página se ajusta sola al número de salidas.

Ojo: cada matriz elige solo entre **sus** 8 entradas. Para que una segunda matriz vea las mismas fuentes, hay que repartirle las señales con cables o con un backplane.

## Hardware
- **Por salida:**
  - ADG5207 (mux diferencial 8:1).
  - OPA1642 como buffer en cada pata, con 100 Ω de salida.
  - 74HC595 con dirección, habilitación y el LED de "salida activa".
- **Entradas:** 1 kΩ en serie en cada pata, para proteger los mux al conectar con la caja encendida o apagada.
- **Fuente:** 5 V del USB → TRACO TMA-0515D (±15 V aislados) → ferrita → 78L12 / 79L12 → **±12 V**. Las señales balanceadas aguantan unos +24 dBu antes de recortar.
- **Jacks:** Neutrik/Rean NRJ6HF-1, de montaje en PCB con tuerca al panel.

**⚠ Antes de mandar a fabricar:** pon el ESP32-S3-DevKitC-1 físico sobre la impresión de la placa y confirma la distancia entre las dos filas de pines. En la placa están a 25.4 mm y algunas fuentes dicen 22.86 mm.

**Pendiente:** la placa está colocada pero sin rutear. Con 8 entradas y 6 salidas, 2 capas alcanzan.

## Materiales principales
| Cant. | Parte | Nota |
|---|---|---|
| 6 | ADG5207BRUZ | TSSOP-28 |
| 6 | OPA1642AID | SOIC-8 (vale cualquier op-amp doble ±15 V con pinout estándar, p. ej. OPA2134) |
| 6 | 74HC595 | TSSOP-16 |
| 14 | Rean NRJ6HF-1 | jack TRS 6.35 mm |
| 1 | ESP32-S3-DevKitC-1 | + 2 zócalos hembra de 1×22 |
| 1 | TRACO TMA-0515D | DC-DC 1 W |
| 1+1 | L78L12 / L79L12 | SOT-89 |
| — | resistencias y capacitores 0603/1206, 8 LEDs 0805, 1 botón de 6 mm | |
