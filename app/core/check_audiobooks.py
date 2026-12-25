#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_audiobooks.py - prüft Hörbuch-Ordner gegen die Tag-Konvention der NAS-Bereinigung.
Ändert nichts, liest nur.

Konvention (Kurzfassung)
  Artist = Album-Artist = Name des übergeordneten Ordners (Autor bzw. Serie)
  Genre "Audiobook", Jahr vierstellig, Titel und Track in jeder Datei, Cover eingebettet, cover.jpg im Ordner
  Hörbuch:  Ordner = Buchtitel ohne Autor, Album-Tag = Ordnername
  Serie:    Ordner "NNN - Serie - Titel", Album-Tag "NNN - Titel", Jahre aufsteigend mit der Nummer
  Mehrere CDs: Unterordner "CD 1", "CD 2" ... mit Disc-Tag n/gesamt, sonst kein Disc-Tag
  Keine Kommentare, keine TXXX-Reste, keine Playlisten/nfo/Thumbs.db, keine E-Books, kein Bild außer cover.jpg

Aufruf
  python check_audiobooks.py "<Bibliothek>\\<Autor>"
  python check_audiobooks.py <Pfad> [--out Bericht.md] [--csv Probleme.csv] [--modus auto|hoerbuch|serie]
                                    [--artist NAME] [--workers 16] [--alle]

  <Pfad> kann der ganze Audiobooks-Ordner, ein Autoren-/Serien-Ordner oder ein einzelnes Album sein.
  Der erwartete Artist ist immer der Name des Ordners über dem Album.
"""
import os, re, sys, csv, time, argparse, collections, unicodedata
from concurrent.futures import ThreadPoolExecutor

try:
    import mutagen
    from mutagen.mp3 import MP3
    from mutagen.mp4 import MP4
except ImportError:
    sys.exit("Das Modul 'mutagen' fehlt:  pip install mutagen")

AUDIO = (".mp3", ".m4a", ".m4b", ".ogg", ".opus", ".flac", ".wma", ".aac")
IMAGES = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif")
JUNK = (".m3u", ".m3u8", ".nfo", ".sfv", ".db", ".cue", ".txt", ".mxc2", ".url", ".ini", ".log", ".md5", ".torrent", ".srr")
EBOOK = (".epub", ".mobi", ".azw3", ".azw", ".pdf")
GENRE = "Audiobook"
CD_RE = re.compile(r"^(cd|disc|disk)\s*0*(\d+)(\s*[-–:]\s*.+)?$", re.I)   # auch "CD 1 - Untertitel"
CD_OK = re.compile(r"^CD \d+$")
SERIES_RE = re.compile(r"^(\d{3}) - (.+?) - (.+)$")
NUM_RE = re.compile(r"^(\d{3}) - (.+)$")
GENERIC_BAD = re.compile(r"^(audio\s*track|spur|titel|title|track|kapitel|chapter|part|teil|titelnummer)?[\s._-]*\d{0,3}(\(\d\))?$", re.I)
GENERIC_OK = re.compile(r"^(Track|Kapitel|Teil|CD) \d{1,3}$")
LEFTOVER_ID3 = {"TPUB", "TSRC", "TCOP", "TBPM", "TCMP", "TSOA", "TSOP", "TSOT", "TSO2", "PRIV", "MCDI", "WXXX", "TLAN", "TMED",
                "TSSE", "TENC", "USLT", "TDAT", "TIME", "TORY", "TOPE", "TEXT", "WOAR", "WCOM", "POPM", "GEOB", "UFID"}
LEFTOVER_MP4 = {"\xa9lyr", "\xa9enc", "cpil", "pgap", "tmpo", "\xa9cpy", "purl", "----:com.apple.iTunes:iTunNORM", "----:com.apple.iTunes:iTunSMPB"}


def N(s):
    return unicodedata.normalize("NFC", str(s)).strip()


# --------------------------------------------------------------------------- Tags lesen
def lp(path):
    """Windows: Pfade über 260 Zeichen lesbar machen (\\\\?\\-Präfix). Unter Linux unverändert."""
    if os.name != "nt" or path.startswith("\\\\?\\"): return path
    path = os.path.abspath(path)
    return "\\\\?\\UNC\\" + path[2:] if path.startswith("\\\\") else "\\\\?\\" + path


def read_file(path):
    r = dict(path=path, fmt=os.path.splitext(path)[1].lower().lstrip("."), bitrate=0, duration=0.0, title="", artist="", albumartist="",
             album="", track="", disc="", date="", genre="", cover=False, comment=False, txxx=False, leftovers=[], id3="", error="")
    try:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".mp3":
            a = MP3(lp(path))
            r["bitrate"], r["duration"] = int(a.info.bitrate or 0), float(a.info.length or 0)
            t = a.tags
            if t is None:
                r["id3"] = "keins"; return r
            r["id3"] = "v2.%d" % t.version[1]
            def g(k):
                return N(t[k].text[0]) if k in t and getattr(t[k], "text", None) else ""
            r.update(title=g("TIT2"), artist=g("TPE1"), albumartist=g("TPE2"), album=g("TALB"), track=g("TRCK"), disc=g("TPOS"), genre=g("TCON"))
            r["date"] = g("TDRC") or g("TYER")
            r["cover"] = bool(t.getall("APIC"))
            r["comment"] = bool(t.getall("COMM"))
            r["txxx"] = bool(t.getall("TXXX"))
            r["leftovers"] = sorted({k.split(":")[0] for k in t.keys()} & LEFTOVER_ID3)
        elif ext in (".m4a", ".m4b"):
            a = MP4(lp(path)); t = a.tags or {}
            r["bitrate"], r["duration"] = int(a.info.bitrate or 0), float(a.info.length or 0)
            def g(k):
                v = t.get(k); return N(v[0]) if v else ""
            r.update(title=g("\xa9nam"), artist=g("\xa9ART"), albumartist=g("aART"), album=g("\xa9alb"), genre=g("\xa9gen"), date=g("\xa9day"))
            if t.get("trkn"): r["track"] = "%d/%d" % t["trkn"][0] if t["trkn"][0][1] else str(t["trkn"][0][0])
            if t.get("disk"): r["disc"] = "%d/%d" % t["disk"][0] if t["disk"][0][1] else str(t["disk"][0][0])
            r["cover"] = bool(t.get("covr"))
            r["comment"] = bool(t.get("\xa9cmt"))
            r["txxx"] = any(k.startswith("----") for k in t.keys())
            r["leftovers"] = sorted(set(t.keys()) & LEFTOVER_MP4)
        else:
            a = mutagen.File(lp(path))
            if a is None:
                r["error"] = "Format unbekannt"; return r
            r["bitrate"], r["duration"] = int(getattr(a.info, "bitrate", 0) or 0), float(getattr(a.info, "length", 0) or 0)
            t = a.tags or {}
            def g(k):
                v = t.get(k); return N(v[0]) if v else ""
            r.update(title=g("title"), artist=g("artist"), albumartist=g("albumartist"), album=g("album"), track=g("tracknumber"),
                     disc=g("discnumber"), date=g("date"), genre=g("genre"))
            if r["disc"] and g("disctotal"): r["disc"] += "/" + g("disctotal")
            r["cover"] = bool(t.get("metadata_block_picture")) or bool(getattr(a, "pictures", None))
            r["comment"] = bool(t.get("comment")) or bool(t.get("description"))
    except Exception as e:
        r["error"] = f"{type(e).__name__}: {e}"
    return r


# --------------------------------------------------------------------------- Struktur
def lang(p):
    """Windows liest Pfade über 260 Zeichen nur in der erweiterten Schreibweise (\\\\?\\…). Unter Linux unverändert."""
    if os.name != "nt" or not p: return p
    p = os.path.abspath(p)
    if p.startswith("\\\\?\\"): return p
    return "\\\\?\\UNC\\" + p[2:] if p.startswith("\\\\") else "\\\\?\\" + p


def kurz(text):
    """Die erweiterte Schreibweise für Anzeige und Protokoll wieder entfernen."""
    return text.replace("\\\\?\\UNC\\", "\\\\").replace("\\\\?\\", "") if os.name == "nt" and isinstance(text, str) else text


def collect(root):
    """Liefert alle Verzeichnisse mit Dateilisten und die Album-Ordner."""
    tree = {}
    for dp, dn, fn in os.walk(root):
        tree[dp] = (sorted(dn), sorted(fn))
    has_audio_below = set()
    for dp, (dn, fn) in tree.items():
        if any(f.lower().endswith(AUDIO) for f in fn):
            d = dp
            while True:
                has_audio_below.add(d)
                if os.path.normcase(d) == os.path.normcase(root): break
                parent = os.path.dirname(d)
                if parent == d: break
                d = parent
    albums = {}
    for dp, (dn, fn) in tree.items():
        audio = [f for f in fn if f.lower().endswith(AUDIO)]
        if not audio: continue
        m = CD_RE.match(os.path.basename(dp))
        if m and os.path.normcase(dp) != os.path.normcase(root):
            album, disc, cd = os.path.dirname(dp), int(m.group(2)), os.path.basename(dp)
        else:
            album, disc, cd = dp, None, ""
        a = albums.setdefault(album, {"files": [], "cds": {}})
        a["files"] += [(os.path.join(dp, f), disc, cd) for f in audio]
        if cd: a["cds"][cd] = disc
    for album, a in albums.items():
        dn, fn = tree.get(album, ([], []))
        others = [f for f in fn if not f.lower().endswith(AUDIO)]
        for cd in a["cds"]:
            others += [os.path.join(cd, f) for f in tree[os.path.join(album, cd)][1] if not f.lower().endswith(AUDIO)]
        a["others"] = others
        a["bad_subdirs"] = [d for d in dn if d not in a["cds"] and os.path.join(album, d) not in has_audio_below]
        a["nested_albums"] = [d for d in dn if d not in a["cds"] and os.path.join(album, d) in has_audio_below]
    return tree, albums


# --------------------------------------------------------------------------- Prüfung
class Issues:
    def __init__(self):
        self.items = []            # (level, text)
        self.files = []            # (path, text)

    def F(self, text): self.items.append(("Fehler", text))
    def H(self, text): self.items.append(("Hinweis", text))


def folder_name_hints(name, iss):
    if "  " in name: iss.H("Ordnername mit doppeltem Leerzeichen")
    if name != name.strip() or name.endswith("."): iss.H("Ordnername endet mit Punkt oder Leerzeichen")
    if "_" in name: iss.H("Ordnername mit Unterstrich")
    if re.search(r"\((un)?gekürzt\)|\(\d{4}\)|\[.*\]", name, re.I): iss.H("Ordnername mit Zusatz in Klammern (Jahr, Ungekürzt, ...)")


def check_album(album_dir, a, artist, mode, root):
    iss = Issues()
    name = N(os.path.basename(album_dir))
    num = None
    loose = bool(a["nested_albums"])
    if loose:
        # Audiodateien direkt im Autoren-Ordner: kein Album-Ordner, jede Datei ist ein eigenes Hörbuch
        exp_album = None
        iss.F(f"{len(a['files'])} lose Audiodateien direkt im Autoren-Ordner, jedes Hörbuch braucht einen eigenen Ordner")
    elif mode == "serie":
        folder_name_hints(name, iss)
        m = re.match(rf"^(\d{{3}}) - {re.escape(artist)} - (.+)$", name)       # Serienname darf selbst " - " enthalten
        if m:
            num, exp_album = m.group(1), f"{m.group(1)} - {N(m.group(2))}"
        elif SERIES_RE.match(name):
            m = SERIES_RE.match(name)
            num, exp_album = m.group(1), f"{m.group(1)} - {N(m.group(3))}"
            iss.F(f"Ordnername nennt '{N(m.group(2))}' statt '{artist}' (Schema 'NNN - {artist} - Titel')")
        else:
            m2 = NUM_RE.match(name)
            if m2:
                num = m2.group(1); exp_album = f"{num} - {N(m2.group(2))}"
                iss.F(f"Ordnername nicht nach Schema 'NNN - {artist} - Titel'")
            else:
                exp_album = name; iss.F("Ordnername ohne Folgennummer 'NNN - '")
    else:
        folder_name_hints(name, iss)
        exp_album = name
        if name.lower().startswith(artist.lower() + " - ") or (" - " in name and N(name.split(" - ")[0]).lower() == artist.lower()):
            iss.F("Autor im Ordnernamen wiederholt")

    # Dateien
    rows = a["rows"]
    agg = collections.defaultdict(list)      # text -> [paths]
    flat_discs = set()
    for (path, disc, cd), r in zip(a["files"], rows):
        rel = os.path.relpath(path, album_dir)
        if r["error"]:
            agg[f"nicht lesbar ({r['error'][:60]})"].append(rel); continue
        if r["id3"] == "keins":
            agg["keinerlei Tags"].append(rel); continue
        if r["artist"] != artist: agg[f"Artist '{r['artist']}' statt '{artist}'"].append(rel)
        if r["albumartist"] != artist: agg[f"Album-Artist '{r['albumartist']}' statt '{artist}'"].append(rel)
        if r["genre"] != GENRE: agg[f"Genre '{r['genre']}' statt '{GENRE}'"].append(rel)
        if not r["date"]: agg["Jahr fehlt"].append(rel)
        elif not re.fullmatch(r"\d{4}", r["date"]): agg[f"Jahr nicht vierstellig ('{r['date']}')"].append(rel)
        # Windows erlaubt keinen Punkt am Ordnerende, daher "Titel." im Tag gegen "Titel" im Ordner zulassen
        # ebenso Zeichen, die in Ordnernamen verboten sind: Tag "Reihe: Titel" gegen Ordner "Reihe Titel"
        fs = lambda s: re.sub(r"\s+", " ", re.sub(r'[<>:"/\\|?*]', "", s)).rstrip(". ")
        if exp_album is not None and fs(r["album"]) != fs(exp_album): agg[f"Album-Tag '{r['album']}' statt '{exp_album}'"].append(rel)
        elif loose and not r["album"]: agg["Album-Tag fehlt"].append(rel)
        if not r["title"]: agg["Titel fehlt"].append(rel)
        elif GENERIC_BAD.match(r["title"]) and not GENERIC_OK.match(r["title"]): agg[f"generischer Titel (z. B. '{r['title']}')"].append(rel)
        if not re.match(r"\d+", r["track"] or ""): agg["Track fehlt"].append(rel)
        if not r["cover"]: agg["kein Cover eingebettet"].append(rel)
        if r["comment"]: agg["Kommentar-Tag vorhanden"].append(rel)
        if r["txxx"]: agg["TXXX-/iTunes-Reste vorhanden"].append(rel)
        if r["leftovers"]: agg["überflüssige Frames (" + ", ".join(r["leftovers"]) + ")"].append(rel)
        if r["id3"] in ("v2.4", "v2.2"): agg[f"ID3{r['id3']} statt v2.3"].append(rel)
        if disc is not None:
            if not re.fullmatch(rf"0*{disc}(/\d+)?", r["disc"] or ""): agg[f"Disc-Tag '{r['disc']}' passt nicht zum Ordner {cd}"].append(rel)
            elif "/" in r["disc"] and int(r["disc"].split("/")[1]) != len(a["cds"]): agg[f"Disc-Gesamtzahl '{r['disc']}' ≠ {len(a['cds'])} CD-Ordner"].append(rel)
        elif r["disc"] and not re.fullmatch(r"0*1(/0*1)?", r["disc"]):
            m = re.match(r"(\d+)(?:/(\d+))?", r["disc"])
            if m: flat_discs.add(int(m.group(1)))          # mehrere Discs flach im Ordner, ohne CD-Unterordner
            else: agg[f"Disc-Tag '{r['disc']}' unlesbar"].append(rel)
        elif r["disc"]: agg["Disc-Tag '1' ohne CD-Ordner (harmlos)"].append(rel)
    n = len(rows)
    HINT = ("überflüssige Frames", "ID3v2.", "Disc-Tag '1' ohne CD-Ordner", "Disc-Gesamtzahl")
    for text, paths in agg.items():
        lvl = "Hinweis" if text.startswith(HINT) else "Fehler"
        cnt = f"alle {n}" if len(paths) == n else f"{len(paths)} von {n}"
        iss.items.append((lvl, f"{text}: {cnt} Dateien" + ("" if len(paths) == n else f" (z. B. {paths[0]})")))
        for p in paths: iss.files.append((os.path.join(album_dir, p), text))

    # Album-Ebene
    ok = [r for r in rows if not r["error"] and r["id3"] != "keins"]
    years = sorted({r["date"][:4] for r in ok if r["date"]})
    if loose:
        if a["bad_subdirs"]: iss.F(f"Unterordner ohne Hörbuch: {', '.join(a['bad_subdirs'][:4])}")
        return iss, num, exp_album, ""
    if len(years) > 1: iss.F("Jahr uneinheitlich: " + ", ".join(years))
    if flat_discs:
        iss.H(f"{len(flat_discs)} Discs flach im Ordner (Disc-Tags {sorted(flat_discs)[:4]}, keine CD-Unterordner)")
    by_disc = collections.defaultdict(list)
    for (path, disc, cd), r in zip(a["files"], rows):
        m = re.match(r"\d+", r["track"] or "")
        key = cd
        if not key and flat_discs:
            md = re.match(r"\d+", r["disc"] or ""); key = f"Disc {int(md.group(0))}" if md else ""
        by_disc[key].append(int(m.group(0)) if m else None)
    for cd, trs in sorted(by_disc.items()):
        if None in trs: continue
        exp = list(range(1, len(trs) + 1)); got = sorted(trs)
        if got != exp:
            dup = sorted({t for t in trs if trs.count(t) > 1}); miss = sorted(set(exp) - set(got)) if max(got) <= len(trs) + 5 else []
            iss.F(f"Tracks nicht lückenlos{' in ' + cd if cd else ''}: " + (f"doppelt {dup}" if dup else f"fehlt {miss}" if miss else f"{got[:6]}…"))
    titles = [r["title"] for r in ok if r["title"]]
    if n > 1 and len(titles) == n and len(set(titles)) == 1: iss.F(f"Titel in allen Dateien gleich ('{titles[0]}')")
    elif n > 1 and len(titles) == n and len(set(titles)) < n:
        d = [t for t, c in collections.Counter(titles).items() if c > 1]
        if not all(GENERIC_OK.match(t) for t in d): iss.H(f"Titel mehrfach vergeben: {', '.join(d[:3])}")
    fmts = {r["fmt"] for r in rows}
    if len(fmts) > 1: iss.H("gemischte Formate: " + ", ".join(sorted(fmts)))
    brs = sorted(r["bitrate"] for r in ok if r["bitrate"])
    if brs and brs[len(brs) // 2] < 96000: iss.H(f"niedrige Bitrate ({brs[len(brs) // 2] // 1000} kbit/s)")

    others = a["others"]
    imgs = [f for f in others if f.lower().endswith(IMAGES)]
    cover_names = [f for f in imgs if f.lower() == "cover.jpg"]          # nur direkt im Album-Ordner, Schreibweise egal
    if not cover_names:
        alt = [f for f in imgs if os.path.basename(f).lower() in ("folder.jpg", "front.jpg", "cover.jpeg", "cover.png", "album.jpg")]
        iss.F("kein cover.jpg im Ordner" + (f" (vorhanden: {', '.join(alt[:2])})" if alt else ""))
    elif cover_names[0] != "cover.jpg":
        iss.H(f"Cover-Datei heißt '{cover_names[0]}' statt 'cover.jpg'")
    extra = [f for f in imgs if f not in cover_names]
    if extra: iss.F(f"weitere Bilder neben cover.jpg: {', '.join(extra[:4])}" + (" …" if len(extra) > 4 else ""))
    junk = [f for f in others if f.lower().endswith(JUNK) or os.path.basename(f).lower() == "albumartsmall.jpg"]
    if junk: iss.F(f"Müll-Dateien: {', '.join(junk[:4])}" + (" …" if len(junk) > 4 else ""))
    ebooks = [f for f in others if f.lower().endswith(EBOOK)]
    if ebooks: iss.F(f"E-Books im Hörbuch-Ordner: {', '.join(ebooks[:3])}")
    unknown = [f for f in others if f not in imgs and f not in junk and f not in ebooks]
    if unknown: iss.H(f"sonstige Dateien: {', '.join(unknown[:4])}")
    if a["bad_subdirs"]: iss.F(f"Unterordner ohne Hörbuch: {', '.join(a['bad_subdirs'][:4])}")
    if a["cds"]:
        bad = [cd for cd in a["cds"] if not CD_OK.match(cd)]
        if bad: iss.H(f"CD-Ordner nicht als 'CD n' benannt: {', '.join(bad[:4])}")
        nums = sorted(a["cds"].values())
        if nums != list(range(1, len(nums) + 1)): iss.F(f"CD-Ordner nicht lückenlos nummeriert: {nums}")
        loose = [p for p, d, cd in a["files"] if d is None]
        if loose: iss.F(f"Audiodateien neben den CD-Ordnern ({len(loose)})")
    return iss, num, exp_album, (years[0] if years else "")


def check_artist(artist, albums_here, mode):
    iss = Issues()
    if mode == "serie":
        seq = sorted((int(num), year, os.path.basename(d)) for d, (num, year) in albums_here.items() if num)
        nums = [s[0] for s in seq]
        dup = sorted({x for x in nums if nums.count(x) > 1})
        if dup: iss.H(f"Folgennummer mehrfach vorhanden: {dup}")
        if nums:
            missing = sorted(set(range(min(nums), max(nums) + 1)) - set(nums))
            if missing: iss.H(f"fehlende Folgen: {missing[:15]}" + (" …" if len(missing) > 15 else ""))
        best = ""
        bad = []
        for n_, y, name in seq:
            if not y: continue
            if best and y < best: bad.append(f"{n_:03d} ({y}) nach {best}")
            best = max(best, y)
        if bad: iss.F("Jahre nicht aufsteigend mit der Nummer: " + "; ".join(bad[:5]) + (" …" if len(bad) > 5 else ""))
    return iss


# --------------------------------------------------------------------------- Prüflauf
def run_check(pfad, out=None, csv_path=None, modus="auto", artist_override=None, workers=16, alle=False, log=print, stop=None):
    """Führt die Prüfung aus. log(text) bekommt Fortschrittsmeldungen, stop() -> True bricht ab.
    Rückgabe: dict mit 'out', 'csv', 'head' (Zusammenfassungszeilen), 'fehler', 'hinweise', 'alben', 'dateien'."""
    root = lang(os.path.normpath(pfad))
    if not os.path.isdir(root): raise FileNotFoundError(f"Ordner nicht gefunden: {kurz(root)}")
    t0 = time.time()
    log_roh = log; log = lambda t: log_roh(kurz(t))
    log(f"Lese Struktur: {root}")
    tree, albums = collect(root)
    if not albums: raise ValueError("Keine Audiodateien gefunden.")
    jobs = [p for a in albums.values() for (p, d, cd) in a["files"]]
    log(f"{len(albums)} Alben, {len(jobs)} Dateien, lese Tags …")
    results = {}
    with ThreadPoolExecutor(workers) as ex:
        for i, r in enumerate(ex.map(read_file, jobs), 1):
            results[r["path"]] = r
            if i % 250 == 0: log(f"  {i}/{len(jobs)}")
            if stop and stop(): raise InterruptedError("abgebrochen")
    for a in albums.values():
        a["rows"] = [results[p] for (p, d, cd) in a["files"]]

    # Gruppierung nach Artist-Ordner
    groups = collections.defaultdict(list)
    for album_dir in albums:
        if albums[album_dir]["nested_albums"]: parent = album_dir          # lose Dateien: der Ordner ist selbst der Autoren-Ordner
        elif os.path.normcase(album_dir) != os.path.normcase(root): parent = os.path.dirname(album_dir)
        else: parent = os.path.dirname(root)
        groups[parent].append(album_dir)
    report, csv_rows = [], []
    n_err = n_hint = n_bad_albums = 0
    summary = collections.Counter()
    for parent, dirs in sorted(groups.items()):
        artist = N(artist_override) if artist_override else N(os.path.basename(parent))
        mode = modus
        if mode == "auto":
            mode = "serie" if sum(1 for d in dirs if NUM_RE.match(os.path.basename(d))) * 2 >= len(dirs) else "hoerbuch"
        report.append(f"\n## {artist}  ({'Serie' if mode == 'serie' else 'Hörbücher'}, {len(dirs)} Alben, {sum(len(albums[d]['files']) for d in dirs)} Dateien)")
        meta = {}
        blocks = []
        for d in sorted(dirs):
            iss, num, exp_album, year = check_album(d, albums[d], artist, mode, root)
            meta[d] = (num, year)
            errs = [t for l, t in iss.items if l == "Fehler"]; hints = [t for l, t in iss.items if l == "Hinweis"]
            n_err += len(errs); n_hint += len(hints)
            for l, t in iss.items: summary[(l, re.split(r"[:(']", t)[0].strip())] += 1
            for p, t in iss.files: csv_rows.append((p, t))
            rel = os.path.relpath(d, parent)
            if rel == ".": rel = "(lose Dateien im Autoren-Ordner)"
            if errs or hints:
                n_bad_albums += 1
                blocks.append(f"\n### {rel}  —  {len(errs)} Fehler, {len(hints)} Hinweise")
                blocks += [f"- **Fehler:** {t}" for t in errs] + [f"- Hinweis: {t}" for t in hints]
            elif alle:
                blocks.append(f"\n### {rel}  —  ohne Befund")
        ai = check_artist(artist, meta, mode)
        n_err += sum(1 for l, t in ai.items if l == "Fehler"); n_hint += sum(1 for l, t in ai.items if l == "Hinweis")
        for l, t in ai.items: summary[(l, re.split(r"[:(']", t)[0].strip())] += 1
        # Fremddateien im Artist-Ordner
        if parent in tree:
            stray = [f for f in tree[parent][1] if not f.lower().endswith(AUDIO) and N(os.path.splitext(f)[0]).lower() != artist.lower()]
            junk = [f for f in stray if f.lower().endswith(JUNK) or f.lower().endswith(EBOOK)]
            rest = [f for f in stray if f not in junk]
            if junk: ai.F(f"Müll oder E-Books im Autoren-Ordner: {', '.join(junk[:5])}"); n_err += 1
            if rest: ai.H(f"Dateien im Autoren-Ordner: {', '.join(rest[:5])}"); n_hint += 1
        if ai.items: report += [f"- {'**Fehler:**' if l == 'Fehler' else 'Hinweis:'} {t}" for l, t in ai.items]
        clean = len(dirs) - sum(1 for b in blocks if "ohne Befund" not in b and b.startswith("\n###"))
        report.append(f"- ohne Befund: {clean} von {len(dirs)} Alben")
        report += blocks

    head = [f"# Prüfung: {kurz(root)}", f"Stand {time.strftime('%d.%m.%Y %H:%M')}, {len(groups)} Autoren/Serien, {len(albums)} Alben, {len(jobs)} Dateien, {time.time() - t0:.0f} s",
            f"**{n_err} Fehler, {n_hint} Hinweise in {n_bad_albums} Alben.**" if (n_err or n_hint) else "**Keine Abweichungen von der Konvention.**"]
    if summary:
        head += ["", "| Art | Problem | Alben |", "|---|---|---|"]
        head += [f"| {l} | {t} | {c} |" for (l, t), c in sorted(summary.items(), key=lambda kv: (kv[0][0], -kv[1]))]
    text = "\n".join(head + report) + "\n"
    base = re.sub(r"[^\w.-]+", "_", os.path.basename(root)) or "Ordner"     # außerhalb des f-Strings, sonst erst ab Python 3.12
    out = out or f"Pruefung_{base}.md"
    with open(out, "w", encoding="utf-8") as fh: fh.write(text)
    if csv_path:
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh); w.writerow(["datei", "problem"]); w.writerows(csv_rows)
    return {"out": os.path.abspath(out), "csv": os.path.abspath(csv_path) if csv_path else "", "head": head, "report": text,
            "fehler": n_err, "hinweise": n_hint, "alben": len(albums), "dateien": len(jobs), "alben_mit_befund": n_bad_albums}


# --------------------------------------------------------------------------- Kommandozeile
def main():
    ap = argparse.ArgumentParser(description="Prüft Hörbuch-Ordner gegen die Tag-Konvention (ändert nichts).")
    ap.add_argument("pfad")
    ap.add_argument("--out", help="Markdown-Bericht (Standard: Pruefung_<Ordnername>.md im aktuellen Verzeichnis)")
    ap.add_argument("--csv", help="CSV mit allen Einzelproblemen je Datei")
    ap.add_argument("--modus", choices=["auto", "hoerbuch", "serie"], default="auto", help="Schema erzwingen (Standard: automatisch je Autoren-Ordner)")
    ap.add_argument("--artist", help="erwarteten Artist vorgeben statt Ordnername")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--alle", action="store_true", help="auch Alben ohne Befund im Bericht auflisten")
    args = ap.parse_args()
    try:
        res = run_check(args.pfad, args.out, args.csv, args.modus, args.artist, args.workers, args.alle, log=lambda s: print(s, flush=True))
    except (FileNotFoundError, ValueError) as e:
        sys.exit(str(e))
    print("\n".join(res["head"]))
    print(f"\nBericht: {res['out']}" + (f"\nCSV: {res['csv']}" if res["csv"] else ""))


if __name__ == "__main__":
    main()
