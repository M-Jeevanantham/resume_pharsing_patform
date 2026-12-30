import os
import uuid
from pathlib import Path

from app.modules import fullstack

env_file = Path(__file__).resolve().parent / ".env"

for line in env_file.read_text(encoding="utf-8-sig").splitlines():
    if line.strip() and not line.lstrip().startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

email = os.getenv("ADMIN_EMAIL", "").strip().lower()
password = os.getenv("ADMIN_PASSWORD", "")

if not email or len(password) < 12:
    raise SystemExit("Check ADMIN_EMAIL and ADMIN_PASSWORD in backend/.env")

fullstack.init_db()

with fullstack.connect() as db:
    user = db.execute(
        "SELECT id FROM app_users WHERE email = ?", (email,)
    ).fetchone()

    password_hash = fullstack.hash_password(password)

    if user:
        db.execute(
            "UPDATE app_users SET password_hash=?, role='admin' WHERE email=?",
            (password_hash, email),
        )
    else:
        db.execute(
            "INSERT INTO app_users VALUES (?, ?, ?, ?, ?, ?, ?)",
            (uuid.uuid4().hex, email, "Administrator",
             password_hash, None, "admin", fullstack.now()),
        )

print("Admin account created/updated successfully!")