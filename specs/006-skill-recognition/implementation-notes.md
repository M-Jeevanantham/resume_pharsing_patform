# F06 review, 2026-12-25

Use exact aliases, PhraseMatcher when available and bounded RapidFuzz suggestions. Keep suggestions uncertain and deduplicate canonical names.

Exact rules and RapidFuzz verified. Windows Application Control blocks spaCy native imports. Ubuntu 26.04 WSL passed the English model and PhraseMatcher checks under D047. See the [combined evidence record](../../docs/COMPLETION_REVIEW.md). This packet consolidates the existing requirements and D046 implementation after the approved plan. It does not assert prior phase acceptance.

The serve command verifies the trained English model metadata and tests PhraseMatcher directly before starting the single worker. The matcher uses the tokenizer with statistical pipeline components excluded. The test command supplies a disposable RI_STORAGE_ROOT per script. See the D047 section in the review for measurements and origin checks.
