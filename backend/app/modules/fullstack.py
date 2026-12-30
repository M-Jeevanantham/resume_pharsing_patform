from __future__ import annotations
import os, re, sqlite3, hashlib, hmac, secrets, time, json, uuid
from app.core.diagnostics import log
from pathlib import Path
from datetime import datetime, timezone, timedelta
from app.db.engine import DATABASE, STORAGE_ROOT
from app.modules.assessment import snapshot as question_snapshot
from app.modules.storage import private_pdf, inventory
from app.modules.screening import (ALGORITHM_VERSION, PROFILE_VERSION, DICTIONARY_VERSION,
    claims, profile_report, valid_bank, valid_profile)
from fastapi import APIRouter, Request, Response, HTTPException
from pydantic import BaseModel, Field
from app.modules.auth.sessions import Session, SESSION_SECONDS, token

router = APIRouter(prefix="/api/v1")
DB_PATH = DATABASE
UPLOAD_ROOT = STORAGE_ROOT / "accepted_resumes"
SKILLS = {
 "scikit-learn":["scikit-learn","sklearn"], "llm":["llm","large language models"],
 "rag":["rag","retrieval-augmented generation"], "github actions":["github actions","github ci workflows"],
 "python":["python"], "java":["java"], "javascript":["javascript","js"], "typescript":["typescript","ts"],
 "react":["react","react.js"], "nodejs":["node.js","nodejs"], "sql":["sql","mysql","postgresql","sqlite"],
 "machine learning":["machine learning","ml"], "deep learning":["deep learning","dl"], "tensorflow":["tensorflow"],
 "pytorch":["pytorch"], "pandas":["pandas"], "numpy":["numpy"], "docker":["docker"], "kubernetes":["kubernetes","k8s"],
 "linux":["linux"], "aws":["aws","amazon web services"], "azure":["azure"], "gcp":["gcp","google cloud"],
 "ci/cd":["ci/cd","continuous integration"], "git":["git","github"], "terraform":["terraform"],
 "jenkins":["jenkins"], "networking":["networking","tcp/ip"], "security":["cybersecurity","security"],
 "bash":["bash","shell scripting"], "fastapi":["fastapi"], "django":["django"], "flask":["flask"], "html":["html"], "css":["css"],
 "rest api":["rest api","restful"], "mongodb":["mongodb"], "firebase":["firebase"]
}
AI_PROFILE = {
 "programming": {"python":20,"java":5,"javascript":5},
 "ml_fundamentals":{"machine learning":15,"deep learning":15},
 "frameworks":{"tensorflow":10,"pytorch":10},
 "data":{"pandas":8,"numpy":7,"sql":3},
 "engineering":{"git":1,"rest api":1}
}
DEVOPS_PROFILE = {
 "systems":{"linux":12,"networking":8,"security":5},
 "cloud":{"aws":10,"azure":7,"gcp":3},
 "containers":{"docker":12,"kubernetes":8},
 "automation":{"ci/cd":8,"jenkins":4,"terraform":8},
 "programming":{"python":7,"bash":3},
 "collaboration":{"git":5}
}
QUESTIONS = [
("Which Python structure stores unique values?","List","Set","Tuple","Dictionary","B"),
("Which SQL clause filters grouped results?","WHERE","ORDER BY","HAVING","LIMIT","C"),
("What does HTTP status 404 indicate?","Unauthorized","Not Found","Server Error","Redirect","B"),
("Which Git command creates a new branch?","git branch","git merge","git stash","git fetch","A"),
("What is the purpose of Docker?","Database indexing","Containerization","Load balancing only","Code formatting","B"),
("Which algorithm uses labeled training data?","Unsupervised learning","Reinforcement learning","Supervised learning","Clustering only","C"),
("What does an API provide?","A contract for software interaction","A physical network","A database backup","An operating system","A"),
("Which is a common Linux process inspection command?","grep","ps","chmod","touch","B"),
("What does CI in CI/CD mean?","Code Inspection","Continuous Integration","Container Isolation","Central Infrastructure","B"),
("Which data format is commonly used by REST APIs?","MP3","JSON","EXE","PNG","B"),
("What is Kubernetes primarily used for?","Container orchestration","Image editing","Relational querying","Version control","A"),
("Which Python keyword handles exceptions?","catch","except","error","rescue","B"),
("What does SQL JOIN do?","Deletes rows","Combines related rows","Encrypts a table","Creates a user","B"),
("Which cloud model provides virtual machines?","IaaS","SaaS","FaaS only","DaaS only","A"),
("What is a Docker image?","A running process","A template for containers","A source-control branch","A database row","B"),
("Which tool is commonly used for infrastructure as code?","Terraform","Figma","Postman","Jest","A"),
("What does DNS translate?","Domain names to IP addresses","HTML to CSS","SQL to JSON","Files to folders","A"),
("Which metric measures model classification correctness?","Accuracy","Latency","Throughput","Availability","A"),
("What is the purpose of a database index?","Improve lookup performance","Encrypt all data","Compress source code","Schedule jobs","A"),
("What does least privilege mean?","Everyone is admin","Only necessary permissions are granted","Passwords never expire","All data is public","B")
]
class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db=sqlite3.connect(DB_PATH, timeout=15, factory=ClosingConnection)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA busy_timeout=15000")
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS app_users(
          id TEXT PRIMARY KEY, email TEXT UNIQUE COLLATE NOCASE,
          display_name TEXT NOT NULL, password_hash TEXT, google_sub TEXT UNIQUE,
          role TEXT NOT NULL CHECK(role IN ('candidate','admin')),
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applicants(
          id TEXT PRIMARY KEY, user_id TEXT NOT NULL UNIQUE REFERENCES app_users(id),
          resume_path TEXT NOT NULL, extracted_json TEXT NOT NULL, skills_json TEXT NOT NULL,
          ai_score REAL NOT NULL, devops_score REAL NOT NULL, eligible_roles TEXT NOT NULL,
          status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS assessments(
          id TEXT PRIMARY KEY, applicant_id TEXT NOT NULL REFERENCES applicants(id),
          question_order TEXT NOT NULL, question_snapshot TEXT NOT NULL DEFAULT '[]',
          answers_json TEXT NOT NULL DEFAULT '{}',
          violations INTEGER NOT NULL DEFAULT 0, started_at REAL NOT NULL,
          deadline REAL NOT NULL, submitted_at REAL, score INTEGER, status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS stats(
          id INTEGER PRIMARY KEY CHECK(id=1), uploads INTEGER NOT NULL DEFAULT 0,
          rejected INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS rejected_applications(
          id TEXT PRIMARY KEY,
          candidate_name TEXT NOT NULL,
          candidate_email TEXT NOT NULL,
          identified_skills TEXT NOT NULL,
          ai_match_percentage REAL NOT NULL,
          devops_match_percentage REAL NOT NULL,
          rejection_reason TEXT NOT NULL,
          rejected_at TEXT NOT NULL,
          expires_at TEXT NOT NULL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_rejected_applications_email
          ON rejected_applications(candidate_email);
        CREATE INDEX IF NOT EXISTS idx_rejected_applications_expires
          ON rejected_applications(expires_at);
        INSERT OR IGNORE INTO stats(id) VALUES(1);
        """)
        # Additive migration for installations created by an earlier local MVP build.
        assessment_columns={row["name"] for row in db.execute("PRAGMA table_info(assessments)")}
        if "question_snapshot" not in assessment_columns:
            db.execute("ALTER TABLE assessments ADD COLUMN question_snapshot TEXT NOT NULL DEFAULT '[]'")
        assessment_columns={row["name"] for row in db.execute("PRAGMA table_info(assessments)")}
        if "submission_reason" not in assessment_columns:
            db.execute("ALTER TABLE assessments ADD COLUMN submission_reason TEXT")
        # A configured bootstrap admin is the only way to create the first admin.
        env_values={}
        env_file=Path(__file__).resolve().parents[2]/".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8-sig").splitlines():
                if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                    key,value=line.split("=",1); env_values[key.strip()]=value.strip()
        email=os.getenv("ADMIN_EMAIL",env_values.get("ADMIN_EMAIL","")).strip().lower()
        password=os.getenv("ADMIN_PASSWORD",env_values.get("ADMIN_PASSWORD",""))
        if email and password and "@" in email and len(password)>=12:
            existing=db.execute("SELECT id FROM app_users WHERE email=?",(email,)).fetchone()
            if not existing:
                db.execute("INSERT INTO app_users VALUES(?,?,?,?,?,?,?)",
                    (uuid.uuid4().hex,email,"Administrator",hash_password(password),None,"admin",now()))
    cleanup_rejected_applications()
    with connect() as db:
        state = inventory(db, UPLOAD_ROOT)
        if state["missing"] or state["unreferenced"]:
            log.warning("RESUME_RECONCILIATION_REQUIRED")


def cleanup_rejected_applications():
    cutoff=datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute("DELETE FROM rejected_applications WHERE expires_at <= ?",(cutoff,))
def now(): return datetime.now(timezone.utc).isoformat()
def hash_password(password:str)->str:
    salt=secrets.token_bytes(16)
    digest=hashlib.scrypt(password.encode(),salt=salt,n=2**14,r=8,p=1)
    return "scrypt$"+salt.hex()+"$"+digest.hex()
def verify_password(password:str, stored:str)->bool:
    try:
        _,salt_hex,digest_hex=stored.split("$")
        actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt_hex),n=2**14,r=8,p=1)
        return hmac.compare_digest(actual.hex(),digest_hex)
    except Exception: return False
def csrf_check(request, current):
    settings=request.app.state.settings
    if request.headers.get("origin") != settings.origin or not hmac.compare_digest(
        current.csrf, request.headers.get("x-csrf-token","")
    ): raise HTTPException(403,"Request verification failed.")
def user_for_subject(subject):
    with connect() as db:
        return db.execute("SELECT * FROM app_users WHERE google_sub=? OR id=?",(subject,subject)).fetchone()
def current_user(request):
    session=request.app.state.store.current(request)
    if not session: raise HTTPException(401,"Please sign in again.")
    user=user_for_subject(session.subject)
    if not user: raise HTTPException(401,"Account is unavailable. Please sign in again.")
    return session,user
class RegisterBody(BaseModel):
    name:str=Field(min_length=2,max_length=100)
    email:str=Field(min_length=5,max_length=254)
    password:str=Field(min_length=10,max_length=128)
    role:str="candidate"
class LoginBody(BaseModel):
    email:str=Field(min_length=5,max_length=254)
    password:str=Field(min_length=1,max_length=128)
def start_session(request,response,subject,role="candidate"):
    store=request.app.state.store
    store.purge()
    if len(store.sessions)>=2048: raise HTTPException(429,"Sign-in capacity is busy.")
    store.revoke(request)
    sid=token(); csrf=token()
    session=Session(subject,csrf,time.monotonic()+SESSION_SECONDS,role)
    store.sessions[sid]=session
    response.set_cookie("ri_session",sid,max_age=SESSION_SECONDS,httponly=True,
        secure=request.app.state.settings.secure,samesite="lax",path="/")
    return session
def ensure_google_user(subject: str, email: str | None = None, display_name: str = ""):
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT id, display_name FROM app_users WHERE google_sub=?", (subject,)).fetchone()
        if row:
            if display_name and row["display_name"].strip().casefold() in {"", "google candidate"}:
                db.execute("""UPDATE app_users SET display_name=?
                              WHERE id=? AND google_sub=? AND role='candidate' AND password_hash IS NULL""",
                           (display_name[:100], row["id"], subject))
            return row["id"]
        uid=uuid.uuid4().hex
        db.execute("INSERT INTO app_users VALUES(?,?,?,?,?,?,?)",
          (uid,email,display_name[:100],None,subject,"candidate",now()))
        return uid

@router.post("/auth/register")
def register(body:RegisterBody,request:Request,response:Response):
    email=body.email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): raise HTTPException(422,"Enter a valid email address.")
    if body.role != "candidate": raise HTTPException(403,"Administrator accounts can only be provisioned by the system owner.")
    if len(body.password)<10 or not re.search(r"[A-Za-z]",body.password) or not re.search(r"\d",body.password):
        raise HTTPException(422,"Password must be at least 10 characters and include a letter and a number.")
    with connect() as db:
        if db.execute("SELECT 1 FROM app_users WHERE email=?",(email,)).fetchone(): raise HTTPException(409,"An account with this email already exists.")
        uid=uuid.uuid4().hex
        db.execute("INSERT INTO app_users VALUES(?,?,?,?,?,?,?)",(uid,email,body.name.strip(),hash_password(body.password),None,"candidate",now()))
    session=start_session(request,response,uid)
    return {"authenticated":True,"role":"candidate","name":body.name.strip(),"csrf":session.csrf}
@router.post("/auth/login")
def login(body:LoginBody,request:Request,response:Response):
    email=body.email.strip().lower()
    with connect() as db: user=db.execute("SELECT * FROM app_users WHERE email=?",(email,)).fetchone()
    if not user or not user["password_hash"] or not verify_password(body.password,user["password_hash"]):
        raise HTTPException(401,"Email or password is incorrect.")
    session=start_session(request,response,user["id"],user["role"])
    return {"authenticated":True,"role":user["role"],"name":user["display_name"],"csrf":session.csrf}
@router.get("/auth/me")
def me(request:Request):
    session,user=current_user(request)
    return {"authenticated":True,"role":user["role"],"name":user["display_name"],"email":user["email"],
            "csrf":session.csrf,"remainingSeconds":max(1,int(session.expires-time.monotonic()))}
@router.post("/resumes/extract")
async def extract_resume(request:Request):
    session,user=current_user(request); csrf_check(request,session)
    if user["role"]!="candidate": raise HTTPException(403,"Candidate access required.")
    uploads = request.app.state.uploads
    key = request.cookies.get("ri_session")
    if key in uploads.active or key in uploads.validation_active:
        raise HTTPException(429, "Processing in progress. Please retry.")
    receipt=uploads.receipts.get(key)
    if not receipt: raise HTTPException(409,"Upload a PDF and validate it first.")
    path=receipt[0]
    cached=request.app.state.uploads.validation_results.get(request.cookies.get("ri_session"))
    if not cached or cached[0]!=path or cached[1]!="resume": raise HTTPException(409,"Validate your resume first.")
    with connect() as check_db:
        if check_db.execute("SELECT 1 FROM applicants WHERE user_id=?",(user["id"],)).fetchone():
            raise HTTPException(409,"Your application has already been submitted.")
    snapshot = cached[2]
    if not snapshot or len(snapshot["text"].strip()) < 80:
        raise HTTPException(422, "Choose a clearer PDF with more selectable text.")
    data = applicant_fields(snapshot["fields"])
    if not all(map(valid_profile, (AI_PROFILE, DEVOPS_PROFILE))):
        raise HTTPException(503, "Matching unavailable. Please retry.")
    aliases = {}
    found, possible = claims(snapshot["text"], SKILLS, aliases)
    ai=gwsc(found,AI_PROFILE); dev=gwsc(found,DEVOPS_PROFILE)
    roles=[]
    if ai>50: roles.append("AI Engineering")
    if dev>50: roles.append("DevOps Engineering")
    if not is_eligible(ai,dev):
        roles=[]
    if not roles:
        upper = found + possible
        adequate = bool(upper or snapshot["fields"]["skills"])
        if not adequate or is_eligible(gwsc(upper, AI_PROFILE), gwsc(upper, DEVOPS_PROFILE)):
            raise HTTPException(422, "Please upload a clearer PDF with explicit technical skills and experience.")
        rejected_at=datetime.now(timezone.utc)
        expires_at=rejection_expiry(rejected_at)
        with connect() as db:
            db.execute("UPDATE stats SET rejected=rejected+1 WHERE id=1")
            db.execute("""
                INSERT INTO rejected_applications
                (id,candidate_name,candidate_email,identified_skills,ai_match_percentage,
                 devops_match_percentage,rejection_reason,rejected_at,expires_at)
                VALUES(?,?,?,?,?,?,?,?,?)
                ON CONFLICT(candidate_email) DO UPDATE SET
                    candidate_name=excluded.candidate_name,
                    identified_skills=excluded.identified_skills,
                    ai_match_percentage=excluded.ai_match_percentage,
                    devops_match_percentage=excluded.devops_match_percentage,
                    rejection_reason=excluded.rejection_reason,
                    rejected_at=excluded.rejected_at,
                    expires_at=excluded.expires_at
            """,(uuid.uuid4().hex,user["display_name"],user["email"] or "",json.dumps(sorted(found)),
                ai,dev,"Both independent match percentages were 50% or below",
                rejected_at.isoformat(),expires_at.isoformat()))
            db.execute("DELETE FROM app_users WHERE id=?",(user["id"],))
        store = request.app.state.store
        for sid, existing in list(store.sessions.items()):
            if existing.subject == session.subject:
                store.sessions.pop(sid, None)
                receipt = uploads.receipts.get(sid)
                if receipt:
                    uploads.discard(sid, receipt[0])
        return {"status":"not_eligible",
                "message":"Thank you for your interest! We appreciate the time you have taken to apply for this opportunity. We wish you all the best in your professional journey."}
    data["matching"] = {
        "version": ALGORITHM_VERSION, "profiles": PROFILE_VERSION,
        "dictionary": DICTIONARY_VERSION, "aliases": aliases, "uncertain": possible,
        "AI Engineering": profile_report(AI_PROFILE, found, possible),
        "DevOps Engineering": profile_report(DEVOPS_PROFILE, found, possible),
    }
    stored = UPLOAD_ROOT / (uuid.uuid4().hex + ".pdf")
    linked = False
    try:
        UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM applicants WHERE user_id=?", (user["id"],)).fetchone():
                raise HTTPException(409, "Application already submitted.")
            # Keep the receipt usable until both resources are durable.
            os.link(path, stored)
            linked = True
            db.execute("""INSERT INTO applicants(id,user_id,resume_path,extracted_json,skills_json,
                ai_score,devops_score,eligible_roles,status,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)""", (uuid.uuid4().hex, user["id"], str(stored),
                json.dumps(data), json.dumps(found), ai, dev, json.dumps(roles), "eligible", now()))
    except (OSError, sqlite3.Error):
        if linked:
            try:
                with connect() as db:
                    if not db.execute("SELECT 1 FROM applicants WHERE resume_path=?", (str(stored),)).fetchone():
                        stored.unlink(missing_ok=True)
            except (OSError, sqlite3.Error):
                log.warning("RESUME_RECONCILIATION_REQUIRED")
        raise HTTPException(503, "Application storage unavailable. Please retry.") from None
    uploads.discard(key, path)
    return {"status":"eligible","roles":roles,"message":"Your resume meets the eligibility criteria. You can proceed to the common technical assessment."}


def applicant_fields(fields):
    """Only selected values may leave the private extraction snapshot."""
    personal = fields["personal"]
    data = {key: personal[key]["value"] for key in ("name", "email", "phone")}
    if data["name"] and len(data["name"]) > 100:
        data["name"] = None
    data["links"] = [personal[key]["value"] for key in ("linkedin", "github", "portfolio")
                     if personal[key]["value"] and len(personal[key]["value"]) <= 512
                     and personal[key]["value"].lower().startswith(
                         ("https://", "http://", "www.", "github.com/", "linkedin.com/in/"))]
    for key in ("experience", "education", "certifications", "achievements"):
        data[key] = [field["value"][:300] for row in fields[key]
                     for field in row.values() if field["value"]][:12]
    data["sections"] = {key: bool(fields[key]) for key in
                        ("skills", "experience", "education", "certifications")}
    # Preserve the legacy shape. Project context is transient under F05.
    data["projects"] = []
    data["sections"]["projects"] = fields["has_projects"]
    return data


def gwsc(skills,profile):
    total=sum(sum(group.values()) for group in profile.values())
    score=sum(weight for group in profile.values() for skill,weight in group.items() if skill in skills)
    return (score/total*100) if total else 0
def is_eligible(ai_score,devops_score):
    return ai_score>50 or devops_score>50
def rejection_expiry(rejected_at):
    return rejected_at+timedelta(days=30)
@router.get("/candidate/summary")
def candidate_summary(request:Request):
    _,user=current_user(request)
    if user["role"]!="candidate": raise HTTPException(403,"Candidate access required.")
    with connect() as db:
        db.execute("BEGIN")
        a = db.execute("SELECT * FROM applicants WHERE user_id=?", (user["id"],)).fetchone()
        if not a:
            return {"status": "no_application"}
        assessment = db.execute("SELECT status, deadline FROM assessments WHERE applicant_id=?",
                                (a["id"],)).fetchone()
    summary = {"status": a["status"], "roles": json.loads(a["eligible_roles"]),
               "assessment": dict(assessment) if assessment else None}
    if a["status"] == "eligible" and assessment is None:
        fields = json.loads(a["extracted_json"] or "{}")

        def strings(values):
            return [v for v in values if isinstance(v, str) and v.strip()] if isinstance(values, list) else []

        summary["review"] = {
            **{k: fields.get(k) if isinstance(fields.get(k), str) else None
               for k in ("name", "email", "phone")},
            **{k: strings(fields.get(k)) for k in
               ("experience", "education", "certifications", "achievements", "links")},
            "skills": strings(json.loads(a["skills_json"] or "[]")),
            "matches": {"AI Engineering": round(a["ai_score"], 1),
                        "DevOps Engineering": round(a["devops_score"], 1)},
        }
    return summary


@router.post("/assessments/start")
def start_assessment(request:Request):
    session,user=current_user(request); csrf_check(request,session)
    if user["role"]!="candidate": raise HTTPException(403,"Candidate access required.")
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        a=db.execute("SELECT * FROM applicants WHERE user_id=?",(user["id"],)).fetchone()
        if not a: raise HTTPException(403,"You are not eligible for the assessment.")
        if a["status"] not in ("eligible","assessment_completed"): raise HTTPException(403,"You are not eligible for the assessment.")
        existing=db.execute("SELECT * FROM assessments WHERE applicant_id=?",(a["id"],)).fetchone()
        if existing:
            request.app.state.attempts.require(request, existing)
            return active_payload(db, existing)
        if not valid_bank(QUESTIONS):
            raise HTTPException(503, "Assessment unavailable. Please retry.")
        order=list(range(20)); secrets.SystemRandom().shuffle(order)
        aid=uuid.uuid4().hex; start=time.time(); deadline=start+900
        snapshot = question_snapshot(QUESTIONS, order)
        db.execute("INSERT INTO assessments(id,applicant_id,question_order,question_snapshot,answers_json,started_at,deadline,status) VALUES(?,?,?,?,?,?,?,?)",
                   (aid,a["id"],json.dumps(order),json.dumps(snapshot),"{}",start,deadline,"in_progress"))
        row=db.execute("SELECT * FROM assessments WHERE id=?",(aid,)).fetchone()
        request.app.state.attempts.require(request, row)
        return assessment_payload(row)


def assessment_payload(row):
    order=json.loads(row["question_order"])
    snapshot=json.loads(row["question_snapshot"]) if row["question_snapshot"] else []
    if snapshot:
        qs=[{"id":item["id"],"question":item["question"],"options":item["options"]} for item in snapshot]
    else:
        qs=[{"id":i,"question":QUESTIONS[i][0],"options":[QUESTIONS[i][1],QUESTIONS[i][2],QUESTIONS[i][3],QUESTIONS[i][4]]} for i in order]
    answers = json.loads(row["answers_json"])
    revision = answers.pop("_revision", 0)
    answers = {k: v for k, v in answers.items() if k in {str(i) for i in order}}
    return {"id":row["id"],"questions":qs,"answers":answers,
            "revision": revision, "remainingSeconds": max(0, row["deadline"] - time.time()),
            "deadline":row["deadline"],"violations":row["violations"],"status":row["status"]}



def owned_attempt(db, user, request):
    if user["role"] != "candidate":
        raise HTTPException(403, "Candidate access required.")
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("""SELECT s.* FROM assessments s JOIN applicants a ON a.id=s.applicant_id
        WHERE a.user_id=? AND a.status IN ('eligible','assessment_completed')""", (user["id"],)).fetchone()
    if not row:
        raise HTTPException(404, "Assessment not started.")
    request.app.state.attempts.require(request, row)
    return row


def active_payload(db, row):
    if row["status"] == "in_progress":
        if time.time() < row["deadline"]:
            return assessment_payload(row)
        finish(db, row, "timeout")
    return {"status": "submitted", "violations": row["violations"],
            "message": "Your assessment has been submitted."}


@router.get("/assessments/current")
def current_assessment(request: Request):
    _, user = current_user(request)
    with connect() as db:
        return active_payload(db, owned_attempt(db, user, request))


class AnswerBody(BaseModel):
    question_id: int = Field(ge=0, le=19)
    option: str = Field(pattern="^[ABCD]$")
    revision: int = Field(default=0, ge=0)


@router.put("/assessments/answers")
def save_answer(body: AnswerBody, request: Request):
    session, user = current_user(request)
    csrf_check(request, session)
    with connect() as db:
        row = owned_attempt(db, user, request)
        if row["status"] != "in_progress" or time.time() >= row["deadline"]:
            raise HTTPException(409, "Assessment is no longer active.")
        if body.question_id not in json.loads(row["question_order"]):
            raise HTTPException(400, "Invalid question.")
        answers = json.loads(row["answers_json"])
        key = str(body.question_id)
        current = answers.get("_revision", 0)
        if current != body.revision:
            if current == body.revision + 1 and answers.get(key) == body.option:
                return {"saved": True, "revision": current}
            raise HTTPException(409, "Newer answers exist. Reload the assessment.")
        answers[key] = body.option
        answers["_revision"] = current + 1
        db.execute("UPDATE assessments SET answers_json=? WHERE id=?", (json.dumps(answers), row["id"]))
    return {"saved": True, "revision": current + 1}


class ViolationBody(BaseModel):
    kind: str = Field(pattern="^(tab_switch|copy_attempt|context_menu|paste)$")
    event_id: uuid.UUID | None = None


@router.post("/assessments/violations")
def violation(body: ViolationBody, request: Request):
    session, user = current_user(request)
    csrf_check(request, session)
    with connect() as db:
        row = owned_attempt(db, user, request)
        count = row["violations"]
        if row["status"] != "in_progress":
            return {"submitted": True, "violations": count}
        if time.time() >= row["deadline"]:
            finish(db, row, "timeout")
            return {"submitted": True, "violations": count}
        answers = json.loads(row["answers_json"])
        ids = answers.setdefault("_events", [])
        if body.event_id is not None:
            if str(body.event_id) in ids:
                return {"submitted": False, "violations": count}
            ids.append(str(body.event_id))
        count += 1
        answers.setdefault("_incidents", []).append({
            "sequence": count, "warning": count, "kind": body.kind,
            "occurred_at": now(), "action": "submit" if count >= 3 else "warn",
        })
        db.execute("UPDATE assessments SET violations=?, answers_json=? WHERE id=?",
                   (count, json.dumps(answers), row["id"]))
        if count >= 3:
            finish(db, row, "three_violations")
    return {"violations": count, "submitted": count >= 3}


@router.post("/assessments/submit")
def submit_assessment(request: Request):
    session, user = current_user(request)
    csrf_check(request, session)
    with connect() as db:
        row = owned_attempt(db, user, request)
        finish(db, row, "timeout" if time.time() >= row["deadline"] else "manual")
    return {"status": "submitted", "message": "Your assessment has been submitted successfully."}


def finish(db, row, reason):
    """Caller holds a SQLite write transaction across the read, score and both updates."""
    if row["status"] != "in_progress":
        return
    answers = json.loads(row["answers_json"])
    snapshot = json.loads(row["question_snapshot"] or "[]")
    if snapshot:
        score = sum(answers.get(str(item["id"])) == item["correct"] for item in snapshot)
    else:
        score = sum(answers.get(str(i)) == QUESTIONS[i][5] for i in json.loads(row["question_order"]))
    db.execute("""UPDATE assessments SET score=?, submitted_at=?, status='submitted',
                  submission_reason=? WHERE id=? AND status='in_progress'""",
               (score, time.time(), reason, row["id"]))
    db.execute("UPDATE applicants SET status='assessment_completed' WHERE id=?", (row["applicant_id"],))


def expire_attempts():
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        rows = db.execute("""SELECT * FROM assessments WHERE status='in_progress'
                             AND deadline<=? ORDER BY deadline LIMIT 100""", (time.time(),)).fetchall()
        for row in rows:
            finish(db, row, "timeout")


@router.get("/admin/dashboard")
def admin_dashboard(request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    cleanup_rejected_applications()
    with connect() as db:
        db.execute("BEGIN")
        stats = db.execute("SELECT * FROM stats WHERE id=1").fetchone()
        rejected = stats["rejected"]
        outcomes = db.execute("""SELECT a.user_id, a.ai_score, a.devops_score,
            EXISTS(SELECT 1 FROM assessments s WHERE s.applicant_id=a.id
              AND s.status='submitted' AND s.score IS NOT NULL AND s.submitted_at IS NOT NULL) AS completed
            FROM applicants a""").fetchall()
        eligible = len(outcomes)
        accepted = 0
        roles = {"AI Engineering only": 0, "DevOps Engineering only": 0, "Both roles": 0}
        for outcome in outcomes:
            if not outcome["completed"]:
                continue
            accepted += 1
            ai, dev = outcome["ai_score"] > 50, outcome["devops_score"] > 50
            roles["Both roles" if ai and dev else "AI Engineering only" if ai else "DevOps Engineering only"] += 1
        pending = eligible - accepted
        completed = accepted
        rows=db.execute("""SELECT u.id,u.display_name,u.email,a.id applicant_id,a.ai_score,a.devops_score,a.eligible_roles,a.status,
        a.created_at application_date,a.skills_json,
        s.id assessment_id,s.score,s.violations,s.status assessment_status,s.started_at,s.submitted_at,s.submission_reason
        FROM app_users u JOIN applicants a ON a.user_id=u.id
        LEFT JOIN assessments s ON s.applicant_id=a.id ORDER BY a.created_at DESC""").fetchall()
        skill_rows=db.execute("SELECT skills_json FROM applicants").fetchall()
    skill_counts={}
    for row in skill_rows:
        for skill in json.loads(row["skills_json"] or "[]"):
            skill_counts[skill]=skill_counts.get(skill,0)+1
    recent=[]
    for row in rows[:8]:
        recent.append({"name":row["display_name"],"email":row["email"],"status":row["assessment_status"] or row["status"],
                       "application_date":row["application_date"]})
    return {"statistics":{"total_candidates":accepted+rejected,"uploads":stats["uploads"],
       "eligible_candidates":eligible,"rejected_candidates":rejected,
       "completed_assessments":completed,"pending_assessments":pending,
       "accepted":accepted,"rejected":rejected,"total":accepted+rejected},
       "skill_distribution":dict(sorted(skill_counts.items(),key=lambda item:-item[1])[:12]),
       "assessment_completion":{"completed":completed,"pending":pending},
       "operations":{**dict(request.app.state.monitor.metrics),
                     "active_uploads":len(request.app.state.uploads.active),
                     "active_workers":len(request.app.state.uploads.validation_active)},
       "role_breakdown":roles,
       "eligibility":{"eligible":eligible,"rejected":rejected},
       "recent_activity":recent,
       "candidates":[dict(r) for r in rows]}


@router.get("/admin/candidates")
def admin_candidates(request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    params=request.query_params
    search=params.get("search","").strip().lower()
    eligibility=params.get("eligibility","all").lower()
    assessment_status=params.get("assessment_status","all").lower()
    try:
        page=max(1,int(params.get("page","1")))
        page_size=min(100,max(1,int(params.get("page_size","20"))))
    except ValueError:
        raise HTTPException(422,"Invalid pagination.")
    sort=params.get("sort","application_date")
    with connect() as db:
        rows=db.execute("""SELECT u.display_name,u.email,a.id applicant_id,a.ai_score,a.devops_score,a.status,
        a.created_at application_date,a.skills_json,
        s.id assessment_id,s.score,s.violations,s.status assessment_status,s.submission_reason
        FROM app_users u JOIN applicants a ON a.user_id=u.id
        LEFT JOIN assessments s ON s.applicant_id=a.id""").fetchall()
    candidates=[]
    for row in rows:
        item=dict(row)
        if search and search not in (item["display_name"]+" "+(item["email"] or "")).lower(): continue
        status=(item["assessment_status"] or item["status"]).lower()
        if eligibility!="all" and eligibility not in status and not (eligibility=="eligible" and item["status"]=="eligible"): continue
        if assessment_status!="all" and assessment_status not in status: continue
        candidates.append(item)
    reverse=sort.startswith("-")
    sort_key=sort.lstrip("-")
    if sort_key not in {"display_name","email","ai_score","devops_score","application_date","score"}:
        sort_key="application_date"
    candidates.sort(key=lambda item: (item.get(sort_key) is None, item.get(sort_key)),reverse=reverse)
    total=len(candidates)
    start=(page-1)*page_size
    return {"items":candidates[start:start+page_size],"total":total,"page":page,"page_size":page_size}


@router.get("/admin/rejected-candidates")
def admin_rejected(request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    cleanup_rejected_applications()
    params=request.query_params
    search=params.get("search","").strip().lower()
    try:
        page=max(1,int(params.get("page","1")))
        page_size=min(100,max(1,int(params.get("page_size","20"))))
    except ValueError:
        raise HTTPException(422,"Invalid pagination.")
    with connect() as db:
        rows=db.execute("SELECT * FROM rejected_applications ORDER BY rejected_at DESC").fetchall()
    items=[]
    now=datetime.now(timezone.utc)
    for row in rows:
        item=dict(row)
        if search and search not in (item["candidate_name"]+" "+item["candidate_email"]).lower(): continue
        try:
            expires=datetime.fromisoformat(item["expires_at"])
            item["retention_days_remaining"]=max(0,(expires-now).days)
        except ValueError:
            item["retention_days_remaining"]=0
        item["identified_skills"]=json.loads(item["identified_skills"])
        items.append(item)
    total=len(items)
    start=(page-1)*page_size
    return {"items":items[start:start+page_size],"total":total,"page":page,"page_size":page_size}


@router.get("/admin/rejected-candidates/{record_id}")
def admin_rejected_detail(record_id:str,request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    cleanup_rejected_applications()
    with connect() as db:
        row=db.execute("SELECT * FROM rejected_applications WHERE id=?",(record_id,)).fetchone()
    if not row: raise HTTPException(404,"Rejected candidate record not found.")
    item=dict(row)
    item["identified_skills"]=json.loads(item["identified_skills"])
    return item


@router.get("/admin/candidates/{candidate_id}/detail")
def admin_candidate_detail(candidate_id:str,request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    with connect() as db:
        row=db.execute("""SELECT u.display_name,u.email,a.id applicant_id,a.ai_score,a.devops_score,a.eligible_roles,
        a.status,a.created_at application_date,a.extracted_json,a.skills_json,a.resume_path,
        s.id assessment_id,s.score,s.violations,s.status assessment_status,s.started_at,s.submitted_at,
        s.submission_reason,s.answers_json,s.question_snapshot
        FROM app_users u JOIN applicants a ON a.user_id=u.id
        LEFT JOIN assessments s ON s.applicant_id=a.id WHERE a.id=?""",(candidate_id,)).fetchone()
    if not row: raise HTTPException(404,"Candidate not found.")
    item=dict(row)
    item["eligible_roles"]=json.loads(item["eligible_roles"] or "[]")
    item["extracted_skills"]=json.loads(item["skills_json"] or "[]")
    item["extracted"]=json.loads(item["extracted_json"] or "{}")
    item["resume_available"]=bool(private_pdf(UPLOAD_ROOT, item["resume_path"]))
    item["score_percentage"]=round((item["score"]/20)*100,2) if item["score"] is not None else None
    answers = json.loads(item["answers_json"] or "{}")
    item["incidents"] = answers.get("_incidents", [])
    item["review"] = []
    if item["assessment_status"] == "submitted" and item["submitted_at"] is not None:
        item["duration_seconds"] = round(max(0, item["submitted_at"] - item["started_at"]))
        for question in json.loads(item["question_snapshot"] or "[]"):
            answer = answers.get(str(question["id"]))
            item["review"].append({
                "question": question["question"], "options": question["options"],
                "answer": answer, "correct": question["correct"],
                "marks": int(answer == question["correct"]),
                "version": question.get("version"),
            })
    for key in ("resume_path","extracted_json","skills_json","answers_json","question_snapshot"):
        item.pop(key,None)
    return item


@router.get("/admin/assessment-results")
def admin_assessment_results(request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    params=request.query_params
    try:
        page=max(1,int(params.get("page","1")))
        page_size=min(100,max(1,int(params.get("page_size","20"))))
    except ValueError:
        raise HTTPException(422,"Invalid pagination.")
    with connect() as db:
        rows=db.execute("""SELECT u.display_name,u.email,s.id assessment_id,s.score,s.started_at,s.submitted_at,
        s.status,s.violations,s.submission_reason,s.answers_json,
        json_extract(s.question_snapshot,'$') snapshot_json
        FROM assessments s JOIN applicants a ON a.id=s.applicant_id JOIN app_users u ON u.id=a.user_id
        WHERE s.status='submitted' ORDER BY s.submitted_at DESC""").fetchall()
    items=[]
    for row in rows:
        item=dict(row)
        item["maximum_marks"]=20
        item["percentage"]=round((item["score"]/20)*100,2) if item["score"] is not None else None
        item["duration_seconds"]=round(item["submitted_at"]-item["started_at"],2) if item["submitted_at"] else None
        answers=json.loads(item["answers_json"] or "{}")
        snapshot=json.loads(item["snapshot_json"] or "[]")
        item["correct_answers"]=sum(1 for question in snapshot if answers.get(str(question["id"]))==question["correct"])
        item["incorrect_answers"]=sum(1 for question in snapshot if str(question["id"]) in answers and answers.get(str(question["id"]))!=question["correct"])
        item["unanswered"]=20-item["correct_answers"]-item["incorrect_answers"]
        item.pop("answers_json",None)
        item.pop("snapshot_json",None)
        items.append(item)
    total=len(items)
    start=(page-1)*page_size
    return {"items":items[start:start+page_size],"total":total,"page":page,"page_size":page_size}


@router.get("/admin/proctoring-reports")
def admin_proctoring(request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    with connect() as db:
        rows=db.execute("""SELECT u.display_name,u.email,s.id assessment_id,s.violations,s.status,
        s.submission_reason FROM assessments s JOIN applicants a ON a.id=s.applicant_id
        JOIN app_users u ON u.id=a.user_id ORDER BY s.violations DESC""").fetchall()
    items=[]
    for row in rows:
        item=dict(row)
        item["violation_status"]="submitted_after_three_violations" if item["submission_reason"]=="three_violations" else ("violations_recorded" if item["violations"] else "none")
        items.append(item)
    return {"items":items}
@router.get("/admin/candidates/{candidate_id}/resume")
def admin_resume(candidate_id:str,request:Request):
    _,user=current_user(request)
    if user["role"]!="admin": raise HTTPException(403,"Administrator access required.")
    with connect() as db:
        row=db.execute("SELECT resume_path FROM applicants WHERE id=?",(candidate_id,)).fetchone()
    if not row: raise HTTPException(404,"Candidate not found.")
    from fastapi.responses import FileResponse
    p = private_pdf(UPLOAD_ROOT, row["resume_path"])
    if p is None: raise HTTPException(404,"Resume file unavailable.")
    return FileResponse(p,media_type="application/pdf",filename="candidate-resume.pdf")
