/*
  IRIDA · Tercer ull  —  ESP32-CAM (AI Thinker)
  ------------------------------------------------
  Quan prems el botó:
    1. La càmera fa una foto en color i alta resolució.
    2. La foto es guarda NOMÉS a la memòria de la diadema (les 5 últimes).
       S'esborra en apagar-la o amb el botó "Esborrar" de l'informe.
    3. T'arriba una notificació al mòbil (app gratuïta Bark, per a iPhone).
    4. En tocar-la, s'obre l'informe que serveix la mateixa diadema:
       el mòbil troba l'ull, hi fa zoom, mesura la pupil·la i hi inventa l'estat d'ànim.
       La foto va de la diadema al teu mòbil per la zona Wi-Fi: no puja a internet.

  Connexions:
    - Botó: una pota al pin IO13 i l'altra a GND.
    - Alimentació: 5V i GND.

  Abans de carregar-lo, canvia les 3 línies de CONFIGURACIÓ d'aquí sota.
  El fitxer informe.h (la pàgina de l'informe) ha d'estar a la mateixa carpeta.
*/

#include "esp_camera.h"
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <WebServer.h>
#include <Preferences.h>
#include "informe.h"

// ======================= CONFIGURACIÓ =======================
const char* WIFI_NOM        = "NOM_DE_LA_TEVA_ZONA_WIFI";   // zona Wi-Fi del teu mòbil
const char* WIFI_CONTRASENYA = "CONTRASENYA";
const char* BARK_CLAU       = "LA_TEVA_CLAU_DE_BARK";       // la clau que surt a l'app Bark (https://api.day.app/CLAU/...)
// ============================================================

const char* URL_ICONA = "https://xbaromoles.github.io/irida/web/img/irida-icon.png";

const int  PIN_BOTO   = 13;     // botó entre IO13 i GND
const int  PIN_LED    = 33;     // LED vermell petit de la placa (s'encén amb LOW)
const int  PIN_FLASH  = 4;      // LED blanc gran (flaix)
const bool USAR_FLASH = false;  // true = flaix curt en fer la foto (millor de prop i amb poca llum)
const int  MAX_FOTOS  = 5;      // quantes fotos es guarden a la memòria
const bool GIRAR_180  = false;  // true si a la diadema la càmera queda de cap per avall

// ---- Pins de la càmera de l'ESP32-CAM AI Thinker ----
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

Preferences prefs;
WebServer server(80);
bool camaraOk = false;

struct Captura { uint8_t* buf; size_t len; uint32_t id; uint32_t num; int estat; };
volatile bool escaneigPendent = false;   // el botó del mòbil demana un escaneig
Captura fotos[MAX_FOTOS];
int nFotos = 0;

// ---------------- LED d'estat ----------------
void led(bool on) { digitalWrite(PIN_LED, on ? LOW : HIGH); }
void parpelleja(int vegades, int ms) {
  for (int i = 0; i < vegades; i++) { led(true); delay(ms); led(false); delay(ms); }
}

// ---------------- Càmera ----------------
bool iniciaCamera() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer   = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM;  c.pin_d1 = Y3_GPIO_NUM;  c.pin_d2 = Y4_GPIO_NUM;  c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM;  c.pin_d5 = Y7_GPIO_NUM;  c.pin_d6 = Y8_GPIO_NUM;  c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM;
  c.pin_pclk = PCLK_GPIO_NUM;
  c.pin_vsync = VSYNC_GPIO_NUM;
  c.pin_href = HREF_GPIO_NUM;
  c.pin_sccb_sda = SIOD_GPIO_NUM;
  c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM;
  c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  if (psramFound()) {
    c.frame_size   = FRAMESIZE_UXGA;   // 1600 x 1200: com més píxels, més detall de l'ull
    c.jpeg_quality = 10;
    c.fb_count     = 1;
    c.fb_location  = CAMERA_FB_IN_PSRAM;
  } else {
    c.frame_size   = FRAMESIZE_SVGA;   // 800 x 600 si la placa no té memòria extra
    c.jpeg_quality = 12;
    c.fb_count     = 1;
    c.fb_location  = CAMERA_FB_IN_DRAM;
  }
  c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;   // només fa foto quan se li demana (evita FB-OVF)

  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("ERROR: la càmera no arrenca (codi 0x%x). Revisa el cable pla de la càmera.\n", err);
    return false;
  }
  sensor_t* s = esp_camera_sensor_get();
  if (s) { s->set_sharpness(s, 2); s->set_contrast(s, 1); s->set_vflip(s, GIRAR_180 ? 1 : 0); s->set_hmirror(s, GIRAR_180 ? 1 : 0); }
  Serial.println(psramFound() ? "Càmera a punt (1600x1200)." : "Càmera a punt (800x600, sense PSRAM).");
  return true;
}

// Fa la foto i la guarda a la memòria. Retorna l'id o 0 si falla.
uint32_t fesFoto(uint32_t id) {
  camera_fb_t* vella = esp_camera_fb_get();          // descartem una imatge vella
  if (vella) esp_camera_fb_return(vella);

  if (USAR_FLASH) { digitalWrite(PIN_FLASH, HIGH); delay(150); }
  camera_fb_t* fb = esp_camera_fb_get();
  if (USAR_FLASH) digitalWrite(PIN_FLASH, LOW);
  if (!fb) { Serial.println("ERROR: no s'ha pogut fer la foto."); return 0; }

  uint8_t* copia = (uint8_t*)(psramFound() ? ps_malloc(fb->len) : malloc(fb->len));
  if (!copia) { esp_camera_fb_return(fb); Serial.println("ERROR: no hi ha memòria per a la foto."); return 0; }
  memcpy(copia, fb->buf, fb->len);
  size_t len = fb->len;
  esp_camera_fb_return(fb);

  if (nFotos == MAX_FOTOS) {                         // esborrem la més antiga
    free(fotos[0].buf);
    for (int i = 1; i < MAX_FOTOS; i++) fotos[i - 1] = fotos[i];
    nFotos--;
  }
  fotos[nFotos++] = { copia, len, id, 0, 0 };
  Serial.printf("Foto guardada a la memòria (%u KB)\n", (unsigned)(len / 1024));
  return id;
}

void esborraFotos() {
  for (int i = 0; i < nFotos; i++) free(fotos[i].buf);
  nFotos = 0;
  Serial.println("Totes les fotos esborrades.");
}

// ---------------- Estats de l'anàlisi especulativa (ficció) ----------------
// En majúscules perquè destaquin a la notificació. L'informe del mòbil fa servir el mateix.
const char* ESTATS[] = { "COOPERATIU", "DISTRET", "ESGOTAT", "DESCONFIAT", "NERVIÓS",
                         "EVASIU", "DESORIENTAT", "HIPERVIGILANT", "IRRITAT", "AMENAÇA POTENCIAL" };
const int N_ESTATS = sizeof(ESTATS) / sizeof(ESTATS[0]);

String codificaUrl(const String& s) {
  const char* hex = "0123456789ABCDEF";
  String o;
  for (size_t i = 0; i < s.length(); i++) {
    uint8_t c = (uint8_t)s[i];
    if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '-' || c == '_' || c == '.') o += (char)c;
    else { o += '%'; o += hex[c >> 4]; o += hex[c & 15]; }
  }
  return o;
}

// ---------------- Servidor de l'informe ----------------
void webInforme() {
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "text/html; charset=utf-8", INFORME_HTML);
}
void webInfo() {
  String j = "{\"ids\":[";
  for (int i = 0; i < nFotos; i++) { if (i) j += ","; j += fotos[i].id; }
  j += "],\"last\":"; j += (nFotos ? fotos[nFotos - 1].id : 0);
  j += ",\"fotos\":[";
  for (int i = 0; i < nFotos; i++) {
    char n[8]; snprintf(n, sizeof(n), "%02lu", (unsigned long)fotos[i].num);
    if (i) j += ",";
    j += "{\"id\":"; j += fotos[i].id; j += ",\"n\":\""; j += n; j += "\",\"e\":\""; j += ESTATS[fotos[i].estat]; j += "\"}";
  }
  j += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", j);
}
void webFoto() {
  uint32_t id = server.hasArg("id") ? (uint32_t)server.arg("id").toInt() : 0;
  for (int i = nFotos - 1; i >= 0; i--) {
    if (fotos[i].id == id || id == 0) {
      server.sendHeader("Cache-Control", "no-store");
      server.setContentLength(fotos[i].len);
      server.send(200, "image/jpeg", "");
      WiFiClient cl = server.client();
      size_t enviat = 0; unsigned long t0 = millis();
      while (enviat < fotos[i].len && cl.connected() && millis() - t0 < 10000) {
        size_t tros = fotos[i].len - enviat; if (tros > 2048) tros = 2048;
        size_t n = cl.write(fotos[i].buf + enviat, tros);
        if (n > 0) { enviat += n; t0 = millis(); } else delay(2);
      }
      Serial.printf("Foto enviada al mòbil: %u de %u bytes\n", (unsigned)enviat, (unsigned)fotos[i].len);
      return;
    }
  }
  server.send(404, "text/plain", "Aquesta foto ja no existeix");
}
// Pàgina amb el botó gran per escanejar des del mòbil
const char BOTO_HTML[] = R"IRIDA(<!doctype html><html lang="ca"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#050505">
<title>IRIDA · Escanejar</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=Geist+Mono:wght@400;500&display=swap">
<style>
html,body{margin:0;height:100%;background:#050505;color:#f5f5f2}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;font-family:"Geist Mono",monospace;padding:24px;box-sizing:border-box;text-align:center}
.k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8d8d89}
h1{font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 125;font-weight:800;letter-spacing:.06em;font-size:22px;margin:0}
button{width:min(62vw,260px);aspect-ratio:1;border-radius:50%;border:2px solid #3FBF85;background:radial-gradient(circle,#0E3B2C 0 34%,#050505 35%);color:#f5f5f2;
 font:800 18px "Archivo",sans-serif;font-variation-settings:"wdth" 125;letter-spacing:.06em;text-transform:uppercase;box-shadow:0 0 40px rgba(63,191,133,.25);cursor:pointer}
button:active{transform:scale(.97)}button[disabled]{opacity:.4}
#st{min-height:1.4em;font-size:13px;color:#8FD1B0}
a{color:#8d8d89;font-size:12px}
</style></head><body>
<span class="k">IRIDA · Tercer ull</span><h1>Diadema a punt</h1>
<button id="b" type="button">Escanejar</button>
<div id="st">Apunta a la persona i prem el botó.</div>
<a href="/">Veure l'última lectura</a>
<script>
const b=document.getElementById('b'),st=document.getElementById('st');
async function last(){try{const r=await fetch('/info',{cache:'no-store'});return await r.json()}catch(e){return null}}
b.addEventListener('click',async()=>{
  b.disabled=true;st.textContent='Escanejant…';
  const abans=await last();const ultim=abans?abans.last:0;
  try{await fetch('/escaneja',{method:'POST'})}catch(e){}
  for(let i=0;i<40;i++){await new Promise(r=>setTimeout(r,500));const j=await last();
    if(j&&j.last&&j.last!==ultim){const f=(j.fotos||[]).find(x=>x.id===j.last)||{};
      location.href='/?id='+j.last+'&n='+encodeURIComponent(f.n||'')+'&e='+encodeURIComponent(f.e||'');return}}
  st.textContent='No ha respost. Torna-ho a provar.';b.disabled=false;
});
</script></body></html>)IRIDA";

void webBoto() {
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "text/html; charset=utf-8", BOTO_HTML);
}
void webEscaneja() {
  escaneigPendent = true;               // l'escaneig es fa al loop, no dins de la petició
  server.send(200, "application/json", "{\"ok\":true}");
}

void webEsborra() {
  esborraFotos();
  server.send(200, "text/plain", "ok");
}

// ---------------- Wi-Fi i notificació ----------------
String escapaJson(const String& s) {
  String o; o.reserve(s.length() + 8);
  for (size_t i = 0; i < s.length(); i++) {
    char ch = s[i];
    if (ch == '"' || ch == '\\') { o += '\\'; o += ch; }
    else if (ch == '\n') o += "\\n";
    else o += ch;
  }
  return o;
}

bool connectaWifi(unsigned long espera_ms) {
  static bool iniciat = false;
  if (WiFi.status() == WL_CONNECTED) return true;
  if (!iniciat) {
    Serial.printf("Connectant al Wi-Fi \"%s\"", WIFI_NOM);
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);
    WiFi.setAutoReconnect(true);
    WiFi.begin(WIFI_NOM, WIFI_CONTRASENYA);
    iniciat = true;
  } else {
    Serial.print("Esperant que torni la Wi-Fi");
  }
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < espera_ms) {
    delay(300); Serial.print("."); digitalWrite(PIN_LED, !digitalRead(PIN_LED));
  }
  led(false);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print(" connectat! Informe a: http://"); Serial.println(WiFi.localIP());
    return true;
  }
  Serial.println(" no hi ha connexió. Revisa que la zona Wi-Fi del mòbil estigui activa.");
  return false;
}

bool enviaNotificacio(const String& titol, const String& subtitol, const String& cos, const String& enllac) {
  if (!connectaWifi(15000)) return false;
  WiFiClientSecure client;
  client.setInsecure();               // prototip: no comprovem el certificat del servidor
  HTTPClient http;
  if (!http.begin(client, "https://api.day.app/push")) { Serial.println("ERROR: no es pot obrir api.day.app"); return false; }
  http.addHeader("Content-Type", "application/json; charset=utf-8");
  String json = String("{\"device_key\":\"") + escapaJson(BARK_CLAU) +
                "\",\"title\":\"" + escapaJson(titol) +
                "\",\"subtitle\":\"" + escapaJson(subtitol) +
                "\",\"body\":\"" + escapaJson(cos) +
                "\",\"icon\":\"" + URL_ICONA +
                "\",\"group\":\"IRIDA\",\"level\":\"timeSensitive\"" +
                (enllac.length() ? String(",\"url\":\"") + escapaJson(enllac) + "\"" : String("")) + "}";
  int codi = http.POST(json);
  Serial.println(http.getString());
  http.end();
  Serial.printf("Notificació enviada · resposta %d\n", codi);
  return codi == 200;
}

// ---------------- Escaneig complet ----------------
void escaneja() {
  Serial.println("\n--- BOTÓ: escanejant ---");
  led(true);
  uint32_t num = prefs.getUInt("num", 0);          // número de subjecte: comença a 00
  uint32_t id = camaraOk ? fesFoto(num + 1) : 0;   // id intern de la foto (mai 0)
  if (!id) {
    enviaNotificacio("IRIDA · Error", "", "No s'ha pogut fer la foto. Reinicia la diadema.", "");
    led(false); parpelleja(5, 80);
    return;
  }
  prefs.putUInt("num", num + 1);
  if (!connectaWifi(20000)) { led(false); parpelleja(6, 60); return; }   // sense Wi-Fi no hi ha enllaç ni notificació

  randomSeed(esp_random());
  int idxEstat = random(N_ESTATS);
  const char* estat = ESTATS[idxEstat];
  if (nFotos) { fotos[nFotos - 1].num = num; fotos[nFotos - 1].estat = idxEstat; }

  char titol[40];
  snprintf(titol, sizeof(titol), "IRIDA · Subjecte #%02lu", (unsigned long)num);
  char numTxt[8];
  snprintf(numTxt, sizeof(numTxt), "%02lu", (unsigned long)num);
  String subtitol = String("Estat detectat: ") + estat;
  String enllac = String("http://") + WiFi.localIP().toString() + "/?id=" + id + "&n=" + numTxt + "&e=" + codificaUrl(estat);
  Serial.println(titol); Serial.println(subtitol); Serial.println(enllac);

  bool enviat = enviaNotificacio(titol, subtitol, "Lectura completada", enllac);
  led(false);
  parpelleja(enviat ? 2 : 6, enviat ? 120 : 60);
}

// ---------------- Arduino ----------------
void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\n\nIRIDA · Tercer ull");
  pinMode(PIN_LED, OUTPUT);   led(false);
  pinMode(PIN_FLASH, OUTPUT); digitalWrite(PIN_FLASH, LOW);
  pinMode(PIN_BOTO, INPUT_PULLUP);
  prefs.begin("irida", false);

  // Per tornar a començar des del subjecte #00: mantén el botó premut mentre l'engegues (3 s)
  if (digitalRead(PIN_BOTO) == LOW) {
    delay(3000);
    if (digitalRead(PIN_BOTO) == LOW) {
      prefs.putUInt("num", 0);
      Serial.println("Comptador reiniciat: el següent serà el subjecte #00.");
      parpelleja(3, 200);
      while (digitalRead(PIN_BOTO) == LOW) delay(10);   // espera que deixis anar el botó
    }
  }

  camaraOk = iniciaCamera();
  if (!camaraOk) parpelleja(10, 60);

  WiFi.mode(WIFI_STA);              // la xarxa ha d'existir abans d'engegar el servidor
  server.on("/", webInforme);
  server.on("/info", webInfo);
  server.on("/foto", webFoto);
  server.on("/esborra", webEsborra);
  server.on("/boto", webBoto);
  server.on("/escaneja", webEscaneja);
  server.begin();

  if (connectaWifi(20000)) {
    parpelleja(1, 400);
    Serial.println("A punt. Prem el botó per escanejar (o escriu f i prem Enter aquí).");
    String boto = String("http://") + WiFi.localIP().toString() + "/boto";
    Serial.print("Botó al mòbil: "); Serial.println(boto);
    enviaNotificacio("IRIDA · Diadema a punt", "", "Toca per obrir el botó d'escaneig.", boto);
  } else {
    Serial.println("Sense Wi-Fi de moment. Ho tornarà a provar en prémer el botó.");
  }
}

void loop() {
  server.handleClient();
  if (escaneigPendent) { escaneigPendent = false; escaneja(); }
  // Prova sense botó: escriu f al Monitor sèrie i prem Enter
  while (Serial.available()) {
    char c = Serial.read();
    if (c == 'f' || c == 'F') escaneja();
  }
  static int anterior = HIGH;
  static unsigned long ultimCanvi = 0;
  int ara = digitalRead(PIN_BOTO);
  if (ara != anterior && millis() - ultimCanvi > 40) {
    ultimCanvi = millis();
    anterior = ara;
    if (ara == LOW) escaneja();      // botó premut
  }
  delay(2);
}
