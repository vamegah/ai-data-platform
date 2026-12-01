# ADR 004: Immutable raw and published storage

## Status

Proposed

## Context

The platform needs reproducible replay, checksum verification and source evidence.

## Decision

Use S3-compatible object storage with write-once immutable source prefixes and separate published
artifact prefixes. Store object checksums and immutable URIs in metadata.

## Consequences

- Source uploads cannot be modified after landing.
- Publication uses an explicit manifest and atomic version commit.
- Retention and legal-hold policies must cover source and derived objects.
