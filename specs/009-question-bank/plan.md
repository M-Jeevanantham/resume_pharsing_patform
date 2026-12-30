# F09 plan

Validate the D041 bank and persist version, topic, marks, options and key in server-only snapshots. Never reconstruct missing historical metadata.

Components comprise backend/app/modules/assessment.py, screening.py. Follow the shared [API](../api-contracts.md), [data model](../data-model.md) and [approved dependency set](../architecture.md). Preserve earlier records, then exercise the acceptance fixture. For failed changes use the [offline recovery procedure](../../docs/RECOVERY.md).
