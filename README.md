# Currator

A web UI that keeps a media library on a NAS in order: check audiobooks, movies and TV series, give them clean names and file them so that Plex (or Jellyfin) matches them correctly.

Currator only organises what is already there. It deliberately has **no** indexer, torrent or download features.

The interface is available in English and German. It follows the browser language and can be switched in the sidebar.

## Features

**Audiobooks**
- **Import**: pick a folder on the NAS or upload one (folders, files, ZIP). The analysis runs with a live log: completeness, defects (ffmpeg decodes every file), comparison with the library and with an existing version, year and cover from iTunes. Author, title, episode, year, narrator, cover and track titles can be adjusted before importing. A replaced version is moved to the backup folder, never deleted.
- **Check**: a report of errors and hints per album against the tagging convention. Changes nothing.
- **New episodes**: compares audio drama series with the iTunes catalogue once a day and shows announced, new and missing episodes.
- **Quality**: lists albums below a minimum bitrate or with a cover smaller than a minimum size. Read-only.

**Movies**
- **File**: move files from the downloads folder into a category of the library and rename them to `Title (Year).ext`. Title, year and quality hints are suggested from the file name. Copies, verifies the size and only then removes the source; existing files are never overwritten.
- **Restructure**: converts the library between `Category/Title (Year).ext` and `Category/Title (Year)/Title (Year).ext` and normalises names, with suggestions for movies lacking a clean year. Preview before the run, rename only, a log per run with undo. The Plex comparison then shows what Plex does not know or has not matched.
- **Check library**: finds duplicate movies, names without `Title (Year)`, release tags in names, orphaned subtitles and leftovers. Read-only.
- **Replace and combine**: an existing version can be replaced on request (the old one goes to the backup folder), or two versions of the same cut can be combined into one file with the better picture and the audio tracks of both, without re-encoding.

**TV series**
- **New episodes**: compares series folders (files named `SxxEyy`) with the free TVmaze database once a day. Automatic matches that are not unambiguous must be confirmed before they count; series whose seasons are numbered differently from the catalogue are marked instead of being listed as missing. Series can be matched by hand or paused.
- **File**: moves episodes from the downloads folder into `Group/Series/S01/Series S01E02 Title.ext`, one by one or a whole series at once, with the same replace option as for movies.
- **Check library**: finds duplicate episodes, episodes in the wrong season folder, files without an episode number and leftovers. Read-only.

**Plex**
- **Now playing**: link once by code (`plex.tv/link`); Currator then shows current playback, also on the overview page. "Report a problem" adds title, file and position to the watchlist. Anything that is being played is not replaced or renamed without asking.
- **Watchlist**: entries for faulty, low-quality, incomplete or upcoming titles. Changes nothing in the media.

Individual hits in the two "new episodes" views can be dismissed as done.

Log lines and reports of the audiobook tools are currently written in German only.

## Installation with Docker

1. Clone the repository to the NAS.
2. Copy `.env.example` to `.env` and set at least `MEDIA_ROOT` and `DOWNLOADS_ROOT` (your two root folders on the host), `PUID`/`PGID` and `PLEX_URL`. `docker-compose.yml` itself needs no changes.
3. `docker compose up -d --build`
4. Open `http://<NAS-IP>:8080` in a browser (user `admin`).
5. Under **Settings**, choose which subfolders hold audiobooks, movies, series and downloads.

**Portainer**: create a stack from this Git repository (compose path `docker-compose.yml`) and enter the values from `.env.example` as stack environment variables. To update, use "Pull and redeploy" on the stack.

All app data (settings, Plex link, watchlist, logs) lives in the mounted `data/` folder and survives updates. `data/` does not belong in the repository – it also holds the Plex credentials.

**Write permissions**: the container writes to the library and the downloads folder. It runs as `PUID:PGID`; set these to the owner of your media files.

## Environment variables

Variables of the compose file (see `.env.example`):

| Variable | Default | Meaning |
|---|---|---|
| `MEDIA_ROOT` | – (required) | Host folder that holds the media library |
| `DOWNLOADS_ROOT` | – (required) | Host folder that holds new downloads |
| `CURRATOR_DATA` | `./data` | Host folder for app data |
| `CURRATOR_PORT` | `8080` | Port on the host |
| `PUID`, `PGID` | `1000` | User and group the container runs as |
| `PLEX_URL` | – | Address of the Plex server, e.g. `http://<NAS-IP>:32400` |
| `APP_PASSWORD` | empty | Password protection (HTTP Basic). Empty = open, acceptable only inside a home network |
| `APP_USER` | `admin` | User name |
| `AUTO_CHECK` | `1` | `0` turns off the daily check for new episodes |
| `AUDIOBOOKS_SUBDIR`, `BOOKS_SUBDIR`, `MOVIES_SUBDIR`, `SERIES_SUBDIR`, `MUSIC_SUBDIR` | `Audiobooks`, `Books`, … | Subfolders below `MEDIA_ROOT`; can also be chosen in the app |
| `AUDIOBOOK_DOWNLOADS_SUBDIR`, `MOVIE_DOWNLOADS_SUBDIR` | `Audiobooks`, `Movies` | Subfolders below `DOWNLOADS_ROOT`; can also be chosen in the app |

Variables read by the app itself (set by the compose file, relevant when running without Docker):

| Variable | Meaning |
|---|---|
| `ROOT_FOLDERS` | `Name=/path,Name2=/path2` – folders can only be chosen below these in the app |
| `AUDIOBOOKS_DIR`, `DOWNLOADS_DIR`, `BACKUP_DIR`, `BOOKS_DIR`, `MOVIES_DIR`, `FILM_DOWNLOADS_DIR`, `SERIES_DIR`, `MUSIC_DIR` | Defaults per media type; values saved in the app under Settings win |
| `DATA_DIR` | App data, `/data` in the container |
| `CHECK_WORKERS` | Parallel defect checks, default `2` |

`data/alias.json` (optional) maps folder names of audio drama series to their name in the iTunes catalogue: `{"folder name": "Name in catalogue"}`.

## Running locally (without Docker)

```
pip install -r requirements.txt
```

Then copy `start_local.example.bat` to `start_local.bat`, adjust the paths and run it. Without ffmpeg on the PATH only the MP3 frame structure is checked.

## Layout

```
Dockerfile, docker-compose.yml, .env.example, requirements.txt
app/
  main.py     API (FastAPI): file browser, upload, jobs with live log (SSE), all endpoints
  config.py   paths and settings
  core/       audiobook tools: check, import, covers
  *.py        one module per feature (movies, series, episodes, restructuring, Plex, watchlist)
  static/     UI: index.html, app.css, app.js, i18n.js (no build step, no CDN)
```
