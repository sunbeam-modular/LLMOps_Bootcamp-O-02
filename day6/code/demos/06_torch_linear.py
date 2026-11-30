"""Demo 6 (simplest PyTorch): learn y = 3x + 2 with one neuron. Log the loss CURVE, register, predict."""
import sys; sys.path.insert(0, ".")
import mlflow, numpy as np, torch
from torch import nn
from common import register

torch.manual_seed(0)
x = torch.rand(200, 1) * 10
y = 3 * x + 2 + torch.randn(200, 1) * 0.5            # true weight 3, bias 2, a little noise

model = nn.Linear(1, 1)
opt = torch.optim.SGD(model.parameters(), lr=0.02)
loss_fn = nn.MSELoss()

mlflow.set_experiment("demo06-torch-linear")
with mlflow.start_run(run_name="one-neuron"):
    mlflow.log_params({"lr": 0.02, "epochs": 1000, "optimizer": "SGD"})
    for epoch in range(1000):
        opt.zero_grad()
        loss = loss_fn(model(x), y)
        loss.backward()
        opt.step()
        if epoch % 50 == 0:
            mlflow.log_metric("train_loss", loss.item(), step=epoch)     # one point per step = a curve
    w, b = model.weight.item(), model.bias.item()
    mlflow.log_metrics({"final_loss": loss.item(), "learned_weight": w, "learned_bias": b})
    example = np.array([[1.0], [5.0]], dtype=np.float32)
    info = mlflow.pytorch.log_model(model, name="model", input_example=example)
    mv = register(info.model_uri, "torch-linear", alias="champion")
    print(f"learned weight={w:.2f} (true 3), bias={b:.2f} (true 2), loss={loss.item():.3f}")

# Load by alias with the generic pyfunc API: numpy in, numpy out
m = mlflow.pyfunc.load_model("models:/torch-linear@champion")
print("predict x=[2, 10]:", np.round(m.predict(np.array([[2.0], [10.0]], dtype=np.float32)).ravel(), 2), "(expect about 8 and 32)")
