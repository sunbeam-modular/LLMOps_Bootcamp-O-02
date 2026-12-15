# Day by day: what to run

Commands assume the repo root. Offline mode (`USE_FAKE_MODELS=true QDRANT_URL=:memory:`) works for anything marked (offline).
Days without code in this repo (conceptual or slide-led) are listed so the numbering stays complete.

| Day | Topic | Run / look at |
|---|---|---|
| 1 | Course intro, tooling | `make install`, `make test` (offline), read `README.md` |
| 2 | Docker I | `docker build -f docker/Dockerfile.day2 -t llmops-rag:day2 .` then `docker run -p 8000:8000 -e USE_FAKE_MODELS=true -e QDRANT_URL=:memory: llmops-rag:day2` |
| 3 | Docker II | `docker build -t llmops-rag:0.1.0 .`, `docker images`, `trivy image llmops-rag:0.1.0` |
| 4 | Compose | `cp .env.example .env && docker compose up -d --build`, `bash scripts/smoke_test.sh` |
| 5 | LLM gateway (LiteLLM) | `docker compose -f docker-compose.yml -f docker-compose.gateway.yml up -d`, `litellm/create_key.sh` |
| 6 | MLflow | `docker compose -f mlflow/docker-compose.mlflow.yml up -d`, `python mlflow/track_experiments.py` |
| 7 | Fine-tuning | `python finetune/prepare_dataset.py`, `python finetune/train_lora.py --qlora` (GPU) |
| 8 | vLLM | `serving/vllm/serve.sh` (GPU), merge adapter with `finetune/merge_adapter.py` |
| 9 | Benchmarking | `python serving/benchmark_vllm.py`, `locust -f serving/locustfile.py --host http://localhost:8000` |
| 10-13 | Evaluation, golden data, CI gates | `make eval` (offline), `make gate` (offline), `eval/test_deepeval_rag.py` (needs key) |
| 14 | Kubernetes basics | `make kind-up`, `kubectl apply -f k8s/day14/`; more templates in `k8s/objects/` |
| 15 | Config, Secrets, Ingress | `make ingress-up`, `k8s/configmap.yaml`, create the Secret with `kubectl create secret` (not `secret.example.yaml`), `k8s/ingress.yaml` |
| 16 | Probes, StatefulSets | `kubectl apply -k k8s/` (re-patch the ConfigMap afterwards), delete a Qdrant Pod and watch the data survive |
| 17 | Autoscaling | metrics-server, `k8s/hpa.yaml`; GPU cluster: `k8s/vllm/keda-scaledobject.yaml` |
| 18 | Helm | `kubectl delete -k k8s/` first, then `make helm-install` or `helm upgrade --install llmops-rag helm/llmops-rag -f helm/llmops-rag/values-dev.yaml -n llmops --create-namespace` |
| 19-20 | KServe | `kserve/` (GPU cluster; canary needs Knative (Serverless) mode; newer docs call the plain mode Standard) |
| 21-23 | Terraform | `terraform/day21-docker`, `terraform/modules/*`, `terraform/environments/dev` |
| 24-26 | Jenkins CI/CD | `docker compose -f jenkins/docker-compose.yml up -d --build`, create a Pipeline job from `Jenkinsfile` |
| 27 | Monitoring | `docker compose -f docker-compose.yml -f observability/docker-compose.observability.yml up -d` |
| 28 | Tracing and drift | Langfuse keys in `.env`; `python observability/drift_check.py --log logs/audit.jsonl` (set `AUDIT_LOG_PATH`) |
| 29 | Guardrails and security | `pytest security/` (offline), `docs/owasp_llm_top10_mapping.md` |
| 30 | Capstone | `docs/production_readiness_checklist.md` |
