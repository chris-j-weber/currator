# Currator

A web UI that keeps a media library on a NAS in order: check audiobooks, movies and TV series, give them clean names and file them so that Plex (or Jellyfin) matches them correctly.

Currator only organises what is already there. It deliberately has **no** indexer, torrent or download features.

> The user interface is currently in German. The German menu names are given in brackets below.

## Features

**Audiobooks**
- **Import** (Einpflegen): pick a folder on the NAS or upload one (folders, files, ZIP). The analysis runs with a live log: completeness, defects (ffmpeg decodes every file), comparison with the library and with an existing version, year and cover from iTunes. Author, title, episode, year, narrator, cover and track titles can be adjusted before importing. A replaced version is moved to the backup folder, never deleted.
- **Check** (Prüfen): a report of errors and hints per album against the tagging convention. Changes nothing.
- **New episodes** (Neue Folgen): compares audio drama series with the iTunes catalogue once a day and shows announced, new and missing episodes.

**Movies**
- **File** (Einsortieren): move files from the downloads folder into a category of the library and rename them to `Title (Year).ext`. Title, year and quality hints are suggested from the file name. Copies, verifies the size and only then removes the source; existing files are never overwritten.
- **Restructure** (Struktur umbauen): converts the library between `Category/Title (Year).ext` and `Category/Title (Year)/Title (Year).ext` and normalises names, with suggestions for movies lacking a clean year. Preview before the run, rename only, a log per run with undo. The Plex comparison then shows what Plex does not know or has not matched.

**TV series**
- **New episodes** (Neue Episoden): compares series folders (files named `SxxEyy`) with the free TVmaze database once a day. Series can be matched by hand or paused.

**Plex**
- **Now playing** (Läuft gerade): link once by code (`plex.tv/link`); Currator then shows current playback, also on the home page. "Report a problem" adds title, file and position to the watchlist. Anything that is being played is not replaced or renamed without asking.
- **Watchlist** (Merkliste): entries for faulty, low-quality, incomplete or upcoming titles. Changes nothing in the media.

Individual hits in the two "new episodes" views can be dismissed as done.

## Installation with Docker

1. Clone the repository to the NAS.
2. Copy `.env.example` to `.env` and set at least `MEDIA_ROOT` and `DOWNLOADS_ROOT` (your two root folders on the host), `PUID`/`PGID` and `PLEX_URL`. `docker-compose.yml` itself needs no changes.
3. `docker compose up -d --build`
4. Open `http://<NAS-IP>:8080` in a browser (user `admin`).
5. Under **Einstellungen** (settings), choose which subfolders hold audiobooks, movies, series and downloads.

**Portainer**: create a stack from this Git repository (compose path `docker-compose.yml`) and enter the values from `.env.example` as stack environment variables. To update, use "Pull and redeploy" on the stack.

All app data (settings, Plex link, watchlist, logs) lives in the mounted `data/` folder and survives updates. `data/` does not belong in the repository – it also holds the Plex credentials.

**Write permissions**: the container writes to the library and the downloads folder. It runs as `PUID:PGID`; set these to the owner of your media files.

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `STAMMORDNER` | – | Root folders, `Name=/path,Name2=/path2` – folders can only be chosen below these in the app |
| `APP_PASSWORD` | empty | Password protection (HTTP Basic). Empty = open, acceptable only inside a home network |
| `APP_USER` | `admin` | User name |
| `PLEX_URL` | – | Address of the Plex server, e.g. `http://<NAS-IP>:32400` |
| `FOLGEN_AUTO` | `1` | `0` turns off the daily check for new episodes |
| `CHECK_WORKERS` | `2` | Parallel defect checks, 1 = lightest |
| `DATA_DIR` | `/data` | App data |
| `AUDIOBOOKS_DIR`, `DOWNLOADS_DIR`, `BACKUP_DIR`, `BOOKS_DIR`, `MOVIES_DIR`, `FILM_DOWNLOADS_DIR`, `SERIES_DIR`, `MUSIC_DIR` | – | Defaults per media type; can be changed in the app under settings |

The compose file derives these from variables (see `.env.example`): `MEDIA_ROOT`, `DOWNLOADS_ROOT`, `CURRATOR_DATA`, `CURRATOR_PORT`, `PUID`, `PGID` and the optional `*_SUBDIR` values.

`data/alias.json` (optional) maps folder names of audio drama series to their name in the iTunes catalogue: `{"folder name": "Name in catalogue"}`.

## Running locally (without Docker)

```
pip install -r requirements.txt
```

Then copy `start_lokal.example.bat` to `start_lokal.bat`, adjust the paths and run it. Without ffmpeg on the PATH only the MP3 frame structure is checked.

## Layout

```
Dockerfile, docker-compose.yml, requirements.txt
app/
  main.py       API (FastAPI): file browser, upload, jobs with live log (SSE)
  config.py     paths and settings
  jobs.py       background jobs
  core/         audiobook tools: check, import, covers
  folgen.py     new audiobook episodes (iTunes)   serien.py   new TV episodes (TVmaze)
  filme.py      filing movies                     umbau.py    restructuring
  plex.py       link, playback                    merkliste.py  watchlist
  static/       UI: index.html, app.css, app.js (no build step, no CDN)
```
