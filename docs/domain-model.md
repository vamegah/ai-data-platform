# Domain model

## Core entities

| Entity | Required fields and invariants |
|---|---|
| Tenant / Workspace | tenant_id, workspace_id; all access is scoped |
| Connection / Source | type, credential_ref, scope, configuration_version |
| IngestionRun / SourceObject | run_id, checksum, immutable_uri, source_version, status |
| Dataset / DatasetVersion | schema_id, manifest_uri, parent versions, content hash |
| Pipeline / PipelineRun | DAG version, pinned dependencies, stage states |
| Transformation / Rule | operator type, config, test evidence, owner |
| QualityResult / Issue | metric, rule version, severity, evidence, disposition |
| EntityMatch / Review | candidate IDs, score, features, reviewer, decision |
| Policy / Decision | policy version, principal, resource, reason, result |
| Artifact / Index | format, ACL, manifest, source lineage, model version |
| AuditEvent | actor, action, resource, timestamp, trace_id, integrity chain |

## Canonical representation

### Record documents

- Typed fields
- Source locations
- Null/missing/inferred/corrected/verified classification
- Extraction or parser version

### Document blocks

- Page number
- Text block or table
- Bounding coordinates
- Language
- Confidence
- Source provenance

## Reproducibility invariants

- Source snapshots and checksums are immutable.
- Pipeline, operator and rule versions are immutable after publication.
- AI model, prompt, parameters and response references are captured.
- Reference datasets are pinned.
- Replay from the same inputs and configuration produces matching content hashes.
