# API proposal

Phase 01 contracts below cover authentication only. All routes below are relative to /api/v1. Specify field-level contracts before implementing each phase. Deny access by default. Require own active session for candidate writes, durable activation for assessments and provisioned admin identity for every admin read. Never serialize assessment keys or marks to candidates. D050 permits only the two pre-attempt role percentages.

## 39. API architecture

Use versioned REST APIs.

Base path:

```text
/api/v1
```

### Authentication APIs

```text
GET  /auth/google/login
GET  /auth/google/callback
GET  /auth/session
POST /auth/logout
```

### Resume APIs

```text
POST /resumes/upload
GET  /resumes/processing-status
```

### Assessment APIs

```text
GET  /assessments/instructions
POST /assessments/start
GET  /assessments/current
PUT  /assessments/answers/{question_id}
POST /assessments/violations
POST /assessments/submit
GET  /assessments/submission-status
```

### Administrator APIs

```text
GET /admin/dashboard/statistics
GET /admin/candidates
GET /admin/candidates/{candidate_id}
GET /admin/candidates/{candidate_id}/resume
GET /admin/candidates/{candidate_id}/matching
GET /admin/candidates/{candidate_id}/assessment
GET /admin/candidates/{candidate_id}/violations
```

These are proposed API contracts.

For each API define:

- HTTP method.
- Request schema.
- Response schema.
- Authentication.
- Authorization.
- Validation.
- Status codes.
- Error codes.
- Privacy restrictions.
- Idempotency requirements.
- Failure scenarios.

Do not expose internal stack traces or sensitive information.

---


## F01 browser contracts

Use one public origin (local http://127.0.0.1:5173). Vite proxies /api to loopback backend port 8000. The separate WSL development instance uses http://localhost:5176 and loopback backend port 8016. Each instance accepts only its own configured origin for protected writes. No cross-origin access. No caching or referrers. All secrets stay on the server. Use opaque HttpOnly SameSite=Lax cookies with Secure on HTTPS. Tokens and raw provider errors never appear in UI responses.

- GET /auth/google/login — public, no parameters. Starts a fresh five-minute transaction and redirects (303) to Google with state, nonce and S256 PKCE. Unavailable configuration redirects to /?auth=setup. Capacity failure returns to /?auth=busy.
- GET /auth/google/callback — require single state plus code or provider error and matching browser transaction. One use only. Verify Google identity before rotating the session. Redirect 303 to / or /?auth=cancelled, invalid, failed or busy. No identity on error.
- GET /auth/session — read-only, 200 JSON with authenticated boolean. An active cookie adds csrf and remainingSeconds. No identifying fields. Invalid or expired cookies give the anonymous response.
- POST /auth/logout — no body. Require exact Origin and X-CSRF-Token for a live session. Return 403 with detail forbidden on mismatch. Otherwise revoke server state and clear cookies, returning 204 even when already logged out. No other methods or internal role inputs.
D033 sets the session cookie Max-Age and initial remainingSeconds to 86,400. Session reads never extend expiry.

## Phase 03 upload contract

POST /api/v1/resumes/upload accepts a raw application/pdf body, session cookie, matching Origin, X-CSRF-Token and UUID Idempotency-Key. A 200 receipt contains {"status":"received"} after durable counting. Reuse the operation ID on retry. Errors include 400 invalid ID, 401 expired session, 403 authorization, 413 size, 415 format, 422 invalid document, 429 capacity and 503 temporary failure. GET /api/v1/resumes/processing-status returns ready or received for the current session. File paths and original names stay out of responses.

## Phase 04 validation contract

POST /api/v1/resumes/validate requires the current authenticated session, exact configured Origin and matching X-CSRF-Token. It validates and classifies only the private upload owned by that session. A successful response is one of {"status":"resume"} or {"status":"not_resume"}. A technical processing failure returns 503 {"detail":"Validation unavailable. Please retry."}. No file path, document text, identity, evidence list, classification score or internal confidence is returned. Repeated validation of the same current upload is safe and does not change upload or rejection counters. Validation is in-memory only; logout, session expiration, abandonment or upload replacement removes its state.

The current upload receipt remains available only for a resume-like result. Invalid and non-resume PDFs are removed and require a new upload; they do not increment rejection statistics. GET /api/v1/resumes/processing-status returns ready, received or validated for the current session.

## Phase 05 extraction contract

POST `/api/v1/resumes/extract` requires the current authenticated session, exact configured Origin and matching X-CSRF-Token. It operates only on that session's current upload. One bounded worker open performs Phase 04 validation/classification and Phase 05 extraction using the same in-memory text/layout snapshot.

D043 governs the integrated flow. Validation creates the private snapshot. The generic status remains `validated`. A worker or channel failure returns 503 during validation and leaves the upload retryable. No validation failure is a recruitment decision.

The downstream candidate-only extraction route consumes the cached result and performs the existing D042 eligibility writes. It returns `eligible` with roles and a message or `not_eligible` with generic messages. Busy operations return 429. Missing or consumed uploads require a fresh status check. A rejection ends the session. No extraction response contains source text, confidence, bounds, scores or keys.

## Implemented local MVP contracts (D040–D041)

### Authentication
- `POST /api/v1/auth/register` — candidate-only manual registration; accepts name, email and password. Admin role input is rejected.
- `POST /api/v1/auth/login` — manual login for provisioned candidate or administrator accounts.
- `GET /api/v1/auth/me` — returns the authenticated role, display name, CSRF token and session lifetime.
- Existing `GET /api/v1/auth/google/login` and callback remain available for Google candidate sign-in.
- Existing `POST /api/v1/auth/logout` revokes the current in-memory session.

### Candidate
- `POST /api/v1/resumes/extract` — performs extraction, skill normalization and matching after successful PDF validation. Returns only eligibility status and eligible role names.
- `GET /api/v1/candidate/summary` — returns application and assessment status. Only eligible owners with no attempt receive review containing name, email, phone, links, education, experience, certifications, achievements, skills and matches by role (D050).
- `POST /api/v1/assessments/start` — creates or returns the single common assessment.
- `GET /api/v1/assessments/current` — returns questions/options and current saved answers, never answer keys.
- `PUT /api/v1/assessments/answers` — saves one answer.
- `POST /api/v1/assessments/violations` — records supported violation categories.
- `POST /api/v1/assessments/submit` — idempotently submits the active assessment.

### Administrator
- `GET /api/v1/admin/dashboard` — aggregate statistics and accepted candidate list.
- `GET /api/v1/admin/candidates/{candidate_id}/resume` — returns the accepted candidate PDF; requires admin role.
- `GET /api/v1/admin/candidates` — searchable, sortable, paginated accepted candidate list.
- `GET /api/v1/admin/candidates/{candidate_id}/detail` — accepted candidate and assessment detail.
- `GET /api/v1/admin/rejected-candidates` — searchable, paginated limited rejected records.
- `GET /api/v1/admin/rejected-candidates/{record_id}` — one limited rejected record.
- `GET /api/v1/admin/assessment-results` — paginated submitted assessment results.
- `GET /api/v1/admin/proctoring-reports` — aggregate violation and submission-reason report.

All candidate/admin routes require an authenticated account and enforce role checks. State-changing candidate assessment actions require exact configured Origin and CSRF token.

## D045 flow corrections

Resume routes require candidate sessions. A 422 during matching requests clearer evidence and does not create a rejection. Start and current return remainingSeconds and revision on active attempts. Send the latest revision with each answer. An omitted revision means 0 for initial compatibility. A stale write returns 409 unless replaying the last saved choice. Refresh current state on conflict. The candidate answers map contains only question choices. New clients send event_id as a UUID for incident deduplication. Submitted attempts return completion status without questions or scores. Server expiry runs on startup and periodically. The protected overview includes role_breakdown, and statistics.accepted counts only candidates with completed durable results. Rejected counts use the cumulative statistic.

## D046

The assessment client sends X-Assessment-Tab on start, current, saves, reports and submission. A competing session or tab receives 423 during the 30-second lease. Current refreshes the lease. The submitted administrator-only detail contains review and incidents. Candidate answer maps are allowlisted to assigned IDs. Administrator overview adds aggregate operations metrics. Authentication and resume routes may return 429 with Retry-After. Invalid request bodies return a generic 422.

D049 restricts event kinds to context_menu, tab_switch, copy_attempt and paste. Invalid kinds return 422. All share one count. The submitted current-attempt response includes violations to recover the final warning.

D052 adds a server-generated X-Request-ID response header on HTTP responses for local diagnostics. A supplied request ID is ignored. No public log route.

D054. Google sign-in requests openid email profile. The existing /auth/me name field may be empty if unavailable. Show Welcome for an empty or legacy Google Candidate name. The greeting never needs the resume review.
