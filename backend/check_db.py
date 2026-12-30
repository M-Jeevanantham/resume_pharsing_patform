"""Verify the database foundation using disposable SQLite files and synthetic rows."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from sqlalchemy.exc import IntegrityError, OperationalError

from app.db.engine import BUSY_MS, database_engine, transaction
from app.db.models import User

ROOT = Path(__file__).resolve().parent


def migrate(engine, operation, *args):
    config = Config(str(ROOT / "alembic.ini"))
    with transaction(engine, write=True) as conn:
        config.attributes["connection"] = conn
        operation(config, *args)


def run(engine):
    migrate(engine, command.upgrade, "head")
    migrate(engine, command.check)
    with transaction(engine) as db:
        assert sa.inspect(db).has_table("app_users")
        assert sa.inspect(db).has_table("assessments")
        assert db.scalar(sa.text("SELECT count(*) FROM users")) == 0
        assert db.exec_driver_sql("SELECT id, resume_uploaded_count, rejected_count FROM recruitment_statistics").all() == [(1, 0, 0)]
        assert sa.inspect(engine).has_table("rejected_applications")
    migrate(engine, command.downgrade, "base")
    assert not sa.inspect(engine).has_table("users")
    migrate(engine, command.upgrade, "head")
    with transaction(engine, write=True) as db:
        db.execute(sa.insert(User).values(google_subject="synthetic", role="candidate"))
    migrate(engine, command.upgrade, "head")
    try:
        migrate(engine, command.downgrade, "base")
    except RuntimeError as error:
        assert "populated" in str(error)
    else:
        raise AssertionError("Populated downgrade allowed")

    for invalid in [
        sa.insert(User).values(google_subject="synthetic", role="admin"),
        sa.insert(User).values(google_subject=" ", role="candidate"),
        sa.insert(User).values(google_subject="other", role="guest"),
        sa.text("INSERT INTO users (id,google_subject,role) VALUES ('bad','other','candidate')"),
        sa.text("INSERT INTO recruitment_statistics (id) VALUES (2)"),
        sa.text("UPDATE recruitment_statistics SET rejected_count=-1"),
        sa.text("UPDATE recruitment_statistics SET resume_uploaded_count=1.5"),
        sa.text("DELETE FROM recruitment_statistics"),
    ]:
        try:
            with transaction(engine, write=True) as db:
                db.exec_driver_sql("UPDATE recruitment_statistics SET rejected_count=9")
                db.execute(invalid)
        except IntegrityError:
            continue
        raise AssertionError("Expected database constraint")

    count = sa.text("SELECT rejected_count FROM recruitment_statistics")
    with transaction(engine) as reader:
        assert reader.scalar(count) == 0
        assert reader.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"
        assert reader.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
        assert reader.exec_driver_sql("PRAGMA busy_timeout").scalar() == BUSY_MS
        with transaction(engine, write=True) as writer:
            assert writer.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
            writer.exec_driver_sql("UPDATE recruitment_statistics SET rejected_count=1")
            start = monotonic()
            try:
                with transaction(engine, write=True):
                    raise AssertionError("A second writer entered")
            except OperationalError as error:
                assert "locked" in str(error.orig)
                assert monotonic() - start < 5
        assert reader.scalar(count) == 0
    with transaction(engine, write=True) as db:
        assert db.scalar(count) == 1
        assert db.scalar(sa.text("SELECT count(*) FROM users")) == 1
        db.exec_driver_sql("UPDATE recruitment_statistics SET rejected_count=2")


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT) as folder:
        from app.modules import fullstack
        from unittest.mock import patch
        legacy = Path(folder) / "legacy.sqlite3"
        with patch.object(fullstack, "DB_PATH", legacy), patch.object(fullstack, "UPLOAD_ROOT", legacy.parent / "accepted"), patch.dict("os.environ", ADMIN_EMAIL="", ADMIN_PASSWORD=""):
            fullstack.init_db()
            with fullstack.connect() as db:
                db.execute("UPDATE stats SET uploads=9")
            old = database_engine(legacy)
            migrate(old, command.upgrade, "head")
            with old.connect() as conn:
                assert conn.exec_driver_sql("SELECT uploads FROM stats").scalar() == 9
                assert any(idx["unique"] for idx in sa.inspect(conn).get_indexes("assessments"))
            old.dispose()
        engine = database_engine(Path(folder) / "test.sqlite3")
        try:
            run(engine)
        finally:
            engine.dispose()
    print("Migration, constraints, rollback, snapshot and lock checks passed")
