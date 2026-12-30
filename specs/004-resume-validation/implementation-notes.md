# Phase 04 implementation notes

Implemented the authorized Phase 04 validation flow. D036 records the user's strict >55/100 classifier threshold and no numeric negative-evidence penalties.

- Revalidates the PDF signature, structure, encryption, page count, text availability/readability and hidden text in a timed subprocess.
- Extracts PyMuPDF text blocks once and reuses span text, font size, color and bounding boxes, page dimensions and image counts for validation and classification.
- Applies only the approved positive evidence weights; experience is optional. No score or evidence is exposed through the candidate API.
- Added authenticated, origin- and CSRF-checked validation. Non-resume and invalid PDFs are discarded without changing rejection counts; worker failures return retryable errors and retain the uploaded file.
- Added frontend validation status and retry behavior. No new dependency or migration.

Verification:

- `backend\.venv\Scripts\python.exe backend\check_validation.py` passed generated fixtures for fresher resume, 55/56 threshold boundary, illustrative image plus text, image-only scan, 10/11 pages, encrypted, corrupt and hidden-text PDFs; authenticated API, anonymous/origin/CSRF denial, repeat validation, cleanup retry after simulated filesystem error and retry after simulated timeout; worker failure and output-size bounds.
- `backend\.venv\Scripts\python.exe backend\check_upload.py` passed.
- `backend\.venv\Scripts\python.exe backend\check_auth.py` passed offline identity, callback, authorization, logout and expiry checks.
- `backend\.venv\Scripts\python.exe -m pip check` passed.
- `npm.cmd --prefix frontend run build` passed TypeScript and Vite production build.

Known gaps: no interactive browser verification; the Windows worker has no OS-enforced CPU or memory quota and is not a complete sandbox (KI-006). Cleanup was tested with a simulated filesystem error, not a real permission-denial environment. Production deployment behavior was not exercised. Keep local-only pending platform-specific isolation review.

The user accepted Phase 04 and authorized moving to Phase 05 planning on 2026-12-23. The text/layout snapshot is not retained after classification. Phase 05 must address this handoff without silently extracting the PDF twice.
