# Architettura

```mermaid
flowchart LR
  V[Satellite voce ESP32-S3] --> HA
  C[Chat web] --> HA
  T[Schermo touch] <--> HA
  HA[Home Assistant OS] -->|frasi note| FAST[Corsia veloce locale]
  HA -->|richieste complesse| LLM[NVIDIA Nemotron + 12 funzioni]
  HA -->|calendario, liste, memoria| PRIV[Risposte personali in casa]
  LLM -. riserva .-> OLL[Ollama locale]
  HA --> TTS[Edge TTS italiano]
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
| Edge TTS (voce Elsa) | Sintesi vocale delle risposte generali |
| Piper | Voce locale: nella chat legge le risposte personali |
| Risposte personali | Calendario, liste, promemoria, memoria e briefing, gestiti dal server di casa senza IA esterna |
| NVIDIA Nemotron-3-Ultra | LLM principale, via Extended OpenAI Conversation |
| Ollama su portatile | Piano B locale |
| SearXNG | Ricerca web privata |
| ESPHome + LVGL | Firmware dello schermo e del satellite, compilati sul container |
| Uptime Kuma + pannello | Monitoraggio e vista dei server |

## Flusso di una richiesta
1. Ingresso da chat, app o satellite.
2. Corsia veloce: frasi note (meteo, stampante, luci, radio, cambio, batterie…) in ~20 ms.
3. Frasi personali (calendario, liste, promemoria, memoria): risponde il server di casa, prima dell'IA.
4. Altrimenti l'agente IA con 12 funzioni (4–9 s).
5. Se l'IA fallisce: riserva su Ollama, con un insieme ridotto di funzioni.
6. Risposta scritta + voce; se il comando riguarda luci, robot o musica lo schermo apre la pagina giusta.

## Protezioni dell'agente IA
- **Elenco dei permessi**: l'IA comanda solo i dispositivi in un elenco fisso. Anche i servizi e i parametri sono controllati; ciò che non è previsto viene rifiutato e l'assistente lo dice.
- **Web e comandi separati**: dopo aver letto un testo dal web, nella stessa richiesta l'agente non esegue comandi e non legge altri dati. Così una pagina con istruzioni nascoste non può comandare la casa.
- **Ricerca controllata**: si aprono solo pagine comparse nei risultati di una ricerca recente.
- **Azioni delicate con controlli propri**: per esempio la presa della stampante 3D non si spegne se la stampante lavora o è calda.
- **Servizi in rete**: chiavi di accesso, porte aperte solo a chi ne ha bisogno, container con versioni fissate.

## Schermo
ESP32-S3 480×480 con firmware ESPHome + LVGL: Home, Pulizia (info e mappa live con comandi per stanza), Luci, Meteo, 3D (stampante), Musica; standby con foto a rotazione, impostazioni modificabili da Home Assistant.

## Satellite voce (in costruzione)
ESP32-S3 N16R8, microfono INMP441, amplificatore MAX98357A, altoparlante 3 W, wake word con microWakeWord, due bus I2S separati.

![Cablaggio](../assets/cablaggio-satellite.png)

## Trucchi imparati
- Le funzioni `rest` dell'agente non rendono template nell'URL: si usa `script` + `rest_command`.
- In ESPHome i binary_sensor `homeassistant` non eseguono `on_state` sul primo valore senza `trigger_on_initial_state: true`.
- Un container non rilegge il `.env` con un semplice restart: va ricreato.
