"""Demo 9: serve a model that needs PREPROCESSING. Raw named columns in, labels out.
Scaler + PyTorch weights + label names are packaged together as one custom (pyfunc) model."""
import sys; sys.path.insert(0, ".")
import json
import joblib, mlflow, pandas as pd, torch
from mlflow.models import infer_signature
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import nn
from common import register
from pyfunc_models import ScaledTorchClassifier, build_net

data = load_breast_cancer(as_frame=True)
X, y = data.data, data.target
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=2, stratify=y)

scaler = StandardScaler().fit(X_tr)                       # fitted on TRAIN only
Xt = torch.tensor(scaler.transform(X_tr), dtype=torch.float32)
yt = torch.tensor(y_tr.values)
torch.manual_seed(2)
net = build_net(X.shape[1], hidden=16)
opt, loss_fn = torch.optim.Adam(net.parameters(), lr=0.01), nn.CrossEntropyLoss()

mlflow.set_experiment("demo09-torch-pyfunc")
with mlflow.start_run(run_name="scaled-mlp"):
    mlflow.log_params({"hidden": 16, "lr": 0.01, "epochs": 100})
    for epoch in range(100):
        opt.zero_grad(); loss = loss_fn(net(Xt), yt); loss.backward(); opt.step()
        if epoch % 10 == 0:
            mlflow.log_metric("train_loss", loss.item(), step=epoch)

    # Save the three pieces to disk, then package them as ONE model
    torch.save(net.state_dict(), "weights.pt")
    joblib.dump(scaler, "scaler.joblib")
    json.dump({"columns": list(X.columns), "labels": list(data.target_names), "hidden": 16}, open("meta.json", "w"))

    info = mlflow.pyfunc.log_model(
        name="model",
        python_model=ScaledTorchClassifier(),
        artifacts={"weights": "weights.pt", "scaler": "scaler.joblib", "meta": "meta.json"},
        code_paths=["pyfunc_models.py"],                   # ship the class definition with the model
        input_example=X_te.head(3),
        signature=infer_signature(X_te.head(3), pd.DataFrame({"label": ["a"], "confidence": [0.5]})),
        pip_requirements=["mlflow", "torch", "scikit-learn", "pandas", "joblib"],
    )
    loaded = mlflow.pyfunc.load_model(info.model_uri)
    acc = float((loaded.predict(X_te)["label"].values == data.target_names[y_te.values]).mean())
    mlflow.log_metric("test_accuracy", acc)
    mv = register(info.model_uri, "cancer-pyfunc", alias="champion", tags={"test_accuracy": f"{acc:.4f}"})
    print(f"test_accuracy={acc:.4f}  -> cancer-pyfunc v{mv.version}")

print(mlflow.pyfunc.load_model("models:/cancer-pyfunc@champion").predict(X_te.head(3)))
