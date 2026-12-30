# F14 review, 2026-12-25

Apply process quotas, coded request measurements and throttles. Capture a redacted SQLite backup and accepted files offline. Check digests and references before accepting restore.

Synthetic coverage only. See docs/RECOVERY.md for storage protection and production policy decisions. See the [combined evidence record](../../docs/COMPLETION_REVIEW.md). This packet consolidates the existing requirements and D046 implementation after the approved plan. It does not assert prior phase acceptance.

F14-02 follow-up met the proposed warm synthetic serial admission target on Ubuntu. Four isolated single-use processes import PyMuPDF before receiving any private path, with no document reuse. The same CPU and address-space or job limits apply. See docs/COMPLETION_REVIEW.md for failures and timing limits.

## LOG-01 to LOG-03 review
D052 uses a dedicated application logger with UTC output, isolated request context and an outer ASGI wrapper for streamed responses. Existing security headers, quotas and status handling remain. The production app enables file logging during lifespan. Synthetic apps supplied with test settings do not write to default storage. Error categories replace exception text. An interrupted response can retain its original HTTP status while reporting RESPONSE_FAILED.

Ran wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test. The spaCy probe, check_logging.py and all seven earlier suites passed after refining OAuth redirects. Checked simultaneous responses, route parameters, unknown paths, credentials and error redaction, interrupted streams, rotation and failed writes. The live viewer command with a two-second timeout matched the X-Request-ID on a proxied anonymous session request. Mode 600 on the Ubuntu file. The Windows double-click window itself was not tested. No Google Cloud change or third-party events captured.
