from sklearn import svm
from sklearn import datasets
from joblib import dump

# Load data
iris = datasets.load_iris()
X, y = iris.data, iris.target

# Train model
clf = svm.SVC(gamma='scale')
clf.fit(X, y)

# Save as model.joblib
dump(clf, 'model.joblib')   