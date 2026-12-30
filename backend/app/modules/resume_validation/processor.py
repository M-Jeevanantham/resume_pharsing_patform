import json
import subprocess
import sys
from dataclasses import dataclass, field
from multiprocessing.shared_memory import SharedMemory
from pathlib import Path

from app.modules.extraction.channel import LIMIT, receive
from app.modules.extraction.model import ExtractionFailure


@dataclass(frozen=True)
class ValidationResult:
    status: str
    snapshot: dict | None = field(default=None, repr=False)


class InvalidDocument(Exception):
    def __init__(self, status):
        self.status = status


class ProcessingFailure(Exception):
    pass


def validate_pdf(path: Path) -> ValidationResult:
    try:
        with path.open("rb") as source:
            if source.read(5) != b"%PDF-":
                raise InvalidDocument("corrupt")
        memory = SharedMemory(create=True, size=LIMIT)
        try:
            return run_worker(path, memory)
        finally:
            memory.close()
            memory.unlink()
    except (OSError, subprocess.TimeoutExpired, ExtractionFailure, KeyError, TypeError,
            ValueError, AttributeError, RecursionError):
        raise ProcessingFailure from None


def run_worker(path, memory):
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            str(Path(__file__).with_name("worker.py")),
            str(path),
        ],
        input=memory.name.encode("ascii"),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=10,
        check=False,
    )

    if result.returncode:
        raise ProcessingFailure
    if len(result.stdout) > 512:
        raise ProcessingFailure
    try:
        payload = json.loads(result.stdout)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProcessingFailure from exc

    status = payload.get("status") if isinstance(payload, dict) else None
    if status == "resume":
        return ValidationResult(status, receive(memory, payload.get("length")))
    if status == "not_resume":
        return ValidationResult(status)
    if status in {"corrupt", "encrypted", "pages", "scan", "unreadable", "hidden", "complex"}:
        raise InvalidDocument(status)
    raise ProcessingFailure
