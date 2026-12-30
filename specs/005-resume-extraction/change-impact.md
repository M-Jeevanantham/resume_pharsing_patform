# Proposed Phase 05 change impact — regex-only extraction

## Status

Proposed by the user after the approved spaCy/model artifact proved unreachable. The user explicitly approved this Phase 05-only amendment after reviewing this impact on 2026-12-23. D039 records the decision. D038 remains historical and is superseded only for Phase 05.

## Proposed change

For Phase 05 only, replace local named-entity recognition with deterministic, local regular-expression extraction combined with PyMuPDF text/layout and section context. Do not install or load spaCy or `en_core_web_sm` for Phase 05. Keep the six extraction categories, D037 categorical confidence, one-pass in-memory PDF snapshot, privacy controls, generic candidate API status, retry semantics, and no-database-write rule unchanged.

This does not change the Phase 06 skill-recognition approach or remove spaCy from the project-wide architecture/library list. Phase 06 remains unapproved and must resolve its own implementation and dependency requirements when planned.

## Requirement and decision impact

- Supersede D038 only as it applies to Phase 05. Preserve D038 and its history; record a new decision if approved.
- Revise Phase 05 spec, plan, tasks, and acceptance criteria to remove the model requirement and define deterministic regex/layout extraction.
- Keep D037, D028, Phase 04 validation, and the six Phase 05 output categories unchanged.
- Clarify the architecture's spaCy reference as applying to later skill recognition, not Phase 05. Do not silently remove the Phase 06 `spaCy PhraseMatcher` requirement.

## Affected components

- Backend dependency manifests and lock: remove the Phase 05 spaCy/model pins and regenerate the lock from the remaining approved dependencies. Remove spaCy-only transitive packages only if the regenerated resolver output confirms they are no longer required.
- Phase 05 worker and extraction module: use explicit, bounded patterns and layout/section associations; preserve original evidence and source locations. Ambiguous or conflicting matches remain uncertain and must not become confirmed values.
- Phase 05 tests and acceptance evidence: replace model-install/load checks with dependency-free extraction checks and annotated fixtures covering all six categories, missing/ambiguous values, partial dates, multi-column associations, privacy, retry, and cleanup.
- README, project state, changelog, implementation notes, and known issues: remove the Phase 05 model-download blocker after the approved change is implemented and verified; retain any remaining platform and accuracy limitations.

## API, data, security, privacy, and migration impact

- API contract: no change proposed. Responses remain generic and contain no extracted values, evidence, confidence, model details, scores, or file paths.
- Database: no tables, columns, or migration changes. Extraction stays volatile and private.
- Security/privacy: no new external service or personal-data flow. Regex patterns must be bounded and avoid catastrophic backtracking; preserve existing worker deadline/text limits and never log resume text or extracted values.
- Dependency/environment migration: no database migration. Remove the unused Phase 05 model pins and regenerate the Python lock. The current environment did not install spaCy or the model, so no package uninstall is expected; verify the final environment with the selected lock and `pip check`.
- Recovery: parser errors, timeouts, and worker failures remain retryable and must not affect recruitment counters.

## Risks and limitations

- Without a named-entity model, names and unlabeled or irregularly formatted values may be missed more often. Regex cannot reliably interpret arbitrary free-form language or every resume layout.
- Parsing must be conservative: no fabricated values, no selecting uncertain candidates, and no extraction uncertainty treated as a recruitment rejection.
- Synthetic annotated fixtures can establish deterministic behavior for specified layouts but do not prove general-world extraction accuracy. No accuracy claim should be made without a representative, approved evaluation corpus.
- Regex execution can be vulnerable to pathological input patterns; use bounded, reviewable patterns and verify timeout behavior within the existing worker limits.
- This change unblocks Phase 05 dependencies but does not decide or implement Phase 06's skill-matching dependency.

## Proposed measurable acceptance changes

1. The Python lock contains no spaCy or `en_core_web_sm` dependency required by Phase 05; a clean install from the approved lock and `pip check` pass.
2. An annotated synthetic fixture produces exact expected values, statuses, confidence, and source page/section/bounds for all six categories; no date, responsibility, or credential is associated with the wrong record.
3. Missing values remain not-present, ambiguous/conflicting values remain uncertain, and partial dates preserve source precision without inferred components.
4. Candidate responses, logs, and persistent storage expose or retain no extracted personal data, evidence, bounds, or confidence.
5. Regex stress inputs remain within the existing worker deadline and text/output limits; worker failures remain retryable with no recruitment-counter changes.
6. Existing Phase 04, upload, and authentication checks and the frontend build remain passing.

## Approval gate

Approval is recorded in D039. Update the Phase 05 packet and project documentation, revise implementation task dependencies, then implement and verify Phase 05. Do not proceed to Phase 06 without Phase 05 acceptance.
