<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 2 Architecture · fetched 2026-11-12 -->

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

