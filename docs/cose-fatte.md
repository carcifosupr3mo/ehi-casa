# Cose fatte

Registro del progetto in ordine di tempo. **Va aggiornato a ogni richiesta chiusa**, fino al progetto completo.

## Base voce e IA
- Provati diversi modelli linguistici; scelto Nemotron-3-Ultra per velocità e perché esegue davvero i comandi. Whisper in casa per il riconoscimento vocale; voce Edge TTS scelta dopo aver provato alternative locali.
- Quindici funzioni dell'agente (ridotte da 34 per risparmiare token): dispositivi, stati, meteo, calendari, liste, memoria, gestionale 3D, stampante, radio, musica, web, robot, routine.

## Risposte immediate e chat
- Frasi note risolte in locale senza IA: meteo, stampante 3D con spegnimento sicuro, filamenti, radio, cambio, batterie, temperature, robot per stanza.
- Pagina chat web con voce, memoria e promemoria; ricerca web con riserva su Wikipedia.

## Affidabilità
- Controllo di salute dell'assistente, allarmi, test di regressione su frasi note, riserva su modello locale, controlli settimanali dei dispositivi.
- Testi web isolati per difendersi da istruzioni nascoste nelle pagine.

## Schermo touch
- Firmware scritto da zero, sei pagine, mappa live del robot, standby con foto, impostazioni modificabili da Home Assistant, cambio pagina dopo un comando.

## Automazioni
- Briefing del mattino, briefing al rientro, avviso calendario, fine stampa, bobine in esaurimento.

## Sicurezza e backup
- Servizi web che rifiutano richieste da pagine esterne, chiave sulla chat, segreti in file protetti, backup giornalieri di Home Assistant.

## Monitoraggio
- Uptime Kuma con avvisi sul telefono, provato con un guasto simulato; pannello dei server con grafici e screenshot.

## Satellite vocale
- Scelti e ordinati i componenti; firmware scritto e compilato, schema di cablaggio, comportamento dello schermo con la voce progettato.

## 15 dic · Pubblicazione
- Pubblicata la documentazione e, dopo una pulizia di indirizzi, nomi e chiavi, il codice dell'assistente, i firmware dello schermo e del satellite. Repository in sola lettura.

## 15 dic · Documentazione interna
- Aggiornata la documentazione di lavoro: backup, agenti IA, avvisi, dashboard dei server, stato dello schermo, nuovo flusso voce progettato (non ancora realizzato) e procedure operative.

## 15 dic · Riserva locale e parola di attivazione
- Provata l'IA di riserva su modello locale: funziona, con risposte in circa un minuto; allungato il tempo massimo prima di ripiegare su di essa.
- Rinnovate le credenziali dello schermo (si applicano al prossimo aggiornamento).
- Pronta una parola di attivazione provvisoria; l'addestramento di "Ehi casa" è ancora da fare.

## 15 dic · Schermo con la voce
- Lo schermo è stato aggiornato con la nuova pagina voce e con credenziali rinnovate; la reazione dello schermo alla voce è sotto il secondo.
- Provata la riserva locale con il modello principale spento: risponde in meno di due minuti. Provate anche le voci di sintesi.

## 15 dic · Cerchio voce sullo schermo
- Lo schermo mostra ora un cerchio al centro, in stile "The Circle", fatto di anelli fissi e due onde che cambiano solo trasparenza. Una versione con immagini ruotate era troppo lenta ed è stata scartata. Rotazione e "respiro" restano idee future.
- Sera: il cerchio è stato corretto (ora è un cerchio con bordo colorato e alone, grande e centrato) e approvato dall'autore.
- Home dello schermo: i testi non si sovrappongono più (titoli su due righe con la fonte sotto, etichette ad altezza fissa); verificato dall'autore.
- Scritte seghettate dello schermo: i caratteri erano disegnati senza ammorbidimento; ora usano una resa più fine, quindi testi, ora e icone dovrebbero risultare lisci (verificato dall'autore).
- Testi piccoli dello schermo (sottotitoli, nomi dei riquadri, fonti, etichette della barra) con un grigio più scuro per leggerli meglio; verificato dall'autore, il contrasto va bene.
- Parola di attivazione "Ehi casa": addestrata e inserita nel programma del satellite insieme a "Okay Nabu". Il programma è compilato ma non ancora installato, perché il satellite non è assemblato; la sensibilità si regolerà dopo la prova reale.

## 15 dic · Timer, ricerca e controlli
- Timer vocali funzionanti; finché manca il satellite l'avviso arriva sul telefono.
- Ricerca sul web più rapida e comandi confermati a voce.
- Ogni settimana parte un controllo automatico del modello di IA.
- Verificato l'avviso di fine stampa sul telefono.
- Prompt dell'assistente più corto e funzioni aggiornate: timer a voce con annullamento onesto, ricerca web anche sui fatti recenti, un solo calendario letto. Provato dai test.

## 22 dic · Allineamento
- Documentazione di lavoro riallineata allo stato reale: prompt corto e funzioni compatte come attuali, riserva locale provata, annuncio del promemoria all'ora esatta chiuso.

## 22 dic · Sicurezza e dati personali
- Calendario, liste, promemoria, memoria e briefing rispondono dal server di casa, senza passare dal modello linguistico esterno. Nella chat li legge una voce locale.
- Agente IA alla versione 10: da 15 a 12 funzioni e prompt aggiornato. Funzioni riviste anche per la riserva locale.
- L'IA comanda solo i dispositivi di un elenco fisso, con servizi e parametri controllati. Se ha letto un testo dal web, in quella richiesta non esegue comandi.
- La ricerca web apre solo pagine comparse nei risultati di una ricerca recente.
- Servizio foto protetto da chiave, servizi interni raggiungibili solo da chi ne ha bisogno, credenziali rinnovate.
- Container riuniti in un'unica configurazione con versioni fissate; aggiornati ESPHome e Uptime Kuma.
- Firmware dello schermo aggiornato e compilato, **ancora da caricare** sul dispositivo.
- Ricontrollo di sicurezza dopo le correzioni: superato.

## 22 dic · Avvisi del server sul telefono
- Home Assistant può ricevere gli avvisi del server di casa e mandarli sul telefono, con priorità alta per gli errori. Provato dal lato di Home Assistant. Il server è stato poi configurato; l'avviso di prova dal server è ancora da fare.

## 22 dic · Controllo completo del sistema
- Nessun difetto bloccante. Tutte le frasi di prova vengono riconosciute (30 su 30; la prova controlla il riconoscimento delle frasi).
- L'assistente risponde giusto a 16 domande vere in pochi secondi, e i dati personali restano in casa.
- Difetti minori trovati, corretti e ricontrollati: avviso del calendario, temperatura esterna letta da una sola fonte, conteggio delle bobine, e la domanda "cosa ti ricordi di me" che ora risponde in casa.

## 22 dic · Una sola voce, in casa
- L'assistente ha ora una sola voce per tutte le risposte, generata in casa (Piper), sia nella chat sia a voce. Prima le voci erano due, una delle quali nel cloud.

## 25 dic · Monitoraggio e termometri
- La pagina di monitoraggio dei servizi è di nuovo visibile dentro la plancia di Home Assistant (provato dal telefono).
- Tolti i falsi allarmi del monitoraggio sulla mappa del robot, che scattavano a ogni riavvio di Home Assistant: ora il controllo riprova tre volte prima di avvisare.
- Aggiunti alla vista delle temperature tre termometri Matter con temperatura e umidità, e tolte le righe vecchie senza dati.

## 25 dic · Controllo completo e pulizia
- Nuovo controllo completo di sicurezza, rete, copie e documenti. Le correzioni che si potevano fare subito sono state applicate: accessi ai servizi più stretti, monitoraggio in sola lettura, testi presi dal web isolati meglio.
- Tolto dal server di casa un componente non più usato, con le sue vecchie credenziali.
- Modello linguistico principale aggiornato a NVIDIA Nemotron 3.5 Super. L'IA ora può anche leggere solo un elenco fisso di sensori e dispositivi.
- Chat più robusta: le azioni che cambiano dati non partono da un semplice link, la modalità di prova non scrive nulla, la lettura di pagine web è limitata ai risultati dell'ultima ricerca. Il servizio foto salva le sue scelte in modo sicuro.
- Pubblicato il codice aggiornato di chat, foto e mappa e la configurazione attuale dell'agente.
- Questa vetrina è stata ripulita: via gli ultimi nomi veri di dispositivi, sensori e luoghi rimasti nei file, e corrette alcune frasi che non corrispondevano più allo stato reale.

## 30-31 dic · Nuovo modello e versione 12
- Provato Google Gemini 3.8 Flash come modello principale al posto di NVIDIA Nemotron, sempre tramite Extended OpenAI Conversation.
- Prompt e funzioni alla versione 12: regole più chiare su quale funzione scegliere, la ricerca web rifiuta le domande sulla casa, e la chat non mostra più risultati grezzi di ricerca.
- Verifica: 18 domande vere su 18 giuste, circa 5 secondi a risposta.
- Dalla sera del 31, Home Assistant passa da un piccolo servizio in casa che sceglie il fornitore: Claude Haiku 5.5 come principale e Gemini 3.8 Flash come alternativa, con tetti di spesa. Verifica: 18 domande vere su 18, circa 2,6 secondi.
- I due fornitori sono stati provati dal vivo come riserva l'uno dell'altro. Pubblicato il codice dell'instradatore.

## 31 dic · Resoconto dei costi dell'IA
- L'instradatore manda a Home Assistant i numeri di spesa: spesa di oggi e del ciclo per ogni fornitore, domande, credito stimato. Sono stime dai contatori di casa.
- Installati i sensori e la pagina "Costi IA" con i grafici: i sensori coincidono con i contatori, la pagina è visibile e la notifica di prova è arrivata sul telefono.
- Il primo resoconto serale automatico è arrivato e i numeri coincidono con i contatori (1 gen 2027).
- Pubblicato il codice della parte Home Assistant.

## 1 gen 2027 · Confronto tra modelli
- Cinque modelli linguistici messi a confronto sulle stesse 18 domande, con il prompt e le funzioni veri e risultati finti.
- Quattro le hanno fatte tutte giuste; il più economico ne ha sbagliate due, solo nei conti.
- Dopo il confronto l'autore ha scelto il modello più capace: il principale è ora Claude Sonnet 5.6 al posto di Haiku 5.5, con Gemini 3.8 Flash di riserva. Il modello si cambia con un solo comando.

## 1 gen 2027 · Satellite pronto per il montaggio
- Firmware del satellite vocale ricompilato con l'ultima versione di ESPHome, con due parole di attivazione (Okay Nabu ed Ehi casa).
- Guida di montaggio riscritta e ricontrollata sulle schede tecniche dei componenti.
- Resta il montaggio: niente è ancora provato su hardware reale.

## 1 gen 2027 · Numeri in cifre nella chat
- Le risposte in chat scrivono numeri e unità in cifre, per esempio 21,8 °C. Prima di passarle alla voce, la chat le riscrive in parole. La pronuncia sul satellite è ancora da verificare.
- Corretti la conversione tra euro e franchi, che in alcune frasi andava al contrario, e la pronuncia di date, orari e unità.
- Controllo generale dal vivo superato.
- Documentazione di lavoro riordinata, con lo stato di oggi in testa a ogni documento e le decisioni già prese separate dai lavori aperti.

## 1 gen 2027 · Pagina dei comandi
- Nuova pagina con i [comandi personalizzati](comandi-personalizzati.md): frasi, cosa fanno, come si spengono e cosa è stato davvero provato.

## 1 gen 2027 · Comandi per la TV e promemoria al rientro
- Installati "accendi TV" e "spegni TV": televisore e amplificatore con una frase sola, senza IA e senza riavviare Home Assistant. Le frasi sono riconosciute 14 su 14; **da provare in casa** con gli apparecchi veri.
- "Ricordami quando torno a casa di..." mette di nuovo la cosa nella lista giusta: 32 prove su 32 e frase provata in chat. **Da provare in casa** la notifica al rientro.
- Ricontrollate le copie di sicurezza: sono automatiche e l'ultimo giro controllato è riuscito.

## 1 gen 2027 · Sezione "Comandi" e correzioni
- Nuova sezione "Comandi" dentro Home Assistant: si aggiungono comandi scrivendo la frase e scegliendo dispositivi e azioni con nomi semplici, senza codice, senza IA e senza riavvii. Solo dispositivi di un elenco fisso. **Installata, da provare dal vivo.**
- Luci della sera: all'ora scelta una notifica chiede se spegnere quelle rimaste accese. Non spegne niente da sola. Installata, da attivare scegliendo le luci.
- Nella chat la scheda "Adesso" propone frasi adatte all'ora.
- L'assistente rilegge lo stato prima di dire che un comando è fatto, e rispetta un volume massimo scelto da chi lo usa. Installato, da provare dal vivo.
- I promemoria capiscono più modi di dire, e "dimentica" non cancella più quando più ricordi si somigliano: li elenca.
- Il riquadro "Ultimo avviso" mostra l'ora giusta e toglie gli avvisi scaduti. Installato, da vedere con un avviso vero.

## 2 gen 2027 · Volume e musica
- Il volume dell'amplificatore usa gli stessi numeri del suo display, con un massimo scelto da chi lo usa. "Alza il volume della TV" agisce sull'amplificatore, perché l'audio esce da lì. **Installato, da provare dal vivo.**
- "Metti Spotify" accende l'amplificatore e riprende la musica; se non parte arriva una notifica con il motivo. **Installato, da provare dal vivo.**
- L'avviso delle bobine quasi finite ha un pulsante per metterle nella lista della spesa. Installato, da vedere con un avviso vero.

## 2 gen 2027 · Comandi già pronti modificabili
- Dalla sezione "Comandi" si cambiano anche i comandi che la casa aveva già: cinema, esco di casa, radio, TV, robot, promemoria al rientro. Si scelgono frasi, azioni e risposta, si mettono in pausa e si torna all'originale con un tocco. **Installato, da provare in casa.**
- I pulsanti di Home Assistant e lo schermo usano gli stessi comandi: una modifica vale ovunque.
- Dell'avviso al rientro si scelgono minuti, titolo e testo.
- Azioni nuove: colore e sfumatura delle luci, scene, tutte le luci tranne quelle scelte, robot per stanza, attese più lunghe, ordine delle azioni.
- Nella sezione "Comandi" tutte le voci sono divise per categoria, così si trovano prima. Visto dal vivo.

## 2 gen 2027 · Pagina del robot
- Nuova pagina in Home Assistant per il robot aspirapolvere: si toccano le stanze sulla mappa, si sceglie come pulire e con quale potenza, poi Pausa, Riprendi e Torna alla base. Il robot fa solo le stanze permesse. **Installata, da provare con una pulizia vera.**
- È la prima tappa delle pagine più ordinate e facili.

## 2 gen 2027 · Pagine più ordinate in Home Assistant
- Sei schede con il nome: Casa, Luci, TV, Musica, Robot e Altro. Le pagine di prima ci sono ancora e si aprono da Altro.
- TV e Musica: accensione, volume fino al massimo scelto, Spotify e radio con tasti grandi.
- Luci divise per stanza, con un tasto per spegnerle tutte.
- Robot: i nomi delle stanze si scelgono in alto, più comodo dal telefono. "Pulisci tutta la casa" fa solo le stanze permesse, anche se lo chiede l'assistente.
- **Installato, da provare con gli apparecchi veri.**

## 2 gen 2027 · Guida di montaggio del satellite
- [Guida passo per passo](montaggio-satellite.md): pezzi, cosa si salda e cosa no, misure, 11 collegamenti numerati, caricamento e prima prova a voce. Lo schema dei collegamenti è nuovo. **Montaggio ancora da fare.**

## 2 gen 2027 · Panorama del meteo e pagina Server
- La pagina Casa si apre con un panorama che cambia con il meteo.
- Nuova scheda Server: una pagina sola con lo stato dei servizi e, sotto, i costi dell'IA. Le schede in alto diventano sette.
- Piccole correzioni: la pagina Casa lo dice quando liste o calendario non rispondono, e "Spegni tutte" comprende anche le luci senza una stanza.
- **Installato, da guardare dal vivo.**
- Schermo a parete: scelto il disegno della nuova grafica, firmware in preparazione.

*I prossimi passi sono nel [README](../README.md#prossimi-passi).*
