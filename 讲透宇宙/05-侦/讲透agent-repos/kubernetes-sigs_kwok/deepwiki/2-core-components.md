<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 2 Core Components · fetched 2026-11-19 -->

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

