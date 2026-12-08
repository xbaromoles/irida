# IRIDA · Tercer ull (wearable)

Prototip amb **ESP32-CAM (AI Thinker)**. Quan prems el botó, la càmera fa una foto de la persona del davant i t'arriba al mòbil una notificació amb el seu "estat d'ànim".

**L'estat d'ànim és inventat.** La foto només serveix per triar el missatge i s'esborra al moment: no es guarda ni s'envia enlloc.

## 1. Material
- ESP32-CAM amb la placa programadora USB (ESP32-CAM-MB)
- Pulsador
- Cables Dupont mascle-femella
- Power bank i cable USB de dades

## 2. Preparar el mòbil (un sol cop)
1. Instal·la l'app gratuïta **ntfy** (App Store o Google Play).
2. Prem **+ (Subscribe to topic)** i escriu un nom difícil d'endevinar, per exemple `irida-xavi-7k2p`.
   Qualsevol persona que sàpiga aquest nom pot llegir les notificacions.
3. Activa la **zona Wi-Fi** del mòbil i apunta'n el nom i la contrasenya.
   Ha de ser de **2,4 GHz**. A l'iPhone, activa "Maximitzar la compatibilitat".

## 3. Preparar l'Arduino IDE (un sol cop)
1. Descarrega **Arduino IDE 2** des d'arduino.cc.
2. **Fitxer → Preferències → URL addicionals del gestor de plaques**, enganxa:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. **Eines → Placa → Gestor de plaques**, busca **esp32** (d'Espressif Systems) i instal·la'l.
4. **Eines → Placa → esp32 → AI Thinker ESP32-CAM**.

## 4. Carregar el programa
1. Obre `irida_diadema/irida_diadema.ino`.
2. Canvia les tres línies de **CONFIGURACIÓ**:
   - `WIFI_NOM`: el nom de la zona Wi-Fi del mòbil.
   - `WIFI_CONTRASENYA`: la seva contrasenya.
   - `NTFY_TEMA`: el mateix nom que has posat a l'app ntfy.
3. Posa l'ESP32-CAM a la placa programadora i connecta-la a l'ordinador amb el cable USB.
4. **Eines → Port**: tria el port nou que apareix (COM… o /dev/cu.usbserial…).
5. Prem **Puja** (la fletxa).
   - Si surt *"Failed to connect"*, mantén premut el botó **IO0** de la placa programadora, prem **RST** un moment, deixa anar IO0 i torna a prémer Puja.
6. Obre **Eines → Monitor sèrie** a **115200**. Prem RST: hi ha de sortir `Càmera a punt` i `connectat!`.

## 5. Connectar el botó
Quan l'ESP32-CAM està posada a la placa programadora, els pins queden tapats. Per connectar el botó:

1. Treu l'ESP32-CAM de la placa programadora.
2. Uneix amb cables Dupont **mascle-femella** el mateix pin de la placa programadora i de l'ESP32-CAM:
   - **5V → 5V**
   - **GND → GND**
   - **U0T → U0T** i **U0R → U0R**: opcionals, però així el Monitor sèrie continua funcionant.
3. **Botó:** una pota al pin **IO13** de l'ESP32-CAM i l'altra a l'altre **GND** de l'ESP32-CAM.
4. Connecta la placa programadora al **power bank** o a l'ordinador.

```
 ESP32-CAM (costat del 5V)
   5V   ── 5V de la placa programadora
   GND  ── GND de la placa programadora
   IO12
   IO13 ── botó ── GND (l'altre GND de l'ESP32-CAM)
```

## 6. Com funciona
- **Encesa:** el LED vermell petit fa una pampallugada llarga quan està connectada al Wi-Fi.
- **Prems el botó:** el LED s'encén mentre escaneja.
- **2 pampallugades:** notificació enviada. **Si toques la notificació**, s'obre l'informe amb l'estètica d'IRIDA: `xbaromoles.github.io/irida/web/escaneig.html`. Les lectures que obris es guarden a l'apartat "Lectures anteriors" del mateix mòbil.
- **Consell:** des de Safari, obre l'informe i fes **Compartir → Afegir a la pantalla d'inici**. Tindràs la icona d'IRIDA i s'obrirà com si fos una app.
- **Pampallugades ràpides:** no s'ha pogut enviar. Mira el Monitor sèrie.

## 7. Problemes habituals
| Què passa | Solució |
|---|---|
| `Brownout detector was triggered` | Falta corrent: fes servir un cable més curt o un altre port o power bank |
| `la càmera no arrenca` | Revisa que el cable pla de la càmera estigui ben ficat i amb la pestanya tancada |
| No es connecta al Wi-Fi | Ha de ser una xarxa de 2,4 GHz. Comprova el nom i la contrasenya (distingeixen majúscules) |
| No arriba la notificació | El nom del tema ha de ser exactament igual al programa i a l'app ntfy |
| `Massa fosc per llegir l'ull` | Hi ha poca llum. Pots posar `USAR_FLASH = true` perquè faci un flaix |
