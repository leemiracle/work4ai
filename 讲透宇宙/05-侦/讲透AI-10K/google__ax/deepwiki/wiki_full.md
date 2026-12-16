# Page: AX Overview

# AX Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [cmd/ax/main.go](cmd/ax/main.go)
- [cmd/ax/main_test.go](cmd/ax/main_test.go)
- [docs/roadmap.md](docs/roadmap.md)
- [pkg/apis/v1alpha1/task.pb.go](pkg/apis/v1alpha1/task.pb.go)

</details>



Agent eXecutor (AX) is a high-throughput, declarative Kubernetes-style orchestrator designed to run autonomous agent workloads at scale [README.md:11-14](). AX runs on top of Agent Substrate for sandboxed execution and provides declarative primitives (`Task`, `Workspace`, `Gateway`, and `Model`) under the `ax.io/v1alpha1` API group to manage agent sandboxes, pre-wire repositories and tools, configure provider credentials, and control network egress [README.md:13-56]().

This page serves as a high-level parent guide. For detailed documentation, please refer to the child pages:
- [Getting Started](#1.1) — Installation, prerequisites, control plane deployment, and sample execution.
- [Architecture Overview](#1.2) — End-to-end topology, gRPC service layers, and the declarative reconcile loop.
- [Core Concepts](#1.3) — Domain model specifications covering `Task`, `Workspace`, `Gateway`, and `Model`.

## AX Control Plane Topology

The following diagram bridges the high-level system components of AX to their corresponding implementation entities in the codebase.

Title: AX Control Plane Topology and Code Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["NaturalLanguageSpace"]
        Client["axCLI"] -->|gRPC| Server["axServer"]
        Server -->|Store| DB["PostgreSQLDatabase"]
        Server -->|Reconcile| Controller["TaskReconciler"]
        Controller -->|Actors| Substrate["AgentSubstrate"]
        Substrate -->|Sandbox| Runner["axTaskRunner"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
        ClientCode["cmd/ax/main.go"] -->|gRPC| ServerCode["internal/server/server.go"]
        ServerCode -->|store.Store| StoreCode["internal/store/postgres.go"]
        ServerCode -->|Reconciler| ControllerCode["internal/controller/reconciler.go"]
        ControllerCode -->|substrate.Client| SubstrateCode["internal/substrate/client.go"]
        SubstrateCode -->|RunnerContract| RunnerCode["cmd/ax-task-runner/main.go"]
    end

    Client === ClientCode
    Server === ServerCode
    DB === StoreCode
    Controller === ControllerCode
    Substrate === SubstrateCode
    Runner === RunnerCode
```
Sources: [README.md:60-107](), [cmd/ax/main.go:43-140](), [AGENTS.md:18-35]()

---

## 1.1 Getting Started

AX provides a familiar `kubectl`-shaped command-line interface (`ax`) that communicates with the control plane over gRPC [README.md:122-125](). To install the CLI:

```bash
go install github.com/google/ax/cmd/ax@latest
``` [README.md:82-89]()

Prerequisites include Go, Docker or Podman, and a Kubernetes cluster running Agent Substrate and an active `WorkerPool` [README.md:66-115](). Deploy the control plane to the `ax-system` namespace using the provided Makefile target:

```bash
export AX_IMAGE_REPO=<your-registry>
make deploy
``` [README.md:90-106]()

For details on applying manifests like `examples/simple.yaml`, connecting via kube context or `$AX_SERVER`, background port-forward tunnels, and executing `demo.sh`, see [Getting Started](#1.1).

Sources: [README.md:66-134](), [cmd/ax/main.go:43-140](), [demo.sh:1-30]()

---

## 1.2 Architecture Overview

The AX architecture follows a declarative control loop model. The `ax` CLI sends gRPC requests to `ax-server` (`internal/server`), which persists state into PostgreSQL via `store.Store` (`internal/store`) under distributed locks (`internal/lock`) [AGENTS.md:21-35](). The in-process reconciler (`internal/controller`) watches desired resource states, communicates with Agent Substrate (`internal/substrate`), and manages sandboxed execution hosted by `ax-task-runner` [AGENTS.md:21-35]().

For details on the end-to-end topology, gRPC service layers, state ownership split, and internal package layouts, see [Architecture Overview](#1.2).

Sources: [README.md:13-14](), [AGENTS.md:18-35]()

---

## 1.3 Core Concepts

AX defines its domain model under `ax.io/v1alpha1` (`pkg/apis/v1alpha1`) [README.md:15-35](). The core resources include:
- **Task**: Manages execution sandboxes, resource limits, environment variables, debugging toggles, and references to `Workspace` and `Gateway` resources [pkg/apis/v1alpha1/task.pb.go:39-144]().
- **Workspace**: Pre-wires Git repositories, static/registry MCP servers, and skill packages [README.md:15-31]().
- **Gateway**: Configures network egress rules and header injection policies [pkg/apis/v1alpha1/task.pb.go:136-141]().
- **Model**: Configures LLM provider settings, sampling parameters, and credential secret references [README.md:137-146]().

The following diagram illustrates the domain model entities and their mapping to the Go API package:

Title: AX Domain Model and API Package Mapping
```mermaid
graph LR
    subgraph NaturalLanguage["DomainModelSpace"]
        Task["TaskResource"]
        Workspace["WorkspaceResource"]
        Model["ModelResource"]
    end

    subgraph CodeSpace["APIEntitySpace"]
        TaskType["pkg/apis/v1alpha1/types.go:Task"]
        WorkspaceType["pkg/apis/v1alpha1/types.go:Workspace"]
        ModelType["pkg/apis/v1alpha1/types.go:Model"]
        ProtoSchema["pkg/apis/v1alpha1/ax.proto"]
    end

    Task -.-> TaskType
    Workspace -.-> WorkspaceType
    Model -.-> ModelType
    TaskType === ProtoSchema
    WorkspaceType === ProtoSchema
    ModelType === ProtoSchema
```
Sources: [README.md:15-35](), [pkg/apis/v1alpha1/task.pb.go:39-144](), [README.md:137-146]()

For details on atespace scoping, task lifecycle phases (`Suspended`, `Pending`, `Running`, `Terminating`, `Failed`), conditions (`Ready`, `WorkspaceReady`), suspend/resume checkpointing, and deletion semantics, see [Core Concepts](#1.3).

Sources: [README.md:137-146](), [pkg/apis/v1alpha1/task.pb.go:39-144]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [cmd/ax-task-runner/main.go](cmd/ax-task-runner/main.go)
- [demo.sh](demo.sh)
- [docs/installation.md](docs/installation.md)
- [examples/simple.yaml](examples/simple.yaml)
- [examples/workerpool.yaml](examples/workerpool.yaml)

</details>



## Purpose & Scope

This page covers installing the `ax` CLI (`go install` or `make install`), meeting required system and cluster prerequisites (Go 1.27+, container runtime, Kubernetes cluster with Agent Substrate and a `WorkerPool`), building and deploying the control plane with PostgreSQL and `ax-server`, running sample workloads via `Makefile` targets and the `demo.sh` walkthrough, and configuring control plane connectivity.

Sources: [Makefile:1-145](), [demo.sh:1-173](), [docs/installation.md:33-117]()

## Prerequisites & System Requirements

To deploy and run the AX control plane and CLI, your environment must satisfy the following software and cluster prerequisites:
- **Go 1.27+**: Required for compiling binaries and running test suites [docs/installation.md:35]().
- **Docker or Podman**: Detected via `CONTAINER_CLI` in the Makefile to build container images [Makefile:39-40](), [CONTRIBUTING.md:39]().
- **`kubectl` and OpenSSL**: Required for cluster inspection and secret generation [docs/installation.md:35]().
- **Kubernetes Cluster with Agent Substrate**: A running cluster with Agent Substrate installed, featuring an accessible Control API service (`api` in the `ate-system` namespace) [demo.sh:93-100](), [docs/installation.md:37-40]().
- **WorkerPool**: A provisioned `WorkerPool` resource (e.g. `examples/workerpool.yaml`) with `sandboxClasses: [{name: gvisor}]` to supply physical execution capacity for tasks [examples/workerpool.yaml:32-49](), [docs/installation.md:109-117]().

Sources: [Makefile:39-40](), [CONTRIBUTING.md:39](), [demo.sh:93-100](), [docs/installation.md:33-49](), [examples/workerpool.yaml:32-49]()

## Installing the AX CLI

The `ax` command-line tool is the primary entry point for interacting with the control plane. You can install it directly into your `GOPATH/bin` or build local binaries using the `Makefile`.

Using the `Makefile` installation targets:
```bash
make install
```
[Makefile:58-60]()

This target executes `go install -trimpath -ldflags="-s -w" ./cmd/ax`. To build local binaries (`bin/ax` and `bin/ax-server`) without installing to `GOPATH`:
```bash
make build
```
[Makefile:51-55]()

Sources: [Makefile:48-60](), [CONTRIBUTING.md:50-54]()

## Deploying the Control Plane

The AX control plane consists of PostgreSQL for protojson resource storage and distributed locks, and `ax-server` for serving the gRPC API and reconciling tasks against Agent Substrate.

Deploying the control plane involves cross-compiling images, pushing them to an `AX_IMAGE_REPO`, and applying Kubernetes manifests via the Makefile [Makefile:66-143]():

```bash
export AX_IMAGE_REPO=gcr.io/my-project
make images
make deploy
```
[Makefile:66-79](), [Makefile:125-142]()

The deployment targets split responsibilities into provisioning the database (`deploy-postgres`) and deploying the gRPC server (`deploy-server`).

Control Plane Deployment Architecture:
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MakeDeploy["make deploy"]
        Registry["AX_IMAGE_REPO"]
    end

    subgraph "Code_Entity_Space"
        PostgresTarget["Makefile:deploy-postgres"]
        ServerTarget["Makefile:deploy-server"]
        PostgresYAML["deploy/postgres.yaml"]
        ServerYAML["deploy/ax-server.yaml"]
        ServerBinary["cmd/ax-server"]
    end

    MakeDeploy --> PostgresTarget
    MakeDeploy --> ServerTarget
    Registry --> ServerTarget
    PostgresTarget --> PostgresYAML
    ServerTarget --> ServerYAML
    ServerTarget --> ServerBinary
```
Sources: [Makefile:66-143](), [docs/installation.md:33-49]()

## Running Examples & `demo.sh` Walkthrough

Once the control plane is running, you can apply example manifests or execute the end-to-end demonstration script.

Applying an example task manifest:
```bash
make apply-example
```
[Makefile:142-145]()

The `demo.sh` script executes a full lifecycle walkthrough of a task [demo.sh:16-21]():
1. **Preflight Checks**: Verifies that the `ax` CLI is available, `kubectl` is installed, and the Agent Substrate control API service is reachable in `ate-system` [demo.sh:80-100]().
2. **Cleanup**: Removes any pre-existing resources with conflicting names (`demo-task`, `demo-workspace`) [demo.sh:101-114]().
3. **Workspace & Task Declaration**: Dynamically generates and applies a YAML manifest declaring a `Workspace` and a `Task` with `spec.debug: true` [demo.sh:115-145]().
4. **Task Resuming**: Invokes `ax resume task` to provision the actor on Agent Substrate and initialize `/workspace` [demo.sh:147-152]().
5. **Interactive Inspection**: Executes `ax ssh` to inspect the workspace filesystem, view environment variables, and query the metadata server (`AX_METADATA_URL`) [demo.sh:156-163]().
6. **Task Suspension**: Suspends the task, checkpointing state and tearing down the sandbox [demo.sh:164-169]().

Inside the task container, `cmd/ax-task-runner/main.go` acts as PID 1, loading `AX_TASK_YAML` and `AX_WORKSPACE_YAML` and initializing the runner library [cmd/ax-task-runner/main.go:36-64]().

Task Execution and Walkthrough Flow:
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DemoScript["demo.sh walkthrough"]
        TaskManifest["examples/simple.yaml"]
    end

    subgraph "Code_Entity_Space"
        CLIApply["cmd/ax/main.go"]
        TaskRunner["cmd/ax-task-runner/main.go"]
        MetadataSvc["internal/metadata"]
        ServerAPI["internal/server"]
    end

    DemoScript --> CLIApply
    TaskManifest --> CLIApply
    CLIApply --> ServerAPI
    ServerAPI --> TaskRunner
    TaskRunner --> MetadataSvc
```
Sources: [Makefile:142-145](), [demo.sh:1-173](), [examples/simple.yaml:1-34](), [cmd/ax-task-runner/main.go:1-76]()

## Connecting via Kube Context, `$AX_SERVER`, and Tunnels

The `ax` client automatically discovers control plane endpoints using kube context inspection or explicit environment variables like `AX_SERVER`. When direct routing to `ax-server` is unavailable inside the cluster, the client transparently manages background port-forwarding tunnels persisted under `~/.ax/tunnels`.

Sources: [docs/installation.md:33-49]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [DESIGN.md](DESIGN.md)
- [internal/server/server.go](internal/server/server.go)
- [internal/store/memory/store.go](internal/store/memory/store.go)
- [internal/store/postgres/store.go](internal/store/postgres/store.go)
- [internal/store/postgres/store_test.go](internal/store/postgres/store_test.go)
- [internal/store/store.go](internal/store/store.go)
- [pkg/apis/v1alpha1/task.pb.go](pkg/apis/v1alpha1/task.pb.go)
- [test/e2e/e2e_test.go](test/e2e/e2e_test.go)

</details>



## Purpose and Scope

This document details the end-to-end system architecture of AX, a declarative, Kubernetes-style orchestrator for autonomous agent workloads [DESIGN.md:1-5](). It specifies the control plane topology, the direct-execution design bypassing etcd in favor of PostgreSQL and fine-grained distributed locking [DESIGN.md:3-5](), the state ownership split between storage and Agent Substrate [DESIGN.md:7-8](), and the execution path from the `ax` CLI through the gRPC service (`ax-server`) to the `TaskReconciler`, down to Agent Substrate actors hosting `ax-task-runner` inside sandboxes [DESIGN.md:24-31]().

Sources: [DESIGN.md:1-31]()

---

## End-to-End System Topology

AX implements a direct-execution control plane architecture [DESIGN.md:3-5](). Rather than storing tasks as custom resources in Kubernetes etcd—which faces storage limits and write-rate bottlenecks—AX persists state as protojson documents in PostgreSQL and coordinates mutations via distributed leases, reconciling directly with Agent Substrate [DESIGN.md:3-5]().

### Component Interaction & Code Entity Mapping

The following diagram bridges natural language system roles to the specific Go types, packages, and gRPC services implemented in the codebase.

Title: "AX End-to-End Component Topology"
```mermaid
graph TD
    subgraph "ClientSpace"
        CLI["cmd/ax/main.go"]
    end

    subgraph "ControlPlane"
        Server["internal/server.Server<br/>(internal/server/server.go)"]
        Store["internal/store.Store<br/>(PostgreSQL / Memory)"]
        Locker["internal/lock.Locker<br/>(Lease-based Lock)"]
        Reconciler["internal/controller.TaskReconciler<br/>(internal/controller/reconciler.go)"]
    end

    subgraph "ExecutionSubstrate"
        Sub["internal/substrate.Client<br/>(Agent Substrate API)"]
        Actor["AgentSubstrateActor<br/>(Sandbox Container)"]
    end

    subgraph "TaskRuntime"
        Runner["cmd/ax-task-runner<br/>(/usr/local/bin/ax-task-runner)"]
        Meta["internal/metadata<br/>(Metadata Server :80)"]
    end

    CLI -->|gRPC RPCs| Server
    Server -->|Acquires Lock| Locker
    Server -->|Read/Write State| Store
    Server -->|Direct Reconcile| Reconciler
    Reconciler -->|Create/Suspend/Delete| Sub
    Sub -->|Spawns & Manages| Actor
    Actor -->|Runs Entrypoint| Runner
    Runner -->|Queries| Meta
```
Sources: [DESIGN.md:7-22](), [internal/server/server.go:41-75](), [internal/controller/reconciler.go:59-92]()

---

## State Ownership Split

To prevent split-brain and staleness between the control plane and runtime, AX enforces a strict state ownership split between PostgreSQL and Agent Substrate [DESIGN.md:7-8]():

- **PostgreSQL (`internal/store`)**: Owns resource specs, metadata, and the parts of a task's status managed by AX (`Pending`, `Failed`, `Terminating`, task ID, and workspace setup status) [DESIGN.md:7-8]().
- **Agent Substrate (`internal/substrate`)**: Owns the actor's active runtime state (its phase while provisioned, actor instance data, `workerIP`, and the `Ready` condition) [DESIGN.md:7-8](). 

When tasks are fetched or listed via `GetTask` or `ListTasks`, `ax-server` overlays live status from Agent Substrate dynamically, ensuring AX never maintains a stale local copy of active actor execution states [DESIGN.md:7-8](), [internal/server/server.go:106-142]().

Sources: [DESIGN.md:7-8](), [internal/server/server.go:106-142]()

---

## Storage Layer & Locking

- **Storage (`internal/store`)**: Implements the `store.Store` interface providing an in-memory store for tests and a PostgreSQL backend (`github.com/jackc/pgx/v5`) for production [go.mod:8](), [DESIGN.md:7](). Resources are serialized as protojson documents alongside schema migration tables [DESIGN.md:7]().
- **Distributed Locking (`internal/lock`)**: Mutating actions (such as `CreateTask` or `SuspendTask`) acquire an exclusive distributed lease via `lock.Locker` to serialize concurrent operations across multiple `ax-server` replicas [DESIGN.md:7](), [internal/server/server.go:158-166]().
- **Reconciliation (`internal/controller`)**: `TaskReconciler` translates tasks into `ActorTemplate` specs, provisions atespaces, and controls actor lifecycles via `substrate.Client` [internal/controller/reconciler.go:59-185]().

Sources: [go.mod:8](), [DESIGN.md:3-7](), [internal/server/server.go:158-166](), [internal/controller/reconciler.go:59-185]()

---

## Reconcile Loop & Data Flow

The control plane coordinates desired state against actual state through gRPC handlers and direct execution routines in `ax-server` and `TaskReconciler` [internal/server/server.go:106-208]().

Title: "AX Direct-Execution and Reconcile Data Flow"
```mermaid
sequenceDiagram
    participant CLI as cmd/ax
    participant Srv as internal/server.Server
    participant Lock as internal/lock.Locker
    participant St as internal/store.Store
    participant Reconciler as internal/controller.TaskReconciler
    participant Sub as internal/substrate.Client
    participant Runner as cmd/ax-task-runner

    CLI->>Srv: CreateTask() / Apply Manifest
    Srv->>Lock: Lock(task, atespace, name)
    Lock-->>Srv: Unlock Func
    Srv->>St: SaveTask() [Phase: Pending]
    Srv->>Reconciler: Suspend(ctx, task, workspace)
    Reconciler->>Sub: EnsureAtespace() & EnsureActorTemplate()
    Reconciler->>Sub: Create/Resume Actor
    Sub->>Runner: Spawn Sandbox & Inject Env (AX_TASK_YAML)
    Runner-->>Sub: Readiness OK (/readyz)
    Reconciler-->>Srv: Reconciled Status [Phase: Running]
    Srv->>St: SaveTask()
    Srv-->>CLI: Return Task Object
```
Sources: [DESIGN.md:24-31](), [internal/server/server.go:144-208](), [internal/controller/reconciler.go:130-200]()

---

## Internal Package Structure and Responsibilities

The codebase is structured into modular internal packages and protocol definitions:

| Package / Path | Primary Responsibility | Key Types and Functions |
|---|---|---|
| `pkg/apis/v1alpha1` | Protocol buffer definitions, generated Go bindings, and validation rules for `Task`, `Workspace`, and `Model`. | `Task`, `WorkspaceSpec`, `ValidateTask()` [internal/server/server.go:28](), [internal/server/server.go:149]() |
| `internal/server` | gRPC API server multiplexing gRPC streams and HTTP `/healthz` checks. | `server.Server`, `NewServer()`, `Handler()` [internal/server/server.go:45-96]() |
| `internal/store` | Storage backend interface supporting in-memory and PostgreSQL deployments. | `store.Store`, `GetTask()`, `SaveTask()` [internal/server/server.go:26](), [internal/server/server.go:114-201]() |
| `internal/lock` | Locker abstraction providing memory and lease-based distributed locks. | `lock.Locker`, `NewMemoryLocker()` [internal/server/server.go:25](), [internal/server/server.go:67]() |
| `internal/controller` | Reconciling loop managing desired state transitions, actors, readiness, and teardown. | `TaskReconciler`, `ensureSubstrateResources()` [internal/controller/reconciler.go:58-135]() |
| `internal/substrate` | Integration layer communicating with the Agent Substrate Control API. | `substrate.Client`, `EnsureAtespace()` [internal/controller/reconciler.go:33](), [internal/controller/reconciler.go:155-162]() |
| `internal/model` | Model client resolving provider configurations and API key secrets. | Model resolution logic [DESIGN.md:30]() |
| `internal/workspace` | Workspace preparation planner materializing git clones, MCP servers, and skills. | Workspace materialization [DESIGN.md:30]() |
| `internal/metadata` | Guest metadata server daemon providing `/healthz`, `/readyz`, and metadata endpoints. | HTTP/1.1 + h2c daemon [DESIGN.md:30]() |
| `cmd/ax-task-runner` | PID 1 task supervision and runner entrypoint inside the sandbox container. | `/usr/local/bin/ax-task-runner`, env injection (`AX_TASK_YAML`) [DESIGN.md:30]() |

Sources: [DESIGN.md:24-31](), [internal/server/server.go:17-96](), [internal/controller/reconciler.go:31-92]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/manifests.md](docs/manifests.md)
- [pkg/apis/v1alpha1/types.go](pkg/apis/v1alpha1/types.go)

</details>



This page provides a deep technical dive into the core domain model of AX (`ax.io/v1alpha1`), explaining atespace scoping, the task lifecycle, conditions, suspend/resume checkpointing, two-phase deletion, and the configuration primitives: `Workspace`, `Gateway`, and `Model`.

---

## 1. Atespace Scoping and Multi-Tenancy

Every AX resource (`Task`, `Workspace`, `Gateway`, `Model`) belongs to an **atespace** (agent-namespace). The default atespace is `default` [pkg/apis/v1alpha1/types.go:37](), [docs/concepts.md:3](). 

`metadata.name` and `metadata.atespace` become Substrate resource names, so they must be lowercase RFC 1123 labels: at most 63 lowercase alphanumeric characters or `-`, starting and ending with an alphanumeric character [docs/manifests.md:5](). When requests omit an atespace, the control plane automatically defaults it to `default` [pkg/apis/v1alpha1/types.go:37](). If an explicit CLI flag disagrees with `metadata.atespace`, the resource is rejected before submission [docs/manifests.md:7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ClientReq["Client API Request or ax apply"] --> AtespaceValidation["Validate RFC 1123 & Atespace Scope"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AtespaceValidation --> ServerHandler["server.Server handlers"]
        ServerHandler --> StoreLookup["store.Store interface"]
        StoreLookup --> PostgresStore["PostgreSQL Store implementation"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1.1: Natural Language to Code Entity Space mapping for atespace resolution and validation.*

**Sources:**
- [pkg/apis/v1alpha1/types.go:37-41]()
- [docs/concepts.md:1-4]()
- [docs/manifests.md:5-8]()

---

## 2. Task Lifecycle, Phases, and Conditions

A `Task` represents the smallest unit of isolated execution in AX. Tasks move through a deterministic state machine managed by the control plane and exposed via gRPC/CLI [docs/concepts.md:5-9]().

### Task Phases
The control plane explicitly stores only AX-owned phases (`IsAXPhase`), while transient actor states are queried dynamically from Agent Substrate [pkg/apis/v1alpha1/types.go:129-135](), [docs/concepts.md:13]():
- `PhasePending`: The task record is accepted by the store, but its backing execution actor is not yet provisioned [pkg/apis/v1alpha1/types.go:43-46]().
- `PhaseRunning`: The sandbox container is active, workspaces are materialized, and `ax-task-runner` is supervising execution [docs/concepts.md:7](), [pkg/apis/v1alpha1/types.go:57-58]().
- `PhaseSuspended`: The task actor is checkpointed and paused, preserving state while minimizing resource consumption [pkg/apis/v1alpha1/types.go:63-64]().
- `PhaseTerminating`: The task is undergoing two-phase deletion [pkg/apis/v1alpha1/types.go:50-52]().
- `PhaseFailed`: Execution terminated with an unrecoverable error or actor crash [pkg/apis/v1alpha1/types.go:47-49]().
- `PhaseResuming` / `PhaseSuspending` / `PhaseUnknown`: Intermediate or runtime actor states read from Agent Substrate [pkg/apis/v1alpha1/types.go:59-67]().

### Task Conditions and Reasons
Tasks report fine-grained status via Kubernetes-style conditions (`ConditionReady`, `ConditionWorkspaceReady`) [pkg/apis/v1alpha1/types.go:70-78]() backed by descriptive reasons such as `ReasonTaskRunning`, `ReasonWorkspaceInitializing`, `ReasonSubstrateUnavailable`, and `ReasonTemplateCreationFailed` [pkg/apis/v1alpha1/types.go:88-123]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TaskSubmitted["Task Submitted"] --> PhasePending["Phase: Pending"]
        PhasePending --> PhaseRunning["Phase: Running"]
        PhaseRunning --> PhaseSuspended["Phase: Suspended"]
        PhaseRunning --> PhaseTerminating["Phase: Terminating"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TaskSubmitted --> CreateTask["server.Server.CreateTask"]
        CreateTask --> SaveStore["store.Store.SaveTask"]
        PhaseRunning --> ReconcileWorker["internal/controller.TaskReconciler"]
        PhaseTerminating --> MarkDeleting["store.Store.MarkTaskDeleting"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2.1: Mapping Task lifecycle states to code entities in `server.Server`, `store.Store`, and `TaskReconciler`.*

**Sources:**
- [pkg/apis/v1alpha1/types.go:43-135]()
- [docs/concepts.md:11-21]()

---

## 3. Suspend/Resume Checkpointing and Two-Phase Deletion

AX provides explicit primitives for checkpointing and safe resource garbage collection via gRPC methods (`SuspendTask`, `ResumeTask`, `DeleteTask`).

### Suspend/Resume Checkpointing
Suspending a task instructs Agent Substrate to snapshot container state and pause execution. Resuming restores the actor from its checkpoint [docs/concepts.md:20-21]().

### Two-Phase Deletion
Task deletion follows a strict two-phase protocol [pkg/apis/v1alpha1/types.go:50-52]()]:
1. **Phase One (`MarkTaskDeleting`)**: `server.Server` transitions the task phase to `Terminating` (`PhaseTerminating`) rather than immediately purging the record.
2. **Phase Two (Controller Teardown)**: The controller (`internal/controller`) detects the `Terminating` phase, destroys the substrate actor/sandbox, and deletes the storage record.

```mermaid
sequenceDiagram
    participant CLI as ax CLI
    participant Srv as server.Server
    participant Store as store.Store
    participant Ctrl as TaskReconciler

    CLI->>Srv: DeleteTask(atespace, name)
    Srv->>Store: MarkTaskDeleting(atespace, name)
    Note over Store: Phase -> Terminating
    Store-->>Srv: Success
    Srv-->>CLI: DeleteTaskResponse{}
    
    loop Reconcile Loop
        Ctrl->>Store: GetTasks(Terminating)
        Ctrl->>Substrate: Destroy Actor & Sandbox
        Ctrl->>Store: Delete Task Record
    end
```
*Figure 3.1: Two-phase deletion sequence across client, server, store, and controller.*

**Sources:**
- [pkg/apis/v1alpha1/types.go:48-52]()
- [docs/concepts.md:20-21]()

---

## 4. Configuration Primitives: Workspace, Gateway, and Model

AX defines declarative configuration primitives that decouple environment preparation, network controls, and LLM provider configuration from task definitions [docs/concepts.md:22-36]().

### Workspace
A `Workspace` defines pre-wired assets materialized inside the sandbox before execution starts [docs/concepts.md:24-33](), [docs/manifests.md:76-105]():
- **Git Repositories**: Cloned into designated subdirectories with branch and depth control [docs/manifests.md:97-102]() [docs/concepts.md:28]().
- **Static Files**: Arbitrary file injections [docs/manifests.md:103-105]() [docs/concepts.md:28]().
- **MCP Servers and Registries**: Model Context Protocol servers configured for tool integration [docs/concepts.md:29]().
- **Skills**: Skill packages and registries resolved and materialized at specified paths [docs/concepts.md:30]().

Workspaces are immutable once created; modifying an existing Workspace fails with `FailedPrecondition` [docs/manifests.md:76-78]().

### Gateway
A `Gateway` defines network egress rules for tasks [docs/manifests.md:48-55](). A task binds at most one `Gateway` via `spec.gateway` and can only reach external hosts allowed by that gateway's rules. A task with no bound gateway has no external network access [docs/manifests.md:50](). Gateway rules are snapshotted into the task upon creation; subsequent edits to the `Gateway` resource do not affect running tasks [docs/manifests.md:52]().

### Model
A `Model` configures the LLM provider, identifier, parameters, and Kubernetes secret references for credentials (`secretKey`) [docs/concepts.md:34-36]().

| Primitive | Primary Responsibility | Key Spec Fields |
|---|---|---|
| `Task` | Execution sandbox & process supervisor | `image`, `command`, `workspace`, `gateway`, `debug`, `resources`, `config` |
| `Workspace` | Pre-warmed environment synthesis | `git`, `files`, `mcp`, `skills` |
| `Gateway` | Egress network policy definition | `rules` (hosts, protocols, headers) |
| `Model` | LLM provider mapping & credentials | `provider`, `model`, `secretKey`, `parameters` |

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserManifest["User YAML Manifest"] --> ApplyCmd["ax apply Command"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ApplyCmd --> ValidateAPI["internal/apivalidation"]
        ValidateAPI --> StoreSave["store.Store interface"]
        StoreSave --> ReconcilerBind["internal/controller.TaskReconciler"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 4.1: Natural Language to Code Entity Space mapping for configuration resource processing.*

**Sources:**
- [docs/concepts.md:22-36]()
- [docs/manifests.md:48-55,76-105]()
- [pkg/apis/v1alpha1/types.go:32-36]()

---

# Page: API & Data Model (ax.io/v1alpha1)

# API & Data Model (ax.io/v1alpha1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buf.gen.yaml](buf.gen.yaml)
- [buf.yaml](buf.yaml)
- [hack/tools/buf/go.mod](hack/tools/buf/go.mod)
- [hack/tools/buf/go.sum](hack/tools/buf/go.sum)
- [pkg/apis/v1alpha1/ax.pb.go](pkg/apis/v1alpha1/ax.pb.go)
- [pkg/apis/v1alpha1/ax.proto](pkg/apis/v1alpha1/ax.proto)
- [pkg/apis/v1alpha1/ax_grpc.pb.go](pkg/apis/v1alpha1/ax_grpc.pb.go)
- [pkg/apis/v1alpha1/common.pb.go](pkg/apis/v1alpha1/common.pb.go)
- [pkg/apis/v1alpha1/common.proto](pkg/apis/v1alpha1/common.proto)
- [pkg/apis/v1alpha1/model.pb.go](pkg/apis/v1alpha1/model.pb.go)
- [pkg/apis/v1alpha1/workspace.pb.go](pkg/apis/v1alpha1/workspace.pb.go)
- [pkg/apis/v1alpha1/workspace.proto](pkg/apis/v1alpha1/workspace.proto)

</details>



The `pkg/apis/v1alpha1` package defines the core declarative API schema and data model for AX under the `ax.io/v1alpha1` API group [pkg/apis/v1alpha1/ax.proto:17](). It establishes Kubernetes-style custom resource definitions and gRPC service contracts that govern agent workloads, execution environments, network boundaries, and model providers through Protocol Buffers (`ax.proto`), generated Go bindings (`ax.pb.go`, `ax_grpc.pb.go`), and translation/validation helpers.

Sources: [pkg/apis/v1alpha1/ax.proto:1-57](), [pkg/apis/v1alpha1/ax.pb.go:1-38]()

Title: "Natural Language Space to Code Entity Space (API & Data Model)"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTaskExecution"]
        B["PreWiredWorkspaces"]
        C["EgressGateways"]
        D["ModelProviders"]
    end

    subgraph "CodeEntitySpace"
        A --> E["Task / pkg/apis/v1alpha1/ax.proto"]
        B --> F["Workspace / pkg/apis/v1alpha1/workspace.proto"]
        C --> G["Gateway / pkg/apis/v1alpha1/gateway.proto"]
        D --> H["Model / pkg/apis/v1alpha1/model.proto"]
    end
```
Sources: [pkg/apis/v1alpha1/ax.proto:19-22]()

---

## Child Page Overview & References

This page acts as a parent overview for the AX API and data model. Detailed field specifications, service methods, and parsing logic are maintained in the following child pages:

### 2.1 Resource Schemas: Task, Workspace, Gateway, Model
Field-by-field reference for the four custom resources in the protos and types: `ObjectMeta`, `TaskSpec`/`TaskStatus` (image, command, env, resources, debug, config, workspace/gateway refs), `WorkspaceSpec`, `GatewaySpec`, `ModelSpec`, YAML manifest shapes, legacy normalizers, and digest pinning rules.
- For details, see [Resource Schemas: Task, Workspace, Gateway, Model](#2.1).

### 2.2 AX gRPC Service
Reference for the AX gRPC service in `ax_grpc.pb.go`/`ax.proto`: `Get`, `List`, `Create`, `Update`, and `Delete` for Tasks, Workspaces, Gateways, and Models, plus `SuspendTask`, `ResumeTask`, error codes, pagination, and the atespace defaulting contract.
- For details, see [AX gRPC Service](#2.2).

### 2.3 Admission Validation & Resource Limits
Server-side admission rules in `internal/apivalidation` (`common.go`, `task.go`, `workspace.go`, `gateway.go`, `model.go`) covering RFC 1123 names/atespaces, workspace path collisions, gateway rule validation, and image digest pinning; plus `internal/resources/quantity.go` CPU millicore and memory parsing into Substrate `ResourceRequirements` and surfaced error reasons.
- For details, see [Admission Validation & Resource Limits](#2.3).

Title: "Control Plane and RPC Interfaces"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        I["ControlPlaneRPCs"]
        J["ResourceLimitsAndValidation"]
    end

    subgraph "CodeEntitySpace"
        I --> K["service AX / pkg/apis/v1alpha1/ax.proto"]
        I --> L["GetTask / CreateTask / SuspendTask / ax_grpc.pb.go"]
        J --> M["ParseResources / internal/resources/quantity.go"]
        J --> N["ResourceList / ResourcesSpec / pkg/apis/v1alpha1/common.proto"]
    end
```
Sources: [pkg/apis/v1alpha1/ax.proto:27-57](), [pkg/apis/v1alpha1/common.proto:30-37]()

---

# Page: Resource Schemas: Task, Workspace, Gateway, Model

# Resource Schemas: Task, Workspace, Gateway, Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manifests.md](docs/manifests.md)
- [internal/apivalidation/task.go](internal/apivalidation/task.go)
- [internal/apivalidation/task_test.go](internal/apivalidation/task_test.go)
- [pkg/apis/v1alpha1/gateway.proto](pkg/apis/v1alpha1/gateway.proto)
- [pkg/apis/v1alpha1/model.proto](pkg/apis/v1alpha1/model.proto)
- [pkg/apis/v1alpha1/task.proto](pkg/apis/v1alpha1/task.proto)
- [pkg/apis/v1alpha1/types.go](pkg/apis/v1alpha1/types.go)
- [pkg/apis/v1alpha1/types_test.go](pkg/apis/v1alpha1/types_test.go)

</details>



## Purpose and Scope

This page provides a comprehensive field-by-field reference for the four primary custom resources defined in the `ax.io/v1alpha1` API group: `Task`, `Workspace`, `Gateway`, and `Model`. It covers core protocol buffer definitions (`pkg/apis/v1alpha1/ax.proto`, `gateway.proto`, `workspace.proto`, `model.proto`), serialization and normalization logic in `pkg/apis/v1alpha1/types.go`, YAML manifest layouts from `docs/manifests.md`, RFC 1123 name validation rules, resource sizing constraints, image digest pinning requirements, and workspace/gateway binding models.

Sources: `[pkg/apis/v1alpha1/ax.proto:1-57](), [pkg/apis/v1alpha1/gateway.proto:25-54](), [pkg/apis/v1alpha1/types.go:32-171](), [docs/manifests.md:1-146]()`

---

## 1. Declarative Primitives & Data Flow Architecture

AX models agentic orchestration around four atomic declarative primitives: `Task`, `Workspace`, `Gateway`, and `Model`. The diagram below bridges the natural language conceptual space with the underlying protocol buffer message definitions and Go types in `pkg/apis/v1alpha1/`.

### Diagram: Natural Language to Code Entity Mapping for AX Resources
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_Task["Task Definition"]
    NL_Workspace["Workspace Definition"]
    NL_Gateway["Gateway Definition"]
    NL_Model["Model Definition"]
    end

    subgraph "CodeEntitySpace"
    CE_Task["v1alpha1.Task / TaskSpec pkg/apis/v1alpha1/ax.proto:26"]
    CE_Workspace["v1alpha1.Workspace / WorkspaceSpec pkg/apis/v1alpha1/workspace.proto:25"]
    CE_Gateway["v1alpha1.Gateway / GatewaySpec pkg/apis/v1alpha1/gateway.proto:35"]
    CE_Model["v1alpha1.Model / ModelSpec pkg/apis/v1alpha1/model.proto:24"]
    CE_Meta["v1alpha1.ObjectMeta pkg/apis/v1alpha1/common.proto"]
    end

    NL_Task --> CE_Task
    NL_Workspace --> CE_Workspace
    NL_Gateway --> CE_Gateway
    NL_Model --> CE_Model
    CE_Task --> CE_Meta
    CE_Workspace --> CE_Meta
    CE_Gateway --> CE_Meta
    CE_Model --> CE_Meta
```

Sources: `[pkg/apis/v1alpha1/ax.proto:26-32](), [pkg/apis/v1alpha1/gateway.proto:35-40](), [pkg/apis/v1alpha1/model.proto:24-29]()`

---

## 2. Common Metadata: ObjectMeta & RFC 1123 Validation

Every AX resource shares a common metadata structure (`ObjectMeta`) that governs tenant scoping, naming, and creation timestamps.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier for the resource within its `atespace`. Must satisfy RFC 1123 label requirements [docs/manifests.md:5](). |
| `atespace` | `string` | Tenant scoping namespace. Defaults to `"default"` if omitted or when specified via flags [docs/manifests.md:7](). |
| `create_time` | `google.protobuf.Timestamp` | Server-assigned timestamp recording when the resource was created. |

### RFC 1123 Name Validation Rules
`metadata.name` and `metadata.atespace` become underlying Agent Substrate resource names. Consequently, they must be lowercase RFC 1123 labels: at most 63 lowercase alphanumeric characters or hyphens (`-`), starting and ending with an alphanumeric character [docs/manifests.md:5](). The CLI and server reject non-compliant names upfront to prevent downstream actor creation failures like `ActorCreationFailed` [docs/manifests.md:5]().

Sources: `[docs/manifests.md:5-7]()`

---

## 3. Task: Spec and Status

A `Task` defines an isolated agent execution sandbox, linking a reusable workspace and gateway, specifying container images and commands, configuring environment variables, setting sandbox resource limits, and tracking runtime phases `[pkg/apis/v1alpha1/ax.proto:26-57]()`.

### Task Field Reference
*   `spec.image` (`string`): Container image pinned by digest (e.g., `ghcr.io/my-org/my-agent-image@sha256:...`) to execute inside the sandbox [docs/manifests.md:18, 38](). Tag-only references are rejected at template creation time to prevent silent snapshot invalidation [docs/manifests.md:38]().
*   `spec.command` (`repeated string`): Command-line arguments executed by the task runner `[pkg/apis/v1alpha1/ax.proto:36]()`.
*   `spec.env` (`repeated EnvVar`): Environment variables injected into the container (`name` and `value` strings) `[pkg/apis/v1alpha1/ax.proto:37]()`.
*   `spec.resources` (`ResourcesSpec`): Compute resource `requests` and `limits` for `cpu` and `memory` (`ResourceList`) `[pkg/apis/v1alpha1/ax.proto:38]()`. Sandbox sizing relies strictly on limits; any omitted dimension defaults to `1` CPU (`1000m`) and `512Mi` memory [docs/manifests.md:58]().
*   `spec.workspace` (`WorkspaceRef`): Binds a single `Workspace` by `name` and optional `path` (defaulting to `/workspace`) `[pkg/apis/v1alpha1/ax.proto:43]()`. This path serves as the working directory for `spec.command` [docs/manifests.md:42]().
*   `spec.gateway` (`GatewayRef`): Binds a single `Gateway` by `name` to enforce outbound egress policies `[pkg/apis/v1alpha1/ax.proto:57]()`. Rules are copied at creation time [docs/manifests.md:52]().
*   `spec.debug` (`bool`): Enables in-container guest services (process execution and file access) that power `ax ssh`. Off by default `[pkg/apis/v1alpha1/ax.proto:46]()`.
*   `spec.config` (`google.protobuf.Struct`): Free-form, runner-defined configuration object passed to the runner via `AX_TASK_YAML` and the metadata endpoint `[pkg/apis/v1alpha1/ax.proto:53]()`. Bounded to 16 KiB as JSON and immutable after creation [docs/manifests.md:64]().
*   `status.phase` (`string`): Current lifecycle phase (e.g., `Pending`, `Running`, `Failed`, `Terminating`, `Suspended`) [pkg/apis/v1alpha1/types.go:44-64]().
*   `status.id` / `status.actor` / `status.workerIP` (`string`): Substrate identifiers and network coordinates for the running actor `[pkg/apis/v1alpha1/ax.proto:57]()`.
*   `status.conditions` (`repeated Condition`): Array of condition statuses (e.g., `Ready`, `WorkspaceReady`) containing `type`, `status`, `update_time`, `reason`, and `message` `[pkg/apis/v1alpha1/ax.proto:57]()`.

### Task YAML Manifest Shape
```yaml
apiVersion: ax.io/v1alpha1
kind: Task
metadata:
  name: task123
  atespace: default
spec:
  image: "ghcr.io/my-org/my-agent-image@sha256:..."
  command: ["python", "agent.py"]
  env:
    - name: ENVIRONMENT
      value: "production"
  resources:
    limits:
      cpu: "2"
      memory: "4Gi"
  workspace:
    name: default-workspace
    path: "/workspace"
  gateway:
    name: review-bot-gw
  debug: true
```

Sources: `[pkg/apis/v1alpha1/ax.proto:26-57](), [pkg/apis/v1alpha1/types.go:30-78](), [docs/manifests.md:12-34]()`

---

## 4. Workspace: Spec Reference

A `Workspace` pre-integrates Git repositories, static files, Model Context Protocol (MCP) servers, and skill packages so agents start fully prepared. Workspaces are immutable once created `[docs/manifests.md:78]()`.

### Workspace Field Reference
*   `spec.git` (`repeated GitRepo`): Repositories to clone (`name`, `repo`, `ref`, `dir`, `depth`) [pkg/apis/v1alpha1/workspace.proto:1-50]().
*   `spec.files` (`repeated File`): Static file attachments (`path` and raw `content`) [pkg/apis/v1alpha1/workspace.proto:51-60]().
*   `spec.mcp` (`MCPConfig`): Model Context Protocol server configurations, supporting `registries` (dynamic providers with queries) and explicit `servers` (`name`, `endpoint`, `command`, `args`) [pkg/apis/v1alpha1/workspace.proto:61-100]().
*   `spec.skills` (`SkillsConfig`): Agent skill packages configured via `registries` and a target mount `path` [pkg/apis/v1alpha1/workspace.proto:101-130]().

### Workspace YAML Manifest Shape
```yaml
apiVersion: ax.io/v1alpha1
kind: Workspace
metadata:
  name: default-workspace
  atespace: default
spec:
  git:
    - name: origin
      repo: "https://github.com/chalk/chalk.git"
      ref: "main"
  files:
    - path: "AGENTS.md"
      content: |
        # Project Guidelines
        - Run `go test ./...` before submitting changes.
  mcp:
    servers:
      - name: git-tools
        endpoint: "http://git-mcp.default.svc.cluster.local:8080"
  skills:
    path: "/.agents/skills"
```

Sources: `[pkg/apis/v1alpha1/workspace.proto:1-130](), [docs/manifests.md:80-110]()`

---

## 5. Gateway: Spec Reference

A `Gateway` resource defines reusable egress filtering rules for tasks, controlling outbound network access `[pkg/apis/v1alpha1/gateway.proto:35-54]()`.

### Gateway Field Reference
*   `spec.egress` (`repeated substrate.ateapi.v1.EgressRule`): Outbound allowlist rules imported directly from Agent Substrate (`http`, `https` with header replacement effects, and `tls_passthrough`) `[pkg/apis/v1alpha1/gateway.proto:53]()`.

### Gateway YAML Manifest Shape
```yaml
apiVersion: ax.io/v1alpha1
kind: Gateway
metadata:
  name: review-bot-gw
  atespace: default
spec:
  egress:
    - host: "api.github.com"
      ports: [443]
      protocol: HTTPS
```

Sources: `[pkg/apis/v1alpha1/gateway.proto:35-54]()`

---

## 6. Model: Spec Reference

A `Model` resource defines LLM provider configurations, selected models, secret references, and pass-through generation parameters `[pkg/apis/v1alpha1/model.proto:24-38]()`.

### Model Field Reference
*   `spec.provider` (`string`): LLM backend provider identifier (e.g., `google`, `anthropic`) `[pkg/apis/v1alpha1/model.proto:32]()`.
*   `spec.model` (`string`): Specific model version string (e.g., `gemini-3.8-flash`, `claude-opus-5`) `[pkg/apis/v1alpha1/model.proto:33]()`.
*   `spec.secret_key` (`SecretKeyRef`): Kubernetes secret reference containing the API key (`name` and `key`) `[pkg/apis/v1alpha1/model.proto:34, 40-43]()`.
*   `spec.parameters` (`google.protobuf.Struct`): Provider-specific generation settings (e.g., `maxTokens`, temperature) passed through as-is `[pkg/apis/v1alpha1/model.proto:37]()`.

### Model YAML Manifest Shape
```yaml
apiVersion: ax.io/v1alpha1
kind: Model
metadata:
  name: default-model
  atespace: default
spec:
  provider: google
  model: gemini-3.8-flash
  secretKey:
    name: gemini-api-secret
    key: GEMINI_API_KEY
```

Sources: `[pkg/apis/v1alpha1/model.proto:24-43]()`

---

## 7. Serialization, Strict Decoding, Normalization & Digest Pinning

The AX control plane handles custom resource serialization by bridging YAML manifests through protocol buffer JSON mappings (`protojson`) `[pkg/apis/v1alpha1/types.go:137-152]()`.

### Diagram: YAML-to-Proto Decoding and Normalization Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_Yaml["YAML Manifest Document"]
    end

    subgraph "CodeEntitySpace"
    CE_Decode["yaml.Node Decode pkg/apis/v1alpha1/types.go:165"]
    CE_Normalize["normalizer Function pkg/apis/v1alpha1/types.go:160"]
    CE_Json["protojson.Unmarshal pkg/apis/v1alpha1/types.go:152"]
    CE_Strict["Strict Unknown Field Rejection pkg/apis/v1alpha1/types.go:152"]
    end

    NL_Yaml --> CE_Decode
    CE_Decode --> CE_Normalize
    CE_Normalize --> CE_Json
    CE_Json --> CE_Strict
```

Sources: `[pkg/apis/v1alpha1/types.go:137-168]()`

### Legacy Normalizers & Strict Field Validation
*   **Normalizers**: Rewrites generically decoded documents in-place to support legacy manifest layouts (such as bare MCP server lists under `spec.mcp`) before strict validation `[pkg/apis/v1alpha1/types.go:158-161]()`.
*   **Strict Decoding**: Uses `protojson.UnmarshalOptions{}` without `DiscardUnknown: true`, causing misspelled or unrecognized fields (e.g., `imgae` instead of `image`) to be rejected with an unmarshal error `[pkg/apis/v1alpha1/types.go:151-152](), [pkg/apis/v1alpha1/types_test.go:124-130]()`.

### Digest Pinning Rules
Substrate requires `spec.image` (and a Workspace profile image) to be pinned by digest (e.g., `ghcr.io/my-org/my-agent-image@sha256:...`) [docs/manifests.md:38](). A tag-only reference is rejected at ActorTemplate creation time because mutable tags can silently invalidate actor snapshots [docs/manifests.md:38]().

Sources: `[pkg/apis/v1alpha1/types.go:137-168](), [pkg/apis/v1alpha1/types_test.go:124-130](), [docs/manifests.md:36-39]()`

---

# Page: AX gRPC Service

# AX gRPC Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/v1alpha1/ax.pb.go](pkg/apis/v1alpha1/ax.pb.go)
- [pkg/apis/v1alpha1/ax.proto](pkg/apis/v1alpha1/ax.proto)
- [pkg/apis/v1alpha1/ax_grpc.pb.go](pkg/apis/v1alpha1/ax_grpc.pb.go)
- [pkg/apis/v1alpha1/gateway.pb.go](pkg/apis/v1alpha1/gateway.pb.go)

</details>



This page provides a technical reference for the AX gRPC service implementation in `internal/server/server.go`, `pkg/apis/v1alpha1/ax.proto`, and `pkg/apis/v1alpha1/ax_grpc.pb.go` [internal/server/server.go:15-33](), [pkg/apis/v1alpha1/ax.proto:25-57](), [pkg/apis/v1alpha1/ax_grpc.pb.go:15-86](). It covers resource CRUD operations across all core resource kinds (`Task`, `Workspace`, `Gateway`, `Model`), pagination parameters, task lifecycle methods (`SuspendTask`, `ResumeTask`, `DeleteTask`), error mapping, and the atespace defaulting contract.

---

## 1. Service Architecture & Multiplexing

The AX control plane API is served by the `server.Server` struct, which embeds `v1alpha1.UnimplementedAXServer` and wraps a `store.Store` backend along with a `lock.Locker` and `Reconciler` [internal/server/server.go:35-54](). The server multiplexes gRPC (HTTP/2) traffic and HTTP health checks (`/healthz`) on a single port via `Server.Handler()` [internal/server/server.go:86-100]().

### Service & Code Entity Mapping

The following diagram maps the high-level API request flow to the concrete Go types and functions in `internal/server/server.go` and `pkg/apis/v1alpha1/ax.proto`.

**AX gRPC Server Code Entity Map**
```mermaid
graph TD
    subgraph "Transport Layer"
        HTTP["http.Handler (server.Handler)"]
        Health["/healthz Endpoint"]
        GRPC["grpc.Server (server.GRPCServer)"]
    end

    subgraph "gRPC Service Implementation [pkg/apis/v1alpha1/ax.proto]"
        Srv["server.Server"]
        Tasks["GetTask / ListTasks / CreateTask / DeleteTask / SuspendTask / ResumeTask"]
        Workspaces["GetWorkspace / ListWorkspaces / CreateWorkspace / DeleteWorkspace"]
        Gateways["GetGateway / ListGateways / CreateGateway / UpdateGateway / DeleteGateway"]
        Models["GetModel / ListModels / UpdateModel / DeleteModel"]
    end

    subgraph "Storage & Concurrency"
        Store["store.Store Interface"]
        Locker["lock.Locker Interface"]
    end

    HTTP -- "HTTP/1.1 GET" --> Health
    HTTP -- "HTTP/2 + application/grpc" --> GRPC
    GRPC -- "Dispatches to" --> Srv
    Srv --> Tasks
    Srv --> Workspaces
    Srv --> Gateways
    Srv --> Models
    Tasks --> Store
    Tasks --> Locker
    Workspaces --> Store
    Gateways --> Store
    Models --> Store
```
**Sources:** [internal/server/server.go:35-100](), [pkg/apis/v1alpha1/ax.proto:25-57]()

---

## 2. CRUD Operations, Pagination & Atespace Defaulting Contract

The AX API service exposes standard CRUD methods (`Get`, `List`, `Create`, `Update`, `Delete`) across the four core resource kinds defined in `pkg/apis/v1alpha1/ax.proto` [pkg/apis/v1alpha1/ax.proto:25-57]() and generated client/server bindings in `pkg/apis/v1alpha1/ax_grpc.pb.go` [pkg/apis/v1alpha1/ax_grpc.pb.go:62-86]():

*   **Tasks**: `GetTask`, `ListTasks`, `CreateTask`, `DeleteTask` [pkg/apis/v1alpha1/ax.proto:32-35]()
*   **Workspaces**: `GetWorkspace`, `ListWorkspaces`, `CreateWorkspace`, `DeleteWorkspace` [pkg/apis/v1alpha1/ax.proto:40-43]()
*   **Gateways**: `GetGateway`, `ListGateways`, `CreateGateway`, `UpdateGateway`, `DeleteGateway` [pkg/apis/v1alpha1/ax.proto:46-50]()
*   **Models**: `GetModel`, `ListModels`, `UpdateModel`, `DeleteModel` [pkg/apis/v1alpha1/ax.proto:53-56]()

### Atespace Defaulting Rules
All resource requests accept an `atespace` field (analogous to a Kubernetes namespace). If the client leaves `atespace` empty (`""`), the server automatically defaults it to `"default"` [internal/server/server.go:106-113](), [internal/server/server.go:155-159]().

### Pagination Semantics
List operations (such as `ListTasks`, `ListWorkspaces`, `ListGateways`, `ListModels`) accept `limit` and `offset` pagination parameters. For instance, list handlers default `limit` to `50` if unset and parse `offset` to page through underlying `store.Store` records [internal/server/server.go:124-142]().

### Immutability & Validation
When creating or updating resources, the server validates request payloads against v1alpha1 validation rules (e.g., `v1alpha1.ValidateTask`, `v1alpha1.ValidateWorkspace`, `v1alpha1.ValidateGateway`, `v1alpha1.ValidateModel`) [internal/server/server.go:149-151](). Exclusive mutation locks are acquired via `s.locker.Lock` to ensure consistent state transitions [internal/server/server.go:162-167](). Tasks are immutable once created; any attempt to recreate an existing task with a differing spec or non-pending phase is rejected [internal/server/server.go:169-175]().

**Sources:** [internal/server/server.go:102-208](), [pkg/apis/v1alpha1/ax.proto:25-57](), [pkg/apis/v1alpha1/ax_grpc.pb.go:62-86]()

---

## 3. Task Lifecycle Operations: Suspend, Resume & Delete

In addition to standard CRUD, tasks support specialized lifecycle management RPCs defined in `pkg/apis/v1alpha1/ax.proto` [pkg/apis/v1alpha1/ax.proto:32-37]():

*   **`SuspendTask`**: Pauses task execution and checkpoints state by updating the task phase/spec via `store.Store` [internal/server/server.go:36]().
*   **`ResumeTask`**: Resumes execution from a suspended or checkpointed state [internal/server/server.go:37]().
*   **`DeleteTask`**: Implements a deletion contract where the controller (`internal/controller`) gracefully tears down sandbox actors and releases substrate resources before record removal [internal/server/server.go:35]().

### Lifecycle Data Flow and Code Entities

**Task Lifecycle Data Flow**
```mermaid
sequenceDiagram
    participant CLI as ax CLI / Client
    participant Srv as server.Server
    participant Store as store.Store
    participant Ctrl as controller.TaskReconciler

    CLI->>Srv: SuspendTask(SuspendTaskRequest)
    Srv->>Store: GetTask + update spec/status
    Store-->>Srv: Task updated
    Srv-->>CLI: Updated Task
    
    Note over Ctrl,Store: Controller reconciles suspended state
    
    CLI->>Srv: DeleteTask(DeleteTaskRequest)
    Srv->>Store: DeleteTask record
    Store-->>Srv: Deleted
    Srv-->>CLI: DeleteTaskResponse
    
    Note over Ctrl,Store: Controller tears down actor
```
**Sources:** [internal/server/server.go:35-54](), [pkg/apis/v1alpha1/ax.proto:32-37]()

---

## 4. Error Codes & Status Mapping

The AX gRPC service translates internal store errors, locking failures, and validation errors into standard gRPC status codes using `google.golang.org/grpc/status` [internal/server/server.go:31-32]():

| Condition | gRPC Status Code | Description |
| :--- | :--- | :--- |
| Missing request or invalid argument | `codes.InvalidArgument` | Returned when required request parameters or specs are missing or invalid [internal/server/server.go:107-109](), [internal/server/server.go:145-151]() |
| Resource not found | `codes.NotFound` | Returned when `store.ErrNotFound` is encountered during `Get` or other lookup operations [internal/server/server.go:116-118]() |
| Locking failure / Aborted mutation | `codes.Aborted` | Returned when acquiring an exclusive resource lock fails [internal/server/server.go:163-166]() |
| Precondition violation | `codes.FailedPrecondition` | Returned when attempting an illegal mutation on an immutable resource or referencing a missing workspace [internal/server/server.go:171-173](), [internal/server/server.go:185-187]() |
| Internal storage or runtime error | `codes.Internal` | Returned upon unexpected database, store, or provisioning failures [internal/server/server.go:119-120](), [internal/server/server.go:201-203]() |

**Sources:** [internal/server/server.go:31-32](), [internal/server/server.go:102-208]()

---

# Page: Admission Validation & Resource Limits

# Admission Validation & Resource Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/apivalidation/common.go](internal/apivalidation/common.go)
- [internal/apivalidation/common_test.go](internal/apivalidation/common_test.go)
- [internal/apivalidation/gateway.go](internal/apivalidation/gateway.go)
- [internal/apivalidation/gateway_test.go](internal/apivalidation/gateway_test.go)
- [internal/apivalidation/model.go](internal/apivalidation/model.go)
- [internal/apivalidation/task.go](internal/apivalidation/task.go)
- [internal/apivalidation/task_test.go](internal/apivalidation/task_test.go)
- [internal/apivalidation/workspace.go](internal/apivalidation/workspace.go)
- [internal/apivalidation/workspace_test.go](internal/apivalidation/workspace_test.go)
- [internal/resources/quantity.go](internal/resources/quantity.go)
- [internal/resources/quantity_test.go](internal/resources/quantity_test.go)
- [internal/server/gateway.go](internal/server/gateway.go)
- [internal/server/workspace.go](internal/server/workspace.go)
- [pkg/apis/v1alpha1/task.proto](pkg/apis/v1alpha1/task.proto)

</details>



This page details the server-side admission rules and resource parsing logic implemented in `internal/apivalidation` (`common.go`, `task.go`, `workspace.go`, `gateway.go`, `model.go`) and `internal/resources/quantity.go`. These packages enforce strict structural, naming, path security, egress policy constraints, and Kubernetes-style quantity parsing before resources are persisted to the store or translated into Agent Substrate actors.

Sources: [internal/apivalidation/common.go:1-119](), [internal/resources/quantity.go:1-133]()

---

## 1. Object Metadata & Naming Rules

Every AX resource (`Task`, `Workspace`, `Gateway`, `Model`) includes `ObjectMeta` containing a `name` and optional `atespace`. Because names map directly to Agent Substrate resource identifiers (such as actors and `ActorTemplate` objects), they must comply with strict lowercase RFC 1123 label specifications.

### Key Validation Functions

*   `ValidateName(s string) error`: Enforces that resource names and atespaces do not exceed `MaxNameLength` (63 characters) and strictly match the regex pattern `^[a-z0-9]([-a-z0-9]*[a-z0-9])?$` [internal/apivalidation/common.go:33-48]().
*   `ValidateObjectMeta(meta *v1alpha1.ObjectMeta) error`: Validates both `metadata.name` and `metadata.atespace` (if provided) using `ValidateName` [internal/apivalidation/common.go:52-62]().

```mermaid
graph TD
    A["ValidateObjectMeta"] --> B{"meta.GetName() valid?"}
    B -- No --> C["ReturnInvalidNameError"]
    B -- Yes --> D{"meta.GetAtespace() != empty?"}
    D -- Yes --> E{"atespace valid?"}
    E -- No --> F["ReturnInvalidAtespaceError"]
    E -- Yes --> G["ReturnNilValid"]
    D -- No --> G
```
Sources: [internal/apivalidation/common.go:33-62](), [internal/apivalidation/common_test.go:25-60]()

---

## 2. Quantity Parsing & Resource Limits

Parsing of CPU and memory limits follows the Kubernetes `resource.Quantity` grammar, supporting decimal numbers, integer exponents, decimal SI suffixes, and binary SI suffixes.

### Key Parsing Subroutines

*   `ParseCPUMillicores(cpu string) (int64, error)`: Evaluates CPU quantity strings, verifies they are strictly positive and less than `MaxCPULimitCores` (1000 cores), multiplies by `1000` to convert cores to millicores, and rounds up fractional sub-millicores [internal/resources/quantity.go:25-47]().
*   `ParseMemoryBytes(memory string) (int64, error)`: Parses memory quantities into bytes, ensures positive values, rounds up fractional bytes, and guards against `int64` overflows [internal/resources/quantity.go:49-64]().
*   `parseQuantity(s string) (*big.Rat, error)`: Uses `quantityRegexp` to extract numeric coefficients and suffixes, constructing an exact `big.Rat` representation [internal/resources/quantity.go:101-126]().

```mermaid
graph TD
    A["ValidateResources"] --> B["ValidateCPULimit"]
    A --> C["ValidateMemoryLimit"]
    B --> D["ParseCPUMillicores"]
    C --> E["ParseMemoryBytes"]
    D --> F["parseQuantity"]
    E --> G["parseQuantity"]
    F --> H["ratCeilInt64"]
    G --> H
```
Sources: [internal/resources/quantity.go:25-133](), [internal/apivalidation/common.go:71-93]()

---

## 3. Task Admission Validation

Task specifications are checked via `ValidateTask`, which ensures proper binding references, task payload sizing, and execution resource limits.

### Key Validation Functions

*   `ValidateTask(t *v1alpha1.Task) error`: Validates object metadata, workspace/gateway references, config size, and overall task YAML payload size [internal/apivalidation/task.go:28-53]().
*   `ValidateTaskSize(t *v1alpha1.Task) error`: Marshals the task launch configuration to YAML (simulating `AX_TASK_YAML`) and verifies it stays within `MaxTaskYAMLSize` (31 KiB) [internal/apivalidation/task.go:78-89]().
*   `ValidateTaskConfig(spec *v1alpha1.TaskSpec) error`: Ensures that free-form runner configuration (`spec.config`) does not exceed `MaxTaskConfigSize` (16 KiB) when encoded as JSON [internal/apivalidation/task.go:94-106]().

```mermaid
graph TD
    A["ValidateTask"] --> B["ValidateObjectMeta"]
    B --> C["ValidateWorkspaceRef"]
    C --> D["ValidateGatewayRef"]
    D --> E["ValidateTaskConfig"]
    E --> F["ValidateTaskSize"]
    F --> G["ValidateResources"]
```
Sources: [internal/apivalidation/task.go:28-106](), [internal/apivalidation/task_test.go:35-104]()

---

## 4. Workspace & Path Security

Workspaces allow initializing git repositories, custom files, and agent skills. `ValidateWorkspace` protects the sandbox file structure against path traversal and malicious configuration.

### Key Validation Functions

*   `ValidateWorkspace(w *v1alpha1.Workspace) error`: Validates workspace metadata, optional execution profiles, and setup parameters [internal/apivalidation/workspace.go:27-39]().
*   `validateRelativePath(field, p string) error`: Rejects absolute paths and paths containing traversal sequences (`..`) that attempt to escape the workspace root [internal/apivalidation/workspace.go:117-128]().
*   `escapesWorkspaceRoot(relPath string) bool`: Evaluates `filepath.Clean` output to catch attempts to step above the root directory [internal/apivalidation/workspace.go:130-133]().
*   `validateGitRepo`: Rejects unsupported SSH git URLs, dangerous git command arguments (e.g. starting with `-`), and directory traversal values [internal/apivalidation/workspace.go:61-90]().

```mermaid
graph TD
    A["ValidateWorkspace"] --> B["ValidateObjectMeta"]
    B --> C["validateProfile"]
    B --> D["validateSetup"]
    D --> E["validateGitRepo"]
    D --> F["validateSetupFile"]
    D --> G["validateSkills"]
    F --> H["validateRelativePath"]
    H --> I["escapesWorkspaceRoot"]
```
Sources: [internal/apivalidation/workspace.go:27-133](), [internal/apivalidation/workspace_test.go:25-232]()

---

## 5. Gateway Egress Rules

Gateways control external network accessibility for tasks. `ValidateGateway` enforces strict egress policies before rules are applied to Substrate actors.

### Key Validation Functions

*   `ValidateGateway(g *v1alpha1.Gateway) error`: Validates object metadata and inspects every egress rule (`http`, `https`, or `tlsPassthrough`) [internal/apivalidation/gateway.go:32-61]().
*   `deniedEgressHostname(name string) error`: Prohibits wildcard (`*`) matching all hosts, direct IP addresses, and `localhost` bindings [internal/apivalidation/gateway.go:79-90]().
*   `isIPAddress(name string)`: Validates IP address strings using `netip.ParseAddr` and checks numeric trailing labels [internal/apivalidation/gateway.go:94-100]().

```mermaid
graph TD
    A["ValidateGateway"] --> B["ValidateObjectMeta"]
    B --> C["egressRuleFields"]
    C --> D{"Rule Kind Set?"}
    D -- No --> E["ErrorMissingKind"]
    D -- Yes --> F["ValidateReplaceHeadersCredential"]
    F --> G["deniedEgressHostname"]
    G --> H{"Wildcard with Credential?"}
    H -- Yes --> I["ErrorInvalidCredentialScope"]
    H -- No --> J["ValidatePorts"]
```
Sources: [internal/apivalidation/gateway.go:32-100]()

---

## 6. End-to-End Validation Data Flow

The following diagram bridges the natural language space of resource manifest submission to the concrete Go entities in `internal/apivalidation` and `internal/resources`:

```mermaid
graph TD
    ManifestYAML["ResourceManifestYAML"] --> ServerHandler["internal/server handlers"]
    ServerHandler --> DispatchKind{"Resource Kind"}
    DispatchKind -->|Task| ValidateTask["apivalidation.ValidateTask"]
    DispatchKind -->|Workspace| ValidateWorkspace["apivalidation.ValidateWorkspace"]
    DispatchKind -->|Gateway| ValidateGateway["apivalidation.ValidateGateway"]
    DispatchKind -->|Model| ValidateModel["apivalidation.ValidateModel"]
    
    ValidateTask --> ValidateObjectMeta["apivalidation.ValidateObjectMeta"]
    ValidateTask --> ValidateResources["apivalidation.ValidateResources"]
    ValidateResources --> ParseCPU["resources.ParseCPUMillicores"]
    ValidateResources --> ParseMem["resources.ParseMemoryBytes"]
    
    ParseCPU -->|"Invalid/Overflow"| ErrorSurface["gRPC codes.InvalidArgument"]
    ParseMem -->|"Invalid/Overflow"| ErrorSurface
    ValidateWorkspace -->|"Path Traversal"| ErrorSurface
    ValidateGateway -->|"IP/Wildcard Egress"| ErrorSurface
```
Sources: [internal/apivalidation/common.go:52-93](), [internal/apivalidation/task.go:28-53](), [internal/apivalidation/workspace.go:27-39](), [internal/apivalidation/gateway.go:32-61](), [internal/resources/quantity.go:25-64]()

---

# Page: CLI Reference (ax)

# CLI Reference (ax)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/ax/apply_test.go](cmd/ax/apply_test.go)
- [cmd/ax/main.go](cmd/ax/main.go)
- [cmd/ax/main_test.go](cmd/ax/main_test.go)

</details>



This page provides an overview of the `ax` command-line tool implemented in `cmd/ax/main.go`. The `ax` CLI serves as the primary administration and interaction interface for the AX control plane, following a Kubernetes-style operational model (`apply`, `get`, `describe`, `delete`, plus agent-specific verbs). 

As a PARENT page, this document outlines global flags, command dispatching logic, telemetry tracing setup, and gRPC client configuration. Detailed documentation for specific command groups is available in the child pages:
- For resource manifest operations, see [Resource Commands: apply, get, describe, delete](#3.1).
- For live streaming, suspension, and debugging, see [Lifecycle & Debug Commands: suspend, resume, ssh](#3.2).
- For context discovery and port-forwarding tunnels, see [Context & Tunnel Management](#3.3).
- For CLI tracing and OpenTelemetry integration, see [CLI Tracing (--trace)](#3.4).

Sources: [cmd/ax/main.go:43-135]()

---

## Global Flags and Configuration

The `ax` CLI accepts several global flags that control scoping, server endpoints, Kubernetes integration, and tracing before executing any subcommand [cmd/ax/main.go:151-202]().

| Flag | Shorthand | Default | Description |
| :--- | :--- | :--- | :--- |
| `--atespace` | `-a` | `"default"` | Scopes resource operations to a specific atespace [cmd/ax/main.go:159]() |
| `--namespace` | `-n` | `v1alpha1.DefaultSystemNamespace` | Kubernetes namespace where the AX control plane is deployed [cmd/ax/main.go:155-158]() |
| `--context` | *none* | `""` | Kubernetes context name; defaults to active context [cmd/ax/main.go:150]() |
| `--server` | *none* | `""` | Explicit AX API server address (bypasses auto-tunneling when provided) [cmd/ax/main.go:149]() |
| `--trace` | *none* | `false` | Enables OpenTelemetry command tracing to `os.Stderr` [cmd/ax/main.go:97](), [cmd/ax/main.go:199-200]() |

Sources: [cmd/ax/main.go:97](), [cmd/ax/main.go:141-202]()

---

## Command Dispatch and Server Connection

When invoked, the CLI reads `os.Args` via `parseGlobalArgs` to extract global flags, separate subcommand arguments (`cleanArgs`), and identify the primary command verb [cmd/ax/main.go:43-62](), [cmd/ax/main.go:155-207](). Certain commands like `version`, `help`, `ctx`, and `tunnel` execute locally without needing a control plane connection [cmd/ax/main.go:64-83](). For all resource and execution commands, `ax` initializes tracing via `startCommandTrace` and resolves the control plane endpoint via `tunnel.EnsureServerURL` before dispatching to the appropriate runner function [cmd/ax/main.go:97-135]().

### CLI Execution & Dispatch Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_ARGS["ax [command] [flags]"]
        STANDALONE["StandaloneCommands (ctx, tunnel, version)"]
        REMOTE_CMDS["ControlPlaneCommands (apply, get, ssh, etc.)"]
    end

    subgraph "CodeEntitySpace"
        MAIN["main.main()"]
        FLAG_PARSE["parseGlobalArgs()"]
        TRACE_START["startCommandTrace()"]
        TUNNEL_RESOLVE["tunnel.EnsureServerURL()"]
        CMD_SWITCH["command dispatch switch"]
    end

    CLI_ARGS --> MAIN
    MAIN --> FLAG_PARSE
    FLAG_PARSE -->|"cmd == version/ctx/tunnel"| STANDALONE
    FLAG_PARSE -->|"cmd == apply/get/ssh/etc"| TRACE_START
    TRACE_START --> TUNNEL_RESOLVE
    TUNNEL_RESOLVE --> CMD_SWITCH
```
Sources: [cmd/ax/main.go:43-135](), [cmd/ax/main.go:151-207]()

---

## gRPC Client Setup and Tunnel Resolution

The connection layer translates high-level cluster context into a functional gRPC endpoint. If `--server` is omitted, `tunnel.EnsureServerURL` inspects the active Kubernetes context, verifies the `ax-server` service in the target namespace, and establishes background port-forwarding tunnels if necessary [cmd/ax/main.go:98-106](). Once a server URL is acquired, commands connect to the server over gRPC using insecure credentials [cmd/ax/main.go:37]().

### gRPC Client Initialization

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ_URL["ServerURL / KubeContext"]
        INSECURE_CONN["InsecureGRPCChannel"]
    end

    subgraph "CodeEntitySpace"
        ENSURE_URL["tunnel.EnsureServerURL()"]
        NET_DIAL["net.Dial / grpc.NewClient()"]
        INSECURE_CRED["insecure.NewCredentials()"]
        GRPC_STUB["v1alpha1.AXClient"]
    end

    REQ_URL --> ENSURE_URL
    ENSURE_URL --> NET_DIAL
    INSECURE_CRED --> NET_DIAL
    NET_DIAL --> GRPC_STUB
```
Sources: [cmd/ax/main.go:35-38](), [cmd/ax/main.go:98-106](), [internal/tunnel/tunnel.go:179-222]()

---

## Command Groups and Child Pages

The `ax` tool delegates execution to specialized command handlers based on the requested verb. These are structured into the following child pages:

### 1. Resource Commands
- **Covered Commands:** `apply`, `get`, `describe`, `delete`
- **Scope:** Multi-document YAML parsing, resource kind dispatching, state comparison, output formatting via `text/tabwriter` and YAML, and deletion workflows.
- **For details, see:** [Resource Commands: apply, get, describe, delete](#3.1)

### 2. Lifecycle & Debug Commands
- **Covered Commands:** `suspend`, `resume`, `ssh`
- **Scope:** Snapshot-based execution freezing and restoration, interactive terminal embedding, direct worker-IP dials, and guest process/filesystem service interaction.
- **For details, see:** [Lifecycle & Debug Commands: suspend, resume, ssh](#3.2)

### 3. Context & Tunnel Management
- **Covered Commands:** `ctx`, `tunnel list`, `tunnel stop`
- **Scope:** Kubernetes context detection, automatic port-forward tunnel orchestration, background process management, and local state persistence under `~/.ax/tunnels`.
- **For details, see:** [Context & Tunnel Management](#3.3)

### 4. CLI Tracing (--trace)
- **Covered Flag:** `--trace`
- **Scope:** OpenTelemetry environment configuration via `internal/telemetry/otelenv`, span emission for CLI RPCs, and correlation with server-side trace contexts.
- **For details, see:** [CLI Tracing (--trace)](#3.4)

Sources: [cmd/ax/main.go:97-135]()

---

# Page: Resource Commands: apply, get, describe, delete

# Resource Commands: apply, get, describe, delete

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/ax/apply_test.go](cmd/ax/apply_test.go)
- [cmd/ax/main.go](cmd/ax/main.go)
- [cmd/ax/main_test.go](cmd/ax/main_test.go)
- [cmd/ax/workspace.go](cmd/ax/workspace.go)

</details>



## Purpose and Scope

This page details the implementation and behavior of the core resource management commands in the `ax` CLI: `apply`, `get`, `describe`, and `delete`. These commands form the primary declarative and imperative interfaces for interacting with `ax-server` across the four custom resource kinds (`Task`, `Workspace`, `Gateway`, and `Model`) defined in `pkg/apis/v1alpha1` [cmd/ax/main.go:217-227](). 

The scope covers:
- Command-line parsing and global flag propagation (`--atespace`, `--server`, `--context`, `--namespace`) [cmd/ax/main.go:142-208]().
- Multi-document YAML manifest decoding and edge-case handling [cmd/ax/main_test.go:141-159]().
- Dispatch logic per resource kind and outcome determination (`created`, `unchanged`, `configured`) [cmd/ax/apply_test.go:57-124]().
- Output formatting via `text/tabwriter` and helper renderers (e.g., in `workspace.go`) [cmd/ax/workspace.go:25-57]().
- Deletion lifecycle execution and polling semantics.

Sources: `cmd/ax/main.go:142-227`, `cmd/ax/main_test.go:141-159`, `cmd/ax/apply_test.go:57-124`, `cmd/ax/workspace.go:25-57`

---

## Manifest Handling and Multi-Document YAML Decoding

The `apply` command ingests manifests supplied either via file paths (`-f <file>`) or standard input. Because Kubernetes-style configuration streams frequently pack multiple YAML documents into a single file separated by `---` delimiters, the CLI utilizes `gopkg.in/yaml.v3` to decode streams sequentially while handling empty documents or formatting edges robustly [cmd/ax/main.go:39-40](), [cmd/ax/main_test.go:141-159]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language / User Input Space"]
        NL["ax apply -f manifest.yaml"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space (cmd/ax)"]
        CLI["main() [cmd/ax/main.go:43-140]()"]
        RunApply["runApply() [cmd/ax/main.go:117-117]()"]
        YamlDecoder["yaml.NewDecoder() [cmd/ax/main.go:39-40]()"]
        DocInspect["applyDocument() [cmd/ax/apply_test.go:82-82]()"]
    end

    NL --> CLI
    CLI --> RunApply
    RunApply --> YamlDecoder
    YamlDecoder --> DocInspect

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
    style NL fill:none,stroke:#000,stroke-width:1px
    style CLI fill:none,stroke:#000,stroke-width:1px
    style RunApply fill:none,stroke:#000,stroke-width:1px
    style YamlDecoder fill:none,stroke:#000,stroke-width:1px
    style DocInspect fill:none,stroke:#000,stroke-width:1px
```
Sources: `cmd/ax/main.go:39-40`, `cmd/ax/main.go:43-140`, `cmd/ax/main_test.go:141-159`, `cmd/ax/apply_test.go:82-82`

### Decoding Flow and Edge Cases
1. **Decoder Initialization**: A `yaml.NewDecoder` reads the byte stream sequentially [cmd/ax/main.go:39-40]().
2. **Empty Document Protection**: As tested in `TestRunApplyEmptyDocuments`, the decoder handles empty files, comment-only documents, leading/trailing separators, and middle empty documents without failing prematurely [cmd/ax/main_test.go:141-159]().
3. **Kind and API Validation**: Each document node is inspected for required headers (`apiVersion` and `kind`), returning explicit errors if keys are missing or document syntax is malformed [cmd/ax/main_test.go:150-159]().

Sources: `cmd/ax/main.go:39-40`, `cmd/ax/main_test.go:141-159`

---

## Apply Dispatch and Reconciliation Outcomes

Once a manifest document is decoded into a YAML node, `applyDocument` routes the object based on its `kind` field (`Task`, `Workspace`, `Gateway`, or `Model`) to the appropriate gRPC remote procedure call on the `v1alpha1.AXClient` interface [cmd/ax/apply_test.go:57-92]().

```mermaid
graph TD
    subgraph ResourceDispatchSpace ["Natural Language / Resource Dispatch"]
        YAMLDoc["YAML Document Node"]
        ApplyDoc["applyDocument() [cmd/ax/apply_test.go:82-82]()"]
    end
    
    subgraph GRPCCLientSpace ["Code Entity Space (gRPC Clients)"]
        CheckKind{Kind?}
        CreateTask["CreateTask() [cmd/ax/apply_test.go:36-41]()"]
        GetUpdateWorkspace["GetWorkspace() / CreateWorkspace() [cmd/ax/apply_test.go:43-55]()"]
        GatewayRPC["Gateway Create/Update RPCs"]
        ModelRPC["Model Create/Update RPCs"]
    end

    YAMLDoc --> ApplyDoc
    ApplyDoc --> CheckKind
    CheckKind -->|Task| CreateTask
    CheckKind -->|Workspace| GetUpdateWorkspace
    CheckKind -->|Gateway| GatewayRPC
    CheckKind -->|Model| ModelRPC

    style ResourceDispatchSpace fill:none,stroke:#000,stroke-width:2px
    style GRPCCLientSpace fill:none,stroke:#000,stroke-width:2px
    style YAMLDoc fill:none,stroke:#000,stroke-width:1px
    style ApplyDoc fill:none,stroke:#000,stroke-width:1px
    style CheckKind fill:none,stroke:#000,stroke-width:1px
    style CreateTask fill:none,stroke:#000,stroke-width:1px
    style GetUpdateWorkspace fill:none,stroke:#000,stroke-width:1px
    style GatewayRPC fill:none,stroke:#000,stroke-width:1px
    style ModelRPC fill:none,stroke:#000,stroke-width:1px
```
Sources: `cmd/ax/apply_test.go:29-55`, `cmd/ax/apply_test.go:82-82`

### Outcomes
- **`created`**: Emitted when the resource does not exist on the server and is successfully instantiated [cmd/ax/apply_test.go:89-91]().
- **`unchanged`**: Emitted when an existing resource matches the desired specification.
- **`configured`**: Emitted when an existing mutable resource is successfully updated with new specifications.
- **Error Cases**: Attempting to apply conflicting immutable fields (e.g., modifying an existing task's core constraints) returns structured gRPC status errors such as `codes.FailedPrecondition` [cmd/ax/apply_test.go:111-113]().

Sources: `cmd/ax/main.go:112-117`, `cmd/ax/apply_test.go:29-124`

---

## Read Paths: get and describe

The `get` and `describe` commands handle retrieval and visualization of resources across atespaces [cmd/ax/main.go:118-121]().

### Output Formatting
- **Tabular Format (`get`)**: Utilizes Go's `text/tabwriter` package [cmd/ax/main.go:28-30]() to align columns cleanly across terminal widths when listing resources (e.g., `ax get tasks`, `ax get workspaces`, `ax get gateways`, `ax get models`) [cmd/ax/main.go:218-227](). Helper functions such as `printWorkspaceRow` format individual entity lines [cmd/ax/workspace.go:25-32]().
- **YAML Format (`describe` / individual `get`)**: Fetches the full proto message from `ax-server` and serializes it back into formatted YAML using `gopkg.in/yaml.v3` [cmd/ax/main.go:39-40]() for deep inspection of status conditions, metadata, and spec parameters [cmd/ax/main.go:226-227](). Detailed inspection helpers like `describeWorkspace` format structural details and condition tables using `tabwriter` [cmd/ax/workspace.go:34-57]().

### Atespace Scoping and Aliases
Both commands accept resource type aliases (singular and plural forms such as `task`/`tasks`, `workspace`/`workspaces`, `gateway`/`gateways`, `model`/`models`) and respect the global `--atespace` flag [cmd/ax/main.go:142-208]() (defaulting to `"default"` [cmd/ax/main.go:163-163]()).

Sources: `cmd/ax/main.go:28-40`, `cmd/ax/main.go:142-208`, `cmd/ax/main.go:218-227`, `cmd/ax/workspace.go:25-57`

---

## Deletion, Timeouts, and Polling

The `delete` command initiates the removal of resources (`Task`, `Workspace`, `Gateway`, `Model`) [cmd/ax/main.go:126-127](), [cmd/ax/main.go:217-227](). For stateful workloads like `Task`, deletion follows server-side orchestration, while stateless resources are purged accordingly.

### Polling and Timeouts
When a deletion request completes or initiates background termination, the client coordinates waiting behavior:
1. Periodically issues `Get` requests at fixed intervals.
2. Inspects error responses for gRPC `NotFound` status codes (`codes.NotFound`).
3. Exits successfully once the resource is fully removed or reports timeout failures if finalizers or server locks prevent cleanup.

Sources: `cmd/ax/main.go:126-127`, `cmd/ax/main.go:217-227`

---

## Test Coverage

Resource command behavior is validated by rigorous test suites:
- **`apply_test.go`**: Tests `applyDocument` against mock AX clients (`mockAXClient`), validating creation flows and immutable violation preconditions [cmd/ax/apply_test.go:29-124]().
- **`main_test.go`**: Integration-style tests (`TestApplyAtespace`, `TestRunApplyEmptyDocuments`) running against an in-memory `ax-server` backend to verify end-to-end output correctness and alias resolution [cmd/ax/main_test.go:41-159]().

Sources: `cmd/ax/apply_test.go:29-124`, `cmd/ax/main_test.go:41-159`

---

# Page: Lifecycle & Debug Commands: suspend, resume, ssh

# Lifecycle & Debug Commands: suspend, resume, ssh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/ax/main.go](cmd/ax/main.go)
- [cmd/ax/main_test.go](cmd/ax/main_test.go)
- [cmd/ax/ssh_interrupt_test.go](cmd/ax/ssh_interrupt_test.go)
- [internal/guest/client.go](internal/guest/client.go)
- [internal/guest/client_test.go](internal/guest/client_test.go)

</details>



## Purpose and Scope

This page covers the technical implementation and operational flow of the lifecycle and debugging commands provided by the `ax` CLI: checkpoint-based task suspension and resumption (`suspend`, `resume`), and interactive shell access (`ssh`). These commands interact directly with the `ax-server` gRPC API, Agent Substrate actors, and guest services to checkpoint execution states and establish secure interactive debugging sessions [cmd/ax/main.go:119-126](), [docs/sandbox.md:35-41]().

---

## 1. Checkpoint-Based Suspend and Resume (`suspend` & `resume`)

The `suspend` and `resume` commands manage the persistent execution state of tasks through a checkpointing mechanism backed by Agent Substrate integration [cmd/ax/main.go:119-122](), [cmd/ax/main.go:223-224]().

- **`suspend task <name>`**: Dispatches `runSuspend` in the CLI [cmd/ax/main.go:122](), which invokes the `SuspendTask` RPC on `ax-server`. This signals the control plane and Agent Substrate to pause the target actor, flush volatile runtime states, and capture snapshots of workspace volumes.
- **`resume task <name>`**: Dispatches `runResume` in the CLI [cmd/ax/main.go:124](), which invokes the `ResumeTask` RPC on `ax-server`. This triggers the control plane to restore the actor from its latest snapshot, re-attach volumes, and transition the task back to the `Running` phase.

```mermaid
graph TD
    subgraph "CLI Space"
        CLI["cmd/ax/main.go:main"]
        SuspendFn["cmd/ax/main.go:runSuspend"]
        ResumeFn["cmd/ax/main.go:runResume"]
    end
    subgraph "Server Space"
        Server["internal/server/server.go:Server"]
        Substrate["internal/substrate:Client"]
    end
    CLI -->|"Dispatches"| SuspendFn
    CLI -->|"Dispatches"| ResumeFn
    SuspendFn -->|"SuspendTask RPC"| Server
    ResumeFn -->|"ResumeTask RPC"| Server
    Server -->|"Suspend/Resume Actor"| Substrate
```
*Figure 1: Control flow bridging `ax suspend` and `ax resume` CLI commands to `ax-server` and Agent Substrate.*

Sources: `[cmd/ax/main.go:98-135]()`, `[cmd/ax/main.go:223-224]()`

---

## 2. Interactive Debugging and Shell Access (`ssh`)

The `ssh` command enables operators to open an interactive shell or execute commands inside a running task sandbox container [cmd/ax/main.go:128-129](), [cmd/ax/main.go:221-222](). It relies on specific security prerequisites, direct network routing or mTLS router fallbacks, signal/interrupt escalation, and guest-side gRPC daemons.

### 2.1 Prerequisites and Routing Strategy

1. **`spec.debug` Requirement**: Task specifications must explicitly enable debugging (`spec.debug = true`) for gRPC guest services to be activated inside the task sandbox [docs/sandbox.md:35-37](), [README.md:42](). Without this configuration, the guest daemon restricts process and filesystem access.
2. **Connection Strategy (`internal/guest`)**:
   - **Direct Worker-IP Dial**: When the CLI can directly resolve and reach the worker IP allocated to the task, it dials the guest service port using `guest.Dial` or `guest.DialTarget` [internal/guest/client.go:43-51]().
   - **`atenet-router` mTLS Fallback**: If direct routing is unavailable, the CLI connects through an `atenet-router` tunnel using `guest.DialTargetTLS` with the `ate-target-actor` metadata header set to `<atespace>/<task>` [internal/guest/client.go:49-76]().

### 2.2 Guest Process and Filesystem Services

Once connected via `internal/guest.Client`, the `ax ssh` client interacts with the guest process (`ProcessServiceClient`) and filesystem (`FileSystemServiceClient`) gRPC services defined in the agent-substrate environment proto bindings (`ateenvv1alpha`) [internal/guest/client.go:34-40]().

The `Client.Exec` method manages remote command execution inside the task container [internal/guest/client.go:115-185]() through several key stages:
- Starts a process via `StartProcess` [internal/guest/client.go:120-126]()
- Forwards standard input asynchronously via `forwardStdin` [internal/guest/client.go:135-136]()
- Forwards supported signals (`SIGHUP`, `SIGINT`, `SIGQUIT`, `SIGTERM`) via `forwardSignals` [internal/guest/client.go:138-140]()
- Streams output chunks and captures exit codes via `StreamProcessOutput` [internal/guest/client.go:142-168]()

### 2.3 Interrupt Escalation

During interactive sessions, user interrupts (`SIGINT`) are intercepted and managed by `escalateInterrupts` to handle graceful command termination vs local session exit [cmd/ax/ssh_interrupt_test.go:23-51](). A first interrupt is forwarded to the remote process via signal channels, while a rapid second interrupt within the configured escalation window forces local session termination.

```mermaid
graph TD
    subgraph "CLI Space"
        SSH["cmd/ax/main.go:runSSH"]
        Interrupt["cmd/ax:escalateInterrupts"]
        GuestClient["internal/guest:Client.Exec"]
    end
    subgraph "Routing Layer"
        Router["atenet-router / Worker IP"]
        TLS["crypto/tls:Config"]
    end
    subgraph "Guest Space"
        ProcSvc["ateenvv1alpha:ProcessServiceClient"]
        FsSvc["ateenvv1alpha:FileSystemServiceClient"]
    end
    SSH -->|"User Input & Signals"| Interrupt
    Interrupt -->|"Forward Sigs"| GuestClient
    GuestClient -->|"internal/guest.DialTargetTLS"| Router
    Router -->|"mTLS / ate-target-actor Header"| TLS
    TLS -->|"gRPC Request"| ProcSvc
    ProcSvc -->|"StartProcess/StreamProcessOutput"| SandboxContainer["ax-task-runner Container"]
    GuestClient -->|"File Operations"| FsSvc
```
*Figure 2: Connection routing, guest service interaction (`ProcessServiceClient`, `FileSystemServiceClient`), and interrupt escalation for `ax ssh`.*

Sources: `[internal/guest/client.go:34-204]()`, `[cmd/ax/ssh_interrupt_test.go:23-66]()`, `[docs/sandbox.md:35-41]()`, `[README.md:42]()`

---

# Page: Context & Tunnel Management

# Context & Tunnel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tunnel/router_tls.go](internal/tunnel/router_tls.go)
- [internal/tunnel/router_tls_test.go](internal/tunnel/router_tls_test.go)
- [internal/tunnel/tunnel.go](internal/tunnel/tunnel.go)

</details>



### Purpose and Scope
This page details how the `ax` CLI resolves the control plane endpoint, detects Kubernetes contexts, manages background port-forward tunnels persisted in `~/.ax/tunnels`, handles secure router TLS dialing for in-cluster communication, and implements the `ax ctx` and `ax tunnel list/stop` commands. The implementation resides primarily in `internal/tunnel/tunnel.go`, `internal/tunnel/router_tls.go`, and `cmd/ax/main.go`.

Sources: [cmd/ax/main.go:32-33](), [internal/tunnel/tunnel.go:1-243](), [internal/tunnel/router_tls.go:1-106]()

---

### 1. Control Plane Endpoint Resolution & `EnsureServerURL`

When the `ax` CLI executes commands requiring communication with the control plane, it must determine the target gRPC/HTTP server endpoint. This is coordinated by `tunnel.EnsureServerURL`, which evaluates explicit user flags, environment variables, and active Kubernetes context bindings [cmd/ax/main.go:98-106](), [internal/tunnel/tunnel.go:183-189]().

The precedence order for endpoint resolution implemented in `EnsureServerURL` is:
1. Explicit `ServerURL` passed via `tunnel.Options` [internal/tunnel/tunnel.go:46](), [internal/tunnel/tunnel.go:184-186]().
2. The `AX_SERVER` environment variable [internal/tunnel/tunnel.go:187-189]().
3. Active background tunnel or automatic port-forward session bound to the target Kubernetes context retrieved via `CurrentContext` [internal/tunnel/tunnel.go:191-243]().
4. Fallback default `http://localhost:8080` if no Kubernetes context is available [internal/tunnel/tunnel.go:193-195]().

Title: Control Plane Endpoint Resolution Data Flow
```mermaid
graph TD
    CLIEntryPoint["main"] --> IsCommandLocal{"IsCommandLocal"}
    IsCommandLocal -->| "ctx/tunnel/version" | RunContext["runContext/runTunnel"]
    IsCommandLocal -->| "ResourceCmd" | EnsureServerURL["tunnel.EnsureServerURL"]

    EnsureServerURL --> CheckOpts{"opts.ServerURL != ''"}
    CheckOpts -->| "Yes" | ReturnOpts["ReturnServerURL"]
    CheckOpts -->| "No" | CheckEnv{"os.Getenv(AX_SERVER)"}
    CheckEnv -->| "Set" | ReturnEnv["ReturnEnvValue"]
    CheckEnv -->| "Unset" | CurrentContext["CurrentContext(opts.Context)"]
    CurrentContext --> GetTunnel{"GetTunnel(ctxName)"}
    GetTunnel -->| "Healthy" | ReturnTunnel["ReturnLocalhostPortURL"]
    GetTunnel -->| "Missing/Stale" | SpawnForward["SpawnBackgroundPortForward"]
    SpawnForward --> SaveTunnel["SaveTunnel & ReturnURL"]

    style CLIEntryPoint fill:#fff,stroke:#000,stroke-width:1px
    style EnsureServerURL fill:#fff,stroke:#000,stroke-width:1px
    style CurrentContext fill:#fff,stroke:#000,stroke-width:1px
    style GetTunnel fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Control plane endpoint resolution data flow bridging CLI entrypoint to `internal/tunnel` code entities.*

Sources: [cmd/ax/main.go:64-106](), [internal/tunnel/tunnel.go:183-243]()

---

### 2. Kubernetes Context Detection & `ax ctx`

The `ax ctx` (or `ax context`) command inspects the current Kubernetes environment and active context binding. It is dispatched directly from the CLI argument parser without requiring an active AX control plane connection [cmd/ax/main.go:72-77]().

The `runContext` function accepts the optional `--context` flag (`kubeContext`) [cmd/ax/main.go:55](), [cmd/ax/main.go:73]() to evaluate the target cluster from local kubeconfig files, verifying connectivity and displaying the active cluster context alongside the resolved AX connection parameters.

Title: Context Inspection Architecture
```mermaid
graph LR
    Main["main"] -->| "cmd == ctx" | RunContext["runContext(kubeContext)"]
    RunContext --> CurrentContext["CurrentContext(kubeContext)"]
    CurrentContext --> KubeconfigParser["KubeconfigParser"]
    KubeconfigParser --> TunnelInfoLookup["GetTunnel(ctxName)"]
    TunnelInfoLookup --> Display["DisplayActiveContextAndConnection"]

    style RunContext fill:#fff,stroke:#000,stroke-width:1px
    style CurrentContext fill:#fff,stroke:#000,stroke-width:1px
    style Display fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Context inspection workflow linking `main.go` to `internal/tunnel` context resolution functions.*

Sources: [cmd/ax/main.go:72-77](), [internal/tunnel/tunnel.go:191-195]()

---

### 3. Background Port-Forward Tunnels & Persistence (`~/.ax/tunnels`)

When interacting with a remote Kubernetes cluster where `ax-server` does not have a public Ingress or LoadBalancer service, `ax` automatically establishes a background port-forwarding tunnel [internal/tunnel/tunnel.go:183-243](). 

- **Persistence**: Active tunnel metadata, local bind ports, PIDs, and associated Kubernetes contexts are serialized into JSON and persisted in `~/.ax/tunnels` via `SaveTunnel` [internal/tunnel/tunnel.go:100-111]().
- **Sanitization**: Context names are sanitized using `SanitizeContext` to produce safe filenames for state records [internal/tunnel/tunnel.go:54-68](), [internal/tunnel/tunnel.go:88]().
- **Lifecycle**: Tunnels run as background processes managed by the CLI. If an existing valid tunnel for the target context is recorded and verified healthy via `IsTunnelHealthy`, the CLI reuses the existing local port mapping rather than spawning redundant port-forward subprocesses [internal/tunnel/tunnel.go:212-219]().

| Function / Type | Signature / Field | Role |
| :--- | :--- | :--- |
| `TunnelInfo` | Struct [internal/tunnel/tunnel.go:36-43]() | Stores metadata: `Context`, `Namespace`, `Service`, `Port`, `PID`, `CreatedAt`. |
| `SanitizeContext` | `func(name string) string` [internal/tunnel/tunnel.go:54]() | Strips unsafe characters from Kubernetes context names for filesystem storage. |
| `TunnelDir` | `func() (string, error)` [internal/tunnel/tunnel.go:70]() | Resolves `~/.ax/tunnels` (or `$AX_HOME/tunnels`) and ensures directory creation. |
| `GetTunnel` | `func(ctxName string) (*TunnelInfo, error)` [internal/tunnel/tunnel.go:83]() | Loads and unmarshals saved tunnel metadata for a given context. |
| `SaveTunnel` | `func(info *TunnelInfo) error` [internal/tunnel/tunnel.go:100]() | Serializes `TunnelInfo` to disk as JSON. |
| `IsTunnelHealthy` | `func(port int) bool` [internal/tunnel/tunnel.go:166]() | Probes `http://127.0.0.1:<port>/healthz` to verify liveness. |

Sources: [internal/tunnel/tunnel.go:36-128](), [internal/tunnel/tunnel.go:166-219]()

---

### 4. Router TLS Dialing & `atenet-router` mTLS

For communicating with Agent Substrate's in-cluster `atenet-router` service (`atenet-router.ate-system.svc`), the CLI supports building secure mTLS configurations via `RouterTLSConfig` [internal/tunnel/router_tls.go:41](), [internal/tunnel/router_tls.go:60]().

- **Trust Bundle**: Fetches the router's serving CA from live `ClusterTrustBundle` resources matching `podcert.ate.dev/canarying=live` [internal/tunnel/router_tls.go:38](), [internal/tunnel/router_tls.go:188]().
- **Client Certificates**: Requests short-lived client certificates from the `podidentity` signer for the specified namespace and service account [internal/tunnel/router_tls.go:39](), [internal/tunnel/router_tls.go:75]().
- **Caching**: TLS configurations, trust bundles, and client keypairs are cached locally in files named `<context>-<namespace>-<serviceaccount>-router-tls.json` inside `TunnelDir()` and validated against expiration margins before reuse [internal/tunnel/router_tls.go:88](), [internal/tunnel/router_tls.go:108](), [internal/tunnel/router_tls.go:130]().

Sources: [internal/tunnel/router_tls.go:37-178]()

---

### 5. Tunnel Management Commands (`ax tunnel list` & `ax tunnel stop`)

Tunnel management subcommands are delegated via `runTunnel` when the `tunnel` argument is passed [cmd/ax/main.go:78-83](). 

Supported operations include:
- `ax tunnel list`: Inspects `~/.ax/tunnels` via `ListTunnels` [internal/tunnel/tunnel.go:138-164]() and displays active background port-forward sessions, their local ports, target namespaces, and associated Kubernetes contexts.
- `ax tunnel stop`: Terminates running background tunnel processes using `StopTunnel` [internal/tunnel/tunnel.go:113-128]() (sending `SIGTERM` to the process group/PID) and cleans up state records in `~/.ax/tunnels`.

Sources: [cmd/ax/main.go:78-83](), [internal/tunnel/tunnel.go:113-164]()

---

# Page: CLI Tracing (--trace)

# CLI Tracing (--trace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ax/trace.go](cmd/ax/trace.go)
- [cmd/ax/trace_test.go](cmd/ax/trace_test.go)
- [internal/telemetry/otelenv/otelenv.go](internal/telemetry/otelenv/otelenv.go)
- [internal/telemetry/otelenv/otelenv_test.go](internal/telemetry/otelenv/otelenv_test.go)

</details>



## Purpose and Scope
This page details the implementation of client-side telemetry and tracing in the `ax` CLI, governed by the `--trace` global flag. Tracing relies on OpenTelemetry (OTel) primitives to establish a root span for CLI execution, propagate W3C trace contexts across gRPC boundaries using `go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc` [cmd/ax/trace.go:27](), and optionally export spans via OTLP. Configuration is unified via `internal/telemetry/otelenv` [internal/telemetry/otelenv/otelenv.go:15-19](), allowing the CLI and `ax-server` to share environment parsing rules and resource attributes.

Sources: [cmd/ax/trace.go:1-37](), [internal/telemetry/otelenv/otelenv.go:15-19]()

---

## 1. Trace Initialization and Lifecycle

When a command is invoked with `--trace`, `startCommandTrace` initializes an OpenTelemetry error handler, resolves span exporters from the environment, and instantiates a root `commandTrace` object [cmd/ax/trace.go:80-92]().

```mermaid
graph TD
  A["CLI Command Entry"] -->|"--trace flag set"| B["startCommandTrace()"]
  B --> C["otel.SetErrorHandler()"]
  B --> D["envSpanExporter()"]
  B --> E["newCommandTrace()"]
  E --> F["sdktrace.NewTracerProvider()"]
  F --> G["Tracer.Start() 'ax <cmd>'"]
  G --> H["Print Trace ID to stderr"]
  
  subclassDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: CLI Trace Initialization Flow*

Sources: [cmd/ax/trace.go:80-109]()

The core lifecycle structures are managed by `commandTrace` and `endedSpans` [cmd/ax/trace.go:56-69, 163-190]():

| Struct / Variable | File Location | Role |
| :--- | :--- | :--- |
| `commandTrace` | [cmd/ax/trace.go:56-69]() | Holds the tracer provider (`tp`), root `span`, exporter configurations, and buffered `endedSpans`. |
| `activeTrace` | [cmd/ax/trace.go:74]() | Global reference to the running command's trace. Nil if `--trace` is omitted. |
| `endedSpans` | [cmd/ax/trace.go:163-190]() | A custom `SpanProcessor` that buffers sampled spans in memory until command completion when an OTLP exporter is active. |

Sources: [cmd/ax/trace.go:56-74](), [cmd/ax/trace.go:163-190]()

---

## 2. Environment Configuration and Exporters (`otelenv`)

The `internal/telemetry/otelenv` package processes standard OpenTelemetry environment variables (`OTEL_TRACES_EXPORTER`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`) to configure exporters and resource descriptors consistently between the CLI and server-side components [internal/telemetry/otelenv/otelenv.go:15-41]().

### Exporter Resolution
`otelenv.ResolveExporters` parses comma-separated lists of exporters, validates them against known options (such as `otlp`, `console`, `prometheus`), and handles fallback behavior when configuration strings contain errors or conflicting settings (e.g., mixing `none` with concrete exporters) [internal/telemetry/otelenv/otelenv.go:58-97]().

In `cmd/ax/trace.go`, `envSpanExporter` utilizes these rules to configure an OTLP gRPC exporter with retry disabled [cmd/ax/trace.go:125-157](). Retries are intentionally disabled in the CLI context because connection timeouts would otherwise delay process exit and hide underlying network failures behind exporter shutdown blocks [cmd/ax/trace.go:133-136, 150-151]().

Sources: [cmd/ax/trace.go:125-157](), [internal/telemetry/otelenv/otelenv.go:58-97]()

```mermaid
graph TD
  A["envSpanExporter()"] --> B["os.Getenv('OTEL_TRACES_EXPORTER')"]
  B --> C["otelenv.ResolveExporters()"]
  C -->|Valid OTLP Selected| D["Check OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"]
  D --> E["otlptracegrpc.New()"]
  E -->|Returns Exporter & Endpoint| F["newCommandTrace()"]
  
  subclassDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Exporter Resolution and Initialization*

Sources: [cmd/ax/trace.go:125-157](), [internal/telemetry/otelenv/otelenv.go:58-97]()

---

## 3. Resource Attribution

The CLI describes itself as a resource using `commandResource()`, which wraps `otelenv.Resource()` with the service name `"ax"` [cmd/ax/trace.go:114-123](). 

`otelenv.Resource` injects standard OpenTelemetry semantic conventions (`semconv.SchemaURL`, `semconv.ServiceName`), applies custom attributes, and respects overrides from `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES` environment variables [internal/telemetry/otelenv/otelenv.go:99-120]().

Sources: [cmd/ax/trace.go:114-123](), [internal/telemetry/otelenv/otelenv.go:99-120]()

---

## 4. gRPC Span Emission and Distributed Trace Correlation

When `--trace` is active, every RPC made by the CLI is wrapped by OpenTelemetry gRPC client interceptors (`otelgrpc`) [cmd/ax/trace.go:27](). 

```mermaid
sequenceDiagram
  participant CLI as "ax CLI (cmd/ax)"
  participant Interceptor as "otelgrpc.UnaryClientInterceptor"
  participant Server as "ax-server (internal/server)"
  
  CLI->>Interceptor: "RPC Request (e.g. ListTasks)"
  Note over Interceptor,Server: Injects W3C 'traceparent' header
  Interceptor->>Server: "gRPC Transport with traceparent metadata"
  Server->>Server: "Extract context, sample ParentBased"
  Server-->>CLI: "gRPC Response"
```
*Diagram 3: Distributed Trace Context Propagation*

Sources: [cmd/ax/trace.go:27](), [cmd/ax/trace_test.go:187-210]()

1. **Context Injection**: The client span injects W3C trace headers (`traceparent`) into outgoing gRPC metadata [cmd/ax/trace_test.go:173-185]().
2. **Server-Side Correlation**: `ax-server` receives the `traceparent` header, allowing server-side reconciliation loops and Agent Substrate calls to join the same trace ID generated by the CLI client [cmd/ax/trace.go:52-55]().
3. **Sampling**: The CLI root span forces sampling via `sdktrace.AlwaysSample()` [cmd/ax/trace.go:99](), while downstream components configured with `ParentBased` sampling honor the decision.

Sources: [cmd/ax/trace.go:52-55, 99](), [cmd/ax/trace_test.go:173-210]()

---

## 5. Testing and Validation

Tracing behavior is validated in `cmd/ax/trace_test.go` and `internal/telemetry/otelenv/otelenv_test.go`. 

Key test suites verify:
- **Trace Flag Execution**: `TestTraceFlagSamplesCommandAndPrintsTraceID` launches a mock trace capture gRPC server, asserts that the correct `traceparent` header (with flags set to `01` for sampled) is received, and validates the printed Trace ID on stderr [cmd/ax/trace_test.go:187-211]().
- **Environment Exporter Parsers**: `TestResolveExporters` checks correct handling of valid, empty, malformed, and contradictory OTel environment settings [internal/telemetry/otelenv/otelenv_test.go:27-54]().
- **Resource Environment Overrides**: `TestResourceEnvironmentOverrides` verifies that `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES` correctly take precedence [internal/telemetry/otelenv/otelenv_test.go:91-107]().

Sources: [cmd/ax/trace_test.go:187-211](), [internal/telemetry/otelenv/otelenv_test.go:27-107]()

---

# Page: Control Plane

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

# Page: API Server (internal/server)

# API Server (internal/server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/apivalidation/common_test.go](internal/apivalidation/common_test.go)
- [internal/apivalidation/workspace.go](internal/apivalidation/workspace.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/server/status_test.go](internal/server/status_test.go)
- [internal/server/workspace.go](internal/server/workspace.go)
- [internal/server/workspace_test.go](internal/server/workspace_test.go)

</details>



## Purpose and Scope

This page provides a technical deep dive into `internal/server/server.go` and `cmd/ax-server/main.go`, which together implement the control plane API server (`ax-server`) for AX [internal/server/server.go:44-79](), [cmd/ax-server/main.go:38-142](). It covers the `Server` struct definition, server initialization via `NewServer` and `Options` configuration, gRPC and HTTP health-check multiplexing via `Handler()` [internal/server/server.go:86-100](), per-resource RPC handlers with distributed locking and validation [internal/server/server.go:106-208](), metadata defaulting (`defaultMetadata`), task and workspace immutability, actor status overlay (`status_test.go`), and the `server_test.go` integration suite [internal/server/server_test.go:42-194]().

---

## 1. The `Server` Struct, Options, and Initialization

The core component of request handling, concurrency control, and gRPC routing in the AX control plane is the `Server` struct. It embeds `v1alpha1.UnimplementedAXServer` to satisfy the generated gRPC service interface, wrapping a backend `store.Store`, a distributed/in-memory `lock.Locker`, a task reconciler (`*controller.TaskReconciler`), a Substrate client (`*substrate.Client`), and a standard `grpc.Server` instance [internal/server/server.go:39-56]().

```go
type Options struct {
	// Locker serializes changes to a resource. It must be shared by all
	// ax-server replicas; it defaults to an in-process lock.MemoryLocker.
	Locker lock.Locker
}

type Server struct {
	v1alpha1.UnimplementedAXServer
	store      store.Store
	locker     lock.Locker
	reconciler *controller.TaskReconciler
	substrate  *substrate.Client
	grpcServer *grpc.Server
}
```

The `NewServer` constructor accepts a `store.Store`, a non-nil `TaskReconciler`, and optional `Options` [internal/server/server.go:58-62](). It panics if the reconciler or its substrate client is nil [internal/server/server.go:60-62](). If no locker is provided in `Options`, it defaults to `lock.NewMemoryLocker()` [internal/server/server.go:67-70](). It initializes a new gRPC server using `grpc.NewServer()`, registers the `v1alpha1.AXServer` implementation, and returns the initialized `Server` pointer [internal/server/server.go:72-83](). The underlying gRPC server instance can be accessed directly via `GRPCServer()` [internal/server/server.go:85-88]().

### Code Entity Mapping: Server Initialization & Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ServerConstructor"] --> B["NewServerOptions"]
        B --> C["DefaultMemoryLocker"]
        B --> D["GRPCServerInstance"]
    end

    subgraph "CodeEntitySpace"
        E["server.NewServer"] --> F["server.Options"]
        F --> G["lock.NewMemoryLocker"]
        E --> H["server.Server"]
        H --> I["server.GRPCServer"]
        H --> J["v1alpha1.RegisterAXServer"]
    end

    A --> E
    B --> F
    C --> G
    D --> I
```
Sources: [internal/server/server.go:39-83]()

### Sources
- [internal/server/server.go:39-83]()

---

## 2. gRPC and HTTP Multiplexing (`Handler()`) & Binary Wiring

To support running both gRPC (HTTP/2 over unencrypted or TLS connections) and standard HTTP health probes on a single network listener, `Server.Handler()` returns an `http.Handler` that multiplexes incoming traffic [internal/server/server.go:90-104]().

- **gRPC Traffic:** If the request protocol major version is `2` and the `Content-Type` header starts with `application/grpc`, the request is delegated directly to `s.grpcServer.ServeHTTP(w, r)` [internal/server/server.go:93-96]().
- **Health Checks:** If the request URL path is `/healthz`, the server responds with HTTP status `200 OK` and the body `ok\n` [internal/server/server.go:97-101]().
- **Fallback:** Any other HTTP request results in an `http.NotFound` (`404`) response [internal/server/server.go:102-103]().

In `cmd/ax-server`, the binary parses flags and environment variables (`ADDR`, `AX_STORE`, `AX_DEFAULT_TASK_IMAGE`), opens a PostgreSQL connection via `postgres.Open`, initializes the Substrate client, sets up the task reconciler, configures an unencrypted HTTP/1 and HTTP/2 (`h2c`) server, and handles graceful shutdown via OS interrupt signals [cmd/ax-server/main.go:38-142]().

### Code Entity Mapping: Request Multiplexing & HTTP/2 h2c

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Req["IncomingHTTPOrGRPCRequest"] --> Multiplex["Handler() Multiplexer"]
        Multiplex --> IsGRPC{"HTTP2 & application/grpc?"}
        Multiplex --> IsHealth{"Path == /healthz?"}
    end

    subgraph "CodeEntitySpace"
        IsGRPC -- "Yes" --> SrvHTTP["server.Server.grpcServer.ServeHTTP"]
        IsHealth -- "Yes" --> Healthz["w.WriteHeader(http.StatusOK)"]
        IsGRPC -- "No" --> NotFound["http.NotFound(w, r)"]
    end
```
Sources: [internal/server/server.go:90-104](), [internal/server/server_test.go:42-64]()

### Sources
- [internal/server/server.go:90-104]()
- [internal/server/server_test.go:42-64]()
- [cmd/ax-server/main.go:38-142]()

---

## 3. Per-Resource RPC Handlers, Validation & Metadata Defaulting

The API server implements CRUD and lifecycle operations for resources (`Task`, `Workspace`, `Gateway`, `Model`). Across resource handlers, validation helpers (`apivalidation.ValidateTask`, `apivalidation.ValidateWorkspace`, etc.) and metadata defaulting are enforced.

### Metadata Defaulting and Atespace Resolution
When resources are created or updated, the server enforces that missing metadata fields are defaulted. Specifically, if `metadata.atespace` is empty, it defaults to `"default"` [internal/server/server.go:114-117](), [internal/server/server.go:159-163](). Creation timestamps (`create_time`) are populated if unset.

### Task and Workspace Immutability
- **Tasks:** When a `CreateTask` RPC is invoked, the server validates the task [internal/server/server.go:153-155](), acquires an exclusive distributed lock using `s.locker.Lock(ctx, "task", atespace, taskName)` [internal/server/server.go:167-171](), and checks if the task already exists. If it exists in a non-`Pending` phase or with a differing spec, it returns a `FailedPrecondition` error because tasks are strictly immutable [internal/server/server.go:173-177]().
- **Workspaces:** Similarly, `CreateWorkspace` locks the workspace resource [internal/server/workspace.go:92-96]() and checks spec equality. If a workspace exists with a differing spec, it rejects the update with `FailedPrecondition` [internal/server/workspace.go:103-107]().

| RPC Method | Request Type | Response Type | Behavior & Implementation Notes |
| :--- | :--- | :--- | :--- |
| `GetTask` | `GetTaskRequest` | `Task` | Resolves atespace (defaults to `"default"` if empty), retrieves task from store, maps `store.ErrNotFound` to gRPC `codes.NotFound` [internal/server/server.go:110-126](). |
| `ListTasks` | `ListTasksRequest` | `ListTasksResponse` | Queries tasks with pagination limits (default limit `50`) and offsets [internal/server/server.go:128-146](). |
| `CreateTask` | `CreateTaskRequest` | `Task` | Acquires resource lock, validates task spec, checks immutability, saves to store, and triggers substrate reconciliation [internal/server/server.go:148-208](). |
| `GetWorkspace` | `GetWorkspaceRequest` | `Workspace` | Retrieves workspace by name and atespace from store [internal/server/workspace.go:29-45](). |
| `CreateWorkspace` | `CreateWorkspaceRequest` | `Workspace` | Validates workspace, enforces immutability, defaults metadata, and saves to store [internal/server/workspace.go:72-114](). |

### Sources
- [internal/server/server.go:106-208]()
- [internal/server/workspace.go:29-137]()
- [internal/apivalidation/common_test.go:25-105]()
- [internal/apivalidation/workspace.go:25-39]()

---

## 4. Actor Status Overlay and Status Tests

A key architectural split in `internal/server` is separating durable stored state from runtime status owned by Agent Substrate actors (such as `worker_ip`, live actor phases, and certain runtime conditions). 

- **Stored Status (`storedStatus`):** The store only persists base fields and non-substrate status fields (like `WorkspaceReady`), preventing stale actor IP addresses or transient actor states from overwriting persistent records [internal/server/status_test.go:28-54]().
- **Test Enforcement (`TestTasksGoThroughHelpers`):** Unit tests in `internal/server/status_test.go` parse the AST of the `internal/server` package to ensure that no code outside designated task helper functions (`getTask`, `listTasks`, `saveTask`, `updateTask`, `deleteTask`) accesses task methods on `s.store` directly, protecting the status split invariant [internal/server/status_test.go:56-94]().

### Sources
- [internal/server/status_test.go:28-94]()

---

## 5. Integration Testing (`server_test.go`)

The server integration test suite in `internal/server/server_test.go` exercises the end-to-end gRPC and HTTP stack [internal/server/server_test.go:42-194](). 

- **Test Setup:** Tests spin up test servers using `memory.NewStore()` and `server.NewServer()` with a mock Substrate test server (`substratetest.NewServer(t)`) [internal/server/server_test.go:42-45]().
- **Loopback gRPC & h2c:** Tests configure local TCP listeners over loopback (`127.0.0.1:0`) running HTTP/1 and unencrypted HTTP/2 (`h2c`), and dial using `grpc.NewClient` with insecure transport credentials [internal/server/server_test.go:66-92]().
- **Verified Behaviors:** The suite validates resource defaulting across `Task`, `Workspace`, and `Model`, `GetTask`/`ListTasks` pagination and retrieval, task immutability error codes (`FailedPrecondition`), and `SuspendTask`/`ResumeTask` lifecycle transitions [internal/server/server_test.go:94-194]().

### Sources
- [internal/server/server.go:39-83]()
- [internal/server/server_test.go:42-194]()
- [internal/server/workspace_test.go:30-167]()

---

# Page: Task Reconciler (internal/controller)

# Task Reconciler (internal/controller)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/controller/profile.go](internal/controller/profile.go)
- [internal/controller/profile_test.go](internal/controller/profile_test.go)
- [internal/controller/reconciler.go](internal/controller/reconciler.go)
- [internal/controller/reconciler_test.go](internal/controller/reconciler_test.go)
- [internal/controller/workspace.go](internal/controller/workspace.go)
- [internal/controller/workspace_test.go](internal/controller/workspace_test.go)

</details>



The `TaskReconciler` is the core control loop component responsible for translating declarative `Task` specifications into active execution artifacts managed by Agent Substrate (`internal/substrate`). It handles atespace verification, content-hashed `ActorTemplate` generation, gateway egress policy binding, workspace profile handling (`profile.go`, `workspace.go`), environment injection (`AX_TASK_YAML`, `AX_WORKSPACE_YAML`), resume/suspend lifecycle management, `/readyz` workspace readiness polling, crashed-actor recovery, transient vs permanent substrate error classification, and template cleanup on delete.

---

## 1. Overview & Architecture

The reconciler operates as an in-process controller within `ax-server`. It implements a control flow that observes `Task` resources from the datastore and reconciles their state against Agent Substrate.

### Reconciler Code Entity Mapping

The following diagram bridges high-level reconciliation concepts to their concrete code implementations in `internal/controller`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AtespaceProvisioning"] --> B["TemplateGeneration"]
        B --> C["EnvironmentInjection"]
        C --> D["ReadinessPolling"]
    end

    subgraph "CodeEntitySpace"
        E["TaskReconciler.ensureSubstrateResources:155-162"] --> F["substrate.Client.EnsureAtespace"]
        F --> G["TaskReconciler.ensureSubstrateResources:172-185"]
        G --> H["substrate.Client.EnsureActorTemplateWithImage"]
        H --> I["TaskReconciler.ensureSubstrateResources:191-200"]
    end

    A -.-> E
    B -.-> G
    C -.-> I
    D -.-> H
```

*Sources: [internal/controller/reconciler.go:58-200]()*

---

## 2. Atespace & Actor Template Provisioning

When the reconciler processes a `Task`, it ensures that the target isolation boundary (`atespace`) exists in Agent Substrate [internal/controller/reconciler.go:155-162]().

```go
// 1. Ensure the Atespace exists in Substrate
if err := r.client.EnsureAtespace(ctx, atespace); err != nil {
	if substrate.IsTransientError(err) {
		r.setNotReady(task, v1alpha1.ReasonSubstrateUnavailable, err.Error(), now)
		return fmt.Errorf("ensuring atespace: %w", err)
	}
	r.setNotReady(task, v1alpha1.ReasonAtespaceCreationFailed, err.Error(), now)
	return fmt.Errorf("ensuring atespace: %w", err)
}
```

### Actor Template Generation by Spec Hash
If the task specifies a custom container image, specific environment variables, or bound workspaces, the reconciler generates or retrieves a dedicated `ActorTemplate` [internal/controller/reconciler.go:172-185](). The template name is derived deterministically from a cryptographic hash of the task specification to prevent state collision while enabling reuse across identical specifications.

*Sources: [internal/controller/reconciler.go:130-200]()*

---

## 3. Workspace Profiles & Gateway Egress Policies

Workspace profile handling and gateway egress policy bindings govern how tasks inherit execution parameters and network permissions.

### Profile Handling (`profile.go`, `workspace.go`)
The reconciler resolves configuration via `ResolveProfileTemplate` [internal/controller/profile.go:137-184]() and merges task overrides with workspace base profiles via `MergeProfile` [internal/controller/profile.go:45-54](). Content-addressed actor template names are generated using SHA-256 hashing over profile specs and runner images [internal/controller/profile.go:111-122](). Workspace tags are managed deterministically via `WorkspaceTagName` [internal/controller/workspace.go:45-50]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P1["ProfileMerging"] --> P2["TemplateResolution"]
        P2 --> P3["WorkspaceTagging"]
    end

    subgraph "CodeEntitySpace"
        Q1["controller.MergeProfile:45-54"] --> Q2["controller.ResolveProfileTemplate:137-184"]
        Q2 --> Q3["controller.WorkspaceTagName:45-50"]
    end

    P1 -.-> Q1
    P2 -.-> Q2
    P3 -.-> Q3
```

*Sources: [internal/controller/profile.go:45-184](), [internal/controller/workspace.go:45-50](), [internal/controller/profile_test.go:26-110](), [internal/controller/workspace_test.go:26-63]()*

---

## 4. Environment & Credential Injection

Before launching or updating an actor, the reconciler injects configuration and serialized manifests into the container environment [internal/controller/reconciler.go:179-200]():

* **`AX_TASK_YAML`**: The complete task specification serialized as YAML, omitting status fields to prevent golden snapshot drift [internal/controller/reconciler.go:191-195]().
* **`AX_WORKSPACE_YAML`**: The bound `Workspace` specification serialized as YAML, if present [internal/controller/reconciler.go:197-200]().

### Environment Injection Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        J["TaskSpecAndWorkspaces"] --> K["EnvironmentAssembly"]
        K --> L["YAMLSerialization"]
    end

    subgraph "CodeEntitySpace"
        M["TaskReconciler.ensureSubstrateResources:180-187"] --> N["yaml.Marshal:193"]
        N --> O["yaml.Marshal:199"]
    end

    J -.-> M
    K -.-> N
    L -.-> O
```

*Sources: [internal/controller/reconciler.go:179-200]()*

---

## 5. Lifecycle Management: Resume, Suspend, and Crashed-Actor Revert

The reconciler coordinates actor states between `Suspended`, `Running`, and `Crashed` conditions:

* **Suspend**: When `spec.suspend` is set to `true`, the reconciler invokes the substrate suspend API, saving a snapshot of the workspace volume state [internal/controller/reconciler_test.go:145-155]().
* **Resume**: When `spec.suspend` is `false`, the reconciler provisions or resumes the actor, returning worker assignment data including container IPs [internal/controller/reconciler_test.go:117-143]().
* **Crashed-Actor Revert**: If an actor enters a `CRASHED` state, the reconciler attempts recovery by invoking the substrate revert API (`RevertActor`) to roll back to the last clean snapshot [internal/controller/reconciler_test.go:157-164]().

*Sources: [internal/controller/reconciler.go:58-92](), [internal/controller/reconciler_test.go:117-164]*

---

## 6. Workspace Readiness Polling (`/readyz`)

Once an actor transitions to the running phase, the reconciler polls the runner's HTTP readiness endpoint [internal/controller/reconciler.go:46-49]():

* **`WorkspaceReadyTimeout`**: Defaults to `15 * time.Second` (`defaultWorkspaceReadyTimeout`) to bound the wait duration for freshly resumed actors to complete workspace setup [internal/controller/reconciler.go:48, 90]().
* **`workspaceReadyPollInterval`**: Polling occurs at intervals of `500 * time.Millisecond` against the container's `/readyz` endpoint [internal/controller/reconciler.go:49]().

*Sources: [internal/controller/reconciler.go:46-92]*

---

## 7. Transient vs Permanent Substrate Errors

During reconciliation, errors returned by Agent Substrate are evaluated to determine whether the control loop should retry or fail immediately [internal/controller/reconciler.go:155-162]():

* **Transient Errors**: Classified via `substrate.IsTransientError(err)`. These result in setting a `SubstrateUnavailable` condition and returning an error to trigger a re-queue [internal/controller/reconciler.go:156-159]().
* **Permanent Errors**: Failures such as invalid configurations or atespace creation failures immediately record a definitive condition status (`AtespaceCreationFailed`) [internal/controller/reconciler.go:160-162]().

*Sources: [internal/controller/reconciler.go:155-162]*

---

## 8. Template Cleanup on Delete

When a task is deleted, the reconciler executes teardown logic:
1. Issues deletion requests to Agent Substrate for the corresponding actor [internal/controller/reconciler_test.go:166-170]().
2. Cleans up associated task-specific `ActorTemplate` resources when they are no longer referenced.
3. Releases assigned resources and removes finalizers to complete datastore removal.

*Sources: [internal/controller/reconciler_test.go:166-170]*

---

# Page: Storage Layer & Locking

# Storage Layer & Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [internal/lock/lock.go](internal/lock/lock.go)
- [internal/lock/lock_test.go](internal/lock/lock_test.go)
- [internal/store/memory/store.go](internal/store/memory/store.go)
- [internal/store/memory/store_test.go](internal/store/memory/store_test.go)
- [internal/store/postgres/lock.go](internal/store/postgres/lock.go)
- [internal/store/postgres/schema.go](internal/store/postgres/schema.go)
- [internal/store/postgres/schema.sql](internal/store/postgres/schema.sql)
- [internal/store/postgres/store.go](internal/store/postgres/store.go)
- [internal/store/postgres/store_test.go](internal/store/postgres/store_test.go)
- [internal/store/store.go](internal/store/store.go)
- [test/e2e/e2e_test.go](test/e2e/e2e_test.go)

</details>



This page details the persistence and concurrency control mechanisms in the AX control plane (`internal/store` and `internal/lock`). It covers the `store.Store` interface with its in-memory and PostgreSQL implementations, PostgreSQL table layout and schema management (`schema.sql` and `schema.go`), plus the `lock.Locker` abstraction and PostgreSQL lease-based distributed locking that serializes resource mutations.

Sources: [internal/store/store.go:1-54](), [internal/lock/lock.go:1-119](), [internal/store/postgres/store.go:15-64]()

## The `store.Store` Interface and Implementations

The AX API server and controllers interact with persistence entirely through the `store.Store` interface [internal/store/store.go:30-54](). This abstraction decouples business logic from storage engines, supporting both an in-memory store for fast unit/integration tests and a PostgreSQL-backed store (`postgres.Store`) for production deployments.

```mermaid
graph TD
    StoreInt["store.Store"] -->|implemented by| MemStore["memory.MemoryStore"]
    StoreInt -->|implemented by| PGStore["postgres.Store"]
    PGStore -->|uses| PGPool["pgxpool.Pool"]

    subgraph "Code Entity Space"
      StoreInt
      MemStore
      PGStore
      PGPool
    end
```
Sources: [internal/store/store.go:30-54](), [internal/store/memory/store.go:39-55](), [internal/store/postgres/store.go:53-60]()

`MemoryStore` utilizes Go maps protected by read-write mutexes (`sync.RWMutex`) and deep-copies protobuf objects using `proto.Clone` to prevent shared state mutations across callers [internal/store/memory/store.go:31-45](). `postgres.Store` leverages `github.com/jackc/pgx/v5/pgxpool` to marshal resources into JSON via `protojson` and persist them into relational database tables [internal/store/postgres/store.go:32-60]().

Sources: [internal/store/memory/store.go:31-55](), [internal/store/postgres/store.go:32-60]()

## PostgreSQL Schema and Data Layout

Resources are stored in PostgreSQL as `protojson` documents within tables structured by resource kind. Only the columns needed to address and order records (such as `atespace`, `name`, and `saved_at`) are broken out into individual columns, allowing API schema evolution without requiring database migrations [internal/store/postgres/schema.sql:1-32]().

```mermaid
graph TD
    TaskAPI["v1alpha1.Task"] -->|marshaled via protojson| SaveMethod["postgres.Store.save"]
    SaveMethod -->|INSERT / ON CONFLICT| TasksTable["tasks Table"]
    TasksTable -->|columns| ColData["atespace, name, data, saved_at"]

    subgraph "Code Entity Space"
      TaskAPI
      SaveMethod
      TasksTable
      ColData
    end
```
Sources: [internal/store/postgres/store.go:118-134](), [internal/store/postgres/schema.sql:6-12]()

### Schema Definition and Initialization
The schema is embedded via `go:embed schema.sql` in `internal/store/postgres/schema.go` and applied automatically when `postgres.Open` initializes the store [internal/store/postgres/schema.go:31-52](), [internal/store/postgres/store.go:66-92](). Concurrent initialization across multiple `ax-server` replicas is serialized using PostgreSQL advisory transaction locks (`pg_advisory_xact_lock`) with the `axschema` key ID [internal/store/postgres/schema.go:34-52]().

- **`tasks` Table**: Stores Task resources, primary key `(atespace, name)`, with indices on `saved_at DESC` for chronological list operations [internal/store/postgres/schema.sql:6-14]().
- **`workspaces` Table**: Stores Workspace resources, primary key `(atespace, name)` [internal/store/postgres/schema.sql:16-23]().
- **`gateways` Table**: Stores Gateway resources, primary key `(atespace, name)` [internal/store/postgres/schema.sql:25-32]().
- **`models` Table**: Stores Model resources, primary key `(atespace, name)` [internal/store/postgres/schema.sql:34-41]().
- **`locks` Table**: Backs the lease-based distributed locker (`lock.Locker`) [internal/store/postgres/schema.sql:43-49]().

Sources: [internal/store/postgres/schema.sql:1-49](), [internal/store/postgres/schema.go:31-52](), [internal/store/postgres/store.go:66-92]()

## Distributed Locking Abstraction (`lock.Locker`)

To serialize concurrent mutations against the same resource (e.g., simultaneous task resume/suspend requests or reconciler ticks), the control plane uses the `lock.Locker` interface [internal/lock/lock.go:37-42]().

```mermaid
graph TD
    LockerInt["lock.Locker"] -->|implemented by| MemLock["lock.MemoryLocker"]
    LockerInt -->|implemented by| PGLock["postgres.Store.Lock"]
    PGLock -->|calls| TryLock["postgres.Store.tryLock"]
    PGLock -->|spawns| RenewRoutine["postgres.Store.renew"]

    subgraph "Code Entity Space"
      LockerInt
      MemLock
      PGLock
      TryLock
      RenewRoutine
    end
```
Sources: [internal/lock/lock.go:37-42](), [internal/lock/lock.go:52-119](), [internal/store/postgres/lock.go:70-196]()

### `MemoryLocker`
`MemoryLocker` provides a local in-memory keyed mutex implementation with reference counting (`sync.Mutex` per resource entry), making it ideal for unit tests and local single-node execution [internal/lock/lock.go:52-119](). It respects context cancellations and timeouts when acquiring locks [internal/lock/lock.go:89-105]().

Sources: [internal/lock/lock.go:52-119]()

### PostgreSQL Lease-Based Locker (`postgres.Store`)
`postgres.Store` implements `lock.Locker` using database-backed leases stored in the `locks` table [internal/store/postgres/lock.go:29-70](). All lease timestamps are evaluated using the database clock (`clock_timestamp()`), ensuring that `ax-server` replicas do not require synchronized system clocks [internal/store/postgres/lock.go:29-31]().

- **Acquisition & Contention (`tryLock`)**: Acquiring a lock inserts a row containing a random hex token and an expiry time, or takes over an existing row if its `expires_at` has passed [internal/store/postgres/lock.go:70-129](). Waiters poll at intervals specified by `LockRetryInterval` [internal/store/postgres/lock.go:94-110]().
- **Background Lease Renewal**: A held lock is kept alive by a background goroutine (`renew`) that extends its lease every `LockTTL / 3` by updating `expires_at` while verifying the holder's token [internal/store/postgres/lock.go:135-196](). This bounds how long an orphaned lock survives if an `ax-server` replica crashes without blocking long-running operations (such as microVM snapshots during task suspension) [internal/store/postgres/lock.go:42-65]().

Sources: [internal/store/postgres/lock.go:29-196]()

---

# Page: Agent Substrate Integration (internal/substrate)

# Agent Substrate Integration (internal/substrate)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/substrate/client.go](internal/substrate/client.go)
- [internal/substrate/client_test.go](internal/substrate/client_test.go)
- [internal/substrate/substratetest/server.go](internal/substrate/substratetest/server.go)
- [skills/substrate/SKILL.md](skills/substrate/SKILL.md)

</details>



## Purpose and Scope
This section covers how the AX control plane communicates with Agent Substrate (ATE) to manage ephemeral sandbox workloads. The integration is anchored around the control API endpoint at `api.ate-system.svc.cluster.local:443`, implementing actor lifecycle operations (create, suspend, resume, revert, delete), atespace provisioning, actor template CRUD, egress policies, worker assignment handling, snapshot configurations, transient error classification, and the mock control server (`substratetest`) used for testing [internal/substrate/client.go:1-221](), [internal/substrate/substratetest/server.go:1-102](), [skills/substrate/SKILL.md:1-43]().

Sources: [internal/substrate/client.go:1-221](), [internal/substrate/substratetest/server.go:1-102](), [skills/substrate/SKILL.md:1-43]()

---

## Control API Client & Endpoint Configuration

AX interacts with the Agent Substrate control plane through `substrate.Client`, initialized via `NewClientWithOptions` or `NewClient` [internal/substrate/client.go:70-172](). The client configuration struct `ClientOptions` supports customizable targets, authorities, token files, CA bundles, and insecure/plaintext flags [internal/substrate/client.go:39-47]().

### Connection Options & Auto-Discovery

If explicit paths are omitted, `NewClientWithOptions` performs automatic discovery for authentication tokens and Certificate Authority bundles:
- **Target Endpoint**: Defaults to `api.ate-system.svc.cluster.local:443` [internal/substrate/client.go:78-80]().
- **Token File**: Automatically checked via `SUBSTRATE_TOKEN_FILE` environment variable or fallback path `/var/run/secrets/ateapi/token` [internal/substrate/client.go:83-89]().
- **CA Trust Bundle**: Automatically checked via `SUBSTRATE_CA_FILE`, `/run/servicedns-ca/trust-bundle.pem`, or `/run/servicedns-ca/ca.pem` [internal/substrate/client.go:91-100]().

**Title: Substrate Control Plane Connection Flow**
```mermaid
graph TD
    subgraph "AX Server"
        Main["cmd/ax-server/main.go"] -->|NewClientWithOptions| Client["substrate.Client"]
        Client -->|ClientOptions| Opts["ClientOptions"]
    end

    subgraph "Agent Substrate"
        API["api.ate-system.svc.cluster.local:443"]
        GRPC["ateapipb.ControlClient"]
    end

    Client -->|gRPC/TLS| API
    API -->|routes to| GRPC
```
Sources: [internal/substrate/client.go:39-152](), [cmd/ax-server/main.go:94-107]()

---

## Actor & Atespace Lifecycle Management

The `internal/substrate` package translates declarative AX Task states into low-level Agent Substrate actor primitives. The integration provides Go helper methods wrapping the underlying `ateapipb.ControlClient` interface [internal/substrate/client.go:70-74]():

| Operation | Client Method | Substrate RPC | Description |
| :--- | :--- | :--- | :--- |
| **Atespace Init** | `EnsureAtespace` | `CreateAtespace` | Ensures the target atespace exists, ignoring `AlreadyExists` errors [internal/substrate/client.go:183-199](). |
| **Actor Creation** | `CreateActor` | `CreateActor` | Provisions a new actor instance within a specified atespace [internal/controller/reconciler_test.go:89-107](). |
| **Actor Suspension**| `SuspendActor` | `SuspendActor` | Stops active execution and deallocates compute while preserving volumes [internal/controller/reconciler_test.go:137-147](). |
| **Actor Resumption**| `ResumeActor` | `ResumeActor` | Restarts a suspended actor, returning worker assignment and IP addresses [internal/controller/reconciler_test.go:109-135](). |
| **Actor Reversion** | `RevertActor` | `RevertActor` | Rolls back an actor state [internal/controller/reconciler_test.go:149-156](). |
| **Actor Deletion**  | `DeleteActor` | `DeleteActor` | Deletes an actor, setting `AnyState: true` and polling until `NotFound` [internal/substrate/client_test.go:126-175](). |

**Title: Natural Language to Code Entity Mapping for Actor Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS1["Atespace Provisioning"]
        NLS2["Actor Suspension"]
        NLS3["Actor Deletion with Polling"]
    end

    subgraph "Code Entity Space (internal/substrate)"
        CES1["Client.EnsureAtespace()"]
        CES2["Client.SuspendActor()"]
        CES3["Client.DeleteActor()"]
    end

    subgraph "Substrate API Space"
        SAS1["ateapipb.CreateAtespaceRequest"]
        SAS2["ateapipb.SuspendActorRequest"]
        SAS3["ateapipb.DeleteActorRequest"]
    end

    NLS1 --> CES1
    CES1 --> SAS1
    NLS2 --> CES2
    CES2 --> SAS2
    NLS3 --> CES3
    CES3 --> SAS3
```
Sources: [internal/substrate/client.go:183-199](), [internal/substrate/client_test.go:126-175](), [internal/controller/reconciler_test.go:77-162]()

---

## Actor Templates, Egress Policies, Volume Snapshots & Worker Assignment

Agent Substrate manages execution environments using `ActorTemplate` resources [internal/substrate/client.go:201-216](). Templates define container specifications, guest commands, and snapshot storage locations.

- **`GetActorTemplate` / `EnsureActorTemplate`**: Fetches or creates templates by name and atespace using `GetActorTemplateRequest` and `CreateActorTemplateRequest` [internal/substrate/client.go:201-216](), [skills/substrate/SKILL.md:38-42]().
- **Egress Policies**: Handled via `CreateActorEgressPolicy` / `GetActorEgressPolicy` to bind Gateway egress rules to actors (`named default`) [skills/substrate/SKILL.md:38-42,103-115]().
- **Snapshot Storage**: Snapshots persist `/workspace` volume state across suspensions and resumptions [internal/substrate/client.go:218-221](), [internal/substrate/client_test.go:203-209]().
- **Worker Assignment**: Resuming an actor via `ResumeActor` returns worker assignment details including IP addresses used by the reconciler to verify workspace readiness [skills/substrate/SKILL.md:98-102]().

**Title: Natural Language to Code Entity Mapping for Templates & Snapshots**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS1["Fetch Actor Template"]
        NLS2["Snapshot Volume State"]
    end

    subgraph "Code Entity Space (internal/substrate)"
        CES1["Client.GetActorTemplate()"]
        CES2["BuildActorTemplate()"]
    end

    subgraph "Substrate API Space"
        SAS1["ateapipb.GetActorTemplateRequest"]
        SAS2["ateapipb.ActorTemplate"]
    end

    NLS1 --> CES1
    CES1 --> SAS1
    NLS2 --> CES2
    CES2 --> SAS2
```
Sources: [internal/substrate/client.go:201-221](), [internal/substrate/client_test.go:203-209](), [skills/substrate/SKILL.md:38-42,98-115]()

---

## Transient Error Classification & Retries

The client implements robust retry mechanisms using `github.com/cenkalti/backoff/v5` to handle transient infrastructure failures [internal/substrate/client.go:29-37](). Operations classify gRPC status codes such as `codes.Unavailable` as transient, automatically retrying with exponential backoff before surfacing errors to the task reconciler [internal/substrate/client.go:191-198](), [skills/substrate/SKILL.md:37-38]().

Sources: [internal/substrate/client.go:29-37](), [internal/substrate/client.go:191-198](), [skills/substrate/SKILL.md:37-38]()

---

## Mock Control Server & Testing Infrastructure (`substratetest`)

Unit and controller tests do not connect to a live Agent Substrate cluster. Instead, they utilize mock implementations of the Substrate control server and client stubs (`substratetest.Server` and `mockControlClient`) [internal/substrate/substratetest/server.go:49-62](), [internal/substrate/client_test.go:32-47]().

`substratetest.Server` runs an in-memory gRPC server implementing `ateapipb.ControlServer` [internal/substrate/substratetest/server.go:49-87](). It tracks atespaces, actor templates, and actors, simulating asynchronous state transitions (`ACTOR_STATE_SUSPENDED`, `ACTOR_STATE_RUNNING`, `ACTOR_STATE_DELETING`) without requiring container runtimes [internal/substrate/substratetest/server.go:45-48](). Test suites can customize worker assignment IPs via `SetWorkerIP`, inject simulated errors via `SetErrors`, and register lifecycle hooks via `SetOnDeleteActor` [internal/substrate/substratetest/server.go:97-116]().

Sources: [internal/substrate/substratetest/server.go:34-156](), [internal/substrate/client_test.go:31-175]()

---

# Page: Model Resolution (internal/model)

# Model Resolution (internal/model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/apivalidation/model.go](internal/apivalidation/model.go)
- [internal/resources/quantity.go](internal/resources/quantity.go)
- [internal/resources/quantity_test.go](internal/resources/quantity_test.go)
- [pkg/apis/v1alpha1/model.proto](pkg/apis/v1alpha1/model.proto)

</details>



## Purpose and Scope
This page documents the model resolution subsystem located in `internal/model` and its integration with `pkg/apis/v1alpha1` and `internal/apivalidation` `[internal/apivalidation/model.go:1-23]()`. It covers the supported AI providers, model and secret reference conventions (`SecretKeyRef`), persistence store resolution, validation logic in `internal/apivalidation/model.go`, and how resolved model configuration propagates into task environments.

---

## 1. Model Resource Schema and API Definitions

The `Model` custom resource (`ax.io/v1alpha1`) specifies the provider bindings, model identifiers, secret references, and generation parameters for AI workloads. The underlying protobuf definitions are specified in `[pkg/apis/v1alpha1/model.proto:24-43]()`.

The `ModelSpec` structure defines the core configuration fields:
- `provider`: Identifies the backend provider (e.g., `google` or `anthropic`) `[pkg/apis/v1alpha1/model.proto:32-32]()`.
- `model`: Specifies the target model name or version identifier `[pkg/apis/v1alpha1/model.proto:33-33]()`.
- `secret_key`: A `SecretKeyRef` pointing to the secret name and key containing API credentials `[pkg/apis/v1alpha1/model.proto:34-34]()`, with default conventions typically targeting secrets like `gemini-api-secret` and key `GEMINI_API_KEY`.
- `parameters`: Provider-specific configuration options passed as a `google.protobuf.Struct`, such as temperature or max output tokens `[pkg/apis/v1alpha1/model.proto:35-38]()`.

```mermaid
graph TD
    ModelManifest["ModelManifest"] --> ModelSpec["v1alpha1.ModelSpec"]
    ModelSpec --> ProviderField["v1alpha1.ModelSpec.provider"]
    ModelSpec --> ModelField["v1alpha1.ModelSpec.model"]
    ModelSpec --> SecretKeyRef["v1alpha1.SecretKeyRef"]
    SecretKeyRef --> SecretName["v1alpha1.SecretKeyRef.name"]
    SecretKeyRef --> SecretKeyKey["v1alpha1.SecretKeyRef.key"]
    ModelSpec --> ParametersStruct["google.protobuf.Struct"]
```
*Bridging Natural Language Space to Code Entity Space for Model Schema Definitions.*

Sources: `pkg/apis/v1alpha1/model.proto:24-43`

---

## 2. Admission Validation (`internal/apivalidation`)

Before any `Model` resource is persisted or updated by the control plane, it undergoes strict validation. The server-side validation entrypoint for models is implemented in `[internal/apivalidation/model.go:19-23]()`.

The `ValidateModel` function evaluates the provided `v1alpha1.Model` instance and delegates to `ValidateObjectMeta` to verify required metadata constraints such as valid names and atespace scopes `[internal/apivalidation/model.go:21-23]()`.

```mermaid
graph TD
    APIRequest["UpdateModelRequest"] --> ValidateModel["apivalidation.ValidateModel"]
    ValidateModel --> ValidateObjectMeta["apivalidation.ValidateObjectMeta"]
    ValidateObjectMeta --> ValidationResult["ValidationSuccessOrError"]
```
*Bridging Natural Language Space to Code Entity Space for Model Admission Validation.*

Sources: `internal/apivalidation/model.go:19-24`, `pkg/apis/v1alpha1/model.proto:61-63`

---

## 3. Store Resolution and gRPC Service Operations

Model resources are managed via the AX gRPC service interface defined in `[pkg/apis/v1alpha1/model.proto:48-70]()`. The service provides standard CRUD and listing operations scoped by atespace:
- `GetModel`: Retrieves a specific model definition by atespace and name `[pkg/apis/v1alpha1/model.proto:48-51]()`.
- `ListModels`: Lists all models available within an atespace `[pkg/apis/v1alpha1/model.proto:53-59]()`.
- `UpdateModel`: Creates or updates a model resource `[pkg/apis/v1alpha1/model.proto:61-63]()`.
- `DeleteModel`: Removes a model resource from the store `[pkg/apis/v1alpha1/model.proto:65-70]()`.

When tasks or controllers resolve a model reference, the control plane queries the persistence store and decodes the stored protojson document into a `v1alpha1.Model` structure.

Sources: `pkg/apis/v1alpha1/model.proto:48-70`

---

## 4. Configuration and Credential Propagation

Once a `Model` resource and its referenced secret (`SecretKeyRef`) are resolved from the store, the control plane injects the resulting configuration and API keys into the task's environment variables or runtime configuration. This ensures that sandboxed tasks running under `ax-task-runner` can communicate directly with the designated AI provider using securely provisioned credentials without embedding raw secrets in task manifests.

Sources: `pkg/apis/v1alpha1/model.proto:31-43`, `internal/apivalidation/model.go:19-24`

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ax-server/main.go](cmd/ax-server/main.go)
- [docs/observability.md](docs/observability.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/axattr/axattr.go](internal/axattr/axattr.go)
- [internal/server/telemetry_test.go](internal/server/telemetry_test.go)
- [internal/telemetry/config.go](internal/telemetry/config.go)
- [internal/telemetry/event.go](internal/telemetry/event.go)
- [internal/telemetry/grpc.go](internal/telemetry/grpc.go)
- [internal/telemetry/grpc_test.go](internal/telemetry/grpc_test.go)
- [internal/telemetry/log.go](internal/telemetry/log.go)
- [internal/telemetry/otelenv/otelenv_test.go](internal/telemetry/otelenv/otelenv_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/telemetry/telemetry_test.go](internal/telemetry/telemetry_test.go)

</details>



## Purpose & Scope
This page details the implementation of observability and telemetry within the `ax` control plane (`ax-server`). It covers the OpenTelemetry (OTel) SDK lifecycle initialization [internal/telemetry/telemetry.go:81-114](), environment configuration parsing and validator fallbacks [internal/telemetry/config.go:42-64](), OTLP and Prometheus exporters [docs/observability.md:3-12](), `otelgrpc` telemetry stats handlers [internal/telemetry/grpc.go:56-89](), structured event distribution [internal/telemetry/event.go:67-80](), and the standardized `ax-specific` attribute keys defined in `internal/axattr` [internal/axattr/axattr.go:32-59]().

---

## 1. OpenTelemetry SDK Initialization & Lifecycle
The telemetry subsystem initializes a unified OpenTelemetry environment containing a TracerProvider, a MeterProvider, and a LoggerProvider [internal/telemetry/telemetry.go:63-71](). These providers export signals over OTLP/gRPC to configured collectors [docs/observability.md:3-5](). 

During server startup in `cmd/ax-server/main.go`, `telemetry.Init` sets up global OpenTelemetry providers, installs a custom `otel.ErrorHandler` to route SDK issues into `slog`, and binds the W3C `TraceContext` propagator [internal/telemetry/telemetry.go:81-114]():

```mermaid
graph TD
    subgraph "Initialization [cmd/ax-server/main.go]"
        A["main()"] --> B["teleic := telemetry.Init(ctx, \"ax-server\")"]
    end
    subgraph "SDK Providers [internal/telemetry/telemetry.go]"
        B --> C["newTracerProvider()"]
        B --> D["newMeterProvider()"]
        B --> E["newLoggerProvider()"]
        C --> F["otel.SetTracerProvider()"]
        D --> G["otel.SetMeterProvider()"]
        E --> H["global.SetLoggerProvider()"]
    end
    subgraph "Propagation"
        B --> I["otel.SetTextMapPropagator(TraceContext)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I default;
```

*Diagram 1: Telemetry Initialization Flow mapping `cmd/ax-server/main.go` and `internal/telemetry/telemetry.go`.*

Sources: `cmd/ax-server/main.go:83-97`, `internal/telemetry/telemetry.go:81-114`

---

## 2. Configuration & Environment Parsing
To avoid silent SDK misconfigurations—such as fallback samplers multiplying trace volumes or invalid exporters dropping signals—`internal/telemetry/config.go` intercepts standard OpenTelemetry environment variables before handing execution to the OTel SDK [internal/telemetry/config.go:42-64]().

- **Exporter Resolution**: `resolveExportersEnv` reads variables like `OTEL_TRACES_EXPORTER`, `OTEL_METRICS_EXPORTER`, and `OTEL_LOGS_EXPORTER`, utilizing `otelenv.ResolveExporters` with safe defaults [internal/telemetry/config.go:42-49]().
- **Sampler Parsing**: `resolveSampler` intercepts `OTEL_TRACES_SAMPLER` and `OTEL_TRACES_SAMPLER_ARG`. If an unknown sampler or invalid ratio is supplied, `ax-server` logs a warning and preserves the default parent-based ratio sampler (`DefaultSampleRatio = 0.1`) [internal/telemetry/telemetry.go:60](), [internal/telemetry/config.go:51-64]().

Sources: `internal/telemetry/config.go:31-104`, `internal/telemetry/telemetry.go:57-60`

---

## 3. gRPC Instrumentation & `otelgrpc` Handlers
The control plane uses `otelgrpc` stats handlers to trace and measure incoming gRPC calls to `ax-server` and outgoing calls to Agent Substrate [internal/telemetry/grpc.go:56-89]().

```mermaid
graph TD
    subgraph "Server Path [internal/telemetry/grpc.go]"
        A["ServerStatsHandler()"] --> B["otelgrpc.NewServerHandler()"]
        B --> C["services() check against known methods"]
        C --> D["Propagation of TraceContext"]
    end
    subgraph "Client Path [internal/telemetry/grpc.go]"
        E["ClientStatsHandler()"] --> F["otelgrpc.NewClientHandler()"]
        F --> G["Substrate gRPC Call with Client Span"]
    end
    subgraph "Views [internal/telemetry/grpc.go]"
        H["rpcDurationViews()"] --> I["Explicit Bucket Histogram: 0.005s to 60s"]
        H --> J["DenyKeysFilter: server.address, server.port"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I,J default;
```

*Diagram 2: gRPC Instrumentation Architecture bridging `ServerStatsHandler` and `ClientStatsHandler`.*

### Custom Histogram Views
Histograms for `rpc.server.call.duration` and `rpc.client.call.duration` are configured with expanded latency buckets (`rpcDurationBuckets`) reaching up to `60` seconds to accommodate long-running sandbox operations like snapshot restores and workspace readiness timeouts [internal/telemetry/grpc.go:28-33](). Additionally, the client view applies an attribute filter to drop `server.address` and `server.port`, preventing high cardinality issues stemming from peer pod IPs [internal/telemetry/grpc.go:46-51]().

Sources: `internal/telemetry/grpc.go:28-90`

---

## 4. Structured Events and Logs
Structured events (such as task state transitions) are emitted via `Emit` in `internal/telemetry/event.go` [internal/telemetry/event.go:67-80](). 

- **Dual-Publishing Contract**: Events are sent over OTLP log records when `OTEL_LOGS_EXPORTER` is set to `otlp`. Simultaneously, if `console` mode is active or OTLP is unset/`none`, events are formatted as JSON log lines via `slog.Default()`, ensuring telemetry events are never dropped due to missing collector infrastructure [internal/telemetry/event.go:55-80]().
- **Attribute Translation**: `attrValue` converts `slog.Value` types into OpenTelemetry `attribute.Value` equivalents, normalizing unsigned integers, durations, times, and nested groups so both OTLP and stdout outputs match structurally [internal/telemetry/event.go:104-137]().

Sources: `internal/telemetry/event.go:17-138`, `internal/telemetry/log.go`

---

## 5. AX-Specific Attributes (`internal/axattr`)
To ensure cross-component correlation between `ax-server`, task sandboxes, and Agent Substrate, `internal/axattr` defines standardized OpenTelemetry attribute keys [internal/axattr/axattr.go:15-28]().

| Constant / Symbol | Attribute Key | Description |
|---|---|---|
| `axattr.TaskID` | `ax.task.id` | Unique identifier (`status.id`) across the task's lifecycle [internal/axattr/axattr.go:34]() |
| `axattr.TaskName` | `ax.task.name` | Task metadata name (`metadata.name`) [internal/axattr/axattr.go:36]() |
| `axattr.TaskPhase` | `ax.task.phase` | Current execution phase (e.g., `Running`) [internal/axattr/axattr.go:38]() |
| `axattr.TaskResidency` | `ax.task.residency` | Actor lifecycle residency (e.g., `resuming`, `suspended`, `crashed`) [internal/axattr/axattr.go:39-42]() |
| `axattr.TaskOutcome` | `ax.task.outcome` | Command completion outcome (`succeeded`, `failed`, `cancelled`) [internal/axattr/axattr.go:43-45]() |
| `axattr.Atespace` | `ate.atespace` | Substrate-compatible atespace scoping [internal/axattr/axattr.go:54-56]() |
| `axattr.ActorUID` | `ate.actor.uid` | Substrate actor UID for deep trace joining [internal/axattr/axattr.go:57-58]() |

> [!NOTE]
> High-cardinality identity attributes (like `ax.task.id` and `ate.atespace`) are intentionally omitted from metric instruments to prevent metric series explosion, restricting them to spans, logs, and structured events [internal/axattr/axattr.go:20-28]().

Sources: `internal/axattr/axattr.go:1-60`, `docs/observability.md:1-129`

---

# Page: Task Runtime & Sandbox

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

# Page: Runner Contract & ax-task-runner

# Runner Contract & ax-task-runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runner.md](docs/runner.md)
- [docs/sandbox.md](docs/sandbox.md)
- [runner/env.go](runner/env.go)
- [runner/runner.go](runner/runner.go)
- [runner/runner_test.go](runner/runner_test.go)
- [runner/spec.go](runner/spec.go)
- [runner/spec_test.go](runner/spec_test.go)

</details>



The purpose of this page is to detail the runtime contract between Agent Substrate and containerized tasks in AX, covering the fixed entrypoint `/usr/local/bin/ax-task-runner`, configuration injection (`AX_TASK_YAML` and `AX_WORKSPACE_YAML`), required HTTP endpoints on port 80, PID 1 supervision, outbound TLS/credential wiring, and the internal implementation of `runner/` and `cmd/ax-task-runner`.

Sources: `docs/runner.md:1-8`, `cmd/ax-task-runner/main.go:1-23`, `runner/runner.go:15-26`

---

## 1. Overview of the Runner Contract

A runner acts as the bridge between the AX control plane and agent workloads inside the sandbox container. Rather than directly executing `spec.command` as the container entrypoint, Agent Substrate always invokes a standardized binary. Any custom container image supplied via `spec.image` must honor this contract [docs/runner.md:1-6].

The contract establishes several core operational requirements:
1. **Fixed Entrypoint**: Container execution must start at `/usr/local/bin/ax-task-runner`, regardless of what `spec.command` specifies [docs/runner.md:11-16].
2. **Environment Injection**: Declarative state is delivered via serialized YAML environment variables (`AX_TASK_YAML` and `AX_WORKSPACE_YAML`) [docs/runner.md:17-18].
3. **HTTP Services**: The runner must bind to port 80 to serve liveness probes, readiness checks, and optionally gRPC guest services [docs/runner.md:21,30-36].
4. **PID 1 Supervision**: The runner operates as PID 1, managing child process groups and propagating termination signals like `SIGTERM` [docs/runner.md:50-54].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentSubstrateSandbox["AgentSubstrateSandbox"] -->|"SpawnsContainer"| FixedEntrypoint["FixedEntrypoint"]
        FixedEntrypoint -->|"ServesHTTPPort80"| ProbeEndpoints["ProbeEndpoints"]
    end

    subgraph "CodeEntitySpace"
        cmd_ax_task_runner["cmd/ax-task-runner/main.go"] -->|"InvokesRun"| runner_Run["runner.Run"]
        runner_Run -->|"StartsServer"| metadata_NewServer["metadata.NewServer"]
        runner_Run -->|"Supervises"| exec_Command["exec.Command"]
    end

    AgentSubstrateSandbox -.-> cmd_ax_task_runner
    FixedEntrypoint -.-> runner_Run
    ProbeEndpoints -.-> metadata_NewServer
```
Sources: `docs/runner.md:9-27`, `cmd/ax-task-runner/main.go:15-40`, `runner/runner.go:105-124`

---

## 2. Environment Injection (`AX_TASK_YAML` & `AX_WORKSPACE_YAML`)

When initializing a task container, the AX control plane injects declarative definitions directly into the container environment [docs/runner.md:17-18]:

- `AX_TASK_YAML`: Contains the YAML representation of the `Task` custom resource (`ax.io/v1alpha1`), excluding status fields [docs/runner.md:17].
- `AX_WORKSPACE_YAML`: Contains the bound `Workspace` resource as YAML; unset when the task binds none [docs/runner.md:18].
- `AX_METADATA_URL`: Points to the loopback metadata daemon initialized by the runner (`http://127.0.0.1:8099` by default) [docs/sandbox.md:47].
- `spec.env` entries: Each entry defined in the task spec is set directly in the container environment [docs/runner.md:19].

The `cmd/ax-task-runner` binary parses these environment variables upon startup using `runner.LoadSpec`, supporting fallback flags (`--task-file` and `--workspace-file`) for local debugging [runner/spec.go:30-55]. Lenient unmarshalling (`v1alpha1.UnmarshalYAMLLenient`) is utilized so older runners continue functioning when newer control planes introduce new fields [runner/spec.go:28-29,51].

Sources: `docs/runner.md:17-26`, `runner/spec.go:30-55`, `docs/sandbox.md:43-48`

---

## 3. HTTP & Metadata Server Architecture

The runner must serve HTTP traffic on **port 80** for control plane observation, while exposing internal metadata on a loopback interface [docs/runner.md:30-44].

| Endpoint / Port | Scope | Role & Behavior |
| :--- | :--- | :--- |
| `GET /healthz` | Port 80 (Public) | Returns `200 OK` as soon as the runner process is active [docs/runner.md:36, docs/sandbox.md:19]. |
| `GET /readyz` | Port 80 (Public) | Returns `503 Service Unavailable` until the workspace is prepared, then `200 OK`. Polled by the control plane to set the `WorkspaceReady` condition [docs/runner.md:37, docs/sandbox.md:20]. |
| `/metadata/v1alpha1/ax/task` | Loopback (`127.0.0.1:8099`) | Serves the `Task` definition as `application/yaml` [docs/runner.md:43, docs/sandbox.md:28]. |
| `/metadata/v1alpha1/ax/workspace` | Loopback (`127.0.0.1:8099`) | Serves the bound `Workspace` resource as YAML, or `404` when there is none [docs/runner.md:44, docs/sandbox.md:29]. |

When `spec.debug` is enabled, port 80 also serves Agent Substrate guest gRPC services (process execution and filesystem services) multiplexed using `h2c` [docs/runner.md:56, docs/sandbox.md:36-42].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ControlPlaneAndProbes["ControlPlaneAndProbes"] -->|"HTTPGet"| Port80Server["Port80Server"]
        SandboxedAgentCommand["SandboxedAgentCommand"] -->|"HTTPGet"| LoopbackMetadataServer["LoopbackMetadataServer"]
    end

    subgraph "CodeEntitySpace"
        Port80Server -->|"RoutesTo"| metadata_NewServer["metadata.NewServer"]
        metadata_NewServer -->|"/healthz"| handleHealthz["handleHealthz"]
        metadata_NewServer -->|"/readyz"| handleReadyz["handleReadyz"]
        LoopbackMetadataServer -->|"/metadata/v1alpha1/ax/*"| TaskAndWorkspaceHandlers["handleTask & handleWorkspace"]
    end

    ControlPlaneAndProbes -.-> Port80Server
    SandboxedAgentCommand -.-> LoopbackMetadataServer
```
Sources: `docs/runner.md:30-57`, `docs/sandbox.md:13-42`, `runner/runner.go:121-127`

---

## 4. Workspace Preparation & Idempotency

Tasks bind at most one workspace through `spec.workspace` [docs/runner.md:46]. During startup, `runner.Run` invokes workspace preparation at the designated path (`/workspace` by default) via `workspace.SetupWorkspace` [runner/runner.go:114-118,139]:

- **Materialization**: Clones designated Git repositories (`spec.setup.git`), writes files (`spec.setup.files`), creates skill paths (`spec.setup.skills.path`), and executes setup commands (`spec.setup.commands`) [docs/runner.md:46].
- **Idempotency**: Because suspend and resume cycles restart the container while preserving the durable `/workspace` volume, re-cloning would destroy agent state. The default runner writes a marker file under `<workspace>/.ax/initialized` (or `<workspace>/.git/.ax/initialized`) to safely skip re-initialization on subsequent boots [docs/runner.md:28,46].

Sources: `docs/runner.md:27-28,45-46`, `runner/runner.go:114-143`

---

## 5. PID 1 Supervision, Signals & Shutdown

As PID 1, `ax-task-runner` spawns `spec.command` as a child process with the primary workspace set as its working directory [docs/runner.md:50, runner/runner.go:152-156]:

- **Process Group Isolation**: The child command runs in a dedicated process group (`Setpgid: true`), allowing shutdown logic to signal the command together with anything it spawned [docs/runner.md:50, runner/runner.go:160].
- **Signal Handling**: The runner intercepts termination signals. Upon receiving `SIGTERM` (triggered by stop or suspend operations), `stopCommand` broadcasts the signal to the process group, waits for a bounded grace period (`stopGracePeriod = 10 * time.Second`), and forcefully escalates to `SIGKILL` if necessary [docs/runner.md:54, runner/runner.go:51-54,170-182].
- **Post-Exit Persistence**: When the task command finishes, the runner logs its exit status and continues serving the metadata server until the context is cancelled, keeping the sandbox inspectable for tooling like `ax ssh` [docs/runner.md:52, runner/runner.go:170-178].

Sources: `docs/runner.md:50-54`, `runner/runner.go:51-54,145-181`

---

## 6. Outbound TLS and Credentials

To ensure outbound requests through the egress gateway succeed, the runner configures specific environment variables unless overridden by the task's `spec.env`:
- **CA Bundles**: Points `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `REQUESTS_CA_BUNDLE`, `NODE_EXTRA_CA_CERTS`, and `GIT_SSL_CAINFO` at `/run/ate/egress-trust-bundle/trust-bundle.pem` when present [docs/runner.md:48, docs/sandbox.md:55, runner/env.go:26-28,75-79].
- **Git Credentials**: Sets `GIT_TERMINAL_PROMPT=0` and links `GIT_ASKPASS` to a helper (`git-askpass`) that returns a placeholder credential (`ax-placeholder`) for gateway interception [docs/sandbox.md:56, runner/env.go:34-42,71-74].

Sources: `docs/runner.md:48`, `docs/sandbox.md:49-59`, `runner/env.go:26-86`

---

## 7. Implementation (`cmd/ax-task-runner` & `runner/`)

The runner implementation is divided into several modular packages:
- `cmd/ax-task-runner/main.go`: Thin wrapper parsing flags (`--port`, `--metadata-port`, `--task-file`, `--workspace-file`), loading YAML specs via `runner.LoadSpec`, and invoking `runner.Run`.
- `runner/runner.go`: Implements the core lifecycle state machine (`Run`), metadata server initialization, environment setup, workspace bootstrapping, and process supervision [runner/runner.go:15-181].
- `runner/env.go`: Manages environment injection defaults (`setDefaultEnv`), CA bundle detection, and git credential askpass wiring (`linkGitAskpass`, `init`) [runner/env.go:15-86].
- `runner/spec.go`: Implements lenient YAML decoding (`LoadSpec`) using `v1alpha1.UnmarshalYAMLLenient` to ensure unknown fields from newer control planes are safely ignored [runner/spec.go:16-55].

Sources: `runner/runner.go:15-181`, `runner/env.go:15-86`, `runner/spec.go:16-55`

---

# Page: Workspace Preparation & Bootstrap

# Workspace Preparation & Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/workspace/command_test.go](internal/workspace/command_test.go)
- [internal/workspace/git.go](internal/workspace/git.go)
- [internal/workspace/setup.go](internal/workspace/setup.go)
- [internal/workspace/setup_test.go](internal/workspace/setup_test.go)

</details>



## Purpose and Scope

This page details the internal mechanisms responsible for materializing agent workspaces and preparing the filesystem within the AX task runtime. Specifically, it covers components in the `internal/workspace` package (`setup.go`, `git.go`) which handle declarative Git repository cloning, static file placement, Model Context Protocol (MCP) configurations, skill path binding orders, setup command execution with timeouts, and deterministic idempotency across container lifecycle events like suspend and resume.

Sources: `[internal/workspace/setup.go:1-66]`, `[internal/workspace/git.go:31-75]()`

---

## Workspace Materialization & Binding Order

When a task initializes inside the container sandbox, the workspace preparation layer reads declarative specifications from `v1alpha1.Workspace` objects and populates the target directory. The orchestration ensures that repositories, static files, and skill paths are materialized deterministically.

### Setup Implementation and Flow

The main entry point for workspace preparation is `SetupWorkspace`, which accepts a context, a `v1alpha1.Workspace` spec, and a target path (defaulting to `/workspace`) [internal/workspace/setup.go:70-83](). It resolves the path to an absolute form [internal/workspace/setup.go:85-87](), creates the workspace and system state directories [internal/workspace/setup.go:90-95](), and checks for initialization markers [internal/workspace/setup.go:97-104]().

During a maiden run, `SetupWorkspace` executes the following sequence:
1. `cloneRepos` fetches and checks out declared Git repositories [internal/workspace/setup.go:119]().
2. `writeFiles` materializes any static files declared in the workspace spec [internal/workspace/setup.go:125]().
3. `setupSkills` configures the designated skill paths [internal/workspace/setup.go:129]().
4. `runSetupCommands` executes sequential setup commands under strict timeouts [internal/workspace/setup.go:135]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Workspace Manifest Spec"]
        A["GitRepos"]
        B["StaticFiles"]
        C["SkillsAndRegistries"]
        D["SetupCommands"]
    end

    subgraph CodeEntitySpace["internal/workspace Package"]
        E["workspace.SetupWorkspace"]
        F["workspace.cloneRepos"]
        G["workspace.writeFiles"]
        H["workspace.setupSkills"]
        I["workspace.runSetupCommands"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/workspace/setup.go:70-140]()`

### Repository Cloning and Destination Resolution

Repositories are cloned via `cloneRepos`, which iterates over the slice of `v1alpha1.GitRepo` specifications [internal/workspace/git.go:42-46](). For each repository, `cloneDestination` computes the target directory on disk [internal/workspace/git.go:49-55]() using the following rules:
- If `repo.Dir` is `.`, it targets the workspace root [internal/workspace/git.go:96-98]().
- If `repo.Dir` is an absolute path, it validates that it stays within the workspace root [internal/workspace/git.go:99-102]().
- Otherwise, the directory is derived from `repo.Name` or inferred from the repository URL via `RepoDirName` if the name is empty or a placeholder like `origin` [internal/workspace/git.go:83-95]().

Cloning operations employ a retry loop (`retry`) supporting configurable depth (`repo.Depth`), branch/tag/commit SHA resolution, and retry intervals [internal/workspace/git.go:63-69]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Git Repository Specification"]
        J["RepoURLAndRef"]
        K["CheckoutDepth"]
        L["TargetDirectory"]
    end

    subgraph CodeEntitySpace["internal/workspace Git Engine"]
        M["workspace.cloneRepos"]
        N["workspace.cloneDestination"]
        O["workspace.fetchRepo"]
        P["workspace.retry"]
    end

    J --> M
    K --> M
    L --> N
    M --> N
    M --> P
    P --> O

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/workspace/git.go:42-103]()`, `[internal/workspace/git.go:110-155]()`

---

## Idempotent Setup & State Management

To avoid redundant cloning and overwriting agent modifications during container restarts, pauses, or resumes, `SetupWorkspace` implements an idempotent control flow backed by marker files.

### State Directory and Marker Management

- **`AXDir` (`/ax`)**: A dedicated system state directory inside the container used for system logs and runtime markers. Tests override `AXDir` to isolate state from the user workspace [internal/workspace/setup.go:34-54]().
- **Marker Validation**: Setup checks for the existence of an initialization marker at `workspaceMarkerPath(targetPath)` [internal/workspace/setup.go:97-104](). If the marker is present and valid, setup skips initialization and returns `IsMaidenRun: false` [internal/workspace/setup.go:101-104](). Symbolic links at the marker path are explicitly rejected to prevent security vulnerabilities [internal/workspace/setup.go:98-100]().
- **Legacy Migration**: Markers created under older directory layouts in `AXDir` are safely migrated to the modern workspace structure [internal/workspace/setup.go:106-113]().
- **Error Resilience**: If a Git clone or command execution fails during a maiden run, errors are recorded in state logs (e.g., `git-error.log`), but the initialization marker is omitted [internal/workspace/setup.go:115-140](). This ensures that subsequent container starts automatically retry the failed operations [internal/workspace/setup_test.go:39-79]() [internal/workspace/setup_test.go:213-220]().

Sources: `[internal/workspace/setup.go:32-151]()`, `[internal/workspace/setup_test.go:31-79]()`

---

## Command Execution & Timeouts

Once files and repositories are materialized, `runSetupCommands` executes deterministic setup commands sequentially inside `targetPath` [internal/workspace/setup.go:185-190](). 

- **Timeouts**: Each command execution is bounded by `defaultSetupCommandTimeout` (5 minutes) to ensure that hung commands fail setup rather than leaving the workspace unready indefinitely [internal/workspace/setup.go:37-39]().
- **Error Propagation**: The first failing or timed-out command aborts setup and returns the captured output, omitting the initialization marker to force a retry on subsequent restarts [internal/workspace/setup.go:135-140]().

Sources: `[internal/workspace/setup.go:37-40]`, `[internal/workspace/setup.go:185-190]()`, `[internal/workspace/command_test.go:23-31]()`

---

# Page: Metadata Server & Guest Services

# Metadata Server & Guest Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ax/ssh_interrupt_test.go](cmd/ax/ssh_interrupt_test.go)
- [docs/networking.md](docs/networking.md)
- [internal/guest/client.go](internal/guest/client.go)
- [internal/guest/client_test.go](internal/guest/client_test.go)
- [internal/metadata/server.go](internal/metadata/server.go)
- [internal/metadata/server_test.go](internal/metadata/server_test.go)

</details>



This page details the implementation of the task runtime's internal metadata and guest services located in `internal/metadata` and `internal/guest`. Within the task sandbox, an HTTP/1.1 with h2c (HTTP/2 Cleartext) daemon runs on a designated port (typically port 80) to serve health checks, runtime context, and workspace definitions. Additionally, debug-gated Agent Substrate guest process and filesystem gRPC services are multiplexed onto the same port to power the `ax ssh` debugging workflow.

---

## 1. Metadata Server & HTTP/1.1 + h2c Daemon Architecture

Inside the task sandbox, the metadata server (`metadata.Server`) initializes an HTTP server configured to handle both standard HTTP/1.1 requests and HTTP/2 Cleartext (`h2c`) traffic [internal/metadata/server.go:33-118](). This dual-protocol capability allows the server to host probe and metadata endpoints over HTTP while simultaneously serving Agent Substrate gRPC services over unencrypted HTTP/2 [internal/metadata/server.go:103-109]().

The `Server` struct manages two separate listeners:
1. **Probe and Guest Listener**: Bound to all interfaces (e.g., `:80`), serving `/healthz`, `/readyz`, and multiplexed gRPC services when debugging is enabled [internal/metadata/server.go:34-45]().
2. **Metadata Listener**: Bound strictly to loopback (`127.0.0.1`), serving internal task and workspace introspection endpoints exclusively to local processes inside the container [internal/metadata/server.go:36-42, 125-128]().

### Core Endpoints

| Endpoint | Method | Bound Listener | Description |
| :--- | :--- | :--- | :--- |
| `/healthz` | GET | Probe (All Interfaces) | Liveness probe indicating the task runtime daemon is active [internal/metadata/server.go:99](). |
| `/readyz` | GET | Probe (All Interfaces) | Readiness probe confirming workspace preparation and bootstrapping are complete (returns `503` during initialization, `200` when ready) [internal/metadata/server.go:100](), [internal/metadata/server_test.go:80-99](). |
| `/metadata/v1alpha1/ax/task` | GET | Metadata (Loopback) | Returns the serialized YAML representation of the active `Task` resource [internal/metadata/server.go:122](), [internal/metadata/server_test.go:101-116](). |
| `/metadata/v1alpha1/ax/workspace` | GET | Metadata (Loopback) | Returns the bound `Workspace` as YAML (or `404` when none is bound) [internal/metadata/server.go:123](), [internal/metadata/server_test.go:118-130](). |

The environment variable `AX_METADATA_URL` points container processes to the local loopback metadata listener.

```mermaid
graph TD
    ContainerProcess["ContainerProcess"] -->|HTTP_GET| MetadataListener["metadata.Server_LoopbackListener"]
    MetadataListener -->|"/metadata/v1alpha1/ax/task"| TaskHandler["Server.handleTask"]
    MetadataListener -->|"/metadata/v1alpha1/ax/workspace"| WorkspaceHandler["Server.handleWorkspace"]
    
    ExternalClient["ExternalClient"] -->|HTTP_or_gRPC| ProbeListener["metadata.Server_ProbeListener"]
    ProbeListener -->|"/healthz_and_readyz"| ProbeHandler["Server.handleHealthz_and_handleReadyz"]
    ProbeListener -->|"h2c_gRPC_spec_debug_true"| GRPCServer["grpc.Server.ServeHTTP"]
```
Sources: [internal/metadata/server.go:33-132](), [internal/metadata/server_test.go:34-166]()

---

## 2. Debug-Gated Guest Process & Filesystem Services

When a `Task` is created with debugging enabled (`spec.debug: true`), the task server initializes Agent Substrate guest services via `guest.NewServer` [internal/metadata/server.go:76-93](). If `spec.debug` is false, guest gRPC services are disabled to secure the sandbox [internal/metadata/server.go:94-96]().

The `internal/guest` package provides a client wrapper (`guest.Client`) that communicates with these guest gRPC services [internal/guest/client.go:36-40]().

### Key Client Operations & Data Structures

* **`Dial(target string)`**: Connects to the guest daemon over insecure gRPC [internal/guest/client.go:43-45]().
* **`DialTarget(target string, targetActor string)`**: Connects to the guest daemon while injecting the `ate-target-actor` gRPC metadata header when routing requests through the `atenet-router` [internal/guest/client.go:49-51]().
* **`DialTargetTLS(...)`**: Configures TLS credentials and attaches unary/stream interceptors to inject `ate-target-actor` metadata headers [internal/guest/client.go:56-76]().
* **`Exec(ctx context.Context, opts ExecOptions) (int, error)`**: Starts a process via `ProcessServiceClient.StartProcess`, manages stdin piping (`forwardStdin`), forwards signals (`forwardSignals`), and streams stdout/stderr until process termination [internal/guest/client.go:115-185]().

```mermaid
graph TD
    Client["guest.Client"] -->|"StartProcess()"| ProcSvc["ateenvv1alpha.ProcessServiceClient"]
    ProcSvc -->|gRPC_Stream| GuestDaemon["AgentSubstrate_GuestDaemon"]
    Client -->|"forwardStdin()"| WriteInput["WriteProcessInput"]
    Client -->|"StreamProcessOutput()"| ReadOutput["StreamProcessOutput"]
```
Sources: [internal/guest/client.go:33-198](), [internal/guest/client_test.go:100-240]()

---

## 3. CLI Integration & `ax ssh` Workflow

The `ax ssh` command utilizes the `internal/guest` client to establish an interactive terminal session inside the target task container. 

When invoking `ax ssh`, the CLI resolves the target task, determines the worker IP or port-forward tunnel, and constructs a guest client with the appropriate `ate-target-actor` header [docs/networking.md:3-32](). Interrupt signals (`SIGINT`) are intercepted and escalated—a first `SIGINT` forwards the signal to the remote process, while a rapid second interrupt exits the local CLI session [cmd/ax/ssh_interrupt_test.go:23-51]().

```mermaid
graph TD
    CLI["cmd.ax_main"] -->|Resolves_Task_Endpoint| Tunnel["internal.tunnel"]
    Tunnel -->|Target_Endpoint| Dial["guest.DialTarget"]
    Dial -->|ProcessService_and_FileSystemService| GuestClient["guest.Client"]
    GuestClient -->|Interactive_Exec| Sandbox["TaskContainerSandbox"]
```
Sources: [internal/guest/client.go:47-75](), [cmd/ax/ssh_interrupt_test.go:23-66](), [docs/networking.md:3-32]()

---

# Page: Networking, Gateways & atenet Router

# Networking, Gateways & atenet Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/networking.md](docs/networking.md)
- [internal/apivalidation/gateway.go](internal/apivalidation/gateway.go)
- [internal/metadata/server.go](internal/metadata/server.go)
- [internal/metadata/server_test.go](internal/metadata/server_test.go)
- [internal/server/gateway.go](internal/server/gateway.go)
- [internal/tunnel/router_tls.go](internal/tunnel/router_tls.go)
- [internal/tunnel/router_tls_test.go](internal/tunnel/router_tls_test.go)
- [pkg/apis/v1alpha1/gateway.proto](pkg/apis/v1alpha1/gateway.proto)

</details>



This page details how network traffic reaches autonomous agent tasks in AX without creating individual Kubernetes `Service` objects for every task, how requests are routed through Agent Substrate's `atenet-router`, how mTLS dialing works with pod identity, and how outbound network access (egress) is governed using the `Gateway` resource and rule validation.

Sources: [docs/networking.md:1-32](), [pkg/apis/v1alpha1/gateway.proto:31-54]()

---

## 1. No Per-Task Services & atenet Router

To scale efficiently without introducing high control plane overhead or excessive etcd/Redis churn, AX deliberately avoids provisioning a Kubernetes `Service` and `Endpoints` object for each individual `Task`. 

Instead, all inbound traffic destined for sandbox tasks passes through a centralized high-performance proxy: Agent Substrate's **atenet router**, which corresponds to the `atenet-router` Service deployed within the `ate-system` Kubernetes namespace [docs/networking.md:1-6](). The router intercepts inbound requests, resolves the target actor to the specific worker node executing it, resumes the actor if it was suspended, and proxies the connection directly to the sandbox container [docs/networking.md:1-6]().

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        Client["External Client or In-Cluster Caller"]
        AtenetRouter["atenet-router Service"]
        WorkerNode["Worker Node Sandbox"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        MetadataServer["internal/metadata:NewServer"]
        GuestService["internal/guest:NewServer"]
        SubstratePkg["internal/substrate"]
    end

    Client -->|Sends HTTP/gRPC with Header| AtenetRouter
    AtenetRouter -->|Proxies to Worker IP| MetadataServer
    AtenetRouter -->|Proxies gRPC Traffic| GuestService
    SubstratePkg -->|Manages Actor State| AtenetRouter

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```

Sources: [docs/networking.md:1-6](), [internal/metadata/server.go:33-49]()

---

## 2. Request Routing via `ate-target-actor` Header

The `atenet-router` relies entirely on a single HTTP/gRPC header to determine routing destinations: `ate-target-actor` [docs/networking.md:3-6](). Application-level `Host` and `:authority` headers are left untouched, ensuring transparency for running workloads [docs/networking.md:3-6]().

The header value follows the format:
$$\text{atespace}/\text{task}$$

AX names every task's underlying actor after the task resource name itself [docs/networking.md:3-6](). For example, a task named `task123` inside the `default` atespace translates to the target actor string `default/task123` [docs/networking.md:3-6]().

Sources: [docs/networking.md:3-6]()

---

## 3. In-Cluster vs. Port-Forwarded Access Paths

Depending on where the caller originates, accessing a task sandbox requires either direct cluster DNS resolution or an active port-forward tunnel.

### In-Cluster Access
Services running inside the same Kubernetes cluster query the router using its cluster DNS name, appending the `ate-target-actor` header to identify the recipient [docs/networking.md:7-14]().

```bash
curl -H "ate-target-actor: default/task123" \
  http://atenet-router.ate-system.svc.cluster.local/readyz
```

### Port-Forwarded Access
When operating from a developer's local machine, operators port-forward the `atenet-router` service locally before executing HTTP requests or debugging commands [docs/networking.md:16-23]().

```bash
kubectl -n ate-system port-forward svc/atenet-router 8001:80
curl -H "ate-target-actor: default/task123" http://localhost:8001/readyz
```

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        DevMachine["Developer Local Machine"]
        KubectlPF["kubectl port-forward"]
        LocalRouter["Localhost Proxy Port 8001"]
        ClusterRouter["atenet-router in ate-system"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        EnsureURL["internal/tunnel:EnsureServerURL"]
        ClientMain["cmd/ax/main.go:main"]
        TunnelMgr["internal/tunnel"]
    end

    DevMachine -->|Executes Command| ClientMain
    ClientMain -->|Ensures Tunnel| EnsureURL
    EnsureURL -->|Spawns| TunnelMgr
    TunnelMgr -->|Runs| KubectlPF
    KubectlPF -->|Forwards to| ClusterRouter
    LocalRouter -->|Targets| ClusterRouter

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```

Sources: [docs/networking.md:7-23](), [internal/tunnel/]()

---

## 4. mTLS Router Dialing & Pod Identity

To establish secure mutual TLS (mTLS) connections with the `atenet-router`, client components utilize cryptographic tooling implemented in `internal/tunnel/router_tls.go` [internal/tunnel/router_tls.go:56-106](). 

The `RouterTLSConfig` function automates the retrieval of trust roots and short-lived client certificates:
1. **Trust Bundle Resolution:** It fetches the router's serving CA certificate bundle from the live `servicedns` `ClusterTrustBundle` using `serviceDNSTrustPool` [internal/tunnel/router_tls.go:70-73,187-210]().
2. **Client Certificate Issuance:** It requests a short-lived client certificate from the `podidentity` signer for the specified namespace and service account via `requestPodIdentityCert` [internal/tunnel/router_tls.go:75-78]().
3. **Caching:** Issued TLS configurations and credentials are cached locally under `AX_HOME` to minimize API server overhead, respecting certificate expiration margins (`routerCertExpiry`) [internal/tunnel/router_tls.go:88-98,108-115]() and validation checks [internal/tunnel/router_tls_test.go:57-96]().

Sources: [internal/tunnel/router_tls.go:40-106](), [internal/tunnel/router_tls_test.go:57-96]()

---

## 5. gRPC Metadata Routing into Sandboxes

When communicating with tasks over gRPC (such as when `ax ssh` connects to Agent Substrate guest services), the routing header is embedded directly into the outgoing gRPC context as metadata using lowercase keys [docs/networking.md:25-32]().

```go
ctx = metadata.AppendToOutgoingContext(ctx, "ate-target-actor", "default/task123")
resp, err := client.SomeMethod(ctx, req)
```

Inside the sandbox, port 80 accepts HTTP/1.1 and `h2c` traffic, serving liveness/readiness probes (`/healthz`, `/readyz`) as well as debug-gated gRPC guest services when `spec.debug: true` is configured [internal/metadata/server.go:33-117]().

Sources: [docs/networking.md:25-32](), [internal/metadata/server.go:33-117]()

---

## 6. Egress Control & Gateway Resource

Outbound network traffic from sandbox tasks is strictly controlled via `Gateway` resources (`ax.io/v1alpha1`) [pkg/apis/v1alpha1/gateway.proto:31-54](). A `Gateway` acts as a reusable top-level connectivity wrapper that defines outbound allowlist rules imported directly from Agent Substrate's `ateapi.v1` (`EgressRule`) [pkg/apis/v1alpha1/gateway.proto:31-54]().

### Gateway Rules & Kinds
Each egress rule in `GatewaySpec` must specify exactly one rule type [internal/apivalidation/gateway.go:36-41]():
- `http`: HTTP traffic allowlist.
- `https`: HTTPS traffic allowlist, supporting credential injection via `effects.replaceHeaders`.
- `tlsPassthrough`: TCP-level TLS passthrough, which requires explicit port configuration (`ports.all` or `ports.numbers`) [internal/apivalidation/gateway.go:55-58]().

### Credential Injection and Security Restrictions
When using `replaceHeaders` to inject credentials (such as API keys or tokens) into requests:
- `replaceHeaders` is strictly disallowed on plain `http` rules because credentials would be transmitted in cleartext [internal/apivalidation/gateway.go:43-46]().
- Wildcard hostnames (e.g. `*.example.com`) are prohibited when `replaceHeaders` is active; each target host must be named explicitly to avoid unintended credential leakage [internal/apivalidation/gateway.go:51-53]().
- Denied hostnames include `*` (matches cluster-internal hosts), raw IP addresses, and `localhost` derivatives [internal/apivalidation/gateway.go:80-90]().

### One-Time Copy Semantics
When a `Task` references a `Gateway` via `GatewayRef`, the egress rules defined in the `Gateway` are copied one-time into the bound task actor's `EgressPolicy` during task creation [pkg/apis/v1alpha1/gateway.proto:42-46](). Subsequent modifications or deletions of the `Gateway` resource have no effect on already running task actors [pkg/apis/v1alpha1/gateway.proto:45-46]().

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        UserManifest["Gateway YAML Manifest"]
        APIServer["ax-server Gateway API"]
        TaskActor["Task Actor EgressPolicy"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        ValGateway["internal/apivalidation:ValidateGateway"]
        SaveGateway["internal/server:saveGateway"]
        StoreGateway["store.Store:SaveGateway"]
    end

    UserManifest -->|POST / PUT Request| APIServer
    APIServer -->|Validates rules| ValGateway
    ValGateway -->|Checks http/https/tlsPassthrough| SaveGateway
    SaveGateway -->|Persists in store| StoreGateway
    StoreGateway -->|One-time copy at task creation| TaskActor

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```

Sources: [pkg/apis/v1alpha1/gateway.proto:31-54](), [internal/apivalidation/gateway.go:32-61](), [internal/server/gateway.go:58-110]()

---

# Page: Custom Runners: claude-code-runner

# Custom Runners: claude-code-runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.claude-code](Dockerfile.claude-code)
- [cmd/runners/claude-code-runner/config.go](cmd/runners/claude-code-runner/config.go)
- [cmd/runners/claude-code-runner/config_test.go](cmd/runners/claude-code-runner/config_test.go)
- [cmd/runners/claude-code-runner/main.go](cmd/runners/claude-code-runner/main.go)
- [examples/claude-code/README.md](examples/claude-code/README.md)
- [examples/claude-code/task.yaml](examples/claude-code/task.yaml)

</details>



This page details the implementation, configuration parsing, main loop, image build process (`Dockerfile.claude-code`), and task manifests for wrapping third-party agent workloads using `claude-code-runner` under the AX runner contract.

---

## Purpose and Scope

The `claude-code-runner` package (`cmd/runners/claude-code-runner`) provides a custom runner implementation that executes [Claude Code](https://claude.com/claude-code) headlessly inside an AX task sandbox [examples/claude-code/README.md:1-5](). 

It embeds the standard `runner` library (`github.com/google/ax/runner`), allowing it to inherit all base container capabilities—such as workspace preparation, metadata services, probes, and process supervision—while translating high-level declarative `spec.config` definitions into direct CLI arguments for the `claude` binary [cmd/runners/claude-code-runner/main.go:24-26, examples/claude-code/README.md:3]().

Sources: [cmd/runners/claude-code-runner/main.go:24-38](), [examples/claude-code/README.md:1-5]()

---

## Architecture & Data Flow

When a `Task` leaves `spec.command` empty and populates `spec.config`, the runner interceptor parses the configuration and constructs a headless invocation of Claude Code (`claude --print`) paired with the Model Context Protocol (MCP) servers defined in the associated `Workspace` resource [cmd/runners/claude-code-runner/config.go:64-100, examples/claude-code/README.md:3]().

Diagram: Architecture and Data Flow from Natural Language Manifests to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskManifest["Task Manifest (spec.config)"] -->|Declares| PromptAndFlags["Prompt & camelCase Flags"]
        WorkspaceManifest["Workspace Manifest (spec.mcp)"] -->|Declares| MCPServers["Static & Registry MCP Servers"]
    end

    subgraph "Code Entity Space"
        TaskManifest -->|Loaded via| Main["main.go / LoadSpec"]
        WorkspaceManifest -->|Loaded via| Main
        Main -->|Calls with Workspace & Task| WithClaudeCmd["config.go: withClaudeCommand"]
        WithClaudeCmd -->|Parses config via| ClaudeArgs["config.go: claudeArgs"]
        ClaudeArgs -->|Converts camelCase keys| FlagName["config.go: flagName"]
        ClaudeArgs -->|Builds mcpServers config| MCPServersConv["config.go: mcpServers"]
        ClaudeArgs -->|Produces []string CLI args| RunnerRun["runner.Run() / runner.go"]
    end

    RunnerRun -->|Executes /usr/local/bin/ax-task-runner| Process["PID 1 Supervision & Sandbox Execution"]

    style TaskManifest fill:#fff,stroke:#333,stroke-width:2px
    style WorkspaceManifest fill:#fff,stroke:#333,stroke-width:2px
    style Main fill:#fff,stroke:#333,stroke-width:1px
    style WithClaudeCmd fill:#fff,stroke:#333,stroke-width:1px
    style ClaudeArgs fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [cmd/runners/claude-code-runner/config.go:43-193](), [cmd/runners/claude-code-runner/main.go:43-82](), [examples/claude-code/README.md:1-4]()

---

## Configuration Parsing & `spec.config` Translation

The core translation logic resides in `cmd/runners/claude-code-runner/config.go`. It enforces strict camelCase mapping rules where configuration keys map directly to Claude CLI flags [cmd/runners/claude-code-runner/config.go:36-54](). Tested extensively in `cmd/runners/claude-code-runner/config_test.go` [cmd/runners/claude-code-runner/config_test.go:37-62]().

### Key Transformation Rules
1. **Prompt Handling**: The `prompt` key (`promptKey`) in `spec.config` is mandatory and treated as the positional argument for `claude --print [options] [prompt]` [cmd/runners/claude-code-runner/config.go:32-34, 64-69]().
2. **Flag Formatting**: Keys matching `configKey` regular expression (`^[a-z][a-z0-9]*([A-Z][a-z0-9]+)*$`) are converted from camelCase to kebab-case flags prefixed by `--` (e.g., `maxTurns` becomes `--max-turns`) [cmd/runners/claude-code-runner/config.go:36-54]().
3. **Value Type Mapping**:
   * **Strings/Numbers**: Emitted as `--key=value` [cmd/runners/claude-code-runner/config.go:129-135]().
   * **Booleans (`true`)**: Emitted as a standalone flag `--key` [cmd/runners/claude-code-runner/config.go:107-111]().
   * **Booleans (`false`)**: Omitted entirely [cmd/runners/claude-code-runner/config.go:107-111]().
   * **Lists**: Repeated as `--key=value` per element (restricted to strings/numbers) [cmd/runners/claude-code-runner/config.go:118-127]().
   * **Objects**: Serialized directly as JSON strings (e.g., `--settings={...}`) [cmd/runners/claude-code-runner/config.go:112-117]().

Diagram: Flag Value Mapping Process in claudeArgs
```mermaid
graph TD
    ConfigMap["structpb.Struct (spec.config)"] --> CheckKey{"Key == prompt?"}
    CheckKey -->|Yes| ExtractPrompt["Validate Non-Empty String"]
    CheckKey -->|No| ValidateKey["Validate camelCase via configKey regex"]
    ValidateKey --> ConvertFlag["flagName(k): maxTurns -> --max-turns"]
    ConvertFlag --> InspectType{"Value Type?"}
    
    InspectType -->|Bool true| EmitStandalone["--key"]
    InspectType -->|Bool false| Omit["Omit Flag"]
    InspectType -->|String/Number| EmitScalar["--key=value"]
    InspectType -->|ListValue| EmitRepeated["--key=v1 \n --key=v2"]
    InspectType -->|StructValue| EmitJSON["--key=JSON_STRING"]

    style ConfigMap fill:#fff,stroke:#333,stroke-width:1px
    style InspectType fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [cmd/runners/claude-code-runner/config.go:36-146](), [cmd/runners/claude-code-runner/config_test.go:37-142]()

---

## Workspace MCP Server Integration

MCP servers declared on the bound `Workspace` (`spec.mcp.servers` and `spec.mcp.registries`) are compiled into a JSON configuration object and injected via the `--mcp-config` flag [cmd/runners/claude-code-runner/config.go:90-96, 148-175]().

```go
// mcpServers converts Workspace MCP configurations into Claude Code's expected structure.
func mcpServers(mcp *v1alpha1.MCPConfig) map[string]any { ... }
```

* **HTTP Servers**: Mapped to `{"type": "http", "url": srv.GetEndpoint()}` [cmd/runners/claude-code-runner/config.go:166-167]().
* **Stdio Servers**: Mapped to `{"type": "stdio", "command": srv.GetCommand(), "args": srv.GetArgs()}` [cmd/runners/claude-code-runner/config.go:168-169]().
* **Collisions**: Static workspace servers take precedence over registry servers. Unnamed or duplicate-named servers are safely dropped with a warning log [cmd/runners/claude-code-runner/config.go:160-164]().

Sources: [cmd/runners/claude-code-runner/config.go:148-175]()

---

## Main Loop & Execution Sequence

The `main` entrypoint (`cmd/runners/claude-code-runner/main.go`) initializes runner configurations, loads optional local task/workspace override files or falls back to the standard `AX_TASK_YAML` and `AX_WORKSPACE_YAML` environment variables, and hands control over to the shared `runner` framework [cmd/runners/claude-code-runner/main.go:43-82]().

Diagram: Main Execution Flow for claude-code-runner
```mermaid
sequenceDiagram
    participant Main as main.go / main()
    participant Loader as runner.LoadSpec
    participant Config as config.go / withClaudeCommand
    participant Framework as github.com/google/ax/runner

    Main->>Loader: Load Workspace YAML (wsFile or AX_WORKSPACE_YAML)
    Loader-->Main: v1alpha1.Workspace
    Main->>Loader: Load Task YAML (taskFile or AX_TASK_YAML)
    Loader-->Main: v1alpha1.Task
    
    alt Task has empty spec.command and valid spec.config
        Main->>Config: withClaudeCommand(&task, ws)
        Config->>Config: claudeArgs(spec.config, ws.mcp)
        Config-->>Main: Modified Task with generated spec.command
    end

    Main->>Framework: runner.Run(ctx, cfg)
    Note over Framework: Sets up workspace, background probes,<br/>metadata server, and supervises PID 1 execution.
```

Sources: [cmd/runners/claude-code-runner/main.go:43-82](), [cmd/runners/claude-code-runner/config.go:177-193]()

---

## Container Image Build (`Dockerfile.claude-code`)

The specialized container image extends the baseline `ax-task-runner` image, installs the Claude Code standalone binary, and replaces the runner binary at `/usr/local/bin/ax-task-runner` [Dockerfile.claude-code:15-62]().

### Build and Configuration Details
* **Base Image**: Uses a pinned `ax-task-runner` reference by default (`ARG BASE_IMAGE`) [Dockerfile.claude-code:37]().
* **Standalone Installation**: Downloads and installs Claude Code via `https://claude.ai/install.sh`, eliminating any Node.js runtime dependency in the container image [Dockerfile.claude-code:40-49]().
* **Sandbox Security Enforcement**: Sets `IS_SANDBOX=1` as an environment variable, which permits Claude Code to accept `--dangerously-skip-permissions` when running with root privileges inside the container sandbox [Dockerfile.claude-code:51-56]().
* **Runner Placement**: Copies the cross-compiled `claude-code-runner` binary into `/usr/local/bin/ax-task-runner` [Dockerfile.claude-code:58-60]().

```dockerfile
# Snippet from Dockerfile.claude-code
ARG BASE_IMAGE=gcr.io/ax-substrate/ate-images/ax-task-runner@sha256:3a0dea6ad8b55278685db58aca6e37dc4ba04056831d45bef3aaeafdca43cac6
FROM ${BASE_IMAGE}

ARG CLAUDE_CODE_VERSION=latest
RUN curl -fsSL https://claude.ai/install.sh | bash -s -- "${CLAUDE_CODE_VERSION}" \
    && ln -s /root/.local/bin/claude /usr/local/bin/claude \
    && claude --version

ENV IS_SANDBOX=1 \
    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    DISABLE_AUTOUPDATER=1

ARG TARGETARCH=amd64
COPY bin/linux_${TARGETARCH}/claude-code-runner /usr/local/bin/ax-task-runner
ENTRYPOINT ["/usr/local/bin/ax-task-runner"]
```

Sources: [Dockerfile.claude-code:1-62]()

---

## Example Manifest (`examples/claude-code/task.yaml`)

The example configuration manifests showcase how a `Workspace` clones a target repository while injecting a project guidance file (`CLAUDE.md`), and how a `Task` delegates its prompt and flags to `claude-code-runner` [examples/claude-code/task.yaml:41-103]().

```yaml
apiVersion: ax.io/v1alpha1
kind: Workspace
metadata:
  name: itsdangerous
  atespace: default
spec:
  git:
    - name: origin
      repo: "https://github.com/pallets/itsdangerous.git"
      ref: "main"
  files:
    - path: "CLAUDE.md"
      content: |
        # Working in this repo
        - Pure-Python library. Install with `pip install -e . pytest`, test with `pytest`.
---
apiVersion: ax.io/v1alpha1
kind: Task
metadata:
  name: claude-code
  atespace: default
spec:
  image: "gcr.io/ax-images/ax-images@sha256:REPLACE_WITH_PUSHED_DIGEST"
  config:
    prompt: |
      Read the repository, install it with its test dependencies, and run the
      test suite. Fix any failing or flaky tests you find. Write a report
      to /workspace/claude-output.md.
    model: claude-opus-5-5
    maxTurns: 50
    dangerouslySkipPermissions: true
    settings:
      includeCoAuthoredBy: false
  env:
    - name: ANTHROPIC_API_KEY
      value: "${ANTHROPIC_API_KEY}"
  resources:
    limits:
      cpu: "2"
      memory: "4Gi"
  workspace:
    name: itsdangerous
  debug: true
```

Sources: [examples/claude-code/task.yaml:41-103](), [examples/claude-code/README.md:1-125]()

---

## Sources
* `cmd/runners/claude-code-runner/config.go` [cmd/runners/claude-code-runner/config.go:1-193]()
* `cmd/runners/claude-code-runner/config_test.go` [cmd/runners/claude-code-runner/config_test.go:1-175]()
* `cmd/runners/claude-code-runner/main.go` [cmd/runners/claude-code-runner/main.go:1-87]()
* `Dockerfile.claude-code` [Dockerfile.claude-code:1-62]()
* `examples/claude-code/README.md` [examples/claude-code/README.md:1-125]()
* `examples/claude-code/task.yaml` [examples/claude-code/task.yaml:1-103]()

---

# Page: Build, Deployment & CI

# Build, Deployment & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-binaries.yml](.github/workflows/check-binaries.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.golangci.yaml](.golangci.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [hack/tools/golangci-lint/go.mod](hack/tools/golangci-lint/go.mod)
- [hack/tools/golangci-lint/go.sum](hack/tools/golangci-lint/go.sum)

</details>



## Purpose and Scope

This page provides a high-level overview of how the AX control plane and worker components are built, containerized, deployed to Kubernetes, validated via continuous integration, and documented for automated agents. AX relies on standard Go tooling, container runtimes (`podman` or `docker`), Makefiles, and Kubernetes manifests [Makefile:1-39](), [CONTRIBUTING.md:36-41]().

For comprehensive details on each sub-topic, refer to the child pages:
- [Makefile, Codegen & Container Images](#6.1) — Makefile targets, container CLI detection, cross-compilation, digest extraction, `Dockerfile.server`, and `Dockerfile.task-runner`.
- [Kubernetes Deployment Manifests](#6.2) — Manifests in `deploy/`, `ax-system` namespace, image substitution, and environment configurations.
- [Unit & Integration Testing](#6.3) — Test organization (`server_test.go`, mock servers, postgres store tests, `make test`).
- [End-to-End Tests on Kind](#6.4) — `test/e2e` suite, `hack/` provisioning scripts, harnesses, and runner images.
- [CI Workflows, Rulesets & Contributing](#6.5) — GitHub Actions workflows (`go.yml`, `check-binaries.yml`), `CONTRIBUTING.md`, golangci-lint config, and licensing.
- [Agent Skills & AGENTS.md](#6.6) — Agent-facing documentation conventions, `AGENTS.md`, and skill symlinks (`.gemini/`, `.claude/`, `.agents/`).

Sources: [Makefile:1-39](), [CONTRIBUTING.md:36-41]()

---

## 6.1. Makefile, Codegen & Container Images

The build and packaging mechanics of AX are centralized in the root `Makefile`. It defines targets for compiling local binaries (`cmd/ax`, `cmd/ax-server`), cross-compiling isolated runners (`cmd/ax-task-runner`), detecting container CLI tools (`podman` or `docker`), and extracting container image digests for reliable orchestration [Makefile:38-73](), [Makefile:87-103]().

```mermaid
title "Build System Code Entities"
graph TD
    subgraph "Makefile Targets"
        TargetBuild["make build"]
        TargetImages["make images"]
    end
    subgraph "Go Packages & Binaries"
        CmdAx["cmd/ax"]
        CmdServer["cmd/ax-server"]
        CmdRunner["cmd/ax-task-runner"]
    end
    subgraph "Container Artifacts"
        DockerServer["Dockerfile.server"]
        DockerRunner["Dockerfile.task-runner"]
        DigestFiles["bin/*.digest"]
    end

    TargetBuild -->|compiles| CmdAx
    TargetBuild -->|compiles| CmdServer
    TargetImages -->|cross-compiles| CmdRunner
    TargetImages -->|uses| DockerServer
    TargetImages -->|uses| DockerRunner
    DockerServer -->|generates digest| DigestFiles
```
Sources: [Makefile:38-103]()

For details on Makefile targets, cross-compilation with `CGO_ENABLED=0`, environment variables like `AX_IMAGE_REPO`, and buf-based protobuf generation, see [Makefile, Codegen & Container Images](#6.1).

---

## 6.2. Kubernetes Deployment Manifests

AX components are deployed into the `ax-system` Kubernetes namespace [Makefile:124-126](). The deployment configuration utilizes raw manifests in the `deploy/` directory, including `postgres.yaml` (StatefulSet and `ax-postgres` secret configuration) and `ax-server.yaml` [Makefile:128-143]().

For details on manifest structures, secret management, image tag substitution, and component configurations, see [Kubernetes Deployment Manifests](#6.2).

Sources: [Makefile:124-143]()

---

## 6.3. Unit & Integration Testing

Validation of the codebase relies on Go unit and integration tests [CONTRIBUTING.md:63-75](). Test execution covers loopback gRPC server semantics (`server_test.go`), reconciler logic with mock control servers, and PostgreSQL store implementations [CONTRIBUTING.md:63-75](), [.github/workflows/go.yml:60-69]().

For deeper insights into test organization, mock structures, and running tests via `make test`, see [Unit & Integration Testing](#6.3).

Sources: [CONTRIBUTING.md:63-75](), [.github/workflows/go.yml:60-69]()

---

## 6.4. End-to-End Tests on Kind

End-to-end validation utilizes a local Kind cluster provisioned via scripts in `hack/` (such as `setup-e2e-kind.sh`) [Makefile:44](). The `test/e2e` suite runs scenario-based validations against a live Substrate environment and dedicated runner images (`Dockerfile.task-runner.e2e`) [Makefile:44]().

For details on cluster provisioning, harness execution, and cleanup scripts, see [End-to-End Tests on Kind](#6.4).

Sources: [Makefile:44]()

---

## 6.5. CI Workflows, Rulesets & Contributing

Continuous integration is enforced via GitHub Actions workflows (`go.yml` for build and test validation, and `check-binaries.yml` to prevent accidental binary commits) [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](). Contribution standards, CLA requirements, and local development loops are documented in `CONTRIBUTING.md` [CONTRIBUTING.md:1-133](), alongside linter configs in `.golangci.yaml` [.golangci.yaml:1-23]().

```mermaid
title "Testing and CI Workflows Code Entities"
graph TD
    subgraph "CI Workflows"
        GoWorkflow[".github/workflows/go.yml"]
        CheckBinaries[".github/workflows/check-binaries.yml"]
    end
    subgraph "Verification Actions"
        GoTest["go test -v ./..."]
        TidyCheck["make verify"]
        BinaryCheck["git diff --numstat"]
    end

    GoWorkflow -->|executes| GoTest
    GoWorkflow -->|enforces| TidyCheck
    CheckBinaries -->|detects binaries| BinaryCheck
```
Sources: [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](), [CONTRIBUTING.md:1-133](), [.golangci.yaml:1-23]()

For instructions on contributing, setting up your local environment, and reporting security issues, see [CI Workflows, Rulesets & Contributing](#6.5).

---

## 6.6. Agent Skills & AGENTS.md

The repository includes native agent-facing documentation and executable skills to guide coding agents working within the codebase. This encompasses conventions defined in `AGENTS.md`, task execution skills under `skills/substrate` and `skills/sync-contract`, and corresponding symlinks (`.gemini/`, `.claude/`, `.agents/`).

For details on agent conventions and available skills, see [Agent Skills & AGENTS.md](#6.6).

Sources: [CONTRIBUTING.md:1-133]()

---

# Page: Makefile, Codegen & Container Images

# Makefile, Codegen & Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.task-runner](Dockerfile.task-runner)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [buf.gen.yaml](buf.gen.yaml)
- [buf.yaml](buf.yaml)
- [docs/development.md](docs/development.md)
- [hack/tools/buf/go.mod](hack/tools/buf/go.mod)
- [hack/tools/buf/go.sum](hack/tools/buf/go.sum)

</details>



## Purpose and Scope

This page documents the build, code generation, containerization, and deployment infrastructure defined in the `google/ax` repository. It covers the complete suite of `Makefile` automation targets (`build`, `install`, `images`, `deploy*`, `generate`, `verify`, `test`, `test-e2e`, `clean`) [Makefile:41-45](), container CLI detection logic prioritizing `podman` over `docker` [Makefile:38-40](), cross-compilation with `CGO_ENABLED=0` for Linux architectures [Makefile:70-76](), digest extraction macros (`push_image`) [Makefile:93-103](), environment variables like `AX_IMAGE_REPO` and `AX_DEFAULT_TASK_IMAGE` [Makefile:19-32](), `buf`-based protobuf code generation (`buf.yaml`, `buf.gen.yaml`, and `hack/tools/buf`) [buf.yaml:1-34](), [buf.gen.yaml:1-23](), [hack/tools/buf/go.mod:1-97](), and container image definitions (`Dockerfile.server` and `Dockerfile.task-runner`) [Dockerfile.server:1-22](), [Dockerfile.task-runner:1-29]().

---

## 1. Makefile Targets & Orchestration

The `Makefile` serves as the central orchestration interface for local development, compilation, protobuf stub generation, container image building, and Kubernetes deployments [Makefile:1-198]().

### Comprehensive Target Reference

*   `build`: Compiles the local control plane and CLI binaries (`bin/ax` and `bin/ax-server`) with path stripping (`-trimpath`) and symbol/debug info stripping (`-ldflags="-s -w"`) [Makefile:51-56]().
*   `install`: Installs the `ax` CLI binary into `$(go env GOPATH)/bin` using `go install` with identical linker and optimization flags [Makefile:58-61]().
*   `generate`: Invokes the `buf` tool via tool-modfile execution (`go tool -modfile=hack/tools/buf/go.mod buf`) to compile protobuf definitions into Go client/server stubs according to `buf.yaml` and `buf.gen.yaml`.
*   `verify`: Runs linters and verification checks (such as `golangci-lint` via `hack/tools/golangci-lint`) to ensure code quality and formatting standards.
*   `test`: Executes unit and integration tests across the codebase (`go test -v ./...`), including mock Substrate gRPC servers and in-memory store tests [CONTRIBUTING.md:62-74]().
*   `test-e2e`: Provisions or runs end-to-end tests on a Kubernetes cluster with Agent Substrate installed.
*   `images`: Validates `AX_IMAGE_REPO`, detects the container CLI, cross-compiles `ax-server` and `ax-task-runner` for `linux/$(IMAGE_ARCH)` with `CGO_ENABLED=0`, builds container images using `Dockerfile.server` and `Dockerfile.task-runner`, and pushes them using `push_image` [Makefile:69-82]().
*   `deploy`: Deploys PostgreSQL (`deploy-postgres`) and the AX server (`deploy-server`) into the `ax-system` namespace [Makefile:125-142]().
*   `clean`: Removes local build artifacts, temporary directories, and cached binary outputs.

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["Makefile build target\nMakefile:51"] --> B["bin/ax\ncmd/ax"]
    A --> C["bin/ax-server\ncmd/ax-server"]
    D["Makefile generate target\nMakefile:41"] --> E["buf CLI\nbuf.yaml"]
    E --> F["Go protobuf stubs\nbuf.gen.yaml"]
    G["Makefile images target\nMakefile:69"] --> H["linux_amd64 binaries\nMakefile:74-76"]
    H --> F2["CONTAINER_CLI build\nDockerfile.server / Dockerfile.task-runner"]
    F2 --> I["push_image macro\nMakefile:93"]
    J["Makefile deploy target\nMakefile:125"] --> K["deploy-postgres\nMakefile:127"]
    J --> L["deploy-server\nMakefile:138"]
```
*Sources: [Makefile:41-143](), [CONTRIBUTING.md:62-74]()*

---

## 2. Container CLI Detection & Cross-Compilation

The build infrastructure dynamically resolves container tooling and performs zero-cgo cross-compilation for container execution on Linux nodes.

### Container CLI Detection

The `Makefile` inspects the host environment to choose between `podman` and `docker`, prioritizing `podman` [Makefile:38-40]():
```make
CONTAINER_CLI ?= $(shell command -v podman 2>/dev/null || command -v docker 2>/dev/null)
```
*[Makefile:39-40]()*

### Cross-Compilation Pipeline

When building container images via `make images`, Go binaries are explicitly cross-compiled for Linux to guarantee compatibility inside container rootfs environments, disabling CGO to ensure static linking [Makefile:70-76]():
```make
GOOS=linux GOARCH=$(IMAGE_ARCH) CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o bin/linux_$(IMAGE_ARCH)/ax-server ./cmd/ax-server
GOOS=linux GOARCH=$(IMAGE_ARCH) CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o bin/linux_$(IMAGE_ARCH)/ax-task-runner ./cmd/ax-task-runner
```
*[Makefile:75-76]()*

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["make images\nMakefile:69"] --> B["CONTAINER_CLI lookup\nMakefile:39"]
    B --> C["GOOS=linux GOARCH=amd64 CGO_ENABLED=0\nMakefile:75-76"]
    C --> D["bin/linux_amd64/ax-server & ax-task-runner\nMakefile:74"]
    D --> E["podman/docker build --platform linux/amd64\nMakefile:78-80"]
```
*Sources: [Makefile:38-80]()*

---

## 3. Container Images, Digests & Repositories

Agent Substrate requires container images pinned by cryptographic digest rather than mutable tags [Makefile:27-29](). The `Makefile` coordinates repository variables and digest recording [Makefile:17-32]().

### Key Configuration Variables

*   `AX_IMAGE_REPO`: Must be explicitly set (e.g., `AX_IMAGE_REPO=gcr.io/my-project`) to specify the target registry for `make images` and `make deploy` [Makefile:19-22]().
*   `AX_SERVER_IMAGE`: Resolves to `$(AX_IMAGE_REPO)/ax-server:$(IMAGE_TAG)` [Makefile:25]().
*   `AX_TASK_RUNNER_IMAGE`: Resolves to `$(AX_IMAGE_REPO)/ax-task-runner:$(IMAGE_TAG)` [Makefile:26]().
*   `AX_TASK_RUNNER_DIGEST`: Read from `bin/ax-task-runner.digest` if it exists [Makefile:30]().
*   `AX_DEFAULT_TASK_IMAGE`: Dynamically points to the digest-pinned image (`$(AX_IMAGE_REPO)/ax-task-runner@$(AX_TASK_RUNNER_DIGEST)`) when available, falling back to the tag-based image [Makefile:31]().

### Digest Extraction (`push_image`)

The `push_image` macro extracts immutable container digests after pushing [Makefile:93-103](). Under `podman`, it leverages `--digestfile bin/$(2).digest` [Makefile:95-96](); under `docker`, it pushes the image and queries `RepoDigests` via `image inspect` to extract the hash [Makefile:97-102]().

*Sources: [Makefile:17-103]()*

---

## 4. Protobuf Generation with Buf (`buf.yaml`, `buf.gen.yaml`, `hack/tools/buf`)

API contracts and gRPC services are defined using Protocol Buffers (`.proto` files under `pkg/apis`) and compiled using `buf` [buf.yaml:1-34](), [buf.gen.yaml:1-23]().

### Tooling Configuration (`hack/tools/buf`)

The project isolates `buf` dependencies inside `hack/tools/buf/go.mod` to ensure reproducible compilation toolchains without polluting the root module [hack/tools/buf/go.mod:1-97](). The `Makefile` invokes `buf` as a Go tool [Makefile:41]():
```make
BUF := go tool -modfile=hack/tools/buf/go.mod buf
```
*[Makefile:41]*

### Workspace Definition (`buf.yaml`)

The `buf.yaml` configuration defines the local protobuf module at root (`pkg/apis`) and external dependencies such as Agent Substrate (`go.ate.dev/substrate`) [buf.yaml:16-22](). It configures standard lint rules while exempting specific layout and naming conventions appropriate for the AX resource model [buf.yaml:23-30]():
```yaml
version: v2
modules:
  - path: .
    includes:
      - pkg/apis
  - path: .tmp/buf/substrate
    includes:
      - .tmp/buf/substrate/api/ateapi/v1
lint:
  use:
    - STANDARD
  except:
    - PACKAGE_DIRECTORY_MATCH
    - SERVICE_SUFFIX
    - RPC_RESPONSE_STANDARD_NAME
    - RPC_REQUEST_RESPONSE_UNIQUE
```
*[buf.yaml:15-30]()*

### Code Generation Plugin Config (`buf.gen.yaml`)

The `buf.gen.yaml` file defines how protobuf files are transpiled into Go bindings using `protoc-gen-go` and `protoc-gen-go-grpc` with source-relative paths [buf.gen.yaml:1-23]():
```yaml
version: v2
plugins:
  - local: ["go", "tool", "protoc-gen-go"]
    out: .
    opt: paths=source_relative
  - local: ["go", "tool", "protoc-gen-go-grpc"]
    out: .
    opt: paths=source_relative
```
*[buf.gen.yaml:16-23]()*

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["buf.yaml\nbuf.yaml:16"] --> B["pkg/apis\nbuf.yaml:19"]
    C["buf.gen.yaml\nbuf.gen.yaml:16"] --> D["protoc-gen-go\nbuf.gen.yaml:18"]
    C --> E["protoc-gen-go-grpc\nbuf.gen.yaml:21"]
    F["make generate\nMakefile:41"] --> A
    F --> C
    B --> F
    D --> G["Generated Go Bindings\n*.pb.go"]
    E --> G
```
*Sources: [buf.yaml:1-34](), [buf.gen.yaml:1-23](), [hack/tools/buf/go.mod:1-97]()*

---

## 5. Container Definitions (`Dockerfile.server` & `Dockerfile.task-runner`)

Container execution relies on two distinct Dockerfiles optimized for the control plane and sandbox task runner.

### `Dockerfile.server`

*   **Base Image**: `alpine:3.21` [Dockerfile.server:15]() for a lightweight control plane container.
*   **Dependencies**: Installs `ca-certificates` [Dockerfile.server:17]().
*   **Binary Packaging**: Copies the precompiled `ax-server` binary for the targeted architecture (`TARGETARCH`) to `/usr/local/bin/ax-server` [Dockerfile.server:19-20]().
*   **Entrypoint**: Executes `/usr/local/bin/ax-server` directly [Dockerfile.server:22]().

### `Dockerfile.task-runner`

*   **Base Image**: `python:3.12-slim` [Dockerfile.task-runner:15]() providing Python runtime support for agent workloads.
*   **Dependencies**: Installs `git`, `curl`, `ca-certificates`, `openssh-client`, `procps`, and `bash` via `apt-get` [Dockerfile.task-runner:17-24]().
*   **Binary Packaging**: Copies `ax-task-runner` to `/usr/local/bin/ax-task-runner` [Dockerfile.task-runner:26-27]().
*   **Entrypoint**: Executes `/usr/local/bin/ax-task-runner` [Dockerfile.task-runner:29]().

*Sources: [Dockerfile.server:1-22](), [Dockerfile.task-runner:1-30]*

---

# Page: Kubernetes Deployment Manifests

# Kubernetes Deployment Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [cmd/ax-server/main_test.go](cmd/ax-server/main_test.go)
- [deploy/ax-server.yaml](deploy/ax-server.yaml)
- [deploy/postgres.yaml](deploy/postgres.yaml)
- [internal/server/actor_status_test.go](internal/server/actor_status_test.go)
- [test/e2e/manifests/ax-server.yaml](test/e2e/manifests/ax-server.yaml)
- [test/e2e/manifests/postgres.yaml](test/e2e/manifests/postgres.yaml)

</details>



This page details the Kubernetes deployment manifests and infrastructure for AX, specifically covering the `ax-system` namespace, PostgreSQL storage (`deploy/postgres.yaml`), the API server and control plane (`deploy/ax-server.yaml`), container image building and substitution via the `Makefile`, and the expected runtime environment, volumes, and network security policies expected by each component.

## Namespace and Deployment Manifests

AX components run inside the dedicated `ax-system` Kubernetes namespace [deploy/ax-server.yaml:15-18](). The core infrastructure and control plane deployment manifests are located in the `deploy/` directory:
- `deploy/postgres.yaml`: Deploys a single-instance PostgreSQL `StatefulSet` (`ax-postgres`), a headless `Service`, and an ingress `NetworkPolicy` restricting database access exclusively to `ax-server` [deploy/postgres.yaml:20-126]().
- `deploy/ax-server.yaml`: Deploys the gRPC API server and in-process reconciler (`ax-server`) along with its supporting RBAC (`ServiceAccount`, `ClusterRole`, `ClusterRoleBinding`), `ConfigMap` for OpenTelemetry configuration, `Service`, and projected volumes for service token exchange, service DNS TLS certificates, and pod identity [deploy/ax-server.yaml:22-210]().

### Code-to-System Mapping: Deployment Components

The following diagram maps the deployment manifest files and infrastructure components to their corresponding source code entities and entrypoints in the codebase.

**Title: Kubernetes Manifest to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Kubernetes_Namespace_ax_system"
        POSTGRES[""deploy/postgres.yaml (StatefulSet)""]
        SERVER[""deploy/ax-server.yaml (Deployment)""]
        SA[""ServiceAccount ax-server""]
        NETPOL[""NetworkPolicy ax-postgres & ax-server""]
    end

    subgraph "Code_Entity_Space"
        STORE[""internal/store (PostgreSQL Store)""]
        AX_SERVER[""cmd/ax-server/main.go (NewServer)""]
        RECONCILER[""internal/controller (TaskReconciler)""]
    end

    POSTGRES -->|backs| STORE
    SERVER -->|runs| AX_SERVER
    AX_SERVER -->|contains| RECONCILER
    AX_SERVER -->|uses| STORE
    SA -->|grants| AX_SERVER
    NETPOL -->|protects| POSTGRES
```
Sources: [deploy/ax-server.yaml:22-210](), [deploy/postgres.yaml:20-126](), [Makefile:122-140]()

## Network Security Policies and Isolation

Security isolation between the control plane, database, and workload runner nodes is enforced via Kubernetes `NetworkPolicy` objects:
- **PostgreSQL Isolation**: The `ax-postgres` network policy allows inbound TCP traffic on port `5432` solely from pods labeled with `app.kubernetes.io/name: ax-server` [deploy/postgres.yaml:100-126]().
- **Server Ingress Isolation**: In E2E and hardened deployments, `ax-server` features a network policy that blocks worker pool pods (which execute sandboxed tasks) from making direct gRPC/HTTP calls to the control plane, preventing unauthenticated privilege escalation [test/e2e/manifests/ax-server.yaml:191-211]().

Sources: [deploy/postgres.yaml:100-126](), [test/e2e/manifests/ax-server.yaml:191-211]()

## Image Build and Deployment Pipeline

AX uses container build pipelines orchestrated via the `Makefile` [Makefile:66-79]() rather than direct `ko apply`. The deployment process cross-compiles binaries for Linux, builds container images using `podman` or `docker`, pushes them to `AX_IMAGE_REPO`, records image digests, and applies templated manifests using `sed` [Makefile:66-140]().

- The `images` target builds `ax-server` and `ax-task-runner` binaries and pushes images with digest files stored in `bin/` [Makefile:66-100]().
- The `deploy-server` target uses `sed` to substitute `${AX_SERVER_IMAGE}` and `${AX_DEFAULT_TASK_IMAGE}` in `deploy/ax-server.yaml` before piping the output into `kubectl apply` [Makefile:135-140]().

### Deployment and Rendering Data Flow

The following diagram illustrates how the `Makefile`, container tools, and `sed` substitution interact to render manifests, compile entrypoints, and deploy container images to the cluster.

**Title: Deployment Pipeline and Code Compilation Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DEPLOY[""Deploy Target (make deploy)""]
        SERVER_MANIFEST[""deploy/ax-server.yaml""]
        POSTGRES_MANIFEST[""deploy/postgres.yaml""]
    end

    subgraph "Code_Entity_Space"
        MAKEFILE[""Makefile:deploy-server / deploy-postgres""]
        SED_SUBST[""sed image substitution""]
        SERVER_SRC[""cmd/ax-server/main.go""]
        SERVER_IMPL[""internal/server/server.go""]
    end

    DEPLOY -->|invokes| MAKEFILE
    MAKEFILE -->|runs| SED_SUBST
    MAKEFILE -->|applies| POSTGRES_MANIFEST
    SERVER_MANIFEST -->|rendered by sed| SED_SUBST
    SED_SUBST -->|applies via kubectl| SERVER_SRC
    SERVER_SRC -->|initializes| SERVER_IMPL
```
Sources: [deploy/ax-server.yaml:70-91](), [Makefile:66-140]()

## Component Environment and Configuration

Each component deployed via the manifests expects specific environment configurations, command-line arguments, volume mounts, and underlying services:

- **PostgreSQL (`deploy/postgres.yaml`)**: Runs `postgres:17-alpine` with `POSTGRES_USER=ax`, `POSTGRES_DB=ax`, `PGDATA=/var/lib/postgresql/data/pgdata`, and a persistent volume claim (`ReadWriteOnce`, `10Gi`) [deploy/postgres.yaml:40-89]().
- **ax-server (`deploy/ax-server.yaml`)**: Configured with command-line flags and environment variables governing gRPC listening ports, PostgreSQL connectivity, and Agent Substrate integration [deploy/ax-server.yaml:88-134]():
  - `--addr=:8080`: Listening address for gRPC and health endpoints [deploy/ax-server.yaml:93]().
  - `--store=postgres://ax@ax-postgres.ax-system.svc.cluster.local:5432/ax?sslmode=disable`: PostgreSQL storage backend connection string [deploy/ax-server.yaml:94]().
  - `--substrate-endpoint=api.ate-system.svc.cluster.local:443`: Agent Substrate control plane endpoint [deploy/ax-server.yaml:95]().
  - `--substrate-authority=api.ate-system.svc`: Expected authority for Substrate gRPC calls [deploy/ax-server.yaml:96]().
  - `--substrate-token-file`, `--substrate-ca-file`: Authentication token and trust bundle paths for communicating with Agent Substrate [deploy/ax-server.yaml:97-98]().
  - `--template=default-template`, `--template-atespace=ax-system`: Default actor template configurations [deploy/ax-server.yaml:99-100]().
  - `PGPASSWORD`: Injected from the `ax-postgres` Kubernetes Secret [deploy/ax-server.yaml:121-125]().
  - `ATENET_ROUTER_ADDR`: Environment variable specifying the router address for sandbox networking [deploy/ax-server.yaml:126-127]().
  - `AX_DEFAULT_TASK_IMAGE`: Default task runner image digest configured via the `Makefile` [deploy/ax-server.yaml:128-129]().
  - **Projected Volumes**: Mounts service account tokens for Substrate API access (`ate-token`), cluster trust bundles for service DNS (`servicedns-ca`), and pod certificates for identity (`podidentity`) [deploy/ax-server.yaml:154-190]().

Sources: [deploy/ax-server.yaml:22-210](), [deploy/postgres.yaml:20-126](), [Makefile:122-140]()

---

# Page: Unit & Integration Testing

# Unit & Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/controller/reconciler_test.go](internal/controller/reconciler_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/memory/store_test.go](internal/store/memory/store_test.go)
- [internal/substrate/client_test.go](internal/substrate/client_test.go)
- [internal/substrate/substratetest/server.go](internal/substrate/substratetest/server.go)

</details>



## Purpose & Scope
This page details the testing architecture, organization, and execution methods for the AX codebase. It covers end-to-end server integration tests over loopback gRPC (`internal/server/server_test.go`), reconciler unit tests utilizing mock control servers (`internal/controller/reconciler_test.go` and `internal/substrate/substratetest`), PostgreSQL and memory store tests (`internal/store/memory/store_test.go`), workspace and runner unit tests, and how they are orchestrated via `make test`.

Sources: [internal/server/server_test.go:1-40](), [internal/controller/reconciler_test.go:1-35](), [internal/substrate/substratetest/server.go:1-35](), [internal/store/memory/store_test.go:1-25]()

---

## 1. Test Organization & Execution (`make test`)
AX organizes tests by package, separating isolated unit tests from loopback integration suites and persistent store tests. Running the entire test suite is handled by the root `Makefile` via `make test`, which invokes `go test -v ./...`. While memory-backed tests (`internal/store/memory/store_test.go`) run entirely in-process and fast, tests requiring external state (such as PostgreSQL instances or Kubernetes clusters) leverage conditional skip guards or dedicated environment variables (e.g., `$AX_TEST_POSTGRES_URL`).

Sources: [internal/store/memory/store_test.go:26-35]()

---

## 2. Server Integration Tests (`server_test.go`)
Control plane integration tests are centralized in `internal/server/server_test.go` [internal/server/server_test.go:1-40](). They validate the `server.Server` implementation by spinning up unencrypted HTTP/2 connections over loopback TCP sockets (`127.0.0.1:0`) [internal/server/server_test.go:66-88]().

*   `TestServerHealthzHTTP`: Validates that HTTP GET requests to `/healthz` on the multiplexed handler [internal/server/server.go]() return `200 OK` with the body `ok\n`, while other unhandled routes correctly yield `404 Not Found` [internal/server/server_test.go:42-64]().
*   `TestServerGRPC`: Establishes a gRPC client connection via `grpc.NewClient` pointing to the loopback listener [internal/server/server_test.go:66-92](). It exercises full CRUD lifecycle operations across all four custom resource kinds (`Workspace`, `Model`, `Gateway`, `Task`), verifying server-side object defaulting (atespace assignment, timestamps), task immutability constraints (`FailedPrecondition`), and task suspension/resumption workflows [internal/server/server_test.go:94-192]().

Title: "Loopback gRPC Integration Test Flow"
```mermaid
graph TD
    subgraph "Test Execution Space"
        T["TestServerGRPC"] -- "binds listener" --> LN["net.Listener"]
        LN -- "serves HTTP/2" --> HTTP["http.Server"]
        HTTP -- "multiplexes handler" --> SRV["server.NewServer"]
        T -- "dials via grpc.NewClient" --> CLI["v1alpha1.NewAXClient"]
    end

    subgraph "Code Entity Space"
        SRV --> MEM["memory.NewStore"]
        CLI -- "CreateTask/GetTask/UpdateWorkspace" --> SRV
    end
```
Sources: [internal/server/server_test.go:42-192]()

---

## 3. Controller Reconciler Tests & Mock Substrate
Task reconciler tests (`internal/controller/reconciler_test.go`) verify the behavior of `TaskReconciler` without requiring a real Kubernetes control plane or live Agent Substrate cluster [internal/controller/reconciler_test.go:15-35](). This is achieved using mock control implementations.

### `mockControlServer` and `substratetest`
*   `mockControlServer`: Implements `ateapipb.UnimplementedControlServer` to simulate Agent Substrate API responses for `CreateAtespace`, `CreateActorTemplate`, `CreateActor`, `ResumeActor`, `SuspendActor`, `RevertActor`, `DeleteActor`, and `GetActor` [internal/controller/reconciler_test.go:37-191](). It tracks call counts, handles simulated crash states (`crashedActor`), and injects custom error behaviors.
*   `substratetest.Server`: Provides a helper in-memory Agent Substrate control API that starts a test-scoped gRPC listener, automatically registers with `testing.TB.Cleanup`, and exposes a fully configured `*substrate.Client` for control plane controllers [internal/substrate/substratetest/server.go:48-95](). It allows tests to control worker IP assignments via `SetWorkerIP` and inject transient API failures using `SetErrors` [internal/substrate/substratetest/server.go:105-116]().

Title: "Reconciler Mock Substrate Architecture"
```mermaid
graph LR
    subgraph "Controller Unit Test Space"
        TR["TaskReconciler"] -- "calls methods" --> SC["substrate.Client"]
        SC -- "gRPC requests" --> TS["substratetest.Server"]
        TS -- "implements" --> CS["ateapipb.ControlServer"]
        CS --> MCS["mockControlServer"]
    end
```
Sources: [internal/controller/reconciler_test.go:37-191](), [internal/substrate/substratetest/server.go:48-116]()

---

## 4. Storage Store Tests (`store_test.go` & `memory/store_test.go`)
Persistent storage and in-memory fallback semantics are thoroughly tested across the codebase. For instance, `internal/store/memory/store_test.go` validates list pagination, sorting by name, negative offset clamping, and boundary handling for large limits (e.g., `math.MaxInt64`) without integer overflows [internal/store/memory/store_test.go:26-86](). Similarly, PostgreSQL store tests validate concurrent schema creation (`TestCreateSchemaConcurrent`), newest-first sorting (`TestListNewestFirst`), and lease-based distributed locking (`TestLockRenewsLeaseWhileHeld`).

Title: "Memory Store Pagination Test Flow"
```mermaid
graph TD
    subgraph "Test Execution Space"
        TL["TestListPagination"] -- "initializes" --> MS["memory.NewStore"]
        MS -- "saves records" --> REC["SaveWorkspace / SaveTask"]
        TL -- "queries with limits & offsets" --> LST["ListWorkspaces / ListTasks"]
    end

    subgraph "Code Entity Space"
        LST -- "clamps negative offsets & limits" --> CLAMP["Offset/Limit Handling"]
        CLAMP --> SLICE["slices.Equal Validation"]
    end
```
Sources: [internal/store/memory/store_test.go:26-86]()

---

## 5. Subsystem Unit Tests (Workspace, Runner)
Subsystem-level unit tests validate internal helper logic, configuration parsing, and lifecycle management without external dependencies.

*   **Workspace Setup Tests (`internal/workspace/setup_test.go`)**: Tests `SetupWorkspace` maiden runs, idempotency markers (`InitializedMarkerFilename`), Git repository cloning in subdirectories, depth settings, and error logging behaviors when fetch operations fail.
*   **Runner Tests (`runner/runner_test.go`)**: Validates the `ax-task-runner` and `runner` package contracts. Tests include validating that environment variables (`AX_METADATA_URL`, custom task `Env`) and working directories are correctly injected into task commands, verifying command exit code reporting, ensuring the metadata server keeps running after task commands exit, and testing process group cancellation signals.

Title: "Workspace and Runner Unit Test Execution"
```mermaid
graph TD
    subgraph "Subsystem Unit Tests"
        WS["workspace_test.go"] -- "tests" --> SW["workspace.SetupWorkspace"]
        SW -- "creates" --> MK["InitializedMarkerFilename"]
        SW -- "clones" --> CL["cloneRepos"]
        
        RN["runner_test.go"] -- "tests" --> RR["runner.Run"]
        RR -- "injects" --> ENV["AX_METADATA_URL & EnvVar"]
        RR -- "serves" --> MS["Metadata Server /healthz"]
    end
```
Sources: [internal/store/memory/store_test.go:26-86](), [internal/substrate/substratetest/server.go:48-95]()

---

# Page: End-to-End Tests on Kind

# End-to-End Tests on Kind

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [DESIGN.md](DESIGN.md)
- [hack/cleanup-e2e-kind.sh](hack/cleanup-e2e-kind.sh)
- [hack/run-e2e-kind.sh](hack/run-e2e-kind.sh)
- [hack/run-e2e.sh](hack/run-e2e.sh)
- [hack/setup-e2e-kind.sh](hack/setup-e2e-kind.sh)
- [internal/store/memory/store.go](internal/store/memory/store.go)
- [internal/store/postgres/store.go](internal/store/postgres/store.go)
- [internal/store/postgres/store_test.go](internal/store/postgres/store_test.go)
- [internal/store/store.go](internal/store/store.go)
- [test/e2e/Dockerfile.task-runner.e2e](test/e2e/Dockerfile.task-runner.e2e)
- [test/e2e/README.md](test/e2e/README.md)
- [test/e2e/e2e_test.go](test/e2e/e2e_test.go)
- [test/e2e/harness_test.go](test/e2e/harness_test.go)
- [test/e2e/manifests/namespace.yaml](test/e2e/manifests/namespace.yaml)
- [test/e2e/manifests/workerpool.yaml](test/e2e/manifests/workerpool.yaml)

</details>



## Purpose and Scope

This page covers the end-to-end (E2E) testing architecture for AX, running real gVisor sandboxes, the Substrate control plane (`ate-api-server`), PostgreSQL storage, `ax-server`, `ax-task-runner`, and the `ax` command-line interface inside a local [Kind](https://kind.sigs.k8s.io/) cluster. It details the provisioning scripts in `hack/`, the Go test harness in `test/e2e/harness_test.go`, test scenarios in `test/e2e/e2e_test.go`, Kubernetes deployment manifests, and the task runner image extensions.

---

## 1. Provisioning and Environment Setup (`hack/`)

The cluster provisioning pipeline is orchestrated by `hack/setup-e2e-kind.sh`. This script sets up a Kind cluster named `ax-e2e`, checks out and deploys the Agent Substrate repository at a requested reference, configures a local container registry (`localhost:5001`), renders Kubernetes manifests, and installs PostgreSQL, `ax-server`, and the AX `WorkerPool`.

### Key Configuration Variables

`hack/setup-e2e-kind.sh` respects several environment variables to customize cluster parameters and Substrate versions:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `SUBSTRATE_REF` | Version pinned in `go.mod` | Substrate branch, tag, commit, or Go module version [hack/setup-e2e-kind.sh:53-57]() |
| `SUBSTRATE_REPO` | `https://github.com/agent-substrate/substrate.git` | Git repository URL for Substrate [hack/setup-e2e-kind.sh:25]() |
| `SUBSTRATE_DIR` | `../substrate` (if present) | Local Substrate checkout path [hack/setup-e2e-kind.sh:26]() |
| `KIND_CLUSTER_NAME` | `ax-e2e` | Name of the Kind cluster [hack/setup-e2e-kind.sh:27]() |
| `KUBECONFIG` | `.tmp/kubeconfig-${KIND_CLUSTER_NAME}` | Target path for the cluster kubeconfig [hack/setup-e2e-kind.sh:28]() |
| `AX_SYSTEM_NAMESPACE` | `ax-system` | Kubernetes namespace for the AX control plane [hack/setup-e2e-kind.sh:29]() |
| `AX_WORKER_REPLICAS` | `4` | Number of gVisor worker replicas in the WorkerPool [hack/setup-e2e-kind.sh:30]() |

### Provisioning Flow and Code Architecture

```mermaid
graph TD
    User["Developer / CI"] -->|Calls| setupScript["hack/setup-e2e-kind.sh"]
    setupScript -->|Resolves Ref| resolveSub["resolve_substrate_dir()"]
    resolveSub -->|Clones/Fetches| SubstrateRepo["Agent Substrate Git Repo"]
    setupScript -->|Renders Manifests| renderMF["render_manifest()"]
    renderMF -->|Substitutes Variables| Manifests["test/e2e/manifests/"]
    Manifests -->|Applies via kubectl| KindCluster["Kind Cluster (ax-e2e)"]
    KindCluster -->|Deploys| Postgres["ax-postgres (StatefulSet)"]
    KindCluster -->|Deploys| Server["ax-server (Deployment)"]
    KindCluster -->|Deploys| Workers["ax-workers (WorkerPool)"]
```
Sources: [hack/setup-e2e-kind.sh:1-147](), [test/e2e/manifests/postgres.yaml:1-97](), [test/e2e/manifests/workerpool.yaml:1-12]()

---

## 2. Test Harness & Initialization (`test/e2e/harness_test.go`)

The E2E test suite resides in the `e2e_test` package. Execution is guarded by a command-line flag (`--e2e`) or environment variable (`AX_E2E=true`) to prevent running resource-heavy integration tests during standard unit test passes [test/e2e/harness_test.go:43-81]().

### Test Harness Architecture

`TestMain` initializes the global `suiteEnv` structure via `newSuiteEnv()`, which validates cluster availability, builds the `ax` host binary, establishes a port-forward connection to `ax-server`, and creates a direct gRPC client connection to the Substrate Control API [test/e2e/harness_test.go:76-142]().

```mermaid
graph TD
    TestMain["TestMain()"] -->|Calls| newEnv["newSuiteEnv()"]
    newEnv -->|Reads Env File| EnvFile[".tmp/e2e.env"]
    newEnv -->|Verifies Pods| verifyCl["suiteEnv.verifyCluster()"]
    newEnv -->|Builds Binary| buildAX["ensureAXBinary()"]
    newEnv -->|Port Forwards| connectSrv["suiteEnv.connectAXServer()"]
    newEnv -->|Port Forwards| connectSub["suiteEnv.connectSubstrate()"]
    connectSrv -->|Insecure gRPC Client| AXClient["v1alpha1.AXClient"]
    connectSub -->|Substrate Client| SubClient["substrate.Client"]
```
Sources: [test/e2e/harness_test.go:76-213]()

---

## 3. Test Scenarios & Manifests (`test/e2e/e2e_test.go`)

The suite exercises core CLI behaviors, CRUD operations across custom resource definitions, and task execution workflows against live gVisor sandboxes.

### Core Test Scenarios

| Test Function | Description | Key Code References |
| :--- | :--- | :--- |
| `TestE2E_CLIVersionAndAutoTunnel` | Verifies `ax version`, auto-tunneling to `ax-server` without `--server`, and `ax ctx` health reporting. | [test/e2e/e2e_test.go:48-81]() |
| `TestE2E_WorkspaceCRUD` | Tests `ax apply`, `ax get`, `ax describe`, and `ax delete` for `Workspace` resources containing git references, files, and MCP servers. | [test/e2e/e2e_test.go:104-141]() |
| `TestE2E_ModelCRUD` | Exercises the full lifecycle of `Model` custom resources referencing provider configurations and secrets. | [test/e2e/e2e_test.go:158-181]() |

### Control Plane Manifests

The E2E suite relies on manifests located under `test/e2e/manifests/`:
* `namespace.yaml`: Creates the `ax-system` namespace.
* `postgres.yaml`: Deploys PostgreSQL 17 as a `StatefulSet` with persistent volume claims and readiness probes (`pg_isready`) [test/e2e/manifests/postgres.yaml:1-97]().
* `workerpool.yaml`: Deploys the `ax-workers` `WorkerPool` targeting `ko://go.ate.dev/substrate/cmd/ateworker-gvisor` with `gvisor` sandbox classes [test/e2e/manifests/workerpool.yaml:1-12]().

Sources: [test/e2e/e2e_test.go:1-189](), [test/e2e/manifests/postgres.yaml:1-97](), [test/e2e/manifests/workerpool.yaml:1-12]()

---

## 4. Task Runner Environment (`Dockerfile.task-runner.e2e`)

To validate workspace git cloning and repository synchronization without external network dependencies, the E2E suite uses `test/e2e/Dockerfile.task-runner.e2e`. This image extends the base `ax-task-runner` container image and bakes in a local bare Git repository (`file:///opt/ax-e2e-sample-repo.git`) containing pre-tagged commits (`v1.0.0`) and sample files [test/e2e/e2e_test.go:36-39]().

Sources: [test/e2e/e2e_test.go:36-46]()

---

## 5. Execution and Cleanup Scripts

Several helper scripts in `hack/` wrap test execution and teardown operations:

* **`hack/run-e2e.sh`**: Rebuilds the host `ax` CLI binary (`cmd/ax`) and invokes `go test` with `-args --e2e` against the active cluster configuration.
* **`hack/run-e2e-kind.sh`**: Combines provisioning (`setup-e2e-kind.sh`) and test execution, with optional environment flags for skipping setup (`SKIP_SETUP=true`) or auto-cleanup (`CLEANUP_KIND=true`) [test/e2e/README.md:71-72]().
* **`hack/cleanup-e2e-kind.sh`**: Deletes the Kind cluster named by `KIND_CLUSTER_NAME` and removes temporary files like kubeconfig outputs and `.tmp/e2e.env` [hack/cleanup-e2e-kind.sh:16-32]().

Sources: [test/e2e/README.md:71-72](), [hack/cleanup-e2e-kind.sh:16-32]()

---

# Page: CI Workflows, Rulesets & Contributing

# CI Workflows, Rulesets & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/rulesets/protect-main.json](.github/rulesets/protect-main.json)
- [.github/workflows/check-binaries.yml](.github/workflows/check-binaries.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.github/workflows/rulesets.yml](.github/workflows/rulesets.yml)
- [.golangci.yaml](.golangci.yaml)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.task-runner](Dockerfile.task-runner)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [assets/LICENSE](assets/LICENSE)
- [assets/axel.svg](assets/axel.svg)
- [docs/development.md](docs/development.md)
- [docs/logo.md](docs/logo.md)
- [docs/rulesets.md](docs/rulesets.md)
- [hack/apply-rulesets.sh](hack/apply-rulesets.sh)
- [hack/tools/golangci-lint/go.mod](hack/tools/golangci-lint/go.mod)
- [hack/tools/golangci-lint/go.sum](hack/tools/golangci-lint/go.sum)

</details>



## Purpose and Scope
This page outlines the CI/CD automation pipelines, repository rulesets enforcement, linting configuration, contribution workflow, security reporting policies, code ownership boundaries, branding guidelines, legal compliance requirements, and local development loop for the AX project. It serves as a technical reference for developers building, testing, securing, and submitting patches to the codebase, detailing GitHub Actions workflows, `Makefile` targets, Pull Request procedures, security trust boundaries, and the Apache 2.0 licensing model.

Sources: [CONTRIBUTING.md:1-133](), [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](), [.github/workflows/rulesets.yml:1-54](), [.github/CODEOWNERS:1-6](), [SECURITY.md:1-16](), [docs/logo.md:1-13](), [docs/development.md:1-27](), [docs/rulesets.md:1-51](), [.golangci.yaml:1-23]()

---

## 1. Community Guidelines, Legal Framework & Code Ownership

Before contributing code or documentation to AX, participants must adhere to the project's governance, review structures, and legal guidelines:

* **Contributor License Agreement (CLA)**: All submissions require a signed Google Contributor License Agreement (`https://cla.developers.google.com/`), ensuring contributors retain copyright while granting permission to use and redistribute contributions [CONTRIBUTING.md:7-14](). AI-assisted and tool-generated code is permitted provided it complies with CLA requirements [CONTRIBUTING.md:9]().
* **Community Guidelines**: The project strictly enforces [Google's Open Source Community Guidelines](https://opensource.google/conduct/) [CONTRIBUTING.md:15-17]().
* **Code Reviews & Merging**: All code modifications require review via GitHub pull requests [CONTRIBUTING.md:19-22](). Every pull request targeting `main` requires one approving review and a passing `build-and-test` check [CONTRIBUTING.md:23](). Project members merge their own approved PRs, while reviewers merge external contributions [CONTRIBUTING.md:27-31]().
* **Code Ownership**: Critical control plane packages are protected by strict code owners defined in `[.github/CODEOWNERS]()`:
  * `/internal/server/`: Owned by `@rakyll` and `@mayawang` [.github/CODEOWNERS:4]()
  * `/internal/store/`: Owned by `@rakyll` and `@mayawang` [.github/CODEOWNERS:5]()
  * `/internal/controller/`: Owned by `@rakyll` and `@mayawang` [.github/CODEOWNERS:6]()

Sources: [CONTRIBUTING.md:5-31](), [.github/CODEOWNERS:1-6]()

---

## 2. Security Policy & Vulnerability Reporting

Security vulnerabilities are handled via coordinated disclosure processes to protect users and deployments.

* **Reporting Vulnerabilities**: Security issues should be reported via [https://g.co/vulnz](https://g.co/vulnz) [SECURITY.md:3](). The Google Security Team processes reports within a day and responds within a week [SECURITY.md:7]().
* **Current Trust Boundaries**: Because AX is under heavy development, deployments must be treated according to specific trust limitations:
  * **API Authentication**: The `ax-server` API (`cmd/ax-server`) has no authentication or authorization; anyone who can reach it can read, create, suspend, resume, and delete any Task, Workspace, or Model [SECURITY.md:13]().
  * **Namespace Isolation**: Atespaces organize resources but do not act as tenant isolation boundaries [SECURITY.md:14]().
  * **Debug Mode**: Setting `spec.debug: true` activates guest services inside the sandbox, allowing arbitrary command execution and file access [SECURITY.md:15]().
  * **Untrusted Sandboxes**: Anything inside a task sandbox (including the agent and runner) should be treated as untrusted [SECURITY.md:16]().

Sources: [SECURITY.md:1-16]()

---

## 3. Development Prerequisites & Local Loop

To set up a local environment capable of compiling, testing, and deploying AX control plane components and task runners, ensure the required tooling is installed:

* **Go 1.27+**: Required for compiling control plane binaries (`cmd/ax`, `cmd/ax-server`) and running tests [CONTRIBUTING.md:38](), [docs/development.md:5]().
* **Podman or Docker**: Required for building Linux container images (`linux/amd64`) [CONTRIBUTING.md:39](), [docs/development.md:6]().
* **Kubernetes Cluster**: A functional target cluster with `kubeconfig` and Agent Substrate installed [CONTRIBUTING.md:40](), [docs/development.md:7]().

### Build and Test Loop
Developers interact with local binaries and tests using the following commands:
```bash
make build                 # Compiles bin/ax and bin/ax-server
make install               # Installs the ax CLI into $(go env GOPATH)/bin
make test                  # Executes all unit and integration tests
```
Sources: [CONTRIBUTING.md:42-74](), [docs/development.md:9-23]()

### Diagram: Local Development & Build Workflow
```mermaid
graph TD
    Developer["DeveloperWorkspace"] -->|"make build"| BuildBinaries["bin/ax & bin/ax-server"]
    Developer -->|"make install"| InstallCLI["GOPATH/bin/ax"]
    Developer -->|"make test"| RunTests["go test -v ./..."]
    Developer -->|"make deploy"| DeployCluster["Kubernetes ax-system namespace"]

    subgraph "Code Entity Space"
        BuildBinaries --> CmdAx["cmd/ax/main.go"]
        BuildBinaries --> CmdServer["cmd/ax-server/main.go"]
        RunTests --> TestFiles["./... (unit and integration tests)"]
        DeployCluster --> ServerManifest["deploy/postgres.yaml"]
    end

    Sources: [CONTRIBUTING.md:42-96](), [docs/development.md:9-23]()
```

---

## 4. CI/CD Workflows & GitHub Actions

Automated validation runs via GitHub Actions on pull requests and pushes to `main` [.github/workflows/go.yml:17-21](), [.github/workflows/check-binaries.yml:17-19](), [.github/workflows/rulesets.yml:20-31]().

### 4.1. Go Build and Test Workflow (`go.yml`)
The `build-and-test` job executes on `ubuntu-latest` and spins up a PostgreSQL 17 container service to validate database-backed store tests [.github/workflows/go.yml:27-42]().
1. **Checkout & Go Setup**: Checks out repository code and sets up Go using `go.mod` [.github/workflows/go.yml:44-50]().
2. **Module Verification**: Runs `make verify` and checks that no uncommitted changes or untracked files were introduced [.github/workflows/go.yml:54-58]().
3. **Compilation**: Builds `cmd/ax`, `cmd/ax-server`, and `cmd/ax-task-runner` [.github/workflows/go.yml:60-64]().
4. **Test Execution**: Runs the test suite with `AX_TEST_POSTGRES_URL` pointing to the ephemeral PostgreSQL service [.github/workflows/go.yml:66-69]().

Sources: [.github/workflows/go.yml:1-69]()

### 4.2. Binary Check Workflow (`check-binaries.yml`)
The `check-no-binaries` job blocks pull requests that attempt to commit binary files into the repository [.github/workflows/check-binaries.yml:25-44](). It fetches the base reference branch and inspects git diff numstat metrics, failing the check if binary artifacts are detected [.github/workflows/check-binaries.yml:33-44]().

Sources: [.github/workflows/check-binaries.yml:1-44]()

### 4.3. Rulesets Verification Workflow (`rulesets.yml`)
The `rulesets` workflow ensures repository branch rulesets remain in sync with declarative JSON definitions [.github/workflows/rulesets.yml:37-54](). On pull requests modifying ruleset files, it runs `hack/apply-rulesets.sh --dry-run` [./.github/workflows/rulesets.yml:42-47](); on daily cron schedules or manual dispatches, it checks for configuration drift using `hack/apply-rulesets.sh --check` [.github/workflows/rulesets.yml:29-31, 49-54]().

Sources: [.github/workflows/rulesets.yml:1-54]()

### Diagram: CI Automation Pipelines
```mermaid
graph TD
    PR["Pull Request / Push to main"] --> GoWorkflow["Go Workflow go.yml"]
    PR --> BinaryWorkflow["Check Binaries check-binaries.yml"]
    PR --> RulesetsWorkflow["Rulesets Sync rulesets.yml"]

    GoWorkflow --> PostgresService["Postgres 17 Service Container"]
    GoWorkflow --> ModCheck["make verify check"]
    GoWorkflow --> CompileBinaries["Build ax, ax-server, ax-task-runner"]
    GoWorkflow --> TestRun["go test -v ./..."]

    BinaryWorkflow --> GitDiff["git diff numstat check"]
    GitDiff -->|Binary Detected| Fail["Fail PR Check"]

    RulesetsWorkflow --> DryRunScript["hack/apply-rulesets.sh --dry-run"]

    subgraph "Code Entity Space"
        GoWorkflow --> GoYml[".github/workflows/go.yml"]
        BinaryWorkflow --> BinYml[".github/workflows/check-binaries.yml"]
        RulesetsWorkflow --> RulesetsYml[".github/workflows/rulesets.yml"]
        PostgresService --> PostgresYaml["deploy/postgres.yaml"]
        CompileBinaries --> CmdPkgs["cmd/ax, cmd/ax-server, cmd/ax-task-runner"]
        DryRunScript --> ApplyRulesetsScript["hack/apply-rulesets.sh"]
    end

    Sources: [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](), [.github/workflows/rulesets.yml:1-54]()
```

---

## 5. Repository Rulesets & Enforcement (`hack/apply-rulesets.sh`)

Repository rulesets govern branch protection and merge criteria for `main`, replacing legacy GitHub branch protection settings with version-controlled JSON definitions [docs/rulesets.md:3-6]().

### Enforced Rules (`protect-main.json`)
The primary ruleset file [.github/rulesets/protect-main.json:1-55]() enforces:
* **Deletion & Non-Fast-Forward**: Prevents branch deletion and force pushes [protect-main.json:14-19]().
* **Pull Request Requirements**: Requires 1 approving review, allows squash and rebase merge methods, and demands extra approval for unattributed changes [protect-main.json:21-38]().
* **Required Status Checks**: Mandates that the `build-and-test` workflow check successfully completes prior to merge [protect-main.json:40-52]().

### Synchronization Script (`hack/apply-rulesets.sh`)
The synchronization utility `hack/apply-rulesets.sh` manages live GitHub repository rulesets based on files in `.github/rulesets/` [hack/apply-rulesets.sh:16-35](). It supports four operating modes:
* Default (`apply`): Creates or updates live rulesets to match local JSON files [hack/apply-rulesets.sh:20, 147-164]().
* `--dry-run`: Displays diffs between live rulesets and local files without modifying GitHub [hack/apply-rulesets.sh:21, 43-47]().
* `--check`: Acts like `--dry-run` but exits with a non-zero status if drift is detected (used in CI) [hack/apply-rulesets.sh:22, 178-183]().
* `--export`: Exports live GitHub ruleset configurations back into local JSON files [hack/apply-rulesets.sh:23, 103-118]().

Sources: [docs/rulesets.md:1-51](), [.github/rulesets/protect-main.json:1-55](), [hack/apply-rulesets.sh:1-183]()

### Diagram: Rulesets Synchronization & Enforcement Pipeline
```mermaid
graph TD
    GitHubAPI["GitHub REST API repos/google/ax/rulesets"] -->|"live rules"| NormalizeFunc["normalize() in hack/apply-rulesets.sh"]
    LocalFile[".github/rulesets/protect-main.json"] -->|"file rules"| NormalizeFunc
    
    NormalizeFunc -->|"diff comparison"| ModeCheck{"Execution Mode"}
    
    ModeCheck -->|"--dry-run"| PrintDiff["Print diff output"]
    ModeCheck -->|"--check"| ExitDrift["Exit 1 if drift detected"]
    ModeCheck -->|"apply"| UpdateAPI["POST/PUT rulesets API"]

    subgraph "Code Entity Space"
        LocalFile --> ProtectMainJSON[".github/rulesets/protect-main.json"]
        NormalizeFunc --> ScriptNormalize["hack/apply-rulesets.sh:74-85"]
        UpdateAPI --> ScriptApply["hack/apply-rulesets.sh:147-164"]
        ExitDrift --> ScriptCheck["hack/apply-rulesets.sh:178-183"]
    end

    Sources: [.github/rulesets/protect-main.json:1-55](), [hack/apply-rulesets.sh:74-183]()
```

---

## 6. Linting & Code Quality (`golangci-lint`)

Code style and static analysis are enforced via `golangci-lint` configured in `[.golangci.yaml]()` and managed through `hack/tools/golangci-lint/go.mod` [.golangci.yaml:1-23](), [hack/tools/golangci-lint/go.mod:1-7]().

* **Default Linters**: Employs standard linters including `errcheck`, `govet`, `ineffassign`, `staticcheck`, and `unused` [.golangci.yaml:17]().
* **Exclusions**: Disables standard error handling checks for unchecked Close, Flush, print functions, `os.Remove`, and `os.Setenv`, and relaxes `errcheck` requirements within test files (`_test.go`) [.golangci.yaml:18-23]().

Sources: [.golangci.yaml:1-23](), [hack/tools/golangci-lint/go.mod:1-7]()

---

## 7. Branding, Mascot & Asset Licensing

AX features an official mascot and branding guidelines documented in `docs/logo.md`:

* **Mascot**: The project mascot is an axolotl named **axel**, symbolizing the friendly and aquatic nature of the project while matching the "ax" prefix [docs/logo.md:1-7]().
* **Logo Files**: [axel.svg](../assets/axel.svg) provides the mascot artwork, designed by Nan Hockin [docs/logo.md:11-13]().
* **Asset Licensing**: Logo assets are dually licensed under either Apache-2.0 or CC-BY-4.0 (Creative Commons Attribution 4.0 International) [assets/LICENSE:1]().

Sources: [docs/logo.md:1-13](), [assets/LICENSE:1]()

---

## 8. Licensing & Compliance

The repository is open-source software licensed under the **Apache License, Version 2.0**.

* **License Terms**: Contributions and redistributions must include proper copyright headers and abide by the Apache 2.0 license terms.
* **Source Headers**: All source files require the standard Apache 2.0 copyright header designating Google LLC [.github/workflows/go.yml:1-13]().

Sources: [LICENSE:1-126](), [.github/workflows/go.yml:1-13]()

---

# Page: Agent Skills & AGENTS.md

# Agent Skills & AGENTS.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [pkg/apis/v1alpha1/task.pb.go](pkg/apis/v1alpha1/task.pb.go)
- [skills/substrate/SKILL.md](skills/substrate/SKILL.md)
- [skills/sync-contract/SKILL.md](skills/sync-contract/SKILL.md)

</details>



### Purpose and Scope

This page documents the self-referential agent documentation framework used by coding agents operating within the `google/ax` codebase. The core artifact is `AGENTS.md`, which defines the singular developer and agent contract for the repository, backed by specialized skill documents under `skills/` and symlinked via agent-local entrypoints (`CLAUDE.md`, `GEMINI.md`, and `.agents/`) [AGENTS.md:1-10]().

---

## 1. The `AGENTS.md` Contract

The `AGENTS.md` file serves as the canonical rulebook for coding agents. It limits inline instructions to critical repository layout maps, strict build/test commands, and governance rules, routing deep background procedures and troubleshooting steps to individual skill documents in `skills/<name>/SKILL.md` [AGENTS.md:1-9]().

### Repository Layout & Core Rules
The layout index defines code ownership across components such as the CLI (`cmd/ax`), control plane (`cmd/ax-server`), task runner (`cmd/ax-task-runner`), reconciler (`internal/controller`), storage layers (`internal/store`), and the Substrate communication module (`internal/substrate`) [AGENTS.md:18-42](). 

Rules are partitioned into five categories:
1. **Correctness**: `pkg/apis/v1alpha1/*.proto` serve as the sole source of truth; generated bindings (`*.pb.go`) carry `DO NOT EDIT` headers and require `make generate` after editing [AGENTS.md:63-70](). `internal/store/postgres/schema.go` must be updated alongside `schema.sql` [AGENTS.md:71]().
2. **Agent Substrate**: All interaction with Agent Substrate goes through `internal/substrate/client.go` [AGENTS.md:74-75](). Network identities (`api.ate-system.svc`, `atenet-router.ate-system.svc`, and namespace `ate-system`) are strictly enforced [AGENTS.md:76-77]().
3. **API Surface**: Every schema extension must be fully propagated across `.proto` files, `types.go`, validation rules in `internal/apivalidation`, and documented in `docs/manifests.md` [AGENTS.md:88-92]().
4. **Hygiene**: Strict adherence to CI verification via `make verify` and mandatory Apache-2.0 license headers on all checked-in source files [AGENTS.md:93-98]().
5. **Process**: Adherence to pull request review requirements and rulesets configuration under `.github/rulesets/` [AGENTS.md:100-104]().

Sources: [AGENTS.md:1-105]()

---

## 2. Substrate Integration Skill (`skills/substrate/SKILL.md`)

The `skills/substrate/SKILL.md` file defines how AX interfaces with [Agent Substrate](https://github.com/agent-substrate/substrate) for actor lifecycle management, address resolution, and testing strategies [skills/substrate/SKILL.md:8-16]().

### Module Dependencies & Control API Client
AX depends on `go.ate.dev/substrate` for control plane gRPC protos (`api/ateapi/v1`) and `github.com/agent-substrate/env` for in-sandbox guest execution and filesystem services [skills/substrate/SKILL.md:17-23](). 

All outbound gRPC control plane traffic is encapsulated inside `internal/substrate.Client`, which manages endpoint defaults, bearer token authentication (`SUBSTRATE_TOKEN_FILE`), CA bundle loading (`SUBSTRATE_CA_FILE`), and transient error retries via `callWithRetry` [skills/substrate/SKILL.md:27-41]().

```mermaid
Title: "Substrate Control API Data Flow"

graph TD
    subgraph "AX Control Plane"
        A["internal/controller.TaskReconciler"] -->|calls method| B["internal/substrate.Client"]
        C["internal/server.Server"] -->|calls method| B
    end
    subgraph "Agent Substrate"
        B -->|gRPC ateapipb.ControlClient| D["api.ate-system.svc.cluster.local:443"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [skills/substrate/SKILL.md:1-51]()

### Address Contract & Mock Testing
AX relies on hard-coded cluster addresses and services for routing without per-task Kubernetes Services:
* **Control API Endpoint**: `api.ate-system.svc.cluster.local:443` [skills/substrate/SKILL.md:54-58]()
* **In-Cluster Router**: `atenet-router.ate-system.svc` [skills/substrate/SKILL.md:59]()
* **Namespace**: `ate-system` [skills/substrate/SKILL.md:60]()

Unit tests avoid real clusters by using in-process gRPC mocks such as `mockControlServer` in `internal/controller/reconciler_test.go` and `internal/substrate/substratetest` in `internal/server/server_test.go` and `cmd/ax/main_test.go` [skills/substrate/SKILL.md:74-90]().

Sources: [skills/substrate/SKILL.md:52-110]()

---

## 3. Contract Synchronization Skill (`skills/sync-contract/SKILL.md`)

The `skills/sync-contract/SKILL.md` skill establishes a diff-driven checklist that runs at the end of every change before declaring a task completed [skills/sync-contract/SKILL.md:1-6]().

### Synchronization Workflow
1. **Inspect Diffs**: Run `git diff --name-only origin/main...HEAD` to isolate modified components [skills/sync-contract/SKILL.md:14-18]().
2. **Cross-reference Documentation**: Match modified paths, packages, and CLI flags against `AGENTS.md` and specific skill files [skills/sync-contract/SKILL.md:20-31]().
3. **Verify Structural Integrity**: Perform audits to confirm that cited paths exist, exported constants/functions remain valid, and structural invariants hold [skills/sync-contract/SKILL.md:32-46]().

```mermaid
Title: "Contract Synchronization Pipeline"

graph TD
    A["gitDiffCommand"] -->|isolates changes| B["skills/sync-contract/SKILL.md"]
    B --> C["AuditAGENTSAndSkills"]
    C --> D["ExecuteStructuralValidationScript"]
    D --> E["DefinitionOfDoneAchieved"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [skills/sync-contract/SKILL.md:1-46]()

### Structural Validation One-Liner
The contract synchronization process includes an automated structural check script that verifies symlink validity and skill index coverage [skills/sync-contract/SKILL.md:47-58]():

```bash
test -L CLAUDE.md && test -L GEMINI.md && \
for d in skills/*/; do
  s=$(basename "$d")
  test -f "$d/SKILL.md" && grep -q "\`/$s\`" AGENTS.md || echo "MISSING: $s"
done
```

Sources: [skills/sync-contract/SKILL.md:47-58]()

---

## 4. Symlinks & Agent-Local Roots

To support various assistant integrations without duplicating source material, repository root symlinks point directly to `AGENTS.md` and `skills/`:

* `CLAUDE.md` $\rightarrow$ `AGENTS.md` [AGENTS.md:3-4]()
* `GEMINI.md` $\rightarrow$ `AGENTS.md` [AGENTS.md:3-4]()
* `.agents/`, `.claude/`, `.gemini/` skill directories symlink directly to the centralized `skills/` directory tree, ensuring agents never maintain separate or unversioned local documentation copies [AGENTS.md:41]().

Sources: [AGENTS.md:3-4, AGENTS.md:41]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/manifests.md](docs/manifests.md)
- [pkg/apis/v1alpha1/task.pb.go](pkg/apis/v1alpha1/task.pb.go)
- [pkg/apis/v1alpha1/types.go](pkg/apis/v1alpha1/types.go)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions, architecture mappings, and code pointers for AX-specific terminology, domain primitives, environment variables, protocol contracts, and validation/telemetry systems across the codebase.

---

## Core Domain Primitives

### AX (Agent eXecutor)
The overall distributed system and command-line interface (CLI) tool. AX acts as a declarative orchestrator for autonomous agent workloads, provisioning isolated sandboxes, wiring workspaces, and enforcing network access policies [README.md:11-14]().

### atespace
A logical multi-tenancy isolation scope within AX used to segregate tasks, workspaces, gateways, and models [docs/concepts.md:3](). Operations default to the `default` atespace if unspecified [pkg/apis/v1alpha1/types.go:37]().

### Task
A top-level Kubernetes-style custom resource (`ax.io/v1alpha1`) representing an individual agent execution unit. It specifies container images, commands, compute limits, environment variables, and references to workspaces and gateways [docs/manifests.md:11-34](). Tasks transition through lifecycle phases and carry condition statuses [docs/concepts.md:13-20]().

### Workspace
A custom resource (`ax.io/v1alpha1`) that defines pre-wired assets for a task, including Git repositories, inline files, Model Context Protocol (MCP) servers, and skill packages [docs/concepts.md:26-31](). Workspaces are immutable once created [docs/manifests.md:77-78]().

### Gateway
A custom resource (`ax.io/v1alpha1`) defining outbound network egress rules (http, https, tls passthrough, and header replacement) for tasks and workspace setup [docs/manifests.md:48-55]().

### Model
A custom resource (`ax.io/v1alpha1`) defining Large Language Model provider settings, model identifiers, provider-specific generation parameters, and secret references [docs/concepts.md:32-36]().

Sources: `[README.md:11-14]()`, `[docs/concepts.md:3-36]()`, `[docs/manifests.md:11-78]()`, `[pkg/apis/v1alpha1/types.go:37]()`

---

## Control Plane & Storage Components

### ax-server
The server-side API component providing gRPC and HTTP multiplexing (`/healthz`, `/readyz`) as well as core CRUD and lifecycle RPC handlers (`GetTask`, `UpdateTask`, `SuspendTask`, `ResumeTask`, `DeleteTask`) [AGENTS.md:22]().

### store.Store
The Go interface abstraction defining persistence operations for AX resources across memory and PostgreSQL implementations [AGENTS.md:28]().

### lock.Locker
An abstraction providing distributed locks (lease-based in PostgreSQL) that serialize resource mutations across the control plane [AGENTS.md:28]().

### apivalidation
Server-side admission validation logic located in `internal/apivalidation` that enforces RFC 1123 naming rules, workspace path uniqueness, gateway rules, and image digest pinning [AGENTS.md:24]().

### tunnel
A background port-forwarding mechanism managed by the CLI that automatically tunnels traffic from the local machine to the Kubernetes cluster control plane, persisting state in `~/.ax/tunnels` [AGENTS.md:31]().

### OTLP / otelenv
OpenTelemetry SDK setup and environment configuration rules (`internal/telemetry/otelenv`) shared between `ax-server` and the CLI to emit spans, metrics, and structured logs [AGENTS.md:32-33]().

Sources: `[AGENTS.md:22-33]()`

---

## Runtime & Sandbox Architecture

### ax-task-runner
The default process supervisor and agent harness runner executing as PID 1 inside the task sandbox container [AGENTS.md:23]().

### runner contract
The strict execution contract established between the control plane and task containers, requiring a fixed entrypoint (`/usr/local/bin/ax-task-runner`), environment variable injection (`AX_TASK_YAML`, `AX_WORKSPACE_YAML`), required HTTP endpoints on port 80, and PID 1 signal supervision [AGENTS.md:23]().

### sandbox
An isolated execution container environment provisioned securely on top of Agent Substrate [AGENTS.md:12-13]().

### Agent Substrate (ATE)
The underlying infrastructure service responsible for secure container/actor lifecycle management, sandboxed execution, and storage snapshotting [AGENTS.md:12-13]().

### actor
An individual unit of isolated compute instantiated and managed by Agent Substrate [AGENTS.md:22]().

### ActorTemplate
A Substrate configuration template defining the container image, resource limits, and environment configuration used to spawn actors [AGENTS.md:25]().

### WorkerPool
A pool of worker nodes configured in Agent Substrate that provides execution capacity for tasks [AGENTS.md:13]().

### egress policy
Network rules enforced by Substrate and derived from a bound `Gateway` resource that restrict outbound connections from an actor sandbox [docs/manifests.md:48-54]().

### egress trust bundle
Environment variables and trust anchors injected into the sandbox to support secure outbound proxy communication through the network infrastructure.

### atenet router
The cluster-level networking and proxy layer (`ate-system`) responsible for routing traffic directly to running task actors [AGENTS.md:76]().

### ate-target-actor
A routing header (`<atespace>/<task>`) utilized by the atenet router to direct gRPC and HTTP payloads to the correct target actor container.

### guest services
In-sandbox gRPC services (covering process execution and filesystem operations) gated behind `spec.debug` and backing `ax ssh` functionality [AGENTS.md:31, 80-81]().

Sources: `[AGENTS.md:12-31, 76, 80-81]`, `[docs/manifests.md:48-54]()`

---

## Protocols, Integration & Bootstrapping

### MCP (Model Context Protocol)
An open standard protocol for connecting AI models to data sources and tools, pre-configured via `Workspace` specifications and read via the metadata server [AGENTS.md:30]().

### skills
Modular script packages and capabilities injected into the agent environment during workspace preparation under designated directories [AGENTS.md:30]().

### snapshot / suspend / resume
Mechanisms for checkpointing actor state to disk, pausing execution via state persistence, and restoring workloads exactly where they left off [AGENTS.md:22, 25]().

Sources: `[AGENTS.md:22-30]()`

---

## Lifecycle, Conditions & CLI Tooling

### PhaseTerminating
A task execution phase indicating that deletion has been requested and the actor is undergoing graceful teardown [pkg/apis/v1alpha1/types.go:50-52]().

### WorkspaceReady / Ready conditions
Status condition flags tracked on resources to verify that workspaces have materialized (`WorkspaceReady`) and that tasks are fully operational (`Ready`) [pkg/apis/v1alpha1/types.go:70-78]().

### SubstrateUnavailable
A status reason recorded when Agent Substrate is unreachable or returns transient infrastructure communication errors during reconciliation [pkg/apis/v1alpha1/types.go:95-98]().

Sources: `[pkg/apis/v1alpha1/types.go:50-98]()`

---

## Environment Variables and Configuration Constants

| Variable Name / Constant | Description | Code Reference |
|---|---|---|
| `AX_IMAGE_REPO` | Container registry repository prefix for control plane images | `[AGENTS.md:37]()` |
| `AX_DEFAULT_TASK_IMAGE` | Default task runner image applied when `spec.image` is empty | `[pkg/apis/v1alpha1/types.go:40]()` |
| `AX_TASK_YAML` | Environment variable injecting serialized task configuration into runners | `[AGENTS.md:30]()` |
| `AX_WORKSPACE_YAML` | Environment variable injecting workspace specifications into runners | `[AGENTS.md:30]()` |
| `AX_METADATA_URL` | Endpoint URL pointing to the in-sandbox metadata server | `[docs/manifests.md:73]()` |
| `AX_SERVER` | Explicit API server address override for the AX CLI client | `[AGENTS.md:21]()` |

Sources: `[AGENTS.md:21, 30, 37]()`, `[pkg/apis/v1alpha1/types.go:40]()`, `[docs/manifests.md:73]()`

---

## Architecture Mappings

### Diagram: Reconciler and Substrate Integration Mapping
This diagram bridges natural language substrate error states and template generation concepts to the concrete `TaskReconciler` and `substrate.Client` implementations.

```mermaid
graph TD
    TaskReconciler["TaskReconciler.ensureSubstrateResources"] -->|EnsureAtespace| SubClient["substrate.Client.EnsureAtespace"]
    SubClient -->|Network Error| TransientErr["substrate.IsTransientError"]
    TransientErr -->|Sets Condition| SubUnavailable["ReasonSubstrateUnavailable"]
    
    TaskReconciler -->|EnsureActorTemplate| EnsureTmpl["substrate.Client.EnsureActorTemplate"]
    EnsureTmpl -->|Injects Env| EnvVars["AX_TASK_YAML / AX_WORKSPACE_YAML"]

    subgraph "NaturalLanguageSpace"
        NatSubstrate["Substrate Unavailable"]
        NatTemplate["ActorTemplate Provisioning"]
    end

    NatSubstrate -. "mapped to" .-> SubUnavailable
    NatTemplate -. "mapped to" .-> EnsureTmpl
```
Sources: `[internal/controller/reconciler.go:130-201]()`, `[pkg/apis/v1alpha1/types.go:95-98]()`

### Diagram: Control Plane Storage and Execution Mapping
This diagram connects natural language storage, locking, and execution primitives to concrete packages and structs in `internal/server`, `store`, and `lock`.

```mermaid
graph TD
    Server["server.Server"] -->|Acquires Lease| Locker["lock.Locker"]
    Server -->|Persists Documents| Store["store.Store"]
    Server -->|Reconciles Task| Reconciler["controller.TaskReconciler"]

    subgraph "NaturalLanguageSpace"
        NatStore["PostgreSQL Store"]
        NatLock["Distributed Lock"]
        NatServer["ax-server gRPC API"]
    end

    NatStore -. "mapped to" .-> Store
    NatLock -. "mapped to" .-> Locker
    NatServer -. "mapped to" .-> Server
```
Sources: `[AGENTS.md:22, 28]`, `[internal/server/server.go:1-50]()`