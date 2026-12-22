# Firmware

- `schermo/`: generatore Python (`gen2.py`) e YAML ESPHome + LVGL dello schermo touch 480×480.
  `schermo-casa.yaml` è la versione più recente, con la pagina voce: **compilata, non ancora installata**. `gen2.py` è il generatore della versione precedente.
- `satellite/`: YAML del satellite vocale (ESP32-S3).

Chiavi, password e Wi-Fi sono `!secret`: vanno nel tuo `secrets.yaml`. Gli indirizzi IP sono segnaposto (`192.168.x.N`).
