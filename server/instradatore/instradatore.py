#!/usr/bin/env python3
"""Instradatore IA di casa.

Riceve richieste in formato OpenAI da Home Assistant e le passa a Claude
(principale) o a Gemini (riserva). Solo libreria standard di Python.
Nel registro non finiscono mai domande, risposte, prompt o chiavi.
"""
import collections
import datetime
import hmac
import http.client
import json
import os
import ssl
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSIONE = "1.3"

# Destinazioni fisse: non si leggono dalla richiesta e non si seguono reindirizzamenti.
URL = {
    "claude": "https://api.anthropic.com/v1/chat/completions",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
}
FORNITORI = ("claude", "gemini", "gemini2")
# gemini2 è un secondo modello di Google: stesso indirizzo, stessa chiave, stesso credito.
SERVIZIO = {"claude": "claude", "gemini": "gemini", "gemini2": "gemini"}
FRASE_TETTO = "Per oggi ho finito le domande all'intelligenza artificiale."
ALIAS = ("casa-auto", "casa-claude", "casa-gemini")
FRASE_GUASTO = ("In questo momento non riesco a raggiungere l'intelligenza "
                "artificiale. Riprova tra poco.")
FIRMA_FINTA = "skip_thought_signature_validator"

CORPO_MAX = 256 * 1024           # richiesta in arrivo
RISPOSTA_MAX = 4 * 1024 * 1024   # risposta del fornitore
CONNESSIONI_MAX = 16
PAUSA_BREVE = 120                # 429, 5xx, rete, tempo scaduto
PAUSA_LUNGA = 3600               # crediti finiti, 401, 402, 403, 404
PAUSA_GIORNO = 86400             # dopo 3 errori di credito o di chiave di fila
SOGLIA_PREZZO_ALTO = 100000      # token di ingresso oltre i quali vale il prezzo alto
GIORNI_TENUTI = 400              # storico per giorno: solo numeri
INVIO_OGNI_S = 300               # resoconto a Home Assistant
INVIO_MINIMO_S = 5


def _num(nome, predefinito):
    try:
        return float(os.environ.get(nome, "") or predefinito)
    except ValueError:
        return float(predefinito)


class Conf:
    def __init__(self):
        e = os.environ
        self.gettone = e.get("GETTONE", "")
        claude_attivo = e.get("CLAUDE_ATTIVO", "1").strip() != "0"
        self.chiave = {"claude": e.get("CHIAVE_CLAUDE", "") if claude_attivo else "",
                       "gemini": e.get("CHIAVE_GEMINI", ""),
                       "gemini2": e.get("CHIAVE_GEMINI", "")}
        self.modello = {"claude": e.get("MODELLO_CLAUDE", "claude-haiku-5-5"),
                        "gemini": e.get("MODELLO_GEMINI", "gemini-3.8-flash"),
                        "gemini2": e.get("MODELLO_GEMINI2", "gemini-3.8-flash")}
        ordine = [x.strip() for x in e.get("ORDINE", "claude,gemini").split(",")]
        self.ordine = [x for x in ordine if x in FORNITORI] or ["claude", "gemini"]
        g_in, g_out = _num("PREZZO_GEMINI_IN", 1.50), _num("PREZZO_GEMINI_OUT", 7.50)
        self.prezzo = {
            "claude": (_num("PREZZO_CLAUDE_IN", 0.10), _num("PREZZO_CLAUDE_OUT", 0.50)),
            "gemini": (g_in, g_out),
            "gemini2": (_num("PREZZO_GEMINI2_IN", g_in), _num("PREZZO_GEMINI2_OUT", g_out)),
        }
        # Valori predefiniti di esempio: prezzi, tetti e crediti veri si mettono nel .env.
        # Haiku 5.5: oltre 100.000 token di ingresso tutta la richiesta costa di più.
        self.prezzo_alto = {"claude": (_num("PREZZO_CLAUDE_IN_ALTO", 0.50),
                                       _num("PREZZO_CLAUDE_OUT_ALTO", 2.50))}
        self.tetto = {"claude": _num("TETTO_GIORNO_CLAUDE_USD", 1),
                      "gemini": _num("TETTO_GIORNO_GEMINI_USD", 1)}
        self.tetto_mese = {"claude": _num("TETTO_MESE_CLAUDE_USD", 0),     # 0 = nessun tetto
                           "gemini": _num("TETTO_MESE_GEMINI_USD", 0)}
        self.giorno_rinnovo = {"claude": int(_num("GIORNO_RINNOVO_CLAUDE", 1)),
                               "gemini": int(_num("GIORNO_RINNOVO_GEMINI", 1))}
        self.credito_claude = _num("CREDITO_CLAUDE_USD", 10)
        self.credito_gemini_chf = _num("CREDITO_GEMINI_CHF", 10)
        # Google accredita una quota a ogni ciclo e il credito non usato resta: il saldo
        # CREDITO_GEMINI_CHF vale alla data CREDITO_GEMINI_AL, poi si sommano gli accrediti.
        self.accredito_gemini_chf = _num("ACCREDITO_GEMINI_CHF", 0)
        try:
            self.credito_gemini_al = datetime.date.fromisoformat(e.get("CREDITO_GEMINI_AL", "").strip())
        except ValueError:
            self.credito_gemini_al = None
        self.cambio = _num("CAMBIO_USD_CHF", 0.80)
        self.max_token = int(_num("MAX_TOKEN", 4096))
        # Meno ragionamento su Gemini: si paga come uscita. Vuoto = non aggiungere il campo.
        self.ragionamento_gemini = e.get("RAGIONAMENTO_GEMINI", "low").strip()
        self.tempo_primo = _num("TEMPO_PRIMO_S", 20)
        self.tempo_totale = _num("TEMPO_TOTALE_S", 90)
        self.al_minuto = int(_num("RICHIESTE_AL_MINUTO", 30))
        self.webhook = e.get("WEBHOOK_AVVISI", "")
        self.webhook_resoconto = e.get("WEBHOOK_RESOCONTO", "")
        self.dati = e.get("CARTELLA_DATI", "/dati")
        self.porta = int(_num("PORTA", 8080))
        self.ascolto = e.get("ASCOLTO", "0.0.0.0")


CONF = Conf()
_blocco = threading.RLock()
_posti = threading.BoundedSemaphore(CONNESSIONI_MAX)
_arrivi = collections.deque()
_ctx_tls = ssl.create_default_context()


def adesso():
    return time.time()


def oggi():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Zurich")).date()
    except Exception:
        return datetime.datetime.now().date()


def registra(**campi):
    """Una riga per richiesta: ora, fornitore, modello, codice, ms, token. Mai contenuti."""
    ora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sys.stdout.write(ora + " " + " ".join("%s=%s" % kv for kv in campi.items()) + "\n")
    sys.stdout.flush()


def inizio_ciclo(giorno, g):
    """Ultimo giorno di rinnovo (dal 1 al 28) non successivo alla data."""
    g = max(1, min(28, g))
    if giorno.day >= g:
        return giorno.replace(day=g)
    m = giorno.month - 1 or 12
    a = giorno.year - (1 if giorno.month == 1 else 0)
    return datetime.date(a, m, g)


# ---------------------------------------------------------------- contatori

class Contatori:
    def __init__(self, cartella):
        self.file = os.path.join(cartella, "contatori.json")
        self.prec = self.file + ".prec"
        self.rotti = False
        self.non_salvati = False
        self.d = {"giorni": {}, "totali": {}, "avvisi": {}, "chiamate": {}}
        self._carica()

    def _leggi(self, percorso):
        with open(percorso, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict) or not isinstance(d.get("giorni"), dict):
            raise ValueError("forma")
        d.setdefault("totali", {})
        d.setdefault("avvisi", {})
        if not isinstance(d.get("chiamate"), dict):
            # File di una versione precedente: le chiamate già contate restano, niente di inventato.
            ch = {}
            for g in d["giorni"].values():
                for f, v in (g.items() if isinstance(g, dict) else ()):
                    if f in SERVIZIO and isinstance(v, dict):
                        ch[SERVIZIO[f]] = ch.get(SERVIZIO[f], 0) + int(v.get("richieste", 0))
            d["chiamate"] = ch
        return d

    def _carica(self):
        if not os.path.exists(self.file) and not os.path.exists(self.prec):
            return
        for p in (self.file, self.prec):
            try:
                self.d = self._leggi(p)
                return
            except Exception:
                continue
        # Né il file né la copia precedente si leggono: non si riparte da zero in silenzio.
        self.rotti = True

    def _salva(self):
        if self.rotti:
            return
        try:
            tmp = self.file + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.d, f, ensure_ascii=False, separators=(",", ":"))
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(self.file):
                os.replace(self.file, self.prec)
            os.replace(tmp, self.file)
            self.non_salvati = False
        except OSError as err:
            registra(evento="contatori_non_salvati", tipo=type(err).__name__)
            if not self.non_salvati:
                self.non_salvati = True
                avvisa("IA di casa", "L'instradatore non riesce a salvare i conteggi di spesa. "
                       "Va controllato sul server.", alta=True)

    def _voce(self, forn):
        g = self.d["giorni"].setdefault(oggi().isoformat(), {})
        return g.setdefault(forn, {"richieste": 0, "domande": 0, "errori": 0, "token_in": 0,
                                   "token_out": 0, "usd": 0.0})

    def somma(self, forn, t_in, t_out, errore=False, domanda=False):
        with _blocco:
            v = self._voce(forn)
            v["richieste"] += 1
            if domanda:
                v["domande"] = v.get("domande", 0) + 1
            if errore:
                v["errori"] += 1
            v["token_in"] += int(t_in)
            v["token_out"] += int(t_out)
            p_in, p_out = CONF.prezzo[forn]
            if t_in > SOGLIA_PREZZO_ALTO and forn in CONF.prezzo_alto:
                p_in, p_out = CONF.prezzo_alto[forn]
            usd = t_in * p_in / 1e6 + t_out * p_out / 1e6
            v["usd"] = round(v["usd"] + usd, 6)
            tot = self.d["totali"]
            serv = SERVIZIO[forn]
            tot[serv] = round(tot.get(serv, 0.0) + usd, 6)
            self.d["chiamate"][serv] = self.d["chiamate"].get(serv, 0) + 1
            vecchi = sorted(self.d["giorni"])[:-GIORNI_TENUTI]
            for k in vecchi:
                del self.d["giorni"][k]
            self._salva()
        INVIO.sveglia()

    def usd_oggi(self, serv):
        """Spesa di oggi del servizio (per Google somma gemini e gemini2)."""
        return self._usd_da(oggi().isoformat(), serv)

    def usd_mese(self, serv):
        return self._usd_da(oggi().isoformat()[:8] + "01", serv)

    def _usd_da(self, dal, serv):
        with _blocco:
            return sum(v.get(f, {}).get("usd", 0.0)
                       for k, v in self.d["giorni"].items() if k >= dal
                       for f in FORNITORI if SERVIZIO[f] == serv)

    def al_tetto(self, serv):
        if self.usd_oggi(serv) >= CONF.tetto[serv]:
            return "tetto_di_oggi"
        if CONF.tetto_mese[serv] > 0 and self.usd_mese(serv) >= CONF.tetto_mese[serv]:
            return "tetto_del_mese"
        return ""

    def usd_ciclo_claude(self):
        return self.usd_ciclo("claude")

    def usd_ciclo(self, serv):
        """Spesa del servizio dal giorno di rinnovo, e data di inizio del ciclo."""
        inizio = inizio_ciclo(oggi(), CONF.giorno_rinnovo[serv])
        with _blocco:
            return sum(v.get(f, {}).get("usd", 0.0)
                       for k, v in self.d["giorni"].items() if k >= inizio.isoformat()
                       for f in FORNITORI if SERVIZIO[f] == serv), inizio

    def conta_oggi(self, serv, campo):
        with _blocco:
            g = self.d["giorni"].get(oggi().isoformat(), {})
            return sum(int(g.get(f, {}).get(campo, 0)) for f in FORNITORI if SERVIZIO[f] == serv)

    def ultimi_giorni(self, n=30):
        with _blocco:
            return json.loads(json.dumps({k: self.d["giorni"][k] for k in sorted(self.d["giorni"])[-n:]}))

    def chf_gemini_rimasti(self):
        accrediti = 0
        if CONF.accredito_gemini_chf > 0 and CONF.credito_gemini_al:
            g = CONF.giorno_rinnovo["gemini"]
            a, b = inizio_ciclo(CONF.credito_gemini_al, g), inizio_ciclo(oggi(), g)
            accrediti = max(0, (b.year - a.year) * 12 + b.month - a.month)
        with _blocco:
            return (CONF.credito_gemini_chf + accrediti * CONF.accredito_gemini_chf
                    - self.d["totali"].get("gemini", 0.0) * CONF.cambio)

    def gia_avvisato(self, chiave, valore):
        """Vero se l'avviso con questa chiave è già partito per questo valore (giorno, ciclo)."""
        with _blocco:
            if self.d["avvisi"].get(chiave) == valore:
                return True
            self.d["avvisi"][chiave] = valore
            self._salva()
            return False

    def oggi_pubblico(self):
        with _blocco:
            return json.loads(json.dumps(self.d["giorni"].get(oggi().isoformat(), {})))


CONT = None


# ---------------------------------------------------------------- resoconto

def fornitore_attivo():
    """Il servizio che risponderebbe adesso: claude, gemini o nessuno."""
    for f in CONF.ordine:
        if (CONF.chiave[f] and not CONT.rotti and not CONT.al_tetto(SERVIZIO[f])
                and not STATO.in_pausa(f)):
            return SERVIZIO[f]
    return "nessuno"


def valori_resoconto():
    """I numeri che vanno a Home Assistant. Solo numeri e il nome del fornitore attivo."""
    v = {}
    for s in ("claude", "gemini"):
        ciclo, _ = CONT.usd_ciclo(s)
        v["oggi_" + s] = round(CONT.usd_oggi(s), 4)
        v["mese_" + s] = round(ciclo, 4)
        v["chiamate_oggi_" + s] = CONT.conta_oggi(s, "richieste")
        with _blocco:
            v["cumulata_" + s] = round(CONT.d["totali"].get(s, 0.0), 4)
            v["chiamate_cumulate_" + s] = int(CONT.d["chiamate"].get(s, 0))
    v["oggi_totale"] = round(v["oggi_claude"] + v["oggi_gemini"], 4)
    v["domande_oggi"] = CONT.conta_oggi("claude", "domande") + CONT.conta_oggi("gemini", "domande")
    v["credito_claude"] = round(CONF.credito_claude - v["mese_claude"], 2)
    v["credito_gemini"] = round(CONT.chf_gemini_rimasti() / CONF.cambio, 2) if CONF.cambio > 0 else 0.0
    v["attivo"] = fornitore_attivo()
    return v


class Invio:
    """Manda il resoconto al webhook di HA ogni 5 minuti e poco dopo ogni chiamata.
    Lavora in un filo a parte: non tocca mai il tempo di risposta delle domande."""
    def __init__(self):
        self.sveglio = threading.Event()
        self.ultimo = {"ora": None, "esito": "mai"}

    def sveglia(self):
        self.sveglio.set()

    def manda(self):
        if not CONF.webhook_resoconto or CONT is None or CONT.rotti:
            return
        try:
            dati = json.dumps(valori_resoconto()).encode()
            u = urllib.parse.urlsplit(CONF.webhook_resoconto)
            classe = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
            c = classe(u.hostname, u.port, timeout=5)
            c.request("POST", u.path, body=dati, headers={"Content-Type": "application/json"})
            r = c.getresponse()          # i reindirizzamenti non vengono seguiti
            r.read(1024)
            c.close()
            esito = r.status
        except Exception as err:
            esito = type(err).__name__
        if esito != self.ultimo["esito"]:          # una riga solo quando l'esito cambia
            registra(evento="resoconto", esito=esito)
        self.ultimo = {"ora": datetime.datetime.now().isoformat(timespec="seconds"), "esito": esito}

    def gira(self):
        while True:
            self.manda()
            time.sleep(INVIO_MINIMO_S)
            self.sveglio.clear()
            self.sveglio.wait(INVIO_OGNI_S)

    def avvia(self):
        if CONF.webhook_resoconto:
            threading.Thread(target=self.gira, daemon=True).start()


INVIO = Invio()


# ------------------------------------------------------------------- stato

class Stato:
    def __init__(self):
        self.pausa_fino = {f: 0.0 for f in FORNITORI}
        self.ultimo_errore = {f: None for f in FORNITORI}
        self.ultimo_ok = {f: None for f in FORNITORI}
        self.di_fila = {f: 0 for f in FORNITORI}     # errori di credito o chiave consecutivi
        self.attivo = None            # chi ha risposto l'ultima volta con casa-auto
        self.ultimo_avviso_cambio = 0.0

    def in_pausa(self, forn):
        return adesso() < self.pausa_fino[forn]

    def errore(self, forn, tipo, codice, durata):
        with _blocco:
            self.pausa_fino[forn] = adesso() + durata
            self.ultimo_errore[forn] = {"tipo": tipo, "codice": codice,
                                        "ora": datetime.datetime.now().isoformat(timespec="seconds")}

    def ok(self, forn):
        with _blocco:
            self.di_fila[forn] = 0
            self.ultimo_ok[forn] = datetime.datetime.now().isoformat(timespec="seconds")


STATO = Stato()


# ------------------------------------------------------------------ avvisi

def avvisa(titolo, messaggio, alta=False):
    """Avviso sul telefono tramite il webhook di HA. Testi scritti qui, mai dal fornitore."""
    if not CONF.webhook:
        return
    dati = json.dumps({"titolo": titolo[:60], "messaggio": messaggio[:240],
                       "alta": bool(alta)}).encode()

    def manda():
        try:
            u = urllib.parse.urlsplit(CONF.webhook)
            classe = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
            c = classe(u.hostname, u.port, timeout=5)
            c.request("POST", u.path, body=dati, headers={"Content-Type": "application/json"})
            r = c.getresponse()
            r.read(1024)
            c.close()
            registra(evento="avviso", codice=r.status)
        except Exception as err:
            registra(evento="avviso_fallito", tipo=type(err).__name__)

    threading.Thread(target=manda, daemon=True).start()


def avviso_cambio(nuovo):
    """Passaggio alla riserva e ritorno: al massimo un avviso all'ora."""
    principale = CONF.ordine[0]
    with _blocco:
        prima = STATO.attivo
        STATO.attivo = nuovo
        if prima is None or prima == nuovo:
            return
        if adesso() - STATO.ultimo_avviso_cambio < 3600:
            return
        STATO.ultimo_avviso_cambio = adesso()
    if nuovo == principale:
        avvisa("IA di casa", "Tornata al fornitore principale (%s)." % principale)
    else:
        e = STATO.ultimo_errore.get(principale) or {}
        avvisa("IA di casa", "Passata alla riserva (%s). Motivo sul principale: %s."
               % (nuovo, e.get("tipo", "sconosciuto")), alta=True)


def controlla_soglie(forn):
    g = oggi().isoformat()
    forn = SERVIZIO[forn]
    quale = CONT.al_tetto(forn)
    if quale == "tetto_di_oggi" and not CONT.gia_avvisato("tetto_" + forn, g):
        avvisa("IA di casa", "Tetto di spesa di oggi raggiunto per %s (%.2f dollari). "
               "Fino a domani non viene usato." % (forn, CONF.tetto[forn]), alta=True)
    if quale == "tetto_del_mese" and not CONT.gia_avvisato("tetto_mese_" + forn, g[:7]):
        avvisa("IA di casa", "Tetto di spesa del mese raggiunto per %s (%.2f dollari). "
               "Fino al mese prossimo non viene usato." % (forn, CONF.tetto_mese[forn]), alta=True)
    if forn == "claude":
        spesa, inizio = CONT.usd_ciclo_claude()
        if spesa >= 0.8 * CONF.credito_claude and not CONT.gia_avvisato("claude_80", inizio.isoformat()):
            avvisa("IA di casa", "Claude: usato circa l'80 per cento del credito del ciclo "
                   "(stima: %.2f su %.0f dollari)." % (spesa, CONF.credito_claude), alta=True)
    if forn == "gemini":
        rimasti = CONT.chf_gemini_rimasti()
        if rimasti < 5 and not CONT.gia_avvisato("gemini_5chf", "si"):
            avvisa("IA di casa", "Gemini: credito stimato sotto i 5 franchi (circa %.2f)." % rimasti,
                   alta=True)


# ------------------------------------------------------ adattamento richiesta

def adatta(corpo, forn, flusso):
    """Copia della richiesta adattata al fornitore. Messaggi e funzioni restano come sono,
    tranne le firme di ragionamento di Gemini (tolte per Claude, messe finte dove mancano)."""
    c = dict(corpo)
    c["model"] = CONF.modello[forn]           # il modello vero viene solo dal .env
    c.pop("max_completion_tokens", None)
    c.pop("n", None)                          # sempre una sola risposta
    c["max_tokens"] = CONF.max_token          # minimo e massimo insieme
    if flusso:
        c["stream"] = True
        c["stream_options"] = {"include_usage": True}
    else:
        c.pop("stream", None)
        c.pop("stream_options", None)
    if SERVIZIO[forn] == "gemini" and CONF.ragionamento_gemini:
        c["reasoning_effort"] = CONF.ragionamento_gemini
    if forn == "claude":
        for k in ("temperature", "top_p", "user"):
            c.pop(k, None)
        if c.get("tool_choice") not in (None, "auto", "none"):
            c["tool_choice"] = "auto"
        if c.get("function_call") not in (None, "auto", "none"):
            c["function_call"] = "auto"
    msgs = corpo.get("messages")
    if isinstance(msgs, list):
        nuovi = []
        for m in msgs:
            tc = m.get("tool_calls") if isinstance(m, dict) else None
            if isinstance(tc, list) and tc:
                m = dict(m)
                lista = []
                for i, t in enumerate(tc):
                    if isinstance(t, dict):
                        t = dict(t)
                        if forn == "claude":
                            t.pop("extra_content", None)
                        elif i == 0:
                            g = (t.get("extra_content") or {}).get("google") or {}
                            if not g.get("thought_signature"):
                                t["extra_content"] = {"google": {"thought_signature": FIRMA_FINTA}}
                    lista.append(t)
                m["tool_calls"] = lista
            nuovi.append(m)
        c["messages"] = nuovi
    return c


# ----------------------------------------------------------- chiamata esterna

class Esito:
    """Risultato di un tentativo verso un fornitore."""
    def __init__(self, tipo, codice=0, corpo=b"", conn=None, risp=None):
        self.tipo = tipo        # ok | riserva_breve | riserva_lunga | rifiuto
        self.codice = codice
        self.corpo = corpo
        self.conn = conn
        self.risp = risp
        self.motivo = ""

    def chiudi(self):
        for cosa in (self.risp, self.conn):
            try:
                cosa.close()
            except Exception:
                pass


def _connessione(forn):
    u = urllib.parse.urlsplit(URL[SERVIZIO[forn]])
    if u.scheme == "https":
        return http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=CONF.tempo_primo,
                                           context=_ctx_tls), u.path
    if u.hostname == "127.0.0.1":      # solo per le prove in locale con fornitori finti
        return http.client.HTTPConnection(u.hostname, u.port, timeout=CONF.tempo_primo), u.path
    raise ValueError("destinazione non ammessa")


def classifica(codice, testo):
    if codice == 200:
        return "ok", "ok"
    if codice == 400 and b"credit balance is too low" in testo.lower():
        return "riserva_lunga", "crediti_finiti"
    if codice in (401, 403):
        return "riserva_lunga", "chiave_rifiutata"
    if codice == 400 and any(x in testo.lower() for x in (
            b"api_key_invalid", b"valid api key", b"api key not valid", b"api key expired")):
        # Google risponde 400, non 401, a una chiave sbagliata o scaduta
        return "riserva_lunga", "chiave_rifiutata"
    if codice == 402:
        return "riserva_lunga", "crediti_finiti"
    if codice == 404:
        return "riserva_lunga", "modello_non_trovato"
    if codice == 429:
        return "riserva_breve", "troppe_richieste"
    if codice >= 500:
        return "riserva_breve", "errore_del_fornitore"
    return "rifiuto", "richiesta_rifiutata"


def chiama(forn, dati):
    """Manda la richiesta e torna appena arrivano le intestazioni (entro tempo_primo)."""
    try:
        conn, percorso = _connessione(forn)
        conn.request("POST", percorso, body=dati, headers={
            "Authorization": "Bearer " + CONF.chiave[forn],   # mai la chiave nell'indirizzo
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "instradatore-casa/" + VERSIONE,
        })
        risp = conn.getresponse()
    except (OSError, http.client.HTTPException) as err:
        e = Esito("riserva_breve")
        e.motivo = "tempo_scaduto" if isinstance(err, TimeoutError) else "rete"
        return e
    if risp.status != 200:
        try:
            testo = risp.read(65536)
        except (OSError, http.client.HTTPException):
            testo = b""
        conn.close()
        tipo, motivo = classifica(risp.status, testo)
        e = Esito(tipo, risp.status)
        e.motivo = motivo
        return e
    e = Esito("ok", 200, conn=conn, risp=risp)
    return e


def leggi_tutto(e, scadenza):
    """Legge la risposta intera rispettando il tempo massimo totale."""
    pezzi, tot = [], 0
    while True:
        if adesso() > scadenza:      # ogni lettura aspetta al massimo tempo_primo
            raise TimeoutError()
        p = e.risp.read1(65536)
        if not p:
            break
        tot += len(p)
        if tot > RISPOSTA_MAX:
            raise ValueError("risposta troppo grande")
        pezzi.append(p)
    return b"".join(pezzi)


def eventi(e, scadenza):
    """Eventi del flusso (righe fino alla riga vuota), con i tempi massimi."""
    righe = []
    while True:
        if adesso() > scadenza:      # ogni lettura aspetta al massimo tempo_primo
            raise TimeoutError()
        riga = e.risp.readline(RISPOSTA_MAX)
        if not riga:
            if righe:
                yield righe
            return
        if riga in (b"\n", b"\r\n"):
            if righe:
                yield righe
                righe = []
        else:
            righe.append(riga)


def token_da_uso(u):
    """Token di ingresso e di uscita da usage. Google conta il ragionamento solo nel totale:
    l'uscita pagata è il totale meno l'ingresso, quando è più grande di completion_tokens."""
    t_in, t_out = u.get("prompt_tokens"), u.get("completion_tokens")
    if not isinstance(t_in, int) or isinstance(t_in, bool):
        return None, None
    if not isinstance(t_out, int) or isinstance(t_out, bool):
        t_out = 0
    tot = u.get("total_tokens")
    if isinstance(tot, int) and not isinstance(tot, bool) and tot - t_in > t_out:
        t_out = tot - t_in
    return t_in, t_out


def stima(n_caratteri):
    return max(1, n_caratteri // 3)


# ------------------------------------------------------------------- server

class Gestore(BaseHTTPRequestHandler):
    server_version = "instradatore"
    sys_version = ""
    timeout = 30

    def log_message(self, *a):          # niente registro automatico
        pass

    # --- risposte
    def _json(self, codice, oggetto, extra=None):
        dati = json.dumps(oggetto, ensure_ascii=False).encode()
        self.send_response(codice)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dati)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(dati)

    def _errore(self, codice, tipo, messaggio):
        self._json(codice, {"error": {"message": messaggio, "type": tipo, "code": codice}})

    def _autorizzato(self):
        a = self.headers.get("Authorization", "")
        dato = a[7:].strip().encode() if a[:7].lower() == "bearer " else b""
        atteso = CONF.gettone.encode()
        return bool(atteso) and hmac.compare_digest(dato, atteso)

    def handle(self):
        if not _posti.acquire(blocking=False):
            try:
                self.connection.close()
            except OSError:
                pass
            return
        try:
            super().handle()
        except Exception as err:        # mai tracce con il contenuto della richiesta
            riga = err.__traceback__
            while riga.tb_next:
                riga = riga.tb_next
            registra(evento="errore_interno", tipo=type(err).__name__, riga=riga.tb_lineno)
        finally:
            _posti.release()

    # --- GET
    def do_GET(self):
        percorso = self.path.split("?")[0]
        if percorso == "/salute":
            return self._salute()
        if percorso == "/v1/models":
            if not self._autorizzato():
                return self._errore(401, "non_autorizzato", "Gettone mancante o sbagliato.")
            ora = int(adesso())
            return self._json(200, {"object": "list", "data": [
                {"id": a, "object": "model", "created": ora, "owned_by": "casa"} for a in ALIAS]})
        if percorso == "/resoconto":
            if not self._autorizzato():
                return self._errore(401, "non_autorizzato", "Gettone mancante o sbagliato.")
            if CONT.rotti:
                return self._errore(503, "contatori_illeggibili", "Contatori non leggibili.")
            return self._json(200, {
                "versione": VERSIONE, "giorno": oggi().isoformat(), "valori": valori_resoconto(),
                "ciclo_dal": {s: CONT.usd_ciclo(s)[1].isoformat() for s in ("claude", "gemini")},
                "ultimi_giorni": CONT.ultimi_giorni(30),
                "invio_a_casa": dict(INVIO.ultimo, attivo=bool(CONF.webhook_resoconto))})
        self._errore(404, "non_trovato", "Indirizzo sconosciuto.")

    def _salute(self):
        forn = {}
        utilizzabili = 0
        for f in FORNITORI:
            if f not in CONF.ordine and f == "gemini2":
                continue
            if not CONF.chiave[f]:
                s = "senza_chiave"
            elif CONT.rotti:
                s = "contatori_illeggibili"
            elif CONT.al_tetto(SERVIZIO[f]):
                s = CONT.al_tetto(SERVIZIO[f])
            elif STATO.in_pausa(f):
                s = "in_pausa"
            else:
                s = "ok"
                utilizzabili += 1
            forn[f] = {"stato": s, "modello": CONF.modello[f],
                       "pausa_ancora_s": max(0, int(STATO.pausa_fino[f] - adesso())),
                       "ultimo_errore": STATO.ultimo_errore[f],
                       "ultima_risposta": STATO.ultimo_ok[f]}
        spesa, inizio = CONT.usd_ciclo_claude()
        self._json(200 if utilizzabili else 503, {
            "ok": bool(utilizzabili), "versione": VERSIONE, "ordine": CONF.ordine,
            "in_uso": STATO.attivo, "fornitori": forn, "oggi": CONT.oggi_pubblico(),
            "contatori_salvati": not CONT.non_salvati,
            "mese_usd": {"claude": round(CONT.usd_mese("claude"), 4),
                         "gemini": round(CONT.usd_mese("gemini"), 4)},
            "giorno": oggi().isoformat(),
            "stime": {"claude_usd_ciclo": round(spesa, 4), "ciclo_dal": inizio.isoformat(),
                      "gemini_chf_rimasti": round(CONT.chf_gemini_rimasti(), 2)},
        })

    # --- POST
    def do_POST(self):
        if self.path.split("?")[0] != "/v1/chat/completions":
            return self._errore(404, "non_trovato", "Indirizzo sconosciuto.")
        if not self._autorizzato():
            registra(evento="rifiutata", codice=401)
            return self._errore(401, "non_autorizzato", "Gettone mancante o sbagliato.")
        try:
            lung = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self._errore(411, "lunghezza_mancante", "Serve Content-Length.")
        if lung <= 0 or lung > CORPO_MAX:
            return self._errore(413, "troppo_grande", "Richiesta vuota o troppo grande.")
        grezzo = self.rfile.read(lung)
        try:
            corpo = json.loads(grezzo)
        except ValueError:
            corpo = None
        if (not isinstance(corpo, dict) or not isinstance(corpo.get("messages"), list)
                or not corpo["messages"]):
            return self._errore(400, "richiesta_non_valida", "Corpo JSON non valido.")
        alias = corpo.get("model")
        if alias not in ALIAS:
            alias = "casa-auto"     # qualunque altro nome vale come scelta automatica
        with _blocco:
            ora = adesso()
            while _arrivi and ora - _arrivi[0] > 60:
                _arrivi.popleft()
            if len(_arrivi) >= CONF.al_minuto:
                registra(evento="rifiutata", codice=429)
                return self._errore(429, "troppe_richieste", "Troppe richieste in un minuto.")
            _arrivi.append(ora)
        ultimo = corpo["messages"][-1]
        self._domanda = isinstance(ultimo, dict) and ultimo.get("role") == "user"
        flusso = bool(corpo.get("stream"))
        vuole_uso = bool((corpo.get("stream_options") or {}).get("include_usage"))
        ordine = list(CONF.ordine) if alias == "casa-auto" else [alias[5:]]
        self._solo_tetti = True
        for forn in ordine:
            if self._prova(forn, corpo, alias, flusso, vuole_uso, len(grezzo)):
                return
        registra(evento="nessun_fornitore", alias=alias)
        self._cortesia(alias, flusso, FRASE_TETTO if self._solo_tetti else FRASE_GUASTO)

    def _prova(self, forn, corpo, alias, flusso, vuole_uso, n_car_in):
        """Vero se al chiamante è già stata data una risposta (buona o di errore)."""
        if not CONF.chiave[forn]:
            return False
        if CONT.al_tetto(SERVIZIO[forn]) and not CONT.rotti:   # tetto controllato prima di inviare
            controlla_soglie(forn)
            return False
        self._solo_tetti = False
        if CONT.rotti or STATO.in_pausa(forn):
            return False
        t0 = adesso()
        scadenza = t0 + CONF.tempo_totale
        dati = json.dumps(adatta(corpo, forn, flusso), ensure_ascii=False).encode()
        e = chiama(forn, dati)
        ms = lambda: int((adesso() - t0) * 1000)
        if e.tipo == "rifiuto":
            # Errore della richiesta (per esempio 400): niente riserva, niente testo del fornitore.
            self._somma(forn, 0, 0, errore=True)
            registra(fornitore=forn, modello=CONF.modello[forn], codice=e.codice, ms=ms(),
                     token_in=0, token_out=0)
            self._errore(e.codice if 400 <= e.codice < 500 else 502, "errore_del_fornitore",
                         "Il fornitore ha rifiutato la richiesta (codice %d)." % e.codice)
            return True
        if e.tipo != "ok":
            # Senza risposta il fornitore può avere fatturato lo stesso: l'ingresso si stima.
            return self._fallito(forn, e.motivo, e.codice,
                                 PAUSA_LUNGA if e.tipo == "riserva_lunga" else PAUSA_BREVE, ms(),
                                 0 if e.codice else stima(n_car_in))
        intest = {"X-Instradatore-Fornitore": forn}
        if not flusso:
            try:
                testo = leggi_tutto(e, scadenza)
                risposta = json.loads(testo)
                if not isinstance(risposta, dict) or not risposta.get("choices"):
                    raise ValueError("forma")
            except (OSError, ValueError, http.client.HTTPException) as err:
                e.chiudi()
                motivo = "tempo_scaduto" if isinstance(err, TimeoutError) else "risposta_non_valida"
                return self._fallito(forn, motivo, 0, PAUSA_BREVE, ms(), stima(n_car_in))
            e.chiudi()
            uso = risposta.get("usage") or {}
            t_in, t_out = token_da_uso(uso)
            if t_in is None:
                t_in, t_out = stima(n_car_in), stima(len(testo))
            self._riuscito(forn, alias, t_in, t_out, ms())
            risposta["model"] = alias
            self._json(200, risposta, intest)
            return True
        # Flusso: si aspetta il primo pezzo prima di impegnarsi con il chiamante.
        gen = eventi(e, scadenza)
        try:
            primo = next(gen, None)
        except (OSError, ValueError, http.client.HTTPException) as err:
            e.chiudi()
            motivo = "tempo_scaduto" if isinstance(err, TimeoutError) else "rete"
            return self._fallito(forn, motivo, 0, PAUSA_BREVE, ms(), stima(n_car_in))
        if primo is None:
            e.chiudi()
            return self._fallito(forn, "risposta_vuota", 0, PAUSA_BREVE, ms(), stima(n_car_in))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        for k, v in intest.items():
            self.send_header(k, v)
        self.end_headers()
        t_in = t_out = None
        n_car_out = 0
        intero = True
        chiuso_da_chi_chiama = False
        try:
            ev = primo
            while ev is not None:
                tieni = True
                for riga in ev:
                    if riga.startswith(b"data:") and b"[DONE]" not in riga:
                        n_car_out += len(riga)
                        if b'"usage"' in riga:
                            try:
                                d = json.loads(riga[5:])
                            except ValueError:
                                d = {}
                            u = d.get("usage") if isinstance(d, dict) else None
                            if isinstance(u, dict) and token_da_uso(u)[0] is not None:
                                t_in, t_out = token_da_uso(u)
                                if not vuole_uso and not d.get("choices"):
                                    tieni = False   # pezzo con il solo conteggio, non richiesto
                if tieni:
                    try:
                        self.wfile.write(b"".join(ev) + b"\n")
                        self.wfile.flush()
                    except OSError:
                        chiuso_da_chi_chiama = True
                        break
                ev = next(gen, None)
        except (OSError, ValueError, http.client.HTTPException):
            intero = False       # dopo il primo pezzo non si passa più alla riserva
        e.chiudi()
        if t_in is None:
            t_in, t_out = stima(n_car_in), stima(n_car_out)
        if chiuso_da_chi_chiama:
            # Ha chiuso chi chiama: il fornitore non ha colpa, niente pausa.
            self._somma(forn, t_in, t_out)
            registra(fornitore=forn, modello=CONF.modello[forn], codice="chiuso_da_chi_chiama",
                     ms=ms(), token_in=t_in, token_out=t_out)
            controlla_soglie(forn)
        elif intero:
            self._riuscito(forn, alias, t_in, t_out, ms())
        else:
            self._somma(forn, t_in, t_out, errore=True)
            STATO.errore(forn, "flusso_interrotto", 0, PAUSA_BREVE)
            registra(fornitore=forn, modello=CONF.modello[forn], codice="interrotto", ms=ms(),
                     token_in=t_in, token_out=t_out)
            controlla_soglie(forn)
        return True

    def _somma(self, forn, t_in, t_out, errore=False):
        """Conta la chiamata; la domanda (ultimo messaggio dell'utente) si conta una volta sola."""
        domanda, self._domanda = getattr(self, "_domanda", False), False
        CONT.somma(forn, t_in, t_out, errore=errore, domanda=domanda)

    def _riuscito(self, forn, alias, t_in, t_out, ms):
        self._somma(forn, t_in, t_out)
        with _blocco:
            CONT.d["avvisi"].pop("fermo_a_lungo_" + forn, None)
        STATO.ok(forn)
        registra(fornitore=forn, modello=CONF.modello[forn], codice=200, ms=ms,
                 token_in=t_in, token_out=t_out)
        if alias == "casa-auto":
            avviso_cambio(forn)
        controlla_soglie(forn)

    def _fallito(self, forn, motivo, codice, durata, ms, t_in=0):
        self._somma(forn, t_in, 0, errore=True)
        lungo = False
        if durata == PAUSA_LUNGA:
            with _blocco:
                STATO.di_fila[forn] += 1
                lungo = STATO.di_fila[forn] >= 3
            if lungo:
                durata = PAUSA_GIORNO     # crediti finiti o chiave spenta: un tentativo al giorno
        STATO.errore(forn, motivo, codice, durata)
        registra(fornitore=forn, modello=CONF.modello[forn], codice=codice or motivo, ms=ms,
                 token_in=t_in, token_out=0, pausa_s=durata)
        if lungo:
            if not CONT.gia_avvisato("fermo_a_lungo_" + forn, motivo):
                avvisa("IA di casa", "%s resta fermo: %s. Riprovo una volta al giorno, senza altri avvisi."
                       % (forn.capitalize(), motivo.replace("_", " ")), alta=True)
        elif durata == PAUSA_LUNGA and not CONT.gia_avvisato(
                "fermo_" + forn, oggi().isoformat() + motivo):
            avvisa("IA di casa", "%s fermo per un'ora: %s (codice %s)."
                   % (forn.capitalize(), motivo.replace("_", " "), codice or "nessuno"), alta=True)
        return False

    def _cortesia(self, alias, flusso, FRASE_GUASTO=FRASE_GUASTO):
        ora = int(adesso())
        ident = "chatcmpl-instradatore-%d" % ora
        intest = {"X-Instradatore-Fornitore": "nessuno"}
        if not flusso:
            return self._json(200, {
                "id": ident, "object": "chat.completion", "created": ora, "model": alias,
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": FRASE_GUASTO}}],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}}, intest)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        for k, v in intest.items():
            self.send_header(k, v)
        self.end_headers()
        base = {"id": ident, "object": "chat.completion.chunk", "created": ora, "model": alias}
        for scelta in ({"index": 0, "delta": {"role": "assistant", "content": FRASE_GUASTO},
                        "finish_reason": None},
                       {"index": 0, "delta": {}, "finish_reason": "stop"}):
            pezzo = dict(base, choices=[scelta])
            self.wfile.write(b"data: " + json.dumps(pezzo, ensure_ascii=False).encode() + b"\n\n")
        self.wfile.write(b"data: [DONE]\n\n")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32


def avvia():
    global CONT
    CONT = Contatori(CONF.dati)
    if len(CONF.gettone) < 32:
        registra(evento="gettone_mancante_o_corto")
        sys.exit(2)
    if CONT.rotti:
        registra(evento="contatori_illeggibili")
        avvisa("IA di casa", "Instradatore fermo: il file dei contatori di spesa non si legge. "
               "Va controllato sul server.", alta=True)
    registra(evento="avvio", versione=VERSIONE, ordine=",".join(CONF.ordine),
             claude=CONF.modello["claude"], gemini=CONF.modello["gemini"],
             chiave_claude="si" if CONF.chiave["claude"] else "no",
             chiave_gemini="si" if CONF.chiave["gemini"] else "no",
             gemini2=CONF.modello["gemini2"] if "gemini2" in CONF.ordine else "no",
             avvisi="si" if CONF.webhook else "no",
             resoconto="si" if CONF.webhook_resoconto else "no")
    INVIO.avvia()
    return Server((CONF.ascolto, CONF.porta), Gestore)


if __name__ == "__main__":
    avvia().serve_forever()
