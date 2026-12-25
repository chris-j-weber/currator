"""Hintergrund-Aufgaben: ein Thread je Aufgabe, Protokollzeilen im Speicher, schreibende Aufgaben nacheinander."""
import time, uuid, threading, traceback
from collections import OrderedDict

JOBS = OrderedDict()
KEEP = 40
_lock = threading.Lock()
_write_lock = threading.Lock()          # Einpflegen ändert Dateien: nie zwei gleichzeitig


class Job:
    def __init__(self, kind, title):
        self.id = uuid.uuid4().hex[:12]
        self.kind, self.title = kind, title
        self.status = "wartet"
        self.lines, self.result, self.error = [], None, ""
        self.created, self.finished = time.time(), None
        self.stop = False

    def log(self, s):
        self.lines.append(str(s))

    def info(self, with_lines=False):
        d = {"id": self.id, "kind": self.kind, "title": self.title, "status": self.status, "error": self.error,
             "created": self.created, "finished": self.finished, "lines": len(self.lines)}
        if with_lines: d["log"] = self.lines
        return d


def start(kind, title, fn, schreibend=False):
    """fn(job) -> Ergebnis (JSON-fähig). Läuft im Hintergrund."""
    job = Job(kind, title)
    with _lock:
        JOBS[job.id] = job
        while len(JOBS) > KEEP:
            old = next(iter(JOBS))
            if JOBS[old].status in ("läuft", "wartet"): break
            JOBS.pop(old)

    def run():
        lock = _write_lock if schreibend else None
        if lock:
            if not lock.acquire(blocking=False):
                job.log("Warte, bis die laufende Einpflege-Aufgabe fertig ist …"); lock.acquire()
        job.status = "läuft"
        try:
            job.result = fn(job)
            job.status = "fertig"
        except InterruptedError:
            job.status = "abgebrochen"
        except Exception as e:
            job.status, job.error = "fehler", f"{type(e).__name__}: {e}"
            job.log("FEHLER: " + job.error)
            traceback.print_exc()
        finally:
            job.finished = time.time()
            if lock: lock.release()

    threading.Thread(target=run, daemon=True, name=f"job-{kind}").start()
    return job


def get(job_id):
    return JOBS.get(job_id)


def running():
    return [j for j in JOBS.values() if j.status in ("läuft", "wartet")]
