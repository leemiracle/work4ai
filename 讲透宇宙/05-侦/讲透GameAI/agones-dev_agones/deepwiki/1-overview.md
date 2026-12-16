<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 1 Overview · fetched 2026-11-12 -->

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

