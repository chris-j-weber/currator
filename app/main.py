"""Currator – Web-Oberfläche zum Prüfen und Einpflegen von Medien auf dem NAS.
Start lokal:   uvicorn main:app --port 8080      (im Ordner app/)
Im Container:  siehe Dockerfile / docker-compose.yml"""
import os, re, io, json, subprocess, time, base64, urllib.parse, shutil, asyncio, hashlib, secrets, zipfile, datetime, unicodedata
from PIL import Image

import config as C                                  # setzt Umgebung und sys.path für die Werkzeuge
import check_audiobooks as ca
import hoerbuch_import as hi
import jobs as J
import plex as P
import merkliste as M
import folgen as F
import filme as FI
import serien as SE
import umbau as U
import tonspur as TS
import pflege as PF

from fastapi import FastAPI, Request, HTTPException, Body
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles

VERSION = "0.12.0"
app = FastAPI(title="Currator", docs_url=None, redoc_url=None, openapi_url=None)
STATIC = os.path.join(C.HERE, "static")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")


# --------------------------------------------------------------------------- Schutz
@app.middleware("http")
async def auth(request: Request, call_next):
    if C.PASSWORD:
        h = request.headers.get("authorization", "")
        ok = False
        if h.lower().startswith("basic "):
            try:
                u, _, p = base64.b64decode(h[6:]).decode("utf-8").partition(":")
                ok = secrets.compare_digest(u, C.USER) and secrets.compare_digest(p, C.PASSWORD)
            except Exception:
                ok = False
        if not ok:
            return Response("Anmeldung erforderlich", 401, {"WWW-Authenticate": 'Basic realm="Currator", charset="UTF-8"'})
    return await call_next(request)


def norm(p):
    return os.path.normcase(os.path.realpath(p))


def inside(path, roots):
    p = norm(path)
    for r in roots:
        r = norm(r)
        try:
            if os.path.commonpath([p, r]) == r: return True
        except ValueError:
            pass
    return False


def allowed(path, extra=()):
    """Nur Pfade unterhalb der freigegebenen Ordner."""
    if not path or not inside(path, [r["path"] for r in C.browse_roots()] + list(extra)):
        raise HTTPException(403, f"Pfad nicht freigegeben: {path}")
    return os.path.normpath(path)


def safe_rel(rel):
    rel = unicodedata.normalize("NFC", rel.replace("\\", "/")).strip("/")
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." or ":" in p for p in parts): raise HTTPException(400, f"ungültiger Pfad: {rel}")
    return os.path.join(*parts)


# --------------------------------------------------------------------------- Allgemein
@app.get("/api/config")
def get_config():
    return {"version": VERSION, "ffmpeg": bool(shutil.which("ffmpeg")), "roots": C.browse_roots(),
            "kategorien": {k: {"name": v["name"], "lib": v["lib"], "aktiv": v["aktiv"], "vorhanden": os.path.isdir(v["lib"])}
                           for k, v in C.CATEGORIES.items()},
            "downloads": C.DOWNLOADS_DIR, "film_downloads": C.FILM_DOWNLOADS_DIR, "backup": C.BACKUP_DIR, "passwort": bool(C.PASSWORD)}


_stats = {"t": 0, "data": None}


@app.get("/api/stats")
def stats(refresh: bool = False):
    if _stats["data"] and not refresh and time.time() - _stats["t"] < 300: return _stats["data"]
    out = {}
    for k, c in C.CATEGORIES.items():
        d = {"vorhanden": os.path.isdir(c["lib"]), "gruppen": 0, "alben": 0, "neueste": []}
        if d["vorhanden"] and k == "hoerbuecher":
            alben = []                              # (Änderungszeit, Pfad, Album, Autor) für die Vorschau "zuletzt hinzugefügt"
            try:
                for e in os.scandir(c["lib"]):
                    if e.is_dir() and not e.name.startswith((".", "@", "#")):
                        d["gruppen"] += 1
                        try:
                            for x in os.scandir(e.path):
                                if x.is_dir() and not x.name.startswith((".", "@", "#")):
                                    d["alben"] += 1
                                    try: alben.append((x.stat().st_mtime, x.path, x.name, e.name))
                                    except OSError: pass
                        except OSError:
                            pass
            except OSError:
                pass
            alben.sort(reverse=True)
            d["neueste"] = [{"pfad": p, "name": n, "autor": a} for _, p, n, a in alben[:10]]
        elif d["vorhanden"] and k == "filme":
            d["gruppen"] = len(FI.kategorien()); d["alben"] = len(FI.bestand())
            try:
                d["neueste"] = [{"pfad": "", "name": x["name"], "autor": x["autor"], "bild": "/api/plex/bild?pfad=" + urllib.parse.quote(x["bild"], safe="")} for x in P.neueste("filme", 10)]
            except P.PlexError:
                pass                                # ohne Plex bleibt die Kachel ohne Plakate
        elif d["vorhanden"] and k == "serien":
            se = SE.load()["serien"]
            d["gruppen"] = len({s["gruppe"] for s in se}); d["alben"] = len(se)
            mit = [s for s in se if s.get("quelle") and s["quelle"].get("bild") and not s["quelle"].get("unsicher")]
            mit.sort(key=lambda s: (len(s["neu"]) > 0, len(s["angekuendigt"]) > 0), reverse=True)     # zuerst Serien mit Neuem
            d["neueste"] = [{"pfad": s["pfad"], "name": s["name"], "autor": s["gruppe"], "bild": s["quelle"]["bild"]} for s in mit[:10]]
        out[k] = d
    _stats.update(t=time.time(), data=out)
    return out


@app.get("/api/browse")
def browse(path: str = ""):
    if not path:
        return {"path": "", "roots": [dict(r, vorhanden=os.path.isdir(r["path"])) for r in C.browse_roots()]}
    path = allowed(path)
    if not os.path.isdir(path): raise HTTPException(404, "Ordner nicht gefunden")
    dirs, files = [], {"audio": 0, "bilder": 0, "sonst": 0, "groesse": 0}
    try:
        entries = sorted(os.scandir(path), key=lambda e: hi.natkey(e.name))
    except OSError as e:
        raise HTTPException(500, str(e))
    for e in entries[:3000]:
        if e.name.startswith((".", "@eaDir", "#recycle", "$")) or e.name == "Thumbs.db": continue
        try:
            if e.is_dir():
                n_audio = n_dirs = 0
                try:
                    for x in os.scandir(e.path):
                        if x.is_dir(): n_dirs += 1
                        elif x.name.lower().endswith(ca.AUDIO): n_audio += 1
                except OSError:
                    pass
                dirs.append({"name": e.name, "path": e.path, "audio": n_audio, "ordner": n_dirs})
            else:
                n = e.name.lower(); files["groesse"] += e.stat().st_size
                files["audio" if n.endswith(ca.AUDIO) else "bilder" if n.endswith(IMG_EXT) else "sonst"] += 1
        except OSError:
            continue
    roots = C.browse_roots()
    root = next((r for r in roots if inside(path, [r["path"]])), None)
    parent = os.path.dirname(path) if root and norm(path) != norm(root["path"]) else ""
    return {"path": path, "parent": parent, "root": root, "ordner": dirs, "dateien": files}


THUMB_DIR = os.path.join(C.DATA_DIR, "vorschau")
THUMB_PX = 240
COVER_NAMES = ("cover.jpg", "cover.jpeg", "cover.png", "folder.jpg", "folder.png", "front.jpg", "front.png")
_no_cover = {}                                      # Ordner ohne Bild: kurz merken, damit das NAS nicht ständig gelesen wird


def find_cover(d, depth=0):
    """Bestes Bild für eine Ordner-Vorschau: (art, pfad, mtime) – art 'datei' oder 'tag' (eingebettet in Audiodatei)."""
    try:
        entries = sorted(os.scandir(d), key=lambda e: hi.natkey(e.name))
    except OSError:
        return None
    files = [e for e in entries if e.is_file()]
    for e in files:
        if e.name.lower() in COVER_NAMES: return "datei", e.path, e.stat().st_mtime
    imgs = [e for e in files if e.name.lower().endswith(IMG_EXT) and not e.name.lower().startswith("albumartsmall")]
    if imgs:
        e = max(imgs, key=lambda x: x.stat().st_size); return "datei", e.path, e.stat().st_mtime
    auds = [e for e in files if e.name.lower().endswith(ca.AUDIO)]
    if auds: return "tag", auds[0].path, auds[0].stat().st_mtime
    if depth < 2:                                   # CD-Ordner bzw. erstes Album eines Autoren-/Serienordners
        for e in [x for x in entries if x.is_dir() and not x.name.startswith((".", "@", "#"))][:6]:
            r = find_cover(e.path, depth + 1)
            if r: return r
    return None


@app.get("/api/vorschau")
def thumb(path: str):
    path = allowed(path)
    if time.time() - _no_cover.get(path, 0) < 300: return Response(status_code=204)
    src = find_cover(path)
    data = None
    if src:
        key = hashlib.sha1(f"{src[1]}|{src[2]}|{THUMB_PX}".encode("utf-8")).hexdigest()
        out = os.path.join(THUMB_DIR, key[:2], key + ".jpg")
        if os.path.exists(out): return FileResponse(out, media_type="image/jpeg", headers={"Cache-Control": "max-age=600"})
        try:
            raw = open(src[1], "rb").read() if src[0] == "datei" else hi.embedded_cover(src[1])
            if raw:
                im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((THUMB_PX, THUMB_PX), Image.LANCZOS)
                buf = io.BytesIO(); im.save(buf, "JPEG", quality=84); data = buf.getvalue()
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, "wb") as fh: fh.write(data)
        except Exception:
            data = None
    if not data:
        _no_cover[path] = time.time()
        return Response(status_code=204)
    return Response(data, media_type="image/jpeg", headers={"Cache-Control": "max-age=600"})


@app.get("/api/image")
def image(path: str):
    p = allowed(path, extra=[hi.WORK_ROOT])
    if not p.lower().endswith(IMG_EXT) or not os.path.isfile(p): raise HTTPException(404)
    return FileResponse(p, headers={"Cache-Control": "max-age=3600"})


# --------------------------------------------------------------------------- Aufgaben
@app.get("/api/jobs")
def list_jobs():
    return [j.info() for j in reversed(list(J.JOBS.values()))]


@app.get("/api/jobs/{job_id}")
def job_info(job_id: str):
    j = J.get(job_id)
    if not j: raise HTTPException(404)
    d = j.info(with_lines=True); d["result"] = j.result
    return d


@app.post("/api/jobs/{job_id}/stop")
def job_stop(job_id: str):
    j = J.get(job_id)
    if not j: raise HTTPException(404)
    j.stop = True
    return {"ok": True}


@app.get("/api/jobs/{job_id}/events")
async def job_events(job_id: str, request: Request, ab: int = 0):
    j = J.get(job_id)
    if not j: raise HTTPException(404)

    async def gen():
        i = ab
        while True:
            if await request.is_disconnected(): return
            new = j.lines[i:]
            for line in new: yield f"event: log\ndata: {json.dumps(line, ensure_ascii=False)}\n\n"
            i += len(new)
            if j.status not in ("läuft", "wartet") and i >= len(j.lines):
                yield f"event: ende\ndata: {json.dumps({'status': j.status, 'error': j.error}, ensure_ascii=False)}\n\n"
                return
            await asyncio.sleep(0.4)
    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# --------------------------------------------------------------------------- Uploads
@app.post("/api/uploads")
def upload_new():
    uid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(2)
    p = os.path.join(C.UPLOAD_DIR, uid); os.makedirs(p)
    return {"id": uid, "path": p}


def upload_dir(uid):
    if not re.fullmatch(r"[\w-]+", uid): raise HTTPException(400)
    p = os.path.join(C.UPLOAD_DIR, uid)
    if not os.path.isdir(p): raise HTTPException(404, "Upload nicht gefunden")
    return p


@app.put("/api/uploads/{uid}/datei")
async def upload_file(uid: str, request: Request, pfad: str):
    dst = os.path.join(upload_dir(uid), safe_rel(pfad))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    n = 0
    with open(dst + ".part", "wb") as fh:
        async for chunk in request.stream():
            fh.write(chunk); n += len(chunk)
    os.replace(dst + ".part", dst)
    return {"ok": True, "bytes": n}


@app.post("/api/uploads/{uid}/fertig")
def upload_done(uid: str):
    root = upload_dir(uid)
    entpackt = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.lower().endswith(".zip"): continue
            zp = os.path.join(dp, f)
            target = os.path.join(dp, os.path.splitext(f)[0])
            with zipfile.ZipFile(zp) as z:
                for m in z.infolist():
                    if m.is_dir(): continue
                    rel = safe_rel(m.filename)
                    out = os.path.join(target, rel)
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    with z.open(m) as src, open(out, "wb") as dst: shutil.copyfileobj(src, dst, 1 << 20)
            os.remove(zp); entpackt.append(f)
    # eine einzelne Ebene ohne Audio (z. B. ZIP mit Wurzelordner) ist die eigentliche Quelle
    dateien = sum(len(fn) for _, _, fn in os.walk(root))
    groesse = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fn in os.walk(root) for f in fn)
    return {"path": root, "entpackt": entpackt, "dateien": dateien, "groesse": groesse}


@app.delete("/api/uploads/{uid}")
def upload_delete(uid: str):
    shutil.rmtree(upload_dir(uid), ignore_errors=True)
    return {"ok": True}


# --------------------------------------------------------------------------- Hörbücher: Plan und Einpflegen
def plan_view(plan):
    """Für die Oberfläche: Ziel, offene Fehler, Konflikte je Album neu berechnen (nach Änderungen)."""
    lib = plan.get("bibliothek") or C.CATEGORIES["hoerbuecher"]["lib"]
    for e in plan["alben"]:
        x = dict(e, autor=hi.safe_name(e.get("autor") or "?"), titel=hi.safe_name(e.get("titel") or "?"))
        if x["modus"] == "serie" and x.get("nummer") not in (None, ""):
            try: x["nummer"] = int(x["nummer"])
            except (TypeError, ValueError): x["nummer"] = None
        e["ziel"] = hi.target_of(x, lib)
        e["offene_fehler"] = hi.open_errors(e)
        e["erledigt"] = [t for t in e["befund"]["fehler"] if t not in e["offene_fehler"]]
        e["ziel_existiert"] = os.path.isdir(e["ziel"]) and e.get("aktion") == "neu"
        e["album_tag"] = (f"{x['nummer']:03d} - {x['titel']}" if x.get("nummer") is not None else f"??? - {x['titel']}") if x["modus"] == "serie" else x["titel"]
    return plan


def opts(body):
    v = body.get("vorgaben") or {}
    folge = str(v.get("folge") or "").strip()
    if folge and not folge.isdigit(): raise HTTPException(400, "Folge muss eine Zahl sein")
    return hi.options(autor=v.get("autor"), titel=v.get("titel"), folge=int(folge) if folge else None, jahr=v.get("jahr"),
                      sprecher=v.get("sprecher"), cover=v.get("cover"), offline=not body.get("itunes", True),
                      schnell=not body.get("defektpruefung", True), trotzdem=bool(body.get("trotzdem")))


@app.post("/api/hoerbuecher/plan")
def hb_plan(body: dict = Body(...)):
    quelle = allowed(body.get("quelle", ""))
    args = opts(body)

    def run(job):
        plan, ctx = hi.run_plan(quelle, args, log=job.log, stop=lambda: job.stop)
        job.log(f"Plan fertig: {len(plan['alben'])} Album/Alben.")
        return {"plan": plan_view(plan), "work": ctx["work"]}
    return J.start("plan", f"Analyse: {os.path.basename(quelle)}", run).info()


@app.get("/api/hoerbuecher/plan")
def hb_plan_load(quelle: str):
    quelle = allowed(quelle)
    _, ctx = hi.make_ctx(quelle, hi.options())
    if not os.path.exists(ctx["plan"]): raise HTTPException(404, "Kein Plan für diese Quelle")
    return {"plan": plan_view(json.load(open(ctx["plan"], encoding="utf-8"))), "work": ctx["work"]}


@app.post("/api/hoerbuecher/vorschau")
def hb_preview(body: dict = Body(...)):
    return plan_view(body["plan"])


@app.post("/api/hoerbuecher/cover")
async def hb_cover(request: Request, work: str):
    if not inside(work, [hi.WORK_ROOT]): raise HTTPException(403)
    data = await request.body()
    try: data = hi.to_jpeg(data)
    except Exception: raise HTTPException(400, "Bild nicht lesbar")
    p = os.path.join(work, f"cover_eigen_{int(time.time() * 1000)}.jpg")
    open(p, "wb").write(data)
    return {"quelle": "eigene Datei", "datei": p, "px": list(hi.img_size(data)), "schaerfe": hi.sharpness(data)}


@app.post("/api/hoerbuecher/einpflegen")
def hb_apply(body: dict = Body(...)):
    plan = body["plan"]
    quelle = allowed(plan.get("quelle", ""))
    for e in plan["alben"]:
        allowed(e["quelle"])
        if e.get("modus") == "serie" and e.get("nummer") not in (None, ""): e["nummer"] = int(e["nummer"])
        for k in ("offene_fehler", "erledigt", "ziel_existiert", "album_tag"): e.pop(k, None)   # nur Anzeige; Ziel rechnet apply neu
    # Sperre: nichts ersetzen oder neu taggen, was Plex gerade abspielt
    plan_view(plan)
    ziele = [e["ziel"] for e in plan["alben"] if e.get("aktion") in ("neu", "ersetzen")]
    laeuft = [] if body.get("trotz_wiedergabe") else P.playing_in(ziele + [e["quelle"] for e in plan["alben"]])
    if laeuft:
        raise HTTPException(409, {"grund": "wiedergabe", "titel": [f"{s['kopf']} ({s['benutzer'] or s['geraet']})" for s in laeuft]})
    for e in plan["alben"]:
        for k in ("offene_fehler", "erledigt", "ziel_existiert", "album_tag"): e.pop(k, None)
    args = opts(body)

    def run(job):
        ok, total, ctx = hi.run_apply(quelle, args, log=job.log, plan=plan)
        _stats["t"] = 0
        return {"eingepflegt": ok, "gesamt": total, "work": ctx["work"],
                "ziele": [hi.target_of(e, ctx["lib"]) for e in plan["alben"] if e.get("aktion") in ("neu", "ersetzen")]}
    return J.start("einpflegen", f"Einpflegen: {os.path.basename(quelle)}", run, schreibend=True).info()


@app.post("/api/hoerbuecher/pruefen")
def hb_check(body: dict = Body(...)):
    pfad = allowed(body.get("pfad", ""))
    base = re.sub(r"[^\w.-]+", "_", os.path.basename(pfad)) or "Ordner"
    out = os.path.join(C.REPORT_DIR, f"Pruefung_{base}.md")

    def run(job):
        return ca.run_check(pfad, out, None, body.get("modus") or "auto", (body.get("artist") or "").strip() or None,
                            8, bool(body.get("alle")), log=job.log, stop=lambda: job.stop)
    return J.start("pruefen", f"Prüfung: {os.path.basename(pfad)}", run).info()


# --------------------------------------------------------------------------- Einstellungen: Ordner der Bereiche
@app.get("/api/einstellungen")
def settings_get():
    akt, eigen = C.aktuell(), C.gespeichert()
    return {"stamm": [{"name": n, "path": p, "vorhanden": os.path.isdir(p)} for n, p in C.STAMM],
            "felder": [{"key": k, "bereich": b, "name": n, "hilfe": hilfe, "pfad": akt[k], "standard": C.STANDARD[k], "eigen": k in eigen,
                        "vorhanden": os.path.isdir(akt[k]), "ordner": sum(1 for e in os.scandir(akt[k]) if e.is_dir()) if os.path.isdir(akt[k]) else 0}
                       for k, (b, n, hilfe) in C.FELDER.items()]}


@app.post("/api/einstellungen")
def settings_set(body: dict = Body(...)):
    if any(j.status in ("läuft", "wartet") for j in J.JOBS.values()): raise HTTPException(409, "Es läuft noch eine Aufgabe. Bitte danach speichern.")
    try:
        C.speichern(body.get("pfade") or {})
    except ValueError as e:
        raise HTTPException(400, str(e))
    _stats["t"] = 0
    return settings_get()


# --------------------------------------------------------------------------- Ignorierte Folgen und Episoden
IGN_FILE = os.path.join(C.DATA_DIR, "ignoriert.json")


def ign_load():
    try:
        d = json.load(open(IGN_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    return {"folgen": list(d.get("folgen", [])), "serien": list(d.get("serien", [])), "qualitaet": list(d.get("qualitaet", []))}


@app.post("/api/ignoriert")
def ign_set(body: dict = Body(...)):
    """Einzelne Folgen/Episoden ausblenden (an=true) oder wieder anzeigen. Schlüssel: '<Ordner>|<Folge>'."""
    bereich = body.get("bereich")
    if bereich not in ("folgen", "serien", "qualitaet"): raise HTTPException(400, "Bereich unbekannt")
    keys = [str(k)[:1200] for k in body.get("schluessel") or []][:5000]
    d = ign_load(); s = set(d[bereich])
    s = s | set(keys) if body.get("an", True) else s - set(keys)
    d[bereich] = sorted(s)
    tmp = IGN_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, IGN_FILE)
    return {"ok": True, "anzahl": len(s)}


# --------------------------------------------------------------------------- Neue und fehlende Folgen
def folgen_job():
    if any(j.kind == "folgen" and j.status in ("läuft", "wartet") for j in J.JOBS.values()): return None
    return J.start("folgen", "Neue Folgen suchen", lambda job: F.pruefen(log=job.log, stop=lambda: job.stop))


@app.get("/api/folgen")
def folgen_get():
    return dict(F.load(), ignoriert=ign_load()["folgen"])


@app.post("/api/folgen/pruefen")
def folgen_check():
    j = folgen_job()
    if not j: raise HTTPException(409, "Die Suche läuft bereits.")
    return j.info()


F.start_auto(folgen_job)


# --------------------------------------------------------------------------- Serien: neue und fehlende Episoden
def serien_job():
    if any(j.kind == "serien" and j.status in ("läuft", "wartet") for j in J.JOBS.values()): return None
    return J.start("serien", "Neue Episoden suchen", lambda job: SE.pruefen(log=job.log, stop=lambda: job.stop))


@app.get("/api/serien")
def serien_get():
    d = SE.load(); d.pop("zuordnung", None); d["ignoriert"] = ign_load()["serien"]
    return d


@app.post("/api/serien/pruefen")
def serien_check():
    j = serien_job()
    if not j: raise HTTPException(409, "Die Suche läuft bereits.")
    return j.info()


@app.get("/api/serien/suche")
def serien_search(q: str):
    try:
        return SE.suchen(q)
    except Exception as e:
        raise HTTPException(502, f"Seriendatenbank nicht erreichbar: {e}")


@app.post("/api/serien/zuordnung")
def serien_assign(body: dict = Body(...)):
    pfad = allowed(body.get("pfad", ""))
    try:
        return SE.zuordnen(pfad, body.get("id"))
    except (ValueError, TypeError) as e:
        raise HTTPException(400, str(e))


@app.post("/api/serien/ruhend")
def serien_mute(body: dict = Body(...)):
    SE.ruhen(allowed(body.get("pfad", "")), bool(body.get("an")))
    return {"ok": True}


SE.start_auto(serien_job)


# --------------------------------------------------------------------------- Filme einsortieren
@app.get("/api/filme/quellen")
def filme_sources():
    dateien = FI.quellen() if os.path.isdir(C.FILM_DOWNLOADS_DIR) else []
    offen = [e for e in M.alle() if not e.get("erledigt") and (e.get("typ") == "Film" or e.get("datei"))]
    for f in dateien:                                   # offene Einträge der Merkliste zum selben Film
        titel = FI._key(f["vorschlag"]["titel"] or "")
        namen = {os.path.basename(b["pfad"]).lower() for b in f["bestand"]}
        f["bemerkungen"] = [{"id": e["id"], "grund": e.get("grund", ""), "notiz": e.get("notiz", ""), "titel": e.get("titel", "")} for e in offen
                            if (e.get("datei") and os.path.basename(e["datei"].replace("\\", "/")).lower() in namen)
                            or (e.get("typ") == "Film" and titel and FI._key(re.sub(r"\s*[\(\{\[].*$", "", e.get("titel", ""))) == titel)]
    return {"ordner": C.FILM_DOWNLOADS_DIR, "vorhanden": os.path.isdir(C.FILM_DOWNLOADS_DIR), "kategorien": FI.kategorien(),
            "dateien": dateien, "aehnlich": _aehnlicher_ordner(C.FILM_DOWNLOADS_DIR), "min": qual_load()["filme"]}


@app.get("/api/filme/standbild")
def filme_frame(pfad: str, t: float = 0, b: int = 0):
    """Standbild aus einer Videodatei in den Downloads oder der Bibliothek, t in Sekunden, b = Breite (0 = volle Auflösung)."""
    p = allowed(pfad, extra=dl_wurzeln())
    if not p.lower().endswith(FI.VIDEO) or not os.path.isfile(p): raise HTTPException(404, "Keine Videodatei")
    try:
        bild = FI.standbild(p, max(0, t), b if b in (320, 640) else 0)
    except (OSError, subprocess.SubprocessError):
        bild = None
    if not bild: raise HTTPException(404, "Kein Standbild möglich")
    return FileResponse(bild, media_type="image/jpeg", headers={"Cache-Control": "max-age=86400"})


def _aehnlicher_ordner(pfad):
    """Fehlt der Ordner, liegt daneben oft einer mit fast gleichem Namen (Leerzeichen am Ende, andere Schreibweise): dessen Name oder ''."""
    if os.path.isdir(pfad): return ""
    eltern, name = os.path.split(os.path.normpath(pfad))
    try:
        for e in os.scandir(eltern):
            if e.is_dir() and e.name != name and e.name.strip().lower() == name.strip().lower(): return e.name
    except OSError:
        pass
    return ""


@app.post("/api/filme/ordner")
def filme_folder(body: dict = Body(...)):
    """Den fehlenden Ordner für Film-Downloads anlegen oder einen fast gleich benannten umbenennen. Überschreibt nichts."""
    ziel = allowed(C.FILM_DOWNLOADS_DIR, extra=dl_wurzeln())
    if os.path.exists(ziel): raise HTTPException(409, "Der Ordner existiert schon.")
    eltern = os.path.dirname(ziel)
    if not os.path.isdir(eltern): raise HTTPException(400, f"Übergeordneter Ordner nicht gefunden: {eltern}")
    try:
        if body.get("aktion") == "umbenennen":
            alt = _aehnlicher_ordner(ziel)
            if not alt: raise HTTPException(404, "Kein ähnlich benannter Ordner gefunden.")
            os.rename(os.path.join(eltern, alt), ziel)
        else:
            os.mkdir(ziel)
    except OSError as e:
        raise HTTPException(500, f"Nicht möglich: {e.strerror or e}")
    return {"ok": True, "ordner": ziel}


def _film_ersetzt(body):
    """Die Fassung in der Film-Bibliothek, die ersetzt werden soll ('' = keine)."""
    e = body.get("ersetzt") or ""
    if not e: return ""
    e = allowed(e)
    if not inside(e, [C.CATEGORIES["filme"]["lib"]]) or not e.lower().endswith(FI.VIDEO): raise HTTPException(403, "Ersetzen geht nur bei Filmen in der Film-Bibliothek.")
    if not os.path.isfile(e): raise HTTPException(404, "Die zu ersetzende Fassung wurde nicht gefunden.")
    return e


@app.post("/api/filme/ziel")
def filme_target(body: dict = Body(...)):
    try:
        dst, name = FI.ziel(body.get("kategorie"), body.get("titel"), body.get("jahr"), body.get("zusatz"), os.path.splitext(body.get("quelle", ""))[1])
    except ValueError as e:
        return {"ok": False, "fehler": str(e)}
    belegt = os.path.exists(dst)
    ersetzt = body.get("ersetzt") or ""
    frei = not belegt or (ersetzt and norm(ersetzt) == norm(dst))
    return {"ok": bool(frei), "ziel": dst, "name": name, "belegt": belegt, "fehler": "" if frei else "Unter diesem Namen liegt schon ein Film in der Bibliothek."}


@app.post("/api/filme/verschieben")
def filme_move(body: dict = Body(...)):
    quelle = allowed(body.get("quelle", ""))
    if not inside(quelle, [C.FILM_DOWNLOADS_DIR, C.UPLOAD_DIR] + dl_wurzeln()): raise HTTPException(403, "Quelle liegt nicht in den Film-Downloads")
    if inside(quelle, [c["lib"] for c in C.CATEGORIES.values()]): raise HTTPException(403, "Quelle liegt in einer Bibliothek")
    beiwerk = [allowed(b) for b in body.get("beiwerk") or []]
    ersetzt = _film_ersetzt(body)
    try:
        dst, name = FI.ziel(body.get("kategorie"), body.get("titel"), body.get("jahr"), body.get("zusatz"), os.path.splitext(quelle)[1])
    except ValueError as e:
        raise HTTPException(400, str(e))
    if os.path.exists(dst) and not (ersetzt and norm(ersetzt) == norm(dst)): raise HTTPException(409, "Unter diesem Namen liegt schon ein Film in der Bibliothek.")

    def run(job):
        r = FI.verschieben(quelle, body["kategorie"], body["titel"], body["jahr"], body.get("zusatz") or "", beiwerk, log=job.log, stop=lambda: job.stop,
                           ersetzt=ersetzt, backup=body.get("backup", True) is not False)
        if ersetzt:                                    # Bemerkungen zur alten Fassung sind mit dem Ersetzen erledigt
            for e in M.alle():
                if not e.get("erledigt") and e.get("datei") and norm(e["datei"]) == norm(ersetzt):
                    M.aendern(e["id"], {"erledigt": True}); job.log(f"Merkliste: „{e.get('grund', '')}“ als erledigt markiert.")
        if body.get("schlecht"):
            M.neu({"titel": r["name"], "typ": "Film", "grund": "Schlechte Qualität", "pfad": os.path.dirname(r["ziel"]), "datei": r["ziel"],
                   "notiz": "\n".join(x for x in [(body.get("notiz") or "").strip(), f"Bild {r['bild']}" if r["bild"] else "",
                                                    "Ursprünglicher Dateiname: " + os.path.basename(quelle)] if x)})
            job.log("In die Merkliste eingetragen: schlechte Qualität.")
        return r
    return J.start("film", ("Film ersetzen: " if ersetzt else "Film: ") + name, run, schreibend=True).info()


# --------------------------------------------------------------------------- Tonspur aus einer zweiten Fassung
def _video_libs():
    return [C.CATEGORIES[k]["lib"] for k in ("filme", "serien")]


def _ton_pfade(body):
    ziel, quelle = allowed(body.get("ziel", "")), allowed(body.get("quelle", ""), extra=dl_wurzeln())
    if not inside(ziel, _video_libs()): raise HTTPException(403, "Die vorhandene Fassung muss in der Film- oder Serien-Bibliothek liegen.")
    if norm(ziel) == norm(quelle): raise HTTPException(400, "Beide Angaben zeigen auf dasselbe.")
    return ziel, quelle


@app.get("/api/tonspur/liste")
def ton_list(pfad: str = "", bereich: str = "filme"):
    """Ordner und Videodateien für die Auswahl. Ohne Pfad: die Einstiegspunkte."""
    if not pfad:
        w = [{"name": C.CATEGORIES[k]["name"], "pfad": C.CATEGORIES[k]["lib"]} for k in ("filme", "serien")]
        w += [{"name": "Film-Downloads", "pfad": C.FILM_DOWNLOADS_DIR}] + [{"name": "Downloads", "pfad": p} for p in dl_wurzeln()]
        return {"pfad": "", "eltern": "", "ordner": [x for x in w if os.path.isdir(x["pfad"])], "dateien": []}
    p = allowed(pfad, extra=dl_wurzeln())
    if not os.path.isdir(p): raise HTTPException(404, "Ordner nicht gefunden")
    ordner, dateien = [], []
    try:
        for e in sorted(os.scandir(p), key=lambda e: hi.natkey(e.name)):
            if e.name.startswith((".", "@", "#", "$")): continue
            if e.is_dir(): ordner.append({"name": e.name, "pfad": e.path})
            elif e.name.lower().endswith(FI.VIDEO): dateien.append({"name": e.name, "pfad": e.path, "groesse": e.stat().st_size})
    except OSError as e:
        raise HTTPException(500, str(e))
    wurzeln = [norm(x) for x in [r["path"] for r in C.browse_roots()] + dl_wurzeln()]
    return {"pfad": p, "eltern": "" if norm(p) in wurzeln else os.path.dirname(p), "ordner": ordner, "dateien": dateien}


@app.post("/api/tonspur/pruefen")
def ton_check(body: dict = Body(...)):
    """Prüfen, ob die Tonspur übernommen werden kann. tief=False: Schnellprüfung, tief=True: ganzer Film."""
    ziel, quelle = _ton_pfade(body)
    if not shutil.which("ffmpeg"): raise HTTPException(503, "ffmpeg fehlt – diese Funktion läuft nur im Container.")
    try:
        pp, ohne = TS.paare(ziel, quelle)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not pp: raise HTTPException(400, "Keine zusammengehörigen Dateien gefunden (bei Ordnern wird über die Folgennummer wie S01E02 zugeordnet).")
    tief = bool(body.get("tief"))

    def run(job):
        out = []
        for i, x in enumerate(pp, 1):
            if job.stop: raise InterruptedError
            job.log(f"== {i}/{len(pp)}  {os.path.basename(x['ziel'])}")
            try:
                r = (TS.tief if tief else TS.schnell)(x["ziel"], x["quelle"], log=job.log, stop=lambda: job.stop)
            except InterruptedError:
                raise
            except Exception as e:
                r = {"urteil": "fehler", "gruende": [str(e)], "versatz": 0.0, "stufe": 2 if tief else 1}
            for g in r["gruende"]: job.log("  Hinweis: " + g)
            job.log("  Ergebnis: " + {"identisch": "identisch geschnitten", "versatz": "gleicher Schnitt", "unklar": "nicht eindeutig – Tiefenprüfung nötig"}.get(r["urteil"], "nicht möglich"))
            out.append(dict(r, ziel=x["ziel"], quelle=x["quelle"]))
        return {"paare": out, "ohne": ohne, "tief": tief}
    return J.start("tonspur", ("Tonspur: Tiefenprüfung " if tief else "Tonspur: Prüfung ") + os.path.basename(ziel), run).info()


@app.post("/api/tonspur/hinzufuegen")
def ton_add(body: dict = Body(...)):
    ee = []
    for e in body.get("eintraege") or []:
        ziel, quelle = _ton_pfade(e)
        if not (os.path.isfile(ziel) and os.path.isfile(quelle)): raise HTTPException(404, "Datei nicht gefunden")
        try:
            versatz = float(e.get("versatz") or 0); spur = int(e.get("spur") or 0)
        except (TypeError, ValueError):
            raise HTTPException(400, "Versatz oder Tonspur ungültig")
        spr = [str(e.get(k) or "").strip().lower() for k in ("sprache", "sprache_alt")]
        if abs(versatz) > 3600 or any(x and not re.fullmatch(r"[a-z]{2,3}", x) for x in spr): raise HTTPException(400, "Versatz oder Sprachkürzel ungültig")
        bild, ton = e.get("bild") or "alt", e.get("ton") or "beide"
        if bild not in ("alt", "neu") or ton not in ("beide", "alt", "neu") or (bild, ton) in (("alt", "alt"), ("neu", "neu")): raise HTTPException(400, "Diese Kombination aus Bild und Ton ergibt keine neue Datei.")
        ee.append({"ziel": ziel, "quelle": quelle, "spur": spur, "versatz": versatz, "sprache": spr[0], "sprache_alt": spr[1], "titel": str(e.get("titel") or "").strip()[:80], "bild": bild, "ton": ton})
    if not ee: raise HTTPException(400, "Nichts ausgewählt")

    def run(job):
        out = []
        for i, e in enumerate(ee, 1):
            if job.stop: raise InterruptedError
            job.log(f"== {i}/{len(ee)}  {os.path.basename(e['ziel'])}")
            try:
                r = TS.hinzufuegen(log=job.log, stop=lambda: job.stop, **e)
                out.append(dict(r, quelle=e["quelle"], ok=True))
            except InterruptedError:
                raise
            except Exception as ex:
                job.log(f"FEHLER: {ex} – die vorhandene Fassung ist unverändert."); out.append({"ziel": e["ziel"], "quelle": e["quelle"], "ok": False, "fehler": str(ex)})
        return {"ergebnisse": out}
    return J.start("tonspur", "Fassungen kombinieren: " + os.path.basename(ee[0]["ziel"]) + (f" und {len(ee) - 1} weitere" if len(ee) > 1 else ""), run, schreibend=True).info()


@app.post("/api/downloads/entfernen")
def dl_remove(body: dict = Body(...)):
    """Eine Videodatei (und ihre Untertitel) endgültig aus den Downloads löschen – nur dort, nie in einer Bibliothek oder im Backup."""
    def pruefe(pfad, endungen):
        p = allowed(pfad, extra=dl_wurzeln())
        if not inside(p, [C.FILM_DOWNLOADS_DIR] + dl_wurzeln()) or inside(p, [c["lib"] for c in C.CATEGORIES.values()]): raise HTTPException(403, "Nur Dateien in den Downloads lassen sich löschen.")
        if any(t.startswith("_") for t in re.split(r"[\\/]", p)): raise HTTPException(403, "Backup-Ordner werden nicht angefasst.")
        if not os.path.isfile(p) or not p.lower().endswith(endungen): raise HTTPException(404, "Datei nicht gefunden")
        return p
    video = pruefe(body.get("pfad", ""), FI.VIDEO)
    bei = [pruefe(b, FI.BEIWERK) for b in body.get("beiwerk") or []]
    if any(os.path.dirname(b) != os.path.dirname(video) for b in bei): raise HTTPException(400, "Untertitel liegen nicht neben dem Film.")
    if any(j.kind in ("tonspur", "film") for j in J.running()): raise HTTPException(409, "Es läuft noch eine Aufgabe mit Videodateien – bitte abwarten.")
    groesse = 0
    try:
        for p in [video] + bei:
            groesse += os.path.getsize(p); os.remove(p)
    except OSError as e:
        raise HTTPException(500, f"Nicht möglich: {e.strerror or e}")
    return {"ok": True, "groesse": groesse, "dateien": 1 + len(bei)}


# --------------------------------------------------------------------------- Downloads im Überblick
def dl_wurzeln():
    """Der Downloads-Stammordner (ROOT_FOLDERS), sonst die Ordner über den Hörbuch- und Film-Downloads."""
    w = [p for n, p in C.STAMM if n.lower() in ("downloads", "download")]
    if not w: w = [os.path.dirname(os.path.normpath(C.DOWNLOADS_DIR)), os.path.dirname(os.path.normpath(C.FILM_DOWNLOADS_DIR))]
    libs = [c["lib"] for c in C.CATEGORIES.values()]
    out = []
    for p in w:
        if p not in out and os.path.isdir(p) and not inside(p, libs) and not any(inside(l, [p]) for l in libs): out.append(p)
    return out


def _dl_eintrag(path, name, ist_ordner, authors, filmbestand):
    e = {"name": name, "pfad": path, "ordner": ist_ordner, "audio": 0, "video": 0, "sonst": 0, "groesse": 0, "art": "sonst", "bibliothek": "", "film": None}
    videos, namen, n = [], [name], 0
    if ist_ordner:
        for dp, dn, fn in os.walk(path):
            dn[:] = [d for d in dn if not d.startswith((".", "@", "#"))]
            if dp.count(os.sep) - path.count(os.sep) < 2: namen += dn
            for f in fn:
                n += 1
                fl = f.lower(); fp = os.path.join(dp, f)
                try: gr = os.path.getsize(fp)
                except OSError: gr = 0
                e["groesse"] += gr
                if fl.endswith(ca.AUDIO): e["audio"] += 1
                elif fl.endswith(FI.VIDEO): e["video"] += 1; videos.append((gr, fp))
                else: e["sonst"] += 1
            if n > 20000: break
    else:
        e["groesse"] = os.path.getsize(path)
        if name.lower().endswith(FI.VIDEO): e["video"] = 1; videos.append((e["groesse"], path))
        elif name.lower().endswith(ca.AUDIO): e["audio"] = 1
        else: e["sonst"] = 1
    if name.startswith("_"): e["art"] = "backup"
    elif e["audio"] and e["audio"] >= e["video"]:
        e["art"] = "hoerbuch"
        lib = C.CATEGORIES["hoerbuecher"]["lib"]
        autor = hi.find_author(namen, authors)
        if autor:
            for kand in namen:                          # Ordnername, dann die Unterordner: "Autor - Reihe 8 - Titel"
                titel = " - ".join(x for x in hi.parts(hi.clean(kand)) if hi.norm(x) != hi.norm(autor))
                num = hi.series_number(titel)[0] if hi.is_series(os.path.join(lib, autor)) else None
                treffer, art = hi.find_existing(os.path.join(lib, autor), "serie" if num is not None else "hoerbuch", titel, num) if titel else (None, "")
                if treffer: e["bibliothek"] = f"{autor}/{os.path.basename(treffer)}"; break
        if not e["bibliothek"]:                         # Ordner ohne Autor: gibt es genau ein Album mit diesem Titel?
            k = hi.norm(hi.clean(name))
            gleich = [f"{a}/{d}" for a in authors.values() for d in _alben(os.path.join(lib, a)) if k and hi.norm(d) == k]
            if len(gleich) == 1: e["bibliothek"] = gleich[0]
    elif e["video"]:
        e["art"] = "film"
        gr, fp = max(videos)
        g = FI.erkennen(os.path.basename(fp))
        ordner = os.path.dirname(fp)
        try: bei = [os.path.join(ordner, b) for b in os.listdir(ordner) if b.lower().endswith(FI.BEIWERK)] if ist_ordner else []
        except OSError: bei = []
        e["film"] = {"pfad": fp, "name": os.path.basename(fp), "groesse": gr, "vorschlag": g, "beiwerk": bei,
                     "vorhanden": filmbestand.get(FI._key(g["titel"]), []) if g["titel"] else []}
        e["bibliothek"] = ", ".join(e["film"]["vorhanden"])
    return e


_alben_cache = {}


def _alben(author_dir):
    x = _alben_cache.get(author_dir)
    if x and time.time() - x[0] < 120: return x[1]
    try: v = [d.name for d in os.scandir(author_dir) if d.is_dir()]
    except OSError: v = []
    _alben_cache[author_dir] = (time.time(), v)
    return v


@app.get("/api/downloads")
def downloads_overview():
    """Was liegt in den Downloads? Je Ordner: Art, Umfang und ob es den Titel schon in der Bibliothek gibt. Ändert nichts."""
    lib = C.CATEGORIES["hoerbuecher"]["lib"]
    authors = hi.library_index(lib) if os.path.isdir(lib) else {}
    bestand = {}
    for k, n in FI.bestand():
        bestand.setdefault(FI._key(re.sub(r"\s*[\(\{].*$", "", os.path.splitext(n)[0])), []).append(f"{k}/{n}")
    gruppen = []
    for w in dl_wurzeln():
        lose = {"name": "", "pfad": w, "eintraege": []}
        try: oben = sorted(os.scandir(w), key=lambda x: x.name.lower())
        except OSError: continue
        for o in oben:
            if o.name.startswith((".", "@", "#")): continue
            if not o.is_dir(): lose["eintraege"].append(_dl_eintrag(o.path, o.name, False, authors, bestand)); continue
            g = {"name": o.name, "pfad": o.path, "eintraege": []}
            try: innen = sorted(os.scandir(o.path), key=lambda x: x.name.lower())
            except OSError: innen = []
            for x in innen[:300]:
                if x.name.startswith((".", "@", "#")): continue
                g["eintraege"].append(_dl_eintrag(x.path, x.name, x.is_dir(), authors, bestand))
            g["medien"] = sum(1 for x in g["eintraege"] if x["art"] in ("hoerbuch", "film"))
            gruppen.append(g)
        if lose["eintraege"]: lose["medien"] = sum(1 for x in lose["eintraege"] if x["art"] in ("hoerbuch", "film")); gruppen.append(lose)
    gruppen.sort(key=lambda g: (-(g["medien"] > 0), g["name"].lower()))
    return {"wurzeln": dl_wurzeln(), "gruppen": gruppen, "kategorien": FI.kategorien(),
            "hinweise": [f"Der Ordnername „{g['name']}“ endet auf ein Leerzeichen – Windows und die Einstellungen kommen damit nicht zurecht. Bitte umbenennen."
                         for g in gruppen if g["name"] != g["name"].strip()]}


# --------------------------------------------------------------------------- Film-Bibliothek umbauen
def umbau_plan(body):
    try:
        eigene = {str(k): str(v)[:250] for k, v in (body.get("namen") or {}).items()}
        return U.plan(body.get("kategorien") or [], body.get("ziel"), bool(body.get("vereinheitlichen", True)), eigene)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/umbau/plan")
def umbau_preview(body: dict = Body(...)):
    return umbau_plan(body)


@app.post("/api/umbau/anwenden")
def umbau_apply(body: dict = Body(...)):
    p = umbau_plan(body)                              # immer frisch planen, nie einem Plan aus dem Browser trauen
    if not p["filme"]: raise HTTPException(400, "Es gibt nichts umzustellen.")
    if int(body.get("erwartet", -1)) != len(p["filme"]): raise HTTPException(409, "Die Bibliothek hat sich seit der Vorschau geändert. Bitte Vorschau neu laden.")
    betroffen = [os.path.join(C.CATEGORIES["filme"]["lib"], k) for k in p["kategorien"]]
    laeuft = [] if body.get("trotz_wiedergabe") else P.playing_in(betroffen)
    if laeuft: raise HTTPException(409, {"grund": "wiedergabe", "titel": [f"{s['kopf']} ({s['benutzer'] or s['geraet']})" for s in laeuft]})
    return J.start("umbau", f"Filme umstellen: {len(p['filme'])} Filme", lambda job: U.anwenden(p, log=job.log, stop=lambda: job.stop), schreibend=True).info()


@app.get("/api/umbau/protokolle")
def umbau_logs():
    return U.protokolle()


@app.post("/api/umbau/zurueck")
def umbau_undo(body: dict = Body(...)):
    name = str(body.get("name", ""))
    if not any(p["name"] == name and not p["zurueckgenommen"] for p in U.protokolle()): raise HTTPException(404, "Protokoll nicht gefunden oder schon zurückgenommen")
    return J.start("umbau", f"Umstellung zurücknehmen: {name}", lambda job: U.zuruecknehmen(name, log=job.log), schreibend=True).info()


@app.get("/api/umbau/plex")
def umbau_plex():
    """Abgleich: Kennt Plex jede Filmdatei, hat es sie zugeordnet, und stimmt das Jahr mit dem Dateinamen überein?"""
    pf = plex_call(P.filme)
    key = lambda p: os.path.basename(p.replace("\\", "/")).lower()
    in_plex = {key(x["datei"]): x for x in pf}
    fehlt, unerkannt, jahr = [], [], []
    lokal = U.dateien()
    for rel in lokal:
        x = in_plex.get(key(rel))
        if not x: fehlt.append(rel); continue
        if not x["erkannt"]: unerkannt.append(rel)
        m = re.search(r"\(((?:19|20)\d{2})\)", os.path.basename(rel))
        if m and x["jahr"] and abs(int(m.group(1)) - int(x["jahr"])) > 1: jahr.append({"datei": rel, "plex": f"{x['titel']} ({x['jahr']})"})
    return {"dateien": len(lokal), "in_plex": len(lokal) - len(fehlt), "fehlt": fehlt[:500], "unerkannt": unerkannt[:500], "jahr": jahr[:500]}


# --------------------------------------------------------------------------- Plex
def plex_call(fn, *a):
    try:
        return fn(*a)
    except P.PlexError as e:
        raise HTTPException(502, str(e))


@app.get("/api/plex/status")
def plex_status():
    return P.status()


@app.post("/api/plex/server")
def plex_server(body: dict = Body(...)):
    return {"url": plex_call(P.set_url, body.get("url", ""))}


@app.post("/api/plex/pin")
def plex_pin():
    return plex_call(P.pin_new)


@app.get("/api/plex/pin/{pin_id}")
def plex_pin_check(pin_id: int):
    return {"verbunden": plex_call(P.pin_check, pin_id)}


@app.post("/api/plex/trennen")
def plex_disconnect():
    P.disconnect()
    return {"ok": True}


@app.get("/api/plex/wiedergaben")
def plex_sessions():
    return plex_call(P.sessions)


@app.get("/api/plex/bild")
def plex_image(pfad: str):
    data, ct = plex_call(P.image, pfad)
    return Response(data, media_type=ct or "image/jpeg", headers={"Cache-Control": "max-age=3600"})


@app.get("/api/plex/verlauf")
def plex_history():
    return plex_call(P.verlauf, 10)


@app.get("/api/plex/datei")
def plex_file(key: str):
    return plex_call(P.datei, key)


# --------------------------------------------------------------------------- Serien einsortieren, Bestand prüfen, Hörbuch-Qualität
def _serien_eintrag(e):
    """Eingaben eines Eintrags prüfen: (Quelle, Ziel, ersetzt, backup, Serie neu?)."""
    quelle = allowed(e.get("quelle", ""), extra=dl_wurzeln())
    if not inside(quelle, [C.FILM_DOWNLOADS_DIR, C.UPLOAD_DIR] + dl_wurzeln()) or inside(quelle, [c["lib"] for c in C.CATEGORIES.values()]): raise HTTPException(403, "Quelle liegt nicht in den Downloads")
    if not quelle.lower().endswith(FI.VIDEO): raise HTTPException(400, "Keine Videodatei")
    try:
        dst, bekannt = PF.serien_ziel(e.get("gruppe"), e.get("serie"), e.get("staffel"), e.get("episoden") or [], e.get("titel"), os.path.splitext(quelle)[1])
    except ValueError as ex:
        raise HTTPException(400, str(ex))
    ersetzt = e.get("ersetzt") or ""
    if ersetzt:
        ersetzt = allowed(ersetzt)
        if not inside(ersetzt, [C.CATEGORIES["serien"]["lib"]]) or not ersetzt.lower().endswith(FI.VIDEO) or not os.path.isfile(ersetzt): raise HTTPException(403, "Ersetzen geht nur bei Folgen in der Serien-Bibliothek.")
    return quelle, dst, ersetzt, e.get("backup", True) is not False, not bekannt


@app.get("/api/serien/quellen")
def serien_sources():
    return {"gruppen": PF.gruppen(), "dateien": PF.serien_quellen(dl_wurzeln() or [C.FILM_DOWNLOADS_DIR], ohne=[C.DOWNLOADS_DIR]),
            "ordner": dl_wurzeln() or [C.FILM_DOWNLOADS_DIR], "min": qual_load()["serien"], "bibliothek": os.path.isdir(C.CATEGORIES["serien"]["lib"])}


@app.post("/api/serien/ziel")
def serien_target(body: dict = Body(...)):
    try:
        quelle, dst, ersetzt, backup, neu = _serien_eintrag(body)
    except HTTPException as e:
        if e.status_code == 400: return {"ok": False, "fehler": str(e.detail)}
        raise
    belegt = os.path.exists(dst)
    frei = not belegt or (ersetzt and norm(ersetzt) == norm(dst))
    return {"ok": bool(frei), "ziel": dst, "neue_serie": neu, "fehler": "" if frei else "Diese Folge liegt unter diesem Namen schon in der Bibliothek."}


@app.post("/api/serien/einsortieren")
def serien_move(body: dict = Body(...)):
    ee = [_serien_eintrag(e) for e in (body.get("eintraege") or [])[:500]]
    if not ee: raise HTTPException(400, "Nichts ausgewählt")
    for quelle, dst, ersetzt, backup, neu in ee:
        if os.path.exists(dst) and not (ersetzt and norm(ersetzt) == norm(dst)): raise HTTPException(409, f"Diese Folge liegt schon in der Bibliothek: {os.path.basename(dst)}")
    if len({norm(x[1]) for x in ee}) != len(ee): raise HTTPException(400, "Zwei Dateien hätten dasselbe Ziel.")

    def run(job):
        out = []
        for i, (quelle, dst, ersetzt, backup, neu) in enumerate(ee, 1):
            if job.stop: raise InterruptedError
            job.log(f"== {i}/{len(ee)}  {os.path.basename(dst)}")
            try:
                out.append(dict(PF.serien_verschieben(quelle, dst, ersetzt, backup, log=job.log, stop=lambda: job.stop), ok=True))
            except Exception as ex:
                job.log(f"FEHLER: {ex}"); out.append({"ziel": dst, "ok": False, "fehler": str(ex)})
        job.log(f"Fertig: {sum(1 for x in out if x['ok'])} von {len(out)} einsortiert.")
        return {"ergebnisse": out}
    return J.start("film", f"Serien einsortieren: {len(ee)} " + ("Folge" if len(ee) == 1 else "Folgen"), run, schreibend=True).info()


@app.get("/api/bestand")
def bestand_check(bereich: str, neu: bool = False):
    """Namen und Struktur der Film- oder Serien-Bibliothek prüfen. Liest nur."""
    if bereich not in ("filme", "serien"): raise HTTPException(400, "Bereich unbekannt")
    if not os.path.isdir(C.CATEGORIES[bereich]["lib"]): raise HTTPException(404, "Bibliothek nicht gefunden: " + C.CATEGORIES[bereich]["lib"])
    return (PF.filme_pruefen if bereich == "filme" else PF.serien_pruefen)(neu)


@app.get("/api/hoerbuecher/qualitaet")
def hq_get():
    d, q = PF.hq_laden(), qual_load()
    ign = set(ign_load()["qualitaet"])
    alben = []
    for a in d["alben"]:
        zu_klein = bool(q["hb_cover"]) and min(a["cover"] or [0, 0]) < q["hb_cover"]
        zu_duenn = bool(q["hb_kbit"]) and 0 < a["kbit"] < q["hb_kbit"]
        if zu_klein or zu_duenn: alben.append(dict(a, zu_klein=zu_klein, zu_duenn=zu_duenn, ignoriert=("hb|" + a["rel"]) in ign))
    return {"zeit": d["zeit"], "gesamt": len(d["alben"]), "kbit": q["hb_kbit"], "cover": q["hb_cover"], "stufen_kbit": HB_KBIT, "stufen_cover": HB_COVER,
            "ohne_cover": sum(1 for a in d["alben"] if not max(a["cover"] or [0, 0])), "alben": alben,
            "laeuft": next((j.id for j in J.running() if j.kind == "hoerqual"), "")}


@app.post("/api/hoerbuecher/qualitaet/einlesen")
def hq_scan():
    if any(j.kind == "hoerqual" for j in J.running()): raise HTTPException(409, "Das Einlesen läuft schon.")
    return J.start("hoerqual", "Hörbücher: Bitrate und Cover einlesen", lambda job: PF.hq_einlesen(find_cover, hi.embedded_cover, log=job.log, stop=lambda: job.stop)).info()


# --------------------------------------------------------------------------- Mindestauflösung
QUAL_FILE = os.path.join(C.DATA_DIR, "qualitaet.json")
STUFEN = [0, 480, 576, 720, 1080, 2160]              # 0 = Regel aus
HB_KBIT = [0, 48, 64, 96, 128, 192]                  # Hörbücher: Mindestbitrate in kbit/s
HB_COVER = [0, 300, 500, 1000, 1400]                 # und kürzere Kante des Covers in Pixeln


def qual_load():
    try:
        d = json.load(open(QUAL_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    out = {k: d[k] if d.get(k) in STUFEN else 720 for k in ("filme", "serien")}
    out["hb_kbit"] = d["hb_kbit"] if d.get("hb_kbit") in HB_KBIT else 64
    out["hb_cover"] = d["hb_cover"] if d.get("hb_cover") in HB_COVER else 500
    return out


@app.post("/api/qualitaet")
def qual_set(body: dict = Body(...)):
    d = qual_load()
    erlaubt = {"filme": STUFEN, "serien": STUFEN, "hb_kbit": HB_KBIT, "hb_cover": HB_COVER}
    if body.get("bereich") not in erlaubt or body.get("min") not in erlaubt[body["bereich"]]: raise HTTPException(400, "Bereich oder Stufe unbekannt")
    d[body["bereich"]] = body["min"]
    tmp = QUAL_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh)
    os.replace(tmp, QUAL_FILE)
    return d


@app.get("/api/qualitaet")
def qual_get(bereich: str, neu: bool = False):
    """Filme bzw. Episoden, deren beste vorhandene Fassung unter der gewünschten Mindestauflösung liegt (Angaben aus Plex)."""
    if bereich not in ("filme", "serien"): raise HTTPException(400, "Bereich unbekannt")
    mind = qual_load()[bereich]
    vs = plex_call(P.videos, bereich, neu)
    ign = set(ign_load()["qualitaet"])
    verteilung = {}
    for v in vs: verteilung[v["stufe"]] = verteilung.get(v["stufe"], 0) + 1
    schlecht = [v for v in vs if 0 < v["stufe"] < mind]
    offen = [v for v in schlecht if v["datei"] not in ign]
    out = {"min": mind, "stufen": STUFEN, "gesamt": len(vs), "unbekannt": verteilung.get(0, 0), "verteilung": sorted(verteilung.items()),
           "verstoesse": len(offen), "ignoriert": [v["datei"] for v in schlecht if v["datei"] in ign]}
    if bereich == "filme":
        out["filme"] = sorted(offen, key=lambda v: (v["stufe"], v["titel"].lower()))[:1500]
    else:
        je = {}
        for v in vs: je[v["kopf"]] = je.get(v["kopf"], 0) + 1
        gruppen = {}
        for v in offen:
            g = gruppen.setdefault(v["kopf"], {"kopf": v["kopf"], "bild": v["bild"], "bereich": v["bereich"], "gesamt": je[v["kopf"]], "episoden": [],
                                                 "bewertung": v.get("bewertung"), "eigene": v.get("eigene")})
            g["episoden"].append({k: v[k] for k in ("key", "nr", "titel", "stufe", "px", "datei")})
        for g in gruppen.values():
            g["episoden"].sort(key=lambda e: e["nr"]); g["anzahl"] = len(g["episoden"]); g["schlechteste"] = min(e["stufe"] for e in g["episoden"])
        out["serien"] = sorted(gruppen.values(), key=lambda g: (-g["anzahl"], g["kopf"].lower()))
    return out


# --------------------------------------------------------------------------- Merkliste
@app.get("/api/merkliste")
def merk_list():
    return {"eintraege": M.alle(), "typen": M.TYPEN, "gruende": M.GRUENDE}


@app.post("/api/merkliste")
def merk_new(body: dict = Body(...)):
    try:
        return M.neu(body)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.patch("/api/merkliste/{eid}")
def merk_change(eid: str, body: dict = Body(...)):
    e = M.aendern(eid, body)
    if not e: raise HTTPException(404)
    return e


@app.delete("/api/merkliste/{eid}")
def merk_delete(eid: str):
    if not M.loeschen(eid): raise HTTPException(404)
    return {"ok": True}


# --------------------------------------------------------------------------- Oberfläche
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"), headers={"Cache-Control": "no-cache"})


@app.get("/healthz")
def health():
    return {"ok": True}
