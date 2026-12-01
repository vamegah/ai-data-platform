# Logical architecture

## System decomposition

```text
UI / API
  |
  v
Control plane: identity, catalog, policy, orchestration, approvals, audit
  |
  v
Data plane: connector -> immutable raw -> extract -> profile -> map -> transform
           -> validate -> publish -> API/export
```

## Architecture layers

| Layer | Responsibility | MVP baseline |
|---|---|---|
| UI/API | Workspaces, review and operations | React/TypeScript, FastAPI |
| Workflow | Durable execution and retries | Temporal or Prefect |
| Compute | Local and distributed transformations | Polars, DuckDB |
| Extraction | Parsing and OCR | Python libraries, Docling, replaceable OCR adapter |
| AI | Classification, extraction and mapping proposals | Provider-agnostic LLM gateway |
| Metadata | Catalog, lineage, versions and approvals | PostgreSQL |
| Raw/published storage | Immutable and derived objects | S3-compatible object store |
| Retrieval | Chunks and embeddings | PostgreSQL/pgvector |
| Security | Identity and secrets | OIDC, KMS, Vault-compatible interface |
| Telemetry | Traces, metrics and logs | OpenTelemetry |

## Core flows

### Connector boundary

- Connector SDK v1.0 requires adapters to declare a source type and lazily yield source-object
  metadata plus a context-managed binary stream factory.
- Each stream factory call opens a fresh stream positioned at byte zero, so consumers can retry
  reads without connector-specific logic.
- Connectors expose read-only enumeration and streams; they do not write to source systems.
- Object keys, filenames, media types, and declared sizes are untrusted metadata. The ingestion
  service must verify streamed size and calculate its own checksum before immutable storage.
- Connector configuration remains typed per adapter and may contain secret references, never
  resolved credentials.

### Ingestion

1. Register or upload a source.
2. Validate authorization and file/resource limits.
3. Scan and quarantine unsafe objects.
4. Copy source bytes to immutable storage.
5. Record checksum, MIME, encoding, size and source metadata.
6. Launch parsing and profiling stages.

The upload intake component stages bytes with a configured size limit, verifies the declared size,
computes SHA-256, and scans before storage. Clean content is sent only to the raw-object store;
infected content is sent only to the quarantine interface. The size limit and storage implementation
must be supplied by deployment configuration. Storage adapters must enforce write-once raw keys
and isolate quarantine objects from ordinary ingestion and publication roles. The HTTP upload route
and concrete storage adapter remain pending. The staging spool can roll to local disk; deployments
must provide access-restricted encrypted ephemeral storage before exposing upload intake.

### Transformation

1. Materialize a canonical intermediate representation.
2. Execute a pinned pipeline DAG.
3. Record stage inputs, configuration, evidence and outputs.
4. Run deterministic quality and policy checks.
5. Route uncertain AI results to review.
6. Produce a candidate artifact with an integrity manifest.

### Publishing

1. Verify quality gate, policy gate, schema contract and lineage completeness.
2. Write artifact objects and ACL metadata.
3. Atomically commit a dataset or index version.
4. Emit audit and publication events.
5. Reconcile idempotency and prevent duplicate versions.

## Tenant boundaries

- Storage prefixes include immutable tenant identity.
- Metadata tables or schemas isolate tenant records.
- Compute jobs carry tenant context and quotas.
- Secret references are tenant-scoped.
- Retrieval indexes are tenant-filtered and tenant-isolated.
- Cross-tenant authorization tests are release blockers.
- Source metadata queries always include the authenticated tenant; PostgreSQL row-level security
  provides a second enforcement boundary using transaction-local tenant context.
- The application database role must not be a superuser or have `BYPASSRLS`.
- Connection credentials are referenced by secret identifiers and are never accepted as raw source
  configuration fields or returned from source APIs.
