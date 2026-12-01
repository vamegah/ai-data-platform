# MVP scope

## MVP capabilities

### Sources

- Manual file uploads
- CSV, XLSX, JSON, PDF and DOCX
- PostgreSQL snapshot reads with read-only credentials
- S3-compatible object storage

### Processing

- Malware and resource-limit defenses
- Canonical document and record intermediate representations
- Text/table extraction and OCR
- Schema inference and profiling
- Cleaning and lookup operators
- Deduplication and reviewable entity resolution
- Versioned pipeline DAGs
- Dry-run, preview and rollback

### Governance

- Classification and DLP
- Tenant, workspace, dataset and artifact authorization
- Quality gates and expiring waivers
- End-to-end lineage
- Append-only tamper-evident audit events
- Publish manifest and artifact ACL

### Outputs

- JSONL
- CSV
- Parquet
- RAG chunks with citations and ACL metadata
- Tenant-filtered metadata APIs

### Operations

- Durable jobs with checkpoints and retries
- Idempotent publication
- Quotas and tenant cost controls
- Traces, logs and stage-level metrics
- Container deployment and environment-separated configuration

## R1 additions

- OIDC/SSO and RBAC/ABAC
- Connector framework and scheduling
- Incremental ingestion
- Approval workflows
- Semantic classification and mapping review
- pgvector and tenant-filtered vector search
- Lineage UI
- Dataset versions
- Drift and quality score reporting

## R2 additions

- CDC and streaming ingestion
- Additional SaaS connectors
- Knowledge graph exports
- Multi-region deployment
- Private networking
- Enterprise DLP
- Scale-out Spark processing

## Explicit exclusions

- Universal video or audio understanding
- Arbitrary binary reverse engineering
- Full real-time synchronization
- Automatic master-data consolidation without human review
