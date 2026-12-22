from starlette.requests import Request
from typing import Dict
from sklearn.datasets import load_iris
from sklearn.ensemble import GradientBoostingClassifier
from ray import serve

# 1. Train the model
iris_dataset = load_iris()
model = GradientBoostingClassifier()
model.fit(iris_dataset["data"], iris_dataset["target"])

# 2. Define the deployment
@serve.deployment()
class BoostingModel:
    def __init__(self, model):
        self.model = model
        self.label_list = iris_dataset["target_names"].tolist()

    async def __call__(self, request: Request) -> Dict:
        payload = (await request.json())["vector"]
        prediction = self.model.predict([payload])[0]
        human_name = self.label_list[prediction]
        return {"result": human_name, "prediction": prediction}

# 3. Deploy
serve.run(BoostingModel.bind(model), blocking=True)