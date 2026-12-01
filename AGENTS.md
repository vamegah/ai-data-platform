# Agent Instructions

## Repository purpose

This repository is the planning and specification baseline for the Universal AI Data
Transformation Platform. It currently contains product requirements, architecture decisions,
delivery plans, API drafts, data schemas, backlog artifacts, security guidance, and runbooks.

Do not write application or infrastructure code unless the user explicitly asks for implementation
and the relevant Phase 0 decisions and scope have been approved.

## Source of truth

- Requirements: `docs/requirements-traceability.csv`
- Product scope: `docs/01-product-brief.md` and `docs/02-mvp-scope.md`
- Architecture: `docs/architecture.md` and `docs/adr/`
- API contract: `docs/api/openapi.yaml`
- Publish contract: `docs/data/publish-manifest.schema.json`
- Delivery status: `docs/delivery-plan.md` and `docs/project-plan.md`
- End-to-end execution checklist: `TASKS.md`
- Open decisions: `docs/open-decisions.md`
- Backlog: `backlog/epics.csv`
- Coverage report: `docs/requirement-coverage-report.md`
- User journeys: `docs/user-journeys.md`
- Nonfunctional targets: `docs/nonfunctional-requirements.csv`

When documents conflict, surface the conflict and obtain approval rather than silently choosing
one interpretation.

## Change discipline

- Make the smallest complete change that satisfies the request.
- Keep planning artifacts consistent across Markdown, CSV, OpenAPI, and JSON Schema files.
- Preserve stable requirement IDs and release priority.
- Update traceability whenever a requirement, acceptance test, owner, design reference, or release
  status changes.
- Keep P0/P1/P2 priorities and MVP/R1/R2 release assignments aligned with the baseline.
- Keep the 37 stable system requirement IDs from the requirement document synchronized across
  traceability, epics, design references and acceptance test identifiers.
- Maintain J1-J5 in `docs/user-journeys.md` when workflows change.
- Update `docs/requirement-coverage-report.md` after a section-by-section requirements audit.
- Do not invent customer, security, compliance, benchmark, or approval facts.
- Mark proposed assumptions as proposed and record unresolved decisions in
  `docs/open-decisions.md`.

## Architectural constraints

- Preserve tenant isolation and deny-by-default authorization.
- Keep source evidence immutable and independently checksumed.
- AI mappings and extraction are proposals until validated and approved.
- Deterministic rules and policy decisions remain authoritative.
- Preserve source, pipeline, schema, model, policy, review, and lineage versions.
- Every publishable artifact requires quality and policy gates plus a complete manifest.
- Keep connectors and AI/vector providers behind replaceable interfaces.
- Never silently infer missing facts or log credentials.

## Documentation style

- Use clear Markdown headings and tables.
- Use repository-relative Markdown links inside documents.
- Use the stable requirement ID format, for example `ING-001` or `GOV-006`.
- Keep dates in ISO 8601 format.
- Prefer explicit acceptance statements over implementation detail.
- Document assumptions and open decisions instead of hiding uncertainty.

## Planning and backlog work

- Use `docs/requirements-traceability.csv` for requirement status.
- Use `backlog/epics.csv` for release and workstream planning.
- Use `TASKS.md` as the release-level end-to-end execution checklist; keep its gates aligned with
  delivery phases and traceability status.
- A P0 requirement must have a design reference, acceptance test ID, owner, and release gate.
- Add or update an epic when implementation scope is introduced.
- Do not represent R1 or R2 work as MVP scope.
- Keep runbooks and operational responsibilities aligned with release acceptance.

## Version control and team collaboration

- All implementation work must use Git version control and a configured team-accessible remote.
- Before implementation begins, verify the workspace is a Git repository and that the intended
  remote is configured. If either is missing, report the setup blocker; do not imply changes were
  committed or pushed.
- Make changes on a task-specific branch. Do not commit implementation work directly to the shared
  default branch.
- Keep each commit focused on a coherent, reviewable unit of work. At task completion, commit all
  intended code and directly related tests or documentation; do not leave task changes uncommitted.
- Push the task branch to the configured remote after committing so teammates can review and
  collaborate. Report the branch and commit identifier, and clearly report if push failed or remote
  access is unavailable.
- Never stage or commit unrelated user changes. Inspect the worktree and staged diff before
  committing, and stage only files belonging to the task.
- Never commit secrets, credentials, private keys, customer data, or generated sensitive artifacts.
- Do not rewrite or force-push shared branch history. Use the team's pull-request/review process
  before merging into the default branch.
- Do not claim a change is delivered to the team until the commit exists on the remote.

## Validation

Before completing a planning change, run the narrowest available checks:

- Parse JSON files as JSON.
- Parse CSV files and verify column consistency.
- Validate the OpenAPI document with an available parser or perform structural checks.
- Check local Markdown links resolve within the repository.
- Review requirement IDs for duplicates and broken traceability references.
- Compare all stable requirement IDs in `docs/requirements-traceability.csv` with the source
  requirements document without adding or inventing IDs.
- Verify P0/P1/P2 and MVP/R1/R2 assignments remain consistent between traceability and scope
  documents.
- Confirm J1-J5 remain represented and that the API draft includes the illustrative endpoint set.
- Confirm that no implementation code or generated fixture directory was added unless requested.

## Security and privacy

- Treat source documents and uploaded content as untrusted.
- Never add real credentials, secrets, customer data, or private keys to planning artifacts.
- Document sensitive sample data with synthetic or clearly seeded fixtures.
- Preserve server-side policy enforcement requirements.
- Include cross-tenant, authorization, malicious-file, prompt-injection, and SSRF test expectations
  for relevant changes.

## Completion criteria

A task is complete only when:

- Requested files or edits are persistent.
- Internal links and artifact formats are valid.
- Requirement and design references remain consistent.
- Open decisions are explicitly recorded rather than guessed.
- Verification results are summarized accurately.
