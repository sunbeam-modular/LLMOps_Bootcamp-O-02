"""Demo 7: a small neural network classifier on a non-linear problem, with a hyperparameter grid.
Six runs (hidden size x learning rate) in one experiment. Compare, pick the best, register it."""
import sys; sys.path.insert(0, ".")
import itertools
import mlflow, torch
from torch import nn
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from common import register

X, y = make_moons(n_samples=1000, noise=0.25, random_state=0)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0)
X_tr, X_te = torch.tensor(X_tr, dtype=torch.float32), torch.tensor(X_te, dtype=torch.float32)
y_tr, y_te = torch.tensor(y_tr), torch.tensor(y_te)

def train(hidden, lr, epochs=150):
    torch.manual_seed(0)
    net = nn.Sequential(nn.Linear(2, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 2))
    opt, loss_fn = torch.optim.Adam(net.parameters(), lr=lr), nn.CrossEntropyLoss()
    for epoch in range(epochs):
        opt.zero_grad()
        loss = loss_fn(net(X_tr), y_tr)
        loss.backward(); opt.step()
        if epoch % 10 == 0:
            mlflow.log_metric("train_loss", loss.item(), step=epoch)
    acc = (net(X_te).argmax(1) == y_te).float().mean().item()
    return net, acc

EXP = "demo07-torch-mlp-grid"
mlflow.set_experiment(EXP)
for hidden, lr in itertools.product([4, 16, 64], [0.003, 0.03]):
    with mlflow.start_run(run_name=f"h{hidden}-lr{lr}"):
        mlflow.log_params({"hidden": hidden, "lr": lr, "epochs": 150})
        net, acc = train(hidden, lr)
        mlflow.log_metric("test_accuracy", acc)   # NOTE: demo 10 selects on a validation set instead; here we keep it simple
        net.eval()                                   # exported models are frozen: set eval mode BEFORE logging
        info = mlflow.pytorch.log_model(net, name="model", input_example=X_te[:2].numpy())
        mlflow.set_tag("model_uri", info.model_uri)
        print(f"hidden={hidden:<3} lr={lr:<6} test_accuracy={acc:.4f}")

runs = mlflow.search_runs(experiment_names=[EXP], order_by=["metrics.test_accuracy DESC", "params.hidden ASC"])
print(runs[["tags.mlflow.runName", "params.hidden", "params.lr", "metrics.test_accuracy"]].to_string(index=False))
best = runs.iloc[0]
mv = register(best["tags.model_uri"], "moons-mlp", alias="champion", tags={"test_accuracy": f"{best['metrics.test_accuracy']:.4f}"})
print("registered moons-mlp version", mv.version, "from", best["tags.mlflow.runName"])
