# Phase 05 tasks

| ID | Work | Dependencies | Requirement | Expected files | Acceptance | Status |
|---|---|---|---|---|---|---|
| EXT-001 | Remove Phase 05 NLP pins and regenerate/verify the dependency lock | D039 | F05, architecture dependency policy | backend/requirements.txt, backend/requirements.lock | E1 | VERIFIED (local) |
| EXT-002 | Implement typed field states, confidence and source-evidence model | D037, D039 | F05 rules | backend/app/modules/extraction/ | E2 | IMPLEMENTED |
| EXT-003 | Carry a single private document snapshot through Phase 04 validation and Phase 05 extraction, then reconstruct layout and segment sections | EXT-002 | F04/F05 single-pass requirement | backend/app/modules/resume_validation/, backend/app/modules/extraction/ | E2 | IMPLEMENTED |
| EXT-004 | Extract personal information and contact details with deterministic patterns | EXT-003 | F05 categories 1 | extraction module | E3 | IMPLEMENTED |
| EXT-005 | Extract work experience and associate dates/responsibilities | EXT-003 | F05 category 2 | extraction module | E3 | IMPLEMENTED |
| EXT-006 | Extract education, certifications and achievements | EXT-003 | F05 categories 3, 5, 6 | extraction module | E3 | IMPLEMENTED |
| EXT-007 | Extract raw technical skill mentions with source evidence only | EXT-003 | F05 category 4; F06 handoff | E3 | IMPLEMENTED |
| EXT-008 | Integrate private session state, extraction endpoint, retry and cleanup | EXT-002–007 | F05 privacy and recovery | backend/app/modules/files/, backend/app/main.py, frontend resume UI, API contract | E4 | IMPLEMENTED |
| EXT-009 | Verify annotated fixtures, privacy, recovery, regex bounds and regressions | EXT-001–008 | F05 | backend/check_extraction.py, implementation notes, project state | E1–E5 | LOCAL CHECKS - see D046 review |

EXT-010 compact contacts, headings and skills. EXT-011 job, education and credential grouping after EXT-010. EXT-012 synthetic verification after EXT-011. All three locally verified under D053. Owner acceptance pending.

D053 follow-up on EXT-010 and EXT-012 covers compact prefix and suffix initials, including a standalone resume heading. No role matching, validation threshold or review contract changes.
