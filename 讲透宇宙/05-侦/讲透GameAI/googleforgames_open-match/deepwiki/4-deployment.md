<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 4 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .gitignore
- Dockerfile.ci
- Makefile
- cloudbuild.yaml
- go.mod
- go.sum
- install/helm/open-match/Chart.yaml
- install/helm/open-match/templates/om-configmap-default.yaml
- install/helm/open-match/templates/om-configmap-override.yaml
- install/helm/open-match/values-production.yaml
- install/helm/open-match/values.yaml

</details>



This document describes how to deploy Open Match in various environments. It covers deployment methods, configuration options, and environment-specific considerations. For information about specific component configurations, refer to [Components](#2).

## Deployment Overview

Open Match is designed to be deployed on Kubernetes, with Helm charts as the primary deployment method. The system can be deployed in various environments including Google Kubernetes Engine (GKE), Minikube, and Kubernetes in Docker (KinD).

```mermaid
graph TD
    subgraph "Deployment Methods"
        Helm["Helm Charts"] --> K8S["Kubernetes Cluster"]
        YAML["Generated YAML Files"] --> K8S
    end
    
    subgraph "Environments"
        K8S --> GKE["Google Kubernetes Engine"]
        K8S --> Minikube["Minikube (Local Development)"]
        K8S --> KinD["Kubernetes in Docker"]
    end
    
    subgraph "Components"
        K8S --> Frontend["Frontend Service"]
        K8S --> Backend["Backend Service"]
        K8S --> Query["Query Service"]
        K8S --> Sync["Synchronizer"]
        K8S --> Redis["Redis State Store"]
        K8S --> MMF["Match Function (Optional)"]
        K8S --> Evaluator["Evaluator (Optional)"]
        K8S --> Telemetry["Telemetry (Optional)"]
    end
```

Sources: [Makefile:33-47](), [install/helm/open-match/Chart.yaml:15-52](), [install/helm/open-match/values.yaml:52-89]()

## Deployment Methods

### Helm Charts

Helm is the recommended method for deploying Open Match. The project provides a comprehensive Helm chart with several configuration options.

```mermaid
graph TD
    subgraph "Open Match Helm Chart Structure"
        MainChart["open-match (Main Chart)"] --> OpenMatchCore["open-match-core"]
        MainChart --> Redis["Redis Database"]
        MainChart --> Telemetry["open-match-telemetry (Optional)"]
        MainChart --> Customize["open-match-customize (Optional)"]
        MainChart --> Scale["open-match-scale (Optional)"]
    end
    
    subgraph "Core Components"
        OpenMatchCore --> Frontend["Frontend Service"]
        OpenMatchCore --> Backend["Backend Service"]
        OpenMatchCore --> Query["Query Service"]
        OpenMatchCore --> Sync["Synchronizer"]
        OpenMatchCore --> SwaggerUI["Swagger UI (Optional)"]
    end
    
    subgraph "Customizable Components"
        Customize --> MMF["Match Function"]
        Customize --> Eval["Evaluator"]
    end
    
    subgraph "Telemetry Components"
        Telemetry --> Prometheus["Prometheus"]
        Telemetry --> Grafana["Grafana"]
    end
```

Sources: [install/helm/open-match/Chart.yaml:15-52](), [install/helm/open-match/values.yaml:154-215]()

### Pre-generated YAML Files

For environments where Helm cannot be used, Open Match provides pre-generated YAML files that can be applied directly to a Kubernetes cluster using `kubectl apply`.

The YAML files can be generated using:

```
make install/yaml/
```

This will create:
- `install/yaml/01-open-match-core.yaml`: Core Open Match components
- `install/yaml/02-open-match-demo.yaml`: Demo components
- `install/yaml/03-prometheus-chart.yaml`: Prometheus monitoring
- `install/yaml/04-grafana-chart.yaml`: Grafana dashboards
- `install/yaml/06-open-match-override-configmap.yaml`: Override configuration
- `install/yaml/07-open-match-default-evaluator.yaml`: Default evaluator

Sources: [Makefile:399-458]()

## Environment Setup

### Google Kubernetes Engine (GKE)

To create a GKE cluster and deploy Open Match:

1. Activate GCP APIs:
```
make activate-gcp-apis
```

2. Create a GKE cluster:
```
make create-gke-cluster
```

3. Push Helm charts:
```
make push-helm
```

4. Build and push Docker images:
```
make push-images -j$(nproc)
```

5. Install Open Match:
```
make install-chart
```

Sources: [Makefile:629-636](), [Makefile:346-350]()

### Minikube

For local development using Minikube:

1. Create a Minikube cluster:
```
make create-mini-cluster
```

2. Push Helm charts:
```
make push-helm
```

3. Build and push Docker images:
```
make push-images -j$(nproc)
```

4. Install Open Match:
```
make install-chart
```

Sources: [Makefile:641-642](), [Makefile:346-350]()

### Kubernetes in Docker (KinD)

For development using KinD:

1. Create a KinD cluster:
```
make create-kind-cluster
```

2. Get KinD kubeconfig:
```
make get-kind-kubeconfig
```

3. Push Helm charts:
```
make push-helm
```

4. Build and push Docker images:
```
make push-images -j$(nproc)
```

5. Install Open Match:
```
make install-chart
```

Sources: [Makefile:613-614](), [Makefile:616-621](), [Makefile:346-350]()

## Installation Options

Open Match provides several installation options through Helm chart values.

### Standard Installation

The standard installation deploys Open Match core components with the demo evaluator and match function:

```
make install-chart
```

This installs:
- Core components (Frontend, Backend, Query, Synchronizer)
- Redis for state storage
- Demo evaluator and match function

Sources: [Makefile:346-350]()

### Large Installation

For a complete installation including telemetry:

```
make install-large-chart
```

This installs everything in the standard installation plus:
- Prometheus for metrics collection
- Grafana for metrics visualization

Sources: [Makefile:336-343]()

### Scale Testing Installation

For scale testing:

```
make install-scale-chart
```

This installs Open Match with a configuration optimized for scale testing, including production-ready resource settings.

Sources: [Makefile:352-369]()

## Configuration

Open Match is configured through Helm chart values and ConfigMaps.

### Helm Chart Values

The main configuration file is `values.yaml` in the Helm chart. For production environments, `values-production.yaml` provides recommended settings.

Key configuration sections include:

- **Component Configuration**: Configure each component (Frontend, Backend, Query, etc.)
- **Redis Configuration**: Configure Redis state store
- **Telemetry**: Configure Prometheus and Grafana
- **Scaling**: Configure replica counts and resource limits

```mermaid
graph TD
    subgraph "Configuration Structure"
        Values["values.yaml"] --> ComponentConfig["Component Configuration"]
        Values --> RedisConfig["Redis Configuration"]
        Values --> TelemetryConfig["Telemetry Configuration"]
        Values --> GlobalConfig["Global Configuration"]
    end
    
    subgraph "Component Configuration"
        ComponentConfig --> Frontend["frontend:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Backend["backend:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Query["query:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Sync["synchronizer:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
    end
    
    subgraph "Redis Configuration"
        RedisConfig --> RedisAuth["auth:\n- enabled"]
        RedisConfig --> RedisResources["master:\n- resources"]
        RedisConfig --> RedisMetrics["metrics:\n- enabled"]
    end
    
    subgraph "Global Configuration"
        GlobalConfig --> K8sConfig["kubernetes:\n- resources\n- nodeSelector\n- tolerations"]
        GlobalConfig --> TLSConfig["tls:\n- enabled"]
        GlobalConfig --> ImageConfig["image:\n- registry\n- tag"]
    end
```

Sources: [install/helm/open-match/values.yaml:46-303](), [install/helm/open-match/values-production.yaml:46-298]()

### ConfigMaps

Open Match uses two main ConfigMaps:

1. **Default ConfigMap**: Contains default settings for all components
2. **Override ConfigMap**: Contains settings that override the defaults

The ConfigMaps are mounted as volumes in each component's container:

```yaml
configs:
  default:
    volumeName: om-config-volume-default
    mountPath: /app/config/default
    configName: '{{ include "openmatch.configmap.default" . }}'
  override:
    volumeName: om-config-volume-override
    mountPath: /app/config/override
    configName: '{{ include "openmatch.configmap.override" . }}'
```

Sources: [install/helm/open-match/values.yaml:91-103](), [install/helm/open-match/templates/om-configmap-default.yaml:15-144](), [install/helm/open-match/templates/om-configmap-override.yaml:15-50]()

## Docker Images

Open Match components are packaged as Docker images. The images are built and pushed to a registry using the following commands:

```
make build-images
make push-images
```

The default registry is `gcr.io/open-match-public-images`, but this can be overridden by setting the `REGISTRY` environment variable.

Sources: [Makefile:228-268]()

## Production Deployment

For production deployments, Open Match provides a `values-production.yaml` file with recommended settings.

Key production settings include:

- **Increased Replica Counts**: More replicas for high availability
- **Resource Limits**: Appropriate CPU and memory limits
- **Redis Configuration**: Optimized Redis settings for production loads
- **Horizontal Pod Autoscaler**: Automatic scaling based on load

To deploy with production settings:

```
helm upgrade open-match install/helm/open-match -f install/helm/open-match/values-production.yaml
```

Sources: [install/helm/open-match/values-production.yaml:107-298]()

## Scaling Considerations

Open Match can be scaled by adjusting the number of replicas for each component and configuring horizontal pod autoscaling.

Horizontal Pod Autoscaler settings in `values-production.yaml`:

```yaml
horizontalPodAutoScaler:
  frontend:
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
  backend:
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
  query:
    minReplicas: 5
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
```

Redis should also be scaled appropriately for production loads:

```yaml
redis:
  master:
    resources:
      requests:
        memory: 3Gi
        cpu: 3
      limits:
        memory: 6Gi
        cpu: 6
```

Sources: [install/helm/open-match/values-production.yaml:226-245](), [install/helm/open-match/values-production.yaml:115-125]()

## Security Configuration

Open Match supports TLS for secure communication between components.

To enable TLS:

1. Generate TLS certificates:
```
make tls-certs
```

2. Enable TLS in the Helm chart values:
```yaml
global:
  tls:
    enabled: true
    server:
      mountPath: /app/secrets/tls/server
    rootca:
      mountPath: /app/secrets/tls/rootca
```

Sources: [Makefile:584-593](), [install/helm/open-match/values.yaml:266-272]()

## Cleanup

To clean up an Open Match installation:

1. Delete the Helm chart:
```
make delete-chart
```

2. Delete the Kubernetes cluster:
   - For GKE: `make delete-gke-cluster`
   - For Minikube: `make delete-mini-cluster`
   - For KinD: `make delete-kind-cluster`

Sources: [Makefile:387-393](), [Makefile:639](), [Makefile:645](), [Makefile:623-624]()

## Telemetry and Monitoring

Open Match includes built-in telemetry and monitoring using Prometheus and Grafana.

To access telemetry:
- Prometheus: `make proxy-prometheus`
- Grafana: `make proxy-grafana`
- UI Dashboard: `make proxy-ui`

Sources: [Makefile:40-42]()

## Continuous Integration and Deployment

Open Match includes configuration for Cloud Build, which can be used for CI/CD pipelines.

The Cloud Build configuration in `cloudbuild.yaml` defines the build, test, and deployment steps for Open Match.

To run a local Cloud Build:
```
make local-cloud-build
```

Sources: [cloudbuild.yaml:46-175](), [Makefile:208-210]()

## Troubleshooting

Common deployment issues and their solutions:

1. **Redis Connection Issues**: Ensure Redis is properly configured and running. Check the Redis password settings if authentication is enabled.

2. **Image Pull Errors**: Ensure the registry is accessible and the image tags are correct. You may need to authenticate with the container registry.

3. **Resource Constraints**: Ensure your Kubernetes cluster has enough resources to run all components. Adjust resource limits if necessary.

4. **ConfigMap Mounting Issues**: Check that ConfigMaps are created correctly and properly mounted in the pods.

5. **TLS Issues**: If TLS is enabled, verify that certificates are generated and mounted correctly.

For detailed logs of a component:
```
kubectl logs -n open-match deployment/open-match-frontend
```

Sources: [install/helm/open-match/values.yaml:91-103](), [install/helm/open-match/values.yaml:266-272]()

---

