# F02 • Database foundation

As an operator I need repeatable upgrades and visible failures. As a candidate I need pre-eligibility authentication to leave no durable account.

- F02.1 Use local SQLite, SQLAlchemy and explicit Alembic migrations. Create private storage outside frontend. Keep SQL parameters out of logs.
- F02.2 Use the approved subset of data-model.md §38. Enforce identity uniqueness and integrity in SQLite. No durable rejected identity or pre-eligibility account. No admin grants or data ingestion.
- F02.3 Enforce foreign keys on each connection, WAL for the file database, bounded lock waits and rollback. Use short explicit transactions for consistent reads. Never silently retry a partially completed operation.

Requires a writable local disk, compatible wheels and separate schema approval for revisions. Lock exhaustion, failed transactions and migration errors must be visible. Activation, dashboard reads, assessment tables, retention and production backup targets remain future work. No new HTTP or UI surface.
