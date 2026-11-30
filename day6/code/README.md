## Installation Options

### Using Docker Container

```yaml
# compose.yaml
services:
  mlflow:
    image: ghcr.io/mlflow/mlflow:v3.18.0
    ports: ["5000:5000"]
    volumes: [mlflow-data:/mlflow]
    command: >
      mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite:////mlflow/mlflow.db
      --artifacts-destination /mlflow/artifacts
      --serve-artifacts
      --cors-allowed-origins "http://172.16.140.130:5000,http://localhost:5000,http://127.0.0.1:5000"
      --allowed-hosts "172.16.140.130:5000,localhost:5000,127.0.0.1:5000"

volumes:
  mlflow-data:
```

```bash

# start the container
> docker compose up -d

```

### Using MLFlow Directly

```bash

# install mlflow directly on the machine
> pip install mlflow

# start the mlflow server
> mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite3://./mlflow.db
      --artifacts-destination ./artifacts
      --serve-artifacts
      --cors-allowed-origins "http://172.16.140.130:5000,http://localhost:5000,http://127.0.0.1:5000"
      --allowed-hosts "172.16.140.130:5000,localhost:5000,127.0.0.1:5000"

```