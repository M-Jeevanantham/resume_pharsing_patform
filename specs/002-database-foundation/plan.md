# F02 plan

1. Pin compatible SQLAlchemy and Alembic versions. Use Python sqlite3 via SQLAlchemy and a single explicit database path under backend/storage/database.
2. Provide a connection factory with connection-level PRAGMAs, a transaction helper and bounded retries only for acquiring a write lock. Keep blocking work out of async handlers. No authentication integration.
3. Configure Alembic with shared metadata and the same engine. After schema approval implement the first migration and test on disposable databases before applying to the project store. No automatic migrations on app startup.
4. Validate constraints, transaction rollback, writer contention and repeatable upgrades. Recover by closing failed transactions, resolving locks or permissions and inspecting revision state. Never overwrite an existing database to recover.
