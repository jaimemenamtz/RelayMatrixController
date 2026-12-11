// DPB mini - firmware de control (ESP32-S3-DevKitC-1, Arduino core 2.x o 3.x)
// 8 entradas -> 6 salidas por tarjeta (N_BOARDS tarjetas encadenadas). Cada salida tiene un 74HC595:
//   QA-QC = direccion A0-A2, QD = EN del ADG5207, QE = LED de salida activa.
// Red Wi-Fi propia "DPB-mini"; abre http://192.168.4.1 en la tablet.

#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>

// ---- pines (ver esquematico: J21 = header J1 del DevKit) ----
const int PIN_SER   = 11;   // datos -> SER del primer 595 (salida 1)
const int PIN_SRCLK = 12;   // reloj de corrimiento
const int PIN_RCLK  = 10;   // latch
const int PIN_OE_N  = 13;   // habilitacion de salidas del 595 (activo en bajo, pull-up 10k en placa)
const int PIN_MUTE  = 14;   // boton MUTE a GND
const int PIN_RGB   = 48;   // LED RGB del DevKit

const int N_BOARDS = 1;            // matrices encadenadas por CTRL_OUT -> CTRL_IN
const int N_OUT = 6 * N_BOARDS;
const int N_IN  = 8;
const uint32_t WARMUP_MS = 3000;    // silencio al encender, mientras se estabilizan las fuentes

const char *AP_SSID = "DPB-mini";
const char *AP_PASS = "patchbay123"; // cambiala; minimo 8 caracteres

uint8_t routes[N_OUT];  // 0 = apagada, 1..8 = entrada
bool muted = false;
bool dirty = false;
uint32_t lastChange = 0;

WebServer server(80);
Preferences prefs;

void rgb(uint8_t r, uint8_t g, uint8_t b) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  rgbLedWrite(PIN_RGB, r, g, b);
#else
  neopixelWrite(PIN_RGB, r, g, b);
#endif
}

uint8_t frameFor(uint8_t route) {
  if (route == 0 || muted) return 0;            // EN = 0 -> mux apagado, LED apagado
  uint8_t addr = (route - 1) & 0x07;            // entrada 1 -> direccion 0
  return addr | (1 << 3) | (1 << 4);            // EN + LED
}

void writeChain() {
  // El primer byte que entra termina en el ultimo 595 de la cadena: mandar N..1
  digitalWrite(PIN_RCLK, LOW);
  for (int o = N_OUT - 1; o >= 0; --o) {
    shiftOut(PIN_SER, PIN_SRCLK, MSBFIRST, frameFor(routes[o]));
  }
  digitalWrite(PIN_RCLK, HIGH);
}

void saveRoutes() {
  prefs.putBytes("routes", routes, N_OUT);
  dirty = false;
}

String stateJson() {
  String s = "{\"routes\":[";
  for (int o = 0; o < N_OUT; ++o) { s += routes[o]; if (o < N_OUT - 1) s += ","; }
  s += "],\"mute\":"; s += muted ? "true" : "false";
  s += ",\"inputs\":"; s += N_IN; s += ",\"outputs\":"; s += N_OUT; s += "}";
  return s;
}

void sendState() {
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send(200, "application/json", stateJson());
}

void handleSet() {
  int out = server.arg("out").toInt();
  int in  = server.arg("in").toInt();
  if (out < 1 || out > N_OUT || in < 0 || in > N_IN) {
    server.send(400, "text/plain", "out fuera de rango o in 0-8");
    return;
  }
  routes[out - 1] = in;
  writeChain();
  dirty = true; lastChange = millis();
  sendState();
}

void handleMute() {
  muted = server.arg("on") == "1";
  writeChain();
  rgb(muted ? 40 : 0, muted ? 0 : 20, 0);
  sendState();
}

const char PAGE[] PROGMEM = R"HTML(<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>DPB mini</title>
<style>
body{font-family:system-ui,sans-serif;background:#111;color:#eee;margin:0;padding:12px}
h1{font-size:18px;font-weight:500;margin:0 0 10px}
table{border-collapse:collapse;width:100%}td,th{padding:4px;text-align:center}
th{font-weight:500;color:#aaa;font-size:13px}
button{width:100%;min-height:46px;border:0;border-radius:8px;background:#2a2a2a;color:#ccc;font-size:15px}
button.on{background:#f0a500;color:#111}button.off.on{background:#555;color:#fff}
#mute{margin-top:12px;background:#333}#mute.on{background:#c0392b;color:#fff}
input{width:100%;background:#1c1c1c;color:#eee;border:1px solid #333;border-radius:6px;font-size:13px;padding:4px;box-sizing:border-box}
</style></head><body>
<h1>DPB mini - matriz 8 &rarr; 6</h1>
<table id="t"></table>
<button id="mute">MUTE general</button>
<script>
let NO=6;const NI=8;let st={routes:[0,0,0,0,0,0],mute:false};
const names=JSON.parse(localStorage.getItem('dpbmini-names')||'null')||{in:[...Array(NI)].map((_,i)=>'IN'+(i+1)),out:[...Array(NO)].map((_,i)=>'OUT'+(i+1))};
function save(){localStorage.setItem('dpbmini-names',JSON.stringify(names))}
function draw(){
 if(st.outputs&&st.outputs!=NO){NO=st.outputs;while(names.out.length<NO)names.out.push('OUT'+(names.out.length+1))}
 let h='<tr><th></th><th>off</th>'+names.in.map((n,i)=>`<th><input data-in="${i}" value="${n}"></th>`).join('')+'</tr>';
 for(let o=0;o<NO;o++){
  h+=`<tr><th><input data-out="${o}" value="${names.out[o]}"></th>`;
  for(let i=0;i<=NI;i++)h+=`<td><button class="${i==0?'off ':''}${st.routes[o]==i?'on':''}" data-o="${o+1}" data-i="${i}">${i==0?'&ndash;':i}</button></td>`;
  h+='</tr>'}
 t.innerHTML=h;mute.classList.toggle('on',st.mute)}
t.onclick=async e=>{const b=e.target.closest('button');if(!b)return;
 st=await (await fetch(`/api/set?out=${b.dataset.o}&in=${b.dataset.i}`)).json();draw()};
t.onchange=e=>{const x=e.target;if(x.dataset.in)names.in[x.dataset.in]=x.value;if(x.dataset.out)names.out[x.dataset.out]=x.value;save()};
mute.onclick=async()=>{st=await (await fetch('/api/mute?on='+(st.mute?0:1))).json();draw()};
fetch('/api/state').then(r=>r.json()).then(s=>{st=s;draw()});draw();
</script></body></html>)HTML";

void setup() {
  // 1) silencio inmediato: OE_N alto (la 10k ya lo mantiene asi desde el arranque)
  pinMode(PIN_OE_N, OUTPUT); digitalWrite(PIN_OE_N, HIGH);
  pinMode(PIN_SER, OUTPUT); pinMode(PIN_SRCLK, OUTPUT); pinMode(PIN_RCLK, OUTPUT);
  pinMode(PIN_MUTE, INPUT_PULLUP);
  Serial.begin(115200);

  memset(routes, 0, sizeof(routes));
  writeChain();                       // todo en cero dentro de los registros
  digitalWrite(PIN_OE_N, LOW);        // salidas del 595 activas, pero con EN = 0

  // 2) calentamiento: LED ambar mientras se estabilizan +/-12 V
  rgb(40, 20, 0);
  delay(WARMUP_MS);

  // 3) restaurar la ultima configuracion
  prefs.begin("dpbmini", false);
  if (prefs.getBytesLength("routes") == N_OUT) prefs.getBytes("routes", routes, N_OUT);
  for (int o = 0; o < N_OUT; ++o) if (routes[o] > N_IN) routes[o] = 0;
  writeChain();

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS);
  server.on("/", [] { server.send_P(200, "text/html", PAGE); });
  server.on("/api/state", sendState);
  server.on("/api/set", handleSet);
  server.on("/api/mute", handleMute);
  server.begin();
  rgb(0, 20, 0);
  Serial.printf("DPB mini listo: red %s, http://%s\n", AP_SSID, WiFi.softAPIP().toString().c_str());
}

void loop() {
  server.handleClient();

  // boton MUTE con antirrebote
  static bool lastBtn = HIGH; static uint32_t tBtn = 0;
  bool b = digitalRead(PIN_MUTE);
  if (b != lastBtn && millis() - tBtn > 40) {
    tBtn = millis(); lastBtn = b;
    if (b == LOW) { muted = !muted; writeChain(); rgb(muted ? 40 : 0, muted ? 0 : 20, 0); }
  }

  // guardar en flash 2 s despues del ultimo cambio (no gastar la memoria en cada toque)
  if (dirty && millis() - lastChange > 2000) saveRoutes();
}
