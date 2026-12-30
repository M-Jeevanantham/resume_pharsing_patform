# Decision log

All rows dated 2026-12-23, APPROVED by the project brief section 53. Context is the screening workflow in system-specification.md. Alternatives and rationale are engineering analysis. This baseline does not authorize later phases. Proposed settings are tracked separately in section 48 and the relevant requirement sections.

ID | Requirement | Decision | Problem | Alternative | Rationale | Consequence
---|---|---|---|---|---|---
D001|F00|Use Specification-Driven Development.|Unspecified code|Ad hoc development|Make changes traceable|Write specs first
D002|F00|Use React and TypeScript frontend.|Interface consistency|Untyped UI|Catch interface drift|Type-check builds
D003|F00|Use FastAPI and Python backend.|API validation|Separate services|Keep contracts close to Python processing|Validate at boundaries
D004|F02|Use SQLite database.|Local persistence|Managed database|Minimize infrastructure|Bound write contention
D005|F01|Use Google SSO exclusively.|Identity assurance|Passwords|Avoid password storage|Depend on Google availability
D006|F07|Support AI Engineering and DevOps Engineering.|Profile scope|Extra profiles|Keep evaluation focused|Maintain two configurations
D007|F06|Maintain backend technical skill dictionaries.|Vocabulary drift|Client lists|Centralize recognition|Version resources
D008|F07|Use Grouped Weighted Skill Coverage.|Unequal competencies|Keyword frequency|Bound group contribution|Validate coverage
D009|F07|Evaluate both recruitment profiles independently.|Cross-profile dilution|Averaged score|Preserve role fit|Store two evaluations
D010|F08|Eligibility requires strictly above 60% in either profile.|Boundary ambiguity|Inclusive threshold|Preserve strict policy|Compare before rounding
D011|F08|No mandatory skill restrictions.|Unfair exclusions|Individual gates|Allow equivalent strengths|Use weighted coverage
D012|F09|Use the same 20 predefined questions for both roles.|Comparability|Separate banks|Keep content consistent|Validate bank length
D013|F10|Randomize question order.|Order bias|Fixed sequence|Vary presentation|Persist order
D014|F10|Assessment duration is 15 minutes.|Time consistency|Client clock|Apply a common duration|Persist deadline
D015|F10|Automatically save answers.|Lost progress|Save on submit|Support recovery|Order durable writes
D016|F11|Use one cumulative violation counter.|Mixed incidents|Per-type allowances|Apply a shared limit|Deduplicate events
D017|F11|Display three warnings and automatically submit on the third violation.|Repeated incidents|Acknowledgement gate|Apply policy consistently|Submit immediately
D018|F12|Automatically submit when the timer expires.|Offline expiry|Browser timer|Close abandoned attempts|Recover deadlines
D019|F12|Assessment scores are visible only to administrators.|Result privacy|Candidate score page|Limit disclosure|Filter API responses
D020|F08|Rejected candidate personal information must not be retained.|Privacy exposure|Rejection records|Minimize retained data|Purge temporary artifacts
D021|F08|Retain aggregate rejection count.|Reporting|Individual history|Limit identifiability|Crash ambiguity remains
D022|F13|Accepted count requires completed assessment and durable result.|Incomplete attempts|Count eligibility|Include only finished results|Query distinct completions
D023|F13|Total Candidates equals Accepted Candidates plus Rejected Candidates.|Metric definition|Count sign-ins|Exclude pending work|Totals mix people and attempts
D024|F10|Candidates qualifying for both roles take only one assessment.|Duplicate attempts|One per profile|Avoid double burden|Share assessment
D025|F00|Maintain permanent project state and change documentation.|Session discontinuity|Chat memory|Preserve evidence|Update state and history
D026|F00|Develop incrementally with phase approval gates.|Scope drift|Automatic progression|Preserve review control|Stop between phases
D027|F01|Google SSO is the first functional implementation.|Feature ordering|Upload first|Establish identity boundary|Defer uploads
D028|F05|Do not use external AI APIs for resume intelligence.|Resume disclosure|Hosted inference|Keep processing local|Use local NLP
D029|F04|Do not introduce OCR.|Scanned documents|OCR pipeline|Limit processing scope|Explain unsupported scans
D030|F00|Use a modular monolith architecture.|Operational complexity|Microservices|Keep one deployment|Enforce module boundaries

## Foundation implementation record

D031 • 2026-12-23 • F00.2 • Implemented under delegated choice. The React UI needs declaration files for strict TypeScript checks. Compared local declarations with development-only @types/react and @types/react-dom. Chose the matching published types to check JSX and root rendering without maintaining local definitions. Two additional development packages are locked. The user authorized project-appropriate selection. Phase acceptance remains pending.

## D032 — Temporary session lifetime (superseded by D033)

2026-12-23 | F01 §15 | APPROVED by user. The lifetime was unresolved. Given 15, 30 and 60 minutes, the user selected 60 minutes for the application window. Use a fixed one-hour expiry from successful sign-in. Activity cannot extend it. This resolves the earlier proposal. No permanent session policy is implied.

## D033 — One-day temporary sessions

2026-12-23 | APPROVED by user | F01 §15. User chose a fixed 86,400 seconds after sign-in for convenience over the prior hour. This increases exposure on unattended devices. Retain logout, revocation and restart invalidation. Changes temporary cookie lifetime, session endpoint countdown, UI and checks only. No database migration or change to OAuth transaction or assessment timers.

## D034 — Phase 02 schema

2026-12-23 | APPROVED by user | F02 §38. Selected users plus singleton recruitment_statistics over users only or deferring all tables. Provides the permanent identity and aggregate foundation without early persistence of application data. Future features require further revisions. No automatic provisioning.

## D035 — Phase 03 admission limits

2026-12-23 | Approved by phase authorization in response to the proposed 5 MB and 10-page limits | F03. Enforce decimal MB and at most ten pages for local PDF intake. Carry forward Phase 02 acceptance. Keep the latest file per session. Count intentional replacement uploads and deduplicate operation IDs during the active session. Retain only aggregate counts after session loss. The size unit and replacement behavior are implementation choices.

## D036 — Resume classification threshold

- Date: 2026-12-23
- Context: Phase 04 resume validation and classification.
- Problem: The target specification leaves the classifier threshold and negative-evidence penalties pending.
- Alternatives: Approve another explicit score cutoff; use defined numeric penalties; or avoid negative numeric penalties and apply a strict positive-evidence threshold.
- Decision: APPROVED by user. Classify a resume only when the sum of approved positive evidence weights is strictly greater than 55/100. Apply no numeric negative-evidence penalties.
- Reasoning: Establishes a measurable cutoff without inventing deductions.
- Consequences: Scores of 55 or lower are not resume-like. Hidden-text and other PDF integrity checks remain governed by F04 validation requirements; do not infer additional penalties or rejection rules. No schema or dependency change.
- Related requirements: F04.2-F04.3 and functional-requirements.md §18.

## D037 — Phase 05 extraction confidence and handoff

- Date: 2026-12-23
- Context: Phase 05 resume information extraction.
- Problem: The target requires confidence and source evidence, while Phase 04 currently discards its parsed text/layout result.
- Alternatives: Numeric confidence/penalties; independent parsing per phase; or categorical field confidence and a shared in-memory snapshot.
- Decision: APPROVED by user. Use `high` for direct/unambiguous evidence, `medium` for a clear section/layout association, and `uncertain` for competing or contradictory evidence. Do not select an uncertain candidate value. Carry one private snapshot through Phase 04 validation and Phase 05 extraction from a single PDF open; keep it volatile and never expose it in candidate APIs.
- Reasoning: Preserves uncertainty and avoids duplicate PDF parsing while minimizing durable personal-data retention.
- Consequences: Extraction confidence is categorical, not a numeric score. Exact spaCy/model versions remain pending approval; compatibility may be checked, but no dependency changes are authorized until the exact pins are approved. No schema or migration change.
- Related requirements: F05 §19, F04 single-pass processing, D028.

## D038 — Phase 05 local NLP dependencies (superseded for Phase 05 by D039)

- Date: 2026-12-23
- Context: Phase 05 requires local named entity recognition and the architecture specifies spaCy with `en_core_web_sm`.
- Problem: The approved libraries were not pinned in the backend manifests; the runtime is Python 3.14 on Windows x64.
- Alternatives: Omit NER, use a custom regex-only implementation, or add a compatible local spaCy pipeline.
- Decision: APPROVED by user. Pin `spacy==3.8.21` and the official `en_core_web_sm==3.8.0` platform-independent wheel by its published SHA-256.
- Reasoning: spaCy 3.8.21 has a CPython 3.14 Windows x64 wheel and its binary dependency resolution dry-run succeeded. The official model declares compatibility with spaCy `>=3.8.0,<3.9.0`.
- Consequences: Add and lock the approved packages only; no external AI service. The official model asset download previously failed due a connection reset, so installation and runtime compatibility still require verification. The model and spaCy are MIT-licensed per the official release/package metadata.
- Related requirements: F05 §19, architecture §§5–6, D028.

## D039 — Phase 05 deterministic regex extraction

- Date: 2026-12-23
- Context: Phase 05 extraction is blocked because the D038-approved official model wheel is unreachable.
- Problem: Requiring a local NLP model prevents implementation despite the approved architecture already allowing regular expressions and PyMuPDF.
- Alternatives: Continue waiting for the model artifact; approve another verified model source; or use deterministic local regular expressions with PyMuPDF layout and section context.
- Decision: APPROVED by user after reviewing `specs/005-resume-extraction/change-impact.md`. For Phase 05 only, use bounded, deterministic regular expressions plus PyMuPDF layout/section context for all six extraction categories. Do not install or load spaCy or `en_core_web_sm` in Phase 05. D038 is superseded only for Phase 05. The Phase 06 skill-recognition design and project-wide library policy are unchanged.
- Reasoning: Removes the inaccessible artifact prerequisite while keeping processing local, deterministic, private, and within the existing technology policy.
- Consequences: Name and unlabelled-value coverage may be lower on irregular resumes. Preserve D037's confidence states; never fabricate a field or promote ambiguous evidence. Regex execution must be bounded and adversarial inputs tested. No database migration or API disclosure change. Regenerate the lock without Phase 05 NLP dependencies and verify the approved environment. Synthetic fixtures do not prove general-world accuracy.
- Related requirements: F05 §§19–20, architecture §§5–6, D028, D037, supersedes D038 for Phase 05 only.


## D040 — Manual role-based authentication alongside Google OAuth

**Status: Approved by user (2026-12-23).**

- Provide manual email/password registration and login in addition to Google OAuth.
- Public self-registration always creates a candidate.
- Administrators cannot self-assign the admin role or use public registration to create admin accounts.
- The first administrator is provisioned using `ADMIN_EMAIL` and `ADMIN_PASSWORD` from the backend environment.
- Passwords use salted scrypt hashes. Sessions remain HttpOnly-cookie based and use CSRF checks for state-changing application actions.
- Google OAuth creates a candidate account on first successful sign-in.
- Rejected applicants' temporary account records are deleted with their application data; only aggregate rejection counts remain.
- This decision supersedes the earlier Google-only sign-in requirement where they conflict.

## D041 — Initial matching weights and sample assessment

**Status: Approved by user (2026-12-23).**

- Use the proposed independent AI Engineering and DevOps competency profiles, each totaling 100 points.
- The original 60 threshold is superseded for CR-001 by D042.
- Use the supplied sample common assessment of exactly 20 multiple-choice questions.
- Award one mark per correct answer, maximum 20.
- The sample bank and weights are initial implementation values and must be domain-reviewed before real recruitment use.

## D042 — CR-001 threshold, rejection retention and dashboard

**Status: Approved by user (2026-12-23).**

- Eligibility is backend-authoritative and requires `AI score > 50 OR DevOps score > 50`; scores are not rounded before comparison.
- A separate `rejected_applications` record retains only candidate name, email, identified skills, independent match percentages, rejection reason and UTC rejection/expiry timestamps.
- Rejected records expire exactly 30 calendar days after rejection and are removed by startup and periodic cleanup.
- The aggregate rejection statistic is preserved after personal records are deleted.
- The administrator dashboard uses real database data and provides overview, candidate, rejection, assessment-result and proctoring-report views.
- Existing assessment generation, 900-second deadline, answer persistence, violation counting and three-violation submission behavior remain unchanged.

## D043 - Approved extraction amendment, 2026-12-24
User approved specs/005-resume-extraction/integration-impact.md. Preserve the downstream eligibility contract and 512-byte status response. Add a separate bounded 4 MiB private memory handoff to avoid reparsing outside the worker. No schema migration.

## D044 - Approved UI maintenance, 2026-12-24
User approved UI-01 through UI-04 in specs/015-shadcn-ui. Adapt shadcn/ui locally using existing dependencies to avoid additional runtime packages. No new API or schema. Acceptance pending.

## D045 - Flow corrections, 2026-12-25
User approved FLOW-01 through FLOW-05 in flow-review.md to restore existing requirements. Preserve D040 through D044, existing storage and dependencies. No unrelated phase approval or acceptance implied.

## D046 - Completion batches, 2026-12-25
User approved specs/completion-plan.md C01-C05 in order with one final acceptance review, a disposable-only migration test, incident history and private recovery tools. User approved compatible spaCy and RapidFuzz pins in the project environment, with a blank English tokenizer fallback if the trained model is unavailable. D039 still governs Phase 05. No deployment or live data operations authorized.

## D047 - Phase 06 local runtime, 2026-12-25
User requested continuation of the original plan with Windows protection enabled. Use the existing Ubuntu 26.04 WSL installation for D046 verification. The alternate loopback ports and isolated Linux storage are implementation choices because native development ports were occupied. Preserve default Windows operation, role checks, matching rules and the existing dependency lock. No production changes or migration.

## D048 - Private laptop operation
The user chose to keep Windows and Ubuntu instances running and personally register the additional Google callback. Keep deployment local. No client credential, cloud configuration or existing session changes. F14-02 performance work retains the F03 timed single-document process and original HTTP contract.

## D049 - 2026-12-27
The owner reconfirmed the requested admin redesign and three-rule change and directed implementation after the AD-01, EX-02 and QA-03 plan. Supersedes broader warning triggers. Preserve stored history, attempts, replay protection and automatic third-event submission.

## D050 - 2026-12-27
User explicitly approved CR-01 with both percentages. Allow only the eligible owner to see the selected extracted fields and AI and DevOps match percentages before the first assessment. Internal calculations, exam scores and keys remain private. No migration.

## D051 - Local startup
Owner approved DEV-01. Use start.cmd for the existing Ubuntu backend and Windows frontend. Preserve both manual commands and leave occupied ports alone.

## D052 - Request diagnostics
Owner approved LOG-01 through LOG-03. Use coded local logs, bounded rotation and a private WSL viewer. Preserve the ban on personal data and raw credentials. No HTTP log endpoint.

## D053 - Common resume formats
User approved EXT-010 through EXT-012 under Phase 05. Preserve D039 deterministic processing and D043/D050 integration. No new storage, eligibility rules, dependency or API changes.

## D054 - Account greeting
Owner approved AUTH-005 and the additional Google profile scope. Only a validated display name or given name may fill a missing or legacy Google Candidate name for that subject. No assessment, resume or manual account changes.
