# F14 plan

Apply process quotas, coded request measurements and throttles. Capture a redacted SQLite backup and accepted files offline. Check digests and references before accepting restore.

Components comprise backend/app/core/monitor.py, backend/app/modules/worker_limits.py, backend/recovery.py. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).

## F14-02 follow-up under C05 and UP-03
Candidates need faster initial PDF checks without sharing parser state or losing the ability to retry. Preserve the 10 second timeout, per-process quotas, four concurrent admissions, eligibility rules and HTTP contract. Target median under 100 ms for the existing synthetic one and ten page serial fixtures. Report startup and burst limitations. Worker failure must give a retryable error and shutdown must release idle children.

1. Start a bounded set of isolated one-document page counters at service startup. Send the generated path on a private pipe. After exit replace each used process. Handle failed starts without increasing the bound.
2. Exercise malformed PDFs, page limits, worker failure, shutdown, concurrent use, fixture timings, backend regressions and frontend build. Record the Google redirect preflight and deployment gaps. No new dependency, real account operation, deployment or migration.

## LOG-01 to LOG-03 - Local request diagnostics
Operators need to see each HTTP request reaching FastAPI, identify failures and inspect recent history after restarting. Record UTC time, severity, generated request ID, safe method, registered route template, status, elapsed milliseconds and coded causes. Correlate application events, including OAuth, with the request ID. Never record raw URLs, IDs from callers, query strings, credentials, headers, bodies, personal data, exception messages or tracebacks. Unknown paths use a fixed label. Provider pages and requests that never reach the backend cannot be observed by FastAPI.

1. LOG-01 extend the application middleware and existing coded events. Return X-Request-ID. Preserve status, privacy headers, metrics and authorization. Distinguish validation, throttling, storage and unexpected failures and interrupted streams.
2. LOG-02 show events in the terminal and private storage/logs/app.log with 5 MiB rotation and three backups. Add logs.cmd to follow Ubuntu output. Use console fallback on file failure. No new packages, schema changes or HTTP log viewer.
3. LOG-03 validate using synthetic success, redirects, validation, unknown routes, error and concurrency cases, sensitive canaries, rotation and failure fallback. Run isolated regressions and document operation. Restart only with approval because sessions and pending uploads are volatile.
