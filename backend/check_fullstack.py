"""Disposable end-to-end smoke checks for the local recruitment workflow."""
import os
import gc
import sys
import tempfile
import uuid
from unittest.mock import patch
from pathlib import Path

import fitz
from fastapi.testclient import TestClient

BACKEND = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND))

from app.core.config import Settings
from app.modules import fullstack
from app.modules.files import upload as upload_module
from app.main import create_app

def main():
    with tempfile.TemporaryDirectory(prefix="resume-intelligence-check-") as directory:
        base = Path(directory)
        fullstack.DB_PATH = base / "database" / "test.sqlite3"
        fullstack.UPLOAD_ROOT = base / "accepted"
        upload_module.DATABASE = fullstack.DB_PATH
        os.environ["ADMIN_EMAIL"] = "smoke-admin@example.test"
        os.environ["ADMIN_PASSWORD"] = "SmokeAdminPass12345"
        app = create_app(Settings("http://127.0.0.1:5173", "", ""))
        app.state.uploads.root = base / "temporary"
        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((60, 60), "Example.K", fontsize=18)
        content = """alex@example.com
+91 9876543210
github.com/fixture

PROFESSIONAL SUMMARY
Software engineer focused on machine learning.

EDUCATION
Bachelor of Technology in Computer Science.

WORK EXPERIENCE
Software Developer Intern at Example Labs
May 2021 - July 2022

TECHNICAL SKILLS
Python Java Machine Learning Deep Learning TensorFlow PyTorch Pandas NumPy SQL Git REST API Docker

PROJECTS
Machine learning classification project.

CERTIFICATIONS
Cloud certification.
"""
        page.insert_textbox(fitz.Rect(60, 90, 540, 750), content, fontsize=11)
        resume_path = base / "resume.pdf"
        pdf.save(resume_path)
        pdf.close()

        with TestClient(app) as client:
            origin = {"Origin": "http://127.0.0.1:5173"}
            registered = client.post("/api/v1/auth/register", json={
                "name": "Alex Developer", "email": "alex@example.com",
                "password": "CandidatePass1234", "role": "candidate",
            }, headers=origin)
            assert registered.status_code == 200, registered.text
            csrf = registered.json()["csrf"]
            headers = {**origin, "X-CSRF-Token": csrf}

            uploaded = client.post("/api/v1/resumes/upload", content=resume_path.read_bytes(),
                headers={**headers, "Content-Type": "application/pdf",
                         "Idempotency-Key": str(uuid.uuid4())})
            assert uploaded.status_code == 200, uploaded.text
            validated = client.post("/api/v1/resumes/validate", headers=headers)
            assert validated.status_code == 200 and validated.json()["status"] == "resume", validated.text
            with patch.object(fullstack.os, "link", side_effect=OSError("fixture")):
                assert client.post("/api/v1/resumes/extract", headers=headers).status_code == 503
            with fullstack.connect() as db:
                assert not db.execute("SELECT 1 FROM applicants").fetchone()
                db.execute("""CREATE TRIGGER fail_activation BEFORE INSERT ON applicants
                              BEGIN SELECT RAISE(ABORT,'fixture'); END""")
            assert client.post("/api/v1/resumes/extract", headers=headers).status_code == 503
            assert not list(fullstack.UPLOAD_ROOT.glob("*.pdf"))
            with fullstack.connect() as db:
                db.execute("DROP TRIGGER fail_activation")
            with patch.object(fitz, "open", side_effect=AssertionError("unexpected second PDF open")):
                extracted = client.post("/api/v1/resumes/extract", headers=headers)
            assert extracted.status_code == 200 and extracted.json()["status"] == "eligible", extracted.text
            assert set(extracted.json()) == {"status", "roles", "message"}
            assert not app.state.uploads.validation_results
            with fullstack.connect() as db:
                stored = db.execute("SELECT extracted_json FROM applicants").fetchone()[0]
                assert all(key not in stored for key in ('"sources"', '"confidence"', '"bounds"', '"text"'))

            preview = client.get("/api/v1/candidate/summary").json()["review"]
            assert set(preview) == {"name", "email", "phone", "education", "experience", "links",
                                    "certifications", "achievements", "skills", "matches"}
            assert preview["name"] == "Example.K"
            assert preview["links"] == ["github.com/fixture"]
            assert "Example Labs" in preview["experience"] and "2021-05" in preview["experience"]
            assert "Computer Science." in preview["education"]
            assert preview["skills"] and set(preview["matches"]) == {"AI Engineering", "DevOps Engineering"}
            assert max(preview["matches"].values()) > 50
            headers["X-Assessment-Tab"] = "primary"
            started = client.post("/api/v1/assessments/start", headers=headers)
            assert started.status_code == 200 and len(started.json()["questions"]) == 20
            assert "review" not in client.get("/api/v1/candidate/summary").json()
            again = client.post("/api/v1/assessments/start", headers=headers).json()
            assert again["id"] == started.json()["id"] and again["deadline"] == started.json()["deadline"]
            assert 0 < again["remainingSeconds"] <= 900
            assert client.get("/api/v1/assessments/current", headers={"X-Assessment-Tab":"other"}).status_code == 423
            with fullstack.connect() as db:
                import json
                frozen = json.loads(db.execute("SELECT question_snapshot FROM assessments").fetchone()[0])
            assert len(frozen) == 20 and all(q["version"] and q["marks"] == 1 for q in frozen)
            with patch.object(fullstack,"QUESTIONS",[]):
                assert client.get("/api/v1/assessments/current", headers=headers).json()["questions"] == again["questions"]
            qid = started.json()["questions"][0]["id"]
            refreshed = client.get("/api/v1/assessments/current", headers=headers)
            assert refreshed.status_code == 200 and len(refreshed.json()["questions"]) == 20
            assert all("correct" not in question for question in refreshed.json()["questions"])
            saved = client.put("/api/v1/assessments/answers",
                json={"question_id": qid, "option": "A"}, headers=headers)
            assert saved.status_code == 200, saved.text
            assert saved.json()["revision"] == 1
            stale = client.put("/api/v1/assessments/answers",
                json={"question_id": qid, "option":"B", "revision":0}, headers=headers)
            assert stale.status_code == 409
            restored = client.get("/api/v1/assessments/current", headers=headers)
            assert restored.json()["answers"].get(str(qid)) == "A"
            submitted = client.post("/api/v1/assessments/submit", headers=headers)
            assert submitted.status_code == 200 and "score" not in submitted.json()

            with fullstack.connect() as db:
                applicant = db.execute("SELECT id FROM applicants").fetchone()[0]
            detail_path = "/api/v1/admin/candidates/" + applicant + "/detail"
            assert client.get(detail_path).status_code == 403
            denied = client.get("/api/v1/admin/dashboard")
            assert denied.status_code == 403
            client.post("/api/v1/auth/logout", headers=headers)

            # A valid resume with insufficient profile coverage is rejected without retaining identity.
            second = client.post("/api/v1/auth/register", json={
                "name": "Jamie Fresher", "email": "jamie@example.com",
                "password": "CandidatePass5678", "role": "candidate",
            }, headers=origin)
            assert second.status_code == 200
            second_headers = {**origin, "X-CSRF-Token": second.json()["csrf"]}
            weak_pdf = fitz.open()
            weak_page = weak_pdf.new_page()
            weak_page.insert_text((60, 60), "Jamie Fresher", fontsize=18)
            weak_text = """jamie@example.com

PROFESSIONAL SUMMARY
Entry-level applicant interested in software.

EDUCATION
Bachelor of Arts.

WORK EXPERIENCE
Student volunteer.

TECHNICAL SKILLS
Java

PROJECTS
College assignment.
"""
            weak_page.insert_textbox(fitz.Rect(60, 90, 540, 750), weak_text, fontsize=11)
            weak_path = base / "weak-resume.pdf"
            weak_pdf.save(weak_path)
            weak_pdf.close()
            with fitz.open() as unclear:
                page = unclear.new_page()
                page.insert_text((60,60), "Jamie Fresher", fontsize=18)
                page.insert_textbox(fitz.Rect(60,90,540,750), weak_text.replace("Java",
                    "Possibly Python Java PyTorch TensorFlow Pandas NumPy SQL"), fontsize=11)
                uncertain = client.post("/api/v1/resumes/upload", content=unclear.tobytes(),
                    headers={**second_headers, "Content-Type":"application/pdf","Idempotency-Key":str(uuid.uuid4())})
            assert uncertain.status_code == 200
            assert client.post("/api/v1/resumes/validate", headers=second_headers).json()["status"] == "resume"
            assert client.post("/api/v1/resumes/extract", headers=second_headers).status_code == 422
            with fullstack.connect() as db:
                assert db.execute("SELECT rejected FROM stats").fetchone()[0] == 0
                assert db.execute("SELECT COUNT(*) FROM rejected_applications").fetchone()[0] == 0
            weak_upload = client.post("/api/v1/resumes/upload", content=weak_path.read_bytes(),
                headers={**second_headers, "Content-Type": "application/pdf",
                         "Idempotency-Key": str(uuid.uuid4())})
            assert weak_upload.status_code == 200, weak_upload.text
            weak_validation = client.post("/api/v1/resumes/validate", headers=second_headers)
            assert weak_validation.status_code == 200 and weak_validation.json()["status"] == "resume"
            weak_result = client.post("/api/v1/resumes/extract", headers=second_headers)
            assert weak_result.status_code == 200 and weak_result.json()["status"] == "not_eligible"
            assert not app.state.uploads.validation_results
            with fullstack.connect() as db:
                assert db.execute("SELECT 1 FROM app_users WHERE email='jamie@example.com'").fetchone() is None
                assert db.execute("SELECT rejected FROM stats WHERE id=1").fetchone()["rejected"] == 1
                rejected=db.execute("SELECT candidate_name,candidate_email,identified_skills,ai_match_percentage,devops_match_percentage,rejected_at,expires_at FROM rejected_applications").fetchone()
                assert rejected is not None
                assert rejected["candidate_name"] == "Jamie Fresher"
                assert rejected["candidate_email"] == "jamie@example.com"
                assert rejected["identified_skills"] is not None
                assert rejected["rejected_at"] and rejected["expires_at"]
            client.post("/api/v1/auth/logout", headers=second_headers)

            # Synthetic eligible accounts for deadline, violation and pending paths.
            for offset in range(4):
                uid = "fixture-" + str(offset)
                email = uid + "@example.test"
                response = client.post("/api/v1/auth/register", headers=origin, json={
                    "name":"Fixture Candidate","email":email,"password":"SyntheticPassword123","role":"candidate"})
                assert client.get("/api/v1/candidate/summary").json() == {"status":"no_application"}
                candidate_headers = {**origin,"X-CSRF-Token":response.json()["csrf"]}
                with fullstack.connect() as db:
                    db.execute("""INSERT INTO applicants SELECT ?,id,'unused','{}','[]',80,80,'[]','eligible',?
                        FROM app_users WHERE email=?""",(uid,fullstack.now(),email))
                if offset == 0:
                    with fullstack.connect() as db:
                        db.execute("UPDATE stats SET rejected=2")
                        db.execute("UPDATE rejected_applications SET expires_at='2000-01-01'")
                        db.execute("UPDATE applicants SET devops_score=80 WHERE id<>?",(uid,))
                        db.execute("UPDATE assessments SET score=0")
                    review = client.post("/api/v1/auth/login", json={
                        "email":"smoke-admin@example.test", "password":"SmokeAdminPass12345"}, headers=origin)
                    assert review.status_code == 200
                    report = client.get("/api/v1/admin/dashboard").json()
                    totals = report["statistics"]
                    assert (totals["accepted"], totals["rejected"], totals["total_candidates"]) == (1, 2, 3)
                    assert report["role_breakdown"]["Both roles"] == 1
                    continue
                attempt = client.post("/api/v1/assessments/start",headers=candidate_headers).json()
                if offset == 1:
                    with fullstack.connect() as db:
                        db.execute("UPDATE assessments SET deadline=0 WHERE id=?", (attempt["id"],))
                    fullstack.expire_attempts()
                    fullstack.expire_attempts()
                    with fullstack.connect() as db:
                        assert db.execute("SELECT submission_reason FROM assessments WHERE id=?",
                                          (attempt["id"],)).fetchone()[0] == "timeout"
                else:
                    for retired in ("fullscreen_exit", "cut", "shortcut"):
                        invalid = client.post("/api/v1/assessments/violations", headers=candidate_headers,
                                              json={"kind": retired, "event_id": str(uuid.uuid4())})
                        assert invalid.status_code == 422
                    incidents = ("context_menu", "copy_attempt", "tab_switch") if offset == 2 else ("paste",)*3
                    for number,kind in enumerate(incidents,1):
                        event = {"kind":kind,"event_id":str(uuid.uuid4())}
                        for _ in range(2):
                            notice = client.post("/api/v1/assessments/violations", headers=candidate_headers, json=event)
                            assert notice.json() == {"violations":number,"submitted":number==3}
                    with fullstack.connect() as db:
                        raw = db.execute("SELECT answers_json FROM assessments WHERE id=?", (attempt["id"],)).fetchone()[0]
                        history = json.loads(raw)["_incidents"]
                        assert [item["warning"] for item in history] == [1, 2, 3]
                        assert history[-1]["action"] == "submit"
                    final = client.get("/api/v1/assessments/current", headers=candidate_headers).json()
                    assert final["violations"] == 3 and final["status"] == "submitted" and "score" not in final
                    assert client.post("/api/v1/assessments/submit", headers=candidate_headers).status_code == 200
                    with fullstack.connect() as db:
                        assert db.execute("SELECT submission_reason FROM assessments WHERE id=?",
                                          (attempt["id"],)).fetchone()[0] == "three_violations"
                client.post("/api/v1/auth/logout", headers=candidate_headers)

            admin_login = client.post("/api/v1/auth/login", json={
                "email": "smoke-admin@example.test", "password": "SmokeAdminPass12345",
            }, headers=origin)
            assert admin_login.status_code == 200 and admin_login.json()["role"] == "admin"
            dashboard = client.get("/api/v1/admin/dashboard")
            assert dashboard.status_code == 200, dashboard.text
            assert client.get("/api/v1/candidate/summary").status_code == 403
            detail = client.get(detail_path).json()
            assert len(detail["review"]) == 20 and detail["review"][0]["version"]
            assert detail["extracted"]["matching"]["AI Engineering"]["lower"] > 50
            assert detail["resume_available"] and "resume_path" not in detail
            assert client.get("/api/v1/admin/candidates/fixture-2/detail").json()["incidents"][2]["action"] == "submit"
            assert client.get("/api/v1/admin/candidates/fixture-2/resume").status_code == 404
            stats = dashboard.json()["statistics"]
            assert stats["accepted"] == 4 and stats["pending_assessments"] == 1
            assert stats["rejected"] == 2 and stats["total_candidates"] == 6
            assert dashboard.json()["role_breakdown"]["Both roles"] == 4
            assert client.get("/api/v1/resumes/processing-status").status_code == 403
            assert client.post("/api/v1/resumes/upload",headers={**origin,
                "X-CSRF-Token":admin_login.json()["csrf"]}).status_code == 403
            with fullstack.connect() as db:
                assert db.execute("SELECT uploads FROM stats").fetchone()[0] == stats["uploads"]
                assert db.execute("SELECT COUNT(*) FROM rejected_applications").fetchone()[0] == 0
            assert set(fullstack.claims("Machine Learning Deep Learning TensorFlow PyTorch", fullstack.SKILLS)[0]) == {
                "machine learning", "deep learning", "tensorflow", "pytorch"}
            assert not fullstack.valid_bank(fullstack.QUESTIONS[:-1])
            assert not fullstack.valid_bank(fullstack.QUESTIONS + [fullstack.QUESTIONS[0]])
            assert not fullstack.valid_profile({"bad":{"a":101,"b":-1}})
            assert fullstack.claims("K8s Kubernetes. Interested in Python. No experience with Docker. Currently learning SQL",
                                    fullstack.SKILLS) == (["kubernetes"], [])

        assert sum(sum(group.values()) for group in fullstack.AI_PROFILE.values()) == 100
        assert sum(sum(group.values()) for group in fullstack.DEVOPS_PROFILE.values()) == 100
        assert len(fullstack.QUESTIONS) == 20
        assert fullstack.claims("Kubernets", fullstack.SKILLS) == ([], ["kubernetes"])
        coverage = fullstack.profile_report(fullstack.AI_PROFILE, ["python", "pandas"], ["tensorflow"])
        assert (coverage["lower"], coverage["upper"]) == (28, 38)
        assert coverage["groups"]["programming"]["earned"] == 20
        assert fullstack.gwsc(["python","java","javascript","machine learning","deep learning","tensorflow","pytorch","pandas","numpy","sql","git","rest api"], fullstack.AI_PROFILE) == 100
        assert fullstack.is_eligible(80,30)
        assert fullstack.is_eligible(30,75)
        assert fullstack.is_eligible(55,55)
        assert not fullstack.is_eligible(50,50)
        assert not fullstack.is_eligible(49,45)
        assert fullstack.is_eligible(50.01,40)
        from datetime import datetime, timezone, timedelta
        rejected_at=datetime(2026,12,23,tzinfo=timezone.utc)
        assert fullstack.rejection_expiry(rejected_at)==rejected_at+timedelta(days=30)
        gc.collect()
        print("PASS: manual candidate registration/login, role-based access, PDF upload/validation/extraction,")
        print("      GWSC eligibility, 20-question timed assessment, answer persistence, submission,")
        print("      administrator bootstrap/login/dashboard, rejected-applicant cleanup, and configuration invariants.")

if __name__ == "__main__":
    main()
