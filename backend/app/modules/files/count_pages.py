import os
import sys
import pymupdf

if __name__ == "__main__":
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from app.modules.worker_limits import constrain
    constrain()
    # Existing development servers may still invoke the original CLI.
    legacy = len(sys.argv) == 2
    path = sys.argv[1] if legacy else sys.stdin.buffer.read()
    if not path:
        sys.exit(1)
    try:
        with pymupdf.open(os.fsdecode(path)) as document:
            valid = document.is_pdf and not document.needs_pass and 1 <= document.page_count <= 10
    except (pymupdf.FileDataError, ValueError):
        valid = False
    sys.exit(0 if valid else (2 if legacy else 42))
