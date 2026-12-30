# Failure and boundary scenarios

Proposed catalogue. Each ID also serves as its internal code. Apply the following invariants to every row. Never expose traces, paths, identities, answers or scores in errors or logs. Preserve committed data. Never count a technical error as rejection.

- Foundation and authentication failures create no permanent account or privileged session.
- Resume and matching operations use private temporary data. Purge on abandonment or final rejection. No durable rejected identifiers, including in recovery.
- Assessment recovery preserves the original deadline, snapshots and committed revisions. At most one result per attempt. Never report uncommitted answers as saved.
- Persistence recovery must reconcile private files with committed rows before access. Alert without personal data. Aggregate-only counters cannot guarantee exactly-once recovery across crashes.

ID / code | Feature | Trigger | Required behavior and recovery | Message or display rule
---|---|---|---|---
E001|Foundation|Missing root|Stop render and repair HTML|Missing application root
E002|Foundation|Occupied port|Fail or select a free port and restart|Local address unavailable
E003|Authentication|OAuth cancellation|Discard transaction and offer login|Sign-in cancelled.
E004|Authentication|Invalid state|Reject callback and restart flow|Please sign in again.
E005|Authentication|Invalid token|Deny session and restart|Google sign-in failed.
E006|Authentication|Unverified email|Deny session and retry after verification|Verify your Google email.
E007|Authentication|Expired session|Clear session and reauthenticate|Please sign in again.
E008|Authentication|Unauthorized administrator|Deny access and review provisioning|Access denied.
E009|Resume|Unsupported file|Discard and request PDF|Choose a PDF.
E010|Resume|Oversized file|Stop intake and discard partial data|Choose a smaller PDF.
E011|Resume|Corrupted PDF|Discard and retry|Export a new PDF.
E012|Resume|Encrypted PDF|Discard and retry|Provide an unlocked PDF.
E013|Resume|Image-only PDF|Discard and retry without OCR|Provide a PDF with selectable text.
E014|Resume|Non-resume|Discard and retry|Please upload a resume.
E015|Resume|Suspicious hidden text|Stop processing and request clean export|Please export a clean copy.
E016|Resume|Worker crash|Terminate job and replace worker|Processing failed. Please retry.
E017|Resume|Timeout|Terminate worker and reclaim capacity|Processing timed out. Please retry.
E018|Resume|Extraction uncertainty|Reprocess then request clearer input if unresolved|Please provide a clearer PDF.
E019|Matching|Invalid configuration|Stop decision and restore validated version|Processing unavailable. Try later.
E020|Matching|Invalid weights|Block scoring until totals validated|Processing unavailable. Try later.
E021|Matching|Ambiguous skill|Bound evidence and reprocess if decisive|Checking your document.
E022|Matching|Exactly 60|Exclude that profile if resolved and check the other|Checking your document.
E023|Matching|Both eligible|Activate once after durable write|Continue to assessment.
E024|Matching|Both upper bounds ≤60 with adequate extraction|Count final rejection once in active operation and purge|Exact F08 rejection message
E025|Matching|Engine failure|Abort and retry with validated configuration|Please try again.
E026|Assessment|Refresh|Restore committed answers, order, warnings and deadline|Restoring assessment.
E027|Assessment|Network interruption|Retry while time remains and flag unconfirmed changes|Connection lost. Check save status.
E028|Assessment|Backend restart|Recover deadlines and process overdue attempts|Restoring assessment.
E029|Assessment|Expiry|Close writes and submit once|Time is up. Submitting.
E030|Assessment|Third violation|Persist warning and submit immediately|Final warning. Submitting.
E031|Assessment|Duplicate events|Coalesce into original action|Show original warning only
E032|Assessment|Duplicate submission|Return existing state and resume pending evaluation|Show current submission status
E033|Assessment|Save races with submit|Serialize writes and reject late saves|Check submission status.
E034|Assessment|Invalid bank|Block start and restore validated bank|Assessment unavailable.
E035|Assessment|Evaluation failure|Keep submitted snapshot and retry evaluation|Submission received. Evaluation pending.
E036|Persistence|Database lock|Bound retries then report failure|Busy. Please retry.
E037|Persistence|Failed transaction|Roll back and reload durable state|Change could not be saved.
E038|Persistence|Failed move|Block activation and reconcile staging|Upload could not be finalized.
E039|Persistence|Failed cleanup|Restrict access and retry cleanup with coded alert|Cleanup pending.
E040|Persistence|Orphan file|Isolate and reconcile against durable references|Recovery in progress.
E041|Persistence|Rejection counter inconsistency|Flag uncertainty and review aggregates without reconstructing identities|Statistics under review.
E042|Persistence|Unauthorized PDF request|Deny and review access policy|Access denied.
