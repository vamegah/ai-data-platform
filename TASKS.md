# End-to-End Project Tasks

This is the working checklist for delivering the Universal AI Data Transformation Platform from
discovery through MVP, Enterprise R1, and R2. It expands the requirements baseline and delivery
plan into ordered, verifiable work.

## How to use this checklist

- All tasks start unchecked. Check a task only when its deliverable exists and its acceptance
  evidence has been reviewed.
- Keep detailed status, owners, estimates, blockers, and links to work items in the team's issue
  tracker. This file is the release-level execution checklist, not a substitute for issue tracking.
- Do not begin implementation until Phase 0 scope and required decisions are approved.
- Maintain requirement IDs and test IDs in `docs/requirements-traceability.csv`; each applicable
  task below references those IDs.
- A phase is complete only when its exit gate passes. Do not mark a whole phase complete based only
  on code being present.
- Apply the branch, commit, and remote-push process in `AGENTS.md` to implementation work.

## Phase 0 - Discovery and project setup (Weeks 1-2)

### Product and customer discovery

- [ ] Interview at least five representative customers and record validated workflows and pain
  points.
- [ ] Choose the initial buyer and target vertical; resolve OD-01.
- [ ] Confirm the first paid-customer deployment model; resolve OD-02.
- [ ] Confirm initial data residency regions and regulated workload boundaries; resolve OD-03.
- [ ] Approve the MVP personas, supported source types, exclusions, and measurable outcomes.
- [ ] Validate the proposed ingestion, transformation, lineage, isolation, latency, throughput,
  availability, and recovery targets; record benchmark conditions and approved targets.
- [ ] Confirm pricing inputs and usage dimensions; resolve OD-07 or record the decision owner/date.
- [ ] Approve MVP scope and record changes against `docs/02-mvp-scope.md`.

### Requirements, data, and risk baselines

- [ ] Assign accountable product, engineering, security/privacy, QA, operations, and steward
  owners for all P0 requirements.
- [ ] Review all 37 stable requirements and confirm priority, release, owner, design reference, and
  acceptance test in `docs/requirements-traceability.csv`.
- [ ] Build a representative, legally approved, synthetic or appropriately governed golden corpus
  for supported file formats and structured data.
- [ ] Include multilingual and scanned documents, malformed files, nested JSON, large CSVs,
  duplicate clusters, and seeded sensitive-data cases in the corpus.
- [ ] Define extraction, transformation, entity-resolution, RAG, performance, and cost baselines.
- [ ] Complete threat modeling for tenant breakout, authorization, SSRF, malicious files, prompt
  injection, data exfiltration, secrets, and supply-chain risks.
- [ ] Establish data inventory, privacy review, retention defaults, and subprocessor review process.
- [ ] Resolve or explicitly schedule open decisions OD-04 through OD-08; document approvals and
  revisit triggers in `docs/open-decisions.md`.

### Repository and collaboration setup

- [x] Initialize or confirm the project Git repository and configure the approved team-accessible
  remote.
- [ ] Protect the shared default branch and establish task branches and pull-request review rules.
- [ ] Configure repository access, required reviewers, commit conventions, and branch protections.
- [ ] Add CI checks for formatting, tests, static analysis, dependency and secret scanning.
- [ ] Establish environments and access boundaries for development, test/staging, and production.
- [ ] Create issue-tracker epics and tasks from `backlog/epics.csv`, with dependencies, owners, and
  acceptance criteria.
- [ ] Create architecture decision records for approved foundational choices.

### Phase 0 exit gate

- [ ] Initial buyer, vertical, deployment, and MVP scope approved.
- [ ] Representative fixtures and baseline measurement plans available.
- [ ] Threat model and privacy review accepted with tracked mitigations.
- [ ] Delivery owners and issue-tracker backlog established.
- [ ] Git remote and collaborative review process verified.

## Phase 1 - Secure foundation (Weeks 3-5)

### Platform foundations

- [x] Implement and test the initial API liveness endpoint without exposing tenant data.
- [ ] Define service boundaries, environment configuration, secret references, and deployment
  topology.
- [ ] Establish container build, infrastructure-as-code, database migration, and deployment
  pipelines.
- [ ] Implement authentication and tenant context propagation for MVP roles and service identities.
  - [x] Validate configured OIDC JWT signatures, issuer, audience, required claims, and
    `platform.read` scope for the identity endpoint.
  - [ ] Verify the configured tenant claim with the selected identity provider and add service
    identity support.
- [ ] Enforce deny-by-default authorization and tenant-scoped metadata, storage, compute, secrets,
  and quotas.
- [ ] Create the metadata model for tenants, workspaces, sources, ingestion runs, source objects,
  datasets, versions, pipelines, runs, policies, artifacts, and audit events.
  - [x] Add a tenant-scoped source catalog model and initial schema migration with PostgreSQL
    row-level security.
  - [x] Add opt-in PostgreSQL RLS integration coverage for tenant-isolated reads and writes; run
    with a non-superuser `TEST_POSTGRES_URL`.
  - [ ] Expand the remaining metadata entities and run RLS integration coverage against provisioned
    PostgreSQL.
- [ ] Provision PostgreSQL metadata persistence and S3-compatible object storage.
- [ ] Define tenant-isolated storage prefixes and immutable raw-object retention behavior.
- [ ] Implement an append-only, tamper-evident audit event design for privileged and data access
  actions.
- [ ] Integrate durable orchestration with retries, checkpoints, cancellation, quarantine, and
  idempotency.
- [ ] Establish trace IDs, request IDs, structured logs, metrics, and error conventions.
  - [x] Add per-request correlation IDs and RFC 9457 problem details for HTTP and validation
    errors.
  - [ ] Add structured logs and metrics correlated to request IDs.

### Source ingestion

- [x] Define and version the read-only streaming connector SDK contract; adapter implementations
  for file, JDBC, REST, and object-store sources remain pending.
- [ ] Implement manual upload and source registration for CSV, XLSX, JSON, PDF, and DOCX.
  - [x] Add tenant-scoped source metadata registration/list/read for upload, PostgreSQL, and S3
    sources; actual file transfer and connector execution remain pending.
- [ ] Record checksum, MIME type, encoding, size, source metadata, timestamps, and immutable URI.
- [ ] Add malware scanning before immutable storage.
  - [x] Add a bounded ClamAV INSTREAM adapter that exposes clean/infected verdicts and fails closed.
  - [x] Add a storage-agnostic intake orchestrator that scans before raw writes and routes infected
    content to a separate quarantine interface.
  - [ ] Integrate intake into the API and provide concrete raw/quarantine storage adapters.
- [ ] Configure access-restricted encrypted ephemeral storage for upload staging.
- [ ] Add limits for file size, decompression ratio, file count, and parser resources.
- [ ] Quarantine corrupt, unsupported, malicious, and over-limit inputs with actionable errors.
- [ ] Implement PostgreSQL read-only snapshot ingestion with scoped credentials, pagination, and
  safe resumability.
- [ ] Implement S3-compatible object ingestion with tenant-scoped credentials and object evidence.
- [ ] Add connector contract tests and verify that a connector can be added without core engine
  changes.

**Requirement coverage:** ING-001, ING-002, ING-003, ING-005, GOV-002, GOV-005, GOV-006, OPS-001,
OPS-002, OPS-005.

### Phase 1 exit gate

- [ ] Secure ingest-to-immutable-raw path works for MVP sources.
- [ ] Raw-object checksum, metadata, source reference, and audit trail are queryable.
- [ ] Read-only PostgreSQL ingestion and safe resume are verified.
- [ ] Tenant isolation and authorization negative tests pass for foundation APIs.
- [ ] Fault injection confirms durable job recovery without duplicate publication.

## Phase 2 - Parsing and deterministic transformation (Weeks 6-8)

### Canonical representation and extraction

- [ ] Define typed canonical record and document representations with source locations and
  provenance.
- [ ] Preserve document blocks, tables, page numbers, coordinates, language, confidence, and
  extraction version.
- [ ] Implement CSV, XLSX, and JSON parsing with nested structures and explicit type inference.
- [ ] Implement selectable text and table extraction for PDF and DOCX.
- [ ] Integrate OCR through a replaceable adapter for scanned documents; retain confidence and
  page coordinates.
- [ ] Detect common encodings and languages; preserve original text and make normalization
  explicit.
- [ ] Record schema inference confidence, nullability, candidate keys, nested structure, and
  steward overrides.
- [ ] Validate source row/page/field provenance through parsing and derived output.

### Pipelines and transformations

- [ ] Define versioned typed DAG and operator contracts, including dry-run, preview, and rollback.
- [ ] Implement and test null handling, type casting, date/currency/unit normalization, trimming,
  regex, lookup, and reference joins.
- [ ] Produce before/after diffs and source evidence for each transformation.
- [ ] Pin code image, configuration, source snapshot, reference data, prompts, model IDs, parameters,
  and AI responses needed for replay.
- [ ] Implement exact matching, blocking, fuzzy matching, configurable thresholds, and optional
  embeddings for entity candidates.
- [ ] Provide candidate match evidence, scores, and features to a human review queue.
- [ ] Require approval for false-merge-sensitive/high-impact entity decisions and record reviewer,
  rationale, and version.
- [ ] Ensure replay of the same pinned inputs and configuration produces matching output hashes.

### Profiling and quality

- [ ] Implement completeness, uniqueness, validity, distributions, outliers, and drift summaries.
- [ ] Implement versioned schema, range, referential, regex, cross-field, and business assertion
  rules.
- [ ] Validate profiling metrics against independent reference computations.
- [ ] Block or quarantine failing output by policy; support authorized waivers with expiry.
- [ ] Make quality issues reviewable with severity, evidence, disposition, and rule version.
- [ ] Prove that a failed dataset cannot publish without an authorized waiver.

**Requirement coverage:** PAR-001 through PAR-003, TRN-001 through TRN-003, TRN-005, QLT-001 through
QLT-003.

### Phase 2 exit gate

- [ ] Golden corpus meets approved extraction and parsing acceptance thresholds.
- [ ] Operator, schema coercion, rule, replay, and provenance tests pass.
- [ ] Deterministic replay produces identical hashes for pinned fixtures.
- [ ] Ambiguous mappings/matches are reviewable; no silent high-impact merge occurs.
- [ ] Quality metrics match independent calculations and quality gates block invalid publication.

## Phase 3 - Governance, APIs, and publishing (Weeks 9-10)

### Governance and policy

- [ ] Implement sensitive-field, secret, and regulated-identifier classification for approved MVP
  cases.
- [ ] Implement masking, tokenization, and policy-based exclusion paths.
- [ ] Apply tenant, workspace, dataset, and artifact authorization server-side; enforce row/column
  access where required by MVP policy.
- [ ] Propagate artifact ACL metadata to structured outputs and RAG chunks.
- [ ] Record policy version, principal, resource, reason, and decision.
- [ ] Ensure every published artifact traces to source, run, transformations, actors, reviews, and
  exact output.

### API contract and implementation

- [ ] Finalize versioned OpenAPI contracts and request/response schemas.
- [ ] Implement `POST /v1/sources` and `POST /v1/ingestions`.
- [ ] Implement `GET /v1/ingestions/{id}` with errors and checkpoint status.
- [ ] Implement `POST /v1/datasets/{id}/profile`.
- [ ] Implement `POST /v1/pipelines` and `POST /v1/pipelines/{id}/runs`.
- [ ] Implement `GET /v1/runs/{id}/issues` and `POST /v1/reviews/{id}/decision`.
- [ ] Implement `POST /v1/datasets/{id}/publish`.
- [ ] Implement `GET /v1/artifacts/{id}/manifest` and authorized `GET /v1/audit-events`.
- [ ] Enforce tenant scope, OAuth2/OIDC authorization, pagination, mutation idempotency keys,
  request IDs, RFC 9457 problem details, and rate limiting.

### Versioned publishing

- [ ] Publish JSONL, CSV, and Parquet with schema contracts and content hashes.
- [ ] Generate RAG chunks with citations, source links, ACL metadata, and retrieval-evaluation data.
- [ ] Validate required publish manifest fields, including source checksums, dataset/pipeline/schema
  versions, quality/policy gates, content hash, lineage URI, ACL policy, and creation time.
- [ ] Make artifact publication idempotent and prevent duplicate published versions after retries or
  partial failures.
- [ ] Ensure missing mandatory manifest, lineage, ACL, quality, or policy evidence blocks publishing.
- [ ] Provide portable exports and document provider-specific limitations.

**Requirement coverage:** GOV-001 through GOV-003, PUB-001, PUB-002, PUB-005, and API conventions.

### Phase 3 exit gate

- [ ] Complete source-to-published workflow passes for structured and document sources.
- [ ] Every artifact has a validated manifest, content hash, complete lineage, and ACL.
- [ ] Sensitive seeded fixtures cannot be exported without authorization.
- [ ] Quality and policy gates are enforced server-side.
- [ ] API contract tests, authorization tests, and publication idempotency tests pass.

## Phase 4 - MVP hardening and release (Weeks 11-12)

### Reliability, security, and performance

- [ ] Build full unit, connector-contract, parser-contract, integration, golden-corpus,
  property-based, security, performance, chaos, and UAT suites.
- [ ] Test cross-tenant access, IDOR, privilege escalation, SSRF through connectors, injection,
  malicious files, prompt injection, and unsafe tool invocation.
- [ ] Verify prompt/source content cannot override tool permissions or policy decisions.
- [ ] Test worker crashes, object-store outages, database failures, network interruption, AI
  timeouts, retries, cancellation, replay, and partial commits.
- [ ] Benchmark reference workloads including 1 GB structured batch, concurrency, memory, latency,
  cost per GB/page/token, and warm/cold execution.
- [ ] Validate proposed targets: >=99% valid fixture ingestion, >=99.9% deterministic golden
  correctness, 100% published lineage, zero successful cross-tenant access, 100% reproducible
  pinned publishing, <30-minute first usable 1 GB output, and 99.9% monthly paid-tier availability.
- [ ] Confirm proposed API metadata-read p95 <500 ms and 10 concurrent 1 GB structured jobs per
  reference cluster, or publish approved revised limits.
- [ ] Complete independent security testing and resolve critical/high exploitable findings.

### Operations and release readiness

- [ ] Build dashboards and alerts for job status, stage traces, errors, latency, quotas, storage,
  model usage, quality, and cost.
- [ ] Validate tenant quotas for upload, concurrency, tokens, compute, storage, and retrieval.
- [ ] Encrypt backups and complete a restore drill against approved RPO/RTO.
- [ ] Publish deployment, operator, user workflow, API, and security documentation.
- [ ] Review runbooks, incident ownership, retention defaults, privacy notices, data processing
  inventory, and subprocessors.
- [ ] Complete accessibility review against WCAG 2.2 AA target for key workflows.
- [ ] Execute five end-to-end UAT scenarios with source-to-published lineage and steward sign-off.
- [ ] Review every P0 requirement and record passing acceptance evidence in the traceability
  register.
- [ ] Publish benchmark environment, capacity limits, known limitations, and cost assumptions.

### MVP release gate

- [ ] All P0 requirements have passing acceptance tests and named evidence.
- [ ] No critical/high exploitable security findings remain unresolved.
- [ ] Cross-tenant and authorization suites pass.
- [ ] Every published artifact is policy-gated and has complete quality and lineage manifests.
- [ ] Restore, incident, monitoring, backup, and deployment readiness are accepted.
- [ ] UAT and product/security/operations release approvals are recorded.
- [ ] MVP release notes and support ownership are published.

## Enterprise R1 (Months 4-6)

### Identity, approvals, and connectors

- [ ] Add enterprise OIDC/SSO and SAML integration with identity-provider MFA.
- [ ] Implement fine-grained RBAC/ABAC across tenant, workspace, dataset, row, column, and artifact.
- [ ] Implement approval workflows and durable steward decisions.
- [ ] Extend the connector framework and add customer-prioritized connectors.
- [ ] Add scheduling and incremental ingestion with watermarks, schema-change handling, dedupe keys,
  and replay offsets.
- [ ] Prove replay does not duplicate committed records.

### Semantic intelligence and quality evolution

- [ ] Add governed semantic classification and mapping proposals with prompt/model/version evidence.
- [ ] Route low-confidence mappings to human review; record actor, rationale, and version.
- [ ] Add explainable per-dimension quality scores with denominator, method, and evidence.
- [ ] Add snapshot drift and regression comparisons for schema, volume, distributions, missingness,
  and retrieval quality.
- [ ] Generate actionable alerts from seeded regressions.

### Retrieval, lineage, and operations

- [ ] Add pgvector or approved replaceable vector backend with tenant-filtered search.
- [ ] Add model-independent embedding jobs, re-indexing, and model-upgrade evaluation without
  source re-ingestion.
- [ ] Deliver lineage UI and dataset version navigation.
- [ ] Add usage metering for bytes, pages, compute, tokens, and stored assets per tenant.
- [ ] Reconcile metering with sampled job records.
- [ ] Run pilot workloads and validate customer-approved operational SLOs.

**Requirement coverage:** ING-004, PAR-004, PAR-005, TRN-004, QLT-004, QLT-005, GOV-002,
GOV-004, PUB-003, OPS-004, OPS-006.

### R1 exit gate

- [ ] Enterprise identity and access policy tests pass.
- [ ] Incremental replay and watermark tests pass.
- [ ] Low-confidence semantic proposals require review.
- [ ] Re-indexing does not require source re-ingestion.
- [ ] Restore, drift, alerting, usage metering, and pilot SLO evidence are approved.

## Enterprise R2 (Months 7-12)

### Scale and ingestion

- [ ] Add CDC ingestion with durable offsets, replay, dedupe, and schema evolution.
- [ ] Add customer-prioritized SaaS connectors using the connector SDK.
- [ ] Add streaming ingestion only for explicitly approved use cases and service targets.
- [ ] Add scale-out Spark processing and publish supported workload limits.
- [ ] Validate per-tenant isolation, quotas, and neighbor protection under scale-out load.

### Enterprise deployment and governance

- [ ] Deliver approved multi-region deployment options and data residency controls.
- [ ] Add private networking for approved customer environments.
- [ ] Implement enterprise DLP capabilities and audit them end-to-end.
- [ ] Validate retention schedules, legal holds, deletion requests, and propagation to derived
  assets and backups.
- [ ] Complete disaster recovery exercises for each supported deployment option.

### Knowledge graph

- [ ] Define typed entity and relation export schema.
- [ ] Preserve evidence, confidence, source lineage, and review status on every graph edge.
- [ ] Add steward review and export acceptance tests.

**Requirement coverage:** ING-004, GOV-004, PUB-004, plus R2 platform scope.

### R2 exit gate

- [ ] CDC replay does not duplicate committed data and resumes from validated offsets.
- [ ] Approved scale and streaming workloads meet published capacity and cost limits.
- [ ] Multi-region, private networking, DLP, legal hold, and deletion controls pass their tests.
- [ ] Knowledge graph edges retain evidence and can be reviewed.
- [ ] R2 operational and security acceptance is approved.

## Ongoing delivery and project closure

- [ ] For every implementation task, create a task branch, make focused commits, run the relevant
  validation, and push the branch to the configured remote.
- [ ] Open a pull request, obtain required team review, and merge only through the approved
  protected-branch process.
- [ ] Keep commits free of secrets, customer data, and unrelated changes.
- [ ] Update requirement status, test evidence, ADRs, API/schema docs, and runbooks as behavior
  changes.
- [ ] Review dependency and container vulnerabilities, SBOM, signatures, patch SLAs, and least
  privilege on every release.
- [ ] Maintain API versioning and the approved deprecation window (proposed minimum 12 months,
  except security-driven changes).
- [ ] Track incidents, customer feedback, adoption, quality, cost, and SLOs after each release.
- [ ] Close all launch-blocking defects or record explicit risk acceptance and expiry.
- [ ] Publish final architecture, data-processing, deployment, security, support, and lifecycle
  documentation.
- [ ] Conduct a project retrospective and record follow-up work in the team's issue tracker.

## Requirement completion checklist

- [ ] Reconcile all 37 stable system requirement IDs against `docs/requirements-traceability.csv`.
- [ ] Confirm each P0/P1/P2 requirement has release scope, owner, design reference, test ID, and
  acceptance evidence.
- [ ] Confirm NFR-001 through NFR-011 have approved targets or an explicit documented disposition.
- [ ] Confirm user journeys J1-J5 pass acceptance with end-to-end source-to-artifact evidence.
- [ ] Confirm all open decisions are approved, deferred with owner/date, or explicitly out of scope.
- [ ] Update `docs/requirement-coverage-report.md` to reflect final delivery evidence and remaining
  limitations.
