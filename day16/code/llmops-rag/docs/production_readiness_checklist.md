# Production readiness checklist (Day 30 capstone)

Tick each item with evidence (a link, a command output, a screenshot), not a promise.

## Build and ship
- [ ] Image builds from a clean checkout; runs as non-root; has a health check
- [ ] Trivy scan has no unfixed HIGH/CRITICAL findings
- [ ] CI runs lint, tests, eval gate and image scan on every pull request
- [ ] Releases are tagged; the deployed image tag maps to a Git commit
- [ ] Rollback tested (`helm rollback`) and timed

## Configuration and secrets
- [ ] No secrets in Git, images or Helm values; secrets come from a Secret store
- [ ] Prompts and model aliases are versioned and changeable without a rebuild
- [ ] Separate configuration per environment (dev, staging, prod)

## Quality
- [ ] Golden dataset reviewed by a human; thresholds written down and agreed
- [ ] Eval gate blocks regressions; baseline updates need review
- [ ] Faithfulness / relevance evaluated with a real model before launch

## Reliability
- [ ] Startup, liveness and readiness probes; resource requests and limits set
- [ ] At least 2 replicas; autoscaling tested under load (Locust)
- [ ] LLM gateway has retries, fallbacks, timeouts; behavior tested with the primary down
- [ ] Vector store has persistent storage and a backup/restore procedure

## Observability
- [ ] Dashboards for traffic, errors, latency by stage, tokens, guardrail blocks, retrieval score
- [ ] Alerts route to a person; each alert has a runbook line
- [ ] Traces available for any request ID; drift check scheduled

## Security and cost
- [ ] Guardrail tests pass; OWASP mapping reviewed with the gaps owned
- [ ] API authentication enabled; rate limits and budgets set at the gateway
- [ ] Logs contain no raw user questions or PII
- [ ] Monthly cost estimate and a spend alert exist
