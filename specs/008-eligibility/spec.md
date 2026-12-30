# F08 Eligibility

As a candidate, I need to receive a retry instead of a rejection after uncertain parsing or storage failure.

Scope follows [F08](../functional-requirements.md), [D046](../decision-log.md), the [approved batches](../completion-plan.md) and the preceding phase. Apply [privacy and quality requirements](../non-functional-requirements.md) and the [failure catalogue](../failure-scenarios.md). Keep authentication and authorization server-side. Technical failures remain retryable. External processing and deployment are out of scope.

Same-volume hard links required. Orphan reconciliation is operator-assisted. No exactly-once guarantee across arbitrary crashes.
