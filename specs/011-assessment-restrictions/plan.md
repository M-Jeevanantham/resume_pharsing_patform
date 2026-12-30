# F11 plan

Use a 30-second tab lease, deduplicate event UUIDs and coalesce fullscreen and visibility transitions. Persist type, time, sequence and action only. Never collect clipboard data.

Components comprise backend/app/modules/assessment.py, fullstack.py, frontend/src/features/auth/Login.tsx. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).
