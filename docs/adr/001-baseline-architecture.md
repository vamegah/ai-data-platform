# ADR 001: Baseline logical architecture

## Status

Proposed

## Context

The platform must support heterogeneous data, replaceable AI providers, durable orchestration,
tenant isolation and independent evidence of publication.

## Decision

Use a control-plane/data-plane separation with:

- A versioned API and metadata catalog
- Immutable raw storage
- Canonical intermediate representations
- Replaceable provider and parser adapters
- Deterministic policy and quality gates
- Separate published artifact storage

## Consequences

- A common service boundary is required for provenance and authorization.
- Provider-specific behavior must remain behind adapters.
- Publishing cannot be bypassed through direct object-store access.
