"""Exercise diagnostics with synthetic requests and disposable storage only."""
import asyncio
from io import StringIO
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from fastapi.responses import StreamingResponse

from app.core.config import LOCAL, Settings
from app.core.diagnostics import PrivateLog, console, file_logging, log
from app.main import create_app

SECRET = "sensitive-canary-987"


async def run(root):
    app = create_app(Settings(LOCAL, "", ""))

    @app.get("/example/{identifier}")
    def example(identifier: str):
        return {"name": SECRET}

    @app.get("/failure")
    def failure():
        raise ValueError(SECRET)

    @app.get("/storage")
    def storage():
        raise sqlite3.OperationalError(SECRET)

    @app.get("/interrupted")
    def stream():
        async def content():
            yield b"test"
            raise ValueError(SECRET)
        return StreamingResponse(content())

    output = StringIO()
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    with patch.object(console, "stream", output), file_logging(root):
        async with httpx.AsyncClient(transport=transport, base_url=LOCAL, headers={
                "X-Request-ID": SECRET, "Authorization": SECRET, "Cookie": "ri_session=" + SECRET}) as client:
            replies = await asyncio.gather(
                client.get("/example/" + SECRET),
                client.get("/unknown/" + SECRET),
                client.get("/api/v1/auth/google/callback?code=" + SECRET),
                client.post("/api/v1/auth/login", json={"password": SECRET}),
                client.get("/storage"), client.get("/failure"), client.get("/interrupted"))
            assert [r.status_code for r in replies] == [200,404,303,422,503,503,200]
            ids = [r.headers["X-Request-ID"] for r in replies]
            assert len(set(ids)) == len(ids) and all(len(i) == 32 for i in ids)
            assert all(r.headers["cache-control"] == "no-store" for r in replies)
            for _ in range(30):
                limited = await client.post("/api/v1/auth/login", json={})
            assert limited.status_code == 429
        events = (root / "logs/app.log").read_text()
        assert "status=303" in events and "cause=AUTH_INVALID" in events
        assert SECRET not in events and SECRET not in output.getvalue()
        assert len([line for line in events.splitlines() if "method=" in line]) == 37
        for event_id, expected in zip(ids, ("route=/example/{identifier}", "UNMATCHED",
                "AUTH_FAILED INVALID_STATE", "SCHEMA_VALIDATION", "STORAGE_ERROR",
                "UNEXPECTED_ERROR", "RESPONSE_FAILED")):
            assert any(event_id in line and expected in line for line in events.splitlines()), expected
        assert "route=/api/v1/auth/login status=429" in events and "cause=RATE_LIMIT" in events
        handler = next(h for h in log.handlers if isinstance(h, PrivateLog))
        assert handler.maxBytes == 5 * 1024**2 and handler.backupCount == 3
        handler.maxBytes = 110
        for _ in range(8):
            log.info("ROTATION_TEST")
        assert len(list((root/"logs").glob("app.log*"))) == 4
        with patch.object(handler, "shouldRollover", side_effect=OSError(SECRET)):
            log.error("TEST_FALLBACK")
        assert "LOG_WRITE_FAILED" in output.getvalue()
    with patch.object(console, "stream", output), file_logging(root/"logs/app.log"):
        log.warning("TEST_CONSOLE")
    assert "LOG_FILE_UNAVAILABLE" in output.getvalue() and "TEST_CONSOLE" in output.getvalue()
    assert SECRET not in output.getvalue()
    print("PASS: request IDs, privacy, errors, streaming, throttling, rotation and console fallback")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        asyncio.run(run(Path(folder)))
