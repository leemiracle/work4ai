<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 3 Workspace Management · fetched 2026-11-19 -->

# Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/common-go/kubernetes/kubernetes.go](components/common-go/kubernetes/kubernetes.go)
- [components/common-go/watch/file.go](components/common-go/watch/file.go)
- [components/ws-daemon/pkg/container/container.go](components/ws-daemon/pkg/container/container.go)
- [components/ws-daemon/pkg/controller/mock.go](components/ws-daemon/pkg/controller/mock.go)
- [components/ws-daemon/pkg/controller/snapshot_controller.go](components/ws-daemon/pkg/controller/snapshot_controller.go)
- [components/ws-daemon/pkg/controller/workspace_controller.go](components/ws-daemon/pkg/controller/workspace_controller.go)
- [components/ws-daemon/pkg/controller/workspace_operations.go](components/ws-daemon/pkg/controller/workspace_operations.go)
- [components/ws-daemon/pkg/controller/workspace_provider.go](components/ws-daemon/pkg/controller/workspace_provider.go)
- [components/ws-daemon/pkg/daemon/markunmount.go](components/ws-daemon/pkg/daemon/markunmount.go)
- [components/ws-daemon/pkg/netlimit/config.go](components/ws-daemon/pkg/netlimit/config.go)
- [components/ws-daemon/pkg/netlimit/netlimit.go](components/ws-daemon/pkg/netlimit/netlimit.go)
- [components/ws-manager-api/README.md](components/ws-manager-api/README.md)
- [components/ws-manager-api/core.proto](components/ws-manager-api/core.proto)
- [components/ws-manager-api/go/config/config.go](components/ws-manager-api/go/config/config.go)
- [components/ws-manager-api/go/core.pb.go](components/ws-manager-api/go/core.pb.go)
- [components/ws-manager-api/go/core_grpc.pb.go](components/ws-manager-api/go/core_grpc.pb.go)
- [components/ws-manager-api/go/crd/v1/workspace_types.go](components/ws-manager-api/go/crd/v1/workspace_types.go)
- [components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go](components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go)
- [components/ws-manager-api/go/mock/mock.go](components/ws-manager-api/go/mock/mock.go)
- [components/ws-manager-api/typescript/src/core_grpc_pb.d.ts](components/ws-manager-api/typescript/src/core_grpc_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_grpc_pb.js](components/ws-manager-api/typescript/src/core_grpc_pb.js)
- [components/ws-manager-api/typescript/src/core_pb.d.ts](components/ws-manager-api/typescript/src/core_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_pb.js](components/ws-manager-api/typescript/src/core_pb.js)
- [components/ws-manager-api/typescript/src/promisified-client.ts](components/ws-manager-api/typescript/src/promisified-client.ts)
- [components/ws-manager-mk2/BUILD.yaml](components/ws-manager-mk2/BUILD.yaml)
- [components/ws-manager-mk2/Makefile](components/ws-manager-mk2/Makefile)
- [components/ws-manager-mk2/cmd/sample-workspace/main.go](components/ws-manager-mk2/cmd/sample-workspace/main.go)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml)
- [components/ws-manager-mk2/config/manager/manager.yaml](components/ws-manager-mk2/config/manager/manager.yaml)
- [components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml](components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml)
- [components/ws-manager-mk2/config/webhook/manifests.yaml](components/ws-manager-mk2/config/webhook/manifests.yaml)
- [components/ws-manager-mk2/controllers/create.go](components/ws-manager-mk2/controllers/create.go)
- [components/ws-manager-mk2/controllers/maintenance_controller.go](components/ws-manager-mk2/controllers/maintenance_controller.go)
- [components/ws-manager-mk2/controllers/metrics.go](components/ws-manager-mk2/controllers/metrics.go)
- [components/ws-manager-mk2/controllers/status.go](components/ws-manager-mk2/controllers/status.go)
- [components/ws-manager-mk2/controllers/subscriber_controller.go](components/ws-manager-mk2/controllers/subscriber_controller.go)
- [components/ws-manager-mk2/controllers/suite_test.go](components/ws-manager-mk2/controllers/suite_test.go)
- [components/ws-manager-mk2/controllers/timeout_controller.go](components/ws-manager-mk2/controllers/timeout_controller.go)
- [components/ws-manager-mk2/controllers/timeout_controller_test.go](components/ws-manager-mk2/controllers/timeout_controller_test.go)
- [components/ws-manager-mk2/controllers/workspace_controller.go](components/ws-manager-mk2/controllers/workspace_controller.go)
- [components/ws-manager-mk2/controllers/workspace_controller_test.go](components/ws-manager-mk2/controllers/workspace_controller_test.go)
- [components/ws-manager-mk2/example-config.json](components/ws-manager-mk2/example-config.json)
- [components/ws-manager-mk2/go.mod](components/ws-manager-mk2/go.mod)
- [components/ws-manager-mk2/go.sum](components/ws-manager-mk2/go.sum)
- [components/ws-manager-mk2/main.go](components/ws-manager-mk2/main.go)
- [components/ws-manager-mk2/pkg/constants/constants.go](components/ws-manager-mk2/pkg/constants/constants.go)
- [components/ws-manager-mk2/service/manager.go](components/ws-manager-mk2/service/manager.go)
- [install/installer/pkg/components/ws-manager-mk2/configmap.go](install/installer/pkg/components/ws-manager-mk2/configmap.go)
- [install/installer/pkg/components/ws-manager-mk2/deployment.go](install/installer/pkg/components/ws-manager-mk2/deployment.go)
- [test/tests/components/ws-manager/maintenence_test.go](test/tests/components/ws-manager/maintenence_test.go)

</details>



## Purpose and Scope

This document describes Gitpod's Workspace Management system, which is responsible for the lifecycle of development workspaces from creation to deletion. It covers how workspaces are created, initialized, monitored, and terminated, as well as the components responsible for these operations. The system includes Custom Resource Definitions (CRDs), controllers, services, and processes that together enable the creation and management of cloud development environments.

For content management within workspaces, see [Content System](#4).
For IDE integration with workspaces, see [IDE Integration](#6).

## System Architecture

Workspace Management in Gitpod follows a Kubernetes-native design pattern, leveraging custom controllers, CRDs, and various interconnected services.

```mermaid
flowchart TB
    Client["Client"]
    WSMService["WorkspaceManagerServer"]
    K8sAPI["Kubernetes API"]
    WSReconciler["WorkspaceReconciler"]
    WSDaemon["WorkspaceDaemon"]
    Supervisor["Supervisor"]
    
    Client --"1. StartWorkspace"--> WSMService
    WSMService --"2. Create Workspace CR"--> K8sAPI
    K8sAPI --"3. Watch Events"--> WSReconciler
    WSReconciler --"4. Create Pod"--> K8sAPI
    WSReconciler --"5. Init Workspace"--> WSDaemon
    WSDaemon --"6. Manage Content"--> Supervisor
    Supervisor --"7. Start IDE/Terminal"--> Supervisor
    Supervisor --"8. Status Updates"--> WSDaemon
    WSDaemon --"9. Status Updates"--> WSReconciler
    WSReconciler --"10. Update Workspace CR"--> K8sAPI
    K8sAPI --"11. Watch Events"--> WSMService
    WSMService --"12. Status Updates"--> Client
```

Sources: [components/ws-manager-mk2/controllers/workspace_controller.go](), [components/ws-manager-mk2/service/manager.go](), [components/supervisor/pkg/supervisor/supervisor.go](), [components/ws-daemon/pkg/controller/workspace_controller.go]()

### Key Components

#### Workspace Custom Resource Definition (CRD)
Defines the Kubernetes resource representing a workspace, storing its specification and current status.

#### WorkspaceReconciler
Kubernetes controller that reconciles Workspace CRs, creating pods and managing their lifecycle.

#### WorkspaceManagerServer
gRPC service providing APIs for workspace management operations (start, stop, describe, etc.).

#### Supervisor
Process running inside each workspace container that manages the workspace's internal operations.

#### Workspace Daemon (ws-daemon)
Node-level daemon handling workspace content operations like initialization and backup.

## Workspace Lifecycle

Workspaces follow a well-defined lifecycle with distinct phases and tracked conditions.

```mermaid
stateDiagram-v2
    [*] --> Pending: CreateWorkspace
    Pending --> Creating: Pod Scheduled
    Creating --> Initializing: Images Pulled
    Initializing --> Running: Content Ready & IDE Ready
    Running --> Stopping: StopWorkspace/Timeout
    Stopping --> Stopped: Backup Complete
    Stopped --> [*]: Garbage Collection
    
    Creating --> Failed: Image Pull Error
    Initializing --> Failed: Init Error
    Running --> Failed: Runtime Error
    
    note right of Pending: "WorkspaceReconciler creates Pod"
    note right of Creating: "containerd pulls images"
    note right of Initializing: "Supervisor initializes content"
    note right of Running: "Workspace is active"
    note right of Stopping: "ws-daemon backs up content"
    note right of Stopped: "WorkspaceReconciler removes finalizers"
```

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:497-509](), [components/ws-manager-mk2/controllers/status.go]()

### Workspace Phases

Workspaces transition through these phases, defined in the workspace CRD:

| Phase | Description |
|-------|-------------|
| `Pending` | Workspace pod is being scheduled |
| `Creating` | Container images are being pulled |
| `Initializing` | Content initialization and IDE startup |
| `Running` | Workspace is operational |
| `Stopping` | Workspace is shutting down, content backup in progress |
| `Stopped` | Workspace has been terminated |

### Workspace Conditions

Conditions track various states and events throughout a workspace's lifecycle:

| Condition | Description |
|-----------|-------------|
| `ContentReady` | Content initialization completed |
| `EverReady` | Workspace has reached the Ready state at least once |
| `Deployed` | Workspace pod is currently deployed |
| `Failed` | Workspace has failed |
| `Timeout` | Workspace has timed out |
| `FirstUserActivity` | First user activity recorded |
| `Closed` | Workspace tab was closed |
| `StoppedByRequest` | Workspace was explicitly stopped |
| `BackupComplete` | Content backup completed successfully |
| `BackupFailure` | Content backup failed |
| `NodeDisappeared` | Node running the workspace disappeared |
| `PodRejected` | Workspace pod was rejected by the node |
| `ContainerRunning` | Workspace container is running |

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:268-333](), [components/ws-manager-mk2/controllers/status.go:136-247]()

## Workspace Custom Resource

The Workspace CR defines the specification and tracks the status of each workspace:

```mermaid
classDiagram
    class Workspace {
        +WorkspaceSpec spec
        +WorkspaceStatus status
    }
    
    class WorkspaceSpec {
        +Ownership ownership
        +WorkspaceType type
        +String class
        +WorkspaceImages image
        +byte[] initializer
        +String workspaceLocation
        +GitSpec git
        +TimeoutSpec timeout
        +AdmissionSpec admission
        +PortSpec[] ports
        +String SSHGatewayCAPublicKey
    }
    
    class WorkspaceStatus {
        +int podStarts
        +int podRecreated
        +String url
        +String ownerToken
        +WorkspacePhase phase
        +Condition[] conditions
        +WorkspaceRuntimeStatus runtime
        +StorageStatus storage
        +Time lastActivity
    }
    
    class Ownership {
        +String owner
        +String workspaceID
        +String team
    }
    
    Workspace *-- WorkspaceSpec
    Workspace *-- WorkspaceStatus
    WorkspaceSpec *-- Ownership
```

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:28-500]()

### WorkspaceSpec Highlights

- `type`: Regular, Prebuild, or ImageBuild
- `class`: Resource class (CPU, memory, storage)
- `image`: Workspace and IDE images
- `initializer`: Serialized content initializer configuration
- `timeout`: Idle timeout configuration
- `ports`: Port forwarding configurations

### WorkspaceStatus Highlights

- `phase`: Current lifecycle phase
- `conditions`: Various condition flags
- `runtime`: Information about the running workspace (node, pod name, etc.)
- `url`: The URL to access the workspace
- `lastActivity`: Timestamp of last workspace activity

## WorkspaceReconciler

The Workspace Controller reconciles Workspace resources, ensuring the actual state matches the desired state.

```mermaid
flowchart TB
    Reconcile["Reconcile()"] --> GetWorkspace["Get Workspace"]
    GetWorkspace --> ListPods["listWorkspacePods()"]
    ListPods --> UpdateStatus["updateWorkspaceStatus()"]
    UpdateStatus --> ActOnStatus["actOnStatus()"]
    
    subgraph "ActOnStatus Operations"
        direction TB
        CreatePod["createWorkspacePod()"]
        DeletePod["deleteWorkspacePod()"]
        DeleteSecrets["deleteWorkspaceSecrets()"]
        
        ActOnStatus --> CreatePod
        ActOnStatus --> DeletePod
        ActOnStatus --> DeleteSecrets
    end
    
    subgraph "Pod Creation"
        direction TB
        StartContext["newStartWorkspaceContext()"]
        DefinitePod["createDefiniteWorkspacePod()"]
        CombineTemplates["combineDefiniteWorkspacePodWithTemplate()"]
        
        CreatePod --> StartContext
        CreatePod --> DefinitePod
        CreatePod --> CombineTemplates
    end
```

Sources: [components/ws-manager-mk2/controllers/workspace_controller.go:99-167](), [components/ws-manager-mk2/controllers/workspace_controller.go:182-380]()

Key responsibilities:
- Creating workspace pods based on specifications
- Updating workspace status based on pod status
- Handling workspace failures and recreating pods if necessary
- Managing workspace timeouts
- Cleaning up resources when workspaces are stopped

### Status Management

The controller updates workspace status based on pod state, content readiness, and IDE readiness:

```go
func (r *WorkspaceReconciler) updateWorkspaceStatus(ctx context.Context, workspace *workspacev1.Workspace, pods *corev1.PodList, cfg *config.Configuration) (err error) {
    // Update status based on pod phase, content initialization, IDE readiness, etc.
    // Set appropriate conditions based on state
}
```

Sources: [components/ws-manager-mk2/controllers/status.go:52-277]()

## WorkspaceManagerServer

The Workspace Manager Service provides gRPC APIs for managing workspaces:

```mermaid
classDiagram
    class WorkspaceManagerServer {
        +StartWorkspace(req StartWorkspaceRequest) StartWorkspaceResponse
        +StopWorkspace(req StopWorkspaceRequest) StopWorkspaceResponse
        +GetWorkspaces(req GetWorkspacesRequest) GetWorkspacesResponse
        +DescribeWorkspace(req DescribeWorkspaceRequest) DescribeWorkspaceResponse
        +MarkActive(req MarkActiveRequest) MarkActiveResponse
        +Subscribe(req SubscribeRequest) stream SubscribeResponse
        +SetTimeout(req SetTimeoutRequest) SetTimeoutResponse
        +ControlPort(req ControlPortRequest) ControlPortResponse
        +OnWorkspaceReconcile(ws *Workspace)
    }
```

Sources: [components/ws-manager-mk2/service/manager.go:72-90](), [components/ws-manager-api/core.proto]()

### StartWorkspace

Creates a new workspace based on the request parameters:

```go
func (wsm *WorkspaceManagerServer) StartWorkspace(ctx context.Context, req *wsmanapi.StartWorkspaceRequest) (resp *wsmanapi.StartWorkspaceResponse, err error) {
    // Create workspace CR with appropriate spec
    // Wait for workspace URL to be available
    // Return workspace URL and owner token
}
```

Sources: [components/ws-manager-mk2/service/manager.go:105-339]()

### StopWorkspace

Stops a running workspace:

```go
func (wsm *WorkspaceManagerServer) StopWorkspace(ctx context.Context, req *wsmanapi.StopWorkspaceRequest) (res *wsmanapi.StopWorkspaceResponse, err error) {
    // Set StoppedByRequest condition with grace period
    // Return success response
}
```

Sources: [components/ws-manager-mk2/service/manager.go:400-434]()

## Supervisor

The Supervisor runs inside each workspace container and manages its operations:

```mermaid
flowchart TB
    Run["Run()"] --> ContentInit["startContentInit()"]
    Run --> IDEWatch["startAndWatchIDE()"]
    Run --> API["startAPIEndpoint()"]
    Run --> SSH["startSSHServer()"]
    
    subgraph "Services"
        direction TB
        StatusSvc["statusService"]
        TerminalSvc["terminalService"]
        PortSvc["portService"]
        ControlSvc["controlService"]
        TokenSvc["tokenService"]
        
        API --> StatusSvc
        API --> TerminalSvc
        API --> PortSvc
        API --> ControlSvc
        API --> TokenSvc
    end
    
    subgraph "Content Init"
        direction TB
        PrepareInit["prepareInitializer()"]
        InitWorkspace["WorkspaceOperations.InitWorkspace()"]
        
        ContentInit --> PrepareInit
        PrepareInit --> InitWorkspace
    end
```

Sources: [components/supervisor/pkg/supervisor/supervisor.go:162-544]()

Key responsibilities:

1. **Content Initialization**: Initializing workspace content based on the provided initializer (git clone, snapshot, etc.)
   
2. **IDE Management**: Starting and monitoring the IDE process

3. **API Services**: Providing internal APIs for workspace interaction
   - Status service: Reports IDE, content, and port status
   - Terminal service: Provides terminal access
   - Port service: Manages port forwarding
   - Token service: Manages authentication tokens

4. **SSH Access**: Providing SSH access to the workspace

### SSH Server

The Supervisor includes an SSH server for remote access:

```go
func (s *sshServer) listenAndServe() error {
    // Listen on configured port
    // For each connection, launch OpenSSH server process
    // Configure SSH with appropriate keys and environment
}
```

Sources: [components/supervisor/pkg/supervisor/ssh.go:74-88]()

## Workspace Daemon Controller

The Workspace Daemon's controller handles workspace content operations:

```mermaid
flowchart TB
    Reconcile["Reconcile()"] --> GetPhase["Get Workspace Phase"]
    GetPhase -->|"Creating/Initializing"| HandleInit["handleWorkspaceInit()"]
    GetPhase -->|"Running"| HandleRunning["handleWorkspaceRunning()"]
    GetPhase -->|"Stopping"| HandleStop["handleWorkspaceStop()"]
    
    HandleInit --> InitWorkspace["WorkspaceOperations.InitWorkspace()"]
    HandleRunning --> SetupWorkspace["WorkspaceOperations.SetupWorkspace()"]
    HandleStop --> BackupWorkspace["WorkspaceOperations.BackupWorkspace()"]
```

Sources: [components/ws-daemon/pkg/controller/workspace_controller.go:118-147](), [components/ws-daemon/pkg/controller/workspace_controller.go:164-374]()

Key operations:

1. **Workspace Initialization**: Sets up the workspace content based on the initializer
   ```go
   func (wsc *WorkspaceController) handleWorkspaceInit(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Prepare initializer
       // Initialize workspace content
       // Update workspace status
   }
   ```

2. **Workspace Setup**: Configures the workspace environment when it's running
   ```go
   func (wsc *WorkspaceController) handleWorkspaceRunning(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Get image info
       // Set up workspace environment
   }
   ```

3. **Workspace Backup**: Backs up workspace content when it's stopping
   ```go
   func (wsc *WorkspaceController) handleWorkspaceStop(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Check if backup is needed
       // Back up workspace content
       // Update workspace status
   }
   ```

Sources: [components/ws-daemon/pkg/controller/workspace_operations.go]()

## Metrics and Monitoring

Workspace management metrics are collected to monitor system performance:

| Metric | Description |
|--------|-------------|
| `workspace_startup_seconds` | Time taken for workspace to start |
| `workspace_pending_seconds` | Time spent in Pending phase |
| `workspace_creating_seconds` | Time spent in Creating phase |
| `workspace_starts_failure_total` | Count of workspace start failures |
| `workspace_failure_total` | Count of workspace failures |
| `workspace_stops_total` | Count of workspace stops by reason |
| `workspace_backups_total` | Count of workspace backups |
| `workspace_backups_failure_total` | Count of backup failures |
| `workspace_restores_total` | Count of workspace content restores |
| `workspace_restores_failure_total` | Count of restore failures |

Sources: [components/ws-manager-mk2/controllers/metrics.go:26-39]()

## Configuration

Workspace management is configured through settings defined in the Configuration struct:

```go
// Configuration configures the ws-manager configuration
type Configuration struct {
    // Namespace is the kubernetes namespace the workspace manager operates in
    Namespace string `json:"namespace"`
    // SecretsNamespace is the kubernetes namespace which contains workspace secrets
    SecretsNamespace string `json:"secretsNamespace"`
    // WorkspaceURLTemplate is a Go template for workspace URLs
    WorkspaceURLTemplate string `json:"urlTemplate"`
    // WorkspacePortURLTemplate is a Go template for workspace port URLs
    WorkspacePortURLTemplate string `json:"portUrlTemplate"`
    // WorkspaceHostPath is the path on the node where workspace data resides
    WorkspaceHostPath string `json:"workspaceHostPath"`
    // TimeoutSettings configure workspace timeouts
    Timeouts WorkspaceTimeoutConfiguration `json:"timeouts"`
    // WorkspaceClasses defines the available resource classes
    WorkspaceClasses map[string]WorkspaceClass `json:"workspaceClasses"`
    // ... many other configuration settings
}
```

Sources: [components/ws-manager-api/go/config/config.go:77-111]()

## Workspace Types and Classes

Workspaces can be created with different types and resource classes:

### Workspace Types

| Type | Description |
|------|-------------|
| `Regular` | Standard interactive workspace |
| `Prebuild` | Workspace for prebuilding content |
| `ImageBuild` | Workspace for building container images |

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:84-87]()

### Workspace Classes

Workspaces can be created with different resource classes, defined in configuration:

| Class | Description |
|-------|-------------|
| `g1-standard` | Default class with balanced resources |
| `g1-large` | Class with more CPU and memory |
| `g1-xlarge` | Class with maximum resources |

Each class defines:
- CPU limits and requests
- Memory limits and requests
- Storage quota
- Container configuration templates

Sources: [components/ws-manager-api/go/config/config.go:30-31](), [install/installer/pkg/components/ws-manager-mk2/configmap.go]()

---

