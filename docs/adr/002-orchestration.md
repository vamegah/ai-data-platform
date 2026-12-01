# ADR 002: Durable orchestration

## Status

Proposed

## Context

Jobs may fail after partial processing and must resume without duplicating published versions.

## Decision

Select an orchestration engine that provides durable workflow history, retries, cancellation,
checkpoints and idempotency conventions. Temporal is the preferred evaluation candidate.

## Consequences

- Workflow definitions and activity contracts require versioning.
- Each publication activity has an idempotency key.
- Dead-letter and quarantine behavior must be explicit.
