"""Use generated PDFs and a disposable migrated database."""
import asyncio
import gc
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

import httpx
import pymupdf
from alembic import command

from app.core.config import LOCAL, Settings
from app.main import create_app
from app.modules.auth.sessions import Session
from app.modules.files.upload import LIMIT, Uploads
from app.modules.files import upload as upload_module
from app.db.engine import database_engine
from check_db import migrate


def pdf(pages):
    with pymupdf.open() as doc:
        for _ in range(pages):
            doc.new_page()
        return doc.tobytes()


async def run(folder):
    root = Path(folder)
    engine = database_engine(root / "fixture.sqlite3")
    migrate(engine, command.upgrade, "head")
    upload_module.DATABASE = root / "fixture.sqlite3"
    app = create_app(Settings(LOCAL, "", ""))
    uploads = Uploads(root / "files", lambda: engine)
    uploads.startup()
    uploads.counters.start()
    app.state.uploads = uploads
    async with httpx.AsyncClient(base_url=LOCAL, transport=httpx.ASGITransport(app=app)) as client:
        headers = {"origin": LOCAL, "x-csrf-token": "example", "content-type": "application/pdf",
                   "idempotency-key": str(uuid4())}

        async def post(data, expected):
            r = await client.post("/api/v1/resumes/upload", content=data, headers=headers)
            assert r.status_code == expected, (r.status_code, expected)
        await post(b"", 401)
        app.state.store.sessions["fixture"] = Session("subject", "example", monotonic() + 300)
        client.cookies.set("ri_session", "fixture")
        headers["origin"] = "https://other.test"
        await post(b"", 403)
        headers["origin"] = LOCAL
        await post(b"invalid", 415)
        await post(b"%PDF-" + bytes(LIMIT), 413)
        failed = uploads.counters.idle[0]
        failed.kill()
        failed.wait()
        await post(pdf(1), 503)
        assert not uploads.receipts and not list(uploads.root.iterdir())
        await post(b"%PDF-invalid", 422)
        await post(pdf(11), 422)
        await post(pdf(1), 200)
        await post(pdf(1), 200)
        headers["idempotency-key"] = str(uuid4())
        await post(pdf(10), 200)
        assert len(list(uploads.root.glob("*.pdf"))) == 1
        assert (await client.get("/api/v1/resumes/processing-status")).json() == {"status": "received"}
        with engine.connect() as db:
            assert db.exec_driver_sql("SELECT uploads,rejected FROM stats").one() == (2, 0)
            assert db.exec_driver_sql("SELECT count(*) FROM users").scalar() == 0
        uploads.sweep({})
        assert not list(uploads.root.iterdir())
    initial = uploads.counters.idle.copy()
    with TemporaryDirectory() as directory:
        sample = Path(directory) / "valid.pdf"
        sample.write_bytes(pdf(1))
        await asyncio.gather(*(asyncio.to_thread(uploads.counters.inspect, sample)
                               for _ in range(uploads.counters.capacity)))
    assert all(child.poll() == 0 for child in initial)
    replacements = uploads.counters.idle.copy()
    assert len(replacements) == uploads.counters.capacity
    uploads.counters.close()
    assert all(child.poll() is not None for child in replacements)
    engine.dispose()
    gc.collect()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        asyncio.run(run(folder))
    gc.collect()
    print("Upload checks passed")
