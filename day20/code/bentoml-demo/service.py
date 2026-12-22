import bentoml
import numpy as np
from pydantic import BaseModel

class IrisFeatures(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

@bentoml.service(
    name="iris_classifier",
    resources={"cpu": "1"},
    traffic={"timeout": 10},
)
class IrisClassifier:
    # load the latest version model
    bento_model = bentoml.models.BentoModel("mymodel:latest")

    def __init__(self):
        self.model = bentoml.sklearn.load_model(self.bento_model)

    @bentoml.api
    def predict(self, input_data: IrisFeatures) -> list:
        data = np.array([[
            input_data.sepal_length,
            input_data.sepal_width,
            input_data.petal_length,
            input_data.petal_width,
        ]])
        return self.model.predict(data).tolist()