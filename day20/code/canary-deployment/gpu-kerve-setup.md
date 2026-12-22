```bash
# Delete the existing cluster
kind delete cluster --name llmops

# Confirm that the host Docker runtime configuration is in place
docker info 2>/dev/null | grep "Default Runtime"

# If it is not nvidia, execute:
sudo nvidia-ctk runtime configure --runtime=docker --set-as-default --cdi.enabled
sudo nvidia-ctk config --set accept-nvidia-visible-devices-as-volume-mounts=true --in-place
sudo systemctl restart docker

# Create new cluster
kind create cluster --config kind-config.yaml

# Install nvidia-container-toolkit inside the new node
docker exec llmops-worker bash -c '
apt-get update && apt-get install -y gnupg2 curl
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed "s#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g" \
  > /etc/apt/sources.list.d/nvidia-container-toolkit.list
apt-get update && apt-get install -y nvidia-container-toolkit
'

docker exec llmops-worker2 bash -c '
apt-get update && apt-get install -y gnupg2 curl
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed "s#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g" \
  > /etc/apt/sources.list.d/nvidia-container-toolkit.list
apt-get update && apt-get install -y nvidia-container-toolkit
'

# Configure containerd and restart
docker exec llmops-worker bash -c '
nvidia-ctk runtime configure --runtime=containerd --set-as-default
systemctl restart containerd
'
docker exec llmops-worker2 bash -c '
nvidia-ctk runtime configure --runtime=containerd --set-as-default
systemctl restart containerd
'

# Verify that the GPU is visible inside the node
docker exec llmops-worker nvidia-smi -L
docker exec llmops-worker2 nvidia-smi -L

# Install device plugin
kubectl apply -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.17.1/deployments/static/nvidia-device-plugin.yml

# Confirm is device plugin is installed
kubectl delete pod -n kube-system -l name=nvidia-device-plugin-ds

# Confirm that the node exposes GPU resources
kubectl get nodes -o jsonpath='{.items[*].status.allocatable.nvidia\.com/gpu}'

# Install KServe with standard mode
curl -s "https://raw.githubusercontent.com/kserve/kserve/master/hack/setup/quick-install/kserve-standard-mode-full-install-with-manifests.sh" | bash

# Install KServe with KNative mode

# Download script
curl -fsSL https://github.com/kserve/kserve/releases/download/v0.21.0/kserve-knative-mode-dependency-install.sh -o install.sh

# Replace the old istio chart with newer url
sed -i 's|https://istio-release.storage.googleapis.com/charts|https://blob.istio.io/istio-release/charts|g' install.sh

# Install KServe with KNative mode
bash install.sh

```

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: llmops
nodes:
  - role: control-plane
    kubeadmConfigPatches:
      - |
        kind: InitConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            node-labels: "ingress-ready=true"
    extraPortMappings:
      - containerPort: 80
        hostPort: 80
        protocol: TCP
      - containerPort: 443
        hostPort: 443
        protocol: TCP
  - role: worker
    extraMounts:
      - hostPath: /dev/null
        containerPath: /var/run/nvidia-container-devices/all
  - role: worker
    extraMounts:
      - hostPath: /dev/null
        containerPath: /var/run/nvidia-container-devices/all
```