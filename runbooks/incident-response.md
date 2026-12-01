# Incident response baseline

## Trigger conditions

- Suspected cross-tenant access
- Credential or secret exposure
- Unauthorized publication
- Data integrity mismatch
- Tampering or audit-chain failure
- Malicious or exfiltration-capable prompt input
- Security model or policy bypass

## Immediate actions

1. Open an incident and assign an incident commander.
2. Preserve correlation IDs and relevant audit events.
3. Isolate affected tenants or services as authorized.
4. Pause publication and affected ingestion workflows.
5. Revoke implicated credentials or service identities.
6. Coordinate with legal and privacy stakeholders.
7. Document all actions and evidence in the incident record.

## Recovery and closure

- Verify source and artifact integrity.
- Confirm no unauthorized artifact remains accessible.
- Reconcile affected jobs and publish versions.
- Complete a tenant and audit notification decision.
- Record root cause, corrective actions and prevention work.
