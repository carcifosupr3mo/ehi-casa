# Comandi personalizzati

I comandi su misura della casa: cosa si dice, cosa succede, cosa è stato provato. Aggiornato il 2 gennaio 2027. Un comando nuovo entra qui quando è installato: la colonna delle prove dice se è già stato provato dal vivo.

| Comando | Frase tipo | Stato delle prove |
|---|---|---|
| [Accendi TV e spegni TV](#accendi-tv-e-spegni-tv) | "accendi TV" | installato, da provare in casa con gli apparecchi veri |
| [Volume](#volume) | "alza il volume della TV" | installato, da provare in casa |
| [Metti Spotify](#metti-spotify) | "metti Spotify" | installato, da provare in casa |
| [Cinema](#cinema) | "modalità cinema" | provato scrivendo, senza la TV |
| [Esco di casa](#esco-di-casa) | "esco di casa" | provato scrivendo; la variante con il robot no |
| [Al rientro](#al-rientro) | "ricordami quando torno a casa di..." | la frase funziona in chat; notifica al rientro da provare |
| [Radio](#radio) | "metti Rete Tre sul Denon" | provata solo sul PC |
| [Robot per stanza](#robot-per-stanza) | "pulisci la cucina" | provata la prima versione; "aspira" e "lava" no |

Nessuno è ancora stato provato a voce: serve il satellite.

## Aggiungere un comando senza scrivere codice
La sezione "Comandi" dentro Home Assistant è installata, da provare dal vivo con gli apparecchi veri.
- **Aspetto**: le voci sono divise per categoria, scelta in automatico in base al dispositivo.
- **Cosa fa**: si scrivono le frasi, si scelgono i dispositivi con nomi semplici e le azioni. I comandi si possono provare, mettere in pausa, cambiare ed eliminare. Le frasi già usate o riservate sono rifiutate.
- **Limiti**: 50 comandi. Solo i dispositivi di un elenco fisso.
- **Come funziona**: ogni comando è una normale automazione di Home Assistant, creata senza riavvio e senza IA.
- **Scelte della casa**: volume massimo dell'amplificatore, luci della sera e ora in cui arriva la domanda.

## Cambiare i comandi già pronti
Installato, da provare in casa.
- **Cosa fa**: cinema, esco di casa, radio, TV, robot e promemoria al rientro si cambiano dalla sezione "Comandi": frasi, azioni, risposta e pausa. "Torna all'originale" rimette tutto com'era.
- **Come funziona**: il comando modificato vince sulla frase di base. Una frase tolta o in pausa non fa ripartire la versione vecchia.
- **Limiti**: "esco di casa" con il robot ha azioni sue, quindi va cambiato a parte. Salvare può richiedere qualche secondo.

## Come funzionano
1. Home Assistant confronta la frase con le frasi locali. Se la riconosce esegue subito, senza IA.
2. Se non la riconosce, la frase passa all'IA, che ha funzioni equivalenti per quasi tutti questi comandi.

Per spegnere un comando basta metterlo in pausa nella sezione "Comandi".

I file di base sono in [`assistente/`](../assistente/).

## Accendi TV e spegni TV
- **Frasi**: "accendi TV", "accendi la TV" (anche televisione, tele, televisore), "accendi la TV e il Denon". Per spegnere le stesse con "spegni".
- **Cosa fa**: accende TV e amplificatore insieme e mette l'amplificatore sull'ingresso della TV. Risponde con lo stato letto davvero; se dopo circa un minuto uno dei due non risulta acceso arriva un avviso sul telefono.
- **Prova**: 14 frasi su 14 riconosciute, senza eseguirle. Da provare in casa con TV e amplificatore veri.
- **Come si spegne**: pausa nella sezione "Comandi".

## Volume
- **Frasi**: "alza (abbassa) il volume della TV" o "del Denon", anche "di 10"; "metti il volume del Denon a 45"; "silenzia la TV"; "a quanto è il volume del Denon".
- **Cosa fa**: agisce sull'amplificatore, da cui esce anche l'audio della TV. I numeri sono quelli del suo display; senza numero cambia di 5. Si ferma al massimo scelto nella sezione "Comandi".
- **Prova**: provato con un amplificatore finto. Da provare in casa con quello vero.
- **Come si spegne**: si disattiva l'automazione del volume in Home Assistant.

## Metti Spotify
- **Frase**: "metti Spotify". Altre frasi si creano nella sezione "Comandi".
- **Cosa fa**: accende l'amplificatore se serve e riprende la musica. Se non parte arriva una notifica con il motivo.
- **Prova**: da provare in casa.
- **Come si spegne**: pausa o Elimina nella sezione "Comandi".

## Cinema
- **Frasi**: "modalità cinema", "attiva (metti, avvia, accendi) la modalità cinema", "guardiamo un film", "vediamo un film", "facciamo partire un film".
- **Cosa fa**: abbassa le due luci della sala al 10%, accende TV e amplificatore, aspetta qualche secondo e mette l'amplificatore sull'ingresso della TV.
- **Prova**: dal vivo, scrivendo la frase, senza la TV. Accensione della TV e cambio di ingresso ancora da confermare.
- **Come si spegne**: pausa nella sezione "Comandi".

## Esco di casa
- **Frasi**: "esco", "esco di casa", "sto uscendo", "spegni tutto", "spegniamo tutto", "tutto spento". Con il robot: "esco di casa e fai partire il robot", "spegni tutto e avvia l'aspirapolvere".
- **Cosa fa**: spegne tutte le luci e tutti i lettori multimediali. Con la frase del robot avvia anche l'aspirapolvere. La presa della stampante 3D non si tocca.
- **Attenzione**: "spegni tutto" vale per tutta la casa, non per la stanza.
- **Prova**: dal vivo, scrivendo la frase: stampante e robot non toccati. Variante con il robot non ancora provata.
- **Come si spegne**: pausa nella sezione "Comandi".

## Al rientro
- **Frasi**: "ricordami quando torno a casa di [cosa]", "quando torno a casa ricordami di [cosa]". Con un'ora precisa resta un promemoria normale.
- **Cosa fa**: aggiunge la voce a una lista. Al rientro arriva una notifica con gli eventi vicini e le cose da fare, poi la lista si svuota.
- **Prova**: 32 prove automatiche su 32, poi la frase scritta in chat ha messo la voce nella lista. Notifica al rientro da provare in casa.
- **Come si spegne**: pausa nella sezione "Comandi".

## Radio
- **Frasi**: "metti (accendi, avvia, fai partire, fammi sentire, ascolta) [stazione] sul Denon" oppure "sulla TV"; "metti la radio sul Denon su Rete Uno". Per fermare: "ferma (spegni, togli) la radio sul Denon" oppure "sulla TV". Per l'amplificatore valgono anche "impianto" e "stereo".
- **Stazioni**: Rete Uno, Rete Due, Rete Tre, RTL 102.5.
- **Cosa fa**: avvia la stazione sull'amplificatore, anche se si dice "sulla TV", perché l'audio della TV esce da lì. Nella chat, senza lettore, parte sul PC.
- **Prova**: solo sul PC dalla chat. Su amplificatore e TV non ancora provata.
- **Come si spegne**: pausa nella sezione "Comandi".

## Robot per stanza
- **Frasi**: "pulisci (aspira) la cucina", "lava il salotto", "aspira e lava l'atrio"; "fai partire il robot", "pulisci tutta la casa"; "metti in pausa il robot"; "manda il robot alla base".
- **Stanze**: cucina, sala da pranzo, salotto, atrio.
- **Cosa fa**: "pulisci" e "aspira" usano solo le spazzole; "lava" aspira e lava insieme. Il lavaggio è rifiutato se manca il panno o c'è l'avviso dell'acqua. Il robot parte dopo circa 30 secondi.
- **Pagina Robot**: le stesse pulizie si avviano anche dalla mappa in Home Assistant, scegliendo stanze, modo e potenza. Installata, da provare con una pulizia vera.
- **Tutta la casa**: il robot pulisce solo le stanze dell'elenco, da qualunque parte arrivi il comando. Da provare con una pulizia vera.
- **Attenzione**: ogni comando che fa pulire cambia la modalità del robot.
- **Prova**: provata la prima versione, solo spazzole. "Aspira" e "lava" della versione attuale non ancora provati.
- **Come si spegne**: pausa nella sezione "Comandi".
