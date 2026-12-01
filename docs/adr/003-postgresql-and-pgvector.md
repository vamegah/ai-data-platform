# ADR 003: PostgreSQL metadata and retrieval baseline

## Status

Proposed

## Context

MVP requires a catalog, audit metadata, lineage, approval state and tenant-filtered retrieval.

## Decision

Use PostgreSQL as the system of record for metadata and pgvector as the default retrieval backend
for MVP/R1. Expose a retrieval provider adapter so pgvector can be replaced.

## Consequences

- Metadata transactions and retrieval isolation require careful index and tenant design.
- Tenant ACLs must be propagated into chunk metadata and query filters.
- Re-indexing remains possible without re-ingesting sources.
