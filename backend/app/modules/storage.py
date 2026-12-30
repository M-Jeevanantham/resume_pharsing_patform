"""Only generated PDF names inside the configured private directory are valid."""
import re
from pathlib import Path


def private_pdf(root, value):
    stored = Path(value)
    # A moved workspace retains the original absolute directory in legacy rows.
    # Never open that directory. Only a matching generated name in this root is usable.
    if stored.parent != root and not (
            stored.is_absolute() and stored.parent.name == "accepted_resumes"
            and root.name == "accepted_resumes" and ".." not in stored.parts):
        return None
    path = root / stored.name
    try:
        if (not re.fullmatch(r"[0-9a-f]{32}\.pdf", path.name)
                or path.is_symlink() or path.resolve(strict=True).parent != root.resolve(strict=True)
                or not path.is_file()):
            return None
        return path
    except (OSError, RuntimeError):
        return None


def inventory(db, root):
    known = set()
    missing = 0
    for (value,) in db.execute("SELECT resume_path FROM applicants"):
        path = private_pdf(root, value)
        if path is None:
            missing += 1
        else:
            known.add(path.name)
    orphaned = sum(path.name not in known for path in root.glob("*.pdf"))
    return {"missing": missing, "unreferenced": orphaned, "available": len(known)}
