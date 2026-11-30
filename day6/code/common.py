"""Shared helpers. Every demo imports this first, so all runs go to ONE tracking store.

Set MLFLOW_TRACKING_URI to use a server (for example http://127.0.0.1:5000).
Without it we use a local SQLite file. Never use file:./mlruns on MLflow 3.18: it raises an error.
"""
import os
import mlflow
from mlflow import MlflowClient

TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://172.16.140.130:5000")
mlflow.set_tracking_uri(TRACKING_URI)
client = MlflowClient()

def best_run(experiment_name, metric, mode="max"):
    """Return the best finished run of an experiment as a pandas row (None if there is none)."""
    order = "DESC" if mode == "max" else "ASC"
    runs = mlflow.search_runs(
        experiment_names=[experiment_name],
        filter_string="attributes.status = 'FINISHED'",
        order_by=[f"metrics.{metric} {order}"],
        max_results=1,
    )
    return None if runs.empty else runs.iloc[0]


def register(model_uri, name, alias=None, tags=None):
    """Register a logged model as the next version of `name`; optionally point an alias at it."""
    mv = mlflow.register_model(model_uri, name)
    for k, v in (tags or {}).items():
        client.set_model_version_tag(name, mv.version, k, str(v))
    if alias:
        client.set_registered_model_alias(name, alias, mv.version)
    return mv


def alias_version(name, alias):
    """Version number an alias points to, or None if the alias does not exist."""
    try:
        return client.get_model_version_by_alias(name, alias).version
    except Exception:
        return None


# MLflow 3.x saves scikit-learn models with the safer "skops" format. Tree-based models
# (decision tree, random forest, gradient boosting) contain this type, which you must
# explicitly trust when you save them. Only trust types you have reviewed.
TREE_TRUSTED = ["sklearn.tree._tree.Tree"]
