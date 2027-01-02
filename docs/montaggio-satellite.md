# Montare il satellite vocale

Guida passo per passo, dai pezzi alla prima prova a voce. Aggiornata il 2 gennaio 2027.

**Stato**: piedini e tensioni vengono dalle schede tecniche, il firmware è compilato. Il montaggio non è ancora stato fatto: le misure del passo 3 servono proprio a controllare che le schede comprate siano come quelle delle guide.

![Collegamenti](../assets/cablaggio-satellite.png)

## Tre regole
1. Il microfono va a **3V3**, mai a 5 V: sopra 3,63 V si rompe.
2. I due fili dell'altoparlante vanno solo nel morsetto dell'amplificatore: mai a GND e mai a contatto tra loro.
3. Si seguono le scritte stampate sulle schede, non la posizione dei piedini. Prima di spostare un filo si stacca il cavo USB.

## 1. I pezzi
- [ ] ESP32-S3 DevKitC-1 N16R8, con i piedini già saldati
- [ ] Amplificatore MAX98357A, con 7 piedini e morsetto a 2 viti
- [ ] Microfono INMP441
- [ ] Altoparlante 4 ohm, 3 W
- [ ] 11 cavetti dupont femmina-femmina
- [ ] Cavo USB che passi anche i dati, non solo la corrente
- [ ] Alimentatore USB da 5 V e almeno 2 A
- [ ] Saldatore, stagno, tester, cacciavite piccolo

## 2. Cosa si salda
| Pezzo | Saldature |
|---|---|
| ESP32 | nessuna, se i piedini sono già montati |
| MAX98357A | i 7 piedini in fila; anche i 2 del morsetto, se è arrivato sciolto |
| INMP441 | i 6 piedini, solo se sono sciolti. Il forellino del microfono resta libero |

Ogni saldatura deve essere lucida, senza ponti di stagno tra due piedini vicini.

## 3. Misure prima di collegare
In volt continui, puntale nero su GND.
1. Solo la ESP32, cavo USB nella porta **UART** (o COM): 5V tra 4,5 e 5,2 V; 3V3 tra 3,2 e 3,4 V. Si usa sempre questa porta: sulla scheda originale l'altra non dà i 5 V agli altri componenti.
2. A cavo staccato collegare solo VIN e GND dell'amplificatore, poi ridare corrente. Il piedino SD deve dare tra 0,2 e 0,75 V. Sotto 0,16 V l'amplificatore resta muto. SD non si collega mai a GND.

Se un valore è fuori, ci si ferma qui.

## 4. I collegamenti
| N. | Da | A (ESP32) |
|---|---|---|
| 1 | microfono VDD | 3V3 |
| 2 | microfono GND | GND, primo piedino |
| 3 | microfono SCK | GPIO4 |
| 4 | microfono WS | GPIO5 |
| 5 | microfono SD | GPIO6 |
| 6 | microfono L/R | GND, secondo piedino |
| 7 | amplificatore VIN | 5V |
| 8 | amplificatore GND | GND, terzo piedino |
| 9 | amplificatore BCLK | GPIO15 |
| 10 | amplificatore LRC | GPIO16 |
| 11 | amplificatore DIN | GPIO7 |

GAIN e SD dell'amplificatore restano liberi. I due fili dell'altoparlante vanno nel morsetto, in qualsiasi ordine. Un condensatore da 470 µF tra VIN e GND serve solo se l'audio gracchia o la scheda si riavvia (attenzione alla polarità).

## 5. Il firmware
1. Creare `secrets.yaml` con le proprie chiavi e compilare [`firmware/satellite/satellite-casa.yaml`](../firmware/satellite/satellite-casa.yaml) con ESPHome.
2. Collegare la porta UART al PC e caricare il file `.factory.bin` da Chrome con [web.esphome.io](https://web.esphome.io). Il file contiene Wi-Fi e chiavi: dopo va cancellato.
3. Se il caricamento non parte: tenere premuto BOOT, premere e lasciare RESET, lasciare BOOT e riprovare.

## 6. Home Assistant
Aggiungere il dispositivo ESPHome con la sua chiave di cifratura e scegliere la pipeline vocale in italiano.

## 7. Prima prova a voce
Un pezzo alla volta, a volume basso e fuori dal case.
1. **Altoparlante**: far dire una frase da Home Assistant. Se tace: cavetti 7-11, morsetto, misura di SD.
2. **Microfono**: premere il tasto BOOT, che nel firmware avvia l'ascolto, e fare una domanda. Se non risponde: cavetti 1-6.
3. **Parola di attivazione**: "Okay Nabu", poi "Ehi casa", a un metro.
4. A 3 e 4 metri, anche con la TV accesa.

Solo dopo si chiude nel case, con il microfono lontano dall'altoparlante e il foro libero.

## Fonti
[Guida Espressif della scheda](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [Guida Adafruit del MAX98357A](https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp) · scheda tecnica TDK dell'INMP441
