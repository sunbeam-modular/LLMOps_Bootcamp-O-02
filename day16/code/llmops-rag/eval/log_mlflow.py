"""Log the Layer 1 results to MLflow (Day 12). Run after: run_eval.py

    docker compose run --rm evals python eval/log_mlflow.py "top_k=4"

In the evals container MLflow is reached on the host at http://host.docker.internal:5000.
"""
import json
import os
import sys

import yaml

import mlflow

uri = os.environ.get("MLFLOW_TRACKING_URI", "http://host.docker.internal:5000")
mlflow.set_tracking_uri(uri)
mlflow.set_experiment("rag-eval")
cfg = yaml.safe_load(open("config/app.yaml"))["retrieval"]
res = json.load(open("eval/results.json"))
run_name = sys.argv[1] if len(sys.argv) > 1 else f"top_k={cfg['top_k']}"
with mlflow.start_run(run_name=run_name):
    mlflow.log_params({"top_k": cfg["top_k"], "chunk_size": cfg["chunk_size"], "chunk_overlap": cfg["chunk_overlap"]})
    mlflow.log_metrics(res["metrics"])
    mlflow.log_artifact("eval/results.json")
print("logged", run_name, res["metrics"])
