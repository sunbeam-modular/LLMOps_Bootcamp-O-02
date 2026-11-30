"""Demo 8: a realistic training loop. Train + validation loss every epoch, early stopping,
the best checkpoint saved as an artifact, and only the BEST weights registered."""
import sys; sys.path.insert(0, ".")
import copy
import mlflow, torch
from torch import nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from common import register

X, y = load_digits(return_X_y=True)
X = X / 16.0                                                 # pixels are 0..16: scale to 0..1
X_tmp, X_te, y_tmp, y_te = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
X_tr, X_va, y_tr, y_va = train_test_split(X_tmp, y_tmp, test_size=0.2, random_state=0, stratify=y_tmp)
t = lambda a, dt: torch.tensor(a, dtype=dt)
X_tr, X_va, X_te = (t(a, torch.float32) for a in (X_tr, X_va, X_te))
y_tr, y_va, y_te = (t(a, torch.long) for a in (y_tr, y_va, y_te))

torch.manual_seed(0)
net = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 10))
opt, loss_fn = torch.optim.Adam(net.parameters(), lr=0.003), nn.CrossEntropyLoss()
PATIENCE, MAX_EPOCHS, BATCH = 5, 60, 64

mlflow.set_experiment("demo08-torch-digits")
with mlflow.start_run(run_name="mlp-early-stopping"):
    mlflow.log_params({"lr": 0.003, "batch": BATCH, "dropout": 0.2, "patience": PATIENCE, "max_epochs": MAX_EPOCHS})
    best_val, best_state, bad = float("inf"), None, 0
    for epoch in range(MAX_EPOCHS):
        net.train()
        perm = torch.randperm(len(X_tr))
        for i in range(0, len(perm), BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad(); loss_fn(net(X_tr[idx]), y_tr[idx]).backward(); opt.step()
        net.eval()
        with torch.no_grad():
            tr_loss, va_loss = loss_fn(net(X_tr), y_tr).item(), loss_fn(net(X_va), y_va).item()
            va_acc = (net(X_va).argmax(1) == y_va).float().mean().item()
        mlflow.log_metrics({"train_loss": tr_loss, "val_loss": va_loss, "val_accuracy": va_acc}, step=epoch)
        if va_loss < best_val - 1e-4:
            best_val, best_state, bad = va_loss, copy.deepcopy(net.state_dict()), 0
            torch.save(best_state, "best.pt")
            mlflow.log_artifact("best.pt", artifact_path="checkpoints")   # latest best checkpoint
        else:
            bad += 1
            if bad >= PATIENCE:
                print(f"early stop at epoch {epoch}")
                break
    net.load_state_dict(best_state)                       # go back to the best weights
    net.eval()
    with torch.no_grad():
        test_acc = (net(X_te).argmax(1) == y_te).float().mean().item()
    mlflow.log_metrics({"best_val_loss": best_val, "test_accuracy": test_acc, "epochs_run": epoch + 1})
    info = mlflow.pytorch.log_model(net, name="model", input_example=X_te[:2].numpy())
    mv = register(info.model_uri, "digits-mlp", alias="champion", tags={"test_accuracy": f"{test_acc:.4f}"})
    print(f"epochs run={epoch + 1}  best_val_loss={best_val:.4f}  test_accuracy={test_acc:.4f}  -> digits-mlp v{mv.version}")
