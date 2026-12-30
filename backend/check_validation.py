"""Run focused Phase 04 checks with generated documents and a disposable app."""
import asyncio
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import httpx
import pymupdf

from app.core.config import LOCAL, Settings
from app.main import create_app
from app.modules.auth.sessions import Session
from app.modules.files.upload import Uploads
from app.modules.resume_validation.processor import (
    InvalidDocument,
    ProcessingFailure,
    validate_pdf,
)
from app.modules.resume_validation.worker import classify_evidence, is_resume_score, outside_page


RESUME = """Jane Example
jane@example.test | +1 555 234 5678
Professional Summary
Entry-level engineer focused on reliable software systems.
Education
BSc Computer Science, Example University
Technical Skills
Python, Linux, Docker, Kubernetes
Projects
Built a containerized sample service.
Certifications
Cloud fundamentals
"""


def create_pdf(path, text=None, color=(0, 0, 0), encrypted=False, pages=1, image=False):
    with pymupdf.open() as document:
        page = None
        for _ in range(pages):
            page = document.new_page()
        if image:
            pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 100, 100), 0)
            pixmap.clear_with(255)
            page.insert_image(page.rect, stream=pixmap.tobytes("png"))
        if text:
            page.insert_textbox(
                pymupdf.Rect(30, 30, page.rect.width - 30, page.rect.height - 30),
                text,
                fontsize=11,
                color=color,
            )
        if encrypted:
            document.save(
                path,
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                owner_pw="fixture-owner",
                user_pw="fixture-user",
            )
        else:
            document.save(path)


async def check_api(folder):
    root = Path(folder)
    app = create_app(Settings(LOCAL, "", ""))
    uploads = Uploads(root / "uploads", engine=lambda: None)
    uploads.root.mkdir(parents=True)
    app.state.uploads = uploads
    csrf = "validation-csrf"
    app.state.store.sessions["fixture-session"] = Session("fixture-subject", csrf, 9999999999)

    async with httpx.AsyncClient(
        base_url=LOCAL,
        transport=httpx.ASGITransport(app=app),
        cookies={"ri_session": "fixture-session"},
    ) as client:
        headers = {"origin": LOCAL, "x-csrf-token": csrf}
        async with httpx.AsyncClient(
            base_url=LOCAL,
            transport=httpx.ASGITransport(app=app),
        ) as anonymous:
            denied_anonymous = await anonymous.post(
                "/api/v1/resumes/validate",
                headers=headers,
            )
        assert denied_anonymous.status_code == 401
        resume_path = uploads.root / f"{uuid4().hex}.pdf"
        create_pdf(resume_path, RESUME)
        uploads.receipts["fixture-session"] = (resume_path, set())

        denied = await client.post(
            "/api/v1/resumes/validate",
            headers={**headers, "origin": "https://other.test"},
        )
        assert denied.status_code == 403
        denied_csrf = await client.post(
            "/api/v1/resumes/validate",
            headers={**headers, "x-csrf-token": "wrong"},
        )
        assert denied_csrf.status_code == 403
        accepted = await client.post("/api/v1/resumes/validate", headers=headers)
        assert accepted.status_code == 200
        assert accepted.json() == {"status": "resume"}
        repeated = await client.post("/api/v1/resumes/validate", headers=headers)
        assert repeated.json() == {"status": "resume"}
        status = await client.get("/api/v1/resumes/processing-status")
        assert status.json() == {"status": "validated"}
        assert resume_path.exists()

        unrelated_path = uploads.root / f"{uuid4().hex}.pdf"
        create_pdf(unrelated_path, "Invoice\\nInvoice number 12345\\nAmount due 100")
        uploads.receipts["fixture-session"] = (unrelated_path, set())
        unrelated = await client.post("/api/v1/resumes/validate", headers=headers)
        assert unrelated.status_code == 200
        assert unrelated.json() == {"status": "not_resume"}
        assert not unrelated_path.exists()
        assert "fixture-session" not in uploads.receipts

        scan_path = uploads.root / f"{uuid4().hex}.pdf"
        create_pdf(scan_path, image=True)
        uploads.receipts["fixture-session"] = (scan_path, set())
        with patch.object(Path, "unlink", side_effect=OSError("fixture cleanup failure")):
            scan = await client.post("/api/v1/resumes/validate", headers=headers)
        assert scan.status_code == 422
        assert "selectable text" in scan.json()["detail"]
        assert scan_path.exists()
        assert scan_path in uploads.pending_cleanup
        uploads.sweep({"fixture-session"})
        assert not scan_path.exists()

        retry_path = uploads.root / f"{uuid4().hex}.pdf"
        create_pdf(retry_path, RESUME)
        uploads.receipts["fixture-session"] = (retry_path, set())
        with patch(
            "app.modules.resume_validation.processor.subprocess.run",
            side_effect=subprocess.TimeoutExpired("worker", 10),
        ):
            unavailable = await client.post("/api/v1/resumes/validate", headers=headers)
        assert unavailable.status_code == 503
        assert retry_path.exists()
        assert "fixture-session" in uploads.receipts

        # Simulate session revocation between worker dispatch and completion.
        def revoke_on_return(path):
            result = validate_pdf(path)
            app.state.store.sessions.pop("fixture-session")
            return result
        with patch("app.modules.files.upload.validate_pdf", side_effect=revoke_on_return):
            stale = await client.post("/api/v1/resumes/validate", headers=headers)
        assert stale.status_code == 401 and not uploads.validation_results
        app.state.store.sessions["fixture-session"] = Session("fixture-subject", csrf, 9999999999)
        recovered = await client.post("/api/v1/resumes/validate", headers=headers)
        assert recovered.status_code == 200
        assert recovered.json() == {"status": "resume"}
        assert uploads.validation_results["fixture-session"][2]["fields"]
        app.state.store.sessions["fixture-session"] = Session("fixture-subject", csrf, 0)
        assert (await client.get("/api/v1/resumes/processing-status")).status_code == 401
        assert not uploads.validation_results and not retry_path.exists()
        app.state.store.sessions["fixture-session"] = Session("fixture-subject", csrf, 9999999999)
        create_pdf(retry_path, RESUME)
        uploads.receipts["fixture-session"] = (retry_path, set())
        assert (await client.post("/api/v1/resumes/validate", headers=headers)).status_code == 200
        logout = await client.post("/api/v1/auth/logout", headers=headers)
        assert logout.status_code == 204
        assert not uploads.validation_results and not uploads.receipts
        assert not retry_path.exists()


def run(folder):
    root = Path(folder)
    assert not outside_page((0, 0, 648.12, 1101.6), 648, 1101.6)
    assert outside_page((0, 0, 650, 1101.6), 648, 1101.6)
    education_only = {
        "identity": True,
        "contact": True,
        "education": True,
        "experience": False,
        "technical_skills": True,
        "projects": True,
        "summary": True,
        "certifications_achievements": True,
    }
    score, accepted = classify_evidence(education_only)
    assert score == 80 and accepted
    exactly_55 = {
        "identity": True,
        "contact": True,
        "education": True,
        "experience": False,
        "technical_skills": False,
        "projects": True,
        "summary": True,
        "certifications_achievements": False,
    }
    score, accepted = classify_evidence(exactly_55)
    assert score == 55 and not accepted
    assert not is_resume_score(55)
    assert is_resume_score(56)

    illustrated = root / "illustrated.pdf"
    create_pdf(illustrated, RESUME, image=True)
    assert validate_pdf(illustrated).status == "resume"

    hidden = root / "hidden.pdf"
    create_pdf(hidden, "Hidden keyword stuffing text that should not be accepted.", (1, 1, 1))
    try:
        validate_pdf(hidden)
    except InvalidDocument as exc:
        assert exc.status == "hidden"
    else:
        raise AssertionError("white hidden text was not detected")

    encrypted = root / "encrypted.pdf"
    create_pdf(encrypted, RESUME, encrypted=True)
    try:
        validate_pdf(encrypted)
    except InvalidDocument as exc:
        assert exc.status == "encrypted"
    else:
        raise AssertionError("encrypted PDF was not rejected")

    ten_pages = root / "ten-pages.pdf"
    create_pdf(ten_pages, RESUME, pages=10)
    assert validate_pdf(ten_pages).status == "resume"
    eleven_pages = root / "eleven-pages.pdf"
    create_pdf(eleven_pages, RESUME, pages=11)
    try:
        validate_pdf(eleven_pages)
    except InvalidDocument as exc:
        assert exc.status == "pages"
    else:
        raise AssertionError("11-page PDF was not rejected")

    corrupt = root / "corrupt.pdf"
    corrupt.write_bytes(b"not a PDF")
    try:
        validate_pdf(corrupt)
    except InvalidDocument as exc:
        assert exc.status == "corrupt"
    else:
        raise AssertionError("corrupt PDF was not rejected")

    valid_path = root / "worker-fixture.pdf"
    create_pdf(valid_path, RESUME)
    with patch(
        "app.modules.resume_validation.processor.subprocess.run",
        return_value=SimpleNamespace(returncode=0, stdout=b"x" * 513),
    ):
        try:
            validate_pdf(valid_path)
        except ProcessingFailure:
            pass
        else:
            raise AssertionError("oversized worker response was not rejected")
    with patch(
        "app.modules.resume_validation.processor.subprocess.run",
        return_value=SimpleNamespace(returncode=1, stdout=b""),
    ):
        try:
            validate_pdf(valid_path)
        except ProcessingFailure:
            pass
        else:
            raise AssertionError("worker failure was not surfaced")

    from io import StringIO
    import logging
    log = StringIO()
    handler = logging.StreamHandler(log)
    logger = logging.getLogger()
    logger.addHandler(handler)
    try:
        asyncio.run(check_api(root / "api"))
    finally:
        logger.removeHandler(handler)
    assert not any(marker in log.getvalue() for marker in
                   ("Jane Example", "jane@example.test", "555 234", "fixture-session", "validation-csrf"))
    restart = Uploads(root / "restart")
    restart.startup()
    abandoned = restart.root / (uuid4().hex + ".pdf")
    create_pdf(abandoned, RESUME)
    fresh = Uploads(restart.root)
    fresh.startup()
    assert not abandoned.exists() and not fresh.validation_results


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        run(directory)
    print("Resume validation checks passed")
