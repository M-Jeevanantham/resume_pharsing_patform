# F14 tasks

| Task | Dependency | Work | Files | Acceptance | Status |
|---|---|---|---|---|---|
| F14-01 | F13, D046 | Limit resource abuse and recover a verified private database and pdf pair | backend/app/core/monitor.py, backend/app/modules/worker_limits.py, backend/recovery.py | AC-F14 | Implemented with limits in notes |
| F14-02 | F14-01 | Verify the local workflow | check_recovery.py and check_performance.py | AC-F14 | Local review recorded, acceptance pending |

LOG-01 through LOG-03 approved under D052. See plan.md for dependencies and implementation-notes.md for evidence.
