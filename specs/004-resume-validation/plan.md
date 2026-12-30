# F04 plan

1. Confirm the Phase 03 implementation and acceptance evidence. Carry the existing 5 MB and ten-page limits into validation.
2. Add a validation result type and a bounded PyMuPDF processing entry point. Reuse the existing private upload file rather than exposing it through the API.
3. Extract text blocks, words, bounding boxes, page dimensions, fonts and image information in the approved worker once, then reuse a structured processing result inside the resume-validation module.
4. Define deterministic positive evidence using the approved weights in functional-requirements.md §18. Classify only when the sum is strictly greater than 55/100; apply no numeric negative-evidence penalties.
5. Add an authenticated, CSRF-protected POST /api/v1/resumes/validate operation for the current session's received file. Return only a generic outcome; never return score, evidence, personal data or file paths. Keep validation state in memory and do not persist candidate identity or extraction data.
6. Enforce cleanup on invalid, non-resume, abandoned and worker-failure paths. Keep aggregate statistics unchanged for technical and document failures.
7. Run disposable fixtures for text PDFs with and without work experience, photographs or graphical elements, scans, corruption, encryption, hidden text and unrelated content. Include strict threshold boundary checks for scores of 55 and 56.
8. Verify the existing Phase 03 upload checks, authentication checks and frontend build after code changes.

Recovery:

- Bound retries and terminate stuck workers.
- Replace failed workers and preserve an actionable retry response.
- Avoid recruiting rejection counts for technical failures.
- Record only coded failures and aggregate operational diagnostics.

Document operating-system-specific isolation limits. Multiprocessing is resource containment, not a complete security sandbox.
