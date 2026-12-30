# F05 - Resume information extraction

## Objective and user stories

- As an authenticated candidate, I need a readable, validated resume processed without fabricating details or exposing its contents.
- As the local matching pipeline, I need structured, source-supported extraction data available temporarily for later approved skill recognition and profile matching.

## Scope

Extract these six categories from a Phase 04 validated text PDF:

1. Personal information: full name, email, phone, location, LinkedIn, GitHub and portfolio URLs.
2. Work experience: company, designation, employment type, start/end date, current status, duration, responsibilities and technologies.
3. Education: degree, specialization, institution, start/graduation dates, CGPA, percentage and completion status.
4. Technical skill evidence: original mention, source section, supporting text/bounds, extraction confidence and context. Skill normalization, canonical category and confirmed/negated/interest classification belong to Phase 06.
5. Certifications: name, issuer, issue/expiration dates, credential ID and URL.
6. Achievements and awards: title, award, issuer, date and description.

Recognize project sections only as temporary supporting context for technical skill evidence; full project management is out of scope.

Use layout-aware reading order, multi-column reconstruction, section segmentation, Unicode normalization, bounded deterministic regular expressions, date normalization, bounding-box associations and cross-field validation. Use no named-entity model or other NLP package in Phase 05 (D039). The current Phase 04 implementation does not retain its parsed text/layout snapshot. Update the processing path so Phase 04 validation/classification and Phase 05 extraction consume one in-memory document snapshot from a single PDF open; do not silently re-extract the PDF in a second pass.

## Rules

- Never invent missing values. Use an explicit not-present state or an empty collection.
- Keep successfully extracted, not-present, uncertain and processing-failed states distinct.
- D037 approves this categorical confidence model: `high` requires direct evidence or an unambiguous labeled value; `medium` requires one clear layout/section association; `uncertain` applies to competing or contradictory candidates. Do not select an uncertain candidate value.
- D039 approves deterministic regex and PyMuPDF layout/section context only for Phase 05. Irregular or unlabeled values may be missed; do not compensate by guessing.
- Preserve original date evidence and precision. Do not fill missing month/day values.
- Never assert extracted claims are independently verified facts.
- A technical failure or extraction uncertainty is retryable and never a recruitment rejection.
- No spaCy package or language model is required by Phase 05; verify the regenerated lock and installed dependency consistency.
- No extraction result is written to SQLite, permanent storage, logs or candidate-facing API responses in Phase 05. Keep results in volatile per-session memory for the later approved processing phases, then purge on session expiry, logout, abandonment, replacement, failure or process restart.
- Only a generic extraction state may be returned to the candidate. Personal information, source evidence and confidence are private server-side data.
- Do not implement OCR, skill normalization, profile matching, eligibility, permanent candidate persistence or assessment behavior.

## Dependencies and approved decisions

- Requires accepted Phase 04 output and D036.
- D037 approves the one-pass processing handoff, which extends the Phase 04 worker internally during Phase 05. Keep the snapshot volatile and private; do not add an API response field or durable copy.
- D039 supersedes D038 for Phase 05: do not include or load spaCy or `en_core_web_sm` for this phase. The project-wide library list and Phase 06 skill-recognition requirement remain unchanged.
- Keep the approved D037 confidence model above.
- Keep date parsing local and deterministic; do not add an unapproved hosted API or new dependency.
- Do not add database tables or migrations; the Phase 02 schema authorizes only `users` and singleton `recruitment_statistics`.

## Security, privacy and failure scenarios

- Treat extracted values and text evidence as personal data. Keep them out of HTTP payloads, logs, exceptions, metrics and persistent stores.
- Run CPU-intensive parsing in the existing bounded worker pattern without authentication-session access. Apply the Phase 04 text, output and deadline limits; do not claim OS isolation not present on Windows.
- Return structured private extraction data from the worker only to the application process over a bounded in-memory channel. Never log worker stdout/stderr or extracted values.
- On ambiguous reading order, cross-column association, conflicting dates, parser crash, timeout or unavailable worker, return a safe retryable result and do not create partial success-shaped data.
- On missing optional fields, return not-present rather than an error.
- On inadequate or uncertain extraction, preserve the distinction and request a clearer document only when retry cannot resolve it; do not reject.
- Precompile reviewable regex patterns, avoid nested ambiguous quantifiers, and keep matching bounded by the worker's existing wall-clock, text, block, record-count and output limits.

## Proposed API contract

- `POST /api/v1/resumes/extract` has no body and requires the current authenticated session, exact configured Origin and matching CSRF token. It operates only on the current session's upload and performs Phase 04 validation/classification plus Phase 05 extraction from one shared worker snapshot.
- Return `200 {"status":"complete"}` when processing finishes, including when individual fields are not-present or uncertain. This status means processing completed, not that all fields were found.
- Return safe `4xx` errors for an invalid, encrypted, scan-only or non-resume document; return `503 {"detail":"Extraction unavailable. Please retry."}` for worker/model failures.
- Return no extracted values, confidence, source text, evidence bounds, model details, score or file path. Repeated requests for the same current upload are idempotent.
- Extend `GET /api/v1/resumes/processing-status` with `extracted`; this state contains no personal information.

## Measurable acceptance

- A synthetic annotated multicolumn fixture has exact expected values and source page/section/bounds across all six categories; no date or responsibility is associated with the wrong employer or education record.
- Missing values remain not-present; ambiguous values remain uncertain and are not emitted as confirmed values.
- Partial dates preserve their source precision; missing components are never fabricated.
- All candidate-facing responses contain only generic state and never contain extracted personal information, source text, bounding boxes, or confidence.
- No user, statistics, extraction or resume database rows are added or changed; session loss and file replacement clear temporary extraction state.
- A processing failure remains retryable and changes no recruitment counters.

D043 supersedes conflicting integration details above. See integration-impact.md. The private extraction step runs during validation. Processing status stays validated for client compatibility. The existing /extract endpoint consumes the snapshot for the downstream eligibility decision and D042 writes.

D053 clarifies EXT-010 through EXT-012 for common English resume formats. Preserve original evidence and mark inferred compact values medium. D050 allows selected values in the owner-only pre-attempt review downstream of extraction.
