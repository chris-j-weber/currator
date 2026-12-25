"""Merkliste: von Hand markierte Titel (fehlerhaft, schlechte Qualität, Folgen fehlen, künftige Releases).
Liegt als DATA_DIR/merkliste.json; ändert nichts an den Medien."""
import os, json, uuid, datetime, threading

import config as C

FILE = os.path.join(C.DATA_DIR, "merkliste.json")
TYPEN = ["Hörbuch", "Hörspiel", "Film", "Serie", "Musik", "Sonstiges"]
GRUENDE = ["Fehlerhaft", "Schlechte Qualität", "Folge oder Teil fehlt", "Falsche Reihenfolge / Titel / Cover", "Künftiges Release", "Sonstiges"]
FELDER = {"titel": 300, "typ": 40, "grund": 60, "notiz": 2000, "pfad": 1000, "datei": 1000, "track": 300, "geraet": 200, "benutzer": 100, "faellig": 10}
_lock = threading.Lock()


def _read():
    try:
        with open(FILE, encoding="utf-8") as fh: return json.load(fh)
    except (OSError, ValueError):
        return []


def _write(items):
    tmp = FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(items, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, FILE)


def _clean(body, into):
    for k, n in FELDER.items():
        if k in body: into[k] = str(body[k] or "").strip()[:n]
    for k in ("stelle", "dauer"):
        if k in body:
            try: into[k] = max(0, int(body[k])) if body[k] not in (None, "") else None
            except (TypeError, ValueError): into[k] = None
    if "erledigt" in body:
        into["erledigt"] = bool(body["erledigt"])
        into["erledigt_am"] = datetime.date.today().isoformat() if into["erledigt"] else ""
    return into


def alle():
    with _lock: return _read()


def neu(body):
    e = _clean(body, {"id": uuid.uuid4().hex[:10], "erstellt": datetime.datetime.now().isoformat(timespec="seconds"), "erledigt": False})
    if not e.get("titel"): raise ValueError("Titel fehlt")
    if e.get("typ") not in TYPEN: e["typ"] = "Sonstiges"
    if e.get("grund") not in GRUENDE: e["grund"] = "Sonstiges"
    with _lock:
        items = _read(); items.append(e); _write(items)
    return e


def aendern(eid, body):
    with _lock:
        items = _read()
        for e in items:
            if e["id"] == eid:
                _clean(body, e); _write(items); return e
    return None


def loeschen(eid):
    with _lock:
        items = _read(); rest = [e for e in items if e["id"] != eid]
        if len(rest) == len(items): return False
        _write(rest); return True
