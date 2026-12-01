# Operations and recovery

## Job execution

- Idempotent mutation operations
- Durable checkpoints
- Retry with bounded exponential backoff
- Dead-letter or quarantine behavior
- Cancellation with safe cleanup
- No duplicate published version after partial commits

## Observability

- Request and trace IDs for all jobs
- Correlation IDs across asynchronous stages
- Stage-level duration and error metrics
- Per-tenant cost and usage metrics
- Actionable UI and API failure diagnostics

## Quotas

- Upload size and file count
- Concurrent jobs
- Processed bytes and pages
- Compute time
- Model tokens
- Retrieval operations
- Stored assets

## Recovery objectives

| Objective | Proposed target |
|---|---:|
| RPO | <=1 hour |
| RTO | <=4 hours |

## Required runbooks

- Ingestion failure and quarantine
- Worker crash and resume
- Object-store outage
- Metadata database failure
- Model timeout or provider outage
- Partial publish reconciliation
- Retention deletion and legal hold
- Tenant offboarding
- Restore and data integrity verification

## Backup and restore

- Encrypted backups
- Environment-separated recovery procedures
- Restore drills on release and quarterly thereafter
- Integrity verification before restored service acceptance
