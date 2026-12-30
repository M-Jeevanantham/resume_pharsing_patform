# Phase 04 acceptance

- V1. Generate disposable text PDFs containing 1 and 10 valid pages, an 11-page PDF, an image-only PDF, a corrupted PDF, an encrypted PDF, and hidden or unrelated text fixtures. Confirm signature, structure, encryption, text and complexity checks distinguish the expected outcomes. No recruitment rejection count changes.
- V2. Exercise resume fixtures with work experience, fresher/education-only resumes, projects and skills, plus unrelated documents and empty or keyword-repeated templates. Confirm only the approved positive weights contribute to the score, 55/100 is not resume-like and 56/100 is resume-like, and no numeric negative penalties are applied. Confirm freshers are not rejected solely for missing work experience and processing uncertainty is retryable.
- V3. Exercise timeout, worker crash, output limit, cleanup failure and duplicate processing operations. Confirm bounded retries or safe failure responses, private file cleanup, no private paths or document text in logs, and no duplicate rejection increment.
- V4. Re-run Phase 03 upload checks, authentication checks and the frontend build. Document interactive browser gaps and OS-level isolation limits.
- V5. Confirm no extraction, skill, matching, eligibility, candidate, assessment or answer-key implementation was introduced and no database migration was added.
