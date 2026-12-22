import bentoml
from sklearn import svm, datasets

iris = datasets.load_iris()
X, y = iris.data, iris.target
model = svm.SVC()
model.fit(X, y)

# Save to BentoML Model Store
bentoml.sklearn.save_model("mymodel", model)