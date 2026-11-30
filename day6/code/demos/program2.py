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

def train_model():
    with mlflow.start_run():
        model = LinearRegression().fit(X_train, y_train)

        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        rmse = float(np.sqrt(mse))
        mae = mean_absolute_error(y_test, y_pred)

        mlflow.log_param("model", "LinearRegression")
        mlflow.log_metric("mse", mse)
        mlflow.log_metric("rmse", rmse)
        mlflow.log_metric("mae", mae)

        # input_example lets MLflow record the input schema (the "signature") automatically
        info = mlflow.sklearn.log_model(model, name="linear-regression-model", input_example=X_train.head(10))
        mv = register(info.model_uri, "diabetes-linear-regression", alias="champion")
        print(f"rmse={rmse:.2f}  registered version {mv.version} with alias 'champion'")

def inference_model():
    # referring the model directly from the mlflow server
    loaded = mlflow.pyfunc.load_model("models:/diabetes-linear-regression@champion")
    print("prediction for 3 patients:", np.round(loaded.predict(X_test.head(3)), 1))

if __name__ == '__main__':
    # train_model()
    inference_model()
