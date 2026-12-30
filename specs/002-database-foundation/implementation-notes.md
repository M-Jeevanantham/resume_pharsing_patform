# Phase 02 acceptance review • 2026-12-23

D034 limits the first migration to permanent user storage and singleton statistics. ORM metadata and migrations do not provision accounts or create relationships to volatile identities. The database is separate from the active sign-in workflow.

- DB-001 / C1. Registry access required permission. The wheel dry run resolved SQLAlchemy 2.1.10 and Alembic 1.20.1. Installed exact pins, refreshed requirements.lock and passed pip check.
- DB-002 and DB-003 / C1–C2. Ran backend/check_db.py on an isolated SQLite file before touching the project store. Verified upgrade, downgrade of empty schema, second upgrade, repeatability, metadata agreement and populated downgrade refusal. Invalid UUID, blank and duplicate subjects, role, extra statistics row, fractional and negative counters and deletion failed as expected.
- DB-004 / C3. Checked foreign keys on separate connections, WAL, busy timeout, rollback after an invalid write, concurrent reader snapshot, bounded second-writer failure and subsequent lock recovery. No throughput or production durability claims.
- Windows sandbox access failed for the disposable directory and private database. Approved runs outside the sandbox passed. Removed the empty temporary directory created by the failed check. Alembic upgrade head, current and check succeeded. SQLite integrity_check returned ok. Zero users and one statistics row with both counts zero.
- backend/check_auth.py passed including the fixed 86,400-second cookie and expiry boundary. npm.cmd --prefix frontend run build passed. Restarted the backend and confirmed HTTP 200 from Vite and the session endpoint. The new 24-hour duration was tested with simulated time. No real-day soak, live reauthentication after restart, production backup restore or deployment verification.

No upload work. Next approval gate is Phase 03.
