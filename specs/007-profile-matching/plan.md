# F07 plan

Sum D041 skill weights by group. Compute lower and upper bounds and store versioned eligible breakdowns. Reject invalid totals.

Components comprise backend/app/modules/screening.py, fullstack.py. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).
