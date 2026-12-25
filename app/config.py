"""Einstellungen aus der Umgebung (docker-compose.yml). Alle Pfade sind Pfade im Container."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def env(name, default=""):
    return os.environ.get(name, default).strip()


DATA_DIR = env("DATA_DIR", "/data")
UPLOAD_DIR = env("UPLOAD_DIR", os.path.join(DATA_DIR, "uploads"))
REPORT_DIR = os.path.join(DATA_DIR, "berichte")
PASSWORD = env("APP_PASSWORD")                      # leer = kein Passwortschutz
USER = env("APP_USER", "admin")
TOOLS_DIR = env("TOOLS_DIR", os.path.join(HERE, "core") if os.path.isdir(os.path.join(HERE, "core"))
                else os.path.normpath(os.path.join(HERE, "..", "..", "Tools")))

# Kategorien: Bibliotheksordner je Medientyp. Filme/Serien/Musik sind vorbereitet, aber noch ohne Werkzeuge.
CATEGORIES = {
    "hoerbuecher": {"name": "Hörbücher", "lib": env("AUDIOBOOKS_DIR", "/media/audiobooks"), "aktiv": True},
    "filme": {"name": "Filme", "lib": env("MOVIES_DIR", "/media/movies"), "aktiv": True},
    "serien": {"name": "Serien", "lib": env("SERIES_DIR", "/media/series"), "aktiv": True},
    "musik": {"name": "Musik", "lib": env("MUSIC_DIR", "/media/music"), "aktiv": False},
}
DOWNLOADS_DIR = env("DOWNLOADS_DIR", "/downloads")
BACKUP_DIR = env("BACKUP_DIR", os.path.join(DOWNLOADS_DIR, "_Backup"))
BOOKS_DIR = env("BOOKS_DIR", "/media/books")
FILM_DOWNLOADS_DIR = env("FILM_DOWNLOADS_DIR", os.path.join(os.path.dirname(os.path.normpath(DOWNLOADS_DIR)), "Filme"))   # Quelle für Filme


# Stammordner: was dem Container bzw. der App überhaupt gezeigt wird, z. B. ROOT_FOLDERS="Media=/media,Downloads=/downloads".
# Welche Unterordner davon Hörbücher, Filme, Serien usw. sind, legt man in der App fest (Einstellungen).
STAMM = [(n.strip(), os.path.normpath(p.strip())) for n, p in (x.split("=", 1) for x in (env("ROOT_FOLDERS") or env("STAMMORDNER")).split(",") if "=" in x) if p.strip()]


def browse_roots():
    """Ordner, die im Datei-Browser auswählbar sind. BROWSE_ROOTS="Name=/pfad,Name2=/pfad2" ergänzt eigene."""
    roots = [("Downloads", DOWNLOADS_DIR), ("Film-Downloads", FILM_DOWNLOADS_DIR), ("Uploads", UPLOAD_DIR)]
    roots += [(c["name"], c["lib"]) for c in CATEGORIES.values()]
    for part in env("BROWSE_ROOTS").split(","):
        if "=" in part:
            n, p = part.split("=", 1); roots.append((n.strip(), p.strip()))
    roots += STAMM                                   # Stammordner zuletzt: darunter wählt man in den Einstellungen die Bereiche
    seen, out = set(), []
    for n, p in roots:
        p = os.path.normpath(p)
        if p not in seen: seen.add(p); out.append({"name": n, "path": p})
    return out


# Werkzeuge aus Tools/ einbinden und auf die Container-Pfade einstellen (vor dem Import setzen)
os.environ.setdefault("HOERBUCH_LIB", CATEGORIES["hoerbuecher"]["lib"])
os.environ.setdefault("HOERBUCH_DOWNLOADS", DOWNLOADS_DIR)
os.environ.setdefault("HOERBUCH_WORKDIR", os.path.join(DATA_DIR, "importe"))
os.environ.setdefault("HOERBUCH_BACKUP", BACKUP_DIR)
os.environ.setdefault("HOERBUCH_ALIAS", os.path.join(DATA_DIR, "alias.json"))    # Ordnername -> Name im Katalog
os.environ.setdefault("HOERBUCH_BOOKS", BOOKS_DIR)
os.environ.setdefault("HOERBUCH_CHECK_WORKERS", env("CHECK_WORKERS", "2"))
# Wurzelordner nie löschen, auch wenn ein Import sie leer zurücklässt
os.environ["HOERBUCH_PROTECT"] = os.pathsep.join([r["path"] for r in browse_roots()] + [DATA_DIR])
sys.path.insert(0, TOOLS_DIR)
for d in (DATA_DIR, UPLOAD_DIR, REPORT_DIR, os.environ["HOERBUCH_WORKDIR"]):
    os.makedirs(d, exist_ok=True)


# --------------------------------------------------------------------------- Einstellungen aus der App
SETTINGS_FILE = os.path.join(DATA_DIR, "einstellungen.json")
FELDER = {                                           # Schlüssel: (Bereich, Beschriftung, Erklärung)
    "hoerbuecher_lib": ("Hörbücher", "Bibliothek", "Unterordner sind Autoren und Serien"),
    "hoerbuecher_downloads": ("Hörbücher", "Downloads", "Quelle beim Einpflegen"),
    "hoerbuecher_backup": ("Hörbücher", "Backup alter Fassungen", "hierhin wandert die alte Fassung beim Ersetzen"),
    "buecher": ("Hörbücher", "E-Books", "Ziel für E-Books, die einem Hörbuch beiliegen"),
    "filme_lib": ("Filme", "Bibliothek", "Unterordner sind die Kategorien (z. B. Spielfilme, Dokus …)"),
    "filme_downloads": ("Filme", "Downloads", "Quelle beim Einsortieren"),
    "serien_lib": ("Serien", "Bibliothek", "Unterordner sind Gruppen (z. B. Serien, Dokus …), darin je Serie ein Ordner"),
    "musik_lib": ("Musik", "Bibliothek", "noch ohne Werkzeuge"),
}


def aktuell():
    return {"hoerbuecher_lib": CATEGORIES["hoerbuecher"]["lib"], "hoerbuecher_downloads": DOWNLOADS_DIR, "hoerbuecher_backup": BACKUP_DIR, "buecher": BOOKS_DIR,
            "filme_lib": CATEGORIES["filme"]["lib"], "filme_downloads": FILM_DOWNLOADS_DIR, "serien_lib": CATEGORIES["serien"]["lib"], "musik_lib": CATEGORIES["musik"]["lib"]}


STANDARD = aktuell()                                 # Vorgaben aus der Umgebung, bevor die App-Einstellungen greifen


def erlaubt(p):
    """Einstellbare Ordner müssen unter einem Stammordner liegen oder einer Vorgabe aus der Umgebung entsprechen."""
    n = lambda x: os.path.normcase(os.path.normpath(x))
    if n(p) in {n(v) for v in STANDARD.values()}: return True
    for _, r in STAMM:
        try:
            if os.path.commonpath([n(p), n(r)]) == n(r): return True
        except ValueError:
            pass
    return False


def anwenden(d):
    """Einstellungen übernehmen: Pfade der Bereiche und die Umgebung der Hörbuch-Werkzeuge. Wirkt sofort, ohne Neustart."""
    global DOWNLOADS_DIR, BACKUP_DIR, BOOKS_DIR, FILM_DOWNLOADS_DIR
    v = dict(aktuell(), **{k: os.path.normpath(p) for k, p in d.items() if k in FELDER and p})
    for k in ("hoerbuecher", "filme", "serien", "musik"): CATEGORIES[k]["lib"] = v[k + "_lib"]
    DOWNLOADS_DIR, BACKUP_DIR, BOOKS_DIR, FILM_DOWNLOADS_DIR = v["hoerbuecher_downloads"], v["hoerbuecher_backup"], v["buecher"], v["filme_downloads"]
    os.environ.update(HOERBUCH_LIB=v["hoerbuecher_lib"], HOERBUCH_DOWNLOADS=DOWNLOADS_DIR, HOERBUCH_BACKUP=BACKUP_DIR, HOERBUCH_BOOKS=BOOKS_DIR)
    os.environ["HOERBUCH_PROTECT"] = os.pathsep.join([r["path"] for r in browse_roots()] + [DATA_DIR])


def speichern(d):
    import json
    neu = {}
    for k, p in d.items():
        if k not in FELDER: continue
        p = str(p or "").strip()
        if not p: continue                           # leer = Vorgabe aus der Umgebung
        if not erlaubt(p): raise ValueError(f"{FELDER[k][0]} – {FELDER[k][1]}: Ordner liegt in keinem Stammordner ({p})")
        neu[k] = os.path.normpath(p)
    tmp = SETTINGS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(neu, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, SETTINGS_FILE)
    anwenden(dict(STANDARD, **neu))
    return neu


def gespeichert():
    import json
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as fh: return {k: v for k, v in json.load(fh).items() if k in FELDER}
    except (OSError, ValueError):
        return {}


anwenden(gespeichert())
