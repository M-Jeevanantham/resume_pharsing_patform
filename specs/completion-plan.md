# Completion plan through Phase 14, 2026-12-25

The user requested completion of the remaining phases. D046 approved sequential implementation and verification in an existing local MVP. Phase 00 is foundation. The feature phases are 01 through 14. Retain decisions through D045 and all prior work. Record evidence and open criteria separately for each phase. Never infer acceptance.

## Stories and acceptance

Candidates need private screening, an accurate evidence trail and a reliable assessment. Administrators need reproducible matching, protected attempt details and recoverable storage. Operators need observable failures, safe upgrades and a tested restore. Use the existing functional requirements and acceptance matrix in addition to these tests. Fail closed on permission or configuration errors. Keep uncertain outcomes retryable, protect scores and keys, and use synthetic fixtures.

## Change impact and dependencies

- F01-05. Preserve D040 credentials and volatile sessions. Cover stale processing, restart and privacy. Add an Alembic revision mapping current runtime tables to SQLAlchemy metadata, with safe adoption of compatible legacy layouts. Test upgrade on isolated databases only. No production migration, deletion, account rewrite or credential changes. Use offline paired backups and restore to a new directory for rollback. Guard PDF process resources on Windows.
- F06. Use local spaCy PhraseMatcher and RapidFuzz. Check compatible pins for Python 3.14 and lock transitive packages. If the official model remains unavailable, proposed amendment is to use spaCy blank English tokenization for PhraseMatcher without a trained model. No hosted requests for candidate data. Fuzzy-only matches remain uncertain. If installation fails, preserve working rules and report the gap.
- F07-08. Version skill rules and profiles. Store structured group coverage, matched, missing and uncertain skills only on eligible applications, with no raw text snapshot or private extraction evidence. Validate scores and bounds with hand calculations. Exercise file/transaction failures and reconcile orphaned files without automatic destruction.
- F09-10. Version the 20-question sample bank and snapshot its metadata. Test mutation, stale requests, competing starts, answer ordering, offline expiration and restart. No change to sample scoring.
- F11-12. Add durable incident sequence, type, time, warning and action in existing attempt JSON, no keyboard content. Limit concurrent attempts, handle supported fullscreen exits and restricted shortcuts, avoid duplicate events. Verify that three incidents submit once. Never count unavailable APIs, network failures or focus loss alone.
- F13. Show administrator-only group breakdowns, applicant details, incident history and submitted answer review. Restrict resume paths. Test access denial and score privacy. Older records show unavailable fields without fabricated history.
- F14. Add bounded rate limits, coded metrics and private offline backup/restore with integrity checks. Test synthetic paired recovery, failures, concurrency and timing. Document operating limits, deployment and keyboard checks. No production approval implied. Live OAuth needs interactive user access. Retention periods, recovery objectives and hiring validation require owner decisions before production.

## Execution order

C01 verify F01-05 foundations and close EXT-009 where measurable. C02 after C01 implement F06-08 matching and storage safeguards. C03 after C02 implement F09-12 assessment safeguards. C04 after C03 complete F13 and C05 after C04 verify F14 and review the full matrix. Each task depends on the preceding local regression checks. Preserve working paths where an external dependency is unavailable. Proposed workflow exception for this request only: allow these named batches in order with a combined acceptance checkpoint after C05, documenting each review. If declined, keep the individual governance gates.
