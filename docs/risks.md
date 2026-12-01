# Risk register

| Risk | Mitigation | Owner | Review trigger |
|---|---|---|---|
| Connector count grows without demand-based prioritization | Versioned SDK and paid-customer prioritization | Product / Engineering | Each connector proposal |
| LLMs hallucinate mappings or extraction | Confidence, evidence, schema validation and review gates | AI Lead | Model or prompt change |
| Sensitive data leaks across tenants or exports | Default deny, DLP, ACL propagation and isolation tests | Security | Any policy or storage change |
| Processing costs become unbounded | Quotas, preview limits, budgets and usage metering | Operations / Finance | New workload or quota change |
| OCR quality is insufficient | Confidence, coordinates, golden corpus and review | Document Processing Lead | Corpus regression |
| Entity resolution creates false merges | Conservative thresholds and approval for high-impact merges | Data Stewardship | Threshold or matching change |
| Vendor lock-in reduces portability | Open formats and replaceable provider adapters | Architecture | Provider integration |
| Regulatory compliance is overstated | Documented scope and independent legal/security review | Compliance | Marketing or certification change |
| New customers face slow onboarding | Templates, examples and actionable diagnostics | Product / Engineering | Onboarding feedback |
