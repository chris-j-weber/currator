"""Neue und fehlende Episoden von Fernsehserien: vergleicht die Serienordner (Dateien mit SxxEyy) mit TVmaze.
TVmaze ist eine freie, plattformunabhängige Seriendatenbank (Netflix, HBO, Sender …), kein Schlüssel nötig.
Läuft täglich von allein und auf Knopfdruck. Liest nur, lädt nichts herunter."""
import os, re, json, time, unicodedata, datetime, threading, urllib.request, urllib.parse, urllib.error

import config as C

FILE = os.path.join(C.DATA_DIR, "serien.json")
VIDEO = (".mp4", ".mkv", ".avi", ".m4v", ".mov", ".wmv", ".ts", ".mpg", ".mpeg", ".webm")
NEU_TAGE = 90
API = "https://api.tvmaze.com"
_lock = threading.Lock()
EP = re.compile(r"S(\d{1,2})((?:[\s._-]*E\d{1,3})+)", re.I)


def load():
    try:
        with open(FILE, encoding="utf-8") as fh: d = json.load(fh)
    except (OSError, ValueError):
        d = {}
    d.setdefault("stand", ""); d.setdefault("serien", []); d.setdefault("zuordnung", {}); d.setdefault("ruhend", [])
    return d


def _save(d):
    with _lock:
        tmp = FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, FILE)


def _get(url):
    for versuch in range(4):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": "Currator"})
            with urllib.request.urlopen(rq, timeout=25) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code == 429 and versuch < 3: time.sleep(6); continue      # Anfragelimit: kurz warten
            raise


def serien_lokal():
    """Serienordner: <Bibliothek>/<Gruppe>/<Serie>/… mit allen vorhandenen (Staffel, Episode)."""
    lib, out = C.CATEGORIES["serien"]["lib"], []
    skip = lambda n: n.startswith((".", "@", "#", "$"))
    for g in sorted(os.scandir(lib), key=lambda e: e.name.lower()):
        if not g.is_dir() or skip(g.name): continue
        for s in sorted(os.scandir(g.path), key=lambda e: e.name.lower()):
            if not s.is_dir() or skip(s.name): continue
            eps = set()
            for dp, dn, fn in os.walk(s.path):
                dn[:] = [d for d in dn if not skip(d)]
                for f in fn:
                    if not f.lower().endswith(VIDEO): continue
                    m = EP.search(f)
                    if m:
                        for e in re.findall(r"E(\d{1,3})", m.group(2), re.I): eps.add((int(m.group(1)), int(e)))
                        continue
                    m = re.search(r"(?<![\dx])(\d{1,2})x(\d{2,3})(?!\d)", f)                   # Schreibweise 1x02
                    if m and not re.search(r"\d{3,4}x\d{3,4}", f): eps.add((int(m.group(1)), int(m.group(2))))
            if eps: out.append({"name": s.name, "gruppe": g.name, "pfad": s.path, "eps": eps})
    return out


def suchen(name):
    """Kandidaten in TVmaze für die Zuordnung von Hand."""
    r = _get(API + "/search/shows?" + urllib.parse.urlencode({"q": name})) or []
    return [_kurz(x["show"]) for x in r[:8]]


def _kurz(s):
    ch = s.get("webChannel") or s.get("network") or {}
    return {"id": s["id"], "name": s["name"], "jahr": (s.get("premiered") or "")[:4], "status": s.get("status", ""),
            "sender": ch.get("name", ""), "bild": (s.get("image") or {}).get("medium", ""), "url": s.get("url", "")}


def _key(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    s = re.sub(r"\b(the|and|der|die|das|und)\b", " ", s.replace("&", " "))
    return re.sub(r"[^a-z0-9]+", "", s)


def _varianten(name):
    """Suchbegriffe für einen Ordnernamen: (Begriff, gekürzt?). Gekürzte Begriffe ergeben nie eine sichere Zuordnung."""
    m = re.search(r"\(?((?:19|20)\d{2})\b[^)]*\)?\s*$", name)
    jahr = m.group(1) if m else ""
    rein = re.sub(r"\s*(\(.*\)|(?:19|20)\d{2}|Serie|S\d{1,2})\s*$", "", name).strip() or name
    out = [(rein, False)]
    teile = [t.strip() for t in re.split(r"\s+[-–]\s+", rein) if t.strip()]
    if len(teile) > 1:
        out.append((" ".join(teile), False))
        out += [(t, True) for t in (teile[-1], teile[0]) if len(t) > 3]
    return jahr, out


def finden(name):
    """Beste Übereinstimmung. Sicher nur: gleicher voller Name (ohne Jahr, Artikel, Akzente) und eindeutig.
    Alles andere wird mit 'unsicher' markiert und in der Oberfläche erst nach Bestätigung ausgewertet."""
    jahr, varianten = _varianten(name)
    for i, (q, kurz) in enumerate(varianten):
        if i: time.sleep(0.6)
        r = _get(API + "/search/shows?" + urllib.parse.urlencode({"q": q})) or []
        if not r: continue
        shows = [x["show"] for x in r]
        gleich = [s for s in shows if _key(s["name"]) == _key(q)]
        passt = [s for s in gleich if (s.get("premiered") or "")[:4] == jahr] if jahr else gleich
        if passt:
            sicher = not kurz and (jahr or len(gleich) == 1)                      # mehrere gleichnamige ohne Jahr: nicht raten
            return _kurz(passt[0]) if sicher else dict(_kurz(passt[0]), unsicher=True)
        if gleich: return dict(_kurz(gleich[0]), unsicher=True)                  # Name gleich, Jahr anders
        if kurz: continue
        mitjahr = [s for s in shows if jahr and (s.get("premiered") or "")[:4] == jahr]
        if len(mitjahr) == 1: return dict(_kurz(mitjahr[0]), unsicher=True)
        if not jahr and (len(r) == 1 or r[0]["score"] - r[1]["score"] >= 0.15): return dict(_kurz(shows[0]), unsicher=True)
        vorn = [s for s in shows if s["name"].lower().startswith(q.lower() + ":")]
        if len(vorn) == 1 or (vorn and vorn[0] is shows[0]): return dict(_kurz(vorn[0]), unsicher=True)
    return None


REGEL = 2                                # Stand der Zuordnungsregeln; ältere automatische Zuordnungen werden neu gesucht


def _alte_zuordnungen(d):
    """Einmalig nach einer Regeländerung: von Hand gesetzte Zuordnungen bleiben, automatische werden neu gesucht.
    Frühere Einträge tragen kein Kennzeichen; als von Hand gilt, was sicher war und anders heißt als der Ordner."""
    if d.get("regel") == REGEL: return
    for pfad, q in list(d["zuordnung"].items()):
        if q.get("hand"): continue
        _, var = _varianten(os.path.basename(pfad.rstrip("/\\")))
        namen = {_key(v) for v, _ in var}
        if not q.get("unsicher") and _key(q.get("name", "")) not in namen: q["hand"] = True
        else: del d["zuordnung"][pfad]                    # auch gleichnamige: es kann mehrere Serien dieses Namens geben
    d["regel"] = REGEL


def vergleichen(lokal, katalog, heute, grenze):
    """Lokale (Staffel, Episode) gegen die Episoden des Katalogs. Zählt die Bibliothek anders als der Katalog
    (z. B. Jahreszahlen als Staffeln, andere Staffelgrenzen), lassen sich ältere Lücken nicht einzeln bestimmen:
    dann nur neue und angekündigte Episoden und ein Hinweis mit beiden Gesamtzahlen."""
    kat = [x for x in katalog if x.get("season") and x.get("number")]
    nummern = {(x["season"], x["number"]) for x in kat}
    lok = {x for x in lokal if x[0] > 0}
    fremd = lok - nummern
    abweichend = bool(lok) and len(fremd) > max(2, len(lok) * 0.1)
    out = {"angekuendigt": [], "neu": [], "fehlt": [], "abweichend": None}
    for x in kat:
        st, nr, tag = x["season"], x["number"], x.get("airdate") or ""
        if (st, nr) in lok: continue
        ep = {"staffel": st, "nr": nr, "titel": x.get("name", ""), "datum": tag}
        if not tag or tag > heute: out["angekuendigt"].append(ep)
        elif tag >= grenze: out["neu"].append(ep)
        elif not abweichend: out["fehlt"].append(ep)
    if abweichend:
        out["abweichend"] = {"lokal": len(lok), "katalog": sum(1 for x in kat if (x.get("airdate") or "9") <= heute)}
    return out


def pruefen(log=print, stop=lambda: False):
    d = load(); _alte_zuordnungen(d); zu = d["zuordnung"]
    heute = datetime.date.today().isoformat()
    grenze = (datetime.date.today() - datetime.timedelta(days=NEU_TAGE)).isoformat()
    serien = []
    for s in serien_lokal():
        if stop(): break
        e = {"name": s["name"], "gruppe": s["gruppe"], "pfad": s["pfad"], "anzahl": len(s["eps"]), "staffeln": sorted({a for a, _ in s["eps"]}),
             "quelle": None, "fehler": "", "angekuendigt": [], "neu": [], "fehlt": [], "abweichend": None}
        try:
            q = zu.get(s["pfad"]) or finden(s["name"])
            time.sleep(0.6)
            if not q:
                e["fehler"] = "in der Seriendatenbank nicht gefunden – bitte von Hand zuordnen"
            else:
                e["quelle"] = q; zu[s["pfad"]] = q
                e.update(vergleichen(s["eps"], _get(f"{API}/shows/{int(q['id'])}/episodes") or [], heute, grenze))
                time.sleep(0.6)
            if e["angekuendigt"] or e["neu"] or e["fehler"]:
                log(f"{s['name']}: {len(e['angekuendigt'])} angekündigt, {len(e['neu'])} neu, {len(e['fehlt'])} fehlen" + (f" ({e['fehler']})" if e["fehler"] else ""))
        except Exception as x:
            e["fehler"] = f"Abfrage fehlgeschlagen: {x}"; log(f"{s['name']}: {e['fehler']}")
        serien.append(e)
    if stop() and len(serien) < len(d["serien"]):                                # abgebrochen: alten Stand behalten
        _save(d); log("Abgebrochen – der bisherige Stand bleibt."); return {"serien": len(serien)}
    d.update(stand=datetime.datetime.now().isoformat(timespec="seconds"), serien=serien)
    _save(d)
    log(f"Fertig: {len(serien)} Serien geprüft.")
    return {"serien": len(serien)}


def zuordnen(pfad, tvmaze_id):
    """Zuordnung von Hand; wirkt bei der nächsten Suche."""
    s = _get(f"{API}/shows/{int(tvmaze_id)}")
    if not s: raise ValueError("Serie in der Datenbank nicht gefunden")
    d = load(); q = dict(_kurz(s), hand=True); d["zuordnung"][pfad] = q      # von Hand = sicher
    for e in d["serien"]:                                                     # Bestätigung derselben Serie wirkt sofort
        if e["pfad"] == pfad and e.get("quelle") and e["quelle"].get("id") == q["id"]: e["quelle"] = q
    _save(d)
    return q


def ruhen(pfad, an):
    """Serie nicht mehr beobachten (z. B. abweichende Zählung) bzw. wieder beobachten."""
    d = load(); r = set(d["ruhend"])
    (r.add if an else r.discard)(pfad)
    d["ruhend"] = sorted(r); _save(d)


def start_auto(starter):
    if (C.env("AUTO_CHECK") or C.env("FOLGEN_AUTO", "1")) == "0": return

    def loop():
        time.sleep(90)
        while True:
            try:
                stand = load().get("stand")
                alt = not stand or (datetime.datetime.now() - datetime.datetime.fromisoformat(stand)).total_seconds() > 24 * 3600
                if alt and os.path.isdir(C.CATEGORIES["serien"]["lib"]): starter()
            except Exception:
                pass
            time.sleep(3600)
    threading.Thread(target=loop, daemon=True).start()
