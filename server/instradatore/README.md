# Instradatore del modello linguistico

Un piccolo servizio, solo libreria standard di Python, che sta tra Home Assistant e i modelli linguistici.

- Riceve richieste in formato OpenAI da Extended OpenAI Conversation.
- Le passa al fornitore principale e, se questo non risponde, alla riserva. Oggi sono Claude Haiku e Google Gemini, ciascuno riserva dell'altro.
- Tiene il conto della spesa e si ferma ai tetti giornalieri e mensili che scegli tu.
- Avvisa sul telefono, tramite Home Assistant, quando cambia fornitore o raggiunge un tetto.
- Nel registro scrive solo numeri e nomi tecnici: mai domande, risposte, prompt o chiavi.
- Le destinazioni dei fornitori sono fisse nel codice e l'accesso richiede un gettone.

Chiavi, gettone e indirizzi dei webhook stanno nel file `.env`, che non è nel repository: parti da `.env.example`. I numeri predefiniti nel codice (prezzi, tetti, crediti, porta) sono esempi.
