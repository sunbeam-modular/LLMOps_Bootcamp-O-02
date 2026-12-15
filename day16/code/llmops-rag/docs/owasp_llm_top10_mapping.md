# OWASP Top 10 for LLM Applications: where this repo stands

Check the current list at https://genai.owasp.org before teaching it; numbering and names change between versions.
This table is a teaching aid, not a security audit.

| Risk | What the repo does | Gap to close for production |
|---|---|---|
| Prompt injection | `app/guardrails.py` pattern checks on input; `security/injection_cases.json` regression suite | Pattern lists are easy to bypass: add a classifier, least-privilege tools, output validation |
| Sensitive information disclosure | PII redaction (incl. Aadhaar, PAN, phone); output checks for secrets and system-prompt leakage; audit log stores hashes only | Data classification for the knowledge base; per-user access control on documents |
| Supply chain | Pinned base images and Qdrant tag, Trivy scan in CI | Pin all dependencies with hashes, SBOM, model provenance checks |
| Data and model poisoning | Ingestion is from a reviewed folder in Git | Review process for new documents, source allow-list, integrity checks |
| Improper output handling | Output checks before returning an answer; API returns JSON only | Treat model output as untrusted if it ever reaches a browser, shell or SQL |
| Excessive agency | The app has no tools | Revisit when adding tool calling |
| System prompt leakage | System prompt is versioned in Git with no secrets; leak check on output | Never put credentials in prompts |
| Vector and embedding weaknesses | Single collection, no tenant filter | Metadata filters per tenant, access checks at retrieval time |
| Misinformation | Answers cite sources; eval gate tracks retrieval hit rate and keyword recall | Faithfulness evaluation in CI (DeepEval) with a real model |
| Unbounded consumption | Gateway keys with budgets and rate limits (Day 5), `max_tokens`, resource limits in Compose/K8s | Per-user quotas in the app, request size limits, alerts on spend |
