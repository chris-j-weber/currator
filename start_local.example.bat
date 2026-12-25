@echo off
rem Runs Currator locally on this PC (without Docker).
rem Copy to start_local.bat and adjust the paths. Reachable only from this PC: http://localhost:8090
cd /d "%~dp0app"
set ROOT_FOLDERS=Media=\\NAS\media,Inbox=\\NAS\inbox
set AUDIOBOOKS_DIR=\\NAS\media\audiobooks
set DOWNLOADS_DIR=\\NAS\inbox\audiobooks
set BOOKS_DIR=\\NAS\media\books
set MOVIES_DIR=\\NAS\media\movies
set FILM_DOWNLOADS_DIR=\\NAS\inbox\movies
set SERIES_DIR=\\NAS\media\series
set PLEX_URL=http://NAS:32400
set DATA_DIR=%~dp0data
set PYTHONIOENCODING=utf-8
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8090"
python -m uvicorn main:app --host 127.0.0.1 --port 8090 --no-access-log
pause
