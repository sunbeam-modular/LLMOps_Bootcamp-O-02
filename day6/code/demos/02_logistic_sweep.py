"""Demo 2: several runs in ONE experiment (a sweep), compare them in code, register the winner."""
import sys; sys.path.insert(0, ".")
import mlflow
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from common import register, best_run

X, y = load_iris(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)

EXP = "demo02-logistic-sweep"
mlflow.set_experiment(EXP)
for C in [0.001, 0.01, 0.1, 1.0, 10.0]:
    with mlflow.start_run(run_name=f"C={C}"):
        model = LogisticRegression(C=C, max_iter=500).fit(X_train, y_train)
        acc = model.score(X_test, y_test)
        mlflow.log_param("C", C)
        mlflow.log_metric("accuracy", acc)
        info = mlflow.sklearn.log_model(model, name="model", input_example=X_train.head(3))
        mlflow.set_tag("model_uri", info.model_uri)      # remember where this run's model is
        print(f"C={C:<6} accuracy={acc:.4f}")

# Compare: sort by accuracy, break ties with the simpler model (smaller C)
runs = mlflow.search_runs(experiment_names=[EXP], order_by=["metrics.accuracy DESC", "params.C ASC"])
print(runs[["tags.mlflow.runName", "params.C", "metrics.accuracy"]].to_string(index=False))

best = runs.iloc[0]
mv = register(best["tags.model_uri"], "iris-logreg", alias="champion",
              tags={"accuracy": f"{best['metrics.accuracy']:.4f}", "source_run": best["run_id"]})
print("registered iris-logreg version", mv.version, "from run", best["run_id"][:8])
