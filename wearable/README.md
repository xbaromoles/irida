# IRIDA · Tercer ull (wearable)

Prototip amb **ESP32-CAM (AI Thinker)**.

1. **Prems el botó:** la càmera fa una foto en color (1600 × 1200) i la guarda **només a la memòria de la diadema**. Hi caben les 5 últimes, i s'esborren en apagar-la.
2. **T'arriba una notificació** al mòbil:
   > **IRIDA · Subjecte #00**
   > **Estat d'ànim: NERVIÓS**
   > Lectura completada
3. **En tocar-la**, s'obre l'informe que serveix la mateixa diadema. Dins del teu mòbil:
   - es localitza l'ull i s'hi fa zoom;
   - es millora la imatge i s'hi dibuixa un iris detallat;
   - es **mesura** la mida de la pupil·la, l'obertura de l'ull i cap on mira.
4. **L'estat d'ànim és inventat**, però quadra amb les mesures: pupil·les dilatades → nerviós o il·lusionat; ull poc obert → cansat…

La foto va de la diadema al mòbil per la zona Wi-Fi i no puja a cap servidor d'internet. Al final de l'informe hi ha el botó **"Esborrar totes les fotos de la diadema"**.

**Abans de fer cap foto, demana permís a la persona, i esborra les fotos en acabar la presentació.**

## 1. Material
- ESP32-CAM amb la placa programadora USB (ESP32-CAM-MB)
- Pulsador
- Cables Dupont mascle-femella
- Power bank i cable USB de dades

## 2. Preparar el mòbil (un sol cop)
1. Instal·la l'app gratuïta **Bark – Custom Notifications** (App Store) i permet-li les notificacions.
2. A la pantalla principal de Bark hi ha uns exemples amb una adreça `https://api.day.app/XXXXXXXX/...`.
   El tros `XXXXXXXX` és la teva **clau**: apunta-la i no la comparteixis.
   Pots provar si funciona amb https://xbaromoles.github.io/irida/web/notificacio.html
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
   - `BARK_CLAU`: la clau de l'app Bark.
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
- **Encesa:** el LED vermell petit fa una pampallugada llarga quan està connectada. El Monitor sèrie mostra l'adreça de l'informe, per exemple `http://172.20.10.3`.
- **Botó al mòbil (sense botó físic):** en engegar-se, la diadema t'envia la notificació *"IRIDA · Diadema a punt"*. Toca-la i tindràs un botó **ESCANEJAR** a la pantalla. També és a `http://172.20.10.x/boto`.
- **Prems el botó:** el LED s'encén mentre fa la foto. **2 pampallugades** vol dir notificació enviada.
- **Toques la notificació:** s'obre l'informe. La primera vegada triga uns segons, perquè el mòbil es descarrega el detector de cares.
- **Tornar a començar des del subjecte #00:** mantén el botó premut mentre l'engegues, fins que el LED faci 3 pampallugades.
- **Per a una bona lectura:** fes la foto a **30–60 cm**, amb llum de cara i amb la persona mirant a la càmera. Si és lluny, l'informe ho marca com a "lluny" i la pupil·la és estimada.

## 7. Problemes habituals
| Què passa | Solució |
|---|---|
| `Brownout detector was triggered` | Falta corrent: fes servir un cable més curt o un altre port o power bank |
| `la càmera no arrenca` | Revisa que el cable pla de la càmera estigui ben ficat i amb la pestanya tancada |
| No es connecta al Wi-Fi | Ha de ser una xarxa de 2,4 GHz. Comprova el nom i la contrasenya (distingeixen majúscules) |
| No arriba la notificació | Revisa que `BARK_CLAU` sigui exactament la de l'app Bark i que Bark tingui les notificacions permeses |
| L'informe no s'obre en tocar la notificació | El mòbil ha d'estar a la mateixa xarxa que la diadema: la diadema connectada a la teva zona Wi-Fi i tu obrint-lo des d'aquest mòbil |
| "Ull estimat" o "lluny" | Apropa't (30–60 cm) i que la persona miri a la càmera. Amb poca llum, posa `USAR_FLASH = true` |
| Error de compilació `informe.h` | El fitxer `informe.h` ha d'estar a la mateixa carpeta que `irida_diadema.ino` |

## La foto surt girada
La càmera va de costat dins la diadema. A `irida_diadema.ino`, canvia `GIRAR_FOTO`:
`270` gira a l'esquerra, `90` a la dreta, `180` cap per avall, `0` no gira. El mòbil gira la foto abans d'analitzar-la.

## Pantalla en directe (iPad)
Connecta l'iPad a la mateixa zona Wi-Fi i obre `http://IP_DE_LA_DIADEMA/?viu=1` (p. ex. `http://172.20.10.2/?viu=1`). Cada lectura nova s'hi obre sola.
