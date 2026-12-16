<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 5 Development Loop · fetched 2026-11-19 -->

# Development Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/skaffold/app/cmd/build.go](cmd/skaffold/app/cmd/build.go)
- [cmd/skaffold/app/cmd/build_test.go](cmd/skaffold/app/cmd/build_test.go)
- [cmd/skaffold/app/cmd/cmd.go](cmd/skaffold/app/cmd/cmd.go)
- [cmd/skaffold/app/cmd/debug.go](cmd/skaffold/app/cmd/debug.go)
- [cmd/skaffold/app/cmd/delete.go](cmd/skaffold/app/cmd/delete.go)
- [cmd/skaffold/app/cmd/deploy.go](cmd/skaffold/app/cmd/deploy.go)
- [cmd/skaffold/app/cmd/dev.go](cmd/skaffold/app/cmd/dev.go)
- [cmd/skaffold/app/cmd/diagnose.go](cmd/skaffold/app/cmd/diagnose.go)
- [cmd/skaffold/app/cmd/fix.go](cmd/skaffold/app/cmd/fix.go)
- [cmd/skaffold/app/cmd/fix_test.go](cmd/skaffold/app/cmd/fix_test.go)
- [cmd/skaffold/app/cmd/flags.go](cmd/skaffold/app/cmd/flags.go)
- [cmd/skaffold/app/cmd/flags_test.go](cmd/skaffold/app/cmd/flags_test.go)
- [cmd/skaffold/app/cmd/run.go](cmd/skaffold/app/cmd/run.go)
- [cmd/skaffold/app/cmd/runner.go](cmd/skaffold/app/cmd/runner.go)
- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



The Development Loop is a core feature of Skaffold that provides a continuous development workflow by automating the build, test, deploy, and file synchronization processes. It watches your source code, configuration files, and dependencies for changes, then intelligently determines whether to rebuild artifacts, synchronize files directly to containers, or redeploy applications.

For information on file synchronization specifically, see [File Synchronization](#5.1).

## Overview of the Development Loop

Skaffold's development loop enables developers to focus on writing code while Skaffold handles the entire development workflow. It shortens the edit-build-test cycle by automating the process of rebuilding and redeploying applications when changes are detected.

```mermaid
flowchart TD
    Start["Start 'skaffold dev'"] --> InitialBuild["Initial Build & Deploy"]
    InitialBuild --> WatchLoop["Watch for Changes"]
    WatchLoop --> |"File Change"| ChangeDetection["Detect Changes"]
    
    ChangeDetection --> Analysis["Analyze Changes"]
    Analysis --> Decision{"Determine Action"}
    
    Decision -->|"Needs Sync"| FileSync["Direct File Sync to Container"]
    Decision -->|"Needs Rebuild"| RebuildArtifact["Rebuild Artifact"]
    Decision -->|"Needs Test"| RunTests["Run Tests"]
    Decision -->|"Needs Redeploy"| Redeploy["Redeploy Application"]
    
    FileSync --> WatchLoop
    RebuildArtifact --> RunTests
    RunTests --> Redeploy
    Redeploy --> WatchLoop
    
    subgraph "Optional Features"
        PortForward["Port Forwarding"]
        LogStreaming["Log Streaming"]
        StatusChecking["Status Checking"]
    end
```

Sources: [pkg/skaffold/runner/dev.go:50-457](), [cmd/skaffold/app/cmd/dev.go:34-99]()

## Development Loop Execution Flow

The development loop starts with the `skaffold dev` command and follows this execution flow:

1. **Initialization**:
   - Parses configuration from skaffold.yaml
   - Sets up file monitors for source code, tests, and deployment files
   - Performs initial build, test, and deploy

2. **Continuous Watch Loop**:
   - Monitors files for changes using file watchers
   - When changes are detected, determines the appropriate action
   - Executes the action (sync, build, test, deploy)
   - Returns to watching state

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Skaffold CLI"
    participant Runner as "SkaffoldRunner"
    participant Monitor as "File Monitor"
    participant Builder as "Builder"
    participant Syncer as "File Syncer"
    participant Deployer as "Deployer"

    User->>CLI: skaffold dev
    CLI->>Runner: Dev(ctx, out, artifacts)
    Runner->>Builder: Build(artifacts)
    Runner->>Deployer: Deploy(artifacts)
    
    Runner->>Monitor: Register(sources, callback)
    Runner->>+Monitor: WatchForChanges()
    
    loop Watch Loop
        Monitor-->>Monitor: Detect changes
        Monitor->>Runner: Trigger callback
        Runner->>Runner: Create ChangeSet
        
        alt Needs Sync
            Runner->>Syncer: Sync(files)
        else Needs Rebuild
            Runner->>Builder: Build(artifacts)
            Runner->>Deployer: Deploy(artifacts)
        else Needs Redeploy
            Runner->>Deployer: Deploy(artifacts)
        end
    end
```

Sources: [pkg/skaffold/runner/dev.go:237-457](), [pkg/skaffold/runner/dev.go:50-233]()

## ChangeSet & Intents System

At the heart of Skaffold's development loop is a sophisticated mechanism to determine what actions need to be taken when files change. This system uses two primary components:

### ChangeSet

The `ChangeSet` tracks what needs to be updated based on the file changes detected. It contains:

- `needsRebuild`: Artifacts that need to be rebuilt
- `needsResync`: Files that can be directly synchronized to containers
- `needsRetest`: Artifacts that need to be retested
- `needsRedeploy`: Whether a redeployment is needed
- `needsReload`: Whether configuration needs to be reloaded

```mermaid
classDiagram
    class ChangeSet {
        needsRebuild[] *Artifact
        rebuildTracker map[string]*Artifact
        needsResync[] *SyncItem
        resyncTracker map[string]*SyncItem
        needsRetest map[string]bool
        needsRedeploy bool
        needsReload bool
        
        AddRebuild(a *Artifact)
        AddResync(s *SyncItem)
        AddRetest(a *Artifact)
        Redeploy()
        Reload()
        ResetBuild()
        ResetSync()
        ResetDeploy()
        ResetTest()
    }
```

Sources: [pkg/skaffold/runner/changeset.go:18-114]()

### Intents

The `Intents` system allows Skaffold to manage automatic and manual triggers for builds, syncs, and deploys. It works with the following CLI flags:

- `--auto-build`: Automatically build when changes are detected (default: true in dev mode)
- `--auto-sync`: Automatically sync files when possible (default: true in dev mode)
- `--auto-deploy`: Automatically deploy after successful builds (default: true in dev mode)
- `--trigger`: How change detection is triggered (polling, notify, or manual)

Sources: [cmd/skaffold/app/cmd/flags.go:454-501]()

## File Monitoring

Skaffold uses a file monitoring system to detect changes in:

1. **Source code** for each artifact
2. **Test files** that may trigger retests
3. **Kubernetes manifests** or templates
4. **Skaffold configuration**

When changes are detected, the file monitor triggers callbacks that update the `ChangeSet`.

```mermaid
flowchart LR
    subgraph "Source Types"
        Source["Source Code"]
        Tests["Test Files"]
        Manifests["K8s Manifests"]
        Config["Skaffold Config"]
    end
    
    subgraph "Monitor System"
        Monitor["File Monitor"]
        Callbacks["Registered Callbacks"]
    end
    
    subgraph "Action System"
        ChangeSet["ChangeSet"]
        Intents["Intents"]
        Actions["Dev Loop Actions"]
    end
    
    Source --> Monitor
    Tests --> Monitor
    Manifests --> Monitor
    Config --> Monitor
    
    Monitor --> Callbacks
    Callbacks --> ChangeSet
    ChangeSet --> Actions
    Intents --> Actions
```

Sources: [pkg/skaffold/runner/dev.go:345-446]()

## File Synchronization

When source file changes are detected, Skaffold first tries to synchronize them directly to running containers instead of rebuilding the entire artifact. This leads to much faster development cycles.

Skaffold supports three synchronization strategies:

1. **Manual Sync**: Explicitly defined sync rules in skaffold.yaml
2. **Auto Sync**: Automatically inferred sync rules for specific builders (e.g., Jib, Buildpacks)
3. **Infer Sync**: Pattern-based file matching for sync

```mermaid
flowchart TD
    FileChange["File Change Detected"] --> EvalSync["Evaluate Sync Options"]
    
    EvalSync --> Decision{"Sync Possible?"}
    
    Decision -->|"Yes"| SyncMethod{"Sync Method"}
    Decision -->|"No"| Rebuild["Rebuild Artifact"]
    
    SyncMethod -->|"Manual"| ManualSync["Apply Manual Sync Rules"]
    SyncMethod -->|"Auto"| AutoSync["Use Builder's Auto Sync"]
    SyncMethod -->|"Infer"| InferSync["Use Pattern Matching"]
    
    ManualSync --> CopyFiles["Copy Files to Container"]
    AutoSync --> CopyFiles
    InferSync --> CopyFiles
    
    CopyFiles --> ContinueWatch["Continue Watching"]
    Rebuild --> Deploy["Deploy After Build"]
    Deploy --> ContinueWatch
```

Sources: [pkg/skaffold/sync/sync.go:55-167](), [pkg/skaffold/sync/types.go:28-63]()

## Rebuild, Test, and Deploy Process

When file changes cannot be synchronized directly or when configuration files change, Skaffold executes a combination of rebuild, test, and deploy actions:

1. **Rebuild**: Rebuilds the affected artifacts with the appropriate builder
2. **Test**: Runs tests for the rebuilt artifacts if testing is enabled
3. **Render**: Generates Kubernetes manifests with the updated image references
4. **Deploy**: Applies the updated manifests to the Kubernetes cluster

```mermaid
flowchart TD
    DevLoop["Development Loop"] --> ChangeDetection["Change Detection"]
    
    ChangeDetection --> BuildNeeded{"Build Needed?"}
    
    BuildNeeded -->|"Yes"| BuildProcess["Build Process"]
    BuildNeeded -->|"No"| SyncOrDeploy{"Sync or Deploy?"}
    
    BuildProcess --> TestProcess["Test Process"]
    TestProcess --> DeployProcess["Deploy Process"]
    
    SyncOrDeploy -->|"Sync"| SyncProcess["Sync Process"]
    SyncOrDeploy -->|"Deploy"| DeployProcess
    
    SyncProcess --> Continuation["Continue Loop"]
    DeployProcess --> Continuation
    
    subgraph "Build Process"
        BuildArtifacts["Build Artifacts"]
        TagImages["Tag Images"]
    end
    
    subgraph "Deploy Process"
        RenderManifests["Render Manifests"]
        ApplyManifests["Apply to Kubernetes"]
        StatusCheck["Status Check"]
    end
```

Sources: [pkg/skaffold/runner/dev.go:130-231]()

## Configuration Options

The development loop can be customized with various CLI flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--trigger` | How is change detection triggered (polling, notify, manual) | notify |
| `--auto-build` | Automatically build on changes | true |
| `--auto-sync` | Automatically sync files on changes | true |
| `--auto-deploy` | Automatically deploy on changes | true |
| `--watch-image` | Only watch specified artifacts | all |
| `--watch-poll-interval` | Interval between polling for changes (ms) | 1000 |
| `--port-forward` | Port-forwarding configuration | user |
| `--tail` | Stream logs from deployed pods | true |
| `--cleanup` | Delete deployments when dev mode is interrupted | true |

These options can be set via CLI flags, environment variables, or in the global Skaffold configuration.

Sources: [cmd/skaffold/app/cmd/flags.go:454-520](), [pkg/skaffold/config/options.go:33-116]()

## Debug Mode Integration

Skaffold also offers a dedicated debug mode that builds on top of the development loop but configures applications for debugging:

```mermaid
flowchart LR
    DevCommand["skaffold dev"] -->|"Normal Development"| DevLoop["Development Loop"]
    DebugCommand["skaffold debug"] -->|"Debug Configuration"| DevLoop
    
    subgraph "Development Loop"
        Watch["File Watching"]
        Build["Build Process"]
        Sync["File Sync"]
        Deploy["Deploy Process"]
    end
    
    subgraph "Debug Additions"
        DebugTransform["Debugging Transforms"]
        RemoteDebugging["Remote Debugging Support"]
        DebugPortForward["Automatic Debug Port Forwarding"]
    end
    
    DebugCommand --> DebugTransform
    DebugTransform --> Deploy
    Deploy --> RemoteDebugging
    RemoteDebugging --> DebugPortForward
```

In debug mode, the default values for `--auto-build`, `--auto-sync`, and `--auto-deploy` are set to `false` to prevent accidental disruption of debug sessions.

Sources: [cmd/skaffold/app/cmd/debug.go:33-57]()

## Best Practices

1. **Define Sync Rules**: Use explicit sync rules in your skaffold.yaml to speed up the development loop
2. **Optimize Dependencies**: Ensure your artifact dependencies are correctly modeled to prevent unnecessary rebuilds
3. **Use Profiles**: Create different profiles for development, testing, and production
4. **Tune Watch Options**: Adjust poll intervals and triggers based on your file system and development environment

By understanding and configuring Skaffold's development loop, developers can create an optimized workflow that significantly reduces the time between code changes and seeing those changes in a running application.

---

