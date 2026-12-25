/* Currator – Sprache. Die Oberfläche ist auf Deutsch geschrieben; für Englisch werden die Texte beim Aufbau der Seite übersetzt.
   {0}, {1} … stehen für eingesetzte Werte. Texte ohne Eintrag bleiben deutsch. */
const LANG = (() => { try { const l = localStorage.getItem("lang"); if (l === "de" || l === "en") return l; } catch (e) { } return (navigator.language || "en").toLowerCase().startsWith("de") ? "de" : "en"; })();
const LOCALE = LANG === "de" ? "de-DE" : "en-GB";
document.documentElement.lang = LANG;

const EN = {
  // ---- Navigation, Allgemeines
  "Übersicht": "Overview", "Hörbücher": "Audiobooks", "Filme": "Movies", "Serien": "TV series", "Musik": "Music", "Plex": "Plex", "System": "System", "Demnächst": "Coming soon", "bald": "soon",
  "Einpflegen": "Import", "Prüfen": "Check", "Neue Folgen": "New episodes", "Einsortieren": "File", "Struktur umbauen": "Restructure", "Neue Episoden": "New episodes",
  "Läuft gerade": "Now playing", "Merkliste": "Watchlist", "Aufgaben": "Jobs", "Einstellungen": "Settings", "NAS-Medien ordnen": "Keep NAS media in order",
  "Hell / Dunkel": "Light / dark", "Version ": "Version ", "Farbe: ": "Colour: ", "Indigo": "Indigo", "Blau": "Blue", "Smaragd": "Emerald", "Rosé": "Rose", "Bernstein": "Amber",
  "Abbrechen": "Cancel", "Schließen": "Close", "Speichern": "Save", "Übernehmen": "Apply", "Wählen": "Select", "Löschen": "Delete", "Leeren": "Clear", "Zurück": "Back", "Suchen": "Search",
  "Aktualisieren": "Refresh", "Durchsuchen": "Browse", "Details": "Details", "Merken": "Remember", "Trennen": "Disconnect", "Alle": "All", "Erledigt": "Done", "Ignorieren": "Dismiss",
  "Fehler": "Error", "FEHLER": "ERROR", "Fehler: ": "Error: ", "**Fehler:**": "**Errors:**", "Hinweis:": "Note:", "Hinweise": "Hints", "Status": "Status", "Start": "Start", "Dauer": "Duration",
  "Titel": "Title", "Titel: ": "Title: ", "Jahr": "Year", "JJJJ": "YYYY", "Datei": "File", "Dateien": "Files", "Ziel": "Target", "Quelle": "Source", "Art": "Type", "| Art": "| Type", "Grund": "Reason", "Notiz": "Note",
  "Format": "Format", "Bitrate": "Bitrate", "Laufzeit": "Running time", "Cover": "Cover", "Alben": "Albums", "Folge": "Episode", "Serie": "Series", "Film": "Movie", "Hörbuch": "Audiobook", "Hörspiel": "Audio drama",
  "Sonstiges": "Other", "Liste": "List", "Kacheln": "Tiles", "Schema": "Scheme", "Katalog": "Catalogue", "Gruppen": "Groups", "Kategorie": "Category", "Kategorien": "Categories", "Aktion": "Action",
  "Befund": "Finding", "Analyse": "Analysis", "Aufgabe": "Job", "Eintrag": "Entry", "Problem": "Problem", "Metadaten": "Metadata", "Protokoll": "Log", "Vorschlag": "Suggestion", "Zuordnung": "Match",
  "Vorschau": "Preview", "Sprecher": "Narrator", "Version": "Version", "E-Books": "E-books", "Stand ": "As of ", "Track ": "Track ", "Stelle ": "Position ", "Konto ": "Account ", "Plan: ": "Plan: ",
  "läuft": "running", "wartet": "waiting", "fertig": "done", "fehler": "error", "abgebrochen": "cancelled", "pausiert": "paused", "puffert": "buffering", "verbunden": "connected", "geplant": "planned",
  "erreichbar": "reachable", "nicht erreichbar": "not reachable", "Fehlgeschlagen": "Failed", "Abgebrochen": "Cancelled", "Abgeschlossen": "Finished", "Verbindung unterbrochen": "Connection lost",
  "Noch keine Aufgaben.": "No jobs yet.", "Analysen, Prüfungen und Einpflege-Läufe seit dem letzten Neustart.": "Analyses, checks and import runs since the last restart.",
  "{0} Aufgabe{1} läuft": "{0} job(s) running", "Wird nach dem aktuellen Album abgebrochen.": "Will stop after the current album.",
  "Die Seite darf geschlossen werden – die Aufgabe läuft auf dem Server weiter.": "You can close this page – the job keeps running on the server.",

  // ---- Übersicht
  "Medien auf dem NAS prüfen, taggen und einsortieren.": "Check, tag and file media on the NAS.", "Neues einsortieren": "File new media",
  "Hörbücher, Filme und Serien prüfen, sauber benennen und in die Bibliothek einsortieren. Currator zeigt außerdem, was fehlt, was neu erschienen ist und was gerade läuft.": "Check audiobooks, movies and TV series, give them clean names and file them into the library. Currator also shows what is missing, what has been released and what is playing right now.",
  "Hörbuch einpflegen": "Import audiobook", "Film einsortieren": "File movie", "Bibliothek prüfen": "Check library", "Werkzeuge folgen": "Tools to follow",
  "zuletzt hinzugefügt": "recently added", "mit neuen Episoden zuerst": "new episodes first", "Autoren/Serien": "authors/series", "Ordner fehlt": "Folder missing",
  "Downloads Hörbücher": "Audiobook downloads", "Downloads Filme": "Movie downloads", "Backup alter Hörbuch-Fassungen": "Backup of replaced audiobooks", "Defektprüfung": "Defect check",
  "ffmpeg – alle Formate werden dekodiert": "ffmpeg – all formats are decoded", "ohne ffmpeg – nur MP3-Framestruktur": "no ffmpeg – MP3 frame structure only", "Zugriffsschutz": "Access protection",
  "Passwort aktiv": "password active", "kein Passwort (APP_PASSWORD)": "no password (APP_PASSWORD)", "Ordner eingebunden": "Folders mounted", "Zu den Einstellungen": "Open settings",
  "Mindestens ein Ordner ist nicht erreichbar oder noch nicht festgelegt. ": "At least one folder is not reachable or not set yet. ",
  "Mit Plex gekoppelt zeigt die Übersicht, was gerade abgespielt wird.": "Once linked to Plex, the overview shows what is playing.", "Plex koppeln": "Link Plex",
  "Im Moment wird nichts abgespielt.": "Nothing is playing right now.", "alle {0} anzeigen": "show all {0}", "alle anzeigen": "show all",
  "{0} Alben · {1} Autoren/Serien": "{0} albums · {1} authors/series", "{0} Filme · {1} Kategorien": "{0} movies · {1} categories", "{0} Serien · {1} Gruppen": "{0} series · {1} groups",
  " Alben": " albums", " Filme": " movies", " Serien": " series", " Kategorien": " categories", " Gruppen": " groups", " Autoren/Serien": " authors/series",

  // ---- Dateibrowser, Upload
  "Vom NAS": "From the NAS", "Hochladen": "Upload", "Eine Ebene höher": "Up one level", "Dieser Ordner ist leer.": "This folder is empty.", "Diesen Ordner ": "This folder ", "Ordner wählen": "Choose folder",
  "Dateien wählen": "Choose files", "{0} Ordner": "{0} folders", "{0} Audiodateien": "{0} audio files", "Hier direkt: {0} Audiodateien, {1} Bilder, {2} sonstige · {3}": "Directly here: {0} audio files, {1} images, {2} other · {3}",
  "Ordner, Dateien oder ZIP hierher ziehen": "Drop folders, files or a ZIP here", "Ordnerstruktur (CD-Unterordner) bleibt erhalten, ZIPs werden auf dem NAS entpackt.": "The folder structure (CD subfolders) is kept; ZIPs are unpacked on the NAS.",
  "Ordnername für einzelne Dateien (Autor - Titel)": "Folder name for single files (Author - Title)", "z. B. Autor - Titel": "e.g. Author - Title", "Bitte einen Ordnernamen für die einzelnen Dateien angeben.": "Please enter a folder name for the single files.",
  "{0} Dateien · {1}": "{0} files · {1}", " (Liste gekürzt)": " (list shortened)", "Lade hoch … {0} %": "Uploading … {0} %", "Entpacke und prüfe …": "Unpacking and checking …",
  "Fertig: {0} Dateien, {1} auf dem NAS.": "Done: {0} files, {1} on the NAS.", "Upload fehlgeschlagen: ": "Upload failed: ", "wird gelöscht": "will be deleted", "jpg, png, webp": "jpg, png, webp",

  // ---- Hörbücher einpflegen
  "Hörbücher einpflegen": "Import audiobooks", "Prüfen, taggen und in die Bibliothek einsortieren.": "Check, tag and file into the library.", "Quelle wählen": "Choose source", "Prüfen & anpassen": "Review & adjust",
  "Neue Quelle": "New source", "Gewählte Quelle": "Selected source", "Quelle gewählt: ": "Source selected: ", "noch keine – unten einen Ordner wählen oder hochladen": "none yet – choose a folder below or upload one",
  "Analysieren": "Analyse", "Analyse läuft …": "Analysing …", "Liest alle Dateien, gleicht mit der Bibliothek ab und sucht Metadaten.": "Reads all files, compares with the library and looks up metadata.",
  "Letzten Plan laden": "Load last plan", "Kein gespeicherter Plan für diese Quelle.": "No saved plan for this source.", "Erweitert: Vorgaben und Optionen": "Advanced: presets and options",
  "Nur ausfüllen, wenn die automatische Erkennung danebenliegt. Titel, Folge und Cover gelten nur, wenn die Quelle genau ein Album enthält. Alles lässt sich auch nach der Analyse noch ändern.": "Fill in only if the automatic detection is wrong. Title, episode and cover apply only if the source holds exactly one album. Everything can still be changed after the analysis.",
  "Autor / Serie": "Author / series", "Name des Ordners über dem Album": "Name of the folder above the album", "Folge (Serie)": "Episode (series)", "Hörbuch (Ordner = Titel)": "Audiobook (folder = title)",
  "Serie (NNN - Serie - Titel)": "Series (NNN - Series - Title)", "Jahr und Cover bei iTunes suchen": "Look up year and cover on iTunes", "Dateien auf Defekte prüfen (liest alles einmal komplett)": "Check files for defects (reads everything once)",
  "Vorgaben aktiv": "Presets active", "Jahr aus": "Year from", "Sprecher aus": "Narrator from", "Eigenes Bild": "Own image", "Jahr fehlt": "Year missing", "Jahr weicht ab": "Year differs",
  "Vergleich mit vorhandener Fassung": "Comparison with the existing version", "keine vorhandene Fassung": "no existing version", "vollständig": "complete", "Unvollständig": "Incomplete",
  "ersetzt die vorhandene Fassung, die alte wird gesichert": "replaces the existing version; the old one is backed up", "Ziel (alte Fassung wird nach Downloads/_Backup gesichert)": "Target (the old version is moved to the backup folder)",
  "Der Ordner existiert schon – Aktion „ersetzen“ wählen oder Titel ändern.": "The folder already exists – choose the action “replace” or change the title.", "Ziel nicht möglich": "Target not possible",
  " (stopp)": " (stop)", " → Books-Bibliothek": " → book library", " (laut nfo {0})": " (according to nfo {0})", " (Fehler oder fehlende Angaben)": " (errors or missing details)",
  "Dateien ({0})": "Files ({0})", "{0} · ~{1} kbit/s": "{0} · ~{1} kbit/s", "{0} Fehler": "{0} errors", "{0} Hinweis{1}": "{0} hint(s)", "Keine Auffälligkeiten.": "Nothing unusual.",
  " Alben bereit zum Einpflegen": " albums ready to import", "Jetzt einpflegen": "Import now", "Trotzdem einpflegen": "Import anyway", "Einpflegen bestätigen": "Confirm import",
  "{0} Album/Alben werden neu getaggt, mit Cover versehen, in die Bibliothek kopiert und danach aus der Quelle entfernt.": "{0} album(s) will be re-tagged, given a cover, copied into the library and then removed from the source.",
  "auch Alben mit Fehlern": "include albums with errors", "Einpflegen …": "Importing …", "Einpflegen läuft …": "Import running …", "wartet auf Bestätigung …": "waiting for confirmation …",
  "Alles eingepflegt": "Everything imported", "{0} von {1} Alben eingepflegt": "{0} of {1} albums imported", "Nächstes einpflegen": "Import the next one", "Übersprungen": "Skipped", "übersprungen": "skipped",
  "Die Abschlussprüfung steht im Protokoll unten.": "The final check is in the log below.", "Übersprungene Alben stehen im Protokoll unten, die Quelle dafür bleibt unverändert.": "Skipped albums are listed in the log below; their source is left unchanged.",
  "Wird gerade abgespielt": "Currently playing", "Plex spielt gerade aus einem der betroffenen Ordner ab. Einpflegen würde die Wiedergabe unterbrechen.": "Plex is playing from one of the affected folders. Importing would interrupt playback.",

  // ---- Bibliothek prüfen
  "Hörbuch-Ordner gegen die Tag-Konvention prüfen. Ändert nichts.": "Check audiobook folders against the tagging convention. Changes nothing.", "Ordner (ganze Bibliothek, Autor/Serie oder einzelnes Album)": "Folder (whole library, author/series or a single album)",
  "Artist (optional)": "Artist (optional)", "auch Alben ohne Befund": "include albums without findings", "Prüfung läuft …": "Check running …", "Prüfung fehlgeschlagen": "Check failed", "Alben mit Befund": "Albums with findings",
  "Bericht gespeichert: ": "Report saved: ", "Keine Abweichungen von der Konvention.": "No deviations from the convention.",

  // ---- Neue Folgen / Neue Episoden
  "Vergleicht deine Hörspielserien täglich mit dem iTunes-Katalog. Zeigt nur an, lädt nichts herunter.": "Compares your audio drama series with the iTunes catalogue every day. Display only, nothing is downloaded.",
  "Vergleicht deine Serien täglich mit der Seriendatenbank TVmaze – unabhängig davon, auf welcher Plattform sie laufen. Zeigt nur an, lädt nichts herunter.": "Compares your series with the TVmaze database every day – whatever platform they run on. Display only, nothing is downloaded.",
  "Jetzt suchen": "Check now", " Suche läuft …": " Checking …", " Die erste Suche läuft …": " The first check is running …", " Die erste Suche läuft, das dauert bei vielen Serien einige Minuten …": " The first check is running; with many series this takes a few minutes …",
  "Noch nicht gesucht. Die erste Suche startet kurz nach dem Start von allein.": "Not checked yet. The first check starts on its own shortly after start-up.", "Suche fehlgeschlagen": "Check failed", "letzte Suche": "last check",
  "Angekündigt": "Announced", "angekündigt": "announced", "Neu erschienen": "Newly released", "Neu & angekündigt": "New & announced", "Ältere Folgen fehlen": "Older episodes missing", "Ältere Episoden fehlen": "Older episodes missing",
  "ältere fehlen": "older missing", "Erscheint am": "Release date", "Termin offen": "Date open", "TBA": "TBA", "kein Treffer": "no match", " · Katalog: {0}": " · catalogue: {0}",
  "{0} Folgen vorhanden, höchste {1}": "{0} episodes present, highest {1}", "Weitere Lücken ohne Angabe im Katalog: {0}{1}": "Further gaps not listed in the catalogue: {0}{1}", "… und {0} weitere": "… and {0} more",
  "Alle ignorieren": "Dismiss all", "Erledigt oder nicht gewünscht: nicht mehr anzeigen": "Done or not wanted: stop showing", "{0} ignoriert · ": "{0} dismissed · ", "Wieder öffnen": "Reopen",
  "{0} Serien · letzte Suche": "{0} series · last check", "Offen ({0})": "Open ({0})", "Nicht zugeordnet ({0})": "Unmatched ({0})", "Ruhend ({0})": "Paused ({0})", "Keine Serien in dieser Ansicht.": "No series in this view.",
  "Ruhende Serien zählen nicht mit": "Paused series are not counted", "{0} weitere Serien – Filter nutzen.": "{0} more series – use the filter.", "{0} Episoden in {1} Staffel{2}": "{0} episodes in {1} season(s)",
  "Zuordnung prüfen": "Check match", "Der Ordnername stimmt nicht genau mit dem Titel in der Datenbank überein": "The folder name does not exactly match the title in the database", "Ruhen lassen": "Pause", "Wieder beobachten": "Watch again",
  "Serie zuordnen: ": "Match series: ", "Titel, am besten auf Englisch": "Title, ideally in English", "Nichts gefunden. Versuche den englischen Originaltitel.": "Nothing found. Try the original English title.", "Das ist sie": "That's the one",
  "Zugeordnet – wirkt bei der nächsten Suche": "Matched – takes effect with the next check",

  // ---- Filme
  "Filme einsortieren": "File movies", "Aus den Downloads in die Bibliothek verschieben, dabei nach „Titel (Jahr)“ benennen.": "Move from downloads into the library and rename to “Title (Year)”.",
  "Ordner nicht gefunden: ": "Folder not found: ", "Film-Bibliothek nicht gefunden: ": "Movie library not found: ", "Keine Filme in den Downloads.": "No movies in the downloads folder.", " Untertitel": " subtitles",
  "schon vorhanden: ": "already present: ", "Ähnlicher Titel ist schon in der Bibliothek: ": "A similar title is already in the library: ", "Filmtitel": "Movie title", "Zusatz (optional)": "Edition (optional)", "z. B. Director's Cut": "e.g. Director's Cut",
  "Qualität noch schlecht – auf die Merkliste setzen": "Quality still poor – add to the watchlist", "Notiz zur Qualität": "Note on quality", "z. B. nur 720p, Ton aus dem Kino": "e.g. 720p only, cinema audio",
  "Die Datei wird kopiert, geprüft und erst danach aus den Downloads entfernt. Vorhandene Filme werden nie überschrieben.": "The file is copied, verified and only then removed from downloads. Existing movies are never overwritten.",
  "Verschieben": "Move", "Verschieben: ": "Moving: ", "Film einsortiert": "Movie filed", "Titel (Jahr)": "Title (Year)", "ohne Jahr – bitte eintragen": "no year – please enter one",
  "Die Film-Bibliothek zwischen „eine Datei je Film“ und „ein Ordner je Film“ umstellen und Namen vereinheitlichen. Es wird nur umbenannt – nichts kopiert, gelöscht oder überschrieben.": "Convert the movie library between “one file per movie” and “one folder per movie” and normalise names. Files are only renamed – nothing is copied, deleted or overwritten.",
  "Zielstruktur": "Target structure", "Ein Ordner je Film": "One folder per movie", "Eine Datei je Film": "One file per movie", "Ordner je Film": "Folder per movie", "Datei je Film": "File per movie",
  "Namen vereinheitlichen: „Titel (Jahr)“, z. B. Metropolis(1927) → Metropolis (1927)": "Normalise names: “Title (Year)”, e.g. Metropolis(1927) → Metropolis (1927)", "Bitte mindestens eine Kategorie wählen": "Please choose at least one category",
  " Bibliothek wird gelesen …": " Reading the library …", "Alles hat schon die gewählte Struktur.": "Everything already has the chosen structure.", "Umbenennungen": "Renames", "Namen prüfen": "Review names", "Namen neu gebildet": "Names rebuilt",
  "Diese Namen waren nicht sauber. Vorschlag übernehmen oder ändern (Eingabetaste). Ohne Jahr erkennt Plex den Film schlechter.": "These names were not clean. Accept the suggestion or change it (Enter). Without a year Plex matches the movie less reliably.",
  "{0} Filme umstellen": "Convert {0} movies", "Jetzt umstellen": "Convert now", "Trotzdem umstellen": "Convert anyway", "Umstellung bestätigen": "Confirm conversion", "Umstellung läuft": "Conversion running", "Umstellung fertig": "Conversion finished",
  "{0} Filme in {1} werden umbenannt bzw. verschoben.": "{0} movies in {1} will be renamed or moved.", "Der Lauf schreibt ein Protokoll und lässt sich darüber vollständig zurücknehmen.": "The run writes a log and can be undone completely from it.",
  "Plex sieht umbenannte Dateien zunächst als neu. Damit Gesehen-Status und Sammlungen erhalten bleiben, vorher in Plex unter Einstellungen → Bibliothek „Papierkorb nach jedem Scan automatisch leeren“ ausschalten und nach dem Scan prüfen.": "Plex first treats renamed files as new. To keep watched status and collections, turn off “Empty trash automatically after every scan” in Plex under Settings → Library beforehand and check after the scan.",
  "Hat Plex alles übernommen?": "Did Plex pick everything up?", "Nach einer Umstellung in Plex die Bibliothek scannen lassen, dann hier abgleichen: jede Filmdatei muss in Plex auftauchen und einem Film zugeordnet sein.": "After a conversion, let Plex scan the library, then compare here: every movie file must show up in Plex and be matched to a movie.",
  "Mit Plex abgleichen": "Compare with Plex", " Plex wird abgefragt …": " Querying Plex …", "Plex kennt {0} von {1} Filmdateien.": "Plex knows {0} of {1} movie files.", "Von Plex nicht gefunden": "Not found by Plex", "In Plex ohne Zuordnung": "Unmatched in Plex",
  "{0}  ·  Plex: {1}": "{0}  ·  Plex: {1}", "Frühere Läufe": "Earlier runs", "Zurücknehmen": "Undo", "Lauf zurücknehmen": "Undo run", "Alle {0} Umbenennungen dieses Laufs werden rückgängig gemacht.": "All {0} renames of this run will be reverted.",
  "Rücknahme läuft": "Undo running", "Zurückgenommen": "Undone", "zurückgenommen": "undone", "Name neu gebildet – bitte prüfen": "Name rebuilt – please check", "Jahr fehlt – bitte eintragen": "Year missing – please enter one",

  // ---- Plex, Merkliste
  "Was über deinen Plex-Server abgespielt wird. Fehler lassen sich direkt melden.": "What is being played through your Plex server. Problems can be reported directly.", "Problem melden": "Report a problem", "Plex trennen": "Disconnect Plex",
  "Currator vergisst den Zugang. In Plex unter „Autorisierte Geräte“ bleibt der Eintrag „Currator“ stehen, bis du ihn dort entfernst.": "Currator forgets the credentials. In Plex the entry “Currator” stays under “Authorized devices” until you remove it there.",
  "Mit Plex verbinden": "Connect to Plex", "Plex verbinden": "Connect Plex", "Plex verbunden": "Plex connected", "Adresse des Plex-Servers": "Address of the Plex server", "Server nicht erreichbar: ": "Server not reachable: ",
  "Einmalig koppeln, wie bei einem Fernseher: Currator zeigt einen Code, du bestätigst ihn in deinem Plex-Konto. Danach sieht sie laufende Wiedergaben aller Benutzer und Geräte deines Servers. Der Zugang bleibt auf diesem Rechner gespeichert und lässt sich in Plex unter „Autorisierte Geräte“ jederzeit entziehen.": "Link once, like a TV: Currator shows a code and you confirm it in your Plex account. It can then see current playback of all users and devices of your server. The credentials stay on this machine and can be revoked in Plex under “Authorized devices” at any time.",
  "1. Öffne auf einem beliebigen Gerät": "1. On any device, open", "2. Melde dich an und gib diesen Code ein": "2. Sign in and enter this code", "Der Code ist abgelaufen. Bitte neu verbinden.": "The code has expired. Please connect again.",
  "Was stimmt nicht?": "What is wrong?", "Was ist aufgefallen? (optional)": "What did you notice? (optional)", "In die Merkliste": "Add to watchlist", "In der Merkliste eingetragen": "Added to the watchlist", "Eingetragen": "Added",
  "Titel, die fehlerhaft sind, in schlechter Qualität vorliegen, unvollständig sind oder noch erscheinen.": "Titles that are faulty, of poor quality, incomplete or yet to be released.", "Neuer Eintrag": "New entry", "Eintrag löschen": "Delete entry",
  "„{0}“ aus der Merkliste entfernen? An den Medien ändert sich nichts.": "Remove “{0}” from the watchlist? The media are not changed.", "Keine Einträge.": "No entries.", "Keine offenen Einträge.": "No open entries.", "Offen": "Open",
  "z. B. Serie – Folge 12": "e.g. Series – episode 12", "Ordner auf dem NAS (optional, für das Cover)": "Folder on the NAS (optional, for the cover)", "fällig seit ": "due since ", "fällig am ": "due on ", "Fällig": "Due",
  "Fehlerhaft": "Faulty", "Schlechte Qualität": "Poor quality", "Folge oder Teil fehlt": "Episode or part missing", "Falsche Reihenfolge / Titel / Cover": "Wrong order / title / cover", "Künftiges Release": "Upcoming release",
  "Ursprünglicher Dateiname: ": "Original file name: ",

  // ---- Einstellungen
  "Welche Ordner sind Hörbücher, Filme und Serien? Die Stammordner kommen aus der Docker- bzw. Startdatei, die Feinheiten legst du hier fest.": "Which folders hold audiobooks, movies and series? The root folders come from the Docker or start file; the details are set here.",
  "Stammordner": "Root folders", "Festgelegt über ROOT_FOLDERS in der Compose- bzw. Startdatei, z. B. Media=/media,Downloads=/downloads. Nur darunter lassen sich Ordner wählen.": "Defined by ROOT_FOLDERS in the compose or start file, e.g. Media=/media,Downloads=/downloads. Folders can only be chosen below these.",
  "Keine Stammordner festgelegt (ROOT_FOLDERS). Änderbar sind dann nur die Vorgaben aus der Startdatei.": "No root folders defined (ROOT_FOLDERS). Only the defaults from the start file apply.",
  "erreichbar · {0} Unterordner": "reachable · {0} subfolders", "(Vorgabe aus der Startdatei)": "(default from the start file)", "Leeres Feld = Vorgabe aus der Startdatei.": "Empty field = default from the start file.",
  "Gespeichert – wirkt sofort": "Saved – effective immediately", "Bibliothek": "Library", "Downloads": "Downloads", "Backup alter Fassungen": "Backup of replaced versions",
  "Unterordner sind Autoren und Serien": "subfolders are authors and series", "Quelle beim Einpflegen": "source when importing", "hierhin wandert die alte Fassung beim Ersetzen": "the old version goes here when replaced",
  "Ziel für E-Books, die einem Hörbuch beiliegen": "target for e-books that come with an audiobook", "Unterordner sind die Kategorien (z. B. Spielfilme, Dokus …)": "subfolders are the categories (e.g. feature films, documentaries …)",
  "Quelle beim Einsortieren": "source when filing", "Unterordner sind Gruppen (z. B. Serien, Dokus …), darin je Serie ein Ordner": "subfolders are groups (e.g. series, documentaries …), each holding one folder per series", "noch ohne Werkzeuge": "no tools yet",
  "Sprache": "Language",

  // ---- Platzhalter-Bereiche
  "Dieser Bereich ist vorbereitet, die Werkzeuge folgen.": "This area is prepared; the tools will follow.", "Oben einen Bereich wählen.": "Choose an area above.",
  "Gleicher Ablauf wie bei den Hörbüchern: Quelle wählen oder hochladen, prüfen, Metadaten anpassen, einpflegen.": "Same flow as for audiobooks: choose or upload a source, check, adjust metadata, import.",
  "Ordner- und Dateinamen nach Plex/Jellyfin-Schema (Titel (Jahr))": "Folder and file names in the Plex/Jellyfin scheme (Title (Year))", "Metadaten und Poster von TMDB": "Metadata and posters from TMDB",
  "Untertitel und Tonspuren prüfen (Sprache, Forced)": "Check subtitles and audio tracks (language, forced)", "Duplikate und bessere Versionen erkennen (Auflösung, Codec, HDR)": "Detect duplicates and better versions (resolution, codec, HDR)",
  "Staffel-/Episoden-Schema S01E01 prüfen und umbenennen": "Check and rename to the S01E01 season/episode scheme", "fehlende Episoden je Staffel anzeigen": "Show missing episodes per season",
  "Episodentitel und Poster von TMDB/TVDB": "Episode titles and posters from TMDB/TVDB", "Specials und Doppelfolgen sauber einsortieren": "File specials and double episodes cleanly",
  "Tags gegen MusicBrainz abgleichen (Album-Artist, Jahr, Tracknummern)": "Compare tags with MusicBrainz (album artist, year, track numbers)", "Cover in voller Auflösung einbetten": "Embed covers in full resolution",
  "Compilations und Disc-Nummern korrekt setzen": "Set compilations and disc numbers correctly", "Doppelte Alben und fehlende Tracks finden": "Find duplicate albums and missing tracks",

  // ---- Meldungen des Servers
  "Bereich unbekannt": "Unknown area", "Bild nicht lesbar": "Image not readable", "Die Bibliothek hat sich seit der Vorschau geändert. Bitte Vorschau neu laden.": "The library has changed since the preview. Please reload the preview.",
  "Die Suche läuft bereits.": "The check is already running.", "Dieser Lauf wurde schon zurückgenommen": "This run has already been undone", "Es gibt nichts umzustellen.": "There is nothing to convert.",
  "Es läuft noch eine Aufgabe. Bitte danach speichern.": "A job is still running. Please save afterwards.", "Folge muss eine Zahl sein": "Episode must be a number",
  "Größe der Kopie stimmt nicht – die Quelle ist unverändert": "The size of the copy does not match – the source is unchanged", "Jahr fehlt oder ist keine vierstellige Jahreszahl": "Year is missing or not a four-digit year",
  "Kategorie unbekannt: {0}": "Unknown category: {0}", "Kein Plan für diese Quelle": "No plan for this source", "Keine Server-Adresse eingetragen.": "No server address entered.", "Ordner nicht gefunden": "Folder not found",
  "Pfad nicht freigegeben: {0}": "Path not allowed: {0}", "Plex antwortet mit Fehler {0}": "Plex answers with error {0}", "Plex hat keinen Code geliefert.": "Plex did not return a code.", "Plex ist nicht verbunden.": "Plex is not connected.",
  "Plex lehnt den Zugang ab (401). Bitte neu verbinden.": "Plex rejects the credentials (401). Please connect again.", "Plex nicht erreichbar: {0}": "Plex not reachable: {0}", "Protokoll nicht gefunden oder schon zurückgenommen": "Log not found or already undone",
  "Quelle liegt nicht in den Film-Downloads": "The source is not inside the movie downloads folder", "Quelle nicht gefunden: {0}": "Source not found: {0}", "Serie in der Datenbank nicht gefunden": "Series not found in the database",
  "Seriendatenbank nicht erreichbar: {0}": "Series database not reachable: {0}", "Titel fehlt": "Title is missing", "Unter {0} antwortet kein Plex-Server.": "No Plex server answers at {0}.", "Upload nicht gefunden": "Upload not found",
  "Ziel existiert bereits: {0}": "Target already exists: {0}", "Zielstruktur unbekannt": "Unknown target structure", "abgebrochen – die Quelle ist unverändert": "cancelled – the source is unchanged",
  "ungültiger Pfad: {0}": "invalid path: {0}", "ungültiges Bild": "invalid image", "ungültiges Protokoll": "invalid log", "Nur Pfade unterhalb der freigegebenen Ordner.": "Only paths below the allowed folders.",
  "Neue Folgen suchen": "Check for new episodes", "Neue Episoden suchen": "Check for new TV episodes", "Anmeldung erforderlich": "Sign-in required",
  "{0} – {1}: Ordner liegt in keinem Stammordner ({2})": "{0} – {1}: the folder is not inside any root folder ({2})",
  "Analyse: {0}": "Analysis: {0}", "Einpflegen: {0}": "Import: {0}", "Prüfung: {0}": "Check: {0}", "Film: {0}": "Movie: {0}", "Filme umstellen: {0} Filme": "Convert movies: {0} movies", "Umstellung zurücknehmen: {0}": "Undo conversion: {0}",
  "Ton aus dem Kino mitgeschnitten (MD)": "audio recorded in a cinema (MD)", "Ton über Line-Eingang mitgeschnitten (LD)": "audio recorded via line-in (LD)", "Ton per Mikrofon aufgenommen": "audio recorded by microphone",
  "Bild im Kino abgefilmt (Telesync)": "picture filmed in a cinema (telesync)", "Bild vom Filmstreifen abgetastet (Telecine)": "picture scanned from film (telecine)", "Bild im Kino abgefilmt (Cam)": "picture filmed in a cinema (cam)",
  "niedrige Auflösung ({0})": "low resolution ({0})", "Jahr fehlt im Namen": "Year missing in the name", "Ordnernamen dürfen unter Windows nicht auf Punkt oder Leerzeichen enden": "Folder names must not end with a dot or space on Windows",
  "Ordner „{0}“ existiert schon und ist nicht leer": "Folder “{0}” already exists and is not empty", "Ziel existiert bereits": "Target already exists", "Ordner ohne Videodatei": "Folder without a video file",
  "Sammelordner mit {0} Film(en) – wird nicht angefasst": "Collection folder with {0} movie(s) – left untouched", "mehrere Videos oder Unterordner (Extras, Teile) – bleibt als Ordner": "several videos or subfolders (extras, parts) – stays a folder",
  "mehrere Videos – nur der Ordner wird umbenannt": "several videos – only the folder is renamed", "weitere Dateien im Ordner ({0}) – bleibt als Ordner": "other files in the folder ({0}) – stays a folder",
  "neu erschienen": "newly released", "erscheint ": "due ", "erschienen ": "released ", "wieder anzeigen": "show again", "nicht zugeordnet": "unmatched", "werden umgestellt": "will be converted",
  "passen schon": "already fine", "noch nicht eingebunden": "not mounted yet", "erledigt: ": "done: ", "automatisch": "automatic", "vorhanden": "existing", "neu": "new", "ersetzen": "replace", "stopp": "stop",
  "identisch": "identical", "verschieden": "different", "nicht verglichen": "not compared", "Audiodaten": "Audio data",
  "Schon in der Bibliothek – nur der Download wird entfernt": "Already in the library – only the download is removed",
  "Audiodaten sind nicht identisch mit einer vorhandenen Fassung": "Audio data is not identical to an existing version",
  "identisch mit der vorhandenen Fassung – nur der Download wird entfernt, die Bibliothek bleibt unverändert": "identical to the existing version – only the download is removed, the library stays unchanged",
  // ---- Zuletzt gespielt, Auflösung
  "Zuletzt gespielt": "Recently played", "Auflösung": "Resolution", "Anmerken": "Add note", "heute": "today", "gestern": "yesterday", "zuletzt": "last", "Titel gehört": "tracks played",
  "Die zuletzt gespielten Titel je Bereich aus dem Verlauf deines Plex-Servers. Fällt dir im Nachhinein etwas auf, lässt es sich hier anmerken.": "The most recently played titles per area from your Plex server's history. If something comes to mind afterwards, add a note here.",
  "Noch nichts im Verlauf.": "Nothing in the history yet.", "Zu Plex": "Go to Plex", "Alle": "All", "Neu einlesen": "Reload from Plex", "Plex wird abgefragt …": "Asking Plex …",
  "Filme, deren beste vorhandene Fassung unter deiner Mindestauflösung liegt. Die Angaben kommen aus Plex, an den Dateien ändert sich nichts.": "Movies whose best available version is below your minimum resolution. The data comes from Plex; no files are changed.",
  "Episoden, deren beste vorhandene Fassung unter deiner Mindestauflösung liegt. Die Angaben kommen aus Plex, an den Dateien ändert sich nichts.": "Episodes whose best available version is below your minimum resolution. The data comes from Plex; no files are changed.",
  "Gewünschte Mindestauflösung": "Minimum resolution wanted", "aus": "off", "Regel aus": "rule off", "unter": "below", "nur": "only", "gewünscht mindestens": "wanted at least", "schlechteste": "worst", "Episoden": "episodes",
  "Breitbildfilme zählen nach ihrer Breite: 1920×800 gilt als 1080p, 1280×534 als 720p.": "Widescreen movies count by their width: 1920×800 is 1080p, 1280×534 is 720p.",
  "Filme in Plex": "movies in Plex", "Episoden in Plex": "episodes in Plex", "Die Regel ist ausgeschaltet.": "The rule is switched off.", "Alles erfüllt die Mindestauflösung.": "Everything meets the minimum resolution.",
  "Sortieren nach": "Sort by", "Anzahl": "Count", "Bewertung": "Rating", "Eigene Bewertung": "Own rating", "Bewertung aus Plex": "Rating from Plex",
  "Weniger": "Show less", "{0} weitere anzeigen": "Show {0} more",
  "Downloads": "Downloads", "Was in den Downloads liegt, was davon schon in der Bibliothek ist und was sich einpflegen lässt. Die Übersicht selbst ändert nichts.": "What is in the downloads, what is already in the library and what can be imported. The overview itself changes nothing.",
  "Downloads werden gelesen …": "Reading downloads …", "Nur Hörbücher und Filme": "Audiobooks and movies only", "Alles": "Everything", "Direkt in den Downloads": "Directly in downloads", "Nichts zum Einpflegen gefunden.": "Nothing to import found.",
  "Hörbuch": "Audiobook", "Film": "Movie", "Backup": "Backup", "{0} Videos": "{0} videos", "{0} sonstige": "{0} other", "Quelle liegt in einer Bibliothek": "The source is inside a library",
  "Ordner anlegen": "Create folder", "Anderen Ordner wählen": "Choose another folder", "Umbenennen in": "Rename to", "Ordner umbenannt": "Folder renamed", "Ordner angelegt": "Folder created",
  "Daneben liegt ein fast gleich benannter Ordner:": "There is a folder with almost the same name next to it:", "(mit Leerzeichen am Ende)": "(with a trailing space)",
  "Der Ordner existiert schon.": "The folder already exists.", "Kein ähnlich benannter Ordner gefunden.": "No similarly named folder found.", "Übergeordneter Ordner nicht gefunden: {0}": "Parent folder not found: {0}", "Nicht möglich: {0}": "Not possible: {0}",
  "Schon vorhanden: ": "Already in the library: ", "unter der Mindestauflösung": "below the minimum resolution", "Download hat die höhere Auflösung": "Download has the higher resolution",
  "Download hat die niedrigere Auflösung": "Download has the lower resolution", "gleiche Auflösung, Download mit höherer Bitrate": "same resolution, download with higher bitrate",
  "gleiche Auflösung, Download mit niedrigerer Bitrate": "same resolution, download with lower bitrate", "etwa gleichwertig": "roughly equivalent",
  "besser als die vorhandene Fassung": "better than the copy in the library", "schlechter als die vorhandene Fassung": "worse than the copy in the library", "weicht von der vorhandenen Fassung ab": "differs from the copy in the library",
  "↑ besser, ↓ schlechter, ≠ abweichend – jeweils der Download gegenüber der vorhandenen Fassung.": "↑ better, ↓ worse, ≠ different – the download compared with the copy in the library.",
  "Reinschauen": "Take a look", "Download": "Download", "Vorhanden": "In the library", "In voller Auflösung öffnen": "Open at full resolution", "Kein Bild": "No image",
  "Ein Klick öffnet das Bild in voller Auflösung – erst dort lässt sich die Schärfe beurteilen.": "Click a frame to open it at full resolution – sharpness can only be judged there.",
  "Keine Videodatei": "Not a video file", "Kein Standbild möglich": "No still frame available",
  "Tonspur übernehmen": "Take over audio track", "Vorhandene Fassung in der Bibliothek": "Existing copy in the library", "Fassung mit der neuen Sprache": "Copy with the new language",
  "Liegt dieselbe Schnittfassung in einer anderen Sprache vor, wird nur deren Ton in die vorhandene Datei eingefügt. Das Bild bleibt unverändert, die bisherige Datei geht ins Backup.": "If the same cut exists in another language, only its audio is added to the existing file. The picture stays untouched, the previous file is moved to the backup.",
  "noch nichts gewählt": "nothing chosen yet", "Wählen": "Choose", "Diesen Ordner wählen": "Choose this folder", "Hier liegen keine Ordner und keine Videodateien.": "No folders or video files here.",
  "Einen Bereich wählen, dann eine Datei oder – für eine ganze Staffel – einen Ordner.": "Pick an area, then a file or – for a whole season – a folder.",
  "Für eine ganze Staffel zwei Ordner wählen – zugeordnet wird über die Folgennummer (S01E02).": "For a whole season choose two folders – episodes are matched by number (S01E02).",
  "Zwei Dateien wählen. Geprüft wird über die Szenenwechsel, ob beide gleich geschnitten sind.": "Choose two files. Scene changes are compared to check that both have the same cut.",
  "Prüfung läuft …": "Checking …", "Tiefenprüfung läuft – der ganze Film wird durchgesehen …": "Deep check running – the whole film is scanned …", "Tonspur wird hinzugefügt …": "Adding audio track …",
  "Läuft auf dem Server weiter, auch wenn dieses Fenster geschlossen wird – das Ergebnis steht dann unter „Aufgaben“.": "Keeps running on the server even if this window is closed – the result is then listed under “Jobs”.",
  "Bitte beide Fassungen wählen.": "Please choose both copies.", "Abgebrochen": "Cancelled", "Tonspur hinzufügen": "Add audio track", "Hinzufügen": "Add", "Tiefenprüfung": "Deep check", "Bilder vergleichen": "Compare frames",
  "Es entsteht eine neue Datei mit der zusätzlichen Tonspur. Die bisherige Fassung wird ins Backup verschoben, nichts wird gelöscht. Je Film dauert das etwa so lange wie zweimal Kopieren.": "A new file with the additional audio track is written. The previous copy is moved to the backup, nothing is deleted. Per film this takes about as long as copying it twice.",
  "identisch geschnitten": "identical cut", "gleicher Schnitt": "same cut", "nicht eindeutig – Tiefenprüfung nötig": "inconclusive – deep check needed", "anderes Tempo – nicht möglich": "different speed – not possible",
  "anders geschnitten – nicht möglich": "different cut – not possible", "keine Übereinstimmung": "no match", "nicht möglich": "not possible", "Fehler bei der Prüfung": "Check failed",
  "Paare": "pairs", "Alle möglichen hinzufügen": "Add all possible", "Neu": "New", "von": "of", "Schnitten deckungsgleich": "cuts matching", "Versatz": "Offset", "Tonspur hinzugefügt": "Audio track added",
  "Tonspuren": "audio tracks", "Backup der bisherigen Fassung": "Backup of the previous copy", "Die Download-Datei wurde entfernt.": "The download file has been removed.",
  "Die Datei mit der neuen Sprache liegt noch in den Downloads.": "The file with the new language is still in the downloads.", "Aus den Downloads entfernen": "Remove from downloads",
  "die vorhandene Fassung ist unverändert.": "the existing copy is unchanged.", "Tonspur der neuen Fassung": "Audio track of the new copy", "Sprache der neuen Tonspur": "Language of the new track",
  "Sprache der vorhandenen Spur (fehlt bisher)": "Language of the existing track (missing so far)", "Dateien ohne passende Folge in der Bibliothek": "files without a matching episode in the library",
  "Endgültig löschen": "Delete permanently", "Aus den Downloads entfernt": "Removed from downloads", "Nur die Tonspur übernehmen": "Take over the audio track only",
  "keine Angabe": "not specified", "Deutsch": "German", "Englisch": "English", "Französisch": "French", "Spanisch": "Spanish", "Italienisch": "Italian", "Japanisch": "Japanese", "Koreanisch": "Korean",
  "Türkisch": "Turkish", "Russisch": "Russian", "Polnisch": "Polish", "Niederländisch": "Dutch", "Portugiesisch": "Portuguese", "Schwedisch": "Swedish", "Dänisch": "Danish",
  "Die Datei wird endgültig gelöscht. Das lässt sich nicht rückgängig machen.": "The file is deleted permanently. This cannot be undone.",
  "Aus den Downloads löschen": "Delete from downloads", "Aus den Downloads gelöscht": "Deleted from downloads", "Löschen": "Delete",
  "angefangen": "started",
  "Die zuletzt gespielten Titel je Bereich von deinem Plex-Server, auch angefangene Filme und Folgen. Fällt dir im Nachhinein etwas auf, lässt es sich hier anmerken.": "The most recently played titles per area from your Plex server, including films and episodes you have started. If you notice something afterwards, you can add a note here.",
  "Titel filtern": "Filter by title", "Unter der Mindestauflösung": "Below the minimum resolution", "So gewollt: nicht mehr anzeigen": "Intended: do not show again", "{0} weitere – Filter nutzen.": "{0} more – use the filter.",
  "{0} von {1} Episoden · ": "{0} of {1} episodes · ", "{0} weitere Serien.": "{0} more series.", "{0} ohne Angabe zur Auflösung in Plex.": "{0} without resolution data in Plex.", "{0} ignoriert · ": "{0} ignored · ",
  "Bereich oder Stufe unbekannt": "Unknown area or level", "ungültiger Eintrag": "invalid entry", "{0} nummerierte Ordner als CDs eines Albums zusammengefasst": "{0} numbered folders merged as the discs of one album",
  "leer": "empty", "{0} von {1}": "{0} of {1}", "fehlt": "missing", "ohne Jahr": "no year", "bitte prüfen": "please check",
};

const I18N_PAT = [], I18N_PRE = [], I18N_SUF = [];
if (LANG === "en") {
  for (const [k, v] of Object.entries(EN)) {
    if (/\{\d\}/.test(k)) {
      const rx = k.replace(/[.*+?^$()|[\]\\]/g, "\\$&").replace(/\{(\d)\}/g, "(.*?)");
      const order = [...k.matchAll(/\{(\d)\}/g)].map(m => +m[1]);
      I18N_PAT.push([new RegExp("^" + rx + "$", "s"), v, order]);
    } else {
      if (/[\s:]$/.test(k) && k.trim().length > 3) I18N_PRE.push(k);
      if (/^\s/.test(k) && k.trim().length > 3) I18N_SUF.push(k);
    }
  }
  I18N_PRE.sort((a, b) => b.length - a.length); I18N_SUF.sort((a, b) => b.length - a.length);
}

/* Übersetzt einen Text der Oberfläche. Reihenfolge: genau, mit Leerraum am Rand, Muster mit Platzhaltern, bekannter Anfang oder bekanntes Ende. */
function T(s, tief = 0) {
  if (LANG !== "en" || typeof s !== "string" || !s || s.length > 600) return s;
  if (Object.prototype.hasOwnProperty.call(EN, s)) return EN[s];
  const m = s.match(/^(\s*(?:[–·]\s+)?)([\s\S]*?)(\s*)$/);
  if (m && (m[1] || m[3]) && Object.prototype.hasOwnProperty.call(EN, m[2])) return m[1] + EN[m[2]] + m[3];
  if (tief > 2) return s;
  for (const [rx, v, order] of I18N_PAT) {
    const r = rx.exec(s);
    if (r && rx.source.startsWith("^(.*?)") && rx.source.length < 24 && order.length === 1 && !/^[\d.,]+$/.test(r[1])) continue;     // kurze Zählmuster nur mit Zahl, sonst träfe es Titel
    if (r) return v.replace(/\{(\d)\}/g, (_, n) => { const i = order.indexOf(+n); return i < 0 ? "" : T(r[i + 1], tief + 1); });
  }
  for (const k of I18N_PRE) if (s.startsWith(k) && s.length > k.length) return EN[k] + T(s.slice(k.length), tief + 1);
  for (const k of I18N_SUF) if (s.endsWith(k) && s.length > k.length && (k.trim().length > 12 || /[\d)]$/.test(s.slice(0, -k.length)))) return T(s.slice(0, -k.length), tief + 1) + EN[k];
  return s;
}
function setLang(l) { try { localStorage.setItem("lang", l); } catch (e) { } location.reload(); }
