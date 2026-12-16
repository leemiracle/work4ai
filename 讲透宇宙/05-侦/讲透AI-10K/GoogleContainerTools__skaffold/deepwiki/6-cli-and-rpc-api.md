<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 6 CLI and RPC API · fetched 2026-11-19 -->

# CLI and RPC API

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



This document describes Skaffold's command-line interface (CLI) and RPC API systems. The CLI provides the primary user interface for running Skaffold commands, while the RPC API enables programmatic control and monitoring of Skaffold operations by external tools such as IDEs, CI/CD systems, and custom integrations.

## Overview

Skaffold provides two primary interfaces for interaction:

1. **Command-Line Interface (CLI)**: Built using the Cobra library, the CLI processes commands, flags, and environment variables to execute Skaffold operations.
2. **RPC API**: A gRPC-based server that exposes Skaffold's state and operations programmatically, with both gRPC and HTTP REST endpoints.

**CLI and RPC API Architecture**

```mermaid
flowchart TB
    subgraph "User Interface"
        CLI["CLI\ncobra.Command"]
        Flags["Flag Parser\npflag.FlagSet"]
        EnvVars["Environment Variables\nSKAFFOLD_*"]
    end
    
    subgraph "Core"
        RunContext["RunContext"]
        Runner["SkaffoldRunner"]
    end
    
    subgraph "RPC API Server"
        gRPCServer["gRPC Server\nserver.Initialize"]
        HTTPGateway["HTTP Gateway\ngrpc-gateway"]
        EventStream["Event Stream\nserver.Events"]
        StateQuery["State Query\nserver.GetState"]
    end
    
    subgraph "External Clients"
        IDEs["IDE Plugins"]
        CICD["CI/CD Systems"]
        CustomTools["Custom Tooling"]
    end
    
    CLI --> Flags
    CLI --> EnvVars
    Flags --> RunContext
    EnvVars --> RunContext
    RunContext --> Runner
    
    CLI -.->|"--rpc-port"| gRPCServer
    CLI -.->|"--rpc-http-port"| HTTPGateway
    
    Runner -->|"Emits events"| EventStream
    Runner -->|"Updates state"| StateQuery
    
    gRPCServer --> EventStream
    gRPCServer --> StateQuery
    HTTPGateway --> gRPCServer
    
    EventStream --> IDEs
    EventStream --> CICD
    EventStream --> CustomTools
    StateQuery --> IDEs
    StateQuery --> CICD
```

Sources: [cmd/skaffold/app/cmd/cmd.go:65-202](), [pkg/skaffold/server/server.go](), [cmd/skaffold/app/cmd/runner.go:48-78]()

## CLI System

The Skaffold CLI is built using the [Cobra](https://github.com/spf13/cobra) command framework and provides a hierarchical command structure for executing Skaffold operations.

### Command Structure

**Primary CLI Commands**

```mermaid
graph TB
    Root["skaffold"]
    
    subgraph "End-to-End Pipelines"
        Dev["dev"]
        Run["run"]
        Debug["debug"]
    end
    
    subgraph "Pipeline Building Blocks"
        Build["build"]
        Test["test"]
        Deploy["deploy"]
        Delete["delete"]
        Render["render"]
        Apply["apply"]
        Verify["verify"]
    end
    
    subgraph "Project Management"
        Init["init"]
        Fix["fix"]
        Diagnose["diagnose"]
    end
    
    subgraph "Utility Commands"
        Config["config"]
        Version["version"]
        Schema["schema"]
        Completion["completion"]
    end
    
    Root --> Dev
    Root --> Run
    Root --> Debug
    Root --> Build
    Root --> Test
    Root --> Deploy
    Root --> Delete
    Root --> Render
    Root --> Apply
    Root --> Verify
    Root --> Init
    Root --> Fix
    Root --> Diagnose
    Root --> Config
    Root --> Version
    Root --> Schema
    Root --> Completion
```

Sources: [cmd/skaffold/app/cmd/cmd.go:141-188]()

### Flag System

Skaffold uses a centralized flag registry system where all flags are defined once and then assigned to the commands that use them. Flags can be set via command-line arguments or environment variables.

**Flag Definition and Registration**

| Flag Component | Description | Example |
|---------------|-------------|---------|
| `Name` | Flag name | `filename`, `namespace`, `profile` |
| `Shorthand` | Single-letter alias | `-f`, `-n`, `-p` |
| `Value` | Pointer to variable | `&opts.ConfigurationFile` |
| `DefValue` | Default value | `"skaffold.yaml"` |
| `DefValuePerCommand` | Command-specific defaults | `dev: true, debug: false` |
| `FlagAddMethod` | Type-specific method | `StringVar`, `BoolVar`, `IntVar` |
| `DefinedOn` | Commands using this flag | `["dev", "run", "debug"]` |

Sources: [cmd/skaffold/app/cmd/flags.go:46-791]()

### Environment Variable Mapping

Every CLI flag can also be set via an environment variable. The environment variable name is derived from the flag name using the pattern `SKAFFOLD_<FLAG_NAME>`, where hyphens are replaced with underscores and the name is uppercased.

**Environment Variable Conversion**

| Flag Name | Environment Variable |
|-----------|---------------------|
| `--filename` | `SKAFFOLD_FILENAME` |
| `--default-repo` | `SKAFFOLD_DEFAULT_REPO` |
| `--kube-context` | `SKAFFOLD_KUBE_CONTEXT` |
| `--rpc-port` | `SKAFFOLD_RPC_PORT` |
| `--cache-artifacts` | `SKAFFOLD_CACHE_ARTIFACTS` |

The `setFlagsFromEnvVariables` function in [cmd/skaffold/app/cmd/cmd.go:229-252]() processes environment variables and applies them to flags before command execution.

Sources: [cmd/skaffold/app/cmd/cmd.go:254-256](), [cmd/skaffold/app/cmd/cmd.go:229-252]()

### Command Execution Flow

**CLI Command Processing Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Cobra as "cobra.Command"
    participant PreRun as "PersistentPreRunE"
    participant Command as "Command RunE"
    participant Runner as "createNewRunner"
    participant SkaffoldRunner as "SkaffoldRunner"
    participant PostRun as "PersistentPostRun"
    
    User->>Cobra: Execute command
    
    Cobra->>PreRun: Before command execution
    PreRun->>PreRun: Parse flags
    PreRun->>PreRun: Setup logging
    PreRun->>PreRun: Configure kubeconfig/context
    PreRun->>PreRun: Initialize API server
    PreRun->>PreRun: Check for updates
    PreRun-->>Cobra: Ready
    
    Cobra->>Command: Execute command logic
    Command->>Runner: createNewRunner(ctx, out, opts)
    Runner->>Runner: runContext(ctx, out, opts)
    Runner->>Runner: Load and parse config
    Runner->>Runner: Apply profiles
    Runner->>Runner: Validate config
    Runner->>SkaffoldRunner: NewForConfig(ctx, runCtx)
    SkaffoldRunner-->>Runner: runner instance
    Runner-->>Command: runner, configs, runCtx
    
    Command->>SkaffoldRunner: Execute operation (Dev/Run/Build/Deploy)
    SkaffoldRunner-->>Command: result
    Command-->>Cobra: result
    
    Cobra->>PostRun: After command execution
    PostRun->>PostRun: Display update message
    PostRun->>PostRun: Show metrics prompt
    PostRun-->>User: Complete
```

Sources: [cmd/skaffold/app/cmd/cmd.go:78-139](), [cmd/skaffold/app/cmd/runner.go:48-105]()

### SkaffoldOptions

The `SkaffoldOptions` struct in [pkg/skaffold/config/options.go:33-116]() consolidates all command-line flags and configuration options into a single object that is passed through the system.

**Key Option Categories**

| Category | Options | Description |
|----------|---------|-------------|
| Configuration | `ConfigurationFile`, `Profiles`, `Namespace` | Core config settings |
| Build | `CacheArtifacts`, `TargetImages`, `BuildConcurrency` | Build-specific options |
| Deploy | `Force`, `StatusCheck`, `WaitForDeletions` | Deploy-specific options |
| Dev Loop | `AutoBuild`, `AutoDeploy`, `AutoSync`, `Trigger` | Dev mode automation |
| RPC API | `EnableRPC`, `RPCPort`, `RPCHTTPPort`, `WaitForConnection` | API server settings |
| Output | `Tail`, `Muted`, `RenderOnly`, `RenderOutput` | Output control |

Sources: [pkg/skaffold/config/options.go:33-116]()

## RPC API System

Skaffold's RPC API provides programmatic access to its functionality through both gRPC and HTTP REST endpoints. The API server is initialized when the `--rpc-port` or `--rpc-http-port` flags are specified.

### API Server Initialization

The API server is initialized in the `PersistentPreRunE` hook before any command execution:

**Server Initialization Flow**

```mermaid
sequenceDiagram
    participant CLI as "cobra.Command"
    participant Init as "server.Initialize"
    participant gRPC as "gRPC Server"
    participant HTTP as "HTTP Gateway"
    participant Handler as "Event Handler"
    
    CLI->>Init: server.Initialize(opts)
    
    alt --rpc-port specified
        Init->>gRPC: Start gRPC server on port
        gRPC->>Handler: Register event handlers
    end
    
    alt --rpc-http-port specified
        Init->>HTTP: Start HTTP gateway on port
        HTTP->>gRPC: Proxy to gRPC
    end
    
    Init-->>CLI: shutdown function
    
    Note over CLI: Command executes
    Note over Handler: Events streamed to clients
    
    CLI->>Init: shutdownAPIServer()
    Init->>gRPC: Stop server
    Init->>HTTP: Stop gateway
```

Sources: [cmd/skaffold/app/cmd/cmd.go:99-104](), [pkg/skaffold/server/server.go]()

### RPC API Endpoints

The Skaffold RPC API exposes several endpoints for monitoring and controlling Skaffold operations:

**gRPC Service Definition**

| Method | Type | Request | Response | Description |
|--------|------|---------|----------|-------------|
| `GetState` | Unary | `Empty` | `State` | Returns current state of all Skaffold operations |
| `Events` | Server Stream | `Empty` | Stream of `LogEntry` | Streams all events from Skaffold in real-time |
| `Execute` | Unary | `UserIntentRequest` | `Empty` | Triggers manual execution of build/deploy/sync |
| `AutoBuild` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic build trigger |
| `AutoSync` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic sync trigger |
| `AutoDeploy` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic deploy trigger |
| `Handle` | Unary | `Event` | `Empty` | Accepts custom events (experimental) |

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

### Event Streaming

The `Events` endpoint provides a stream of events that clients can subscribe to for real-time updates about Skaffold operations.

**Event Stream Architecture**

```mermaid
flowchart LR
    subgraph "Skaffold Core"
        Runner["SkaffoldRunner"]
        EventSystem["Event System"]
    end
    
    subgraph "RPC Server"
        EventsEndpoint["Events() Endpoint"]
        EventLog["Event Log Buffer"]
    end
    
    subgraph "Clients"
        Client1["IDE Plugin"]
        Client2["CI/CD System"]
        Client3["Custom Tool"]
    end
    
    Runner -->|"BuildInProgress"| EventSystem
    Runner -->|"DeployComplete"| EventSystem
    Runner -->|"FileSyncEvent"| EventSystem
    
    EventSystem -->|"Store events"| EventLog
    EventLog --> EventsEndpoint
    
    EventsEndpoint -.->|"gRPC stream"| Client1
    EventsEndpoint -.->|"gRPC stream"| Client2
    EventsEndpoint -.->|"HTTP SSE"| Client3
```

Sources: [integration/rpc_test.go:64-153]()

**Example: Subscribing to Events**

```go
// Connect to Skaffold gRPC server
conn, err := grpc.Dial(":50051", grpc.WithInsecure())
client := proto.NewSkaffoldServiceClient(conn)

// Subscribe to event stream
stream, err := client.Events(context.Background(), &empty.Empty{})

// Receive events
for {
    entry, err := stream.Recv()
    if err != nil {
        break
    }
    
    // Process event based on type
    switch entry.Event.GetEventType().(type) {
    case *proto.Event_BuildEvent:
        // Handle build event
    case *proto.Event_DeployEvent:
        // Handle deploy event
    case *proto.Event_DevLoopEvent:
        // Handle dev loop event
    }
}
```

Sources: [integration/rpc_test.go:76-152]()

### State Queries

The `GetState` endpoint returns a snapshot of the current state of all Skaffold operations:

**State Object Structure**

```mermaid
classDiagram
    class State {
        +BuildState buildState
        +DeployState deployState
        +TestState testState
        +StatusCheckState statusCheckState
        +FileSyncState fileSyncState
        +map portForwardedPorts
        +Metadata metadata
    }
    
    class BuildState {
        +bool autoTrigger
        +StatusCode statusCode
        +[]Artifact artifacts
    }
    
    class DeployState {
        +bool autoTrigger
        +StatusCode statusCode
        +string status
    }
    
    class Metadata {
        +RunContext runContext
        +BuildConfig buildConfig
        +DeployConfig deployConfig
    }
    
    State --> BuildState
    State --> DeployState
    State --> Metadata
```

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

### Manual Triggers

The `Execute` endpoint allows clients to manually trigger Skaffold operations, which is particularly useful in API mode when auto-triggers are disabled (`--auto-build=false`, `--auto-deploy=false`, `--auto-sync=false`).

**Manual Trigger Flow**

```mermaid
sequenceDiagram
    participant Client
    participant API as "RPC API"
    participant Intents as "Intent Manager"
    participant DevLoop as "Dev Loop"
    participant Runner as "SkaffoldRunner"
    
    Note over DevLoop: Running with auto-triggers disabled
    
    Client->>API: Execute(Intent{build: true})
    API->>Intents: SetBuild(true)
    Intents->>DevLoop: Trigger dev loop iteration
    DevLoop->>Runner: Build(ctx, out, artifacts)
    Runner-->>DevLoop: Build result
    DevLoop->>API: Emit BuildEvent
    API-->>Client: BuildEvent streamed
    
    Client->>API: Execute(Intent{deploy: true})
    API->>Intents: SetDeploy(true)
    Intents->>DevLoop: Trigger dev loop iteration
    DevLoop->>Runner: Deploy(ctx, out, artifacts, manifests)
    Runner-->>DevLoop: Deploy result
    DevLoop->>API: Emit DeployEvent
    API-->>Client: DeployEvent streamed
```

Sources: [integration/dev_test.go:190-227](), [integration/dev_test.go:229-263]()

### HTTP REST API

In addition to gRPC, Skaffold provides an HTTP REST API through grpc-gateway. The HTTP API provides the same functionality as the gRPC API but over HTTP/1.1.

**HTTP Endpoint Mapping**

| HTTP Method | Path | gRPC Method | Description |
|-------------|------|-------------|-------------|
| `GET` | `/v1/state` | `GetState` | Get current state |
| `GET` | `/v1/events` | `Events` | Stream events (SSE) |
| `POST` | `/v1/execute` | `Execute` | Trigger execution |
| `POST` | `/v1/build/autoTrigger` | `AutoBuild` | Toggle auto-build |
| `POST` | `/v1/sync/autoTrigger` | `AutoSync` | Toggle auto-sync |
| `POST` | `/v1/deploy/autoTrigger` | `AutoDeploy` | Toggle auto-deploy |
| `GET` | `/v2/events` | `Events` (v2) | Stream v2 events |

Sources: [integration/rpc_test.go:155-235]()

### API Versions

Skaffold maintains two API versions with parallel implementations:

| Version | Proto Definition | Status | Key Differences |
|---------|-----------------|--------|-----------------|
| v1 | [proto/v1/skaffold.proto]() | Stable (maintenance) | Original event structure |
| v2 | [proto/v2/skaffold.proto]() | Active development | Improved event structure, better error handling |

Both versions can be used simultaneously, with the v2 API providing enhanced features and better structured messages.

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

## CLI to Runner Flow

The following diagram illustrates the complete flow from CLI command invocation to runner execution:

**Complete CLI Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cobra.Command"
    participant Parser as "Flag Parser"
    participant Config as "Config System"
    participant Profiles as "Profile System"
    participant Validation as "Validation"
    participant RunCtx as "RunContext"
    participant RunnerFactory as "runner.NewForConfig"
    participant Runner as "SkaffoldRunner"
    
    User->>CLI: skaffold dev -p dev-profile
    
    CLI->>Parser: Parse flags & env vars
    Parser->>Parser: Apply SKAFFOLD_* env vars
    Parser-->>CLI: SkaffoldOptions
    
    CLI->>Config: Load skaffold.yaml
    Config->>Config: Parse YAML
    Config->>Profiles: Apply activated profiles
    Profiles->>Profiles: Match activation criteria
    Profiles->>Profiles: Overlay profile fields
    Profiles-->>Config: Merged configuration
    Config->>Validation: Validate config
    Validation-->>Config: Validated config
    Config-->>CLI: SkaffoldConfig
    
    CLI->>RunCtx: Create RunContext(opts, configs)
    RunCtx->>RunCtx: Combine options & config
    RunCtx-->>CLI: RunContext
    
    CLI->>RunnerFactory: NewForConfig(ctx, runCtx)
    RunnerFactory->>RunnerFactory: Initialize Builder
    RunnerFactory->>RunnerFactory: Initialize Deployer
    RunnerFactory->>RunnerFactory: Initialize Tester
    RunnerFactory->>RunnerFactory: Initialize Monitor
    RunnerFactory->>Runner: Create SkaffoldRunner
    Runner-->>CLI: SkaffoldRunner instance
    
    CLI->>Runner: Dev(ctx, out, artifacts)
    Runner->>Runner: Execute dev loop
    Runner-->>CLI: Result
    
    CLI-->>User: Output & exit
```

Sources: [cmd/skaffold/app/cmd/cmd.go:78-139](), [cmd/skaffold/app/cmd/runner.go:48-105](), [cmd/skaffold/app/cmd/dev.go:44-99]()

## Integration Patterns

### CLI Integration

The CLI is the primary interface for most Skaffold users and can be integrated into various workflows:

**Common CLI Usage Patterns**

| Use Case | Command Example | Description |
|----------|----------------|-------------|
| Continuous dev loop | `skaffold dev` | Watch files, rebuild/redeploy on changes |
| One-time deployment | `skaffold run` | Build, test, deploy once and exit |
| Build only | `skaffold build --file-output=tags.json` | Build images, output tags to file |
| Deploy pre-built images | `skaffold deploy --build-artifacts=tags.json` | Deploy using pre-built images |
| Remote cluster deployment | `skaffold run --kube-context=prod-cluster` | Deploy to specific cluster |
| Profile-based deployment | `skaffold run -p prod` | Use profile-specific configuration |

Sources: [cmd/skaffold/app/cmd/dev.go](), [cmd/skaffold/app/cmd/run.go](), [cmd/skaffold/app/cmd/build.go](), [cmd/skaffold/app/cmd/deploy.go]()

### RPC API Integration

The RPC API enables programmatic control and monitoring of Skaffold operations:

**API Mode Development**

In API mode, auto-triggers are disabled and operations are triggered manually via the API:

```bash
# Start Skaffold in API mode
skaffold dev \
  --auto-build=false \
  --auto-deploy=false \
  --auto-sync=false \
  --rpc-port=50051
```

The client can then control when builds, deploys, and syncs occur:

```go
// Trigger a build manually
rpcClient.Execute(ctx, &proto.UserIntentRequest{
    Intent: &proto.Intent{Build: true},
})

// Enable auto-deploy
rpcClient.AutoDeploy(ctx, &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{Enabled: true},
    },
})
```

Sources: [integration/dev_test.go:190-227](), [integration/dev_test.go:266-313]()

### IDE Integration Example

IDEs can use the RPC API to provide rich developer experiences:

**IDE Integration Flow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "IDE Plugin"
    participant API as "Skaffold RPC API"
    participant Skaffold as "Skaffold Dev Loop"
    
    Dev->>IDE: Start Skaffold
    IDE->>Skaffold: Launch with --rpc-port=50051
    Skaffold->>API: Initialize RPC server
    
    IDE->>API: Events() - subscribe to stream
    API-->>IDE: Connection established
    
    Skaffold->>API: BuildInProgress event
    API-->>IDE: BuildInProgress event
    IDE->>Dev: Show "Building..." in UI
    
    Skaffold->>API: BuildComplete event
    API-->>IDE: BuildComplete event
    IDE->>Dev: Show "Build complete" in UI
    
    Dev->>IDE: Click "Deploy Now" button
    IDE->>API: Execute(Intent{deploy: true})
    API->>Skaffold: Trigger deploy
    
    Skaffold->>API: DeployInProgress event
    API-->>IDE: DeployInProgress event
    IDE->>Dev: Show "Deploying..." in UI
    
    Skaffold->>API: PortForwardEvent
    API-->>IDE: PortForwardEvent
    IDE->>Dev: Show "Service available at localhost:8080"
```

Sources: [integration/dev_test.go:331-369](), [integration/rpc_test.go:64-153]()

### CI/CD Integration

CI/CD systems can use Skaffold's CLI or API for automated deployments:

**CI/CD Pipeline Example**

```bash
#!/bin/bash
# Build images and save tags
skaffold build \
  --filename=skaffold.yaml \
  --profile=production \
  --file-output=build-output.json \
  --cache-artifacts=true

# Test images
skaffold test \
  --build-artifacts=build-output.json

# Deploy to staging
skaffold deploy \
  --build-artifacts=build-output.json \
  --kube-context=staging-cluster \
  --namespace=staging

# Run integration tests
./run-integration-tests.sh

# Deploy to production
skaffold deploy \
  --build-artifacts=build-output.json \
  --kube-context=prod-cluster \
  --namespace=production
```

Sources: [integration/run_test.go](), [integration/build_test.go](), [integration/deploy_test.go]()

## Integration Examples

### Monitoring Skaffold State

To monitor the current state of Skaffold operations, clients can call the `GetState` endpoint, which returns information about builds, deployments, tests, and other operations.

### Receiving Events

Clients can stream real-time events from Skaffold by calling the `Events` endpoint, which provides updates as operations progress.

### Triggering Operations

To trigger specific operations, clients can use the `Execute` endpoint with an `Intent` that specifies which operations to perform (build, deploy, sync).

### Controlling Auto-Triggers

Clients can enable or disable auto-triggers for build, deploy, and sync operations using the respective `AutoBuild`, `AutoDeploy`, and `AutoSync` endpoints.

## Common Integration Scenarios

### IDE Integration

IDE plugins can use the Skaffold API to:
- Show build/deploy status in the UI
- Stream logs from the application
- Trigger builds and deployments from the IDE
- Toggle automatic builds/deployments
- Provide error messages and suggestions to users

### CI/CD Integration

CI/CD systems can use the Skaffold API to:
- Trigger builds and deployments
- Monitor the status of operations
- Capture logs and events for audit trails
- Automate error handling and recovery

### Custom Tooling

Custom tools can use the Skaffold API to:
- Build dashboard applications showing deployment status
- Create custom visualization of the development workflow
- Integrate Skaffold into larger development ecosystems
- Automate responses to specific events or conditions

## API Security Considerations

The Skaffold API does not currently implement authentication or authorization mechanisms. When exposing the API in shared or production environments, consider:

1. Using network policies to restrict access to the API ports
2. Running Skaffold behind a secure proxy that implements authentication
3. Operating Skaffold in isolated environments where API access is inherently restricted

Sources: [pkg/skaffold/server/endpoints.go](pkg/skaffold/server/endpoints.go)

## Summary

Skaffold's API and integration capabilities provide a powerful way for external tools to interact with Skaffold's core functionality. The event-driven architecture, comprehensive state management, and flexible API endpoints enable deep integration into development workflows, CI/CD pipelines, and custom tooling.

---

