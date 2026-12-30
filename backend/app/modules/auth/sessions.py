import asyncio
import secrets
from dataclasses import dataclass
from time import monotonic

from fastapi import HTTPException, Request

SESSION_SECONDS = 86400
CAPACITY = 2048


def token():
    return secrets.token_urlsafe(32)


@dataclass(frozen=True, repr=False)
class Flow:
    state: str
    nonce: str
    verifier: str
    expires: float


@dataclass(frozen=True, repr=False)
class Session:
    subject: str
    csrf: str
    expires: float
    role: str = "candidate"


class Store:
    """Owned by one event loop. No awaits between validation and a mutation."""

    def __init__(self):
        self.flows: dict[str, Flow] = {}
        self.sessions: dict[str, Session] = {}

    def purge(self):
        now = monotonic()
        for records in (self.flows, self.sessions):
            for key in [k for k, v in records.items() if v.expires <= now]:
                del records[key]

    async def cleanup(self):
        while True:
            await asyncio.sleep(15)
            self.purge()

    def revoke(self, request):
        key = request.cookies.get("ri_session")
        self.sessions.pop(key, None)
        uploads = request.app.state.uploads
        receipt = uploads.receipts.get(key)
        if receipt:
            uploads.discard(key, receipt[0])

    def current(self, request):
        key = request.cookies.get("ri_session")
        session = self.sessions.get(key)
        if session and session.expires <= monotonic():
            self.revoke(request)
            return None
        return session


async def require_session(request: Request):
    session = request.app.state.store.current(request)
    if not session:
        raise HTTPException(401, "unauthenticated")
    return session


async def require_admin(request: Request):
    await require_session(request)
    # No administrators are provisioned in this phase.
    raise HTTPException(403, "forbidden")
