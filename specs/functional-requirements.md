# Functional requirements

F00 covers the development foundation in 000-foundation/spec.md. Each ID below governs every rule in its referenced sections, including nested lists. Proposed values are pending. See acceptance-criteria.md for checks.

## F01 — sections 15

## 15. Authentication requirements

D040 supersedes Google-only authentication. Candidates may use Google SSO or manual registration and login. Administrators use provisioned credentials. Password reset and OTP remain outside the current approval.

Implement:

- Google OAuth authorization initiation.
- OAuth callback.
- OAuth state validation.
- OpenID Connect nonce validation.
- PKCE where applicable.
- Secure authorization code exchange.
- Google identity token verification.
- Signature validation.
- Issuer validation.
- Audience validation.
- Expiration validation.
- Verified email validation.
- Stable Google subject identifier validation.

Request only necessary Google scopes.

Do not store Google access or refresh tokens unnecessarily.

### Temporary candidate session

After successful authentication, create a temporary authenticated session.

The session may contain:

- Temporary session identifier.
- Google subject identifier.
- Name.
- Email.
- Creation timestamp.
- Expiration timestamp.
- Current workflow state.

D040 permits an authentication account at sign-in. Only create the eligible applicant record after eligibility is established.

Initially use an in-memory temporary session implementation with a single backend application worker.

Approved temporary session expiration is 24 hours from authentication (D033).

Resume-processing subprocesses must not independently manage candidate authentication sessions.

Temporary session expiration, rejection, abandonment, and successful activation must trigger appropriate cleanup.

### Permanent candidate session

Activate the eligible applicant only after successful eligibility and durable persistence.

Use secure JWT-based application sessions.

Enforce:

- HttpOnly cookies.
- Appropriate SameSite configuration.
- Secure cookies in production.
- CSRF protection.
- Session expiration.
- Session revocation.
- Session rotation where required.

Never trust frontend-provided identity or role information.

### Administrator authentication

D040 provisions the initial administrator via the backend environment and manual login.

Administrator privileges must be explicitly provisioned by the backend.

Do not automatically grant administrator privileges based on frontend values or arbitrary Google accounts.

Administrator identities, provisioning workflow, and MFA requirements require approval before production.

---

## F02 — sections 38

See data-model.md.

## F03 — sections 16

## 16. Resume upload requirements

Accept PDF files only.

Proposed initial configuration:

- Maximum file size: 5 MB.
- Maximum page count: 10 pages.
- Supported language: English.
- Supported document type: text-based PDF.
- Maximum concurrent processing operation per candidate: one.

These proposed limits must be approved before implementation.

Frontend upload interface must support:

- File selection.
- Drag and drop.
- Selected file information.
- Upload progress.
- Processing status.
- Actionable error messages.
- Retry where appropriate.

Backend must independently validate all uploaded files.

Frontend validation alone is insufficient.

Store files outside publicly accessible directories.

Generate internal filenames.

Prevent path traversal and unsafe filename handling.

Do not expose filesystem paths through API responses.

---

## F04 — sections 17,18

## 17. PDF validation and security

Validate:

- File extension.
- MIME type.
- PDF signature.
- Actual file size.
- PDF structure.
- Page count.
- Encryption status.
- Corruption.
- Text availability.
- Text readability.
- Processing complexity.

Reject unsupported file formats with actionable errors.

Do not count invalid file uploads as recruitment rejections.

Support text-based resumes containing photographs and graphical elements.

Image-only scanned PDFs are unsupported because OCR is excluded.

PDFs containing a usable existing text layer may be processed.

Use PyMuPDF to extract:

- Text blocks.
- Words.
- Bounding boxes.
- Page dimensions.
- Font information.
- Image information.
- Layout information.

Extract document information once and reuse it across processing stages.

### Malicious PDF protection

Treat every uploaded PDF as untrusted.

Implement or specify:

- Isolated processing subprocesses.
- CPU limits.
- Memory limits.
- Processing deadlines.
- Bounded processing queues.
- Maximum extracted output size.
- Worker termination for stuck processing.
- Worker replacement after failure.
- Restricted filesystem access.
- No execution of embedded scripts.
- No automatic opening of embedded links.
- No execution of attachments.
- No unnecessary network access.

Multiprocessing alone is not a complete security sandbox.

Document operating-system-specific isolation limitations.

---

## 18. Resume classification

Do not assume that every valid PDF is a resume.

Implement a resume classification pipeline using:

- Document structure.
- Personal identity indicators.
- Contact information.
- Education sections.
- Experience sections.
- Technical skill sections.
- Project sections.
- Certifications.
- Achievements.
- Resume-related headings.
- Layout characteristics.
- Cross-field consistency.

Use positive and negative evidence.

Proposed positive evidence weights:

| Evidence | Weight |
|---|---:|
| Identity | 15 |
| Contact information | 10 |
| Education | 15 |
| Work experience | 20 |
| Technical skills | 20 |
| Projects | 10 |
| Professional summary | 5 |
| Certifications and achievements | 5 |

Total: 100.

Negative evidence may include:

- Unrelated document content.
- Empty templates.
- Artificial keyword repetition.
- Hidden text.
- Contradictory structure.
- Suspicious content.

Do not reject freshers simply because they have no work experience.

Do not require every optional resume section.

Classifier thresholds and negative evidence penalties must be specified and approved before implementation.

Do not claim classification accuracy without representative evaluation.

---

## F05 — sections 19

## 19. Resume information extraction

Extract and store six primary information categories.

### Category 1: Personal information

- Full name.
- Email.
- Phone number.
- Location.
- LinkedIn URL.
- GitHub URL.
- Portfolio URL.

### Category 2: Work experience

- Company name.
- Designation.
- Employment type.
- Start date.
- End date.
- Current employment status.
- Employment duration.
- Responsibilities.
- Technologies used.

### Category 3: Education

- Degree.
- Specialization.
- Institution.
- Start date.
- Graduation date.
- CGPA.
- Percentage.
- Completion status.

### Category 4: Technical skills

- Original skill text.
- Normalized skill name.
- Skill category.
- Source section.
- Supporting evidence.
- Extraction confidence.
- Context classification.

### Category 5: Certifications

- Certification name.
- Issuing organization.
- Issue date.
- Expiration date.
- Credential identifier.
- Credential URL.

### Category 6: Achievements and awards

- Achievement title.
- Award name.
- Issuing organization.
- Date.
- Description.

Projects may provide supporting evidence for skill extraction and matching.

### Extraction methodology

Use:

- Layout-aware reading order.
- Multi-column reconstruction.
- Section segmentation.
- Unicode normalization.
- Regular expressions.
- Named entity recognition.
- Dictionary matching.
- Context-aware extraction.
- Date normalization.
- Bounding-box associations.
- Cross-field validation.

Prevent incorrect association of company names, job titles, dates, and responsibilities.

Do not invent missing information.

Use null values or empty collections where information is absent.

Distinguish:

- Successfully extracted.
- Not present.
- Uncertain.
- Processing failed.

Retain supporting source evidence for accepted candidate records.

Do not claim that resume information or technical skill claims are independently verified facts.

---

## F06 — sections 20,21

## 20. Backend technical skill dictionaries

Maintain technical skill definitions exclusively in backend configuration resources.

Do not hardcode the entire skill dictionary inside matching functions.

Maintain:

- Canonical skill names.
- Aliases.
- Abbreviations.
- Related skills.
- Ambiguous terms.
- Context requirements.
- Exclusion rules.
- Competency groups.
- Skill relationships.
- Configuration versions.

### Proposed AI Engineering competency configuration

| Competency group | Matching keywords | Weight |
|---|---|---:|
| Programming | Python | 15 |
| Machine Learning | Machine Learning, ML, Scikit-learn, sklearn, XGBoost | 15 |
| Deep Learning | Deep Learning, DL, CNN, RNN, LSTM, Transformers | 10 |
| AI Frameworks | PyTorch, TensorFlow, Keras, JAX | 15 |
| Generative AI | Generative AI, GenAI, LLM, RAG, Prompt Engineering, Fine-tuning | 15 |
| AI Application Frameworks | LangChain, LangGraph, LlamaIndex, Hugging Face | 10 |
| Data Processing | NumPy, Pandas, SQL | 10 |
| Model Deployment | FastAPI, Docker, MLflow, ONNX | 5 |
| Vector Databases and Search | FAISS, ChromaDB, Pinecone, Qdrant, Milvus | 5 |
| Total | | 100 |

### Proposed DevOps Engineering competency configuration

| Competency group | Matching keywords | Weight |
|---|---|---:|
| Operating Systems | Linux, Unix, Ubuntu, RHEL | 15 |
| Scripting | Bash, Python, Shell Scripting, PowerShell | 10 |
| Containerization | Docker, Podman | 15 |
| Container Orchestration | Kubernetes, K8s, OpenShift, Helm | 15 |
| CI/CD | Jenkins, GitHub Actions, GitLab CI, Azure Pipelines | 15 |
| Cloud Computing | AWS, Azure, GCP | 10 |
| Infrastructure as Code | Terraform, CloudFormation, Pulumi | 10 |
| Monitoring | Prometheus, Grafana, Datadog, ELK | 5 |
| Networking and Security | DNS, TCP/IP, IAM, TLS, DevSecOps | 5 |
| Total | | 100 |

These are the initial proposed competency configurations.

The GWSC formula is approved, but exact competency weights and coverage rules must be reviewed before implementation.

Do not treat every keyword in a competency group as interchangeable.

For example:

- Kubernetes and K8s are aliases.
- Kubernetes and Helm are complementary technologies.
- AWS and Azure may be alternatives for cloud platform coverage.
- Prometheus and Grafana have different responsibilities.
- Docker and FastAPI alone do not establish model deployment competency.

Define appropriate equivalence, complementary skill, and evidence rules for every group.

Version the approved configuration.

Validate that all group weights are non-negative and total 100.

---

## 21. Skill recognition and normalization

Implement a deterministic, context-aware skill recognition engine.

Use:

1. Exact canonical matching.
2. Alias matching.
3. Abbreviation matching.
4. spaCy PhraseMatcher.
5. Pattern-based matching.
6. Contextual matching.
7. Controlled RapidFuzz matching.
8. Evidence aggregation.
9. Skill deduplication.
10. Skill normalization.

Examples:

| Resume text | Normalized skill |
|---|---|
| K8s | Kubernetes |
| sklearn | Scikit-learn |
| Amazon Web Services | AWS |
| Google Cloud Platform | GCP |
| Large Language Models | LLM |
| Retrieval-Augmented Generation | RAG |
| GitHub CI workflows | GitHub Actions, when supported by context |

Fuzzy matching alone must not award competency coverage.

Prevent false matches from ambiguous terms.

Classify skill evidence as:

- Confirmed positive resume claim.
- Uncertain claim.
- Currently learning.
- Interested in.
- Negated.
- Unrelated.
- Excluded.

Examples:

- Experienced in Python: positive claim.
- Currently learning Kubernetes: learning.
- Interested in machine learning: interest.
- No experience with Docker: negated.

Learning, interest, and negated mentions must not automatically receive positive skill coverage.

Repeated mentions of the same skill must not increase the score.

Recognizing a claimed skill is not equivalent to verifying professional proficiency.

---

## F07 — sections 22

## 22. Grouped Weighted Skill Coverage algorithm

Use the approved GWSC formula.

```text
S = 100 × SUM(Wi × Ci) / SUM(Wi)
```

Where:

- S = overall profile matching percentage.
- Wi = competency group weight.
- Ci = competency group coverage between 0 and 1.

Each group must have explicit coverage rules.

Coverage must be derived from normalized skills and contextual evidence.

Do not calculate coverage from raw keyword frequency.

Do not award duplicate coverage for aliases.

Do not penalize unrelated additional skills.

Calculate independently:

```text
AI_MATCH_SCORE = GWSC(candidate_skills, ai_profile)

DEVOPS_MATCH_SCORE = GWSC(candidate_skills, devops_profile)
```

Store for accepted candidates:

- Recruitment profile ID.
- Profile version.
- Skill dictionary version.
- Algorithm version.
- Matched skills.
- Unmatched skills.
- Uncertain skills.
- Competency group coverage.
- Supporting evidence.
- Overall matching percentage.
- Eligibility decision.

Use precise calculations.

Do not round the score before applying the eligibility threshold.

---

## F08 — sections 23,24,25

## 23. Final approved eligibility policy

There are no mandatory skill restrictions.

No individual technical skill may independently disqualify a candidate.

Eligibility is determined by weighted competency coverage.

```text
ELIGIBLE =
    AI_MATCH_SCORE > 50
    OR
    DEVOPS_MATCH_SCORE > 50
```

Exactly 50% is not eligible. The unrounded backend comparison is authoritative.

A candidate qualifies if either profile exceeds 50%.

A candidate exceeding 50% in both profiles qualifies for both.

A candidate qualifying for both profiles takes only one assessment.

Do not combine AI Engineering and DevOps scores into a single average.

### Example decisions

| AI score | DevOps score | Decision |
|---:|---:|---|
| 85 | 30 | Eligible for AI Engineering |
| 25 | 76 | Eligible for DevOps |
| 75 | 85 | Eligible for both |
| 55 | 45 | Eligible for AI Engineering |
| 50 | 50 | Rejected |
| 50.01 | 40 | Eligible for AI Engineering |
| 49 | 45 | Rejected |

### Uncertainty-aware matching

Do not automatically reject candidates when extraction quality is inadequate.

Calculate lower and upper coverage bounds when relevant skill evidence is uncertain.

- Lower bound: confirmed positive skill evidence.
- Upper bound: confirmed evidence plus plausible unresolved evidence.

Accept if at least one profile's lower bound exceeds 50%.

Finally reject only when both profile upper bounds are at or below 50% and extraction quality is adequate.

If uncertainty crosses the threshold:

- Reprocess where appropriate.
- Resolve extraction uncertainty.
- Request a clearer supported resume if necessary.

Technical failures must not be treated as recruitment rejections.

The coverage bounds describe identified resume evidence, not verified candidate proficiency.

---

## 24. Rejected candidate privacy

D042 permits only a limited record of candidate name, email, identified skills, independent match percentages, reason and UTC rejection/expiry timestamps for 30 calendar days. Remove expired records on startup and periodically. Keep aggregate counts after expiry. Delete the temporary account, session, original PDF and full extraction. Never retain identity subjects, passwords or tokens in rejection records.

Delete temporary information after final rejection.

Ensure rejected candidate information is not accidentally retained in:

- Application logs.
- Error traces.
- Browser storage.
- Debug output.
- Monitoring systems.
- Temporary files.
- Database records.
- Backups.
- Reverse proxy logs.

Display a generic message:

"Thank you for your interest! We appreciate the time you have taken to apply for this opportunity. We wish you all the best in your professional journey."

Do not expose internal matching percentages or rejection thresholds.

### Rejection counter reliability

Prevent duplicate increments within an active operation.

Recognize the architectural limitation:

Exactly-once rejection counting across arbitrary crashes and retries cannot be guaranteed using only aggregate counters and volatile session information.

Document this trade-off.

Do not introduce persistent candidate identifiers to solve this problem without approval.

Propose privacy-preserving operation identifiers only if necessary, and obtain approval before storing them.

Application-level deletion must not be described as guaranteed forensic erasure.

---

## 25. Accepted candidate persistence

Persist candidate information only after eligibility is established.

Store:

- Candidate account.
- Google subject identifier.
- Candidate personal information.
- Original resume.
- Structured extraction results.
- Normalized technical skills.
- Work experience.
- Education.
- Certifications.
- Achievements.
- AI Engineering matching result.
- DevOps Engineering matching result.
- Recruitment profile eligibility.
- Assessment information.

Database persistence and filesystem persistence must be coordinated.

Because SQLite transactions and filesystem operations are not inherently atomic together, implement a recoverable persistence protocol.

Consider:

- File staging.
- Atomic filesystem rename where supported.
- Database transactions.
- Compensating cleanup.
- Startup reconciliation.
- Orphan file detection.
- Incomplete record detection.

Do not permit assessment access until candidate activation is durable and consistent.

---

## F09 — sections 26,27

## 26. Common assessment requirements

Both recruitment profiles must use exactly the same assessment questions.

Approved requirements:

- Exactly 20 predefined multiple-choice questions.
- Same question content for every candidate.
- Same answer options.
- Same answer keys.
- Randomized question order for each new assessment.
- Answer option order remains unchanged.
- Assessment duration: 15 minutes.
- One common question bank.
- One assessment for candidates qualifying for both roles.

The user will provide the actual questions, answer options, and correct answers.

Do not generate production assessment questions without approval.

Suggested common topics:

- Python.
- Programming fundamentals.
- Linux.
- Operating systems.
- Networking.
- Git.
- Docker.
- APIs.
- HTTP.
- Logical problem-solving.
- Software engineering fundamentals.

These topics are recommendations, not finalized question content.

---

## 27. Question bank

Maintain a versioned question bank.

Each question contains:

- Question ID.
- Question text.
- Answer options.
- Correct answer.
- Marks.
- Topic.
- Question bank version.
- Active status.

Validate:

- Exactly 20 active questions in the approved bank.
- Unique question identifiers.
- Valid answer options.
- Valid correct answer reference.
- Valid marks.
- No missing question content.

Do not expose correct answers through candidate APIs.

Persist a question and answer-key snapshot for each assessment.

Changing the question bank must not change an existing assessment or historical result.

Use server-side Fisher-Yates shuffling or an equivalent unbiased shuffle.

Persist assigned question order.

Refreshing or reopening an existing assessment must not reshuffle its questions.

---

## F10 — sections 28,29,30,35

## 28. Assessment lifecycle

Use a server-authoritative state machine.

Proposed states:

- ELIGIBLE
- READY
- IN_PROGRESS
- SUBMITTED
- AUTO_SUBMITTED
- EVALUATED
- COMPLETED

Define allowed state transitions.

Reject invalid transitions.

Persist:

- Assessment ID.
- Candidate ID.
- Question bank version.
- Assigned question order.
- Start timestamp.
- Expiration timestamp.
- Submission timestamp.
- Submission reason.
- Current state.
- Violation count.
- Completion timestamp.

The frontend must never determine authoritative assessment state.

---

## 29. Assessment timer

Duration: 900 seconds.

The backend determines:

- Start time.
- Expiration time.
- Remaining time.
- Whether answers are accepted.
- Whether submission is required.

The frontend countdown is only a visual representation of backend-authoritative time.

Changing the device clock must not extend the assessment.

Refreshing the page must not reset the timer.

Logging out and logging in again must not reset the timer.

Network disconnection must not pause the timer.

Persist assessment deadlines.

After backend restart, recover existing assessment deadlines.

Use a backend expiration mechanism so an assessment is automatically submitted even when the candidate closes the browser.

Enforce deadlines during every answer-saving and submission operation.

---

## 30. Assessment answer auto-save

Automatically save every answer selection and modification.

Validate:

- Candidate authentication.
- Assessment ownership.
- Assessment state.
- Assigned question ID.
- Valid answer option.
- Deadline.
- Request revision or ordering.

Use durable database persistence.

Acknowledge an answer as saved only after successful persistence.

Prevent stale requests from overwriting newer answers.

Provide frontend indicators:

- Saving.
- Saved.
- Save failed.
- Retrying.

Restore previously saved answers after refresh.

Do not rely solely on browser local storage.

Handle network failure with bounded retry while time remains.

Answers not successfully received and persisted before the authoritative deadline must not be silently treated as saved.

---

## 35. Candidate frontend pages

Implement:

1. Google SSO login page.
2. Resume upload page.
3. Resume processing page.
4. Assessment instructions page.
5. Assessment page.
6. Assessment submission processing page.
7. Thank-you page.

Assessment page must include:

- Countdown timer.
- Current question.
- Answer options.
- Previous question.
- Next question.
- Question navigation.
- Answered count.
- Unanswered count.
- Auto-save status.
- Warning messages.
- Submit button.

Provide:

- Responsive layouts.
- Accessible controls.
- Loading states.
- Error states.
- Empty states.
- Consistent design.
- Clear navigation.

Use React, TypeScript, and Tailwind CSS.

Do not introduce unnecessary frontend libraries.

---

## F11 — sections 31

## 31. Assessment restrictions and violation policy

Implement browser-based restrictions using native browser APIs.

Do not introduce an unspecified anti-cheating library.

Under D049 monitor only active assessment attempts. Count the following actions.

- Right-click or context menu.
- Copy or paste, including keyboard shortcuts.
- Switching away from the visible assessment tab.

Block the context menu and clipboard events. A browser cannot prevent a tab change. Record the transition to hidden once, without adding another warning for blur or fullscreen changes. Preserve server-side tab ownership as a separate access check. Cut, print, save and source shortcuts and leaving fullscreen do not count.

### Approved cumulative violation policy

All qualifying violations contribute to one shared counter.

Do not maintain separate warning allowances for different violation types.

```text
Violation 1:
    Persist violation.
    Display first warning.

Violation 2:
    Persist violation.
    Display second warning.

Violation 3:
    Persist violation.
    Display third and final warning.
    Automatically submit the assessment.
```

Example:

- First violation: right-click.
- Second violation: copy attempt.
- Third violation: tab switch.
- Result: automatic submission.

The third violation must trigger backend-authoritative submission without waiting for the candidate to acknowledge the warning.

Persist:

- Assessment ID.
- Violation type.
- Timestamp.
- Sequence number.
- Warning number.
- Action taken.

Deduplicate browser events representing the same underlying action.

Do not count both blur and visibilitychange as separate violations for the same tab switch.

Refreshing the browser must not reset the counter.

Ordinary network failures, operating system interruptions, and technical failures must not automatically be treated as cheating.

Define accessible and predictable restriction behavior.

### Browser security limitations

Document that browser restrictions cannot reliably prevent:

- Operating system shortcuts.
- External devices.
- Screenshots.
- Developer tools.
- Modified browsers.
- Virtual machines.
- External assistance.
- All possible tab-switching methods.

Browser telemetry is untrusted and does not independently prove cheating.

Do not describe this system as completely cheat-proof.

---

## F12 — sections 32,33,34

## 32. Assessment submission

Support:

- Manual submission.
- Automatic submission when time expires.
- Automatic submission after the third cumulative violation.

Submission must be:

- Server-authoritative.
- Transactional.
- Idempotent.
- Concurrency-safe.

Prevent duplicate submissions.

Prevent duplicate assessment results.

Reject late answer modifications.

Resolve races between:

- Answer saving and submission.
- Manual submission and automatic submission.
- Timer expiration and violation-triggered submission.
- Multiple simultaneous submission requests.

Use only durably saved answers for score calculation.

If the backend crashes during submission, recover the assessment consistently.

Do not silently lose assessment answers or completed results.

---

## 33. Assessment scoring

Proposed initial scoring configuration:

- Correct answer: 1 mark.
- Incorrect answer: 0 marks.
- Unanswered question: 0 marks.
- Negative marking: disabled.
- Maximum score: 20 marks.

Obtain approval before finalizing scoring.

Persist:

- Total questions.
- Answered questions.
- Unanswered questions.
- Correct answers.
- Incorrect answers.
- Obtained marks.
- Maximum marks.
- Assessment percentage.
- Assessment duration.
- Submission reason.
- Completion timestamp.

Do not combine resume matching percentages and assessment scores into an arbitrary final recruitment score.

Do not invent an assessment passing threshold.

Assessment completion and final hiring selection are different concepts.

---

## 34. Candidate completion page

After successful assessment evaluation and durable result persistence, display:

"Thank you! Your assessment has been successfully submitted. We appreciate your time and interest. Our recruitment team will review your application and get in touch regarding the next steps."

Candidates must not see:

- AI Engineering matching percentage.
- DevOps Engineering matching percentage.
- Internal competency weights.
- Internal skill matching details.
- Assessment score.
- Correct answers.
- Candidate rankings.
- Other candidate information.

Do not send restricted information to the frontend and merely hide it visually.

Enforce restrictions at the API level.

---

## F13 — sections 36,37

## 36. Administrator dashboard

Create a separate protected administrator dashboard.

The dashboard must contain exactly four primary statistics cards:

1. Total Candidates.
2. Resumes Uploaded.
3. Accepted Candidates.
4. Rejected Candidates.

### Total Candidates

```text
Total Candidates =
    Accepted Candidates + Rejected Candidates
```

Do not count:

- Authentication-only sessions.
- Pending uploads.
- Technical processing failures.
- Invalid document uploads as recruitment rejections.
- Eligible candidates who have not completed the assessment.

### Resumes Uploaded

Count successfully received uploads according to the approved durable upload acknowledgment policy.

Do not count interrupted uploads or duplicate retries of the same operation.

A new intentional upload may increment the upload count.

An uploaded document later determined invalid may count as an upload without counting as a rejected candidate.

### Accepted Candidates

Count distinct candidates who:

- Qualified for at least one recruitment profile.
- Completed the assessment.
- Have a durably stored assessment result.

A candidate qualifying for both roles must count only once.

Manual and automatic submissions count after successful evaluation and completion.

A completed assessment with zero marks still counts as accepted under the current operational definition.

Accepted does not mean hired or selected for employment.

### Rejected Candidates

Count final resume eligibility rejection operations.

Maintain aggregate count only.

Do not display rejected candidate personal details or individual cards.

### Role-based breakdown

Within the accepted candidate section, provide:

- AI Engineering only.
- DevOps Engineering only.
- Both roles.

Avoid double-counting candidates.

Document that the total combines distinct accepted candidates and aggregate rejection attempts, and therefore does not necessarily represent unique people.

---

## 37. Administrator candidate cards

When the administrator opens Accepted Candidates, display individual candidate cards.

Each card may contain:

- Candidate name.
- Email.
- Primary technical skills.
- AI Engineering matching percentage.
- DevOps Engineering matching percentage.
- Eligible recruitment profiles.
- Assessment score.
- Assessment completion date.
- View Details action.

Support:

- Search.
- Pagination.
- Role filtering.
- Approved sorting options.

Candidate detail page must contain:

- Personal information.
- Original resume.
- Work experience.
- Education.
- Technical skills.
- Certifications.
- Achievements and awards.
- Both profile matching results.
- Competency group coverage.
- Supporting evidence.
- Unmatched skills.
- Uncertain skills.
- Assessment questions.
- Candidate answers.
- Correct answers.
- Marks.
- Assessment percentage.
- Assessment duration.
- Submission reason.
- Violation history.

Protect every administrator API independently.

Frontend route protection is not sufficient authorization.

---

## F14 — sections 40,41,42,43,44

See non-functional-requirements.md sections 40–44.

D035 resolves F03 file size and page count to 5,000,000 bytes and ten pages.


## D040 additions — Manual role-based account access

- Candidates may register with a display name, email address and password, or authenticate with Google OAuth.
- Public registration always assigns the candidate role. A submitted role value cannot grant administrator privileges.
- Administrators use the same manual login endpoint but are provisioned by the system owner through backend environment configuration.
- Passwords are salted scrypt hashes. Raw passwords are never persisted.
- Role authorization is enforced server-side for candidate and administrator endpoints.
- State-changing candidate actions require the configured Origin and session CSRF token.
- A rejected application deletes its temporary candidate account and resume; aggregate rejection statistics are retained without a candidate identifier.

D050 permits an eligible owner to review selected extracted details and both role percentages before the first attempt. Rejection messages and assessment result privacy remain unchanged.
