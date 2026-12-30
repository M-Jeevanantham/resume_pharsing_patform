# Resume Intelligence & Skill Assessment System

Build a private recruitment screening system for AI Engineering and DevOps Engineering. Candidates use Google SSO and take one common assessment if eligible.

## Start every session

Read this file, PROJECT_STATE.md, specs/constitution.md, specs/decision-log.md and the current feature packet. Inspect files, Git status, diffs and history. Locate the last completed task and open task, verify approval and reconcile drift before editing. Preserve user changes and working code. Never reset, commit, push or perform destructive actions without authorization.

## Change discipline

Follow specs/governance.md and specs/system-specification.md. Specify stories, requirements, rules, risks, failures and measurable acceptance before planning changes. Write the plan and dependent tasks, obtain phase approval, implement only approved work, verify, document and stop for acceptance. Phase 01 Google SSO is first. Preserve decision history. Require explicit approval for changes to approved requirements after documenting impact and migrations.

Use a modular monolith with React, TypeScript, Vite and Tailwind, Python FastAPI, Pydantic, Uvicorn, SQLite, SQLAlchemy and Alembic. Use local PyMuPDF, spaCy and deterministic skill rules only in their phases. Follow the library list and exclusions in specs/architecture.md. Check compatibility, pin and lock dependencies. Obtain approval for additions including testing frameworks.

## Invariants

Enforce the constitution on every change. Authorize server-side, protect secrets and private files, exclude personal data from logs, purge rejected data, keep scores and keys off candidate APIs except the D050 pre-attempt owner-only role percentages. Treat failures as retryable where possible and never as recruitment decisions. Design writes for concurrency and recovery.

Update PROJECT_STATE.md after meaningful batches, failed attempts, approvals and phase reviews. Append CHANGELOG.md, update relevant specs, decision log, notes, issues and README. Record commands, evidence and gaps. Never infer approval or verification. Follow the reporting checklist in specs/governance.md.
