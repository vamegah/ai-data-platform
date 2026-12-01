# Testing and release acceptance

## Test layers

| Layer | Required coverage |
|---|---|
| Unit | Operators, rules, schema coercion and authorization decisions |
| Contract | Connectors, API compatibility, parser interface and manifests |
| Integration | PostgreSQL, object store, metadata database and AI mocks |
| Golden corpus | Multilingual documents, scanned PDFs, malformed files, nested JSON, large CSV |
| Property-based | Idempotency, row preservation, stable hashes and null handling |
| Security | IDOR, tenant breakout, SSRF, injection, malicious files and prompt injection |
| Performance | Representative shapes, concurrency, memory, warm/cold runs and cost |
| Chaos | Worker crash, storage outage, network interruption and replay |
| UAT | Five complete source-to-published lineage scenarios |

## PostgreSQL row-level security tests

The source-catalog RLS integration test is opt-in. Set `TEST_POSTGRES_URL` to a disposable
PostgreSQL database, then run `uv run pytest tests/test_postgres_rls.py`. The test creates a
temporary schema inside a transaction and rolls back its changes. The configured database role
must not be a superuser or have `BYPASSRLS`; otherwise the test fails because that role would bypass
the policy being tested.

## AI evaluation

- Extraction precision, recall and F1 by document class
- Mapping accuracy
- Entity resolution precision and recall
- RAG citation correctness
- Retrieval recall at k
- Adversarial prompt-injection and exfiltration tests
- Human-reviewed gold set for every model or prompt update

Additional adversarial coverage must include:

- Prompt-injection text that attempts to control tools or policy decisions
- Documents that attempt data exfiltration or instruction override
- Malformed content and unsafe tool invocation attempts
- Extraction precision and recall for every supported document class
- Citation correctness and retrieval recall at k for RAG fixtures

## Release gates

1. All P0 requirements are implemented and mapped to passing tests.
2. No open critical or high exploitable security findings.
3. No published artifact lacks a valid lineage and policy manifest.
4. Restore drill and recovery dashboards pass.
5. Documentation, runbooks and API contracts are complete.
6. Reference performance, cost and scalability limits are published.
7. Five UAT scenarios receive steward sign-off.
8. Runbooks, dashboards, backups, restore drills and incident ownership are complete.
9. Data processing inventory, privacy notices, subprocessors and retention defaults are reviewed.
10. Deployment, operator and end-user workflow documentation is published.
