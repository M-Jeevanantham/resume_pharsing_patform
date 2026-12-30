"""Offline paired backup/restore. Operate on trusted local storage only."""
import argparse
import hashlib
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

from app.modules.storage import private_pdf

DB = Path("database/recruitment.sqlite3")
FILES = Path("accepted_resumes")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate(db):
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity failure")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Invalid references")
    if not db.execute("SELECT 1 FROM stats WHERE id=1").fetchone():
        raise ValueError("Missing statistics")


def transfer(source, target, restore=False):
    source = source.resolve(strict=True)
    target = target.resolve()
    if source == target or source in target.parents or target.exists():
        raise ValueError("Use a new destination outside the source")
    if (source / DB).resolve(strict=True) != source / DB:
        raise ValueError("Invalid database path")
    if (source / FILES).resolve() != source / FILES:
        raise ValueError("Invalid resume directory")
    if restore:
        manifest = json.loads((source / "manifest.json").read_text(encoding="utf8"))
        if manifest["version"] != 1 or digest(source / DB) != manifest["database"]:
            raise ValueError("Database checksum mismatch")
    target.mkdir(mode=0o700)
    (target / FILES).mkdir(mode=0o700)
    (target / DB).parent.mkdir(mode=0o700)
    # Redact in memory before writing a single database page to the backup.
    with closing(sqlite3.connect((source / DB).as_uri()+"?mode=ro", uri=True)) as original, \
            closing(sqlite3.connect(":memory:")) as db:
        original.backup(db)
        db.execute("PRAGMA trusted_schema=OFF")
        validate(db)
        with db:
            db.execute("PRAGMA secure_delete=ON")
            db.execute("DELETE FROM rejected_applications")
            resumes = {}
            for uid, value in db.execute("SELECT id,resume_path FROM applicants").fetchall():
                path = private_pdf(source / FILES, value) if not restore else private_pdf(source / FILES, source / FILES / value)
                if path is None or path.name in resumes or (restore and value != path.name):
                    raise ValueError("Missing, duplicate or unsafe resume")
                copied = target / FILES / path.name
                shutil.copyfile(path, copied)
                resumes[path.name] = digest(copied)
                if resumes[path.name] != digest(path):
                    raise ValueError("File changed while copying")
                location = str(copied) if restore else path.name
                db.execute("UPDATE applicants SET resume_path=? WHERE id=?", (location, uid))
            if restore and resumes != manifest["files"]:
                raise ValueError("Resume checksum mismatch")
        db.execute("VACUUM")
        validate(db)
        with closing(sqlite3.connect(target / DB)) as output:
            db.backup(output)
            validate(output)
    if not restore:
        metadata = {"version":1, "database":digest(target / DB), "files":resumes}
        (target / "manifest.json").write_text(json.dumps(metadata), encoding="utf8")
    else:
        (target / "RESTORE_VERIFIED").write_text("ok", encoding="ascii")
    return len(resumes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["backup", "restore"])
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        count = transfer(args.source, args.destination, args.operation == "restore")
    except (OSError, ValueError, sqlite3.Error, KeyError, TypeError):
        raise SystemExit("RECOVERY_FAILED: check permissions, source integrity and destination. Do not use partial output.")
    print("RECOVERY_VERIFIED", count)
