"""Plex-Anbindung: Kopplung per Code (plex.tv/link), laufende Wiedergaben, Bilder.
Der Zugang (Token) liegt nur in DATA_DIR/plex.json und wird nie an die Oberfläche gegeben."""
import os, json, time, uuid, threading, urllib.request, urllib.parse, urllib.error

import config as C

FILE = os.path.join(C.DATA_DIR, "plex.json")
PLEX_TV = "https://plex.tv/api/v2"
_lock = threading.Lock()
_cache = {"t": 0, "data": None}                     # laufende Wiedergaben kurz merken (mehrere Fenster, Sperre beim Einpflegen)


class PlexError(Exception):
    pass


def load():
    try:
        with open(FILE, encoding="utf-8") as fh: d = json.load(fh)
    except (OSError, ValueError):
        d = {}
    if not d.get("client_id"):
        d["client_id"] = uuid.uuid4().hex; save(d)
    return d


def save(d):
    with _lock:
        tmp = FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, FILE)


def server_url(d=None):
    return ((d or load()).get("url") or C.env("PLEX_URL")).rstrip("/")


def _headers(d, token=None):
    hd = {"Accept": "application/json", "X-Plex-Product": "Currator", "X-Plex-Version": "1.0",
          "X-Plex-Device-Name": "Currator", "X-Plex-Client-Identifier": d["client_id"]}
    if token: hd["X-Plex-Token"] = token
    return hd


def _req(url, d, token=None, method="GET", timeout=8, raw=False):
    rq = urllib.request.Request(url, method=method, headers=_headers(d, token), data=b"" if method == "POST" else None)
    try:
        with urllib.request.urlopen(rq, timeout=timeout) as r:
            data = r.read()
            return (data, r.headers.get("content-type", "")) if raw else (json.loads(data) if data else {})
    except urllib.error.HTTPError as e:
        if e.code == 401: raise PlexError("Plex lehnt den Zugang ab (401). Bitte neu verbinden.")
        raise PlexError(f"Plex antwortet mit Fehler {e.code}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise PlexError(f"Plex nicht erreichbar: {getattr(e, 'reason', e)}")


# --------------------------------------------------------------------------- Kopplung
def status():
    d = load(); url = server_url(d)
    out = {"verbunden": bool(d.get("token")), "url": url, "konto": d.get("konto", ""), "server": "", "fehler": ""}
    if not url:
        out["fehler"] = "Keine Server-Adresse eingetragen."
    elif d.get("token"):
        try:
            out["server"] = _req(url + "/", d, d["token"], timeout=5).get("MediaContainer", {}).get("friendlyName", "")
        except PlexError as e:
            out["fehler"] = str(e)
    return out


def set_url(url):
    url = (url or "").strip().rstrip("/")
    if url and not url.lower().startswith(("http://", "https://")): url = "http://" + url
    d = load()
    try:
        _req(url + "/identity", d, timeout=5)
    except PlexError:
        raise PlexError(f"Unter {url} antwortet kein Plex-Server.")
    d["url"] = url; save(d)
    return url


def pin_new():
    """Neuen Code anfordern. Der Benutzer gibt ihn auf plex.tv/link ein."""
    d = load()
    r = _req(PLEX_TV + "/pins", d, method="POST", timeout=12)
    if not r.get("code"): raise PlexError("Plex hat keinen Code geliefert.")
    return {"id": r["id"], "code": r["code"], "gueltig": r.get("expiresIn", 900)}


def pin_check(pin_id):
    """True, sobald der Code auf plex.tv/link bestätigt wurde; der Zugang wird dann gespeichert."""
    d = load()
    r = _req(f"{PLEX_TV}/pins/{int(pin_id)}", d, timeout=12)
    token = r.get("authToken")
    if not token: return False
    d["token"] = token
    try:
        d["konto"] = _req(PLEX_TV + "/user", d, token, timeout=12).get("username", "")
    except PlexError:
        d["konto"] = ""
    save(d); _cache["t"] = 0
    return True


def disconnect():
    d = load(); d.pop("token", None); d.pop("konto", None); save(d); _cache["t"] = 0


# --------------------------------------------------------------------------- Wiedergaben
TYP = {"track": "Musik", "episode": "Serie", "movie": "Film", "clip": "Sonstiges"}


def local_path(plex_file):
    """Pfad aus Plex (Sicht des Plex-Servers) auf einen hier eingebundenen Ordner abbilden: (Kategorie, Pfad) oder (None, '')."""
    parts = [p for p in plex_file.replace("\\", "/").split("/") if p]
    low = [p.lower() for p in parts]
    for key, c in C.CATEGORIES.items():
        name = os.path.basename(os.path.normpath(c["lib"])).lower()
        if name in low:
            i = len(low) - 1 - low[::-1].index(name)
            return key, os.path.join(c["lib"], *parts[i + 1:])
    for key, c in C.CATEGORIES.items():                # Plex nennt den Ordner anders: über das Ende des Pfads suchen
        for i in range(1, max(1, len(parts) - 1)):
            p = os.path.join(c["lib"], *parts[i:])
            if os.path.exists(p): return key, p
    return None, ""


def _session(m):
    media = (m.get("Media") or [{}])[0]; part = (media.get("Part") or [{}])[0]
    player, user = m.get("Player") or {}, m.get("User") or {}
    datei = part.get("file", "")
    kat, lokal = local_path(datei) if datei else (None, "")
    typ = "Hörbuch" if kat == "hoerbuecher" else TYP.get(m.get("type"), "Sonstiges")
    if m.get("type") == "track":
        kopf, titel = " – ".join(x for x in (m.get("grandparentTitle"), m.get("parentTitle")) if x), m.get("title", "")
        nr = m.get("index")
    elif m.get("type") == "episode":
        kopf, titel = m.get("grandparentTitle", ""), m.get("title", "")
        nr = f"S{int(m.get('parentIndex') or 0):02d}E{int(m.get('index') or 0):02d}"
    else:
        kopf, titel, nr = m.get("title", ""), str(m.get("year") or ""), None
    return {"id": str(m.get("sessionKey") or m.get("ratingKey") or ""), "typ": typ, "kopf": kopf, "titel": titel, "nr": nr,
            "stelle": round((m.get("viewOffset") or 0) / 1000), "dauer": round((m.get("duration") or 0) / 1000),
            "status": {"playing": "läuft", "paused": "pausiert", "buffering": "lädt"}.get(player.get("state"), player.get("state") or ""),
            "geraet": " · ".join(x for x in (player.get("title"), player.get("product")) if x), "benutzer": user.get("title", ""),
            "bild": m.get("parentThumb") or m.get("grandparentThumb") or m.get("thumb") or "",
            "datei": datei, "ordner": os.path.dirname(lokal) if lokal else "", "bereich": m.get("librarySectionTitle", "")}


def sessions(max_age=3):
    """Laufende Wiedergaben aller Benutzer und Geräte des Servers."""
    if _cache["data"] is not None and time.time() - _cache["t"] < max_age: return _cache["data"]
    d = load()
    if not d.get("token"): raise PlexError("Plex ist nicht verbunden.")
    url = server_url(d)
    if not url: raise PlexError("Keine Server-Adresse eingetragen.")
    mc = _req(url + "/status/sessions", d, d["token"]).get("MediaContainer", {})
    data = [_session(m) for m in mc.get("Metadata") or []]
    _cache.update(t=time.time(), data=data)
    return data


def playing_in(folders):
    """Wiedergaben, deren Datei in einem der Ordner liegt. Ohne Verbindung oder bei Fehler: leere Liste (kein Hindernis)."""
    try:
        ss = sessions(max_age=0)
    except PlexError:
        return []
    norm = lambda p: os.path.normcase(os.path.normpath(p)).rstrip("\\/") + os.sep
    fs = [norm(f) for f in folders if f]
    return [s for s in ss if s["ordner"] and any(norm(s["ordner"]).startswith(f) for f in fs)]


def filme():
    """Alle Filme, die Plex kennt: Titel, Jahr, Datei, und ob Plex sie einem Eintrag seiner Datenbank zugeordnet hat."""
    d = load()
    if not d.get("token"): raise PlexError("Plex ist nicht verbunden.")
    url = server_url(d); out = []
    for sec in _req(url + "/library/sections", d, d["token"]).get("MediaContainer", {}).get("Directory") or []:
        if sec.get("type") != "movie": continue
        mc = _req(f"{url}/library/sections/{sec['key']}/all?type=1", d, d["token"], timeout=60).get("MediaContainer", {})
        for m in mc.get("Metadata") or []:
            for media in m.get("Media") or []:
                for part in media.get("Part") or []:
                    out.append({"titel": m.get("title", ""), "jahr": str(m.get("year") or ""), "datei": part.get("file", ""),
                                "erkannt": not str(m.get("guid", "")).startswith("local://"), "bereich": sec.get("title", ""),
                                "hoehe": media.get("height") or 0, "aufloesung": media.get("videoResolution", "")})
    return out


def image(thumb, px=320):
    """Vorschaubild aus Plex (nur Bibliotheksbilder)."""
    if not thumb.startswith("/library/") or ".." in thumb: raise PlexError("ungültiges Bild")
    d = load()
    if not d.get("token"): raise PlexError("Plex ist nicht verbunden.")
    q = urllib.parse.urlencode({"width": px, "height": px, "minSize": 1, "upscale": 1, "url": thumb})
    return _req(f"{server_url(d)}/photo/:/transcode?{q}", d, d["token"], raw=True)


# --------------------------------------------------------------------------- Bibliotheken, Verlauf, Auflösung
_mem = {}


def _cached(key, ttl, fn, neu=False):
    x = _mem.get(key)
    if x and not neu and time.time() - x[0] < ttl: return x[1]
    v = fn(); _mem[key] = (time.time(), v)
    return v


def _conn():
    d = load()
    if not d.get("token"): raise PlexError("Plex ist nicht verbunden.")
    url = server_url(d)
    if not url: raise PlexError("Keine Server-Adresse eingetragen.")
    return d, url


SEKTION = {"movie": "filme", "show": "serien", "artist": "musik"}


def bereiche():
    """Bibliotheken des Servers und die Kategorie, zu der ihr Ordner hier gehört (Hörbücher liegen in Plex als Musik-Bibliothek)."""
    def lesen():
        d, url = _conn(); out = []
        for s in _req(url + "/library/sections", d, d["token"]).get("MediaContainer", {}).get("Directory") or []:
            orte = [l.get("path", "") for l in s.get("Location") or []]
            kat = next((k for k in (local_path(o + "/x")[0] for o in orte) if k), None)
            typ = s.get("type", "")
            if typ == "artist":                       # weitere Hörbuch-Bibliotheken (z. B. für Kinder) am Namen erkennen
                hb = kat == "hoerbuecher" or any(w in s.get("title", "").lower() for w in ("hörb", "hoerb", "hörsp", "hoersp", "audiobook", "audio book"))
                kat = "hoerbuecher" if hb else "musik"
            else:
                kat = SEKTION.get(typ)
            out.append({"key": str(s.get("key")), "typ": typ, "titel": s.get("title", ""), "kat": kat})
        return out
    return _cached("bereiche", 300, lesen)


def _seiten(pfad, d, url, je=1000, hoechstens=60000):
    """Liste in Seiten holen, damit auch große Bibliotheken in eine Antwort passen."""
    start = 0
    while start < hoechstens:
        sep = "&" if "?" in pfad else "?"
        mc = _req(f"{url}{pfad}{sep}X-Plex-Container-Start={start}&X-Plex-Container-Size={je}", d, d["token"], timeout=90).get("MediaContainer", {})
        ms = mc.get("Metadata") or []
        yield from ms
        start += je
        if len(ms) < je: break


def verlauf(n=10):
    """Zuletzt Gespieltes je Kategorie. Hörbücher und Musik je Album zusammengefasst, Serien je Episode."""
    def lesen():
        d, url = _conn()
        try:
            konten = {str(a.get("id")): a.get("name", "") for a in _req(url + "/accounts", d, d["token"]).get("MediaContainer", {}).get("Account") or []}
        except PlexError:
            konten = {}
        out = {"hoerbuecher": [], "filme": [], "serien": [], "musik": []}
        for s in bereiche():
            if s["kat"] not in out: continue
            q = urllib.parse.urlencode({"sort": "viewedAt:desc", "librarySectionID": s["key"], "X-Plex-Container-Start": 0,
                                        "X-Plex-Container-Size": 600 if s["typ"] == "artist" else 120})
            mc = _req(f"{url}/status/sessions/history/all?{q}", d, d["token"], timeout=30).get("MediaContainer", {})
            gruppen = {}
            for m in mc.get("Metadata") or []:
                t = m.get("type")
                if t == "track":
                    gk = m.get("parentKey") or (m.get("grandparentTitle"), m.get("parentTitle"))
                    kopf = " – ".join(x for x in (m.get("grandparentTitle"), m.get("parentTitle")) if x)
                    titel, nr = m.get("title", ""), m.get("index")
                    bild = m.get("parentThumb") or m.get("thumb") or m.get("grandparentThumb") or ""
                elif t == "episode":
                    gk = m.get("ratingKey") or m.get("historyKey")
                    kopf, titel = m.get("grandparentTitle", ""), m.get("title", "")
                    nr = f"S{int(m.get('parentIndex') or 0):02d}E{int(m.get('index') or 0):02d}"
                    bild = m.get("grandparentThumb") or m.get("parentThumb") or m.get("thumb") or ""
                else:
                    gk = m.get("ratingKey") or m.get("historyKey")
                    kopf, titel, nr, bild = m.get("title", ""), str(m.get("year") or ""), None, m.get("thumb") or ""
                g = gruppen.get(gk)
                if g: g["anzahl"] += 1; continue
                if len(gruppen) >= n: continue
                typ = "Hörbuch" if s["kat"] == "hoerbuecher" else TYP.get(t, "Sonstiges")
                gruppen[gk] = {"typ": typ, "kopf": kopf, "titel": titel, "nr": nr, "bild": bild, "wann": int(m.get("viewedAt") or 0), "anzahl": 1,
                               "benutzer": konten.get(str(m.get("accountID")), ""), "key": str(m.get("ratingKey") or ""), "bereich": s["titel"]}
            if s["typ"] in ("movie", "show"):          # Angefangenes steht nicht im Verlauf: Plex trägt dort erst fast zu Ende Gesehenes ein
                q = urllib.parse.urlencode({"type": 1 if s["typ"] == "movie" else 4, "inProgress" if s["typ"] == "movie" else "episode.inProgress": 1,
                                            "sort": "lastViewedAt:desc", "X-Plex-Container-Start": 0, "X-Plex-Container-Size": n})
                try:
                    offen = _req(f"{url}/library/sections/{s['key']}/all?{q}", d, d["token"], timeout=30).get("MediaContainer", {}).get("Metadata") or []
                except PlexError:
                    offen = []
                for m in offen:
                    gk = m.get("ratingKey")
                    wann = int(m.get("lastViewedAt") or 0)
                    if gk in gruppen and gruppen[gk]["wann"] > wann: continue        # danach noch einmal ganz gesehen
                    if m.get("type") == "episode":
                        kopf, titel = m.get("grandparentTitle", ""), m.get("title", "")
                        nr = f"S{int(m.get('parentIndex') or 0):02d}E{int(m.get('index') or 0):02d}"
                        bild = m.get("grandparentThumb") or m.get("parentThumb") or m.get("thumb") or ""
                    else:
                        kopf, titel, nr, bild = m.get("title", ""), str(m.get("year") or ""), None, m.get("thumb") or ""
                    gruppen[gk] = {"typ": TYP.get(m.get("type"), "Sonstiges"), "kopf": kopf, "titel": titel, "nr": nr, "bild": bild, "wann": wann, "anzahl": 1, "benutzer": "",
                                   "key": str(gk or ""), "bereich": s["titel"], "offen": True, "stelle": int(m.get("viewOffset") or 0) // 1000, "dauer": int(m.get("duration") or 0) // 1000}
            out[s["kat"]] += gruppen.values()
        return {k: sorted(v, key=lambda x: -x["wann"])[:n] for k, v in out.items()}
    return _cached(f"verlauf{n}", 45, lesen)


def datei(key):
    """Datei und hiesiger Ordner zu einem Plex-Eintrag (für Einträge in der Merkliste)."""
    if not str(key).isdigit(): raise PlexError("ungültiger Eintrag")
    d, url = _conn()
    ms = _req(f"{url}/library/metadata/{key}", d, d["token"]).get("MediaContainer", {}).get("Metadata") or [{}]
    part = ((ms[0].get("Media") or [{}])[0].get("Part") or [{}])[0]
    f = part.get("file", "")
    lokal = local_path(f)[1] if f else ""
    return {"datei": f, "ordner": os.path.dirname(lokal) if lokal else ""}


def stufe(media):
    """Auflösung als Zeilenzahl der üblichen Stufen (480, 576, 720, 1080, 2160). Breitbildfilme mit 1920×800 zählen als 1080."""
    r = str(media.get("videoResolution") or "").lower()
    w, h = int(media.get("width") or 0), int(media.get("height") or 0)
    if r == "4k": return 2160
    if r == "8k": return 4320
    if r.isdigit(): return int(r)
    if w >= 3800: return 2160
    if w >= 1900: return 1080
    if w >= 1260: return 720
    if not (w or h or r): return 0
    return 576 if h > 480 else 480                     # "sd": 720×306 ist DVD-Auflösung im Breitbild, nicht "306p"


def _note(m):
    """(Bewertung aus Plex' Quelle – Publikum vor Kritik –, eigene Bewertung), jeweils 0–10 oder None."""
    ext = m.get("audienceRating") or m.get("rating")
    return (round(float(ext), 1) if ext else None, round(float(m["userRating"]), 1) if m.get("userRating") else None)


def videos(kat, neu=False):
    """Alle Filme bzw. Episoden mit ihrer besten vorhandenen Auflösung."""
    typ, nr = ("movie", 1) if kat == "filme" else ("show", 4)

    def lesen():
        d, url = _conn(); out = []
        for s in bereiche():
            if s["typ"] != typ: continue
            for m in _seiten(f"/library/sections/{s['key']}/all?type={nr}", d, url):
                medien = [x for x in m.get("Media") or [] if x.get("Part")]
                if not medien: continue
                best = max(medien, key=stufe)
                e = {"key": str(m.get("ratingKey") or ""), "titel": m.get("title", ""), "jahr": str(m.get("year") or ""), "bereich": s["titel"],
                     "stufe": stufe(best), "px": f"{best.get('width')}×{best.get('height')}" if best.get("width") else "",
                     "datei": best["Part"][0].get("file", ""), "bild": m.get("grandparentThumb") or m.get("thumb") or ""}
                if nr == 4:
                    e["kopf"] = m.get("grandparentTitle", "")
                    e["nr"] = f"S{int(m.get('parentIndex') or 0):02d}E{int(m.get('index') or 0):02d}"
                    e["serie"] = str(m.get("grandparentRatingKey") or "")
                else:
                    e["bewertung"], e["eigene"] = _note(m)
                out.append(e)
            if nr == 4:                                 # Bewertungen stehen an der Serie, nicht an der Episode
                noten = {str(m.get("ratingKey")): _note(m) for m in _seiten(f"/library/sections/{s['key']}/all?type=2", d, url)}
                for e in out:
                    if "bewertung" not in e: e["bewertung"], e["eigene"] = noten.get(e["serie"], (None, None))
        return out
    return _cached("videos_" + kat, 900, lesen, neu)


def neueste(kat, n=10):
    """Zuletzt hinzugefügte Titel einer Kategorie mit Plakat (für die Übersicht)."""
    def lesen():
        d, url = _conn(); out = []
        for s in bereiche():
            if s["kat"] != kat or s["typ"] not in ("movie", "show"): continue
            mc = _req(f"{url}/library/sections/{s['key']}/all?type={1 if s['typ'] == 'movie' else 2}&sort=addedAt:desc&X-Plex-Container-Start=0&X-Plex-Container-Size={n}",
                      d, d["token"], timeout=20).get("MediaContainer", {})
            out += [{"name": m.get("title", ""), "autor": s["titel"], "bild": m.get("thumb", ""), "wann": int(m.get("addedAt") or 0)} for m in mc.get("Metadata") or [] if m.get("thumb")]
        return sorted(out, key=lambda x: -x["wann"])[:n]
    return _cached(f"neueste_{kat}_{n}", 300, lesen)
