"""Neue und fehlende Folgen von Hörspielserien: vergleicht die Serienordner der Bibliothek mit dem iTunes-Katalog (DE).
Läuft täglich von allein (siehe start_auto) und auf Knopfdruck. Liest nur, lädt nichts herunter."""
import os, re, json, time, datetime, threading, urllib.request, urllib.parse

import config as C

FILE = os.path.join(C.DATA_DIR, "folgen.json")
def _alias():                                            # Ordnername -> Name im Katalog, aus data/alias.json
    try: return {k.lower(): v for k, v in json.load(open(os.path.join(C.DATA_DIR, "alias.json"), encoding="utf-8")).items()}
    except (OSError, ValueError): return {}
ALIAS = _alias()
NEU_TAGE = 180                                          # so lange gilt eine erschienene Folge als "neu"
_lock = threading.Lock()


def load():
    try:
        with open(FILE, encoding="utf-8") as fh: return json.load(fh)
    except (OSError, ValueError):
        return {"stand": "", "serien": []}


def _save(d):
    with _lock:
        tmp = FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, FILE)


def _get(url):
    rq = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(rq, timeout=25) as r: return json.loads(r.read())


def serien_lokal(lib):
    """Serienordner (mindestens drei Alben 'NNN - …') mit den vorhandenen Folgennummern."""
    out = []
    for e in sorted(os.scandir(lib), key=lambda x: x.name.lower()):
        if not e.is_dir() or e.name.startswith((".", "@", "#")): continue
        nums = set()
        try:
            for x in os.scandir(e.path):
                m = re.match(r"(\d{3}) - ", x.name)
                if m and x.is_dir(): nums.add(int(m.group(1)))
        except OSError:
            continue
        if len(nums) >= 3: out.append({"name": e.name, "pfad": e.path, "vorhanden": sorted(nums)})
    return out


def kuenstler(name, bekannt=None):
    """Katalog-Eintrag der Serie: (id, name) oder None. Nur exakte Namen aus dem Genre Hörspiele."""
    if bekannt: return bekannt
    term = ALIAS.get(name.lower(), name)
    r = _get("https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": term, "country": "de", "media": "music", "entity": "musicArtist", "limit": 10}))
    for a in r.get("results", []):
        if a.get("artistName", "").lower() == term.lower() and "rspiel" in (a.get("primaryGenreName") or ""):
            return [a["artistId"], a["artistName"]]
    return None


NUM = re.compile(r"^(?:Folge\s+)?(\d{1,3})\s*[:/]\s*(.+)$", re.I)


def katalog(artist_id):
    """Die 200 neuesten Alben der Serie: {Folgennummer: {titel, datum, url, cover}} (Boxen, Singles, Sonderausgaben fallen weg)."""
    r = _get(f"https://itunes.apple.com/lookup?id={int(artist_id)}&entity=album&limit=200&sort=recent&country=de")
    out = {}
    for x in r.get("results", []):
        if x.get("wrapperType") != "collection": continue
        m = NUM.match(x.get("collectionName", "").strip())
        if not m: continue
        nr = int(m.group(1))
        titel = re.sub(r"\s*\((?:Hörspiel|Remastered Edition|Remastered)\)\s*$", "", m.group(2), flags=re.I).strip()
        e = {"nr": nr, "titel": titel, "datum": (x.get("releaseDate") or "")[:10], "url": x.get("collectionViewUrl", ""),
             "cover": (x.get("artworkUrl100") or "").replace("100x100", "300x300")}
        if nr not in out or e["datum"] < out[nr]["datum"]: out[nr] = e       # Erstveröffentlichung vor Neuauflage
    return out


def pruefen(log=print, stop=lambda: False):
    lib = C.CATEGORIES["hoerbuecher"]["lib"]
    alt = {s["name"]: s for s in load().get("serien", [])}
    heute = datetime.date.today()
    grenze = (heute - datetime.timedelta(days=NEU_TAGE)).isoformat()
    serien = []
    for s in serien_lokal(lib):
        if stop(): break
        vorh = set(s["vorhanden"])
        eintrag = {"name": s["name"], "pfad": s["pfad"], "anzahl": len(vorh), "hoechste": max(vorh), "quelle": None, "fehler": "",
                   "angekuendigt": [], "neu": [], "fehlt": [], "luecken": []}
        try:
            art = kuenstler(s["name"], (alt.get(s["name"]) or {}).get("quelle"))
            if not art:
                eintrag["fehler"] = "im Katalog nicht gefunden"
            else:
                eintrag["quelle"] = art
                kat = katalog(art[0])
                for nr in sorted(kat):
                    if nr in vorh: continue
                    e = kat[nr]
                    ziel = "angekuendigt" if e["datum"] > heute.isoformat() else "neu" if e["datum"] >= grenze else "fehlt"
                    eintrag[ziel].append(e)
                bekannt = set(kat)
                oben = max([n for n in vorh if not kat or n <= max(kat)] or [0])
                eintrag["luecken"] = [n for n in range(min(vorh), oben) if n not in vorh and n not in bekannt]
            log(f"{s['name']}: {len(eintrag['angekuendigt'])} angekündigt, {len(eintrag['neu'])} neu, {len(eintrag['fehlt'])} fehlen"
                + (f" ({eintrag['fehler']})" if eintrag["fehler"] else ""))
        except Exception as e:
            eintrag["fehler"] = f"Abfrage fehlgeschlagen: {e}"
            log(f"{s['name']}: {eintrag['fehler']}")
        serien.append(eintrag)
        time.sleep(1.5)                                   # den Katalog nicht mit Anfragen überziehen
    d = {"stand": datetime.datetime.now().isoformat(timespec="seconds"), "serien": serien}
    _save(d)
    return d


def start_auto(starter):
    """Täglich prüfen: beim Start, wenn der letzte Stand älter als 24 Stunden ist, danach stündlich nachsehen."""
    if (C.env("AUTO_CHECK") or C.env("FOLGEN_AUTO", "1")) == "0": return

    def loop():
        time.sleep(20)
        while True:
            try:
                stand = load().get("stand")
                alt = not stand or (datetime.datetime.now() - datetime.datetime.fromisoformat(stand)).total_seconds() > 24 * 3600
                if alt and os.path.isdir(C.CATEGORIES["hoerbuecher"]["lib"]): starter()
            except Exception:
                pass
            time.sleep(3600)
    threading.Thread(target=loop, daemon=True).start()
