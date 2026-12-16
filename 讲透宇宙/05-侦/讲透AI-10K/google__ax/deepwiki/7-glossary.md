<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 7 Glossary · fetched 2026-11-19 -->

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