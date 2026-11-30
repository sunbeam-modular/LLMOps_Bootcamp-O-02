"""Demo 1 (simplest): one classic model, one run, register it, give it an alias, load it back."""
import sys; sys.path.insert(0, ".")
import mlflow, numpy as np
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
from sklearn.model_selection import train_test_split
from common import register

X, y = load_diabetes(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

mlflow.set_experiment("demo01-linear-regression")
with mlflow.start_run(run_name="linreg-baseline"):
    model = LinearRegression().fit(X_train, y_train)
    rmse = float(np.sqrt(mean_squared_error(y_test, model.predict(X_test))))
    mae = mean_absolute_error(y_test, model.predict(X_test))
    mlflow.log_param("model", "LinearRegression")
    mlflow.log_metric("rmse", rmse)
    mlflow.log_metric("mae", mae)
    # input_example lets MLflow record the input schema (the "signature") automatically
    info = mlflow.sklearn.log_model(model, name="model", input_example=X_train.head(3))
    mv = register(info.model_uri, "diabetes-linreg", alias="champion")
    print(f"rmse={rmse:.2f}  registered version {mv.version} with alias 'champion'")

loaded = mlflow.pyfunc.load_model("models:/diabetes-linreg@champion")
print("prediction for 3 patients:", np.round(loaded.predict(X_test.head(3)), 1))
