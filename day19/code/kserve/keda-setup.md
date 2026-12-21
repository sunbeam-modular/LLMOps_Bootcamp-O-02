```bash
# install KEDA
helm repo add kedacore https://kedacore.github.io/charts
helm repo update
helm install keda kedacore/keda --namespace keda --create-namespace

# confirm if KEDA is installed
kubectl get pods -n keda

```

```yaml
# nginx-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-keda
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx-keda
  template:
    metadata:
      labels:
        app: nginx-keda
    spec:
      containers:
      - name: nginx
        image: nginx:latest
        ports:
        - containerPort: 80
```

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: cpu-scaledobject
spec:
  scaleTargetRef:
    name: my-deployment
  minReplicaCount: 1        # CPU trigger cannot scale to 0, must be >= 1
  maxReplicaCount: 10
  triggers:
  - type: cpu
    metricType: Utilization
    metadata:
      value: "50"           # Target average CPU utilization 50%
```