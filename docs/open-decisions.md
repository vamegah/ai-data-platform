# Open decisions requiring product approval

## Decision register

| ID | Decision | Options | Recommendation | Status |
|---|---|---|---|---|
| OD-01 | Primary initial buyer and vertical | General enterprise, healthcare, financial services, SaaS, manufacturing | General enterprise; refine vertical through customer discovery | Approved |
| OD-02 | Deployment model | Multi-tenant SaaS, dedicated VPC, customer-hosted | Multi-tenant SaaS first, dedicated VPC designed as a supported boundary | Approved |
| OD-03 | Data residency and regulated workloads | Regional SaaS, approved cloud regions, customer-hosted | Approve target regions and excluded workloads before R1 | Pending |
| OD-04 | Default semantic ontology | Generic ontology, vertical ontology, configurable ontology | Configurable generic ontology with optional vertical profiles | Pending |
| OD-05 | Orchestration engine | Temporal, Prefect | Temporal preferred if durable retries and cancellation are prioritized | Pending |
| OD-06 | Vector backend | pgvector, replaceable external vector store | pgvector for MVP/R1, adapter boundary for portability | Pending |
| OD-07 | Commercial pricing | Volume, storage, connectors, seats, AI usage, hybrid | Hybrid: managed usage plus supported tiers | Pending |
| OD-08 | Performance and availability commitments | Proposed targets or stricter contracted targets | Validate proposed targets in benchmarks before contract commitments | Pending |
| OD-09 | OIDC tenant claim mapping | Provider-specific claim or configured claim name | Configurable claim name, default `tenant_id`; verify with selected identity provider | Pending |
| OD-10 | Secret reference identifier format | Provider-native ID, platform URI, opaque UUID | Proposed `secret://` namespace; finalize with the selected secret-store adapter | Pending |
| OD-11 | Malware scanning engine | ClamAV daemon, managed scanner, or deferred adapter | ClamAV daemon behind a replaceable scanner interface; fail closed when unavailable | Approved |

## Approval record

This file is a decision record. Approved decisions must include:

- Approver
- Approval date
- Chosen option
- Rejected alternatives
- Revisit trigger
- Linked architecture decision record

### Kickoff approvals

| Decision | Approved choice | Approver | Date | Notes |
|---|---|---|---|---|
| OD-01 | General enterprise | Project sponsor (user approval) | 2026-11-30 | Customer interviews still required to refine the initial vertical. |
| OD-02 | Multi-tenant SaaS | Project sponsor (user approval) | 2026-11-30 | MVP baseline approval; dedicated VPC remains a future boundary to evaluate. |
| MVP scope | Current scope in `docs/02-mvp-scope.md` | Project sponsor (user approval) | 2026-11-30 | Approval starts implementation; it does not mark Phase 0 exit criteria complete. |
| OD-11 | ClamAV daemon integration | Project sponsor (user approval) | 2026-12-01 | Chosen: ClamAV behind a replaceable interface. Rejected: managed scanner or deferral. Revisit if deployment adopts a managed scanner. See [ADR 006](./adr/006-malware-scanning.md). |

Other open decisions remain pending or provisional. In particular, do not treat proposed availability,
performance, recovery, or cost targets as contractual commitments before validation and approval.
The `tenant_id` claim default is an implementation assumption until OD-09 is verified with the
selected identity provider.
The `secret://` format is an implementation safeguard proposal until OD-10 is approved with the
secret-store adapter.
