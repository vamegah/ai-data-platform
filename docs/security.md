# Security, privacy and compliance

## Identity

- OIDC/OAuth2 for API access
- Validate access-token signature against the configured issuer JWKS and require configured issuer
  and audience matches.
- Restrict accepted JWT signing algorithm to RS256; reject tokens missing expiry, issue time,
  subject, or tenant identity.
- Resolve tenant identity from a configurable token claim (`tenant_id` by default); never accept
  tenant identity from an untrusted request parameter.
- Require the relevant OAuth scope for protected operations; reject missing/insufficient scopes.
- Enterprise SSO/SAML
- MFA enforced by the identity provider
- Scoped service identities and short-lived credentials
- RBAC in MVP foundation and ABAC in R1

## Transport and storage

- TLS 1.2 or newer, with TLS 1.3 preferred
- Encryption at rest using managed keys
- Customer-managed key support for enterprise deployments
- Tenant-isolated storage prefixes
- KMS and secret-store interfaces
- PostgreSQL row-level security with transaction-local tenant context for tenant-owned metadata
- Application database role is not a superuser and does not have `BYPASSRLS`

## Secret handling

- Credentials are never logged or returned in API responses.
- Secret values are referenced through secret identifiers.
- Source registration accepts secret references only in the proposed `secret://` format; the
  reference must be resolved through the approved secret-store adapter before connector use.
- Secrets rotate and revoke through the platform workflow.
- Connectors receive secret references; raw credential values are not accepted as source metadata.
- Source credentials require sandbox and scope validation.

## Upload scanning

- Scan uploaded bytes with ClamAV before they enter immutable raw storage.
- Treat the ClamAV daemon as a trusted service reachable only over private networking; do not
  expose its plaintext TCP protocol to untrusted networks.
- Fail closed when the scanner is unavailable or returns an invalid response. Infected content
  must be quarantined and must never enter immutable raw storage.

## AI and prompt boundaries

- Source document text is untrusted data.
- Document content cannot grant tools or alter policy decisions.
- Third-party AI processing requires tenant approval and applicable terms.
- Model responses are proposals until validated and reviewed.
- Missing facts are not inferred as known facts.

## Policy enforcement

- Deny by default
- Server-side quality and policy gates
- Cross-tenant access denied at every service boundary
- Row and column access controls where required
- Waivers include approver, rationale and expiry

## Supply chain

- SBOM for applications and containers
- Signed artifacts
- Dependency and container scanning
- Secret and SAST/DAST scanning
- Least-privilege CI/CD
- Independent penetration testing before GA

## Privacy

- Support configurable data residency and approved processing regions.
- Support consent and legal-basis metadata where required by the deployment.
- Support data subject request workflows and retention-policy enforcement.
- Propagate deletion and legal hold decisions to derived artifacts and backups.
- Review the data processing inventory, privacy notices and subprocessor obligations.
- Retain and surface deletion, legal hold and residency decisions in audit records.

## Compliance

- Design controls to support SOC 2 and applicable GDPR/HIPAA obligations.
- Do not claim certification or compliance without independent audit and legal review.

## Security release gates

- No unresolved critical or high exploitable findings at GA
- Tenant-isolation suite passes
- Authorization negative matrix passes
- Malicious-file, prompt-injection and SSRF fixtures pass
- Audit events cover all privileged actions
