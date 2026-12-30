# Project State — 2026-12-25

## Current release

**Resume Intelligence & Skill Assessment System — local MVP, version 1.0.0**

The implementation now contains a connected workflow across phases 00–14. See `docs/PHASE_COMPLETION.md` for the phase matrix and exact verification status.

## Implemented workflow

- Manual candidate registration and login alongside Google OAuth.
- Administrator login with environment-based first-admin provisioning.
- PDF upload, validation and resume classification.
- Resume field extraction and technical skill normalization.
- Independent AI Engineering and DevOps weighted skill matching.
- Strict `score > 50` eligibility.
- Limited rejected application records with a 30-calendar-day expiry; startup and periodic cleanup.
- One common 20-question sample assessment with randomized persisted question order, 15-minute server deadline, answer persistence, violation counter, submission and 1-point scoring.
- Role-protected SaaS-style administrator dashboard with real candidate, rejection, assessment and proctoring views.

## Decisions

- D040: manual candidate registration/login added alongside Google OAuth; admin self-registration prohibited.
- D041: approved initial profile weights, sample 20-question bank and one mark per correct answer.
- D042: CR-001 approved >50 eligibility, 30-day limited rejected records, and redesigned admin reporting.
- Both competency profiles total 100 points.
- A candidate qualifies when AI Engineering OR DevOps Engineering score is strictly greater than 50.
- Candidate APIs do not expose matching scores, answer keys or assessment marks.

## Verification evidence

- `python -m compileall` passed for backend source.
- FastAPI app import passed.
- `backend/check_fullstack.py` passed end-to-end using a disposable SQLite database and synthetic PDFs, including accepted and rejected candidate paths, role authorization, assessment and admin dashboard.
- `backend/check_db.py`, `backend/check_auth.py`, `backend/check_validation.py`, and `backend/check_upload.py` passed.
- Dependency `pip check` passed.
- TypeScript type-check and Vite production build passed on the target environment.
- Fixed page-edge coordinate-rounding false positives in PDF validation; the supplied test document completed validation, eligibility extraction and assessment start (20 questions) in an isolated temporary database.
- Live Google OAuth, real-browser accessibility, production deployment, backup restoration, and OS-enforced PDF process isolation remain unverified.

## Setup

See `README.md`. Copy `backend/.env.example` to `backend/.env`, configure the first administrator credentials, install backend/frontend dependencies, and run one FastAPI worker plus the Vite dev server.

## Important limitations

This is a local MVP, not production-certified recruitment software. Extraction is deterministic and English-oriented; no OCR or semantic LLM is included. Weights and questions are starter values. Password reset, email verification, MFA, shared production sessions, full admin configuration and independent security/legal review remain open.

## 2026-12-24 - Maintenance baseline
Phase 04 VAL-006 verified historically. Phase 05 EXT-001 lock regenerated. D043 and D044 authorized the extraction integration and UI-01 to UI-04. No acceptance inferred. No Git metadata. Bundled venv points to missing Python, isolated Python 3.14.2 environment reused installed packages. Initial temp directory access denied, owner-context regression checks passed.

## 2026-12-24 23:22 IST - Acceptance review

Local MVP 1.0.0. D043 and D044 approved for implementation. Phase 05 EXT-001 through EXT-008 implemented with local synthetic evidence. EXT-009 partial for broader layouts and lifecycle coverage. UI-01 through UI-04 implemented and smoke-tested. User acceptance pending for both. See [maintenance review](docs/MAINTENANCE_2026-12-24.md) for inventory, test commands, failures and limitations.

The API now consumes private validation results for eligibility. Existing D042 schema and scoring remain unchanged. The UI uses local shadcn/ui components. No new packages. The original .venv is unusable on this machine. See README for the working Python 3.14.2 interpreter. Python suite, pip check, production build and synthetic browser regression passed after fixing the initial JSX error. Git history is unavailable.

Next task is acceptance review and EXT-009 coverage of irregular layouts, expiry races and recovery. No further phase is authorized by this report.

## 2026-12-25 - Flow review
D045 authorized FLOW-01 through FLOW-05 after the phase audit. EXT-009 remains open. Git metadata still unavailable.

## 2026-12-25 08:50 IST - D045 acceptance review

FLOW-01 through FLOW-05 implemented and checked. See [evidence, inventory and remaining gaps](docs/FLOW_REVIEW.md). Initial end-to-end failure on machine learning context and temporary database cleanup corrected. Six backend checks, pip check, Python compilation, TypeScript/Vite and synthetic browser checks passed. No database migration or dependency change. EXT-009 remains partial despite new wide-header and expiry checks. Approval for implementation recorded. User acceptance pending. No subsequent phase started.

## 2026-12-25 - D046
C01-C05 approved for sequential completion. Git metadata absent. Initial pip dry-run with a constraints file failed on the PyJWT crypto extra. Retrying with locked requirements.

C01. Six isolated backend checks passed including Windows worker quotas, fresh migration, synthetic legacy adoption, restart cleanup, stale session and log fixtures. C02. Installed and froze spaCy 3.8.21, official en_core_web_sm 3.8.0 and RapidFuzz 3.14.7. pip check passed. Windows Application Control blocked thinc.numpy_ops in both sandbox and owner contexts. No security settings changed. Retain deterministic rules and flag the unavailable backend.

C02. Matching bounds, alias deduplication, uncertain fuzzy hints, versioned eligible summaries, guarded file paths and compensating activation tested with check_extraction.py and check_fullstack.py. Windows blocked spaCy so the exact and RapidFuzz route ran. No production files read or moved.

C03. Versioned snapshots, tab/session lease, incident sequence and action, fullscreen and shortcut event handling implemented. Full-stack and synthetic UI tests passed. Native fullscreen and actual browser tab lifecycle need manual review.

C04. Admin-only submitted answer review, matching details and incidents added. Candidate access denial, private resume handling, admin fixtures, production build and browser checks passed.

C05 first run. Recovery, tamper rejection, concurrent requests and backend checks passed. Found that check_auth.py mocked Google but used the default SQLite initializer, contrary to the previous assumption of isolation. It could insert a synthetic identity and execute startup cleanup. Fixed it to use temporary roots. Initial UI test failed during a rebuild with tab ownership checks. Corrected the missing answer tab header and added browser coverage.

## 2026-12-25 09:06 IST - D046 combined review

The local MVP covers foundation 00 and features 01 through 14. C01-C05 implementation and local review are recorded in docs/COMPLETION_REVIEW.md. See that report for file inventory, measurements, changed APIs, remaining risks and the correction to earlier OAuth test isolation claims. The earlier Phase 05 lock rule applied before Phase 06 installation. The current 62-package lock includes the approved model, spaCy and RapidFuzz. Windows Application Control blocked the spaCy runtime, so Phase 06 remains degraded. Reported timings used the deterministic fallback.

The latest seven regression scripts, timing harness, dependency check, TypeScript/Vite build and synthetic browser checks passed. Admission exceeded its proposed timing target. Test identity dated 2026-12-23 and one portable legacy resume path found in the existing database by read-only inspection. No cleanup or real Alembic migration performed by the new tools. Historical initializer side effects cannot be fully established.

Pending user acceptance. Next task is confirming the spaCy path on a compatible authorized host, followed by live Google OAuth and deployment review. No production use, external publication, deletion or user database migration approved.

## 2026-12-25 - F06-02 reopened

User requested continuing the original plan with Windows Smart App Control on. D046 remains the package authorization. Ubuntu 26.04 with Python 3.14.4 is installed. Initial WSL inventory was denied in the sandbox and the nested shell probe failed quoting. Direct WSL user-context invocation worked. Testing the existing lock in a new user-local environment. Git metadata still absent.

## 2026-12-25 - F06-02 verified in Ubuntu

D047 supersedes the earlier pending spaCy check for local development. Installed the locked Linux wheels in the user-local WSL environment and verified the English model. Original ports occupied, so launched the separate service on 8016 with Vite on localhost:5176. Fixed the Vite config import warning. The final wsl.sh test run passed the strict model probe and seven backend scripts with temporary per-script storage. TypeScript, HTTP origin and session checks passed. Native Windows still uses fallback. See docs/COMPLETION_REVIEW.md for timing evidence and README for restart commands.

Pending final owner acceptance. PDF admission remains above target. Live Google OAuth requires registered callback verification. Production review, historical database findings and deployment remain separate. No existing data migrated or cleaned up, no security settings changed and no Git commit.

F14-02 follow-up under the existing C05 performance review. User requested continuing. Local Google redirect preflight returned 303 with expected Google host, flow cookie, S256 and WSL callback. No account sign-in. Git metadata remains absent. See specs/014-security-recovery/plan.md.

## F14-02 local review and D048
Two synthetic Ubuntu runs met the 100 ms warm admission target. Seven regressions, spaCy probe, Windows upload test after temporary-directory permission retry, production build and synthetic browser checks passed. See docs/COMPLETION_REVIEW.md for commands and limitations. Kept both instances running per owner choice. Existing long-running backends need their next normal restart to load the change. The user will add the additional Ubuntu redirect to Google Cloud before live verification. Keep private on this laptop. Pending owner acceptance. No external deployment or data cleanup.

User requested admin theme alignment and only three types of exam violations. Recorded scope and F11 impact in specs/admin-exam-review.md. Awaiting phase approval under AGENTS.md.

D049 admin and three-rule work in progress. User approved CR-01 with both percentages under D050. No database changes.

## 2026-12-27 - Admin, candidate review and exam rules
D049 and D050 implemented and verified locally. See specs/admin-exam-review.md for the review and limitations. Owner confirmed no active exam or upload and explicitly approved restarting the Ubuntu backend. Verified the project process and restarted port 8016. Through localhost:5176, UI, both changed view modules and anonymous session returned 200. Anonymous candidate summary and admin dashboard returned 401. Sign in again after restart. Git metadata absent. Pending user acceptance and separate Google redirect configuration.
DEV-01 proposed in specs/006-skill-recognition/plan.md. No combined launcher found. Pending approval.

## DEV-01 local review
D051 approved. Added start.cmd and README instructions. From backend, ..\start.cmd --check skipped both occupied ports. Synthetic free-port and missing-file dry runs passed from a path with spaces after retrying a sandbox WinError 5 in user context. GET / and /api/v1/auth/session on localhost:5176 returned 200. No live restart, data access beyond anonymous session status, dependency or schema change. Git metadata absent. Pending owner acceptance.
Proposed LOG-01 to LOG-03 under Phase 14. Existing monitor logs only event, status and timing to the console. Pending approval.

LOG-01 to LOG-03 implementation approved. Private local diagnostics in progress under D052.

D052 first disposable regression suite passed. A failed OAuth redirect still displayed OK in the request summary. Corrected the fixed cause labels and added regression coverage. Owner approved restart of port 8016 after verification.

## D052 local review
LOG-01 through LOG-03 implemented. User authorized restart. The old process exited before the guarded restart and no signal was sent. Both ports were free. Launched updated Ubuntu and Vite servers on 8016 and 5176. Anonymous session HTTP 200 matched the viewer request ID and file mode 600. Model probe, logging checks and seven earlier suites passed. See Phase 14 notes and README. No migrations, packages or Git changes to history. Pending owner acceptance.
Synthetic Phase 05 probe missed both unlabeled employers, name with middle initial, bare GitHub link, institution, credentials, award and inline skills. Proposed EXT-010 through EXT-012 in the Phase 05 plan.

D053 approved. Implementing EXT-010 through EXT-012 with synthetic fixtures only.

EXT-010 and EXT-011 implemented. The first synthetic regression run passed. Extended the fixtures to check separate title and employer lines, grade extraction, long whitespace and links in the pre-attempt review. Owner authorized backend restart after tests.

D053 EXT-010 to EXT-012 complete locally. All eight Ubuntu suites, model and Vite build passed. Restarted the verified backend on 8016 with approval. Portal and proxied anonymous session returned HTTP 200. New uploads only. See Phase 05 notes for coverage and limitations. Owner acceptance pending.

Reopened D053 EXT-010/012 after reported missed names. Synthetic probes confirmed joined prefix and suffix initials fail. Both servers remain stopped. No change to approved requirements.

D053 EXT-010/012 joined-initial correction verified with synthetic PDF and owner review. wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test passed the model probe and eight suites. No live servers restarted, no existing application reprocessed. Pending acceptance.

Traced Hello, Google to the account fallback and first-word rendering. AUTH-005 proposed in specs/001-authentication/plan.md. No candidate data inspected.

AUTH-005 approved under D054. Owner approved restarting port 8016 after the tests pass.

D054 verified locally. Eight backend suites and spaCy, frontend build and synthetic browser tests passed. Approved restart of verified Ubuntu backend completed. Frontend HTTP 200 and Google initiation 303 with profile scope. No real user sign-in or bulk changes. Pending owner sign-in and acceptance.
