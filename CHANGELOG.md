# Changelog

## 2026-12-23 — Phase 00

### Documentation

FND-01 created AGENTS.md, PROJECT_STATE.md, CHANGELOG.md and specs/ for the approved baseline and review protocol.

### Added

- FND-02 created frontend/ with a Vite React shell, TypeScript configuration and Tailwind styling.
- FND-03 created backend/app/main.py with an empty FastAPI application.
- FND-04 created both .env.example files, manifests, locks, README.md and docs/KNOWN_ISSUES.md.

### Changed

FND-04 updated PROJECT_STATE.md and specs/000-foundation/ with acceptance evidence and recorded the Phase 01 draft under specs/001-authentication/.

### Security

FND-04 added .gitignore exclusions for local environments, credentials, storage, PDFs and databases. No business endpoints enabled.

### Fixed

No existing defects changed.

### Removed

No project files removed.

## 2026-12-23 — Phase 01 (0.2.0)

### Added

AUTH-001 to AUTH-004 added backend/app/core/config.py, backend/app/modules/auth/{google,routes,sessions}.py, backend/check_auth.py and frontend/src/features/auth/{Login,ResumeArt}.tsx.

### Changed

AUTH-001 updated backend/.env.example, requirements.txt and requirements.lock. AUTH-004 replaced the development screen and connected backend/app/main.py, frontend/src/main.tsx, frontend/src/styles.css and frontend/vite.config.ts.

### Fixed

AUTH-004 corrected a duplicated nonce argument in the offline check.

### Security

AUTH-002 and AUTH-003 added state, nonce, S256, signed identity checks, cookie rotation, expiry, CSRF validation and default admin denial. No permanent users.

### Documentation

AUTH-001 to AUTH-004 updated README.md, PROJECT_STATE.md, docs/KNOWN_ISSUES.md, specs/001-authentication/, specs/api-contracts.md, specs/functional-requirements.md, specs/system-specification.md and specs/decision-log.md (D032). No files removed.

### Verification follow-up • 2026-12-23 • Phase 01

AUTH-002 and AUTH-004 expanded backend/check_auth.py to cover the token exchange transport. Recorded live redirect, key retrieval, secret exclusion and mobile cancellation checks in specs/001-authentication/implementation-notes.md, PROJECT_STATE.md and docs/KNOWN_ISSUES.md.

### Fixed • 2026-12-23 • Phase 01

AUTH-002 updated backend/app/modules/auth/google.py to handle small provider clock differences for issued-at. Added safe failure categories to routes.py and time-boundary checks to backend/check_auth.py. Updated the authentication spec, implementation notes and project state.
AUTH-004 confirmed live Google sign-in after restart. Closed KI-004 in docs/KNOWN_ISSUES.md. No files removed.

## 2026-12-23 — Phase 02

### Added

DB-001–004 added backend/app/db/engine.py and models.py, backend/alembic.ini, backend/migrations/env.py, script.py.mako and versions/0001_foundation.py, backend/check_db.py and private backend/storage/database/recruitment.sqlite3. Added docs/DATABASE.md and specs/002-database-foundation/.

### Changed

AUTH-003 preserved the user edit to backend/app/modules/auth/sessions.py. Updated backend/check_auth.py and frontend/src/features/auth/Login.tsx for D033. DB-001 pinned SQLAlchemy and Alembic in backend/requirements.txt and requirements.lock.

### Security

DB-003 created zero accounts. Sign-in remains volatile. Longer sessions increase exposure on shared computers. Restart invalidated existing sessions.

### Documentation

Updated README.md, PROJECT_STATE.md, docs/KNOWN_ISSUES.md, specs/decision-log.md (D033–D034), data-model.md, api-contracts.md, functional-requirements.md, system-specification.md and the authentication packet. No project files removed.

## 2026-12-23 — Phase 03

UP-01 added backend/app/modules/files/upload.py and count_pages.py and wired app/main.py. Updated requirements.txt and requirements.lock. UP-02 added frontend/src/features/resume/Upload.tsx and changed Login.tsx and styles.css. UP-03 added backend/check_upload.py and the specs/003-resume-upload packet. Updated README.md, specifications, decision log and project state. No migration or file removal.

## 2026-12-23 — Phase 04 planning

### Documentation

Prepared specs/004-resume-validation/spec.md, plan.md, tasks.md, acceptance.md and implementation-notes.md. The packet limits scope to PDF validation and resume classification. OCR, extraction, matching, eligibility, persistence and assessment work remain unapproved and unstarted.

## 2026-12-23 — Phase 03 acceptance and Phase 04 authorization

### Documentation

User accepted Phase 03 and authorized Phase 04. D036 records a strict >55/100 resume classification threshold and no numeric negative-evidence penalties. Phase 04 implementation began within the approved packet.

## 2026-12-23 — Phase 04 implementation

### Added

VAL-001–003 added backend/app/modules/resume_validation/{processor,worker}.py and backend/check_validation.py for private PDF validation, bounded PyMuPDF analysis and weighted resume classification.

### Changed

VAL-004–005 updated backend/app/modules/files/upload.py and frontend/src/features/resume/Upload.tsx to invoke authenticated validation, discard invalid/non-resume documents, and support retryable processing failures. Updated README.md, specs/api-contracts.md, specs/004-resume-validation/, PROJECT_STATE.md and docs/KNOWN_ISSUES.md.

### Security

No candidate score, evidence, document text or file path is returned or logged. The worker has a ten-second deadline and extraction/output bounds. Windows OS CPU/memory limits are not enforced; KI-006 keeps this local-only pending platform isolation review. No dependency or database migration added.

### Verification

`backend\.venv\Scripts\python.exe backend\check_validation.py`, `backend\check_upload.py`, `backend\check_auth.py`, `backend\.venv\Scripts\python.exe -m pip check`, and `npm.cmd --prefix frontend run build` passed. Browser interaction and production isolation remain unverified; see Phase 04 implementation notes.

## 2026-12-23 — Phase 04 acceptance and Phase 05 planning

### Documentation

User accepted Phase 04 and authorized Phase 05 planning. Added specs/005-resume-extraction/{spec,plan,tasks,acceptance,implementation-notes}.md. The packet documents the unresolved one-pass text/layout handoff, proposed field confidence model, and spaCy/model compatibility and dependency approval gate. No Phase 05 source, dependency or schema changes.

## 2026-12-23 — Phase 05 authorization and compatibility check

### Documentation

User approved D037's categorical confidence model and one-pass volatile handoff, authorized Phase 05 implementation, and approved D038 pins `spacy==3.8.21` plus `en_core_web_sm==3.8.0` with the official wheel hash. The spaCy CPython 3.14 Windows x64 wheel and binary dependency resolution pass dry-run. Updated backend/requirements.txt and requirements.lock from the resolved pins. Installing the requirements failed after repeated resets from the official GitHub model release asset; no packages were installed and no source/schema changes were made. Phase 05 is blocked by KI-007 pending an approved artifact source.

## 2026-12-23 — Phase 05 regex-only change proposal

### Documentation

After the approved model wheel remained unreachable, the user requested a regex-only approach for Phase 05. Added specs/005-resume-extraction/change-impact.md documenting the requirement, dependency, API, data, security, privacy, migration, risk, and acceptance impacts. Updated PROJECT_STATE.md to mark the proposal as awaiting explicit approval. D038 and the Phase 05 specification remain unchanged; no dependency, source, API, or database changes were made.

## 2026-12-23 — Phase 05 regex-only change approval

### Changed

User approved D039 after reviewing the documented impact. D039 supersedes D038 for Phase 05 only; Phase 06 spaCy skill recognition remains unchanged. Updated the Phase 05 specification, plan, tasks, acceptance criteria, architecture notes, README, known issues, implementation notes, and project state. EXT-001 began; source implementation has not started.


## 2026-12-23 — Integrated local MVP (phases 00–14)

### Added
- Added `backend/app/modules/fullstack.py` with manual candidate registration/login, administrator provisioning, role-aware APIs, resume extraction, normalized skill matching, eligibility, common question bank, timed assessment, violations, scoring, candidate summary and administrator dashboard.
- Added `backend/check_fullstack.py`, a disposable end-to-end smoke test.
- Added `docs/PHASE_COMPLETION.md`.

### Changed
- Extended the frontend sign-in page with manual registration/login, Google OAuth, candidate workflow, assessment UI and administrator dashboard.
- Extended resume upload UI to continue from validation into extraction and matching.
- Updated upload statistics to use the application aggregate table.
- Updated README, API contracts, decision log, project state and known issues.
- D040 adds role-based manual authentication alongside Google OAuth. Public registration is candidate-only; administrator accounts are provisioned by the owner.
- D041 approves the initial 100-point profiles, sample 20-question assessment and one-point scoring.

### Verification
- Python compilation and FastAPI import passed.
- `backend/check_fullstack.py` passed with a temporary database and synthetic resumes, including accepted and rejected paths.
- TypeScript type-check passed.
- Vite production build could not be confirmed in the preparation environment because the optional Rolldown platform binding was unavailable; target-machine clean install/build remains required.

## 2026-12-23 — CR-001 implementation

### Added
- Rejected application persistence with exact 30-calendar-day expiry, unique email protection, expiry indexing and startup/periodic cleanup.
- Administrator APIs for paginated/searchable candidates, rejected candidates, candidate detail, assessment results and proctoring reports.
- A responsive SaaS-style administrator dashboard with real overview, candidate, rejection, result and proctoring views.
- Professional candidate rejection and assessment completion screens.
- Assessment submission-reason persistence and assessment result correct/incorrect counts.

### Changed
- Eligibility changed to backend-authoritative `AI > 50 OR DevOps > 50`; exactly 50 remains rejected and scores are not rounded before evaluation.
- Google OAuth account setup now retains verified email and name for the active account; rejected temporary account cleanup remains in place.
- Existing 20-question, 15-minute, answer persistence and three-violation proctoring behavior remains preserved.

### Security
- Rejected records contain only the approved limited fields and no resume, extracted content, password, token or session data.
- Every administrator endpoint continues to enforce administrator role and candidate assessment operations enforce eligibility.

### Verification
- `check_db.py`, `check_auth.py`, `check_validation.py`, `check_upload.py`, `check_fullstack.py`, `pip check`, and `npm run build` passed.

## 2026-12-23 — Resume upload-to-assessment false rejection

### Fixed
- PDF validation now tolerates up to 1 point of text bounding-box overflow at the page edge, preventing a coordinate-rounding false positive while retaining rejection for meaningful off-page text.
- Resume upload errors are displayed in a prominent alert.

### Verification
- The affected PDF now validates as a resume; extraction returns eligible; assessment start returns `in_progress` with 20 questions using an isolated temporary database.
- `check_validation.py` and the frontend production build passed.

## 2026-12-24 - Phase 05 and UI maintenance

- D043 added deterministic private extraction in the existing validation worker and removed the second API PDF open. Added bounded memory transfer, immediate session cleanup, field evidence, tests and transitive Python pins.
- D044 adapted local shadcn/ui components for authentication, upload, assessment and admin screens. Fixed competing assessment actions, failed-save feedback, mobile navigation and search focus.
- Reconciled D042 policy documentation. See docs/MAINTENANCE_2026-12-24.md for verification and outstanding acceptance. No schema changes.

## 2026-12-25 - D045 specification alignment

Audited phases 00-14. Corrected candidate role checks, explicit skill context, uncertainty retries, instructions before assessment start, server deadline recovery, stale answer handling, warnings, repeated submission and dashboard totals. Added synthetic fixtures. See docs/FLOW_REVIEW.md for evidence and remaining work.

## 2026-12-25 - D046 completion through Phase 14

- Added 006-014 packets, runtime schema adoption, PDF quotas, versioned matching and bank snapshots, retry-safe local activation, assessment ownership and incident history.
- Added protected administrator evidence and answer review, request throttles, monitoring, recovery scripts, timing and restore fixtures.
- Fixed authentication test isolation and browser answer tab header. Recorded prior uncertainty and the Windows spaCy limitation in docs/COMPLETION_REVIEW.md. No source deletion or dependency changes beyond D046.

## 2026-12-25 - D047
Added backend/wsl.sh, backend/check_spacy.py and frontend/vite.wsl.config.ts. Updated backend/app/db/engine.py and modules/fullstack.py to share a configurable absolute storage root, core/config.py for the separate local origin and frontend/tsconfig.json for both Vite configurations. Updated Phase 06, API and review records and startup instructions. No dependency, database schema or Windows security changes.

## F14-02 local performance follow-up
Updated backend/app/main.py and app/modules/files/upload.py and count_pages.py for bounded prestarted single-use counters. Updated backend/check_upload.py and check_performance.py. Recorded D048, README, feature notes, issues, state and completion review. No dependency or schema changes.

## 2026-12-27 - D049 and D050
Updated AdminDashboard, Login and styles. Added shared Brand, local shadcn/ui Table and Badge, and ResumeReview. Narrowed backend/app/modules/fullstack.py warning validation and added owner-only pre-attempt review and submitted warning count. Extended backend/check_fullstack.py and frontend/check_ui.mjs. Updated project instructions, README, state, constitution, API, requirements, decisions, acceptance and feature notes. No files removed.

## DEV-01
Added start.cmd, a double-click launcher for the existing local servers, with prerequisite checks, occupied port handling and --check. Updated README, project state, Phase 06 plan and D051.

## D052 - Local request and error logs
Added logs.cmd, backend/app/core/diagnostics.py and backend/check_logging.py. Updated backend/wsl.sh, main.py, monitor.py, auth routes, fullstack, screening and upload logging. Added response request IDs, local rotating files and console fallback. Updated README, state, API contract, Phase 14 plan, tasks, notes and decision log. No files removed.

## D053 - Resume extraction
Updated backend/app/modules/extraction/parser.py and backend/app/modules/fullstack.py for common contact, job, education, credential and skill formats. Expanded backend/check_extraction.py and backend/check_fullstack.py. Updated Phase 05 packet, README, state and decisions. No files removed, migration, package change or scoring formula change.

D053 follow-up. Updated backend/app/modules/extraction/parser.py, backend/check_extraction.py and backend/check_fullstack.py for compact initials and resume banners. Updated Phase 05 documentation, README and project state. No dependency or data changes.

D054 AUTH-005. Updated backend/app/modules/auth/google.py, backend/app/modules/fullstack.py and frontend/src/features/auth/Login.tsx for validated Google profile names and neutral greetings. Extended backend/check_auth.py and frontend/check_ui.mjs. Updated Phase 01 packet, API contract, README, decision log and state. No files removed, dependencies or migrations.
