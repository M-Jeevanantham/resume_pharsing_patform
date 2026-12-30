"""Question snapshots and single-worker assessment access."""
import time
from threading import Lock
from fastapi import HTTPException

BANK_VERSION = "D041.sample.1"


def snapshot(bank, order):
    return [{"id": index, "question": bank[index][0], "options": list(bank[index][1:5]),
             "correct": bank[index][5], "marks": 1, "topic": "Engineering fundamentals",
             "version": BANK_VERSION, "active": True} for index in order]


class AttemptAccess:
    """A live attempt belongs to a single session and browser tab at a time."""
    def __init__(self):
        self.owners = {}
        self.lock = Lock()

    def require(self, request, row):
        if row["status"] != "in_progress" or row["deadline"] <= time.time():
            return
        store = request.app.state.store
        sid = request.cookies.get("ri_session")
        tab = request.headers.get("x-assessment-tab", "")
        if len(tab) > 64:
            raise HTTPException(400, "Invalid tab reference.")
        now = time.monotonic()
        with self.lock:
            self.owners = {key: value for key, value in self.owners.items()
                           if value[2] > now and value[0] in store.sessions}
            owner = self.owners.get(row["id"])
            if owner and owner[:2] != (sid, tab):
                raise HTTPException(423, "Assessment active elsewhere. Close the other tab and retry in 30 seconds.")
            self.owners[row["id"]] = (sid, tab, now + 30)
