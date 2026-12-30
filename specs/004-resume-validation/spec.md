# F04 - Resume validation and classification

As an authenticated candidate, I need an uploaded PDF to be checked safely before resume intelligence continues.

- F04.1 Validate the stored PDF again at processing time: PDF signature, structure, encryption, page count, text availability, text readability, and processing complexity. Reject unsupported, corrupted, encrypted, hidden-text, and image-only documents with actionable errors.
- F04.2 Determine whether the document is resume-like using document structure, identity and contact indicators, education, work experience, technical skills, projects, summary, certifications and achievements. Do not require work experience or every optional section.
- F04.3 Classify using the approved positive evidence weights in functional-requirements.md §18. The score is the sum of supported positive signals, with no numeric negative-evidence penalties. A document is resume-like only when its score is strictly greater than 55/100. Suspicious signals must not silently subtract points or create a recruitment rejection.
- F04.4 Preserve the uploaded PDF only while validation and later approved processing remain active. Purge the temporary file and private extraction data after rejection or abandonment.
- F04.5 Never classify a technical processing failure as a recruitment rejection. Return retryable processing or retry-after states.

Out of scope:

- OCR and image-only text recognition.
- Resume information extraction and layout reconstruction.
- Skill recognition or normalization.
- Recruitment profile matching.
- Eligibility, candidate activation, or permanent resume persistence.
- Database schema changes and any API surface beyond the Phase 04 validation contract.

Dependencies: F01 authenticated sessions, F03 private upload receipt, F02 private SQLite foundation, Phase 03 acceptance and an approved PyMuPDF version.

Security and privacy:

- Treat PDF content as untrusted.
- Process in a subprocess with a ten-second wall-clock deadline, a 1,000,000-character extraction limit, a 20,000-block limit and a 512-byte worker response limit.
- The current Windows implementation does not enforce OS-level CPU or memory quotas and is not a complete sandbox. Keep local-only until platform-specific process isolation is approved and verified.
- Do not execute embedded scripts or links, open attachments, or permit unnecessary network access.
- Do not log PDF paths, identities, extracted text, or document content.
- Distinguish corrupt, encrypted, scan-only, hidden-text, non-resume and technical-failure outcomes.

Decision D036 approves the strict >55/100 threshold and no numeric negative-evidence penalties. Suspicious-signal handling is limited to validation failures already defined by requirements (for example, hidden text); do not infer additional penalties or rejection rules.
