"""Demo 5: the model lifecycle. v1 goes live, v2 is a challenger, gets promoted, then we roll back.
Promotion = moving an alias. Applications always load models:/NAME@champion, so no code changes."""
import sys; sys.path.insert(0, ".")
import mlflow
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from common import register, client, alias_version, TREE_TRUSTED

NAME = "lifecycle-demo"
X, y = load_breast_cancer(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=5, stratify=y)

def train(model, run_name):
    with mlflow.start_run(run_name=run_name):
        model.fit(X_train, y_train)
        acc = model.score(X_test, y_test)
        mlflow.log_metric("accuracy", acc)
        info = mlflow.sklearn.log_model(model, name="model", input_example=X_train.head(3))
        return info.model_uri, acc

def live_accuracy():
    """What an application would see: load by alias, never by version number."""
    m = mlflow.pyfunc.load_model(f"models:/{NAME}@champion")
    return (m.predict(X_test) == y_test).mean()

mlflow.set_experiment("demo05-lifecycle")

# 1. First model goes live (a deliberately weak one: a tiny decision tree)
uri1, acc1 = train(DecisionTreeClassifier(max_depth=1, random_state=0), "v1-stump")
v1 = register(uri1, NAME, alias="champion", tags={"accuracy": f"{acc1:.4f}"})
print(f"1. v{v1.version} is champion, live accuracy {live_accuracy():.4f}")

# 2. A better model arrives. It becomes the CHALLENGER; the app still uses champion
uri2, acc2 = train(LogisticRegression(max_iter=5000), "v2-logreg")
v2 = register(uri2, NAME, alias="challenger", tags={"accuracy": f"{acc2:.4f}"})
print(f"2. v{v2.version} is challenger ({acc2:.4f}); champion is still v{alias_version(NAME, 'champion')}")

# 3. Gate: promote only if the challenger beats the champion on the same fixed test set
if acc2 > acc1:
    client.set_registered_model_alias(NAME, "champion", v2.version)
    client.set_model_version_tag(NAME, v2.version, "promoted", "true")
    print(f"3. PROMOTED: champion -> v{alias_version(NAME, 'champion')}, live accuracy {live_accuracy():.4f}")

# 4. Something goes wrong in production? Rollback = move the alias back. No code change, no redeploy
client.set_registered_model_alias(NAME, "champion", v1.version)
print(f"4. ROLLBACK: champion -> v{alias_version(NAME, 'champion')}, live accuracy {live_accuracy():.4f}")
