# Instradatore del modello linguistico

Un piccolo servizio, solo libreria standard di Python, che sta tra Home Assistant e i modelli linguistici.

- Riceve richieste in formato OpenAI da Extended OpenAI Conversation.
- Le passa al fornitore principale e, se questo non risponde, alla riserva. Oggi sono Claude Sonnet e Google Gemini, ciascuno riserva dell'altro. Il modello si cambia nel file `.env`, senza toccare il codice.
- Tiene il conto della spesa e si ferma ai tetti giornalieri e mensili che scegli tu.
- Avvisa sul telefono, tramite Home Assistant, quando cambia fornitore o raggiunge un tetto.
- Nel registro scrive solo numeri e nomi tecnici: mai domande, risposte, prompt o chiavi.
- Le destinazioni dei fornitori sono fisse nel codice e l'accesso richiede un gettone.

## Resoconto dei costi
`resoconto_ha.py` crea in Home Assistant, senza file e senza riavvio, i sensori di spesa, un avviso serale sul telefono e una pagina "Costi IA" con i grafici. L'instradatore manda a Home Assistant solo numeri; nessuna chiamata all'IA. I valori sono stime: il dato ufficiale resta nelle console dei fornitori. Lo script si aspetta uno script di Home Assistant per le notifiche (`script.notifica_telefono`) e una plancia chiamata "Server": adattali ai tuoi.

Chiavi, gettone e indirizzi dei webhook stanno nel file `.env`, che non è nel repository: parti da `.env.example`. I numeri predefiniti nel codice (prezzi, tetti, crediti, porta) sono esempi.
