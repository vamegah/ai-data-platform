# ADR 005: Tenant-scoped source metadata

## Status

Proposed

## Context

Source connections and uploaded-source metadata belong to a tenant. A missed tenant filter must
not permit cross-tenant access. Database credentials must not be stored in source configuration.

## Decision

- Persist source metadata in PostgreSQL through SQLAlchemy and Alembic migrations.
- Require authenticated tenant context and explicit tenant predicates for every source query.
- Enable and force PostgreSQL row-level security for tenant-owned source rows.
- Set `app.tenant_id` transaction-locally from the verified access-token claim before source
  operations.
- Run the application with a database role that is neither a superuser nor granted `BYPASSRLS`.
- Store secret references only; do not persist or return raw connector credentials.
- Require the proposed `secret://` credential-reference form until OD-10 is approved.

## Consequences

- Unit tests can use SQLite for repository behavior, but PostgreSQL integration tests are required
  to verify row-level security itself.
- Migrations skip PostgreSQL row-level-security statements on SQLite.
- Secret-reference resolution and connector execution remain separate capabilities.
- The identity provider's tenant claim name remains subject to OD-09 approval.
