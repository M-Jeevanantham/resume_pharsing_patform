# F11 review, 2026-12-25

Use a 30-second tab lease, deduplicate event UUIDs and coalesce fullscreen and visibility transitions. Persist type, time, sequence and action only. Never collect clipboard data.

Browser APIs are best effort. Native fullscreen permission, mobile interruptions and real duplicate-tab behavior require device checks. See the [combined evidence record](../../docs/COMPLETION_REVIEW.md). This packet consolidates the existing requirements and D046 implementation after the approved plan. It does not assert prior phase acceptance.

D049 supersedes the earlier event list. See ../admin-exam-review.md. One shared counter covers right-click, copy/paste and tab changes. The browser prevents clipboard and context menu defaults. Server time and tab ownership remain authoritative.
