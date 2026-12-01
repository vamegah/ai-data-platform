# User journeys

## J1 - Create and publish a dataset

**Persona:** Data engineer

1. Create or select a workspace.
2. Register a source or upload a file.
3. Preview the inferred schema and source evidence.
4. Configure mapping and transformation operators.
5. Run a dry-run and inspect quality issues.
6. Resolve required reviews.
7. Publish a versioned dataset when quality and policy gates pass.

**Required outcomes**

- Source checksum and provenance are retained.
- Pipeline and schema versions are pinned.
- Publish failure is clear and actionable.
- The output artifact has a complete manifest and ACL.

## J2 - Resolve an ambiguous duplicate

**Persona:** Data steward

1. Receive an entity-match review.
2. Compare candidate identifiers and match evidence.
3. Merge or reject the candidates.
4. Record the actor, rationale and decision.
5. Rerun dependent pipeline stages.

**Required outcomes**

- Matching features and scores are visible.
- High-impact merges cannot be approved automatically.
- The decision is linked to pipeline lineage.

## J3 - Build and evaluate a RAG corpus

**Persona:** AI engineer

1. Choose an approved dataset corpus.
2. Select chunking strategy and citation behavior.
3. Attach tenant and artifact access policy.
4. Index chunks with an embedding model and version.
5. Run retrieval evaluation.
6. Deploy an approved retrieval version.

**Required outcomes**

- Every chunk links to source evidence.
- Chunk ACL metadata matches the published artifact policy.
- Model and evaluation versions are recorded.

## J4 - Handle a DLP or classification violation

**Persona:** Security/privacy officer

1. Configure classification and DLP policy.
2. Review detected violations.
3. Approve an exception or block export.
4. Record the policy decision and rationale.
5. Audit source, derived data and publication lineage.

**Required outcomes**

- Unauthorized exports fail by default.
- Exceptions have an approver and expiry.
- Violations and decisions are tamper-evident.

## J5 - Recover a failed operation

**Persona:** Operator

1. Receive a failure alert.
2. Inspect trace and stage logs.
3. Resume from the correct checkpoint.
4. Verify that no duplicate artifact version was published.
5. Confirm integrity and close the incident.

**Required outcomes**

- At least one correlation ID connects the alert, trace and audit event.
- Recovery is idempotent.
- The operator can identify partial or quarantined stages.
