import mlflow
from dotenv import load_dotenv
import os

# load the variables from .env file
load_dotenv()

# get the tracking url
tracking_url = os.getenv("MLFLOW_TRACKING_URI")

# set the tracking url
mlflow.set_tracking_uri(tracking_url)

# set the experiment name
mlflow.set_experiment("program1")

# create a rune
with mlflow.start_run(run_name="second_run"):

    # log parameter
    mlflow.log_param("top_k", 10)
    mlflow.log_param("chunk_size", 100)

    # log metrics
    mlflow.log_metric("mse", 160)
    mlflow.log_metric("mae", 30)
    mlflow.log_metric("mape", 25)

    # log the text
    mlflow.log_text("what is docker, explain in one line", "myprompt.txt")