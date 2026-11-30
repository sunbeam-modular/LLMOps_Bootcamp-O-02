"""Demo 3: richer logging for a classic model: several metrics, extra files, signature."""
import sys; sys.path.insert(0, ".")
import mlflow, pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import train_test_split
from common import register, TREE_TRUSTED

X, y = load_breast_cancer(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=1, stratify=y)

mlflow.set_experiment("demo03-random-forest")
with mlflow.start_run(run_name="rf-200-trees"):
    params = {"n_estimators": 200, "max_depth": 6, "random_state": 1}
    model = RandomForestClassifier(**params).fit(X_train, y_train)
    pred, proba = model.predict(X_test), model.predict_proba(X_test)[:, 1]

    mlflow.log_params(params)
    mlflow.log_metrics({"accuracy": accuracy_score(y_test, pred),
                        "f1": f1_score(y_test, pred),
                        "roc_auc": roc_auc_score(y_test, proba)})
    # Files worth keeping with a run: what the model learned, and where it makes mistakes
    imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
    mlflow.log_dict(imp.head(10).round(4).to_dict(), "top10_feature_importance.json")
    cm = pd.DataFrame(confusion_matrix(y_test, pred), index=["true_0", "true_1"], columns=["pred_0", "pred_1"])
    mlflow.log_table(cm.reset_index(), "confusion_matrix.json")
    mlflow.set_tags({"dataset": "breast_cancer", "purpose": "demo"})

    info = mlflow.sklearn.log_model(model, name="model", input_example=X_train.head(3))
    mv = register(info.model_uri, "cancer-rf", alias="champion")
    print("metrics:", {k: round(v, 4) for k, v in mlflow.get_run(mlflow.active_run().info.run_id).data.metrics.items()})
    print("top features:", list(imp.head(3).index))
    print("registered cancer-rf version", mv.version)
