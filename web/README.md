# DPB · app de control web

Interfaz de control del patchbay DPB: columnas XLR → PRE → EQ → COMP → Salida, cadenas con color por entrada, bypass, phantom por entrada, retardo de activación, módulo de monitoreo (FX y 4 mezclas de audífonos) y presets.

Por ahora es un **prototipo sin hardware**: el panel "Comandos al hardware" muestra lo que recibiría el ESP32. Los presets y la configuración se guardan en el navegador de cada tablet.

## Montarla en el NAS UGREEN (UGOS)

Requisito: Docker activado en UGOS y acceso por SSH.

1. Entra al NAS por SSH y ve a tu carpeta de apps:
   ```
   cd /volume1/Apps
   git clone -b web-nas https://github.com/jaimemenamtz/RelayMatrixController.git DPB
   cd DPB/web
   ```
2. Levanta el contenedor:
   ```
   docker compose up -d
   ```
   (En versiones viejas de Docker el comando es `docker-compose up -d`.)
3. En la tablet o el celular, conectados a la misma red, abre:
   ```
   http://IP-DEL-NAS:8090
   ```

Para actualizar después de un cambio en el repo:
```
cd /volume1/Apps/DPB && git pull
```
No hace falta reiniciar el contenedor: nginx sirve la carpeta directamente.

## Instalarla en la tablet como app

- **iPad:** en Safari, Compartir → "Agregar a pantalla de inicio". Abre a pantalla completa con su ícono.
- **Android (Chrome):** menú ⋮ → "Agregar a la pantalla principal". Por `http://` Chrome crea un acceso directo que abre en el navegador; para que abra como app independiente y a pantalla completa, Chrome exige `https://`. Dos salidas:
  - Usar el proxy inverso de UGOS con un certificado para servirla por `https://`.
  - En una tablet dedicada al estudio, usar un navegador tipo kiosco (por ejemplo Fully Kiosk Browser) apuntando a la dirección del NAS.
- Mientras tanto, el botón **Pantalla completa** de la app oculta las barras del navegador.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `index.html` | La app completa (HTML, estilos y lógica en un solo archivo) |
| `manifest.webmanifest`, `icons/` | Nombre, ícono y modo pantalla completa al instalarla |
| `sw.js` | Guarda la app en la tablet para que abra aunque el NAS no responda |
| `nginx.conf`, `docker-compose.yml` | Servidor web en el NAS, puerto 8090 |

Cuando exista el hardware, esta misma página la servirá el ESP32 y los comandos irán al patchbay real.
