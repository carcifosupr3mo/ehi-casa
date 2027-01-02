# 🏠 Ehi Casa

> **L'assistente vocale di casa che parla italiano, risponde in un lampo e tiene i tuoi dati in casa.**

*Ehi Casa* è un assistente vocale domestico **in italiano**, nato per fare ciò che fa un assistente commerciale ma restando locale e aperto. È costruito su [Home Assistant](https://www.home-assistant.io/) e pensato per girare il più possibile **in casa**. Si controlla la casa a voce, con un touch a muro o da una pagina chat, e si possono fare domande di ogni tipo.

![Cerchio voce](assets/cerchio-voce.gif)

*Il "cerchio" che compare sullo schermo quando l'assistente ascolta (anteprima di progetto).*

## L'idea
Gli assistenti commerciali sono comodi, ma mandano tutto nel cloud e capiscono l'italiano a metà. Qui l'obiettivo è un assistente che:
- risponde **subito** ai comandi di tutti i giorni, senza interpellare un'IA;
- usa un modello linguistico solo quando la richiesta è davvero complessa;
- dice chiaramente quando qualcosa non funziona, invece di fingere di aver eseguito un'azione;
- tiene in casa tutto ciò che si può: riconoscimento vocale, ricerca web, monitoraggio, schermo.

## Come funziona
![Architettura](assets/architettura.svg)

1. **Ingresso**: la voce arriva da un satellite con microfono, oppure da una pagina chat o dall'app di Home Assistant. Il riconoscimento vocale (Whisper) gira in casa.
2. **Corsia veloce**: Home Assistant prova prima le frasi note (luci, stampante 3D, radio, robot aspirapolvere, meteo, cambio franchi/euro…). La risposta è quasi istantanea e non usa l'IA. Anche **calendario, liste, promemoria e memoria** rispondono così, sul server di casa: il modello linguistico esterno non li riceve più.
3. **Agente IA**: se la frase non è nota, la richiesta va a un modello linguistico che dispone di 12 funzioni: comandare i dispositivi permessi, leggere stati, meteo, stampante 3D, radio, Spotify, robot, ricerca web, Wikipedia, notizie. Un piccolo servizio in casa sceglie il fornitore: Claude Sonnet 5.6 come principale e Google Gemini 3.8 Flash come riserva, con un tetto di spesa. Se uno dei due non risponde, parte l'altro.
4. **Risposta**: testo e voce in italiano. La voce è una sola per tutte le risposte ed è generata in casa (Piper), sia nella chat sia a voce. Se il comando riguarda luci, robot o musica, lo schermo apre da solo la pagina giusta.

Approfondimento: [docs/architettura.md](docs/architettura.md). Le frasi su misura della casa, con lo stato delle prove: [docs/comandi-personalizzati.md](docs/comandi-personalizzati.md).

## I componenti
- **Home Assistant**: il cuore, con entità, automazioni e agente di conversazione.
- **Pagine di Home Assistant**: sette schede con il nome (Casa, Luci, TV, Musica, Robot, Server, Altro), un panorama che segue il meteo nella pagina Casa e la sezione "Comandi", dove si aggiungono e si cambiano i comandi scegliendo frase, dispositivi e azioni.
- **Server di casa** (Proxmox, container Debian con Docker): Whisper, ricerca web privata (SearXNG), pagina chat, servizio foto, mappa del robot, compilazione dei firmware.
- **Schermo touch a muro** (ESP32-S3, 480×480): firmware scritto da zero con ESPHome e LVGL. Ha sei pagine (Home, Pulizia con mappa live, Luci, Meteo, Stampante 3D, Musica) e uno standby con foto a rotazione.
- **Satellite vocale** (ESP32-S3, microfono, amplificatore e altoparlante): in costruzione, vedi sotto.
- **Monitoraggio**: Uptime Kuma controlla i servizi e un pannello mostra stato, risorse e screenshot dei server. Gli avvisi arrivano sul telefono tramite Home Assistant.
- **Automazioni**: briefing del mattino, avviso quando si rientra, promemoria del calendario, fine stampa 3D, bobine in esaurimento, controlli settimanali.

## Scelte di progetto
- **Locale prima, IA dopo.** Più comandi si risolvono senza IA, più l'assistente è veloce e prevedibile.
- **Onestà.** Un errore del modello viene mostrato come errore.
- **Sicurezza ragionevole.** I servizi web rifiutano richieste da pagine esterne, la chat richiede una chiave, i segreti stanno solo in file con permessi stretti, le immagini Docker sono fissate a una versione precisa, i testi presi dal web sono trattati come dati non fidati, il monitoraggio ha accesso in sola lettura.
- **L'IA può fare solo ciò che è in elenco.** Comanda un elenco fisso di dispositivi, con servizi e parametri controllati uno per uno; tutto il resto viene rifiutato. Se in una richiesta ha letto un testo dal web, in quella stessa richiesta non esegue comandi.
- **I dati personali non vanno all'IA esterna.** Calendario, liste, promemoria e memoria li gestisce il server di casa, senza passare dal modello linguistico esterno.
- **Si verifica prima di dire "fatto".** Esempio: per il monitoraggio abbiamo spento di proposito un servizio e controllato che l'avviso arrivasse.
- **Backup automatici** di Home Assistant, ogni giorno.

## Stato del progetto
**Fatto e provato**: corsia veloce, agente IA con riserva tra due fornitori, dati personali gestiti in casa, timer vocali, pagina chat, schermo touch con cerchio voce, foto e mappa del robot, automazioni, monitoraggio con avvisi, backup, controlli di sicurezza.
**Installato, da provare con gli apparecchi veri**: comandi per TV, volume e musica, sezione "Comandi" per crearli e cambiarli senza codice, nuove pagine di Home Assistant (Casa, Luci, TV, Musica, Robot, Server, Altro).
**Fatto ma non ancora provato su hardware reale**: firmware del satellite vocale, con la parola di attivazione "Ehi casa" (scritto e compilato).
**In preparazione**: il firmware dello schermo con la nuova grafica, più semplice da usare. Il disegno è scelto.

### Prossimi passi
Uno alla volta: si passa al successivo quando il precedente è installato, provato e documentato. L'ordine può cambiare.
1. Prove dal vivo della sezione "Comandi", delle luci della sera e delle correzioni.
2. Prove in casa di TV, volume, Spotify, radio, robot e promemoria.
3. Prove in casa dei comandi già pronti, ora modificabili dalla sezione "Comandi".
4. Prove con gli apparecchi veri delle nuove pagine di Home Assistant: casa, luci, TV, musica e robot.
5. Schermo: firmware con la nuova grafica, più semplice da usare. Il disegno è scelto, il firmware è in preparazione.
6. Satellite vocale ([guida di montaggio](docs/montaggio-satellite.md) pronta): montaggio, prova a voce, taratura della parola di attivazione, case 3D. Passa davanti a tutto appena ci sono i pezzi.
7. Meno IA online: raccolta in casa delle frasi non riconosciute, poi nuove regole locali.
8. Un assistente che ricorda e propone: suggerimenti da confermare con un tocco, mai azioni da solo senza conferma.

Il racconto di quello che è stato fatto, passo per passo, è in [docs/cose-fatte.md](docs/cose-fatte.md).

## Il satellite vocale
ESP32-S3 con microfono INMP441, amplificatore MAX98357A e altoparlante da 3 W, parola di attivazione con microWakeWord. Passo per passo, con pezzi, saldature e collegamenti: [docs/montaggio-satellite.md](docs/montaggio-satellite.md).

![Cablaggio](assets/cablaggio-satellite.png)

## Struttura del repository
```
README.md
docs/         architettura, comandi personalizzati, montaggio del satellite e registro delle cose fatte
assistente/   prompt, funzioni IA, risposte locali e personali
server/       chat, foto, mappa, instradatore del modello e configurazione dei container
firmware/     schermo touch e satellite vocale (ESPHome)
assets/       immagini e schemi
LICENSE       MIT
```

## Sola lettura
Questo repository è **una vetrina: si legge, non si modifica**. Non accetto contributi, pull request o modifiche. Se il progetto ti ispira, usalo come riferimento per costruire il tuo.

Per sicurezza, indirizzi, nomi, entità e chiavi del progetto reale sono stati sostituiti con segnaposto.

*Progetto personale, rilasciato con licenza MIT.*
