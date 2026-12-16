<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 5 Task Runtime & Sandbox · fetched 2026-11-19 -->

# Task Runtime & Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [cmd/ax-task-runner/main.go](cmd/ax-task-runner/main.go)
- [docs/runner.md](docs/runner.md)
- [docs/sandbox.md](docs/sandbox.md)
- [examples/simple.yaml](examples/simple.yaml)

</details>



This page provides a high-level overview of the runtime environment inside an AX task container. When the control plane schedules a task via Agent Substrate, the container boots up running the task runner, prepares workspaces, hosts an in-container metadata service, and connects to the cluster's software-defined networking layer.

For detailed implementation specifics, refer to the child pages linked throughout this document.

---

## 5.1. Runner Contract & ax-task-runner

The task container relies on a strict contract between the AX control plane and the running task container [docs/runner.md:1-5](). The container's fixed entrypoint is `/usr/local/bin/ax-task-runner`, which acts as PID 1, handles lifecycle signals like `SIGTERM`, and oversees task execution [docs/runner.md:11-24](). The control plane injects environment variables such as `AX_TASK_YAML` and `AX_WORKSPACE_YAML` to configure the runtime environment [docs/runner.md:13-20](), which are loaded via `cmd/ax-task-runner/main.go` [cmd/ax-task-runner/main.go:36-71](). Additionally, the runner must expose required HTTP endpoints on port 80 to satisfy health and readiness checks [docs/runner.md:30-36]().

For complete details on the container entrypoint, process supervision, and building custom runner implementations, see [Runner Contract & ax-task-runner](#5.1).

### Container Runner Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        PID1["PID 1 Process"] -->|Supervises| Runner["Container Runner"]
        Runner -->|Implements Contract| CoreRunner["Runner Core Logic"]
        CoreRunner -->|Binds Port 80| MetaServer["Metadata & Probes Server"]
        CoreRunner -->|Spawns| UserCode["User Task Payload"]
    end

    subgraph "Code Entity Space"
        PID1_Code["container entrypoint"] -->|Supervises| MainGo["cmd/ax-task-runner/main.go"]
        MainGo -->|Calls| RunnerGo["runner/runner.go"]
        RunnerGo -->|Serves HTTP/gRPC| MetaServerCode["internal/metadata"]
        RunnerGo -->|Executes| SpecCmd["spec.command"]
    end

    style PID1 fill:none,stroke:#000,stroke-width:2px
    style Runner fill:none,stroke:#000,stroke-width:2px
    style CoreRunner fill:none,stroke:#000,stroke-width:2px
    style MetaServer fill:none,stroke:#000,stroke-width:2px
    style UserCode fill:none,stroke:#000,stroke-width:2px
    style PID1_Code fill:none,stroke:#000,stroke-width:2px
    style MainGo fill:none,stroke:#000,stroke-width:2px
    style RunnerGo fill:none,stroke:#000,stroke-width:2px
    style MetaServerCode fill:none,stroke:#000,stroke-width:2px
    style SpecCmd fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/runner.md:1-24](), [cmd/ax-task-runner/main.go:36-71]()

---

## 5.2. Workspace Preparation & Bootstrap

Before executing agent logic, the container executes workspace materialization [docs/runner.md:46-46](). Handled by the internal workspace package, the environment plans and executes the cloning of git repositories, mounts Model Context Protocol (MCP) configuration files, and arranges skills paths in strict binding order [docs/runner.md:46-46](). For goal-driven execution, the environment triggers a bootstrap sequence utilizing agents, injecting secrets under strict timeout controls governed by the workspace setup routines [docs/sandbox.md:3-9]().

For step-by-step documentation on how git clones, MCP settings, and workspace bootstrap sequences operate, see [Workspace Preparation & Bootstrap](#5.2).

### Workspace Setup Pipeline

```mermaid
graph TD
    subgraph "Workspace Package"
        Planner["internal/workspace/setup.go"] -->|Plans and Materializes| GitWork["Git Repositories & Files"]
        Planner -->|Configures| MCPWork["MCP & Skills Bindings"]
        Planner -->|Idempotency Check| Marker["Marker File under /ax"]
    end

    style Planner fill:none,stroke:#000,stroke-width:2px
    style GitWork fill:none,stroke:#000,stroke-width:2px
    style MCPWork fill:none,stroke:#000,stroke-width:2px
    style Marker fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/runner.md:46-47](), [docs/sandbox.md:3-9]()

---

## 5.3. Metadata Server & Guest Services

Inside the task sandbox, an embedded HTTP/1.1 and `h2c` daemon runs on port 80 to serve metadata and guest utilities [docs/runner.md:31-37](). Exposed routes include `/healthz`, `/readyz`, and dynamic endpoints under `/metadata/v1alpha1/ax/task` and `/metadata/v1alpha1/ax/workspace` [docs/runner.md:40-44](), [docs/sandbox.md:15-30](). The `AX_METADATA_URL` environment variable directs in-container clients to this service [docs/sandbox.md:23-28](). Furthermore, when `spec.debug` is enabled, debug-gated gRPC services provided by the guest daemon handle filesystem and process execution requests to power interactive shell sessions like `ax ssh` [docs/runner.md:56-57](), [docs/sandbox.md:36-42]().

For deeper technical reference regarding metadata routes, environment injection, and debug guest services, see [Metadata Server & Guest Services](#5.3).

### Guest Services & Metadata Daemons

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTTPDaemon["Metadata HTTP Daemon"] -->|Exposes| Routes["Health, Readiness, & Task Metadata"]
        GRPCGuest["Guest Management gRPC Service"] -->|Powers| SshService["ax ssh Filesystem & Process Execution"]
    end

    subgraph "Code Entity Space"
        HTTPDaemonCode["internal/metadata/server.go"] -->|Exposes| RoutesCode["/healthz, /readyz, /metadata/v1alpha1/*"]
        GRPCGuestCode["github.com/agent-substrate/env/guest"] -->|Powers| SshServiceCode["Guest Process & File Services"]
    end

    style HTTPDaemon fill:none,stroke:#000,stroke-width:2px
    style Routes fill:none,stroke:#000,stroke-width:2px
    style GRPCGuest fill:none,stroke:#000,stroke-width:2px
    style SshService fill:none,stroke:#000,stroke-width:2px
    style HTTPDaemonCode fill:none,stroke:#000,stroke-width:2px
    style RoutesCode fill:none,stroke:#000,stroke-width:2px
    style GRPCGuestCode fill:none,stroke:#000,stroke-width:2px
    style SshServiceCode fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/runner.md:30-57](), [docs/sandbox.md:15-42]()

---

## 5.4. Networking & atenet Router

AX bypasses traditional per-task Kubernetes Services to achieve extreme scaling density. Instead, connectivity relies on Agent Substrate's **atenet router**, the `atenet-router` Service in the `ate-system` namespace. Inbound traffic utilizes the `ate-target-actor` header specifying the `<atespace>/<task>` target for routing requests. This enables seamless in-cluster communication, transparent port-forwarded access from local development environments, and metadata-aware gRPC routing into sandboxes.

For comprehensive architectural breakdown of software-defined task networking and router mechanics, see [Networking, Gateways & atenet Router](#5.4).

### Network Routing Topology

```mermaid
graph TD
    subgraph "Cluster Networking"
        Client["Client / CLI"] -->|Routes via ate-target-actor| Router["atenet-router in ate-system"]
        Router -->|Directs Traffic| Sandbox["Task Container Sandbox"]
    end

    style Client fill:none,stroke:#000,stroke-width:2px
    style Router fill:none,stroke:#000,stroke-width:2px
    style Sandbox fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/runner.md:32-37]()

---

## 5.5. Custom Runners: claude-code-runner

AX supports third-party or custom agent runners by packaging them into container images that adhere to the runner contract. A prominent example is `cmd/runners/claude-code-runner`, which wraps the Claude Code agent into the standard lifecycle by parsing configuration, running the main loop, and adhering to the probe and metadata requirements [docs/runner.md:5-7]().

For implementation details on third-party runner integration and container image builds, see [Custom Runners: claude-code-runner](#5.5).

### Custom Runner Wrap

```mermaid
graph TD
    subgraph "Custom Runner Architecture"
        Manifest["Task Manifest (examples/simple.yaml)"] -->|Specifies Image| Dockerfile["Dockerfile"]
        Dockerfile -->|Wraps with Contract| RunnerBinary["cmd/ax-task-runner/main.go"]
        RunnerBinary -->|Delegates to| AgentLogic["Agent Runtime"]
    end

    style Manifest fill:none,stroke:#000,stroke-width:2px
    style Dockerfile fill:none,stroke:#000,stroke-width:2px
    style RunnerBinary fill:none,stroke:#000,stroke-width:2px
    style AgentLogic fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/runner.md:5-7](), [cmd/ax-task-runner/main.go:36-71]()

---

