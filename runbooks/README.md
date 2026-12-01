# Operations runbooks

Runbooks are required as a release gate. The following minimum runbooks must be maintained:

- Ingestion failure and quarantine
- Malicious file handling
- Worker crash and checkpoint resume
- Object-store outage
- Metadata database outage
- Model provider timeout or outage
- Partial publication reconciliation
- Retention deletion and legal hold
- Tenant offboarding
- Restore and integrity verification
- Cross-tenant incident response
