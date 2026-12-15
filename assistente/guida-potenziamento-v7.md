> **STATO DOCUMENTO (10 dic 2026): IN USO come riferimento di installazione.** La v7 è installata; dopo sono arrivati piano 7 dic, schermo su misura, briefing. Vedi [../docs/README.md](../docs/README.md).

# Potenziamento v7: ordine di installazione

**STATO: INSTALLATA il 4 dicembre 2026** (CT 210, HA, riavvio, Extended OpenAI). Questa guida resta per rifare l'installazione o tornare indietro. Sul CT è stata applicata la patch (diff) al posto dei 15 pezzi, con controllo md5 identico ai file in `v7/`.

Tutti i file sono in `/mnt/project-files/alexa-home/v7/` e sono **completi e definitivi** (si sostituisce il file intero, mai a pezzi). Nessuna chiave dentro. `switch.bambu_p1s` e i `sensor.locale_*` restano non esposti ad Assist (i nuovi sensori non hanno device_class, quindi HA non li espone da solo).

Provato prima di consegnare: il server e la pagina in locale (endpoint, pannello con screenshot), le frasi con il motore frasi di Home Assistant (66 frasi, nessun conflitto con le vecchie), i template di batterie, temperature, energia, NAS, meteo e robot sul vostro HA in sola lettura. NON provato: le chiamate vere (robot, voce, cambio dentro HA) perché non ho installato niente.

## Passo 1: CT 210 (server.py + index.html)
- `ssh root@192.168.x.210` dal PC, poi incolla `pezzi/pezzo01.txt` ... `pezzo15.txt` in ordine (ognuno stampa "parte N di M ok"), oppure tutto insieme con `installa-v7-ssh.sh`.
- Il pezzo 15 controlla la sintassi, fa `docker restart assistente` (basta, il `.env` non cambia) e prova gli endpoint. Il backup dei file di ora va in `/opt/assistente/backup-v6/`. Memoria e promemoria restano in `/opt/assistente/data/memoria.db`.
- Poi Ctrl+Maiusc+R sulla scheda della chat.

## Passo 2: Home Assistant, tre file (File editor), poi UN riavvio
1. `rest_command-v7.yaml` sostituisce l'intero blocco `rest_command:` in `/config/configuration.yaml` (contiene anche le voci vecchie e 5 nuove: gestionale, lista, info, web, memoria). Fai prima una copia (`configuration.yaml.bak-prima-v7`).
2. `casa_locale_package-v7.yaml` sostituisce `/config/packages/casa_locale.yaml` (copia `.bak-prima-v7`). Ha già le entità vere: luci rgbw2_lampada e rgbw2_tv, Denon `denon_avr_x2600h_2` ingresso "TV Audio", robot `vacuum.xiaomi_robot_vacuum_x20`.
3. `casa_locale_sentences-v7.yaml` sostituisce `/config/custom_sentences/it/casa_locale.yaml` (copia `.bak-prima-v7`).
4. Strumenti per sviluppatori > Controlla la configurazione, poi **Riavvia Home Assistant** (i rest_command non si ricaricano a caldo).
5. Dopo il riavvio, Strumenti per sviluppatori > Stati: `sensor.locale_batterie`, `locale_temperature`, `locale_energia`, `locale_nas` devono avere l'attributo `testo`.

## Passo 3: Extended OpenAI (dopo il riavvio)
Impostazioni > Dispositivi e servizi > Extended OpenAI > ingranaggio dell'agente:
- Funzioni: incolla tutto `functions-v7.yaml` (15 funzioni al posto di 34).
- Prompt: incolla tutto `prompt-v7.txt`.
Prima di sostituire, copia le funzioni e il prompt attuali in un file di backup.

## Cosa cambia
- **Funzioni accorpate (15):** execute_services, get_state, meteo, get_calendar_events, gestisci_lista, memoria, gestionale_3d, printer_power, play_radio, spotify_control, cerca_web, info_ticino, stato_casa, robot_aspirapolvere, routine_casa. Niente delle 34 è perso. I dati inviati al modello per ogni richiesta scendono da circa 3.900 a circa 2.300 token per le funzioni e da 6.600 a 5.300 caratteri per il prompt.
- **Corsia veloce nuova (senza IA):** cambio CHF/EUR, festività e Pasqua, batterie, temperature (anche per stanza), energia e fotovoltaico, NAS. Nella chat `:8090` anche "quando è Pasqua" ora risponde subito (prima non veniva riconosciuto).
- **Robot:** "aspira / pulisci [stanza]" = solo spazzole; "lava [stanza]" (anche "fai lavare", "passa lo straccio in", "aspira e lava") = aspira e lava insieme (`sweeping_and_mopping`). Solo cucina, sala da pranzo, salotto e atrio. Il lavaggio si rifiuta se il panno non è montato o c'è l'avviso acqua.
- **Pannello 🧠 Memoria** nella chat (anche nella scheda `?embed=1`): cerca per parola, tab Ricordi e Promemoria, cestino con 5 secondi per annullare. Eliminando un promemoria si toglie anche la voce gemella dalla lista "Cose da fare" di HA.

## Frasi di prova
Quanto fanno 100 franchi in euro? · Quanti franchi sono 50 euro? · Quando è Pasqua? · Domani è festa? · Come stanno le batterie? · Che temperatura c'è in salotto? · Che temperatura c'è fuori? · Quanto consumiamo? · Come sta il NAS? · Pulisci l'atrio · Lava la cucina (partono davvero: provare di giorno) · Torna alla base · Aggiungi il burro alla lista della spesa · Cosa devo fare? · Quali bobine ho quasi finite? · Com'è la stampante? · Ricordami domani alle 18 di chiamare il dentista, poi aprire 🧠 Memoria e cancellarlo.

## Ritorno indietro
CT 210: copia i file di `/opt/assistente/backup-v6/` in `/opt/assistente/` e `docker restart assistente`. HA: rimetti i file `.bak-prima-v7` e riavvia; in Extended OpenAI rimetti `functions-v6.yaml` e `prompt-v6.txt` (nota: v6/casa_locale_package-v6.yaml è più vecchio del pacchetto in uso, per tornare indietro usa il `.bak-prima-v7`).


## Dopo l'installazione (4 dicembre)
- La regola "al massimo due ricerche" è già in `prompt-v7.txt`; `server-v7.py` include il ripiego per le risposte vuote (il CT ha già la stessa modifica).
- SearXNG: timeout 8/12 s e motori yahoo, qwant, google aggiunti sul CT (non è nei file v7).
- Widget chat aggiunto alla vista Casa della dashboard principale.
