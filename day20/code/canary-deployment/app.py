import os
import numpy as np
from kserve import Model, ModelServer
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression

class IrisModel(Model):
    def __init__(self, name: str):
        super().__init__(name)
        self.version = os.environ.get("MODEL_VERSION", "v1")
        self.load()

    def load(self):
        iris = load_iris()
        self.model = LogisticRegression(max_iter=200)
        self.model.fit(iris.data, iris.target)
        self.ready = True

    def predict(self, payload, headers=None):
        instances = payload["instances"]
        preds = self.model.predict(np.array(instances)).tolist()
        return {
            "predictions": preds,
            "model_version": self.version
        }

if __name__ == "__main__":
    model = IrisModel("iris")

    # serve the model
    ModelServer().start([model])