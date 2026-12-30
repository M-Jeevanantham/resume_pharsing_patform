# Resume Intelligence & Skill Assessment System

A runnable local recruitment portal with candidate registration, Google OAuth, PDF resume screening, evidence-based skill matching, a common timed assessment, and a role-protected administrator dashboard.

## Everyday startup on this laptop

Double-click **start.cmd** in the project folder. Leave both windows open. Once the backend says "Application startup complete" and the frontend is ready, open [http://localhost:5176](http://localhost:5176). Use Ctrl+C in each server window to stop it.

The shortcut skips occupied ports (8016 and 5176). If a different program owns a port, check that program before retrying. Run `.\start.cmd --check` from the project root for a dry run. The setup and manual commands below still work.

## Live backend logs

Double-click **logs.cmd** in the project folder. It shows the latest 100 Ubuntu application events and follows new ones across rotation. Ctrl+C closes the viewer without stopping the servers. If the file does not exist yet, start the backend and leave the viewer open. The backend terminal also prints these events.

Use the **X-Request-ID** response header in your browser's Network tab to find the matching id in the log. Each completed HTTP request records UTC time, severity, ID, method, registered route, response status, elapsed milliseconds and a cause code. A dash for the ID indicates a service or background event. UNMATCHED hides unknown URLs. A failed stream can have a successful header status and a RESPONSE_FAILED cause.

- INFO covers successful requests and normal redirects.
- WARNING includes denied access, validation failures, rate limits and failed OAuth callbacks.
- ERROR covers server, storage and streaming failures. LOG_FILE_UNAVAILABLE or LOG_WRITE_FAILED means to check the terminal and storage permissions.
- Google errors shown before returning to this application are visible only at Google. Vite connection failures appear in the frontend terminal.

Ubuntu stores files in `~/.local/share/ri-screening/storage/logs/`. The native Windows backend uses `backend/storage/logs/`. The active file is app.log. Its three most recent backups are app.log.1 through app.log.3, each approximately 5 MiB maximum. To read the Ubuntu history from PowerShell, run

```powershell
wsl.exe -d Ubuntu-26.04 --exec bash -c 'cd ~/.local/share/ri-screening/storage/logs && for f in app.log.3 app.log.2 app.log.1 app.log; do if test -f "$f"; then cat "$f"; fi; done'
```

Keep the files private. Application logs exclude request and response content, raw paths, query strings, credentials, user identifiers and exception text. Leave raw Uvicorn access logging disabled.

## What is included

The project has a foundation (00) and 14 feature phases (01 through 14). See [the latest completion review](docs/COMPLETION_REVIEW.md) for verification and remaining gaps.

| Phase | Implemented capability |
|---|---|
| 00 | Project foundation and configuration |
| 01 | Google OAuth and manual email/password authentication |
| 02 | SQLite persistence and role-aware accounts |
| 03 | Private PDF upload, size/page limits and idempotent receipt |
| 04 | PDF validation and resume classification |
| 05 | Resume information extraction using PyMuPDF and deterministic patterns |
| 06 | Context rules, alias deduplication and uncertain fuzzy hints |
| 07 | Separate AI Engineering and DevOps GWSC matching |
| 08 | Strict eligibility decision and rejected-applicant cleanup |
| 09 | Versioned 20-question sample bank and immutable attempt snapshots |
| 10 | Persisted question order, answers and 15-minute server deadline |
| 11 | Shared three-warning limit for right-click, copy/paste and tab changes |
| 12 | Automatic/manual submission and one-mark-per-correct scoring |
| 13 | Admin dashboard, candidate matching results and resume access |
| 14 | Worker quotas, throttles, recovery drills and private paired backup tools |

This is a functional local MVP, not a production-certified hiring system. The extraction and skill recognition are deterministic and English-oriented. They do not use OCR or a large language model. Review the limitations below before using real candidate data.

## Roles and authentication

- **Candidate:** can register manually with name, email and password, or sign in with Google OAuth. Candidate registration always creates the `candidate` role.
- **Administrator:** can sign in manually. Admin accounts are provisioned by the application owner using `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `backend/.env`. Public registration cannot create an administrator account.
- Google OAuth accounts are created as candidates on first successful OAuth callback.
- Passwords are stored as salted scrypt hashes. Raw passwords are never stored.
- Sessions use HttpOnly cookies and a 24-hour in-memory session. Restarting the backend invalidates active sessions.
- Manual accounts and accepted applications are stored separately. When an application is rejected, the temporary account and resume are deleted. A limited record remains for 30 calendar days under D042. Aggregate rejection statistics survive expiry.

## Run with spaCy in Ubuntu on Windows

Use Ubuntu-26.04 in WSL with Python 3.14 and venv support. Keep Smart App Control on. Use the backend/.env and frontend dependency instructions below. On a fresh installation run `wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh setup` once from the project root. The Linux environment on this laptop is already installed.

Run these commands in separate PowerShell terminals at the project root.

```powershell
wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh serve
```

```powershell
npm.cmd --prefix frontend run dev -- --config vite.wsl.config.ts
```

Open [http://localhost:5176](http://localhost:5176) using that exact hostname for origin checks. Vite forwards API requests to Ubuntu on loopback port 8016. Stop each process with Ctrl+C. Run `wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test` for the model and backend checks.

The launcher requires the English model before serving. It reads the same backend/.env for credentials and overrides APP_ORIGIN for this process only. Google sign-in needs `http://localhost:5176/api/v1/auth/google/callback` registered on the Google web client. The private database and PDFs live under `~/.local/share/ri-screening/storage` in Ubuntu. Existing Windows records stay separate. Use synthetic data for development.

## Local setup (Windows PowerShell)

Use Python 3.14 and Node.js 24. This workspace has a verified local interpreter at `backend/.checks/.venv/Scripts/python.exe`. The original bundled virtual environment references a missing Python installation. Skip environment creation when using the verified interpreter. From the project root:

```powershell
if (!(Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Edit `backend\.env`:
- Set `ADMIN_EMAIL` to the administrator email.
- Replace `ADMIN_PASSWORD` with a unique password of at least 12 characters.
- Optionally add Google OAuth credentials (instructions below).

Install backend dependencies:

```powershell
py -3.14 -m venv backend\.checks\.venv
backend\.checks\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.checks\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
backend\.checks\.venv\Scripts\python.exe -m pip check
```

Phase 06 uses spaCy 3.8.21 and RapidFuzz 3.14.7. The English model wheel is locked to its official release hash. Windows Application Control on this computer prevents spaCy from loading a native library. The service emits PHRASE_MATCHER_UNAVAILABLE and uses the tested deterministic matcher with RapidFuzz. Do not disable security controls.

Install frontend dependencies:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

Run the backend in terminal 1:

```powershell
backend\.checks\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Run the frontend in terminal 2:

```powershell
npm.cmd --prefix frontend run dev
```

Open http://127.0.0.1:5173/.

The Vite development server proxies `/api` to `http://127.0.0.1:8000`. Keep the backend to one worker because sessions are held in memory. The database and accepted resumes are created under `backend/storage/` on first startup. Do not delete that directory while the application is running.

## First administrator login

1. Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `backend/.env` before the first backend startup.
2. Start the backend. The first administrator is created if the email does not already exist.
3. Use the administrator email and password on the same sign-in page as candidates.
4. If an administrator already exists, changing the environment password does not automatically rotate the stored password. Use a controlled database administration procedure to rotate it.

Never commit `backend/.env`, the SQLite database, uploaded resumes, or accepted-resume storage.

## Google OAuth setup (optional)

1. Create a Google Cloud project and configure the OAuth consent screen.
2. Create an OAuth client of type **Web application**.
3. Keep both exact addresses in the same web client under **Authorized redirect URIs** for this laptop. Save the change without replacing the Windows entry.

   - Windows `http://127.0.0.1:5173/api/v1/auth/google/callback`
   - Ubuntu `http://localhost:5176/api/v1/auth/google/callback`

4. Copy the client ID and secret into `backend/.env`:

```dotenv
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
```

5. Restart the backend if credentials changed. For a Google Cloud redirect-only change, retry **Continue with Google** from the corresponding local address.

Manual registration and login work without Google credentials. Never put Google secrets in `frontend/.env`.

## Candidate workflow

1. Register as a candidate or sign in with Google.
2. Upload a PDF resume (maximum 5,000,000 bytes and 10 pages).
3. The backend validates and classifies the PDF.
4. Resume fields and normalized skills are extracted.
5. The candidate is matched independently to AI Engineering and DevOps Engineering.
6. A score strictly greater than 50% in either profile qualifies the candidate. Exactly 50% does not qualify.
7. An eligible candidate receives one common 20-question assessment, regardless of whether one or both profiles qualify.
8. Read the instructions and press Start to begin the 15-minute timer. Answers save on selection. The backend recovers overdue attempts even after a browser closes.
9. Three recorded violations trigger submission. Manual submission and deadline expiry also submit the assessment.

Eligible candidates see their own extracted details, skills and AI Engineering and DevOps Engineering percentages before starting their first attempt. Exam marks and answer keys remain private.

During an exam the browser blocks right-click and copy/paste and reports leaving the visible tab. Repeated actions count. The third warning submits saved answers automatically. Losing focus alone, leaving fullscreen or disconnecting adds no warning. Browsers cannot prevent tab switching and may also report a hidden page when the window is minimized. Delivery requires connectivity. The admin dashboard shows recorded warnings in candidate details.

Rejected applications retain only a limited 30-calendar-day candidate record. Expired records are removed automatically at startup and during backend cleanup. The administrator dashboard provides real overview, candidate, rejection, assessment-result and proctoring-report views.

## Matching configuration

The two independent profiles each total 100 points. A matched normalized skill contributes its configured weight once. The implementation uses these initial weights, approved for this sample version:

**AI Engineering**

| Competency group | Skills and weights |
|---|---|
| Programming | Python 20, Java 5, JavaScript 5 |
| ML fundamentals | Machine Learning 15, Deep Learning 15 |
| Frameworks | TensorFlow 10, PyTorch 10 |
| Data | Pandas 8, NumPy 7, SQL 3 |
| Engineering | Git 1, REST API 1 |

**DevOps Engineering**

| Competency group | Skills and weights |
|---|---|
| Systems | Linux 12, Networking 8, Security 5 |
| Cloud | AWS 10, Azure 7, GCP 3 |
| Containers | Docker 12, Kubernetes 8 |
| Automation | CI/CD 8, Jenkins 4, Terraform 8 |
| Programming | Python 7, Bash 3 |
| Collaboration | Git 5 |

These are starter weights, not validated labor-market criteria. Adjust them with a documented review before real recruitment use. The local matcher deduplicates aliases and filters explicit negation, interest and learning cues. If possible claims could change a negative eligibility decision, the portal requests clearer evidence. Rules are English-oriented and do not verify proficiency.

## Assessment bank and scoring

The repository includes a **sample** common question bank of exactly 20 multiple-choice questions. Each question has four options. The question order is randomized and persisted per candidate; option order remains fixed. Scoring is one mark per correct answer, for a maximum of 20. Answer keys are server-side and are not returned to candidates.

The sample questions are generic screening questions, not a professionally validated assessment. Replace or approve the bank before real hiring.

## Verification

Run:

```powershell
backend\.checks\.venv\Scripts\python.exe backend\check_auth.py
backend\.checks\.venv\Scripts\python.exe backend\check_validation.py
backend\.checks\.venv\Scripts\python.exe backend\check_extraction.py
backend\.checks\.venv\Scripts\python.exe backend\check_upload.py
backend\.checks\.venv\Scripts\python.exe backend\check_db.py
backend\.checks\.venv\Scripts\python.exe backend\check_fullstack.py
backend\.checks\.venv\Scripts\python.exe backend\check_recovery.py
backend\.checks\.venv\Scripts\python.exe backend\check_performance.py
backend\.checks\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend run build
```

`check_fullstack.py` uses a temporary SQLite database and a synthetic PDF. It checks manual candidate registration/login, role denial, upload, PDF validation, extraction, eligibility, the 20-question assessment, answer persistence, submission, administrator bootstrap/login and dashboard access.

The production build, seven regression checks and timing harness passed on 2026-12-25. The UI uses local shadcn/ui Button, Input and Card adaptations in `frontend/src/components/ui`. Run the optional synthetic browser smoke test after building with Chrome or Edge installed.

```powershell
Push-Location frontend
node check_ui.mjs
Pop-Location
```

Validation and extraction share one worker PDF open after the separate admission check. The worker uses a private 4 MiB memory channel. Only selected values reach the existing accepted-applicant record. Project text stays temporary. See [verification notes](docs/MAINTENANCE_2026-12-24.md).

## Important limitations and production checklist

- Resume extraction uses deterministic regex/section patterns. Scanned PDFs, OCR, unusual layouts, multilingual resumes and nuanced employment timelines are not fully supported.
- Skill matching measures textual evidence only. It is not a competency test or a fair automated hiring decision.
- The sample profile weights and question bank need expert validation.
- Sessions are in-memory and require one backend worker. Restarting the backend logs users out.
- Windows PDF children use memory, CPU and elapsed-time limits. These quotas do not isolate filesystem or network access.
- There is no password reset, email verification, MFA, account recovery, candidate self-service deletion or admin UI for editing question banks/weights.
- Admin bootstrap is environment-based. Protect `.env` and rotate credentials using a controlled process.
- The application is intended for local development. Before production, add HTTPS, a production session store, deployment-wide rate limiting, account recovery, security monitoring, production recovery drills, malware scanning, process isolation, privacy/legal review, accessibility testing and independent penetration testing.
- PyMuPDF licensing must be reviewed for the intended distribution and deployment model.

## Troubleshooting

- If port 5173 or 8000 is busy, stop the conflicting process or update the Vite proxy and `APP_ORIGIN` consistently.
- If manual login fails, verify the email and password and confirm the backend is running.
- If Google sign-in is unavailable, manual login remains available. For OAuth, verify the redirect URI exactly and check the backend clock.
- If PDF validation fails, export a selectable-text PDF with no password, up to 10 pages and up to 5 MB.
- If the database is locked, stop duplicate backend instances and restart the single local worker.


## Phase alignment

See [completion evidence](docs/COMPLETION_REVIEW.md), [the phase inventory](docs/PHASE_COMPLETION.md) and [the private recovery procedure](docs/RECOVERY.md). The four dashboard totals count completed candidates, cumulative final rejection attempts, their sum and uploads. Expiration of a limited record does not decrement totals. A pending assessment does not count as accepted.

## Local PDF performance

On startup the backend starts four isolated page counters. Each reads one path and exits before replacement. Allow memory for four idle Python/PyMuPDF processes. Startup and rapid bursts can take longer than the measured warm checks. Existing servers load the update on their next normal backend restart. Finish assessments before restarting because sessions are in memory. See [measurements](docs/COMPLETION_REVIEW.md).

## Resume extraction

Use an English PDF with selectable text. Clear section headings and one job per entry improve extraction. For example, use "Software Engineer at Example Labs" followed by "Jan 2021 - Mar 2023" and bullet points. Inline lists such as "Technical Skills: Python, Docker" and profile links without a URL scheme are supported. Education entries can include degree, institution, specialization, dates and CGPA. Extraction recognizes patterns and can miss or misinterpret unusual layouts. Scan-only PDFs require a text version. Updated rules apply to new uploads. Existing applications are unchanged.

The name parser recognizes compact initials such as R.K. Example and Example.K in a personal header. For ambiguous layouts, use a separate line beginning with Full name: followed by the full name. Existing saved applications retain their original extraction.

## Google account names

The greeting uses the signed-in account name. If you previously saw Hello, Google, sign out and sign in with Google again. Sign-in now requests profile access. A name from the validated Google identity replaces the old placeholder for the same candidate. If unavailable, the portal displays Welcome. There is no need to upload the resume again or repeat a completed assessment.
