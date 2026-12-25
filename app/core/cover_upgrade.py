r"""cover_upgrade.py – kleine eingebettete Cover einer Hörspiel-Serie durch größere aus iTunes oder Deezer ersetzen.

Aufruf:
  python cover_upgrade.py "<SERIEN-ORDNER>" plan  [--min 1000] [--suchname "NAME"] [--nur 029,088] [--out ORDNER]
  python cover_upgrade.py "<SERIEN-ORDNER>" apply [--out ORDNER]

Ordner-Schema wie im NAS: <Serie>\NNN - <Serie> - <Titel>\*.mp3 (ggf. CD-Unterordner).

plan:  misst das eingebettete Cover (erste MP3 je Album), sucht für Alben unter --min Pixel (kurze Seite) ein größeres Cover
       (erst iTunes 1200 px, dann Deezer 1200 px), lädt es nach <out>\neu\NNN.jpg, sichert das alte nach <out>\alt\NNN.jpg,
       schreibt <out>\cover_upgrade_plan.csv und einen Kontaktabzug <out>\Kontaktabzug.jpg (links alt, rechts neu).
       Ein Kandidat gilt nur als "besser", wenn er größer ist UND seine Schärfe (Laplace-Varianz bei 500 px) nicht
       unter der des alten Bildes liegt. Alles andere wird nur protokolliert, nicht übernommen.
apply: bettet die Bilder mit Status "besser" in alle MP3s des Albums ein (ID3v2.3, APIC Front) und schreibt cover.jpg.
Nichts wird gelöscht; die alten Cover liegen weiter unter <out>\alt.
"""
import os, re, io, csv, sys, json, time, argparse, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from mutagen.id3 import ID3, APIC
from PIL import Image, ImageDraw, ImageFilter, ImageStat

UA = {"User-Agent": "Mozilla/5.0"}
BAD = ("live", "video", "kids", "dr3i", "hörbuch", "hoerbuch", "sampler", "box", "best of", "soundtrack", "hörspielmusik", "single")


def norm(s):
    s = s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    return re.sub(r"[^a-z0-9]", "", s)


def get(url, retries=4, timeout=40):
    for i in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:
            time.sleep(20 * (i + 1) if ("429" in str(e) or "403" in str(e)) else 3)
    return None


def mp3s(folder):
    for dp, dn, fn in os.walk(folder):
        for f in sorted(fn):
            if f.lower().endswith(".mp3"):
                yield os.path.join(dp, f)


def first_apic(folder):
    for p in mp3s(folder):
        try:
            a = ID3(p).getall("APIC")
            return a[0].data if a else b""
        except Exception:
            return b""
    return b""


def dims(data):
    try:
        im = Image.open(io.BytesIO(data)); return im.size
    except Exception:
        return (0, 0)


def sharpness(data):
    """Laplace-Varianz auf 500 px Graustufen – vergleichbar über verschiedene Originalgrößen."""
    try:
        im = Image.open(io.BytesIO(data)).convert("L").resize((500, 500), Image.LANCZOS)
    except Exception:
        return 0.0
    lap = im.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1))
    return round(ImageStat.Stat(lap).var[0], 1)


def match_name(name, num, title):
    """Bewertet einen Albumnamen gegen Folgennummer/Titel: 3 = 'Folge N:' / 'NNN/', 2 = Nummer enthalten, 1 = Titel gleich."""
    nl = name.lower().strip()
    other = re.search(r"\bfolge\s*0*(\d+)\b", nl)
    if other and int(other.group(1)) != num:
        return 0
    m = re.match(r"^0*(\d+)\s*[/:\-–]", nl)
    if m and int(m.group(1)) != num:
        return 0
    if re.match(r"^folge\s*0*%d\s*[:\-–/]" % num, nl) or re.match(r"^0*%d\s*[/:\-–]" % num, nl):
        return 3
    if re.search(r"\bfolge\s*0*%d\b" % num, nl):
        return 2
    t = norm(re.sub(r"^(folge\s*\d+|\d+)\s*[:\-–/]\s*", "", nl))
    if t and t == norm(title):
        return 1
    return 0


def artist_key(s):
    """Künstlername vergleichbar machen, aber ? und ! behalten ('Serie ???' ist nicht 'Serie !!!')."""
    return re.sub(r"\s+", " ", s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")).strip()


def artist_ok(artist, suchname, serie):
    a = artist_key(artist)
    return bool(a) and any(a == k or a.startswith(k + " ") for k in (artist_key(suchname), artist_key(serie)))


def search_itunes(num, title, suchname, serie):
    for q in (f"{suchname} Folge {num}", f"{suchname} {title}"):
        data = get("https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": q, "country": "de", "media": "music", "entity": "album", "limit": 50}))
        time.sleep(3.5)
        if not data:
            continue
        cands = []
        for c in json.loads(data).get("results", []):
            name, artist = c.get("collectionName", ""), c.get("artistName", "")
            if not artist_ok(artist, suchname, serie) or any(b in (artist + " " + name).lower() for b in BAD):
                continue
            s = match_name(name, num, title)
            if s and c.get("artworkUrl100"):
                cands.append((s, c.get("trackCount", 0), name, c["artworkUrl100"].replace("100x100bb", "1200x1200bb")))
        if cands:
            cands.sort(reverse=True); s, tc, name, url = cands[0]
            return "iTunes", name, url
    return None


def search_deezer(num, title, suchname, serie):
    for q in (f"{suchname} Folge {num}", f"{suchname} {title}", f"{suchname} {num:03d}"):
        data = get("https://api.deezer.com/search/album?" + urllib.parse.urlencode({"q": q, "limit": 25}))
        time.sleep(1)
        if not data:
            continue
        cands = []
        for a in json.loads(data).get("data", []):
            name, artist = a.get("title", ""), a.get("artist", {}).get("name", "")
            if not artist_ok(artist, suchname, serie) or any(b in (artist + " " + name).lower() for b in BAD):
                continue
            s = match_name(name, num, title)
            if s and a.get("cover_xl"):
                cands.append((s, a.get("nb_tracks", 0), name, a["cover_xl"].replace("1000x1000", "1200x1200")))
        if cands:
            cands.sort(reverse=True); s, tc, name, url = cands[0]
            return "Deezer", name, url
    return None


def contact_sheet(rows, out, per_sheet=8):
    """Kontaktabzüge mit je per_sheet Alben: links alt, rechts neu. Dateien Kontaktabzug_1.jpg, _2.jpg …"""
    rows = [r for r in rows if r.get("neu_bild")]
    cell, pad = 300, 8
    stem, ext = os.path.splitext(out)
    for s in range(0, len(rows), per_sheet):
        chunk = rows[s:s + per_sheet]
        sheet = Image.new("RGB", (2 * cell + 3 * pad, len(chunk) * (cell + 40 + pad) + pad), "white")
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(chunk):
            y = pad + i * (cell + 40 + pad)
            for j, key in enumerate(("alt_bild", "neu_bild")):
                try:
                    im = Image.open(r[key]).convert("RGB"); im.thumbnail((cell, cell)); sheet.paste(im, (pad + j * (cell + pad), y + 20))
                except Exception:
                    pass
            d.text((pad, y + 2), f"{r['num']} {r['titel'][:40]}   alt {r['alt_px']} ({r['alt_schaerfe']})   neu {r['neu_px']} ({r['neu_schaerfe']})   {r['quelle']}   -> {r['status']}", fill="black")
        sheet.save(f"{stem}_{s // per_sheet + 1}{ext}", quality=85)


def embed(folder, data):
    bad = []
    for p in mp3s(folder):
        try:
            t = ID3(p); t.delall("APIC"); t.add(APIC(encoding=0, mime="image/jpeg", type=3, desc="Cover", data=data)); t.save(p, v2_version=3, v1=1)
        except Exception as e:
            bad.append(f"{p}: {e}")
    open(os.path.join(folder, "cover.jpg"), "wb").write(data)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("phase", choices=["plan", "apply"])
    ap.add_argument("--min", type=int, default=1000, help="kurze Seite in px, darunter wird gesucht")
    ap.add_argument("--suchname", default="", help="Name der Serie bei iTunes/Deezer, falls er vom Ordnernamen abweicht")
    ap.add_argument("--nur", default="", help="nur diese Folgennummern, z. B. 029,088")
    ap.add_argument("--out", default="", help="Arbeitsordner (Standard: Berichte\\Cover_<Serie> neben diesem Skript)")
    ap.add_argument("--trotzdem", action="store_true", help="apply: auch Zeilen mit Status 'unschärfer' übernehmen (nach Sichtkontrolle des Kontaktabzugs)")
    a = ap.parse_args()
    root = a.root.rstrip("\\/"); serie = os.path.basename(root)
    suchname = a.suchname or serie
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "Berichte", "Cover_" + re.sub(r"[^\w\- ]", "", serie).strip().replace(" ", "_"))
    os.makedirs(os.path.join(out, "neu"), exist_ok=True); os.makedirs(os.path.join(out, "alt"), exist_ok=True)
    plan_csv = os.path.join(out, "cover_upgrade_plan.csv")
    FIELDS = ["num", "ordner", "titel", "alt_px", "alt_schaerfe", "quelle", "treffer", "url", "neu_px", "neu_schaerfe", "status", "alt_bild", "neu_bild"]
    nur = {int(x) for x in re.findall(r"\d+", a.nur)} if a.nur else None

    if a.phase == "plan":
        albums = []
        for d in sorted(os.listdir(root)):
            m = re.match(r"^(\d+)\s*-\s*(.+?)\s*-\s*(.+)$", d)
            if not m or not os.path.isdir(os.path.join(root, d)):
                continue
            num, title = int(m.group(1)), m.group(3)
            if nur is not None and num not in nur:
                continue
            albums.append((num, d, title))
        print(f"{len(albums)} Alben, messe eingebettete Cover …", flush=True)
        with ThreadPoolExecutor(max_workers=12) as ex:
            olds = list(ex.map(lambda t: first_apic(os.path.join(root, t[1])), albums))
        rows = []
        for (num, d, title), old in zip(albums, olds):
            w, h = dims(old)
            if min(w, h) >= a.min:
                continue
            row = {"num": f"{num:03d}", "ordner": d, "titel": title, "alt_px": f"{w}x{h}", "alt_schaerfe": sharpness(old), "quelle": "", "treffer": "", "url": "", "neu_px": "", "neu_schaerfe": "", "status": "", "alt_bild": "", "neu_bild": ""}
            if old:
                row["alt_bild"] = os.path.join(out, "alt", f"{num:03d}.jpg"); open(row["alt_bild"], "wb").write(old)
            res = search_itunes(num, title, suchname, serie) or search_deezer(num, title, suchname, serie)
            if not res:
                row["status"] = "nichts gefunden"; rows.append(row); print(f"  {num:03d} {title[:40]:40} alt {w}x{h}  -> nichts gefunden", flush=True); continue
            row["quelle"], row["treffer"], row["url"] = res
            data = get(res[2])
            if not data or data[:2] != b"\xff\xd8":
                row["status"] = "Download fehlgeschlagen"; rows.append(row); print(f"  {num:03d} Download fehlgeschlagen", flush=True); continue
            nw, nh = dims(data); row["neu_px"] = f"{nw}x{nh}"; row["neu_schaerfe"] = sharpness(data)
            row["neu_bild"] = os.path.join(out, "neu", f"{num:03d}.jpg"); open(row["neu_bild"], "wb").write(data)
            if min(nw, nh) <= min(w, h):
                row["status"] = "nicht größer"
            elif row["neu_schaerfe"] < row["alt_schaerfe"] * 0.9:
                row["status"] = "unschärfer"
            else:
                row["status"] = "besser"
            rows.append(row)
            print(f"  {num:03d} {title[:40]:40} alt {w}x{h} ({row['alt_schaerfe']})  neu {nw}x{nh} ({row['neu_schaerfe']})  {res[0]:6} '{res[1][:45]}'  -> {row['status']}", flush=True)
        with open(plan_csv, "w", newline="", encoding="utf-8-sig") as fh:
            wr = csv.DictWriter(fh, fieldnames=FIELDS); wr.writeheader(); wr.writerows(rows)
        contact_sheet(rows, os.path.join(out, "Kontaktabzug.jpg"))
        print(f"\nPlan: {plan_csv}\nKontaktabzug: {os.path.join(out, 'Kontaktabzug.jpg')}")
        print("besser:", sum(r["status"] == "besser" for r in rows), " | nicht übernommen:", sum(r["status"] != "besser" for r in rows))

    else:
        ok = ("besser", "unschärfer") if a.trotzdem else ("besser",)
        rows = [r for r in csv.DictReader(open(plan_csv, encoding="utf-8-sig")) if r["status"] in ok]
        if nur is not None:
            rows = [r for r in rows if int(r["num"]) in nur]
        print(f"{len(rows)} Alben werden aktualisiert …", flush=True)
        for r in rows:
            data = open(r["neu_bild"], "rb").read()
            bad = embed(os.path.join(root, r["ordner"]), data)
            chk = dims(first_apic(os.path.join(root, r["ordner"])))
            print(f"  {r['num']} {r['titel'][:40]:40} -> {chk[0]}x{chk[1]} {'OK' if not bad else 'FEHLER ' + '; '.join(bad)}", flush=True)
        print("fertig")


if __name__ == "__main__":
    main()
