"""Was den Bereichen untereinander noch fehlte:
  - Serienfolgen aus den Downloads einsortieren (<Bibliothek>/<Gruppe>/<Serie>/<Staffel>/<Serie> S01E02 <Titel>.ext)
  - den Bestand von Serien und Filmen auf Namen und Struktur prüfen (liest nur)
  - Hörbücher: Bitrate und Covergröße je Album erfassen, damit eine Mindestqualität geprüft werden kann"""
import os, re, io, json, time, datetime, collections

import config as C
import filme as FI
import serien as SE

SKIP = lambda n: n.startswith((".", "@", "#", "$")) or n.lower() in ("thumbs.db", "desktop.ini")
RESTE = (".teil", ".ersatz", ".umbau-tmp", ".part", ".tmp", ".!qb", ".crdownload")
NEBEN = FI.BEIWERK + (".jpg", ".jpeg", ".png", ".webp", ".nfo", ".txt", ".xml", ".json")
_mem = {}


def _cached(key, ttl, fn, neu=False):
    x = _mem.get(key)
    if x and not neu and time.time() - x[0] < ttl: return x[1]
    v = fn(); _mem[key] = (time.time(), v)
    return v


def vergessen():
    _mem.clear()


# --------------------------------------------------------------------------- Serien: Bestand lesen
def folge(name):
    """(Staffel, [Episoden], Anfang, Ende des Treffers) aus einem Dateinamen, sonst None."""
    m = SE.EP.search(name)
    if m: return int(m.group(1)), [int(e) for e in re.findall(r"E(\d{1,3})", m.group(2), re.I)], m.start(), m.end()
    m = re.search(r"(?<![\dx])(\d{1,2})x(\d{2,3})(?!\d)", name)
    if m and not re.search(r"\d{3,4}x\d{3,4}", name): return int(m.group(1)), [int(m.group(2))], m.start(), m.end()
    return None


def staffel_nr(ordner, serie=""):
    """Staffelnummer eines Ordnernamens ('S08', 'Season 8', 'Staffel 8', '<Serie> S8'), sonst None."""
    n = ordner
    if serie and n.lower().startswith(serie.lower()): n = n[len(serie):]
    m = re.fullmatch(r"\s*(?:s|season|staffel)\s*0*(\d{1,3})\s*", n, re.I)
    return int(m.group(1)) if m else None


def serien_bestand(neu=False):
    """Alle Serien mit Staffelordnern und Dateien. {key: {...}}"""
    def lesen():
        lib, out = C.CATEGORIES["serien"]["lib"], {}
        if not os.path.isdir(lib): return out
        for g in sorted(os.scandir(lib), key=lambda e: e.name.lower()):
            if not g.is_dir() or SKIP(g.name): continue
            for s in sorted(os.scandir(g.path), key=lambda e: e.name.lower()):
                if SKIP(s.name): continue
                if not s.is_dir():
                    out.setdefault("", {"name": "", "gruppe": "", "pfad": lib, "staffeln": {}, "ordner": [], "dateien": [], "lose_in_gruppe": []})["lose_in_gruppe"].append(os.path.join(g.name, s.name))
                    continue
                e = {"name": s.name, "gruppe": g.name, "pfad": s.path, "staffeln": {}, "ordner": [], "dateien": []}
                for dp, dn, fn in os.walk(s.path):
                    dn[:] = sorted(d for d in dn if not SKIP(d))
                    rel = os.path.relpath(dp, s.path)
                    if rel != "." and os.sep not in rel:
                        nr = staffel_nr(rel, s.name); e["ordner"].append((rel, nr))
                        if nr is not None: e["staffeln"].setdefault(nr, rel)
                    for f in sorted(fn):
                        if SKIP(f): continue
                        e["dateien"].append(os.path.join("" if rel == "." else rel, f))
                out[SE._key(s.name)] = e
        return out
    return _cached("serien", 180, lesen, neu)


def gruppen():
    lib = C.CATEGORIES["serien"]["lib"]
    try:
        return sorted(e.name for e in os.scandir(lib) if e.is_dir() and not SKIP(e.name))
    except OSError:
        return []


# --------------------------------------------------------------------------- Serien einsortieren
def _sauber(t):
    t = re.sub(r"[._]+", " ", t) if " " not in t.strip() else t.replace("_", " ")
    return re.sub(r"\s+", " ", t).strip(" -.")


def _titel(rest):
    """Episodentitel aus dem Rest des Dateinamens: bis zum ersten Release-Kürzel."""
    t = _sauber(rest)
    cut = re.search(rf"(?:^|[\s\(\[-])(?:{FI.TAGS}|\d{{3,4}}p)(?=$|[\s\)\]-])", t, re.I)
    if cut: t = t[:cut.start()]
    return re.sub(r"\s*[\(\[][^\)\]]*$", "", t).strip(" -.")


def serie_finden(name, bestand):
    k = SE._key(name)
    if not k: return None
    if k in bestand: return bestand[k]
    k2 = SE._key(re.sub(r"\s*[\(\[]?(?:19|20)\d{2}[\)\]]?\s*$", "", name))      # 'Serie 2019' -> 'Serie'
    if k2 and k2 in bestand: return bestand[k2]
    kand = [v for kk, v in bestand.items() if kk and len(min(kk, k, key=len)) >= 5 and (kk.startswith(k) or k.startswith(kk))]
    return kand[0] if len(kand) == 1 else None


def staffel_ordner(s, nr):
    """Ordner für eine Staffel: den vorhandenen, sonst im Stil der Serie, sonst 'S01'."""
    if s and nr in s["staffeln"]: return s["staffeln"][nr]
    stil = next((o for o, n in (s["ordner"] if s else []) if n is not None), "")
    if re.match(r"season", stil, re.I): return f"Season {nr}"
    if re.match(r"staffel", stil, re.I): return f"Staffel {nr}"
    if s and stil.lower().startswith(s["name"].lower()): return f"{s['name']} S{nr}"
    return f"S{nr:02d}" if not stil or re.fullmatch(r"[sS]\d{2,}", stil) else f"S{nr}"


def folgen_name(serie, staffel, episoden, titel, ext):
    nr = f"S{staffel:02d}" + "".join(f"E{e:02d}" for e in episoden)
    return FI.safe_name(f"{serie} {nr} {titel or ''}") + ext.lower()


def serien_ziel(gruppe, serie, staffel, episoden, titel, ext):
    """(Zielpfad, Serienordner bekannt?) – prüft Eingaben."""
    if gruppe not in gruppen(): raise ValueError(f"Gruppe unbekannt: {gruppe}")
    serie = FI.safe_name(serie or "")
    if not serie: raise ValueError("Serienname fehlt")
    try:
        staffel = int(staffel); episoden = [int(e) for e in episoden]
    except (TypeError, ValueError):
        raise ValueError("Staffel oder Episode ist keine Zahl")
    if not (0 <= staffel <= 99) or not episoden or any(not (0 <= e <= 999) for e in episoden): raise ValueError("Staffel oder Episode fehlt")
    b = serien_bestand().get(SE._key(serie))
    if b and b["gruppe"] != gruppe: b = None
    name = b["name"] if b else serie                    # Schreibweise des vorhandenen Ordners behalten
    return os.path.join(C.CATEGORIES["serien"]["lib"], gruppe, name, staffel_ordner(b, staffel), folgen_name(name, staffel, episoden, FI.safe_name(titel or ""), ext)), bool(b)


def serien_quellen(wurzeln, ohne=()):
    """Videodateien mit Folgennummer in den Downloads (bis drei Ebenen tief), mit Vorschlag und vorhandener Fassung."""
    bestand = serien_bestand()
    lib = C.CATEGORIES["serien"]["lib"]
    out, gesehen = [], set()
    ohne = [os.path.normcase(os.path.normpath(o)) for o in ohne]

    def scan(d, tiefe):
        if os.path.normcase(os.path.normpath(d)) in ohne: return
        try:
            entries = sorted(os.scandir(d), key=lambda e: e.name.lower())
        except OSError:
            return
        for e in entries:
            if SKIP(e.name) or e.name.startswith("_"): continue
            if e.is_dir():
                if tiefe < 3: scan(e.path, tiefe + 1)
                continue
            if not e.name.lower().endswith(FI.VIDEO) or e.path in gesehen: continue
            f = folge(e.name)
            if not f: continue
            gesehen.add(e.path)
            st, eps, a, z = f
            stem = os.path.splitext(e.name)[0]
            roh = _sauber(stem[:a]) or _sauber(os.path.basename(d) if tiefe else "")
            s = serie_finden(roh, bestand)
            if not s and tiefe:                           # Dateiname ohne Serie: der Ordner darüber heißt oft so
                s = serie_finden(_sauber(re.sub(r"[\s._-]*(s\d{1,2}|staffel\s*\d+|season\s*\d+).*$", "", os.path.basename(d), flags=re.I)), bestand)
            titel = _titel(stem[z:])
            da = []
            if s:
                for rel in s["dateien"]:
                    if not rel.lower().endswith(FI.VIDEO): continue
                    g = folge(os.path.basename(rel))
                    if g and g[0] == st and set(g[1]) & set(eps):
                        p = os.path.join(s["pfad"], rel)
                        try: gr = os.path.getsize(p)
                        except OSError: gr = 0
                        da.append({"name": os.path.relpath(p, lib).replace(os.sep, "/"), "pfad": p, "groesse": gr, "bild": FI.bildinfo(p)})
            hinweise = [v for k, v in FI.SCHLECHT.items() if k in _sauber(stem[z:]).lower().replace("-", " ").split()]
            out.append({"pfad": e.path, "name": e.name, "groesse": e.stat().st_size, "bild": FI.bildinfo(e.path), "bestand": da, "hinweise": hinweise,
                        "serie": s["name"] if s else roh, "bekannt": bool(s), "gruppe": s["gruppe"] if s else "", "staffel": st, "episoden": eps, "titel": titel,
                        "ziel": os.path.join(s["gruppe"], s["name"], staffel_ordner(s, st), folgen_name(s["name"], st, eps, titel, os.path.splitext(e.name)[1])).replace(os.sep, "/") if s else ""})
    for w in wurzeln: scan(w, 0)
    out.sort(key=lambda x: (x["serie"].lower(), x["staffel"], x["episoden"]))
    return out


def serien_backup(alt):
    lib = os.path.normpath(C.CATEGORIES["serien"]["lib"])
    rel = os.path.relpath(alt, lib) if os.path.normpath(alt).startswith(lib + os.sep) else os.path.basename(alt)
    p = os.path.join(C.FILM_DOWNLOADS_DIR, "_Backup", "Ersetzt", "Serien", rel)
    stamm, ext = os.path.splitext(p); n = 1
    while os.path.exists(p):
        n += 1; p = f"{stamm} ({n}){ext}"
    return p


def serien_verschieben(quelle, dst, ersetzt="", backup=True, log=print, stop=lambda: False):
    """Wie beim Film: erst vollständig kopieren, dann die alte Fassung ins Backup (oder löschen), zuletzt die Quelle entfernen."""
    if not os.path.isfile(quelle): raise RuntimeError(f"Quelle nicht gefunden: {quelle}")
    if ersetzt and not os.path.isfile(ersetzt): raise RuntimeError(f"Zu ersetzende Fassung nicht gefunden: {ersetzt}")
    gleich = bool(ersetzt) and os.path.normcase(os.path.abspath(ersetzt)) == os.path.normcase(os.path.abspath(dst))
    if os.path.exists(dst) and not gleich: raise RuntimeError(f"Ziel existiert bereits: {dst}")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    log(f"Quelle: {quelle}"); log(f"Ziel:   {dst}")
    neu, sicher = (dst + ".ersatz" if gleich else dst), ""
    try:
        FI._kopieren(quelle, neu, log, stop)
        if ersetzt:
            if backup:
                sicher = serien_backup(ersetzt); os.makedirs(os.path.dirname(sicher), exist_ok=True)
                FI._uebertragen(ersetzt, sicher, lambda s: None, stop); log(f"Backup der bisherigen Fassung: {sicher}")
            else:
                os.remove(ersetzt); log(f"Bisherige Fassung gelöscht: {ersetzt}")
        if gleich: os.replace(neu, dst)
    except Exception:
        if gleich and os.path.exists(neu):
            try: os.remove(neu)
            except OSError: pass
        raise
    os.remove(quelle)
    _mem.pop("serien", None)
    return {"ziel": dst, "backup": sicher}


# --------------------------------------------------------------------------- Bestand prüfen (liest nur)
ARTEN_SERIEN = [("doppelt", "Folge doppelt vorhanden"), ("falsche_staffel", "Folge liegt im falschen Staffelordner"), ("ohne_nummer", "Datei ohne Folgennummer"),
                ("lose", "Datei nicht in einem Staffelordner"), ("staffelordner", "Staffelordner anders benannt"), ("schreibweise", "Dateiname weicht vom Serienordner ab"),
                ("reste", "Reste und leere Dateien"), ("leer", "Leerer Ordner")]
ARTEN_FILME = [("doppelt", "Film doppelt vorhanden"), ("ohne_jahr", "Name ohne „Titel (Jahr)“"), ("kuerzel", "Release-Kürzel im Namen"), ("verwaist", "Untertitel ohne Film"),
               ("reste", "Reste und leere Dateien"), ("fremd", "Andere Dateien"), ("leer", "Leerer Ordner")]


def _rest(pfad, name):
    if name.lower().endswith(RESTE) or ".tonspur." in name.lower(): return True
    if name.lower().endswith(FI.VIDEO):
        try: return os.path.getsize(pfad) == 0
        except OSError: return False
    return False


def serien_pruefen(neu=False):
    def lesen():
        b = serien_bestand(True)
        bef, dateien = [], 0
        add = lambda s, art, text, ds: bef.append({"art": art, "kopf": s["name"], "gruppe": s["gruppe"], "text": text, "dateien": sorted(ds)[:200], "anzahl": len(ds)})
        for k, s in b.items():
            if not k:
                if s.get("lose_in_gruppe"): bef.append({"art": "lose", "kopf": "(ohne Serienordner)", "gruppe": "", "text": "Dateien direkt im Gruppenordner", "dateien": s["lose_in_gruppe"][:200], "anzahl": len(s["lose_in_gruppe"])})
                continue
            vids = [d for d in s["dateien"] if d.lower().endswith(FI.VIDEO)]
            dateien += len(vids)
            eps, ohne, lose, falsch, schreib, reste = collections.defaultdict(list), [], [], [], [], []
            hat_staffeln = any(n is not None for _, n in s["ordner"])
            for d in s["dateien"]:
                if _rest(os.path.join(s["pfad"], d), d): reste.append(d)
            for d in vids:
                if d in reste: continue
                name = os.path.basename(d); f = folge(name)
                ordner = d.split(os.sep)[0] if os.sep in d else ""
                if not f:
                    ohne.append(d); continue
                for e in f[1]: eps[(f[0], e)].append(d)
                if not ordner:
                    if hat_staffeln: lose.append(d)
                else:
                    nr = staffel_nr(ordner, s["name"])
                    if nr is not None and nr != f[0]: falsch.append(d)
                vorn = _sauber(os.path.splitext(name)[0][:f[2]])
                if vorn and (SE._key(vorn) != SE._key(s["name"]) or ("." in name[:f[2]].strip(". ") and " " not in name[:f[2]])): schreib.append(d)
            doppelt = sorted({d for ds in eps.values() if len(ds) > 1 for d in ds})
            if doppelt: add(s, "doppelt", f"{sum(1 for ds in eps.values() if len(ds) > 1)} Folgen liegen mehrfach vor", doppelt)
            if falsch: add(s, "falsche_staffel", "Staffel im Dateinamen passt nicht zum Ordner", falsch)
            if ohne: add(s, "ohne_nummer", "ohne S01E02 im Namen – Plex kann sie keiner Folge zuordnen", ohne)
            if lose: add(s, "lose", "liegen neben den Staffelordnern", lose)
            abw = [o for o, n in s["ordner"] if n is None or not re.fullmatch(r"S\d{2,}", o)]
            leer = [o for o, n in s["ordner"] if not any(d.startswith(o + os.sep) for d in s["dateien"])]
            abw = [o for o in abw if o not in leer]
            if abw and hat_staffeln: add(s, "staffelordner", "nicht im Muster „S01“", abw)
            if schreib: add(s, "schreibweise", "Serienname in der Datei anders geschrieben als der Ordner (z. B. mit Punkten)", schreib)
            if reste: add(s, "reste", "unvollständige oder leere Dateien", reste)
            if leer: add(s, "leer", "Ordner ohne Dateien", leer)
            if not s["dateien"]: add(s, "leer", "Serienordner ohne Dateien", [s["name"]])
        return {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "einheiten": len([k for k in b if k]), "dateien": dateien, "arten": ARTEN_SERIEN,
                "zaehler": dict(collections.Counter(x["art"] for x in bef)), "befunde": bef}
    return _cached("serien_pruefen", 600, lesen, neu)


def filme_pruefen(neu=False):
    def lesen():
        lib = C.CATEGORIES["filme"]["lib"]
        bef, filme = [], []                              # filme: (kategorie, rel, titel-key, jahr)
        add = lambda art, kopf, text, ds, gruppe="": bef.append({"art": art, "kopf": kopf, "gruppe": gruppe, "text": text, "dateien": sorted(ds)[:200], "anzahl": len(ds)})
        for kat in FI.kategorien():
            wurzel = os.path.join(lib, kat)
            ohne, kuerzel, verwaist, reste, fremd, leer = [], [], [], [], [], []
            for dp, dn, fn in os.walk(wurzel):
                dn[:] = sorted(d for d in dn if not SKIP(d))
                tiefe = 0 if dp == wurzel else os.path.relpath(dp, wurzel).count(os.sep) + 1
                if tiefe >= 2: dn[:] = []
                fn = [f for f in fn if not SKIP(f)]
                if dp != wurzel and not fn and not dn: leer.append(os.path.relpath(dp, wurzel))
                stems = {os.path.splitext(f)[0].lower() for f in fn if f.lower().endswith(FI.VIDEO)}
                for f in sorted(fn):
                    rel = os.path.relpath(os.path.join(dp, f), wurzel)
                    if _rest(os.path.join(dp, f), f): reste.append(rel); continue
                    if f.lower().endswith(FI.VIDEO):
                        stem = os.path.splitext(f)[0]
                        m = re.match(r"(.+?) \(((?:19|20)\d{2})\)", stem)
                        g = FI.erkennen(f)
                        rest = stem[m.end():] if m else ""
                        if not m: ohne.append(rel)
                        elif re.search(rf"(?:^|[\s.\(\[-])(?:{FI.TAGS}|\d{{3,4}}p)(?=$|[\s.\)\]-])", rest, re.I): kuerzel.append(rel)
                        elif rest and not re.fullmatch(r"(?: \{[^}]*\})?(?: - .+)?", rest): ohne.append(rel)
                        filme.append((kat, rel, FI._key(m.group(1) if m else g["titel"]), m.group(2) if m else g["jahr"]))
                    elif f.lower().endswith(FI.BEIWERK):
                        s = os.path.splitext(f)[0].lower()
                        if not any(s == v or s.startswith(v + ".") or s.startswith(v + "_") or s.startswith(v + " ") for v in stems): verwaist.append(rel)
                    elif not f.lower().endswith(NEBEN):
                        fremd.append(rel)
            if ohne: add("ohne_jahr", kat, "Plex ordnet Filme am sichersten über „Titel (Jahr)“ zu – unter „Struktur umbauen“ lässt sich das angleichen", ohne)
            if kuerzel: add("kuerzel", kat, "Kürzel wie 1080p oder German hinter dem Jahr", kuerzel)
            if verwaist: add("verwaist", kat, "kein Film mit gleichem Namen im selben Ordner", verwaist)
            if reste: add("reste", kat, "unvollständige oder leere Dateien", reste)
            if fremd: add("fremd", kat, "weder Film noch Untertitel, Bild oder Info-Datei", fremd)
            if leer: add("leer", kat, "Ordner ohne Dateien", leer)
        gleich = collections.defaultdict(list)
        for kat, rel, k, jahr in filme:
            if k: gleich[(k, jahr)].append(f"{kat}/{rel}".replace(os.sep, "/"))
        for (k, jahr), ds in sorted(gleich.items()):
            if len(ds) > 1: add("doppelt", os.path.splitext(os.path.basename(ds[0]))[0], "gleicher Titel und gleiches Jahr mehrfach in der Bibliothek", ds)
        return {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "einheiten": len(filme), "dateien": len(filme), "arten": ARTEN_FILME,
                "zaehler": dict(collections.Counter(x["art"] for x in bef)), "befunde": bef}
    return _cached("filme_pruefen", 600, lesen, neu)


# --------------------------------------------------------------------------- Hörbücher: Bitrate und Cover je Album
HQ_FILE = os.path.join(C.DATA_DIR, "hoerbuch_qualitaet.json")


def hq_laden():
    try:
        return json.load(open(HQ_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        return {"zeit": "", "alben": []}


def hq_einlesen(find_cover, cover_bytes, log=print, stop=lambda: False):
    """Alle Alben durchgehen: Bitrate aus bis zu drei Dateien, Covergröße aus Bilddatei oder eingebettetem Bild."""
    import mutagen
    from PIL import Image
    import check_audiobooks as ca
    lib = C.CATEGORIES["hoerbuecher"]["lib"]
    log("Ordner einlesen …")
    tree, alben = ca.collect(lib)
    out, n = [], 0
    for pfad in sorted(alben):
        if stop(): raise InterruptedError
        a = alben[pfad]; files = [f[0] for f in a["files"]]
        probe = [files[0]] + ([files[len(files) // 2]] if len(files) > 2 else []) + ([files[-1]] if len(files) > 1 else [])
        raten, fmt = [], ""
        for f in probe:
            try:
                m = mutagen.File(f)
                if m is not None and getattr(m.info, "bitrate", 0): raten.append(m.info.bitrate / 1000)
                fmt = fmt or os.path.splitext(f)[1][1:].lower()
            except Exception:
                pass
        cover, art = [0, 0], ""
        try:
            c = find_cover(pfad)
            if c:
                raw = open(c[1], "rb").read() if c[0] == "datei" else cover_bytes(c[1])
                if raw:
                    cover, art = list(Image.open(io.BytesIO(raw)).size), c[0]
        except Exception:
            pass
        rel = os.path.relpath(pfad, lib).replace(os.sep, "/")
        teile = rel.split("/")
        out.append({"pfad": pfad, "rel": rel, "autor": teile[0] if len(teile) > 1 else "", "album": teile[-1], "dateien": len(files),
                    "kbit": round(sum(raten) / len(raten)) if raten else 0, "format": fmt, "cover": cover, "cover_art": art})
        n += 1
        if n % 50 == 0: log(f"  {n} von {len(alben)} Alben")
    d = {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "alben": out}
    tmp = HQ_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False)
    os.replace(tmp, HQ_FILE)
    log(f"Fertig: {len(out)} Alben erfasst.")
    return {"alben": len(out)}
