<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 4 Deployment System · fetched 2026-11-19 -->

# Deployment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/diag/validator/pod.go](pkg/diag/validator/pod.go)
- [pkg/diag/validator/pod_test.go](pkg/diag/validator/pod_test.go)
- [pkg/diag/validator/resource.go](pkg/diag/validator/resource.go)
- [pkg/diag/validator/resource_test.go](pkg/diag/validator/resource_test.go)
- [pkg/skaffold/deploy/deploy.go](pkg/skaffold/deploy/deploy.go)
- [pkg/skaffold/deploy/kubectl/cli.go](pkg/skaffold/deploy/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli.go](pkg/skaffold/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli_test.go](pkg/skaffold/kubectl/cli_test.go)
- [pkg/skaffold/runner/deploy.go](pkg/skaffold/runner/deploy.go)
- [pkg/skaffold/runner/deploy_test.go](pkg/skaffold/runner/deploy_test.go)
- [pkg/skaffold/runner/notification.go](pkg/skaffold/runner/notification.go)
- [pkg/skaffold/runner/timings.go](pkg/skaffold/runner/timings.go)
- [pkg/skaffold/runner/timings_test.go](pkg/skaffold/runner/timings_test.go)

</details>



The Deployment System is responsible for taking built container images and deploying them to Kubernetes clusters. This system is a core component of Skaffold's pipeline that works in conjunction with the Build System to enable the full container application lifecycle. It provides abstractions over multiple deployment methods (kubectl, Helm, Kustomize) while offering a unified interface for deployment operations, status checking, and resource management.

## Architecture Overview

The Deployment System follows a modular design with clearly defined interfaces and implementations, allowing for different deployment strategies while maintaining a consistent API.

### Deployment System Component Architecture

```mermaid
graph TD
    subgraph "SkaffoldRunner Layer"
        Runner["SkaffoldRunner<br/>runner.SkaffoldRunner"]
        DeployMethod["Deploy()<br/>runner/deploy.go:66"]
        DeployAndLogMethod["DeployAndLog()<br/>runner/deploy.go:37"]
    end

    subgraph "Deployer Interface"
        DeployerIface["deploy.Deployer<br/>interface"]
        DeployOp["Deploy()"]
        CleanupOp["Cleanup()"]
        DependenciesOp["Dependencies()"]
        RegisterLocalOp["RegisterLocalImages()"]
    end

    subgraph "Associated Components"
        StatusMon["status.Monitor<br/>GetStatusMonitor()"]
        LoggerComp["log.Logger<br/>GetLogger()"]
        AccessorComp["access.Accessor<br/>GetAccessor()"]
        SyncerComp["sync.Syncer<br/>GetSyncer()"]
        DebuggerComp["debug.Debugger<br/>GetDebugger()"]
    end

    subgraph "Concrete Implementations"
        KubectlDep["kubectl.Deployer<br/>deploy/kubectl"]
        HelmDep["helm.Deployer<br/>deploy/helm"]
        KustomizeDep["kustomize.Deployer<br/>deploy/kustomize"]
    end

    subgraph "CLI Wrappers"
        KubectlCLI["kubectl.CLI<br/>kubectl/cli.go:28"]
        HelmCLI["helm CLI"]
        KustomizeCLI["kustomize CLI"]
    end

    subgraph "Decorators"
        WithTimingsDec["withTimings<br/>runner/timings.go:51"]
        WithNotifDec["withNotification<br/>runner/notification.go:41"]
    end

    Runner --> DeployMethod
    Runner --> DeployAndLogMethod
    
    DeployMethod --> DeployerIface
    DeployAndLogMethod --> DeployerIface
    
    DeployerIface --> DeployOp
    DeployerIface --> CleanupOp
    DeployerIface --> DependenciesOp
    DeployerIface --> RegisterLocalOp
    
    DeployerIface --> StatusMon
    DeployerIface --> LoggerComp
    DeployerIface --> AccessorComp
    DeployerIface --> SyncerComp
    DeployerIface --> DebuggerComp
    
    WithTimingsDec --> |"wraps"| DeployerIface
    WithNotifDec --> |"wraps"| DeployerIface
    
    KubectlDep --> |"implements"| DeployerIface
    HelmDep --> |"implements"| DeployerIface
    KustomizeDep --> |"implements"| DeployerIface
    
    KubectlDep --> KubectlCLI
    HelmDep --> HelmCLI
    KustomizeDep --> KustomizeCLI
    
    KubectlCLI --> K8sAPI["Kubernetes API"]
    HelmCLI --> K8sAPI
    KustomizeCLI --> K8sAPI
```

Sources: [pkg/skaffold/deploy/deploy.go:32-69](), [pkg/skaffold/runner/deploy.go:37-64](), [pkg/skaffold/runner/deploy.go:66-141](), [pkg/skaffold/kubectl/cli.go:28-36]()
</thinking>

## Core Interface: Deployer

The `Deployer` interface defined in [pkg/skaffold/deploy/deploy.go:34-69]() is the central abstraction of the Deployment System. It defines the contract that all deployer implementations must fulfill.

### Deployer Interface Methods

```mermaid
classDiagram
    class Deployer {
        <<interface>>
        +Deploy(context.Context, io.Writer, []graph.Artifact, manifest.ManifestListByConfig) error
        +Dependencies() ([]string, error)
        +Cleanup(context.Context, io.Writer, bool, manifest.ManifestListByConfig) error
        +GetDebugger() debug.Debugger
        +GetLogger() log.Logger
        +GetAccessor() access.Accessor
        +GetSyncer() sync.Syncer
        +TrackBuildArtifacts([]graph.Artifact, []graph.Artifact)
        +RegisterLocalImages([]graph.Artifact)
        +GetStatusMonitor() status.Monitor
        +ConfigName() string
    }

    class KubectlDeployer {
        +CLI *kubectl.CLI
        +Flags latest.KubectlFlags
        +forceDeploy bool
        +waitForDeletions config.WaitForDeletions
        +previousApply manifest.ManifestList
    }

    class HelmDeployer {
        +releases []latest.HelmRelease
    }

    class KustomizeDeployer {
        +paths []string
    }

    Deployer <|.. KubectlDeployer : implements
    Deployer <|.. HelmDeployer : implements
    Deployer <|.. KustomizeDeployer : implements
```

Sources: [pkg/skaffold/deploy/deploy.go:34-69](), [pkg/skaffold/deploy/kubectl/cli.go:42-49]()

## Core Interface: Deployer

The `Deployer` interface is the central abstraction of the Deployment System. It defines the contract that all deployer implementations must fulfill.

```mermaid
classDiagram
    class Deployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        +GetDebugger() Debugger
        +GetLogger() Logger
        +GetAccessor() Accessor
        +GetSyncer() Syncer
        +TrackBuildArtifacts(builds, deployedImages) void
        +RegisterLocalImages(images) void
        +GetStatusMonitor() Monitor
        +ConfigName() string
    }

    class KubectlDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    class HelmDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    class KustomizeDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    Deployer <|-- KubectlDeployer
    Deployer <|-- HelmDeployer
    Deployer <|-- KustomizeDeployer
```

Sources: [pkg/skaffold/deploy/deploy.go:34-69](), [pkg/skaffold/deploy/kubectl/cli.go:42-49]()

The interface includes the following key methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Deploy` | `(ctx, out, artifacts, manifests) error` | Applies built artifacts to Kubernetes cluster |
| `Cleanup` | `(ctx, out, dryRun, manifests) error` | Removes deployed resources |
| `Dependencies` | `() ([]string, error)` | Returns list of files triggering redeployment |
| `RegisterLocalImages` | `([]graph.Artifact)` | Tracks local images for special handling (e.g., loading to kind/minikube) |
| `TrackBuildArtifacts` | `(builds, deployedImages)` | Associates build artifacts with deployed images |
| `GetStatusMonitor` | `() status.Monitor` | Returns status checking component |
| `GetLogger` | `() log.Logger` | Returns log aggregation component |
| `GetAccessor` | `() access.Accessor` | Returns port forwarding component |
| `GetSyncer` | `() sync.Syncer` | Returns file sync component |
| `GetDebugger` | `() debug.Debugger` | Returns debug support component |
| `ConfigName` | `() string` | Returns config file identifier |

Sources: [pkg/skaffold/deploy/deploy.go:34-69]()

## Deployment Process

The deployment process is orchestrated by the `SkaffoldRunner.Deploy` method and follows a well-defined sequence:

### Deploy Flow with Code References

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Deployer as deploy.Deployer
    participant StatusMon as status.Monitor
    participant KubeCLI as kubectl.CLI
    participant K8s as Kubernetes API

    Note over Runner: runner/deploy.go:66<br/>Deploy() entry
    
    Runner->>Runner: output.WithEventContext()<br/>Set context to "Deploy"
    
    Runner->>Runner: Print artifact tags<br/>lines 71-78
    
    Runner->>Runner: isLocalImage()<br/>Identify local images<br/>lines 81-87
    
    Runner->>Runner: deployutil.WithLogFile()<br/>Setup deploy logging<br/>line 95
    
    Runner->>Runner: event.DeployInProgress()<br/>eventV2.TaskInProgress()<br/>lines 100-101
    
    Runner->>Runner: instrumentation.StartTrace()<br/>"Deploy_Deploying"<br/>line 102
    
    Runner->>Runner: Filter localAndBuiltImages<br/>lines 106-111
    
    Runner->>Deployer: RegisterLocalImages()<br/>line 113
    
    Runner->>Deployer: Deploy(ctx, deployOut, artifacts, list)<br/>line 114
    
    alt kubectl deployer
        Deployer->>KubeCLI: Apply(ctx, out, manifests)<br/>kubectl/cli.go:91
        KubeCLI->>KubeCLI: previousApply.Diff(manifests)<br/>Compute diff<br/>line 98
        KubeCLI->>K8s: kubectl apply (updated only)
    else helm/kustomize
        Deployer->>K8s: Deploy via helm/kustomize
    end
    
    K8s-->>Deployer: Success/Error
    Deployer-->>Runner: err
    
    Runner->>Runner: r.deployManifests = list<br/>Save for cleanup<br/>line 115
    
    alt Deploy succeeded
        Runner->>Runner: event.DeployComplete()<br/>line 131
        
        alt IterativeStatusCheck disabled
            Runner->>Runner: deployutil.WithStatusCheckLogFile()<br/>line 124
            Runner->>StatusMon: GetStatusMonitor().Check()<br/>line 134
            StatusMon->>K8s: Query resource status
            K8s-->>StatusMon: Status responses
            StatusMon-->>Runner: Status result
        end
        
        Runner->>Runner: eventV2.TaskSucceeded()<br/>line 139
    else Deploy failed
        Runner->>Runner: event.DeployFailed(err)<br/>eventV2.TaskFailed()<br/>lines 118-119
    end
```

Sources: [pkg/skaffold/runner/deploy.go:66-141](), [pkg/skaffold/deploy/kubectl/cli.go:90-120]()

### Deployment Phases

The `Deploy` method in [pkg/skaffold/runner/deploy.go:66-141]() executes the following phases:

1. **Context Setup** (lines 69-78): Sets up output context and prints artifact tags
2. **Local Image Detection** (lines 80-93): Identifies images that are local-only and logs special handling requirements
3. **Logging Setup** (line 95): Creates deployment log file via `deployutil.WithLogFile`
4. **Event Emission** (lines 100-101): Emits `DeployInProgress` events for monitoring
5. **Tracing** (line 102): Starts instrumentation trace "Deploy_Deploying"
6. **Image Registration** (lines 106-113): Filters and registers local images that were built by this runner
7. **Actual Deployment** (line 114): Calls `deployer.Deploy()` with artifacts and manifests
8. **Manifest Storage** (line 115): Saves `deployManifests` for cleanup, even if deployment failed
9. **Status Checking** (lines 124-138): Performs final aggregated status check if iterative mode is disabled
10. **Event Completion** (lines 118-139): Emits completion/failure events

Sources: [pkg/skaffold/runner/deploy.go:66-141]()

## Deployer Implementations

### kubectl.CLI: The Core kubectl Wrapper

The `kubectl.CLI` struct in [pkg/skaffold/deploy/kubectl/cli.go:42-49]() wraps the kubectl command-line tool and provides key deployment operations.

### kubectl.CLI Structure and Methods

```mermaid
graph TD
    subgraph "kubectl.CLI Structure"
        CLIStruct["kubectl.CLI<br/>deploy/kubectl/cli.go:42"]
        BaseCLI["*kubectl.CLI<br/>Base CLI wrapper"]
        Flags["Flags: latest.KubectlFlags"]
        ForceDeploy["forceDeploy: bool"]
        WaitForDel["waitForDeletions: config.WaitForDeletions"]
        PrevApply["previousApply: manifest.ManifestList"]
    end
    
    subgraph "Key Methods"
        Apply["Apply()<br/>line 91"]
        Delete["Delete()<br/>line 81"]
        ReadManifests["ReadManifests()<br/>line 197"]
        WaitForDeletions["WaitForDeletions()<br/>line 132"]
    end
    
    subgraph "Apply Implementation"
        ApplyEntry["Apply() entry<br/>line 91"]
        ApplyDiff["previousApply.Diff(manifests)<br/>line 98"]
        ApplyFilter["Filter updated manifests<br/>lines 98-102"]
        ApplyArgs["Build args: -f, --force, --validate<br/>lines 104-111"]
        ApplyRun["CLI.Run('apply', args)<br/>line 113"]
        ApplyStore["previousApply = manifests<br/>line 117"]
    end
    
    subgraph "WaitForDeletions Flow"
        WaitEntry["WaitForDeletions() entry<br/>line 132"]
        WaitCheck["Check waitForDeletions.Enabled<br/>line 133"]
        WaitTimeout["context.WithTimeout(Max)<br/>line 137"]
        WaitLoop["Poll loop<br/>line 143"]
        WaitGet["CLI.RunOutInput('get', -f, -ojson)<br/>line 149"]
        WaitParse["Parse getResult JSON<br/>line 161"]
        WaitFilter["Filter by DeletionTimestamp<br/>lines 166-170"]
        WaitDelay["Wait Delay<br/>line 190"]
    end
    
    CLIStruct --> BaseCLI
    CLIStruct --> Flags
    CLIStruct --> ForceDeploy
    CLIStruct --> WaitForDel
    CLIStruct --> PrevApply
    
    CLIStruct --> Apply
    CLIStruct --> Delete
    CLIStruct --> ReadManifests
    CLIStruct --> WaitForDeletions
    
    Apply --> ApplyEntry
    ApplyEntry --> ApplyDiff
    ApplyDiff --> ApplyFilter
    ApplyFilter --> ApplyArgs
    ApplyArgs --> ApplyRun
    ApplyRun --> ApplyStore
    
    WaitForDeletions --> WaitEntry
    WaitEntry --> WaitCheck
    WaitCheck --> WaitTimeout
    WaitTimeout --> WaitLoop
    WaitLoop --> WaitGet
    WaitGet --> WaitParse
    WaitParse --> WaitFilter
    WaitFilter --> WaitDelay
    WaitDelay --> WaitLoop
```

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-49](), [pkg/skaffold/deploy/kubectl/cli.go:90-120](), [pkg/skaffold/deploy/kubectl/cli.go:132-194]()

### Key kubectl.CLI Features

**Manifest Diffing** ([pkg/skaffold/deploy/kubectl/cli.go:98]()):
- Only redeploys modified or new manifests using `previousApply.Diff(manifests)`
- Reduces unnecessary kubectl operations
- Stores applied manifests in `previousApply` field for next comparison

**Force Deployment** ([pkg/skaffold/deploy/kubectl/cli.go:105-107]()):
- When `forceDeploy` is true, adds `--force --grace-period=0` flags
- Enables immediate resource replacement

**Validation Control** ([pkg/skaffold/deploy/kubectl/cli.go:109-111]()):
- Supports `--validate=false` flag via `Flags.DisableValidation`
- Allows deployment of manifests with validation warnings

**Deletion Waiting** ([pkg/skaffold/deploy/kubectl/cli.go:132-194]()):
- Waits for resources marked for deletion (with `metadata.deletionTimestamp`) to complete
- Uses polling loop with configurable `waitForDeletions.Delay` and `waitForDeletions.Max`
- Parses JSON output from `kubectl get` to detect deletion status
- Prevents deployment conflicts with terminating resources

**Manifest Reading** ([pkg/skaffold/deploy/kubectl/cli.go:197-235]()):
- Uses `kubectl create --dry-run -oyaml` to read and validate manifests
- Handles API version compatibility (1.18+)
- Attempts with and without namespace flag for flexibility

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-246]()

## DeployAndLog: Enhanced Deployment with Services

The `SkaffoldRunner.DeployAndLog` method in [pkg/skaffold/runner/deploy.go:37-64]() extends basic deployment with logging and port forwarding services.

### DeployAndLog Flow

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Deployer as deploy.Deployer
    participant Logger as log.Logger
    participant Accessor as access.Accessor

    Note over Runner: runner/deploy.go:37<br/>DeployAndLog() entry
    
    Runner->>Logger: GetLogger().SetSince(time.Now())<br/>Set log start time<br/>line 41
    
    Runner->>Runner: Deploy(ctx, out, artifacts, list)<br/>Execute deployment<br/>line 43
    
    alt Deploy failed
        Runner-->>Runner: Return error
    end
    
    Runner->>Accessor: GetAccessor().Start(ctx, out)<br/>Start port forwarding<br/>line 49
    
    Note over Runner: Log warning if port forward fails<br/>line 50
    
    Runner->>Logger: GetLogger().Start(ctx, out)<br/>Start log streaming<br/>line 54
    
    alt Tail or PortForward enabled
        Runner->>Runner: Output "Press Ctrl+C to exit"<br/>line 59
        Runner->>Runner: Wait for context cancellation<br/><-ctx.Done()<br/>line 60
    end
    
    Note over Runner: Cleanup via defer:<br/>GetLogger().Stop()<br/>GetAccessor().Stop()
```

Sources: [pkg/skaffold/runner/deploy.go:37-64]()

### Post-Deployment Services

The `DeployAndLog` method coordinates three post-deployment services:

| Service | Interface | Purpose | Start Method |
|---------|-----------|---------|--------------|
| **Logger** | `log.Logger` | Aggregates logs from deployed containers | `GetLogger().Start()` (line 54) |
| **Accessor** | `access.Accessor` | Establishes port forwarding for local access | `GetAccessor().Start()` (line 49) |
| **Status Monitor** | Reset before deployment | Clears previous status tracking | `GetStatusMonitor().Reset()` (line 67) |

Sources: [pkg/skaffold/runner/deploy.go:37-64](), [pkg/skaffold/runner/deploy.go:67]()

## Status Checking System

After deployment, Skaffold checks the status of deployed resources to verify successful deployment. The status monitor is reset before each deployment at [pkg/skaffold/runner/deploy.go:67]().

### Pod Selection for Status Checking

```mermaid
graph TD
    subgraph "validator.PodSelector"
        PodSelector["PodSelector interface<br/>diag/validator"]
        Select["Select(ctx, namespace, opts)"]
    end
    
    subgraph "Standalone Pod Selector"
        StandaloneSel["standalonePodsSelector<br/>diag/validator/pod.go:27"]
        SelectImpl["Select() implementation<br/>line 35"]
        ListPods["k.CoreV1().Pods(ns).List()<br/>line 36"]
        FilterLoop["For each pod<br/>line 41"]
        CheckOwner["metav1.GetControllerOfNoCopy()<br/>line 43"]
        FilterStandalone["Filter pods with no controller<br/>line 43-44"]
    end
    
    subgraph "Resource Abstraction"
        Resource["validator.Resource<br/>diag/validator/resource.go:28"]
        Fields["namespace, kind, name<br/>status, logs, ae"]
        NewResource["NewResource()<br/>line 56"]
        NewFromObject["NewResourceFromObject()<br/>line 67"]
    end
    
    PodSelector --> StandaloneSel
    Select --> SelectImpl
    SelectImpl --> ListPods
    ListPods --> FilterLoop
    FilterLoop --> CheckOwner
    CheckOwner --> FilterStandalone
    
    FilterStandalone --> Resource
    Resource --> Fields
    Fields --> NewResource
    Fields --> NewFromObject
```

Sources: [pkg/diag/validator/pod.go:27-48](), [pkg/diag/validator/resource.go:28-69]()

### standalonePodsSelector Implementation

The `standalonePodsSelector` in [pkg/diag/validator/pod.go:27-48]() filters pods that have no controller (no `OwnerReferences`). These are pods defined directly in manifests rather than created by Deployments, StatefulSets, etc.

**Key Logic**:
1. Lists all pods in namespace using `k.CoreV1().Pods(ns).List(ctx, opts)` (line 36)
2. Filters pods where `metav1.GetControllerOfNoCopy(&po) == nil` (line 43)
3. Returns only standalone pods without controller owner references

This ensures status checking properly monitors both controller-managed pods and standalone pods.

Sources: [pkg/diag/validator/pod.go:35-48]()

### Resource Status Representation

The `Resource` struct in [pkg/diag/validator/resource.go:28-58]() encapsulates status information for Kubernetes resources:

| Field | Type | Purpose |
|-------|------|---------|
| `namespace` | `string` | Resource namespace |
| `kind` | `string` | Resource kind (Pod, Deployment, etc.) |
| `name` | `string` | Resource name |
| `status` | `Status` | Current status enum |
| `logs` | `[]string` | Container logs |
| `ae` | `*proto.ActionableErr` | Error details with actionable suggestions |

**Methods**:
- `String()`: Returns formatted name like `"namespace:kind/name"` or `"kind/name"` for default namespace
- `StatusUpdated()`: Compares error codes to detect status changes
- `NewResourceFromObject()`: Creates Resource from Kubernetes object with metadata

Sources: [pkg/diag/validator/resource.go:28-69]()

## Decorator Pattern for Cross-Cutting Concerns

The Deployment System uses the decorator pattern to add cross-cutting functionality without modifying core deployer implementations.

### Decorator Wrapping Structure

```mermaid
graph LR
    subgraph "Decorator Creation"
        Raw["Raw Deployer<br/>(kubectl/helm/kustomize)"]
        WithTimingsCall["WithTimings()<br/>runner/timings.go:39"]
        TimingsWrapper["withTimings struct<br/>line 51"]
        WithNotifCall["WithNotification()<br/>runner/notification.go:35"]
        NotifWrapper["withNotification struct<br/>line 41"]
        Final["Final Deployer<br/>(used by Runner)"]
    end
    
    Raw --> WithTimingsCall
    WithTimingsCall --> TimingsWrapper
    TimingsWrapper --> WithNotifCall
    WithNotifCall --> NotifWrapper
    NotifWrapper --> Final
```

Sources: [pkg/skaffold/runner/timings.go:38-49](), [pkg/skaffold/runner/notification.go:34-51]()

### withTimings Decorator

The `withTimings` struct in [pkg/skaffold/runner/timings.go:51-57]() wraps a deployer to add timing measurements.

**Deploy Method Implementation** ([pkg/skaffold/runner/timings.go:98-108]()):

```
func (w withTimings) Deploy(ctx, out, builds, manifests) error {
    start := time.Now()
    output.Default.Fprintln(out, "Starting deploy...")
    
    err := w.Deployer.Deploy(ctx, out, builds, manifests)  // Call wrapped deployer
    if err != nil {
        return err
    }
    
    log.Entry(ctx).Infoln("Deploy completed in", timeutil.Humanize(time.Since(start)))
    return err
}
```

**Also wraps**:
- `Build()` (line 59)
- `Test()` (line 74)
- `Render()` (line 86)
- `Cleanup()` (line 110)
- `Prune()` (line 122)

Sources: [pkg/skaffold/runner/timings.go:51-136]()

### withNotification Decorator

The `withNotification` struct in [pkg/skaffold/runner/notification.go:41-43]() adds terminal bell notification on deployment failure.

**Deploy Method Implementation** ([pkg/skaffold/runner/notification.go:45-51]()):

```
func (w withNotification) Deploy(ctx, out, builds, manifests) error {
    err := w.Deployer.Deploy(ctx, out, builds, manifests)
    if err != nil {
        fmt.Fprint(out, terminalBell)  // "\007" ASCII bell character
    }
    return err
}
```

The decorator emits the ASCII bell character (`\007`) to trigger an audible alert in the terminal when deployment fails, providing immediate feedback to developers who may not be actively watching the terminal output.

Sources: [pkg/skaffold/runner/notification.go:29-51]()

## kubectl.CLI Base Wrapper

The base `kubectl.CLI` struct in [pkg/skaffold/kubectl/cli.go:28-36]() provides low-level kubectl command execution.

### kubectl.CLI Structure and Command Building

```mermaid
graph TD
    subgraph "kubectl.CLI Fields"
        CLIFields["kubectl.CLI<br/>kubectl/cli.go:29"]
        KubeContext["KubeContext: string"]
        KubeConfig["KubeConfig: string"]
        Namespace["Namespace: string"]
        Version["version: ClientVersion"]
    end
    
    subgraph "Command Building"
        ArgsMethod["args(command, namespace, arg...)<br/>line 127"]
        ContextFlag["Add --context<br/>if KubeContext != ''<br/>line 129"]
        NamespaceFlag["Add --namespace<br/>if namespace != ''<br/>line 132"]
        ConfigFlag["Add --kubeconfig<br/>if KubeConfig != ''<br/>line 138"]
        AppendCmd["Append command<br/>line 141"]
        AppendArgs["Append additional args<br/>line 142"]
    end
    
    subgraph "Command Execution Methods"
        Command["Command(ctx, command, arg...)<br/>line 60"]
        Run["Run(ctx, in, out, command, arg...)<br/>line 78"]
        RunOut["RunOut(ctx, command, arg...)<br/>line 102"]
        RunOutInput["RunOutInput(ctx, in, command, arg...)<br/>line 108"]
        CommandWithStrictCancel["CommandWithStrictCancellation()<br/>line 115"]
        Kustomize["Kustomize(ctx, args)<br/>line 121"]
    end
    
    CLIFields --> KubeContext
    CLIFields --> KubeConfig
    CLIFields --> Namespace
    CLIFields --> Version
    
    ArgsMethod --> ContextFlag
    ContextFlag --> NamespaceFlag
    NamespaceFlag --> ConfigFlag
    ConfigFlag --> AppendCmd
    AppendCmd --> AppendArgs
    
    CLIFields --> Command
    CLIFields --> Run
    CLIFields --> RunOut
    CLIFields --> RunOutInput
    CLIFields --> CommandWithStrictCancel
    CLIFields --> Kustomize
    
    Command --> ArgsMethod
    Run --> ArgsMethod
    RunOut --> ArgsMethod
    RunOutInput --> ArgsMethod
```

Sources: [pkg/skaffold/kubectl/cli.go:28-152]()

### kubectl.CLI Execution Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Command()` | `(ctx, command, arg...) *exec.Cmd` | Creates raw exec.Cmd for kubectl |
| `Run()` | `(ctx, in, out, command, arg...) error` | Executes kubectl with stdin/stdout |
| `RunOut()` | `(ctx, command, arg...) ([]byte, error)` | Executes kubectl and captures output |
| `RunOutInput()` | `(ctx, in, command, arg...) ([]byte, error)` | Executes with stdin and captures output |
| `CommandWithStrictCancellation()` | `(ctx, command, arg...) *Cmd` | Windows-compatible strict cancellation |
| `Kustomize()` | `(ctx, args) ([]byte, error)` | Executes `kubectl kustomize` |

All methods use the `args()` helper ([pkg/skaffold/kubectl/cli.go:127-144]()) to consistently add `--context`, `--namespace`, and `--kubeconfig` flags before the command and arguments.

Sources: [pkg/skaffold/kubectl/cli.go:60-123]()

## Deployment Configuration

The Deployment System is configured through the Skaffold configuration file with deployer-specific options:

| Deployer Type | Configuration Section | Key Configuration Fields |
|---------------|----------------------|--------------------------|
| kubectl | `deploy.kubectl` | `flags.global`, `flags.apply`, `flags.delete`, `manifests`, `remoteManifests` |
| helm | `deploy.helm` | `releases[]`, `flags`, `repo` |
| kustomize | `deploy.kustomize` | `paths[]`, `flags`, `buildArgs` |

The `kubectl.CLI` struct stores deployment-specific flags in the `Flags` field of type `latest.KubectlFlags`, and configuration options like `forceDeploy` and `waitForDeletions` control deployment behavior.

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-78](), [pkg/skaffold/kubectl/cli.go:28-57]()

## Integration with Other Systems

The Deployment System integrates with several other Skaffold systems:

- **Build System**: Receives built artifacts to deploy
- **Render System**: Receives rendered manifests to apply
- **Status System**: Verifies the health of deployed resources
- **Event System**: Reports deployment progress and results
- **Logging System**: Captures and presents deployment logs

## Conclusion

The Deployment System provides a flexible and extensible framework for deploying applications to Kubernetes. Its modular design with the Deployer interface, multiple implementations, and decorator pattern allows for a wide range of deployment scenarios while maintaining a consistent user experience.

For more details on specific deployers, see the [Deployers](#4.1) page. For information on how status checking works, see the [Status Checking](#4.2) page.

---

