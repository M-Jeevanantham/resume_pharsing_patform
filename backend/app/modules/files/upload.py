import asyncio
from contextlib import closing
from app.core.diagnostics import log
import os
import secrets
import subprocess
import sys
from threading import Lock
import sqlite3
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Request
from app.db.engine import DATABASE
from app.modules.resume_validation.processor import (
    InvalidDocument,
    ProcessingFailure,
    validate_pdf,
)
from app.modules.auth.sessions import require_session

router = APIRouter(prefix="/api/v1/resumes")
LIMIT = 5_000_000


async def require_candidate(request):
    session = await require_session(request)
    if session.role != "candidate":
        raise HTTPException(403, "Candidate access required.")
    return session


class Uploads:
    def __init__(self, root=DATABASE.parents[1] / "temporary" / "uploads", engine=None):
        self.root = root
        self.counters = PageCounters()
        self.receipts = {}
        self.validation_results = {}
        self.validation_active = set()
        self.active = set()
        self.pending_cleanup = set()

    def sweep(self, sessions):
        for path in self.pending_cleanup.copy():
            try:
                path.unlink(missing_ok=True)
                self.pending_cleanup.discard(path)
            except OSError:
                log.warning("UPLOAD_CLEANUP_FAILED")
        for key in list(self.receipts):
            if key not in sessions:
                path, _ = self.receipts[key]
                self.discard(key, path)

    def startup(self):
        self.root.mkdir(parents=True, exist_ok=True)
        for path in self.root.glob("*.pdf"):
            if len(path.stem) == 32 and all(c in "0123456789abcdef" for c in path.stem):
                path.unlink()

    def count(self):
        with closing(sqlite3.connect(DATABASE, timeout=15)) as db, db:
            db.execute("PRAGMA busy_timeout=15000")
            changed = db.execute("UPDATE stats SET uploads=uploads+1 WHERE id=1")
            if changed.rowcount != 1:
                raise RuntimeError("Missing statistics row")

    def discard(self, key, path):
        receipt = self.receipts.get(key)
        if receipt and receipt[0] == path:
            del self.receipts[key]
        self.validation_results.pop(key, None)
        try:
            path.unlink(missing_ok=True)
        except OSError:
            self.pending_cleanup.add(path)
            log.warning("UPLOAD_CLEANUP_FAILED")


class PageCounters:
    """Four admission slots. Each child reads one server-generated path and exits."""
    capacity = 4

    def __init__(self):
        self.lock = Lock()
        self.idle = []
        self.closed = False

    @staticmethod
    def spawn():
        return subprocess.Popen(
            [sys.executable, "-I", str(Path(__file__).with_name("count_pages.py"))],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    def replenish(self):
        try:
            return self.spawn()
        except OSError:
            log.warning("PDF_COUNTER_START_FAILED")
            return None  # Retry this slot on the next request.

    def start(self):
        with self.lock:
            if self.idle or self.closed:
                raise RuntimeError("Invalid counter lifecycle")
            self.idle = [self.replenish() for _ in range(self.capacity)]

    def close(self):
        with self.lock:
            self.closed = True
            idle, self.idle = self.idle, []
        for worker in idle:
            if worker is not None:
                with worker:
                    worker.kill()

    def inspect(self, path):
        with self.lock:
            if not self.idle:
                raise RuntimeError("PDF counters unavailable")
            worker = self.idle.pop(0)
        try:
            with worker or self.spawn() as child:
                try:
                    child.communicate(input=os.fsencode(path), timeout=10)
                except BaseException:
                    child.kill()
                    raise
                if child.returncode == 42:
                    raise HTTPException(422, "Choose a readable, unlocked PDF with 1 to 10 pages.")
                if child.returncode:
                    raise RuntimeError("PDF worker unavailable")
        finally:
            with self.lock:
                if not self.closed:
                    self.idle.append(self.replenish())


@router.get("/processing-status")
async def status(request: Request):
    await require_candidate(request)
    key = request.cookies["ri_session"]
    uploads = request.app.state.uploads
    receipt = uploads.receipts.get(key)
    if not receipt:
        return {"status": "ready"}
    result = uploads.validation_results.get(key)
    return {"status": "validated" if result and result[0] == receipt[0] else "received"}


@router.post("/validate")
async def validate(request: Request):
    current = await require_candidate(request)
    settings = request.app.state.settings
    if request.headers.get("origin") != settings.origin or not secrets.compare_digest(
        current.csrf.encode(), request.headers.get("x-csrf-token", "").encode()
    ):
        raise HTTPException(403, "Sign-in verification failed.")

    key = request.cookies["ri_session"]
    uploads = request.app.state.uploads
    receipt = uploads.receipts.get(key)
    if not receipt:
        raise HTTPException(409, "Upload a PDF before validation.")
    path, _ = receipt
    cached = uploads.validation_results.get(key)
    if cached and cached[0] == path:
        return {"status": cached[1]}
    if key in uploads.active or key in uploads.validation_active:
        raise HTTPException(429, "Processing is already in progress. Retry shortly.")
    if len(uploads.validation_active) >= 4:
        raise HTTPException(429, "Processing capacity is busy. Retry shortly.")

    uploads.validation_active.add(key)
    try:
        result = await asyncio.to_thread(validate_pdf, path)
        await require_candidate(request)
        current_receipt = uploads.receipts.get(key)
        if not current_receipt or current_receipt[0] != path:
            raise HTTPException(409, "Upload another PDF and retry.")
        if result.status == "not_resume":
            uploads.discard(key, path)
            return {"status": "not_resume"}
        uploads.validation_results[key] = (path, result.status, result.snapshot)
        return {"status": result.status}
    except InvalidDocument as exc:
        messages = {
            "corrupt": "Export a new PDF and retry.",
            "encrypted": "Provide an unlocked PDF.",
            "pages": "Keep your PDF at 10 pages or fewer.",
            "scan": "Provide a PDF with selectable text.",
            "unreadable": "Please provide a clearer PDF.",
            "hidden": "Please export a clean copy.",
            "complex": "Please export a simpler PDF and retry.",
        }
        uploads.discard(key, path)
        raise HTTPException(422, messages[exc.status]) from None
    except ProcessingFailure:
        log.warning("RESUME_VALIDATION_FAILED")
        raise HTTPException(503, "Validation unavailable. Please retry.") from None
    finally:
        uploads.validation_active.discard(key)


@router.post("/upload")
async def receive(request: Request):
    current = await require_candidate(request)
    settings = request.app.state.settings
    if request.headers.get("origin") != settings.origin or not secrets.compare_digest(
        current.csrf.encode(), request.headers.get("x-csrf-token", "").encode()
    ):
        raise HTTPException(403, "Sign-in verification failed.")
    try:
        operation = UUID(request.headers.get("idempotency-key", ""))
    except ValueError:
        raise HTTPException(400, "Missing upload reference.") from None
    if request.headers.get("content-type") != "application/pdf":
        raise HTTPException(415, "Choose a PDF.")
    key = request.cookies["ri_session"]
    uploads = request.app.state.uploads
    if key in uploads.validation_active:
        raise HTTPException(429, "Validation is in progress. Retry shortly.")
    if key in uploads.receipts:
        if operation in uploads.receipts[key][1]:
            return {"status": "received"}
        if len(uploads.receipts[key][1]) >= 100:
            raise HTTPException(429, "Session upload limit reached.")
    if key in uploads.active or len(uploads.active) >= PageCounters.capacity:
        raise HTTPException(429, "An upload is in progress. Retry shortly.")
    uploads.active.add(key)
    path = uploads.root / (uuid4().hex + ".pdf")
    committed = False
    try:
        size = 0
        async with asyncio.timeout(60):
            with path.open("xb") as file:
                async for chunk in request.stream():
                    size += len(chunk)
                    if size > LIMIT:
                        raise HTTPException(413, "Choose a PDF up to 5 MB.")
                    file.write(chunk)
                file.flush()
                os.fsync(file.fileno())
        with path.open("rb") as file:
            if file.read(5) != b"%PDF-":
                raise HTTPException(415, "Choose a PDF.")
        await asyncio.to_thread(uploads.counters.inspect, path)
        await require_candidate(request)
        # The commit and receipt assignment have no await between them.
        uploads.count()
        old = uploads.receipts.get(key)
        history = old[1] if old else set()
        history.add(operation)
        uploads.receipts[key] = (path, history)
        uploads.validation_results.pop(key, None)
        committed = True
        if old:
            uploads.pending_cleanup.add(old[0])
            try:
                old[0].unlink(missing_ok=True)
                uploads.pending_cleanup.discard(old[0])
            except (OSError, sqlite3.Error):
                log.warning("UPLOAD_CLEANUP_FAILED")
        return {"status": "received"}
    except (OSError, TimeoutError, RuntimeError, sqlite3.Error, subprocess.TimeoutExpired):
        log.warning("UPLOAD_FAILED")
        raise HTTPException(503, "Upload unavailable. Please retry.") from None
    finally:
        uploads.active.discard(key)
        if not committed:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                uploads.pending_cleanup.add(path)
                log.warning("UPLOAD_CLEANUP_FAILED")


async def cleanup_uploads(app):
    while True:
        await asyncio.sleep(15)
        try:
            app.state.store.purge()
            app.state.uploads.sweep(app.state.store.sessions)
            from app.modules.fullstack import cleanup_rejected_applications
            cleanup_rejected_applications()
        except (OSError, sqlite3.Error):
            log.warning("UPLOAD_CLEANUP_FAILED")
