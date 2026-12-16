<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 4 Execution Layer · fetched 2026-11-16 -->

# Execution Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/.justfile](runner/.justfile)
- [runner/README.md](runner/README.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/backends/aws.go](runner/internal/shim/backends/aws.go)
- [runner/internal/shim/backends/backends.go](runner/internal/shim/backends/backends.go)
- [runner/internal/shim/backends/base.go](runner/internal/shim/backends/base.go)
- [runner/internal/shim/backends/gcp.go](runner/internal/shim/backends/gcp.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/volumes.go](runner/internal/shim/volumes.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)

</details>



## Purpose and Scope

The Execution Layer is the Go-based runtime system responsible for executing dstack jobs within Docker containers. It consists of two main components written in Go:

- **dstack-shim**: Manages Docker containers, handles instance-level operations, and provides an HTTP API for task management and resource allocation.
- **dstack-runner**: Executes job commands inside containers, manages repository setup, handles PTY for interactive sessions, and streams logs.

This page provides an overview of the execution layer architecture and how these components interact. For detailed information about specific subsystems, see:
- Runner implementation and job lifecycle: [Runner Architecture](#4.1)
- Job execution details and environment setup: [Job Execution](#4.2)
- Shim design and Docker management: [Shim Architecture](#4.3)
- Container lifecycle and GPU configuration: [Docker Integration](#4.4)
- Communication protocols between components: [Runner-Shim Communication](#4.5)

For information about how the Python server interacts with the execution layer, see [Job Processing Pipeline](#2.4) and [Instance Lifecycle Management](#2.5).

---

## Component Architecture

The execution layer operates as a two-tier system where the shim manages containers and the runner executes jobs within those containers.

```mermaid
graph TB
    subgraph "Host System"
        Shim["dstack-shim<br/>(Go Binary)"]
        Docker["Docker Daemon"]
        HostFS["Host Filesystem<br/>~/.dstack/"]
        
        Shim -->|"Container API"| Docker
        Shim -->|"Manages"| HostFS
    end
    
    subgraph "Container"
        Runner["dstack-runner<br/>(Go Binary)"]
        ContainerFS["/tmp/runner/"]
        Job["User Job Process"]
        
        Runner -->|"Executes"| Job
        Runner -->|"Writes logs"| ContainerFS
    end
    
    Server["dstack-server<br/>(Python)"] -->|"HTTP: Task Submit<br/>POST /api/tasks"| Shim
    Server -->|"HTTP: Job Submit<br/>POST /api/submit"| Runner
    
    Docker -->|"Starts"| Container
    HostFS -->|"Volume mount"| ContainerFS
    
    style Shim fill:none
    style Runner fill:none
    style Server fill:none
```

**Sources**: [runner/cmd/shim/main.go:60-192](), [runner/cmd/runner/main.go:58-116](), [runner/internal/shim/docker.go:150-208]()

---

## Binary Structure and Deployment

Both execution layer binaries are compiled from the same Go module but serve different roles.

### Binary Locations

| Component | Host Path | Container Path | Purpose |
|-----------|-----------|----------------|---------|
| `dstack-shim` | `/usr/local/bin/dstack-shim` | N/A (runs on host) | Container orchestrator |
| `dstack-runner` | `/usr/local/bin/dstack-runner` | `/usr/local/bin/dstack-runner` | Job executor |

**Shim and Runner Initialization**

The shim is typically pre-installed during instance provisioning. It can be configured with a download URL for the runner binary via the `--runner-download-url` flag [runner/cmd/shim/main.go:97-102]().

```mermaid
graph LR
    Provision["Instance Provisioning"] -->|"Install"| ShimBinary["dstack-shim<br/>/usr/local/bin/"]
    ShimBinary -->|"--runner-download-url"| Download["Download dstack-runner"]
    Download -->|"HTTP GET"| RunnerURL["Binary URL"]
    Download -->|"Save to"| RunnerBinary["/usr/local/bin/dstack-runner"]
    
    style ShimBinary fill:none
    style RunnerBinary fill:none
```

**Sources**: [runner/cmd/shim/main.go:97-110](), [runner/internal/shim/models.go:25-32]()

---

## Runtime Directory Structure

The execution layer uses specific directories for logs, state, and temporary files.

- **`~/.dstack/`**: Shim home directory, configurable via `--shim-home` [runner/cmd/shim/main.go:66-73]().
- **`/tmp/runner/`**: Runner temporary directory, contains logs and execution artifacts [runner/cmd/runner/main.go:63-69]().
- **`/dstack/`**: Runner data directory for SSH and configuration [runner/cmd/runner/main.go:179-180]().

**Sources**: [runner/cmd/shim/main.go:66-73](), [runner/cmd/runner/main.go:63-69](), [runner/cmd/runner/main.go:179-180]()

---

## Communication Flow

The execution layer uses HTTP APIs for all communication between components.

```mermaid
sequenceDiagram
    participant Server as dstack-server (Python)
    participant Shim as dstack-shim (Go)
    participant Docker as Docker Daemon
    participant Runner as dstack-runner (Go)
    
    Server->>Shim: POST /api/tasks (TaskSubmitRequest)
    Shim->>Docker: Pull image & Create container
    Docker-->>Shim: Container created
    Shim->>Docker: Start container
    Docker->>Runner: Launch dstack-runner start
    
    Runner->>Runner: Start HTTP server (:10999)
    
    Server->>Runner: POST /api/submit (SubmitBody)
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/upload_code (Repo Blob)
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/run
    Runner->>Runner: Execute job [async]
    Runner-->>Server: 200 OK (JobInfoResponse)
    
    loop Log polling
        Server->>Runner: GET /api/pull?timestamp=T
        Runner-->>Server: PullResponse (logs, states)
    end
```

**Sources**: [src/dstack/_internal/server/services/runner/client.py:60-200](), [runner/internal/runner/api/server.go:63-71](), [runner/internal/runner/api/http.go:43-176]()

---

## Process Lifecycle

### Shim Task States

The shim tracks the lifecycle of containers through the `TaskStatus` enum [runner/internal/shim/docker.go:228-233]().

| Status | Description |
|--------|-------------|
| `pending` | Task created but not yet started |
| `preparing` | Resources (volumes, GPUs) being allocated |
| `pulling` | Docker image pull in progress [runner/internal/shim/docker.go:89-148]() |
| `creating` | Container being created |
| `running` | Container is active |
| `terminated` | Container has exited or been removed |

**Sources**: [runner/internal/shim/docker.go:228-233](), [src/dstack/_internal/server/schemas/runner.py:192-198]()

### Runner Execution States

The runner operates as a state machine managed by the `RunExecutor` [runner/internal/runner/api/server.go:126-133]().

1. **WaitSubmit**: Initial state, waiting for `POST /api/submit` [runner/internal/runner/api/http.go:43-64]().
2. **WaitRun**: Configuration received, waiting for code upload or `POST /api/run` [runner/internal/runner/api/http.go:150-158]().
3. **ServeLogs**: Job is executing, logs are being collected [runner/internal/runner/api/http.go:156]().
4. **WaitLogsFinished**: Job completed, waiting for server to fetch remaining logs [runner/internal/runner/api/server.go:132]().

**Sources**: [runner/internal/runner/api/http.go:43-176](), [runner/internal/runner/api/server.go:126-133]()

---

## State Management and Recovery

The shim is designed to be stateless across restarts by recovering its state from the Docker daemon.

```mermaid
graph TB
    [NewDockerRunner] --> [restoreStateFromContainers]
    [restoreStateFromContainers] --> List["Docker List (label=ai.dstack.shim.is-task)"]
    List --> Loop["For each container"]
    Loop --> TaskStorage["Rebuild TaskStorage"]
    Loop --> GpuLock["Rebuild GpuLock from container device config"]
```

The shim uses Docker labels (`ai.dstack.shim.is-task` and `ai.dstack.shim.task-id`) to identify and recover managed containers [runner/internal/shim/docker.go:43-51]().

**Sources**: [runner/internal/shim/docker.go:210-245](), [runner/internal/shim/docker.go:161-207]()

---

## Configuration Parameters

Both components accept configuration via CLI flags and environment variables.

### Shim Parameters
- `--shim-http-port`: Default `10998` [runner/cmd/shim/main.go:82-88]().
- `--pass-env`: Comma-separated list of host env vars to pass to containers [runner/cmd/shim/main.go:162-168]().
- `--privileged`: Enables Docker privileged mode [runner/cmd/shim/main.go:169-174]().

### Runner Parameters
- `--http-port`: Default `10999` [runner/cmd/runner/main.go:78-82]().
- `--ssh-port`: Default `10022` [runner/cmd/runner/main.go:83-88]().
- `--ssh-authorized-key`: Keys for the internal SSH server [runner/cmd/runner/main.go:89-93]().

**Sources**: [runner/cmd/shim/main.go:64-188](), [runner/cmd/runner/main.go:50-106]()

---

## Execution Layer APIs

### Shim API
The shim provides endpoints for task lifecycle and hardware monitoring.
- `POST /api/tasks`: Submit a new task configuration.
- `GET /api/tasks/{id}`: Get task status and image pull progress [runner/internal/shim/models.go:121-131]().
- `GET /api/metrics`: System-level metrics (CPU, RAM, GPU) [src/dstack/_internal/server/schemas/runner.py:171-177]().

### Runner API
The runner provides endpoints for job execution within the container.
- `POST /api/submit`: Send `JobSpec` and `RunSpec` [src/dstack/_internal/server/schemas/runner.py:57-123]().
- `POST /api/upload_code`: Stream repository archives or blobs [runner/internal/runner/api/http.go:131-148]().
- `GET /api/pull`: Fetch job logs and state transitions (`JobStateEvent`) [src/dstack/_internal/server/schemas/runner.py:43-50]().

**Sources**: [runner/internal/runner/api/server.go:63-71](), [src/dstack/_internal/server/schemas/runner.py:1-251](), [runner/internal/runner/api/http.go:23-39]()

---

