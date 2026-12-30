"""SQLite resources for local, single-host use."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from time import sleep

from sqlalchemy import URL, create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import NullPool

# The optional Linux development launcher uses a separate private local store.
STORAGE_ROOT = Path(os.environ.get("RI_STORAGE_ROOT", Path(__file__).resolve().parents[2] / "storage"))
if not STORAGE_ROOT.is_absolute():
    raise ValueError("RI_STORAGE_ROOT must be absolute")
DATABASE = STORAGE_ROOT / "database" / "recruitment.sqlite3"
BUSY_MS = 500
ATTEMPTS = 3


def database_engine(path: Path = DATABASE):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    engine = create_engine(
        URL.create("sqlite+pysqlite", database=str(path)),
        connect_args={"isolation_level": None, "timeout": BUSY_MS / 1000},
        poolclass=NullPool,
        hide_parameters=True,
    )

    @event.listens_for(engine, "connect")
    def configure(db, _):
        db.execute("PRAGMA foreign_keys=ON")
        if db.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
            raise RuntimeError("SQLite foreign key enforcement unavailable")
        if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
            raise RuntimeError("SQLite WAL unavailable")
        db.execute("PRAGMA synchronous=FULL")

    @event.listens_for(engine, "begin")
    def begin(connection):
        # Acquire the writer lock before yielding control to the caller.
        if not connection.get_execution_options().get("write_lock"):
            connection.exec_driver_sql("BEGIN")
            return
        for attempt in range(ATTEMPTS):
            try:
                connection.exec_driver_sql("BEGIN IMMEDIATE")
                return
            except OperationalError as error:
                code = getattr(error.orig, "sqlite_errorcode", 0) & 255
                if code not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED) or attempt == ATTEMPTS - 1:
                    raise
                sleep(0.05 * (attempt + 1))

    return engine


@contextmanager
def transaction(engine, *, write=False):
    with engine.connect() as connection:
        connection.execution_options(write_lock=write)
        with connection.begin():
            yield connection
