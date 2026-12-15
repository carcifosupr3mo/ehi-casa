# Architettura

```mermaid
flowchart LR
  V[Satellite voce ESP32-S3] --> HA
  C[Chat web] --> HA
  T[Schermo touch] <--> HA
  HA[Home Assistant OS] -->|frasi note| FAST[Corsia veloce locale]
  HA -->|richieste complesse| LLM[NVIDIA Nemotron + 15 funzioni]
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
| Edge TTS (voce Elsa) | Sintesi vocale; Piper tenuto come alternativa locale |
| NVIDIA Nemotron-3-Ultra | LLM principale, via Extended OpenAI Conversation |
| Ollama su portatile | Piano B locale |
| SearXNG | Ricerca web privata |
| ESPHome + LVGL | Firmware dello schermo e del satellite, compilati sul container |
| Uptime Kuma + pannello | Monitoraggio e vista dei server |

## Flusso di una richiesta
1. Ingresso da chat, app o satellite.
2. Corsia veloce: frasi note (meteo, stampante, luci, radio, cambio, batterie…) in ~20 ms.
3. Altrimenti l'agente IA con funzioni (4–9 s).
4. Se l'IA fallisce: riserva su Ollama.
5. Risposta scritta + voce; se il comando riguarda luci, robot o musica lo schermo apre la pagina giusta.

## Schermo
ESP32-S3 480×480 con firmware ESPHome + LVGL: Home, Pulizia (info e mappa live con comandi per stanza), Luci, Meteo, 3D (stampante), Musica; standby con foto a rotazione, impostazioni modificabili da Home Assistant.

## Satellite voce (in costruzione)
ESP32-S3 N16R8, microfono INMP441, amplificatore MAX98357A, altoparlante 3 W, wake word con microWakeWord, due bus I2S separati. Case 3D in due pezzi generato da script.

![Cablaggio](../assets/cablaggio-satellite.png)

## Trucchi imparati
- Le funzioni `rest` dell'agente non rendono template nell'URL: si usa `script` + `rest_command`.
- In ESPHome i binary_sensor `homeassistant` non eseguono `on_state` sul primo valore senza `trigger_on_initial_state: true`.
- Un container non rilegge il `.env` con un semplice restart: va ricreato.
