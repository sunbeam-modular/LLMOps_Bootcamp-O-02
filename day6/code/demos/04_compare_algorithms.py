"""Demo 4: compare DIFFERENT algorithms. One parent run, one nested child run per algorithm.
Each model is a Pipeline (scaler + model), so preprocessing travels with the model."""
import sys; sys.path.insert(0, ".")
import mlflow
from sklearn.datasets import load_wine
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from common import register, TREE_TRUSTED

X, y = load_wine(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=3, stratify=y)

CANDIDATES = {
    "logreg": LogisticRegression(max_iter=1000),
    "svc": SVC(probability=True),
    "random_forest": RandomForestClassifier(n_estimators=100, random_state=3),
    "grad_boost": GradientBoostingClassifier(random_state=3),
}

mlflow.set_experiment("demo04-compare-algorithms")
with mlflow.start_run(run_name="algorithm-bakeoff") as parent:
    results = {}
    for name, estimator in CANDIDATES.items():
        with mlflow.start_run(run_name=name, nested=True):
            pipe = make_pipeline(StandardScaler(), estimator)
            cv = cross_val_score(pipe, X_train, y_train, cv=5).mean()       # selection metric
            pipe.fit(X_train, y_train)
            test_acc = pipe.score(X_test, y_test)                            # final check
            mlflow.log_param("algorithm", name)
            mlflow.log_metrics({"cv_accuracy": cv, "test_accuracy": test_acc})
            info = mlflow.sklearn.log_model(pipe, name="model", input_example=X_train.head(3))
            results[name] = (cv, test_acc, info.model_uri)
            print(f"{name:14} cv={cv:.4f} test={test_acc:.4f}")

    # Choose by cross-validation (not by the test set), then report the test score honestly
    winner = max(results, key=lambda n: results[n][0])
    cv, test_acc, uri = results[winner]
    mlflow.set_tags({"winner": winner})
    mlflow.log_metric("winner_test_accuracy", test_acc)
    mv = register(uri, "wine-classifier", alias="champion", tags={"algorithm": winner, "test_accuracy": f"{test_acc:.4f}"})
    print(f"winner: {winner}  -> wine-classifier version {mv.version} (alias champion)")
