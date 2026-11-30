"""Demo 10 (most complete): sweep -> pick best -> GATE -> promote.
A new model becomes champion only if it (1) meets a minimum accuracy and (2) beats the current
champion by a margin. Run it twice: the first run promotes, the second is rejected (no improvement)."""
import sys; sys.path.insert(0, ".")
import argparse, itertools
import mlflow, torch
from torch import nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from common import register, client, alias_version

ap = argparse.ArgumentParser()
ap.add_argument("--min-accuracy", type=float, default=0.90, help="absolute quality bar")
ap.add_argument("--min-gain", type=float, default=0.005, help="must beat champion by this much")
ap.add_argument("--epochs", type=int, default=30)
args = ap.parse_args()

NAME, EXP = "digits-gated", "demo10-gated-promotion"
X, y = load_digits(return_X_y=True)
X_tmp, X_te, y_tmp, y_te = train_test_split(X / 16.0, y, test_size=0.2, random_state=0, stratify=y)
X_tr, X_va, y_tr, y_va = train_test_split(X_tmp, y_tmp, test_size=0.2, random_state=0, stratify=y_tmp)
tt = lambda a, dt=torch.float32: torch.tensor(a, dtype=dt)
X_tr, X_va, X_te, y_tr, y_va, y_te = tt(X_tr), tt(X_va), tt(X_te), tt(y_tr, torch.long), tt(y_va, torch.long), tt(y_te, torch.long)

def train(hidden, lr):
    torch.manual_seed(0)
    net = nn.Sequential(nn.Linear(64, hidden), nn.ReLU(), nn.Linear(hidden, 10))
    opt, loss_fn = torch.optim.Adam(net.parameters(), lr=lr), nn.CrossEntropyLoss()
    for epoch in range(args.epochs):
        opt.zero_grad(); loss = loss_fn(net(X_tr), y_tr); loss.backward(); opt.step()
        mlflow.log_metric("train_loss", loss.item(), step=epoch)
    with torch.no_grad():
        return net, (net(X_va).argmax(1) == y_va).float().mean().item()

mlflow.set_experiment(EXP)
with mlflow.start_run(run_name="sweep-and-gate") as parent:
    # 1. Sweep: nested child runs. Choose by VALIDATION accuracy; keep the test set for the final gate
    best = None
    for hidden, lr in itertools.product([16, 64], [0.01, 0.05]):
        with mlflow.start_run(run_name=f"h{hidden}-lr{lr}", nested=True):
            mlflow.log_params({"hidden": hidden, "lr": lr})
            net, val_acc = train(hidden, lr)
            mlflow.log_metric("val_accuracy", val_acc)
            print(f"  h={hidden:<3} lr={lr:<5} val_accuracy={val_acc:.4f}")
            if best is None or val_acc > best[0]:
                best = (val_acc, net, hidden, lr)
    val_acc, net, hidden, lr = best
    with torch.no_grad():
        test_acc = (net(X_te).argmax(1) == y_te).float().mean().item()
    mlflow.log_params({"best_hidden": hidden, "best_lr": lr})
    mlflow.log_metrics({"best_val_accuracy": val_acc, "test_accuracy": test_acc})

    # 2. Gate
    champ_v = alias_version(NAME, "champion")
    champ_acc = float(client.get_model_version(NAME, champ_v).tags["test_accuracy"]) if champ_v else None
    reasons = []
    if test_acc < args.min_accuracy:
        reasons.append(f"test accuracy {test_acc:.4f} is below the bar {args.min_accuracy}")
    if champ_acc is not None and test_acc < champ_acc + args.min_gain:
        reasons.append(f"not better than champion v{champ_v} ({champ_acc:.4f}) by {args.min_gain}")

    # 3. Register every candidate (so the history is kept), promote only if the gate passes
    net.eval()                                   # exported models are frozen: set eval mode BEFORE logging
    info = mlflow.pytorch.log_model(net, name="model", input_example=X_te[:2].numpy())
    mv = register(info.model_uri, NAME, tags={"test_accuracy": f"{test_acc:.4f}", "source_run": parent.info.run_id})
    if reasons:
        client.set_model_version_tag(NAME, mv.version, "gate", "rejected: " + "; ".join(reasons))
        mlflow.set_tag("gate", "rejected")
        print(f"REJECTED v{mv.version} (test accuracy {test_acc:.4f}): " + "; ".join(reasons))
    else:
        client.set_registered_model_alias(NAME, "champion", mv.version)
        client.set_model_version_tag(NAME, mv.version, "gate", "passed")
        mlflow.set_tag("gate", "passed")
        print(f"PASSED  v{mv.version} (test accuracy {test_acc:.4f}) -> champion (was v{champ_v})")
