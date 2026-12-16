<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 4 Control Plane · fetched 2026-11-19 -->

# Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ax-server/main.go](cmd/ax-server/main.go)
- [docs/observability.md](docs/observability.md)
- [internal/server/server.go](internal/server/server.go)
- [internal/telemetry/config.go](internal/telemetry/config.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/telemetry/telemetry_test.go](internal/telemetry/telemetry_test.go)

</details>



The **Control Plane** is the server-side architecture of AX, responsible for exposing the declarative gRPC/HTTP API, reconciling desired resource states against infrastructure, persisting records via storage and distributed locking, communicating directly with Agent Substrate, and managing telemetry and model resolution. It comprises the API server (`internal/server`), the in-process task reconciler (`internal/controller`), a storage and locking backend (`internal/store`, `internal/lock`), substrate integration subsystems (`internal/substrate`), model resolution (`internal/model`), and telemetry (`internal/telemetry`) [internal/server/server.go:44-54](), [internal/controller/reconciler.go:58-69](), [internal/telemetry/telemetry.go:15-18]().

### Control Plane Entity Mapping

The following diagram bridges high-level natural language concepts of the control plane to the specific Go types and interfaces implemented in the codebase.

**Diagram: Control Plane Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["API Server"]
        B["Storage Interface"]
        C["Reconciler Loop"]
        D["Substrate Integration"]
    end

    subgraph "Code Entity Space"
        A1["type server.Server"]
        B1["interface store.Store"]
        C1["type controller.TaskReconciler"]
        D1["type substrate.Client"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|reads/writes| B1
    C1 -->|watches/updates| B1
    C1 -->|manages actors| D1
```
Sources: [internal/server/server.go:44-54](), [internal/controller/reconciler.go:58-69]()

---

### API Server (`internal/server`)

The API server (`ax-server`) provides the gRPC API and HTTP health checks for AX clients (`ax` CLI) [internal/server/server.go:44-54](). Initialized via `NewServer` [internal/server/server.go:57-79](), it exposes resources such as `Task`, `Workspace`, and `Model`.

Key behaviors implemented in `internal/server/server.go` include:
- **Multiplexing**: The `Handler()` method routes gRPC traffic and handles HTTP `/healthz` checks on a shared port [internal/server/server.go:86-100]().
- **Validation & Defaulting**: `CreateTask` validates incoming tasks and applies default namespace assignments [internal/server/server.go:148-163]().
- **Distributed Locking**: Concurrent mutations are serialized using `lock.Locker` scopes per task [internal/server/server.go:166-171]().

For details, see [API Server (internal/server)](#4.1).

Sources: [internal/server/server.go:44-100](), [internal/server/server.go:148-171]()

---

### Task Reconciler (`internal/controller`)

The task reconciler (`controller.TaskReconciler`) runs an active control loop that observes desired task states and synchronizes them with external infrastructure via Agent Substrate [internal/controller/reconciler.go:58-69]().

The core responsibilities of `TaskReconciler` include:
- **Atespace Provisioning**: Ensuring the target atespace exists on the substrate cluster.
- **Actor Template Management**: Creating and managing custom `ActorTemplate` specifications derived from task spec hashes.
- **Environment Injection**: Injecting task configurations (`AX_TASK_YAML`), bound workspaces (`AX_WORKSPACE_YAML`), and environment variables into actor container environments.

For details, see [Task Reconciler (internal/controller)](#4.2).

Sources: [internal/controller/reconciler.go:58-92]()

---

### Storage Layer & Locking (`internal/store`, `internal/lock`)

The storage layer provides persistence abstractions via the `store.Store` interface, supported by memory and PostgreSQL implementations. Concurrently, the `lock.Locker` abstraction offers memory and lease-based distributed locks that serialize resource mutations across the control plane [internal/server/server.go:39-44]().

For details, see [Storage Layer & Locking](#4.3).

Sources: [internal/server/server.go:39-44](), [internal/server/server.go:57-79]()

---

### Storage and Concurrency Entity Mapping

The following diagram bridges the natural language concepts of storage and locking to their underlying Go code entities and constructors.

**Diagram: Storage and Concurrency Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PostgreSQL Storage Backend"]
        B["PostgreSQL Distributed Locker"]
        C["Memory Store"]
        D["Memory Locker"]
    end

    subgraph "Code Entity Space"
        A1["func postgres.Open"]
        B1["func postgres.Open"]
        C1["type store.MemoryStore"]
        D1["func lock.NewMemoryLocker"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
Sources: [internal/server/server.go:39-44](), [internal/server/server.go:57-79](), [cmd/ax-server/main.go:109-133]()

---

### Agent Substrate Integration (`internal/substrate`)

AX communicates with Agent Substrate to execute sandboxed workloads. The integration layer handles control API interactions, actor CRUD operations, lifecycle management (suspend, resume, revert, delete), and workspace snapshotting [internal/controller/reconciler.go:58-69]().

For details, see [Agent Substrate Integration (internal/substrate)](#4.4).

Sources: [internal/controller/reconciler.go:58-69]()

---

### Model Resolution (`internal/model`)

The model subsystem handles model configurations, provider defaults (such as Google Gemini), and secret resolution to ensure agent tasks have valid generative model bindings [internal/server/server.go:44-54]().

For details, see [Model Resolution (internal/model)](#4.5).

Sources: [internal/server/server.go:44-54]()

---

### Observability & Telemetry (`internal/telemetry`)

The telemetry package initializes OpenTelemetry SDK providers (`traceproviders`, `meterproviders`, `loggerproviders`), exporting traces, metrics, and events over OTLP/gRPC while exposing Prometheus endpoints and structured log integration via `slog` [internal/telemetry/telemetry.go:15-27](), [docs/observability.md:3-5]().

For details, see [Observability & Telemetry](#4.6).

Sources: [internal/telemetry/telemetry.go:15-27](), [docs/observability.md:3-5]()

---

### Control Plane Interaction Flow

**Diagram: Control Plane Interaction Flow**
```mermaid
sequenceDiagram
    participant CLI as "ax CLI"
    participant Srv as "server.Server"
    participant Store as "store.Store"
    participant Reconciler as "controller.TaskReconciler"
    participant Sub as "Agent Substrate"

    CLI->>Srv: CreateTask / Apply
    Srv->>Store: SaveTask(ctx, task)
    Srv->>Reconciler: Reconcile(ctx, task, workspaces)
    Reconciler->>Sub: EnsureAtespace / EnsureActorTemplate / ResumeActor
    Sub-->>Reconciler: Actor Status / IP
    Reconciler-->>Srv: Reconciled Task Status
    Srv->>Store: UpdateTaskStatus
    Srv-->>CLI: Return Task Response
```
Sources: [internal/server/server.go:148-208](), [internal/controller/reconciler.go:130-201]()

---

### Subsystems and Child Pages

| Subsystem | Description | Key Package / Files |
| :--- | :--- | :--- |
| **API Server** | gRPC/HTTP multiplexer, resource handlers, validation, and watch streaming. | `internal/server/` |
| **Task Reconciler** | Reconciles desired task states and manages actor lifecycles on Substrate. | `internal/controller/` |
| **Storage Layer & Locking** | Persistence (`store.Store`) and distributed synchronization (`lock.Locker`). | `internal/store/`, `internal/lock` |
| **Agent Substrate Integration** | Interfaces with Agent Substrate control APIs and actors. | `internal/substrate/` |
| **Model Resolution** | Resolves model providers, parameters, and API secrets. | `internal/model/` |
| **Observability & Telemetry** | OpenTelemetry SDK setup, OTLP exporters, and Prometheus metrics. | `internal/telemetry/` |

- **[API Server (internal/server)](#4.1)** — Deep dive on `internal/server/server.go` and `cmd/ax-server`.
- **[Task Reconciler (internal/controller)](#4.2)** — How `TaskReconciler` manages actors, environments, and conditions.
- **[Storage Layer & Locking](#4.3)** — Store interfaces, PostgreSQL/memory implementations, and locker mechanisms.
- **[Agent Substrate Integration (internal/substrate)](#4.4)** — Control API communication and actor operations.
- **[Model Resolution (internal/model)](#4.5)** — Provider configuration, default conventions, and secret mapping.
- **[Observability & Telemetry](#4.6)** — OpenTelemetry SDK configuration, OTLP exporters, metrics, and logging.

**Sources:**
* `internal/server/server.go` [39-100](), [148-208]()
* `internal/controller/reconciler.go` [58-92]()
* `internal/telemetry/telemetry.go` [15-27]()
* `docs/observability.md` [3-5]()
* `cmd/ax-server/main.go` [109-133]()

---

