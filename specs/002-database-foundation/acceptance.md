# F02 acceptance

- C1. Verify pinned dependencies, foreign keys on separate connections, WAL and configured timeout. Check migration head and metadata agreement.
- C2. Upgrade an empty temporary file twice. Confirm the approved schema, zero accounts, constraints against invalid inserts and preserved data across upgrade. Confirm user sign-in does not persist a user.
- C3. Force a failing transaction and simultaneous writers. Confirm rollback, bounded lock failure, snapshot consistency and subsequent successful writes. Exercise downgrade only on an isolated disposable file. Run authentication checks and frontend build. Document limits and remaining gaps.
