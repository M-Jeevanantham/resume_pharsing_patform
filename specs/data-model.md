# F02 persistence proposal

D034 approves only the two tables below for Phase 02. All other proposed tables remain deferred. A candidate may have two matches and one shared assessment per eligible attempt. Require one result per assessment and one current answer per assigned question. Keep pre-eligibility identity volatile and outside database backups. See F08 for activation and cleanup.

## 38. Database architecture

Use SQLite with SQLAlchemy and Alembic.

Proposed database tables:

- users
- auth_sessions
- resume_files
- resumes
- personal_information
- work_experiences
- educations
- skills
- resume_skills
- certificates
- achievements_awards
- job_profiles
- competency_groups
- profile_skills
- profile_matches
- questions
- question_options
- assessments
- assessment_questions
- assessment_answers
- assessment_violations
- assessment_results
- recruitment_statistics

The final schema must be designed and approved before migration implementation.

### Recruitment statistics

Maintain aggregate statistics using an appropriate singleton record or equivalent aggregate structure.

Proposed fields:

- id
- resume_uploaded_count
- rejected_count
- updated_at

Enforce non-negative counters.

Derive accepted candidate count from completed assessment records rather than maintaining an unnecessary duplicate counter.

Derive total candidates using the approved formula.

### SQLite requirements

Implement:

- Foreign key enforcement.
- WAL mode where appropriate.
- Busy timeout.
- Proper indexes.
- Unique constraints.
- Short transactions.
- Bounded lock retries.
- Transactional integrity.
- Schema migrations.
- Consistent dashboard reads.

Do not assume SQLite supports unlimited concurrent writes.

Measure actual concurrency before making scalability claims.

---


## D034 • Approved Phase 02 schema

- users — id UUID stored as 32 lowercase hex characters (primary key), google_subject unique nonblank text up to 255 characters, role constrained to candidate or admin, created_at UTC timestamp. All fields required. No seed accounts. Only a later authorized flow may persist an eligible candidate or explicitly provision an administrator.
- recruitment_statistics — singleton integer primary key id = 1, resume_uploaded_count and rejected_count non-negative integers initially zero, updated_at UTC timestamp. All fields required. Seed once and prevent deletion. Future counter writes must update the timestamp in the same transaction. Derive accepted and total counts later.
- No relationships exist between these tables. SQLite foreign key enforcement is enabled for later relations. Alembic tracks the revision separately. Neither table is used by temporary login.


## Integrated MVP implementation schema (D040–D041)

The runtime initializes these additional SQLite tables idempotently at backend startup:

- `app_users`: manual email/password account or Google subject, display name, role and creation time. Candidate accounts are removed on ineligible application; accepted candidate accounts remain associated with the application.
- `applicants`: accepted candidate's private resume path, structured extraction JSON, normalized skills JSON, independent AI/DevOps scores, eligible roles and status.
- `assessments`: one assessment per applicant, randomized question order, immutable question/option/answer-key snapshot, saved answers, cumulative violations, start/deadline, submission and server-side score.
- `stats`: singleton aggregate upload and rejection counters. No rejected candidate identifier is stored in this aggregate.

The `assessments.question_snapshot` column is added through a startup additive migration for databases created by the earlier local MVP. The accepted-resume directory and SQLite database are private local storage and must not be committed or served as static files.

## CR-001 rejected application schema

- `rejected_applications`: id, candidate name, candidate email, identified skills JSON, independent AI/DevOps percentages, fixed rejection reason, UTC rejection timestamp and UTC expiry timestamp.
- A unique candidate email index prevents duplicate active records.
- An expiry index supports startup and periodic cleanup exactly 30 calendar days after rejection.
- No resume path, complete extraction, Google subject, password hash, session or authentication token is stored.
- `assessments.submission_reason` is an additive field with values such as manual, timeout or three_violations.

## D046

Revision 0003_runtime maps the current SQLite application tables and adds indexes for unique applicant attempts and expiry. New accepted extracted_json includes a matching object with versioned grouped scores, normalized aliases and uncertainty, without document text or field evidence. New question_snapshot entries include bank version, topic, marks and active status. Internal answers_json metadata includes revision, deduplication UUIDs and incident sequence, kind, warning, time and action. Historical detail is not reconstructed. See ../docs/DATABASE.md.
