# Phase 05 acceptance

- E1. Confirm Phase 05 requirements and the regenerated lock contain no spaCy or `en_core_web_sm` dependency; resolve/install the approved lock in the supported Python 3.14 environment, run `pip check`, and record the result.
- E2. Confirm one PDF open produces the shared Phase 04/05 in-memory snapshot; run synthetic PDFs with single-column and annotated multicolumn layouts and verify stable reading order, section labels, source page/bounds and field-state schema.
- E3. Compare all six categories against hand-annotated expected values. Include fresher, multiple employers/degrees, missing fields, partial dates, ambiguous overlaps, conflicting dates, links and repeated sections. Require no cross-employer/date association and no fabricated values.
- E4. Exercise anonymous, wrong-origin, wrong-CSRF, duplicate, replacement, logout, expiry, worker timeout/crash and restart paths. Confirm generic responses, retryable technical failures, no rejection increment and purge of session-owned extracted data.
- E5. Inspect logs, API responses and persistent database before/after. Confirm zero names, emails, phone numbers, source text, evidence bounds or confidence values are logged, returned to candidates, or persisted. No migration or permanent candidate rows.
- E6. Re-run `backend/check_validation.py`, `backend/check_upload.py`, `backend/check_auth.py`, dependency checks and frontend build. Document browser, OS-isolation and corpus-coverage gaps.
- E7. Exercise adversarial long/repeated text and regex near-matches. Confirm all matching remains inside the existing worker deadline and text/block/output bounds, with no partial success-shaped result on timeout or output overflow.

D053 adds an annotated common format PDF and direct fixtures for compact header fields, job separation, date ranges, academic institutions, repeated certificates, award titles and inline skills. Check permitted values in the D050 review. Earlier E1/E5 apply to the private Phase 05 handoff subject to D043, D046 and D050.

EXT-010 regression. Preserve R.K. Example and Example.K in the original form. Reject dotted credentials, standalone initials, domains and role headings. Keep conflicting names uncertain. Distinguish the account name from the PDF name in the candidate review test.
