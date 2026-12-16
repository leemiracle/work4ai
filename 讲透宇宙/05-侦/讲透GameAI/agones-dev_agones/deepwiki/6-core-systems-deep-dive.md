<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 6 Core Systems Deep Dive · fetched 2026-11-12 -->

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

