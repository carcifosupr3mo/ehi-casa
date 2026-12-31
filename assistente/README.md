# Assistente

I file qui sotto sono la versione 11. In casa è in uso la versione 12 (30 dicembre), non ancora pubblicata.

| File | Cosa contiene |
|---|---|
| `prompt-v11.txt` | Prompt dell'agente IA principale |
| `functions-v11.yaml` | Le 12 funzioni dell'agente (Extended OpenAI Conversation). Comandi e letture valgono solo per elenchi fissi di dispositivi |
| `functions-riserva-locale.yaml`, `prompt-riserva-locale.txt` | Funzioni e prompt ridotti per un agente di riserva su un modello locale (luci, timer, meteo e alcuni sensori) |
| `automazione-dati-personali.yaml` | Automazione che manda calendario, liste, promemoria e memoria al server di casa invece che all'IA (versione del 22 dicembre) |
| `casa_locale_package.yaml`, `casa_locale_sentences.yaml` | Risposte immediate senza IA (versione di base v7) |
| `rest_command.yaml` | Chiamate da Home Assistant ai servizi di casa (versione di base v7) |

Il codice che riconosce le frasi personali e risponde è in [`server/chat/server.py`](../server/chat/server.py).

## Da adattare
- Gli elenchi di dispositivi in `functions-v11.yaml` (quelli comandabili e quelli leggibili) contengono **solo esempi**: scrivi i tuoi, e lascia fuori quelli delicati.
- Nomi, calendari, sensori e indirizzi sono segnaposto.
- Token e chiavi vanno in un file `.env` o nei segreti, mai nel codice.
