# Assistente

| File | Cosa contiene |
|---|---|
| `prompt-v10.txt` | Prompt dell'agente IA principale |
| `functions-v10.yaml` | Le 12 funzioni dell'agente (Extended OpenAI Conversation) |
| `functions-riserva-locale.yaml` | Funzioni ridotte per l'agente di riserva su Ollama |
| `automazione-dati-personali.yaml` | Automazione che manda calendario, liste, promemoria e memoria al server di casa invece che all'IA |
| `risposte_personali.py` | Estratto del server della chat: riconosce le frasi personali e risponde. Da solo non parte, usa funzioni del resto del server |
| `casa_locale_package.yaml`, `casa_locale_sentences.yaml` | Risposte immediate senza IA (versione di base v7) |
| `rest_command.yaml` | Chiamate da Home Assistant ai servizi di casa (versione di base v7) |

## Da adattare
- L'elenco `ammessi` in `functions-v10.yaml` contiene **solo esempi**: scrivi i dispositivi che l'IA può comandare, e lascia fuori quelli delicati.
- Nomi, calendari, sensori e indirizzi sono segnaposto.
- Token e chiavi vanno in un file `.env` o nei segreti, mai nel codice.
