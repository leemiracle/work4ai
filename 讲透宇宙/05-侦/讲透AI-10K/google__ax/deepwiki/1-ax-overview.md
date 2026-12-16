<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 1 AX Overview · fetched 2026-11-19 -->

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

