# Quality requirements — F14 applies across phases

## 40. Security requirements

Address:

- OAuth callback attacks.
- Session fixation.
- Token theft.
- Token replay.
- CSRF.
- XSS.
- SQL injection.
- Broken access control.
- Insecure direct object references.
- Malicious PDF uploads.
- Path traversal.
- Resource exhaustion.
- Upload flooding.
- Unauthorized resume access.
- Administrator account compromise.
- Sensitive information leakage.

Implement appropriate:

- Authentication validation.
- Authorization.
- Input validation.
- Output encoding.
- Secure cookies.
- HTTPS configuration.
- CSRF protection.
- Rate limiting.
- Private file access.
- Resource limits.
- Secret management.
- Dependency review.
- Security event logging.

Use environment variables for secrets.

Maintain .env.example without real credentials.

Never request the user to commit secrets.

Never print secrets in terminal output or logs.

---


## 41. Privacy and fairness requirements

Use technical competencies for eligibility decisions.

Do not use the following as matching criteria:

- Candidate name.
- Gender.
- Age.
- Religion.
- Race.
- Ethnicity.
- Photograph.
- Irrelevant location information.
- Other protected or irrelevant personal characteristics.

Do not reject candidates because optional resume fields are missing.

Do not equate resume keyword claims with verified professional expertise.

Provide appropriate candidate privacy notices.

Accepted candidate retention, deletion requests, backup retention, and legal obligations must be specified before production.

Do not store personal information unnecessarily.

---


## 42. Performance requirements

Optimize the application without unnecessary architectural complexity.

Use:

- Bounded processing queues.
- Bounded worker pools.
- AsyncIO for suitable I/O operations.
- Multiprocessing for CPU-intensive document processing.
- Preloaded spaCy models in workers when used by a later approved phase; Phase 05 uses deterministic regular expressions and PyMuPDF layout context (D039).
- Cached immutable dictionaries.
- Cached recruitment profile configurations.
- Precompiled regular expressions.
- Efficient set-based matching.
- Controlled fuzzy matching.
- Reused PDF extraction results.
- Indexed database queries.
- Short database transactions.

Proposed performance targets:

| Operation | Target |
|---|---:|
| Initial file checks | 100 ms |
| Resume classification | 200 ms |
| Skill normalization | 50 ms |
| Profile matching | 100 ms |
| Standard resume processing | 2 seconds |
| Complex resume processing | 5 seconds |
| Processing timeout | 10 seconds |

These are proposed targets, not measured performance results.

Define hardware, concurrency, document characteristics, and measurement methodology before evaluating performance.

Do not claim optimization success without measurements.

---


## 43. Reliability and recovery

Handle:

- Backend restart.
- Processing worker crash.
- Processing timeout.
- SQLite lock contention.
- Failed database transaction.
- Failed filesystem operation.
- Orphan resume files.
- Incomplete candidate activation.
- Duplicate upload requests.
- Duplicate submission requests.
- Network disconnection.
- Assessment expiration while offline.
- Assessment evaluation failure.
- Temporary session expiration.
- Cleanup failure.
- Configuration corruption.

Create recovery procedures.

Ensure accepted candidate data and original resumes remain consistent.

Use protected SQLite backups and coordinated resume file backups.

Define backup frequency, recovery time objective, and recovery point objective before production.

Do not claim high availability with a single application instance.

---


## 44. Observability requirements

Implement structured, coded events.

Examples:

- AUTH_STARTED
- AUTH_SUCCEEDED
- AUTH_FAILED
- UPLOAD_RECEIVED
- UPLOAD_REJECTED
- PDF_VALIDATION_FAILED
- RESUME_PROCESSING_STARTED
- RESUME_PROCESSING_COMPLETED
- RESUME_PROCESSING_FAILED
- ELIGIBILITY_CONFIRMED
- REJECTION_COUNTER_UPDATED
- TEMPORARY_DATA_CLEANED
- ASSESSMENT_STARTED
- ANSWER_SAVED
- VIOLATION_RECORDED
- ASSESSMENT_SUBMITTED
- ASSESSMENT_AUTO_SUBMITTED
- ASSESSMENT_EVALUATED
- ASSESSMENT_COMPLETED
- RECOVERY_STARTED
- RECOVERY_COMPLETED

Track:

- Processing durations.
- Aggregate failures.
- Queue utilization.
- Worker utilization.
- Database lock contention.
- Authentication failures.
- Cleanup failures.
- Assessment submission failures.
- Recovery outcomes.

Never log:

- Candidate names.
- Candidate emails.
- Phone numbers.
- Raw resume text.
- Authentication tokens.
- Google credentials.
- Rejected candidate identifiers.
- Sensitive assessment answer data.

---
