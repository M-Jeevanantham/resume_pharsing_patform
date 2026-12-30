# Phase 05 implementation notes

Phase 05 implementation is authorized. D039 supersedes D038 for this phase only: use deterministic regular expressions with PyMuPDF layout/section context and do not install or load spaCy or `en_core_web_sm`. The requirements and lock still contain the historical D038 pins until EXT-001 completes.

- Phase 04 was accepted by the user on 2026-12-23.
- D037 approves categorical field confidence and a one-pass private in-memory snapshot shared by validation and extraction.
- Historical approved pins under D038: `spacy==3.8.21` and official `en_core_web_sm==3.8.0` wheel. D039 supersedes them for Phase 05; preserve the decision history but remove these Phase 05 requirements.
- `pip install -r backend\requirements.txt` failed after repeated connection resets to the official GitHub release asset. `pip show` confirms neither spaCy nor the model is installed, and `pip check` reports no broken installed requirements. No partial package installation occurred.
- The configured package index has no `en-core-web-sm` distribution. Do not switch to an alternate model source without user approval.
- EXT-001 is in progress: remove Phase 05-only NLP dependencies and regenerate the lock. No extraction source implementation has started yet.
- Keep extraction output volatile and private. No schema or migration is approved.

## 2026-12-24 - D043 integration

The entries above describe the previous handoff. The delivered manifests already excluded the NLP packages, but the lock omitted transitive versions. Regenerated it from the isolated Python 3.14 environment. Validation now extracts structured fields and raw mentions during the same open. The worker status stays within 512 bytes. A separate private 4 MiB channel is closed after decoding. Candidate processing status remains validated. The existing eligibility route consumes the cached snapshot. Only selected values enter accepted records. See ../../docs/MAINTENANCE_2026-12-24.md for verification, E1-E7 gaps and pending acceptance.

2026-12-25 D045. EXT-009 now includes a full-width header above two columns with independent start dates, expiry disposal and replacement after uncertain matching. All six backend checks passed. Irregular layout, log and recovery coverage remains partial. See ../../docs/FLOW_REVIEW.md.

2026-12-25 D046 C01. Added stale-session, startup cleanup and synthetic log checks. Worker layouts preserve the private extraction handoff. Skill text excludes personal sections. OS quotas apply in both PDF child entry points. No trained model is used in Phase 05.

## D053 review

An initial direct fixture produced empty experience, certification and achievement records and zero inline skills. The amended parser now separates two employers, attaches responsibilities, normalizes month/year and current ranges, extracts academic details, two credentials, an award and inline technical terms. Additional fixtures cover initialed names, multiple contacts on one line, date ranges that resemble phone numbers, conflicting dates and separated employer headings. The downstream allowlist now accepts bare GitHub and LinkedIn profile addresses. No raw evidence was added to the API or storage.

Ran wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test and npm.cmd --prefix frontend run build. All eight suites, model check and build passed. The synthetic candidate workflow verified employer, start month, specialization and profile link before the first attempt. Historical records were not reprocessed. Unusual or mixed layouts, unsupported languages, wrapped lines and noisy scans remain limitations. Synthetic tests do not measure real-world accuracy.

EXT-010 follow-up under D053. A whitespace-only name token check missed compact initials. The parser now validates dotted groups and retains the original string and line. Direct tests passed using the Windows project interpreter. The Ubuntu wsl.sh test run passed with generated prefix and suffix PDFs, including an owner review whose account and PDF names differ. No original candidate PDF inspected. Header placement and ambiguous initials remain limitations.
