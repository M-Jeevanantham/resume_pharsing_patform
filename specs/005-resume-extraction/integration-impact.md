# Phase 05 integration review, 2026-12-24

The integrated MVP uses /resumes/extract for eligibility and database writes. Its second PDF open in fullstack.py bypasses the validation worker deadline. F05 requires volatile extraction, generic state and one PDF open across validation and extraction. Replacing this route outright would break upload, eligibility and the end-to-end check.

Approved under D043 on 2026-12-24

1. Keep the existing candidate eligibility response and route as the downstream operation. Validation should generate the private snapshot in its worker. Only the downstream operation may perform the existing D042 writes. Never persist field evidence, source text snapshots or confidence. Expiry, replacement and logout must discard the snapshot.
2. Keep the 512-byte validation status limit. Permit a separate private in-memory channel up to 4 MiB per worker for structured extraction and skill input. Reject overflow or malformed output with retryable 503 before any eligibility write. Four parallel workers could add 16 MiB of raw buffers plus decoding overhead.
3. No migration or new packages. Restart drops volatile uploads. Rollback requires reverting the worker and its consumer together. Verify single-open, privacy, retry, stale-session and both D042 outcomes before acceptance.

