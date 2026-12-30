# F05 plan

1. Apply D039: remove the Phase 05 spaCy/model pins and regenerate the lock from the approved remaining requirements. Verify dependency consistency under the supported Python 3.14 environment.
2. Update the Phase 04 worker pipeline so validation/classification and extraction use one in-memory document snapshot created from a single PDF open. The current Phase 04 result discards its text/layout data, so this is a required implementation handoff, not an existing capability.
3. Add a private extraction module that consumes that snapshot. Reconstruct reading order and columns using PyMuPDF block/span bounding boxes, then segment sections before applying deterministic parsers.
4. Use bounded, precompiled regular expressions and explicit section/layout rules for all six categories. Use no NER model, spaCy pipeline or external service in Phase 05. Preserve source evidence and conservatively mark ambiguous associations uncertain.
5. Return a typed temporary extraction result with field status, confidence and source evidence. Keep raw technical skill mentions separate from Phase 06 normalization and context classification.
6. Store the result only in the existing volatile session-owned upload/processing state. Invalidate it on replacement, logout, session expiry, abandonment or restart.
7. Add an authenticated, exact-origin and CSRF-protected POST `/api/v1/resumes/extract`. This operation performs Phase 04 validation and Phase 05 extraction in one worker pass. Return only a generic state. Extend the existing processing-status contract without exposing extracted data. Keep the legacy validation operation safe and idempotent by routing it through the same one-pass operation.
8. Update candidate UI with generic processing, retry and clearer-document states. Do not display extracted personal information.
9. Verify with synthetic annotated fixtures for all categories, multicolumn layouts, missing and ambiguous fields, date precision, regex stress inputs, concurrency, retry, cleanup and privacy. Re-run Phase 04/upload/auth checks and frontend build.

## Recovery and limits

- Keep extraction idempotent for one validated upload; return its existing generic state on duplicate requests.
- On worker timeout/crash or parser error, discard partial results, retain the uploaded file for retry and return a generic retryable error.
- Do not claim measured accuracy or proposed latency targets without a representative corpus, documented hardware and concurrency.
- No database migration. Any later permanent retention is deferred to the separately approved eligibility/privacy phase.

## EXT-010 to EXT-012 - Common resume formats
Candidates need correctly grouped details from ordinary English text resumes without requiring a label on every line. Preserve D039, D043 and D050. Limit new inference to unambiguous section and pattern evidence. Avoid confusing job titles with names, dates with phone numbers, or uncertain text with a confirmed field. Preserve precision and ambiguity. Keep existing privacy, retry and size controls, with no API, dependency, scoring or schema changes.

1. EXT-010 improve contact recognition, initialed names, profile links, heading variants and inline skill lists.
2. EXT-011 after EXT-010 support explicit role/employer patterns, ranges, current positions, academic institutions, multiple credentials and award entries. Keep records separate. Preserve source lines.
3. EXT-012 test generated PDFs and direct fixtures. Require two distinct jobs, correct dates, an academic institution, separate credentials, true missing states, no false phones from date ranges, correct skills and existing regressions. Report limitations and restore previous parser source if rollback is needed. No live document processing or historical reprocessing.

## D053 correction for EXT-010 and EXT-012
The owner reported missing names with joined initials. Reproduced both R.K. Example and Example.K returning not_present. Accept compact initials in the first personal header, including after a standalone resume banner, preserving source punctuation. Require a full name component and avoid degree, role, URL and email false positives. Verify direct positives, negatives, a generated PDF and the existing D050 owner-only review. No reprocessing of stored applications or new approval scope.
