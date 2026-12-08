/*
  IRIDA · Tercer ull  —  ESP32-CAM (AI Thinker)
  ------------------------------------------------
  Quan prems el botó:
    1. La càmera fa una foto (en blanc i negre, petita).
    2. Se'n treuen uns quants números (llum i contrast) que serveixen de "llavor".
    3. LA FOTO S'ESBORRA AL MOMENT: no es guarda ni s'envia enlloc.
    4. Et vibra el mòbil amb un "estat d'ànim" INVENTAT de la persona del davant
       (notificació a l'app gratuïta ntfy).

  Connexions:
    - Botó: una pota al pin IO13 i l'altra a GND.
    - Alimentació: 5V i GND (power bank per USB a través de la placa programadora).

  Abans de carregar-lo, canvia les 3 línies de CONFIGURACIÓ d'aquí sota.
*/

#include "esp_camera.h"
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <Preferences.h>

// ======================= CONFIGURACIÓ =======================
const char* WIFI_NOM        = "NOM_DE_LA_TEVA_ZONA_WIFI";   // zona Wi-Fi del teu mòbil
const char* WIFI_CONTRASENYA = "CONTRASENYA";
const char* NTFY_TEMA       = "irida-canvia-aixo-1234";     // el mateix nom que poses a l'app ntfy
// ============================================================

// Pàgina de l'informe (s'obre en tocar la notificació) i icona d'IRIDA
const char* URL_INFORME = "https://xbaromoles.github.io/irida/web/escaneig.html";
const char* URL_ICONA   = "https://xbaromoles.github.io/irida/web/img/irida-icon.png";

const int  PIN_BOTO   = 13;     // botó entre IO13 i GND
const int  PIN_LED    = 33;     // LED vermell petit de la placa (s'encén amb LOW)
const int  PIN_FLASH  = 4;      // LED blanc gran (flaix)
const bool USAR_FLASH = false;  // true = fa un flaix curt en fer la foto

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
bool camaraOk = false;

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
  c.pixel_format = PIXFORMAT_GRAYSCALE;  // blanc i negre: n'hi ha prou i ocupa poc
  c.frame_size   = FRAMESIZE_QVGA;       // 320 x 240
  c.jpeg_quality = 12;
  c.fb_count     = 1;
  c.grab_mode    = CAMERA_GRAB_LATEST;
  c.fb_location  = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;

  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("ERROR: la càmera no arrenca (codi 0x%x). Revisa que el cable pla estigui ben posat.\n", err);
    return false;
  }
  Serial.println("Càmera a punt.");
  return true;
}

// Fa la foto, en treu llum, contrast i una "empremta", i l'ESBORRA.
bool llegeixUll(uint32_t &empremta, int &llum, int &contrast) {
  // descartem una imatge vella perquè la de després sigui d'ara mateix
  camera_fb_t* vella = esp_camera_fb_get();
  if (vella) esp_camera_fb_return(vella);

  if (USAR_FLASH) digitalWrite(PIN_FLASH, HIGH);
  delay(USAR_FLASH ? 120 : 10);
  camera_fb_t* fb = esp_camera_fb_get();
  if (USAR_FLASH) digitalWrite(PIN_FLASH, LOW);
  if (!fb) { Serial.println("ERROR: no s'ha pogut fer la foto."); return false; }

  // zona central de la imatge (on hi haurien d'haver els ulls)
  const int w = fb->width, h = fb->height;
  const int x0 = w / 4, x1 = w * 3 / 4, y0 = h / 4, y1 = h * 3 / 4;
  uint64_t suma = 0, suma2 = 0; uint32_t n = 0;
  uint32_t hsh = 2166136261u;  // FNV-1a
  for (int y = y0; y < y1; y += 2) {
    for (int x = x0; x < x1; x += 2) {
      uint8_t p = fb->buf[y * w + x];
      suma += p; suma2 += (uint32_t)p * p; n++;
      hsh = (hsh ^ (p >> 3)) * 16777619u;
    }
  }
  esp_camera_fb_return(fb);   // <- la foto deixa d'existir aquí

  llum = (int)(suma / n);
  long var = (long)(suma2 / n) - (long)llum * llum;
  contrast = (int)sqrt((double)(var > 0 ? var : 0));
  empremta = hsh;
  Serial.printf("Foto llegida i esborrada · llum %d · contrast %d\n", llum, contrast);
  return true;
}

// ---------------- Missatge inventat ----------------
const char* ESTATS[]   = { "nerviós", "tranquil", "cansat", "content", "trist", "estressat",
                           "avorrit", "il·lusionat", "distret", "incòmode", "eufòric", "desconfiat" };
const char* NIVELLS[]  = { "baix", "mitjà", "alt" };
const char* PUPILES[]  = { "dilatades", "normals", "contretes" };
const char* MIRADES[]  = { "directa", "esquiva", "perduda", "insistent" };
const char* EXTRES[]   = { "Està pensant en una altra cosa",
                           "No t'està escoltant del tot",
                           "Vol acabar la conversa",
                           "Li caus bé",
                           "Amaga alguna cosa",
                           "Ha dormit poc",
                           "Està a punt de riure",
                           "Té ganes de marxar" };
#define N(a) (sizeof(a) / sizeof(a[0]))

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

// Codifica un text per posar-lo dins d'un enllaç (accents inclosos)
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

// ---------------- Wi-Fi i notificació ----------------
bool connectaWifi(unsigned long espera_ms) {
  if (WiFi.status() == WL_CONNECTED) return true;
  Serial.printf("Connectant al Wi-Fi \"%s\"", WIFI_NOM);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_NOM, WIFI_CONTRASENYA);
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < espera_ms) {
    delay(300); Serial.print("."); digitalWrite(PIN_LED, !digitalRead(PIN_LED));
  }
  led(false);
  Serial.println(WiFi.status() == WL_CONNECTED ? " connectat!" : " no hi ha connexió.");
  return WiFi.status() == WL_CONNECTED;
}

bool enviaNotificacio(const String& titol, const String& missatge, const char* etiqueta, const String& enllac = "") {
  if (!connectaWifi(15000)) return false;
  WiFiClientSecure client;
  client.setInsecure();               // prototip: no comprovem el certificat de ntfy.sh
  HTTPClient http;
  if (!http.begin(client, "https://ntfy.sh/")) { Serial.println("ERROR: no es pot obrir ntfy.sh"); return false; }
  http.addHeader("Content-Type", "application/json");
  String json = String("{\"topic\":\"") + escapaJson(NTFY_TEMA) +
                "\",\"title\":\"" + escapaJson(titol) +
                "\",\"message\":\"" + escapaJson(missatge) +
                "\",\"tags\":[\"" + etiqueta + "\"],\"priority\":4" +
                ",\"icon\":\"" + URL_ICONA + "\"" +
                (enllac.length() ? String(",\"click\":\"") + escapaJson(enllac) + "\"" : String("")) + "}";
  int codi = http.POST(json);
  http.end();
  Serial.printf("Notificació enviada · resposta %d\n", codi);
  return codi == 200;
}

// ---------------- Escaneig complet ----------------
void escaneja() {
  Serial.println("\n--- BOTÓ: escanejant ---");
  led(true);
  uint32_t empremta = 0; int llum = 0, contrast = 0;
  bool ok = camaraOk && llegeixUll(empremta, llum, contrast);

  if (!ok) {
    enviaNotificacio("IRIDA · Error", "No s'ha pogut fer la foto. Reinicia la diadema.", "warning");
    parpelleja(5, 80);
    return;
  }
  if (llum < 25) {
    enviaNotificacio("IRIDA · Lectura fallida", "Massa fosc per llegir l'ull. Torna-ho a provar amb més llum.", "warning");
    parpelleja(3, 150);
    return;
  }

  // número de subjecte (es guarda encara que s'apagui)
  uint32_t subjecte = prefs.getUInt("subjecte", 200) + 1;
  prefs.putUInt("subjecte", subjecte);

  randomSeed(empremta ^ esp_random());
  const char* estat = ESTATS[random(N(ESTATS))];
  int perc = 58 + random(38);                       // 58–95 %
  const char* cansament = NIVELLS[random(N(NIVELLS))];
  const char* interes = NIVELLS[random(N(NIVELLS))];
  const char* pupil = PUPILES[contrast > 40 ? 0 : (contrast > 20 ? random(3) : 2)];
  const char* mirada = MIRADES[random(N(MIRADES))];
  const char* extra = EXTRES[random(N(EXTRES))];

  char titol[48];
  snprintf(titol, sizeof(titol), "IRIDA · Subjecte #%04lu", (unsigned long)subjecte);
  String msg = String("Estat d'ànim: ") + estat + " (" + perc + " %)\n" +
               "Cansament: " + cansament + " · Interès en tu: " + interes + "\n" +
               "Pupil·les " + pupil + " · Mirada " + mirada + "\n" +
               extra + ".";
  Serial.println(titol); Serial.println(msg);

  // enllaç a l'informe amb l'estètica d'IRIDA
  char num[8]; snprintf(num, sizeof(num), "%04lu", (unsigned long)subjecte);
  String enllac = String(URL_INFORME) +
    "?s=" + num +
    "&e=" + codificaUrl(estat) +
    "&p=" + perc +
    "&c=" + codificaUrl(cansament) +
    "&i=" + codificaUrl(interes) +
    "&pu=" + codificaUrl(pupil) +
    "&m=" + codificaUrl(mirada) +
    "&x=" + codificaUrl(extra) +
    "&l=" + llum + "&k=" + contrast;
  Serial.println(enllac);

  bool enviat = enviaNotificacio(titol, msg + "\nToca per veure l'informe.", "eye", enllac);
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

  camaraOk = iniciaCamera();
  if (!camaraOk) parpelleja(10, 60);

  if (connectaWifi(20000)) {
    parpelleja(1, 400);
    Serial.println("A punt. Prem el botó per escanejar.");
  } else {
    Serial.println("Sense Wi-Fi de moment. Ho tornarà a provar en prémer el botó.");
  }
}

void loop() {
  static int anterior = HIGH;
  static unsigned long ultimCanvi = 0;
  int ara = digitalRead(PIN_BOTO);
  if (ara != anterior && millis() - ultimCanvi > 40) {
    ultimCanvi = millis();
    anterior = ara;
    if (ara == LOW) escaneja();      // botó premut
  }
  delay(5);
}
