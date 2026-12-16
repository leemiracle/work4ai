<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 4 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/consts/consts.go](pkg/consts/consts.go)
- [site/content/en/_index.md](site/content/en/_index.md)
- [site/content/en/docs/contributing/development.md](site/content/en/docs/contributing/development.md)
- [site/content/en/docs/design/architecture.md](site/content/en/docs/design/architecture.md)
- [site/content/en/docs/design/introduction.md](site/content/en/docs/design/introduction.md)
- [site/content/en/docs/generated/kwokctl_create_cluster.md](site/content/en/docs/generated/kwokctl_create_cluster.md)
- [site/content/en/docs/user/all-in-one-image.md](site/content/en/docs/user/all-in-one-image.md)
- [site/content/en/docs/user/configuration.md](site/content/en/docs/user/configuration.md)
- [site/content/en/docs/user/kwok-in-cluster.md](site/content/en/docs/user/kwok-in-cluster.md)
- [site/content/en/docs/user/kwok-manage-nodes-and-pods.md](site/content/en/docs/user/kwok-manage-nodes-and-pods.md)
- [site/content/en/docs/user/kwok-out-cluster.md](site/content/en/docs/user/kwok-out-cluster.md)
- [site/content/en/docs/user/kwokctl-auditing.md](site/content/en/docs/user/kwokctl-auditing.md)
- [site/content/en/docs/user/kwokctl-manage-cluster.md](site/content/en/docs/user/kwokctl-manage-cluster.md)
- [site/content/en/docs/user/kwokctl-platform-specific-binaries.md](site/content/en/docs/user/kwokctl-platform-specific-binaries.md)
- [site/content/en/docs/user/kwokctl-snapshot.md](site/content/en/docs/user/kwokctl-snapshot.md)
- [test/e2e/kwokctl/dryrun/testdata/binary/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/binary/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/binary/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/binary/create_cluster_with_verbosity.txt)
- [test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_verbosity.txt)
- [test/e2e/kwokctl/dryrun/testdata/kind-podman/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/kind-podman/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/kind-podman/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/kind-podman/create_cluster_with_verbosity.txt)
- [test/e2e/kwokctl/dryrun/testdata/kind/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/kind/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/kind/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/kind/create_cluster_with_verbosity.txt)
- [test/e2e/kwokctl/dryrun/testdata/nerdctl/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/nerdctl/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/nerdctl/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/nerdctl/create_cluster_with_verbosity.txt)
- [test/e2e/kwokctl/dryrun/testdata/podman/create_cluster_with_extra.txt](test/e2e/kwokctl/dryrun/testdata/podman/create_cluster_with_extra.txt)
- [test/e2e/kwokctl/dryrun/testdata/podman/create_cluster_with_verbosity.txt](test/e2e/kwokctl/dryrun/testdata/podman/create_cluster_with_verbosity.txt)

</details>



This document provides practical guidance for using KWOK (Kubernetes WithOut Kubelet) in different scenarios and workflows. KWOK enables setting up simulated Kubernetes clusters for testing, development, and experimentation without the overhead of real kubelet processes.

For detailed cluster lifecycle operations, see [Cluster Management](#4.1). For advanced resource simulation techniques, see [Resource Lifecycle Simulation](#4.2). For cluster state management, see [Snapshots](#4.3). For monitoring and debugging, see [Observability](#4.4).

## Quick Start Workflows

### Basic Cluster Creation

The simplest way to get started with KWOK is using the `kwokctl` CLI tool:

```bash
# Create a cluster with default settings
kwokctl create cluster

# Create a named cluster
kwokctl create cluster --name my-cluster

# List existing clusters
kwokctl get clusters

# Delete a cluster
kwokctl delete cluster --name my-cluster
```

KWOK automatically detects the best available runtime on your system and creates a complete Kubernetes cluster with simulated components.

Sources: [site/content/en/docs/user/kwokctl-manage-cluster.md:17-55](), [site/content/en/docs/generated/kwokctl_create_cluster.md:1-103]()

### Container-Based Quick Start

For immediate experimentation without installation:

```bash
# Run KWOK in a container
docker run --rm -it -p 8080:8080 registry.k8s.io/kwok/cluster:v0.4.0-k8s.v1.28.0

# Connect using kubectl
kubectl -s :8080 get nodes
```

Sources: [site/content/en/docs/user/all-in-one-image.md:15-28]()

## Runtime Selection Guide

KWOK supports multiple runtime environments, each optimized for different use cases:

**Runtime Architecture Overview**
```mermaid
graph TB
    subgraph "kwokctl CLI Commands"
        create_cmd["kwokctl create cluster"]
        delete_cmd["kwokctl delete cluster"]
        get_cmd["kwokctl get clusters"]
    end
    
    subgraph "Runtime Detection & Selection"
        auto_detect["Runtime Auto-detection"]
        runtime_flag["--runtime flag override"]
    end
    
    subgraph "Available Runtimes"
        binary_rt["binary<br/>Direct process execution"]
        docker_rt["docker<br/>Container orchestration"]
        podman_rt["podman<br/>Container orchestration"]
        nerdctl_rt["nerdctl<br/>containerd integration"]
        kind_rt["kind<br/>Kubernetes-in-Docker"]
        lima_rt["lima<br/>Linux VM on macOS"]
        finch_rt["finch<br/>Container runtime"]
    end
    
    subgraph "Component Deployment"
        etcd_comp["etcd"]
        apiserver_comp["kube-apiserver"]
        controller_comp["kube-controller-manager"]
        scheduler_comp["kube-scheduler"]
        kwok_comp["kwok-controller"]
    end
    
    create_cmd --> auto_detect
    create_cmd --> runtime_flag
    auto_detect --> binary_rt
    auto_detect --> docker_rt
    auto_detect --> podman_rt
    
    binary_rt --> etcd_comp
    docker_rt --> etcd_comp
    kind_rt --> etcd_comp
    
    etcd_comp --> apiserver_comp
    apiserver_comp --> controller_comp
    apiserver_comp --> scheduler_comp
    apiserver_comp --> kwok_comp
```

### Runtime Characteristics

| Runtime | Use Case | Platform Support | Resource Usage |
|---------|----------|------------------|----------------|
| `binary` | Development, CI/CD | Linux (primary), others with custom binaries | Lowest |
| `docker` | General purpose, production testing | Cross-platform | Low |
| `podman` | Rootless containers, security-focused | Cross-platform | Low |
| `kind` | Kubernetes testing, integration tests | Cross-platform | Medium |
| `nerdctl` | containerd ecosystem | Linux-focused | Low |

Sources: [pkg/consts/consts.go:74-103](), [site/content/en/_index.md:56-80]()

**Runtime Selection Flow**
```mermaid
graph TD
    start["kwokctl create cluster"]
    check_flag{"--runtime specified?"}
    use_flag["Use specified runtime"]
    auto_detect["Auto-detect available runtime"]
    
    check_binary{"binary available?"}
    check_docker{"docker available?"}
    check_podman{"podman available?"}
    check_kind{"kind available?"}
    
    use_binary["RuntimeTypeBinary"]
    use_docker["RuntimeTypeDocker"]
    use_podman["RuntimeTypePodman"]
    use_kind["RuntimeTypeKind"]
    
    error["Error: No runtime available"]
    
    start --> check_flag
    check_flag -->|Yes| use_flag
    check_flag -->|No| auto_detect
    
    auto_detect --> check_binary
    check_binary -->|Yes| use_binary
    check_binary -->|No| check_docker
    check_docker -->|Yes| use_docker
    check_docker -->|No| check_podman
    check_podman -->|Yes| use_podman
    check_podman -->|No| check_kind
    check_kind -->|Yes| use_kind
    check_kind -->|No| error
```

Sources: [pkg/consts/consts.go:74-103]()

## Component Configuration Patterns

### Standard Component Stack

Every KWOK cluster includes these core components:

```mermaid
graph TB
    subgraph "Cluster Components"
        etcd["etcd<br/>ComponentEtcd"]
        apiserver["kube-apiserver<br/>ComponentKubeApiserver"]
        controller_mgr["kube-controller-manager<br/>ComponentKubeControllerManager"]
        scheduler["kube-scheduler<br/>ComponentKubeScheduler"]
        kwok_ctrl["kwok-controller<br/>ComponentKwokController"]
    end
    
    subgraph "Optional Components"
        prometheus["prometheus<br/>ComponentPrometheus"]
        jaeger["jaeger<br/>ComponentJaeger"]
        dashboard["dashboard<br/>ComponentDashboard"]
        metrics_server["metrics-server<br/>ComponentMetricsServer"]
    end
    
    etcd --> apiserver
    apiserver --> controller_mgr
    apiserver --> scheduler
    apiserver --> kwok_ctrl
    
    apiserver -.-> prometheus
    apiserver -.-> dashboard
    kwok_ctrl -.-> metrics_server
    apiserver -.-> jaeger
```

Sources: [pkg/consts/consts.go:106-118]()

### Component Customization

```bash
# Enable additional components
kwokctl create cluster --enable prometheus,jaeger,dashboard

# Disable default components  
kwokctl create cluster --disable kube-controller-manager

# Custom component configuration
kwokctl create cluster --extra-args apiserver=v=5
```

Sources: [site/content/en/docs/generated/kwokctl_create_cluster.md:12-29]()

## Configuration Management

### Configuration File Structure

KWOK uses Kubernetes-style configuration files:

```yaml
# kwok controller configuration
kind: KwokConfiguration
apiVersion: config.kwok.x-k8s.io/v1alpha1
options:
  enableCRDs: 
    - "Stage"
    - "ClusterResourceUsage"

---
# kwokctl cluster management configuration  
kind: KwokctlConfiguration
apiVersion: config.kwok.x-k8s.io/v1alpha1
options:
  kubeBinaryPrefix: "https://dl.k8s.io/release"
  runtime: "docker"
```

**Configuration Loading Priority**
```mermaid
graph LR
    cli_flags["CLI Flags<br/>--option=value"]
    env_vars["Environment Variables<br/>KWOK_*"]
    config_files["Config Files<br/>~/.kwok/kwok.yaml"]
    defaults["Built-in Defaults<br/>pkg/consts"]
    
    cli_flags -->|highest| merge["Configuration Merge"]
    env_vars -->|high| merge
    config_files -->|medium| merge  
    defaults -->|lowest| merge
    
    merge --> final_config["Final Configuration"]
```

Sources: [site/content/en/docs/user/configuration.md:13-47](), [pkg/consts/consts.go:21-71]()

## Common Usage Patterns

### Development and Testing

**Local Development Cluster**
```bash
# Lightweight cluster for development
kwokctl create cluster --runtime binary --name dev

# Add simulated nodes
kubectl apply -f - <<EOF
apiVersion: v1
kind: Node
metadata:
  name: fake-node-1
  annotations:
    kwok.x-k8s.io/node: fake
spec:
  taints:
  - effect: NoSchedule
    key: kwok.x-k8s.io/node
    value: fake
status:
  capacity:
    cpu: "4"
    memory: "8Gi"
    pods: "110"
  allocatable:
    cpu: "4" 
    memory: "8Gi"
    pods: "110"
EOF
```

Sources: [site/content/en/docs/user/kwok-manage-nodes-and-pods.md:38-89]()

### CI/CD Integration

**Pipeline Testing**
```bash
# Create cluster in CI
kwokctl create cluster --wait 30s

# Run tests against simulated cluster
kubectl apply -f test-workloads.yaml

# Cleanup
kwokctl delete cluster
```

### Performance Testing

**Large Scale Simulation**
```bash
# Create cluster with monitoring
kwokctl create cluster --enable prometheus,jaeger --name perf-test

# Use kwok to manage all nodes (for kubelet simulation)
kwokctl create cluster --kwok-controller-binary /path/to/kwok \
  --extra-args kwok-controller=manage-all-nodes=true
```

Sources: [test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_verbosity.txt:171]()

### Cluster State Management

```bash
# Save cluster state
kwokctl snapshot save --path cluster-backup.db

# Export cluster as YAML
kwokctl snapshot record --path cluster.yaml --snapshot

# Restore from backup
kwokctl snapshot restore --path cluster-backup.db
```

Sources: [site/content/en/docs/user/kwokctl-snapshot.md:22-30]()

## Integration Patterns

### In-Cluster Deployment

For deploying KWOK within an existing Kubernetes cluster:

```bash
# Deploy kwok controller
kubectl apply -f https://github.com/kubernetes-sigs/kwok/releases/download/v0.8.0/kwok.yaml

# Apply simulation stages
kubectl apply -f https://github.com/kubernetes-sigs/kwok/releases/download/v0.8.0/stage-fast.yaml
```

**In-Cluster Architecture**
```mermaid
graph TB
    subgraph "Existing Kubernetes Cluster"
        real_apiserver["Real kube-apiserver"]
        real_etcd["Real etcd"]
        real_scheduler["Real kube-scheduler"]
        
        subgraph "KWOK Components"
            kwok_deploy["kwok Deployment"]
            stage_crs["Stage CustomResources"]
            usage_crs["ResourceUsage CustomResources"]
        end
        
        subgraph "Simulated Resources"
            fake_nodes["Fake Nodes<br/>kwok.x-k8s.io/node=fake"]
            fake_pods["Fake Pods<br/>scheduled to fake nodes"]
        end
    end
    
    real_apiserver --> kwok_deploy
    kwok_deploy --> stage_crs
    kwok_deploy --> fake_nodes
    kwok_deploy --> fake_pods
    real_scheduler --> fake_pods
```

Sources: [site/content/en/docs/user/kwok-in-cluster.md:28-42]()

### All-in-One Container

For quick experimentation:

```bash
# Run complete cluster in single container
docker run --rm -it -p 8080:8080 registry.k8s.io/kwok/cluster:v0.8.0

# Set up kubeconfig
kubectl config set-cluster kwok --server=http://127.0.0.1:8080
kubectl config set-context kwok --cluster=kwok
kubectl config use-context kwok
```

Sources: [site/content/en/docs/user/all-in-one-image.md:39-56]()

## Next Steps

This guide covers the fundamental usage patterns for KWOK. For detailed information on specific aspects:

- **Cluster Operations**: See [Cluster Management](#4.1) for comprehensive cluster lifecycle management
- **Resource Simulation**: See [Resource Lifecycle Simulation](#4.2) for advanced node and pod simulation techniques  
- **State Management**: See [Snapshots](#4.3) for cluster backup, restore, and replay capabilities
- **Monitoring**: See [Observability](#4.4) for metrics collection, logging, and debugging workflows

Sources: [site/content/en/_index.md:47-55](), [README.md:22-31]()

---

