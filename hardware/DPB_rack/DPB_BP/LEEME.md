# DPB-BP · Backplane del DPB Rack (esquemático v0.1)

Es una placa **pasiva**, sin componentes activos, montada al fondo del gabinete Eurocard de 3U. Tiene 7 ranuras con **DIN 41612 tipo C de 3 × 32, hembra recta**, y por detrás los **DB25 con pinout Tascam** (8 canales balanceados cada uno).

## Ranuras (paso propuesto: 6HP = 30.48 mm)
| Ranura | Ref. | Tarjeta | Uso de las filas a/c |
|---|---|---|---|
| 1 | J1 | DPB-PSU | Entrada 24 VDC y salida de +48 V hacia PH |
| 2 | J2 | DPB-CPU | a1–a7 = SEL1_N…SEL7_N (una línea de selección por ranura) |
| 3 | J3 | DPB-MX24 «MX-A» | Fuentes 1–24 · salidas → entradas de los **EQ** |
| 4 | J4 | DPB-MX24 «MX-B» | Fuentes 1–24 · salidas → entradas de los **compresores** |
| 5 | J5 | DPB-MX24 «MX-C» | Fuentes 1–24 · salidas → **interfaz** |
| 6 | J6 | DPB-PH | Micrófonos de entrada y salida hacia los pres, más +48 V |
| 7 | J7 | AUX (monitoreo V2) | Fuentes 1–24 · salidas → DB25 AUX |

La **fila b es igual en todas las ranuras**: ±15 V, +3V3, GNDA, GNDD y el bus. Solo el pin b29 (SEL_N) es distinto en cada ranura. El reparto completo está en `../ARQUITECTURA.md`.

## Conectores traseros (DB25 Tascam, hembra)
| Ref. | Nombre | Dirección | Señales |
|---|---|---|---|
| P1 | PRE OUT | Lunchbox → DPB | Salidas de los 8 pres = fuentes 1–8 |
| P2 | EQ OUT | Lunchbox → DPB | Salidas de los 8 EQ = fuentes 9–16 |
| P3 | COMP OUT | Lunchbox → DPB | Salidas de los 8 comps = fuentes 17–24 |
| P4 | A EQ IN | DPB → Lunchbox | Salidas de MX-A → entradas de los EQ |
| P5 | A COMP IN | DPB → Lunchbox | Salidas de MX-B → entradas de los comps |
| P6 | A INTERFAZ | DPB → Interfaz | Salidas de MX-C |
| P7 | MIC IN | Micrófonos → DPB | Hacia la tarjeta PH |
| P8 | MIC A PRES | DPB → Pres | Desde la tarjeta PH, con phantom si está activado |
| P9 | AUX OUT | DPB → | Salidas de la ranura AUX |

Tienen pinout Tascam analógico (canal: vivo / frío / tierra): 1: 24/12/25 · 2: 10/23/11 · 3: 21/9/22 · 4: 7/20/8 · 5: 18/6/19 · 6: 4/17/5 · 7: 15/3/16 · 8: 1/14/2. El pin 13 queda sin conectar y la carcasa va a GNDA.

**Alimentación:** J10 es una **bornera de tornillo** de 24 VDC (1 = +, 2 = −) en la cara trasera. Se cablea al **jack de panel** montado en el panel trasero del gabinete, con un adaptador externo, para que no entre voltaje de línea al gabinete.

## PCB (v0.1, acomodada sin rutear)
- Mide **342 × 128.4 mm** (alto estándar de backplane 3U) y es de 4 capas, con In1 como plano GNDA.
- Las 7 ranuras van a la izquierda con paso 6HP. Los 9 DB25 y la bornera de 24 VDC van **por la cara trasera**, en dos columnas a la derecha.
- Para verla en 3D: Editor de PCB → Ver → Visor 3D (Alt+3).

## Pendiente
- **Cotas:** confirmar el paso de ranura y la posición del backplane contra el gabinete que elijas.
- **Ruteo:** hacerlo después de confirmar las cotas.
