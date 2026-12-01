# Delivery plan

## Phase 0: Discovery

**Duration:** 2 weeks

### Activities

- Customer interviews
- Initial buyer and vertical selection
- Threat modeling
- Representative corpus and fixture collection
- Baseline benchmark planning

### Exit criteria

- Approved scope
- Representative source fixtures
- Baseline metrics
- Architecture and deployment decisions recorded

## Phase 1: Foundation

**Duration:** Weeks 3-5

### Deliverables

- Identity and tenant model
- Object and metadata storage
- Manual upload and source registration
- Immutable raw landing
- Durable orchestration
- Audit trail

### Exit criteria

- Secure ingest-to-raw path
- Tenant isolation evidence
- First raw ingestion is traceable

## Phase 2: Transformation

**Duration:** Weeks 6-8

### Deliverables

- Structured and document parsing
- Profiling
- Cleaning operators
- Rules engine
- Review workflow
- Deterministic replay

### Exit criteria

- Golden corpus passes
- Replay produces matching hashes
- Quality issues are reviewable

## Phase 3: Publishing

**Duration:** Weeks 9-10

### Deliverables

- JSON/CSV/Parquet publication
- RAG chunk publication
- Quality and policy gates
- Publish manifests
- REST API

### Exit criteria

- Policy-gated end-to-end publish
- Manifest and lineage coverage complete

## Phase 4: Hardening

**Duration:** Weeks 11-12

### Deliverables

- Load and security testing
- Restore drill
- Dashboards and alerts
- Deployment and operations documentation

### Exit criteria

- MVP acceptance review
- Security and recovery gates pass

## Enterprise R1

**Duration:** Months 4-6

### Deliverables

- SSO
- Incremental connectors
- Approval workflows
- Lineage UI
- Vector indexing and re-indexing
- Pilot operational SLOs
