"""Tonspur aus einer zweiten Fassung übernehmen: liegt ein Film oder eine Folge schon in der Bibliothek und kommt dieselbe
Schnittfassung in einer anderen Sprache dazu, wird nur deren Ton in die vorhandene Datei eingefügt. Nichts wird neu kodiert.

Geprüft wird in zwei Stufen über die Zeitpunkte der Szenenwechsel:
  Stufe 1 (schnell): gleiche Laufzeit und Bildrate, dazu Szenenwechsel in vier Ausschnitten deckungsgleich -> identisch.
  Stufe 2 (ganzer Film): Schnittlisten beider Fassungen gegeneinander -> fester Versatz, anderer Schnitt oder anderes Tempo.
Die bisherige Datei wandert ins Backup, überschrieben oder gelöscht wird nichts."""
import os, re, json, shutil, statistics, subprocess, collections

import config as C
import filme as FI

SCHWELLE = 0.3           # ab diesem Wert zählt ffmpeg einen Bildwechsel als Schnitt
TOL = 0.09               # so nah müssen zwei Schnitte beieinander liegen (gut zwei Bilder)
FENSTER = [(.12, 90), (.37, 90), (.62, 90), (.87, 90)]      # Stufe 1: Anteil der Laufzeit, Länge in Sekunden
TEMPI = [("25 statt 24 Bilder pro Sekunde", 25 / 24), ("24 statt 25 Bilder pro Sekunde", 24 / 25),
         ("25 statt 23,976 Bilder pro Sekunde", 25 / 23.976), ("23,976 statt 25 Bilder pro Sekunde", 23.976 / 25),
         ("24 statt 23,976 Bilder pro Sekunde", 24 / 23.976), ("23,976 statt 24 Bilder pro Sekunde", 23.976 / 24)]
MP4_TON = ("aac", "ac3", "eac3", "mp3", "alac")


def backup_dir():
    return os.path.join(C.FILM_DOWNLOADS_DIR, "_Backup", "Tonspur")


def _bruch(s):
    try:
        a, b = str(s).split("/"); return float(a) / float(b) if float(b) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def info(path):
    """Laufzeit, Bildrate, Bildgröße und Tonspuren einer Videodatei."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=index,codec_type,codec_name,width,height,channels,avg_frame_rate,r_frame_rate:stream_tags=language,title:stream_disposition=attached_pic",
                        "-of", "json", path], capture_output=True, text=True, timeout=60)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError(f"Datei nicht lesbar: {os.path.basename(path)}")
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic")]
    if not vs: raise RuntimeError(f"Keine Bildspur gefunden: {os.path.basename(path)}")
    v = vs[0]
    ton = [{"nr": i, "codec": s.get("codec_name") or "", "kanaele": int(s.get("channels") or 0),
            "sprache": ((s.get("tags") or {}).get("language") or "").lower().replace("und", ""), "titel": (s.get("tags") or {}).get("title") or ""}
           for i, s in enumerate(x for x in d["streams"] if x.get("codec_type") == "audio")]
    return {"dauer": float((d.get("format") or {}).get("duration") or 0), "fps": round(_bruch(v.get("avg_frame_rate")) or _bruch(v.get("r_frame_rate")), 3),
            "breite": int(v.get("width") or 0), "hoehe": int(v.get("height") or 0), "ton": ton,
            "untertitel": sum(1 for s in d["streams"] if s.get("codec_type") == "subtitle")}


def schnitte(path, start=None, dauer=None, stop=lambda: False, fortschritt=None, gesamt=0):
    """Zeitpunkte der Szenenwechsel in Sekunden; mit start/dauer nur ein Ausschnitt (Zeiten dann ab Ausschnittbeginn)."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "info"]
    if start is not None: cmd += ["-ss", f"{start:.3f}", "-t", f"{dauer:.3f}"]
    cmd += ["-i", path, "-map", "0:v:0", "-an", "-sn", "-vf", f"scale=160:90,select='gt(scene,{SCHWELLE})',showinfo", "-f", "null", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace")
    out, letzte = [], -1
    try:
        for line in p.stderr:
            if stop():
                p.kill(); raise InterruptedError
            if "Parsed_showinfo" not in line: continue
            m = re.search(r"pts_time:\s*([0-9.]+)", line)
            if not m: continue
            t = float(m.group(1)); out.append(t)
            if fortschritt and gesamt and int(t * 10 / gesamt) != letzte:
                letzte = int(t * 10 / gesamt); fortschritt(min(99, int(t * 100 / gesamt)))
    finally:
        if p.poll() is None and stop(): p.kill()
        p.wait()
    return out


def _treffer(a, b, versatz=0.0, faktor=1.0):
    """Paare (a, b·faktor + versatz) innerhalb der Toleranz; jeder Schnitt zählt höchstens einmal."""
    paare, j = [], 0
    for x in a:
        while j < len(b) and b[j] * faktor + versatz < x - TOL: j += 1
        if j < len(b) and abs(b[j] * faktor + versatz - x) <= TOL:
            paare.append((x, b[j])); j += 1
    return paare


def _gipfel(a, b, faktor=1.0, weite=900.0):
    """Häufigster Abstand a − b·faktor: (Versatz, Anzahl Treffer)."""
    if not a or not b: return 0.0, 0
    zaehler, j0 = collections.Counter(), 0
    bs = [x * faktor for x in b]
    for x in a:
        while j0 < len(bs) and bs[j0] < x - weite: j0 += 1
        j = j0
        while j < len(bs) and bs[j] <= x + weite:
            zaehler[round((x - bs[j]) * 10)] += 1; j += 1
    if not zaehler: return 0.0, 0
    k = max(zaehler, key=lambda q: zaehler[q - 1] + zaehler[q] + zaehler[q + 1])
    grob = k / 10
    p = _treffer(a, b, grob, faktor) or _treffer(a, b, grob + .05, faktor) or _treffer(a, b, grob - .05, faktor)
    if not p: return grob, 0
    fein = statistics.median(x - y * faktor for x, y in p)
    p = _treffer(a, b, fein, faktor)
    return (statistics.median(x - y * faktor for x, y in p), len(p)) if p else (fein, 0)


def schnell(ziel, quelle, log=lambda s: None, stop=lambda: False):
    """Stufe 1. Liefert {urteil: 'identisch'|'unklar', versatz, gruende, a, b}."""
    a, b = info(ziel), info(quelle)
    r = {"a": a, "b": b, "versatz": 0.0, "gruende": [], "urteil": "unklar", "stufe": 1}
    if not b["ton"]:
        r.update(urteil="unmoeglich", gruende=["Die neue Datei hat keine Tonspur."]); return r
    if a["fps"] and b["fps"] and abs(a["fps"] - b["fps"]) > 0.02:
        r["gruende"].append(f"Bildrate unterschiedlich ({a['fps']:g} gegenüber {b['fps']:g} Bilder pro Sekunde)")
    unterschied = b["dauer"] - a["dauer"]
    if abs(unterschied) > 1.0:
        r["gruende"].append(f"Laufzeit unterschiedlich (neue Fassung {abs(unterschied):.1f} s {'länger' if unterschied > 0 else 'kürzer'})")
    gesamt, treffer, abst = 0, 0, []
    for anteil, laenge in FENSTER:
        start = max(0.0, a["dauer"] * anteil)
        laenge = min(laenge, max(5.0, a["dauer"] - start))
        ca, cb = schnitte(ziel, start, laenge, stop), schnitte(quelle, start, laenge, stop)
        p = _treffer(ca, cb)
        gesamt += min(len(ca), len(cb)); treffer += len(p); abst += [x - y for x, y in p]
        log(f"  Ausschnitt ab {int(start // 60)}:{int(start % 60):02d}: {len(ca)} und {len(cb)} Schnitte, {len(p)} deckungsgleich")
        if min(len(ca), len(cb)) >= 3 and len(p) < min(len(ca), len(cb)) * .6:
            r["gruende"].append(f"Schnitte ab Minute {int(start // 60)} nicht deckungsgleich")
    r["schnitte"] = {"verglichen": gesamt, "gleich": treffer}
    if gesamt < 8:
        r["gruende"].append("zu wenige Szenenwechsel in den Ausschnitten für ein sicheres Urteil")
    elif treffer < gesamt * .7 and not any("deckungsgleich" in g for g in r["gruende"]):
        r["gruende"].append("Schnitte nur teilweise deckungsgleich")
    if not r["gruende"]:
        r.update(urteil="identisch", versatz=round(statistics.median(abst), 3) if abst else 0.0)
    return r


def tief(ziel, quelle, log=lambda s: None, stop=lambda: False):
    """Stufe 2: Schnittlisten des ganzen Films. urteil: 'versatz' | 'tempo' | 'schnitt' | 'verschieden'."""
    a, b = info(ziel), info(quelle)
    r = {"a": a, "b": b, "versatz": 0.0, "gruende": [], "urteil": "verschieden", "stufe": 2, "abschnitte": []}
    if not b["ton"]:
        r.update(urteil="unmoeglich", gruende=["Die neue Datei hat keine Tonspur."]); return r
    log("Schnitte der vorhandenen Fassung ermitteln …")
    ca = schnitte(ziel, stop=stop, fortschritt=lambda p: log(f"  {p:3d} %"), gesamt=a["dauer"])
    log(f"  {len(ca)} Schnitte"); log("Schnitte der neuen Fassung ermitteln …")
    cb = schnitte(quelle, stop=stop, fortschritt=lambda p: log(f"  {p:3d} %"), gesamt=b["dauer"])
    log(f"  {len(cb)} Schnitte")
    klein = min(len(ca), len(cb))
    r["schnitte"] = {"verglichen": klein, "gleich": 0}
    if klein < 8:
        r["gruende"].append("Zu wenige Szenenwechsel, um die Fassungen zu vergleichen."); return r
    d, n = _gipfel(ca, cb)
    r["schnitte"]["gleich"] = n
    # Abschnittsweise: bleibt der Versatz über den ganzen Film gleich?
    teil, block = [], 240.0
    for k in range(int(a["dauer"] // block) + 1):
        xa = [x for x in ca if k * block <= x < (k + 1) * block]
        if len(xa) < 4: continue
        dk, nk = _gipfel(xa, cb)
        if nk >= max(3, len(xa) * .5): teil.append({"von": k * block, "bis": min(a["dauer"], (k + 1) * block), "versatz": round(dk, 3), "schnitte": len(xa), "gleich": nk})
        else: teil.append({"von": k * block, "bis": min(a["dauer"], (k + 1) * block), "versatz": None, "schnitte": len(xa), "gleich": nk})
    gut = [t for t in teil if t["versatz"] is not None]
    if n >= klein * .6 and gut and len(gut) >= len(teil) * .8 and max(abs(t["versatz"] - d) for t in gut) <= .15:
        r.update(urteil="versatz", versatz=round(d, 3))
        if abs(d) < .045: r["versatz"] = 0.0
        ende = (b["dauer"] + d) - a["dauer"]
        if abs(d) >= .045: r["gruende"].append(f"Anfang unterschiedlich: die neue Fassung beginnt {abs(d):.2f} s {'später' if d < 0 else 'früher'}; der Ton wird entsprechend verschoben.")
        if abs(ende) > 1: r["gruende"].append(f"Ende unterschiedlich: die neue Fassung läuft dort {abs(ende):.1f} s {'länger' if ende > 0 else 'kürzer'}.")
        return r
    for name, f in TEMPI:                              # dieselben Bilder, aber schneller oder langsamer abgespielt
        df, nf = _gipfel(ca, cb, f)
        if nf >= klein * .6 and nf > n * 1.5:
            r.update(urteil="tempo", gruende=[f"Die neue Fassung läuft in anderem Tempo ({name}). Der Ton müsste neu kodiert und gestreckt werden – das macht Currator nicht."])
            r["schnitte"]["gleich"] = nf
            return r
    if len(gut) >= 2 and len(gut) >= len(teil) * .5:   # Stücke passen, aber mit wechselndem Versatz: anderer Schnitt
        stuecke = []
        for t in gut:
            if stuecke and abs(stuecke[-1]["versatz"] - t["versatz"]) <= .15: stuecke[-1]["bis"] = t["bis"]
            else: stuecke.append({"von": t["von"], "bis": t["bis"], "versatz": t["versatz"]})
        r.update(urteil="schnitt", abschnitte=stuecke)
        r["gruende"].append("Die Fassungen sind unterschiedlich geschnitten: der Versatz ändert sich im Lauf des Films.")
        for x, y in zip(stuecke, stuecke[1:]):         # die Stelle genau suchen: davor passen die Schnitte zum einen, danach zum anderen Versatz
            mx, my = {p[0] for p in _treffer(ca, cb, x["versatz"])}, {p[0] for p in _treffer(ca, cb, y["versatz"])}
            kand = [c for c in ca if x["von"] <= c <= y["bis"]]
            best, wo = -1, y["von"]
            for i in range(len(kand) + 1):
                punkte = sum(1 for c in kand[:i] if c in mx) + sum(1 for c in kand[i:] if c in my)
                if punkte > best: best, wo = punkte, (kand[i - 1] if i else x["von"])
            x["bis"] = y["von"] = round(wo, 1)
            r["gruende"].append(f"Bei {int(wo // 3600)}:{int(wo % 3600 // 60):02d}:{int(wo % 60):02d} ändert sich der Versatz von {x['versatz']:+.1f} s auf {y['versatz']:+.1f} s – dort fehlt oder steht zusätzliches Material.")
        return r
    r["gruende"].append(f"Keine ausreichende Übereinstimmung der Schnitte ({n} von {klein}). Vermutlich eine andere Schnittfassung oder ein anderer Film.")
    return r


def folge_nr(name):
    m = re.search(r"[Ss](\d{1,2})\s*[Ee](\d{1,3})", name) or re.search(r"(?<!\d)(\d{1,2})x(\d{2,3})(?!\d)", name)
    return (int(m.group(1)), int(m.group(2))) if m else None


def videos(ordner):
    out = []
    for wurzel, dirs, files in os.walk(ordner):
        dirs[:] = sorted(d for d in dirs if not d.startswith((".", "@", "#", "_")))
        out += [os.path.join(wurzel, f) for f in sorted(files) if f.lower().endswith(FI.VIDEO)]
        if len(out) > 2000: break
    return out


def paare(ziel, quelle):
    """Zwei Dateien -> ein Paar. Zwei Ordner -> Paare über die Folgennummer (S01E02)."""
    if os.path.isfile(ziel) and os.path.isfile(quelle):
        return [{"ziel": ziel, "quelle": quelle}], []
    if not (os.path.isdir(ziel) and os.path.isdir(quelle)):
        raise ValueError("Bitte entweder zwei Dateien oder zwei Ordner wählen.")
    da = {}
    for p in videos(ziel):
        k = folge_nr(os.path.basename(p))
        if k: da.setdefault(k, p)
    out, ohne = [], []
    for p in videos(quelle):
        k = folge_nr(os.path.basename(p))
        if k and k in da: out.append({"ziel": da[k], "quelle": p})
        else: ohne.append(p)
    out.sort(key=lambda x: folge_nr(os.path.basename(x["ziel"])))
    return out, ohne


def _lauf(cmd, gesamt, log, stop):
    """ffmpeg mit Fortschritt in Prozent; bricht ab, wenn die Aufgabe gestoppt wird."""
    p = subprocess.Popen(cmd + ["-progress", "pipe:1", "-nostats"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace")
    letzte = -1
    for line in p.stdout:
        if stop():
            p.kill(); p.wait(); raise InterruptedError
        if line.startswith("out_time_us=") and gesamt:
            try: pct = int(int(line.split("=")[1]) / 1e6 * 100 / gesamt)
            except ValueError: continue
            if pct // 10 != letzte and pct <= 100: letzte = pct // 10; log(f"  {pct:3d} %")
    err = p.stderr.read(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg: " + (err.strip().splitlines() or ["unbekannter Fehler"])[-1])


def hinzufuegen(ziel, quelle, spur=0, sprache="", versatz=0.0, titel="", sprache_alt="", bild="alt", ton="beide", log=print, stop=lambda: False):
    """Aus der vorhandenen Fassung `ziel` und der neuen `quelle` eine Datei bauen. bild: wessen Bild bleibt ('alt' | 'neu'),
    ton: 'beide' | 'alt' | 'neu' (von der neuen nur Spur `spur`). versatz = Zeit in der alten minus Zeit in der neuen Fassung.
    Die bisherige Datei geht ins Backup, die neue Fassung in den Downloads bleibt liegen."""
    a, b = info(ziel), info(quelle)
    if spur >= len(b["ton"]): raise RuntimeError("Tonspur nicht gefunden")
    if (bild, ton) in (("alt", "alt"), ("neu", "neu")): raise RuntimeError("Diese Kombination ergibt keine neue Datei.")
    stamm, ext = os.path.splitext(ziel)
    bildquelle, andere, schub = (ziel, quelle, versatz) if bild == "alt" else (quelle, ziel, -versatz)
    basis = a if bild == "alt" else b                  # ihre Zeitachse und Laufzeit gelten
    codecs = ([t["codec"] for t in a["ton"]] if ton != "neu" else []) + ([b["ton"][spur]["codec"]] if ton != "alt" else [])
    mp4 = ext.lower() in (".mp4", ".m4v") and os.path.splitext(bildquelle)[1].lower() in (".mp4", ".m4v") and all(c in MP4_TON for c in codecs)
    ext_neu = ext.lower() if mp4 else ".mkv"
    fertig = stamm + ext_neu
    if fertig != ziel and os.path.exists(fertig): raise RuntimeError(f"Ziel existiert bereits: {fertig}")
    teil = stamm + ".tonspur.teil"
    unter = os.path.basename(os.path.dirname(ziel))                    # im Backup dieselbe Ordnerfolge wie in der Bibliothek
    for k in ("filme", "serien"):
        lib = os.path.normpath(C.CATEGORIES[k]["lib"])
        if os.path.normpath(ziel).startswith(lib + os.sep): unter = os.path.relpath(os.path.dirname(ziel), lib)
    sicher = os.path.join(backup_dir(), unter, os.path.basename(ziel))
    n = 1
    while os.path.exists(sicher):
        n += 1; sicher = os.path.join(os.path.dirname(sicher), f"{os.path.splitext(os.path.basename(ziel))[0]} ({n}){ext}")
    os.makedirs(os.path.dirname(sicher), exist_ok=True)
    groesse = max(os.path.getsize(ziel), os.path.getsize(bildquelle))
    if shutil.disk_usage(os.path.dirname(ziel)).free < groesse * 1.1 + (500 << 20): raise RuntimeError("Zu wenig freier Platz in der Bibliothek für die neue Datei.")
    if shutil.disk_usage(os.path.dirname(sicher)).free < os.path.getsize(ziel) + (500 << 20): raise RuntimeError("Zu wenig freier Platz im Backup-Ordner.")

    cmd = ["ffmpeg", "-v", "error", "-y", "-i", bildquelle]            # Eingang 0: das Bild, Eingang 1: die andere Fassung, zeitlich angepasst
    if schub > 0: cmd += ["-itsoffset", f"{schub:.3f}"]
    elif schub < 0: cmd += ["-ss", f"{-schub:.3f}"]
    cmd += ["-i", andere, "-map", "0:v"]
    ia, ib = (0, 1) if bild == "alt" else (1, 0)       # Eingangsnummer der alten und der neuen Fassung
    k = len(a["ton"]) if ton != "neu" else 0           # so viele Spuren der alten Fassung stehen vorn
    if ton != "neu": cmd += ["-map", f"{ia}:a?"]
    if ton != "alt": cmd += ["-map", f"{ib}:a:{spur}"]
    cmd += ["-map", f"{ia}:s?", "-map_metadata", str(ia), "-map_chapters", "0", "-c", "copy"]
    if ext_neu == ".mkv" and ext.lower() != ".mkv": cmd += ["-c:s", "srt"]
    erwartet = k + (1 if ton != "alt" else 0)
    cmd += ["-disposition:a", "0", "-disposition:a:0", "default"]
    if ton != "alt":
        if sprache: cmd += [f"-metadata:s:a:{k}", f"language={sprache}"]
        cmd += [f"-metadata:s:a:{k}", f"title={titel}"]
    if sprache_alt and ton != "neu":
        for t in a["ton"]:
            if not t["sprache"]: cmd += [f"-metadata:s:a:{t['nr']}", f"language={sprache_alt}"]
    cmd += ["-t", f"{basis['dauer']:.3f}", "-f", "matroska" if ext_neu == ".mkv" else "mp4", teil]
    log(f"Vorhanden: {ziel}"); log(f"Neue Fassung: {quelle}")
    log("Bild: " + ("vorhandene Fassung" if bild == "alt" else "neue Fassung") + " · Ton: " + {"beide": "beide Fassungen", "alt": "vorhandene Fassung", "neu": "neue Fassung"}[ton])
    log(f"Versatz: {versatz:+.3f} s" if versatz else "Versatz: keiner")
    try:
        log("Neue Datei schreiben …")
        _lauf(cmd, basis["dauer"], log, stop)
        c = info(teil)
        if len(c["ton"]) != erwartet: raise RuntimeError(f"Kontrolle fehlgeschlagen: {len(c['ton'])} statt {erwartet} Tonspuren")
        if abs(c["dauer"] - basis["dauer"]) > 2: raise RuntimeError(f"Kontrolle fehlgeschlagen: Laufzeit {c['dauer']:.1f} s statt {basis['dauer']:.1f} s")
        if (c["breite"], c["hoehe"]) != (basis["breite"], basis["hoehe"]): raise RuntimeError("Kontrolle fehlgeschlagen: Bildgröße verändert")
        log("Kontrolle bestanden. Bisherige Fassung ins Backup …")
        FI._uebertragen(ziel, sicher, lambda s: None, stop)            # kopieren, Größe prüfen, erst dann die Quelle entfernen
        os.replace(teil, fertig)
    finally:
        if os.path.exists(teil):
            try: os.remove(teil)
            except OSError: pass
    log(f"Backup: {sicher}"); log(f"Fertig: {fertig}")
    return {"ziel": fertig, "backup": sicher, "tonspuren": len(c["ton"]), "bild": f"{c['breite']}×{c['hoehe']}"}
