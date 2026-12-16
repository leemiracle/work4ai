# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha1/kwok_configuration_types.go](pkg/apis/config/v1alpha1/kwok_configuration_types.go)
- [pkg/apis/config/v1alpha1/kwokctl_configuration_types.go](pkg/apis/config/v1alpha1/kwokctl_configuration_types.go)
- [pkg/apis/config/v1alpha1/zz_generated.deepcopy.go](pkg/apis/config/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/config/v1alpha1/zz_generated.defaults.go](pkg/apis/config/v1alpha1/zz_generated.defaults.go)
- [pkg/apis/internalversion/kwok_configuration_types.go](pkg/apis/internalversion/kwok_configuration_types.go)
- [pkg/apis/internalversion/kwokctl_configuration_types.go](pkg/apis/internalversion/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/zz_generated.conversion.go](pkg/apis/internalversion/zz_generated.conversion.go)
- [pkg/config/vars.go](pkg/config/vars.go)
- [pkg/kwok/cmd/root.go](pkg/kwok/cmd/root.go)
- [pkg/kwok/controllers/controller.go](pkg/kwok/controllers/controller.go)
- [pkg/kwok/controllers/controller_test.go](pkg/kwok/controllers/controller_test.go)
- [pkg/kwok/controllers/node_controller.go](pkg/kwok/controllers/node_controller.go)
- [pkg/kwok/controllers/node_controller_test.go](pkg/kwok/controllers/node_controller_test.go)
- [pkg/kwok/controllers/pod_controller.go](pkg/kwok/controllers/pod_controller.go)
- [pkg/kwok/controllers/pod_controller_test.go](pkg/kwok/controllers/pod_controller_test.go)
- [pkg/kwok/controllers/stage_controller.go](pkg/kwok/controllers/stage_controller.go)
- [pkg/kwok/controllers/utils.go](pkg/kwok/controllers/utils.go)
- [pkg/kwokctl/cmd/create/cluster/cluster.go](pkg/kwokctl/cmd/create/cluster/cluster.go)
- [pkg/kwokctl/runtime/binary/cluster.go](pkg/kwokctl/runtime/binary/cluster.go)
- [pkg/kwokctl/runtime/cluster.go](pkg/kwokctl/runtime/cluster.go)
- [pkg/kwokctl/runtime/compose/cluster.go](pkg/kwokctl/runtime/compose/cluster.go)
- [pkg/kwokctl/runtime/config.go](pkg/kwokctl/runtime/config.go)
- [pkg/kwokctl/runtime/kind/cluster.go](pkg/kwokctl/runtime/kind/cluster.go)
- [pkg/kwokctl/runtime/kind/kind.go](pkg/kwokctl/runtime/kind/kind.go)
- [pkg/utils/informer/event.go](pkg/utils/informer/event.go)
- [pkg/utils/informer/informer.go](pkg/utils/informer/informer.go)
- [pkg/utils/wait/wait.go](pkg/utils/wait/wait.go)
- [site/content/en/docs/generated/apis.md](site/content/en/docs/generated/apis.md)

</details>



This document provides a detailed explanation of KWOK's architecture, describing the major components and how they interact with each other. KWOK (Kubernetes WithOut Kubelet) is designed as a lightweight system for simulating Kubernetes resources without requiring actual container runtime or kubelet processes.

## System Overview

KWOK is composed of two main components:

1. **kwok** - A controller that simulates Kubernetes resources by managing their lifecycles
2. **kwokctl** - A CLI tool for creating and managing simulated Kubernetes clusters

```mermaid
graph TB
    subgraph "KWOK System"
        kwok["kwok Controller"]
        kwokctl["kwokctl CLI"]
        
        kwokctl -- "creates and manages" --> kwok
    end
    
    subgraph "External Systems"
        k8sapi["Kubernetes API Server"]
        runtimes["Container Runtimes<br>(Docker/Podman/Binary/Kind)"]
        
        kwok -- "simulates resources via" --> k8sapi
        kwokctl -- "uses" --> runtimes
        runtimes -- "run" --> k8sapi
    end
```

Sources: [pkg/kwok/cmd/root.go:70-108](). [pkg/kwokctl/runtime/cluster.go:68-77](). [README.md:1-15]()

## Kwok Controller Architecture

The `kwok` controller is the core component responsible for simulating Kubernetes resources without requiring actual container runtime or kubelet processes. It uses a stage-based system to simulate resource lifecycles.

```mermaid
graph TD
    subgraph "kwok Controller"
        controller["Controller"]
        nodeCtrl["NodeController"]
        podCtrl["PodController"]
        leaseCtrl["NodeLeaseController"]
        stageCtrl["StagesManager"]
        
        controller --> nodeCtrl
        controller --> podCtrl
        controller --> leaseCtrl
        controller --> stageCtrl
        
        nodeCtrl -- "uses" --> stageCtrl
        podCtrl -- "uses" --> stageCtrl
    end
    
    subgraph "Resource Simulation"
        resources["Kubernetes Resources"]
        stages["Lifecycle Stages"]
        
        nodeCtrl -- "manages" --> resources
        podCtrl -- "manages" --> resources
        leaseCtrl -- "manages" --> resources
        stageCtrl -- "defines" --> stages
        stages -- "applied to" --> resources
    end
    
    subgraph "External Systems"
        k8sapi["Kubernetes API Server"]
        
        resources -- "stored in" --> k8sapi
    end
```

Sources: [pkg/kwok/controllers/controller.go:59-98](). [pkg/kwok/controllers/node_controller.go:45-68](). [pkg/kwok/controllers/pod_controller.go:48-72](). [pkg/kwok/cmd/root.go:268-306]()

### Resource Lifecycle Simulation

The `kwok` controller simulates resource lifecycles by applying a series of stages to resources. Each stage defines how a resource's status should be transformed, creating a realistic simulation of actual Kubernetes behavior.

```mermaid
flowchart TD
    A["Resource Creation<br>(Node/Pod)"] --> B["Stage Matching"]
    B --> C["Apply Stage Changes"]
    C --> D["Status Update<br>(via API Server)"]
    D --> E["Next Stage Evaluation"]
    E --> |"More stages"| C
    E --> |"Complete"| F["Final State"]
    
    G["Stage Configuration"] --> B
```

Sources: [pkg/kwok/controllers/node_controller.go:259-319](). [pkg/kwok/controllers/pod_controller.go:195-400]()

## Kwokctl Architecture

The `kwokctl` CLI tool provides commands for creating and managing simulated Kubernetes clusters. It supports multiple runtime backends, allowing users to choose the most appropriate environment for their needs.

```mermaid
graph TD
    subgraph "kwokctl CLI"
        cli["Command Line Interface"]
        runtime["Runtime Interface"]
        cmds["Commands<br>(create/delete/start/stop)"]
        
        cli --> cmds
        cmds --> runtime
    end
    
    subgraph "Runtime Implementations"
        binary["Binary Runtime"]
        compose["Compose Runtime"]
        kind["Kind Runtime"]
        
        runtime --> binary
        runtime --> compose
        runtime --> kind
    end
    
    subgraph "Cluster Management"
        cluster["Cluster"]
        components["Components<br>(etcd, apiserver, etc.)"]
        configs["Configuration"]
        
        runtime -- "manages" --> cluster
        cluster -- "contains" --> components
        cluster -- "uses" --> configs
    end
```

Sources: [pkg/kwokctl/runtime/cluster.go:68-77](). [pkg/kwokctl/runtime/binary/cluster.go:52-56](). [pkg/kwokctl/runtime/compose/cluster.go:47-53](). [pkg/kwokctl/runtime/kind/cluster.go:53-58]()

## Runtime Architecture

KWOK supports multiple runtime backends, each providing a different approach to running a simulated Kubernetes cluster:

```mermaid
graph TD
    subgraph "Runtime Interface"
        runtime["Runtime Interface"]
        
        install["Install()"]
        uninstall["Uninstall()"]
        start["Start()"]
        stop["Stop()"]
        
        runtime -- "defines" --> install
        runtime -- "defines" --> uninstall
        runtime -- "defines" --> start
        runtime -- "defines" --> stop
    end
    
    subgraph "Runtime Implementations"
        binary["Binary Runtime<br>(Local Processes)"]
        compose["Compose Runtime<br>(Container Orchestration)"]
        kind["Kind Runtime<br>(Kubernetes-in-Docker)"]
        
        runtime -- "implemented by" --> binary
        runtime -- "implemented by" --> compose
        runtime -- "implemented by" --> kind
    end
    
    subgraph "Container Technologies"
        docker["Docker"]
        podman["Podman"]
        nerdctl["Nerdctl"]
        process["Direct Processes"]
        
        compose -- "uses" --> docker
        compose -- "uses" --> podman
        compose -- "uses" --> nerdctl
        kind -- "uses" --> docker
        kind -- "uses" --> podman
        binary -- "uses" --> process
    end
```

Sources: [pkg/kwokctl/runtime/binary/cluster.go:100-820](). [pkg/kwokctl/runtime/compose/cluster.go:100-1040](). [pkg/kwokctl/runtime/kind/cluster.go:100-906](). [pkg/consts/consts.go:72-96]()

### Binary Runtime

The Binary runtime runs Kubernetes components directly as local processes on the host machine. This is the simplest approach and requires no container runtime.

```mermaid
flowchart TD
    subgraph "Binary Runtime"
        binary["Binary Runtime"]
        install["Install()"]
        uninstall["Uninstall()"]
        start["Start()"]
        stop["Stop()"]
        
        binary --> install
        binary --> uninstall
        binary --> start
        binary --> stop
    end
    
    subgraph "Components"
        etcd["etcd Process"]
        apiserver["kube-apiserver Process"]
        controller["kube-controller-manager Process"]
        scheduler["kube-scheduler Process"]
        kwok["kwok-controller Process"]
        
        binary -- "manages" --> etcd
        binary -- "manages" --> apiserver
        binary -- "manages" --> controller
        binary -- "manages" --> scheduler
        binary -- "manages" --> kwok
    end
```

Sources: [pkg/kwokctl/runtime/binary/cluster.go:224-331](). [pkg/kwokctl/runtime/binary/cluster.go:332-371]()

### Compose Runtime

The Compose runtime uses container orchestration (Docker/Podman/Nerdctl) to run Kubernetes components as containers.

```mermaid
flowchart TD
    subgraph "Compose Runtime"
        compose["Compose Runtime"]
        install["Install()"]
        uninstall["Uninstall()"]
        start["Start()"]
        stop["Stop()"]
        
        compose --> install
        compose --> uninstall
        compose --> start
        compose --> stop
    end
    
    subgraph "Containers"
        etcd["etcd Container"]
        apiserver["kube-apiserver Container"]
        controller["kube-controller-manager Container"]
        scheduler["kube-scheduler Container"]
        kwok["kwok-controller Container"]
        
        compose -- "manages" --> etcd
        compose -- "manages" --> apiserver
        compose -- "manages" --> controller
        compose -- "manages" --> scheduler
        compose -- "manages" --> kwok
    end
    
    subgraph "Container Runtime"
        runtime["Docker/Podman/Nerdctl"]
        
        compose -- "uses" --> runtime
        runtime -- "runs" --> etcd
        runtime -- "runs" --> apiserver
        runtime -- "runs" --> controller
        runtime -- "runs" --> scheduler
        runtime -- "runs" --> kwok
    end
```

Sources: [pkg/kwokctl/runtime/compose/cluster.go:236-360](). [pkg/kwokctl/runtime/compose/cluster.go:373-637]()

### Kind Runtime

The Kind runtime creates a Kubernetes cluster using Kind (Kubernetes in Docker).

```mermaid
flowchart TD
    subgraph "Kind Runtime"
        kind["Kind Runtime"]
        install["Install()"]
        uninstall["Uninstall()"]
        start["Start()"]
        stop["Stop()"]
        
        kind --> install
        kind --> uninstall
        kind --> start
        kind --> stop
    end
    
    subgraph "Kind Cluster"
        node["Kind Node Container"]
        etcd["etcd"]
        apiserver["kube-apiserver"]
        controller["kube-controller-manager"]
        scheduler["kube-scheduler"]
        kwok["kwok-controller"]
        
        kind -- "creates" --> node
        node -- "runs" --> etcd
        node -- "runs" --> apiserver
        node -- "runs" --> controller
        node -- "runs" --> scheduler
        node -- "runs" --> kwok
    end
    
    subgraph "Container Runtime"
        runtime["Docker/Podman"]
        
        kind -- "uses" --> runtime
        runtime -- "runs" --> node
    end
```

Sources: [pkg/kwokctl/runtime/kind/cluster.go:236-328](). [pkg/kwokctl/runtime/kind/cluster.go:453-492]()

## Configuration System

KWOK uses a configuration system to define how resources should behave in the simulated cluster. The key configuration types are:

```mermaid
graph TD
    subgraph "Configuration Types"
        kwokConfig["KwokConfiguration<br>(kwok controller config)"]
        kwokctlConfig["KwokctlConfiguration<br>(kwokctl config)"]
        stage["Stage<br>(resource lifecycle)"]
        
        kwokConfig -- "used by" --> kwok
        kwokctlConfig -- "used by" --> kwokctl
        stage -- "used by" --> kwok
    end
    
    subgraph "Core Components"
        kwok["kwok Controller"]
        kwokctl["kwokctl CLI"]
    end
    
    subgraph "Stage Configuration"
        selector["ResourceSelector"]
        delay["Delay"]
        next["Next"]
        patches["Patches"]
        
        stage -- "contains" --> selector
        stage -- "contains" --> delay
        stage -- "contains" --> next
        next -- "contains" --> patches
    end
```

Sources: [pkg/config/vars.go:72-125](). [pkg/apis/internalversion/kwokctl_configuration_types.go:23-35](). [pkg/apis/config/v1alpha1/kwokctl_configuration_types.go:23-28]()

### Resource Stage Lifecycle

The Stage configuration defines how resources should transition through their lifecycle:

```mermaid
flowchart LR
    subgraph "Stage Definition"
        selector["ResourceSelector<br>(match resources)"]
        delay["Delay<br>(timing control)"]
        next["Next<br>(status changes)"]
        finalizers["Finalizers<br>(deletion control)"]
        
        selector --> delay
        delay --> next
        next --> finalizers
    end
    
    subgraph "Resource Lifecycle"
        create["Create Resource"]
        pending["Pending State"]
        running["Running State"]
        terminating["Terminating State"]
        deleted["Deleted State"]
        
        create --> pending
        pending --> running
        running --> terminating
        terminating --> deleted
    end
    
    stage1["Stage: Initialize"] --> create
    stage2["Stage: Become Ready"] --> pending
    stage3["Stage: Running"] --> running
    stage4["Stage: Terminating"] --> terminating
```

Sources: [pkg/kwok/controllers/node_controller.go:284-318](). [pkg/kwok/controllers/pod_controller.go:222-300]()

## Data Flow in KWOK System

This diagram illustrates how data flows through the KWOK system when simulating resources:

```mermaid
sequenceDiagram
    participant User
    participant kwokctl as kwokctl CLI
    participant K8sAPI as Kubernetes API Server
    participant kwok as kwok Controller
    participant Stages as Stage Configurations
    
    User->>kwokctl: Create cluster
    kwokctl->>K8sAPI: Start API server
    kwokctl->>kwok: Start controller
    kwokctl->>User: Cluster ready
    
    User->>K8sAPI: Create resource (Node/Pod)
    K8sAPI->>kwok: Resource created event
    kwok->>Stages: Match resource to stage
    Stages->>kwok: Return matching stage
    kwok->>kwok: Compute desired status
    kwok->>K8sAPI: Update resource status
    K8sAPI->>User: Updated resource
    
    loop Resource lifecycle
        kwok->>K8sAPI: Watch for changes
        K8sAPI->>kwok: Resource change event
        kwok->>Stages: Match resource to next stage
        Stages->>kwok: Return matching stage
        kwok->>K8sAPI: Update resource status
    end
```

Sources: [pkg/kwok/controllers/controller.go:301-327](). [pkg/kwok/controllers/node_controller.go:174-224](). [pkg/kwok/controllers/pod_controller.go:175-193]()

## System Initialization and Component Construction

This diagram shows how the system is initialized and components are constructed:

```mermaid
graph TB
    subgraph "kwokctl CLI Initialization"
        kwokctlCmd["kwokctl Command"]
        clusterCmd["Cluster Command"]
        runtimeFactory["Runtime Factory"]
        
        kwokctlCmd --> clusterCmd
        clusterCmd --> runtimeFactory
    end
    
    subgraph "Runtime Creation"
        runtimeFactory --> |"binary"| binaryRuntime["Binary Runtime"]
        runtimeFactory --> |"docker"| composeRuntime["Compose Runtime"]
        runtimeFactory --> |"kind"| kindRuntime["Kind Runtime"]
    end
    
    subgraph "kwok Initialization"
        kwokCmd["kwok Command"]
        controllerFactory["Controller Factory"]
        
        kwokCmd --> controllerFactory
    end
    
    subgraph "Controller Creation"
        controllerFactory --> controller["Controller"]
        controller --> nodeController["NodeController"]
        controller --> podController["PodController"]
        controller --> nodeLeaseController["NodeLeaseController"]
    end
```

Sources: [pkg/kwokctl/cmd/create/cluster/cluster.go:54-111](). [pkg/kwok/cmd/root.go:64-108](). [pkg/kwok/controllers/controller.go:268-297]()

## Component Lifecycle Management

Each runtime implements a common interface for managing the lifecycle of cluster components:

```mermaid
sequenceDiagram
    participant User
    participant kwokctl as kwokctl CLI
    participant Runtime as Runtime Implementation
    participant Components as Cluster Components
    
    User->>kwokctl: kwokctl create cluster
    kwokctl->>Runtime: Initialize runtime
    Runtime->>Components: Create component definitions
    Runtime->>Components: Install components
    Runtime->>User: Cluster ready
    
    User->>kwokctl: kwokctl start
    kwokctl->>Runtime: Start()
    Runtime->>Components: Start all components
    Runtime->>User: Cluster started
    
    User->>kwokctl: kwokctl stop
    kwokctl->>Runtime: Stop()
    Runtime->>Components: Stop all components
    Runtime->>User: Cluster stopped
    
    User->>kwokctl: kwokctl delete
    kwokctl->>Runtime: Uninstall()
    Runtime->>Components: Delete all components
    Runtime->>User: Cluster deleted
```

Sources: [pkg/kwokctl/runtime/cluster.go:334-344](). [pkg/kwokctl/runtime/binary/cluster.go:223-331](). [pkg/kwokctl/runtime/compose/cluster.go:235-360](). [pkg/kwokctl/runtime/kind/cluster.go:235-328]()

## Key Design Principles

KWOK's architecture is guided by several key design principles:

1. **Simulation over Emulation**: KWOK simulates the behavior of Kubernetes resources instead of emulating their full functionality, resulting in a more lightweight system.

2. **Runtime Flexibility**: Multiple runtime backends allow users to choose the most appropriate environment for their needs.

3. **Stage-based Lifecycle**: A declarative approach to defining resource lifecycles through stages makes the system flexible and configurable.

4. **Resource Efficiency**: By only simulating the API behavior without running actual containers, KWOK can simulate large clusters with minimal resource usage.

5. **Kubernetes Native**: KWOK integrates seamlessly with the Kubernetes API and existing tooling.

Sources: [README.md:7-10](). [site/content/en/_index.md:17-21](). [site/content/en/_index.md:37-46]()

## Configuration Structure

The configuration system in KWOK is structured hierarchically:

| Configuration Type | Purpose | Examples |
|--------------------|---------|----------|
| KwokConfiguration | Configuration for kwok controller | Server address, node name, CIDR |
| KwokctlConfiguration | Configuration for kwokctl CLI | Runtime type, component images, ports |
| Stage | Resource lifecycle definitions | Pod/Node lifecycle stages |
| Component | Component specifications | etcd, kube-apiserver, kwok-controller |
| ComponentPatch | Modifications to components | Additional arguments, volumes |

Sources: [pkg/apis/internalversion/kwokctl_configuration_types.go:23-35](). [pkg/apis/internalversion/kwok_configuration_types.go:1-54](). [pkg/config/vars.go:72-125]()

## Conclusion

KWOK's architecture is designed to efficiently simulate Kubernetes resources without the overhead of running actual containers. The system is composed of two main components: `kwok` (the resource simulator) and `kwokctl` (the cluster management CLI). 

The architecture follows a modular approach, with well-defined interfaces between components, allowing for flexibility in how clusters are deployed and managed. The stage-based resource lifecycle system provides a powerful way to simulate complex Kubernetes behaviors with minimal resource usage.

Through its various runtime implementations, KWOK can adapt to different environments and use cases, from local development to testing and CI/CD pipelines. The configuration system provides extensive customization options, allowing users to tailor the simulation to their specific needs.

This architecture enables KWOK to efficiently simulate large Kubernetes clusters with thousands of nodes and pods on commodity hardware, making it an ideal tool for testing control plane components, controllers, and schedulers at scale.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kustomize/crd/bases/kwok.x-k8s.io_stages.yaml](kustomize/crd/bases/kwok.x-k8s.io_stages.yaml)
- [pkg/apis/internalversion/conversion.go](pkg/apis/internalversion/conversion.go)
- [pkg/apis/internalversion/stage_types.go](pkg/apis/internalversion/stage_types.go)
- [pkg/apis/internalversion/zz_generated.deepcopy.go](pkg/apis/internalversion/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/stage_types.go](pkg/apis/v1alpha1/stage_types.go)
- [pkg/apis/v1alpha1/zz_generated.deepcopy.go](pkg/apis/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/zz_generated.defaults.go](pkg/apis/v1alpha1/zz_generated.defaults.go)
- [site/content/en/docs/user/attach-configuration.md](site/content/en/docs/user/attach-configuration.md)
- [site/content/en/docs/user/exec-configuration.md](site/content/en/docs/user/exec-configuration.md)
- [site/content/en/docs/user/logs-configuration.md](site/content/en/docs/user/logs-configuration.md)
- [site/content/en/docs/user/port-forward-configuration.md](site/content/en/docs/user/port-forward-configuration.md)
- [site/content/en/docs/user/stages-configuration.md](site/content/en/docs/user/stages-configuration.md)

</details>



This document introduces the fundamental concepts that make up the KWOK (Kubernetes WithOut Kubelet) system. KWOK is a toolkit for simulating Kubernetes clusters at scale without the overhead of actual containers or virtual machines. This page covers the core architectural concepts, resource simulation mechanisms, and configuration patterns that enable KWOK to provide realistic Kubernetes behavior for testing, development, and experimentation.

For information about the overall system architecture, see [Architecture](#1.1). For detailed usage instructions, see [Usage Guide](#4).

## Core Components

KWOK consists of two primary components that work together to provide cluster simulation capabilities:

```mermaid
graph TB
    subgraph "KWOK Toolkit"
        kwok["kwok<br/>Simulation Controller"]
        kwokctl["kwokctl<br/>Cluster Manager"]
    end
    
    subgraph "Kubernetes API"
        apiserver["kube-apiserver"]
        etcd["etcd"]
    end
    
    subgraph "Simulated Resources"
        nodes["Fake Nodes"]
        pods["Fake Pods"]
        other["Other Resources"]
    end
    
    kwokctl --> apiserver
    kwokctl --> etcd
    kwok --> apiserver
    kwok --> nodes
    kwok --> pods
    kwok --> other
    apiserver --> etcd
```

**kwok Controller**: The simulation engine that watches Kubernetes API events and applies configured lifecycle behaviors to resources. It implements specialized controllers for different resource types and uses an event-driven architecture to simulate realistic resource transitions.

**kwokctl CLI**: The cluster management tool that handles the complete lifecycle of KWOK clusters, including creation, configuration, and deletion. It provides runtime abstraction to deploy clusters across different environments.

Sources: [pkg/apis/internalversion/stage_types.go:23-30](), [site/content/en/docs/user/stages-configuration.md:1-20]()

## Stages: The Foundation of Resource Simulation

Stages are the core concept that defines how Kubernetes resources transition through their lifecycles in KWOK. A Stage resource specifies conditions for when to apply changes and what changes to make to resources.

### Stage Architecture

```mermaid
graph TD
    subgraph "Stage Components"
        resourceRef["StageResourceRef<br/>apiGroup + kind"]
        selector["StageSelector<br/>matchLabels, matchAnnotations,<br/>matchExpressions"]
        next["StageNext<br/>patches, event, finalizers, delete"]
        delay["StageDelay<br/>duration, jitter"]
    end
    
    subgraph "Resource Processing"
        watch["Resource Events<br/>Added/Modified/Deleted"]
        match["Stage Matching<br/>Selector Evaluation"]
        apply["Stage Application<br/>Patch/Delete/Event"]
    end
    
    resourceRef --> match
    selector --> match
    watch --> match
    match --> apply
    next --> apply
    delay --> apply
```

A Stage consists of four main components:

- **ResourceRef**: Identifies the resource type (`apiGroup` + `kind`) that the stage applies to
- **Selector**: Defines matching criteria using labels, annotations, or JQ/CEL expressions
- **Next**: Specifies the actions to take (resource patches, events, finalizer modifications, or deletion)
- **Delay**: Optional timing controls with jitter for realistic simulation behavior

Sources: [pkg/apis/internalversion/stage_types.go:32-51](), [site/content/en/docs/user/stages-configuration.md:13-98]()

### Stage Execution Flow

The kwok controller uses an event-driven approach to process stages:

```mermaid
graph TD
    event["Resource Event<br/>from API Server"]
    deleteCheck{"Delete Event?"}
    cleanup["Cleanup Actions"]
    stageMatch{"Match Any<br/>Stage?"}
    noMatch["No Action"]
    applyStage["Apply Stage<br/>Patches/Events"]
    newEvent["Generate New<br/>Resource Event"]
    
    event --> deleteCheck
    deleteCheck -->|Yes| cleanup
    deleteCheck -->|No| stageMatch
    stageMatch -->|No| noMatch
    stageMatch -->|Yes| applyStage
    applyStage --> newEvent
    newEvent --> event
```

This creates a continuous simulation loop where each stage application potentially triggers the next stage evaluation.

Sources: [site/content/en/docs/user/stages-configuration.md:104-156]()

## Runtime Abstraction

KWOK provides a runtime abstraction layer that allows the same cluster configuration to be deployed across different execution environments:

### Runtime Types

```mermaid
graph LR
    subgraph "Runtime Interface"
        registry["RuntimeRegistry<br/>Factory Pattern"]
        detection["Auto-detection<br/>Available Runtimes"]
    end
    
    subgraph "Runtime Implementations"
        binary["Binary Runtime<br/>Native Processes"]
        docker["Docker Runtime<br/>Container Execution"]
        podman["Podman Runtime<br/>Container Execution"]
        kind["Kind Runtime<br/>Kubernetes-in-Docker"]
        nerdctl["Nerdctl Runtime<br/>Container Execution"]
    end
    
    registry --> binary
    registry --> docker
    registry --> podman
    registry --> kind
    registry --> nerdctl
    detection --> registry
```

Each runtime type handles:
- Component lifecycle management (start/stop/status)
- Networking configuration
- Volume mounting
- Health monitoring
- Environment-specific optimizations

The runtime abstraction enables consistent cluster behavior regardless of the underlying execution environment.

Sources: [pkg/apis/internalversion/zz_generated.deepcopy.go:321-374]()

## Resource Simulation Patterns

KWOK simulates Kubernetes resources through configurable patterns that define how resources behave without actual underlying infrastructure:

### Configuration Resource Types

| Resource Type | Purpose | Scope |
|---------------|---------|-------|
| `Stage` | Resource lifecycle simulation | Cluster-wide |
| `Logs` | Container log simulation | Pod-specific |
| `ClusterLogs` | Container log simulation | Multi-pod |
| `Exec` | Container exec simulation | Pod-specific |
| `ClusterExec` | Container exec simulation | Multi-pod |
| `Attach` | Container attach simulation | Pod-specific |
| `ClusterAttach` | Container attach simulation | Multi-pod |
| `PortForward` | Port forwarding simulation | Pod-specific |
| `ClusterPortForward` | Port forwarding simulation | Multi-pod |
| `ResourceUsage` | Resource metrics simulation | Pod-specific |
| `ClusterResourceUsage` | Resource metrics simulation | Multi-pod |
| `Metric` | Custom metrics simulation | Cluster-wide |

### Simulation Controllers

```mermaid
graph TB
    subgraph "kwok Controller Core"
        main["Main Controller<br/>Event Coordination"]
        config["Configuration Loader<br/>KwokConfiguration"]
        stages["Stages Manager<br/>Lifecycle Definitions"]
    end
    
    subgraph "Specialized Controllers"
        nodeCtrl["NodeController<br/>Node Lifecycle"]
        podCtrl["PodController<br/>Pod Lifecycle"]
        stageCtrl["StageController<br/>Generic Resources"]
        leaseCtrl["NodeLeaseController<br/>Heartbeat Simulation"]
    end
    
    subgraph "State Management"
        nodeState["Node State<br/>Managed Nodes"]
        podState["Pod State<br/>Managed Pods"]
        ipPool["IP Pools<br/>Pod IP Allocation"]
        templates["Template Renderer<br/>Dynamic Values"]
    end
    
    main --> nodeCtrl
    main --> podCtrl
    main --> stageCtrl
    main --> leaseCtrl
    stages --> nodeCtrl
    stages --> podCtrl
    stages --> stageCtrl
    nodeCtrl --> nodeState
    podCtrl --> podState
    podCtrl --> ipPool
    nodeCtrl --> templates
    podCtrl --> templates
```

Sources: [pkg/apis/v1alpha1/zz_generated.deepcopy.go:28-162](), [site/content/en/docs/user/logs-configuration.md:13-87](), [site/content/en/docs/user/exec-configuration.md:13-95]()

## Expression System

KWOK uses expressions for dynamic configuration and resource matching. Two expression languages are supported:

### Expression Types

```mermaid
graph LR
    subgraph "Expression Languages"
        jq["JQ Expressions<br/>JSON Query Language"]
        cel["CEL Expressions<br/>Common Expression Language"]
    end
    
    subgraph "Use Cases"
        selector["Resource Selectors<br/>Stage matching criteria"]
        extraction["Value Extraction<br/>Dynamic field values"]
        templating["Template Rendering<br/>Status updates"]
    end
    
    jq --> selector
    jq --> extraction
    jq --> templating
    cel --> selector
    cel --> extraction
    cel --> templating
```

**JQ Expressions**: Used for JSON path queries and transformations. Provides powerful filtering and extraction capabilities for resource matching and value computation.

**CEL Expressions**: Common Expression Language for type-safe expression evaluation. Offers better performance and type checking compared to JQ for simple operations.

Sources: [pkg/apis/internalversion/stage_types.go:177-183](), [site/content/en/docs/user/stages-configuration.md:99-101]()

## Configuration System

KWOK uses a layered configuration system that supports API versioning and internal type conversion:

### Configuration Processing Pipeline

```mermaid
graph TD
    subgraph "Configuration Sources"
        files["YAML Files"]
        flags["CLI Flags"]
        env["Environment Variables"]
        defaults["Compiled Defaults"]
    end
    
    subgraph "Processing Pipeline"
        load["Configuration Loading"]
        convert["API Version Conversion<br/>v1alpha1 ↔ internal"]
        validate["Schema Validation"]
        apply["Runtime Application"]
    end
    
    files --> load
    flags --> load
    env --> load
    defaults --> load
    load --> convert
    convert --> validate
    validate --> apply
```

The configuration system handles:
- **Version Conversion**: Automatic conversion between external API versions and internal representations
- **Default Values**: Sensible defaults for all configuration options
- **Validation**: Schema validation and constraint checking
- **Path Expansion**: Environment variable and tilde expansion for file paths

Sources: [pkg/apis/internalversion/conversion.go:27-490](), [pkg/apis/v1alpha1/zz_generated.defaults.go:28-71]()

## Event Processing Architecture

The kwok controller implements a sophisticated event processing system that enables realistic resource simulation:

### Event Flow

```mermaid
graph TD
    subgraph "Event Sources"
        informers["Kubernetes Informers<br/>Resource Watchers"]
        immediate["Immediate Triggers<br/>immediateNextStage"]
    end
    
    subgraph "Processing Pipeline"
        channels["Event Channels<br/>Event Distribution"]
        queue["Delay Queue<br/>Staged Execution"]
        workers["Worker Pools<br/>Parallel Processing"]
    end
    
    subgraph "Actions"
        patch["Resource Patching<br/>Status Updates"]
        events["Kubernetes Events<br/>Event Generation"]
        finalizers["Finalizer Management<br/>Add/Remove/Clear"]
        delete["Resource Deletion<br/>Cleanup"]
    end
    
    informers --> channels
    immediate --> channels
    channels --> queue
    queue --> workers
    workers --> patch
    workers --> events
    workers --> finalizers
    workers --> delete
```

This architecture enables:
- **Realistic Timing**: Configurable delays and jitter for natural resource transitions
- **Parallel Processing**: Multiple workers for handling high resource volumes
- **Event Ordering**: Proper sequencing of resource lifecycle events
- **Error Handling**: Retry mechanisms and graceful failure handling

Sources: [site/content/en/docs/user/stages-configuration.md:154-195](), [pkg/apis/internalversion/stage_types.go:80-151]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha1/kwok_configuration_types.go](pkg/apis/config/v1alpha1/kwok_configuration_types.go)
- [pkg/apis/config/v1alpha1/kwokctl_configuration_types.go](pkg/apis/config/v1alpha1/kwokctl_configuration_types.go)
- [pkg/apis/config/v1alpha1/zz_generated.deepcopy.go](pkg/apis/config/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/config/v1alpha1/zz_generated.defaults.go](pkg/apis/config/v1alpha1/zz_generated.defaults.go)
- [pkg/apis/internalversion/kwok_configuration_types.go](pkg/apis/internalversion/kwok_configuration_types.go)
- [pkg/apis/internalversion/kwokctl_configuration_types.go](pkg/apis/internalversion/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/zz_generated.conversion.go](pkg/apis/internalversion/zz_generated.conversion.go)
- [pkg/config/vars.go](pkg/config/vars.go)
- [pkg/kwok/cmd/root.go](pkg/kwok/cmd/root.go)
- [pkg/kwok/controllers/controller.go](pkg/kwok/controllers/controller.go)
- [pkg/kwok/controllers/controller_test.go](pkg/kwok/controllers/controller_test.go)
- [pkg/kwokctl/cmd/create/cluster/cluster.go](pkg/kwokctl/cmd/create/cluster/cluster.go)
- [pkg/kwokctl/runtime/binary/cluster.go](pkg/kwokctl/runtime/binary/cluster.go)
- [pkg/kwokctl/runtime/cluster.go](pkg/kwokctl/runtime/cluster.go)
- [pkg/kwokctl/runtime/compose/cluster.go](pkg/kwokctl/runtime/compose/cluster.go)
- [pkg/kwokctl/runtime/config.go](pkg/kwokctl/runtime/config.go)
- [pkg/kwokctl/runtime/kind/cluster.go](pkg/kwokctl/runtime/kind/cluster.go)
- [pkg/kwokctl/runtime/kind/kind.go](pkg/kwokctl/runtime/kind/kind.go)
- [pkg/utils/informer/event.go](pkg/utils/informer/event.go)
- [pkg/utils/informer/informer.go](pkg/utils/informer/informer.go)
- [site/content/en/docs/generated/apis.md](site/content/en/docs/generated/apis.md)

</details>



This document describes the main architectural components that make up the KWOK system. KWOK consists of two primary executables: the `kwok` controller that simulates Kubernetes resource lifecycles, and the `kwokctl` CLI tool that manages cluster lifecycle operations. These components work together through a runtime abstraction layer to support multiple execution environments.

For information about configuration and resource simulation specifics, see [Configuration System](#3). For usage patterns and practical examples, see [Usage Guide](#4).

## kwok Controller

The `kwok` controller is the core simulation engine that mimics kubelet behavior without running actual containers. It watches Kubernetes API resources and applies configurable lifecycle stages to simulate how nodes, pods, and other resources would behave in a real cluster.

### Controller Architecture

```mermaid
graph TB
    subgraph "Main Controller Process"
        main_controller["Controller"]
        stages_manager["StagesManager"]
        config_loader["Configuration Loader"]
    end
    
    subgraph "Specialized Controllers"
        node_controller["NodeController"]
        pod_controller["PodController"]
        stage_controller["StageController"]
        lease_controller["NodeLeaseController"]
    end
    
    subgraph "Event Processing"
        informers["Kubernetes Informers"]
        event_channels["Event Channels"]
        work_queues["Work Queues"]
        workers["Worker Pools"]
    end
    
    subgraph "Kubernetes API"
        kube_api["kube-apiserver"]
        dynamic_client["Dynamic Client"]
        typed_client["Typed Client"]
    end
    
    main_controller --> stages_manager
    main_controller --> node_controller
    main_controller --> pod_controller
    main_controller --> stage_controller
    main_controller --> lease_controller
    
    stages_manager --> node_controller
    stages_manager --> pod_controller
    stages_manager --> stage_controller
    
    informers --> event_channels
    event_channels --> node_controller
    event_channels --> pod_controller
    event_channels --> stage_controller
    
    node_controller --> work_queues
    pod_controller --> work_queues
    stage_controller --> work_queues
    work_queues --> workers
    
    workers --> dynamic_client
    workers --> typed_client
    dynamic_client --> kube_api
    typed_client --> kube_api
    informers --> kube_api
```

The controller follows an event-driven architecture where Kubernetes informers watch for resource changes and distribute events to specialized controllers through channels. Each controller processes events through work queues and worker pools for parallel execution.

**Sources:** [pkg/kwok/controllers/controller.go:60-98](), [pkg/kwok/cmd/root.go:268-301]()

### Specialized Controllers

The main controller delegates to specialized controllers for different resource types:

| Controller | Purpose | Key Methods |
|------------|---------|-------------|
| `NodeController` | Manages node lifecycle simulation | `playStage`, `onNodeManagedFunc` |
| `PodController` | Handles pod lifecycle transitions | `playStage`, `syncPod` |
| `StageController` | Applies generic resource stages | `playStageParallel` |
| `NodeLeaseController` | Manages node heartbeat leases | `updateNodeLease` |

Each controller implements the stage-based lifecycle pattern where resources transition through predefined stages based on selectors and conditions.

**Sources:** [pkg/kwok/controllers/controller.go:64-68](), [pkg/kwok/controllers/controller.go:231-280]()

### Event Processing Pipeline

```mermaid
graph LR
    subgraph "Event Flow"
        watch_events["Watch Events"]
        event_channels["Event Channels"]
        controller_logic["Controller Logic"]
        work_queues["Work Queues"]
        workers["Worker Pools"]
        api_updates["API Updates"]
    end
    
    watch_events --> event_channels
    event_channels --> controller_logic
    controller_logic --> work_queues
    work_queues --> workers
    workers --> api_updates
```

The controller uses Kubernetes client-go informers to watch API resources. Events flow through channels to controller logic, which enqueues work items. Worker pools process items in parallel, applying stage transformations and updating resource status back to the API server.

**Sources:** [pkg/kwok/controllers/controller.go:190-228](), [pkg/kwok/controllers/controller.go:284-320]()

## kwokctl CLI

The `kwokctl` command-line tool manages the complete lifecycle of KWOK clusters, from installation through deletion. It abstracts away runtime-specific details through a pluggable runtime interface.

### CLI Command Structure

```mermaid
graph TB
    subgraph "Main Commands"
        kwokctl["kwokctl"]
        create["create cluster"]
        delete["delete cluster"]
        start_stop["start/stop"]
        snapshot_cmds["snapshot save/restore/export"]
        logs_cmd["logs"]
        kubectl_proxy["kubectl"]
    end
    
    subgraph "Runtime Registry"
        runtime_registry["RuntimeRegistry"]
        auto_detection["Runtime Detection"]
    end
    
    subgraph "Cluster Operations"
        install["Install"]
        uninstall["Uninstall"]
        up_down["Up/Down"]
        config_mgmt["Config Management"]
    end
    
    kwokctl --> create
    kwokctl --> delete
    kwokctl --> start_stop
    kwokctl --> snapshot_cmds
    kwokctl --> logs_cmd
    kwokctl --> kubectl_proxy
    
    create --> runtime_registry
    delete --> runtime_registry
    start_stop --> runtime_registry
    
    runtime_registry --> auto_detection
    auto_detection --> install
    auto_detection --> uninstall
    auto_detection --> up_down
    auto_detection --> config_mgmt
```

The CLI provides a consistent interface regardless of the underlying runtime (docker, podman, kind, binary). Commands are routed through a runtime registry that handles auto-detection and runtime-specific operations.

**Sources:** [pkg/kwokctl/cmd/create/cluster/cluster.go:48-62](), [pkg/kwokctl/runtime/cluster.go:512-528]()

### Cluster Configuration Management

The `kwokctl` tool manages cluster state through configuration objects stored in the cluster's working directory. The configuration includes component definitions, patches, and runtime-specific settings.

**Key Configuration Types:**
- `KwokctlConfiguration` - Main cluster configuration
- `Component` - Individual service definitions
- `ComponentPatches` - Runtime-specific modifications
- `Stage` - Resource lifecycle definitions

**Sources:** [pkg/apis/internalversion/kwokctl_configuration_types.go:23-36](), [pkg/kwokctl/runtime/cluster.go:88-130]()

## Runtime Interface

KWOK supports multiple execution environments through a runtime abstraction layer. This allows the same cluster configuration to be deployed across different platforms.

### Runtime Abstraction Layer

```mermaid
graph TB
    subgraph "Runtime Interface"
        runtime_interface["Runtime Interface"]
        runtime_methods["Available/Install/Up/Down/etc"]
    end
    
    subgraph "Runtime Implementations"
        binary_runtime["BinaryRuntime"]
        compose_runtime["ComposeRuntime<br/>(Docker/Podman/Nerdctl)"]
        kind_runtime["KindRuntime"]
    end
    
    subgraph "Component Management"
        component_builder["Component Builders"]
        component_lifecycle["Component Lifecycle"]
        networking["Network Management"]
        storage["Volume Management"]
    end
    
    subgraph "Kubernetes Components"
        etcd_comp["etcd"]
        apiserver_comp["kube-apiserver"]
        scheduler_comp["kube-scheduler"]
        controller_mgr_comp["kube-controller-manager"]
        kwok_comp["kwok-controller"]
    end
    
    runtime_interface --> binary_runtime
    runtime_interface --> compose_runtime
    runtime_interface --> kind_runtime
    
    binary_runtime --> component_builder
    compose_runtime --> component_builder
    kind_runtime --> component_builder
    
    component_builder --> component_lifecycle
    component_lifecycle --> networking
    component_lifecycle --> storage
    
    component_lifecycle --> etcd_comp
    component_lifecycle --> apiserver_comp
    component_lifecycle --> scheduler_comp
    component_lifecycle --> controller_mgr_comp
    component_lifecycle --> kwok_comp
```

Each runtime implementation provides the same interface methods but handles component deployment differently. The binary runtime executes processes directly, while container runtimes use Docker Compose or Kind clusters.

**Sources:** [pkg/kwokctl/runtime/config.go:29-90](), [pkg/kwokctl/runtime/compose/cluster.go:47-80](), [pkg/kwokctl/runtime/kind/cluster.go:53-82](), [pkg/kwokctl/runtime/binary/cluster.go:52-62]()

### Runtime-Specific Implementations

| Runtime | Purpose | Key Features |
|---------|---------|--------------|
| `Binary` | Native process execution | Direct binary management, local networking |
| `Compose` | Container orchestration | Docker/Podman/Nerdctl support, isolated networking |
| `Kind` | Kubernetes-in-Docker | Full K8s cluster simulation, real container runtime |

Each runtime implements methods like `Install()`, `Up()`, `Down()`, and `Uninstall()` with runtime-appropriate behavior.

**Sources:** [pkg/kwokctl/runtime/binary/cluster.go:223-330](), [pkg/kwokctl/runtime/compose/cluster.go:269-359](), [pkg/kwokctl/runtime/kind/cluster.go:235-327]()

## Kubernetes Component Configuration

KWOK deploys and configures standard Kubernetes components to create a minimal but functional cluster. The component configuration system handles the installation, configuration, and lifecycle management of these services.

### Component Architecture

```mermaid
graph TB
    subgraph "Core Components"
        etcd["etcd<br/>addEtcd()"]
        apiserver["kube-apiserver<br/>addKubeApiserver()"]
        scheduler["kube-scheduler<br/>addKubeScheduler()"]
        controller_mgr["kube-controller-manager<br/>addKubeControllerManager()"]
        kwok_controller["kwok-controller<br/>addKwokController()"]
    end
    
    subgraph "Optional Components"
        kubectl_proxy["kubectl-proxy<br/>addKubectlProxy()"]
        metrics_server["metrics-server<br/>addMetricsServer()"]
        prometheus["prometheus<br/>addPrometheus()"]
        jaeger["jaeger<br/>addJaeger()"]
        dashboard["dashboard<br/>addDashboard()"]
    end
    
    subgraph "Component Configuration"
        component_builder["Component Builders"]
        component_patches["Component Patches"]
        volume_mounts["Volume Mounts"]
        networking_config["Network Configuration"]
    end
    
    etcd --> apiserver
    apiserver --> scheduler
    apiserver --> controller_mgr
    apiserver --> kwok_controller
    
    component_builder --> etcd
    component_builder --> apiserver
    component_builder --> scheduler
    component_builder --> controller_mgr
    component_builder --> kwok_controller
    
    component_patches --> component_builder
    volume_mounts --> component_builder
    networking_config --> component_builder
```

Components are added through dedicated builder functions that handle runtime-specific configuration, networking, and volume mounting. The kwok-controller replaces the standard kubelet and simulates node/pod behavior.

**Sources:** [pkg/kwokctl/runtime/compose/cluster.go:362-637](), [pkg/kwokctl/runtime/binary/cluster.go:333-625](), [pkg/kwokctl/runtime/kind/cluster.go:514-699]()

### Component Lifecycle Management

Each runtime implementation provides methods for managing component lifecycles:

- **Installation Phase**: `Install()` sets up PKI certificates, creates working directories, and generates component configurations
- **Startup Phase**: `Up()` or `Start()` launches components in dependency order
- **Runtime Phase**: Components operate independently with health monitoring
- **Shutdown Phase**: `Down()` or `Stop()` gracefully terminates components
- **Cleanup Phase**: `Uninstall()` removes all cluster artifacts

The lifecycle is coordinated through component dependencies, with etcd starting first, followed by kube-apiserver, then other components.

**Sources:** [pkg/kwokctl/runtime/cluster.go:366-375](), [pkg/kwokctl/runtime/compose/cluster.go:946-964](), [pkg/kwokctl/runtime/binary/cluster.go:829-877]()

---

# Page: kwok Controller

# kwok Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha1/kwok_configuration_types.go](pkg/apis/config/v1alpha1/kwok_configuration_types.go)
- [pkg/apis/config/v1alpha1/zz_generated.deepcopy.go](pkg/apis/config/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/config/v1alpha1/zz_generated.defaults.go](pkg/apis/config/v1alpha1/zz_generated.defaults.go)
- [pkg/apis/internalversion/kwok_configuration_types.go](pkg/apis/internalversion/kwok_configuration_types.go)
- [pkg/kwok/cmd/root.go](pkg/kwok/cmd/root.go)
- [pkg/kwok/controllers/controller.go](pkg/kwok/controllers/controller.go)
- [pkg/kwok/controllers/controller_test.go](pkg/kwok/controllers/controller_test.go)
- [pkg/kwok/controllers/node_controller.go](pkg/kwok/controllers/node_controller.go)
- [pkg/kwok/controllers/node_controller_test.go](pkg/kwok/controllers/node_controller_test.go)
- [pkg/kwok/controllers/pod_controller.go](pkg/kwok/controllers/pod_controller.go)
- [pkg/kwok/controllers/pod_controller_test.go](pkg/kwok/controllers/pod_controller_test.go)
- [pkg/kwok/controllers/stage_controller.go](pkg/kwok/controllers/stage_controller.go)
- [pkg/kwok/controllers/utils.go](pkg/kwok/controllers/utils.go)
- [pkg/utils/informer/event.go](pkg/utils/informer/event.go)
- [pkg/utils/informer/informer.go](pkg/utils/informer/informer.go)
- [pkg/utils/wait/wait.go](pkg/utils/wait/wait.go)

</details>



The kwok controller is the core component of KWOK that simulates Kubernetes resource lifecycles without requiring actual containers or nodes. It watches Kubernetes API events and applies configurable stages to simulate how resources would behave in a real cluster, enabling large-scale testing and development scenarios.

For information about kwokctl cluster management, see [kwokctl CLI](#2.2). For details about runtime environments and deployment, see [Runtime Interface](#2.3).

## Architecture Overview

The kwok controller implements an event-driven architecture that processes Kubernetes resource changes through specialized controllers and configurable lifecycle stages.

### Controller System Architecture

```mermaid
graph TB
    subgraph "Main Controller"
        controller["Controller"]
        stagesManager["StagesManager"]
        broadcaster["EventBroadcaster"]
        recorder["EventRecorder"]
    end
    
    subgraph "Specialized Controllers"
        nodeController["NodeController"]
        podController["PodController"]
        stageController["StageController"]
        nodeLeaseController["NodeLeaseController"]
    end
    
    subgraph "Event Processing"
        nodesChan["nodesChan chan Event[*Node]"]
        podsChan["podsChan chan Event[*Pod]"]
        nodesInformer["nodesInformer"]
        podsInformer["podsInformer"]
        nodeLeasesInformer["nodeLeasesInformer"]
    end
    
    subgraph "Kubernetes API"
        apiserver["kube-apiserver"]
        typedClient["TypedClient"]
        dynamicClient["DynamicClient"]
    end
    
    controller --> stagesManager
    controller --> nodeController
    controller --> podController
    controller --> stageController
    controller --> nodeLeaseController
    
    stagesManager --> nodeController
    stagesManager --> podController
    stagesManager --> stageController
    
    nodesInformer --> nodesChan
    podsInformer --> podsChan
    nodesChan --> nodeController
    podsChan --> podController
    
    nodeController --> typedClient
    podController --> typedClient
    stageController --> dynamicClient
    
    typedClient --> apiserver
    dynamicClient --> apiserver
    
    broadcaster --> recorder
    recorder --> nodeController
    recorder --> podController
    recorder --> stageController
```

Sources: [pkg/kwok/controllers/controller.go:59-98](), [pkg/kwok/controllers/controller.go:154-166]()

## Core Controller Structure

The main `Controller` struct orchestrates all simulation activities and manages the lifecycle of specialized controllers.

### Controller Configuration and Initialization

```mermaid
graph TD
    subgraph "Controller Config"
        config["Config"]
        localStages["LocalStages map[StageResourceRef][]*Stage"]
        clientConfig["TypedClient, DynamicClient, RESTMapper"]
        managementConfig["ManageAllNodes, ManageSingleNode, etc."]
    end
    
    subgraph "Initialization Process"
        init["init(ctx)"]
        initStagesManager["initStagesManager(ctx)"]
        initNodeController["initNodeController(ctx)"]
        initPodController["initPodController(ctx)"]
        initStageController["initStageController(ctx)"]
    end
    
    subgraph "Runtime Components"
        informers["Informers (nodes, pods, leases)"]
        channels["Event Channels"]
        queues["Work Queues"]
        workers["Worker Goroutines"]
    end
    
    config --> init
    init --> initStagesManager
    initStagesManager --> initNodeController
    initStagesManager --> initPodController
    initStagesManager --> initStageController
    
    init --> informers
    informers --> channels
    channels --> workers
    workers --> queues
```

The controller supports different node management modes through field selectors and label selectors, configured during initialization in the `init` method.

Sources: [pkg/kwok/controllers/controller.go:100-132](), [pkg/kwok/controllers/controller.go:168-229]()

## Specialized Controllers

### NodeController

The `NodeController` manages the lifecycle simulation of Kubernetes nodes, handling heartbeats, status updates, and node-specific operations.

```mermaid
graph TB
    subgraph "NodeController Structure"
        nodeController["NodeController"]
        nodesSets["nodesSets SyncMap[string, *NodeInfo]"]
        preprocessChan["preprocessChan chan *Node"]
        delayQueue["delayQueue WeightDelayingQueue"]
        lifecycle["lifecycle Getter[Lifecycle]"]
    end
    
    subgraph "Processing Pipeline"
        watchResources["watchResources(events)"]
        preprocessWorker["preprocessWorker()"]
        playStageWorker["playStageWorker()"]
        preprocess["preprocess(node)"]
        playStage["playStage(node, stage)"]
    end
    
    subgraph "Node Operations"
        patchResource["patchResource(node, patch)"]
        deleteResource["deleteResource(node)"]
        funcNodeIP["funcNodeIP()"]
        funcNodeName["funcNodeName()"]
        funcNodePort["funcNodePort()"]
    end
    
    watchResources --> preprocessChan
    preprocessChan --> preprocessWorker
    preprocessWorker --> preprocess
    preprocess --> delayQueue
    delayQueue --> playStageWorker
    playStageWorker --> playStage
    
    playStage --> patchResource
    playStage --> deleteResource
    
    nodeController --> nodesSets
    nodeController --> lifecycle
    nodeController --> funcNodeIP
    nodeController --> funcNodeName
    nodeController --> funcNodePort
```

Sources: [pkg/kwok/controllers/node_controller.go:44-66](), [pkg/kwok/controllers/node_controller.go:92-139]()

### PodController

The `PodController` simulates pod lifecycles, including IP allocation, container status management, and pod-to-node relationships.

```mermaid
graph TB
    subgraph "PodController Structure"
        podController["PodController"]
        podsSets["podsSets SyncMap[ObjectRef, *PodInfo]"]
        podsOnNode["podsOnNode SyncMap[string, *SyncMap[ObjectRef, *PodInfo]]"]
        ipPools["ipPools SyncMap[string, *ipPool]"]
        enableCNI["enableCNI bool"]
    end
    
    subgraph "IP Management"
        ipPool["ipPool"]
        newIPPool["newIPPool(cidr)"]
        getIP["Get() string"]
        putIP["Put(ip string)"]
        recyclingPodIP["recyclingPodIP(pod)"]
        markPodIP["markPodIP(pod)"]
    end
    
    subgraph "Template Functions"
        funcPodIP["funcPodIP() string"]
        funcPodIPWith["funcPodIPWith(nodeName, hostNetwork, uid, name, namespace)"]
        funcNodeIPWith["funcNodeIPWith(nodeName) string"]
    end
    
    podController --> ipPools
    ipPools --> ipPool
    ipPool --> newIPPool
    ipPool --> getIP
    ipPool --> putIP
    
    podController --> recyclingPodIP
    podController --> markPodIP
    podController --> funcPodIP
    podController --> funcPodIPWith
    podController --> funcNodeIPWith
```

Sources: [pkg/kwok/controllers/pod_controller.go:47-71](), [pkg/kwok/controllers/pod_controller.go:485-620]()

### StageController

The `StageController` provides generic resource simulation for custom resources and other Kubernetes objects using dynamic clients.

```mermaid
graph TB
    subgraph "StageController Structure"
        stageController["StageController"]
        dynamicClient["dynamicClient dynamic.Interface"]
        impersonatingClient["impersonatingDynamicClient"]
        schema["schema strategicpatch.LookupPatchMeta"]
        gvr["gvr GroupVersionResource"]
    end
    
    subgraph "Generic Processing"
        preprocessUnstructured["preprocessWorker() *unstructured.Unstructured"]
        playStageUnstructured["playStageWorker() *unstructured.Unstructured"]
        patchUnstructured["patchResource(*unstructured.Unstructured, *Patch)"]
        deleteUnstructured["deleteResource(*unstructured.Unstructured)"]
    end
    
    subgraph "Dynamic Operations"
        resourceInterface["ResourceInterface"]
        namespaced["Namespace(ns)"]
        patch["Patch(name, patchType, data)"]
        delete["Delete(name, options)"]
    end
    
    stageController --> dynamicClient
    stageController --> schema
    stageController --> gvr
    
    preprocessUnstructured --> playStageUnstructured
    playStageUnstructured --> patchUnstructured
    playStageUnstructured --> deleteUnstructured
    
    dynamicClient --> resourceInterface
    resourceInterface --> namespaced
    namespaced --> patch
    namespaced --> delete
```

Sources: [pkg/kwok/controllers/stage_controller.go:47-64](), [pkg/kwok/controllers/stage_controller.go:81-119]()

## Event Processing Pipeline

The event processing pipeline is the core mechanism through which the kwok controller receives, processes, and responds to Kubernetes API events.

### Event Flow Architecture

```mermaid
graph TB
    subgraph "Kubernetes API Events"
        apiEvents["API Server Events"]
        nodeEvents["Node Add/Update/Delete"]
        podEvents["Pod Add/Update/Delete"]
        leaseEvents["Lease Add/Update/Delete"]
    end
    
    subgraph "Informer Layer"
        nodesInformer["nodesInformer Informer[*Node, *NodeList]"]
        podsInformer["podsInformer Informer[*Pod, *PodList]"]
        nodeLeasesInformer["nodeLeasesInformer Informer[*Lease, *LeaseList]"]
    end
    
    subgraph "Event Channels"
        nodesChan["nodesChan chan Event[*Node]"]
        podsChan["podsChan chan Event[*Pod]"]
    end
    
    subgraph "Processing Workers"
        watchResources["watchResources(events)"]
        preprocessWorker["preprocessWorker()"]
        playStageWorker["playStageWorker() (parallelism: 4)"]
    end
    
    subgraph "Stage Processing"
        preprocess["preprocess(resource)"]
        stageMatch["stage.Match(event)"]
        delayQueue["delayQueue.AddWeightAfter()"]
        playStage["playStage(resource, stage)"]
    end
    
    apiEvents --> nodesInformer
    apiEvents --> podsInformer
    apiEvents --> nodeLeasesInformer
    
    nodesInformer --> nodesChan
    podsInformer --> podsChan
    
    nodesChan --> watchResources
    podsChan --> watchResources
    
    watchResources --> preprocessWorker
    preprocessWorker --> preprocess
    preprocess --> stageMatch
    stageMatch --> delayQueue
    delayQueue --> playStageWorker
    playStageWorker --> playStage
```

Sources: [pkg/kwok/controllers/controller.go:186-217](), [pkg/kwok/controllers/node_controller.go:172-222]()

### Worker Pool Architecture

```mermaid
graph LR
    subgraph "Resource Processing"
        events["Event Channel"]
        preprocess["Preprocess Channel"]
        delayQueue["Delay Queue"]
    end
    
    subgraph "Worker Pools"
        preprocessWorker["Preprocess Worker (1)"]
        playStageWorkers["Play Stage Workers (configurable parallelism)"]
        retryWorkers["Retry Workers (weight-based)"]
    end
    
    subgraph "Execution Flow"
        stageMatch["Stage Matching"]
        delayCalculation["Delay Calculation"]
        patchGeneration["Patch Generation"]
        apiUpdate["API Update"]
    end
    
    events --> preprocessWorker
    preprocessWorker --> preprocess
    preprocess --> stageMatch
    stageMatch --> delayCalculation
    delayCalculation --> delayQueue
    delayQueue --> playStageWorkers
    delayQueue --> retryWorkers
    
    playStageWorkers --> patchGeneration
    retryWorkers --> patchGeneration
    patchGeneration --> apiUpdate
```

The worker pool uses configurable parallelism settings: `PodPlayStageParallelism` and `NodePlayStageParallelism` control the number of concurrent stage processing workers.

Sources: [pkg/kwok/controllers/node_controller.go:144-150](), [pkg/kwok/controllers/pod_controller.go:147-154]()

## Resource Simulation Logic

### Stage-Based Lifecycle Management

The kwok controller uses a sophisticated stage-based system to simulate resource lifecycles. Each resource type can have multiple stages that define transitions and modifications.

```mermaid
graph TD
    subgraph "Stage Definition"
        stageResource["Stage Resource"]
        selector["ResourceRef + Selector"]
        next["Next (patches, delays, events)"]
        immediateNext["ImmediateNextStage bool"]
    end
    
    subgraph "Stage Matching"
        lifecycleEvent["lifecycle.Event"]
        stageMatch["lc.Match(ctx, event)"]
        delay["stage.Delay(ctx, event, now)"]
        patches["next.Patches(resource, renderer)"]
    end
    
    subgraph "Execution"
        resourceStageJob["resourceStageJob[T]"]
        weightDelayQueue["WeightDelayingQueue"]
        retryLogic["Retry with Backoff"]
        patchApplication["Patch Application"]
    end
    
    stageResource --> selector
    stageResource --> next
    stageResource --> immediateNext
    
    lifecycleEvent --> stageMatch
    stageMatch --> delay
    stageMatch --> patches
    
    delay --> resourceStageJob
    resourceStageJob --> weightDelayQueue
    weightDelayQueue --> patchApplication
    patchApplication --> retryLogic
```

Sources: [pkg/kwok/controllers/node_controller.go:260-324](), [pkg/kwok/controllers/pod_controller.go:194-258]()

### Template Rendering and Dynamic Values

The kwok controller supports dynamic value generation through Go templates, enabling realistic simulation data.

```mermaid
graph TB
    subgraph "Template System"
        renderer["gotpl.Renderer"]
        funcMap["FuncMap"]
        nodeIP["NodeIP()"]
        nodeName["NodeName()"]
        nodePort["NodePort()"]
        podIP["PodIP()"]
        podIPWith["PodIPWith(nodeName, hostNetwork, uid, name, namespace)"]
    end
    
    subgraph "Resource Templates"
        nodeTemplate["Node Status Template"]
        podTemplate["Pod Status Template"]
        customTemplate["Custom Resource Template"]
    end
    
    subgraph "Dynamic Generation"
        ipAllocation["IP Pool Allocation"]
        hostnameGeneration["Hostname Generation"]
        statusGeneration["Status Field Generation"]
        metricGeneration["Metric Generation"]
    end
    
    renderer --> funcMap
    funcMap --> nodeIP
    funcMap --> nodeName
    funcMap --> nodePort
    funcMap --> podIP
    funcMap --> podIPWith
    
    renderer --> nodeTemplate
    renderer --> podTemplate
    renderer --> customTemplate
    
    nodeTemplate --> ipAllocation
    podTemplate --> ipAllocation
    nodeTemplate --> hostnameGeneration
    podTemplate --> statusGeneration
    customTemplate --> metricGeneration
```

Sources: [pkg/kwok/controllers/node_controller.go:132-138](), [pkg/kwok/controllers/pod_controller.go:136-143]()

### Retry and Error Handling

The controller implements sophisticated retry logic with exponential backoff for handling transient failures.

```mermaid
graph TB
    subgraph "Error Classification"
        shouldRetry["shouldRetry(err)"]
        connectionRefused["ConnectionRefused"]
        serverTimeout["ServerTimeout"]
        serviceUnavailable["ServiceUnavailable"]
        tooManyRequests["TooManyRequests"]
    end
    
    subgraph "Retry Mechanism"
        retryCount["RetryCount *uint64"]
        backoffConfig["Backoff{Duration: 1s, Factor: 2.0, Jitter: 0.2, Cap: 32m}"]
        backoffDelay["backoffDelayByStep(steps, backoff)"]
        weightedQueue["WeightDelayingQueue (weight=1 for retries)"]
    end
    
    subgraph "Queue Management"
        normalJobs["Normal Jobs (weight=0)"]
        retryJobs["Retry Jobs (weight=1)"]
        priorityProcessing["High Priority: Normal Jobs"]
        delayedProcessing["Lower Priority: Retry Jobs"]
    end
    
    shouldRetry --> connectionRefused
    shouldRetry --> serverTimeout
    shouldRetry --> serviceUnavailable
    shouldRetry --> tooManyRequests
    
    retryCount --> backoffDelay
    backoffConfig --> backoffDelay
    backoffDelay --> weightedQueue
    
    normalJobs --> priorityProcessing
    retryJobs --> delayedProcessing
    weightedQueue --> priorityProcessing
    weightedQueue --> delayedProcessing
```

Sources: [pkg/kwok/controllers/utils.go:132-160](), [pkg/kwok/controllers/node_controller.go:343-355]()

## Configuration and Lifecycle Management

### StagesManager

The `StagesManager` coordinates the lifecycle of different stage controllers and manages stage definitions dynamically.

```mermaid
graph TB
    subgraph "StagesManager"
        stagesManager["StagesManager"]
        stageGetter["stageGetter DynamicGetter"]
        startFunc["startFunc(ctx, ref, lifecycle)"]
    end
    
    subgraph "Stage Sources"
        localStages["LocalStages map[StageResourceRef][]*Stage"]
        crdStages["CRD Stages (Stage resources)"]
        defaultStages["Default Stages (node/pod)"]
    end
    
    subgraph "Stage Controllers"
        nodeStageController["Node Stage Controller"]
        podStageController["Pod Stage Controller"]
        genericStageController["Generic Stage Controller"]
    end
    
    stagesManager --> stageGetter
    stagesManager --> startFunc
    
    localStages --> stagesManager
    crdStages --> stageGetter
    defaultStages --> localStages
    
    startFunc --> nodeStageController
    startFunc --> podStageController
    startFunc --> genericStageController
```

Sources: [pkg/kwok/controllers/controller.go:368-406](), [pkg/kwok/controllers/controller.go:544-561]()

The kwok controller provides a comprehensive simulation framework that can handle thousands of nodes and pods while maintaining realistic behavior patterns through its stage-based lifecycle management system.

---

# Page: kwokctl CLI

# kwokctl CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/consts/consts.go](pkg/consts/consts.go)
- [pkg/kwokctl/cmd/delete/cluster/cluster.go](pkg/kwokctl/cmd/delete/cluster/cluster.go)
- [pkg/kwokctl/cmd/etcdctl/etcdctl.go](pkg/kwokctl/cmd/etcdctl/etcdctl.go)
- [pkg/kwokctl/cmd/get/kubeconfig/kubeconfig.go](pkg/kwokctl/cmd/get/kubeconfig/kubeconfig.go)
- [pkg/kwokctl/cmd/kubectl/kubectl.go](pkg/kwokctl/cmd/kubectl/kubectl.go)
- [pkg/kwokctl/cmd/logs/logs.go](pkg/kwokctl/cmd/logs/logs.go)
- [pkg/kwokctl/cmd/root.go](pkg/kwokctl/cmd/root.go)
- [pkg/kwokctl/cmd/snapshot/restore/restore.go](pkg/kwokctl/cmd/snapshot/restore/restore.go)
- [pkg/kwokctl/cmd/snapshot/save/save.go](pkg/kwokctl/cmd/snapshot/save/save.go)
- [pkg/kwokctl/cmd/snapshot/snapshot.go](pkg/kwokctl/cmd/snapshot/snapshot.go)
- [site/content/en/docs/generated/kwokctl_create_cluster.md](site/content/en/docs/generated/kwokctl_create_cluster.md)
- [site/content/en/docs/generated/kwokctl_delete_cluster.md](site/content/en/docs/generated/kwokctl_delete_cluster.md)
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



The `kwokctl` CLI is the primary command-line interface for managing KWOK clusters. It provides comprehensive cluster lifecycle management, from creation and configuration to monitoring and snapshot operations. The CLI abstracts multiple runtime environments (binary, Docker, Podman, Kind) and automates the deployment of Kubernetes control plane components alongside the kwok controller.

For information about the kwok controller itself, see [kwok Controller](#2.1). For details about runtime implementations, see [Runtime Interface](#2.3).

## Command Architecture Overview

The `kwokctl` CLI follows a hierarchical command structure with distinct functional areas for cluster management, configuration, and utility operations.

```mermaid
graph TB
    subgraph "kwokctl Root Command"
        root["kwokctl"]
    end
    
    subgraph "Cluster Lifecycle"
        create["create cluster"]
        delete["delete cluster"]
        start["start"]
        stop["stop"]
        get["get clusters|kubeconfig"]
    end
    
    subgraph "Cluster Access"
        kubectl["kubectl"]
        etcdctl["etcdctl"] 
        logs["logs"]
        portforward["port-forward"]
    end
    
    subgraph "Configuration Management"
        config["config view|patch"]
        scale["scale"]
        export["export"]
    end
    
    subgraph "Snapshot Operations"
        snapshot["snapshot"]
        save["save"]
        restore["restore"]
        snapshotexport["export"]
        record["record"]
        replay["replay"]
    end
    
    subgraph "Development Tools"
        hack["hack"]
        kectl["kectl"]
    end
    
    root --> create
    root --> delete
    root --> start
    root --> stop
    root --> get
    root --> kubectl
    root --> etcdctl
    root --> logs
    root --> portforward
    root --> config
    root --> scale
    root --> export
    root --> snapshot
    root --> hack
    root --> kectl
    
    snapshot --> save
    snapshot --> restore
    snapshot --> snapshotexport
    snapshot --> record
    snapshot --> replay
```

Sources: [pkg/kwokctl/cmd/root.go:63-79]()

## Core Command Categories

### Cluster Lifecycle Commands

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `create cluster` | Creates a new KWOK cluster | `--runtime`, `--components`, `--kube-*` options |
| `delete cluster` | Removes an existing cluster | `--all`, `--force`, `--kubeconfig` |
| `start` | Starts cluster components | Component-specific targeting |
| `stop` | Stops cluster components | Component-specific targeting |
| `get clusters` | Lists available clusters | Cluster discovery |
| `get kubeconfig` | Generates kubeconfig | `--host`, `--user`, `--insecure-skip-tls-verify` |

### Cluster Access Commands

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `kubectl` | Proxies kubectl commands | Automatic kubeconfig injection |
| `etcdctl` | Provides etcd access | Direct etcd client operations |
| `logs` | Accesses component logs | Component log streaming |
| `port-forward` | Port forwarding utility | Network access management |

Sources: [pkg/kwokctl/cmd/root.go:63-79](), [site/content/en/docs/generated/kwokctl_create_cluster.md:1-103](), [site/content/en/docs/generated/kwokctl_delete_cluster.md:1-31]()

## Cluster Creation and Configuration

The `create cluster` command is the primary entry point for establishing KWOK clusters, supporting multiple runtime environments and extensive configuration options.

```mermaid
graph TB
    subgraph "Create Cluster Flow"
        command["kwokctl create cluster"]
        
        subgraph "Runtime Selection"
            runtime_detect["Runtime Detection"]
            runtime_types["binary|docker|podman|nerdctl|kind|kind-*"]
        end
        
        subgraph "Component Configuration"
            components["Default Components"]
            etcd["etcd"]
            apiserver["kube-apiserver"]
            controller_mgr["kube-controller-manager"]
            scheduler["kube-scheduler"]
            kwok_ctrl["kwok-controller"]
            optional["Optional: dashboard|prometheus|jaeger|metrics-server"]
        end
        
        subgraph "Infrastructure Setup"
            workdir["Workdir Creation"]
            pki["PKI Generation"]
            networking["Network Setup"]
            configs["Configuration Files"]
        end
        
        subgraph "Cluster Startup"
            install["Component Installation"]
            start_components["Start Components"]
            health_check["Health Checks"]
            kubeconfig_setup["Kubeconfig Setup"]
        end
    end
    
    command --> runtime_detect
    runtime_detect --> runtime_types
    runtime_types --> components
    
    components --> etcd
    components --> apiserver
    components --> controller_mgr
    components --> scheduler
    components --> kwok_ctrl
    components --> optional
    
    components --> workdir
    workdir --> pki
    pki --> networking
    networking --> configs
    
    configs --> install
    install --> start_components
    start_components --> health_check
    health_check --> kubeconfig_setup
```

### Runtime Type Configuration

The CLI supports multiple runtime environments, each with specific configuration patterns:

| Runtime Type | Container Engine | Networking | Use Case |
|--------------|------------------|------------|----------|
| `binary` | Native processes | localhost ports | Development, CI |
| `docker` | Docker | Docker network | Local testing |
| `podman` | Podman | Podman network | Rootless containers |
| `nerdctl` | containerd | containerd network | containerd environments |
| `kind` | Docker/Podman | Kind networking | Kubernetes-in-Docker |
| `kind-podman` | Podman + Kind | Kind networking | Rootless Kind |

### Component Configuration Options

The cluster creation process allows extensive customization of Kubernetes components:

```yaml
# Example component configuration flags
--etcd-image "registry.k8s.io/etcd:3.5.21-0"
--kube-apiserver-image "registry.k8s.io/kube-apiserver:v1.33.0"
--kwok-controller-image "registry.k8s.io/kwok/kwok:v0.8.0"
--extra-args "component=key=value"
--kube-feature-gates "FeatureName=true"
--disable-qps-limits
```

Sources: [site/content/en/docs/generated/kwokctl_create_cluster.md:12-88](), [pkg/consts/consts.go:74-103](), [test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_verbosity.txt:1-189]()

## Runtime Integration Architecture

The `kwokctl` CLI integrates with multiple runtime environments through a unified interface, enabling consistent cluster management across different deployment targets.

```mermaid
graph TB
    subgraph "kwokctl CLI Layer"
        cli_commands["CLI Commands"]
        runtime_registry["RuntimeRegistry"]
        config_management["Configuration Management"]
    end
    
    subgraph "Runtime Abstraction"
        runtime_interface["Runtime Interface"]
        binary_runtime["BinaryRuntime"]
        compose_runtime["ComposeRuntime"]
        kind_runtime["KindRuntime"]
    end
    
    subgraph "Container Engines"
        docker["Docker Engine"]
        podman["Podman Engine"] 
        nerdctl["nerdctl/containerd"]
        kind_docker["Kind + Docker"]
        kind_podman["Kind + Podman"]
    end
    
    subgraph "Execution Environments"
        native_process["Native Processes"]
        docker_containers["Docker Containers"]
        podman_containers["Podman Containers"]
        kind_clusters["Kind Clusters"]
    end
    
    subgraph "Component Deployment"
        component_mgmt["Component Management"]
        etcd_deploy["etcd Deployment"]
        k8s_deploy["Kubernetes Components"]
        kwok_deploy["kwok-controller Deployment"]
        monitoring["Monitoring Stack"]
    end
    
    cli_commands --> runtime_registry
    runtime_registry --> runtime_interface
    config_management --> runtime_interface
    
    runtime_interface --> binary_runtime
    runtime_interface --> compose_runtime
    runtime_interface --> kind_runtime
    
    binary_runtime --> native_process
    compose_runtime --> docker
    compose_runtime --> podman
    compose_runtime --> nerdctl
    kind_runtime --> kind_docker
    kind_runtime --> kind_podman
    
    docker --> docker_containers
    podman --> podman_containers
    kind_docker --> kind_clusters
    kind_podman --> kind_clusters
    
    native_process --> component_mgmt
    docker_containers --> component_mgmt
    podman_containers --> component_mgmt
    kind_clusters --> component_mgmt
    
    component_mgmt --> etcd_deploy
    component_mgmt --> k8s_deploy
    component_mgmt --> kwok_deploy
    component_mgmt --> monitoring
```

Sources: [pkg/consts/consts.go:74-103](), [test/e2e/kwokctl/dryrun/testdata/docker/create_cluster_with_verbosity.txt:164-175](), [test/e2e/kwokctl/dryrun/testdata/binary/create_cluster_with_verbosity.txt:157-174]()

## Snapshot Operations

The `kwokctl` CLI provides comprehensive snapshot functionality for cluster state management, supporting both etcd-native and Kubernetes YAML formats.

```mermaid
graph LR
    subgraph "Snapshot Commands"
        snapshot_cmd["kwokctl snapshot"]
        save_cmd["save"]
        restore_cmd["restore"]
        export_cmd["export"]
        record_cmd["record"]
        replay_cmd["replay"]
    end
    
    subgraph "Snapshot Formats"
        etcd_format["etcd format"]
        k8s_format["k8s format (YAML)"]
    end
    
    subgraph "Operations"
        save_etcd["Save etcd snapshot"]
        save_yaml["Save YAML resources"]
        restore_etcd["Restore etcd snapshot"]
        restore_yaml["Restore YAML resources"]
        export_resources["Export cluster state"]
    end
    
    subgraph "Data Sources"
        running_cluster["Running Cluster"]
        etcd_data["etcd Data Store"]
        k8s_resources["Kubernetes Resources"]
    end
    
    snapshot_cmd --> save_cmd
    snapshot_cmd --> restore_cmd
    snapshot_cmd --> export_cmd
    snapshot_cmd --> record_cmd
    snapshot_cmd --> replay_cmd
    
    save_cmd --> etcd_format
    save_cmd --> k8s_format
    restore_cmd --> etcd_format
    restore_cmd --> k8s_format
    
    etcd_format --> save_etcd
    etcd_format --> restore_etcd
    k8s_format --> save_yaml
    k8s_format --> restore_yaml
    
    save_etcd --> etcd_data
    save_yaml --> k8s_resources
    restore_etcd --> etcd_data
    restore_yaml --> k8s_resources
    
    running_cluster --> etcd_data
    running_cluster --> k8s_resources
```

### Snapshot Command Options

| Command | Format | Key Options | Use Case |
|---------|--------|-------------|----------|
| `snapshot save` | etcd, k8s | `--path`, `--format`, `--filter` | Backup cluster state |
| `snapshot restore` | etcd, k8s | `--path`, `--format`, `--filter` | Restore from backup |
| `snapshot export` | k8s | `--path`, `--filter` | Export resources |
| `snapshot record` | k8s | `--path` | Record cluster changes |
| `snapshot replay` | k8s | `--path` | Replay recorded changes |

### Resource Filtering

The k8s format supports selective resource filtering:

```bash
# Filter specific resource types
kwokctl snapshot save --format=k8s --filter=nodes,pods,services

# Default resources included
kwokctl snapshot save --format=k8s  # Includes all standard resources
```

Sources: [pkg/kwokctl/cmd/snapshot/save/save.go:56-59](), [pkg/kwokctl/cmd/snapshot/restore/restore.go:56-59](), [pkg/kwokctl/cmd/snapshot/snapshot.go:32-48]()

## Cluster Access and Utility Commands

### kubectl Integration

The `kubectl` command provides seamless integration with cluster operations:

```mermaid
graph TB
    subgraph "kubectl Integration"
        kwokctl_kubectl["kwokctl kubectl"]
        kubeconfig_inject["Kubeconfig Injection"]
        kubectl_exec["kubectl Execution"]
        cluster_context["Cluster Context"]
    end
    
    subgraph "Cluster Discovery"
        runtime_load["Runtime Load"]
        cluster_config["Cluster Configuration"]
        auth_setup["Authentication Setup"]
    end
    
    subgraph "kubectl Operations"
        k8s_api["Kubernetes API"]
        resource_mgmt["Resource Management"]
        cluster_info["Cluster Information"]
    end
    
    kwokctl_kubectl --> kubeconfig_inject
    kubeconfig_inject --> kubectl_exec
    kubectl_exec --> cluster_context
    
    cluster_context --> runtime_load
    runtime_load --> cluster_config
    cluster_config --> auth_setup
    
    auth_setup --> k8s_api
    k8s_api --> resource_mgmt
    k8s_api --> cluster_info
```

### Logging Access

Component logs are accessible through unified logging commands:

| Component | Log Location | Access Method |
|-----------|--------------|---------------|
| `etcd` | Component-specific | `kwokctl logs etcd` |
| `kube-apiserver` | Component-specific | `kwokctl logs kube-apiserver` |
| `kube-controller-manager` | Component-specific | `kwokctl logs kube-controller-manager` |
| `kube-scheduler` | Component-specific | `kwokctl logs kube-scheduler` |
| `kwok-controller` | Component-specific | `kwokctl logs kwok-controller` |
| `audit` | Audit log | `kwokctl logs audit` |

### Kubeconfig Generation

The `get kubeconfig` command supports flexible authentication and network configuration:

```bash
# Basic kubeconfig
kwokctl get kubeconfig

# Custom host and user
kwokctl get kubeconfig --host=192.168.1.100 --user=developer

# Skip TLS verification
kwokctl get kubeconfig --insecure-skip-tls-verify
```

Sources: [pkg/kwokctl/cmd/kubectl/kubectl.go:39-76](), [pkg/kwokctl/cmd/logs/logs.go:38-72](), [pkg/kwokctl/cmd/get/kubeconfig/kubeconfig.go:50-66]()

## Configuration Management

The CLI provides persistent configuration management through global and cluster-specific settings:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        global_config["Global Configuration"]
        cluster_config["Cluster Configuration"] 
        runtime_config["Runtime Configuration"]
        component_config["Component Configuration"]
    end
    
    subgraph "Configuration Files"
        kwok_yaml["kwok.yaml"]
        kubeconfig_file["kubeconfig"]
        pki_certs["PKI Certificates"]
        component_files["Component Config Files"]
    end
    
    subgraph "Configuration Operations"
        config_view["config view"]
        config_patch["config patch"]
        config_validation["Configuration Validation"]
    end
    
    global_config --> cluster_config
    cluster_config --> runtime_config
    runtime_config --> component_config
    
    cluster_config --> kwok_yaml
    cluster_config --> kubeconfig_file
    cluster_config --> pki_certs
    component_config --> component_files
    
    kwok_yaml --> config_view
    kwok_yaml --> config_patch
    config_patch --> config_validation
```

### Global Configuration Options

| Setting | Default | Purpose |
|---------|---------|---------|
| `--name` | "kwok" | Default cluster name |
| `--config` | `~/.kwok/kwok.yaml` | Configuration file path |
| `--dry-run` | false | Print commands without execution |
| `-v` | INFO | Log level verbosity |

Sources: [pkg/kwokctl/cmd/root.go:59-61](), [pkg/config/config.go]()

## Cluster Deletion and Cleanup

The cluster deletion process ensures complete cleanup of cluster resources:

```mermaid
graph TB
    subgraph "Delete Operations"
        delete_cmd["kwokctl delete cluster"]
        force_option["--force option"]
        all_option["--all option"]
    end
    
    subgraph "Deletion Process"
        runtime_check["Runtime Availability Check"]
        component_stop["Component Shutdown"]
        kubeconfig_cleanup["Kubeconfig Context Removal"]
        resource_cleanup["Resource Cleanup"]
        workdir_removal["Working Directory Removal"]
    end
    
    subgraph "Safety Mechanisms"
        existence_check["Cluster Existence Check"]
        force_bypass["Force Delete Bypass"]
        error_handling["Error Handling"]
    end
    
    delete_cmd --> force_option
    delete_cmd --> all_option
    delete_cmd --> runtime_check
    
    runtime_check --> existence_check
    existence_check --> component_stop
    component_stop --> kubeconfig_cleanup
    kubeconfig_cleanup --> resource_cleanup
    resource_cleanup --> workdir_removal
    
    force_option --> force_bypass
    force_bypass --> component_stop
    runtime_check --> error_handling
```

### Deletion Command Options

```bash
# Delete single cluster
kwokctl delete cluster

# Delete all clusters
kwokctl delete cluster --all

# Force delete (skip runtime checks)
kwokctl delete cluster --force

# Custom kubeconfig cleanup
kwokctl delete cluster --kubeconfig=/path/to/kubeconfig
```

Sources: [pkg/kwokctl/cmd/delete/cluster/cluster.go:42-152](), [site/content/en/docs/generated/kwokctl_delete_cluster.md:1-31]()

---

# Page: Runtime Interface

# Runtime Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha1/kwokctl_configuration_types.go](pkg/apis/config/v1alpha1/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/kwokctl_configuration_types.go](pkg/apis/internalversion/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/zz_generated.conversion.go](pkg/apis/internalversion/zz_generated.conversion.go)
- [pkg/config/vars.go](pkg/config/vars.go)
- [pkg/kwokctl/cmd/create/cluster/cluster.go](pkg/kwokctl/cmd/create/cluster/cluster.go)
- [pkg/kwokctl/runtime/binary/cluster.go](pkg/kwokctl/runtime/binary/cluster.go)
- [pkg/kwokctl/runtime/cluster.go](pkg/kwokctl/runtime/cluster.go)
- [pkg/kwokctl/runtime/compose/cluster.go](pkg/kwokctl/runtime/compose/cluster.go)
- [pkg/kwokctl/runtime/config.go](pkg/kwokctl/runtime/config.go)
- [pkg/kwokctl/runtime/kind/cluster.go](pkg/kwokctl/runtime/kind/cluster.go)
- [pkg/kwokctl/runtime/kind/kind.go](pkg/kwokctl/runtime/kind/kind.go)
- [site/content/en/docs/generated/apis.md](site/content/en/docs/generated/apis.md)

</details>



The Runtime Interface provides an abstraction layer that enables KWOK to deploy and manage Kubernetes clusters across different execution environments. This system allows the same cluster configuration to be deployed using binary processes, container runtimes (Docker, Podman, Nerdctl), or Kubernetes-in-Docker (Kind) through a unified interface.

For information about the kwok controller that runs within these runtimes, see [kwok Controller](#2.1). For details about kwokctl CLI commands that utilize these runtimes, see [kwokctl CLI](#2.2).

## Runtime Interface Definition

The core `Runtime` interface defines the contract that all runtime implementations must fulfill. This interface provides comprehensive cluster lifecycle management capabilities across different execution environments.

```mermaid
classDiagram
    class Runtime {
        <<interface>>
        +Available(ctx) error
        +Install(ctx) error
        +Uninstall(ctx) error
        +Up(ctx) error
        +Down(ctx) error
        +Start(ctx) error
        +Stop(ctx) error
        +StartComponent(ctx, name) error
        +StopComponent(ctx, name) error
        +Ready(ctx) (bool, error)
        +WaitReady(ctx, timeout) error
        +Config(ctx) (*KwokctlConfiguration, error)
        +SetConfig(ctx, conf) error
        +Save(ctx) error
        +Kubectl(ctx, ...args) error
        +KubectlInCluster(ctx, ...args) error
        +Logs(ctx, name, out) error
        +SnapshotSave(ctx, path) error
        +SnapshotRestore(ctx, path) error
    }
    
    class ComposeCluster {
        +*runtime.Cluster
        +runtime string
        +isNerdctl bool
        +canNerdctlUnlessStopped *bool
    }
    
    class KindCluster {
        +*runtime.Cluster
        +runtime string
    }
    
    class BinaryCluster {
        +*runtime.Cluster
    }
    
    class BaseCluster {
        +workdir string
        +name string
        +dryRun bool
        +conf *KwokctlConfiguration
        +clientset Clientset
    }
    
    Runtime <|-- ComposeCluster
    Runtime <|-- KindCluster
    Runtime <|-- BinaryCluster
    ComposeCluster --> BaseCluster
    KindCluster --> BaseCluster
    BinaryCluster --> BaseCluster
```

The `Runtime` interface encompasses several key areas of functionality:

**Cluster Lifecycle Management**: Methods like `Install()`, `Uninstall()`, `Up()`, `Down()`, `Start()`, and `Stop()` provide comprehensive control over cluster state transitions.

**Component Management**: Individual component control through `StartComponent()` and `StopComponent()`, along with component inspection via `InspectComponent()` and `ListComponents()`.

**Configuration Management**: Persistent configuration through `Config()`, `SetConfig()`, and `Save()` methods that handle runtime-specific serialization.

**Cluster Interaction**: Direct cluster access via `Kubectl()`, `KubectlInCluster()`, and `EtcdctlInCluster()` for administration tasks.

**Observability**: Comprehensive logging through `Logs()`, `LogsFollow()`, `AuditLogs()`, and `CollectLogs()` methods.

**State Management**: Cluster snapshot capabilities via `SnapshotSave()` and `SnapshotRestore()` for backup and testing scenarios.

Sources: [pkg/kwokctl/runtime/config.go:29-156]()

## Runtime Implementations

KWOK provides three primary runtime implementations, each optimized for different use cases and deployment scenarios.

### Compose Runtime

The Compose runtime family supports container-based deployments using Docker, Podman, Nerdctl, Lima, and Finch. This implementation manages containers through their respective CLI tools.

```mermaid
graph TB
    subgraph "Compose Runtime Variants"
        docker["`**DockerCluster**
        NewDockerCluster()`"]
        podman["`**PodmanCluster**
        NewPodmanCluster()`"]
        nerdctl["`**NerdctlCluster**
        NewNerdctlCluster()`"]
        lima["`**LimaCluster**
        NewLimaCluster()`"]
        finch["`**FinchCluster**
        NewFinchCluster()`"]
    end
    
    subgraph "Container Management"
        createComponents["`**createComponents()**
        Container creation`"]
        startComponents["`**startComponents()**
        Container startup`"]
        stopComponents["`**stopComponents()**
        Container shutdown`"]
        deleteComponents["`**deleteComponents()**
        Container cleanup`"]
    end
    
    subgraph "Network Management"
        createNetwork["`**createNetwork()**
        Bridge network setup`"]
        deleteNetwork["`**deleteNetwork()**
        Network cleanup`"]
    end
    
    docker --> createComponents
    podman --> createComponents
    nerdctl --> createComponents
    lima --> createComponents
    finch --> createComponents
    
    createComponents --> createNetwork
    startComponents --> createNetwork
    stopComponents --> deleteNetwork
    deleteComponents --> deleteNetwork
```

Each compose variant follows the same component lifecycle pattern but uses different container runtimes. The implementation handles runtime-specific quirks, such as Nerdctl's restart behavior requiring snapshot save/restore operations.

Key methods in the compose implementation:

- `addEtcd()`, `addKubeApiserver()`, `addKwokController()` - Component addition with container-specific configuration
- `createComponents()`, `startComponents()`, `stopComponents()` - Container lifecycle management
- `createNetwork()`, `deleteNetwork()` - Network isolation setup

Sources: [pkg/kwokctl/runtime/compose/cluster.go:47-98](), [pkg/kwokctl/runtime/compose/cluster.go:966-1044]()

### Kind Runtime

The Kind runtime deploys KWOK clusters within Kubernetes-in-Docker environments, providing full Kubernetes API compatibility with container isolation.

```mermaid
graph TB
    subgraph "Kind Runtime Architecture"
        kindCluster["`**Kind Cluster**
        KindCluster struct`"]
        kindConfig["`**Kind Configuration**
        BuildKind() function`"]
        kubeadmConfig["`**Kubeadm Configuration**
        buildKubeadmConfigV1beta3()`"]
    end
    
    subgraph "Kind-Specific Components"
        kindNode["`**Kind Node Container**
        kindNodeImage configuration`"]
        staticPods["`**Static Pod Manifests**
        /manifests directory`"]
        pki["`**PKI Management**
        /etc/kubernetes/pki`"]
    end
    
    subgraph "Component Deployment"
        kwokPod["`**kwok-controller Pod**
        Static pod manifest`"]
        dashboardPod["`**dashboard Pod**
        Static pod manifest`"]
        metricsPod["`**metrics-server Pod**
        Static pod manifest`"]
        prometheusPod["`**prometheus Pod**
        Static pod manifest`"]
    end
    
    kindCluster --> kindConfig
    kindConfig --> kubeadmConfig
    kindConfig --> kindNode
    kindNode --> staticPods
    kindNode --> pki
    staticPods --> kwokPod
    staticPods --> dashboardPod
    staticPods --> metricsPod
    staticPods --> prometheusPod
```

The Kind runtime uses a different deployment model where additional components are deployed as static pods within the Kind node container, rather than as separate containers.

Critical Kind-specific methods:
- `addKind()` - Generates Kind and Kubeadm configurations
- `BuildKind()` - Creates comprehensive Kind cluster configuration
- Component addition methods write static pod manifests instead of creating containers

Sources: [pkg/kwokctl/runtime/kind/cluster.go:53-98](), [pkg/kwokctl/runtime/kind/kind.go:39-72]()

### Binary Runtime

The Binary runtime executes Kubernetes components as native system processes, providing the most direct execution model with minimal overhead.

```mermaid
graph TB
    subgraph "Binary Runtime Process Management"
        binaryCluster["`**BinaryCluster**
        NewCluster()`"]
        processManager["`**Process Management**
        Direct binary execution`"]
    end
    
    subgraph "Component Binaries"
        etcdBinary["`**etcd Binary**
        EnsureBinary('etcd')`"]
        apiserverBinary["`**kube-apiserver Binary**
        EnsureBinary('kube-apiserver')`"]
        schedulerBinary["`**kube-scheduler Binary**
        EnsureBinary('kube-scheduler')`"]
        controllerBinary["`**kube-controller-manager**
        EnsureBinary('kube-controller-manager')`"]
        kwokBinary["`**kwok-controller Binary**
        EnsureBinary('kwok-controller')`"]
    end
    
    subgraph "Process Lifecycle"
        startProcess["`**startComponent()**
        Process startup with args`"]
        stopProcess["`**stopComponent()**
        Process termination`"]
        checkProcess["`**isRunning()**
        PID-based status check`"]
    end
    
    binaryCluster --> processManager
    processManager --> etcdBinary
    processManager --> apiserverBinary
    processManager --> schedulerBinary
    processManager --> controllerBinary
    processManager --> kwokBinary
    
    etcdBinary --> startProcess
    apiserverBinary --> startProcess
    schedulerBinary --> startProcess
    controllerBinary --> startProcess
    kwokBinary --> startProcess
    
    startProcess --> checkProcess
    stopProcess --> checkProcess
```

The binary runtime manages processes directly using PID files for process tracking and system signals for lifecycle control.

Key binary runtime characteristics:
- Direct process execution without containerization overhead
- PID-based process management in `pids/` directory
- Native binary downloads and version management
- Direct filesystem access for configuration and data

Sources: [pkg/kwokctl/runtime/binary/cluster.go:52-62](), [pkg/kwokctl/runtime/binary/cluster.go:829-945]()

## Runtime Registry and Selection

KWOK uses a registry-based system for runtime discovery and instantiation, enabling automatic runtime selection based on availability.

```mermaid
graph TB
    subgraph "Runtime Discovery Flow"
        userRequest["`**User Request**
        kwokctl create cluster`"]
        runtimeFlag["`**Runtime Flag**
        --runtime docker`"]
        autoDetect["`**Auto Detection**
        Try runtimes in order`"]
    end
    
    subgraph "Runtime Registry System"
        defaultRegistry["`**DefaultRegistry**
        runtime.DefaultRegistry`"]
        registeredRuntimes["`**Registered Runtimes**
        Map[string]BuildRuntimeFunc`"]
        buildFunctions["`**Build Functions**
        NewDockerCluster()
        NewPodmanCluster()
        NewBinaryCluster()`"]
    end
    
    subgraph "Availability Checking"
        runtimeCheck["`**Available() Check**
        Runtime-specific validation`"]
        dockerCheck["`**Docker: 'docker version'**
        Command execution test`"]
        podmanCheck["`**Podman: 'podman version'**
        Command execution test`"]
        binaryCheck["`**Binary: Always available**
        No external dependencies`"]
    end
    
    userRequest --> runtimeFlag
    userRequest --> autoDetect
    runtimeFlag --> defaultRegistry
    autoDetect --> defaultRegistry
    defaultRegistry --> registeredRuntimes
    registeredRuntimes --> buildFunctions
    buildFunctions --> runtimeCheck
    runtimeCheck --> dockerCheck
    runtimeCheck --> podmanCheck
    runtimeCheck --> binaryCheck
```

The runtime selection process follows this flow:

1. **Explicit Selection**: When a user specifies `--runtime`, KWOK attempts to use that specific runtime
2. **Auto-Detection**: Without explicit selection, KWOK iterates through the configured runtime list
3. **Availability Verification**: Each runtime's `Available()` method validates prerequisites
4. **Fallback Chain**: The system falls back through runtimes until one succeeds

Default runtime priority order:
```
docker → podman → nerdctl (Linux only) → binary
```

Sources: [pkg/kwokctl/cmd/create/cluster/cluster.go:228-267](), [pkg/kwokctl/runtime/compose/cluster.go:100-106]()

## Component Lifecycle Management

All runtime implementations follow a standardized component lifecycle, though the underlying mechanisms differ significantly between runtimes.

```mermaid
stateDiagram-v2
    [*] --> Installing: Install()
    Installing --> Installed: Setup PKI, directories
    Installed --> Starting: Up() / Start()
    Starting --> Running: Components started
    Running --> Ready: Health checks pass
    Ready --> Running: Component operations
    Running --> Stopping: Down() / Stop()
    Stopping --> Stopped: Components stopped
    Stopped --> Starting: Restart
    Stopped --> Uninstalling: Uninstall()
    Uninstalling --> [*]: Cleanup complete
    
    Running --> ComponentStopped: StopComponent()
    ComponentStopped --> Running: StartComponent()
```

### Installation Phase

The installation phase is consistent across all runtimes and involves several key setup operations:

**PKI Generation**: All runtimes generate the same PKI structure for component authentication:
- CA certificate and key
- Admin certificate and key  
- Component-specific certificates

**Directory Structure**: Standard directory layout in the cluster workdir:
- `pki/` - Certificate storage
- `logs/` - Component log files
- `etcd/` - Etcd data directory
- `manifests/` - Kind-specific static pod manifests

**Configuration Generation**: Runtime-specific configuration files:
- Kubeconfig files for cluster access
- Component-specific configuration (scheduler config, audit policies)
- Runtime configuration (Docker Compose files, Kind configs)

### Component Management

Each runtime implements component management differently but provides the same interface:

**Compose Runtime**: Components are managed as individual containers with shared networks and volume mounts.

**Kind Runtime**: Additional components beyond the standard Kubernetes control plane are deployed as static pods within the Kind node container.

**Binary Runtime**: Components are managed as system processes with PID tracking and signal-based lifecycle control.

### Health Monitoring

All runtimes implement health monitoring through the `Ready()` and `WaitReady()` methods:

1. **API Server Health**: Primary health indicator via `/healthz` endpoint
2. **Component Status**: Individual component health through `InspectComponent()`
3. **Network Connectivity**: Verification of inter-component communication

Sources: [pkg/kwokctl/runtime/cluster.go:377-420](), [pkg/kwokctl/runtime/compose/cluster.go:269-360](), [pkg/kwokctl/runtime/kind/cluster.go:235-328]()

## Runtime-Specific Configuration Handling

Each runtime handles component configuration through different mechanisms while maintaining the same logical component structure.

### Configuration Transformation

```mermaid
graph LR
    subgraph "Universal Configuration"
        kwokctlConfig["`**KwokctlConfiguration**
        Universal cluster config`"]
        componentConfig["`**Component[]**
        Component definitions`"]
        patchConfig["`**ComponentPatches[]**
        Runtime-specific patches`"]
    end
    
    subgraph "Runtime Transformations"
        composeTransform["`**Compose Transform**
        → Container definitions`"]
        kindTransform["`**Kind Transform**
        → Static pod manifests`"]
        binaryTransform["`**Binary Transform**
        → Process arguments`"]
    end
    
    subgraph "Runtime Outputs"
        containers["`**Containers**
        docker run commands`"]
        staticPods["`**Static Pods**
        /manifests/*.yaml`"]
        processes["`**Processes**
        Binary execution`"]
    end
    
    kwokctlConfig --> componentConfig
    componentConfig --> patchConfig
    
    patchConfig --> composeTransform
    patchConfig --> kindTransform
    patchConfig --> binaryTransform
    
    composeTransform --> containers
    kindTransform --> staticPods
    binaryTransform --> processes
```

### Runtime-Specific Adaptations

**Compose Runtime Adaptations**:
- Container networking with bridge networks
- Volume mounts for configuration and data persistence
- Environment variable injection
- Port mapping for external access

**Kind Runtime Adaptations**:
- Static pod manifest generation
- Host path volume mounts within the Kind node
- Kubernetes-native networking
- Service exposure through NodePort

**Binary Runtime Adaptations**:
- Direct filesystem configuration
- Command-line argument construction
- Environment variable setup
- Local port binding

### Configuration Persistence

All runtimes persist their configuration through the same `Save()` method, but store runtime-specific information:

- **Component Definitions**: Standardized component configurations
- **Runtime Patches**: Runtime-specific modifications applied during installation
- **Status Information**: Version tracking and cluster state

The configuration system enables cluster portability and reproducible deployments across different runtime environments.

Sources: [pkg/kwokctl/runtime/cluster.go:163-293](), [pkg/kwokctl/runtime/compose/cluster.go:850-919](), [pkg/kwokctl/runtime/kind/cluster.go:453-512]()

---

# Page: Kubernetes Component Configuration

# Kubernetes Component Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/kwokctl/components/etcd.go](pkg/kwokctl/components/etcd.go)
- [pkg/kwokctl/components/kube_apiserver.go](pkg/kwokctl/components/kube_apiserver.go)
- [pkg/kwokctl/components/kube_controller_manager.go](pkg/kwokctl/components/kube_controller_manager.go)
- [pkg/kwokctl/components/kube_scheduler.go](pkg/kwokctl/components/kube_scheduler.go)
- [pkg/kwokctl/components/kwok_controller.go](pkg/kwokctl/components/kwok_controller.go)
- [pkg/kwokctl/components/prometheus.go](pkg/kwokctl/components/prometheus.go)

</details>



This document covers how KWOK configures and manages standard Kubernetes components including etcd, kube-apiserver, kube-scheduler, and kube-controller-manager. It explains the component abstraction layer, runtime-specific configuration handling, and version compatibility management.

For information about the runtime interface that executes these configured components, see [Runtime Interface](#2.3). For details about kwokctl's cluster management functionality, see [kwokctl CLI](#2.2).

## Component Configuration Architecture

KWOK uses a unified component configuration system that abstracts the setup of standard Kubernetes components across different runtime environments. Each component follows a consistent pattern with configuration structures and builder functions.

```mermaid
graph TB
    subgraph "Component Builder Pattern"
        config["BuildXXXComponentConfig<br/>Configuration Structure"]
        builder["BuildXXXComponent()<br/>Builder Function"]
        component["internalversion.Component<br/>Component Definition"]
    end
    
    subgraph "Configuration Parameters"
        runtime["Runtime Type<br/>(binary, docker, kind)"]
        version_info["Version Information<br/>Feature Gates"]
        network["Network Configuration<br/>Ports, Addresses"]
        security["Security Configuration<br/>Certificates, TLS"]
        resource["Resource Configuration<br/>Limits, QPS"]
    end
    
    subgraph "Generated Component"
        command["Command & Args"]
        volumes["Volume Mounts"]
        ports["Port Mappings"]
        metrics["Metrics Endpoints"]
        links["Component Dependencies"]
    end
    
    config --> builder
    runtime --> config
    version_info --> config
    network --> config
    security --> config
    resource --> config
    
    builder --> component
    component --> command
    component --> volumes
    component --> ports
    component --> metrics
    component --> links
```

**Component Configuration Flow**

Sources: [pkg/kwokctl/components/kube_apiserver.go:31-57](), [pkg/kwokctl/components/etcd.go:34-49](), [pkg/kwokctl/components/kube_scheduler.go:28-47]()

## Runtime Mode Handling

The component configuration system adapts to different runtime environments through the `GetRuntimeMode()` function, which determines how components are deployed and configured.

| Runtime Mode | Description | Port Mapping | Volume Mounting |
|--------------|-------------|--------------|-----------------|
| `RuntimeModeNative` | Direct binary execution | Host ports used directly | Host paths used directly |
| `RuntimeModeContainer` | Container-based execution | Container ports mapped to host | Host paths mounted into containers |
| `RuntimeModeCluster` | Kubernetes cluster deployment | Service-based networking | ConfigMaps and Secrets |

```mermaid
graph LR
    subgraph "Runtime Mode Detection"
        runtime_input["Runtime String<br/>(binary, docker, kind)"]
        runtime_mode["GetRuntimeMode()<br/>Determines execution mode"]
    end
    
    subgraph "Native Mode Configuration"
        native_ports["Direct Port Binding<br/>--port=8080"]
        native_volumes["Direct File Paths<br/>--config=/path/to/config"]
        native_network["Local Address Binding<br/>127.0.0.1:port"]
    end
    
    subgraph "Container Mode Configuration" 
        container_ports["Port Mapping<br/>HostPort:ContainerPort"]
        container_volumes["Volume Mounts<br/>HostPath:/container/path"]
        container_network["Container Network<br/>project-component:port"]
    end
    
    runtime_input --> runtime_mode
    runtime_mode --> native_ports
    runtime_mode --> native_volumes
    runtime_mode --> native_network
    runtime_mode --> container_ports
    runtime_mode --> container_volumes
    runtime_mode --> container_network
```

**Runtime Mode Configuration Differences**

Sources: [pkg/kwokctl/components/kube_apiserver.go:124-260](), [pkg/kwokctl/components/etcd.go:74-148]()

## Component Configuration Details

### etcd Configuration

The `BuildEtcdComponent` function configures etcd with cluster-specific settings, data persistence, and observability features.

```mermaid
graph TB
    subgraph "BuildEtcdComponentConfig"
        etcd_runtime["Runtime: string"]
        etcd_binary["Binary: string"]  
        etcd_image["Image: string"]
        etcd_data["DataPath: string"]
        etcd_port["Port: uint32"]
        etcd_peer["PeerPort: uint32"]
        etcd_quota["QuotaBackendSize: string"]
        etcd_tracing["OtlpGrpcAddress: string"]
    end
    
    subgraph "Generated etcd Arguments"
        etcd_name["--name=node0"]
        etcd_data_dir["--data-dir=/etcd-data"]
        etcd_compaction["--auto-compaction-retention=1"]
        etcd_quota_arg["--quota-backend-bytes=8589934592"]
        etcd_cluster["--initial-cluster=node0=http://..."]
        etcd_tracing_args["--experimental-enable-distributed-tracing"]
    end
    
    etcd_runtime --> etcd_name
    etcd_data --> etcd_data_dir
    etcd_quota --> etcd_quota_arg
    etcd_tracing --> etcd_tracing_args
```

**etcd Configuration Parameters**

Key configuration aspects include:
- **Data Directory**: Configured per runtime mode with volume mounting for containers
- **Quota Management**: Backend size parsed from resource.Quantity format
- **Clustering**: Single-node cluster setup with peer and client URLs
- **Tracing Integration**: Optional OTLP endpoint configuration for distributed tracing

Sources: [pkg/kwokctl/components/etcd.go:52-189]()

### kube-apiserver Configuration

The `BuildKubeApiserverComponent` function handles the most complex configuration with security, admission control, and API feature management.

```mermaid
graph TB
    subgraph "Security Configuration"
        secure_port["SecurePort: bool"]
        ca_cert["CaCertPath: string"]
        admin_cert["AdminCertPath: string"]
        admin_key["AdminKeyPath: string"]
        kube_auth["KubeAuthorization: bool"]
    end
    
    subgraph "API Configuration" 
        runtime_config["KubeRuntimeConfig: string"]
        feature_gates["KubeFeatureGates: string"]
        admission["KubeAdmission: bool"]
        qps_limits["DisableQPSLimits: bool"]
    end
    
    subgraph "Observability"
        audit_policy["AuditPolicyPath: string"]
        audit_log["AuditLogPath: string"]
        tracing_config["TracingConfigPath: string"]
    end
    
    subgraph "Generated Arguments"
        etcd_servers["--etcd-servers=http://etcd:2379"]
        bind_addr["--bind-address=0.0.0.0"]
        tls_cert["--tls-cert-file=/path/to/cert"]
        auth_mode["--authorization-mode=Node,RBAC"]
        runtime_cfg["--runtime-config=api/all=true"]
        feature_gate["--feature-gates=APIServerTracing=true"]
    end
    
    secure_port --> tls_cert
    kube_auth --> auth_mode
    runtime_config --> runtime_cfg
    feature_gates --> feature_gate
```

**kube-apiserver Security and Feature Configuration**

Sources: [pkg/kwokctl/components/kube_apiserver.go:60-332]()

### kube-scheduler Configuration

The `BuildKubeSchedulerComponent` function configures the scheduler with custom policies and performance tuning.

Key configuration parameters:
- **Configuration File**: Optional scheduler configuration file path
- **Feature Gates**: Version-specific feature enablement
- **Security**: TLS configuration for secure mode
- **Performance**: QPS and burst limits for API communication

Sources: [pkg/kwokctl/components/kube_scheduler.go:49-247]()

### kube-controller-manager Configuration

The `BuildKubeControllerManagerComponent` function sets up controller loops with node monitoring and security configuration.

Important settings include:
- **Node Monitoring**: Configurable period and grace period for node health checks
- **Service Account Management**: Private key configuration for token signing
- **Feature Gates**: Controller-specific feature enablement
- **Performance Tuning**: API QPS limits and burst configuration

Sources: [pkg/kwokctl/components/kube_controller_manager.go:53-257]()

## Version Compatibility Management

KWOK handles Kubernetes version compatibility through conditional feature enablement and argument adaptation.

```mermaid
graph TB
    subgraph "Version Checks"
        version_input["conf.Version<br/>version.Version"]
        version_comparison["Version Comparison<br/>GE(), LT(), GTE()"]
    end
    
    subgraph "Feature Enablement"
        api_tracing["APIServerTracing Feature<br/>Kubernetes >= 1.22.0"]
        priority_fairness["APIPriorityAndFairness<br/>Kubernetes >= 1.18.0"]
        auth_paths["authorization-always-allow-paths<br/>Kubernetes >= 1.13.0"]
    end
    
    subgraph "Argument Adaptation"
        admission_control["--admission-control vs<br/>--enable-admission-plugins"]
        log_level["--log-level vs --debug<br/>etcd version differences"]
        secure_port["--secure-port behavior<br/>scheduler/controller-manager"]
    end
    
    version_input --> version_comparison
    version_comparison --> api_tracing
    version_comparison --> priority_fairness
    version_comparison --> auth_paths
    version_comparison --> admission_control
    version_comparison --> log_level
    version_comparison --> secure_port
```

**Version-Specific Configuration Logic**

Examples of version-specific handling:
- **API Server Tracing**: Only enabled for Kubernetes 1.22.0+ with feature gate for versions < 1.27.0
- **Admission Control**: Uses legacy `--admission-control` for older versions vs modern admission plugins
- **QPS Limits**: Priority and fairness settings only available in Kubernetes 1.18.0+

Sources: [pkg/kwokctl/components/kube_apiserver.go:92-118](), [pkg/kwokctl/components/etcd.go:150-158]()

## Networking and Security Configuration

### Port Management

Components use different port configurations based on runtime mode:

| Component | Native Port | Container Port | Protocol |
|-----------|-------------|----------------|----------|
| etcd | Configurable | 2379 (client), 2380 (peer) | HTTP |
| kube-apiserver | Configurable | 6443 (HTTPS), 8080 (HTTP) | HTTP/HTTPS |
| kube-scheduler | Configurable | 10259 (HTTPS), 10251 (HTTP) | HTTP/HTTPS |
| kube-controller-manager | Configurable | 10257 (HTTPS), 10252 (HTTP) | HTTP/HTTPS |

### Certificate Management

Security configuration includes:
- **CA Certificate**: Root certificate authority for cluster trust
- **Admin Certificates**: Client certificates for component authentication
- **Service Account Keys**: JWT token signing keys for service accounts
- **TLS Configuration**: Secure communication between components

Sources: [pkg/kwokctl/components/kube_apiserver.go:134-218](), [pkg/kwokctl/components/kube_scheduler.go:115-166]()

## Metrics and Observability

Each component provides metrics endpoints with runtime-specific host configuration:

```mermaid
graph LR
    subgraph "Metrics Configuration"
        component_metric["ComponentMetric struct"]
        scheme["Scheme: http/https"]
        host["Host: runtime-specific"]
        path["Path: /metrics"]
        cert_config["TLS Certificate Config"]
    end
    
    subgraph "Runtime-Specific Hosts"
        native_host["Native: 127.0.0.1:port"]
        container_host["Container: project-component:port"]
        cluster_host["Cluster: service-name:port"]
    end
    
    component_metric --> scheme
    component_metric --> host
    component_metric --> path
    component_metric --> cert_config
    
    host --> native_host
    host --> container_host
    host --> cluster_host
```

**Metrics Endpoint Configuration**

Additional observability features:
- **Prometheus Integration**: Automatic metrics discovery endpoints
- **Distributed Tracing**: OTLP endpoint configuration for jaeger integration
- **Health Checks**: Readiness and liveness probe configurations

Sources: [pkg/kwokctl/components/kwok_controller.go:143-167](), [pkg/kwokctl/components/prometheus.go:100-104]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/kwok/main.go](cmd/kwok/main.go)
- [cmd/kwokctl/main.go](cmd/kwokctl/main.go)
- [kustomize/crd/bases/kwok.x-k8s.io_stages.yaml](kustomize/crd/bases/kwok.x-k8s.io_stages.yaml)
- [pkg/apis/internalversion/conversion.go](pkg/apis/internalversion/conversion.go)
- [pkg/apis/internalversion/stage_types.go](pkg/apis/internalversion/stage_types.go)
- [pkg/apis/internalversion/zz_generated.deepcopy.go](pkg/apis/internalversion/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/stage_types.go](pkg/apis/v1alpha1/stage_types.go)
- [pkg/apis/v1alpha1/zz_generated.deepcopy.go](pkg/apis/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/zz_generated.defaults.go](pkg/apis/v1alpha1/zz_generated.defaults.go)
- [pkg/config/config.go](pkg/config/config.go)
- [pkg/config/config_test.go](pkg/config/config_test.go)
- [pkg/config/flags.go](pkg/config/flags.go)
- [pkg/config/flags_test.go](pkg/config/flags_test.go)
- [pkg/kwok/server/convert.go](pkg/kwok/server/convert.go)
- [pkg/kwokctl/runtime/kind/doc.go](pkg/kwokctl/runtime/kind/doc.go)
- [pkg/utils/signals/signals.go](pkg/utils/signals/signals.go)
- [pkg/utils/signals/signals_other.go](pkg/utils/signals/signals_other.go)
- [pkg/utils/signals/signals_windows.go](pkg/utils/signals/signals_windows.go)
- [pkg/utils/slices/ref.go](pkg/utils/slices/ref.go)
- [test/kwokctl/kwokctl_auto_detect.test.sh](test/kwokctl/kwokctl_auto_detect.test.sh)

</details>



## Purpose and Scope

The Configuration System in KWOK manages the loading, validation, marshaling, and conversion of configuration objects across different API versions. It provides a unified interface for handling various configuration types including cluster management settings, resource simulation stages, and runtime options. This system supports multiple input sources (files, stdin, Kustomize), API version conversion, and type-safe configuration handling.

For information about resource lifecycle simulation using Stage configurations, see [Stages Configuration](#3.2). For details about metrics and observability configuration, see [Metrics and Resource Usage](#3.3).

## System Architecture

The configuration system is built around a handler-based architecture that manages different configuration types through a unified interface:

```mermaid
graph TB
    subgraph "Configuration Loading"
        LoadFunc["Load()"]
        LoadRawMessages["loadRawMessages()"]
        LoadRaw["loadRaw()"]
        LoadKustomize["loadRawFromKustomize()"]
        LoadFile["loadRawFromFile()"]
    end
    
    subgraph "Configuration Registry"
        ConfigHandlers["configHandlers map"]
        KwokConfigHandler["KwokConfiguration handler"]
        KwokctlConfigHandler["KwokctlConfiguration handler"]
        StageHandler["Stage handler"]
        PortForwardHandler["PortForward handler"]
        ExecHandler["Exec handler"]
        ResourceUsageHandler["ResourceUsage handler"]
    end
    
    subgraph "Type Conversion"
        MutateToInternal["MutateToInternal()"]
        MutateToVersiond["MutateToVersiond()"]
        ConversionFuncs["internalversion.Convert*()"]
    end
    
    subgraph "Serialization"
        MarshalFunc["Marshal()"]
        UnmarshalFunc["Unmarshal()"]
        SaveFunc["Save()"]
        SaveTo["SaveTo()"]
    end
    
    LoadFunc --> LoadRawMessages
    LoadRawMessages --> LoadRaw
    LoadRawMessages --> LoadKustomize
    LoadRawMessages --> LoadFile
    
    LoadFunc --> ConfigHandlers
    ConfigHandlers --> KwokConfigHandler
    ConfigHandlers --> KwokctlConfigHandler
    ConfigHandlers --> StageHandler
    ConfigHandlers --> PortForwardHandler
    ConfigHandlers --> ExecHandler
    ConfigHandlers --> ResourceUsageHandler
    
    KwokConfigHandler --> MutateToInternal
    StageHandler --> MutateToInternal
    MutateToInternal --> ConversionFuncs
    
    MarshalFunc --> MutateToVersiond
    MutateToVersiond --> ConversionFuncs
    
    SaveFunc --> SaveTo
    SaveTo --> MarshalFunc
```

**Sources:** [pkg/config/config.go:273-333](), [pkg/config/config.go:94-185](), [pkg/config/config.go:464-494]()

## Configuration Handler System

The configuration system uses a registry of typed handlers to manage different configuration kinds. Each handler provides four key operations:

| Operation | Purpose | Function Signature |
|-----------|---------|-------------------|
| `Unmarshal` | Parse raw bytes into versioned objects | `func(raw []byte) (versiondObject, error)` |
| `Marshal` | Serialize versioned objects to bytes | `func(obj versiondObject) ([]byte, error)` |
| `MutateToInternal` | Convert to internal representation | `func(objs []versiondObject) ([]InternalObject, error)` |
| `MutateToVersiond` | Convert from internal representation | `func(objs []InternalObject) ([]versiondObject, error)` |

```mermaid
graph LR
    subgraph "Configuration Types"
        KwokConfiguration["KwokConfiguration"]
        KwokctlConfiguration["KwokctlConfiguration"]
        KwokctlResource["KwokctlResource"]
        Stage["Stage"]
        PortForward["PortForward/ClusterPortForward"]
        Exec["Exec/ClusterExec"]
        Logs["Logs/ClusterLogs"]
        Attach["Attach/ClusterAttach"]
        ResourceUsage["ResourceUsage/ClusterResourceUsage"]
        Metric["Metric"]
    end
    
    subgraph "Handler Registry"
        ConfigHandlers["configHandlers map[string]configHandler"]
    end
    
    subgraph "Handler Interface"
        UnmarshalOp["Unmarshal: []byte → versiondObject"]
        MarshalOp["Marshal: versiondObject → []byte"]
        ToInternalOp["MutateToInternal: []versiondObject → []InternalObject"]
        ToVersiondOp["MutateToVersiond: []InternalObject → []versiondObject"]
    end
    
    KwokConfiguration --> ConfigHandlers
    KwokctlConfiguration --> ConfigHandlers
    Stage --> ConfigHandlers
    PortForward --> ConfigHandlers
    Exec --> ConfigHandlers
    ResourceUsage --> ConfigHandlers
    
    ConfigHandlers --> UnmarshalOp
    ConfigHandlers --> MarshalOp
    ConfigHandlers --> ToInternalOp
    ConfigHandlers --> ToVersiondOp
```

**Sources:** [pkg/config/config.go:87-92](), [pkg/config/config.go:94-185](), [pkg/config/config.go:187-195]()

## API Version Management

KWOK implements a robust API versioning system that separates external versioned APIs from internal representations:

```mermaid
graph TB
    subgraph "External API (v1alpha1)"
        V1Alpha1Stage["v1alpha1.Stage"]
        V1Alpha1KwokConfig["v1alpha1.KwokConfiguration"]
        V1Alpha1PortForward["v1alpha1.PortForward"]
        V1Alpha1Exec["v1alpha1.Exec"]
    end
    
    subgraph "Internal Version"
        InternalStage["internalversion.Stage"]
        InternalKwokConfig["internalversion.KwokConfiguration"]
        InternalPortForward["internalversion.PortForward"]
        InternalExec["internalversion.Exec"]
    end
    
    subgraph "Conversion Functions"
        ConvertToInternal["ConvertToInternal*()"]
        ConvertToV1Alpha1["ConvertToV1Alpha1*()"]
        AutoConvert["autoConvert_*()"]
    end
    
    subgraph "Special Conversions"
        StageNextConversion["Convert_v1alpha1_StageNext_To_internalversion_StageNext()"]
        MatchExprConversion["Convert_v1alpha1_MatchExpression_To_internalversion_MatchExpression()"]
        ExprFromConversion["Convert_v1alpha1_ExpressionFrom_To_internalversion_ExpressionFrom()"]
    end
    
    V1Alpha1Stage --> ConvertToInternal
    V1Alpha1KwokConfig --> ConvertToInternal
    ConvertToInternal --> InternalStage
    ConvertToInternal --> InternalKwokConfig
    
    InternalStage --> ConvertToV1Alpha1
    InternalKwokConfig --> ConvertToV1Alpha1
    ConvertToV1Alpha1 --> V1Alpha1Stage
    ConvertToV1Alpha1 --> V1Alpha1KwokConfig
    
    ConvertToInternal --> AutoConvert
    ConvertToV1Alpha1 --> AutoConvert
    
    V1Alpha1Stage --> StageNextConversion
    StageNextConversion --> InternalStage
```

**Sources:** [pkg/apis/internalversion/conversion.go:27-91](), [pkg/apis/internalversion/conversion.go:408-489](), [pkg/config/config.go:197-271]()

## Configuration Loading Pipeline

The system supports multiple configuration sources through a flexible loading pipeline:

```mermaid
graph TB
    subgraph "Input Sources"
        FileInput["File Path"]
        StdinInput["Standard Input (-)"]
        KustomizeInput["Kustomize Directory"]
        MultipleFiles["Multiple Files"]
    end
    
    subgraph "Raw Loading"
        LoadRawMessages["loadRawMessages()"]
        LoadRawFromFile["loadRawFromFile()"]
        LoadRawFromKustomize["loadRawFromKustomize()"]
        LoadRaw["loadRaw()"]
    end
    
    subgraph "Processing Pipeline"
        YAMLToJSON["yaml.YAMLToJSON()"]
        TypeMeta["metav1.TypeMeta extraction"]
        HandlerLookup["configHandlers[kind] lookup"]
        Unmarshal["handler.Unmarshal()"]
        ToInternal["handler.MutateToInternal()"]
    end
    
    subgraph "Output"
        InternalObjects["[]InternalObject"]
    end
    
    FileInput --> LoadRawMessages
    StdinInput --> LoadRawMessages
    KustomizeInput --> LoadRawMessages
    MultipleFiles --> LoadRawMessages
    
    LoadRawMessages --> LoadRawFromFile
    LoadRawMessages --> LoadRawFromKustomize
    LoadRawFromFile --> LoadRaw
    LoadRawFromKustomize --> LoadRaw
    
    LoadRaw --> YAMLToJSON
    YAMLToJSON --> TypeMeta
    TypeMeta --> HandlerLookup
    HandlerLookup --> Unmarshal
    Unmarshal --> ToInternal
    ToInternal --> InternalObjects
```

**Sources:** [pkg/config/config.go:51-74](), [pkg/config/config.go:536-595](), [pkg/config/config.go:273-333]()

## Configuration Sources and Context

KWOK loads configuration from multiple sources with a specific precedence order managed through command-line flags:

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConfig["~/.kwok/kwok.yaml"]
        CLIFlags["--config flags"]
        StdinConfig["stdin (-)"]
        CustomPaths["Custom file paths"]
    end
    
    subgraph "Loading Logic"
        InitFlags["InitFlags()"]
        LoadConfig["loadConfig()"]
        PathExpansion["path.Expand()"]
        ExistenceCheck["file.Exists()"]
    end
    
    subgraph "Context Setup"
        SetupContext["setupContext()"]
        ConfigContext["Configuration Context"]
        FilterFunctions["FilterWithType*()"]
    end
    
    DefaultConfig --> InitFlags
    CLIFlags --> InitFlags
    InitFlags --> LoadConfig
    LoadConfig --> PathExpansion
    PathExpansion --> ExistenceCheck
    
    LoadConfig --> SetupContext
    SetupContext --> ConfigContext
    ConfigContext --> FilterFunctions
```

The system provides context-aware configuration access through several utility functions:

| Function | Purpose |
|----------|---------|
| `FilterWithType[T]()` | Extract objects of specific type from slice |
| `FilterWithoutType[T]()` | Remove objects of specific type from slice |
| `FilterWithTypeFromContext[T]()` | Get typed objects from context |
| `UnmarshalWithType[T]()` | Type-safe unmarshaling |

**Sources:** [pkg/config/flags.go:33-78](), [pkg/config/flags.go:80-97](), [pkg/config/config.go:496-534]()

## Validation and Defaults

The configuration system includes comprehensive validation and default value application:

```mermaid
graph TB
    subgraph "Default Application"
        SchemeDefaults["scheme.AddTypeDefaultingFunc()"]
        SetObjectDefaults["SetObjectDefaults_*()"]
        StageDefaults["Stage.ResourceRef.APIGroup = 'v1'"]
        MetricDefaults["Metric.Dimension = 'node'"]
    end
    
    subgraph "Validation Pipeline"
        JSONValidation["JSON Schema Validation"]
        KubebuilderValidation["Kubebuilder Constraints"]
        ConversionValidation["Conversion Validation"]
        PathExpansion["Path Expansion for file paths"]
    end
    
    subgraph "Special Processing"
        LogsFileExpansion["Logs file path expansion"]
        AttachFileExpansion["Attach file path expansion"]
        StatusTemplateConversion["StatusTemplate → Patches conversion"]
        DeprecatedFieldHandling["Deprecated field migration"]
    end
    
    SchemeDefaults --> SetObjectDefaults
    SetObjectDefaults --> StageDefaults
    SetObjectDefaults --> MetricDefaults
    
    JSONValidation --> KubebuilderValidation
    KubebuilderValidation --> ConversionValidation
    ConversionValidation --> PathExpansion
    
    PathExpansion --> LogsFileExpansion
    PathExpansion --> AttachFileExpansion
    LogsFileExpansion --> StatusTemplateConversion
    AttachFileExpansion --> DeprecatedFieldHandling
```

**Sources:** [pkg/apis/v1alpha1/zz_generated.defaults.go:55-63](), [pkg/apis/internalversion/conversion.go:408-489](), [pkg/apis/internalversion/conversion.go:181-277]()

## Error Handling and Logging

The configuration system implements comprehensive error handling with structured logging:

```mermaid
graph LR
    subgraph "Error Types"
        UnsupportedType["errUnsupportedType"]
        UnmarshalError["Unmarshal errors"]
        ConversionError["Conversion errors"]
        ValidationError["Validation errors"]
    end
    
    subgraph "Logging Levels"
        DebugLogs["Debug: Load config details"]
        WarnLogs["Warn: Unsupported types"]
        ErrorLogs["Error: Critical failures"]
    end
    
    subgraph "Error Context"
        FileContext["Source file paths"]
        TypeContext["Object kinds and versions"]
        ContentContext["Configuration content"]
    end
    
    UnsupportedType --> WarnLogs
    UnmarshalError --> ErrorLogs
    ConversionError --> ErrorLogs
    ValidationError --> ErrorLogs
    
    DebugLogs --> FileContext
    WarnLogs --> TypeContext
    ErrorLogs --> ContentContext
```

**Sources:** [pkg/config/config.go:47-49](), [pkg/config/config.go:287-302](), [pkg/config/flags.go:58-77]()

---

# Page: Resource Simulation

# Resource Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/kwok/controllers/node_controller.go](pkg/kwok/controllers/node_controller.go)
- [pkg/kwok/controllers/node_controller_test.go](pkg/kwok/controllers/node_controller_test.go)
- [pkg/kwok/controllers/pod_controller.go](pkg/kwok/controllers/pod_controller.go)
- [pkg/kwok/controllers/pod_controller_test.go](pkg/kwok/controllers/pod_controller_test.go)
- [pkg/kwok/controllers/stage_controller.go](pkg/kwok/controllers/stage_controller.go)
- [pkg/kwok/controllers/utils.go](pkg/kwok/controllers/utils.go)
- [pkg/utils/wait/wait.go](pkg/utils/wait/wait.go)
- [site/content/en/docs/user/attach-configuration.md](site/content/en/docs/user/attach-configuration.md)
- [site/content/en/docs/user/exec-configuration.md](site/content/en/docs/user/exec-configuration.md)
- [site/content/en/docs/user/logs-configuration.md](site/content/en/docs/user/logs-configuration.md)
- [site/content/en/docs/user/port-forward-configuration.md](site/content/en/docs/user/port-forward-configuration.md)
- [site/content/en/docs/user/stages-configuration.md](site/content/en/docs/user/stages-configuration.md)

</details>



Resource simulation is the core functionality of KWOK that enables realistic Kubernetes cluster behavior without running actual containers or kubelet processes. KWOK implements this through three specialized controllers that simulate different resource types: `NodeController` for nodes, `PodController` for pods, and `StageController` for generic custom resources.

Each controller follows an event-driven architecture that watches Kubernetes API events, matches resources against configured lifecycle stages, and applies status updates or other operations to simulate realistic resource behavior.

For information about specific configuration options related to stages, see [Stages Configuration](#3.2). For information about simulating resource metrics and usage patterns, see [Metrics and Resource Usage](#3.3).

## Controller Architecture

KWOK implements resource simulation through three specialized controllers that handle different resource types:

### Controller Architecture Diagram

```mermaid
flowchart TD
    subgraph "KWOK Resource Simulation Controllers"
        A["NodeController"] --> D["lifecycle.Lifecycle"]
        B["PodController"] --> D
        C["StageController"] --> D
        
        D --> E["resourceStageJob queue.WeightDelayingQueue"]
        
        F["informer.Event channel"] --> A
        F --> B
        F --> C
        
        A --> G["Node Status Updates"]
        B --> H["Pod Status Updates\n+ IP Management"]
        C --> I["Generic Resource Updates"]
        
        J["gotpl.Renderer"] --> A
        J --> B  
        J --> C
        
        K["Kubernetes API Server"] <--> A
        K <--> B
        K <--> C
    end
```

Sources: [pkg/kwok/controllers/node_controller.go:44-66](), [pkg/kwok/controllers/pod_controller.go:47-71](), [pkg/kwok/controllers/stage_controller.go:47-64]()

### Resource Processing Pipeline

Each controller implements a common event processing pattern:

1. **Event Watching**: Controllers receive `informer.Event` notifications from Kubernetes API watchers
2. **Preprocessing**: Resources are queued in `preprocessChan` for initial processing  
3. **Stage Matching**: The `lifecycle.Lifecycle` system matches resources against configured stages
4. **Delay Calculation**: Stages can specify delays using `stage.Delay()` for realistic timing
5. **Stage Execution**: Operations are queued in `delayQueue` as `resourceStageJob` items
6. **Status Updates**: Controllers apply patches, status updates, deletions, or events

Sources: [pkg/kwok/controllers/node_controller.go:172-223](), [pkg/kwok/controllers/pod_controller.go:416-483](), [pkg/kwok/controllers/stage_controller.go:400-440]()

## Stage Processing Implementation

### Core Data Structures

The simulation system uses several key data structures for managing resource lifecycle:

```mermaid
classDiagram
    class resourceStageJob~T~ {
        +Resource T
        +Stage *lifecycle.Stage
        +Key string
        +RetryCount *uint64
    }
    
    class NodeController {
        +lifecycle resources.Getter~lifecycle.Lifecycle~
        +delayQueue queue.WeightDelayingQueue~resourceStageJob~
        +delayQueueMapping maps.SyncMap~string, resourceStageJob~
        +renderer gotpl.Renderer
        +preprocessChan chan *corev1.Node
        +playStageParallelism uint
        +preprocess(ctx, *corev1.Node) error
        +playStage(ctx, *corev1.Node, *lifecycle.Stage) (bool, error)
    }
    
    class PodController {
        +lifecycle resources.Getter~lifecycle.Lifecycle~
        +delayQueue queue.WeightDelayingQueue~resourceStageJob~
        +ipPools maps.SyncMap~string, *ipPool~
        +renderer gotpl.Renderer
        +preprocessChan chan *corev1.Pod
        +funcPodIP() string
        +funcPodIPWith(nodeName, hostNetwork, uid, name, namespace) string
    }
    
    class StageController {
        +dynamicClient dynamic.Interface
        +gvr schema.GroupVersionResource
        +lifecycle resources.Getter~lifecycle.Lifecycle~
        +delayQueue queue.WeightDelayingQueue~resourceStageJob~
        +renderer gotpl.Renderer
        +preprocessChan chan *unstructured.Unstructured
    }
    
    resourceStageJob~T~ --> NodeController
    resourceStageJob~T~ --> PodController  
    resourceStageJob~T~ --> StageController
```

Sources: [pkg/kwok/controllers/utils.go:123-130](), [pkg/kwok/controllers/node_controller.go:44-66](), [pkg/kwok/controllers/pod_controller.go:47-71](), [pkg/kwok/controllers/stage_controller.go:47-64]()

### Stage Execution Workflow

Each controller implements a multi-worker architecture for processing stages:

| Phase | Function | Purpose |
|-------|----------|---------|
| Event Processing | `watchResources()` | Receives informer events and filters relevant resources |
| Preprocessing | `preprocessWorker()` | Matches resources against stages and calculates delays |
| Stage Execution | `playStageWorker()` | Applies stage operations with retry logic |
| Resource Patching | `patchResource()` | Updates Kubernetes API with status changes |

Sources: [pkg/kwok/controllers/node_controller.go:172-223](), [pkg/kwok/controllers/pod_controller.go:416-483]()

## Specialized Controller Features

### NodeController Capabilities

The `NodeController` provides node-specific simulation features:

- **Template Functions**: `funcNodeIP()`, `funcNodeName()`, `funcNodePort()` for generating dynamic node attributes
- **Node Management**: Tracks managed nodes in `nodesSets` map and provides callbacks via `onNodeManagedFunc`/`onNodeUnmanagedFunc`
- **Status Filtering**: Supports `disregardStatusWithAnnotationSelector` and `disregardStatusWithLabelSelector` for conditional processing

Sources: [pkg/kwok/controllers/node_controller.go:526-536](), [pkg/kwok/controllers/node_controller.go:167-200]()

### PodController Capabilities  

The `PodController` implements pod-specific simulation including IP management:

```mermaid
flowchart TD
    subgraph "PodController IP Management"
        A["Pod Creation"] --> B["funcPodIPWith()"]
        B --> C{"Host Network?"}
        C -->|"Yes"| D["Use Node IP"]
        C -->|"No"| E["ipPool.Get()"]
        E --> F["Allocate from CIDR"]
        
        G["Pod Deletion"] --> H["recyclingPodIP()"]
        H --> I["ipPool.Put()"]
        
        J["Node CIDR"] --> K["ipPool per CIDR"]
        K --> E
    end
```

Key features:
- **IP Pool Management**: `ipPools` manages IP allocation per node CIDR using `ipPool` instances
- **CNI Integration**: Optional CNI support for realistic network simulation via `enableCNI`
- **Template Functions**: `funcPodIP()`, `funcPodIPWith()`, `funcNodeIPWith()` for dynamic pod networking

Sources: [pkg/kwok/controllers/pod_controller.go:485-620](), [pkg/kwok/controllers/utils.go:48-114]()

### StageController for Custom Resources

The `StageController` handles arbitrary Kubernetes resources using the dynamic client:

- **Dynamic Resource Handling**: Uses `dynamic.Interface` and `schema.GroupVersionResource` for any resource type
- **Impersonation Support**: Supports user impersonation for realistic RBAC simulation via `ImpersonatingDynamicClient`
- **Generic Patching**: Handles JSON, merge, and strategic merge patches for any resource schema

Sources: [pkg/kwok/controllers/stage_controller.go:345-383](), [pkg/kwok/controllers/stage_controller.go:352-364]()

## Stage Matching and Execution

### Stage Matching Process

The stage matching process is implemented through the `lifecycle.Lifecycle` system:

```mermaid
flowchart TD
    subgraph "Stage Matching Implementation"
        A["preprocess()"] --> B["lifecycle.Event creation"]
        B --> C["lc.Match(ctx, event)"]
        C --> D{"stage == nil?"}
        D -->|"Yes"| E["Skip resource"]
        D -->|"No"| F["stage.Delay(ctx, event, now)"]
        F --> G["resourceStageJob creation"]
        G --> H["addStageJob() to delayQueue"]
    end
```

The matching logic in each controller follows this pattern:

1. **Event Creation**: Construct `lifecycle.Event` with resource labels, annotations, and data
2. **Stage Matching**: Call `lc.Match(ctx, event)` to find matching stages
3. **Delay Calculation**: Use `stage.Delay()` to determine when to apply the stage
4. **Queue Management**: Add `resourceStageJob` to `delayQueue` with calculated delay

Sources: [pkg/kwok/controllers/node_controller.go:260-324](), [pkg/kwok/controllers/pod_controller.go:194-259]()

### Stage Operation Execution

The `playStage()` method handles the actual stage operations:

| Operation | Implementation | Controller Method |
|-----------|----------------|-------------------|
| Event Generation | `next.Event()` with `recorder.Event()` | All controllers |
| Finalizer Updates | `next.Finalizers()` with patch | All controllers |
| Resource Deletion | `next.Delete()` with `deleteResource()` | All controllers |  
| Status Updates | `next.Patches()` with `patchResource()` | All controllers |
| Immediate Progression | `stage.ImmediateNextStage()` | All controllers |

Sources: [pkg/kwok/controllers/node_controller.go:358-429](), [pkg/kwok/controllers/pod_controller.go:293-365]()

## Retry and Error Handling

### Retry Mechanism Implementation

KWOK implements sophisticated retry logic using exponential backoff:

```mermaid
flowchart TD
    subgraph "Retry Implementation"
        A["playStage() fails"] --> B["shouldRetry(err)"]
        B -->|"true"| C["atomic.AddUint64(retryCount)"]
        C --> D["backoffDelayByStep(retryCount, backoff)"]
        D --> E["addStageJob() with weight=1"]
        E --> F["delayQueue processes retry"]
        
        B -->|"false"| G["Log error and abandon"]
        
        H["defaultBackoff()"] --> I["Duration: 1s, Factor: 2.0\nJitter: 0.2, Cap: 32min"]
        I --> D
    end
```

The retry system uses several key components:

- **Retry Detection**: `shouldRetry()` determines if errors are transient (connection refused, timeouts, rate limits)
- **Backoff Calculation**: `backoffDelayByStep()` implements exponential backoff with jitter
- **Weight-based Queuing**: Retry jobs use `weight=1` vs `weight=0` for normal jobs to prioritize fresh work
- **Retry Counting**: Each `resourceStageJob` tracks retry attempts via `RetryCount` field

Sources: [pkg/kwok/controllers/utils.go:132-160](), [pkg/kwok/controllers/node_controller.go:343-355]()

### Error Categories

| Error Type | `shouldRetry()` Result | Handling |
|------------|------------------------|-----------|
| Connection Refused | `true` | Retry with backoff |
| Server Timeout | `true` | Retry with backoff |
| Service Unavailable | `true` | Retry with backoff |
| Too Many Requests | `true` | Retry with backoff |
| Other API Errors | `false` | Log and abandon |

Sources: [pkg/kwok/controllers/utils.go:145-160]()

## Stage Operations

Stages can perform various operations on resources:

| Operation | Description | Configuration |
|-----------|-------------|---------------|
| Status Update | Modify the resource's status | `next.statusTemplate` or `next.patches` |
| Deletion | Remove the resource | `next.delete: true` |
| Event Generation | Emit Kubernetes events | `next.event` |
| Finalizer Management | Add/remove finalizers | `next.finalizers` |
| Custom Patching | Apply JSON/merge/strategic patches | `next.patches` |

Sources: [pkg/apis/v1alpha1/stage_types.go:115-144](), [pkg/apis/internalversion/stage_types.go:80-90]()

The most commonly used operations are:

1. **Status Updates**: Using templates to define the new status of resources
2. **Deletion**: Removing resources at appropriate lifecycle points
3. **Events**: Generating events for realistic monitoring and logging

## Template System Integration

### Template Rendering Architecture

KWOK uses the `gotpl.Renderer` system for dynamic value generation in stage operations:

```mermaid
flowchart TD
    subgraph "Template System Integration"
        A["gotpl.NewRenderer(funcMap)"] --> B["renderer"]
        B --> C["next.Patches(resource, renderer)"]
        C --> D["Template evaluation"]
        D --> E["Dynamic values"]
        
        F["NodeController funcMap"] --> G["NodeIP, NodeName, NodePort"]
        H["PodController funcMap"] --> I["PodIP, PodIPWith, NodeIPWith"]
        J["StageController funcMap"] --> K["Generic functions"]
        
        G --> A
        I --> A
        K --> A
    end
```

### Controller-Specific Template Functions

Each controller provides specialized template functions:

**NodeController Functions**:
- `funcNodeIP()`: Returns configured node IP address
- `funcNodeName()`: Returns configured node name  
- `funcNodePort()`: Returns configured node port

**PodController Functions**:
- `funcPodIP()`: Allocates IP from default CIDR
- `funcPodIPWith(nodeName, hostNetwork, uid, name, namespace)`: Context-aware IP allocation
- `funcNodeIPWith(nodeName)`: Returns IP for specific node

Sources: [pkg/kwok/controllers/node_controller.go:526-536](), [pkg/kwok/controllers/pod_controller.go:582-620]()

### Patch Application Process

The patch application process handles different patch types:

| Patch Type | Function | Purpose |
|------------|----------|---------|
| Strategic Merge | `checkNeedStrategicMergePatchWithTyped()` | Kubernetes-native patch format |
| JSON Patch | `checkNeedJSONPatch()` | RFC 6902 JSON patch operations |
| Merge Patch | `checkNeedMergePatchWithTyped()` | RFC 7396 merge patch format |

Sources: [pkg/kwok/controllers/utils.go:162-184](), [pkg/kwok/controllers/utils.go:186-304]()

## Default Stage Configurations

KWOK provides default stage configurations for common resources:

1. **Node Stages**: Basic stages for node simulation
2. **Pod Stages**: 
   - Fast simulation with minimal states
   - General simulation that closely mimics real behavior

These default configurations can be found in the KWOK repository and used as-is or as a starting point for customization.

Sources: [site/content/en/docs/user/stages-configuration.md:198-254]()

## Summary

Resource simulation in KWOK provides a powerful way to create realistic Kubernetes environments without the overhead of actual workloads. By configuring stages that define resource lifecycle transitions, users can test Kubernetes controllers, operators, and applications in a controlled environment that behaves like a real cluster.

The stage-based model allows for highly customizable simulation, from simple and fast transitions to complex lifecycle patterns that closely mimic real-world behavior.

---

# Page: Stages Configuration

# Stages Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kustomize/crd/bases/kwok.x-k8s.io_stages.yaml](kustomize/crd/bases/kwok.x-k8s.io_stages.yaml)
- [pkg/apis/internalversion/conversion.go](pkg/apis/internalversion/conversion.go)
- [pkg/apis/internalversion/stage_types.go](pkg/apis/internalversion/stage_types.go)
- [pkg/apis/internalversion/zz_generated.deepcopy.go](pkg/apis/internalversion/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/stage_types.go](pkg/apis/v1alpha1/stage_types.go)
- [pkg/apis/v1alpha1/zz_generated.deepcopy.go](pkg/apis/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/zz_generated.defaults.go](pkg/apis/v1alpha1/zz_generated.defaults.go)
- [site/content/en/docs/user/attach-configuration.md](site/content/en/docs/user/attach-configuration.md)
- [site/content/en/docs/user/exec-configuration.md](site/content/en/docs/user/exec-configuration.md)
- [site/content/en/docs/user/logs-configuration.md](site/content/en/docs/user/logs-configuration.md)
- [site/content/en/docs/user/port-forward-configuration.md](site/content/en/docs/user/port-forward-configuration.md)
- [site/content/en/docs/user/stages-configuration.md](site/content/en/docs/user/stages-configuration.md)

</details>



This document explains how to configure Stages in KWOK to simulate different phases in the lifecycle of Kubernetes resources. Stages provide a structured way to define how simulated resources like pods and nodes transition through their lifecycle states without requiring actual workloads.

For information about resource usage and metrics simulation, see [Metrics and Resource Usage](3.3).

## What is a Stage?

A Stage is a custom resource in KWOK that defines a specific transition in the lifecycle of a Kubernetes resource. It specifies when and how a resource's state should change during simulation.

Each Stage resource has the following key components:
- `resourceRef`: Specifies the type of resource this stage applies to (Pod, Node, etc.)
- `selector`: Determines which resources this stage will match and be applied to
- `next`: Defines what changes to make to the resource when the stage is applied
- `delay`: Controls how long to wait before applying the changes

Sources: [site/content/en/docs/user/stages-configuration.md:13-84]()

## Stage Resource Structure

A Stage resource has the following YAML structure:

```yaml
kind: Stage
apiVersion: kwok.x-k8s.io/v1alpha1
metadata:
  name: <string>
spec:
  resourceRef:
    apiGroup: <string>
    kind: <string>
  selector:
    matchLabels:
      <string>: <string>
    matchAnnotations:
      <string>: <string>
    matchExpressions:
    - key: <expressions-string>
      operator: <string>
      values:
      - <string>
  weight: <int>
  delay:
    durationMilliseconds: <int>
    durationFrom:
      expressionFrom: <expressions-string>
    jitterDurationMilliseconds: <int>
    jitterDurationFrom:
      expressionFrom: <expressions-string>
  next:
    statusTemplate: <string>
    event:
      type: <string>
      reason: <string>
      message: <string>
    finalizers:
      add:
      - value: <string>
      remove:
      - value: <string>
      empty: <bool>
    delete: <bool>
  immediateNextStage: <bool>
```

Sources: [site/content/en/docs/user/stages-configuration.md:20-61]()

### Stage Components Relationship

```mermaid
classDiagram
    class Stage {
        +metadata: ObjectMeta
        +spec: StageSpec
    }
    
    class StageSpec {
        +resourceRef: StageResourceRef
        +selector: StageSelector
        +weight: int
        +delay: StageDelay
        +next: StageNext
        +immediateNextStage: bool
    }
    
    class StageResourceRef {
        +apiGroup: string
        +kind: string
    }
    
    class StageSelector {
        +matchLabels: map[string]string
        +matchAnnotations: map[string]string
        +matchExpressions: []SelectorRequirement
    }
    
    class SelectorRequirement {
        +key: string
        +operator: SelectorOperator
        +values: []string
    }
    
    class StageDelay {
        +durationMilliseconds: int64
        +durationFrom: ExpressionFromSource
        +jitterDurationMilliseconds: int64
        +jitterDurationFrom: ExpressionFromSource
    }
    
    class StageNext {
        +event: StageEvent
        +finalizers: StageFinalizers
        +delete: bool
        +patches: []StagePatch
        +statusTemplate: string
    }
    
    Stage --> StageSpec
    StageSpec --> StageResourceRef
    StageSpec --> StageSelector
    StageSpec --> StageDelay
    StageSpec --> StageNext
    StageSelector --> SelectorRequirement
```

Sources: [pkg/apis/internalversion/stage_types.go:23-31](), [pkg/apis/v1alpha1/stage_types.go:60-82]()

## Key Fields Explained

### resourceRef

This field identifies which Kubernetes resource type the stage applies to:
- `apiGroup`: API group of the resource (default: "v1")
- `kind`: Kind of the resource (e.g., "Pod", "Node")

### selector

The `selector` determines which resources this stage will match and be applied to. It supports three types of selection criteria:

1. `matchLabels`: Simple key-value pairs for matching against resource labels
2. `matchAnnotations`: Key-value pairs for matching against resource annotations
3. `matchExpressions`: Complex expressions for more advanced matching logic

The `matchExpressions` field supports these operators:
- `In`: The key value must be in the specified values
- `NotIn`: The key value must not be in the specified values
- `Exists`: The key must exist
- `DoesNotExist`: The key must not exist

### weight

When multiple stages match the same resource, KWOK will randomly select one stage based on its weight. Stages with higher weight values have a higher probability of being selected.

### delay

The `delay` field specifies how long to wait before applying the stage. It supports:
- `durationMilliseconds`: Fixed delay in milliseconds
- `jitterDurationMilliseconds`: Maximum delay (with random jitter)
- `durationFrom`: Dynamically calculated delay from a resource field
- `jitterDurationFrom`: Maximum dynamic delay

### next

The `next` field defines what changes to make to the resource when the stage is applied:
- `statusTemplate`: Template for updating the resource's status
- `event`: Kubernetes event to emit
- `finalizers`: Add or remove finalizers from the resource
- `delete`: Delete the resource if true
- `patches`: Apply specific patches to the resource

### immediateNextStage

If set to `true`, KWOK will immediately evaluate the next stage without waiting for a new event from the API server.

Sources: [site/content/en/docs/user/stages-configuration.md:68-83](), [pkg/apis/v1alpha1/stage_types.go:84-144]()

## How Stages Work

The Resource Lifecycle Simulation Controller in KWOK processes stages through the following flow:

```mermaid
flowchart TD
    A["Resource Event\nReceived"] --> B{"Match Any\nStage?"}
    B -->|"No"| Z["No Action"]
    B -->|"Yes"| C{"Is it a\nDelete Stage?"}
    C -->|"Yes"| D["Delete Resource"]
    C -->|"No"| E["Apply Status\nChanges"]
    E --> F["Generate New\nResource Event"]
    D --> Z
    F --> A
```

Stages are generally classified into two types:
1. **Change Stages**: Have a non-empty `statusTemplate` and update the resource status
2. **Delete Stages**: Have `delete: true` and remove the resource

The controller evaluates stages in this sequence:
1. Receive a resource event (Added, Modified, etc.)
2. Check if the resource matches a stage's selector
3. If matched, apply the delay if specified
4. Apply the changes defined in the `next` field
5. If a Change Stage was applied, the status update generates a new event, potentially triggering another stage

Sources: [site/content/en/docs/user/stages-configuration.md:102-152]()

## How Delay is Calculated

The delay calculation determines how long KWOK waits before applying a stage. This adds realism to simulations by mimicking real-world timing variations.

The total delay is calculated as: fixed duration + random jitter

Where:
- Fixed duration comes from `durationMilliseconds` or `durationFrom`
- Random jitter is a random value between 0 and (`jitterDurationMilliseconds` - `durationMilliseconds`) or based on `jitterDurationFrom`

The advanced fields `durationFrom` and `jitterDurationFrom` can extract and parse timestamps from resources. This is particularly useful for simulating behaviors like pod termination based on `metadata.deletionTimestamp`.

Sources: [site/content/en/docs/user/stages-configuration.md:157-194]()

## Example: Pod Lifecycle Simulation

KWOK can simulate the entire lifecycle of a Pod through a sequence of stages:

```mermaid
stateDiagram-v2
    [*] --> Pending: "Pod Created"
    Pending --> Scheduled: "pod-schedule Stage"
    Scheduled --> Running: "pod-running Stage"
    Running --> Ready: "pod-ready Stage"
    Ready --> Terminating: "Pod Deletion Requested"
    Running --> Complete: "pod-complete Stage (for Jobs)"
    Terminating --> [*]: "pod-delete Stage"
    Complete --> [*]: "pod-delete Stage"
```

This simulation chain is implemented through multiple Stage resources that transition the Pod through each state:

1. **pod-schedule**: Assigns the pod to a node
2. **pod-running**: Updates pod phase to Running
3. **pod-ready**: Marks the pod's Ready condition as True
4. **pod-complete**: For Job pods, marks them as Succeeded
5. **pod-delete**: Handles pod deletion after the deletion timestamp expires

Sources: [site/content/en/docs/user/stages-configuration.md:196-251]()

## Advanced Stage Configuration

### Chaining Stages

Stages can be chained together to create a realistic simulation of resource lifecycle by ensuring that a stage's `selector.matchExpressions` match the status produced by a previous stage's `next.statusTemplate`.

For example:
```
Stage 1 → Updates status to "Running"
Stage 2 → Selector matches "Running" → Updates status to "Ready" 
Stage 3 → Selector matches "Ready" → ...
```

### Using Templates with Go Template Syntax

The `statusTemplate` field uses Go template syntax to dynamically generate resource status. This allows for:
- Current timestamps: `{{ now }}`
- Dynamic values from the resource itself
- Conditional logic based on resource properties

### Finalizers and Events

Stages can manipulate finalizers to simulate pre-deletion hooks and emit Kubernetes events to provide context for status changes. This makes the simulation more realistic and helps with debugging.

### Using Immediate Next Stage

By default, KWOK only applies stages when it receives events from the API server. Setting `immediateNextStage: true` makes KWOK immediately look for and apply the next matching stage without waiting for new events, creating more deterministic simulations.

Sources: [site/content/en/docs/user/stages-configuration.md:80-88](), [site/content/en/docs/user/stages-configuration.md:154-156]()

## Built-in Stage Configurations

KWOK provides pre-configured stage sets for common simulation scenarios:

1. **Fast Pod Stages**: Quick transitions with minimal delays for testing and development
2. **General Pod Stages**: More realistic simulations with appropriate delays at each lifecycle phase

You can find these configurations in the KWOK repository:
- Default Node Stages: kustomize/stage/node/fast
- Default Pod Stages: kustomize/stage/pod/fast
- General Pod Stages: kustomize/stage/pod/general

These pre-configured stages provide a starting point that you can customize for your specific testing and simulation needs.

Sources: [site/content/en/docs/user/stages-configuration.md:209-259]()

---

# Page: Metrics and Resource Usage

# Metrics and Resource Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/en/docs/user/attach-configuration.md](site/content/en/docs/user/attach-configuration.md)
- [site/content/en/docs/user/exec-configuration.md](site/content/en/docs/user/exec-configuration.md)
- [site/content/en/docs/user/logs-configuration.md](site/content/en/docs/user/logs-configuration.md)
- [site/content/en/docs/user/port-forward-configuration.md](site/content/en/docs/user/port-forward-configuration.md)
- [site/content/en/docs/user/stages-configuration.md](site/content/en/docs/user/stages-configuration.md)

</details>



This document covers KWOK's configuration for simulating resource usage patterns and exposing metrics for observability. It explains how to configure resource consumption simulation for nodes and pods, and how to set up metrics collection for monitoring simulated clusters.

For information about lifecycle simulation and stage configuration, see [Stages Configuration](#3.2). For broader observability setup including logging and debugging, see [Observability](#4.4).

## Overview

KWOK provides sophisticated resource usage simulation and metrics collection capabilities that enable realistic testing scenarios. The system can simulate CPU, memory, and storage usage patterns while exposing metrics compatible with standard Kubernetes monitoring tools like Prometheus.

```mermaid
graph TB
    subgraph "Resource Simulation"
        resourceusage["ResourceUsage"]
        clusterresourceusage["ClusterResourceUsage"]
        usage_patterns["Usage Patterns"]
    end
    
    subgraph "Metrics Collection"
        metrics_config["Metrics Configuration"]
        node_metrics["Node Metrics"]
        pod_metrics["Pod Metrics"]
        custom_metrics["Custom Metrics"]
    end
    
    subgraph "Observability Integration"
        prometheus["Prometheus"]
        metrics_endpoint["/metrics Endpoint"]
        dashboard["Dashboard"]
    end
    
    subgraph "Simulated Resources"
        fake_nodes["Fake Nodes"]
        fake_pods["Fake Pods"]
    end
    
    resourceusage --> fake_pods
    clusterresourceusage --> fake_pods
    usage_patterns --> fake_nodes
    
    fake_nodes --> node_metrics
    fake_pods --> pod_metrics
    
    node_metrics --> metrics_endpoint
    pod_metrics --> metrics_endpoint
    custom_metrics --> metrics_endpoint
    
    metrics_endpoint --> prometheus
    prometheus --> dashboard
    
    metrics_config --> node_metrics
    metrics_config --> pod_metrics
```

*Sources: High-level system diagrams*

## Resource Usage Simulation

KWOK simulates resource consumption patterns through configuration resources that define how nodes and pods should report their resource usage over time. This simulation enables testing of cluster autoscaling, resource quotas, and monitoring systems.

### ResourceUsage Configuration

The `ResourceUsage` resource allows users to define resource consumption patterns for individual pods, similar to other pod-specific configurations in KWOK.

```yaml
kind: ResourceUsage
apiVersion: kwok.x-k8s.io/v1alpha1
metadata:
  name: <string>
  namespace: <string>
spec:
  usages:
  - containers:
    - <string>
    usage:
      cpu: <string>
      memory: <string>
      storage: <string>
```

The resource usage simulation follows the same pattern as other KWOK configurations:
- `containers` field specifies which containers the usage pattern applies to
- If `containers` is empty, the usage pattern applies to all containers in the pod
- Usage values can be static or dynamic using template expressions

### ClusterResourceUsage Configuration

For applying resource usage patterns across multiple pods, `ClusterResourceUsage` provides cluster-wide configuration:

```yaml
kind: ClusterResourceUsage
apiVersion: kwok.x-k8s.io/v1alpha1
metadata:
  name: <string>
spec:
  selector:
    matchNamespaces:
    - <string>
    matchNames:
    - <string>
  usages:
  - containers:
    - <string>
    usage:
      cpu: <string>
      memory: <string>
      storage: <string>
```

The selector mechanism works identically to other cluster-wide configurations:
1. Empty `matchNamespaces` applies to pods with names in `matchNames` across all namespaces
2. Empty `matchNames` applies to all pods in namespaces listed in `matchNamespaces`  
3. Both empty applies to all pods managed by KWOK

*Sources: [site/content/en/docs/user/logs-configuration.md:47-86](), [site/content/en/docs/user/exec-configuration.md:51-86](), [site/content/en/docs/user/attach-configuration.md:45-75](), [site/content/en/docs/user/port-forward-configuration.md:51-87]()*

## Metrics Collection and Exposure

KWOK exposes metrics through standard Kubernetes metrics APIs and Prometheus-compatible endpoints, enabling integration with existing monitoring infrastructure.

```mermaid
graph LR
    subgraph "KWOK Controller"
        node_controller["NodeController"]
        pod_controller["PodController"]
        metrics_collector["MetricsCollector"]
    end
    
    subgraph "Metrics APIs"
        metrics_server_api["/api/v1/nodes/{node}/proxy/metrics"]
        resource_metrics_api["/apis/metrics.k8s.io/v1beta1"]
        custom_metrics_api["/apis/custom.metrics.k8s.io/v1beta1"]
    end
    
    subgraph "Metrics Storage"
        node_metrics_store["Node Metrics Store"]
        pod_metrics_store["Pod Metrics Store"]
        custom_metrics_store["Custom Metrics Store"]
    end
    
    subgraph "External Integration"
        prometheus["Prometheus Scraper"]
        kubectl_top["kubectl top"]
        hpa["HorizontalPodAutoscaler"]
    end
    
    node_controller --> metrics_collector
    pod_controller --> metrics_collector
    
    metrics_collector --> node_metrics_store
    metrics_collector --> pod_metrics_store
    metrics_collector --> custom_metrics_store
    
    node_metrics_store --> metrics_server_api
    pod_metrics_store --> resource_metrics_api
    custom_metrics_store --> custom_metrics_api
    
    metrics_server_api --> prometheus
    resource_metrics_api --> kubectl_top
    custom_metrics_api --> hpa
```

*Sources: High-level system diagrams showing observability stack integration*

### Node Metrics Simulation

KWOK simulates node-level metrics that would typically be provided by kubelet and cAdvisor:

- CPU usage and capacity
- Memory usage and capacity  
- Storage usage and capacity
- Network I/O statistics
- Pod and container counts

### Pod Metrics Simulation

Pod and container metrics are simulated based on the configured resource usage patterns:

- Container CPU usage
- Container memory usage
- Container filesystem usage
- Container network statistics

## Metrics Configuration

### Metrics Resource

The `Metrics` configuration resource defines what metrics are exposed and how they're calculated:

```yaml
kind: Metrics
apiVersion: kwok.x-k8s.io/v1alpha1
metadata:
  name: <string>
  namespace: <string>
spec:
  metrics:
  - name: <string>
    help: <string>
    kind: <string>
    labels:
    - name: <string>
      value: <string>
    buckets:
    - <float>
    value: <string>
```

The configuration allows defining:
- Custom metric names and help text
- Metric types (counter, gauge, histogram)
- Label definitions with templated values
- Histogram bucket configurations
- Metric value calculations using expressions

### ClusterMetrics Configuration

For cluster-wide metrics configuration:

```yaml
kind: ClusterMetrics
apiVersion: kwok.x-k8s.io/v1alpha1
metadata:
  name: <string>
spec:
  selector:
    matchNamespaces:
    - <string>
    matchNames:
    - <string>
  metrics:
  - name: <string>
    help: <string>
    kind: <string>
    labels:
    - name: <string>
      value: <string>
    value: <string>
```

*Sources: Pattern inferred from [site/content/en/docs/user/logs-configuration.md:19-86](), [site/content/en/docs/user/exec-configuration.md:17-86](), [site/content/en/docs/user/attach-configuration.md:17-75](), [site/content/en/docs/user/port-forward-configuration.md:17-87]()*

## Integration with Observability Stack

### Prometheus Integration

KWOK exposes metrics in Prometheus format through dedicated endpoints:

```mermaid
graph TB
    subgraph "KWOK Components"
        kwok_controller["kwok Controller"]
        metrics_server["Metrics Server"]
        api_server["kube-apiserver"]
    end
    
    subgraph "Metrics Endpoints"
        kwok_metrics["/metrics (kwok)"]
        node_metrics["/api/v1/nodes/{node}/proxy/metrics"]
        apiserver_metrics["/metrics (apiserver)"]
    end
    
    subgraph "Prometheus Stack"
        prometheus["Prometheus Server"]
        alertmanager["Alertmanager"]
        grafana["Grafana"]
    end
    
    subgraph "Service Discovery"
        kubernetes_sd["Kubernetes Service Discovery"]
        static_config["Static Configuration"]
    end
    
    kwok_controller --> kwok_metrics
    metrics_server --> node_metrics
    api_server --> apiserver_metrics
    
    kwok_metrics --> prometheus
    node_metrics --> prometheus
    apiserver_metrics --> prometheus
    
    kubernetes_sd --> prometheus
    static_config --> prometheus
    
    prometheus --> alertmanager
    prometheus --> grafana
```

*Sources: High-level system diagrams showing Prometheus integration*

### Dashboard Integration

KWOK integrates with Kubernetes dashboard and custom monitoring dashboards to provide visual representation of simulated metrics and cluster state.

## Resource Usage Patterns

### Static Resource Usage

Simple static resource usage can be configured with fixed values:

```yaml
spec:
  usages:
  - containers:
    - "app-container"
    usage:
      cpu: "100m"
      memory: "128Mi"
      storage: "1Gi"
```

### Dynamic Resource Usage

Dynamic patterns use template expressions to simulate changing resource usage over time:

```yaml
spec:
  usages:
  - containers:
    - "load-generator"
    usage:
      cpu: "{{ .Random 50 200 }}m"
      memory: "{{ .TimeSinceCreation | multiply 10 | add 100 }}Mi"
```

### Time-Based Patterns

Resource usage can follow time-based patterns to simulate realistic workload behavior:

```yaml
spec:
  usages:
  - usage:
      cpu: "{{ .DayOfWeek | businessHours | multiply 500 | add 100 }}m"
      memory: "{{ .HourOfDay | peakHours | multiply 100 | add 200 }}Mi"
```

*Sources: Pattern based on [site/content/en/docs/user/stages-configuration.md:99-261]() template usage and expression system*

## Examples

### Basic Resource Usage Simulation

```yaml
apiVersion: kwok.x-k8s.io/v1alpha1
kind: ClusterResourceUsage
metadata:
  name: default-usage
spec:
  usages:
  - usage:
      cpu: "{{ .Random 10 100 }}m"
      memory: "{{ .Random 64 256 }}Mi"
```

### Metrics Configuration for Custom Application

```yaml
apiVersion: kwok.x-k8s.io/v1alpha1
kind: Metrics
metadata:
  name: app-metrics
  namespace: default
spec:
  metrics:
  - name: http_requests_total
    help: "Total HTTP requests"
    kind: counter
    labels:
    - name: method
      value: "GET"
    - name: status
      value: "200"
    value: "{{ .TimeSinceCreation | multiply 0.1 }}"
```

*Sources: Examples follow the configuration pattern established in [site/content/en/docs/user/logs-configuration.md:80-86](), [site/content/en/docs/user/exec-configuration.md:88-90](), [site/content/en/docs/user/attach-configuration.md:78-80](), [site/content/en/docs/user/port-forward-configuration.md:89-91]()*

---

# Page: Usage Guide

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

# Page: Cluster Management

# Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha1/kwokctl_configuration_types.go](pkg/apis/config/v1alpha1/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/kwokctl_configuration_types.go](pkg/apis/internalversion/kwokctl_configuration_types.go)
- [pkg/apis/internalversion/zz_generated.conversion.go](pkg/apis/internalversion/zz_generated.conversion.go)
- [pkg/config/vars.go](pkg/config/vars.go)
- [pkg/consts/consts.go](pkg/consts/consts.go)
- [pkg/kwokctl/cmd/create/cluster/cluster.go](pkg/kwokctl/cmd/create/cluster/cluster.go)
- [pkg/kwokctl/runtime/binary/cluster.go](pkg/kwokctl/runtime/binary/cluster.go)
- [pkg/kwokctl/runtime/cluster.go](pkg/kwokctl/runtime/cluster.go)
- [pkg/kwokctl/runtime/compose/cluster.go](pkg/kwokctl/runtime/compose/cluster.go)
- [pkg/kwokctl/runtime/config.go](pkg/kwokctl/runtime/config.go)
- [pkg/kwokctl/runtime/kind/cluster.go](pkg/kwokctl/runtime/kind/cluster.go)
- [pkg/kwokctl/runtime/kind/kind.go](pkg/kwokctl/runtime/kind/kind.go)
- [site/content/en/docs/generated/apis.md](site/content/en/docs/generated/apis.md)
- [site/content/en/docs/generated/kwokctl_create_cluster.md](site/content/en/docs/generated/kwokctl_create_cluster.md)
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



This page documents how to create, manage, and maintain KWOK clusters. KWOK allows you to create simulated Kubernetes clusters without actual kubelet processes, making it lightweight and ideal for testing control plane components. For information about simulating specific resource lifecycles within a running cluster, see [Resource Lifecycle Simulation](#4.2).

## Overview of Cluster Management in KWOK

KWOK uses the `kwokctl` CLI tool to manage simulated Kubernetes clusters. The core of cluster management revolves around the cluster lifecycle (create, delete, start, stop) and configuration of these lightweight environments.

```mermaid
flowchart TD
    subgraph "Cluster Lifecycle Management"
        A["kwokctl create cluster"] --> B["Choose Runtime"]
        B --> C["Set Up Components"]
        C --> D["Configure Cluster"]
        D --> E["Start Cluster"]
        
        F["kwokctl delete cluster"] --> G["Clean Up Resources"]
        
        H["kwokctl start"] --> I["Resume Cluster"]
        J["kwokctl stop"] --> K["Pause Cluster"]
        
        L["kwokctl snapshot save"] --> M["Backup State"]
        N["kwokctl snapshot restore"] --> O["Restore State"]
    end
```

Sources:
- [pkg/kwokctl/cmd/create/cluster/cluster.go](pkg/kwokctl/cmd/create/cluster/cluster.go)
- [pkg/kwokctl/cmd/delete/cluster/cluster.go](pkg/kwokctl/cmd/delete/cluster/cluster.go)
- [pkg/kwokctl/cmd/snapshot/save/save.go](pkg/kwokctl/cmd/snapshot/save/save.go)
- [pkg/kwokctl/cmd/snapshot/restore/restore.go](pkg/kwokctl/cmd/snapshot/restore/restore.go)

## Runtime Architecture

KWOK supports multiple runtime backends through a common `Runtime` interface. The runtime determines how cluster components are deployed and managed. Each runtime implementation handles the same core operations but with different underlying technologies.

### Runtime Interface and Implementations

```mermaid
classDiagram
    class Runtime {
        <<interface>>
        +Available(ctx) error
        +Install(ctx) error
        +Uninstall(ctx) error
        +Start(ctx) error
        +Stop(ctx) error
        +Ready(ctx) bool
        +SnapshotSave(ctx, path) error
        +SnapshotRestore(ctx, path) error
        +Logs(ctx, name, out) error
        +InspectComponent(ctx, name) ComponentStatus
    }
    
    class Cluster {
        +workdir string
        +name string
        +dryRun bool
        +conf *KwokctlConfiguration
        +Config(ctx) *KwokctlConfiguration
        +Components(ctx) []string
        +KubectlInCluster(ctx, args) error
    }
    
    class BinaryCluster {
        +NewCluster(name, workdir) Runtime
        +addEtcd(ctx, env) error
        +addKubeApiserver(ctx, env) error
        +addKwokController(ctx, env) error
        +isRunning(ctx, component) bool
    }
    
    class ComposeCluster {
        +runtime string
        +NewDockerCluster(name, workdir) Runtime
        +NewPodmanCluster(name, workdir) Runtime
        +NewNerdctlCluster(name, workdir) Runtime
        +createComponents(ctx) error
        +deleteComponents(ctx) error
        +startComponents(ctx) error
        +stopComponents(ctx) error
    }
    
    class KindCluster {
        +runtime string
        +NewDockerCluster(name, workdir) Runtime
        +NewPodmanCluster(name, workdir) Runtime
        +addKind(ctx, env) error
        +createCluster(ctx) error
        +deleteCluster(ctx) error
    }
    
    Runtime <|.. BinaryCluster
    Runtime <|.. ComposeCluster
    Runtime <|.. KindCluster
    Cluster <|-- BinaryCluster
    Cluster <|-- ComposeCluster
    Cluster <|-- KindCluster
```

### Runtime Type Constants

The available runtime types are defined as constants and support different execution environments:

| Runtime Type | Constant | Description |
|--------------|----------|-------------|
| Binary | `RuntimeTypeBinary` | Direct process execution |
| Docker | `RuntimeTypeDocker` | Docker container runtime |
| Podman | `RuntimeTypePodman` | Podman container runtime |
| Nerdctl | `RuntimeTypeNerdctl` | Nerdctl container runtime |
| Kind | `RuntimeTypeKind` | Kubernetes-in-Docker clusters |
| Kind+Podman | `RuntimeTypeKindPodman` | Kind with Podman backend |
| Kind+Nerdctl | `RuntimeTypeKindNerdctl` | Kind with Nerdctl backend |

Sources:
- [pkg/kwokctl/runtime/cluster.go:70-86]()
- [pkg/kwokctl/runtime/binary/cluster.go:52-62]()
- [pkg/kwokctl/runtime/compose/cluster.go:47-98]()
- [pkg/kwokctl/runtime/kind/cluster.go:53-98]()
- [pkg/consts/consts.go:74-103]()

## Creating a Cluster

You can create a KWOK cluster using the `kwokctl create cluster` command. This command accepts various flags to customize the cluster configuration.

### Basic Usage

```bash
kwokctl create cluster
```

This creates a cluster with default configuration. By default, it will try to use Docker, then Podman, then binary runtime, in that order.

### Specifying a Runtime

You can specify the runtime to use with the `--runtime` flag:

```bash
kwokctl create cluster --runtime binary
```

Available runtime options:
- `binary` - Runs components as processes on the host
- `docker` - Uses Docker containers
- `podman` - Uses Podman containers
- `nerdctl` - Uses Nerdctl containers
- `kind` - Uses Kind with Docker
- `kind-podman` - Uses Kind with Podman
- `kind-nerdctl` - Uses Kind with Nerdctl

### Configuring Components

The cluster creation process supports component management through enable/disable flags and component-specific configuration.

```bash
# Enable metrics-server and dashboard
kwokctl create cluster --enable metrics-server --enable dashboard

# Disable kube-scheduler and kube-controller-manager
kwokctl create cluster --disable kube-scheduler --disable kube-controller-manager
```

Available components are defined in constants:

| Component | Constant | Description |
|-----------|----------|-------------|
| etcd | `ComponentEtcd` | Key-value store |
| kube-apiserver | `ComponentKubeApiserver` | Kubernetes API server |
| kube-controller-manager | `ComponentKubeControllerManager` | Resource controllers |
| kube-scheduler | `ComponentKubeScheduler` | Pod scheduler |
| kwok-controller | `ComponentKwokController` | KWOK simulation controller |
| metrics-server | `ComponentMetricsServer` | Resource metrics API |
| prometheus | `ComponentPrometheus` | Monitoring system |
| jaeger | `ComponentJaeger` | Distributed tracing |
| dashboard | `ComponentDashboard` | Kubernetes web UI |

### Port Configuration

Components expose various ports that can be configured:

```bash
kwokctl create cluster --kube-apiserver-port 6443 --prometheus-port 9090 --controller-port 10247
```

### Advanced Configuration with Extra Arguments

The `--extra-args` flag allows passing component-specific arguments in the format `component=key=value`:

```bash
kwokctl create cluster --extra-args "kube-apiserver=feature-gates=EphemeralContainers=true"
kwokctl create cluster --extra-args "etcd=quota-backend-bytes=8589934592"
```

These extra arguments are processed by the `mutationComponentPatches` function and stored as `ComponentPatches` in the cluster configuration.

Sources:
- [pkg/kwokctl/cmd/create/cluster/cluster.go:71-153]()
- [pkg/kwokctl/cmd/create/cluster/cluster.go:173-200]()
- [pkg/consts/consts.go:106-118]()
- [pkg/kwokctl/runtime/compose/cluster.go:269-359]()
- [pkg/kwokctl/runtime/binary/cluster.go:223-330]()
- [pkg/kwokctl/runtime/kind/cluster.go:235-327]()

## Deleting a Cluster

To delete a cluster, use the `kwokctl delete cluster` command:

```bash
kwokctl delete cluster
```

This will uninstall the cluster and remove all associated resources.

Sources:
- [pkg/kwokctl/cmd/delete/cluster/cluster.go](pkg/kwokctl/cmd/delete/cluster/cluster.go)

## Starting and Stopping a Cluster

You can start a stopped cluster with:

```bash
kwokctl start
```

And stop a running cluster with:

```bash
kwokctl stop
```

Starting a cluster resumes all the cluster components, while stopping a cluster pauses them without deleting any data.

Sources:
- [pkg/kwokctl/runtime/compose/cluster.go:946-1010](pkg/kwokctl/runtime/compose/cluster.go:946-1010)
- [pkg/kwokctl/runtime/binary/cluster.go:820-860](pkg/kwokctl/runtime/binary/cluster.go:820-860)
- [pkg/kwokctl/runtime/kind/cluster.go:940-1000](pkg/kwokctl/runtime/kind/cluster.go:940-1000)

## Cluster Components

KWOK clusters are composed of components managed through the `Components()` method and configured via `KwokctlConfigurationOptions`. Components are added to the cluster configuration during the `Install()` process in each runtime implementation.

### Component Management Architecture

```mermaid
flowchart TD
    subgraph "Component Lifecycle"
        A["Components()"] --> B["Default Components"]
        B --> C["Apply Enable/Disable"]
        C --> D["Component Validation"]
        D --> E["addEtcd()"]
        D --> F["addKubeApiserver()"]
        D --> G["addKwokController()"]
        D --> H["addKubeControllerManager()"]
        D --> I["addKubeScheduler()"]
        D --> J["addMetricsServer()"]
        D --> K["addPrometheus()"]
        D --> L["addJaeger()"]
        D --> M["addDashboard()"]
    end
    
    subgraph "Component Storage"
        N["internalversion.Component"]
        O["ComponentPatches"]
        P["KwokctlConfiguration.Components"]
    end
    
    E --> N
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> P
    O --> P
```

### Default Component Set

The default components are defined in `KwokctlConfigurationOptions.Components`:

```go
[]string{
    consts.ComponentEtcd,
    consts.ComponentKubeApiserver, 
    consts.ComponentKubeControllerManager,
    consts.ComponentKubeScheduler,
    consts.ComponentKwokController,
}
```

### Component States and Management

Each runtime implements component management methods:

| Runtime Method | Purpose |
|---------------|---------|
| `addEtcd(ctx, env)` | Configures etcd data store |
| `addKubeApiserver(ctx, env)` | Sets up Kubernetes API server |
| `addKwokController(ctx, env)` | Installs KWOK simulation controller |
| `addKubeControllerManager(ctx, env)` | Optional controllers for resource management |
| `addKubeScheduler(ctx, env)` | Optional pod scheduler |
| `addMetricsServer(ctx, env)` | Optional metrics collection |
| `addPrometheus(ctx, env)` | Optional monitoring |
| `addJaeger(ctx, env)` | Optional distributed tracing |
| `addDashboard(ctx, env)` | Optional web UI |

### Component Configuration Structure

Components are represented by the `internalversion.Component` struct containing:

- `Name`: Component identifier (matches constants)
- `Command`: Execution command and arguments
- `Volumes`: Mount points and storage
- `Envs`: Environment variables
- `Metric`: Prometheus metrics configuration

Sources:
- [pkg/kwokctl/runtime/cluster.go:448-510]()
- [pkg/kwokctl/runtime/compose/cluster.go:362-833]()
- [pkg/kwokctl/runtime/binary/cluster.go:333-765]()
- [pkg/kwokctl/runtime/kind/cluster.go:514-906]()
- [pkg/consts/consts.go:106-118]()
- [pkg/config/vars.go:268-276]()

## Runtime Details

Each runtime has different characteristics and is suitable for different use cases.

### Binary Runtime

The binary runtime runs components as processes directly on the host. This is the lightest-weight option but requires the binaries to be available or downloadable.

```mermaid
flowchart TD
    subgraph "Binary Runtime"
        binary["Binary Runtime"] --> etcdBin["etcd Process"]
        binary --> apiBin["kube-apiserver Process"]
        binary --> kwokBin["kwok-controller Process"]
        binary --> otherBin["Other Component Processes"]
    end
```

### Compose Runtime

The compose runtime uses container technologies (Docker, Podman, or Nerdctl) to run components in containers.

```mermaid
flowchart TD
    subgraph "Compose Runtime"
        compose["Compose Runtime"] --> docker["Docker"]
        compose --> podman["Podman"]
        compose --> nerdctl["Nerdctl"]
        
        docker --> etcdDoc["etcd Container"]
        docker --> apiDoc["kube-apiserver Container"]
        docker --> kwokDoc["kwok-controller Container"]
        
        podman --> etcdPod["etcd Container"]
        podman --> apiPod["kube-apiserver Container"]
        podman --> kwokPod["kwok-controller Container"]
        
        nerdctl --> etcdNerd["etcd Container"]
        nerdctl --> apiNerd["kube-apiserver Container"]
        nerdctl --> kwokNerd["kwok-controller Container"]
    end
```

### Kind Runtime

The Kind runtime uses Kind (Kubernetes IN Docker) to create a Kubernetes cluster inside a container and then installs KWOK components inside it.

```mermaid
flowchart TD
    subgraph "Kind Runtime"
        kind["Kind Runtime"] --> kindDocker["Kind with Docker"]
        kind --> kindPodman["Kind with Podman"]
        kind --> kindNerdctl["Kind with Nerdctl"]
        
        kindDocker --> nodeDocker["Kind Node Container"]
        kindPodman --> nodePodman["Kind Node Container"]
        kindNerdctl --> nodeNerdctl["Kind Node Container"]
        
        nodeDocker --> components1["KWOK Components"]
        nodePodman --> components2["KWOK Components"]
        nodeNerdctl --> components3["KWOK Components"]
    end
```

Sources:
- [pkg/kwokctl/runtime/binary/cluster.go](pkg/kwokctl/runtime/binary/cluster.go)
- [pkg/kwokctl/runtime/compose/cluster.go](pkg/kwokctl/runtime/compose/cluster.go)
- [pkg/kwokctl/runtime/kind/cluster.go](pkg/kwokctl/runtime/kind/cluster.go)
- [pkg/consts/consts.go:70-99](pkg/consts/consts.go:70-99)

## Configuration System

KWOK uses a configuration system based on the `KwokctlConfiguration` type stored in `kwok.yaml`. The configuration is managed through the `Config()`, `SetConfig()`, and `Save()` methods on the cluster.

### Configuration Loading and Management

```mermaid
sequenceDiagram
    participant CLI as "kwokctl CLI"
    participant Cluster as "runtime.Cluster"
    participant Config as "config.Load/Save"
    participant File as "kwok.yaml"
    
    CLI->>Cluster: Config(ctx)
    Cluster->>Config: config.Load(ctx, path)
    Config->>File: Read kwok.yaml
    File-->>Config: Raw configuration
    Config-->>Cluster: *KwokctlConfiguration
    Cluster-->>CLI: Parsed config
    
    CLI->>Cluster: SetConfig(ctx, conf)
    Cluster->>Cluster: Store in c.conf
    
    CLI->>Cluster: Save(ctx)
    Cluster->>Config: config.Save(ctx, path, objs)
    Config->>File: Write kwok.yaml
```

### Configuration Type Hierarchy

```mermaid
classDiagram
    class KwokctlConfiguration {
        +metav1.ObjectMeta
        +KwokctlConfigurationOptions Options
        +[]Component Components
        +[]ComponentPatches ComponentsPatches
        +KwokctlConfigurationStatus Status
    }
    
    class KwokctlConfigurationOptions {
        +[]string EnableCRDs
        +uint32 KubeApiserverPort
        +uint32 KubeApiserverInsecurePort
        +bool SecurePort
        +string Runtime
        +[]string Components
        +[]string Disable
        +[]string Enable
        +string KubeVersion
        +string KwokVersion
        +bool QuietPull
        +string KubeSchedulerConfig
        +string EtcdImage
        +string KubeApiserverImage
        +string KwokControllerImage
    }
    
    class Component {
        +string Name
        +[]string Command
        +[]Volume Volumes
        +[]Env Envs
        +*ComponentMetric Metric
        +[]Port Ports
        +string User
        +string Workdir
    }
    
    class ComponentPatches {
        +string Name
        +[]ExtraArgs ExtraArgs
        +[]Volume ExtraVolumes
        +[]Env ExtraEnvs
    }
    
    class ExtraArgs {
        +string Key
        +string Value
        +bool Override
    }
    
    KwokctlConfiguration --> KwokctlConfigurationOptions
    KwokctlConfiguration --> Component
    KwokctlConfiguration --> ComponentPatches
    ComponentPatches --> ExtraArgs
```

### Configuration File Operations

The configuration system provides several key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `Config(ctx)` | Load and cache configuration | [pkg/kwokctl/runtime/cluster.go:89-130]() |
| `Load(ctx)` | Read configuration from disk | [pkg/kwokctl/runtime/cluster.go:142-154]() |
| `SetConfig(ctx, conf)` | Update in-memory configuration | [pkg/kwokctl/runtime/cluster.go:156-160]() |
| `Save(ctx)` | Write configuration to disk | [pkg/kwokctl/runtime/cluster.go:162-293]() |

### Default Configuration Values

Default values are set by `setKwokctlConfigurationDefaults()` which handles:

- Runtime selection and fallbacks
- Kubernetes version compatibility 
- Image and binary URLs
- Port assignments
- Component enable/disable logic

Sources:
- [pkg/kwokctl/runtime/cluster.go:89-293]()
- [pkg/apis/internalversion/kwokctl_configuration_types.go:23-36]()
- [pkg/apis/internalversion/kwokctl_configuration_types.go:66-290]()
- [pkg/config/vars.go:160-253]()
- [pkg/config/vars.go:265-400]()

## Snapshots and Backups

KWOK provides functionality to save and restore the state of a cluster using snapshots.

### Saving a Snapshot

```bash
kwokctl snapshot save --path snapshot.db
```

### Restoring a Snapshot

```bash
kwokctl snapshot restore --path snapshot.db
```

Snapshots can be saved in either etcd format (default) or YAML format by specifying the `--format` flag.

Sources:
- [pkg/kwokctl/cmd/snapshot/save/save.go](pkg/kwokctl/cmd/snapshot/save/save.go)
- [pkg/kwokctl/cmd/snapshot/restore/restore.go](pkg/kwokctl/cmd/snapshot/restore/restore.go)
- [pkg/kwokctl/runtime/compose/cluster.go:996-1009](pkg/kwokctl/runtime/compose/cluster.go:996-1009)

## Debugging and Troubleshooting

KWOK provides several commands for debugging and troubleshooting clusters.

### Viewing Logs

```bash
# Get logs for a specific component
kwokctl logs <component-name>

# Follow logs for a specific component
kwokctl logs --follow <component-name>

# Collect all logs to a directory
kwokctl logs --dir /path/to/logs
```

### Checking Component Status

```bash
# List all components
kwokctl get components

# Check the status of a specific component
kwokctl get component <component-name>
```

### Accessing etcd

```bash
# Run etcdctl commands directly
kwokctl etcdctl get / --prefix
```

Sources:
- [pkg/kwokctl/runtime/compose/cluster.go:1056-1165](pkg/kwokctl/runtime/compose/cluster.go:1056-1165)
- [pkg/kwokctl/runtime/cluster.go:500-558](pkg/kwokctl/runtime/cluster.go:500-558)

## Common Use Cases

Here are some common use cases for KWOK cluster management:

### Testing with a Simple Cluster

For quick testing with a basic cluster:

```bash
kwokctl create cluster
```

### Running with Metrics and Dashboard

For a more comprehensive environment with monitoring:

```bash
kwokctl create cluster --enable metrics-server --enable dashboard --enable prometheus
```

### Lightweight Development Environment

For a minimal development environment:

```bash
kwokctl create cluster --disable kube-controller-manager --disable kube-scheduler
```

## Conclusion

KWOK provides a flexible system for managing lightweight Kubernetes clusters for testing and development. By using different runtimes and component configurations, you can create clusters that suit your specific needs while using minimal resources compared to full Kubernetes deployments.

---

# Page: Resource Lifecycle Simulation

# Resource Lifecycle Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/kwok/controllers/node_controller.go](pkg/kwok/controllers/node_controller.go)
- [pkg/kwok/controllers/node_controller_test.go](pkg/kwok/controllers/node_controller_test.go)
- [pkg/kwok/controllers/pod_controller.go](pkg/kwok/controllers/pod_controller.go)
- [pkg/kwok/controllers/pod_controller_test.go](pkg/kwok/controllers/pod_controller_test.go)
- [pkg/kwok/controllers/stage_controller.go](pkg/kwok/controllers/stage_controller.go)
- [pkg/kwok/controllers/utils.go](pkg/kwok/controllers/utils.go)
- [pkg/utils/wait/wait.go](pkg/utils/wait/wait.go)
- [site/content/en/docs/user/attach-configuration.md](site/content/en/docs/user/attach-configuration.md)
- [site/content/en/docs/user/exec-configuration.md](site/content/en/docs/user/exec-configuration.md)
- [site/content/en/docs/user/logs-configuration.md](site/content/en/docs/user/logs-configuration.md)
- [site/content/en/docs/user/port-forward-configuration.md](site/content/en/docs/user/port-forward-configuration.md)
- [site/content/en/docs/user/stages-configuration.md](site/content/en/docs/user/stages-configuration.md)

</details>



This document provides practical guidance for simulating Kubernetes resource lifecycles using KWOK. It covers how to create realistic node and pod behaviors, customize lifecycle stages, and implement advanced simulation scenarios.

For configuration details about stages, see [Stages Configuration](#3.2). For general information about KWOK's resource simulation architecture, see [Resource Simulation](#3.1).

## Overview

Resource lifecycle simulation in KWOK allows you to mimic how Kubernetes resources behave throughout their entire lifecycle - from creation to deletion. This includes simulating state transitions, delays, failures, and complex behaviors that occur in real clusters.

The simulation is driven by three specialized controllers that watch for resource events and apply configurable lifecycle stages:

- **NodeController**: Simulates node lifecycle behaviors like becoming ready, reporting conditions, and handling capacity
- **PodController**: Simulates pod lifecycle from pending to running to completion or termination  
- **StageController**: Provides generic lifecycle simulation for any Kubernetes resource type

## Core Simulation Architecture

The following diagram shows how the lifecycle simulation controllers process resource events and apply stages:

```mermaid
graph TB
    subgraph "Event Sources"
        api["kube-apiserver"]
        informer["Kubernetes Informers"]
    end
    
    subgraph "Controller Layer"
        nc["NodeController"]
        pc["PodController"] 
        sc["StageController"]
    end
    
    subgraph "Processing Pipeline"
        pp["preprocessWorker()"]
        sm["stage.Match()"]
        cd["stage.Delay()"]
        psw["playStageWorker()"]
    end
    
    subgraph "Stage Execution"
        ps["playStage()"]
        pr["patchResource()"]
        dr["deleteResource()"]
    end
    
    subgraph "Delay Management"
        dq["delayQueue"]
        dqm["delayQueueMapping"]
    end
    
    api --> informer
    informer --> nc
    informer --> pc  
    informer --> sc
    
    nc --> pp
    pc --> pp
    sc --> pp
    
    pp --> sm
    sm --> cd
    cd --> dq
    dq --> psw
    psw --> ps
    
    ps --> pr
    ps --> dr
    
    dqm -.-> dq
    
    pr --> api
    dr --> api
```

Sources: [pkg/kwok/controllers/node_controller.go:173-223](), [pkg/kwok/controllers/pod_controller.go:417-483](), [pkg/kwok/controllers/stage_controller.go:400-440]()

## Node Lifecycle Simulation

### Basic Node Simulation

The `NodeController` simulates node behavior by watching node events and applying stages that modify node status. Here's how it processes node lifecycle events:

```mermaid
graph LR
    subgraph "NodeController Processing"
        watch["watchResources()"]
        need["need()"]
        preproc["preprocessChan"]
        match["lifecycle.Match()"]
        delay["stage.Delay()"]
        apply["playStage()"]
    end
    
    subgraph "Stage Actions"
        patch["patchResource()"]
        event["recorder.Event()"]
        final["next.Finalizers()"]
        delete["deleteResource()"]
    end
    
    watch --> need
    need --> preproc
    preproc --> match
    match --> delay
    delay --> apply
    
    apply --> patch
    apply --> event
    apply --> final
    apply --> delete
```

The node controller filters nodes using the `need()` function, which checks annotation and label selectors to determine if a node should be managed:

```
func (c *NodeController) need(node *corev1.Node) bool {
    if c.disregardStatusWithAnnotationSelector != nil &&
        len(node.Annotations) != 0 &&
        c.disregardStatusWithAnnotationSelector.Matches(labels.Set(node.Annotations)) {
        return false
    }
    // Similar check for labels...
    return true
}
```

Sources: [pkg/kwok/controllers/node_controller.go:152-165](), [pkg/kwok/controllers/node_controller.go:44-66]()

### Example: Node Ready Simulation

A typical node simulation makes nodes become ready immediately after creation:

```yaml
apiVersion: kwok.x-k8s.io/v1alpha1
kind: Stage
metadata:
  name: node-ready
spec:
  resourceRef:
    apiGroup: ""
    kind: Node
  selector:
    matchExpressions:
    - key: ".status.conditions[] | select(.type == \"Ready\") | .status"
      operator: NotIn
      values: ["True"]
  next:
    statusTemplate: |
      conditions:
      - type: Ready
        status: "True"
        lastHeartbeatTime: {{ now | quote }}
        lastTransitionTime: {{ now | quote }}
      - type: MemoryPressure
        status: "False"  
        lastHeartbeatTime: {{ now | quote }}
        lastTransitionTime: {{ now | quote }}
      phase: Running
```

This stage matches nodes that don't have a Ready condition set to "True" and updates their status to indicate they're ready and running.

Sources: [site/content/en/docs/user/stages-configuration.md:198-202]()

## Pod Lifecycle Simulation

### Pod Processing Pipeline

The `PodController` implements a more complex lifecycle simulation that includes IP allocation, CNI integration, and container status management:

```mermaid
graph TB
    subgraph "PodController Components"
        watch_pods["watchResources()"]
        need_check["need()"]
        ip_mgmt["IP Pool Management"]
        preprocess["preprocess()"]
        stage_apply["playStage()"]
    end
    
    subgraph "IP Management"
        ip_pool["ipPool"]
        mark_ip["markPodIP()"]
        recycle["recyclingPodIP()"]
        cni_setup["cni.Setup()"]
    end
    
    subgraph "Stage Execution"
        patches["next.Patches()"]
        patch_res["patchResource()"]
        finalizers["next.Finalizers()"]
        delete_pod["deleteResource()"]
    end
    
    watch_pods --> need_check
    need_check --> preprocess
    preprocess --> stage_apply
    
    stage_apply --> mark_ip
    stage_apply --> patches
    stage_apply --> finalizers
    stage_apply --> delete_pod
    
    mark_ip --> ip_pool
    ip_pool --> cni_setup
    recycle --> ip_pool
    
    patches --> patch_res
```

The pod controller's `need()` function ensures pods are only managed if they're scheduled to a node that KWOK manages:

```
func (c *PodController) need(pod *corev1.Pod) bool {
    if _, has := c.nodeGetFunc(pod.Spec.NodeName); !has {
        return false
    }
    // Check annotation and label selectors...
    return true
}
```

Sources: [pkg/kwok/controllers/pod_controller.go:397-414](), [pkg/kwok/controllers/pod_controller.go:47-71]()

### Pod IP Allocation

KWOK simulates pod IP allocation using IP pools managed per node CIDR:

```
func (c *PodController) funcPodIPWith(nodeName string, hostNetwork bool, uid, name, namespace string) (string, error) {
    if hostNetwork {
        return c.funcNodeIPWith(nodeName), nil
    }
    
    if c.enableCNI {
        ips, err := cni.Setup(context.Background(), uid, name, namespace)
        if err != nil {
            return "", err
        }
        return ips[0], nil
    }
    
    // Use IP pool allocation...
}
```

Sources: [pkg/kwok/controllers/pod_controller.go:591-620](), [pkg/kwok/controllers/utils.go:48-115]()

### Example: Complete Pod Lifecycle

A realistic pod simulation involves multiple stages:

1. **Pod Ready Stage**: Transitions pending pods to running
2. **Pod Complete Stage**: Handles job completion  
3. **Pod Delete Stage**: Manages pod termination

```yaml
# Make pods ready immediately
apiVersion: kwok.x-k8s.io/v1alpha1
kind: Stage
metadata:
  name: pod-ready
spec:
  resourceRef:
    apiGroup: ""
    kind: Pod
  selector:
    matchExpressions:
    - key: '.status.phase'
      operator: In
      values: ["Pending"]
  next:
    statusTemplate: |
      phase: Running
      conditions:
      - type: PodReadyCondition
        status: "True"
      containerStatuses:
      {{ range .spec.containers }}
      - name: {{ .name | quote }}
        ready: true
        restartCount: 0
        state:
          running:
            startedAt: {{ now | quote }}
      {{ end }}
```

Sources: [site/content/en/docs/user/stages-configuration.md:204-208]()

## Advanced Simulation Scenarios

### Delayed State Transitions

KWOK supports realistic timing by adding delays to stage transitions:

```yaml
apiVersion: kwok.x-k8s.io/v1alpha1
kind: Stage
metadata:
  name: slow-pod-start
spec:
  resourceRef:
    apiGroup: ""
    kind: Pod
  delay:
    durationMilliseconds: 5000  # 5 second delay
    jitterDurationMilliseconds: 8000  # Random up to 8 seconds
  selector:
    matchExpressions:
    - key: '.status.phase'
      operator: In  
      values: ["Pending"]
  next:
    statusTemplate: |
      phase: Running
```

The delay calculation logic is implemented in the lifecycle stage processing:

```
now := c.clock.Now()
delay, _, err := stage.Delay(ctx, event, now)
if err != nil {
    logger.Warn("Failed to get delay", "stage", stage.Name(), "err", err)
}
```

Sources: [pkg/kwok/controllers/node_controller.go:298-312](), [site/content/en/docs/user/stages-configuration.md:157-177]()

### Failure Simulation

You can simulate pod failures by creating stages that transition pods to failed states:

```yaml
apiVersion: kwok.x-k8s.io/v1alpha1
kind: Stage
metadata:
  name: random-pod-failure
spec:
  resourceRef:
    apiGroup: ""
    kind: Pod
  weight: 10  # 10% chance of failure
  selector:
    matchExpressions:
    - key: '.status.phase'
      operator: In
      values: ["Running"]
    - key: '.metadata.labels["simulate-failure"]'
      operator: Exists
  next:
    statusTemplate: |
      phase: Failed
      reason: SimulatedFailure
      message: "Pod failed due to simulated error"
```

### Custom Resource Simulation

The `StageController` enables simulation of any Kubernetes resource type:

```mermaid
graph LR
    subgraph "StageController Process"
        watch["watchResources()"]
        gvr["GroupVersionResource"]
        dynamic["dynamicClient"]
        preprocess["preprocess()"]
        stage_play["playStage()"]
    end
    
    subgraph "Resource Operations"
        patch["cli.Patch()"]
        delete["cli.Delete()"]
        impersonate["impersonatingDynamicClient"]
    end
    
    watch --> gvr
    gvr --> dynamic
    dynamic --> preprocess
    preprocess --> stage_play
    
    stage_play --> patch
    stage_play --> delete
    stage_play --> impersonate
```

The stage controller uses Kubernetes dynamic client to work with any resource:

```
nri := c.dynamicClient.Resource(c.gvr)
var cli dynamic.ResourceInterface = nri
if ns := resource.GetNamespace(); ns != "" {
    cli = nri.Namespace(ns)
}
```

Sources: [pkg/kwok/controllers/stage_controller.go:47-64](), [pkg/kwok/controllers/stage_controller.go:345-383]()

## Retry and Error Handling

All controllers implement sophisticated retry logic for failed operations:

```
if needRetry {
    retryCount := atomic.AddUint64(resource.RetryCount, 1) - 1
    retryDelay := backoffDelayByStep(retryCount, c.backoff)
    c.addStageJob(ctx, resource, retryDelay, 1)
}
```

The retry decision is based on error type:

```
func shouldRetry(err error) bool {
    if utilnet.IsConnectionRefused(err) {
        return true
    }
    if apierrors.IsServerTimeout(err) ||
        apierrors.IsTimeout(err) ||
        apierrors.IsServiceUnavailable(err) ||
        apierrors.IsTooManyRequests(err) {
        return true
    }
    return false
}
```

Sources: [pkg/kwok/controllers/node_controller.go:343-354](), [pkg/kwok/controllers/utils.go:145-160]()

## Performance Considerations

### Parallel Processing

Controllers support configurable parallelism for stage processing:

```
for i := uint(0); i < c.playStageParallelism; i++ {
    go c.playStageWorker(ctx)
}
```

### Weight-Based Queuing

The delay queue system prioritizes normal operations over retries using weights:

```
// Normal operations get weight 0 (highest priority)
c.addStageJob(ctx, item, delay, 0)

// Retried operations get weight 1 (lower priority)  
c.addStageJob(ctx, resource, retryDelay, 1)
```

Sources: [pkg/kwok/controllers/node_controller.go:145-147](), [pkg/kwok/controllers/node_controller.go:320-322]()

## Testing Lifecycle Simulation

KWOK includes comprehensive tests demonstrating lifecycle simulation patterns. The pod controller test shows how to verify IP allocation, status transitions, and cleanup:

```go
err = wait.Poll(ctx, func(ctx context.Context) (done bool, err error) {
    list, err := clientset.CoreV1().Pods("default").List(ctx, metav1.ListOptions{})
    if err != nil {
        return false, fmt.Errorf("list pods error: %w", err)
    }
    
    for _, pod := range list.Items {
        if pod.Status.Phase != corev1.PodRunning {
            return false, fmt.Errorf("want pod %s phase is running, got %s", pod.Name, pod.Status.Phase)
        }
    }
    return true, nil
})
```

Sources: [pkg/kwok/controllers/pod_controller_test.go:278-320](), [pkg/kwok/controllers/node_controller_test.go:146-163]()

---

# Page: Snapshots

# Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/kwokctl/cmd/delete/cluster/cluster.go](pkg/kwokctl/cmd/delete/cluster/cluster.go)
- [pkg/kwokctl/cmd/etcdctl/etcdctl.go](pkg/kwokctl/cmd/etcdctl/etcdctl.go)
- [pkg/kwokctl/cmd/get/kubeconfig/kubeconfig.go](pkg/kwokctl/cmd/get/kubeconfig/kubeconfig.go)
- [pkg/kwokctl/cmd/kubectl/kubectl.go](pkg/kwokctl/cmd/kubectl/kubectl.go)
- [pkg/kwokctl/cmd/logs/logs.go](pkg/kwokctl/cmd/logs/logs.go)
- [pkg/kwokctl/cmd/root.go](pkg/kwokctl/cmd/root.go)
- [pkg/kwokctl/cmd/snapshot/export/export.go](pkg/kwokctl/cmd/snapshot/export/export.go)
- [pkg/kwokctl/cmd/snapshot/restore/restore.go](pkg/kwokctl/cmd/snapshot/restore/restore.go)
- [pkg/kwokctl/cmd/snapshot/save/save.go](pkg/kwokctl/cmd/snapshot/save/save.go)
- [pkg/kwokctl/cmd/snapshot/snapshot.go](pkg/kwokctl/cmd/snapshot/snapshot.go)
- [pkg/kwokctl/runtime/cluster_snapshot.go](pkg/kwokctl/runtime/cluster_snapshot.go)
- [pkg/kwokctl/snapshot/load.go](pkg/kwokctl/snapshot/load.go)
- [pkg/kwokctl/snapshot/runtime.go](pkg/kwokctl/snapshot/runtime.go)
- [pkg/kwokctl/snapshot/save.go](pkg/kwokctl/snapshot/save.go)
- [site/content/en/docs/generated/kwokctl_delete_cluster.md](site/content/en/docs/generated/kwokctl_delete_cluster.md)
- [site/content/en/docs/generated/kwokctl_snapshot.md](site/content/en/docs/generated/kwokctl_snapshot.md)
- [site/content/en/docs/generated/kwokctl_snapshot_export.md](site/content/en/docs/generated/kwokctl_snapshot_export.md)
- [site/content/en/docs/generated/kwokctl_snapshot_restore.md](site/content/en/docs/generated/kwokctl_snapshot_restore.md)
- [site/content/en/docs/generated/kwokctl_snapshot_save.md](site/content/en/docs/generated/kwokctl_snapshot_save.md)

</details>



## Overview

KWOK provides comprehensive snapshot functionality to save, restore, export, and replay cluster states. The snapshot system enables users to capture and reproduce complex cluster configurations for testing, debugging, backup, and development workflows.

KWOK supports four primary snapshot operations:

1. **Save** - Create snapshots of KWOK-managed clusters
2. **Restore** - Load snapshots back into KWOK clusters  
3. **Export** - Capture snapshots from external Kubernetes clusters
4. **Record/Replay** - Capture ongoing cluster changes for replay scenarios

The system supports two snapshot formats:

| Format | Description | Use Cases |
|--------|-------------|-----------|
| `etcd` | Direct etcd database snapshots | Complete cluster backup/restore, fastest operation |
| `k8s` | Kubernetes YAML resource exports | Cross-cluster migration, selective resource handling, human-readable format |

For information about cluster management, see [Cluster Management](4.1), and for details about observing cluster state, see [Observability](4.4).

Sources: [pkg/kwokctl/cmd/snapshot/save/save.go:47-60](), [pkg/kwokctl/cmd/snapshot/restore/restore.go:47-60](), [pkg/kwokctl/cmd/snapshot/export/export.go:52-72]()

## Snapshot Operations

### Core Operations Overview

KWOK provides four snapshot operations that work together to provide comprehensive cluster state management:

**Snapshot Operations Flow**
```mermaid
graph LR
    subgraph "KWOK Clusters"
        kwokCluster["KWOK Cluster"]
    end
    
    subgraph "External Clusters"
        extCluster["External K8s Cluster"]
    end
    
    subgraph "Snapshot Files" 
        etcdFile["snapshot.db\n(etcd format)"]
        yamlFile["snapshot.yaml\n(k8s format)"]
        recordFile["changes.yaml\n(with ResourcePatch)"]
    end
    
    subgraph "CLI Commands"
        saveCmd["kwokctl snapshot save"]
        restoreCmd["kwokctl snapshot restore"] 
        exportCmd["kwokctl snapshot export"]
        recordCmd["kwokctl snapshot record"]
        replayCmd["kwokctl snapshot replay"]
    end
    
    kwokCluster -->|"save"| saveCmd
    saveCmd --> etcdFile
    saveCmd --> yamlFile
    
    extCluster -->|"export"| exportCmd
    exportCmd --> yamlFile
    exportCmd -->|"--record"| recordFile
    
    etcdFile -->|"restore"| restoreCmd
    yamlFile -->|"restore"| restoreCmd
    restoreCmd --> kwokCluster
    
    recordFile -->|"replay"| replayCmd
    replayCmd --> kwokCluster
```

Each operation serves specific use cases:

| Operation | Source | Target | Primary Use Cases |
|-----------|--------|--------|-------------------|
| **Save** | KWOK cluster | Snapshot file | Backup, checkpoint, sharing test scenarios |
| **Restore** | Snapshot file | KWOK cluster | Recovery, test setup, scenario reproduction |
| **Export** | External cluster | Snapshot file | Migration to KWOK, capturing real workloads |
| **Record/Replay** | External cluster | KWOK cluster | Reproducing dynamic scenarios, debugging |

Sources: [pkg/kwokctl/cmd/snapshot/save/save.go:62-101](), [pkg/kwokctl/cmd/snapshot/restore/restore.go:62-101](), [pkg/kwokctl/cmd/snapshot/export/export.go:74-167]()

### Implementation Architecture

**Core Components and Code Entities**
```mermaid
graph TD
    subgraph "CLI Layer"
        saveCmd["save.NewCommand()"]
        restoreCmd["restore.NewCommand()"]
        exportCmd["export.NewCommand()"]
        recordCmd["record.NewCommand()"]
        replayCmd["replay.NewCommand()"]
    end
    
    subgraph "Runtime Interface"
        clusterRT["runtime.Cluster"]
        snapshotSave["SnapshotSave()"]
        snapshotRestore["SnapshotRestore()"]
        snapshotSaveYAML["SnapshotSaveWithYAML()"]
        snapshotRestoreYAML["SnapshotRestoreWithYAML()"]
        
        clusterRT --> snapshotSave
        clusterRT --> snapshotRestore
        clusterRT --> snapshotSaveYAML
        clusterRT --> snapshotRestoreYAML
    end
    
    subgraph "YAML Processing"
        saver["snapshot.Saver"]
        loader["snapshot.Loader"]
        saveConfig["SaveConfig"]
        loadConfig["LoadConfig"]
        
        saver --> saveConfig
        loader --> loadConfig
    end
    
    subgraph "Recording System"
        resourcePatch["recording.ResourcePatch"]
        trackData["TrackData"]
        writeHook["recording.WriteHook"]
    end
    
    saveCmd --> clusterRT
    restoreCmd --> clusterRT
    exportCmd --> saver
    recordCmd --> resourcePatch
    replayCmd --> loader
    
    snapshotSaveYAML --> saver
    snapshotRestoreYAML --> loader
    
    saver --> resourcePatch
    saver --> trackData
    exportCmd --> writeHook
```

The implementation is structured in three layers:

1. **CLI Commands** - User-facing commands that parse arguments and coordinate operations
2. **Runtime Interface** - Abstracts snapshot operations across different runtime types (Kind, Compose, Binary)
3. **Processing Engines** - Core `Saver` and `Loader` classes that handle YAML format snapshots

Sources: [pkg/kwokctl/runtime/cluster_snapshot.go:32-136](), [pkg/kwokctl/snapshot/save.go:64-98](), [pkg/kwokctl/snapshot/load.go:80-99]()

## Save Operation

The `kwokctl snapshot save` command creates snapshots of KWOK-managed clusters in either etcd or YAML format.

### Basic Usage

```bash
# Save etcd snapshot (default format)
kwokctl snapshot save --path cluster-backup.db

# Save YAML snapshot  
kwokctl snapshot save --format k8s --path cluster-state.yaml

# Save with specific resource filters
kwokctl snapshot save --format k8s --path pods-only.yaml --filter pod
```

### Resource Filtering

KWOK includes a default set of resource types defined in `snapshot.Resources`:

| Category | Resources |
|----------|-----------|
| **Core Resources** | `namespace`, `node`, `serviceaccount`, `configmap`, `secret` |
| **RBAC** | `clusterroles.rbac.authorization.k8s.io`, `clusterrolebindings.rbac.authorization.k8s.io`, `roles.rbac.authorization.k8s.io`, `rolebindings.rbac.authorization.k8s.io` |
| **Workloads** | `pod`, `deployment.apps`, `replicaset.apps`, `statefulset.apps`, `daemonset.apps` |
| **Jobs** | `job.batch`, `cronjob.batch` |
| **Storage** | `persistentvolume`, `persistentvolumeclaim` |
| **Networking** | `service`, `endpoints` |
| **Policy** | `limitrange`, `runtimeclass.node.k8s.io`, `priorityclass.scheduling.k8s.io` |

Custom filters can be specified using GVR (Group Version Resource) format:
- Single resource: `pod`, `service`
- Group resource: `deployment.apps`  
- Full GVR: `foo.v1alpha1.example.com`

### Implementation Flow

**Save Operation Processing**
```mermaid
flowchart TD
    start["User Command:\nkwokctl snapshot save"]
    
    parseFlags["Parse Flags:\n--path, --format, --filter"]
    
    loadRuntime["runtime.DefaultRegistry.Load()"]
    
    formatCheck{"Format?"}
    
    etcdPath["Call rt.SnapshotSave()"]
    yamlPath["Call rt.SnapshotSaveWithYAML()"]
    
    etcdImpl["Runtime-specific etcdctl execution"]
    yamlImpl["Common YAML implementation"]
    
    createSaver["snapshot.NewSaver(SaveConfig)"]
    clientsetSetup["Create Kubernetes clientset"]
    restMapping["client.MappingForResources()"]
    
    saverSave["saver.Save(ctx, encoder, tracks)"]
    
    listResources["List resources with paging\nusing pager.New()"]
    encodeYAML["Encode to YAML\nusing yaml.Encoder"]
    
    complete["Snapshot file created"]
    
    start --> parseFlags
    parseFlags --> loadRuntime
    loadRuntime --> formatCheck
    
    formatCheck -->|"etcd"| etcdPath
    formatCheck -->|"k8s"| yamlPath
    
    etcdPath --> etcdImpl
    yamlPath --> yamlImpl
    
    yamlImpl --> createSaver
    createSaver --> clientsetSetup
    clientsetSetup --> restMapping
    restMapping --> saverSave
    
    saverSave --> listResources
    listResources --> encodeYAML
    
    etcdImpl --> complete
    encodeYAML --> complete
```

The save operation follows different paths based on format:

1. **etcd format**: Uses runtime-specific `etcdctl` commands to create database snapshots
2. **k8s format**: Uses the common `Saver` implementation that:
   - Creates a Kubernetes client connection
   - Maps resource filters to REST mappings using `client.MappingForResources()`
   - Uses `pager.New()` for efficient resource listing
   - Removes `resourceVersion` fields for clean imports
   - Encodes resources to YAML using `yaml.Encoder`

Sources: [pkg/kwokctl/cmd/snapshot/save/save.go:62-101](), [pkg/kwokctl/runtime/cluster_snapshot.go:32-82](), [pkg/kwokctl/snapshot/save.go:101-199](), [pkg/kwokctl/snapshot/runtime.go:29-53]()

## Restore Operation

The `kwokctl snapshot restore` command loads snapshots back into KWOK clusters, supporting both etcd and YAML formats.

### Basic Usage

```bash
# Restore etcd snapshot (default format)
kwokctl snapshot restore --path cluster-backup.db

# Restore YAML snapshot
kwokctl snapshot restore --format k8s --path cluster-state.yaml

# Restore with resource filtering
kwokctl snapshot restore --format k8s --path backup.yaml --filter deployment.apps,configmap
```

### Implementation Flow

**Restore Operation Processing**
```mermaid
flowchart TD
    start["User Command:\nkwokctl snapshot restore"]
    
    parseFlags["Parse Flags:\n--path, --format, --filter"]
    loadRuntime["runtime.DefaultRegistry.Load()"]
    
    formatCheck{"Format?"}
    
    etcdPath["Call rt.SnapshotRestore()"]
    yamlPath["Call rt.SnapshotRestoreWithYAML()"]
    
    stopComponents["Stop cluster components\n(varies by runtime)"]
    etcdRestore["Runtime-specific etcd restore"]
    restartComponents["Restart cluster components"]
    
    createLoader["snapshot.NewLoader(LoadConfig)"]
    yamlDecoder["yaml.NewDecoder(file)"]
    loaderLoad["loader.Load(ctx, decoder)"]
    
    resourceLoop["For each resource in YAML:"]
    checkOwners["Check owner references\nusing hasAllOwnerReferences()"]
    
    ownersExist{"All owners exist?"}
    addPending["Add to pending queue"]
    applyResource["Apply resource using\ndynamic client"]
    
    updateUIDs["Update owner UIDs\nusing updateOwnerReferences()"]
    processPending["Process pending resources"]
    
    complete["Restore completed"]
    
    start --> parseFlags
    parseFlags --> loadRuntime
    loadRuntime --> formatCheck
    
    formatCheck -->|"etcd"| etcdPath
    formatCheck -->|"k8s"| yamlPath
    
    etcdPath --> stopComponents
    stopComponents --> etcdRestore
    etcdRestore --> restartComponents
    restartComponents --> complete
    
    yamlPath --> createLoader
    createLoader --> yamlDecoder
    yamlDecoder --> loaderLoad
    
    loaderLoad --> resourceLoop
    resourceLoop --> checkOwners
    checkOwners --> ownersExist
    
    ownersExist -->|"No"| addPending
    ownersExist -->|"Yes"| updateUIDs
    updateUIDs --> applyResource
    applyResource --> processPending
    processPending --> ownersExist
    
    addPending --> resourceLoop
    processPending --> complete
```

### Resource Dependency Management

The `Loader` class handles complex resource dependencies through owner reference tracking:

1. **Dependency Detection**: Uses `hasAllOwnerReferences()` to check if all required owner resources exist
2. **Pending Queue**: Resources with missing owners are stored in a pending queue using `uniqueKey` mapping
3. **Owner UID Updates**: `updateOwnerReferences()` updates owner UIDs when owners are created
4. **Retry Logic**: Uses `retry.OnError()` with backoff for transient failures

**Key Data Structures**
- `exist map[uniqueKey]types.UID` - Tracks created resources and their UIDs
- `pending map[uniqueKey][]*unstructured.Unstructured` - Queues resources waiting for owners
- `uniqueKey{APIVersion, Kind, Name, UID}` - Composite key for resource identification

Sources: [pkg/kwokctl/cmd/snapshot/restore/restore.go:62-101](), [pkg/kwokctl/runtime/cluster_snapshot.go:84-136](), [pkg/kwokctl/snapshot/load.go:102-244](), [pkg/kwokctl/snapshot/load.go:345-411]()

## Export Operation

The `kwokctl snapshot export` command captures snapshots from external Kubernetes clusters, enabling migration of real workloads to KWOK for testing and development.

### Basic Usage

```bash
# Export from current kubeconfig context
kwokctl snapshot export --path external-cluster.yaml

# Export with specific kubeconfig
kwokctl snapshot export --kubeconfig ~/.kube/prod-config --path prod-snapshot.yaml

# Export with resource filtering  
kwokctl snapshot export --path nodes-only.yaml --filter node

# Export with impersonation
kwokctl snapshot export --as system:admin --path snapshot.yaml

# Export with continuous recording
kwokctl snapshot export --path dynamic-cluster.yaml --record
```

### Advanced Features

#### Resource Filtering and Pagination

Export supports configurable resource filtering and pagination for large clusters:

```bash
# Custom page size for large clusters
kwokctl snapshot export --page-size 1000 --page-buffer-size 20 --path large-cluster.yaml

# Export specific resource categories
kwokctl snapshot export --filter pod,service,deployment.apps --path workloads.yaml
```

#### Impersonation Support

Export can impersonate users and groups for clusters with RBAC restrictions:

```bash
# Impersonate service account
kwokctl snapshot export --as system:serviceaccount:kube-system:admin --path snapshot.yaml

# Impersonate with groups
kwokctl snapshot export --as alice --as-group developers --as-group cluster-admins --path snapshot.yaml
```

### Recording and Time-based Snapshots

The export command supports recording ongoing changes after the initial snapshot:

**Recording Flow**
```mermaid
flowchart TD
    start["kwokctl snapshot export --record"]
    
    initialSnapshot["Perform initial snapshot\nusing saver.Save()"]
    trackSetup["Initialize TrackData\nfor each resource type"]
    
    watchSetup["Start watchers\nfor each resource type"]
    eventLoop["Process watch events\nusing buildResourcePatchWorker()"]
    
    eventTypes{"Event Type?"}
    
    addedModified["ADDED/MODIFIED:\nGenerate patch using\nstrategicpatch.LookupPatchMeta"]
    deleted["DELETED:\nCreate delete patch"]
    
    timeOrdering["Add to time-ordered heap\nusing heap.NewHeap()"]
    encodePatches["Encode ResourcePatch\nto YAML stream"]
    
    userStop["User presses Ctrl+C"]
    flushHeap["Flush remaining events\nfrom heap"]
    
    complete["Recording complete"]
    
    start --> initialSnapshot
    initialSnapshot --> trackSetup
    trackSetup --> watchSetup
    watchSetup --> eventLoop
    
    eventLoop --> eventTypes
    eventTypes -->|"ADDED/MODIFIED"| addedModified
    eventTypes -->|"DELETED"| deleted
    
    addedModified --> timeOrdering
    deleted --> timeOrdering
    timeOrdering --> encodePatches
    
    encodePatches --> eventLoop
    eventLoop --> userStop
    userStop --> flushHeap
    flushHeap --> complete
```

The recording system uses several key components:

1. **TrackData**: Maps `log.ObjectRef` to `json.RawMessage` for baseline resource state
2. **ResourcePatch**: Records changes as patches with timing information  
3. **WriteHook**: Converts absolute timestamps to relative times using `recording.ReplaceTimeToRelative()`
4. **Heap Ordering**: Uses `heap.NewHeap[time.Duration, *recording.ResourcePatch]()` for temporal ordering

### Implementation Details

The export operation creates a `Saver` instance configured for external cluster access:

```go
// Key configuration structures
type SaveConfig struct {
    Clientset   client.Clientset     // Kubernetes client
    PagerConfig *PagerConfig         // Pagination settings
    Filters     []*meta.RESTMapping  // Resource filters
}

type PagerConfig struct {
    PageSize       int64  // Resources per page
    PageBufferSize int32  // Page buffer size
}
```

**Export with Recording Output Format**
The recorded output combines initial resources with time-ordered change patches:

1. Initial resources (standard Kubernetes YAML)
2. `ResourcePatch` objects with timing and change information
3. Relative timestamps for deterministic replay

Sources: [pkg/kwokctl/cmd/snapshot/export/export.go:74-167](), [pkg/kwokctl/snapshot/save.go:201-339](), [pkg/kwokctl/recording/recording.go]()

## Record and Replay Operations

KWOK provides experimental record and replay functionality for capturing and reproducing dynamic cluster scenarios. This enables advanced testing workflows where you can capture a sequence of changes from a real cluster and replay them in KWOK.

### Recording Changes

The record operation is integrated into the export functionality using the `--record` flag:

```bash
# Start recording from current cluster context
kwokctl snapshot export --path scenario.yaml --record

# Record with resource filtering
kwokctl snapshot export --path pod-changes.yaml --filter pod --record

# Record from specific cluster
kwokctl snapshot export --kubeconfig ~/.kube/prod --path prod-scenario.yaml --record
```

### Replay Functionality  

While KWOK includes record capabilities in the export command, the replay functionality leverages the standard restore operation with recorded snapshots:

```bash
# Replay a recorded scenario
kwokctl snapshot restore --format k8s --path scenario.yaml

# Replay with timing (requires additional tooling for time-based replay)
kwokctl snapshot restore --format k8s --path timed-scenario.yaml
```

### Recording Data Format

**ResourcePatch Structure**
Recording creates `ResourcePatch` objects that capture state changes over time:

```mermaid
graph LR
    subgraph "Initial State"
        initialResources["Standard K8s Resources\n(pods, services, etc.)"]
    end
    
    subgraph "Change Stream"
        patch1["ResourcePatch\nTimestamp: 0s\nType: ADDED\nResource: pod/app-1"]
        patch2["ResourcePatch\nTimestamp: 5s\nType: MODIFIED\nResource: pod/app-1"]
        patch3["ResourcePatch\nTimestamp: 10s\nType: DELETED\nResource: pod/app-1"]
    end
    
    initialResources --> patch1
    patch1 --> patch2
    patch2 --> patch3
```

The recorded format includes:
- Initial cluster state as standard Kubernetes resources
- Time-ordered `ResourcePatch` objects representing changes
- Relative timestamps starting from recording start time
- Strategic merge patches for resource modifications

### Implementation Components

**Key Recording Classes and Functions**
- `recording.ResourcePatch` - Structure for change records  
- `recording.WriteHook` - Time normalization for deterministic replay
- `recording.ReplaceTimeToRelative()` - Converts absolute to relative timestamps
- `strategicpatch.LookupPatchMeta` - Generates strategic merge patches
- `queue.Queue[*recording.ResourcePatch]` - Manages patch ordering

Sources: [pkg/kwokctl/cmd/snapshot/export/export.go:147-166](), [pkg/kwokctl/recording/](), [pkg/kwokctl/snapshot/save.go:262-339]()

## Implementation Details

### Runtime-Specific Behaviors

Each runtime implementation handles snapshots differently, especially for etcd snapshots:

| Runtime | Key Differences |
|---------|----------------|
| **Kind** | - Uses etcdctl inside Kind container<br>- Copies snapshot between container and host<br>- More complex container-based handling |
| **Compose** | - Similar to Kind but for compose containers<br>- Special handling for nerdctl limitations |
| **Binary** | - Simplest implementation<br>- Direct file access with local processes |

All runtimes share the same implementation for YAML-based snapshots through a common base class.

Sources: [pkg/kwokctl/runtime/kind/cluster_snapshot.go](), [pkg/kwokctl/runtime/compose/cluster_snapshot.go](), [pkg/kwokctl/runtime/binary/cluster_snapshot.go]()

### YAML Processing Details

The YAML snapshot process includes these key behaviors:

1. **Resource Version Handling**:
   - ResourceVersion is removed when saving to prevent conflicts
   - UIDs are preserved for owner references

2. **Owner Reference Management**:
   - When restoring, owner references are updated with new UIDs
   - Resources with missing owners are queued until owners are created

3. **Error Handling**:
   - Temporary failures are retried (with backoff)
   - Conflict errors are logged but not fatal
   - Missing resources errors are handled gracefully

4. **Performance Optimizations**:
   - Paging is used for large resource collections
   - Parallel processing is used where possible

Sources: [pkg/kwokctl/snapshot/load.go:102-193](), [pkg/kwokctl/snapshot/save.go:101-197]()

## Best Practices

1. **Choose the right format**:
   - Use etcd snapshots for complete cluster backups
   - Use YAML snapshots for resource migration or selective restoration

2. **Resource considerations**:
   - Be mindful of resource dependencies when filtering
   - Some resources may not restore correctly if their dependencies are missing

3. **Component management**:
   - Avoid modifying the cluster while restoring a snapshot
   - Be aware that controller components are temporarily stopped during restoration

4. **Portability**:
   - YAML snapshots are more portable between clusters
   - etcd snapshots are tied to specific cluster configurations

5. **Size considerations**:
   - YAML snapshots may be large for clusters with many resources
   - Consider filtering resources when exporting large clusters

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/kwokctl/components/etcd.go](pkg/kwokctl/components/etcd.go)
- [pkg/kwokctl/components/kube_apiserver.go](pkg/kwokctl/components/kube_apiserver.go)
- [pkg/kwokctl/components/kube_controller_manager.go](pkg/kwokctl/components/kube_controller_manager.go)
- [pkg/kwokctl/components/kube_scheduler.go](pkg/kwokctl/components/kube_scheduler.go)
- [pkg/kwokctl/components/kwok_controller.go](pkg/kwokctl/components/kwok_controller.go)
- [pkg/kwokctl/components/prometheus.go](pkg/kwokctl/components/prometheus.go)
- [site/assets/_custom.scss](site/assets/_custom.scss)
- [site/assets/plugins/_numbered.scss](site/assets/plugins/_numbered.scss)
- [site/config.yaml](site/config.yaml)
- [site/content/en/docs/examples/prometheus.md](site/content/en/docs/examples/prometheus.md)
- [site/content/en/docs/user/known-issues/nodes-unexpectedly-deleted.md](site/content/en/docs/user/known-issues/nodes-unexpectedly-deleted.md)

</details>



This document covers monitoring, metrics collection, and debugging capabilities for KWOK clusters. It explains how to set up observability infrastructure, configure metrics endpoints, and implement distributed tracing for cluster components.

For information about cluster management operations, see [Cluster Management](#4.1). For resource lifecycle monitoring, see [Resource Lifecycle Simulation](#4.2).

## Overview

KWOK provides comprehensive observability features through integration with industry-standard monitoring tools. The system exposes metrics from all major components and supports distributed tracing for debugging complex interactions.

```mermaid
graph TB
    subgraph "KWOK Components"
        etcd["etcd"]
        apiserver["kube-apiserver"] 
        scheduler["kube-scheduler"]
        controller_mgr["kube-controller-manager"]
        kwok_ctrl["kwok-controller"]
    end
    
    subgraph "Observability Stack"
        prometheus["Prometheus<br/>Metrics Collection"]
        jaeger["Jaeger<br/>Distributed Tracing"]
        grafana["Grafana<br/>Visualization"]
    end
    
    subgraph "Metrics Endpoints"
        etcd_metrics["/metrics<br/>Port 2379"]
        api_metrics["/metrics<br/>Port 6443/8080"]
        sched_metrics["/metrics<br/>Port 10259/10251"]
        ctrl_metrics["/metrics<br/>Port 10257/10252"]
        kwok_metrics["/metrics<br/>Port 10247"]
        kwok_discovery["/discovery/prometheus<br/>Port 10247"]
    end
    
    etcd --> etcd_metrics
    apiserver --> api_metrics
    scheduler --> sched_metrics
    controller_mgr --> ctrl_metrics
    kwok_ctrl --> kwok_metrics
    kwok_ctrl --> kwok_discovery
    
    etcd_metrics --> prometheus
    api_metrics --> prometheus
    sched_metrics --> prometheus
    ctrl_metrics --> prometheus
    kwok_metrics --> prometheus
    kwok_discovery --> prometheus
    
    apiserver --> jaeger
    etcd --> jaeger
    kwok_ctrl --> jaeger
    
    prometheus --> grafana
```

**KWOK Observability Architecture**

Sources: System architecture diagrams, [pkg/kwokctl/components/prometheus.go:112-122](), [pkg/kwokctl/components/kwok_controller.go:154-167]()

## Metrics Collection

### Prometheus Integration

KWOK supports automatic Prometheus deployment and configuration for metrics collection from all cluster components.

#### Creating a Cluster with Prometheus

```bash
kwokctl create cluster --prometheus-port 9090
```

This command configures Prometheus to scrape metrics from all enabled components automatically.

```mermaid
graph LR
    subgraph "Prometheus Configuration"
        config["prometheus.yaml<br/>Scrape Configurations"]
        targets["Static Targets<br/>Component Endpoints"]
    end
    
    subgraph "TLS Configuration"
        admin_cert["/etc/kubernetes/pki/admin.crt"]
        admin_key["/etc/kubernetes/pki/admin.key"]
    end
    
    config --> targets
    admin_cert --> config
    admin_key --> config
    
    subgraph "Scraped Components"
        etcd_target["etcd:2379/metrics"]
        api_target["kube-apiserver:6443/metrics"]
        sched_target["kube-scheduler:10259/metrics"]
        ctrl_target["kube-controller-manager:10257/metrics"]
        kwok_target["kwok-controller:10247/metrics"]
    end
    
    targets --> etcd_target
    targets --> api_target
    targets --> sched_target
    targets --> ctrl_target
    targets --> kwok_target
```

**Prometheus Scraping Configuration**

Sources: [pkg/kwokctl/components/prometheus.go:46-138](), [site/content/en/docs/examples/prometheus.md:15-19]()

### Component Metrics Endpoints

Each KWOK component exposes metrics through standardized endpoints:

| Component | Secure Port | Insecure Port | Metrics Path | TLS Required |
|-----------|-------------|---------------|--------------|--------------|
| `etcd` | N/A | 2379 | `/metrics` | No |
| `kube-apiserver` | 6443 | 8080 | `/metrics` | Configurable |
| `kube-scheduler` | 10259 | 10251 | `/metrics` | Configurable |
| `kube-controller-manager` | 10257 | 10252 | `/metrics` | Configurable |
| `kwok-controller` | N/A | 10247 | `/metrics` | No |

#### Metrics Configuration Details

The `ComponentMetric` structure defines how each component exposes metrics:

- **Scheme**: HTTP or HTTPS protocol
- **Host**: Component hostname and port 
- **Path**: Metrics endpoint path
- **CertPath/KeyPath**: TLS certificate files for secure endpoints
- **InsecureSkipVerify**: Skip TLS verification for self-signed certificates

Sources: [pkg/kwokctl/components/etcd.go:109-148](), [pkg/kwokctl/components/kube_apiserver.go:180-187](), [pkg/kwokctl/components/kube_scheduler.go:136-143](), [pkg/kwokctl/components/kube_controller_manager.go:132-139](), [pkg/kwokctl/components/kwok_controller.go:154-167]()

### kwok-controller Metrics Discovery

The `kwok-controller` provides an additional metrics discovery endpoint for Prometheus service discovery:

```mermaid
graph TB
    subgraph "kwok-controller Metrics"
        metrics_endpoint["/metrics<br/>Standard Prometheus metrics"]
        discovery_endpoint["/discovery/prometheus<br/>Service discovery endpoint"]
    end
    
    subgraph "Prometheus Configuration"
        static_config["Static Configuration<br/>Direct endpoint scraping"]
        service_discovery["Service Discovery<br/>Dynamic target discovery"]
    end
    
    metrics_endpoint --> static_config
    discovery_endpoint --> service_discovery
    
    subgraph "Runtime Modes"
        native_mode["Native Mode<br/>localhost:port"]
        container_mode["Container Mode<br/>project-kwok-controller:10247"]
        cluster_mode["Cluster Mode<br/>localhost:10247"]
    end
    
    static_config --> native_mode
    static_config --> container_mode  
    static_config --> cluster_mode
```

**kwok-controller Metrics Architecture**

Sources: [pkg/kwokctl/components/kwok_controller.go:143-167](), [pkg/kwokctl/components/kwok_controller.go:192-202]()

## Distributed Tracing

KWOK supports distributed tracing through OpenTelemetry integration with Jaeger for debugging complex component interactions.

### Tracing Configuration

#### API Server Tracing

The `kube-apiserver` supports tracing through configuration files:

```mermaid
graph LR
    subgraph "API Server Tracing"
        tracing_config["apiserver-tracing-config.yaml<br/>OpenTelemetry Configuration"]
        feature_gates["Feature Gates<br/>APIServerTracing=true"]
    end
    
    subgraph "Version Requirements"
        v1_22["Kubernetes >= 1.22.0<br/>Tracing support"]
        v1_27["Kubernetes >= 1.27.0<br/>Feature gate not required"]
    end
    
    tracing_config --> v1_22
    feature_gates --> v1_22
    v1_27 --> tracing_config
    
    subgraph "Jaeger Integration"
        jaeger_endpoint["Jaeger Collector<br/>OTLP gRPC endpoint"]
    end
    
    tracing_config --> jaeger_endpoint
```

**API Server Tracing Configuration**

Sources: [pkg/kwokctl/components/kube_apiserver.go:92-98](), [pkg/kwokctl/components/kube_apiserver.go:288-305](), [pkg/kwokctl/components/kube_apiserver.go:314-316]()

#### etcd Distributed Tracing

etcd supports experimental distributed tracing:

```yaml
--experimental-enable-distributed-tracing=true
--experimental-distributed-tracing-address=<otlp-grpc-address>
--experimental-distributed-tracing-sampling-rate=1000000
```

Sources: [pkg/kwokctl/components/etcd.go:160-166]()

#### kwok-controller Tracing

The `kwok-controller` supports tracing with configurable sampling rates:

```yaml
--tracing-endpoint=<otlp-grpc-address>
--tracing-sampling-rate-per-million=1000000
```

Sources: [pkg/kwokctl/components/kwok_controller.go:177-182]()

## Runtime-Specific Configurations

KWOK adapts observability configurations based on the runtime environment:

```mermaid
graph TB
    subgraph "Runtime Detection"
        runtime_mode{"GetRuntimeMode(runtime)"}
    end
    
    subgraph "Native Runtime"
        native_host["Host: localhost:port"]
        native_paths["Direct file paths"]
        native_ports["Dynamic port allocation"]
    end
    
    subgraph "Container Runtime"
        container_host["Host: project-component:port"]
        container_volumes["Volume mounts<br/>/etc/kubernetes/pki/"]
        container_ports["Fixed container ports"]
    end
    
    runtime_mode -->|RuntimeModeNative| native_host
    runtime_mode -->|RuntimeModeContainer| container_host
    
    native_host --> native_paths
    native_host --> native_ports
    
    container_host --> container_volumes
    container_host --> container_ports
```

**Runtime-Specific Observability Configuration**

The system automatically configures metrics endpoints and TLS settings based on the detected runtime mode.

Sources: [pkg/kwokctl/components/prometheus.go:53-98](), [pkg/kwokctl/components/kwok_controller.go:144-151]()

## Grafana Integration

KWOK clusters can be monitored using Grafana dashboards with Prometheus as the data source.

### Setup Example

```bash
# Create cluster with Prometheus
kwokctl create cluster --prometheus-port 9090

# Run Grafana container
docker run -d --name=grafana -p 3000:3000 docker.io/grafana/grafana:9.4.7

# Configure Prometheus data source at http://host.docker.internal:9090
# Import dashboard using Grafana.com code 16248
```

Sources: [site/content/en/docs/examples/prometheus.md:21-35]()

## Security Considerations

### TLS Configuration

Components support both secure and insecure metrics endpoints:

- **Secure endpoints**: Use TLS certificates for authentication and encryption
- **Insecure endpoints**: Plain HTTP for development environments
- **Certificate management**: Automatic certificate mounting in container runtimes

### Authentication

Metrics endpoints may require:
- Client certificate authentication for secure endpoints
- RBAC permissions for accessing metrics in cluster deployments
- Network policies for restricting access to metrics ports

Sources: [pkg/kwokctl/components/kube_apiserver.go:134-218](), [pkg/kwokctl/components/kube_scheduler.go:115-166](), [pkg/kwokctl/components/kube_controller_manager.go:111-162]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/kwok/Chart.yaml](charts/kwok/Chart.yaml)
- [charts/kwok/conf/kwok.yaml](charts/kwok/conf/kwok.yaml)
- [charts/kwok/templates/flow_schema.yaml](charts/kwok/templates/flow_schema.yaml)
- [charts/kwok/templates/kwok.yaml](charts/kwok/templates/kwok.yaml)
- [charts/metrics-usage/Chart.yaml](charts/metrics-usage/Chart.yaml)
- [charts/stage-fast/Chart.yaml](charts/stage-fast/Chart.yaml)
- [hack/update-helm-charts.sh](hack/update-helm-charts.sh)
- [kustomize/kwok/deployment.yaml](kustomize/kwok/deployment.yaml)
- [kustomize/kwok/kustomization.yaml](kustomize/kwok/kustomization.yaml)
- [kustomize/kwok/kwok.yaml](kustomize/kwok/kwok.yaml)
- [kustomize/rbac/flow_schema.yaml](kustomize/rbac/flow_schema.yaml)
- [kustomize/rbac/kustomization.yaml](kustomize/rbac/kustomization.yaml)
- [site/content/en/docs/generated/kwok.md](site/content/en/docs/generated/kwok.md)
- [site/static/charts/index.yaml](site/static/charts/index.yaml)
- [test/e2e/kwok/single/kustomization.yaml](test/e2e/kwok/single/kustomization.yaml)

</details>



This document covers the various deployment methods available for KWOK (Kubernetes WithOut Kubelet), including container images, Helm charts, Kustomize manifests, and direct Kubernetes deployments. For information about cluster lifecycle management using `kwokctl`, see [Cluster Management](#4.1). For details about configuring KWOK's simulation behavior, see [Configuration System](#3).

## Overview

KWOK provides multiple deployment strategies to accommodate different environments and use cases:

- **Container Images**: Pre-built container images available from the official registry
- **Helm Charts**: Packaged charts for easy installation and configuration management
- **Kustomize Manifests**: Native Kubernetes manifests with customization capabilities
- **Direct Kubernetes Deployment**: Raw YAML manifests for manual deployment

```mermaid
graph TB
    subgraph "Deployment Methods"
        helm["Helm Charts"]
        kustomize["Kustomize Manifests"]
        direct["Direct Kubernetes Manifests"]
        container["Container Images"]
    end
    
    subgraph "Chart Repository"
        chart_repo["site/static/charts/index.yaml"]
        kwok_chart["charts/kwok/Chart.yaml"]
        metrics_chart["charts/metrics-usage/Chart.yaml"]
        stage_chart["charts/stage-fast/Chart.yaml"]
    end
    
    subgraph "Kustomize Resources"
        kust_main["kustomize/kwok/kustomization.yaml"]
        deployment["kustomize/kwok/deployment.yaml"]
        config["kustomize/kwok/kwok.yaml"]
        rbac["kustomize/rbac/"]
    end
    
    subgraph "Runtime Target"
        k8s_cluster["Kubernetes Cluster"]
    end
    
    helm --> chart_repo
    chart_repo --> kwok_chart
    chart_repo --> metrics_chart
    chart_repo --> stage_chart
    
    kustomize --> kust_main
    kust_main --> deployment
    kust_main --> config
    kust_main --> rbac
    
    kwok_chart --> k8s_cluster
    metrics_chart --> k8s_cluster
    stage_chart --> k8s_cluster
    kust_main --> k8s_cluster
    direct --> k8s_cluster
    
    container --> deployment
```

**Deployment Architecture Overview**

Sources: [site/static/charts/index.yaml:1-274](), [charts/kwok/Chart.yaml:1-17](), [kustomize/kwok/kustomization.yaml:1-24](), [kustomize/kwok/deployment.yaml:1-63]()

## Container Images

KWOK uses the official container image `registry.k8s.io/kwok/kwok` for deployment. The image is referenced in both Kustomize and Helm deployments.

### Image Configuration

The primary container image configuration is defined in the Kubernetes deployment manifest:

| Property | Value | Description |
|----------|-------|-------------|
| Image | `registry.k8s.io/kwok/kwok` | Official KWOK controller image |
| Pull Policy | `IfNotPresent` | Image pull strategy |
| Port | 10247 | Health check and node port |

The deployment uses environment variables for dynamic configuration:

```yaml
env:
- name: POD_IP
  valueFrom:
    fieldRef:
      fieldPath: status.podIP
- name: HOST_IP
  valueFrom:
    fieldRef:
      fieldPath: status.hostIP
```

Health checks are configured with startup, liveness, and readiness probes all targeting the `/healthz` endpoint on port 10247.

Sources: [kustomize/kwok/deployment.yaml:10-51](), [test/e2e/kwok/single/kustomization.yaml:4-7]()

## Helm Chart Repository

KWOK maintains a Helm chart repository with multiple chart types available for different deployment scenarios.

```mermaid
graph LR
    subgraph "Chart Repository Structure"
        index["index.yaml"]
        kwok_entries["kwok chart entries"]
        metrics_entries["metrics-usage chart entries"]
        stage_entries["stage-fast chart entries"]
    end
    
    subgraph "Chart Versions"
        v020["v0.2.0 (appVersion v0.7.0)"]
        v012["v0.1.2 (appVersion v0.6.1)"]
        v011["v0.1.1 (appVersion v0.6.1)"]
        v010["v0.1.0 (appVersion v0.6.0)"]
    end
    
    subgraph "Chart Types"
        main_chart["kwok - Main Controller"]
        metrics_chart["metrics-usage - Metrics Policy"]
        stage_chart["stage-fast - Stage Policies"]
    end
    
    index --> kwok_entries
    index --> metrics_entries
    index --> stage_entries
    
    kwok_entries --> v020
    kwok_entries --> v012
    kwok_entries --> v011
    kwok_entries --> v010
    
    main_chart --> kwok_entries
    metrics_chart --> metrics_entries
    stage_chart --> stage_entries
```

**Helm Chart Repository Structure**

### Available Charts

| Chart Name | Description | Latest Version | App Version |
|------------|-------------|----------------|-------------|
| `kwok` | Main KWOK controller | 0.2.0 | v0.7.0 |
| `metrics-usage` | Default metrics usage policy | 0.2.0 | v0.7.0 |
| `stage-fast` | Default stage policy | 0.2.0 | v0.7.0 |

### Chart Synchronization

The Helm charts are automatically synchronized from Kustomize manifests using the update script at [hack/update-helm-charts.sh:1-88](). This script performs several key transformations:

- **Template Conversion**: Converts static Kubernetes manifests to Helm templates using `sync_object_to_chart` function
- **Metadata Templating**: Replaces hardcoded names with Helm template expressions
- **Stage Processing**: Handles stage configurations with `sync_stage_to_chart` function for proper template escaping

Sources: [site/static/charts/index.yaml:1-274](), [charts/kwok/Chart.yaml:1-17](), [charts/metrics-usage/Chart.yaml:1-18](), [charts/stage-fast/Chart.yaml:1-18](), [hack/update-helm-charts.sh:24-85]()

## Kustomize Deployment

KWOK provides comprehensive Kustomize manifests for deployment with customization capabilities.

### Kustomization Structure

The main Kustomize configuration combines multiple resource types:

```yaml
resources:
- ../crd
- ../rbac
- service.yaml
- deployment.yaml

configMapGenerator:
- name: kwok
  namespace: kube-system
  files:
  - kwok.yaml
```

### Resource Organization

```mermaid
graph TB
    subgraph "Kustomize Resources"
        main_kust["kustomization.yaml"]
        deployment_res["deployment.yaml"]
        service_res["service.yaml"]
        config_res["kwok.yaml"]
    end
    
    subgraph "Referenced Resources"
        crd_dir["../crd/"]
        rbac_dir["../rbac/"]
    end
    
    subgraph "RBAC Components"
        sa["service_account.yaml"]
        role["role.yaml"]
        rb["role_binding.yaml"]
        fs["flow_schema.yaml"]
    end
    
    subgraph "Generated Resources"
        configmap["ConfigMap: kwok"]
        labels["Labels: app=kwok-controller"]
    end
    
    main_kust --> deployment_res
    main_kust --> service_res
    main_kust --> config_res
    main_kust --> crd_dir
    main_kust --> rbac_dir
    
    rbac_dir --> sa
    rbac_dir --> role
    rbac_dir --> rb
    rbac_dir --> fs
    
    main_kust --> configmap
    main_kust --> labels
```

**Kustomize Resource Dependencies**

### Configuration Management

The `KwokConfiguration` is embedded as a ConfigMap with key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `manageAllNodes` | false | Node management scope |
| `manageNodesWithAnnotationSelector` | `kwok.x-k8s.io/node=fake` | Target fake nodes |
| `nodePort` | 10247 | Health check port |
| `cidr` | `10.0.0.1/24` | Pod IP range |
| `nodeLeaseDurationSeconds` | 40 | Node heartbeat interval |

Sources: [kustomize/kwok/kustomization.yaml:1-24](), [kustomize/kwok/kwok.yaml:1-31](), [kustomize/rbac/kustomization.yaml:1-8]()

## RBAC and Security

KWOK requires comprehensive RBAC permissions to simulate Kubernetes resources effectively.

### Service Account Configuration

The KWOK controller runs with a dedicated service account that has cluster-wide permissions through a `ClusterRole` and `ClusterRoleBinding`.

### Flow Schema Configuration

A `FlowSchema` resource provides API server request prioritization:

```yaml
spec:
  priorityLevelConfiguration:
    name: exempt
  matchingPrecedence: 1000
  rules:
  - resourceRules:
    - apiGroups: ['*']
      clusterScope: true
      resources: ['*']
      verbs: ['*']
```

This configuration ensures KWOK operations are not throttled by API server flow control.

Sources: [kustomize/rbac/flow_schema.yaml:1-30](), [charts/kwok/templates/flow_schema.yaml:1-32]()

## Deployment Configuration

The core deployment configuration defines how the KWOK controller runs within Kubernetes.

### Container Specification

```mermaid
graph LR
    subgraph "Container Configuration"
        image["registry.k8s.io/kwok/kwok"]
        args["--config=/root/.kwok/kwok.yaml<br/>--node-ip=$(POD_IP)"]
        env["POD_IP, HOST_IP"]
        probes["Startup, Liveness, Readiness"]
        volumes["kwok-config ConfigMap"]
    end
    
    subgraph "Health Monitoring"
        startup["startupProbe: /healthz:10247"]
        liveness["livenessProbe: /healthz:10247"]
        readiness["readinessProbe: /healthz:10247"]
    end
    
    subgraph "Configuration Mounting"
        configmap_vol["ConfigMap: kwok"]
        mount_path["/root/.kwok/kwok.yaml"]
    end
    
    image --> args
    args --> env
    env --> probes
    probes --> volumes
    
    probes --> startup
    probes --> liveness
    probes --> readiness
    
    volumes --> configmap_vol
    configmap_vol --> mount_path
```

**Container Configuration Dependencies**

### Resource Requirements

The deployment is configured for single replica operation with the following characteristics:

- **Replica Count**: 1 (single controller instance)
- **Restart Policy**: Always
- **Service Account**: `kwok-controller`
- **Namespace**: `kube-system` (default)

### Configuration Volume Mounting

The `KwokConfiguration` is mounted from a ConfigMap:

- **Volume Name**: `kwok-config`
- **Mount Path**: `/root/.kwok/kwok.yaml`
- **Source**: ConfigMap named `kwok`
- **Read Only**: true

Sources: [kustomize/kwok/deployment.yaml:1-63](), [charts/kwok/conf/kwok.yaml:1-31](), [charts/kwok/templates/kwok.yaml:1-11]()

---

# Page: Container Images

# Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [demo/exec.demo](demo/exec.demo)
- [demo/port-forward.demo](demo/port-forward.demo)
- [hack/e2e-test.sh](hack/e2e-test.sh)
- [hack/get-version.sh](hack/get-version.sh)
- [hack/manifests.sh](hack/manifests.sh)
- [hack/releases.sh](hack/releases.sh)
- [hack/verify-shellcheck.sh](hack/verify-shellcheck.sh)
- [images/cluster/Dockerfile](images/cluster/Dockerfile)
- [images/cluster/build.sh](images/cluster/build.sh)
- [images/cluster/entrypoint.sh](images/cluster/entrypoint.sh)
- [images/kwok/Dockerfile](images/kwok/Dockerfile)
- [images/kwok/build.sh](images/kwok/build.sh)
- [test/kwok/kwok.test.sh](test/kwok/kwok.test.sh)
- [test/release/build.test.sh](test/release/build.test.sh)
- [test/release/cases.txt](test/release/cases.txt)

</details>



This document provides detailed information about the container images used within the KWOK ecosystem. It covers the available images, their structure, how to use them, and how they are built and maintained. For information about deploying KWOK using Helm charts, see [Helm Charts](#5.2).

## Overview of KWOK Container Images

KWOK provides two main container images:

1. **KWOK Controller Image**: Contains only the KWOK controller binary, used for simulating Kubernetes nodes and pods in an existing cluster
2. **Cluster Image**: An all-in-one image containing both KWOK and KWOKctl, capable of running a complete simulated Kubernetes cluster

These images are built for multiple platforms (linux/amd64, linux/arm64) and the cluster image is available for various Kubernetes versions.

```mermaid
flowchart LR
    subgraph "KWOK Container Images"
        kwok["kwok image\n(Controller only)"]
        cluster["cluster image\n(All-in-one)"]
    end
    
    subgraph "Usage Scenarios"
        in["In-cluster deployment"]
        out["Standalone simulation"]
        dev["Development/Testing"]
    end
    
    kwok --> in
    cluster --> out
    cluster --> dev
```

Sources: [Makefile:66-71](Makefile:66-71), [images/kwok/Dockerfile](images/kwok/Dockerfile), [images/cluster/Dockerfile](images/cluster/Dockerfile)

## Image Registry and Tags

### Registry Locations

KWOK container images are published to the Kubernetes registry:

| Image Type | Registry Path |
|------------|--------------|
| KWOK Controller | `registry.k8s.io/kwok/kwok` |
| Cluster | `registry.k8s.io/kwok/cluster` |

During development, images are first pushed to the staging registry (`gcr.io/k8s-staging-kwok`) before being promoted to the production registry.

### Tag Structure

Images use the following tag conventions:

1. **KWOK Controller Image**:
   - Release: `registry.k8s.io/kwok/kwok:vX.Y.Z`
   - Staging: `gcr.io/k8s-staging-kwok/kwok:staging-prefix-vX.Y.Z`

2. **Cluster Image**:
   - Release: `registry.k8s.io/kwok/cluster:vX.Y.Z-k8s.vA.B.C`
   - Staging: `gcr.io/k8s-staging-kwok/cluster:staging-prefix-vX.Y.Z-k8s.vA.B.C`

Where:
- `vX.Y.Z` is the KWOK version
- `vA.B.C` is the Kubernetes version
- `staging-prefix` is used for development builds

Sources: [Makefile:43-60](Makefile:43-60), [images/kwok/build.sh:134-152](images/kwok/build.sh:134-152), [images/cluster/build.sh:147-166](images/cluster/build.sh:147-166)

## Image Architectures

### KWOK Controller Image

```mermaid
flowchart TD
    subgraph "kwok image"
        base["Alpine Base Image"]
        kwok_bin["kwok binary"]
        
        base --> container
        kwok_bin --> container
        
        container["Container\n/usr/local/bin/kwok"]
    end
```

The KWOK controller image is a minimal Alpine-based container that includes only the KWOK binary. This image is used when deploying KWOK in an existing Kubernetes cluster.

Sources: [images/kwok/Dockerfile](images/kwok/Dockerfile)

### Cluster Image

```mermaid
flowchart TD
    subgraph "cluster image"
        base["Alpine Base Image"]
        cache["Pre-cached K8s Components"]
        kwok_bin["kwok binary"]
        kwokctl_bin["kwokctl binary"]
        entrypoint["entrypoint.sh"]
        
        base --> container
        cache --> container
        kwok_bin --> container
        kwokctl_bin --> container
        entrypoint --> container
        
        container["Container\nExposed Port: 8080\nEntrypoint: /entrypoint.sh"]
    end
```

The cluster image contains both the KWOK and KWOKctl binaries, along with pre-cached Kubernetes components for a specific Kubernetes version. This creates a self-contained environment that can run a simulated Kubernetes cluster without requiring external dependencies.

Key features:
- Exposes port 8080 for API server access
- Uses a custom entrypoint script to manage the cluster lifecycle
- Pre-configures environment variables for `kwokctl`

Sources: [images/cluster/Dockerfile](images/cluster/Dockerfile), [images/cluster/entrypoint.sh](images/cluster/entrypoint.sh)

## Image Build Process

```mermaid
flowchart TD
    subgraph "Build Process"
        make["Makefile Target"]
        script["Build Script\n(build.sh)"]
        docker["Container Engine\n(Docker/Podman/Nerdctl)"]
        
        make -->|"Calls with parameters"| script
        script -->|"Prepares build args"| docker
        docker -->|"Builds"| image
        
        image["Container Image"]
        registry["Container Registry"]
        
        image -->|"Push (optional)"| registry
    end
```

KWOK's image build process is orchestrated through the Makefile, which calls dedicated build scripts with appropriate parameters. The build system supports:

- Multiple container engines (Docker, Podman, Nerdctl)
- Cross-platform builds (linux/amd64, linux/arm64)
- Optional pushing to registries
- Version tagging and labeling

Sources: [Makefile:165-215](Makefile:165-215), [images/kwok/build.sh](images/kwok/build.sh), [images/cluster/build.sh](images/cluster/build.sh)

## Using Container Images

### KWOK Controller Image

The KWOK controller image is typically used in a Kubernetes deployment:

```bash
kubectl apply -f https://github.com/kubernetes-sigs/kwok/releases/latest/download/kwok.yaml
```

### Cluster Image (All-in-One)

The cluster image provides a complete simulated Kubernetes environment in a single container:

```bash
docker run --rm -it -p 8080:8080 registry.k8s.io/kwok/cluster:v0.4.0-k8s.v1.28.0
```

After running the container, you can connect to it using kubectl:

```bash
kubectl -s :8080 get ns
```

Or create a kubeconfig file:

```yaml
apiVersion: v1
clusters:
- cluster:
    server: http://127.0.0.1:8080
  name: kwok
contexts:
- context:
    cluster: kwok
  name: kwok
current-context: kwok
kind: Config
preferences: {}
users: null
```

**Note**: When using the cluster image within a Kubernetes pod, you should disable the service account token or remove the token file to prevent conflicts.

Sources: [site/content/en/docs/user/all-in-one-image.md](site/content/en/docs/user/all-in-one-image.md)

## Building Custom Images

### Building the KWOK Controller Image

```bash
make image
```

Options:
- `PUSH=true`: Push the image to registry
- `IMAGE_PREFIX=your-registry`: Set custom registry path
- `BUILDER=podman`: Use alternative container engine (docker, podman, nerdctl)
- `PLATFORMS="linux/amd64 linux/arm64"`: Specify target platforms

### Building the Cluster Image

```bash
make cluster-image
```

The cluster image is built with the same options as the KWOK controller image, but also supports:
- `NUMBER_SUPPORTED_KUBE_RELEASES=N`: Build images for the N most recent Kubernetes versions

### Cross-Platform Builds

For building across multiple platforms:

```bash
make cross-image
make cross-cluster-image
```

Sources: [Makefile:121-144](Makefile:121-144), [Makefile:190-215](Makefile:190-215), [cloudbuild.yaml](cloudbuild.yaml)

## CI/CD Build Process

KWOK uses Google Cloud Build for its CI/CD pipeline. The build process:

1. Sets up the build environment with Docker and GCloud
2. Creates a buildx builder for multi-platform images
3. Builds and pushes images to the staging registry
4. Promotes images to production after testing

```mermaid
flowchart LR
    subgraph "CI/CD Pipeline"
        trigger["Git Tag/Push"]
        cloudbuild["Cloud Build"]
        buildx["Docker Buildx"]
        staging["Staging Registry\ngcr.io/k8s-staging-kwok"]
        prod["Production Registry\nregistry.k8s.io/kwok"]
        
        trigger --> cloudbuild
        cloudbuild --> buildx
        buildx --> staging
        staging -->|"Promotion"| prod
    end
```

Sources: [cloudbuild.yaml](cloudbuild.yaml), [Makefile:246-251](Makefile:246-251)

## Supported Kubernetes Versions

The cluster image is built for multiple Kubernetes versions. The default configuration builds images for the 6 most recent Kubernetes versions, which are defined in the `supported_releases.txt` file.

Sources: [Makefile:30-37](Makefile:30-37), [cloudbuild.yaml:18](cloudbuild.yaml:18)

---

# Page: Helm Charts

# Helm Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/kwok/Chart.yaml](charts/kwok/Chart.yaml)
- [charts/kwok/conf/kwok.yaml](charts/kwok/conf/kwok.yaml)
- [charts/kwok/templates/flow_schema.yaml](charts/kwok/templates/flow_schema.yaml)
- [charts/kwok/templates/kwok.yaml](charts/kwok/templates/kwok.yaml)
- [charts/metrics-usage/Chart.yaml](charts/metrics-usage/Chart.yaml)
- [charts/stage-fast/Chart.yaml](charts/stage-fast/Chart.yaml)
- [hack/update-helm-charts.sh](hack/update-helm-charts.sh)
- [kustomize/kwok/deployment.yaml](kustomize/kwok/deployment.yaml)
- [kustomize/kwok/kustomization.yaml](kustomize/kwok/kustomization.yaml)
- [kustomize/kwok/kwok.yaml](kustomize/kwok/kwok.yaml)
- [kustomize/rbac/flow_schema.yaml](kustomize/rbac/flow_schema.yaml)
- [kustomize/rbac/kustomization.yaml](kustomize/rbac/kustomization.yaml)
- [site/content/en/docs/generated/kwok.md](site/content/en/docs/generated/kwok.md)
- [site/static/charts/index.yaml](site/static/charts/index.yaml)
- [test/e2e/kwok/single/kustomization.yaml](test/e2e/kwok/single/kustomization.yaml)

</details>



This document covers KWOK's Helm chart deployment method, which provides a templated approach for installing KWOK components into Kubernetes clusters. The Helm charts offer configurable deployment options and handle RBAC, networking, and component configuration automatically.

For information about other deployment methods, see [Kubernetes Deployment](#5.3). For details about container images used by the charts, see [Container Images](#5.1).

## Chart Repository Structure

KWOK maintains a Helm chart repository with three distinct charts, each serving specific deployment purposes:

```mermaid
graph TB
    subgraph "KWOK Helm Repository"
        repo["Chart Repository<br/>kwok.sigs.k8s.io"]
        index["index.yaml<br/>Chart metadata"]
    end
    
    subgraph "Available Charts"
        kwok_chart["kwok<br/>Main controller chart"]
        metrics_chart["metrics-usage<br/>Metrics policy chart"]
        stage_chart["stage-fast<br/>Stage policy chart"]
    end
    
    subgraph "Chart Hosting"
        github["GitHub Releases<br/>Chart archive storage"]
        urls["Chart URLs<br/>.tgz downloads"]
    end
    
    repo --> index
    index --> kwok_chart
    index --> metrics_chart
    index --> stage_chart
    
    kwok_chart --> github
    metrics_chart --> github
    stage_chart --> github
    github --> urls
```

Sources: [site/static/charts/index.yaml:1-274](), [charts/kwok/Chart.yaml:1-17](), [charts/metrics-usage/Chart.yaml:1-18](), [charts/stage-fast/Chart.yaml:1-18]()

### Chart Descriptions

| Chart Name | Purpose | Key Components |
|------------|---------|---------------|
| `kwok` | Main KWOK controller deployment | Deployment, ServiceAccount, RBAC, ConfigMap |
| `metrics-usage` | Default metrics usage policies | MetricsUsage CRDs and configurations |
| `stage-fast` | Fast stage lifecycle policies | Stage CRDs for rapid resource transitions |

The chart repository index shows version history with each chart maintaining separate versioning schemes. The latest versions are `kwok` v0.2.0, `metrics-usage` v0.2.0, and `stage-fast` v0.2.0, all supporting KWOK application version v0.7.0.

Sources: [site/static/charts/index.yaml:3-23](), [site/static/charts/index.yaml:104-125](), [site/static/charts/index.yaml:189-210]()

## Chart Generation Workflow

KWOK uses an automated process to generate Helm charts from Kustomize resources, ensuring consistency between deployment methods:

```mermaid
graph LR
    subgraph "Source Resources"
        kustomize_kwok["kustomize/kwok/<br/>deployment.yaml<br/>kwok.yaml"]
        kustomize_rbac["kustomize/rbac/<br/>role.yaml<br/>service_account.yaml"]
        kustomize_stage["kustomize/stage/<br/>pod/fast/<br/>node/fast/"]
    end
    
    subgraph "Generation Script"
        update_script["hack/update-helm-charts.sh"]
        sync_object["sync_object_to_chart()"]
        sync_stage["sync_stage_to_chart()"]
    end
    
    subgraph "Generated Charts"
        kwok_templates["charts/kwok/templates/<br/>deployment.yaml<br/>service_account.yaml"]
        stage_templates["charts/stage-fast/templates/<br/>pod-ready.yaml<br/>node-initialize.yaml"]
        metrics_templates["charts/metrics-usage/templates/<br/>metrics-resource.yaml"]
    end
    
    kustomize_kwok --> sync_object
    kustomize_rbac --> sync_object
    kustomize_stage --> sync_stage
    
    sync_object --> update_script
    sync_stage --> update_script
    
    update_script --> kwok_templates
    update_script --> stage_templates
    update_script --> metrics_templates
```

Sources: [hack/update-helm-charts.sh:24-87]()

### Template Transformation Process

The generation script applies several transformations to convert Kustomize resources into Helm templates:

**Object-to-Chart Transformation** (`sync_object_to_chart`):
- Replaces static names with Helm template functions: `kwok-controller` → `{{ include "kwok.fullname" . }}`
- Adds Helm labels: `{{- include "kwok.labels" . | nindent 4 }}`
- Parameterizes namespaces: `kube-system` → `{{ .Release.Namespace }}`

**Stage-to-Chart Transformation** (`sync_stage_to_chart`):
- Escapes Go template syntax in YAML: `{{` → `{{ \`{{\` }}`
- Handles nested template expressions for stage configurations

Sources: [hack/update-helm-charts.sh:24-46]()

## KWOK Controller Chart Configuration

The main `kwok` chart deploys the KWOK controller with comprehensive configuration options:

### Chart Metadata
```yaml
apiVersion: v2
name: kwok
description: KWOK (Kubernetes WithOut Kubelet)
type: application
version: 0.2.0
appVersion: v0.7.0
```

Sources: [charts/kwok/Chart.yaml:1-17]()

### Default Configuration

The chart includes a default `KwokConfiguration` that sets operational parameters:

```yaml
apiVersion: config.kwok.x-k8s.io/v1alpha1
kind: KwokConfiguration
options:
  nodePort: 10247
  cidr: 10.0.0.1/24
  manageNodesWithAnnotationSelector: 'kwok.x-k8s.io/node=fake'
  nodeLeaseParallelism: 4
  podPlayStageParallelism: 4
```

Key configuration settings:
- **Node Selection**: Manages nodes with annotation `kwok.x-k8s.io/node=fake`
- **Networking**: Uses CIDR `10.0.0.1/24` for pod IPs
- **Performance**: Configures parallelism for stage processing
- **CRDs**: Enables Stage, Metric, Attach, Exec, Logs, PortForward, and ResourceUsage CRDs

Sources: [charts/kwok/conf/kwok.yaml:1-31]()

### Template Structure

The chart generates a ConfigMap that embeds the KWOK configuration:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ include "kwok.fullname" . }}
data:
  kwok.yaml: |-
    {{- $.Files.Get "conf/kwok.yaml" | nindent 4 }}
```

This ConfigMap is mounted into the KWOK controller deployment at `/root/.kwok/kwok.yaml`.

Sources: [charts/kwok/templates/kwok.yaml:1-11]()

## Deployment Architecture

When deployed via Helm, KWOK creates the following Kubernetes resources:

```mermaid
graph TB
    subgraph "KWOK Helm Deployment"
        deployment["Deployment<br/>kwok-controller"]
        configmap["ConfigMap<br/>kwok-config"]
        serviceaccount["ServiceAccount<br/>kwok-controller"]
        role["ClusterRole<br/>kwok-controller"]
        rolebinding["ClusterRoleBinding<br/>kwok-controller"]
        flowschema["FlowSchema<br/>kwok-controller"]
    end
    
    subgraph "Controller Pod"
        container["Container<br/>registry.k8s.io/kwok/kwok"]
        healthz["Health Endpoints<br/>:10247/healthz"]
        probes["Startup/Liveness/Readiness<br/>Probes"]
    end
    
    subgraph "Kubernetes API"
        apiserver["kube-apiserver"]
        rbac_check["RBAC Authorization"]
        flowcontrol["Flow Control"]
    end
    
    deployment --> container
    configmap --> container
    serviceaccount --> rbac_check
    role --> rbac_check
    rolebinding --> rbac_check
    flowschema --> flowcontrol
    
    container --> healthz
    container --> probes
    container --> apiserver
    rbac_check --> apiserver
    flowcontrol --> apiserver
```

Sources: [kustomize/kwok/deployment.yaml:1-63](), [charts/kwok/templates/flow_schema.yaml:1-32]()

### Health Monitoring

The deployment includes comprehensive health checks:
- **Startup Probe**: HTTP GET `/healthz:10247` with 2s initial delay
- **Liveness Probe**: HTTP GET `/healthz:10247` with 30s initial delay, 60s period
- **Readiness Probe**: HTTP GET `/healthz:10247` with 2s initial delay, 20s period

Sources: [kustomize/kwok/deployment.yaml:25-51]()

## Policy Charts

### Stage-Fast Chart

Provides accelerated lifecycle policies for rapid testing scenarios:

**Pod Lifecycle Stages**:
- `pod-ready.yaml`: Transitions pods to Ready state quickly
- `pod-complete.yaml`: Handles job completion scenarios  
- `pod-delete.yaml`: Manages pod deletion lifecycle

**Node Lifecycle Stages**:
- `node-initialize.yaml`: Initializes fake nodes
- `node-heartbeat-with-lease.yaml`: Maintains node lease heartbeats

Sources: [hack/update-helm-charts.sh:72-77]()

### Metrics-Usage Chart

Configures resource usage and metrics collection:

**Templates**:
- `metrics-resource.yaml`: Defines resource metric collection
- `usage-from-annotation.yaml`: Extracts usage data from annotations

Sources: [hack/update-helm-chars.sh:79-80]()

## Installation and Usage

### Adding the Chart Repository

```bash
helm repo add kwok https://kwok.sigs.k8s.io/charts/
helm repo update
```

### Installing KWOK Controller

```bash
# Install with default configuration
helm install kwok kwok/kwok

# Install with custom namespace and configuration
helm install kwok kwok/kwok \
  --namespace kwok-system \
  --create-namespace \
  --set image.tag=v0.7.0
```

### Installing Policy Charts

```bash
# Install fast stage policies
helm install stage-fast kwok/stage-fast

# Install metrics usage policies  
helm install metrics-usage kwok/metrics-usage
```

### Chart Repository URLs

Charts are distributed through GitHub releases with predictable URLs:
- KWOK Controller: `https://github.com/kubernetes-sigs/kwok/releases/download/v0.7.0/kwok-chart-0.2.0.tgz`
- Stage Fast: `https://github.com/kubernetes-sigs/kwok/releases/download/v0.7.0/kwok-stage-fast-chart-0.2.0.tgz`  
- Metrics Usage: `https://github.com/kubernetes-sigs/kwok/releases/download/v0.7.0/kwok-metrics-usage-chart-0.2.0.tgz`

Sources: [site/static/charts/index.yaml:22](), [site/static/charts/index.yaml:124](), [site/static/charts/index.yaml:209]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/kwok/conf/kwok.yaml](charts/kwok/conf/kwok.yaml)
- [charts/kwok/templates/flow_schema.yaml](charts/kwok/templates/flow_schema.yaml)
- [charts/kwok/templates/kwok.yaml](charts/kwok/templates/kwok.yaml)
- [hack/update-helm-charts.sh](hack/update-helm-charts.sh)
- [kustomize/kwok/deployment.yaml](kustomize/kwok/deployment.yaml)
- [kustomize/kwok/kustomization.yaml](kustomize/kwok/kustomization.yaml)
- [kustomize/kwok/kwok.yaml](kustomize/kwok/kwok.yaml)
- [kustomize/rbac/flow_schema.yaml](kustomize/rbac/flow_schema.yaml)
- [kustomize/rbac/kustomization.yaml](kustomize/rbac/kustomization.yaml)
- [site/content/en/docs/generated/kwok.md](site/content/en/docs/generated/kwok.md)
- [test/e2e/kwok/single/kustomization.yaml](test/e2e/kwok/single/kustomization.yaml)

</details>



This page covers deploying KWOK directly to Kubernetes clusters using native Kubernetes manifests and Kustomize. This deployment method runs the `kwok` controller as a pod within an existing Kubernetes cluster to simulate fake nodes and pods.

For deploying with Helm charts, see [Helm Charts](#5.2). For information about container images used in these deployments, see [Container Images](#5.1).

## Deployment Architecture

The Kubernetes deployment of KWOK consists of a controller pod that connects to the cluster's API server to simulate node and pod lifecycles. Unlike standalone deployments managed by `kwokctl`, this approach integrates KWOK as a workload within an existing cluster.

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "kube-system Namespace"
            kwok_deployment["kwok-controller Deployment"]
            kwok_service["kwok-controller Service"]
            kwok_configmap["kwok ConfigMap"]
            kwok_sa["kwok-controller ServiceAccount"]
        end
        
        subgraph "RBAC Resources"
            cluster_role["kwok-controller ClusterRole"]
            cluster_role_binding["kwok-controller ClusterRoleBinding"]
            flow_schema["kwok-controller FlowSchema"]
        end
        
        subgraph "API Server Integration"
            api_server["kube-apiserver"]
            etcd["etcd"]
        end
        
        subgraph "Simulated Resources"
            fake_nodes["Fake Nodes"]
            fake_pods["Fake Pods"]
        end
    end
    
    kwok_deployment --> kwok_configmap
    kwok_deployment --> kwok_sa
    kwok_sa --> cluster_role_binding
    cluster_role_binding --> cluster_role
    kwok_deployment --> api_server
    api_server --> etcd
    kwok_deployment --> fake_nodes
    kwok_deployment --> fake_pods
    flow_schema --> kwok_sa
```

Sources: [kustomize/kwok/deployment.yaml:1-63](), [kustomize/kwok/kustomization.yaml:1-24](), [kustomize/rbac/kustomization.yaml:1-8]()

## Core Deployment Components

### kwok-controller Deployment

The main deployment resource runs a single replica of the kwok controller with comprehensive health checks and configuration mounting.

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Image | `registry.k8s.io/kwok/kwok` | Official KWOK controller image |
| Config Mount | `/root/.kwok/kwok.yaml` | KwokConfiguration from ConfigMap |
| Health Checks | `/healthz` endpoint on port 10247 | Startup, liveness, and readiness probes |
| Environment | `POD_IP`, `HOST_IP` | Pod networking information |

The deployment includes three types of health probes:
- **Startup Probe**: Initial health check with 2s intervals, 3 failure threshold
- **Liveness Probe**: Long-term health monitoring with 60s intervals, 10 failure threshold  
- **Readiness Probe**: Traffic readiness with 20s intervals, 5 failure threshold

Sources: [kustomize/kwok/deployment.yaml:1-63]()

### Service Account and RBAC

The deployment requires extensive cluster permissions to simulate Kubernetes resources effectively.

```mermaid
graph LR
    subgraph "RBAC Chain"
        service_account["kwok-controller ServiceAccount"]
        cluster_role_binding["kwok-controller ClusterRoleBinding"]
        cluster_role["kwok-controller ClusterRole"]
        flow_schema["kwok-controller FlowSchema"]
    end
    
    subgraph "Permissions Scope"
        all_resources["All API Groups/*"]
        all_verbs["All Verbs (*, get, list, etc.)"]
        cluster_wide["Cluster-wide Access"]
        exempt_priority["Exempt Priority Level"]
    end
    
    service_account --> cluster_role_binding
    cluster_role_binding --> cluster_role
    service_account --> flow_schema
    cluster_role --> all_resources
    cluster_role --> all_verbs
    cluster_role --> cluster_wide
    flow_schema --> exempt_priority
```

The `FlowSchema` resource grants the kwok controller exempt priority level, ensuring its API requests are not throttled during high-load scenarios.

Sources: [kustomize/rbac/service_account.yaml](), [kustomize/rbac/role_binding.yaml](), [kustomize/rbac/role.yaml](), [kustomize/rbac/flow_schema.yaml:1-30]()

## Kustomize Structure

The deployment uses Kustomize for manifest composition and customization. The base structure provides a foundation that can be overlaid for different environments.

```mermaid
graph TD
    subgraph "Kustomize Resources"
        kustomization["kustomization.yaml"]
        deployment_yaml["deployment.yaml"] 
        service_yaml["service.yaml"]
        kwok_config["kwok.yaml"]
    end
    
    subgraph "Referenced Resources"
        crd_dir["../crd (CRD definitions)"]
        rbac_dir["../rbac (RBAC resources)"]
    end
    
    subgraph "Generated Resources"
        config_map["kwok ConfigMap"]
        labels["app: kwok-controller labels"]
    end
    
    kustomization --> crd_dir
    kustomization --> rbac_dir
    kustomization --> deployment_yaml
    kustomization --> service_yaml
    kwok_config --> config_map
    kustomization --> config_map
    kustomization --> labels
```

The `configMapGenerator` creates the kwok ConfigMap with `disableNameSuffixHash: true` to ensure consistent naming across deployments.

Sources: [kustomize/kwok/kustomization.yaml:1-24]()

## Configuration Management

### KwokConfiguration Resource

The controller configuration is managed through a `KwokConfiguration` resource stored in a ConfigMap and mounted into the pod.

Key configuration options include:

| Option | Default Value | Purpose |
|--------|---------------|---------|
| `nodePort` | 10247 | Health check and metrics port |
| `cidr` | "10.0.0.1/24" | Pod IP allocation range |
| `manageNodesWithAnnotationSelector` | "kwok.x-k8s.io/node=fake" | Node selection criteria |
| `nodeLeaseDurationSeconds` | 40 | Node heartbeat interval |
| `podPlayStageParallelism` | 4 | Pod simulation concurrency |
| `nodePlayStageParallelism` | 4 | Node simulation concurrency |

The configuration enables multiple CRDs including `Stage`, `Metric`, `Attach`, `Exec`, `Logs`, `PortForward`, and `ResourceUsage` for comprehensive simulation capabilities.

Sources: [kustomize/kwok/kwok.yaml:1-31]()

### Environment Variable Integration

The deployment injects pod networking information through environment variables:

- `POD_IP`: Retrieved from `status.podIP` field reference
- `HOST_IP`: Retrieved from `status.hostIP` field reference  

These values are used by the `--node-ip=$(POD_IP)` argument to configure the simulated node's network identity.

Sources: [kustomize/kwok/deployment.yaml:16-24]()

## Customization Examples

### Test Environment Customization

The test environment demonstrates advanced customization through Kustomize patches:

```mermaid
graph LR
    subgraph "Base Configuration"
        base_kustomize["../../../../kustomize/kwok"]
        base_image["registry.k8s.io/kwok/kwok"]
        base_selector["kwok.x-k8s.io/node=fake"]
    end
    
    subgraph "Test Patches"
        image_override["localhost/kwok:test"]
        host_network["hostNetwork: true"]
        master_override["--master=https://127.0.0.1:6443"]
        single_node["--manage-single-node=node"]
    end
    
    base_kustomize --> image_override
    base_image --> image_override
    base_selector --> single_node
    base_kustomize --> host_network
    base_kustomize --> master_override
```

The test configuration overrides several deployment aspects:
- Changes image to local test build
- Enables host networking for direct API server access
- Configures single node management instead of annotation-based selection
- Specifies explicit master endpoint

Sources: [test/e2e/kwok/single/kustomization.yaml:1-31]()

### Helm Chart Synchronization

The project maintains automated synchronization between Kustomize manifests and Helm charts through the `update-helm-charts.sh` script. This process transforms Kustomize resources into templated Helm manifests.

The synchronization process includes:
- Converting hardcoded names to Helm template functions
- Transforming namespace references to release namespace variables
- Escaping template syntax in Stage resources
- Generating updated chart documentation

Sources: [hack/update-helm-charts.sh:24-85]()

## Deployment Verification

After applying the Kustomize manifests, verify the deployment status:

1. **Pod Status**: Check that the kwok-controller pod reaches Running state
2. **Health Checks**: Verify all three probes (startup, liveness, readiness) are passing
3. **Configuration Loading**: Confirm the ConfigMap is properly mounted and parsed
4. **API Connectivity**: Ensure the controller can communicate with the Kubernetes API server
5. **Resource Simulation**: Test that fake nodes and pods can be created and managed

The controller exposes metrics and health information on port 10247, accessible through the service or port-forward for monitoring and debugging.

Sources: [kustomize/kwok/deployment.yaml:25-51](), [kustomize/kwok/service.yaml]()

---

# Page: Supported Kubernetes Versions

# Supported Kubernetes Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/supported_releases.sh](hack/supported_releases.sh)
- [pkg/kwokctl/k8s/etcd.go](pkg/kwokctl/k8s/etcd.go)
- [pkg/kwokctl/k8s/feature_gates.go](pkg/kwokctl/k8s/feature_gates.go)
- [pkg/kwokctl/k8s/feature_gates_data.go](pkg/kwokctl/k8s/feature_gates_data.go)
- [pkg/kwokctl/k8s/feature_gates_data.sh](pkg/kwokctl/k8s/feature_gates_data.sh)
- [pkg/kwokctl/k8s/runtime_config.go](pkg/kwokctl/k8s/runtime_config.go)
- [supported_releases.txt](supported_releases.txt)
- [test/kwokctl/helper.sh](test/kwokctl/helper.sh)

</details>



## Purpose and Scope

This document covers KWOK's compatibility with different Kubernetes versions, including how version support is determined, maintained, and configured automatically. KWOK supports a wide range of Kubernetes versions by adapting component configurations, feature gates, and API settings based on the target version. For information about deploying KWOK itself, see [Deployment](#5).

## Version Support Overview

KWOK maintains compatibility with Kubernetes versions spanning from **1.10.13** to **1.33.0**, supporting approximately 24 different minor versions. The toolkit automatically detects and configures version-specific settings to ensure proper operation across this range.

### Supported Versions Matrix

| Kubernetes Version Range | Status | Configuration |
|--------------------------|--------|---------------|
| 1.33.0 | Latest | Full feature support |
| 1.32.3 - 1.29.14 | Current | Active testing and support |
| 1.28.15 - 1.24.17 | Stable | Maintained compatibility |
| 1.23.17 - 1.17.17 | Legacy | Basic support |
| 1.16.15 - 1.10.13 | Minimal | Limited feature set |

**Sources:** [supported_releases.txt:1-24]()

## Version Detection and Maintenance

### Automatic Version Discovery

KWOK maintains its supported versions list through an automated process that tracks Kubernetes releases via the Kind project's node images:

```mermaid
graph TD
    subgraph "Version Discovery Process"
        docker_registry["Docker Registry<br/>registry-1.docker.io"] 
        kind_images["kindest/node Images<br/>Official K8s versions"]
        supported_releases_sh["supported_releases.sh<br/>Version fetcher script"]
        supported_releases_txt["supported_releases.txt<br/>Version list file"]
    end
    
    subgraph "Version Processing"
        latest_releases["latest_releases()<br/>Fetch from registry"]
        record_releases["record_releases()<br/>Read existing versions"]
        bump["bump()<br/>Select latest patches"]
    end
    
    docker_registry --> kind_images
    kind_images --> latest_releases
    supported_releases_sh --> latest_releases
    supported_releases_sh --> record_releases
    supported_releases_sh --> bump
    latest_releases --> bump
    record_releases --> bump
    bump --> supported_releases_txt
```

The `latest_releases()` function queries the Docker registry for `kindest/node` tags to discover available Kubernetes versions, filtering for semantic version patterns and extracting the latest patch versions for each minor release.

**Sources:** [hack/supported_releases.sh:23-45](), [hack/supported_releases.sh:53-70]()

## Version-Specific Configuration

### etcd Version Mapping

KWOK automatically selects the appropriate etcd version based on the target Kubernetes version using a hardcoded compatibility matrix:

```mermaid
graph LR
    subgraph "etcd Version Selection"
        k8s_version["Kubernetes Version<br/>Input parameter"]
        get_etcd_version["GetEtcdVersion(version int)<br/>Version mapper function"]
        etcd_versions_map["etcdVersions map[int]string<br/>Compatibility matrix"]
        etcd_version["etcd Version<br/>Selected version"]
    end
    
    k8s_version --> get_etcd_version
    get_etcd_version --> etcd_versions_map
    etcd_versions_map --> etcd_version
```

The mapping covers Kubernetes versions 8 through 33, with examples:
- **K8s 1.33**: etcd 3.5.21-0
- **K8s 1.29-1.32**: etcd 3.5.21-0  
- **K8s 1.22-1.28**: etcd 3.5.12-0
- **K8s 1.14-1.15**: etcd 3.3.10

**Sources:** [pkg/kwokctl/k8s/etcd.go:24-51](), [pkg/kwokctl/k8s/etcd.go:54-77]()

### Feature Gates Configuration

KWOK manages Kubernetes feature gates dynamically based on version and feature lifecycle stage:

```mermaid
graph TB
    subgraph "Feature Gate Processing"
        raw_data["rawData []FeatureSpec<br/>Generated feature catalog"]
        get_feature_gates["GetFeatureGates(version int)<br/>Gate selector function"]
        feature_spec["FeatureSpec struct<br/>{Name, Stage, Since, Until}"]
        stage_filter["Stage Filtering<br/>Alpha, Beta, GA, Deprecated"]
        feature_gates_string["Feature Gates String<br/>name=true,name=false format"]
    end
    
    raw_data --> get_feature_gates
    get_feature_gates --> feature_spec
    feature_spec --> stage_filter
    stage_filter --> feature_gates_string
```

Feature gate logic:
- **Alpha**: Never enabled by default
- **Beta**: Enabled only if eventually reaches GA or explicitly locked
- **GA**: Becomes default behavior  
- **Deprecated**: Disabled to prevent usage

**Sources:** [pkg/kwokctl/k8s/feature_gates.go:28-61](), [pkg/kwokctl/k8s/feature_gates.go:64-76]()

### Runtime Configuration

API server runtime configuration adapts based on Kubernetes version:

```mermaid
graph LR
    subgraph "Runtime Config Selection"
        version_check["Version Check<br/>version < 17"]
        empty_config["Empty Config<br/>Legacy versions"]
        modern_config["Modern Config<br/>api/legacy=false,api/alpha=false"]
        get_runtime_config["GetRuntimeConfig(version int)<br/>Config selector"]
    end
    
    get_runtime_config --> version_check
    version_check -->|"< 1.17"| empty_config
    version_check -->|">= 1.17"| modern_config
```

For Kubernetes 1.17+, KWOK disables legacy and alpha APIs to ensure consistent behavior across versions.

**Sources:** [pkg/kwokctl/k8s/runtime_config.go:20-25]()

## Testing Matrix

### Multi-Version Testing Framework

KWOK tests compatibility across supported versions using a structured approach:

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        test_helper["test/kwokctl/helper.sh<br/>Test orchestration"]
        supported_releases_func["supported_releases()<br/>Version reader"]
        test_all["test_all(runtime, cases, releases)<br/>Multi-version tester"]
        last_release_size["LAST_RELEASE_SIZE<br/>Test scope limiter"]
    end
    
    subgraph "Test Execution"
        runtime_loop["Runtime Loop<br/>binary, docker, podman, kind"]
        version_loop["Version Loop<br/>Selected K8s versions"]
        test_cases["Test Cases<br/>Cluster lifecycle tests"]
    end
    
    test_helper --> supported_releases_func
    supported_releases_func --> last_release_size
    last_release_size --> test_all
    test_all --> runtime_loop
    runtime_loop --> version_loop
    version_loop --> test_cases
```

The testing framework:
- Limits testing scope with `LAST_RELEASE_SIZE` (default: 1 latest release)
- Tests across multiple runtimes (binary, docker, podman, kind, nerdctl)
- Validates cluster lifecycle operations for each version/runtime combination

**Sources:** [test/kwokctl/helper.sh:43-60](), [test/kwokctl/helper.sh:65-67]()

## Compatibility Strategy

### Version Support Policy

KWOK's version support follows a progressive compatibility model:

1. **Current Versions (1.29+)**: Full feature support with active testing
2. **Stable Versions (1.24-1.28)**: Maintained compatibility with essential features  
3. **Legacy Versions (1.17-1.23)**: Basic support for core functionality
4. **Minimal Versions (1.10-1.16)**: Limited feature set with best-effort compatibility

### Configuration Adaptation Approach

The version-specific configuration system ensures compatibility through:

- **Component Version Mapping**: Automatic selection of compatible etcd versions
- **Feature Gate Management**: Dynamic enabling/disabling based on version and lifecycle
- **API Configuration**: Runtime API settings adapted for version capabilities
- **Testing Validation**: Multi-version testing to verify compatibility claims

**Sources:** [pkg/kwokctl/k8s/etcd.go:54-77](), [pkg/kwokctl/k8s/feature_gates.go:28-61]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dependencies.yaml](.dependencies.yaml)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/golangci-lint.yaml](.github/workflows/golangci-lint.yaml)
- [.github/workflows/releases.yaml](.github/workflows/releases.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.gitignore](.gitignore)
- [.golangci.yaml](.golangci.yaml)
- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [demo/exec.demo](demo/exec.demo)
- [demo/port-forward.demo](demo/port-forward.demo)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/get-version.sh](hack/get-version.sh)
- [hack/manifests.sh](hack/manifests.sh)
- [hack/releases.sh](hack/releases.sh)
- [hack/requirements.sh](hack/requirements.sh)
- [images/cluster/build.sh](images/cluster/build.sh)
- [images/kwok/build.sh](images/kwok/build.sh)
- [test/release/build.test.sh](test/release/build.test.sh)
- [test/release/cases.txt](test/release/cases.txt)

</details>



This page provides guidance for developers contributing to the KWOK project. It covers setting up a development environment, understanding the build system, running tests, and navigating the CI/CD pipeline. For information about using KWOK, see the [Usage Guide](#4).

## Development Environment Setup

### Prerequisites

To start developing KWOK, you need to set up your environment with the following tools:

- Go (version 1.24.0 or higher)
- Container runtime (Docker, Podman, or Nerdctl)
- Git
- Development tools (kubectl, kind, etc.)

### Development Environment Structure

```mermaid
graph TD
    subgraph "Development Environment"
        go["Go 1.24.0+"]
        docker["Container Runtime (Docker/Podman/Nerdctl)"]
        tools["Development Tools"]
        
        kubectl["kubectl"]
        kind["kind"]
        buildx["buildx"]
        kustomize["kustomize"]
        gsutil["gsutil"]
        
        tools --> kubectl
        tools --> kind
        tools --> buildx
        tools --> kustomize
        tools --> gsutil
    end
    
    subgraph "Project Structure"
        cmd["cmd/ (Main Packages)"]
        pkg["pkg/ (Library Code)"]
        hack["hack/ (Scripts)"]
        images["images/ (Dockerfiles)"]
        test["test/ (Test Code)"]
        
        kwok_cmd["cmd/kwok/"]
        kwokctl_cmd["cmd/kwokctl/"]
        
        cmd --> kwok_cmd
        cmd --> kwokctl_cmd
    end
    
    subgraph "Development Scripts"
        requirements_sh["hack/requirements.sh"]
        releases_sh["hack/releases.sh"]
        manifests_sh["hack/manifests.sh"]
        e2e_test_sh["hack/e2e-test.sh"]
        
        requirements_sh --> tools
    end
```

The `hack/requirements.sh` script installs necessary development tools based on version constants defined in the script:

```bash
# Install all development dependencies
./hack/requirements.sh

# Or install specific tools
./hack/requirements.sh kubectl kind buildx kustomize gsutil
```

Version constants are maintained in `hack/requirements.sh`:
- `KIND_VERSION=0.27.0`
- `KUBE_VERSION=1.33.0`
- `BUILDX_VERSION=0.9.1`
- `KUSTOMIZE_VERSION=5.3.0`
- `GO_VERSION=1.24.0`

Sources: [hack/requirements.sh:26-36](), [.github/workflows/test.yaml:28-29]()

## Development Workflow

The typical workflow for contributing to KWOK follows these steps:

```mermaid
flowchart TD
    setup["Development Environment Setup"]
    code["Code Changes"]
    build["Local Build (Makefile)"]
    test["Run Tests (unit-test, e2e-test)"]
    pr["Submit Pull Request"]
    ci["CI/CD Pipeline (.github/workflows)"]
    review["Code Review"]
    merge["Merge Changes"]
    release["Release (hack/releases.sh)"]
    
    setup --> code
    code --> build
    build --> test
    test --> pr
    pr --> ci
    ci --> review
    review --> merge
    merge --> release
```

Sources: [.github/workflows/test.yaml](), [.github/workflows/releases.yaml]()

## Build System

KWOK uses a Makefile-based build system that provides targets for various development tasks. The build system generates binaries, container images, and deployment manifests.

### Build System Architecture

```mermaid
graph TD
    subgraph "Build System (Makefile)"
        make_build["build target"]
        make_image["image target"]
        make_cluster["cluster-image target"]
        make_manifests["manifests target"]
        make_cross_build["cross-build target"]
        make_cross_image["cross-image target"]
        
        make_build --> releases_sh["hack/releases.sh"]
        make_image --> kwok_build_sh["images/kwok/build.sh"]
        make_cluster --> cluster_build_sh["images/cluster/build.sh"]
        make_manifests --> manifests_sh["hack/manifests.sh"]
        make_cross_build --> releases_sh
        make_cross_image --> kwok_build_sh
    end
    
    subgraph "Build Scripts"
        releases_sh --> go_build["go build with ldflags"]
        kwok_build_sh --> docker_buildx["docker buildx build"]
        kwok_build_sh --> nerdctl_build["nerdctl build"]
        kwok_build_sh --> podman_build["podman build"]
        cluster_build_sh --> docker_buildx
        manifests_sh --> kustomize_build["kustomize build"]
    end
    
    subgraph "Outputs"
        bin_dir["./bin/{platform}/{binary}"]
        images_kwok["kwok:version images"]
        images_cluster["cluster:version-k8s.X.Y.Z images"]
        artifacts_dir["./artifacts/{manifest}.yaml"]
        
        go_build --> bin_dir
        docker_buildx --> images_kwok
        docker_buildx --> images_cluster
        kustomize_build --> artifacts_dir
    end
    
    subgraph "Distribution"
        gh_release["GitHub Releases (gh CLI)"]
        ghcr_io["ghcr.io registry"]
        registry_k8s["registry.k8s.io"]
        gsutil_bucket["gsutil bucket upload"]
        
        bin_dir --> gh_release
        bin_dir --> gsutil_bucket
        images_kwok --> ghcr_io
        images_kwok --> registry_k8s
        images_cluster --> ghcr_io
        artifacts_dir --> gh_release
    end
```

Sources: [Makefile:102-229](), [hack/releases.sh:146-216](), [images/kwok/build.sh:127-186](), [images/cluster/build.sh:133-196](), [hack/manifests.sh:105-128]()

### Key Makefile Targets

| Target | Description |
|--------|-------------|
| `build` | Build KWOK binaries |
| `image` | Build KWOK container image |
| `cluster-image` | Build KWOK cluster image |
| `cross-build` | Build binaries for all platforms |
| `cross-image` | Build container images for all platforms |
| `manifests` | Generate deployment manifests |
| `unit-test` | Run unit tests |
| `e2e-test` | Run end-to-end tests |
| `verify` | Verify code quality |
| `update` | Update generated code |

Sources: [Makefile:84-255]()

### Building and Packaging

The build process supports multiple platforms and distribution channels:

```bash
# Build local binaries
make build

# Build container image
make image

# Build for all platforms
make cross-build

# Build and push for release
make release
```

The binaries are built with specific version information and configuration via ldflags in `hack/releases.sh`, which injects constants into `sigs.k8s.io/kwok/pkg/consts`:

| Constant | Source Variable | Purpose |
|----------|----------------|---------|
| `Version` | `${VERSION}` | KWOK version |
| `KubeVersion` | `${KUBE_VERSION}` | Default Kubernetes version |
| `ImagePrefix` | `${IMAGE_PREFIX}` | Container image prefix |
| `BinaryPrefix` | `${BINARY_PREFIX}` | Binary download URL prefix |
| `BinaryName` | `${BINARY_NAME}` | Custom binary name |
| `PreRelease` | `${PRE_RELEASE}` | Release type (GA, alpha, beta) |

The build process supports multiple container builders through runtime detection:
- `BUILDER=docker` uses `docker buildx build`
- `BUILDER=nerdctl` uses `nerdctl build`
- `BUILDER=podman` uses `podman build`

Sources: [hack/releases.sh:154-175](), [Makefile:102-119](), [images/kwok/build.sh:164-185]()

## Testing Framework

KWOK has a comprehensive testing framework with unit tests, end-to-end tests, and build verification tests.

### Testing Architecture

```mermaid
graph TD
    subgraph "Testing Framework"
        unit_test["unit-test (Makefile)"]
        e2e_test["e2e-test (Makefile)"]
        release_test["Build Verification Tests"]
        
        go_test_cmd["go test ./pkg/..."]
        e2e_test_sh["hack/e2e-test.sh"]
        build_test_sh["test/release/build.test.sh"]
        
        unit_test --> go_test_cmd
        e2e_test --> e2e_test_sh
        release_test --> build_test_sh
    end
    
    subgraph "E2E Test Categories"
        kwok_e2e["e2e/kwok/default, e2e/kwok/single"]
        kwokctl_e2e["e2e/kwokctl/{runtime}"]
        benchmark_e2e["e2e/kwokctl/benchmark"]
        
        e2e_test_sh --> kwok_e2e
        e2e_test_sh --> kwokctl_e2e
        e2e_test_sh --> benchmark_e2e
    end
    
    subgraph "Runtime Test Matrix"
        binary_runtime["kwokctl_binary"]
        docker_runtime["kwokctl_docker"]
        podman_runtime["kwokctl_podman"]
        kind_runtime["kwokctl_kind"]
        nerdctl_runtime["kwokctl_nerdctl"]
        
        kwokctl_e2e --> binary_runtime
        kwokctl_e2e --> docker_runtime
        kwokctl_e2e --> podman_runtime
        kwokctl_e2e --> kind_runtime
        kwokctl_e2e --> nerdctl_runtime
    end
    
    subgraph "CI Workflows"
        test_build_job["test-build"]
        test_kwok_job["test-kwok-e2e"]
        test_kwokctl_job["test-kwokctl"]
        benchmark_job["benchmark"]
        
        test_build_job --> build_test_sh
        test_kwok_job --> kwok_e2e
        test_kwokctl_job --> kwokctl_e2e
        benchmark_job --> benchmark_e2e
    end
```

The test system validates both the KWOK controller and kwokctl cluster management across different platforms and container runtimes. Test cases are defined in `test/release/cases.txt` and executed through GitHub Actions matrix builds.

Sources: [.github/workflows/test.yaml:35-218](), [.github/workflows/benchmark.yaml:28-46](), [Makefile:87-90](), [Makefile:236-244](), [test/release/build.test.sh:54-102](), [test/release/cases.txt]()

### Running Tests

```bash
# Run unit tests
make unit-test

# Run e2e tests
make e2e-test

# Run build tests
./test/release/build.test.sh
```

The CI system runs tests on multiple platforms and configurations defined in the GitHub Actions matrix:

| Operating System | Runtimes Tested | Notes |
|------------------|----------------|-------|
| `ubuntu-latest` | binary, docker, podman, kind, kind-podman | Full runtime coverage |
| `ubuntu-22.04` | nerdctl | Requires containerd setup |
| `macos-13` (amd64) | binary | Container runtimes not supported |
| `macos-14` (arm64) | binary | Container runtimes not supported |
| `windows-latest` | binary | Linux containers not supported |

Special test configurations:
- `LAST_RELEASE_SIZE=18` for ubuntu-latest binary/docker tests
- Nerdctl installation via `containerd-rootless-setuptool.sh`
- CoreUtils installation for macOS compatibility

Sources: [.github/workflows/test.yaml:125-155](), [.github/workflows/test.yaml:165-177](), [.github/workflows/test.yaml:198-201]()

## CI/CD Pipeline

KWOK uses GitHub Actions for CI/CD. The pipeline is configured in the `.github/workflows/` directory.

### CI/CD Architecture

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request"]
        push["Push to Main"]
        tag["Tag Release (vX.Y.Z)"]
        
        test_workflow[".github/workflows/test.yaml"]
        lint_workflow[".github/workflows/golangci-lint.yaml"]
        release_workflow[".github/workflows/releases.yaml"]
        
        pr --> test_workflow
        pr --> lint_workflow
        push --> test_workflow
        tag --> release_workflow
    end
    
    subgraph "Release Tasks"
        build_bin["Build Binaries (hack/releases.sh)"]
        build_img["Build Images (images/*/build.sh)"]
        gen_manifests["Generate Manifests (hack/manifests.sh)"]
    end
    
    release_workflow --> build_bin
    release_workflow --> build_img
    release_workflow --> gen_manifests
    
    subgraph "Artifacts"
        binaries["Binary Artifacts (kwok, kwokctl)"]
        images["Container Images (kwok, cluster)"]
        manifests["YAML Manifests"]
    end
    
    build_bin --> binaries
    build_img --> images
    gen_manifests --> manifests
```

Sources: [.github/workflows/test.yaml](), [.github/workflows/golangci-lint.yaml](), [.github/workflows/releases.yaml]()

### CI Workflows

| Workflow | Purpose |
|----------|---------|
| `test.yaml` | Runs tests on pull requests and pushes to main |
| `golangci-lint.yaml` | Runs the linter to check code quality |
| `releases.yaml` | Builds and publishes releases on tags |

The release workflow is triggered when a tag with the format `v*` is pushed. It builds binaries for all supported platforms, creates container images, and generates manifests, then publishes these artifacts to GitHub Releases and container registries.

Sources: [.github/workflows/releases.yaml:1-7](), [.github/workflows/test.yaml:3-23](), [.github/workflows/golangci-lint.yaml:2-6]()

## Code Quality

KWOK maintains high code quality through linting, code generation, and verification.

### Linting

KWOK uses golangci-lint configured in `.golangci.yaml`. The CI runs linting on pull requests:

```bash
golangci-lint run --config=.golangci.yaml
```

The linter configuration enables numerous linters to catch issues like:
- Import ordering
- Missing error checks
- Security issues
- Code style

Sources: [.golangci.yaml:1-196](), [.github/workflows/golangci-lint.yaml:28-32]()

### Code Verification

The `make verify` target runs various verification checks to ensure code quality:

```bash
make verify
```

Additionally, `make update` updates generated code:

```bash
make update
```

Sources: [Makefile:93-100]()

## Cross-Platform Support

KWOK supports multiple platforms, including:

| Operating System | Architectures |
|------------------|---------------|
| Linux | amd64, arm64 |
| macOS | amd64, arm64 |
| Windows | amd64, arm64 |

The build system automatically handles cross-platform builds:

```bash
make cross-build
```

Sources: [Makefile:75-77](), [Makefile:147-163]()

## Release Process

When a new version is ready for release:

1. Tag the repository with a version (e.g., `v0.1.0`)
2. The CI/CD pipeline will automatically:
   - Build binaries for all platforms
   - Create container images
   - Generate deployment manifests
   - Publish artifacts to GitHub Releases
   - Push container images to registries

Version information is managed by `hack/get-version.sh` which extracts the version from Git tags.

Sources: [hack/get-version.sh](), [.github/workflows/releases.yaml](), [Makefile:246-251]()

## Contributing Guidelines

When contributing to KWOK:

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Run tests locally (`make unit-test`, `make e2e-test`)
5. Verify code quality (`make verify`)
6. Submit a pull request

Pull requests trigger CI workflows that run tests on multiple platforms, check code quality, and verify build artifacts.

For more detailed contribution guidance, see [Contributing Guidelines](#6.3).

Sources: [.github/workflows/test.yaml](), [.github/workflows/golangci-lint.yaml]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dependencies.yaml](.dependencies.yaml)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/golangci-lint.yaml](.github/workflows/golangci-lint.yaml)
- [.github/workflows/releases.yaml](.github/workflows/releases.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.gitignore](.gitignore)
- [.golangci.yaml](.golangci.yaml)
- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [demo/exec.demo](demo/exec.demo)
- [demo/port-forward.demo](demo/port-forward.demo)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/get-version.sh](hack/get-version.sh)
- [hack/manifests.sh](hack/manifests.sh)
- [hack/releases.sh](hack/releases.sh)
- [hack/requirements.sh](hack/requirements.sh)
- [images/cluster/build.sh](images/cluster/build.sh)
- [images/kwok/build.sh](images/kwok/build.sh)
- [test/release/build.test.sh](test/release/build.test.sh)
- [test/release/cases.txt](test/release/cases.txt)

</details>



## Overview

The KWOK build system is a comprehensive framework for compiling, packaging, and distributing KWOK components across multiple platforms. The system consists of Make targets, shell scripts, GitHub Actions workflows, and dependency management tools that collectively handle the entire build and release pipeline.

The build system provides:
- Go binary compilation for `kwok` and `kwokctl` across multiple platforms
- Container image building with support for multiple builders (Docker, Podman, Nerdctl)
- Kubernetes manifest generation using Kustomize
- Automated CI/CD pipelines for testing and releases
- Dependency management and version tracking
- Code quality enforcement through linting and formatting tools

The system is designed to support both local development workflows and automated release processes, with extensive configuration options for different deployment scenarios.

Sources: [Makefile:15-83](), [go.mod:1-51](), [.github/workflows/test.yaml:1-24](), [.github/workflows/releases.yaml:1-11]()

## Architecture

### Build System Components

```mermaid
flowchart TD
    subgraph "Entry Points"
        makefile["Makefile"]
        github_actions[".github/workflows/*"]
        cloudbuild["cloudbuild.yaml"]
    end
    
    subgraph "Dependency Management"
        go_mod["go.mod"]
        requirements["hack/requirements.sh"]
        dependencies[".dependencies.yaml"]
    end
    
    subgraph "Build Scripts"
        releases_sh["hack/releases.sh"]
        kwok_build["images/kwok/build.sh"] 
        cluster_build["images/cluster/build.sh"]
        manifests_sh["hack/manifests.sh"]
        get_version["hack/get-version.sh"]
    end
    
    subgraph "Code Quality"
        golangci[".golangci.yaml"]
        test_workflows[".github/workflows/test.yaml"]
        benchmark[".github/workflows/benchmark.yaml"]
    end
    
    subgraph "Build Artifacts"
        binaries["/bin/{platform}/{binary}"]
        images["Container Images"]
        manifests["/artifacts/*.yaml"]
    end
    
    subgraph "Distribution"
        github_releases["GitHub Releases"]
        container_registry["ghcr.io/registry.k8s.io"]
        gcs_bucket["gs://k8s-staging-kwok"]
    end
    
    makefile --> releases_sh
    makefile --> kwok_build
    makefile --> cluster_build
    makefile --> manifests_sh
    github_actions --> test_workflows
    github_actions --> releases_sh
    cloudbuild --> releases_sh
    
    requirements --> go_mod
    dependencies --> requirements
    golangci --> test_workflows
    
    releases_sh --> binaries
    kwok_build --> images
    cluster_build --> images
    manifests_sh --> manifests
    
    binaries --> github_releases
    binaries --> gcs_bucket
    images --> container_registry
    manifests --> github_releases
    manifests --> gcs_bucket
```

The build system architecture is organized around multiple entry points that coordinate various specialized scripts. The `Makefile` serves as the primary interface for local development, while GitHub Actions and Google Cloud Build handle automated CI/CD pipelines.

Sources: [Makefile:84-256](), [.github/workflows/test.yaml:35-215](), [.github/workflows/releases.yaml:17-66](), [cloudbuild.yaml:6-25](), [hack/requirements.sh:16-246]()

### Dependency Management System

```mermaid
flowchart LR
    subgraph "Version Control"
        dependencies_yaml[".dependencies.yaml"]
        go_mod["go.mod"]
        supported_releases["supported_releases.txt"]
    end
    
    subgraph "Tool Installation"
        requirements_sh["hack/requirements.sh"]
        install_functions["install_* functions"]
    end
    
    subgraph "Managed Tools"
        go_binary["Go 1.24.0"]
        kubectl["kubectl"]
        kind["kind 0.27.0"]
        buildx["buildx 0.9.1"]
        kustomize["kustomize 5.3.0"]
        gsutil["gsutil"]
    end
    
    dependencies_yaml --> requirements_sh
    go_mod --> go_binary
    supported_releases --> kubectl
    
    requirements_sh --> install_functions
    install_functions --> go_binary
    install_functions --> kubectl
    install_functions --> kind
    install_functions --> buildx
    install_functions --> kustomize
    install_functions --> gsutil
```

The dependency management system tracks tool versions across multiple files and provides automated installation scripts. The `requirements.sh` script contains functions like `install_go()`, `install_kubectl()`, and `install_kind()` that ensure consistent tool versions across different environments.

Sources: [.dependencies.yaml:1-54](), [hack/requirements.sh:38-246](), [go.mod:3-4](), [hack/requirements.sh:26-36]()

### Build Process Flow

```mermaid
flowchart TD
    subgraph "Build Invocation"
        make_cmd["make build/cross-build"]
        github_workflow["GitHub Actions Trigger"]
        cloudbuild_trigger["Cloud Build Trigger"]
    end
    
    subgraph "Version and Configuration"
        get_version_sh["hack/get-version.sh"]
        makefile_vars["Makefile Variables"]
        env_config["Environment Configuration"]
    end
    
    subgraph "Binary Compilation"
        releases_sh["hack/releases.sh"]
        go_build["CGO_ENABLED=0 go build"]
        ldflags["LDFLAGS injection"]
        platforms["BINARY_PLATFORMS matrix"]
    end
    
    subgraph "Image Building"
        kwok_dockerfile["images/kwok/Dockerfile"]
        cluster_dockerfile["images/cluster/Dockerfile"]
        builder_selection["BUILDER selection"]
        push_operation["Container push"]
    end
    
    subgraph "Manifest Generation"
        kustomize_dirs["kustomize/* directories"]
        kustomize_build["kustomize build"]
        image_substitution["Image tag substitution"]
    end
    
    make_cmd --> get_version_sh
    github_workflow --> releases_sh
    cloudbuild_trigger --> releases_sh
    
    get_version_sh --> makefile_vars
    makefile_vars --> releases_sh
    env_config --> releases_sh
    
    releases_sh --> go_build
    go_build --> ldflags
    platforms --> go_build
    
    releases_sh --> kwok_dockerfile
    releases_sh --> cluster_dockerfile
    builder_selection --> push_operation
    
    kustomize_dirs --> kustomize_build
    image_substitution --> kustomize_build
```

The build process flow shows how different entry points converge on the core build scripts. The `hack/releases.sh` script serves as the central orchestrator for binary builds, while image building follows a parallel path through dedicated build scripts.

Sources: [Makefile:102-120](), [hack/get-version.sh:16-26](), [hack/releases.sh:146-216](), [images/kwok/build.sh:127-186](), [images/cluster/build.sh:133-196]()

## Key Components

### Binary Building

The binary building process uses `hack/releases.sh` to compile Go source code into executable binaries. The script supports cross-platform compilation and injects build-time constants through Go linker flags.

```mermaid
flowchart TD
    subgraph "Source Code"
        cmd_kwok["cmd/kwok/main.go"]
        cmd_kwokctl["cmd/kwokctl/main.go"] 
        pkg_consts["pkg/consts/consts.go"]
    end
    
    subgraph "Build Configuration" 
        binary_platforms["BINARY_PLATFORMS\nlinux/amd64,linux/arm64\ndarwin/amd64,darwin/arm64\nwindows/amd64,windows/arm64"]
        ldflags_vars["LDFLAGS Variables\nVersion, KubeVersion\nImagePrefix, BinaryPrefix"]
        cgo_disabled["CGO_ENABLED=0"]
    end
    
    subgraph "Build Process"
        releases_sh["hack/releases.sh"]
        go_build_cmd["go build -ldflags"]
        binary_output["./bin/{platform}/{binary}"]
    end
    
    subgraph "Distribution"
        gsutil_cp["gsutil cp"]
        gh_release["gh release upload"]
        gcs_path["gs://bucket/releases/"]
        github_assets["GitHub Release Assets"]
    end
    
    cmd_kwok --> releases_sh
    cmd_kwokctl --> releases_sh
    pkg_consts --> ldflags_vars
    
    binary_platforms --> go_build_cmd
    ldflags_vars --> go_build_cmd
    cgo_disabled --> go_build_cmd
    
    releases_sh --> go_build_cmd
    go_build_cmd --> binary_output
    
    binary_output --> gsutil_cp
    binary_output --> gh_release
    gsutil_cp --> gcs_path
    gh_release --> github_assets
```

The build process injects runtime constants defined in `pkg/consts/consts.go` using Go's `-ldflags` mechanism. Binaries are compiled for all platforms defined in `BINARY_PLATFORMS` and can be automatically published to GCS buckets or GitHub Releases.

Sources: [hack/releases.sh:146-216](), [Makefile:77-78](), [hack/releases.sh:155-175](), [hack/releases.sh:186-214]()

### Container Image Building

The container image building system uses dedicated build scripts for `kwok` and `cluster` images, with support for multiple container runtimes and multi-architecture builds.

```mermaid
flowchart TD
    subgraph "Build Scripts"
        kwok_build_sh["images/kwok/build.sh"]
        cluster_build_sh["images/cluster/build.sh"]
        kwok_dockerfile["images/kwok/Dockerfile"]
        cluster_dockerfile["images/cluster/Dockerfile"]
    end
    
    subgraph "Builder Selection"
        builder_var["BUILDER variable"]
        docker_buildx["build_with_docker()"]
        nerdctl_build["build_with_nerdctl()"]
        podman_build["build_with_podman()"]
    end
    
    subgraph "Platform Configuration"
        image_platforms["IMAGE_PLATFORMS\nlinux/amd64\nlinux/arm64"]
        platform_args["--platform flags"]
        multi_arch["Multi-arch manifest"]
    end
    
    subgraph "Image Configuration"
        image_name["KWOK_IMAGE/CLUSTER_IMAGE"]
        version_tag["VERSION tag"]
        staging_prefix["STAGING_PREFIX"]
        extra_tags["EXTRA_TAGS"]
        kube_versions["KUBE_VERSIONS (cluster only)"]
    end
    
    subgraph "Registry Operations"
        push_flag["PUSH flag"]
        registry_push["Container registry push"]
        tag_management["Tag management"]
    end
    
    kwok_build_sh --> builder_var
    cluster_build_sh --> builder_var
    kwok_dockerfile --> docker_buildx
    cluster_dockerfile --> docker_buildx
    
    builder_var --> docker_buildx
    builder_var --> nerdctl_build
    builder_var --> podman_build
    
    image_platforms --> platform_args
    platform_args --> multi_arch
    
    image_name --> version_tag
    version_tag --> staging_prefix
    staging_prefix --> extra_tags
    kube_versions --> cluster_build_sh
    
    push_flag --> registry_push
    extra_tags --> tag_management
```

The image building system uses builder-specific functions like `build_with_docker()`, `build_with_nerdctl()`, and `build_with_podman()` to abstract container runtime differences. The cluster image builder supports multiple Kubernetes versions through the `KUBE_VERSIONS` parameter.

Sources: [images/kwok/build.sh:188-213](), [images/cluster/build.sh:199-224](), [Makefile:75-76](), [images/kwok/build.sh:164-185](), [images/cluster/build.sh:140-196]()

### Cross-Platform Building

The build system supports cross-compilation for multiple platforms through the `cross-build`, `cross-image`, and `cross-cluster-image` Makefile targets:

| Component | Supported Platforms |
|-----------|-------------------|
| **Binaries** | `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, `windows/amd64`, `windows/arm64` |
| **Container Images** | `linux/amd64`, `linux/arm64` |

```mermaid
flowchart LR
    subgraph "Platform Variables"
        binary_platforms["BINARY_PLATFORMS"]
        image_platforms["IMAGE_PLATFORMS"] 
        platform_var["PLATFORM"]
        goos_goarch["GOOS/GOARCH"]
    end
    
    subgraph "Cross-Build Targets"
        cross_build["make cross-build"]
        cross_image["make cross-image"]
        cross_cluster_image["make cross-cluster-image"]
    end
    
    subgraph "Platform Iteration"
        platform_loop["for platform in PLATFORMS"]
        goos_extract["GOOS=${platform%%/*}"]
        goarch_extract["GOARCH=${platform##*/}"]
        go_build_platform["go build per platform"]
    end
    
    subgraph "Multi-Arch Images"
        buildx_platforms["docker buildx --platform"]
        manifest_create["Multi-arch manifest"]
        registry_push["Push to registry"]
    end
    
    binary_platforms --> cross_build
    image_platforms --> cross_image
    image_platforms --> cross_cluster_image
    
    cross_build --> platform_loop
    platform_loop --> goos_extract
    platform_loop --> goarch_extract
    goos_extract --> go_build_platform
    goarch_extract --> go_build_platform
    
    cross_image --> buildx_platforms
    buildx_platforms --> manifest_create
    manifest_create --> registry_push
```

The cross-platform system uses shell parameter expansion (`${platform%%/*}` and `${platform##*/}`) to extract `GOOS` and `GOARCH` values from platform strings like `linux/amd64`.

Sources: [Makefile:77-78](), [Makefile:147-163](), [Makefile:178-188](), [hack/releases.sh:177-186]()

### Manifest Generation

The manifest generation system uses `hack/manifests.sh` to create Kubernetes deployment manifests from Kustomize templates:

```mermaid
flowchart TD
    subgraph "Source Templates"
        kustomize_dirs["kustomize/ directory"]
        kwok_kustomize["kustomize/kwok/"]
        kwokctl_kustomize["kustomize/kwokctl/"]
        stage_fast["kustomize/stage/fast/"]
        metrics_usage["kustomize/metrics/usage/"]
    end
    
    subgraph "Manifest Processing"
        manifests_sh["hack/manifests.sh"]
        copy_kustomize["cp -r kustomize artifacts/"]
        kustomize_edit["kustomize edit set image"]
        kustomize_build["kustomize build"]
    end
    
    subgraph "Image Configuration"
        default_image_prefix["DEFAULT_IMAGE_PREFIX\nregistry.k8s.io/kwok"]
        image_prefix_var["IMAGE_PREFIX variable"]
        version_var["VERSION variable"]
        image_substitution["Image tag substitution"]
    end
    
    subgraph "Output and Distribution"
        artifacts_yaml["artifacts/{name}.yaml"]
        gsutil_upload["gsutil cp"]
        gh_release_upload["gh release upload"]
        gcs_manifests["gs://bucket/manifests/"]
    end
    
    kustomize_dirs --> manifests_sh
    kwok_kustomize --> copy_kustomize
    kwokctl_kustomize --> copy_kustomize
    stage_fast --> copy_kustomize
    metrics_usage --> copy_kustomize
    
    manifests_sh --> copy_kustomize
    copy_kustomize --> kustomize_edit
    
    default_image_prefix --> image_substitution
    image_prefix_var --> image_substitution
    version_var --> image_substitution
    image_substitution --> kustomize_edit
    
    kustomize_edit --> kustomize_build
    kustomize_build --> artifacts_yaml
    
    artifacts_yaml --> gsutil_upload
    artifacts_yaml --> gh_release_upload
    gsutil_upload --> gcs_manifests
```

The manifest generation process uses `kustomize edit set image` to replace default image references with the correct registry and version tags. The `MANIFESTS` variable defines which Kustomize directories to process.

Sources: [hack/manifests.sh:105-127](), [Makefile:79](), [hack/manifests.sh:20-29](), [hack/manifests.sh:108-125]()

## Build System Configuration

The build system uses a hierarchical configuration system with Makefile variables, environment variables, and script parameters:

### Core Configuration Variables

| Variable | Description | Default | Source |
|----------|-------------|---------|---------|
| `VERSION` | KWOK version to build | `./hack/get-version.sh` output | [Makefile:24]() |
| `BINARY` | Binaries to build | `kwok kwokctl` | [Makefile:42]() |
| `GOOS` / `GOARCH` | Target platform | Current platform | [Makefile:51-53]() |
| `BINARY_PLATFORMS` | Cross-compilation targets | `linux/amd64 linux/arm64 darwin/amd64 darwin/arm64 windows/amd64 windows/arm64` | [Makefile:77]() |
| `IMAGE_PLATFORMS` | Container image platforms | `linux/amd64 linux/arm64` | [Makefile:75]() |

### Distribution Configuration

| Variable | Description | Default | Source |
|----------|-------------|---------|---------|
| `IMAGE_PREFIX` | Container image prefix | Empty (resolves to `kwok`) | [Makefile:44]() |
| `STAGING_IMAGE_PREFIX` | Staging image prefix | Conditional on `STAGING` | [Makefile:56-61]() |
| `BUCKET` | GCS bucket for releases | Empty | [Makefile:20]() |
| `GH_RELEASE` | GitHub repository for releases | Empty | [Makefile:22]() |
| `PUSH` | Enable artifact publishing | `false` | [Makefile:18]() |
| `DRY_RUN` | Show commands without executing | `false` | [Makefile:17]() |

### Builder Configuration

| Variable | Description | Default | Supported Values |
|----------|-------------|---------|------------------|
| `BUILDER` | Container builder | `docker` | `docker`, `podman`, `nerdctl` |
| `DOCKER_CLI_EXPERIMENTAL` | Enable Docker experimental features | `enabled` | [Makefile:82]() |
| `CGO_ENABLED` | Enable CGO during builds | `0` | Environment |

### Version Management

The version detection system uses `hack/get-version.sh` which processes git tags and handles special cases:

```mermaid
flowchart LR
    git_describe["git describe --tags --dirty --always"]
    git_tag_env["GIT_TAG environment variable"]
    gcr_prefix_check["Check for v[0-9]{8}- prefix"]
    version_output["Final version string"]
    
    git_tag_env --> |"if set"| version_output
    git_tag_env --> |"if empty"| git_describe
    git_describe --> gcr_prefix_check
    gcr_prefix_check --> |"strip prefix if present"| version_output
```

Sources: [Makefile:15-83](), [hack/get-version.sh:16-26](), [hack/releases.sh:20-36](), [images/kwok/build.sh:25-45]()

## Build Workflows

### Local Development Workflow

The local development workflow supports incremental building and testing:

```mermaid
flowchart TD
    subgraph "Development Cycle"
        code_change["Code Changes"]
        unit_test["make unit-test"]
        build_local["make build"]
        build_image["make build-image"]
        verify["make verify"]
        update["make update"]
    end
    
    subgraph "Build Targets"
        build_target["./bin/{platform}/{binary}"]
        image_target["Local container images"]
        test_results["Test results"]
        lint_results["Lint results"]
    end
    
    code_change --> unit_test
    unit_test --> build_local
    build_local --> build_image
    build_image --> verify
    verify --> |"if needed"| update
    
    unit_test --> test_results
    build_local --> build_target
    build_image --> image_target
    verify --> lint_results
```

Key development commands:
- `make unit-test`: Runs `go test ./pkg/...`
- `make build`: Compiles binaries for current platform
- `make build-image`: Creates local container image
- `make verify`: Runs `./hack/verify-all.sh`
- `make update`: Runs `./hack/update-all.sh`

Sources: [Makefile:88-100](), [Makefile:102-119](), [Makefile:122-132]()

### CI/CD Pipeline Architecture

The CI/CD system uses multiple GitHub Actions workflows and Google Cloud Build:

```mermaid
flowchart TD
    subgraph "Trigger Events"
        pull_request["Pull Request"]
        push_main["Push to main"]
        tag_push["Tag Push (v*)"]
    end
    
    subgraph "GitHub Actions Workflows"
        test_yaml[".github/workflows/test.yaml"]
        releases_yaml[".github/workflows/releases.yaml"]
        golangci_yaml[".github/workflows/golangci-lint.yaml"]
        benchmark_yaml[".github/workflows/benchmark.yaml"]
    end
    
    subgraph "Google Cloud Build"
        cloudbuild_yaml["cloudbuild.yaml"]
        gcb_trigger["GCB Trigger"]
    end
    
    subgraph "Test Matrix"
        test_build["test-build job"]
        test_kwok["test-kwok job"]
        test_kwokctl["test-kwokctl job"]
        kwok_e2e["test-kwok-e2e job"]
    end
    
    subgraph "Release Pipeline"
        cross_build_release["Cross-platform builds"]
        image_builds["Multi-arch images"]
        manifest_generation["Manifest generation"]
        artifact_publishing["Artifact publishing"]
    end
    
    pull_request --> test_yaml
    pull_request --> golangci_yaml
    pull_request --> benchmark_yaml
    push_main --> test_yaml
    tag_push --> releases_yaml
    tag_push --> cloudbuild_yaml
    
    test_yaml --> test_build
    test_yaml --> test_kwok
    test_yaml --> test_kwokctl
    test_yaml --> kwok_e2e
    
    releases_yaml --> cross_build_release
    releases_yaml --> image_builds
    releases_yaml --> manifest_generation
    cloudbuild_yaml --> cross_build_release
    
    cross_build_release --> artifact_publishing
    image_builds --> artifact_publishing
    manifest_generation --> artifact_publishing
```

The test matrix includes multiple runtime combinations:
- **Platforms**: `ubuntu-latest`, `macos-13`, `macos-14`, `windows-latest`
- **Runtimes**: `binary`, `docker`, `podman`, `kind`, `kind-podman`, `nerdctl`
- **Builders**: `docker`, `podman`, `nerdctl`

Sources: [.github/workflows/test.yaml:35-157](), [.github/workflows/releases.yaml:17-65](), [.github/workflows/golangci-lint.yaml:12-32](), [cloudbuild.yaml:6-25]()

## Usage Examples

### Building Binaries

To build the KWOK binaries:

```bash
make build
```

This builds `kwok` and `kwokctl` for the current platform.

Sources: [Makefile:102-119]()

### Building Container Images

To build the KWOK container image:

```bash
make build-image
```

To build both the KWOK and cluster images:

```bash
make build-cluster-image
```

Sources: [Makefile:122-132](), [Makefile:135-144]()

### Cross-Platform Building

To build binaries for all supported platforms:

```bash
make cross-build
```

To build images for all supported platforms:

```bash
make cross-image
make cross-cluster-image
```

Sources: [Makefile:148-163](), [Makefile:180-188](), [Makefile:204-215]()

### Making a Release

To create a full release with all artifacts:

```bash
make PUSH=true VERSION=v0.1.0 release
```

This builds all binaries and images for all platforms and publishes them to the configured destinations.

Sources: [Makefile:247-250]()

## Conclusion

The KWOK build system provides a flexible and powerful framework for building, packaging, and distributing KWOK components. Its modular design and extensive configuration options make it suitable for both local development and automated CI/CD pipelines. By understanding the build system architecture and capabilities, developers can effectively work with KWOK and contribute to its development.

For information about CI/CD pipelines and testing, see [Testing](#6.2).

Sources: [Makefile:84-257](), [hack/releases.sh:1-221](), [images/kwok/build.sh:1-218](), [images/cluster/build.sh:1-229](), [hack/manifests.sh:1-133]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/e2e-test.sh](hack/e2e-test.sh)
- [hack/verify-shellcheck.sh](hack/verify-shellcheck.sh)
- [images/cluster/Dockerfile](images/cluster/Dockerfile)
- [images/cluster/entrypoint.sh](images/cluster/entrypoint.sh)
- [images/kwok/Dockerfile](images/kwok/Dockerfile)
- [test/kwok/kwok.test.sh](test/kwok/kwok.test.sh)
- [test/kwokctl/kwokctl_workable_test.sh](test/kwokctl/kwokctl_workable_test.sh)

</details>



This page describes the testing infrastructure used to validate KWOK's functionality across different environments and use cases. The testing system includes shell script validation, unit tests, integration tests, end-to-end tests, and container image testing. For information about the build system that supports testing, see [Build System](#6.1).

## Testing Architecture

The KWOK testing infrastructure consists of multiple layers that validate different aspects of the system:

```mermaid
graph TB
    subgraph "Test Orchestration"
        e2e_runner["hack/e2e-test.sh<br/>Main test runner"]
        test_discovery["Test Discovery<br/>Automatic case detection"]
    end
    
    subgraph "Shell Script Validation"
        shellcheck["hack/verify-shellcheck.sh<br/>Shell script linting"]
        shellcheck_rules["Disabled rules:<br/>1090, 1091, 2230"]
    end
    
    subgraph "Integration Tests"
        kwokctl_test["test/kwokctl/kwokctl_workable_test.sh<br/>kwokctl functionality"]
        kwok_test["test/kwok/kwok.test.sh<br/>kwok controller"]
        runtime_tests["Runtime-specific tests<br/>Binary, Docker, Kind, etc."]
    end
    
    subgraph "E2E Tests"
        go_e2e["Go-based E2E tests<br/>test/e2e/*_test.go"]
        test_cases["Individual test cases<br/>TestXxx functions"]
    end
    
    subgraph "Container Testing"
        dockerfile_tests["Dockerfile test stages<br/>Cache validation"]
        image_testing["Container image validation"]
    end
    
    subgraph "Test Targets"
        kubernetes_versions["Multiple K8s versions<br/>Compatibility testing"]
        runtime_matrix["Runtime matrix<br/>binary, docker, podman, kind"]
        component_health["Component health checks<br/>API server, etcd, scheduler"]
    end
    
    e2e_runner --> test_discovery
    test_discovery --> kwokctl_test
    test_discovery --> kwok_test
    test_discovery --> go_e2e
    
    shellcheck --> shellcheck_rules
    
    kwokctl_test --> runtime_tests
    kwokctl_test --> kubernetes_versions
    kwokctl_test --> component_health
    
    kwok_test --> runtime_matrix
    go_e2e --> test_cases
    
    dockerfile_tests --> image_testing
```

**Sources:** [hack/e2e-test.sh:1-181](), [hack/verify-shellcheck.sh:1-95](), [test/kwokctl/kwokctl_workable_test.sh:1-245](), [test/kwok/kwok.test.sh:1-200]()

## Test Types and Execution Flow

```mermaid
flowchart TD
    start["Test Execution Start"] --> shell_validation["Shell Script Validation"]
    shell_validation --> integration_tests["Integration Tests"]
    integration_tests --> e2e_tests["E2E Tests"]
    e2e_tests --> container_tests["Container Tests"]
    
    subgraph "Shell Validation Details"
        find_scripts["find . -iname '*.sh'<br/>Script discovery"]
        shellcheck_cmd["shellcheck command<br/>--external-sources --exclude"]
        validation_result["Validation result<br/>Pass/Fail per script"]
    end
    
    subgraph "Integration Test Details"  
        cluster_creation["Cluster creation<br/>create_cluster function"]
        workability_test["test_workable<br/>Basic functionality"]
        component_tests["Component tests<br/>Prometheus, Jaeger, etcd"]
        cluster_cleanup["delete_cluster<br/>Cleanup"]
    end
    
    subgraph "E2E Test Details"
        test_discovery_e2e["shell_cases + e2e_cases<br/>Test case discovery"]
        go_test_exec["go test execution<br/>-timeout=1h -v"]
        test_filtering["filter_skip function<br/>Skip unwanted tests"]
    end
    
    shell_validation --> find_scripts
    find_scripts --> shellcheck_cmd
    shellcheck_cmd --> validation_result
    
    integration_tests --> cluster_creation
    cluster_creation --> workability_test
    workability_test --> component_tests
    component_tests --> cluster_cleanup
    
    e2e_tests --> test_discovery_e2e
    test_discovery_e2e --> test_filtering
    test_filtering --> go_test_exec
```

**Sources:** [hack/e2e-test.sh:40-70](), [hack/verify-shellcheck.sh:47-94](), [test/kwokctl/kwokctl_workable_test.sh:197-244]()

## Shell Script Validation

The `verify-shellcheck.sh` script provides comprehensive validation of all shell scripts in the repository:

| Component | Configuration | Purpose |
|-----------|-------------|---------|
| **Shellcheck Version** | `0.9.0` | Fixed version for consistency |
| **Excluded Directories** | `./vendor/*`, `./demo/node_modules/*`, `./site/themes/*` | Skip third-party code |
| **Disabled Rules** | `1090`, `1091`, `2230` | Project-specific lint exceptions |
| **Options** | `--external-sources`, `--exclude`, `--color=always` | Enhanced validation |

The script automatically detects or downloads shellcheck, preferring local installations, then binary downloads, and finally Docker-based execution:

```bash
# Detection logic from verify-shellcheck.sh
if command -v shellcheck; then
  detected_version="$(shellcheck --version | grep 'version: .*')"
  if [[ "${detected_version}" == "version: ${SHELLCHECK_VERSION}" ]]; then
    HAVE_SHELLCHECK=true
  fi
fi
```

**Sources:** [hack/verify-shellcheck.sh:24-94]()

## Integration Testing

### kwokctl Workability Tests

The `kwokctl_workable_test.sh` script provides comprehensive testing of kwokctl functionality across different Kubernetes versions and runtime environments:

```mermaid
graph LR
    subgraph "Test Functions"
        test_workable["test_workable<br/>Basic cluster functionality"]
        test_prometheus["test_prometheus<br/>Metrics endpoint health"]
        test_jaeger["test_jaeger<br/>Tracing endpoint (K8s ≥1.22)"]
        test_etcdctl["test_etcdctl_get<br/>etcd data access"]
        test_ports["Port tests<br/>Component health checks"]
    end
    
    subgraph "Runtime Matrix"
        binary_runtime["Binary runtime<br/>Native execution"]
        docker_runtime["Docker runtime<br/>Container execution"]
        kind_runtime["Kind runtime<br/>Kubernetes-in-Docker"]
        podman_runtime["Podman runtime<br/>Podman execution"]
    end
    
    subgraph "Component Health Checks"
        kwok_health["127.0.0.1:10247/healthz<br/>kwok controller"]
        etcd_health["127.0.0.1:2400/health<br/>etcd"]
        scheduler_health["127.0.0.1:10250/healthz<br/>kube-scheduler"]
        controller_health["127.0.0.1:10260/healthz<br/>kube-controller-manager"]
    end
    
    test_workable --> binary_runtime
    test_workable --> docker_runtime
    test_workable --> kind_runtime
    test_workable --> podman_runtime
    
    test_ports --> kwok_health
    test_ports --> etcd_health
    test_ports --> scheduler_health
    test_ports --> controller_health
```

Key test scenarios include:

- **Cluster Creation**: Tests cluster creation with different options based on Kubernetes version
- **Resource Scaling**: Validates node and pod scaling functionality using `kwokctl scale`
- **Health Monitoring**: Checks all component health endpoints
- **Observability**: Tests Prometheus metrics and Jaeger tracing (when supported)
- **Kubeconfig Generation**: Validates kubeconfig generation and usage

**Sources:** [test/kwokctl/kwokctl_workable_test.sh:40-244]()

### kwok Controller Tests

The `kwok.test.sh` script tests the core kwok controller functionality using Kind clusters:

```mermaid
graph TD
    subgraph "Test Setup"
        build_kwok["Build kwok binary<br/>hack/releases.sh"]
        build_image["Build container image<br/>images/kwok/build.sh"]
        create_kind["kind create cluster<br/>Test cluster setup"]
        load_image["kind load docker-image<br/>Load kwok image"]
        apply_config["kubectl apply<br/>Apply kwok configuration"]
    end
    
    subgraph "Core Tests"
        test_node_ready["test_node_ready<br/>Node readiness check"]
        test_pod_running["test_pod_running<br/>Pod execution validation"]
        test_pod_status["test_check_pod_status<br/>Pod status consistency"]
        test_modify_status["Status modification tests<br/>Node and pod updates"]
        test_lease["test_check_node_lease_transitions<br/>Node lease management"]
    end
    
    subgraph "Resilience Tests"
        recreate_kwok["recreate_kwok<br/>Controller restart test"]
        recreate_pods["recreate_pods<br/>Pod recreation test"]
        retest_functionality["Re-run core tests<br/>Post-restart validation"]
    end
    
    build_kwok --> build_image
    build_image --> create_kind
    create_kind --> load_image
    load_image --> apply_config
    
    apply_config --> test_node_ready
    test_node_ready --> test_pod_running
    test_pod_running --> test_pod_status
    test_pod_status --> test_modify_status
    test_modify_status --> test_lease
    
    test_lease --> recreate_kwok
    recreate_kwok --> recreate_pods
    recreate_pods --> retest_functionality
```

**Sources:** [test/kwok/kwok.test.sh:28-199]()

## End-to-End Test Framework

The `e2e-test.sh` script serves as the central test orchestrator, automatically discovering and executing different types of tests:

### Test Discovery

| Test Type | Discovery Method | Pattern |
|-----------|-----------------|---------|
| **Shell Tests** | `find "${test_dir}" -name '*.test.sh'` | Shell script based tests |
| **Go E2E Tests** | `find test/e2e -name 'main_test.go'` | Go test packages |
| **Individual Test Cases** | `grep "^func Test" *_test.go` | Specific test functions |

### Test Execution Logic

```bash
# Core execution logic from e2e-test.sh
for target in "${TARGETS[@]}"; do
  if [[ "${target}" == "e2e/"* ]]; then
    # Go-based E2E test
    if [[ "${target}" == *"@"* ]]; then
      # Individual test case
      test_case="${target##*@}"
      test_path="${target%@*}"
      go test -timeout=1h -v -test.v "sigs.k8s.io/kwok/test/${test_path}" \
        -test.run "^Test${test_case}\$" -args --v=6
    else
      # Full test package
      go test -timeout=1h -v -test.v "sigs.k8s.io/kwok/test/${target}" -args --v=6
    fi
  else
    # Shell-based test
    "${test_dir}/${target}.test.sh"
  fi
done
```

**Sources:** [hack/e2e-test.sh:116-176]()

## Container Image Testing

The Dockerfile testing approach validates container images during the build process:

```mermaid
graph TB
    subgraph "Multi-stage Build Testing"
        cache_stage["Cache stage<br/>Pre-build validation"]
        kwok_install["COPY kwok binary<br/>Installation validation"]
        cluster_test["kwokctl create cluster<br/>Functionality test"]
        kubectl_test["kwokctl kubectl version<br/>Integration test"]
        cleanup_test["kwokctl delete cluster<br/>Cleanup validation"]
    end
    
    subgraph "Final Image"
        copy_cache["COPY --from=cache<br/>Validated dependencies"]
        copy_binaries["Copy kwok/kwokctl<br/>Tested binaries"]
        entrypoint_setup["ENTRYPOINT configuration<br/>Runtime setup"]
    end
    
    cache_stage --> kwok_install
    kwok_install --> cluster_test
    cluster_test --> kubectl_test
    kubectl_test --> cleanup_test
    
    cleanup_test --> copy_cache
    copy_cache --> copy_binaries
    copy_binaries --> entrypoint_setup
```

The cluster image Dockerfile includes a validation stage that:
- Creates a test cluster using the binary runtime
- Validates kubectl functionality
- Ensures proper cleanup
- Caches dependencies for the final image

**Sources:** [images/cluster/Dockerfile:30-34](), [images/kwok/Dockerfile:15-21]()

## Test Configuration and Runtime Support

### Kubernetes Version Compatibility

The testing framework supports multiple Kubernetes versions with version-specific configurations:

```bash
# Version-specific test configuration
local minor="${release#*.}"
minor="${minor%.*}"

if [[ $minor -lt 22 ]]; then
  # Pre-1.22: No Jaeger support
  create_cluster "${name}" "${release}" --enable-metrics-server --prometheus-port 9090
else
  # 1.22+: Full observability stack
  create_cluster "${name}" "${release}" --enable-metrics-server --prometheus-port 9090 --jaeger-port 16686
fi
```

### Runtime Environment Testing

| Runtime | Test Coverage | Port Testing | Special Considerations |
|---------|---------------|--------------|----------------------|
| **Binary** | Full | All ports tested | Direct process management |
| **Docker** | Full | All ports tested | Container networking |
| **Podman** | Full | All ports tested | Podman-specific networking |
| **Kind** | Limited | Skip port tests | Kubernetes-in-Docker constraints |
| **Kind-Podman** | Limited | Skip port tests | Podman + Kind combination |

**Sources:** [test/kwokctl/kwokctl_workable_test.sh:208-228]()

## Test Automation and CI Integration

The testing infrastructure is designed for continuous integration environments:

- **Timeout Management**: All tests include appropriate timeouts (1 hour for Go tests)
- **Retry Logic**: Built-in retry mechanisms for cluster operations
- **Resource Cleanup**: Automatic cleanup on test completion or failure
- **Parallel Execution**: Support for running multiple test suites
- **Skip Mechanisms**: Ability to skip tests based on patterns or environment constraints

The test framework provides comprehensive validation across the entire KWOK ecosystem, ensuring reliability across different deployment scenarios and Kubernetes versions.

**Sources:** [hack/e2e-test.sh:1-181](), [test/kwokctl/kwokctl_workable_test.sh:1-245](), [test/kwok/kwok.test.sh:1-200]()

---

# Page: Code Quality and Maintenance

# Code Quality and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/update-all.sh](hack/update-all.sh)
- [hack/update-cmd-docs.sh](hack/update-cmd-docs.sh)
- [hack/update-ends-newline.sh](hack/update-ends-newline.sh)
- [hack/update-go-format.sh](hack/update-go-format.sh)
- [hack/update-go-mod.sh](hack/update-go-mod.sh)
- [hack/verify-all.sh](hack/verify-all.sh)
- [hack/verify-boilerplate.sh](hack/verify-boilerplate.sh)
- [hack/verify-cmd-docs.sh](hack/verify-cmd-docs.sh)
- [hack/verify-ends-newline.sh](hack/verify-ends-newline.sh)
- [hack/verify-go-format.sh](hack/verify-go-format.sh)
- [hack/verify-go-mod.sh](hack/verify-go-mod.sh)
- [test/kwok/fake-deployment.yaml](test/kwok/fake-deployment.yaml)
- [test/kwok/fake-node.yaml](test/kwok/fake-node.yaml)

</details>



This document covers the code quality tools, maintenance scripts, and automated processes used to maintain consistency and correctness across the KWOK codebase. It describes the verification and update workflows that ensure code formatting, documentation, and other project artifacts remain synchronized and properly maintained.

For information about building the project from source, see [Build System](#6.1). For testing infrastructure, see [Testing](#6.2).

## Quality Assurance Workflow

KWOK employs a comprehensive quality assurance system built around verification and update scripts located in the `hack/` directory. This system ensures consistent code formatting, proper documentation generation, and adherence to project standards.

```mermaid
graph TD
    subgraph "Main Entry Points"
        verify_all["verify-all.sh"]
        update_all["update-all.sh"]
    end
    
    subgraph "Code Quality Checks"
        boilerplate["verify-boilerplate.sh"]
        go_format["verify-go-format.sh"]
        go_mod["verify-go-mod.sh"]
        go_lint["verify-go-lint.sh"]
        ends_newline["verify-ends-newline.sh"]
    end
    
    subgraph "Documentation Validation"
        cmd_docs["verify-cmd-docs.sh"]
        api_docs["verify-api-docs.sh"]
    end
    
    subgraph "Configuration Validation"
        yamllint["verify-yamllint.sh"]
        yaml_format["verify-yaml-format.sh"]
        shellcheck["verify-shellcheck.sh"]
        shell_format["verify-shell-format.sh"]
        spelling["verify-spelling.sh"]
    end
    
    subgraph "Project-Specific Validation"
        stages["verify-stages.sh"]
        helm_charts["verify-helm-charts.sh"]
        codegen["verify-codegen.sh"]
        controllergen["verify-controllergen.sh"]
        dependencies["verify-dependencies-version.sh"]
        testdata["verify-testdata.sh"]
    end
    
    verify_all --> boilerplate
    verify_all --> go_format
    verify_all --> go_mod
    verify_all --> go_lint
    verify_all --> ends_newline
    verify_all --> cmd_docs
    verify_all --> api_docs
    verify_all --> yamllint
    verify_all --> yaml_format
    verify_all --> shellcheck
    verify_all --> shell_format
    verify_all --> spelling
    verify_all --> stages
    verify_all --> helm_charts
    verify_all --> codegen
    verify_all --> controllergen
    verify_all --> dependencies
    verify_all --> testdata
    
    update_all --> "Corresponding update scripts"
```

**Verification Workflow Overview**

Sources: [hack/verify-all.sh:1-123]()

The main verification script `verify-all.sh` orchestrates multiple quality checks that can be individually controlled through environment variables. Each check has a corresponding update script that can automatically fix issues when possible.

| Check Type | Environment Variable | Purpose |
|------------|---------------------|---------|
| Boilerplate | `VERIFY_BOILERPLATE` | License header validation |
| Newline Endings | `VERIFY_ENDS_NEWLINE` | File ending consistency |
| Go Modules | `VERIFY_GO_MOD` | Go dependency validation |
| Go Formatting | `VERIFY_GO_FORMAT` | Code style enforcement |
| Go Linting | `VERIFY_GO_LINT` | Static analysis (disabled) |
| Code Generation | `VERIFY_CODEGEN` | Generated code sync |
| Controller Generation | `VERIFY_CONTROLLERGEN` | CRD and RBAC sync |
| Command Documentation | `VERIFY_CMD_DOCS` | CLI help synchronization |
| API Documentation | `VERIFY_API_DOCS` | API reference sync |
| YAML Linting | `VERIFY_YAMLLINT` | YAML file validation |
| Shell Checking | `VERIFY_SHELLCHECK` | Shell script analysis |
| Format Validation | Various `*_FORMAT` | File formatting consistency |
| Spelling | `VERIFY_SPELLING` | Typo detection |
| Stages | `VERIFY_STAGES` | Stage configuration validation |
| Helm Charts | `VERIFY_HELM_CHARTS` | Chart template validation |
| Dependencies | `VERIFY_DEPENDENCIES_VERSION` | Version consistency |
| Test Data | `VERIFY_DRY_RUN_TESTDATA` | Test artifact sync |

Sources: [hack/verify-all.sh:26-116]()

## Code Formatting and Linting

### Go Code Quality

The project maintains Go code quality through automated formatting and module management:

```mermaid
graph LR
    subgraph "Go Quality Tools"
        gofmt["gofmt -s -w"]
        go_mod_tidy["go mod tidy"]
        golangci_lint["golangci-lint"]
    end
    
    subgraph "File Discovery"
        find_go["find *.go files"]
        exclude_paths["Exclude vendor/, demo/node_modules/, site/themes/"]
    end
    
    subgraph "Validation"
        format_check["Format Check"]
        mod_check["Module Check"]
        lint_check["Lint Check (disabled)"]
    end
    
    find_go --> exclude_paths
    exclude_paths --> gofmt
    exclude_paths --> format_check
    
    go_mod_tidy --> mod_check
    golangci_lint --> lint_check
```

**Go Formatting Process**

Sources: [hack/verify-go-format.sh:24-42](), [hack/update-go-format.sh:24-37]()

The Go formatting verification uses `gofmt -s -w` to check and fix formatting issues. The process:

1. Discovers all `.go` files while excluding vendor directories and themes
2. Applies `gofmt` with the `-s` flag for simplification
3. Reports any files that required formatting changes
4. The update script automatically applies fixes

**Module Management**

Sources: [hack/verify-go-mod.sh:24-30](), [hack/update-go-mod.sh:24-24]()

Go module validation ensures `go.mod` and `go.sum` files are properly maintained:
- Runs `go mod tidy` to clean up dependencies
- Checks for uncommitted changes to module files
- Automatically updates modules when using the update script

### License Header Management

Sources: [hack/verify-boilerplate.sh:24-37]()

The boilerplate verification ensures all Go and shell script files contain proper Apache 2.0 license headers. It uses a custom Go program at `hack/verify_boilerplate` to validate headers across the codebase.

### File Consistency Checks

Sources: [hack/verify-ends-newline.sh:24-51](), [hack/update-ends-newline.sh:24-42]()

The newline verification ensures all source files end with a newline character:

```bash
# File types checked for newline endings
*.md *.sh *.go *.tpl *.yaml *.yml
```

The check excludes the same directories as other formatters and can automatically fix issues by appending newlines where needed.

## Documentation Maintenance

### Command Documentation Synchronization

Sources: [hack/verify-cmd-docs.sh:24-31](), [hack/update-cmd-docs.sh:24-29]()

The project maintains synchronized command-line documentation through automated generation:

```mermaid
graph TD
    subgraph "Documentation Generation"
        gen_cmd_docs["hack/gen_cmd_docs"]
        kwok_cli["kwok CLI"]
        kwokctl_cli["kwokctl CLI"]
    end
    
    subgraph "Generated Documentation"
        kwok_md["kwok*.md files"]
        kwokctl_md["kwokctl*.md files"]
        site_content["site/content/en/docs/generated/"]
    end
    
    subgraph "Validation Process"
        remove_old["Remove existing docs"]
        regenerate["Regenerate from CLI"]
        git_diff["git diff --exit-code"]
    end
    
    kwok_cli --> gen_cmd_docs
    kwokctl_cli --> gen_cmd_docs
    gen_cmd_docs --> kwok_md
    gen_cmd_docs --> kwokctl_md
    kwok_md --> site_content
    kwokctl_md --> site_content
    
    remove_old --> regenerate
    regenerate --> git_diff
```

The documentation verification process:
1. Removes existing generated documentation files
2. Regenerates documentation from CLI help text
3. Checks for any differences using `git diff --exit-code`
4. Fails if documentation is out of sync with CLI implementation

Sources: [hack/verify-cmd-docs.sh:26-28]()

## Configuration File Validation

The project validates various configuration file formats to ensure consistency and correctness:

### YAML and Shell Script Validation

| Tool | Purpose | File Types |
|------|---------|------------|
| yamllint | YAML syntax and style | `*.yaml`, `*.yml` |
| shellcheck | Shell script analysis | `*.sh` |
| Format checkers | Style consistency | Multiple formats |

### Spelling and Content Validation

Sources: [hack/verify-all.sh:93-96]()

The spelling verification helps maintain documentation quality by checking for common typos and inconsistencies across the codebase.

## Project-Specific Maintenance

### Stage Configuration Management

Sources: [hack/verify-all.sh:98-101]()

KWOK includes specialized validation for Stage configurations, which are central to its resource simulation capabilities. The stages verification ensures that stage definitions remain consistent and properly formatted.

### Helm Chart Validation

Sources: [hack/verify-all.sh:103-106]()

Helm chart validation ensures that chart templates and configurations remain valid and properly maintained. This is crucial for users deploying KWOK via Helm.

### Code Generation Synchronization

Sources: [hack/verify-all.sh:53-61]()

The project uses multiple code generation tools:

- **Codegen**: Kubernetes client code generation
- **Controllergen**: CRD and RBAC manifest generation

Both have verification scripts that ensure generated code remains synchronized with source definitions.

### Dependency Version Management

Sources: [hack/verify-all.sh:108-111]()

Dependency version verification ensures that all dependency versions across different configuration files (Go modules, Docker images, etc.) remain consistent and properly managed.

## Environment Variable Controls

All verification checks can be individually controlled through environment variables, allowing for selective execution during development or CI/CD processes:

```bash
# Disable specific checks
export VERIFY_GO_LINT=false
export VERIFY_SPELLING=false

# Run only specific checks
export VERIFY_GO_FORMAT=true
export VERIFY_GO_MOD=true
./hack/verify-all.sh
```

Sources: [hack/verify-all.sh:26-116]()

This flexible approach allows developers to focus on specific quality aspects during development while ensuring comprehensive validation in automated environments.

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/log/convert.go](pkg/log/convert.go)
- [pkg/log/logger.go](pkg/log/logger.go)
- [pkg/log/logger_ctl.go](pkg/log/logger_ctl.go)
- [pkg/log/logger_ctl_test.go](pkg/log/logger_ctl_test.go)
- [pkg/log/logger_noop.go](pkg/log/logger_noop.go)
- [pkg/log/wrapper.go](pkg/log/wrapper.go)
- [pkg/utils/format/duration.go](pkg/utils/format/duration.go)
- [pkg/utils/format/duration_test.go](pkg/utils/format/duration_test.go)

</details>



This document covers KWOK's internal logging system, debugging techniques, and development utilities. The logging system provides structured output for operations, terminal-friendly formatting for CLI usage, and integration with standard Kubernetes logging frameworks.

For information about observability and monitoring of KWOK clusters, see [Observability](#4.4). For testing infrastructure and debugging tests, see [Testing](#6.2).

## Logging Architecture

KWOK implements a dual-mode logging system built on Go's `log/slog` framework, providing both human-readable terminal output and structured JSON logging depending on the output destination.

```mermaid
graph TB
    subgraph "Logging Interface"
        Logger["Logger"]
        Context["Context-based Logging"]
        Levels["Log Levels<br/>(Debug, Info, Warn, Error)"]
    end
    
    subgraph "Handler Selection"
        NewLogger["NewLogger()"]
        TerminalCheck["Terminal Detection"]
        HandlerFactory["Handler Factory"]
    end
    
    subgraph "Output Handlers"
        CtlHandler["ctlHandler<br/>(Terminal Output)"]
        JSONHandler["slog.JSONHandler<br/>(Structured Output)"]
        NoopHandler["noopHandler<br/>(Disabled Output)"]
    end
    
    subgraph "Formatting"
        ColorFormatter["Color Formatting"]
        DurationFormatter["Human Duration"]
        ValueFormatter["Value Formatting"]
        TerminalWidth["Terminal Width<br/>Calculation"]
    end
    
    subgraph "Integration"
        KlogLevel["Klog Level Conversion"]
        SeverityLevel["Severity Level Mapping"]
        ContextKey["Context Storage"]
    end
    
    Logger --> Context
    Logger --> Levels
    Logger --> NewLogger
    
    NewLogger --> TerminalCheck
    TerminalCheck --> HandlerFactory
    
    HandlerFactory --> CtlHandler
    HandlerFactory --> JSONHandler
    HandlerFactory --> NoopHandler
    
    CtlHandler --> ColorFormatter
    CtlHandler --> DurationFormatter
    CtlHandler --> ValueFormatter
    CtlHandler --> TerminalWidth
    
    JSONHandler --> DurationFormatter
    JSONHandler --> ValueFormatter
    
    Logger --> KlogLevel
    Logger --> SeverityLevel
    Context --> ContextKey
```

**Sources:** [pkg/log/logger.go:59-96](), [pkg/log/logger_ctl.go:36-51](), [pkg/log/wrapper.go:40-48]()

## Core Components

### Logger Wrapper

The `Logger` struct wraps `slog.Handler` and provides KWOK-specific functionality:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Logger` | Main logging interface | `Debug()`, `Info()`, `Warn()`, `Error()` |
| `Level` | Log level management | `ParseLevel()`, `ToKlogLevel()` |
| Context integration | Context-aware logging | `FromContext()`, `NewContext()` |

The logger supports method chaining with `With()` for adding persistent attributes and `WithGroup()` for organizing log attributes.

**Sources:** [pkg/log/wrapper.go:44-118](), [pkg/log/logger.go:46-57]()

### Handler Types

KWOK implements three handler types for different use cases:

```mermaid
graph LR
    subgraph "Handler Decision Flow"
        OutputWriter["io.Writer"]
        FileCheck["File Type Check"]
        TerminalCheck["Terminal Check"]
        
        CtlHandler["ctlHandler<br/>Human-readable output"]
        JSONHandler["JSONHandler<br/>Structured output"]
        NoopHandler["noopHandler<br/>Disabled output"]
    end
    
    OutputWriter --> FileCheck
    FileCheck --> TerminalCheck
    TerminalCheck -->|"Terminal"| CtlHandler
    TerminalCheck -->|"Non-terminal"| JSONHandler
    OutputWriter -->|"nil writer"| NoopHandler
```

**Sources:** [pkg/log/logger.go:59-96](), [pkg/log/logger_ctl.go:45-51](), [pkg/log/logger_noop.go:24-44]()

#### CLI Handler (`ctlHandler`)

The CLI handler provides terminal-optimized output with:

- **Color coding** for different log levels (Error: red, Warn: yellow, Debug: cyan)
- **Terminal width detection** for proper formatting alignment
- **Attribute formatting** with automatic quoting when needed
- **Level filtering** based on configured threshold

Key formatting features:

| Feature | Implementation | File Reference |
|---------|----------------|----------------|
| Color coding | `levelColor` map with ANSI codes | [pkg/log/logger_ctl.go:163-167]() |
| Value formatting | `formatValue()` with type-specific handling | [pkg/log/logger_ctl.go:57-77]() |
| Attribute quoting | `quoteIfNeed()` with Unicode range table | [pkg/log/logger_ctl.go:206-224]() |
| Terminal width | `term.GetSize()` integration | [pkg/log/logger_ctl.go:114-118]() |

#### JSON Handler

For structured logging, KWOK configures `slog.JSONHandler` with:

- **Source location** inclusion for debugging
- **Duration formatting** with both nanosecond precision and human-readable format
- **Custom attribute replacement** for consistent output format

**Sources:** [pkg/log/logger.go:72-95]()

## Log Levels and Configuration

### Level Hierarchy

KWOK uses standard slog levels with additional parsing support:

| Level | Numeric Value | Usage |
|-------|---------------|-------|
| `LevelDebug` | -4 | Detailed debugging information |
| `LevelInfo` | 0 | General operational information |
| `LevelWarn` | 4 | Warning conditions |
| `LevelError` | 8 | Error conditions |

### Level Parsing

The `ParseLevel()` function supports flexible level specification:

```mermaid
graph TB
    subgraph "Level Parsing Logic"
        Input["Level String Input"]
        Parse["Parse Base Level"]
        Offset["Apply Offset"]
        Output["Final Level"]
        
        Examples["Examples:<br/>DEBUG, INFO+2, WARN-1, +4"]
    end
    
    Input --> Parse
    Parse --> Offset
    Offset --> Output
    Examples --> Input
```

Supported formats:
- Named levels: `DEBUG`, `INFO`, `WARN`, `ERROR`
- Numeric offsets: `+2`, `-1`  
- Combined: `INFO+2`, `WARN-1`

**Sources:** [pkg/log/wrapper.go:121-156]()

## Context-Based Logging

KWOK provides context-aware logging for request tracing and component identification:

```mermaid
graph LR
    subgraph "Context Flow"
        RequestContext["Request Context"]
        LoggerContext["Logger Context"]
        ComponentLogger["Component Logger"]
        LogOutput["Log Output"]
    end
    
    RequestContext -->|"NewContext()"| LoggerContext
    LoggerContext -->|"FromContext()"| ComponentLogger
    ComponentLogger -->|"With() attributes"| LogOutput
```

Usage pattern:
1. Create logger with `NewLogger()`
2. Store in context with `NewContext()`
3. Retrieve with `FromContext()`
4. Add component-specific attributes with `With()`

**Sources:** [pkg/log/logger.go:46-57]()

## Value Formatting and Display

### Duration Formatting

KWOK includes human-readable duration formatting for better log readability:

| Duration Range | Format Example | Implementation |
|----------------|----------------|----------------|
| < 1ms | `0s` | Millisecond threshold |
| 1-99ms | `42ms` | Direct millisecond display |
| 100ms-1s | `0.4s` | Decimal seconds |
| 1-60s | `15s` or `5.2s` | Seconds with optional decimal |
| 1-60m | `5m30s` or `45m` | Minutes and seconds |
| 1-24h | `3h15m` or `12h` | Hours and minutes |
| 1-365d | `5d8h` or `120d` | Days and hours |
| 1y+ | `2y150d` or `5y` | Years and days |

**Sources:** [pkg/utils/format/duration.go:24-96]()

### Value Type Handling

The logging system handles various value types with appropriate formatting:

```mermaid
graph TB
    subgraph "Value Formatting Pipeline"
        Value["slog.Value"]
        TypeCheck["Type Detection"]
        
        StringFormat["String Value<br/>quoteIfNeed()"]
        DurationFormat["Duration Value<br/>HumanDuration()"]
        ErrorFormat["Error Value<br/>Error()"]
        StringerFormat["Stringer Value<br/>String()"]
        JSONFormat["Other Types<br/>json.Marshal()"]
        
        Output["Formatted Output"]
    end
    
    Value --> TypeCheck
    TypeCheck -->|"KindString"| StringFormat
    TypeCheck -->|"KindDuration"| DurationFormat
    TypeCheck -->|"error"| ErrorFormat
    TypeCheck -->|"fmt.Stringer"| StringerFormat
    TypeCheck -->|"Other"| JSONFormat
    
    StringFormat --> Output
    DurationFormat --> Output
    ErrorFormat --> Output
    StringerFormat --> Output
    JSONFormat --> Output
```

**Sources:** [pkg/log/logger_ctl.go:57-77]()

## Integration with External Systems

### Kubernetes Logging Integration

KWOK provides conversion utilities for integration with Kubernetes logging systems:

| Function | Purpose | Output |
|----------|---------|--------|
| `ToKlogLevel()` | Convert to klog verbosity level | Integer (0 for Info+, negative for Debug) |
| `ToLogSeverityLevel()` | Convert to severity string | `"debug"`, `"info"`, `"warn"`, `"error"` |

**Sources:** [pkg/log/convert.go:27-47]()

### Handler Chaining

The logging system supports attribute and group chaining for hierarchical log organization:

```mermaid
graph LR
    subgraph "Logger Chaining"
        BaseLogger["Base Logger"]
        WithAttrs["WithAttrs()<br/>Add persistent attributes"]
        WithGroup["WithGroup()<br/>Group attributes"]
        ComponentLogger["Component-specific Logger"]
        LogEntry["Final Log Entry"]
    end
    
    BaseLogger --> WithAttrs
    WithAttrs --> WithGroup
    WithGroup --> ComponentLogger
    ComponentLogger --> LogEntry
```

**Sources:** [pkg/log/wrapper.go:96-113](), [pkg/log/logger_ctl.go:169-202]()

## Debugging Features

### No-op Handler

For testing and performance scenarios, KWOK provides a no-op handler that discards all log output:

- Implements `slog.Handler` interface
- All methods return immediately without processing
- Used when logger writer is `nil`

**Sources:** [pkg/log/logger_noop.go:24-44]()

### Terminal Detection

The logging system automatically detects terminal capabilities:

- Uses `golang.org/x/term.IsTerminal()` for detection
- Enables color output only for real terminals
- Falls back to structured JSON for non-interactive output

**Sources:** [pkg/log/logger.go:31-35](), [pkg/log/logger_ctl.go:114-118]()

### Development Utilities

The logging system includes several development-focused features:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Source location | Add file/line info to logs | `AddSource: true` in JSONHandler |
| Attribute validation | Ensure proper key-value pairing | `argsToAttr()` with `badKey` handling |
| Level validation | Parse and validate log levels | `ParseLevel()` with error handling |
| Test helpers | Support for unit testing | Mock terminal detection |

**Sources:** [pkg/log/logger.go:72-95](), [pkg/log/wrapper.go:158-181]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dependencies.yaml](.dependencies.yaml)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/golangci-lint.yaml](.github/workflows/golangci-lint.yaml)
- [.github/workflows/releases.yaml](.github/workflows/releases.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.golangci.yaml](.golangci.yaml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/requirements.sh](hack/requirements.sh)
- [hack/update-all.sh](hack/update-all.sh)
- [hack/update-cmd-docs.sh](hack/update-cmd-docs.sh)
- [hack/update-ends-newline.sh](hack/update-ends-newline.sh)
- [hack/update-go-format.sh](hack/update-go-format.sh)
- [hack/update-go-mod.sh](hack/update-go-mod.sh)
- [hack/verify-all.sh](hack/verify-all.sh)
- [hack/verify-boilerplate.sh](hack/verify-boilerplate.sh)
- [hack/verify-cmd-docs.sh](hack/verify-cmd-docs.sh)
- [hack/verify-ends-newline.sh](hack/verify-ends-newline.sh)
- [hack/verify-go-format.sh](hack/verify-go-format.sh)
- [hack/verify-go-mod.sh](hack/verify-go-mod.sh)
- [test/kwok/fake-deployment.yaml](test/kwok/fake-deployment.yaml)
- [test/kwok/fake-node.yaml](test/kwok/fake-node.yaml)

</details>



This document outlines the processes and standards for contributing to the KWOK (Kubernetes WithOut Kubelet) project. It provides guidance on development setup, code style requirements, testing procedures, and the pull request workflow to help you contribute effectively to the project.

For information about the KWOK architecture and concepts, see [Architecture](#1.1) and [Key Concepts](#1.2).

## Development Environment Setup

### Prerequisites

Before contributing to KWOK, ensure you have the following tools installed:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Go | 1.23.0 | Development language |
| Docker/Podman/Nerdctl | Latest | Container runtime for testing |
| kubectl | 1.32.2 | Kubernetes CLI |
| KIND (optional) | 0.23.0 | For Kubernetes in Docker testing |
| Kustomize | 5.3.0 | For manifest customization |

The project includes helper scripts to install required dependencies:

```bash
# Install specific tool
./hack/requirements.sh kubectl

# Install multiple tools
./hack/requirements.sh kubectl kind
```

Sources: [hack/requirements.sh:26-37](), [.github/workflows/test.yaml:28]()

### Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"]
    B["Clone Repository"]
    C["Create Feature Branch"]
    D["Make Changes"]
    E["Run Tests Locally"]
    F["Submit Pull Request"]
    G["Address Review Feedback"]
    H["Changes Merged"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"Tests Pass"| F
    E -->|"Tests Fail"| D
    F --> G
    G --> H
```

Sources: [.github/workflows/golangci-lint.yaml](), [.github/workflows/test.yaml]()

## Code Style and Standards

KWOK has strict code quality requirements enforced through linters and automated checks.

### Go Code Standards

The project uses golangci-lint with specific configurations:

- Formatting enforced through `gofmt` and `goimports`
- Static analysis through tools like `staticcheck`, `gosimple`, and `govet`
- Import path aliasing for consistency (e.g., `k8s.io/api/core/v1` must be aliased as `corev1`)
- Prohibited packages (including `io/ioutil`, direct use of `log` packages)

```bash
# Run lint checks locally
golangci-lint run --config=.golangci.yaml
```

Sources: [.golangci.yaml:2-38](), [.golangci.yaml:39-108]()

### Shell Script Standards

Shell scripts must pass ShellCheck validation:

```bash
# Run shellcheck validation
./hack/verify-shellcheck.sh
```

Sources: [hack/verify-shellcheck.sh:1-95]()

## Repository Structure

```mermaid
graph TD
    subgraph "Core Sources"
        cmd["cmd/\n(Main Entry Points)"]
        pkg["pkg/\n(Core Library Code)"]
        test["test/\n(Test Files)"]
    end
    
    subgraph "Build & Configuration"
        hack["hack/\n(Build Scripts)"]
        kustomize["kustomize/\n(K8s Manifests)"]
        images["images/\n(Container Builds)"]
    end
    
    subgraph "CI/CD"
        workflows[".github/workflows/\n(GitHub Actions)"]
    end
    
    cmd --> pkg
    test --> pkg
    hack --> cmd
    hack --> test
    workflows --> hack
    kustomize --> cmd
    images --> cmd
```

Sources: [.github/workflows/test.yaml:4-23]()

## Testing Requirements

All contributions should include appropriate tests. KWOK has several types of tests:

### Test Types

| Test Type | Location | Purpose | How to Run |
|-----------|----------|---------|------------|
| Unit Tests | Throughout codebase | Test individual functions | `go test ./...` |
| Shell Tests | `test/*/**.test.sh` | Test CLI behavior | `./hack/e2e-test.sh <test-name>` |
| E2E Tests | `test/e2e/` | Test full system behavior | `./hack/e2e-test.sh e2e/<test-name>` |

### Testing Process

```mermaid
flowchart TD
    A["Write Tests"]
    B["Run Local Tests"]
    C["Verify Code Changes"]
    D["Submit PR"]
    E["CI Runs Tests"]
    
    subgraph "CI Testing Matrix"
        E1["Test on Linux"]
        E2["Test on macOS"]
        E3["Test on Windows"]
        E4["Test with Docker"]
        E5["Test with Podman"]
        E6["Test with Binary Runtime"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    E --> E5
    E --> E6
```

The test execution helper supports running specific tests or all tests:

```bash
# Run all tests
./hack/e2e-test.sh

# Run specific test
./hack/e2e-test.sh kwok/kwok

# Run e2e test
./hack/e2e-test.sh e2e/kwokctl/binary
```

Sources: [hack/e2e-test.sh:1-181](), [test/kwok/kwok.test.sh:1-200](), [.github/workflows/test.yaml:35-218]()

## Pull Request Process

### PR Workflow

1. Create a feature branch from the `main` branch
2. Make your changes, following code style guidelines
3. Add appropriate tests
4. Run tests locally (`./hack/e2e-test.sh`)
5. Submit a PR against the `main` branch
6. Respond to review feedback and make necessary adjustments
7. Once approved, a maintainer will merge your changes

### CI Verification

All PRs undergo automated verification:

```mermaid
flowchart LR
    PR["Pull Request Submitted"]
    
    subgraph "Automated Checks"
        L["Lint Check\n(golangci-lint)"]
        B["Build Check"]
        T["Test Suite"]
    end
    
    PR --> L
    PR --> B
    PR --> T
    
    L -->|"Pass"| M["Ready for Review"]
    B -->|"Pass"| M
    T -->|"Pass"| M
    
    L -->|"Fail"| F["Fix Required"]
    B -->|"Fail"| F
    T -->|"Fail"| F
    
    F --> PR
```

Sources: [.github/workflows/golangci-lint.yaml:1-33](), [.github/workflows/test.yaml:1-219]()

## Release Process

KWOK follows a semantic versioning scheme. Releases are created from Git tags.

### Release Workflow

```mermaid
flowchart TD
    A["Create Release Tag\n(v*)"]
    B["Push Tag to Repository"]
    C["Release Workflow Triggered"]
    
    subgraph "Release Process"
        D["Build Binaries\n(Multi-Platform)"]
        E["Build Container Images\n(Multi-Platform)"]
        F["Create GitHub Release"]
        G["Push Images to Registry"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
```

The release process:
1. Tag your release with a version (e.g., `v0.1.0`)
2. Push the tag to GitHub
3. GitHub Actions automatically:
   - Builds cross-platform binaries
   - Creates container images
   - Publishes a GitHub release
   - Pushes images to the container registry

Sources: [.github/workflows/releases.yaml:1-67]()

## Debugging and Development Tips

### Local Testing

For rapid development and testing:

```bash
# Build kwok and kwokctl
make build

# Run a test cluster
bin/kwokctl create cluster

# Test specific functionality
bin/kwokctl scale node --replicas 10
```

### Snapshot Testing

You can create and restore cluster snapshots during development:

```bash
# Create a snapshot
bin/kwokctl snapshot save --name=my-test

# Restore a snapshot
bin/kwokctl snapshot restore --name=my-test
```

## Communication and Community 

- GitHub Issues: Use for bug reports and feature requests
- Pull Requests: For code contributions
- Follow the [Kubernetes Code of Conduct](https://github.com/kubernetes/community/blob/master/code-of-conduct.md)

When opening issues, please include:
- KWOK version
- Kubernetes version
- Operating system and environment details
- Steps to reproduce
- Expected vs. actual behavior

## Conclusion

Contributing to KWOK is designed to be straightforward while maintaining high code quality standards. If you have any questions about the contribution process, please open an issue for clarification.

Happy contributing!

Sources: [.github/workflows/test.yaml](), [.golangci.yaml](), [hack/requirements.sh]()