import json
import re
import sys
from pathlib import Path

if __name__ == "__main__":
    # Isolated mode excludes the application package from the search path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from app.modules.worker_limits import constrain
    constrain()

from app.modules.extraction.channel import publish
from app.modules.extraction.parser import layout_lines, parse, sections

import pymupdf

WEIGHTS = {
    "identity": 15,
    "contact": 10,
    "education": 15,
    "experience": 20,
    "technical_skills": 20,
    "projects": 10,
    "summary": 5,
    "certifications_achievements": 5,
}
MAX_TEXT_CHARS = 1_000_000
MAX_BLOCKS = 20_000
PAGE_BOUNDS_TOLERANCE = 1.0
EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d ().-]{7,}\d)(?!\w)")
TECH = re.compile(
    r"\b(?:python|java|javascript|typescript|c\+\+|c#|sql|aws|azure|gcp|"
    r"kubernetes|docker|terraform|linux|fastapi|react|pytorch|git|"
    r"ansible|jenkins|github actions|machine learning|deep learning)\b",
    re.IGNORECASE,
)
HEADINGS = {
    "education": re.compile(r"\b(?:education|academic background|qualifications|university|college)\b", re.I),
    "experience": re.compile(r"\b(?:work experience|professional experience|employment history|career history)\b", re.I),
    "technical_skills": re.compile(r"\b(?:technical skills|skills|technology stack|technical expertise)\b", re.I),
    "projects": re.compile(r"\b(?:projects|selected projects|personal projects)\b", re.I),
    "summary": re.compile(r"\b(?:professional summary|summary|profile|objective|about me)\b", re.I),
    "certifications_achievements": re.compile(
        r"\b(?:certifications?|achievements?|awards?|accomplishments?)\b", re.I
    ),
}
NON_RESUME = re.compile(
    r"\b(?:invoice|receipt|bank statement|syllabus|recipe|meeting minutes)\b",
    re.I,
)


def classify_evidence(evidence):
    score = sum(WEIGHTS[name] for name, present in evidence.items() if present and name in WEIGHTS)
    return score, is_resume_score(score)


def is_resume_score(score):
    return score > 55


def outside_page(bbox, page_width, page_height):
    x0, y0, x1, y1 = bbox
    return (
        x0 < -PAGE_BOUNDS_TOLERANCE
        or y0 < -PAGE_BOUNDS_TOLERANCE
        or x1 > page_width + PAGE_BOUNDS_TOLERANCE
        or y1 > page_height + PAGE_BOUNDS_TOLERANCE
    )


def analyze(path, channel=None):
    with pymupdf.open(path) as document:
        if not document.is_pdf:
            return {"status": "corrupt"}
        if document.needs_pass:
            return {"status": "encrypted"}
        if not 1 <= document.page_count <= 10:
            return {"status": "pages"}

        page_texts = []
        layout = []
        total_chars = 0
        total_blocks = 0
        total_images = 0
        hidden_chars = 0
        first_span_layout = None
        for page in document:
            page_data = page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT, sort=True)
            page_lines = []
            total_images += len(page.get_images(full=True))
            for block in page_data.get("blocks", []):
                if block.get("type") != 0:
                    continue
                total_blocks += 1
                for line in block.get("lines", []):
                    spans = line.get("spans", [])
                    for span in spans:
                        text = span.get("text", "")
                        total_chars += len(text)
                        if first_span_layout is None and text.strip():
                            first_span_layout = (
                                span.get("bbox", (0, 0, 0, 0)),
                                span.get("size", 0),
                                page.rect.width,
                                page.rect.height,
                            )
                        x0, y0, x1, y1 = span.get("bbox", (0, 0, 0, 0))
                        is_outside_page = outside_page(
                            (x0, y0, x1, y1), page.rect.width, page.rect.height
                        )
                        tiny_font = span.get("size", 0) <= 0.5
                        if (
                            (span.get("color") == 0xFFFFFF or is_outside_page or tiny_font)
                            and len(text.strip()) >= 20
                        ):
                            hidden_chars += len(text.strip())
                        page_lines.append(text)
            page_texts.append("\n".join(page_lines))
            if total_chars > MAX_TEXT_CHARS or total_blocks > MAX_BLOCKS:
                return {"status": "complex"}
            layout.extend(layout_lines(page.number + 1, page_data))

        text = "\n".join(page_texts)
        visible_text = text.strip()
        if hidden_chars >= 20:
            return {"status": "hidden"}
        if not visible_text:
            return {"status": "scan" if total_images else "unreadable"}
        words = re.findall(r"\b[\w+#.]+\b", visible_text)
        if (
            len(visible_text) < 20
            or len(words) < 4
            or sum(char.isalnum() for char in visible_text) / len(visible_text) < 0.3
        ):
            return {"status": "unreadable"}

        first_lines = [line.strip() for line in page_texts[0].splitlines() if line.strip()][:5]
        first_line = first_lines[0] if first_lines else ""
        name_words = first_line.split()
        if first_span_layout:
            first_span_bbox, first_font_size, _, page_height = first_span_layout
        else:
            first_span_bbox, first_font_size, page_height = (0, 0, 0, 0), 0, 0
        identity = (
            2 <= len(name_words) <= 4
            and all(re.fullmatch(r"[A-Za-z][A-Za-z'-]*", word) for word in name_words)
            and not NON_RESUME.search(first_line)
            and first_span_bbox[1] <= page_height * 0.45
            and first_font_size > 0
        )
        evidence = {
            "identity": identity,
            "contact": bool(EMAIL.search(text) or PHONE.search(text)),
            "education": bool(HEADINGS["education"].search(text)),
            "experience": bool(HEADINGS["experience"].search(text)),
            "technical_skills": bool(
                HEADINGS["technical_skills"].search(text) and TECH.search(text)
            ),
            "projects": bool(HEADINGS["projects"].search(text)),
            "summary": bool(HEADINGS["summary"].search(text)),
            "certifications_achievements": bool(
                HEADINGS["certifications_achievements"].search(text)
            ),
        }
        _, is_resume = classify_evidence(evidence)
        if is_resume and channel:
            # Keep identity and contact headers out of competency evidence.
            skill_text = "\n".join(source.line.text for section, rows in sections(layout)
                                   if section not in ("personal", "other") for source in rows)
            snapshot = {"text": skill_text or " ", "fields": parse(layout)}
            return {"status": "resume", "length": publish(channel, snapshot)}
        return {"status": "resume" if is_resume else "not_resume"}


if __name__ == "__main__":
    try:
        outcome = analyze(sys.argv[1], sys.stdin.readline(128).strip())
    except (pymupdf.FileDataError, pymupdf.mupdf.FzErrorBase, ValueError):
        outcome = {"status": "corrupt"}
    except (OSError, RuntimeError):
        print('{"status":"worker_error"}', file=sys.stdout)
        sys.exit(2)
    print(json.dumps(outcome, separators=(",", ":")))
