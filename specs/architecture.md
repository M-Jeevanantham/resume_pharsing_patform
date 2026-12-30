# Architecture and dependency policy

Target only. One application worker owns temporary identities. Bound CPU work in isolated child processes without session access. Keep database transactions short and reconcile private files on startup. No worker, storage or session layer is active in Phase 00.

## 5. Approved technology stack

### Frontend

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- HTML5.
- CSS3.
- Browser-native APIs.

### Backend

- Python.
- FastAPI.
- Uvicorn.
- REST API architecture.
- Pydantic.
- AsyncIO.
- Multiprocessing where appropriate.

### Database

- SQLite.
- SQLAlchemy.
- Alembic.

### Authentication

- Google OAuth 2.0.
- OpenID Connect.
- Google SSO.
- Application JWT-based sessions.
- Secure HttpOnly cookies.

### Resume intelligence

- PyMuPDF.
- spaCy for the later skill-recognition phase; not required in Phase 05.
- Regular expressions.
- RapidFuzz.
- Dictionary-based skill recognition.
- Context-aware skill normalization.
- Layout-aware information extraction.

### Matching algorithm

- Grouped Weighted Skill Coverage (GWSC).
- Uncertainty-aware eligibility evaluation.

### Storage

- Private local file storage.
- Temporary resume storage.
- Accepted candidate resume storage.

### Architecture

- Modular monolith.
- Feature-based modules.
- Separation of concerns.
- Versioned REST APIs.
- Server-authoritative business rules.

Do not introduce microservices unless explicitly approved.

---


## 6. Approved libraries

### Frontend libraries

- react
- react-dom
- typescript
- vite
- react-router-dom
- axios
- @tanstack/react-query
- react-hook-form
- zod
- @hookform/resolvers
- react-dropzone
- tailwindcss
- @tailwindcss/vite
- lucide-react
- Local shadcn/ui Button, Input and Card source adaptations under D044. No additional package dependencies.

### Backend libraries

- fastapi
- uvicorn
- pydantic
- pydantic-settings
- python-multipart
- email-validator
- PyJWT
- authlib
- httpx
- sqlalchemy
- alembic
- pymupdf
- filetype
- spacy
- rapidfuzz
- phonenumbers
- dateparser

### spaCy language model

- en_core_web_sm for the later skill-recognition phase; not required in Phase 05 (D039).

### Python standard libraries

Use standard libraries where appropriate:

- re
- json
- pathlib
- os
- shutil
- tempfile
- uuid
- secrets
- hashlib
- datetime
- time
- decimal
- collections
- unicodedata
- random
- asyncio
- multiprocessing
- concurrent.futures
- logging
- sqlite3

Do not install unnecessary dependencies.

Verify dependency compatibility before installation.

Pin compatible dependency versions and maintain lockfiles where applicable.

Review PyMuPDF licensing before production distribution or deployment.

Do not introduce testing frameworks or additional dependencies without approval. Verification and acceptance criteria are nevertheless mandatory.

---


## 7. Explicit technology exclusions

Do not use the following as application infrastructure or dependencies without explicit approval:

- OpenAI APIs.
- Gemini APIs.
- External LLM APIs.
- External resume parsing services.
- LangChain.
- LangGraph.
- Vector database infrastructure.
- PyTorch.
- TensorFlow.
- GPU processing.
- CUDA.
- Custom AI model training.
- OCR engines.
- Tesseract.
- PostgreSQL.
- MongoDB.
- Redis.
- Celery.
- Kafka.
- Microservices.
- Password-based authentication outside the D040 exception for manual accounts.

These exclusions apply to the application's implementation stack.

They do not prevent the system from recognizing these technologies as candidate skills.

For example, PyTorch and Kubernetes can be recognized in resumes without installing them as application dependencies.

---


## 11. Project architecture

Use the following logical architecture:

Frontend:

- Candidate interface.
- Administrator interface.
- Authentication module.
- Resume upload module.
- Assessment module.
- Completion module.

Backend:

- Authentication.
- Authorization.
- Candidate lifecycle.
- Resume file management.
- Resume validation.
- Resume classification.
- Information extraction.
- Skill recognition.
- Skill normalization.
- Profile matching.
- Eligibility evaluation.
- Assessment management.
- Violation management.
- Score evaluation.
- Recruitment statistics.
- Administration.
- Privacy enforcement.
- Cleanup.
- Recovery.
- Observability.

Infrastructure:

- SQLite database.
- Private filesystem.
- Bounded resume-processing worker pool.
- Database-backed assessment expiration processing.

These are logical modules within one application, not separate microservices.

---

## D046 local operations

The project environment pins spaCy 3.8.21, en_core_web_sm 3.8.0 and RapidFuzz 3.14.7 for F06 only. The tokenizer may use blank English if the trained package is unavailable. A blocked native runtime emits PHRASE_MATCHER_UNAVAILABLE and retains existing deterministic exact matching and uncertain fuzzy hints. Record the degraded path explicitly. Single-worker volatile session and lease ownership require a single service process. See ../docs/RECOVERY.md.
