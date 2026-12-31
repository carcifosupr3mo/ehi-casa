#!/usr/bin/env python3
"""Parte di Home Assistant del resoconto di spesa dell'IA. Da lanciare sul server di casa.
Crea in HA, senza file e senza riavvio: un aiuto di testo, 15 sensori, due automazioni e la
vista "Costi IA" nella plancia Server. Usa il token di HA della chat e non lo stampa mai.
Nell'instradatore non entra nessun token di HA: lui manda solo numeri a un webhook.
Uso: python3 resoconto_ha.py installa | stato | notifica | togli
"""
import base64
import json
import os
import secrets
import socket
import struct
import sys
import time
import urllib.error
import urllib.request

ENV_INSTR = os.environ.get("ENV_INSTR", "/percorso/instradatore/.env")
ENV_CHAT = os.environ.get("ENV_CHAT", "/percorso/chat/.env")
HA_HOST = os.environ.get("HA_HOST", "homeassistant.local")
HA_PORTA = int(os.environ.get("HA_PORTA", "8123"))
HA = "http://%s:%d" % (HA_HOST, HA_PORTA)
COPIE = os.environ.get("COPIE", "/percorso/instradatore/copie")

AIUTO = "input_text.ia_resoconto"
AUTO_DATI = "ia_resoconto_dati"
AUTO_SERA = "ia_resoconto_sera"
VISTA = "costi-ia"
ORA_RESOCONTO = "21:00:00"

# Ordine dei campi nell'aiuto di testo: 14 numeri, il fornitore attivo, l'ora messa da HA.
CAMPI = ["oggi_claude", "oggi_gemini", "oggi_totale", "mese_claude", "mese_gemini",
         "domande_oggi", "chiamate_oggi_claude", "chiamate_oggi_gemini",
         "credito_claude", "credito_gemini", "cumulata_claude", "cumulata_gemini",
         "chiamate_cumulate_claude", "chiamate_cumulate_gemini", "attivo", "ora"]
INTERI = ("domande_oggi", "chiamate_oggi_claude", "chiamate_oggi_gemini",
          "chiamate_cumulate_claude", "chiamate_cumulate_gemini")
N = len(CAMPI)

# (entità, nome, campo, unità, state_class)
SENSORI = [
    ("sensor.ia_spesa_oggi_claude", "IA spesa oggi Claude", "oggi_claude", "USD", "measurement"),
    ("sensor.ia_spesa_oggi_gemini", "IA spesa oggi Gemini", "oggi_gemini", "USD", "measurement"),
    ("sensor.ia_spesa_oggi_totale", "IA spesa oggi totale", "oggi_totale", "USD", "measurement"),
    ("sensor.ia_spesa_mese_claude", "IA spesa mese Claude", "mese_claude", "USD", "measurement"),
    ("sensor.ia_spesa_mese_gemini", "IA spesa mese Gemini", "mese_gemini", "USD", "measurement"),
    ("sensor.ia_domande_oggi", "IA domande oggi", "domande_oggi", "domande", "measurement"),
    ("sensor.ia_chiamate_oggi_claude", "IA chiamate oggi Claude", "chiamate_oggi_claude", "chiamate", "measurement"),
    ("sensor.ia_chiamate_oggi_gemini", "IA chiamate oggi Gemini", "chiamate_oggi_gemini", "chiamate", "measurement"),
    ("sensor.ia_credito_claude_stimato", "IA credito Claude stimato", "credito_claude", "USD", "measurement"),
    ("sensor.ia_credito_gemini_stimato", "IA credito Gemini stimato", "credito_gemini", "USD", "measurement"),
    ("sensor.ia_spesa_cumulata_claude", "IA spesa cumulata Claude", "cumulata_claude", "USD", "total"),
    ("sensor.ia_spesa_cumulata_gemini", "IA spesa cumulata Gemini", "cumulata_gemini", "USD", "total"),
    ("sensor.ia_chiamate_cumulate_claude", "IA chiamate cumulate Claude", "chiamate_cumulate_claude", "chiamate", "total_increasing"),
    ("sensor.ia_chiamate_cumulate_gemini", "IA chiamate cumulate Gemini", "chiamate_cumulate_gemini", "chiamate", "total_increasing"),
    ("sensor.ia_fornitore_attivo", "IA fornitore attivo", "attivo", None, None),
    ("sensor.ia_ultimo_aggiornamento", "IA ultimo aggiornamento", "ora", None, None),
]


# ------------------------------------------------------------------ modelli

def modello_valore():
    """Testo che l'automazione scrive nell'aiuto: ogni valore passa da float o int con riserva."""
    pezzi = []
    for c in CAMPI:
        if c == "attivo":
            pezzi.append("(j.get('attivo') if j.get('attivo') in ['claude', 'gemini', 'nessuno'] else 'nessuno')")
        elif c == "ora":
            pezzi.append("(now().timestamp() | int)")
        elif c in INTERI:
            pezzi.append("(j.get('%s') | int(0))" % c)
        else:
            pezzi.append("(j.get('%s') | float(0) | round(4))" % c)
    return ("{% set j = trigger.json if trigger.json is mapping else {} %}"
            "{{ [" + ", ".join(pezzi) + "] | join('|') }}")


def modello_sensore(campo):
    i = CAMPI.index(campo)
    testa = "{%% set p = states('%s').split('|') %%}" % AIUTO
    if campo == "attivo":
        return testa + ("{{ p[%d] if p | length == %d and p[%d] in ['claude', 'gemini', 'nessuno'] else none }}"
                        % (i, N, i))
    if campo == "ora":
        return testa + ("{{ (p[%d] | int(0)) | timestamp_custom('%%Y-%%m-%%dT%%H:%%M:%%S+00:00', false) "
                        "if p | length == %d and p[%d] | int(0) > 0 else none }}" % (i, N, i))
    filtro = "int(0)" if campo in INTERI else "float(0)"
    return testa + "{{ p[%d] | %s if p | length == %d else none }}" % (i, filtro, N)


def _d(entita):
    return "('%.2f' | format(states('" + entita + "') | float(0))) | replace('.', ',')"


MODELLO_NOTIFICA = (
    "{% set agg = as_timestamp(states('sensor.ia_ultimo_aggiornamento'), 0) %}"
    "{% if now().timestamp() - agg > 3600 %}"
    "Resoconto spesa IA non disponibile: l'instradatore non manda dati da più di un'ora."
    "{% else %}"
    "Spesa IA di oggi: {{ " + _d("sensor.ia_spesa_oggi_totale") + " }} dollari "
    "(Claude {{ " + _d("sensor.ia_spesa_oggi_claude") + " }}, Gemini {{ " + _d("sensor.ia_spesa_oggi_gemini") + " }}). "
    "Domande: {{ states('sensor.ia_domande_oggi') | int(0) }}. "
    "Ciclo in corso: Claude {{ " + _d("sensor.ia_spesa_mese_claude") + " }}, Gemini {{ " + _d("sensor.ia_spesa_mese_gemini") + " }}. "
    "Credito stimato: Claude {{ " + _d("sensor.ia_credito_claude_stimato") + " }}, "
    "Gemini {{ " + _d("sensor.ia_credito_gemini_stimato") + " }}. Sono stime."
    "{% endif %}")


def automazione_dati(ident):
    return {
        "id": AUTO_DATI, "alias": "Resoconto spesa IA: dati dall'instradatore",
        "description": "Riceve i numeri di spesa dall'instradatore e li scrive in %s." % AIUTO,
        "mode": "queued",
        "trigger": [{"platform": "webhook", "webhook_id": ident,
                     "allowed_methods": ["POST"], "local_only": True}],
        "action": [{"service": "input_text.set_value", "target": {"entity_id": AIUTO},
                    "data": {"value": modello_valore()}}],
    }


def automazione_sera():
    return {
        "id": AUTO_SERA, "alias": "Resoconto spesa IA",
        "description": "Ogni sera manda al telefono la spesa stimata dell'IA. L'orario si cambia qui.",
        "mode": "single",
        "trigger": [{"platform": "time", "at": ORA_RESOCONTO}],
        "action": [{"service": "script.notifica_telefono", "data": {
            "titolo": "Spesa IA di oggi", "messaggio": MODELLO_NOTIFICA, "alta": False}}],
    }


def vista():
    usd = ["sensor.ia_spesa_cumulata_claude", "sensor.ia_spesa_cumulata_gemini"]
    chi = ["sensor.ia_chiamate_cumulate_claude", "sensor.ia_chiamate_cumulate_gemini"]
    return {"title": "Costi IA", "path": VISTA, "icon": "mdi:cash-multiple", "cards": [
        {"type": "markdown", "content":
            "Valori **stimati** dai contatori di casa. Il dato ufficiale è nelle console di "
            "[Claude](https://platform.claude.com) e di [Google AI Studio](https://aistudio.google.com)."},
        {"type": "entities", "title": "Oggi", "entities": [
            {"entity": "sensor.ia_spesa_oggi_totale", "name": "Spesa di oggi"},
            {"entity": "sensor.ia_spesa_oggi_claude", "name": "Claude"},
            {"entity": "sensor.ia_spesa_oggi_gemini", "name": "Gemini"},
            {"entity": "sensor.ia_domande_oggi", "name": "Domande"},
            {"entity": "sensor.ia_chiamate_oggi_claude", "name": "Chiamate a Claude"},
            {"entity": "sensor.ia_chiamate_oggi_gemini", "name": "Chiamate a Gemini"},
            {"entity": "sensor.ia_fornitore_attivo", "name": "Fornitore attivo"},
            {"entity": "sensor.ia_ultimo_aggiornamento", "name": "Ultimo aggiornamento"}]},
        {"type": "entities", "title": "Ciclo in corso e credito stimato", "entities": [
            {"entity": "sensor.ia_spesa_mese_claude", "name": "Claude, spesa del ciclo"},
            {"entity": "sensor.ia_credito_claude_stimato", "name": "Claude, credito stimato"},
            {"entity": "sensor.ia_spesa_mese_gemini", "name": "Gemini, spesa del ciclo"},
            {"entity": "sensor.ia_credito_gemini_stimato", "name": "Gemini, credito stimato"}]},
        {"type": "statistics-graph", "title": "Spesa per giorno, ultimi 30 giorni (dollari)",
         "chart_type": "bar", "period": "day", "days_to_show": 30, "stat_types": ["change"], "entities": usd},
        {"type": "statistics-graph", "title": "Chiamate per giorno, ultimi 30 giorni",
         "chart_type": "bar", "period": "day", "days_to_show": 30, "stat_types": ["change"], "entities": chi},
        {"type": "history-graph", "title": "Spesa di oggi (dollari)", "hours_to_show": 24,
         "entities": ["sensor.ia_spesa_oggi_claude", "sensor.ia_spesa_oggi_gemini"]},
        {"type": "statistics-graph", "title": "Spesa per mese, ultimi 12 mesi (dollari)",
         "chart_type": "bar", "period": "month", "days_to_show": 365, "stat_types": ["change"], "entities": usd},
    ]}


# --------------------------------------------------------------- collegamenti

def leggi_env(percorso):
    d = {}
    for riga in open(percorso, encoding="utf-8"):
        riga = riga.strip()
        if riga and not riga.startswith("#") and "=" in riga:
            k, v = riga.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def token():
    t = leggi_env(ENV_CHAT).get("HA_TOKEN", "")
    if not t:
        sys.exit("FERMO: token di HA non trovato nel file della chat")
    return t


def ha(metodo, percorso, corpo=None, attesa=30, con_token=True):
    dati = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(HA + percorso, data=dati, method=metodo)
    r.add_header("Content-Type", "application/json")
    if con_token:
        r.add_header("Authorization", "Bearer " + token())
    try:
        with urllib.request.urlopen(r, timeout=attesa) as risp:
            testo = risp.read().decode("utf-8", "replace")
            codice = risp.status
    except urllib.error.HTTPError as e:
        testo, codice = e.read().decode("utf-8", "replace"), e.code
    except Exception as e:
        return 0, type(e).__name__
    try:
        return codice, json.loads(testo) if testo else None
    except ValueError:
        return codice, testo[:200]


class WS:
    def __init__(self):
        self.n = 0
        self.s = socket.create_connection((HA_HOST, HA_PORTA), timeout=20)
        chiave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /api/websocket HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n"
                        "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
                        % (HA_HOST, HA_PORTA, chiave)).encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf:
            self.buf += self._ric()
        testa, self.buf = self.buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in testa.split(b"\r\n")[0]:
            sys.exit("FERMO: HA non ha aperto il collegamento")
        self.ricevi()                                   # auth_required
        self.manda({"type": "auth", "access_token": token()})
        if self.ricevi().get("type") != "auth_ok":
            sys.exit("FERMO: HA ha rifiutato il token della chat")

    def _ric(self):
        d = self.s.recv(65536)
        if not d:
            sys.exit("FERMO: collegamento chiuso da HA")
        return d

    def _leggi(self, n):
        while len(self.buf) < n:
            self.buf += self._ric()
        d, self.buf = self.buf[:n], self.buf[n:]
        return d

    def manda(self, oggetto):
        dati = json.dumps(oggetto).encode()
        m = os.urandom(4)
        n = len(dati)
        if n < 126:
            testa = struct.pack("!BB", 0x81, 0x80 | n)
        elif n < 65536:
            testa = struct.pack("!BBH", 0x81, 0x80 | 126, n)
        else:
            testa = struct.pack("!BBQ", 0x81, 0x80 | 127, n)
        self.s.sendall(testa + m + bytes(b ^ m[i % 4] for i, b in enumerate(dati)))

    def ricevi(self):
        testo = b""
        while True:
            b1, b2 = self._leggi(2)
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._leggi(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._leggi(8))[0]
            dati = self._leggi(n)
            op = b1 & 0x0F
            if op == 8:
                sys.exit("FERMO: collegamento chiuso da HA")
            if op in (9, 10):
                continue
            testo += dati
            if b1 & 0x80:
                return json.loads(testo)

    def chiedi(self, tipo, **altro):
        """Risultato, oppure None con il codice di errore in self.errore."""
        self.n += 1
        self.errore = None
        self.manda(dict(id=self.n, type=tipo, **altro))
        while True:
            r = self.ricevi()
            if r.get("id") == self.n and r.get("type") == "result":
                if not r.get("success"):
                    self.errore = str((r.get("error") or {}).get("code"))
                    return None
                return r.get("result") if r.get("result") is not None else True


def esiste(entita):
    return ha("GET", "/api/states/" + entita)[0] == 200


def stato(entita):
    c, j = ha("GET", "/api/states/" + entita)
    return j.get("state") if c == 200 and isinstance(j, dict) else None


# ------------------------------------------------------------------ installa

def webhook_nel_env():
    """Identificativo del webhook nel .env dell'instradatore; se manca lo crea. Mai stampato."""
    env = leggi_env(ENV_INSTR)
    url = env.get("WEBHOOK_RESOCONTO", "")
    ident = url.rsplit("/", 1)[-1]
    if url.startswith(HA + "/api/webhook/") and len(ident) == 64:
        return ident, False
    ident = secrets.token_hex(32)
    righe = [x for x in open(ENV_INSTR, encoding="utf-8").read().splitlines()
             if x.split("=", 1)[0].strip() != "WEBHOOK_RESOCONTO"]
    righe.append("WEBHOOK_RESOCONTO=%s/api/webhook/%s" % (HA, ident))
    fd = os.open(ENV_INSTR + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, ("\n".join(righe) + "\n").encode())
    os.close(fd)
    os.replace(ENV_INSTR + ".tmp", ENV_INSTR)
    return ident, True


def crea_aiuto(w):
    if esiste(AIUTO):
        print("aiuto di testo: c'è già")
        return True
    r = w.chiedi("input_text/create", name="IA resoconto", max=255, icon="mdi:cash-multiple")
    if r is None:
        print("NON VA: aiuto di testo non creato (%s)" % w.errore)
        return False
    time.sleep(1)
    if not esiste(AIUTO):
        print("NON VA: aiuto creato ma con un altro nome (%s)" % (r.get("id") if isinstance(r, dict) else "?"))
        return False
    print("aiuto di testo: creato")
    return True


def crea_sensore(w, entita, nome, campo, unita, classe):
    if esiste(entita):
        return "c'è già"
    c, j = ha("POST", "/api/config/config_entries/flow", {"handler": "template", "show_advanced_options": False})
    if c != 200 or not isinstance(j, dict) or "flow_id" not in j:
        return "NON VA: flusso non aperto (codice %s)" % c
    flusso = j["flow_id"]
    if j.get("type") == "menu":
        c, j = ha("POST", "/api/config/config_entries/flow/" + flusso, {"next_step_id": "sensor"})
    if c != 200 or not isinstance(j, dict) or j.get("type") != "form":
        ha("DELETE", "/api/config/config_entries/flow/" + flusso)
        return "NON VA: modulo del sensore non aperto (codice %s)" % c
    ammessi = {x.get("name") for x in (j.get("data_schema") or []) if isinstance(x, dict)}
    dati = {"name": nome, "state": modello_sensore(campo)}
    if unita:
        dati["unit_of_measurement"] = unita
    if classe:
        dati["state_class"] = classe
    if campo == "ora":
        dati["device_class"] = "timestamp"
    saltati = [k for k in dati if ammessi and k not in ammessi]
    dati = {k: v for k, v in dati.items() if k not in saltati}
    c, j = ha("POST", "/api/config/config_entries/flow/" + flusso, dati)
    if c != 200 or not isinstance(j, dict) or j.get("type") != "create_entry":
        ha("DELETE", "/api/config/config_entries/flow/" + flusso)
        errori = j.get("errors") if isinstance(j, dict) else j
        return "NON VA: sensore non creato (codice %s, %s)" % (c, json.dumps(errori)[:120])
    voce = (j.get("result") or {}).get("entry_id")
    time.sleep(0.5)
    if not esiste(entita):
        reg = w.chiedi("config/entity_registry/list") or []
        mie = [r["entity_id"] for r in reg if isinstance(r, dict) and r.get("config_entry_id") == voce]
        if len(mie) != 1 or w.chiedi("config/entity_registry/update", entity_id=mie[0], new_entity_id=entita) is None:
            return "NON VA: creato con un altro nome (%s)" % (mie or "?")
        time.sleep(0.5)
    return "creato" + (", senza " + ",".join(saltati) if saltati else "")


def trova_plancia(w):
    """url_path della plancia Server, oppure None con la spiegazione stampata."""
    elenco = w.chiedi("lovelace/dashboards/list")
    if not isinstance(elenco, list):
        print("VISTA NON AGGIUNTA: elenco delle plance non letto (%s)" % w.errore)
        return None
    precise = [d for d in elenco if str(d.get("title", "")).strip().lower() == "server"]
    simili = [d for d in elenco if "server" in str(d.get("title", "")).lower()]
    scelte = precise if len(precise) == 1 else (simili if len(simili) == 1 else [])
    if not scelte:
        print("VISTA NON AGGIUNTA: non trovo una sola plancia Server. Plance:",
              [d.get("title") for d in elenco])
        return None
    if scelte[0].get("mode") != "storage":
        print("VISTA NON AGGIUNTA: la plancia Server è scritta in un file YAML, non la posso salvare da qui.")
        return None
    return scelte[0]["url_path"]


def copia_plancia(conf):
    os.makedirs(COPIE, mode=0o700, exist_ok=True)
    nome = os.path.join(COPIE, "plancia-server.bak-%s.json" % time.strftime("%Y%m%d-%H%M%S"))
    fd = os.open(nome, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.write(fd, json.dumps(conf, ensure_ascii=False, indent=1).encode())
    os.close(fd)
    if json.load(open(nome, encoding="utf-8")) != conf:
        print("VISTA NON AGGIUNTA: la copia della plancia non si rilegge uguale.")
        return None
    return nome


def metti_vista(w, togli=False):
    percorso = trova_plancia(w)
    if percorso is None:
        return False
    conf = w.chiedi("lovelace/config", url_path=percorso, force=False)
    if not isinstance(conf, dict) or not isinstance(conf.get("views"), list):
        print("VISTA NON AGGIUNTA: configurazione della plancia Server non letta o non a viste (%s)" % w.errore)
        return False
    c_era = any(isinstance(v, dict) and v.get("path") == VISTA for v in conf["views"])
    if togli and not c_era:
        print("vista Costi IA: non c'era")
        return True
    copia = copia_plancia(conf)
    if not copia:
        return False
    nuova = dict(conf)
    nuova["views"] = [v for v in conf["views"] if not (isinstance(v, dict) and v.get("path") == VISTA)]
    if len(conf["views"]) - len(nuova["views"]) > 1:
        print("VISTA NON AGGIUNTA: più viste con lo stesso indirizzo, non tocco niente.")
        return False
    if not togli:
        nuova["views"].append(vista())
    if w.chiedi("lovelace/config/save", url_path=percorso, config=nuova) is None:
        print("VISTA NON AGGIUNTA: HA non ha salvato la plancia (%s). Niente è cambiato." % w.errore)
        return False
    dopo = w.chiedi("lovelace/config", url_path=percorso, force=True)
    attese = len(conf["views"]) + (0 if c_era else 1) - (1 if togli else 0)
    buono = isinstance(dopo, dict) and len(dopo.get("views") or []) == attese
    print("vista Costi IA nella plancia Server: %s | viste prima %d, dopo %d | copia: %s | %s" % (
        "tolta" if togli else ("aggiornata" if c_era else "aggiunta"), len(conf["views"]),
        len((dopo or {}).get("views") or []) if isinstance(dopo, dict) else -1, copia, "OK" if buono else "NON VA"))
    return buono


def non_esporre(w):
    """L'aiuto e i sensori non vanno nell'elenco dei dispositivi dell'assistente: costerebbero token."""
    nostre = [AIUTO] + [x[0] for x in SENSORI]
    w.chiedi("homeassistant/expose_entity", assistants=["conversation"], entity_ids=nostre, should_expose=False)
    esp = w.chiedi("homeassistant/expose_entity/list")
    esp = esp.get("exposed_entities", {}) if isinstance(esp, dict) else None
    if esp is None:
        print("esposizione all'assistente: NON CONTROLLATA (%s)" % w.errore)
        return False
    ancora = [e for e in nostre if isinstance(esp.get(e), dict) and esp[e].get("conversation")]
    print("esposte all'assistente tra le entità nuove: %d %s" % (len(ancora), "OK" if not ancora else "NON VA " + str(ancora)))
    return not ancora


def installa():
    print("== Resoconto di spesa: parte di Home Assistant ==")
    c, _ = ha("GET", "/api/")
    if c != 200:
        print("FERMO: HA non risponde con il token della chat (codice %s)" % c)
        return False
    if not esiste("script.notifica_telefono"):
        print("FERMO: in HA non trovo script.notifica_telefono")
        return False
    ident, nuovo = webhook_nel_env()
    print("indirizzo del resoconto nel .env dell'instradatore:", "creato adesso" if nuovo else "c'era già", "(non lo mostro)")
    w = WS()
    if not crea_aiuto(w):
        return False
    c, j = ha("POST", "/api/config/automation/config/" + AUTO_DATI, automazione_dati(ident))
    print("automazione che riceve i dati: codice", c, "OK" if c == 200 else "NON VA " + json.dumps(j)[:120])
    if c != 200:
        return False
    tutto = True
    for entita, nome, campo, unita, classe in SENSORI:
        esito = crea_sensore(w, entita, nome, campo, unita, classe)
        print("  %-38s %s" % (entita, esito))
        tutto = tutto and not esito.startswith("NON VA")
    if not tutto:
        print("FERMO: non tutti i sensori sono stati creati. Per togliere quelli fatti: python3 %s togli" % sys.argv[0])
        return False
    c, j = ha("POST", "/api/config/automation/config/" + AUTO_SERA, automazione_sera())
    print("automazione del resoconto delle %s: codice" % ORA_RESOCONTO[:5], c, "OK" if c == 200 else "NON VA " + json.dumps(j)[:120])
    if c != 200:
        return False
    tutto = non_esporre(w) and tutto
    vista_ok = metti_vista(w)
    time.sleep(2)
    for a in (AUTO_DATI, AUTO_SERA):
        s = [x for x in (ha("GET", "/api/states")[1] or []) if isinstance(x, dict)
             and (x.get("attributes") or {}).get("id") == a]
        print("automazione %s in HA: %s" % (a, s[0]["state"] if s else "NON TROVATA"))
        tutto = tutto and bool(s) and s[0]["state"] == "on"
    print("PARTE DI HOME ASSISTANT:", "FATTA" if tutto and vista_ok else
          ("FATTA SENZA LA VISTA" if tutto else "NON COMPLETA"))
    return tutto


def mostra():
    """Stato dei sensori a confronto con /resoconto dell'instradatore. Sola lettura."""
    env = leggi_env(ENV_INSTR)
    r = urllib.request.Request(os.environ.get("INSTR", "http://127.0.0.1:8080") + "/resoconto")
    r.add_header("Authorization", "Bearer " + env.get("GETTONE", ""))
    try:
        with urllib.request.urlopen(r, timeout=10) as risp:
            res = json.loads(risp.read())
    except Exception as e:
        print("resoconto dell'instradatore non letto:", type(e).__name__)
        return False
    v = res["valori"]
    print("instradatore %s | giorno %s | cicli dal %s | ultimo invio a casa: %s" % (
        res.get("versione"), res.get("giorno"), json.dumps(res.get("ciclo_dal")), json.dumps(res.get("invio_a_casa"))))
    uguali = True
    for entita, _, campo, _, _ in SENSORI:
        s = stato(entita)
        if campo == "ora":
            print("  %-38s %s" % (entita, s))
            uguali = uguali and s not in (None, "unknown", "unavailable")
            continue
        if campo == "attivo":
            stesso = s == v[campo]
        else:
            try:
                stesso = abs(float(s) - float(v[campo])) < 0.00006
            except (TypeError, ValueError):
                stesso = False
        uguali = uguali and stesso
        print("  %-38s %-12s instradatore: %-10s %s" % (entita, s, v[campo], "uguale" if stesso else "DIVERSO"))
    print("sensori uguali all'instradatore:", "SI" if uguali else "NO")
    return uguali


def notifica():
    c, _ = ha("POST", "/api/services/automation/trigger", {
        "entity_id": _entita_automazione(AUTO_SERA), "skip_condition": True})
    print("resoconto di prova lanciato: codice", c, "(deve arrivare una notifica sul telefono)")
    return c == 200


def _entita_automazione(ident):
    for x in ha("GET", "/api/states")[1] or []:
        if isinstance(x, dict) and (x.get("attributes") or {}).get("id") == ident:
            return x["entity_id"]
    return "automation.non_trovata"


def togli():
    """Toglie da HA solo quello che ha creato questa richiesta. I dati dell'instradatore restano."""
    print("== Resoconto di spesa: tolgo la parte di Home Assistant ==")
    w = WS()
    metti_vista(w, togli=True)
    for a in (AUTO_SERA, AUTO_DATI):
        print("automazione %s tolta: codice %s" % (a, ha("DELETE", "/api/config/automation/config/" + a)[0]))
    reg = w.chiedi("config/entity_registry/list") or []
    per_entita = {r.get("entity_id"): r for r in reg if isinstance(r, dict)}
    for entita, _, _, _, _ in SENSORI:
        r = per_entita.get(entita)
        if not r or r.get("platform") != "template" or not r.get("config_entry_id"):
            print("  %-38s non c'era" % entita)
            continue
        c, _ = ha("DELETE", "/api/config/config_entries/entry/" + r["config_entry_id"])
        print("  %-38s tolto: codice %s" % (entita, c))
    r = per_entita.get(AIUTO)
    if r and r.get("platform") == "input_text":
        ok = w.chiedi("input_text/delete", input_text_id=r.get("unique_id"))
        print("aiuto di testo tolto:", "si" if ok is not None else "no (%s)" % w.errore)
    print("Fatto. Nel .env dell'instradatore resta WEBHOOK_RESOCONTO: senza l'automazione non arriva a niente.")
    return True


if __name__ == "__main__":
    comandi = {"installa": installa, "stato": mostra, "notifica": notifica, "togli": togli}
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c not in comandi:
        print(__doc__)
        sys.exit(2)
    sys.exit(0 if comandi[c]() is not False else 1)
