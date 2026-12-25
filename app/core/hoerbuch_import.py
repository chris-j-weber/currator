#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
hoerbuch_import.py - neue Hörbücher/Hörspiele (z. B. aus Downloads) prüfen und nach der Konvention in die Bibliothek einpflegen.

Aufruf
  python hoerbuch_import.py "<QUELLE>" plan  [--autor NAME] [--titel TITEL] [--folge N] [--jahr JJJJ] [--sprecher NAME]
                                              [--cover DATEI|URL] [--bibliothek PFAD] [--offline] [--schnell]
  python hoerbuch_import.py "<QUELLE>" apply [--trotzdem]

  <QUELLE> ist ein Hörbuch-Ordner (ggf. mit CD-Unterordnern) oder ein Ordner, der mehrere solche enthält.

plan  ändert nichts an den Audiodaten. Je Album:
      - Autor bzw. Serie, Titel, Folgennummer aus Ordnername, Tags und nfo ableiten, mit der Bibliothek abgleichen
      - Vollständigkeit: Dateinummern und Track-Tags lückenlos, Track-Gesamtzahl, Laufzeit gegen nfo, sehr kurze Dateien,
        MP3-Framestruktur (abgeschnitten/defekt), mit ffmpeg zusätzlich Volldekodierung aller Formate
      - vorhandene Fassung in der Bibliothek suchen und vergleichen (Dateien, Laufzeit, Format, Bitrate, Cover)
      - Jahr, Sprecher (Composer) und Cover ermitteln: Aufrufparameter > Quelle (Tags/nfo) > iTunes > vorhandene Fassung
      - alle Cover-Kandidaten (Quelle, eingebettet, Bibliothek, iTunes) mit Größe und Schärfe, Kontaktabzug.jpg
      Ergebnis: Berichte\Import_<Quelle>\plan.json (von Hand änderbar), plan.md, Cover-Kandidaten.
apply führt plan.json aus: Tags komplett neu (Konvention siehe check_audiobooks.py), Cover einbetten und cover.jpg,
      CD-Ordner "CD n", Müll weg, E-Books nach <Bücher>\<Autor>\<Titel>, alte Fassung nach
      <Downloads>\_Backup\<Autor> - <Titel> sichern (nicht löschen), kopieren mit Größenkontrolle, Quelle entfernen,
      zum Schluss check_audiobooks über das Ziel. Alben mit aktion "stopp" oder Fehlern im Befund werden übersprungen
      (--trotzdem übernimmt Alben mit Fehlern, aber nie "stopp").

In plan.json änderbar: autor, modus (hoerbuch|serie), titel, nummer, jahr, sprecher, cover (Pfad), titel_modus
(behalten|track|teil), aktion (neu|ersetzen|identisch|stopp), dateien[].titel. Ziel und Album-Tag werden in apply neu berechnet.

Pfade: Bibliothek und Downloads aus ..\pfade.txt (Zeilen nach "ziel:" und "downloads:"), sonst --bibliothek angeben.
Voraussetzung: Python 3 mit mutagen und Pillow, ffmpeg optional (im PATH).
"""
import collections
import os, re, io, sys, json, mmap, time, base64, hashlib, shutil, argparse, datetime, statistics, subprocess, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_audiobooks as ca                                   # Konvention, Tags lesen, Struktur, Abschlussprüfung
from cover_upgrade import get, sharpness, match_name, artist_ok, BAD as COVER_BAD
import mutagen
from mutagen.id3 import delete as id3_delete, ID3, TIT2, TPE1, TPE2, TALB, TRCK, TPOS, TDRC, TCON, TCOM, APIC
from mutagen.mp4 import MP4, MP4Cover
from mutagen.flac import FLAC, Picture
from PIL import Image, ImageDraw

GENRE = ca.GENRE
COVER_MAX = 1400                     # längere Seite des eingebetteten Covers
SAME_LEN = (0.02, 120)               # gleiche Fassung: Laufzeit weicht höchstens 2 % bzw. 120 s ab
N = ca.N
WORK_ROOT = os.environ.get("HOERBUCH_WORKDIR") or os.path.join(HERE, "Berichte")      # Pläne, Cover-Kandidaten, Protokolle
CHECK_WORKERS = int(os.environ.get("HOERBUCH_CHECK_WORKERS", "4"))                    # parallele Defektprüfungen


# --------------------------------------------------------------------------- Hilfen
def load_paths():
    """Bibliothek und Downloads: Umgebung (HOERBUCH_LIB, HOERBUCH_DOWNLOADS, z. B. im Container) > ../pfade.txt > Standard."""
    if os.environ.get("HOERBUCH_LIB"):
        return os.environ["HOERBUCH_LIB"], os.environ.get("HOERBUCH_DOWNLOADS", "")
    lib, dl = "", ""
    try:
        lines = [l.strip() for l in open(os.path.join(os.path.dirname(HERE), "pfade.txt"), encoding="utf-8-sig", errors="replace")]
        for i, l in enumerate(lines):
            nxt = next((x for x in lines[i + 1:] if x), "")
            if l.lower().startswith("ziel") and nxt: lib = nxt
            elif l.lower().startswith("downloads") and nxt: dl = nxt
    except OSError:
        pass
    return lib, dl


def norm(s):
    s = N(s).lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    return re.sub(r"[^a-z0-9]", "", s)


NOISE_BRACKETS = re.compile(r"\s*[\(\[\{][^\)\]\}]*[\)\]\}]")
NOISE_WORDS = re.compile(r"\b(ungek(ü|ue)rzte?(\s+(lesung|fassung|ausgabe))?|gek(ü|ue)rzte?(\s+(lesung|fassung))?|h(ö|oe)rbuch|h(ö|oe)rspiel|"
                         r"audiobook|mp3|m4b|aac|\d{2,3}\s*kbps?|web|retail)\b", re.I)


def clean(s):
    """Ordner-/Albumnamen von Zusätzen befreien: Klammern, (Un)gekürzt, Hörbuch, Bitrate, Unterstriche."""
    s = N(s).replace("_", " ").replace("’", "'").replace("´", "'")
    s = NOISE_BRACKETS.sub("", s)
    s = NOISE_WORDS.sub("", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"(\s+[-–]\s*)+$", "", s)
    return s.strip(" -–.,:;")


def safe_name(s):
    s = re.sub(r"\s*:\s*", " - ", N(s))
    s = re.sub(r'[<>"/\\|?*]', "", s)
    return re.sub(r"\s+", " ", s).strip().rstrip(". ")


def parts(s):
    return [p.strip() for p in re.split(r"\s+[-–]\s+", s) if p.strip()]


def natkey(s):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]


def file_numbers(names):
    """Laufende Nummer je Dateiname: gemeinsamen Anfang und Ende abschneiden, erste Zahl im Rest."""
    stems = [os.path.splitext(n)[0] for n in names]
    if len(stems) < 2: return [1] * len(stems)
    pre = re.sub(r"\d+$", "", os.path.commonprefix(stems))
    suf = re.sub(r"^\d+", "", os.path.commonprefix([s[::-1] for s in stems])[::-1])
    out = []
    for s in stems:
        mid = s[len(pre):len(s) - len(suf)] if suf and len(s) - len(suf) > len(pre) else s[len(pre):]
        m = re.search(r"\d+", mid)
        out.append(int(m.group()) if m else None)
    return out


def gaps(nums):
    """Fehlende/doppelte Nummern einer Folge, die bei 0 oder 1 beginnt. None = keine Nummern."""
    if not nums or None in nums: return None
    if min(nums) >= 100 and len({n // 100 for n in nums}) > 1: nums = [n % 100 for n in nums]    # 101, 102, 201 … (Disc*100+Track)
    start = 0 if min(nums) == 0 else 1
    dup = sorted({n for n in nums if nums.count(n) > 1})
    miss = sorted(set(range(start, max(nums) + 1)) - set(nums))
    return dup, miss


def hms(sec):
    sec = int(round(sec)); return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


# --------------------------------------------------------------------------- Dateien prüfen
def mp3_scan(path):
    """Zählt MPEG-Frames von vorn bis hinten. Rückgabe (frames, übersprungene Bytes, fehlende Bytes am Ende)."""
    with open(path, "rb") as fh:
        if os.fstat(fh.fileno()).st_size < 4: return 0, 0, 0
        b = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)       # nicht ganz in den Speicher laden
        try: return _mp3_frames(b, len(b))
        finally: b.close()


def _mp3_frames(b, size):
    BR = {(1, 1): [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
          (2, 1): [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]}
    SR = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}
    i = 0
    if b[:3] == b"ID3":
        i = 10 + ((b[6] & 127) << 21 | (b[7] & 127) << 14 | (b[8] & 127) << 7 | (b[9] & 127)) + (10 if b[5] & 0x10 else 0)
    end = size
    if b[end - 128:end - 125] == b"TAG": end -= 128
    if b[end - 32:end - 24] == b"APETAGEX": end -= int.from_bytes(b[end - 20:end - 16], "little") + 32
    frames = skipped = 0
    while i + 4 <= end:
        h = b[i:i + 4]
        if h[0] == 0xFF and (h[1] & 0xE0) == 0xE0:
            ver, layer = (h[1] >> 3) & 3, (h[1] >> 1) & 3
            bi, si, pad = h[2] >> 4, (h[2] >> 2) & 3, (h[2] >> 1) & 1
            if layer == 1 and ver != 1 and 0 < bi < 15 and si < 3:
                br = BR[(1, 1) if ver == 3 else (2, 1)][bi] * 1000
                i += (144 if ver == 3 else 72) * br // SR[ver][si] + pad; frames += 1; continue
        j = b.find(b"\xff", i + 1, end)
        if j < 0: skipped += end - i; i = end; break
        skipped += j - i; i = j
    return frames, skipped, max(0, i - end)


def ffmpeg_errors(path):
    if not shutil.which("ffmpeg"): return None
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    return [l for l in r.stderr.splitlines() if l.strip()][:50]


def integrity(path):
    out = {"pfad": path, "problem": ""}
    try:
        errs = ffmpeg_errors(path)
        if errs is not None:
            if errs: out["problem"] = f"ffmpeg: {len(errs)} Dekodierfehler ({errs[0][:80]})"
        elif path.lower().endswith(".mp3"):
            frames, skipped, cut = mp3_scan(path)
            if cut: out["problem"] = f"letzter Frame abgeschnitten ({cut} Bytes fehlen)"
            elif frames == 0: out["problem"] = "keine MPEG-Frames gefunden"
            elif skipped > 4096: out["problem"] = f"{skipped} Bytes ohne gültige Frames (Störung im Datenstrom)"
    except Exception as e:
        out["problem"] = f"nicht lesbar: {type(e).__name__}: {e}"
    return out


def composer_of(path):
    try:
        t = mutagen.File(path).tags
        if t is None: return ""
        if hasattr(t, "getall"):
            v = t.getall("TCOM"); return N(v[0].text[0]) if v else ""
        for k in ("\xa9wrt", "composer"):          # Vorbis-Tags werfen bei MP4-Schlüsseln ValueError, daher einzeln
            try:
                if k in t: return N(t[k][0])
            except (ValueError, KeyError):
                pass
    except Exception:
        pass
    return ""


def embedded_cover(path):
    try:
        a = mutagen.File(path); t = a.tags
        if t is not None and hasattr(t, "getall"):
            p = t.getall("APIC"); return p[0].data if p else None
        if t is not None and "covr" in t: return bytes(t["covr"][0])
        if getattr(a, "pictures", None): return a.pictures[0].data
        if t is not None and "metadata_block_picture" in t: return Picture(base64.b64decode(t["metadata_block_picture"][0])).data
    except Exception:
        pass
    return None


def read_nfo(folder, names):
    text = ""
    for f in names:
        if f.lower().endswith((".nfo", ".txt")):
            try: text += open(os.path.join(folder, f), "rb").read().decode("cp1252", errors="replace") + "\n"
            except OSError: pass
    def field(keys):
        m = re.search(r"^[^\S\n]*(?:%s)\b[ .\t]*[:=][^\S\n]*(.+?)[^\S\n]*$" % keys, text, re.M | re.I)
        return N(m.group(1)) if m else ""
    info = {"artist": field("artist|autor|author"), "album": field("album|titel|title"), "jahr": "", "laufzeit": 0, "sprecher": ""}
    m = re.search(r"\b(19\d{2}|20\d{2})\b", field("year|jahr|erscheinungsjahr|release date|date"))
    if m: info["jahr"] = m.group(1)
    rt = field("runtime|laufzeit|spielzeit|dauer|length|playtime|total time")
    m = re.search(r"(\d+):(\d{2}):(\d{2})", rt) or re.search(r"(\d+)\s*h\D{0,4}(\d+)\s*m(?:in)?\D{0,4}(\d+)?", rt, re.I)
    if m: info["laufzeit"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3) or 0)
    sp = field("sprecher|narrator|reader|read by|gelesen von|vorleser|stimme")
    if not sp:
        m = re.search(r"gelesen von\s+([A-ZÄÖÜ][\w.'\- ]+?)\s*(?:[,;\n]|$)", text)
        sp = N(m.group(1)) if m else ""
    info["sprecher"] = sp
    return info


# --------------------------------------------------------------------------- Bibliothek
def library_index(lib):
    authors = {}
    for d in sorted(os.listdir(lib)):
        p = os.path.join(lib, d)
        if os.path.isdir(p): authors[norm(d)] = d
    return authors


def is_series(author_dir):
    try: subs = [d for d in os.listdir(author_dir) if os.path.isdir(os.path.join(author_dir, d))]
    except OSError: return False
    return bool(subs) and sum(1 for d in subs if ca.NUM_RE.match(d)) * 2 >= len(subs)


def find_author(cands, authors):
    """Ersten Kandidaten (Ordnername vor nfo vor Tags), der oder dessen Teil schon Autoren-/Serien-Ordner ist."""
    for c in cands:
        if not c: continue
        for x in [c] + parts(c):
            k = norm(clean(x))
            if k in authors: return authors[k]
        for x in [c] + parts(c):           # "Autor Titel", "Serie Folge 12"
            k = norm(x)
            for ak, a in sorted(authors.items(), key=lambda kv: -len(kv[0])):
                if len(ak) >= 6 and k.startswith(ak): return a
    return None


def series_number(s):
    for rx in (r"(?:folge|episode|fall|band|nr\.?|#)\s*0*(\d{1,4})", r"^\s*0*(\d{1,4})\b", r"\b0*(\d{1,4})\b"):
        m = re.search(rx, s, re.I)
        if m: return int(m.group(1)), m
    return None, None


def find_existing(author_dir, mode, titel, num):
    """(Ordner, 'gleich'|'ähnlich') der vorhandenen Fassung oder (None, '')."""
    if not os.path.isdir(author_dir): return None, ""
    subs = [d for d in sorted(os.listdir(author_dir)) if os.path.isdir(os.path.join(author_dir, d))]
    if mode == "serie" and num is not None:
        for d in subs:
            m = ca.NUM_RE.match(d)
            if m and int(m.group(1)) == num: return os.path.join(author_dir, d), "gleich"
        return None, ""
    k = norm(titel)
    for d in subs:
        if norm(d) == k: return os.path.join(author_dir, d), "gleich"
    for d in subs:
        kd = norm(d)
        if min(len(k), len(kd)) >= 5 and (k in kd or kd in k): return os.path.join(author_dir, d), "ähnlich"
    return None, ""


def audio_hash(path):
    """Prüfsumme nur der Audiodaten, unabhängig von Tags und eingebettetem Cover. MP3 direkt (ID3v2, ID3v1 und APE-Tag
    abgeschnitten), andere Formate über ffmpeg (Pakete ohne Neukodierung). None, wenn nicht bestimmbar."""
    try:
        if path.lower().endswith(".mp3"):
            with open(ca.lp(path), "rb") as fh:
                size = os.fstat(fh.fileno()).st_size; start = 0
                while True:                                             # ID3v2 am Anfang, auch mehrfach
                    fh.seek(start); hd = fh.read(10)
                    if len(hd) < 10 or hd[:3] != b"ID3": break
                    start += 10 + ((hd[6] & 127) << 21 | (hd[7] & 127) << 14 | (hd[8] & 127) << 7 | (hd[9] & 127)) + (10 if hd[5] & 0x10 else 0)
                end = size
                if end - start >= 128:
                    fh.seek(end - 128)
                    if fh.read(3) == b"TAG": end -= 128                 # ID3v1
                if end - start >= 32:
                    fh.seek(end - 32); ft = fh.read(32)
                    if ft[:8] == b"APETAGEX":                           # APEv2: Größe ohne Kopf, Kopf laut Flag
                        end -= int.from_bytes(ft[12:16], "little") + (32 if int.from_bytes(ft[20:24], "little") & 0x80000000 else 0)
                if end <= start: return None
                h = hashlib.sha1(); fh.seek(start); rest = end - start
                while rest > 0:
                    b = fh.read(min(1 << 20, rest))
                    if not b: break
                    h.update(b); rest -= len(b)
                return h.hexdigest()
        if not shutil.which("ffmpeg"): return None
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", "-f", "md5", "-"], capture_output=True, timeout=600)
        out = r.stdout.decode("ascii", "replace").strip()
        return out if r.returncode == 0 and out.startswith("MD5=") else None
    except (OSError, subprocess.SubprocessError):
        return None


def audio_identical(src_files, folder, detail=None):
    """Vergleicht die Audiodaten zweier Fassungen, unabhängig von Dateinamen, CD-Ordnern und Reihenfolge:
    True, wenn jede Datei der Quelle mit gleichem Audioinhalt genau einmal in der vorhandenen Fassung liegt und dort nichts fehlt.
    False bei Abweichung, None wenn nicht prüfbar. detail erhält, wie viele Dateien übereinstimmen."""
    _, albums = ca.collect(folder)
    old = [p for a in albums.values() for (p, d, cd) in a["files"]]
    if not src_files or not old: return False
    with ThreadPoolExecutor(4) as ex: hs = list(ex.map(audio_hash, list(src_files) + old))
    if any(h is None for h in hs): return None
    neu, alt = collections.Counter(hs[:len(src_files)]), collections.Counter(hs[len(src_files):])
    if detail is not None: detail.update(gleich=sum((neu & alt).values()), neu=len(src_files), alt=len(old))
    return neu == alt


def album_summary(folder):
    _, albums = ca.collect(folder)
    files = [p for a in albums.values() for (p, d, cd) in a["files"]]
    with ThreadPoolExecutor(8) as ex: rows = list(ex.map(ca.read_file, files))
    brs = sorted(r["bitrate"] for r in rows if r["bitrate"])
    cov = os.path.join(folder, "cover.jpg")
    px = img_size(open(cov, "rb").read()) if os.path.exists(cov) else (0, 0)
    years = sorted({r["date"][:4] for r in rows if re.match(r"\d{4}", r["date"] or "")})
    return {"ordner": folder, "dateien": len(rows), "laufzeit": sum(r["duration"] for r in rows),
            "formate": sorted({r["fmt"] for r in rows}), "bitrate": brs[len(brs) // 2] // 1000 if brs else 0,
            "cover_px": list(px), "jahr": years[0] if years else "", "sprecher": composer_of(files[0]) if files else ""}


# --------------------------------------------------------------------------- Metadaten online
def katalog_namen(autor):
    """Namen, unter denen eine Serie im Katalog stehen kann: Eintrag aus alias.json (HOERBUCH_ALIAS), ausgeschriebene
    Satzzeichen als Zeichen ("Fragezeichen" -> "???"), zuletzt der Ordnername selbst."""
    namen = []
    try:
        alias = {k.lower(): v for k, v in json.load(open(os.environ.get("HOERBUCH_ALIAS", ""), encoding="utf-8")).items()}
        if alias.get(autor.lower()): namen.append(alias[autor.lower()])
    except (OSError, ValueError, AttributeError):
        pass
    z = re.sub(r"(?i)\bfragezeichen\b", "???", re.sub(r"(?i)\bausrufezeichen\b", "!!!", autor))
    return list(dict.fromkeys(namen + ([z] if z != autor else []) + [autor]))


def itunes_lookup(mode, autor, titel, num):
    """Bester iTunes-Treffer: dict(name, jahr, cover_url) oder None."""
    if mode == "serie":
        for name in katalog_namen(autor)[:-1]:                           # erst unter den abweichenden Katalognamen suchen
            r = _itunes_lookup(mode, name, titel, num)
            if r: return r
    return _itunes_lookup(mode, autor, titel, num)


def _itunes_lookup(mode, autor, titel, num):
    if mode == "serie":
        queries = [(f"{autor} Folge {num}", "music", "album"), (f"{autor} {titel}", "music", "album")]
    else:
        queries = [(f"{autor} {titel}", "audiobook", "audiobook"), (titel, "audiobook", "audiobook")]
    for term, media, entity in queries:
        data = get("https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": term, "country": "de", "media": media, "entity": entity, "limit": 50}), retries=2)
        time.sleep(1)
        if not data: continue
        best = None
        for c in json.loads(data).get("results", []):
            name, artist = N(c.get("collectionName", "")), N(c.get("artistName", ""))
            if not c.get("artworkUrl100"): continue
            if mode == "serie":
                if not artist_ok(artist, autor, autor) or any(b in (artist + " " + name).lower() for b in COVER_BAD): continue
                score = match_name(name, num, titel) if num is not None else 0
            else:
                if not (norm(autor) in norm(artist) or norm(artist) in norm(autor)): continue
                kn, kt = norm(clean(name)), norm(titel)
                score = 3 if kn == kt else 2 if len(kt) >= 4 and (kn.startswith(kt) or kt.startswith(kn)) else 1 if len(kt) >= 4 and kt in kn else 0
            if score and (best is None or score > best[0]):
                best = (score, {"name": name, "jahr": (c.get("releaseDate") or "")[:4],
                                "cover_url": c["artworkUrl100"].replace("100x100bb", f"{COVER_MAX}x{COVER_MAX}bb")})
        if best: return best[1]
    return None


# --------------------------------------------------------------------------- Cover
def img_size(data):
    try: return Image.open(io.BytesIO(data)).size
    except Exception: return (0, 0)


def to_jpeg(data):
    im = Image.open(io.BytesIO(data))
    if im.format == "JPEG" and max(im.size) <= COVER_MAX and im.mode == "RGB": return data
    im = im.convert("RGB")
    if max(im.size) > COVER_MAX: im.thumbnail((COVER_MAX, COVER_MAX), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=92); return buf.getvalue()


def contact_sheet(cands, out):
    if not cands: return
    cell, pad = 260, 8
    sheet = Image.new("RGB", (len(cands) * (cell + pad) + pad, cell + 50), "white")
    d = ImageDraw.Draw(sheet)
    for i, c in enumerate(cands):
        try:
            im = Image.open(c["datei"]).convert("RGB"); im.thumbnail((cell, cell)); sheet.paste(im, (pad + i * (cell + pad), 32))
        except Exception:
            pass
        try:
            d.text((pad + i * (cell + pad), 4), f"{c['quelle'][:40]}  {c['px'][0]}x{c['px'][1]}", fill="black")
            d.text((pad + i * (cell + pad), 17), f"Schaerfe {c['schaerfe']}" + ("  <- gewaehlt" if c.get("gewaehlt") else ""), fill="black")
        except Exception:
            pass
    sheet.save(out, quality=88)


# --------------------------------------------------------------------------- Titel
def choose_titles(rows, album_title, mode_override=None):
    n = len(rows)
    if n == 1: return "behalten", [album_title]
    raw = [N(r["title"]) for r in rows]
    s = [re.sub(r"^\d{1,3}\s*[-.:)_]\s*", "", t).strip() or t for t in raw]
    if all(s):                                                    # gemeinsamen Vorspann "Autor - Buch - " abschneiden
        pre = os.path.commonprefix(s)
        cut = max((pre.rfind(sep) + len(sep) for sep in (" - ", ": ") if pre.rfind(sep) > 0), default=0)
        if cut: s = [t[cut:].strip() or t for t in s]
    generic = all(ca.GENERIC_OK.match(t) or ca.GENERIC_BAD.match(t) for t in s if t)   # "Track 20", "Kapitel 3": neu nummerieren
    meaningful = all(s) and len(set(s)) == n and not generic
    durs = [r["duration"] for r in rows]
    words = {t.split()[0] for t in s if t and ca.GENERIC_OK.match(t)}
    auto = "behalten" if meaningful else "teil" if (words == {"Teil"} or n <= 10 and statistics.median(durs) >= 3600) else "track"
    mode = mode_override or auto
    if mode == "behalten" and meaningful: return mode, s
    if mode == "teil": return mode, [f"Teil {i}" for i in range(1, n + 1)]
    return "track", ("Kapitel" if words == {"Kapitel"} else "Track")   # Wort + NN je Disc, beim Durchnummerieren gesetzt


# --------------------------------------------------------------------------- Analyse eines Albums
def analyse(album_dir, a, ctx, args):
    befund = {"fehler": [], "hinweise": []}
    F, H = befund["fehler"].append, befund["hinweise"].append
    name = N(os.path.basename(album_dir))
    files = sorted(a["files"], key=lambda x: (x[1] or 0, natkey(os.path.relpath(x[0], album_dir))))
    with ThreadPoolExecutor(8) as ex: rows = list(ex.map(ca.read_file, [p for p, d, cd in files]))
    for (p, d, cd), r in zip(files, rows):
        if r["error"]: F(f"nicht lesbar: {os.path.relpath(p, album_dir)} ({r['error'][:60]})")

    # --- Discs: CD-Ordner, sonst Disc-Tags wenn mehrere
    discs = [d for p, d, cd in files]
    if all(d is None for d in discs):
        tagd = [int(m.group(1)) if (m := re.match(r"0*(\d+)", r["disc"] or "")) else None for r in rows]
        if None not in tagd and len(set(tagd)) > 1:
            g = gaps(file_numbers([os.path.basename(p) for p, d, cd in files]))
            if g and not g[0] and not g[1]:
                # über alle CDs durchnummeriert (CD 2 beginnt z. B. bei 11): ein Ordner, keine Lücken – nur die Disc-Tags fallen weg
                H(f"{len(set(tagd))} Discs laut Tags, die Dateien sind aber durchnummeriert – bleibt ein Ordner ohne CD-Unterteilung")
            else:
                discs = tagd; H(f"{len(set(tagd))} Discs flach im Ordner, werden in CD-Unterordner gelegt")
                order = sorted(range(len(files)), key=lambda i: (discs[i], natkey(os.path.basename(files[i][0]))))
                files, rows, discs = [files[i] for i in order], [rows[i] for i in order], [discs[i] for i in order]
    if any(d is not None for d in discs):
        ds = sorted(set(discs))
        if ds != list(range(1, len(ds) + 1)): F(f"CD-Nummern nicht lückenlos: {ds}")

    # --- Vollständigkeit
    groups = {}
    for i, d in enumerate(discs): groups.setdefault(d, []).append(i)
    for d, idx in groups.items():
        where = f" in CD {d}" if d is not None else ""
        g = gaps(file_numbers([os.path.basename(files[i][0]) for i in idx]))
        if g and (g[0] or g[1]): F(f"Dateinummern nicht lückenlos{where}: " + (f"doppelt {g[0][:10]} " if g[0] else "") + (f"fehlt {g[1][:10]}" if g[1] else ""))
        tr = [int(m.group(1)) if (m := re.match(r"0*(\d+)", rows[i]["track"] or "")) else None for i in idx]
        g2 = gaps(tr)
        if g2 and (g2[0] or g2[1]) and not (g and (g[0] or g[1])): H(f"Track-Tags{where} nicht lückenlos (Dateinamen schon): " + (f"doppelt {g2[0][:6]} " if g2[0] else "") + (f"fehlt {g2[1][:6]}" if g2[1] else ""))
        tot = [int(m.group(1)) for i in idx if (m := re.search(r"/0*(\d+)", rows[i]["track"] or ""))]
        if tot and max(tot) > len(idx): F(f"Track-Tag nennt {max(tot)} Dateien{where}, vorhanden {len(idx)}")
    total = sum(r["duration"] for r in rows)
    nfo = read_nfo(album_dir, a["others"])
    if nfo["laufzeit"]:
        diff = total - nfo["laufzeit"]
        if abs(diff) > max(60, 0.01 * nfo["laufzeit"]): F(f"Laufzeit {hms(total)} weicht von der nfo ab ({hms(nfo['laufzeit'])}, {diff / 60:+.1f} min)")
    short = [os.path.basename(files[i][0]) for i, r in enumerate(rows) if 0 < r["duration"] < 3 and len(rows) > 1]
    if short: H(f"sehr kurze Dateien (< 3 s): {', '.join(short[:4])}")
    if any(r["duration"] == 0 and not r["error"] for r in rows): F("Dateien ohne Laufzeit (leer oder defekt)")
    if not args.schnell:
        ctx["log"](f"  prüfe {len(files)} Dateien auf Defekte " + ("(ffmpeg)" if shutil.which("ffmpeg") else "(MP3-Framestruktur, ohne ffmpeg)") + " …")
        with ThreadPoolExecutor(CHECK_WORKERS) as ex:
            for res in ex.map(integrity, [p for p, d, cd in files]):
                if res["problem"]: F(f"defekt: {os.path.relpath(res['pfad'], album_dir)}: {res['problem']}")
        if not shutil.which("ffmpeg") and any(not p.lower().endswith(".mp3") for p, d, cd in files):
            H("ohne ffmpeg wurden Nicht-MP3-Dateien nicht dekodiert, nur gelesen")
    fmts = sorted({r["fmt"] for r in rows})
    if len(fmts) > 1: H("gemischte Formate: " + ", ".join(fmts))

    # --- Autor / Serie
    tag_artists = [r["albumartist"] for r in rows] + [r["artist"] for r in rows]
    tag_artist = max(set(tag_artists), key=tag_artists.count) if any(tag_artists) else ""
    ueber = []                                            # Ordner über dem Album bis zur gewählten Quelle: "Autor - Reihe 08 - Titel/Reihe 8 - Titel/"
    rel = os.path.relpath(album_dir, ctx.get("src") or album_dir)
    if not rel.startswith(".."):
        d_ = os.path.dirname(album_dir)
        for _ in [x for x in rel.split(os.sep) if x not in ("", ".")]:
            ueber.append(N(os.path.basename(d_))); d_ = os.path.dirname(d_)
    autor = args.autor or find_author([name] + ueber + [nfo["artist"], tag_artist, rows[0]["album"]], ctx["authors"])
    if a.get("zusammengefasst"): H(f"{a['zusammengefasst']} nummerierte Ordner als CDs eines Albums zusammengefasst")
    neu_autor = False
    if not autor:
        neu_autor = True
        p_ = parts(clean(name))
        autor = p_[0] if len(p_) >= 2 else clean(tag_artist) or "UNBEKANNT"
        H(f"Autor/Serie '{autor}' gibt es in der Bibliothek noch nicht (geraten, bitte prüfen)")
    autor = safe_name(autor)
    author_dir = os.path.join(ctx["lib"], autor)
    mode = "serie" if args.folge is not None or (not neu_autor and is_series(author_dir)) else "hoerbuch"
    if neu_autor and re.search(r"\bfolge\s*\d+", name, re.I): mode = "serie"

    # --- Titel / Nummer
    rest = [p for p in parts(clean(name)) if norm(p) != norm(autor)]
    if not rest:                                          # Ordnername ohne Titel: Album-Tag nehmen
        rest = [p for p in parts(clean(rows[0]["album"] or nfo["album"] or name)) if norm(p) != norm(autor)] or [clean(name)]
    num = args.folge
    if mode == "serie":
        joined = " - ".join(rest)
        if norm(joined).startswith(norm(autor)): joined = joined[len(autor):].strip(" -–:")
        if num is None:
            num, m = series_number(joined)
            if m: joined = joined[m.end():]
        titel = clean(re.sub(r"^\s*[-–:.]\s*", "", joined)) or clean(rows[0]["title"])
        if num is None: F("Folgennummer nicht erkennbar (--folge N oder 'nummer' in plan.json)")
    else:
        # Kandidaten: Ordnername, dann Album-Tag; einer, der genau einem vorhandenen Album entspricht, gewinnt
        albs = [r["album"] for r in rows if r["album"]]
        alb = max(set(albs), key=albs.count) if albs else nfo["album"]
        cands_t = [" - ".join(rest)]
        if alb: cands_t.append(" - ".join(p for p in parts(clean(alb)) if norm(p) != norm(autor)))
        titel = next((c for c in cands_t if c and find_existing(author_dir, mode, c, None)[1] == "gleich"), cands_t[0])
        if titel != cands_t[0]: H(f"Titel aus dem Album-Tag ('{titel}') statt aus dem Ordnernamen, passt zur Bibliothek")
        m = re.match(r"^(.+?)\s+0*\d{1,2}\s+-\s+(.+)$", titel)          # "Reihe 03 - Titel" -> "Titel"
        if m and not find_existing(author_dir, mode, titel, None)[0]:
            H(f"Reihenpräfix '{m.group(1)}' aus dem Titel entfernt (sonst --titel)"); titel = m.group(2)
    if args.titel: titel = args.titel
    titel = safe_name(titel)

    # --- vorhandene Fassung
    existing, art = find_existing(author_dir, mode, titel, num)
    vergleich = None
    if existing:
        if art == "gleich" and mode == "hoerbuch": titel = N(os.path.basename(existing))      # Schreibweise der Bibliothek übernehmen
        if art == "gleich" and mode == "serie":
            m = re.match(rf"^\d{{3}} - {re.escape(autor)} - (.+)$", os.path.basename(existing))
            if m and not args.titel and norm(m.group(1)) == norm(titel): titel = N(m.group(1))
        ctx["log"](f"  vorhandene Fassung: {existing} ({art}) – lese …")
        vergleich = album_summary(existing)

    # --- Jahr, Sprecher
    years = sorted({r["date"][:4] for r in rows if re.match(r"(19|20)\d{2}", r["date"] or "")})
    now = datetime.date.today().year
    online = None if args.offline else itunes_lookup(mode, autor, titel, num)
    jahr, jahr_q = "", ""
    for v, q in ((args.jahr, "Aufruf"), (nfo["jahr"], "nfo"), (years[0] if len(years) == 1 else "", "Tags der Quelle"),
                 (online and online["jahr"], "iTunes"), (vergleich and vergleich["jahr"], "vorhandene Fassung")):
        if v and re.fullmatch(r"\d{4}", v) and 1900 <= int(v) <= now: jahr, jahr_q = v, q; break
    if len(years) > 1: H(f"Quelle hat mehrere Jahre in den Tags: {years}")
    if not jahr: F("Jahr nicht ermittelbar (--jahr JJJJ oder 'jahr' in plan.json)")
    comps = [c for c in (composer_of(p) for p, d, cd in files[:3]) if c]
    sprecher, sp_q = "", ""
    for v, q in ((args.sprecher, "Aufruf"), (comps[0] if comps else "", "Tags der Quelle"), (nfo["sprecher"], "nfo"),
                 (vergleich and vergleich["sprecher"], "vorhandene Fassung")):
        if v and not re.search(r"https?://|www\.", v): sprecher, sp_q = N(v), q; break

    # --- Cover-Kandidaten
    work = ctx["work"]; tag = re.sub(r"[^\w-]+", "_", f"{autor}_{titel}")[:60]
    cands = []
    def add(quelle, data):
        if not data: return
        try: data = to_jpeg(data)
        except Exception: return
        if any(c["md5"] == hash(data) for c in cands): return
        qn = re.sub(r"[^\w]+", "_", quelle)
        fn = os.path.join(work, f"cover_{tag}_{len(cands) + 1}_{qn}.jpg")
        open(fn, "wb").write(data)
        cands.append({"quelle": quelle, "datei": fn, "px": list(img_size(data)), "schaerfe": sharpness(data), "md5": hash(data)})
    if args.cover:
        add("Aufruf", get(args.cover) if args.cover.startswith("http") else open(args.cover, "rb").read())
    if online: add("iTunes", get(online["cover_url"], retries=2))
    imgs = sorted((f for f in a["others"] if f.lower().endswith(ca.IMAGES)), key=lambda f: -os.path.getsize(os.path.join(album_dir, f)))
    for f in imgs[:3]: add(f"Quelle {f}", open(os.path.join(album_dir, f), "rb").read())
    add("eingebettet", embedded_cover(files[0][0]))
    if existing and os.path.exists(os.path.join(existing, "cover.jpg")): add("Bibliothek", open(os.path.join(existing, "cover.jpg"), "rb").read())
    prio = {"Aufruf": 0, "iTunes": 1, "Bibliothek": 3, "eingebettet": 4}
    pick = None
    if args.cover and cands and cands[0]["quelle"] == "Aufruf": pick = cands[0]
    elif cands: pick = max(cands, key=lambda c: (min(c["px"]), -prio.get(c["quelle"].split()[0], 2)))
    if pick:
        pick["gewaehlt"] = True
        if min(pick["px"]) < 500: H(f"Cover nur {pick['px'][0]}x{pick['px'][1]} px")
        sharper = [c for c in cands if c is not pick and c["schaerfe"] > pick["schaerfe"] * 1.5]
        if sharper and pick["quelle"] != "Aufruf": H(f"gewähltes Cover ({pick['quelle']}) wirkt unschärfer als {sharper[0]['quelle']}, Kontaktabzug prüfen")
    else:
        F("kein Cover gefunden (--cover DATEI|URL)")
    contact_sheet(cands, os.path.join(work, f"Kontaktabzug_{tag}.jpg"))
    for c in cands: c.pop("md5", None)

    # --- Titel und Nummern je Datei
    tmode, titles = choose_titles(rows, titel)
    word = titles if isinstance(titles, str) else "Track"
    if isinstance(titles, str): titles = None
    width = 3 if len(rows) >= 100 else 2
    dateien, counter = [], {}
    total_discs = len({d for d in discs if d is not None})
    for i, ((p, d, cd), r) in enumerate(zip(files, rows)):
        counter[d] = counter.get(d, 0) + 1
        tr = counter[d]
        rel_t = os.path.basename(p) if d is None else os.path.join(f"CD {d}", os.path.basename(p))
        dateien.append({"quelle": os.path.relpath(p, album_dir), "ziel": rel_t, "disc": d, "discs": total_discs or None, "track": tr,
                        "titel": titles[i] if titles else f"{word} {tr:0{width}d}", "groesse": os.path.getsize(p),
                        "alt_titel": r["title"]})

    # --- Beifang
    loeschen, ebooks, sonst = [], [], []
    for f in a["others"]:
        fl = f.lower()
        if fl.endswith(ca.EBOOK): ebooks.append(f)
        elif fl.endswith(ca.IMAGES) or fl.endswith(ca.JUNK) or fl.endswith((".jpeg", ".tif", ".tiff")): loeschen.append(f)
        else: sonst.append(f)
    if sonst: H(f"unbekannte Dateien bleiben in der Quelle liegen: {', '.join(sonst[:4])}")
    if a["bad_subdirs"]: H(f"Unterordner ohne Audio bleiben liegen: {', '.join(a['bad_subdirs'][:4])}")

    # --- Entscheidung
    aktion, grund = "neu", "nicht in der Bibliothek"
    if existing:
        old = vergleich["laufzeit"]; diff = total - old
        same = abs(diff) <= max(SAME_LEN[1], SAME_LEN[0] * old)
        if art == "ähnlich":
            aktion, grund = "stopp", f"ähnlicher Titel vorhanden ({os.path.basename(existing)}), bitte prüfen und 'aktion' setzen"
        elif same:
            aktion, grund = "ersetzen", f"gleiche Laufzeit wie vorhandene Fassung ({diff / 60:+.1f} min)"
            teil = {}
            vergleich["identisch"] = audio_identical([p for p, d, cd in files], existing, teil)
            vergleich["gleiche_dateien"] = teil.get("gleich")
            if vergleich["identisch"]:
                aktion, grund = "identisch", f"Audiodaten sind identisch mit der vorhandenen Fassung ({len(files)} Dateien verglichen) – nur der Download wird entfernt"
                if pick and min(pick["px"]) > min(vergleich["cover_px"] or [0]) * 1.2:
                    H(f"besseres Cover verfügbar ({pick['px'][0]}x{pick['px'][1]} statt {vergleich['cover_px'][0]}x{vergleich['cover_px'][1]} px, {pick['quelle']}) – Aktion „ersetzen“ übernimmt es")
            elif vergleich["identisch"] is False and teil.get("gleich", 0) >= 0.9 * len(files) and abs(diff) <= 5:
                # fast alle Dateien bitgleich und die Gesamtlaufzeit stimmt auf Sekunden: nur anders in Dateien aufgeteilt
                vergleich["identisch"] = True
                aktion, grund = "identisch", (f"inhaltlich identisch mit der vorhandenen Fassung: {teil['gleich']} von {teil['neu']} Dateien bitgleich, gleiche Gesamtlaufzeit ({diff:+.0f} s), "
                                              f"der Rest ist nur anders aufgeteilt ({teil['alt']} statt {teil['neu']} Dateien) – nur der Download wird entfernt")
            elif vergleich["identisch"] is False:
                grund += f", Audiodaten unterscheiden sich ({teil['gleich']} von {teil['neu']} Dateien identisch, vorhanden sind {teil['alt']})" if teil.get("gleich") else ", Audiodaten unterscheiden sich"
        else:
            aktion, grund = "stopp", f"Laufzeit weicht von der vorhandenen Fassung ab ({hms(total)} statt {hms(old)}, {diff / 60:+.1f} min) – andere Fassung? 'aktion' von Hand setzen"
        if aktion == "ersetzen" and vergleich["bitrate"] and rows:
            # Ersetzen nur vorschlagen, wenn die neue Fassung erkennbar besser ist. AAC und Opus klingen bei gleicher
            # Bitrate besser als MP3, deshalb zählen sie mit dem Faktor 1,3.
            wert = lambda kbit, formate: kbit * (1.3 if formate and all(f.lower().lstrip(".") in ("m4a", "m4b", "aac", "opus", "ogg") for f in formate) else 1)
            neu_kbit, neu_fmt = statistics.median([r["bitrate"] for r in rows]) // 1000, sorted({r["fmt"] for r in rows})
            if wert(neu_kbit, neu_fmt) <= wert(vergleich["bitrate"], vergleich["formate"]) * 1.15:
                aktion = "stopp"
                grund = (f"schon vorhanden mit gleicher Laufzeit ({diff / 60:+.1f} min); die neue Fassung ist nicht erkennbar besser "
                         f"({'/'.join(neu_fmt)} {neu_kbit} kbit/s gegenüber {'/'.join(vergleich['formate'])} {vergleich['bitrate']} kbit/s) – zum Ersetzen 'aktion' von Hand setzen")
    if befund["fehler"] and aktion != "stopp": grund += f"; {len(befund['fehler'])} Fehler im Befund"

    return {"quelle": album_dir, "autor": autor, "neuer_autor": neu_autor, "modus": mode, "titel": titel, "nummer": num,
            "jahr": jahr, "jahr_quelle": jahr_q, "sprecher": sprecher, "sprecher_quelle": sp_q,
            "cover": pick["datei"] if pick else "", "cover_kandidaten": cands, "itunes": online,
            "titel_modus": tmode, "aktion": aktion, "grund": grund, "bestehend": existing, "bestehend_art": art, "vergleich": vergleich,
            "laufzeit": round(total), "laufzeit_nfo": nfo["laufzeit"], "formate": fmts,
            "bitrate": statistics.median([r["bitrate"] for r in rows]) // 1000 if rows else 0,
            "dateien": dateien, "loeschen": loeschen, "ebooks": ebooks, "befund": befund,
            "ziel": target_of({"autor": autor, "modus": mode, "titel": titel, "nummer": num}, ctx["lib"])}


def target_of(e, lib):
    if e["modus"] == "serie" and e.get("nummer") is None: return os.path.join(lib, e["autor"], f"??? - {e['autor']} - {e['titel']}")
    if e["modus"] == "serie":
        return os.path.join(lib, e["autor"], f"{int(e['nummer']):03d} - {e['autor']} - {e['titel']}")
    return os.path.join(lib, e["autor"], e["titel"])


def album_tag(e):
    return f"{int(e['nummer']):03d} - {e['titel']}" if e["modus"] == "serie" else e["titel"]


# --------------------------------------------------------------------------- Bericht
def plan_md(plan):
    L = [f"# Import-Plan: {plan['quelle']}", f"Stand {plan['stand']}, Bibliothek {plan['bibliothek']}", ""]
    for e in plan["alben"]:
        v = e["vergleich"]
        L += [f"## {e['autor']} / {album_tag(e)}  →  **{e['aktion']}**", f"_{e['grund']}_", "",
              f"- Quelle: `{e['quelle']}`", f"- Ziel: `{e['ziel']}`" + ("  (neuer Autor/Serie)" if e["neuer_autor"] else ""),
              f"- Schema {e['modus']}, Jahr {e['jahr'] or '?'} ({e['jahr_quelle'] or '-'}), Sprecher {e['sprecher'] or '-'} ({e['sprecher_quelle'] or '-'})",
              f"- {len(e['dateien'])} Dateien, {hms(e['laufzeit'])}" + (f" (nfo {hms(e['laufzeit_nfo'])})" if e["laufzeit_nfo"] else "")
              + f", {'/'.join(e['formate'])}, ~{e['bitrate']} kbit/s, Titel: {e['titel_modus']}",
              f"- Cover: {next((c['quelle'] + ' ' + 'x'.join(map(str, c['px'])) for c in e['cover_kandidaten'] if c.get('gewaehlt')), 'keins')}"
              + f"; Kandidaten: " + ", ".join(f"{c['quelle']} {c['px'][0]}px" for c in e["cover_kandidaten"])]
        if e["itunes"]: L.append(f"- iTunes: {e['itunes']['name']} ({e['itunes']['jahr']})")
        if v:
            L += ["", "| | neu | vorhanden |", "|---|---|---|",
                  f"| Dateien | {len(e['dateien'])} | {v['dateien']} |", f"| Laufzeit | {hms(e['laufzeit'])} | {hms(v['laufzeit'])} |",
                  f"| Format | {'/'.join(e['formate'])} | {'/'.join(v['formate'])} |", f"| Bitrate | {e['bitrate']} | {v['bitrate']} |",
                  f"| Jahr | {e['jahr']} | {v['jahr']} |", f"| Cover | {next(('x'.join(map(str, c['px'])) for c in e['cover_kandidaten'] if c.get('gewaehlt')), '-')} | {'x'.join(map(str, v['cover_px']))} |"]
        L += [""] + [f"- **Fehler:** {t}" for t in e["befund"]["fehler"]] + [f"- Hinweis: {t}" for t in e["befund"]["hinweise"]]
        if e["loeschen"]: L.append(f"- löschen: {', '.join(e['loeschen'])}")
        if e["ebooks"]: L.append(f"- E-Books in den Bücher-Ordner: {', '.join(e['ebooks'])}")
        L += ["", "| Datei | → | Track | Titel |", "|---|---|---|---|"]
        L += [f"| {d['quelle']} | {d['ziel']} | {('%s/' % d['disc']) if d['disc'] else ''}{d['track']} | {d['titel']} |" for d in e["dateien"][:400]]
        L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------- Tags schreiben
def write_tags(path, t, cover):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".mp3":
        id3_delete(path, delete_v1=True, delete_v2=True)
        try:
            from mutagen.apev2 import delete as ape_delete; ape_delete(path)
        except Exception: pass
        x = ID3(); E = 1
        x.add(TIT2(encoding=E, text=t["titel"])); x.add(TPE1(encoding=E, text=t["autor"])); x.add(TPE2(encoding=E, text=t["autor"]))
        x.add(TALB(encoding=E, text=t["album"])); x.add(TRCK(encoding=E, text=str(t["track"]))); x.add(TCON(encoding=E, text=GENRE))
        if t["disc"]: x.add(TPOS(encoding=E, text=f"{t['disc']}/{t['discs']}"))
        if t["jahr"]: x.add(TDRC(encoding=E, text=t["jahr"]))
        if t["sprecher"]: x.add(TCOM(encoding=E, text=t["sprecher"]))
        if cover: x.add(APIC(encoding=0, mime="image/jpeg", type=3, desc="Cover", data=cover))
        x.save(path, v2_version=3, v1=1)
    elif ext in (".m4a", ".m4b", ".aac", ".mp4"):
        a = MP4(path)
        if a.tags is None: a.add_tags()
        a.tags.clear()
        a.tags.update({"\xa9nam": [t["titel"]], "\xa9ART": [t["autor"]], "aART": [t["autor"]], "\xa9alb": [t["album"]],
                       "trkn": [(t["track"], 0)], "\xa9gen": [GENRE]})
        if t["disc"]: a.tags["disk"] = [(t["disc"], t["discs"])]
        if t["jahr"]: a.tags["\xa9day"] = [t["jahr"]]
        if t["sprecher"]: a.tags["\xa9wrt"] = [t["sprecher"]]
        if cover: a.tags["covr"] = [MP4Cover(cover, imageformat=MP4Cover.FORMAT_JPEG)]
        a.save()
    elif ext in (".ogg", ".opus", ".flac"):
        a = FLAC(path) if ext == ".flac" else mutagen.File(path)
        if a.tags is None: a.add_tags()
        a.tags.clear()
        if ext == ".flac": a.clear_pictures()
        v = {"title": t["titel"], "artist": t["autor"], "albumartist": t["autor"], "album": t["album"], "tracknumber": str(t["track"]), "genre": GENRE}
        if t["disc"]: v.update(discnumber=str(t["disc"]), disctotal=str(t["discs"]))
        if t["jahr"]: v["date"] = t["jahr"]
        if t["sprecher"]: v["composer"] = t["sprecher"]
        for k, val in v.items(): a.tags[k] = [val]
        if cover:
            pic = Picture(); pic.type = 3; pic.mime = "image/jpeg"; pic.desc = "Cover"; pic.data = cover
            w, h = img_size(cover); pic.width, pic.height, pic.depth = w, h, 24
            if ext == ".flac": a.add_picture(pic)
            else: a.tags["metadata_block_picture"] = [base64.b64encode(pic.write()).decode("ascii")]
        a.save()
    else:
        raise ValueError(f"Format {ext} wird nicht getaggt")


# --------------------------------------------------------------------------- Ausführen
RESOLVABLE = {"Jahr nicht ermittelbar": "jahr", "Folgennummer nicht erkennbar": "nummer", "kein Cover gefunden": "cover"}


def open_errors(e):
    """Fehler aus dem Befund, die nicht durch einen nachgetragenen Wert in plan.json erledigt sind."""
    return [t for t in e["befund"]["fehler"] if not any(t.startswith(k) and e.get(f) not in (None, "") for k, f in RESOLVABLE.items())]


def apply_album(e, ctx, log, trotzdem):
    src, lib = e["quelle"], ctx["lib"]
    if e["aktion"] == "identisch":                                      # Bibliothek bleibt unberührt, nur der Download wird entfernt
        existing = e.get("bestehend")
        if not (existing and os.path.isdir(existing)): log(f"ABBRUCH: vorhandene Fassung nicht gefunden: {existing}"); return False
        for d in e["dateien"]:
            p = os.path.join(src, d["quelle"])
            if not os.path.exists(p) or os.path.getsize(p) != d["groesse"]: log(f"ABBRUCH: Quelle seit plan verändert: {p} – plan neu erstellen"); return False
        if audio_identical([os.path.join(src, d["quelle"]) for d in e["dateien"]], existing) is not True:
            log(f"ABBRUCH: Audiodaten sind nicht (mehr) identisch mit {existing} – plan neu erstellen"); return False
        log(f"== {e['autor']} / {album_tag(e)}  (identisch)")
        log(f"  Audiodaten erneut verglichen: identisch mit {existing}")
        for d in e["dateien"]: os.remove(os.path.join(src, d["quelle"]))
        for f in e["loeschen"]:
            try: os.remove(os.path.join(src, f))
            except FileNotFoundError: pass
        for dp, dn, fn in sorted(os.walk(src), key=lambda x: -len(x[0])):
            if not os.listdir(dp) and not protected(dp, ctx): os.rmdir(dp)
        if not os.path.exists(src): log(f"  Download entfernt: {src}")
        elif os.listdir(src): log(f"  im Download bleibt liegen: {os.listdir(src)}")
        return True
    if e["aktion"] not in ("neu", "ersetzen"): log(f"ÜBERSPRUNGEN ({e['aktion']}): {src} – {e['grund']}"); return False
    if open_errors(e) and not trotzdem:
        log(f"ÜBERSPRUNGEN (Fehler im Befund, --trotzdem zum Übernehmen): {src}"); [log(f"   {t}") for t in open_errors(e)]; return False
    for k in ("autor", "titel", "jahr"):
        if not e.get(k): log(f"ÜBERSPRUNGEN: '{k}' fehlt in plan.json ({src})"); return False
    if e["modus"] == "serie" and e.get("nummer") is None: log(f"ÜBERSPRUNGEN: 'nummer' fehlt ({src})"); return False
    e["autor"], e["titel"] = safe_name(e["autor"]), safe_name(e["titel"])
    target = target_of(e, lib)
    for d in e["dateien"]:
        p = os.path.join(src, d["quelle"])
        if not os.path.exists(p) or os.path.getsize(p) != d["groesse"]:
            log(f"ABBRUCH: Quelle seit plan verändert: {p} – plan neu erstellen"); return False
    cover = to_jpeg(open(e["cover"], "rb").read()) if e.get("cover") and os.path.exists(e["cover"]) else None
    if not cover and not trotzdem: log(f"ÜBERSPRUNGEN: kein Cover ({src})"); return False
    existing = e.get("bestehend") if e["aktion"] == "ersetzen" else None
    if e["aktion"] == "ersetzen" and not (existing and os.path.isdir(existing)):
        log(f"ABBRUCH: vorhandene Fassung nicht gefunden: {existing}"); return False
    if os.path.exists(target) and os.listdir(target) and os.path.normcase(target) != os.path.normcase(existing or ""):
        log(f"ABBRUCH: Ziel existiert schon und ist nicht als 'ersetzen' geplant: {target}"); return False

    log(f"== {e['autor']} / {album_tag(e)}  ({e['aktion']})")
    # 1. Tags in der Quelle
    album = album_tag(e)
    for d in e["dateien"]:
        write_tags(os.path.join(src, d["quelle"]), {"titel": d["titel"], "autor": e["autor"], "album": album, "track": d["track"],
                                                     "disc": d["disc"], "discs": d.get("discs"), "jahr": e["jahr"], "sprecher": e.get("sprecher", "")}, cover)
    log(f"  {len(e['dateien'])} Dateien getaggt")
    # 2. alte Fassung sichern
    if existing:
        bdir = os.path.join(ctx["backup"], safe_name(f"{e['autor']} - {os.path.basename(existing)}"))
        if os.path.exists(bdir): bdir += time.strftime("_%Y%m%d_%H%M%S")
        os.makedirs(ctx["backup"], exist_ok=True)
        shutil.move(existing, bdir)
        log(f"  alte Fassung gesichert: {existing} -> {bdir}")
    # 3. kopieren mit Größenkontrolle
    os.makedirs(target, exist_ok=True)
    for d in e["dateien"]:
        s, t = os.path.join(src, d["quelle"]), os.path.join(target, d["ziel"])
        os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copyfile(s, t)
        if os.path.getsize(s) != os.path.getsize(t): raise IOError(f"Größe weicht nach dem Kopieren ab: {t}")
    if cover: open(os.path.join(target, "cover.jpg"), "wb").write(cover)
    log(f"  kopiert nach {target}")
    # 4. E-Books
    for f in e["ebooks"]:
        dst = os.path.join(ctx["books"], e["autor"], e["titel"], f"{e['titel']} - {e['autor']}{os.path.splitext(f)[1].lower()}")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst): log(f"  E-Book existiert schon, bleibt in der Quelle: {dst}"); continue
        shutil.move(os.path.join(src, f), dst); log(f"  E-Book -> {dst}")
    # 5. Quelle aufräumen: kopierte Audiodateien und Müll löschen, leere Ordner entfernen
    for d in e["dateien"]: os.remove(os.path.join(src, d["quelle"]))
    for f in e["loeschen"]:
        try: os.remove(os.path.join(src, f))
        except FileNotFoundError: pass
    for dp, dn, fn in sorted(os.walk(src), key=lambda x: -len(x[0])):
        if not os.listdir(dp) and not protected(dp, ctx): os.rmdir(dp)
    if not os.path.exists(src): log(f"  Quelle entfernt: {src}")
    elif os.listdir(src): log(f"  in der Quelle bleibt liegen: {os.listdir(src)}")
    # 6. Abschlussprüfung
    base = re.sub(r"[^\w.-]+", "_", os.path.basename(target))
    res = ca.run_check(target, out=os.path.join(ctx["work"], f"Pruefung_{base}.md"), alle=True, log=lambda s: None)
    log("  Prüfung: " + res["head"][2].replace("**", "") + f"  ({res['out']})")
    return True


# --------------------------------------------------------------------------- Ablauf (auch für die Oberfläche)
def _key(p):
    return os.path.normcase(os.path.realpath(ca.lang(p)))


def protected(path, ctx):
    """Wurzelordner (Downloads, Bibliothek, Backup, Uploads …) werden beim Aufräumen nie entfernt, auch wenn sie leer sind."""
    return _key(path) in ctx.get("schutz", ())


def options(**kw):
    """Optionen wie auf der Kommandozeile; fehlende Werte sind leer."""
    d = dict(autor=None, titel=None, folge=None, jahr=None, sprecher=None, cover=None, bibliothek=None, backup=None,
             offline=False, schnell=False, trotzdem=False)
    d.update({k: v for k, v in kw.items() if v not in ("", None)})
    return argparse.Namespace(**d)


def make_ctx(quelle, args, log=print):
    lib, dl = load_paths()
    lib = ca.lang(os.path.normpath(args.bibliothek or lib))           # erweiterte Schreibweise: lange Pfade unter Windows
    src = ca.lang(os.path.normpath(quelle.strip().strip('"')))
    if dl: dl = ca.lang(os.path.normpath(dl))
    if not os.path.isdir(src): raise FileNotFoundError(f"Quelle nicht gefunden: {ca.kurz(src)}")
    if not os.path.isdir(lib): raise FileNotFoundError(f"Bibliothek nicht gefunden: {ca.kurz(lib)}")
    log_roh = log; log = lambda t: log_roh(ca.kurz(t))
    work = os.path.join(WORK_ROOT, "Import_" + (re.sub(r"[^\w.-]+", "_", os.path.basename(src)) or "Quelle"))
    os.makedirs(work, exist_ok=True)
    backup = ca.lang(args.backup or os.environ.get("HOERBUCH_BACKUP") or os.path.join(dl or os.path.dirname(src), "_Backup"))
    books = ca.lang(os.environ.get("HOERBUCH_BOOKS") or os.path.join(os.path.dirname(lib), "Books"))
    schutz = [lib, backup, books, work] + ([dl] if dl else []) + [p for p in os.environ.get("HOERBUCH_PROTECT", "").split(os.pathsep) if p]
    return src, {"lib": lib, "work": work, "backup": os.path.normpath(backup), "log": log, "books": books,
                 "plan": os.path.join(work, "plan.json"), "schutz": {_key(p) for p in schutz}}


def save_plan(plan, ctx):
    json.dump(plan, open(ctx["plan"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(ctx["work"], "plan.md"), "w", encoding="utf-8").write(plan_md(plan))


PART_RE = re.compile(r"^(.+?)[\s._-]*(?:\b(?:cd|disc|disk|teil|part)\s*)?0*(\d{1,2})$", re.I)


def merge_parts(albums, tree, authors, lib):
    """Geschwisterordner 'Titel - 01', 'Titel - 02' … sind die CDs eines Albums, nicht mehrere Alben.
    Nur wenn die Nummern lückenlos bei 1 beginnen, nichts anderes daneben liegt und es keine Hörspielserie ist."""
    gruppen = {}
    for d, a in albums.items():
        if a["cds"] or a["nested_albums"]: continue
        m = PART_RE.match(clean(os.path.basename(d)))
        if m and norm(m.group(1)) and not re.search(r"\b(folge|episode|fall)\s*$", m.group(1), re.I):
            gruppen.setdefault((os.path.dirname(d), norm(m.group(1))), []).append((int(m.group(2)), d))
    for (parent, _), grp in gruppen.items():
        grp.sort()
        if len(grp) < 2 or [n for n, _ in grp] != list(range(1, len(grp) + 1)) or parent in albums: continue
        innen = {d for _, d in grp}
        if any(d not in innen and os.path.normcase(d).startswith(os.path.normcase(parent) + os.sep) for d in albums): continue
        au = find_author([os.path.basename(parent), os.path.basename(grp[0][1])], authors)
        if au and is_series(os.path.join(lib, au)): continue
        neu = {"files": [], "cds": {}, "others": [f for f in tree.get(parent, ([], []))[1] if not f.lower().endswith(ca.AUDIO)],
               "bad_subdirs": [], "nested_albums": [], "zusammengefasst": len(grp)}
        for n, d in grp:
            sub = os.path.basename(d)
            neu["files"] += [(p, n, sub) for p, _, _ in albums[d]["files"]]
            neu["cds"][sub] = n
            neu["others"] += [os.path.join(sub, f) for f in albums[d]["others"]]
            del albums[d]
        albums[parent] = neu
    return albums


def run_plan(quelle, args, log=print, stop=None):
    """Analysiert die Quelle, schreibt plan.json/plan.md. Rückgabe (plan, ctx)."""
    src, ctx = make_ctx(quelle, args, log)
    ctx["authors"] = library_index(ctx["lib"])
    ctx["src"] = src
    tree, albums = ca.collect(src)
    if not albums: raise ValueError("Keine Audiodateien in der Quelle.")
    merge_parts(albums, tree, ctx["authors"], ctx["lib"])
    if len(albums) > 1 and (args.titel or args.folge is not None or args.cover):
        raise ValueError("Titel/Folge/Cover-Vorgabe gilt nur für ein einzelnes Album, die Quelle enthält mehrere.")
    out = []
    for d, a in sorted(albums.items()):
        if stop and stop(): raise InterruptedError("abgebrochen")
        if a["nested_albums"]: log(f"lose Audiodateien neben Album-Ordnern übersprungen: {d}"); continue
        log(f"Analysiere {d}")
        out.append(analyse(d, a, ctx, args))
    plan = {"quelle": src, "bibliothek": ctx["lib"], "stand": time.strftime("%d.%m.%Y %H:%M"), "alben": out}
    save_plan(plan, ctx)
    return plan, ctx


def run_apply(quelle, args, log=print, plan=None):
    """Führt plan.json (oder den übergebenen, ggf. bearbeiteten Plan) aus. Rückgabe (eingepflegt, gesamt, ctx)."""
    src, ctx = make_ctx(quelle, args, log)
    if plan is None:
        if not os.path.exists(ctx["plan"]): raise FileNotFoundError(f"Kein Plan vorhanden, erst 'plan' ausführen: {ctx['plan']}")
        plan = json.load(open(ctx["plan"], encoding="utf-8"))
    else:
        save_plan(plan, ctx)
    logf = open(os.path.join(ctx["work"], f"protokoll_{time.strftime('%Y-%m-%d_%H%M')}.log"), "a", encoding="utf-8")
    def plog(s):
        log(s); logf.write(s + "\n"); logf.flush()
    try:
        ok = 0
        for e in plan["alben"]:
            try:
                if apply_album(e, ctx, plog, args.trotzdem): ok += 1
            except Exception as ex:
                plog(f"FEHLER bei {e['quelle']}: {type(ex).__name__}: {ex}")
        if os.path.isdir(src) and not os.listdir(src) and not protected(src, ctx): os.rmdir(src)
        plog(f"{ok} von {len(plan['alben'])} Alben eingepflegt.")
    finally:
        logf.close()
    return ok, len(plan["alben"]), ctx


def summary_lines(e):
    L = [f"{e['autor']} / {album_tag(e)}  ->  {e['aktion'].upper()}: {e['grund']}", f"  Ziel {ca.kurz(e['ziel'])}",
         f"  {len(e['dateien'])} Dateien, {hms(e['laufzeit'])}, Jahr {e['jahr'] or '?'} ({e['jahr_quelle']}), Sprecher {e['sprecher'] or '-'}, Titel {e['titel_modus']}, "
         f"Cover {next((c['quelle'] + ' ' + str(c['px'][0]) + 'px' for c in e['cover_kandidaten'] if c.get('gewaehlt')), 'KEINS')}"]
    if e["vergleich"]: L.append(f"  vorhanden: {e['vergleich']['dateien']} Dateien, {hms(e['vergleich']['laufzeit'])}, {'/'.join(e['vergleich']['formate'])}, {e['vergleich']['bitrate']} kbit/s")
    L += ["  FEHLER: " + t for t in e["befund"]["fehler"]] + ["  Hinweis: " + t for t in e["befund"]["hinweise"]]
    return L


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Hörbücher aus Downloads prüfen und nach Konvention in die Bibliothek einpflegen.")
    ap.add_argument("quelle"); ap.add_argument("phase", choices=["plan", "apply"])
    ap.add_argument("--autor"); ap.add_argument("--titel"); ap.add_argument("--folge", type=int)
    ap.add_argument("--jahr"); ap.add_argument("--sprecher"); ap.add_argument("--cover", help="Bilddatei oder URL")
    ap.add_argument("--bibliothek", help="Audiobooks-Ordner (Standard aus pfade.txt)")
    ap.add_argument("--backup", help="Ordner für alte Fassungen (Standard <Downloads>/_Backup)")
    ap.add_argument("--offline", action="store_true", help="keine iTunes-Abfrage")
    ap.add_argument("--schnell", action="store_true", help="Dateien nicht auf Defekte durchlesen")
    ap.add_argument("--trotzdem", action="store_true", help="apply: auch Alben mit Fehlern im Befund übernehmen")
    args = ap.parse_args()
    log = lambda s: print(s, flush=True)
    try:
        if args.phase == "plan":
            plan, ctx = run_plan(args.quelle, args, log)
            for e in plan["alben"]: print("\n" + "\n".join(summary_lines(e)))
            print(f"\nPlan: {ctx['plan']}\nBericht: {os.path.join(ctx['work'], 'plan.md')}\nCover/Kontaktabzug: {ctx['work']}")
        else:
            run_apply(args.quelle, args, log)
    except (FileNotFoundError, ValueError) as ex:
        sys.exit(str(ex))


if __name__ == "__main__":
    main()
