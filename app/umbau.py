"""Film-Bibliothek umbauen: zwischen 'eine Datei je Film' (Kategorie/Titel (Jahr).ext) und 'ein Ordner je Film'
(Kategorie/Titel (Jahr)/Titel (Jahr).ext) wechseln und Namen vereinheitlichen.
Es wird nur umbenannt/verschoben (kein Kopieren, kein Löschen, kein Überschreiben). Jeder Lauf schreibt ein Protokoll,
mit dem er sich vollständig zurücknehmen lässt."""
import os, re, json, datetime

import config as C
import filme as FI

LOG_DIR = os.path.join(C.DATA_DIR, "umbau")
SKIP = lambda n: n.startswith((".", "@", "#", "$")) or n.lower() in ("thumbs.db", "desktop.ini")


VORSCHLAG = "Name neu gebildet – bitte prüfen"


def vorschlag(stem):
    """Sauberer Name für unsaubere Schreibweisen: Jahr ohne/mit offener Klammer, Anhängsel hinter dem Jahr, Release-Namen mit Punkten."""
    m = re.search(r"[\(\[]\s*((?:19|20)\d{2})\s*[\)\]]?", stem)
    if m and stem[:m.start()].strip():
        titel = re.sub(r"\s+", " ", stem[:m.start()]).strip()
        rest = re.sub(r"(?i)\.?\b[hx]\.?2\d{2}\b", "", stem[m.end():])              # Codec-Kürzel (h264, x265, auch vertippt h246)
        rest = re.sub(r"\s+", " ", re.sub(r"[\(\)\[\]]", " ", rest)).strip(" .-_")
        return f"{titel} ({m.group(1)})" + (f" {{{rest}}}" if rest else "")
    g = FI.erkennen(stem + ".x")
    if g["titel"] and g["jahr"]: return f"{FI.safe_name(g['titel'])} ({g['jahr']})"
    return None


def namen(stem):
    """Vereinheitlichter Name aus einem Datei- oder Ordnernamen: ('Titel (Jahr) {Zusatz}', Hinweis). Ohne Jahr bleibt der Name."""
    zusatz = ""
    m = re.search(r"\s*\{([^}]*)\}\s*$", stem)
    if m: zusatz, stem = m.group(1).strip(), stem[:m.start()]
    m = re.search(r"\s*[\(\[]\s*((?:19|20)\d{2})\s*[\)\]]\s*$", stem)
    if not m:
        v = vorschlag(stem)
        if v: return v + (f" {{{zusatz}}}" if zusatz and "{" not in v else ""), VORSCHLAG
        return stem.strip() + (f" {{{zusatz}}}" if zusatz else ""), "Jahr fehlt im Namen"
    titel = re.sub(r"\s+", " ", stem[:m.start()]).strip()          # Punkte und Unterstriche gehören zum Titel (R.E.D., 28 Days Later...)
    if not titel: return stem.strip(), "Titel nicht erkennbar"
    return f"{titel} ({m.group(1)})" + (f" {{{zusatz}}}" if zusatz else ""), ""


def _beiwerk(stem, dateien):
    """Dateien, die zum Film gehören: gleicher Namensanfang, danach Punkt/Strich/Unterstrich (Untertitel, nfo, -poster.jpg)."""
    low = stem.lower()
    return [f for f in dateien if not f.lower().endswith(FI.VIDEO) and f.lower().startswith(low) and f[len(stem):len(stem) + 1] in (".", "-", "_")]


def plan(kategorien, ziel, vereinheitlichen=True, eigene=None):
    """Vorschau: Liste der Umbenennungen und der übersprungenen Einträge. Ändert nichts."""
    if ziel not in ("ordner", "flach"): raise ValueError("Zielstruktur unbekannt")
    lib = C.CATEGORIES["filme"]["lib"]
    zuege, uebersprungen, passt = [], [], 0
    belegt = set()
    eigene = eigene or {}
    offen = []                                  # passen in die Struktur, haben aber kein Jahr im Namen

    def name_fuer(schluessel, stem):
        """Name für einen Film: eigene Eingabe aus der Vorschau > vereinheitlichter Name > unverändert."""
        e = FI.safe_name(str(eigene.get(schluessel) or "")).rstrip(". ")
        if e: return e, ""
        return namen(stem) if vereinheitlichen else (stem, "")

    def frei(p):
        k = os.path.normcase(p)
        return k not in belegt and not os.path.exists(p)

    for kat in kategorien:
        if kat not in FI.kategorien(): raise ValueError(f"Kategorie unbekannt: {kat}")
        kdir = os.path.join(lib, kat)
        eintraege = sorted(os.scandir(kdir), key=lambda e: e.name.lower())
        dateien = [e.name for e in eintraege if e.is_file() and not SKIP(e.name)]
        rel = lambda p: os.path.relpath(p, lib)
        # ---- einzelne Dateien direkt in der Kategorie
        for f in dateien:
            if not f.lower().endswith(FI.VIDEO): continue
            stem, ext = os.path.splitext(f)
            neu, hinweis = name_fuer(rel(os.path.join(kdir, f)), stem)
            bei = _beiwerk(stem, dateien)
            if ziel == "ordner" and neu.endswith((".", " ")):
                uebersprungen.append({"pfad": rel(os.path.join(kdir, f)), "grund": "Ordnernamen dürfen unter Windows nicht auf Punkt oder Leerzeichen enden"}); continue
            zdir = os.path.join(kdir, neu) if ziel == "ordner" else kdir
            paare = [(os.path.join(kdir, f), os.path.join(zdir, neu + ext.lower()))]
            paare += [(os.path.join(kdir, b), os.path.join(zdir, neu + b[len(stem):])) for b in bei]
            paare = [(a, b) for a, b in paare if a != b]
            if not paare:
                passt += 1
                if hinweis: offen.append({"film": neu, "hinweis": hinweis, "schluessel": rel(os.path.join(kdir, f)), "zuege": []})
                continue
            if ziel == "ordner" and os.path.isdir(zdir) and os.listdir(zdir):
                uebersprungen.append({"pfad": rel(paare[0][0]), "grund": f"Ordner „{neu}“ existiert schon und ist nicht leer"}); continue
            nur_gross = all(os.path.normcase(a) == os.path.normcase(b) for a, b in paare)
            if not nur_gross and not all(frei(b) or os.path.normcase(a) == os.path.normcase(b) for a, b in paare):
                uebersprungen.append({"pfad": rel(paare[0][0]), "grund": "Ziel existiert bereits"}); continue
            for a, b in paare: belegt.add(os.path.normcase(b))
            zuege.append({"film": neu, "hinweis": hinweis, "schluessel": rel(os.path.join(kdir, f)), "zuege": [[rel(a), rel(b)] for a, b in paare]})
        # ---- Ordner je Film
        for e in eintraege:
            if not e.is_dir() or SKIP(e.name): continue
            inhalt = [x for x in os.scandir(e.path) if not SKIP(x.name)]
            videos = [x.name for x in inhalt if x.is_file() and x.name.lower().endswith(FI.VIDEO)]
            if not videos:
                uebersprungen.append({"pfad": rel(e.path), "grund": "Ordner ohne Videodatei"}); continue
            neu, hinweis = name_fuer(rel(e.path), e.name)
            # Ein Ordner ohne Jahr im Namen, dessen Dateien selbst wie Filme heißen, ist ein Sammelordner (z. B. "Unsortiert"), kein Filmordner
            if not re.search(r"[\(\[](?:19|20)\d{2}[\)\]]", e.name) and any(re.search(r"[\(\[](?:19|20)\d{2}[\)\]]", v) for v in videos):
                uebersprungen.append({"pfad": rel(e.path), "grund": f"Sammelordner mit {len(videos)} Film(en) – wird nicht angefasst"}); continue
            if len(videos) > 1 or any(x.is_dir() for x in inhalt):
                if ziel == "flach":
                    uebersprungen.append({"pfad": rel(e.path), "grund": "mehrere Videos oder Unterordner (Extras, Teile) – bleibt als Ordner"}); continue
                if neu != e.name and frei(os.path.join(kdir, neu)):
                    belegt.add(os.path.normcase(os.path.join(kdir, neu)))
                    zuege.append({"film": neu, "hinweis": "mehrere Videos – nur der Ordner wird umbenannt", "zuege": [[rel(e.path), rel(os.path.join(kdir, neu))]]})
                else:
                    passt += 1
                continue
            v = videos[0]; stem, ext = os.path.splitext(v)
            namen_im_ordner = [x.name for x in inhalt if x.is_file()]
            bei = _beiwerk(stem, namen_im_ordner)
            fremd = [n for n in namen_im_ordner if n != v and n not in bei]
            if ziel == "flach":
                if fremd:
                    uebersprungen.append({"pfad": rel(e.path), "grund": "weitere Dateien im Ordner (" + ", ".join(fremd[:3]) + ") – bleibt als Ordner"}); continue
                paare = [(os.path.join(e.path, v), os.path.join(kdir, neu + ext.lower()))]
                paare += [(os.path.join(e.path, b), os.path.join(kdir, neu + b[len(stem):])) for b in bei]
                if not all(frei(b) for _, b in paare):
                    uebersprungen.append({"pfad": rel(e.path), "grund": "Ziel existiert bereits"}); continue
                for _, b in paare: belegt.add(os.path.normcase(b))
                zuege.append({"film": neu, "hinweis": hinweis, "schluessel": rel(e.path), "zuege": [[rel(a), rel(b)] for a, b in paare], "leer": rel(e.path)})
            else:
                paare = []                                              # erst Dateien im Ordner umbenennen, dann den Ordner selbst
                if stem != neu:
                    paare += [(os.path.join(e.path, v), os.path.join(e.path, neu + ext.lower()))]
                    paare += [(os.path.join(e.path, b), os.path.join(e.path, neu + b[len(stem):])) for b in bei]
                if e.name != neu:
                    if not frei(os.path.join(kdir, neu)) and os.path.normcase(e.name) != os.path.normcase(neu):
                        uebersprungen.append({"pfad": rel(e.path), "grund": "Ziel existiert bereits"}); continue
                    belegt.add(os.path.normcase(os.path.join(kdir, neu)))
                    paare.append((e.path, os.path.join(kdir, neu)))
                if not paare: passt += 1; continue
                zuege.append({"film": neu, "hinweis": hinweis, "schluessel": rel(e.path), "zuege": [[rel(a), rel(b)] for a, b in paare]})
    return {"ziel": ziel, "kategorien": list(kategorien), "vereinheitlichen": vereinheitlichen, "filme": zuege, "uebersprungen": uebersprungen, "passt": passt, "offen": offen,
            "ohne_jahr": sum(1 for z in zuege + offen if z["hinweis"] == "Jahr fehlt im Namen"), "vorschlaege": sum(1 for z in zuege if z["hinweis"] == VORSCHLAG)}


def _rename(a, b):
    """Umbenennen ohne Überschreiben; reine Änderung der Groß-/Kleinschreibung über einen Zwischennamen."""
    if os.path.normcase(a) == os.path.normcase(b):
        tmp = a + ".umbau-tmp"; os.rename(a, tmp); os.rename(tmp, b); return
    if os.path.exists(b): raise RuntimeError(f"Ziel existiert bereits: {b}")
    os.makedirs(os.path.dirname(b), exist_ok=True)
    os.rename(a, b)


def anwenden(p, log=print, stop=lambda: False):
    """Plan ausführen. Bricht beim ersten Fehler ab; das Protokoll enthält genau das, was schon geschehen ist."""
    lib = C.CATEGORIES["filme"]["lib"]
    os.makedirs(LOG_DIR, exist_ok=True)
    name = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".json"
    prot = {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "ziel": p["ziel"], "kategorien": p["kategorien"], "bibliothek": lib,
            "zuege": [], "leer": [], "zurueckgenommen": False}

    def sichern():
        tmp = os.path.join(LOG_DIR, name + ".tmp")
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(prot, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, os.path.join(LOG_DIR, name))
    fertig = 0
    try:
        for i, f in enumerate(p["filme"]):
            if stop(): log("Abgebrochen – bereits Umbenanntes steht im Protokoll und lässt sich zurücknehmen."); break
            for a, b in f["zuege"]:
                _rename(os.path.join(lib, a), os.path.join(lib, b)); prot["zuege"].append([a, b])
            if f.get("leer"):
                d = os.path.join(lib, f["leer"])
                if os.path.isdir(d) and not os.listdir(d): os.rmdir(d); prot["leer"].append(f["leer"])
            fertig += 1
            if fertig % 25 == 0: sichern(); log(f"{fertig} von {len(p['filme'])} Filmen")
    finally:
        sichern()
    log(f"Fertig: {fertig} von {len(p['filme'])} Filmen umgestellt. Protokoll: {name}")
    return {"filme": fertig, "protokoll": name}


def protokolle():
    out = []
    if not os.path.isdir(LOG_DIR): return out
    for n in sorted(os.listdir(LOG_DIR), reverse=True):
        if not n.endswith(".json"): continue
        try:
            d = json.load(open(os.path.join(LOG_DIR, n), encoding="utf-8"))
            out.append({"name": n, "zeit": d["zeit"], "ziel": d["ziel"], "kategorien": d["kategorien"], "zuege": len(d["zuege"]), "zurueckgenommen": d.get("zurueckgenommen", False)})
        except (OSError, ValueError, KeyError):
            pass
    return out


def zuruecknehmen(name, log=print):
    """Einen Lauf rückgängig machen: alle Umbenennungen in umgekehrter Reihenfolge zurück."""
    if not re.fullmatch(r"[\w-]+\.json", name): raise ValueError("ungültiges Protokoll")
    pfad = os.path.join(LOG_DIR, name)
    d = json.load(open(pfad, encoding="utf-8"))
    if d.get("zurueckgenommen"): raise ValueError("Dieser Lauf wurde schon zurückgenommen")
    lib, zurueck, fehler = d["bibliothek"], 0, 0
    for leer in d.get("leer", []): os.makedirs(os.path.join(lib, leer), exist_ok=True)
    for a, b in reversed(d["zuege"]):
        try:
            _rename(os.path.join(lib, b), os.path.join(lib, a)); zurueck += 1
        except Exception as e:
            fehler += 1; log(f"Nicht zurückgenommen: {b} ({e})")
    for a, b in d["zuege"]:                                         # dabei leer gewordene Filmordner entfernen
        o = os.path.dirname(os.path.join(lib, b))
        if os.path.normcase(os.path.dirname(o)) != os.path.normcase(lib) and os.path.isdir(o) and not os.listdir(o):
            try: os.rmdir(o)
            except OSError: pass
    d["zurueckgenommen"] = fehler == 0
    with open(pfad, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
    log(f"Zurückgenommen: {zurueck} Umbenennungen" + (f", {fehler} nicht möglich" if fehler else ""))
    return {"zurueck": zurueck, "fehler": fehler}


def dateien():
    """Alle Videodateien der Film-Bibliothek (flach und in Filmordnern), relativ zur Bibliothek, für den Abgleich mit Plex."""
    lib, out = C.CATEGORIES["filme"]["lib"], []
    for kat in FI.kategorien():
        for dp, dn, fn in os.walk(os.path.join(lib, kat)):
            dn[:] = [d for d in dn if not SKIP(d)]
            if dp[len(os.path.join(lib, kat)):].count(os.sep) >= 2: dn[:] = []
            out += [os.path.relpath(os.path.join(dp, f), lib) for f in fn if f.lower().endswith(FI.VIDEO)]
    return out
