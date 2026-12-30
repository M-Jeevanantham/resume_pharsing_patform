# F12 plan

Score saved choices against the assigned snapshot in one write transaction. Check deadlines on startup and every two seconds. Return generic completion without marks.

Components comprise backend/app/main.py, backend/app/modules/fullstack.py. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).
