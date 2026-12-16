<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 3 agentteams-controller · fetched 2026-11-16 -->

# agentteams-controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/go.mod](agentteams-controller/go.mod)
- [agentteams-controller/go.sum](agentteams-controller/go.sum)
- [agentteams-controller/internal/auth/authorizer.go](agentteams-controller/internal/auth/authorizer.go)
- [agentteams-controller/internal/auth/authorizer_test.go](agentteams-controller/internal/auth/authorizer_test.go)
- [agentteams-controller/internal/server/http.go](agentteams-controller/internal/server/http.go)
- [agentteams-controller/internal/server/worker_approval.go](agentteams-controller/internal/server/worker_approval.go)
- [agentteams-controller/internal/server/worker_approval_test.go](agentteams-controller/internal/server/worker_approval_test.go)
- [docs/usage/project-workflow-api.md](docs/usage/project-workflow-api.md)
- [docs/zh-cn/usage/project-workflow-api.md](docs/zh-cn/usage/project-workflow-api.md)

</details>



The `agentteams-controller` is the Go-based control plane of the AgentTeams platform [agentteams-controller/go.mod:1-3](). It operates as a Kubernetes operator (or an embedded control plane in Docker mode) that manages the lifecycle of AI agents, teams, and human users [agentteams-controller/internal/server/http.go:28-32](). It orchestrates infrastructure provisioning (Matrix rooms, MinIO buckets), generates agent configurations, and manages container execution across different backends.

## System Role & Lifecycle

The controller centralizes responsibilities for infrastructure and container management. It monitors Custom Resource Definitions (CRDs) and ensures the actual state of the infrastructure matches the desired state defined in YAML or via the REST API [agentteams-controller/internal/server/http.go:68-112]().

### Component Relationship
The following diagram illustrates how the `agentteams-controller` maps high-level system concepts to internal code entities.

**Control Plane Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["Worker Agent"]
        B["Team"]
        C["Manager"]
        D["Human User"]
        E["Project Workflow"]
    end

    subgraph "Code-Entity-Space"
        A1["v1beta1.Worker"]
        B1["v1beta1.Team"]
        C1["v1beta1.Manager"]
        D1["v1beta1.Human"]
        
        API["ResourceHandler"]
        LH["LifecycleHandler"]
        PH["ProjectHandler"]
        AuthZ["Authorizer"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    API --> A1
    API --> B1
    LH --> A1
    PH --> E
    AuthZ --> API
```
Sources: [agentteams-controller/internal/server/http.go:69-114](), [agentteams-controller/internal/auth/authorizer.go:34-40]()

## Core Subsystems

### 3.1. CRDs & Reconcilers
The controller manages resources via the `agentteams.io/v1beta1` API group. Each resource (`Worker`, `Team`, `Human`, `Manager`) has a dedicated reconciler that implements a convergence pipeline. This pipeline handles infrastructure provisioning, configuration generation, container deployment, and port exposure. The `Worker` CR owns the agent lifecycle, and `Teams` reference existing Workers via `spec.workerMembers`.

For details, see [CRDs & Reconcilers](#3.1).

Sources: [agentteams-controller/internal/server/http.go:69-70]()

### 3.2. REST API & CLI (agt)
The controller exposes a REST API on port `8090` [agentteams-controller/internal/server/http.go:47-56](). The `ResourceHandler` provides CRUD endpoints for `Workers`, `Teams`, `Humans`, and `Managers` [agentteams-controller/internal/server/http.go:69-100](). Imperative lifecycle operations like `wake`, `sleep`, and `ensure-ready` are managed by the `LifecycleHandler` [agentteams-controller/internal/server/http.go:106-112](). Additional proxy endpoints such as worker tool approvals are handled by `ApprovalHandler` [agentteams-controller/internal/server/worker_approval.go:106-117](). These endpoints are wrapped by the `agt` CLI for administrative usage.

For details, see [REST API & CLI (agt)](#3.2).

Sources: [agentteams-controller/internal/server/http.go:47-112](), [agentteams-controller/internal/server/worker_approval.go:106-117]()

### 3.3. Backend Abstraction & Agent Deployment
The controller abstracts container execution through the `WorkerBackend` interface [agentteams-controller/internal/server/http.go:23](). It supports different runtimes like Kubernetes pods, Docker containers, and the `Sandbox` backend. The deployer service handles writing configuration files such as `AGENTS.md`, `SOUL.md`, and `mcporter-servers.json` to object storage [agentteams-controller/internal/server/http.go:25]().

For details, see [Backend Abstraction & Agent Deployment](#3.3).

Sources: [agentteams-controller/internal/server/http.go:23-25]()

### 3.4. Project Workflow API
The controller provides project and DAG workflow endpoints (`ProjectHandler`, project history) that allow agents and users to inspect state, track milestone progression, and monitor execution graphs [agentteams-controller/internal/server/http.go:114-119](), [docs/usage/project-workflow-api.md:5-9](). These endpoints power the contract used by Manager and Team Leader agents.

For details, see [Project Workflow API](#3.4).

Sources: [agentteams-controller/internal/server/http.go:114-119](), [docs/usage/project-workflow-api.md:5-9]()

## Reconciliation & API Flow

The following sequence diagram shows the interaction between the `agt` CLI, HTTP server handlers, Kubernetes client, backend runner, and storage client during operations.

**Controller API & Lifecycle Flow**
```mermaid
sequenceDiagram
    participant CLI as "agt CLI"
    participant API as "ResourceHandler / LifecycleHandler"
    participant K8S as "k8s.Client (CRDs)"
    participant B as "backend.WorkerBackend"
    participant OSS as "oss.StorageClient"

    CLI->>API: "POST /api/v1/workers/{name}/wake"
    API->>K8S: "Update worker.Spec.State = Running"
    API->>B: "Start(name)"
    
    CLI->>API: "GET /api/v1/projects/{id}/workflow"
    API->>OSS: "Read shared/projects/{id}/meta.json"
    OSS-->>API: "Project JSON"
    API-->>CLI: "LangGraph Workflow View"
```
Sources: [agentteams-controller/internal/server/http.go:106-118](), [docs/usage/project-workflow-api.md:13-17]()

## Initialization & Deployment Modes
The controller operates in two primary modes:

1.  **Embedded Mode**: The controller runs with `KubeMode="embedded"`, managing local containers via the Docker socket [agentteams-controller/internal/server/http.go:28-32]().
2.  **In-Cluster Mode**: The controller runs as a standard Kubernetes Deployment, reconciling CRDs into Pods and ServiceAccounts [agentteams-controller/internal/server/http.go:28-29]().

Sources: [agentteams-controller/internal/server/http.go:28-32]()

## Configuration Summary
The controller is configured via environment variables that drive its behavior and default settings.

| Variable | Purpose |
| :--- | :--- |
| `AGENTTEAMS_CONTROLLER_NAME` | Identity of the controller instance [agentteams-controller/internal/server/http.go:30]() |
| `AGENTTEAMS_DEFAULT_MODEL` | Fallback LLM model for workers |
| `AGENTTEAMS_FS_ENDPOINT` | MinIO/OSS storage endpoint for agent files [agentteams-controller/internal/server/http.go:25]() |
| `AGENTTEAMS_STORAGE_PREFIX` | Scoped storage prefix for project data [docs/usage/project-workflow-api.md:15]() |

Sources: [agentteams-controller/internal/server/http.go:25-30](), [docs/usage/project-workflow-api.md:15-17]()

---

