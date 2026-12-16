# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/util/webhooks/webhooks_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



Agones is a Kubernetes-native platform for hosting, running, and scaling dedicated game servers. It extends Kubernetes with Custom Resource Definitions (CRDs) and control plane components to manage the lifecycle of game server processes, providing auto-scaling, allocation, health checking, and SDK integration capabilities.

This document provides a high-level overview of the Agones system architecture, its core components, and how they interact. For detailed information about specific subsystems, see:
- [Architecture](#2) for design patterns and component interactions
- [Control Plane Components](#2.1) for details on individual services
- [Custom Resource Definitions](#2.2) for CRD schemas and relationships
- [SDK Architecture](#2.3) for game server integration patterns

**Sources**: [install/helm/agones/Chart.yaml:20-21](), [build/Makefile:26-27]()

## What is Agones?

Agones provides a declarative API for managing game servers on Kubernetes. Game studios define their game server requirements using Kubernetes-style YAML manifests, and Agones handles the operational complexity of scheduling, networking, health checking, and scaling.

The system is built around five primary CRDs:
- `GameServer` - represents a single game server instance
- `Fleet` - manages a group of identical game servers
- `GameServerSet` - internal implementation detail for Fleet management (similar to Kubernetes ReplicaSets)
- `FleetAutoscaler` - automatically scales Fleets based on policies (Buffer, Counter, List, Webhook, Wasm, Schedule, Chain)
- `GameServerAllocation` - requests allocation of a ready GameServer from a Fleet

**Sources**: [site/content/en/docs/Reference/gameserver.md:1-8](), [site/content/en/docs/Reference/fleet.md:1-7]()

## System Architecture

```mermaid
graph TB
    subgraph "Control Plane (agones-system namespace)"
        Controller["agones-controller<br/>pkg/gameservers/controller.go<br/>pkg/fleets/controller.go<br/>pkg/fleetautoscalers/controller.go"]
        Allocator["agones-allocator<br/>pkg/gameserverallocations/allocator.go<br/>cmd/allocator/main.go"]
        Extensions["agones-extensions<br/>cmd/extensions/main.go<br/>Webhooks & API Extensions"]
        Ping["agones-ping<br/>cmd/ping/main.go<br/>HTTP/UDP Health Checks"]
        Processor["agones-processor<br/>cmd/processor/main.go<br/>Optional External Processing"]
    end
    
    subgraph "Custom Resources (agones.dev/v1)"
        Fleet["Fleet CRD<br/>spec.replicas<br/>spec.template<br/>spec.scheduling"]
        GS["GameServer CRD<br/>spec.ports[]<br/>spec.health<br/>spec.sdkServer"]
        GSS["GameServerSet CRD<br/>Internal/Managed by Fleet"]
        FAS["FleetAutoscaler CRD<br/>autoscaling.agones.dev/v1<br/>spec.policy.type"]
        GSA["GameServerAllocation<br/>allocation.agones.dev/v1<br/>spec.selectors"]
    end
    
    subgraph "GameServer Pod Structure"
        GamePod["Pod<br/>metadata.name<br/>spec.containers[]"]
        GameContainer["Game Container<br/>spec.template.spec.containers[0]"]
        SDKSidecar["SDK Server Sidecar<br/>agones-sdk container<br/>pkg/sdkserver/sdkserver.go<br/>gRPC: 9357, HTTP: 9358"]
    end
    
    subgraph "SDK Client Libraries"
        NodeSDK["Node.js SDK<br/>@google-cloud/agones-sdk<br/>sdks/nodejs/"]
        CSharpSDK["C# SDK<br/>AgonesSDK NuGet<br/>sdks/csharp/"]
        RustSDK["Rust SDK<br/>agones crate<br/>sdks/rust/"]
        UnitySDK["Unity SDK<br/>com.googleforgames.agones<br/>sdks/unity/"]
        GoSDK["Go SDK<br/>agones.dev/agones/pkg/sdk<br/>sdks/go/"]
    end
    
    Controller -->|"reconciles"| Fleet
    Controller -->|"reconciles"| GS
    Controller -->|"reconciles"| FAS
    
    Fleet -->|"creates/manages"| GSS
    GSS -->|"creates GameServers"| GS
    GS -->|"creates Pod with sidecar"| GamePod
    
    GamePod --> GameContainer
    GamePod --> SDKSidecar
    
    Allocator -->|"processes"| GSA
    Allocator -->|"allocates from"| GS
    
    FAS -->|"scales"| Fleet
    
    GameContainer -->|"gRPC/HTTP"| SDKSidecar
    SDKSidecar -->|"updates status"| GS
    
    NodeSDK -.->|"used in"| GameContainer
    CSharpSDK -.->|"used in"| GameContainer
    RustSDK -.->|"used in"| GameContainer
    UnitySDK -.->|"used in"| GameContainer
    GoSDK -.->|"used in"| GameContainer
```

**Agones Component Hierarchy and Code Entity Mapping**

The Agones system consists of control plane services deployed in the `agones-system` namespace, CRDs that users interact with, and SDK components embedded in game server Pods. Each GameServer Pod contains both the game server container and an SDK sidecar that communicates with the controller via the Kubernetes API.

**Sources**: [build/Makefile:111-116](), [install/yaml/install.yaml:1-10](), [install/helm/agones/values.yaml:58-170]()

## Core Components

### Control Plane Services

The Agones control plane runs as Kubernetes Deployments in the `agones-system` namespace:

| Component | Image | Purpose | Key Files |
|-----------|-------|---------|-----------|
| `agones-controller` | `agones-controller:{VERSION}` | Reconciles GameServer, Fleet, GameServerSet, and FleetAutoscaler resources | [cmd/controller/](), [pkg/gameservers/controller.go](), [pkg/fleets/controller.go]() |
| `agones-allocator` | `agones-allocator:{VERSION}` | Handles GameServerAllocation requests via gRPC/HTTPS | [cmd/allocator/main.go](), [pkg/gameserverallocations/allocator.go]() |
| `agones-extensions` | `agones-extensions:{VERSION}` | Hosts validating/mutating webhooks and API extensions | [cmd/extensions/main.go]() |
| `agones-ping` | `agones-ping:{VERSION}` | Provides HTTP/UDP health check endpoints | [cmd/ping/main.go]() |
| `agones-processor` | `agones-processor:{VERSION}` | Optional external processing service | [cmd/processor/]() |

All components support HA deployment with configurable replica counts via Helm values:
- `agones.controller.replicas` (default: 2)
- `agones.allocator.replicas` (default: 3)
- `agones.extensions.replicas` (default: 2)

**Sources**: [install/helm/agones/values.yaml:105](), [install/helm/agones/values.yaml:165](), [install/helm/agones/values.yaml:247](), [build/Makefile:111-116]()

### SDK Server Sidecar

```mermaid
graph LR
    subgraph "GameServer Pod"
        Game["Game Container<br/>User-provided image<br/>Calls SDK methods"]
        SDK["SDK Sidecar<br/>Image: agones-sdk<br/>Container: agones-gameserver-sidecar"]
    end
    
    subgraph "SDK Server Process (pkg/sdkserver/)"
        GRPC["gRPC Server<br/>:9357<br/>proto/sdk/sdk.proto<br/>proto/sdk/alpha/alpha.proto<br/>proto/sdk/beta/beta.proto"]
        HTTP["HTTP Gateway<br/>:9358<br/>REST API mirror"]
        WQ["WorkerQueue<br/>Rate-limited updates<br/>Batches K8s API calls"]
    end
    
    K8s["Kubernetes API<br/>GameServer resource<br/>status.state<br/>status.counters<br/>status.lists"]
    
    Game -->|"SDK.Ready()<br/>SDK.SetLabel()<br/>SDK.UpdateCounter()<br/>SDK.Shutdown()"| GRPC
    Game -.->|"HTTP fallback"| HTTP
    
    GRPC --> WQ
    HTTP --> WQ
    WQ -->|"PATCH /status"| K8s
```

**SDK Server Architecture**

The SDK server runs as a sidecar container in every GameServer Pod. It exposes both gRPC (port 9357) and HTTP (port 9358) interfaces. The `WorkerQueue` batches updates to prevent API flooding, with a configurable rate limit (`agones.sdkServer.requestsRateLimit`, default 500ms).

**Sources**: [pkg/sdkserver/sdkserver.go:93-280](), [cmd/sdk-server/main.go:78-215](), [install/helm/agones/values.yaml:56-57](), [examples/gameserver.yaml:76-89]()

## Custom Resource Definitions

### GameServer Specification

A `GameServer` represents a single game server instance with its associated Pod. The core fields include:

```yaml
apiVersion: agones.dev/v1
kind: GameServer
spec:
  container: example-server           # spec.container
  ports:                               # spec.ports[]
    - name: default
      portPolicy: Dynamic              # Dynamic|Static|Passthrough|None
      containerPort: 7654
      protocol: UDP                    # UDP|TCP|TCPUDP
  health:                              # spec.health
    disabled: false
    initialDelaySeconds: 5
    periodSeconds: 5
    failureThreshold: 3
  sdkServer:                           # spec.sdkServer
    logLevel: Info
    grpcPort: 9357
    httpPort: 9358
  counters:                            # spec.counters (Beta, CountsAndLists)
    rooms:
      count: 1
      capacity: 100
  lists:                               # spec.lists (Beta, CountsAndLists)
    players:
      capacity: 10
  template:                            # spec.template (PodTemplateSpec)
    spec:
      containers:
        - name: simple-game-server
          image: us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40
```

**GameServer State Machine**: `PortAllocation → Creating → Starting → Scheduled → RequestReady → Ready → Reserved|Allocated → Shutdown`

**Sources**: [site/content/en/docs/Reference/gameserver.md:12-157](), [examples/gameserver.yaml:28-133]()

### Fleet Specification

A `Fleet` manages a group of identical GameServers, providing scale and rolling update capabilities:

```yaml
apiVersion: agones.dev/v1
kind: Fleet
spec:
  replicas: 2                          # spec.replicas
  scheduling: Packed                   # Packed|Distributed
  strategy:                            # spec.strategy
    type: RollingUpdate                # RollingUpdate|Recreate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
  priorities:                          # spec.priorities[] (Beta, CountsAndLists)
    - type: Counter
      key: rooms
      order: Ascending
  template:                            # spec.template (GameServerTemplateSpec)
    spec: {...}                        # GameServer spec
```

The `scheduling` field affects both Pod placement and scale-down selection. Fleets create `GameServerSet` resources internally (similar to Kubernetes ReplicaSets).

**Sources**: [site/content/en/docs/Reference/fleet.md:16-142](), [examples/fleet.yaml:25-114]()

### FleetAutoscaler Policies

```mermaid
graph TB
    FAS["FleetAutoscaler<br/>autoscaling.agones.dev/v1<br/>spec.policy.type"]
    
    Buffer["Buffer Policy<br/>spec.policy.buffer<br/>bufferSize, minReplicas, maxReplicas"]
    Counter["Counter Policy<br/>spec.policy.counter<br/>key, bufferSize, minCapacity, maxCapacity"]
    List["List Policy<br/>spec.policy.list<br/>key, bufferSize, minCapacity, maxCapacity"]
    Webhook["Webhook Policy<br/>spec.policy.webhook<br/>service or URL"]
    Wasm["Wasm Policy (Alpha)<br/>spec.policy.wasm<br/>WasmAutoscaler feature gate"]
    Schedule["Schedule Policy<br/>spec.policy.schedule"]
    Chain["Chain Policy<br/>spec.policy.chain"]
    
    FAS --> Buffer
    FAS --> Counter
    FAS --> List
    FAS --> Webhook
    FAS --> Wasm
    FAS --> Schedule
    FAS --> Chain
    
    Counter -.->|"requires"| CountsFeature["CountsAndLists<br/>feature gate (Beta)"]
    List -.->|"requires"| CountsFeature
```

**FleetAutoscaler Policy Types**

Each policy type implements a different scaling algorithm. Buffer maintains a fixed buffer of ready GameServers. Counter and List scale based on aggregate capacity across the Fleet. Webhook delegates to external services. The controller evaluates policies on a fixed interval (`spec.sync.fixedInterval.seconds`, default 30s).

**Sources**: [site/content/en/docs/Reference/fleetautoscaler.md:1-450](), [examples/fleetautoscaler.yaml:24-58](), [pkg/fleetautoscalers/controller.go:209-269]()

## Deployment Model

### Installation Methods

Agones can be installed via:

1. **Helm Chart** (`install/helm/agones/`):
   ```bash
   helm install agones agones/agones --namespace agones-system --create-namespace
   ```
   Configuration via `values.yaml` with 350+ configurable options.

2. **Raw Manifests** (`install/yaml/install.yaml`):
   ```bash
   kubectl apply -f https://github.com/googleforgames/agones/releases/download/v{VERSION}/install.yaml
   ```
   Pre-rendered from Helm chart for simple deployments.

Both methods install:
- CRDs (`Fleet`, `GameServer`, `GameServerSet`, `FleetAutoscaler`, `GameServerAllocation`, etc.)
- Control plane Deployments (`agones-controller`, `agones-allocator`, `agones-extensions`, `agones-ping`)
- RBAC resources (`ServiceAccount`, `ClusterRole`, `ClusterRoleBinding`)
- Webhook configurations (`ValidatingWebhookConfiguration`, `MutatingWebhookConfiguration`)
- TLS secrets for webhook and allocator mTLS

**Sources**: [install/helm/agones/Chart.yaml:17-37](), [install/yaml/install.yaml:1-200](), [build/Makefile:438-473]()

### Namespace Configuration

GameServers can be deployed to multiple namespaces. The default configuration allows GameServers in the `default` namespace:

```yaml
gameservers:
  namespaces:
    - default
  minPort: 7000
  maxPort: 8000
```

Port ranges are allocated globally across the cluster. Each GameServer with `portPolicy: Dynamic` receives a unique `hostPort` in the range `[minPort, maxPort]`.

**Sources**: [install/helm/agones/values.yaml:347-351](), [examples/gameserver.yaml:54-62]()

## SDK Integration

### Language-Specific SDKs

| Language | Package | Version File | Registry |
|----------|---------|--------------|----------|
| Node.js | `@google-cloud/agones-sdk` | [sdks/nodejs/package.json:29]() | npm |
| C# | `AgonesSDK` | [sdks/csharp/sdk/csharp-sdk.csproj:16]() | NuGet |
| Rust | `agones` | [sdks/rust/Cargo.toml:17]() | crates.io |
| Unity | `com.googleforgames.agones` | [sdks/unity/package.json:3]() | Unity Package Manager |
| Go | `agones.dev/agones/pkg/sdk` | [sdks/go/]() | Go modules |

All SDKs are version-synchronized and communicate with the SDK server sidecar via gRPC. The protobuf definitions are shared across all SDKs:
- `proto/sdk/sdk.proto` - core SDK methods (Ready, Shutdown, Health, SetLabel, etc.)
- `proto/sdk/alpha/alpha.proto` - alpha features (PlayerTracking)
- `proto/sdk/beta/beta.proto` - beta features (Counters, Lists)

**Sources**: [sdks/nodejs/package.json:1-30](), [sdks/csharp/sdk/csharp-sdk.csproj:1-37](), [sdks/rust/Cargo.toml:15-46](), [sdks/unity/package.json:1-12]()

### SDK Method Categories

```mermaid
graph LR
    subgraph "Lifecycle Methods"
        Ready["Ready()<br/>Marks GS as Ready"]
        Shutdown["Shutdown()<br/>Initiates graceful shutdown"]
        Health["Health()<br/>Periodic health ping"]
        Allocate["Allocate()<br/>Self-allocation"]
        Reserve["Reserve(duration)<br/>Temporary reservation"]
    end
    
    subgraph "Metadata Methods"
        SetLabel["SetLabel(key, value)<br/>Updates labels"]
        SetAnnotation["SetAnnotation(key, value)<br/>Updates annotations"]
    end
    
    subgraph "Counters & Lists (Beta)"
        GetCounter["GetCounter(key)<br/>Reads counter value"]
        UpdateCounter["UpdateCounter(key, amount)<br/>Increments/decrements"]
        GetList["GetList(key)<br/>Reads list values"]
        AppendListValue["AppendListValue(key, value)<br/>Adds to list"]
        DeleteListValue["DeleteListValue(key, value)<br/>Removes from list"]
    end
    
    subgraph "Player Tracking (Alpha)"
        PlayerConnect["PlayerConnect(playerID)"]
        PlayerDisconnect["PlayerDisconnect(playerID)"]
        GetPlayerCapacity["GetPlayerCapacity()"]
        SetPlayerCapacity["SetPlayerCapacity(count)"]
    end
```

**SDK Method Categories and State Transitions**

All SDK methods are implemented in [pkg/sdkserver/sdkserver.go]() and exposed via both gRPC and HTTP gateways. The SDK server batches state changes via a worker queue to minimize Kubernetes API load.

**Sources**: [pkg/sdkserver/sdkserver.go:648-676](), [site/content/en/docs/Reference/gameserver.md:144-156]()

## Build and Release System

### Build Orchestration

The build system is orchestrated by [build/Makefile]() with the following key targets:

| Target | Purpose | Outputs |
|--------|---------|---------|
| `build-images` | Builds all Docker images | `agones-controller`, `agones-allocator`, `agones-extensions`, `agones-sdk`, `agones-ping`, `agones-processor` |
| `build-sdks` | Compiles SDK binaries and packages | SDK packages for all languages |
| `build-chart` | Packages Helm chart | `install/helm/bin/agones-{VERSION}.tgz` |
| `gen-install` | Generates install.yaml | `install/yaml/install.yaml` |
| `push` | Pushes images to registry | Images to `us-docker.pkg.dev/agones-images/release` |

Images are built for multiple architectures:
- Linux amd64 (default)
- Linux arm64 (`WITH_ARM64=1`)
- Windows Server 2019/2022 (`WITH_WINDOWS=1`)

**Sources**: [build/Makefile:288-301](), [build/Makefile:436-486](), [build/Makefile:26-27]()

### Version Management

The base version is defined in [build/Makefile:27]():
```makefile
base_version = 1.57.0
```

This version is propagated to:
- Helm chart: [install/helm/agones/Chart.yaml:18-19]()
- SDK packages: [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17]()
- Docker image tags: `{REGISTRY}/agones-{component}:{VERSION}`

During development, the version includes a Git commit hash: `{base_version}-dev-{git-short-hash}`.

**Sources**: [build/Makefile:35](), [install/helm/agones/Chart.yaml:18-19](), [sdks/nodejs/package.json:29]()

## Key Features

### Multi-Cluster Allocation

GameServerAllocation can span multiple Kubernetes clusters via `GameServerAllocationPolicy` resources. The primary cluster's allocator makes gRPC calls to remote allocators with mTLS authentication:

- Client certificates: `allocator-client.default` secret
- Server certificates: `allocator-tls` secret  
- CA certificates: `allocator-client-ca` secret

Policies define cluster priority, with lower priority numbers attempted first.

**Sources**: [pkg/gameserverallocations/allocator.go:283-444](), [install/yaml/install.yaml:132-178]()

### Port Allocation Policies

Four port policies control how GameServers expose network ports:

| Policy | Description | Use Case |
|--------|-------------|----------|
| `Dynamic` | System allocates a free `hostPort` | Default, most flexible |
| `Static` | User specifies `hostPort` | Custom networking requirements |
| `Passthrough` | `containerPort` = `hostPort` (dynamic) | Game servers that need to know their external port |
| `None` | No `hostPort` allocated (Beta) | Proxy/sidecar architectures |

**Sources**: [site/content/en/docs/Reference/gameserver.md:32-45](), [examples/gameserver.yaml:45-62]()

### Counters and Lists

The Counters and Lists feature (Beta, `CountsAndLists` feature gate enabled by default) provides generic tracking capabilities:

- **Counters**: int64 values with capacity (e.g., room count, session count)
  - Operations: `GetCounter`, `UpdateCounter` (increment/decrement)
  - Used in allocation selectors and autoscaling policies

- **Lists**: String arrays with capacity (e.g., player IDs, session IDs)  
  - Operations: `GetList`, `AppendListValue`, `DeleteListValue`
  - Maximum items configurable via `gameservers.lists.maxItems` (default: 1000)

**Sources**: [site/content/en/docs/Reference/gameserver.md:89-102](), [install/helm/agones/values.yaml:356-357](), [examples/gameserver.yaml:102-114]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go

</details>



## Purpose and Scope

This document describes the overall system architecture of Agones, including how components are deployed, how they interact, and the key design patterns used throughout the system. It provides a high-level view of the architectural decisions that enable Agones to manage game servers on Kubernetes.

For detailed information on specific subsystems, see:
- Control plane component internals: [Control Plane Components](#2.1)
- CRD schemas and relationships: [Custom Resource Definitions](#2.2)
- SDK sidecar implementation: [SDK Architecture](#2.3)
- Multi-cluster allocation mechanics: [Multi-Cluster Architecture](#2.4)

---

## System Overview

Agones extends Kubernetes with custom resources and controllers to manage dedicated game server processes. The architecture follows the Kubernetes operator pattern, deploying control plane components in the `agones-system` namespace that watch and reconcile custom resources representing game servers.

### Deployment Topology

```mermaid
graph TB
    subgraph "agones-system Namespace"
        Controller["agones-controller<br/>Deployment (2 replicas)<br/>Pod: agones.dev/role=controller"]
        Extensions["agones-extensions<br/>Deployment (2 replicas)<br/>Pod: agones.dev/role=extensions"]
        Allocator["agones-allocator<br/>Deployment (3 replicas)<br/>Pod: multicluster.agones.dev/role=allocator"]
        Ping["agones-ping<br/>Deployment (2 replicas)<br/>Pod: agones.dev/role=ping"]
        
        ControllerSvc["Service: agones-controller-service<br/>webhooks port 443"]
        AllocatorSvc["Service: agones-allocator<br/>LoadBalancer/NodePort"]
        PingSvcHTTP["Service: agones-ping-http-service"]
        PingSvcUDP["Service: agones-ping-udp-service"]
    end
    
    subgraph "Game Server Namespaces"
        GS1["GameServer Pod<br/>game-container + agones-gameserver-sidecar"]
        GS2["GameServer Pod<br/>game-container + agones-gameserver-sidecar"]
        GS3["GameServer Pod<br/>game-container + agones-gameserver-sidecar"]
    end
    
    subgraph "Kubernetes API Server"
        API["kube-apiserver<br/>CRD storage<br/>Watch streams"]
    end
    
    Controller -->|watches/updates| API
    Extensions -->|validates/mutates| API
    Allocator -->|allocates| API
    
    GS1 -->|SDK updates| API
    GS2 -->|SDK updates| API
    GS3 -->|SDK updates| API
    
    API -->|informer events| Controller
    API -->|webhook requests| Extensions
    API -->|informer cache| Allocator
    
    Extensions -.->|serves| ControllerSvc
    Allocator -.->|serves| AllocatorSvc
    Ping -.->|serves| PingSvcHTTP
    Ping -.->|serves| PingSvcUDP
```

**Sources:**
- [install/helm/agones/templates/controller.yaml:1-200]()
- [install/helm/agones/templates/extensions-deployment.yaml:1-150]()
- [install/helm/agones/templates/service/allocation.yaml:1-200]()
- [install/helm/agones/templates/ping.yaml:1-150]()

---

## Core Components

### agones-controller

The primary controller that manages the lifecycle of `GameServer`, `Fleet`, `GameServerSet`, and `FleetAutoscaler` resources. Runs as a `Deployment` with 2 replicas by default, using leader election to ensure only one active controller processes reconciliation.

**Key responsibilities:**
- Port allocation via `portallocator.Interface`
- Pod creation for `GameServer` resources
- State machine transitions (PortAllocation → Creating → Starting → Scheduled → Ready)
- Health checking via `HealthController`
- Fleet scaling via `fleets.Controller`
- Autoscaling via `fleetautoscalers.Controller`

**Sources:**
- [pkg/gameservers/controller.go:75-108]()
- [cmd/controller/main.go:118-300]()

### agones-extensions

Handles admission webhooks for validation and mutation of custom resources and Pods. Separated from the controller to improve availability and reduce blast radius of webhook failures.

**Key responsibilities:**
- Mutating webhook: `gameservers.Extensions.creationMutationHandler` applies defaults to `GameServer` specs
- Validating webhook: `gameservers.Extensions.creationValidationHandler` validates `GameServer` fields
- Pod mutation: Sets `containerPort` to `hostPort` for Passthrough port policy

**Sources:**
- [pkg/gameservers/controller.go:214-226]()
- [pkg/gameservers/controller.go:257-291]()
- [install/helm/agones/templates/extensions-deployment.yaml:1-100]()

### agones-allocator

Provides allocation services via gRPC and HTTPS endpoints. Maintains an in-memory cache of `GameServer` states for fast allocation without API server round-trips.

**Key responsibilities:**
- Allocation request processing via `gameserverallocations.Allocator.allocate`
- Multi-cluster allocation coordination
- mTLS authentication for remote allocators
- Batch allocation processing

**Sources:**
- [install/helm/agones/templates/service/allocation.yaml:16-94]()
- High-level diagrams mention allocator functionality

### agones-ping

Simple UDP/HTTP service for cluster connectivity testing. Used to validate that game server traffic can reach nodes.

**Sources:**
- [install/helm/agones/templates/ping.yaml:15-150]()
- [site/content/en/docs/Installation/Install Agones/helm.md:217-251]()

---

## Resource Hierarchy and Controllers

```mermaid
graph TB
    Fleet["Fleet<br/>agones.dev/v1<br/>fleet.Controller"]
    FAS["FleetAutoscaler<br/>autoscaling.agones.dev/v1<br/>fleetautoscaler.Controller"]
    GSS["GameServerSet<br/>agones.dev/v1<br/>gameserverset.Controller"]
    GS["GameServer<br/>agones.dev/v1<br/>gameserver.Controller"]
    Pod["Pod<br/>core/v1"]
    GSA["GameServerAllocation<br/>allocation.agones.dev/v1<br/>allocator.Allocator"]
    
    Fleet -->|"creates/updates<br/>spec.replicas"| GSS
    FAS -->|"scales<br/>updates Fleet.Spec.Replicas"| Fleet
    GSS -->|"creates/deletes<br/>manages replicas"| GS
    GS -->|"creates<br/>Pod(spec.template)"| Pod
    GSA -->|"selects & allocates<br/>sets state=Allocated"| GS
    
    Fleet -.->|"controller: pkg/fleets"| FleetCtl[fleets.Controller.syncFleet]
    FAS -.->|"controller: pkg/fleetautoscalers"| FASCtl[fleetautoscalers.Controller.syncFleetAutoscaler]
    GSS -.->|"controller: pkg/gameserversets"| GSSCtl[gameserversets.Controller.syncGameServerSet]
    GS -.->|"controller: pkg/gameservers"| GSCtl[gameservers.Controller.syncGameServer]
    GSA -.->|"allocator: pkg/gameserverallocations"| AllocCtl[allocator.Allocator.allocate]
```

**Sources:**
- [pkg/gameservers/controller.go:459-502]()
- Diagram 3 from high-level system architecture

---

## Controller Architecture Pattern

All Agones controllers follow the Kubernetes controller pattern with informers and work queues:

```mermaid
graph LR
    API["Kubernetes API Server"]
    Informer["Informer<br/>SharedIndexInformer"]
    Cache["Local Cache<br/>Lister"]
    Queue["WorkerQueue<br/>RateLimiter"]
    Worker["Worker Goroutines<br/>syncHandler"]
    
    API -->|"Watch stream"| Informer
    Informer -->|"events: Add/Update/Delete"| Queue
    Informer -->|"maintains"| Cache
    Queue -->|"dequeues keys"| Worker
    Worker -->|"reads"| Cache
    Worker -->|"updates"| API
    
    Worker -.->|"on error: requeue"| Queue
```

**Implementation details:**
- Controllers use `workerqueue.WorkerQueue` with rate limiting
- The `syncHandler` function (e.g., `Controller.syncGameServer`) is invoked per work item
- Informers provide eventual consistency via local caches (`Lister` interfaces)
- Leader election ensures only one controller replica processes events (configured via `--leader-election` flag)

**Sources:**
- [pkg/gameservers/controller.go:169-174]()
- [cmd/controller/main.go:255-280]()

---

## GameServer Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> PortAllocation: GameServer created
    PortAllocation --> Creating: Port assigned
    Creating --> Starting: Pod created
    Starting --> Scheduled: Pod scheduled to node
    Scheduled --> RequestReady: SDK.Ready() called
    RequestReady --> Ready: Health check passes
    Ready --> Reserved: SDK.Reserve()
    Reserved --> Ready: Reserve timeout
    Ready --> Allocated: Allocation
    Allocated --> Ready: SDK.Ready() (if allowed)
    Ready --> Shutdown: SDK.Shutdown()
    Allocated --> Shutdown: Delete or SDK.Shutdown()
    
    Starting --> Unhealthy: Health check fails
    Scheduled --> Unhealthy: Health check fails
    Ready --> Unhealthy: Health check fails
    Allocated --> Unhealthy: Health check fails
    
    PortAllocation --> Error: Port allocation fails
    Creating --> Error: Pod creation fails
    
    Shutdown --> [*]
    Unhealthy --> [*]
    Error --> [*]
```

The state transitions are managed by:
- `Controller.syncGameServerPortAllocationState`: PortAllocation → Creating
- `Controller.syncGameServerCreatingState`: Creating → Starting
- `Controller.syncGameServerStartingState`: Starting → Scheduled
- `Controller.syncGameServerRequestReadyState`: RequestReady → Ready
- `HealthController`: monitors health and transitions to Unhealthy
- SDK Server: accepts SDK calls and updates state

**Sources:**
- [pkg/gameservers/controller.go:457-502]()
- [pkg/apis/agones/v1/gameserver.go:42-75]()

---

## SDK Server Sidecar Architecture

Every `GameServer` Pod includes an `agones-gameserver-sidecar` container that implements the SDK interface:

```mermaid
graph TB
    subgraph "GameServer Pod"
        Game["Game Container<br/>user-provided image"]
        
        subgraph "SDK Server Sidecar<br/>agones-gameserver-sidecar"
            GRPC["gRPC Server<br/>:9357<br/>sdk.proto"]
            HTTP["HTTP Gateway<br/>:9358<br/>REST API"]
            WQ["WorkerQueue<br/>Rate-limited updates"]
            Informer["GameServer Informer<br/>Local cache"]
        end
    end
    
    Game -->|"SDK.Ready()<br/>SDK.SetLabel()<br/>SDK.UpdateCounter()"| GRPC
    Game -->|"HTTP REST API"| HTTP
    
    GRPC --> WQ
    HTTP --> WQ
    
    WQ -->|"PATCH GameServer<br/>batched updates"| K8sAPI["Kubernetes API"]
    K8sAPI -->|"watch events"| Informer
    
    Informer -.->|"provides local state"| GRPC
```

**Key characteristics:**
- Sidecar injected by `Controller.sidecar()` function
- Rate limiting prevents API flooding: `--sidecar-requests-rate-limit` (default 500ms)
- Worker queue batches updates to reduce API calls
- Supports both gRPC (port 9357) and HTTP (port 9358) for SDK methods
- Environment variables: `AGONES_SDK_GRPC_PORT`, `AGONES_SDK_HTTP_PORT`

**Sources:**
- [pkg/gameservers/controller.go:669-694]()
- [site/content/en/docs/Installation/Install Agones/helm.md:206-211]()

---

## Port Allocation

Agones manages host port allocation for game servers to avoid conflicts:

```mermaid
graph TB
    GS["GameServer<br/>PortPolicy: Dynamic/Static/Passthrough/None"]
    
    PA["PortAllocator<br/>portallocator.Interface"]
    PortRange["Port Ranges<br/>--min-port / --max-port<br/>--additional-port-ranges"]
    
    Dynamic["Dynamic Policy<br/>System assigns from pool"]
    Static["Static Policy<br/>User specifies hostPort"]
    Passthrough["Passthrough Policy<br/>containerPort = hostPort"]
    None["None Policy<br/>No hostPort, containerPort only"]
    
    GS -->|"state: PortAllocation"| PA
    PA -->|"reads"| PortRange
    PA -->|"allocates"| Dynamic
    PA -->|"validates"| Static
    PA -->|"assigns"| Passthrough
    PA -->|"skips"| None
    
    PA -->|"updates GameServer.Status.Ports"| GS
```

**Port policies:**
- **Static**: User provides `hostPort` in spec, allocator validates availability
- **Dynamic**: System selects from configured port range
- **Passthrough**: System assigns `hostPort`, then sets `containerPort` to match via webhook
- **None**: No `hostPort` assigned, only `containerPort` used (requires feature gate `PortPolicyNone`)

**Sources:**
- [pkg/gameservers/controller.go:549-570]()
- [pkg/apis/agones/v1/gameserver.go:78-92]()
- [cmd/controller/main.go:185-195]()

---

## Webhook Integration

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API
    participant Ext as agones-extensions
    participant Ctrl as agones-controller
    
    Note over K8s,Ext: GameServer Creation
    K8s->>Ext: MutatingWebhook request<br/>/mutate
    Ext->>Ext: creationMutationHandler<br/>ApplyDefaults()
    Ext-->>K8s: JSON patch with defaults
    
    K8s->>Ext: ValidatingWebhook request<br/>/validate
    Ext->>Ext: creationValidationHandler<br/>Validate()
    Ext-->>K8s: Allowed: true/false
    
    K8s->>K8s: Create GameServer object
    K8s-->>Ctrl: Watch event (Add)
    
    Note over K8s,Ext: Pod Creation (Passthrough ports)
    K8s->>Ext: MutatingWebhook request<br/>/mutate (Pod)
    Ext->>Ext: creationMutationHandlerPod<br/>Set containerPort=hostPort
    Ext-->>K8s: JSON patch
    K8s->>K8s: Create Pod
```

**Webhook configuration:**
- Service: `agones-controller-service` (port 443)
- TLS certificates generated by Helm or provided via `--cert-file` and `--key-file`
- Webhook handlers registered in `gameservers.NewExtensions()`
- Separate deployment (`agones-extensions`) improves reliability

**Sources:**
- [pkg/gameservers/controller.go:214-226]()
- [pkg/gameservers/controller.go:330-389]()
- [install/helm/agones/templates/service.yaml:1-40]()

---

## High Availability and Scaling

### Controller High Availability

```mermaid
graph TB
    subgraph "agones-controller Deployment"
        Leader["Replica 1<br/>LEADER<br/>Processing events"]
        Standby["Replica 2<br/>STANDBY<br/>Watching"]
    end
    
    Lock["ConfigMap/Lease<br/>agones-controller-lock<br/>Leader election"]
    
    Leader -->|"renews lease"| Lock
    Standby -->|"attempts to acquire"| Lock
    
    Leader -->|"fails"| X[Replica 1 down]
    X -.->|"lease expires"| Lock
    Lock -.->|"acquired by"| Standby
    Standby -.->|"becomes"| NewLeader["Replica 2<br/>LEADER"]
```

Leader election configuration:
- Enabled via `--leader-election=true` flag
- Lock type: `resourcelock.LeasesResourceLock`
- Namespace: `agones-system`
- Lock name: `agones-controller-lock`

**Sources:**
- [cmd/controller/main.go:255-280]()

### Allocator Scaling

The allocator service can scale horizontally without leader election because allocation operations are stateless and use optimistic concurrency control (via Kubernetes resource versions).

**Configuration:**
- Replicas: `agones.allocator.replicas` (default 3)
- PodDisruptionBudget: `agones.allocator.pdb.minAvailable` (default 1)

**Sources:**
- [install/helm/agones/templates/service/allocation.yaml:156-193]()

---

## Resource Scheduling

Agones supports two scheduling strategies for placing `GameServer` Pods on nodes:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `Packed` | Fills nodes to capacity before using new nodes | Cost optimization, bin packing |
| `Distributed` | Spreads game servers evenly across nodes | Resilience, load distribution |

The strategy is specified in `Fleet.Spec.Scheduling` or `GameServer.Spec.Scheduling` and affects:
- Pod priority values
- Node affinity rules
- Scale-down order (via `Fleet.Spec.Priorities`)

**Sources:**
- [site/content/en/docs/Installation/Install Agones/helm.md:132-140]()
- Diagram 3 shows scheduling field in CRD hierarchy

---

## Security Model

### Service Accounts and RBAC

```mermaid
graph TB
    subgraph "Service Accounts"
        CtrlSA["agones-controller<br/>ServiceAccount"]
        AllocSA["agones-allocator<br/>ServiceAccount"]
        SDKSA["agones-sdk<br/>ServiceAccount"]
    end
    
    subgraph "Cluster Roles"
        CtrlRole["agones-controller<br/>ClusterRole"]
        AllocRole["agones-allocator<br/>ClusterRole"]
        SDKRole["agones-sdk<br/>ClusterRole"]
    end
    
    subgraph "Permissions"
        CtrlPerms["- gameservers: *<br/>- fleets: *<br/>- pods: create/delete<br/>- nodes: list/watch"]
        AllocPerms["- gameservers: list/watch/patch<br/>- gameserverallocations: create"]
        SDKPerms["- gameservers: list/patch/watch<br/>- events: create/patch"]
    end
    
    CtrlSA -.->|bound to| CtrlRole
    AllocSA -.->|bound to| AllocRole
    SDKSA -.->|bound to| SDKRole
    
    CtrlRole -.-> CtrlPerms
    AllocRole -.-> AllocPerms
    SDKRole -.-> SDKPerms
```

**Sources:**
- [install/helm/agones/templates/serviceaccounts/controller.yaml:1-100]()
- [install/helm/agones/templates/serviceaccounts/sdk.yaml:1-60]()

### Multi-Cluster mTLS

For multi-cluster allocation, allocators authenticate using mutual TLS:

- Client certificates: stored in `allocator-client.default` secret
- Server certificates: stored in `allocator-tls` secret  
- CA certificates: stored in `allocator-client-ca` secret

**Sources:**
- Diagram 6 from high-level architecture shows mTLS flow

---

## Monitoring and Metrics

Agones components expose Prometheus metrics on port 8080 at `/metrics`:

| Component | Metrics Exposed |
|-----------|-----------------|
| agones-controller | GameServer lifecycle, reconciliation duration, API latency |
| agones-allocator | Allocation requests, cache performance, gRPC latency |
| agones-extensions | Webhook requests, validation/mutation duration |

**Configuration:**
- Prometheus scraping: `agones.metrics.prometheusEnabled=true`
- Service discovery annotations: `agones.metrics.prometheusServiceDiscovery=true`
- ServiceMonitor CRDs: `agones.metrics.serviceMonitor.enabled=true`

**Sources:**
- [site/content/en/docs/Installation/Install Agones/helm.md:114-127]()
- [install/helm/agones/templates/service/allocation.yaml:118-142]()

---

## Configuration Management

### Helm Values Structure

The primary configuration mechanism is the Helm chart with values organized by component:

```
agones.
  ├── controller.* (replicas, resources, nodeSelector, etc.)
  ├── allocator.* (replicas, service type, TLS config)
  ├── extensions.* (replicas, resources)
  ├── ping.* (http/udp service config)
  ├── image.* (registry, tags, pull policy)
  ├── featureGates (alpha/beta feature toggles)
  └── metrics.* (Prometheus, Stackdriver config)
```

### Feature Gates

Feature gates enable/disable functionality:
- Format: `FeatureName=true&OtherFeature=false`
- Set via: `agones.featureGates` Helm value or `--feature-gates` flag
- Examples: `CountsAndLists`, `PlayerTracking`, `PortPolicyNone`

**Sources:**
- [site/content/en/docs/Installation/Install Agones/helm.md:89-105]()

---

## Design Decisions and Patterns

### 1. Operator Pattern with Custom Controllers

Agones uses Kubernetes custom controllers to manage game server lifecycle, leveraging Kubernetes' built-in reconciliation and watch mechanisms rather than building a separate orchestration system.

**Rationale:** Reuses Kubernetes primitives (Pods, Services), integrates with existing K8s tooling, and provides declarative configuration.

### 2. Sidecar Pattern for SDK

The SDK Server runs as a sidecar container rather than a library embedded in game servers.

**Rationale:** 
- Language-agnostic (supports any SDK via gRPC/HTTP)
- Centralized rate limiting and batching
- No changes required to existing game server binaries

### 3. Separation of Controller and Extensions

Admission webhooks run in a separate `agones-extensions` deployment from the main controller.

**Rationale:**
- Webhook failures don't affect controller operation
- Independent scaling and availability
- Clearer separation of concerns

### 4. Local Caching in Allocator

The allocator maintains an in-memory cache of `GameServer` states.

**Rationale:**
- Reduces allocation latency (no API server round-trip for reads)
- Supports high allocation request rates
- Optimistic concurrency via resource version checks

**Sources:**
- Architecture patterns evident throughout codebase structure
- [pkg/gameservers/controller.go:75-108]()

---

# Page: Control Plane Components

# Control Plane Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go

</details>



This page documents the Agones control plane components that run in the `agones-system` namespace and manage the lifecycle of GameServers, handle allocations, and provide validation webhooks. These components are deployed via Helm or raw manifests and operate as Kubernetes controllers and services.

For information about Custom Resource Definitions that these components manage, see [Custom Resource Definitions](#2.2). For SDK architecture that game servers use to communicate with the control plane, see [SDK Architecture](#2.3).

## Overview

The Agones control plane consists of five primary deployments that work together to manage game server infrastructure:

| Component | Purpose | Replicas (Default) |
|-----------|---------|-------------------|
| `agones-controller` | Manages GameServer, Fleet, GameServerSet, and FleetAutoscaler resources | 2 |
| `agones-allocator` | Handles GameServerAllocation requests via gRPC/HTTPS | 3 |
| `agones-extensions` | Provides validation and mutation webhooks for Kubernetes API extension | 2 |
| `agones-ping` | HTTP/UDP health check service for game servers | 2 |

All control plane components run in the `agones-system` namespace and use leader election (for controller) or stateless horizontal scaling (for allocator and extensions) to provide high availability.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:162-204](), [install/helm/agones/templates/controller.yaml:1-155](), [install/helm/agones/templates/service/allocation.yaml:144-156]()

## agones-controller

### Purpose and Responsibilities

The `agones-controller` deployment is the core reconciliation engine that manages the lifecycle of all Agones custom resources. It runs multiple controllers in a single binary, each responsible for a specific resource type.

```mermaid
graph TB
    subgraph "agones-controller Pod"
        Main["main.go<br/>cmd/controller/main.go"]
        GSController["GameServer Controller<br/>pkg/gameservers/controller.go"]
        FleetController["Fleet Controller<br/>pkg/fleets/controller.go"]
        GSSController["GameServerSet Controller<br/>pkg/gameserversets/controller.go"]
        FASController["FleetAutoscaler Controller<br/>pkg/fleetautoscalers/controller.go"]
        HealthController["Health Controller<br/>pkg/gameservers/health.go"]
        MigrationController["Migration Controller"]
        MissingPodController["MissingPod Controller"]
        SucceededController["Succeeded Controller"]
        
        Main --> GSController
        Main --> FleetController
        Main --> GSSController
        Main --> FASController
        GSController --> HealthController
        GSController --> MigrationController
        GSController --> MissingPodController
        GSController --> SucceededController
    end
    
    subgraph "Work Queues"
        MainQueue["workerqueue<br/>General sync"]
        CreationQueue["creationWorkerQueue<br/>PortAllocation, Creating"]
        DeletionQueue["deletionWorkerQueue<br/>Shutdown state"]
    end
    
    subgraph "Kubernetes API"
        PodsAPI["Pods API"]
        GSAPI["GameServers API"]
        FleetAPI["Fleets API"]
        GSSAPI["GameServerSets API"]
        FASAPI["FleetAutoscalers API"]
    end
    
    GSController --> MainQueue
    GSController --> CreationQueue
    GSController --> DeletionQueue
    
    MainQueue --> GSAPI
    CreationQueue --> GSAPI
    CreationQueue --> PodsAPI
    DeletionQueue --> GSAPI
    DeletionQueue --> PodsAPI
    
    FleetController --> FleetAPI
    FleetController --> GSSAPI
    GSSController --> GSSAPI
    GSSController --> GSAPI
    FASController --> FASAPI
    FASController --> FleetAPI
```

**Sources:** [cmd/controller/main.go:1-400](), [pkg/gameservers/controller.go:75-212]()

### Controller Architecture

The `Controller` struct in [pkg/gameservers/controller.go:78-108]() contains the core GameServer reconciliation logic:

| Field | Type | Purpose |
|-------|------|---------|
| `sidecarImage` | `string` | SDK sidecar container image |
| `sidecarCPURequest/Limit` | `resource.Quantity` | SDK sidecar resource limits |
| `sidecarMemoryRequest/Limit` | `resource.Quantity` | SDK sidecar resource limits |
| `portAllocator` | `portallocator.Interface` | Allocates host ports for GameServers |
| `healthController` | `*HealthController` | Monitors GameServer health |
| `workerqueue` | `*workerqueue.WorkerQueue` | Main reconciliation queue |
| `creationWorkerQueue` | `*workerqueue.WorkerQueue` | Handles Creating/PortAllocation states |
| `deletionWorkerQueue` | `*workerqueue.WorkerQueue` | Handles Shutdown state |

The controller uses three separate work queues with different rate limiters to handle different GameServer states efficiently. GameServers are enqueued into specific queues based on their state in [pkg/gameservers/controller.go:228-242]():

```mermaid
graph LR
    GS["GameServer Event"]
    
    GS -->|"State: PortAllocation<br/>Creating"| CreationQ["creationWorkerQueue"]
    GS -->|"State: Shutdown"| DeletionQ["deletionWorkerQueue"]
    GS -->|"Other states or<br/>DeletionTimestamp set"| MainQ["workerqueue"]
    
    CreationQ --> SyncGS["syncGameServer()"]
    DeletionQ --> SyncGS
    MainQ --> SyncGS
```

**Sources:** [pkg/gameservers/controller.go:228-242](), [pkg/gameservers/controller.go:169-174]()

### Reconciliation Flow

The main reconciliation logic in `syncGameServer()` [pkg/gameservers/controller.go:457-502]() follows a sequential state machine:

```mermaid
stateDiagram-v2
    [*] --> PortAllocation: Create GS
    PortAllocation --> Creating: Port assigned
    Creating --> Starting: Pod created
    Starting --> Scheduled: Pod scheduled
    Scheduled --> RequestReady: Address assigned
    RequestReady --> Ready: SDK.Ready() called
    Ready --> Reserved: SDK.Reserve() called
    Ready --> Allocated: Allocated
    Reserved --> Ready: Timeout expires
    Allocated --> Ready: SDK.Ready() called
    Ready --> Shutdown: SDK.Shutdown()
    Scheduled --> Shutdown: Delete
    RequestReady --> Shutdown: Delete
    Ready --> Shutdown: Delete
    Reserved --> Shutdown: Delete
    Allocated --> Shutdown: Delete
    Shutdown --> [*]: Pod deleted
    
    Starting --> Unhealthy: Pod fails
    Scheduled --> Unhealthy: Health check fails
    RequestReady --> Unhealthy: Health check fails
    Ready --> Unhealthy: Health check fails
    Unhealthy --> [*]
    
    Creating --> Error: Pod creation fails
    Error --> [*]
```

Each state transition is handled by a specific sync function:

| Function | States Handled | Description |
|----------|---------------|-------------|
| `syncGameServerDeletionTimestamp` | Any with DeletionTimestamp | Deletes Pod and removes finalizers |
| `syncGameServerPortAllocationState` | PortAllocation | Assigns host ports via `portAllocator` |
| `syncGameServerCreatingState` | Creating | Creates Pod with SDK sidecar |
| `syncGameServerStartingState` | Starting | Updates address and node information |
| `syncGameServerRequestReadyState` | RequestReady | Transitions to Ready |
| `syncDevelopmentGameServer` | Creating, RequestReady (dev GS) | Skips Pod creation for local dev |
| `syncGameServerShutdownState` | Shutdown | Deletes the GameServer |

**Sources:** [pkg/gameservers/controller.go:457-502](), [pkg/gameservers/controller.go:504-547](), [pkg/gameservers/controller.go:549-570](), [pkg/gameservers/controller.go:572-622]()

### Pod Creation and Sidecar Injection

When a GameServer enters the Creating state, the controller creates a Pod with the SDK sidecar injected [pkg/gameservers/controller.go:667-711](). The sidecar injection adds:

1. **SDK Server Container** (`agones-gameserver-sidecar`) configured via `sidecar()` method
2. **Environment Variables** for SDK ports: `AGONES_SDK_GRPC_PORT=9357`, `AGONES_SDK_HTTP_PORT=9358`
3. **Health Check Container** that polls `/gshealthz` endpoint
4. **Service Account** (`agones-sdk`) with minimal RBAC permissions

The sidecar container specification is built in the controller's `sidecar()` method with configurable CPU/memory limits from Helm values.

**Sources:** [pkg/gameservers/controller.go:667-711](), [pkg/gameservers/controller.go:1285-1372](), [site/content/en/docs/Installation/Install Agones/helm.md:140-160]()

### Configuration Parameters

The controller accepts extensive configuration via command-line flags defined in [cmd/controller/main.go:59-94]():

| Flag | Default | Purpose |
|------|---------|---------|
| `--sidecar-image` | (from Helm) | SDK sidecar container image |
| `--sidecar-cpu-request` | `30m` | SDK sidecar CPU request |
| `--sidecar-cpu-limit` | `0` (unlimited) | SDK sidecar CPU limit |
| `--num-workers` | `100` | Worker goroutines per resource type |
| `--api-server-qps` | `400` | Kubernetes API QPS limit |
| `--api-server-qps-burst` | `500` | Kubernetes API burst limit |
| `--allocation-batch-wait-time` | `500ms` | Wait time between allocation batches |
| `--max-creation-parallelism` | `16` | Parallel GameServer creation calls |
| `--max-game-server-creations-per-batch` | `64` | GameServers created per batch |
| `--max-deletion-parallelism` | `64` | Parallel GameServer deletion calls |

**Sources:** [cmd/controller/main.go:59-94](), [site/content/en/docs/Installation/Install Agones/helm.md:162-205]()

### Leader Election

When multiple controller replicas are deployed, they use Kubernetes leader election to ensure only one instance actively reconciles resources. Leader election is configured via the `--leader-election` flag [cmd/controller/main.go:88]() and uses a ConfigMap-based lease [cmd/controller/main.go:229-249]().

**Sources:** [cmd/controller/main.go:88](), [cmd/controller/main.go:229-249]()

## agones-allocator

### Purpose and Responsibilities

The `agones-allocator` deployment provides a stateless gRPC and HTTPS API for allocating GameServers. It maintains an in-memory cache of GameServers and uses batch processing with optimistic locking to handle concurrent allocation requests efficiently.

```mermaid
graph TB
    subgraph "External Clients"
        GRPCClient["gRPC Client<br/>AllocationRequest"]
        HTTPSClient["HTTPS Client<br/>JSON Request"]
    end
    
    subgraph "agones-allocator Pod"
        Service["LoadBalancer Service<br/>:443 HTTPS, :8000 gRPC"]
        GRPCHandler["gRPC Handler<br/>pkg/gameserverallocations/allocator.go"]
        HTTPHandler["HTTP Handler<br/>REST API wrapper"]
        
        Allocator["Allocator.allocate()<br/>pkg/gameserverallocations/allocator.go:511-724"]
        Cache["GameServer Cache<br/>Informer-based"]
        Selector["findGameServerForAllocation()<br/>Filters & selectors"]
        
        Service --> GRPCHandler
        Service --> HTTPHandler
        GRPCHandler --> Allocator
        HTTPHandler --> Allocator
        Allocator --> Cache
        Allocator --> Selector
    end
    
    subgraph "Kubernetes API"
        GSAPI["GameServers API"]
        GSAPAPI["GameServerAllocationPolicies API"]
    end
    
    Allocator -->|"PATCH GameServer<br/>state=Allocated"| GSAPI
    Allocator -->|"Read policies for<br/>multi-cluster"| GSAPAPI
    Cache -->|"Watch GameServers"| GSAPI
    
    GRPCClient --> Service
    HTTPSClient --> Service
    
    subgraph "Multi-Cluster"
        RemoteAllocator["Remote Allocator<br/>gRPC with mTLS"]
    end
    
    Allocator -->|"Fallback allocation<br/>if local capacity full"| RemoteAllocator
```

**Sources:** [install/helm/agones/templates/service/allocation.yaml:17-94](), [pkg/gameserverallocations/allocator.go:511-724]()

### Allocation Algorithm

The allocator implements a two-phase selection process:

1. **Filter Phase**: Applies selectors from `GameServerAllocation` to filter GameServers by:
   - State (Ready, Allocated if supported)
   - Labels and annotations
   - Counters and Lists capacity (if CountsAndLists feature enabled)
   - Player capacity (if PlayerTracking feature enabled)

2. **Sort Phase**: Orders matching GameServers by:
   - Scheduling strategy (Packed: group by node, Distributed: spread across nodes)
   - Priorities (custom ordering based on Counter/List available capacity)

The core allocation logic is in [pkg/gameserverallocations/allocator.go:511-724]():

```mermaid
sequenceDiagram
    participant Client
    participant Allocator
    participant Cache
    participant K8sAPI
    participant RemoteAllocator
    
    Client->>Allocator: AllocationRequest(selectors, scheduling)
    Allocator->>Cache: List GameServers
    Cache-->>Allocator: []GameServer
    Allocator->>Allocator: findGameServerForAllocation()<br/>(apply selectors, sort)
    
    alt Local GameServer found
        Allocator->>K8sAPI: PATCH GameServer<br/>state=Allocated, metadata
        K8sAPI-->>Allocator: Updated GameServer
        Allocator-->>Client: AllocationResponse(address, ports)
    else No local capacity & multi-cluster enabled
        Allocator->>Allocator: Read GameServerAllocationPolicies
        Allocator->>RemoteAllocator: gRPC Allocate (with mTLS)
        RemoteAllocator-->>Allocator: AllocationResponse
        Allocator-->>Client: AllocationResponse
    else No capacity available
        Allocator-->>Client: Error: no available GameServer
    end
```

**Sources:** [pkg/gameserverallocations/allocator.go:511-724]()

### TLS and Security

The allocator service requires mutual TLS (mTLS) for both client authentication and multi-cluster communication. Certificates are managed via:

- **Server Certificates**: Stored in `allocator-tls` secret, auto-generated by Helm or provided via cert-manager
- **Client CA**: Stored in `allocator-client-ca` secret, used to validate client certificates
- **Client Certificates**: Stored in `allocator-client.{namespace}` secret for multi-cluster calls

TLS configuration is in [install/helm/agones/templates/service/allocation.yaml:140-175]() and certificate generation logic in Helm hooks.

**Sources:** [install/helm/agones/templates/service/allocation.yaml:140-175](), [site/content/en/docs/Installation/Install Agones/helm.md:259-293]()

### Service Configuration

The allocator service exposes two protocols:

| Protocol | Port | Purpose |
|----------|------|---------|
| gRPC | 8000 | Native allocation protocol (recommended) |
| HTTPS | 443 | REST API for legacy clients |

Both protocols are exposed via a LoadBalancer service with configurable `externalTrafficPolicy`, `loadBalancerIP`, and IP family settings for IPv4/IPv6.

**Sources:** [install/helm/agones/templates/service/allocation.yaml:17-94](), [site/content/en/docs/Installation/Install Agones/helm.md:254-293]()

### Deployment Configuration

Key allocator configuration parameters from [site/content/en/docs/Installation/Install Agones/helm.md:254-293]():

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `agones.allocator.replicas` | `3` | Number of allocator pods (stateless) |
| `agones.allocator.service.serviceType` | `LoadBalancer` | Kubernetes service type |
| `agones.allocator.apiServerQPS` | `400` | API server QPS for watch/list |
| `agones.allocator.remoteAllocationTimeout` | `10s` | Timeout for multi-cluster calls |
| `agones.allocator.totalRemoteAllocationTimeout` | `30s` | Total timeout including retries |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:254-293](), [install/helm/agones/templates/service/allocation.yaml:144-246]()

## agones-extensions

### Purpose and Responsibilities

The `agones-extensions` deployment provides Kubernetes admission webhooks for validating and mutating Agones resources. It ensures that GameServers, Fleets, and other resources meet validation requirements before being persisted to the cluster.

```mermaid
graph TB
    subgraph "Kubernetes API Server"
        APIServer["kube-apiserver"]
    end
    
    subgraph "agones-extensions Pod"
        Service["Service<br/>agones-controller-service<br/>:443"]
        WebhookHandler["Webhook Handler<br/>pkg/util/webhooks"]
        
        GSMutation["GameServer Mutation<br/>creationMutationHandler<br/>pkg/gameservers/controller.go:253-291"]
        GSValidation["GameServer Validation<br/>creationValidationHandler<br/>pkg/gameservers/controller.go:305-328"]
        PodMutation["Pod Mutation<br/>creationMutationHandlerPod<br/>pkg/gameservers/controller.go:330-389"]
        
        Service --> WebhookHandler
        WebhookHandler --> GSMutation
        WebhookHandler --> GSValidation
        WebhookHandler --> PodMutation
    end
    
    subgraph "Webhook Configurations"
        MutatingConfig["MutatingWebhookConfiguration<br/>agones-mutation-webhook"]
        ValidatingConfig["ValidatingWebhookConfiguration<br/>agones-validation-webhook"]
    end
    
    APIServer -->|"Create GameServer"| MutatingConfig
    MutatingConfig -->|"HTTPS POST"| Service
    GSMutation -->|"Apply defaults<br/>JSON Patch"| APIServer
    
    APIServer -->|"Create GameServer"| ValidatingConfig
    ValidatingConfig -->|"HTTPS POST"| Service
    GSValidation -->|"Validate spec<br/>Allow/Deny"| APIServer
    
    APIServer -->|"Create Pod<br/>(GameServer owned)"| MutatingConfig
    PodMutation -->|"Set Passthrough ports<br/>JSON Patch"| APIServer
```

**Sources:** [pkg/gameservers/controller.go:214-226](), [install/helm/agones/templates/extensions-deployment.yaml:1-155]()

### Webhook Handlers

The extensions deployment registers three webhook handlers in [pkg/gameservers/controller.go:214-226]():

| Path | Kind | Operation | Handler | Purpose |
|------|------|-----------|---------|---------|
| `/mutate` | `GameServer` | `Create` | `creationMutationHandler` | Apply defaults to GameServer spec |
| `/validate` | `GameServer` | `Create` | `creationValidationHandler` | Validate GameServer spec |
| `/mutate` | `Pod` | `Create` | `creationMutationHandlerPod` | Set Passthrough port mappings |

**Sources:** [pkg/gameservers/controller.go:214-226]()

#### GameServer Mutation

The mutation webhook [pkg/gameservers/controller.go:253-291]() applies defaults by:

1. Unmarshaling the `AdmissionReview` request
2. Calling `GameServer.ApplyDefaults()` to set default values
3. Generating a JSON Patch with differences
4. Returning the patch to Kubernetes API server

This ensures all GameServers have consistent defaults before validation.

**Sources:** [pkg/gameservers/controller.go:253-291]()

#### GameServer Validation

The validation webhook [pkg/gameservers/controller.go:305-328]() validates:

- Port policy combinations (Static, Dynamic, Passthrough, None)
- Container references exist in Pod template
- Health check configuration is valid
- Counters and Lists capacity is within limits (if CountsAndLists enabled)
- Player capacity is valid (if PlayerTracking enabled)

Validation errors are returned as `AdmissionReview.Response.Result` with detailed error messages.

**Sources:** [pkg/gameservers/controller.go:305-328](), [pkg/apis/agones/v1/gameserver.go:1-2000]()

#### Pod Mutation for Passthrough Ports

For GameServers with `PortPolicy: Passthrough`, the Pod mutation webhook [pkg/gameservers/controller.go:330-389]() sets the `containerPort` to match the dynamically assigned `hostPort`. This is done by:

1. Reading the `agones.dev/container-passthrough-port-assignment` annotation
2. Parsing the JSON map of container names to port indices
3. Setting `containerPort = hostPort` for each Passthrough port
4. Generating a JSON Patch to modify the Pod spec

**Sources:** [pkg/gameservers/controller.go:330-389]()

### API Service Registration

The extensions deployment also registers a Kubernetes API Service for the `allocation.agones.dev` API group, allowing `kubectl` and other clients to interact with allocations as native Kubernetes resources. This is configured via the `registerApiService` Helm value [site/content/en/docs/Installation/Install Agones/helm.md:100]().

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:100](), [install/helm/agones/templates/extensions-deployment.yaml:1-155]()

### Deployment Configuration

Key configuration from [install/helm/agones/templates/extensions-deployment.yaml:1-155]():

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `agones.extensions.replicas` | `2` | Number of webhook pods for HA |
| `agones.extensions.http.port` | `8081` | Webhook HTTPS port |
| `agones.extensions.generateTLS` | `true` | Auto-generate TLS certificates |

The deployment uses TLS certificates from the `agones-cert` secret (auto-generated or provided via cert-manager) to serve webhooks over HTTPS on port 443.

**Sources:** [install/helm/agones/templates/extensions-deployment.yaml:1-155](), [site/content/en/docs/Installation/Install Agones/helm.md:294-337]()

## agones-ping

### Purpose and Responsibilities

The `agones-ping` deployment provides a simple HTTP and UDP health check service that can be used to verify cluster connectivity and routing. It is primarily used for debugging and smoke testing Agones installations.

```mermaid
graph TB
    subgraph "External Clients"
        HTTPClient["HTTP Client"]
        UDPClient["UDP Client"]
    end
    
    subgraph "agones-ping Deployment"
        Pod1["agones-ping Pod 1"]
        Pod2["agones-ping Pod 2"]
    end
    
    subgraph "Services"
        HTTPService["LoadBalancer Service<br/>agones-ping-http-service<br/>Port 80"]
        UDPService["LoadBalancer Service<br/>agones-ping-udp-service<br/>Port 80"]
    end
    
    HTTPClient -->|"GET /"| HTTPService
    UDPClient -->|"UDP packet"| UDPService
    
    HTTPService --> Pod1
    HTTPService --> Pod2
    UDPService --> Pod1
    UDPService --> Pod2
    
    Pod1 -->|"200 OK<br/>agones.ping.http.response"| HTTPClient
    Pod2 -->|"200 OK<br/>agones.ping.http.response"| HTTPClient
    Pod1 -->|"Echo + timestamp"| UDPClient
    Pod2 -->|"Echo + timestamp"| UDPClient
```

**Sources:** [install/helm/agones/templates/ping.yaml:1-227](), [site/content/en/docs/Installation/Install Agones/helm.md:212-252]()

### HTTP Ping Service

The HTTP ping service responds to GET requests with a configurable response string (default: `"ok"`). Configuration:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `agones.ping.http.expose` | `true` | Enable HTTP service |
| `agones.ping.http.port` | `80` | Service port |
| `agones.ping.http.response` | `ok` | Response body |
| `agones.ping.http.serviceType` | `LoadBalancer` | Service type |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:215-229]()

### UDP Ping Service

The UDP ping service echoes received packets with a timestamp. It includes rate limiting to prevent abuse:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `agones.ping.udp.expose` | `true` | Enable UDP service |
| `agones.ping.udp.port` | `80` | Service port |
| `agones.ping.udp.rateLimit` | `20` | Packets per second per sender |
| `agones.ping.udp.serviceType` | `LoadBalancer` | Service type |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:230-239]()

### Deployment Configuration

The ping deployment can be disabled entirely via `agones.ping.install=false` [site/content/en/docs/Installation/Install Agones/helm.md:217](). When enabled, it runs 2 replicas by default for high availability.

**Sources:** [install/helm/agones/templates/ping.yaml:1-227](), [site/content/en/docs/Installation/Install Agones/helm.md:212-252]()

## High Availability and Scaling

### PodDisruptionBudgets

All control plane components support PodDisruptionBudgets to ensure availability during voluntary disruptions (node drains, rolling updates):

| Component | PDB Setting | Purpose |
|-----------|-------------|---------|
| `agones-controller` | `minAvailable: 1` | Ensure at least one controller during updates |
| `agones-allocator` | `minAvailable: 1` | Ensure allocation availability |
| `agones-extensions` | `minAvailable: 1` | Ensure webhook availability |
| `agones-ping` | Optional | Can be enabled via `agones.ping.pdb.enabled` |

PDBs can be configured with either `minAvailable` or `maxUnavailable` [site/content/en/docs/Installation/Install Agones/helm.md:167-168]().

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:167-168](), [site/content/en/docs/Installation/Install Agones/helm.md:267-274]()

### Replica Scaling

Control plane components scale horizontally for increased throughput and availability:

- **agones-controller**: Uses leader election; only one replica actively reconciles, but failover is automatic
- **agones-allocator**: Fully stateless; all replicas actively handle requests behind a LoadBalancer
- **agones-extensions**: Fully stateless; all replicas handle webhook requests

Increasing replicas improves availability during pod terminations and cluster autoscaling events.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:166](), [site/content/en/docs/Installation/Install Agones/helm.md:258](), [install/helm/agones/templates/controller.yaml:15-37]()

### Node Affinity and Dedicated Nodes

For production deployments, Agones components should run on dedicated nodes separate from game server workloads. This is configured via:

```yaml
agones.requireDedicatedNodes: true
```

When enabled, components require nodes labeled with `agones.dev/agones-system=true` and tolerate the taint `agones.dev/agones-system=true:NoExecute` [site/content/en/docs/Installation/Install Agones/helm.md:29-34]().

Custom affinity can also be configured per-component via `agones.controller.affinity`, `agones.allocator.affinity`, etc.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:29-34](), [install/helm/agones/templates/controller.yaml:74-96]()

### Priority Classes

Control plane components can use a priority class to ensure they are scheduled ahead of game servers during resource contention:

```yaml
agones.createPriorityClass: true
agones.priorityClassName: agones-system  # value: 1000000
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:102-103](), [install/helm/agones/templates/priority-class.yaml:1-10]()

## Component Interactions

### Complete Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant K8sAPI as Kubernetes API
    participant Extensions as agones-extensions
    participant Controller as agones-controller
    participant Allocator as agones-allocator
    participant Pod as GameServer Pod
    participant SDK as SDK Sidecar
    
    User->>K8sAPI: Create Fleet
    K8sAPI->>Extensions: MutatingWebhook: Fleet
    Extensions-->>K8sAPI: Apply defaults
    K8sAPI->>Extensions: ValidatingWebhook: Fleet
    Extensions-->>K8sAPI: Allow
    
    K8sAPI->>Controller: Watch: Fleet created
    Controller->>K8sAPI: Create GameServerSet
    Controller->>K8sAPI: Create GameServer (x replicas)
    
    K8sAPI->>Extensions: MutatingWebhook: GameServer
    Extensions-->>K8sAPI: Apply defaults
    K8sAPI->>Extensions: ValidatingWebhook: GameServer
    Extensions-->>K8sAPI: Allow
    
    K8sAPI->>Controller: Watch: GameServer created
    Controller->>Controller: PortAllocation state<br/>Allocate host port
    Controller->>K8sAPI: Update GameServer (state=Creating)
    Controller->>K8sAPI: Create Pod
    
    K8sAPI->>Extensions: MutatingWebhook: Pod
    Extensions-->>K8sAPI: Set Passthrough ports
    
    K8sAPI->>Controller: Watch: Pod scheduled
    Controller->>K8sAPI: Update GameServer (state=Starting)
    Controller->>K8sAPI: Update GameServer (state=Scheduled, address set)
    
    Pod->>SDK: Container starts
    SDK->>K8sAPI: Watch own GameServer
    Pod->>SDK: SDK.Ready()
    SDK->>K8sAPI: PATCH GameServer (state=RequestReady)
    K8sAPI->>Controller: Watch: GameServer updated
    Controller->>K8sAPI: Update GameServer (state=Ready)
    
    User->>Allocator: AllocationRequest
    Allocator->>K8sAPI: List GameServers (cache)
    Allocator->>Allocator: Find matching Ready GameServer
    Allocator->>K8sAPI: PATCH GameServer (state=Allocated)
    Allocator-->>User: AllocationResponse (address, ports)
    
    Pod->>SDK: SDK.Shutdown()
    SDK->>K8sAPI: PATCH GameServer (state=Shutdown)
    K8sAPI->>Controller: Watch: GameServer updated
    Controller->>K8sAPI: Delete Pod
    Controller->>K8sAPI: Delete GameServer (remove finalizers)
```

**Sources:** [pkg/gameservers/controller.go:457-502](), [pkg/gameserverallocations/allocator.go:511-724](), [test/e2e/gameserver_test.go:55-85]()

### Health Monitoring

The controller's `HealthController` sub-controller monitors GameServer health by:

1. Watching Pod events for container restarts
2. Checking if the SDK sidecar sends health pings
3. Transitioning GameServers to Unhealthy state on failures

This is separate from the `agones-ping` service, which is a cluster-level health check tool.

**Sources:** [pkg/gameservers/controller.go:156](), [test/e2e/gameserver_test.go:241-259]()

### Metrics and Observability

All control plane components expose Prometheus metrics on port 8080 at `/metrics`:

- **Controller metrics**: GameServer lifecycle events, reconciliation duration, queue depth
- **Allocator metrics**: Allocation requests, latency, success/failure rates
- **Extensions metrics**: Webhook request duration, validation failures

These can be scraped via Prometheus ServiceDiscovery annotations or ServiceMonitor resources (if `agones.metrics.serviceMonitor.enabled=true`).

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:114-127](), [install/helm/agones/templates/service/allocation.yaml:118-142]()

---

# Page: Custom Resource Definitions

# Custom Resource Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleetautoscaler_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



This page documents the five primary Custom Resource Definitions (CRDs) that extend the Kubernetes API to enable game server management in Agones: `GameServer`, `Fleet`, `GameServerSet`, `FleetAutoscaler`, and `GameServerAllocation`. These CRDs define the core abstractions for managing game server lifecycle, scaling, and allocation.

For information about the controllers that reconcile these CRDs, see [Control Plane Components](#2.1). For allocation algorithms and multi-cluster allocation, see [Multi-Cluster Architecture](#2.4).

## CRD Overview

Agones extends Kubernetes with five primary CRDs organized into three API groups:

| CRD | API Group | Version | Purpose |
|-----|-----------|---------|---------|
| `GameServer` | `agones.dev` | `v1` | Individual game server instance with Pod template and networking configuration |
| `Fleet` | `agones.dev` | `v1` | Maintains a set of ready GameServers, similar to Kubernetes Deployment |
| `GameServerSet` | `agones.dev` | `v1` | Internal resource created by Fleet, similar to Kubernetes ReplicaSet |
| `FleetAutoscaler` | `autoscaling.agones.dev` | `v1` | Automatically scales Fleet replicas based on policies |
| `GameServerAllocation` | `allocation.agones.dev` | `v1` | Requests allocation of a ready GameServer from a Fleet |

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:1-229]()
- [site/content/en/docs/Reference/fleet.md:1-188]()
- [site/content/en/docs/Reference/fleetautoscaler.md:1-544]()

## CRD Hierarchy and Resource Flow

```mermaid
graph TB
    subgraph "User-Managed Resources"
        Fleet["Fleet<br/>agones.dev/v1<br/>.spec.replicas<br/>.spec.template"]
        FAS["FleetAutoscaler<br/>autoscaling.agones.dev/v1<br/>.spec.fleetName<br/>.spec.policy"]
        GSA["GameServerAllocation<br/>allocation.agones.dev/v1<br/>.spec.selectors<br/>.spec.scheduling"]
    end
    
    subgraph "System-Managed Resources"
        GSS["GameServerSet<br/>agones.dev/v1<br/>.spec.replicas<br/>.spec.template"]
        GS["GameServer<br/>agones.dev/v1<br/>.spec.ports<br/>.spec.health<br/>.status.state"]
    end
    
    subgraph "Kubernetes Resources"
        Pod["Pod<br/>v1<br/>game container + SDK sidecar"]
    end
    
    subgraph "Controllers"
        FleetCtl["fleets.Controller<br/>pkg/fleets/controller.go"]
        FASCtl["fleetautoscalers.Controller<br/>pkg/fleetautoscalers/controller.go"]
        GSSCtl["gameserversets.Controller<br/>pkg/gameserversets/controller.go"]
        GSCtl["gameservers.Controller<br/>pkg/gameservers/controller.go"]
        AllocCtl["Allocator<br/>pkg/gameserverallocations/allocator.go"]
    end
    
    Fleet -->|"creates/updates"| GSS
    FAS -->|"updates .spec.replicas"| Fleet
    GSS -->|"creates/deletes"| GS
    GS -->|"creates Pod from .spec.template"| Pod
    GSA -->|"updates .status.state to Allocated"| GS
    
    FleetCtl -.->|"reconciles"| Fleet
    FASCtl -.->|"reconciles"| FAS
    GSSCtl -.->|"reconciles"| GSS
    GSCtl -.->|"reconciles"| GS
    AllocCtl -.->|"processes"| GSA
```

**Sources:**
- [pkg/fleets/controller.go:1-500]()
- [pkg/fleetautoscalers/controller.go:1-580]()
- [pkg/gameserversets/controller.go:1-400]()
- [pkg/gameservers/controller.go:1-1149]()

## GameServer CRD

The `GameServer` is the fundamental resource representing a single game server instance. It wraps a Kubernetes Pod with game-server-specific configuration for networking, health checking, and SDK integration.

### GameServer Schema Structure

```mermaid
graph LR
    GS["GameServer"]
    Spec["spec"]
    Status["status"]
    
    Container["container: string"]
    Ports["ports[]"]
    Health["health"]
    SDK["sdkServer"]
    Players["players"]
    Counters["counters{}"]
    Lists["lists{}"]
    Template["template: PodTemplateSpec"]
    
    State["state: GameServerState"]
    Address["address: string"]
    Addresses["addresses[]"]
    PortStatus["ports[]"]
    PlayerStatus["players"]
    CounterStatus["counters{}"]
    ListStatus["lists{}"]
    
    GS --> Spec
    GS --> Status
    
    Spec --> Container
    Spec --> Ports
    Spec --> Health
    Spec --> SDK
    Spec --> Players
    Spec --> Counters
    Spec --> Lists
    Spec --> Template
    
    Status --> State
    Status --> Address
    Status --> Addresses
    Status --> PortStatus
    Status --> PlayerStatus
    Status --> CounterStatus
    Status --> ListStatus
```

### GameServer Spec Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `container` | `string` | No | Name of the game server container if multiple containers exist |
| `ports[]` | `GameServerPort[]` | Yes | Ports to expose for client connections |
| `ports[].name` | `string` | No | Descriptive name for the port |
| `ports[].portPolicy` | `PortPolicy` | No | `Dynamic`, `Static`, `Passthrough`, or `None` (default: `Dynamic`) |
| `ports[].containerPort` | `int32` | Yes | Port the game server listens on |
| `ports[].hostPort` | `int32` | Conditional | Required for `Static` policy |
| `ports[].protocol` | `Protocol` | No | `UDP`, `TCP`, or `TCPUDP` (default: `UDP`) |
| `health.disabled` | `bool` | No | Disable health checking (default: `false`) |
| `health.initialDelaySeconds` | `int32` | No | Delay before first health check (default: 5) |
| `health.periodSeconds` | `int32` | No | Seconds between health checks (default: 5) |
| `health.failureThreshold` | `int32` | No | Consecutive failures before unhealthy (default: 3) |
| `sdkServer.logLevel` | `SdkServerLogLevel` | No | `Info`, `Debug`, `Error`, or `Trace` (default: `Info`) |
| `sdkServer.grpcPort` | `int32` | No | SDK Server gRPC port (default: 9357) |
| `sdkServer.httpPort` | `int32` | No | SDK Server HTTP port (default: 9358) |
| `players.initialCapacity` | `int64` | No | Alpha feature for player tracking |
| `counters` | `map[string]CounterStatus` | No | Beta feature for counter tracking (requires `CountsAndLists`) |
| `counters[key].count` | `int64` | No | Initial counter value |
| `counters[key].capacity` | `int64` | No | Maximum counter capacity (default: 1000) |
| `lists` | `map[string]ListStatus` | No | Beta feature for list tracking (requires `CountsAndLists`) |
| `lists[key].capacity` | `int64` | No | Maximum list capacity (default: 1000) |
| `lists[key].values[]` | `string[]` | No | Initial list values |
| `template` | `PodTemplateSpec` | Yes | Pod template for the game server |

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:20-157]()
- [examples/gameserver.yaml:20-133]()

### GameServer State Machine

GameServers transition through the following states, managed by the `gameservers.Controller`:

```mermaid
stateDiagram-v2
    [*] --> PortAllocation: Create
    PortAllocation --> Creating: Ports allocated
    Creating --> Starting: Pod created
    Starting --> Scheduled: Pod scheduled
    Scheduled --> RequestReady: Health check passes
    RequestReady --> Ready: SDK.Ready() called
    Ready --> Allocated: GameServerAllocation
    Ready --> Reserved: SDK.Reserve()
    Reserved --> Ready: SDK.Ready()
    Allocated --> Shutdown: SDK.Shutdown()
    Ready --> Shutdown: Delete or SDK.Shutdown()
    Shutdown --> [*]: Pod deleted
    
    Creating --> Error: Pod creation fails
    Starting --> Unhealthy: Health check fails
    Scheduled --> Unhealthy: Health check fails
    RequestReady --> Unhealthy: Health check fails
    Ready --> Unhealthy: Health check fails
    Unhealthy --> [*]: Pod deleted
    Error --> [*]: Pod deleted
```

The state transitions are implemented in [pkg/gameservers/controller.go:1079-1149]().

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:194-204]()
- [pkg/gameservers/controller.go:1079-1149]()

### Port Policies

GameServers support four port allocation policies defined in the `.spec.ports[].portPolicy` field:

| Policy | Description | Use Case |
|--------|-------------|----------|
| `Dynamic` | System allocates a free `hostPort` | Default for cloud environments with dynamic port allocation |
| `Static` | User defines `hostPort` (must ensure availability) | Static infrastructure where ports are pre-allocated |
| `Passthrough` | `containerPort` set to same value as allocated `hostPort` | Game servers that need to discover their port via SDK |
| `None` | No `hostPort` allocated, only `containerPort` used | Internal services or testing |

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:31-50]()
- [examples/gameserver.yaml:45-54]()

## Fleet CRD

A `Fleet` manages a set of warm GameServers available for allocation, similar to a Kubernetes Deployment managing Pods. The Fleet controller creates and manages GameServerSets to maintain the desired replica count.

### Fleet Spec Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `replicas` | `int32` | No | Number of GameServers to maintain (default: 0) |
| `scheduling` | `SchedulingStrategy` | No | `Packed` or `Distributed` (default: `Packed`) |
| `strategy.type` | `DeploymentStrategy` | No | `RollingUpdate` or `Recreate` (default: `RollingUpdate`) |
| `strategy.rollingUpdate.maxSurge` | `IntOrString` | No | Max additional GameServers during update (default: 25%) |
| `strategy.rollingUpdate.maxUnavailable` | `IntOrString` | No | Max unavailable GameServers during update (default: 25%) |
| `allocationOverflow.labels` | `map[string]string` | No | Labels applied to overflow GameServers (Beta, requires `FleetAllocationOverflow`) |
| `allocationOverflow.annotations` | `map[string]string` | No | Annotations applied to overflow GameServers |
| `priorities[]` | `Priority[]` | No | Prioritize GameServers for scale-down (Beta, requires `CountsAndLists`) |
| `priorities[].type` | `PriorityType` | Yes | `Counter` or `List` |
| `priorities[].key` | `string` | Yes | Counter or List name |
| `priorities[].order` | `PriorityOrder` | No | `Ascending` or `Descending` (default: `Ascending`) |
| `template` | `GameServerTemplateSpec` | Yes | GameServer template |

**Sources:**
- [site/content/en/docs/Reference/fleet.md:16-148]()
- [examples/fleet.yaml:16-114]()

### Fleet Scheduling Strategies

The `scheduling` field affects both Pod scheduling and scale-down behavior:

| Strategy | Pod Scheduling | Scale Down Behavior | Use Case |
|----------|----------------|---------------------|----------|
| `Packed` | Bin-pack onto nodes | Remove from least-used nodes first | Dynamic clusters (cloud providers) to minimize node count |
| `Distributed` | Spread across cluster | Remove evenly across nodes | Static clusters for fault tolerance |

**Sources:**
- [site/content/en/docs/Reference/fleet.md:120-125]()
- [examples/fleet.yaml:32-37]()

### Fleet to GameServerSet Relationship

```mermaid
graph TB
    Fleet["Fleet<br/>fleet-example<br/>.spec.replicas: 10<br/>.spec.template.spec.image: v1.0"]
    
    GSS1["GameServerSet<br/>fleet-example-ABC123<br/>.spec.replicas: 10<br/>.spec.template.spec.image: v1.0"]
    GSS2["GameServerSet<br/>fleet-example-DEF456<br/>.spec.replicas: 5<br/>.spec.template.spec.image: v2.0"]
    
    GS1["GameServer<br/>fleet-example-ABC123-1"]
    GS2["GameServer<br/>fleet-example-ABC123-2"]
    GS3["GameServer<br/>fleet-example-DEF456-1"]
    
    Fleet -->|"RollingUpdate<br/>maxSurge: 5<br/>maxUnavailable: 0"| GSS1
    Fleet -->|"Creates new GSS<br/>during update"| GSS2
    
    GSS1 -->|"Replicas: 10 -> 5"| GS1
    GSS1 --> GS2
    GSS2 -->|"Replicas: 0 -> 5"| GS3
```

The Fleet controller ([pkg/fleets/controller.go]()) implements the RollingUpdate strategy by creating a new GameServerSet with the updated template and gradually shifting replicas from the old GameServerSet to the new one.

**Sources:**
- [site/content/en/docs/Reference/fleet.md:126-132]()
- [examples/fleet.yaml:41-52]()

## GameServerSet CRD

`GameServerSet` is an internal resource created and managed by Fleet controllers. Users typically do not create GameServerSets directly. It functions similarly to a Kubernetes ReplicaSet, maintaining a specified number of identical GameServer replicas.

### GameServerSet to GameServer Mapping

The GameServerSet controller ([pkg/gameserversets/controller.go]()) creates GameServers from its template and maintains the desired replica count by:

1. Creating GameServers when `.status.replicas < .spec.replicas`
2. Deleting non-allocated GameServers when `.status.replicas > .spec.replicas`
3. Respecting priorities defined in the parent Fleet for scale-down decisions
4. Applying labels `agones.dev/gameserverset: <gss-name>` and `agones.dev/fleet: <fleet-name>` to created GameServers

**Sources:**
- [pkg/gameserversets/controller.go:1-400]()
- Diagram 3 in high-level system architecture

## FleetAutoscaler CRD

The `FleetAutoscaler` automatically adjusts Fleet replica counts based on configured policies. It supports multiple policy types for different scaling strategies.

### FleetAutoscaler Policy Types

```mermaid
graph TB
    FAS["FleetAutoscaler<br/>.spec.policy.type"]
    
    Buffer["Buffer<br/>.spec.policy.buffer"]
    Webhook["Webhook<br/>.spec.policy.webhook"]
    Counter["Counter<br/>.spec.policy.counter"]
    List["List<br/>.spec.policy.list"]
    Schedule["Schedule<br/>.spec.policy.schedule"]
    Chain["Chain<br/>.spec.policy.chain"]
    Wasm["Wasm<br/>.spec.policy.wasm"]
    
    BufferFields["bufferSize: IntOrString<br/>minReplicas: int32<br/>maxReplicas: int32"]
    WebhookFields["url: string OR<br/>service: ServiceReference<br/>caBundle: []byte"]
    CounterFields["key: string<br/>bufferSize: IntOrString<br/>minCapacity: int64<br/>maxCapacity: int64"]
    ListFields["key: string<br/>bufferSize: IntOrString<br/>minCapacity: int64<br/>maxCapacity: int64"]
    ScheduleFields["between: TimeRange<br/>activePeriod: ActivePeriod<br/>policy: Policy"]
    ChainFields["entries[]: ChainEntry"]
    WasmFields["function: string<br/>from.url: URLConfiguration<br/>hash: string<br/>config: map[string]string"]
    
    FAS --> Buffer
    FAS --> Webhook
    FAS --> Counter
    FAS --> List
    FAS --> Schedule
    FAS --> Chain
    FAS --> Wasm
    
    Buffer --> BufferFields
    Webhook --> WebhookFields
    Counter --> CounterFields
    List --> ListFields
    Schedule --> ScheduleFields
    Chain --> ChainFields
    Wasm --> WasmFields
```

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:1-544]()
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:36-103]()

### Policy Type Specifications

#### Buffer Policy

Maintains a configured number or percentage of ready GameServers:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `bufferSize` | `IntOrString` | Yes | Absolute (e.g., `5`) or percentage (e.g., `20%`) of ready instances |
| `minReplicas` | `int32` | No | Minimum fleet size (default: `bufferSize` if absolute) |
| `maxReplicas` | `int32` | Yes | Maximum fleet size |

Formula: `desiredReplicas = allocatedReplicas + bufferSize` (clamped to `[minReplicas, maxReplicas]`)

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:13-55]()
- [pkg/fleetautoscalers/fleetautoscalers.go:360-397]()

#### Webhook Policy

Delegates scaling decisions to an HTTP webhook endpoint:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `url` | `string` | Conditional | Full URL (mutually exclusive with `service`) |
| `service.name` | `string` | Conditional | Service name in cluster |
| `service.namespace` | `string` | No | Service namespace (default: `default`) |
| `service.path` | `string` | No | URL path |
| `service.port` | `int32` | No | Service port (default: 8000) |
| `caBundle` | `[]byte` | No | PEM-encoded CA certificate for HTTPS |

The webhook receives `FleetAutoscaleReview` with `.request.status` containing Fleet status and returns `.response.replicas` for desired size.

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:132-260]()
- [pkg/fleetautoscalers/fleetautoscalers.go:276-358]()

#### Counter and List Policies (Beta)

Scale based on aggregated Counter or List capacity across the Fleet:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `key` | `string` | Yes | Counter or List name on GameServer |
| `bufferSize` | `IntOrString` | Yes | Available capacity to maintain |
| `minCapacity` | `int64` | Conditional | Minimum aggregate capacity (required for percentage `bufferSize`) |
| `maxCapacity` | `int64` | Yes | Maximum aggregate capacity |

Requires `CountsAndLists` feature flag.

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:57-130]()
- [pkg/fleetautoscalers/fleetautoscalers.go:399-600]()

#### Schedule Policy (Beta)

Applies policies based on time windows:

| Field | Type | Description |
|-------|------|-------------|
| `between.start` | `RFC3339 timestamp` | Start of eligibility window |
| `between.end` | `RFC3339 timestamp` | End of eligibility window |
| `activePeriod.timezone` | `string` | IANA timezone (default: UTC) |
| `activePeriod.startCron` | `cron expression` | Recurring start time |
| `activePeriod.duration` | `duration` | How long policy applies |
| `policy` | `FleetAutoscalerPolicy` | Nested policy to apply |

Requires `ScheduledAutoscaler` feature flag.

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:386-433]()
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:206-285]()

#### Chain Policy (Beta)

Evaluates policies in priority order:

| Field | Type | Description |
|-------|------|-------------|
| `chain[].id` | `string` | Identifier (defaults to index) |
| `chain[].type` | `PolicyType` | Any policy type |
| Policy-specific fields | varies | Based on type |

First applicable policy determines scaling. Requires `ScheduledAutoscaler` feature flag.

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:439-504]()
- [pkg/fleetautoscalers/fleetautoscalers.go:746-800]()

#### Wasm Policy (Alpha)

Executes WebAssembly module for custom scaling logic:

| Field | Type | Description |
|-------|------|-------------|
| `function` | `string` | Exported function name (default: `scale`) |
| `from.url.url` OR `from.url.service` | `URLConfiguration` | Wasm module location |
| `hash` | `string` | Hex-encoded SHA-256 hash for validation |
| `config` | `map[string]string` | Configuration passed to module |

Uses Extism runtime. Requires `WasmAutoscaler` feature flag.

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:263-384]()
- [pkg/fleetautoscalers/fleetautoscalers.go:97-195]()

### FleetAutoscaler Status

The `FleetAutoscaler.status` field tracks scaling state:

| Field | Type | Description |
|-------|------|-------------|
| `currentReplicas` | `int32` | Current Fleet replica count |
| `desiredReplicas` | `int32` | Desired Fleet replica count |
| `lastScaleTime` | `Time` | Timestamp of last scale operation |
| `ableToScale` | `bool` | Whether autoscaler can scale (e.g., Fleet exists) |
| `scalingLimited` | `bool` | Whether desired replicas hit min/max limits |
| `lastAppliedPolicy` | `PolicyType` | Most recently applied policy type (for Chain) |

Updated by [pkg/fleetautoscalers/controller.go:430-466]().

**Sources:**
- [pkg/fleetautoscalers/controller.go:430-485]()
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:368-430]()

## GameServerAllocation CRD

`GameServerAllocation` is a non-persistent resource that requests allocation of a ready GameServer from a Fleet. Upon creation, the allocator finds a matching GameServer, transitions it to `Allocated` state, and returns its connection details.

### GameServerAllocation Request Flow

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant API as K8s API Server
    participant Allocator as agones-allocator
    participant Cache as GameServer Cache
    participant GS as GameServer
    
    Client->>API: Create GameServerAllocation
    API->>Allocator: Webhook to /v1/gameserverallocation
    Allocator->>Cache: List GameServers (selectors)
    Cache-->>Allocator: Matching GameServers
    Allocator->>Allocator: findGameServerForAllocation<br/>(priorities, counters, lists)
    Allocator->>GS: PATCH state=Allocated
    GS-->>Allocator: Updated GameServer
    Allocator-->>API: AllocationResponse<br/>(address, ports, nodeName)
    API-->>Client: GameServerAllocation with .status
```

The allocation algorithm is implemented in [pkg/gameserverallocations/allocator.go:511-724]().

**Sources:**
- [pkg/gameserverallocations/allocator.go:511-724]()
- Diagram 4 in high-level system architecture

### GameServerAllocation Spec Fields

| Field | Type | Description |
|-------|------|----------|
| `selectors[]` | `GameServerSelector[]` | Label/field selectors for GameServer matching |
| `selectors[].matchLabels` | `map[string]string` | Label selector |
| `selectors[].gameServerState` | `GameServerState` | Filter by state (e.g., `Ready`) |
| `selectors[].players` | `PlayerSelector` | Alpha: player-based selection |
| `selectors[].counters` | `map[string]CounterSelector` | Beta: counter-based selection |
| `selectors[].lists` | `map[string]ListSelector` | Beta: list-based selection |
| `scheduling` | `SchedulingStrategy` | `Packed` or `Distributed` |
| `priorities[]` | `Priority[]` | Sorting priorities for allocation |
| `metadata.labels` | `map[string]string` | Labels to apply to allocated GameServer |
| `metadata.annotations` | `map[string]string` | Annotations to apply to allocated GameServer |

**Sources:**
- [pkg/apis/allocation/v1/gameserverallocation.go:43-111]()

### Allocation Selectors and Priorities

The allocator evaluates `selectors` in order until finding GameServers, then sorts by `priorities`:

```mermaid
graph TB
    Start["GameServerAllocation Created"]
    Selector1["Evaluate selectors[0]"]
    Selector2["Evaluate selectors[1]"]
    SelectorN["Evaluate selectors[n]"]
    
    Found{"GameServers<br/>found?"}
    Sort["Sort by priorities[]<br/>1. Counter/List<br/>2. Scheduling strategy"]
    Select["Select first GameServer"]
    Allocate["PATCH state=Allocated<br/>Apply metadata"]
    Return["Return allocation response"]
    
    Start --> Selector1
    Selector1 --> Found
    Found -->|No| Selector2
    Selector2 --> Found
    Found -->|No| SelectorN
    SelectorN --> Found
    Found -->|Yes| Sort
    Sort --> Select
    Select --> Allocate
    Allocate --> Return
    Found -->|None| Return
```

**Sources:**
- [pkg/gameserverallocations/allocator.go:511-724]()

## Common CRD Patterns

### Metadata Standards

All Agones CRDs follow Kubernetes metadata conventions:

| Field | Usage |
|-------|-------|
| `metadata.name` | Unique identifier within namespace (max 63 characters for GameServer) |
| `metadata.namespace` | Isolation boundary (defaults to `default`) |
| `metadata.labels` | Queryable key-value pairs for selection |
| `metadata.annotations` | Non-queryable metadata |
| `metadata.generation` | Incremented on spec changes |

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:125-129]()
- [site/content/en/docs/Reference/fleet.md:110-117]()

### Spec vs Status Pattern

All CRDs separate desired state (`.spec`) from observed state (`.status`):

| Section | Mutability | Purpose |
|---------|------------|---------|
| `.spec` | User-writable | Declares desired configuration |
| `.status` | Controller-managed | Reports current state and conditions |

Controllers reconcile by reading `.spec`, performing actions, and updating `.status`.

**Sources:**
- [pkg/gameservers/controller.go:1079-1149]()
- [pkg/fleets/controller.go:200-350]()

### Feature Gates

Several CRD features require feature flag enablement:

| Feature | Flag | Stability | CRDs Affected |
|---------|------|-----------|---------------|
| Player Tracking | `PlayerTracking` | Alpha | GameServer, GameServerAllocation |
| Counters and Lists | `CountsAndLists` | Beta | GameServer, Fleet, FleetAutoscaler, GameServerAllocation |
| Fleet Allocation Overflow | `FleetAllocationOverflow` | Beta | Fleet |
| Scheduled Autoscaler | `ScheduledAutoscaler` | Beta | FleetAutoscaler |
| Wasm Autoscaler | `WasmAutoscaler` | Alpha | FleetAutoscaler |
| Port Ranges | `PortRanges` | Beta | GameServer |
| Port Policy None | `PortPolicyNone` | Beta | GameServer |

Feature gates are configured in the controller deployment and validated in [pkg/apis/autoscaling/v1/fleetautoscaler.go:439-580]().

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:78-96]()
- [site/content/en/docs/Reference/fleetautoscaler.md:59-60]()
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:439-580]()

### Label Propagation

Labels propagate through the hierarchy:

```mermaid
graph TB
    Fleet["Fleet<br/>metadata.labels:<br/>  env: prod<br/>  version: v1.0"]
    GSS["GameServerSet<br/>metadata.labels:<br/>  agones.dev/fleet: fleet-name<br/>  env: prod<br/>  version: v1.0"]
    GS["GameServer<br/>metadata.labels:<br/>  agones.dev/fleet: fleet-name<br/>  agones.dev/gameserverset: gss-name<br/>  env: prod<br/>  version: v1.0"]
    Pod["Pod<br/>metadata.labels:<br/>  agones.dev/gameserver: gs-name<br/>  env: prod<br/>  version: v1.0"]
    
    Fleet -->|"Copies labels +<br/>agones.dev/fleet"| GSS
    GSS -->|"Copies labels +<br/>agones.dev/gameserverset"| GS
    GS -->|"Copies labels +<br/>agones.dev/gameserver"| Pod
```

Agones automatically adds relationship labels:
- `agones.dev/fleet: <fleet-name>` 
- `agones.dev/gameserverset: <gss-name>`
- `agones.dev/gameserver: <gs-name>`

**Sources:**
- [pkg/gameserversets/controller.go:200-350]()
- [pkg/gameservers/controller.go:400-550]()

---

# Page: SDK Architecture

# SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/sdk.mk
- cmd/sdk-server/main.go
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



## Purpose and Scope

This document describes the Agones SDK architecture, which enables game servers to communicate with the Agones control plane. It covers the SDK Server sidecar pattern, language-specific SDK implementations, communication protocols, and internal SDK Server mechanisms for managing GameServer state updates.

For information about the GameServer lifecycle and state transitions, see [GameServer Lifecycle Management](#6.1). For details on SDK versioning and build processes, see [SDK Development](#7).

---

## Overview

The Agones SDK uses a **sidecar container pattern** where an SDK Server process runs alongside the game server container in the same Pod. Game server code uses language-specific SDK clients to communicate with the SDK Server, which then updates the GameServer resource in Kubernetes.

```mermaid
graph TB
    subgraph "GameServer Pod"
        subgraph "Game Container"
            GameCode["Game Server Code"]
            SDK["Language SDK Client<br/>(Go/Node.js/C#/Rust/Unity)"]
        end
        
        subgraph "SDK Sidecar Container"
            SDKServer["SDK Server Process<br/>pkg/sdkserver"]
            GRPCServer["gRPC Server<br/>:9357"]
            HTTPServer["HTTP Gateway<br/>:9358"]
            WorkerQueue["Worker Queue<br/>Rate Limited"]
            Cache["GameServer Cache<br/>Informer"]
        end
    end
    
    subgraph "Kubernetes API"
        GSResource["GameServer Resource<br/>agones.dev/v1"]
        K8sEvents["Events API"]
    end
    
    GameCode -->|"calls SDK methods"| SDK
    SDK -->|"gRPC calls"| GRPCServer
    GRPCServer --> SDKServer
    HTTPServer --> SDKServer
    
    SDKServer --> WorkerQueue
    SDKServer --> Cache
    
    WorkerQueue -->|"PATCH requests<br/>(batched)"| GSResource
    Cache -->|"Watch/List<br/>(informer)"| GSResource
    SDKServer -->|"events"| K8sEvents
    
    Cache -.->|"updates"| SDKServer
```

**Sources:** [pkg/sdkserver/sdkserver.go:109-148](), [cmd/sdk-server/main.go:1-16]()

---

## SDK Server Sidecar Container

The SDK Server runs as a sidecar container named `agones-gameserver-sidecar` injected into every GameServer Pod by the Agones mutating webhook. It is built from the `agones-sdk` Docker image.

### Container Specifications

| Aspect | Configuration |
|--------|---------------|
| **Image** | `{registry}/agones-sdk:{version}` |
| **gRPC Port** | 9357 (default, configurable via `AGONES_SDK_GRPC_PORT`) |
| **HTTP Port** | 9358 (default, configurable via `AGONES_SDK_HTTP_PORT`) |
| **Health Port** | 8080 (internal health checks) |
| **Binary Path** | `/sdk-server` |
| **Service Account** | `agones-sdk` (namespace: default or configured) |

### Environment Variables

The SDK Server is configured through environment variables:

```
GAMESERVER_NAME       - Name of the GameServer resource
POD_NAMESPACE         - Namespace of the GameServer
FEATURE_GATES         - Feature gates configuration
LOG_LEVEL             - Logging level (default: info)
```

**Sources:** [cmd/sdk-server/main.go:49-71](), [install/helm/agones/values.yaml:56-57]()

---

## Language-Specific SDK Clients

Agones provides SDK clients for multiple programming languages. Each SDK communicates with the SDK Server via gRPC.

```mermaid
graph LR
    subgraph "Available SDKs"
        GoSDK["Go SDK<br/>agones.dev/agones/sdks/go"]
        NodeSDK["Node.js SDK<br/>@google-cloud/agones-sdk"]
        CSharpSDK["C# SDK<br/>AgonesSDK NuGet"]
        RustSDK["Rust SDK<br/>agones crate"]
        UnitySDK["Unity SDK<br/>com.googleforgames.agones"]
        RESTSDK["REST API<br/>HTTP client"]
    end
    
    SDKServer["SDK Server<br/>gRPC :9357<br/>HTTP :9358"]
    
    GoSDK -->|gRPC| SDKServer
    NodeSDK -->|gRPC| SDKServer
    CSharpSDK -->|gRPC| SDKServer
    RustSDK -->|gRPC| SDKServer
    UnitySDK -->|gRPC| SDKServer
    RESTSDK -->|HTTP| SDKServer
```

### SDK Package Information

| Language | Package Name | Version File | Registry |
|----------|--------------|--------------|----------|
| **Node.js** | `@google-cloud/agones-sdk` | [sdks/nodejs/package.json]() | npm |
| **C#** | `AgonesSDK` | [sdks/csharp/sdk/csharp-sdk.csproj]() | NuGet.org |
| **Rust** | `agones` | [sdks/rust/Cargo.toml]() | crates.io |
| **Unity** | `com.googleforgames.agones` | [sdks/unity/package.json]() | Unity Package |
| **Go** | `agones.dev/agones/sdks/go` | [build/Makefile:27]() | Go modules |

All SDKs maintain version parity with the Agones release version (e.g., `1.57.0-dev`).

**Sources:** [sdks/nodejs/package.json:1-30](), [sdks/csharp/sdk/csharp-sdk.csproj:1-37](), [sdks/rust/Cargo.toml:15-46](), [sdks/unity/package.json:1-12]()

---

## Communication Protocols

The SDK Server exposes two parallel interfaces for SDK communication:

### gRPC Interface (Primary)

The primary communication mechanism using Protocol Buffers:

- **Port:** 9357 (default)
- **Protocol:** gRPC over HTTP/2
- **Proto Definitions:** `proto/sdk/sdk.proto`, `proto/sdk/alpha/alpha.proto`, `proto/sdk/beta/beta.proto`
- **Services:** `SDK`, `SDK.Alpha`, `SDK.Beta`

### HTTP Gateway (Alternative)

An HTTP/JSON gateway using grpc-gateway for REST-style access:

- **Port:** 9358 (default)
- **Protocol:** HTTP/1.1 with JSON payloads
- **WebSocket Support:** Enabled via `wsproxy.WebsocketProxy`
- **Use Case:** Languages without native gRPC support, debugging, REST API clients

**Sources:** [cmd/sdk-server/main.go:95-106](), [pkg/sdkserver/sdkserver.go:209-227]()

---

## SDK Server Internal Architecture

The SDK Server uses several design patterns to efficiently manage GameServer updates while preventing API server overload.

```mermaid
graph TB
    subgraph "SDK Server (pkg/sdkserver)"
        GRPC["gRPC/HTTP Handlers<br/>Ready(), SetLabel(), etc."]
        UpdateMutex["gsUpdateMutex<br/>RWMutex"]
        StateChannel["gsStateChannel<br/>chan GameServerState"]
        
        subgraph "Cached State"
            Labels["gsLabels map[string]string"]
            Annotations["gsAnnotations map[string]string"]
            State["gsState GameServerState"]
            Counters["gsCounterUpdates map"]
            Lists["gsListUpdates map"]
            Players["gsConnectedPlayers []string"]
        end
        
        WQ["WorkerQueue<br/>workerqueue.WorkerQueue"]
        Informer["GameServer Informer<br/>gameServerLister"]
        SyncFunc["syncGameServer()<br/>PATCH operations"]
    end
    
    K8sAPI["Kubernetes API<br/>GameServer Resource"]
    
    GRPC -->|"lock & update"| UpdateMutex
    UpdateMutex --> Labels
    UpdateMutex --> Annotations
    UpdateMutex --> State
    UpdateMutex --> Counters
    UpdateMutex --> Lists
    
    GRPC -->|"enqueue operation"| WQ
    WQ -->|"rate limited<br/>500ms default"| SyncFunc
    
    SyncFunc -->|"read cached state"| Labels
    SyncFunc -->|"read cached state"| Annotations
    SyncFunc -->|"PATCH request"| K8sAPI
    
    Informer -->|"Watch updates"| K8sAPI
    Informer -->|"update cache"| Labels
```

### Worker Queue Pattern

The SDK Server uses a rate-limited worker queue to batch and throttle updates to the Kubernetes API:

- **Implementation:** `workerqueue.WorkerQueue` with constant rate limiter
- **Default Rate Limit:** 500ms (configurable via `requestsRateLimit`)
- **Queue Key Format:** Single operation type string (e.g., `"updateLabel"`, `"updateState"`)
- **Sync Function:** `syncGameServer(context.Context, string) error`

**Key Behavior:**
1. SDK method calls update in-memory state and enqueue an operation
2. Worker processes operations at most every 500ms
3. Multiple updates to the same resource type are batched into a single PATCH

**Sources:** [pkg/sdkserver/sdkserver.go:230-237](), [pkg/sdkserver/sdkserver.go:334-356]()

### GameServer Cache and Informer

The SDK Server maintains a local cache of the GameServer resource using a Kubernetes informer:

- **Informer:** `SharedInformerFactory` filtered to single GameServer by name
- **Cache:** `gameServerLister` for read access
- **Sync Mechanism:** `gsWaitForSync` WaitGroup ensures cache is populated before processing requests
- **Update Handler:** Watches for external GameServer changes and broadcasts to `WatchGameServer` streams

**Field Selector:** `metadata.name={gameServerName}` ensures informer only watches the specific GameServer.

**Sources:** [pkg/sdkserver/sdkserver.go:157-163](), [pkg/sdkserver/sdkserver.go:196-202](), [pkg/sdkserver/sdkserver.go:245-254]()

### Operation Types

The worker queue processes these operation types:

| Operation | Description | Updates |
|-----------|-------------|---------|
| `updateState` | Change GameServer state | `Status.State` |
| `updateLabel` | Set metadata labels | `ObjectMeta.Labels` |
| `updateAnnotation` | Set metadata annotations | `ObjectMeta.Annotations` |
| `updatePlayerCapacity` | Update player tracking capacity | `Status.Players.Capacity` |
| `updateConnectedPlayers` | Update connected player list | `Status.Players.IDs` |
| `updateCounters` | Update counter values | `Status.Counters` |
| `updateLists` | Update list values | `Status.Lists` |

**Sources:** [pkg/sdkserver/sdkserver.go:72-81]()

### Rate Limiting and Batching

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant SDK as SDK Client
    participant Server as SDK Server
    participant Queue as WorkerQueue
    participant K8s as Kubernetes API
    
    Game->>SDK: SetLabel("foo", "bar")
    SDK->>Server: gRPC SetLabel()
    Server->>Server: gsLabels["foo"] = "bar"
    Server->>Queue: Enqueue("updateLabel")
    
    Note over Queue: Rate limited (500ms)
    
    Game->>SDK: SetLabel("baz", "qux")
    SDK->>Server: gRPC SetLabel()
    Server->>Server: gsLabels["baz"] = "qux"
    Server->>Queue: Enqueue("updateLabel")
    
    Note over Queue: Same operation type,<br/>batched together
    
    Queue->>Server: Process "updateLabel"
    Server->>Server: Read gsLabels map
    Server->>K8s: PATCH /gameservers/{name}<br/>with both labels
    K8s-->>Server: Updated GameServer
```

**Sources:** [pkg/sdkserver/sdkserver.go:337-356](), [pkg/sdkserver/sdkserver.go:445-491]()

---

## SDK Methods

The SDK Server implements three tiers of methods corresponding to API stability:

### Stable SDK Methods (`sdk` package)

| Method | Description | State Transition |
|--------|-------------|------------------|
| `Ready()` | Mark GameServer as Ready to accept players | Starting → RequestReady → Ready |
| `Allocate()` | Self-allocate the GameServer | Ready → Allocated |
| `Shutdown()` | Gracefully shutdown the GameServer | Any → Shutdown |
| `Health()` | Send periodic health ping (streaming) | Maintains health status |
| `SetLabel(key, value)` | Set a metadata label | No state change |
| `SetAnnotation(key, value)` | Set a metadata annotation | No state change |
| `Reserve(duration)` | Reserve GameServer for duration | Ready → Reserved |
| `GetGameServer()` | Retrieve current GameServer object | No state change |
| `WatchGameServer()` | Stream GameServer updates | No state change |

**Label/Annotation Restrictions:**
- Keys must be prefixed with `agones.dev/sdk-` (enforced by `metadataPrefix`)
- Label keys must be valid DNS subdomain format
- Label values must be valid label values (63 chars, alphanumeric + `-_.`)
- Annotation keys/values validated by Kubernetes API

**Sources:** [pkg/sdkserver/sdkserver.go:648-676](), [pkg/sdkserver/sdkserver.go:712-749]()

### Beta SDK Methods (`beta` package)

| Method | Description | Feature Gate |
|--------|-------------|--------------|
| `GetCounter(key)` | Get counter value and capacity | `CountsAndLists` |
| `UpdateCounter(key, request)` | Update counter with operations | `CountsAndLists` |
| `GetList(key)` | Get list values and capacity | `CountsAndLists` |
| `UpdateList(key, request)` | Add/remove list values | `CountsAndLists` |

**Counter Update Operations:**
- `Count` - Set absolute count
- `Capacity` - Set maximum capacity
- `CountIncrement` - Increment count by N
- `CountDecrement` - Decrement count by N

**List Update Operations:**
- `AddValues` - Append values to list
- `RemoveValues` - Remove values from list
- `Capacity` - Set maximum capacity

**Sources:** [pkg/sdkserver/sdkserver.go:1362-1456](), [pkg/sdkserver/sdkserver.go:1458-1577]()

### Alpha SDK Methods (`alpha` package)

| Method | Description | Feature Gate |
|--------|-------------|--------------|
| `GetPlayerCapacity()` | Get maximum player capacity | `PlayerTracking` |
| `SetPlayerCapacity(count)` | Set maximum player capacity | `PlayerTracking` |
| `PlayerConnect(playerID)` | Register player connection | `PlayerTracking` |
| `PlayerDisconnect(playerID)` | Unregister player connection | `PlayerTracking` |
| `GetPlayerCount()` | Get connected player count | `PlayerTracking` |
| `IsPlayerConnected(playerID)` | Check if player is connected | `PlayerTracking` |
| `GetConnectedPlayers()` | List all connected players | `PlayerTracking` |

**Sources:** [pkg/sdkserver/sdkserver.go:1206-1360]()

---

## Health Checking

The SDK Server implements a health checking system to detect unresponsive game servers:

```mermaid
graph TB
    subgraph "Health Check Flow"
        GameCode["Game Server Code"]
        HealthStream["SDK.Health()<br/>streaming gRPC"]
        SDKServer["SDK Server"]
        Timer["Health Timer<br/>PeriodSeconds interval"]
        Counter["healthFailureCount"]
        
        GameCode -->|"periodic Empty messages"| HealthStream
        HealthStream -->|"touchHealthLastUpdated()"| SDKServer
        
        Timer -->|"checkHealthUpdateState()"| SDKServer
        SDKServer -->|"check time since last ping"| Counter
        Counter -->|"exceeds FailureThreshold"| StateUpdate["State → Unhealthy"]
    end
    
    subgraph "Health Configuration"
        Spec["GameServer.Spec.Health"]
        Disabled["Disabled: bool"]
        Period["PeriodSeconds: int32"]
        Threshold["FailureThreshold: int32"]
        Initial["InitialDelaySeconds: int32"]
    end
    
    Spec --> Disabled
    Spec --> Period
    Spec --> Threshold
    Spec --> Initial
    
    Spec -.->|"configures"| Timer
    Spec -.->|"configures"| Counter
```

### Health Check Mechanism

1. **Game Server Responsibility:** Game code must call `SDK.Health()` repeatedly (streaming RPC) or send periodic health pings
2. **SDK Server Tracking:** Each health ping calls `touchHealthLastUpdated()` updating `healthLastUpdated` timestamp
3. **Background Checks:** Timer triggers `checkHealthUpdateState()` every `PeriodSeconds`
4. **Failure Detection:** If time since last ping exceeds `PeriodSeconds`, increment `healthFailureCount`
5. **Unhealthy Transition:** If `healthFailureCount >= FailureThreshold`, set state to Unhealthy

**Default Health Configuration:**
- `PeriodSeconds: 5`
- `FailureThreshold: 3`
- `InitialDelaySeconds: 5`
- `Disabled: false`

**HTTP Health Endpoint:** SDK Server also exposes `/gshealthz` on port 8080 for Kubernetes liveness probes.

**Sources:** [pkg/sdkserver/sdkserver.go:261-264](), [pkg/sdkserver/sdkserver.go:876-913](), [pkg/sdkserver/sdkserver.go:216-227]()

---

## Local SDK Server

For local development and testing without a Kubernetes cluster, Agones provides `LocalSDKServer`:

```mermaid
graph TB
    subgraph "Local Development"
        GameDev["Game Server<br/>(development)"]
        LocalSDK["LocalSDKServer<br/>pkg/sdkserver/localsdk.go"]
        
        GameDev -->|"SDK calls"| LocalSDK
        LocalSDK -->|"simulated responses"| GameDev
    end
    
    subgraph "Configuration"
        FileWatcher["fsnotify.Watcher"]
        YAMLFile["gameserver.yaml<br/>(optional)"]
        DefaultGS["defaultGs()<br/>default GameServer"]
    end
    
    YAMLFile -->|"load initial state"| LocalSDK
    FileWatcher -->|"watch for changes"| YAMLFile
    FileWatcher -->|"update GameServer"| LocalSDK
    DefaultGS -.->|"fallback if no file"| LocalSDK
    
    subgraph "Test Mode"
        TestMode["testMode: bool"]
        ReqSeq["requestSequence []string"]
        ExpSeq["expectedSequence []string"]
        
        TestMode -->|"record calls"| ReqSeq
        TestMode -->|"verify against"| ExpSeq
    end
    
    LocalSDK -.->|"optional"| TestMode
```

### Local SDK Server Features

| Feature | Description |
|---------|-------------|
| **No Kubernetes Required** | Runs standalone without cluster connection |
| **File Watching** | Monitors YAML file for GameServer spec changes |
| **Test Mode** | Records SDK call sequence for conformance testing |
| **Default State** | Provides sensible defaults if no file specified |
| **WatchGameServer Support** | Simulates streaming updates |

### Usage Flags

```bash
sdk-server --local --file=/path/to/gameserver.yaml
```

**Command-Line Flags:**
- `--local` - Enable local mode
- `--file` - Path to GameServer YAML file (optional)
- `--test` - Test mode for conformance testing
- `--sdk-name` - SDK name for test logging

**Sources:** [pkg/sdkserver/localsdk.go:87-179](), [cmd/sdk-server/main.go:54-71]()

### Default GameServer

When no file is provided, `LocalSDKServer` uses `defaultGs()`:

- **Name:** `local`
- **Namespace:** `default`
- **State:** `Ready`
- **Address:** `127.0.0.1`
- **Ports:** `[{Name: "default", Port: 7777}]`
- **Counters:** `{rooms: {Count: 1, Capacity: 10}}` (if CountsAndLists enabled)
- **Lists:** `{players: {Values: ["test0", "test1", "test2"], Capacity: 100}}` (if CountsAndLists enabled)

**Sources:** [pkg/sdkserver/localsdk.go:48-85]()

---

## SDK Conformance Testing

Agones uses a conformance test suite to verify SDK implementations across languages:

### Test Categories

| Test Suite | Tests |
|------------|-------|
| **Default** | `ready`, `allocate`, `setlabel`, `setannotation`, `gameserver`, `health`, `shutdown`, `watch`, `reserve` |
| **Alpha** | `getplayercapacity`, `setplayercapacity`, `playerconnect`, `playerdisconnect`, `getplayercount`, `isplayerconnected`, `getconnectedplayers` |
| **Counters & Lists** | `getcounter`, `updatecounter`, `setcountcounter`, `setcapacitycounter`, `getlist`, `updatelist`, `addlistvalue`, `removelistvalue` |

### Running Conformance Tests

```bash
# Test specific SDK
make run-sdk-conformance-test SDK_FOLDER=go

# Test with specific feature gates
make run-sdk-conformance-test SDK_FOLDER=node \
    FEATURE_GATES="CountsAndLists=true" \
    TESTS="ready,allocate,getcounter,updatecounter"
```

**Test Architecture:**
1. SDK conformance test client runs in Docker container
2. SDK Server sidecar runs in parallel container with `--net=host`
3. Test client executes SDK calls in specified sequence
4. SDK Server validates operations and returns results
5. Random delay (1-5 seconds) before sidecar starts to test SDK blocking behavior

**Sources:** [build/includes/sdk.mk:37-41](), [build/includes/sdk.mk:129-164](), [test/sdk/go/sdk-client-test.go:1-16]()

---

## SDK Server Initialization Flow

```mermaid
sequenceDiagram
    participant Main as main()
    participant Server as SDKServer
    participant K8s as Kubernetes API
    participant Informer as GameServer Informer
    participant Queue as WorkerQueue
    
    Main->>Server: NewSDKServer()
    Server->>Server: Create informer factory<br/>with field selector
    Server->>Server: Initialize worker queue<br/>with rate limiter
    Server->>Server: gsWaitForSync.Add(1)
    
    Main->>Server: WaitForConnection()
    loop Until connected
        Server->>K8s: List GameServers (GET)
        K8s-->>Server: Response or error
    end
    
    Main->>Server: Run(ctx)
    Server->>Informer: Start informer
    Informer->>K8s: Watch GameServer
    K8s-->>Informer: Initial LIST
    Informer-->>Server: Cache synced
    
    Server->>Server: gsWaitForSync.Done()
    Server->>Server: Load health config
    Server->>Server: Start HTTP health server
    Server->>Queue: Run worker (1 goroutine)
    
    Note over Server: Ready to accept<br/>SDK calls
```

**Sources:** [pkg/sdkserver/sdkserver.go:150-241](), [pkg/sdkserver/sdkserver.go:243-297](), [cmd/sdk-server/main.go:132-163]()

---

## Version Synchronization

All SDK packages maintain synchronized versions with the Agones release:

| Component | Version Source |
|-----------|----------------|
| **Base Version** | [build/Makefile:27]() `base_version = 1.57.0` |
| **Node.js SDK** | [sdks/nodejs/package.json:29]() `"version": "1.57.0-dev"` |
| **C# SDK** | [sdks/csharp/sdk/csharp-sdk.csproj:16]() `<Version>1.57.0-dev</Version>` |
| **Rust SDK** | [sdks/rust/Cargo.toml:17]() `version = "1.57.0-dev"` |
| **Unity SDK** | [sdks/unity/package.json:3]() `"version": "1.57.0-dev"` |
| **SDK Server** | Built with `-ldflags "-X agones.dev/agones/pkg.Version=$(VERSION)"` |

**Version Format:** `{major}.{minor}.{patch}-{suffix}` where suffix is typically `dev` for development builds.

**Sources:** [build/Makefile:27-36](), [build/Makefile:147]()

---

# Page: Multi-Cluster Architecture

# Multi-Cluster Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/allocator/main.go
- cmd/allocator/main_test.go
- cmd/allocator/metrics.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/apis/allocation/v1/gameserverallocation.go
- pkg/apis/allocation/v1/gameserverallocation_test.go
- pkg/apis/allocation/v1/zz_generated.deepcopy.go
- pkg/gameserverallocations/allocation_cache_test.go
- pkg/gameserverallocations/allocator.go
- pkg/gameserverallocations/allocator_test.go
- pkg/gameserverallocations/controller.go
- pkg/gameserverallocations/controller_test.go
- pkg/gameserverallocations/find_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allocator_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/e2e/gameserverallocation_test.go

</details>



## Purpose and Scope

This document describes Agones' multi-cluster allocation architecture, which enables game server allocation across multiple Kubernetes clusters. This allows game studios to distribute player traffic globally, implement disaster recovery, optimize infrastructure costs, and provide latency-based routing.

For information about single-cluster allocation, see [GameServer Allocation](#6.3). For details on the GameServerAllocation CRD specification, see [Custom Resource Definitions](#2.2).

## Overview

Multi-cluster allocation allows a primary cluster's `agones-allocator` service to allocate GameServers from remote clusters. When multi-cluster allocation is enabled, the allocator evaluates `GameServerAllocationPolicy` resources that define remote cluster endpoints, priorities, and authentication credentials. The allocator attempts allocation from clusters in priority order until a GameServer is successfully allocated.

The architecture uses mutual TLS (mTLS) for secure cross-cluster communication, with each cluster maintaining its own set of certificates for authentication.

**Sources:** [pkg/gameserverallocations/allocator.go:306-352](), [site/content/en/docs/Installation/Install Agones/helm.md:1-100]()

## Architecture Components

```mermaid
graph TB
    subgraph "Primary Cluster (us-west)"
        Client["Allocation Client<br/>(Game Backend)"]
        PrimaryAlloc["agones-allocator<br/>Deployment"]
        PrimaryGSAP["GameServerAllocationPolicy<br/>Priority: 100"]
        PrimaryFleet["Fleet: game-servers"]
        PrimaryGS["GameServer Pods"]
    end
    
    subgraph "Remote Cluster 1 (eu-west)"
        RemoteAlloc1["agones-allocator<br/>Service: LoadBalancer"]
        RemoteGSAP1["GameServerAllocationPolicy<br/>Priority: 200<br/>AllocationEndpoints"]
        RemoteFleet1["Fleet: game-servers"]
        RemoteGS1["GameServer Pods"]
    end
    
    subgraph "Remote Cluster 2 (asia-east)"
        RemoteAlloc2["agones-allocator<br/>Service: LoadBalancer"]
        RemoteGSAP2["GameServerAllocationPolicy<br/>Priority: 300<br/>AllocationEndpoints"]
        RemoteFleet2["Fleet: game-servers"]
        RemoteGS2["GameServer Pods"]
    end
    
    subgraph "Security Layer"
        ClientCert["allocator-client.default<br/>Secret: Client Certificate"]
        ServerCert1["allocator-tls<br/>Secret: Server Certificate"]
        ServerCert2["allocator-tls<br/>Secret: Server Certificate"]
        CACert["allocator-client-ca<br/>Secret: CA Certificate"]
    end
    
    Client -->|"GameServerAllocation<br/>multiClusterSetting.enabled=true"| PrimaryAlloc
    PrimaryAlloc -->|"reads"| PrimaryGSAP
    PrimaryAlloc -->|"reads"| RemoteGSAP1
    PrimaryAlloc -->|"reads"| RemoteGSAP2
    
    PrimaryAlloc -->|"1. Try local (Priority 100)"| PrimaryFleet
    PrimaryAlloc -->|"2. gRPC with mTLS (Priority 200)"| RemoteAlloc1
    PrimaryAlloc -->|"3. gRPC with mTLS (Priority 300)"| RemoteAlloc2
    
    PrimaryFleet --> PrimaryGS
    RemoteAlloc1 --> RemoteFleet1
    RemoteFleet1 --> RemoteGS1
    RemoteAlloc2 --> RemoteFleet2
    RemoteFleet2 --> RemoteGS2
    
    PrimaryAlloc -.->|"uses"| ClientCert
    RemoteAlloc1 -.->|"presents"| ServerCert1
    RemoteAlloc2 -.->|"presents"| ServerCert2
    PrimaryAlloc -.->|"validates with"| CACert
```

**Multi-Cluster Allocation Component Diagram**

The primary cluster's allocator acts as the coordinator, reading all `GameServerAllocationPolicy` resources and making allocation decisions based on priority.

**Sources:** [pkg/gameserverallocations/allocator.go:306-352](), [install/helm/agones/templates/service/allocation.yaml:143-446]()

## GameServerAllocationPolicy Resource

The `GameServerAllocationPolicy` CRD defines how the allocator should connect to remote clusters. Each policy specifies a cluster's priority, connection information, and authentication credentials.

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `spec.priority` | integer | Lower values are tried first. Local cluster typically uses priority 100 |
| `spec.weight` | integer | Used for weighted random selection among policies with the same priority |
| `spec.connectionInfo.clusterName` | string | Identifier for the remote cluster |
| `spec.connectionInfo.allocationEndpoints` | []string | List of allocator service endpoints (IP or hostname). Empty for local allocation |
| `spec.connectionInfo.namespace` | string | Target namespace for allocation in the remote cluster |
| `spec.connectionInfo.secretName` | string | Name of secret containing client certificates |
| `spec.connectionInfo.serverCA` | []byte | PEM-encoded CA certificate for validating the remote allocator's certificate |

**Sources:** [pkg/apis/multicluster/v1/gameserverallocationpolicy.go:1-150](), [pkg/gameserverallocations/allocator.go:306-323]()

### Policy Priority and Selection

The allocator uses `ConnectionInfoIterator` to process policies in priority order:

```mermaid
graph LR
    Policies["GameServerAllocationPolicy<br/>Resources"] -->|"sorted by priority"| Iterator["multiclusterv1.NewConnectionInfoIterator"]
    Iterator -->|"Next()"| Local["Local Allocation<br/>(AllocationEndpoints empty)"]
    Iterator -->|"Next()"| Remote1["Remote Cluster 1<br/>(Priority 200)"]
    Iterator -->|"Next()"| Remote2["Remote Cluster 2<br/>(Priority 300)"]
    
    Local -->|"allocateFromLocalCluster"| LocalResult{"Allocated?"}
    LocalResult -->|"Yes"| Return["Return Result"]
    LocalResult -->|"No"| Remote1
    
    Remote1 -->|"allocateFromRemoteCluster"| Remote1Result{"Allocated?"}
    Remote1Result -->|"Yes"| Return
    Remote1Result -->|"No"| Remote2
    
    Remote2 -->|"allocateFromRemoteCluster"| Remote2Result{"Allocated?"}
    Remote2Result -->|"Yes"| Return
    Remote2Result -->|"No"| Unallocated["Return UnAllocated"]
```

**Policy Iteration and Fallback Logic**

The iterator processes policies sequentially until an allocation succeeds or all policies are exhausted.

**Sources:** [pkg/gameserverallocations/allocator.go:324-351](), [pkg/apis/multicluster/v1/gameserverallocationpolicy.go:100-150]()

### Example Policy Configurations

**Local Cluster Policy:**
```yaml
apiVersion: multicluster.agones.dev/v1
kind: GameServerAllocationPolicy
metadata:
  name: local-cluster
  namespace: default
spec:
  priority: 100
  weight: 100
  connectionInfo:
    clusterName: "primary-us-west"
    namespace: default
    # Empty allocationEndpoints means local allocation
```

**Remote Cluster Policy:**
```yaml
apiVersion: multicluster.agones.dev/v1
kind: GameServerAllocationPolicy
metadata:
  name: remote-eu-west
  namespace: default
spec:
  priority: 200
  weight: 100
  connectionInfo:
    clusterName: "remote-eu-west"
    allocationEndpoints:
      - "allocator.eu-west.example.com:443"
      - "192.0.2.10:443"  # Fallback IP
    namespace: default
    secretName: "eu-west-client-secret"
    serverCA: "LS0tLS1CRUdJTi..." # Base64-encoded PEM
```

**Sources:** [test/e2e/gameserverallocation_test.go:207-273](), [pkg/gameserverallocations/controller_test.go:213-234]()

## Allocation Flow

The multi-cluster allocation process follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Game Backend"
    participant Allocator as "agones-allocator<br/>applyMultiClusterAllocation"
    participant K8s as "Kubernetes API"
    participant PolicyLister as "allocationPolicyLister"
    participant RemoteAlloc as "Remote Allocator<br/>(gRPC)"
    
    Client->>Allocator: GameServerAllocation<br/>(multiClusterSetting.enabled=true)
    
    Allocator->>PolicyLister: List(policySelector)
    PolicyLister-->>Allocator: []GameServerAllocationPolicy
    
    Allocator->>Allocator: NewConnectionInfoIterator(policies)
    
    loop For each policy (by priority)
        Allocator->>Allocator: connectionInfo = iterator.Next()
        
        alt AllocationEndpoints empty
            Allocator->>Allocator: allocateFromLocalCluster(gsa)
            Allocator->>K8s: List GameServers (cache)
            Allocator->>K8s: PATCH GameServer state=Allocated
            K8s-->>Allocator: Updated GameServer
        else AllocationEndpoints present
            Allocator->>Allocator: createRemoteClusterDialOption
            Allocator->>Allocator: getClientCertificates(secretName)
            Allocator->>RemoteAlloc: grpcClient.Allocate(request)<br/>(with mTLS)
            
            alt Remote allocation successful
                RemoteAlloc-->>Allocator: AllocationResponse
            else Remote allocation failed
                RemoteAlloc-->>Allocator: Error
                Note over Allocator: Try next endpoint or policy
            end
        end
        
        alt Allocation successful
            Allocator-->>Client: GameServerAllocation<br/>(state=Allocated)
        end
    end
    
    Allocator-->>Client: GameServerAllocation<br/>(state=UnAllocated)
```

**Multi-Cluster Allocation Sequence**

The allocator iterates through policies, attempting local allocation first (if configured), then remote allocations in priority order.

**Sources:** [pkg/gameserverallocations/allocator.go:306-404](), [pkg/gameserverallocations/allocator.go:254-304]()

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `applyMultiClusterAllocation` | [pkg/gameserverallocations/allocator.go:308-352]() | Main entry point for multi-cluster allocation logic |
| `allocateFromLocalCluster` | [pkg/gameserverallocations/allocator.go:256-304]() | Handles allocation from the local cluster |
| `allocateFromRemoteCluster` | [pkg/gameserverallocations/allocator.go:356-404]() | Makes gRPC call to remote allocator with retry logic |
| `createRemoteClusterDialOption` | [pkg/gameserverallocations/allocator.go:407-438]() | Sets up TLS configuration for remote connection |
| `getClientCertificates` | [pkg/gameserverallocations/allocator.go:441-455]() | Retrieves client certificates from Kubernetes secret |

**Sources:** [pkg/gameserverallocations/allocator.go:306-455]()

## Security and mTLS Configuration

Multi-cluster allocation uses mutual TLS authentication to secure communication between clusters. The primary cluster presents client certificates, and remote clusters present server certificates.

### Certificate Architecture

```mermaid
graph TB
    subgraph "Primary Cluster Secrets"
        ClientSecret["allocator-client.default<br/>Secret (each namespace)"]
        ClientCert["tls.crt<br/>(Client Certificate)"]
        ClientKey["tls.key<br/>(Client Private Key)"]
        ClientSecret --> ClientCert
        ClientSecret --> ClientKey
        
        CASecret["allocator-client-ca<br/>Secret"]
        CACert["client-ca.crt<br/>(CA Certificate)"]
        CASecret --> CACert
    end
    
    subgraph "Remote Cluster Secrets"
        ServerSecret["allocator-tls<br/>Secret"]
        ServerCert["tls.crt<br/>(Server Certificate)"]
        ServerKey["tls.key<br/>(Server Private Key)"]
        ServerSecret --> ServerCert
        ServerSecret --> ServerKey
        
        ServerCASecret["allocator-tls-ca<br/>Secret"]
        ServerCACert["tls-ca.crt<br/>(Server CA)"]
        ServerCASecret --> ServerCACert
    end
    
    subgraph "Policy Reference"
        GSAP["GameServerAllocationPolicy"]
        GSAPSecret["spec.connectionInfo.secretName"]
        GSAPServerCA["spec.connectionInfo.serverCA"]
        GSAP --> GSAPSecret
        GSAP --> GSAPServerCA
    end
    
    GSAPSecret -.->|"references"| ClientSecret
    GSAPServerCA -.->|"contains PEM data"| ServerCACert
    
    subgraph "TLS Handshake"
        PrimaryAlloc["Primary Allocator"]
        RemoteAlloc["Remote Allocator"]
        
        PrimaryAlloc -->|"presents"| ClientCert
        RemoteAlloc -->|"validates with"| CACert
        
        RemoteAlloc -->|"presents"| ServerCert
        PrimaryAlloc -->|"validates with"| GSAPServerCA
    end
```

**mTLS Certificate Flow**

The primary allocator loads client certificates from secrets referenced in `GameServerAllocationPolicy`, and validates remote server certificates against the policy's `serverCA` field.

**Sources:** [install/helm/agones/templates/service/allocation.yaml:448-539](), [pkg/gameserverallocations/allocator.go:407-455]()

### Secret Structure

**Client Certificate Secret (Primary Cluster):**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: allocator-client.default
  namespace: default
type: kubernetes.io/tls
data:
  tls.crt: <base64-encoded-client-cert>
  tls.key: <base64-encoded-client-key>
  ca.crt: <base64-encoded-ca-cert>  # Optional
```

**Server Certificate Secret (Remote Cluster):**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: allocator-tls
  namespace: agones-system
type: kubernetes.io/tls
data:
  tls.crt: <base64-encoded-server-cert>
  tls.key: <base64-encoded-server-key>
```

**Sources:** [install/helm/agones/templates/service/allocation.yaml:477-498](), [install/helm/agones/templates/service/allocation.yaml:520-537]()

### TLS Configuration in Code

The allocator configures TLS using certificates loaded from secrets:

```mermaid
graph LR
    getClientCerts["getClientCertificates()"]
    secretLister["secretLister.Secrets(namespace).Get(secretName)"]
    
    getClientCerts --> secretLister
    secretLister --> extractCerts["Extract:<br/>secret.Data['tls.crt']<br/>secret.Data['tls.key']<br/>secret.Data['ca.crt']"]
    
    extractCerts --> createDialOpt["createRemoteClusterDialOption()"]
    createDialOpt --> loadKeyPair["tls.X509KeyPair(clientCert, clientKey)"]
    createDialOpt --> buildCertPool["x509.NewCertPool()<br/>AppendCertsFromPEM(serverCA)"]
    
    loadKeyPair --> tlsConfig["tls.Config{<br/>  Certificates: []tls.Certificate{cert}<br/>  RootCAs: certPool<br/>}"]
    buildCertPool --> tlsConfig
    
    tlsConfig --> grpcCreds["credentials.NewTLS(tlsConfig)"]
    grpcCreds --> dialOption["grpc.DialOption"]
```

**TLS Configuration Construction**

The allocator builds gRPC dial options with mTLS credentials for secure remote connections.

**Sources:** [pkg/gameserverallocations/allocator.go:407-438](), [pkg/gameserverallocations/allocator.go:441-455]()

### Certificate Secret Field Names

| Constant | Value | Description |
|----------|-------|-------------|
| `secretClientCertName` | `"tls.crt"` | Client certificate field in secret |
| `secretClientKeyName` | `"tls.key"` | Client private key field in secret |
| `secretCACertName` | `"ca.crt"` | CA certificate field in secret |

**Sources:** [pkg/gameserverallocations/allocator.go:79-81]()

## Remote Cluster Communication

### Endpoint Resolution and Retry

The allocator supports multiple endpoints per remote cluster for high availability. If the first endpoint fails, it tries subsequent endpoints before considering the cluster unavailable.

```mermaid
graph TD
    Start["allocateFromRemoteCluster()"] --> GetEndpoints["connectionInfo.AllocationEndpoints"]
    GetEndpoints --> RetryLoop["Retry(remoteAllocationRetry)"]
    
    RetryLoop --> EndpointLoop["for i, ip := range AllocationEndpoints"]
    
    EndpointLoop --> CheckTimeout{"ctx.Done()?"}
    CheckTimeout -->|"Yes"| ReturnTimeout["return ErrTotalTimeoutExceeded"]
    CheckTimeout -->|"No"| AddPort["endpoint = addPort(ip)"]
    
    AddPort --> MakeCall["remoteAllocationCallback(endpoint, dialOpts, request)"]
    
    MakeCall --> CheckError{"err != nil?"}
    CheckError -->|"Yes, has more endpoints"| NextEndpoint["Try next endpoint"]
    CheckError -->|"Yes, no more endpoints"| ReturnError["return err"]
    CheckError -->|"No"| Success["break (success)"]
    
    NextEndpoint --> EndpointLoop
    Success --> ConvertResponse["converters.ConvertAllocationResponseToGSA()"]
    ConvertResponse --> Return["return result"]
```

**Remote Allocation Retry and Endpoint Fallback**

The allocator retries failed requests and tries alternate endpoints before failing over to the next policy priority.

**Sources:** [pkg/gameserverallocations/allocator.go:356-404](), [pkg/gameserverallocations/allocator.go:88-99]()

### Retry Configuration

| Variable | Configuration | Description |
|----------|---------------|-------------|
| `remoteAllocationRetry` | Steps: 7, Duration: 100ms, Factor: 2.0 | Exponential backoff for retrying remote allocation calls |
| `remoteAllocationTimeout` | Default: 10 seconds | Timeout for a single remote allocation call |
| `totalRemoteAllocationTimeout` | Default: 30 seconds | Total timeout including all retries |

**Sources:** [pkg/gameserverallocations/allocator.go:95-99](), [cmd/allocator/main.go:107-108]()

### gRPC Client Setup

The remote allocation callback creates a new gRPC client for each request:

**Callback Function Signature:**
```go
remoteAllocationCallback func(
    ctx context.Context,
    endpoint string,
    dialOpts grpc.DialOption,
    request *pb.AllocationRequest,
) (*pb.AllocationResponse, error)
```

**Default Implementation:**
[pkg/gameserverallocations/allocator.go:145-156]() - Creates connection, sets timeout, calls `grpcClient.Allocate()`.

**Sources:** [pkg/gameserverallocations/allocator.go:112](), [pkg/gameserverallocations/allocator.go:145-156]()

## Helm Configuration

The allocator service can be configured via Helm values to enable multi-cluster allocation:

### Allocator Service Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `agones.allocator.service.serviceType` | `LoadBalancer` | Expose allocator as LoadBalancer for remote access |
| `agones.allocator.disableMTLS` | `false` | Disable mutual TLS (not recommended for production) |
| `agones.allocator.disableTLS` | `false` | Disable TLS entirely (not recommended) |
| `agones.allocator.remoteAllocationTimeout` | `10s` | Timeout for single remote allocation call |
| `agones.allocator.totalRemoteAllocationTimeout` | `30s` | Total timeout for all remote allocation retries |
| `agones.allocator.generateClientTLS` | `true` | Auto-generate client certificates |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:250-290](), [install/helm/agones/templates/service/allocation.yaml:16-93]()

### Environment Variables

The allocator deployment uses these environment variables for multi-cluster configuration:

| Variable | Source | Description |
|----------|--------|-------------|
| `REMOTE_ALLOCATION_TIMEOUT` | `agones.allocator.remoteAllocationTimeout` | Timeout for individual remote calls |
| `TOTAL_REMOTE_ALLOCATION_TIMEOUT` | `agones.allocator.totalRemoteAllocationTimeout` | Cumulative timeout for all retries |
| `DISABLE_MTLS` | `agones.allocator.disableMTLS` | Flag to disable mutual TLS |
| `DISABLE_TLS` | `agones.allocator.disableTLS` | Flag to disable TLS entirely |

**Sources:** [install/helm/agones/templates/service/allocation.yaml:284-291](), [cmd/allocator/main.go:81-90]()

## Multi-Cluster Allocation Request

To enable multi-cluster allocation, the `GameServerAllocation` request must set `multiClusterSetting.enabled` to `true`:

```yaml
apiVersion: allocation.agones.dev/v1
kind: GameServerAllocation
metadata:
  name: simple-game-server-allocation
  namespace: default
spec:
  multiClusterSetting:
    enabled: true
    policySelector:
      matchLabels:
        region: "us-west"
  selectors:
    - matchLabels:
        game: "xonotic"
```

The allocator reads the `policySelector` to filter which `GameServerAllocationPolicy` resources to consider.

**Sources:** [pkg/apis/allocation/v1/gameserverallocation.go:70-73](), [pkg/gameserverallocations/allocator.go:227-231](), [pkg/gameserverallocations/allocator.go:309-316]()

## Testing Multi-Cluster Allocation

The codebase includes comprehensive tests for multi-cluster allocation scenarios:

### Test Coverage

| Test | File | Description |
|------|------|-------------|
| `TestMultiClusterAllocationFromLocal` | [pkg/gameserverallocations/controller_test.go:207-273]() | Tests local allocation when policy has empty endpoints |
| `TestMultiClusterAllocationFromRemote` | [pkg/gameserverallocations/controller_test.go:383-458]() | Tests successful remote allocation via gRPC |
| `TestAllocatorAfterDeleteReplica` | [test/e2e/allocator/pod_termination_test.go:40-110]() | Tests allocation during allocator pod termination |
| Remote endpoint fallback | [pkg/gameserverallocations/controller_test.go:556-598]() | Tests trying multiple endpoints when first fails |

**Sources:** [pkg/gameserverallocations/controller_test.go:207-598](), [test/e2e/allocator/pod_termination_test.go:1-110]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/README.md
- build/build-image/Dockerfile
- build/build-sdk-images/go/Dockerfile
- build/build-sdk-images/node/Dockerfile
- build/build-sdk-images/restapi/Dockerfile
- build/e2e-image/Dockerfile
- build/includes/google-cloud.mk
- build/terraform/gke/module.tf
- examples/autoscaler-webhook/Dockerfile
- examples/crd-client/Dockerfile
- examples/simple-game-server/Dockerfile
- install/terraform/modules/eks/eks.tf
- install/terraform/modules/gke/cluster.tf
- install/terraform/modules/gke/variables.tf

</details>



This guide provides comprehensive information for developers contributing to Agones. It covers the development environment, build system architecture, testing workflows, and infrastructure provisioning. The Agones development environment uses Docker containers to encapsulate all dependencies, with Make as the primary orchestration tool, ensuring consistent builds across different platforms.

For detailed setup instructions, see [Development Environment Setup](#3.1). For build system internals, see [Build System](#3.2). For cluster provisioning, see [Infrastructure as Code](#3.4).

## Development Philosophy

Agones development follows a containerized approach where all build tools, compilers, and dependencies are packaged inside Docker images. This eliminates the need to install language-specific toolchains, Kubernetes tools, or cloud SDKs on your local machine. The only requirements are:

- **Docker** - For running build containers
- **Make** - For orchestrating build tasks

All other dependencies (Go compiler, kubectl, Helm, gcloud, Terraform, protobuf compilers, language SDKs) are provided by build images defined in [build/build-image/Dockerfile:1-144]() and related SDK build images.

**Sources:** [build/README.md:1-60]()

## Development Workflow Overview

The following diagram illustrates the complete developer workflow from writing code to deploying and testing on Kubernetes clusters:

```mermaid
graph TB
    subgraph "Developer Workstation"
        SourceCode["Source Code<br/>(Go, YAML, Proto)"]
        MakeCommand["make commands<br/>(build-images, test-go, lint)"]
        LocalDocker["Local Docker Engine"]
    end
    
    subgraph "Build Container Execution"
        BuildImage["agones-build:latest<br/>(build/build-image/Dockerfile)"]
        GoCompiler["Go 1.25.0<br/>golangci-lint<br/>goimports"]
        K8sTools["kubectl 1.33.5<br/>Helm 3.18.4<br/>gcloud CLI"]
        CodeGen["Code Generators<br/>protoc, k8s codegen"]
    end
    
    subgraph "Build Artifacts"
        ControllerImage["agones-controller<br/>Docker Image"]
        AllocatorImage["agones-allocator<br/>Docker Image"]
        SDKServerImage["agones-sdk<br/>Docker Image"]
        HelmChart["Helm Chart<br/>install/helm/agones"]
        SDKPackages["SDK Packages<br/>(npm, NuGet, crates.io)"]
    end
    
    subgraph "Test Clusters"
        Minikube["Minikube Cluster<br/>(make minikube-test-cluster)"]
        Kind["Kind Cluster<br/>(make kind-test-cluster)"]
        GKE["GKE Cluster<br/>(make gcloud-test-cluster)"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>(make test-go)"]
        E2ETests["E2E Tests<br/>(make minikube-test-e2e)"]
        PerformanceTests["Performance Tests<br/>(make perf-test)"]
    end
    
    SourceCode --> MakeCommand
    MakeCommand --> LocalDocker
    LocalDocker --> BuildImage
    
    BuildImage --> GoCompiler
    BuildImage --> K8sTools
    BuildImage --> CodeGen
    
    GoCompiler --> ControllerImage
    GoCompiler --> AllocatorImage
    GoCompiler --> SDKServerImage
    CodeGen --> SDKPackages
    K8sTools --> HelmChart
    
    ControllerImage --> Minikube
    ControllerImage --> Kind
    ControllerImage --> GKE
    AllocatorImage --> Minikube
    AllocatorImage --> Kind
    AllocatorImage --> GKE
    SDKServerImage --> Minikube
    SDKServerImage --> Kind
    SDKServerImage --> GKE
    HelmChart --> Minikube
    HelmChart --> Kind
    HelmChart --> GKE
    
    MakeCommand --> UnitTests
    Minikube --> E2ETests
    GKE --> PerformanceTests
```

**Sources:** [build/README.md:10-49]()

## Build System Architecture

The Agones build system consists of multiple specialized Docker images, each serving a specific purpose in the build pipeline:

```mermaid
graph TB
    subgraph "Primary Build Image"
        BuildImage["agones-build<br/>build/build-image/Dockerfile"]
        BuildTools["Go 1.25.0<br/>kubectl 1.33.5<br/>Helm 3.18.4<br/>Terraform 1.5.4<br/>gcloud CLI<br/>Hugo 0.152.2"]
        BuildLinters["golangci-lint 1.64.8<br/>yamllint<br/>htmltest 0.17.0"]
        BuildCodeGen["k8s code-generator<br/>gen-crd-api-reference-docs"]
    end
    
    subgraph "SDK Build Images"
        SDKBase["agones-build-sdk-base<br/>(base layer)"]
        GoSDK["agones-build-sdk-go<br/>build/build-sdk-images/go/Dockerfile<br/>Go 1.25.0<br/>protoc-gen-go<br/>protoc-gen-go-grpc"]
        NodeSDK["agones-build-sdk-node<br/>build/build-sdk-images/node/Dockerfile<br/>Node.js 20<br/>grpc-tools"]
        RestSDK["agones-build-sdk-restapi<br/>build/build-sdk-images/restapi/Dockerfile<br/>Go 1.25.0<br/>OpenJDK 21"]
        CSharpSDK["agones-build-sdk-csharp<br/>.NET SDK"]
        RustSDK["agones-build-sdk-rust<br/>Rust toolchain"]
    end
    
    subgraph "Testing Images"
        E2EImage["agones-build-e2e<br/>build/e2e-image/Dockerfile<br/>Go 1.25.0<br/>kubectl 1.33.5<br/>Helm 3.18.4<br/>gotestsum"]
    end
    
    subgraph "Makefile Orchestration"
        MainMake["build/Makefile<br/>(main orchestrator)"]
        GoogleCloudMk["build/includes/google-cloud.mk<br/>(GKE cluster management)"]
        ReleaseMk["build/includes/release.mk<br/>(release process)"]
        WebsiteMk["build/includes/website.mk<br/>(documentation)"]
    end
    
    BuildImage --> BuildTools
    BuildImage --> BuildLinters
    BuildImage --> BuildCodeGen
    
    SDKBase --> GoSDK
    SDKBase --> NodeSDK
    SDKBase --> RestSDK
    SDKBase --> CSharpSDK
    SDKBase --> RustSDK
    
    MainMake --> BuildImage
    MainMake --> E2EImage
    MainMake --> GoSDK
    MainMake --> NodeSDK
    MainMake --> RestSDK
    
    GoogleCloudMk --> BuildImage
    ReleaseMk --> BuildImage
    WebsiteMk --> BuildImage
```

**Sources:** [build/build-image/Dockerfile:1-144](), [build/e2e-image/Dockerfile:1-50](), [build/build-sdk-images/go/Dockerfile:1-40](), [build/build-sdk-images/node/Dockerfile:1-40](), [build/build-sdk-images/restapi/Dockerfile:1-38]()

## Common Development Workflows

### Local Development and Testing

| Workflow | Command | Description |
|----------|---------|-------------|
| **Build all images** | `make build-images` | Compiles Go code and builds all Agones Docker images (controller, allocator, extensions, ping, sdk-server) |
| **Run unit tests** | `make test-go` | Executes Go unit tests with race detection |
| **Run linters** | `make lint` | Runs golangci-lint and yamllint on the codebase |
| **Format code** | `make fmt` | Formats Go code with goimports |
| **Generate code** | `make gen-all` | Regenerates protobuf, CRD client code, and API documentation |
| **Build SDKs** | `make build-sdks` | Compiles all language-specific SDK packages |

### Cluster Setup and Installation

| Workflow | Command | Description |
|----------|---------|-------------|
| **Create Minikube cluster** | `make minikube-test-cluster` | Creates a local Minikube cluster with appropriate configuration |
| **Install on Minikube** | `make minikube-install` | Pushes images to Minikube and installs Agones via Helm |
| **Create GKE cluster** | `make gcloud-test-cluster` | Provisions a GKE cluster using Terraform |
| **Install on GKE** | `make gcloud-terraform-install` | Creates GKE cluster and installs Agones in one step |
| **Create Kind cluster** | `make kind-test-cluster` | Creates a local Kind (Kubernetes in Docker) cluster |

### End-to-End Testing

| Workflow | Command | Description |
|----------|---------|-------------|
| **Run E2E tests** | `make minikube-test-e2e` | Executes full end-to-end test suite against Minikube cluster |
| **Run specific test** | `make minikube-test-e2e ARGS='-run TestGameServerAllocation'` | Runs a specific E2E test by name |
| **Run with feature gates** | `make minikube-test-e2e FEATURE_GATES="Example=true"` | Runs E2E tests with specific feature gates enabled |

**Sources:** [build/README.md:30-59]()

## Build Image Tool Versions

The build images maintain specific versions of tools to ensure reproducible builds across development environments and CI/CD pipelines:

| Tool | Version | Purpose | Source |
|------|---------|---------|--------|
| **Go** | 1.25.0 | Compile Agones control plane and SDKs | [build/build-image/Dockerfile:31]() |
| **kubectl** | 1.33.5 | Kubernetes cluster interaction | [build/build-image/Dockerfile:55]() |
| **Helm** | 3.18.4 | Package management and installation | [build/build-image/Dockerfile:68]() |
| **Terraform** | 1.5.4 | Infrastructure provisioning | [build/build-image/Dockerfile:137]() |
| **Hugo** | 0.152.2 | Documentation website generation | [build/build-image/Dockerfile:99]() |
| **Node.js** | 24 (build), 20 (SDK) | Website and Node.js SDK | [build/build-image/Dockerfile:113](), [build/build-sdk-images/node/Dockerfile:29]() |
| **golangci-lint** | 1.64.8 | Go code linting | [build/build-image/Dockerfile:78]() |
| **Kubernetes** | 1.33.5 | Code generator compatibility | [build/build-image/Dockerfile:65]() |

These versions are synchronized across:
- Main build image ([build/build-image/Dockerfile:1-144]())
- E2E test image ([build/e2e-image/Dockerfile:1-50]())
- SDK build images ([build/build-sdk-images/go/Dockerfile:23](), [build/build-sdk-images/node/Dockerfile:29](), [build/build-sdk-images/restapi/Dockerfile:23]())
- Example Dockerfiles ([examples/simple-game-server/Dockerfile:16](), [examples/autoscaler-webhook/Dockerfile:16](), [examples/crd-client/Dockerfile:16]())

**Sources:** [build/build-image/Dockerfile:31-137](), [build/e2e-image/Dockerfile:16-32]()

## Infrastructure Provisioning

Agones provides Terraform modules for provisioning Kubernetes clusters on both Google Cloud Platform (GKE) and Amazon Web Services (EKS):

### GKE Cluster Architecture

```mermaid
graph TB
    subgraph "Terraform Module"
        GKEModule["install/terraform/modules/gke/cluster.tf"]
        Variables["install/terraform/modules/gke/variables.tf"]
    end
    
    subgraph "GKE Cluster Components"
        ControlPlane["GKE Control Plane<br/>Kubernetes 1.33"]
        
        subgraph "Node Pools"
            DefaultPool["default node pool<br/>e2-standard-4<br/>4 nodes (configurable)<br/>game-server tag"]
            SystemPool["agones-system node pool<br/>e2-standard-4<br/>1 node<br/>taint: agones.dev/agones-system=true:NoExecute"]
            MetricsPool["agones-metrics node pool<br/>e2-standard-4<br/>1 node (optional)<br/>taint: agones.dev/agones-metrics=true:NoExecute"]
            WindowsPool["windows node pool<br/>WINDOWS_LTSC_CONTAINERD<br/>0 nodes (configurable)<br/>game-server tag"]
        end
        
        Firewall["Firewall Rule<br/>UDP ports 7000-8000<br/>target: game-server tag"]
    end
    
    GKEModule --> Variables
    Variables --> ControlPlane
    
    ControlPlane --> DefaultPool
    ControlPlane --> SystemPool
    ControlPlane --> MetricsPool
    ControlPlane --> WindowsPool
    
    GKEModule --> Firewall
    Firewall --> DefaultPool
    Firewall --> WindowsPool
```

**Key Configuration Options** ([install/terraform/modules/gke/variables.tf:18-41]()):

- `machineType`: Instance type for game server nodes (default: `e2-standard-4`)
- `initialNodeCount`: Number of game server nodes (default: `4`)
- `kubernetesVersion`: Kubernetes version prefix (default: `1.33`)
- `autoscale`: Enable node pool autoscaling (default: `false`)
- `minNodeCount`/`maxNodeCount`: Autoscaling bounds (default: `1`/`5`)
- `windowsInitialNodeCount`: Number of Windows nodes (default: `0`)
- `enableImageStreaming`: Enable GKE image streaming (default: `true`)

The GKE module creates specialized node pools with taints to ensure Agones system components run on dedicated nodes, preventing interference from game server workloads.

**Sources:** [install/terraform/modules/gke/cluster.tf:1-294](), [install/terraform/modules/gke/variables.tf:1-71]()

### EKS Cluster Architecture

The EKS Terraform module ([install/terraform/modules/eks/eks.tf:1-132]()) provisions:

- VPC with public subnets across availability zones
- EKS cluster running Kubernetes 1.34
- Three worker groups via launch templates:
  - `default`: Game server nodes with configurable instance type and count
  - `agones-system`: Single node with taint `agones.dev/agones-system=true:NoExecute`
  - `agones-metrics`: Single node with taint `agones.dev/agones-metrics=true:NoExecute`
- Security group allowing UDP traffic on ports 7000-8000

**Sources:** [install/terraform/modules/eks/eks.tf:98-131]()

## Make Target Quick Reference

### Build Targets

| Target | Description | Output |
|--------|-------------|--------|
| `build-images` | Build all Agones Docker images | Images tagged with current version |
| `build-controller-image` | Build only agones-controller | `agones-controller` image |
| `build-allocator-image` | Build only agones-allocator | `agones-allocator` image |
| `build-sdk-server-image` | Build only SDK server | `agones-sdk` image |
| `build-sdks` | Build all language SDKs | SDK packages in `sdks/` directories |
| `build-example-cpp-simple` | Build C++ example | `cpp-simple-server` image |

### Test Targets

| Target | Description | Notes |
|--------|-------------|-------|
| `test-go` | Run Go unit tests | Uses `gotestsum` test runner |
| `lint` | Run all linters | golangci-lint, yamllint |
| `minikube-test-e2e` | Run E2E tests on Minikube | Requires `minikube-install` first |
| `gcloud-e2e-test` | Run E2E tests on GKE | Used by CI/CD |
| `test-gen-api-docs` | Validate API documentation | Checks generated CRD docs |

### Cluster Management Targets

| Target | Description | Makefile |
|--------|-------------|----------|
| `minikube-test-cluster` | Create Minikube cluster | [build/Makefile]() |
| `kind-test-cluster` | Create Kind cluster | [build/Makefile]() |
| `gcloud-test-cluster` | Create GKE cluster via Terraform | [build/includes/google-cloud.mk:27-48]() |
| `gcloud-terraform-install` | Create GKE and install Agones | [build/includes/google-cloud.mk:157-193]() |
| `gcloud-auth-cluster` | Configure kubectl for GKE | [build/includes/google-cloud.mk:55-56]() |

**Sources:** [build/README.md:30-49](), [build/includes/google-cloud.mk:27-199]()

## Development Container Execution Model

When you run a `make` command, the following execution model is used:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Docker as Docker Engine
    participant Container as Build Container
    participant Host as Host Filesystem
    
    Dev->>Make: make build-images
    Make->>Make: Ensure build image exists<br/>(ensure-build-image)
    
    alt Build image missing
        Make->>Docker: docker build -f build/build-image/Dockerfile
        Docker->>Docker: Build agones-build:latest
    end
    
    Make->>Docker: docker run --rm -it<br/>-v $(pwd):/go/src/agones.dev/agones<br/>-v ~/.config/gcloud:/root/.config/gcloud<br/>agones-build:latest
    Docker->>Container: Start container
    
    Container->>Host: Mount source code at /go/src/agones.dev/agones
    Container->>Host: Mount gcloud config at /root/.config/gcloud
    
    Container->>Container: Execute build commands<br/>(go build, docker build, etc.)
    
    Container->>Host: Write build artifacts<br/>(binaries, images, generated code)
    
    Container-->>Docker: Exit (cleanup with --rm)
    Docker-->>Make: Return exit code
    Make-->>Dev: Display build results
```

**Key Mount Points:**

- **Source code**: `$(pwd)` → `/go/src/agones.dev/agones` - Bidirectional sync for generated code
- **gcloud config**: `~/.config/gcloud` → `/root/.config/gcloud` - Persists GCP authentication
- **kubeconfig**: `~/.kube` → `/root/.kube` - Persists Kubernetes cluster access
- **Docker socket**: `/var/run/docker.sock` → `/var/run/docker.sock` - Enables Docker-in-Docker for image builds

All commands run inside the container with a consistent environment, regardless of the host operating system.

**Sources:** [build/README.md:1-9]()

## Quick Start Example

Complete workflow to set up a development environment and test changes:

```bash
# 1. Clone the repository
git clone https://github.com/agones-dev/agones.git
cd agones

# 2. Build all images locally
make build-images

# 3. Set up a Minikube cluster (requires Docker and Minikube installed)
make minikube-test-cluster MINIKUBE_NODES=2

# 4. Push images to Minikube and install Agones
make minikube-push minikube-install

# 5. Verify installation
kubectl get pods -n agones-system

# 6. Create a simple game server
kubectl apply -f examples/simple-game-server/gameserver.yaml

# 7. Run unit tests
make test-go

# 8. Run E2E tests (takes 30-60 minutes)
make minikube-test-e2e ARGS='-run TestGameServerBasic'

# 9. Make code changes and rebuild specific component
# (example: modify controller code)
make build-controller-image minikube-push minikube-install

# 10. Clean up
kubectl delete gs --all
make minikube-delete-cluster
```

**Sources:** [build/README.md:30-49]()

## Next Steps

- **[Development Environment Setup](#3.1)** - Detailed instructions for setting up Minikube, Kind, or GKE clusters
- **[Build System](#3.2)** - Deep dive into Makefile structure, targets, and build orchestration
- **[Build Images and Containers](#3.3)** - Comprehensive documentation of all Dockerfiles and their purposes
- **[Infrastructure as Code](#3.4)** - Terraform module configuration and cluster provisioning details
- **[CI/CD and Testing](#4)** - Cloud Build pipeline configuration and testing strategies
- **[Release Process](#8)** - How to create and publish Agones releases

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/README.md
- build/includes/google-cloud.mk
- build/terraform/gke/module.tf
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/terraform/modules/eks/eks.tf
- install/terraform/modules/gke/cluster.tf
- install/terraform/modules/gke/variables.tf
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json

</details>



This page explains how to configure a local development environment for contributing to Agones. It covers the prerequisites, build environment setup, and local Kubernetes cluster configuration options. For detailed build workflows and testing procedures, see [Building and Testing Guide](#3.2). For production deployment configuration, see [Helm Installation](#5.1).

---

## Prerequisites

Agones development requires only two dependencies on your local machine:

| Dependency | Purpose | Notes |
|------------|---------|-------|
| **Docker** | Provides containerized build environment | All tooling runs inside Docker containers |
| **Make** | Build orchestration | Invokes Docker containers with appropriate mounts and arguments |

The Agones project uses a Docker-based build system defined in [build/build-image/Dockerfile]() to ensure consistent tooling across all developers. This eliminates the need to install Go, kubectl, helm, and other dependencies locally.

**Sources:** [build/README.md:1-8](), [build/Makefile:1-17]()

---

## Development Environment Architecture

The following diagram shows the relationship between your local workstation, the build container, and target Kubernetes clusters:

**Development Environment Component Interaction**

```mermaid
graph TB
    subgraph "Developer Workstation"
        SourceCode["Source Code<br/>agones/"]
        Makefile["build/Makefile"]
        KubeConfig["~/.kube/config"]
        GCloudConfig["~/.config/gcloud"]
        HelmConfig["~/.config/helm"]
    end
    
    subgraph "Build Container"
        BuildImage["agones-build:VERSION<br/>build/build-image/Dockerfile"]
        BuildTools["Build Tools<br/>go, kubectl, helm,<br/>gcloud, terraform"]
        MakeTargets["Make Targets<br/>test-go, build-images,<br/>minikube-test-cluster"]
    end
    
    subgraph "Kubernetes Clusters"
        Minikube["Minikube Cluster<br/>MINIKUBE_PROFILE=agones"]
        Kind["Kind Cluster<br/>KIND_PROFILE=agones"]
        GKE["GKE Cluster<br/>GCP_CLUSTER_NAME"]
    end
    
    Makefile -->|"docker run<br/>--rm $(common_mounts)"| BuildImage
    SourceCode -->|"-v $(agones_path):$(mount_path)"| BuildImage
    KubeConfig -->|"-v $(kubeconfig_path):/root/.kube"| BuildImage
    GCloudConfig -->|"-v .config/gcloud:/root/.config/gcloud"| BuildImage
    HelmConfig -->|"-v ~/.cache/helm:/root/.cache/helm"| BuildImage
    
    BuildImage --> BuildTools
    BuildTools --> MakeTargets
    
    MakeTargets -->|"minikube start"| Minikube
    MakeTargets -->|"kind create cluster"| Kind
    MakeTargets -->|"gcloud container clusters create"| GKE
    
    KubeConfig -.->|"kubectl config"| Minikube
    KubeConfig -.->|"kubectl config"| Kind
    KubeConfig -.->|"kubectl config"| GKE
    
    style BuildImage fill:#f9f9f9
    style Minikube fill:#f9f9f9
    style Kind fill:#f9f9f9
    style GKE fill:#f9f9f9
```

**Sources:** [build/Makefile:84-102](), [build/Makefile:148]()

---

## Build Environment Setup

### Build Image

The build image contains all necessary tooling for Agones development. It is automatically built and cached locally.

**Build Image Creation**

```mermaid
graph LR
    Dockerfile["build/build-image/Dockerfile"]
    BuildCmd["make ensure-build-image"]
    SHA["build_version = sha(Dockerfile)"]
    Tag["agones-build:VERSION"]
    LocalCache["Docker Local Cache"]
    
    Dockerfile --> SHA
    SHA --> Tag
    BuildCmd --> Tag
    Tag --> LocalCache
    
    BuildCmd -.->|"if not exists"| Dockerfile
```

The build image version is computed from the SHA of [build/build-image/Dockerfile]() to ensure it is rebuilt when dependencies change.

**Key Environment Variables in Build Container:**

| Variable | Default Value | Purpose |
|----------|--------------|---------|
| `mount_path` | `/go/src/agones.dev/agones` | Source code mount point in container |
| `KUBECONFIG` | `/root/.kube/$(kubeconfig_file)` | Kubernetes configuration path |
| `GO111MODULE` | `on` | Enable Go modules |
| `GOMOD` | `/go/pkg/mod` | Go module cache location |

**Sources:** [build/Makefile:109-110](), [build/Makefile:96-102](), [build/includes/build-image.mk]()

---

## Configuration Variables

Agones uses environment variables and Make variables for configuration. These can be set in your shell or passed directly to `make` commands.

**Core Configuration Variables**

```mermaid
graph TB
    subgraph "Cluster Selection"
        KUBECONFIG["KUBECONFIG<br/>~/.kube/config"]
        MINIKUBE_PROFILE["MINIKUBE_PROFILE<br/>agones"]
        KIND_PROFILE["KIND_PROFILE<br/>agones"]
        GCP_CLUSTER_NAME["GCP_CLUSTER_NAME<br/>test-cluster"]
    end
    
    subgraph "Build Configuration"
        VERSION["VERSION<br/>base_version-dev-git_hash"]
        REGISTRY["REGISTRY<br/>local"]
        GO_BUILD_TAGS["GO_BUILD_TAGS<br/>none"]
    end
    
    subgraph "Feature Configuration"
        ALPHA_FEATURE_GATES["ALPHA_FEATURE_GATES"]
        BETA_FEATURE_GATES["BETA_FEATURE_GATES"]
    end
    
    subgraph "Make Targets"
        Install["make install"]
        BuildImages["make build-images"]
        Test["make test-e2e"]
    end
    
    KUBECONFIG --> Install
    KUBECONFIG --> Test
    VERSION --> BuildImages
    REGISTRY --> Install
    ALPHA_FEATURE_GATES --> Install
    BETA_FEATURE_GATES --> Install
    
    style KUBECONFIG fill:#f9f9f9
    style VERSION fill:#f9f9f9
```

**Variable Reference:**

```makefile
# From build/Makefile
base_version = 1.57.0
VERSION ?= $(base_version)-dev-$(shell git rev-parse --short=7 HEAD)
KUBECONFIG ?= ~/.kube/config
MINIKUBE_PROFILE ?= agones
KIND_PROFILE ?= agones
GCP_CLUSTER_NAME ?= test-cluster
GCP_CLUSTER_ZONE ?= us-west1-c
REGISTRY ?= local
```

**Sources:** [build/Makefile:26-65](), [build/Makefile:71-76]()

---

## Local Cluster Setup Options

Agones supports three primary local development cluster options. Each has different characteristics suitable for different workflows.

### Cluster Comparison

| Feature | Minikube | Kind | GKE |
|---------|----------|------|-----|
| **Setup Time** | ~5 minutes | ~2 minutes | ~10 minutes |
| **Resource Usage** | Medium | Low | N/A (Cloud) |
| **Multi-node Support** | Yes (VM-based) | Yes (Container-based) | Yes (Real cluster) |
| **LoadBalancer Support** | Via `minikube tunnel` | Via MetalLB | Native |
| **Best For** | Full-featured local testing | Fast iteration, CI/CD | Production-like testing |
| **Make Target** | `minikube-test-cluster` | `kind-test-cluster` | `gcloud-test-cluster` |

**Sources:** [build/includes/minikube.mk](), [build/includes/kind.mk](), [build/includes/google-cloud.mk]()

---

## Minikube Setup

Minikube provides a full-featured local Kubernetes cluster running in a VM.

**Minikube Cluster Creation Workflow**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Minikube as minikube CLI
    participant Docker as Docker
    participant Kubectl as kubectl
    
    Dev->>Make: make minikube-test-cluster
    Make->>Make: Check MINIKUBE_PROFILE=agones
    Make->>Minikube: minikube start --profile=agones
    Note over Minikube: Creates VM with Kubernetes
    Minikube->>Minikube: Configure driver (docker/kvm2/virtualbox)
    Minikube->>Kubectl: Update ~/.kube/config context
    Minikube-->>Make: Cluster ready
    
    Make->>Minikube: minikube profile agones
    Make->>Docker: eval $(minikube docker-env)
    Note over Docker: Configures Docker to use Minikube's daemon
    
    Make-->>Dev: Cluster ready, Docker configured
```

### Basic Minikube Setup

```bash
# Create a 2-node Minikube cluster
make minikube-test-cluster MINIKUBE_NODES=2

# Verify cluster
kubectl get nodes
```

**Key Minikube Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `MINIKUBE_PROFILE` | `agones` | Minikube profile name |
| `MINIKUBE_DRIVER` | `docker` | VM/container driver |
| `MINIKUBE_NODES` | `1` | Number of cluster nodes |
| `MINIKUBE_CPU` | `2` | CPUs per node |
| `MINIKUBE_MEMORY` | `8192` | Memory (MB) per node |

### Minikube with Agones Installation

```bash
# Create cluster, build images, and install Agones
make minikube-test-cluster
make build-images
make minikube-push      # Push images to Minikube's Docker daemon
make minikube-install   # Install Agones via Helm

# Verify installation
kubectl get pods -n agones-system
```

**Image Push Mechanism:**

The `minikube-push` target uses Minikube's internal Docker daemon instead of pushing to a registry:

```bash
# Configures Docker to use Minikube's daemon
eval $(minikube docker-env -p agones)

# Images are built directly in Minikube's daemon
docker images | grep agones
```

**Sources:** [build/includes/minikube.mk](), [build/Makefile:44-45]()

---

## Kind Setup

Kind (Kubernetes in Docker) creates clusters using Docker containers as nodes, providing faster startup and lower resource usage than Minikube.

**Kind Cluster Architecture**

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "Kind Cluster KIND_PROFILE=agones"
            ControlPlane["agones-control-plane<br/>(Container)"]
            Worker1["agones-worker<br/>(Container)"]
            Worker2["agones-worker2<br/>(Container)"]
        end
        
        Registry["kind-registry<br/>(Container)<br/>localhost:5001"]
        MetalLB["MetalLB<br/>(DaemonSet)"]
    end
    
    subgraph "Developer Workstation"
        Docker["Docker CLI"]
        Kubectl["kubectl"]
    end
    
    Docker -->|"kind create cluster"| ControlPlane
    ControlPlane --> Worker1
    ControlPlane --> Worker2
    
    Docker -->|"docker push localhost:5001"| Registry
    Registry -->|"pulls images"| ControlPlane
    Registry -->|"pulls images"| Worker1
    Registry -->|"pulls images"| Worker2
    
    MetalLB -.->|"provides LoadBalancer IPs"| ControlPlane
    
    Kubectl -->|"via kubeconfig"| ControlPlane
    
    style ControlPlane fill:#f9f9f9
    style Registry fill:#f9f9f9
```

### Basic Kind Setup

```bash
# Create Kind cluster
make kind-test-cluster

# Verify cluster
kubectl get nodes
```

### Kind with Local Registry

Kind clusters created by Agones automatically include a local Docker registry:

```bash
# Create cluster with registry
make kind-test-cluster

# Verify registry
docker ps | grep kind-registry
# Output: kind-registry ... 0.0.0.0:5001->5000/tcp

# Build and push to local registry
make build-images REGISTRY=localhost:5001
make kind-push
make kind-install
```

**Registry Configuration:**

The local registry runs as a Docker container and is connected to the Kind network:

```bash
# From kind-test-cluster target
docker run -d --restart=always \
  --name kind-registry \
  -p 5001:5000 \
  registry:2
```

**Kind Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `KIND_PROFILE` | `agones` | Kind cluster name |
| `KIND_CONTAINER_NAME` | `$(KIND_PROFILE)-control-plane` | Control plane container name |

**Sources:** [build/includes/kind.mk](), [build/Makefile:64-66]()

---

## GKE Setup

Google Kubernetes Engine (GKE) provides production-like clusters for testing. Agones supports both manual `gcloud` commands and Terraform-based provisioning.

**GKE Cluster Provisioning Methods**

```mermaid
graph TB
    subgraph "Method 1: Make + gcloud"
        MakeGCloud["make gcloud-test-cluster"]
        GCloudCLI["gcloud container clusters create"]
        DirectCluster["GKE Cluster<br/>test-cluster"]
    end
    
    subgraph "Method 2: Terraform"
        MakeTerraform["make gcloud-terraform-cluster"]
        TerraformModule["install/terraform/modules/gke"]
        TerraformState["Terraform State"]
        TerraformCluster["GKE Cluster<br/>agones-tf-cluster"]
    end
    
    MakeGCloud --> GCloudCLI
    GCloudCLI --> DirectCluster
    
    MakeTerraform --> TerraformModule
    TerraformModule --> TerraformState
    TerraformModule --> TerraformCluster
    
    DirectCluster -.->|"requires manual cleanup"| GCloudCLI
    TerraformCluster -.->|"terraform destroy"| TerraformModule
    
    style DirectCluster fill:#f9f9f9
    style TerraformCluster fill:#f9f9f9
```

### GKE Prerequisites

```bash
# Initialize gcloud configuration
make gcloud-init

# Authenticate Docker for Google Artifact Registry
make gcloud-auth-docker
```

### Basic GKE Setup (gcloud)

```bash
# Create a 4-node GKE cluster
make gcloud-test-cluster \
  GCP_CLUSTER_NAME=my-test-cluster \
  GCP_CLUSTER_ZONE=us-west1-c

# Authenticate kubectl
make gcloud-auth-cluster GCP_CLUSTER_NAME=my-test-cluster
```

### GKE Setup (Terraform)

Terraform provides reproducible infrastructure with state management:

```bash
# Create cluster with Terraform
make gcloud-terraform-cluster \
  GCP_PROJECT=my-project-id \
  GCP_TF_CLUSTER_NAME=agones-dev \
  GCP_CLUSTER_LOCATION=us-west1-c

# Cleanup
make gcloud-terraform-destroy-cluster
```

**GKE Cluster Node Pools:**

GKE clusters created by Agones include three node pools:

| Node Pool | Purpose | Taint | Default Size |
|-----------|---------|-------|--------------|
| `default` | Game servers | None | 4 nodes |
| `agones-system` | Agones control plane | `agones.dev/agones-system=true:NoExecute` | 1 node |
| `agones-metrics` | Metrics collection (optional) | `agones.dev/agones-metrics=true:NoExecute` | 1 node |

**Terraform Module Configuration:**

```hcl
# From install/terraform/modules/gke/cluster.tf
resource "google_container_node_pool" "default" {
  name       = "default"
  cluster    = google_container_cluster.primary.id
  node_count = local.initialNodeCount
  
  node_config {
    machine_type = local.machineType
    tags = ["game-server"]
  }
}

resource "google_container_node_pool" "agones-system" {
  name       = "agones-system"
  cluster    = google_container_cluster.primary.id
  node_count = 1
  
  node_config {
    labels = {
      "agones.dev/agones-system" = "true"
    }
    taint {
      key    = "agones.dev/agones-system"
      value  = "true"
      effect = "NO_EXECUTE"
    }
  }
}
```

**GKE Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `GCP_CLUSTER_NAME` | `test-cluster` | Cluster name |
| `GCP_CLUSTER_ZONE` | `us-west1-c` | GCP zone |
| `GCP_CLUSTER_LOCATION` | `$(GCP_CLUSTER_ZONE)` | Cluster location |
| `GCP_PROJECT` | Auto-detected | GCP project ID |
| `GCP_CLUSTER_NODEPOOL_MACHINETYPE` | `e2-standard-4` | Machine type |
| `GCP_CLUSTER_NODEPOOL_INITIALNODECOUNT` | `4` | Initial node count |

**Sources:** [build/includes/google-cloud.mk:23-48](), [install/terraform/modules/gke/cluster.tf:75-208](), [build/terraform/gke/module.tf:1-178]()

---

## Kubeconfig Management

All cluster setup targets automatically configure `kubectl` to use the created cluster by updating your kubeconfig file.

**Kubeconfig Context Flow**

```mermaid
graph LR
    subgraph "Cluster Creation"
        MinikubeStart["minikube start --profile=agones"]
        KindCreate["kind create cluster --name=agones"]
        GCloudCreate["gcloud container clusters get-credentials"]
    end
    
    subgraph "Kubeconfig File ~/.kube/config"
        Contexts["contexts:<br/>- agones (minikube)<br/>- kind-agones<br/>- gke_project_zone_cluster"]
        CurrentContext["current-context: agones"]
    end
    
    subgraph "kubectl Commands"
        KubectlGet["kubectl get nodes"]
        KubectlApply["kubectl apply -f"]
    end
    
    MinikubeStart -->|"updates"| Contexts
    KindCreate -->|"updates"| Contexts
    GCloudCreate -->|"updates"| Contexts
    
    Contexts --> CurrentContext
    CurrentContext --> KubectlGet
    CurrentContext --> KubectlApply
    
    style Contexts fill:#f9f9f9
```

### Verifying Cluster Access

```bash
# Show current context
kubectl config current-context

# List all contexts
kubectl config get-contexts

# Switch context manually
kubectl config use-context agones        # Minikube
kubectl config use-context kind-agones   # Kind
kubectl config use-context gke_...       # GKE
```

### Custom Kubeconfig Location

```bash
# Use custom kubeconfig
export KUBECONFIG=~/.kube/agones-config
make minikube-test-cluster

# Or pass inline
make minikube-test-cluster KUBECONFIG=~/.kube/agones-config
```

**Sources:** [build/Makefile:37-38](), [build/Makefile:89-90]()

---

## Verification Steps

After setting up your development environment, verify it is working correctly:

### 1. Verify Build Environment

```bash
# Test that build container works
make test-go

# Expected output: All tests pass
```

### 2. Verify Cluster Access

```bash
# Check nodes
kubectl get nodes

# Should show your cluster nodes (1+ nodes)
```

### 3. Verify Image Building

```bash
# Build all images
make build-images

# Check images exist
docker images | grep agones

# Should show:
# - agones-controller
# - agones-sdk
# - agones-allocator
# - agones-ping
# - agones-extensions
```

### 4. Verify Agones Installation

```bash
# Install Agones (use appropriate target for your cluster type)
make minikube-install    # For Minikube
# OR
make kind-install        # For Kind
# OR
make install             # For GKE

# Verify pods are running
kubectl get pods -n agones-system

# Should show all Agones components in Running state:
# - agones-controller
# - agones-allocator
# - agones-extensions
# - agones-ping
```

**Sources:** [build/Makefile:312-317](), [build/Makefile:438-473]()

---

## Environment Variables Reference

Complete reference of environment variables that affect cluster setup:

### Docker and Build

```bash
DOCKER_RUN_ARGS=""           # Additional args for docker run
LOCAL_GO=1                   # Use local Go instead of build container
NO_RACE_DETECTOR=1          # Disable race detector in tests
```

### Cluster Selection

```bash
KUBECONFIG=~/.kube/config   # Path to kubeconfig
MINIKUBE_PROFILE=agones     # Minikube profile name
KIND_PROFILE=agones         # Kind cluster name
GCP_CLUSTER_NAME=test-cluster  # GKE cluster name
```

### Build Configuration

```bash
VERSION=1.57.0-dev          # Agones version tag
REGISTRY=local              # Image registry
GO_BUILD_TAGS=none          # Go build tags
```

### Feature Gates

```bash
ALPHA_FEATURE_GATES="PlayerAllocationFilter=true&PlayerTracking=true&..."
BETA_FEATURE_GATES="CountsAndLists=true&PortPolicyNone=true&..."
```

**Sources:** [build/Makefile:26-76](), [build/Makefile:145-148]()

---

## Troubleshooting Common Issues

### Build Image Not Found

```bash
# Force rebuild of build image
docker rmi agones-build:$(git rev-parse --short=7 HEAD)
make ensure-build-image
```

### Minikube Won't Start

```bash
# Delete and recreate
minikube delete -p agones
make minikube-test-cluster

# Check driver compatibility
minikube start --driver=help
```

### Kind Registry Connection Issues

```bash
# Verify registry is running
docker ps | grep kind-registry

# Reconnect registry to Kind network
docker network connect kind kind-registry
```

### GKE Authentication Errors

```bash
# Re-authenticate
make gcloud-init
make gcloud-auth-cluster
```

### Image Push Failures

```bash
# For Minikube: ensure Docker env is set
eval $(minikube docker-env -p agones)

# For Kind: verify registry connectivity
curl http://localhost:5001/v2/_catalog

# For GKE: re-authenticate Docker
make gcloud-auth-docker
```

---

## Next Steps

Once your development environment is configured:

1. **Build and Test Locally** - See [Building and Testing Guide](#3.2) for build workflows
2. **Run End-to-End Tests** - Execute `make minikube-test-e2e` or `make kind-test-e2e`
3. **Develop Controllers** - Modify code in [pkg/gameservers/](), [pkg/fleets/](), etc.
4. **Build SDKs** - See [SDK Build and Generation](#7.2) for SDK development
5. **Deploy Custom Builds** - Use `make install` to deploy your changes

For advanced development patterns including remote debugging, see [Development Workflow](#3.2).

**Sources:** [build/README.md:30-51]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/build-image/Dockerfile
- build/build-sdk-images/go/Dockerfile
- build/build-sdk-images/node/Dockerfile
- build/build-sdk-images/restapi/Dockerfile
- build/e2e-image/Dockerfile
- examples/autoscaler-webhook/Dockerfile
- examples/crd-client/Dockerfile
- examples/simple-game-server/Dockerfile
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json

</details>



## Purpose and Scope

This document describes Agones' Makefile-based build system, which orchestrates compilation of Go binaries, creation of Docker images for all control plane components, generation of SDK packages across multiple languages, and production of deployment artifacts (Helm charts and install.yaml). The build system supports multi-architecture builds (amd64, arm64, Windows) and manages version synchronization across all artifacts.

For information about the CI/CD pipeline that automates these build processes, see [Cloud Build Pipeline](#4.1). For SDK-specific build details, see [SDK Build and Generation](#7.2). For the release workflow that uses these build targets, see [Release Workflow](#8.1).

---

## Build Orchestration Overview

The Agones build system is centered on [build/Makefile](), which serves as the primary orchestration mechanism. It uses Docker containers to provide consistent build environments across development machines and CI/CD pipelines, ensuring reproducible builds regardless of the host operating system.

### Build System Architecture

```mermaid
graph TB
    subgraph "Developer / CI Entry Points"
        DevMachine["Developer Workstation<br/>make build"]
        CloudBuildCI["Cloud Build<br/>cloudbuild.yaml"]
    end
    
    subgraph "build/Makefile - Main Orchestration"
        MainMakefile["build/Makefile<br/>Primary build targets"]
        IncludedMakefiles["Included Makefiles"]
        
        ReleaseMk["includes/release.mk<br/>Release targets"]
        SDKMk["includes/sdk.mk<br/>SDK build targets"]
        ExamplesMk["includes/examples.mk<br/>Example images"]
        BuildImageMk["includes/build-image.mk<br/>Build env management"]
        
        MainMakefile --> IncludedMakefiles
        IncludedMakefiles --> ReleaseMk
        IncludedMakefiles --> SDKMk
        IncludedMakefiles --> ExamplesMk
        IncludedMakefiles --> BuildImageMk
    end
    
    subgraph "Build Environment Containers"
        BuildImage["agones-build:SHA<br/>build/build-image/Dockerfile<br/>Go, kubectl, helm, hugo"]
        SDKBaseImage["agones-build-sdk-base<br/>Protobuf compiler"]
        NodeSDKImage["agones-build-sdk-node<br/>Node.js, npm, grpc-tools"]
        CSharpSDKImage["agones-build-sdk-csharp<br/>.NET SDK, NuGet"]
        RustSDKImage["agones-build-sdk-rust<br/>Cargo, rustc"]
        
        SDKBaseImage --> NodeSDKImage
        SDKBaseImage --> CSharpSDKImage
        SDKBaseImage --> RustSDKImage
    end
    
    subgraph "Build Outputs"
        GoBinaries["Go Binaries<br/>controller, allocator, extensions,<br/>ping, sdk-server, processor"]
        DockerImages["Docker Images<br/>agones-controller:VERSION<br/>agones-sdk:VERSION<br/>etc."]
        SDKPackages["SDK Packages<br/>npm: @google-cloud/agones-sdk<br/>NuGet: AgonesSDK<br/>crates.io: agones<br/>Unity: com.googleforgames.agones"]
        HelmChart["Helm Chart<br/>install/helm/bin/agones-VERSION.tgz"]
        InstallYAML["install.yaml<br/>install/yaml/install.yaml"]
    end
    
    DevMachine --> MainMakefile
    CloudBuildCI --> MainMakefile
    
    MainMakefile --> BuildImage
    MainMakefile --> SDKBaseImage
    
    BuildImage --> GoBinaries
    BuildImage --> DockerImages
    BuildImage --> HelmChart
    BuildImage --> InstallYAML
    
    NodeSDKImage --> SDKPackages
    CSharpSDKImage --> SDKPackages
    RustSDKImage --> SDKPackages
    
    style MainMakefile fill:#e1f5ff
    style BuildImage fill:#e8f5e9
    style GoBinaries fill:#fff4e1
```

**Sources:**
- [build/Makefile:1-1769]()
- [build/includes/release.mk]()
- [build/includes/sdk.mk]()
- [build/build-image/Dockerfile:1-144]()

---

## Build Environment Container

All builds execute inside the `agones-build` Docker container to ensure consistent tooling versions and dependencies. This container is rebuilt when its Dockerfile changes, with the SHA of the Dockerfile used as the image tag for cache invalidation.

### Build Image Components

The build image ([build/build-image/Dockerfile]()) contains:

| Tool | Version | Purpose |
|------|---------|---------|
| Go | 1.25.0 | Compile Go binaries |
| kubectl | 1.33.5 | Kubernetes interactions |
| Helm | 3.18.4 | Package Helm charts |
| Hugo | 0.152.2 | Build documentation site |
| Node.js | 24.x | Website tooling |
| golangci-lint | v1.64.8 | Go code linting |
| Terraform | 1.5.4 | Infrastructure as code |
| gotestsum | latest | Test runner |
| extism | v1.6.2 | WebAssembly autoscaler support |

**Sources:**
- [build/build-image/Dockerfile:29-35]() (Go installation)
- [build/build-image/Dockerfile:54-75]() (kubectl, Helm)
- [build/build-image/Dockerfile:99-104]() (Hugo)
- [build/build-image/Dockerfile:113-117]() (Node.js)
- [build/build-image/Dockerfile:77-78]() (golangci-lint)

### Build Image Management

```mermaid
graph LR
    subgraph "Build Image Creation"
        DockerfileSHA["SHA of<br/>build/build-image/Dockerfile"]
        BuildTarget["make ensure-build-image"]
        CheckCache["Docker image exists?<br/>agones-build:SHA"]
        BuildNewImage["docker build<br/>build/build-image/"]
        UseExisting["Use cached image"]
    end
    
    subgraph "Build Execution"
        DOCKER_RUN["DOCKER_RUN variable<br/>docker run agones-build:SHA"]
        CommonMounts["common_mounts<br/>- .config/gcloud<br/>- .kube<br/>- agones source<br/>- .gomod cache<br/>- .gocache"]
        BuildCommands["Build commands execute<br/>inside container"]
    end
    
    DockerfileSHA --> BuildTarget
    BuildTarget --> CheckCache
    CheckCache -->|No| BuildNewImage
    CheckCache -->|Yes| UseExisting
    BuildNewImage --> DOCKER_RUN
    UseExisting --> DOCKER_RUN
    
    DOCKER_RUN --> CommonMounts
    CommonMounts --> BuildCommands
    
    style BuildTarget fill:#e1f5ff
    style DOCKER_RUN fill:#e8f5e9
```

**Sources:**
- [build/Makefile:109-110]() (build_version and build_tag)
- [build/Makefile:148]() (DOCKER_RUN definition)
- [build/Makefile:97-102]() (common_mounts)
- [build/includes/build-image.mk]()

---

## Component Image Building

Agones builds Docker images for six primary components: controller, extensions, SDK server, ping, allocator, and processor. Each component follows a two-step process: compile the Go binary, then create a minimal Docker image.

### Binary Compilation Flow

```mermaid
graph TB
    subgraph "Multi-Architecture Binary Targets"
        BuildBinary["build-COMPONENT-binary"]
        BuildAMD64["build-COMPONENT-binary-linux-amd64<br/>GO_BUILD_LINUX_AMD64"]
        BuildARM64["build-COMPONENT-binary-linux-arm64<br/>GO_BUILD_LINUX_ARM64"]
        
        BuildBinary --> BuildAMD64
        BuildBinary --> BuildARM64
    end
    
    subgraph "Go Build Commands"
        GO_BUILD_AMD64["docker run agones-build:SHA<br/>CGO_ENABLED=0<br/>GOOS=linux GOARCH=amd64<br/>go build -mod=vendor"]
        GO_BUILD_ARM64["docker run agones-build:SHA<br/>CGO_ENABLED=0<br/>GOOS=linux GOARCH=arm64<br/>go build -mod=vendor"]
        
        BuildAMD64 --> GO_BUILD_AMD64
        BuildARM64 --> GO_BUILD_ARM64
    end
    
    subgraph "Build Flags"
        GoVersionFlags["go_version_flags<br/>-ldflags -X agones.dev/agones/pkg.Version=VERSION"]
        GoRebuildFlags["go_rebuild_flags<br/>-a (full rebuild if FULL_BUILD)"]
        GoBuildTags["GO_BUILD_TAGS<br/>none (default)"]
        
        GO_BUILD_AMD64 --> GoVersionFlags
        GO_BUILD_AMD64 --> GoRebuildFlags
        GO_BUILD_AMD64 --> GoBuildTags
    end
    
    subgraph "Output Binaries"
        ControllerBin["cmd/controller/bin/<br/>controller.linux.amd64<br/>controller.linux.arm64"]
        ExtensionsBin["cmd/extensions/bin/<br/>extensions.linux.amd64<br/>extensions.linux.arm64"]
        SDKServerBin["cmd/sdk-server/bin/<br/>sdk-server.linux.amd64<br/>sdk-server.linux.arm64<br/>sdk-server.windows.amd64.exe<br/>sdk-server.darwin.amd64<br/>sdk-server.darwin.arm64"]
        
        GO_BUILD_AMD64 --> ControllerBin
        GO_BUILD_AMD64 --> ExtensionsBin
        GO_BUILD_AMD64 --> SDKServerBin
    end
    
    style BuildBinary fill:#e1f5ff
    style GO_BUILD_AMD64 fill:#e8f5e9
```

**Sources:**
- [build/Makefile:488-501]() (controller binary builds)
- [build/Makefile:508-521]() (extensions binary builds)
- [build/Makefile:582-606]() (SDK server binary builds)
- [build/Makefile:172-176]() (GO_BUILD commands)
- [build/Makefile:147]() (go_version_flags)

### Docker Image Creation

After binaries are compiled, minimal Docker images are created using the compiled binaries. The system supports both amd64 and arm64 architectures, with Windows support for the SDK server.

```mermaid
graph TB
    subgraph "Image Build Prerequisites"
        Binary["Compiled Binary<br/>e.g., controller.linux.amd64"]
        Licenses["build-licenses<br/>extract-licenses.sh"]
        SrcDist["build-required-src-dist<br/>build-required-src-dist.sh"]
    end
    
    subgraph "Architecture-Specific Builds"
        BuildAMD64Image["build-COMPONENT-image-amd64<br/>docker build cmd/COMPONENT/"]
        BuildARM64Image["build-COMPONENT-image-arm64<br/>docker buildx build<br/>--platform linux/arm64<br/>--builder arm64-builder"]
        BuildWindowsImage["build-agones-sdk-image-windows-ltsc2019<br/>docker buildx build<br/>--platform windows/amd64<br/>--builder windows-builder"]
    end
    
    subgraph "Image Tags"
        AMD64Tag["REGISTRY/agones-COMPONENT:VERSION-amd64"]
        ARM64Tag["REGISTRY/agones-COMPONENT:VERSION-arm64"]
        WindowsTag["REGISTRY/agones-sdk:VERSION-windows_amd64-ltsc2019"]
    end
    
    subgraph "Multi-Architecture Manifest"
        PushImages["push-COMPONENT-image"]
        CreateManifest["docker buildx imagetools create<br/>--tag REGISTRY/agones-COMPONENT:VERSION"]
        ManifestList["Multi-arch manifest<br/>includes amd64, arm64, windows"]
    end
    
    Binary --> BuildAMD64Image
    Binary --> BuildARM64Image
    Binary --> BuildWindowsImage
    Licenses --> BuildAMD64Image
    SrcDist --> BuildAMD64Image
    
    BuildAMD64Image --> AMD64Tag
    BuildARM64Image --> ARM64Tag
    BuildWindowsImage --> WindowsTag
    
    AMD64Tag --> PushImages
    ARM64Tag --> PushImages
    WindowsTag --> PushImages
    
    PushImages --> CreateManifest
    CreateManifest --> ManifestList
    
    style BuildAMD64Image fill:#e1f5ff
    style CreateManifest fill:#e8f5e9
```

**Sources:**
- [build/Makefile:558-562]() (controller image build)
- [build/Makefile:621-625]() (extensions image build)
- [build/Makefile:654-665]() (SDK server image builds including Windows)
- [build/Makefile:710-714]() (ping image build)
- [build/Makefile:758-762]() (allocator image build)
- [build/Makefile:793-797]() (processor image build)
- [build/Makefile:574]() (multi-arch manifest creation)

---

## SDK Compilation

Agones provides SDKs in multiple languages, each requiring language-specific build tooling and packaging. The build system uses dedicated Docker images for each SDK to isolate dependencies.

### SDK Build Image Hierarchy

```mermaid
graph TB
    subgraph "Base SDK Image"
        BaseImage["agones-build-sdk-base<br/>build/build-sdk-images/sdk-base/Dockerfile<br/>- Protobuf compiler<br/>- protoc 3.19.4"]
    end
    
    subgraph "Language-Specific Images"
        GoSDKImage["agones-build-sdk-go<br/>build/build-sdk-images/go/Dockerfile<br/>- Go 1.25.0<br/>- protoc-gen-go<br/>- protoc-gen-go-grpc"]
        NodeSDKImage["agones-build-sdk-node<br/>build/build-sdk-images/node/Dockerfile<br/>- Node.js 20.x<br/>- grpc-tools 1.11.3"]
        CSharpSDKImage["agones-build-sdk-csharp<br/>build/build-sdk-images/csharp/Dockerfile<br/>- .NET SDK 8.0<br/>- Grpc.Tools"]
        RustSDKImage["agones-build-sdk-rust<br/>build/build-sdk-images/rust/Dockerfile<br/>- Rust toolchain<br/>- tonic-build"]
        CPPSDKImage["agones-build-sdk-cpp<br/>build/build-sdk-images/cpp/Dockerfile<br/>- g++<br/>- grpc C++"]
        RestAPIImage["agones-build-sdk-restapi<br/>build/build-sdk-images/restapi/Dockerfile<br/>- Go 1.25.0<br/>- OpenAPI generator"]
    end
    
    BaseImage --> GoSDKImage
    BaseImage --> NodeSDKImage
    BaseImage --> CSharpSDKImage
    BaseImage --> RustSDKImage
    BaseImage --> CPPSDKImage
    BaseImage --> RestAPIImage
    
    style BaseImage fill:#e1f5ff
    style NodeSDKImage fill:#e8f5e9
```

**Sources:**
- [build/build-sdk-images/go/Dockerfile:1-40]()
- [build/build-sdk-images/node/Dockerfile:1-40]()
- [build/build-sdk-images/restapi/Dockerfile:1-38]()

### SDK Generation Process

Each SDK is generated from Protocol Buffer definitions and then compiled/packaged according to the language's conventions.

```mermaid
graph TB
    subgraph "Proto Definitions"
        SDKProto["proto/sdk/sdk.proto<br/>Core SDK API"]
        AlphaProto["proto/sdk/alpha/alpha.proto<br/>Alpha features"]
        BetaProto["proto/sdk/beta/beta.proto<br/>Beta features"]
    end
    
    subgraph "Code Generation"
        GenGoSDK["gen-go-sdk<br/>protoc --go_out --go-grpc_out<br/>generates sdks/go/"]
        GenNodeSDK["gen-nodejs-sdk<br/>grpc_tools_node_protoc<br/>generates sdks/nodejs/src/"]
        GenCSharpSDK["gen-csharp-sdk<br/>dotnet build with Grpc.Tools<br/>generates sdks/csharp/sdk/generated/"]
        GenRustSDK["gen-rust-sdk<br/>tonic-build in build.rs<br/>generates at compile time"]
    end
    
    subgraph "SDK Packaging"
        BuildNodeSDK["build-sdk-nodejs<br/>npm pack<br/>creates @google-cloud/agones-sdk-VERSION.tgz"]
        BuildCSharpSDK["build-sdk-csharp<br/>dotnet pack<br/>creates AgonesSDK.VERSION.nupkg"]
        BuildRustSDK["build-sdk-rust<br/>cargo build<br/>creates crate for crates.io"]
        BuildUnitySDK["build-sdk-unity<br/>copy C# generated code<br/>creates Unity package"]
    end
    
    SDKProto --> GenGoSDK
    SDKProto --> GenNodeSDK
    SDKProto --> GenCSharpSDK
    SDKProto --> GenRustSDK
    AlphaProto --> GenGoSDK
    AlphaProto --> GenNodeSDK
    BetaProto --> GenGoSDK
    BetaProto --> GenNodeSDK
    
    GenNodeSDK --> BuildNodeSDK
    GenCSharpSDK --> BuildCSharpSDK
    GenRustSDK --> BuildRustSDK
    GenCSharpSDK --> BuildUnitySDK
    
    style GenGoSDK fill:#e1f5ff
    style BuildNodeSDK fill:#e8f5e9
```

**Sources:**
- [build/includes/sdk.mk]() (SDK build targets)
- [sdks/nodejs/package.json:1-31]()
- [sdks/csharp/sdk/csharp-sdk.csproj:1-37]()
- [sdks/rust/Cargo.toml:1-46]()
- [sdks/unity/package.json:1-12]()

---

## Version Management

All Agones artifacts (binaries, Docker images, SDK packages, Helm charts) must maintain synchronized versions. The build system enforces this through a single source of truth.

### Version Synchronization Mechanism

```mermaid
graph TB
    subgraph "Version Source of Truth"
        BaseVersion["build/Makefile:27<br/>base_version = 1.57.0"]
        VersionVar["VERSION variable<br/>base_version-dev-GIT_SHA<br/>or release version"]
    end
    
    subgraph "Makefile Usage"
        GoVersionFlag["go_version_flags<br/>-ldflags -X agones.dev/agones/pkg.Version=VERSION"]
        ImageTags["Docker image tags<br/>controller_tag = REGISTRY/agones-controller:VERSION<br/>sidecar_tag = REGISTRY/agones-sdk:VERSION"]
        HelmVersion["build-chart<br/>--version RELEASE_VERSION"]
    end
    
    subgraph "SDK Package Versions"
        NodePackage["sdks/nodejs/package.json:29<br/>version: 1.57.0-dev"]
        CSharpCSProj["sdks/csharp/sdk/csharp-sdk.csproj:16<br/>Version: 1.57.0-dev"]
        CSharpNuspec["sdks/csharp/sdk/AgonesSDK.nuspec:5<br/>version: 1.57.0-dev"]
        RustCargo["sdks/rust/Cargo.toml:17<br/>version = 1.57.0-dev"]
        UnityPackage["sdks/unity/package.json:3<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Deployment Manifests"
        HelmChart["install/helm/agones/Chart.yaml:18-19<br/>appVersion: 1.57.0-dev<br/>version: 1.57.0-dev"]
        HelmValues["install/helm/agones/values.yaml:324<br/>tag: 1.57.0-dev"]
        InstallYAML["install/yaml/install.yaml<br/>Generated from Helm with version"]
    end
    
    BaseVersion --> VersionVar
    VersionVar --> GoVersionFlag
    VersionVar --> ImageTags
    VersionVar --> HelmVersion
    
    BaseVersion --> NodePackage
    BaseVersion --> CSharpCSProj
    BaseVersion --> CSharpNuspec
    BaseVersion --> RustCargo
    BaseVersion --> UnityPackage
    
    HelmVersion --> HelmChart
    HelmChart --> HelmValues
    HelmValues --> InstallYAML
    
    style BaseVersion fill:#e1f5ff
    style VersionVar fill:#e8f5e9
```

**Sources:**
- [build/Makefile:27]() (base_version)
- [build/Makefile:35]() (VERSION calculation)
- [build/Makefile:147]() (go_version_flags)
- [build/Makefile:111-116]() (image tag definitions)
- [sdks/nodejs/package.json:29]()
- [sdks/csharp/sdk/csharp-sdk.csproj:16]()
- [sdks/rust/Cargo.toml:17]()
- [install/helm/agones/Chart.yaml:18-19]()

---

## Multi-Architecture Support

Agones supports multiple CPU architectures (amd64, arm64) and operating systems (Linux, Windows) to enable deployment across diverse Kubernetes clusters.

### Architecture Build Configuration

```mermaid
graph TB
    subgraph "Build Control Flags"
        WithWindows["WITH_WINDOWS=1<br/>build/Makefile:79"]
        WithARM64["WITH_ARM64=1<br/>build/Makefile:81"]
    end
    
    subgraph "Docker Buildx Builders"
        ARM64Builder["BUILDX_ARM64_BUILDER<br/>arm64-builder<br/>create-arm64-builder target"]
        WindowsBuilder["BUILDX_WINDOWS_BUILDER<br/>windows-builder<br/>ensure-windows-buildx target"]
    end
    
    subgraph "Platform-Specific Commands"
        BuildAMD64["docker build<br/>Standard Docker build<br/>Platform: linux/amd64"]
        BuildARM64["docker buildx build<br/>--platform linux/arm64<br/>--builder arm64-builder<br/>Cross-compilation for ARM64"]
        BuildWindows["docker buildx build<br/>--platform windows/amd64<br/>--builder windows-builder<br/>Windows Server Core base"]
    end
    
    subgraph "Architecture-Tagged Images"
        AMD64Images["agones-controller:VERSION-amd64<br/>agones-sdk:VERSION-linux-amd64"]
        ARM64Images["agones-controller:VERSION-arm64<br/>agones-sdk:VERSION-linux-arm64"]
        WindowsImages["agones-sdk:VERSION-windows_amd64-ltsc2019<br/>agones-sdk:VERSION-windows_amd64-ltsc2022"]
    end
    
    subgraph "Multi-Arch Manifest"
        ManifestCreation["docker buildx imagetools create<br/>--tag agones-COMPONENT:VERSION<br/>push_COMPONENT_manifest list"]
        FinalImage["agones-COMPONENT:VERSION<br/>Auto-selects correct arch"]
    end
    
    WithARM64 --> ARM64Builder
    WithWindows --> WindowsBuilder
    
    ARM64Builder --> BuildARM64
    WindowsBuilder --> BuildWindows
    
    BuildAMD64 --> AMD64Images
    BuildARM64 --> ARM64Images
    BuildWindows --> WindowsImages
    
    AMD64Images --> ManifestCreation
    ARM64Images --> ManifestCreation
    WindowsImages --> ManifestCreation
    
    ManifestCreation --> FinalImage
    
    style WithARM64 fill:#e1f5ff
    style ManifestCreation fill:#e8f5e9
```

**Sources:**
- [build/Makefile:79-81]() (WITH_WINDOWS, WITH_ARM64 flags)
- [build/Makefile:47-48]() (BUILDX builder names)
- [build/Makefile:549-550]() (create-arm64-builder)
- [build/Makefile:612-613]() (ensure-windows-buildx)
- [build/Makefile:275-285]() (push_manifest list construction)
- [build/Makefile:574]() (imagetools create example)

### Windows SDK Server Support

The SDK server is the only component that supports Windows containers, as game servers may run on Windows nodes. Multiple Windows Server versions are supported.

| Windows Version | Image Tag | Base Image |
|----------------|-----------|------------|
| LTSC 2019 | ltsc2019 | mcr.microsoft.com/windows/servercore@sha256:... |
| LTSC 2022 | ltsc2022 | mcr.microsoft.com/windows/servercore:ltsc2022 |

**Sources:**
- [build/Makefile:53]() (WINDOWS_VERSIONS)
- [build/Makefile:55-56]() (LTSC2019_IMAGE_TAG pinning)
- [build/Makefile:660-665]() (Windows SDK image build)

---

## Common Build Targets

The Makefile provides numerous targets for different stages of development and release. This table lists the most commonly used targets:

| Target | Purpose | Key Dependencies |
|--------|---------|------------------|
| `build` | Build all images and SDKs | `build-images`, `build-sdks` |
| `build-images` | Build all component Docker images | `build-controller-image`, `build-extensions-image`, `build-agones-sdk-image`, `build-ping-image`, `build-allocator-image`, `build-processor-image` |
| `build-sdks` | Generate and package all SDKs | `build-sdk-go`, `build-sdk-nodejs`, `build-sdk-csharp`, `build-sdk-rust` |
| `test` | Run all tests | `test-go`, `test-sdks`, `test-install-yaml`, `helm-lint` |
| `test-go` | Run Go unit tests | `ensure-build-image` |
| `test-e2e` | Run end-to-end tests | `test-e2e-integration`, `test-e2e-failure`, `test-e2e-ha-extensions` |
| `push` | Push all images to registry | `push-controller-image`, `push-extensions-image`, `push-agones-sdk-image`, etc. |
| `install` | Install Agones on current cluster | `ensure-build-image` (uses Helm) |
| `gen-install` | Generate install.yaml from Helm | Helm chart templates |
| `build-chart` | Package Helm chart | Helm chart source |
| `lint` | Run linters on Go and YAML | `ensure-build-image` |

**Sources:**
- [build/Makefile:288]() (build target)
- [build/Makefile:291-292]() (build-images targets)
- [build/Makefile:312]() (test target)
- [build/Makefile:315-317]() (test-go)
- [build/Makefile:327-332]() (test-e2e targets)
- [build/Makefile:436]() (push target)
- [build/Makefile:449-473]() (install target)
- [build/Makefile:529-535]() (lint target)

### Build Target Dependency Graph

```mermaid
graph TB
    subgraph "Top-Level Targets"
        Build["build"]
        Test["test"]
        Push["push"]
        Install["install"]
    end
    
    subgraph "Image Build Targets"
        BuildImages["build-images"]
        BuildController["build-controller-image"]
        BuildExtensions["build-extensions-image"]
        BuildSDKImage["build-agones-sdk-image"]
        BuildPing["build-ping-image"]
        BuildAllocator["build-allocator-image"]
        BuildProcessor["build-processor-image"]
    end
    
    subgraph "SDK Build Targets"
        BuildSDKs["build-sdks"]
        BuildGoSDK["build-sdk-go"]
        BuildNodeSDK["build-sdk-nodejs"]
        BuildCSharpSDK["build-sdk-csharp"]
        BuildRustSDK["build-sdk-rust"]
    end
    
    subgraph "Binary Build Targets"
        BuildControllerBin["build-controller-binary"]
        BuildExtensionsBin["build-extensions-binary"]
        BuildSDKServerBin["build-agones-sdk-binary"]
        BuildPingBin["build-ping-binary"]
        BuildAllocatorBin["build-allocator-binary"]
        BuildProcessorBin["build-processor-binary"]
    end
    
    subgraph "Test Targets"
        TestGo["test-go"]
        TestSDKs["test-sdks"]
        TestInstallYAML["test-install-yaml"]
        HelmLint["helm-lint"]
    end
    
    Build --> BuildImages
    Build --> BuildSDKs
    
    BuildImages --> BuildController
    BuildImages --> BuildExtensions
    BuildImages --> BuildSDKImage
    BuildImages --> BuildPing
    BuildImages --> BuildAllocator
    BuildImages --> BuildProcessor
    
    BuildController --> BuildControllerBin
    BuildExtensions --> BuildExtensionsBin
    BuildSDKImage --> BuildSDKServerBin
    BuildPing --> BuildPingBin
    BuildAllocator --> BuildAllocatorBin
    BuildProcessor --> BuildProcessorBin
    
    BuildSDKs --> BuildGoSDK
    BuildSDKs --> BuildNodeSDK
    BuildSDKs --> BuildCSharpSDK
    BuildSDKs --> BuildRustSDK
    
    Test --> TestGo
    Test --> TestSDKs
    Test --> TestInstallYAML
    Test --> HelmLint
    
    Push --> BuildImages
    Install --> BuildImages
    
    style Build fill:#e1f5ff
    style BuildImages fill:#e8f5e9
```

**Sources:**
- [build/Makefile:288-292]() (build and build-images)
- [build/Makefile:312]() (test target)
- [build/Makefile:488-797]() (binary and image build targets)
- [build/includes/sdk.mk]() (SDK build targets)

---

## Local Development Workflow

Developers can use `LOCAL_GO=1` to bypass Docker and use local Go tooling for faster incremental builds. The build system also supports local Minikube and Kind clusters for testing.

### Local Build Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `LOCAL_GO=1` | Use local Go instead of Docker | `make LOCAL_GO=1 build-controller-binary` |
| `LOCAL_ZIP=1` | Use local zip instead of Docker | For SDK packaging |
| `REGISTRY=local` | Use local registry | For dev images |
| `VERSION=custom` | Override version | `make VERSION=dev-test build` |
| `NO_RACE_DETECTOR=1` | Disable race detector | For faster builds |
| `FULL_BUILD=1` | Force complete rebuild | For release builds |

**Sources:**
- [build/Makefile:203-214]() (LOCAL_GO configuration)
- [build/Makefile:217-219]() (LOCAL_ZIP configuration)
- [build/Makefile:105]() (REGISTRY variable)
- [build/Makefile:35]() (VERSION variable)
- [build/Makefile:180-182]() (NO_RACE_DETECTOR)
- [build/Makefile:157-169]() (FULL_BUILD configuration)

---

# Page: Build Images and Containers

# Build Images and Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/build-image/Dockerfile
- build/build-sdk-images/go/Dockerfile
- build/build-sdk-images/node/Dockerfile
- build/build-sdk-images/restapi/Dockerfile
- build/e2e-image/Dockerfile
- examples/autoscaler-webhook/Dockerfile
- examples/crd-client/Dockerfile
- examples/simple-game-server/Dockerfile
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json

</details>



## Purpose and Scope

This document describes the Docker images and containers used in the Agones build system. These images provide consistent, reproducible build environments for compiling Agones components, generating SDK code, and running tests. 

For information about the Makefile-based build orchestration that uses these images, see [Build System](#3.2). For deployment-related containers (controller, allocator, SDK server), see [Control Plane Components](#2.1).

---

## Build Image Architecture

The Agones build system uses several specialized Docker images organized in a hierarchy:

```mermaid
graph TB
    subgraph "Base Images"
        Debian["debian:trixie"]
        GCloud["gcr.io/cloud-builders/gcloud"]
        Golang["golang:1.25.0"]
        Distroless["gcr.io/distroless/static-debian13:nonroot"]
    end
    
    subgraph "Development Build Images"
        BuildImage["agones-build<br/>build/build-image/Dockerfile<br/>Version: SHA of Dockerfile"]
        E2EImage["e2e-image<br/>build/e2e-image/Dockerfile"]
        SDKBase["agones-build-sdk-base<br/>Base for SDK generation"]
    end
    
    subgraph "SDK Build Images"
        NodeSDK["build-sdk-node<br/>build/build-sdk-images/node/"]
        GoSDK["build-sdk-go<br/>build/build-sdk-images/go/"]
        RestSDK["build-sdk-restapi<br/>build/build-sdk-images/restapi/"]
    end
    
    subgraph "Application Images"
        SimpleGS["simple-game-server<br/>examples/simple-game-server/"]
        WebhookAS["autoscaler-webhook<br/>examples/autoscaler-webhook/"]
        CRDClient["crd-client<br/>examples/crd-client/"]
    end
    
    Debian --> BuildImage
    GCloud --> E2EImage
    Golang --> SimpleGS
    Golang --> WebhookAS
    Golang --> CRDClient
    
    SDKBase --> NodeSDK
    SDKBase --> GoSDK
    SDKBase --> RestSDK
    
    SimpleGS --> Distroless
    WebhookAS --> Distroless
    CRDClient --> Distroless
    
    style BuildImage fill:#e1f5ff
    style E2EImage fill:#e1f5ff
    style NodeSDK fill:#e8f5e9
    style GoSDK fill:#e8f5e9
    style RestSDK fill:#e8f5e9
```

**Sources:** [build/build-image/Dockerfile:1-144](), [build/e2e-image/Dockerfile:1-51](), [build/build-sdk-images/node/Dockerfile:1-40](), [build/build-sdk-images/go/Dockerfile:1-40](), [examples/simple-game-server/Dockerfile:1-31]()

---

## Main Build Image (`agones-build`)

### Overview

The primary development environment container, used by nearly all Makefile targets for building, testing, and generating code. The image is versioned by the SHA hash of its Dockerfile to ensure cache invalidation when the build environment changes.

```mermaid
graph LR
    subgraph "agones-build Contents"
        direction TB
        
        subgraph "Core Tools"
            Build["build-essential<br/>gcc, make"]
            Git["git, wget, curl, rsync"]
            Utils["jq, zip, nano, psmisc"]
        end
        
        subgraph "Language Runtimes"
            Go["Go 1.25.0<br/>GOPATH=/go<br/>GO111MODULE=on"]
            Node["Node.js 24.x<br/>npm"]
            Ruby["Ruby + fpm"]
            Python["Python 3"]
        end
        
        subgraph "Kubernetes Tools"
            Kubectl["kubectl 1.33.5"]
            Helm["helm 3.18.4"]
            GCloud["gcloud + gke-gcloud-auth-plugin"]
            CodeGen["k8s code-generator<br/>kubernetes-1.33.5 branch"]
        end
        
        subgraph "Development Tools"
            Linters["golangci-lint v1.64.8<br/>yamllint"]
            Docs["Hugo 0.152.2<br/>gen-crd-api-reference-docs<br/>htmltest 0.17.0"]
            Testing["gotestsum<br/>goimports<br/>pkgsite"]
            Other["terraform 1.5.4<br/>extism v1.6.2<br/>plantuml"]
        end
    end
    
    Build --> Go
    Go --> Kubectl
    Kubectl --> Linters
```

### Key Components

| Component | Version | Purpose | Location in Dockerfile |
|-----------|---------|---------|------------------------|
| Debian Base | trixie | Base operating system | [build/build-image/Dockerfile:17]() |
| Go | 1.25.0 | Primary language runtime | [build/build-image/Dockerfile:31-35]() |
| kubectl | 1.33.5 | Kubernetes CLI | [build/build-image/Dockerfile:55-61]() |
| Helm | 3.18.4 | Package manager | [build/build-image/Dockerfile:68-75]() |
| Hugo | 0.152.2 | Documentation site generator | [build/build-image/Dockerfile:99-104]() |
| Node.js | 24.x | JavaScript runtime for website | [build/build-image/Dockerfile:113-117]() |
| golangci-lint | v1.64.8 | Go linter | [build/build-image/Dockerfile:78]() |
| Terraform | 1.5.4 | Infrastructure as code | [build/build-image/Dockerfile:137]() |

### Environment Variables

```bash
GO_VERSION=1.25.0
GOPATH=/go
GO111MODULE=on
PATH=/usr/local/go/bin:/go/bin:$PATH
KUBERNETES_VER=1.33.5
HELM_VER=3.18.4
HUGO_VER=0.152.2
```

### Versioning Mechanism

The build image version is computed from the Dockerfile SHA:

```makefile
# build/Makefile:109-110
build_version = $(call sha,$(build_path)/build-image/Dockerfile)
build_tag = agones-build:$(build_version)
```

This ensures the image is rebuilt whenever the Dockerfile changes, providing automatic cache invalidation. The `sha` function likely computes a hash of the file contents.

**Sources:** [build/build-image/Dockerfile:1-144](), [build/Makefile:109-110]()

---

## SDK Build Images

### SDK Base Image Pattern

All SDK-specific build images follow a common pattern using a base image argument:

```dockerfile
ARG BASE_IMAGE=agones-build-sdk-base:latest
FROM $BASE_IMAGE
```

This allows the SDK images to share common dependencies while adding language-specific tools.

### Node.js SDK Build Image

```mermaid
graph TB
    Base["agones-build-sdk-base"]
    Node["build-sdk-node"]
    
    subgraph "Installed Tools"
        NodeJS["Node.js 20.x"]
        NPM["npm"]
        GRPC["grpc-tools@1.11.3"]
        Request["request@2.88.2"]
    end
    
    subgraph "Scripts"
        GenNode["gen-sdk-grpc.sh"]
    end
    
    Base --> Node
    Node --> NodeJS
    NodeJS --> NPM
    NPM --> GRPC
    NPM --> Request
    Node --> GenNode
```

**Key Configuration:**
- Node major version: 20
- Uses Nodesource repository for Node.js installation
- Installs grpc-tools globally for protobuf code generation
- Includes generation scripts in `/root/`

**Sources:** [build/build-sdk-images/node/Dockerfile:1-40]()

### Go SDK Build Image

```mermaid
graph TB
    Base["agones-build-sdk-base"]
    GoSDK["build-sdk-go"]
    
    subgraph "Installed Tools"
        Go["Go 1.25.0"]
        ProtocGo["protoc-gen-go@v1.28"]
        ProtocGRPC["protoc-gen-go-grpc@v1.2"]
        Goimports["goimports"]
    end
    
    subgraph "Environment"
        GoPath["GOPATH=/go"]
        GoMod["GO111MODULE=on"]
        Path["PATH includes /go/bin"]
    end
    
    subgraph "Scripts"
        GenGo["gen-sdk-grpc.sh"]
    end
    
    Base --> GoSDK
    GoSDK --> Go
    Go --> ProtocGo
    Go --> ProtocGRPC
    Go --> Goimports
    GoSDK --> GoPath
    GoSDK --> GoMod
    GoSDK --> GenGo
```

**Installed Go Tools:**
- `protoc-gen-go@v1.28` - Protocol buffer compiler plugin for Go
- `protoc-gen-go-grpc@v1.2` - gRPC compiler plugin for Go  
- `goimports` - Automatic import management

**Sources:** [build/build-sdk-images/go/Dockerfile:1-40]()

### REST API SDK Build Image

```mermaid
graph TB
    Base["agones-build-sdk-base"]
    REST["build-sdk-restapi"]
    
    subgraph "Installed Tools"
        Go["Go 1.25.0"]
        Java["OpenJDK 21 JRE"]
        Wget["wget, jq"]
    end
    
    subgraph "Scripts"
        GenRest["gen-sdk-rest.sh"]
    end
    
    Base --> REST
    REST --> Go
    REST --> Java
    REST --> Wget
    REST --> GenRest
```

The REST API image includes both Go (for code generation tools) and Java (for running the OpenAPI generator).

**Sources:** [build/build-sdk-images/restapi/Dockerfile:1-38]()

---

## E2E Test Image

A specialized image for running end-to-end tests in CI/CD pipelines:

```mermaid
graph TB
    GCloud["gcr.io/cloud-builders/gcloud"]
    E2E["e2e-image"]
    
    subgraph "E2E Image Contents"
        direction LR
        
        Tools["wget, psmisc, make<br/>gcc, jq, zip"]
        Go["Go 1.25.0"]
        K8s["kubectl 1.33.5"]
        Helm["helm 3.18.4"]
        Test["gotestsum"]
        Scripts["entrypoint.sh<br/>test scripts"]
    end
    
    GCloud --> E2E
    E2E --> Tools
    E2E --> Go
    E2E --> K8s
    E2E --> Helm
    E2E --> Test
    E2E --> Scripts
```

**Key Differences from Main Build Image:**
- Based on `gcr.io/cloud-builders/gcloud` (official Google Cloud builder)
- Smaller footprint - only testing essentials
- Includes `gotestsum` for test execution and reporting
- Has custom entrypoint script for test orchestration

**Version Alignment:**
- Go: 1.25.0 (matches main build image)
- kubectl: 1.33.5 (matches main build image)
- Helm: 3.18.4 (matches main build image)

**Sources:** [build/e2e-image/Dockerfile:1-51]()

---

## Example Application Containers

### Multi-Stage Build Pattern

All example application Dockerfiles follow a consistent multi-stage build pattern:

```mermaid
graph LR
    subgraph "Stage 1: Builder"
        BuilderBase["FROM golang:1.25.0 as builder"]
        CopySource["COPY source code"]
        Compile["CGO_ENABLED=0 GOOS=linux<br/>go build -a -installsuffix cgo"]
        Binary["Compiled binary"]
    end
    
    subgraph "Stage 2: Runtime"
        RuntimeBase["FROM gcr.io/distroless/static-debian13:nonroot"]
        CopyBinary["COPY --from=builder /binary"]
        NonRoot["USER nonroot:nonroot"]
        Entrypoint["ENTRYPOINT"]
    end
    
    BuilderBase --> CopySource
    CopySource --> Compile
    Compile --> Binary
    
    RuntimeBase --> CopyBinary
    Binary --> CopyBinary
    CopyBinary --> NonRoot
    NonRoot --> Entrypoint
```

### Simple Game Server

```dockerfile
# Stage 1: Build
FROM golang:1.25.0 as builder
WORKDIR /go/src
COPY . agones.dev/agones
WORKDIR /go/src/agones.dev/agones/examples/simple-game-server
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o server .

# Stage 2: Runtime
FROM gcr.io/distroless/static-debian13:nonroot
WORKDIR /
COPY --from=builder /go/src/agones.dev/agones/examples/simple-game-server/server /server
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

**Key Characteristics:**
- **Builder stage:** Uses full Go 1.25.0 image
- **Static linking:** `CGO_ENABLED=0` and `-installsuffix cgo` flags
- **Runtime stage:** Minimal distroless image (no shell, package manager, or OS utilities)
- **Security:** Runs as non-root user (`nonroot:nonroot`)
- **Size:** Final image is typically <10 MB

**Sources:** [examples/simple-game-server/Dockerfile:1-31]()

### Autoscaler Webhook

Similar pattern for the webhook autoscaler example:

```dockerfile
FROM golang:1.25.0 as builder
WORKDIR /go/src
COPY . agones.dev/agones
WORKDIR /go/src/agones.dev/agones/examples/autoscaler-webhook
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o server .

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=builder /go/src/agones.dev/agones/examples/autoscaler-webhook/server /
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

**Sources:** [examples/autoscaler-webhook/Dockerfile:1-30]()

### CRD Client Example

```dockerfile
FROM golang:1.25.0 as builder
WORKDIR /go/src/crd-client
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o client .

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=builder /go/src/crd-client/client /
USER nonroot:nonroot
ENTRYPOINT ["/client"]
```

**Sources:** [examples/crd-client/Dockerfile:1-29]()

---

## Build Image Usage in Makefile

### Docker Run Pattern

The main build image is used extensively via the `DOCKER_RUN` variable:

```makefile
# build/Makefile:148
DOCKER_RUN ?= docker run --rm $(common_mounts) -e "KUBECONFIG=/root/.kube/$(kubeconfig_file)" -e "$(gomod_on)" -w $(workdir_path) $(DOCKER_RUN_ARGS) $(build_tag)
```

### Common Mounts

Build commands mount several host directories into the container:

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `~/.config/gcloud` | `/root/.config/gcloud` | GCloud configuration |
| `~/.kube` | `/root/.kube` | Kubernetes config |
| `~/.config/helm` | `/root/.config/helm` | Helm configuration |
| `~/.cache/helm` | `/root/.cache/helm` | Helm cache |
| `agones_path` | `/go/src/agones.dev/agones` | Source code |
| `build/.gomod` | `/go/pkg/mod` | Go module cache |
| `build/.gocache` | `/root/.cache/go-build` | Go build cache |

**Sources:** [build/Makefile:97-102](), [build/Makefile:164]()

### Go Build Commands

Different architectures use the same build image with different environment variables:

```makefile
# build/Makefile:172-177
GO_BUILD_LINUX_AMD64=docker run --rm -e "CGO_ENABLED=0" -e "$(gomod_on)" -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
GO_BUILD_LINUX_ARM64=docker run --rm -e "CGO_ENABLED=0" -e "GOOS=linux" -e "GOARCH=arm64" -e "$(gomod_on)" -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
GO_BUILD_DARWIN_AMD64=docker run --rm -e "GOOS=darwin" -e "GOARCH=amd64" -e "$(gomod_on)" -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
GO_BUILD_DARWIN_ARM64=docker run --rm -e "GOOS=darwin" -e "GOARCH=arm64" -e "$(gomod_on)" -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
GO_BUILD_WINDOWS_AMD64=docker run --rm -e "GOOS=windows" -e "GOARCH=amd64" -e "$(gomod_on)" -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
```

### Build Image Dependency

Most build targets depend on `$(ensure-build-image)`:

```makefile
# build/Makefile:494-501
build-controller-binary-linux-amd64: $(ensure-build-image)
	$(GO_BUILD_LINUX_AMD64) \
	-tags $(GO_BUILD_TAGS) -o $(go_build_base_path)/cmd/controller/bin/controller.linux.amd64 \
	$(go_rebuild_flags) $(go_version_flags) -installsuffix cgo $(agones_package)/cmd/controller
```

This ensures the build image exists and is up-to-date before executing any build commands.

**Sources:** [build/Makefile:148](), [build/Makefile:172-177](), [build/Makefile:494-501]()

---

## Build Image Lifecycle

```mermaid
graph TB
    Start["Developer runs make target"]
    CheckImage{"Build image exists<br/>with correct version?"}
    BuildImage["Build agones-build image<br/>from Dockerfile"]
    RunContainer["Run container with<br/>common_mounts"]
    Execute["Execute build/test command"]
    Stop["Container automatically removed<br/>--rm flag"]
    
    Start --> CheckImage
    CheckImage -->|No| BuildImage
    CheckImage -->|Yes| RunContainer
    BuildImage --> RunContainer
    RunContainer --> Execute
    Execute --> Stop
    
    style BuildImage fill:#ffe1e1
    style Execute fill:#e8f5e9
```

**Process:**

1. **Version Check:** Makefile computes SHA of `build/build-image/Dockerfile`
2. **Image Build:** If image with that version tag doesn't exist locally, it's built
3. **Container Launch:** Container is started with source code and cache directories mounted
4. **Command Execution:** Build, test, or code generation commands run inside container
5. **Automatic Cleanup:** Container is removed after command completes (`--rm` flag)

**Cache Optimization:**

The build image caches several directories to speed up repeated builds:
- Go module cache: `build/.gomod` → `/go/pkg/mod`
- Go build cache: `build/.gocache` → `/root/.cache/go-build`
- Helm cache: `~/.cache/helm` → `/root/.cache/helm`

This allows Go modules and compiled packages to persist across container invocations.

**Sources:** [build/Makefile:97-102](), [build/Makefile:109-110](), [build/Makefile:148](), [build/Makefile:163-164]()

---

## SDK Version Synchronization

SDK packages maintain version synchronization across languages using the same version string:

| SDK Language | Version Location | Version Format |
|--------------|------------------|----------------|
| Node.js | [sdks/nodejs/package.json:29]() | `"version": "1.57.0-dev"` |
| C# | [sdks/csharp/sdk/csharp-sdk.csproj:16]() | `<Version>1.57.0-dev</Version>` |
| C# NuGet | [sdks/csharp/sdk/AgonesSDK.nuspec:5]() | `<version>1.57.0-dev</version>` |
| Rust | [sdks/rust/Cargo.toml:17]() | `version = "1.57.0-dev"` |
| Unity | [sdks/unity/package.json:3]() | `"version": "1.57.0-dev"` |
| Helm Chart | [install/helm/agones/Chart.yaml:18-19]() | `appVersion: "1.57.0-dev"`<br/>`version: 1.57.0-dev` |

The base version is defined in the Makefile:

```makefile
# build/Makefile:27
base_version = 1.57.0
```

And the development version includes the git commit hash:

```makefile
# build/Makefile:35
VERSION ?= $(base_version)-dev-$(shell git rev-parse --short=7 HEAD)
```

**Sources:** [build/Makefile:27](), [build/Makefile:35](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [install/helm/agones/Chart.yaml:18-19]()

---

# Page: Infrastructure as Code

# Infrastructure as Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/README.md
- build/includes/google-cloud.mk
- build/terraform/gke/module.tf
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- install/terraform/modules/eks/eks.tf
- install/terraform/modules/gke/cluster.tf
- install/terraform/modules/gke/variables.tf
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go

</details>



This page documents the Terraform modules and Makefile orchestration used to provision Kubernetes clusters and deploy Agones. The infrastructure as code (IaC) approach enables repeatable, version-controlled cluster creation for development, testing, and production environments.

**Scope**: This page covers cluster provisioning and initial Agones installation via Terraform. For Helm chart configuration details, see [Helm Installation](#5.1). For build system orchestration, see [Build System](#3.2). For E2E test infrastructure, see [End-to-End Testing](#4.3).

---

## Overview

Agones provides Terraform modules for provisioning Kubernetes clusters on Google Kubernetes Engine (GKE) and Amazon Elastic Kubernetes Service (EKS). These modules automate cluster creation, network configuration, node pool setup, and Agones installation. The infrastructure is managed through a combination of Terraform configurations and Makefile targets that provide convenient workflows for developers and CI/CD pipelines.

**Sources**: [build/terraform/gke/module.tf:1-178](), [install/terraform/modules/gke/cluster.tf:1-294](), [install/terraform/modules/eks/eks.tf:1-132]()

---

## Terraform Module Architecture

The Agones infrastructure is organized into reusable Terraform modules:

```mermaid
graph TB
    subgraph "Top-Level Modules"
        GKEMain["build/terraform/gke/module.tf<br/>GKE Cluster + Agones"]
        E2E["build/terraform/e2e/<br/>E2E Test Infrastructure"]
    end
    
    subgraph "Reusable Modules"
        GKEModule["install/terraform/modules/gke<br/>GKE Cluster Module"]
        EKSModule["install/terraform/modules/eks<br/>EKS Cluster Module"]
        HelmModule["install/terraform/modules/helm3<br/>Helm Agones Module"]
    end
    
    subgraph "External Modules"
        AWSVPC["terraform-aws-modules/vpc"]
        AWSEKS["terraform-aws-modules/eks"]
    end
    
    GKEMain -->|uses| GKEModule
    GKEMain -->|uses| HelmModule
    E2E -->|uses| GKEModule
    
    EKSModule -->|uses| AWSVPC
    EKSModule -->|uses| AWSEKS
    
    GKEModule -->|creates| GKECluster["google_container_cluster"]
    GKEModule -->|creates| NodePools["google_container_node_pool"]
    GKEModule -->|creates| Firewall["google_compute_firewall"]
    
    HelmModule -->|deploys| AgonesChart["Helm Chart: agones"]
```

**Module Responsibilities**:

| Module | Path | Purpose |
|--------|------|---------|
| GKE Module | `install/terraform/modules/gke` | Provisions GKE cluster with node pools and firewall rules |
| EKS Module | `install/terraform/modules/eks` | Provisions EKS cluster with VPC and worker groups |
| Helm3 Module | `install/terraform/modules/helm3` | Deploys Agones Helm chart to existing cluster |
| GKE Main | `build/terraform/gke` | Combines GKE and Helm modules for complete setup |

**Sources**: [build/terraform/gke/module.tf:131-166](), [install/terraform/modules/gke/cluster.tf:75-130](), [install/terraform/modules/eks/eks.tf:78-131]()

---

## GKE Cluster Provisioning

The GKE module creates a production-ready Kubernetes cluster with multiple node pools for workload isolation.

### Cluster Configuration

```mermaid
graph LR
    subgraph "Terraform Variables"
        VarCluster["var.cluster map<br/>Configuration"]
        VarFirewall["var.udpFirewall<br/>var.ports<br/>var.sourceRanges"]
    end
    
    subgraph "Google Cloud Resources"
        GKECluster["google_container_cluster.primary<br/>Name: local.name<br/>Location: local.location<br/>Network: local.network"]
        
        NPDefault["google_container_node_pool.default<br/>Machine: local.machineType<br/>Count: local.initialNodeCount<br/>Tags: game-server"]
        
        NPSystem["google_container_node_pool.agones-system<br/>Machine: e2-standard-4<br/>Count: 1<br/>Label: agones.dev/agones-system=true<br/>Taint: NoExecute"]
        
        NPMetrics["google_container_node_pool.agones-metrics<br/>Count: conditional<br/>Label: agones.dev/agones-metrics=true<br/>Taint: NoExecute"]
        
        NPWindows["google_container_node_pool.windows<br/>Image: WINDOWS_LTSC_CONTAINERD<br/>Count: conditional<br/>Tags: game-server"]
        
        Firewall["google_compute_firewall.default<br/>Protocol: UDP<br/>Ports: var.ports<br/>Target: game-server"]
    end
    
    VarCluster -->|configures| GKECluster
    GKECluster -->|manages| NPDefault
    GKECluster -->|manages| NPSystem
    GKECluster -->|manages| NPMetrics
    GKECluster -->|manages| NPWindows
    VarFirewall -->|configures| Firewall
```

The `cluster` variable accepts a map of configuration parameters with defaults defined in [install/terraform/modules/gke/variables.tf:18-41]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `project` | `"agones"` | GCP project ID |
| `location` | `"us-west1-c"` | Cluster zone or region |
| `name` | `"test-cluster"` | Cluster name |
| `machineType` | `"e2-standard-4"` | Node machine type |
| `initialNodeCount` | `"4"` | Initial game server node count |
| `network` | `"default"` | VPC network name |
| `releaseChannel` | `"UNSPECIFIED"` | GKE release channel |
| `kubernetesVersion` | `"1.33"` | Kubernetes version prefix |
| `autoscale` | `false` | Enable node pool autoscaling |
| `minNodeCount` / `maxNodeCount` | `"1"` / `"5"` | Autoscaling bounds |

**Sources**: [install/terraform/modules/gke/cluster.tf:24-44](), [install/terraform/modules/gke/variables.tf:18-41]()

### Node Pool Architecture

The GKE module creates dedicated node pools for workload isolation:

```mermaid
graph TB
    subgraph "Game Server Node Pool"
        DefaultPool["google_container_node_pool.default<br/>Purpose: Game Server Pods<br/>Machine: var.machineType<br/>Count: var.initialNodeCount<br/>Tags: game-server<br/>Autoscaling: optional"]
    end
    
    subgraph "Agones System Node Pool"
        SystemPool["google_container_node_pool.agones-system<br/>Purpose: Controller, Allocator, Extensions<br/>Machine: e2-standard-4<br/>Count: 1 (fixed)<br/>Label: agones.dev/agones-system=true<br/>Taint: agones.dev/agones-system=true:NoExecute"]
    end
    
    subgraph "Metrics Node Pool"
        MetricsPool["google_container_node_pool.agones-metrics<br/>Purpose: Monitoring components<br/>Machine: e2-standard-4<br/>Count: 1 (conditional)<br/>Label: agones.dev/agones-metrics=true<br/>Taint: agones.dev/agones-metrics=true:NoExecute<br/>Created if: enable_agones_metrics_nodepool=true"]
    end
    
    subgraph "Windows Node Pool"
        WindowsPool["google_container_node_pool.windows<br/>Purpose: Windows Game Servers<br/>Image: WINDOWS_LTSC_CONTAINERD<br/>Machine: var.windowsMachineType<br/>Count: var.windowsInitialNodeCount<br/>Created if: windowsInitialNodeCount > 0"]
    end
    
    DefaultPool -->|schedules| GSPods["GameServer Pods"]
    SystemPool -->|schedules| AgonesSystem["agones-controller<br/>agones-allocator<br/>agones-extensions<br/>agones-ping"]
    MetricsPool -->|schedules| Monitoring["Prometheus<br/>Grafana<br/>etc."]
    WindowsPool -->|schedules| WindowsGS["Windows GameServer Pods"]
```

**Node Pool Details**:

1. **Default Pool** ([install/terraform/modules/gke/cluster.tf:133-169]()):
   - Hosts game server workloads
   - Tagged with `game-server` for firewall targeting
   - Supports autoscaling when `autoscale=true`
   - Uses GCFS (image streaming) when `enableImageStreaming=true`

2. **Agones System Pool** ([install/terraform/modules/gke/cluster.tf:172-208]()):
   - Fixed size (1 node)
   - Label: `agones.dev/agones-system=true`
   - Taint: `agones.dev/agones-system=true:NoExecute`
   - Ensures Agones control plane pods are isolated from game servers
   - Prevents game servers from scheduling on system nodes (unless they tolerate the taint)

3. **Agones Metrics Pool** ([install/terraform/modules/gke/cluster.tf:210-247]()):
   - Optional (controlled by `enable_agones_metrics_nodepool` variable)
   - Label: `agones.dev/agones-metrics=true`
   - Taint: `agones.dev/agones-metrics=true:NoExecute`
   - Isolates monitoring infrastructure

4. **Windows Pool** ([install/terraform/modules/gke/cluster.tf:249-276]()):
   - Only created when `windowsInitialNodeCount > 0`
   - Uses `WINDOWS_LTSC_CONTAINERD` image type
   - Requires Alias IPs for Windows networking ([install/terraform/modules/gke/cluster.tf:112-119]())

**Sources**: [install/terraform/modules/gke/cluster.tf:133-276]()

### Network and Firewall Configuration

The module creates a UDP firewall rule for game server traffic:

```mermaid
graph LR
    FirewallResource["google_compute_firewall.default<br/>Name: game-server-firewall-{cluster-name}<br/>or var.firewallName"]
    
    FirewallResource -->|protocol| UDP["UDP"]
    FirewallResource -->|ports| PortRange["var.ports<br/>Default: 7000-8000"]
    FirewallResource -->|source_ranges| SourceRanges["var.sourceRanges<br/>Default: 0.0.0.0/0"]
    FirewallResource -->|target_tags| GameServerTag["game-server"]
    
    GameServerTag -->|matches| DefaultPool["default node pool<br/>windows node pool"]
```

The firewall rule is conditionally created when `udpFirewall=true` and targets nodes with the `game-server` tag, allowing UDP traffic on the configured port range.

**Sources**: [install/terraform/modules/gke/cluster.tf:280-293](), [install/terraform/modules/gke/variables.tf:43-63]()

---

## EKS Cluster Provisioning

The EKS module provisions a cluster on AWS with similar node pool isolation:

```mermaid
graph TB
    subgraph "VPC Resources"
        VPC["module.vpc<br/>terraform-aws-modules/vpc<br/>CIDR: 10.0.0.0/16<br/>Public Subnets: 3"]
        SecurityGroup["aws_security_group.worker_group_mgmt_one<br/>SSH: 10.0.0.0/8:22<br/>UDP: 0.0.0.0/0:7000-8000"]
    end
    
    subgraph "EKS Cluster"
        EKS["module.eks<br/>terraform-aws-modules/eks<br/>Version: 1.34"]
        
        WGDefault["worker_group: default<br/>Instance: var.machine_type<br/>Count: var.node_count"]
        
        WGSystem["worker_group: agones-system<br/>Instance: var.machine_type<br/>Count: 1<br/>Kubelet Args:<br/>--node-labels=agones.dev/agones-system=true<br/>--register-with-taints=agones.dev/agones-system=true:NoExecute"]
        
        WGMetrics["worker_group: agones-metrics<br/>Instance: var.machine_type<br/>Count: 1<br/>Kubelet Args:<br/>--node-labels=agones.dev/agones-metrics=true<br/>--register-with-taints=agones.dev/agones-metrics=true:NoExecute"]
    end
    
    VPC -->|provides| EKS
    SecurityGroup -->|attached to| WGDefault
    EKS -->|manages| WGDefault
    EKS -->|manages| WGSystem
    EKS -->|manages| WGMetrics
```

The EKS module uses the `terraform-aws-modules/eks` module ([install/terraform/modules/eks/eks.tf:98-131]()) and defines three worker groups with launch templates. Node labels and taints are applied via `kubelet_extra_args` rather than node pool metadata.

**Sources**: [install/terraform/modules/eks/eks.tf:47-131]()

---

## Helm Integration via Terraform

The `helm3` module deploys the Agones Helm chart using the Terraform Helm provider:

```mermaid
graph LR
    subgraph "Terraform Helm Module"
        HelmProvider["provider: helm<br/>host: var.host<br/>token: var.token<br/>ca_certificate: var.cluster_ca_certificate"]
        
        HelmRelease["resource: helm_release.agones<br/>chart: var.chart<br/>namespace: agones-system<br/>create_namespace: true"]
    end
    
    subgraph "Configuration Values"
        Values["values:<br/>- agones.image.registry<br/>- agones.image.tag<br/>- agones.featureGates<br/>- agones.ping.http.serviceType<br/>- agones.crds.cleanupOnDelete"]
    end
    
    HelmProvider -->|manages| HelmRelease
    Values -->|configures| HelmRelease
    
    HelmRelease -->|deploys to| K8s["Kubernetes Cluster<br/>namespace: agones-system"]
```

The module accepts cluster credentials from the GKE/EKS modules and Agones-specific configuration variables:

| Variable | Purpose |
|----------|---------|
| `agones_version` | Agones version to install (empty = local chart) |
| `chart` | Path to Helm chart or chart name |
| `values_file` | Path to values.yaml override file |
| `image_registry` | Container image registry |
| `feature_gates` | Feature gate configuration string |
| `crd_cleanup` | Enable pre-delete hook to cleanup CRDs |
| `ping_service_type` | Service type for agones-ping |

**Sources**: [install/terraform/modules/helm3]() (referenced), [build/terraform/gke/module.tf:151-166]()

---

## Makefile Orchestration

The build system provides Makefile targets that wrap Terraform workflows:

```mermaid
graph TB
    subgraph "Developer Commands"
        MakeGCloudTest["make gcloud-test-cluster"]
        MakeTerraformCluster["make gcloud-terraform-cluster"]
        MakeTerraformInstall["make gcloud-terraform-install"]
    end
    
    subgraph "Terraform Initialization"
        TerraformInit["make terraform-init<br/>DIRECTORY=gke<br/>BUCKET=...<br/>PREFIX=..."]
        InitCmd["docker run build-image<br/>terraform init<br/>-backend-config=bucket<br/>-backend-config=prefix"]
    end
    
    subgraph "Cluster Creation"
        TerraformApply["terraform apply<br/>-var project=...<br/>-var name=...<br/>-var machine_type=...<br/>-var node_count=..."]
    end
    
    subgraph "Authentication"
        GCloudAuth["make gcloud-auth-cluster<br/>gcloud container clusters get-credentials"]
    end
    
    MakeGCloudTest -->|calls| MakeTerraformCluster
    MakeTerraformCluster -->|1. init| TerraformInit
    TerraformInit -->|executes| InitCmd
    MakeTerraformCluster -->|2. apply| TerraformApply
    MakeTerraformCluster -->|3. auth| GCloudAuth
    
    MakeTerraformInstall -->|similar flow<br/>+ Agones install| TerraformApply
```

### Key Makefile Targets

**Infrastructure Creation**:

- `make gcloud-test-cluster` ([build/includes/google-cloud.mk:26-48]())
  - Creates a small test cluster with default settings
  - Calls `gcloud-terraform-cluster` with predefined parameters

- `make gcloud-terraform-cluster` ([build/includes/google-cloud.mk:121-152]())
  - Creates cluster using Terraform
  - Accepts variables: `GCP_TF_CLUSTER_NAME`, `GCP_CLUSTER_NODEPOOL_MACHINETYPE`, `GCP_CLUSTER_NODEPOOL_INITIALNODECOUNT`, etc.
  - Does NOT install Agones (only creates cluster)

- `make gcloud-terraform-install` ([build/includes/google-cloud.mk:157-193]())
  - Creates cluster AND installs Agones
  - Sets additional Helm values: `IMAGE_PULL_POLICY`, `ALWAYS_PULL_SIDECAR`, `FEATURE_GATES`
  - Uses local chart at `../../../install/helm/agones/`

**Terraform Utilities**:

- `make terraform-init` ([build/includes/google-cloud.mk:105-109]())
  - Initializes Terraform working directory
  - Configures remote backend when `BUCKET` and `PREFIX` provided
  - Runs `gcloud auth application-default login` for GCP authentication

- `make terraform-clean` ([build/includes/google-cloud.mk:111-116]())
  - Removes `.terraform/` directory, state files, and kubeconfig

**E2E Infrastructure**:

- `make gcloud-e2e-test-cluster` ([build/includes/google-cloud.mk:84-89]())
  - Creates cluster with remote state backend
  - Uses state bucket: `{project}-e2e-infra-bucket-tfstate`
  - Prefix: `terraform/state`

- `make ensure-e2e-infra-state-bucket` ([build/includes/google-cloud.mk:68-74]())
  - Ensures GCS bucket exists for Terraform state
  - Creates bucket if missing using `build/terraform/e2e/state-bucket`

**Sources**: [build/includes/google-cloud.mk:26-199]()

### Example Workflows

**Create development cluster with Agones**:
```bash
make gcloud-terraform-install \
  GCP_TF_CLUSTER_NAME=dev-cluster \
  GCP_CLUSTER_NODEPOOL_INITIALNODECOUNT=3 \
  GCP_CLUSTER_LOCATION=us-west1-c
```

**Create production cluster without Agones**:
```bash
make gcloud-terraform-cluster \
  GCP_TF_CLUSTER_NAME=prod-cluster \
  GCP_CLUSTER_NODEPOOL_MACHINETYPE=n2-standard-8 \
  GCP_CLUSTER_NODEPOOL_INITIALNODECOUNT=10 \
  GCP_CLUSTER_NODEPOOL_AUTOSCALE=true \
  GCP_CLUSTER_NODEPOOL_MIN_NODECOUNT=5 \
  GCP_CLUSTER_NODEPOOL_MAX_NODECOUNT=20
```

**Destroy cluster**:
```bash
make gcloud-terraform-destroy-cluster
```

**Sources**: [build/includes/google-cloud.mk:121-199]()

---

## Configuration Best Practices

### Dedicated Node Pools

The infrastructure modules enforce workload isolation through dedicated node pools. This design provides:

1. **Resource Isolation**: System components (controller, allocator) don't compete with game servers for resources
2. **Upgrade Safety**: System nodes can be upgraded independently of game server nodes
3. **Cost Optimization**: Right-size node types for each workload (e.g., smaller nodes for system components)
4. **Scheduling Control**: Taints ensure only intended workloads schedule on each pool

The Helm chart templates reference these node pools via `agones.requireDedicatedNodes` ([install/helm/agones/templates/controller.yaml:76-95](), [install/helm/agones/templates/service/allocation.yaml:204-216]()), which configures `nodeAffinity` as:
- **Required** when `requireDedicatedNodes=true` (fails if no dedicated nodes)
- **Preferred** when `requireDedicatedNodes=false` (falls back to any node)

### State Management

For production and shared environments, use remote state backends:

**GCS Backend (GKE)**:
```bash
make terraform-init \
  DIRECTORY=gke \
  BUCKET=my-terraform-state \
  PREFIX=agones/production
```

This configures the Terraform backend to store state in `gs://my-terraform-state/agones/production/`.

**Backend Configuration**: The `terraform-init` target passes backend configuration via command-line flags ([build/includes/google-cloud.mk:108-109]()):
```bash
terraform init \
  -backend-config="bucket=${BUCKET}" \
  -backend-config="prefix=${PREFIX}"
```

**Sources**: [build/includes/google-cloud.mk:105-109]()

### Resource Tagging

Both GKE and EKS modules apply tags/labels for resource organization:

**GKE**: 
- Node pool labels: `agones.dev/agones-system`, `agones.dev/agones-metrics`
- Node tags: `game-server` (for firewall targeting)

**EKS**:
- Kubelet node labels via `--node-labels` flag
- VPC/subnet tags for cluster discovery: `kubernetes.io/cluster/${cluster_name}=shared`

**Sources**: [install/terraform/modules/gke/cluster.tf:194-196](), [install/terraform/modules/eks/eks.tf:88-95]()

### Variable Defaults

All Terraform modules provide sensible defaults but allow overrides. The `cluster` variable uses a map structure ([install/terraform/modules/gke/variables.tf:18-41]()) enabling partial overrides:

```hcl
cluster = {
  name = "my-cluster"
  location = "us-central1-a"
  # Other fields use defaults
}
```

The module uses `lookup()` to extract values with fallbacks ([install/terraform/modules/gke/cluster.tf:24-44]()):
```hcl
local {
  project = lookup(var.cluster, "project", "agones")
  location = lookup(var.cluster, "location", "us-west1-c")
  name = lookup(var.cluster, "name", "test-cluster")
  # ...
}
```

**Sources**: [install/terraform/modules/gke/cluster.tf:24-44](), [install/terraform/modules/gke/variables.tf:18-41]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cloudbuild.yaml
- cmd/controller/main.go
- install/helm/agones/defaultfeaturegates.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/runtime/features.go
- site/content/en/docs/Guides/feature-stages.md
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes Agones' continuous integration, continuous delivery, and testing infrastructure. It covers the Cloud Build pipeline configuration, feature gate system for controlling experimental functionality, and end-to-end testing framework.

For information about the build system and Makefile targets, see [Build System](#3.2). For information about the release process and artifact publishing, see [Release Process](#8).

---

## Cloud Build Pipeline Architecture

Agones uses Google Cloud Build for continuous integration and deployment. The pipeline is defined in [cloudbuild.yaml:1-467]() and orchestrates building, testing, and deploying all Agones components.

### Pipeline Overview

```mermaid
graph TB
    Start["PR Commit / Main Branch Update"]
    
    subgraph "Parallel: Setup & Cache Restore"
        Cancel["cancelot<br/>Cancel Previous Build"]
        RestoreHTML["Restore htmltest Cache"]
        RestoreCPP["Restore CPP SDK Cache"]
        RestoreRust["Restore Rust SDK Cache"]
        BuildDocker["Build make-docker<br/>Base Build Image"]
    end
    
    subgraph "Parallel: Base Image Preparation"
        PullBuild["pull-build-image"]
        PullSDKBase["pull-build-sdk-base-image"]
    end
    
    subgraph "Parallel: Code Generation Validation"
        TestSDKGen["test-gen-all-sdk-grpc<br/>Verify SDK Generation"]
        TestCRDGen["test-gen-crd-code<br/>Verify CRD Generation"]
    end
    
    Lint["lint<br/>Go Lint + Code Checks"]
    
    subgraph "Parallel: Push Base Images"
        PushBuild["push-build-image"]
        PushSDKBase["push-build-sdk-base-image"]
    end
    
    subgraph "Parallel: Build & Compile"
        BuildImages["build-images<br/>Controller, Allocator, etc."]
        BuildSDKs["build-sdks<br/>CPP, Rust, etc."]
    end
    
    PushImages["push<br/>Push All Images"]
    
    subgraph "Parallel: Testing"
        UnitTests["tests<br/>Unit Tests (Go, htmltest, etc.)"]
        SDKConformance["run-sdk-conformance-tests<br/>Test All SDK Implementations"]
    end
    
    BuildSGS["build-push-simple-game-server<br/>E2E Test Image"]
    
    SitePreview["site-static-preview<br/>Build Documentation Site"]
    DeploySite["deploy-site-static<br/>Deploy Preview"]
    
    WaitLeader["wait-to-become-leader<br/>Leader Election for E2E"]
    
    subgraph "Parallel: Integration Tests"
        UpgradeTests["submit-upgrade-test-cloud-build<br/>Test Upgrades from Base Version"]
        CancelOrphans["cancel-orphan-e2e-tests"]
        E2ETests["submit-e2e-test-cloud-build<br/>K8s 1.32, 1.33, 1.34<br/>Generic + GKE Autopilot<br/>Feature Gate Variations"]
    end
    
    subgraph "Parallel: Finalization"
        SaveCaches["Save Build Caches"]
        UploadArtifacts["Upload CPP SDK + SDK Server"]
        CleanupServices["Cleanup Old App Engine Versions"]
    end
    
    Start --> Cancel
    Start --> RestoreHTML
    Start --> RestoreCPP
    Start --> RestoreRust
    Start --> BuildDocker
    
    BuildDocker --> PullBuild
    BuildDocker --> PullSDKBase
    
    PullSDKBase --> TestSDKGen
    PullBuild --> TestCRDGen
    
    TestSDKGen --> Lint
    TestCRDGen --> Lint
    
    Lint --> PushBuild
    TestSDKGen --> PushSDKBase
    
    Lint --> BuildImages
    TestSDKGen --> BuildSDKs
    RestoreCPP --> BuildSDKs
    
    BuildImages --> PushImages
    
    RestoreHTML --> UnitTests
    Lint --> UnitTests
    BuildSDKs --> UnitTests
    
    PushImages --> SDKConformance
    UnitTests --> SDKConformance
    
    PushImages --> BuildSGS
    
    UnitTests --> SitePreview
    SitePreview --> DeploySite
    
    PushImages --> WaitLeader
    
    WaitLeader --> UpgradeTests
    WaitLeader --> CancelOrphans
    CancelOrphans --> E2ETests
    BuildSGS --> E2ETests
    
    BuildSDKs --> SaveCaches
    SDKConformance --> SaveCaches
    UnitTests --> SaveCaches
    
    BuildImages --> UploadArtifacts
    UnitTests --> UploadArtifacts
    
    WaitLeader --> CleanupServices
```

**Sources:** [cloudbuild.yaml:18-444]()

### Build Steps Detail

#### 1. Build Cancellation

The pipeline begins by canceling any previous builds for the same branch to conserve resources:

```yaml
- name: gcr.io/cloud-builders/gcloud-slim:latest
  id: cancelot
  entrypoint: bash
  args: [./ci/cancelot.sh, --current_build_id, $BUILD_ID]
```

**Sources:** [cloudbuild.yaml:20-25]()

#### 2. Cache Restoration

Build caches are restored to speed up compilation:

| Cache Type | Key Pattern | Purpose |
|------------|-------------|---------|
| htmltest | `htmltest-0.10.1` | URL validation cache |
| CPP SDK Build | `cpp-sdk-build-<checksum>` | CMake build artifacts |
| CPP SDK Conformance | `cpp-sdk-conformance-<checksum>` | Conformance test build |
| Rust SDK Build | `rust-sdk-build-<checksum>` | Cargo build cache |

**Sources:** [cloudbuild.yaml:37-59]()

#### 3. Image Build and Push

The pipeline builds Agones component images in parallel:

```mermaid
graph LR
    BuildImages["build-images<br/>-j 4 parallel"]
    Push["push<br/>-j 4 parallel"]
    
    subgraph "Component Images"
        Controller["agones-controller"]
        Allocator["agones-allocator"]
        SDK["agones-sdk"]
        Ping["agones-ping"]
        Extensions["agones-extensions"]
        Processor["agones-processor"]
    end
    
    BuildImages --> Push
    Push --> Controller
    Push --> Allocator
    Push --> SDK
    Push --> Ping
    Push --> Extensions
    Push --> Processor
```

The build uses `-j 4` for parallel execution across 4 jobs.

**Sources:** [cloudbuild.yaml:157-168](), [cloudbuild.yaml:456-463]()

#### 4. SDK Conformance Testing

SDK conformance tests verify that all language-specific SDKs implement the SDK protocol correctly:

```bash
make -j 5 --output-sync=target run-sdk-conformance-tests
```

This runs conformance tests for Go, C#, Rust, Node.js, C++, and Unity SDKs in parallel.

**Sources:** [cloudbuild.yaml:218-226]()

#### 5. Leader Election for E2E Tests

To prevent resource contention, builds wait to become the oldest running build before executing E2E tests:

```bash
while true; do
  BUILD_FILTER="status=WORKING AND tags='ci'"
  OLDEST=$(gcloud builds list --filter "${BUILD_FILTER}" --format="value(id,startTime)" --sort-by=startTime --limit=1)
  if echo ${OLDEST} | grep -q "${BUILD_ID}"; then
    break
  fi
  sleep 60
done
```

This ensures only one build runs E2E tests at a time across the entire project.

**Sources:** [cloudbuild.yaml:260-283]()

#### 6. E2E Test Parallelization

E2E tests run across multiple Kubernetes versions and cloud products in parallel:

```mermaid
graph TB
    Submit["submit-e2e-test-cloud-build"]
    
    subgraph "Kubernetes 1.32"
        G1_32["generic-1.32<br/>us-west1"]
        A1_32["gke-autopilot-1.32<br/>us-west1"]
    end
    
    subgraph "Kubernetes 1.33"
        G1_33["generic-1.33<br/>asia-east1"]
        A1_33["gke-autopilot-1.33<br/>asia-east1"]
    end
    
    subgraph "Kubernetes 1.34"
        G1_34["generic-1.34<br/>europe-west1"]
        A1_34["gke-autopilot-1.34<br/>europe-west1"]
    end
    
    Submit --> G1_32
    Submit --> A1_32
    Submit --> G1_33
    Submit --> A1_33
    Submit --> G1_34
    Submit --> A1_34
    
    G1_32 -.->|"Feature Gates:<br/>With + Without"| FG1["PlayerAllocationFilter=true<br/>FleetAutoscaleRequestMetaData=false<br/>..."]
    A1_32 -.->|"Feature Gates:<br/>With + Without"| FG1
```

Each test matrix entry runs with different feature gate configurations to ensure compatibility.

**Sources:** [cloudbuild.yaml:311-376]()

### Feature Gate Configuration in CI

E2E tests run with two feature gate configurations:

1. **With Feature Gates** (Alpha/Beta features enabled):
```bash
featureWithGate="PlayerAllocationFilter=true&FleetAutoscaleRequestMetaData=false&PlayerTracking=true&CountsAndLists=false&RollingUpdateFix=false&PortRanges=false&PortPolicyNone=false&ScheduledAutoscaler=false&GKEAutopilotExtendedDurationPods=false&SidecarContainers=false&WasmAutoscaler=true&Example=true"
```

2. **Without Feature Gates** (Default configuration):
```bash
featureWithoutGate=""
```

This ensures features work correctly both when enabled and disabled.

**Sources:** [cloudbuild.yaml:323-330]()

### Build Timeouts and Resources

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Global Timeout | 18000s (5h) | Maximum build duration |
| Queue TTL | 259200s (72h) | How long build can wait in queue |
| Machine Type | E2_HIGHCPU_32 | 32 vCPU high-CPU machine |
| Upgrade Test Timeout | 5400s (1.5h) | Per-upgrade test timeout |
| Leader Wait Timeout | 10800s (3h) | Maximum wait for leader election |

**Sources:** [cloudbuild.yaml:454-466]()

---

## Feature Gate System

Agones uses feature gates to control the availability of experimental features. This allows features to be developed, tested, and stabilized incrementally before becoming part of the stable API.

### Feature Stage Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Dev: New Feature
    Dev --> Alpha: Ready for CI Testing
    Alpha --> Beta: Stable, No Breaking Changes
    Beta --> GA: Production Ready
    GA --> [*]: Remove Gate
    
    note right of Dev
        Not in CI
        Not documented publicly
        Can change freely
    end note
    
    note right of Alpha
        In CI with gate=true
        Disabled by default
        May have breaking changes
        Documented as Alpha
    end note
    
    note right of Beta
        In CI with gate=true and gate=false
        Enabled by default
        Minimal breaking changes
        Documented as Beta
    end note
    
    note right of GA
        Always enabled
        Gate kept for compatibility
        No breaking changes
        Documented as Stable
    end note
```

**Sources:** [site/content/en/docs/Guides/feature-stages.md:57-99](), [pkg/util/runtime/features.go:96-176]()

### Feature Gate Implementation

Feature gates are defined in `pkg/util/runtime/features.go` and configured via environment variables or command-line flags:

| Feature Name | Gate String | Default | Stage | Since |
|-------------|-------------|---------|-------|-------|
| CountsAndLists | `CountsAndLists` | true | Beta | 1.41.0 |
| GKEAutopilotExtendedDurationPods | `GKEAutopilotExtendedDurationPods` | true | Beta | 1.44.0 |
| PortPolicyNone | `PortPolicyNone` | true | Beta | 1.49.0 |
| PortRanges | `PortRanges` | true | Beta | 1.49.0 |
| RollingUpdateFix | `RollingUpdateFix` | true | Beta | 1.50.0 |
| ScheduledAutoscaler | `ScheduledAutoscaler` | true | Beta | 1.51.0 |
| SidecarContainers | `SidecarContainers` | true | Beta | 1.56.0 |
| FleetAutoscaleRequestMetaData | `FleetAutoscaleRequestMetaData` | true | Beta | 1.54.0 |
| WasmAutoscaler | `WasmAutoscaler` | false | Alpha | 1.54.0 |
| PlayerAllocationFilter | `PlayerAllocationFilter` | false | Alpha | 1.14.0 |
| PlayerTracking | `PlayerTracking` | false | Alpha | 1.6.0 |
| DisableResyncOnSDKServer | `DisableResyncOnSDKServer` | true | Stable | 1.49.0 |
| AutopilotPassthroughPort | `AutopilotPassthroughPort` | true | Stable | 1.54.0 |

**Sources:** [pkg/util/runtime/features.go:27-93](), [site/content/en/docs/Guides/feature-stages.md:30-45]()

### Configuring Feature Gates

Feature gates are configured as URL-encoded query strings:

```bash
# Enable specific features
--feature-gates="PlayerTracking=true&WasmAutoscaler=true"

# Disable specific features
--feature-gates="CountsAndLists=false"

# Helm configuration
agones:
  featureGates: "PlayerTracking=true&WasmAutoscaler=true"
```

The feature gate parser validates that only known feature gates are specified:

**Sources:** [pkg/util/runtime/features.go:194-245]()

### Feature Promotion Process

To promote a feature through stages:

#### Dev → Alpha
1. Add to `ALPHA_FEATURE_GATES` in [build/Makefile]()
2. Add the inverse to e2e-runner config in [cloudbuild.yaml:325-326]()
3. Document in [site/content/en/docs/Guides/feature-stages.md]()
4. Add to [test/upgrade/versionMap.yaml]()

#### Alpha → Beta
1. Change from `false` to `true` in [pkg/util/runtime/features.go:149-176]()
2. Change from `false` to `true` in [install/helm/agones/defaultfeaturegates.yaml]()
3. Move from `ALPHA_FEATURE_GATES` to `BETA_FEATURE_GATES` in [build/Makefile]()
4. Invert in e2e-runner config in [cloudbuild.yaml:325-326]()
5. Update stage in [site/content/en/docs/Guides/feature-stages.md]()

#### Beta → GA (Stable)
1. Remove all feature gate checks, fold logic to always-enabled
2. Remove from e2e-runner config in [cloudbuild.yaml]()
3. Update to "Stable" in [site/content/en/docs/Guides/feature-stages.md]()
4. Remove from `BETA_FEATURE_GATES` in [build/Makefile]()
5. Move to "Stable features" section in [pkg/util/runtime/features.go]() and [install/helm/agones/defaultfeaturegates.yaml]()
6. Keep gate definition for upgrade compatibility (stable features cannot be disabled)

**Sources:** [pkg/util/runtime/features.go:96-147]()

### Checking Feature Gates in Code

```go
// Check if a feature is enabled
if runtime.FeatureEnabled(runtime.FeatureCountsAndLists) {
    // Feature-specific logic
}

// Enable all features (testing only)
runtime.EnableAllFeatures()

// Parse from environment
runtime.ParseFeaturesFromEnv()
```

**Sources:** [pkg/util/runtime/features.go:264-282]()

---

## End-to-End Testing Framework

Agones includes a comprehensive E2E testing framework that validates functionality across different Kubernetes versions, cloud providers, and feature configurations.

### E2E Framework Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        TestMain["Test Main<br/>test/e2e/*_test.go"]
        Framework["Framework<br/>test/e2e/framework/framework.go"]
        TestLogger["TestLogger<br/>Per-test logging"]
    end
    
    subgraph "Cluster Setup"
        KubeConfig["Kubeconfig<br/>--kubeconfig flag"]
        ClientSetup["Kubernetes + Agones Clients<br/>kubernetes.Interface<br/>versioned.Interface"]
        Namespace["Test Namespace<br/>Per-test or shared"]
    end
    
    subgraph "Test Utilities"
        CreateGS["CreateGameServerAndWaitUntilReady"]
        WaitForState["WaitForGameServerState"]
        SendUDP["SendGameServerUDP"]
        CreateAllocation["CreateAndApplyAllocation"]
        AssertFleetCondition["AssertFleetCondition"]
        CycleAllocations["CycleAllocations"]
    end
    
    subgraph "Kubernetes Resources"
        GameServers["GameServers"]
        Fleets["Fleets"]
        Allocations["GameServerAllocations"]
        Pods["Pods"]
    end
    
    TestMain --> Framework
    Framework --> KubeConfig
    Framework --> ClientSetup
    Framework --> Namespace
    
    TestMain --> TestLogger
    
    ClientSetup --> CreateGS
    ClientSetup --> WaitForState
    ClientSetup --> SendUDP
    ClientSetup --> CreateAllocation
    ClientSetup --> AssertFleetCondition
    ClientSetup --> CycleAllocations
    
    CreateGS --> GameServers
    WaitForState --> GameServers
    CreateAllocation --> Allocations
    AssertFleetCondition --> Fleets
    
    GameServers --> Pods
```

**Sources:** [test/e2e/framework/framework.go:70-216]()

### Framework Initialization

The E2E framework is initialized with command-line flags:

```go
framework, err := framework.NewFromFlags()
```

Supported flags:

| Flag | Default | Purpose |
|------|---------|---------|
| `--kubeconfig` | `~/.kube/config` | Path to kubeconfig |
| `--gameserver-image` | `us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40` | Test GameServer image |
| `--pullsecret` | `""` | Image pull secret |
| `--stress` | `0` | Stress test level (0-100) |
| `--perf-output` | `""` | Performance statistics output directory |
| `--version` | `""` | Agones version being tested |
| `--namespace` | `""` | Test namespace (for isolation) |
| `--cloud-product` | `"generic"` | Cloud product (`generic`, `gke-autopilot`) |
| `--feature-gates` | `""` | Feature gates to enable |

**Sources:** [test/e2e/framework/framework.go:114-216]()

### Writing E2E Tests

#### Basic GameServer Test

```go
func TestCreateConnect(t *testing.T) {
    t.Parallel()
    gs := framework.DefaultGameServer(framework.Namespace)
    readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, framework.Namespace, gs)
    if err != nil {
        t.Fatalf("Could not get a GameServer ready: %v", err)
    }
    
    assert.Equal(t, len(readyGs.Status.Ports), 1)
    assert.NotEmpty(t, readyGs.Status.Address)
    assert.Equal(t, readyGs.Status.State, agonesv1.GameServerStateReady)
    
    reply, err := framework.SendGameServerUDP(t, readyGs, "Hello World !")
    if err != nil {
        t.Fatalf("Could ping GameServer: %v", err)
    }
    assert.Equal(t, "ACK: Hello World !\n", reply)
}
```

**Sources:** [test/e2e/gameserver_test.go:55-85]()

#### Fleet Scaling Test

```go
func TestFleetScaleUpEditAndScaleDown(t *testing.T) {
    t.Parallel()
    ctx := context.Background()
    
    client := framework.AgonesClient.AgonesV1()
    flt := defaultFleet(framework.Namespace)
    flt.Spec.Replicas = 1
    flt, err := client.Fleets(framework.Namespace).Create(ctx, flt, metav1.CreateOptions{})
    require.NoError(t, err)
    defer client.Fleets(framework.Namespace).Delete(ctx, flt.ObjectMeta.Name, metav1.DeleteOptions{})
    
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(flt.Spec.Replicas))
    
    // Scale up to 3
    const targetScale = 3
    flt = scaleFleetPatch(ctx, t, flt, targetScale)
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(targetScale))
    
    // Allocate one
    gsa := framework.CreateAndApplyAllocation(t, flt)
    framework.AssertFleetCondition(t, flt, func(_ *logrus.Entry, fleet *agonesv1.Fleet) bool {
        return fleet.Status.AllocatedReplicas == 1
    })
    
    // Modify fleet (triggers rolling update)
    flt, err = client.Fleets(framework.Namespace).Get(ctx, flt.ObjectMeta.GetName(), metav1.GetOptions{})
    require.NoError(t, err)
    fltCopy := flt.DeepCopy()
    fltCopy.Spec.Template.Spec.Ports[0].ContainerPort++
    flt, err = client.Fleets(framework.Namespace).Update(ctx, fltCopy, metav1.UpdateOptions{})
    require.NoError(t, err)
    
    // Scale down to 1
    const scaleDownTarget = 1
    flt = scaleFleetPatch(ctx, t, flt, scaleDownTarget)
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(0))
}
```

**Sources:** [test/e2e/fleet_test.go:299-388]()

### Test Helpers

#### CreateGameServerAndWaitUntilReady

Creates a GameServer and waits for it to reach Ready state:

```go
readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, framework.Namespace, gs)
```

This helper:
1. Creates the GameServer resource
2. Polls until state == Ready (with timeout based on cloud product)
3. Validates port count matches spec
4. Returns the ready GameServer or error

**Sources:** [test/e2e/framework/framework.go:218-252]()

#### WaitForGameServerState

Waits for a GameServer to reach a specific state:

```go
gs, err := framework.WaitForGameServerState(t, gs, agonesv1.GameServerStateAllocated, time.Minute)
```

This polls every second, checking if the GameServer has reached the target state or a terminal state.

**Sources:** [test/e2e/framework/framework.go:254-293]()

#### AssertFleetCondition

Asserts that a Fleet meets a condition within a timeout:

```go
framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(5))

// Or custom condition
framework.AssertFleetCondition(t, flt, func(_ *logrus.Entry, fleet *agonesv1.Fleet) bool {
    return fleet.Status.AllocatedReplicas == 3 && fleet.Status.ReadyReplicas == 2
})
```

**Sources:** [test/e2e/framework/framework.go]()

#### CycleAllocations

Repeatedly allocates and deallocates GameServers to simulate production load:

```go
go framework.CycleAllocations(ctx, t, flt, period, allocDuration)
```

This is used to test rolling updates under load.

**Sources:** [test/e2e/framework/framework.go:295-328]()

### Cloud Product-Specific Testing

Tests can skip execution on specific cloud products:

```go
func TestUnhealthyGameServersWithoutFreePorts(t *testing.T) {
    framework.SkipOnCloudProduct(t, "gke-autopilot", "does not support Static PortPolicy")
    // ... test code
}
```

Different cloud products have different timeouts:
- Generic: 5 minutes
- GKE Autopilot: 8 minutes (due to autoscaling)

**Sources:** [test/e2e/framework/framework.go:196-203](), [test/e2e/gameserver_test.go:262-263]()

### Running E2E Tests Locally

```bash
# Run all E2E tests
go test -v ./test/e2e/...

# Run specific test
go test -v ./test/e2e/ -run TestCreateConnect

# Run with custom image
go test -v ./test/e2e/ -gameserver-image=myregistry/gameserver:latest

# Run with feature gates
go test -v ./test/e2e/ -feature-gates="PlayerTracking=true&WasmAutoscaler=true"

# Run with stress test level
go test -v ./test/e2e/ -stress=50

# Run on specific cloud product
go test -v ./test/e2e/ -cloud-product=gke-autopilot
```

**Sources:** [test/e2e/framework/framework.go:146-216]()

### Upgrade Testing

Upgrade tests verify backward compatibility between Agones versions:

```mermaid
graph LR
    BaseVersion["Base Version<br/>(e.g., 1.56.0)"]
    DevVersion["Dev Version<br/>(current commit)"]
    
    BaseVersion -->|"Install"| BaseCluster["Test Cluster<br/>with Base Version"]
    BaseCluster -->|"Create Resources"| Resources["Fleets, GameServers<br/>Allocations"]
    Resources -->|"Upgrade Agones"| DevCluster["Test Cluster<br/>with Dev Version"]
    DevCluster -->|"Verify"| Verification["Resources Still Work<br/>New Features Work"]
```

The upgrade test controller is defined in [test/upgrade/]() and version mappings in [test/upgrade/versionMap.yaml:1-131]().

**Sources:** [test/upgrade/versionMap.yaml:1-131](), [cloudbuild.yaml:286-297]()

### SDK Conformance Testing

SDK conformance tests verify all language SDKs correctly implement the Agones SDK protocol. Each SDK must pass identical tests:

```go
// Go SDK conformance test
func TestSDKConformance(t *testing.T) {
    // Test Ready()
    // Test Allocate()
    // Test Shutdown()
    // Test SetLabel()
    // Test SetAnnotation()
    // Test Health()
    // Test Reserve()
    // Test counters and lists (if feature enabled)
}
```

Conformance tests run in [cloudbuild.yaml:218-226]() with:
```bash
make -j 5 --output-sync=target run-sdk-conformance-tests
```

**Sources:** [cloudbuild.yaml:218-226]()

---

## Test Organization

```mermaid
graph TB
    subgraph "Unit Tests"
        ControllerTest["pkg/gameservers/controller_test.go"]
        APITest["pkg/apis/agones/v1/gameserver_test.go"]
        AllocatorTest["pkg/gameserverallocations/allocator_test.go"]
    end
    
    subgraph "E2E Tests"
        GameServerE2E["test/e2e/gameserver_test.go"]
        FleetE2E["test/e2e/fleet_test.go"]
        AllocationE2E["test/e2e/allocator_test.go"]
        AutoscalerE2E["test/e2e/fleetautoscaler_test.go"]
    end
    
    subgraph "SDK Tests"
        SDKConformance["test/sdk/*/conformance_test"]
        GoSDK["test/sdk/go/"]
        CSharpSDK["test/sdk/csharp/"]
        RustSDK["test/sdk/rust/"]
    end
    
    subgraph "Upgrade Tests"
        UpgradeController["test/upgrade/"]
        VersionMap["test/upgrade/versionMap.yaml"]
    end
    
    CI["Cloud Build CI"]
    
    CI -->|"go test"| ControllerTest
    CI -->|"go test"| APITest
    CI -->|"go test"| AllocatorTest
    
    CI -->|"go test -tags=e2e"| GameServerE2E
    CI -->|"go test -tags=e2e"| FleetE2E
    CI -->|"go test -tags=e2e"| AllocationE2E
    CI -->|"go test -tags=e2e"| AutoscalerE2E
    
    CI -->|"make run-sdk-conformance-tests"| SDKConformance
    SDKConformance --> GoSDK
    SDKConformance --> CSharpSDK
    SDKConformance --> RustSDK
    
    CI -->|"submit-upgrade-test-cloud-build"| UpgradeController
    UpgradeController --> VersionMap
```

**Sources:** [cloudbuild.yaml:205-226](), [cloudbuild.yaml:286-297](), [cloudbuild.yaml:311-376]()

---

# Page: Cloud Build Pipeline

# Cloud Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- cloudbuild.yaml
- install/helm/agones/Chart.yaml
- install/helm/agones/defaultfeaturegates.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/util/runtime/features.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/docs/Guides/feature-stages.md
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes the Cloud Build CI/CD pipeline used to build, test, and validate Agones components. The pipeline is defined in `cloudbuild.yaml` and orchestrates the entire process from code validation through end-to-end testing across multiple Kubernetes versions.

For information about the release process that follows successful CI builds, see [Release Workflow](#8.1). For details about the Makefile build system that Cloud Build invokes, see [Build System](#3.2).

## Pipeline Purpose and Scope

The Cloud Build pipeline serves as Agones' primary continuous integration system. It executes on every pull request and commit to the main branch, performing:

- Code generation validation and linting
- Parallel building of all container images (controller, allocator, extensions, SDK server, ping)
- SDK compilation for all supported languages (Go, Node.js, C#, Rust, Unity)
- Unit and integration test execution
- SDK conformance testing
- End-to-end testing across multiple Kubernetes versions (1.32, 1.33, 1.34)
- Upgrade testing from previous versions
- Artifact publishing to registries

The pipeline ensures code quality, compatibility across Kubernetes versions, and validates feature gate configurations before changes are merged.

**Sources:** [cloudbuild.yaml:1-467](), [build/Makefile:1-100]()

## Pipeline Architecture

The Cloud Build pipeline consists of sequential and parallel stages, with a total timeout of 5 hours (18000s). The pipeline uses a custom build image created at the start to maintain consistency across all build steps.

```mermaid
graph TB
    subgraph "Initialization (Parallel)"
        cancelot["cancelot<br/>Cancel previous builds"]
        docker_version["docker-version<br/>Print Docker info"]
        cache_restore["Cache Restoration<br/>htmltest, cpp-sdk, rust-sdk"]
    end
    
    subgraph "Build Image Setup"
        build_make_docker["build-make-docker<br/>Create make+docker builder"]
        pull_build["pull-build-image<br/>Pull agones-build image"]
        pull_sdk_base["pull-build-sdk-base-image<br/>Pull SDK base image"]
    end
    
    subgraph "Validation & Linting"
        test_gen_sdk["test-gen-all-sdk-grpc<br/>Validate SDK generation"]
        test_gen_crd["test-gen-crd-code<br/>Validate CRD generation"]
        lint["lint<br/>Run golangci-lint & yamllint"]
    end
    
    subgraph "Build Stage (Parallel -j 4)"
        build_images["build-images<br/>Controller, Extensions,<br/>Allocator, Ping, Processor"]
        build_sdks["build-sdks<br/>Node.js, C#, Rust,<br/>Unity, Go SDKs"]
        push_images["push-images<br/>Push to registry"]
    end
    
    subgraph "Testing (Parallel -j 5)"
        unit_tests["tests<br/>Go tests, site tests,<br/>helm-lint"]
        sdk_conformance["sdk-conformance<br/>SDK conformance tests"]
        build_sgs["build-push-simple-game-server<br/>E2E test image"]
    end
    
    subgraph "E2E Orchestration"
        wait_leader["wait-to-become-leader<br/>Queue management (3h timeout)"]
        cancel_orphan["cancel-orphan-e2e-tests<br/>Clean up stale tests"]
        submit_e2e["submit-e2e-test-cloud-build<br/>Spawn parallel E2E tests"]
        submit_upgrade["submit-upgrade-test-cloud-build<br/>Version upgrade tests"]
    end
    
    subgraph "Finalization"
        cache_save["Cache Saving<br/>Save build artifacts"]
        artifact_push["artifact-push<br/>Upload to GCS"]
        cleanup["cleanup-services<br/>Remove old App Engine versions"]
    end
    
    cancelot --> build_make_docker
    docker_version --> build_make_docker
    cache_restore -.-> build_sdks
    
    build_make_docker --> pull_build
    build_make_docker --> pull_sdk_base
    
    pull_build --> test_gen_crd
    pull_sdk_base --> test_gen_sdk
    
    test_gen_crd --> lint
    test_gen_sdk --> lint
    
    lint --> build_images
    lint --> build_sdks
    
    build_images --> push_images
    build_images --> sdk_conformance
    build_sdks --> unit_tests
    
    push_images --> build_sgs
    push_images --> wait_leader
    
    unit_tests --> sdk_conformance
    build_sgs --> submit_e2e
    
    wait_leader --> cancel_orphan
    wait_leader --> submit_upgrade
    cancel_orphan --> submit_e2e
    
    sdk_conformance --> cache_save
    unit_tests --> cache_save
    build_sdks --> artifact_push
    
    style build_images fill:#e8f5e9
    style build_sdks fill:#e8f5e9
    style unit_tests fill:#fff4e1
    style sdk_conformance fill:#fff4e1
    style submit_e2e fill:#ffe1e1
```

The pipeline uses a queue management system via `wait-to-become-leader` to ensure only one build runs E2E tests at a time, preventing resource conflicts on shared test clusters.

**Sources:** [cloudbuild.yaml:18-467]()

## Build Steps and Dependencies

### Initial Setup and Cache Management

The pipeline begins with several parallel initialization steps:

| Step ID | Purpose | Dependencies | Timeout |
|---------|---------|--------------|---------|
| `cancelot` | Cancel previous builds for the same branch | None | Default |
| `docker-version` | Print Docker version for debugging | None | Default |
| `htmltest-restore-cache` | Restore cached htmltest results | None | Default |
| `cpp-sdk-build-restore-cache` | Restore C++ SDK build cache | None | Default |
| `cpp-sdk-conformance-restore-cache` | Restore C++ conformance test cache | None | Default |
| `rust-sdk-build-restore-cache` | Restore Rust SDK build cache | None | Default |

The `cancelot` step executes a script that cancels any ongoing builds for the same branch to save resources:

**Sources:** [cloudbuild.yaml:20-58](), [ci/cancelot.sh]()

### Build Image Creation

The pipeline creates a custom Docker image combining the Cloud Build Docker image with make:

```mermaid
graph LR
    ubuntu["ubuntu<br/>Base image"]
    dockerfile["Generate Dockerfile.build<br/>FROM gcr.io/cloud-builders/docker:24.0.6<br/>RUN apt-get install make"]
    build["build-make-docker<br/>docker build -t make-docker"]
    use["All subsequent steps<br/>Use make-docker image"]
    
    ubuntu --> dockerfile
    dockerfile --> build
    build --> use
```

This `make-docker` image is used as the execution environment for all subsequent Makefile-based steps.

**Sources:** [cloudbuild.yaml:63-72]()

### Code Generation Validation

Two critical validation steps run in parallel to prevent broken merges:

1. **test-gen-all-sdk-grpc** - Validates that SDK gRPC code generation is up-to-date
   - Invokes: `make test-gen-all-sdk-grpc`
   - Ensures proto changes are properly reflected in all SDK implementations
   - Located at: [build/Makefile]() (referenced via includes)

2. **test-gen-crd-code** - Validates CRD code generation
   - Invokes: `make test-gen-crd-code`
   - Ensures CustomResourceDefinition code is current
   - Prevents out-of-sync API definitions

**Sources:** [cloudbuild.yaml:106-122]()

### Linting Stage

The `lint` step runs comprehensive code quality checks:

```bash
make lint
```

This executes:
- `golangci-lint` on Go code with a 15-minute timeout (configurable via `LINT_TIMEOUT`)
- `yamllint` on YAML files
- Runs in the build container with git safe directory configuration

**Sources:** [cloudbuild.yaml:127-134](), [build/Makefile:527-535]()

## Image and SDK Build Process

### Parallel Image Building

The pipeline builds all Agones container images in parallel using `make -j 4 build-images`:

```mermaid
graph TB
    build_images["build-images target<br/>Parallelism: -j 4"]
    
    subgraph "Controller Images"
        controller_amd64["build-controller-image-amd64<br/>cmd/controller/bin/controller.linux.amd64"]
        controller_arm64["build-controller-image-arm64<br/>cmd/controller/bin/controller.linux.arm64"]
    end
    
    subgraph "Extensions Images"
        extensions_amd64["build-extensions-image-amd64<br/>cmd/extensions/bin/extensions.linux.amd64"]
        extensions_arm64["build-extensions-image-arm64<br/>cmd/extensions/bin/extensions.linux.arm64"]
    end
    
    subgraph "SDK Server Images"
        sdk_amd64["build-agones-sdk-image-amd64<br/>cmd/sdk-server/bin/sdk-server.linux.amd64"]
        sdk_arm64["build-agones-sdk-image-arm64<br/>cmd/sdk-server/bin/sdk-server.linux.arm64"]
        sdk_windows["build-agones-sdk-image-windows<br/>Windows ltsc2019, ltsc2022"]
    end
    
    subgraph "Other Images"
        ping["build-ping-image<br/>cmd/ping/bin/ping.linux.{amd64,arm64}"]
        allocator["build-allocator-image<br/>cmd/allocator/bin/allocator.linux.{amd64,arm64}"]
        processor["build-processor-image<br/>cmd/processor/bin/processor.linux.{amd64,arm64}"]
    end
    
    build_images --> controller_amd64
    build_images --> controller_arm64
    build_images --> extensions_amd64
    build_images --> extensions_arm64
    build_images --> sdk_amd64
    build_images --> sdk_arm64
    build_images --> sdk_windows
    build_images --> ping
    build_images --> allocator
    build_images --> processor
```

Each image is built for multiple architectures (amd64, arm64) where applicable. The SDK server additionally supports Windows platforms (ltsc2019, ltsc2022).

**Sources:** [cloudbuild.yaml:157-168](), [build/Makefile:291-292](), [build/Makefile:552-669]()

### SDK Compilation

SDKs are built in parallel using `make -j 4 build-sdks`:

| SDK | Package Manager | Version Sync | Output Location |
|-----|----------------|--------------|-----------------|
| Node.js | npm | [sdks/nodejs/package.json:29]() | `@google-cloud/agones-sdk@1.57.0-dev` |
| C# | NuGet | [sdks/csharp/sdk/csharp-sdk.csproj:16]() | `AgonesSDK@1.57.0-dev` |
| Rust | Cargo | [sdks/rust/Cargo.toml:17]() | `agones@1.57.0-dev` |
| Unity | Unity Package | [sdks/unity/package.json:3]() | `com.googleforgames.agones@1.57.0-dev` |
| Go | Go module | Inline in codebase | `agones.dev/agones/pkg/sdk` |

All SDK versions are kept in sync with the base version defined in [build/Makefile:27]() (`base_version = 1.57.0`).

**Sources:** [cloudbuild.yaml:169-176](), [build/Makefile:27]()

## Testing Strategy

### Unit and Integration Tests

The `tests` target runs multiple test suites in parallel with `make -j 5 test`:

```mermaid
graph TB
    test_target["test target<br/>Parallelism: -j 5"]
    
    test_go["test-go<br/>$(GO_TEST) agones/pkg/...<br/>agones/sdks/...<br/>agones/cmd/..."]
    
    test_scripts["test-build-scripts<br/>$(GO_TEST) agones/build/scripts/..."]
    
    test_sdks["test-sdks<br/>Language-specific SDK tests"]
    
    test_install["test-install-yaml<br/>Validate install.yaml unchanged"]
    
    site_test["site-test<br/>Hugo site build & htmltest"]
    
    helm_lint["helm-lint<br/>Validate Helm charts"]
    
    test_target --> test_go
    test_target --> test_scripts
    test_target --> test_sdks
    test_target --> test_install
    test_target --> site_test
    test_target --> helm_lint
```

The test step uses `gotestsum` when `E2E_USE_GOTESTSUM` is enabled, providing better test output formatting and automatic retry on failures (configured with `--rerun-fails=2`).

**Sources:** [cloudbuild.yaml:205-213](), [build/Makefile:312-323](), [build/Makefile:189-197]()

### SDK Conformance Testing

SDK conformance tests validate that all SDK implementations correctly interact with the SDK Server:

```bash
make -j 5 run-sdk-conformance-tests
```

This runs conformance test suites for each SDK implementation, ensuring consistent behavior across:
- Go SDK
- Node.js SDK
- C# SDK
- Rust SDK
- C++ SDK
- Unity SDK (if applicable)

**Sources:** [cloudbuild.yaml:218-225]()

### End-to-End Test Orchestration

The E2E testing system uses a sophisticated multi-cluster approach to test against multiple Kubernetes versions and cloud products simultaneously:

```mermaid
graph TB
    wait["wait-to-become-leader<br/>Ensure oldest running build<br/>Timeout: 3h (10800s)"]
    
    cancel["cancel-orphan-e2e-tests<br/>Clean up stale test builds"]
    
    submit["submit-e2e-test-cloud-build<br/>Spawn parallel child builds"]
    
    subgraph "Child Builds (Parallel)"
        generic_132["generic-1.32<br/>standard-e2e-test-cluster-1-32<br/>Region: us-west1"]
        generic_133["generic-1.33<br/>standard-e2e-test-cluster-1-33<br/>Region: asia-east1"]
        generic_134["generic-1.34<br/>standard-e2e-test-cluster-1-34<br/>Region: europe-west1"]
        
        autopilot_132["gke-autopilot-1.32<br/>gke-autopilot-e2e-test-cluster-1-32<br/>Region: us-west1"]
        autopilot_133["gke-autopilot-1.33<br/>gke-autopilot-e2e-test-cluster-1-33<br/>Region: asia-east1"]
        autopilot_134["gke-autopilot-1.34<br/>gke-autopilot-e2e-test-cluster-1-34<br/>Region: europe-west1"]
    end
    
    wait --> cancel
    cancel --> submit
    
    submit --> generic_132
    submit --> generic_133
    submit --> generic_134
    submit --> autopilot_132
    submit --> autopilot_133
    submit --> autopilot_134
```

Each child build tests a specific combination of:
- **Cloud Product**: `generic` (standard GKE) or `gke-autopilot`
- **Kubernetes Version**: 1.32, 1.33, or 1.34
- **Region**: Distributed across us-west1, asia-east1, europe-west1

The child builds execute via `ci/e2e-test-cloudbuild.yaml` with substitutions:

| Substitution | Purpose | Example Value |
|-------------|---------|---------------|
| `_FEATURE_WITH_GATE` | Alpha/Beta feature gates to test | `PlayerAllocationFilter=true&WasmAutoscaler=true&...` |
| `_FEATURE_WITHOUT_GATE` | Feature gates to test disabled | (empty for most tests) |
| `_CLOUD_PRODUCT` | Cloud platform type | `generic` or `gke-autopilot` |
| `_TEST_CLUSTER_NAME` | Cluster identifier | `standard-e2e-test-cluster-1-32` |
| `_TEST_CLUSTER_LOCATION` | GCP region | `us-west1` |
| `_GS_TEST_IMAGE` | GameServer test image | `${_REGISTRY}/simple-game-server:${COMMIT_SHA}` |

**Sources:** [cloudbuild.yaml:260-375](), [cloudbuild.yaml:310-372]()

### Feature Gate Testing Matrix

The pipeline tests different feature gate configurations based on Kubernetes version compatibility:

```mermaid
graph TB
    subgraph "Feature Gate Configuration"
        alpha["Alpha Gates (disabled by default)<br/>PlayerAllocationFilter<br/>PlayerTracking<br/>WasmAutoscaler<br/>Example"]
        
        beta["Beta Gates (enabled by default)<br/>CountsAndLists<br/>GKEAutopilotExtendedDurationPods<br/>PortPolicyNone<br/>PortRanges<br/>RollingUpdateFix<br/>ScheduledAutoscaler<br/>SidecarContainers<br/>FleetAutoscaleRequestMetaData"]
        
        stable["Stable Gates (always enabled)<br/>DisableResyncOnSDKServer<br/>AutopilotPassthroughPort"]
    end
    
    subgraph "Test Configurations"
        with_gates["_FEATURE_WITH_GATE<br/>All alpha + inverted beta"]
        without_gates["_FEATURE_WITHOUT_GATE<br/>All gates disabled"]
    end
    
    alpha --> with_gates
    beta --> with_gates
    
    with_gates --> e2e_tests["E2E Test Execution"]
    without_gates --> e2e_tests
```

The feature gate string is defined at [cloudbuild.yaml:325]():
```
featureWithGate="PlayerAllocationFilter=true&FleetAutoscaleRequestMetaData=false&PlayerTracking=true&CountsAndLists=false&..."
```

This inverts beta features to test backward compatibility and validates that alpha features work when explicitly enabled.

**Sources:** [cloudbuild.yaml:323-329](), [pkg/util/runtime/features.go:94-176](), [install/helm/agones/defaultfeaturegates.yaml:1-44]()

### Upgrade Testing

Upgrade tests validate compatibility when upgrading from previous Agones versions:

```bash
./build/e2e_upgrade_test.sh ${_BASE_VERSION} ${PROJECT_ID}
```

The base version is defined via substitution: `_BASE_VERSION: 1.57.0`. Upgrade tests:
- Install the base version on a test cluster
- Deploy GameServers and Fleets
- Upgrade to the current build version
- Validate existing resources continue functioning
- Test new resource creation post-upgrade

The upgrade test controller image is built separately and pushed in step `push-upgrade-test`.

**Sources:** [cloudbuild.yaml:285-296](), [cloudbuild.yaml:445-446](), [test/upgrade/Makefile:1-48]()

## Caching Strategy

The pipeline implements aggressive caching to reduce build times on subsequent runs:

```mermaid
graph LR
    subgraph "Restore Phase (Parallel)"
        htmltest_restore["htmltest-restore-cache<br/>Key: htmltest-0.10.1<br/>Path: site/tmp"]
        cpp_build_restore["cpp-sdk-build-restore-cache<br/>Key: cpp-sdk-build-$(checksum CMakeLists.txt)<br/>Path: sdks/cpp/.build"]
        cpp_conform_restore["cpp-sdk-conformance-restore-cache<br/>Key: cpp-sdk-conformance-$(checksum CMakeLists.txt)<br/>Path: test/sdk/cpp/sdk"]
        rust_restore["rust-sdk-build-restore-cache<br/>Key: rust-sdk-build-$(checksum Cargo.toml)<br/>Path: test/sdk/rust/.cargo<br/>Path: test/sdk/rust/.cargo-targets"]
    end
    
    subgraph "Build/Test Steps"
        build_process["SDK builds<br/>Conformance tests<br/>Site generation"]
    end
    
    subgraph "Save Phase"
        htmltest_save["htmltest-save-cache<br/>Bucket: gs://agones-build-cache"]
        cpp_build_save["cpp-sdk-build-save-cache"]
        cpp_conform_save["cpp-sdk-conformance-save-cache"]
        rust_save["rust-build-save-cache<br/>Flag: --no-clobber"]
    end
    
    htmltest_restore --> build_process
    cpp_build_restore --> build_process
    cpp_conform_restore --> build_process
    rust_restore --> build_process
    
    build_process --> htmltest_save
    build_process --> cpp_build_save
    build_process --> cpp_conform_save
    build_process --> rust_save
```

Cache keys use checksums to invalidate when dependencies change. The Rust cache uses `--no-clobber` to preserve existing cache entries.

**Sources:** [cloudbuild.yaml:36-58](), [cloudbuild.yaml:380-413]()

## Artifact Publishing

### Container Image Registry

Built images are pushed to the Artifact Registry:

```
${_REGISTRY}/<component>:${COMMIT_SHA}
```

Where `_REGISTRY=us-docker.pkg.dev/${PROJECT_ID}/ci` and components include:
- `agones-controller`
- `agones-extensions`
- `agones-sdk`
- `agones-ping`
- `agones-allocator`
- `agones-processor`

Multi-architecture manifests are created using Docker Buildx:

```bash
docker buildx imagetools create --tag $(controller_tag) $(push_controller_manifest)
```

Where `push_controller_manifest` includes:
- `$(controller_amd64_tag)`
- `$(controller_arm64_tag)` (if `WITH_ARM64=1`)

**Sources:** [cloudbuild.yaml:456-462](), [build/Makefile:111-143](), [build/Makefile:568-579]()

### SDK Distribution

SDK packages and binaries are uploaded to Google Cloud Storage:

| Artifact Type | Destination | Files |
|--------------|-------------|-------|
| C++ SDK Archives | `gs://agones-artifacts/cpp-sdk` | `*.tar.gz` |
| SDK Server Binaries | `gs://agones-artifacts/sdk-server` | `agonessdk-server-$(VERSION).zip` |

The SDK server zip contains binaries for:
- `sdk-server.darwin.amd64`
- `sdk-server.darwin.arm64`
- `sdk-server.linux.amd64`
- `sdk-server.linux.arm64`
- `sdk-server.windows.amd64.exe`

**Sources:** [cloudbuild.yaml:418-425](), [build/Makefile:582-584]()

## Build Optimization and Configuration

### Parallelization Strategy

The pipeline uses parallel execution at multiple levels:

| Target | Parallelism | Command | Purpose |
|--------|-------------|---------|---------|
| Image builds | `-j 4` | `make -j 4 build-images` | Build 4 images simultaneously |
| Image pushes | `-j 4` | `make -j 4 push` | Push 4 images simultaneously |
| SDK builds | `-j 4` | `make -j 4 build-sdks` | Build 4 SDKs simultaneously |
| Tests | `-j 5` | `make -j 5 test` | Run 5 test suites simultaneously |
| SDK conformance | `-j 5` | `make -j 5 run-sdk-conformance-tests` | Test 5 SDKs simultaneously |

**Sources:** [cloudbuild.yaml:162-176](), [cloudbuild.yaml:213](), [cloudbuild.yaml:222]()

### Timeout Configuration

Critical timeouts defined in the pipeline:

```yaml
timeout: 18000s  # Global: 5 hours
queueTtl: 259200s  # Queue: 72 hours

# Step-specific timeouts:
push-upgrade-test: 5400s  # 1.5 hours
wait-to-become-leader: 10800s  # 3 hours
```

The global timeout accounts for:
- 3 hours: `wait-to-become-leader` queue time
- 1.5 hours: E2E test execution
- 0.5 hours: All other build/test steps

**Sources:** [cloudbuild.yaml:454-455](), [cloudbuild.yaml:258](), [cloudbuild.yaml:279]()

### Machine Resources

The pipeline uses high-CPU machines to maximize parallelization:

```yaml
options:
  machineType: E2_HIGHCPU_32
  dynamic_substitutions: true
```

This provides 32 vCPUs for parallel build execution, significantly reducing total build time.

**Sources:** [cloudbuild.yaml:464-466]()

### Queue Management

The `wait-to-become-leader` step implements a queueing system to serialize E2E tests:

```bash
# Filter to running builds with tag 'ci'
BUILD_FILTER="status=WORKING AND tags='ci'"
OLDEST=$(gcloud builds list --filter "${BUILD_FILTER}" \
  --format="value(id,startTime)" --sort-by=startTime --limit=1)

# Wait until this build is the oldest
if echo ${OLDEST} | grep -q "${BUILD_ID}"; then
  break  # We're the oldest, proceed with E2E tests
fi
sleep 60
```

This prevents resource contention when multiple PRs trigger builds simultaneously, ensuring stable E2E test results.

**Sources:** [cloudbuild.yaml:260-283]()

### Site Preview Deployment

The pipeline generates and deploys a preview of the documentation site:

```mermaid
graph LR
    site_static["site-static<br/>make site-static-preview<br/>make site-gen-app-yaml"]
    
    deploy["deploy-site-static<br/>gcloud app deploy .app.yaml<br/>--no-promote<br/>--version=$SHORT_SHA"]
    
    preview_url["Preview URL<br/>https://SHORT_SHA-dot-preview-dot-PROJECT.appspot.com"]
    
    site_static --> deploy
    deploy --> preview_url
```

The `--no-promote` flag prevents automatic traffic routing, allowing manual verification before promoting the deployment.

**Sources:** [cloudbuild.yaml:230-244]()

### App Engine Cleanup

To prevent accumulation of old deployments, the pipeline cleans up App Engine versions:

```bash
for service in preview development default; do
  gcloud app versions list --service=$service \
    --filter="traffic_split<1" \
    --sort-by=~last_deployed_time.datetime \
    --format="tableno-heading" \
    | tail -n +50 \
    | xargs gcloud app versions delete --service=$service --quiet
done
```

This retains the 50 most recent versions and deletes older ones to manage storage costs.

**Sources:** [cloudbuild.yaml:430-443]()

## Integration with Release Process

While the Cloud Build pipeline handles continuous integration, the release process involves additional steps managed through Makefile targets:

- `pre-build-release`: Validates examples and deploys documentation ([Release Workflow](#8.1))
- `post-build-release`: Publishes images and Helm charts to production registries
- SDK publishing: Manual steps for npm, NuGet, crates.io

The CI pipeline validates these processes work correctly but does not execute production releases.

**Sources:** [cloudbuild.yaml:1-467](), [build/Makefile:1-100]()

---

# Page: Feature Gates

# Feature Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- cloudbuild.yaml
- install/helm/agones/Chart.yaml
- install/helm/agones/defaultfeaturegates.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/util/runtime/features.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/docs/Guides/feature-stages.md
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



Feature gates provide a mechanism to enable or disable specific Agones functionality during development, testing, and production deployment. They allow features to progress through maturity stages (Alpha, Beta, Stable) with controlled exposure and rollback capabilities.

For information about the maturity stages of features themselves, see the [Feature Stages documentation](https://agones.dev/site/docs/Guides/feature-stages.md). For deployment and configuration of Agones components, see [5.2 Component Configuration](#5.2).

## Overview

The feature gate system in Agones controls the availability of features based on their maturity level. Feature gates are URL-encoded query strings that specify which features to enable or disable, overriding default values for Alpha and Beta features. Stable features are always enabled and cannot be disabled.

Feature gates are configured globally for an Agones installation and affect all control plane components (`agones-controller`, `agones-allocator`, `agones-extensions`) uniformly.

**Sources:** [pkg/util/runtime/features.go:15-26](), [site/content/en/docs/Guides/feature-stages.md:20-26]()

## Feature Stages and Default States

### Feature Gate Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Dev: "New feature development"
    Dev --> Alpha: "Ready for testing"
    Alpha --> Beta: "Stable API, well tested"
    Beta --> Stable: "Production ready"
    Stable --> [*]: "Permanently enabled"
    
    note right of Dev
        - Not in CI
        - Not documented publicly
        - Default: false
    end note
    
    note right of Alpha
        - In CI with featureWithGate
        - Public documentation
        - Default: false
        - Can be buggy
    end note
    
    note right of Beta
        - In CI with featureWithoutGate
        - Default: true
        - Well tested
        - May have breaking changes
    end note
    
    note right of Stable
        - Always enabled
        - Cannot be disabled
        - Feature gate kept for compatibility
    end note
```

**Sources:** [pkg/util/runtime/features.go:96-176](), [site/content/en/docs/Guides/feature-stages.md:57-99]()

### Default Values by Stage

| Stage | Default Enabled | Can Be Disabled | Purpose |
|-------|----------------|-----------------|---------|
| **Dev** | `false` | Yes | In-progress features, not tested in CI |
| **Alpha** | `false` | Yes | Early testing, may be buggy or incomplete |
| **Beta** | `true` | Yes | Well-tested, API may still change |
| **Stable** | `true` | No | Production-ready, permanent features |

**Sources:** [pkg/util/runtime/features.go:96-176](), [install/helm/agones/defaultfeaturegates.yaml:15-44]()

## Configuration

### Helm Chart Configuration

Feature gates are configured in the Agones Helm chart via the `agones.featureGates` parameter. The value is a URL-encoded query string of `key=value` pairs separated by `&`.

```yaml
agones:
  featureGates: "PlayerTracking=true&CountsAndLists=false"
```

The feature gates string is passed to all Agones control plane components via the `--feature-gates` command-line flag.

**Sources:** [install/helm/agones/values.yaml:18](), [build/Makefile:71-76](), [build/Makefile:446-469]()

### Predefined Feature Gate Sets

The build system defines two standard feature gate sets for testing:

| Variable | Purpose | Features |
|----------|---------|----------|
| `BETA_FEATURE_GATES` | All Beta features enabled | `CountsAndLists=true&GKEAutopilotExtendedDurationPods=true&PortPolicyNone=true&PortRanges=true&RollingUpdateFix=true&ScheduledAutoscaler=true&SidecarContainers=true&FleetAutoscaleRequestMetaData=true` |
| `ALPHA_FEATURE_GATES` | All Alpha features enabled | `PlayerAllocationFilter=true&PlayerTracking=true&WasmAutoscaler=true&Example=true` |

**Sources:** [build/Makefile:71-76]()

### Environment Variable Binding

Feature gates can also be configured via environment variables. The runtime package provides binding functions:

- `FeaturesBindFlags()` - Configures Viper to read from `--feature-gates` flag
- `FeaturesBindEnv()` - Binds the `feature-gates` environment variable
- `ParseFeaturesFromEnv()` - Parses feature gates from Viper configuration

**Sources:** [pkg/util/runtime/features.go:194-210]()

## Implementation Architecture

### Core Data Structures

```mermaid
graph TB
    subgraph "Runtime Package (pkg/util/runtime)"
        Feature["type Feature string<br/>Unique identifier"]
        featureDefaults["featureDefaults map[Feature]bool<br/>Default enable/disable state"]
        featureGates["featureGates map[Feature]bool<br/>Runtime state"]
        featureMutex["featureMutex sync.RWMutex<br/>Thread safety"]
    end
    
    subgraph "Feature Constants"
        Stable["Stable Features<br/>FeatureDisableResyncOnSDKServer<br/>FeatureAutopilotPassthroughPort"]
        Beta["Beta Features<br/>FeatureCountsAndLists<br/>FeaturePortPolicyNone<br/>FeatureScheduledAutoscaler<br/>..."]
        Alpha["Alpha Features<br/>FeaturePlayerAllocationFilter<br/>FeaturePlayerTracking<br/>FeatureWasmAutoscaler"]
        Dev["Dev Features<br/>FeatureProcessorAllocator"]
    end
    
    subgraph "API Functions"
        ParseFeatures["ParseFeatures(queryString)<br/>Parse URL query string"]
        FeatureEnabled["FeatureEnabled(feature)<br/>Check if enabled"]
        ReplaceFeatureGates["ReplaceFeatureGates(map)<br/>Testing only"]
    end
    
    featureDefaults --> |"Initialize"| featureGates
    ParseFeatures --> |"Update"| featureGates
    featureGates --> |"Read"| FeatureEnabled
    featureMutex --> |"Protects"| featureGates
    
    Stable --> featureDefaults
    Beta --> featureDefaults
    Alpha --> featureDefaults
    Dev --> featureDefaults
```

**Sources:** [pkg/util/runtime/features.go:27-93](), [pkg/util/runtime/features.go:149-176](), [pkg/util/runtime/features.go:178-189]()

### Feature Gate Definitions

All feature gates are defined as constants in `pkg/util/runtime/features.go`:

```go
const (
    // Stable features
    FeatureDisableResyncOnSDKServer Feature = "DisableResyncOnSDKServer"
    FeatureAutopilotPassthroughPort Feature = "AutopilotPassthroughPort"
    
    // Beta features
    FeatureCountsAndLists Feature = "CountsAndLists"
    FeaturePortPolicyNone Feature = "PortPolicyNone"
    // ...
    
    // Alpha features
    FeaturePlayerAllocationFilter Feature = "PlayerAllocationFilter"
    FeaturePlayerTracking Feature = "PlayerTracking"
    // ...
)
```

The `featureDefaults` map establishes the default enabled/disabled state for each feature:

```go
featureDefaults = map[Feature]bool{
    // Stable - always true, kept for compatibility
    FeatureDisableResyncOnSDKServer: true,
    
    // Beta - enabled by default
    FeatureCountsAndLists: true,
    FeaturePortPolicyNone: true,
    
    // Alpha - disabled by default
    FeaturePlayerAllocationFilter: false,
    FeaturePlayerTracking: false,
}
```

**Sources:** [pkg/util/runtime/features.go:27-93](), [pkg/util/runtime/features.go:149-176]()

### Parsing and Runtime Behavior

```mermaid
sequenceDiagram
    participant Helm as "Helm Install"
    participant Controller as "agones-controller"
    participant Viper as "Viper Config"
    participant Parser as "ParseFeatures()"
    participant Runtime as "featureGates map"
    
    Helm->>Controller: "--feature-gates=PlayerTracking=true&CountsAndLists=false"
    Controller->>Viper: FeaturesBindFlags()
    Controller->>Viper: FeaturesBindEnv()
    Controller->>Parser: ParseFeaturesFromEnv()
    
    Parser->>Parser: url.ParseQuery(queryString)
    Parser->>Runtime: Copy featureDefaults to featureGates
    
    loop For each query parameter
        Parser->>Parser: Validate feature exists in featureDefaults
        Parser->>Runtime: Override with query string value
    end
    
    Parser-->>Controller: Error or success
    
    Note over Runtime: featureGates now contains<br/>merged defaults + overrides
```

**Sources:** [pkg/util/runtime/features.go:194-258]()

## CI/CD Integration

### E2E Test Strategy

The Agones CI/CD pipeline tests features with different gate configurations to ensure backward compatibility and proper feature isolation:

```mermaid
graph LR
    subgraph "CI Pipeline (cloudbuild.yaml)"
        ParentBuild["Parent Build"]
    end
    
    subgraph "E2E Test Matrix"
        direction TB
        
        subgraph "K8s 1.32"
            K32_Generic_With["generic<br/>featureWithGate"]
            K32_Autopilot_With["gke-autopilot<br/>featureWithGate"]
        end
        
        subgraph "K8s 1.33"
            K33_Generic_With["generic<br/>featureWithGate"]
            K33_Autopilot_With["gke-autopilot<br/>featureWithGate"]
        end
        
        subgraph "K8s 1.34"
            K34_Generic_With["generic<br/>featureWithGate"]
            K34_Autopilot_With["gke-autopilot<br/>featureWithGate"]
        end
    end
    
    ParentBuild --> K32_Generic_With
    ParentBuild --> K32_Autopilot_With
    ParentBuild --> K33_Generic_With
    ParentBuild --> K33_Autopilot_With
    ParentBuild --> K34_Generic_With
    ParentBuild --> K34_Autopilot_With
```

The `featureWithGate` configuration inverts the default settings - enabling Alpha features and disabling Beta features:

```yaml
# cloudbuild.yaml:325
featureWithGate: "PlayerAllocationFilter=true&FleetAutoscaleRequestMetaData=false&PlayerTracking=true&CountsAndLists=false&RollingUpdateFix=false&PortRanges=false&PortPolicyNone=false&ScheduledAutoscaler=false&GKEAutopilotExtendedDurationPods=false&SidecarContainers=false&WasmAutoscaler=true&Example=true"
```

This ensures that both enabled and disabled states are tested for all non-stable features.

**Sources:** [cloudbuild.yaml:310-376](), [cloudbuild.yaml:323-326]()

### Makefile Integration

The build system uses feature gates for local testing and E2E test execution:

```bash
# Enable all beta features
make install FEATURE_GATES="$(BETA_FEATURE_GATES)"

# Enable all alpha features
make test-e2e-integration FEATURE_GATES="$(ALPHA_FEATURE_GATES)"
```

**Sources:** [build/Makefile:71-76](), [build/Makefile:339-356]()

## Feature Promotion Process

### From Dev to Alpha

```mermaid
graph TB
    Dev_Code["1. Add Feature Constant<br/>pkg/util/runtime/features.go"]
    Dev_Defaults["2. Add to featureDefaults<br/>Default: false"]
    Dev_Helm["3. Add to defaultfeaturegates.yaml<br/>Default: false"]
    
    Alpha_Makefile["4. Add to ALPHA_FEATURE_GATES<br/>build/Makefile"]
    Alpha_CloudBuild["5. Add to featureWithGate<br/>cloudbuild.yaml (inverted)"]
    Alpha_Docs["6. Add to feature-stages.md<br/>Mark as Alpha"]
    Alpha_Upgrade["7. Add to versionMap.yaml<br/>alphaGates array"]
    
    Dev_Code --> Dev_Defaults
    Dev_Defaults --> Dev_Helm
    Dev_Helm --> Alpha_Makefile
    Alpha_Makefile --> Alpha_CloudBuild
    Alpha_CloudBuild --> Alpha_Docs
    Alpha_Docs --> Alpha_Upgrade
```

**Sources:** [pkg/util/runtime/features.go:100-122]()

### From Alpha to Beta

```mermaid
graph TB
    Beta_Defaults["1. Change featureDefaults<br/>false → true"]
    Beta_Helm["2. Update defaultfeaturegates.yaml<br/>false → true"]
    Beta_Makefile_Remove["3. Remove from ALPHA_FEATURE_GATES"]
    Beta_Makefile_Add["4. Add to BETA_FEATURE_GATES"]
    Beta_CloudBuild["5. Invert in cloudbuild.yaml<br/>featureWithGate"]
    Beta_Docs["6. Update feature-stages.md<br/>Alpha → Beta"]
    Beta_Upgrade["7. Move in versionMap.yaml<br/>alphaGates → betaGates"]
    
    Beta_Defaults --> Beta_Helm
    Beta_Helm --> Beta_Makefile_Remove
    Beta_Makefile_Remove --> Beta_Makefile_Add
    Beta_Makefile_Add --> Beta_CloudBuild
    Beta_CloudBuild --> Beta_Docs
    Beta_Docs --> Beta_Upgrade
```

**Sources:** [pkg/util/runtime/features.go:113-122]()

### From Beta to Stable

When promoting a feature to Stable:

1. Remove all code that checks `FeatureEnabled(feature)`
2. Fold the feature logic to always be enabled
3. Move the feature constant to the "Stable features" section
4. Keep the feature in `featureDefaults` with `true` value for compatibility
5. Remove from `BETA_FEATURE_GATES` in Makefile
6. Remove from E2E test configuration in cloudbuild.yaml
7. Update documentation to mark as Stable
8. Move to "Stable features" section in defaultfeaturegates.yaml

**Sources:** [pkg/util/runtime/features.go:138-147]()

## Current Feature Gates

### Stable Features (Always Enabled)

| Feature Gate | Description | Stable Since |
|-------------|-------------|--------------|
| `DisableResyncOnSDKServer` | Disable resync operations on SDK server | 1.49.0 |
| `AutopilotPassthroughPort` | Support Passthrough port policy on GKE Autopilot | 1.54.0 |

**Sources:** [pkg/util/runtime/features.go:34-38](), [site/content/en/docs/Guides/feature-stages.md:33-34]()

### Beta Features (Enabled by Default)

| Feature Gate | Description | Beta Since |
|-------------|-------------|------------|
| `CountsAndLists` | Generic player tracking with counters and lists | 1.41.0 |
| `GKEAutopilotExtendedDurationPods` | Extended duration pods on GKE Autopilot (1.28+) | 1.44.0 |
| `PortPolicyNone` | Port Policy None support | 1.49.0 |
| `PortRanges` | Multiple dynamic port ranges | 1.49.0 |
| `RollingUpdateFix` | Fleet controller rolling update fixes | 1.50.0 |
| `ScheduledAutoscaler` | Scheduled fleet autoscaling | 1.51.0 |
| `SidecarContainers` | K8s sidecar containers for SDK server | 1.56.0 |
| `FleetAutoscaleRequestMetaData` | Fleet metadata in webhook autoscaler requests | 1.54.0 |

**Sources:** [pkg/util/runtime/features.go:44-68](), [site/content/en/docs/Guides/feature-stages.md:30-43]()

### Alpha Features (Disabled by Default)

| Feature Gate | Description | Alpha Since |
|-------------|-------------|-------------|
| `PlayerAllocationFilter` | GameServer allocation filtering by player capacity | 1.14.0 |
| `PlayerTracking` | Player tracking features | 1.6.0 |
| `WasmAutoscaler` | WebAssembly-based autoscaling | 1.54.0 |

**Sources:** [pkg/util/runtime/features.go:72-80](), [site/content/en/docs/Guides/feature-stages.md:39-44]()

### Dev Features

| Feature Gate | Description |
|-------------|-------------|
| `ProcessorAllocator` | External processor for allocation requests |

**Sources:** [pkg/util/runtime/features.go:85-86]()

## Version Compatibility

Feature gate availability varies by Agones version. The upgrade test system tracks which features are available in each version:

```yaml
# Example from versionMap.yaml
"1.56.0": {
  "alphaGates": ["PlayerAllocationFilter", "PlayerTracking", "WasmAutoscaler"],
  "betaGates": ["CountsAndLists", "GKEAutopilotExtendedDurationPods", "PortPolicyNone", 
                "PortRanges", "RollingUpdateFix", "ScheduledAutoscaler", 
                "FleetAutoscaleRequestMetaData", "SidecarContainers"]
}
```

This mapping is used during upgrade tests to ensure that feature gates are properly handled across version transitions.

**Sources:** [test/upgrade/versionMap.yaml:23-130]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cloudbuild.yaml
- cmd/controller/main.go
- install/helm/agones/defaultfeaturegates.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/runtime/features.go
- site/content/en/docs/Guides/feature-stages.md
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This page documents the End-to-End (E2E) testing infrastructure in Agones, including the test framework, Cloud Build pipeline orchestration, and how to write and run E2E tests. E2E tests verify the complete behavior of Agones components in a real Kubernetes cluster environment.

For information about unit testing individual components, see the Development Guide [#3](#3). For information about SDK conformance testing, see SDK Testing and Conformance [#7.3](#7.3).

---

## E2E Test Architecture Overview

The Agones E2E testing system consists of three main components:

1. **Cloud Build Orchestration**: Manages parallel test execution across multiple Kubernetes versions and cloud products
2. **Go Test Framework**: Provides helper functions and utilities for writing tests
3. **Test Suites**: Organized test files covering different Agones features

### High-Level E2E Test Execution Flow

```mermaid
graph TB
    PR["Pull Request"] --> CloudBuild["Cloud Build Trigger"]
    CloudBuild --> BuildImages["Build Agones Images<br/>cloudbuild.yaml:156-168"]
    BuildImages --> BuildSimpleGS["Build simple-game-server<br/>cloudbuild.yaml:181-190"]
    
    BuildSimpleGS --> WaitLeader["wait-to-become-leader<br/>cloudbuild.yaml:261-283"]
    WaitLeader --> UpgradeTests["submit-upgrade-test-cloud-build<br/>cloudbuild.yaml:286-296"]
    WaitLeader --> CancelOrphans["cancel-orphan-e2e-tests<br/>cloudbuild.yaml:299-308"]
    
    CancelOrphans --> SubmitE2E["submit-e2e-test-cloud-build<br/>cloudbuild.yaml:311-372"]
    
    SubmitE2E --> K8s132["Kubernetes 1.32<br/>generic & gke-autopilot"]
    SubmitE2E --> K8s133["Kubernetes 1.33<br/>generic & gke-autopilot"]
    SubmitE2E --> K8s134["Kubernetes 1.34<br/>generic & gke-autopilot"]
    
    K8s132 --> E2ETests1["E2E Test Suite<br/>ci/e2e-test-cloudbuild.yaml"]
    K8s133 --> E2ETests2["E2E Test Suite<br/>ci/e2e-test-cloudbuild.yaml"]
    K8s134 --> E2ETests3["E2E Test Suite<br/>ci/e2e-test-cloudbuild.yaml"]
    
    E2ETests1 --> Results["Test Results"]
    E2ETests2 --> Results
    E2ETests3 --> Results
```

**Sources:**
- [cloudbuild.yaml:247-376]()
- [cloudbuild.yaml:320-354]()

---

## Cloud Build Pipeline

The Cloud Build pipeline orchestrates E2E test execution in CI/CD. Tests run in parallel across multiple configurations to ensure compatibility.

### Build Leadership and Serialization

To prevent resource conflicts and cluster overload, only one build can run E2E tests at a time. The `wait-to-become-leader` step ensures builds execute E2E tests sequentially:

```mermaid
sequenceDiagram
    participant Build1 as "Build #1<br/>(older)"
    participant Build2 as "Build #2<br/>(newer)"
    participant GCloud as "gcloud builds list"
    
    Build1->>Build1: Start E2E tests
    Build2->>GCloud: Query oldest running build
    GCloud-->>Build2: Build #1 is oldest
    Build2->>Build2: Wait 60s
    
    loop Every 60 seconds
        Build2->>GCloud: Query oldest running build
        GCloud-->>Build2: Build #1 still running
        Build2->>Build2: Continue waiting
    end
    
    Build1->>Build1: Complete E2E tests
    Build2->>GCloud: Query oldest running build
    GCloud-->>Build2: Build #2 is oldest (we are leader)
    Build2->>Build2: Start E2E tests
```

**Sources:**
- [cloudbuild.yaml:260-283]()

### Kubernetes Version and Cloud Product Matrix

E2E tests run against multiple Kubernetes versions and cloud products in parallel:

| Kubernetes Version | Cloud Products | Region | Feature Gates |
|-------------------|----------------|--------|---------------|
| 1.32 | generic, gke-autopilot | us-west1 | Version-specific gates |
| 1.33 | generic, gke-autopilot | asia-east1 | Version-specific gates |
| 1.34 | generic, gke-autopilot | europe-west1 | Version-specific gates |

The test submission creates child builds for each combination:

```bash
cloudProducts=("generic" "gke-autopilot")
versionsAndRegions=( [1.32]=us-west1 [1.33]=asia-east1 [1.34]=europe-west1 )

for cloudProduct in ${cloudProducts[@]}
do
  for version in "${!versionsAndRegions[@]}"
  do
    # Submit child E2E test build
    gcloud builds submit --config=./ci/e2e-test-cloudbuild.yaml \
      --substitutions _CLOUD_PRODUCT=$cloudProduct,_TEST_CLUSTER_NAME=$testCluster,...
  done
done
```

**Sources:**
- [cloudbuild.yaml:320-354]()
- [cloudbuild.yaml:348-350]()

### Feature Gate Configuration

Feature gates control which alpha and beta features are enabled during testing:

```yaml
# Keep in sync with the inverse of 'alpha' and 'beta' features in
# pkg/util/runtime/features.go:featureDefaults
featureWithGate="PlayerAllocationFilter=true&FleetAutoscaleRequestMetaData=false&PlayerTracking=true&CountsAndLists=false&RollingUpdateFix=false&PortRanges=false&PortPolicyNone=false&ScheduledAutoscaler=false&GKEAutopilotExtendedDurationPods=false&SidecarContainers=false&WasmAutoscaler=true&Example=true"
```

**Sources:**
- [cloudbuild.yaml:323-329]()
- [pkg/util/runtime/features.go:96-176]()

---

## E2E Test Framework

The E2E test framework is implemented in `test/e2e/framework/framework.go` and provides utilities for creating, managing, and validating Agones resources.

### Framework Structure

```mermaid
graph TB
    subgraph "Framework Initialization"
        Flags["Command-Line Flags<br/>--kubeconfig<br/>--gameserver-image<br/>--cloud-product<br/>--feature-gates"] --> NewFromFlags["NewFromFlags()<br/>framework.go:146-216"]
        NewFromFlags --> Framework["Framework struct<br/>framework.go:71-82"]
    end
    
    subgraph "Framework Components"
        Framework --> KubeClient["kubernetes.Interface<br/>KubeClient"]
        Framework --> AgonesClient["versioned.Interface<br/>AgonesClient"]
        Framework --> Config["Configuration<br/>GameServerImage<br/>StressTestLevel<br/>CloudProduct<br/>WaitForState"]
    end
    
    subgraph "Helper Functions"
        Framework --> CreateGS["CreateGameServerAndWaitUntilReady()<br/>framework.go:218-252"]
        Framework --> WaitState["WaitForGameServerState()<br/>framework.go:254-293"]
        Framework --> CycleAlloc["CycleAllocations()<br/>framework.go:295-340"]
        Framework --> SendUDP["SendGameServerUDP()<br/>framework.go:342-400"]
    end
    
    CreateGS --> Poll["wait.PollUntilContextTimeout<br/>Kubernetes polling"]
    WaitState --> Poll
```

**Sources:**
- [test/e2e/framework/framework.go:70-82]()
- [test/e2e/framework/framework.go:146-216]()

### Framework Initialization

The framework is initialized from command-line flags or environment variables:

| Flag | Environment Variable | Default | Description |
|------|---------------------|---------|-------------|
| `--kubeconfig` | `KUBECONFIG` | `~/.kube/config` | Path to kubeconfig file |
| `--gameserver-image` | `GAMESERVER_IMAGE` | `us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40` | Image for test GameServers |
| `--cloud-product` | `CLOUD_PRODUCT` | `generic` | Cloud product type (`generic`, `gke-autopilot`) |
| `--namespace` | `NAMESPACE` | (generated) | Namespace for test isolation |
| `--stress` | `STRESS` | `0` | Stress test level (0-100) |
| `--feature-gates` | `FEATURE_GATES` | (empty) | Feature gate configuration |

**Sources:**
- [test/e2e/framework/framework.go:114-123]()
- [test/e2e/framework/framework.go:153-183]()

### Key Helper Functions

#### CreateGameServerAndWaitUntilReady()

Creates a GameServer and waits for it to reach the Ready state:

```go
func (f *Framework) CreateGameServerAndWaitUntilReady(t *testing.T, ns string, gs *agonesv1.GameServer) (*agonesv1.GameServer, error)
```

This function:
1. Creates the GameServer in the specified namespace
2. Waits for the state to become `Ready` (default timeout: 5 minutes)
3. Validates that the expected number of ports are allocated
4. Returns the ready GameServer or an error

**Sources:**
- [test/e2e/framework/framework.go:218-252]()

#### WaitForGameServerState()

Waits for a GameServer to reach a specific state:

```go
func (f *Framework) WaitForGameServerState(t *testing.T, gs *agonesv1.GameServer, state agonesv1.GameServerState, timeout time.Duration) (*agonesv1.GameServer, error)
```

Uses `wait.PollUntilContextTimeout` to poll the GameServer status every second until:
- The desired state is reached (success)
- A terminal state is reached (error)
- The timeout expires (error)

**Sources:**
- [test/e2e/framework/framework.go:254-293]()

---

## Writing E2E Tests

E2E tests are organized by component in the `test/e2e/` directory. Tests use the standard Go testing framework with the Agones E2E framework helpers.

### Test File Organization

```
test/e2e/
├── framework/          # Test framework utilities
│   └── framework.go
├── gameserver_test.go  # GameServer tests
├── fleet_test.go       # Fleet tests
├── allocation_test.go  # Allocation tests
├── autoscaler_test.go  # FleetAutoscaler tests
└── ...
```

### Basic Test Structure

```go
func TestFeatureName(t *testing.T) {
    t.Parallel()  // Enable parallel execution
    ctx := context.Background()
    
    // Create test resource
    gs := framework.DefaultGameServer(framework.Namespace)
    gs.Spec.Ports[0].ContainerPort = 7777
    
    // Create and wait for Ready
    readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, framework.Namespace, gs)
    if err != nil {
        t.Fatalf("Could not get a GameServer ready: %v", err)
    }
    
    // Test behavior
    reply, err := framework.SendGameServerUDP(t, readyGs, "TEST_MESSAGE")
    assert.Equal(t, "ACK: TEST_MESSAGE\n", reply)
    
    // Cleanup
    defer framework.AgonesClient.AgonesV1().GameServers(framework.Namespace).Delete(ctx, readyGs.ObjectMeta.Name, metav1.DeleteOptions{})
}
```

**Sources:**
- [test/e2e/gameserver_test.go:55-85]()

### Example: Testing GameServer Lifecycle

The `TestCreateConnect` test demonstrates basic GameServer creation and connectivity:

1. **Create GameServer**: Uses `framework.DefaultGameServer()` to create a basic GameServer
2. **Wait for Ready**: Calls `CreateGameServerAndWaitUntilReady()` to wait for the Ready state
3. **Validate Status**: Checks that ports, addresses, and node name are populated
4. **Test Connectivity**: Sends a UDP packet to the GameServer and validates the response

**Sources:**
- [test/e2e/gameserver_test.go:55-85]()

### Example: Testing Fleet Rolling Updates

The `TestFleetRollingUpdate` test validates rolling update behavior with different configurations:

```mermaid
sequenceDiagram
    participant Test
    participant Fleet
    participant GSSet1 as "GameServerSet (old)"
    participant GSSet2 as "GameServerSet (new)"
    participant GS as "GameServers"
    
    Test->>Fleet: Create Fleet with replicas=8
    Fleet->>GSSet1: Create initial GameServerSet
    GSSet1->>GS: Create 8 GameServers
    Test->>Test: Wait for 8 Ready GameServers
    
    Test->>Fleet: Update Fleet (change containerPort)
    Fleet->>GSSet2: Create new GameServerSet
    
    loop Rolling Update
        GSSet2->>GS: Create new GameServers (respecting maxSurge)
        Test->>Test: Verify total <= replicas + maxSurge + maxUnavailable
        GSSet1->>GS: Delete old GameServers (respecting maxUnavailable)
    end
    
    Test->>Test: Wait for all GameServers in new GSSet
    Test->>Test: Verify old GSSet deleted
```

The test validates:
- MaxSurge and MaxUnavailable parameters are respected
- Total GameServer count never exceeds `replicas + maxSurge + maxUnavailable`
- Old GameServerSet is deleted after rolling update completes

**Sources:**
- [test/e2e/fleet_test.go:393-550]()
- [test/e2e/fleet_test.go:516-549]()

---

## Running E2E Tests

### Running Locally

To run E2E tests locally against a Minikube or Kind cluster:

```bash
# Set up test cluster
make minikube-test-cluster

# Run all E2E tests
make test-e2e

# Run specific test
go test -v ./test/e2e -run TestCreateConnect \
  --gameserver-image=us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40 \
  --kubeconfig=$HOME/.kube/config \
  --namespace=default
```

### Running in Cloud Build

E2E tests run automatically in Cloud Build on every PR. The process:

1. **Build Phase**: Builds Agones images and `simple-game-server` test image
2. **Wait for Leadership**: Only one build runs E2E tests at a time
3. **Submit Child Builds**: Submits parallel E2E test builds for each k8s version/cloud product
4. **Execute Tests**: Each child build runs the full E2E test suite
5. **Aggregate Results**: Parent build waits for all child builds to complete

**Sources:**
- [cloudbuild.yaml:247-376]()

### Test Execution Timeline

A typical E2E test run in Cloud Build:

```
00:00 - Build starts
00:05 - Build images complete
00:10 - simple-game-server build complete
00:15 - Become build leader
00:16 - Cancel orphan E2E tests
00:17 - Submit 6 child E2E builds (3 k8s versions × 2 cloud products)
00:18 - Child builds start in parallel
00:45 - Child builds complete (~30 minutes each)
00:46 - Parent build completes
```

**Sources:**
- [cloudbuild.yaml:260-283]()
- [cloudbuild.yaml:310-372]()

---

## Feature Gates in E2E Testing

Feature gates control which alpha and beta features are enabled during testing. The system ensures:
1. **Alpha features** are tested with the gate explicitly enabled
2. **Beta features** are tested with the gate in its default state (enabled)
3. **Stable features** are always enabled and cannot be disabled

### Feature Gate Configuration Flow

```mermaid
graph TB
    subgraph "Feature Definition"
        FeatureGo["pkg/util/runtime/features.go<br/>featureDefaults map<br/>lines 149-176"] --> AlphaFeatures["Alpha Features<br/>(default: false)"]
        FeatureGo --> BetaFeatures["Beta Features<br/>(default: true)"]
        FeatureGo --> StableFeatures["Stable Features<br/>(always: true)"]
    end
    
    subgraph "E2E Test Configuration"
        CloudBuild["cloudbuild.yaml:323-329<br/>featureWithGate string"] --> ParseFeatures["runtime.ParseFeatures()<br/>features.go:212-245"]
        ParseFeatures --> FeatureGates["featureGates map<br/>runtime.FeatureEnabled()"]
    end
    
    subgraph "Test Execution"
        FeatureGates --> SkipTest["Test Skip Logic<br/>runtime.FeatureEnabled(feature)"]
        SkipTest --> RunTest["Execute Test"]
        SkipTest --> SkipExecution["Skip Test<br/>t.SkipNow()"]
    end
    
    AlphaFeatures --> CloudBuild
    BetaFeatures --> CloudBuild
```

**Sources:**
- [pkg/util/runtime/features.go:149-176]()
- [cloudbuild.yaml:323-329]()
- [pkg/util/runtime/features.go:212-245]()

### Feature Gate Synchronization

Feature gates are kept in sync across multiple locations:

1. **Code Defaults**: `pkg/util/runtime/features.go:featureDefaults`
2. **Helm Defaults**: `install/helm/agones/defaultfeaturegates.yaml`
3. **Build Configuration**: `build/Makefile` (ALPHA_FEATURE_GATES, BETA_FEATURE_GATES)
4. **E2E Configuration**: `cloudbuild.yaml:featureWithGate`
5. **Documentation**: `site/content/en/docs/Guides/feature-stages.md`
6. **Upgrade Tests**: `test/upgrade/versionMap.yaml`

**Sources:**
- [pkg/util/runtime/features.go:96-176]()
- [install/helm/agones/defaultfeaturegates.yaml:15-44]()
- [site/content/en/docs/Guides/feature-stages.md:20-45]()
- [test/upgrade/versionMap.yaml:23-130]()

### Conditional Test Execution

Tests can skip execution based on feature gates or cloud product:

```go
func TestSidecarContainersFeature(t *testing.T) {
    if !runtime.FeatureEnabled(runtime.FeatureSidecarContainers) {
        t.SkipNow()
    }
    // Test logic
}

func TestGKEAutopilotFeature(t *testing.T) {
    framework.SkipOnCloudProduct(t, "gke-autopilot", "does not support Static PortPolicy")
    // Test logic
}
```

**Sources:**
- [test/e2e/gameserver_test.go:261-265]()
- [test/e2e/gameserver_test.go:328-330]()

---

## Test Categories

E2E tests are organized by component and functionality:

### GameServer Tests

Test basic GameServer lifecycle, health checks, SDK integration, and state transitions.

**Key Test Files:**
- [test/e2e/gameserver_test.go]()

**Example Tests:**
- `TestCreateConnect`: Basic creation and UDP connectivity
- `TestSDKSetLabel`: SDK label/annotation setting
- `TestHealthCheckDisable`: Health check configuration
- `TestGameServerUnhealthyAfterHealthCheckFail`: Unhealthy state transition
- `TestGameServerReserve`: Reserved state handling
- `TestGameServerShutdown`: Shutdown and cleanup

**Sources:**
- [test/e2e/gameserver_test.go:55-85]()
- [test/e2e/gameserver_test.go:139-168]()
- [test/e2e/gameserver_test.go:241-259]()

### Fleet Tests

Test Fleet scaling, rolling updates, allocation integration, and scheduling strategies.

**Key Test Files:**
- [test/e2e/fleet_test.go]()

**Example Tests:**
- `TestFleetScaleUpEditAndScaleDown`: Scaling with configuration changes
- `TestFleetRollingUpdate`: Rolling update with maxSurge/maxUnavailable
- `TestFleetAllocation`: Allocation from Fleet
- `TestFleetRecreateGameServers`: Recreate deployment strategy

**Sources:**
- [test/e2e/fleet_test.go:299-389]()
- [test/e2e/fleet_test.go:393-550]()

### Allocation Tests

Test GameServerAllocation, multi-cluster allocation, selectors, and priorities.

**Key Test Files:**
- `test/e2e/allocator_test.go`

**Example Tests:**
- Multi-cluster allocation with priorities
- Counter and List-based allocation
- Player capacity allocation filtering
- Allocation with required/preferred selectors

**Sources:**
- References to allocator_test.go patterns in the codebase

### FleetAutoscaler Tests

Test autoscaling policies including Buffer, Counter, List, Webhook, Schedule, Chain, and Wasm policies.

**Key Test Files:**
- `test/e2e/autoscaler_test.go`

**Example Tests:**
- Buffer policy autoscaling
- Counter-based autoscaling
- Scheduled autoscaling
- Webhook autoscaler integration

---

## Test Best Practices

### 1. Use t.Parallel() for Independent Tests

```go
func TestIndependentFeature(t *testing.T) {
    t.Parallel()  // Enables parallel execution
    // Test logic
}
```

Most E2E tests can run in parallel as they use isolated namespaces.

### 2. Always Clean Up Resources

```go
defer framework.AgonesClient.AgonesV1().GameServers(ns).Delete(ctx, gs.Name, metav1.DeleteOptions{})
```

Use defer to ensure resources are cleaned up even if the test fails.

### 3. Use Framework Helpers

```go
// Good: Uses framework helper
readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, ns, gs)

// Avoid: Manual polling
gs, _ := client.Create(ctx, gs, metav1.CreateOptions{})
for { /* manual polling */ }
```

Framework helpers include proper timeouts, logging, and error handling.

### 4. Validate Multiple Aspects

```go
assert.Equal(t, agonesv1.GameServerStateReady, gs.Status.State)
assert.NotEmpty(t, gs.Status.Address)
assert.NotEmpty(t, gs.Status.Ports[0].Port)
assert.NotEmpty(t, gs.Status.NodeName)
```

Comprehensive validation catches regressions in multiple areas.

### 5. Use Cloud Product Guards

```go
framework.SkipOnCloudProduct(t, "gke-autopilot", "does not support Static PortPolicy")
```

Skip tests that don't apply to specific cloud products.

**Sources:**
- [test/e2e/gameserver_test.go:56]()
- [test/e2e/gameserver_test.go:658]()
- [test/e2e/gameserver_test.go:55-85]()

---

## Debugging E2E Test Failures

### Viewing Test Logs in Cloud Build

1. Navigate to the Cloud Build history
2. Find the failed build
3. Check the "submit-e2e-test-cloud-build" step
4. Click on child builds to view individual test logs

### Common Failure Patterns

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| Timeout waiting for Ready | Pod scheduling issues, image pull failures | Check pod events and logs |
| Port allocation failures | Port range exhausted | Verify minPort/maxPort configuration |
| Flaky test failures | Race conditions, timing issues | Add proper wait conditions |
| Feature gate errors | Mismatched feature gate configuration | Verify feature gate sync across files |

### Local Debugging

```bash
# Run single test with verbose output
go test -v ./test/e2e -run TestCreateConnect

# Run with custom timeout
go test -v ./test/e2e -run TestFleetRollingUpdate -timeout 30m

# Enable feature gate for local testing
go test -v ./test/e2e -run TestCountersAndLists --feature-gates "CountsAndLists=true"
```

**Sources:**
- [test/e2e/framework/framework.go:146-216]()

---

# Page: Deployment and Installation

# Deployment and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go

</details>



This document covers the installation of Agones on Kubernetes clusters, including prerequisites, installation methods, and the resulting system architecture. For detailed Helm configuration options, see [Helm Installation](#5.1). For component-specific configuration, see [Component Configuration](#5.2). For production deployment considerations, see [High Availability and Scaling](#5.3).

## Purpose and Scope

This page explains how to deploy Agones to a Kubernetes cluster using either Helm charts or raw YAML manifests. It covers the installation process, the components that get deployed, namespace organization, and verification steps. The guide assumes you have a supported Kubernetes cluster and basic familiarity with `kubectl` and Helm.

## Prerequisites

Agones requires the following to install:

| Requirement | Specification |
|-------------|---------------|
| **Kubernetes Cluster** | Version 1.32, 1.33, or 1.34 (see supported versions) |
| **Helm** | Version 3.2.3 or higher (for Helm installation) |
| **kubectl** | Configured with cluster access |
| **Cluster Access** | Sufficient permissions to create namespaces, CRDs, and cluster-level resources |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:9-12](), [CHANGELOG.md:88]()

## Installation Methods

Agones can be installed using two primary methods:

### Helm Chart Installation

The recommended installation method uses the official Helm chart:

```bash
helm repo add agones https://agones.dev/chart/stable
helm repo update
helm install my-release --namespace agones-system --create-namespace agones/agones
```

This installs Agones version `1.57.0-dev` (current development version) from the chart repository. The Helm chart handles:
- CRD installation and lifecycle management
- Service account and RBAC setup
- TLS certificate generation for webhooks
- Component deployment with default configurations

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:18-24](), [install/helm/agones/Chart.yaml:18-19]()

### YAML Manifest Installation

Alternatively, install using pre-generated YAML manifests:

```bash
kubectl apply -f https://github.com/googleforgames/agones/releases/download/v1.57.0-dev/install.yaml
```

The raw manifest at [install/yaml/install.yaml]() contains all necessary resources but provides less flexibility than Helm for configuration customization.

**Sources:** [install/yaml/install.yaml:1-10]()

### Makefile-Based Installation (Development)

For development workflows, the Makefile provides an `install` target:

```bash
make install REGISTRY=<registry> VERSION=<version>
```

This target invokes `helm upgrade --install` with development-specific settings such as:
- `IMAGE_PULL_POLICY="Always"`
- `ALWAYS_PULL_SIDECAR=true`
- `LOG_LEVEL="debug"`
- Feature gates enabled via `ALPHA_FEATURE_GATES`

**Sources:** [build/Makefile:439-473]()

## Installation Flow

```mermaid
graph TB
    subgraph "User Actions"
        HelmRepo["helm repo add agones"]
        HelmInstall["helm install my-release agones/agones"]
        YAMLApply["kubectl apply -f install.yaml"]
    end
    
    subgraph "Pre-Installation"
        CreateNS["Create agones-system namespace"]
        GenCerts["Generate TLS Certificates<br/>(if agones.controller.generateTLS=true)"]
    end
    
    subgraph "CRD Installation"
        InstallFleetCRD["Fleet CRD<br/>fleets.agones.dev"]
        InstallGSCRD["GameServer CRD<br/>gameservers.agones.dev"]
        InstallGSSCRD["GameServerSet CRD<br/>gameserversets.agones.dev"]
        InstallFASCRD["FleetAutoscaler CRD<br/>fleetautoscalers.autoscaling.agones.dev"]
        InstallGSACRD["GameServerAllocation CRD<br/>gameserverallocations.allocation.agones.dev"]
        InstallGSAPCRD["GameServerAllocationPolicy CRD<br/>gameserverallocationpolicies.multicluster.agones.dev"]
    end
    
    subgraph "RBAC Setup"
        CreateSA["ServiceAccounts:<br/>agones-controller, agones-allocator,<br/>agones-sdk"]
        CreateCR["ClusterRoles & ClusterRoleBindings"]
    end
    
    subgraph "Component Deployment"
        DeployController["Deployment: agones-controller<br/>(replicas=2)"]
        DeployExtensions["Deployment: agones-extensions<br/>(replicas=2)"]
        DeployAllocator["Deployment: agones-allocator<br/>(replicas=3)"]
        DeployPing["Deployment: agones-ping<br/>(replicas=2)"]
    end
    
    subgraph "Services & Networking"
        ControllerSvc["Service: agones-controller-service<br/>(Webhooks)"]
        AllocatorSvc["Service: agones-allocator<br/>(LoadBalancer)"]
        PingSvc["Services: agones-ping-http/udp<br/>(LoadBalancer)"]
    end
    
    subgraph "Additional Resources"
        PriorityClass["PriorityClass: agones-system"]
        PDB["PodDisruptionBudgets"]
        Secrets["Secrets: TLS certs, allocator-client-ca"]
    end
    
    HelmInstall --> CreateNS
    YAMLApply --> CreateNS
    
    CreateNS --> GenCerts
    GenCerts --> InstallFleetCRD
    
    InstallFleetCRD --> InstallGSCRD
    InstallGSCRD --> InstallGSSCRD
    InstallGSSCRD --> InstallFASCRD
    InstallFASCRD --> InstallGSACRD
    InstallGSACRD --> InstallGSAPCRD
    
    InstallGSAPCRD --> CreateSA
    CreateSA --> CreateCR
    CreateCR --> PriorityClass
    PriorityClass --> Secrets
    
    Secrets --> DeployController
    Secrets --> DeployExtensions
    Secrets --> DeployAllocator
    Secrets --> DeployPing
    
    DeployController --> ControllerSvc
    DeployExtensions --> ControllerSvc
    DeployAllocator --> AllocatorSvc
    DeployPing --> PingSvc
    
    DeployController --> PDB
    DeployExtensions --> PDB
```

**Sources:** [install/helm/agones/templates/controller.yaml:19-44](), [install/helm/agones/templates/service/allocation.yaml:144-167](), [install/yaml/install.yaml:1-52]()

## Deployed Architecture

Upon successful installation, Agones deploys the following components to the `agones-system` namespace:

```mermaid
graph TB
    subgraph "agones-system namespace"
        subgraph "Control Plane Deployments"
            Controller["agones-controller<br/>Deployment<br/>Replicas: 2<br/>Image: agones-controller:1.57.0-dev"]
            Extensions["agones-extensions<br/>Deployment<br/>Replicas: 2<br/>Image: agones-extensions:1.57.0-dev"]
            Allocator["agones-allocator<br/>Deployment<br/>Replicas: 3<br/>Image: agones-allocator:1.57.0-dev"]
            Ping["agones-ping<br/>Deployment<br/>Replicas: 2<br/>Image: agones-ping:1.57.0-dev"]
        end
        
        subgraph "Services"
            ControllerSvc["agones-controller-service<br/>ClusterIP<br/>Port 443 (webhooks)"]
            AllocatorSvc["agones-allocator<br/>LoadBalancer<br/>Port 443 (gRPC/HTTPS)"]
            AllocatorMetricsSvc["agones-allocator-metrics-service<br/>ClusterIP<br/>Port 8080"]
            PingHTTP["agones-ping-http-service<br/>LoadBalancer<br/>Port 80"]
            PingUDP["agones-ping-udp-service<br/>LoadBalancer<br/>Port 50000 (UDP)"]
        end
        
        subgraph "ServiceAccounts"
            ControllerSA["agones-controller"]
            AllocatorSA["agones-allocator"]
        end
        
        subgraph "Secrets"
            ManualCert["agones-manual-cert<br/>(Webhook TLS)"]
            AllocatorTLS["allocator-tls<br/>(Allocator server cert)"]
            AllocatorClientCA["allocator-client-ca<br/>(Client CA for mTLS)"]
            AllocatorTLSCA["allocator-tls-ca<br/>(Server CA)"]
        end
        
        subgraph "PodDisruptionBudgets"
            ControllerPDB["agones-controller-pdb<br/>minAvailable: 1"]
            ExtensionsPDB["agones-extensions-pdb<br/>minAvailable: 1"]
        end
    end
    
    subgraph "default namespace"
        SDKSA["agones-sdk<br/>ServiceAccount"]
        GSPod["GameServer Pods<br/>(User workload)"]
    end
    
    subgraph "Cluster-Scope Resources"
        PriorityClassRes["PriorityClass<br/>agones-system<br/>value: 1000000"]
        CRDs["CustomResourceDefinitions<br/>Fleet, GameServer, GameServerSet,<br/>FleetAutoscaler, GameServerAllocation,<br/>GameServerAllocationPolicy"]
        ClusterRoles["ClusterRoles & Bindings<br/>agones-controller, agones-allocator,<br/>agones-sdk"]
        APIService["APIService<br/>v1.allocation.agones.dev"]
        Webhooks["MutatingWebhookConfiguration<br/>ValidatingWebhookConfiguration"]
    end
    
    Controller --> ControllerSA
    Extensions --> ControllerSA
    Allocator --> AllocatorSA
    
    Controller --> ControllerSvc
    Extensions --> ControllerSvc
    Allocator --> AllocatorSvc
    Allocator --> AllocatorMetricsSvc
    Ping --> PingHTTP
    Ping --> PingUDP
    
    Controller --> ManualCert
    Extensions --> ManualCert
    Allocator --> AllocatorTLS
    Allocator --> AllocatorClientCA
    Allocator --> AllocatorTLSCA
    
    Controller -.->|manages| GSPod
    GSPod --> SDKSA
    
    ControllerSA -.->|uses| ClusterRoles
    AllocatorSA -.->|uses| ClusterRoles
    SDKSA -.->|uses| ClusterRoles
    
    Controller -.->|reconciles| CRDs
    Extensions -.->|validates| Webhooks
    Allocator -.->|serves| APIService
```

**Sources:** [install/yaml/install.yaml:11-52](), [install/helm/agones/templates/controller.yaml](), [install/helm/agones/templates/extensions-deployment.yaml](), [install/helm/agones/templates/service/allocation.yaml](), [install/helm/agones/values.yaml:58-220]()

## Component Responsibilities

| Component | Purpose | Default Replicas | Ports |
|-----------|---------|------------------|-------|
| `agones-controller` | Manages GameServer, Fleet, GameServerSet lifecycle; handles reconciliation loops | 2 | 8080 (HTTP metrics), 8081 (webhooks) |
| `agones-extensions` | Hosts validating/mutating webhooks for CRD validation; serves Allocation API extension | 2 | 8080 (HTTP), 8081 (webhooks) |
| `agones-allocator` | Processes GameServerAllocation requests; handles multi-cluster allocation | 3 | 8443 (gRPC/HTTPS), 8080 (metrics) |
| `agones-ping` | Health check service for testing cluster connectivity | 2 | 8080 (HTTP), 8080 (UDP) |

**Sources:** [install/helm/agones/values.yaml:58-218](), [install/helm/agones/templates/controller.yaml:109-111](), [install/helm/agones/templates/extensions-deployment.yaml:108-110](), [install/helm/agones/templates/service/allocation.yaml:239-241]()

## Namespace Organization

Agones uses a multi-namespace architecture:

```mermaid
graph LR
    subgraph "agones-system namespace"
        ControlPlane["Control Plane Components<br/>controller, extensions,<br/>allocator, ping"]
        Secrets["TLS Secrets & Certificates"]
    end
    
    subgraph "default namespace (configurable)"
        SDKServiceAccount["agones-sdk ServiceAccount"]
        GameServers["GameServer Pods<br/>(game workload + SDK sidecar)"]
    end
    
    subgraph "custom-game-namespace (optional)"
        SDKServiceAccount2["agones-sdk ServiceAccount"]
        GameServers2["GameServer Pods"]
    end
    
    ControlPlane -.->|watches & manages| GameServers
    ControlPlane -.->|watches & manages| GameServers2
    
    GameServers --> SDKServiceAccount
    GameServers2 --> SDKServiceAccount2
```

The `agones-system` namespace contains all control plane components, while GameServers can be deployed in one or more game server namespaces (default is `default`). Each game server namespace requires its own `agones-sdk` ServiceAccount for SDK sidecar authentication.

To configure additional namespaces during installation:

```bash
helm install my-release agones/agones \
  --set "gameservers.namespaces={default,xbox,ps4}" \
  --namespace agones-system
```

**Note:** Namespaces must be created before installation.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:49-70](), [install/helm/agones/values.yaml:347-349](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:15-31]()

## Service Accounts and RBAC

Agones creates three primary service accounts with cluster-scoped permissions:

### agones-controller ServiceAccount

Located in `agones-system` namespace. Permissions include:
- Create/update/delete Pods
- Manage GameServer, Fleet, GameServerSet custom resources
- Update status subresources for Fleets and GameServerSets
- Create/update coordination.k8s.io Leases (for leader election)

**Sources:** [install/helm/agones/templates/serviceaccounts/controller.yaml:33-105](), [install/yaml/install.yaml:66-135]()

### agones-allocator ServiceAccount

Located in `agones-system` namespace. Permissions include:
- Read GameServers across all namespaces
- Update GameServer allocations
- Read GameServerAllocationPolicies
- Create events for allocation tracking

**Sources:** [install/yaml/install.yaml:53-64]()

### agones-sdk ServiceAccount

Created in each game server namespace (e.g., `default`). Permissions include:
- List/patch/watch GameServers in the namespace
- Create/patch events for SDK operations

The SDK sidecar uses this account to update GameServer state (Ready, Allocated, etc.) via the Kubernetes API.

**Sources:** [install/helm/agones/templates/serviceaccounts/sdk.yaml:32-72](), [install/yaml/install.yaml:105-114]()

## TLS Certificate Management

Agones uses TLS certificates for secure communication:

```mermaid
graph TB
    subgraph "Certificate Generation (if generateTLS=true)"
        HelmHook["Helm Pre-Install Hook"]
        GenControllerCert["Generate agones-manual-cert<br/>for controller/extensions webhooks"]
        GenAllocatorCert["Generate allocator-tls<br/>for allocator server"]
        GenAllocatorCA["Generate allocator-tls-ca<br/>and allocator-client-ca"]
    end
    
    subgraph "Certificate Storage"
        ManualCertSecret["Secret: agones-manual-cert<br/>namespace: agones-system<br/>server.crt, server.key"]
        AllocatorTLSSecret["Secret: allocator-tls<br/>namespace: agones-system<br/>tls.crt, tls.key"]
        AllocatorCASecret["Secret: allocator-tls-ca<br/>namespace: agones-system<br/>tls-ca.crt"]
        ClientCASecret["Secret: allocator-client-ca<br/>namespace: agones-system<br/>ca.crt"]
    end
    
    subgraph "Certificate Usage"
        ControllerPod["agones-controller Pod"]
        ExtensionsPod["agones-extensions Pod"]
        AllocatorPod["agones-allocator Pod"]
    end
    
    subgraph "Webhook Registration"
        MutatingWH["MutatingWebhookConfiguration"]
        ValidatingWH["ValidatingWebhookConfiguration"]
        AllocationAPI["APIService<br/>v1.allocation.agones.dev"]
    end
    
    HelmHook --> GenControllerCert
    HelmHook --> GenAllocatorCert
    HelmHook --> GenAllocatorCA
    
    GenControllerCert --> ManualCertSecret
    GenAllocatorCert --> AllocatorTLSSecret
    GenAllocatorCA --> AllocatorCASecret
    GenAllocatorCA --> ClientCASecret
    
    ManualCertSecret --> ControllerPod
    ManualCertSecret --> ExtensionsPod
    ManualCertSecret --> MutatingWH
    ManualCertSecret --> ValidatingWH
    ManualCertSecret --> AllocationAPI
    
    AllocatorTLSSecret --> AllocatorPod
    ClientCASecret --> AllocatorPod
```

By default, Agones generates self-signed certificates during installation. To use custom certificates:

```bash
helm install my-release agones/agones \
  --set agones.controller.generateTLS=false \
  --set agones.controller.tlsCert="<base64-cert>" \
  --set agones.controller.tlsKey="<base64-key>" \
  --namespace agones-system
```

**Sources:** [install/helm/agones/values.yaml:71-83](), [install/yaml/install.yaml:116-178](), [site/content/en/docs/Installation/Install Agones/helm.md:175-177]()

## Configuration Values

Key Helm configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.image.registry` | Container registry for all images | `us-docker.pkg.dev/agones-images/release` |
| `agones.image.tag` | Image tag for all components | `1.57.0-dev` |
| `agones.featureGates` | URL-encoded feature gate flags | `""` |
| `agones.controller.replicas` | Number of controller replicas | `2` |
| `agones.extensions.replicas` | Number of extensions replicas | `2` |
| `agones.allocator.replicas` | Number of allocator replicas | `3` |
| `agones.ping.replicas` | Number of ping replicas | `2` |
| `agones.crds.install` | Install CRDs with the chart | `true` |
| `agones.crds.cleanupOnDelete` | Delete GameServers on chart deletion | `true` |
| `gameservers.namespaces` | Namespaces where GameServers can be deployed | `[default]` |
| `gameservers.minPort` | Minimum port for GameServer allocation | `7000` |
| `gameservers.maxPort` | Maximum port for GameServer allocation | `8000` |

For the complete list of configuration options, see [Component Configuration](#5.2).

**Sources:** [install/helm/agones/values.yaml:17-361](), [site/content/en/docs/Installation/Install Agones/helm.md:89-361]()

## Installation Verification

After installation, verify that all components are running:

```bash
kubectl get pods -n agones-system
```

Expected output:
```
NAME                                 READY   STATUS    RESTARTS   AGE
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-controller-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-controller-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-extensions-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-extensions-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-ping-xxxxxxxxx-xxxxx          1/1     Running   0          2m
agones-ping-xxxxxxxxx-xxxxx          1/1     Running   0          2m
```

Verify CRDs are installed:

```bash
kubectl get crds | grep agones
```

Expected output includes:
```
fleetautoscalers.autoscaling.agones.dev
fleets.agones.dev
gameserverallocationpolicies.multicluster.agones.dev
gameserverallocations.allocation.agones.dev
gameservers.agones.dev
gameserversets.agones.dev
```

Test that the allocator service is accessible:

```bash
kubectl get svc -n agones-system agones-allocator
```

**Sources:** [test/e2e/allocator/pod_termination_test.go:40-67](), [test/e2e/extensions/high_availability_test.go:32-69]()

## Upgrading Agones

To upgrade an existing Agones installation:

```bash
helm repo update
helm upgrade my-release agones/agones --namespace agones-system
```

To upgrade with specific values preserved:

```bash
helm upgrade my-release agones/agones \
  --reuse-values \
  --set agones.image.tag=1.57.0 \
  --namespace agones-system
```

**Important:** CRD upgrades require special handling. Helm does not automatically upgrade CRDs. To upgrade CRDs:

```bash
kubectl apply -f https://github.com/googleforgames/agones/releases/download/v1.57.0/install.yaml
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:65-70](), [build/Makefile:449-473]()

## Uninstalling Agones

To uninstall Agones:

```bash
helm uninstall my-release --namespace agones-system
```

By default, this triggers a cleanup job that deletes all GameServers and their backing Pods before removing CRDs. This is controlled by `agones.crds.cleanupOnDelete=true`.

The cleanup job has a TTL configured by `agones.crds.cleanupJobTTL` (default 60 seconds), after which Kubernetes automatically removes the Job and its Pods.

To uninstall without cleanup:

```bash
helm uninstall my-release \
  --namespace agones-system \
  --no-hooks
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:72-78](), [install/helm/agones/values.yaml:108-113](), [build/Makefile:483-485]()

## PodDisruptionBudgets

Agones installs PodDisruptionBudgets to protect control plane availability during cluster maintenance:

| PodDisruptionBudget | Target | Policy |
|---------------------|--------|--------|
| `agones-controller-pdb` | `agones-controller` pods | `minAvailable: 1` |
| `agones-extensions-pdb` | `agones-extensions` pods | `minAvailable: 1` |
| `agones-gameserver-safe-to-evict-false` | GameServers with label `agones.dev/safe-to-evict: "false"` | `maxUnavailable: 0%` |

These ensure that during node drains or cluster autoscaling:
- At least one controller replica remains available
- At least one extensions replica remains available (for webhooks)
- GameServers marked as not safe to evict are never evicted

**Sources:** [install/yaml/install.yaml:11-52](), [install/helm/agones/templates/controller.yaml](), [install/helm/agones/values.yaml:107-108]()

## Image Pull Secrets

If using a private container registry, configure image pull secrets:

```bash
kubectl create secret docker-registry agones-pull-secret \
  --docker-server=<registry> \
  --docker-username=<username> \
  --docker-password=<password> \
  --namespace agones-system

kubectl create secret docker-registry agones-pull-secret \
  --docker-server=<registry> \
  --docker-username=<username> \
  --docker-password=<password> \
  --namespace default
```

Then install with:

```bash
helm install my-release agones/agones \
  --set agones.image.controller.pullSecret=agones-pull-secret \
  --namespace agones-system
```

The pull secret must exist in both `agones-system` (for control plane components) and game server namespaces (for SDK sidecar).

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:148](), [install/helm/agones/templates/controller.yaml:132]()

## Node Affinity and Tolerations

For production deployments, Agones components should run on dedicated nodes. By default, Agones uses node affinity to *prefer* nodes labeled with `agones.dev/agones-system=true`:

```yaml
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 1
      preference:
        matchExpressions:
        - key: agones.dev/agones-system
          operator: Exists
```

And tolerates the taint `agones.dev/agones-system=true:NoExecute`:

```yaml
tolerations:
- key: "agones.dev/agones-system"
  operator: "Equal"
  value: "true"
  effect: "NoExecute"
```

To *require* dedicated nodes (recommended for production):

```bash
helm install my-release agones/agones \
  --set agones.requireDedicatedNodes=true \
  --namespace agones-system
```

This changes the node affinity to `requiredDuringSchedulingIgnoredDuringExecution`, ensuring Agones components only run on labeled nodes.

**Sources:** [install/helm/agones/templates/controller.yaml:74-96](), [install/helm/agones/values.yaml:55](), [site/content/en/docs/Installation/Install Agones/helm.md:29-35]()

## Priority Classes

Agones creates a `PriorityClass` named `agones-system` with value `1000000` to ensure control plane components are prioritized over game server workloads during resource contention:

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: agones-system
value: 1000000
globalDefault: false
description: "This priority class should be used for Agones service pods only."
```

All Agones control plane Pods reference this priority class via `priorityClassName: agones-system`.

**Sources:** [install/yaml/install.yaml:2-9](), [install/helm/agones/templates/priority-class.yaml:1-9](), [install/helm/agones/values.yaml:52-53]()

---

# Page: Helm Installation

# Helm Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go

</details>



This page documents the installation of Agones using the Helm package manager. It covers the Helm chart structure, installation commands, basic configuration values, and the installation lifecycle. For detailed configuration of individual Agones components, see [Component Configuration](#5.2). For production deployment considerations including high availability and scaling, see [High Availability and Scaling](#5.3).

## Overview

Agones provides a Helm chart located at [install/helm/agones]() that packages all Agones system components as a single deployable unit. The chart deploys the control plane components (`agones-controller`, `agones-extensions`, `agones-allocator`, `agones-ping`, and optionally `agones-processor`) into the `agones-system` namespace by default, along with all required Custom Resource Definitions (CRDs), service accounts, RBAC roles, and secrets.

**Sources:** [install/helm/agones/Chart.yaml:1-38](), [site/content/en/docs/Installation/Install Agones/helm.md:1-7]()

## Prerequisites

| Requirement | Version | Notes |
|------------|---------|-------|
| Helm | 3.2.3+ | Package manager for Kubernetes |
| Kubernetes | See supported versions | Cluster must meet [usage requirements](https://agones.dev/site/docs/installation/) |
| kubectl | Matching cluster version | Configured with cluster access |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:9-12]()

## Chart Structure

```mermaid
graph TB
    Chart["agones Chart<br/>install/helm/agones"]
    
    subgraph "Chart Metadata"
        ChartYAML["Chart.yaml<br/>name: agones<br/>version: 1.57.0-dev"]
        ValuesYAML["values.yaml<br/>Default configuration"]
        SchemaJSON["values.schema.json<br/>Validation schema"]
    end
    
    subgraph "Templates"
        Controller["controller.yaml<br/>agones-controller Deployment"]
        Extensions["extensions-deployment.yaml<br/>agones-extensions Deployment"]
        Allocator["service/allocation.yaml<br/>agones-allocator Deployment + Service"]
        Ping["ping.yaml<br/>agones-ping Deployment + Service"]
        Processor["processor.yaml<br/>agones-processor Deployment"]
        CRDs["crds/*.yaml<br/>GameServer, Fleet, etc."]
        RBAC["serviceaccounts/*.yaml<br/>ServiceAccounts, Roles"]
        Secrets["TLS Secrets<br/>Webhooks, mTLS"]
        PriorityClass["priority-class.yaml<br/>agones-system"]
    end
    
    Chart --> ChartYAML
    Chart --> ValuesYAML
    Chart --> SchemaJSON
    
    Chart --> Controller
    Chart --> Extensions
    Chart --> Allocator
    Chart --> Ping
    Chart --> Processor
    Chart --> CRDs
    Chart --> RBAC
    Chart --> Secrets
    Chart --> PriorityClass
    
    ValuesYAML -.->|renders| Controller
    ValuesYAML -.->|renders| Extensions
    ValuesYAML -.->|renders| Allocator
    ValuesYAML -.->|renders| Ping
```

**Diagram: Agones Helm Chart Structure**

The chart follows standard Helm conventions with a `Chart.yaml` metadata file, a `values.yaml` default configuration file, and template files in the `templates/` directory. The chart includes a JSON schema at `values.schema.json` for validation.

**Sources:** [install/helm/agones/Chart.yaml:17-38](), [install/helm/agones/values.yaml:1-361](), [site/content/en/docs/Installation/Install Agones/helm.md:40-43]()

## Installation Process

### Adding the Chart Repository

```bash
helm repo add agones https://agones.dev/chart/stable
helm repo update
```

The Agones Helm chart is published to a public repository at `https://agones.dev/chart/stable`. The chart version tracks the Agones release version.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:18-23](), [build/Makefile:43]()

### Installing Agones

```bash
helm install my-release \
  --namespace agones-system \
  --create-namespace \
  agones/agones
```

This command:
1. Creates the `agones-system` namespace if it doesn't exist
2. Deploys all Agones components into `agones-system`
3. Creates the release named `my-release`
4. Installs CRDs via Helm chart CRD mechanism

The installation creates multiple Kubernetes resources:

| Resource Type | Examples | Purpose |
|--------------|----------|---------|
| Deployment | `agones-controller`, `agones-extensions`, `agones-allocator` | Control plane workloads |
| Service | `agones-allocator`, `agones-ping-http-service` | Network endpoints |
| ServiceAccount | `agones-controller`, `agones-sdk`, `agones-allocator` | RBAC identity |
| Secret | `allocator-tls`, `allocator-client-ca`, `agones-manual-cert` | TLS certificates |
| CustomResourceDefinition | `gameservers.agones.dev`, `fleets.agones.dev` | Agones API types |
| PriorityClass | `agones-system` | Pod scheduling priority |
| PodDisruptionBudget | `agones-controller-pdb`, `agones-extensions-pdb` | HA protection |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:16-38](), [build/Makefile:438-473](), [install/yaml/install.yaml:1-52]()

### Installation with Custom Values

```bash
helm install my-release \
  --namespace agones-system \
  --create-namespace \
  --set agones.featureGates="Example=true" \
  --set agones.image.tag="1.56.0" \
  --set agones.controller.logLevel="debug" \
  agones/agones
```

Values can be set via:
- `--set key=value` flags (inline)
- `--values custom-values.yaml` files (from file)
- Multiple `--values` files (merged in order)

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:16-38](), [build/Makefile:458-473]()

## Installation Lifecycle Flow

```mermaid
sequenceDiagram
    participant User
    participant Helm
    participant K8sAPI as "Kubernetes API"
    participant Controller as "agones-controller"
    participant Extensions as "agones-extensions"
    participant Allocator as "agones-allocator"
    
    User->>Helm: helm install agones
    
    Note over Helm: Validate values.yaml<br/>against values.schema.json
    
    Helm->>K8sAPI: Create Namespace agones-system
    Helm->>K8sAPI: Install CRDs<br/>(Fleet, GameServer, etc.)
    
    Helm->>K8sAPI: Create ServiceAccounts<br/>(agones-controller, agones-sdk)
    Helm->>K8sAPI: Create RBAC<br/>(ClusterRoles, RoleBindings)
    
    Note over Helm: Generate TLS certs if<br/>agones.controller.generateTLS=true
    Helm->>K8sAPI: Create Secrets<br/>(allocator-tls, agones-manual-cert)
    
    Helm->>K8sAPI: Create PriorityClass<br/>agones-system
    
    Helm->>K8sAPI: Deploy agones-controller<br/>replicas=2
    Helm->>K8sAPI: Deploy agones-extensions<br/>replicas=2
    Helm->>K8sAPI: Deploy agones-allocator<br/>replicas=3
    Helm->>K8sAPI: Deploy agones-ping<br/>replicas=2
    
    K8sAPI->>Controller: Start pods
    K8sAPI->>Extensions: Start pods
    K8sAPI->>Allocator: Start pods
    
    Controller->>K8sAPI: Watch GameServers, Fleets
    Extensions->>K8sAPI: Register webhooks
    Allocator->>K8sAPI: Watch GameServers
    
    Note over Controller,Allocator: System Ready
    
    Helm-->>User: Release installed
```

**Diagram: Helm Installation Sequence**

The installation process creates resources in a specific order to ensure dependencies are met. CRDs are installed first, followed by RBAC resources, then secrets, and finally the control plane deployments.

**Sources:** [build/Makefile:449-473](), [install/helm/agones/templates/controller.yaml:1-220](), [install/helm/agones/templates/extensions-deployment.yaml:1-200]()

## Core Configuration Values

### Image Configuration

```yaml
agones:
  image:
    registry: us-docker.pkg.dev/agones-images/release
    tag: 1.57.0-dev
    controller:
      name: agones-controller
      pullPolicy: IfNotPresent
      pullSecret: ""
    extensions:
      name: agones-extensions
      pullPolicy: IfNotPresent
    sdk:
      name: agones-sdk
      alwaysPull: false
    allocator:
      name: agones-allocator
      pullPolicy: IfNotPresent
    ping:
      name: agones-ping
      pullPolicy: IfNotPresent
```

The `agones.image.registry` sets the global registry for all Agones images. Individual component image names and pull policies can be customized. The `agones.image.tag` defaults to the chart version.

**Sources:** [install/helm/agones/values.yaml:322-346](), [site/content/en/docs/Installation/Install Agones/helm.md:141-161]()

### Feature Gates

```yaml
agones:
  featureGates: "Example=true&PlayerTracking=true"
```

Feature gates are specified as a URL query-encoded string. Beta features are enabled by default; alpha features must be explicitly enabled. See feature gate documentation for available features.

**Sources:** [install/helm/agones/values.yaml:18](), [build/Makefile:72-76](), [site/content/en/docs/Installation/Install Agones/helm.md:96-97]()

### GameServer Namespaces

```yaml
gameservers:
  namespaces:
  - default
  - game-ns
  minPort: 7000
  maxPort: 8000
```

The `gameservers.namespaces` list specifies which namespaces Agones will manage GameServers in. Namespaces must be created before installation. The SDK service account is created in each listed namespace.

**Sources:** [install/helm/agones/values.yaml:347-358](), [site/content/en/docs/Installation/Install Agones/helm.md:49-70](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:14-32]()

### Replica Counts

```yaml
agones:
  controller:
    replicas: 2
  extensions:
    replicas: 2
  allocator:
    replicas: 3
  ping:
    replicas: 2
```

Default replica counts provide basic high availability. The controller uses leader election when `replicas > 1`. For production deployments, see [High Availability and Scaling](#5.3).

**Sources:** [install/helm/agones/values.yaml:105-165-188-247](), [install/helm/agones/templates/controller.yaml:37-201]()

## Namespace Configuration

```mermaid
graph LR
    subgraph "agones-system Namespace"
        Controller["agones-controller<br/>Deployment"]
        Extensions["agones-extensions<br/>Deployment"]
        Allocator["agones-allocator<br/>Deployment"]
        Ping["agones-ping<br/>Deployment"]
        
        ControllerSA["agones-controller<br/>ServiceAccount"]
        AllocatorSA["agones-allocator<br/>ServiceAccount"]
        
        Secrets["TLS Secrets"]
    end
    
    subgraph "default Namespace"
        DefaultSDKSA["agones-sdk<br/>ServiceAccount"]
        Fleet1["Fleet: my-fleet"]
        GS1["GameServer Pods"]
    end
    
    subgraph "game-ns Namespace"
        GameSDKSA["agones-sdk<br/>ServiceAccount"]
        Fleet2["Fleet: game-fleet"]
        GS2["GameServer Pods"]
    end
    
    Controller -->|watches| Fleet1
    Controller -->|watches| Fleet2
    Controller -->|manages| GS1
    Controller -->|manages| GS2
    
    Allocator -->|allocates| GS1
    Allocator -->|allocates| GS2
    
    GS1 -.->|uses| DefaultSDKSA
    GS2 -.->|uses| GameSDKSA
```

**Diagram: Multi-Namespace Configuration**

Agones control plane components run in the `agones-system` namespace but can manage GameServers in multiple namespaces. Each namespace configured in `gameservers.namespaces` receives its own `agones-sdk` ServiceAccount.

**Sources:** [install/helm/agones/values.yaml:347-349](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:14-32](), [site/content/en/docs/Installation/Install Agones/helm.md:49-70]()

## CRD Management

```yaml
agones:
  crds:
    install: true
    cleanupOnDelete: true
    cleanupJobTTL: 60
```

The chart installs CRDs by including them in the `templates/crds/` directory. When `crds.install=true` (default), Helm manages the CRDs. When `crds.cleanupOnDelete=true`, a pre-delete hook Job removes all GameServers before uninstalling, allowing CRD deletion.

The cleanup Job has a TTL of 60 seconds (`cleanupJobTTL`) after completion, after which Kubernetes automatically deletes the Job and associated Pods.

**Sources:** [install/helm/agones/values.yaml:33-36](), [site/content/en/docs/Installation/Install Agones/helm.md:106-113]()

## TLS Certificate Management

```mermaid
graph TB
    subgraph "TLS Generation agones.*.generateTLS=true"
        HelmInstall["Helm Install"]
        GenCerts["Generate TLS Certs<br/>install/helm/agones/templates/"]
        
        ControllerCert["agones-manual-cert<br/>Secret<br/>webhooks cert"]
        AllocatorTLS["allocator-tls<br/>Secret<br/>allocator server cert"]
        AllocatorCA["allocator-client-ca<br/>Secret<br/>client CA"]
        AllocatorClientCA["allocator-tls-ca<br/>Secret<br/>server CA"]
    end
    
    subgraph "Usage"
        Controller["agones-controller<br/>ValidatingWebhook"]
        Extensions["agones-extensions<br/>MutatingWebhook"]
        Allocator["agones-allocator<br/>gRPC/HTTPS"]
        Clients["Allocation Clients"]
    end
    
    HelmInstall --> GenCerts
    GenCerts --> ControllerCert
    GenCerts --> AllocatorTLS
    GenCerts --> AllocatorCA
    GenCerts --> AllocatorClientCA
    
    ControllerCert -->|mounted| Controller
    ControllerCert -->|mounted| Extensions
    AllocatorTLS -->|mounted| Allocator
    AllocatorCA -->|validates| Clients
    AllocatorClientCA -->|mounted| Allocator
```

**Diagram: TLS Certificate Generation and Usage**

By default, the chart generates self-signed TLS certificates for webhooks and allocator services. Set `agones.controller.generateTLS=false` or `agones.allocator.generateTLS=false` to provide custom certificates via `tlsCert` and `tlsKey` values.

**Sources:** [install/helm/agones/values.yaml:71-73-132-134-280-284](), [install/helm/agones/templates/extensions.yaml:116-130](), [install/helm/agones/templates/service/allocation.yaml:143-178](), [site/content/en/docs/Installation/Install Agones/helm.md:175-177]()

## RBAC Configuration

```yaml
agones:
  rbacEnabled: true
  registerServiceAccounts: true
  registerWebhooks: true
  registerApiService: true
```

When `rbacEnabled=true` (default), the chart creates:
- `ClusterRole` for `agones-controller` with permissions to manage Pods, GameServers, Fleets, etc.
- `ClusterRole` for `agones-sdk` with permissions to patch GameServers
- `ClusterRole` for `agones-allocator` with permissions to list/patch GameServers
- `ClusterRoleBinding` and `RoleBinding` resources to bind roles to service accounts

When `registerServiceAccounts=true`, the chart creates ServiceAccounts. When `registerWebhooks=true`, it registers ValidatingWebhookConfiguration and MutatingWebhookConfiguration. When `registerApiService=true`, it registers APIService for the Kubernetes API aggregation layer.

**Sources:** [install/helm/agones/values.yaml:29-32](), [install/helm/agones/templates/serviceaccounts/controller.yaml:32-105](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:32-72]()

## Upgrading Agones

```bash
# Add new namespace
kubectl create namespace ps4

# Upgrade with new configuration
helm upgrade my-release \
  --namespace agones-system \
  --reuse-values \
  --set "gameservers.namespaces={default,xbox,ps4}" \
  agones/agones
```

The `--reuse-values` flag preserves existing configuration values. Specific values can be overridden with `--set` flags. The upgrade process:

1. Updates CRDs (if changed)
2. Updates ConfigMaps and Secrets
3. Performs rolling update of Deployments based on `updateStrategy`
4. Creates new ServiceAccounts in new namespaces

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:65-70](), [install/helm/agones/values.yaml:106-162]()

## Uninstalling Agones

```bash
helm uninstall my-release --namespace=agones-system
```

When `agones.crds.cleanupOnDelete=true` (default), a pre-delete hook Job runs to delete all GameServers and their Pods before CRD removal. This prevents orphaned resources. The Job has a TTL configured by `agones.crds.cleanupJobTTL` (default 60 seconds).

If you want to preserve CRDs for reinstallation, set `agones.crds.cleanupOnDelete=false` before uninstalling.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:72-78](), [install/helm/agones/values.yaml:33-36](), [build/Makefile:483-485]()

## Schema Validation

The Helm chart includes a JSON schema at `values.schema.json` that validates user-provided values. If validation fails, you can skip it with:

```bash
helm install my-release agones/agones --skip-schema-validation
```

This is useful for edge cases where the schema incorrectly rejects valid configuration. If you encounter this, please file a bug report.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:40-43]()

## Development Installation

For local development using Minikube or Kind, the Makefile provides an `install` target:

```bash
make install \
  ALWAYS_PULL_SIDECAR=true \
  IMAGE_PULL_POLICY=Always \
  FEATURE_GATES="Example=true"
```

This installs Agones with development-friendly settings including debug logging, LoadBalancer services, and CRD cleanup enabled.

**Sources:** [build/Makefile:438-473]()

## Component Value Mapping

```mermaid
graph TB
    subgraph "values.yaml Structure"
        AgonesRoot["agones:"]
        
        FeatureGates["featureGates"]
        Image["image:"]
        Controller["controller:"]
        Extensions["extensions:"]
        Allocator["allocator:"]
        Ping["ping:"]
        
        ControllerReplicas["controller.replicas: 2"]
        ControllerLogLevel["controller.logLevel: info"]
        ControllerResources["controller.resources: {}"]
        
        ExtensionsReplicas["extensions.replicas: 2"]
        AllocatorReplicas["allocator.replicas: 3"]
        PingReplicas["ping.replicas: 2"]
    end
    
    subgraph "Rendered Templates"
        ControllerDeploy["controller.yaml<br/>Deployment"]
        ExtensionsDeploy["extensions-deployment.yaml<br/>Deployment"]
        AllocatorDeploy["service/allocation.yaml<br/>Deployment"]
        PingDeploy["ping.yaml<br/>Deployment"]
    end
    
    AgonesRoot --> FeatureGates
    AgonesRoot --> Image
    AgonesRoot --> Controller
    AgonesRoot --> Extensions
    AgonesRoot --> Allocator
    AgonesRoot --> Ping
    
    Controller --> ControllerReplicas
    Controller --> ControllerLogLevel
    Controller --> ControllerResources
    
    ControllerReplicas -.->|.Values.agones.controller.replicas| ControllerDeploy
    ControllerLogLevel -.->|LOG_LEVEL env var| ControllerDeploy
    ExtensionsReplicas -.->|.Values.agones.extensions.replicas| ExtensionsDeploy
    AllocatorReplicas -.->|.Values.agones.allocator.replicas| AllocatorDeploy
    PingReplicas -.->|.Values.agones.ping.replicas| PingDeploy
```

**Diagram: Values to Template Rendering**

Helm templates access values via the `.Values` object. For example, `agones.controller.replicas` in `values.yaml` becomes `.Values.agones.controller.replicas` in templates, which is rendered into the `spec.replicas` field of the controller Deployment.

**Sources:** [install/helm/agones/values.yaml:1-361](), [install/helm/agones/templates/controller.yaml:37](), [install/helm/agones/templates/extensions-deployment.yaml:33]()

## Building the Chart Locally

```bash
# Package chart with specific version
make build-chart RELEASE_VERSION=1.57.0

# Chart is output to
# install/helm/bin/agones-1.57.0.tgz
```

The `build-chart` target packages the Helm chart into a `.tgz` archive. The packaged chart can be installed directly:

```bash
helm install my-release install/helm/bin/agones-1.57.0.tgz
```

**Sources:** [build/Makefile:294-300]()

## Common Configuration Patterns

### Production Settings

```yaml
agones:
  controller:
    replicas: 3
    logLevel: info
    resources:
      requests:
        cpu: 500m
        memory: 512Mi
      limits:
        cpu: 1000m
        memory: 1Gi
  extensions:
    replicas: 3
  allocator:
    replicas: 5
  ping:
    install: false  # Not needed in production
```

### Development Settings

```yaml
agones:
  controller:
    replicas: 1
    logLevel: debug
  featureGates: "Example=true&PlayerTracking=true"
  image:
    tag: 1.57.0-dev
    sdk:
      alwaysPull: true
  crds:
    cleanupOnDelete: true
```

**Sources:** [build/Makefile:439-448](), [install/helm/agones/values.yaml:58-188]()

## Troubleshooting Installation

### Checking Installation Status

```bash
# View release status
helm status my-release -n agones-system

# List all releases
helm list --all-namespaces

# View rendered templates
helm get manifest my-release -n agones-system
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| CRD already exists | Previous installation not cleaned | Manually delete CRDs or set `crds.install=false` |
| Image pull errors | Registry not accessible | Check `image.registry` and network connectivity |
| Webhook failures | Certificate issues | Verify `generateTLS=true` or provide valid custom certs |
| Pod pending | Resource constraints | Check node capacity and resource requests |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:45-47](), [install/helm/agones/values.yaml:33-36]()

---

# Page: Component Configuration

# Component Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go

</details>



This page documents the configuration options for Agones system components deployed via Helm. It covers the core control plane components (`agones-controller`, `agones-allocator`, `agones-extensions`, `agones-ping`) and their runtime parameters.

For installation procedures and general Helm chart usage, see [Helm Installation](#5.1). For production deployment patterns including high availability and scaling, see [High Availability and Scaling](#5.3).

## Component Overview

Agones deploys four primary control plane components in the `agones-system` namespace:

```mermaid
graph TB
    subgraph "agones-system namespace"
        Controller["agones-controller<br/>Deployment"]
        Allocator["agones-allocator<br/>Deployment"]
        Extensions["agones-extensions<br/>Deployment"]
        Ping["agones-ping<br/>Deployment"]
    end
    
    subgraph "Configuration Sources"
        HelmValues["Helm Values<br/>values.yaml"]
        EnvVars["Environment Variables"]
        Flags["Command-Line Flags"]
    end
    
    subgraph "Game Server Namespaces"
        GS["GameServer Pods<br/>with SDK Sidecar"]
    end
    
    HelmValues -->|configures| Controller
    HelmValues -->|configures| Allocator
    HelmValues -->|configures| Extensions
    HelmValues -->|configures| Ping
    HelmValues -->|sidecar config| GS
    
    Controller -->|manages lifecycle| GS
    Allocator -->|allocates| GS
    Extensions -->|validates| GS
    Ping -->|health endpoints| GS
    
    Controller -->|reads| EnvVars
    Controller -->|parses| Flags
```

**Sources:** [install/helm/agones/templates/controller.yaml:1-200](), [install/helm/agones/templates/service/allocation.yaml:1-300](), [install/helm/agones/templates/extensions-deployment.yaml:1-200](), [install/helm/agones/templates/ping.yaml:1-200]()

## Agones Controller Configuration

The `agones-controller` manages the GameServer lifecycle, Fleet reconciliation, and autoscaling. Configuration is set via the `agones.controller` Helm values section.

### Core Controller Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `replicas` | Number of controller replicas | `2` | [cmd/controller/main.go:88]() |
| `numWorkers` | Workers per resource type | `100` | [cmd/controller/main.go:78]() |
| `apiServerQPS` | API server QPS limit | `400` | [cmd/controller/main.go:79]() |
| `apiServerQPSBurst` | API server burst QPS | `500` | [cmd/controller/main.go:80]() |
| `logLevel` | Log verbosity (info/debug/error) | `info` | [cmd/controller/main.go:82]() |

```mermaid
graph LR
    subgraph "Controller Configuration Flow"
        Values["agones.controller.*<br/>Helm Values"]
        Deployment["controller.yaml<br/>Deployment Manifest"]
        Env["Environment Variables<br/>in Pod"]
        Main["cmd/controller/main.go<br/>parseEnvFlags()"]
        Controllers["Controller Instances<br/>gameservers.NewController()"]
    end
    
    Values -->|templated into| Deployment
    Deployment -->|creates| Env
    Env -->|parsed by| Main
    Main -->|initializes| Controllers
    
    Controllers -->|gsController| GSC["gameservers.Controller"]
    Controllers -->|fleetController| FC["fleets.Controller"]
    Controllers -->|fasController| FASC["fleetautoscalers.Controller"]
    Controllers -->|gssController| GSSC["gameserversets.Controller"]
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:162-205](), [cmd/controller/main.go:59-94](), [install/helm/agones/templates/controller.yaml:1-200]()

### Worker Queue Configuration

The controller uses separate worker queues for different operations:

| Queue Type | Parameter | Default | Purpose |
|------------|-----------|---------|---------|
| Main Queue | `numWorkers` | `100` | General GameServer reconciliation |
| Creation Queue | `numWorkers` | `100` | GameServer creation (PortAllocation, Creating states) |
| Deletion Queue | `numWorkers` | `100` | GameServer deletion (Shutdown state) |

```mermaid
graph TB
    subgraph "Controller Worker Queues"
        GSInformer["GameServer Informer<br/>enqueueGameServerBasedOnState()"]
        
        MainQueue["workerqueue<br/>General Reconciliation"]
        CreationQueue["creationWorkerQueue<br/>PortAllocation, Creating"]
        DeletionQueue["deletionWorkerQueue<br/>Shutdown"]
        
        SyncFunc["syncGameServer()<br/>State Machine Handler"]
    end
    
    GSInformer -->|PortAllocation| CreationQueue
    GSInformer -->|Creating| CreationQueue
    GSInformer -->|Shutdown| DeletionQueue
    GSInformer -->|Other States| MainQueue
    
    MainQueue -->|processes| SyncFunc
    CreationQueue -->|processes| SyncFunc
    DeletionQueue -->|processes| SyncFunc
    
    SyncFunc -->|calls| PortAlloc["syncGameServerPortAllocationState()"]
    SyncFunc -->|calls| CreateState["syncGameServerCreatingState()"]
    SyncFunc -->|calls| ShutdownState["syncGameServerShutdownState()"]
```

**Sources:** [pkg/gameservers/controller.go:169-174](), [pkg/gameservers/controller.go:228-242](), [pkg/gameservers/controller.go:459-502]()

### GameServerSet Batch Configuration

Controls parallelism for GameServer creation and deletion within GameServerSets:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `maxCreationParallelism` | Parallel creation goroutines | `16` |
| `maxGameServerCreationsPerBatch` | Max creations per batch | `64` |
| `maxDeletionParallelism` | Parallel deletion goroutines | `64` |
| `maxGameServerDeletionsPerBatch` | Max deletions per batch | `64` |
| `maxPodPendingCount` | Max pending pods per GSS | `5000` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:200-205](), [cmd/controller/main.go:89-93]()

### Allocation Batch Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `allocationBatchWaitTime` | Wait time between allocation batches in controller mode | `500ms` |

This parameter controls the batching behavior when the controller processes allocations (as opposed to the dedicated allocator service).

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:198](), [cmd/controller/main.go:85]()

## Agones Allocator Configuration

The `agones-allocator` provides gRPC and HTTPS endpoints for allocating GameServers from Fleets. Configuration is in the `agones.allocator` section.

### Allocator Deployment Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `install` | Enable allocator deployment | `true` |
| `replicas` | Number of allocator replicas | `3` |
| `apiServerQPS` | QPS to Kubernetes API | `400` |
| `apiServerQPSBurst` | Burst QPS to API | `500` |
| `logLevel` | Log level | `info` |
| `readiness.initialDelaySeconds` | Readiness probe delay | `3` |
| `readiness.periodSeconds` | Readiness check period | `3` |

```mermaid
graph TB
    subgraph "Allocator Service Architecture"
        LoadBalancer["LoadBalancer Service<br/>agones-allocator-service"]
        AllocatorPods["Allocator Pods<br/>Deployment: 3 replicas"]
        
        LoadBalancer -->|routes to| AllocatorPods
        
        AllocatorPods -->|port 8443| GRPC["gRPC Endpoint<br/>Allocate()"]
        AllocatorPods -->|port 8443| HTTP["HTTPS Endpoint<br/>POST /v1/gameserverallocation"]
        AllocatorPods -->|port 8080| Metrics["Metrics Endpoint<br/>/metrics"]
    end
    
    subgraph "TLS Configuration"
        Secret["allocator-tls Secret<br/>server.crt, server.key"]
        ClientCA["allocator-client-ca Secret<br/>client-ca.crt"]
    end
    
    AllocatorPods -->|mounts| Secret
    AllocatorPods -->|validates with| ClientCA
    
    GRPC -->|allocates| GSCache["GameServer Cache<br/>Informer-backed"]
    HTTP -->|allocates| GSCache
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:254-348](), [install/helm/agones/templates/service/allocation.yaml:1-300]()

### Allocator Service Configuration

| Parameter | Path | Description | Default |
|-----------|------|-------------|---------|
| Service Type | `service.serviceType` | Service type (LoadBalancer/NodePort/ClusterIP) | `LoadBalancer` |
| gRPC Port | `service.grpc.port` | External gRPC port | `443` |
| HTTP Port | `service.http.port` | External HTTPS port | `443` |
| gRPC Target | `service.grpc.targetPort` | Container gRPC port | `8443` |
| HTTP Target | `service.http.targetPort` | Container HTTPS port | `8443` |

The allocator supports both gRPC and HTTPS protocols on the same port (8443) using protocol detection.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:300-330](), [install/helm/agones/templates/service/allocation.yaml:42-79]()

### Allocator TLS Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `generateTLS` | Auto-generate TLS certificates | `true` |
| `tlsCert` | Custom TLS certificate (PEM) | `""` |
| `tlsKey` | Custom TLS private key (PEM) | `""` |
| `disableMTLS` | Disable mutual TLS | `false` |
| `disableSecretCreation` | Disable secret creation | `false` |

When `generateTLS` is enabled, certificates are created in the `allocator-tls` and `allocator-client-ca` secrets.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:271-277](), [install/helm/agones/templates/service/allocation.yaml:140-175]()

### Allocator Remote Allocation

For multi-cluster allocation, the allocator uses `GameServerAllocationPolicy` resources:

```mermaid
graph LR
    subgraph "Primary Cluster"
        PrimaryAlloc["agones-allocator<br/>Primary"]
        Policy["GameServerAllocationPolicy<br/>Priority: 100"]
    end
    
    subgraph "Remote Cluster"
        RemoteAlloc["agones-allocator<br/>Remote Endpoint"]
        RemoteGS["GameServers"]
    end
    
    PrimaryAlloc -->|reads| Policy
    Policy -->|defines endpoint| RemoteAlloc
    PrimaryAlloc -->|gRPC + mTLS| RemoteAlloc
    RemoteAlloc -->|allocates| RemoteGS
    
    PrimaryAlloc -->|presents| ClientCert["allocator-client Secret"]
    RemoteAlloc -->|validates against| RemoteCA["allocator-client-ca"]
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:337-348]()

## Agones Extensions Configuration

The `agones-extensions` component handles admission webhooks and API extensions. Configuration is in `agones.extensions`.

### Extensions Deployment Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicas` | Number of extension replicas | `2` |
| `http.port` | Webhook server port | `8081` |
| `healthCheck.initialDelaySeconds` | Health probe initial delay | `3` |
| `healthCheck.periodSeconds` | Health check period | `3` |

```mermaid
graph TB
    subgraph "Extensions Component"
        ExtPods["agones-extensions<br/>Deployment: 2 replicas"]
        
        ExtPods -->|port 8081| Webhooks["Webhook Handlers"]
        ExtPods -->|port 8081| Metrics["Metrics /metrics"]
    end
    
    subgraph "Webhook Registrations"
        MutatingWH["MutatingWebhookConfiguration<br/>agones-mutation-webhook"]
        ValidatingWH["ValidatingWebhookConfiguration<br/>agones-validation-webhook"]
        APIREG["APIService<br/>v1.allocation.agones.dev"]
    end
    
    Webhooks -->|implements| GSMutate["GameServer CREATE<br/>creationMutationHandler()"]
    Webhooks -->|implements| GSValidate["GameServer CREATE<br/>creationValidationHandler()"]
    Webhooks -->|implements| PodMutate["Pod CREATE<br/>creationMutationHandlerPod()"]
    
    MutatingWH -->|routes to| Webhooks
    ValidatingWH -->|routes to| Webhooks
    APIREG -->|routes to| Webhooks
    
    subgraph "TLS Configuration"
        ExtSecret["agones-cert Secret<br/>server.crt, server.key"]
    end
    
    ExtPods -->|mounts| ExtSecret
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:349-404](), [install/helm/agones/templates/extensions-deployment.yaml:1-200](), [pkg/gameservers/controller.go:214-226]()

### Webhook Configuration

The extensions component registers three webhook handlers:

1. **GameServer Mutation** (`/mutate`): Applies defaults via `GameServer.ApplyDefaults()`
2. **GameServer Validation** (`/validate`): Validates via `GameServer.Validate()`
3. **Pod Mutation** (`/mutate`): Sets Passthrough port mappings

```mermaid
graph LR
    K8sAPI["Kubernetes API Server"]
    
    K8sAPI -->|"1. GameServer CREATE"| MutateHandler["creationMutationHandler()<br/>gs.ApplyDefaults()"]
    MutateHandler -->|"2. JSONPatch response"| K8sAPI
    
    K8sAPI -->|"3. GameServer CREATE"| ValidateHandler["creationValidationHandler()<br/>gs.Validate()"]
    ValidateHandler -->|"4. Allowed/Denied"| K8sAPI
    
    K8sAPI -->|"5. Pod CREATE"| PodHandler["creationMutationHandlerPod()<br/>Passthrough ports"]
    PodHandler -->|"6. JSONPatch response"| K8sAPI
```

**Sources:** [pkg/gameservers/controller.go:253-291](), [pkg/gameservers/controller.go:305-328](), [pkg/gameservers/controller.go:330-389]()

### Extensions TLS Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `generateTLS` | Auto-generate TLS certificates | `true` |
| `tlsCert` | Custom TLS certificate | `""` |
| `tlsKey` | Custom TLS private key | `""` |

Certificates are stored in the `agones-cert` secret and mounted to `/home/agones/certs/`.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:353-363](), [install/helm/agones/templates/extensions-deployment.yaml:82-120]()

### API Service Configuration

The extensions component also serves the `v1.allocation.agones.dev` API group:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `allocationApiService.annotations` | Annotations for APIService | `{}` |
| `allocationApiService.disableCaBundle` | Disable CA bundle (for cert-manager) | `false` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:364-371]()

## Agones Ping Configuration

The `agones-ping` service provides HTTP and UDP health check endpoints. Configuration is in `agones.ping`.

### Ping Deployment Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `install` | Enable ping service | `true` |
| `replicas` | Number of ping replicas | `2` |

```mermaid
graph TB
    subgraph "Ping Service"
        PingPods["agones-ping<br/>Deployment: 2 replicas"]
        
        HTTPLB["HTTP LoadBalancer<br/>agones-ping-http-service"]
        UDPLB["UDP LoadBalancer<br/>agones-ping-udp-service"]
        
        HTTPLB -->|port 80| PingPods
        UDPLB -->|port 80| PingPods
        
        PingPods -->|responds| HTTPResp["HTTP Response<br/>configurable text"]
        PingPods -->|responds| UDPResp["UDP Echo<br/>rate-limited"]
    end
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:215-251](), [install/helm/agones/templates/ping.yaml:1-200]()

### Ping HTTP Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `http.expose` | Expose HTTP service | `true` |
| `http.response` | HTTP response text | `ok` |
| `http.port` | External HTTP port | `80` |
| `http.serviceType` | Service type | `LoadBalancer` |
| `http.loadBalancerIP` | Static LB IP (if supported) | `""` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:219-229]()

### Ping UDP Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `udp.expose` | Expose UDP service | `true` |
| `udp.rateLimit` | Packets per second per sender | `20` |
| `udp.port` | External UDP port | `80` |
| `udp.serviceType` | Service type | `LoadBalancer` |

The UDP service echoes received packets back to the sender, useful for testing network connectivity to GameServers.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:230-239]()

## SDK Server Sidecar Configuration

The SDK Server runs as a sidecar container in every GameServer Pod. Configuration is in `agones.image.sdk` and applies globally to all GameServers.

### SDK Sidecar Image and Resources

| Parameter | Description | Default |
|-----------|-------------|---------|
| `image.sdk.name` | Sidecar image name | `agones-sdk` |
| `image.sdk.tag` | Sidecar image tag | (matches `agones.image.tag`) |
| `image.sdk.cpuRequest` | CPU request | `30m` |
| `image.sdk.cpuLimit` | CPU limit | `0` (none) |
| `image.sdk.memoryRequest` | Memory request | `0` (none) |
| `image.sdk.memoryLimit` | Memory limit | `0` (none) |
| `image.sdk.alwaysPull` | Always pull sidecar image | `false` |

```mermaid
graph TB
    subgraph "GameServer Pod"
        GameContainer["Game Server Container<br/>User-provided image"]
        SDKSidecar["SDK Server Sidecar<br/>agones-sdk image"]
        
        GameContainer -->|"gRPC :9357"| SDKSidecar
        GameContainer -->|"HTTP :9358"| SDKSidecar
        
        SDKSidecar -->|"Ready()"| ReadyAPI
        SDKSidecar -->|"Allocate()"| AllocateAPI
        SDKSidecar -->|"Shutdown()"| ShutdownAPI
        SDKSidecar -->|"Health()"| HealthAPI
        SDKSidecar -->|"SetLabel()"| MetadataAPI
    end
    
    subgraph "Sidecar Injected By"
        Controller["gameservers.Controller<br/>sidecar()"]
    end
    
    Controller -->|"creates Pod with"| SDKSidecar
    
    SDKSidecar -->|"updates"| GSAPI["GameServer API<br/>Kubernetes"]
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:149-155](), [pkg/gameservers/controller.go:669-676]()

### SDK Server Configuration Parameters

These are global controller flags that affect SDK Server behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `sidecarImage` | SDK sidecar image path | `{registry}/agones-sdk:{tag}` |
| `sidecarCPURequest` | CPU request | `30m` |
| `sidecarCPULimit` | CPU limit | `0` |
| `sidecarMemoryRequest` | Memory request | `0` |
| `sidecarMemoryLimit` | Memory limit | `0` |
| `sidecarRunAsUser` | User ID for sidecar | (platform default) |
| `sidecarRequestsRateLimit` | Rate limit for SDK requests | `500ms` |
| `sdkServiceAccount` | Service account for SDK | `agones-sdk` |

**Sources:** [cmd/controller/main.go:64-71](), [pkg/gameservers/controller.go:111-128]()

### SDK Server Rate Limiting

The `sdkServer.requestsRateLimit` parameter controls the minimum time between SDK requests to prevent API flooding:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.sdkServer.requestsRateLimit` | Minimum time between requests | `500ms` |

This is implemented in the SDK Server's worker queue batching mechanism.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:210-211](), [pkg/gameservers/controller.go:88]()

### SDK Server Ports

The SDK Server exposes two ports within the Pod:

| Port | Protocol | Purpose | Environment Variable |
|------|----------|---------|---------------------|
| 9357 | gRPC | Primary SDK interface | `AGONES_SDK_GRPC_PORT` |
| 9358 | HTTP | REST API alternative | `AGONES_SDK_HTTP_PORT` |

These ports are injected as environment variables into all containers in the GameServer Pod.

**Sources:** [pkg/gameservers/controller.go:62-65](), [pkg/gameservers/controller.go:693]()

## Feature Gates Configuration

Feature gates enable/disable experimental features. Set via `agones.featureGates` as a URL-encoded query string.

### Feature Gate Format

```yaml
agones:
  featureGates: "Example=true&OtherFeature=false"
```

| Feature Gate | Status | Description |
|--------------|--------|-------------|
| `PlayerTracking` | Alpha | Enable player capacity tracking |
| `CountsAndLists` | Beta | Enable Counters and Lists on GameServers |
| `PortRanges` | Stable | Multiple port ranges support |
| `PortPolicyNone` | Stable | Port policy None support |
| `DisableResyncOnSDKServer` | Alpha | Disable automatic resync |
| `RollingUpdateFix` | Stable | Fix for rolling update allocation |
| `AutopilotPassthroughPort` | Alpha | GKE Autopilot passthrough |
| `SidecarContainers` | Alpha | Init containers with restartPolicy |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:97]()

### Feature Gate Implementation

```mermaid
graph LR
    HelmValue["agones.featureGates<br/>Helm Value"]
    EnvVar["FEATURE_GATES<br/>Environment Variable"]
    Runtime["runtime.ParseFeatures()<br/>Parse on startup"]
    FeatureEnabled["runtime.FeatureEnabled()<br/>Check at runtime"]
    
    HelmValue -->|set in deployment| EnvVar
    EnvVar -->|parsed by| Runtime
    Runtime -->|provides| FeatureEnabled
    
    FeatureEnabled -->|"if enabled"| FeatureCode["Feature-specific Code<br/>Conditional execution"]
```

The controller, allocator, and extensions all parse feature gates on startup.

**Sources:** [cmd/controller/main.go:40]()

## Metrics Configuration

Agones components expose Prometheus metrics and optionally export to Stackdriver.

### Prometheus Metrics

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.metrics.prometheusEnabled` | Enable Prometheus metrics | `true` |
| `agones.metrics.prometheusServiceDiscovery` | Add Prometheus annotations | `true` |

When enabled, adds these annotations to Pods:
```yaml
prometheus.io/scrape: "true"
prometheus.io/port: "8080"
prometheus.io/path: "/metrics"
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:118-119]()

### ServiceMonitor Configuration

For Prometheus Operator integration:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `metrics.serviceMonitor.enabled` | Create ServiceMonitor CRDs | `false` |
| `metrics.serviceMonitor.interval` | Scrape interval | `30s` |
| `metrics.serviceMonitor.additionalLabels` | Labels for ServiceMonitors | `{}` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:123-128]()

### Stackdriver Metrics

| Parameter | Description | Default |
|-----------|-------------|---------|
| `metrics.stackdriverEnabled` | Enable Stackdriver export | `false` |
| `metrics.stackdriverProjectID` | GCP project ID | `""` |
| `metrics.stackdriverLabels` | Default labels (key=value pairs) | `""` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:120-122]()

## Service Account Configuration

Each component uses a dedicated Kubernetes ServiceAccount with specific RBAC permissions.

### Controller Service Account

| Parameter | Description | Default |
|-----------|-------------|---------|
| `serviceaccount.controller.name` | Controller service account name | `agones-controller` |
| `serviceaccount.controller.annotations` | Annotations for the account | `{}` |

The controller service account has permissions to:
- Create, update, delete Pods
- List, watch Nodes and Secrets
- Manage GameServers, GameServerSets, Fleets, FleetAutoscalers
- Update Fleet and GameServerSet status subresources

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:133-134](), [install/helm/agones/templates/serviceaccounts/controller.yaml:1-100]()

### SDK Service Account

| Parameter | Description | Default |
|-----------|-------------|---------|
| `serviceaccount.sdk.name` | SDK service account name | `agones-sdk` |
| `serviceaccount.sdk.annotations` | Per-namespace annotations map | `{}` |

The SDK service account is used by GameServer Pods and has permissions to:
- Create, patch Events
- List, patch, watch GameServers

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:135-136](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:1-60]()

### Allocator Service Account

| Parameter | Description | Default |
|-----------|-------------|---------|
| `serviceaccount.allocator.name` | Allocator service account name | `agones-allocator` |
| `serviceaccount.allocator.annotations` | Annotations for the account | `{}` |

The allocator service account has permissions to:
- List, watch GameServers
- Update GameServers (for allocation state changes)
- Create, patch Events

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:137-138]()

## Container Image Configuration

Global image registry and pull configuration for all components.

### Image Registry Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.image.registry` | Global image registry | `us-docker.pkg.dev/agones-images/release` |
| `agones.image.tag` | Global image tag | (release version) |
| `agones.image.controller.pullPolicy` | Controller pull policy | `IfNotPresent` |
| `agones.image.controller.pullSecret` | Image pull secret | `""` |

```mermaid
graph TB
    Registry["agones.image.registry<br/>us-docker.pkg.dev/agones-images/release"]
    
    Registry -->|pulls| ControllerImg["agones-controller:{tag}"]
    Registry -->|pulls| AllocatorImg["agones-allocator:{tag}"]
    Registry -->|pulls| ExtensionsImg["agones-extensions:{tag}"]
    Registry -->|pulls| PingImg["agones-ping:{tag}"]
    Registry -->|pulls| SDKImg["agones-sdk:{tag}"]
    
    PullSecret["imagePullSecret<br/>Optional"]
    
    ControllerImg -->|uses| PullSecret
    SDKImg -->|uses| PullSecret
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:144-148]()

### Individual Component Images

Each component can override the default tag:

| Component | Name Parameter | Tag Parameter | Default Name |
|-----------|---------------|---------------|--------------|
| Controller | `image.controller.name` | N/A | `agones-controller` |
| SDK | `image.sdk.name` | `image.sdk.tag` | `agones-sdk` |
| Ping | `image.ping.name` | `image.ping.tag` | `agones-ping` |
| Extensions | `image.extensions.name` | N/A | `agones-extensions` |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:146-160]()

## Node Affinity and Tolerations

Configure where Agones components run in the cluster.

### Dedicated Nodes Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.requireDedicatedNodes` | Force scheduling on dedicated nodes | `false` |

When enabled, Agones components use `requiredDuringSchedulingIgnoredDuringExecution` with node selector:
```yaml
- key: agones.dev/agones-system
  operator: Exists
```

When disabled (default), uses `preferredDuringSchedulingIgnoredDuringExecution` (soft preference).

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:104](), [install/helm/agones/templates/controller.yaml:74-96]()

### Per-Component Affinity

Each component supports custom affinity rules:

| Component | Parameter | Default |
|-----------|-----------|---------|
| Controller | `controller.affinity` | `{}` |
| Allocator | `allocator.affinity` | `{}` |
| Extensions | `extensions.affinity` | `{}` |
| Ping | `ping.affinity` | `{}` |

Custom affinity overrides the `requireDedicatedNodes` setting.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:180](), [install/helm/agones/templates/controller.yaml:74-82]()

### Tolerations Configuration

| Component | Parameter | Default |
|-----------|-----------|---------|
| Controller | `controller.tolerations` | `[]` |
| Allocator | `allocator.tolerations` | `[]` |
| Extensions | `extensions.tolerations` | `[]` |
| Ping | `ping.tolerations` | `[]` |

Example toleration for dedicated Agones nodes:
```yaml
agones:
  controller:
    tolerations:
    - key: agones.dev/agones-system
      operator: Equal
      value: "true"
      effect: NoExecute
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:179](), [install/helm/agones/templates/controller.yaml:101-104]()

---

# Page: High Availability and Scaling

# High Availability and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/allocator/main.go
- cmd/allocator/main_test.go
- cmd/allocator/metrics.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/apis/allocation/v1/gameserverallocation.go
- pkg/apis/allocation/v1/gameserverallocation_test.go
- pkg/apis/allocation/v1/zz_generated.deepcopy.go
- pkg/gameserverallocations/allocation_cache_test.go
- pkg/gameserverallocations/allocator.go
- pkg/gameserverallocations/allocator_test.go
- pkg/gameserverallocations/controller.go
- pkg/gameserverallocations/controller_test.go
- pkg/gameserverallocations/find_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allocator_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/e2e/gameserverallocation_test.go

</details>



This page documents the high availability and scaling mechanisms for Agones control plane components in production deployments. It covers replica configuration, PodDisruptionBudgets, leader election, graceful shutdown, and topology distribution strategies.

For information about scaling game server workloads (Fleets and FleetAutoscalers), see [Fleet Autoscaling](#6.4). For component configuration details, see [Component Configuration](#5.2).

---

## Overview of Control Plane Components

Agones control plane components are designed to run with multiple replicas for high availability. Each component serves a specific role and has different HA requirements:

```mermaid
graph TB
    subgraph "Control Plane HA Components"
        Controller["agones-controller<br/>replicas: 2 (default)<br/>Leader Election: Yes"]
        Allocator["agones-allocator<br/>replicas: 3 (recommended)<br/>Leader Election: No"]
        Extensions["agones-extensions<br/>replicas: 2 (default)<br/>Leader Election: No"]
        Ping["agones-ping<br/>replicas: 2 (default)<br/>Leader Election: No"]
    end
    
    subgraph "HA Mechanisms"
        PDB["PodDisruptionBudget<br/>Protects against disruptions"]
        LeaderElection["Leader Election<br/>coordination.k8s.io/leases"]
        ReadinessProbes["Readiness Probes<br/>Graceful shutdown"]
        TopologySpread["TopologySpreadConstraints<br/>Zone/node distribution"]
    end
    
    Controller --> LeaderElection
    Controller --> PDB
    Allocator --> PDB
    Allocator --> ReadinessProbes
    Extensions --> PDB
    Ping --> PDB
    
    Controller --> TopologySpread
    Allocator --> TopologySpread
    Extensions --> TopologySpread
    Ping --> TopologySpread
```

**Sources:** [install/helm/agones/templates/controller.yaml:15-43](), [install/helm/agones/templates/service/allocation.yaml:156-160](), [install/helm/agones/templates/extensions-deployment.yaml:33-39](), [install/helm/agones/templates/ping.yaml:28-38]()

---

## Replica Configuration

### Controller Replicas

The `agones-controller` deployment manages GameServer, Fleet, and FleetAutoscaler resources. It requires leader election when running multiple replicas.

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `agones.controller.replicas` | `2` | Number of controller replicas |
| `agones.controller.pdb.minAvailable` | `1` | Minimum available pods during disruptions |
| `agones.controller.pdb.maxUnavailable` | (unset) | Maximum unavailable pods (mutually exclusive with minAvailable) |

**Leader Election:** Enabled automatically when `replicas > 1`. The controller uses Kubernetes `coordination.k8s.io/leases` resources for leader election. Only the leader performs write operations; followers remain ready to take over.

```yaml
# Example: 3 controller replicas with PDB
agones:
  controller:
    replicas: 3
    pdb:
      minAvailable: 2
```

**Sources:** [install/helm/agones/templates/controller.yaml:15-18,37,198-201,250-268](), [site/content/en/docs/Installation/Install Agones/helm.md:166-168]()

### Allocator Replicas

The `agones-allocator` handles GameServerAllocation requests. It is stateless and does not use leader election—all replicas actively process requests. Higher replica counts improve allocation throughput and availability.

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `agones.allocator.replicas` | (user-defined) | Number of allocator replicas |
| `agones.allocator.pdb.enabled` | `false` | Enable PodDisruptionBudget |
| `agones.allocator.pdb.minAvailable` | (unset) | Minimum available pods |
| `agones.allocator.pdb.maxUnavailable` | (unset) | Maximum unavailable pods |

**Recommended:** Use at least 3 replicas in production for redundancy during node maintenance or failures.

```yaml
# Example: 3 allocator replicas with PDB
agones:
  allocator:
    replicas: 3
    pdb:
      enabled: true
      minAvailable: 2
```

**Sources:** [install/helm/agones/templates/service/allocation.yaml:156,354-374](), [site/content/en/docs/Installation/Install Agones/helm.md:256-271]()

### Extensions Replicas

The `agones-extensions` deployment provides webhook validation and the GameServerAllocation API extension. It is stateless and does not use leader election.

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `agones.extensions.replicas` | `2` | Number of extensions replicas |
| `agones.extensions.pdb.enabled` | `false` | Enable PodDisruptionBudget |
| `agones.extensions.pdb.minAvailable` | (unset) | Minimum available pods |
| `agones.extensions.pdb.maxUnavailable` | (unset) | Maximum unavailable pods |

**Sources:** [install/helm/agones/templates/extensions-deployment.yaml:33](), [site/content/en/docs/Installation/Install Agones/helm.md:275-290]()

### Ping Service Replicas

The `agones-ping` deployment provides HTTP/UDP health check endpoints for game servers. It is stateless and does not use leader election.

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `agones.ping.replicas` | `2` | Number of ping replicas |
| `agones.ping.pdb.enabled` | `false` | Enable PodDisruptionBudget |
| `agones.ping.pdb.minAvailable` | (unset) | Minimum available pods |
| `agones.ping.pdb.maxUnavailable` | (unset) | Maximum unavailable pods |

**Sources:** [install/helm/agones/templates/ping.yaml:38,120-140](), [site/content/en/docs/Installation/Install Agones/helm.md:218,250-255]()

---

## PodDisruptionBudgets

PodDisruptionBudgets (PDBs) protect control plane components from excessive disruption during voluntary operations like node drains, cluster upgrades, or autoscaling.

### PDB Creation Rules

```mermaid
graph LR
    ControllerReplicas["agones.controller.replicas"]
    ControllerPDB["Controller PDB<br/>Created automatically"]
    
    AllocatorEnabled["agones.allocator.pdb.enabled"]
    AllocatorPDB["Allocator PDB<br/>Created conditionally"]
    
    ExtensionsEnabled["agones.extensions.pdb.enabled"]
    ExtensionsPDB["Extensions PDB<br/>Created conditionally"]
    
    PingEnabled["agones.ping.pdb.enabled"]
    PingPDB["Ping PDB<br/>Created conditionally"]
    
    ControllerReplicas -->|"> 1"| ControllerPDB
    AllocatorEnabled -->|"true"| AllocatorPDB
    ExtensionsEnabled -->|"true"| ExtensionsPDB
    PingEnabled -->|"true"| PingPDB
```

**Controller:** PDB is created automatically when `replicas > 1`. The default configuration allows 1 replica to be unavailable (`minAvailable: 1` for 2 replicas).

**Allocator, Extensions, Ping:** PDBs must be explicitly enabled via `pdb.enabled: true`.

**Sources:** [install/helm/agones/templates/controller.yaml:250-268](), [install/helm/agones/templates/service/allocation.yaml:354-374](), [install/helm/agones/templates/extensions-deployment.yaml](), [install/helm/agones/templates/ping.yaml:120-140]()

### PDB Configuration Options

Each component supports two mutually exclusive PDB strategies:

| Parameter | Description | Use Case |
|-----------|-------------|----------|
| `pdb.minAvailable` | Minimum pods that must remain available | Ensures minimum capacity (e.g., `minAvailable: 2` with 3 replicas) |
| `pdb.maxUnavailable` | Maximum pods that can be unavailable | Limits disruption (e.g., `maxUnavailable: 1` allows one pod to be disrupted) |

**Validation:** Setting both `minAvailable` and `maxUnavailable` triggers a Helm error.

```yaml
# Valid PDB configurations
agones:
  allocator:
    replicas: 3
    pdb:
      enabled: true
      minAvailable: 2  # At least 2 must be available
      
  extensions:
    replicas: 2
    pdb:
      enabled: true
      maxUnavailable: 1  # At most 1 can be unavailable
```

**Sources:** [install/helm/agones/templates/controller.yaml:256-260](), [install/helm/agones/templates/service/allocation.yaml:361-365]()

---

## Leader Election (Controller Only)

The `agones-controller` uses Kubernetes leader election when running multiple replicas to ensure only one instance performs write operations. This prevents race conditions when managing GameServers, Fleets, and other resources.

```mermaid
sequenceDiagram
    participant C1 as Controller Pod 1
    participant C2 as Controller Pod 2
    participant LeaseAPI as coordination.k8s.io/leases
    participant K8s as Kubernetes API
    
    Note over C1,C2: Both pods start
    
    C1->>LeaseAPI: Attempt to acquire lease
    C2->>LeaseAPI: Attempt to acquire lease
    
    LeaseAPI-->>C1: Lease acquired (leader)
    LeaseAPI-->>C2: Lease not acquired (follower)
    
    Note over C1: Leader performs reconciliation
    C1->>K8s: Create/Update/Delete resources
    
    Note over C2: Follower watches but does not write
    C2->>K8s: Watch resources (read-only)
    
    Note over C1: Leader renews lease periodically
    C1->>LeaseAPI: Renew lease
    
    Note over C1: Leader pod fails
    C1-xLeaseAPI: Lease renewal stops
    
    Note over C2: Follower detects lease expiry
    C2->>LeaseAPI: Acquire lease
    LeaseAPI-->>C2: Lease acquired (now leader)
    
    Note over C2: New leader resumes work
    C2->>K8s: Create/Update/Delete resources
```

### Leader Election Implementation

**Environment Variable:** The controller enables leader election via the `LEADER_ELECTION` environment variable, set when `replicas > 1`.

[install/helm/agones/templates/controller.yaml:198-201]():
```yaml
{{- if gt $replicas 1 }}
- name: LEADER_ELECTION
  value: "true"
{{- end }}
```

**Lease Resource:** The controller uses `coordination.k8s.io/leases` resources for leader election coordination. Required RBAC permissions:

[install/helm/agones/templates/serviceaccounts/controller.yaml:84-86]():
```yaml
- apiGroups: ["coordination.k8s.io"]
  resources: ["leases"]
  verbs: ["create", "delete", "get", "list", "update", "watch"]
```

**Failover Behavior:** If the leader pod fails or is deleted, remaining followers compete for the lease. Typical failover time is 10-15 seconds depending on lease renewal settings.

**Sources:** [install/helm/agones/templates/controller.yaml:198-201](), [install/helm/agones/templates/serviceaccounts/controller.yaml:84-86](), [test/e2e/extensions/high_availability_test.go]()

---

## Graceful Shutdown and Readiness

Control plane components implement graceful shutdown mechanisms to prevent disruption during pod termination.

### Allocator Readiness Shutdown

The allocator implements a critical graceful shutdown mechanism to prevent allocation failures during pod termination:

```mermaid
graph TB
    SIGTERM["SIGTERM signal received"]
    FailReadiness["Fail readiness probe<br/>podReady = false"]
    RemoveFromService["Removed from Service<br/>endpoints"]
    SleepDuration["Sleep for readiness<br/>shutdown duration"]
    CancelListenCtx["Cancel listen context<br/>Stop accepting requests"]
    
    SIGTERM --> FailReadiness
    FailReadiness --> RemoveFromService
    RemoveFromService --> SleepDuration
    SleepDuration --> CancelListenCtx
    
    style FailReadiness fill:#fff4e1
    style SleepDuration fill:#e1f5ff
```

**Configuration Parameter:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `agones.allocator.readiness.periodSeconds` | (from Helm) | Readiness probe check interval |
| `agones.allocator.readiness.failureThreshold` | (from Helm) | Failed probe count before marking unready |
| Computed shutdown duration | `periodSeconds * failureThreshold * 2` | Time to wait before stopping listener |

[cmd/allocator/main.go:275-281]():
```go
signals.NewSigTermHandler(func() {
    logger.Info("Pod shutdown has been requested, failing readiness check")
    podReady = false
    grpcHealth.Shutdown()
    time.Sleep(conf.ReadinessShutdownDuration)
    cancelListenCtx()
})
```

**Why This Matters:** The shutdown duration ensures that Kubernetes has time to detect the failed readiness probe and remove the pod from Service endpoints before the allocator stops accepting connections. This prevents "connection refused" errors during rolling updates.

**Sources:** [cmd/allocator/main.go:275-281](), [install/helm/agones/templates/service/allocation.yaml:226,254-260,309]()

### Controller and Extensions Readiness

The controller and extensions use standard Kubernetes readiness probes without special shutdown logic, as they do not serve external traffic with the same latency requirements.

**Controller Readiness:**
[install/helm/agones/templates/controller.yaml:207-214]():
```yaml
livenessProbe:
  httpGet:
    path: /live
    port: http
  initialDelaySeconds: {{ .Values.agones.controller.healthCheck.initialDelaySeconds }}
  periodSeconds: {{ .Values.agones.controller.healthCheck.periodSeconds }}
  failureThreshold: {{ .Values.agones.controller.healthCheck.failureThreshold }}
  timeoutSeconds: {{ .Values.agones.controller.healthCheck.timeoutSeconds }}
```

**Sources:** [install/helm/agones/templates/controller.yaml:207-214](), [install/helm/agones/templates/extensions-deployment.yaml](), [install/helm/agones/templates/ping.yaml:101-108]()

---

## Topology Distribution

Topology spread constraints distribute pods across failure domains (zones, nodes) to improve availability.

### TopologySpreadConstraints Configuration

Each component supports `topologySpreadConstraints` to control pod distribution:

```yaml
# Example: Spread allocator pods across zones
agones:
  allocator:
    replicas: 3
    topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            multicluster.agones.dev/role: allocator
```

**Supported Components:**
- `agones.controller.topologySpreadConstraints`
- `agones.allocator.topologySpreadConstraints`
- `agones.extensions.topologySpreadConstraints`
- `agones.ping.topologySpreadConstraints`

**Common Topology Keys:**
- `topology.kubernetes.io/zone` - Spread across availability zones
- `kubernetes.io/hostname` - Spread across nodes
- Custom topology keys defined by your cluster

**Sources:** [install/helm/agones/templates/controller.yaml:70-72](), [install/helm/agones/templates/service/allocation.yaml:190-192](), [install/helm/agones/templates/extensions-deployment.yaml:63-65](), [site/content/en/docs/Installation/Install Agones/helm.md:199]()

### Node Affinity and Dedicated Nodes

Agones components can be scheduled on dedicated infrastructure using node affinity and tolerations:

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "Agones System Nodes"
            AN1["Node: agones-system-1<br/>Label: agones.dev/agones-system=true<br/>Taint: agones.dev/agones-system=true:NoExecute"]
            AN2["Node: agones-system-2<br/>Label: agones.dev/agones-system=true<br/>Taint: agones.dev/agones-system=true:NoExecute"]
        end
        
        subgraph "Game Server Nodes"
            GN1["Node: gameserver-1<br/>Label: agones.dev/gameserver=true"]
            GN2["Node: gameserver-2<br/>Label: agones.dev/gameserver=true"]
        end
        
        Controller["agones-controller<br/>Prefers agones-system nodes"]
        Allocator["agones-allocator<br/>Prefers agones-system nodes"]
        GS1["GameServer Pod"]
        GS2["GameServer Pod"]
        
        Controller -.->|"preferredDuringScheduling"| AN1
        Allocator -.->|"preferredDuringScheduling"| AN2
        Controller -.->|"or falls back to"| GN1
        
        GS1 --> GN1
        GS2 --> GN2
    end
```

**Default Behavior (Preferred):** By default, Agones prefers nodes labeled `agones.dev/agones-system=true` but will schedule on any node if dedicated nodes are unavailable.

[install/helm/agones/templates/controller.yaml:83-95]():
```yaml
nodeAffinity:
  preferredDuringSchedulingIgnoredDuringExecution:
  - weight: 1
    preference:
      matchExpressions:
      - key: agones.dev/agones-system
        operator: Exists
```

**Required Dedicated Nodes:** Set `agones.requireDedicatedNodes=true` to enforce scheduling only on dedicated nodes.

[install/helm/agones/templates/controller.yaml:84-87]():
```yaml
{{- if .Values.agones.requireDedicatedNodes }}
requiredDuringSchedulingIgnoredDuringExecution:
  nodeSelectorTerms:
  - matchExpressions:
{{- end }}
```

**Tolerations:** Agones tolerates the `agones.dev/agones-system=true:NoExecute` taint by default (configured in Helm values).

**Production Recommendation:** Use dedicated node pools for Agones system components to:
- Isolate control plane resources from game server workloads
- Apply different scaling policies and instance types
- Improve predictability and resource management

**Sources:** [install/helm/agones/templates/controller.yaml:74-96](), [install/helm/agones/templates/service/allocation.yaml:194-216](), [site/content/en/docs/Installation/Install Agones/helm.md:29-35]()

---

## Update Strategies

Control plane components support configurable update strategies for rolling updates.

### Controller Update Strategy

**Default:** `Recreate` - All old pods are terminated before new pods are created.

```yaml
# Custom rolling update strategy
agones:
  controller:
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1
        maxSurge: 1
```

**Note:** With leader election, rolling updates work smoothly as the new pod becomes the leader once it starts.

**Sources:** [install/helm/agones/templates/controller.yaml:38-43](), [site/content/en/docs/Installation/Install Agones/helm.md:183]()

### Allocator Update Strategy

**Default:** None specified (Kubernetes default `RollingUpdate` applies).

```yaml
# Example: Control allocator updates
agones:
  allocator:
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1  # Update one at a time
```

**Recommendation:** Use `maxUnavailable: 1` to maintain allocation capacity during updates. The readiness shutdown mechanism ensures clean handoff.

**Sources:** [install/helm/agones/templates/service/allocation.yaml:157-160](), [site/content/en/docs/Installation/Install Agones/helm.md:249]()

### Extensions and Ping Update Strategies

Similar to the allocator, these components support configurable update strategies:

```yaml
agones:
  extensions:
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1
        
  ping:
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1
```

**Sources:** [install/helm/agones/templates/extensions-deployment.yaml:34-39](), [install/helm/agones/templates/ping.yaml:28-31]()

---

## Resource Management and Scaling

### Resource Requests and Limits

Each component supports resource configuration for CPU and memory:

```yaml
agones:
  controller:
    resources:
      requests:
        cpu: "500m"
        memory: "512Mi"
      limits:
        cpu: "1000m"
        memory: "1Gi"
        
  allocator:
    resources:
      requests:
        cpu: "200m"
        memory: "256Mi"
      limits:
        cpu: "500m"
        memory: "512Mi"
```

**Default Behavior:** If resources are not specified, components run without requests or limits (controller has ephemeral storage defaults for logs).

**Sources:** [install/helm/agones/templates/controller.yaml:215-223](), [install/helm/agones/templates/service/allocation.yaml:346-349](), [site/content/en/docs/Installation/Install Agones/helm.md:174]()

### API Server QPS Configuration

Control plane components that interact heavily with the Kubernetes API support QPS tuning:

| Component | QPS Parameter | Default |
|-----------|---------------|---------|
| Controller | `agones.controller.apiServerQPS` | `400` |
| Controller | `agones.controller.apiServerQPSBurst` | `500` |
| Allocator | `agones.allocator.apiServerQPS` | `400` |
| Allocator | `agones.allocator.apiServerQPSBurst` | `500` |

**When to Adjust:** Increase QPS limits if you see API throttling errors in controller/allocator logs, especially in large clusters with many GameServers.

**Sources:** [install/helm/agones/templates/controller.yaml:170-173](), [install/helm/agones/templates/service/allocation.yaml:272-275](), [site/content/en/docs/Installation/Install Agones/helm.md:185-186]()

---

## Production Configuration Example

A complete production-ready configuration with high availability:

```yaml
agones:
  # Use dedicated node pools
  requireDedicatedNodes: false  # Set to true if you have dedicated nodes
  
  # Controller HA
  controller:
    replicas: 3
    pdb:
      minAvailable: 2
    topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            agones.dev/role: controller
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1
    resources:
      requests:
        cpu: "500m"
        memory: "512Mi"
      limits:
        cpu: "1000m"
        memory: "1Gi"
    apiServerQPS: 600
    apiServerQPSBurst: 800
    
  # Allocator HA
  allocator:
    replicas: 5
    pdb:
      enabled: true
      minAvailable: 3
    topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            multicluster.agones.dev/role: allocator
    updateStrategy:
      type: RollingUpdate
      rollingUpdate:
        maxUnavailable: 1
    resources:
      requests:
        cpu: "300m"
        memory: "256Mi"
      limits:
        cpu: "500m"
        memory: "512Mi"
    readiness:
      periodSeconds: 3
      failureThreshold: 3
      
  # Extensions HA
  extensions:
    replicas: 2
    pdb:
      enabled: true
      minAvailable: 1
    topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            agones.dev/role: extensions
            
  # Ping HA
  ping:
    replicas: 2
    pdb:
      enabled: true
      minAvailable: 1
```

**Key Production Recommendations:**

1. **Controller:** 3 replicas with zone distribution ensures availability during zone failures
2. **Allocator:** 5+ replicas for high-throughput environments; adjust based on allocation rate
3. **Extensions:** 2 replicas sufficient for most workloads
4. **Ping:** 2 replicas for redundancy
5. **PDBs:** Always enable with appropriate `minAvailable` values
6. **Topology Spread:** Distribute across zones for fault tolerance
7. **Update Strategy:** Rolling updates with `maxUnavailable: 1` prevents total disruption
8. **Resources:** Set requests and limits based on observed usage

**Sources:** [install/helm/agones/templates/controller.yaml](), [install/helm/agones/templates/service/allocation.yaml](), [install/helm/agones/templates/extensions-deployment.yaml](), [site/content/en/docs/Installation/Install Agones/helm.md]()

---

## Testing High Availability

Agones includes end-to-end tests that validate HA behavior:

### Controller HA Tests

[test/e2e/extensions/high_availability_test.go]() tests controller behavior when pods are deleted:

1. Verifies multiple controller replicas are running
2. Deletes the leader pod
3. Confirms a follower becomes the new leader
4. Validates continued operation (GameServer creation/allocation)

### Allocator HA Tests

[test/e2e/allocator/pod_termination_test.go]() tests allocator graceful shutdown:

1. Creates a fleet and waits for ready GameServers
2. Performs allocations while continuously deleting allocator pods
3. Verifies all allocations succeed despite pod churn
4. Confirms no allocation failures during rolling updates

**Testing in Your Environment:**

```bash
# Manually test allocator HA
kubectl delete pod -n agones-system -l multicluster.agones.dev/role=allocator --force --grace-period=0

# Watch for disruption (should be minimal)
kubectl get pods -n agones-system -l multicluster.agones.dev/role=allocator -w

# Verify allocations continue to work during disruption
# (use your allocation client)
```

**Sources:** [test/e2e/extensions/high_availability_test.go](), [test/e2e/allocator/pod_termination_test.go]()

---

# Page: Core Systems Deep Dive

# Core Systems Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/agones_crd_api_reference.html
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This page provides an in-depth technical overview of Agones core systems and their implementations. It covers the primary control plane components, custom resource definitions, and runtime interactions that form the foundation of Agones game server management. 

For specific implementation details, see:
- GameServer lifecycle management: [GameServer Lifecycle Management](#6.1)
- Fleet orchestration: [Fleet Management](#6.2)
- Allocation mechanics: [GameServer Allocation](#6.3)
- Autoscaling policies: [Fleet Autoscaling](#6.4)
- SDK sidecar internals: [SDK Server Implementation](#6.5)

For deployment and configuration guidance, see [Deployment and Installation](#5).

---

## Core System Architecture

The Agones control plane consists of five primary controllers and one allocation service, all running in the `agones-system` namespace. These components work together to manage GameServer lifecycles, fleet scaling, and allocation requests.

```mermaid
graph TB
    subgraph "Control Plane (agones-system)"
        GSC["gameservers.Controller<br/>(pkg/gameservers/controller.go)"]
        FC["fleets.Controller<br/>(pkg/fleets/controller.go)"]
        GSSC["gameserversets.Controller<br/>(pkg/gameserversets/controller.go)"]
        FASC["fleetautoscalers.Controller<br/>(pkg/fleetautoscalers/controller.go)"]
        HC["HealthController<br/>(pkg/gameservers/health.go)"]
        Allocator["allocator.Allocator<br/>(pkg/gameserverallocations/allocator.go)"]
    end
    
    subgraph "Custom Resources"
        Fleet["Fleet<br/>agones.dev/v1"]
        FAS["FleetAutoscaler<br/>autoscaling.agones.dev/v1"]
        GSS["GameServerSet<br/>agones.dev/v1"]
        GS["GameServer<br/>agones.dev/v1"]
        GSA["GameServerAllocation<br/>allocation.agones.dev/v1"]
    end
    
    subgraph "Kubernetes Resources"
        Pod["Pod<br/>core/v1"]
        Node["Node<br/>core/v1"]
    end
    
    FC -->|"creates/updates"| GSS
    FASC -->|"scales"| Fleet
    GSSC -->|"creates/deletes"| GS
    GSC -->|"creates/manages"| Pod
    HC -->|"monitors"| Pod
    Allocator -->|"updates state"| GS
    
    Fleet -.->|"template"| GSS
    GSS -.->|"template"| GS
    GS -.->|"owns"| Pod
    Pod -.->|"scheduled on"| Node
    
    GSA -.->|"selects from"| GS
```

**Sources:**
- [pkg/gameservers/controller.go:75-108]()
- [cmd/controller/main.go:1-600]()
- [pkg/apis/agones/v1/gameserver.go:192-203]()

---

## Controller Components

### Main Controllers

Each controller runs as a goroutine within the `agones-controller` deployment and follows the Kubernetes controller pattern: watching resources, reconciling state, and updating the API server.

| Controller | Primary Resource | Reconciliation Function | Worker Queues |
|------------|-----------------|------------------------|---------------|
| `gameservers.Controller` | GameServer | `syncGameServer()` | 3 (main, creation, deletion) |
| `fleets.Controller` | Fleet | `syncFleet()` | 1 |
| `gameserversets.Controller` | GameServerSet | `syncGameServerSet()` | 1 |
| `fleetautoscalers.Controller` | FleetAutoscaler | `syncFleetAutoscaler()` | 1 |
| `HealthController` | GameServer (health) | `syncGameServer()` | 1 |

**Controller Initialization Flow:**

```mermaid
sequenceDiagram
    participant Main as main.go
    participant GSC as gameservers.Controller
    participant FC as fleets.Controller
    participant GSSC as gameserversets.Controller
    participant FASC as fleetautoscalers.Controller
    
    Main->>Main: setupLogging()
    Main->>Main: parseEnvFlags()
    Main->>Main: runtime.ParseFeatures()
    
    Main->>GSC: NewController(kubeClient, agonesClient, ...)
    Main->>FC: NewController(...)
    Main->>GSSC: NewController(...)
    Main->>FASC: NewController(...)
    
    Main->>Main: portAllocator.Run(ctx)
    Main->>GSC: Run(ctx, workers)
    Main->>FC: Run(ctx, workers)
    Main->>GSSC: Run(ctx, workers)
    Main->>FASC: Run(ctx, workers)
    
    Note over GSC,FASC: Controllers start informers<br/>and worker queues
```

**Sources:**
- [cmd/controller/main.go:119-600]()
- [pkg/gameservers/controller.go:110-212]()
- [pkg/gameservers/controller.go:393-455]()

---

## Custom Resource Definition Hierarchy

Agones extends Kubernetes with five primary CRDs organized in a hierarchical relationship. Understanding this hierarchy is critical to understanding how game servers are managed.

```mermaid
graph TB
    Fleet["Fleet<br/>agonesv1.Fleet<br/>Spec.Replicas: int32<br/>Spec.Strategy: DeploymentStrategy<br/>Spec.Template: GameServerTemplateSpec"]
    
    FAS["FleetAutoscaler<br/>autoscaling.FleetAutoscaler<br/>Spec.FleetName: string<br/>Spec.Policy: FleetAutoscalerPolicy"]
    
    GSS["GameServerSet<br/>agonesv1.GameServerSet<br/>Spec.Replicas: int32<br/>Spec.Template: GameServerTemplateSpec<br/>(Internal - Created by Fleet)"]
    
    GS["GameServer<br/>agonesv1.GameServer<br/>Spec.Ports: []GameServerPort<br/>Spec.Template: PodTemplateSpec<br/>Status.State: GameServerState"]
    
    GSA["GameServerAllocation<br/>allocationv1.GameServerAllocation<br/>Spec.Selectors: []GameServerSelector<br/>Status.GameServerName: string"]
    
    Pod["Pod<br/>corev1.Pod<br/>(Kubernetes Native)<br/>Spec.Containers: []Container"]
    
    Fleet -->|"owns<br/>fleet.Spec.Template"| GSS
    FAS -->|"watches<br/>fas.Spec.FleetName"| Fleet
    GSS -->|"owns<br/>gss.Spec.Template"| GS
    GS -->|"owns<br/>gs.Spec.Template"| Pod
    GSA -.->|"allocates from<br/>selectors"| GS
    
    Fleet -.->|"FleetNameLabel"| GSS
    GSS -.->|"GameServerSetLabel"| GS
    GS -.->|"GameServerPodLabel"| Pod
```

**Key Labels and Annotations:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `RoleLabel` | `agones.dev/role` | Identifies Agones-managed pods |
| `GameServerPodLabel` | `agones.dev/gameserver` | Links Pod to GameServer |
| `FleetNameLabel` | `agones.dev/fleet` | Links resources to Fleet |
| `GameServerSetLabel` | `agones.dev/gameserverset` | Links GameServer to GameServerSet |
| `GameServerContainerAnnotation` | `agones.dev/container` | Specifies game container |

**Sources:**
- [pkg/apis/agones/v1/gameserver.go:130-173]()
- [site/content/en/docs/Reference/agones_crd_api_reference.html:1-100]()

---

## GameServer State Machine

GameServers transition through a well-defined state machine. The `gameservers.Controller` is responsible for driving these transitions based on Pod events, SDK calls, and health checks.

```mermaid
stateDiagram-v2
    [*] --> PortAllocation: GameServer created
    PortAllocation --> Creating: Port allocated
    Creating --> Starting: Pod created
    Starting --> Scheduled: Pod scheduled
    Scheduled --> RequestReady: SDK.Ready() called
    RequestReady --> Ready: Health check passing
    
    Ready --> Allocated: Allocation
    Ready --> Reserved: SDK.Reserve()
    Ready --> Shutdown: SDK.Shutdown()
    
    Allocated --> Ready: SDK.Ready() (re-ready)
    Allocated --> Shutdown: SDK.Shutdown()
    
    Reserved --> Ready: Timeout/SDK.Ready()
    Reserved --> Allocated: Allocation
    
    Scheduled --> Unhealthy: Health check fails
    RequestReady --> Unhealthy: Health check fails
    Ready --> Unhealthy: Health check fails
    Allocated --> Unhealthy: Health check fails
    
    Creating --> Error: Pod creation fails
    Starting --> Error: Pod startup fails
    
    Shutdown --> [*]: Pod deleted
    Unhealthy --> [*]: Pod deleted
    Error --> [*]: Pod deleted
    
    note right of PortAllocation: syncGameServerPortAllocationState()
    note right of Creating: syncGameServerCreatingState()
    note right of Starting: syncGameServerStartingState()
    note right of Scheduled: Pod.Spec.NodeName set
    note right of RequestReady: syncGameServerRequestReadyState()
    note right of Shutdown: syncGameServerShutdownState()
```

**State Constants:**

```go
// From pkg/apis/agones/v1/gameserver.go
const (
    GameServerStatePortAllocation  // Initial state
    GameServerStateCreating        // Creating Pod
    GameServerStateStarting        // Pod starting
    GameServerStateScheduled       // Pod scheduled
    GameServerStateRequestReady    // SDK.Ready() called
    GameServerStateReady           // Ready for allocation
    GameServerStateShutdown        // Shutting down
    GameServerStateError           // Unrecoverable error
    GameServerStateUnhealthy       // Health check failed
    GameServerStateReserved        // Reserved (not allocatable)
    GameServerStateAllocated       // Allocated to session
)
```

**Sources:**
- [pkg/apis/agones/v1/gameserver.go:38-75]()
- [pkg/gameservers/controller.go:457-502]()
- [test/e2e/gameserver_test.go:55-85]()

---

## Reconciliation Loop

All controllers follow the standard Kubernetes reconciliation pattern. The GameServer controller is the most complex, with separate worker queues for creation, deletion, and general updates.

```mermaid
sequenceDiagram
    participant Informer as Informer Cache
    participant Queue as Worker Queue
    participant Ctrl as Controller.syncGameServer()
    participant K8s as Kubernetes API
    
    Note over Informer: Watch GameServer resources
    Informer->>Queue: Enqueue("namespace/name")
    
    loop Worker Processing
        Queue->>Ctrl: key = "namespace/name"
        Ctrl->>Informer: Get GameServer from cache
        
        alt DeletionTimestamp set
            Ctrl->>Ctrl: syncGameServerDeletionTimestamp()
            Ctrl->>K8s: Delete Pod
            Ctrl->>K8s: Remove finalizer
        else State == PortAllocation
            Ctrl->>Ctrl: syncGameServerPortAllocationState()
            Ctrl->>Ctrl: portAllocator.Allocate(gs)
            Ctrl->>K8s: Update GameServer (state=Creating)
        else State == Creating
            Ctrl->>Ctrl: syncGameServerCreatingState()
            Ctrl->>K8s: Create Pod
            Ctrl->>K8s: Update GameServer (state=Starting)
        else State == Starting
            Ctrl->>Ctrl: syncGameServerStartingState()
            Ctrl->>K8s: Check Pod scheduled
            Ctrl->>K8s: Update GameServer (state=Scheduled)
        else State == RequestReady
            Ctrl->>Ctrl: syncGameServerRequestReadyState()
            Ctrl->>K8s: Update GameServer (state=Ready)
        else State == Shutdown
            Ctrl->>Ctrl: syncGameServerShutdownState()
            Ctrl->>K8s: Delete Pod
        end
        
        Ctrl-->>Queue: Done
    end
```

**Key Reconciliation Functions:**

| Function | File Location | Purpose |
|----------|---------------|---------|
| `syncGameServer()` | [pkg/gameservers/controller.go:459-502]() | Main reconciliation entry point |
| `syncGameServerDeletionTimestamp()` | [pkg/gameservers/controller.go:504-547]() | Handle GameServer deletion |
| `syncGameServerPortAllocationState()` | [pkg/gameservers/controller.go:549-570]() | Allocate dynamic ports |
| `syncGameServerCreatingState()` | [pkg/gameservers/controller.go:572-622]() | Create backing Pod |
| `syncGameServerStartingState()` | [pkg/gameservers/controller.go:804-890]() | Wait for Pod scheduling |
| `syncGameServerRequestReadyState()` | [pkg/gameservers/controller.go:892-968]() | Transition to Ready |
| `syncDevelopmentGameServer()` | [pkg/gameservers/controller.go:624-665]() | Handle dev GameServers |
| `syncGameServerShutdownState()` | [pkg/gameservers/controller.go:1079-1149]() | Clean up on shutdown |

**Sources:**
- [pkg/gameservers/controller.go:457-502]()
- [pkg/gameservers/controller.go:228-242]()

---

## Port Allocation

Port allocation is handled by the `portallocator.Interface` before Pod creation. The system supports four port policies with different allocation strategies.

```mermaid
graph TB
    GS["GameServer<br/>State: PortAllocation"]
    PA["portallocator.Allocate(gs)"]
    
    subgraph "Port Policies"
        Dynamic["Dynamic<br/>System allocates hostPort"]
        Static["Static<br/>User defines hostPort"]
        Passthrough["Passthrough<br/>containerPort = hostPort"]
        None["None<br/>No hostPort mapping"]
    end
    
    subgraph "Port Ranges"
        Default["default range<br/>minPort-maxPort"]
        Additional["additional ranges<br/>custom port pools"]
    end
    
    GS -->|"gs.Spec.Ports[]"| PA
    
    PA -->|"PortPolicy=Dynamic"| Dynamic
    PA -->|"PortPolicy=Static"| Static
    PA -->|"PortPolicy=Passthrough"| Passthrough
    PA -->|"PortPolicy=None"| None
    
    Dynamic -->|"allocate from"| Default
    Dynamic -->|"or from"| Additional
    Passthrough -->|"allocate from"| Default
    Passthrough -->|"or from"| Additional
    
    Static -.->|"validate"| PA
    None -.->|"skip"| PA
    
    PA -->|"gs.Spec.Ports[].HostPort set"| GS2["GameServer<br/>State: Creating"]
```

**Port Policy Constants:**

```go
// From pkg/apis/agones/v1/gameserver.go
const (
    Static      PortPolicy = "Static"      // User-defined port
    Dynamic     PortPolicy = "Dynamic"     // System-allocated port
    Passthrough PortPolicy = "Passthrough" // containerPort = hostPort
    None        PortPolicy = "None"        // No host port
)
```

**Sources:**
- [pkg/gameservers/controller.go:549-570]()
- [pkg/apis/agones/v1/gameserver.go:78-92]()
- [site/content/en/docs/Reference/gameserver.md:31-50]()

---

## Fleet Scaling and Rolling Updates

Fleets manage GameServerSets, which in turn manage GameServers. The Fleet controller implements rolling updates similar to Kubernetes Deployments.

```mermaid
sequenceDiagram
    participant User
    participant Fleet as fleets.Controller
    participant GSS1 as GameServerSet (old)
    participant GSS2 as GameServerSet (new)
    participant GS as GameServers
    
    User->>Fleet: Update Fleet.Spec.Template
    Note over Fleet: Detect template change
    
    Fleet->>GSS2: Create new GameServerSet
    Fleet->>GSS2: Set replicas = 0
    
    loop Rolling Update
        Fleet->>Fleet: Calculate maxSurge, maxUnavailable
        Fleet->>GSS2: Increase replicas by maxSurge
        Fleet->>GSS2: Wait for Ready GameServers
        Fleet->>GSS1: Decrease replicas by maxUnavailable
        Fleet->>GSS1: Wait for deletion
    end
    
    Fleet->>GSS1: Set replicas = 0
    Fleet->>GSS1: Delete when no allocated GameServers
    
    Note over GSS2: Now active GameServerSet
```

**Scheduling Strategies:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `Packed` | Bin-pack GameServers on nodes | Dynamic clusters (cloud) |
| `Distributed` | Spread GameServers across nodes | Static clusters (on-prem) |

**Sources:**
- [test/e2e/fleet_test.go:391-580]()
- [site/content/en/docs/Reference/fleet.md:32-46]()
- [examples/fleet.yaml:41-52]()

---

## Health Checking

The `HealthController` monitors GameServer health through the SDK health endpoint. Failed health checks transition GameServers to Unhealthy state.

```mermaid
graph TB
    HC["HealthController<br/>(pkg/gameservers/health.go)"]
    GS["GameServer<br/>Status.State: Ready"]
    Pod["Pod<br/>SDK Sidecar Container"]
    
    HC -->|"HTTP GET"| Health["/gshealthz endpoint<br/>SDK Sidecar:8080"]
    Health -->|"in Pod"| Pod
    
    Pod -->|"200 OK"| HC
    Pod -->|"Timeout/Error"| HC
    
    HC -->|"Success"| Keep["Keep Ready state"]
    HC -->|"Failure > FailureThreshold"| Update["Update to Unhealthy"]
    
    Update -->|"K8s API"| GS2["GameServer<br/>Status.State: Unhealthy"]
    
    subgraph "Health Config"
        Disabled["health.Disabled: bool"]
        Initial["health.InitialDelaySeconds: int32"]
        Period["health.PeriodSeconds: int32"]
        Threshold["health.FailureThreshold: int32"]
    end
```

**Health Check Implementation:**

The health controller runs a separate goroutine for each GameServer in Ready/Allocated/Reserved states, performing periodic HTTP health checks against the SDK sidecar.

**Sources:**
- [pkg/gameservers/controller.go:155-159]()
- [site/content/en/docs/Reference/gameserver.md:52-62]()
- [test/e2e/gameserver_test.go:241-259]()

---

## SDK Server Integration

The SDK Server runs as a sidecar container in every GameServer Pod, providing the SDK interface that game servers use to interact with Agones.

```mermaid
graph TB
    subgraph "GameServer Pod"
        Game["Game Container<br/>game server process"]
        SDK["SDK Sidecar<br/>cmd/sdk-server/main.go"]
        
        Game -->|"gRPC :9357<br/>HTTP :9358"| SDK
    end
    
    SDK -->|"Update GameServer"| API["Kubernetes API<br/>PATCH /gameservers/{name}"]
    
    subgraph "SDK Methods"
        Ready["Ready()"]
        Allocate["Allocate()"]
        Shutdown["Shutdown()"]
        SetLabel["SetLabel(key, val)"]
        Reserve["Reserve(seconds)"]
        Health["Health() stream"]
    end
    
    Game -.->|"calls"| Ready
    Game -.->|"calls"| Allocate
    Game -.->|"calls"| Shutdown
    Game -.->|"calls"| SetLabel
    Game -.->|"calls"| Reserve
    Game -.->|"streams"| Health
    
    SDK -->|"worker queue<br/>rate-limited"| API
```

**SDK Server Configuration:**

```yaml
# From examples/gameserver.yaml
sdkServer:
  logLevel: Info  # Info, Debug, Error, Trace
  grpcPort: 9357
  httpPort: 9358
```

**Sources:**
- [pkg/gameservers/controller.go:721-802]()
- [site/content/en/docs/Reference/gameserver.md:64-77]()
- [examples/gameserver.yaml:76-78]()

---

## Worker Queue Architecture

Controllers use rate-limited worker queues to batch operations and prevent API server overload. The GameServer controller uses three separate queues for different operation types.

```mermaid
graph LR
    subgraph "GameServer Controller"
        Informer["Informer Cache"]
        
        Informer -->|"PortAllocation<br/>Creating"| CQ["creationWorkerQueue<br/>fastRateLimiter()"]
        Informer -->|"Shutdown"| DQ["deletionWorkerQueue<br/>fastRateLimiter()"]
        Informer -->|"other states"| WQ["workerqueue<br/>fastRateLimiter()"]
        
        CQ --> Workers1["Workers (parallel)"]
        DQ --> Workers2["Workers (parallel)"]
        WQ --> Workers3["Workers (parallel)"]
        
        Workers1 --> Sync["syncGameServer(ctx, key)"]
        Workers2 --> Sync
        Workers3 --> Sync
    end
    
    Sync -->|"K8s API calls"| API["Kubernetes API"]
```

**Rate Limiter Configuration:**

```go
// From pkg/gameservers/controller.go:244-251
func fastRateLimiter() workqueue.RateLimiter {
    const numFastRetries = 5
    const fastDelay = 20 * time.Millisecond
    const slowDelay = 500 * time.Millisecond
    
    return workqueue.NewItemFastSlowRateLimiter(
        fastDelay, slowDelay, numFastRetries)
}
```

**Sources:**
- [pkg/gameservers/controller.go:169-174]()
- [pkg/gameservers/controller.go:228-242]()
- [pkg/gameservers/controller.go:244-251]()

---

## Cross-Component Data Flow

This diagram shows how a typical game server lifecycle flows through the various components.

```mermaid
sequenceDiagram
    participant User
    participant Fleet as fleets.Controller
    participant GSS as gameserversets.Controller
    participant GS as gameservers.Controller
    participant PA as PortAllocator
    participant K8s as Kubernetes API
    participant Pod
    participant SDK as SDK Sidecar
    participant Alloc as allocator.Allocator
    participant Health as HealthController
    
    User->>K8s: Create Fleet
    K8s->>Fleet: Watch event
    Fleet->>K8s: Create GameServerSet
    K8s->>GSS: Watch event
    GSS->>K8s: Create GameServer (state=PortAllocation)
    
    K8s->>GS: Watch event
    GS->>PA: Allocate port
    PA-->>GS: hostPort assigned
    GS->>K8s: Update (state=Creating)
    
    GS->>K8s: Create Pod (with SDK sidecar)
    K8s->>Pod: Schedule & Start
    Pod->>SDK: Start SDK server
    
    GS->>K8s: Update (state=Starting)
    GS->>K8s: Update (state=Scheduled)
    
    Pod->>SDK: Game calls SDK.Ready()
    SDK->>K8s: PATCH GameServer (state=RequestReady)
    K8s->>GS: Watch event
    GS->>K8s: Update (state=Ready)
    
    Health->>SDK: HTTP /gshealthz
    SDK-->>Health: 200 OK
    
    User->>Alloc: GameServerAllocation request
    Alloc->>K8s: Find Ready GameServer
    Alloc->>K8s: PATCH (state=Allocated)
    K8s->>GS: Watch event
    
    Pod->>SDK: Game calls SDK.Shutdown()
    SDK->>K8s: PATCH (state=Shutdown)
    K8s->>GS: Watch event
    GS->>K8s: Delete Pod
```

**Sources:**
- [test/e2e/gameserver_test.go:55-150]()
- [pkg/gameservers/controller.go:457-502]()

---

## Development vs Production GameServers

Agones supports "development" GameServers for local testing. These bypass normal lifecycle management and don't create Pods.

```mermaid
graph TB
    GS["GameServer"]
    Check{{"HasDevAddress()<br/>annotation?"}}
    
    GS --> Check
    
    Check -->|"Yes"| Dev["Development Mode<br/>syncDevelopmentGameServer()"]
    Check -->|"No"| Prod["Production Mode<br/>Normal lifecycle"]
    
    Dev --> DevFlow["• No Pod created<br/>• State: Creating → Ready<br/>• Uses dev-address annotation<br/>• Ports from spec"]
    
    Prod --> ProdFlow["• Pod created<br/>• Full state machine<br/>• Dynamic port allocation<br/>• Health checking"]
    
    subgraph "Dev Annotation"
        Annot["metadata.annotations:<br/>  agones.dev/dev-address: '192.168.1.100'"]
    end
```

**Sources:**
- [pkg/gameservers/controller.go:624-665]()
- [pkg/apis/agones/v1/gameserver.go:144-147]()
- [test/e2e/gameserver_test.go:552-648]()

---

# Page: GameServer Lifecycle Management

# GameServer Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/agones_crd_api_reference.html
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This document details how the GameServer controller manages the lifecycle of individual GameServer resources, from creation through deletion. It covers the state machine transitions, Pod creation, port allocation, health checking, and the internal controller logic that orchestrates these operations.

For information about managing groups of GameServers, see [Fleet Management](#6.2). For allocation logic, see [GameServer Allocation](#6.3). For SDK server implementation details, see [SDK Server Implementation](#6.5).

---

## GameServer State Machine

A GameServer progresses through a defined set of states during its lifecycle. The controller monitors and transitions GameServers between these states based on Pod conditions, SDK calls, and health checks.

```mermaid
stateDiagram-v2
    [*] --> PortAllocation: GameServer Created
    PortAllocation --> Creating: Port Assigned
    Creating --> Starting: Pod Created
    Starting --> Scheduled: Pod Scheduled
    Scheduled --> RequestReady: SDK.Ready()
    RequestReady --> Ready: State Updated
    Ready --> Reserved: SDK.Reserve()
    Reserved --> Ready: Timeout/SDK.Ready()
    Reserved --> Allocated: SDK.Allocate()/Allocation
    Ready --> Allocated: SDK.Allocate()/Allocation
    Allocated --> Ready: SDK.Ready()
    Allocated --> Shutdown: SDK.Shutdown()
    Ready --> Shutdown: SDK.Shutdown()
    Reserved --> Shutdown: SDK.Shutdown()
    
    Scheduled --> Unhealthy: Health Check Failed
    RequestReady --> Unhealthy: Health Check Failed
    Ready --> Unhealthy: Health Check Failed
    Reserved --> Unhealthy: Health Check Failed
    Allocated --> Unhealthy: Health Check Failed
    
    Creating --> Error: Pod Creation Failed
    Starting --> Error: Invalid Configuration
    
    Shutdown --> [*]: Pod Deleted
    Unhealthy --> [*]: Pod Deleted
    Error --> [*]: Manual Cleanup
```

**State Definitions:**

| State | Description | Terminal |
|-------|-------------|----------|
| `PortAllocation` | GameServer needs dynamic port assignment | No |
| `Creating` | GameServer is ready for Pod creation | No |
| `Starting` | Pod is being created but not yet scheduled | No |
| `Scheduled` | Pod has been assigned to a node | No |
| `RequestReady` | SDK has called Ready(), transition pending | No |
| `Ready` | GameServer is ready to accept player connections | No |
| `Reserved` | GameServer is reserved for a future allocation | No |
| `Allocated` | GameServer has been allocated to a game session | No |
| `Shutdown` | GameServer is shutting down | Yes |
| `Error` | Unrecoverable error occurred | Yes |
| `Unhealthy` | Health checks failed | Yes |

**Sources:** [pkg/apis/agones/v1/gameserver.go:38-75](), [site/content/en/docs/Reference/gameserver.md:1-280]()

---

## Controller Architecture

The GameServer controller is the central component responsible for reconciling GameServer resources with their backing Kubernetes Pods.

```mermaid
graph TB
    subgraph "Controller Queues"
        MainQueue["workerqueue<br/>(General Operations)"]
        CreationQueue["creationWorkerQueue<br/>(Port Allocation & Pod Creation)"]
        DeletionQueue["deletionWorkerQueue<br/>(Shutdown & Cleanup)"]
    end
    
    subgraph "Sub-Controllers"
        HealthController["HealthController<br/>Monitors health checks"]
        MigrationController["MigrationController<br/>Syncs Pod port changes"]
        MissingPodController["MissingPodController<br/>Detects missing Pods"]
        SucceededController["SucceededController<br/>Handles clean exits (Sidecar feature)"]
    end
    
    subgraph "Core Controller"
        SyncGameServer["syncGameServer()"]
        
        subgraph "Sync Methods"
            SyncDeletion["syncGameServerDeletionTimestamp()"]
            SyncPortAlloc["syncGameServerPortAllocationState()"]
            SyncCreating["syncGameServerCreatingState()"]
            SyncStarting["syncGameServerStartingState()"]
            SyncRequestReady["syncGameServerRequestReadyState()"]
            SyncDev["syncDevelopmentGameServer()"]
            SyncShutdown["syncGameServerShutdownState()"]
        end
    end
    
    subgraph "External Dependencies"
        PortAllocator["PortAllocator<br/>Assigns host ports"]
        PodGetter["Kubernetes Pod API"]
        GameServerGetter["Agones GameServer API"]
    end
    
    MainQueue --> SyncGameServer
    CreationQueue --> SyncGameServer
    DeletionQueue --> SyncGameServer
    
    SyncGameServer --> SyncDeletion
    SyncDeletion --> SyncPortAlloc
    SyncPortAlloc --> SyncCreating
    SyncCreating --> SyncStarting
    SyncStarting --> SyncRequestReady
    SyncRequestReady --> SyncDev
    SyncDev --> SyncShutdown
    
    SyncPortAlloc --> PortAllocator
    SyncCreating --> PodGetter
    SyncDeletion --> PodGetter
    SyncGameServer --> GameServerGetter
    
    HealthController -.->|Updates state| GameServerGetter
    MigrationController -.->|Updates ports| GameServerGetter
    MissingPodController -.->|Marks Unhealthy| GameServerGetter
    SucceededController -.->|Handles Pod completion| GameServerGetter
```

**Controller Components:**

- **Main Controller** ([pkg/gameservers/controller.go:75-108]()): Orchestrates GameServer reconciliation
- **Worker Queues** ([pkg/gameservers/controller.go:104-106]()): Three separate queues for creation, deletion, and general operations
- **Sub-Controllers** ([pkg/gameservers/controller.go:100-103]()): Specialized controllers for specific lifecycle aspects

**Queue Routing Logic:**

GameServers are enqueued to different queues based on their state ([pkg/gameservers/controller.go:228-242]()):

```
PortAllocation, Creating → creationWorkerQueue
Shutdown → deletionWorkerQueue
All other states → workerqueue
```

**Sources:** [pkg/gameservers/controller.go:75-212](), [pkg/gameservers/controller.go:393-455]()

---

## Lifecycle Phases

### Phase 1: Port Allocation

When a GameServer is created with `Dynamic` or `Passthrough` port policies, it enters the `PortAllocation` state. The controller assigns available host ports from configured port ranges.

```mermaid
sequenceDiagram
    participant GS as GameServer
    participant Controller as Controller.syncGameServer
    participant PortAllocator as PortAllocator
    participant K8s as Kubernetes API
    
    Note over GS: State: PortAllocation
    Controller->>Controller: syncGameServerPortAllocationState()
    Controller->>PortAllocator: Allocate(gameServer)
    PortAllocator->>PortAllocator: Find free ports in range
    PortAllocator-->>Controller: GameServer with assigned ports
    Controller->>Controller: Set state = Creating
    Controller->>K8s: Update GameServer
    K8s-->>Controller: Updated GameServer
    Note over GS: State: Creating
```

**Port Policy Behavior:**

| Policy | Host Port | Container Port | Behavior |
|--------|-----------|----------------|----------|
| `Dynamic` | Auto-assigned | User-defined | Controller picks available port |
| `Static` | User-defined | User-defined | Controller validates availability |
| `Passthrough` | Auto-assigned | Set to host port | Container sees same port as host |
| `None` | Ignored | User-defined (optional) | No host port exposure |

**Key Code Paths:**

- Port allocation check: [pkg/gameservers/controller.go:550-570]()
- Port allocator integration: [pkg/gameservers/controller.go:555-567]()
- Port deallocation on failure: [pkg/gameservers/controller.go:565]()

**Sources:** [pkg/gameservers/controller.go:549-570](), [pkg/apis/agones/v1/gameserver.go:78-92](), [site/content/en/docs/Reference/gameserver.md:136-141]()

---

### Phase 2: Pod Creation

Once a GameServer is in the `Creating` state, the controller creates a backing Pod with the game server container and the SDK sidecar.

```mermaid
graph LR
    subgraph "GameServer Spec"
        GSTemplate["spec.template<br/>(PodTemplateSpec)"]
        GSPorts["spec.ports[]"]
        GSContainer["spec.container"]
        GSHealth["spec.health"]
    end
    
    subgraph "Controller Processing"
        CreatePod["createGameServerPod()"]
        AddSidecar["sidecar()"]
        AddHealth["addGameServerHealthCheck()"]
        AddSDKEnv["addSDKServerEnvVars()"]
        DisableServiceAccount["DisableServiceAccount()"]
    end
    
    subgraph "Generated Pod"
        PodSpec["Pod Spec"]
        GameContainer["Game Container"]
        SidecarContainer["agones-gameserver-sidecar"]
        HealthProbe["Health Probe Container"]
    end
    
    GSTemplate --> CreatePod
    GSPorts --> CreatePod
    GSContainer --> CreatePod
    GSHealth --> CreatePod
    
    CreatePod --> AddSidecar
    CreatePod --> AddHealth
    CreatePod --> AddSDKEnv
    CreatePod --> DisableServiceAccount
    
    AddSidecar --> SidecarContainer
    AddHealth --> HealthProbe
    CreatePod --> GameContainer
    
    GameContainer --> PodSpec
    SidecarContainer --> PodSpec
    HealthProbe --> PodSpec
```

**Pod Creation Steps:**

1. **Sidecar Injection** ([pkg/gameservers/controller.go:721-802]()): 
   - Creates `agones-gameserver-sidecar` container
   - Configured with SDK ports (gRPC: 9357, HTTP: 9358)
   - Resource limits from controller flags
   - Security context (runs as non-root user)

2. **Health Check Configuration** ([pkg/gameservers/controller.go:804-877]()): 
   - Adds health checking container if health is enabled
   - HTTP probe configuration: `/gshealthz` endpoint
   - Timeouts based on `spec.health` configuration

3. **Environment Variables** ([pkg/gameservers/controller.go:879-906]()): 
   - `GAMESERVER_NAME`, `POD_NAMESPACE`
   - `FEATURE_GATES` for feature flag propagation
   - Port information for `Passthrough` policy

4. **Service Account Setup** ([pkg/gameservers/controller.go:681-687]()): 
   - Uses `agones-sdk` service account by default
   - Disables service account token mounting for security

**Error Handling:**

- Invalid Pod configuration → GameServer moves to `Error` state ([pkg/gameservers/controller.go:702-709]())
- Forbidden Pod creation → GameServer moves to `Error` state ([pkg/gameservers/controller.go:706-709]())
- Already exists error → Silently continues ([pkg/gameservers/controller.go:699-701]())

**Sources:** [pkg/gameservers/controller.go:667-719](), [pkg/gameservers/controller.go:721-906]()

---

### Phase 3: Startup and Scheduling

After Pod creation, the GameServer transitions through `Starting` and `Scheduled` states as Kubernetes schedules and starts the Pod.

```mermaid
sequenceDiagram
    participant Controller as GameServer Controller
    participant K8s as Kubernetes API
    participant Scheduler as Kubernetes Scheduler
    participant Kubelet as Kubelet (Node)
    participant Pod as GameServer Pod
    
    Note over Controller: State: Creating
    Controller->>K8s: Create Pod
    K8s-->>Controller: Pod created
    Controller->>K8s: Update GameServer state=Starting
    Note over Controller: State: Starting
    
    Scheduler->>K8s: Assign Pod to Node
    K8s->>Kubelet: Start Pod
    Kubelet->>Pod: Pull images & start containers
    
    loop Pod Watch Events
        K8s->>Controller: Pod updated (NodeName set)
        Controller->>Controller: syncGameServerStartingState()
        Controller->>Controller: Check Pod.Spec.NodeName != ""
    end
    
    Controller->>K8s: Get Node details
    K8s-->>Controller: Node info (IPs, addresses)
    Controller->>Controller: Populate Status.Address, Status.Addresses
    Controller->>K8s: Update GameServer state=Scheduled
    Note over Controller: State: Scheduled
```

**Starting State Logic** ([pkg/gameservers/controller.go:908-987]()):

1. Waits for Pod to have `Spec.NodeName` populated
2. Retrieves node information to populate GameServer addresses
3. Sets `Status.Address` (primary node address)
4. Sets `Status.Addresses` (all node addresses + Pod IP)
5. Sets `Status.NodeName`
6. Transitions to `Scheduled` state

**Address Resolution:**

The controller prioritizes node addresses in this order ([pkg/gameservers/controller.go:1327-1352]()):
1. External IP
2. Internal IP
3. External DNS
4. Internal DNS
5. Hostname

**TCPUDP Protocol Handling:**

For ports with `Protocol: TCPUDP`, the controller creates separate TCP and UDP port entries ([pkg/gameservers/controller.go:588-603]()):
- Original port gets `-tcp` suffix and TCP protocol
- Duplicate port gets `-udp` suffix and UDP protocol
- Both use the same host port

**Sources:** [pkg/gameservers/controller.go:908-987](), [pkg/gameservers/controller.go:1327-1352](), [pkg/gameservers/controller.go:574-622]()

---

### Phase 4: Health Checking

The HealthController continuously monitors GameServer health through HTTP probes to the game server container.

```mermaid
graph TB
    subgraph "HealthController"
        HealthWorkerQueue["Health Worker Queue"]
        SyncHealth["syncGameServer()"]
        HealthCheck["HTTP GET /gshealthz"]
    end
    
    subgraph "GameServer States"
        Scheduled["Scheduled"]
        RequestReady["RequestReady"]
        Ready["Ready"]
        Reserved["Reserved"]
        Allocated["Allocated"]
    end
    
    subgraph "Health Check Flow"
        CheckDisabled{"Health<br/>Disabled?"}
        CheckFailed{"Check<br/>Failed?"}
        IncrementFailures["Increment<br/>FailureCount"]
        CheckThreshold{"Failures >=<br/>Threshold?"}
        MarkUnhealthy["Update state=Unhealthy"]
        ResetFailures["Reset FailureCount"]
    end
    
    Scheduled --> HealthWorkerQueue
    RequestReady --> HealthWorkerQueue
    Ready --> HealthWorkerQueue
    Reserved --> HealthWorkerQueue
    Allocated --> HealthWorkerQueue
    
    HealthWorkerQueue --> SyncHealth
    SyncHealth --> CheckDisabled
    CheckDisabled -->|No| HealthCheck
    CheckDisabled -->|Yes| ResetFailures
    
    HealthCheck --> CheckFailed
    CheckFailed -->|Yes| IncrementFailures
    CheckFailed -->|No| ResetFailures
    
    IncrementFailures --> CheckThreshold
    CheckThreshold -->|Yes| MarkUnhealthy
    CheckThreshold -->|No| ResetFailures
```

**Health Check Configuration:**

The health probe configuration is set in `spec.health` ([pkg/apis/agones/v1/gameserver.go:273-291]()):

```yaml
health:
  disabled: false              # Enable/disable health checking
  initialDelaySeconds: 5       # Delay before first check
  periodSeconds: 5             # Interval between checks
  failureThreshold: 3          # Consecutive failures before Unhealthy
```

**Health Check Mechanism:**

1. **Probe Execution** ([pkg/gameservers/health.go]()): HTTP GET to `http://{pod-ip}:8080/gshealthz`
2. **Failure Tracking** ([pkg/gameservers/health.go]()): Maintains failure count per GameServer
3. **State Transition**: When failures reach threshold, GameServer → `Unhealthy`

**SDK Health Reporting:**

The SDK maintains health by calling `SDK.Health()` periodically. If the game server doesn't call this within the `periodSeconds` window, health checks fail ([pkg/sdkserver/sdkserver.go:713-738]()).

**Container Restart Handling:**

The controller tracks the container ID when a GameServer becomes Ready ([pkg/gameservers/controller.go:1086-1093]()). If the container restarts after Ready, the GameServer transitions to Unhealthy ([pkg/gameservers/health.go]()).

**Sources:** [pkg/gameservers/health.go](), [pkg/gameservers/controller.go:156](), [site/content/en/docs/Reference/gameserver.md:52-62]()

---

### Phase 5: Ready State Transition

A GameServer moves to `Ready` state when the SDK calls `Ready()`, signaling that the game server is prepared to accept players.

```mermaid
sequenceDiagram
    participant Game as Game Server Process
    participant SDK as SDK Client
    participant Sidecar as SDK Server Sidecar
    participant K8s as Kubernetes API
    participant Controller as GameServer Controller
    
    Note over Game: Starting up...
    Game->>SDK: SDK.Ready()
    SDK->>Sidecar: gRPC Ready() call
    Sidecar->>Sidecar: Enqueue update
    Sidecar->>K8s: PATCH GameServer<br/>state=RequestReady
    K8s->>Controller: Watch event
    
    Controller->>Controller: syncGameServerRequestReadyState()
    Controller->>Controller: Validate state transition
    Controller->>K8s: Update GameServer<br/>state=Ready
    Note over Controller: State: Ready
    
    Controller->>K8s: Add annotation<br/>agones.dev/ready-container-id
    Note over Controller: Container ID tracked<br/>for restart detection
```

**RequestReady → Ready Transition:**

The `RequestReady` state is a transient state set by the SDK server. The controller validates and completes the transition ([pkg/gameservers/controller.go:989-1023]()):

1. Verifies GameServer is not being deleted
2. Checks current state is `RequestReady`
3. Updates state to `Ready`
4. Records container ID in annotations for restart detection

**Container ID Annotation:**

The `agones.dev/ready-container-id` annotation stores the container ID when Ready is first achieved ([pkg/gameservers/controller.go:1086-1093]()). This enables the HealthController to detect container restarts and mark the GameServer as Unhealthy.

**Sources:** [pkg/gameservers/controller.go:989-1023](), [pkg/gameservers/controller.go:1079-1149](), [pkg/sdkserver/sdkserver.go:648-676]()

---

### Phase 6: Allocation and Reservation

GameServers in `Ready` state can be allocated to game sessions or reserved for future allocation.

```mermaid
stateDiagram-v2
    Ready --> Reserved: SDK.Reserve(seconds)
    Reserved --> Ready: Timeout expires
    Reserved --> Ready: SDK.Ready()
    Reserved --> Allocated: SDK.Allocate() / GameServerAllocation
    Ready --> Allocated: SDK.Allocate() / GameServerAllocation
    Allocated --> Ready: SDK.Ready()
```

**Reservation:**

- **Purpose**: Temporarily prevent a GameServer from being allocated or scaled down
- **Duration**: Specified in seconds, or 0 for indefinite reservation
- **Timeout**: Controller automatically returns GameServer to Ready when reservation expires
- **SDK Call**: `SDK.Reserve(duration)`

**Allocation:**

- **Via SDK**: Game server can self-allocate using `SDK.Allocate()`
- **Via Allocation API**: External systems allocate using `GameServerAllocation` resources
- **State Change**: `Ready` or `Reserved` → `Allocated`
- **Return to Ready**: Allocated GameServers can return to Ready via `SDK.Ready()`

**Sources:** [pkg/apis/agones/v1/gameserver.go:46-74](), [site/content/en/docs/Reference/gameserver.md:1-280](), [test/e2e/gameserver_test.go:859-913]()

---

### Phase 7: Shutdown and Deletion

GameServers can be shut down explicitly via the SDK or deleted via Kubernetes API.

```mermaid
sequenceDiagram
    participant Game as Game Server Process
    participant SDK as SDK Client
    participant Sidecar as SDK Server Sidecar
    participant K8s as Kubernetes API
    participant Controller as GameServer Controller
    participant Pod as GameServer Pod
    
    Game->>SDK: SDK.Shutdown()
    SDK->>Sidecar: gRPC Shutdown() call
    Sidecar->>K8s: PATCH GameServer<br/>state=Shutdown
    K8s->>Controller: Watch event
    
    Controller->>Controller: syncGameServerShutdownState()
    Controller->>K8s: Delete GameServer
    K8s->>Controller: Watch event (DeletionTimestamp set)
    
    Controller->>Controller: syncGameServerDeletionTimestamp()
    Controller->>K8s: Get Pod
    K8s-->>Controller: Pod exists
    Controller->>K8s: Delete Pod
    
    loop Wait for Pod deletion
        Controller->>K8s: Get Pod
        K8s-->>Controller: Pod not found
    end
    
    Controller->>Controller: Remove finalizers
    Controller->>K8s: Update GameServer (remove finalizers)
    K8s->>K8s: Delete GameServer
```

**Shutdown Flow:**

1. **SDK Shutdown** ([pkg/sdkserver/sdkserver.go:678-688]()): Game calls `SDK.Shutdown()`
2. **State Transition**: GameServer → `Shutdown` state
3. **Controller Deletion** ([pkg/gameservers/controller.go:1025-1033]()): Controller deletes GameServer resource
4. **Finalizer Processing** ([pkg/gameservers/controller.go:504-547]()): Controller removes finalizers after Pod deletion

**Deletion Timestamp Handling:**

When a GameServer has a deletion timestamp set ([pkg/gameservers/controller.go:508-547]()):

1. If Pod exists and isn't deleting → Delete Pod
2. If Pod is gone → Remove finalizer `agones.dev/controller`
3. GameServer is garbage collected by Kubernetes

**Sidecar Container Feature:**

With the `FeatureSidecarContainers` feature gate enabled, the SDK Server runs as a native sidecar. When the game container exits cleanly (exit code 0), the Pod completes and the GameServer is deleted ([pkg/gameservers/succeeded.go]()).

**Sources:** [pkg/gameservers/controller.go:504-547](), [pkg/gameservers/controller.go:1025-1077](), [pkg/sdkserver/sdkserver.go:678-688]()

---

## Special Cases

### Development Mode

Development GameServers enable local testing without requiring Pod deployment. They are identified by the `agones.dev/dev-address` annotation.

```mermaid
graph LR
    subgraph "Development GameServer"
        DevAnnotation["agones.dev/dev-address<br/>= '192.168.1.100'"]
        StaticPorts["spec.ports[]<br/>portPolicy: Static"]
    end
    
    subgraph "Controller Behavior"
        CheckDevMode{"Has dev-address<br/>annotation?"}
        SkipPodCreation["Skip Pod creation"]
        DirectToReady["State: Creating → Ready"]
        PopulateStatus["Status.Address = dev-address<br/>Status.Ports = spec.ports"]
    end
    
    subgraph "Local Process"
        GameProcess["Game Server Process<br/>(Running on developer machine)"]
        LocalSDK["Local SDK Server"]
    end
    
    DevAnnotation --> CheckDevMode
    StaticPorts --> CheckDevMode
    CheckDevMode -->|Yes| SkipPodCreation
    SkipPodCreation --> DirectToReady
    DirectToReady --> PopulateStatus
    
    GameProcess --> LocalSDK
    LocalSDK -.->|HTTP/gRPC| PopulateStatus
```

**Development Mode Behavior:**

1. **No Pod Creation** ([pkg/gameservers/controller.go:578-580]()): Controller skips `createGameServerPod()`
2. **Immediate Ready** ([pkg/gameservers/controller.go:624-665]()): Transitions `Creating` → `Ready` directly
3. **Address Population** ([pkg/gameservers/controller.go:655-657]()): Uses annotation value as `Status.Address`
4. **Port Assignment** ([pkg/gameservers/controller.go:650-652]()): Uses ports from spec directly

**Use Cases:**

- Local development and debugging
- Testing SDK integration without Kubernetes
- Rapid iteration on game server code

**Limitations:**

- Must use `Static` port policy
- No health checking enforcement
- No automatic Pod management

**Sources:** [pkg/gameservers/controller.go:624-665](), [test/e2e/gameserver_test.go:552-648](), [site/content/en/docs/Reference/gameserver.md:167-173]()

---

### Error State Handling

GameServers enter the `Error` state when unrecoverable issues occur during creation or validation.

**Error Conditions:**

| Trigger | Code Location | Reason |
|---------|---------------|--------|
| Invalid Pod specification | [pkg/gameservers/controller.go:671-676]() | Pod creation fails validation |
| Forbidden Pod creation | [pkg/gameservers/controller.go:706-709]() | RBAC or admission policy denial |
| Invalid GameServer spec | [pkg/gameservers/controller.go:702-705]() | Kubernetes API rejects Pod |

**Error State Characteristics:**

1. **Terminal State**: GameServer remains in Error state until manually deleted
2. **Annotation**: `agones.dev/errored-at` timestamp recorded ([pkg/apis/agones/v1/gameserver.go:158-159]())
3. **No Auto-Recovery**: Requires manual intervention or deletion
4. **Event Recording**: Error details logged as Kubernetes events

**moveToErrorState Implementation:**

The controller's `moveToErrorState` method ([pkg/gameservers/controller.go:1151-1163]()):

1. Sets `Status.State = Error`
2. Adds `agones.dev/errored-at` annotation with RFC3339 timestamp
3. Records Kubernetes event with error details
4. Updates GameServer resource

**Recovery:**

Error state GameServers must be manually deleted. In Fleet contexts, the Fleet controller will create replacements automatically.

**Sources:** [pkg/gameservers/controller.go:667-719](), [pkg/gameservers/controller.go:1151-1163](), [pkg/apis/agones/v1/gameserver.go:158-159]()

---

## Controller Sync Method Chain

The `syncGameServer` method orchestrates all lifecycle operations through a chain of specialized sync methods.

```mermaid
graph TD
    Start["syncGameServer(ctx, key)"] --> GetGS["Get GameServer from cache"]
    GetGS --> SyncDeletion["syncGameServerDeletionTimestamp()"]
    
    SyncDeletion --> CheckDeletion{"DeletionTimestamp<br/>set?"}
    CheckDeletion -->|Yes| DeletePod["Delete Pod if exists"]
    CheckDeletion -->|No| SyncPortAlloc
    DeletePod --> RemoveFinalizer["Remove finalizer"]
    RemoveFinalizer --> End
    
    SyncPortAlloc["syncGameServerPortAllocationState()"] --> CheckPortAlloc{"State =<br/>PortAllocation?"}
    CheckPortAlloc -->|Yes| AllocPort["Allocate ports"]
    CheckPortAlloc -->|No| SyncCreating
    AllocPort --> SetCreating["State = Creating"]
    SetCreating --> SyncCreating
    
    SyncCreating["syncGameServerCreatingState()"] --> CheckCreating{"State =<br/>Creating?"}
    CheckCreating -->|Yes| CreatePod["Create Pod"]
    CheckCreating -->|No| SyncStarting
    CreatePod --> SetStarting["State = Starting"]
    SetStarting --> SyncStarting
    
    SyncStarting["syncGameServerStartingState()"] --> CheckStarting{"State =<br/>Starting?"}
    CheckStarting -->|Yes| CheckNodeName{"Pod has<br/>NodeName?"}
    CheckStarting -->|No| SyncRequestReady
    CheckNodeName -->|Yes| SetScheduled["State = Scheduled<br/>Set addresses"]
    CheckNodeName -->|No| SyncRequestReady
    SetScheduled --> SyncRequestReady
    
    SyncRequestReady["syncGameServerRequestReadyState()"] --> CheckRequestReady{"State =<br/>RequestReady?"}
    CheckRequestReady -->|Yes| SetReady["State = Ready"]
    CheckRequestReady -->|No| SyncDev
    SetReady --> SyncDev
    
    SyncDev["syncDevelopmentGameServer()"] --> CheckDev{"Has dev-address<br/>annotation?"}
    CheckDev -->|Yes| DevReady["State = Ready<br/>Use dev address"]
    CheckDev -->|No| SyncShutdown
    DevReady --> SyncShutdown
    
    SyncShutdown["syncGameServerShutdownState()"] --> CheckShutdown{"State =<br/>Shutdown?"}
    CheckShutdown -->|Yes| DeleteGS["Delete GameServer"]
    CheckShutdown -->|No| End
    DeleteGS --> End["Return"]
```

**Sync Method Order:**

The controller executes sync methods in a specific order ([pkg/gameservers/controller.go:459-502]()):

1. `syncGameServerDeletionTimestamp` - Handle deletion
2. `syncGameServerPortAllocationState` - Allocate ports
3. `syncGameServerCreatingState` - Create Pod
4. `syncGameServerStartingState` - Wait for scheduling
5. `syncGameServerRequestReadyState` - Process Ready request
6. `syncDevelopmentGameServer` - Handle dev mode
7. `syncGameServerShutdownState` - Process shutdown

**Error Handling:**

Each sync method can return an error, which causes the GameServer to be re-queued ([pkg/gameservers/controller.go:459-502]()). Transient errors (like API timeouts) will retry with exponential backoff via the worker queue's rate limiter.

**Sources:** [pkg/gameservers/controller.go:457-502](), [pkg/gameservers/controller.go:228-242]()

---

## Pod and GameServer Relationship

Each GameServer creates and owns exactly one Pod. The relationship is maintained through Kubernetes owner references and labels.

```mermaid
graph TB
    subgraph "GameServer Resource"
        GSMeta["metadata:<br/>name: game-server-xyz<br/>namespace: default"]
        GSSpec["spec:<br/>template: PodTemplateSpec<br/>ports: []<br/>health: {}"]
        GSStatus["status:<br/>state: Ready<br/>address: 10.0.0.5<br/>nodeName: node-1"]
    end
    
    subgraph "Pod Resource"
        PodMeta["metadata:<br/>name: game-server-xyz<br/>ownerReferences: [GameServer]<br/>labels:<br/>  agones.dev/gameserver: game-server-xyz<br/>  agones.dev/role: gameserver"]
        PodSpec["spec:<br/>containers:<br/>  - game container<br/>  - agones-gameserver-sidecar<br/>nodeName: node-1"]
        PodStatus["status:<br/>phase: Running<br/>podIP: 10.244.0.5<br/>containerStatuses: []"]
    end
    
    subgraph "Controller Watch Logic"
        PodWatch["Pod Watch<br/>(Informer)"]
        GSWatch["GameServer Watch<br/>(Informer)"]
        Enqueue["Enqueue GameServer<br/>for sync"]
    end
    
    GSSpec -->|"Pod() generates"| PodSpec
    GSMeta -->|"OwnerReference"| PodMeta
    
    PodStatus -->|"Populates"| GSStatus
    
    PodWatch -->|"Pod deleted/<br/>NodeName changed"| Enqueue
    GSWatch -->|"State changed/<br/>DeletionTimestamp"| Enqueue
```

**Owner Reference:**

The Pod is created with the GameServer as its owner ([pkg/apis/agones/v1/gameserver.go:565-574]()):

```go
ownerReferences: [
  {
    apiVersion: "agones.dev/v1"
    kind: "GameServer"
    name: <gameserver-name>
    uid: <gameserver-uid>
    controller: true
    blockOwnerDeletion: true
  }
]
```

**Labels:**

Every GameServer Pod has these labels ([pkg/apis/agones/v1/gameserver.go:547-564]()):

- `agones.dev/gameserver: <name>` - Links Pod to GameServer
- `agones.dev/role: gameserver` - Identifies as GameServer Pod
- `agones.dev/container: <container-name>` - Game server container name

**Pod Watch Events:**

The controller watches Pod events and enqueues GameServers when ([pkg/gameservers/controller.go:188-209]()):

1. Pod's `NodeName` changes (scheduling event)
2. Pod is deleted (triggers Unhealthy detection)

**Finalizers:**

The GameServer has the `agones.dev/controller` finalizer ([pkg/apis/agones/v1/gameserver.go:160-162]()), ensuring the controller can clean up the Pod before GameServer deletion.

**Sources:** [pkg/apis/agones/v1/gameserver.go:488-617](), [pkg/gameservers/controller.go:176-209](), [pkg/gameservers/controller.go:504-547]()

---

# Page: Fleet Management

# Fleet Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/agones_crd_api_reference.html
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This document explains the Fleet controller logic, GameServerSet orchestration, rolling updates, and scheduling strategies in Agones. A Fleet is a top-level resource that manages groups of GameServers, automatically maintaining a desired number of ready and allocated GameServer instances across the cluster.

For individual GameServer lifecycle management, see [GameServer Lifecycle Management](#6.1). For autoscaling Fleets based on demand, see [Fleet Autoscaling](#6.4). For allocation of GameServers from a Fleet, see [GameServer Allocation](#6.3).

## Fleet Architecture

A Fleet manages GameServers through an intermediate resource called GameServerSet, following a pattern similar to Kubernetes Deployments and ReplicaSets. The Fleet controller creates and manages GameServerSets, which in turn create and manage individual GameServer instances.

### Fleet Resource Hierarchy

```mermaid
graph TB
    Fleet["Fleet<br/>agones.dev/v1"]
    GSS1["GameServerSet (current)<br/>agones.dev/v1"]
    GSS2["GameServerSet (old)<br/>agones.dev/v1"]
    GS1["GameServer 1"]
    GS2["GameServer 2"]
    GS3["GameServer 3"]
    GS4["GameServer 4"]
    Pod1["Pod 1"]
    Pod2["Pod 2"]
    Pod3["Pod 3"]
    Pod4["Pod 4"]
    
    Fleet -->|"creates/manages<br/>spec.replicas"| GSS1
    Fleet -->|"during rolling update"| GSS2
    
    GSS1 -->|"creates/manages"| GS1
    GSS1 -->|"creates/manages"| GS2
    GSS2 -->|"creates/manages"| GS3
    GSS2 -->|"creates/manages"| GS4
    
    GS1 -->|"owns"| Pod1
    GS2 -->|"owns"| Pod2
    GS3 -->|"owns"| Pod3
    GS4 -->|"owns"| Pod4
```

**Sources:** [pkg/apis/agones/v1/gameserver.go:192-203](), [site/content/en/docs/Reference/fleet.md:1-150](), [site/content/en/docs/Reference/agones_crd_api_reference.html:34-191]()

### Fleet Specification

The Fleet resource defines the desired state for a group of GameServers:

| Field | Type | Description |
|-------|------|-------------|
| `spec.replicas` | int32 | Number of GameServers to maintain (default: 0) |
| `spec.template` | GameServerTemplateSpec | Template for creating GameServers |
| `spec.strategy` | DeploymentStrategy | Update strategy (RollingUpdate or Recreate) |
| `spec.scheduling` | SchedulingStrategy | Pod scheduling strategy (Packed or Distributed) |
| `spec.priorities` | []Priority | Scale-down ordering based on Counters/Lists |
| `spec.allocationOverflow` | AllocationOverflow | Labels/annotations for overflowing allocated GameServers |

**Sources:** [site/content/en/docs/Reference/fleet.md:16-150](), [site/content/en/docs/Reference/agones_crd_api_reference.html:78-191]()

### Fleet Status Fields

The Fleet tracks the state of its managed GameServers:

| Status Field | Description |
|--------------|-------------|
| `status.replicas` | Total number of GameServers |
| `status.readyReplicas` | Number of Ready GameServers |
| `status.allocatedReplicas` | Number of Allocated GameServers |
| `status.reservedReplicas` | Number of Reserved GameServers |
| `status.players` | Aggregate player tracking (Alpha feature) |
| `status.counters` | Aggregate Counter values (Beta feature) |
| `status.lists` | Aggregate List values (Beta feature) |

**Sources:** [site/content/en/docs/Reference/agones_crd_api_reference.html:180-189]()

## Replica Management

The Fleet controller continuously reconciles the actual state of GameServers with the desired state specified in `spec.replicas`. It achieves this by managing one or more GameServerSets.

### Fleet Controller Reconciliation

```mermaid
graph TB
    Watch["Fleet Controller<br/>pkg/fleets/controller.go"]
    K8sAPI["Kubernetes API"]
    Fleet["Fleet Resource"]
    GSS["GameServerSets"]
    
    Watch -->|"watches"| Fleet
    Watch -->|"reads current state"| GSS
    Watch -->|"calculates desired state"| Compute["Compute Replica Distribution"]
    Compute -->|"create new GSS"| CreateGSS["Create GameServerSet"]
    Compute -->|"update GSS replicas"| UpdateGSS["Update GameServerSet.Spec.Replicas"]
    Compute -->|"delete old GSS"| DeleteGSS["Delete GameServerSet"]
    
    CreateGSS -->|"POST"| K8sAPI
    UpdateGSS -->|"PATCH"| K8sAPI
    DeleteGSS -->|"DELETE"| K8sAPI
    
    K8sAPI -->|"persists"| GSS
```

**Sources:** [test/e2e/fleet_test.go:58-84](), [test/e2e/fleet_test.go:207-297]()

### Scaling Behavior

When `spec.replicas` changes, the Fleet controller:

1. **Scale Up**: Creates additional GameServers through the current GameServerSet by increasing `GameServerSet.spec.replicas`
2. **Scale Down**: Reduces GameServers by decreasing `GameServerSet.spec.replicas`, prioritizing deletion of Ready GameServers over Allocated ones
3. **Allocation Handling**: Allocated GameServers are preserved even if they exceed `spec.replicas` (see Allocation Overflow)

**Example from tests:**

```yaml
# Initial Fleet with 1 replica
spec:
  replicas: 1

# Scale up to 5 replicas
spec:
  replicas: 5

# Scale down to 0 (only if no allocated GameServers)
spec:
  replicas: 0
```

**Sources:** [test/e2e/fleet_test.go:207-297](), [test/e2e/fleet_test.go:299-389]()

## Rolling Updates

When the Fleet's `spec.template` changes, the Fleet controller orchestrates a rolling update to replace old GameServers with new ones based on the configured strategy.

### Update Strategies

| Strategy Type | Behavior |
|--------------|----------|
| **RollingUpdate** | Incrementally replaces GameServers, controlled by `maxSurge` and `maxUnavailable` |
| **Recreate** | Deletes all non-allocated GameServers, then creates new ones with updated spec |

**Sources:** [examples/fleet.yaml:41-52](), [site/content/en/docs/Reference/fleet.md:36-46]()

### RollingUpdate Process

```mermaid
stateDiagram-v2
    state "Fleet Template Updated" as Start
    state "Create New GameServerSet" as NewGSS
    state "Scale Up New GSS" as ScaleUp
    state "Scale Down Old GSS" as ScaleDown
    state "Delete Old GSS" as DeleteOld
    state "Update Complete" as Complete
    
    [*] --> Start
    Start --> NewGSS: Controller detects template change
    NewGSS --> ScaleUp: Increment by maxSurge
    ScaleUp --> ScaleDown: Decrement by maxUnavailable
    ScaleDown --> ScaleUp: Until all replicas migrated
    ScaleDown --> DeleteOld: Old GSS at 0 replicas
    DeleteOld --> Complete
    Complete --> [*]
```

**Sources:** [test/e2e/fleet_test.go:391-580](), [test/e2e/fleet_test.go:582-627]()

### RollingUpdate Parameters

The `spec.strategy.rollingUpdate` configuration controls the update rate:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `maxSurge` | IntOrString | Max GameServers above desired replicas during update | 25% |
| `maxUnavailable` | IntOrString | Max GameServers below desired replicas during update | 25% |

**Example Configuration:**

```yaml
spec:
  replicas: 8
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%      # Allow up to 10 GameServers (8 + 2)
      maxUnavailable: 25% # Allow down to 6 Ready GameServers (8 - 2)
```

During the update, the system maintains:
- Total GameServers ≤ `replicas + maxSurge`
- Ready GameServers ≥ `replicas - maxUnavailable` (when possible)

**Sources:** [test/e2e/fleet_test.go:391-580](), [examples/fleet.yaml:47-52](), [site/content/en/docs/Reference/fleet.md:41-46]()

### Multi-GameServerSet Behavior

During a rolling update, two GameServerSets exist simultaneously:

```mermaid
graph LR
    Fleet["Fleet<br/>replicas: 8"]
    
    OldGSS["Old GameServerSet<br/>ContainerPort: 7654<br/>replicas: 3<br/>allocated: 1"]
    NewGSS["New GameServerSet<br/>ContainerPort: 6000<br/>replicas: 5<br/>ready: 4"]
    
    OldGS1["GameServer<br/>State: Allocated"]
    OldGS2["GameServer<br/>State: Ready"]
    OldGS3["GameServer<br/>State: Ready"]
    
    NewGS1["GameServer<br/>State: Ready"]
    NewGS2["GameServer<br/>State: Ready"]
    NewGS3["GameServer<br/>State: Ready"]
    NewGS4["GameServer<br/>State: Ready"]
    
    Fleet -->|"manages"| OldGSS
    Fleet -->|"manages"| NewGSS
    
    OldGSS --> OldGS1
    OldGSS --> OldGS2
    OldGSS --> OldGS3
    
    NewGSS --> NewGS1
    NewGSS --> NewGS2
    NewGSS --> NewGS3
    NewGSS --> NewGS4
```

The old GameServerSet continues to exist until:
1. All its Allocated GameServers are deleted (by game clients or manual intervention)
2. Its replica count reaches 0
3. The Fleet controller then deletes the old GameServerSet

**Sources:** [test/e2e/fleet_test.go:126-205](), [test/e2e/fleet_test.go:299-389]()

## Scheduling Strategies

The `spec.scheduling` field controls how GameServer Pods are distributed across cluster nodes.

### Packed Strategy

The **Packed** strategy (default) aims to bin-pack GameServers onto nodes to maximize node utilization and minimize the number of active nodes. This is ideal for dynamic clusters (e.g., cloud providers with autoscaling).

**Behavior:**
- GameServers are scheduled onto the smallest number of nodes possible
- Prefers nodes that already have GameServers
- Enables efficient node scale-down when GameServers are deleted

```yaml
spec:
  scheduling: Packed
```

### Distributed Strategy

The **Distributed** strategy spreads GameServers evenly across all available nodes. This is ideal for static clusters where you want to distribute load and failure domains.

**Behavior:**
- GameServers are spread across maximum number of nodes
- Each node receives approximately equal number of GameServers
- Provides better fault tolerance and load distribution

```yaml
spec:
  scheduling: Distributed
```

**Sources:** [examples/fleet.yaml:32-38](), [site/content/en/docs/Reference/fleet.md:26-32](), [pkg/apis/agones/v1/gameserver.go:222-226]()

### Scheduling Strategy Comparison

| Aspect | Packed | Distributed |
|--------|--------|-------------|
| **Use Case** | Dynamic clusters, cloud autoscaling | Static clusters, on-premises |
| **Node Utilization** | High (fewer nodes) | Low (more nodes) |
| **Fault Tolerance** | Lower (concentrated) | Higher (spread out) |
| **Cost Efficiency** | Higher (fewer nodes) | Lower (more nodes) |
| **Implementation** | Pod anti-affinity rules | Pod affinity rules |

**Sources:** [site/content/en/docs/Reference/fleet.md:26-32]()

## Allocation Overflow

When the number of Allocated GameServers exceeds `spec.replicas`, the Fleet enters an "overflow" state. This occurs when:
- GameServers are allocated faster than the Fleet can scale up
- The Fleet is scaled down while GameServers are Allocated

The `spec.allocationOverflow` field allows you to apply custom labels and annotations to these overflowing GameServers.

**Configuration Example:**

```yaml
spec:
  replicas: 5
  allocationOverflow:
    labels:
      overflow: "true"
      priority: "low"
    annotations:
      agones.dev/overflow-time: "{{ .Timestamp }}"
```

**Use Cases:**
- Marking overflowing GameServers for monitoring
- Setting lower priority for these GameServers
- Triggering custom cleanup logic
- Tracking allocation burst events

**Sources:** [examples/fleet.yaml:53-60](), [site/content/en/docs/Reference/fleet.md:47-58](), [site/content/en/docs/Reference/agones_crd_api_reference.html:103-116]()

## Scale-Down Priorities

{{< beta title="Counters and Lists" gate="CountsAndLists" >}}

The `spec.priorities` field allows you to define custom ordering for which GameServers to delete during scale-down operations. This is particularly useful when GameServers have different available capacity for features like rooms, players, or sessions.

### Priority Configuration

```yaml
spec:
  priorities:
  - type: Counter
    key: rooms
    order: Ascending
  - type: List
    key: players
    order: Descending
```

**Priority Evaluation:**
1. Priorities are checked in array order (position 0 first)
2. For **Packed** strategy: Used as tie-breaker within a node
3. For **Distributed** strategy: Entire Fleet is sorted by priorities

**Priority Types:**

| Type | Description |
|------|-------------|
| `Counter` | Sort by available capacity of a Counter (capacity - count) |
| `List` | Sort by available capacity of a List (capacity - length) |

**Order Options:**

| Order | Behavior |
|-------|----------|
| `Ascending` | Delete GameServers with lowest available capacity first |
| `Descending` | Delete GameServers with highest available capacity first |

**Sources:** [examples/fleet.yaml:65-79](), [site/content/en/docs/Reference/fleet.md:59-93](), [site/content/en/docs/Reference/agones_crd_api_reference.html:142-161]()

### Scale-Down Decision Tree

```mermaid
graph TD
    Start["Scale Down Triggered"]
    Strategy{"Scheduling<br/>Strategy?"}
    Packed["Packed: Select GameServers<br/>on same node"]
    Distributed["Distributed: Select from<br/>entire Fleet"]
    
    CheckPriorities["Apply Priorities<br/>spec.priorities[]"]
    SortByPriority["Sort by Priority 0<br/>then Priority 1, etc."]
    
    FilterAllocated["Exclude Allocated<br/>GameServers"]
    SelectTargets["Select N GameServers<br/>to delete"]
    Delete["Delete GameServers"]
    
    Start --> FilterAllocated
    FilterAllocated --> Strategy
    Strategy -->|"Packed"| Packed
    Strategy -->|"Distributed"| Distributed
    
    Packed --> CheckPriorities
    Distributed --> CheckPriorities
    
    CheckPriorities --> SortByPriority
    SortByPriority --> SelectTargets
    SelectTargets --> Delete
```

**Sources:** [site/content/en/docs/Reference/fleet.md:59-93]()

## Fleet Status Aggregation

The Fleet controller aggregates status information from all managed GameServers:

### Status Calculation Flow

```mermaid
graph TB
    FleetController["Fleet Controller<br/>Reconciliation Loop"]
    
    ListGSS["List GameServerSets<br/>with Fleet label"]
    ListGS["List GameServers<br/>from all GameServerSets"]
    
    AggregateReplicas["Aggregate Replicas<br/>- Total<br/>- Ready<br/>- Allocated<br/>- Reserved"]
    
    AggregateCounters["Aggregate Counters<br/>- Sum count<br/>- Sum capacity<br/>- Filter by allocation"]
    
    AggregateLists["Aggregate Lists<br/>- Sum length<br/>- Sum capacity<br/>- Filter by allocation"]
    
    UpdateStatus["Update Fleet.Status"]
    
    FleetController --> ListGSS
    ListGSS --> ListGS
    ListGS --> AggregateReplicas
    ListGS --> AggregateCounters
    ListGS --> AggregateLists
    
    AggregateReplicas --> UpdateStatus
    AggregateCounters --> UpdateStatus
    AggregateLists --> UpdateStatus
```

**Status Update Logic:**
- `status.replicas` = total count of all GameServers
- `status.readyReplicas` = count of GameServers in Ready state
- `status.allocatedReplicas` = count of GameServers in Allocated state
- `status.reservedReplicas` = count of GameServers in Reserved state
- `status.counters[key]` = aggregated Counter values across all GameServers
- `status.lists[key]` = aggregated List values across all GameServers

**Sources:** [site/content/en/docs/Reference/agones_crd_api_reference.html:550-609](), [test/e2e/fleet_test.go:126-205]()

## Common Fleet Operations

### Creating a Fleet

```yaml
apiVersion: agones.dev/v1
kind: Fleet
metadata:
  name: game-fleet
  namespace: default
spec:
  replicas: 10
  scheduling: Packed
  template:
    spec:
      ports:
      - name: default
        containerPort: 7654
        portPolicy: Dynamic
      template:
        spec:
          containers:
          - name: game-server
            image: us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40
```

**Sources:** [examples/fleet.yaml:25-127](), [test/load/allocation/fleet.yaml:15-45]()

### Scaling a Fleet

**Via kubectl:**
```bash
kubectl scale fleet game-fleet --replicas=20
```

**Via Patch:**
```bash
kubectl patch fleet game-fleet --type=json \
  -p='[{"op": "replace", "path": "/spec/replicas", "value": 20}]'
```

**Via Fleet Update:**
```yaml
spec:
  replicas: 20  # Changed from 10
```

**Sources:** [test/e2e/fleet_test.go:207-297](), [test/e2e/framework/framework.go:322-344]()

### Updating Fleet Template

Changing the GameServer template triggers a rolling update:

```yaml
spec:
  replicas: 10
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
  template:
    spec:
      ports:
      - containerPort: 8080  # Changed from 7654
```

The Fleet controller will:
1. Create a new GameServerSet with the updated template
2. Scale up the new GameServerSet by maxSurge
3. Scale down the old GameServerSet by maxUnavailable
4. Repeat until all GameServers are migrated

**Sources:** [test/e2e/fleet_test.go:299-389](), [test/e2e/fleet_test.go:582-627]()

### Monitoring Fleet Status

**Check overall status:**
```bash
kubectl get fleet game-fleet
```

**Output:**
```
NAME         SCHEDULING   DESIRED   CURRENT   ALLOCATED   READY   AGE
game-fleet   Packed       10        10        3           7       5m
```

**Detailed status:**
```bash
kubectl get fleet game-fleet -o yaml
```

**Sources:** [test/e2e/framework/framework.go:346-385]()

## Implementation Details

### Key Controllers and Files

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| Fleet Controller | `pkg/fleets/controller.go` | Reconciles Fleet resources, manages GameServerSets |
| Fleet Extensions | `pkg/fleets/controller.go` | Webhook handlers for Fleet mutations and validation |
| GameServerSet Controller | `pkg/gameserversets/controller.go` | Reconciles GameServerSets, manages GameServers |
| E2E Tests | `test/e2e/fleet_test.go` | Integration tests for Fleet behavior |

### Fleet Label Propagation

The Fleet controller applies labels to track resource ownership:

```yaml
# Fleet labels propagated to GameServerSet
agones.dev/fleet: fleet-name

# GameServerSet labels propagated to GameServer  
agones.dev/fleet: fleet-name
agones.dev/gameserverset: gameserverset-name
```

These labels enable:
- Querying all GameServers in a Fleet
- Tracking which GameServerSet owns each GameServer
- Efficient watches and list operations

**Sources:** [test/e2e/fleet_test.go:159-184](), [test/e2e/fleet_test.go:348-365]()

### Resource Limits and Validation

**Fleet Validation Rules:**
- `spec.replicas` must be ≥ 0
- `spec.strategy.type` must be "RollingUpdate" or "Recreate"
- For RollingUpdate: `maxSurge` and `maxUnavailable` cannot both be 0
- Template must be a valid GameServerSpec

**Example Validation Test:**

The controller validates that deployment strategy is properly specified and rejects invalid values:

**Sources:** [test/e2e/fleet_test.go:86-124](), [test/e2e/gameserver_test.go:986-1018]()

---

# Page: GameServer Allocation

# GameServer Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/allocator/main.go
- cmd/allocator/main_test.go
- cmd/allocator/metrics.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/allocation/v1/gameserverallocation.go
- pkg/apis/allocation/v1/gameserverallocation_test.go
- pkg/apis/allocation/v1/zz_generated.deepcopy.go
- pkg/gameserverallocations/allocation_cache_test.go
- pkg/gameserverallocations/allocator.go
- pkg/gameserverallocations/allocator_test.go
- pkg/gameserverallocations/controller.go
- pkg/gameserverallocations/controller_test.go
- pkg/gameserverallocations/find_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/allocator_test.go
- test/e2e/gameserverallocation_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This page documents the GameServer allocation system in Agones, which is responsible for assigning available GameServers to game sessions on demand. The allocator service processes `GameServerAllocation` requests, selects appropriate GameServers based on configured selectors and scheduling strategies, and updates their state to `Allocated`.

For information about GameServer lifecycle and state transitions, see [GameServer Lifecycle Management](#6.1). For Fleet management and scaling, see [Fleet Management](#6.2) and [Fleet Autoscaling](#6.4).

## System Architecture

The allocation system consists of three primary components: the `agones-allocator` service that handles allocation requests, the `Allocator` core logic that performs GameServer selection, and the `AllocationCache` that maintains an optimized view of available GameServers.

### Component Architecture

```mermaid
graph TB
    subgraph "agones-allocator Service"
        ServiceHandler["serviceHandler<br/>(cmd/allocator/main.go)"]
        GRPCServer["gRPC Server<br/>Port 443 (default)"]
        HTTPServer["HTTP/REST Server<br/>Port 8443 (default)"]
    end
    
    subgraph "Extensions Controller"
        Extensions["Extensions<br/>(controller.go)"]
        APIResource["GameServerAllocation<br/>API Resource"]
    end
    
    subgraph "Allocator Core"
        Allocator["Allocator<br/>(allocator.go)"]
        PendingRequests["pendingRequests chan<br/>Batch Queue"]
        UpdateWorkers["allocationUpdateWorkers<br/>Concurrent Update Pool"]
    end
    
    subgraph "Allocation Cache"
        AllocationCache["AllocationCache<br/>(allocation_cache.go)"]
        SortedLists["Sorted GameServer Lists<br/>By Node"]
        Informer["GameServer Informer<br/>Watch for Updates"]
    end
    
    subgraph "Multi-Cluster"
        PolicyLister["GameServerAllocationPolicy<br/>Lister"]
        RemoteCallback["remoteAllocationCallback<br/>gRPC Client"]
    end
    
    subgraph "Kubernetes API"
        K8sAPI["GameServer Resources"]
        Secrets["TLS Secrets"]
    end
    
    GRPCServer -->|Allocate| ServiceHandler
    HTTPServer -->|Allocate| ServiceHandler
    ServiceHandler -->|allocationCallback| Extensions
    Extensions -->|Allocate| Allocator
    
    Allocator -->|enqueue| PendingRequests
    PendingRequests -->|batch| Allocator
    Allocator -->|ListSortedGameServers| AllocationCache
    Allocator -->|select GameServer| UpdateWorkers
    UpdateWorkers -->|Update| K8sAPI
    
    AllocationCache -->|watch| Informer
    Informer -->|sync| K8sAPI
    
    Allocator -->|multi-cluster| PolicyLister
    Allocator -->|remote call| RemoteCallback
    RemoteCallback -->|gRPC/mTLS| K8sAPI
    
    PolicyLister -->|read| K8sAPI
    ServiceHandler -->|load certs| Secrets
```

**Sources:** [cmd/allocator/main.go:219-375](), [pkg/gameserverallocations/controller.go:54-145](), [pkg/gameserverallocations/allocator.go:101-166]()

### Key Components

| Component | File | Description |
|-----------|------|-------------|
| `serviceHandler` | [cmd/allocator/main.go:715-730]() | Handles gRPC and HTTP allocation requests, manages TLS certificates |
| `Extensions` | [pkg/gameserverallocations/controller.go:54-97]() | Registers the GameServerAllocation API resource, processes HTTP requests |
| `Allocator` | [pkg/gameserverallocations/allocator.go:101-116]() | Core allocation logic, batch processing, multi-cluster coordination |
| `AllocationCache` | [pkg/gameserverallocations/allocation_cache.go:52-77]() | Maintains sorted GameServer lists, provides efficient lookup |

**Sources:** [cmd/allocator/main.go:715-730](), [pkg/gameserverallocations/controller.go:54-97](), [pkg/gameserverallocations/allocator.go:101-116](), [pkg/gameserverallocations/allocation_cache.go:52-77]()

## Allocation Request Processing

### Local Allocation Flow

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant Handler as serviceHandler
    participant Ext as Extensions
    participant Alloc as Allocator
    participant Queue as pendingRequests
    participant Cache as AllocationCache
    participant Workers as updateWorkers
    participant K8s as Kubernetes API
    
    Client->>Handler: gRPC/HTTP Allocate()
    Handler->>Ext: processAllocationRequest()
    Ext->>Ext: allocationDeserialization()
    Ext->>Alloc: Allocate(ctx, gsa)
    
    Note over Alloc,Queue: Batch Processing
    Alloc->>Alloc: allocate(ctx, gsa)
    Alloc->>Queue: pendingRequests <- request
    
    Note over Alloc,Cache: ListenAndAllocate Loop
    Alloc->>Cache: ListSortedGameServers(gsa)
    Cache-->>Alloc: sorted []*GameServer
    Alloc->>Alloc: findGameServerForAllocation(gsa, list)
    Alloc->>Cache: RemoveGameServer(gs)
    Alloc->>Queue: updateQueue <- response
    
    Note over Workers,K8s: Concurrent Updates
    Workers->>Workers: applyAllocationToGameServer()
    Workers->>K8s: Update GameServer state=Allocated
    K8s-->>Workers: Updated GameServer
    Workers->>Cache: AddGameServer(gs)
    Workers->>Alloc: response channel <- result
    
    Alloc-->>Ext: GameServer
    Ext->>Ext: serialisation()
    Ext-->>Handler: HTTP 201 Created
    Handler-->>Client: AllocationResponse
```

**Sources:** [cmd/allocator/main.go:732-774](), [pkg/gameserverallocations/controller.go:147-211](), [pkg/gameserverallocations/allocator.go:193-240](), [pkg/gameserverallocations/allocator.go:457-473](), [pkg/gameserverallocations/allocator.go:475-582]()

### Request Lifecycle

The allocation request follows this path:

1. **Ingress** ([cmd/allocator/main.go:732-774]()): `serviceHandler.Allocate()` receives gRPC or HTTP request
2. **Validation** ([pkg/gameserverallocations/allocator.go:204-221]()): Server-side validation of `GameServerAllocation` spec
3. **Conversion** ([pkg/apis/allocation/v1/gameserverallocation.go:242-260]()): `Converter()` method converts deprecated `Required`/`Preferred` fields to `Selectors`
4. **Routing** ([pkg/gameserverallocations/allocator.go:226-231]()): Determines local vs multi-cluster allocation
5. **Batching** ([pkg/gameserverallocations/allocator.go:457-473]()): Request queued in `pendingRequests` channel
6. **Selection** ([pkg/gameserverallocations/allocator.go:557-564]()): `findGameServerForAllocation()` selects matching GameServer
7. **Update** ([pkg/gameserverallocations/allocator.go:589-621]()): Worker goroutines update GameServer state concurrently
8. **Response** ([pkg/gameserverallocations/allocator.go:284-300]()): Result includes GameServer name, address, ports, metadata

**Sources:** [cmd/allocator/main.go:732-774](), [pkg/gameserverallocations/allocator.go:193-304](), [pkg/apis/allocation/v1/gameserverallocation.go:242-260]()

## Batch Processing System

The allocator uses a sophisticated batch processing system to handle high allocation throughput efficiently while minimizing conflicts and API server load.

### Batch Processing Architecture

```mermaid
graph TB
    subgraph "Request Ingress"
        Req1[Request 1]
        Req2[Request 2]
        Req3[Request 3]
        ReqN[Request N]
    end
    
    subgraph "Batch Queue"
        PendingChan["pendingRequests chan<br/>maxBatchQueue = 100"]
    end
    
    subgraph "ListenAndAllocate Loop"
        WaitTimer["batchWaitTime<br/>default 500ms"]
        ListRefresh["list == nil ?"]
        FetchList["ListSortedGameServers()"]
        CountCheck["requestCount >= maxBatchBeforeRefresh ?<br/>maxBatchBeforeRefresh = 100"]
    end
    
    subgraph "Selection"
        FindGS["findGameServerForAllocation()"]
        RemoveFromList["list = append(list[:index], list[index+1:]...)"]
        RemoveFromCache["allocationCache.RemoveGameServer()"]
    end
    
    subgraph "Update Workers"
        UpdateQueue["updateQueue chan<br/>updateWorkerCount goroutines"]
        Worker1["Worker 1<br/>applyAllocationToGameServer()"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
    end
    
    Req1 --> PendingChan
    Req2 --> PendingChan
    Req3 --> PendingChan
    ReqN --> PendingChan
    
    PendingChan --> WaitTimer
    WaitTimer --> ListRefresh
    ListRefresh -->|yes| FetchList
    ListRefresh -->|no| FindGS
    FetchList --> FindGS
    FindGS --> RemoveFromList
    RemoveFromList --> RemoveFromCache
    RemoveFromCache --> UpdateQueue
    
    CountCheck -->|yes, reset| FetchList
    
    UpdateQueue --> Worker1
    UpdateQueue --> Worker2
    UpdateQueue --> WorkerN
```

**Sources:** [pkg/gameserverallocations/allocator.go:74-86](), [pkg/gameserverallocations/allocator.go:475-582](), [pkg/gameserverallocations/allocator.go:589-621]()

### Batch Processing Configuration

| Constant | Default Value | Purpose |
|----------|---------------|---------|
| `maxBatchQueue` | 100 | Maximum pending requests in channel |
| `maxBatchBeforeRefresh` | 100 | Requests processed before re-fetching GameServer list |
| `allocationBatchWaitTime` | 500ms | Wait time to accumulate batch requests |
| `updateWorkerCount` | Configurable | Number of concurrent update workers |

**Sources:** [pkg/gameserverallocations/allocator.go:74-86](), [cmd/allocator/main.go:110]()

### Batch Processing Logic

The `ListenAndAllocate()` method implements the core batching logic:

1. **Wait Phase** ([pkg/gameserverallocations/allocator.go:575-580]()): Default case sleeps for `batchWaitTime` to accumulate requests
2. **Fetch Phase** ([pkg/gameserverallocations/allocator.go:548-555]()): If `list == nil`, calls `ListSortedGameServers()` or `ListSortedGameServersPriorities()`
3. **Selection Phase** ([pkg/gameserverallocations/allocator.go:557-564]()): `findGameServerForAllocation()` selects matching GameServer, removes from list
4. **Update Phase** ([pkg/gameserverallocations/allocator.go:571]()): Pushes to `updateQueue` for concurrent processing
5. **Refresh Phase** ([pkg/gameserverallocations/allocator.go:520-524]()): After 100 allocations, reset `list` to fetch fresh data

This design ensures:
- **Reduced API calls**: GameServer list fetched once per batch, not per request
- **Conflict minimization**: Same list used across batch prevents double-allocation
- **High throughput**: Concurrent update workers process allocations in parallel
- **Cache consistency**: List refreshed periodically to reflect cluster state

**Sources:** [pkg/gameserverallocations/allocator.go:475-582]()

## GameServer Selection Algorithms

### Selection Decision Flow

```mermaid
graph TB
    Start["findGameServerForAllocation<br/>(gsa, list)"]
    
    CheckSelectors{"gsa.Spec.Selectors<br/>empty?"}
    NoGS["return ErrNoGameServer"]
    
    IterateSelectors["for each selector in<br/>gsa.Spec.Selectors"]
    IterateList["for each gs in list"]
    
    CheckMatches{"selector.Matches(gs)?"}
    CheckState{"gs.DeletionTimestamp<br/>nil?"}
    CheckCounters{"CountsAndLists feature<br/>selector.Counters match?"}
    CheckLists{"selector.Lists<br/>match?"}
    CheckPlayers{"PlayerTracking feature<br/>selector.Players match?"}
    
    Found["return gs, index, nil"]
    
    Start --> CheckSelectors
    CheckSelectors -->|yes| NoGS
    CheckSelectors -->|no| IterateSelectors
    IterateSelectors --> IterateList
    IterateList --> CheckMatches
    CheckMatches -->|no| IterateList
    CheckMatches -->|yes| CheckState
    CheckState -->|no| IterateList
    CheckState -->|yes| CheckCounters
    CheckCounters -->|no| IterateList
    CheckCounters -->|yes| CheckLists
    CheckLists -->|no| IterateList
    CheckLists -->|yes| CheckPlayers
    CheckPlayers -->|no| IterateList
    CheckPlayers -->|yes| Found
```

**Sources:** [pkg/gameserverallocations/find.go:28-99]()

### Packed vs Distributed Scheduling

The allocation system supports two scheduling strategies that determine how GameServers are sorted before selection:

#### Packed Scheduling (Default)

Aims to bin-pack GameServers onto the fewest possible nodes to enable cluster autoscaling and node consolidation.

**Algorithm** ([pkg/gameserverallocations/allocation_cache.go:195-246]()):
1. Group GameServers by node name
2. Sort nodes by GameServer count (descending) - most utilized nodes first
3. Within each node, sort GameServers by creation timestamp (oldest first)
4. Return flattened list prioritizing most-packed nodes

```mermaid
graph LR
    subgraph "Node Counts"
        Node1["node-1: 5 GS"]
        Node2["node-2: 3 GS"]
        Node3["node-3: 1 GS"]
    end
    
    subgraph "Sorted Output"
        First["node-1 GameServers<br/>(oldest first)"]
        Second["node-2 GameServers<br/>(oldest first)"]
        Third["node-3 GameServers<br/>(oldest first)"]
    end
    
    Node1 -->|Priority 1| First
    Node2 -->|Priority 2| Second
    Node3 -->|Priority 3| Third
```

**Sources:** [pkg/gameserverallocations/allocation_cache.go:195-246]()

#### Distributed Scheduling

Spreads GameServers evenly across nodes for fault tolerance and load distribution.

**Algorithm** ([pkg/gameserverallocations/allocation_cache.go:248-297]()):
1. Group GameServers by node name
2. Sort nodes by GameServer count (ascending) - least utilized nodes first
3. Within each node, sort GameServers by creation timestamp (oldest first)
4. Return flattened list prioritizing least-packed nodes

**Sources:** [pkg/gameserverallocations/allocation_cache.go:248-297]()

#### Priority-Based Sorting (CountsAndLists Feature)

When `Priorities` are specified in the `GameServerAllocationSpec`, the system uses a different sorting algorithm:

**Algorithm** ([pkg/gameserverallocations/allocation_cache.go:299-396]()):
1. For Packed: Sort nodes by count, then apply priority sorting within each node
2. For Distributed: Sort all GameServers by priority order globally
3. Priority types:
   - `Counter`: Sort by available capacity (count vs capacity)
   - `List`: Sort by available capacity (length vs capacity)
   - `Ascending`: Prefer lower available capacity
   - `Descending`: Prefer higher available capacity

**Sources:** [pkg/gameserverallocations/allocation_cache.go:299-396](), [pkg/apis/allocation/v1/gameserverallocation.go:88-100]()

### Selector Matching

Each `GameServerSelector` in the allocation spec supports multiple filter criteria:

| Filter | Feature Flag | Description |
|--------|--------------|-------------|
| `LabelSelector` | Always | Standard Kubernetes label matching |
| `GameServerState` | `PlayerAllocationFilter` | Filter by state (Ready, Allocated, etc.) |
| `Players` | `PlayerAllocationFilter` | Filter by player capacity (MinAvailable, MaxAvailable) |
| `Counters` | `CountsAndLists` | Filter by counter values (MinCount, MaxCount, MinAvailable, MaxAvailable) |
| `Lists` | `CountsAndLists` | Filter by list capacity (ContainsValue, MinAvailable, MaxAvailable) |

**Sources:** [pkg/apis/allocation/v1/gameserverallocation.go:288-397]()

## Multi-Cluster Allocation

Multi-cluster allocation enables allocating GameServers across multiple Kubernetes clusters, providing global game server management, disaster recovery, and latency-based routing.

### Multi-Cluster Architecture

```mermaid
graph TB
    subgraph "Primary Cluster"
        PrimaryAlloc["agones-allocator<br/>Primary Endpoint"]
        PrimaryPolicies["GameServerAllocationPolicy<br/>List"]
        PrimarySecrets["allocator-client-ca<br/>Secret"]
    end
    
    subgraph "Policy 1 - Local"
        Policy1["Priority: 100<br/>AllocationEndpoints: []"]
        LocalFleet["Local Fleet<br/>GameServers"]
    end
    
    subgraph "Remote Cluster A"
        RemoteAllocA["agones-allocator<br/>gRPC Server"]
        RemoteTLSA["allocator-tls<br/>Server Cert"]
        RemoteFleetA["Fleet A<br/>GameServers"]
    end
    
    subgraph "Policy 2 - Remote A"
        Policy2["Priority: 200<br/>AllocationEndpoints:<br/>[cluster-a:443]<br/>SecretName: cluster-a-secret"]
        ClientCertA["cluster-a-secret<br/>Client Cert"]
    end
    
    subgraph "Remote Cluster B"
        RemoteAllocB["agones-allocator<br/>gRPC Server"]
        RemoteTLSB["allocator-tls<br/>Server Cert"]
        RemoteFleetB["Fleet B<br/>GameServers"]
    end
    
    subgraph "Policy 3 - Remote B"
        Policy3["Priority: 300<br/>AllocationEndpoints:<br/>[cluster-b:443]"]
        ClientCertB["cluster-b-secret<br/>Client Cert"]
    end
    
    PrimaryAlloc -->|1. List| PrimaryPolicies
    PrimaryPolicies --> Policy1
    PrimaryPolicies --> Policy2
    PrimaryPolicies --> Policy3
    
    PrimaryAlloc -->|2a. Priority 100<br/>Try Local| LocalFleet
    
    PrimaryAlloc -->|2b. Priority 200<br/>gRPC + mTLS| RemoteAllocA
    Policy2 --> ClientCertA
    PrimaryAlloc -->|load| ClientCertA
    PrimaryAlloc -->|validate| PrimarySecrets
    RemoteAllocA -->|present| RemoteTLSA
    RemoteAllocA -->|allocate| RemoteFleetA
    
    PrimaryAlloc -->|2c. Priority 300<br/>gRPC + mTLS| RemoteAllocB
    Policy3 --> ClientCertB
    PrimaryAlloc -->|load| ClientCertB
    RemoteAllocB -->|present| RemoteTLSB
    RemoteAllocB -->|allocate| RemoteFleetB
```

**Sources:** [pkg/gameserverallocations/allocator.go:306-352](), [pkg/gameserverallocations/allocator.go:354-404]()

### Multi-Cluster Allocation Flow

**Algorithm** ([pkg/gameserverallocations/allocator.go:306-352]()):

1. **Policy Selection**: List `GameServerAllocationPolicy` resources matching `MultiClusterSetting.PolicySelector`
2. **Policy Iteration**: `ConnectionInfoIterator` yields policies ordered by Priority (lower = higher priority)
3. **Allocation Attempt**:
   - **Local**: If `AllocationEndpoints` is empty, allocate from local cluster namespace
   - **Remote**: If endpoints specified, make gRPC call with mTLS to remote allocator
4. **Fallback**: Continue to next policy if allocation unsuccessful
5. **Return**: First successful allocation or final error

**Sources:** [pkg/gameserverallocations/allocator.go:306-352]()

### Remote Allocation Implementation

Remote allocation uses gRPC with mTLS authentication:

**Client Certificate Loading** ([pkg/gameserverallocations/allocator.go:406-455]()):
1. Read client certificate from secret specified in `ConnectionInfo.SecretName`
2. Load `tls.crt` and `tls.key` from secret data
3. Optionally load `ca.crt` for server certificate validation
4. Create `grpc.DialOption` with TLS configuration

**Remote Call with Retry** ([pkg/gameserverallocations/allocator.go:354-404]()):
1. Convert `GameServerAllocation` to `AllocationRequest` protobuf
2. Disable `MultiClusterSetting` to prevent remote cluster from forwarding again
3. Set namespace to `ConnectionInfo.Namespace` for multi-namespace support
4. Retry with exponential backoff (`remoteAllocationRetry`: 7 steps, 100ms base, 2x factor)
5. Try each endpoint in `AllocationEndpoints` array sequentially
6. Return `AllocationResponse` or error

**Sources:** [pkg/gameserverallocations/allocator.go:354-404](), [pkg/gameserverallocations/allocator.go:406-455]()

### Retry Configuration

| Backoff Config | Steps | Duration | Factor | Use Case |
|----------------|-------|----------|--------|----------|
| `allocationRetry` | 5 | 10ms | 1.0 | Local allocation conflicts |
| `remoteAllocationRetry` | 7 | 100ms | 2.0 | Remote allocation failures |

**Sources:** [pkg/gameserverallocations/allocator.go:88-99](), [pkg/gameserverallocations/allocator.go:685-714]()

## Allocation Cache

The `AllocationCache` maintains an optimized, eventually-consistent view of GameServers to enable fast allocation without querying the Kubernetes API for every request.

### Cache Architecture

```mermaid
graph TB
    subgraph "AllocationCache"
        Mutex["sync.RWMutex<br/>Thread-Safe Access"]
        Cache["cache map[string]*agonesv1.GameServer<br/>Key: namespace/name"]
        NodeCount["gameServerRegistry<br/>map[string]*node<br/>Counts per node"]
        WorkerQueue["workerqueue.WorkerQueue<br/>Async Cache Updates"]
    end
    
    subgraph "Informer"
        GSInformer["GameServer Informer"]
        AddHandler["OnAdd"]
        UpdateHandler["OnUpdate"]
        DeleteHandler["OnDelete"]
    end
    
    subgraph "PerNodeCounter"
        Counter["PerNodeCounter<br/>Tracks counts per node"]
    end
    
    subgraph "Operations"
        ListSorted["ListSortedGameServers()"]
        ListPriorities["ListSortedGameServersPriorities()"]
        AddGS["AddGameServer()"]
        RemoveGS["RemoveGameServer()"]
        Sync["syncCache()"]
    end
    
    GSInformer --> AddHandler
    GSInformer --> UpdateHandler
    GSInformer --> DeleteHandler
    
    AddHandler -->|enqueue| WorkerQueue
    UpdateHandler -->|enqueue| WorkerQueue
    DeleteHandler -->|enqueue| WorkerQueue
    
    WorkerQueue -->|syncGameServer| Cache
    WorkerQueue -->|update counts| NodeCount
    
    ListSorted -->|read| Mutex
    ListSorted -->|return| Cache
    ListPriorities -->|read| Mutex
    
    AddGS -->|lock| Mutex
    AddGS -->|update| Cache
    AddGS -->|update| NodeCount
    
    RemoveGS -->|lock| Mutex
    RemoveGS -->|update| Cache
    RemoveGS -->|update| NodeCount
    
    Counter -->|provides| NodeCount
    
    Sync -->|List all| GSInformer
    Sync -->|rebuild| Cache
```

**Sources:** [pkg/gameserverallocations/allocation_cache.go:52-172]()

### Cache Operations

#### Synchronization

**Initial Sync** ([pkg/gameserverallocations/allocation_cache.go:174-193]()):
- Called on startup to populate cache
- Lists all GameServers from Kubernetes API
- Filters for Ready or Allocated state
- Populates `cache` map and `gameServerRegistry`

**Incremental Updates** ([pkg/gameserverallocations/allocation_cache.go:398-504]()):
- `syncGameServer()` processes informer events
- Validates GameServer is Ready or Allocated
- Updates cache and per-node counts
- Runs asynchronously via `workerqueue`

**Sources:** [pkg/gameserverallocations/allocation_cache.go:174-193](), [pkg/gameserverallocations/allocation_cache.go:398-504]()

#### List Operations

**ListSortedGameServers** ([pkg/gameserverallocations/allocation_cache.go:195-246]()):
- Returns GameServers sorted by Packed or Distributed strategy
- Filters by `GameServerSelector` criteria
- Used when no Priorities specified

**ListSortedGameServersPriorities** ([pkg/gameserverallocations/allocation_cache.go:299-396]()):
- Returns GameServers sorted by Priority configuration
- Supports Counter and List priorities
- Used with CountsAndLists feature

**Sources:** [pkg/gameserverallocations/allocation_cache.go:195-396]()

#### Cache Mutations

**AddGameServer** ([pkg/gameserverallocations/allocation_cache.go:524-554]()):
- Called after successful allocation to re-add to cache
- Supports re-allocation of Allocated GameServers
- Thread-safe with write lock

**RemoveGameServer** ([pkg/gameserverallocations/allocation_cache.go:506-522]()):
- Removes GameServer from cache before allocation attempt
- Prevents double-allocation in concurrent scenarios
- Returns error if not found (cache miss)

**Sources:** [pkg/gameserverallocations/allocation_cache.go:506-554]()

### Cache Consistency

The cache is eventually consistent with trade-offs for performance:

**Resync Trigger** ([pkg/gameserverallocations/allocator.go:273-275]()):
- Called on unexpected errors during allocation
- Forces full cache rebuild from Kubernetes API
- Rare operation for error recovery

**Cache Miss Handling**:
- `RemoveGameServer()` errors don't fail allocation
- Update workers re-add GameServers after allocation
- Informer events keep cache up-to-date

**Sources:** [pkg/gameserverallocations/allocator.go:273-275]()

## API and Interfaces

### GameServerAllocation Resource

The `GameServerAllocation` CRD defines the allocation request specification:

```yaml
apiVersion: allocation.agones.dev/v1
kind: GameServerAllocation
metadata:
  namespace: default
spec:
  # Scheduling strategy: Packed or Distributed
  scheduling: Packed
  
  # Multi-cluster configuration
  multiClusterSetting:
    enabled: true
    policySelector:
      matchLabels:
        cluster: production
  
  # Ordered list of selectors (preferred to required/preferred)
  selectors:
    - matchLabels:
        agones.dev/fleet: my-fleet
      gameServerState: Allocated  # Re-allocate already allocated
      counters:
        rooms:
          minAvailable: 1
          maxAvailable: 10
      lists:
        players:
          minAvailable: 5
  
  # Priorities for CountsAndLists sorting
  priorities:
    - type: Counter
      key: rooms
      order: Ascending
    - type: List
      key: players
      order: Descending
  
  # Metadata to apply to allocated GameServer
  metadata:
    labels:
      allocated-by: matchmaker
    annotations:
      session-id: "12345"
  
  # Counter and List actions to perform
  counters:
    rooms:
      action: Increment
      amount: 1
  lists:
    players:
      addValues:
        - player-123
```

**Sources:** [pkg/apis/allocation/v1/gameserverallocation.go:50-127](), [site/content/en/docs/Reference/gameserver.md:1-229]()

### gRPC Interface

The allocator exposes a gRPC service defined in protobuf:

**Service Definition**:
- Package: `allocation.v1`
- Service: `AllocationService`
- Method: `Allocate(AllocationRequest) returns (AllocationResponse)`

**Request Structure** ([pkg/allocation/go/allocation.proto]()):
- Converted from `GameServerAllocation` via `ConvertGSAToAllocationRequest()`
- Supports all selectors, priorities, metadata, and actions

**Response Structure**:
- `gameServerName`: Allocated GameServer name
- `address`: Connection address (from `GameServer.Status.Address`)
- `ports`: List of port configurations
- `metadata`: Labels and annotations from allocated GameServer
- `source`: Allocation source (local cluster or remote endpoint)
- `counters`, `lists`: Current Counter/List values if enabled

**Sources:** [pkg/allocation/converters/converter.go](), [cmd/allocator/main.go:732-774]()

### REST/HTTP Interface

The allocator also exposes an HTTP REST API:

**Endpoint**: `POST /apis/allocation.agones.dev/v1/namespaces/{namespace}/gameserverallocations`

**Content Types**:
- `application/json` - JSON serialization
- `application/yaml` - YAML serialization

**Status Codes**:
- `201 Created` - Successful allocation
- `422 Unprocessable Entity` - Invalid GameServerAllocation spec
- `429 Too Many Requests` - No GameServers available (configurable via `httpUnallocatedStatusCode`)

**Sources:** [pkg/gameserverallocations/controller.go:147-211](), [cmd/allocator/main.go:89-91]()

## Security and Authentication

### TLS/mTLS Configuration

The allocator service supports TLS for encryption and mTLS for mutual authentication:

#### Server TLS

**Certificate Sources** ([cmd/allocator/main.go:558-564]()):
- Secret: `allocator-tls` in `agones-system` namespace
- Files: `tls.crt` and `tls.key`
- Auto-reloaded via filesystem watcher ([cmd/allocator/main.go:314-328]())

**Configuration**:
```go
tlsConfig := &tls.Config{
    GetCertificate: h.getTLSCert,  // Dynamic cert loading
}
```

**Sources:** [cmd/allocator/main.go:558-564](), [cmd/allocator/main.go:314-328](), [cmd/allocator/main.go:620-624]()

#### Client Certificate Validation (mTLS)

**Certificate Sources** ([cmd/allocator/main.go:686-713]()):
- Secret directory: `/home/allocator/client-ca/`
- Multiple `.crt` and `.pem` files supported
- Auto-reloaded via filesystem watcher ([cmd/allocator/main.go:330-346]())

**Configuration**:
```go
tlsConfig := &tls.Config{
    ClientAuth: tls.RequireAnyClientCert,
    VerifyPeerCertificate: h.verifyClientCertificate,  // Custom validation
}
```

**Validation Logic** ([cmd/allocator/main.go:626-659]()):
1. Parse client certificate chain
2. Build intermediate certificate pool
3. Verify against CA pool with `ExtKeyUsageClientAuth`
4. Fail if verification fails

**Sources:** [cmd/allocator/main.go:686-713](), [cmd/allocator/main.go:626-659](), [cmd/allocator/main.go:330-346]()

#### Multi-Cluster mTLS

For remote allocation calls, the primary cluster acts as a gRPC client:

**Client Certificates** ([pkg/gameserverallocations/allocator.go:441-455]()):
- Secret specified in `GameServerAllocationPolicy.ConnectionInfo.SecretName`
- Keys: `tls.crt`, `tls.key`, `ca.crt`
- Used to authenticate to remote allocator

**Server CA Validation** ([pkg/gameserverallocations/allocator.go:424-435]()):
- Custom CA from `ConnectionInfo.ServerCA` or secret's `ca.crt`
- Validates remote allocator's TLS certificate
- Supports self-signed certificates

**Sources:** [pkg/gameserverallocations/allocator.go:406-455]()

### Disable Options

Both TLS and mTLS can be disabled for development:

| Flag | Default | Purpose |
|------|---------|---------|
| `--disable-tls` | false | Disable TLS encryption entirely |
| `--disable-mtls` | false | Disable client certificate validation (keep TLS) |

**Sources:** [cmd/allocator/main.go:81-82](), [cmd/allocator/main.go:105-106]()

## Metrics and Observability

The allocator exports OpenCensus metrics for monitoring allocation performance:

**gRPC Metrics** ([cmd/allocator/metrics.go:22-28]()):
- Server views from `ocgrpc.DefaultServerViews`
- Request counts, latencies, errors

**Allocation Metrics** ([pkg/gameserverallocations/metrics.go]()):
- Allocation attempt counts
- Retry counts
- Latency measurements
- Per-cluster metrics for multi-cluster

**Health Checks** ([cmd/allocator/main.go:264-273]()):
- Readiness probe: `/ready` - checks Kubernetes API connectivity
- Liveness probe: `/live` - basic health status

**Sources:** [cmd/allocator/metrics.go:22-28](), [cmd/allocator/main.go:264-273]()

## Configuration

### Allocator Service Configuration

Configuration via environment variables and flags:

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| HTTP Port | `--http-port` | -1 | HTTP server port (disabled if -1) |
| gRPC Port | `--grpc-port` | -1 | gRPC server port (disabled if -1) |
| Remote Timeout | `--remote-allocation-timeout` | 10s | Timeout per remote allocation call |
| Total Timeout | `--total-remote-allocation-timeout` | 30s | Total timeout including retries |
| Batch Wait | `--allocation-batch-wait-time` | 500ms | Wait time for batch accumulation |
| API QPS | `--api-server-qps` | 400 | Sustained QPS to Kubernetes API |
| API Burst | `--api-server-qps-burst` | 500 | Burst QPS to Kubernetes API |

**Sources:** [cmd/allocator/main.go:96-135]()

### Extension Controller Configuration

When running in the controller (not standalone allocator):

**Initialization** ([pkg/gameserverallocations/controller.go:63-97]()):
```go
NewExtensions(
    apiServer,
    health,
    counter,
    kubeClient,
    kubeInformerFactory,
    agonesClient,
    agonesInformerFactory,
    remoteAllocationTimeout,     // 10s default
    totalAllocationTimeout,      // 30s default
    allocationBatchWaitTime,     // 500ms default
)
```

**Sources:** [pkg/gameserverallocations/controller.go:63-97]()

## Error Handling

### Allocation Error Types

| Error | Cause | Recovery |
|-------|-------|----------|
| `ErrNoGameServer` | No matching GameServers available | Return `UnAllocated` state |
| `ErrConflictInGameServerSelection` | GameServer already allocated (conflict) | Return `Contention` state |
| `ErrGameServerUpdateConflict` | Update failed due to version conflict | Retry with backoff |
| `ErrTotalTimeoutExceeded` | Remote allocation timeout exceeded | Return error to client |

**Sources:** [pkg/gameserverallocations/allocator.go:62-72]()

### Retry Logic

**Local Allocation Retry** ([pkg/gameserverallocations/allocator.go:256-276]()):
- Retries with `allocationRetry` backoff (5 steps, 10ms base)
- Continues on conflicts, stops on `ErrNoGameServer`
- Triggers cache resync on unexpected errors

**Remote Allocation Retry** ([pkg/gameserverallocations/allocator.go:376-401]()):
- Retries with `remoteAllocationRetry` backoff (7 steps, 100ms base, 2x factor)
- Tries each endpoint in `AllocationEndpoints` array
- Stops on context timeout (`totalRemoteAllocationTimeout`)

**Sources:** [pkg/gameserverallocations/allocator.go:256-276](), [pkg/gameserverallocations/allocator.go:376-401]()

---

# Page: Fleet Autoscaling

# Fleet Autoscaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleetautoscaler_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This document describes the FleetAutoscaler system in Agones, which automatically scales Fleet replica counts based on configurable policies. The FleetAutoscaler controller monitors Fleet resources and adjusts their `spec.replicas` field to maintain desired capacity levels.

For information about Fleet management and lifecycle, see [Fleet Management](#6.2). For GameServer allocation, see [GameServer Allocation](#6.3). For general Fleet specifications, see the [Fleet Reference](#2.2).

---

## FleetAutoscaler Overview

The FleetAutoscaler is a Custom Resource Definition (CRD) that binds to a Fleet and continuously evaluates scaling policies to determine the desired replica count. The FleetAutoscaler controller reconciles the Fleet's actual replica count with the computed desired count.

**Key Characteristics:**
- **Namespace-scoped**: FleetAutoscalers must be in the same namespace as their target Fleet
- **Policy-driven**: Supports multiple policy types (Buffer, Webhook, Counter, List, Schedule, Chain, Wasm)
- **Configurable sync intervals**: Policies are evaluated at fixed intervals (default 30 seconds)
- **Non-disruptive**: Scaling operations update Fleet replicas without disrupting allocated GameServers

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:1-10](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:39-46]()

---

## FleetAutoscaler Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "FleetAutoscaler Controller"
        FASController["Controller<br/>(pkg/fleetautoscalers/controller.go)"]
        WorkerQueue["WorkerQueue"]
        FASThreads["fasThreads map[UID]fasThread"]
    end
    
    subgraph "CRDs"
        FAS["FleetAutoscaler CRD"]
        Fleet["Fleet CRD"]
        GS["GameServer Resources"]
    end
    
    subgraph "Policy Executors"
        BufferPolicy["applyBufferPolicy()"]
        WebhookPolicy["applyWebhookPolicy()"]
        CounterPolicy["applyCounterOrListPolicy()"]
        SchedulePolicy["applySchedulePolicy()"]
        ChainPolicy["applyChainPolicy()"]
        WasmPolicy["applyWasmPolicy()"]
    end
    
    subgraph "External Systems"
        WebhookService["Webhook Service<br/>(HTTP/HTTPS)"]
        WasmModule["Wasm Module<br/>(Extism Plugin)"]
    end
    
    FAS -->|"watches"| FASController
    Fleet -->|"reads status"| FASController
    GS -->|"aggregates for Counter/List"| FASController
    
    FASController -->|"manages"| FASThreads
    FASThreads -->|"enqueues every sync interval"| WorkerQueue
    WorkerQueue -->|"calls syncFleetAutoscaler()"| FASController
    
    FASController -->|"computes desired size"| BufferPolicy
    FASController -->|"computes desired size"| WebhookPolicy
    FASController -->|"computes desired size"| CounterPolicy
    FASController -->|"computes desired size"| SchedulePolicy
    FASController -->|"computes desired size"| ChainPolicy
    FASController -->|"computes desired size"| WasmPolicy
    
    WebhookPolicy -->|"POST FleetAutoscaleReview"| WebhookService
    WasmPolicy -->|"calls function"| WasmModule
    
    FASController -->|"updates spec.replicas"| Fleet
    FASController -->|"updates status"| FAS
```

**Sources:** [pkg/fleetautoscalers/controller.go:103-122](), [pkg/fleetautoscalers/fleetautoscalers.go:59-95]()

### Controller Initialization and Threading Model

The FleetAutoscaler controller uses a thread-per-FleetAutoscaler model. Each FleetAutoscaler resource gets its own goroutine that enqueues scaling operations at the configured sync interval.

```mermaid
sequenceDiagram
    participant Informer as FleetAutoscaler Informer
    participant Controller as Controller
    participant ThreadMap as fasThreads map
    participant Goroutine as Sync Goroutine
    participant WorkerQueue as WorkerQueue
    
    Note over Informer: FleetAutoscaler Created
    Informer->>Controller: AddFunc(fas)
    Controller->>Controller: addFasThread(fas)
    Controller->>ThreadMap: Store UID -> fasThread
    Controller->>Goroutine: Start wait.Until() with sync interval
    Controller->>WorkerQueue: Immediate enqueue
    
    loop Every sync interval
        Goroutine->>WorkerQueue: Enqueue(fas)
    end
    
    Note over Informer: FleetAutoscaler Updated
    Informer->>Controller: UpdateFunc(fas)
    Controller->>Controller: updateFasThread(fas)
    alt Generation changed
        Controller->>ThreadMap: Get old thread
        Controller->>Goroutine: Cancel context
        Controller->>Controller: deleteFasThread(fas)
        Controller->>Controller: addFasThread(fas)
    end
    
    Note over Informer: FleetAutoscaler Deleted
    Informer->>Controller: DeleteFunc(fas)
    Controller->>Controller: deleteFasThread(fas)
    Controller->>Goroutine: Cancel context
    Controller->>ThreadMap: Delete UID
```

**Sources:** [pkg/fleetautoscalers/controller.go:487-526](), [pkg/fleetautoscalers/controller.go:528-547](), [pkg/fleetautoscalers/controller.go:161-176]()

### Thread State Management

Each `fasThread` maintains state across sync cycles to avoid redundant initialization:

| Field | Type | Purpose |
|-------|------|---------|
| `cancel` | `context.CancelFunc` | Stops the sync goroutine |
| `state.wasmPlugin` | `*extism.Plugin` | Cached Wasm plugin instance |
| `state.httpClient` | `*http.Client` | HTTP client for Webhook/Wasm policies |
| `generation` | `int64` | FleetAutoscaler generation for change detection |

**Sources:** [pkg/fleetautoscalers/controller.go:64-77]()

---

## Scaling Reconciliation Loop

### syncFleetAutoscaler Flow

```mermaid
flowchart TD
    Start["syncFleetAutoscaler(key)"] --> GetFAS["getFleetAutoscalerByKey(key)"]
    GetFAS -->|"nil"| CleanThreads["cleanFasThreads()"]
    GetFAS -->|"found"| GetThread["Get fasThread from map"]
    
    GetThread --> GetFleet["fleetLister.Get(fas.Spec.FleetName)"]
    GetFleet -->|"NotFound"| UpdateUnableToScale["updateStatusUnableToScale()"]
    GetFleet -->|"found, DeletionTimestamp set"| Return["return nil"]
    GetFleet -->|"found, active"| ComputeSize["computeDesiredFleetSize()"]
    
    ComputeSize --> ScaleFleet["scaleFleet(desiredReplicas)"]
    ScaleFleet --> UpdateStatus["updateStatus(currentReplicas, desiredReplicas, scalingLimited)"]
    UpdateStatus --> End["return nil"]
    
    CleanThreads --> End
    UpdateUnableToScale --> End
    Return --> End
```

**Sources:** [pkg/fleetautoscalers/controller.go:306-387]()

### computeDesiredFleetSize Dispatch

The `computeDesiredFleetSize` function dispatches to the appropriate policy implementation based on `Policy.Type`:

```mermaid
flowchart LR
    Compute["computeDesiredFleetSize()"] --> Switch{Policy.Type?}
    
    Switch -->|"BufferPolicyType"| Buffer["applyBufferPolicy()"]
    Switch -->|"WebhookPolicyType"| Webhook["applyWebhookPolicy()"]
    Switch -->|"CounterPolicyType"| Counter["applyCounterOrListPolicy()<br/>(counter)"]
    Switch -->|"ListPolicyType"| List["applyCounterOrListPolicy()<br/>(list)"]
    Switch -->|"SchedulePolicyType"| Schedule["applySchedulePolicy()"]
    Switch -->|"ChainPolicyType"| Chain["applyChainPolicy()"]
    Switch -->|"WasmPolicyType"| Wasm["applyWasmPolicy()"]
    Switch -->|"other"| Error["return error"]
    
    Buffer --> Return["return replicas, limited, err"]
    Webhook --> Return
    Counter --> Return
    List --> Return
    Schedule --> Return
    Chain --> Return
    Wasm --> Return
    Error --> Return
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:59-95]()

---

## Policy Types

### Buffer Policy

The Buffer policy maintains a fixed number or percentage of "ready" (non-allocated) GameServers in the Fleet. This is the simplest and most common autoscaling strategy.

**Configuration Fields:**
- `bufferSize` (required): Desired ready replicas as absolute number (e.g., `5`) or percentage (e.g., `"20%"`)
- `minReplicas` (optional): Minimum fleet size (default: `bufferSize` if absolute, or must be specified if percentage)
- `maxReplicas` (required): Maximum fleet size

**Algorithm:**

```mermaid
flowchart TD
    Start["applyBufferPolicy()"] --> CheckType{bufferSize.Type?}
    
    CheckType -->|"Int"| AbsoluteCalc["replicas = AllocatedReplicas + bufferSize"]
    CheckType -->|"String (percent)"| PercentCalc["bufferPercent = parse percentage<br/>replicas = ceil(AllocatedReplicas * 100 / (100 - bufferPercent))"]
    
    AbsoluteCalc --> CheckMin["if replicas < minReplicas"]
    PercentCalc --> CheckMin
    
    CheckMin -->|"true"| SetMin["replicas = minReplicas<br/>scalingInLimited = true"]
    CheckMin -->|"false"| CheckMax["if replicas > maxReplicas"]
    SetMin --> CheckMax
    
    CheckMax -->|"true"| SetMax["replicas = maxReplicas<br/>scalingOutLimited = true"]
    CheckMax -->|"false"| Return["return replicas, limited, nil"]
    SetMax --> Return
```

**Example Calculation (Absolute):**
- Fleet has 40 allocated, 10 ready (50 total)
- `bufferSize: 20`, `maxReplicas: 100`
- Desired = 40 + 20 = **60 replicas**

**Example Calculation (Percentage):**
- Fleet has 50 allocated, 0 ready (50 total)
- `bufferSize: "20%"`, `maxReplicas: 100`
- Percentage means 20% should be ready, so 80% allocated
- Desired = ceil(50 * 100 / 80) = **63 replicas**

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:360-397](), [site/content/en/docs/Reference/fleetautoscaler.md:13-55]()

---

### Webhook Policy

The Webhook policy delegates scaling decisions to an external HTTP service. This enables custom scaling logic based on external systems (matchmakers, analytics, etc.).

**Configuration Fields:**
- `service` (optional): Kubernetes Service reference
  - `name`: Service name
  - `namespace`: Service namespace (default: `"default"`)
  - `path`: URL path (default: `""`)
  - `port`: Service port (default: `8000`)
- `url` (optional): Direct URL (alternative to `service`)
- `caBundle` (optional): PEM-encoded CA certificate for HTTPS

**Request/Response Protocol:**

```mermaid
sequenceDiagram
    participant FAS as FleetAutoscaler Controller
    participant HTTP as HTTP Client
    participant Webhook as Webhook Service
    
    Note over FAS: Construct FleetAutoscaleReview
    FAS->>FAS: review.Request = {<br/>  UID: uuid,<br/>  Name: fleet.Name,<br/>  Namespace: fleet.Namespace,<br/>  Status: fleet.Status,<br/>  Labels: fleet.Labels,<br/>  Annotations: fleet.Annotations<br/>}
    
    FAS->>HTTP: POST review (JSON)
    HTTP->>Webhook: FleetAutoscaleReview
    
    Note over Webhook: Custom scaling logic
    Webhook->>Webhook: Compute desired replicas
    
    Webhook->>HTTP: FleetAutoscaleReview with Response
    HTTP->>FAS: review.Response = {<br/>  UID: request.UID,<br/>  Scale: true/false,<br/>  Replicas: desiredReplicas<br/>}
    
    alt Scale == true
        FAS->>FAS: return Replicas
    else Scale == false
        FAS->>FAS: return current fleet.Status.Replicas
    end
```

**Data Structures (Go types):**

```go
type FleetAutoscaleReview struct {
    Request  *FleetAutoscaleRequest
    Response *FleetAutoscaleResponse
}

type FleetAutoscaleRequest struct {
    UID         types.UID
    Name        string
    Namespace   string
    Status      v1.FleetStatus
    Labels      map[string]string      // if FeatureFleetAutoscaleRequestMetaData enabled
    Annotations map[string]string      // if FeatureFleetAutoscaleRequestMetaData enabled
}

type FleetAutoscaleResponse struct {
    UID      types.UID
    Scale    bool    // Whether to scale
    Replicas int32   // Target replica count
}
```

**URL Construction:**
- If `url` is specified: Parse directly
- If `service` is specified: `{scheme}://{name}.{namespace}.svc:{port}/{path}`
- Scheme is `https` if `caBundle` is present, otherwise `http`

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:276-358](), [site/content/en/docs/Reference/fleetautoscaler.md:132-260](), [pkg/fleetautoscalers/fleetautoscalers.go:197-251]()

---

### Counter and List Policies

Counter and List policies enable autoscaling based on aggregated capacity tracking across GameServers in a Fleet. These policies require the `CountsAndLists` feature flag (Beta).

**Counter Policy** maintains a buffer of available counter capacity:

| Field | Description |
|-------|-------------|
| `key` | Name of the Counter (e.g., `"rooms"`) |
| `bufferSize` | Available capacity buffer (absolute or percentage) |
| `minCapacity` | Minimum aggregate counter capacity |
| `maxCapacity` | Maximum aggregate counter capacity |

**List Policy** maintains a buffer of available list capacity:

| Field | Description |
|-------|-------------|
| `key` | Name of the List (e.g., `"players"`) |
| `bufferSize` | Available capacity buffer (absolute or percentage) |
| `minCapacity` | Minimum aggregate list capacity |
| `maxCapacity` | Maximum aggregate list capacity |

**Scaling Algorithm:**

```mermaid
flowchart TD
    Start["applyCounterOrListPolicy()"] --> ListGS["List all GameServers in Fleet"]
    ListGS --> Filter["Filter: Ready, Allocated, Reserved states"]
    
    Filter --> Aggregate["Aggregate across GameServers:<br/>aggregateCount = sum(counter.Count or list.Length)<br/>aggregateCapacity = sum(counter.Capacity or list.Capacity)"]
    
    Aggregate --> CalcAvailable["availableCapacity = aggregateCapacity - aggregateCount"]
    
    CalcAvailable --> CheckBuffer{bufferSize.Type?}
    CheckBuffer -->|"Int"| AbsBuffer["availableCapacity < bufferSize.IntValue()?"]
    CheckBuffer -->|"Percent"| PercentBuffer["availableCapacity < (bufferSize% * aggregateCapacity)?"]
    
    AbsBuffer -->|"true (need more)"| CalcIncrease["additionalCapacityNeeded = bufferSize - availableCapacity<br/>newCapacityNeeded = aggregateCapacity + additionalCapacityNeeded"]
    PercentBuffer -->|"true (need more)"| CalcIncrease
    
    AbsBuffer -->|"false (have enough)"| CalcDecrease
    PercentBuffer -->|"false (have enough)"| CalcDecrease
    
    CalcIncrease --> FindReplicas["Find minimum replicas to achieve newCapacityNeeded<br/>using per-GameServer capacity"]
    
    CalcDecrease["excessCapacity = availableCapacity - bufferSize<br/>newCapacityNeeded = aggregateCapacity - excessCapacity"] --> FindReplicas
    
    FindReplicas --> ApplyLimits["Apply minCapacity/maxCapacity limits<br/>scalingLimited = clamped?"]
    
    ApplyLimits --> Return["return replicas, scalingLimited, nil"]
```

**Example (Counter):**
- Fleet has 3 GameServers, each with counter `"rooms"` capacity 10
- Current: GS1 has 7 rooms, GS2 has 5 rooms, GS3 has 3 rooms
- Aggregate: count=15, capacity=30, available=15
- Policy: `bufferSize: 10`, `maxCapacity: 100`
- Since available (15) > buffer (10), no scaling needed

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:399-442](), [pkg/fleetautoscalers/fleetautoscalers.go:444-785](), [site/content/en/docs/Reference/fleetautoscaler.md:57-130]()

---

### Schedule Policy

Schedule policies apply another policy only during specific time windows. This enables time-based scaling (e.g., scale up during peak hours).

**Configuration Fields:**
- `between`: Time range when policy can be active
  - `start`: RFC3339 timestamp (optional, default: immediately)
  - `end`: RFC3339 timestamp (optional, default: never)
- `activePeriod`: Recurring schedule within `between` window
  - `timezone`: IANA timezone (default: `"UTC"`)
  - `startCron`: Cron expression for when to start applying policy
  - `duration`: How long to apply policy (empty = indefinite)
- `policy`: The nested policy to apply (any policy type except Chain)

**Evaluation Logic:**

```mermaid
flowchart TD
    Start["applySchedulePolicy(now)"] --> CheckBetween{"now in [start, end)?"}
    
    CheckBetween -->|"false"| Inactive["return InactiveScheduleError"]
    CheckBetween -->|"true"| CheckCron{"startCron specified?"}
    
    CheckCron -->|"false"| ApplyPolicy["recursively compute policy"]
    CheckCron -->|"true"| ParseCron["Parse cron in timezone"]
    
    ParseCron --> CalcNext["nextSchedule = cron.Next(start or now)<br/>scheduleEnd = nextSchedule + duration"]
    
    CalcNext --> CheckActive{"now in [nextSchedule, scheduleEnd)?"}
    
    CheckActive -->|"false"| Inactive
    CheckActive -->|"true"| ApplyPolicy
    
    ApplyPolicy --> Return["return replicas, limited, err"]
    Inactive --> ReturnInactive["return 0, false, InactiveScheduleError"]
```

**Example:**
```yaml
schedule:
  between:
    start: "2024-10-31T00:00:00-07:00"
    end: ""
  activePeriod:
    timezone: "America/Los_Angeles"
    startCron: "0 0 * * *"  # Midnight daily
    duration: ""  # Indefinite
  policy:
    type: Buffer
    buffer:
      bufferSize: 10
      maxReplicas: 50
```

This applies a buffer policy of 10 starting October 31, 2024, every day at midnight PST, indefinitely.

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:787-884](), [site/content/en/docs/Reference/fleetautoscaler.md:386-433]()

---

### Chain Policy

Chain policies evaluate a list of policies in priority order. The first active policy determines the scaling decision. This enables fallback behavior (e.g., scheduled scaling with webhook fallback).

**Configuration:**
- `chain`: Array of policy entries, evaluated in order
  - `id` (optional): Identifier for the policy (default: index)
  - Policy specification (Schedule, Webhook, Buffer, etc.)

**Evaluation Logic:**

```mermaid
flowchart TD
    Start["applyChainPolicy()"] --> Iterate["for each policy in chain (order matters)"]
    
    Iterate --> Compute["computeDesiredFleetSize(policy)"]
    
    Compute --> CheckErr{"err == nil?"}
    CheckErr -->|"true"| Success["Update currChainEntry = policy.Type<br/>return replicas, limited, nil"]
    
    CheckErr -->|"false"| IsInactive{"err is InactiveScheduleError?"}
    IsInactive -->|"true"| Continue["continue to next policy"]
    IsInactive -->|"false"| PropagateErr["return 0, false, err"]
    
    Continue --> Iterate
    
    Iterate -->|"no more policies"| NoActive["return 0, false, InactiveScheduleError"]
```

**Example:**
```yaml
chain:
  - id: "scheduled-event"
    type: Schedule
    schedule:
      between:
        start: "2024-10-31T00:00:00-07:00"
        end: "2024-10-31T22:00:00-07:00"
      policy:
        type: Buffer
        buffer:
          bufferSize: 10
          maxReplicas: 50
  - id: "webhook"
    type: Webhook
    webhook:
      service:
        name: autoscaler-webhook
  - id: "default"
    type: Buffer
    buffer:
      bufferSize: 2
      maxReplicas: 10
```

This evaluates:
1. Schedule policy (active only Oct 31, 2024)
2. Webhook policy (if schedule inactive)
3. Default buffer policy (if webhook fails)

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:886-925](), [site/content/en/docs/Reference/fleetautoscaler.md:439-504]()

---

### Wasm Policy

Wasm policies execute WebAssembly modules to compute scaling decisions. This provides sandboxed custom logic without external services. Requires `WasmAutoscaler` feature flag (Alpha).

**Configuration Fields:**
- `function`: Exported function name to call (default: `"scale"`)
- `config`: Key-value configuration passed to the Wasm module
- `from.url`: URL configuration (service or direct URL)
- `hash`: Hex-encoded SHA256 hash of the Wasm module (recommended)

**Execution Flow:**

```mermaid
sequenceDiagram
    participant FAS as FleetAutoscaler Controller
    participant HTTP as HTTP Client
    participant Storage as URL/Service
    participant Extism as Extism Plugin
    
    alt First invocation
        FAS->>HTTP: GET wasm module URL
        HTTP->>Storage: Fetch .wasm file
        Storage->>HTTP: Wasm bytes
        HTTP->>FAS: Wasm bytes
        
        FAS->>FAS: Validate hash (if specified)
        FAS->>Extism: NewPlugin(manifest, config)
        Extism->>FAS: plugin instance
        Note over FAS: Cache plugin in fasState
    end
    
    Note over FAS: Construct FleetAutoscaleReview JSON
    FAS->>Extism: plugin.CallWithContext(function, reviewJSON)
    
    Note over Extism: Execute Wasm function with PDK
    Extism->>Extism: Parse input JSON<br/>Run scaling logic<br/>Output response JSON
    
    Extism->>FAS: response JSON
    FAS->>FAS: Unmarshal FleetAutoscaleReview
    
    alt response.Scale == true
        FAS->>FAS: return response.Replicas
    else response.Scale == false
        FAS->>FAS: return current fleet.Status.Replicas
    end
```

**Wasm Function Interface (Extism PDK):**

Input (via `pdk.InputJSON()`):
```json
{
  "request": {
    "uid": "...",
    "name": "fleet-name",
    "namespace": "default",
    "status": {
      "replicas": 10,
      "readyReplicas": 5,
      "allocatedReplicas": 3,
      "reservedReplicas": 0
    },
    "labels": {...},
    "annotations": {...}
  }
}
```

Output (via `pdk.OutputJSON()`):
```json
{
  "response": {
    "uid": "...",
    "scale": true,
    "replicas": 15
  }
}
```

**Plugin Lifecycle:**
- Plugin is created on first sync and cached in `fasThread.state.wasmPlugin`
- Plugin persists across sync cycles until FleetAutoscaler is deleted or generation changes
- Plugin runs in sandboxed environment with WASI support

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:97-195](), [site/content/en/docs/Reference/fleetautoscaler.md:263-383]()

---

## Sync Strategy

### Fixed Interval Sync

Currently, Agones supports only `FixedInterval` sync type. The sync configuration determines how frequently the autoscaling policy is evaluated.

**Configuration:**
```yaml
sync:
  type: FixedInterval
  fixedInterval:
    seconds: 30  # Default is 30
```

**Implementation:**

Each FleetAutoscaler has a dedicated goroutine that enqueues the resource at the configured interval:

```go
// pkg/fleetautoscalers/controller.go:487-526
func (c *Controller) addFasThread(fas *autoscalingv1.FleetAutoscaler, lock bool) {
    duration := time.Duration(fas.Spec.Sync.FixedInterval.Seconds) * time.Second
    
    ctx, cancel := context.WithCancel(context.Background())
    thread := fasThread{
        cancel:     cancel,
        generation: fas.Generation,
        state:      fasState{},
    }
    
    c.fasThreads[fas.ObjectMeta.UID] = thread
    
    // Immediate enqueue on creation
    c.workerqueue.Enqueue(fas)
    
    // Periodic enqueue
    go func() {
        wait.Until(func() {
            c.workerqueue.Enqueue(fas)
        }, duration, ctx.Done())
    }()
}
```

**Worker Queue Processing:**
- Worker queue has rate limiting (3 second backoff)
- Ensures only one sync operation runs at a time per FleetAutoscaler
- Retries on transient errors

**Sources:** [pkg/fleetautoscalers/controller.go:487-526](), [pkg/fleetautoscalers/controller.go:152](), [site/content/en/docs/Reference/fleetautoscaler.md:47-54]()

---

## Status Tracking

### FleetAutoscalerStatus Fields

The FleetAutoscaler status provides observability into autoscaling operations:

| Field | Type | Description |
|-------|------|-------------|
| `currentReplicas` | `int32` | Fleet replicas at last sync |
| `desiredReplicas` | `int32` | Computed desired replicas |
| `lastScaleTime` | `*metav1.Time` | Timestamp of last scaling operation |
| `ableToScale` | `bool` | Whether autoscaler can scale the Fleet |
| `scalingLimited` | `bool` | Whether scaling was clamped by min/max |
| `lastAppliedPolicy` | `FleetAutoscalerPolicyType` | Policy type that was applied |

**Status Update Logic:**

```mermaid
flowchart TD
    Start["updateStatus()"] --> CreateCopy["fasCopy = fas.DeepCopy()"]
    
    CreateCopy --> SetFields["fasCopy.Status.AbleToScale = true<br/>fasCopy.Status.ScalingLimited = scalingLimited<br/>fasCopy.Status.CurrentReplicas = currentReplicas<br/>fasCopy.Status.DesiredReplicas = desiredReplicas"]
    
    SetFields --> CheckChain{"Policy.Type == Chain?"}
    CheckChain -->|"true"| SetChainPolicy["fasCopy.Status.LastAppliedPolicy = currChainEntry"]
    CheckChain -->|"false"| SetPolicy["fasCopy.Status.LastAppliedPolicy = Policy.Type"]
    
    SetChainPolicy --> CheckScaled{"scaled?"}
    SetPolicy --> CheckScaled
    
    CheckScaled -->|"true"| SetTimestamp["fasCopy.Status.LastScaleTime = now"]
    CheckScaled -->|"false"| CheckChanged
    SetTimestamp --> CheckChanged
    
    CheckChanged{"Status changed?"} -->|"true"| UpdateAPI["UpdateStatus(fasCopy)"]
    CheckChanged -->|"false"| End["return nil"]
    
    UpdateAPI --> RecordEvent{"scalingLimited?"}
    RecordEvent -->|"true"| Event["Record ScalingLimited warning event"]
    RecordEvent -->|"false"| End
    Event --> End
```

**Unable to Scale Status:**

When the Fleet cannot be found or is being deleted, the status is updated to reflect inability to scale:

```go
// pkg/fleetautoscalers/controller.go:468-485
func (c *Controller) updateStatusUnableToScale(ctx context.Context, fas *autoscalingv1.FleetAutoscaler) error {
    fasCopy := fas.DeepCopy()
    fasCopy.Status.AbleToScale = false
    fasCopy.Status.ScalingLimited = false
    fasCopy.Status.CurrentReplicas = 0
    fasCopy.Status.DesiredReplicas = 0
    fasCopy.Status.LastAppliedPolicy = ""
    // ...update...
}
```

**Sources:** [pkg/fleetautoscalers/controller.go:429-466](), [pkg/fleetautoscalers/controller.go:468-485](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:306-338]()

---

## Validation and Admission Control

### Webhook Handlers

The FleetAutoscaler controller registers mutating and validating webhooks:

```mermaid
graph LR
    subgraph "Webhook Endpoints"
        Mutate["/mutate<br/>mutationHandler()"]
        Validate["/validate<br/>validationHandler()"]
    end
    
    subgraph "Operations"
        MutateCreate["Create: Apply defaults"]
        MutateUpdate["Update: Apply defaults"]
        ValidateCreate["Create: Validate spec"]
        ValidateUpdate["Update: Validate spec"]
    end
    
    Mutate -->|"Create operation"| MutateCreate
    Mutate -->|"Update operation"| MutateUpdate
    Validate -->|"Create operation"| ValidateCreate
    Validate -->|"Update operation"| ValidateUpdate
```

**Mutation Handler (Default Application):**
- Applies `ApplyDefaults()` to ensure `Sync` field is populated
- Default sync type: `FixedInterval` with 30 seconds
- Returns JSON patch to update the resource

**Validation Handler:**
- Calls `Validate()` method on FleetAutoscaler
- Returns validation errors as admission response

**Sources:** [pkg/fleetautoscalers/controller.go:181-195](), [pkg/fleetautoscalers/controller.go:244-278](), [pkg/fleetautoscalers/controller.go:280-304]()

### Validation Rules

The `Validate()` method enforces policy-specific rules:

**Buffer Policy Validation:**
- `bufferSize` must be > 0
- `maxReplicas` must be > 0
- `maxReplicas` >= `bufferSize` (if absolute)
- `minReplicas` <= `maxReplicas`
- If `minReplicas` > 0, it must be >= `bufferSize` (if absolute)
- If `bufferSize` is percentage:
  - Must be in range (0%, 100%]
  - `minReplicas` must be > 0

**Webhook Policy Validation:**
- Either `url` or `service` must be specified, not both
- If `service` specified, `name` cannot be empty
- If `url` specified, must be valid URL
- If `caBundle` specified, must contain valid PEM certificates

**Counter/List Policy Validation:**
- `key` must be non-empty
- `bufferSize` must be > 0
- `maxCapacity` must be > 0
- `maxCapacity` >= `bufferSize` (if absolute)
- If `minCapacity` > 0:
  - `minCapacity` < `maxCapacity`
  - `minCapacity` >= `bufferSize` (if absolute)

**Schedule Policy Validation:**
- `between.start` and `between.end` must be valid RFC3339 timestamps
- If both specified, `start` < `end`
- `activePeriod.timezone` must be valid IANA timezone
- `activePeriod.startCron` must be valid cron expression
- `activePeriod.duration` must be valid duration or empty
- Nested `policy` cannot be `Chain` type

**Chain Policy Validation:**
- `chain` must have at least one entry
- Chain cannot contain other `Chain` policies (no nesting)

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:346-689]()

---

## Fleet Scaling Operation

### scaleFleet Implementation

When `syncFleetAutoscaler` computes a new desired replica count, it calls `scaleFleet` to update the Fleet:

```go
// pkg/fleetautoscalers/controller.go:410-427
func (c *Controller) scaleFleet(ctx context.Context, fas *autoscalingv1.FleetAutoscaler, 
                                 f *agonesv1.Fleet, replicas int32) error {
    if replicas != f.Spec.Replicas {
        fCopy := f.DeepCopy()
        fCopy.Spec.Replicas = replicas
        
        fCopy, err := c.fleetGetter.Fleets(f.ObjectMeta.Namespace).Update(ctx, fCopy, metav1.UpdateOptions{})
        if err != nil {
            c.recorder.Eventf(fas, corev1.EventTypeWarning, "AutoScalingFleetError",
                "Error on scaling fleet %s from %d to %d. Error: %s", 
                fCopy.ObjectMeta.Name, f.Spec.Replicas, fCopy.Spec.Replicas, err.Error())
            return err
        }
        
        c.recorder.Eventf(fas, corev1.EventTypeNormal, "AutoScalingFleet",
            "Scaling fleet %s from %d to %d", 
            fCopy.ObjectMeta.Name, f.Spec.Replicas, fCopy.Spec.Replicas)
    }
    
    return nil
}
```

**Key Points:**
- Updates only `Spec.Replicas` field
- No-op if desired replicas equals current replicas
- Records events for observability
- Errors propagate to status update

**Sources:** [pkg/fleetautoscalers/controller.go:410-427]()

### Fleet Controller Reconciliation

Once the Fleet's `Spec.Replicas` is updated, the Fleet controller (documented in [Fleet Management](#6.2)) reconciles the actual GameServer count:

1. Fleet controller watches Fleet resources
2. Computes delta between `Spec.Replicas` and current GameServerSet replicas
3. Creates new GameServers or deletes excess GameServers
4. Respects `RollingUpdate` or `Recreate` strategy
5. Updates Fleet status with current replica counts

**Sources:** Related to [Fleet Management](#6.2)

---

## Event Recording

### Event Types

The FleetAutoscaler controller records Kubernetes events for important operations:

| Event Type | Reason | Scenario |
|------------|--------|----------|
| Warning | `FailedGetFleet` | Fleet not found |
| Warning | `FleetAutoscaler` | Error computing desired size |
| Warning | `ScalingLimited` | Scaling clamped by min/max |
| Warning | `AutoScalingFleetError` | Error updating Fleet replicas |
| Normal | `AutoScalingFleet` | Successfully scaled Fleet |

**Example Event Recording:**

```go
// pkg/fleetautoscalers/controller.go:366-374
if err != nil {
    if !errors.Is(err, InactiveScheduleError{}) {
        c.recorder.Eventf(fas, corev1.EventTypeWarning, "FleetAutoscaler",
            "Error calculating desired fleet size on FleetAutoscaler %s. Error: %s", 
            fas.ObjectMeta.Name, err.Error())
        
        if err := c.updateStatusUnableToScale(ctx, fas); err != nil {
            return err
        }
    }
    return errors.Wrapf(err, "error calculating autoscaling fleet: %s", fleet.ObjectMeta.Name)
}
```

**Sources:** [pkg/fleetautoscalers/controller.go:155-158](), [pkg/fleetautoscalers/controller.go:335-337](), [pkg/fleetautoscalers/controller.go:366-370](), [pkg/fleetautoscalers/controller.go:417-423](), [pkg/fleetautoscalers/controller.go:456]()

---

## Testing and Examples

### End-to-End Tests

The E2E test suite validates FleetAutoscaler behavior:

**Key Test Cases:**
- `TestAutoscalerBasicFunctions`: Buffer policy scaling up/down, percentage buffer, min/max limits
- `TestFleetAutoScalerRollingUpdate`: Interaction with Fleet RollingUpdate strategy
- `TestAutoscalerStressCreate`: Validation of random policy configurations
- `TestAutoscalerWebhook`: Webhook policy with HTTP endpoint
- `TestFleetAutoscalerTLSWebhook`: Webhook policy with HTTPS and mTLS
- `TestAutoscalerWebhookWithMetadata`: Webhook policy with Fleet metadata (requires feature flag)
- `TestCounterAutoscaler`: Counter policy scaling
- `TestListAutoscaler`: List policy scaling

**Example Test Flow (Buffer Policy):**

```mermaid
sequenceDiagram
    participant Test as E2E Test
    participant K8s as Kubernetes API
    participant FAS as FleetAutoscaler Controller
    participant Fleet as Fleet Controller
    
    Test->>K8s: Create Fleet (replicas: 2)
    K8s->>Fleet: Reconcile
    Fleet->>K8s: Create 2 GameServers
    
    Test->>K8s: Create FleetAutoscaler (bufferSize: 5)
    K8s->>FAS: Watch event
    FAS->>FAS: addFasThread()
    FAS->>FAS: syncFleetAutoscaler()
    FAS->>FAS: compute: 0 allocated + 5 buffer = 5 desired
    FAS->>K8s: Update Fleet.Spec.Replicas = 5
    
    Test->>Test: Wait for Fleet.Status.ReadyReplicas == 5
    
    Test->>K8s: Allocate 1 GameServer
    K8s->>FAS: Next sync interval
    FAS->>FAS: compute: 1 allocated + 5 buffer = 6 desired
    FAS->>K8s: Update Fleet.Spec.Replicas = 6
    
    Test->>Test: Wait for Fleet.Status.ReadyReplicas == 5
    Test->>Test: Assert Fleet.Status.AllocatedReplicas == 1
```

**Sources:** [test/e2e/fleetautoscaler_test.go:68-148](), [test/e2e/fleetautoscaler_test.go:429-533](), [test/e2e/fleetautoscaler_test.go:894-1155]()

### Example Configurations

**Simple Buffer Autoscaler:**
```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: fleet-autoscaler-example
spec:
  fleetName: fleet-example
  policy:
    type: Buffer
    buffer:
      bufferSize: 5
      minReplicas: 10
      maxReplicas: 20
  sync:
    type: FixedInterval
    fixedInterval:
      seconds: 30
```

**Counter-based Autoscaler:**
```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: fleet-autoscaler-counter
spec:
  fleetName: fleet-example
  policy:
    type: Counter
    counter:
      key: rooms
      bufferSize: 5
      minCapacity: 10
      maxCapacity: 100
```

**Webhook Autoscaler:**
```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: webhook-fleet-autoscaler
spec:
  fleetName: simple-game-server
  policy:
    type: Webhook
    webhook:
      service:
        name: autoscaler-webhook-service
        namespace: default
        path: scale
```

**Sources:** [examples/fleetautoscaler.yaml:1-58](), [site/content/en/docs/Reference/fleetautoscaler.md:69-94](), [site/content/en/docs/Reference/fleetautoscaler.md:148-178]()

---

## Advanced Topics

### State Management Across Syncs

The `fasState` struct persists across sync cycles for performance:

```go
// pkg/fleetautoscalers/controller.go:64-70
type fasState struct {
    wasmPlugin *extism.Plugin
    httpClient *http.Client
}
```

**Lifecycle:**
- Created when FleetAutoscaler is first synced
- Persists in `fasThread.state` across all sync cycles
- Destroyed when FleetAutoscaler is deleted or generation changes
- Enables caching of expensive resources (HTTP clients, Wasm plugins)

**HTTP Client Caching:**
- Created on first Webhook or Wasm policy execution
- Reused for all subsequent requests
- Configured with TLS settings from `caBundle`
- 15-second timeout

**Wasm Plugin Caching:**
- Downloaded and compiled on first Wasm policy execution
- Reused for all subsequent function calls
- Validated with SHA256 hash if specified
- Runs in sandboxed Extism runtime

**Sources:** [pkg/fleetautoscalers/controller.go:64-70](), [pkg/fleetautoscalers/controller.go:72-88](), [pkg/fleetautoscalers/fleetautoscalers.go:110-155]()

### Generation Change Detection

FleetAutoscaler updates trigger thread recreation only when the `generation` field changes:

```go
// pkg/fleetautoscalers/controller.go:528-547
func (c *Controller) updateFasThread(ctx context.Context, fas *autoscalingv1.FleetAutoscaler) {
    c.fasThreadMutex.Lock()
    defer c.fasThreadMutex.Unlock()
    
    thread, ok := c.fasThreads[fas.ObjectMeta.UID]
    if !ok {
        c.addFasThread(fas, false)
        return
    }
    
    if fas.Generation != thread.generation {
        c.loggerForFleetAutoscaler(fas).Debug("Fleet autoscaler generation updated, recreating thread")
        c.deleteFasThread(ctx, fas, false)
        c.addFasThread(fas, false)
    }
}
```

This ensures:
- Status updates don't recreate threads
- Only spec changes trigger thread recreation
- Cached state (HTTP clients, Wasm plugins) is properly cleaned up

**Sources:** [pkg/fleetautoscalers/controller.go:528-547]()

### Logging and Observability

The controller uses structured logging with context:

```go
// pkg/fleetautoscalers/controller.go:224-243
func loggerForFleetAutoscaler(fas *autoscalingv1.FleetAutoscaler, logger *logrus.Entry) *logrus.Entry {
    fasName := "NilFleetAutoScaler"
    if fas != nil {
        fasName = fas.Namespace + "/" + fas.Name
    }
    return loggerForFleetAutoscalerKey(fasName, logger).WithField("fas", fas)
}
```

**FasLogger** helper provides consistent logging and event recording:

```go
// pkg/fleetautoscalers/controller.go:95-101
type FasLogger struct {
    fas            *autoscalingv1.FleetAutoscaler
    baseLogger     *logrus.Entry
    recorder       record.EventRecorder
    currChainEntry *autoscalingv1.FleetAutoscalerPolicyType
}
```

Used throughout policy implementations to:
- Log policy completion
- Track which chain entry was applied
- Record Kubernetes events

**Sources:** [pkg/fleetautoscalers/controller.go:95-101](), [pkg/fleetautoscalers/controller.go:224-243](), [pkg/fleetautoscalers/fleetautoscalers.go:393-395]()

### Feature Gates

Several FleetAutoscaler features are gated:

| Feature Flag | Stage | Description |
|--------------|-------|-------------|
| `CountsAndLists` | Beta | Counter and List policy types |
| `ScheduledAutoscaler` | Beta | Schedule and Chain policy types |
| `WasmAutoscaler` | Alpha | Wasm policy type |
| `FleetAutoscaleRequestMetaData` | Beta | Include Fleet labels/annotations in webhook/wasm requests |

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:98-100](), [pkg/fleetautoscalers/fleetautoscalers.go:168-171](), [pkg/fleetautoscalers/fleetautoscalers.go:303-306]()

---

## Related Documentation

- [Fleet Management](#6.2) - Fleet lifecycle and GameServerSet orchestration
- [GameServer Allocation](#6.3) - Allocation algorithms and batch processing
- [Custom Resource Definitions](#2.2) - CRD schemas and relationships
- [Control Plane Components](#2.1) - agones-controller architecture

---

**Primary Sources:**
- [pkg/fleetautoscalers/controller.go:1-600]()
- [pkg/fleetautoscalers/fleetautoscalers.go:1-925]()
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:1-689]()
- [site/content/en/docs/Reference/fleetautoscaler.md:1-544]()
- [test/e2e/fleetautoscaler_test.go:1-1500]()

---

# Page: SDK Server Implementation

# SDK Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/sdk.mk
- cmd/controller/main.go
- cmd/sdk-server/main.go
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



This document provides a detailed technical explanation of the SDK Server (sidecar) implementation in Agones. The SDK Server runs as a sidecar container alongside the game server container in each GameServer Pod, exposing gRPC and HTTP interfaces that allow game servers to interact with the Agones control plane.

For information about the SDK architecture and language-specific SDK clients, see [SDK Architecture](#2.3). For details on GameServer lifecycle management, see [GameServer Lifecycle Management](#6.1).

## Overview

The SDK Server is implemented in Go and serves as the bridge between game server containers and the Kubernetes API. It provides:

- **gRPC and HTTP interfaces** for SDK method calls from game servers
- **Request batching and rate limiting** to prevent API server overload
- **Health check monitoring** via streaming RPC or HTTP endpoints
- **State caching** to minimize Kubernetes API calls
- **Local development mode** for testing without a Kubernetes cluster

The primary implementation is in `SDKServer` [pkg/sdkserver/sdkserver.go:113-148]() which implements the `sdk.SDKServer`, `alpha.SDKServer`, and `beta.SDKServer` interfaces.

**Sources:** [pkg/sdkserver/sdkserver.go:1-63](), [Diagram 5 from context]()

## SDK Server Component Architecture

```mermaid
graph TB
    subgraph "GameServer Pod"
        GameContainer["Game Server Container<br/>(user-provided)"]
        
        subgraph "SDK Server Sidecar"
            GRPC["gRPC Server<br/>:9357<br/>sdk.SDKServer"]
            HTTP["HTTP Gateway<br/>:9358<br/>REST API"]
            HealthHTTP["Health HTTP<br/>:8080<br/>/healthz, /gshealthz"]
            
            SDKServerStruct["SDKServer struct<br/>gameServerName<br/>namespace<br/>gsState<br/>gsLabels<br/>gsAnnotations"]
            
            WorkerQueue["workerqueue.WorkerQueue<br/>syncGameServer()<br/>rate-limited"]
            
            Informer["gameServerLister<br/>gameServerSynced<br/>cache.InformerSynced"]
            
            HealthCheck["Health Monitoring<br/>healthLastUpdated<br/>healthFailureCount<br/>checkHealthUpdateState()"]
        end
    end
    
    subgraph "Kubernetes API"
        GSAPI["GameServer API<br/>agones.dev/v1"]
        Events["Events API"]
    end
    
    GameContainer -->|"gRPC calls"| GRPC
    GameContainer -.->|"REST calls"| HTTP
    GameContainer -.->|"Health probe"| HealthHTTP
    
    GRPC --> SDKServerStruct
    HTTP --> SDKServerStruct
    
    SDKServerStruct --> WorkerQueue
    WorkerQueue -->|"PATCH GameServer"| GSAPI
    
    Informer -->|"Watch GameServer"| GSAPI
    Informer --> SDKServerStruct
    
    HealthCheck -->|"on failure"| WorkerQueue
    SDKServerStruct --> HealthCheck
    
    SDKServerStruct -->|"Record events"| Events
```

**Sources:** [pkg/sdkserver/sdkserver.go:113-148](), [cmd/sdk-server/main.go:49-77]()

## Initialization and Startup

The SDK Server is initialized by the `NewSDKServer` function and started via the `Run` method.

### Initialization Process

The `NewSDKServer` function [pkg/sdkserver/sdkserver.go:152-241]() performs:

1. **Creates a SharedInformerFactory** with a field selector limited to the specific GameServer name [pkg/sdkserver/sdkserver.go:158-163]()
2. **Initializes the SDKServer struct** with:
   - Kubernetes clients (`gameServerGetter`, `gameServerLister`)
   - HTTP health check server on port 8080
   - Synchronization primitives (`gsWaitForSync`, mutexes)
   - State tracking maps (`gsLabels`, `gsAnnotations`, `gsCounterUpdates`, `gsListUpdates`)
3. **Creates a rate-limited worker queue** [pkg/sdkserver/sdkserver.go:231-236]():
   ```go
   s.workerqueue = workerqueue.NewWorkerQueueWithRateLimiter(
       s.syncGameServer,
       s.logger,
       logfields.GameServerKey,
       strings.Join([]string{agones.GroupName, s.namespace, s.gameServerName}, "."),
       workerqueue.ConstantRateLimiter(requestsRateLimit))
   ```
4. **Sets up update handler** for the GameServer informer to send updates to connected watchers [pkg/sdkserver/sdkserver.go:197-202]()

### Startup Sequence

The `Run` method [pkg/sdkserver/sdkserver.go:245-298]() executes:

| Step | Action | Code Reference |
|------|--------|---------------|
| 1 | Start informer factory and wait for cache sync | [pkg/sdkserver/sdkserver.go:246-249]() |
| 2 | Signal that initial sync is complete (`gsWaitForSync.Done()`) | [pkg/sdkserver/sdkserver.go:254]() |
| 3 | Load health configuration from GameServer spec | [pkg/sdkserver/sdkserver.go:261-264]() |
| 4 | Restore Reserved state if applicable | [pkg/sdkserver/sdkserver.go:266-270]() |
| 5 | Populate player tracking state (if feature enabled) | [pkg/sdkserver/sdkserver.go:273-280]() |
| 6 | Start HTTP health check server | [pkg/sdkserver/sdkserver.go:284-294]() |
| 7 | Run worker queue (blocks until context cancelled) | [pkg/sdkserver/sdkserver.go:296]() |

**Sources:** [pkg/sdkserver/sdkserver.go:152-298](), [cmd/sdk-server/main.go:78-215]()

## gRPC and HTTP Interface Servers

The SDK Server exposes two network interfaces that game containers use to call SDK methods.

### gRPC Server Setup

The main entry point creates a gRPC server [cmd/sdk-server/main.go:125-165]():

```mermaid
graph LR
    Main["main()<br/>cmd/sdk-server/main.go"] --> CreateListener["net.Listen<br/>TCP :9357"]
    Main --> CreateServer["grpc.NewServer()"]
    Main --> RegisterSDK["sdk.RegisterSDKServer<br/>alpha.RegisterSDKServer<br/>beta.RegisterSDKServer"]
    RegisterSDK --> Serve["grpcServer.Serve(lis)"]
```

The server registers three service implementations:
- **sdk.SDKServer** - stable SDK methods (Ready, Shutdown, Health, etc.)
- **alpha.SDKServer** - alpha features (player tracking)
- **beta.SDKServer** - beta features (counters and lists)

### HTTP Gateway Setup

The HTTP gateway [cmd/sdk-server/main.go:171-200]() uses grpc-gateway to expose a REST API:

1. Creates a `gwruntime.ServeMux` multiplexer
2. Registers handler functions for each service (`sdk.RegisterSDKHandler`, `sdkalpha.RegisterSDKHandler`, `sdkbeta.RegisterSDKHandler`)
3. Wraps the mux with `wsproxy.WebsocketProxy` for WebSocket support
4. Starts HTTP server on port 9358

The HTTP interface provides the same functionality as gRPC but via REST endpoints, allowing game servers to use simple HTTP calls instead of gRPC.

**Sources:** [cmd/sdk-server/main.go:78-215]()

## Worker Queue and Request Batching

The SDK Server uses a worker queue to batch and rate-limit updates to the Kubernetes API, preventing excessive API calls when game servers make rapid SDK method calls.

### Worker Queue Architecture

```mermaid
graph TB
    Ready["Ready()"] --> EnqueueState["enqueueState()<br/>updateState"]
    SetLabel["SetLabel()"] --> EnqueueLabel["workerqueue.Enqueue()<br/>updateLabel"]
    SetAnnotation["SetAnnotation()"] --> EnqueueAnnotation["workerqueue.Enqueue()<br/>updateAnnotation"]
    UpdateCounter["UpdateCounter()"] --> EnqueueCounter["workerqueue.Enqueue()<br/>updateCounters"]
    
    EnqueueState --> WorkerQueue["workerqueue.WorkerQueue<br/>rate-limited queue"]
    EnqueueLabel --> WorkerQueue
    EnqueueAnnotation --> WorkerQueue
    EnqueueCounter --> WorkerQueue
    
    WorkerQueue --> SyncGameServer["syncGameServer(ctx, key)"]
    
    SyncGameServer --> Switch{"switch Operation(key)"}
    Switch -->|"updateState"| UpdateState["updateState(ctx)"]
    Switch -->|"updateLabel"| UpdateLabels["updateLabels(ctx)"]
    Switch -->|"updateAnnotation"| UpdateAnnotations["updateAnnotations(ctx)"]
    Switch -->|"updateCounters"| UpdateCounter2["updateCounter(ctx)"]
    
    UpdateState --> PatchGS["patchGameServer()<br/>PATCH /apis/agones.dev/v1"]
    UpdateLabels --> PatchGS
    UpdateAnnotations --> PatchGS
    UpdateCounter2 --> PatchGS
```

### Operation Types and Batching

The `syncGameServer` method [pkg/sdkserver/sdkserver.go:337-356]() dispatches to specialized update handlers based on operation type:

| Operation | Cached State | Update Method | Code Reference |
|-----------|--------------|---------------|----------------|
| `updateState` | `gsState`, `gsReserveDuration` | `updateState(ctx)` | [pkg/sdkserver/sdkserver.go:360-443]() |
| `updateLabel` | `gsLabels` map | `updateLabels(ctx)` | [pkg/sdkserver/sdkserver.go:480-500]() |
| `updateAnnotation` | `gsAnnotations` map | `updateAnnotations(ctx)` | [pkg/sdkserver/sdkserver.go:504-524]() |
| `updatePlayerCapacity` | `gsPlayerCapacity` | `updatePlayerCapacity(ctx)` | [pkg/sdkserver/sdkserver.go:1080-1109]() |
| `updateConnectedPlayers` | `gsConnectedPlayers` | `updateConnectedPlayers(ctx)` | [pkg/sdkserver/sdkserver.go:1113-1146]() |
| `updateCounters` | `gsCounterUpdates` map | `updateCounter(ctx)` | [pkg/sdkserver/sdkserver.go:1406-1491]() |
| `updateLists` | `gsListUpdates` map | `updateList(ctx)` | [pkg/sdkserver/sdkserver.go:1499-1547]() |

### Rate Limiting

The worker queue is configured with a constant rate limiter [pkg/sdkserver/sdkserver.go:236](). The rate limit is set via the `REQUESTS_RATE_LIMIT` environment variable, injected by the controller [pkg/gameservers/controller.go:748-750]().

This ensures that even if a game server calls SDK methods hundreds of times per second, the SDK Server will only make API calls at the configured rate.

**Sources:** [pkg/sdkserver/sdkserver.go:334-356](), [pkg/sdkserver/sdkserver.go:231-236](), [pkg/sdkserver/sdkserver.go:528-536]()

## SDK Method Implementations

The SDK Server implements all SDK methods defined in the protobuf definitions. Below are the key stable methods.

### State Transition Methods

**Ready** [pkg/sdkserver/sdkserver.go:540-545]():
- Stops any active reserve timer
- Enqueues state change to `GameServerStateRequestReady`
- Controller will transition GameServer to `Ready` state

**Allocate** [pkg/sdkserver/sdkserver.go:548-552]():
- Stops reserve timer
- Enqueues state change to `GameServerStateAllocated`
- Adds last-allocated timestamp annotation [pkg/sdkserver/sdkserver.go:408-417]()

**Shutdown** [pkg/sdkserver/sdkserver.go:557-563]():
- Stops reserve timer
- Enqueues state change to `GameServerStateShutdown`
- Controller will delete the Pod

**Reserve** [pkg/sdkserver/sdkserver.go:677-694]():
- Accepts a duration parameter
- Enqueues state change to `GameServerStateReserved`
- Sets `gsReserveDuration` which becomes `status.reservedUntil` [pkg/sdkserver/sdkserver.go:399-404]()
- Starts a timer to automatically return to Ready after duration [pkg/sdkserver/sdkserver.go:698-708]()

### Metadata Methods

**SetLabel** [pkg/sdkserver/sdkserver.go:584-616]():
- Validates key and value using Kubernetes validation rules [pkg/sdkserver/sdkserver.go:591-608]()
- Updates `gsLabels` map with `metadataPrefix + key` [pkg/sdkserver/sdkserver.go:610-612]()
- Enqueues `updateLabel` operation

**SetAnnotation** [pkg/sdkserver/sdkserver.go:620-642]():
- Validates key [pkg/sdkserver/sdkserver.go:628-635]()
- Updates `gsAnnotations` map [pkg/sdkserver/sdkserver.go:636-638]()
- Enqueues `updateAnnotation` operation

The metadata prefix `"agones.dev/sdk-"` is defined in [pkg/sdkserver/sdkserver.go:60-61]() and ensures SDK-set labels/annotations don't conflict with system labels.

### Health Monitoring

**Health** [pkg/sdkserver/sdkserver.go:567-580]():
- Receives a stream of Empty messages from the game server
- Each received message updates `healthLastUpdated` [pkg/sdkserver/sdkserver.go:578]()
- Returns on stream close or error

The health check monitoring runs independently [pkg/sdkserver/sdkserver.go:1649-1685]():

```mermaid
graph TB
    Start["ensureHealthChecksRunning()"] --> Check{"health.Disabled?"}
    Check -->|"true"| Return["return (no-op)"]
    Check -->|"false"| Loop["ticker every PeriodSeconds"]
    
    Loop --> CheckHealth["checkHealthUpdateState()"]
    CheckHealth --> Timeout{"time.Since(healthLastUpdated)<br/>> healthTimeout?"}
    
    Timeout -->|"false"| Reset["healthFailureCount = 0"]
    Timeout -->|"true"| Increment["healthFailureCount++"]
    
    Increment --> Threshold{"healthFailureCount >=<br/>FailureThreshold?"}
    Threshold -->|"true"| Unhealthy["enqueueState(Unhealthy)<br/>Record event"]
    Threshold -->|"false"| Loop
    Reset --> Loop
    Unhealthy --> Loop
```

### Query Methods

**GetGameServer** [pkg/sdkserver/sdkserver.go:645-652]():
- Calls `gameServer()` helper to get cached or latest GameServer
- Converts to SDK protobuf representation via `convert()` function

**WatchGameServer** [pkg/sdkserver/sdkserver.go:656-674]():
- Sends initial GameServer state to stream
- Adds stream to `connectedStreams` list [pkg/sdkserver/sdkserver.go:668-670]()
- Blocks until context cancelled
- When GameServer updates, `sendGameServerUpdate()` sends to all connected streams [pkg/sdkserver/sdkserver.go:1700-1733]()

**Sources:** [pkg/sdkserver/sdkserver.go:540-694](), [pkg/sdkserver/sdkserver.go:1649-1733]()

## State Synchronization and Caching

The SDK Server maintains an in-memory cache of the GameServer state and intelligently synchronizes with the Kubernetes API.

### GameServer Retrieval

The `gameServer()` method [pkg/sdkserver/sdkserver.go:446-460]() implements cache-aware retrieval:

```mermaid
graph TB
    GetGS["gameServer()"] --> Wait["gsWaitForSync.Wait()"]
    Wait --> Lister["gameServerLister.Get()"]
    Lister --> Lock["gsUpdateMutex.RLock()"]
    Lock --> Check{"gsCopy != nil &&<br/>gs.Generation < gsCopy.Generation?"}
    Check -->|"true"| ReturnCopy["return gsCopy"]
    Check -->|"false"| ReturnLister["return gs from lister"]
```

This ensures:
- Waits for initial informer sync before returning
- Returns the locally-modified copy if it's newer than the informer cache
- Prevents reading stale data when updates are in-flight

### Patch-Based Updates

The `patchGameServer()` helper [pkg/sdkserver/sdkserver.go:464-476]() creates JSON patches rather than full updates:

1. Calls `gs.Patch(gsCopy)` to compute the minimal patch [pkg/apis/agones/v1/gameserver.go:766-790]()
2. Sends `PATCH` request to Kubernetes API
3. Returns error with `workerqueue.NewTraceError()` for invalid patches [pkg/sdkserver/sdkserver.go:472-473]()

This approach:
- Reduces bandwidth and API load
- Enables optimistic concurrency (last-write-wins)
- Works correctly with other controllers modifying the GameServer

### Update Coalescing

When multiple SDK calls update the same type of metadata, they are coalesced:

**Labels Example** [pkg/sdkserver/sdkserver.go:480-500]():
```
SetLabel("key1", "val1")  →  gsLabels["key1"] = "val1"
SetLabel("key2", "val2")  →  gsLabels["key2"] = "val2"
  ↓
Single workerqueue item: "updateLabel"
  ↓
One PATCH with both labels
```

**Counters Example** [pkg/sdkserver/sdkserver.go:1406-1491]():
Multiple counter operations are merged into a single `counterUpdateRequest` struct [pkg/sdkserver/sdkserver.go:89-98]() with:
- `capacitySet` - most recent capacity change
- `countSet` - most recent count change
- `diff` - sum of all increments/decrements

**Sources:** [pkg/sdkserver/sdkserver.go:446-476](), [pkg/sdkserver/sdkserver.go:480-524](), [pkg/sdkserver/sdkserver.go:1406-1491]()

## Counters and Lists Implementation

The Counters and Lists feature (Beta, `FeatureCountsAndLists`) allows tracking custom metrics on GameServers.

### Counter Operations

The SDK Server maintains a `gsCounterUpdates` map [pkg/sdkserver/sdkserver.go:190]() with entries of type `counterUpdateRequest` [pkg/sdkserver/sdkserver.go:89-98]().

**GetCounter** [pkg/sdkserver/sdkserver.go:1261-1283]():
- Returns cached counter from `gs.Status.Counters`
- Does not perform API call

**UpdateCounter** [pkg/sdkserver/sdkserver.go:1287-1383]():
- Accepts `CounterUpdateRequest` with optional `Count`, `Capacity`, and action fields
- Validates request [pkg/sdkserver/sdkserver.go:1297-1366]()
- Updates local `gsCounterUpdates` map [pkg/sdkserver/sdkserver.go:1368-1381]()
- Enqueues `updateCounters` operation

**updateCounter** sync handler [pkg/sdkserver/sdkserver.go:1406-1491]():
1. Gets fresh GameServer from cache
2. Creates deep copy
3. Applies all pending updates from `gsCounterUpdates` map
4. Patches GameServer
5. Clears `gsCounterUpdates` on success

### List Operations

Lists work similarly with a `gsListUpdates` map [pkg/sdkserver/sdkserver.go:191]() containing `listUpdateRequest` structs [pkg/sdkserver/sdkserver.go:100-107]().

**UpdateList** [pkg/sdkserver/sdkserver.go:1559-1697]():
- Accepts `UpdateListRequest` with optional `AddValues`, `RemoveValues`, and `Capacity`
- Validates list capacity doesn't exceed `ListMaxCapacity` (1000) [pkg/sdkserver/sdkserver.go:1608-1615]()
- Updates local `gsListUpdates` map with additions/removals [pkg/sdkserver/sdkserver.go:1675-1695]()
- Enqueues `updateLists` operation

**updateList** sync handler [pkg/sdkserver/sdkserver.go:1499-1547]():
- Applies capacity changes, removes values, appends new values
- Ensures uniqueness and capacity constraints
- Patches GameServer

**Sources:** [pkg/sdkserver/sdkserver.go:1261-1491](), [pkg/sdkserver/sdkserver.go:1559-1697]()

## Player Tracking Implementation

Player tracking (Alpha, `FeaturePlayerTracking`) allows game servers to report connected players.

### Player Capacity

**GetPlayerCapacity** / **SetPlayerCapacity** [pkg/sdkserver/sdkserver.go:1042-1078](), [pkg/sdkserver/sdkserver.go:1080-1109]():
- Cached in `gsPlayerCapacity` field [pkg/sdkserver/sdkserver.go:143]()
- `SetPlayerCapacity` enqueues `updatePlayerCapacity` operation

### Connected Players

**PlayerConnect** [pkg/sdkserver/sdkserver.go:1150-1185]():
- Validates player ID length (max 1024 bytes) [pkg/sdkserver/sdkserver.go:1159-1165]()
- Checks capacity [pkg/sdkserver/sdkserver.go:1167-1172]()
- Appends to `gsConnectedPlayers` list if not already present [pkg/sdkserver/sdkserver.go:1174-1182]()
- Enqueues `updateConnectedPlayers` operation

**PlayerDisconnect** [pkg/sdkserver/sdkserver.go:1189-1214]():
- Removes player ID from `gsConnectedPlayers` [pkg/sdkserver/sdkserver.go:1203-1211]()
- Enqueues `updateConnectedPlayers` operation

**IsPlayerConnected**, **GetConnectedPlayers**, **GetPlayerCount** [pkg/sdkserver/sdkserver.go:1218-1257]():
- Return data from cached `gsConnectedPlayers` slice

**updateConnectedPlayers** [pkg/sdkserver/sdkserver.go:1113-1146]():
- Patches GameServer with `status.players.ids` updated

**Sources:** [pkg/sdkserver/sdkserver.go:1042-1257](), [pkg/sdkserver/sdkserver.go:273-280]()

## Local Development Mode

For local development without Kubernetes, the SDK Server can run in local mode using `LocalSDKServer` [pkg/sdkserver/localsdk.go:92-106]().

### LocalSDKServer Architecture

```mermaid
graph TB
    NewLocal["NewLocalSDKServer(file, testSdkName)"] --> CheckFile{"file provided?"}
    CheckFile -->|"yes"| ParseFile["parseGameServerFromFile()<br/>YAML unmarshaling"]
    CheckFile -->|"no"| DefaultGS["defaultGs()<br/>hardcoded GameServer"]
    
    ParseFile --> InitStruct["Initialize LocalSDKServer<br/>gs, update channel, logger"]
    DefaultGS --> InitStruct
    
    InitStruct --> Watcher{"file provided?"}
    Watcher -->|"yes"| FileWatch["Start fsnotify.Watcher<br/>watch file changes"]
    Watcher -->|"no"| NoWatch["No file watching"]
    
    FileWatch --> UpdateLoop["On file change:<br/>reload and send to<br/>update channel"]
    
    SDKCall["SDK method call<br/>(Ready, SetLabel, etc.)"] --> UpdateMemory["Update in-memory gs"]
    UpdateMemory --> SendUpdate["Send to update channel"]
    
    SendUpdate --> Watchers["Broadcast to<br/>WatchGameServer streams"]
    UpdateLoop --> Watchers
```

### Key Differences from Kubernetes Mode

| Aspect | Kubernetes Mode | Local Mode |
|--------|----------------|------------|
| State persistence | Kubernetes API (etcd) | In-memory only |
| Health checking | Updates GameServer status | Logs only [pkg/sdkserver/localsdk.go:159-169]() |
| GameServer updates | Patches K8s resource | Updates local struct [pkg/sdkserver/localsdk.go:195-274]() |
| File watching | N/A | Reloads on file change [pkg/sdkserver/localsdk.go:124-145]() |

### File-Based Configuration

The `parseGameServerFromFile()` function [pkg/sdkserver/localsdk.go:282-312]() parses a YAML file:
1. Reads file contents
2. Unmarshals YAML to `agonesv1.GameServer`
3. Converts to SDK protobuf representation

This allows developers to simulate different GameServer configurations without deploying to Kubernetes.

**Sources:** [pkg/sdkserver/localsdk.go:92-312](), [cmd/sdk-server/main.go:192-215]()

## Sidecar Injection and Configuration

The SDK Server sidecar is injected into GameServer Pods by the `gameservers.Controller`.

### Sidecar Container Creation

The `sidecar()` method [pkg/gameservers/controller.go:722-802]() creates the sidecar container specification:

| Configuration | Value | Code Reference |
|---------------|-------|----------------|
| Container name | `"agones-gameserver-sidecar"` | [pkg/gameservers/controller.go:63]() |
| Image | Controller flag `--sidecar-image` | [pkg/gameservers/controller.go:725]() |
| gRPC port | `gs.Spec.SdkServer.GRPCPort` or 9357 | [pkg/gameservers/controller.go:765-767]() |
| HTTP port | `gs.Spec.SdkServer.HTTPPort` or 9358 | [pkg/gameservers/controller.go:769-771]() |
| Log level | `gs.Spec.SdkServer.LogLevel` | [pkg/gameservers/controller.go:744-746]() |
| CPU request | Controller flag `--sidecar-cpu-request` | [pkg/gameservers/controller.go:774-776]() |
| CPU limit | Controller flag `--sidecar-cpu-limit` | [pkg/gameservers/controller.go:783-785]() |
| Memory request | Controller flag `--sidecar-memory-request` | [pkg/gameservers/controller.go:777-779]() |
| Memory limit | Controller flag `--sidecar-memory-limit` | [pkg/gameservers/controller.go:786-788]() |
| RunAsUser | Controller flag `--sidecar-run-as-user` | [pkg/gameservers/controller.go:798]() |

### Environment Variables

The sidecar receives these environment variables [pkg/gameservers/controller.go:726-751]():

```go
Env: []corev1.EnvVar{
    {Name: "GAMESERVER_NAME", Value: gs.ObjectMeta.Name},
    {Name: "POD_NAMESPACE", ValueFrom: &corev1.EnvVarSource{
        FieldRef: &corev1.ObjectFieldSelector{FieldPath: "metadata.namespace"}}},
    {Name: "FEATURE_GATES", Value: runtime.EncodeFeatures()},
    {Name: "LOG_LEVEL", Value: string(gs.Spec.SdkServer.LogLevel)},
    {Name: "REQUESTS_RATE_LIMIT", Value: c.sidecarRequestsRateLimit.String()},
}
```

### SDK Server Environment Variable Propagation

Additionally, the controller adds SDK server configuration to the game container via `addSDKServerEnvVars()` [pkg/gameservers/controller.go:856-891](). This allows game containers to discover the SDK ports:

- `AGONES_SDK_GRPC_PORT` - gRPC server port
- `AGONES_SDK_HTTP_PORT` - HTTP server port

**Sources:** [pkg/gameservers/controller.go:722-802](), [pkg/gameservers/controller.go:856-891](), [cmd/controller/main.go:59-89]()

## Request Flow Diagrams

### Complete Request Flow: Ready()

```mermaid
sequenceDiagram
    participant Game as Game Container
    participant GRPC as gRPC Server<br/>:9357
    participant SDK as SDKServer.Ready()
    participant WQ as WorkerQueue
    participant Sync as syncGameServer()
    participant Update as updateState()
    participant K8s as Kubernetes API

    Game->>GRPC: Ready() RPC
    GRPC->>SDK: Ready(ctx, Empty)
    SDK->>SDK: stopReserveTimer()
    SDK->>SDK: enqueueState(RequestReady)
    SDK->>SDK: gsState = RequestReady
    SDK->>WQ: Enqueue("updateState")
    SDK-->>GRPC: Empty response
    GRPC-->>Game: Success
    
    Note over WQ: Rate limited processing
    WQ->>Sync: syncGameServer(ctx, "updateState")
    Sync->>Update: updateState(ctx)
    Update->>Update: Get gsState from cache
    Update->>Update: gameServer() - get latest
    Update->>Update: gsCopy.Status.State = RequestReady
    Update->>K8s: PATCH /apis/agones.dev/v1/.../gameservers/{name}
    K8s-->>Update: Updated GameServer
    Update->>Update: Record event
```

### Health Check Flow

```mermaid
sequenceDiagram
    participant Game as Game Container
    participant GRPC as gRPC Server
    participant Health as Health(stream)
    participant SDK as SDKServer
    participant Check as checkHealthUpdateState()
    participant WQ as WorkerQueue

    Game->>GRPC: Health stream RPC
    GRPC->>Health: Open stream
    
    loop Every few seconds
        Game->>Health: Send Empty{}
        Health->>SDK: touchHealthLastUpdated()
        SDK->>SDK: healthLastUpdated = now
    end
    
    loop Every PeriodSeconds
        Check->>Check: time.Since(healthLastUpdated)
        alt Timeout exceeded
            Check->>Check: healthFailureCount++
            alt healthFailureCount >= FailureThreshold
                Check->>SDK: enqueueState(Unhealthy)
                SDK->>WQ: Enqueue("updateState")
                Check->>Check: Record warning event
            end
        else No timeout
            Check->>Check: healthFailureCount = 0
        end
    end
```

**Sources:** [pkg/sdkserver/sdkserver.go:540-545](), [pkg/sdkserver/sdkserver.go:567-580](), [pkg/sdkserver/sdkserver.go:1649-1685]()

## Configuration Reference

### Command-Line Flags

The SDK Server binary accepts these flags [cmd/sdk-server/main.go:54-77]():

| Flag | Default | Description |
|------|---------|-------------|
| `--gameserver-name` | (required) | Name of GameServer to manage |
| `--pod-namespace` | (required) | Kubernetes namespace |
| `--grpc-port` | 9357 | gRPC server port |
| `--http-port` | 9358 | HTTP gateway port |
| `--health-port` | 8080 | Health check HTTP port |
| `--log-level` | "Info" | Log level (Info/Debug/Error/Trace) |
| `--request-rate-limit` | 0 | Rate limit for API requests (0 = no limit) |
| `--local` | false | Run in local mode (no Kubernetes) |
| `--file` | "" | GameServer YAML file for local mode |
| `--test` | "" | Run conformance test suite |

### GameServer SDK Server Spec

The `SdkServer` spec [pkg/apis/agones/v1/gameserver.go:167-176]() allows per-GameServer customization:

```go
type SdkServer struct {
    LogLevel SdkServerLogLevel `json:"logLevel,omitempty"`
    GRPCPort int32             `json:"grpcPort,omitempty"`
    HTTPPort int32             `json:"httpPort,omitempty"`
}
```

Defaults are applied in `ApplyDefaults()` [pkg/apis/agones/v1/gameserver.go:645-653]():
- LogLevel: `SdkServerLogLevelInfo`
- GRPCPort: 9357
- HTTPPort: 9358

**Sources:** [cmd/sdk-server/main.go:54-77](), [pkg/apis/agones/v1/gameserver.go:167-176](), [pkg/apis/agones/v1/gameserver.go:645-653]()

## Testing

### SDK Conformance Tests

The SDK Server includes a conformance test mode [cmd/sdk-server/main.go:203-211]() that validates SDK implementations. Test types include:

**Default tests** [build/includes/sdk.mk:37]():
- `ready`, `allocate`, `setlabel`, `setannotation`, `gameserver`, `health`, `shutdown`, `watch`, `reserve`

**Alpha tests** [build/includes/sdk.mk:38]():
- `getplayercapacity`, `setplayercapacity`, `playerconnect`, `playerdisconnect`, `getplayercount`, `isplayerconnected`, `getconnectedplayers`

**Counts and Lists tests** [build/includes/sdk.mk:40]():
- `getcounter`, `updatecounter`, `setcountcounter`, `setcapacitycounter`, `getlist`, `updatelist`, `addlistvalue`, `removelistvalue`

### Unit Tests

Key test files:
- [pkg/sdkserver/sdkserver_test.go:1-2929]() - SDK Server behavior tests
- [pkg/sdkserver/localsdk_test.go:1-946]() - Local mode tests
- [test/e2e/gameserver_test.go:1-2462]() - End-to-end GameServer tests including SDK calls

**Sources:** [cmd/sdk-server/main.go:203-211](), [build/includes/sdk.mk:37-40](), [test/sdk/go/sdk-client-test.go:1-246]()

---

# Page: SDK Development

# SDK Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/sdk.mk
- cmd/sdk-server/main.go
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



This page provides guidance for developers working on Agones SDKs across different programming languages. It covers SDK versioning, the build system, protobuf code generation, local development, and conformance testing. 

For information about the runtime SDK architecture and how the SDK sidecar integrates with GameServers in production, see [SDK Architecture](#2.3).

---

## SDK Version Synchronization

All Agones SDKs maintain synchronized version numbers across all language implementations. The authoritative version is defined in the root Makefile and propagated to all SDK packages during the build process.

### Version Definition Flow

```mermaid
graph TB
    BaseVersion["build/Makefile<br/>base_version = 1.57.0"]
    
    subgraph "SDK Packages"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version: 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
        Go["pkg/sdk (Go module)<br/>Versioned via Git tags"]
    end
    
    subgraph "Build Artifacts"
        NPM["npm: @google-cloud/agones-sdk"]
        NuGet["NuGet: AgonesSDK"]
        CratesIO["crates.io: agones"]
        UnityPkg["Unity Package Manager"]
        GoMod["Go Modules"]
    end
    
    BaseVersion -->|"VERSION variable"| NodeJS
    BaseVersion -->|"VERSION variable"| CSharp
    BaseVersion -->|"VERSION variable"| Rust
    BaseVersion -->|"VERSION variable"| Unity
    BaseVersion -->|"Git tag"| Go
    
    NodeJS -->|publish| NPM
    CSharp -->|publish| NuGet
    Rust -->|publish| CratesIO
    Unity -->|publish| UnityPkg
    Go -->|tag| GoMod
```

**Sources:** [build/Makefile:27](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3]()

### Version Variables

| Variable | Definition | Usage |
|----------|------------|-------|
| `base_version` | Next release version (e.g., `1.57.0`) | Defined in [build/Makefile:27]() |
| `VERSION` | Full version with dev suffix | `$(base_version)-dev-$(git hash)` for development builds |
| `RELEASE_VERSION` | Clean version for releases | `$(base_version)` without dev suffix |

The version flows from `build/Makefile` to all SDK packages through environment variables during the build process. Release scripts update all package manifests simultaneously to maintain synchronization.

**Sources:** [build/Makefile:27-35]()

---

## SDK Languages and Structure

Agones provides SDKs in multiple languages, each with language-specific build tooling and package distribution.

| Language | SDK Path | Package Name | Registry |
|----------|----------|--------------|----------|
| **Go** | `sdks/go/` | `agones.dev/agones/pkg/sdk` | Go Modules |
| **Node.js** | `sdks/nodejs/` | `@google-cloud/agones-sdk` | npm |
| **C#** | `sdks/csharp/` | `AgonesSDK` | NuGet |
| **Rust** | `sdks/rust/` | `agones` | crates.io |
| **C++** | `sdks/cpp/` | (header-only) | In-tree |
| **Unity** | `sdks/unity/` | `com.googleforgames.agones` | Unity Package Manager |
| **REST API** | `sdks/restapi/` | (OpenAPI spec) | In-tree |

### Common SDK Interface

All SDKs implement the same gRPC-based interface defined in protobuf files:

- **Stable API**: `proto/sdk/sdk.proto` - Ready, Health, Shutdown, SetLabel, SetAnnotation, etc.
- **Alpha API**: `proto/sdk/alpha/alpha.proto` - Player tracking APIs
- **Beta API**: `proto/sdk/beta/beta.proto` - Counters and Lists APIs

**Sources:** [build/includes/sdk.mk:69-87](), [sdks/nodejs/package.json](), [sdks/csharp/sdk/csharp-sdk.csproj](), [sdks/rust/Cargo.toml]()

---

## SDK Build System

The SDK build system uses Docker-based build images to ensure consistent builds across languages. Each SDK has a dedicated build image with language-specific tooling.

### Build Image Hierarchy

```mermaid
graph TB
    GRPCRelease["gRPC Release<br/>v1.76.0"]
    
    BaseImage["agones-build-sdk-base<br/>build-sdk-images/tool/base/Dockerfile<br/>Contains: grpc, protoc, protobuf"]
    
    subgraph "Language Build Images"
        GoImage["agones-build-sdk-go<br/>build-sdk-images/go/Dockerfile"]
        NodeImage["agones-build-sdk-node<br/>build-sdk-images/node/Dockerfile"]
        CSharpImage["agones-build-sdk-csharp<br/>build-sdk-images/csharp/Dockerfile"]
        RustImage["agones-build-sdk-rust<br/>build-sdk-images/rust/Dockerfile"]
        CppImage["agones-build-sdk-cpp<br/>build-sdk-images/cpp/Dockerfile"]
    end
    
    subgraph "Build Commands"
        Gen["gen.sh<br/>Generate gRPC code from proto"]
        Build["build.sh<br/>Build SDK artifacts"]
        Test["test.sh<br/>Run unit tests"]
        SDKTest["sdktest.sh<br/>Run conformance tests"]
    end
    
    GRPCRelease -->|"GRPC_RELEASE_TAG"| BaseImage
    BaseImage -->|"BASE_IMAGE arg"| GoImage
    BaseImage -->|"BASE_IMAGE arg"| NodeImage
    BaseImage -->|"BASE_IMAGE arg"| CSharpImage
    BaseImage -->|"BASE_IMAGE arg"| RustImage
    BaseImage -->|"BASE_IMAGE arg"| CppImage
    
    GoImage -.-> Gen
    GoImage -.-> Build
    GoImage -.-> Test
    GoImage -.-> SDKTest
```

**Sources:** [build/includes/sdk.mk:23-26](), [build/includes/sdk.mk:102-109]()

### Build Image Versioning

Build images are versioned based on the SHA hash of their Dockerfile contents plus the gRPC release tag. This ensures builds are reproducible and cacheable:

```makefile
build_sdk_base_version = $(call sha,$(build_path)/build-sdk-images/tool/base/Dockerfile)_$(grpc_release_tag)
build_sdk_base_tag = agones-build-sdk-base:$(build_sdk_base_version)
build_sdk_version = $(call sha_dir,$(build_path)/build-sdk-images/$(SDK_FOLDER)/*)
SDK_IMAGE_TAG = agones-build-sdk-$(SDK_FOLDER):$(build_sdk_version)
```

**Sources:** [build/includes/sdk.mk:23-36]()

### Make Targets for SDK Development

| Target | Description | Example |
|--------|-------------|---------|
| `gen-all-sdk-grpc` | Generate gRPC code for all SDKs | `make gen-all-sdk-grpc` |
| `gen-sdk-grpc` | Generate gRPC code for one SDK | `make gen-sdk-grpc SDK_FOLDER=node` |
| `build-sdks` | Build all SDK packages | `make build-sdks` |
| `build-sdk` | Build one SDK package | `make build-sdk SDK_FOLDER=rust` |
| `test-sdks` | Run unit tests for all SDKs | `make test-sdks` |
| `test-sdk` | Run unit tests for one SDK | `make test-sdk SDK_FOLDER=csharp` |
| `run-sdk-conformance-test` | Run conformance tests | `make run-sdk-conformance-test SDK_FOLDER=go` |

**Sources:** [build/includes/sdk.mk:42-87]()

---

## Protobuf Code Generation

SDKs communicate with the SDK Server sidecar via gRPC. The protocol definitions are in protobuf files, and language-specific code is generated using `protoc` and gRPC plugins.

### Proto File Structure

```
proto/
├── sdk/
│   ├── sdk.proto           # Stable SDK API
│   ├── alpha/
│   │   └── alpha.proto     # Alpha features (PlayerTracking)
│   └── beta/
│       └── beta.proto      # Beta features (Counters, Lists)
└── googleapis/             # Google API common protos
```

### Code Generation Process

```mermaid
graph LR
    subgraph "Proto Files"
        SDK["proto/sdk/sdk.proto"]
        Alpha["proto/sdk/alpha/alpha.proto"]
        Beta["proto/sdk/beta/beta.proto"]
    end
    
    subgraph "Build Image"
        Protoc["protoc compiler"]
        GRPCPlugin["gRPC plugin<br/>(language-specific)"]
    end
    
    subgraph "Generated Code"
        GoGen["sdks/go/pkg/sdk/sdk.pb.go<br/>sdks/go/pkg/sdk/sdk_grpc.pb.go"]
        NodeGen["sdks/nodejs/lib/sdk_pb.js<br/>sdks/nodejs/lib/sdk_grpc_pb.js"]
        CSharpGen["sdks/csharp/sdk/generated/"]
        RustGen["sdks/rust/src/grpc/"]
    end
    
    SDK --> Protoc
    Alpha --> Protoc
    Beta --> Protoc
    
    Protoc --> GRPCPlugin
    
    GRPCPlugin -->|"--go_out<br/>--go-grpc_out"| GoGen
    GRPCPlugin -->|"--js_out<br/>--grpc_out"| NodeGen
    GRPCPlugin -->|"Grpc.Tools"| CSharpGen
    GRPCPlugin -->|"tonic-build"| RustGen
```

**Sources:** [build/includes/sdk.mk:61-66](), [sdks/csharp/sdk/csharp-sdk.csproj:34](), [sdks/rust/Cargo.toml:42-45]()

### Language-Specific Code Generation

Each SDK has a `gen.sh` script in its build image directory that invokes protoc with language-specific plugins:

**Node.js Example:**
```bash
# build-sdk-images/node/gen.sh
protoc --plugin=protoc-gen-grpc=$(which grpc_tools_node_protoc_plugin) \
  --js_out=import_style=commonjs:./sdks/nodejs/lib \
  --grpc_out=grpc_js:./sdks/nodejs/lib \
  -I ./proto -I ./proto/googleapis \
  proto/sdk/sdk.proto proto/sdk/alpha/alpha.proto proto/sdk/beta/beta.proto
```

**C# Example:**
The C# SDK uses the `Grpc.Tools` NuGet package which automatically generates code during build:
```xml
<Protobuf Include="../proto/sdk/sdk.proto;../proto/sdk/alpha/alpha.proto;../proto/sdk/beta/beta.proto" 
          AdditionalImportDirs="../proto/googleapis" 
          GrpcServices="Client" />
```

**Rust Example:**
Rust uses `tonic-build` in a `build.rs` file to generate code at compile time.

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:34](), [sdks/rust/Cargo.toml:42-45]()

---

## Local SDK Server for Development

The Local SDK Server (`LocalSDKServer`) enables SDK development and testing without requiring a Kubernetes cluster. It simulates the production SDK Server sidecar but runs as a standalone process.

### Local vs Production SDK Server

```mermaid
graph TB
    subgraph "Production Environment"
        GamePod["GameServer Pod"]
        GameContainer["Game Container<br/>(uses SDK client)"]
        SDKSidecar["SDK Server Sidecar<br/>pkg/sdkserver/sdkserver.go<br/>SDKServer"]
        K8sAPI["Kubernetes API<br/>GameServer CRD"]
        
        GameContainer -->|"gRPC: 9357<br/>HTTP: 9358"| SDKSidecar
        SDKSidecar -->|"PATCH GameServer"| K8sAPI
    end
    
    subgraph "Local Development"
        LocalGame["Game Process<br/>(uses SDK client)"]
        LocalSDK["Local SDK Server<br/>pkg/sdkserver/localsdk.go<br/>LocalSDKServer"]
        GSFile["gameserver.yaml<br/>(optional file)"]
        
        LocalGame -->|"gRPC: 9357<br/>HTTP: 9358"| LocalSDK
        GSFile -.->|"fsnotify watches"| LocalSDK
    end
    
    style SDKSidecar fill:#e8f5e9
    style LocalSDK fill:#fff4e1
```

**Sources:** [pkg/sdkserver/localsdk.go:42-46](), [cmd/sdk-server/main.go:108-119]()

### LocalSDKServer Features

The `LocalSDKServer` provides a simulated environment for SDK testing:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **In-Memory GameServer** | `defaultGs()` returns mock GameServer | No K8s required |
| **File Watching** | `fsnotify.Watcher` monitors `gameserver.yaml` | Dynamic updates during development |
| **Test Mode** | `SetTestMode(true)` enables request recording | Verify SDK call sequences |
| **Conformance Testing** | Validates SDK behavior against spec | Ensure SDK correctness |

**Sources:** [pkg/sdkserver/localsdk.go:48-85](), [pkg/sdkserver/localsdk.go:123-154]()

### Starting the Local SDK Server

The SDK Server binary supports a `--local` flag to run in local mode:

```bash
# Start local SDK server
./bin/sdk-server.linux.amd64 --local

# With custom GameServer file
./bin/sdk-server.linux.amd64 --local --file=./gameserver.yaml

# For conformance testing
./bin/sdk-server.linux.amd64 --test=ready,health,shutdown
```

**Sources:** [cmd/sdk-server/main.go:50-70](), [cmd/sdk-server/main.go:108-119]()

### Local SDK Server Request Flow

```mermaid
sequenceDiagram
    participant SDK as SDK Client
    participant Local as LocalSDKServer
    participant FS as gameserver.yaml
    
    SDK->>Local: Ready()
    Local->>Local: recordRequest("ready")
    Local->>Local: gs.Status.State = "Ready"
    Local-->>SDK: Empty{}
    
    SDK->>Local: SetLabel(key, value)
    Local->>Local: gs.ObjectMeta.Labels[key] = value
    Local->>Local: Send update notification
    Local-->>SDK: Empty{}
    
    FS->>Local: File changed (fsnotify)
    Local->>Local: Reload GameServer from file
    Local->>Local: Notify WatchGameServer observers
    
    SDK->>Local: WatchGameServer()
    Local-->>SDK: Stream GameServer updates
```

**Sources:** [pkg/sdkserver/localsdk.go:247-258](), [pkg/sdkserver/localsdk.go:123-154]()

---

## SDK Conformance Testing

SDK conformance tests verify that each SDK implementation correctly implements the Agones SDK protocol. Tests run against a local SDK Server sidecar to ensure SDK behavior matches the specification.

### Conformance Test Categories

```mermaid
graph TB
    subgraph "Stable API Tests"
        Ready["ready<br/>SDK.Ready()"]
        Allocate["allocate<br/>SDK.Allocate()"]
        Health["health<br/>SDK.Health()"]
        Shutdown["shutdown<br/>SDK.Shutdown()"]
        SetLabel["setlabel<br/>SDK.SetLabel()"]
        SetAnnotation["setannotation<br/>SDK.SetAnnotation()"]
        GameServer["gameserver<br/>SDK.GameServer()"]
        Watch["watch<br/>SDK.WatchGameServer()"]
        Reserve["reserve<br/>SDK.Reserve()"]
    end
    
    subgraph "Alpha API Tests"
        GetPlayerCap["getplayercapacity"]
        SetPlayerCap["setplayercapacity"]
        PlayerConnect["playerconnect"]
        PlayerDisconnect["playerdisconnect"]
        GetPlayerCount["getplayercount"]
        IsPlayerConnected["isplayerconnected"]
        GetConnectedPlayers["getconnectedplayers"]
    end
    
    subgraph "Beta API Tests (Counters & Lists)"
        GetCounter["getcounter"]
        UpdateCounter["updatecounter"]
        SetCountCounter["setcountcounter"]
        SetCapacityCounter["setcapacitycounter"]
        GetList["getlist"]
        UpdateList["updatelist"]
        AddListValue["addlistvalue"]
        RemoveListValue["removelistvalue"]
    end
```

**Sources:** [build/includes/sdk.mk:37-40]()

### Conformance Test Constants

```makefile
DEFAULT_CONFORMANCE_TESTS = ready,allocate,setlabel,setannotation,gameserver,health,shutdown,watch,reserve

ALPHA_CONFORMANCE_TESTS = getplayercapacity,setplayercapacity,playerconnect,playerdisconnect,getplayercount,isplayerconnected,getconnectedplayers

COUNTS_AND_LISTS_TESTS = getcounter,updatecounter,setcountcounter,setcapacitycounter,getlist,updatelist,addlistvalue,removelistvalue
```

**Sources:** [build/includes/sdk.mk:37-40]()

### Conformance Test Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        MakeTarget["make run-sdk-conformance-test<br/>SDK_FOLDER=go"]
        BuildTest["Build SDK test binary<br/>COMMAND=build-sdk-test"]
        StartSidecar["Start SDK Server Sidecar<br/>docker run agones-sdk:VERSION<br/>Ports 9357 (gRPC), 9358 (HTTP)"]
        RunTest["Run SDK Test Client<br/>COMMAND=sdktest<br/>TESTS=ready,health,shutdown"]
    end
    
    subgraph "SDK Test Client"
        TestClient["test/sdk/{language}/<br/>SDK client test binary"]
        TestSequence["Execute test sequence:<br/>1. WatchGameServer<br/>2. Ready<br/>3. SetLabel<br/>4. Allocate<br/>etc."]
    end
    
    subgraph "SDK Server Sidecar"
        Sidecar["agones-sdk container"]
        ConformanceMode["TEST env var<br/>specifies tests to run"]
        Validation["Validates SDK behavior"]
    end
    
    MakeTarget --> BuildTest
    BuildTest --> StartSidecar
    BuildTest --> RunTest
    
    RunTest -->|"AGONES_SDK_GRPC_PORT=9357<br/>AGONES_SDK_HTTP_PORT=9358"| TestClient
    StartSidecar --> Sidecar
    
    TestClient -->|"gRPC/HTTP"| Sidecar
    Sidecar --> ConformanceMode
    ConformanceMode --> Validation
```

**Sources:** [build/includes/sdk.mk:129-163](), [test/sdk/go/sdk-client-test.go]()

### Running Conformance Tests

Per-SDK conformance test targets:

```bash
# Go SDK (includes Beta features)
make run-sdk-conformance-test-go

# Node.js SDK (includes Beta features)
make run-sdk-conformance-test-node

# Rust SDK (includes Beta features)
make run-sdk-conformance-test-rust

# C++ SDK
make run-sdk-conformance-test-cpp

# REST API
make run-sdk-conformance-test-rest

# C# SDK
make run-sdk-conformance-test-csharp
```

**Sources:** [build/includes/sdk.mk:173-202]()

### Test Client Example (Go)

The Go SDK conformance test demonstrates the expected test sequence:

```go
// test/sdk/go/sdk-client-test.go

sdk, err := goSdk.NewSDK()

// Watch for GameServer updates
sdk.WatchGameServer(func(gs *pkgSdk.GameServer) {
    log.Println("Received GameServer update")
})

// Ready
sdk.Ready()

// Reserve
sdk.Reserve(5 * time.Second)

// Allocate
sdk.Allocate()

// Health
sdk.Health()

// GetGameServer
gs, _ := sdk.GameServer()

// SetLabel with GameServer metadata
sdk.SetLabel("creationTimestamp", strconv.FormatInt(gs.ObjectMeta.CreationTimestamp, 10))

// SetAnnotation
sdk.SetAnnotation("UID", uid)

// Alpha: Player tracking (if enabled)
sdk.Alpha().SetPlayerCapacity(10)
sdk.Alpha().PlayerConnect("player1")

// Beta: Counters and Lists (if enabled)
sdk.Beta().UpdateCounter("rooms", &beta.CounterUpdateRequest{CountDiff: 1})
sdk.Beta().AppendListValue("players", "player1")
```

**Sources:** [test/sdk/go/sdk-client-test.go:34-174]()

---

## SDK Implementation Checklist

When implementing or updating an SDK, ensure the following are complete:

### Required Files and Structure

- [ ] **Package Manifest**: Version synchronized with [build/Makefile:27]()
  - Node.js: `package.json` with `version` field
  - C#: `.csproj` with `<Version>` element
  - Rust: `Cargo.toml` with `version` field
  - Unity: `package.json` with `version` field

- [ ] **Build Scripts** in `build-sdk-images/{language}/`:
  - [ ] `gen.sh` - Generates gRPC code from proto files
  - [ ] `build.sh` - Builds SDK package
  - [ ] `test.sh` - Runs unit tests
  - [ ] `sdktest.sh` - Runs conformance tests

- [ ] **Dockerfile** in `build-sdk-images/{language}/Dockerfile`
  - Must inherit from `agones-build-sdk-base`
  - Install language-specific tools and dependencies

### SDK API Implementation

- [ ] **Stable API** (`sdk.proto`):
  - [ ] `Ready()`
  - [ ] `Health()`
  - [ ] `Shutdown()`
  - [ ] `Allocate()`
  - [ ] `Reserve(duration)`
  - [ ] `SetLabel(key, value)`
  - [ ] `SetAnnotation(key, value)`
  - [ ] `GameServer()` - Get current GameServer
  - [ ] `WatchGameServer(callback)` - Stream updates

- [ ] **Alpha API** (`alpha.proto`) - if `FeaturePlayerTracking` enabled:
  - [ ] `GetPlayerCapacity()`
  - [ ] `SetPlayerCapacity(count)`
  - [ ] `PlayerConnect(playerID)`
  - [ ] `PlayerDisconnect(playerID)`
  - [ ] `IsPlayerConnected(playerID)`
  - [ ] `GetConnectedPlayers()`
  - [ ] `GetPlayerCount()`

- [ ] **Beta API** (`beta.proto`) - if `FeatureCountsAndLists` enabled:
  - [ ] `GetCounter(key)`
  - [ ] `UpdateCounter(key, request)`
  - [ ] `GetList(key)`
  - [ ] `UpdateList(key, request)`
  - [ ] Additional Counter/List operations

### Testing

- [ ] **Unit Tests**: Cover SDK client logic
- [ ] **Conformance Tests**: Pass all applicable conformance tests
  - Default tests for stable API
  - Alpha tests if feature enabled
  - Beta tests if feature enabled
- [ ] **Integration Tests**: Test against local SDK server

### Documentation

- [ ] **README**: Installation and usage instructions
- [ ] **API Reference**: Document all public methods
- [ ] **Examples**: Working example in `examples/{language}-simple/`

**Sources:** [build/includes/sdk.mk:42-87](), [build/includes/sdk.mk:173-202]()

---

## Development Workflow

### Common Development Tasks

**Generate gRPC code after proto changes:**
```bash
make gen-sdk-grpc SDK_FOLDER=node
```

**Build SDK package:**
```bash
make build-sdk SDK_FOLDER=rust
```

**Run unit tests:**
```bash
make test-sdk SDK_FOLDER=csharp
```

**Run conformance tests:**
```bash
make run-sdk-conformance-test SDK_FOLDER=go
```

**Test with local SDK server:**
```bash
# Terminal 1: Start local SDK server
make run-sdk-conformance-local TESTS=ready,health,shutdown

# Terminal 2: Run your SDK client
./my-game-server
```

**Sources:** [build/includes/sdk.mk:42-87](), [build/includes/sdk.mk:129-153]()

### Feature Gate Support

SDKs must respect feature gates to enable alpha/beta features. Feature gates are passed via the `FEATURE_GATES` environment variable:

```bash
# Test with alpha features enabled
make run-sdk-conformance-test SDK_FOLDER=go \
  FEATURE_GATES="PlayerTracking=true"

# Test with beta features enabled
make run-sdk-conformance-test SDK_FOLDER=node \
  TESTS=ready,health,getcounter,updatecounter \
  FEATURE_GATES="CountsAndLists=true"
```

The SDK Server sidecar checks feature gates at runtime and returns errors for disabled features.

**Sources:** [build/Makefile:71-76](), [pkg/sdkserver/sdkserver.go:187-191]()

---

# Page: SDK Versioning and Synchronization

# SDK Versioning and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md

</details>



## Purpose and Scope

This document explains how Agones maintains version consistency across multiple SDK implementations (Node.js, C#, Rust, Unity, Go) and infrastructure components. It covers the versioning scheme, synchronization mechanisms, and the automated processes that update version strings throughout the codebase during release workflows.

For information about the overall release process, see the release issue templates in [docs/governance/templates/release_issue.md:1-93]() and [docs/governance/templates/patch_release_issue.md:1-93](). For SDK build and generation details, see page [#7.2](#7.2).

## Version Numbering Scheme

Agones uses semantic versioning (MAJOR.MINOR.PATCH) with a development suffix. All components share a single unified version number.

| Version Format | Example | Description |
|---|---|---|
| `X.Y.Z-dev` | `1.57.0-dev` | Development version between releases |
| `X.Y.Z` | `1.57.0` | Release version |

The `-dev` suffix is present on the `main` branch and removed during release preparation. After a release, the version is incremented and the `-dev` suffix is restored.

**Sources:** [build/Makefile:26-27](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16]()

## Version Sources of Truth

```mermaid
graph TB
    BaseMakefile["build/Makefile<br/>base_version = 1.57.0"]
    
    subgraph "SDK Package Manifests"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharpProj["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        CSharpNuspec["sdks/csharp/sdk/AgonesSDK.nuspec<br/>version: 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Helm and Install Artifacts"
        HelmChart["install/helm/agones/Chart.yaml<br/>version: 1.57.0-dev"]
        HelmValues["install/helm/agones/values.yaml<br/>tag: 1.57.0-dev"]
        InstallYAML["install/yaml/install.yaml<br/>chart: agones-1.57.0-dev"]
    end
    
    UpdateScript["build/scripts/sdk-update-version/main.go<br/>updateFile()"]
    
    BaseMakefile -.->|"defines base_version"| UpdateScript
    UpdateScript -->|"updates all files"| NodeJS
    UpdateScript -->|"updates all files"| CSharpProj
    UpdateScript -->|"updates all files"| CSharpNuspec
    UpdateScript -->|"updates all files"| Unity
    UpdateScript -->|"updates all files"| Rust
    UpdateScript -->|"updates all files"| HelmChart
    UpdateScript -->|"updates all files"| HelmValues
    UpdateScript -->|"updates all files"| InstallYAML
```

**Diagram: Version Distribution Architecture**

The `base_version` in `build/Makefile` serves as the source of truth for the next release version. The `sdk-update-version` script propagates version changes to all SDK packages and installation artifacts.

**Sources:** [build/Makefile:26-27](), [build/scripts/sdk-update-version/main.go:48-59](), [build/includes/website.mk:122-125]()

## Version Synchronization Mechanism

The version synchronization is handled by the `sdk-update-version` Go program, which performs pattern-based replacements across multiple file types.

### Files Updated by Synchronization

| File Path | Version Location | Format |
|---|---|---|
| `build/Makefile` | `base_version` variable | `1.57.0` (no `-dev`) |
| `install/helm/agones/Chart.yaml` | `version` field | `1.57.0-dev` |
| `install/yaml/install.yaml` | Multiple chart references | `agones-1.57.0-dev` |
| `install/helm/agones/values.yaml` | `agones.image.tag` | `1.57.0-dev` |
| `sdks/nodejs/package.json` | `version` field | `"1.57.0-dev"` |
| `sdks/nodejs/package-lock.json` | `version` field | `"1.57.0-dev"` |
| `sdks/unity/package.json` | `version` field | `"1.57.0-dev"` |
| `sdks/csharp/sdk/AgonesSDK.nuspec` | `<version>` element | `1.57.0-dev` |
| `sdks/csharp/sdk/csharp-sdk.csproj` | `<Version>` element | `1.57.0-dev` |
| `sdks/rust/Cargo.toml` | `version` field | `"1.57.0-dev"` |

**Sources:** [build/scripts/sdk-update-version/main.go:48-71]()

### Update Script Implementation

The `sdk-update-version` program operates in three modes based on the `release-stage` flag:

```mermaid
graph LR
    Input["sdk-update-version<br/>-release-stage=X<br/>-version=1.57.0"]
    
    Before["before mode<br/>Remove -dev suffix"]
    After["after mode<br/>Increment minor version<br/>Add -dev suffix"]
    Patch["patch mode<br/>Increment patch version"]
    
    Input --> Before
    Input --> After
    Input --> Patch
    
    Before -->|"1.57.0-dev → 1.57.0"| JsonFiles["JSON files:<br/>Regex: \"(\\d+\\.\\d+\\.\\d+)-dev\"<br/>Replace: \"$1\""]
    Before -->|"1.57.0-dev → 1.57.0"| OtherFiles["Other files:<br/>Regex: (\\d+\\.\\d+\\.\\d+)-dev<br/>Replace: $1"]
    
    After -->|"1.57.0 → 1.58.0-dev"| JsonAfter["JSON: \"1.57.0\" → \"1.58.0-dev\""]
    After -->|"1.57.0 → 1.58.0"| MakefileAfter["Makefile: 1.57.0 → 1.58.0"]
    After -->|"1.57.0 → 1.58.0-dev"| OtherAfter["Others: 1.57.0 → 1.58.0-dev"]
    
    Patch -->|"1.57.0 → 1.57.1"| AllPatch["All files: 1.57.0 → 1.57.1"]
```

**Diagram: sdk-update-version Mode Operations**

**Version Increment Logic:**

The script implements two increment functions:

1. **`incrementVersionAfterRelease()`**: Increments the minor version (middle segment)
   - Input: `1.57.0` → Output: `1.58.0`
   - [build/scripts/sdk-update-version/main.go:128-140]()

2. **`incrementPatchVersion()`**: Increments the patch version (last segment)
   - Input: `1.57.0` → Output: `1.57.1`
   - [build/scripts/sdk-update-version/main.go:142-154]()

**Sources:** [build/scripts/sdk-update-version/main.go:74-126](), [build/scripts/sdk-update-version/main.go:128-154]()

## Release Stage Transitions

```mermaid
stateDiagram-v2
    [*] --> Development
    Development: Version: 1.57.0-dev<br/>Branch: main
    
    Development --> ReleasePrep: make sdk-update-version<br/>release_stage=before
    
    ReleasePrep: Version: 1.57.0<br/>Branch: release-1.57.0
    
    ReleasePrep --> Released: Publish SDKs<br/>Push images<br/>Tag release
    
    Released: Version: 1.57.0<br/>Tag: v1.57.0
    
    Released --> NextDev: make sdk-update-version<br/>release_stage=after<br/>version=1.57.0
    
    NextDev: Version: 1.58.0-dev<br/>Branch: main
    
    NextDev --> Development
    
    Released --> PatchPrep: make sdk-update-version<br/>release_stage=patch<br/>version=1.57.0
    
    PatchPrep: Version: 1.57.1<br/>Branch: release-1.57.1
    
    PatchPrep --> PatchReleased: Publish SDKs<br/>Push images<br/>Tag release
    
    PatchReleased: Version: 1.57.1<br/>Tag: v1.57.1
```

**Diagram: Version Lifecycle State Machine**

### Stage Definitions

| Stage | Trigger | Version Transformation | Files Updated |
|---|---|---|---|
| **before** | Pre-release preparation | `1.57.0-dev` → `1.57.0` | All SDK and install files |
| **after** | Post-release increment | `1.57.0` → `1.58.0-dev` | All except `build/Makefile` gets `-dev` |
| **patch** | Patch release | `1.57.0` → `1.57.1` | All SDK and install files |

**Make Target Usage:**

```bash
# Before release (on release-1.57.0 branch)
make sdk-update-version release_stage=before version=1.57.0

# After release (on main branch)
make sdk-update-version release_stage=after version=1.57.0

# Patch release (on release-1.57.1 branch)
make sdk-update-version release_stage=patch version=1.57.0
```

**Sources:** [build/includes/website.mk:122-125](), [docs/governance/templates/release_issue.md:30-75](), [docs/governance/templates/patch_release_issue.md:36-37]()

## SDK Publishing Process

After version synchronization, SDKs are published to their respective package registries:

```mermaid
graph TB
    VersionSync["sdk-update-version<br/>Updates all package manifests"]
    
    subgraph "SDK Publishing"
        NodePublish["make sdk-shell-node<br/>npm publish<br/>→ npmjs.com"]
        CSharpPublish["make sdk-publish-csharp<br/>nuget push<br/>→ nuget.org"]
        RustPublish["make sdk-publish-rust<br/>cargo publish<br/>→ crates.io"]
    end
    
    subgraph "Published Packages"
        NPM["@google-cloud/agones-sdk@1.57.0<br/>npmjs.com"]
        NuGet["AgonesSDK 1.57.0<br/>nuget.org"]
        Crates["agones 1.57.0<br/>crates.io"]
        Unity["Unity Package Manager<br/>Git URL reference"]
        Go["Go module<br/>github.com/googleforgames/agones"]
    end
    
    VersionSync --> NodePublish
    VersionSync --> CSharpPublish
    VersionSync --> RustPublish
    
    NodePublish --> NPM
    CSharpPublish --> NuGet
    RustPublish --> Crates
    
    VersionSync -.->|"Committed to repo"| Unity
    VersionSync -.->|"Tagged in git"| Go
```

**Diagram: SDK Publishing Pipeline**

### Package Registry Details

| SDK | Registry | Package Name | Make Target |
|---|---|---|---|
| Node.js | npmjs.com | `@google-cloud/agones-sdk` | `sdk-shell-node` (manual publish) |
| C# | nuget.org | `AgonesSDK` | `sdk-publish-csharp` |
| Rust | crates.io | `agones` | `sdk-publish-rust` |
| Unity | GitHub | `com.googleforgames.agones` | (Git URL reference) |
| Go | GitHub | `agones.dev/agones/pkg/sdk` | (Go modules via tags) |

**Publishing Requirements:**

- **Node.js**: Requires Google internal authentication process
- **C#**: Requires NuGet API key from Agones account
- **Rust**: Requires crates.io API token and runs dry-run first
- **Unity**: Versions tracked via `package.json` in repository
- **Go**: Versions tracked via Git tags (`v1.57.0`)

**Sources:** [docs/governance/templates/release_issue.md:51-56](), [docs/governance/templates/patch_release_issue.md:67-70]()

## Release Workflow Integration

The version synchronization integrates with the broader release process through Cloud Build pipelines:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Script as sdk-update-version
    participant Files as Version Files
    participant CB as Cloud Build
    participant Reg as Package Registries
    
    Note over Dev,Files: Pre-Release Phase
    Dev->>Make: make create-minor-release-branch
    Make->>Dev: Creates release-1.57.0 branch
    
    Dev->>Make: make sdk-update-version<br/>release_stage=before version=1.57.0
    Make->>Script: Execute with before mode
    Script->>Files: Remove -dev from all files
    Files-->>Script: 1.57.0-dev → 1.57.0
    
    Dev->>Dev: Commit and push
    
    Note over Dev,Reg: Release Execution
    Dev->>Make: make pre-build-release VERSION=1.57.0
    Make->>CB: Submit pre_cloudbuild.yaml
    CB->>CB: Validate example images<br/>Deploy previous docs
    
    Dev->>Make: SDK publishing targets
    Make->>Reg: Publish to npm, NuGet, crates.io
    
    Dev->>Make: make post-build-release VERSION=1.57.0
    Make->>CB: Submit post_cloudbuild.yaml
    CB->>CB: Build and push images<br/>Push Helm chart
    
    Note over Dev,Files: Post-Release Phase
    Dev->>Make: make sdk-update-version<br/>release_stage=after version=1.57.0
    Make->>Script: Execute with after mode
    Script->>Files: Increment minor, add -dev
    Files-->>Script: 1.57.0 → 1.58.0-dev
    
    Dev->>Dev: Commit to main branch
```

**Diagram: Release Workflow Sequence**

### Cloud Build Integration

The `pre-build-release` and `post-build-release` targets invoke Cloud Build with version substitutions:

**Pre-Build (`pre_cloudbuild.yaml`):**
- Validates example images exist at version
- Deploys documentation for previous version
- Substitutions: `_BRANCH_NAME=release-1.57.0`, `_VERSION=1.57.0`

**Post-Build (`post_cloudbuild.yaml`):**
- Builds all Agones images with `FULL_BUILD=1`
- Pushes images to `us-docker.pkg.dev/agones-images/release`
- Packages and uploads SDK artifacts to GCS
- Pushes Helm chart to `gs://agones-chart`
- Substitutions: `_VERSION=1.57.0`, `_BRANCH_NAME=release-1.57.0`

**Sources:** [build/includes/release.mk:105-117](), [build/release/pre_cloudbuild.yaml:1-96](), [build/release/post_cloudbuild.yaml:1-121]()

## Version File Format Handling

The `sdk-update-version` script handles different file formats with appropriate regex patterns:

### JSON Files

JSON files (`.json` extension) use quoted version strings:

```json
{
  "version": "1.57.0-dev"
}
```

**Before mode pattern:**
- Match: `"(\d+\.\d+\.\d+)-dev"`
- Replace: `"$1"`

**After mode pattern:**
- Match: `"1.57.0"`
- Replace: `"1.58.0-dev"`

**Sources:** [build/scripts/sdk-update-version/main.go:86-106]()

### Non-JSON Files

Files like YAML, TOML, and Makefiles use unquoted versions:

```yaml
version: 1.57.0-dev
```

**Before mode pattern:**
- Match: `(\d+\.\d+\.\d+)-dev`
- Replace: `${1}`

**After mode pattern (except Makefile):**
- Match: `1.57.0`
- Replace: `1.58.0-dev`

**Makefile special case:**
- Match: `1.57.0`
- Replace: `1.58.0` (no `-dev` suffix)

**Sources:** [build/scripts/sdk-update-version/main.go:89-101]()

## Previous Version Determination

During releases, the system needs to determine the previous version for documentation deployment:

```mermaid
graph TB
    Input["Input: Current Version<br/>e.g., 1.57.0"]
    
    IsMinor{Is Patch = 0?}
    
    Input --> IsMinor
    
    IsMinor -->|Yes<br/>Minor Release| GSUtil["Query GCS:<br/>gs://agones-chart/agones-1.56.*.tgz"]
    IsMinor -->|No<br/>Patch Release| Simple["Simple Decrement:<br/>1.57.2 → 1.57.1"]
    
    GSUtil --> Parse["Parse versions from output:<br/>agones-1.56.0.tgz<br/>agones-1.56.1.tgz<br/>agones-1.56.2.tgz"]
    
    Parse --> Latest["Select highest patch:<br/>1.56.2"]
    
    Latest --> Output["Previous Version:<br/>1.56.2"]
    Simple --> Output
    
    GSUtil -->|No files found| Fallback["Fallback:<br/>1.56.0"]
    Fallback --> Output
```

**Diagram: Previous Version Resolution Logic**

The `previousversion` script implements this logic:

**Minor Release (1.57.0):**
1. Decrement minor version: `1.56`
2. Query GCS: `gsutil ls gs://agones-chart/agones-1.56.*.tgz`
3. Parse all patch versions
4. Return highest patch (e.g., `1.56.2`)
5. If query fails, fallback to `1.56.0`

**Patch Release (1.57.2):**
1. Decrement patch directly: `1.57.1`

This is used by `release-deploy-site` target to deploy documentation for the previous version.

**Sources:** [build/scripts/previousversion/main.go:54-103](), [build/includes/release.mk:48-54]()

## Version Consistency Validation

The codebase maintains version consistency through several mechanisms:

### Test Validation

The `sdk-update-version` script includes unit tests to verify version transformation logic:

```go
// Test cases for incrementVersionAfterRelease
{"Standard case", "1.2.3", "1.3.3"}
{"Zero case", "1.0.0", "1.1.0"}
{"Double digit", "1.10.10", "1.11.10"}

// Test cases for incrementPatchVersion
{"Standard case", "1.2.3", "1.2.4"}
{"Zero case", "1.0.0", "1.0.1"}
{"Double digit", "1.10.9", "1.10.10"}
```

**Sources:** [build/scripts/sdk-update-version/main_test.go:23-62]()

### Release Checklist Enforcement

The release issue template enforces version update verification:

- SDK version updates must be committed before release
- Post-release version increment must be committed to main
- Helm chart version must match release version

**Sources:** [docs/governance/templates/release_issue.md:30-86]()

## Configuration and Usage

### Environment and Flags

The `sdk-update-version` program accepts command-line flags:

```bash
-release-stage string
    Specify the release stage ('before', 'after', or 'patch')
-version string
    Specify the initial version
```

Both flags are required. The program exits with a fatal error if either is missing.

**Sources:** [build/scripts/sdk-update-version/main.go:33-46]()

### Make Target Wrapper

The `sdk-update-version` Make target wraps the script execution:

```makefile
sdk-update-version: ensure-build-image
	docker run --rm $(common_mounts) --workdir=$(mount_path) $(DOCKER_RUN_ARGS) $(build_tag) \
		go run build/scripts/sdk-update-version/main.go -release-stage=$(release_stage) -version=$(version)
```

This ensures the script runs within the Agones build environment container.

**Sources:** [build/includes/website.mk:122-125]()

## Summary

Agones maintains version synchronization across 10 different files representing 5 SDK languages plus Helm and installation artifacts. The `sdk-update-version` script automates version string transformations during three release stages: before (remove `-dev`), after (increment minor, add `-dev`), and patch (increment patch). This ensures all components share a unified version number throughout the release lifecycle, with validation through automated tests and release checklist enforcement.

---

# Page: SDK Build and Generation

# SDK Build and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/build-image/Dockerfile
- build/build-sdk-images/go/Dockerfile
- build/build-sdk-images/node/Dockerfile
- build/build-sdk-images/restapi/Dockerfile
- build/e2e-image/Dockerfile
- examples/autoscaler-webhook/Dockerfile
- examples/crd-client/Dockerfile
- examples/simple-game-server/Dockerfile
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json

</details>



This document describes the build and generation process for Agones SDKs across multiple programming languages. It covers the Docker-based build infrastructure, protobuf code generation workflow, language-specific compilation steps, and version synchronization mechanisms.

For SDK architecture and runtime operation, see [SDK Architecture](#2.3). For SDK testing and conformance, see [SDK Testing and Conformance](#7.3). For SDK versioning and release processes, see [SDK Versioning and Synchronization](#7.1).

---

## Overview

Agones provides SDKs in five languages: Go, Node.js, C#, Rust, and Unity. Each SDK is generated from shared protobuf definitions and built using language-specific tooling within Docker containers to ensure reproducible builds. The build process is orchestrated through Make targets defined in [build/Makefile]() and [build/includes/sdk.mk]().

### Supported SDK Languages

| Language | Package Name | Registry | Configuration File |
|----------|-------------|----------|-------------------|
| Go | `agones.dev/agones/pkg/sdk` | Go modules | N/A (embedded) |
| Node.js | `@google-cloud/agones-sdk` | npm | [sdks/nodejs/package.json:1-30]() |
| C# | `AgonesSDK` | NuGet | [sdks/csharp/sdk/csharp-sdk.csproj:1-37]() |
| Rust | `agones` | crates.io | [sdks/rust/Cargo.toml:1-46]() |
| Unity | `com.googleforgames.agones` | Unity Package Manager | [sdks/unity/package.json:1-12]() |

All SDKs share the version `1.57.0-dev` during development, which is synchronized across all package manifests.

**Sources:** [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3](), [build/Makefile:27]()

---

## Build Infrastructure

### Build Image Architecture

The SDK build process uses specialized Docker images for each language to isolate dependencies and ensure consistent builds across environments. These images are based on a common base image and add language-specific tooling.

```mermaid
graph TB
    subgraph "Base Images"
        BuildBase["agones-build-sdk-base<br/>Debian Trixie"]
        BuildImage["agones-build:build_version<br/>build/build-image/Dockerfile"]
    end
    
    subgraph "SDK Build Images"
        NodeImage["agones-build-sdk-node<br/>build/build-sdk-images/node/Dockerfile"]
        GoImage["agones-build-sdk-go<br/>build/build-sdk-images/go/Dockerfile"]
        RestAPIImage["agones-build-sdk-restapi<br/>build/build-sdk-images/restapi/Dockerfile"]
    end
    
    subgraph "Build Tools"
        NodeTools["Node.js 20<br/>npm<br/>grpc-tools"]
        GoTools["Go 1.25.0<br/>protoc-gen-go<br/>protoc-gen-go-grpc"]
        RestAPITools["Go 1.25.0<br/>OpenJDK 21<br/>openapi-generator"]
    end
    
    BuildBase -->|base| NodeImage
    BuildBase -->|base| GoImage
    BuildBase -->|base| RestAPIImage
    
    NodeImage -->|contains| NodeTools
    GoImage -->|contains| GoTools
    RestAPIImage -->|contains| RestAPITools
    
    BuildImage -->|used for| MainBuild["Main build orchestration<br/>Makefile targets"]
```

**Diagram: SDK Build Image Hierarchy**

The main build image [build/build-image/Dockerfile]() contains Go 1.25.0, kubectl, Helm, and general development tools. Specialized SDK build images extend a base image with language-specific compilers and protobuf tooling.

**Sources:** [build/build-image/Dockerfile:17-144](), [build/build-sdk-images/node/Dockerfile:1-40](), [build/build-sdk-images/go/Dockerfile:1-40](), [build/build-sdk-images/restapi/Dockerfile:1-38]()

### Build Image Versions

| Image | Base OS | Go Version | Special Tools |
|-------|---------|------------|---------------|
| `agones-build` | Debian Trixie | 1.25.0 | kubectl 1.33.5, Helm 3.18.4, Hugo 0.152.2 |
| `agones-build-sdk-node` | Debian (base) | N/A | Node.js 20, grpc-tools 1.11.3 |
| `agones-build-sdk-go` | Debian (base) | 1.25.0 | protoc-gen-go v1.28, protoc-gen-go-grpc v1.2 |
| `agones-build-sdk-restapi` | Debian (base) | 1.25.0 | OpenJDK 21, openapi-generator |

**Sources:** [build/build-image/Dockerfile:31](), [build/build-sdk-images/node/Dockerfile:29-33](), [build/build-sdk-images/go/Dockerfile:23-34](), [build/build-sdk-images/restapi/Dockerfile:23-32]()

---

## Protobuf Code Generation

All SDK implementations (except Unity, which uses generated code from other SDKs) generate client code from shared protobuf definitions located in the proto directory structure.

### Protobuf Definition Structure

```mermaid
graph LR
    subgraph "Proto Definitions"
        SDKProto["proto/sdk/sdk.proto<br/>Core SDK service"]
        AlphaProto["proto/sdk/alpha/alpha.proto<br/>Alpha features"]
        BetaProto["proto/sdk/beta/beta.proto<br/>Beta features"]
        GoogleProto["proto/googleapis/*<br/>Google API definitions"]
    end
    
    subgraph "Generated Code Locations"
        GoGen["pkg/sdk/sdk.pb.go<br/>pkg/sdk/alpha/alpha.pb.go<br/>pkg/sdk/beta/beta.pb.go"]
        NodeGen["sdks/nodejs/src/alpha/<br/>sdks/nodejs/src/beta/<br/>sdks/nodejs/src/"]
        CSharpGen["sdks/csharp/sdk/generated/"]
        RustGen["sdks/rust/src/grpc/"]
    end
    
    SDKProto --> GoGen
    AlphaProto --> GoGen
    BetaProto --> GoGen
    
    SDKProto --> NodeGen
    AlphaProto --> NodeGen
    BetaProto --> NodeGen
    
    SDKProto --> CSharpGen
    AlphaProto --> CSharpGen
    BetaProto --> CSharpGen
    
    SDKProto --> RustGen
    AlphaProto --> RustGen
    BetaProto --> RustGen
    
    GoogleProto -.->|imports| SDKProto
    GoogleProto -.->|imports| AlphaProto
```

**Diagram: Protobuf Code Generation Flow**

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:34]()

### Language-Specific Protobuf Tooling

Each language uses different protobuf code generators:

- **Go**: `protoc-gen-go` and `protoc-gen-go-grpc` installed in [build/build-sdk-images/go/Dockerfile:32-34]()
- **Node.js**: `grpc-tools` installed globally in [build/build-sdk-images/node/Dockerfile:36]()
- **C#**: `Grpc.Tools` NuGet package referenced in [sdks/csharp/sdk/csharp-sdk.csproj:26-29]()
- **Rust**: `tonic-build` configured in [sdks/rust/Cargo.toml:42-45]()

The C# SDK configures protobuf compilation declaratively:
```xml
<Protobuf Include="../proto/sdk/sdk.proto;../proto/sdk/alpha/alpha.proto;../proto/sdk/beta/beta.proto" 
          AdditionalImportDirs="../proto/googleapis" 
          GrpcServices="Client" />
```

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:34](), [build/build-sdk-images/go/Dockerfile:32-34](), [sdks/rust/Cargo.toml:42-45]()

---

## SDK Binary Build Process

### SDK Server Binary

The SDK Server (sidecar) is a Go binary that runs alongside game containers and provides the SDK gRPC/HTTP interface. It is built for multiple platforms and packaged as a zip file.

```mermaid
graph TB
    subgraph "Source"
        SDKServerMain["cmd/sdk-server/main.go"]
        SDKServerPkg["pkg/sdkserver/"]
        SDKProto["pkg/sdk/sdk.pb.go"]
    end
    
    subgraph "Build Targets (Makefile)"
        BuildBinary["build-agones-sdk-binary<br/>Line 582"]
        BuildLinuxAMD64["build-agones-sdk-binary-linux-amd64<br/>Line 587-589"]
        BuildLinuxARM64["build-agones-sdk-binary-linux-arm64<br/>Line 590-592"]
        BuildDarwinAMD64["build-agones-sdk-binary-darwin-amd64<br/>Line 596-598"]
        BuildDarwinARM64["build-agones-sdk-binary-darwin-arm64<br/>Line 599-601"]
        BuildWindows["build-agones-sdk-binary-windows<br/>Line 604-606"]
    end
    
    subgraph "Output Binaries"
        LinuxAMD64["cmd/sdk-server/bin/sdk-server.linux.amd64"]
        LinuxARM64["cmd/sdk-server/bin/sdk-server.linux.arm64"]
        DarwinAMD64["cmd/sdk-server/bin/sdk-server.darwin.amd64"]
        DarwinARM64["cmd/sdk-server/bin/sdk-server.darwin.arm64"]
        WindowsAMD64["cmd/sdk-server/bin/sdk-server.windows.amd64.exe"]
        ZipFile["cmd/sdk-server/bin/agonessdk-server-VERSION.zip"]
    end
    
    SDKServerMain --> BuildBinary
    SDKServerPkg --> BuildBinary
    SDKProto --> BuildBinary
    
    BuildBinary --> BuildLinuxAMD64
    BuildBinary --> BuildLinuxARM64
    BuildBinary --> BuildDarwinAMD64
    BuildBinary --> BuildDarwinARM64
    BuildBinary --> BuildWindows
    
    BuildLinuxAMD64 --> LinuxAMD64
    BuildLinuxARM64 --> LinuxARM64
    BuildDarwinAMD64 --> DarwinAMD64
    BuildDarwinARM64 --> DarwinARM64
    BuildWindows --> WindowsAMD64
    
    LinuxAMD64 --> ZipFile
    LinuxARM64 --> ZipFile
    DarwinAMD64 --> ZipFile
    DarwinARM64 --> ZipFile
    WindowsAMD64 --> ZipFile
```

**Diagram: SDK Server Binary Build Pipeline**

Build commands use Go cross-compilation with `CGO_ENABLED=0` for static linking:

```makefile
GO_BUILD_LINUX_AMD64=docker run --rm -e "CGO_ENABLED=0" -e "$(gomod_on)" \
    -w $(workdir_path) $(common_mounts) $(build_tag) $(go_build_cmd)
GO_BUILD_LINUX_ARM64=docker run --rm -e "CGO_ENABLED=0" -e "GOOS=linux" \
    -e "GOARCH=arm64" -e "$(gomod_on)" -w $(workdir_path) \
    $(common_mounts) $(build_tag) $(go_build_cmd)
```

The final zip file is created at [build/Makefile:583-584]() containing all platform binaries.

**Sources:** [build/Makefile:172-177](), [build/Makefile:582-606](), [build/Makefile:216-219]()

### SDK Docker Images

The SDK Server is also packaged as container images for Linux (amd64 and arm64) and Windows (multiple versions).

```mermaid
graph TB
    subgraph "Binary Builds"
        LinuxAMD64Bin["sdk-server.linux.amd64"]
        LinuxARM64Bin["sdk-server.linux.arm64"]
        WindowsBin["sdk-server.windows.amd64.exe"]
    end
    
    subgraph "Image Build Targets"
        BuildSDKImage["build-agones-sdk-image<br/>Line 646"]
        BuildAMD64["build-agones-sdk-image-amd64<br/>Line 654-655"]
        BuildARM64["build-agones-sdk-image-arm64<br/>Line 657-658"]
        BuildWindows["build-agones-sdk-image-windows<br/>Line 660-665"]
    end
    
    subgraph "Docker Images"
        LinuxAMD64Image["sidecar_linux_amd64_tag<br/>agones-sdk:VERSION-linux-amd64"]
        LinuxARM64Image["sidecar_linux_arm64_tag<br/>agones-sdk:VERSION-linux-arm64"]
        WindowsImages["sidecar_tag-windows_amd64-ltsc2019<br/>sidecar_tag-windows_amd64-ltsc2022"]
    end
    
    subgraph "Multi-Arch Manifest"
        Manifest["sidecar_tag<br/>agones-sdk:VERSION"]
    end
    
    LinuxAMD64Bin --> BuildAMD64
    LinuxARM64Bin --> BuildARM64
    WindowsBin --> BuildWindows
    
    BuildAMD64 --> LinuxAMD64Image
    BuildARM64 --> LinuxARM64Image
    BuildWindows --> WindowsImages
    
    BuildSDKImage --> BuildAMD64
    BuildSDKImage --> BuildARM64
    BuildSDKImage --> BuildWindows
    
    LinuxAMD64Image --> Manifest
    LinuxARM64Image --> Manifest
    WindowsImages --> Manifest
```

**Diagram: SDK Docker Image Build and Manifest Creation**

Windows images are built for multiple server core versions (LTSC2019, LTSC2022) using Docker buildx:
```makefile
build-agones-sdk-image-windows-%: $(ensure-build-image) build-agones-sdk-binary \
    build-licenses build-required-src-dist ensure-windows-buildx
	docker buildx build --provenance false --platform windows/amd64 \
	    --builder $(BUILDX_WINDOWS_BUILDER) \
	    -f $(agones_path)/cmd/sdk-server/Dockerfile.windows \
	    --tag=$(sidecar_tag)-windows_amd64-$* \
	    --build-arg WINDOWS_VERSION=$* ...
```

**Sources:** [build/Makefile:118-124](), [build/Makefile:646-665](), [build/Makefile:664-665]()

---

## Language-Specific Build Details

### Node.js SDK

The Node.js SDK uses `@grpc/grpc-js` for gRPC communication and includes generated protobuf code in the `src/` directory.

**Dependencies:**
- `@grpc/grpc-js`: 1.14.3
- `google-protobuf`: 4.0.1

**Build scripts** in [sdks/nodejs/package.json:21-24]():
```json
"scripts": {
    "cover": "nyc jasmine",
    "lint": "biome check --write src spec",
    "test": "jasmine"
}
```

The package is published to npm as `@google-cloud/agones-sdk` with public access configured.

**Sources:** [sdks/nodejs/package.json:1-30]()

### C# SDK

The C# SDK targets .NET Standard 2.0 and uses the Grpc.Net.Client stack for modern .NET compatibility.

**Key dependencies** from [sdks/csharp/sdk/csharp-sdk.csproj:23-31]():
- `Google.Api.CommonProtos`: 2.10.0
- `Google.Protobuf`: 3.24.3
- `Grpc.Net.Client`: 2.57.0
- `Grpc.Tools`: 2.58.0 (build-time only)

The SDK is built using MSBuild and packaged as a NuGet package with metadata in both `.csproj` and `.nuspec` files.

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:1-37](), [sdks/csharp/sdk/AgonesSDK.nuspec:1-25]()

### Rust SDK

The Rust SDK uses Tonic for gRPC and builds protobuf code at compile time using `tonic-build`.

**Core dependencies** from [sdks/rust/Cargo.toml:25-45]():
- `tonic`: 0.12.3 (runtime)
- `prost`: 0.13.3 (protobuf runtime)
- `tonic-build`: 0.12.3 (build dependency)
- `tokio`: 1.40.0 (async runtime)

The build process uses a `build.rs` script that invokes `tonic-build` to generate code from `.proto` files.

**Sources:** [sdks/rust/Cargo.toml:1-46]()

### Unity SDK

The Unity SDK is packaged as a Unity Package Manager (UPM) package with minimal configuration. It typically uses generated C# code from the main C# SDK.

**Package configuration** from [sdks/unity/package.json:1-12]():
```json
{
    "name": "com.googleforgames.agones",
    "version": "1.57.0-dev",
    "displayName": "Agones Unity SDK",
    "description": "The Unity Gameserver SDK for Agones",
    "unity": "2019.1"
}
```

**Sources:** [sdks/unity/package.json:1-12]()

---

## Build Targets and Workflow

### Top-Level Build Targets

The main build orchestration defines several targets for SDK-related builds:

```makefile
# Build all SDKs
build-sdks: build-sdk-base build-sdk-node build-sdk-go build-sdk-restapi

# Build SDK Server binary for all platforms
build-agones-sdk-binary: $(ensure-build-image) \
    build-agones-sdk-binary-linux-amd64 \
    build-agones-sdk-binary-linux-arm64 \
    build-agones-sdk-binary-windows \
    build-agones-sdk-binary-darwin-amd64 \
    build-agones-sdk-binary-darwin-arm64

# Build SDK Server Docker images
build-agones-sdk-image: $(ensure-build-image) \
    build-agones-sdk-binary \
    build-licenses \
    build-required-src-dist \
    build-agones-sdk-image-amd64
```

The complete build pipeline is invoked via `make build`, which calls `build-images` and `build-sdks` at [build/Makefile:288]().

**Sources:** [build/Makefile:288](), [build/Makefile:582-652]()

### Common Build Variables

Build configuration uses several key variables:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `VERSION` | `1.57.0-dev-$(git_hash)` | Version tag for all artifacts |
| `REGISTRY` | `local` | Docker registry for images |
| `build_tag` | `agones-build:$(build_version)` | Main build image tag |
| `sidecar_tag` | `$(REGISTRY)/agones-sdk:$(VERSION)` | SDK sidecar image tag |

**Sources:** [build/Makefile:27-36](), [build/Makefile:109-116]()

### Docker Build Execution

All SDK builds execute within Docker containers using the `DOCKER_RUN` variable:

```makefile
DOCKER_RUN ?= docker run --rm $(common_mounts) \
    -e "KUBECONFIG=/root/.kube/$(kubeconfig_file)" \
    -e "$(gomod_on)" -w $(workdir_path) \
    $(DOCKER_RUN_ARGS) $(build_tag)
```

Common mounts include:
- `~/.config/gcloud`: GCloud credentials
- `~/.kube`: Kubernetes config
- `~/.config/helm` and `~/.cache/helm`: Helm configuration
- Project source: Mounted at `/go/src/agones.dev/agones`
- Go module cache: `.gomod` directory

**Sources:** [build/Makefile:97-102](), [build/Makefile:148]()

---

## Version Synchronization

All SDK packages must maintain version synchronization. The base version is defined in [build/Makefile:27]() as `base_version = 1.57.0`, with development builds appending the Git commit hash.

### Version Locations

```mermaid
graph TB
    subgraph "Version Sources"
        MakefileVersion["build/Makefile:27<br/>base_version = 1.57.0"]
    end
    
    subgraph "SDK Package Versions"
        NodeVersion["sdks/nodejs/package.json:29<br/>version: 1.57.0-dev"]
        CSharpVersion["sdks/csharp/sdk/csharp-sdk.csproj:16<br/>Version: 1.57.0-dev"]
        CSharpNuspec["sdks/csharp/sdk/AgonesSDK.nuspec:5<br/>version: 1.57.0-dev"]
        RustVersion["sdks/rust/Cargo.toml:17<br/>version = 1.57.0-dev"]
        UnityVersion["sdks/unity/package.json:3<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Helm Charts"
        ChartVersion["install/helm/agones/Chart.yaml:18-19<br/>appVersion & version"]
    end
    
    MakefileVersion -.->|must match| NodeVersion
    MakefileVersion -.->|must match| CSharpVersion
    MakefileVersion -.->|must match| CSharpNuspec
    MakefileVersion -.->|must match| RustVersion
    MakefileVersion -.->|must match| UnityVersion
    MakefileVersion -.->|must match| ChartVersion
```

**Diagram: Version Synchronization Points**

During release processes, all these version strings are updated simultaneously to maintain consistency. See [SDK Versioning and Synchronization](#7.1) for the update process.

**Sources:** [build/Makefile:27](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3](), [install/helm/agones/Chart.yaml:18-19]()

---

## Build Examples in CI

Example game servers are also built as part of the SDK ecosystem to validate SDK functionality. These use the same base Go version and follow similar containerization patterns.

```mermaid
graph LR
    subgraph "Example Dockerfiles"
        SimpleGS["examples/simple-game-server/Dockerfile<br/>golang:1.25.0"]
        AutoscalerWH["examples/autoscaler-webhook/Dockerfile<br/>golang:1.25.0"]
        CRDClient["examples/crd-client/Dockerfile<br/>golang:1.25.0"]
    end
    
    subgraph "Base Images"
        GolangBase["golang:1.25.0<br/>official Go image"]
        DistrolessBase["gcr.io/distroless/static-debian13:nonroot"]
    end
    
    subgraph "Build Pattern"
        MultiStage["Multi-stage build<br/>1. Compile with golang<br/>2. Package in distroless"]
    end
    
    GolangBase --> SimpleGS
    GolangBase --> AutoscalerWH
    GolangBase --> CRDClient
    
    DistrolessBase --> SimpleGS
    DistrolessBase --> AutoscalerWH
    DistrolessBase --> CRDClient
    
    SimpleGS --> MultiStage
    AutoscalerWH --> MultiStage
    CRDClient --> MultiStage
```

**Diagram: Example Application Build Pattern**

All examples use multi-stage Docker builds with distroless final images for minimal attack surface:

```dockerfile
FROM golang:1.25.0 as builder
WORKDIR /go/src
COPY . agones.dev/agones
WORKDIR /go/src/agones.dev/agones/examples/simple-game-server
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o server .

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=builder /go/src/agones.dev/agones/examples/simple-game-server/server /server
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

**Sources:** [examples/simple-game-server/Dockerfile:1-31](), [examples/autoscaler-webhook/Dockerfile:1-30](), [examples/crd-client/Dockerfile:1-29]()

---

## Summary

The Agones SDK build and generation system provides:

1. **Multi-language support**: Generates SDKs for Go, Node.js, C#, Rust, and Unity from shared protobuf definitions
2. **Reproducible builds**: All builds execute in Docker containers with pinned tool versions
3. **Cross-platform binaries**: SDK Server built for Linux (amd64, arm64), macOS (amd64, arm64), and Windows (amd64)
4. **Container images**: Multi-architecture Docker images for SDK Server sidecar, including Windows support
5. **Version synchronization**: Automated tracking of version consistency across all SDK packages
6. **Integrated testing**: Example applications built alongside SDKs to validate functionality

The build process is initiated via `make build-sdks` and orchestrated through Docker-based tooling, with specialized build images for each language ecosystem.

**Sources:** [build/Makefile:1-1769](), [build/includes/sdk.mk]()

---

# Page: SDK Testing and Conformance

# SDK Testing and Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/sdk.mk
- cloudbuild.yaml
- cmd/sdk-server/main.go
- install/helm/agones/defaultfeaturegates.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- pkg/util/runtime/features.go
- site/content/en/docs/Guides/feature-stages.md
- test/sdk/go/Makefile
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes the SDK testing and conformance framework that ensures all Agones SDKs (Go, C#, Rust, Node.js, Unity, REST API) implement the SDK specification correctly and consistently. The conformance test suite validates SDK behavior against a standardized set of operations, providing confidence that game servers can reliably use any language SDK.

For information about building SDKs, see [SDK Build and Generation](#7.2). For SDK versioning, see [SDK Versioning and Synchronization](#7.1).

## Overview

The SDK conformance testing system consists of:

- **Conformance Test Definitions**: Standardized test names representing SDK operations (e.g., `ready`, `allocate`, `setlabel`)
- **Local SDK Server**: A mock implementation (`LocalSDKServer`) that simulates the Kubernetes-backed SDK server for local testing
- **SDK Test Clients**: Language-specific test programs that exercise SDK functionality
- **Test Execution Framework**: Makefile targets and scripts that orchestrate conformance testing
- **CI/CD Integration**: Cloud Build steps that run conformance tests on every commit

## Conformance Test Definitions

Conformance tests are defined as comma-separated test names that correspond to SDK operations. The framework categorizes tests by feature maturity and gates them appropriately.

### Test Categories

| Category | Test Names | Feature Gate Required | Defined In |
|----------|-----------|----------------------|------------|
| **Default** | `ready`, `allocate`, `setlabel`, `setannotation`, `gameserver`, `health`, `shutdown`, `watch`, `reserve` | None (Stable features) | [build/includes/sdk.mk:37]() |
| **Alpha** | `getplayercapacity`, `setplayercapacity`, `playerconnect`, `playerdisconnect`, `getplayercount`, `isplayerconnected`, `getconnectedplayers` | `PlayerTracking=true` | [build/includes/sdk.mk:38]() |
| **Counts and Lists** | `getcounter`, `updatecounter`, `setcountcounter`, `setcapacitycounter`, `getlist`, `updatelist`, `addlistvalue`, `removelistvalue` | `CountsAndLists=true` | [build/includes/sdk.mk:40]() |

**Sources**: [build/includes/sdk.mk:37-40]()

### Test Name to SDK Method Mapping

```mermaid
graph LR
    subgraph "Conformance Test Names"
        ready["ready"]
        allocate["allocate"]
        setlabel["setlabel"]
        health["health"]
        shutdown["shutdown"]
        watch["watch"]
        gameserver["gameserver"]
        reserve["reserve"]
    end
    
    subgraph "SDK Server Methods"
        Ready["Ready()"]
        Allocate["Allocate()"]
        SetLabel["SetLabel()"]
        Health["Health()"]
        Shutdown["Shutdown()"]
        WatchGS["WatchGameServer()"]
        GetGS["GetGameServer()"]
        Reserve["Reserve()"]
    end
    
    ready --> Ready
    allocate --> Allocate
    setlabel --> SetLabel
    health --> Health
    shutdown --> Shutdown
    watch --> WatchGS
    gameserver --> GetGS
    reserve --> Reserve
```

**Sources**: [build/includes/sdk.mk:37-40](), [pkg/sdkserver/localsdk.go:258-405]()

## Local SDK Server Architecture

The `LocalSDKServer` provides a standalone SDK server implementation for testing without a Kubernetes cluster. It simulates GameServer state changes and validates SDK request sequences.

### LocalSDKServer Components

```mermaid
graph TB
    subgraph "LocalSDKServer Structure"
        LocalSDK["LocalSDKServer"]
        GameServer["gs *sdk.GameServer"]
        UpdateChan["update chan struct{}"]
        Observers["updateObservers sync.Map"]
        TestMode["testMode bool"]
        RequestSeq["requestSequence []string"]
        ExpectedSeq["expectedSequence []string"]
    end
    
    subgraph "SDK Methods Implemented"
        Ready["Ready()"]
        Allocate["Allocate()"]
        Shutdown["Shutdown()"]
        Health["Health()"]
        SetLabel["SetLabel()"]
        SetAnnotation["SetAnnotation()"]
        GetGS["GetGameServer()"]
        WatchGS["WatchGameServer()"]
        Reserve["Reserve()"]
    end
    
    subgraph "Test Mode Features"
        RecordReq["recordRequest()"]
        EqualSets["EqualSets()"]
        Validate["Close() validates sequence"]
    end
    
    LocalSDK --> GameServer
    LocalSDK --> UpdateChan
    LocalSDK --> Observers
    LocalSDK --> TestMode
    LocalSDK --> RequestSeq
    LocalSDK --> ExpectedSeq
    
    Ready --> RecordReq
    Allocate --> RecordReq
    SetLabel --> RecordReq
    
    RecordReq --> RequestSeq
    Validate --> EqualSets
    EqualSets --> RequestSeq
    EqualSets --> ExpectedSeq
```

**Sources**: [pkg/sdkserver/localsdk.go:92-106](), [pkg/sdkserver/localsdk.go:190-217]()

### Test Mode and Sequence Validation

The Local SDK Server supports a test mode where it records all SDK requests and validates them against an expected sequence upon completion.

**Test Mode Activation**:
```
SetTestMode(true)
SetExpectedSequence([]string{"ready", "health", "allocate", "shutdown"})
```

**Request Recording**: Each SDK method calls `recordRequest()` to append the operation name to `requestSequence` ([pkg/sdkserver/localsdk.go:208-217]()).

**Validation**: The `Close()` method calls `EqualSets()` to verify that all expected requests occurred, regardless of order ([pkg/sdkserver/localsdk.go:867-881]()).

**Sources**: [pkg/sdkserver/localsdk.go:190-217](), [pkg/sdkserver/localsdk.go:867-904](), [cmd/sdk-server/main.go:120-130]()

## Test Execution Architecture

SDK conformance tests execute in a containerized environment where an SDK test client communicates with the SDK sidecar server over gRPC and HTTP.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Make as "make run-sdk-conformance-test"
    participant DockerSDK as "SDK Test Client Container"
    participant DockerSidecar as "SDK Sidecar Container"
    participant TestValidation as "Test Validation"
    
    Note over Make: Invoked with SDK_FOLDER, TESTS, FEATURE_GATES
    
    Make->>Make: ensure-agones-sdk-image
    Make->>Make: ensure-build-sdk-image
    Make->>Make: run-sdk-command COMMAND=build-sdk-test
    
    Note over Make: Start both containers in parallel
    
    Make->>DockerSidecar: docker run sdk-server --test=TESTS --timeout=TIMEOUT
    Make->>DockerSDK: docker run SDK test client --net=host
    
    Note over DockerSidecar: Starts in test mode
    DockerSidecar->>DockerSidecar: SetTestMode(true)
    DockerSidecar->>DockerSidecar: SetExpectedSequence(TESTS)
    
    Note over DockerSDK: Connects to SDK server
    DockerSDK->>DockerSidecar: SDK.Ready()
    DockerSidecar->>DockerSidecar: recordRequest("ready")
    
    DockerSDK->>DockerSidecar: SDK.Allocate()
    DockerSidecar->>DockerSidecar: recordRequest("allocate")
    
    DockerSDK->>DockerSidecar: SDK.SetLabel()
    DockerSidecar->>DockerSidecar: recordRequest("setlabel")
    
    DockerSDK->>DockerSidecar: SDK.Shutdown()
    DockerSidecar->>DockerSidecar: recordRequest("shutdown")
    
    Note over DockerSidecar: Test timeout reached or shutdown
    DockerSidecar->>DockerSidecar: Close()
    DockerSidecar->>TestValidation: EqualSets(expected, actual)
    
    alt Validation Success
        TestValidation-->>Make: Exit 0
    else Validation Failure
        TestValidation-->>Make: Exit 1 (test failure)
    end
```

**Sources**: [build/includes/sdk.mk:154-164](), [build/includes/sdk.mk:138-152](), [cmd/sdk-server/main.go:120-130]()

### SDK Test Client to Sidecar Communication

```mermaid
graph TB
    subgraph "Test Client Process"
        TestClient["SDK Test Client<br/>(e.g., sdk-client-test.go)"]
        SDKLib["SDK Library<br/>(e.g., agones.dev/agones/sdks/go)"]
    end
    
    subgraph "SDK Sidecar Process"
        GRPCServer["gRPC Server<br/>:9357"]
        HTTPServer["HTTP Server<br/>:9358"]
        LocalSDKImpl["LocalSDKServer<br/>Test Mode Enabled"]
    end
    
    subgraph "Test Validation"
        RecordedSeq["requestSequence<br/>[]string"]
        ExpectedSeq["expectedSequence<br/>[]string"]
        Validator["EqualSets()<br/>validation"]
    end
    
    TestClient --> SDKLib
    SDKLib -->|"gRPC calls"| GRPCServer
    SDKLib -->|"HTTP calls"| HTTPServer
    
    GRPCServer --> LocalSDKImpl
    HTTPServer --> LocalSDKImpl
    
    LocalSDKImpl -->|"recordRequest()"| RecordedSeq
    LocalSDKImpl --> ExpectedSeq
    
    RecordedSeq --> Validator
    ExpectedSeq --> Validator
    
    Validator -->|"Pass/Fail"| TestClient
```

**Sources**: [test/sdk/go/sdk-client-test.go:34-137](), [build/includes/sdk.mk:138-152](), [pkg/sdkserver/localsdk.go:208-217]()

## SDK Test Client Implementation

Each SDK provides a test client that exercises SDK functionality in a prescribed sequence. The test client validates both successful operations and correct return values.

### Go SDK Test Client Example

The Go SDK test client demonstrates the standard testing pattern:

**Test Sequence** ([test/sdk/go/sdk-client-test.go:84-136]()):

1. **Ready**: Call `sdk.Ready()` to transition GameServer to Ready state
2. **Reserve**: Call `sdk.Reserve(5 * time.Second)` with a duration
3. **Allocate**: Call `sdk.Allocate()` to transition to Allocated state
4. **Health**: Call `sdk.Health()` to send health ping
5. **GetGameServer**: Call `sdk.GameServer()` to retrieve GameServer state
6. **SetLabel**: Call `sdk.SetLabel("creationTimestamp", ...)` with metadata
7. **SetAnnotation**: Call `sdk.SetAnnotation("UID", ...)` with metadata
8. **Feature-Gated Tests**: Conditionally test PlayerTracking or CountsAndLists if enabled
9. **Shutdown**: Call `sdk.Shutdown()` to terminate

**Feature Gate Detection** ([test/sdk/go/sdk-client-test.go:36-40]()):
```go
runtime.FeaturesBindFlags()
pflag.Parse()
runtime.Must(runtime.FeaturesBindEnv())
runtime.Must(runtime.ParseFeaturesFromEnv())
```

**Sources**: [test/sdk/go/sdk-client-test.go:34-137](), [test/sdk/go/sdk-client-test.go:139-183]()

### REST API Test Client Example

The REST API test client uses HTTP endpoints instead of gRPC:

**Client Setup** ([test/sdk/restapi/http-api-test.go:32-46]()):
- Creates Swagger API clients for stable, alpha, and beta endpoints
- Detects HTTP port from `AGONES_SDK_HTTP_PORT` environment variable
- Bases all requests on `http://localhost:<port>`

**Test Pattern** ([test/sdk/restapi/http-api-test.go:52-141]()):
- Similar operation sequence to Go SDK test
- Uses HTTP GET/POST requests via Swagger-generated client
- Feature gate detection via `FEATURE_GATES` environment variable string matching

**Sources**: [test/sdk/restapi/http-api-test.go:32-141]()

## Conformance Test Execution Targets

The Makefile provides granular targets for running conformance tests per SDK with different configurations.

### Makefile Test Targets

```mermaid
graph TB
    subgraph "Top-Level Targets"
        RunAll["run-sdk-conformance-tests"]
    end
    
    subgraph "Per-SDK Targets"
        RunGo["run-sdk-conformance-test-go"]
        RunNode["run-sdk-conformance-test-node"]
        RunRust["run-sdk-conformance-test-rust"]
        RunCSharp["run-sdk-conformance-test-csharp"]
        RunREST["run-sdk-conformance-test-rest"]
        RunCPP["run-sdk-conformance-test-cpp"]
    end
    
    subgraph "Shared Base Target"
        BaseTest["run-sdk-conformance-test"]
        NoBuild["run-sdk-conformance-no-build"]
    end
    
    subgraph "Test Parameters"
        Params["SDK_FOLDER<br/>TESTS<br/>GRPC_PORT<br/>HTTP_PORT<br/>FEATURE_GATES"]
    end
    
    RunAll --> RunGo
    RunAll --> RunNode
    RunAll --> RunRust
    RunAll --> RunCSharp
    RunAll --> RunREST
    RunAll --> RunCPP
    
    RunGo --> BaseTest
    RunNode --> BaseTest
    RunRust --> BaseTest
    
    BaseTest --> NoBuild
    NoBuild --> Params
```

**Sources**: [build/includes/sdk.mk:154-205]()

### Test Target Examples

| Target | SDK | Feature Gates | Tests | Ports |
|--------|-----|--------------|-------|-------|
| `run-sdk-conformance-test-go` | Go | Beta features | Default + Counts/Lists | 9001, 9101 |
| `run-sdk-conformance-test-go` (second run) | Go | Alpha + Beta | Default + Alpha + Counts/Lists | 9001, 9101 |
| `run-sdk-conformance-test-node` | Node.js | Beta features | Default + Counts/Lists | 9002, 9102 |
| `run-sdk-conformance-test-rust` | Rust | None | Default only | 9004, 9104 |
| `run-sdk-conformance-test-rust` (with flags) | Rust | `PlayerTracking=true` | Default + Alpha | 9004, 9104 |
| `run-sdk-conformance-test-csharp` | C# | Beta features | Default + Counts/Lists | 9005, 9105 |
| `run-sdk-conformance-test-rest` | REST API | Beta features | Default + Counts/Lists | 9050, 9150 |

**Sources**: [build/includes/sdk.mk:166-202]()

### Test Retry Logic

Conformance tests run with a retry mechanism to handle transient failures:

```makefile
run-sdk-conformance-test: TRIES=5
```

The test runs up to 5 times, breaking on first success ([build/includes/sdk.mk:155-164]()).

**Sources**: [build/includes/sdk.mk:155-164]()

## CI/CD Integration

SDK conformance tests run automatically in Cloud Build on every commit and pull request.

### Cloud Build SDK Conformance Step

```mermaid
graph LR
    subgraph "Build Dependencies"
        BuildImages["build-images<br/>(step id)"]
        Tests["tests<br/>(step id)"]
    end
    
    subgraph "SDK Conformance Step"
        SDKConf["sdk-conformance<br/>make -j 5 run-sdk-conformance-tests"]
    end
    
    subgraph "Parallel Test Execution"
        TestGo["Go SDK Tests"]
        TestNode["Node.js SDK Tests"]
        TestRust["Rust SDK Tests"]
        TestCSharp["C# SDK Tests"]
        TestREST["REST API Tests"]
        TestCPP["C++ SDK Tests"]
    end
    
    BuildImages --> SDKConf
    Tests --> SDKConf
    
    SDKConf --> TestGo
    SDKConf --> TestNode
    SDKConf --> TestRust
    SDKConf --> TestCSharp
    SDKConf --> TestREST
    SDKConf --> TestCPP
```

**Cloud Build Configuration** ([cloudbuild.yaml:218-225]()):
```yaml
- name: make-docker
  id: sdk-conformance
  dir: build
  env: ['REGISTRY=${_REGISTRY}']
  args: [-j, '5', --output-sync=target, run-sdk-conformance-tests]
  waitFor:
    - build-images
    - tests
```

The `-j 5` flag runs 5 SDK tests in parallel, and `--output-sync=target` ensures test output doesn't interleave.

**Sources**: [cloudbuild.yaml:216-225]()

### Feature Gate Testing in CI

E2E tests run with specific feature gate configurations to validate SDKs against different feature sets:

**Feature Gate Configuration** ([cloudbuild.yaml:323-329]()):
```yaml
# Keep in sync with the inverse of 'alpha' and 'beta' features
featureWithGate="PlayerAllocationFilter=true&...&CountsAndLists=false&..."
featureWithoutGate=""

# Use this if specific feature gates can only be supported on specific K8s versions
declare -A featureWithGateByVersion=( 
  [1.32]="${featureWithGate}" 
  [1.33]="${featureWithGate}" 
  [1.34]="${featureWithGate}")
```

**Sources**: [cloudbuild.yaml:323-329]()

## Local Development and Testing

Developers can run conformance tests locally using the `run-sdk-conformance-local` target, which provides an interactive testing environment.

### Local Conformance Testing

**Starting the Local SDK Server** ([build/includes/sdk.mk:130-135]()):
```bash
make run-sdk-conformance-local TIMEOUT=40 TESTS=ready,allocate,health FEATURE_GATES=PlayerTracking=true
```

This runs the SDK sidecar in a Docker container with:
- Port exposure: 9357 (gRPC), 9358 (HTTP)
- Test specification via `TEST` environment variable
- Feature gates via `FEATURE_GATES` environment variable
- Configurable timeout

**Running SDK Test Clients Locally**:
Developers can then run their SDK test client against the local server at `localhost:9357` or `localhost:9358`.

**Sources**: [build/includes/sdk.mk:130-135]()

### Test Development Workflow

```mermaid
graph LR
    subgraph "Developer Machine"
        Edit["Edit SDK Code"]
        Build["make build-sdk<br/>SDK_FOLDER=go"]
    end
    
    subgraph "Test Execution"
        StartServer["make run-sdk-conformance-local<br/>TESTS=ready,allocate"]
        RunClient["Run SDK test client<br/>against localhost:9357"]
    end
    
    subgraph "Validation"
        CheckLogs["Check server logs<br/>for request recording"]
        Verify["Verify sequence<br/>validation passes"]
    end
    
    Edit --> Build
    Build --> StartServer
    StartServer --> RunClient
    RunClient --> CheckLogs
    CheckLogs --> Verify
    Verify -.->|"Iterate"| Edit
```

**Sources**: [build/includes/sdk.mk:130-135](), [build/includes/sdk.mk:154-164]()

## Test Mode Configuration

The SDK sidecar supports running in test mode via command-line flags, enabling conformance testing.

### SDK Server Test Mode Flags

**Test Mode Activation** ([cmd/sdk-server/main.go:59-60]()):
- `--test`: Comma-separated list of expected SDK operations
- `--sdk-name`: Name of SDK being tested (for logging)
- `--timeout`: Test execution timeout in seconds
- `--delay`: Delay before starting test execution

**Example Command**:
```bash
./sdk-server --local --test=ready,allocate,shutdown --sdk-name=go --timeout=30
```

**Test Mode Registration** ([cmd/sdk-server/main.go:219-236]()):
```go
func registerTestSdkServer(grpcServer *grpc.Server, ctlConf config) (func(), error) {
    s, err := sdkserver.NewLocalSDKServer("", "")
    if err != nil {
        return nil, err
    }
    
    s.SetTestMode(true)
    s.GenerateUID()
    expectedFuncs := strings.Split(ctlConf.Test, ",")
    s.SetExpectedSequence(expectedFuncs)
    s.SetSdkName(ctlConf.TestSdkName)
    
    sdk.RegisterSDKServer(grpcServer, s)
    sdkalpha.RegisterSDKServer(grpcServer, s)
    sdkbeta.RegisterSDKServer(grpcServer, s)
    return func() { s.Close() }, err
}
```

**Sources**: [cmd/sdk-server/main.go:59-60](), [cmd/sdk-server/main.go:219-236]()

### Sequence Validation Logic

The `EqualSets()` method performs order-independent sequence validation:

**Algorithm** ([pkg/sdkserver/localsdk.go:867-904]()):
1. Create frequency maps for both expected and actual sequences
2. Compare map sizes (must have same number of unique operations)
3. For each operation in expected:
   - Verify operation exists in actual
   - Verify frequency matches (e.g., if "health" appears 3 times in expected, it must appear 3 times in actual)
4. Return true if all checks pass

This allows tests to specify operations that must occur without enforcing strict ordering, acknowledging that some operations (like health pings) may occur multiple times or in varying order.

**Sources**: [pkg/sdkserver/localsdk.go:867-904]()

## Summary

The SDK Testing and Conformance system provides:

1. **Standardized Test Definitions**: Common test names across all SDKs (ready, allocate, etc.)
2. **Local Testing Environment**: `LocalSDKServer` for development without Kubernetes
3. **Automated Validation**: Test mode with request recording and sequence validation
4. **Multi-Language Support**: Conformance tests for Go, C#, Rust, Node.js, REST API, C++
5. **Feature Gate Testing**: Tests run with different feature gate configurations
6. **CI/CD Integration**: Automatic testing on every commit via Cloud Build
7. **Flexible Execution**: Makefile targets for per-SDK, per-feature-gate testing
8. **Retry Logic**: Built-in retry mechanism for transient failures

This framework ensures SDK parity across languages and validates correct implementation of the Agones SDK specification.

**Sources**: [build/includes/sdk.mk:37-205](), [pkg/sdkserver/localsdk.go:92-904](), [cloudbuild.yaml:216-225](), [cmd/sdk-server/main.go:59-236]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md

</details>



This document describes the complete release workflow for Agones, including version management, artifact publishing, and the automation steps required to produce a versioned release. It covers both minor releases (e.g., 1.53.0 → 1.54.0) and patch releases (e.g., 1.53.0 → 1.53.1).

For information about feature gates and their promotion through Alpha/Beta/Stable stages, see [Feature Gates](#4.2). For details on SDK version synchronization, see [SDK Versioning and Synchronization](#7.1).

## Release Cadence and Types

Agones follows a regular release schedule with two types of releases:

| Release Type | Frequency | Version Format | Branch Strategy |
|--------------|-----------|----------------|-----------------|
| Minor Release | Every 6 weeks | `1.X.0` | Branch from `main` |
| Patch Release | As needed | `1.X.Y` (Y > 0) | Branch from previous release tag |
| Hotfix | As determined by maintainers | Either format | Follows patch process |

All releases occur on Tuesdays. The release calendar is available at [calendar.google.com](https://calendar.google.com/calendar/embed?src=google.com_828n8f18hfbtrs4vu4h1sks218%40group.calendar.google.com).

**Sources:** [docs/governance/release_process.md:3-35]()

## Version Management

### Base Version Configuration

The base version is defined in [build/Makefile:27]() as `base_version`. This value drives version numbering throughout the codebase:

```makefile
base_version = 1.57.0
VERSION ?= $(base_version)-dev-$(shell git rev-parse --short=7 HEAD)
```

During development, the version includes a `-dev` suffix. The release process removes this suffix before release and increments the version afterward.

### Version Update Locations

Version numbers must be synchronized across multiple SDK and deployment artifact files:

| File | Purpose | Update Mechanism |
|------|---------|------------------|
| `build/Makefile` | Base version definition | `sdk-update-version` script |
| `install/helm/agones/Chart.yaml` | Helm chart metadata | `sdk-update-version` script |
| `install/helm/agones/values.yaml` | Default image tags | `sdk-update-version` script |
| `install/yaml/install.yaml` | Generated manifest | Regenerated from Helm chart |
| `sdks/nodejs/package.json` | Node.js SDK version | `sdk-update-version` script |
| `sdks/csharp/sdk/csharp-sdk.csproj` | C# SDK version | `sdk-update-version` script |
| `sdks/rust/Cargo.toml` | Rust SDK version | `sdk-update-version` script |
| `sdks/unity/package.json` | Unity SDK version | `sdk-update-version` script |

**Sources:** [build/Makefile:26-35](), [build/scripts/sdk-update-version/main.go:48-60]()

## Release Workflow Overview

```mermaid
graph TB
    Start["Release Decision"]
    CreateIssue["Create Release Issue<br/>(from template)"]
    CreateBranch["Create Release Branch"]
    PreBuild["Pre-Build Release<br/>(pre_cloudbuild.yaml)"]
    UpdateVersions["Update SDK Versions<br/>(sdk-update-version)"]
    PublishSDKs["Publish SDK Packages<br/>(npm, NuGet, crates.io)"]
    PostBuild["Post-Build Release<br/>(post_cloudbuild.yaml)"]
    CreateRelease["Create GitHub Release"]
    TagDeprecated["Tag Previous Images<br/>as Deprecated"]
    UpdateMain["Update main Branch<br/>to Next Version"]
    Close["Close Release Issue"]
    
    Start -->|"Minor"| CreateIssue
    Start -->|"Patch"| CreateIssue
    CreateIssue --> CreateBranch
    CreateBranch --> PreBuild
    PreBuild --> UpdateVersions
    UpdateVersions --> PublishSDKs
    PublishSDKs --> PostBuild
    PostBuild --> CreateRelease
    CreateRelease --> TagDeprecated
    TagDeprecated --> UpdateMain
    UpdateMain --> Close
```

**Sources:** [docs/governance/templates/release_issue.md:22-87](), [docs/governance/templates/patch_release_issue.md:24-89]()

## Branch Creation

### Minor Release Branch Creation

Minor releases branch from `main` using the `create-minor-release-branch` target:

```mermaid
graph LR
    Main["upstream/main"]
    ReleaseBranch["release-X.Y.Z"]
    
    Main -->|"git checkout -b"| ReleaseBranch
    ReleaseBranch -->|"git push"| Remote["upstream remote"]
```

The process:
1. Fetch all tags and update remotes: `git remote update -p && git fetch --all --tags`
2. Create branch from main: `git checkout -b release-{version} upstream/main`
3. Push to upstream: `git push -u upstream release-{version}`

**Sources:** [build/includes/release.mk:56-68]()

### Patch Release Branch Creation

Patch releases branch from a specific previous version tag using the `create-patch-release-branch` target:

```mermaid
graph LR
    PrevTag["v1.52.0<br/>(previous version tag)"]
    PatchBranch["release-1.52.1"]
    
    PrevTag -->|"git checkout -b"| PatchBranch
    PatchBranch -->|"git push"| Remote["upstream remote"]
```

The process requires specifying both `PREVIOUS_VERSION` and `PATCH_VERSION`:
1. Fetch tags: `git remote update -p && git fetch upstream --tags`
2. Create branch from tag: `git checkout -b release-{patch_version} v{previous_version}`
3. Push to upstream: `git push -u upstream release-{patch_version}`

**Sources:** [build/includes/release.mk:70-87](), [docs/governance/templates/patch_release_issue.md:26-31]()

## Pre-Build Release Phase

The pre-build phase validates that all prerequisites are met before publishing artifacts. It is executed via `make pre-build-release VERSION={version}` which triggers [build/release/pre_cloudbuild.yaml]().

### Pre-Build Steps

```mermaid
graph TB
    Clone["Clone release-X.Y.Z<br/>Branch"]
    BuildImage["Build make-docker<br/>Image"]
    PullBuild["Pull Build Environment<br/>Image"]
    EnsureBuild["Ensure Build Image<br/>Exists"]
    TestExamples["Test Example Images<br/>on GAR"]
    DeploySite["Deploy Previous<br/>Version Site"]
    
    Clone --> BuildImage
    BuildImage --> PullBuild
    PullBuild --> EnsureBuild
    EnsureBuild --> TestExamples
    TestExamples --> DeploySite
```

**Sources:** [build/release/pre_cloudbuild.yaml:15-96]()

### Example Image Validation

The `test-examples-on-gar` step validates that all example images exist in the Google Artifact Registry at `us-docker.pkg.dev/agones-images/examples`. This prevents release issues where documentation references non-existent image tags.

Validated examples include:
- `allocation-endpoint`
- `autoscaler-webhook`
- `cpp-simple`
- `crd-client`
- `nodejs-simple`
- `rust-simple`
- `simple-game-server`
- `supertuxkart`
- `unity-simple`
- `xonotic`

**Sources:** [build/release/pre_cloudbuild.yaml:72-82](), [build/includes/release.mk:30-44]()

### Previous Version Site Deployment

The `release-deploy-site` target determines the previous version using [build/scripts/previousversion/main.go]() and deploys it to App Engine:

```mermaid
graph TB
    Input["Current Version<br/>(e.g., 1.53.0)"]
    Script["previousversion/main.go"]
    GsutilList["gsutil ls<br/>gs://agones-chart/agones-1.52.*.tgz"]
    ParseVersions["Parse Version<br/>Numbers"]
    FindLatest["Find Latest Patch<br/>(e.g., 1.52.2)"]
    Deploy["Deploy to App Engine<br/>SERVICE=1-52-2"]
    
    Input --> Script
    Script --> GsutilList
    GsutilList --> ParseVersions
    ParseVersions --> FindLatest
    FindLatest --> Deploy
```

The script handles two scenarios:
- **Minor release (X.Y.0)**: Lists all patches of previous minor (e.g., 1.52.*), returns highest patch
- **Patch release (X.Y.Z)**: Returns X.Y.(Z-1)

**Sources:** [build/includes/release.mk:48-54](), [build/scripts/previousversion/main.go:53-75,77-103]()

## SDK Version Updates

### Version Update Script

The `sdk-update-version` script ([build/scripts/sdk-update-version/main.go]()) updates version numbers across all SDK and deployment files. It operates in three modes controlled by the `release_stage` flag:

| Stage | Purpose | Version Transformation |
|-------|---------|----------------------|
| `before` | Remove `-dev` suffix before release | `1.53.0-dev` → `1.53.0` |
| `after` | Increment and add `-dev` after release | `1.53.0` → `1.54.0-dev` |
| `patch` | Increment patch number | `1.53.0` → `1.53.1` |

```mermaid
graph TB
    Input["Release Stage + Version"]
    Script["sdk-update-version/main.go"]
    
    Before["before: Remove -dev<br/>1.53.0-dev → 1.53.0"]
    After["after: Increment Minor + Add -dev<br/>1.53.0 → 1.54.0-dev"]
    Patch["patch: Increment Patch<br/>1.53.0 → 1.53.1"]
    
    UpdateMakefile["build/Makefile"]
    UpdateHelm["install/helm/agones/Chart.yaml<br/>install/helm/agones/values.yaml"]
    UpdateNodeJS["sdks/nodejs/package.json<br/>sdks/nodejs/package-lock.json"]
    UpdateCSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>sdks/csharp/sdk/AgonesSDK.nuspec"]
    UpdateRust["sdks/rust/Cargo.toml"]
    UpdateUnity["sdks/unity/package.json"]
    
    Input --> Script
    Script --> Before
    Script --> After
    Script --> Patch
    
    Before --> UpdateMakefile
    After --> UpdateMakefile
    Patch --> UpdateMakefile
    
    UpdateMakefile --> UpdateHelm
    UpdateHelm --> UpdateNodeJS
    UpdateNodeJS --> UpdateCSharp
    UpdateCSharp --> UpdateRust
    UpdateRust --> UpdateUnity
```

**Sources:** [build/scripts/sdk-update-version/main.go:38-155](), [build/includes/website.mk:122-125]()

### Version Increment Logic

The script uses regex-based replacement with different patterns for JSON vs. non-JSON files:

```go
// Before release: Remove -dev suffix
re := regexp.MustCompile(`(\d+\.\d+\.\d+)-dev`)
content = re.ReplaceAllString(content, "${1}")

// After release: Increment minor version
func incrementVersionAfterRelease(version string) string {
    segments := strings.Split(version, ".")
    lastButOneSegment, _ := strconv.Atoi(segments[len(segments)-2])
    segments[len(segments)-2] = strconv.Itoa(lastButOneSegment + 1)
    return strings.Join(segments, ".")
}
```

**Sources:** [build/scripts/sdk-update-version/main.go:84-126,128-154]()

## SDK Package Publishing

After version updates, SDK packages are manually published to language-specific registries. This step requires authentication credentials for each platform.

### Publishing Workflow

```mermaid
graph TB
    NodeSDK["Node.js SDK<br/>sdks/nodejs/"]
    CSharpSDK["C# SDK<br/>sdks/csharp/"]
    RustSDK["Rust SDK<br/>sdks/rust/"]
    
    NPM["npm Registry<br/>@google-cloud/agones-sdk"]
    NuGet["NuGet.org<br/>AgonesSDK"]
    CratesIO["crates.io<br/>agones"]
    
    NodeSDK -->|"make sdk-shell-node<br/>npm publish"| NPM
    CSharpSDK -->|"make sdk-publish-csharp"| NuGet
    RustSDK -->|"make sdk-publish-rust<br/>cargo publish"| CratesIO
```

### Node.js SDK Publishing

Published as `@google-cloud/agones-sdk` on npm. The package version is defined in [sdks/nodejs/package.json:29]():

```json
"version": "1.57.0-dev"
```

Publishing requires Google-internal process via `make sdk-shell-node`.

**Sources:** [sdks/nodejs/package.json:1-30](), [docs/governance/templates/release_issue.md:51-53]()

### C# SDK Publishing

Published as `AgonesSDK` on NuGet.org. Version is defined in two locations:
- [sdks/csharp/sdk/csharp-sdk.csproj:16]() (`<Version>1.57.0-dev</Version>`)
- [sdks/csharp/sdk/AgonesSDK.nuspec:5]() (`<version>1.57.0-dev</version>`)

Published via `make sdk-publish-csharp` which requires NuGet API key from the Agones account.

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:1-37](), [sdks/csharp/sdk/AgonesSDK.nuspec:1-25]()

### Rust SDK Publishing

Published as `agones` on crates.io. Version is defined in [sdks/rust/Cargo.toml:17]():

```toml
version = "1.57.0-dev"
```

Published via `make sdk-publish-rust` which executes:
1. `cargo login` for authentication
2. `cargo publish --dry-run` for validation
3. `cargo publish` for actual publishing

Requires crate's API token from crates.io account.

**Sources:** [sdks/rust/Cargo.toml:15-46](), [docs/governance/templates/release_issue.md:56]()

### Unity SDK Publishing

Unity packages are distributed via GitHub releases as `.tgz` files. The version is defined in [sdks/unity/package.json:3]():

```json
"version": "1.57.0-dev"
```

**Sources:** [sdks/unity/package.json:1-12]()

## Post-Build Release Phase

The post-build phase builds and publishes all release artifacts. It is executed via `make post-build-release VERSION={version}` which triggers [build/release/post_cloudbuild.yaml]().

### Post-Build Pipeline

```mermaid
graph TB
    Clone["Clone release-X.Y.Z<br/>Branch"]
    BuildDocker["Build make-docker<br/>Image"]
    BuildImages["Build All Images<br/>FULL_BUILD=1"]
    PushImages["Push to<br/>us-docker.pkg.dev/agones-images/release"]
    CreateBucket["Create GCS Bucket<br/>gs://PROJECT_ID-agones-releases"]
    ZipSDK["Zip SDK Server<br/>Binaries"]
    ZipCPP["Zip C++ Archives"]
    ZipInstall["Zip install.yaml"]
    UploadGCS["Upload to GCS"]
    PushChart["Push Helm Chart<br/>to gs://agones-chart"]
    
    Clone --> BuildDocker
    BuildDocker --> BuildImages
    BuildImages --> PushImages
    BuildImages --> CreateBucket
    CreateBucket --> ZipSDK
    ZipSDK --> ZipCPP
    ZipCPP --> ZipInstall
    ZipInstall --> UploadGCS
    PushImages --> PushChart
    UploadGCS --> PushChart
```

**Sources:** [build/release/post_cloudbuild.yaml:15-121]()

### Image Build and Push

All images are built with `FULL_BUILD=1` which enables:
- Rebuild of all Go packages (`-a` flag)
- Maximum compression of zip files (`-9` flag)
- Clearing of build caches

Images pushed to `us-docker.pkg.dev/agones-images/release`:
- `agones-controller:{version}`
- `agones-extensions:{version}`
- `agones-sdk:{version}` (with Linux amd64/arm64 and Windows variants)
- `agones-allocator:{version}`
- `agones-ping:{version}`
- `agones-processor:{version}`

Multi-architecture manifests are created using `docker buildx imagetools create`.

**Sources:** [build/release/post_cloudbuild.yaml:49-72](), [build/Makefile:156-161,275-285]()

### Artifact Storage

Release artifacts are uploaded to `gs://{PROJECT_ID}-agones-releases`:

| Artifact | File Name | Source |
|----------|-----------|--------|
| SDK Server binaries | `agonessdk-server-{version}.zip` | `cmd/sdk-server/bin/` |
| C++ SDK archives | `*.tar.gz` | `sdks/cpp/.archives/` |
| Installation manifests | `agones-install-{version}.zip` | Root directory |

**Sources:** [build/release/post_cloudbuild.yaml:75-100]()

### Helm Chart Publishing

The `push-chart` target uploads the Helm chart to `gs://agones-chart`:

```mermaid
graph TB
    Package["helm package<br/>install/helm/agones/<br/>--version X.Y.Z"]
    DownloadIndex["gsutil copy<br/>gs://agones-chart/index.yaml"]
    MergeIndex["helm repo index<br/>--merge index.yaml"]
    UploadChart["gsutil copy *.tgz<br/>to gs://agones-chart/"]
    UploadIndex["gsutil copy index.yaml<br/>to gs://agones-chart/"]
    
    Package --> DownloadIndex
    DownloadIndex --> MergeIndex
    MergeIndex --> UploadChart
    UploadChart --> UploadIndex
```

The chart is accessible via:
```
helm repo add agones https://agones.dev/chart/stable
helm install agones agones/agones --version {version}
```

**Sources:** [build/includes/release.mk:91-102](), [build/release/post_cloudbuild.yaml:102-113]()

## GitHub Release Creation

After post-build completes, a GitHub release is created manually using the template from [docs/governance/templates/release.md]().

### Release Metadata Generation

The release includes auto-generated information:

```mermaid
graph TB
    Template["Release Template<br/>docs/governance/templates/release.md"]
    Changelog["Extract from<br/>CHANGELOG.md"]
    ExampleImages["make release-example-image-markdown"]
    Artifacts["GCS Artifacts<br/>gs://PROJECT_ID-agones-releases"]
    
    GenerateNotes["GitHub Generate<br/>Release Notes"]
    
    Template --> DraftRelease["Draft GitHub Release"]
    Changelog --> DraftRelease
    ExampleImages --> DraftRelease
    GenerateNotes --> DraftRelease
    Artifacts --> AttachAssets["Attach Assets"]
    DraftRelease --> AttachAssets
    AttachAssets --> PublishRelease["Publish Release"]
```

Example images markdown is generated by iterating through example directories and calling `make echo-image-tag`:

```makefile
example-image-markdown.%:
    @cd $(agones_path)/examples/$* && \
    tag=$$(make -silent echo-image-tag) && \
    echo "- [$$tag](https://$$tag)"
```

**Sources:** [build/includes/release.mk:29-44](), [docs/governance/templates/release_issue.md:31-34,65-67]()

## Deprecated Image Tagging

After a release, images from the previous version are tagged as deprecated using `make tag-deprecated-images VERSION={version}`:

```mermaid
graph TB
    CurrentVersion["Current Version<br/>(e.g., 1.53.0)"]
    PrevScript["previousversion/main.go"]
    PrevVersion["Previous Version<br/>(e.g., 1.52.2)"]
    
    Images["agones-controller<br/>agones-extensions<br/>agones-sdk<br/>agones-allocator<br/>agones-ping<br/>agones-processor"]
    
    TagCmd["gcloud artifacts docker tags add<br/>SOURCE_IMAGE<br/>deprecated-public-image-VERSION"]
    
    CurrentVersion --> PrevScript
    PrevScript --> PrevVersion
    PrevVersion --> Images
    Images --> TagCmd
```

This tags previous version images with `deprecated-public-image-{version}` to indicate they are no longer actively maintained.

**Sources:** [build/includes/release.mk:119-133](), [docs/governance/templates/release_issue.md:60-61]()

## Post-Release Version Updates

After publishing the release, the `main` branch is updated to the next development version:

### For Minor Releases

```mermaid
graph LR
    Released["1.53.0<br/>(just released)"]
    NextDev["1.54.0-dev<br/>(next development)"]
    
    Released -->|"sdk-update-version<br/>release_stage=after"| NextDev
```

This increments the minor version and adds the `-dev` suffix.

**Sources:** [docs/governance/templates/release_issue.md:72-75]()

### Additional Post-Release Updates

Several other version references must be updated:

| File | Update | Purpose |
|------|--------|---------|
| `test/sdk/go/Makefile` | Set `release_version` to `{version}` | SDK Go test versioning |
| `test/upgrade/Makefile` | Increment `base_version` to `{version}+1` | Upgrade test baseline |
| `cloudbuild.yaml` | Increment `_BASE_VERSION` to `{version}+1` | CI/CD version baseline |
| `test/upgrade/versionMap.yaml` | Update `ReleaseVersion` and version mappings | Kubernetes version support matrix |

**Sources:** [docs/governance/templates/release_issue.md:76-86]()

## Release Artifacts Distribution

Final artifact distribution occurs through multiple channels:

```mermaid
graph TB
    Release["GitHub Release<br/>v1.53.0"]
    
    DockerImages["Docker Images<br/>us-docker.pkg.dev/agones-images/release"]
    HelmChart["Helm Chart<br/>gs://agones-chart"]
    NPMPackage["npm Package<br/>@google-cloud/agones-sdk"]
    NuGetPackage["NuGet Package<br/>AgonesSDK"]
    CratesPackage["crates.io Package<br/>agones"]
    ZipArtifacts["Zip Archives<br/>gs://PROJECT_ID-agones-releases"]
    
    Release --> DockerImages
    Release --> HelmChart
    Release --> NPMPackage
    Release --> NuGetPackage
    Release --> CratesPackage
    Release --> ZipArtifacts
    
    Users["End Users"]
    
    DockerImages --> Users
    HelmChart --> Users
    NPMPackage --> Developers["SDK Developers"]
    NuGetPackage --> Developers
    CratesPackage --> Developers
    ZipArtifacts --> Users
```

All artifacts are publicly accessible and do not require authentication to download.

**Sources:** [docs/governance/templates/release.md:15-32]()

## Site Configuration Updates

Website configuration must be synchronized during releases using `make site-config-update-version release_stage={minor|patch}`:

```mermaid
graph TB
    ConfigFile["site/config.toml"]
    
    DevParams["[params] dev_*<br/>Current K8s versions"]
    ProdParams["[params] production<br/>Previous K8s versions"]
    
    Script["site-config-update-version/main.go"]
    
    CopyValues["Copy dev_* values<br/>to production params"]
    UpdateVersions["Update supported_k8s<br/>k8s_api_version<br/>cluster versions"]
    
    ConfigFile --> DevParams
    ConfigFile --> ProdParams
    
    DevParams --> Script
    ProdParams --> Script
    
    Script --> CopyValues
    CopyValues --> UpdateVersions
    UpdateVersions --> ConfigFile
```

For minor releases, this copies all `dev_*` parameters to their production counterparts, ensuring the documentation reflects the newly released version's Kubernetes support.

**Sources:** [build/scripts/site-config-update-version/main.go:51-162](), [build/includes/website.mk:135-137]()

---

# Page: Release Workflow

# Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- cloudbuild.yaml
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/defaultfeaturegates.yaml
- pkg/util/runtime/features.go
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md
- site/content/en/docs/Guides/feature-stages.md
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes the complete workflow for releasing new versions of Agones, including minor releases (e.g., 1.53.0), patch releases (e.g., 1.52.1), and hotfixes. It covers the sequence of steps from branch creation through artifact publishing and documentation updates.

For information about the CI/CD pipeline that validates PRs and builds artifacts, see [Cloud Build Pipeline](#4.1). For details on version management across SDK packages, see [SDK Versioning and Synchronization](#7.1). For artifact distribution mechanisms, see [Artifact Publishing](#8.3).

## Release Types and Cadence

Agones follows a scheduled release cadence with three types of releases:

| Release Type | Frequency | Example | Branch Created From |
|-------------|-----------|---------|---------------------|
| Minor Release | Every 6 weeks | 1.53.0 → 1.54.0 | `main` branch |
| Patch Release | As needed | 1.53.0 → 1.53.1 | Tag of previous version |
| Hotfix | As needed | Determined by maintainers | Tag of affected version |

**Release Calendar**: Agones maintains a public release calendar at [Google Calendar](https://calendar.google.com/calendar/embed?src=google.com_828n8f18hfbtrs4vu4h1sks218%40group.calendar.google.com).

**Release Day**: All releases occur on Tuesdays to allow for issue resolution during the work week.

**Sources**: [docs/governance/release_process.md:3-11]()

## Release Management Workflow

```mermaid
graph TB
    subgraph "Pre-Release Phase"
        A["Create Release Issue<br/>(release_issue.md or<br/>patch_release_issue.md)"]
        B["Create Release Branch<br/>make create-minor-release-branch<br/>or create-patch-release-branch"]
        C["Update Versions<br/>make sdk-update-version<br/>release_stage=before"]
        D["Update Site Content<br/>- Add release blog post<br/>- Update supported versions<br/>- Update navbar"]
        E["Update Feature Gates<br/>test/upgrade/versionMap.yaml"]
        F["Run Pre-Build<br/>make pre-build-release"]
    end
    
    subgraph "Release Execution"
        G["Publish SDKs<br/>- Node.js (npm)<br/>- C# (NuGet)<br/>- Rust (crates.io)"]
        H["Run Post-Build<br/>make post-build-release"]
        I["Tag Deprecated Images<br/>make tag-deprecated-images"]
        J["Smoke Test<br/>make install-release"]
    end
    
    subgraph "Release Publishing"
        K["Create Draft Release<br/>GitHub Releases"]
        L["Attach Artifacts<br/>From GCS bucket"]
        M["Publish GitHub Release"]
        N["Announce Release<br/>- Mailing lists<br/>- Slack<br/>- Twitter"]
    end
    
    subgraph "Post-Release Phase"
        O["Update Main Branch<br/>make sdk-update-version<br/>release_stage=after"]
        P["Update Test Versions<br/>- test/sdk/go/Makefile<br/>- test/upgrade/Makefile<br/>- cloudbuild.yaml"]
        Q["Close Release Issue"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
```

**Sources**: [docs/governance/templates/release_issue.md:22-87](), [docs/governance/templates/patch_release_issue.md:24-93]()

## Branch Creation and Version Management

### Minor Release Branch Creation

The `create-minor-release-branch` target creates a new release branch based on `main`:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant GCloud as gcloud CLI
    participant Remote as GitHub Remote
    
    Dev->>Make: make create-minor-release-branch<br/>RELEASE_VERSION=1.54.0
    Make->>GCloud: gcloud config activate agones-images
    Make->>Remote: git remote update -p
    Make->>Remote: git fetch --all --tags
    Make->>Remote: git checkout -b release-1.54.0<br/>upstream/main
    Make->>Remote: git push -u upstream<br/>release-1.54.0
    Remote-->>Dev: Branch created
```

**Sources**: [build/includes/release.mk:56-68]()

### Patch Release Branch Creation

The `create-patch-release-branch` target creates a new release branch based on a previous version tag:

```
make create-patch-release-branch PREVIOUS_VERSION=1.53.0 PATCH_VERSION=1.53.1
```

This command:
1. Fetches the tag `v1.53.0` from upstream
2. Creates a new branch `release-1.53.1` from that tag
3. Pushes the new branch to upstream

**Sources**: [build/includes/release.mk:70-87]()

### Version Update Automation

The `sdk-update-version` script updates version numbers across multiple files:

| File Path | Updated Field | Format |
|-----------|---------------|--------|
| `build/Makefile` | `base_version` | `1.54.0` (no suffix) |
| `install/helm/agones/Chart.yaml` | `version`, `appVersion` | `1.54.0` or `1.54.0-dev` |
| `install/yaml/install.yaml` | Image tags | `1.54.0` or `1.54.0-dev` |
| `sdks/nodejs/package.json` | `version` | `"1.54.0"` or `"1.54.0-dev"` |
| `sdks/csharp/sdk/csharp-sdk.csproj` | `Version` | `1.54.0` or `1.54.0-dev` |
| `sdks/rust/Cargo.toml` | `version` | `1.54.0` or `1.54.0-dev` |

The script operates in three stages:

**Before Release** (`release_stage=before`):
- Strips `-dev` suffix from all version strings
- Example: `1.54.0-dev` → `1.54.0`

**After Release** (`release_stage=after`):
- Increments minor version by 1
- Adds `-dev` suffix (except for `build/Makefile`)
- Example: `1.54.0` → `1.55.0-dev`

**Patch Release** (`release_stage=patch`):
- Increments patch version by 1
- No suffix changes
- Example: `1.53.0` → `1.53.1`

**Sources**: [build/scripts/sdk-update-version/main.go:38-154](), [build/includes/website.mk:122-125]()

## Pre-Release Build Process

The `pre-build-release` target executes a Cloud Build job that:

1. **Validates Example Images**: Ensures all example images exist in the `agones-images/examples` repository
2. **Deploys Previous Version Documentation**: Deploys the website for the previous version

```mermaid
graph LR
    subgraph "pre_cloudbuild.yaml"
        A["Clone release-X.Y.Z branch"]
        B["Build make-docker image"]
        C["Pull/ensure build image"]
        D["Test examples on GAR<br/>make test-examples-on-gar"]
        E["Deploy previous site version<br/>make release-deploy-site"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

The `release-deploy-site` target uses the `previousversion` script to determine which version to deploy:

- For minor releases (e.g., 1.54.0): Deploys the latest patch of the previous minor (e.g., 1.53.2)
- For patch releases (e.g., 1.53.1): Deploys the previous patch (e.g., 1.53.0)

The script queries `gs://agones-chart/` to find the highest patch version using `gsutil ls`.

**Sources**: [build/release/pre_cloudbuild.yaml:15-96](), [build/includes/release.mk:105-109](), [build/scripts/previousversion/main.go:53-132]()

## SDK Publishing

SDK packages must be manually published before the post-build step:

### Node.js SDK Publishing

```bash
make sdk-shell-node
# Inside container: npm publish
```

**Registry**: `https://registry.npmjs.org/`
**Package**: `@google-cloud/agones-sdk`

### C# SDK Publishing

```bash
make sdk-publish-csharp
```

**Registry**: `https://www.nuget.org/`
**Package**: `AgonesSDK`
**Authentication**: Requires NuGet API Key

### Rust SDK Publishing

```bash
make sdk-publish-rust
```

**Registry**: `https://crates.io/`
**Package**: `agones`
**Authentication**: Requires crates.io API token

The Rust publishing process:
1. Executes `cargo login` for authentication
2. Runs `cargo publish --dry-run` to validate
3. If successful, runs `cargo publish`

**Sources**: [docs/governance/templates/release_issue.md:51-56]()

## Post-Release Build Process

The `post-build-release` target executes a Cloud Build job that:

1. **Builds All Images**: Creates production images with full build flags
2. **Pushes Images**: Publishes to `us-docker.pkg.dev/agones-images/release`
3. **Creates Artifacts**: Generates SDK binaries and installation archives
4. **Pushes Helm Chart**: Uploads chart to `gs://agones-chart/`

```mermaid
graph TB
    subgraph "post_cloudbuild.yaml"
        A["Clone release-X.Y.Z branch"]
        B["Build images<br/>make build<br/>VERSION=X.Y.Z<br/>FULL_BUILD=1"]
        C["Push images<br/>make push<br/>VERSION=X.Y.Z<br/>FULL_BUILD=1"]
        D["Create GCS bucket<br/>gs://PROJECT_ID-agones-releases"]
        E["Upload SDK binaries<br/>cmd/sdk-server/bin/*.zip"]
        F["Upload C++ SDK<br/>sdks/cpp/.archives/*.tar.gz"]
        G["Create install archive<br/>agones-install-X.Y.Z.zip"]
        H["Push Helm chart<br/>make push-chart"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    C --> H
```

The resulting artifacts are stored in:
- **Images**: `us-docker.pkg.dev/agones-images/release/agones-controller:X.Y.Z`
- **SDK Binaries**: `gs://PROJECT_ID-agones-releases/agonesdk-server-X.Y.Z.zip`
- **C++ SDK**: `gs://PROJECT_ID-agones-releases/agones-sdk-cpp-X.Y.Z.tar.gz`
- **Install Archive**: `gs://PROJECT_ID-agones-releases/agones-install-X.Y.Z.zip`
- **Helm Chart**: `gs://agones-chart/agones-X.Y.Z.tgz`

**Sources**: [build/release/post_cloudbuild.yaml:15-121](), [build/includes/release.mk:113-117]()

## Helm Chart Publishing

The `push-chart` target uploads the Helm chart to Google Cloud Storage:

1. **Builds Chart**: Creates packaged chart in `install/helm/bin/agones-X.Y.Z.tgz`
2. **Downloads Index**: Fetches current `index.yaml` from `gs://agones-chart/`
3. **Updates Index**: Merges new chart into index using `helm repo index`
4. **Uploads**: Pushes both chart and updated index to GCS

The index maintains metadata for all released versions:

```yaml
apiVersion: v1
entries:
  agones:
  - apiVersion: v2
    appVersion: 1.54.0
    created: "2024-01-30T..."
    digest: sha256:...
    name: agones
    urls:
    - https://agones.dev/chart/stable/agones-1.54.0.tgz
    version: 1.54.0
```

**Sources**: [build/includes/release.mk:91-102]()

## Image Deprecation Tagging

The `tag-deprecated-images` target marks images from the previous release as deprecated:

```bash
make tag-deprecated-images VERSION=1.54.0
```

This command:
1. Determines the previous version (e.g., 1.53.2 for minor release, 1.53.0 for patch)
2. For each image (`agones-controller`, `agones-extensions`, `agones-sdk`, `agones-allocator`, `agones-ping`, `agones-processor`)
3. Adds tag: `deprecated-public-image-<previous-version>`

Example:
```
us-docker.pkg.dev/agones-images/release/agones-controller:1.53.2
→ deprecated-public-image-1.53.2
```

**Sources**: [build/includes/release.mk:119-133]()

## Site Content Updates

### Release Blog Post

Create a new file `site/content/en/blog/releases/X.Y.Z.md`:

```markdown
---
title: "X.Y.Z - Release Title"
linkTitle: "X.Y.Z"
date: "YYYY-MM-DD"
---

This is the X.Y.Z release of Agones.

{Description of release}

Check the <a href="https://github.com/googleforgames/agones/tree/release-X.Y.Z">README</a>...

**Implemented enhancements:**
{From Full Changelog}

See <a href="https://github.com/googleforgames/agones/blob/release-X.Y.Z/CHANGELOG.md">CHANGELOG</a>...

Images available with this release:
{From make release-example-image-markdown}

Helm chart available with this release:
{Link to helm chart}
```

**Sources**: [docs/governance/templates/release.md:1-33](), [site/content/en/blog/releases/1.10.0.md:1-71]()

### Supported Versions Table

Update `site/content/en/docs/Installation/_index.md`:

```markdown
| Agones Version | Kubernetes Versions |
|----------------|---------------------|
| 1.54.0         | {{% k8s-version %}} |
| 1.53.0         | 1.32, 1.33, 1.34    |
| 1.52.0         | 1.32, 1.33          |
```

Replace the shortcode `{{% k8s-version %}}` with hardcoded versions for the previous release.

**Sources**: [docs/governance/templates/release_issue.md:38]()

### Navigation Dropdown

Add link to previous version's documentation in `site/layouts/partials/navbar.html`, then run:

```bash
make update-navbar-version FILENAME=site/layouts/partials/navbar.html
```

This removes the oldest version from the dropdown to maintain a fixed number of versions.

**Sources**: [docs/governance/templates/release_issue.md:41](), [build/includes/website.mk:140-143]()

### Configuration Updates

Update `site/config.toml` using:

```bash
make site-config-update-version release_stage=minor  # or release_stage=patch
```

For minor releases, this:
1. Copies `dev_*` parameters to production parameters
2. Increments `release_version` and `release_branch`

For patch releases, this only increments the patch number.

**Sources**: [build/scripts/site-config-update-version/main.go:51-233](), [docs/governance/templates/release_issue.md:42-45]()

### Feature Shortcode Cleanup

Remove expired feature shortcodes:

```bash
make feature-shortcode-update version=X.Y.Z
```

This removes `{{% feature expiryVersion="X.Y.Z" %}}` blocks from documentation, cleaning up features that have graduated.

**Sources**: [build/includes/website.mk:118-120](), [docs/governance/templates/release_issue.md:40]()

## Feature Gate Management

### Version Mapping

The `test/upgrade/versionMap.yaml` file maintains the mapping between Agones versions and their feature gates:

```yaml
agonesVersionFeatureGates:
  "1.54.0":
    alphaGates: ["PlayerAllocationFilter", "PlayerTracking", "WasmAutoscaler"]
    betaGates: ["CountsAndLists", "GKEAutopilotExtendedDurationPods", ...]
  "Dev":
    alphaGates: ["PlayerAllocationFilter", "PlayerTracking", "WasmAutoscaler"]
    betaGates: ["CountsAndLists", "GKEAutopilotExtendedDurationPods", ...]
```

During release:
1. Copy the `"Dev"` entry
2. Rename one copy to the release version
3. Keep one as `"Dev"` for ongoing development

**Sources**: [test/upgrade/versionMap.yaml:55-129](), [docs/governance/templates/release_issue.md:46-47]()

### Feature Gate Promotion

When promoting features between stages:

**Alpha → Beta**:
1. Update `pkg/util/runtime/features.go`: move from `false` to `true` in `featureDefaults`
2. Update `install/helm/agones/defaultfeaturegates.yaml`: `false` → `true`
3. Update `build/Makefile`: remove from `ALPHA_FEATURE_GATES`, add to `BETA_FEATURE_GATES`
4. Update `cloudbuild.yaml`: invert the feature in `featureWithGate`
5. Update `site/content/en/docs/Guides/feature-stages.md`: change stage to Beta
6. Update `test/upgrade/versionMap.yaml`: move from `alphaGates` to `betaGates`

**Beta → Stable**:
1. Remove feature gate checks from code
2. Update `site/content/en/docs/Guides/feature-stages.md`: mark as Stable
3. Remove from `BETA_FEATURE_GATES` in `build/Makefile`
4. Move to "Stable features" in `pkg/util/runtime/features.go` and `defaultfeaturegates.yaml`
5. Remove from `cloudbuild.yaml`

**Sources**: [pkg/util/runtime/features.go:106-146](), [site/content/en/docs/Guides/feature-stages.md:106-146]()

## Post-Release Main Branch Updates

After publishing the release, update the `main` branch:

```bash
make sdk-update-version release_stage=after version=X.Y.Z
```

This increments the minor version across all SDK files (e.g., 1.54.0 → 1.55.0-dev).

### Test Version Updates

Update test infrastructure versions:

| File | Field | New Value |
|------|-------|-----------|
| `test/sdk/go/Makefile` | `release_version` | X.Y.Z (current release) |
| `test/upgrade/Makefile` | `base_version` | X.Y+1.0 (next release) |
| `cloudbuild.yaml` | `_BASE_VERSION` | X.Y+1.0 (next release) |

After updating `test/sdk/go/Makefile`, build and push the test image:

```bash
make shell
gcloud config configurations activate agones-images
cd test/sdk/go/
make cloud-build
```

**Sources**: [docs/governance/templates/release_issue.md:72-86](), [test/sdk/go/Makefile:32](), [test/upgrade/Makefile:27](), [cloudbuild.yaml:446]()

## Release Checklist Execution

The complete release process follows these issue templates:

### Minor Release
Track progress using [docs/governance/templates/release_issue.md]():
- 21 prerequisite checks
- 45+ checklist items covering branch creation, version updates, SDK publishing, artifact uploading, and post-release updates

### Patch Release
Track progress using [docs/governance/templates/patch_release_issue.md]():
- 21 prerequisite checks  
- 35+ checklist items with conditional steps for patches

Both templates require:
- Editor access to `agones-images` project
- Write access to GitHub repository
- NuGet and npm publishing credentials
- Access to Agones Release Calendar

**Sources**: [docs/governance/templates/release_issue.md:10-87](), [docs/governance/templates/patch_release_issue.md:12-93]()

## Release Artifacts

Each release produces the following artifacts:

### Container Images

Published to `us-docker.pkg.dev/agones-images/release/`:
- `agones-controller:X.Y.Z`
- `agones-sdk:X.Y.Z`
- `agones-ping:X.Y.Z`
- `agones-allocator:X.Y.Z`
- `agones-extensions:X.Y.Z`
- `agones-processor:X.Y.Z` (optional)

### Example Images

Published to `us-docker.pkg.dev/agones-images/examples/`:
- `allocation-endpoint:X.Y.Z`
- `autoscaler-webhook:X.Y.Z`
- `cpp-simple:X.Y.Z`
- `crd-client:X.Y.Z`
- `nodejs-simple:X.Y.Z`
- `rust-simple:X.Y.Z`
- `simple-game-server:X.Y.Z`
- `supertuxkart:X.Y.Z`
- `unity-simple:X.Y.Z`
- `xonotic:X.Y.Z`

Generate markdown list with:
```bash
make release-example-image-markdown
```

**Sources**: [build/includes/release.mk:30-44]()

### SDK Packages

Published to language-specific registries:
- **npm**: `@google-cloud/agones-sdk@X.Y.Z`
- **NuGet**: `AgonesSDK X.Y.Z`
- **crates.io**: `agones X.Y.Z`

### Helm Chart

Published to:
- **Repository**: `gs://agones-chart/agones-X.Y.Z.tgz`
- **Index**: `gs://agones-chart/index.yaml`

Install command:
```bash
helm repo add agones https://agones.dev/chart/stable
helm install agones agones/agones --version X.Y.Z
```

### Binary Artifacts

Published to `gs://<PROJECT_ID>-agones-releases/`:
- `agonesdk-server-X.Y.Z.zip` (SDK server binaries for Linux, Windows, macOS)
- `agones-sdk-cpp-X.Y.Z.tar.gz` (C++ SDK source and binaries)
- `agones-install-X.Y.Z.zip` (Complete installation package)

**Sources**: [build/release/post_cloudbuild.yaml:85-100](), [docs/governance/templates/release.md:15-30]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md

</details>



This document describes how version numbers are managed across the Agones codebase, including the central version definition, version propagation to SDKs and deployment artifacts, and the automated tools that maintain version consistency during releases.

For information about the overall release process and workflow, see [#8.1](#8.1). For details on artifact publishing after version updates, see [#8.3](#8.3).

## Purpose and Scope

Agones uses a centralized versioning system where a single source of truth (`base_version` in `build/Makefile`) propagates to all SDK packages, Helm charts, Docker images, and documentation. This document covers:

- The semantic versioning scheme used
- Where versions are defined and stored
- How versions propagate to different artifacts
- Automated tools that update versions during releases
- The three release stages: `before`, `after`, and `patch`

## Version Scheme

Agones follows semantic versioning (`MAJOR.MINOR.PATCH`) with development builds appending a `-dev` suffix.

| Version Format | Description | Example |
|----------------|-------------|---------|
| `X.Y.Z` | Stable release version | `1.57.0` |
| `X.Y.Z-dev` | Development version | `1.57.0-dev` |
| `X.Y.Z-rc` | Release candidate | `1.10.0-rc` |

**Sources:** [build/Makefile:26-35](), [sdks/nodejs/package.json:29]()

## Central Version Definition

### build/Makefile base_version

The authoritative version source is the `base_version` variable in `build/Makefile`:

```makefile
base_version = 1.57.0
```

All build processes, SDK compilation, and image tagging derive from this value. The `VERSION` variable combines `base_version` with the git commit SHA for development builds:

```makefile
VERSION ?= $(base_version)-dev-$(shell git rev-parse --short=7 HEAD)
```

**Sources:** [build/Makefile:26-35](), [build/Makefile:111-116]()

## Version Distribution Architecture

```mermaid
graph TB
    BaseMakefile["build/Makefile<br/>base_version = 1.57.0"]
    
    subgraph "SDK Packages"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        CSharpNuspec["sdks/csharp/sdk/AgonesSDK.nuspec<br/>version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version: 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
        NodeLock["sdks/nodejs/package-lock.json<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Deployment Artifacts"
        HelmChart["install/helm/agones/Chart.yaml<br/>version: 1.57.0-dev<br/>appVersion: 1.57.0-dev"]
        HelmValues["install/helm/agones/values.yaml<br/>agones.image.tag: 1.57.0-dev"]
        InstallYAML["install/yaml/install.yaml<br/>chart: agones-1.57.0-dev"]
    end
    
    subgraph "Docker Images"
        Controller["controller_tag<br/>agones-controller:1.57.0-dev"]
        SDK["sidecar_tag<br/>agones-sdk:1.57.0-dev"]
        Allocator["allocator_tag<br/>agones-allocator:1.57.0-dev"]
        Extensions["extensions_tag<br/>agones-extensions:1.57.0-dev"]
        Ping["ping_tag<br/>agones-ping:1.57.0-dev"]
        Processor["processor_tag<br/>agones-processor:1.57.0-dev"]
    end
    
    subgraph "Update Script"
        UpdateScript["build/scripts/sdk-update-version/main.go<br/>updateFile function"]
    end
    
    BaseMakefile --> UpdateScript
    UpdateScript --> NodeJS
    UpdateScript --> CSharp
    UpdateScript --> CSharpNuspec
    UpdateScript --> Rust
    UpdateScript --> Unity
    UpdateScript --> NodeLock
    UpdateScript --> HelmChart
    UpdateScript --> HelmValues
    UpdateScript --> InstallYAML
    
    BaseMakefile --> Controller
    BaseMakefile --> SDK
    BaseMakefile --> Allocator
    BaseMakefile --> Extensions
    BaseMakefile --> Ping
    BaseMakefile --> Processor
```

**Sources:** [build/Makefile:111-116](), [build/scripts/sdk-update-version/main.go:48-60](), [install/helm/agones/Chart.yaml:17-19](), [install/helm/agones/values.yaml:323-324]()

## Version-Managed Files

The following table lists all files where versions are automatically updated:

| File Path | Version Field | Format |
|-----------|---------------|--------|
| `build/Makefile` | `base_version` | `X.Y.Z` |
| `install/helm/agones/Chart.yaml` | `version`, `appVersion` | `X.Y.Z-dev` |
| `install/yaml/install.yaml` | `chart` label | `agones-X.Y.Z-dev` |
| `install/helm/agones/values.yaml` | `agones.image.tag` | `X.Y.Z-dev` |
| `sdks/nodejs/package.json` | `"version"` | `"X.Y.Z-dev"` |
| `sdks/nodejs/package-lock.json` | `"version"` | `"X.Y.Z-dev"` |
| `sdks/unity/package.json` | `"version"` | `"X.Y.Z-dev"` |
| `sdks/csharp/sdk/AgonesSDK.nuspec` | `<version>` | `X.Y.Z-dev` |
| `sdks/csharp/sdk/csharp-sdk.csproj` | `<Version>` | `X.Y.Z-dev` |
| `sdks/rust/Cargo.toml` | `version` | `"X.Y.Z-dev"` |

**Sources:** [build/scripts/sdk-update-version/main.go:48-60]()

## Release Stage Version Management

Version updates follow three distinct stages during the release process: `before`, `after`, and `patch`.

```mermaid
stateDiagram-v2
    [*] --> Development: base_version = 1.57.0
    Development --> BeforeRelease: make sdk-update-version<br/>release_stage=before<br/>version=1.57.0
    BeforeRelease --> Released: Release 1.57.0
    Released --> AfterRelease: make sdk-update-version<br/>release_stage=after<br/>version=1.57.0
    AfterRelease --> Development: base_version = 1.58.0
    Released --> PatchBranch: make sdk-update-version<br/>release_stage=patch<br/>version=1.57.0
    PatchBranch --> PatchReleased: Release 1.57.1
    PatchReleased --> [*]
    
    note right of Development
        Files: 1.57.0-dev
        Build: 1.57.0-dev-abcdef1
    end note
    
    note right of BeforeRelease
        Files: 1.57.0 (no -dev)
        Build: 1.57.0
    end note
    
    note right of AfterRelease
        base_version: 1.58.0
        Files: 1.58.0-dev
    end note
    
    note right of PatchBranch
        base_version: 1.57.1
        Files: 1.57.1
    end note
```

### Stage 1: Before Release

Removes the `-dev` suffix from all version strings to prepare for a stable release.

**Command:**
```bash
make sdk-update-version release_stage=before version=1.57.0
```

**Transformations:**
- JSON files: `"1.57.0-dev"` → `"1.57.0"`
- Non-JSON files: `1.57.0-dev` → `1.57.0`

**Sources:** [build/scripts/sdk-update-version/main.go:84-92](), [build/includes/website.mk:122-125]()

### Stage 2: After Release

Increments the minor version and adds `-dev` suffix for continued development.

**Command:**
```bash
make sdk-update-version release_stage=after version=1.57.0
```

**Transformations:**
- `build/Makefile`: `1.57.0` → `1.58.0` (no `-dev`)
- Other files: `1.57.0` → `1.58.0-dev`

**Version increment logic:**
```go
func incrementVersionAfterRelease(version string) string {
    segments := strings.Split(version, ".")
    lastButOneSegment, _ := strconv.Atoi(segments[len(segments)-2])
    segments[len(segments)-2] = strconv.Itoa(lastButOneSegment + 1)
    return strings.Join(segments, ".")
}
```

**Sources:** [build/scripts/sdk-update-version/main.go:93-107](), [build/scripts/sdk-update-version/main.go:128-140](), [docs/governance/templates/release_issue.md:72-75]()

### Stage 3: Patch Release

Increments the patch version without touching minor version.

**Command:**
```bash
make sdk-update-version release_stage=patch version=1.57.0
```

**Transformations:**
- All files: `1.57.0` → `1.57.1`

**Version increment logic:**
```go
func incrementPatchVersion(version string) string {
    segments := strings.Split(version, ".")
    patchSegment, _ := strconv.Atoi(segments[len(segments)-1])
    segments[len(segments)-1] = strconv.Itoa(patchSegment + 1)
    return strings.Join(segments, ".")
}
```

**Sources:** [build/scripts/sdk-update-version/main.go:108-118](), [build/scripts/sdk-update-version/main.go:142-154](), [docs/governance/templates/patch_release_issue.md:36-38]()

## Automated Version Update Tools

### sdk-update-version Script

The primary version update tool is implemented in Go at [build/scripts/sdk-update-version/main.go]().

**Key Functions:**

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `updateFile(filename, version)` | Updates a single file based on release stage | [74-126]() |
| `incrementVersionAfterRelease(version)` | Increments minor version (X.Y.Z → X.(Y+1).Z) | [128-140]() |
| `incrementPatchVersion(version)` | Increments patch version (X.Y.Z → X.Y.(Z+1)) | [142-154]() |

**Regex Patterns:**

For JSON files (`.json` extension):
- Before stage: `"(\d+\.\d+\.\d+)-dev"` → `"$1"`
- After stage: `"1.57.0"` → `"1.58.0-dev"`
- Patch stage: `"1.57.0"` → `"1.57.1"`

For non-JSON files:
- Before stage: `(\d+\.\d+\.\d+)-dev` → `${1}`
- After stage: Special handling for `build/Makefile` (no `-dev`)

**Sources:** [build/scripts/sdk-update-version/main.go:74-126]()

### previousversion Script

Determines the previous release version for site deployment during releases.

**Logic Flow:**

```mermaid
flowchart TD
    Start["Input: current version<br/>(e.g., 1.53.0)"]
    CheckPatch{"Is patch == 0?"}
    MinorRelease["Minor Release Logic<br/>Find latest patch of<br/>previous minor version"]
    PatchRelease["Patch Release Logic<br/>Decrement patch by 1"]
    
    GsutilList["gsutil ls gs://agones-chart/<br/>agones-{major}.{minor-1}.*.tgz"]
    ParseOutput["getLatestVersionFromGsutil<br/>Parse versions from output"]
    FallbackZero["Fallback to .0 patch<br/>if gsutil fails"]
    DecrementPatch["Return {major}.{minor}.{patch-1}"]
    
    Start --> CheckPatch
    CheckPatch -->|Yes| MinorRelease
    CheckPatch -->|No| PatchRelease
    
    MinorRelease --> GsutilList
    GsutilList --> ParseOutput
    GsutilList -->|Error| FallbackZero
    ParseOutput --> Output
    FallbackZero --> Output
    
    PatchRelease --> DecrementPatch
    DecrementPatch --> Output["Output: previous version<br/>formatted as X-Y-Z<br/>(dashes, not dots)"]
```

**Key Functions:**

- `getPreviousVersion(v semver.Version, lister gcsLister)`: Determines previous version based on minor vs patch release
- `getLatestVersionFromGsutil(output string, major, minor uint64)`: Parses `gsutil ls` output to find highest patch version

**Example:**
- Input: `1.53.0` → Output: `1-52-2` (latest patch of 1.52.x)
- Input: `1.52.2` → Output: `1-52-1` (previous patch)

**Sources:** [build/scripts/previousversion/main.go:53-103](), [build/includes/release.mk:47-54]()

## Version Update Workflow

The following sequence shows how versions are updated during a minor release:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Makefile as build/Makefile
    participant UpdateScript as sdk-update-version
    participant Files as SDK/Helm Files
    participant Git as Git Repository
    participant CI as Cloud Build
    
    Note over Dev,Git: Stage 1: Before Release (release-1.57.0 branch)
    Dev->>Makefile: make sdk-update-version<br/>release_stage=before<br/>version=1.57.0
    Makefile->>UpdateScript: Execute with release_stage=before
    UpdateScript->>Files: Remove -dev suffix<br/>1.57.0-dev → 1.57.0
    Files-->>UpdateScript: Files updated
    Dev->>Git: Commit and push changes
    Dev->>Git: Create PR and merge
    
    Note over Dev,CI: Stage 2: SDK Publishing
    Dev->>CI: make sdk-shell-node (npm publish)
    Dev->>CI: make sdk-publish-csharp
    Dev->>CI: make sdk-publish-rust
    
    Note over Dev,CI: Stage 3: After Release (main branch)
    Dev->>Makefile: make sdk-update-version<br/>release_stage=after<br/>version=1.57.0
    Makefile->>UpdateScript: Execute with release_stage=after
    UpdateScript->>Makefile: base_version: 1.57.0 → 1.58.0
    UpdateScript->>Files: Increment and add -dev<br/>1.57.0 → 1.58.0-dev
    Files-->>UpdateScript: Files updated
    Dev->>Git: Commit and push changes
```

**Sources:** [docs/governance/templates/release_issue.md:30-75](), [build/includes/website.mk:122-125]()

## Version Usage in Build System

### Docker Image Tags

Image tags are constructed in `build/Makefile` using the `VERSION` variable:

```makefile
controller_tag = $(REGISTRY)/agones-controller:$(VERSION)
extensions_tag = $(REGISTRY)/agones-extensions:$(VERSION)
sidecar_tag = $(REGISTRY)/agones-sdk:$(VERSION)
allocator_tag = $(REGISTRY)/agones-allocator:$(VERSION)
ping_tag = $(REGISTRY)/agones-ping:$(VERSION)
processor_tag = $(REGISTRY)/agones-processor:$(VERSION)
```

For multi-architecture builds, architecture-specific tags are also created:

```makefile
controller_amd64_tag = $(controller_tag)-amd64
controller_arm64_tag = $(controller_tag)-arm64
```

**Sources:** [build/Makefile:111-135]()

### Helm Chart Versioning

The Helm chart version is managed in two files:

1. **Chart.yaml**: Defines both `version` and `appVersion`
   ```yaml
   apiVersion: v1
   appVersion: "1.57.0-dev"
   version: 1.57.0-dev
   name: agones
   ```

2. **values.yaml**: Specifies the image tag for deployed containers
   ```yaml
   agones:
     image:
       registry: us-docker.pkg.dev/agones-images/release
       tag: 1.57.0-dev
   ```

**Sources:** [install/helm/agones/Chart.yaml:17-19](), [install/helm/agones/values.yaml:323-324]()

### Build Release Flow

```mermaid
flowchart LR
    BaseVersion["base_version<br/>in Makefile"]
    
    subgraph "Pre-Build Release"
        CheckExamples["Validate example<br/>images exist"]
        DeploySite["Deploy previous<br/>version docs"]
    end
    
    subgraph "Post-Build Release"
        BuildImages["Build all images<br/>with VERSION tag"]
        PushImages["Push to<br/>release registry"]
        BuildChart["Package Helm chart<br/>with VERSION"]
        PushChart["Push to<br/>gs://agones-chart"]
        StoreArtifacts["Upload SDK zips<br/>to GCS"]
    end
    
    BaseVersion --> CheckExamples
    CheckExamples --> DeploySite
    DeploySite --> BuildImages
    BuildImages --> PushImages
    BuildImages --> BuildChart
    BuildChart --> PushChart
    BuildImages --> StoreArtifacts
```

**Cloud Build Substitutions:**
- `_VERSION`: The release version (e.g., `1.57.0`)
- `_BRANCH_NAME`: The release branch (e.g., `release-1.57.0`)

**Sources:** [build/release/pre_cloudbuild.yaml:14-96](), [build/release/post_cloudbuild.yaml:14-121](), [build/includes/release.mk:105-118]()

## Testing and Validation

### Unit Tests for Version Scripts

The version update scripts include comprehensive test coverage:

**sdk-update-version tests:**
- `TestIncrementVersionAfterRelease`: Validates minor version increment logic
- `TestIncrementPatchVersion`: Validates patch version increment logic  
- `TestUpdateFile`: Validates file content updates for all release stages

**previousversion tests:**
- `TestGetPreviousVersion`: Tests minor and patch release logic
- `TestGetLatestVersionFromGsutil`: Tests parsing of GCS bucket listings

**Sources:** [build/scripts/sdk-update-version/main_test.go:23-154](), [build/scripts/previousversion/main_test.go:34-145]()

### Version Consistency Checks

The `test-install-yaml` target verifies that generated install.yaml matches committed version:

```makefile
test-install-yaml:
    -mkdir -p /tmp/agones-install
    cp $(agones_path)/install/yaml/install.yaml /tmp/agones-install/install.yaml
    sort /tmp/agones-install/install.yaml > /tmp/agones-install/install.yaml.sorted
    $(MAKE) gen-install
    sort $(agones_path)/install/yaml/install.yaml > /tmp/agones-install/install.current.yaml.sorted
    diff -bB /tmp/result.sorted /tmp/generated.html.sorted
```

**Sources:** [build/Makefile:426-433]()

## Version Deployment Strategy

### Site Documentation Versioning

Each release deploys version-specific documentation to Google App Engine:

1. **Version format**: Dashes instead of dots (e.g., `1-57-0`)
2. **Service naming**: Previous minor version deployed during pre-build
3. **Implementation**: `previousversion` script determines version to deploy

```bash
make release-deploy-site VERSION=1.57.0
# Deploys documentation for service: 1-56-x (latest patch of 1.56)
```

**Sources:** [build/includes/release.mk:47-54](), [build/includes/website.mk:47-56]()

### Release Registry

All release images are pushed to a dedicated registry:

```makefile
release_registry = us-docker.pkg.dev/agones-images/release
```

Release artifacts are stored in GCS:
```bash
_STORAGE: gs://${PROJECT_ID}-agones-releases
```

**Sources:** [build/includes/release.mk:26-27](), [build/release/post_cloudbuild.yaml:118]()

## Summary

Agones version management follows a centralized, automated approach:

1. **Single source of truth**: `base_version` in `build/Makefile`
2. **Automated propagation**: `sdk-update-version` script updates all files
3. **Three-stage process**: `before`, `after`, `patch` release stages
4. **Semantic versioning**: MAJOR.MINOR.PATCH with `-dev` for development
5. **Testing**: Unit tests validate version increment logic
6. **Multi-artifact coordination**: SDKs, Helm charts, Docker images all stay synchronized

**Sources:** [build/Makefile:26-35](), [build/scripts/sdk-update-version/main.go](), [docs/governance/templates/release_issue.md](), [build/includes/release.mk]()

---

# Page: Artifact Publishing

# Artifact Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- cloudbuild.yaml
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/defaultfeaturegates.yaml
- pkg/util/runtime/features.go
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md
- site/content/en/docs/Guides/feature-stages.md
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes the artifact publishing process during an Agones release. It covers the types of artifacts produced, their publishing destinations, and the automated and manual steps required to publish a release.

For information about the overall release workflow and branch management, see [Release Workflow](#8.1). For version management across the codebase, see [Version Management](#8.2).

## Overview

Artifact publishing is the final stage of the Agones release process, responsible for distributing release artifacts to various public registries and repositories. This process ensures that users can install Agones and its SDKs through standard package managers and container registries.

The publishing process is split between automated Cloud Build pipelines and manual SDK publication steps that require authentication credentials for language-specific package registries.

## Published Artifacts

Agones releases produce four categories of artifacts:

| Artifact Type | Components | Destination |
|---------------|------------|-------------|
| **Docker Images** | agones-controller, agones-sdk, agones-allocator, agones-ping, agones-extensions, agones-processor | us-docker.pkg.dev/agones-images/release |
| **Helm Charts** | agones-{version}.tgz, index.yaml | gs://agones-chart |
| **SDK Packages** | Node.js (@google-cloud/agones-sdk), C# (AgonesSDK), Rust (agones) | npm, NuGet.org, crates.io |
| **Binary Artifacts** | SDK server binaries (.zip), C++ SDK archives (.tar.gz), install manifests | gs://agones-artifacts, gs://{PROJECT_ID}-agones-releases |

**Sources:** [docs/governance/templates/release.md:17-31](), [docs/governance/templates/release_issue.md:51-56](), [build/release/post_cloudbuild.yaml:84-100]()

## Publishing Destinations

```mermaid
graph TB
    subgraph "Container Registries"
        ReleaseReg["us-docker.pkg.dev/agones-images/release<br/>(Production Images)"]
        ExampleReg["us-docker.pkg.dev/agones-images/examples<br/>(Example Images)"]
        CIReg["us-docker.pkg.dev/{PROJECT_ID}/ci<br/>(CI/Development Images)"]
    end
    
    subgraph "Package Registries"
        NPM["npm<br/>@google-cloud/agones-sdk"]
        NuGet["NuGet.org<br/>AgonesSDK"]
        Crates["crates.io<br/>agones"]
    end
    
    subgraph "Cloud Storage"
        HelmBucket["gs://agones-chart<br/>(Helm Charts)"]
        ArtifactBucket["gs://agones-artifacts<br/>(CI Artifacts)"]
        ReleaseBucket["gs://{PROJECT_ID}-agones-releases<br/>(Release Binaries)"]
    end
    
    subgraph "Version Control"
        GitHub["GitHub Releases<br/>(Release Notes + Artifacts)"]
    end
    
    ReleaseReg --> |"Attached to"| GitHub
    HelmBucket --> |"Referenced in"| GitHub
    ReleaseBucket --> |"Attached to"| GitHub
```

**Sources:** [build/includes/release.mk:27](), [build/release/post_cloudbuild.yaml:69,118](), [cloudbuild.yaml:421,425,452]()

## Release Workflow

The artifact publishing process follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PreBuild as pre_cloudbuild.yaml
    participant Manual as Manual SDK Publishing
    participant PostBuild as post_cloudbuild.yaml
    participant Tag as Tag Deprecated
    participant GitHub as GitHub Release
    
    Note over Dev,GitHub: Release Branch Created
    
    Dev->>PreBuild: make pre-build-release VERSION={version}
    PreBuild->>PreBuild: Ensure example images exist
    PreBuild->>PreBuild: Deploy {version-1} docs site
    
    Note over Manual: Requires Credentials
    Dev->>Manual: make sdk-shell-node
    Manual->>NPM: Publish Node.js SDK
    Dev->>Manual: make sdk-publish-csharp
    Manual->>NuGet: Publish C# SDK
    Dev->>Manual: make sdk-publish-rust
    Manual->>Crates: Publish Rust SDK
    
    Dev->>PostBuild: make post-build-release VERSION={version}
    PostBuild->>PostBuild: Build all images (FULL_BUILD=1)
    PostBuild->>ReleaseReg: Push Docker images
    PostBuild->>ReleaseBucket: Upload SDK binaries
    PostBuild->>ReleaseBucket: Upload C++ archives
    PostBuild->>ReleaseBucket: Upload install.yaml
    PostBuild->>HelmBucket: Push Helm chart + index
    
    Dev->>Tag: make tag-deprecated-images VERSION={version}
    Tag->>ReleaseReg: Tag {version-1} as deprecated
    
    Dev->>GitHub: Attach artifacts from GCS
    Dev->>GitHub: Publish release
```

**Sources:** [docs/governance/templates/release_issue.md:27-67](), [build/includes/release.mk:105-132]()

## Docker Image Publishing

### Image Build Process

Docker images are built during the `post-build-release` step using Cloud Build. The process sets `FULL_BUILD=1` to ensure all images are built from scratch rather than using cached layers.

**Build Configuration:**
- Registry: `us-docker.pkg.dev/agones-images/release`
- Version: Explicitly set via `VERSION=${_VERSION}` substitution
- Build parallelization: `-j 1` (sequential to avoid resource contention)

```mermaid
graph LR
    subgraph "Build Phase"
        BuildMake["make build<br/>FULL_BUILD=1<br/>VERSION={version}"]
        BuildController["agones-controller"]
        BuildSDK["agones-sdk"]
        BuildAllocator["agones-allocator"]
        BuildPing["agones-ping"]
        BuildExtensions["agones-extensions"]
        BuildProcessor["agones-processor"]
    end
    
    subgraph "Push Phase"
        PushMake["make push<br/>REGISTRY=.../release<br/>VERSION={version}"]
    end
    
    subgraph "Registry"
        ReleaseReg["us-docker.pkg.dev/<br/>agones-images/release"]
    end
    
    BuildMake --> BuildController
    BuildMake --> BuildSDK
    BuildMake --> BuildAllocator
    BuildMake --> BuildPing
    BuildMake --> BuildExtensions
    BuildMake --> BuildProcessor
    
    BuildController --> PushMake
    BuildSDK --> PushMake
    BuildAllocator --> PushMake
    BuildPing --> PushMake
    BuildExtensions --> PushMake
    BuildProcessor --> PushMake
    
    PushMake --> ReleaseReg
```

**Sources:** [build/release/post_cloudbuild.yaml:51-72](), [cloudbuild.yaml:456-462]()

### Image Tagging Strategy

Images are tagged with the full semantic version (e.g., `1.56.0`). After a new release, the previous version's images are tagged with a `deprecated-public-image-{version}` label to indicate they are no longer actively maintained.

The `tag-deprecated-images` target automates this process:

```
previous_version=$(previousversion -version {VERSION})
for image in agones-controller agones-extensions agones-sdk agones-allocator agones-ping agones-processor; do
    gcloud artifacts docker tags add \
        ${release_registry}/${image}:${previous_version} \
        ${release_registry}/${image}:deprecated-public-image-${previous_version}
done
```

**Sources:** [build/includes/release.mk:119-132](), [docs/governance/templates/release_issue.md:60-61,74-75]()

## Helm Chart Publishing

Helm charts are published to a Google Cloud Storage bucket at `gs://agones-chart`. The publishing process maintains a Helm repository index that allows users to install Agones via `helm repo add`.

### Chart Build and Push

The `push-chart` target handles chart publication:

1. **Build Chart:** Generates the Helm chart package at `install/helm/bin/agones-{version}.tgz`
2. **Download Index:** Retrieves current `index.yaml` from GCS (if it exists)
3. **Merge Index:** Updates the index with the new chart version
4. **Upload:** Pushes both the chart archive and updated index to GCS

**Alternative: OCI Registry**

If the `CHARTS_REGISTRY` environment variable is set, charts are pushed to an OCI-compatible registry instead:

```bash
helm push ./install/helm/bin/*.* $(CHARTS_REGISTRY)
```

**Sources:** [build/includes/release.mk:89-102](), [build/release/post_cloudbuild.yaml:105-113]()

### Chart Installation

After publishing, users can install Agones using:

```bash
helm repo add agones https://agones.dev/chart/stable
helm install agones agones/agones --version {version}
```

**Sources:** [docs/governance/templates/release.md:29-32]()

## SDK Package Publishing

SDK packages require manual publication because they need authentication credentials for language-specific registries. This step occurs between `pre-build-release` and `post-build-release`.

```mermaid
graph TB
    subgraph "Node.js SDK"
        NodeShell["make sdk-shell-node"]
        NodeAuth["Google Internal Process"]
        NodePub["npm publish"]
        NPMReg["npm registry<br/>@google-cloud/agones-sdk"]
    end
    
    subgraph "C# SDK"
        CSharpPub["make sdk-publish-csharp"]
        CSharpAuth["NuGet API Key"]
        NuGetReg["NuGet.org<br/>AgonesSDK"]
    end
    
    subgraph "Rust SDK"
        RustPub["make sdk-publish-rust"]
        RustLogin["cargo login"]
        RustDryRun["cargo publish --dry-run"]
        RustActual["cargo publish"]
        CratesReg["crates.io<br/>agones"]
    end
    
    NodeShell --> NodeAuth
    NodeAuth --> NodePub
    NodePub --> NPMReg
    
    CSharpPub --> CSharpAuth
    CSharpAuth --> NuGetReg
    
    RustPub --> RustLogin
    RustLogin --> RustDryRun
    RustDryRun --> RustActual
    RustActual --> CratesReg
```

**Sources:** [docs/governance/templates/release_issue.md:51-56](), [docs/governance/templates/patch_release_issue.md:67-70]()

### Node.js SDK Publishing

**Target:** `make sdk-shell-node`

Provides an interactive shell for publishing the Node.js SDK. Publishing requires a Google-internal authentication process not documented in public repositories.

**Package:** `@google-cloud/agones-sdk` on npm

**Version Files:**
- [sdks/nodejs/package.json]()
- [sdks/nodejs/package-lock.json]()

### C# SDK Publishing

**Target:** `make sdk-publish-csharp`

Publishes the C# SDK to NuGet.org. Requires a NuGet API Key from the Agones account, which must be configured before running.

**Package:** `AgonesSDK` on NuGet.org

**Version Files:**
- [sdks/csharp/sdk/AgonesSDK.nuspec]()
- [sdks/csharp/sdk/csharp-sdk.csproj]()

### Rust SDK Publishing

**Target:** `make sdk-publish-rust`

Publishes the Rust SDK to crates.io. The process includes:
1. `cargo login` for authentication (requires crates.io API token)
2. `cargo publish --dry-run` for validation
3. `cargo publish` for actual publication

**Package:** `agones` on crates.io

**Version Files:**
- [sdks/rust/Cargo.toml]()

**Sources:** [build/scripts/sdk-update-version/main.go:48-59]()

## Binary Artifact Publishing

Binary artifacts are published to Google Cloud Storage during both CI builds and release builds.

### CI Artifact Publishing

During the CI pipeline, SDK server binaries and C++ SDK archives are uploaded to `gs://agones-artifacts`:

**SDK Server Binaries:**
- Location: `cmd/sdk-server/bin/*.zip`
- Destination: `gs://agones-artifacts/sdk-server`

**C++ SDK Archives:**
- Location: `sdks/cpp/.archives/*.tar.gz`
- Destination: `gs://agones-artifacts/cpp-sdk`

**Sources:** [cloudbuild.yaml:418-425]()

### Release Artifact Publishing

During `post-build-release`, artifacts are uploaded to `gs://{PROJECT_ID}-agones-releases`:

**Artifacts:**
1. SDK server binaries (`.zip`)
2. C++ SDK archives (`.tar.gz`)
3. Installation bundle (`agones-install-{version}.zip`)

The installation bundle contains:
- `README.md`
- `install/` directory (YAML manifests)
- `LICENSE`

```mermaid
graph LR
    subgraph "Artifact Sources"
        SDKBin["cmd/sdk-server/bin/<br/>*.zip"]
        CPPArchive["sdks/cpp/.archives/<br/>*.tar.gz"]
        InstallFiles["README.md<br/>install/<br/>LICENSE"]
    end
    
    subgraph "Processing"
        ZipInstall["zip agones-install-<br/>{version}.zip"]
    end
    
    subgraph "Destination"
        ReleaseBucket["gs://{PROJECT_ID}-<br/>agones-releases"]
    end
    
    SDKBin --> ReleaseBucket
    CPPArchive --> ReleaseBucket
    InstallFiles --> ZipInstall
    ZipInstall --> ReleaseBucket
```

**Sources:** [build/release/post_cloudbuild.yaml:84-100]()

### GitHub Release Attachments

After Cloud Build completes, developers manually attach artifacts from GCS to the GitHub release:

```bash
# Download from GCS
gsutil cp gs://{PROJECT_ID}-agones-releases/{version}/* .

# Attach via GitHub web interface or gh CLI
```

**Sources:** [docs/governance/templates/release_issue.md:65-67]()

## Version Management

Version numbers are updated at three points in the release cycle:

| Stage | Action | Files Updated |
|-------|--------|---------------|
| **Before Release** | Remove `-dev` suffix | All SDK and install manifests |
| **After Release** | Increment minor, add `-dev` | All SDK and install manifests |
| **Patch Release** | Increment patch | All SDK and install manifests |

The `sdk-update-version` script automates version updates:

**Usage:**
```bash
make sdk-update-version release_stage=before version={version}
make sdk-update-version release_stage=after version={version}
make sdk-update-version release_stage=patch version={previous_version}
```

**Updated Files:**
- `build/Makefile` (only incremented for `after`, no `-dev` suffix)
- `install/helm/agones/Chart.yaml`
- `install/yaml/install.yaml`
- `install/helm/agones/values.yaml`
- `sdks/nodejs/package.json`
- `sdks/nodejs/package-lock.json`
- `sdks/unity/package.json`
- `sdks/csharp/sdk/AgonesSDK.nuspec`
- `sdks/csharp/sdk/csharp-sdk.csproj`
- `sdks/rust/Cargo.toml`

**Version Increment Logic:**

For `after` stage (e.g., `1.56.0` → `1.57.0`):
```go
segments := strings.Split(version, ".")
lastButOneSegment, _ := strconv.Atoi(segments[len(segments)-2])
segments[len(segments)-2] = strconv.Itoa(lastButOneSegment + 1)
```

For `patch` stage (e.g., `1.56.0` → `1.56.1`):
```go
segments := strings.Split(version, ".")
patchSegment, _ := strconv.Atoi(segments[len(segments)-1])
segments[len(segments)-1] = strconv.Itoa(patchSegment + 1)
```

**Sources:** [build/scripts/sdk-update-version/main.go:38-126](), [docs/governance/templates/release_issue.md:30,73-75]()

## Previous Version Detection

The `previousversion` utility determines which version's documentation to deploy during `pre-build-release`. It parses semantic versions and queries the Helm chart bucket to find the latest patch release.

**Logic:**

For minor releases (e.g., `1.53.0`):
1. Query `gs://agones-chart/agones-1.52.*.tgz`
2. Parse all matching versions
3. Return highest patch version (e.g., `1.52.2`)
4. Fallback to `.0` if no patches found

For patch releases (e.g., `1.52.2`):
1. Simply decrement patch number (e.g., `1.52.1`)

```go
// getPreviousVersion in build/scripts/previousversion/main.go:77-103
if v.Patch == 0 {
    // Minor release - find latest patch of previous minor
    prevMinor := v.Minor - 1
    prefix := fmt.Sprintf("gs://agones-chart/agones-%d.%d.", v.Major, prevMinor)
    output, err := lister.List(prefix)
    prevVersion = getLatestVersionFromGsutil(output, v.Major, prevMinor)
} else {
    // Patch release - just decrement patch
    prevVersion = semver.Version{Major: v.Major, Minor: v.Minor, Patch: v.Patch - 1}
}
```

**Sources:** [build/scripts/previousversion/main.go:53-103](), [build/includes/release.mk:47-54]()

## Smoke Testing

After publishing, a smoke test verifies the release:

**Target:** `make install-release`

**Steps:**
1. View current Helm releases
2. Uninstall existing `agones-system` namespace
3. Fetch latest Agones version from Helm repository
4. Verify the new version matches expected release
5. Install `agones-system` namespace
6. List all pods in `agones-system`

This ensures the published Helm chart and Docker images are accessible and installable.

**Sources:** [docs/governance/templates/release_issue.md:64](), [docs/governance/templates/patch_release_issue.md:79]()

## Release Checklist Integration

The artifact publishing process integrates with the release issue checklist workflow:

**Pre-Build Tasks:**
- Ensure example images exist at `us-docker.pkg.dev/agones-images/examples`
- Deploy previous version's documentation

**Manual SDK Publishing:**
- Publish Node.js SDK to npm
- Publish C# SDK to NuGet
- Publish Rust SDK to crates.io

**Post-Build Tasks:**
- Build and push all Docker images
- Upload binary artifacts to GCS
- Push Helm chart and update index

**Finalization:**
- Tag deprecated images
- Attach GCS artifacts to GitHub release
- Publish GitHub release
- Send announcements

**Sources:** [docs/governance/templates/release_issue.md:22-87](), [docs/governance/templates/patch_release_issue.md:24-93]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/allocator/main.go
- cmd/allocator/main_test.go
- cmd/allocator/metrics.go
- pkg/apis/allocation/v1/gameserverallocation.go
- pkg/apis/allocation/v1/gameserverallocation_test.go
- pkg/apis/allocation/v1/zz_generated.deepcopy.go
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/gameserverallocations/allocation_cache_test.go
- pkg/gameserverallocations/allocator.go
- pkg/gameserverallocations/allocator_test.go
- pkg/gameserverallocations/controller.go
- pkg/gameserverallocations/controller_test.go
- pkg/gameserverallocations/find_test.go
- test/e2e/allocator_test.go
- test/e2e/fleetautoscaler_test.go
- test/e2e/gameserverallocation_test.go

</details>



This page covers advanced Agones features that extend the basic Fleet and GameServer management capabilities. These features enable sophisticated allocation strategies, custom autoscaling policies, and fine-grained resource tracking. For basic Fleet management, see [Fleet Management](#6.2). For fundamental autoscaling concepts, see [Fleet Autoscaling](#6.4).

The advanced topics covered here include:

- **Counters and Lists**: Track custom integer counters and string lists on GameServers for allocation filtering and capacity-based autoscaling
- **Player Tracking**: Manage player capacity and allocate GameServers based on available player slots
- **WebAssembly Autoscaling**: Implement custom autoscaling logic using Wasm modules loaded at runtime
- **Scheduled Autoscaling**: Scale Fleets based on time schedules and chain multiple autoscaling policies together

---

## Counters and Lists

The Counters and Lists feature (controlled by the `FeatureCountsAndLists` feature gate) allows GameServers to track custom metrics that can be used for both allocation and autoscaling decisions. Counters are integer values with capacity limits, while Lists are sets of string values with maximum lengths.

### Counter and List Data Model

```mermaid
graph TB
    subgraph "GameServer Status"
        Counters["Counters<br/>map[string]CounterStatus"]
        Lists["Lists<br/>map[string]ListStatus"]
    end
    
    subgraph "CounterStatus"
        CounterCount["Count: int64<br/>(current value)"]
        CounterCapacity["Capacity: int64<br/>(max value)"]
    end
    
    subgraph "ListStatus"
        ListValues["Values: []string<br/>(current items)"]
        ListCapacity["Capacity: int64<br/>(max items)"]
    end
    
    Counters --> CounterCount
    Counters --> CounterCapacity
    Lists --> ListValues
    Lists --> ListCapacity
    
    subgraph "Example: GameServer Template"
        ExampleCounters["counters:<br/>  players:<br/>    count: 7<br/>    capacity: 10<br/>  sessions:<br/>    count: 0<br/>    capacity: 5"]
        ExampleLists["lists:<br/>  rooms:<br/>    values: ['lobby', 'arena']<br/>    capacity: 10"]
    end
```

**Sources**: [pkg/apis/agones/v1/gameserver.go](), [test/e2e/fleetautoscaler_test.go:904-914]()

### Allocation with Counters and Lists

GameServerAllocations can select GameServers based on Counter and List values and perform actions to modify them during allocation.

**Allocation Flow with Counter Actions**:

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant Allocator as gameserverallocations.Allocator
    participant Finder as findGameServerForAllocation
    participant GS as GameServer
    
    Client->>Allocator: GameServerAllocation<br/>Counters: {players: {action: Increment, amount: 2}}
    Allocator->>Finder: Find matching GameServer<br/>with Counter selectors
    
    Note over Finder: Filter by CounterSelector:<br/>- players.minCount<br/>- players.maxCount<br/>- players.minAvailable<br/>- players.maxAvailable
    
    Finder->>GS: Get GameServer with<br/>counters.players: {count: 7, capacity: 10}
    Finder-->>Allocator: Selected GameServer
    
    Allocator->>Allocator: applyAllocationToGameServer<br/>CounterActions.Increment(2)
    
    Note over Allocator: Validate:<br/>count + amount <= capacity<br/>7 + 2 <= 10 ✓
    
    Allocator->>GS: Update GameServer<br/>counters.players.count = 9<br/>state = Allocated
    
    Allocator-->>Client: AllocationResponse<br/>Counters: {players: {count: 9}}
```

**Sources**: [pkg/gameserverallocations/allocator.go:652-683](), [pkg/apis/allocation/v1/gameserverallocation.go:258-317](), [test/e2e/gameserverallocation_test.go:549-635]()

**Counter Selector Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `key` | string | Counter name (e.g., "players", "sessions") |
| `minCount` | int64 | Minimum current count |
| `maxCount` | int64 | Maximum current count |
| `minAvailable` | int64 | Minimum available capacity (capacity - count) |
| `maxAvailable` | int64 | Maximum available capacity (capacity - count) |

**Counter Actions**:

| Action | Description | Validation |
|--------|-------------|------------|
| `Increment` | Increase count by amount | `count + amount <= capacity` |
| `Decrement` | Decrease count by amount | `count - amount >= 0` |
| `SetToAmount` | Set count to specific value | `amount <= capacity && amount >= 0` |

**Sources**: [pkg/apis/allocation/v1/gameserverallocation.go:258-317]()

### Fleet Autoscaling with Counters and Lists

FleetAutoscalers can scale based on aggregate Counter and List values across all GameServers in a Fleet.

**Counter-based Autoscaling Policy Flow**:

```mermaid
graph TB
    subgraph "FleetAutoscaler Spec"
        Policy["Policy.Type = Counter"]
        CounterPolicy["CounterPolicy"]
        Key["Key: 'players'"]
        BufferSize["BufferSize: 10 or '10%'"]
        MinCapacity["MinCapacity: 5"]
        MaxCapacity["MaxCapacity: 100"]
    end
    
    Policy --> CounterPolicy
    CounterPolicy --> Key
    CounterPolicy --> BufferSize
    CounterPolicy --> MinCapacity
    CounterPolicy --> MaxCapacity
    
    subgraph "Fleet Status"
        GSList["GameServer 1: count=7, capacity=10<br/>GameServer 2: count=5, capacity=10<br/>GameServer 3: count=8, capacity=10"]
    end
    
    subgraph "Computation in applyCounterPolicy"
        AggCount["AggregateCount = 20<br/>(7 + 5 + 8)"]
        AggCapacity["AggregateCapacity = 30<br/>(10 + 10 + 10)"]
        AggAvailable["AggregateAvailable = 10<br/>(30 - 20)"]
        Compare["BufferSize: 10<br/>Available: 10<br/>Match → No Scale"]
    end
    
    GSList --> AggCount
    GSList --> AggCapacity
    AggCount --> AggAvailable
    AggCapacity --> AggAvailable
    AggAvailable --> Compare
    
    CounterPolicy --> AggCount
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:654-745](), [test/e2e/fleetautoscaler_test.go:894-1162]()

**Counter Policy Calculation**:

The controller aggregates Counter values across all GameServers in the Fleet, then applies the buffer policy:

1. **Aggregate Counters**: Sum `count` and `capacity` for the specified counter key across all GameServers
2. **Calculate Available**: `AggregateAvailable = AggregateCapacity - AggregateCount`
3. **Determine Buffer**: Parse `BufferSize` as integer or percentage of `AggregateCount`
4. **Compute Desired Replicas**: Scale to maintain buffer between available and allocated

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:654-745]()

**List Policy** works similarly but counts the number of values in Lists instead:

```mermaid
graph LR
    GS1["GS1: rooms=['lobby','arena']<br/>Count=2, Capacity=10"]
    GS2["GS2: rooms=['deathmatch']<br/>Count=1, Capacity=10"]
    GS3["GS3: rooms=[]<br/>Count=0, Capacity=10"]
    
    Aggregate["AggregateCount = 3<br/>AggregateCapacity = 30<br/>AggregateAvailable = 27"]
    
    GS1 --> Aggregate
    GS2 --> Aggregate
    GS3 --> Aggregate
    
    Policy["ListPolicy:<br/>Key: 'rooms'<br/>BufferSize: 5"]
    
    Policy --> Aggregate
    
    Result["Available: 27<br/>BufferSize: 5<br/>No scaling needed"]
    
    Aggregate --> Result
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:747-833](), [test/e2e/fleetautoscaler_test.go:1164-1326]()

---

## Player Tracking

The Player Tracking feature (controlled by the `FeaturePlayerAllocationFilter` feature gate) provides built-in player capacity management. This is a specialized version of the Counters feature focused specifically on tracking connected players.

### Player Capacity Model

```mermaid
graph TB
    subgraph "GameServer.Spec"
        PlayerSpec["Players:<br/>  InitialCapacity: int64"]
    end
    
    subgraph "GameServer.Status"
        PlayerStatus["Players:<br/>  Count: int64<br/>  Capacity: int64<br/>  IDs: []string"]
    end
    
    subgraph "SDK Methods"
        Alpha["SDK.Alpha()"]
        PlayerConnect["PlayerConnect(playerID)"]
        PlayerDisconnect["PlayerDisconnect(playerID)"]
        SetCapacity["SetPlayerCapacity(count)"]
        GetCapacity["GetPlayerCapacity()"]
        GetCount["GetPlayerCount()"]
        IsConnected["IsPlayerConnected(playerID)"]
        GetPlayers["GetConnectedPlayers()"]
    end
    
    PlayerSpec --> PlayerStatus
    
    Alpha --> PlayerConnect
    Alpha --> PlayerDisconnect
    Alpha --> SetCapacity
    Alpha --> GetCapacity
    Alpha --> GetCount
    Alpha --> IsConnected
    Alpha --> GetPlayers
    
    PlayerConnect -->|Updates| PlayerStatus
    PlayerDisconnect -->|Updates| PlayerStatus
    SetCapacity -->|Updates| PlayerStatus
```

**Sources**: [pkg/apis/agones/v1/gameserver.go](), [test/e2e/allocator_test.go:66-77]()

### Player-based Allocation

Allocations can filter GameServers based on player capacity:

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant Allocator as Allocator
    participant GS1 as GameServer 1<br/>(Capacity: 10, Count: 2)
    participant GS2 as GameServer 2<br/>(Capacity: 10, Count: 9)
    
    Client->>Allocator: GameServerAllocation<br/>Selectors[0].Players:<br/>  MinAvailable: 5<br/>  MaxAvailable: 10
    
    Note over Allocator: Filter GameServers by<br/>Available = Capacity - Count
    
    Allocator->>GS1: Check: Available = 10 - 2 = 8<br/>8 >= 5 && 8 <= 10 ✓
    Allocator->>GS2: Check: Available = 10 - 9 = 1<br/>1 >= 5 ✗
    
    Allocator->>GS1: Allocate GameServer 1
    Allocator-->>Client: AllocationResponse<br/>GameServerName: gs1<br/>Players: {count: 2, capacity: 10}
```

**Sources**: [test/e2e/allocator_test.go:111-145](), [pkg/gameserverallocations/find.go:93-134]()

**PlayerSelector Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `minAvailable` | int64 | Minimum available player slots (capacity - count) |
| `maxAvailable` | int64 | Maximum available player slots (capacity - count) |

**Re-allocation of Allocated GameServers**:

Player tracking enables re-allocating already-allocated GameServers based on available capacity:

```mermaid
graph TB
    AllocateReady["1. Initial Allocation:<br/>State = Ready → Allocated<br/>Players: {count: 0, capacity: 10}"]
    
    PlayersJoin["2. Players Connect via SDK:<br/>PlayerConnect('player1')<br/>PlayerConnect('player2')<br/>Players: {count: 2, capacity: 10}"]
    
    ReAllocate["3. Re-allocation Request:<br/>GameServerState = Allocated<br/>Players.MinAvailable = 5<br/>Players.MaxAvailable = 10"]
    
    Match["4. Match Found:<br/>Available = 10 - 2 = 8<br/>8 >= 5 && 8 <= 10 ✓<br/>Allocate same GameServer"]
    
    AllocateReady --> PlayersJoin
    PlayersJoin --> ReAllocate
    ReAllocate --> Match
```

**Sources**: [test/e2e/allocator_test.go:111-145](), [test/e2e/gameserverallocation_test.go:115-133]()

---

## WebAssembly Autoscaling

The Wasm Autoscaling feature (controlled by the `FeatureWasmAutoscaler` feature gate) allows custom autoscaling logic to be implemented in WebAssembly modules that are loaded and executed at runtime by the FleetAutoscaler controller.

### Wasm Autoscaling Architecture

```mermaid
graph TB
    subgraph "FleetAutoscaler Resource"
        WasmPolicy["Policy:<br/>  Type: Wasm<br/>  Wasm:<br/>    From.URL.URL: 'http://...module.wasm'<br/>    Function: 'autoscale'<br/>    Hash: 'sha256:...'<br/>    Config: {key: value}"]
    end
    
    subgraph "FleetAutoscaler Controller"
        SyncThread["syncFleetAutoscaler"]
        FasState["fasState.wasmPlugin<br/>(cached per FleetAutoscaler)"]
    end
    
    subgraph "Wasm Module Lifecycle"
        Download["1. HTTP GET module<br/>from URL.URL<br/>(first sync only)"]
        Validate["2. Validate Hash<br/>(if provided)"]
        Load["3. extism.NewPlugin<br/>(manifest with config)"]
        Cache["4. Store in fasState"]
    end
    
    subgraph "Autoscaling Execution"
        BuildRequest["5. Build FleetAutoscaleReview:<br/>  Request.Name = fleet.Name<br/>  Request.Status = fleet.Status<br/>  Request.Annotations = fleet.Annotations"]
        Marshal["6. json.Marshal(review)"]
        CallWasm["7. plugin.CallWithContext<br/>(ctx, function, jsonBytes)"]
        Unmarshal["8. json.Unmarshal response"]
        ScaleDecision["9. If Response.Scale:<br/>  return Response.Replicas"]
    end
    
    WasmPolicy --> SyncThread
    SyncThread --> FasState
    
    FasState -->|if nil| Download
    Download --> Validate
    Validate --> Load
    Load --> Cache
    Cache --> FasState
    
    FasState -->|exists| BuildRequest
    BuildRequest --> Marshal
    Marshal --> CallWasm
    CallWasm --> Unmarshal
    Unmarshal --> ScaleDecision
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:97-195](), [pkg/fleetautoscalers/controller.go:64-88]()

### Wasm Module Interface

The Wasm module must export a function that accepts a `FleetAutoscaleReview` JSON request and returns a modified `FleetAutoscaleReview` JSON response.

**Request Structure** (sent to Wasm function):

```json
{
  "request": {
    "uid": "unique-id",
    "name": "fleet-name",
    "namespace": "default",
    "status": {
      "replicas": 10,
      "readyReplicas": 8,
      "allocatedReplicas": 5,
      "reservedReplicas": 0
    },
    "annotations": {
      "custom-key": "custom-value"
    },
    "labels": {
      "fleet-label": "value"
    }
  },
  "response": null
}
```

**Response Structure** (returned by Wasm function):

```json
{
  "request": { ... },
  "response": {
    "uid": "unique-id",
    "scale": true,
    "replicas": 15
  }
}
```

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:433-468](), [pkg/fleetautoscalers/fleetautoscalers.go:157-194]()

### Wasm Policy Configuration

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `from.url.url` | string | Yes | HTTP/HTTPS URL to download the Wasm module |
| `function` | string | Yes | Name of the exported Wasm function to call |
| `hash` | string | No | SHA-256 hash of the module for integrity validation |
| `config` | map[string]string | No | Configuration key-value pairs passed to the Wasm module |

**URL Configuration** also supports service references (similar to webhook policy) and CA bundle for HTTPS:

- `from.url.service`: Service reference for in-cluster Wasm module hosting
- `from.url.caBundle`: PEM-encoded CA certificate for HTTPS validation

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:235-246](), [pkg/fleetautoscalers/fleetautoscalers.go:112-155]()

### Plugin Lifecycle and Caching

The Wasm plugin is loaded once per FleetAutoscaler and cached in the `fasState` structure:

```mermaid
graph TB
    FasCreated["FleetAutoscaler Created<br/>addFasThread()"]
    
    NewThread["fasThread created:<br/>- context with cancel<br/>- fasState empty<br/>- generation tracked"]
    
    FirstSync["First syncFleetAutoscaler"]
    
    PluginNil{"fasState.wasmPlugin<br/>== nil?"}
    
    LoadPlugin["applyWasmPolicy:<br/>1. GET URL<br/>2. Validate hash<br/>3. extism.NewPlugin<br/>4. Store in fasState"]
    
    UsePlugin["Use cached plugin:<br/>plugin.CallWithContext"]
    
    FasUpdated["FleetAutoscaler Updated<br/>updateFasThread()"]
    
    GenChanged{"Generation<br/>changed?"}
    
    CloseOld["Close old plugin:<br/>plugin.Close(ctx)"]
    
    FasDeleted["FleetAutoscaler Deleted<br/>deleteFasThread()"]
    
    Cleanup["Cancel context<br/>Close plugin<br/>Close http client"]
    
    FasCreated --> NewThread
    NewThread --> FirstSync
    FirstSync --> PluginNil
    
    PluginNil -->|Yes| LoadPlugin
    PluginNil -->|No| UsePlugin
    LoadPlugin --> UsePlugin
    
    UsePlugin --> FasUpdated
    FasUpdated --> GenChanged
    
    GenChanged -->|Yes| CloseOld
    GenChanged -->|No| UsePlugin
    CloseOld --> LoadPlugin
    
    FasUpdated --> FasDeleted
    FasDeleted --> Cleanup
```

**Sources**: [pkg/fleetautoscalers/controller.go:64-88](), [pkg/fleetautoscalers/controller.go:160-176]()

---

## Scheduled Autoscaling

Scheduled autoscaling enables time-based scaling decisions using cron expressions and policy chains. This allows Fleets to scale predictively based on known traffic patterns.

### Schedule Policy

The Schedule policy uses cron expressions to activate different autoscaling policies at specific times:

```mermaid
graph TB
    subgraph "Schedule Policy Configuration"
        SchedulePolicy["Policy:<br/>  Type: Schedule<br/>  Schedule:<br/>    Between: {...}<br/>    ActivePeriod: {...}"]
        
        Between["Between:<br/>  - Start: '0 9 * * 1-5'<br/>    End: '0 17 * * 1-5'<br/>    Policy: {Buffer: ...}"]
        
        ActivePeriod["ActivePeriod:<br/>  - Schedule: '0 */2 * * *'<br/>    Duration: 1h<br/>    Policy: {Buffer: ...}"]
    end
    
    SchedulePolicy --> Between
    SchedulePolicy --> ActivePeriod
    
    subgraph "Evaluation in applySchedulePolicy"
        ParseCron["1. Parse cron expressions<br/>cron.ParseStandard()"]
        
        CheckBetween["2. Check Between entries:<br/>  - Parse start cron<br/>  - Find last start time<br/>  - Parse end cron<br/>  - Find last end time<br/>  - If start > end: ACTIVE"]
        
        CheckActive["3. Check ActivePeriod entries:<br/>  - Parse schedule cron<br/>  - Find last activation<br/>  - Calculate end = last + duration<br/>  - If now <= end: ACTIVE"]
        
        ApplyFirst["4. Apply first active policy<br/>(Buffer/Counter/List/etc)"]
    end
    
    Between --> ParseCron
    ActivePeriod --> ParseCron
    ParseCron --> CheckBetween
    CheckBetween --> CheckActive
    CheckActive --> ApplyFirst
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:835-960](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:163-180]()

### Schedule Policy Types

**Between Schedule**:

Defines a policy that is active when the current time is between the most recent occurrences of two cron expressions:

| Field | Type | Description |
|-------|------|-------------|
| `start` | string | Cron expression for period start (e.g., "0 9 * * 1-5" = weekdays at 9 AM) |
| `end` | string | Cron expression for period end (e.g., "0 17 * * 1-5" = weekdays at 5 PM) |
| `policy` | FleetAutoscalerPolicy | Policy to apply during this period (Buffer, Counter, List, etc.) |

**Active Period Schedule**:

Defines a policy that is active for a fixed duration after each occurrence of a cron schedule:

| Field | Type | Description |
|-------|------|-------------|
| `schedule` | string | Cron expression for activation times (e.g., "0 */2 * * *" = every 2 hours) |
| `duration` | Duration | How long the policy remains active after each activation (e.g., "1h") |
| `policy` | FleetAutoscalerPolicy | Policy to apply during active periods |

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:163-180]()

### Schedule Evaluation Logic

```mermaid
sequenceDiagram
    participant FAS as FleetAutoscaler Sync
    participant Eval as applySchedulePolicy
    participant Cron as cron.Parser
    participant Clock as time.Now()
    
    FAS->>Eval: schedulePolicy, currentTime
    
    Note over Eval: Process Between schedules
    
    loop For each Between entry
        Eval->>Cron: Parse start cron
        Cron-->>Eval: startSchedule
        Eval->>Eval: Find last occurrence before now
        
        Eval->>Cron: Parse end cron
        Cron-->>Eval: endSchedule
        Eval->>Eval: Find last occurrence before now
        
        alt lastStart > lastEnd
            Note over Eval: Currently in active period
            Eval->>Eval: Apply entry.Policy
            Eval-->>FAS: Return replicas, limited, nil
        end
    end
    
    Note over Eval: Process ActivePeriod schedules
    
    loop For each ActivePeriod entry
        Eval->>Cron: Parse schedule cron
        Cron-->>Eval: activationSchedule
        Eval->>Eval: Find last occurrence before now
        
        Eval->>Eval: Calculate end = last + duration
        
        alt now <= end
            Note over Eval: Still within active period
            Eval->>Eval: Apply entry.Policy
            Eval-->>FAS: Return replicas, limited, nil
        end
    end
    
    Note over Eval: No active schedule found
    Eval-->>FAS: Return 0, false, InactiveScheduleError
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:835-960]()

### Chain Policy

The Chain policy allows multiple policies to be evaluated in sequence with different priorities. The first active policy (that doesn't error) is used:

```mermaid
graph TB
    subgraph "Chain Policy Configuration"
        ChainPolicy["Policy:<br/>  Type: Chain<br/>  Chain:<br/>    Entries: [...]"]
        
        Entry1["[0] Priority: 1<br/>  Type: Schedule<br/>  Schedule: {...}"]
        
        Entry2["[1] Priority: 2<br/>  Type: Counter<br/>  Counter: {...}"]
        
        Entry3["[2] Priority: 3<br/>  Type: Buffer<br/>  Buffer: {...}"]
    end
    
    ChainPolicy --> Entry1
    ChainPolicy --> Entry2
    ChainPolicy --> Entry3
    
    subgraph "Evaluation in applyChainPolicy"
        Sort["1. Sort entries by priority<br/>(ascending)"]
        
        Iterate["2. For each entry:"]
        
        Compute["3. computeDesiredFleetSize<br/>(entry.Type, entry.Policy)"]
        
        CheckError{"4. Error?"}
        
        InactiveErr{"5. InactiveScheduleError?"}
        
        UseEntry["6. Use this entry's result<br/>Update Status.LastAppliedPolicy"]
        
        NextEntry["7. Try next entry"]
        
        AllInactive["8. All entries inactive<br/>Return InactiveScheduleError"]
    end
    
    Entry1 --> Sort
    Entry2 --> Sort
    Entry3 --> Sort
    
    Sort --> Iterate
    Iterate --> Compute
    Compute --> CheckError
    
    CheckError -->|No| UseEntry
    CheckError -->|Yes| InactiveErr
    
    InactiveErr -->|Yes| NextEntry
    InactiveErr -->|No| UseEntry
    
    NextEntry --> Iterate
    NextEntry --> AllInactive
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:962-1025](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:182-197]()

**Chain Entry Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `priority` | int32 | Evaluation order (lower = higher priority, evaluated first) |
| `type` | FleetAutoscalerPolicyType | Policy type (Buffer, Counter, List, Schedule, Webhook, Wasm) |
| `buffer` / `counter` / ... | *Policy | The policy configuration for this entry |

**Chain Evaluation Strategy**:

1. **Sort by Priority**: Entries are sorted by ascending priority value
2. **Sequential Evaluation**: Policies are evaluated in priority order
3. **First Success Wins**: The first policy that doesn't return an error is used
4. **Skip Inactive Schedules**: `InactiveScheduleError` from Schedule policies is ignored, allowing fallback to next entry
5. **Track Applied Policy**: `Status.LastAppliedPolicy` records which chain entry was actually used

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:962-1025]()

### Practical Use Cases

**Time-of-Day Scaling**:

```yaml
policy:
  type: Schedule
  schedule:
    between:
      - start: "0 9 * * 1-5"    # Weekdays 9 AM
        end: "0 17 * * 1-5"     # Weekdays 5 PM
        policy:
          type: Buffer
          buffer:
            bufferSize: 20      # High capacity during business hours
            maxReplicas: 100
      - start: "0 17 * * 1-5"   # Weekdays 5 PM
        end: "0 9 * * 1-5"      # Weekdays 9 AM
        policy:
          type: Buffer
          buffer:
            bufferSize: 5       # Low capacity overnight
            maxReplicas: 20
```

**Event-Based Scaling with Fallback**:

```yaml
policy:
  type: Chain
  chain:
    entries:
      - priority: 1
        type: Schedule
        schedule:
          activePeriod:
            - schedule: "0 20 * * 6"  # Saturdays at 8 PM
              duration: 4h            # For 4 hours
              policy:
                type: Buffer
                buffer:
                  bufferSize: 50      # High capacity for events
                  maxReplicas: 200
      - priority: 2
        type: Counter               # Default to player-based scaling
        counter:
          key: "players"
          bufferSize: 10
          maxReplicas: 100
```

**Sources**: [test/e2e/fleetautoscaler_test.go:1328-1666](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:182-197]()

---

## Summary

The advanced features covered in this page enable sophisticated game server management:

- **Counters and Lists**: Track custom metrics on GameServers for fine-grained allocation and capacity-based autoscaling
- **Player Tracking**: Built-in player capacity management with allocation filtering and SDK integration
- **WebAssembly Autoscaling**: Custom autoscaling logic in Wasm modules, loaded dynamically without controller restarts
- **Scheduled Autoscaling**: Time-based scaling with cron expressions and policy chaining for predictable traffic patterns

These features are gated by feature flags and can be enabled independently:
- `CountsAndLists`: Enables Counters and Lists
- `PlayerAllocationFilter`: Enables Player Tracking
- `WasmAutoscaler`: Enables WebAssembly autoscaling policies
- `FleetAutoscaleRequestMetaData`: Includes Fleet annotations/labels in webhook and Wasm requests

For configuration examples and validation rules, see [FleetAutoscaler Reference](#10.2) and [GameServerAllocation Reference](#10.1).

**Sources**: [pkg/util/runtime/features.go](), [pkg/apis/autoscaling/v1/fleetautoscaler.go](), [pkg/apis/allocation/v1/gameserverallocation.go]()

---

# Page: Counters and Lists

# Counters and Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleetautoscaler_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



This document describes the Counters and Lists feature for tracking custom metrics on GameServers and using them in allocation and autoscaling. This is a Beta feature enabled by the `CountsAndLists` feature flag.

For information about player tracking specifically, see [Player Tracking](#9.2). For general Fleet autoscaling concepts, see [Fleet Autoscaling](#6.4).

## Overview

Counters and Lists provide generic tracking capabilities on GameServers:

- **Counters**: Int64 counters that can be incremented and decremented by set amounts. Useful for tracking rooms, sessions, or other numeric values.
- **Lists**: Ordered lists of values that can be appended to and removed from. Useful for tracking player IDs, room names, or other discrete items.

Both features support:
- Capacity limits (with defaults of 1000)
- Initial values set at GameServer creation time
- SDK operations for runtime updates
- Integration with GameServerAllocation selectors
- Fleet autoscaling policies
- Fleet priority-based scale-down logic

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:86-103]()
- [site/content/en/docs/Reference/fleetautoscaler.md:57-130]()
- [examples/gameserver.yaml:98-114]()

## GameServer Configuration

### Counter Definition

Counters are defined in the `spec.counters` field of a GameServer. Each counter requires a unique key and can optionally specify initial `count` and `capacity` values.

```yaml
counters:
  rooms:
    count: 1       # Initial value (optional, defaults to 0)
    capacity: 100  # Maximum capacity (optional, defaults to 1000)
  sessions:
    count: 0
    capacity: 5
```

**Capacity Limits**: Setting capacity to `max(int64)` may lead to issues and is not recommended. The default capacity of 1000 is suitable for most use cases.

**Sources:**
- [examples/gameserver.yaml:102-106]()
- [site/content/en/docs/Reference/gameserver.md:90-94]()

### List Definition

Lists are defined in the `spec.lists` field of a GameServer. Each list requires a unique key, optional initial `values`, and optional `capacity`.

```yaml
lists:
  players:
    capacity: 10     # Maximum number of items (optional, defaults to 1000)
  rooms:
    capacity: 333
    values:          # Initial values (optional)
      - room1
      - room2
      - room3
```

Keys can be reused between counters and lists (e.g., both can have a key named `rooms`), as they are tracked in separate namespaces.

**Sources:**
- [examples/gameserver.yaml:107-114]()
- [site/content/en/docs/Reference/gameserver.md:94-102]()

### SDK Operations

The SDK Server exposes methods for updating counters and lists at runtime:

| Counter Methods | List Methods |
|----------------|--------------|
| `UpdateCounter(key, amount)` | `AppendListValue(key, value)` |
| `GetCounter(key)` | `DeleteListValue(key, value)` |
| | `GetList(key)` |

These operations update the `GameServer.Status.Counters` and `GameServer.Status.Lists` fields through the SDK Server's worker queue.

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:154-155]()
- [pkg/sdkserver/sdkserver.go:648-676]()

## Fleet Priorities

### Priority-Based Scale Down

Fleets can define priority rules to determine which GameServers to keep during scale-down operations. Priorities are evaluated in order, with position 0 having highest priority.

```yaml
apiVersion: agones.dev/v1
kind: Fleet
spec:
  priorities:
    - type: Counter
      key: rooms
      order: Ascending   # Smaller available capacity removed first
    - type: List
      key: players
      order: Descending  # Larger available capacity removed first
```

**Order Options:**
- `Ascending`: GameServers with smaller available capacity are removed first (default)
- `Descending`: GameServers with larger available capacity are removed first

**Available Capacity** is calculated as: `capacity - count` for Counters, and `capacity - length` for Lists.

**Sources:**
- [examples/fleet.yaml:67-73]()
- [site/content/en/docs/Reference/fleet.md:141-146]()

### Scale Down Logic Flow

```mermaid
graph TB
    ScaleDown["Fleet Scale Down Triggered"]
    GetPriorities["Read Fleet.Spec.Priorities"]
    SortGS["Sort GameServers by Priority Rules"]
    CalcCapacity["Calculate Available Capacity<br/>Counter: capacity - count<br/>List: capacity - length"]
    ApplyOrder["Apply Order (Asc/Desc)"]
    SelectGS["Select GameServers to Delete"]
    
    ScaleDown --> GetPriorities
    GetPriorities --> SortGS
    SortGS --> CalcCapacity
    CalcCapacity --> ApplyOrder
    ApplyOrder --> SelectGS
    
    style ScaleDown fill:#e1f5ff
    style SelectGS fill:#e8f5e9
```

**Sources:**
- [examples/fleet.yaml:62-73]()
- [pkg/fleets/controller.go]() (fleet controller implementation)

## FleetAutoscaler Integration

### Counter-Based Autoscaling

Counter policies maintain a buffer of available capacity across the Fleet. The autoscaler adjusts replica count to ensure sufficient aggregate capacity minus aggregate count.

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
spec:
  fleetName: fleet-example
  policy:
    type: Counter
    counter:
      key: rooms                    # Counter name (required)
      bufferSize: 5                 # Absolute or percentage (e.g., "5%")
      minCapacity: 10               # Minimum aggregate capacity
      maxCapacity: 100              # Maximum aggregate capacity (required)
```

**Scaling Logic:**
- **Aggregate Count**: Sum of `count` values across all GameServers in Fleet
- **Aggregate Capacity**: Sum of `capacity` values across all GameServers in Fleet
- **Available Capacity**: `AggregateCapacity - AggregateCount`
- **Desired Replicas**: Adjusted to maintain `bufferSize` of available capacity

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:69-94]()
- [examples/counterfleetautoscaler.yaml]()

### List-Based Autoscaling

List policies maintain a buffer based on list length and capacity. The logic mirrors counter policies but uses list item counts.

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
spec:
  fleetName: fleet-example
  policy:
    type: List
    list:
      key: players                  # List name (required)
      bufferSize: 5                 # Absolute or percentage (e.g., "5%")
      minCapacity: 10               # Minimum aggregate capacity
      maxCapacity: 100              # Maximum aggregate capacity (required)
```

**Scaling Logic:**
- **Aggregate Length**: Sum of list lengths across all GameServers in Fleet
- **Aggregate Capacity**: Sum of `capacity` values across all GameServers in Fleet
- **Available Capacity**: `AggregateCapacity - AggregateLength`
- **Desired Replicas**: Adjusted to maintain `bufferSize` of available capacity

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:104-130]()
- [examples/listfleetautoscaler.yaml]()

### BufferSize Calculation

| BufferSize Type | Calculation | Example |
|----------------|-------------|---------|
| Absolute integer | Direct value | `bufferSize: 5` → 5 units |
| Percentage | `ceil(AggregateCapacity * percentage / 100)` | `bufferSize: "20%"` with 50 capacity → 10 units |

When using percentage format:
- `minCapacity` is required and must be greater than 0
- The percentage is applied to the aggregate capacity, not current replicas

**Sources:**
- [site/content/en/docs/Reference/fleetautoscaler.md:83-93, 118-129]()

## Implementation Architecture

### Autoscaling Code Path

```mermaid
graph TB
    Sync["Controller.syncFleetAutoscaler<br/>[controller.go:307]"]
    GetFleet["Retrieve Fleet from Lister"]
    ComputeDesired["computeDesiredFleetSize<br/>[fleetautoscalers.go:60]"]
    PolicySwitch["Switch on Policy.Type"]
    
    CounterPolicy["applyCounterOrListPolicyWrapper<br/>[fleetautoscalers.go:400]"]
    ListPolicy["applyCounterOrListPolicyWrapper<br/>[fleetautoscalers.go:400]"]
    ApplyPolicy["applyCounterOrListPolicy<br/>[fleetautoscalers.go:416]"]
    
    ListGameServers["gameServerNamespacedLister.List<br/>with Fleet label selector"]
    AggregateMetrics["Aggregate Counts/Capacities<br/>across all GameServers"]
    CalcReplicas["Calculate Desired Replicas<br/>based on BufferSize"]
    ApplyLimits["Apply MinCapacity/MaxCapacity limits"]
    
    ScaleFleet["scaleFleet<br/>Update Fleet.Spec.Replicas"]
    UpdateStatus["updateStatus<br/>Update FleetAutoscaler.Status"]
    
    Sync --> GetFleet
    GetFleet --> ComputeDesired
    ComputeDesired --> PolicySwitch
    PolicySwitch -->|"Type: Counter"| CounterPolicy
    PolicySwitch -->|"Type: List"| ListPolicy
    CounterPolicy --> ApplyPolicy
    ListPolicy --> ApplyPolicy
    
    ApplyPolicy --> ListGameServers
    ListGameServers --> AggregateMetrics
    AggregateMetrics --> CalcReplicas
    CalcReplicas --> ApplyLimits
    ApplyLimits --> ScaleFleet
    ScaleFleet --> UpdateStatus
    
    style ComputeDesired fill:#e1f5ff
    style ApplyPolicy fill:#e8f5e9
    style ScaleFleet fill:#ffe1e1
```

**Sources:**
- [pkg/fleetautoscalers/controller.go:307-387]()
- [pkg/fleetautoscalers/fleetautoscalers.go:60-95, 400-420]()

### Counter/List Policy Implementation

The `applyCounterOrListPolicy` function implements the core autoscaling logic:

**Key Steps:**
1. List all GameServers in the Fleet namespace with Fleet label selector
2. Filter GameServers by state (Ready, Reserved, Allocated)
3. Aggregate counter counts/capacities or list lengths/capacities
4. Calculate available capacity: `aggregateCapacity - aggregateCountOrLength`
5. Determine desired replicas based on `bufferSize`:
   - If `bufferSize` is absolute: Scale to maintain exact buffer
   - If `bufferSize` is percentage: Scale to maintain percentage of capacity
6. Apply `minCapacity` and `maxCapacity` constraints
7. Return desired replicas and whether scaling is limited

**Sources:**
- [pkg/fleetautoscalers/fleetautoscalers.go:416-590]()

### Per-Node Counter Tracking

For distributed scheduling strategies, the controller tracks counters per node:

```mermaid
graph LR
    Controller["FleetAutoscaler Controller"]
    PerNodeCounter["gameservers.PerNodeCounter<br/>[controller.go:109]"]
    Counts["map[string]NodeCount"]
    
    Controller -->|"Passes to"| PerNodeCounter
    PerNodeCounter -->|"Returns"| Counts
    
    Counts -->|"Used in"| ApplyPolicy["applyCounterOrListPolicy"]
```

The `PerNodeCounter` aggregates counter values by node, which is used for certain autoscaling calculations.

**Sources:**
- [pkg/fleetautoscalers/controller.go:109, 139, 363]()
- [pkg/gameservers/pernodecounter.go]()

## Data Structures

### CounterPolicy

```go
type CounterPolicy struct {
    Key         string               // Counter name
    BufferSize  intstr.IntOrString   // Absolute or percentage
    MinCapacity int64                // Minimum aggregate capacity
    MaxCapacity int64                // Maximum aggregate capacity
}
```

**Validation Rules:**
- `key` must not be empty
- `bufferSize` must be > 0
- If `bufferSize` is percentage, `minCapacity` must be > 0
- `maxCapacity` must be >= `minCapacity`
- `maxCapacity` must be >= `bufferSize` (when absolute)

**Sources:**
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:187-202]()

### ListPolicy

```go
type ListPolicy struct {
    Key         string               // List name
    BufferSize  intstr.IntOrString   // Absolute or percentage
    MinCapacity int64                // Minimum aggregate capacity
    MaxCapacity int64                // Maximum aggregate capacity
}
```

**Validation Rules:**
- Same as `CounterPolicy`

**Sources:**
- [pkg/apis/autoscaling/v1/fleetautoscaler.go:204-219]()

## Testing

### E2E Test Coverage

The test suite includes comprehensive scenarios for counter and list autoscaling:

**Counter Autoscaler Tests** (`TestCounterAutoscaler`):
- Scale down with absolute buffer size
- Scale down with percentage buffer size
- Scale up with absolute buffer size
- Scale up with percentage buffer size
- MinCapacity enforcement
- MaxCapacity enforcement

**List Autoscaler Tests** (`TestListAutoscaler`):
- Scale down with absolute buffer size
- Scale down with percentage buffer size
- Scale up with absolute buffer size
- Scale up with percentage buffer size
- MinCapacity enforcement
- MaxCapacity enforcement

**Sources:**
- [test/e2e/fleetautoscaler_test.go:894-1430]()

### Test Patterns

Each test follows this pattern:

1. Create Fleet with Counter/List configuration on GameServer template
2. Create FleetAutoscaler with Counter/List policy
3. Wait for initial scaling to complete
4. Allocate GameServers to trigger count/length changes
5. Verify Fleet scales to maintain buffer
6. Update Counter/List values via SDK
7. Verify autoscaler adjusts replicas accordingly

**Sources:**
- [test/e2e/fleetautoscaler_test.go:894-1082, 1084-1272]()

## Usage Patterns

### Room-Based Scaling

Track available rooms across a Fleet and scale to maintain capacity:

```yaml
# GameServer template
spec:
  counters:
    rooms:
      count: 0
      capacity: 10

# FleetAutoscaler
spec:
  policy:
    type: Counter
    counter:
      key: rooms
      bufferSize: 5      # Always have 5 rooms available
      maxCapacity: 100
```

**Sources:**
- [test/e2e/fleetautoscaler_test.go:905-914]()

### Player List Management

Track player lists and scale to maintain capacity for new players:

```yaml
# GameServer template
spec:
  lists:
    players:
      capacity: 10
      values: []

# FleetAutoscaler
spec:
  policy:
    type: List
    list:
      key: players
      bufferSize: "20%"  # Keep 20% capacity available
      minCapacity: 10
      maxCapacity: 100
```

**Sources:**
- [test/e2e/fleetautoscaler_test.go:1096-1103]()

### Combined with Fleet Priorities

Use counters/lists for both autoscaling and scale-down priority:

```yaml
apiVersion: agones.dev/v1
kind: Fleet
spec:
  priorities:
    - type: Counter
      key: rooms
      order: Ascending  # Remove GameServers with fewer rooms first
  template:
    spec:
      counters:
        rooms:
          count: 0
          capacity: 10
---
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
spec:
  policy:
    type: Counter
    counter:
      key: rooms
      bufferSize: 5
```

This configuration ensures:
- Autoscaler maintains 5 available rooms
- During scale-down, GameServers with the most available capacity are preserved

**Sources:**
- [examples/fleet.yaml:67-73, 101-104]()
- [site/content/en/docs/Reference/fleet.md:141-146]()

---

# Page: Player Tracking

# Player Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/sdk.mk
- cmd/sdk-server/main.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



## Purpose and Scope

Player Tracking is an Alpha feature in Agones that enables game servers to track and manage player capacity and connected player IDs. This feature allows game servers to maintain an accurate count of connected players and enforce capacity limits, which can be used for matchmaking, allocation decisions, and server lifecycle management.

This document covers the player tracking functionality available through the SDK. For information about generic tracking features using counters and lists, see [Counters and Lists](#9.1). For allocation strategies based on player counts, see [GameServer Allocation](#6.3).

## Feature Status

Player Tracking is currently in **Alpha** stage and must be explicitly enabled via the `PlayerTracking` feature gate. This feature is disabled by default.

**Feature Gate**: `PlayerTracking=true`

**API Stability**: Alpha APIs are subject to change and may be removed or modified in future releases without notice.

Sources: [site/content/en/docs/Reference/gameserver.md:78-85](), [pkg/sdkserver/sdkserver.go:273-280]()

## GameServer Configuration

### Initial Player Capacity

Player capacity can be configured in the GameServer specification using the `players.initialCapacity` field:

```yaml
apiVersion: "agones.dev/v1"
kind: GameServer
metadata:
  name: "game-server-example"
spec:
  # [Stage:Alpha]
  # [FeatureFlag:PlayerTracking]
  players:
    # Set this GameServer's initial player capacity
    initialCapacity: 10
  # ... rest of GameServer spec
```

If not specified, the player capacity defaults to 0. The capacity can be updated at runtime using the SDK's `SetPlayerCapacity` method.

Sources: [site/content/en/docs/Reference/gameserver.md:78-85](), [examples/gameserver.yaml:90-96]()

## SDK Methods

The Player Tracking feature provides the following SDK methods across all supported SDK implementations:

### SetPlayerCapacity

Sets the maximum number of players that can connect to the game server.

```go
SetPlayerCapacity(capacity int64) error
```

**Parameters**:
- `capacity`: Maximum number of players (must be >= 0)

**Returns**: Error if the feature is not enabled or if the operation fails

### GetPlayerCapacity

Retrieves the current player capacity setting.

```go
GetPlayerCapacity() (int64, error)
```

**Returns**: Current capacity value and any error

### PlayerConnect

Registers a player as connected. Returns false if the player is already connected or if capacity has been reached.

```go
PlayerConnect(playerID string) (bool, error)
```

**Parameters**:
- `playerID`: Unique identifier for the player

**Returns**: 
- `true` if player was successfully connected
- `false` if player was already connected or capacity reached
- Error if the feature is not enabled

### PlayerDisconnect

Unregisters a player as disconnected.

```go
PlayerDisconnect(playerID string) (bool, error)
```

**Parameters**:
- `playerID`: Unique identifier for the player

**Returns**:
- `true` if player was successfully disconnected
- `false` if player was not found
- Error if the feature is not enabled

### IsPlayerConnected

Checks if a specific player is currently connected.

```go
IsPlayerConnected(playerID string) (bool, error)
```

**Parameters**:
- `playerID`: Unique identifier for the player

**Returns**: 
- `true` if player is connected
- `false` if player is not connected
- Error if the feature is not enabled

### GetConnectedPlayers

Returns the list of all currently connected player IDs.

```go
GetConnectedPlayers() ([]string, error)
```

**Returns**: Slice of player IDs and any error

### GetPlayerCount

Returns the count of currently connected players.

```go
GetPlayerCount() (int64, error)
```

**Returns**: Number of connected players and any error

Sources: [pkg/sdkserver/sdkserver.go:721-856](), [test/sdk/go/sdk-client-test.go:139-183]()

## Architecture and Implementation

### SDK Server Structure

The SDK Server maintains player tracking state with the following fields:

| Field | Type | Purpose |
|-------|------|---------|
| `gsPlayerCapacity` | `int64` | Maximum player capacity |
| `gsConnectedPlayers` | `[]string` | List of connected player IDs |

These fields are protected by the `gsUpdateMutex` to ensure thread-safe access.

Sources: [pkg/sdkserver/sdkserver.go:143-144]()

### State Synchronization Flow

```mermaid
sequenceDiagram
    participant Game as Game Server Container
    participant SDK as SDK Sidecar
    participant API as Kubernetes API
    participant GS as GameServer Resource

    Note over Game,GS: Player Capacity Update
    Game->>SDK: SetPlayerCapacity(10)
    SDK->>SDK: Update gsPlayerCapacity
    SDK->>SDK: Enqueue updatePlayerCapacity
    SDK->>API: PATCH GameServer
    API->>GS: Update Status.Players.Capacity
    
    Note over Game,GS: Player Connection
    Game->>SDK: PlayerConnect("player-123")
    SDK->>SDK: Check capacity
    SDK->>SDK: Check if already connected
    SDK->>SDK: Append to gsConnectedPlayers
    SDK->>SDK: Enqueue updateConnectedPlayers
    SDK->>API: PATCH GameServer (batched)
    API->>GS: Update Status.Players.IDs
    API->>GS: Update Status.Players.Count
    
    Note over Game,GS: Query Player State
    Game->>SDK: IsPlayerConnected("player-123")
    SDK->>SDK: Search gsConnectedPlayers
    SDK-->>Game: Return true
    
    Note over Game,GS: Player Disconnection
    Game->>SDK: PlayerDisconnect("player-123")
    SDK->>SDK: Find and remove from gsConnectedPlayers
    SDK->>SDK: Enqueue updateConnectedPlayers
    SDK->>API: PATCH GameServer (batched)
    API->>GS: Update Status.Players.IDs
    API->>GS: Update Status.Players.Count
```

Sources: [pkg/sdkserver/sdkserver.go:721-856](), [pkg/sdkserver/sdkserver.go:272-280]()

### Update Operations

Player tracking uses two distinct update operations that are enqueued to the worker queue:

1. **`updatePlayerCapacity`**: Updates the `Status.Players.Capacity` field
2. **`updateConnectedPlayers`**: Updates `Status.Players.IDs` and `Status.Players.Count` fields

Both operations are rate-limited and batched through the SDK Server's worker queue to prevent overwhelming the Kubernetes API server.

Sources: [pkg/sdkserver/sdkserver.go:76-77](), [pkg/sdkserver/sdkserver.go:334-356]()

### Player Connection Logic

```mermaid
flowchart TD
    Start["PlayerConnect(playerID)"] --> CheckFeature{"Feature\nEnabled?"}
    CheckFeature -->|No| ReturnError["Return Error"]
    CheckFeature -->|Yes| LockMutex["Acquire gsUpdateMutex"]
    LockMutex --> CheckExists{"playerID in\ngsConnectedPlayers?"}
    CheckExists -->|Yes| ReturnFalse1["Return false"]
    CheckExists -->|No| CheckCapacity{"len(gsConnectedPlayers)\n>= gsPlayerCapacity?"}
    CheckCapacity -->|Yes| CapacityError["Return Error:\n'players at capacity'"]
    CheckCapacity -->|No| AppendPlayer["Append playerID to\ngsConnectedPlayers"]
    AppendPlayer --> EnqueueUpdate["Enqueue updateConnectedPlayers\nwith updatePeriod delay"]
    EnqueueUpdate --> UnlockMutex["Release gsUpdateMutex"]
    UnlockMutex --> ReturnTrue["Return true"]
```

Sources: [pkg/sdkserver/sdkserver.go:724-749]()

### Player Disconnection Logic

```mermaid
flowchart TD
    Start["PlayerDisconnect(playerID)"] --> CheckFeature{"Feature\nEnabled?"}
    CheckFeature -->|No| ReturnError["Return Error"]
    CheckFeature -->|Yes| LockMutex["Acquire gsUpdateMutex"]
    LockMutex --> SearchPlayer["Search for playerID\nin gsConnectedPlayers"]
    SearchPlayer --> CheckFound{"Found?"}
    CheckFound -->|No| ReturnFalse["Return false"]
    CheckFound -->|Yes| RemovePlayer["Remove playerID from\ngsConnectedPlayers\n(preserve order)"]
    RemovePlayer --> EnqueueUpdate["Enqueue updateConnectedPlayers\nwith updatePeriod delay"]
    EnqueueUpdate --> UnlockMutex["Release gsUpdateMutex"]
    UnlockMutex --> ReturnTrue["Return true"]
```

Sources: [pkg/sdkserver/sdkserver.go:754-779]()

### GameServer Status Structure

The player tracking information is stored in the GameServer's status:

```go
type GameServerStatus struct {
    // ... other fields
    Players *PlayerStatus `json:"players,omitempty"`
}

type PlayerStatus struct {
    Count    int64    `json:"count"`
    Capacity int64    `json:"capacity"`
    IDs      []string `json:"ids,omitempty"`
}
```

- **Count**: Number of currently connected players
- **Capacity**: Maximum number of players allowed
- **IDs**: List of connected player identifiers

Sources: [pkg/sdkserver/sdkserver.go:272-280]()

## Initialization and Lifecycle

### SDK Server Initialization

When the SDK Server starts, it populates player tracking values from the GameServer resource:

1. Checks if `PlayerTracking` feature gate is enabled
2. If enabled and `gs.Status.Players != nil`:
   - Sets `gsPlayerCapacity` from `gs.Status.Players.Capacity`
   - Sets `gsConnectedPlayers` from `gs.Status.Players.IDs`
3. Initializes with defaults if status is not present

Sources: [pkg/sdkserver/sdkserver.go:272-280]()

### Local SDK Server

For local development, the Local SDK Server provides the same player tracking functionality without connecting to Kubernetes:

- Maintains in-memory player state
- Returns the same boolean/error responses as the production SDK
- Allows testing player tracking logic locally

Sources: [pkg/sdkserver/localsdk.go:155-157](), [pkg/sdkserver/localsdk.go:426-583]()

## Batching and Rate Limiting

Player connection/disconnection updates are batched to reduce load on the Kubernetes API:

- Updates are enqueued with an `updatePeriod` delay (typically 1 second)
- Multiple connect/disconnect calls within the period are batched into a single API call
- The worker queue ensures sequential processing and rate limiting

**Update Period**: 1 second (defined as `updatePeriod` constant)

Sources: [pkg/sdkserver/sdkserver.go:80-81](), [pkg/sdkserver/sdkserver.go:746](), [pkg/sdkserver/sdkserver.go:776]()

## Query Methods (Local State)

The following methods return immediately from the SDK Server's local state without querying Kubernetes:

- `IsPlayerConnected`: Searches `gsConnectedPlayers` in memory
- `GetConnectedPlayers`: Returns copy of `gsConnectedPlayers`
- `GetPlayerCount`: Returns `len(gsConnectedPlayers)`
- `GetPlayerCapacity`: Returns `gsPlayerCapacity`

These methods are always accurate, even if pending updates have not yet been applied to the GameServer resource.

Sources: [pkg/sdkserver/sdkserver.go:781-856]()

## Usage Example

```go
// Initialize SDK
sdk, err := agonesSDK.NewSDK()
if err != nil {
    log.Fatalf("Could not connect to SDK: %v", err)
}

// Set player capacity
capacity := int64(10)
if err := sdk.Alpha().SetPlayerCapacity(capacity); err != nil {
    log.Fatalf("Error setting capacity: %v", err)
}

// Register player connection
playerID := "player-123"
ok, err := sdk.Alpha().PlayerConnect(playerID)
if err != nil {
    log.Fatalf("Error connecting player: %v", err)
}
if !ok {
    log.Printf("Player already connected or capacity reached")
}

// Check if player is connected
connected, err := sdk.Alpha().IsPlayerConnected(playerID)
if err != nil {
    log.Fatalf("Error checking player: %v", err)
}

// Get all connected players
players, err := sdk.Alpha().GetConnectedPlayers()
if err != nil {
    log.Fatalf("Error getting players: %v", err)
}

// Get player count
count, err := sdk.Alpha().GetPlayerCount()
if err != nil {
    log.Fatalf("Error getting count: %v", err)
}

// Unregister player
ok, err = sdk.Alpha().PlayerDisconnect(playerID)
if err != nil {
    log.Fatalf("Error disconnecting player: %v", err)
}
```

Sources: [test/sdk/go/sdk-client-test.go:139-183]()

## Validation and Error Handling

### Capacity Validation

- Player capacity must be >= 0 when set via `SetPlayerCapacity`
- Cannot connect more players than capacity allows
- `PlayerConnect` returns error when at capacity

### Player ID Management

- Player IDs are stored as strings and must be unique
- Duplicate `PlayerConnect` calls return `false` without error
- `PlayerDisconnect` on non-existent player returns `false` without error
- Order of player IDs is preserved to minimize patch size

### Feature Gate Enforcement

All player tracking methods check if the `PlayerTracking` feature gate is enabled:

```go
if !runtime.FeatureEnabled(runtime.FeaturePlayerTracking) {
    return &alpha.Bool{Bool: false}, errors.Errorf("%s not enabled", runtime.FeaturePlayerTracking)
}
```

Sources: [pkg/sdkserver/sdkserver.go:725-727](), [pkg/sdkserver/sdkserver.go:740-742]()

## Testing

### SDK Conformance Tests

Player tracking conformance tests are defined in the SDK test framework:

**Alpha Conformance Tests**: `getplayercapacity,setplayercapacity,playerconnect,playerdisconnect,getplayercount,isplayerconnected,getconnectedplayers`

These tests verify:
- Setting and getting player capacity
- Connecting and disconnecting players
- Querying connected player state
- Capacity enforcement

Sources: [build/includes/sdk.mk:38-40](), [build/includes/sdk.mk:175-200]()

## Integration with Other Features

### Allocation

While player tracking maintains the count and IDs of connected players, it does not directly integrate with the allocation system. Game servers can use player tracking to:

- Manage their own capacity
- Report accurate player counts for monitoring
- Implement custom allocation logic in external systems

### Counters and Lists

For Beta-level player tracking with more advanced features, consider using the [Counters and Lists](#9.1) feature, which provides:
- Generic tracking (not just players)
- Allocation selector support
- Autoscaling based on capacity
- More flexible data structures

Sources: [site/content/en/docs/Reference/gameserver.md:153-155]()

---

# Page: WebAssembly Autoscaling

# WebAssembly Autoscaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleetautoscaler_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This document describes the WebAssembly (Wasm) autoscaling feature for Agones FleetAutoscalers. Wasm autoscaling enables custom scaling logic through WebAssembly modules that run within the Agones controller, providing a secure and performant alternative to webhook-based autoscaling without requiring external services.

For general fleet autoscaling concepts and other policy types (Buffer, Counter, List, Webhook, Schedule, Chain), see [Fleet Autoscaling](#6.4). For FleetAutoscaler configuration reference, see [Fleet Autoscaler Specification](#9.3) in the Reference documentation.

The Wasm autoscaler is currently an **Alpha** feature controlled by the `WasmAutoscaler` feature gate.

---

## Architecture Overview

### Integration with FleetAutoscaler System

```mermaid
graph TB
    subgraph "FleetAutoscaler Controller"
        Controller["Controller<br/>[pkg/fleetautoscalers/controller.go]"]
        SyncLoop["syncFleetAutoscaler()<br/>:307-387"]
        ComputeSize["computeDesiredFleetSize()<br/>:59-95"]
    end
    
    subgraph "Policy Handlers"
        ApplyWasm["applyWasmPolicy()<br/>:97-195"]
        ApplyWebhook["applyWebhookPolicy()"]
        ApplyBuffer["applyBufferPolicy()"]
        ApplyCounter["applyCounterOrListPolicy()"]
    end
    
    subgraph "Wasm Runtime"
        FasState["fasState{}<br/>wasmPlugin *extism.Plugin<br/>httpClient *http.Client"]
        ExtismPlugin["extism.Plugin<br/>Extism Framework"]
        WasmModule["Wasm Module<br/>(.wasm file)"]
    end
    
    subgraph "Fleet Management"
        Fleet["Fleet<br/>agones.dev/v1"]
        GameServers["GameServers"]
    end
    
    Controller --> SyncLoop
    SyncLoop --> ComputeSize
    ComputeSize --> ApplyWasm
    ComputeSize --> ApplyWebhook
    ComputeSize --> ApplyBuffer
    ComputeSize --> ApplyCounter
    
    ApplyWasm --> FasState
    FasState --> ExtismPlugin
    ExtismPlugin --> WasmModule
    
    ApplyWasm --> Fleet
    Fleet --> GameServers
    
    style ApplyWasm fill:#e1f5ff
    style ExtismPlugin fill:#ffe1e1
    style FasState fill:#fff4e1
```

**Sources:** [pkg/fleetautoscalers/controller.go:306-387](), [pkg/fleetautoscalers/fleetautoscalers.go:59-95](), [pkg/fleetautoscalers/fleetautoscalers.go:97-195]()

### Wasm Policy Lifecycle

```mermaid
sequenceDiagram
    participant FAS as FleetAutoscaler CRD
    participant Controller as Controller
    participant State as fasState
    participant HTTP as HTTP Client
    participant Extism as extism.Plugin
    participant Module as Wasm Module
    participant Fleet as Fleet
    
    Note over FAS,Controller: FleetAutoscaler Created
    FAS->>Controller: addFasThread()
    Controller->>State: Initialize fasState{}
    
    Note over Controller,Extism: Sync Interval (default 30s)
    Controller->>Controller: syncFleetAutoscaler()
    Controller->>State: computeDesiredFleetSize()
    State->>State: applyWasmPolicy()
    
    alt First Call - Plugin Not Loaded
        State->>State: buildURLFromConfiguration()
        State->>HTTP: GET wasm module
        HTTP-->>State: .wasm file bytes
        State->>State: Validate hash (if provided)
        State->>Extism: NewPlugin(manifest, config)
        Extism-->>State: Plugin instance
        State->>State: Store in fasState.wasmPlugin
    end
    
    State->>State: Build FleetAutoscaleReview
    State->>Extism: CallWithContext(function, json)
    Extism->>Module: Execute exported function
    Module-->>Extism: FleetAutoscaleResponse
    Extism-->>State: Response bytes
    State->>State: Unmarshal response
    State->>Fleet: Update replicas if Scale=true
    
    Note over FAS,Controller: FleetAutoscaler Deleted
    Controller->>State: deleteFasThread()
    State->>Extism: Close()
    State->>HTTP: CloseIdleConnections()
```

**Sources:** [pkg/fleetautoscalers/controller.go:487-526](), [pkg/fleetautoscalers/fleetautoscalers.go:97-195](), [pkg/fleetautoscalers/controller.go:64-88]()

---

## Configuration Specification

### WasmPolicy Structure

The `WasmPolicy` is defined in the FleetAutoscaler CRD under `spec.policy.wasm`:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `function` | string | No | The exported function to call in the Wasm module. Defaults to `"scale"` |
| `config` | map[string]string | No | Configuration values passed to the Wasm program on startup |
| `from.url` | URLConfiguration | Yes | Location of the Wasm module (service or direct URL) |
| `hash` | string | No | Hex-encoded SHA256 hash of the Wasm file for validation (recommended) |

**Example FleetAutoscaler with WasmPolicy:**

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: wasm-fleet-autoscaler
spec:
  fleetName: simple-game-server
  policy:
    type: Wasm
    wasm:
      function: 'scale'
      config:
        buffer_size: "10"
        max_replicas: "100"
      from:
        url:
          service:
            name: fileserver
            namespace: default
            path: /wasm/plugin.wasm
          # Or use direct URL:
          # url: "https://my-bucket.cloud/wasm/plugin.wasm"
          # caBundle: <base64-encoded-ca-cert>
      hash: "df7199d01a25bf34b3d650c7e6f685736b2c794e6a526d86b2e55bf074df3f36"
  sync:
    type: FixedInterval
    fixedInterval:
      seconds: 30
```

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:263-312](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:230-250]()

### URLConfiguration Options

The `from.url` field uses the `URLConfiguration` type, which supports two mutually exclusive options:

| Option | Description |
|--------|-------------|
| `service` | Reference to a Kubernetes service hosting the Wasm module |
| `url` | Direct HTTPS/HTTP URL to the Wasm module |

**Service Reference:**
```yaml
service:
  name: wasm-file-server
  namespace: default
  path: /modules/autoscaler.wasm
  port: 8080  # Optional, defaults to 8000
```

**Direct URL:**
```yaml
url: "https://storage.example.com/wasm/autoscaler.wasm"
caBundle: <base64-pem-encoded-ca-cert>  # Optional for HTTPS with custom certs
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:184-185](), [pkg/fleetautoscalers/fleetautoscalers.go:197-251]()

---

## Function Specification

### Input and Output Data Structures

The Wasm function receives and returns JSON-encoded `FleetAutoscaleReview` structures, identical to the webhook autoscaler format:

```mermaid
graph LR
    subgraph "Input (via pdk.InputJSON)"
        Request["FleetAutoscaleRequest<br/>- UID: string<br/>- Name: string<br/>- Namespace: string<br/>- Status: FleetStatus<br/>- Labels: map[string]string<br/>- Annotations: map[string]string"]
    end
    
    subgraph "Wasm Function"
        Scale["Exported Function<br/>(default: 'scale')<br/><br/>Compute desired replicas<br/>based on Fleet status"]
    end
    
    subgraph "Output (via pdk.OutputJSON)"
        Response["FleetAutoscaleResponse<br/>- UID: string<br/>- Scale: bool<br/>- Replicas: int32"]
    end
    
    Request --> Scale
    Scale --> Response
```

**FleetStatus Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `Replicas` | int32 | Total number of current GameServer replicas |
| `ReadyReplicas` | int32 | Number of Ready GameServer replicas |
| `ReservedReplicas` | int32 | Number of Reserved GameServer replicas |
| `AllocatedReplicas` | int32 | Number of Allocated GameServer replicas |

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:317-378](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:277-313]()

### Extism PDK Integration

The Wasm module uses the Extism Plugin Development Kit (PDK) to interact with the host:

```mermaid
graph TB
    subgraph "Agones Controller (Host)"
        HostCall["plugin.CallWithContext()<br/>:178"]
        InputJSON["Marshal FleetAutoscaleReview<br/>:173-176"]
        OutputJSON["Unmarshal FleetAutoscaleReview<br/>:183-185"]
    end
    
    subgraph "Wasm Module (Guest)"
        GuestInput["pdk.InputJSON()<br/>Read request"]
        ScaleLogic["Custom Scaling Logic<br/>Calculate replicas"]
        GuestOutput["pdk.OutputJSON()<br/>Write response"]
        Config["pdk.GetConfig()<br/>Read config values"]
    end
    
    InputJSON --> HostCall
    HostCall --> GuestInput
    GuestInput --> ScaleLogic
    Config --> ScaleLogic
    ScaleLogic --> GuestOutput
    GuestOutput --> HostCall
    HostCall --> OutputJSON
    
    style ScaleLogic fill:#e1f5ff
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:157-195](), [site/content/en/docs/Reference/fleetautoscaler.md:321-329]()

---

## Wasm Module Development

### Module Loading and Execution Flow

```mermaid
graph TB
    Start["applyWasmPolicy() Called<br/>:97"]
    
    CheckPlugin{"state.wasmPlugin<br/>== nil?<br/>:110"}
    
    BuildURL["buildURLFromConfiguration()<br/>Build URL from service/url<br/>:112"]
    
    FetchModule["HTTP GET .wasm file<br/>:121-125"]
    
    ValidateHash{"Hash provided?<br/>:137-139"}
    
    CreateManifest["Create Extism Manifest<br/>- WasmData with bytes<br/>- Config map<br/>:136-145"]
    
    NewPlugin["extism.NewPlugin()<br/>EnableWasi: true<br/>:147-154"]
    
    StorePlugin["state.wasmPlugin = plugin<br/>:154"]
    
    BuildReview["Build FleetAutoscaleReview<br/>- Request with Fleet status<br/>- Include labels/annotations<br/>:157-171"]
    
    MarshalInput["json.Marshal(review)<br/>:173-176"]
    
    CallFunction["plugin.CallWithContext()<br/>function name (default: 'scale')<br/>:178"]
    
    UnmarshalOutput["json.Unmarshal(response)<br/>:183-185"]
    
    CheckScale{"response.Scale<br/>== true?<br/>:190"}
    
    ReturnReplicas["Return response.Replicas<br/>:191"]
    
    ReturnCurrent["Return fleet.Status.Replicas<br/>:194"]
    
    Start --> CheckPlugin
    CheckPlugin -- Yes --> BuildURL
    CheckPlugin -- No --> BuildReview
    BuildURL --> FetchModule
    FetchModule --> ValidateHash
    ValidateHash -- Yes --> CreateManifest
    ValidateHash -- No --> CreateManifest
    CreateManifest --> NewPlugin
    NewPlugin --> StorePlugin
    StorePlugin --> BuildReview
    BuildReview --> MarshalInput
    MarshalInput --> CallFunction
    CallFunction --> UnmarshalOutput
    UnmarshalOutput --> CheckScale
    CheckScale -- Yes --> ReturnReplicas
    CheckScale -- No --> ReturnCurrent
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:97-195]()

### Example Wasm Module (Go with Extism PDK)

An example autoscaler implementing buffer-based scaling logic:

**Key Components:**
- Uses Extism Go PDK (`github.com/extism/go-pdk`)
- Exported function marked with `//export` directive
- Reads config values via `pdk.GetConfig()`
- Processes `FleetAutoscaleReview` JSON input
- Returns `FleetAutoscaleResponse` JSON output

**Reference Implementation:**
See [examples/autoscaler-wasm/main.go]() for a complete working example that maintains a buffer of available replicas based on allocated game servers.

**Supported Languages:**
The Extism framework supports multiple languages that compile to WebAssembly:
- Rust
- Go (TinyGo)
- C/C++
- AssemblyScript
- And others with WebAssembly compiler support

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:381-383](), [pkg/fleetautoscalers/fleetautoscalers.go:32]()

---

## Security and Validation

### Hash Verification

```mermaid
graph LR
    WasmBytes["Downloaded<br/>Wasm Bytes"]
    
    ComputeHash["Compute SHA256<br/>(implicit in Extism)"]
    
    ProvidedHash["WasmPolicy.Hash<br/>(hex-encoded)"]
    
    Compare{"Hash<br/>Match?"}
    
    CreatePlugin["Create Plugin"]
    
    Error["Return Error"]
    
    WasmBytes --> ComputeHash
    ProvidedHash --> Compare
    ComputeHash --> Compare
    Compare -- Yes --> CreatePlugin
    Compare -- No --> Error
    
    style Compare fill:#ffe1e1
    style CreatePlugin fill:#e1f5ff
```

The `hash` field in `WasmPolicy` specifies an optional SHA256 hash for module integrity verification:

| Feature | Implementation |
|---------|----------------|
| Hash Format | Hex-encoded SHA256 string |
| Validation | Automatic by Extism when `WasmData.Hash` is set |
| On Mismatch | Plugin creation fails with error |
| Recommendation | Always specify hash in production |

**Example:**
```yaml
wasm:
  hash: "df7199d01a25bf34b3d650c7e6f685736b2c794e6a526d86b2e55bf074df3f36"
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:137-139](), [site/content/en/docs/Reference/fleetautoscaler.md:311]()

### Sandboxing and Isolation

The Extism WebAssembly runtime provides security through:

| Security Feature | Description |
|------------------|-------------|
| **Sandboxing** | Wasm modules run in isolated sandbox with no direct system access |
| **WASI** | WebAssembly System Interface enabled for limited I/O capabilities |
| **No Network** | Modules cannot make network calls (host handles all I/O) |
| **Memory Isolation** | Modules have separate memory space from host |
| **Capability-Based** | Only exposed host functions are available |

**Configuration:**
```go
config := extism.PluginConfig{
    EnableWasi: true,
}
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:147-149](), [site/content/en/docs/Reference/fleetautoscaler.md:269-274]()

---

## Lifecycle Management

### Plugin State Management

```mermaid
graph TB
    subgraph "fasThread Structure"
        Thread["fasThread<br/>- cancel: context.CancelFunc<br/>- state: fasState<br/>- generation: int64"]
    end
    
    subgraph "fasState Structure"
        State["fasState<br/>- wasmPlugin: *extism.Plugin<br/>- httpClient: *http.Client"]
    end
    
    subgraph "Lifecycle Operations"
        Add["addFasThread()<br/>Create context and fasThread<br/>:490-525"]
        Update["updateFasThread()<br/>Check generation change<br/>:529-547"]
        Delete["deleteFasThread()<br/>Call thread.close()<br/>:552-564"]
        Close["close()<br/>- cancel context<br/>- plugin.Close()<br/>- httpClient.CloseIdleConnections()<br/>:80-88"]
    end
    
    Thread --> State
    
    Add --> Thread
    Update --> Thread
    Delete --> Close
    Close --> State
    
    style State fill:#fff4e1
    style Close fill:#ffe1e1
```

**Key Lifecycle Events:**

1. **FleetAutoscaler Creation** → `addFasThread()` creates `fasState{}`
2. **First Sync** → Wasm module downloaded and plugin created
3. **Subsequent Syncs** → Reuse cached plugin from `fasState.wasmPlugin`
4. **Generation Change** → Plugin recreated via `updateFasThread()`
5. **FleetAutoscaler Deletion** → `deleteFasThread()` cleans up resources

**Sources:** [pkg/fleetautoscalers/controller.go:64-88](), [pkg/fleetautoscalers/controller.go:487-564]()

### Module Caching

The Wasm module is downloaded and compiled only once per FleetAutoscaler lifecycle:

| Event | Action |
|-------|--------|
| First sync call | Download module, validate hash, create plugin |
| Subsequent syncs | Reuse `state.wasmPlugin` |
| Generation update | Delete old plugin, download and create new plugin |
| FAS deletion | Close plugin and release resources |

**Caching Check:**
```go
if state.wasmPlugin == nil {
    // Download and create plugin
} else {
    // Reuse existing plugin
}
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:110-155]()

### Resource Cleanup

The `close()` method ensures proper cleanup:

```go
func (ft *fasThread) close(ctx context.Context) {
    ft.cancel()
    if ft.state.wasmPlugin != nil {
        _ = ft.state.wasmPlugin.Close(ctx)
    }
    if ft.state.httpClient != nil {
        ft.state.httpClient.CloseIdleConnections()
    }
}
```

**Cleanup includes:**
- Cancel context to stop sync goroutine
- Close Extism plugin and release Wasm runtime resources
- Close idle HTTP connections

**Sources:** [pkg/fleetautoscalers/controller.go:80-88]()

---

## Comparison with Other Autoscaling Policies

### Policy Type Comparison

| Feature | Wasm | Webhook | Buffer | Counter/List |
|---------|------|---------|--------|--------------|
| **Custom Logic** | ✓ Full | ✓ Full | ✗ Fixed | ✗ Fixed |
| **External Service** | ✗ No | ✓ Required | ✗ No | ✗ No |
| **Language Support** | Multiple (Rust, Go, C++) | Any HTTP service | N/A | N/A |
| **Network Calls** | ✗ No | ✓ Yes | ✗ No | ✗ No |
| **Latency** | Low (in-process) | Higher (HTTP) | Lowest | Low |
| **Security** | Sandboxed | Depends on service | N/A | N/A |
| **Configuration** | Config map | Service endpoint | Buffer size | Counter/List key |
| **Scale to Zero** | ✓ Possible | ✓ Possible | ✗ No | ✗ No |

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:59-95](), [site/content/en/docs/Reference/fleetautoscaler.md:263-274]()

### When to Use Wasm Autoscaling

**Use Wasm When:**
- You need custom scaling logic more complex than Buffer/Counter/List policies
- You want to avoid operating external webhook services
- You need low-latency autoscaling decisions
- You want to run untrusted or community-contributed scaling algorithms safely
- You need to implement complex decision logic that considers multiple factors

**Use Webhook Instead When:**
- You need to integrate with external systems (databases, metrics services)
- You already have an existing autoscaling service
- You need to make external API calls during scaling decisions
- Your scaling logic changes frequently without Agones updates

**Use Buffer/Counter/List When:**
- Your scaling needs fit the built-in policies
- You want the simplest possible configuration
- You don't need custom logic

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:263-277]()

---

## Configuration Examples

### Basic Wasm Autoscaler

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: basic-wasm-autoscaler
spec:
  fleetName: my-fleet
  policy:
    type: Wasm
    wasm:
      from:
        url:
          url: "https://storage.example.com/autoscaler.wasm"
```

### With Hash Validation and Config

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: secure-wasm-autoscaler
spec:
  fleetName: my-fleet
  policy:
    type: Wasm
    wasm:
      function: calculate_replicas
      config:
        min_buffer: "5"
        max_replicas: "100"
        allocation_threshold: "0.8"
      from:
        url:
          service:
            name: wasm-modules
            namespace: agones-system
            path: /autoscalers/custom.wasm
            port: 8080
      hash: "abc123def456..."
  sync:
    type: FixedInterval
    fixedInterval:
      seconds: 15
```

### With Custom CA Bundle (HTTPS)

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: tls-wasm-autoscaler
spec:
  fleetName: my-fleet
  policy:
    type: Wasm
    wasm:
      from:
        url:
          url: "https://private-cdn.example.com/autoscaler.wasm"
          caBundle: LS0tLS1CRUdJTi...  # Base64-encoded CA cert
      hash: "df7199d01a25bf34b3d650c7e6f685736b2c794e6a526d86b2e55bf074df3f36"
```

**Sources:** [site/content/en/docs/Reference/fleetautoscaler.md:281-312](), [examples/wasmfleetautoscaler.yaml]()

---

# Page: Scheduled Autoscaling

# Scheduled Autoscaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cloudbuild.yaml
- install/helm/agones/defaultfeaturegates.yaml
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/util/runtime/features.go
- site/content/en/docs/Guides/feature-stages.md
- test/e2e/fleetautoscaler_test.go
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This page documents the Scheduled Autoscaling feature for FleetAutoscalers, which enables time-aware scaling strategies for game server fleets. For general FleetAutoscaler information, see [Fleet Autoscaling](#6.4). For other autoscaling policy types such as Buffer, Webhook, Counter, and List policies, see [Fleet Autoscaling](#6.4). For WebAssembly-based autoscaling, see [WebAssembly Autoscaling](#9.3).

## Purpose and Scope

Scheduled Autoscaling provides two policy types that enable time-based control over fleet scaling:

- **Schedule Policy**: Applies a single autoscaling policy during specified time periods based on cron schedules and date ranges
- **Chain Policy**: Defines multiple policies with priority ordering, where the first matching policy is applied

This feature is controlled by the `ScheduledAutoscaler` feature gate and has been in Beta stage since version 1.51.0.

**Sources:** [site/content/en/docs/Guides/feature-stages.md:41](), [pkg/util/runtime/features.go:60-61]()

## Feature Gate Status

| Feature Gate | Default State | Stage | Since Version |
|--------------|---------------|-------|---------------|
| `ScheduledAutoscaler` | Enabled | Beta | 1.51.0 |

The feature must be enabled in the Helm chart configuration:

```yaml
agones:
  featureGates: "ScheduledAutoscaler=true"
```

**Sources:** [install/helm/agones/defaultfeaturegates.yaml:29](), [test/upgrade/versionMap.yaml:102]()

## Core Data Structures

### Policy Type Hierarchy

```mermaid
graph TB
    FAS["FleetAutoscaler"]
    Policy["FleetAutoscalerPolicy"]
    ScheduleType["SchedulePolicyType"]
    ChainType["ChainPolicyType"]
    
    FAS -->|"spec.policy"| Policy
    Policy -->|"type: Schedule"| ScheduleType
    Policy -->|"type: Chain"| ChainType
    
    SchedulePolicy["SchedulePolicy"]
    Between["Between"]
    ActivePeriod["ActivePeriod"]
    NestedPolicy["Policy (nested FleetAutoscalerPolicy)"]
    
    ScheduleType --> SchedulePolicy
    SchedulePolicy -->|"between"| Between
    SchedulePolicy -->|"activePeriod"| ActivePeriod
    SchedulePolicy -->|"policy"| NestedPolicy
    
    Between -->|"start: metav1.Time"| StartTime["Start Time (RFC3339)"]
    Between -->|"end: metav1.Time"| EndTime["End Time (RFC3339)"]
    
    ActivePeriod -->|"timezone: string"| TZ["Timezone"]
    ActivePeriod -->|"startCron: string"| Cron["Cron Expression"]
    ActivePeriod -->|"duration: string"| Duration["Duration (e.g., 2h45m)"]
    
    ChainType --> ChainPolicy["ChainPolicy []ChainEntry"]
    ChainPolicy -->|"[0]"| Entry0["ChainEntry"]
    ChainPolicy -->|"[1]"| Entry1["ChainEntry"]
    ChainPolicy -->|"[n]"| EntryN["ChainEntry"]
    
    Entry0 -->|"id: string"| ID0["Unique Identifier"]
    Entry0 -->|"FleetAutoscalerPolicy"| EntryPolicy0["Any Policy Type"]
    
    EntryPolicy0 -.->|"can be"| ScheduleType
    EntryPolicy0 -.->|"can be"| BufferType["BufferPolicyType"]
    EntryPolicy0 -.->|"can be"| WebhookType["WebhookPolicyType"]
    EntryPolicy0 -.->|"can be"| CounterType["CounterPolicyType"]
    EntryPolicy0 -.->|"CANNOT be"| ChainType
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:91-99](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:230-282]()

## Schedule Policy

### Structure Definition

The `SchedulePolicy` type allows applying an autoscaling policy during specific time windows.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `between` | `Between` | Yes | Defines the overall date range for eligibility |
| `activePeriod` | `ActivePeriod` | Yes | Defines recurring active periods via cron |
| `policy` | `FleetAutoscalerPolicy` | Yes | The policy to apply when active |

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:260-270]()

### Between Configuration

The `Between` structure defines the outer time boundaries:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `start` | `metav1.Time` | No | RFC3339 datetime when policy becomes eligible. If not set or in the past, eligible immediately |
| `end` | `metav1.Time` | No | RFC3339 datetime when policy expires. If not set, no expiration |

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:230-239]()

### ActivePeriod Configuration

The `ActivePeriod` structure defines recurring activation times:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `timezone` | `string` | No | Timezone for cron evaluation (e.g., "America/New_York"). Defaults to UTC |
| `startCron` | `string` | No | UNIX cron expression for activation. If not set, always active within `between` range |
| `duration` | `string` | No | How long the policy remains active (e.g., "2h45m", "300ms"). If not set, active indefinitely |

The duration format supports: `ns`, `us` (or `µs`), `ms`, `s`, `m`, `h` with a maximum representable duration of approximately 290 years.

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:242-258]()

### Schedule Evaluation Flow

```mermaid
graph TB
    Start["applySchedulePolicy called"]
    
    CheckFeature["Check ScheduledAutoscaler feature gate"]
    FeatureDisabled["Return error: feature not enabled"]
    
    ValidateBetween["Validate Between timeframe"]
    CurrentTime["Get current time (time.Now())"]
    
    CheckStart{"Start time set AND<br/>current < start?"}
    NotEligible["Return InactiveScheduleError"]
    
    CheckEnd{"End time set AND<br/>current > end?"}
    
    CheckCron{"StartCron set?"}
    AlwaysActive["Policy is active"]
    
    ParseCron["Parse cron with timezone"]
    CronError["Return parse error"]
    
    FindNext["cron.Next(current)"]
    
    CheckNextInRange{"Next activation<br/>before end time?"}
    
    CheckInWindow{"Current time in<br/>active window?"}
    
    CheckDuration{"Duration set?"}
    NoDuration["Active indefinitely"]
    
    ParseDuration["time.ParseDuration(duration)"]
    DurationError["Return parse error"]
    
    CalcEnd["activeEnd = nextStart + duration"]
    
    InActiveWindow{"current >= nextStart AND<br/>current < activeEnd?"}
    
    ApplyPolicy["applyNestedPolicy()"]
    
    Start --> CheckFeature
    CheckFeature -->|disabled| FeatureDisabled
    CheckFeature -->|enabled| ValidateBetween
    ValidateBetween --> CurrentTime
    CurrentTime --> CheckStart
    CheckStart -->|yes| NotEligible
    CheckStart -->|no| CheckEnd
    CheckEnd -->|yes| NotEligible
    CheckEnd -->|no| CheckCron
    CheckCron -->|no| AlwaysActive
    CheckCron -->|yes| ParseCron
    ParseCron -->|error| CronError
    ParseCron -->|ok| FindNext
    FindNext --> CheckNextInRange
    CheckNextInRange -->|no| NotEligible
    CheckNextInRange -->|yes| CheckInWindow
    CheckInWindow --> CheckDuration
    CheckDuration -->|no| NoDuration
    CheckDuration -->|yes| ParseDuration
    ParseDuration -->|error| DurationError
    ParseDuration -->|ok| CalcEnd
    NoDuration --> InActiveWindow
    CalcEnd --> InActiveWindow
    InActiveWindow -->|no| NotEligible
    InActiveWindow -->|yes| AlwaysActive
    AlwaysActive --> ApplyPolicy
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:79]()

### Example Schedule Policy

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: weekend-scaling
spec:
  fleetName: game-fleet
  policy:
    type: Schedule
    schedule:
      between:
        start: "2024-01-01T00:00:00Z"
        end: "2024-12-31T23:59:59Z"
      activePeriod:
        timezone: "America/Los_Angeles"
        startCron: "0 18 * * 5"  # Every Friday at 6 PM
        duration: "48h"          # Active for 48 hours (weekend)
      policy:
        type: Buffer
        buffer:
          bufferSize: 10
          minReplicas: 5
          maxReplicas: 100
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:789-809]()

## Chain Policy

### Structure Definition

The `ChainPolicy` type is an ordered array of policies evaluated sequentially. The first policy that is active and applicable is used.

```go
type ChainPolicy []ChainEntry

type ChainEntry struct {
    ID                    string
    FleetAutoscalerPolicy `json:",inline"`
}
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:272-279]()

### Chain Entry Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `string` | No | Unique identifier for the entry. If not set, defaults to array index |
| `FleetAutoscalerPolicy` | Inline | Yes | Any policy type except Chain (nesting not allowed) |

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:272-279]()

### Chain Evaluation Flow

```mermaid
graph TB
    Start["applyChainPolicy called"]
    
    CheckFeature["Check ScheduledAutoscaler feature gate"]
    FeatureDisabled["Return error: feature not enabled"]
    
    ValidateChain["Validate chain is not empty"]
    
    IterateStart["i = 0"]
    
    CheckIndex{"i < len(chain)?"}
    AllInactive["All policies inactive<br/>Return InactiveScheduleError"]
    
    GetEntry["entry = chain[i]"]
    
    UpdateStatus["Update currChainEntry for logging"]
    
    ApplyEntry["Apply entry policy via<br/>computeDesiredFleetSize"]
    
    CheckError{"Error returned?"}
    
    IsInactive{"Error is<br/>InactiveScheduleError?"}
    
    NextEntry["i++"]
    
    PolicyActive["Policy is active<br/>Return replicas and limited"]
    
    PropagateError["Return error"]
    
    Start --> CheckFeature
    CheckFeature -->|disabled| FeatureDisabled
    CheckFeature -->|enabled| ValidateChain
    ValidateChain --> IterateStart
    IterateStart --> CheckIndex
    CheckIndex -->|no| AllInactive
    CheckIndex -->|yes| GetEntry
    GetEntry --> UpdateStatus
    UpdateStatus --> ApplyEntry
    ApplyEntry --> CheckError
    CheckError -->|no error| PolicyActive
    CheckError -->|error| IsInactive
    IsInactive -->|yes| NextEntry
    IsInactive -->|no| PropagateError
    NextEntry --> CheckIndex
```

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:81]()

### Chain Policy Evaluation Details

The chain policy evaluation proceeds as follows:

1. Iterate through entries in order (index 0, 1, 2, ...)
2. For each entry:
   - Update `currChainEntry` for status tracking
   - Call `computeDesiredFleetSize` with the entry's policy
   - If the policy returns success (no error), use its result and stop
   - If the policy returns `InactiveScheduleError`, continue to next entry
   - If the policy returns any other error, propagate the error and stop
3. If all entries return `InactiveScheduleError`, the chain returns `InactiveScheduleError`

The `FleetAutoscaler.Status.LastAppliedPolicy` field is set to the ID of the active chain entry.

**Sources:** [pkg/fleetautoscalers/controller.go:437-441]()

### Example Chain Policy

```yaml
apiVersion: autoscaling.agones.dev/v1
kind: FleetAutoscaler
metadata:
  name: chain-autoscaler
spec:
  fleetName: game-fleet
  policy:
    type: Chain
    chain:
    - id: "peak-hours"
      type: Schedule
      schedule:
        between:
          start: "2024-01-01T00:00:00Z"
          end: "2024-12-31T23:59:59Z"
        activePeriod:
          timezone: "America/New_York"
          startCron: "0 17 * * 1-5"  # Weekdays at 5 PM
          duration: "4h"               # Active 5 PM - 9 PM
        policy:
          type: Counter
          counter:
            key: "players"
            bufferSize: 20
            maxCapacity: 1000
    - id: "weekend-scaling"
      type: Schedule
      schedule:
        between:
          start: "2024-01-01T00:00:00Z"
          end: "2024-12-31T23:59:59Z"
        activePeriod:
          startCron: "0 0 * * 6-7"  # Weekends at midnight
          duration: "48h"
        policy:
          type: Buffer
          buffer:
            bufferSize: 15
            maxReplicas: 200
    - id: "default"
      type: Buffer
      buffer:
        bufferSize: 5
        minReplicas: 2
        maxReplicas: 50
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:810-849]()

## Controller Integration

### Controller Processing Flow

```mermaid
graph TB
    Sync["syncFleetAutoscaler"]
    
    GetFAS["Get FleetAutoscaler from cache"]
    GetFleet["Get Fleet from cache"]
    
    CreateLogger["Create FasLogger with currChainEntry"]
    
    CheckPolicyType{"Policy Type?"}
    
    BufferPath["applyBufferPolicy"]
    WebhookPath["applyWebhookPolicy"]
    CounterPath["applyCounterOrListPolicyWrapper"]
    SchedulePath["applySchedulePolicy"]
    ChainPath["applyChainPolicy"]
    
    ComputeDesired["computeDesiredFleetSize"]
    
    CheckError{"Error?"}
    
    IsInactive{"InactiveScheduleError?"}
    
    UpdateUnableToScale["updateStatusUnableToScale<br/>AbleToScale = false"]
    
    LogError["Log and record event"]
    
    ScaleFleet["scaleFleet if needed"]
    
    UpdateStatus["updateStatus with:<br/>- currentReplicas<br/>- desiredReplicas<br/>- scalingLimited<br/>- lastAppliedPolicy"]
    
    Sync --> GetFAS
    GetFAS --> GetFleet
    GetFleet --> CreateLogger
    CreateLogger --> ComputeDesired
    
    ComputeDesired --> CheckPolicyType
    CheckPolicyType -->|Buffer| BufferPath
    CheckPolicyType -->|Webhook| WebhookPath
    CheckPolicyType -->|Counter/List| CounterPath
    CheckPolicyType -->|Schedule| SchedulePath
    CheckPolicyType -->|Chain| ChainPath
    
    BufferPath --> CheckError
    WebhookPath --> CheckError
    CounterPath --> CheckError
    SchedulePath --> CheckError
    ChainPath --> CheckError
    
    CheckError -->|no error| ScaleFleet
    CheckError -->|error| IsInactive
    
    IsInactive -->|yes| ScaleFleet
    IsInactive -->|no| LogError
    LogError --> UpdateUnableToScale
    
    ScaleFleet --> UpdateStatus
```

**Sources:** [pkg/fleetautoscalers/controller.go:306-387](), [pkg/fleetautoscalers/fleetautoscalers.go:59-95]()

### Status Tracking

The `FleetAutoscalerStatus` includes a `LastAppliedPolicy` field that tracks which policy was applied:

```go
type FleetAutoscalerStatus struct {
    CurrentReplicas   int32
    DesiredReplicas   int32
    LastScaleTime     *metav1.Time
    AbleToScale       bool
    ScalingLimited    bool
    LastAppliedPolicy FleetAutoscalerPolicyType  // Set to chain entry ID for Chain policies
}
```

For Chain policies, this field is set to the ID of the active chain entry, not "Chain". This enables tracking of policy transitions.

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:312-336](), [pkg/fleetautoscalers/controller.go:437-441]()

### FasLogger and Chain Entry Tracking

The `FasLogger` structure maintains a pointer to track the current chain entry:

```go
type FasLogger struct {
    fas            *autoscalingv1.FleetAutoscaler
    baseLogger     *logrus.Entry
    recorder       record.EventRecorder
    currChainEntry *autoscalingv1.FleetAutoscalerPolicyType
}
```

This pointer is updated during chain evaluation to reflect which policy is being processed, enabling accurate status reporting.

**Sources:** [pkg/fleetautoscalers/controller.go:95-101](), [pkg/fleetautoscalers/controller.go:353-359]()

## Validation Rules

### Schedule Policy Validation

The following validations are applied to Schedule policies:

| Validation | Error Field | Description |
|------------|-------------|-------------|
| Feature gate enabled | `spec.policy.schedule` | `ScheduledAutoscaler` feature must be enabled |
| End after start | `spec.policy.schedule.between` | If both set, `end` must be after `start` |
| End in future | `spec.policy.schedule.between.end` | If set, `end` must be in the future |
| Valid cron syntax | `spec.policy.schedule.activePeriod.startCron` | Must be valid UNIX cron (5 or 6 fields) |
| No CRON_TZ in cron | `spec.policy.schedule.activePeriod.startCron` | Timezone must be in separate `timezone` field |
| Valid duration | `spec.policy.schedule.activePeriod.duration` | Must parse via `time.ParseDuration` |
| Valid nested policy | `spec.policy.schedule.policy.*` | Nested policy must validate |

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:588-655](), [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:459-531]()

### Chain Policy Validation

The following validations are applied to Chain policies:

| Validation | Error Field | Description |
|------------|-------------|-------------|
| Feature gate enabled | `spec.policy.chain` | `ScheduledAutoscaler` feature must be enabled |
| Not empty | `spec.policy.chain` | Chain must contain at least one entry |
| Unique IDs | `spec.policy.chain` | All non-empty IDs must be unique |
| No nested chains | `spec.policy.chain[i]` | Chain entries cannot have type Chain |
| Valid entry policy | `spec.policy.chain[i].policy.*` | Each entry's policy must validate |

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:657-697](), [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:533-617]()

### Cron Expression Validation

Cron expressions are validated using the `github.com/robfig/cron/v3` parser with the following requirements:

- Standard UNIX cron syntax (5 fields: minute, hour, day of month, month, day of week)
- Optional 6th field for seconds
- Timezone specified in separate `timezone` field, not in the cron expression
- No macros like `@hourly`, `@daily` allowed

Example valid cron expressions:
- `"0 18 * * 5"` - Every Friday at 6 PM
- `"*/15 * * * *"` - Every 15 minutes
- `"0 0 * * 1-5"` - Midnight on weekdays

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler.go:622-634]()

## Code Entity Map

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `computeDesiredFleetSize` | [pkg/fleetautoscalers/fleetautoscalers.go:59-95]() | Route policy to appropriate handler |
| `applySchedulePolicy` | [pkg/fleetautoscalers/fleetautoscalers.go]() | Evaluate schedule and apply nested policy |
| `applyChainPolicy` | [pkg/fleetautoscalers/fleetautoscalers.go]() | Iterate chain entries until active policy found |
| `syncFleetAutoscaler` | [pkg/fleetautoscalers/controller.go:306-387]() | Main controller reconciliation loop |
| `updateStatus` | [pkg/fleetautoscalers/controller.go:429-466]() | Update FleetAutoscaler status including LastAppliedPolicy |

### Key Types

| Type | File | Purpose |
|------|------|---------|
| `SchedulePolicy` | [pkg/apis/autoscaling/v1/fleetautoscaler.go:260-270]() | Schedule-based policy configuration |
| `ChainPolicy` | [pkg/apis/autoscaling/v1/fleetautoscaler.go:282]() | Array of prioritized policy entries |
| `Between` | [pkg/apis/autoscaling/v1/fleetautoscaler.go:230-239]() | Date range eligibility window |
| `ActivePeriod` | [pkg/apis/autoscaling/v1/fleetautoscaler.go:242-258]() | Recurring active time periods |
| `InactiveScheduleError` | [pkg/fleetautoscalers/fleetautoscalers.go:52-57]() | Error type for inactive schedules |

**Sources:** [pkg/fleetautoscalers/fleetautoscalers.go:48-95](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:230-282]()

## Testing

### E2E Test Coverage

End-to-end tests for scheduled autoscaling are conditionally executed based on the feature gate setting:

```go
featureWithGate="...&ScheduledAutoscaler=false&..."
```

The test configuration ensures the feature is validated across different Kubernetes versions with the feature both enabled and disabled.

**Sources:** [cloudbuild.yaml:325-326](), [test/e2e/fleetautoscaler_test.go:1-60]()

### Unit Test Fixtures

Test fixtures demonstrate valid configurations:

```go
func scheduleFixture() *FleetAutoscaler {
    return customFixture(SchedulePolicyType)
}

func chainFixture() *FleetAutoscaler {
    return customFixture(ChainPolicyType)
}
```

**Sources:** [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:729-735](), [pkg/apis/autoscaling/v1/fleetautoscaler_test.go:741-867]()

## Migration and Compatibility

### Feature Gate Lifecycle

The `ScheduledAutoscaler` feature gate has progressed through the following stages:

| Version | Stage | Default |
|---------|-------|---------|
| 1.44.0 | Alpha | Disabled |
| 1.51.0 | Beta | Enabled |

**Sources:** [test/upgrade/versionMap.yaml:73-102]()

### Upgrade Considerations

When upgrading to a version with ScheduledAutoscaler enabled:

1. Existing FleetAutoscalers with Buffer, Webhook, Counter, or List policies continue working unchanged
2. Schedule and Chain policy types become available
3. The feature can be disabled by setting `ScheduledAutoscaler=false` in feature gates
4. Validation webhook ensures invalid schedules are rejected at admission time

**Sources:** [pkg/fleetautoscalers/controller.go:183-194](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:588-697]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/util/webhooks/webhooks_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



This page provides quick reference materials for common Agones tasks, configurations, and build operations. For detailed specifications of Custom Resource Definitions, see:
- GameServer specification: [GameServer](#2.2)
- Fleet specification: [Fleet](#2.2)
- FleetAutoscaler specification: [FleetAutoscaler](#2.2)

For deployment and installation instructions, see [Deployment and Installation](#5).

---

## Makefile Targets

Agones uses a comprehensive Makefile-based build system located at [build/Makefile:1-1769](). All build, test, and deployment operations are orchestrated through Make targets.

### Primary Build Targets

| Target | Description | Key Components Built |
|--------|-------------|---------------------|
| `build` | Build all images and SDKs | Calls `build-images` and `build-sdks` |
| `build-images` | Build all Docker images | Controller, extensions, SDK server, ping, allocator, processor |
| `build-sdks` | Build all SDK packages | Node.js, C#, Rust, Unity, Go SDKs |
| `build-chart` | Package Helm chart | Creates versioned chart in `install/helm/bin/` |
| `gen-install` | Generate install.yaml | Renders Helm chart to raw Kubernetes manifests |

**Sources:** [build/Makefile:288-300]()

### Component-Specific Build Targets

```mermaid
graph TB
    subgraph "Controller Component"
        build-controller-binary["build-controller-binary"]
        build-controller-image["build-controller-image"]
        push-controller-image["push-controller-image"]
    end
    
    subgraph "Extensions Component"
        build-extensions-binary["build-extensions-binary"]
        build-extensions-image["build-extensions-image"]
        push-extensions-image["push-extensions-image"]
    end
    
    subgraph "SDK Server Component"
        build-agones-sdk-binary["build-agones-sdk-binary"]
        build-agones-sdk-image["build-agones-sdk-image"]
        push-agones-sdk-image["push-agones-sdk-image"]
    end
    
    subgraph "Allocator Component"
        build-allocator-binary["build-allocator-binary"]
        build-allocator-image["build-allocator-image"]
        push-allocator-image["push-allocator-image"]
    end
    
    subgraph "Ping Component"
        build-ping-binary["build-ping-binary"]
        build-ping-image["build-ping-image"]
        push-ping-image["push-ping-image"]
    end
    
    subgraph "Processor Component"
        build-processor-binary["build-processor-binary"]
        build-processor-image["build-processor-image"]
        push-processor-image["push-processor-image"]
    end
    
    build-controller-binary --> build-controller-image
    build-extensions-binary --> build-extensions-image
    build-agones-sdk-binary --> build-agones-sdk-image
    build-allocator-binary --> build-allocator-image
    build-ping-binary --> build-ping-image
    build-processor-binary --> build-processor-image
```

**Component Build Targets**

| Component | Binary Target | Image Target | Push Target |
|-----------|--------------|--------------|-------------|
| Controller | `build-controller-binary` | `build-controller-image` | `push-controller-image` |
| Extensions | `build-extensions-binary` | `build-extensions-image` | `push-extensions-image` |
| SDK Server | `build-agones-sdk-binary` | `build-agones-sdk-image` | `push-agones-sdk-image` |
| Allocator | `build-allocator-binary` | `build-allocator-image` | `push-allocator-image` |
| Ping | `build-ping-binary` | `build-ping-image` | `push-ping-image` |
| Processor | `build-processor-binary` | `build-processor-image` | `push-processor-image` |

**Sources:** [build/Makefile:487-797]()

### Test Targets

| Target | Description | Scope |
|--------|-------------|-------|
| `test` | Run all tests | Go tests, SDK tests, install.yaml validation, site tests, lint |
| `test-go` | Run Go unit tests | All Go packages under `pkg/`, `sdks/`, `cmd/` |
| `test-sdks` | Run SDK conformance tests | All language SDKs |
| `test-e2e` | Run end-to-end tests | Integration, failure, HA, allocator crash tests |
| `test-e2e-integration` | Run integration E2E tests | Full feature testing with configurable feature gates |
| `test-e2e-failure` | Run controller failure tests | Controller resilience testing |
| `test-e2e-ha-extensions` | Run extensions HA tests | Extensions high availability testing |
| `stress-test-e2e` | Run stress tests | Load testing with configurable stress level |
| `lint` | Run linters | Go linting (golangci-lint) and YAML validation |

**Sources:** [build/Makefile:312-424]()

### Installation and Deployment Targets

| Target | Description | Configuration |
|--------|-------------|---------------|
| `install` | Install Agones via Helm | Deploys to `agones-system` namespace with development settings |
| `uninstall` | Uninstall Agones | Removes Helm release |
| `update-allocation-certs` | Update allocation certificates | Extracts certs to `build/allocation/` |
| `push` | Push all images | Pushes all component images to registry |
| `push-chart` | Push Helm chart | Uploads chart to `gs://agones-chart` |

**Sources:** [build/Makefile:438-486]()

### SDK Build Targets

| SDK | Build Target | Location |
|-----|-------------|----------|
| Node.js | `build-sdk-js` | `sdks/nodejs/` |
| C# | `build-sdk-csharp` | `sdks/csharp/` |
| Rust | `build-sdk-rust` | `sdks/rust/` |
| Unity | `build-sdk-unity` | `sdks/unity/` |
| Go | `build-sdk-go` | `sdks/go/` |
| REST API | `gen-sdk-grpc` | Protobuf generation |

**Sources:** [build/includes/sdk.mk:1-200]()

### Development Environment Targets

| Target | Description | Use Case |
|--------|-------------|----------|
| `minikube-test-cluster` | Create Minikube test cluster | Local development |
| `kind-test-cluster` | Create Kind test cluster | CI/local development |
| `gcloud-test-cluster` | Create GKE test cluster | Cloud testing |
| `minikube-shell` | Open shell in build container | Interactive development |
| `ensure-build-image` | Build/verify build image | Prerequisite for most targets |

**Sources:** [build/includes/minikube.mk:1-100](), [build/includes/kind.mk:1-100](), [build/includes/google-cloud.mk:1-200]()

### Release Targets

| Target | Description | Phase |
|--------|-------------|-------|
| `create-release-branch` | Create release branch | Pre-release |
| `pre-build-release` | Validate and prepare | Pre-release |
| `do-release` | Execute SDK publishing | Release |
| `post-build-release` | Build and push artifacts | Post-release |

**Sources:** [build/includes/release.mk:31-115]()

---

## Port Policies

GameServers support four port allocation policies that control how ports are exposed and allocated. Each policy serves different use cases and has different implications for port management.

```mermaid
graph TB
    subgraph "Dynamic Port Policy"
        Dynamic_Request["GameServer Spec<br/>portPolicy: Dynamic<br/>containerPort: 7654"]
        Dynamic_System["System Allocates<br/>Free hostPort<br/>e.g., hostPort: 7234"]
        Dynamic_Result["Pod Configuration<br/>containerPort: 7654<br/>hostPort: 7234"]
        
        Dynamic_Request --> Dynamic_System
        Dynamic_System --> Dynamic_Result
    end
    
    subgraph "Static Port Policy"
        Static_Request["GameServer Spec<br/>portPolicy: Static<br/>containerPort: 7654<br/>hostPort: 7777"]
        Static_System["System Validates<br/>Port Availability"]
        Static_Result["Pod Configuration<br/>containerPort: 7654<br/>hostPort: 7777"]
        
        Static_Request --> Static_System
        Static_System --> Static_Result
    end
    
    subgraph "Passthrough Port Policy"
        Passthrough_Request["GameServer Spec<br/>portPolicy: Passthrough<br/>containerPort: omitted"]
        Passthrough_System["System Allocates<br/>hostPort: 7234<br/>Sets containerPort = hostPort"]
        Passthrough_Result["Pod Configuration<br/>containerPort: 7234<br/>hostPort: 7234"]
        
        Passthrough_Request --> Passthrough_System
        Passthrough_System --> Passthrough_Result
    end
    
    subgraph "None Port Policy"
        None_Request["GameServer Spec<br/>portPolicy: None<br/>containerPort: 7654"]
        None_System["System Ignores hostPort<br/>Uses containerPort only"]
        None_Result["Pod Configuration<br/>containerPort: 7654<br/>No hostPort binding"]
        
        None_Request --> None_System
        None_System --> None_Result
    end
```

### Port Policy Comparison Table

| Policy | hostPort Behavior | containerPort Behavior | Use Case | Port Range Support |
|--------|------------------|----------------------|----------|-------------------|
| `Dynamic` (default) | System allocates free port from range | User-specified, fixed | Cloud environments, dynamic scaling | Yes (via `range` field) |
| `Static` | User-specified, must be available | User-specified, fixed | On-premise, specific port requirements | No |
| `Passthrough` | System allocates, same as containerPort | Auto-set to match hostPort | SDK-based port discovery | Yes (via `range` field) |
| `None` | Ignored, not bound | User-specified or optional | Service mesh, no direct external access | No |

**Sources:** [site/content/en/docs/Reference/gameserver.md:136-141](), [examples/gameserver.yaml:45-54]()

### Port Policy Configuration Examples

#### Dynamic Port Policy
```yaml
ports:
  - name: default
    portPolicy: Dynamic
    containerPort: 7654
    protocol: UDP
    range: default  # Optional: Beta feature (PortRanges)
```

**Behavior:** System allocates an available `hostPort` from the configured port range (default: 7000-8000). Game clients connect to the allocated `hostPort`. The game server listens on `containerPort` 7654.

**Sources:** [examples/gameserver.yaml:39-62](), [install/helm/agones/values.yaml:350-351]()

#### Static Port Policy
```yaml
ports:
  - name: default
    portPolicy: Static
    containerPort: 7654
    hostPort: 7777
    protocol: UDP
```

**Behavior:** System uses the specified `hostPort` 7777. User must ensure port availability. Game clients connect to port 7777. Suitable for on-premise deployments with fixed port assignments.

**Sources:** [site/content/en/docs/Reference/gameserver.md:32-38]()

#### Passthrough Port Policy
```yaml
ports:
  - name: default
    portPolicy: Passthrough
    # containerPort is NOT specified - will be set automatically
    protocol: UDP
    range: game  # Optional: Beta feature (PortRanges)
```

**Behavior:** System allocates a `hostPort` and sets `containerPort` to the same value. Game server must query the SDK to discover which port to listen on. Useful for flexible port allocation.

**Sources:** [site/content/en/docs/Reference/gameserver.md:139-140]()

#### None Port Policy (Beta)
```yaml
ports:
  - name: default
    portPolicy: None
    containerPort: 7654  # Optional
    protocol: UDP
```

**Behavior:** No `hostPort` binding. Only `containerPort` is configured on the Pod. Used for service mesh scenarios or when external access is not required.

**Sources:** [site/content/en/docs/Reference/gameserver.md:140-141](), [examples/gameserver.yaml:52-53]()

### Port Range Configuration (Beta)

When the `PortRanges` feature gate is enabled, additional port ranges can be configured:

```yaml
# values.yaml
gameservers:
  minPort: 7000
  maxPort: 8000
  additionalPortRanges:
    game: [9000, 10000]
    voice: [11000, 12000]
```

GameServers can then reference specific ranges:

```yaml
ports:
  - name: game
    portPolicy: Dynamic
    containerPort: 7654
    range: game  # Uses ports 9000-10000
  - name: voice
    portPolicy: Dynamic
    containerPort: 8000
    range: voice  # Uses ports 11000-12000
```

**Sources:** [install/helm/agones/values.yaml:352-354]()

---

## Environment Variables and Command-Line Flags

Agones components are configured through a combination of environment variables, command-line flags, and Helm values. This section documents the key configuration options.

### Version Variables

| Variable | Default | Location | Description |
|----------|---------|----------|-------------|
| `VERSION` | `$(base_version)-dev-$(git-hash)` | Makefile | Full version string used for image tags |
| `base_version` | `1.57.0` | Makefile | Base semantic version |
| `REGISTRY` | `local` | Makefile | Docker registry for images |

**Sources:** [build/Makefile:26-111]()

### Build Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `KUBECONFIG` | `~/.kube/config` | Kubectl configuration path |
| `GCP_CLUSTER_NAME` | `test-cluster` | GCP cluster name for testing |
| `GCP_CLUSTER_ZONE` | `us-west1-c` | GCP cluster zone |
| `MINIKUBE_PROFILE` | `agones` | Minikube profile name |
| `KIND_PROFILE` | `agones` | Kind cluster name |
| `GO_BUILD_TAGS` | `none` | Go build tags |
| `WITH_WINDOWS` | `1` | Build Windows images |
| `WITH_ARM64` | `1` | Build ARM64 images |

**Sources:** [build/Makefile:38-82]()

### Test Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GS_TEST_IMAGE` | `us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40` | Game server image for E2E tests |
| `STRESS_TEST_LEVEL` | `20` | Stress test intensity (1-100) |
| `BETA_FEATURE_GATES` | See below | Beta features enabled for testing |
| `ALPHA_FEATURE_GATES` | See below | Alpha features enabled for testing |
| `E2E_USE_GOTESTSUM` | unset | Use gotestsum for E2E tests |

**Beta Feature Gates (enabled in tests):**
```
CountsAndLists=true&
GKEAutopilotExtendedDurationPods=true&
PortPolicyNone=true&
PortRanges=true&
RollingUpdateFix=true&
ScheduledAutoscaler=true&
SidecarContainers=true&
FleetAutoscaleRequestMetaData=true
```

**Alpha Feature Gates (enabled in tests):**
```
PlayerAllocationFilter=true&
PlayerTracking=true&
WasmAutoscaler=true&
Example=true
```

**Sources:** [build/Makefile:69-77]()

### Controller Configuration

The `agones-controller` binary supports the following flags (configured via Helm values):

```mermaid
graph LR
    subgraph "Controller Flags"
        logLevel["--log-level<br/>Default: info"]
        numWorkers["--num-workers<br/>Default: 100"]
        apiServerQPS["--api-server-qps<br/>Default: 400"]
        apiServerQPSBurst["--api-server-qps-burst<br/>Default: 500"]
        certFile["--cert-file"]
        keyFile["--key-file"]
    end
    
    subgraph "Helm Values"
        helm_logLevel["agones.controller.logLevel"]
        helm_numWorkers["agones.controller.numWorkers"]
        helm_qps["agones.controller.apiServerQPS"]
        helm_burst["agones.controller.apiServerQPSBurst"]
        helm_generateTLS["agones.controller.generateTLS"]
    end
    
    helm_logLevel -.->|maps to| logLevel
    helm_numWorkers -.->|maps to| numWorkers
    helm_qps -.->|maps to| apiServerQPS
    helm_burst -.->|maps to| apiServerQPSBurst
    helm_generateTLS -.->|controls| certFile
    helm_generateTLS -.->|controls| keyFile
```

| Helm Value | Flag | Default | Description |
|------------|------|---------|-------------|
| `agones.controller.logLevel` | `--log-level` | `info` | Logging level: info, debug, error, trace |
| `agones.controller.numWorkers` | `--num-workers` | `100` | Number of worker goroutines |
| `agones.controller.apiServerQPS` | `--api-server-qps` | `400` | Kubernetes API QPS limit |
| `agones.controller.apiServerQPSBurst` | `--api-server-qps-burst` | `500` | Kubernetes API burst limit |
| `agones.controller.maxCreationParallelism` | `--max-creation-parallelism` | `16` | Max parallel GameServer creations |
| `agones.controller.maxGameServerCreationsPerBatch` | `--max-gameserver-creations-per-batch` | `64` | Max GameServers created per batch |
| `agones.controller.maxDeletionParallelism` | `--max-deletion-parallelism` | `64` | Max parallel GameServer deletions |
| `agones.controller.maxGameServerDeletionsPerBatch` | `--max-gameserver-deletions-per-batch` | `64` | Max GameServers deleted per batch |
| `agones.controller.maxPodPendingCount` | `--max-pod-pending-count` | `5000` | Max pending Pods before throttling |
| `agones.controller.allocationBatchWaitTime` | `--allocation-batch-wait-time` | `500ms` | Batch wait time for allocations |

**Sources:** [install/helm/agones/values.yaml:86-104]()

### Extensions Configuration

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.extensions.logLevel` | `info` | Logging level |
| `agones.extensions.numWorkers` | `100` | Number of worker goroutines |
| `agones.extensions.apiServerQPS` | `400` | Kubernetes API QPS limit |
| `agones.extensions.apiServerQPSBurst` | `500` | Kubernetes API burst limit |
| `agones.extensions.allocationBatchWaitTime` | `500ms` | Batch wait time for allocations |
| `agones.extensions.webhooks.port` | `8081` | Webhook server port |
| `agones.extensions.http.port` | `8080` | HTTP server port |
| `agones.extensions.hostNetwork` | `false` | Run in host network mode (for AWS EKS) |

**Sources:** [install/helm/agones/values.yaml:110-170]()

### Allocator Configuration

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.allocator.logLevel` | `info` | Logging level |
| `agones.allocator.apiServerQPS` | `400` | Kubernetes API QPS limit |
| `agones.allocator.apiServerQPSBurst` | `500` | Kubernetes API burst limit |
| `agones.allocator.remoteAllocationTimeout` | `10s` | Timeout for single remote allocation |
| `agones.allocator.totalRemoteAllocationTimeout` | `30s` | Total timeout for all remote allocations |
| `agones.allocator.allocationBatchWaitTime` | `500ms` | Batch wait time for allocations |
| `agones.allocator.disableMTLS` | `false` | Disable mutual TLS |
| `agones.allocator.disableTLS` | `false` | Disable TLS entirely |

**Sources:** [install/helm/agones/values.yaml:219-290]()

### SDK Server Configuration

The SDK Server sidecar is configured via the GameServer spec:

| Field | Default | Description |
|-------|---------|-------------|
| `sdkServer.logLevel` | `Info` | Log level: Info, Debug, Error, Trace |
| `sdkServer.grpcPort` | `9357` | gRPC server port |
| `sdkServer.httpPort` | `9358` | HTTP gateway port |

Global SDK configuration via Helm:

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.sdkServer.requestsRateLimit` | `500ms` | Rate limit for SDK requests |
| `agones.image.sdk.cpuRequest` | `30m` | CPU request for SDK sidecar |
| `agones.image.sdk.cpuLimit` | `0` | CPU limit (0 = unlimited) |
| `agones.image.sdk.memoryRequest` | `0` | Memory request (0 = unlimited) |
| `agones.image.sdk.memoryLimit` | `0` | Memory limit (0 = unlimited) |
| `agones.image.sdk.alwaysPull` | `false` | Always pull SDK sidecar image |

**Sources:** [site/content/en/docs/Reference/gameserver.md:64-78](), [install/helm/agones/values.yaml:56-57, 331-337]()

### GameServer Configuration

| Field | Default | Description |
|-------|---------|-------------|
| `gameservers.namespaces` | `["default"]` | Namespaces where GameServers can be created |
| `gameservers.minPort` | `7000` | Minimum port in default range |
| `gameservers.maxPort` | `8000` | Maximum port in default range |
| `gameservers.podPreserveUnknownFields` | `false` | Preserve unknown fields in Pod spec |
| `gameservers.lists.maxItems` | `1000` | Maximum items in a List |

**Sources:** [install/helm/agones/values.yaml:347-357]()

### Feature Gates Configuration

Feature gates are configured via the `agones.featureGates` Helm value as a string of key-value pairs:

```yaml
agones:
  featureGates: "CountsAndLists=true&PlayerTracking=false&WasmAutoscaler=true"
```

**Available Feature Gates:**

| Feature Gate | Stage | Default | Description |
|--------------|-------|---------|-------------|
| `CountsAndLists` | Beta | `true` | Generic tracking (counters, lists) |
| `GKEAutopilotExtendedDurationPods` | Beta | `true` | GKE Autopilot extended duration |
| `PortPolicyNone` | Beta | `true` | None port policy |
| `PortRanges` | Beta | `true` | Additional port ranges |
| `RollingUpdateFix` | Beta | `true` | Rolling update improvements |
| `ScheduledAutoscaler` | Beta | `true` | Schedule-based autoscaling |
| `SidecarContainers` | Beta | `true` | Sidecar container support |
| `FleetAutoscaleRequestMetaData` | Beta | `true` | Fleet metadata in webhook requests |
| `PlayerAllocationFilter` | Alpha | `false` | Player-based allocation filtering |
| `PlayerTracking` | Alpha | `false` | Player capacity tracking |
| `WasmAutoscaler` | Alpha | `false` | WebAssembly autoscaling |
| `Example` | Alpha | `false` | Example feature for testing |

**Sources:** [build/Makefile:71-77](), [install/helm/agones/values.yaml:18]()

---

## SDK Versioning

All SDKs are versioned synchronously with the core Agones release. The version is managed in multiple locations and must be kept in sync.

```mermaid
graph TB
    subgraph "Version Source"
        Makefile["build/Makefile<br/>base_version = 1.57.0"]
    end
    
    subgraph "SDK Versions"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version = 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Helm Chart"
        HelmChart["install/helm/agones/Chart.yaml<br/>version: 1.57.0-dev<br/>appVersion: 1.57.0-dev"]
    end
    
    subgraph "Container Images"
        Images["Image Tags<br/>agones-controller:1.57.0-dev<br/>agones-sdk:1.57.0-dev<br/>etc."]
    end
    
    Makefile -.->|synced with| NodeJS
    Makefile -.->|synced with| CSharp
    Makefile -.->|synced with| Rust
    Makefile -.->|synced with| Unity
    Makefile -.->|synced with| HelmChart
    Makefile -.->|synced with| Images
```

### Version Synchronization Table

| Location | Field | Example Value |
|----------|-------|---------------|
| `build/Makefile` | `base_version` | `1.57.0` |
| `build/Makefile` | `VERSION` | `1.57.0-dev-a1b2c3d` |
| `sdks/nodejs/package.json` | `version` | `1.57.0-dev` |
| `sdks/csharp/sdk/csharp-sdk.csproj` | `<Version>` | `1.57.0-dev` |
| `sdks/csharp/sdk/AgonesSDK.nuspec` | `<version>` | `1.57.0-dev` |
| `sdks/rust/Cargo.toml` | `version` | `1.57.0-dev` |
| `sdks/unity/package.json` | `version` | `1.57.0-dev` |
| `install/helm/agones/Chart.yaml` | `version` | `1.57.0-dev` |
| `install/helm/agones/Chart.yaml` | `appVersion` | `1.57.0-dev` |
| `install/helm/agones/values.yaml` | `agones.image.tag` | `1.57.0-dev` |

**Sources:** [build/Makefile:27-36](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/csharp/sdk/AgonesSDK.nuspec:5](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3](), [install/helm/agones/Chart.yaml:18-19](), [install/helm/agones/values.yaml:324]()

### Container Image Registry

| Image | Registry Path | Purpose |
|-------|--------------|---------|
| Controller | `us-docker.pkg.dev/agones-images/release/agones-controller` | GameServer lifecycle management |
| Extensions | `us-docker.pkg.dev/agones-images/release/agones-extensions` | Webhooks and validations |
| SDK Server | `us-docker.pkg.dev/agones-images/release/agones-sdk` | SDK sidecar container |
| Allocator | `us-docker.pkg.dev/agones-images/release/agones-allocator` | GameServer allocation service |
| Ping | `us-docker.pkg.dev/agones-images/release/agones-ping` | UDP/HTTP ping service |
| Processor | `us-docker.pkg.dev/agones-images/release/agones-processor` | External allocation processor |

**Sources:** [install/helm/agones/values.yaml:323-346](), [build/Makefile:111-116]()

---

## Common Configuration Patterns

### Multi-Architecture Image Build

Agones builds images for multiple architectures (amd64, arm64, Windows):

```mermaid
graph LR
    subgraph "Build Process"
        Binary_AMD64["build-*-binary-linux-amd64"]
        Binary_ARM64["build-*-binary-linux-arm64"]
        Binary_Windows["build-*-binary-windows"]
        
        Image_AMD64["build-*-image-amd64"]
        Image_ARM64["build-*-image-arm64"]
        Image_Windows["build-*-image-windows-*"]
        
        Push_AMD64["push-*-image-amd64"]
        Push_ARM64["push-*-image-arm64"]
        
        Manifest["docker buildx imagetools create<br/>Multi-arch manifest"]
    end
    
    Binary_AMD64 --> Image_AMD64
    Binary_ARM64 --> Image_ARM64
    Binary_Windows --> Image_Windows
    
    Image_AMD64 --> Push_AMD64
    Image_ARM64 --> Push_ARM64
    
    Push_AMD64 --> Manifest
    Push_ARM64 --> Manifest
```

**Architecture Support Flags:**
- `WITH_WINDOWS=1` - Build Windows images (default)
- `WITH_ARM64=1` - Build ARM64 images (default)

**Sources:** [build/Makefile:79-81, 118-144, 275-285]()

### Local Development Override

```bash
# Use local Go toolchain instead of Docker
export LOCAL_GO=1

# Use local zip instead of Docker
export LOCAL_ZIP=1

# Skip race detector (faster builds)
export NO_RACE_DETECTOR=1
```

**Sources:** [build/Makefile:203-219]()

### Custom Registry Configuration

```bash
# Use custom registry
export REGISTRY=myregistry.com/agones

# Use custom Helm chart registry
export CHARTS_REGISTRY=myregistry.com/charts

# Build and push to custom registry
make build push
```

**Sources:** [build/Makefile:105-106]()

---

# Page: Makefile Targets

# Makefile Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/README.md
- build/includes/google-cloud.mk
- build/terraform/gke/module.tf
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/terraform/modules/eks/eks.tf
- install/terraform/modules/gke/cluster.tf
- install/terraform/modules/gke/variables.tf
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json

</details>



This page provides a comprehensive reference of all Makefile targets available in the Agones build system. These targets orchestrate building, testing, and deploying Agones components using Docker-based build environments to ensure consistent builds across platforms.

For information about setting up your development environment, see [Development Environment Setup](#3.1). For detailed workflows using these targets, see [Development Guide](#3).

## Make System Architecture

The Agones build system is organized across multiple Makefile includes, each responsible for different aspects of the build process.

```mermaid
graph TB
    MainMakefile["build/Makefile<br/>Main orchestration"]
    
    subgraph "OS-Specific Includes"
        Linux["includes/linux.mk"]
        MacOS["includes/macos.mk"]
        Windows["includes/windows.mk"]
    end
    
    subgraph "Feature Includes"
        BuildImage["includes/build-image.mk<br/>Build container management"]
        Release["includes/release.mk<br/>Release process"]
        GCloud["includes/google-cloud.mk<br/>GCP/GKE operations"]
        Minikube["includes/minikube.mk<br/>Minikube cluster"]
        Kind["includes/kind.mk<br/>Kind cluster"]
        Website["includes/website.mk<br/>Documentation site"]
        SDK["includes/sdk.mk<br/>SDK compilation"]
        Allocation["includes/allocation.mk<br/>Allocator certificates"]
        Examples["includes/examples.mk<br/>Example game servers"]
    end
    
    MainMakefile -->|includes| BuildImage
    MainMakefile -->|includes| Release
    MainMakefile -->|includes| GCloud
    MainMakefile -->|includes| Minikube
    MainMakefile -->|includes| Kind
    MainMakefile -->|includes| Website
    MainMakefile -->|includes| SDK
    MainMakefile -->|includes| Allocation
    MainMakefile -->|includes| Examples
    
    MainMakefile -->|selects| Linux
    MainMakefile -->|selects| MacOS
    MainMakefile -->|selects| Windows
```

**Sources:** [build/Makefile:243-263]()

## Key Variables

The following variables control build behavior and can be overridden via environment variables or command-line arguments.

| Variable | Default | Description |
|----------|---------|-------------|
| `VERSION` | `{base_version}-dev-{git-sha}` | Version tag for built images |
| `REGISTRY` | `local` | Docker registry for images |
| `KUBECONFIG` | `~/.kube/config` | Path to kubeconfig file |
| `GCP_CLUSTER_NAME` | `test-cluster` | GKE cluster name |
| `GCP_CLUSTER_LOCATION` | `us-west1-c` | GKE cluster zone/region |
| `MINIKUBE_PROFILE` | `agones` | Minikube profile name |
| `KIND_PROFILE` | `agones` | Kind cluster name |
| `BETA_FEATURE_GATES` | See [build/Makefile:72]() | Beta feature gates to enable |
| `ALPHA_FEATURE_GATES` | See [build/Makefile:76]() | Alpha feature gates to enable |
| `WITH_WINDOWS` | `1` | Build Windows images |
| `WITH_ARM64` | `1` | Build ARM64 images |
| `DOCKER_RUN` | Docker run with mounts | Base docker run command |
| `GO_BUILD_TAGS` | `none` | Go build tags |
| `FULL_BUILD` | (unset) | Enable complete rebuild with compression |
| `LOCAL_GO` | (unset) | Use local Go instead of Docker |

**Sources:** [build/Makefile:26-82]()

## Build Targets

### High-Level Build Targets

These are the primary entry points for building Agones components.

| Target | Description |
|--------|-------------|
| `build` | Build all images and SDKs |
| `build-images` | Build all Docker images for Agones components |
| `build-sdks` | Build all language-specific SDK packages |
| `build-debug-images` | Build debug versions of images with symbols |
| `build-chart` | Package Helm chart to `install/helm/bin/` |

**Sources:** [build/Makefile:288-301]()

### Component Binary Targets

Build static binaries for each Agones component. Binaries are output to `cmd/{component}/bin/`.

| Target | Architectures | Output Path |
|--------|---------------|-------------|
| `build-controller-binary` | amd64, arm64 | `cmd/controller/bin/controller.linux.{arch}` |
| `build-extensions-binary` | amd64, arm64 | `cmd/extensions/bin/extensions.linux.{arch}` |
| `build-agones-sdk-binary` | amd64, arm64, darwin-amd64, darwin-arm64, windows-amd64 | `cmd/sdk-server/bin/sdk-server.*` |
| `build-ping-binary` | amd64, arm64 | `cmd/ping/bin/ping.linux.{arch}` |
| `build-allocator-binary` | amd64, arm64 | `cmd/allocator/bin/allocator.linux.{arch}` |
| `build-processor-binary` | amd64, arm64 | `cmd/processor/bin/processor.linux.{arch}` |

**Sources:** [build/Makefile:488-785]()

### Component Image Targets

Build Docker images for Agones components. Images are tagged with `{REGISTRY}/{component}:{VERSION}`.

```mermaid
graph LR
    subgraph "Image Build Flow"
        Binary["build-{component}-binary"]
        Licenses["build-licenses"]
        SrcDist["build-required-src-dist"]
        ImageAMD64["build-{component}-image-amd64"]
        ImageARM64["build-{component}-image-arm64"]
        Manifest["Multi-arch manifest"]
    end
    
    Binary --> ImageAMD64
    Binary --> ImageARM64
    Licenses --> ImageAMD64
    Licenses --> ImageARM64
    SrcDist --> ImageAMD64
    SrcDist --> ImageARM64
    ImageAMD64 --> Manifest
    ImageARM64 --> Manifest
```

| Target | Description |
|--------|-------------|
| `build-controller-image` | Build agones-controller image |
| `build-extensions-image` | Build agones-extensions image |
| `build-agones-sdk-image` | Build agones-sdk sidecar image (Linux + Windows) |
| `build-ping-image` | Build agones-ping image |
| `build-allocator-image` | Build agones-allocator image |
| `build-processor-image` | Build agones-processor image |
| `build-licenses` | Extract third-party licenses |
| `build-required-src-dist` | Tarball MPL-licensed dependencies |

**Sources:** [build/Makefile:538-767]()

### Image Push Targets

Push built images to the configured registry. Multi-architecture manifests are created automatically.

| Target | Description |
|--------|-------------|
| `push` | Push all component images |
| `push-controller-image` | Push controller image with multi-arch manifest |
| `push-extensions-image` | Push extensions image with multi-arch manifest |
| `push-agones-sdk-image` | Push SDK sidecar image with multi-arch manifest |
| `push-ping-image` | Push ping image with multi-arch manifest |
| `push-allocator-image` | Push allocator image with multi-arch manifest |
| `push-processor-image` | Push processor image with multi-arch manifest |

**Sources:** [build/Makefile:436-750]()

## Test Targets

### Unit Test Targets

| Target | Description |
|--------|-------------|
| `test` | Run all tests (Go, SDKs, install YAML, site, Helm lint) |
| `test-go` | Run Go unit tests for all packages |
| `test-build-scripts` | Run unit tests for build scripts |
| `test-sdks` | Run SDK conformance tests (defined in `includes/sdk.mk`) |
| `test-install-yaml` | Verify `install.yaml` is up-to-date |
| `helm-lint` | Lint Helm charts |

**Sources:** [build/Makefile:312-433]()

### End-to-End Test Targets

E2E tests run against a live Kubernetes cluster. These can be run with `E2E_USE_GOTESTSUM=true` to use `gotestsum` for better output formatting.

```mermaid
graph TB
    E2EMain["test-e2e"]
    E2EIntegration["test-e2e-integration<br/>Main feature tests"]
    E2EFailure["test-e2e-failure<br/>Controller failure tests"]
    E2EHA["test-e2e-ha-extensions<br/>Extensions HA tests"]
    E2EAllocatorCrash["test-e2e-allocator-crash<br/>Allocator crash tests"]
    
    E2EMain --> E2EIntegration
    E2EMain --> E2EFailure
    E2EMain --> E2EHA
    E2EMain --> E2EAllocatorCrash
    
    E2EIntegration -.->|uses| FeatureGates["FEATURE_GATES<br/>CLOUD_PRODUCT<br/>GS_TEST_IMAGE"]
    E2EFailure -.->|uses| CloudProduct["CLOUD_PRODUCT"]
    E2EHA -.->|uses| FeatureGates2["FEATURE_GATES"]
    E2EAllocatorCrash -.->|uses| FeatureGates3["FEATURE_GATES"]
```

| Target | Description | Key Variables |
|--------|-------------|---------------|
| `test-e2e` | Run all E2E test suites | |
| `test-e2e-integration` | Run integration tests | `FEATURE_GATES`, `CLOUD_PRODUCT`, `GAMESERVERS_NAMESPACE` |
| `test-e2e-failure` | Test controller failure scenarios | `CLOUD_PRODUCT` |
| `test-e2e-ha-extensions` | Test extensions high availability | `FEATURE_GATES` |
| `test-e2e-allocator-crash` | Test allocator pod deletion | `FEATURE_GATES` |
| `stress-test-e2e` | Run stress tests | `STRESS_TEST_LEVEL` (1-100) |

**Sources:** [build/Makefile:327-424]()

### Linting Targets

| Target | Description |
|--------|-------------|
| `lint` | Run golangci-lint on all Go code and yamllint | 
| `LINT_TIMEOUT` | Override linter timeout (default: 15m) |

**Sources:** [build/Makefile:529-535]()

## Installation and Deployment Targets

### Install/Uninstall

| Target | Description | Key Variables |
|--------|-------------|---------------|
| `install` | Install Agones via Helm to agones-system namespace | `FEATURE_GATES`, `LOG_LEVEL`, `HELM_ARGS` |
| `uninstall` | Uninstall Agones via Helm | |
| `update-allocation-certs` | Extract allocator certificates to `build/allocation/` | `NAMESPACE` |

**Sources:** [build/Makefile:439-485]()

The `install` target uses these defaults:
- `ALWAYS_PULL_SIDECAR=true`
- `IMAGE_PULL_POLICY=Always`
- `PING_SERVICE_TYPE=LoadBalancer`
- `ALLOCATOR_SERVICE_TYPE=LoadBalancer`
- `CRD_CLEANUP=true`
- `LOG_LEVEL=debug`
- `FEATURE_GATES={ALPHA_FEATURE_GATES}`

**Sources:** [build/Makefile:439-473]()

### Minikube Targets

Targets for working with Minikube clusters. Defined in `build/includes/minikube.mk`.

| Target | Description |
|--------|-------------|
| `minikube-test-cluster` | Create Minikube cluster with specified node count |
| `minikube-push` | Push images to Minikube's Docker daemon |
| `minikube-install` | Install Agones to Minikube |
| `minikube-install-debug` | Install debug version of Agones |
| `minikube-shell` | Open shell in Minikube cluster |
| `minikube-transfer-to-kind` | Transfer images from Minikube to Kind |
| `minikube-test-e2e` | Run E2E tests on Minikube |
| `minikube-controller-portforward` | Port-forward to controller for debugging |
| `minikube-gameserver-portforward` | Port-forward to a GameServer |

**Sources:** Reference to `build/includes/minikube.mk` (not in provided files)

### Kind Targets

Targets for working with Kind (Kubernetes in Docker) clusters. Defined in `build/includes/kind.mk`.

| Target | Description |
|--------|-------------|
| `kind-test-cluster` | Create Kind cluster |
| `kind-push` | Load images into Kind cluster |
| `kind-install` | Install Agones to Kind |
| `kind-test-e2e` | Run E2E tests on Kind |
| `kind-shell` | Open shell in Kind environment |

**Sources:** Reference to `build/includes/kind.mk` (not in provided files)

### GKE/GCP Targets

Targets for Google Kubernetes Engine clusters. Defined in `build/includes/google-cloud.mk`.

```mermaid
graph TB
    subgraph "GKE Cluster Creation"
        TestCluster["gcloud-test-cluster<br/>Quick dev cluster"]
        TerraformCluster["gcloud-terraform-cluster<br/>Terraform-managed cluster"]
        TerraformInstall["gcloud-terraform-install<br/>Create + install Agones"]
        E2ECluster["gcloud-e2e-test-cluster<br/>E2E test infrastructure"]
    end
    
    subgraph "Terraform Backend"
        StateBucket["ensure-e2e-infra-state-bucket<br/>Create GCS state bucket"]
        TerraformInit["terraform-init<br/>Initialize Terraform"]
    end
    
    subgraph "Authentication"
        GCloudInit["gcloud-init<br/>Configure gcloud"]
        AuthCluster["gcloud-auth-cluster<br/>Get kubectl credentials"]
        AuthDocker["gcloud-auth-docker<br/>Authenticate to Artifact Registry"]
    end
    
    TerraformInstall --> TerraformInit
    TerraformCluster --> TerraformInit
    E2ECluster --> StateBucket
    E2ECluster --> TerraformInit
```

| Target | Description |
|--------|-------------|
| `gcloud-init` | Initialize gcloud configuration |
| `gcloud-test-cluster` | Create GKE cluster via Terraform |
| `gcloud-auth-cluster` | Get kubectl credentials for GKE cluster |
| `gcloud-auth-docker` | Authenticate Docker to Artifact Registry |
| `gcloud-terraform-cluster` | Create GKE cluster with Agones installed |
| `gcloud-terraform-install` | Create GKE cluster and install current Agones version |
| `gcloud-terraform-destroy-cluster` | Destroy Terraform-managed cluster |
| `gcloud-e2e-test-cluster` | Create E2E test infrastructure |
| `clean-gcloud-e2e-test-cluster` | Destroy E2E test cluster |
| `clean-gcloud-config` | Remove gcloud configuration |

**Sources:** [build/includes/google-cloud.mk:23-199]()

Key GKE cluster variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `GCP_CLUSTER_NAME` | `test-cluster` | Cluster name |
| `GCP_CLUSTER_LOCATION` | `us-west1-c` | Zone or region |
| `GCP_CLUSTER_NODEPOOL_INITIALNODECOUNT` | `4` | Initial node count |
| `GCP_CLUSTER_NODEPOOL_MACHINETYPE` | `e2-standard-4` | Machine type |
| `GCP_CLUSTER_NODEPOOL_AUTOSCALE` | `false` | Enable autoscaling |
| `GCP_CLUSTER_NODEPOOL_MIN_NODECOUNT` | `1` | Min nodes (if autoscaling) |
| `GCP_CLUSTER_NODEPOOL_MAX_NODECOUNT` | `5` | Max nodes (if autoscaling) |
| `GCP_CLUSTER_NODEPOOL_WINDOWSINITIALNODECOUNT` | `0` | Windows node count |

**Sources:** [build/includes/google-cloud.mk:27-47](), [build/includes/google-cloud.mk:121-151]()

## SDK Targets

SDK targets build language-specific SDK packages. These are defined in `build/includes/sdk.mk`.

| Target | Description |
|--------|-------------|
| `build-sdks` | Build all SDK packages |
| `test-sdks` | Run SDK conformance tests |
| `build-sdk-{language}` | Build specific language SDK |
| `gen-sdk-grpc` | Generate gRPC code from proto files |

Supported SDK languages:
- Go (`agones.dev/agones/pkg/sdk`)
- Node.js (`@google-cloud/agones-sdk`)
- C# (NuGet: `AgonesSDK`)
- Rust (crates.io: `agones`)
- Unity (`com.googleforgames.agones`)
- C++, Unreal Engine

SDK versions are synchronized with the Agones version defined in `base_version`:

**Sources:** [build/Makefile:27](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3]()

## Release Targets

Release targets manage the Agones release process. These are defined in `build/includes/release.mk`.

```mermaid
graph LR
    subgraph "Release Phases"
        PreBuild["pre-build-release<br/>Validate and prepare"]
        SDKPublish["SDK Publishing<br/>Manual: npm, NuGet, crates.io"]
        PostBuild["post-build-release<br/>Build images and Helm chart"]
        GitHubRelease["GitHub Release Creation"]
    end
    
    PreBuild --> SDKPublish
    SDKPublish --> PostBuild
    PostBuild --> GitHubRelease
```

| Target | Description |
|--------|-------------|
| `pre-build-release` | Validate examples and deploy previous docs |
| `post-build-release` | Build and push release images and Helm chart |
| `build-chart` | Package Helm chart |
| `push-chart` | Upload Helm chart to GCS bucket |

**Sources:** Reference to `build/includes/release.mk` (not in provided files but mentioned in [build/Makefile:256]())

## Utility Targets

### Build Image Management

The build image is a Docker container with all build tools pre-installed.

| Target | Description |
|--------|-------------|
| `ensure-build-image` | Pull or build the agones-build image |
| `build-build-image` | Build the agones-build image |
| `push-build-image` | Push build image to registry |

**Sources:** Reference to `build/includes/build-image.mk` (mentioned in [build/Makefile:255]())

### Website Targets

| Target | Description |
|--------|-------------|
| `site-server` | Run Hugo development server |
| `site-build` | Build static site |
| `site-test` | Test site links |
| `site-deploy` | Deploy site to production |

**Sources:** Reference to `build/includes/website.mk` (mentioned in [build/Makefile:260]())

### Example Targets

| Target | Description |
|--------|-------------|
| `build-examples` | Build all example game server images |
| `push-examples` | Push example images to registry |

**Sources:** Reference to `build/includes/examples.mk` (mentioned in [build/Makefile:263]())

## Common Workflows

### Local Development Workflow

```mermaid
graph TD
    Start["Start Development"]
    EditCode["Edit Source Code"]
    BuildImages["make build-images"]
    CreateCluster["make minikube-test-cluster<br/>or make kind-test-cluster"]
    PushImages["make minikube-push<br/>or make kind-push"]
    Install["make minikube-install<br/>or make kind-install"]
    Test["make minikube-test-e2e<br/>or make kind-test-e2e"]
    Debug["make minikube-controller-portforward"]
    
    Start --> CreateCluster
    CreateCluster --> EditCode
    EditCode --> BuildImages
    BuildImages --> PushImages
    PushImages --> Install
    Install --> Test
    Test -->|Failures| Debug
    Test -->|Success| EditCode
    Debug --> EditCode
```

**Sources:** [build/README.md:32-49]()

### CI/CD Pipeline Flow

The Cloud Build pipeline (`cloudbuild.yaml`) orchestrates these targets:

1. **PR Validation**: `lint`, `test-go`, `build-images`
2. **E2E Testing**: `test-e2e-integration`, `test-e2e-failure`, `test-e2e-ha-extensions`, `test-e2e-allocator-crash`
3. **Release**: `pre-build-release` → SDK publishing → `post-build-release`

**Sources:** Reference to cloudbuild.yaml workflow (mentioned in high-level diagrams)

### Multi-Architecture Build Flow

```mermaid
graph TB
    Source["Source Code"]
    BinaryAMD64["GO_BUILD_LINUX_AMD64<br/>Build AMD64 binary"]
    BinaryARM64["GO_BUILD_LINUX_ARM64<br/>Build ARM64 binary"]
    
    subgraph "Image Building"
        ImageAMD64["docker build<br/>AMD64 image"]
        ImageARM64["docker buildx build<br/>ARM64 image (with arm64-builder)"]
    end
    
    subgraph "Registry"
        PushAMD64["docker push<br/>{component}-amd64"]
        PushARM64["docker push<br/>{component}-arm64"]
        Manifest["docker buildx imagetools create<br/>Multi-arch manifest"]
    end
    
    Source --> BinaryAMD64
    Source --> BinaryARM64
    BinaryAMD64 --> ImageAMD64
    BinaryARM64 --> ImageARM64
    ImageAMD64 --> PushAMD64
    ImageARM64 --> PushARM64
    PushAMD64 --> Manifest
    PushARM64 --> Manifest
```

**Sources:** [build/Makefile:172-176](), [build/Makefile:549-562](), [build/Makefile:569-579]()

The build system uses `docker buildx` with a dedicated builder for ARM64 images:
- `create-arm64-builder`: Creates `arm64-builder` buildx builder
- `WITH_ARM64=1`: Enables ARM64 builds (default)
- `WITH_WINDOWS=1`: Enables Windows builds (default)

**Sources:** [build/Makefile:79-81](), [build/Makefile:549-550](), [build/Makefile:275-285]()

---

# Page: Port Policies

# Port Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/controller/main.go
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/webhooks/webhooks_test.go
- site/content/en/docs/Reference/agones_crd_api_reference.html
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



## Purpose and Scope

This document describes the four port allocation policies available in Agones for GameServer ports: Static, Dynamic, Passthrough, and None. Port policies determine how network ports are assigned and exposed for game server containers, affecting how game clients connect to GameServer instances.

For information about the broader GameServer lifecycle and pod creation, see [GameServer Lifecycle Management](#6.1). For details on how ports are used during allocation, see [GameServer Allocation](#6.3).

## Overview

Agones supports four distinct port policies that control how container ports and host ports are configured when a GameServer is created. Each policy serves different use cases depending on network requirements and infrastructure constraints.

| Port Policy | Host Port Assignment | Container Port Behavior | Use Case |
|-------------|---------------------|------------------------|----------|
| `Dynamic` | System-assigned from available pool | User-defined, static | Default; cloud environments with dynamic port allocation |
| `Static` | User-defined, fixed | User-defined, static | On-premises or when specific ports required |
| `Passthrough` | System-assigned from available pool | Set to match hostPort | When game server needs to know the assigned port |
| `None` | Not used/exposed | Optional, user-defined | Internal-only or service mesh scenarios |

**Sources:**
- [pkg/apis/agones/v1/gameserver.go:78-92]()
- [site/content/en/docs/Reference/gameserver.md:31-50]()

## Port Policy Constants

The four port policy types are defined as string constants in the GameServer API:

```go
type PortPolicy string

const (
    Static      PortPolicy = "Static"
    Dynamic     PortPolicy = "Dynamic"
    Passthrough PortPolicy = "Passthrough"
    None        PortPolicy = "None"
)
```

**Sources:**
- [pkg/apis/agones/v1/gameserver.go:78-92]()

## Port Allocation Flow by Policy

```mermaid
graph TB
    Start["GameServer Created<br/>State: PortAllocation"]
    
    CheckPolicy{"Port Policy?"}
    
    subgraph "Dynamic Policy"
        DynAlloc["portAllocator.Allocate()<br/>assigns free hostPort"]
        DynSet["containerPort: user-defined<br/>hostPort: system-assigned"]
    end
    
    subgraph "Static Policy"
        StatValidate["Validate hostPort available"]
        StatSet["containerPort: user-defined<br/>hostPort: user-defined"]
        StatFail["Port conflict → Unhealthy"]
    end
    
    subgraph "Passthrough Policy"
        PassAlloc["portAllocator.Allocate()<br/>assigns free hostPort"]
        PassSync["containerPort = hostPort<br/>(mutating webhook)"]
    end
    
    subgraph "None Policy"
        NoneSet["containerPort: optional user-defined<br/>hostPort: ignored"]
    end
    
    CreatePod["State: Creating<br/>Pod creation"]
    
    Start --> CheckPolicy
    
    CheckPolicy -->|"Dynamic"| DynAlloc
    DynAlloc --> DynSet
    DynSet --> CreatePod
    
    CheckPolicy -->|"Static"| StatValidate
    StatValidate -->|"Available"| StatSet
    StatValidate -->|"In Use"| StatFail
    StatSet --> CreatePod
    
    CheckPolicy -->|"Passthrough"| PassAlloc
    PassAlloc --> PassSync
    PassSync --> CreatePod
    
    CheckPolicy -->|"None"| NoneSet
    NoneSet --> CreatePod
```

**Sources:**
- [pkg/gameservers/controller.go:549-570]()
- [pkg/gameservers/controller.go:330-389]()
- [pkg/portallocator/portallocator.go]()

## Static Port Policy

### Behavior

With `Static` port policy, the user explicitly defines both `containerPort` and `hostPort` in the GameServer specification. The system does not allocate ports; instead, it validates that the specified `hostPort` is available on the target node. If the port is already in use, the GameServer will transition to an `Unhealthy` state.

### Configuration Example

```yaml
ports:
  - name: game
    portPolicy: Static
    containerPort: 7654
    hostPort: 7777  # Required for Static policy
    protocol: UDP
```

### Special Handling: TCPUDP Protocol

When using `Static` port policy with `ProtocolTCPUDP`, Agones automatically creates two separate port entries during the Creating state—one for TCP and one for UDP—both using the same host port.

```mermaid
graph LR
    Input["Static Port<br/>Protocol: TCPUDP<br/>hostPort: 7777"]
    
    Split["syncGameServerCreatingState"]
    
    TCP["Port 1:<br/>name-tcp<br/>Protocol: TCP<br/>hostPort: 7777"]
    
    UDP["Port 2:<br/>name-udp<br/>Protocol: UDP<br/>hostPort: 7777"]
    
    Input --> Split
    Split --> TCP
    Split --> UDP
```

**Sources:**
- [pkg/gameservers/controller.go:588-604]()
- [site/content/en/docs/Reference/gameserver.md:38-50]()

### Port Conflict Detection

If a Static port is unavailable on the assigned node, the GameServer becomes `Unhealthy`. This is tested in end-to-end scenarios where multiple GameServers request the same static port on the same node.

**Sources:**
- [test/e2e/gameserver_test.go:261-298]()
- [pkg/gameservers/controller.go:549-570]()

## Dynamic Port Policy

### Behavior

`Dynamic` is the default port policy. The system automatically allocates an available `hostPort` from the configured port range for each GameServer. The `containerPort` remains as specified by the user. Game clients connect using the dynamically assigned `hostPort`, which is communicated through the GameServer status.

### Configuration Example

```yaml
ports:
  - name: default
    portPolicy: Dynamic  # Default, can be omitted
    containerPort: 7654
    range: default  # Optional: port range name
    protocol: UDP
```

### Port Allocation Process

```mermaid
sequenceDiagram
    participant GS as GameServer
    participant Controller as gameservers.Controller
    participant PA as portallocator.Interface
    participant K8s as Kubernetes API
    
    Note over GS: State: PortAllocation
    
    GS->>Controller: syncGameServerPortAllocationState
    Controller->>PA: Allocate(gs)
    PA->>PA: Find free port in range
    PA-->>Controller: Updated GameServer with hostPort
    
    Controller->>K8s: Update GameServer
    Note over GS: Status.Ports[0].Port = assigned hostPort
    Note over GS: State: Creating
    
    alt Port allocation fails
        PA-->>Controller: No ports available
        Controller->>K8s: Update GameServer State: Error
    end
```

**Sources:**
- [pkg/gameservers/controller.go:549-570]()
- [pkg/portallocator/portallocator.go]()

### Port Ranges

Dynamic and Passthrough policies can optionally specify a named port range using the `range` field. The default range is named `"default"`. Port ranges are configured at the controller level via the `--min-port`, `--max-port`, and `--additional-port-ranges` flags.

**Sources:**
- [cmd/controller/main.go:73-75]()
- [site/content/en/docs/Reference/gameserver.md:135]()

### Status Port Representation

For Dynamic policy, the `GameServerPort.Status()` method returns the `hostPort` as the port value:

```go
func (p GameServerPort) Status() GameServerStatusPort {
    // For Dynamic policy
    return GameServerStatusPort{Name: p.Name, Port: p.HostPort}
}
```

**Sources:**
- [pkg/apis/agones/v1/gameserver.go]()
- [pkg/apis/agones/v1/gameserver_test.go:40-84]()

## Passthrough Port Policy

### Behavior

`Passthrough` policy dynamically allocates a `hostPort` (like Dynamic), but additionally sets the `containerPort` to match the allocated `hostPort`. This allows the game server process to discover which port was assigned by reading the `containerPort` value through the SDK, eliminating the need to query external metadata.

### Configuration Example

```yaml
ports:
  - name: gameport
    portPolicy: Passthrough
    containerPort: 7654  # This will be overwritten to match hostPort
    protocol: UDP
```

### Passthrough Implementation Flow

```mermaid
graph TB
    Allocate["portAllocator.Allocate()<br/>assigns hostPort=9999"]
    
    Annotation["Add annotation:<br/>agones.dev/container-passthrough-port-assignment<br/>{'container-name': [portIndex]}"]
    
    CreatePod["Create Pod"]
    
    Webhook["Pod Mutating Webhook<br/>creationMutationHandlerPod"]
    
    Mutate["Set containerPort = hostPort<br/>for each passthrough port"]
    
    Final["Pod created with<br/>containerPort: 9999<br/>hostPort: 9999"]
    
    Allocate --> Annotation
    Annotation --> CreatePod
    CreatePod --> Webhook
    Webhook --> Mutate
    Mutate --> Final
```

The passthrough port assignment is tracked via the `PassthroughPortAssignmentAnnotation` on the GameServer, which stores a JSON map of container names to port indices. During Pod creation, the mutating webhook `creationMutationHandlerPod` reads this annotation and updates the Pod spec to set `containerPort` equal to `hostPort` for each passthrough port.

**Sources:**
- [pkg/gameservers/controller.go:330-389]()
- [pkg/apis/agones/v1/gameserver.go:167]()
- [test/e2e/gameserver_test.go:979-1005]()

### SDK Integration

With Passthrough, game servers can use the SDK to retrieve the assigned port without needing external lookups. The game server code can read the `containerPort` environment variable or configuration, which now matches the externally accessible `hostPort`.

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:139-140]()

## None Port Policy

### Behavior

The `None` port policy (Beta, requires `FeaturePortPolicyNone` feature gate) indicates that the `hostPort` is ignored entirely. Only the optional `containerPort` is used to configure the port on the GameServer instance. This is useful for scenarios where:
- Game servers communicate only within the cluster (e.g., via Kubernetes Services)
- Service mesh handles traffic routing
- No direct external access is needed

### Configuration Example

```yaml
ports:
  - name: internal
    portPolicy: None
    containerPort: 7777  # Optional; used for GameServer status
    # hostPort is ignored
    protocol: TCP
```

### Port Status Behavior

For `None` policy, the `GameServerPort.Status()` method returns the `containerPort` instead of `hostPort`:

```go
func (p GameServerPort) Status() GameServerStatusPort {
    // For None policy
    return GameServerStatusPort{Name: p.Name, Port: p.ContainerPort}
}
```

**Sources:**
- [pkg/apis/agones/v1/gameserver_test.go:65-71]()
- [test/e2e/gameserver_test.go:1007-1025]()

### Feature Gate Requirement

The `None` port policy is protected by the `FeaturePortPolicyNone` feature gate and must be enabled at the controller level to use.

**Sources:**
- [test/e2e/gameserver_test.go:1008-1010]()
- [pkg/apis/agones/v1/gameserver.go:90-91]()

## Port Policy Validation

During GameServer creation, the validation logic checks port policy configurations:

```mermaid
graph TB
    Start["Validate GameServer"]
    
    CheckPorts["For each port in spec.ports"]
    
    Static{"portPolicy == Static?"}
    HostPortDefined{"hostPort defined?"}
    
    None{"portPolicy == None?"}
    NoneGate{"FeaturePortPolicyNone<br/>enabled?"}
    
    Pass["Validation passes"]
    Fail["Validation fails:<br/>field error"]
    
    Start --> CheckPorts
    CheckPorts --> Static
    
    Static -->|Yes| HostPortDefined
    Static -->|No| None
    
    HostPortDefined -->|Yes| None
    HostPortDefined -->|No| Fail
    
    None -->|Yes| NoneGate
    None -->|No| Pass
    
    NoneGate -->|Enabled| Pass
    NoneGate -->|Disabled| Fail
```

**Sources:**
- [pkg/apis/agones/v1/gameserver.go:680-850]()
- [site/content/en/docs/Reference/gameserver.md:136-141]()

## Container Port Mapping

Ports can be mapped to different containers within the GameServer Pod. The `container` field in the port specification identifies which container the port applies to, including sidecar containers with the `ContainerRestartPolicyAlways` restart policy.

**Configuration:**

```yaml
ports:
  - name: main-port
    containerPort: 7654
    portPolicy: Dynamic
    # Defaults to spec.container if omitted
  - name: sidecar-port
    containerPort: 8080
    portPolicy: Dynamic
    container: monitoring-sidecar  # Explicit container name
```

**Sources:**
- [site/content/en/docs/Reference/gameserver.md:40]()
- [test/e2e/gameserver_test.go:707-783]()

## Implementation Components

### Controller Port Allocation

The `gameservers.Controller` manages port allocation during the `syncGameServerPortAllocationState` method:

- Invokes `portAllocator.Allocate()` for Dynamic and Passthrough policies
- Updates GameServer status with allocated ports
- Transitions state to `Creating`

**Key Methods:**
- `syncGameServerPortAllocationState(ctx, gs)` at [pkg/gameservers/controller.go:549-570]()
- `portAllocator.Allocate(gs)` and `portAllocator.DeAllocate(gs)`

### Port Allocator Interface

The `portallocator.Interface` is responsible for:
- Tracking available ports in configured ranges
- Assigning free ports to GameServers
- Releasing ports when GameServers are deleted

Implementations differ by cloud product (Generic, GKE Autopilot) and are instantiated by `controllerHooks.NewPortAllocator()`.

**Sources:**
- [pkg/gameservers/controller.go:99]()
- [pkg/gameservers/controller.go:155]()

### Pod Mutation Webhook

For Passthrough ports, the `creationMutationHandlerPod` webhook intercepts Pod creation requests and modifies the Pod spec:

1. Reads `PassthroughPortAssignmentAnnotation` from the Pod
2. Parses the JSON map of container names to port indices
3. Sets `containerPort` to match `hostPort` for each passthrough port

**Sources:**
- [pkg/gameservers/controller.go:330-389]()

## Usage Considerations

### When to Use Each Policy

| Scenario | Recommended Policy | Rationale |
|----------|-------------------|-----------|
| Cloud environments (GKE, EKS, AKS) | Dynamic | Port allocation managed automatically |
| Fixed networking requirements | Static | Firewall rules or external DNS require known ports |
| Game server needs to know its port | Passthrough | Avoids SDK lookup for port discovery |
| Internal cluster communication only | None | No host port exposure needed |
| Service mesh integration | None | Traffic routing handled externally |

### Static Port Limitations

Static ports can lead to GameServer failures if:
- Multiple GameServers on the same node request the same port
- The specified port is already in use by another process
- Cloud environments (e.g., GKE Autopilot) do not support static port policies

**Sources:**
- [test/e2e/gameserver_test.go:262]()

### Dynamic/Passthrough Port Ranges

Ensure port ranges are configured with sufficient capacity:
- Default range: configured via `--min-port` and `--max-port` flags
- Additional ranges: configured via `--additional-port-ranges` flag

**Sources:**
- [cmd/controller/main.go:73-75]()

## Testing

End-to-end tests validate each port policy:

| Test | Policy | File Reference |
|------|--------|----------------|
| `TestGameServerPassthroughPort` | Passthrough | [test/e2e/gameserver_test.go:979-1005]() |
| `TestGameServerPortPolicyNone` | None | [test/e2e/gameserver_test.go:1007-1025]() |
| `TestUnhealthyGameServersWithoutFreePorts` | Static | [test/e2e/gameserver_test.go:261-298]() |
| `TestCreateConnect` | Dynamic | [test/e2e/gameserver_test.go:55-85]() |

Unit tests verify port status behavior:
- [pkg/apis/agones/v1/gameserver_test.go:40-84]()

**Sources:**
- [test/e2e/gameserver_test.go:55-1025]()
- [pkg/apis/agones/v1/gameserver_test.go:40-84]()

---

# Page: Environment Variables and Flags

# Environment Variables and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/includes/sdk.mk
- cmd/sdk-server/main.go
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



This document provides a comprehensive reference for all environment variables and command-line flags used across Agones components. These variables control runtime behavior, feature enablement, performance tuning, and integration with external systems.

For information about configuring these values via Helm charts, see [Helm Installation](#5.1). For details on feature gates specifically, see [Feature Gates](#4.2).

---

## Configuration Flow

The following diagram illustrates how configuration values flow from Helm charts to running processes:

```mermaid
graph TB
    subgraph "Helm Chart Values"
        HelmValues["values.yaml<br/>agones.controller.logLevel<br/>agones.allocator.apiServerQPS<br/>agones.featureGates"]
    end
    
    subgraph "Kubernetes Manifests"
        ControllerDeploy["controller.yaml<br/>Deployment"]
        AllocatorDeploy["allocation.yaml<br/>Deployment"]
        ExtensionsDeploy["extensions-deployment.yaml<br/>Deployment"]
        PingDeploy["ping.yaml<br/>Deployment"]
    end
    
    subgraph "Container Environment"
        ControllerEnv["Controller Pod<br/>env:<br/>- LOG_LEVEL<br/>- API_SERVER_QPS<br/>- FEATURE_GATES"]
        AllocatorEnv["Allocator Pod<br/>env:<br/>- LOG_LEVEL<br/>- DISABLE_MTLS<br/>- GRPC_PORT"]
        SDKEnv["SDK Server Sidecar<br/>env:<br/>- GAMESERVER_NAME<br/>- POD_NAMESPACE"]
    end
    
    subgraph "Running Processes"
        ControllerProcess["agones-controller<br/>reads env vars"]
        AllocatorProcess["agones-allocator<br/>reads env vars"]
        SDKProcess["sdk-server<br/>parses flags from env"]
    end
    
    HelmValues --> ControllerDeploy
    HelmValues --> AllocatorDeploy
    HelmValues --> ExtensionsDeploy
    HelmValues --> PingDeploy
    
    ControllerDeploy --> ControllerEnv
    AllocatorDeploy --> AllocatorEnv
    ControllerDeploy --> SDKEnv
    
    ControllerEnv --> ControllerProcess
    AllocatorEnv --> AllocatorProcess
    SDKEnv --> SDKProcess
```

**Sources:**
- [install/helm/agones/templates/controller.yaml:117-201]()
- [install/helm/agones/templates/service/allocation.yaml:261-318]()
- [cmd/sdk-server/main.go:284-360]()

---

## SDK Server Flags and Environment Variables

The SDK server runs as a sidecar container in each GameServer Pod. It accepts configuration via both command-line flags and environment variables (with environment variables taking precedence when using viper).

### Command-Line Flags

The SDK server binary (`sdk-server`) uses the following flags, defined in [cmd/sdk-server/main.go:49-71]():

| Flag | Environment Variable | Type | Default | Description |
|------|---------------------|------|---------|-------------|
| `--gameserver-name` | `GAMESERVER_NAME` | string | (required) | Name of the GameServer this sidecar is attached to |
| `--pod-namespace` | `POD_NAMESPACE` | string | (required) | Kubernetes namespace containing the GameServer |
| `--local` | `LOCAL` | bool | `false` | Run in local development mode without K8s connection |
| `--file` / `-f` | `FILE` | string | `""` | Path to local GameServer YAML for local development |
| `--test` | `TEST` | string | `""` | Comma-separated list of SDK methods for conformance testing |
| `--sdk-name` | `SDK_NAME` | string | `""` | SDK name for conformance test logging |
| `--kubeconfig` | `KUBECONFIG` | string | `""` | Path to kubeconfig for out-of-cluster operation |
| `--graceful-termination` | `GRACEFUL_TERMINATION` | bool | `true` | Wait for GameServer shutdown state before exiting |
| `--address` | `ADDRESS` | string | `"localhost"` | Address to bind gRPC and HTTP servers |
| `--grpc-port` | `GRPC_PORT` | int | `9357` | Port for gRPC SDK server |
| `--http-port` | `HTTP_PORT` | int | `9358` | Port for HTTP/REST gateway |
| `--health-port` | `HEALTH_PORT` | int | `8080` | Port for health check endpoint |
| `--delay` | `DELAY` | int | `0` | Seconds to delay before starting (for testing) |
| `--timeout` | `TIMEOUT` | int | `0` | Seconds before auto-shutdown (for testing) |
| `--log-level` | `LOG_LEVEL` | string | `"Info"` | Log level: Debug, Info, Warn, Error |
| `--request-rate-limit` | `REQUEST_RATE_LIMIT` | duration | `"500ms"` | Minimum time between API server requests |

### SDK Server Configuration Diagram

```mermaid
graph LR
    subgraph "GameServer Pod"
        GameContainer["Game Container"]
        SDKSidecar["SDK Server Sidecar"]
        
        subgraph "SDK Server Process"
            FlagParser["parseEnvFlags"]
            GRPCServer["gRPC Server<br/>:9357"]
            HTTPServer["HTTP Gateway<br/>:9358"]
            HealthServer["Health Check<br/>:8080"]
            SDKServerCore["SDKServer<br/>pkg/sdkserver"]
        end
    end
    
    subgraph "Environment"
        EnvVars["GAMESERVER_NAME<br/>POD_NAMESPACE<br/>GRPC_PORT<br/>REQUEST_RATE_LIMIT"]
    end
    
    subgraph "Kubernetes API"
        K8sAPI["GameServer CRD"]
    end
    
    EnvVars -->|viper.BindEnv| FlagParser
    FlagParser --> GRPCServer
    FlagParser --> HTTPServer
    FlagParser --> HealthServer
    FlagParser --> SDKServerCore
    
    GameContainer -->|gRPC/HTTP| GRPCServer
    GameContainer -->|gRPC/HTTP| HTTPServer
    
    SDKServerCore -->|rate limited| K8sAPI
    
    HealthServer -.->|health probes| GameContainer
```

**Sources:**
- [cmd/sdk-server/main.go:284-360]()
- [pkg/sdkserver/sdkserver.go:150-241]()

---

## Controller Environment Variables

The `agones-controller` deployment manages GameServer lifecycle and fleet operations. Environment variables are set in [install/helm/agones/templates/controller.yaml:117-201]().

### Port Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MIN_PORT` | int | From Helm `gameservers.minPort` | Minimum port for GameServer dynamic allocation |
| `MAX_PORT` | int | From Helm `gameservers.maxPort` | Maximum port for GameServer dynamic allocation |
| `ADDITIONAL_PORT_RANGES` | JSON array | `[]` | Additional port ranges (requires `PortRanges` feature gate) |

### SDK Sidecar Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `SIDECAR_IMAGE` | string | From Helm `agones.image.registry` + `agones.image.sdk.name` | Full image path for SDK server sidecar |
| `ALWAYS_PULL_SIDECAR` | bool | From Helm `agones.image.sdk.alwaysPull` | Set imagePullPolicy to Always for SDK sidecar |
| `SIDECAR_CPU_REQUEST` | string | From Helm `agones.image.sdk.cpuRequest` | CPU request for SDK sidecar (e.g., `"30m"`) |
| `SIDECAR_CPU_LIMIT` | string | From Helm `agones.image.sdk.cpuLimit` | CPU limit for SDK sidecar |
| `SIDECAR_MEMORY_REQUEST` | string | From Helm `agones.image.sdk.memoryRequest` | Memory request for SDK sidecar |
| `SIDECAR_MEMORY_LIMIT` | string | From Helm `agones.image.sdk.memoryLimit` | Memory limit for SDK sidecar |
| `SIDECAR_RUN_AS_USER` | int | `1000` | User ID for SDK sidecar security context |
| `SIDECAR_REQUESTS_RATE_LIMIT` | duration | From Helm `agones.sdkServer.requestsRateLimit` | Rate limit for SDK sidecar API requests |
| `SDK_SERVICE_ACCOUNT` | string | From Helm `agones.serviceaccount.sdk.name` | Service account name for SDK sidecar |

### Performance Tuning

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NUM_WORKERS` | int | `100` | Number of worker goroutines per resource type |
| `MAX_CREATION_PARALLELISM` | int | `16` | Max parallel GameServer creation calls in GSS controller |
| `MAX_GAME_SERVER_CREATIONS_PER_BATCH` | int | `64` | Max GameServers created per batch |
| `MAX_DELETION_PARALLELISM` | int | `64` | Max parallel GameServer deletion calls |
| `MAX_GAME_SERVER_DELETIONS_PER_BATCH` | int | `64` | Max GameServers deleted per batch |
| `MAX_POD_PENDING_COUNT` | int | `5000` | Max pending Pods per GameServerSet |
| `API_SERVER_QPS` | int | `400` | Sustained queries per second to Kubernetes API |
| `API_SERVER_QPS_BURST` | int | `500` | Burst queries per second to Kubernetes API |
| `ALLOCATION_BATCH_WAIT_TIME` | duration | `"500ms"` | Wait time between allocation batches in controller mode |

### Observability

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PROMETHEUS_EXPORTER` | bool | From Helm `agones.metrics.prometheusEnabled` | Enable Prometheus metrics on port 8080 `/metrics` |
| `STACKDRIVER_EXPORTER` | bool | From Helm `agones.metrics.stackdriverEnabled` | Enable Google Cloud Stackdriver metrics export |
| `STACKDRIVER_LABELS` | string | From Helm `agones.metrics.stackdriverLabels` | Key-value labels for Stackdriver metrics |
| `GCP_PROJECT_ID` | string | From Helm `agones.metrics.stackdriverProjectID` | GCP project ID for Stackdriver |
| `LOG_LEVEL` | string | `"info"` | Logging level: debug, info, warn, error |
| `LOG_DIR` | string | `"/logs"` | Directory for persistent logs (if enabled) |
| `LOG_SIZE_LIMIT_MB` | int | `10000` | Max total size of logs in MB |

### Runtime Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `FEATURE_GATES` | string | From Helm `agones.featureGates` | URL-encoded feature flags (e.g., `"Example=true&OtherThing=false"`) |
| `CLOUD_PRODUCT` | string | From Helm `agones.cloudProduct` | Cloud provider hint: `auto`, `gke`, `aks`, `eks`, `generic` |
| `POD_NAME` | string | From field ref `metadata.name` | Name of the controller Pod (for logging/metrics) |
| `POD_NAMESPACE` | string | From field ref `metadata.namespace` | Namespace of the controller Pod |
| `CONTAINER_NAME` | string | `"agones-controller"` | Container name (for logging) |
| `LEADER_ELECTION` | bool | `true` (if replicas > 1) | Enable leader election for HA deployments |

**Sources:**
- [install/helm/agones/templates/controller.yaml:117-201]()
- [site/content/en/docs/Installation/Install Agones/helm.md:164-205]()

---

## Allocator Environment Variables

The `agones-allocator` deployment handles GameServerAllocation requests. Environment variables are set in [install/helm/agones/templates/service/allocation.yaml:261-318]().

### Network Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `HTTP_PORT` | int | From Helm `agones.allocator.service.http.targetPort` | HTTP/HTTPS port for allocation service |
| `GRPC_PORT` | int | From Helm `agones.allocator.service.grpc.targetPort` | gRPC port for allocation service |
| `HTTP_UNALLOCATED_STATUS_CODE` | int | From Helm `agones.allocator.service.http.unallocatedStatusCode` | HTTP status code when no GameServer available |

### Security

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DISABLE_MTLS` | bool | From Helm `agones.allocator.disableMTLS` | Disable mutual TLS for remote allocations |
| `DISABLE_TLS` | bool | From Helm `agones.allocator.disableTLS` | Disable all TLS (not recommended) |

### Multi-Cluster Allocation

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `REMOTE_ALLOCATION_TIMEOUT` | duration | From Helm `agones.allocator.remoteAllocationTimeout` | Timeout for single remote allocation call |
| `TOTAL_REMOTE_ALLOCATION_TIMEOUT` | duration | From Helm `agones.allocator.totalRemoteAllocationTimeout` | Total timeout for all remote allocations |

### Performance

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `API_SERVER_QPS` | int | From Helm `agones.allocator.apiServerQPS` | Sustained QPS to Kubernetes API |
| `API_SERVER_QPS_BURST` | int | From Helm `agones.allocator.apiServerQPSBurst` | Burst QPS to Kubernetes API |
| `ALLOCATION_BATCH_WAIT_TIME` | duration | From Helm `agones.allocator.allocationBatchWaitTime` | Wait time for batching allocations |
| `READINESS_SHUTDOWN_DURATION` | duration | Calculated from readiness probe | Duration for graceful shutdown |

### Processor Allocator (Feature Gate)

When the `ProcessorAllocator` feature gate is enabled:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PROCESSOR_MAX_BATCH_SIZE` | int | From Helm `agones.allocator.processor.maxBatchSize` | Max allocations per batch to processor |
| `PROCESSOR_GRPC_ADDRESS` | string | From Helm `agones.allocator.processor.grpc.address` | Address of external processor |
| `PROCESSOR_GRPC_PORT` | int | From Helm `agones.allocator.processor.grpc.port` | Port of external processor |

### Common Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PROMETHEUS_EXPORTER` | bool | From Helm `agones.metrics.prometheusEnabled` | Enable Prometheus metrics |
| `STACKDRIVER_EXPORTER` | bool | From Helm `agones.metrics.stackdriverEnabled` | Enable Stackdriver metrics |
| `GCP_PROJECT_ID` | string | From Helm `agones.metrics.stackdriverProjectID` | GCP project for Stackdriver |
| `STACKDRIVER_LABELS` | string | From Helm `agones.metrics.stackdriverLabels` | Stackdriver metric labels |
| `POD_NAME` | string | From field ref `metadata.name` | Allocator Pod name |
| `POD_NAMESPACE` | string | From field ref `metadata.namespace` | Allocator Pod namespace |
| `CONTAINER_NAME` | string | `"agones-allocator"` | Container name |
| `LOG_LEVEL` | string | From Helm `agones.allocator.logLevel` | Logging level |
| `FEATURE_GATES` | string | From Helm `agones.featureGates` | Feature gate configuration |

**Sources:**
- [install/helm/agones/templates/service/allocation.yaml:261-318]()
- [site/content/en/docs/Installation/Install Agones/helm.md:273-318]()

---

## Extensions Environment Variables

The `agones-extensions` deployment hosts webhooks and API extensions. Environment variables are set in [install/helm/agones/templates/extensions-deployment.yaml:115-133]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PROMETHEUS_EXPORTER` | bool | From Helm `agones.metrics.prometheusEnabled` | Enable Prometheus metrics |
| `STACKDRIVER_EXPORTER` | bool | From Helm `agones.metrics.stackdriverEnabled` | Enable Stackdriver metrics export |
| `STACKDRIVER_LABELS` | string | From Helm `agones.metrics.stackdriverLabels` | Labels for Stackdriver metrics |
| `GCP_PROJECT_ID` | string | From Helm `agones.metrics.stackdriverProjectID` | GCP project ID |
| `NUM_WORKERS` | int | From Helm `agones.extensions.numWorkers` | Worker goroutines for webhook processing |
| `API_SERVER_QPS` | int | From Helm `agones.extensions.apiServerQPS` | Sustained QPS to Kubernetes API |
| `API_SERVER_QPS_BURST` | int | From Helm `agones.extensions.apiServerQPSBurst` | Burst QPS to Kubernetes API |
| `LOG_LEVEL` | string | From Helm `agones.extensions.logLevel` | Logging level |
| `FEATURE_GATES` | string | From Helm `agones.featureGates` | Feature gate configuration |

**Sources:**
- [install/helm/agones/templates/extensions-deployment.yaml:115-133]()
- [site/content/en/docs/Installation/Install Agones/helm.md:295-340]()

---

## Ping Service Environment Variables

The `agones-ping` deployment provides HTTP and UDP ping services for cluster health checks. Environment variables are set in [install/helm/agones/templates/ping.yaml:109-115]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `HTTP_RESPONSE` | string | From Helm `agones.ping.http.response` | Response string for HTTP ping (default: `"ok"`) |
| `UDP_RATE_LIMIT` | int | From Helm `agones.ping.udp.rateLimit` | UDP packets per second per sender (default: `20`) |
| `FEATURE_GATES` | string | From Helm `agones.featureGates` | Feature gate configuration |

**Sources:**
- [install/helm/agones/templates/ping.yaml:109-115]()
- [site/content/en/docs/Installation/Install Agones/helm.md:212-249]()

---

## Common Patterns

### Feature Gates

All Agones components support the `FEATURE_GATES` environment variable, which uses URL query parameter encoding to enable/disable features:

```bash
FEATURE_GATES="PlayerTracking=true&CountsAndLists=true&Example=false"
```

The value is parsed using [strconv.ParseBool()](https://golang.org/pkg/strconv/#ParseBool), which accepts: `1`, `t`, `T`, `true`, `TRUE`, `True`, `0`, `f`, `F`, `false`, `FALSE`, `False`.

For the current list of available feature gates and their stability levels, see [Feature Gates](#4.2).

### Pod Identity Variables

Most Agones components inject these environment variables via Kubernetes downward API:

| Variable | Source | Purpose |
|----------|--------|---------|
| `POD_NAME` | `metadata.name` field reference | Identifies the Pod for logging and metrics |
| `POD_NAMESPACE` | `metadata.namespace` field reference | Identifies the namespace for RBAC and API calls |
| `CONTAINER_NAME` | Static value | Identifies the container within the Pod |

Example from [install/helm/agones/templates/controller.yaml:188-197]():

```yaml
- name: POD_NAME
  valueFrom:
    fieldRef:
      fieldPath: metadata.name
- name: POD_NAMESPACE
  valueFrom:
    fieldRef:
      fieldPath: metadata.namespace
- name: CONTAINER_NAME
  value: "agones-controller"
```

### Metrics Configuration

All components share the same metrics configuration pattern:

```mermaid
graph TB
    subgraph "Helm Values"
        PrometheusEnabled["agones.metrics.prometheusEnabled"]
        StackdriverEnabled["agones.metrics.stackdriverEnabled"]
        ProjectID["agones.metrics.stackdriverProjectID"]
        Labels["agones.metrics.stackdriverLabels"]
    end
    
    subgraph "Environment Variables"
        PromEnv["PROMETHEUS_EXPORTER"]
        StackEnv["STACKDRIVER_EXPORTER"]
        ProjEnv["GCP_PROJECT_ID"]
        LabelEnv["STACKDRIVER_LABELS"]
    end
    
    subgraph "Runtime Behavior"
        PromMetrics["/metrics endpoint<br/>on port 8080"]
        StackMetrics["Export to<br/>Cloud Monitoring"]
    end
    
    PrometheusEnabled --> PromEnv
    StackdriverEnabled --> StackEnv
    ProjectID --> ProjEnv
    Labels --> LabelEnv
    
    PromEnv -->|true| PromMetrics
    StackEnv -->|true| StackMetrics
    ProjEnv --> StackMetrics
    LabelEnv --> StackMetrics
```

**Sources:**
- [install/helm/agones/templates/controller.yaml:150-157]()
- [install/helm/agones/templates/service/allocation.yaml:276-283]()
- [site/content/en/docs/Installation/Install Agones/helm.md:114-128]()

### API Server Rate Limiting

The controller, allocator, and extensions all support rate limiting for Kubernetes API calls:

| Variable | Purpose | Controller Default | Allocator Default | Extensions Default |
|----------|---------|-------------------|-------------------|-------------------|
| `API_SERVER_QPS` | Sustained requests/sec | `400` | Configurable | Configurable |
| `API_SERVER_QPS_BURST` | Burst requests/sec | `500` | Configurable | Configurable |

These use Kubernetes client-go rate limiter to prevent overwhelming the API server. Higher values improve responsiveness but increase API server load.

**Sources:**
- [install/helm/agones/templates/controller.yaml:170-173]()
- [install/helm/agones/templates/service/allocation.yaml:272-275]()

---

## Local Development Mode

The SDK server supports local development mode for testing game server integration without Kubernetes. This is enabled via flags:

```bash
sdk-server --local=true --file=/path/to/gameserver.yaml
```

When `--local=true` is set:
- No Kubernetes connection is established
- GameServer state is loaded from `--file` path
- File watching updates GameServer on changes
- SDK calls modify in-memory state only
- Useful for rapid SDK integration development

The `--test` flag enables conformance testing:

```bash
sdk-server --test="ready,allocate,health,shutdown" --sdk-name="go"
```

This records the sequence of SDK method calls and validates them against the expected sequence.

**Sources:**
- [cmd/sdk-server/main.go:108-130]()
- [pkg/sdkserver/localsdk.go:108-179]()

---

## Environment Variable Resolution

```mermaid
graph TB
    subgraph "Configuration Priority"
        CLI["Command-Line Flag<br/>--grpc-port=9357"]
        Env["Environment Variable<br/>GRPC_PORT=9357"]
        Default["Default Value<br/>9357"]
    end
    
    subgraph "Viper Resolution"
        ViperBind["viper.BindPFlag"]
        ViperEnv["viper.BindEnv"]
        ViperGet["viper.GetInt"]
    end
    
    subgraph "Application"
        Config["config struct<br/>GRPCPort: 9357"]
    end
    
    CLI -->|highest| ViperBind
    Env -->|medium| ViperEnv
    Default -->|lowest| ViperGet
    
    ViperBind --> ViperGet
    ViperEnv --> ViperGet
    ViperGet --> Config
```

The SDK server uses [spf13/viper](https://github.com/spf13/viper) for configuration management with this precedence (highest to lowest):
1. Explicit command-line flag value
2. Environment variable value
3. Default value

Environment variable names are derived from flag names by:
- Converting to uppercase
- Replacing hyphens with underscores
- Example: `--grpc-port` → `GRPC_PORT`

**Sources:**
- [cmd/sdk-server/main.go:284-360]()
- [cmd/sdk-server/main.go:322-339]()