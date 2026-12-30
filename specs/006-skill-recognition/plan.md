# F06 plan

Use exact aliases, PhraseMatcher when available and bounded RapidFuzz suggestions. Keep suggestions uncertain and deduplicate canonical names.

Components comprise backend/app/modules/screening.py. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).

## F06-02 Linux verification

Following D046 and the request to proceed with the isolated development plan, use the existing Ubuntu 26.04 WSL distribution with Python 3.14. Keep the Windows application control policy, application contracts, D039 parser and matching weights unchanged. Do not copy or migrate Windows data. Isolate the Linux service in a private user-local directory so its SQLite, temporary PDFs and accepted files stay on one Linux filesystem. A launcher check must fail if the real English model or PhraseMatcher is unavailable. Test on synthetic phrases, validate the lock and run the existing backend regressions. Use synthetic temporary storage for verification. A failed check must not activate the service.

## DEV-01 proposed local startup shortcut
The owner wants to avoid retyping WSL and Vite commands. A root start.cmd should resolve its own folder, run the existing Ubuntu backend and Windows frontend in separate terminals, and show the localhost:5176 URL. Keep ports 8016 and 5176, existing data paths and dependencies. Never stop other processes. Show errors for unavailable commands or occupied ports. Check path handling and launch arguments without touching real data. Document double-click startup and Ctrl+C shutdown. No application changes.

DEV-01 approved and implemented under D051. Verified the dry run in a nested directory, both occupied ports, simulated available ports and a missing prerequisite. Cold launch remains unverified because both servers were running.
