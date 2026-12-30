# System specification

This is the target behavior. See ../PROJECT_STATE.md for delivered scope. Section numbers preserve the project brief. Proposed values require separate approval. See functional-requirements.md for traceability and decision-log.md for binding decisions.

## 3. Project objective

Build a complete recruitment screening application that:

- Authenticates candidates using Google SSO.
- Accepts PDF resumes.
- Validates uploaded resumes.
- Determines whether uploaded documents are genuine resume-like documents.
- Extracts structured candidate information.
- Recognizes technical skills.
- Normalizes technical skill names.
- Independently evaluates candidates against AI Engineering and DevOps Engineering job profiles.
- Determines eligibility using weighted technical skill matching.
- Allows eligible candidates to participate in a common technical assessment.
- Conducts a timed assessment with browser-based restrictions.
- Automatically saves assessment answers.
- Automatically submits assessments when required.
- Calculates assessment scores.
- Provides administrators with recruitment analytics and candidate details.
- Protects candidate information.
- Removes rejected candidate information while retaining aggregate rejection statistics.

The system must be maintainable, modular, extensible, and suitable for incremental development.

---


## 4. Project scope

The recruitment system supports exactly two recruitment profiles:

1. AI Engineering.
2. DevOps Engineering.

Do not implement the previously considered Data Engineering recruitment profile.

The system has two application roles:

- Candidate.
- Administrator.

Recruitment profiles and application authorization roles are different concepts.

A candidate may qualify for AI Engineering, DevOps Engineering, or both.

A candidate qualifying for both recruitment profiles must take only one common assessment.

---


## 14. Complete candidate workflow

The candidate workflow must be:

1. Open application.
2. Select Continue with Google or use the D040 manual candidate flow.
3. Complete the selected authentication flow.
4. Verify Google identity or manual credentials on the backend.
5. Establish temporary authenticated session.
6. Navigate to resume upload.
7. Upload PDF resume.
8. Validate file.
9. Validate PDF structure.
10. Determine whether the document is resume-like.
11. Extract candidate information.
12. Recognize technical skills.
13. Normalize technical skills.
14. Calculate AI Engineering matching percentage.
15. Calculate DevOps Engineering matching percentage.
16. Evaluate extraction quality and uncertainty.
17. Determine eligibility.

If eligible:

18. Persist candidate information.
19. Persist original resume.
20. Persist structured extraction results.
21. Persist both matching results.
22. Activate applicant access after persistence. The permanent session target remains open.
23. Display assessment instructions.
24. Start common assessment.
25. Assign the same 20 predefined questions in randomized order.
26. Start server-controlled 15-minute timer.
27. Automatically save answers.
28. Monitor assessment violations.
29. Submit manually or automatically.
30. Calculate assessment score.
31. Persist assessment result.
32. Mark assessment completed.
33. Include candidate in accepted candidate count.
34. Display thank-you page.

If finally rejected:

18. Increment the aggregate rejection count and store only the D042 limited record for 30 calendar days.
19. Delete temporary resume.
20. Delete extracted personal information.
21. Delete temporary matching information.
22. Remove temporary candidate session.
23. Display generic thank-you message.

Technical processing failures must provide retry options rather than trigger rejection.

---


## 47. Development phases

Develop the project in the following sequence.

### Phase 00 — Project Foundation

- Inspect existing workspace.
- Establish project constitution.
- Create permanent project documentation.
- Create system specification.
- Create decision log.
- Create PROJECT_STATE.md.
- Create CHANGELOG.md.
- Establish repository structure.
- Initialize frontend foundation.
- Initialize backend foundation.
- Configure environment examples.
- Configure Git exclusions.
- Document dependencies.
- Establish development commands.

Do not implement recruitment business features in this phase.

### Phase 01 — Google SSO Authentication

- Authentication specification.
- Google OAuth configuration.
- Login page.
- OAuth initiation.
- OAuth callback.
- Identity verification.
- Temporary candidate sessions.
- Administrator authorization design.
- Authentication guards.
- Logout.
- Authentication failure handling.

Google SSO is the first functional feature.

### Phase 02 — Database Foundation

- Data model.
- SQLAlchemy configuration.
- SQLite configuration.
- Alembic.
- Initial migrations.
- Database integrity rules.
- Permanent account persistence foundation.

### Phase 03 — Resume Upload

- Upload interface.
- Backend upload API.
- File restrictions.
- Private temporary storage.
- Upload status.
- Upload statistics.
- Cleanup.

### Phase 04 — Resume Validation

- PDF validation.
- Resume classification.
- Resource isolation.
- Validation error handling.

### Phase 05 — Resume Information Extraction

- Layout reconstruction.
- Section recognition.
- Personal information.
- Work experience.
- Education.
- Skills.
- Certifications.
- Achievements.

### Phase 06 — Skill Recognition and Normalization

- Canonical skill dictionary.
- Aliases.
- Contextual rules.
- Ambiguity handling.
- Evidence extraction.
- Deduplication.

### Phase 07 — Recruitment Profile Matching

- AI Engineering profile.
- DevOps Engineering profile.
- Competency group configuration.
- GWSC algorithm.
- Independent matching.
- Uncertainty bounds.

### Phase 08 — Eligibility and Privacy

- Strict above-50% eligibility.
- No mandatory skill restriction.
- Accepted candidate persistence.
- Rejected candidate cleanup.
- Aggregate rejection statistics.
- Candidate activation.
- Recovery and reconciliation.

### Phase 09 — Common Question Bank

- User-provided questions.
- Question validation.
- Question bank versioning.
- Answer-key protection.

### Phase 10 — Assessment Engine

- Assessment instructions.
- Assessment creation.
- Question randomization.
- Timer.
- Answer auto-save.
- Assessment restoration.
- Candidate assessment UI.

### Phase 11 — Assessment Restrictions

- Browser restrictions.
- Violation detection.
- Event deduplication.
- Shared violation counter.
- Warning messages.
- Third-violation submission integration.

### Phase 12 — Submission and Score Evaluation

- Manual submission.
- Timer-based submission.
- Violation-based submission.
- Score calculation.
- Durable assessment results.
- Completion state.
- Thank-you page.

### Phase 13 — Administrator Dashboard

- Administrator access.
- Four primary statistics cards.
- Role breakdown.
- Candidate cards.
- Candidate details.
- Resume viewing.
- Matching details.
- Assessment results.
- Violation history.

### Phase 14 — Security, Recovery and Optimization

- Security review.
- Privacy review.
- Concurrency review.
- Failure recovery.
- Backup strategy.
- Performance measurement.
- Accessibility review.
- Deployment documentation.
- Final acceptance review.

Do not proceed automatically from one phase to another.

---


## 48. Pending decisions

Maintain these as unresolved decisions until approved.

Resolved for the MVP by D033, D035-D037, D039 and D041-D043: session lifetime, PDF limits, classification threshold, extraction confidence and handoff, initial weights, sample questions and one mark per correct answer. Production validation is still required.

- Competency coverage and equivalence rules.
- Production question bank, keys and scoring review.
- Existing candidate login behavior.
- Candidate reapplication policy.
- Maximum assessment attempts.
- Administrator identities.
- Administrator MFA requirements.
- Accepted candidate retention period.
- Candidate deletion process.
- Backup retention.
- Recovery objectives.
- Infrastructure failure replacement-attempt policy.
- Privacy-compatible rejection counter recovery.
- Supported browsers and devices.
- Deployment environment.
- Production concurrency requirements.
- Testing strategy and framework approval.

Do not ask again about decisions that have already been explicitly approved.

In particular:

- Do not reintroduce Data Engineering.
- Preserve D040 manual authentication and Google sign-in.
- Do not reintroduce mandatory skill restrictions.
- Do not create separate role-specific assessments.
- CR-001 changes the strict eligibility threshold to above-50%.
- Do not change the cumulative three-violation policy.

Pending decisions that do not affect the current phase must not unnecessarily block development.

---

