"""Local one-thread synthetic measurements. No network, applicant storage or identity."""
import os
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from app.modules.files.upload import PageCounters
from app.modules.resume_validation.processor import validate_pdf
from app.modules.fullstack import AI_PROFILE, DEVOPS_PROFILE, SKILLS, gwsc
from app.modules.screening import claims
from check_validation import RESUME, create_pdf


def measure(root, counters):
    # One warm-up outside measurements. The PDF process starts fresh per invocation.
    claims("Python", SKILLS)
    print("logical processors", os.cpu_count(), "concurrency 1")
    for pages in (1, 10):
        path = root / f"synthetic-{pages}.pdf"
        create_pdf(path, RESUME, pages=pages)
        samples = []
        for _ in range(3):
            start = perf_counter()
            counters.inspect(path)
            received = perf_counter()
            result = validate_pdf(path)
            validated = perf_counter()
            recognized, possible = claims(result.snapshot["text"], SKILLS)
            matched = perf_counter()
            for profile in (AI_PROFILE, DEVOPS_PROFILE):
                gwsc(recognized, profile)
                gwsc(recognized + possible, profile)
            done = perf_counter()
            samples.append((received-start, validated-received, matched-validated, done-matched, done-start))
        print(pages, "pages (one text page), median ms: admission, validation+extraction, skills, bounds, total",
              [round(1000 * median(values), 3) for values in zip(*samples)])


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        counters = PageCounters()
        counters.start()
        try:
            measure(Path(folder), counters)
        finally:
            counters.close()
