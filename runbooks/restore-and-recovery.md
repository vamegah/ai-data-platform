# Restore and recovery runbook

## Preconditions

- Identify the recovery point and affected tenant or region.
- Verify backup integrity and encryption status.
- Confirm restore environment capacity.
- Record an incident and recovery owner.

## Restore sequence

1. Restore PostgreSQL metadata from the latest verified backup or snapshot.
2. Restore or validate tenant object-store prefixes and versioned objects.
3. Replay audit integrity-chain verification.
4. Reconcile checkpoint and workflow state.
5. Restart ingestion and publication workers only after integrity checks pass.
6. Validate representative source and artifact checksums.
7. Execute tenant-scoped smoke and authorization tests.

## Acceptance

- RPO and RTO are measured against approved targets.
- No duplicate publication is created.
- No cross-tenant resource is exposed.
- Audit events include the restore and reconciliation actions.
