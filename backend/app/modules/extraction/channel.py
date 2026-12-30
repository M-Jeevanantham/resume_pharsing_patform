"""One private, bounded shared-memory handoff per validation process."""
import json
from dataclasses import fields
from multiprocessing.shared_memory import SharedMemory

from .model import Evidence, ExtractionFailure, Field, Line
from .parser import FIELDS

LIMIT = 4 * 1024 * 1024


def encode(item):
    if isinstance(item, (Field, Line, Evidence)):
        return {f.name: getattr(item, f.name) for f in fields(item)}
    raise ExtractionFailure()


def publish(name, snapshot):
    with_memory = SharedMemory(name=name, track=False)
    try:
        offset = 0
        encoder = json.JSONEncoder(default=encode, ensure_ascii=False, separators=(",", ":"))
        for chunk in encoder.iterencode(snapshot):
            data = chunk.encode("utf8")
            if offset + len(data) > LIMIT:
                raise ExtractionFailure()
            with_memory.buf[offset:offset + len(data)] = data
            offset += len(data)
        return offset
    finally:
        with_memory.close()


def receive(memory, length):
    if type(length) is not int or not 0 < length <= LIMIT:
        raise ExtractionFailure()
    snapshot = json.loads(bytes(memory.buf[:length]))
    text = snapshot["text"]
    if not isinstance(text, str) or not text:
        raise ExtractionFailure()
    result = snapshot["fields"]
    if (set(result) != set(FIELDS) | {"skills", "has_projects"}
            or type(result["has_projects"]) is not bool or not isinstance(result["skills"], list)):
        raise ExtractionFailure()

    def check(item):
        sources = tuple(Evidence(s["section"], Line(**s["line"])) for s in item["sources"])
        value = item["value"]
        if value is not None and not isinstance(value, str):
            raise ExtractionFailure()
        Field(item["state"], item["confidence"], value, sources)

    for key, names in FIELDS.items():
        records = [result[key]] if key == "personal" else result[key]
        if not isinstance(records, list):
            raise ExtractionFailure()
        for record in records:
            if set(record) != set(names):
                raise ExtractionFailure()
            for item in record.values():
                check(item)
    for item in result["skills"]:
        check(item)
    return snapshot
