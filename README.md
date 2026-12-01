# Universal AI Data Transformation Platform

This repository is the planning baseline for an enterprise platform that converts heterogeneous
enterprise data into governed, traceable, validated AI-ready data products.

## Planning status

- Requirements baseline: `Version 1.0`, proposed for 04 November 2026
- Current phase: Phase 0 discovery and Phase 1 foundation startup
- Implementation status: Initial API liveness scaffold implemented
- Scope baseline: MVP through 12 weeks, followed by R1/R2

## Repository purpose

This repository contains specifications and planning artifacts only. No application or
infrastructure code should be added until the open decisions in
[`docs/open-decisions.md`](docs/open-decisions.md) are approved and Phase 0 exit criteria are met.

## Document map

- [Product brief](docs/01-product-brief.md)
- [MVP scope](docs/02-mvp-scope.md)
- [Logical architecture](docs/architecture.md)
- [Architecture decision records](docs/adr/)
- [Domain model](docs/domain-model.md)
- [API specification](docs/api/openapi.yaml)
- [Publish manifest schema](docs/data/publish-manifest.schema.json)
- [Security and privacy](docs/security.md)
- [Operations and recovery](docs/operations.md)
- [Testing and release gates](docs/testing-and-release.md)
- [Delivery plan](docs/delivery-plan.md)
- [Project plan](docs/project-plan.md)
- [End-to-end task checklist](TASKS.md)
- [Nonfunctional requirements](docs/nonfunctional-requirements.csv)
- [Risk register](docs/risks.md)
- [Open decisions](docs/open-decisions.md)
- [Requirements traceability](docs/requirements-traceability.csv)
- [Traceability notes](docs/traceability-map.md)
- [User journeys](docs/user-journeys.md)
- [Requirement coverage report](docs/requirement-coverage-report.md)
- [Proposed epic backlog](backlog/epics.csv)

## Working principles

1. Deterministic rules and policy decisions remain authoritative.
2. AI outputs are proposals unless explicitly validated and approved.
3. Raw source evidence is immutable and independently checksumed.
4. Published artifacts require complete quality, policy, schema, and lineage gates.
5. Tenant isolation and deny-by-default authorization apply at every layer.
6. Connector and provider interfaces prevent lock-in to a single implementation.

## Proposed repository structure

```text
docs/
  adr/
  api/
  data/
backlog/
fixtures/
  golden/
  adversarial/
  security/
runbooks/
```

The `fixtures` directory remains reserved for reviewed, governed test data. Implementation and test
directories are now active as the first coding slice begins.

## Initial API scaffold

The first implementation slice provides a process liveness endpoint without exposing tenant data.
From the repository root:

```powershell
uv sync --extra dev
uv run pytest
uv run uvicorn universal_ai_data_transformer.api.app:app --reload
```

The API is available at `http://127.0.0.1:8000/health/live`; interactive API documentation is
available at `/docs` during local development.

Protected API routes require OIDC access-token validation. Configure `OIDC_ISSUER`,
`OIDC_AUDIENCE`, and `OIDC_JWKS_URL`; `OIDC_TENANT_CLAIM` defaults to `tenant_id`. Until these
settings are present, protected routes fail closed with `503 Service Unavailable`. The initial
authenticated identity route is `GET /v1/me`.

Source metadata endpoints also require `DATABASE_URL` and an applied schema migration. Use
`uv run alembic upgrade head` to apply migrations. The current source catalog persists connection
metadata only; it does not yet execute connectors or upload source bytes. Standard `postgres://`
and `postgresql://` URLs use the bundled psycopg 3 driver.
