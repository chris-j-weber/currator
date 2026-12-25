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
