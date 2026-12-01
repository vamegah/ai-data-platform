# Project plan

## Work streams

| Work stream | Phase 0-1 | Phase 2-3 | Phase 4 |
|---|---|---|---|
| Product | Buyer, scope and metric approval | UAT scripts and review UX | Release adoption criteria |
| Architecture | Tenant, storage and provider decisions | Integration contracts and manifests | Capacity and recovery validation |
| Platform engineering | Identity, metadata, storage and jobs | Parsing, transforms and publishing | Hardening and deployment automation |
| Security/privacy | Threat model and policy design | DLP, authorization and audit validation | Independent test and risk acceptance |
| Quality engineering | Fixtures and traceability | Golden, integration and replay suites | Full release gates |
| Operations | Telemetry and runbook design | Quotas and alert rules | Restore, load and incident drills |
| Documentation | Decision log and API intent | Operator and steward workflows | Final guides and acceptance evidence |

## Milestone schedule

| Milestone | Target | Required evidence |
|---|---|---|
| M0 Scope approved | End of week 2 | Buyer, vertical, deployment and metric decisions |
| M1 Secure foundation | End of week 5 | Tenant-safe ingest, raw landing and audit trail |
| M2 Deterministic transformation | End of week 8 | Golden corpus and replay acceptance |
| M3 Policy-gated publication | End of week 10 | RAG and structured publish manifests |
| M4 MVP release candidate | End of week 12 | Security, load, restore and UAT gates |
| M5 Enterprise R1 pilot | Month 6 | SSO, incremental ingest, indexing and pilot SLOs |

## Work breakdown

### Phase 0

- Interview 5 or more representative customers
- Select initial buyer and vertical
- Confirm deployment and data residency constraints
- Assemble golden corpus and PII fixtures
- Approve threat model and success criteria

### Foundation

- Identity and tenant boundary
- Source registration and uploads
- PostgreSQL snapshot adapter
- S3-compatible storage adapter
- Metadata catalog and audit append-only service
- Durable workflow engine
- API request and problem-detail conventions

### Transformation

- Canonical document and record models
- PDF, DOCX, CSV, XLSX and JSON parsers
- OCR adapter boundary
- Schema inference and profiling
- Cleaning and rule operators
- Review queues
- Deterministic replay and provenance

### Publishing

- JSONL, CSV and Parquet writers
- RAG chunking and ACL metadata
- Publish manifest validation
- Quality and policy gates
- Dataset version and artifact APIs

### Hardening

- Performance benchmark
- Tenant isolation and authorization suite
- Malicious-file and prompt-injection suite
- Restore drill and runbooks
- Accessibility review
- API and operations documentation
