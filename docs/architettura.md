# Architettura

```mermaid
flowchart LR
  V[Satellite voce ESP32-S3] --> HA
  C[Chat web] --> HA
  T[Schermo touch] <--> HA
  HA[Home Assistant OS] -->|frasi note| FAST[Corsia veloce locale]
  HA -->|richieste complesse| LLM[Scelta del fornitore in casa: Claude Sonnet o Gemini, 12 funzioni]
  HA -->|calendario, liste, memoria| PRIV[Risposte personali in casa]
  HA --> TTS[Piper, voce italiana in casa]
  subgraph PVE[Proxmox · container HOME]
    W[Whisper STT]
    S[SearXNG]
    CH[Chat web]
    F[Foto]
    M[Mappa robot]
    K[Uptime Kuma]
    P[Pannello server]
    E[Build ESPHome]
  end
  HA --- PVE
```

## Componenti
| Componente | Ruolo |
|---|---|
| Home Assistant OS | Cuore: entità, automazioni, agente di conversazione |
| Proxmox (container "HOME", Debian + Docker) | Servizi di supporto, 4 GB di RAM |
| Whisper small-int8 | Riconoscimento vocale italiano (protocollo Wyoming) |
| Piper | Sintesi vocale in casa: un'unica voce per tutte le risposte, nella chat e a voce |
| Risposte personali | Calendario, liste, promemoria, memoria e briefing, gestiti dal server di casa senza IA esterna |
| Instradatore | Piccolo servizio in casa tra Home Assistant e i modelli: sceglie il fornitore, passa alla riserva e rispetta i tetti di spesa |
| Claude Sonnet 5.6 | LLM principale, via Extended OpenAI Conversation |
| Google Gemini 3.8 Flash | LLM di riserva |
| SearXNG | Ricerca web privata |
| ESPHome + LVGL | Firmware dello schermo e del satellite, compilati sul container |
| Uptime Kuma + pannello | Monitoraggio e vista dei server |

## Flusso di una richiesta
1. Ingresso da chat, app o satellite.
2. Corsia veloce: frasi note (meteo, stampante, luci, radio, cambio, batterie…) in ~20 ms.
3. Frasi personali (calendario, liste, promemoria, memoria): risponde il server di casa, prima dell'IA.
4. Altrimenti l'agente IA con 12 funzioni (circa 3 s). Se il fornitore principale non risponde, l'instradatore passa alla riserva.
5. Risposta scritta + voce; se il comando riguarda luci, robot o musica lo schermo apre la pagina giusta.

## Protezioni dell'agente IA
- **Elenco dei permessi**: l'IA comanda solo i dispositivi in un elenco fisso. Anche i servizi e i parametri sono controllati; ciò che non è previsto viene rifiutato e l'assistente lo dice.
- **Web e comandi separati**: dopo aver letto un testo dal web, nella stessa richiesta l'agente non esegue comandi e non legge altri dati. Così una pagina con istruzioni nascoste non può comandare la casa.
- **Ricerca controllata**: si aprono solo pagine comparse nei risultati di una ricerca recente.
- **Azioni delicate con controlli propri**: per esempio la presa della stampante 3D non si spegne se la stampante lavora o è calda.
- **Servizi in rete**: chiavi di accesso, porte aperte solo a chi ne ha bisogno, container con versioni fissate.

## Comandi e pagine di Home Assistant
- **Comandi**: ogni comando creato o modificato è una normale automazione di Home Assistant. Vince sulla frase di base e si può mettere in pausa o riportare all'originale. Pulsanti, schermo e assistente usano lo stesso comando.
- **Pagine**: Casa (con un panorama che segue il meteo), Luci, TV, Musica, Robot, Server (stato dei servizi e costi dell'IA) e Altro. TV, musica e robot sono pagine del servizio della chat mostrate dentro Home Assistant.
- **Robot**: pulisce solo le stanze di un elenco fisso, da qualunque parte arrivi il comando.

Installati, da provare con gli apparecchi veri. Dettagli in [comandi-personalizzati.md](comandi-personalizzati.md).

## Schermo
ESP32-S3 480×480 con firmware ESPHome + LVGL: Home, Pulizia (info e mappa live con comandi per stanza), Luci, Meteo, 3D (stampante), Musica; standby con foto a rotazione, impostazioni modificabili da Home Assistant. Una nuova grafica, più semplice, è stata scelta e il firmware è in preparazione.

## Satellite voce (in costruzione)
ESP32-S3 N16R8, microfono INMP441, amplificatore MAX98357A, altoparlante 3 W, wake word con microWakeWord, due bus I2S separati. Guida: [montaggio-satellite.md](montaggio-satellite.md).

![Cablaggio](../assets/cablaggio-satellite.png)

## Trucchi imparati
- Le funzioni `rest` dell'agente non rendono template nell'URL: si usa `script` + `rest_command`.
- In ESPHome i binary_sensor `homeassistant` non eseguono `on_state` sul primo valore senza `trigger_on_initial_state: true`.
- Un container non rilegge il `.env` con un semplice restart: va ricreato.
