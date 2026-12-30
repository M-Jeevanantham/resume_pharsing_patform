# F06 Skill Recognition

As a candidate, I need to recognize supported technical claims without crediting interest or negation.

Scope follows [F06](../functional-requirements.md), [D046](../decision-log.md), the [approved batches](../completion-plan.md) and the preceding phase. Apply [privacy and quality requirements](../non-functional-requirements.md) and the [failure catalogue](../failure-scenarios.md). Keep authentication and authorization server-side. Technical failures remain retryable. External processing and deployment are out of scope.

Exact rules and RapidFuzz verified. Windows Application Control blocks spaCy native imports. Ubuntu 26.04 WSL passed the English model and PhraseMatcher checks under D047.
