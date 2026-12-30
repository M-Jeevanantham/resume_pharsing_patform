"""Synthetic single-open, evidence, ambiguity, privacy and channel checks."""
from multiprocessing.shared_memory import SharedMemory
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pymupdf

from app.modules.extraction.channel import LIMIT, publish, receive
from app.modules.extraction.model import ExtractionFailure, Field, Line
from app.modules.extraction.parser import parse
from app.modules.resume_validation.processor import validate_pdf
from app.modules.resume_validation.worker import analyze


def must_fail(operation):
    try:
        operation()
    except ExtractionFailure:
        return
    raise AssertionError("Expected a bounded extraction failure")


def run(path):
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((40, 60), """Jane Example
jane@example.test
https://github.com/example
Education
Degree: MSc
Institution: Example University
Graduation date: 2022
Technical Skills
Python, Docker
Certifications
Name: Cloud Basics
Issuer: Example Institute""", fontsize=11)
        page.insert_text((315, 60), """Work Experience
Company: Alpha
Start date: February 2023
End date: 2024
Responsibilities: Maintain systems
Company: Beta
Start date: 2025
End date: 2024
Achievements
Title: Example Award
Date: 2023""", fontsize=11)
        document.save(path)

    memory = SharedMemory(create=True, size=LIMIT)
    try:
        with patch.object(pymupdf, "open", wraps=pymupdf.open) as opened:
            outcome = analyze(path, memory.name)
            assert opened.call_count == 1
        snapshot = receive(memory, outcome["length"])
        must_fail(lambda: receive(memory, LIMIT + 1))
        must_fail(lambda: publish(memory.name, {"text": "x" * LIMIT}))
        must_fail(lambda: receive(memory, publish(memory.name, {"text": "", "fields": {}})))
    finally:
        memory.close()
        memory.unlink()

    result = validate_pdf(path)
    assert result.snapshot == snapshot and "Jane" not in repr(result)
    fields = snapshot["fields"]
    personal = fields["personal"]
    assert personal["name"]["value"] == "Jane Example"
    assert personal["email"]["value"] == "jane@example.test"
    assert personal["github"]["value"] == "https://github.com/example"
    assert personal["phone"]["state"] == "not_present"
    alpha, beta = fields["experience"]
    assert alpha["company"]["value"] == "Alpha" and beta["company"]["value"] == "Beta"
    assert alpha["start date"]["value"] == "2023-02"
    assert alpha["responsibilities"]["value"] == "Maintain systems"
    assert beta["responsibilities"]["state"] == "not_present"
    assert beta["start date"]["state"] == "uncertain" and beta["end date"]["value"] is None
    assert fields["education"][0]["graduation date"]["value"] == "2022"
    assert fields["certifications"][0]["issuer"]["value"] == "Example Institute"
    assert fields["achievements"][0]["title"]["value"] == "Example Award"
    assert [m["value"] for m in fields["skills"]] == ["Python", "Docker"]
    source = fields["skills"][0]["sources"][0]
    assert source["section"] == "skills" and source["line"]["page"] == 1
    assert source["line"]["bounds"][0] == 40
    line = lambda text: Line(1, (10, 10, 120, 30), text)
    ambiguous = parse([line("a@example.test"), line("b@example.test")])
    assert ambiguous["personal"]["email"].state == "uncertain"
    assert ambiguous["personal"]["email"].value is None
    assert not ambiguous["experience"]
    degrees = parse([line("Education"), line("BSc Physics"), line("Graduation date: 2021"),
                     line("MSc Physics"), line("Graduation date: 2023")])["education"]
    assert [row["graduation date"].value for row in degrees] == ["2021", "2023"]
    assert degrees[1]["degree"].confidence == "medium"
    wide = parse([Line(1, (10, 5, 500, 15), "Alex Example"),
                  Line(1, (10, 30, 120, 44), "Experience"),
                  Line(1, (290, 30, 420, 44), "Education"),
                  Line(1, (10, 50, 180, 64), "Company: First"),
                  Line(1, (290, 50, 490, 64), "Degree: MSc"),
                  Line(1, (10, 70, 180, 84), "Start date: 2022"),
                  Line(1, (290, 70, 490, 84), "Start date: 2020")])
    assert wide["experience"][0]["start date"].value == "2022"
    assert wide["education"][0]["start date"].value == "2020"
    must_fail(lambda: Field("extracted", "high", "unsupported"))
    must_fail(lambda: parse([line("x" * 1_000_001)]))
    assert parse([line("a" * 900_000 + "@")])["personal"]["email"].value is None
    print("PASS: one PDF open, two columns, six categories, ambiguity and channel limits")


def common_formats(path):
    text = """R.K. Example
alex@example.test | +91 98765 43210 | github.com/example
linkedin.com/in/fixture
Work Experience
Software Engineer at Example Labs
Jan 2021 - Mar 2023
- Built backend services
- Improved deployment reliability
DevOps Engineer | Example Systems
Apr 2023 - Present
- Maintained Linux systems
Education
B.Tech in Computer Science
Example University
2017 - 2021
CGPA: 8.4/10
Certifications
Cloud Associate
Container Engineer
Achievements
First Prize - Hackathon
Technical Skills: Python, Docker, Kubernetes
Databases: PostgreSQL, Redis"""
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((40, 50), text, fontsize=11)
        pdf.save(path)
    result = validate_pdf(path)
    snapshot = result.snapshot
    assert "Python, Docker" in snapshot["text"] and "alex@example.test" not in snapshot["text"]
    fields = snapshot["fields"]
    contact = fields["personal"]
    assert contact["name"]["value"] == "R.K. Example"
    assert contact["github"]["value"] == "github.com/example"
    assert contact["linkedin"]["value"] == "linkedin.com/in/fixture"
    assert contact["phone"]["value"] == "+91 98765 43210"
    first, second = fields["experience"]
    assert first["company"]["value"] == "Example Labs"
    assert first["designation"]["value"] == "Software Engineer"
    assert first["start date"]["value"] == "2021-01" and first["end date"]["value"] == "2023-03"
    assert first["company"]["confidence"] == "medium"
    assert len(first["responsibilities"]["sources"]) == 2
    assert second["company"]["value"] == "Example Systems"
    assert second["start date"]["value"] == "2023-04"
    assert second["end date"]["state"] == "not_present" and second["current status"]["value"] == "Present"
    assert second["responsibilities"]["value"] == "Maintained Linux systems"
    school, = fields["education"]
    assert school["degree"]["value"] == "B.Tech" and school["specialization"]["value"] == "Computer Science"
    assert school["institution"]["value"] == "Example University"
    assert school["start date"]["value"] == "2017" and school["graduation date"]["value"] == "2021"
    assert school["cgpa"]["value"] == "8.4/10"
    assert [c["name"]["value"] for c in fields["certifications"]] == ["Cloud Associate", "Container Engineer"]
    assert fields["achievements"][0]["title"]["value"] == "First Prize - Hackathon"
    assert [s["value"] for s in fields["skills"]] == ["Python","Docker","Kubernetes","PostgreSQL","Redis"]
    assert fields["skills"][0]["sources"][0]["line"]["text"].startswith("Technical Skills:")

    def fixture(*lines):
        return parse([Line(1, (10, i*20, 300, i*20+12), t) for i, t in enumerate(lines)])
    header = fixture("Software Engineer", "2020 - 2024", "github.com/1234567890")["personal"]
    assert not header["name"].value and not header["phone"].value
    labelled = fixture("Name: Alex Example | Email: alex@example.test | Mobile: 9876543210")["personal"]
    assert labelled["name"].value == "Alex Example" and labelled["email"].value == "alex@example.test"
    assert labelled["phone"].value == "9876543210"
    jobs = fixture("Experience","Example Labs | Data Analyst | 05/2021 \u2013 02/2022",
                   "Engineer at Example Systems", "2025 to 2020")["experience"]
    assert jobs[0]["start date"].value == "2021-05" and jobs[0]["end date"].value == "2022-02"
    assert jobs[1]["start date"].state == jobs[1]["end date"].state == "uncertain"
    separate = fixture("Experience", "Software Engineer", "Example Labs (2020 - 2022)",
                       "Systems Analyst", "Example Solutions", "2023 - Present")["experience"]
    assert [row["company"].value for row in separate] == ["Example Labs", "Example Solutions"]
    assert separate[0]["end date"].value == "2022" and separate[1]["start date"].value == "2023"
    assert fixture("Education", "B.Tech | Example College | CGPA 9.2/10")["education"][0]["cgpa"].value == "9.2/10"
    assert not fixture(" " * 200000 + "2020 - 2024")["personal"]["phone"].value
    print("PASS: compact contacts, distinct jobs, ranges, education, certificates, awards and inline skills")


def name_headers():
    def name(*lines):
        rows = [Line(1, (10, 20*i, 260, 20*i+15), text) for i, text in enumerate(lines)]
        return parse(rows)["personal"]["name"]

    for header in ("R.K. Example", "Example.K", "Example.K.", "R.K.Example", "Example K.R.",
                   "R. K. Example", "R.Example", "Example.K.R", "R.K. O'Neil", "A. Example-Smith"):
        value = name(header + " | candidate@example.test")
        assert value.value == header and value.confidence == "medium", header
        assert value.sources[0].line.text.startswith(header)
    assert name("RESUME", "Example.K").value == "Example.K"
    assert name("Curriculum Vitae", "R.K. Example").value == "R.K. Example"
    assert name("Name: Example.K").confidence == "high"
    assert name("R.K. Example", "Name: Another Person").state == "uncertain"
    for header in ("R.K.", "R. K.", "B.Tech", "M.Sc Computer Science", "B.E. Computer Science",
                   "Software Engineer", "github.com", "candidate@example.test", "Example..K",
                   "example.test", "www.example.com", "K." * 20000):
        assert name(header).value is None, header[:30]
    print("PASS: joined initials, preserved evidence, ambiguity and invalid headers")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder) / "synthetic.pdf")
        common_formats(Path(folder) / "common.pdf")
        name_headers()
