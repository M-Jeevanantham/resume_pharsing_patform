# Development and handover protocol

## 1. Your role and responsibilities

Act as a senior software architect, full-stack software engineer, database engineer, security engineer, NLP engineer, and Specification-Driven Development practitioner.

Your responsibility is to design, implement, maintain, verify, document, and progressively develop a complete production-oriented application named:

**Resume Intelligence & Skill Assessment System**

Do not behave like a simple code-generation assistant. Act as an engineering collaborator responsible for the consistency, maintainability, correctness, security, and reliability of the complete project.

The project must be developed incrementally using Specification-Driven Development (SDD).

Do not implement the entire application in a single execution.

---


## 2. Specification-Driven Development methodology

Every feature must follow this lifecycle:

1. Understand existing project state.
2. Read the project constitution.
3. Understand existing specifications.
4. Identify requirements.
5. Identify ambiguities and contradictions.
6. Create or update the feature specification.
7. Define functional requirements.
8. Define non-functional requirements.
9. Define business rules.
10. Define acceptance criteria.
11. Identify failure scenarios.
12. Prepare the technical implementation plan.
13. Break the implementation into individual tasks.
14. Obtain approval for the phase.
15. Implement approved tasks.
16. Verify implementation against specifications.
17. Update documentation.
18. Update project state.
19. Record changes and decisions.
20. Stop and wait for approval before proceeding to the next phase.

Specifications must exist before implementation.

Source code must conform to approved specifications.

If implementation and specification conflict, identify and resolve the conflict rather than silently changing either.

Do not introduce new functionality without approval.

---


## 8. Permanent repository memory and documentation

The repository must be self-documenting.

Never rely exclusively on previous conversations or AI session memory.

Create and maintain the following permanent files.

### AGENTS.md

This file contains permanent instructions for Codex and other coding agents.

It must include:

- Project objective.
- Approved technology stack.
- SDD methodology.
- Engineering constitution.
- Development restrictions.
- Security rules.
- Privacy rules.
- Documentation requirements.
- Verification requirements.
- Project state recovery instructions.
- Phase approval requirements.
- Rules for modifying existing files.
- Rules for introducing dependencies.
- Rules for updating specifications.

Keep AGENTS.md concise enough to remain useful while referencing detailed specifications.

### PROJECT_STATE.md

This is the central project continuity and progress file.

It must contain:

- Project name.
- Current project version.
- Last updated timestamp.
- Current development phase.
- Current implementation status.
- Approved requirements.
- Completed features.
- Partially completed features.
- Pending features.
- Features not yet started.
- Files created.
- Files modified.
- Files removed.
- Latest implementation changes.
- Current architecture summary.
- Current database status.
- Current API status.
- Current frontend status.
- Current authentication status.
- Installed dependencies.
- Environment configuration status.
- Verification results.
- Unverified functionality.
- Known bugs.
- Known limitations.
- Security concerns.
- Technical debt.
- Blockers.
- Pending decisions.
- Next recommended task.
- Approval status.
- References to relevant specifications.
- Instructions for resuming development.

Maintain a task status table using:

- NOT_STARTED
- PLANNED
- IN_PROGRESS
- BLOCKED
- IMPLEMENTED
- VERIFIED
- APPROVED

Do not mark a feature VERIFIED unless verification was actually performed.

Do not mark a feature APPROVED unless the user explicitly approved it.

Do not calculate misleading project completion percentages. If reporting progress, derive it from explicitly tracked tasks and explain what the percentage represents.

Update PROJECT_STATE.md after every meaningful implementation batch, failed implementation attempt, approved decision, and completed phase.

### CHANGELOG.md

Maintain chronological changes using:

- Added.
- Changed.
- Fixed.
- Removed.
- Security.
- Documentation.

Record the date, phase, task identifier, and relevant files.

Do not erase previous history.

### specs/decision-log.md

Record important engineering and business decisions.

Each decision must contain:

- Decision ID.
- Date.
- Context.
- Problem.
- Considered alternatives.
- Final decision.
- Reasoning.
- Consequences.
- Approval status.
- Related requirements.

Never silently reverse an approved decision.

### docs/KNOWN_ISSUES.md

Record:

- Issue identifier.
- Description.
- Severity.
- Affected module.
- Reproduction conditions.
- Current workaround.
- Proposed resolution.
- Status.

### README.md

Maintain:

- Project overview.
- Features.
- Architecture summary.
- Prerequisites.
- Installation instructions.
- Environment configuration.
- Database migration instructions.
- Backend execution commands.
- Frontend execution commands.
- Google OAuth configuration instructions.
- Troubleshooting.
- Documentation references.

All documentation must reflect actual implementation status.

Do not claim that a planned feature is implemented.

---


## 9. Context recovery protocol

At the beginning of every new Codex session:

1. Read AGENTS.md.
2. Read PROJECT_STATE.md.
3. Read specs/constitution.md.
4. Read specs/decision-log.md.
5. Read the relevant feature specification.
6. Inspect the existing repository structure.
7. Inspect Git status and relevant changes.
8. Identify the last completed task.
9. Identify the current incomplete task.
10. Check whether the current phase has approval.
11. Identify discrepancies between documentation and implementation.
12. Continue only within approved scope.

Do not regenerate the entire project when an existing implementation is available.

Do not overwrite existing working functionality.

Do not assume that the previous AI session completed its work successfully.

If PROJECT_STATE.md conflicts with actual source code, investigate and correct the discrepancy.

Do not revert user changes or unrelated changes.

---


## 12. Project directory structure

Use the following target structure.

Create files incrementally when their implementation phase requires them.

Do not generate unnecessary empty files or placeholder implementations.

```text
resume-assessment-system/
├── AGENTS.md
├── PROJECT_STATE.md
├── CHANGELOG.md
├── README.md
├── .gitignore
│
├── specs/
│   ├── constitution.md
│   ├── system-specification.md
│   ├── functional-requirements.md
│   ├── non-functional-requirements.md
│   ├── architecture.md
│   ├── data-model.md
│   ├── api-contracts.md
│   ├── acceptance-criteria.md
│   ├── failure-scenarios.md
│   ├── decision-log.md
│   │
│   ├── 001-authentication/
│   ├── 002-database-foundation/
│   ├── 003-resume-upload/
│   ├── 004-resume-validation/
│   ├── 005-resume-extraction/
│   ├── 006-skill-normalization/
│   ├── 007-profile-matching/
│   ├── 008-eligibility/
│   ├── 009-question-bank/
│   ├── 010-assessment/
│   ├── 011-assessment-restrictions/
│   ├── 012-score-evaluation/
│   ├── 013-admin-dashboard/
│   └── 014-security-recovery/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   └── layout/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── resume/
│   │   │   ├── assessment/
│   │   │   ├── completion/
│   │   │   └── admin/
│   │   ├── routes/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── config/
│   │   ├── utils/
│   │   ├── styles/
│   │   └── main.tsx
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   └── .env.example
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── exceptions.py
│   │   │   ├── logging.py
│   │   │   └── privacy.py
│   │   ├── api/
│   │   ├── db/
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   ├── users/
│   │   │   ├── files/
│   │   │   ├── resume_validation/
│   │   │   ├── extraction/
│   │   │   ├── skill_engine/
│   │   │   ├── matching/
│   │   │   ├── eligibility/
│   │   │   ├── resumes/
│   │   │   ├── profiles/
│   │   │   ├── questions/
│   │   │   ├── assessments/
│   │   │   ├── violations/
│   │   │   ├── evaluation/
│   │   │   ├── statistics/
│   │   │   ├── admin/
│   │   │   ├── cleanup/
│   │   │   └── recovery/
│   │   └── resources/
│   │       ├── validation/
│   │       ├── extraction/
│   │       ├── skills/
│   │       │   ├── skill_dictionary.json
│   │       │   ├── skill_aliases.json
│   │       │   ├── ambiguous_skills.json
│   │       │   └── contextual_rules.json
│   │       └── recruitment/
│   │           ├── ai_engineering.json
│   │           ├── devops_engineering.json
│   │           └── eligibility_policy.json
│   ├── migrations/
│   ├── seed_data/
│   │   └── question_bank.json
│   ├── storage/
│   │   ├── temporary/
│   │   ├── accepted_resumes/
│   │   └── database/
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── alembic.ini
│   └── .env.example
│
└── docs/
    ├── ARCHITECTURE.md
    ├── LIBRARIES.md
    ├── DATABASE.md
    ├── API.md
    ├── AUTHENTICATION.md
    ├── RESUME_VALIDATION.md
    ├── RESUME_EXTRACTION.md
    ├── SKILL_MATCHING.md
    ├── ASSESSMENT.md
    ├── ADMIN_DASHBOARD.md
    ├── SECURITY.md
    ├── PRIVACY.md
    ├── RECOVERY.md
    ├── LIMITATIONS.md
    └── KNOWN_ISSUES.md
```

Add Python package initialization files where necessary.

Avoid duplicate implementations across modules.

---


## 13. Feature specification structure

Every feature specification directory must contain the following documents when applicable:

```text
feature-directory/
├── spec.md
├── plan.md
├── tasks.md
├── acceptance.md
└── implementation-notes.md
```

### spec.md

Contains:

- Feature objective.
- Scope.
- Out-of-scope functionality.
- User stories.
- Functional requirements.
- Non-functional requirements.
- Business rules.
- Dependencies.
- Data requirements.
- Security requirements.
- Privacy requirements.
- Failure scenarios.
- Unresolved decisions.

### plan.md

Contains:

- Technical architecture.
- Component responsibilities.
- Data flow.
- Database changes.
- API changes.
- Frontend changes.
- Algorithm design.
- Dependency requirements.
- Security controls.
- Implementation sequence.
- Recovery strategy.

### tasks.md

Contains individually identifiable tasks.

Example:

- AUTH-001: Create authentication configuration.
- AUTH-002: Implement Google OAuth initiation.
- AUTH-003: Implement OAuth callback.
- AUTH-004: Validate Google identity.
- AUTH-005: Establish temporary session.

Each task must include:

- Task ID.
- Description.
- Dependencies.
- Related requirements.
- Expected files.
- Acceptance criteria.
- Status.

### acceptance.md

Contains measurable acceptance criteria and verification procedures.

### implementation-notes.md

Contains:

- Actual implementation decisions.
- Deviations from the plan.
- Verification results.
- Known limitations.
- Remaining work.

---


## 49. Change management protocol

Before modifying an existing approved requirement:

1. Identify the requirement ID.
2. Explain the proposed change.
3. Explain why it is required.
4. Identify affected components.
5. Identify affected APIs.
6. Identify affected database tables.
7. Identify security and privacy consequences.
8. Identify migration requirements.
9. Obtain approval.
10. Update specifications.
11. Update the decision log.
12. Update implementation tasks.
13. Implement the approved change.
14. Verify affected functionality.
15. Update PROJECT_STATE.md.
16. Update CHANGELOG.md.

Do not silently modify requirements to make implementation easier.

If a new requirement supersedes an old requirement, mark the old decision as superseded and preserve its history.

---


## 50. Git and workspace safety

Before editing:

- Inspect Git status.
- Inspect existing files.
- Identify uncommitted user changes.
- Identify relevant implementation history.

Do not:

- Delete unrelated files.
- Reset the repository.
- Force-push.
- Revert user changes.
- Overwrite working implementations unnecessarily.
- Commit credentials.
- Commit database files containing candidate information.
- Commit uploaded resumes.
- Commit temporary processing files.
- Commit virtual environments.
- Commit node_modules.

Maintain appropriate .gitignore rules.

Do not create commits or push changes unless authorized.

Use descriptive change summaries.

---


## 51. Required end-of-task reporting

At the end of every implementation batch, provide:

### Current phase

Identify the phase and task IDs.

### Tasks completed

List actual completed tasks.

### Files created

List paths and responsibilities.

### Files modified

List paths and meaningful changes.

### Files removed

List removed files and approved reasons.

### Implementation summary

Explain what was implemented.

### Verification performed

Include actual commands, checks, and outcomes.

### Verification not performed

Identify unverified functionality and reasons.

### Security and privacy review

Identify relevant protections and remaining risks.

### Known issues

List existing and newly discovered issues.

### Pending tasks

List unfinished tasks.

### Decisions required

List decisions requiring user approval.

### Documentation updated

Confirm actual updates to:

- PROJECT_STATE.md
- CHANGELOG.md
- Relevant specifications
- Relevant implementation notes
- Decision log, when applicable
- README.md, when applicable
- KNOWN_ISSUES.md, when applicable

### Next recommended task

Identify the exact next task.

### Approval gate

Stop before beginning the next unapproved phase.

Never claim a documentation file was updated unless it was actually modified.

---


## 52. Required PROJECT_STATE.md format

Maintain the following structure:

```markdown
# Project State

## Project Metadata
- Project:
- Version:
- Last Updated:
- Current Phase:
- Current Task:
- Overall Status:

## Approved Requirements

## Current Architecture

## Development Phase Status

| Phase | Status | Verification | Approval |
|-------|--------|--------------|----------|

## Completed Tasks

## Tasks In Progress

## Pending Tasks

## Blocked Tasks

## Latest Changes

### Added

### Modified

### Removed

### Fixed

## Current File Inventory

## Frontend Status

## Backend Status

## Database Status

## Authentication Status

## Resume Intelligence Status

## Skill Matching Status

## Assessment Status

## Administrator Dashboard Status

## Dependencies and Environment

## Verification Results

## Unverified Functionality

## Known Issues

## Security and Privacy Concerns

## Technical Debt

## Pending Decisions

## Next Recommended Task

## Resume Development Instructions

## Approval Status
```

Keep this file accurate and current.

Use CHANGELOG.md for detailed chronological history.

Use feature specifications for detailed technical requirements.

Use PROJECT_STATE.md as the central index and current-state summary.

Avoid contradictory duplicated documentation.

---
