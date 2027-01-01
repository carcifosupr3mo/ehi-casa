# Comandi personalizzati

I comandi su misura della casa: cosa si dice, cosa succede, cosa è stato provato. Aggiornato il 1 gennaio 2027. Un comando nuovo entra qui solo quando è installato e provato.

| Comando | Frase tipo | Stato delle prove |
|---|---|---|
| [Cinema](#cinema) | "modalità cinema" | provato scrivendo, senza la TV |
| [Esco di casa](#esco-di-casa) | "esco di casa" | provato scrivendo; la variante con il robot no |
| [Al rientro](#al-rientro) | "ricordami quando torno a casa di..." | installato, in verifica |
| [Radio](#radio) | "metti Rete Tre sul Denon" | provata solo sul PC |
| [Robot per stanza](#robot-per-stanza) | "pulisci la cucina" | provata la prima versione; "aspira" e "lava" no |

Nessuno è ancora stato provato a voce: serve il satellite.

## Come funzionano
1. Home Assistant confronta la frase con le frasi locali. Se la riconosce esegue subito, senza IA.
2. Se non la riconosce, la frase passa all'IA, che ha funzioni equivalenti per quasi tutti questi comandi.

Per spegnere del tutto un comando vanno quindi tolte due cose: la frase locale e la funzione corrispondente dell'IA. Dopo aver tolto una frase basta ricaricare le frasi, senza riavviare Home Assistant.

I file di base sono in [`assistente/`](../assistente/).

## Cinema
- **Frasi**: "modalità cinema", "attiva (metti, avvia, accendi) la modalità cinema", "guardiamo un film", "vediamo un film", "facciamo partire un film".
- **Cosa fa**: abbassa le due luci della sala al 10%, accende TV e amplificatore, aspetta qualche secondo e mette l'amplificatore sull'ingresso della TV.
- **Prova**: dal vivo, scrivendo la frase, senza la TV. Accensione della TV e cambio di ingresso ancora da confermare.
- **Come si spegne**: si toglie la frase del cinema e, per l'IA, l'azione "cinema" dalla funzione delle routine.

## Esco di casa
- **Frasi**: "esco", "esco di casa", "sto uscendo", "spegni tutto", "spegniamo tutto", "tutto spento". Con il robot: "esco di casa e fai partire il robot", "spegni tutto e avvia l'aspirapolvere".
- **Cosa fa**: spegne tutte le luci e tutti i lettori multimediali. Con la frase del robot avvia anche l'aspirapolvere. La presa della stampante 3D non si tocca.
- **Attenzione**: "spegni tutto" vale per tutta la casa, non per la stanza.
- **Prova**: dal vivo, scrivendo la frase: stampante e robot non toccati. Variante con il robot non ancora provata.
- **Come si spegne**: si tolgono le due frasi (con e senza robot) e, per l'IA, l'azione "esco" dalla funzione delle routine.

## Al rientro
- **Frase**: "ricordami quando torno a casa di [cosa]".
- **Cosa fa**: aggiunge la voce a una lista. Al rientro arriva una notifica con gli eventi vicini e le cose da fare, poi la lista si svuota.
- **Prova**: installata, in verifica.
- **Come si spegne**: si disattiva l'automazione della notifica e si toglie la frase.

## Radio
- **Frasi**: "metti (accendi, avvia, fai partire, fammi sentire, ascolta) [stazione] sul Denon" oppure "sulla TV"; "metti la radio sul Denon su Rete Uno". Per fermare: "ferma (spegni, togli) la radio sul Denon" oppure "sulla TV". Per l'amplificatore valgono anche "impianto" e "stereo".
- **Stazioni**: Rete Uno, Rete Due, Rete Tre, RTL 102.5.
- **Cosa fa**: avvia la stazione sul lettore detto. Nella chat, senza lettore, parte sul PC.
- **Prova**: solo sul PC dalla chat. Su amplificatore e TV non ancora provata.
- **Come si spegne**: si tolgono le frasi per avviare e fermare la radio e, per l'IA, la funzione della radio.

## Robot per stanza
- **Frasi**: "pulisci (aspira) la cucina", "lava il salotto", "aspira e lava l'atrio"; "fai partire il robot", "pulisci tutta la casa"; "metti in pausa il robot"; "manda il robot alla base".
- **Stanze**: cucina, sala da pranzo, salotto, atrio.
- **Cosa fa**: "pulisci" e "aspira" usano solo le spazzole; "lava" aspira e lava insieme. Il lavaggio è rifiutato se manca il panno o c'è l'avviso dell'acqua. Il robot parte dopo circa 30 secondi.
- **Attenzione**: ogni comando che fa pulire cambia la modalità del robot.
- **Prova**: provata la prima versione, solo spazzole. "Aspira" e "lava" della versione attuale non ancora provati.
- **Come si spegne**: si tolgono le quattro frasi del robot e, per l'IA, la funzione dell'aspirapolvere.
