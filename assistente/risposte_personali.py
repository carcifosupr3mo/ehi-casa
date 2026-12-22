# calendario, liste, memoria e briefing rispondono qui in casa e parlano con Piper
CAL_MIO = os.environ.get("CALENDARIO_MIO", "calendar.principale")
FRASE_PRIVATA = ("Calendario, liste, promemoria e memoria restano in casa e capisco solo frasi semplici. Prova con: che impegni ho domani, "
                 "aggiungi latte alla spesa, leggi le cose da fare, ricordami domani alle 18 di chiamare.")
_risposte_private = []
_RE_LISTA = r"(?:(?:lista|elenco)(?:\s+(?:della|delle|dei|di|per|la|le))*(?:\s+(?:spesa|cose\s+da\s+fare|cose\s+da\s+stampare|da\s+fare|da\s+stampare|stampe))?|spesa|cose\s+da\s+fare|cose\s+da\s+stampare)"
_RE_A_LISTA = r"(?:a|al|alla|alle|nella|nelle|nel|sulla|in|dalla|dalle|dal|da|della|delle)\s+(?:mia\s+|mie\s+)?"
_RE_PRIVATO = (r"\b(calendario|agenda|promemoria|lista della spesa|cose da fare|cose da stampare|(?:miei|mie|mio) (?:impegn\w*|appuntament\w*|list\w*|ricord\w*)"
               r"|(?:alla|nella|dalla) spesa|(?:alla|nella|dalla|la) (?:mia )?lista$)")


def _segna_privata(r):
    k = re.sub(r"\W+", "", pulisci(r or "").lower())
    if k:
        _risposte_private.append(k)
        del _risposte_private[:-30]
    return r


def _e_privata(testo):
    k = re.sub(r"\W+", "", pulisci(testo or "").lower())
    return bool(k) and any(k in p or p in k for p in _risposte_private)


def _nome_lista(t):
    t = _senza_accenti(t)
    return "da_stampare" if "stamp" in t else "cose_da_fare" if "da fare" in t else "spesa"


def _periodo(low):
    """(primo giorno, numero di giorni) dalla frase; senza indicazioni i prossimi 7 giorni."""
    oggi = adesso().date()
    if "dopodomani" in low:
        return oggi + timedelta(days=2), 1
    if "domani" in low:
        return oggi + timedelta(days=1), 1
    if re.search(r"\b(oggi|stasera|stamattina|pomeriggio|adesso)\b", low):
        return oggi, 1
    if re.search(r"\b(weekend|week end|fine settimana)\b", low):
        return oggi + timedelta(days=(5 - oggi.weekday()) % 7 if oggi.weekday() < 6 else 0), 2 if oggi.weekday() < 6 else 1
    for i, g in enumerate(("lunedi", "martedi", "mercoledi", "giovedi", "venerdi", "sabato", "domenica")):
        if re.search(r"\b%s\b" % g, low):
            return oggi + timedelta(days=(i - oggi.weekday()) % 7), 1
    if "settimana prossima" in low or "prossima settimana" in low:
        return oggi + timedelta(days=7 - oggi.weekday()), 7
    m = re.search(r"\b(?:(\d{1,2}) (?:di )?)?(%s)\b" % "|".join(_senza_accenti(x) for x in MESI), low)
    if m:
        mese = MESI.index(m.group(2)) + 1
        anno = oggi.year + (mese < oggi.month)
        if m.group(1):
            try:
                return date(anno, mese, int(m.group(1))), 1
            except ValueError:
                pass
        primo = max(oggi, date(anno, mese, 1))
        return primo, (date(anno + mese // 12, mese % 12 + 1, 1) - primo).days
    m = re.search(r"\b(\d{1,2}) giorni\b", low)
    if m:
        return oggi, max(1, min(31, int(m.group(1))))
    return oggi, 31 if re.search(r"\bmese\b|^(?:a che ora|quando) (?:ho|abbiamo)\b|\bprossimo (impegno|appuntamento)\b", low) else 7


def calendario_testo(low, cerca=""):
    primo, n = _periodo(low)
    ini = datetime.combine(primo, datetime.min.time())
    fin = ini + timedelta(days=n)
    f = "%Y-%m-%dT%H:%M:%SZ"
    q = "start=%s&end=%s" % ((ini - timedelta(hours=offset_zurigo(ini))).strftime(f), (fin - timedelta(hours=offset_zurigo(fin))).strftime(f))
    oggi, eventi = adesso().date(), []
    for e in ha_request("/api/calendars/%s?%s" % (CAL_MIO, q), timeout=10):
        st, nome = e.get("start", {}), _frase(e.get("summary", ""), 80)
        if "dateTime" in st:
            dt = datetime.fromisoformat(st["dateTime"].replace("Z", "+00:00"))
            if dt.tzinfo is not None:
                dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
                dt += timedelta(hours=offset_zurigo(dt))
            eventi.append((dt, "alle %s %s" % (ora_parlata(dt), nome)))
        else:
            eventi.append((max(datetime.fromisoformat(st["date"]), ini), "tutto il giorno %s" % nome))
    eventi.sort()
    if cerca:
        parole = [p[:5] for p in re.findall(r"\w{4,}", cerca)] or [cerca]
        eventi = [x for x in eventi if all(p in _senza_accenti(x[1]) for p in parole)][:3]
        if not eventi:
            return "Nel calendario non trovo %s." % cerca
    if re.search(r"\bprossimo (impegno|appuntamento)\b", low):
        eventi = [x for x in eventi if x[0] >= adesso() or x[1].startswith("tutto")][:1]
    nomi = {oggi: "oggi", oggi + timedelta(days=1): "domani"}
    if not eventi:
        return "Non hai impegni %s." % (nomi.get(primo, data_parlata(primo)) if n == 1 else "in quei giorni")
    giorni = []
    for dt, t in eventi[:12]:
        g = nomi.get(dt.date(), data_parlata(dt.date()))
        if not giorni or giorni[-1][0] != g:
            giorni.append((g, []))
        giorni[-1][1].append(t)
    r = ". ".join("%s hai: %s" % (g.capitalize(), "; ".join(v)) for g, v in giorni)
    return r + (". E altri %d." % (len(eventi) - 12) if len(eventi) > 12 else ".")


def _liste_frase(t):
    """Risposta alle frasi sulle liste, None se non e' una frase sulle liste."""
    t = re.sub(r"[\s.!?]+$", "", t)
    low = _senza_accenti(t)
    art = r"^(?:(?:il|lo|la|i|gli|le|un|uno|una|del|dello|della|dei|degli|delle)\s+|(?:l|dell|un)'\s*)(?=\w{2})"
    for verbi, az in ((r"aggiungi(?:mi)?|metti(?:mi)?|scrivi(?:mi)?|segna(?:mi)?|inserisci", "aggiungi"),
                      (r"togli|rimuovi|cancella|elimina|leva|depenna", "rimuovi"), (r"completa|spunta", "completa")):
        m = re.match(r"^(?:%s)\s+(.+?)\s+%s(%s)$" % (verbi, _RE_A_LISTA, _RE_LISTA), t, re.I)
        item, dest = (m.group(1), m.group(2)) if m else ("", "")
        if not m:
            m = re.match(r"^(?:%s)\s+%s(%s)\s*[:,]?\s+(.+)$" % (verbi, _RE_A_LISTA, _RE_LISTA), t, re.I)
            item, dest = (m.group(2), m.group(1)) if m else ("", "")
        if not m:
            continue
        lista = _nome_lista(dest)
        voci = re.split(r"\s*,\s*|\s+e\s+", item) if lista == "spesa" else [item]
        voci = [v for v in (re.sub(art, "", x.strip(), flags=re.I) if lista == "spesa" else x.strip() for x in voci) if v]
        return " ".join(lista_azione(az, lista, v) for v in voci[:10])
    m = re.match(r"^(?:compra|dobbiamo comprare|devo comprare|bisogna comprare|aggiungi)\s+(.+)$", t, re.I)
    if m and (not low.startswith("aggiungi") or len(low.split()) <= 6 and not re.search(r"\b(a|al|alla|alle|allo|ai|nel|nella|minut[oi]|secondi|timer)\b", low)):
        voci = [re.sub(art, "", v.strip(), flags=re.I) for v in re.split(r"\s*,\s*|\s+e\s+", m.group(1))]
        return " ".join(lista_azione("aggiungi", "spesa", v) for v in voci[:10] if v)
    m = re.match(r"^segna\s+(?:come\s+)?(?:fatt[oaie]|completat[oaie])\s+(.+)$", t, re.I) or re.match(r"^segna\s+(.+?)\s+come\s+(?:fatt|completat)[oaie]\b.*$", t, re.I)
    if m:
        return lista_azione("completa", "cose_da_fare", m.group(1))
    if re.search(r"\b(svuota|ripulisci|pulisci)\b.*\b%s$" % _RE_LISTA, low):
        return lista_azione("svuota", _nome_lista(low))
    m = re.search(r"\b(?:cosa|che cosa) (?:devo|dobbiamo|ho da) (comprare|stampare|fare)$", low)
    if m:
        return lista_azione("leggi", {"comprare": "spesa", "stampare": "da_stampare", "fare": "cose_da_fare"}[m.group(1)])
    if re.search(r"^(?:mi )?(?:leggi|leggimi|dimmi|mostrami|cosa|che cosa|che|com'e|qual e|quali|c'e|hai|ho|la|le)\b.*\b(?:lista|elenco|(?:nella|della|la) spesa|cose da (?:fare|stampare))$", low) \
            or re.search(r"^%s$" % _RE_LISTA, low) and low != "spesa":
        return lista_azione("leggi", _nome_lista(low))
    return None


def _privato(text):
    """Frasi personali: si risponde qui, mai con l'IA esterna. None = non e' una frase personale."""
    t = text.strip()
    low = re.sub(r"[\s.!?]+$", "", _senza_accenti(t).replace("\u2019", "'"))
    if len(low) < 70 and re.search(r"\b(buongiorno|buon giorno|briefing|buonasera.*(giornata|riassunto))\b", low):
        return briefing()
    if re.match(r"^(ricordami|avvisami)\b", low):
        return crea_promemoria(t)
    m = re.match(r"^(?:mi\s+(?:ricordi|ricorderesti|puoi\s+ricordare)|(?:puoi|potresti)\s+ricordarmi|devi\s+ricordarmi)\s+(.+)$", t, re.I)
    if m:
        return crea_promemoria("ricordami " + m.group(1))
    m = re.match(r"^(?:metti|mettimi|crea|creami|aggiungi|imposta|fissa|fammi)\s+(?:un\s+)?promemoria\s+(?:per\s+|di\s+)?(.+)$", t, re.I) or re.match(r"^promemoria\s+(.+)$", t, re.I)
    if m:
        return crea_promemoria("ricordami " + m.group(1))
    if re.search(r"^(che|quali|leggi|leggimi|dimmi|ho|ci sono|i miei)\b.*\bpromemoria\b", low):
        p = prossimi_promemoria(5)
        return "I prossimi promemoria: " + "; ".join("%s %s" % (x["testo"], quando_parlato(x["quando"]) or "") for x in p) + "." if p else "Non hai promemoria."
    if re.match(r"^(ricordati|ricorda|segnati|memorizza|tieni a mente)\b", low):
        return salva_memoria(t)
    if re.match(r"^(dimentica|cancella dalla memoria|elimina dalla memoria)\b", low):
        return dimentica_memoria(t)
    if re.search(r"\b(dove (ho|l'ho|abbiamo|hai)\s+(messo|messa|lasciato|lasciata|riposto|riposta|mess[oa])|cosa ti avevo detto|ti avevo detto|ricordi (dove|che|cosa))\b", low):
        return cerca_memoria(t)
    r = _liste_frase(t.replace("\u2019", "'"))
    if r is not None:
        return r
    giorno = r"(?:oggi|domani|dopodomani|stasera|lunedi|martedi|mercoledi|giovedi|venerdi|sabato|domenica|questa settimana|la settimana prossima|la prossima settimana|nel weekend|questo weekend|questo mese)"
    m = re.match(r"^(?:a che ora|quando) (?:ho|abbiamo|e|c'e) (?:il |lo |la |l'|i |gli |le |un |una )?(?:mio |mia )?(dentista|medico|dottore|visita|riunione|parrucchiere|esame|verifica|appuntamento|impegno)?(.*)$", low)
    if m and (m.group(1) or re.match(r"^(?:a che ora|quando) (?:ho|abbiamo)\b", low)):
        cosa = re.sub(r"\b%s\b" % giorno, "", (m.group(1) or "") + m.group(2)).strip()
        try:
            return calendario_testo(low, "" if cosa in ("appuntamento", "impegno") else cosa)
        except Exception:  # noqa: BLE001
            return "Non riesco a leggere il calendario in questo momento."
    evt = re.match(r"^(?:cosa|che cosa|che) (?:ho|abbiamo) %s$" % giorno, low) or re.match(r"^(?:che|quali) eventi (?:ci sono|ho|abbiamo) %s$" % giorno, low)
    cal = re.search(r"\b(calendario|agenda)\b", low)
    imp = re.search(r"\b(impegn[oi]|appuntament[oi])\b", low) and re.search(
        r"\b(ho|abbiamo|hai|mio|miei|oggi|domani|dopodomani|settimana|weekend|prossim[oiae]|lunedi|martedi|mercoledi|giovedi|venerdi|sabato|domenica|leggi|leggimi|dimmi|ci sono|c'e)\b", low)
    pro = re.search(r"\b(?:cosa|che cosa|che) (?:ho|c'e|abbiamo) in programma\b|\bcosa (?:devo|dobbiamo) fare (?:oggi|domani|dopodomani|stasera|questa settimana|nel weekend)\b", low)
    if cal or imp or pro or evt:
        if re.search(r"\b(aggiungi|metti|crea|sposta|cancella|elimina|togli|segna|fissa|inserisci|modifica|rinvia)\b", low):
            return "Il calendario lo posso solo leggere. Per un avviso dimmi: ricordami domani alle 18 di."
        try:
            return calendario_testo(low)
        except Exception:  # noqa: BLE001
            return "Non riesco a leggere il calendario in questo momento."
    if re.search(_RE_PRIVATO, low):
        return FRASE_PRIVATA
    return None


def funzioni_extra(text):
    """Intercetta le frasi per le funzioni locali. None = passa a Home Assistant / IA."""
    r = _privato(text)
    return _segna_privata(r) if r is not None else _funzioni_pubbliche(text)


