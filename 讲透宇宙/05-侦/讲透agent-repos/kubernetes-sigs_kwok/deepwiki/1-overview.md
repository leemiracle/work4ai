<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dependencies.yaml](.dependencies.yaml)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/golangci-lint.yaml](.github/workflows/golangci-lint.yaml)
- [.github/workflows/releases.yaml](.github/workflows/releases.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.golangci.yaml](.golangci.yaml)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/requirements.sh](hack/requirements.sh)
- [site/content/en/_index.md](site/content/en/_index.md)
- [site/content/en/docs/contributing/development.md](site/content/en/docs/contributing/development.md)
- [site/content/en/docs/design/architecture.md](site/content/en/docs/design/architecture.md)
- [site/content/en/docs/design/introduction.md](site/content/en/docs/design/introduction.md)
- [site/content/en/docs/user/all-in-one-image.md](site/content/en/docs/user/all-in-one-image.md)
- [site/content/en/docs/user/configuration.md](site/content/en/docs/user/configuration.md)
- [site/content/en/docs/user/kwok-in-cluster.md](site/content/en/docs/user/kwok-in-cluster.md)
- [site/content/en/docs/user/kwok-manage-nodes-and-pods.md](site/content/en/docs/user/kwok-manage-nodes-and-pods.md)
- [site/content/en/docs/user/kwok-out-cluster.md](site/content/en/docs/user/kwok-out-cluster.md)
- [site/content/en/docs/user/kwokctl-auditing.md](site/content/en/docs/user/kwokctl-auditing.md)
- [site/content/en/docs/user/kwokctl-manage-cluster.md](site/content/en/docs/user/kwokctl-manage-cluster.md)
- [site/content/en/docs/user/kwokctl-platform-specific-binaries.md](site/content/en/docs/user/kwokctl-platform-specific-binaries.md)
- [site/content/en/docs/user/kwokctl-snapshot.md](site/content/en/docs/user/kwokctl-snapshot.md)

</details>



KWOK (Kubernetes WithOut Kubelet) is a toolkit for simulating thousands of Kubernetes nodes and pods without running actual containers or kubelets. This document provides an architectural overview of the KWOK system, its core components, and how they interact to provide a lightweight Kubernetes simulation environment.

For information about installing and using KWOK, see [Usage Guide](#4). For deployment strategies, see [Deployment](#5). For development and contribution guidelines, see [Development](#6).

## What is KWOK?

KWOK provides two main tools that work together to simulate Kubernetes clusters:

- **`kwok`** - A controller that simulates the lifecycle of Kubernetes resources (nodes, pods, etc.) by managing their status without running actual workloads
- **`kwokctl`** - A CLI tool that creates and manages complete Kubernetes clusters with simulated nodes

The system enables testing scenarios that require large numbers of nodes and pods while consuming minimal CPU and memory resources compared to real clusters.

## System Architecture

The KWOK toolkit consists of two primary components that work together through a runtime abstraction layer:

```mermaid
graph TB
    subgraph "KWOK Toolkit"
        kwokctl["kwokctl<br/>Cluster Management CLI"]
        kwok["kwok<br/>Resource Simulation Controller"]
    end
    
    subgraph "Runtime Abstraction Layer"
        binary["Binary Runtime<br/>Native process execution"]
        docker["Docker Runtime<br/>Container-based execution"]
        podman["Podman Runtime<br/>Container-based execution"]
        kind["Kind Runtime<br/>Kubernetes-in-Docker"]
        nerdctl["Nerdctl Runtime<br/>Container-based execution"]
    end
    
    subgraph "Kubernetes Control Plane"
        etcd["etcd<br/>Key-value store"]
        apiserver["kube-apiserver<br/>Kubernetes API"]
        scheduler["kube-scheduler<br/>Pod scheduler"]
        controller_mgr["kube-controller-manager<br/>Control loops"]
    end
    
    subgraph "Simulated Resources"
        fake_nodes["Fake Nodes<br/>Simulated kubelet behavior"]
        fake_pods["Fake Pods<br/>Simulated container behavior"]
    end
    
    kwokctl --> binary
    kwokctl --> docker
    kwokctl --> podman
    kwokctl --> kind
    kwokctl --> nerdctl
    
    binary --> etcd
    binary --> apiserver
    binary --> scheduler
    binary --> controller_mgr
    binary --> kwok
    
    kwok --> apiserver
    kwok --> fake_nodes
    kwok --> fake_pods
    
    apiserver --> etcd
    scheduler --> apiserver
    controller_mgr --> apiserver
```

Sources: [site/content/en/_index.md:17-20](), [site/content/en/docs/design/architecture.md:14-28]()

## Core Components

### kwok Controller

The `kwok` controller is the core simulation engine that manages fake Kubernetes resources. It operates as a specialized controller similar to `kube-controller-manager`.

```mermaid
graph TB
    subgraph "kwok Controller Core"
        main_controller["main.Controller<br/>Event coordination hub"]
        config_loader["config.Loader<br/>KwokConfiguration processing"]
        stages_mgr["stages.Manager<br/>Lifecycle definition loader"]
    end
    
    subgraph "Specialized Controllers"
        node_ctrl["controllers.NodeController<br/>Node lifecycle simulation"]
        pod_ctrl["controllers.PodController<br/>Pod lifecycle simulation"] 
        stage_ctrl["controllers.StageController<br/>Generic resource simulation"]
        lease_ctrl["controllers.NodeLeaseController<br/>Node heartbeat simulation"]
    end
    
    subgraph "Event Processing Pipeline"
        informers["cache.SharedInformerFactory<br/>Resource event watching"]
        event_channels["workqueue.Interface<br/>Event distribution"]
        delay_queue["workqueue.DelayingInterface<br/>Staged execution timing"]
        workers["runtime.GoRoutinePool<br/>Parallel processing"]
    end
    
    subgraph "Kubernetes API Integration"
        api_server["kube-apiserver<br/>Kubernetes API endpoint"]
        dynamic_client["dynamic.Client<br/>Generic resource operations"]
        typed_client["kubernetes.Clientset<br/>Specific resource operations"]
    end
    
    main_controller --> config_loader
    main_controller --> stages_mgr
    main_controller --> node_ctrl
    main_controller --> pod_ctrl
    main_controller --> stage_ctrl
    main_controller --> lease_ctrl
    
    informers --> event_channels
    event_channels --> node_ctrl
    event_channels --> pod_ctrl
    event_channels --> stage_ctrl
    
    node_ctrl --> delay_queue
    pod_ctrl --> delay_queue
    stage_ctrl --> delay_queue
    delay_queue --> workers
    
    node_ctrl --> dynamic_client
    pod_ctrl --> typed_client
    stage_ctrl --> dynamic_client
    
    dynamic_client --> api_server
    typed_client --> api_server
    informers --> api_server
```

Sources: [site/content/en/docs/design/architecture.md:19-28](), [cmd/kwok](), [pkg/kwok]()

### kwokctl Cluster Manager

The `kwokctl` tool provides cluster lifecycle management through a runtime abstraction that supports multiple execution environments:

```mermaid
graph TD
    subgraph "kwokctl CLI Commands"
        create["kwokctl create cluster<br/>Provisions new cluster"]
        delete["kwokctl delete cluster<br/>Removes cluster"]
        snapshot["kwokctl snapshot<br/>save/restore/export"]
        logs["kwokctl logs<br/>Component log access"]
        kubectl_proxy["kwokctl kubectl<br/>Kubernetes CLI proxy"]
    end
    
    subgraph "Runtime Registry & Selection"
        registry["runtime.Registry<br/>Factory for runtime types"]
        detection["runtime.AutoDetect<br/>Available runtime discovery"]
    end
    
    subgraph "Runtime Implementations" 
        compose_runtime["runtime.ComposeRuntime<br/>Docker/Podman/Nerdctl orchestration"]
        kind_runtime["runtime.KindRuntime<br/>Kubernetes-in-Docker clusters"]
        binary_runtime["runtime.BinaryRuntime<br/>Native process execution"]
    end
    
    subgraph "Cluster Lifecycle Operations"
        install["cluster.Install<br/>Setup working directory<br/>Generate PKI certificates"]
        up_down["cluster.Up/Down<br/>Start/stop components<br/>Manage networking"]
        snapshot_ops["snapshot.Operations<br/>Save/restore cluster state<br/>etcd backup/restore"]
    end
    
    create --> registry
    delete --> registry
    snapshot --> registry
    logs --> registry
    kubectl_proxy --> registry
    
    registry --> detection
    detection --> compose_runtime
    detection --> kind_runtime
    detection --> binary_runtime
    
    compose_runtime --> install
    kind_runtime --> install
    binary_runtime --> install
    
    install --> up_down
    snapshot --> snapshot_ops
```

Sources: [cmd/kwokctl](), [pkg/kwokctl](), [site/content/en/docs/design/architecture.md:32-78]()

## Configuration and Stage System

KWOK uses a configuration-driven approach where resource behavior is defined through "Stages" - declarative specifications of how resources should transition between states:

```mermaid
graph LR
    subgraph "Configuration Sources"
        env_vars["Environment Variables<br/>Runtime preferences"]
        cli_flags["Command Line Flags<br/>Override parameters"]
        config_files["KwokConfiguration<br/>YAML configuration files"]
        defaults["Compiled Defaults<br/>Fallback values"]
    end
    
    subgraph "Configuration Processing"
        config_system["config.Config<br/>Load/Save/Marshal/Unmarshal"]
        version_conversion["config.ConvertTo<br/>Internal ↔ v1alpha1"]
        validation["config.Validate<br/>Schema and constraint checks"]
    end
    
    subgraph "Stage Definitions"
        node_stages["NodeStage<br/>Node lifecycle behavior"]
        pod_stages["PodStage<br/>Pod lifecycle behavior"]
        resource_stages["Stage<br/>Generic resource behavior"]
    end
    
    env_vars --> config_system
    cli_flags --> config_system
    config_files --> config_system
    defaults --> config_system
    
    config_system --> version_conversion
    version_conversion --> validation
    
    validation --> node_stages
    validation --> pod_stages
    validation --> resource_stages
```

Sources: [pkg/config](), [pkg/apis/config/v1alpha1](), [site/content/en/docs/user/configuration.md:13-46]()

## Resource Simulation Flow

The following diagram shows how KWOK simulates Kubernetes resource lifecycles:

```mermaid
sequenceDiagram
    participant User
    participant APIServer as "kube-apiserver"
    participant KwokController as "kwok.Controller"
    participant NodeController as "controllers.NodeController"
    participant PodController as "controllers.PodController"
    participant StageController as "controllers.StageController"
    
    User->>APIServer: Create Node/Pod
    APIServer->>KwokController: Resource Event
    KwokController->>NodeController: Node Event
    KwokController->>PodController: Pod Event
    KwokController->>StageController: Generic Resource Event
    
    NodeController->>NodeController: Apply NodeStage rules
    PodController->>PodController: Apply PodStage rules
    StageController->>StageController: Apply Stage rules
    
    NodeController->>APIServer: Update Node Status
    PodController->>APIServer: Update Pod Status
    StageController->>APIServer: Update Resource Status
    
    APIServer->>User: Resource Status Updated
```

Sources: [pkg/kwok/controllers](), [site/content/en/docs/design/architecture.md:21-26]()

## Integration Points

KWOK integrates with the Kubernetes ecosystem through standard APIs and protocols:

| Component | Integration Method | Purpose |
|-----------|-------------------|---------|
| `kube-apiserver` | Kubernetes client-go | Resource CRUD operations |
| `etcd` | Direct etcd client | Snapshot/restore operations |
| `kubectl` | Standard kubeconfig | User interaction |
| `prometheus` | Metrics endpoint | Observability |
| Container runtimes | Runtime abstraction | Flexible deployment |

The system maintains full compatibility with standard Kubernetes tooling by implementing the kubelet API contract without running actual containers.

Sources: [go.mod:36-46](), [pkg/kwokctl/runtime](), [site/content/en/_index.md:43]()

---

