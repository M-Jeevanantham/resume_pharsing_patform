# Phase 04 tasks

| ID | Work | Dependencies | Requirement | Expected files | Acceptance | Status |
|---|---|---|---|---|---|---|
| VAL-001 | Implement PDF structure, encryption, text and complexity validation in a bounded worker | Phase 04 authorization | F04.1 | backend/app/modules/resume_validation/, check script | V1 | VERIFIED |
| VAL-002 | Reuse one in-memory PyMuPDF extraction result for layout evidence | VAL-001 | F04.1 | backend/app/modules/resume_validation/ | V1 | VERIFIED |
| VAL-003 | Implement deterministic resume classification using approved positive weights and strict >55 threshold, with no numeric penalties | VAL-002, D036 | F04.2-F04.3 | backend/app/modules/resume_validation/ | V2 | VERIFIED |
| VAL-004 | Integrate authorized processing status and safe error responses | VAL-001, existing Phase 03 receipt | F04.4-F04.5 | backend/app/main.py, backend/app/modules/files/, api contracts | V3 | VERIFIED |
| VAL-005 | Add disposal and worker-failure retry handling | VAL-001 and VAL-004 | F04.4-F04.5 | validation module, upload lifecycle | V3 | VERIFIED |
| VAL-004b | Add a focused Phase 04 UI status and actionable retry state | VAL-004 | F04.5 | frontend/src/features/resume/ | V3 | IMPLEMENTED |
| VAL-006 | Verify fixtures, existing checks and document evidence and gaps | VAL-001 to VAL-004b | F04 | backend/check_validation.py, implementation notes, project state | V1-V3 | VERIFIED |
