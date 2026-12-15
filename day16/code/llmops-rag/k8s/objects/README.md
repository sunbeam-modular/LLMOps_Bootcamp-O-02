# Kubernetes demo objects (nginx, httpd, busybox)

One small, commented file per object type. All namespaced objects use the namespace `objects-demo`.
**Not applied by me** (no cluster in my sandbox): the files were checked to be valid YAML with the right `apiVersion` and `kind`, nothing more. Dry-run once before class:

```bash
kubectl apply --dry-run=server -f k8s/objects/<file>.yaml
```

Start with `kind create cluster --config k8s/kind-config.yaml`, then:

```bash
kubectl apply -f k8s/objects/00-namespace.yaml
kubectl apply -f k8s/objects/01-pod-nginx.yaml          # any file, in any order after 00
kubectl apply -k k8s/objects/                           # core set: namespace, 2 Deployments, 2 Services, ConfigMap, Secret
kubectl -n objects-demo get all
kubectl delete namespace objects-demo                   # remove everything (PV and PriorityClass are cluster-wide: delete them too)
kubectl delete pv demo-pv ; kubectl delete priorityclass demo-high
```

| File | Object | Teaches |
|---|---|---|
| 00 | Namespace | grouping |
| 01 | Pod (nginx) | smallest unit, requests/limits |
| 02 | Pod (busybox command) | command/args, env, restartPolicy |
| 03 | Pod, 2 containers | sidecar, shared emptyDir |
| 04 | Pod with init container | init order, httpd serving a generated page |
| 05 | Pod with probes | startup, liveness, readiness |
| 06 | Pod, hardened | runAsUser, read-only root FS, dropped capabilities |
| 07 | ReplicaSet | keeping N Pods |
| 08 | Deployment (nginx) | rolling update, rollback |
| 09 | Deployment (httpd) | second app |
| 10, 11 | Service ClusterIP | stable name, selectors |
| 12 | Service NodePort | node ports (use port-forward on kind) |
| 13 | Service headless | per-Pod DNS |
| 14 | ConfigMap | settings, file content |
| 15 | Secret | base64 is not encryption (fake values) |
| 16 | Pod env from ConfigMap/Secret | envFrom, valueFrom |
| 17 | Deployment + ConfigMap volume | config as a file |
| 18 | Ingress | host and path routing to nginx and httpd |
| 19 | StatefulSet + headless Service | stable names, PVC per Pod |
| 20 | DaemonSet | one Pod per node |
| 21 | Job | completions, parallelism |
| 22 | CronJob | schedules |
| 23 | PVC + Pod | persistent storage (default StorageClass) |
| 24 | PV + PVC (hostPath) | static provisioning (demo only) |
| 25 | HorizontalPodAutoscaler | CPU autoscaling (needs metrics-server) |
| 26 | PodDisruptionBudget | safe node drains |
| 27 | ResourceQuota + LimitRange | namespace caps and defaults |
| 28 | ServiceAccount, Role, RoleBinding | least-privilege RBAC |
| 29 | NetworkPolicy | allow only labelled clients (needs an enforcing CNI) |
| 30 | Deployment with spread/affinity | scheduling |
| 31 | PriorityClass + Pod | priority |
| 32 | Pod with Downward API | Pod facts as env/files |
| 33 | Pod with preStop | graceful shutdown |
| kustomization.yaml | Kustomization | apply a set at once |

Dependencies: 10 needs 08; 11 needs 09; 16 and 17 need 14 and 15; 18 needs 08-11 and the ingress controller; 25 and 26 need 08 (25 also metrics-server).
Do not apply 27 (quota) before the others unless you want to see limits enforced.
