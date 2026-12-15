"""Days 6-7: track prompt and retrieval experiments in MLflow and register a config version.

    pip install mlflow
    MLFLOW_TRACKING_URI=http://localhost:5000 python mlflow/track_experiments.py

Each run logs the parameters (prompt version, top_k, chunk size), the evaluation metrics from
eval/run_eval.py, and the prompt files as artifacts, so any result can be reproduced from Git.
"""

from __future__ import annotations

import itertools
import os
import sys
from pathlib import Path

import mlflow

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("USE_FAKE_MODELS", "true")
os.environ.setdefault("QDRANT_URL", ":memory:")

from app.rag import RagService  # noqa: E402
from app.settings import get_settings, load_app_config  # noqa: E402
from eval.run_eval import evaluate  # noqa: E402

EXPERIMENT = "llmops-rag-prompt-retrieval"
GRID = {"top_k": [2, 4, 6], "chunk_size": [300, 500, 800]}


class RagConfigModel(mlflow.pyfunc.PythonModel):
    """A tiny pyfunc that carries the winning configuration so it can live in the Model Registry."""

    def predict(self, context, model_input, params=None):  # noqa: ARG002
        return model_input


def main() -> None:
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{ROOT / 'mlflow.db'}"))
    mlflow.set_experiment(EXPERIMENT)
    # Separate collection so experiments never touch the one the app serves
    settings = get_settings().model_copy(update={"qdrant_collection": "experiments"})
    best = (-1.0, None)

    for top_k, chunk_size in itertools.product(GRID["top_k"], GRID["chunk_size"]):
        cfg = load_app_config(settings.app_config_path)
        cfg.top_k, cfg.chunk_size = top_k, chunk_size
        cfg.chunk_overlap = min(cfg.chunk_overlap, chunk_size // 4)
        service = RagService(settings, cfg)
        if service.store.count():
            service.store.client.delete_collection(settings.qdrant_collection)
        service.ingest_directory()
        results = evaluate(service)

        with mlflow.start_run(run_name=f"topk{top_k}-chunk{chunk_size}") as run:
            mlflow.log_params({**cfg.prompt_versions, "top_k": top_k, "chunk_size": chunk_size,
                               "temperature": cfg.temperature, "fake_models": settings.use_fake_models})
            mlflow.log_metrics(results["metrics"])
            mlflow.log_artifacts(str(ROOT / "prompts"), artifact_path="prompts")
            mlflow.log_artifact(str(ROOT / "config/app.yaml"), artifact_path="config")
            score = results["metrics"]["retrieval_hit_rate"] + results["metrics"]["keyword_recall"]
            if score > best[0]:
                best = (score, run.info.run_id)
            print(f"top_k={top_k:<2} chunk={chunk_size:<4} {results['metrics']}")

    print(f"\nBest run: {best[1]} (combined score {best[0]:.3f})")
    # Register the best configuration as a model version (Day 6 outcome: a registered model version)
    with mlflow.start_run(run_name="register-best", nested=False):
        mlflow.set_tag("source_run", best[1])
        mlflow.pyfunc.log_model(
            artifact_path="rag_config", python_model=RagConfigModel(),
            artifacts=None, registered_model_name="llmops-rag-config",
        )


if __name__ == "__main__":
    main()
