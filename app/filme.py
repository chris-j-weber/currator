"""Filme aus den Downloads in die Bibliothek einsortieren: Kategorie wählen, nach 'Titel (Jahr).ext' benennen, verschieben.
Vorhandene Dateien werden nie überschrieben. Die Quelle wird erst entfernt, wenn die Kopie vollständig im Ziel liegt."""
import os, re, json, shutil, subprocess

import config as C

VIDEO = (".mp4", ".mkv", ".avi", ".m4v", ".mov", ".wmv", ".ts", ".mpg", ".mpeg", ".webm")
BEIWERK = (".srt", ".sub", ".idx", ".ass", ".ssa", ".vtt")
# Kürzel in Release-Namen, ab denen der Titel endet
TAGS = r"german|deutsch|english|multi|dl|dubbed|ml|ac3d?|dts(?:hd)?|aac|eac3|atmos|5\.1|7\.1|md|ld|mic|ts|tc|cam|hdcam|telesync|webrip|web|bluray|bdrip|brrip|dvdrip|hdtv|hdrip|remux|uhd|hdr|dv|x26[45]|h26[45]|hevc|avc|av1|xvid|divx|repack|proper|extended|uncut|unrated|remastered|internal|complete"
SCHLECHT = {"md": "Ton aus dem Kino mitgeschnitten (MD)", "ld": "Ton über Line-Eingang mitgeschnitten (LD)", "mic": "Ton per Mikrofon aufgenommen",
            "ts": "Bild im Kino abgefilmt (Telesync)", "telesync": "Bild im Kino abgefilmt (Telesync)", "tc": "Bild vom Filmstreifen abgetastet (Telecine)",
            "cam": "Bild im Kino abgefilmt (Cam)", "hdcam": "Bild im Kino abgefilmt (Cam)"}


def safe_name(s):
    s = re.sub(r'[<>"/\\|?*]', "", s.replace(":", " -"))
    return re.sub(r"\s+", " ", s).strip(" .")


def erkennen(name):
    """Titel, Jahr und Qualitätshinweise aus einem Dateinamen raten."""
    stem = os.path.splitext(name)[0]
    hat_leer = " " in stem
    t = re.sub(r"[._]+", " ", stem) if not hat_leer else stem.replace("_", " ")
    t = re.sub(r"^\d{4}-\d{2}-\d{2}\s*", "", t)                      # vorangestelltes Datum
    worte = t.lower().replace("-", " ").split()
    hinweise = [v for k, v in SCHLECHT.items() if k in worte]
    aufl = re.search(r"\b(480|576|720|1080|2160)p", t, re.I)
    jahr = ""
    m = re.search(r"[\(\[]((?:19|20)\d{2})[\)\]]", t) or ([None] + list(re.finditer(r"(?<!\d)((?:19|20)\d{2})(?!\d|p)", t[1:])))[-1]   # ohne Klammer: die letzte Jahreszahl
    if m:
        jahr = m.group(1); titel = t[:t.index(m.group(0), 1 if not m.group(0).startswith(("(", "[")) else 0)]
    else:
        titel = t
    cut = re.search(rf"(?:^|[\s\(\[-])(?:{TAGS}|\d{{3,4}}p)(?=$|[\s\)\]-])", titel, re.I)
    if cut and cut.start() > 0: titel = titel[:cut.start()]
    titel = re.sub(r"\s*[\(\[][^\)\]]*$", "", titel)                 # angebrochene Klammer am Ende
    titel = re.sub(r"\s+", " ", titel).strip(" -.")
    px = int(aufl.group(1)) if aufl else None
    if px and px < 720: hinweise.append(f"niedrige Auflösung ({px}p)")
    return {"titel": titel, "jahr": jahr, "aufloesung": f"{px}p" if px else "", "hinweise": hinweise}


def probe(path):
    """Bildhöhe über ffprobe, falls vorhanden (im Container ja)."""
    if not shutil.which("ffprobe"): return ""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", path],
                           capture_output=True, text=True, timeout=30)
        s = json.loads(r.stdout)["streams"][0]
        return f"{s['width']}×{s['height']}"
    except Exception:
        return ""


def kategorien():
    lib = C.CATEGORIES["filme"]["lib"]
    try:
        return sorted(e.name for e in os.scandir(lib) if e.is_dir() and not e.name.startswith((".", "@", "#")))
    except OSError:
        return []


def bestand():
    """Alle Filme der Bibliothek: [(Kategorie, Dateiname)] für den Abgleich 'schon vorhanden'."""
    lib, out = C.CATEGORIES["filme"]["lib"], []
    for k in kategorien():
        try:
            out += [(k, e.name) for e in os.scandir(os.path.join(lib, k)) if e.name.lower().endswith(VIDEO)]
        except OSError:
            pass
    return out


def _key(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def quellen():
    """Videodateien in den Film-Downloads (bis zwei Ebenen tief) mit Vorschlag und passendem Beiwerk."""
    root = C.FILM_DOWNLOADS_DIR
    vorhanden = {}
    for k, n in bestand():
        vorhanden.setdefault(_key(re.sub(r"\s*[\(\{].*$", "", os.path.splitext(n)[0])), []).append(f"{k}/{n}")
    out = []

    def scan(d, tiefe):
        try:
            entries = sorted(os.scandir(d), key=lambda e: e.name.lower())
        except OSError:
            return
        dateien = [e for e in entries if e.is_file()]
        for e in dateien:
            if not e.name.lower().endswith(VIDEO): continue
            g = erkennen(e.name)
            stem = os.path.splitext(e.name)[0].lower()
            bei = [b.path for b in dateien if b.name.lower().endswith(BEIWERK)
                   and (b.name.lower().startswith(stem) or (g["titel"] and _key(b.name).startswith(_key(g["titel"]))))]
            out.append({"pfad": e.path, "name": e.name, "groesse": e.stat().st_size, "vorschlag": g, "beiwerk": bei,
                        "vorhanden": vorhanden.get(_key(g["titel"]), []) if g["titel"] else []})
        if tiefe < 2:
            for e in entries:
                if e.is_dir() and not e.name.startswith((".", "@", "#", "_")): scan(e.path, tiefe + 1)
    scan(root, 0)
    return out


def ziel(kategorie, titel, jahr, zusatz, ext):
    if kategorie not in kategorien(): raise ValueError(f"Kategorie unbekannt: {kategorie}")
    titel = safe_name(titel or "")
    if not titel: raise ValueError("Titel fehlt")
    if not re.fullmatch(r"(19|20)\d{2}", str(jahr or "")): raise ValueError("Jahr fehlt oder ist keine vierstellige Jahreszahl")
    name = f"{titel} ({jahr})" + (f" {{{safe_name(zusatz)}}}" if zusatz and safe_name(zusatz) else "")
    return os.path.join(C.CATEGORIES["filme"]["lib"], kategorie, name + ext.lower()), name


def _uebertragen(src, dst, log, stop):
    """Kopieren nach <ziel>.teil, Größe prüfen, umbenennen, erst dann die Quelle entfernen."""
    if os.path.exists(dst): raise RuntimeError(f"Ziel existiert bereits: {dst}")
    total = os.path.getsize(src); teil = dst + ".teil"; done = 0; letzte = -1
    try:
        with open(src, "rb") as fi, open(teil, "wb") as fo:
            while True:
                if stop(): raise RuntimeError("abgebrochen – die Quelle ist unverändert")
                buf = fi.read(8 << 20)
                if not buf: break
                fo.write(buf); done += len(buf)
                pct = int(done * 100 / total) if total else 100
                if pct // 10 != letzte: letzte = pct // 10; log(f"  {pct:3d} %  {done / 1e9:.2f} von {total / 1e9:.2f} GB")
        if os.path.getsize(teil) != total: raise RuntimeError("Größe der Kopie stimmt nicht – die Quelle ist unverändert")
        os.replace(teil, dst)
    except Exception:
        try:
            if os.path.exists(teil): os.remove(teil)
        except OSError:
            pass
        raise
    os.remove(src)


def verschieben(quelle, kategorie, titel, jahr, zusatz="", beiwerk=(), log=print, stop=lambda: False):
    dst, name = ziel(kategorie, titel, jahr, zusatz, os.path.splitext(quelle)[1])
    if not os.path.isfile(quelle): raise RuntimeError(f"Quelle nicht gefunden: {quelle}")
    log(f"Quelle: {quelle}"); log(f"Ziel:   {dst}")
    _uebertragen(quelle, dst, log, stop)
    stem = os.path.splitext(os.path.basename(quelle))[0]
    for b in beiwerk:
        if not os.path.isfile(b): continue
        rest = os.path.basename(b)
        rest = rest[len(stem):] if rest.lower().startswith(stem.lower()) else os.path.splitext(rest)[1]
        m = re.search(r"[._-]([a-z]{2,3})(\.[a-z]+)$", rest, re.I)          # Sprachkürzel behalten: _de.srt -> .de.srt
        bdst = os.path.join(os.path.dirname(dst), name + (f".{m.group(1).lower()}{m.group(2).lower()}" if m else os.path.splitext(rest)[1].lower()))
        try:
            _uebertragen(b, bdst, lambda s: None, stop); log(f"Beiwerk: {os.path.basename(bdst)}")
        except Exception as e:
            log(f"Hinweis: Beiwerk nicht verschoben ({os.path.basename(b)}): {e}")
    log("Fertig.")
    return {"ziel": dst, "name": name, "bild": probe(dst)}
