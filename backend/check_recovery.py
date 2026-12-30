"""Disposable recovery and contention checks. Never target an existing store."""
import json
import os
import sqlite3
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.core.config import LOCAL, Settings
from app.main import create_app
from app.modules import fullstack as service
from app.modules.auth.sessions import Session
from app.modules.storage import inventory, private_pdf
from check_validation import RESUME, create_pdf
from recovery import DB, FILES, transfer


def check(root):
    source, backup, restored = (root / name for name in ("source", "backup", "restored"))
    private = source / FILES
    private.mkdir(parents=True)
    pdf = private / (uuid.uuid4().hex + ".pdf")
    create_pdf(pdf, RESUME)
    assert private_pdf(private, root / "previous" / FILES / pdf.name) == pdf
    assert private_pdf(private, root / "outside" / pdf.name) is None
    assert private_pdf(private, root / "outside" / "arbitrary.pdf") is None
    with patch.object(service, "DB_PATH", source / DB), patch.object(service, "UPLOAD_ROOT", private):
        service.init_db()
        with service.connect() as db:
            assert inventory(db, private)["unreferenced"] == 1
        assert pdf.is_file()
        with service.connect() as db:
            db.execute("INSERT INTO app_users VALUES('u',NULL,'Example',NULL,NULL,'candidate','fixture')")
            db.execute("INSERT INTO applicants VALUES('a','u',?,'{}','[]',80,75,'[]','eligible','fixture')", (str(pdf),))
            db.execute("UPDATE stats SET rejected=4")
            db.execute("""INSERT INTO rejected_applications VALUES('r','Private Fixture','private@example.test',
                       '[]',0,0,'low','2026','2099')""")
            db.execute("""INSERT INTO assessments(id,applicant_id,question_order,question_snapshot,started_at,
                       deadline,status) VALUES('s','a',?,?,1,2,'in_progress')""",
                       (json.dumps(list(range(20))), json.dumps(service.question_snapshot(service.QUESTIONS, range(20)))))
        assert transfer(source, backup) == 1
        assert transfer(backup, restored, restore=True) == 1
        assert (restored / "RESTORE_VERIFIED").is_file()
        assert b"private@example.test" not in (backup / DB).read_bytes()
        with closing(sqlite3.connect(restored / DB)) as db:
            assert db.execute("SELECT rejected FROM stats").fetchone()[0] == 4
            assert db.execute("SELECT COUNT(*) FROM rejected_applications").fetchone()[0] == 0
            assert inventory(db, restored / FILES) == {"available":1, "missing":0, "unreferenced":0}
            assert Path(db.execute("SELECT resume_path FROM applicants").fetchone()[0]).read_bytes() == pdf.read_bytes()
        with service.connect() as db:
            assert db.execute("SELECT COUNT(*) FROM rejected_applications").fetchone()[0] == 1
        (backup / FILES / pdf.name).write_bytes(b"damaged synthetic file")
        try:
            transfer(backup, root / "damaged", restore=True)
        except ValueError:
            assert not (root / "damaged" / "RESTORE_VERIFIED").exists()
        else:
            raise AssertionError("Damaged file accepted")

        app = create_app(Settings(LOCAL, "", ""))
        app.state.uploads.root = root / "temporary"
        with TestClient(app) as client:
            with service.connect() as db:
                assert db.execute("SELECT submission_reason FROM assessments").fetchone()[0] == "timeout"
                db.execute("INSERT INTO app_users VALUES('v',NULL,'Example',NULL,NULL,'candidate','fixture')")
                db.execute("INSERT INTO applicants VALUES('b','v','unused','{}','[]',80,75,'[]','eligible','fixture')")
            app.state.store.sessions["test"] = Session("v", "csrf", time.monotonic()+120)
            client.cookies.set("ri_session", "test")
            headers = {"origin":LOCAL,"x-csrf-token":"csrf"}
            prefix = "/api/v1/assessments/"
            start = time.perf_counter()
            with ThreadPoolExecutor(max_workers=4) as pool:
                attempts = list(pool.map(lambda _: client.post(prefix+"start", headers=headers), range(8)))
                assert all(response.status_code == 200 for response in attempts)
                assert len({response.json()["id"] for response in attempts}) == 1
                results = list(pool.map(lambda _: client.post(prefix+"submit", headers=headers), range(8)))
                assert all(response.status_code == 200 for response in results)
            elapsed = time.perf_counter()-start
            with service.connect() as db:
                assert db.execute("SELECT COUNT(*) FROM assessments WHERE applicant_id='b' AND score=0").fetchone()[0] == 1
            for _ in range(30):
                response = client.post("/api/v1/auth/login", json={"password":"redaction-fixture"})
                assert response.status_code == 422 and "redaction-fixture" not in response.text
            response = client.post("/api/v1/auth/login", json={})
            assert response.status_code == 429 and response.headers["retry-after"]
            assert response.headers["cache-control"] == "no-store"
            print(f"PASS: backup, restore, corruption, offline deadline, rate limits, 4 threads / 16 requests in {elapsed:.3f}s")


if __name__ == "__main__":
    with TemporaryDirectory() as directory, patch.dict(os.environ, ADMIN_EMAIL="", ADMIN_PASSWORD=""):
        check(Path(directory))
