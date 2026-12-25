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


def finden(name):
    """Beste Übereinstimmung. Sicher: gleicher Name (ohne Jahr, Artikel, Akzente). Sonst der eindeutig beste Treffer der Suche
    (die auch deutsche Titel kennt) – dann mit 'unsicher' markiert, damit man die Zuordnung prüfen kann."""
    m = re.search(r"\(?((?:19|20)\d{2})\b[^)]*\)?\s*$", name)
    jahr = m.group(1) if m else ""
    rein = re.sub(r"\s*(\(.*\)|(?:19|20)\d{2}|Serie|S\d{1,2})\s*$", "", name).strip()
    varianten = [rein] + ([re.split(r"\s+[-–]\s+", rein)[0]] if re.search(r"\s[-–]\s", rein) else [])
    for i, q in enumerate(varianten):
        r = _get(API + "/search/shows?" + urllib.parse.urlencode({"q": q})) or []
        if i: time.sleep(0.6)
        if not r: continue
        shows = [x["show"] for x in r]
        gleich = [s for s in shows if _key(s["name"]) == _key(q)]
        passt = [s for s in gleich if (s.get("premiered") or "")[:4] == jahr] if jahr else gleich
        if passt: return _kurz(passt[0])
        if gleich: return dict(_kurz(gleich[0]), unsicher=True)                  # Name gleich, Jahr anders
        mitjahr = [s for s in shows if jahr and (s.get("premiered") or "")[:4] == jahr]
        if len(mitjahr) == 1: return dict(_kurz(mitjahr[0]), unsicher=True)
        if not jahr and (len(r) == 1 or r[0]["score"] - r[1]["score"] >= 0.15): return dict(_kurz(shows[0]), unsicher=True)
        vorn = [s for s in shows if s["name"].lower().startswith(q.lower() + ":")]
        if len(vorn) == 1 or (vorn and vorn[0] is shows[0]): return dict(_kurz(vorn[0]), unsicher=True)
    return None


def pruefen(log=print, stop=lambda: False):
    d = load(); zu = d["zuordnung"]
    heute = datetime.date.today().isoformat()
    grenze = (datetime.date.today() - datetime.timedelta(days=NEU_TAGE)).isoformat()
    serien = []
    for s in serien_lokal():
        if stop(): break
        e = {"name": s["name"], "gruppe": s["gruppe"], "pfad": s["pfad"], "anzahl": len(s["eps"]), "staffeln": sorted({a for a, _ in s["eps"]}),
             "quelle": None, "fehler": "", "angekuendigt": [], "neu": [], "fehlt": []}
        try:
            q = zu.get(s["pfad"]) or finden(s["name"])
            time.sleep(0.6)
            if not q:
                e["fehler"] = "in der Seriendatenbank nicht gefunden – bitte von Hand zuordnen"
            else:
                e["quelle"] = q; zu[s["pfad"]] = q
                for x in _get(f"{API}/shows/{int(q['id'])}/episodes") or []:
                    st, nr, tag = x.get("season"), x.get("number"), x.get("airdate") or ""
                    if not st or not nr or (st, nr) in s["eps"]: continue
                    ep = {"staffel": st, "nr": nr, "titel": x.get("name", ""), "datum": tag}
                    if not tag or tag > heute:
                        e["angekuendigt"].append(ep)
                    else:
                        e["neu" if tag >= grenze else "fehlt"].append(ep)
                time.sleep(0.6)
            if e["angekuendigt"] or e["neu"] or e["fehler"]:
                log(f"{s['name']}: {len(e['angekuendigt'])} angekündigt, {len(e['neu'])} neu, {len(e['fehlt'])} fehlen" + (f" ({e['fehler']})" if e["fehler"] else ""))
        except Exception as x:
            e["fehler"] = f"Abfrage fehlgeschlagen: {x}"; log(f"{s['name']}: {e['fehler']}")
        serien.append(e)
    d.update(stand=datetime.datetime.now().isoformat(timespec="seconds"), serien=serien)
    _save(d)
    log(f"Fertig: {len(serien)} Serien geprüft.")
    return {"serien": len(serien)}


def zuordnen(pfad, tvmaze_id):
    """Zuordnung von Hand; wirkt bei der nächsten Suche."""
    s = _get(f"{API}/shows/{int(tvmaze_id)}")
    if not s: raise ValueError("Serie in der Datenbank nicht gefunden")
    d = load(); d["zuordnung"][pfad] = _kurz(s); _save(d)      # von Hand = sicher
    return d["zuordnung"][pfad]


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
