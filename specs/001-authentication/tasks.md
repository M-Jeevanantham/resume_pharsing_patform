# Phase 01 accepted • browser logout and keyboard verification outstanding

ID | Work | Depends on | Requirement | Expected files | Check | Status
---|---|---|---|---|---|---
AUTH-001 | Finalize config and route contracts | Foundation acceptance | F01 | backend/app/core/config.py, specs/api-contracts.md | B1 | IMPLEMENTED
AUTH-002 | Initiate and validate Google flow | AUTH-001 | F01 | backend/app/modules/auth/google.py | B2 | IMPLEMENTED
AUTH-003 | Temporary sessions, authorization and logout | AUTH-002, lifetime approval | F01 | backend/app/modules/auth/sessions.py | B3 | IMPLEMENTED
AUTH-004 | Wire routes and login view | AUTH-003 | F01 | backend/app/main.py, frontend/src/features/auth/ | B4 | IMPLEMENTED


AUTH-005 | Correct missing Google names and completed-page greeting | AUTH-002, D054 | Existing profile and synthetic returning-account tests | No migration
