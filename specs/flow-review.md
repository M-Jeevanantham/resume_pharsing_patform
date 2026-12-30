# Specification and implementation review, 2026-12-25

Use system-specification sections 14 and 47 with the binding decision log. Original phase order is 00 through 14. The 015 folder is UI maintenance under D044. Only packets 000 through 005 and that maintenance packet exist. Code presence is not evidence of phase acceptance.

The table below captures the pre-change audit. See [the post-change review](../docs/FLOW_REVIEW.md) for results and remaining work.

| Phase | Observed before D045 |
|---|---|
| 00 Foundation | React/Vite and FastAPI present. No Git metadata to reconstruct implementation history. |
| 01 Authentication | D040 adds manual accounts and administrator provisioning alongside Google. Keep both. Live callback retest open. |
| 02 Database | SQLAlchemy/Alembic foundation exists. fullstack.init_db separately creates runtime SQLite tables. Reconciliation needs a migration plan and backup test. |
| 03 Upload | Bounded private PDF receipts exist. Session-only guards also admit admin sessions. |
| 04 Validation | Worker and D036 threshold exist. OS resource isolation remains open. |
| 05 Extraction | D043 shares one validation/extraction open. EXT-009 still lacks irregular-layout and stale-session coverage. |
| 06 Recognition | Alias search credits learning, interest and negative claims. D039 applies only to Phase 05. PhraseMatcher, reviewed model, controlled fuzzy matching and full evidence classification remain pending. |
| 07 Matching | Separate D041 weights exist. Missing uncertainty bounds, configuration validation and versioned breakdowns. |
| 08 Eligibility | D042 threshold and 30-day records implemented. No uncertainty retry gate. File rename and database commit need recovery. |
| 09 Bank | D041 sample bank and persisted snapshots exist. Missing validation and explicit versioning. |
| 10 Assessment | UI starts immediately on eligibility, skipping instructions. No answer revision checks or server-driven remaining time in UI. |
| 11 Restrictions | Blur alone counts. Missing event deduplication, accessible warnings, durable incident history and several restrictions. |
| 12 Submission | Manual scoring exists. Expiry depends on browser activity. Save, violation and finalization writes can race. |
| 13 Dashboard | Counts every eligible applicant as accepted, uses expiring rows for rejected count, renders duplicate statistics. D022 and D023 require completed results and cumulative rejection operations. |
| 14 Recovery | No demonstrated restore, sustained load, full accessibility review or production isolation. |

## Corrective maintenance phase approved by D045

Candidates need reliable screening, a deliberate assessment start, restored answers and a single durable result. Administrators need counts that survive rejection expiry. Preserve Google and manual sign-in, D042, D043 and shadcn/ui. Retain existing data. No new dependencies, schema changes or historical data rewrites. Use additive API fields. Revert code together if needed.

1. FLOW-01 after EXT-009 checks, restrict resume operations to candidates. Test 403 for admin and no count change.
2. FLOW-02 after FLOW-01, classify explicit negative, interest and learning claims before matching, deduplicate aliases and compute confirmed and possible coverage. Retry inadequate or threshold-crossing evidence without rejection writes. Validate both profile totals and 20 unique four-option questions with valid keys. Keep the unresolved Phase 06 model decision separate.
3. FLOW-03 after FLOW-02, show instructions before starting. Preserve order and 900-second deadline. Serialize start, save and submission. Reject stale answer saves. Recover overdue attempts on startup and periodically. Confirm one result after retries. Use visibility changes for tab switches and show three accessible warnings. Defer new durable incident schema and full browser restrictions to separate review.
4. FLOW-04 after FLOW-03, report four primary cards and mutually exclusive role counts. Verify a completed dual qualifier with zero marks plus a pending attempt and two rejection operations gives accepted 1, rejected 2 and total 3 even after personal record expiry.
5. FLOW-05 after FLOW-04, run isolated regression and browser checks, document evidence and stop for acceptance. Do not run migrations or startup cleanup on the user's database.

Risks include incorrect claim scope, repeated attempts, changed API clients and reporting discrepancies. Preserve uncertain outcomes for retry, keep score details off candidate APIs, test invalid and repeated requests and retain historical records.
