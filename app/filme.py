"""Filme aus den Downloads in die Bibliothek einsortieren: Kategorie wählen, nach 'Titel (Jahr).ext' benennen, verschieben.
Vorhandene Dateien werden nie überschrieben. Die Quelle wird erst entfernt, wenn die Kopie vollständig im Ziel liegt."""
import os, re, json, shutil, hashlib, threading, subprocess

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


_bild = {}                                           # (Pfad, Größe, Änderungszeit) -> Bilddaten; ffprobe über das Netz ist nicht umsonst


def stufe(w, h):
    """Auflösung als übliche Stufe. Breitbild mit 1920×800 zählt als 1080, 4:3 mit 960×720 als 720."""
    if w >= 3800 or h >= 2000: return 2160
    if w >= 1900 or h >= 1000: return 1080
    if w >= 1260 or h >= 700: return 720
    return 576 if h > 480 else 480


def bildinfo(path):
    """Bild- und Tondaten einer Videodatei über ffprobe (im Container vorhanden), sonst None."""
    try:
        st = os.stat(path)
    except OSError:
        return None
    k = (path, st.st_size, st.st_mtime)
    if k in _bild: return _bild[k]
    if not shutil.which("ffprobe"): return None
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,bit_rate:stream=codec_type,codec_name,width,height,channels:stream_tags=language", "-of", "json", path],
                           capture_output=True, text=True, timeout=30)
        d = json.loads(r.stdout)
        vs = [x for x in d["streams"] if x.get("codec_type") == "video" and x.get("width")]
        v = ([x for x in vs if x.get("codec_name") not in ("mjpeg", "png", "bmp", "gif")] or vs)[0]      # eingebettete Cover sind auch "Video"
        f = d.get("format") or {}
        dauer = float(f.get("duration") or 0)
        kbit = int(f.get("bit_rate") or 0) // 1000 or (int(st.st_size * 8 / dauer / 1000) if dauer else 0)
        ton = [{"sprache": ((x.get("tags") or {}).get("language") or "").lower().replace("und", ""), "codec": x.get("codec_name") or "", "kanaele": int(x.get("channels") or 0)}
               for x in d["streams"] if x.get("codec_type") == "audio"]
        out = {"breite": int(v["width"]), "hoehe": int(v["height"]), "stufe": stufe(int(v["width"]), int(v["height"])), "dauer": round(dauer),
               "video": v.get("codec_name") or "", "kbit": kbit, "ton": ton}
    except Exception:
        return None
    if len(_bild) > 2000: _bild.clear()
    _bild[k] = out
    return out


_ffmpeg = threading.Semaphore(2)                    # nie mehr als zwei Standbilder gleichzeitig rechnen
VORSCHAU_DIR = os.path.join(C.DATA_DIR, "vorschau")


def standbild(path, sek, breite=0):
    """Ein Standbild als JPEG-Datei (breite 0 = volle Auflösung). Liegt als Zwischenspeicher unter DATA_DIR/vorschau; None ohne ffmpeg."""
    st = os.stat(path)
    key = hashlib.sha1(f"{path}|{st.st_size}|{st.st_mtime}|{float(sek):.2f}|{int(breite)}".encode("utf-8", "replace")).hexdigest()
    ziel = os.path.join(VORSCHAU_DIR, key + ".jpg")
    if os.path.isfile(ziel): return ziel
    if not shutil.which("ffmpeg"): return None
    os.makedirs(VORSCHAU_DIR, exist_ok=True)
    tmp = ziel + f".{threading.get_ident()}.teil"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{float(sek):.2f}", "-i", path, "-map", "0:v:0", "-frames:v", "1"]
    if breite: cmd += ["-vf", f"scale={int(breite)}:-2"]
    cmd += ["-q:v", "3" if breite else "2", "-f", "image2", "-y", tmp]
    try:
        with _ffmpeg:
            subprocess.run(cmd, capture_output=True, timeout=60)
        if not os.path.isfile(tmp) or not os.path.getsize(tmp): return None
        os.replace(tmp, ziel)
    finally:
        if os.path.exists(tmp):
            try: os.remove(tmp)
            except OSError: pass
    try:                                              # Zwischenspeicher klein halten: die ältesten Bilder zuerst weg
        alt = sorted((e for e in os.scandir(VORSCHAU_DIR) if e.name.endswith(".jpg")), key=lambda e: e.stat().st_mtime)
        for e in alt[:-600]: os.remove(e.path)
    except OSError:
        pass
    return ziel


def probe(path):
    """Bildgröße als Text, falls ffprobe vorhanden ist."""
    b = bildinfo(path)
    return f"{b['breite']}×{b['hoehe']}" if b else ""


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
            da = vorhanden.get(_key(g["titel"]), []) if g["titel"] else []
            bestand_ = []
            for v in da:                                                       # die vorhandene Fassung zum Vergleich daneben
                vp = os.path.join(C.CATEGORIES["filme"]["lib"], *v.split("/"))
                try: gr = os.path.getsize(vp)
                except OSError: gr = 0
                bestand_.append({"name": v, "pfad": vp, "groesse": gr, "bild": bildinfo(vp)})
            out.append({"pfad": e.path, "name": e.name, "groesse": e.stat().st_size, "vorschlag": g, "beiwerk": bei,
                        "bild": bildinfo(e.path), "vorhanden": da, "bestand": bestand_})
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


def _kopieren(src, dst, log, stop):
    """Kopieren nach <ziel>.teil, Größe prüfen, umbenennen. Die Quelle bleibt liegen."""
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


def _uebertragen(src, dst, log, stop):
    """Kopieren, Größe prüfen, umbenennen, erst dann die Quelle entfernen."""
    _kopieren(src, dst, log, stop)
    os.remove(src)


def ersatz_backup(alt):
    """Wohin eine ersetzte Fassung gesichert wird: Film-Downloads/_Backup/Ersetzt/<Ordner wie in der Bibliothek>."""
    lib = os.path.normpath(C.CATEGORIES["filme"]["lib"])
    rel = os.path.relpath(alt, lib) if os.path.normpath(alt).startswith(lib + os.sep) else os.path.basename(alt)
    p = os.path.join(C.FILM_DOWNLOADS_DIR, "_Backup", "Ersetzt", rel)
    stamm, ext = os.path.splitext(p); n = 1
    while os.path.exists(p):
        n += 1; p = f"{stamm} ({n}){ext}"
    return p


def verschieben(quelle, kategorie, titel, jahr, zusatz="", beiwerk=(), log=print, stop=lambda: False, ersetzt="", backup=True):
    """ersetzt: Datei in der Bibliothek, an deren Stelle der Download tritt. Sie wird erst angefasst, wenn die neue Fassung
    vollständig daneben liegt, und geht dann ins Backup (backup=False: wird gelöscht)."""
    dst, name = ziel(kategorie, titel, jahr, zusatz, os.path.splitext(quelle)[1])
    if not os.path.isfile(quelle): raise RuntimeError(f"Quelle nicht gefunden: {quelle}")
    if ersetzt and not os.path.isfile(ersetzt): raise RuntimeError(f"Zu ersetzende Fassung nicht gefunden: {ersetzt}")
    gleich = bool(ersetzt) and os.path.normcase(os.path.abspath(ersetzt)) == os.path.normcase(os.path.abspath(dst))
    if os.path.exists(dst) and not gleich: raise RuntimeError(f"Ziel existiert bereits: {dst}")
    log(f"Quelle: {quelle}"); log(f"Ziel:   {dst}")
    neu = dst + ".ersatz" if gleich else dst           # liegt am Ziel noch die alte Fassung, erst daneben schreiben
    sicher = ""
    try:
        _kopieren(quelle, neu, log, stop)
        if ersetzt:
            if backup:
                sicher = ersatz_backup(ersetzt); os.makedirs(os.path.dirname(sicher), exist_ok=True)
                log("Bisherige Fassung ins Backup …"); _uebertragen(ersetzt, sicher, lambda s: None, stop); log(f"Backup: {sicher}")
            else:
                os.remove(ersetzt); log(f"Bisherige Fassung gelöscht: {ersetzt}")
        if gleich: os.replace(neu, dst)
    except Exception:
        if gleich and os.path.exists(neu):             # die alte Fassung ist dann noch an ihrem Platz
            try: os.remove(neu)
            except OSError: pass
        raise
    os.remove(quelle)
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
    return {"ziel": dst, "name": name, "bild": probe(dst), "backup": sicher, "ersetzt": ersetzt}
