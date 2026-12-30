import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

LOCAL = "http://127.0.0.1:5173"
CALLBACK = "/api/v1/auth/google/callback"


@dataclass(frozen=True)
class Settings:
    origin: str
    client_id: str
    secret: str = field(repr=False)

    @property
    def configured(self):
        return bool(self.client_id and self.secret)

    @property
    def secure(self):
        return self.origin.startswith("https://")


def load_settings():
    # Only simple KEY=value lines are supported. Never expand shell expressions.
    path = Path(__file__).resolve().parents[2] / ".env"
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            name, sep, value = line.partition("=")
            if not sep:
                raise ValueError("Invalid backend environment file")
            values[name.strip()] = value.strip()
    values.update(os.environ)
    origin = values.get("APP_ORIGIN", LOCAL)
    if origin not in {LOCAL, "http://localhost:5176"}:
        if not re.fullmatch(r"https://[a-zA-Z0-9.-]+(:[0-9]+)?", origin):
            raise ValueError("Expected an HTTPS origin without a path")
        urlsplit(origin).port  # validate port range
    client = values.get("GOOGLE_CLIENT_ID", "")
    secret = values.get("GOOGLE_CLIENT_SECRET", "")
    if client and not re.fullmatch(r"[A-Za-z0-9_-]+\.apps\.googleusercontent\.com", client):
        raise ValueError("Invalid Google web client ID")
    return Settings(origin, client, secret)
