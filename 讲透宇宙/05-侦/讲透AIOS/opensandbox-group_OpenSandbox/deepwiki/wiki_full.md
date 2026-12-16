# Page: OpenSandbox Overview

# OpenSandbox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/api/index.md](docs/api/index.md)
- [docs/deployment/ack.md](docs/deployment/ack.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/examples/apply-patch.md](docs/examples/apply-patch.md)
- [docs/examples/client-pool-schedule.md](docs/examples/client-pool-schedule.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/guides/index.md](docs/guides/index.md)
- [docs/guides/multi-tenancy.md](docs/guides/multi-tenancy.md)
- [docs/sdks/index.md](docs/sdks/index.md)
- [examples/README.md](examples/README.md)
- [examples/client-pool-schedule/README.md](examples/client-pool-schedule/README.md)
- [examples/client-pool-schedule/go.mod](examples/client-pool-schedule/go.mod)
- [examples/client-pool-schedule/go.sum](examples/client-pool-schedule/go.sum)
- [examples/client-pool-schedule/main.go](examples/client-pool-schedule/main.go)
- [examples/client-pool-schedule/main_test.go](examples/client-pool-schedule/main_test.go)
- [examples/kimi-cli/README.md](examples/kimi-cli/README.md)
- [examples/kimi-cli/main.py](examples/kimi-cli/main.py)
- [examples/qwen-code/README.md](examples/qwen-code/README.md)
- [examples/qwen-code/main.py](examples/qwen-code/main.py)
- [manifests/examples/sandboxpool-fast-sandbox.yaml](manifests/examples/sandboxpool-fast-sandbox.yaml)

</details>



OpenSandbox is a general-purpose sandbox platform designed for AI applications, providing a unified infrastructure to execute untrusted code, manage files, and run complex workloads such as browser automation, coding agents, or desktop environments within isolated runtimes [README.md:23-28](). The platform supports running sandboxes locally with Docker and deploying at scale on Kubernetes through a consolidated sandbox API [README.md:23-28]().

The purpose of this page is to provide a high-level introduction to the platform, its architecture, major subsystems, and core use cases. For deep technical walkthroughs, consult the child pages linked at the end of this document.

Sources: [README.md:23-28]()

---

## System Architecture & Major Subsystems

OpenSandbox is architected into distinct surfaces that separate concerns across client integration, lifecycle management, runtime environments, sandbox data plane internals, and networking/security. These layers interact to deliver secure, scalable, and performant sandbox execution.

### Diagram: OpenSandbox Major Subsystems and Code Entities
```mermaid
graph TD
    subgraph "Natural Language & Client Space"
        SDKs["opensandbox.Sandbox (sdks/sandbox/python/opensandbox/sandbox.py)"]
        CLI["osb CLI (opensandbox-cli)"]
        MCP["opensandbox-mcp (opensandbox-mcp)"]
    end

    subgraph "Lifecycle Control Plane Space"
        Server["opensandbox-server FastAPI (server/opensandbox_server/main.py)"]
    end

    subgraph "Runtime Backend Space"
        Docker["DockerSandboxService (server/opensandbox_server/services/docker.py)"]
        K8s["KubernetesSandboxService (server/opensandbox_server/services/kubernetes.py)"]
        Fsb["FsbSandboxService (server/opensandbox_server/services/fsb.py)"]
    end

    subgraph "Sandbox Data Plane Space"
        Execd["execd Daemon (components/execd/main.go)"]
        Egress["Egress Sidecar (components/egress/main.go)"]
        Ingress["Ingress Gateway (components/ingress/main.go)"]
        NodeAgent["opensandbox-node-agent (components/node-agent/main.go)"]
    end

    SDKs -- "Sandbox Lifecycle REST API\n(specs/sandbox-lifecycle.yml)" --> Server
    CLI -- "Sandbox Lifecycle commands" --> Server
    MCP -- "MCP protocol" --> Server

    Server -- "Docker API / K8s CRDs" --> Docker
    Server -- "K8s Pod & Sandbox CRD management" --> K8s
    Server -- "Fast Sandbox Templates & Scheduling" --> Fsb

    SDKs -- "execd API calls to run commands/files" --> Execd
    Ingress -- "Inbound request proxying" --> Execd
    Egress -- "Outbound network enforcement\n(nftables, proxy, policy API)" --> Execd
    NodeAgent -- "CRI logs, identity enrichment" --> Server
```
Sources: [README.md:23-28](), [docs/.vitepress/config.mts:78-94]()

### Major Subsystems Overview

- **Lifecycle Control Plane (Server)**: The core orchestrator implemented as a FastAPI service in `opensandbox-server` (`server/opensandbox_server/main.py`). It exposes APIs for sandbox creation, management (pause/resume/renew), snapshots, templates, and endpoint resolution [docs/.vitepress/config.mts:127-130]().
- **Runtime Backends**: Container and microVM runtimes including `DockerSandboxService` for local container execution [README.md:25](), `KubernetesSandboxService` for Kubernetes pod/CRD orchestration [README.md:37](), and `FsbSandboxService` for high-density microVMs using Firecracker [README.md:33]().
- **Sandbox Data Plane Components**: In-sandbox daemons including `execd` (`components/execd/main.go`) for command and file execution [docs/.vitepress/config.mts:137-142](), `Egress Sidecar` (`components/egress/main.go`) for network policy enforcement [docs/.vitepress/config.mts:148-152](), `Ingress Gateway` (`components/ingress/main.go`) for reverse-proxying [docs/.vitepress/config.mts:147](), and `Node Agent` (`components/node-agent/main.go`) for runtime logging [docs/.vitepress/config.mts:139-141]().

Sources: [README.md:23-38](), [docs/.vitepress/config.mts:78-94]()

---

## Core Flows and Code Entity Mapping

The following diagrams illustrate how sandbox lifecycle and command execution bridge natural language requests to specific code entities across the system layers.

### Diagram: Sandbox Lifecycle and Command Execution Flow
```mermaid
sequenceDiagram
    participant SDK as "Client SDK (opensandbox.Sandbox)"
    participant CLI as "CLI (osb command groups)"
    participant Server as "opensandbox-server (server/opensandbox_server/main.py)"
    participant Runtime as "DockerSandboxService / KubernetesSandboxService"
    participant Execd as "execd Daemon (components/execd/main.go)"

    SDK->>Server: "POST /v1/sandboxes (Create sandbox)"
    CLI->>Server: "sandbox create command"
    Server->>Runtime: "Provision container or pod(s)"
    Runtime-->>Server: "Sandbox ready & execd listening"
    Server-->>SDK: "Sandbox metadata and endpoints"

    SDK->>Execd: "POST /v1/commands/run (Execute command)"
    Execd-->>SDK: "Stream command output logs and status"
```
Sources: [README.md:23-28](), [docs/.vitepress/config.mts:78-94]()

### Diagram: Code Entity Mapping Across Subsystems
```mermaid
graph LR
    SDK["opensandbox.Sandbox (sdks/sandbox/python/opensandbox/sandbox.py)"]
    CLI["osb CLI (opensandbox-cli)"]
    Server["opensandbox-server FastAPI app (server/opensandbox_server/main.py)"]
    DockerRT["DockerSandboxService (server/opensandbox_server/services/docker.py)"]
    K8sRT["KubernetesSandboxService (server/opensandbox_server/services/kubernetes.py)"]
    FsbRT["FsbSandboxService (server/opensandbox_server/services/fsb.py)"]
    ExecdDaemon["execd (components/execd/main.go)"]
    EgressSidecar["egress-sidecar (components/egress/main.go)"]
    IngressGate["ingress-gateway (components/ingress/main.go)"]
    NodeAgentDS["opensandbox-node-agent (components/node-agent/main.go)"]
    MCPServer["opensandbox-mcp (opensandbox-mcp)"]

    SDK -->|"Lifecycle API calls"| Server
    CLI -->|"Lifecycle commands"| Server
    MCPServer -->|"Lifecycle API & execd proxy"| Server

    Server -->|"Docker API calls"| DockerRT
    Server -->|"K8s CRD ops"| K8sRT
    Server -->|"Fsb templates & scheduling"| FsbRT

    SDK -->|"execd API"| ExecdDaemon
    IngressGate -->|"Proxy inbound HTTP/Websocket"| ExecdDaemon
    EgressSidecar -->|"Network policy enforcement"| ExecdDaemon
    NodeAgentDS -->|"Log collection, identity enrichment"| Server
```
Sources: [README.md:23-38](), [docs/.vitepress/config.mts:78-94]()

---

## Key Use Cases

OpenSandbox targets a wide range of AI and automated workloads requiring secure isolated execution:

- **Coding Agents**: Sandboxes enable AI coding assistants to edit files, execute code, and manage state safely [README.md:33, 116]().
- **Multi-language Code Execution & Data Analysis**: Using the code interpreter image and SDKs, run diverse code snippets with robust file management inside sandboxes [README.md:33, 117]().
- **Browser & Desktop Automation**: Automate web browsers (Playwright, Chrome) or full desktops within sandboxed containers or VNC sessions for testing or agent control [README.md:33, 118]().
- **Fast and Secure Runtime Environments**: Supports fast microVMs with Firecracker, secure runtime isolation via gVisor and Kata Containers, and advanced networking and credential vault integrations [README.md:33-36]().

Sources: [README.md:23-38]()

---

## Navigation & Child Pages

This page provides a high-level overview of the OpenSandbox platform. For comprehensive technical details, architecture guides, getting started instructions, and contribution guidelines, consult the following child pages:

- **1.1 Architecture Overview** — Detailed walkthrough of the six architectural surfaces: client surface, protocol surface, lifecycle control plane, runtime backends, sandbox data plane, and network/security plane [docs/.vitepress/config.mts:119-184](). For details, see [Architecture Overview](#1.1).
- **1.2 Getting Started & Examples** — Practical onboarding: running the server locally, using the CLI, and exploring bundled examples (code-interpreter, agent-sandbox, browser automation, VS Code, Windows, desktop/VNC, AKS Kata) [README.md:27-38](). For details, see [Getting Started & Examples](#1.2).
- **1.3 OpenSandbox Enhancement Proposals (OSEPs)** — Index and summary of all OSEPs with status, scope, and links to implementation [docs/.vitepress/config.mts:93](). For details, see [OpenSandbox Enhancement Proposals (OSEPs)](#1.3).
- **1.4 Contributing & Project Governance** — How to contribute: CODEOWNERS, contributing guide, governance model, AGENTS.md conventions for AI-assisted development, license verification scripts, roadmap [docs/.vitepress/config.mts:93](). For details, see [Contributing & Project Governance](#1.4).

Sources: [README.md:23-38](), [docs/.vitepress/config.mts:78-184]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/architecture/fast-sandbox/firecracker.md](docs/architecture/fast-sandbox/firecracker.md)
- [docs/architecture/fast-sandbox/index.md](docs/architecture/fast-sandbox/index.md)
- [docs/architecture/fast-sandbox/performance.md](docs/architecture/fast-sandbox/performance.md)
- [docs/architecture/fast-sandbox/scheduling.md](docs/architecture/fast-sandbox/scheduling.md)
- [docs/architecture/fast-sandbox/storage.md](docs/architecture/fast-sandbox/storage.md)
- [docs/architecture/fast-sandbox/templates.md](docs/architecture/fast-sandbox/templates.md)
- [docs/architecture/index.md](docs/architecture/index.md)
- [docs/deployment/ack.md](docs/deployment/ack.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/examples/aio-sandbox.md](docs/examples/aio-sandbox.md)
- [docs/examples/claude-code.md](docs/examples/claude-code.md)
- [docs/examples/kubernetes-pvc-volume-mount.md](docs/examples/kubernetes-pvc-volume-mount.md)
- [docs/examples/langgraph.md](docs/examples/langgraph.md)
- [docs/examples/playwright.md](docs/examples/playwright.md)
- [docs/examples/vscode.md](docs/examples/vscode.md)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [docs/guides/multi-tenancy.md](docs/guides/multi-tenancy.md)
- [docs/public/architecture/fast-sandbox/architecture.html](docs/public/architecture/fast-sandbox/architecture.html)
- [docs/public/architecture/fast-sandbox/architecture.spec.json](docs/public/architecture/fast-sandbox/architecture.spec.json)
- [docs/public/benchmarks/fast-sandbox-ack-2026-10-08.json](docs/public/benchmarks/fast-sandbox-ack-2026-10-08.json)
- [docs/public/images/architecture-overview.png](docs/public/images/architecture-overview.png)
- [docs/public/images/architecture-overview.svg](docs/public/images/architecture-overview.svg)
- [examples/README.md](examples/README.md)
- [examples/kimi-cli/README.md](examples/kimi-cli/README.md)
- [examples/kimi-cli/main.py](examples/kimi-cli/main.py)
- [examples/qwen-code/README.md](examples/qwen-code/README.md)
- [examples/qwen-code/main.py](examples/qwen-code/main.py)
- [manifests/HELM-DEPLOYMENT.md](manifests/HELM-DEPLOYMENT.md)
- [manifests/Makefile](manifests/Makefile)
- [manifests/README.md](manifests/README.md)
- [manifests/charts/base/templates/fast-sandbox-rbac.yaml](manifests/charts/base/templates/fast-sandbox-rbac.yaml)
- [manifests/charts/base/values.yaml](manifests/charts/base/values.yaml)
- [manifests/charts/ingress-gateway/templates/_helpers.tpl](manifests/charts/ingress-gateway/templates/_helpers.tpl)
- [manifests/examples/sandboxpool-fast-sandbox.yaml](manifests/examples/sandboxpool-fast-sandbox.yaml)
- [scripts/fast-sandbox-env/create-bench.py](scripts/fast-sandbox-env/create-bench.py)
- [scripts/fast-sandbox-state-root-setup.sh](scripts/fast-sandbox-state-root-setup.sh)
- [scripts/tests/test_fast_sandbox_state_root_setup.py](scripts/tests/test_fast_sandbox_state_root_setup.py)
- [server/opensandbox_server/api/proxy.py](server/opensandbox_server/api/proxy.py)
- [server/tests/test_docker_endpoint.py](server/tests/test_docker_endpoint.py)
- [server/tests/test_routes_proxy.py](server/tests/test_routes_proxy.py)

</details>



## Purpose and Scope

This page provides a detailed architectural walkthrough of the six core surfaces that comprise OpenSandbox: the client surface, the protocol surface, the lifecycle control plane, runtime backends, the sandbox data plane, and the network/security plane `[docs/architecture/index.md:24-32]`. It examines core interaction flows, control-plane orchestration, proxy routing (`[server/opensandbox_server/api/proxy.py:16-132]()`), egress enforcement, and the dual runtime model supporting both container workloads and template-backed fast-sandbox microVMs `[docs/architecture/index.md:8-33]()`.

Sources: `[docs/architecture/index.md:8-33]`, `[server/opensandbox_server/api/proxy.py:16-132]()`

---

## System Architecture

The architecture distinguishes three primary interaction paths: lifecycle management (orange path), execution and service access (blue path), and outbound controls (green path) `[docs/architecture/index.md:16-20]()`. The diagram below maps these six architectural surfaces directly to their underlying code entities, bridging natural language domain concepts to the codebase.

### OpenSandbox Architectural Surfaces

```mermaid
graph TD
  subgraph "Client_Surface"
    osb_CLI["osb cli/"]
    Sandbox_SDKs["Sandbox SDKs sdks/sandbox/"]
    MCP_Server["MCP Server sdks/mcp/sandbox/python/"]
    osb_CLI --> Sandbox_SDKs
    MCP_Server --> Sandbox_SDKs
  end

  subgraph "Protocol_Surface"
    LifecycleAPI["Lifecycle API specs/sandbox-lifecycle.yml"]
    ExecdAPI["Execd API components/execd/"]
    EgressAPI["Egress API components/egress/"]
    Sandbox_SDKs -- "v1/sandboxes" --> LifecycleAPI
    Sandbox_SDKs -- "X-EXECD-ACCESS-TOKEN" --> ExecdAPI
    Sandbox_SDKs -- "v1/policy" --> EgressAPI
  end

  subgraph "Lifecycle_Control_Plane"
    FastAPI_Server["FastAPI Server server/opensandbox_server/main.py"]
    SandboxServiceInterface["SandboxService server/opensandbox_server/services/sandbox_service.py"]
    FastAPI_Server --> SandboxServiceInterface
    LifecycleAPI --> FastAPI_Server
  end

  subgraph "Runtime_Backends"
    DockerBackend["DockerSandboxService server/opensandbox_server/services/docker/"]
    K8sBackend["KubernetesSandboxService server/opensandbox_server/services/k8s/"]
    FleetsBackend["FastSandboxService server/opensandbox_server/services/fast_sandbox/"]
    SandboxServiceInterface --> DockerBackend
    SandboxServiceInterface --> K8sBackend
    SandboxServiceInterface --> FleetsBackend
  end

  subgraph "Sandbox_Data_Plane"
    UserContainer["User Container workloads"]
    execdDaemon["execd components/execd/"]
    EgressSidecar["Egress Sidecar components/egress/"]
    TaskExecutor["TaskExecutor components/task-executor/"]
    DockerBackend -- "spawn containers" --> UserContainer
    K8sBackend -- "provision pods" --> UserContainer
    UserContainer --> execdDaemon
    UserContainer --> EgressSidecar
    UserContainer --> TaskExecutor
  end

  subgraph "Network_and_Security_Plane"
    IngressGateway["Ingress Gateway components/ingress/"]
    ProxyRouter["Proxy Router server/opensandbox_server/api/proxy.py"]
    nftablesDNS["nftables Enforcement components/egress/"]
    ProxyRouter --> IngressGateway
    IngressGateway -- "routes traffic" --> UserContainer
    EgressSidecar -- "enforces policy" --> nftablesDNS
  end
```

Sources: `[docs/architecture/index.md:26-33]`, `[server/opensandbox_server/api/proxy.py:1-45]()`

---

## 1. Client Surface

The Client Surface provides multi-language interfaces and agent integrations for interacting with OpenSandbox platforms.

- **Sandbox SDKs**: Strongly-typed client libraries in Python (`sdks/sandbox/python`), JavaScript/TypeScript (`sdks/sandbox/javascript`), Kotlin/Java (`sdks/sandbox/kotlin`), Go (`sdks/sandbox/go`), and C# (`sdks/sandbox/csharp`) `[docs/architecture/index.md:41-56]()`. These SDKs encapsulate lifecycle management, sandbox service access, command execution, file operations, and egress policy manipulation `[docs/architecture/index.md:41-65]`.
- **`osb` CLI**: A terminal utility (`cli/`) that manages day-to-day sandbox lifecycle operations, command execution, file management, egress policy controls, diagnostics, and skill installation `[docs/architecture/index.md:77-85]`.
- **MCP Server**: A Model Context Protocol implementation in `sdks/mcp/sandbox/python` allowing external AI models to interface directly with sandbox lifecycle and command APIs `[docs/architecture/index.md:86-87]`.
- **Client-Side Pooling**: Implements `PoolReconciler` and `SandboxPool` abstractions supporting warm sandbox allocation to minimize cold start latency, with staged asynchronous warmup and Redis-backed state management (OSEP-0005 and OSEP-0021) `[docs/architecture/index.md:26-26]`.

Sources: `[docs/architecture/index.md:35-87]()`

---

## 2. Protocol Surface

Contract-first API specifications define interoperability and extension points surface-wide:

- **Lifecycle API (`specs/sandbox-lifecycle.yml`)**: Defines REST endpoints for sandbox creation, listing, lifecycle actions (pause, resume, renew, delete), network policies, snapshots, endpoint resolution, and metrics ingestion `[docs/architecture/index.md:88-97]`. Authenticated primarily via API keys.
- **Execd API**: Defines in-sandbox APIs served by the `execd` daemon (`components/execd/`) supporting command execution, PTY sessions, file operations, and streaming logs `[README.md:80-108]()`.
- **Egress API**: Exposes CRUD network policy routes (e.g., `/sandboxes/{sandboxId}/networkpolicy`) implemented via FastPath or egress sidecar `[docs/architecture/index.md:89-91]`.

Sources: `[docs/architecture/index.md:88-97]`, `[server/opensandbox_server/api/proxy.py:93-114]()`

---

## 3. Lifecycle Control Plane

The lifecycle control plane manages sandbox orchestration, state persistence, and platform configuration:

- **FastAPI Server (`server/opensandbox_server/main.py`)**: Entrypoint handling HTTP requests, auth middleware, request tracing, and dispatching to lifecycle routes.
- **Configuration Model (`server/opensandbox_server/config.py`)**: TOML schema enforcement (`AppConfig`) of server runtime configuration, determining runtime types, multi-tenancy setup with tenant manifests, API key management, and runtime flags.
- **SandboxService Interface (`server/opensandbox_server/services/sandbox_service.py`)**: Abstracts lifecycle requests into backend-agnostic operations implemented by specific runtime backends like Docker, Kubernetes, or Fast Sandbox.
- **Expiration & Renew Coordinator**: Integrates with Redis to track renew intents, manage sandbox expiry timers, and enforce TTLs. Proxy routes optionally emit renew intents via `ACCESS_RENEW_HEADER` upon service access for lifecycle prolongation `[server/opensandbox_server/api/proxy.py:71-75]()`.

Sources: `[server/opensandbox_server/api/proxy.py:65-86]`, `[docs/architecture/index.md:18-18]()`

---

## 4. Runtime Backends

OpenSandbox supports multiple pluggable runtime backends implementing the `SandboxService` protocol to provision sandboxes.

### DockerSandboxService
- Implemented via `DockerSandboxService` (`server/opensandbox_server/services/docker/`) using the Docker API.
- Supports `bridge` networking mode with isolated HTTP proxies and host network mode `[server/tests/test_docker_endpoint.py:47-62]()`.
- Manages container lifecycle, image caching, access control, expiration hooks, and port allocations.

### KubernetesSandboxService
- Implemented by `KubernetesSandboxService` and workload providers (`BatchSandboxProvider`, `WorkloadProvider`) managing Pods and CRs `[docs/architecture/index.md:29-29]`.
- Supports PVC mounts, volumes, environment injection, labels, and Kubernetes-specific lifecycle operations.
- Supports pause/resume via snapshots and uses image pull secrets, port forwarding, and node affinity.

### Fast Sandbox Backend
- Integrates with the external fast-sandbox platform on Kubernetes `[docs/architecture/index.md:29-29]`.
- Uses `FastSandboxService` adapter to interface with the FastPath gRPC control plane and Fastlet pre-warmed pods `[docs/architecture/fast-sandbox/index.md:10-15]()` (OSEP-0007).
- Provides template-backed microVM runtimes for sub-100ms sandbox creation and snapshot-based pause/resume `[docs/architecture/fast-sandbox/index.md:8-10]()`.

Sources: `[docs/architecture/index.md:29-29]`, `[server/tests/test_docker_endpoint.py:47-62]()`, `[docs/architecture/fast-sandbox/index.md:10-15]()`

---

## 5. Sandbox Data Plane

The sandbox data plane comprises components running inside sandbox containers or microVMs supporting user workload execution and enforcement:

- **`execd` Daemon (`components/execd/`)**: Primary init process enabling command execution, interactive PTYs, file streaming, lifecycle hooks, signal forwarding, and metric reporting `[README.md:80-108]()`.
- **Egress Sidecar (`components/egress/`)**: Controls outbound sandbox traffic using DNS forwarding, `nftables`-based interception, local proxy modes, and enforces sandbox egress policies `[docs/architecture/index.md:20-20]`.
- **Task Executor (`components/task-executor/`)**: Runs in Kubernetes Pool pods as a sharding-aware job executor with HTTP handlers, file stores, and lifecycle management `[docs/examples/kubernetes-pvc-volume-mount.md:130-151]()`.
- **Init Containers & Helpers**: Automate propagation of binaries (`execd`, `task-executor`, `bootstrap.sh`) into shared volumes (`/opt/opensandbox`) on pod startup `[docs/examples/kubernetes-pvc-volume-mount.md:130-151]()`.

Sources: `[docs/architecture/index.md:20-20]`, `[docs/examples/kubernetes-pvc-volume-mount.md:130-151]()`

---

## 6. Network & Security Plane

This plane secures sandbox network access both inbound and outbound:

- **Ingress Gateway**: A Kubernetes ingress reverse proxy (`components/ingress/`) routing client requests to sandbox services on internal cluster IPs or through server proxy endpoints `[docs/architecture/index.md:31-31]`. Supports WebSocket proxying, token verification, auto-renew-on-access, and multi-tenant isolated routing `[server/opensandbox_server/api/proxy.py:65-86]()`.
- **Egress Policy Enforcement**: Sandbox outbound traffic is controlled by dynamic network policy models injected at runtime. Enforcement occurs via egress sidecar interception, DNS filtering, and `nftables` rulesets `[docs/architecture/index.md:20-20]`.
- **Secure Container Runtimes**: Supports hardened runtimes including Google gVisor, Kata Containers with QEMU/Cloud Hypervisor, and Firecracker microVMs `[docs/architecture/fast-sandbox/index.md:8-10]()`.

Sources: `[docs/architecture/index.md:20-20]`, `[docs/architecture/index.md:31-31]`, `[server/opensandbox_server/api/proxy.py:65-86]`, `[docs/architecture/fast-sandbox/index.md:8-10]()`

---

## Core Flows

### Sandbox Creation & Provisioning Sequence

```mermaid
sequenceDiagram
    participant Client as "SDK & CLI"
    participant Server as "opensandbox_server FastAPI"
    participant RuntimeService as "SandboxService server/opensandbox_server/services/sandbox_service.py"
    participant Backend as "DockerSandboxService or KubernetesSandboxService"
    participant KubernetesAPI as "Kubernetes API / Docker Daemon"

    Client->>Server: POST /v1/sandboxes (create sandbox)
    Server->>Server: Validate request and multi-tenancy
    Server->>RuntimeService: Create new sandbox instance
    RuntimeService->>Backend: Provision sandbox resources
    Backend->>KubernetesAPI: Create Pod/CRD or Container
    Backend-->>RuntimeService: Sandbox ready
    RuntimeService-->>Server: Sandbox created
    Server-->>Client: Return sandbox metadata and endpoints
```

Sources: `[server/opensandbox_server/api/proxy.py:28-45]`, `[server/tests/test_docker_endpoint.py:27-46]()`

### Service Proxy Flow

```mermaid
graph LR
    Client["External Client CLI/SDK"] -->|HTTP/WS Request| Proxy["proxy.router server/opensandbox_server/api/proxy.py"]
    Proxy -->|Evaluate _filter_proxy_headers| Auth["AuthMiddleware"]
    Proxy -->|Build Target URL via _build_proxy_target_url| RenewCoordinator["ProxyRenewCoordinator"]
    Proxy -->|Forward via httpx / websockets| Backend["Sandbox Backend Endpoint"]
    subgraph "Sandbox Network"
        Backend --> App["User Workload Service"]
    end
```

Sources: `[server/opensandbox_server/api/proxy.py:19-159]()`

### Network Egress Policy Flow

| Component             | Role                                | Code Entity                              |
|-----------------------|-----------------------------------|-----------------------------------------|
| **Policy Definition**  | Defines network allow/deny rules   | `NetworkPolicy` model `[server/opensandbox_server/api/proxy.py:41-45]()`     |
| **Injection**         | Converts policies into runtime rules | `apply_egress_to_spec` function `[server/opensandbox_server/api/proxy.py:41-45]()` |
| **Enforcement**       | Implements flow blocking/filtering   | `nftables` and DNS proxy components `[docs/architecture/index.md:20-20]()` |
| **Auth**              | Secures egress policy updates        | `OPEN_SANDBOX_EGRESS_AUTH_HEADER` header `[server/opensandbox_server/api/proxy.py:35-48]()`   |

Sources: `[docs/architecture/index.md:20-20]`, `[server/opensandbox_server/api/proxy.py:35-48]()`

---

# Page: Getting Started & Examples

# Getting Started & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/deer-flow.md](docs/examples/deer-flow.md)
- [docs/examples/desktop.md](docs/examples/desktop.md)
- [examples/agent-sandbox/README.md](examples/agent-sandbox/README.md)
- [examples/code-interpreter/README.md](examples/code-interpreter/README.md)
- [examples/deer-flow/Dockerfile](examples/deer-flow/Dockerfile)
- [examples/deer-flow/README.md](examples/deer-flow/README.md)
- [examples/deer-flow/enable-opensandbox](examples/deer-flow/enable-opensandbox)
- [examples/deer-flow/entrypoint.sh](examples/deer-flow/entrypoint.sh)
- [examples/deer-flow/main.py](examples/deer-flow/main.py)
- [examples/deer-flow/opensandbox-server.toml](examples/deer-flow/opensandbox-server.toml)
- [examples/desktop/main.py](examples/desktop/main.py)
- [examples/desktop/novnc_url.py](examples/desktop/novnc_url.py)
- [examples/desktop/test_novnc_url.py](examples/desktop/test_novnc_url.py)
- [kubernetes/config/samples/sandbox_v1alpha1_pool.yaml](kubernetes/config/samples/sandbox_v1alpha1_pool.yaml)
- [oseps/0004-secure-container-runtime.md](oseps/0004-secure-container-runtime.md)
- [oseps/0007-fast-sandbox-runtime-support.md](oseps/0007-fast-sandbox-runtime-support.md)
- [server/DEVELOPMENT.md](server/DEVELOPMENT.md)
- [server/README.md](server/README.md)

</details>



## Purpose and Scope

This page serves as the practical onboarding guide for OpenSandbox (`opensandbox-group/OpenSandbox`). It details how to run the OpenSandbox server locally using `Development.md`, use the terminal command-line interface, and explore bundled examples covering code interpreters, VNC desktop environments (`examples/desktop/main.py`), agent sandboxes, and DeerFlow agent integrations [server/README.md:1-3](), [examples/code-interpreter/README.md:1-3](), [docs/examples/desktop.md:6-9](), [docs/examples/deer-flow.md:6-10]().

Sources: [server/README.md:1-3](), [examples/code-interpreter/README.md:1-3](), [docs/examples/desktop.md:6-9](), [docs/examples/deer-flow.md:6-10]()

---

## Local Server Setup & Configuration

The OpenSandbox server acts as the tenant and lifecycle control plane, handling API authentication, request validation, and backend dispatching to Docker or Kubernetes runtimes [server/DEVELOPMENT.md:60-68]().

### Installation & Initialization

To run the server locally for development or quick start, initialize the configuration and start the application via `uv`:

```bash
cd OpenSandbox/server
uv sync --all-groups
cp opensandbox_server/examples/example.config.toml ~/.sandbox.toml
uv run python -m opensandbox_server.main
```

### Configuration Model

The TOML configuration file parsed by the server supports several blocks [server/DEVELOPMENT.md:16-30]():
- **`[server]`**: Binds host (`0.0.0.0`), port (`8080`), and `api_key`
- **`[log]`**: Sets logging level (e.g. `DEBUG` or `INFO`)
- **`[runtime]`**: Selects backend type (`docker` or `kubernetes`) and sets `execd_image`
- **`[docker]`**: Configures container networking (`bridge` or `host`), port ranges, and hardening options

Sources: [server/DEVELOPMENT.md:3-30]()

---

### Request Flow: Create Sandbox

```mermaid
sequenceDiagram
    participant Client as "User / SDK Client"
    participant FastAPI as "opensandbox_server.main:app"
    participant Router as "sandbox_lifecycle_router"
    participant Service as "DockerSandboxService or KubernetesSandboxService"
    participant Execd as "execd Daemon inside Sandbox"

    Client->>FastAPI: "POST /v1/sandboxes (CreateSandboxRequest)"
    FastAPI->>Router: "create_sandbox()"
    Router->>Service: "create_sandbox(request)"
    Service->>Service: "provision_container_or_pod()"
    Service->>Execd: "health_probe /ping (async)"
    Service-->>Router: "SandboxStatus RUNNING"
    Router-->>Client: "202 Accepted with Running status"

    Note over Service,Execd: "Sandbox provisioning and readiness loop"
```

*Figure 1: High-level sandbox create request flow through server layers to runtime backend.*

Sources: [server/DEVELOPMENT.md:71-78]()

---

## Using the CLI (`osb`)

The terminal command-line tool `osb` provides an interface for managing sandbox lifecycles, executing commands, transferring files, and inspecting sandbox state.

### Installation & Configuration

```bash
pip install opensandbox-cli

osb config init
osb config set connection.domain localhost:8080
osb config set connection.protocol http
osb config set connection.api_key <your-api-key>
```

### Example Commands

Create a sandbox running a Python 3.12 image with a 30-minute timeout:

```bash
osb sandbox create --image python:3.12 --timeout 30m -o json
```

Run a command inside the sandbox (replace `<sandbox-id>`):

```bash
osb command run <sandbox-id> -o raw -- python -c "print(1 + 1)"
```

Sources: [server/DEVELOPMENT.md:3-11]()

---

## Bundled Examples & Use Cases

The `examples/` directory contains complete, runnable demonstrations of core and advanced workloads [examples/code-interpreter/README.md:1-3](), [examples/agent-sandbox/README.md:1-3]().

### 1. Code Interpreter Sandbox
Demonstrates multi-language code execution and a Jupyter kernel integration for interactive code evaluation using the `opensandbox/code-interpreter` image [examples/code-interpreter/README.md:1-3]().

### 2. DeerFlow Agent Integration
Integrates [DeerFlow](https://github.com/bytedance/deer-flow) with OpenSandbox via `OpenSandboxProvider`, routing tool calls (bash, file management, search) into secure sandboxes rather than running them on the gateway host [docs/examples/deer-flow.md:6-10](), [examples/deer-flow/Dockerfile:15-28]().

### 3. Browser & Desktop (VNC)
Provides containerized examples and SDK scripts to run desktop environments with Xvfb/XFCE/x11vnc/noVNC (`examples/desktop/main.py`) [docs/examples/desktop.md:6-9](), [examples/desktop/main.py:93-117]().

Sources: [examples/code-interpreter/README.md:1-3](), [examples/agent-sandbox/README.md:1-3](), [docs/examples/desktop.md:6-9](), [examples/desktop/main.py:93-117](), [docs/examples/deer-flow.md:6-10](), [examples/deer-flow/Dockerfile:15-28]()

---

## Technical Architecture Diagrams

### Diagram 1: Natural Language Space to Code Entity Space — Sandbox Provisioning & Execution

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NLReq["User creates sandbox & runs shell command"]
        NLCode["User executes python code snippet in sandbox"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SDKCreate["opensandbox.SandboxSync.create()"]
        ServerRoute["opensandbox_server server lifecycle endpoints"]
        DockerSvc["opensandbox_server DockerSandboxService"]
        ExecdDaemon["execd HTTP /exec endpoint"]
        SDKRun["opensandbox.commands.run()"]
    end

    NLReq --> SDKCreate
    SDKCreate --> ServerRoute
    ServerRoute --> DockerSvc
    DockerSvc --> ExecdDaemon
    NLCode --> SDKRun
    SDKRun --> ExecdDaemon
```

*Figure 2: Bridging natural language intent to specific OpenSandbox server and SDK code entities.*

Sources: [server/DEVELOPMENT.md:71-78]()

---

### Diagram 2: Natural Language Space to Code Entity Space — DeerFlow & Agent Provider Workflows

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        AgentPrompt["Agent executes tool call (bash, file write/read)"]
        SandboxAcquire["Deerflow workflow requests sandbox session"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Provider["deerflow.community.opensandbox:OpenSandboxProvider"]
        SDKClient["opensandbox Python SDK SandboxSync & files/commands"]
        ServerAPI["opensandbox_server REST lifecycle endpoints"]
        RuntimeSvc["DockerSandboxService / KubernetesSandboxService"]
    end

    AgentPrompt --> Provider
    SandboxAcquire --> Provider
    Provider --> SDKClient
    SDKClient --> ServerAPI
    ServerAPI --> RuntimeSvc
```

*Figure 3: Bridging agent task execution requests to OpenSandbox provider, SDK, and server entities.*

Sources: [docs/examples/deer-flow.md:8-75](), [examples/deer-flow/Dockerfile:15-28]()

---

# Page: OpenSandbox Enhancement Proposals (OSEPs)

# OpenSandbox Enhancement Proposals (OSEPs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/images/osep-0019-node-agent-architecture.svg](docs/public/images/osep-0019-node-agent-architecture.svg)
- [oseps/0006-developer-console.md](oseps/0006-developer-console.md)
- [oseps/0015-pod-snapshot.md](oseps/0015-pod-snapshot.md)
- [oseps/0017-resilient-sdk-transport.md](oseps/0017-resilient-sdk-transport.md)
- [oseps/0019-node-agent-sandbox-collection.md](oseps/0019-node-agent-sandbox-collection.md)
- [oseps/0021-scalable-asynchronous-client-side-pool-warmup.md](oseps/0021-scalable-asynchronous-client-side-pool-warmup.md)
- [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md](oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md)
- [oseps/CONTRIBUTING.md](oseps/CONTRIBUTING.md)
- [oseps/README.md](oseps/README.md)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt)

</details>



### Purpose and Scope
OpenSandbox Enhancement Proposals (OSEPs) are formal design documents used to propose, discuss, and track major features and architectural changes within the OpenSandbox ecosystem. They serve as the authoritative mechanism for evolving platform capabilities while ensuring cross-runtime portability and SDK consistency [oseps/README.md:1-5]().

OSEPs document a breadth of platform enhancements spanning low-level networking egress policies to advanced lifecycle operations such as snapshot-based pause/resume, multi-sandbox egress control, and resource-aware oversubscription accounting [oseps/README.md:5-34](). Each OSEP articulates the problem domain, delivers a detailed technical solution, and discusses implementation specifics covering the server, data plane components (`execd`, `egress`, `ingress`), and client SDKs.

This page indexes all OSEPs from OSEP-0001 through OSEP-0026, including recent additions such as OSEP-0021 (Scalable Asynchronous Client-Side Pool Warmup), OSEP-0022 (Multi-Sandbox Egress Control Plane), OSEP-0023 (Credential-Bound TLS Interception), OSEP-0024 (Auto-Pause and Wake-on-Access for Fast Sandbox), and OSEP-0026 (Resource Oversubscription Accounting for Fast Sandbox) [oseps/README.md:7-34](). For every OSEP, the current status, scope, and high-level technical insights are summarized with pointers to key implementation files and source code locations.

Sources: [oseps/README.md:1-34]()

---

## OSEP Index

| OSEP | Title | Status | Summary |
|---|---|---|---|
| **0001** | [FQDN-based Egress Control](#osep-0001-fqdn-based-egress-control) | implemented | Domain-based allow/deny rules enforced by `egress` sidecar DNS proxy and nftables firewall [oseps/README.md:9](). |
| **0002** | [kubernetes-sigs/agent-sandbox Support](#osep-0002-kubernetes-sigs-agent-sandbox-support) | implemented | Integrates Kubernetes `agent-sandbox` as a runtime workload provider [oseps/README.md:10](). |
| **0003** | [Volume Support](#osep-0003-volume-support) | implementing | Runtime-neutral volumes for persistent storage mounts in Docker and Kubernetes sandboxes [oseps/README.md:11](). |
| **0004** | [Pluggable Secure Container Runtime Support](#osep-0004-pluggable-secure-container-runtime-support) | implemented | Configurable secure runtimes (gVisor, Kata) added at server level, transparent to SDKs [oseps/README.md:12](). |
| **0005** | [Client-Side Sandbox Pool](#osep-0005-client-side-sandbox-pool) | implemented | SDK-level pre-warmed sandbox pools to reduce sandbox startup latency [oseps/README.md:13](). |
| **0006** | [Developer Console for Sandbox Operations](#osep-0006-developer-console-for-sandbox-operations) | withdrawn | Proposed web console UI for managing sandbox lifecycles and diagnostics [oseps/README.md:14](). |
| **0007** | [Fast Sandbox Runtime Support](#osep-0007-fast-sandbox-runtime-support) | implemented | Millisecond-scale sandbox startup via gRPC Fast-Path API and in-memory registry [oseps/README.md:15](). |
| **0008** | [Pause and Resume via Rootfs Snapshot](#osep-0008-pause-and-resume-via-rootfs-snapshot) | implemented | Pause/resume sandboxes by snapshotting/restoring root filesystem state (Kubernetes only) [oseps/README.md:16](). |
| **0009** | [Auto-Renew Sandbox on Ingress Access](#osep-0009-auto-renew-sandbox-on-ingress-access) | implemented | Renew sandbox expiration TTL automatically on ingress gateway requests [oseps/README.md:17](). |
| **0010** | [OpenTelemetry Instrumentation](#osep-0010-opentelemetry-instrumentation) | implemented | Unified OTLP metrics and structured logs across data-plane Go components [oseps/README.md:18](). |
| **0011** | [Secure Access on GetEndpoint and Signed Endpoint](#osep-0011-secure-access-on-getendpoint-and-signed-endpoint) | implemented | Two-tier secure access model using static tokens and signed URLs [oseps/README.md:19](). |
| **0012** | [Credential Vault and Credential Proxy](#osep-0012-credential-vault-and-credential-proxy) | implemented | Brokered credential injection for sandbox outbound HTTP requests via egress proxy [oseps/README.md:20](). |
| **0013** | [Isolated Execution API](#osep-0013-isolated-execution-api) | implementing | API extensions for sandbox isolation via process capabilities and syscall restrictions [oseps/README.md:21](). |
| **0014** | [Multi-Tenancy Support for Kubernetes Runtime](#osep-0014-multi-tenancy-support-for-kubernetes-runtime) | implemented | Server and runtime support for multi-tenant sandbox isolation and resource quotas [oseps/README.md:22](). |
| **0015** | [Spec-Driven Pod Snapshot for Pause and Resume](#osep-0015-pod-snapshot) | implemented | Declarative pod snapshot resource model for Kubernetes pause/resume with enhanced control [oseps/README.md:23](). |
| **0016** | [Unified Umbrella Release Governance](#osep-0016-unified-umbrella-release-governance) | implemented | Centralized release automation managing all OpenSandbox component versioning and publishing [oseps/README.md:24](). |
| **0017** | [Resilient SDK Transport](#osep-0017-resilient-sdk-transport) | implementing | Enhanced SDK HTTP transport with automatic retries, backoff, and resilience under failures [oseps/README.md:25](). |
| **0018** | [execd as Sandbox Init](#osep-0018-execd-as-sandbox-init) | draft | Repurposing `execd` as PID 1 to handle signal forwarding and privilege hardening [oseps/README.md:26](). |
| **0019** | [Node Agent for Node-Level Sandbox Collection](#osep-0019-node-agent-sandbox-collection) | implementing | DaemonSet for high-throughput log/event collection from non-pooled sandbox pods [oseps/README.md:27](). |
| **0020** | [Sandbox Lifecycle Hooks](#osep-0020-sandbox-lifecycle-hooks) | implementing | Adds `preStart`, `prePause`, `postResume`, `preTerminate`, and `periodic` cron hooks [oseps/README.md:28](). |
| **0021** | [Scalable Asynchronous Client-Side Pool Warmup](#osep-0021-scalable-asynchronous-client-side-pool-warmup) | implemented | Replaces thread-per-warmup with a staged async pipeline for SDK sandbox pools [oseps/README.md:29](). |
| **0022** | [Multi-Sandbox Egress Control Plane](#osep-0022-multi-sandbox-egress-control-plane) | implementing | Identity-based egress isolation for multiple sandboxes sharing a single network stack [oseps/README.md:30](). |
| **0023** | [Credential-Bound TLS Interception](#osep-0023-credential-bound-tls-interception) | implementing | Intercepting and binding TLS traffic securely with credential assertions at transport layer [oseps/README.md:31](). |
| **0024** | [Auto-Pause and Wake-on-Access for Fast Sandbox](#osep-0024-auto-pause-and-wake-on-access-for-fast-sandbox) | implemented | Auto-pause and wake-on-access capabilities specifically targeted at fast-sandbox microVM runtimes [oseps/README.md:32](). |
| **0025** | [Credential Vault Provider SPI](#osep-0025-credential-vault-provider-spi) | draft | SPI definitions for credential vault exchange and delegated header resolution [oseps/README.md:33](). |
| **0026** | [Resource Oversubscription Accounting for Fast Sandbox](#osep-0026-resource-oversubscription-accounting-for-fast-sandbox) | implemented | Resource-aware oversubscription accounting and limit forwarding for fast-sandbox microVMs [oseps/README.md:34](). |

Sources: [oseps/README.md:7-34]()

---

## OSEP-0001: FQDN-based Egress Control

**Status:** Implemented

Introduces domain-based allow/deny egress filtering enforced by the `egress` sidecar component, which operates by intercepting DNS queries, updating allowed IP sets dynamically, and applying nftables firewall rules within the sandbox's network namespace [oseps/0001-fqdn-based-egress-control.md:37-40]().

### Implementation Highlights

- The core data model is `policy.NetworkPolicy` which specifies `allow` and `deny` rules on fully qualified domain names (FQDN) or wildcard domains [components/egress/pkg/policy/policy.go:61-66]().
- The enforcement has two key layers:
  - **DNS Proxy:** Implemented in `dnsproxy.Proxy`, this intercepts DNS queries from sandboxes, evaluates policies, and dynamically manages IP resolution sets [oseps/0001-fqdn-based-egress-control.md:95-104]().
  - **Network Filter:** nftables rules in the sandbox's network namespace are updated according to the allowed IP sets, securing outbound TCP/UDP flows at the kernel level [oseps/0001-fqdn-based-egress-control.md:101-104]().

### Diagram: Egress Policy Enforcement Data Flow

Title: Egress Policy Enforcement Data Flow
```mermaid
graph TD
  AppProcess["AppProcess"]
  dnsproxyProxy["dnsproxyProxy"]
  policyEvaluate["policyEvaluate"]
  UpstreamDNS["UpstreamDNS"]
  nftablesRules["nftablesRules"]
  nftablesIPSet["nftablesIPSet"]

  AppProcess -->|"DNS Query"| dnsproxyProxy
  dnsproxyProxy --> policyEvaluate
  policyEvaluate -->|"Allow"| UpstreamDNS
  UpstreamDNS --> nftablesIPSet
  AppProcess -->|"TCP/UDP Traffic"| nftablesRules
  nftablesRules -->|"Match Destination IP"| nftablesIPSet
  nftablesRules -->|"Allow/Deny"| AppProcess
```

Sources: [oseps/0001-fqdn-based-egress-control.md:37-110](), [components/egress/pkg/policy/policy.go:61-66]()

---

## OSEP-0003: Volume Support

**Status:** Implementing

Introduces a runtime-neutral volume model in the Lifecycle API to enable persistent storage mounts across Docker and Kubernetes sandboxes [oseps/0003-volume-and-volumebinding-support.md:29-35]().

### Implementation Details
- **Data Model:** Defined via `Volume`, `Host`, `OSSFS`, and `PVC` schema models [server/tests/test_validators.py:18-32](), [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/volume.py:36-70](). Request validation enforces path safety and naming rules [server/opensandbox_server/services/validators.py:15-131]().
- **Backend Mapping:** Supports Docker bind mounts, named volumes, and Alibaba Cloud OSS mounts (`ossfs`) [oseps/0003-volume-and-volumebinding-support.md:98-125](), [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/ossfs.py:31-52](). The `pvc` backend is runtime-neutral: mapping to Kubernetes PersistentVolumeClaims or Docker named volumes.

Sources: [oseps/0003-volume-and-volumebinding-support.md:29-125](), [server/tests/test_validators.py:18-32](), [server/opensandbox_server/services/validators.py:15-131](), [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/volume.py:36-70](), [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/ossfs.py:31-52]()

---

## OSEP-0005: Client-Side Sandbox Pool

**Status:** Implemented

Introduces an SDK-level `SandboxPool` that pre-creates and manages a target idle buffer of clean, borrowable sandboxes to reduce per-request startup latency [oseps/0005-client-side-sandbox-pool.md:49-59]().

### Implementation Details
- **State Store Abstraction:** Pluggable state store interface handling single-node and distributed pool operations [oseps/0005-client-side-sandbox-pool.md:61-68]().
- **Reconciliation & Locking:** Primary-lock ownership prevents duplicate creates across worker processes, running maintenance loops to maintain `maxIdle` targets [oseps/0005-client-side-sandbox-pool.md:132-157]().

Sources: [oseps/0005-client-side-sandbox-pool.md:49-157]()

---

## OSEP-0008: Pause and Resume via Rootfs Snapshot

**Status:** Implemented

Enables pause and resume for Kubernetes-backed sandboxes by persisting root filesystem state as an OCI image via `SandboxSnapshot` CRs [oseps/0008-pause-resume-rootfs-snapshot.md:32-37]().

### Implementation Details
- **Pause Workflow:** The server creates a `SandboxSnapshot` CR, triggering a node-local commit Job that pushes the rootfs to a registry, after which the original `BatchSandbox` is deleted to release cluster resources [oseps/0008-pause-resume-rootfs-snapshot.md:32-45]().
- **Resume Workflow:** Resolves the retained snapshot and provisions a new `BatchSandbox` with `replicas = 1`, preserving a stable public `sandboxId` [oseps/0008-pause-resume-rootfs-snapshot.md:34-45]().

Sources: [oseps/0008-pause-resume-rootfs-snapshot.md:32-96]()

---

## OSEP-0009: Auto-Renew Sandbox on Ingress Access

**Status:** Implemented

Introduces access-driven automatic expiration extension for sandboxes accessed through reverse proxy paths [oseps/0009-auto-renew-sandbox-on-ingress-access.md:36-40]().

### Implementation Details
- **Proxy Paths:** Supported via server proxy path (`/sandboxes/{sandbox_id}/proxy/{port}/...`) and ingress gateway path [oseps/0009-auto-renew-sandbox-on-ingress-access.md:116-124]().
- **Gating & Deduplication:** Combines opt-in checks, server-side eligibility rules, cooldowns, and Redis-backed queues to prevent renewal storms under high ingress QPS [oseps/0009-auto-renew-sandbox-on-ingress-access.md:76-109]().

Sources: [oseps/0009-auto-renew-sandbox-on-ingress-access.md:36-124]()

---

## OSEP-0012: Credential Vault and Credential Proxy

**Status:** Implemented

Introduces **Credential Vault** for brokered credential storage and **Credential Proxy** (via transparent `mitmproxy` in the egress sidecar) to inject scoped credentials into outbound HTTP requests without exposing plaintext secrets inside the sandbox [oseps/0012-credential-vault.md:43-47]().

### Architecture
- **Credential Vault Management:** Runs in egress sidecar, managing sandbox-local credential bindings and evaluating sandbox identity, destination, HTTP method, and path before injection [oseps/0012-credential-vault.md:43-60]().
- **Transparent Proxy:** Uses `mitmproxy` in transparent mode as Credential Proxy, injecting headers on matching requests without explicit application changes [oseps/0012-credential-vault.md:61-80]().

Sources: [oseps/0012-credential-vault.md:43-80]()

---

## OSEP-0016: Unified Umbrella Release Governance

**Status:** Implemented

Unifies release governance across all independently versioned OpenSandbox artifacts to ensure that every release carries a single semver `X.Y.Z` identity cut from the same commit and pinned in a signed Bill of Materials (BOM) [oseps/0016-unified-umbrella-release-governance.md:35-44]().

### Release Identity and Cadence
- **Unified Versioning:** Git tags and container image tags use the form `release-X.Y.Z`, while package registries employ bare semantic versions `X.Y.Z` [oseps/0016-unified-umbrella-release-governance.md:104-110]().
- **Release Cycle:** Biweekly cadence with latest-only support, no LTS [oseps/0016-unified-umbrella-release-governance.md:43-50]().

Sources: [oseps/0016-unified-umbrella-release-governance.md:35-110]()

---

## OSEP-0018: execd as Sandbox Init

**Status:** Draft

Transforms the `execd` daemon into the container init process (PID 1) inside sandboxes to manage signal forwarding, zombie reaping, and early privilege hardening [oseps/README.md:26]().

### Key Features
- **Signal Shielding:** Prevents direct `execd` termination by handling control signals [tests/python/tests/test_execd_init_e2e.py:145-146]().
- **Privilege Hardening:** Applies kernel restrictions before user code runs [oseps/README.md:26]().

Sources: [oseps/README.md:26](), [tests/python/tests/test_execd_init_e2e.py:145-146]()

---

## OSEP-0019: Node Agent for Node-Level Sandbox Collection

**Status:** Implementing

Ships a Kubernetes DaemonSet node agent that collects and enriches stdout/stderr streams and logs from non-pooled sandbox pods, applies sandbox identity metadata, and writes output to durable backends [oseps/README.md:27](), [oseps/0019-node-agent-sandbox-collection.md:44-48]().

### Architecture
- **Pipeline Pattern:** The `pipeline.Pipeline` struct composes sources, processors, and sinks [components/nodeagent/pkg/pipeline/pipeline.go:25-35]().

Sources: [oseps/README.md:27](), [oseps/0019-node-agent-sandbox-collection.md:44-48](), [components/nodeagent/pkg/pipeline/pipeline.go:25-35]()

---

## OSEP-0022: Multi-Sandbox Egress Control Plane

**Status:** Implementing

Enhances the egress sidecar to support multiple distinct sandboxes sharing a single network stack (such as fast-sandbox Fastlet Pods or bwrap isolation sessions) through identity mapping and policy scoping per sandbox subject [oseps/0022-multi-sandbox-egress-control-plane.md:42-45]().

### Core Design
- **Subject Abstraction:** Each sandbox is represented by an opaque identifier (`Subject`) owning an isolated slice of policy, credentials, and kernel rules [oseps/0022-multi-sandbox-egress-control-plane.md:42-45]().
- **Two Control Channels:** Policy rides the Sandbox CRD `actionBindings` via Sandbox Actions Handler protocols, while vault data rides a generic FastPath handler-relay RPC [oseps/0022-multi-sandbox-egress-control-plane.md:42-45]().

### Diagram: Multi-Sandbox Egress Control Plane Data Flow

Title: Multi-Sandbox Egress Control Plane Data Flow
```mermaid
graph LR
    SDK["SDK"] --> SRV["OpenSandboxServer"]
    SRV --> FP["FastPath"]
    FP -->|"1. policy (declarative)"| CRD["SandboxCRDactionBindings"]
    CRD --> C["Controller"]
    C --> F["Fastlet"]
    FP -->|"2. vault relay (sync ack)"| F
    F -->|"SET_BINDING HOOKS REMOVE_BINDING"| E["EgressPodLoopback"]
    F -->|"relay -> /vault/{uid}"| E
    E --> MEM["SubjectMemory"] --> FILE["VaultFileEmptyDir"]
```

Sources: [oseps/0022-multi-sandbox-egress-control-plane.md:42-85]()

---

## OSEP-0026: Resource Oversubscription Accounting for Fast Sandbox

**Status:** Implemented

Establishes an internal contract between the OpenSandbox server and fast-sandbox FastPath to support resource-aware oversubscription and limit forwarding on `ResourceAware` pools [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md:38-43]().

### Implementation Highlights
- **Effective Machine Shape Persistence:** Records the template's effective machine shape (CPU, memory) at build time and forwards it as `CreateSandboxRequest.resources.limits` on template-mode creates [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md:41-43]().
- **Snapshot Restore & Overcommit:** Replays recorded limits through validation gates during snapshot restoration while keeping FastPath as the sole overcommit authority that derives requests via pool ratios [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md:42-60]().

Sources: [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md:38-76]()

---

# Summary of OSEP Subsystems and Code Entities

The following diagrams bridge key OpenSandbox subsystems and design proposals to their underlying code artifacts, mapping natural language specifications to concrete code implementations.

### Diagram: Lifecycle and Pool Subsystems to Code Entities

Title: Lifecycle and Pool Subsystems to Code Entities
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL1["SandboxLifecycleAPI"]
    NL2["ClientSandboxPool"]
  end
  subgraph "CodeEntitySpace"
    CE1["server/opensandbox_server/main.py"]
    CE2["sdks/sandbox/python/src/opensandbox/client/pool.py"]
  end
  NL1 -->|"Orchestrated by"| CE1
  NL2 -->|"Managed by"| CE2
```

Sources: [oseps/README.md:1-34]()

### Diagram: Egress and Security Subsystems to Code Entities

Title: Egress and Security Subsystems to Code Entities
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NS1["EgressPolicy"]
    NS2["CredentialVault"]
  end
  subgraph "CodeEntitySpace"
    CS1["components/egress/pkg/policy/policy.go"]
    CS2["components/egress/policy_server.go"]
  end
  NS1 -->|"Parsed by"| CS1
  NS2 -->|"Enforced by"| CS2
```

Sources: [oseps/README.md:1-34]()

---

# Page: Contributing & Project Governance

# Contributing & Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/opensandbox-release-notes/SKILL.md](.agents/skills/opensandbox-release-notes/SKILL.md)
- [.agents/skills/opensandbox-release-notes/package.json](.agents/skills/opensandbox-release-notes/package.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/dependency-stability.yml](.github/workflows/dependency-stability.yml)
- [.github/workflows/ingress-test.yaml](.github/workflows/ingress-test.yaml)
- [.github/workflows/kubernetes-test.yml](.github/workflows/kubernetes-test.yml)
- [.github/workflows/sdk-tests.yml](.github/workflows/sdk-tests.yml)
- [AGENTS.md](AGENTS.md)
- [CHARTER.md](CHARTER.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [console/docs/04-deployment-checklist.md](console/docs/04-deployment-checklist.md)
- [console/docs/05-feature-matrix.md](console/docs/05-feature-matrix.md)
- [console/docs/06-build-and-deploy.md](console/docs/06-build-and-deploy.md)
- [console/docs/07-sandbox-history.md](console/docs/07-sandbox-history.md)
- [docs/.nvmrc](docs/.nvmrc)
- [docs/.vitepress/theme/Layout.vue](docs/.vitepress/theme/Layout.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/styles.css](docs/.vitepress/theme/styles.css)
- [docs/README.md](docs/README.md)
- [docs/community/contributing.md](docs/community/contributing.md)
- [docs/guides/developer-console.md](docs/guides/developer-console.md)
- [docs/guides/lifecycle-hooks.md](docs/guides/lifecycle-hooks.md)
- [docs/guides/secure-access.md](docs/guides/secure-access.md)
- [docs/public/images/secure-access.svg](docs/public/images/secure-access.svg)
- [docs/releases/1.1.0-rc.1.md](docs/releases/1.1.0-rc.1.md)
- [docs/releases/1.1.0.md](docs/releases/1.1.0.md)
- [docs/releases/1.1.1-rc.1.md](docs/releases/1.1.1-rc.1.md)
- [docs/releases/1.1.1.md](docs/releases/1.1.1.md)
- [docs/releases/1.2.0-rc.1.md](docs/releases/1.2.0-rc.1.md)
- [docs/releases/TEMPLATE.md](docs/releases/TEMPLATE.md)
- [oseps/0016-unified-umbrella-release-governance.md](oseps/0016-unified-umbrella-release-governance.md)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py)

</details>



## Purpose and Scope

This page documents the contribution workflows, project governance structures, code ownership policies, AI-assisted development conventions (`AGENTS.md`), automated license compliance tooling, and project roadmap under unified umbrella release governance (OSEP-0016) for the OpenSandbox monorepo. It serves as a technical reference for contributors, maintainers, and automated systems interacting with the repository.

Sources: [`CONTRIBUTING.md:1-42`](), `[.github/CODEOWNERS:1-25]`, `[AGENTS.md:1-31]`

---

## Contribution Workflow & Standards

The OpenSandbox project accepts contributions ranging from bug fixes and tests to feature implementations and documentation improvements. All code changes must follow structured branching, conventional commit messages, and rigorous local validation before opening pull requests.

### Branching and Commits

Contributions are developed on feature or fix branches branching off `main`:
- `feature/[name]`: New features and functional enhancements.
- `fix/[name]`: Bug fixes and corrective patches.
- `docs/[name]`: Documentation updates.
- `refactor/[name]`: Internal refactoring without behavior changes.

Commit messages must adhere to the [Conventional Commits](https://www.conventionalcommits.org/) specification with format `<type>(<scope>): <description>` (`[CONTRIBUTING.md:189-212]()`).

### Development Environment & Local Validation

Each major component defines environment requirements and tooling:
- **Server (`server/`)**: Python 3.10+, uses the `uv` package manager (`[CONTRIBUTING.md:52-55]()`).
- **Execution Daemon (`components/execd/`)**: Go 1.25+, Make, Docker (`[CONTRIBUTING.md:59-62]()`).
- **SDKs (`sdks/`)**: Python uses `uv`; Java/Kotlin requires JDK 17+ and Gradle (`[CONTRIBUTING.md:66-67]()`).

Contributors must run local validation commands (e.g., `uv sync`, `uv run pytest`, `./gradlew build`, `go build`) before creating pull requests.

Title for Diagram 1: Contribution Workflow Lifecycle
```mermaid
graph TD
  ContributorWorkspace["Contributor Workspace"] --> GitBranch["Git Branch: feature/ or fix/"]
  GitBranch --> LocalVerification["Local Verification: uv sync / gradle test / go test"]
  LocalVerification --> ConventionalCommitMessage["Conventional Commit Message"]
  ConventionalCommitMessage --> GitHubPullRequest["GitHub Pull Request"]
  GitHubPullRequest --> CODEOWNERSReviewAssignment["CODEOWNERS Review Assignment"]
```
*Figure 1: Contribution Workflow Lifecycle*

Sources: [`CONTRIBUTING.md:1-218`](), `[AGENTS.md:32-51]`

---

## Project Governance & CODEOWNERS

Project oversight, pull request reviews, architectural approvals, and maintainer promotions are managed through code ownership definitions, OpenSandbox Enhancement Proposals (OSEPs), and explicit governance rules.

### Code Ownership (`CODEOWNERS`)

The repository uses `[.github/CODEOWNERS]()` to assign automatic review requirements based on directory paths:

| Directory/Pattern           | Owners                                                                                              |
|----------------------------|---------------------------------------------------------------------------------------------------|
| `*` (fallback)             | `@jwx0925`, `@hittyt`, `@Pangjiping`, `@ninan-nn` `[.github/CODEOWNERS:4-5]()`                       |
| `server/`                   | `@Pangjiping`, `@hittyt`, `@jwx0925`, `@Generalwin`, `@ninan-nn` `[.github/CODEOWNERS:8-8]()`       |
| `components/execd/`         | `@Pangjiping`, `@hittyt`, `@ninan-nn` `[.github/CODEOWNERS:11-11]()`                                  |
| `components/ingress/`       | `@Pangjiping`, `@hittyt`, `@Generalwin`, `@Spground` `[.github/CODEOWNERS:12-12]()`                   |
| `components/egress/`        | `@Pangjiping`, `@hittyt`, `@jwx0925` `[.github/CODEOWNERS:13-13]()`                                   |
| `kubernetes/`               | `@Spground`, `@Generalwin`, `@fengcone`, `@kevinlynx`, `@ninan-nn`, `@hittyt`, `@Pangjiping` `[.github/CODEOWNERS:15-16]()` |
| `sdks/`                    | `@ninan-nn`, `@jwx0925`, `@hittyt`, `@Pangjiping` `[.github/CODEOWNERS:18-19]()`                      |
| `specs/` and `oseps/`       | Domain-specific maintainers `[.github/CODEOWNERS:21-25]()`                                          |

### OpenSandbox Enhancement Proposals (OSEPs)

Significant changes to core APIs, security models, or architectural boundaries require an OSEP. OSEPs are markdown documents in the `oseps/` directory describing proposed changes, motivation, alternatives, and impact (`[CONTRIBUTING.md:153-157]()`).

Title for Diagram 2: Subsystem Governance and Code Entity Mapping
```mermaid
graph TD
  subgraph NaturalLanguageSpace
    ControlPlaneGovernance["Control Plane Governance"]
    KubernetesOrchestration["Kubernetes Orchestration"]
    SDKDevelopment["SDK Ecosystem Development"]
  end

  subgraph CodeEntitySpace
    ServerDir["server/ (.github/CODEOWNERS:8)"]
    KubernetesDir["kubernetes/ (.github/CODEOWNERS:16)"]
    SdksDir["sdks/ (.github/CODEOWNERS:19)"]
  end

  ControlPlaneGovernance -->|Managed by @Pangjiping @hittyt| ServerDir
  KubernetesOrchestration -->|Managed by @Spground @Generalwin| KubernetesDir
  SDKDevelopment -->|Managed by @ninan-nn @jwx0925| SdksDir
```
*Figure 2: Subsystem Governance and Code Entity Mapping*

Sources: `[.github/CODEOWNERS:1-25]`, [`CONTRIBUTING.md:150-158]()`, `[AGENTS.md:20-31]`

---

## AI-Assisted Development Conventions (`AGENTS.md`)

OpenSandbox governs AI-assisted development via `AGENTS.md` files at root and subdirectory levels, defining clear agent workflows, local routing, and conventions to maintain safety, consistency, and code quality (`[AGENTS.md:1-31]()`).

### Core Principles and Guardrails

- **Think Before Coding**: Surface ambiguities and validate assumptions before implementation (`[AGENTS.md:36-36]()`).
- **Simplicity First**: Implement minimal viable changes, avoiding speculative or generalized abstractions (`[AGENTS.md:37-37]()`).
- **Surgical Changes**: Modify only the necessary files and lines, maintaining local style (`[AGENTS.md:38-38]()`).
- **Contract Enforcement**: Treat `specs/*` as the authoritative API contract sources; ensure alignment between specs, implementation, SDKs, documentation, and CLI (`[AGENTS.md:45-50]()`).

### Documentation Ownership Rules

OpenSandbox enforces single source of truth for documentation types:
- User and operations docs go under `docs/` (`[AGENTS.md:79-79]()`).
- Root README sits at repo root `README.md` (`[AGENTS.md:72-72]()`).
- Package READMEs stay in package directories (`[AGENTS.md:73-73]()`).

Sources: `[AGENTS.md:1-115]`

---

## License Verification & Automation

OpenSandbox enforces Apache 2.0 licensing compliance through automated scripts for verifying and adding license headers.

### Verification Script Behavior

The verification script inspects tracked files via `git ls-files`, skips ignored paths (`LICENSE`, `NOTICE`, `docs/`), validates file extensions and baselines, and verifies license header compliance.

Title for Diagram 3: License Verification and Code Entity Pipeline
```mermaid
graph TD
  subgraph NaturalLanguageSpace
    LicenseComplianceCheck["License Compliance Check"]
  end

  subgraph CodeEntitySpace
    VerifyScript["scripts/verify-license.sh"]
    GitLsFilesCmd["git ls-files"]
  end

  LicenseComplianceCheck -->|Executes| VerifyScript
  VerifyScript -->|Inspects files via| GitLsFilesCmd
  GitLsFilesCmd -->|Passes/Fails validation| ExitCode["Exit Code 0 or 1"]
```
*Figure 3: License Verification and Code Entity Pipeline*

Sources: `[.github/CODEOWNERS:1-25]`, [`CONTRIBUTING.md:1-218`]()

---

## Project Roadmap & Release Governance

OpenSandbox advances via coordinated efforts across core subsystems under unified umbrella release governance (`[oseps/0016-unified-umbrella-release-governance.md:1-40]()`), where every release artifact carries a synchronized version identifier (`X.Y.Z`) and signed Bill of Materials (`[docs/releases/1.1.0.md:1-5]()`).

Title for Diagram 4: Roadmap Areas Mapped to Code Entities
```mermaid
graph TD
  subgraph NaturalLanguageSpace
    ControlPlane["Control Plane & Server"]
    RuntimeBackends["Runtime Backends"]
    DataPlane["Sandbox Data Plane"]
    SDKEcosystem["Multi-Language SDKs"]
    CLITooling["CLI Tooling"]
  end

  subgraph CodeEntitySpace
    ServerApp["server/opensandbox_server (FastAPI)"]
    DockerService["server/opensandbox_server/services/docker"]
    K8sService["server/opensandbox_server/services/kubernetes"]
    ExecdDaemon["components/execd (Go Gin)"]
    EgressSidecar["components/egress (nftables proxy)"]
    IngressGateway["components/ingress (reverse proxy)"]
    PythonSdkPkg["sdks/sandbox/python"]
    KotlinSdkPkg["sdks/sandbox/kotlin"]
    GoSdkMod["sdks/sandbox/go"]
    CliOsb["cli/osb"]
  end

  ControlPlane -->|Implemented by| ServerApp
  RuntimeBackends -->|Docker backend| DockerService
  RuntimeBackends -->|Kubernetes backend| K8sService
  DataPlane -->|execd daemon| ExecdDaemon
  DataPlane -->|egress sidecar| EgressSidecar
  DataPlane -->|ingress gateway| IngressGateway
  SDKEcosystem -->|Python client| PythonSdkPkg
  SDKEcosystem -->|Kotlin client| KotlinSdkPkg
  SDKEcosystem -->|Go module| GoSdkMod
  CLITooling -->|CLI client| CliOsb
```
*Figure 4: Roadmap Areas Mapped to Code Entities*

Sources: `[AGENTS.md:1-19]`, [`CONTRIBUTING.md:38-41`](), `[docs/releases/1.1.0.md:1-8]()`, `[oseps/0016-unified-umbrella-release-governance.md:1-40]()`

---

This page should be referenced for understanding the processes and tooling for contributing to OpenSandbox, how code is reviewed and owned, AI workflow conventions for large PRs and AI-assisted editing, license compliance mechanisms, and the broad project direction.

Sources: `[AGENTS.md:1-117]`, [`CONTRIBUTING.md:1-221`](), `[.github/CODEOWNERS:1-25]`, `[docs/releases/1.1.0.md:1-8]()`, `[oseps/0016-unified-umbrella-release-governance.md:1-115]()`

---

# Page: Lifecycle Control Plane (Server)

# Lifecycle Control Plane (Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/README.md](server/README.md)
- [server/configuration.md](server/configuration.md)
- [server/opensandbox_server/cli.py](server/opensandbox_server/cli.py)
- [server/opensandbox_server/config.py](server/opensandbox_server/config.py)
- [server/opensandbox_server/main.py](server/opensandbox_server/main.py)
- [server/opensandbox_server/middleware/auth.py](server/opensandbox_server/middleware/auth.py)
- [server/opensandbox_server/middleware/date_header.py](server/opensandbox_server/middleware/date_header.py)
- [server/tests/test_auth_middleware.py](server/tests/test_auth_middleware.py)
- [server/tests/test_config.py](server/tests/test_config.py)
- [server/tests/test_routes.py](server/tests/test_routes.py)
- [server/tests/testdata/config.toml](server/tests/testdata/config.toml)

</details>



The OpenSandbox Server is a production-grade **FastAPI** application (`opensandbox_server.main`) serving as the central orchestrator for managing sandbox lifecycles [server/opensandbox_server/main.py:16-20](). It exposes a REST API to handle sandbox provisioning, runtime control, pause/resume, and deletion, abstracting over multiple container and microVM runtimes.

This server acts as the lifecycle control plane, bridging client SDKs and CLI tools with low-level runtime backends and cluster APIs. It enforces robust authentication, multi-tenancy, state persistence, renewal policies, and background integration loops such as OSEP-0024 idle-pause sweeping (`IdlePauseSweeper`) [server/opensandbox_server/main.py:35]().

For a detailed breakdown, see the child pages: [Server Configuration & Startup](#2.1), [Lifecycle API & Schema](#2.2), [Docker Runtime Backend](#2.3), [Kubernetes Runtime Backend](#2.4), [Snapshot & Pause/Resume](#2.5), [Diagnostics & DevOps API](#2.6), and [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

---

## 1. System Role & Architecture

The server functions as the lifecycle control plane responsible for mediating all lifecycle operations of sandboxes. Its main roles include:

- **Authentication & Authorization**: Uses `AuthMiddleware` (`opensandbox_server.middleware.auth.AuthMiddleware`) to validate API keys, supporting single-tenant mode and multi-tenant mode with pluggable `TenantProvider` implementations (`FileTenantProvider`, `HTTPTenantProvider`) [server/opensandbox_server/main.py:67-89]() [server/opensandbox_server/middleware/auth.py:40-77]().
- **Request Validation**: Employs Pydantic models (`AppConfig` in `opensandbox_server.config`) for rigorous schema validation of configuration and lifecycle requests [server/opensandbox_server/config.py:35-43]().
- **Lifecycle Coordination**: Orchestrates sandbox creation, updates, pause/resume, and deletion via `sandbox_service` and `snapshot_service` [server/opensandbox_server/main.py:107]().
- **Background Integrations**: Manages background worker routines such as the renew-intent consumer (`start_renew_intent_consumer`) [server/opensandbox_server/main.py:36]() and idle-pause sweeper (`start_idle_pause_sweeper`) [server/opensandbox_server/main.py:35]().

### Control Plane Component Architecture

```mermaid
graph TD
  subgraph "API_Layer [opensandbox_server.api]"
    lifecycle_py["lifecycle.py"] -- "REST endpoints" --> lifecycle_router["router"]
    devops_py["devops.py"] -- "Diagnostics API" --> devops_router["devops_router"]
    proxy_py["proxy.py"] -- "Proxy endpoints" --> proxy_router["proxy_router"]
    pool_py["pool.py"] -- "Pool management API" --> pool_router["pool_router"]
  end

  subgraph "Core_Services [opensandbox_server.services]"
    sandbox_service["SandboxService Interface"]
    docker_sandbox_service["DockerSandboxService"]
    k8s_sandbox_service["KubernetesSandboxService"]
    fsb_sandbox_service["FastSandboxService"]
    snapshot_service["SnapshotService"]
  end

  subgraph "Startup_And_Config [opensandbox_server]"
    app_config["load_config() AppConfig"]
    startup_lifespan["lifespan(app) AsyncContextManager"]
    idle_sweeper["IdlePauseSweeper"]
  end

  lifecycle_router --> sandbox_service
  pool_router --> k8s_sandbox_service
  sandbox_service --> docker_sandbox_service
  sandbox_service --> k8s_sandbox_service
  sandbox_service --> fsb_sandbox_service
  lifecycle_router --> snapshot_service
  startup_lifespan --> app_config
  startup_lifespan --> idle_sweeper
```

Sources:
- [server/opensandbox_server/main.py:34-108]()
- [server/opensandbox_server/config.py:35-43]()

---

## 2. Configuration Model & Startup Sequence

The server configuration centers on a TOML schema parsed into `AppConfig` [server/opensandbox_server/config.py:35-43](), covering server settings (`ServerConfig`), runtime backend selection (`RuntimeConfig`), networking, renewal policies, and tenant providers [server/opensandbox_server/main.py:62-89]() [server/opensandbox_server/config.py:176-203]().

At startup, FastAPI initializes via an async `lifespan` context (`lifespan(app)`), performing API key validation, tenant provider startup, tenant namespace validation for Kubernetes backends (`validate_tenant_namespaces_on_startup`), and starting background task loops like idle-pause sweeping and renew-intent processing [server/opensandbox_server/main.py:134-165]().

### Server Startup & Initialization Flow

```mermaid
graph TD
  Start["FastAPI app instance"] --> LoadConfig["load_config() AppConfig"]
  LoadConfig --> ConfigureLogging["configure_logging(app_config.log)"]
  ConfigureLogging --> ValidateTenants["validate_tenant_config(app_config)"]
  ValidateTenants --> LifespanContext["lifespan(app) AsyncContextManager"]
  
  LifespanContext --> CheckAPIKey["api_key_confirm()"]
  LifespanContext --> TenantProviderStart["tenant_provider.start()"]
  LifespanContext --> NamespaceValidation["validate_tenant_namespaces_on_startup()"]
  LifespanContext --> RuntimeCheck["validate_secure_runtime_on_startup()"]
  LifespanContext --> BackgroundWorkers["start_idle_pause_sweeper() & start_renew_intent_consumer()"]
```

Sources:
- [server/opensandbox_server/main.py:61-165]()
- [server/opensandbox_server/config.py:35-43]()

For a deep dive into configuration blocks, CLI entrypoints (`cli.py`), startup guards, middleware stacks (`AuthMiddleware`, `DateHeaderMiddleware`), and multi-tenancy (`tenants.toml`), see [Server Configuration & Startup](#2.1).

---

## 3. Lifecycle REST API & Schema

The server implements the sandbox lifecycle contract by exposing REST endpoints through FastAPI routers (`opensandbox_server.api.lifecycle`) [server/opensandbox_server/main.py:107]() and related modules.

- **Endpoints**: Covers sandbox CRUD operations, pause/resume state transitions, expiration renewal (`RenewSandboxExpirationRequest`), endpoint discovery, metadata patching, snapshots, and proxy endpoints [server/opensandbox_server/main.py:104-110]().
- **Validation**: Strict Pydantic models validate all incoming payloads [server/opensandbox_server/config.py:35-43]().
- **Middleware Stack**: Includes `AuthMiddleware`, `DateHeaderMiddleware`, `HttpMetricsMiddleware`, and `RequestIdMiddleware` [server/opensandbox_server/main.py:113-116]() [server/opensandbox_server/middleware/auth.py:40-46]() [server/opensandbox_server/middleware/date_header.py:24-26]().

For detailed endpoint specifications and Pydantic schema references, see [Lifecycle API & Schema](#2.2).

Sources:
- [server/opensandbox_server/main.py:104-116]()
- [server/opensandbox_server/middleware/auth.py:40-61]()

---

## 4. Pluggable Runtime Backends

OpenSandbox server supports pluggable runtime backends abstracted behind the `SandboxService` interface.

| Backend | Implementation Class | Typical Use Case |
| ------- | -------------------- | ---------------- |
| **Docker** | `DockerSandboxService` | Local development, single-node testing, image-backed environments. |
| **Kubernetes** | `KubernetesSandboxService` | Scalable production clusters, multi-tenant isolation, custom WorkloadProviders. |
| **Fast Sandbox (Fsb)** | `FastSandboxService` | MicroVM-backed high-density sandboxes using Firecracker, fast templates, and FastPath v2 API (`FastPathClient`). |

The runtime choice is resolved at startup from `app_config.runtime.type` [server/opensandbox_server/main.py:147-159]().

### Runtime Backend Resolution

```mermaid
graph LR
  AppConfig["AppConfig.runtime.type"]
  AppConfig -- "docker" --> DockerSandbox["DockerSandboxService"]
  AppConfig -- "kubernetes" --> K8sSandbox["KubernetesSandboxService"]
  AppConfig -- "fsb" --> FsbSandbox["FastSandboxService"]
  
  DockerSandbox --> SandboxService["SandboxService Interface"]
  K8sSandbox --> SandboxService
  FsbSandbox --> SandboxService
```

Sources:
- [server/opensandbox_server/main.py:147-159]()
- [server/opensandbox_server/config.py:35-43]()

For implementation details, see [Docker Runtime Backend](#2.3), [Kubernetes Runtime Backend](#2.4), and [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

---

## 5. Snapshot System & Pause/Resume Support

The server facilitates sandbox snapshots and pause/resume functionality across runtimes:
- **Snapshot Service**: Manages capturing, storing, and restoring sandbox root filesystem snapshots and VM states (`snapshot_service`) [server/opensandbox_server/main.py:107]().
- **State Machine**: Coordinates pause and resume lifecycle transitions with generation fencing.
- **Migration Tooling**: Supports migrating records between storage backends via repository factories and CLI subcommands (`migrate-snapshots` in `opensandbox_server.cli`) [server/opensandbox_server/cli.py:113-134]().

For comprehensive coverage, see [Snapshot & Pause/Resume](#2.5).

Sources:
- [server/opensandbox_server/main.py:107]()
- [server/opensandbox_server/cli.py:113-134]()

---

## 6. Diagnostics & DevOps API

The server exposes a diagnostics and operational API under `devops_router`, supplementing lifecycle functionality with troubleshooting and observability endpoints [server/opensandbox_server/main.py:104]().
- **OpenTelemetry Metrics**: Integration hooks for OTLP metrics setup and shutdown (`setup_otel_metrics`, `shutdown_otel_metrics`) [server/opensandbox_server/main.py:111]().
- **Structured Logging**: Configured via `configure_logging()` [server/opensandbox_server/main.py:37]() to control verbosity and formats across control plane components.

For more details, refer to [Diagnostics & DevOps API](#2.6).

Sources:
- [server/opensandbox_server/main.py:37, 104, 111]()

---

## 7. Fast Sandbox (Fsb) Runtime & Templates

The fast-sandbox microVM runtime (`FastSandboxService`) integrates with Firecracker microVMs, `FastSandboxTemplateService`, golden-image templates, and checkpointing/scheduling architectures to provide high-performance isolated sandbox execution.

For details, see [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

Sources:
- [server/opensandbox_server/main.py:16-20]()

---

## Links to Child Pages

- [Server Configuration & Startup](#2.1) — Configuration schema (`AppConfig`), CLI entry, startup guards, middleware stack, tenant multi-tenancy.
- [Lifecycle API & Schema](#2.2) — REST lifecycle endpoints, authentication, Pydantic schemas, proxy routes.
- [Docker Runtime Backend](#2.3) — Lifecycle service implementation for Docker including container and volume management.
- [Kubernetes Runtime Backend](#2.4) — Kubernetes sandbox lifecycle using CRDs, workload providers, pools and controllers.
- [Snapshot & Pause/Resume](#2.5) — Snapshot service, store abstractions, migration, pause/resume state machines.
- [Diagnostics & DevOps API](#2.6) — Diagnostics router, Kubernetes mixins, structured logs/events, OpenTelemetry integration.
- [Fast Sandbox (Fsb) Runtime & Templates](#2.7) — Fast sandbox microVM support using Firecracker, templates, and scheduling.

---

# Page: Server Configuration & Startup

# Server Configuration & Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/configuration.md](server/configuration.md)
- [server/opensandbox_server/cli.py](server/opensandbox_server/cli.py)
- [server/opensandbox_server/config.py](server/opensandbox_server/config.py)
- [server/opensandbox_server/main.py](server/opensandbox_server/main.py)
- [server/opensandbox_server/middleware/auth.py](server/opensandbox_server/middleware/auth.py)
- [server/opensandbox_server/middleware/date_header.py](server/opensandbox_server/middleware/date_header.py)
- [server/opensandbox_server/repositories/snapshots/sqlite.py](server/opensandbox_server/repositories/snapshots/sqlite.py)
- [server/opensandbox_server/services/k8s/provider_common.py](server/opensandbox_server/services/k8s/provider_common.py)
- [server/opensandbox_server/services/snapshot_repository.py](server/opensandbox_server/services/snapshot_repository.py)
- [server/opensandbox_server/tenants/__init__.py](server/opensandbox_server/tenants/__init__.py)
- [server/opensandbox_server/tenants/file_provider.py](server/opensandbox_server/tenants/file_provider.py)
- [server/opensandbox_server/tenants/http_provider.py](server/opensandbox_server/tenants/http_provider.py)
- [server/opensandbox_server/tenants/provider.py](server/opensandbox_server/tenants/provider.py)
- [server/tests/k8s/test_provider_common.py](server/tests/k8s/test_provider_common.py)
- [server/tests/test_auth_middleware.py](server/tests/test_auth_middleware.py)
- [server/tests/test_config.py](server/tests/test_config.py)
- [server/tests/test_routes.py](server/tests/test_routes.py)
- [server/tests/test_snapshot_repository_sqlite.py](server/tests/test_snapshot_repository_sqlite.py)
- [server/tests/test_tenants.py](server/tests/test_tenants.py)
- [server/tests/testdata/config.toml](server/tests/testdata/config.toml)

</details>



This page covers the configuration model, entrypoint execution, validation guards, middleware stack, and background processing systems for the OpenSandbox server lifecycle control plane (`opensandbox-server`).

---

## Purpose & Scope

The OpenSandbox server acts as the primary orchestration and lifecycle control plane for sandboxes. Implemented as a high-performance FastAPI application, it handles REST API requests, translates sandbox specs into concrete container or virtual machine workloads (Docker or Kubernetes), governs authentication and multi-tenancy, and processes background tasks such as expiration renewals.

Sources: [server/opensandbox_server/config.py:15-32](), [server/configuration.md:1-4]()

---

## AppConfig: TOML Schema & Detailed Configuration Blocks

The server configuration is encapsulated within the Pydantic model `AppConfig`, defined in `server/opensandbox_server/config.py`. The configuration is typically loaded from a TOML file located at `~/.sandbox.toml` by default, or from a path overridden by the `SANDBOX_CONFIG_PATH` environment variable [server/opensandbox_server/config.py:52-54](), [server/configuration.md:5-7]().

### Overview of Key Configuration Blocks

| TOML Section / Block      | Pydantic Model             | Description & Key Fields                                                                                                                                                |
|--------------------------|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `[server]`               | `ServerConfig`             | Defines HTTP API binding (`host`, `port`), authentication (`api_key`), and Uvicorn tuning options such as `limit_concurrency` (max concurrent connections), `thread_pool_size` (for sync handler concurrency), and graceful shutdown timeouts [server/configuration.md:56-72](). |
| `[runtime]`              | `RuntimeConfig`            | Chooses runtime backend type: `"docker"` or `"kubernetes"`. Specifies the `execd_image` and whether to run `execd_run_as_init` (OSEP-0018) [server/configuration.md:96-103](). |
| `[docker]`               | `DockerConfig`             | Docker-specific runtime settings: `network_mode`, Linux capabilities dropped from containers, seccomp profile, and `pids_limit` [server/configuration.md:106-119](). |
| `[renew_intent]`         | `RenewIntentRedisConfig`   | Auto-renew on access via Redis-backed queue consumer (`enabled`, `dsn`, `queue_key`, `consumer_concurrency`) [server/opensandbox_server/config.py:176-203](). |

Sources: [server/opensandbox_server/config.py:176-203](), [server/configuration.md:34-119]()

---

### AppConfig Class Structure Diagram

Title: "AppConfig Pydantic Model Hierarchy"
```mermaid
classDiagram
    direction TB
    class AppConfig {
        +ServerConfig server
        +RuntimeConfig runtime
        +DockerConfig docker
        +KubernetesRuntimeConfig kubernetes
        +AgentSandboxConfig agent_sandbox
        +TenantsConfig tenants
        +IngressConfig ingress
        +EgressConfig egress
        +StorageConfig storage
        +StoreConfig store
        +SecureRuntimeConfig secure_runtime
        +RenewIntentRedisConfig renew_intent
        +OtelConfig otel
    }

    class RenewIntentRedisConfig {
        +bool enabled
        +str dsn
        +str queue_key
        +int consumer_concurrency
    }

    AppConfig *-- RenewIntentRedisConfig
```

Sources: [server/opensandbox_server/config.py:176-203]()

---

## CLI Entrypoint and Startup Guards

### CLI Entrypoint (`opensandbox-server`)

The main CLI entrypoint is implemented in `server/opensandbox_server/cli.py`. This CLI is responsible for loading configuration, running subcommands, and ultimately starting the server using Uvicorn [server/opensandbox_server/cli.py:72-144]().

Key commands include:
- `init-config`: Generates example config files or a full configuration skeleton for users to customize [server/opensandbox_server/cli.py:89-111]().
- `migrate-snapshots`: Migrates snapshots from SQLite to PostgreSQL stores, supporting backend upgrades [server/opensandbox_server/cli.py:113-134](), [server/opensandbox_server/repositories/snapshots/sqlite.py:39-48]().
- Supports `--reload` flag for development mode enabling automatic server reload on code changes [server/opensandbox_server/cli.py:82-85](). 

Sources: [server/opensandbox_server/cli.py:72-144](), [server/opensandbox_server/repositories/snapshots/sqlite.py:39-48]()

### Startup Guards and Validation Logic

In the FastAPI app lifecycle’s `lifespan` context extracted from `server/opensandbox_server/main.py`, several startup validation checks ensure security and operational stability before serving traffic [server/opensandbox_server/main.py:135-180]():

1. **API Key Confirmation:**
   - If the API key is not set and there is no multi-tenancy, the server requires an explicit interactive or environment acknowledgment allowing running without authentication via `api_key_confirm` [server/opensandbox_server/main.py:136-143]().
   
2. **Tenant Provider Initialization:**
   - Builds a tenant provider implementation if tenants are configured, instantiating either a file-based or HTTP-based provider that maps API keys to namespaces [server/opensandbox_server/main.py:67-89]().

3. **Tenant Namespace Validation:**
   - For Kubernetes runtime backends, validates that all tenant namespaces exist in the cluster before serving requests [server/opensandbox_server/main.py:144-158]().

Sources: [server/opensandbox_server/main.py:61-158](), [server/opensandbox_server/cli.py:72-144]()

---

## Multi-Tenancy Configuration (OSEP-0014)

OpenSandbox supports multi-tenant deployments where a single server instance can serve multiple logical tenants, each mapped dynamically to Kubernetes namespaces, enabling secure isolation of sandbox workloads.

### Tenant Providers

- **FileTenantProvider**:
  - Managed in `server/opensandbox_server/tenants/file_provider.py`.
  - Watches a local `tenants.toml` file to map API keys to associated namespaces [server/opensandbox_server/tenants/file_provider.py:88-147]().
  - Supports hot-reloading on file changes and in-memory caching [server/opensandbox_server/tenants/file_provider.py:177-195]().
  
- **HTTPTenantProvider**:
  - Managed in `server/opensandbox_server/tenants/http_provider.py`.
  - Queries a configured HTTP endpoint to retrieve tenant info [server/opensandbox_server/tenants/http_provider.py:82-140]().
  - Implements request coalescing (`_FlightEvent`) and caches results with TTL [server/opensandbox_server/tenants/http_provider.py:75-114]().

### Tenants TOML Schema (Example)

```toml
[[tenants]]
name = "team-a"
namespace = "sandbox-ns-a"
api_keys = ["key-1", "key-2"]
```

Sources: [server/opensandbox_server/tenants/file_provider.py:45-77](), [server/opensandbox_server/tenants/http_provider.py:59-140]()

---

## Middleware Stack

The server's FastAPI application configures a layered middleware stack that enhances observability, request tracing, and enforces authentication policies.

| Middleware                    | Role                                                                                  | Order           |
|------------------------------|---------------------------------------------------------------------------------------|-----------------|
| `RequestIdMiddleware`         | Attaches an `X-Request-ID` header to all responses and inserts it into log contexts.  | Outer           |
| `HttpMetricsMiddleware`       | Monitors HTTP-level metrics (requests, latency, response code counts) for Prometheus/OTEL. | Middle          |
| `AuthMiddleware`              | Validates the API key or delegates to TenantProvider for multi-tenancy key checks; rejects unauthorized requests [server/tests/test_auth_middleware.py:118-145](). | Inner           |
| `DateHeaderMiddleware`        | Ensures every response (including errors) contains the standard HTTP `Date` header via `_DateHeaderFastAPI` [server/opensandbox_server/main.py:128-133](). | Global (wraps ASGI app) |

Sources: [server/opensandbox_server/main.py:114-134](), [server/tests/test_auth_middleware.py:118-145]()

---

## Renew-Intent Consumer

To prevent sandboxes from expiring while clients actively use them, OpenSandbox implements a "renew-intent" background consumer that asynchronously extends sandbox expiration times based on traffic observed by the ingress gateway proxy.

1. The ingress gateway detects active sandbox traffic and pushes the sandbox ID to a Redis list (`opensandbox:renew:intent`) [server/opensandbox_server/config.py:193-197]().
2. The `AccessRenewController` processes expiration renewals via `_try_renew_sync` or `renew_after_gates` [server/opensandbox_server/integrations/renew_intent/controller.py:49-143]().
3. Upon receiving a sandbox ID, the consumer invokes `sandbox_service.renew_expiration` to extend the sandbox's TTL [server/opensandbox_server/integrations/renew_intent/controller.py:109-111]().

Sources: [server/opensandbox_server/config.py:176-203](), [server/opensandbox_server/integrations/renew_intent/controller.py:49-148]()

---

## Natural Language to Code Entity Mappings

### Configuration & Startup Code Mapping

Title: "Configuration & Startup Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CFG["TOML Configuration"]
        GUARD["Startup Safety Checks"]
        TENANT["Multi-Tenancy OSEP-0014"]
    end

    subgraph "CodeEntitySpace"
        AC["AppConfig"]
        LS["lifespan"]
        FTP["FileTenantProvider"]
        HTP["HTTPTenantProvider"]
    end

    CFG --> AC
    GUARD --> LS
    TENANT --> FTP
    TENANT --> HTP
```

Sources: [server/opensandbox_server/config.py:176-203](), [server/opensandbox_server/main.py:67-89](), [server/opensandbox_server/tenants/file_provider.py:88-105](), [server/opensandbox_server/tenants/http_provider.py:82-105]()

---

### Renew-Intent Architecture Mapping

Title: "Renew-Intent Architecture Mapping"
```mermaid
sequenceDiagram
    participant GW as "IngressGateway"
    participant RD as "RenewIntentRedisConfig"
    participant ARC as "AccessRenewController"
    participant SS as "SandboxService"

    GW->>RD: "LPUSH opensandbox:renew:intent"
    ARC->>RD: "BRPOP consumer_concurrency"
    RD-->>ARC: "intent payload"
    ARC->>SS: "renew_expiration(sandbox_id, req)"
```

Sources: [server/opensandbox_server/config.py:176-203](), [server/opensandbox_server/integrations/renew_intent/controller.py:137-148]()

---

# Summary

This page detailed the server's configuration via the typed TOML schema (`AppConfig`), the CLI entrypoint orchestration, the startup validation guards for security and tenant correctness, the core middleware stack, the asynchronous renew-intent consumer mechanism, and multi-tenancy support.

Sources in this page include:
- `server/configuration.md`
- `server/opensandbox_server/config.py`
- `server/opensandbox_server/cli.py`
- `server/opensandbox_server/main.py`
- `server/opensandbox_server/tenants/file_provider.py`
- `server/opensandbox_server/tenants/http_provider.py`
- `server/opensandbox_server/integrations/renew_intent/controller.py`
- `server/tests/test_auth_middleware.py`

---

# Page: Lifecycle API & Schema

# Lifecycle API & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/index.md](docs/architecture/index.md)
- [docs/examples/aio-sandbox.md](docs/examples/aio-sandbox.md)
- [docs/examples/claude-code.md](docs/examples/claude-code.md)
- [docs/examples/kubernetes-pvc-volume-mount.md](docs/examples/kubernetes-pvc-volume-mount.md)
- [docs/examples/langgraph.md](docs/examples/langgraph.md)
- [docs/examples/playwright.md](docs/examples/playwright.md)
- [docs/examples/vscode.md](docs/examples/vscode.md)
- [docs/guides/egress-upstream-proxy.md](docs/guides/egress-upstream-proxy.md)
- [docs/guides/secure-container.md](docs/guides/secure-container.md)
- [docs/public/images/architecture-overview.png](docs/public/images/architecture-overview.png)
- [docs/public/images/architecture-overview.svg](docs/public/images/architecture-overview.svg)
- [kubernetes/test/e2e_runtime/gvisor/gvisor_test.go](kubernetes/test/e2e_runtime/gvisor/gvisor_test.go)
- [kubernetes/test/e2e_runtime/gvisor/suite_test.go](kubernetes/test/e2e_runtime/gvisor/suite_test.go)
- [kubernetes/test/e2e_runtime/gvisor/testdata/runtimeclass.yaml](kubernetes/test/e2e_runtime/gvisor/testdata/runtimeclass.yaml)
- [oseps/0003-volume-and-volumebinding-support.md](oseps/0003-volume-and-volumebinding-support.md)
- [oseps/0013-isolated-execution-api.md](oseps/0013-isolated-execution-api.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs)
- [sdks/sandbox/javascript/src/api/lifecycle.ts](sdks/sandbox/javascript/src/api/lifecycle.ts)
- [sdks/sandbox/javascript/src/models/sandboxes.ts](sdks/sandbox/javascript/src/models/sandboxes.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_context.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_context.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_events.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_events.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_logs.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_logs.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/__init__.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/__init__.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response_backend_identifiers.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response_backend_identifiers.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/ossfs.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/ossfs.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/volume.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/volume.py)
- [sdks/sandbox/python/src/opensandbox/models/sandboxes.py](sdks/sandbox/python/src/opensandbox/models/sandboxes.py)
- [server/opensandbox_server/api/lifecycle.py](server/opensandbox_server/api/lifecycle.py)
- [server/opensandbox_server/api/proxy.py](server/opensandbox_server/api/proxy.py)
- [server/opensandbox_server/api/schema.py](server/opensandbox_server/api/schema.py)
- [server/opensandbox_server/services/docker/metadata.py](server/opensandbox_server/services/docker/metadata.py)
- [server/opensandbox_server/services/runtime_resolver.py](server/opensandbox_server/services/runtime_resolver.py)
- [server/opensandbox_server/services/validators.py](server/opensandbox_server/services/validators.py)
- [server/tests/test_docker_endpoint.py](server/tests/test_docker_endpoint.py)
- [server/tests/test_docker_metadata_store.py](server/tests/test_docker_metadata_store.py)
- [server/tests/test_patch_metadata.py](server/tests/test_patch_metadata.py)
- [server/tests/test_routes_create_delete.py](server/tests/test_routes_create_delete.py)
- [server/tests/test_routes_endpoint_behavior.py](server/tests/test_routes_endpoint_behavior.py)
- [server/tests/test_routes_patch_metadata.py](server/tests/test_routes_patch_metadata.py)
- [server/tests/test_routes_proxy.py](server/tests/test_routes_proxy.py)
- [server/tests/test_routes_renew_expiration.py](server/tests/test_routes_renew_expiration.py)
- [server/tests/test_runtime_resolver.py](server/tests/test_runtime_resolver.py)
- [server/tests/test_schema.py](server/tests/test_schema.py)
- [server/tests/test_validators.py](server/tests/test_validators.py)
- [specs/README.md](specs/README.md)
- [specs/README_zh.md](specs/README_zh.md)
- [specs/diagnostic-api.yml](specs/diagnostic-api.yml)
- [specs/sandbox-lifecycle.yml](specs/sandbox-lifecycle.yml)

</details>



## Purpose & Scope

The Lifecycle API serves as the primary RESTful control plane interface of OpenSandbox, responsible for orchestrating sandbox provisioning, execution, pausing, resuming, expiration renewal, snapshotting, endpoint resolution, metadata management, and proxy functionality. It standardizes how untrusted workloads are managed from creation to termination, including support for lifecycle hooks to customize sandbox initialization and recurring tasks.

This API is formally specified in the OpenAPI document `specs/sandbox-lifecycle.yml` and implemented by the FastAPI server in the `opensandbox-server` codebase, primarily within `server/opensandbox_server/api/lifecycle.py` [specs/sandbox-lifecycle.yml:1-10](), [server/opensandbox_server/api/lifecycle.py:15-20](). Associated proxy routes (`server/opensandbox_server/api/proxy.py`), Pydantic schema models (`server/opensandbox_server/api/schema.py`), and metadata storage services (`server/opensandbox_server/services/docker/metadata.py`) back the lifecycle operations [server/opensandbox_server/api/proxy.py:15-44](), [server/opensandbox_server/services/docker/metadata.py:54-75]().

This page details the technical design and implementation of these lifecycle REST endpoints, their data models, lifecycle states, snapshot support, proxy routes for HTTP/WebSocket service access, and sandbox hooks.

Sources: [specs/sandbox-lifecycle.yml:1-10](), [server/opensandbox_server/api/lifecycle.py:15-20](), [server/opensandbox_server/api/proxy.py:15-44](), [server/opensandbox_server/services/docker/metadata.py:54-75]()

---

## Sandbox Lifecycle State Machine

Sandboxes managed via the Lifecycle API follow a well-defined state machine, visible through the API's `status` field containing a `state`, a detailed `reason` code, and a descriptive message. The principal states and transitions include creation, running, pausing, resuming, termination, and failure [specs/sandbox-lifecycle.yml:11-22]().

| State         | Description                                                                                         | Transition Trigger (API)                    |
|---------------|-----------------------------------------------------------------------------------------------------|--------------------------------------------|
| **Creation**  | Sandbox is provisioned from a container image or snapshot, entering `Running` state promptly.          | `POST /sandboxes` (`create_sandbox`)       |
| **Execution** | Sandbox is ready and running; accepts commands/filesystem access; `execd` daemon connected.            | Implicit after creation                      |
| **Pause**     | Asynchronous transition from `Running` → `Pausing` → `Paused`.                                        | `POST /sandboxes/{id}/pause`                 |
| **Resume**    | Asynchronous transition from `Paused` → `Resuming` → `Running`.                                       | `POST /sandboxes/{id}/resume`                |
| **Termination**| Stopping sequence triggered by explicit deletion, TTL expiry, or fatal errors.                        | `DELETE /sandboxes/{id}`                      |
| **Error**    | Any state can transition to `Failed` upon critical runtime or orchestration errors.                   | Internal error handling                      |

### Sandbox Lifecycle State Transitions

```mermaid
stateDiagram-v2
    [*] --> Running: "create_sandbox() Complete"
    Running --> Pausing: "POST_/sandboxes/{id}/pause"
    Pausing --> Paused: "Async_Pause_Complete"
    Paused --> Resuming: "POST_/sandboxes/{id}/resume"
    Resuming --> Running: "Async_Resume_Complete"
    Running --> Stopping: "DELETE_/sandboxes/{id}_or_TTL"
    Paused --> Stopping: "DELETE_/sandboxes/{id}"
    Stopping --> Terminated: "Teardown_Complete"
    Running --> Failed: "Critical_Runtime_Error"
    Paused --> Failed: "Critical_Error"
    Pausing --> Failed: "Pause_Timeout"
    Resuming --> Failed: "Resume_Timeout"
```

Transitions may be triggered asynchronously by backend events or API calls. The detailed `reason` codes provide error diagnosis and state progression insights.

Sources: [specs/sandbox-lifecycle.yml:11-22](), [server/opensandbox_server/api/lifecycle.py:70-121]()

---

## Core API Endpoints & Natural Language Routing

The FastAPI router in `server/opensandbox_server/api/lifecycle.py` defines RESTful lifecycle routes adhering to the OpenAPI spec [server/opensandbox_server/api/lifecycle.py:15-58](). All endpoints require API key authentication via the header `OPEN-SANDBOX-API-KEY` [specs/sandbox-lifecycle.yml:24-38](). The router validates requests, enforces filtering and pagination, delegates operations to underlying service implementations, and returns strongly typed responses [server/opensandbox_server/api/lifecycle.py:94-164]().

### Natural Language to Code Entity Space: API Routing & Validation

```mermaid
graph TD
    ClientIntent["Natural Language: Create Sandbox Request"] -->|POST /v1/sandboxes| RouteFunc["opensandbox_server.api.lifecycle.create_sandbox()"]
    RouteFunc -->|Validates extensions| ValidateExt["opensandbox_server.extensions.validate_extensions()"]
    RouteFunc -->|Validates payload schema| SchemaValidator["opensandbox_server.api.schema.CreateSandboxRequest"]
    RouteFunc -->|Resolves image or snapshot| SnapshotResolver["opensandbox_server.services.snapshot_restore.resolve_sandbox_image_from_request"]
    RouteFunc -->|Invokes service factory| SandboxSvc["opensandbox_server.services.factory.create_sandbox_service"]
```
Sources: [server/opensandbox_server/api/lifecycle.py:70-122](), [server/opensandbox_server/api/schema.py:72-86]()

### Key Lifecycle Endpoints Catalog

| HTTP Method | Path                                   | Handler (Function/Class)                                  | Purpose                                               |
|-------------|---------------------------------------|----------------------------------------------------------|-------------------------------------------------------|
| POST        | `/sandboxes`                          | `create_sandbox()`                                        | Create a new sandbox from image, snapshot, or pool ref   |
| GET         | `/sandboxes`                          | `list_sandboxes()`                                        | List sandboxes with state/metadata filters and pagination |
| GET         | `/sandboxes/{sandboxId}`              | `get_sandbox()` (service call)                            | Retrieve details/status of a sandbox                   |
| PATCH       | `/sandboxes/{sandboxId}`              | `patch_metadata()`                                        | Patch sandbox metadata key-value pairs                 |
| DELETE      | `/sandboxes/{sandboxId}`              | `delete_sandbox()`                                        | Terminate/delete a sandbox                              |
| POST        | `/sandboxes/{sandboxId}/pause`        | `pause_sandbox()`                                        | Pause a sandbox asynchronously                          |
| POST        | `/sandboxes/{sandboxId}/resume`       | `resume_sandbox()`                                       | Resume a paused sandbox asynchronously                  |
| POST        | `/sandboxes/{sandboxId}/renew-expiration` | `renew_expiration()`                                     | Renew sandbox expiration timestamp                      |
| GET         | `/sandboxes/{sandboxId}/endpoints/{port}` | `get_endpoint()`                                         | Resolve sandbox network endpoint with proxy support    |

This API layer acts as the orchestration gateway and normalizes requests into backend implementations that differ by runtime (Docker or Kubernetes) [docs/architecture/index.md:28-33]().

Sources: [server/opensandbox_server/api/lifecycle.py:67-167](), [specs/sandbox-lifecycle.yml:51-178]()

---

## Schema & Pydantic Models

OpenSandbox defines a comprehensive set of Pydantic data models in `server/opensandbox_server/api/schema.py` to validate and annotate request/response payloads [server/opensandbox_server/api/schema.py:15-27](). These models ensure strict typing, controlled enums, nested structures, and custom validation logic [server/opensandbox_server/api/schema.py:140-174]().

### Key Schema Concepts

- **CreateSandboxRequest**: Captures sandbox creation options, supporting container images, snapshots, pools (`extensions.poolRef`), and fsb template identifiers. Includes fields for `entrypoint`, `env`, `metadata`, `networkPolicy`, `volumes`, `credentialProxy`, and `lifecycle` [server/opensandbox_server/api/schema.py:72-86]().
- **Volume** and Backend Types:
  - `host`, `ossfs`, `pvc`, and `nfs` backend structs define storage mounts with mount paths, permissions (`readOnly`), and backend-specific parameters.
- **NetworkPolicy**:
  - Defines egress control via `defaultAction` and ordered `egress` network rules containing targets, actions, and restricted TCP ports [server/opensandbox_server/api/schema.py:120-193]().
- **SandboxLifecycle**:
  - Declares lifecycle hooks, notably `preStart` and `periodic[]`, their commands, and optional timeouts [server/tests/test_schema.py:47-74]().

### Lifecycle API Schema Relationships

```mermaid
classDiagram
    class CreateSandboxRequest {
        +ImageSpec image
        +str snapshot_id
        +List~str~ entrypoint
        +Dict env
        +Dict metadata
        +NetworkPolicy network_policy
        +List~Volume~ volumes
        +SandboxLifecycle lifecycle
    }
    class ImageSpec {
        +str uri
        +ImageAuth auth
    }
    class NetworkPolicy {
        +str default_action
        +List~NetworkRule~ egress
    }
    class SandboxLifecycle {
        +LifecycleHook pre_start
        +List~PeriodicLifecycleHook~ periodic
    }
    class LifecycleHook {
        +List~str~ command
        +int timeout_seconds
    }
    class PeriodicLifecycleHook {
        +str name
        +str schedule
        +List~str~ command
        +int timeout_seconds
    }

    CreateSandboxRequest *-- ImageSpec : "startup_source"
    CreateSandboxRequest *-- NetworkPolicy : "network_policy"
    CreateSandboxRequest *-- SandboxLifecycle : "hooks"
    SandboxLifecycle *-- LifecycleHook : "pre_start"
    SandboxLifecycle *-- PeriodicLifecycleHook : "periodic"
```
Sources: [server/opensandbox_server/api/schema.py:64-192]()

### Validation Rules & Precautions

- Metadata keys cannot use reserved prefixes such as `opensandbox.io/` to avoid clashing with system labels, enforced by helper `ensure_metadata_labels` in `server/opensandbox_server/services/validators.py` [server/opensandbox_server/services/validators.py:94-131]().
- Lifecycle hooks require non-empty commands and sensible timeout durations validated by `model_validator` in `server/opensandbox_server/api/schema.py` [server/tests/test_schema.py:120-178]().
- The API forbids combining `lifecycle` and `poolRef` fields to prevent conflicting backend allocation methods [server/tests/test_schema.py:84-96]().

These checks are implemented in Pydantic validators and service logic, ensuring robustness of requests and meaningful error messages.

Sources: [server/opensandbox_server/api/schema.py:41-200](), [server/opensandbox_server/services/validators.py:94-131](), [server/tests/test_schema.py:42-166]()

---

## Endpoint Resolution & Proxying

Sandboxes expose network services on specified ports. The lifecycle API enables clients to resolve these endpoints and optionally access them via proxy HTTP/WebSocket routes for security and routing purposes [server/opensandbox_server/api/proxy.py:15-17]().

### Proxy Route Architecture

The HTTP and WebSocket proxy routes are implemented in `server/opensandbox_server/api/proxy.py` [server/opensandbox_server/api/proxy.py:15-44](). Core proxy features include:

- **Header Sanitization:** `_filter_proxy_headers()` removes hop-by-hop headers (`HOP_BY_HOP_HEADERS`), sensitive headers (`SENSITIVE_HEADERS`), and routing/control headers to prevent credential leakage or protocol issues when forwarding client requests to sandbox internal services [server/opensandbox_server/api/proxy.py:49-80](), [server/opensandbox_server/api/proxy.py:153-181]().
- **Dynamic URL Construction:** `_build_proxy_target_url()` constructs the backend URL for HTTP or WS proxies from endpoint metadata, forwarding explicit path and query suffixes [server/opensandbox_server/api/proxy.py:110-134]().
- **Streaming & Async support:** Utilizes `httpx` asynchronous clients for streaming request and response bodies without buffering the entire content.
- **Server-Side Proxy Rewrite:** When the endpoint request includes `use_server_proxy=true`, the server rewrites target URLs and injects authentication headers, enabling browser access patterns that cannot send custom headers via WebSocket upgrades.

### Natural Language to Code Entity Space: Proxy Resolution & Request Forwarding

```mermaid
graph TD
    ClientIntent["Natural Language: Access Service via Proxy"] -->|GET /v1/sandboxes/{id}/proxy/{port}| RouteMethod["opensandbox_server.api.proxy.router"]
    RouteMethod --> FilterHeaders["opensandbox_server.api.proxy._filter_proxy_headers()"]
    FilterHeaders --> TargetUrl["opensandbox_server.api.proxy._build_proxy_target_url()"]
    TargetUrl --> HttpxClient["httpx.AsyncClient.send()"]
```
Sources: [server/opensandbox_server/api/proxy.py:37-182](), [server/tests/test_routes_proxy.py:38-114]()

This proxy functionality allows clients and SDKs to reach services inside running sandboxes securely without exposing internal network addresses directly [server/opensandbox_server/api/proxy.py:15-17]().

Sources: [server/opensandbox_server/api/proxy.py:37-182](), [server/tests/test_routes_proxy.py:38-114]()

---

## Snapshot Operations

Snapshots represent persistent captures of sandbox root filesystem states to enable restore, migration, or rollback workflows [docs/architecture/index.md:18]().

- **Snapshot Creation:** The API exposes snapshot endpoints to asynchronously trigger snapshot capture jobs, invoking runtime-specific snapshot mechanisms (e.g., Docker image commit, Kubernetes CRD snapshot objects, QEMU VMState checkpoints) [docs/architecture/index.md:18]().
- **Restore from Snapshot:** Clients can specify `snapshotId` in `CreateSandboxRequest` to restore sandbox root filesystems, switching provisioning from image-based to snapshot-based rootfs [server/opensandbox_server/api/lifecycle.py:116-120]().
- **Snapshot Metadata:** The system tracks snapshots with labels ensuring provenance and mapping of snapshots to sandboxes.

Snapshots are coordinated via the snapshot service instantiated with sandbox service references, running background reconciliations to maintain snapshot state convergence [server/opensandbox_server/api/lifecycle.py:56-64]().

Sources: [specs/sandbox-lifecycle.yml:635-750](), [server/opensandbox_server/api/lifecycle.py:56-64](), [docs/architecture/index.md:18]()

---

## Sandbox Lifecycle Hooks

OpenSandbox supports sandbox-level lifecycle hooks which allow users to define commands executed at sandbox startup or on a periodic schedule [server/tests/test_schema.py:46-74]().

### Hook Types and Characteristics

| Hook Name   | Execution Channel | Declarative | Runtime PATCHable | Failure Policy | Timing                                |
|-------------|-------------------|-------------|-------------------|----------------|-------------------------------------|
| `preStart`  | `execd` Startup   | Yes         | No                | Abort startup  | Runs before user entrypoint on each boot |
| `periodic[]`| `execd` Cron       | Yes         | Yes               | Continue execd | Runs on a scheduled cron-like cycle while sandbox runs |

Hooks are defined as part of the `SandboxLifecycle` model included during sandbox creation. Their commands are delivered to the in-sandbox execution daemon (`execd`) via the injected environment variable `OPENSANDBOX_LIFECYCLE` [server/tests/test_schema.py:44-82]().

### Sandbox Lifecycle Hook Execution Flow

```mermaid
graph TD
    subgraph Server ["opensandbox_server.api.lifecycle"]
        CreateReq["CreateSandboxRequest"] --> Validate["Validate Hook Config"]
        Validate --> InjectEnv["Embed OPENSANDBOX_LIFECYCLE Env"]
    end

    subgraph Sandbox ["Sandbox (execd container)"]
        ExecdBoot["execd Startup"] --> PreStart["Run preStart Hook"]
        PreStart --> UserEntry["Start User Entrypoint"]
        UserEntry --> Periodic["Run periodic Hook Scheduler"]
    end

    InjectEnv --> ExecdBoot
```
Sources: [server/tests/test_schema.py:44-72](), [server/opensandbox_server/api/lifecycle.py:94-121]()

The hooks extend sandbox behavior to support preparatory actions (e.g., restoring state) and recurring tasks (e.g., automated checkpoints), enhancing sandbox autonomy and lifecycle control.

Sources: [server/tests/test_schema.py:44-72](), [server/opensandbox_server/api/lifecycle.py:94-121]()

---

## Metadata & Expiration Store

For runtime backends like Docker where direct label mutation on running containers is restricted, the control plane implements file-backed state handling via `DockerMetadataStore` in `server/opensandbox_server/services/docker/metadata.py` [server/opensandbox_server/services/docker/metadata.py:15-22]().

- **Atomic Writes:** Overrides are written to temporary files and renamed atomically to protect against crash corruption [server/opensandbox_server/services/docker/metadata.py:18-21]().
- **Concurrency Control:** Employs a thread lock (`self._lock`) to serialize read-modify-write operations for user metadata patches and expiration time adjustments [server/opensandbox_server/services/docker/metadata.py:59-62]().

Sources: [server/opensandbox_server/services/docker/metadata.py:15-128]()

---

## Summary

The OpenSandbox Lifecycle API is a comprehensive REST contract governing sandbox lifecycle management, enriched with strongly typed Pydantic models, lifecycle hooks, snapshot capabilities, and secure proxy routing. It provides systematized transitions to ensure sandbox states advance reliably and transparently. The API’s extensibility through hooks and proxy routes supports advanced sandbox scenarios, including snapshot restores, credential-injected egress, and interactive service access—all coordinated within the FastAPI server and implemented consistently across Docker and Kubernetes backends [docs/architecture/index.md:28-33]().

This page serves as a detailed reference for developers exploring or extending OpenSandbox sandbox lifecycle management.

Sources: [docs/architecture/index.md:28-33]()

---

## References

- OpenAPI Spec: `specs/sandbox-lifecycle.yml`
- API Implementation: `server/opensandbox_server/api/lifecycle.py`
- Proxy Routes: `server/opensandbox_server/api/proxy.py`
- Pydantic Models: `server/opensandbox_server/api/schema.py`
- Docker Metadata Store: `server/opensandbox_server/services/docker/metadata.py`
- Constants: `server/opensandbox_server/constants.py`
- Tests: `server/tests/test_schema.py`, `server/tests/test_routes_proxy.py`

---

# Page: Docker Runtime Backend

# Docker Runtime Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/docker-pvc-volume-mount.md](docs/examples/docker-pvc-volume-mount.md)
- [server/opensandbox_server/services/docker/container_ops.py](server/opensandbox_server/services/docker/container_ops.py)
- [server/opensandbox_server/services/docker/docker_service.py](server/opensandbox_server/services/docker/docker_service.py)
- [server/opensandbox_server/services/docker/port_allocator.py](server/opensandbox_server/services/docker/port_allocator.py)
- [server/opensandbox_server/services/docker/runtime.py](server/opensandbox_server/services/docker/runtime.py)
- [server/opensandbox_server/services/docker/volumes.py](server/opensandbox_server/services/docker/volumes.py)
- [server/opensandbox_server/services/docker/windows_profile.py](server/opensandbox_server/services/docker/windows_profile.py)
- [server/opensandbox_server/services/factory.py](server/opensandbox_server/services/factory.py)
- [server/tests/test_docker_port_allocator.py](server/tests/test_docker_port_allocator.py)
- [server/tests/test_docker_publish_host.py](server/tests/test_docker_publish_host.py)
- [server/tests/test_docker_runtime_bootstrap.py](server/tests/test_docker_runtime_bootstrap.py)
- [server/tests/test_docker_service.py](server/tests/test_docker_service.py)

</details>



The purpose of this page is to detail how `DockerSandboxService` implements the `SandboxService` interface using Docker container lifecycle management primitives [server/opensandbox_server/services/docker/docker_service.py:16-20](). This backend is tailored for single-node deployments, local development environments, and architectures preferring direct container orchestration over Kubernetes.

---

## Architecture & Class Composition

`DockerSandboxService` utilizes a mixin-based composition pattern to modularize responsibilities into distinct classes. 

### Component Mapping

| Component | Responsibility | File & Lines |
|---|---|---|
| `DockerSandboxService` | Main container lifecycle orchestration and API entrypoint implementation. | [server/opensandbox_server/services/docker/docker_service.py:135-176]() |
| `DockerContainerOpsMixin` | Image pulling, platform resolution, and container creation wrappers. | [server/opensandbox_server/services/docker/container_ops.py:79-184]() |
| `DockerNetworkingMixin` | Network validation, endpoint resolution, and egress sidecar lifecycle. | [server/opensandbox_server/services/docker/networking.py:131-180]() |
| `DockerVolumesMixin` | Docker named volume creation, PVC mapping, and mount validation. | [server/opensandbox_server/services/docker/volumes.py:62-169]() |
| `OSSSFSMixin` | OSSFS (Object Storage Filesystem) mount configurations inside sandboxes. | [server/opensandbox_server/services/docker/docker_service.py:121-121]() |
| `DockerRuntimeMixin` | Distribution of `execd` binaries, `bootstrap.sh`, `bwrap`, session gate, and launchers. | [server/opensandbox_server/services/docker/runtime.py:51-144]() |
| `DockerDiagnosticsMixin` | Diagnostic logging and troubleshooting helpers for Docker runtimes. | [server/opensandbox_server/services/docker/docker_service.py:63-66]() |
| `DockerMetadataStore` | Persistence layer for mutable runtime state beyond immutable container labels. | [server/opensandbox_server/services/docker/metadata.py:68-89]() |

Sources: [server/opensandbox_server/services/docker/docker_service.py:63-176](), [server/opensandbox_server/services/docker/container_ops.py:79-184](), [server/opensandbox_server/services/docker/volumes.py:62-169](), [server/opensandbox_server/services/docker/runtime.py:51-144](), [server/opensandbox_server/services/docker/metadata.py:68-89]()

### Diagram: DockerSandboxService Mixin Composition (Code Space)

```mermaid
classDiagram
    class DockerSandboxService {
      +AppConfig app_config
      +DockerClient docker_client
      +create_sandbox(CreateSandboxRequest)
      +delete_sandbox(str)
      +list_sandboxes(ListSandboxesRequest)
    }
    class DockerContainerOpsMixin {
      +_pull_image()
      +_resolve_platform_for_container()
    }
    class DockerNetworkingMixin {
      +_setup_egress_sidecar()
    }
    class DockerVolumesMixin {
      +_validate_volume_definitions()
      +_validate_volumes()
    }
    class OSSFSMixin {
      +_setup_ossfs_mounts()
    }
    class DockerRuntimeMixin {
      +_fetch_execd_archive()
      +_prepare_sandbox_runtime()
    }
    class DockerMetadataStore {
      +get()
      +patch()
      +delete()
    }

    DockerSandboxService --|> DockerContainerOpsMixin
    DockerSandboxService --|> DockerNetworkingMixin
    DockerSandboxService --|> DockerVolumesMixin
    DockerSandboxService --|> OSSFSMixin
    DockerSandboxService --|> DockerRuntimeMixin
    DockerSandboxService o-- DockerMetadataStore
```

Sources: [server/opensandbox_server/services/docker/docker_service.py:135-176](), [server/opensandbox_server/services/docker/container_ops.py:79-184](), [server/opensandbox_server/services/docker/volumes.py:62-169](), [server/opensandbox_server/services/docker/runtime.py:51-144](), [server/opensandbox_server/services/docker/metadata.py:68-89]()

---

## Sandbox Provisioning Lifecycle

Sandbox provisioning in `DockerSandboxService.create_sandbox()` executes procedural phases ranging from request validation to port binding and background timer scheduling [server/tests/test_docker_service.py:156-200]().

1. **Validation**: Validates resource constraints, timeouts, and metadata labels via helper functions [server/opensandbox_server/services/validators.py:126-132]().
2. **Image Preparation**: Ensures target container images and `execd` images are locally present using image checking logic [server/opensandbox_server/services/docker/runtime.py:70-75]().
3. **Port Allocation**: Reserves and binds host ports utilizing `allocate_port_bindings` to probe real socket availability [server/opensandbox_server/services/docker/port_allocator.py:78-84]().
4. **Container Creation**: Constructs the Docker container with security defaults (`no-new-privileges:true`), capability drops, limits, and platform specs [server/tests/test_docker_service.py:168-175]().
5. **Runtime Preparation**: Copies `execd`, `bootstrap.sh`, `bwrap`, session gate, and launcher binaries to `/opt/opensandbox` via `_prepare_sandbox_runtime` [server/opensandbox_server/services/docker/runtime.py:51-144]().
6. **Egress Sidecar Attachment**: Spins up an auxiliary egress proxy sidecar container if network policies are defined [server/opensandbox_server/services/docker/networking.py:172-180]().
7. **Execution & Metadata Persistence**: Starts the container and registers tracking labels and metadata inside `DockerMetadataStore` [server/opensandbox_server/services/docker/metadata.py:90-118]().
8. **Expiration Scheduling**: Initializes a background timer to terminate the container upon reaching its expiration threshold (`SANDBOX_EXPIRES_AT_LABEL`) [server/opensandbox_server/services/constants.py:103]().

### Diagram: Sandbox Provisioning Sequence (Code Space)

```mermaid
sequenceDiagram
    participant API as "lifecycle.py"
    participant DS as "DockerSandboxService"
    participant PortAlloc as "allocate_port_bindings()"
    participant Docker as "DockerClient"
    
    API->>DS: create_sandbox(CreateSandboxRequest)
    DS->>DS: validate_request()
    DS->>DS: _ensure_image_available()
    DS->>PortAlloc: allocate_port_bindings()
    PortAlloc-->>DS: port_bindings
    DS->>Docker: containers.create(configured with port_bindings, runtime params)
    Docker-->>DS: container instance
    DS->>DS: _prepare_sandbox_runtime(container)
    DS->>DS: _setup_egress_sidecar() [conditional]
    DS->>Docker: container.start()
    DS->>DS: patch_metadata_store(container metadata)
    DS->>DS: schedule expiration timer
    DS-->>API: CreateSandboxResponse
```

Sources: [server/opensandbox_server/services/docker/docker_service.py:135-176](), [server/opensandbox_server/services/docker/port_allocator.py:78-84](), [server/opensandbox_server/services/docker/networking.py:131-180](), [server/opensandbox_server/services/docker/runtime.py:51-144](), [server/opensandbox_server/services/constants.py:96-111]()

---

## Image & Platform Management

Managed via `DockerContainerOpsMixin` [server/opensandbox_server/services/docker/container_ops.py:79-184]():
- **Image Management**: Handles pulling remote URIs and fallback checks [server/opensandbox_server/services/docker/container_ops.py:29-30]().
- **Platform Normalization**: `_normalize_arch` and `_normalize_os` map string aliases (e.g., `x86_64` to `amd64`) to match Docker daemon expectations [server/opensandbox_server/services/docker/container_ops.py:88-111]().
- **Platform Resolution**: Infers operating system and architecture parameters from container image attributes or requested metadata labels [server/opensandbox_server/services/docker/container_ops.py:134-168]().

Sources: [server/opensandbox_server/services/docker/container_ops.py:79-184]()

---

## Egress Sidecar

Network isolation is governed by `DockerNetworkingMixin` [server/opensandbox_server/services/docker/networking.py:131-180]():
- Evaluates network policy support to determine if outbound proxying is required [server/opensandbox_server/services/docker/networking.py:172-180]().
- Launches an isolated egress proxy sidecar linked to the sandbox network namespace.
- Injectable environment variables configure transparent proxy behaviors (`OPENSANDBOX_EGRESS_MITMPROXY_TRANSPARENT`) and authentication tokens (`OPENSANDBOX_EGRESS_TOKEN`) [server/opensandbox_server/services/constants.py:42-48](), [server/opensandbox_server/services/docker/networking.py:38-51]().

Sources: [server/opensandbox_server/services/constants.py:42-48](), [server/opensandbox_server/services/docker/networking.py:38-180]()

---

## Volumes & OSSFS Mounts

- **Volumes**: `DockerVolumesMixin` manages named Docker volumes, host bind mounts, and runtime-neutral `pvc` volume backends tracked via `SANDBOX_MANAGED_VOLUMES_LABEL` to allow workspace retention across operations [server/opensandbox_server/services/docker/volumes.py:62-169](), [server/opensandbox_server/services/constants.py:106]()().
- **OSSFS Mounts**: `OSSSFSMixin` maps external object storage backends as local POSIX mounts inside sandboxes, governed by `SANDBOX_OSSFS_MOUNTS_LABEL` [server/opensandbox_server/services/docker/docker_service.py:121-121](), [server/opensandbox_server/services/constants.py:108]()().

Sources: [server/opensandbox_server/services/docker/volumes.py:62-169](), [server/opensandbox_server/services/docker/docker_service.py:121-121](), [server/opensandbox_server/services/constants.py:106-108]()

---

## Windows Sandbox Profiles

For Windows-based containers or profiles:
- `inject_windows_resource_limits_env` injects container resource boundaries via environment variables [server/opensandbox_server/services/windows_common.py:86-86]().
- `apply_windows_runtime_host_config_defaults` applies platform-specific configurations for Windows runtime containers [server/opensandbox_server/services/docker/windows_profile.py:92-92]().
- Prerequisite validation checks ensure the underlying Docker daemon is running on a compatible Windows host engine [server/opensandbox_server/services/docker/windows_profile.py:93-93]().

Sources: [server/opensandbox_server/services/windows_common.py:86-86](), [server/opensandbox_server/services/docker/windows_profile.py:92-93]()

---

## Port Allocation & Reservation

Host-to-container port mapping relies on `port_allocator` [server/opensandbox_server/services/docker/port_allocator.py:1-84]():
- `allocate_port_bindings` iterates through port ranges to locate open TCP ports [server/opensandbox_server/services/docker/port_allocator.py:80-84]().
- Port availability is verified using low-level socket binding probes on `PORT_PROBE_HOST` [server/tests/test_docker_port_allocator.py:47-61]().
- Concurrent collisions are mitigated using an in-memory thread-safe `_RESERVED_HOST_PORTS` set guarded by `_RESERVATION_LOCK` [server/tests/test_docker_port_allocator.py:21-28]().

### Diagram: Port Allocation Flow (Code Space)

```mermaid
graph TD
    A["DockerSandboxService._create_sandbox"] --> B["allocate_port_bindings"]
    B --> C["allocate_host_port"]
    C -->|"success"| D["_reserve_host_port"]
    D --> E["return_port_mapping"]
    C -->|"fail"| F["try_next_port_candidate"]
    F -->|"no_ports_free"| G["raise_HTTPException"]
```

Sources: [server/opensandbox_server/services/docker/port_allocator.py:78-84](), [server/tests/test_docker_port_allocator.py:21-167]()

---

## Expiration Timers & State Restore

- **Expiration**: Sandbox TTLs are anchored by epoch timestamps stored in `SANDBOX_EXPIRES_AT_LABEL` [server/opensandbox_server/services/constants.py:103]().
- **Metadata Persistence**: Because Docker container labels are immutable once set, mutable attributes and runtime updates are managed via `DockerMetadataStore` [server/opensandbox_server/services/docker/metadata.py:68-118]().
- **State Restoration**: During server initialization, `DockerSandboxService` scans active containers, reads expiration annotations, and reinstates background timer instances to ensure automated cleanup [server/opensandbox_server/services/docker/docker_service.py:135-176]().

Sources: [server/opensandbox_server/services/docker/docker_service.py:135-176](), [server/opensandbox_server/services/docker/metadata.py:68-118](), [server/opensandbox_server/services/constants.py:103]()

---

# Page: Kubernetes Runtime Backend

# Kubernetes Runtime Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubernetes/internal/controller/pool_allocation_backfill_test.go](kubernetes/internal/controller/pool_allocation_backfill_test.go)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/models/SandboxInfoCompatibilityTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/models/SandboxInfoCompatibilityTest.kt)
- [server/docker-compose.example.yaml](server/docker-compose.example.yaml)
- [server/opensandbox_server/constants.py](server/opensandbox_server/constants.py)
- [server/opensandbox_server/examples/example.config.k8s.toml](server/opensandbox_server/examples/example.config.k8s.toml)
- [server/opensandbox_server/examples/example.config.k8s.zh.toml](server/opensandbox_server/examples/example.config.k8s.zh.toml)
- [server/opensandbox_server/examples/example.config.toml](server/opensandbox_server/examples/example.config.toml)
- [server/opensandbox_server/examples/example.config.zh.toml](server/opensandbox_server/examples/example.config.zh.toml)
- [server/opensandbox_server/extensions/__init__.py](server/opensandbox_server/extensions/__init__.py)
- [server/opensandbox_server/extensions/codec.py](server/opensandbox_server/extensions/codec.py)
- [server/opensandbox_server/extensions/keys.py](server/opensandbox_server/extensions/keys.py)
- [server/opensandbox_server/extensions/validation.py](server/opensandbox_server/extensions/validation.py)
- [server/opensandbox_server/services/constants.py](server/opensandbox_server/services/constants.py)
- [server/opensandbox_server/services/docker/networking.py](server/opensandbox_server/services/docker/networking.py)
- [server/opensandbox_server/services/k8s/agent_sandbox_provider.py](server/opensandbox_server/services/k8s/agent_sandbox_provider.py)
- [server/opensandbox_server/services/k8s/batchsandbox_provider.py](server/opensandbox_server/services/k8s/batchsandbox_provider.py)
- [server/opensandbox_server/services/k8s/client.py](server/opensandbox_server/services/k8s/client.py)
- [server/opensandbox_server/services/k8s/create_helpers.py](server/opensandbox_server/services/k8s/create_helpers.py)
- [server/opensandbox_server/services/k8s/egress_helper.py](server/opensandbox_server/services/k8s/egress_helper.py)
- [server/opensandbox_server/services/k8s/informer.py](server/opensandbox_server/services/k8s/informer.py)
- [server/opensandbox_server/services/k8s/kubernetes_service.py](server/opensandbox_server/services/k8s/kubernetes_service.py)
- [server/opensandbox_server/services/k8s/pool_service.py](server/opensandbox_server/services/k8s/pool_service.py)
- [server/opensandbox_server/services/k8s/rate_limiter.py](server/opensandbox_server/services/k8s/rate_limiter.py)
- [server/opensandbox_server/services/k8s/volume_helper.py](server/opensandbox_server/services/k8s/volume_helper.py)
- [server/opensandbox_server/services/k8s/workload_mapper.py](server/opensandbox_server/services/k8s/workload_mapper.py)
- [server/opensandbox_server/services/k8s/workload_provider.py](server/opensandbox_server/services/k8s/workload_provider.py)
- [server/tests/k8s/conftest.py](server/tests/k8s/conftest.py)
- [server/tests/k8s/fixtures/k8s_fixtures.py](server/tests/k8s/fixtures/k8s_fixtures.py)
- [server/tests/k8s/test_agent_sandbox_provider.py](server/tests/k8s/test_agent_sandbox_provider.py)
- [server/tests/k8s/test_batchsandbox_provider.py](server/tests/k8s/test_batchsandbox_provider.py)
- [server/tests/k8s/test_batchsandbox_provider_task_failure.py](server/tests/k8s/test_batchsandbox_provider_task_failure.py)
- [server/tests/k8s/test_egress_helper.py](server/tests/k8s/test_egress_helper.py)
- [server/tests/k8s/test_informer.py](server/tests/k8s/test_informer.py)
- [server/tests/k8s/test_k8s_client.py](server/tests/k8s/test_k8s_client.py)
- [server/tests/k8s/test_kubernetes_service.py](server/tests/k8s/test_kubernetes_service.py)
- [server/tests/k8s/test_lifecycle_hooks.py](server/tests/k8s/test_lifecycle_hooks.py)
- [server/tests/k8s/test_provider_factory.py](server/tests/k8s/test_provider_factory.py)
- [server/tests/k8s/test_workload_mapper.py](server/tests/k8s/test_workload_mapper.py)
- [server/tests/test_agent_sandbox_service.py](server/tests/test_agent_sandbox_service.py)
- [server/tests/test_extensions.py](server/tests/test_extensions.py)
- [server/tests/test_idle_pause_create_api.py](server/tests/test_idle_pause_create_api.py)
- [server/tests/test_networking_container_detection.py](server/tests/test_networking_container_detection.py)
- [server/tests/testdata/k8s_config.toml](server/tests/testdata/k8s_config.toml)

</details>



The purpose and scope of this page is to detail how `KubernetesSandboxService` and the Kubernetes-specific `WorkloadProvider` implementations manage sandbox lifecycles on Kubernetes [server/opensandbox_server/services/k8s/kubernetes_service.py:16-20](), [server/opensandbox_server/services/k8s/batchsandbox_provider.py:15-17](), [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:15-17](). This includes the generation of Kubernetes workload manifests, template merging with configurable YAML templates, pool allocation of pre-warmed pods, egress and IPv6 network settings, signed endpoint generation for secure access, status polling with normalization, dynamic handling of image pull secrets, and integration with snapshot-based pause/resume functionality.

Key implementation details are found primarily in `server/opensandbox_server/services/k8s/kubernetes_service.py` and the workload providers such as `BatchSandboxProvider` and `AgentSandboxProvider` [server/opensandbox_server/services/k8s/kubernetes_service.py:150-180](), [server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-125](), [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:93-106]().

---

## Architecture & Orchestration

The Kubernetes runtime backend centers on the `KubernetesSandboxService` class, which implements the `SandboxService` interface to handle sandbox lifecycle operations such as creation, status retrieval, updates, and deletion [server/opensandbox_server/services/k8s/kubernetes_service.py:150-152](). It acts as the orchestrator that delegates workload-specific tasks to `WorkloadProvider` implementations [server/opensandbox_server/services/k8s/kubernetes_service.py:116]().

- The `K8sClient` class wraps Kubernetes API calls and provides caching through Informers, minimizing repeated Kubernetes API hits while respecting RBAC constraints [server/opensandbox_server/services/k8s/client.py]().
- `WorkloadProvider` is an abstract interface defining methods for workload creation, status inspection, deletion, and endpoint resolution [server/opensandbox_server/services/k8s/workload_provider.py]().
- OpenSandbox supports multiple `WorkloadProvider` implementations, each managing a different CRD or workload scheme [server/opensandbox_server/services/k8s/provider_factory.py]():
  - `BatchSandboxProvider` manages `BatchSandbox` CRD workloads designed for ephemeral sandbox lifecycles [server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-125]().
  - `AgentSandboxProvider` manages longer-running agent-style sandboxes using the `agents.x-k8s.io` CRD [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:93-106]().
- The service also integrates extensions and signing mechanisms for secure endpoint access and token generation [server/opensandbox_server/services/signing.py](), [server/opensandbox_server/extensions/__init__.py]().

Diagram: Kubernetes Orchestration Code Entities

```mermaid
graph TD
  subgraph CodeEntitySpace["Code Entity Space"]
    API["FastAPI Lifecycle API"] -->|calls methods| KSS["KubernetesSandboxService (kubernetes_service.py)"]
    KSS -->|delegates to| WP["WorkloadProvider (workload_provider.py)"]
    WP -->|implemented by| BSP["BatchSandboxProvider (batchsandbox_provider.py)"]
    WP -->|implemented by| ASP["AgentSandboxProvider (agent_sandbox_provider.py)"]
    BSP -->|uses client| KC["K8sClient (client.py)"]
    ASP -->|uses client| KC
    KC -->|interacts with| KAPI["Kubernetes API Server"]
  end
```

Sources:  
[server/opensandbox_server/services/k8s/kubernetes_service.py:150-180](),  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-125](),  
[server/opensandbox_server/services/k8s/client.py](),  
[server/opensandbox_server/services/k8s/workload_provider.py]()

---

## Manifest Construction & Template Merging

OpenSandbox introduces extensible Kubernetes workload providers that translate sandbox lifecycle requests into Kubernetes Custom Resource instances or Pod specs. These providers generate manifests, merge configured templates, and apply all runtime options [server/opensandbox_server/services/k8s/batchsandbox_provider.py:130-148](), [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:101-145]().

### BatchSandboxProvider

- Uses the `BatchSandbox` CRD under the group `sandbox.opensandbox.io`, version `v1alpha1` [server/opensandbox_server/services/k8s/batchsandbox_provider.py:121-123]().
- It supports a base YAML template file (`batchsandbox_template_file` in config) loaded and managed by `BatchSandboxTemplateManager`. This template forms the skeleton which is merged with sandbox-specific details at runtime [server/opensandbox_server/services/k8s/batchsandbox_provider.py:125-126]().
- Supports merging security contexts via `_merge_security_context()` with recursive merge logic to allow network policy overrides while preserving template-defined security features [server/opensandbox_server/services/k8s/batchsandbox_provider.py:79-96]().
- Constructs the pod spec including container init logic with the execd init container (`_build_execd_init_container`), main container, volumes, and resource requests/limits [server/opensandbox_server/services/k8s/batchsandbox_provider.py:130-148](), [server/opensandbox_server/services/k8s/provider_common.py:42-45]().
- Injects egress sidecar settings and environment variables via `apply_egress_to_spec()` to enforce network policies, DNS modes, and optionally upstream HTTP CONNECT proxy chains with extra CA bundles [server/opensandbox_server/services/k8s/batchsandbox_provider.py:142](), [server/opensandbox_server/services/k8s/egress_helper.py:50-51]().
- Handles image pull secrets dynamically based on the provided `ImageAuth` credentials, creating Kubernetes image pull secrets named with a specific prefix [server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-36]().

### AgentSandboxProvider

- Supports agent-oriented sandboxes via the `Sandbox` CRD in the group `agents.x-k8s.io`, version `v1beta1` [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:97-99]().
- Designed for persistent workloads with configurable shutdown policies like `Delete` or `Retain` [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:65]().
- Constructs manifests aligned with the CRD schema, merging configured pod templates with ephemeral lifecycle options [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:101-145]().
- Supports an init container with execd image and runtime resource requests [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:142-143]().

Diagram: Manifest Construction & Template Integration Flow

```mermaid
graph LR
  subgraph KubernetesSandboxManifestGeneration["Kubernetes Sandbox Manifest Generation"]
    TM["BatchSandboxTemplateManager"] -->|load YAML file| BP["BatchSandboxProvider.create_workload()"]
    BP -->|merge user overrides| MergeSC["_merge_security_context()"]
    BP -->|build init container| EIC["_build_execd_init_container()"]
    BP -->|build main container| MC["_build_main_container()"]
    BP -->|apply egress settings| AES["apply_egress_to_spec()"]
    BP -->|insert volumes| Volumes["apply_volumes_to_pod_spec()"]
    BP -->|handle image pull auth| IPSH["build_image_pull_secret()"]
    BP -->|call Kubernetes API| KC["K8sClient.create_custom_object()"]
  end
```

Sources:  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:79-148](),  
[server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-36](),  
[server/opensandbox_server/services/k8s/agent_sandbox_provider.py:97-145]()

---

## Pool-Based Allocation

- The `BatchSandboxProvider` supports a "pool mode" via the extension metadata key `poolRef` [server/opensandbox_server/services/k8s/batchsandbox_provider.py:156](). This mode allocates sandboxes from pre-warmed Pool CRD resources instead of creating new pods on-demand.
- In pool mode:
  - `platform` constraints, volumes, and egress network policies are disallowed to ensure compatibility with pool pod templates [server/opensandbox_server/services/k8s/batchsandbox_provider.py:157-170]().
  - Validation errors are raised if unsupported parameters are present [server/opensandbox_server/services/k8s/batchsandbox_provider.py:157-170]().
- Pool allocation optimizes startup latency by avoiding pod startup for each sandbox creation.

Sources:  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:156-172]()

---

## Egress & IPv6 Management

- Egress enforcement supports two modes:
  - `dns`: DNS-based domain egress control [server/opensandbox_server/config.py:43]().
  - `dns+nft`: Advanced DNS mode combined with nftables for stricter network egress enforcement [server/opensandbox_server/config.py:44]().
- IPv6 networking inside sandbox network namespaces can be disabled to avoid certain CNI stack issues by setting `disable_ipv6` in `EgressWorkloadSettings` [server/tests/k8s/test_batchsandbox_provider.py:126]().
- Egress sidecars receive an authentication token via environment variables to securely communicate with lifecycle components [server/tests/k8s/test_batchsandbox_provider.py:52]().
- Transparent MITM mode for credentials is supported to allow HTTP CONNECT proxy chaining with upstream CA bundles mounted as secrets [server/opensandbox_server/services/constants.py:40-46]().

Sources:  
[server/tests/k8s/test_batchsandbox_provider.py:51-126](),  
[server/opensandbox_server/services/k8s/egress_helper.py:50-51]()

---

## Signed & Secure Endpoints

- Endpoints exposed for sandbox ingress or egress communications are cryptographically signed using keys configured in `SecureAccessConfig` [server/opensandbox_server/config.py:56]().
- This signing provides integrity and authorization checks on client access tokens embedded in endpoint URLs or headers [server/opensandbox_server/services/signing.py:86-90]().
- The ingress gateway validates these signed tokens before proxying traffic to sandbox pods.
- Signing involves generating canonical bytes and Base36-encoded expiry timestamps followed by HMAC signatures [server/opensandbox_server/services/signing.py:86-90]().

Sources:  
[server/opensandbox_server/config.py:56](),  
[server/opensandbox_server/services/signing.py:86-90]()

---

## Status Polling & Normalization

- After creating a sandbox workload, `KubernetesSandboxService` polls for status using the workload provider's `get_status` method [server/tests/k8s/test_kubernetes_service.py:128-133]().
- Pod phases and conditions are normalized into sandbox lifecycle states such as `Pending`, `Running`, `Paused`, `Failed`, or `Terminated` [server/opensandbox_server/services/k8s/batchsandbox_provider.py:68-76](), [server/opensandbox_server/services/k8s/status_helpers.py:54]().
- Special reasons like `POOL_CAPACITY_EXHAUSTED_REASON` or Kubernetes scheduler Unschedulable conditions are recognized and surfaced [server/opensandbox_server/services/k8s/status_helpers.py:54-58]().
- This normalization abstracts native Kubernetes pod state details into the consistent sandbox state model exposed to clients.

Sources:  
[server/tests/k8s/test_kubernetes_service.py:128-133](),  
[server/opensandbox_server/services/k8s/status_helpers.py:54-58]()

---

## Image Pull Secrets

- If sandbox images require private registry authentication, `ImageAuth` supplies credentials [server/opensandbox_server/api/schema.py:25]().
- Workload providers, such as `BatchSandboxProvider`, use helpers to generate Kubernetes `Secret` objects containing image pull credentials [server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-36]().
- These secrets are referred to by name in the workload's pod spec `imagePullSecrets` field, scoped to the sandbox namespace.
- Secret names use a consistent prefix, e.g. `opensandbox-image-auth-<sandbox_id>`, ensuring uniqueness [server/opensandbox_server/services/k8s/image_pull_secret_helper.py:53]().

Sources:  
[server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-53](),  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:33-36]()

---

## Pause and Resume Support

- The Kubernetes runtime backend integrates with snapshotting mechanisms to support sandbox pause and resume cycles.
- Upon resuming a paused sandbox, the service resolves the correct image by inspecting snapshot metadata, falling back to configuration or default images [server/opensandbox_server/services/sandbox_service.py]().
- Snapshot and rootfs state management details coordinate with this backend through image request resolution and lifecycle hooks [server/opensandbox_server/services/snapshot_restore.py:114]().
- Timeout and lifecycle limits configured in the Kubernetes runtime config influence pause/resume operations.

Sources:  
[server/opensandbox_server/services/k8s/kubernetes_service.py:150-176](),  
[server/opensandbox_server/services/snapshot_restore.py:114]()

---

## Summary Diagram: KubernetesSandboxService and Workload Providers Mapping

```mermaid
graph LR
  subgraph FastAPI["FastAPI"]
    API["FastAPI Lifecycle Router"]
  end
  subgraph RuntimeBackend["RuntimeBackend"]
    KSS["KubernetesSandboxService"]
    WP["WorkloadProvider Interface"]
    BATCH["BatchSandboxProvider"]
    AGENT["AgentSandboxProvider"]
    KC["K8sClient"]
  end
  API -->|calls| KSS
  KSS --> WP
  WP -->|impl| BATCH
  WP -->|impl| AGENT
  BATCH --> KC
  AGENT --> KC
  KC -->|K8s API Clients| K8sAPI["Kubernetes API Server"]
```

Sources:  
[server/opensandbox_server/services/k8s/kubernetes_service.py:150-176](),  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-125](),  
[server/opensandbox_server/services/k8s/agent_sandbox_provider.py:93-106]()

---

## Configuration Highlights

- `runtime.type` must be `"kubernetes"` to use this backend [server/opensandbox_server/examples/example.config.k8s.toml:41-42]()  
- Kubernetes-specific settings live under the `[kubernetes]` TOML section [server/opensandbox_server/examples/example.config.k8s.toml:65-86]():
  - `namespace`: Kubernetes namespace for sandbox workloads [server/opensandbox_server/examples/example.config.k8s.toml:70]()  
  - `workload_provider`: selects the workload provider (e.g. `"batchsandbox"`, `"agent-sandbox"`) [server/opensandbox_server/examples/example.config.k8s.toml:78]()  
  - `batchsandbox_template_file`: path to base YAML template for BatchSandbox workloads [server/opensandbox_server/examples/example.config.k8s.toml:85]()  
  - `image_pull_policy`: container image pull policy ("Always", "IfNotPresent", "Never") [server/opensandbox_server/examples/example.config.k8s.toml:80]()  
  - `execd_init_resources`: resource requests/limits for the execd init container [server/tests/k8s/test_batchsandbox_provider.py:35]()  
- Egress settings configured under `[egress]` influence sandbox network containment and egress sidecar deployment [server/opensandbox_server/examples/example.config.k8s.toml:89-110]().
- Signed access tokens configured through `[ingress.secure_access]` for gateway mode endpoint security [server/opensandbox_server/config.py:56]().

Sources:  
[server/opensandbox_server/config.py:40-110](),  
[server/opensandbox_server/examples/example.config.k8s.toml:20-119]()

---

## References

- `KubernetesSandboxService` implementation: [server/opensandbox_server/services/k8s/kubernetes_service.py:150-180]()  
- `BatchSandboxProvider`: [server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-173]()  
- `AgentSandboxProvider`: [server/opensandbox_server/services/k8s/agent_sandbox_provider.py:93-173]()  
- Kubernetes workload client: [server/opensandbox_server/services/k8s/client.py]()  
- Workload provider factory: [server/opensandbox_server/services/k8s/provider_factory.py]()  
- Image pull secret helpers: [server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-53]()  
- Status normalization helpers: [server/opensandbox_server/services/k8s/status_helpers.py:54-58]()  
- Extensions and signing utilities: [server/opensandbox_server/services/signing.py:86-90](), [server/opensandbox_server/extensions/__init__.py]()  

Sources:  
[server/opensandbox_server/services/k8s/kubernetes_service.py:150-180](),  
[server/opensandbox_server/services/k8s/batchsandbox_provider.py:99-173](),  
[server/opensandbox_server/services/k8s/agent_sandbox_provider.py:93-173](),  
[server/opensandbox_server/services/k8s/image_pull_secret_helper.py:33-53](),  
[server/opensandbox_server/services/k8s/status_helpers.py:54-58](),  
[server/opensandbox_server/config.py:40-110](),  
[server/opensandbox_server/examples/example.config.k8s.toml:20-119]()

---

# Page: Snapshot & Pause/Resume

# Snapshot & Pause/Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/pause-resume.md](docs/guides/pause-resume.md)
- [docs/guides/qemu-vmstate-snapshots.md](docs/guides/qemu-vmstate-snapshots.md)
- [kubernetes/Dockerfile.image-committer](kubernetes/Dockerfile.image-committer)
- [kubernetes/apis/sandbox/v1alpha1/sandboxsnapshot_types.go](kubernetes/apis/sandbox/v1alpha1/sandboxsnapshot_types.go)
- [kubernetes/cmd/image-committer/main.go](kubernetes/cmd/image-committer/main.go)
- [kubernetes/cmd/image-committer/qemu_snapshot.go](kubernetes/cmd/image-committer/qemu_snapshot.go)
- [kubernetes/config/crd/bases/sandbox.opensandbox.io_sandboxsnapshots.yaml](kubernetes/config/crd/bases/sandbox.opensandbox.io_sandboxsnapshots.yaml)
- [kubernetes/config/samples/alibaba/qemu-vmstate/README.md](kubernetes/config/samples/alibaba/qemu-vmstate/README.md)
- [kubernetes/docs/proposals/20260814-qemu-vmstate-snapshot.md](kubernetes/docs/proposals/20260814-qemu-vmstate-snapshot.md)
- [kubernetes/pkg/imagecommitter/cli/cli.go](kubernetes/pkg/imagecommitter/cli/cli.go)
- [kubernetes/pkg/imagecommitter/cli/cli_test.go](kubernetes/pkg/imagecommitter/cli/cli_test.go)
- [kubernetes/pkg/imagecommitter/cli/doc.go](kubernetes/pkg/imagecommitter/cli/doc.go)
- [kubernetes/pkg/imagecommitter/doc.go](kubernetes/pkg/imagecommitter/doc.go)
- [kubernetes/pkg/imagecommitter/image_containerd.go](kubernetes/pkg/imagecommitter/image_containerd.go)
- [kubernetes/pkg/imagecommitter/image_containerd_test.go](kubernetes/pkg/imagecommitter/image_containerd_test.go)
- [kubernetes/pkg/imagecommitter/orchestrator.go](kubernetes/pkg/imagecommitter/orchestrator.go)
- [kubernetes/pkg/imagecommitter/orchestrator_test.go](kubernetes/pkg/imagecommitter/orchestrator_test.go)
- [kubernetes/pkg/imagecommitter/registry_containerd.go](kubernetes/pkg/imagecommitter/registry_containerd.go)
- [kubernetes/pkg/imagecommitter/registry_containerd_test.go](kubernetes/pkg/imagecommitter/registry_containerd_test.go)
- [kubernetes/pkg/imagecommitter/types.go](kubernetes/pkg/imagecommitter/types.go)
- [kubernetes/test/e2e_qemu/README.md](kubernetes/test/e2e_qemu/README.md)
- [manifests/charts/server/README.md.gotmpl](manifests/charts/server/README.md.gotmpl)
- [server/opensandbox_server/integrations/idle_pause/activity.py](server/opensandbox_server/integrations/idle_pause/activity.py)
- [server/opensandbox_server/integrations/idle_pause/constants.py](server/opensandbox_server/integrations/idle_pause/constants.py)
- [server/opensandbox_server/integrations/idle_pause/executor.py](server/opensandbox_server/integrations/idle_pause/executor.py)
- [server/opensandbox_server/integrations/idle_pause/logutil.py](server/opensandbox_server/integrations/idle_pause/logutil.py)
- [server/opensandbox_server/integrations/idle_pause/metrics.py](server/opensandbox_server/integrations/idle_pause/metrics.py)
- [server/opensandbox_server/integrations/idle_pause/policy.py](server/opensandbox_server/integrations/idle_pause/policy.py)
- [server/opensandbox_server/integrations/idle_pause/redis_client.py](server/opensandbox_server/integrations/idle_pause/redis_client.py)
- [server/opensandbox_server/integrations/idle_pause/sweeper.py](server/opensandbox_server/integrations/idle_pause/sweeper.py)
- [server/opensandbox_server/services/activity_recorder.py](server/opensandbox_server/services/activity_recorder.py)
- [server/opensandbox_server/services/docker/snapshot_runtime.py](server/opensandbox_server/services/docker/snapshot_runtime.py)
- [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py](server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py)
- [server/opensandbox_server/services/k8s/snapshot_runtime.py](server/opensandbox_server/services/k8s/snapshot_runtime.py)
- [server/opensandbox_server/services/snapshot_models.py](server/opensandbox_server/services/snapshot_models.py)
- [server/opensandbox_server/services/snapshot_restore.py](server/opensandbox_server/services/snapshot_restore.py)
- [server/opensandbox_server/services/snapshot_runtime.py](server/opensandbox_server/services/snapshot_runtime.py)
- [server/opensandbox_server/services/snapshot_runtime_factory.py](server/opensandbox_server/services/snapshot_runtime_factory.py)
- [server/opensandbox_server/services/snapshot_service.py](server/opensandbox_server/services/snapshot_service.py)
- [server/tests/test_docker_snapshot_runtime.py](server/tests/test_docker_snapshot_runtime.py)
- [server/tests/test_fsb_snapshot_runtime.py](server/tests/test_fsb_snapshot_runtime.py)
- [server/tests/test_idle_pause_activity.py](server/tests/test_idle_pause_activity.py)
- [server/tests/test_idle_pause_executor.py](server/tests/test_idle_pause_executor.py)
- [server/tests/test_idle_pause_lifecycle_recording.py](server/tests/test_idle_pause_lifecycle_recording.py)
- [server/tests/test_idle_pause_policy.py](server/tests/test_idle_pause_policy.py)
- [server/tests/test_idle_pause_redis_client.py](server/tests/test_idle_pause_redis_client.py)
- [server/tests/test_idle_pause_sweeper.py](server/tests/test_idle_pause_sweeper.py)
- [server/tests/test_k8s_snapshot_runtime.py](server/tests/test_k8s_snapshot_runtime.py)
- [server/tests/test_routes_snapshots.py](server/tests/test_routes_snapshots.py)
- [server/tests/test_snapshot_ha_postgresql_kubernetes.py](server/tests/test_snapshot_ha_postgresql_kubernetes.py)
- [server/tests/test_snapshot_runtime_factory.py](server/tests/test_snapshot_runtime_factory.py)
- [server/tests/test_snapshot_service.py](server/tests/test_snapshot_service.py)

</details>



## Purpose and Scope
This page details the implementation of the Snapshot and Pause/Resume subsystem in OpenSandbox. This subsystem provides mechanisms for capturing, persisting, and restoring sandbox root filesystem states across different runtime backends (Docker image commits, Kubernetes rootfs snapshot CRDs, FastSandbox microVM snapshots, and opt-in QEMU VMState checkpoints) [docs/guides/pause-resume.md:8-11](), [server/opensandbox_server/services/snapshot_service.py:16-27](), [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:15-21](). It covers the server-side orchestrator service (`PersistedSnapshotService`), runtime factories (`CompositeSnapshotRuntime`), pause/resume state machines, idle-pause automation (OSEP-0024), store migration utilities, containerd/image-committer integration, and public REST APIs.

Sources:
- [docs/guides/pause-resume.md:8-11]()
- [server/opensandbox_server/services/snapshot_service.py:16-27]()
- [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:15-21]()

---

## 1. System Architecture & Component Mapping

The snapshot and pause/resume subsystem separates server-side orchestration from runtime-specific execution engines, mapping natural language responsibilities directly to code entities.

```mermaid
graph TD
    API["API Caller /v1/sandboxes/{id}/snapshots"] --> Svc["PersistedSnapshotService\n[server/opensandbox_server/services/snapshot_service.py:114-141]"]
    Svc --> Repo["SnapshotRepository\n[server/opensandbox_server/services/snapshot_repository.py:68-71]"]
    Svc --> Factory["create_snapshot_runtime()\n[server/opensandbox_server/services/snapshot_runtime_factory.py:147-152]"]
    Factory -->|Docker| DSR["DockerSnapshotRuntime\n[server/opensandbox_server/services/docker/snapshot_runtime.py:114-118]"]
    Factory -->|Kubernetes| KSR["KubernetesSnapshotRuntime\n[server/opensandbox_server/services/k8s/snapshot_runtime.py:70-88]"]
    Factory -->|Fast-Sandbox| FSB["FastSandboxSnapshotRuntime\n[server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:101-110]"]
    DSR -->|"container.commit()"| DockerAPI["Docker Engine"]
    KSR -->|"create_custom_object()"| K8sAPI["Kubernetes API Server"]
    K8sAPI -->|"SandboxSnapshot CRD"| Controller["SandboxSnapshotReconciler"]
    Controller -->|"Job: image-committer"| IC["imagecommitter.Orchestrator\n[kubernetes/pkg/imagecommitter/orchestrator.go]()"]
    IC -->|"ContainerdImageBuilder"| Containerd["containerd Socket"]

    style Svc stroke-width:2px
    style Repo stroke-width:2px
    style Controller stroke-width:2px
```

### Component Responsibilities

| Component | Code Entity | Role |
|---|---|---|
| Snapshot Orchestrator | `PersistedSnapshotService` | Coordinates snapshot persistence, validation, thread execution, and startup recovery [server/opensandbox_server/services/snapshot_service.py:114-141]() |
| Runtime Interface | `SnapshotRuntime` | Defines preflight checks, creation, inspection, and deletion hooks for backend runtimes [server/opensandbox_server/services/snapshot_runtime.py:58-125]() |
| Runtime Factory | `CompositeSnapshotRuntime` | Dispatches snapshot operations across Docker, Kubernetes, and Fast-Sandbox backends [server/opensandbox_server/services/snapshot_runtime_factory.py:32-40]() |
| Docker Runtime | `DockerSnapshotRuntime` | Implements `docker commit` snapshotting for local Docker environments [server/opensandbox_server/services/docker/snapshot_runtime.py:114-118]() |
| Kubernetes Runtime | `KubernetesSnapshotRuntime` | Interfaces with `SandboxSnapshot` custom resources for rootfs capture [server/opensandbox_server/services/k8s/snapshot_runtime.py:70-88]() |
| Fast-Sandbox Runtime | `FastSandboxSnapshotRuntime` | Interacts with FastPath v2 and microVM snapshots [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:101-110]() |
| Idle Sweeper | `IdlePauseSweeper` | Automated OSEP-0024 pause loop for idle sandboxes [server/opensandbox_server/integrations/idle_pause/sweeper.py:103-107]() |

Sources:
- [server/opensandbox_server/services/snapshot_service.py:114-141]()
- [server/opensandbox_server/services/snapshot_runtime.py:58-125]()
- [server/opensandbox_server/services/snapshot_runtime_factory.py:32-40]()
- [server/opensandbox_server/services/docker/snapshot_runtime.py:114-118]()
- [server/opensandbox_server/services/k8s/snapshot_runtime.py:70-88]()
- [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:101-110]()
- [server/opensandbox_server/integrations/idle_pause/sweeper.py:103-107]()

---

## 2. Lifecycle State Machine & Transition Logic

Sandboxes and snapshots transition through specific states during pause, commit, and resume operations.

### Sandbox Pause/Resume States
- `Running`: Active and serving traffic [docs/guides/pause-resume.md:57]()
- `Pausing`: Intermediate state while committing rootfs to an OCI image and releasing pods [docs/guides/pause-resume.md:58]()
- `Paused`: Stable state; filesystem is preserved in registry, and cluster resources are released [docs/guides/pause-resume.md:59]()
- `Resuming`: Intermediate state while rewriting template images from the snapshot and recreating runtime pods [docs/guides/pause-resume.md:60]()

### Snapshot Record States (`SnapshotState`)
- `Creating`: Snapshot accepted; rootfs commit and push in progress [server/opensandbox_server/services/snapshot_models.py:62-67]()
- `Ready`: Snapshot committed successfully and available for restoration [server/opensandbox_server/services/snapshot_models.py:62-67]()
- `Failed`: Snapshot creation encountered an error [server/opensandbox_server/services/snapshot_models.py:62-67]()
- `Deleting`: Snapshot resources are being removed [server/opensandbox_server/services/snapshot_models.py:62-67]()

```mermaid
sequenceDiagram
    participant Client as "API Caller"
    participant Svc as "PersistedSnapshotService"
    participant Repo as "SnapshotRepository"
    participant Worker as "ThreadPoolExecutor"
    participant Runtime as "CompositeSnapshotRuntime"

    Client->>Svc: "create_snapshot(sandbox_id, request)"
    Svc->>Svc: "_ensure_source_sandbox_running(sandbox)"
    Svc->>Repo: "create(SnapshotRecord CREATING)"
    Svc->>Worker: "submit(_submit_snapshot_worker)"
    Svc-->>Client: "Return Snapshot (state=Creating)"

    Note over Worker, Runtime: "Asynchronous Execution"

    Worker->>Runtime: "create_snapshot(snapshot_id, sandbox_id)"
    Runtime-->>Worker: "SnapshotRuntimeStatus (READY / FAILED)"
    Worker->>Repo: "update(SnapshotRecord state transition)"
```

Sources:
- [docs/guides/pause-resume.md:57-60]()
- [server/opensandbox_server/services/snapshot_service.py:114-189]()

---

## 3. Service Orchestration & Runtime Backends

### `PersistedSnapshotService` Implementation
`PersistedSnapshotService` inherits from `SnapshotService` and coordinates snapshot requests [server/opensandbox_server/services/snapshot_service.py:114-135]().
- **Validation**: Verifies that the source sandbox is running before accepting snapshot requests [server/opensandbox_server/services/snapshot_service.py:142-145]().
- **Preflight Checks**: Invokes `snapshot_runtime.preflight_create_snapshot()` to validate runtime compatibility (e.g., blocking unsupported gVisor/runsc handlers) [server/opensandbox_server/services/snapshot_service.py:155-177](), [server/opensandbox_server/services/k8s/snapshot_runtime.py:101-159]().
- **Persistence & Dispatch**: Persists a `SnapshotRecord` with `SnapshotState.CREATING` [server/opensandbox_server/services/snapshot_service.py:178-189]() and schedules background execution via `ThreadPoolExecutor` [server/opensandbox_server/services/snapshot_service.py:133-136]().

### Docker Runtime Backend
`DockerSnapshotRuntime` interfaces with the local Docker daemon [server/opensandbox_server/services/docker/snapshot_runtime.py:114-118]().
- **Commit**: Uses `container.commit()` to package the container rootfs into `opensandbox-snapshots:{snapshot_id}` [server/opensandbox_server/services/docker/snapshot_runtime.py:110-112](), [server/opensandbox_server/services/docker/snapshot_runtime.py:148-155]().
- **Inspection & Cleanup**: Implements `get_snapshot_status()` to recover states after server restarts and `delete_snapshot()` to remove local images [server/opensandbox_server/services/docker/snapshot_runtime.py:157-167]().

### Kubernetes Runtime Backend
`KubernetesSnapshotRuntime` manages `SandboxSnapshot` custom resources [server/opensandbox_server/services/k8s/snapshot_runtime.py:70-88]().
- **Naming**: Generates stable resource names (`osb-snap-...`) using SHA-256 or UUID hex encoding [server/opensandbox_server/services/k8s/snapshot_runtime.py:54-67]().
- **Polling & Watches**: Continuously queries custom object status and registers namespace watches to converge terminal phases (`Succeed` or `Failed`) [server/opensandbox_server/services/k8s/snapshot_runtime.py:70-88]().

### FastSandbox Runtime Backend
`FastSandboxSnapshotRuntime` interacts with FastPath v2 to submit `CreateSandboxSnapshot` RPC requests and converge via microVM snapshot watches [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:15-21](), [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:101-110]().

Sources:
- [server/opensandbox_server/services/snapshot_service.py:114-189]()
- [server/opensandbox_server/services/docker/snapshot_runtime.py:110-167]()
- [server/opensandbox_server/services/k8s/snapshot_runtime.py:54-88]()
- [server/opensandbox_server/services/fast_sandbox/snapshot_runtime.py:15-21]()

---

## 4. Image Committer & Containerd Integration

In Kubernetes environments, snapshot creation delegates rootfs commits to a specialized Go binary (`image-committer`) running as a Job on the sandbox node [docs/guides/pause-resume.md:107-119]().

### `ContainerdImageBuilder` Workflow
1. **Lease Acquisition**: Creates a containerd lease with random ID and 1-hour expiration [kubernetes/pkg/imagecommitter/image_containerd.go:59-63]().
2. **Base Image Recovery**: Loads the container reference, ensures base image content is available, and reads the source manifest and config [kubernetes/pkg/imagecommitter/image_containerd.go:65-93]().
3. **Diff Creation**: Uses `rootfs.CreateDiff()` against the container's snapshotter and snapshot key to generate the uncompressed diff descriptor [kubernetes/pkg/imagecommitter/image_containerd.go:96-106]().
4. **Image Assembly**: Appends the new diff layer to the image config and writes out the combined OCI manifest and config blobs [kubernetes/pkg/imagecommitter/image_containerd.go:124-171]().

Sources:
- [docs/guides/pause-resume.md:107-119]()
- [kubernetes/pkg/imagecommitter/image_containerd.go:59-171]()

---

## 5. Idle Pause Automation (OSEP-0024)

OpenSandbox supports automatic pausing of idle sandboxes through the `IdlePauseSweeper` loop (OSEP-0024) [server/opensandbox_server/integrations/idle_pause/sweeper.py:15-27]().

### Sweeper Gates and Flow
- **Evaluation**: The sweeper evaluates candidate sandboxes against their `IdlePolicy` configurations and activity records [server/opensandbox_server/integrations/idle_pause/sweeper.py:21-26]().
- **Distributed Locking**: Employs `PauseLockManager` to admit one replica per idle episode, ensuring multi-replica safety without explicit cluster-wide leader election [server/opensandbox_server/integrations/idle_pause/sweeper.py:17-19]().
- **FastPath Execution**: Invokes `FastPathPauseExecutor` to idempotently trigger sandbox pause requests [server/opensandbox_server/integrations/idle_pause/sweeper.py:18-19]().

Sources:
- [server/opensandbox_server/integrations/idle_pause/sweeper.py:15-27]()

---

## 6. Store Migration & Multi-Tenancy

OpenSandbox supports persisting snapshot catalogs across storage layers using repositories such as `SQLiteSnapshotRepository` and PostgreSQL repositories, alongside CLI migration tools (`osb migrate-snapshots`).

### Multi-Tenancy Enforcement
- **Namespaces**: Snapshot records include a `namespace` property tied to the tenant context [server/opensandbox_server/services/snapshot_service.py:155-159]().
- **Context Resolution**: The tenant namespace is retrieved via tenant middleware and automatically applied to all database and runtime filtering queries [server/opensandbox_server/services/snapshot_service.py:72](), [server/opensandbox_server/services/snapshot_service.py:155-188]().

| Endpoint | Method | Action | Code Entity |
|---|---|---|---|
| `/v1/sandboxes/{id}/snapshots` | `POST` | Create Snapshot | `PersistedSnapshotService.create_snapshot()` [server/opensandbox_server/services/snapshot_service.py:88-89]() |
| `/v1/snapshots` | `GET` | List Snapshots | `PersistedSnapshotService.list_snapshots()` [server/opensandbox_server/services/snapshot_service.py:92-93]() |
| `/v1/snapshots/{id}` | `GET` | Get Snapshot | `PersistedSnapshotService.get_snapshot()` [server/opensandbox_server/services/snapshot_service.py:96-97]() |
| `/v1/snapshots/{id}` | `DELETE` | Delete Snapshot | `PersistedSnapshotService.delete_snapshot()` [server/opensandbox_server/services/snapshot_service.py:100-101]() |

Sources:
- [server/opensandbox_server/services/snapshot_service.py:72]()
- [server/opensandbox_server/services/snapshot_service.py:88-101]()
- [server/opensandbox_server/services/snapshot_service.py:155-188]()

---

# Summary

The Snapshot & Pause/Resume subsystem in OpenSandbox provides a robust, extensible framework for saving and restoring sandbox filesystem states, abstracted across runtime backends like Docker, Kubernetes rootfs snapshots, FastPath microVMs, and image-committer workflows. It is architected for asynchronous snapshot creation with concurrency safely managed by a thread pool, paired with a persistent snapshot catalog supporting SQLite and PostgreSQL. Kubernetes pause/resume leverages CRD-driven workflows and controller jobs for rootfs commits, while Docker uses direct image commits. Automated idle pausing via `IdlePauseSweeper` (OSEP-0024) handles lifecycle quiescence, and well-defined APIs and tenant isolation mechanisms ensure secure multi-tenant operations.

---

# End of 2.5 Snapshot & Pause/Resume

---

# Page: Diagnostics & DevOps API

# Diagnostics & DevOps API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/opensandbox_cli/skills/opensandbox-sandbox-troubleshooting.md](cli/src/opensandbox_cli/skills/opensandbox-sandbox-troubleshooting.md)
- [sdks/sandbox/javascript/src/openapi/diagnosticClient.ts](sdks/sandbox/javascript/src/openapi/diagnosticClient.ts)
- [sdks/sandbox/javascript/tests/diagnostics.test.mjs](sdks/sandbox/javascript/tests/diagnostics.test.mjs)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_context.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_context.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_events.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_events.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_logs.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/api/diagnostics/get_sandboxes_sandbox_id_diagnostics_logs.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/__init__.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/__init__.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response.py)
- [sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response_backend_identifiers.py](sdks/sandbox/python/src/opensandbox/api/diagnostic/models/diagnostic_context_response_backend_identifiers.py)
- [server/opensandbox_server/api/devops.py](server/opensandbox_server/api/devops.py)
- [server/opensandbox_server/services/diagnostics.py](server/opensandbox_server/services/diagnostics.py)
- [server/opensandbox_server/services/docker/docker_diagnostics.py](server/opensandbox_server/services/docker/docker_diagnostics.py)
- [server/opensandbox_server/services/k8s/k8s_diagnostics.py](server/opensandbox_server/services/k8s/k8s_diagnostics.py)
- [server/opensandbox_server/services/sandbox_service.py](server/opensandbox_server/services/sandbox_service.py)
- [server/tests/k8s/test_k8s_diagnostics.py](server/tests/k8s/test_k8s_diagnostics.py)
- [server/tests/test_devops.py](server/tests/test_devops.py)
- [server/tests/test_diagnostic_context.py](server/tests/test_diagnostic_context.py)
- [server/tests/test_docker_diagnostics.py](server/tests/test_docker_diagnostics.py)
- [specs/README.md](specs/README.md)
- [specs/README_zh.md](specs/README_zh.md)
- [specs/diagnostic-api.yml](specs/diagnostic-api.yml)
- [tests/csharp/OpenSandbox.E2ETests/DiagnosticsE2ETests.cs](tests/csharp/OpenSandbox.E2ETests/DiagnosticsE2ETests.cs)

</details>



## Purpose and Scope

The Diagnostics & DevOps API provides operational introspection and troubleshooting facilities for OpenSandbox environments. It allows human operators, troubleshooting CLIs, and AI agents to collect diagnostic telemetry—such as container logs, platform events, container inspection states, and structured diagnostic context—without requiring a complex distributed tracing or observability stack.

This page details the implementation of the DevOps API router (`server/opensandbox_server/api/devops.py`) [server/opensandbox_server/api/devops.py:16-21](), runtime diagnostic mixins for Kubernetes (`server/opensandbox_server/services/k8s/k8s_diagnostics.py`) [server/opensandbox_server/services/k8s/k8s_diagnostics.py:16-20]() and Docker (`server/opensandbox_server/services/docker/docker_diagnostics.py`) [server/opensandbox_server/services/docker/docker_diagnostics.py:16-20](), and the structured diagnostic descriptor schema defined in OpenAPI specifications (`specs/diagnostic-api.yml`) [specs/diagnostic-api.yml:6-14]().

Sources:
- `[server/opensandbox_server/api/devops.py:16-21]()`
- `[server/opensandbox_server/services/k8s/k8s_diagnostics.py:16-20]()`
- `[server/opensandbox_server/services/docker/docker_diagnostics.py:16-20]()`
- `[specs/diagnostic-api.yml:6-14]()`

---

## DevOps Router & API Endpoints

Implemented as a FastAPI router in `server/opensandbox_server/api/devops.py`, the DevOps API exposes endpoints for diagnostic context, log retrieval, event inspection, and container introspection. Requests containing the `scope` query parameter invoke the stable JSON Diagnostics API, whereas requests omitting `scope` fall back to legacy plain-text responses for backward compatibility.

### Endpoints Overview

| Route | Method | Description | Return Format |
| :--- | :--- | :--- | :--- |
| `/v1/sandboxes/{sandbox_id}/diagnostics/context` | `GET` | Identify runtime backend and diagnostic identifiers | `DiagnosticContext` JSON model |
| `/v1/sandboxes/{sandbox_id}/diagnostics/logs` | `GET` | Retrieve container logs (with scope or legacy tail/since/container) | JSON descriptor (`scope` present) or `PlainTextResponse` |
| `/v1/sandboxes/{sandbox_id}/diagnostics/inspect` | `GET` | Retrieve detailed container inspection info | `PlainTextResponse` (Deprecated) |
| `/v1/sandboxes/{sandbox_id}/diagnostics/events` | `GET` | Retrieve runtime or platform events | JSON descriptor (`scope` present) or `PlainTextResponse` |
| `/v1/sandboxes/{sandbox_id}/diagnostics/summary` | `GET` | Combined one-shot diagnostics summary | `PlainTextResponse` (Deprecated) |

Sources:
- `[server/opensandbox_server/api/devops.py:36-185]()`

---

## Stable Diagnostics API & Structured Descriptors

The stable Diagnostics API relies on structured descriptors to wrap diagnostic payloads with metadata such as truncation status, content length, and delivery configurations.

### Key Classes and Functions

- **`DiagnosticResult`**: A dataclass holding `sandbox_id`, `kind` (`"logs"` or `"events"`), `scope`, `content`, `truncated`, and `warnings`.
- **`DiagnosticContext`**: A model defined in `server/opensandbox_server/services/diagnostics.py` containing `sandbox_id`, `state`, `backend_type`, and `backend_identifiers`.
- **`_diagnostic_inline_response`**: Builds a JSON response containing metadata like `contentType`, `contentLength`, and `delivery: "inline"` `[server/opensandbox_server/api/devops.py:47-63]()`.
- **`_deprecated_plain_text_response`**: Wraps raw string content in a `PlainTextResponse` with a `Deprecation: true` header `[server/opensandbox_server/api/devops.py:66-70]()`.

Sources:
- `[server/opensandbox_server/api/devops.py:47-70]()`
- `[server/opensandbox_server/services/diagnostics.py:25-35]()`

---

## Kubernetes Diagnostics Mixin (`K8sDiagnosticsMixin`)

The `K8sDiagnosticsMixin` class in `server/opensandbox_server/services/k8s/k8s_diagnostics.py` implements log collection, pod resolution, and event tracking for the Kubernetes runtime backend (`KubernetesSandboxService`).

### Pod Resolution and Default Containers

- **`get_sandbox_diagnostic_context`**: Resolves the target namespace, retrieves the owned workload using `_get_owned_workload_or_404`, maps it via `_build_sandbox_from_workload`, and extracts K8s-specific identifiers (`namespace`, `workloadName`, `workloadUid`, `podName`) [server/opensandbox_server/services/k8s/k8s_diagnostics.py:75-101]().
- **`_find_pod_for_sandbox`**: Locates the target Kubernetes Pod using `SANDBOX_ID_LABEL` selector matching or falling back to pool allocation annotations when pods lack direct labels [server/opensandbox_server/services/k8s/k8s_diagnostics.py:169-182]().
- **`DEFAULT_LOG_CONTAINER`**: Set to `"sandbox"`, this ensures Kubernetes queries the canonical user workload container when multi-container pods (which include sidecars like `"egress"` or init containers like `"execd-installer"`) are encountered [server/opensandbox_server/services/k8s/k8s_diagnostics.py:54-59]().
- **`_parse_since`**: Converts human-readable duration strings (e.g., `'10m'`, `'1h'`) into integer seconds for Kubernetes log filtering [server/opensandbox_server/services/k8s/k8s_diagnostics.py:62-69]().

Sources:
- `[server/opensandbox_server/services/k8s/k8s_diagnostics.py:54-101]()`
- `[server/opensandbox_server/services/k8s/k8s_diagnostics.py:169-182]()`

---

## Docker Diagnostics Mixin (`DockerDiagnosticsMixin`)

The `DockerDiagnosticsMixin` class in `server/opensandbox_server/services/docker/docker_diagnostics.py` provides parity for Docker-backed sandboxes (`DockerSandboxService`).

### Implementation Details

- **`get_sandbox_diagnostic_context`**: Inspects the owned container via `_get_container_by_sandbox_id`, evaluates lifecycle state via `_container_lifecycle_state`, and returns backend identifiers like `containerId` and `containerName` without triggering an image lookup [server/opensandbox_server/services/docker/docker_diagnostics.py:84-94]().
- **`_parse_since_to_timestamp`**: Converts relative duration strings (e.g. `'10m'`) into absolute Unix timestamps (`now - duration`) as required by the Docker SDK [server/opensandbox_server/services/docker/docker_diagnostics.py:45-58]().
- **`_container_lifecycle_state`**: Classifies container status codes (`running`, `paused`, `restarting`, `created`, `exited`, `dead`) into standard sandbox states (`Running`, `Paused`, `Pending`, `Terminated`, `Failed`, `Unknown`) [server/opensandbox_server/services/docker/docker_diagnostics.py:61-78]().

Sources:
- `[server/opensandbox_server/services/docker/docker_diagnostics.py:45-94]()`

---

## Code Entity Mapping & Data Flows

The following diagrams bridge the natural language concepts of diagnostic data retrieval to their concrete code entities within the codebase.

### Diagram 1: Diagnostic Retrieval Request Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant Client as "TestClient_or_osb_CLI"
    participant Router as "opensandbox_server.api.devops.get_sandbox_logs"
    participant Svc as "DockerSandboxService_or_KubernetesSandboxService"
    participant Mixin as "DockerDiagnosticsMixin_or_K8sDiagnosticsMixin"
    participant RuntimeAPI as "docker.client_or_kubernetes.client.CoreV1Api"

    Client->>Router: "GET /sandboxes/{id}/diagnostics/logs?scope=container"
    Router->>Svc: "get_sandbox_log_diagnostics(sandbox_id, scope)"
    Svc->>Mixin: "get_sandbox_log_diagnostics(sandbox_id, scope)"
    Mixin->>Mixin: "limit_diagnostic_lines(content, limit)"
    Mixin->>RuntimeAPI: "container.logs(...) or read_namespaced_pod_log(...)"
    RuntimeAPI-->>Mixin: "Raw log bytes/string"
    Mixin-->>Svc: "DiagnosticResult object"
    Svc-->>Router: "DiagnosticResult object"
    Router->>Router: "_diagnostic_inline_response(result)"
    Router-->>Client: "JSONResponse (status_code=200)"
```
Sources:
- `[server/opensandbox_server/api/devops.py:86-120]()`
- `[server/opensandbox_server/services/k8s/k8s_diagnostics.py:103-136]()`
- `[server/opensandbox_server/services/docker/docker_diagnostics.py:96-130]()`

### Diagram 2: Architectural Code Entity Mapping

```mermaid
graph TD
    subgraph "FastAPI_Router_Layer"
        DevOpsApi["opensandbox_server.api.devops"]
        ContextRoute["get_sandbox_diagnostic_context"]
        LogsRoute["get_sandbox_logs"]
        EventsRoute["get_sandbox_events"]
        InspectRoute["get_sandbox_inspect"]
    end

    subgraph "Diagnostic_Utilities"
        DiagModule["opensandbox_server.services.diagnostics"]
        DiagResult["DiagnosticResult"]
        DiagContext["DiagnosticContext"]
        LimitFunc["limit_diagnostic_lines"]
        ErrorFunc["unsupported_scope_error"]
    end

    subgraph "Runtime_Mixin_Layer"
        K8sMixin["opensandbox_server.services.k8s.k8s_diagnostics.K8sDiagnosticsMixin"]
        DockerMixin["opensandbox_server.services.docker.docker_diagnostics.DockerDiagnosticsMixin"]
        FindPod["_find_pod_for_sandbox"]
        ParseSince["_parse_since"]
        ContainerState["_container_lifecycle_state"]
    end

    DevOpsApi --> ContextRoute
    DevOpsApi --> LogsRoute
    DevOpsApi --> EventsRoute
    DevOpsApi --> InspectRoute

    ContextRoute --> DiagModule
    LogsRoute --> DiagModule
    EventsRoute --> DiagModule
    DiagModule --> DiagResult
    DiagModule --> DiagContext
    DiagModule --> LimitFunc
    DiagModule --> ErrorFunc

    K8sMixin --> FindPod
    K8sMixin --> ParseSince
    DockerMixin --> ContainerState
```
Sources:
- `[server/opensandbox_server/api/devops.py:36-171]()`
- `[server/opensandbox_server/services/k8s/k8s_diagnostics.py:72-167]()`
- `[server/opensandbox_server/services/docker/docker_diagnostics.py:61-94]()`

---

# Page: Fast Sandbox (Fsb) Runtime & Templates

# Fast Sandbox (Fsb) Runtime & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/fast-sandbox-test.yml](.github/workflows/fast-sandbox-test.yml)
- [.github/workflows/kubernetes-nightly-build.yml](.github/workflows/kubernetes-nightly-build.yml)
- [docs/architecture/fast-sandbox/firecracker.md](docs/architecture/fast-sandbox/firecracker.md)
- [docs/architecture/fast-sandbox/index.md](docs/architecture/fast-sandbox/index.md)
- [docs/architecture/fast-sandbox/performance.md](docs/architecture/fast-sandbox/performance.md)
- [docs/architecture/fast-sandbox/scheduling.md](docs/architecture/fast-sandbox/scheduling.md)
- [docs/architecture/fast-sandbox/storage.md](docs/architecture/fast-sandbox/storage.md)
- [docs/architecture/fast-sandbox/templates.md](docs/architecture/fast-sandbox/templates.md)
- [docs/public/architecture/fast-sandbox/architecture.html](docs/public/architecture/fast-sandbox/architecture.html)
- [docs/public/architecture/fast-sandbox/architecture.spec.json](docs/public/architecture/fast-sandbox/architecture.spec.json)
- [docs/public/benchmarks/fast-sandbox-ack-2026-10-08.json](docs/public/benchmarks/fast-sandbox-ack-2026-10-08.json)
- [examples/agent-sandbox/README.md](examples/agent-sandbox/README.md)
- [examples/code-interpreter/README.md](examples/code-interpreter/README.md)
- [kubernetes/config/samples/sandbox_v1alpha1_pool.yaml](kubernetes/config/samples/sandbox_v1alpha1_pool.yaml)
- [manifests/HELM-DEPLOYMENT.md](manifests/HELM-DEPLOYMENT.md)
- [manifests/Makefile](manifests/Makefile)
- [manifests/README.md](manifests/README.md)
- [manifests/charts/base/templates/fast-sandbox-rbac.yaml](manifests/charts/base/templates/fast-sandbox-rbac.yaml)
- [manifests/charts/base/values.yaml](manifests/charts/base/values.yaml)
- [manifests/charts/ingress-gateway/templates/_helpers.tpl](manifests/charts/ingress-gateway/templates/_helpers.tpl)
- [manifests/charts/ingress-gateway/templates/deployment.yaml](manifests/charts/ingress-gateway/templates/deployment.yaml)
- [manifests/charts/ingress-gateway/values.yaml](manifests/charts/ingress-gateway/values.yaml)
- [oseps/0004-secure-container-runtime.md](oseps/0004-secure-container-runtime.md)
- [oseps/0007-fast-sandbox-runtime-support.md](oseps/0007-fast-sandbox-runtime-support.md)
- [scripts/fast-sandbox-env/README.md](scripts/fast-sandbox-env/README.md)
- [scripts/fast-sandbox-env/create-bench.py](scripts/fast-sandbox-env/create-bench.py)
- [scripts/fast-sandbox-env/integration-env.sh](scripts/fast-sandbox-env/integration-env.sh)
- [scripts/fast-sandbox-env/integration.sh](scripts/fast-sandbox-env/integration.sh)
- [scripts/fast-sandbox-env/lib.sh](scripts/fast-sandbox-env/lib.sh)
- [scripts/fast-sandbox-env/manifests/cluster/kind-cluster.yaml](scripts/fast-sandbox-env/manifests/cluster/kind-cluster.yaml)
- [scripts/fast-sandbox-env/manifests/idle-pause/redis.yaml](scripts/fast-sandbox-env/manifests/idle-pause/redis.yaml)
- [scripts/fast-sandbox-env/manifests/pool/firecracker-egress-pool.yaml](scripts/fast-sandbox-env/manifests/pool/firecracker-egress-pool.yaml)
- [scripts/fast-sandbox-env/manifests/pool/firecracker-egress-resource-aware-pool.yaml](scripts/fast-sandbox-env/manifests/pool/firecracker-egress-resource-aware-pool.yaml)
- [scripts/fast-sandbox-env/verify/idle-pause.sh](scripts/fast-sandbox-env/verify/idle-pause.sh)
- [scripts/fast-sandbox-env/verify/init-mode.sh](scripts/fast-sandbox-env/verify/init-mode.sh)
- [scripts/fast-sandbox-env/verify/pause-resume.sh](scripts/fast-sandbox-env/verify/pause-resume.sh)
- [scripts/fast-sandbox-env/verify/resourceaware.sh](scripts/fast-sandbox-env/verify/resourceaware.sh)
- [scripts/fast-sandbox-env/verify/sandbox.sh](scripts/fast-sandbox-env/verify/sandbox.sh)
- [scripts/fast-sandbox-env/verify/snapshot.sh](scripts/fast-sandbox-env/verify/snapshot.sh)
- [scripts/fast-sandbox-env/verify/vault.sh](scripts/fast-sandbox-env/verify/vault.sh)
- [scripts/fast-sandbox-state-root-setup.sh](scripts/fast-sandbox-state-root-setup.sh)
- [scripts/tests/test_fast_sandbox_state_root_setup.py](scripts/tests/test_fast_sandbox_state_root_setup.py)
- [server/DEVELOPMENT.md](server/DEVELOPMENT.md)
- [server/opensandbox_server/api/templates.py](server/opensandbox_server/api/templates.py)
- [server/opensandbox_server/services/fast_sandbox/create_mapping.py](server/opensandbox_server/services/fast_sandbox/create_mapping.py)
- [server/opensandbox_server/services/fast_sandbox/service.py](server/opensandbox_server/services/fast_sandbox/service.py)
- [server/opensandbox_server/services/templates/template_service.py](server/opensandbox_server/services/templates/template_service.py)
- [server/tests/test_fsb_mapping.py](server/tests/test_fsb_mapping.py)
- [server/tests/test_fsb_service.py](server/tests/test_fsb_service.py)
- [server/tests/test_templates.py](server/tests/test_templates.py)
- [tests/python/tests/test_fsb_idle_pause_e2e.py](tests/python/tests/test_fsb_idle_pause_e2e.py)

</details>



## Purpose and Scope

This page details the **Fast Sandbox (Fsb)** microVM runtime integration within OpenSandbox, as formalized in **OSEP-0007** [oseps/0007-fast-sandbox-runtime-support.md:1-40](), and extended with auto-pause and wake-on-access lifecycle automation under **OSEP-0024** [scripts/fast-sandbox-env/README.md:35-38](). The fast-sandbox backend enables rapid, high-density sandbox provisioning by running workloads inside Firecracker microVMs hosted in pre-warmed **Fastlet** pods [oseps/0007-fast-sandbox-runtime-support.md:40-45](). A direct gRPC FastPath control plane bypasses the Kubernetes scheduler, watch propagation, and kubelet reconciliation during sandbox creation hot paths, significantly reducing startup latency [oseps/0007-fast-sandbox-runtime-support.md:56-62]().

Sources: `oseps/0007-fast-sandbox-runtime-support.md:1-62()`, `scripts/fast-sandbox-env/README.md:35-38()`

---

## 1. `FsbSandboxService` & FastPath Control Plane

The Fast Sandbox runtime is encapsulated in `FastSandboxService` [server/opensandbox_server/services/fast_sandbox/service.py:128-133](), which implements both the `SandboxService` and `ExtensionService` interfaces. It is integrated alongside the Kubernetes backend under the composite service architecture [server/tests/test_fsb_service.py:50-60](). Sandbox creation payloads are validated and mapped via `map_create_request` [server/opensandbox_server/services/fast_sandbox/create_mapping.py:71-75]() before being submitted over gRPC.

### Data Flow and Key Classes

- **Client Request:** Lifecycle creation requests carrying a `templateId` are routed to the `FastSandboxService` instance [server/opensandbox_server/services/fast_sandbox/service.py:128-133]().
- **Mapping Layer:** `map_create_request` translates OpenSandbox `CreateSandboxRequest` schemas into FastPath protobuf structures (`fastpath_pb2.CreateSandboxRequest`) [server/opensandbox_server/services/fast_sandbox/create_mapping.py:71-92]().
- **`FastPathClient`:** Manages gRPC transport against the configured fast-path endpoint [server/opensandbox_server/services/fast_sandbox/service.py:142-145](), [server/opensandbox_server/services/fast_sandbox/fastpath_client.py:1-50]().
- **Fastlet Pod:** Receives the fully populated gRPC message and provisions the Firecracker microVM instance directly [oseps/0007-fast-sandbox-runtime-support.md:40-45]().

Title: "FastPath gRPC Request Routing and Class Mapping"
```mermaid
graph TD
    Client["Client POST /sandboxes"] --> FastAPI["FastAPI router opensandbox_server/api/sandbox.py"]
    FastAPI --> Composite["CompositeSandboxService opensandbox_server/services/composite_service.py"]
    Composite -->|Prefix fsb-| FSB["FastSandboxService server/opensandbox_server/services/fast_sandbox/service.py"]
    FSB --> MapReq["map_create_request server/opensandbox_server/services/fast_sandbox/create_mapping.py"]
    MapReq --> FPClient["FastPathClient server/opensandbox_server/services/fast_sandbox/fastpath_client.py"]
    FPClient -->|CreateSandbox gRPC| FastPath["FastPathServiceServicer server/tests/test_fsb_service.py"]
    FastPath --> Fastlet["Fastlet Pod hosting Firecracker microVM"]
```

Sources: `server/opensandbox_server/services/fast_sandbox/service.py:128-145()`, `server/opensandbox_server/services/fast_sandbox/create_mapping.py:71-92()`, `server/tests/test_fsb_service.py:66-110()`

---

## 2. Template Service & Golden-Image Templates

Fast Sandbox leverages a **template-based sandbox creation** model [oseps/0007-fast-sandbox-runtime-support.md:40-45](). Templates encapsulate golden images and are managed via `FastSandboxTemplateService` [server/opensandbox_server/services/templates/template_service.py:15-21]() and endpoints defined in `server/opensandbox_server/api/templates.py`. Templates are tenant-scoped, persisted via SQLite repositories (`SQLiteFastSandboxTemplateRepository`), and backed by fast-sandbox `SandboxTemplate` custom resources [server/tests/test_templates.py:35-43]().

### Template Lifecycle

| Phase      | Description                                        | Next Transition           |
|------------|--------------------------------------------------|---------------------------|
| `Pending`  | Template created and submitted; builder pod scheduled | `Building` [server/tests/test_templates.py:35-43]() |
| `Building` | Rootfs checkpointing, compression, and baking in progress | `Succeeded` or `Failed` [server/tests/test_templates.py:35-43]() |
| `Succeeded`| Golden image baked successfully and ready for instantiation | Terminal [server/tests/test_templates.py:35-43]() |
| `Failed`   | Build failed; error logs available via diagnostics  | Terminal [server/tests/test_templates.py:35-43]() |

The golden image baking process integrates essential components like the `execd` daemon directly into the root filesystem to guarantee immediate readiness upon instantiation [scripts/fast-sandbox-env/README.md:10-18]().

Sources: `server/opensandbox_server/services/templates/template_service.py:15-21()`, `server/tests/test_templates.py:35-43()`, `scripts/fast-sandbox-env/README.md:10-18()`

---

## 3. Checkpoints, Storage, & Scheduling Architecture

Fast Sandbox employs specialized artifact distribution and storage mechanisms distinct from standard Kubernetes scheduling:

### DART Artifact Delivery

- **DART (Distributed Artifact Runtime Transport):** A peer-to-peer artifact distribution daemon deployed on every worker node [scripts/fast-sandbox-env/README.md:27-33]().
- During sandbox creation, the fastlet runtime fetches root filesystem layers via DART using headless services for efficient peer discovery [scripts/fast-sandbox-env/README.md:27-33]().

### XFS StateRoot with Reflink

- The root filesystem uses an XFS-based StateRoot with reflink (`cp --reflink=always`) support [scripts/fast-sandbox-env/integration-env.sh:76-77]().
- This enables instant zero-copy cloning of the rootfs for Firecracker microVMs, minimizing startup latency [scripts/fast-sandbox-env/integration-env.sh:76-80]().

### Top-K Candidate Selection & Atomic Admission

- Fast Sandbox avoids traditional Kubernetes per-sandbox scheduling delays by maintaining an in-memory Top-K registry [oseps/0007-fast-sandbox-runtime-support.md:56-62]().
- Placement ranking criteria include image-cache affinity, load balancing across nodes, and stable tiebreaking hashes [oseps/0007-fast-sandbox-runtime-support.md:56-62]().

Sources: `scripts/fast-sandbox-env/integration-env.sh:76-80()`, `scripts/fast-sandbox-env/README.md:27-33()`, `oseps/0007-fast-sandbox-runtime-support.md:56-62()`

---

## 4. Firecracker Runtime & Egress Integration

Sandboxes run inside **Firecracker microVMs** managed by Fastlet pods [oseps/0007-fast-sandbox-runtime-support.md:40-45](). Egress policy enforcement is integrated directly via fast-sandbox action bindings [server/opensandbox_server/services/fast_sandbox/create_mapping.py:100-108]().

### Network Data Plane Architecture

Title: "Firecracker MicroVM and Egress Sidecar Architecture"
```mermaid
graph LR
    subgraph FastletPod["Fastlet Pod container"]
        FC["Firecracker MicroVM"]
        NetNS["Network Namespace"]
        EgressSidecar["OpenSandbox Egress Sidecar components/egress/"]
    end

    FC -->|vhost-user| NetNS
    NetNS --> EgressSidecar
    EgressSidecar -->|dns+nftables| ExtNet["External Network"]

    FsbService["FastSandboxService server/opensandbox_server/services/fast_sandbox/service.py"] -->|Sandbox Actions / ActionBindings| FastPath["FastPath gRPC Server"]
    FastPath --> FC

    subgraph CodeSpace
        NP["Network Policy Module server/opensandbox_server/services/fast_sandbox/network_policy.py"]
        Manifest["Pool Manifest scripts/fast-sandbox-env/manifests/pool/firecracker-egress-pool.yaml"]
    end
```

Sources: `oseps/0007-fast-sandbox-runtime-support.md:40-45()`, `server/opensandbox_server/services/fast_sandbox/create_mapping.py:100-108()`, `server/opensandbox_server/services/fast_sandbox/service.py:128-133()`

---

## 5. Auto-Pause & Wake-on-Access (OSEP-0024)

Introduced via **OSEP-0024**, fast-sandbox supports automated lifecycle scaling through **auto-pause** and **wake-on-access** [tests/python/tests/test_fsb_idle_pause_e2e.py:16-30](). This mechanism suspends inactive sandboxes to conserve resources and restores them dynamically upon incoming requests [scripts/fast-sandbox-env/README.md:35-38]().

### Key Components and Code Entities

- **Activity Tracking & Ingress Routing:** The ingress gateway tracks activity timestamps in Redis via `ActivityRecorder` [server/opensandbox_server/services/activity_recorder.py:1-28]().
- **Idle Sweeper Loop:** `IdlePauseSweeper` periodically evaluates sandbox activity against configured `idlePolicy.idleTimeoutSeconds` thresholds and triggers FastPath `PauseSandbox` operations [server/opensandbox_server/services/fast_sandbox/service.py:150-165]().
- **Wake-on-Access Path:** When traffic arrives for a paused sandbox, `CRPolicySource` checks permissions [components/ingress/pkg/idlepolicy/crsource.go:52-125](), the waker executes `ResumeSandbox` via singleflight, and the request is parked until the guest finishes restoring [components/ingress/pkg/wake/wake.go:75-189]().

Title: "OSEP-0024 Auto-Pause and Wake-on-Access Data Flow"
```mermaid
graph TD
    Client["Client HTTP Request"] --> Gateway["Ingress Gateway components/ingress/"]
    Gateway -->|ResolveEndpoint checks state| Paused{"Sandbox Paused?"}
    Paused -->|Yes| WakeCheck["CRPolicySource components/ingress/pkg/idlepolicy/crsource.go"]
    WakeCheck -->|Allowed| Waker["Waker components/ingress/pkg/wake/wake.go"]
    Waker -->|ResumeSandbox gRPC| FastPath["FastPath / Fastlet"]
    Waker -->|Park Request| Parking["Parking Lot / Singleflight"]
    FastPath --> Running["Sandbox Restored & Running"]
    Parking -->|Forward Request| Running
    Gateway -->|Active Traffic| Activity["ActivityRecorder server/opensandbox_server/services/activity_recorder.py"]
    Activity --> Redis[(Redis)]
    Sweeper["IdlePauseSweeper server/opensandbox_server/integrations/idle_pause/sweeper.py"] -->|Sweeps idle sandboxes| Redis
    Sweeper -->|PauseSandbox RPC| FastPath
```

Sources: `tests/python/tests/test_fsb_idle_pause_e2e.py:16-30()`, `server/opensandbox_server/services/activity_recorder.py:1-28()`, `components/ingress/pkg/wake/wake.go:75-189()`, `components/ingress/pkg/idlepolicy/crsource.go:52-125()`

---

## 6. Fast-Sandbox Helm Chart & Integration Environment

### Helm Chart Packaging

Fast Sandbox components are packaged as Helm charts under `manifests/charts/fast-sandbox` [scripts/fast-sandbox-env/README.md:1-6](), including control plane managers, Fastlet node agents, builder pods, DART artifact stores, and egress sidecar integrations [scripts/fast-sandbox-env/README.md:1-6](). The upstream source version is pinned in `manifests/third-party/fast-sandbox.commit` [scripts/fast-sandbox-env/integration-env.sh:111-114]().

### Integration Environment Script

The integration environment script (`scripts/fast-sandbox-env/integration-env.sh`) automates local and CI test cycles [scripts/fast-sandbox-env/integration-env.sh:16-35]():
- Provisions a multi-node `kind` cluster with KVM passthrough and XFS StateRoot reflink storage [scripts/fast-sandbox-env/README.md:15-20]()
- Deploys base CRDs, RBAC, and fast-sandbox control plane charts [scripts/fast-sandbox-env/README.md:1-6]()
- Applies SandboxPool custom resources configured with Firecracker and egress sidecars [scripts/fast-sandbox-env/README.md:1-6]()
- Runs the validation suite (`verify-native`, `verify-overlaybd`, `sdk-e2e`, and `idle-e2e`) using the Python SDK and integration tests (`tests/python/tests/test_fsb_idle_pause_e2e.py`) [scripts/fast-sandbox-env/README.md:21-33](), [.github/workflows/fast-sandbox-test.yml:75-95]()

Sources: `scripts/fast-sandbox-env/integration-env.sh:16-35()`, `scripts/fast-sandbox-env/README.md:1-33()`, `.github/workflows/fast-sandbox-test.yml:75-95()`

---

## Summary Table: Fast Sandbox Component Roles and Locations

| Component             | Description                                          | Path / Location                                      |
|-----------------------|------------------------------------------------------|-----------------------------------------------------|
| `FastSandboxService`  | Implements sandbox lifecycle & execd on FastPath     | `server/opensandbox_server/services/fast_sandbox/service.py` [server/tests/test_fsb_service.py:50-60]() |
| `FastPathClient`      | gRPC client wrapping fast-sandbox protobuf API       | `server/opensandbox_server/services/fast_sandbox/fastpath_client.py` [server/tests/test_fsb_service.py:48-52]() |
| TemplateService       | Template CRUD API & metadata store integration        | `server/opensandbox_server/services/templates/template_service.py` [server/tests/test_templates.py:41-43]() |
| Fast-sandbox CRDs     | SandboxTemplate, Sandbox, SandboxPool resources       | `manifests/charts/base/files/fast-sandbox-crds.yaml` [scripts/fast-sandbox-env/integration-env.sh:37-43]() |
| Fastlet Pod           | Firecracker microVM host Pod running containerd       | Kubernetes cluster managed via Helm charts [oseps/0007-fast-sandbox-runtime-support.md:40-45]() |
| DART                  | Peer-to-peer image/artifact distribution daemon       | Deployed via fast-sandbox charts [scripts/fast-sandbox-env/README.md:27-33]() |
| `IdlePauseSweeper`    | OSEP-0024 background loop for auto-pausing idle VMs   | `server/opensandbox_server/integrations/idle_pause/sweeper.py` [server/opensandbox_server/services/fast_sandbox/service.py:150-165]() |
| Ingress Waker         | Ingress wake-on-access and request parking coordinator | `components/ingress/pkg/wake/wake.go` [components/ingress/pkg/wake/wake.go:75-189]() |
| OpenSandbox Egress    | Sidecar enforcing dns+nft egress policy                | `components/egress/` [server/opensandbox_server/services/fast_sandbox/create_mapping.py:100-108]() |
| Helm charts           | Deployment manifests for fast-sandbox and OpenSandbox  | `manifests/charts/fast-sandbox/` [scripts/fast-sandbox-env/README.md:1-6]() |

Sources: `server/tests/test_fsb_service.py:48-60()`, `oseps/0007-fast-sandbox-runtime-support.md:40-45()`, `scripts/fast-sandbox-env/README.md:1-33()`, `server/opensandbox_server/services/fast_sandbox/service.py:128-165()`, `components/ingress/pkg/wake/wake.go:75-189()`, `server/opensandbox_server/services/templates/template_service.py:15-21()`, `server/tests/test_templates.py:41-43()`

---

# Page: Kubernetes Controller & CRDs

# Kubernetes Controller & CRDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/go.mod](components/egress/go.mod)
- [components/egress/go.sum](components/egress/go.sum)
- [components/execd/go.mod](components/execd/go.mod)
- [components/execd/go.sum](components/execd/go.sum)
- [components/ingress/go.mod](components/ingress/go.mod)
- [components/ingress/go.sum](components/ingress/go.sum)
- [components/internal/go.mod](components/internal/go.mod)
- [components/internal/go.sum](components/internal/go.sum)
- [components/nodeagent/go.mod](components/nodeagent/go.mod)
- [components/nodeagent/go.sum](components/nodeagent/go.sum)
- [kubernetes/DEVELOPMENT.md](kubernetes/DEVELOPMENT.md)
- [kubernetes/Dockerfile](kubernetes/Dockerfile)
- [kubernetes/Makefile](kubernetes/Makefile)
- [kubernetes/README.md](kubernetes/README.md)
- [kubernetes/cmd/controller/main.go](kubernetes/cmd/controller/main.go)
- [kubernetes/config/manager/manager.yaml](kubernetes/config/manager/manager.yaml)
- [kubernetes/docs/E2E-TROUBLESHOOTING.md](kubernetes/docs/E2E-TROUBLESHOOTING.md)
- [kubernetes/docs/logging.md](kubernetes/docs/logging.md)
- [kubernetes/docs/telemetry.md](kubernetes/docs/telemetry.md)
- [kubernetes/go.mod](kubernetes/go.mod)
- [kubernetes/go.sum](kubernetes/go.sum)
- [kubernetes/internal/controller/metrics.go](kubernetes/internal/controller/metrics.go)
- [kubernetes/internal/controller/metrics_test.go](kubernetes/internal/controller/metrics_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller.go](kubernetes/internal/controller/sandboxsnapshot_controller.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller_test.go](kubernetes/internal/controller/sandboxsnapshot_controller_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go](kubernetes/internal/controller/sandboxsnapshot_lifecycle.go)
- [kubernetes/internal/telemetry/telemetry.go](kubernetes/internal/telemetry/telemetry.go)
- [kubernetes/internal/telemetry/telemetry_test.go](kubernetes/internal/telemetry/telemetry_test.go)
- [kubernetes/test/e2e/e2e_suite_test.go](kubernetes/test/e2e/e2e_suite_test.go)
- [kubernetes/test/e2e/e2e_test.go](kubernetes/test/e2e/e2e_test.go)
- [kubernetes/test/e2e/testdata/registry-deployment.yaml](kubernetes/test/e2e/testdata/registry-deployment.yaml)
- [kubernetes/test/utils/cluster_mode.go](kubernetes/test/utils/cluster_mode.go)
- [kubernetes/test/utils/utils.go](kubernetes/test/utils/utils.go)
- [manifests/charts/controller/README.md](manifests/charts/controller/README.md)
- [manifests/charts/controller/templates/deployment.yaml](manifests/charts/controller/templates/deployment.yaml)
- [manifests/charts/controller/values.yaml](manifests/charts/controller/values.yaml)

</details>



The **OpenSandbox Kubernetes Controller** is a Kubernetes operator that automates sandbox lifecycle management, resource pooling, batch sandbox delivery, and optional task orchestration within Kubernetes clusters [kubernetes/Makefile:1-18](). It simplifies sandbox provisioning and management by defining and reconciling three primary Custom Resource Definitions (CRDs): `BatchSandbox`, `Pool`, and `SandboxSnapshot` [kubernetes/cmd/controller/main.go:140-144]().

This controller supports optimized batch sandbox delivery, advanced pause/resume capabilities via root filesystem snapshotting as OCI images or QEMU VMState checkpoints, and integrated task scheduling within sandboxes. It is deployed as a Kubernetes Deployment and can be configured and managed via Helm charts [kubernetes/Makefile:3-18]().

For detailed technical dives, see the child pages:
- [BatchSandbox Controller](#3.1) — Deep dive into BatchSandbox controller: reconciliation, status management, pause/resume, task scheduling strategies, test suite.
- [Pool Controller & Allocator](#3.2) — How the Pool CRD and pool_controller maintain pre-warmed pods: allocator, allocation store, pool strategies, scheduler, capacity metrics, perf tooling.
- [Task Executor](#3.3) — The task-executor component used in Pool templates: process management, task manager, file store, handler server, orchestration for batch/RL workloads.
- [Helm Charts & Deployment](#3.4) — Deploying controller and server via Helm: charts, values.yaml reference, RBAC, CRD installation, ingress-gateway template, umbrella and node-agent charts.
- [Image Committer & Snapshot CRDs](#3.5) — The image-committer binary and SandboxSnapshot CRD controller: containerd image commit, registry push, QEMU VMState checkpoint helper, vmstate-loader.

Sources: [kubernetes/Makefile:1-18](), [kubernetes/cmd/controller/main.go:140-144]()

---

### Core Architecture & CRDs

The controller manager runs as a Kubernetes Deployment (`controller-manager`) and reconciles the desired state of these custom resources [kubernetes/Makefile:1-18]().

| Custom Resource      | Purpose                                           | Key Responsibilities                                                                                      |
|----------------------|-------------------------------------------------|-----------------------------------------------------------------------------------------------------------|
| **`BatchSandbox`**   | Defines one or more identical sandboxes.         | Manages replica count, automatic expiration (TTL), task orchestration, and pause/resume lifecycle states. |
| **`Pool`**           | Maintains pre-warmed sandbox pods for fast allocation. | Manages pool size buffers (min/max), rapid sandbox allocation, and capacity limits [kubernetes/Makefile:11-14](). |
| **`SandboxSnapshot`**| Internal CRD to represent paused sandbox state as OCI images or QEMU VMState. | Tracks snapshot commit jobs, image URIs per container, and ready/failed conditions for pause/resume support [kubernetes/internal/controller/sandboxsnapshot_controller_test.go:65-111](). |

These CRDs implement a robust orchestration layer that enables high-throughput sandbox creation and lifecycle management while integrating persistence and resource optimization techniques [kubernetes/Makefile:1-18]().

Sources: [kubernetes/Makefile:11-14](), [kubernetes/cmd/controller/main.go:140-144](), [kubernetes/internal/controller/sandboxsnapshot_controller_test.go:65-111]()

---

### System Relationship Diagram

This diagram maps natural sandbox lifecycle concepts to Kubernetes controller components and code entities:

**System Relationship: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["SandboxRequest"]
        Lifecycle["PauseAndResumeLifecycle"]
        Provisioning["FastSandboxProvisioning"]
    end

    subgraph "CodeEntitySpace_Kubernetes_Controller"
        BatchSB["BatchSandboxCRD\nsandboxv1alpha1.BatchSandbox"]
        PoolCRD["PoolCRD\nsandboxv1alpha1.Pool"]
        SnapCRD["SandboxSnapshotCRD\nsandboxv1alpha1.SandboxSnapshot"]
        
        Manager["ControllerManagerMain\nkubernetes/cmd/controller/main.go"]
        CommitJob["SnapshotLifecycle\nkubernetes/internal/controller/sandboxsnapshot_lifecycle.go"]
        
        TaskExec["TaskExecutorImage\nkubernetes/Makefile:13-14"]
    end

    UserRequest --> BatchSB
    BatchSB --> Manager
    Manager -- "Allocates from Pool" --> PoolCRD
    Lifecycle -- "Triggers Snapshot" --> SnapCRD
    SnapCRD -- "Starts" --> CommitJob
    Provisioning -- "Managed by" --> PoolCRD
    Manager -- "Injects tasks to" --> TaskExec
```

Sources: [kubernetes/Makefile:13-14](), [kubernetes/cmd/controller/main.go:1-60](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-66]()

---

### Controller & Snapshot Components

#### BatchSandbox Controller

The `BatchSandbox` controller is the central orchestrator for managing groups of identical sandbox instances. It supports creation via resource pools for low-latency delivery or direct creation in Kubernetes. It handles replica scaling, lifecycle state transitions including pause/resume, and TTL-based cleanup. For details, see [BatchSandbox Controller](#3.1).

Sources: [kubernetes/cmd/controller/main.go:62-67]()

#### Pool Controller & Allocator

The `Pool` controller maintains a configurable number of pre-warmed sandbox pods ready for quick allocation. It balances availability and resource usage by maintaining size buffers and implements capacity limits. For details, see [Pool Controller & Allocator](#3.2).

Sources: [kubernetes/Makefile:11-14]()

#### Task Executor

The `task-executor` component is a dedicated service managed by the controller infrastructure. It orchestrates the primary sandbox process for batch and Reinforcement Learning (RL) workloads, handling process management and file synchronization. For details, see [Task Executor](#3.3).

Sources: [kubernetes/Makefile:13-14]()

#### Image Committer & Snapshot CRDs

The `image-committer` binary and `SandboxSnapshot` controller manage containerd image commits, registry pushes, and advanced QEMU VMState checkpoints/loaders. For details, see [Image Committer & Snapshot CRDs](#3.5).

Sources: [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-66]()

---

### Pause and Resume (Rootfs Snapshot & QEMU VMState)

OpenSandbox supports pausing a sandbox by committing its container root filesystem as an OCI image or capturing QEMU migration streams, releasing runtime resources, and later resuming from that snapshot. This ensures efficient resource usage and faster sandbox lifecycle management.

**Sequence: Sandbox Pause and Resume Workflow**
```mermaid
sequenceDiagram
    participant S as OpensandboxServer
    participant C as ControllerManager
    participant J as SandboxSnapshotReconciler
    participant R as OCIRegistry

    S->>C: "BatchSandboxPatchPause"
    C->>J: "handlePendingCreateCommitJob"
    J->>R: "PushSnapshotOrVMState"
    R-->>J: "JobCompletesSuccessfully"
    J->>C: "TransitionBatchSandboxPaused"
    C->>C: "ReleasePodResources"
```

Sources: [kubernetes/Makefile:15-18](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]()

Key points:
- Persistence is achieved via rootfs snapshots or QEMU VMState images stored in an OCI registry [kubernetes/Makefile:17-18]().
- The `image-committer` binary performs the commit, push, and checkpoint routines for snapshots [kubernetes/Makefile:15-16]().
- Resuming the sandbox involves restarting the pod from the snapshot image with appropriate image pull secrets injected [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]().

For full implementation details and operational workflows, see [Helm Charts & Deployment](#3.4) and [Image Committer & Snapshot CRDs](#3.5).

Sources: [kubernetes/Makefile:15-18](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]()

---

### Deployment & Configuration

The controller is deployed as a Kubernetes Deployment named `opensandbox-controller-manager`. Its configuration and lifecycle are managed via Helm charts located under `manifests/charts/controller`. Key configurable parameters include container images, resource limits, concurrency settings, and snapshot registry secrets [kubernetes/Makefile:8-18]().

#### Key Controller Parameters and Flags

| Parameter / Flag              | Description                                                    | Default / Source                              |
|------------------------------|----------------------------------------------------------------|-----------------------------------------------|
| `controller.image.repository`| The container image repository for the controller             | `sandbox-registry.cn-zhangjiakou.cr.aliyuncs.com/opensandbox/controller` [kubernetes/Makefile:8]() |
| `controller.image.tag`        | Controller image tag                                           | Chart appVersion or overridden tag            |
| `controller.replicaCount`     | Number of controller replicas                                  | 1                                             |
| `controller.kubeClient.qps`  | Kubernetes client rate limiter QPS                             | 100                                           |
| `controller.kubeClient.burst`| Kubernetes client burst limit                                  | 200                                           |
| `controller.leaderElection.enabled`| Enable leader election for HA                                | true                                          |
| `--snapshot-registry`         | OCI registry prefix for snapshot images                       | `docker-registry.default.svc.cluster.local:5000` [kubernetes/Makefile:18]() |
| `--image-committer-image`     | Image used by the commit Job during snapshotting              | `image-committer:dev` [kubernetes/Makefile:15]() |

The Helm chart installation sequence requires first installing the `base` chart for CRDs and RBAC, then the controller chart for deployment. CRDs are managed independently by the base chart to allow flexibility and safer upgrades.

Basic install example:

```bash
helm install base manifests/charts/base
helm install opensandbox-controller manifests/charts/controller \
  --set controller.image.repository=<your-registry>/opensandbox-controller \
  --set controller.image.tag=v0.1.0 \
  --namespace opensandbox-system \
  --create-namespace
```

The controller exposes health and readiness probes on port 8081, metrics (optional), and supports customization of pod security contexts, tolerations, and affinity via Helm values.

Sources: [kubernetes/Makefile:8-18]()

---

### Summary

OpenSandbox's Kubernetes controller ecosystem coordinates high-performance sandbox lifecycle management through three main CRDs — `BatchSandbox`, `Pool`, and `SandboxSnapshot` — with multiple specialized controller components. The system supports batch sandbox delivery, prewarmed pooled sandbox allocation, pause/resume via filesystem and VM snapshots, and integrated task execution inside sandboxes. The entire stack is deployed and managed declaratively with Helm charts and custom resource manifests, enabling scalable and efficient sandbox orchestration in Kubernetes.

For full technical details and code-level understanding, consult the corresponding child pages:
- [BatchSandbox Controller](#3.1)
- [Pool Controller & Allocator](#3.2)
- [Task Executor](#3.3)
- [Helm Charts & Deployment](#3.4)
- [Image Committer & Snapshot CRDs](#3.5)

Sources: [kubernetes/Makefile:1-18]()

---

# End of Page 3: Kubernetes Controller & CRDs

---

# Page: BatchSandbox Controller

# BatchSandbox Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/control-plane/operator.md](docs/architecture/control-plane/operator.md)
- [docs/architecture/control-plane/server.md](docs/architecture/control-plane/server.md)
- [docs/public/images/server-architecture.svg](docs/public/images/server-architecture.svg)
- [docs/public/images/server-lifecycle.svg](docs/public/images/server-lifecycle.svg)
- [kubernetes/apis/sandbox/v1alpha1/batchsandbox_types.go](kubernetes/apis/sandbox/v1alpha1/batchsandbox_types.go)
- [kubernetes/config/crd/bases/sandbox.opensandbox.io_batchsandboxes.yaml](kubernetes/config/crd/bases/sandbox.opensandbox.io_batchsandboxes.yaml)
- [kubernetes/internal/controller/batchsandbox_controller.go](kubernetes/internal/controller/batchsandbox_controller.go)
- [kubernetes/internal/controller/batchsandbox_controller_test.go](kubernetes/internal/controller/batchsandbox_controller_test.go)
- [kubernetes/internal/controller/batchsandbox_expectation_test.go](kubernetes/internal/controller/batchsandbox_expectation_test.go)
- [kubernetes/internal/controller/batchsandbox_pause_resume.go](kubernetes/internal/controller/batchsandbox_pause_resume.go)
- [kubernetes/internal/controller/batchsandbox_pause_resume_test.go](kubernetes/internal/controller/batchsandbox_pause_resume_test.go)
- [kubernetes/internal/controller/batchsandbox_pool_capacity_test.go](kubernetes/internal/controller/batchsandbox_pool_capacity_test.go)
- [kubernetes/internal/controller/batchsandbox_status.go](kubernetes/internal/controller/batchsandbox_status.go)
- [kubernetes/internal/controller/batchsandbox_status_test.go](kubernetes/internal/controller/batchsandbox_status_test.go)
- [kubernetes/internal/controller/strategy/pool_strategy.go](kubernetes/internal/controller/strategy/pool_strategy.go)
- [kubernetes/internal/controller/strategy/pool_strategy_default.go](kubernetes/internal/controller/strategy/pool_strategy_default.go)
- [kubernetes/internal/controller/strategy/pool_strategy_factory.go](kubernetes/internal/controller/strategy/pool_strategy_factory.go)
- [kubernetes/internal/controller/strategy/pool_strategy_test.go](kubernetes/internal/controller/strategy/pool_strategy_test.go)
- [kubernetes/internal/controller/strategy/task_scheduling_strategy.go](kubernetes/internal/controller/strategy/task_scheduling_strategy.go)
- [kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go](kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go)
- [kubernetes/internal/controller/strategy/task_scheduling_strategy_default_test.go](kubernetes/internal/controller/strategy/task_scheduling_strategy_default_test.go)
- [kubernetes/internal/controller/strategy/task_scheduling_strategy_factory.go](kubernetes/internal/controller/strategy/task_scheduling_strategy_factory.go)
- [kubernetes/internal/controller/termination_cleanup_test.go](kubernetes/internal/controller/termination_cleanup_test.go)
- [kubernetes/internal/utils/expectations/resource_version_expectation.go](kubernetes/internal/utils/expectations/resource_version_expectation.go)
- [kubernetes/internal/utils/expectations/resource_version_expectation_test.go](kubernetes/internal/utils/expectations/resource_version_expectation_test.go)
- [kubernetes/test/e2e/pause_resume_test.go](kubernetes/test/e2e/pause_resume_test.go)

</details>



## Purpose and Scope

This page provides a deep technical dive into the **BatchSandbox Controller**, the core Kubernetes controller responsible for managing `BatchSandbox` custom resources (`sandboxv1alpha1.BatchSandbox`) within the OpenSandbox platform. It covers the declarative reconciliation loop, pool allocation and capacity handling, pause/resume lifecycle workflows, task scheduling strategies, status management, pod recovery, and test suites.

Sources: `[kubernetes/internal/controller/batchsandbox_controller.go:75-104]()`, `[kubernetes/internal/controller/batchsandbox_pause_resume.go:100-250]()`, `[kubernetes/internal/controller/batchsandbox_status.go:40-155]()`

---

## Reconciliation Logic & Pool Allocation

The primary reconciliation entrypoint is implemented by `BatchSandboxReconciler.Reconcile` (`[kubernetes/internal/controller/batchsandbox_controller.go:111]()`). This function continuously evaluates the cluster state against the desired specification defined in the `BatchSandbox` custom resource.

### Core Reconciliation Steps

1. **Resource Fetching**: The reconciler fetches the `BatchSandbox` object by namespace and name via `r.Get`, returning cleanly if the object no longer exists (`errors.IsNotFound`) to avoid unnecessary requeues `[kubernetes/internal/controller/batchsandbox_controller.go:119-128]`.
2. **Expiration Handling**: If an expiration time is set on `BatchSandbox.Spec.ExpireTime`, it checks whether the resource has expired. If expired and not already marked for deletion, the reconciler deletes the object via `r.Delete` `[kubernetes/internal/controller/batchsandbox_controller.go:132-141]`.
3. **Strategy Initialization**: The reconciler creates `TaskSchedulingStrategy` and `PoolStrategy` instances using the current `BatchSandbox` spec via `strategy.NewTaskSchedulingStrategy` and `strategy.NewPoolStrategy` `[kubernetes/internal/controller/batchsandbox_controller.go:143-145]`.
4. **Pool Auto-Assignment and Capacity Checks**: If the pool reference needs auto-assignment (`poolAutoAssignRef`), the reconciler attempts to assign a suitable pool by calling `assignPool`. Capacity exhaustion errors are caught via `poolassign.NoEligiblePoolError` and handled by updating the `BatchSandbox` status condition `PoolAllocationPending` using `r.setPoolAllocationPending` `[kubernetes/internal/controller/batchsandbox_controller.go:147-167]`.
5. **Pod Scaling and Syncing**: When ready, the reconciler calculates desired pods and synchronizes them against the requested replica count.
6. **Task Scheduling**: Tasks attached to batch sandboxes are managed using pluggable task schedulers based on `TaskSchedulingStrategy`.
7. **Status Updates**: The reconciler updates the `BatchSandbox.Status` subresource to reflect the current phase, pod statuses, and endpoint IPs.

### Key Data Entities

- `BatchSandboxReconciler`: Controller struct defined in `[kubernetes/internal/controller/batchsandbox_controller.go:78-93]()`.
- `BatchSandbox`: CRD representing a batch of sandbox pods `[kubernetes/apis/sandbox/v1alpha1/batchsandbox_types.go]()`.
- `PoolStrategy`: Strategy interface implementing pool assignment logic `[kubernetes/internal/controller/strategy/pool_strategy.go]()`.
- `TaskSchedulingStrategy`: Strategy interface managing tasks within batch pods `[kubernetes/internal/controller/strategy/task_scheduling_strategy.go]()`.

### Reconciliation and Pool Assignment Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    NL_Loop["Reconciliation Loop"]
    NL_Expiry["Expiration Enforcement"]
    NL_PoolAssign["Pool Auto-Assignment & Capacity Handling"]
    NL_PodScale["Pod Scaling & Status Sync"]
    NL_TaskSchedule["Task Scheduling"]
  end

  subgraph "Code_Entity_Space"
    CE_Reconcile["BatchSandboxReconciler.Reconcile"]
    CE_ExpireTime["BatchSandbox.Spec.ExpireTime check"]
    CE_AssignPool["BatchSandboxReconciler.assignPool"]
    CE_SetPoolPending["BatchSandboxReconciler.setPoolAllocationPending"]
    CE_StrategyPool["strategy.NewPoolStrategy"]
    CE_StrategyTask["strategy.NewTaskSchedulingStrategy"]
    CE_TaskScheduler["taskSchedulers sync.Map"]
    CE_PodSync["Pod creation/updates/deletions"]
    CE_StatusUpdate["Status update logic"]
  end

  NL_Loop --> CE_Reconcile
  CE_Reconcile --> CE_ExpireTime
  CE_Reconcile --> CE_StrategyPool
  CE_Reconcile --> CE_StrategyTask
  CE_StrategyPool --> CE_AssignPool
  CE_AssignPool --> CE_SetPoolPending
  CE_Reconcile --> CE_PodSync
  CE_StrategyTask --> CE_TaskScheduler
  CE_Reconcile --> CE_StatusUpdate
```
Sources: `[kubernetes/internal/controller/batchsandbox_controller.go:109-171]()`, `[kubernetes/internal/controller/strategy/pool_strategy_default.go:15-41]()`

---

## Pause and Resume Implementation

The controller supports declarative pause and resume operations on `BatchSandbox` resources via the boolean `Spec.Pause` field `[kubernetes/internal/controller/batchsandbox_pause_resume.go:187-195]()`.

### Pause Lifecycle

- Triggered when `Spec.Pause` is set to `true` and generation advances beyond `Status.PauseObservedGeneration`.
- The reconciler invokes `dispatchPauseResume` which calls `handlePause` `[kubernetes/internal/controller/batchsandbox_pause_resume_test.go:158-190]()`.
- A `SandboxSnapshot` resource is created internally via `internalPauseSnapshotName` to capture the paused state.
- The batch sandbox phase updates to `Pausing`, waiting for the snapshot to complete.

### Resume Lifecycle

- Triggered when `Spec.Pause` is set to `false`.
- Uses `dispatchPauseResume`, calling `handleResume`.
- Waits for snapshot imagery, patches pod templates with snapshot images, and cleans up the temporary snapshot resource using `deleteInternalPauseSnapshot` `[kubernetes/internal/controller/batchsandbox_pause_resume.go:122-139]()`.

### Pause and Resume Sequence Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    NL_Dispatch["Pause/Resume Dispatcher"]
    NL_PauseStart["Pause Workflow handlePause"]
    NL_SnapshotCreate["SandboxSnapshot Creation"]
    NL_ResumeStart["Resume Workflow handleResume"]
    NL_TemplatePatch["Patch Pod Template Images"]
    NL_SnapshotCleanup["Delete SandboxSnapshot"]
  end

  subgraph "Code_Entity_Space"
    CE_Dispatch["BatchSandboxReconciler.dispatchPauseResume"]
    CE_HandlePause["BatchSandboxReconciler.handlePause"]
    CE_HandleResume["BatchSandboxReconciler.handleResume"]
    CE_DeleteSnapshot["BatchSandboxReconciler.deleteInternalPauseSnapshot"]
    CE_ReadyResume["BatchSandboxReconciler.hasReadyResumePod"]
  end

  NL_Dispatch --> CE_Dispatch
  CE_Dispatch --> CE_HandlePause
  CE_HandlePause --> NL_SnapshotCreate
  CE_Dispatch --> CE_HandleResume
  CE_HandleResume --> NL_TemplatePatch
  CE_HandleResume --> CE_DeleteSnapshot
  CE_Dispatch --> CE_ReadyResume
```
Sources: `[kubernetes/internal/controller/batchsandbox_pause_resume.go:120-260]()`, `[kubernetes/internal/controller/batchsandbox_pause_resume_test.go:158-213]()`

---

## Task Scheduling Strategies & Task Spec Generation

The controller supports pluggable task scheduling strategies for managing task execution on sandbox pods.

### Default TaskSchedulingStrategy Implementation

- The strategy checks if task scheduling is needed based on `BatchSandbox.Spec.TaskTemplate` `[kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go:28-35]()`.
- `GenerateTaskSpecs()` produces task specifications per pod using index-based patches.
- Strategic merge patching (`strategicpatch.StrategicMergePatch`) combines base task templates with per-shard patch data.

### Important Methods

- `NeedTaskScheduling() bool`: Returns whether task scheduling is enabled `[kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go:28-31]()`.
- `GenerateTaskSpecs() ([]TaskSpec, error)`: Generates task specs for all replicas `[kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go:33-45]()`.
- `defaultTaskScheduler`: Manages active task nodes, status collection, and FSM synchronization (`stateReleasing`, `stateReleased`) `[kubernetes/internal/scheduler/default_scheduler.go:144-183]()`.

Sources: `[kubernetes/internal/controller/strategy/task_scheduling_strategy_default.go:28-129]()`, `[kubernetes/internal/scheduler/default_scheduler.go:144-183]()`

---

## Status Management & Conditions

Status aggregation and condition updates coordinate the overall lifecycle state of a `BatchSandbox`.

### Condition Management

- Conditions like `BatchSandboxConditionReady`, `BatchSandboxConditionProgressing`, and `BatchSandboxConditionPaused` reflect high-level state `[kubernetes/internal/controller/batchsandbox_status.go:47-85]()`.
- `setConditionInStatus()` ensures conditions update only upon state transitions, tracking `LastTransitionTime`.
- Phases (`Pending`, `Succeed`, `Pausing`, `Paused`, `Resuming`, `Failed`) drive corresponding condition mappings `[kubernetes/internal/controller/batchsandbox_status.go:87-114]()`.

### Pod Failure Detection

- Functions `getPodFailureReasonAndMessage()` and `getTerminalPodFailureReasonAndMessage()` summarize pod-level failures, including container crashes and image pull issues `[kubernetes/internal/controller/batchsandbox_status.go:116-153]()`.

Sources: `[kubernetes/internal/controller/batchsandbox_status.go:40-155]()`

---

## Pod Provision Failure Recovery

The controller implements specialized recovery logic for stuck pod provisioning conditions (e.g., image pull backoffs, admission failures).

### Recovery Features

- Tracks pods stuck in failure conditions longer than a configurable threshold.
- Applies bounded retry attempts per pod template.
- Automatically deletes stuck pods to trigger rescheduling.

Sources: `[kubernetes/internal/controller/pod_recovery.go:150-200]()`

---

## Test Suite & Verification

The BatchSandbox controller is covered by extensive unit, integration, and E2E test suites.

### Key Test Files and Focus

- **`batchsandbox_controller_test.go`**: Validates basic pod creation, replica scaling, and endpoint ordering `[kubernetes/internal/controller/batchsandbox_controller_test.go:66-191]()`.
- **`batchsandbox_pause_resume_test.go`**: Tests pause/resume flows and scheduler behaviors under paused conditions `[kubernetes/internal/controller/batchsandbox_pause_resume_test.go:158-214]()`.
- **`batchsandbox_pool_capacity_test.go`**: Verifies pool allocation pending status publishing and capacity limits `[kubernetes/internal/controller/batchsandbox_pool_capacity_test.go:39-101]()`.
- **`termination_cleanup_test.go`**: Tests deletion finalizers, task cleanup sequencing, and owned pod removal order `[kubernetes/internal/controller/termination_cleanup_test.go:45-174]()`.
- **E2E Tests (`test/e2e/pause_resume_test.go`)**: Validates end-to-end pause/resume lifecycles in a real Kubernetes cluster against container registries `[kubernetes/test/e2e/pause_resume_test.go:40-189]()`.

Sources: `[kubernetes/internal/controller/batchsandbox_controller_test.go:60-191]()`, `[kubernetes/internal/controller/batchsandbox_pause_resume_test.go:158-250]()`, `[kubernetes/internal/controller/batchsandbox_pool_capacity_test.go:39-101]()`, `[kubernetes/internal/controller/termination_cleanup_test.go:45-174]()`, `[kubernetes/test/e2e/pause_resume_test.go:40-189]()`

---

# Page: Pool Controller & Allocator

# Pool Controller & Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubernetes/apis/sandbox/v1alpha1/pool_types.go](kubernetes/apis/sandbox/v1alpha1/pool_types.go)
- [kubernetes/apis/sandbox/v1alpha1/zz_generated.deepcopy.go](kubernetes/apis/sandbox/v1alpha1/zz_generated.deepcopy.go)
- [kubernetes/config/crd/bases/sandbox.opensandbox.io_pools.yaml](kubernetes/config/crd/bases/sandbox.opensandbox.io_pools.yaml)
- [kubernetes/internal/controller/allocation_store_test.go](kubernetes/internal/controller/allocation_store_test.go)
- [kubernetes/internal/controller/allocator.go](kubernetes/internal/controller/allocator.go)
- [kubernetes/internal/controller/allocator_test.go](kubernetes/internal/controller/allocator_test.go)
- [kubernetes/internal/controller/apis.go](kubernetes/internal/controller/apis.go)
- [kubernetes/internal/controller/pool_controller.go](kubernetes/internal/controller/pool_controller.go)
- [kubernetes/internal/controller/pool_controller_test.go](kubernetes/internal/controller/pool_controller_test.go)
- [kubernetes/internal/controller/pool_eviction_test.go](kubernetes/internal/controller/pool_eviction_test.go)
- [kubernetes/internal/controller/pool_predicate_test.go](kubernetes/internal/controller/pool_predicate_test.go)
- [kubernetes/internal/controller/pool_scaling_stability_test.go](kubernetes/internal/controller/pool_scaling_stability_test.go)
- [kubernetes/internal/controller/pool_update.go](kubernetes/internal/controller/pool_update.go)
- [kubernetes/internal/controller/pool_update_test.go](kubernetes/internal/controller/pool_update_test.go)
- [kubernetes/internal/controller/suite_test.go](kubernetes/internal/controller/suite_test.go)

</details>



The **Pool Controller** and **Allocator** form a core subsystem in OpenSandbox's Kubernetes backend (`sandbox-k8s`). Their primary responsibility is managing pre-warmed sandbox pods within the `Pool` Custom Resource Definition (CRD), maintaining sufficient ready capacity to enable rapid provisioning of sandbox workloads via `BatchSandbox` CRDs. This mechanism ensures low-latency startup by recycling pods and efficiently binding them to sandboxes.

## Purpose and Scope

This page provides full technical documentation on the internal architecture of the Pool Controller and Allocator. It covers their interaction with Kubernetes resources, key data structures, allocation algorithms, pool scaling strategies, stability heuristics, capacity metrics instrumentation, eviction mechanisms, and performance testing tools.

The scope encompasses:
- Implementation of `PoolReconciler` and its reconcile loop managing pool pods and scaling `[kubernetes/internal/controller/pool_controller.go:103-187]()`.
- The `Allocator` interface and `inMemoryAllocationStore` that persist pod-to-sandbox allocations `[kubernetes/internal/controller/allocator.go:37-128]()`.
- Pool resource configuration (`PoolSpec`, `CapacitySpec`, `RecycleStrategy`) `[kubernetes/apis/sandbox/v1alpha1/pool_types.go:26-107]()`.
- Stability and scaling heuristics (`desiredBufferCount`, `pickPodsToDelete`, `scalePool`) `[kubernetes/internal/controller/pool_scaling_stability_test.go:90-192]()`.
- Pod eviction handling via `handleEviction` `[kubernetes/internal/controller/pool_eviction_test.go:108-195]()`.
- Performance benchmarking utilities (`pool-perf.py`) `[kubernetes/hack/pool-perf.py]()`.

Sources:
- `[kubernetes/internal/controller/pool_controller.go:103-187]()`
- `[kubernetes/internal/controller/allocator.go:37-128]()`
- `[kubernetes/apis/sandbox/v1alpha1/pool_types.go:26-107]()`
- `[kubernetes/internal/controller/pool_scaling_stability_test.go:90-192]()`
- `[kubernetes/internal/controller/pool_eviction_test.go:108-195]()`

---

## Architecture & Data Flow

The Pool Controller subsystem operates on the `Pool` CRD (`sandboxv1alpha1.Pool`), orchestrating pod lifecycles and allocation mappings to balance resource readiness with utilization efficiency.

### System Overview: Pool Controller Architecture

```mermaid
graph TD
    PoolCRD["PoolCRD\nsandboxv1alpha1.Pool"]
    BSBCRD["BatchSandboxCRD\nsandboxv1alpha1.BatchSandbox"]
    Pod["Pod\ncorev1.Pod"]
    PR["PoolReconciler\npool_controller.go"]
    ALLOC["Allocator\nallocator.go"]
    ALLOC_STORE["inMemoryAllocationStore\nallocator.go"]

    PoolCRD -->|"Reconciled by"| PR
    PR -->|"Manages pod lifecycle & scaling"| Pod
    PR -->|"Coordinates allocation via"| ALLOC
    ALLOC -->|"Persists pod-to-sandbox bindings in"| ALLOC_STORE
    ALLOC_STORE -->|"State sync from annotations on"| BSBCRD
    BSBCRD -->|"References and uses"| Pod
```

Sources:
- `[kubernetes/internal/controller/pool_controller.go:103-109]()`
- `[kubernetes/internal/controller/allocator.go:37-65]()`
- `[kubernetes/internal/controller/allocator.go:68-127]()`

---

## Pool Controller (`PoolReconciler`)

The `PoolReconciler` is the primary controller responsible for reconciling `Pool` objects and their associated pods `[kubernetes/internal/controller/pool_controller.go:103-187]()`. It continuously evaluates each pool to:
- Ensure total pod counts adhere to scale specifications.
- Maintain a buffer of ready pods within configured boundaries.
- Manage pod recycling and eviction strategies.
- Coordinate pod allocation via the `Allocator`.

### Key Control Structures & Configuration
- Uses global scale expectations (`poolScaleExpectations`) to track ongoing scaling actions and prevent race conditions `[kubernetes/internal/controller/pool_controller.go:82-83]()`.
- Supports configurable concurrency limits via environment variables:
  - `SYNC_SANDBOX_ALLOC_CONCURRENCY` (default `256`)
  - `RECYCLE_POD_CONCURRENCY` (default `64`) `[kubernetes/internal/controller/pool_controller.go:74-100]()`.
- Struct definition of `PoolReconciler`:
  ```go
  type PoolReconciler struct {
      client.Client
      APIReader  client.Reader
      Scheme     *runtime.Scheme
      Recorder   record.EventRecorder
      Allocator  Allocator
      RestConfig *rest.Config
  }
  ```
  `[kubernetes/internal/controller/pool_controller.go:103-111]()`

Sources:
- `[kubernetes/internal/controller/pool_controller.go:74-187]()`
- `[kubernetes/internal/controller/pool_controller_test.go:42-118]()`

---

## Allocator & Allocation Store

### Allocator Interface

The `Allocator` abstraction assigns pool pods to `BatchSandbox` instances, fulfilling sandbox replica requirements and releasing pods during scale-down or deletion events `[kubernetes/internal/controller/allocator.go:37-47]()`.

Key allocator operations:
- `GetAllocation`: Retrieves current pod-to-sandbox mappings for a pool `[kubernetes/internal/controller/allocator.go:38]()`.
- `SetAllocation`: Overwrites the allocation state for a pool atomically `[kubernetes/internal/controller/allocator.go:39]()`.
- `ClearAllocation`: Removes all allocation records for a pool `[kubernetes/internal/controller/allocator.go:40]()`.
- `ReleaseAllocation`: Returns specific pods from an allocation back to the pool `[kubernetes/internal/controller/allocator.go:41]()`.
- `UpdateAllocation`: Updates pod allocations for a specific sandbox `[kubernetes/internal/controller/allocator.go:42-45]()`.
- `Recover`: Rebuilds allocation state from active `BatchSandbox` annotations during startup `[kubernetes/internal/controller/allocator.go:46]()`.

Sources:
- `[kubernetes/internal/controller/allocator.go:37-47]()`

---

### Allocation Store: `inMemoryAllocationStore`

The concrete `inMemoryAllocationStore` implementation stores allocation mappings in memory, protected by read-write locks for thread safety `[kubernetes/internal/controller/allocator.go:56-202]()`.
- Uses a map of `poolEntry` objects keyed by `<namespace>/<poolName>` `[kubernetes/internal/controller/allocator.go:57-58]()`.
- Each `poolEntry` manages a map of `podName` -> `sandboxName` protected by an `sync.RWMutex` `[kubernetes/internal/controller/allocator.go:49-53]()`.
- Parses status and release annotations (`annoAllocStatusKey`, `annoAllocReleasedKey`) from `BatchSandbox` resources `[kubernetes/internal/controller/allocator.go:56-65]()`, `[kubernetes/internal/controller/apis.go:26-28]()`.
- The `Recover` method scans all existing `BatchSandbox` objects and filters completed recycle operations `[kubernetes/internal/controller/allocator.go:69-127]()`.

### Allocation Store Architecture

```mermaid
classDiagram
    class allocationStore {
        <<interface>>
        +GetAllocation(ctx, pool) *poolAllocation
        +SetAllocation(ctx, pool, allocation)
        +ClearAllocation(ctx, ns, poolName)
        +ReleaseAllocation(ctx, ns, poolName, pods)
        +UpdateAllocation(ctx, ns, poolName, sandboxName, pods)
        +ReleaseSandboxAllocation(ctx, ns, poolName, sandboxName)
        +Recover(ctx, client)
    }

    class inMemoryAllocationStore {
        -poolsMu sync.RWMutex
        -pools map[string]*poolEntry
        -syncer *annoAllocationSyncer
        +GetAllocation(...)
        +SetAllocation(...)
        +ClearAllocation(...)
        +ReleaseAllocation(...)
        +UpdateAllocation(...)
        +ReleaseSandboxAllocation(...)
        +Recover(...)
    }

    class poolEntry {
        -mu sync.RWMutex
        -data map[string]string
    }

    allocationStore <|.. inMemoryAllocationStore
    inMemoryAllocationStore --> poolEntry : "manages"
    inMemoryAllocationStore --> annoAllocationSyncer : "uses"
```

Sources:
- `[kubernetes/internal/controller/allocator.go:37-202]()`
- `[kubernetes/internal/controller/apis.go:26-56]()`
- `[kubernetes/internal/controller/allocation_store_test.go:31-199]()`

---

## Pool Strategies, Scaling & Stability

### CapacitySpec & Scaling Parameters
The `CapacitySpec` field in the `Pool` CRD establishes capacity limits and buffer thresholds `[kubernetes/apis/sandbox/v1alpha1/pool_types.go:71-88]`:
- `PoolMin` and `PoolMax`: Enforce absolute lower and upper limits on total pods in the pool.
- `BufferMin` and `BufferMax`: Define target minimum and maximum bounds for pre-warmed ready pods.
- `RecycleStrategy`: Controls pod handling upon return (`Delete`, `Restart`, or `Noop`) `[kubernetes/apis/sandbox/v1alpha1/pool_types.go:26-46]()`.

### Stability & Scaling Heuristics
The controller utilizes deterministic stability algorithms to prevent oscillation during scaling:
- `desiredBufferCount`: Calculates target buffer sizes using band edges (`[kubernetes/internal/controller/pool_scaling_stability_test.go:103-125]()`).
- `pickPodsToDelete`: Implements least-useful-first pruning heuristics, targeting pending or older idle pods first (`[kubernetes/internal/controller/pool_scaling_stability_test.go:127-154]()`).
- `countReadyIdlePods`: Computes available ready capacity (`[kubernetes/internal/controller/pool_scaling_stability_test.go:90-101]()`).

Sources:
- `[kubernetes/apis/sandbox/v1alpha1/pool_types.go:26-107]()`
- `[kubernetes/internal/controller/pool_scaling_stability_test.go:90-192]()`

---

## Eviction and Pod Lifecycle Management

The `handleEviction` function processes pods marked with eviction labels (`eviction.LabelEvict`) `[kubernetes/internal/controller/pool_eviction_test.go:108-195]()`. Unallocated pods with eviction labels are safely evicted and removed from pool capacity calculations, while allocated pods flagged for eviction are preserved until their sandboxes release them `[kubernetes/internal/controller/pool_eviction_test.go:130-168]()`.

Sources:
- `[kubernetes/internal/controller/pool_eviction_test.go:108-195]()`

---

## Performance Tooling

OpenSandbox provides performance benchmarking scripts (`pool-perf.py`) to stress-test pool allocation throughput and latency under heavy concurrency:
- Initializes target `Pool` resources and polls until ready capacity is achieved.
- Spawns concurrent `BatchSandbox` requests against the pool.
- Aggregates timing statistics, computing P95, mean, and maximum provisioning latencies.

Sources:
- `[kubernetes/hack/pool-perf.py]()`

---

## Code Entity Mapping

### Controller & Allocator Entity Relationships

```mermaid
graph LR
    PoolReconciler["PoolReconciler\npool_controller.go"]
    poolScaleExpectations["poolScaleExpectations\npool_controller.go"]
    defaultAllocator["defaultAllocator\nallocator.go"]
    allocationStore["allocationStore\nallocator.go"]
    inMemoryAllocationStore["inMemoryAllocationStore\nallocator.go"]
    poolEntry["poolEntry\nallocator.go"]

    PoolReconciler -->|"uses Allocator"| defaultAllocator
    defaultAllocator -->|"persists allocation state in"| allocationStore
    inMemoryAllocationStore -->|"implements"| allocationStore
    inMemoryAllocationStore -->|"contains"| poolEntry
    PoolReconciler -->|"updates scaling expectations"| poolScaleExpectations
```

Sources:
- `[kubernetes/internal/controller/pool_controller.go:82-83]()`
- `[kubernetes/internal/controller/pool_controller.go:103-111]()`
- `[kubernetes/internal/controller/allocator.go:37-65]()`
- `[kubernetes/internal/controller/allocator.go:129-136]()`
- `[kubernetes/internal/controller/pool_controller_test.go:42-190]()`

---

# Summary

The Pool Controller & Allocator subsystem maintains pre-warmed sandbox pods in Kubernetes for instant deployment. Through in-memory allocation mapping (`inMemoryAllocationStore`), stability-driven scaling algorithms (`PoolReconciler`), and robust eviction handlers, it guarantees dependable pool operations and minimal sandbox startup latency.

---

# Page: Task Executor

# Task Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubernetes/.golangci.yml](kubernetes/.golangci.yml)
- [kubernetes/cmd/task-executor/main.go](kubernetes/cmd/task-executor/main.go)
- [kubernetes/internal/task-executor/config/config.go](kubernetes/internal/task-executor/config/config.go)
- [kubernetes/internal/task-executor/manager/task_manager.go](kubernetes/internal/task-executor/manager/task_manager.go)
- [kubernetes/internal/task-executor/manager/task_manager_test.go](kubernetes/internal/task-executor/manager/task_manager_test.go)
- [kubernetes/internal/task-executor/runtime/composite.go](kubernetes/internal/task-executor/runtime/composite.go)
- [kubernetes/internal/task-executor/runtime/process.go](kubernetes/internal/task-executor/runtime/process.go)
- [kubernetes/internal/task-executor/runtime/process_test.go](kubernetes/internal/task-executor/runtime/process_test.go)
- [kubernetes/internal/task-executor/server/handler.go](kubernetes/internal/task-executor/server/handler.go)
- [kubernetes/internal/task-executor/server/handler_test.go](kubernetes/internal/task-executor/server/handler_test.go)
- [kubernetes/internal/task-executor/storage/file_store.go](kubernetes/internal/task-executor/storage/file_store.go)
- [kubernetes/internal/task-executor/storage/file_store_test.go](kubernetes/internal/task-executor/storage/file_store_test.go)
- [kubernetes/internal/task-executor/types/task.go](kubernetes/internal/task-executor/types/task.go)
- [kubernetes/pkg/task-executor/client.go](kubernetes/pkg/task-executor/client.go)
- [kubernetes/pkg/task-executor/types.go](kubernetes/pkg/task-executor/types.go)
- [kubernetes/test/e2e_task/task_e2e_test.go](kubernetes/test/e2e_task/task_e2e_test.go)

</details>



## Purpose and Scope

Within sandbox pods controlled by the `BatchSandbox` and `Pool` Kubernetes controllers, the `task-executor` component (`kubernetes/internal/task-executor/`) manages user-defined tasks. Each task represents a process or container executed inside the pod, serving as a unit of work for batch or reinforcement learning (RL) workloads. The `task-executor` component is designed to:

- Provide an HTTP REST API for task lifecycle operations including creation, inspection, synchronization, and deletion via `server.Handler` [kubernetes/internal/task-executor/server/handler.go]().
- Launch processes either locally within the `task-executor` container (host mode) or inside the main sandbox container's Linux namespaces via `nsenter` (sidecar mode) using `processExecutor` [kubernetes/internal/task-executor/runtime/process.go:50-144](), supported by a `compositeExecutor` delegation layer [kubernetes/internal/task-executor/runtime/composite.go:49-91]().
- Persist tasks and their states via `fileStore`, guaranteeing thread safety, consistency, and durability using atomic file renames and per-task directory locks (`sync.RWMutex`) [kubernetes/internal/task-executor/storage/file_store.go:31-61](), [kubernetes/internal/task-executor/storage/file_store.go:213-238]().
- Manage task execution concurrency limits (`maxConcurrentTasks`), reconciliation loops, and process lifecycle hooks (`PreStart`, `PostStop`) via `taskManager` [kubernetes/internal/task-executor/manager/task_manager.go:33-165]().

Sources:
[kubernetes/internal/task-executor/server/handler.go](),
[kubernetes/internal/task-executor/runtime/process.go:50-144](),
[kubernetes/internal/task-executor/runtime/composite.go:49-91](),
[kubernetes/internal/task-executor/storage/file_store.go:31-61](),
[kubernetes/internal/task-executor/storage/file_store.go:213-238](),
[kubernetes/internal/task-executor/manager/task_manager.go:33-165]()

---

## Architecture Overview

The `task-executor` codebase is organized into subsystems responsible for network routing, business logic orchestration, process isolation, and persistence. Below is the code-space architecture mapping system names to their concrete Go implementations, bridging natural language concepts to exact code entities.

Title: Task Executor Code-Space Architecture
```mermaid
graph TD
    subgraph ServerLayer["Server Layer (kubernetes/internal/task-executor/server)"]
        HTTPHandler["server.Handler"] -->|"Invokes"| TaskMgr["manager.taskManager"]
    end

    subgraph ManagementLayer["Management Layer (kubernetes/internal/task-executor/manager)"]
        TaskMgr -->|"Persists"| FileStore["store.fileStore"]
        TaskMgr -->|"Executes"| CompositeExec["runtime.compositeExecutor"]
    end

    subgraph ExecutionLayer["Execution Layer (kubernetes/internal/task-executor/runtime)"]
        CompositeExec -->|"Delegates to Process"| ProcExec["runtime.processExecutor"]
        ProcExec -->|"Host/Local Mode"| LocalCmd["/bin/sh Process"]
        ProcExec -->|"Sidecar Mode"| NsenterCmd["nsenter Target Container"]
    end

    subgraph StorageLayer["Storage Layer (kubernetes/internal/task-executor/storage)"]
        FileStore -->|"Atomic JSON Writes"| Disk["DataDir/taskName/task.json"]
    end
```

Sources:
[kubernetes/cmd/task-executor/main.go:35-104](),
[kubernetes/internal/task-executor/server/handler.go](),
[kubernetes/internal/task-executor/manager/task_manager.go:39-74](),
[kubernetes/internal/task-executor/runtime/composite.go:27-91](),
[kubernetes/internal/task-executor/runtime/process.go:50-144](),
[kubernetes/internal/task-executor/storage/file_store.go:31-56]()

---

## Core Entities and Implementation

### Task Manager (`taskManager`)

The `taskManager` coordinates task execution, concurrency, and persistence:
- **Concurrency Control**: Enforces an active task ceiling (`maxConcurrentTasks = 1`) to prevent resource exhaustion [kubernetes/internal/task-executor/manager/task_manager.go:33-35](), [kubernetes/internal/task-executor/manager/task_manager.go:114-116]().
- **Lifecycle Integration**: Invokes `runtime.Executor.Start()` and persists structured `types.StartError` reasons if process startup fails [kubernetes/internal/task-executor/manager/task_manager.go:122-145]().
- **Sync & Reconciliation**: The `Sync()` method aligns the active in-memory task map with desired state definitions, creating missing tasks and deleting obsolete ones [kubernetes/internal/task-executor/manager/task_manager.go:168-207]().

Title: TaskManager Class Structure
```mermaid
classDiagram
  class taskManager {
    - mu sync.RWMutex
    - tasks map[string]*types.Task
    - store store.TaskStore
    - executor runtime.Executor
    - config config.Config
    - stopping map[string]bool
    + Create(ctx, task) (*types.Task, error)
    + Sync(ctx, desired) ([]*types.Task, error)
    + Get(ctx, name) (*types.Task, error)
    + List(ctx) ([]*types.Task, error)
    + Delete(ctx, name) error
  }
```

Sources:
[kubernetes/internal/task-executor/manager/task_manager.go:33-74](),
[kubernetes/internal/task-executor/manager/task_manager.go:99-234]()

### Process Executor (`processExecutor`) & Composite Executor (`compositeExecutor`)

The execution runtime dispatches tasks via `compositeExecutor` [kubernetes/internal/task-executor/runtime/composite.go:49-67]() to `processExecutor` [kubernetes/internal/task-executor/runtime/process.go:50-144]() or container executors:
- **Execution Modes**: Checks `Process.ExecMode` or `Config.EnableSidecarMode` to decide whether to run commands locally or via `nsenter` [kubernetes/internal/task-executor/runtime/process.go:59-69]().
- **Hooks**: Supports `PreStart` and `PostStop` execution hooks defined in `ProcessLifecycle` [kubernetes/pkg/task-executor/types.go:58-76](), [kubernetes/internal/task-executor/runtime/process.go:76-86]().
- **Shim Script & Logging**: Wraps command execution in a shell shim, recording exit codes and capturing standard output and error streams into `stdout.log` and `stderr.log` [kubernetes/internal/task-executor/runtime/process.go:37-46](), [kubernetes/internal/task-executor/runtime/process.go:106-107](), [kubernetes/internal/task-executor/runtime/process.go:158-174]().

Sources:
[kubernetes/internal/task-executor/runtime/composite.go:49-91](),
[kubernetes/internal/task-executor/runtime/process.go:37-144](),
[kubernetes/pkg/task-executor/types.go:35-76]()

### File Store (`fileStore`)

The `fileStore` implements persistent storage for tasks on the local filesystem:
- **Directory Layout**: Each task resides in its own directory under `DataDir` containing `task.json`, `pid`, `exit`, `stdout.log`, and `stderr.log` [kubernetes/internal/task-executor/storage/file_store.go:31-56](), [kubernetes/internal/task-executor/storage/file_store.go:209-211]().
- **Atomic Serialization**: Writes task metadata to a `.tmp` file before issuing an atomic `rename(2)` system call to guarantee readers never observe partial writes [kubernetes/internal/task-executor/storage/file_store.go:213-238]().
- **Per-Task Locking**: Uses `sync.Map` to isolate read/write locks per task name (`sync.RWMutex`), preventing race conditions across concurrent API requests [kubernetes/internal/task-executor/storage/file_store.go:31-34](), [kubernetes/internal/task-executor/storage/file_store.go:58-61]().

Sources:
[kubernetes/internal/task-executor/storage/file_store.go:31-61](),
[kubernetes/internal/task-executor/storage/file_store.go:213-238]()

---

## Process Execution Model & Sidecar Mode

When operating in sidecar mode (`EnableSidecarMode = true` or `ExecMode == Remote`), `processExecutor` interacts with the main container namespaces:
1. **Target PID Resolution**: Discovers the target main container PID by inspecting environment variables via `findPidByEnvVar` [kubernetes/internal/task-executor/runtime/process.go:111-115]().
2. **Environment Inheritance**: Reads environment variables from the target process to pass along to the spawned command [kubernetes/internal/task-executor/runtime/process.go:117-120]().
3. **Namespace Joining**: Executes `nsenter` with flags targeting mount, uts, ipc, net, and pid namespaces (`--mount --uts --ipc --net --pid`) [kubernetes/internal/task-executor/runtime/process.go:122-127]().

Title: Process Execution Flow
```mermaid
sequenceDiagram
    participant TM as "manager.taskManager"
    participant CE as "runtime.compositeExecutor"
    participant EX as "runtime.processExecutor"
    participant FS as "storage.fileStore"
    participant OS as "OS / nsenter Process"

    TM->>CE: "Start(ctx, task)"
    CE->>EX: "Delegate Start(ctx, task)"
    EX->>EX: "Execute preStart hook (if any)"
    alt Sidecar Mode
        EX->>OS: "Resolve target PID & run via nsenter"
    else Host Mode
        EX->>OS: "Run local shell command"
    end
    OS->>FS: "Write stdout.log, stderr.log, pid, exit"
    EX->>TM: "Return execution success"
    TM->>FS: "Update(ctx, task with status)"
```

Sources:
[kubernetes/internal/task-executor/runtime/composite.go:69-75](),
[kubernetes/internal/task-executor/runtime/process.go:71-144](),
[kubernetes/internal/task-executor/manager/task_manager.go:99-165]()

---

## Task Lifecycle States

Tasks track their execution lifecycle through distinct internal states defined in `types.TaskState` [kubernetes/internal/task-executor/types/task.go:25-36]():

| State | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| `Pending` | Task created and queued, awaiting execution [kubernetes/internal/task-executor/types/task.go:29]() | `types.TaskStatePending` |
| `Running` | Task process is currently active [kubernetes/internal/task-executor/types/task.go:30]() | `types.TaskStateRunning` |
| `Succeeded` | Task process exited with exit code `0` [kubernetes/internal/task-executor/types/task.go:31]() | `types.TaskStateSucceeded` |
| `Failed` | Task process terminated with non-zero exit code or failed to start [kubernetes/internal/task-executor/types/task.go:32]() | `types.TaskStateFailed` |
| `Timeout` | Task exceeded execution time limit and was terminated [kubernetes/internal/task-executor/types/task.go:35]() | `types.TaskStateTimeout` |

Sources:
[kubernetes/internal/task-executor/types/task.go:25-36]()

---

## Configuration and Startup

The `task-executor` initializes configuration from environment variables and command-line flags via `config.Config` [kubernetes/internal/task-executor/config/config.go:27-88]():

| Parameter | Environment Variable | Default | Description |
| :--- | :--- | :--- | :--- |
| `DataDir` | `DATA_DIR` | `/var/lib/sandbox/tasks` | Root storage directory for tasks and logs [kubernetes/internal/task-executor/config/config.go:28](), [kubernetes/internal/task-executor/config/config.go:44]() |
| `ListenAddr` | `LISTEN_ADDR` | `0.0.0.0:5758` | HTTP server listening address [kubernetes/internal/task-executor/config/config.go:29](), [kubernetes/internal/task-executor/config/config.go:45]() |
| `EnableSidecarMode` | `ENABLE_SIDECAR_MODE` | `false` | Enable `nsenter` sidecar runner mode [kubernetes/internal/task-executor/config/config.go:34](), [kubernetes/internal/task-executor/config/config.go:50]() |
| `MainContainerName` | `MAIN_CONTAINER_NAME` | `main` | Target container name for namespace inspection [kubernetes/internal/task-executor/config/config.go:35](), [kubernetes/internal/task-executor/config/config.go:51]() |

Sources:
[kubernetes/internal/task-executor/config/config.go:27-88](),
[kubernetes/cmd/task-executor/main.go:35-43]()

---

## REST API Endpoints

The `server.Handler` exposes REST endpoints mapped to underlying task manager operations [kubernetes/internal/task-executor/server/handler.go]() (as initialized in main [kubernetes/cmd/task-executor/main.go:67-68]()):

| Endpoint | HTTP Method | Handler Function | Description |
| :--- | :--- | :--- | :--- |
| `/setTasks` | `POST` | `server.Handler.syncTasks` | Synchronize desired tasks (batch create/update/delete) [kubernetes/internal/task-executor/server/handler.go]() |
| `/getTasks` | `GET` | `server.Handler.listTasks` | Retrieve all managed tasks and statuses [kubernetes/internal/task-executor/server/handler.go]() |
| `/tasks/{id}` | `GET` | `server.Handler.getTask` | Get specific task details by ID [kubernetes/internal/task-executor/server/handler.go]() |
| `/tasks/{id}` | `DELETE` | `server.Handler.deleteTask` | Terminate and delete a task [kubernetes/internal/task-executor/server/handler.go]() |
| `/health` | `GET` | `server.Handler.health` | Health check endpoint [kubernetes/internal/task-executor/server/handler.go]() |

Sources:
[kubernetes/cmd/task-executor/main.go:67-68](),
[kubernetes/internal/task-executor/server/handler.go]()

---

# Page: Helm Charts & Deployment

# Helm Charts & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubernetes/DEVELOPMENT.md](kubernetes/DEVELOPMENT.md)
- [kubernetes/cmd/controller/main.go](kubernetes/cmd/controller/main.go)
- [kubernetes/docs/telemetry.md](kubernetes/docs/telemetry.md)
- [kubernetes/internal/controller/metrics.go](kubernetes/internal/controller/metrics.go)
- [kubernetes/internal/controller/metrics_test.go](kubernetes/internal/controller/metrics_test.go)
- [kubernetes/internal/telemetry/telemetry.go](kubernetes/internal/telemetry/telemetry.go)
- [kubernetes/internal/telemetry/telemetry_test.go](kubernetes/internal/telemetry/telemetry_test.go)
- [manifests/charts/base/Chart.yaml](manifests/charts/base/Chart.yaml)
- [manifests/charts/base/README.md](manifests/charts/base/README.md)
- [manifests/charts/base/files/fast-sandbox-crds.yaml](manifests/charts/base/files/fast-sandbox-crds.yaml)
- [manifests/charts/controller/Chart.yaml](manifests/charts/controller/Chart.yaml)
- [manifests/charts/controller/README.md](manifests/charts/controller/README.md)
- [manifests/charts/controller/templates/deployment.yaml](manifests/charts/controller/templates/deployment.yaml)
- [manifests/charts/controller/values.yaml](manifests/charts/controller/values.yaml)
- [manifests/charts/fast-sandbox/Chart.yaml](manifests/charts/fast-sandbox/Chart.yaml)
- [manifests/charts/fast-sandbox/README.md](manifests/charts/fast-sandbox/README.md)
- [manifests/charts/fast-sandbox/README.md.gotmpl](manifests/charts/fast-sandbox/README.md.gotmpl)
- [manifests/charts/fast-sandbox/templates/NOTES.txt](manifests/charts/fast-sandbox/templates/NOTES.txt)
- [manifests/charts/fast-sandbox/templates/_helpers.tpl](manifests/charts/fast-sandbox/templates/_helpers.tpl)
- [manifests/charts/fast-sandbox/templates/config.yaml](manifests/charts/fast-sandbox/templates/config.yaml)
- [manifests/charts/fast-sandbox/templates/controller-deployment.yaml](manifests/charts/fast-sandbox/templates/controller-deployment.yaml)
- [manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml](manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml)
- [manifests/charts/fast-sandbox/values.yaml](manifests/charts/fast-sandbox/values.yaml)
- [manifests/charts/ingress-gateway/Chart.yaml](manifests/charts/ingress-gateway/Chart.yaml)
- [manifests/charts/ingress-gateway/README.md](manifests/charts/ingress-gateway/README.md)
- [manifests/charts/node-agent/Chart.yaml](manifests/charts/node-agent/Chart.yaml)
- [manifests/charts/opensandbox/Chart.yaml](manifests/charts/opensandbox/Chart.yaml)
- [manifests/charts/opensandbox/README.md](manifests/charts/opensandbox/README.md)
- [manifests/charts/opensandbox/values.yaml](manifests/charts/opensandbox/values.yaml)
- [manifests/charts/server/Chart.yaml](manifests/charts/server/Chart.yaml)
- [manifests/charts/server/README.md](manifests/charts/server/README.md)
- [manifests/charts/server/values.yaml](manifests/charts/server/values.yaml)
- [manifests/release/build-fast-sandbox.sh](manifests/release/build-fast-sandbox.sh)
- [manifests/third-party/fast-sandbox.commit](manifests/third-party/fast-sandbox.commit)

</details>



This page details the deployment of OpenSandbox control plane, service layer, data plane, and runtime components using Helm charts. It covers chart architecture, `values.yaml` reference, RBAC, CRD installation, ingress-gateway template, umbrella charts, node-agent, and fast-sandbox configurations [manifests/charts/server/README.md:1-65](), [manifests/charts/controller/README.md:1-95](), [manifests/charts/fast-sandbox/README.md:1-20]().

Sources: [manifests/charts/server/README.md:1-65](), [manifests/charts/controller/README.md:1-95](), [manifests/charts/fast-sandbox/README.md:1-20]()

---

## 1. Deployment Architecture & Order

OpenSandbox is deployed on Kubernetes using independent Helm charts that isolate distinct architectural planes and dependencies:

- **Base Chart (`base`)**: Installs core OpenSandbox CRDs (`BatchSandbox`, `Pool`, `SandboxSnapshot`) and fast-sandbox CRDs (`sandbox.fast.io`) along with cluster-scoped RBAC `ClusterRoles` [manifests/charts/base/README.md:1-43](), [manifests/charts/opensandbox/README.md:54-55]().
- **Controller Chart (`opensandbox-controller`)**: Deploys the Kubernetes controller manager watching custom resources and orchestrating sandbox lifecycles, resource pooling, and snapshot operations [manifests/charts/controller/README.md:1-95]().
- **Fast-Sandbox Chart (`fast-sandbox`)**: Deploys the Firecracker microVM control plane and node runtime DaemonSet (`firecracker-runtime`) [manifests/charts/fast-sandbox/README.md:1-11](). Must be installed *before* the lifecycle server if utilizing the fast-path runtime [manifests/charts/fast-sandbox/README.md:19-19]().
- **Ingress Gateway Chart (`ingress-gateway`)**: Deploys the ingress reverse proxy (`components/ingress`) routing HTTP and WebSocket traffic to active sandbox workloads [manifests/charts/ingress-gateway/README.md:1-18]().
- **Server Chart (`opensandbox-server`)**: Deploys the lifecycle API server exposing REST endpoints, mounting TOML configuration (`config.toml`), and optionally announcing the ingress gateway [manifests/charts/server/README.md:1-105]().
- **Umbrella Chart (`opensandbox`)**: Bundles all sub-charts into a unified release for simplified installation [manifests/charts/opensandbox/README.md:1-5]().

### Recommended Deployment Order
```text
base → controller → fast-sandbox* → ingress-gateway → server
```
*\* `fast-sandbox` is optional; required when utilizing microVM sandboxes.*

Sources: [manifests/charts/opensandbox/README.md:50-68]()

---

## 2. Base Chart & CRD Installation

The `base` chart (`manifests/charts/base`) manages cluster-scoped resources. By default, CRDs are installed with `helm.sh/resource-policy: keep` annotations to prevent accidental deletion during `helm uninstall` [manifests/charts/base/README.md:27-29]().

### Base Chart Parameters

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `crds.install` | bool | `true` | Install OpenSandbox CRDs (`BatchSandbox`, `Pool`, `SandboxSnapshot`) [manifests/charts/base/README.md:28-28]() |
| `crds.keep` | bool | `true` | Add `helm.sh/resource-policy: keep` to CRDs [manifests/charts/base/README.md:29-29]() |
| `fastSandbox.crds.install` | bool | `true` | Install fast-sandbox CRDs (`sandbox.fast.io`) [manifests/charts/base/README.md:31-31]() |
| `fastSandbox.namespaces.createSystem` | bool | `true` | Create shared system namespace (`opensandbox-system`) [manifests/charts/base/README.md:34-34]() |
| `rbac.create` | bool | `true` | Install user-facing ClusterRoles for CRDs (admin/editor/viewer) [manifests/charts/base/README.md:40-40]() |

Sources: [manifests/charts/base/README.md:23-41]()

---

## 3. Controller Chart & Configuration Reference

The `opensandbox-controller` chart (`manifests/charts/controller`) bootstraps the Kubernetes controller manager. Resource names are fixed (`opensandbox-controller-manager` Deployment) to ensure stability [manifests/charts/controller/README.md:37-41]().

### Controller Values Reference (`values.yaml`)

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `controller.image.repository` | string | `.../opensandbox/controller` | Controller image repository [manifests/charts/controller/README.md:70-72]() |
| `controller.replicaCount` | int | `1` | Number of controller replicas [manifests/charts/controller/values.yaml:32-32]() |
| `controller.kubeClient.qps` | int | `100` | Kubernetes API client QPS rate limit [manifests/charts/controller/README.md:74-76]() |
| `controller.kubeClient.burst` | int | `200` | Kubernetes API client burst rate limit [manifests/charts/controller/README.md:74-76]() |
| `controller.snapshot.imageCommitterImage` | string | `.../image-committer:...` | Image used for snapshot commit Job pods [manifests/charts/controller/values.yaml:84-92]() |
| `controller.snapshot.commitJobTimeout` | string | `"10m"` | Timeout duration for snapshot commit jobs [manifests/charts/controller/values.yaml:97-98]() |
| `controller.leaderElection.enabled` | bool | `true` | Enable leader election for controller manager [manifests/charts/controller/values.yaml:113-115]() |

Sources: [manifests/charts/controller/README.md:62-95](), [manifests/charts/controller/values.yaml:20-108]()

---

## 4. Server Chart & Ingress Gateway Template

The `opensandbox-server` chart (`manifests/charts/server`) and `ingress-gateway` chart (`manifests/charts/ingress-gateway`) manage the API lifecycle and proxy routing.

### Server Configuration & Gateway Integration
- **Deployment Strategy**: Uses `Recreate` strategy to ensure single-active server semantics and prevent concurrent modification of shared state.
- **Ingress Announcement**: Setting `server.gateway.enabled=true` injects `[ingress] mode = "gateway"` into `config.toml`, returning the public gateway address to clients.
- **Secure Access Keys (OSEP-0011)**: Configured via `server.gateway.secureAccess.existingSecret` to sign expiring sandbox proxy routes [manifests/charts/server/README.md]().

### Ingress Gateway Values Reference (`manifests/charts/ingress-gateway`)

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `gateway.replicaCount` | int | `2` | Number of gateway proxy replicas [manifests/charts/ingress-gateway/README.md:51-51]() |
| `gateway.providerType` | string | `"batchsandbox"` | Backend provider type (`batchsandbox` or `fast-sandbox`) [manifests/charts/ingress-gateway/README.md:50-50]() |
| `gateway.fastpathEndpoint` | string | `""` | FastPath gRPC endpoint for `fast-sandbox` provider [manifests/charts/ingress-gateway/README.md:37-37]() |
| `gateway.secureAccess.existingSecret` | string | `""` | Kubernetes Secret name holding signing key ring [manifests/charts/ingress-gateway/README.md:53-53]() |

Sources: [manifests/charts/server/README.md](), [manifests/charts/ingress-gateway/README.md:24-65]()

---

## 5. Umbrella, Node-Agent, and Fast-Sandbox Charts

- **Umbrella Chart (`opensandbox`)**: Aggregates `base`, `opensandbox-controller`, `opensandbox-server`, `ingress-gateway`, `opensandbox-node-agent`, and `fast-sandbox` [manifests/charts/opensandbox/README.md:1-68](). Requires running `helm dependency build opensandbox` before installation.
- **Node Agent (`opensandbox-node-agent`)**: Deploys a DaemonSet for CRI log collection, sandbox identity enrichment, and file/OSS sinks [manifests/charts/opensandbox/README.md:56-60]().
- **Fast-Sandbox Chart (`fast-sandbox`)**: Deploys the Firecracker control plane (`fast-sandbox-controller`) and node-side agent (`firecracker-runtime` DaemonSet) [manifests/charts/fast-sandbox/README.md:7-11](), [manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml:139-142]().

Sources: [manifests/charts/opensandbox/README.md:1-167](), [manifests/charts/fast-sandbox/README.md:1-34](), [manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml:139-175]()

---

## 6. RBAC, Security, and Multi-Tenancy

- **Least Privilege ServiceAccounts**: Components run under dedicated `ServiceAccounts` (`opensandbox-controller-manager`, `opensandbox-server`, `fast-sandbox-firecracker-runtime`) [manifests/charts/controller/README.md:37-40](), [manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml:19-22]().
- **Namespace Isolation**: Control plane components execute in `opensandbox-system`, whereas sandbox workloads execute in `opensandbox` or tenant-specific namespaces [manifests/charts/server/README.md]().
- **Multi-Tenancy Integration**: When `[tenants]` is enabled in `config.toml`, API keys resolve to specific namespaces, automatically scoping sandbox CRUD operations and proxy routing.

Sources: [manifests/charts/base/README.md:1-43](), [manifests/charts/server/README.md](), [manifests/charts/fast-sandbox/templates/runtime-daemonset.yaml:19-22]()

---

## 7. Natural Language to Code Entity Mappings

### Controller & Chart Deployment Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Controller["Kubernetes Controller Deployment"]
        NL_BaseCRDs["Base CRD Installation"]
    end

    subgraph "CodeEntitySpace"
        CE_ControllerDeployment["opensandbox-controller-manager Deployment (manifests/charts/controller/templates/deployment.yaml)"]
        CE_BatchController["BatchSandboxReconciler (kubernetes/internal/controller/batchsandbox_controller.go)"]
        CE_BaseChart["Base Chart (manifests/charts/base/templates/)"]
        CE_CRDs["CustomResourceDefinitions (manifests/charts/base/files/fast-sandbox-crds.yaml)"]

        NL_Controller --> CE_ControllerDeployment
        CE_ControllerDeployment --> CE_BatchController
        NL_BaseCRDs --> CE_BaseChart
        CE_BaseChart --> CE_CRDs
    end
```

Sources: [manifests/charts/controller/README.md:1-50](), [manifests/charts/base/README.md:1-43](), [kubernetes/internal/controller/batchsandbox_controller.go:](), [manifests/charts/base/files/fast-sandbox-crds.yaml:1-6]()

### Server & Ingress Gateway Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Server["Lifecycle Server API"]
        NL_Gateway["Ingress Gateway Proxy"]
    end

    subgraph "CodeEntitySpace"
        CE_ServerDeployment["opensandbox-server Deployment (manifests/charts/server/templates/deployment.yaml)"]
        CE_ConfigToml["ServerConfig config.toml (manifests/charts/server/templates/configmap.yaml)"]
        CE_GatewayDeployment["Ingress Gateway Deployment (manifests/charts/ingress-gateway/templates/deployment.yaml)"]
        CE_GatewayProxy["Gateway Proxy Route Resolver (components/ingress/)"]

        NL_Server --> CE_ServerDeployment
        CE_ServerDeployment --> CE_ConfigToml
        NL_Gateway --> CE_GatewayDeployment
        CE_GatewayDeployment --> CE_GatewayProxy
    end
```

Sources: [manifests/charts/server/README.md](), [manifests/charts/ingress-gateway/README.md:1-60]()

---

# Page: Image Committer & Snapshot CRDs

# Image Committer & Snapshot CRDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/pause-resume.md](docs/guides/pause-resume.md)
- [docs/guides/qemu-vmstate-snapshots.md](docs/guides/qemu-vmstate-snapshots.md)
- [kubernetes/Dockerfile](kubernetes/Dockerfile)
- [kubernetes/Dockerfile.image-committer](kubernetes/Dockerfile.image-committer)
- [kubernetes/Makefile](kubernetes/Makefile)
- [kubernetes/README.md](kubernetes/README.md)
- [kubernetes/apis/sandbox/v1alpha1/sandboxsnapshot_types.go](kubernetes/apis/sandbox/v1alpha1/sandboxsnapshot_types.go)
- [kubernetes/cmd/image-committer/main.go](kubernetes/cmd/image-committer/main.go)
- [kubernetes/cmd/image-committer/qemu_snapshot.go](kubernetes/cmd/image-committer/qemu_snapshot.go)
- [kubernetes/config/crd/bases/sandbox.opensandbox.io_sandboxsnapshots.yaml](kubernetes/config/crd/bases/sandbox.opensandbox.io_sandboxsnapshots.yaml)
- [kubernetes/config/manager/manager.yaml](kubernetes/config/manager/manager.yaml)
- [kubernetes/config/samples/alibaba/qemu-vmstate/README.md](kubernetes/config/samples/alibaba/qemu-vmstate/README.md)
- [kubernetes/docs/E2E-TROUBLESHOOTING.md](kubernetes/docs/E2E-TROUBLESHOOTING.md)
- [kubernetes/docs/logging.md](kubernetes/docs/logging.md)
- [kubernetes/docs/proposals/20260814-qemu-vmstate-snapshot.md](kubernetes/docs/proposals/20260814-qemu-vmstate-snapshot.md)
- [kubernetes/internal/controller/sandboxsnapshot_controller.go](kubernetes/internal/controller/sandboxsnapshot_controller.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller_test.go](kubernetes/internal/controller/sandboxsnapshot_controller_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go](kubernetes/internal/controller/sandboxsnapshot_lifecycle.go)
- [kubernetes/pkg/imagecommitter/cli/cli.go](kubernetes/pkg/imagecommitter/cli/cli.go)
- [kubernetes/pkg/imagecommitter/cli/cli_test.go](kubernetes/pkg/imagecommitter/cli/cli_test.go)
- [kubernetes/pkg/imagecommitter/cli/doc.go](kubernetes/pkg/imagecommitter/cli/doc.go)
- [kubernetes/pkg/imagecommitter/doc.go](kubernetes/pkg/imagecommitter/doc.go)
- [kubernetes/pkg/imagecommitter/image_containerd.go](kubernetes/pkg/imagecommitter/image_containerd.go)
- [kubernetes/pkg/imagecommitter/image_containerd_test.go](kubernetes/pkg/imagecommitter/image_containerd_test.go)
- [kubernetes/pkg/imagecommitter/orchestrator.go](kubernetes/pkg/imagecommitter/orchestrator.go)
- [kubernetes/pkg/imagecommitter/orchestrator_test.go](kubernetes/pkg/imagecommitter/orchestrator_test.go)
- [kubernetes/pkg/imagecommitter/registry_containerd.go](kubernetes/pkg/imagecommitter/registry_containerd.go)
- [kubernetes/pkg/imagecommitter/registry_containerd_test.go](kubernetes/pkg/imagecommitter/registry_containerd_test.go)
- [kubernetes/pkg/imagecommitter/types.go](kubernetes/pkg/imagecommitter/types.go)
- [kubernetes/test/e2e/e2e_suite_test.go](kubernetes/test/e2e/e2e_suite_test.go)
- [kubernetes/test/e2e/e2e_test.go](kubernetes/test/e2e/e2e_test.go)
- [kubernetes/test/e2e/testdata/registry-deployment.yaml](kubernetes/test/e2e/testdata/registry-deployment.yaml)
- [kubernetes/test/e2e_qemu/README.md](kubernetes/test/e2e_qemu/README.md)
- [kubernetes/test/utils/cluster_mode.go](kubernetes/test/utils/cluster_mode.go)
- [kubernetes/test/utils/utils.go](kubernetes/test/utils/utils.go)
- [manifests/charts/server/README.md.gotmpl](manifests/charts/server/README.md.gotmpl)

</details>



This page details the implementation of the `image-committer` binary, the `SandboxSnapshot` Custom Resource Definition (CRD) and its controller (`SandboxSnapshotReconciler`), containerd image commit and registry push mechanisms, and QEMU VMState checkpoint and recovery helpers.

---

## 1. SandboxSnapshot CRD Controller & Lifecycle

The `SandboxSnapshot` controller manages the lifecycle of sandbox snapshots on Kubernetes. It coordinates pause operations by resolving active source pods, spawning container commit jobs, tracking snapshot progress, and recording image digests.

The core reconciliation logic is encapsulated in `SandboxSnapshotReconciler`, defined in `[kubernetes/internal/controller/sandboxsnapshot_controller.go:68-105]()`. The controller watches `SandboxSnapshot` resources and executes a phase-based state machine inside `Reconcile` (`[kubernetes/internal/controller/sandboxsnapshot_controller.go:117-168]()`).

```text
SandboxSnapshot Phases:
[Pending] ---> [Committing] ---> [Succeed] (or [Failed])
```

The phases operate as follows:

- **`Pending` (`handlePending`)**:  
  Validates that the snapshot registry is configured (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:60-65]()`),  
  retrieves the parent `BatchSandbox` (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:67-75]()`),  
  resolves the target running Pod (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:77-83]()`),  
  extracts the container specification contract (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:84-107]()`),  
  and constructs a Kubernetes `Job` executing the `image-committer` binary (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:124-141]()`).

- **`Committing` (`handleCommitting`)**:  
  Monitors the active commit `Job`.  
  If succeeded, parses container image digests from the job pod's termination message and transitions to `Succeed` (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:144-165]()`).  
  If failed, records failure conditions.

- **`Succeed`**: Terminal state indicating the snapshot images are pushed and recorded (`[kubernetes/internal/controller/sandboxsnapshot_controller.go:163-165]()`).

- **`Failed`**: Terminal state awaiting controller-level or operator remediation (`[kubernetes/internal/controller/sandboxsnapshot_controller.go:166-168]()`).

### Controller Workflow and Code Entities

```mermaid
flowchart TD
    Reconcile["SandboxSnapshotReconciler.Reconcile"] --> PhaseCheck{"snapshot.Status.Phase"}
    PhaseCheck -- "Pending / Empty" --> HandlePending["SandboxSnapshotReconciler.handlePending"]
    PhaseCheck -- "Committing" --> HandleCommitting["SandboxSnapshotReconciler.handleCommitting"]
    PhaseCheck -- "Succeed" --> Succeed["Terminal Succeed State"]
    PhaseCheck -- "Failed" --> Failed["Terminal Failed State"]
    
    HandlePending --> GetBS["Client.Get BatchSandbox"]
    GetBS --> FindPod["findPodForSandbox"]
    FindPod --> Contract["snapshotcontract.ContractFromPod"]
    Contract --> ResolveImg["resolveSnapshotImages"] 
    ResolveImg --> BuildJob["buildCommitJob"]
    BuildJob --> CreateJob["Client.Create batchv1.Job"]
    
    HandleCommitting --> GetJob["Client.Get batchv1.Job"]
    GetJob --> JobSuccess{"Job.Status.Succeeded > 0"}
    JobSuccess -- "Yes" --> UpdateStatus["updateSnapshotStatusFromSucceededCommitJob"]
    JobSuccess -- "No" --> JobFailed{"Job Failed?"}
```
Sources: `[kubernetes/internal/controller/sandboxsnapshot_controller.go:68-168]`, `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:45-165]`

### Image URI Template

The controller supports configuring snapshot image URIs via templates with variables for the registry, sandbox, container, snapshot and tags. The default template is:

```gotmpl
{{.Registry}}/{{.SandboxName}}-{{.ContainerName}}:{{.SnapshotTag}}
```

Users can customize this template. The image URI resolution and validation are handled by `resolveSnapshotImages` and helper functions (`[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:108-114]()`).

Sources: `[kubernetes/internal/controller/sandboxsnapshot_controller.go:68-168]`, `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:45-114]`

---

## 2. The image-committer Binary & Containerd Engine

The `image-committer` binary is an internal utility used by the snapshot commit `Job` launched by the `SandboxSnapshot` controller to capture container filesystem snapshots and push OCI images.

### Entrypoint and CLI Routing

The CLI accepts commands to either:
- Commit container rootfs snapshots and push them as OCI images (`commit` operation).
- Perform QEMU VMState snapshot and recovery (`snapshot` and `recover-qemu` subcommands).

The entrypoint dispatching logic is visible at `[kubernetes/cmd/image-committer/main.go:45-98]()`. It parses command line arguments and decides whether to run the rootfs commit CLI flow or the QEMU checkpoint helpers.

The main CLI handler `cli.Run` executes these steps (`[kubernetes/pkg/imagecommitter/cli/cli.go:48-108]()`):
1. Parse operation and container commit specifications from CLI arguments.
2. Connect to containerd daemon socket with proper namespace.
3. Create an `imagecommitter.Orchestrator` composed of:
   - `ContainerdRuntime` for containerd API access.
   - `ContainerdImageBuilder` for committing writable container snapshots to layers.
   - `ContainerdImagePusher` to push images to registries.
4. Perform commit or unpause operations.
5. Write serialized snapshot result to the Kubernetes termination message path for further processing by the controller.

### Containerd Image Committer

The critical logic for image commit lives in `ContainerdImageBuilder` present in `[kubernetes/pkg/imagecommitter/image_containerd.go:37-128]()`. Its process is:
- Bind to containerd client and accept container snapshot references.
- Create a new containerd lease scoped for the commit operation.
- Load the container and ensure its base image content is available locally.
- Use `rootfs.CreateDiff` to compute a new layer diff that captures writable changes in the snapshot.
- Merge this diff layer with the base image layers to produce a new OCI manifest and config blob.
- Write the new image manifest and config into the content store, producing a local image reference.

### Image Commit Flow Diagram

```mermaid
flowchart TD
    CLI["cli.Run"] --> Connect["containerd.New"]
    Connect --> Orchestrator["imagecommitter.Orchestrator.Commit"]
    Orchestrator --> Builder["ContainerdImageBuilder.Commit"]
    Builder --> LoadContainer["Client.LoadContainer"]
    LoadContainer --> EnsureBase["ensureBaseImageContent"]
    EnsureBase --> CreateDiff["rootfs.CreateDiff"]
    CreateDiff --> WriteBlob["content.WriteBlob Config & Manifest"]
    WriteBlob --> LocalImg["LocalImage"]
    LocalImg --> Pusher["ContainerdImagePusher.Push"]
    Pusher --> Registry["OCI Registry"]
    Pusher --> TermMsg["writeResult / Termination Message"]
```
Sources: `[kubernetes/pkg/imagecommitter/cli/cli.go:48-108]`, `[kubernetes/pkg/imagecommitter/image_containerd.go:37-128]`, `[kubernetes/cmd/image-committer/main.go:45-98]`

---

## 3. QEMU VMState Checkpoints & vmstate-loader

OpenSandbox supports process-level pause and resume for QEMU VMs running inside runc sandboxes, enabling memory and CPU state checkpointing beyond rootfs snapshots. This is handled specially due to QEMU's complexity and state requirements.

### QEMU Snapshot Architecture Overview

A QEMU snapshot results in two associated immutable OCI images stored in the registry and referenced atomically within the `SandboxSnapshot.status`:
1. **Rootfs Image**: The container root filesystem snapshot, including writable QCOW2 guest overlay disks.
2. **VMState Image**: The workload state image containing compressed QEMU migration streams (`vmstate.zst`) and compatibility manifests (`manifest.json`), which the `vmstate-loader` tool reads to restore migration data inside the container.

This scheme uses annotations on Pod templates to identify QEMU containers and relevant paths such as the QMP socket and the launch manifest (`[docs/guides/pause-resume.md]()`, `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:90-93]()`).

### image-committer QEMU Subcommands

The `image-committer` binary supports two subcommands to manage QEMU VMState:
- `snapshot`: Performs QEMU VMState checkpoint by engaging the QEMU QMP interface, exporting the VM state migration stream, compressing it with zstd, and pushing images to the OCI registry.
- `recover-qemu`: Recovers the source VM state if the snapshot is aborted or fails in mid-flight to avoid inconsistent states.

Signal handlers (`SIGTERM`, `os.Interrupt`) and panic recovery wrap the snapshot execution to ensure clean recovery logic is invoked on interrupts (`[kubernetes/cmd/image-committer/main.go:50-82]()`).

Sources: `[docs/guides/pause-resume.md]`, `[kubernetes/cmd/image-committer/main.go:50-82]`, `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:90-93]`

---

## 4. Kubernetes Controller Configuration for Snapshots

The Kubernetes controller manager deployment configures snapshot functionality using CLI flags passed to the controller binary (`[kubernetes/config/manager/manager.yaml:63-75]()`):

```yaml
args:
  - --snapshot-registry=docker-registry.default.svc.cluster.local:5000
  - --snapshot-image-uri-template=
  - --snapshot-registry-insecure=true
  - --snapshot-push-secret=registry-snapshot-push-secret
  - --resume-pull-secret=registry-pull-secret
  - --image-committer-image=image-committer:dev
  - --commit-job-timeout=2m
  - --image-committer-pull-secret=
```

These flags configure the snapshot registry to which images are pushed and the credentials needed. The controller schedules the commit job on the same node as the target sandbox Pod and mounts the containerd socket.

Sources: `[kubernetes/config/manager/manager.yaml:63-75]`

---

# References

- Controller reconciler logic and SandboxSnapshot lifecycle:  
  `[kubernetes/internal/controller/sandboxsnapshot_controller.go:67-168]()`  
  `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:45-170]()`  

- image-committer CLI and orchestrator:  
  `[kubernetes/pkg/imagecommitter/cli/cli.go:48-108]()`  
  `[kubernetes/cmd/image-committer/main.go:45-98]()`  

- containerd image commit implementation:  
  `[kubernetes/pkg/imagecommitter/image_containerd.go:37-128]()`  

- QEMU VMState snapshot guide and QEMU checkpoint support:  
  `[docs/guides/pause-resume.md]()`  
  `[kubernetes/cmd/image-committer/main.go:50-82]()`  

- Kubernetes controller manager snapshot flags configuration:  
  `[kubernetes/config/manager/manager.yaml:63-75]()`  

Sources: `[kubernetes/internal/controller/sandboxsnapshot_controller.go]`, `[kubernetes/internal/controller/sandboxsnapshot_lifecycle.go]`, `[kubernetes/pkg/imagecommitter/cli/cli.go]`, `[kubernetes/pkg/imagecommitter/image_containerd.go]`, `[kubernetes/cmd/image-committer/main.go]`, `[docs/guides/pause-resume.md]`, `[kubernetes/config/manager/manager.yaml]`

---

# Page: Sandbox Data Plane Components

# Sandbox Data Plane Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/execd-test.yml](.github/workflows/execd-test.yml)
- [components/egress/Dockerfile](components/egress/Dockerfile)
- [components/egress/build.sh](components/egress/build.sh)
- [components/egress/requirements-mitmproxy.txt](components/egress/requirements-mitmproxy.txt)
- [components/egress/scripts/test_dockerfile_build_overrides.py](components/egress/scripts/test_dockerfile_build_overrides.py)
- [components/execd/Dockerfile](components/execd/Dockerfile)
- [components/execd/Makefile](components/execd/Makefile)
- [components/execd/build.sh](components/execd/build.sh)
- [components/execd/pkg/ebpf/prog/audit.bpf.c](components/execd/pkg/ebpf/prog/audit.bpf.c)
- [components/execd/pkg/web/controller/file_owner_other.go](components/execd/pkg/web/controller/file_owner_other.go)
- [components/execd/pkg/web/controller/file_owner_unix.go](components/execd/pkg/web/controller/file_owner_unix.go)
- [components/execd/pkg/web/controller/filesystem.go](components/execd/pkg/web/controller/filesystem.go)
- [components/execd/pkg/web/controller/filesystem_created_at_linux_test.go](components/execd/pkg/web/controller/filesystem_created_at_linux_test.go)
- [components/execd/pkg/web/controller/filesystem_download.go](components/execd/pkg/web/controller/filesystem_download.go)
- [components/execd/pkg/web/controller/filesystem_test.go](components/execd/pkg/web/controller/filesystem_test.go)
- [components/execd/pkg/web/controller/filesystem_upload.go](components/execd/pkg/web/controller/filesystem_upload.go)
- [components/execd/pkg/web/controller/filesystem_upload_atomic_test.go](components/execd/pkg/web/controller/filesystem_upload_atomic_test.go)
- [components/execd/pkg/web/controller/filesystem_windows.go](components/execd/pkg/web/controller/filesystem_windows.go)
- [components/execd/pkg/web/controller/isolated_session_controller_test.go](components/execd/pkg/web/controller/isolated_session_controller_test.go)
- [components/execd/pkg/web/controller/isolated_session_files.go](components/execd/pkg/web/controller/isolated_session_files.go)
- [components/execd/pkg/web/controller/syscall_linux.go](components/execd/pkg/web/controller/syscall_linux.go)
- [components/execd/pkg/web/controller/syscall_others.go](components/execd/pkg/web/controller/syscall_others.go)
- [components/execd/pkg/web/controller/utils.go](components/execd/pkg/web/controller/utils.go)
- [components/execd/pkg/web/controller/utils_test.go](components/execd/pkg/web/controller/utils_test.go)
- [components/execd/pkg/web/controller/utils_windows.go](components/execd/pkg/web/controller/utils_windows.go)
- [components/execd/tests/init_container.sh](components/execd/tests/init_container.sh)
- [components/ingress/Dockerfile](components/ingress/Dockerfile)
- [components/ingress/Makefile](components/ingress/Makefile)
- [components/ingress/build.sh](components/ingress/build.sh)
- [docs/architecture/data-plane/execd.md](docs/architecture/data-plane/execd.md)
- [kubernetes/build.sh](kubernetes/build.sh)
- [kubernetes/docs/BUILD-IMAGES.md](kubernetes/docs/BUILD-IMAGES.md)
- [server/Dockerfile](server/Dockerfile)
- [server/build.sh](server/build.sh)

</details>



The purpose of this page is to provide a high-level overview of the OpenSandbox **data plane** components that execute inside or alongside the sandbox container or pod [.github/workflows/execd-test.yml:1-25](). These components handle execution control, network egress security, ingress proxying, pre-configured runtimes, and node-level log shipping.

As a parent page, this section introduces each subsystem briefly. For comprehensive technical reference, configuration options, and API contracts, follow the links to each child page:

- **[execd — Execution Daemon](#4.1)** — Reference for the `execd` Go daemon: API surface, `bootstrap.sh`, CA injection, signal forwarding, config flags, cross-platform support, OSEP-0018 init mode, and lifecycle hooks [components/execd/Dockerfile:1-50]()
- **[Egress Sidecar](#4.2)** — Reference for the egress Go sidecar: DNS proxy, `nftables` enforcement, policy API, always-rules, Broadcaster, `mitmproxy` transparent mode, enforcement modes, Credential Vault, and fleet profile [components/egress/Dockerfile:1-46]()
- **[Ingress Gateway](#4.3)** — The ingress reverse proxy: routing modes, BatchSandbox/AgentSandbox/fleets providers, secure access token verification, auto-renew-on-access, WebSocket proxying, and health check [server/Dockerfile:1-30]()
- **[Code Interpreter Sandbox Image](#4.4)** — The `opensandbox/code-interpreter` Docker image: multi-language support, Jupyter kernel setup, version switching, clone3-workaround, and startup script [components/execd/Dockerfile:100-142]()
- **[Node Agent (OSEP-0019)](#4.5)** — The `opensandbox-node-agent` DaemonSet: CRI log collection, sandbox identity enrichment, file/OSS sinks, pipeline architecture, checkpoint durability, and Helm deployment [server/Dockerfile:1-30]()

Sources:
- [.github/workflows/execd-test.yml:1-25]()
- [components/execd/Dockerfile:1-50]()
- [components/egress/Dockerfile:1-46]()
- [server/Dockerfile:1-30]()

---

## Data Plane Architecture Overview

The data plane employs a cooperative sidecar and daemon topology running within the sandbox container or pod network namespace [components/execd/Dockerfile:142-154](). This architecture cleanly separates the lifecycle control plane from runtime execution and security enforcement, utilizing shared telemetry and supervision modules [components/execd/Dockerfile:47-55]().

### Data Plane Component Topology and Code Entities

```mermaid
graph TD
    subgraph "SandboxPodNamespace"
        EXECD["execd"___components/execd/main.go]
        EGRESS["egress"___components/egress/main.go]
        SUPERVISOR["opensandbox-supervisor"___components/internal/cmd/supervisor]
        WORKLOAD["WorkloadProcess"]
    end

    subgraph "HostInfrastructure"
        NODE_AGENT["node-agent"]
    end

    INGRESS["ingress"___components/ingress/Dockerfile]
    CLIENT["ClientSDK"]

    CLIENT -->|"POST /v1/sandboxes"| INGRESS
    INGRESS -->|"Proxy / Token Verify"| EXECD
    SUPERVISOR -->|"Process supervision"| EXECD
    EXECD -->|"runCommand"| WORKLOAD
    WORKLOAD -->|"Outbound Traffic"| EGRESS
```

Sources:
- [components/execd/Dockerfile:47-55]()
- [components/egress/Dockerfile:1-46]()
- [components/execd/Dockerfile:142-154]()

---

## Core Components Overview

### 4.1 execd — Execution Daemon

`execd` is the primary runtime daemon operating inside every sandbox container [components/execd/Dockerfile:56-68](). It serves as the main in-sandbox execution API surface for commands, code, terminals, files, and metrics. Built on the Gin HTTP framework, `execd` exposes a comprehensive HTTP/REST and WebSocket API on port `44772`, enforcing shared access tokens (`EXECD_ACCESS_TOKEN`) [components/execd/Dockerfile:56-68]().

Capabilities include command execution, persistent Jupyter-backed code contexts, interactive PTY terminal sessions over WebSocket, full filesystem scripting APIs, and isolated sessions using Bubblewrap namespaces [components/execd/Dockerfile:77-98]().

For details, see [execd — Execution Daemon](#4.1).

Sources:
- [components/execd/Dockerfile:56-98]()
- [components/execd/Makefile:36-45]()

### PTY Terminal Session Model

The `execd` PTY subsystem implemented over WebSocket enforces a single writer with exclusive keyboard control, while any number of read-only viewers can join and replay historical output with live follow.

```mermaid
graph LR
    WRITER["HolderReadWrite"]
    SESSION["PTYSessionShell"]
    VIEWER_A["ViewerAReadOnly"]
    VIEWER_B["ViewerBReadOnly"]

    WRITER -->|"stdin, resize, signals"| SESSION
    SESSION -->|"stdout/stderr"| WRITER
    SESSION -->|"replay + live"| VIEWER_A
    SESSION -->|"replay + live"| VIEWER_B
```

Sources:
- [components/execd/Makefile:36-45]()

### 4.2 Egress Sidecar

The egress sidecar runs adjacent to the workload in the pod/container namespace to enforce outbound network policies [components/egress/Dockerfile:1-46](). It combines a custom DNS proxy with `nftables` firewall enforcement, supports policy APIs and always-rules for baseline network access, operates in transparent proxy mode using `mitmproxy` for TLS interception, and integrates a Credential Vault for secure credentials management.

For details, see [Egress Sidecar](#4.2).

Sources:
- [components/egress/Dockerfile:1-46]()

### 4.3 Ingress Gateway

The ingress gateway is the perimeter proxy that routes all inbound client traffic securely to sandbox instances [server/Dockerfile:1-30](). It verifies access tokens for authentication and supports multiple routing modes including BatchSandbox and AgentSandbox fleet providers.

For details, see [Ingress Gateway](#4.3).

Sources:
- [server/Dockerfile:1-30]()

### 4.4 Code Interpreter Sandbox Image

OpenSandbox provides a prebuilt `opensandbox/code-interpreter` Docker image that bundles `execd` with configured multi-language runtimes, Jupyter kernels, and a startup script to configure and launch multi-language interactive code sessions [components/execd/Dockerfile:111-141]().

For details, see [Code Interpreter Sandbox Image](#4.4).

Sources:
- [components/execd/Dockerfile:111-141]()

### 4.5 Node Agent (OSEP-0019)

The node agent runs as a Kubernetes DaemonSet, complementing sandbox pods by collecting CRI container logs from the node host environment [server/Dockerfile:1-30](). It enriches sandbox logs with OpenSandbox metadata and supports reliable shipping to both file and Object Storage Service (OSS) sinks.

For details, see [Node Agent (OSEP-0019)](#4.5).

Sources:
- [server/Dockerfile:1-30]()

---

## Component-to-Code Mapping

The following diagrams map high-level data plane subsystems directly to their underlying Go packages, initialization entrypoints, and core route handlers in the codebase.

### Data Plane Code Entity Space Mapping

```mermaid
graph LR
    subgraph "GoCodeEntitySpace"
        EXECD_MAIN["main.go"___components/execd/main.go]
        EGRESS_MAIN["main.go"___components/egress/main.go]
        INGRESS_MAIN["Dockerfile"___components/ingress/Dockerfile]
        SUPERVISOR_CMD["supervisor"___components/internal/cmd/supervisor]
    end

    subgraph "SubsystemRoles"
        EXEC["Command Execution & PTY API"]
        NET["DNS & nftables Policy Enforcement"]
        PROXY["Reverse Proxy & Routing"]
        SUP["Process Supervision"]
    end

    EXEC --- EXECD_MAIN
    NET --- EGRESS_MAIN
    PROXY --- INGRESS_MAIN
    SUP --- SUPERVISOR_CMD
```

Sources:
- [components/execd/Dockerfile:47-68]()
- [components/egress/Dockerfile:1-46]()

### Execd Runtime Bootstrap Mapping

```mermaid
graph TD
    subgraph "BootstrapCodeEntities"
        PARSER["InitFlags"___components/execd/Dockerfile]
        EXEC_CLIENT["NewClient"___components/execd/Dockerfile]
        FLAGS_CFG["ServerAccessToken"___components/execd/Dockerfile]
    end

    subgraph "FunctionsAndRoles"
        FLAG_PARSE["Parse CLI Flags & Env Overrides"]
        JUPYTER_EXEC["Jupyter WebSocket Execution Client"]
        CONFIG_VAL["Global Configuration Flags"]
    end

    FLAG_PARSE --- PARSER
    JUPYTER_EXEC --- EXEC_CLIENT
    CONFIG_VAL --- FLAGS_CFG
```

Sources:
- [components/execd/Dockerfile:56-98]()

---

## Further Reading

- [execd — Execution Daemon](#4.1) — [components/execd/Dockerfile:1-50]()
- [Egress Sidecar](#4.2) — [components/egress/Dockerfile:1-46]()
- [Ingress Gateway](#4.3) — [server/Dockerfile:1-30]()
- [Code Interpreter Sandbox Image](#4.4) — [components/execd/Dockerfile:100-142]()
- [Node Agent (OSEP-0019)](#4.5) — [server/Dockerfile:1-30]()

Sources:
- [components/execd/Dockerfile:1-142]()
- [components/egress/Dockerfile:1-46]()
- [server/Dockerfile:1-30]()

---

# Page: execd — Execution Daemon

# execd — Execution Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/detect-changes.yml](.github/workflows/detect-changes.yml)
- [.github/workflows/pr-label-check.yml](.github/workflows/pr-label-check.yml)
- [.github/workflows/release-preflight.yml](.github/workflows/release-preflight.yml)
- [.github/workflows/runner-system-prune.yml](.github/workflows/runner-system-prune.yml)
- [components/execd/bootstrap.sh](components/execd/bootstrap.sh)
- [components/execd/configs/isolation.custom.toml](components/execd/configs/isolation.custom.toml)
- [components/execd/main.go](components/execd/main.go)
- [components/execd/main_test.go](components/execd/main_test.go)
- [components/execd/native/launcher.c](components/execd/native/launcher.c)
- [components/execd/pkg/ebpf/audit.go](components/execd/pkg/ebpf/audit.go)
- [components/execd/pkg/flag/flags.go](components/execd/pkg/flag/flags.go)
- [components/execd/pkg/flag/parser.go](components/execd/pkg/flag/parser.go)
- [components/execd/pkg/flag/parser_test.go](components/execd/pkg/flag/parser_test.go)
- [components/execd/pkg/isolation/config.go](components/execd/pkg/isolation/config.go)
- [components/execd/pkg/jupyter/execute/deadlock_repro_test.go](components/execd/pkg/jupyter/execute/deadlock_repro_test.go)
- [components/execd/pkg/jupyter/execute/execute.go](components/execd/pkg/jupyter/execute/execute.go)
- [components/execd/pkg/jupyter/execute/execute_test.go](components/execd/pkg/jupyter/execute/execute_test.go)
- [components/execd/pkg/jupyter/execute/types.go](components/execd/pkg/jupyter/execute/types.go)
- [components/execd/pkg/jupyter/execute/zz_generated.deepcopy.go](components/execd/pkg/jupyter/execute/zz_generated.deepcopy.go)
- [components/execd/pkg/lifecycle/config.go](components/execd/pkg/lifecycle/config.go)
- [components/execd/pkg/lifecycle/config_test.go](components/execd/pkg/lifecycle/config_test.go)
- [components/execd/pkg/lifecycle/process_windows.go](components/execd/pkg/lifecycle/process_windows.go)
- [components/execd/pkg/lifecycle/runner.go](components/execd/pkg/lifecycle/runner.go)
- [components/execd/pkg/lifecycle/runner_test.go](components/execd/pkg/lifecycle/runner_test.go)
- [components/execd/pkg/runtime/command.go](components/execd/pkg/runtime/command.go)
- [components/execd/pkg/runtime/command_cleanup_test.go](components/execd/pkg/runtime/command_cleanup_test.go)
- [components/execd/pkg/runtime/command_common.go](components/execd/pkg/runtime/command_common.go)
- [components/execd/pkg/runtime/command_credential_test.go](components/execd/pkg/runtime/command_credential_test.go)
- [components/execd/pkg/runtime/command_output_unix.go](components/execd/pkg/runtime/command_output_unix.go)
- [components/execd/pkg/runtime/command_output_unix_test.go](components/execd/pkg/runtime/command_output_unix_test.go)
- [components/execd/pkg/runtime/command_output_windows.go](components/execd/pkg/runtime/command_output_windows.go)
- [components/execd/pkg/runtime/command_signal_test.go](components/execd/pkg/runtime/command_signal_test.go)
- [components/execd/pkg/runtime/command_tail_bench_test.go](components/execd/pkg/runtime/command_tail_bench_test.go)
- [components/execd/pkg/runtime/command_test.go](components/execd/pkg/runtime/command_test.go)
- [components/execd/pkg/runtime/command_windows.go](components/execd/pkg/runtime/command_windows.go)
- [components/execd/pkg/runtime/exit_error.go](components/execd/pkg/runtime/exit_error.go)
- [components/execd/pkg/runtime/hardening_linux.go](components/execd/pkg/runtime/hardening_linux.go)
- [components/execd/pkg/runtime/hardening_linux_test.go](components/execd/pkg/runtime/hardening_linux_test.go)
- [components/execd/pkg/runtime/initmode_linux.go](components/execd/pkg/runtime/initmode_linux.go)
- [components/execd/pkg/runtime/initmode_linux_test.go](components/execd/pkg/runtime/initmode_linux_test.go)
- [components/execd/pkg/runtime/initmode_other.go](components/execd/pkg/runtime/initmode_other.go)
- [components/execd/pkg/runtime/isolated_session_initmode_linux_test.go](components/execd/pkg/runtime/isolated_session_initmode_linux_test.go)
- [components/execd/pkg/runtime/jupyter.go](components/execd/pkg/runtime/jupyter.go)
- [components/execd/pkg/runtime/jupyter_hooks_test.go](components/execd/pkg/runtime/jupyter_hooks_test.go)
- [components/execd/pkg/runtime/managed_command.go](components/execd/pkg/runtime/managed_command.go)
- [components/execd/pkg/runtime/shell_fallback_test.go](components/execd/pkg/runtime/shell_fallback_test.go)
- [components/execd/pkg/runtime/testhelpers_test.go](components/execd/pkg/runtime/testhelpers_test.go)
- [components/execd/pkg/web/controller/basic_test.go](components/execd/pkg/web/controller/basic_test.go)
- [components/execd/pkg/web/controller/command.go](components/execd/pkg/web/controller/command.go)
- [components/execd/pkg/web/controller/command_test.go](components/execd/pkg/web/controller/command_test.go)
- [components/execd/pkg/web/controller/sse_test.go](components/execd/pkg/web/controller/sse_test.go)
- [components/execd/tests/lifecycle.sh](components/execd/tests/lifecycle.sh)
- [components/execd/tests/mitm_ca_race.sh](components/execd/tests/mitm_ca_race.sh)
- [components/execd/tests/mitm_ca_smoke.sh](components/execd/tests/mitm_ca_smoke.sh)
- [components/execd/tests/mitm_ca_watch.sh](components/execd/tests/mitm_ca_watch.sh)
- [components/execd/tests/sigterm_forward.sh](components/execd/tests/sigterm_forward.sh)
- [components/execd/tests/smoke_api.py](components/execd/tests/smoke_api.py)
- [components/execd/tests/test_mitm_ca_jdk.py](components/execd/tests/test_mitm_ca_jdk.py)
- [oseps/0018-execd-as-sandbox-init.md](oseps/0018-execd-as-sandbox-init.md)
- [oseps/0020-sandbox-lifecycle-hooks.md](oseps/0020-sandbox-lifecycle-hooks.md)
- [scripts/execd-ebpf-smoke.sh](scripts/execd-ebpf-smoke.sh)
- [scripts/python-execd-hardening-e2e.sh](scripts/python-execd-hardening-e2e.sh)
- [scripts/python-k8s-execd-init-e2e.sh](scripts/python-k8s-execd-init-e2e.sh)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/server_stream_event_error.py](sdks/sandbox/python/src/opensandbox/api/execd/models/server_stream_event_error.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/lifecycle_hook.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/lifecycle_hook.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/periodic_lifecycle_hook.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/periodic_lifecycle_hook.py)
- [tests/python/tests/test_execd_hardening_e2e.py](tests/python/tests/test_execd_hardening_e2e.py)
- [tests/python/tests/test_execd_init_e2e.py](tests/python/tests/test_execd_init_e2e.py)
- [tests/python/tests/test_execd_k8s_restart_recycle_e2e.py](tests/python/tests/test_execd_k8s_restart_recycle_e2e.py)

</details>



The **execd** component is the primary Go-based execution daemon running inside OpenSandbox sandbox environments. It acts as the core in-sandbox agent bridging the OpenSandbox Server control plane and the operating system’s runtime layer within containers or VMs. Exposed over a configurable HTTP API (default port `44772`), `execd` facilitates interactive and non-interactive command execution, multi-language code interpretation, PTY session handling, filesystem operations, and internal telemetry [components/execd/main.go:58-204]().

With the introduction of **OSEP-0018**, `execd` can operate as the sandbox’s PID 1 init process, enabling hardened lifecycle management, proper orphan process reaping, and reliable signal forwarding to user workloads [oseps/0018-execd-as-sandbox-init.md:10-70](). It also implements the lifecycle hook APIs standardized by **OSEP-0020**, supporting sandbox lifecycle events such as `prePause`, `postResume`, `preTerminate`, and `periodic` cron jobs inside the sandbox [oseps/0020-sandbox-lifecycle-hooks.md:38-112]().

This page gives a high-level overview of `execd`’s architecture, bootstrap initialization, API surface, isolation capabilities, cross-platform design, and lifecycle integration. For detailed implementation and protocol specifics, please refer to the child pages:
- For web controller endpoints, SSE streaming protocols, replay buffers, and web models, see [execd Web Controllers & SSE Streaming](#4.1.1).
- For Bubblewrap isolation sessions, configuration, session-gate helpers, and hardening floors, see [Isolation Sessions & Hardening](#4.1.2).

---

## System Architecture & Code Mapping

`execd` is architected into distinct logical areas: an HTTP API server exposing REST endpoints for command, code, filesystem, PTY, and metrics; a runtime engine managing execution and isolation; and support for isolated session sandboxes. The following diagram maps these conceptual areas to their corresponding Go packages and types, facilitating code navigation and comprehension.

### Diagram: execd Logical Components to Code Entities

```mermaid
graph TD
    subgraph "APISurface"
        router["NewRouter(components/execd/pkg/web/router.go)"]
        codeCtrl["CodeInterpretingController(components/execd/pkg/web/controller/code.go)"]
        fsCtrl["FilesystemController(components/execd/pkg/web/controller/filesystem.go)"]
        ptyCtrl["PTYController(components/execd/pkg/web/controller/pty.go)"]
        metricCtrl["MetricController(components/execd/pkg/web/controller/metric.go)"]
        isolatedCtrl["IsolatedSessionController(components/execd/pkg/web/controller/isolated_session.go)"]
        
        router --> codeCtrl
        router --> fsCtrl
        router --> ptyCtrl
        router --> metricCtrl
        router --> isolatedCtrl
    end

    subgraph "RuntimeEngine"
        runtimeCtrl["Controller(components/execd/pkg/runtime/ctrl.go)"]
        runCommandLinux["runCommand(components/execd/pkg/runtime/command.go)"]
        runCommandWindows["runCommand(components/execd/pkg/runtime/command_windows.go)"]
        isolatedRunner["IsolatedRunner(components/execd/pkg/runtime/isolated_session.go)"]
        
        codeCtrl --> runtimeCtrl
        runtimeCtrl --> runCommandLinux
        runtimeCtrl --> runCommandWindows
        isolatedCtrl --> isolatedRunner
    end
```
Sources: [components/execd/main.go:177-191](), [components/execd/pkg/runtime/command.go:1-50](), [components/execd/pkg/runtime/isolated_session.go:113-144]()

---

## Bootstrap & Environment Setup

`execd` is usually launched via the `bootstrap.sh` shell script, a versatile initialization wrapper designed for sandbox containers or VMs. This script performs essential pre-launch setups to ensure a consistent, hardened runtime environment before `execd` itself starts.

### Bootstrap Responsibilities

- **MITM CA Injection:** The script ensures the MITM proxy CA certificate is injected into system and user certificate stores, including NSS databases used by browsers, enabling transparent TLS interception for the egress sidecar [components/execd/bootstrap.sh:1-60]().

- **Signal Forwarding:** `bootstrap.sh` traps termination (`TERM`) and interrupt (`INT`) signals and forwards them to both the `execd` daemon process and the user workloads it manages, ensuring graceful shutdown semantics [components/execd/bootstrap.sh:25-32]().

- **Watchdog & Lifecycle Status:** It implements a startup watchdog that kills `execd` if readiness confirmation fails within configured timeouts. This prevents hangs during sandbox initialization and supports lifecycle coordination [components/execd/bootstrap.sh:57-127]().

- **Config Detection & Init Mode:** The script detects lifecycle configuration files and honours the `EXECD_INIT` environment variable to invoke `execd` in init (PID 1) mode per OSEP-0018, handling special signal and process behaviours [components/execd/bootstrap.sh:180-214]().

### Diagram: Bootstrap Flow to Key Code Entities

```mermaid
graph TD
    bsScript["bootstrap.sh(components/execd/bootstrap.sh)"]
    execdBin["execd binary(components/execd/main.go)"]
    flagsInit["InitFlags parsing(components/execd/pkg/flag/parser.go)"]
    initMode["PrepareInitMode(components/execd/pkg/runtime/initmode_linux.go)"]

    bsScript --> execdBin
    execdBin --> flagsInit
    execdBin --> initMode
```
Sources: [components/execd/bootstrap.sh:1-217](), [components/execd/main.go:62-128]()

---

## API Surface & Functional Areas

The `execd` daemon launches an HTTP server exposing a RESTful API on a configurable port (default `44772`), documented externally through OpenAPI specs [docs/api/index.md:8]().

### Core API Responsibilities

- **Command Execution:** Run shell commands inside the sandbox with support for synchronous and streaming output [components/execd/main.go:58-204]().
- **Code Interpretation:** Multi-language code execute and interactive interpreters, backed by Jupyter-compatible kernels [components/execd/pkg/jupyter/execute/execute.go:15-31]().
- **Filesystem Operations:** Read/write/upload files, directory listings, and file metadata retrieval via dedicated worker processes [components/execd/main.go:63-69]().
- **PTY Sessions:** WebSocket-based interactive pseudo-terminal sessions.
- **Capability Queries:** Provide introspection APIs to enumerate sandbox and runtime capabilities [scripts/execd-ebpf-smoke.sh:115-121]().
- **Metrics & Telemetry:** Expose runtime metrics and stats for observability [components/execd/main.go:171-182]().

For detailed controller implementations, SSE communication protocols, replay buffers, and web model structures, see the child page [execd Web Controllers & SSE Streaming](#4.1.1).

Sources: [docs/api/index.md:8](), [components/execd/main.go:58-204](), [components/execd/pkg/jupyter/execute/execute.go:15-31](), [scripts/execd-ebpf-smoke.sh:115-121]()

---

## Isolation Sessions & Hardening

To provide per-execution process and filesystem isolation, `execd` integrates tightly with Bubblewrap (`bwrap`) namespaces. These isolated sessions encapsulate workload processes in minimal privileges and resource boundaries, with optional network namespace pinning and filesystem identity adjustments [components/execd/main.go:110-166]().

Key points:
- Uses native C helpers for privilege layering, minimal setuid gateways, and hardened exec/launch workflows [components/execd/main.go:141-166]().
- Supports probing capabilities dynamically to determine sandbox permissions [components/execd/main.go:110-116]().
- Implements eBPF auditing hooks (`exec`/`connect`/`privilege` events) via a specialized `execd-ebpf` variant [components/execd/main.go:102-108]().
- Provides a secure and portable isolation configuration model [components/execd/main.go:78-82]().

For comprehensive details on isolation session runtime, Bubblewrap integration, helpers, capability probing, and audit trail handling, see the child page [Isolation Sessions & Hardening](#4.1.2).

Sources: [components/execd/main.go:78-166]()

---

## execd as Sandbox Init (OSEP-0018) & Lifecycle Hooks (OSEP-0020)

When run with the `--init` flag or `EXECD_INIT=1`, `execd` takes over as the sandbox container’s PID 1 process [components/execd/main.go:120-128]().

### Init Mode Features

- **PID 1 Responsibilities:** Acts as the single reaper for orphaned child processes to prevent zombies [oseps/0018-execd-as-sandbox-init.md:10-46]().
- **Signal Forwarding:** Forwards external signals to the user entrypoint process group, ensuring orderly shutdown [oseps/0018-execd-as-sandbox-init.md:10-46]().
- **Privilege Hardening:** Applies a "pre-exec floor" with `opensandbox-launcher` and Landlock filesystem restrictions to protect the control plane from workload compromises [oseps/0018-execd-as-sandbox-init.md:10-46]().
- **eBPF Observation:** The `execd-ebpf` binary variant attaches Linux eBPF probes for runtime security auditing [scripts/execd-ebpf-smoke.sh:18-29]().
- **Lifecycle Hooks:** Implements lifecycle API endpoints supporting sandbox-level hooks for preload (`preStart`), pause (`prePause`), resume (`postResume`), termination (`preTerminate`), and periodic execution (`periodic` cron) as per OSEP-0020 [oseps/0020-sandbox-lifecycle-hooks.md:38-112]().

The lifecycle hook APIs enable safe, reliable in-sandbox state management during sandbox transitions, with configurable failure policies and timeouts [oseps/0018-execd-as-sandbox-init.md:10-70](), [oseps/0020-sandbox-lifecycle-hooks.md:38-112]().

Sources: [components/execd/main.go:120-128](), [oseps/0018-execd-as-sandbox-init.md:10-70](), [oseps/0020-sandbox-lifecycle-hooks.md:38-112](), [scripts/execd-ebpf-smoke.sh:18-29]()

---

## Cross-Platform Support & Configuration Flags

`execd` supports Linux and Windows platforms with consistent API semantics.

- **Linux:** Uses `managedProcess` wrapping `exec.Cmd` processes, supporting PID 1 init mode, Bubblewrap-based isolation, and POSIX signal mechanisms [components/execd/main.go:58-204]().
- **Windows:** Runs commands via Windows native terminals (`cmd.exe`, PowerShell). Lifecycle management includes Windows-specific command patterns and isolation behaviors for sandboxed workloads [components/execd/main.go:58-204]().

The daemon configuration is flag-driven, parsed in `components/execd/pkg/flag`, including HTTP listening port, access tokens, lifecycle config paths, isolation config, logging verbosity, and debugging toggles [components/execd/pkg/flag/parser.go:39-134]().

Sources: [components/execd/main.go:58-204](), [components/execd/pkg/flag/parser.go:39-134]()

---

## Summary Table: execd Key Functional Areas

| Area | Description | Code Path / Files | Child Page |
|---|---|---|---|
| API Surface | HTTP REST server handling commands, code, filesystem, PTYs | `components/execd/pkg/web/controller/*.go` | [execd Web Controllers & SSE Streaming](#4.1.1) |
| Isolation Sessions | Bubblewrap and hardening for per-execution sandboxing | `components/execd/pkg/runtime/isolated_session.go` | [Isolation Sessions & Hardening](#4.1.2) |
| Bootstrap & Init Mode | `bootstrap.sh`, signal forwarding, watchdog, MITM CA injection | `components/execd/bootstrap.sh` | — |
| Lifecycle Hooks (OSEP-0020) | Sandbox lifecycle API endpoints and hook execution | `components/execd/pkg/lifecycle/*.go` | — |
| Cross-Platform Exec & Runtime | Linux/Windows exec wrapper, signal management, reaper PID 1 | `components/execd/main.go` | — |

Sources: [components/execd/bootstrap.sh:1-217](), [components/execd/main.go:58-204]()

---

## References

- `bootstrap.sh` — shell initialization script driving `execd` start and environment setup [components/execd/bootstrap.sh:1-60]().  
- `execd` main and runtime packages — core process management, command exec, signal handling [components/execd/main.go:58-204]().  
- `pkg/web/controller` — HTTP API controllers for `execd` commands, PTYs, code interpreter, filesystem [components/execd/main.go:42-43]().  
- OSEP-0018 — `execd` as sandbox init mode design and implementation [oseps/0018-execd-as-sandbox-init.md:10-70]().  
- OSEP-0020 — sandbox lifecycle hook API specification and `execd` support [oseps/0020-sandbox-lifecycle-hooks.md:38-112]().  
- `execd-ebpf` smoke test script validating eBPF attachment for audit hooks [scripts/execd-ebpf-smoke.sh:16-29]().

Sources: [components/execd/main.go:42-204](), [components/execd/bootstrap.sh:1-60](), [oseps/0018-execd-as-sandbox-init.md:10-70](), [oseps/0020-sandbox-lifecycle-hooks.md:38-112](), [scripts/execd-ebpf-smoke.sh:16-29]()

---

# Page: execd Web Controllers & SSE Streaming

# execd Web Controllers & SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/PTY.md](components/execd/PTY.md)
- [components/execd/pkg/log/log.go](components/execd/pkg/log/log.go)
- [components/execd/pkg/runtime/bash_session.go](components/execd/pkg/runtime/bash_session.go)
- [components/execd/pkg/runtime/bash_session_test.go](components/execd/pkg/runtime/bash_session_test.go)
- [components/execd/pkg/runtime/bash_session_windows.go](components/execd/pkg/runtime/bash_session_windows.go)
- [components/execd/pkg/runtime/command_status.go](components/execd/pkg/runtime/command_status.go)
- [components/execd/pkg/runtime/command_status_test.go](components/execd/pkg/runtime/command_status_test.go)
- [components/execd/pkg/runtime/context.go](components/execd/pkg/runtime/context.go)
- [components/execd/pkg/runtime/context_test.go](components/execd/pkg/runtime/context_test.go)
- [components/execd/pkg/runtime/ctrl.go](components/execd/pkg/runtime/ctrl.go)
- [components/execd/pkg/runtime/interrupt.go](components/execd/pkg/runtime/interrupt.go)
- [components/execd/pkg/runtime/interrupt_windows.go](components/execd/pkg/runtime/interrupt_windows.go)
- [components/execd/pkg/runtime/isolated_background.go](components/execd/pkg/runtime/isolated_background.go)
- [components/execd/pkg/runtime/isolated_background_test.go](components/execd/pkg/runtime/isolated_background_test.go)
- [components/execd/pkg/runtime/isolated_session_interrupt_test.go](components/execd/pkg/runtime/isolated_session_interrupt_test.go)
- [components/execd/pkg/runtime/output_lines.go](components/execd/pkg/runtime/output_lines.go)
- [components/execd/pkg/runtime/output_lines_test.go](components/execd/pkg/runtime/output_lines_test.go)
- [components/execd/pkg/runtime/pty_session.go](components/execd/pkg/runtime/pty_session.go)
- [components/execd/pkg/runtime/pty_session_test.go](components/execd/pkg/runtime/pty_session_test.go)
- [components/execd/pkg/runtime/pty_session_windows.go](components/execd/pkg/runtime/pty_session_windows.go)
- [components/execd/pkg/runtime/replay_buffer.go](components/execd/pkg/runtime/replay_buffer.go)
- [components/execd/pkg/runtime/replay_buffer_test.go](components/execd/pkg/runtime/replay_buffer_test.go)
- [components/execd/pkg/runtime/types.go](components/execd/pkg/runtime/types.go)
- [components/execd/pkg/runtime/workingdir.go](components/execd/pkg/runtime/workingdir.go)
- [components/execd/pkg/runtime/workingdir_test.go](components/execd/pkg/runtime/workingdir_test.go)
- [components/execd/pkg/web/controller/codeinterpreting.go](components/execd/pkg/web/controller/codeinterpreting.go)
- [components/execd/pkg/web/controller/codeinterpreting_session_env_test.go](components/execd/pkg/web/controller/codeinterpreting_session_env_test.go)
- [components/execd/pkg/web/controller/codeinterpreting_test.go](components/execd/pkg/web/controller/codeinterpreting_test.go)
- [components/execd/pkg/web/controller/file_owner_other.go](components/execd/pkg/web/controller/file_owner_other.go)
- [components/execd/pkg/web/controller/file_owner_unix.go](components/execd/pkg/web/controller/file_owner_unix.go)
- [components/execd/pkg/web/controller/filesystem.go](components/execd/pkg/web/controller/filesystem.go)
- [components/execd/pkg/web/controller/filesystem_created_at_linux_test.go](components/execd/pkg/web/controller/filesystem_created_at_linux_test.go)
- [components/execd/pkg/web/controller/filesystem_download.go](components/execd/pkg/web/controller/filesystem_download.go)
- [components/execd/pkg/web/controller/filesystem_test.go](components/execd/pkg/web/controller/filesystem_test.go)
- [components/execd/pkg/web/controller/filesystem_upload.go](components/execd/pkg/web/controller/filesystem_upload.go)
- [components/execd/pkg/web/controller/filesystem_upload_atomic_test.go](components/execd/pkg/web/controller/filesystem_upload_atomic_test.go)
- [components/execd/pkg/web/controller/filesystem_windows.go](components/execd/pkg/web/controller/filesystem_windows.go)
- [components/execd/pkg/web/controller/isolated_session_controller_test.go](components/execd/pkg/web/controller/isolated_session_controller_test.go)
- [components/execd/pkg/web/controller/isolated_session_files.go](components/execd/pkg/web/controller/isolated_session_files.go)
- [components/execd/pkg/web/controller/metric_test.go](components/execd/pkg/web/controller/metric_test.go)
- [components/execd/pkg/web/controller/pty_controller.go](components/execd/pkg/web/controller/pty_controller.go)
- [components/execd/pkg/web/controller/pty_ws.go](components/execd/pkg/web/controller/pty_ws.go)
- [components/execd/pkg/web/controller/pty_ws_test.go](components/execd/pkg/web/controller/pty_ws_test.go)
- [components/execd/pkg/web/controller/sse.go](components/execd/pkg/web/controller/sse.go)
- [components/execd/pkg/web/controller/syscall_linux.go](components/execd/pkg/web/controller/syscall_linux.go)
- [components/execd/pkg/web/controller/syscall_others.go](components/execd/pkg/web/controller/syscall_others.go)
- [components/execd/pkg/web/controller/utils.go](components/execd/pkg/web/controller/utils.go)
- [components/execd/pkg/web/controller/utils_test.go](components/execd/pkg/web/controller/utils_test.go)
- [components/execd/pkg/web/controller/utils_windows.go](components/execd/pkg/web/controller/utils_windows.go)
- [components/execd/pkg/web/model/codeinterpreting.go](components/execd/pkg/web/model/codeinterpreting.go)
- [components/execd/pkg/web/model/codeinterpreting_test.go](components/execd/pkg/web/model/codeinterpreting_test.go)
- [components/execd/pkg/web/model/command.go](components/execd/pkg/web/model/command.go)
- [components/execd/pkg/web/model/pty.go](components/execd/pkg/web/model/pty.go)
- [components/execd/pkg/web/model/pty_ws.go](components/execd/pkg/web/model/pty_ws.go)
- [components/execd/pkg/web/model/session.go](components/execd/pkg/web/model/session.go)
- [components/execd/pkg/web/router.go](components/execd/pkg/web/router.go)
- [docs/architecture/data-plane/execd.md](docs/architecture/data-plane/execd.md)
- [docs/reference/code-interpreter-image-migration.md](docs/reference/code-interpreter-image-migration.md)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_in_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_in_session.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_logs.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_logs.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_status.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_status.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/run_in_isolated_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/run_in_isolated_session.py)

</details>



This page details the inner workings of the `execd` daemon’s Gin-based HTTP server within OpenSandbox [components/execd/pkg/web/router.go:43-61](). It explains how it manages code execution, shell command execution, interactive PTY session WebSocket handling, and filesystem operations inside sandbox containers [components/execd/pkg/web/router.go:65-138](). It also covers the Server-Sent Events (SSE) streaming protocol used for real-time output, replay buffer mechanics for PTY sessions, and the related data models exposed through the web API [components/execd/pkg/web/controller/pty_ws.go:71-178](), [components/execd/pkg/web/controller/codeinterpreting.go:108-185]().

---

## Overview of Web Controllers

The `execd` HTTP server is organized into multiple Gin-based controllers, each exposing REST or WebSocket interfaces that map client operations into sandbox runtime commands and state management [components/execd/pkg/web/router.go:43-61](). Controllers are implemented across several key packages and files:

- **`CodeInterpretingController`**  
  Manages language-specific code execution contexts, integrates with Jupyter kernels, runs code with SSE streaming, and manages background shell commands and bash sessions [components/execd/pkg/web/controller/codeinterpreting.go:43-188]().
  
- **Command Handlers**  
  Extends `CodeInterpretingController` to handle foreground and background shell commands, status lookups, and tailing of background command output [components/execd/pkg/web/controller/command.go:32-179]().

- **`FilesystemController` / Utils**  
  Manages file metadata queries, uploads, downloads, file system modifications, and directory listings, including permission, ownership, renaming, and platform-specific adjustments [components/execd/pkg/web/controller/utils.go:35-260](), [components/execd/pkg/web/controller/filesystem_download.go:32-125]().

- **PTY WebSocket Handler `PTYSessionWebSocket`**  
  Manages interactive terminal sessions over WebSocket including session lookup and locking, output replay and live streaming, stdin dispatch, signal forwarding, and client session takeover with locking semantics [components/execd/pkg/web/controller/pty_ws.go:71-178]().

All controllers share a basic infrastructure for JSON binding, uniform error responses, SSE streaming setup, and telemetry instrumentation [components/execd/pkg/web/controller/codeinterpreting.go:73-82]().

### Controller Responsibility Summary

| Controller / Handler           | Responsibility                                                                 | Location                                        |
|-------------------------------|---------------------------------------------------------------------------------|------------------------------------------------|
| `CodeInterpretingController`  | Code execution contexts, code run with SSE streaming, context lifecycle         | [components/execd/pkg/web/controller/codeinterpreting.go:43-188]() |
| Command Handlers              | Shell command execution APIs, status monitoring, background command output       | [components/execd/pkg/web/controller/command.go:32-179]() |
| `FilesystemController`         | File and directory CRUD, permissions, ownership, rename, directory listing      | [components/execd/pkg/web/controller/utils.go:35-260]() |
| `PTYSessionWebSocket`          | Terminal PTY interactive sessions over WS: locking, output replay, streaming, takeover | [components/execd/pkg/web/controller/pty_ws.go:71-178]() |

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:43-188]()  
- [components/execd/pkg/web/controller/command.go:32-179]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/web/controller/utils.go:35-260]()  
- [components/execd/pkg/web/router.go:43-61]()

---

## Server-Sent Events (SSE) Streaming Protocol

The `execd` server employs Server-Sent Events (SSE) for streaming real-time outputs from code execution and commands to clients over HTTP connections. SSE uses the `text/event-stream` MIME type to carry ordered event data that can be incrementally received and displayed by clients, ensuring low-latency and flow-controlled output delivery.

### Implementation Highlights

- **Lazy Response Headers:**  
  The `Content-Type: text/event-stream` header for SSE responses is sent lazily only on the first event frame dispatch. This delays commitment of SSE headers until actual output occurs, allowing synchronous JSON error messages to be sent before any event data [components/execd/pkg/web/controller/codeinterpreting.go:170-182]().

- **Structured Event Hooks:**  
  The streaming hooks associate code execution hooks such as `OnExecuteStdout`, `OnExecuteResult`, `OnExecuteError`, and `OnExecuteComplete` with the HTTP streaming context [components/execd/pkg/web/controller/codeinterpreting.go:143-168](). These hooks serialize different event types—stdout, stderr, execution results, errors—into JSON-encoded SSE messages following the SSE event conventions.

- **Concurrency Safety:**  
  Writes to the SSE HTTP response stream are protected to ensure atomic and race-free writes, critical for ordered binary/text event delivery from concurrent goroutines [components/execd/pkg/web/controller/command.go:53-126]().

### SSE Streaming Flow for Code Execution

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant WebController as "CodeInterpretingController"
    participant RuntimeCtrl as "runtime.Controller"
    participant JupyterSrv as "Jupyter Kernel"

    Client->>WebController: "POST /code (RunCodeRequest)"
    WebController->>RuntimeCtrl: "Execute(request with SSE hooks)"
    RuntimeCtrl->>JupyterSrv: "ExecuteCodeStream()"
    JupyterSrv-->>RuntimeCtrl: "Streaming output events"
    RuntimeCtrl->>WebController: "Invoke OnExecuteStdout / OnExecuteResult / OnExecuteError"
    WebController->>Client: "SSE text/event-stream frames (stdout, stderr, errors)"
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:108-185]()  
- [components/execd/pkg/web/controller/command.go:32-126]()

---

## Code Interpretation & Jupyter Integration

`execd` integrates tightly with a Jupyter server backend to support multi-language code execution contexts, enabling persistent kernel-backed sessions and seamless streaming execution [components/execd/pkg/runtime/context.go:36-62]().

### Lifecycle of Code Context & Execution

- **Context Creation:**  
  Clients create a persistent code execution context by sending `POST /code/context`. The server establishes a Jupyter kernel session internally and maps the session ID for future references [components/execd/pkg/web/controller/codeinterpreting.go:73-102]().

- **Code Execution:**  
  Execution requests are sent to `POST /code` with the snippet and context ID. The server utilizes SSE streaming to send back incremental stdout, stderr, and eventual execution status [components/execd/pkg/web/controller/codeinterpreting.go:108-185]().

- **Interrupt:**  
  Code execution can be interrupted via a DELETE or interrupt command endpoint, hooking into the runtime controller's interrupt method [components/execd/pkg/web/controller/codeinterpreting.go:104-106]().

### Jupyter Execution Data Flow Diagram

```mermaid
graph TD
  subgraph WebControllerLayer
    CIRC["CodeInterpretingController.RunCode()"] --> RUN["codeRunner.Execute()"]
  end

  subgraph RuntimeLayer
    RUN --> JUP["Controller.Execute()"]
    JUP --> EXEC["jupyter.Client.ExecuteCodeStream()"]
  end

  subgraph JupyterKernel
    EXEC -- "ZeroMQ/WebSocket" --> KERNEL["JupyterKernel"]
    KERNEL -- "Execution Results" --> EXEC
  end

  EXEC --> DISPATCH["dispatchExecutionResultHooks()"]
  DISPATCH --> HOOKS["OnExecuteStdout / OnExecuteResult"]
  HOOKS -- "SSE Frame Write" --> CLIENT["Client SSE Stream"]
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:73-185]()  
- [components/execd/pkg/runtime/context.go:36-62]()

---

## Interactive PTY and WebSocket Shell Sessions

Interactive terminal sessions inside sandboxes are exposed by `execd` over a WebSocket at `GET /pty/:sessionId/ws`. This enables live terminal interaction in PTY or pipe modes, with support for output replay and session takeover [components/execd/pkg/web/controller/pty_ws.go:71-94]().

### PTY Session Abstraction

- **`PTYSession` Interface:**  
  This interface represents an interactive PTY or pipe-mode shell process, providing exclusive WebSocket locking, output replay buffers, stdin writing, signal dispatching, and PTY window resizing [components/execd/pkg/runtime/pty_session.go:41-60]().

- **Replay Buffer:**  
  A replay buffer accumulates all stdout/stderr output so disconnected clients can receive past outputs on reconnect. This is achieved through `AttachOutputWithSnapshot` which atomically captures the buffer and attaches live output pipes [components/execd/pkg/runtime/pty_session.go:56,98-99]().

- **WebSocket Locking & Takeover:**  
  Only one WebSocket client can hold the exclusive lock at a time via `LockWS()`. Takeover requests gracefully evict current holders using eviction handlers, enabling session continuity through reconnection with output replay [components/execd/pkg/runtime/pty_session.go:132-190]().

### WebSocket Handler Protocol for PTY Sessions

The `PTYSessionWebSocket` function implements the endpoint handler:

1. **Session Lookup:**  
   Obtains the `ptySession` instance by ID, returning HTTP 404 if not found [components/execd/pkg/web/controller/pty_ws.go:82-90]().

2. **Exclusive Lock Attempt:**  
   Tries to acquire the exclusive WebSocket lock (`LockWS()`). Rejects concurrent clients with HTTP 409 unless a takeover is requested via `?takeover=1` [components/execd/pkg/web/controller/pty_ws.go:102-110]().

3. **Upgrade to WebSocket:**  
   Performs the HTTP-to-WebSocket upgrade handshake. Takeover eviction happens only after successful handshake [components/execd/pkg/web/controller/pty_ws.go:114-132]().

4. **Start Shell Process:**  
   If the shell is not already running in the session, start it in PTY or pipe mode [components/execd/pkg/web/controller/pty_ws.go:140-154]().

5. **Attach Output & Replay:**  
   Atomically snapshot replay buffer and attach live output readers, sending a replay frame if output is available [components/execd/pkg/web/controller/pty_ws.go:159]().

6. **Run Event Loops:**  
   Launch ping pumps, output pumps, and read loop for client-to-server input routing. Register eviction handlers for graceful client disconnection and takeover support [components/execd/pkg/web/controller/pty_ws.go:168-178]().

### PTY WebSocket Handler Flow

```mermaid
sequenceDiagram
    participant Client as "WebSocketClient"
    participant PTY_WS as "PTYSessionWebSocket"
    participant PTY_Session as "ptySession"
    participant Shell as "ShellProcess"

    Client->>PTY_WS: "GET /pty/:sessionId/ws?pty=1"
    PTY_WS->>PTY_Session: "LockWS()"
    PTY_Session-->>PTY_WS: "Lock granted (or takeover)"
    PTY_WS->>PTY_Session: "StartPTY()"
    PTY_Session->>Shell: "exec shell with PTY"
    PTY_WS->>PTY_Session: "AttachOutputWithSnapshot(since)"
    PTY_Session-->>PTY_WS: "replayBuffer snapshot + stdout/stderr readers"
    PTY_WS->>Client: "BinReplay frame (output catch-up)"
    
    par Live Output Stream
        Shell->>PTY_Session: "stdout/stderr data"
        PTY_Session->>PTY_WS: "forward data frames"
        PTY_WS->>Client: "BinStdout/BinStderr WebSocket frames"
    and Client Input Stream
        Client->>PTY_WS: "BinStdin frames"
        PTY_WS->>PTY_Session: "WriteStdin()"
        PTY_Session->>Shell: "stdin pipe writes"
    end
```

Sources:  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60](), [components/execd/pkg/runtime/pty_session.go:76-118]()  

---

## Filesystem Operations Web Controller

Filesystem utilities in `execd` expose API support for file metadata retrieval, file and directory manipulations, and permissions/ownership changes inside the sandbox environment [components/execd/pkg/web/controller/utils.go:35-260](), [components/execd/pkg/web/controller/filesystem_download.go:32-125]().

### Capabilities

- **Metadata Retrieval:**  
  `buildFileInfo` inspects path information and system stat data to return fields like type (file, directory, symlink), size, timestamps (modification, creation), and permissions including owner/group names resolved by user/group lookup [components/execd/pkg/web/controller/utils.go:232-259]().

- **File & Directory Manipulation:**  
  Operations include deletion (`DeleteFile`), renaming (`RenameFile`), chmod-style permission application (`ChmodFile`), ownership setting (`SetFileOwnership`), and recursive directory creation with ownership applied to newly created folders only via `MkdirAllWithOwnership` [components/execd/pkg/web/controller/utils.go:35-216]().

- **Cross-Platform:**  
  Unix-based user and group lookup through `os/user` APIs with fallbacks and null ops on Windows variants [components/execd/pkg/web/controller/utils.go:79-113]().

Sources:  
- [components/execd/pkg/web/controller/utils.go:35-260]()  
- [components/execd/pkg/web/controller/filesystem_download.go:32-125]()

---

## Summary Diagrams Bridging Concepts to Code Entities

### Natural Language Space to Code Entity Space for execd Web Controllers

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL1["Code Execution (multi-language)"]
        NL2["Shell Commands (bash sessions)"]
        NL3["Interactive Terminal (PTY WebSocket)"]
        NL4["Filesystem Operations (CRUD)"]
    end

    subgraph CodeEntitySpace
        C1["CodeInterpretingController"]
        C2["runtime.Controller"]
        C3["PTYSessionWebSocket"]
        C4["ptySession"]
        C5["FilesystemController"]
    end

    NL1 --> C1
    NL2 --> C1
    NL1 --> C2
    NL2 --> C2
    NL3 --> C3
    C3 --> C4
    NL4 --> C5
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:43-188]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60]()  
- [components/execd/pkg/web/controller/utils.go:35-260]()

---

### Streaming Protocols to execd Code Entities

```mermaid
graph LR
    subgraph StreamingProtocols
        SSE["Server-Sent Events (SSE)"]
        WS["WebSocket (PTY Terminal)"]
    end

    subgraph CodeEntities
        CI["CodeInterpretingController"]
        PTYWS["PTYSessionWebSocket"]
        PS["ptySession"]
    end

    SSE --> CI
    WS --> PTYWS
    PTYWS --> PS
    PS --> PTYWS
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:108-188]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60]()

---

# Page: Isolation Sessions & Hardening

# Isolation Sessions & Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/pkg/isolation/bwrap.go](components/execd/pkg/isolation/bwrap.go)
- [components/execd/pkg/isolation/bwrap_test.go](components/execd/pkg/isolation/bwrap_test.go)
- [components/execd/pkg/isolation/confined_view.go](components/execd/pkg/isolation/confined_view.go)
- [components/execd/pkg/isolation/confined_view_test.go](components/execd/pkg/isolation/confined_view_test.go)
- [components/execd/pkg/isolation/isolator.go](components/execd/pkg/isolation/isolator.go)
- [components/execd/pkg/isolation/merged_view.go](components/execd/pkg/isolation/merged_view.go)
- [components/execd/pkg/isolation/merged_view_linux_test.go](components/execd/pkg/isolation/merged_view_linux_test.go)
- [components/execd/pkg/isolation/merged_view_router.go](components/execd/pkg/isolation/merged_view_router.go)
- [components/execd/pkg/isolation/merged_view_router_test.go](components/execd/pkg/isolation/merged_view_router_test.go)
- [components/execd/pkg/isolation/merged_view_test.go](components/execd/pkg/isolation/merged_view_test.go)
- [components/execd/pkg/isolation/upper.go](components/execd/pkg/isolation/upper.go)
- [components/execd/pkg/isolation/upper_test.go](components/execd/pkg/isolation/upper_test.go)
- [components/execd/pkg/isolation/whiteout_linux.go](components/execd/pkg/isolation/whiteout_linux.go)
- [components/execd/pkg/isolation/whiteout_other.go](components/execd/pkg/isolation/whiteout_other.go)
- [components/execd/pkg/runtime/bwrap_test/bwrap_single_overlay_files_test.go](components/execd/pkg/runtime/bwrap_test/bwrap_single_overlay_files_test.go)
- [components/execd/pkg/runtime/bwrap_test/bwrap_tmp_files_test.go](components/execd/pkg/runtime/bwrap_test/bwrap_tmp_files_test.go)
- [components/execd/pkg/runtime/isolated_session.go](components/execd/pkg/runtime/isolated_session.go)
- [components/execd/pkg/runtime/isolated_session_binds_view_test.go](components/execd/pkg/runtime/isolated_session_binds_view_test.go)
- [components/execd/pkg/runtime/isolated_session_ctrl.go](components/execd/pkg/runtime/isolated_session_ctrl.go)
- [components/execd/pkg/runtime/isolated_session_overlays_test.go](components/execd/pkg/runtime/isolated_session_overlays_test.go)
- [components/execd/pkg/runtime/isolated_session_test.go](components/execd/pkg/runtime/isolated_session_test.go)
- [components/execd/pkg/web/controller/isolated_session.go](components/execd/pkg/web/controller/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session.go](components/execd/pkg/web/model/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session_test.go](components/execd/pkg/web/model/isolated_session_test.go)
- [docs/guides/isolation-sessions.md](docs/guides/isolation-sessions.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs)
- [sdks/sandbox/javascript/src/api/execd.ts](sdks/sandbox/javascript/src/api/execd.ts)
- [sdks/sandbox/javascript/src/models/isolated.ts](sdks/sandbox/javascript/src/models/isolated.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/create_isolated_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/create_isolated_session.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/delete_sandbox_network_policy_rules.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/delete_sandbox_network_policy_rules.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/get_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/get_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/patch_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/patch_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/replace_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/replace_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/models/isolated.py](sdks/sandbox/python/src/opensandbox/models/isolated.py)
- [server/opensandbox_server/api/network_policy.py](server/opensandbox_server/api/network_policy.py)
- [specs/execd-api.yaml](specs/execd-api.yaml)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for Bubblewrap-based per-execution isolation within the OpenSandbox execution daemon (`execd`). It covers the `IsolatedRunner` and `isolatedSession` runtime architecture, isolation configuration and namespace construction, native session-gate/launcher helpers, capability probing mechanisms, the server-path hardening floor (OSEP-0018), userspace merged views (`MergedView`), and eBPF audit logging on Linux platforms.

Sources:
- `docs/guides/isolation-sessions.md:8-34` [docs/guides/isolation-sessions.md:8-34]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:44-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:44-71]()

---

## 1. Isolated Session Runtime & Data Structures

`execd` implements lightweight, sub-container process isolation by spawning long-lived shells wrapped in Linux namespaces via Bubblewrap (`bwrap`). The core control plane structures are managed via `IsolatedRunner`, `isolatedSession`, `UpperManager`, and `MergedView`.

- `UpperManager` manages upper directories for overlay workspaces with a durable cleanup registry (`components/execd/pkg/isolation/upper.go:37-88`) [components/execd/pkg/isolation/upper.go:37-88]().
- `isolatedSession` (`components/execd/pkg/runtime/isolated_session.go:115-150`) [components/execd/pkg/runtime/isolated_session.go:115-150]() represents each concurrent isolated session, serializing concurrent runs via `runMu`, protecting filesystem operations via `operationMu`, and preserving workload identities for namespace cleanup (`components/execd/pkg/runtime/isolated_session_ctrl.go:52-71`) [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]().
- `MergedView` (`components/execd/pkg/isolation/merged_view.go:31-48`) [components/execd/pkg/isolation/merged_view.go:31-48]() provides a userspace overlay filesystem view where reads check the upper layer first and fall back to the lower layer, while writes always go to the upper layer.

### Architecture Diagram: Isolation Session Control Architecture

```mermaid
graph TD
    ControllerCreate["IsolatedSessionController.Create"] --> IsolatedRunner["IsolatedRunner"]
    IsolatedRunner --> IsolatedSession["newIsolatedSession"]
    IsolatedSession --> WrapWithLifecycle["bwrapImpl.WrapWithLifecycle"]
    WrapWithLifecycle --> BwrapLifecycle["bwrapLifecycle"]
    BwrapLifecycle --> SessionGate["session-gate.c"]
```

Sources:
- `components/execd/pkg/isolation/upper.go:37-88` [components/execd/pkg/isolation/upper.go:37-88]()
- `components/execd/pkg/runtime/isolated_session.go:115-188` [components/execd/pkg/runtime/isolated_session.go:115-188]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-104` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-104]()
- `components/execd/pkg/isolation/merged_view.go:31-60` [components/execd/pkg/isolation/merged_view.go:31-60]()

---

## 2. Isolation Configuration & Namespace Construction

Isolation namespaces and mount configurations are set up by composing a Bubblewrap (`bwrap`) command line constructed by `buildArgvWithLifecycle` in `components/execd/pkg/isolation/bwrap.go` (lines 45–184) [components/execd/pkg/isolation/bwrap.go:45-184]().

Bubblewrap arguments unshare kernel namespaces as specified via `bwrapNamespaceSegment`: PID, UTS, IPC, user/userns, cgroup, and optionally network namespaces (`components/execd/pkg/isolation/bwrap.go:186-215`) [components/execd/pkg/isolation/bwrap.go:186-215](). The root filesystem is bound read-only (`--ro-bind / /`). An ephemeral or persistent overlay filesystem is constructed via overlay mounts representing workspace, root overlay, and additional overlays (`components/execd/pkg/isolation/bwrap.go:58-88`) [components/execd/pkg/isolation/bwrap.go:58-88]().

Other mounts include:
- `/tmp` tmpfs or host-backed bind mount (`components/execd/pkg/isolation/bwrap.go:66-72`) [components/execd/pkg/isolation/bwrap.go:66-72]()
- Explicit writable bind mounts from `ExtraWritable` and user-supplied `Binds` (`components/execd/pkg/isolation/bwrap.go:90-105`) [components/execd/pkg/isolation/bwrap.go:90-105]()
- Protected mounts of `/run`, `/dev`, and `/proc` (`components/execd/pkg/isolation/bwrap.go:119`) [components/execd/pkg/isolation/bwrap.go:119]()

The native `session-gate` helper binary is injected via file descriptors (`--block-fd` and `--json-status-fd`) to enforce a fail-closed barrier before the isolated workload starts (`components/execd/pkg/isolation/bwrap.go:135-141`) [components/execd/pkg/isolation/bwrap.go:135-141]().

### Namespace Construction Data Flow

```mermaid
graph TD
    Start["IsolatedSessionOptions"] --> Validate["validateWrapOptions"]
    Validate --> BuildArgv["buildArgvWithLifecycle"]
    BuildArgv --> NamespaceArgs["bwrapNamespaceSegment"]
    NamespaceArgs --> RootMounts["Read-only root, /tmp, overlay workspace, binds"]
    RootMounts --> GateInjection["Inject session-gate lifecycle helper"]
    GateInjection --> ExecBwrap["Exec bwrap process with argv"]
```

Sources:
- `components/execd/pkg/runtime/isolated_session.go:48-64` [components/execd/pkg/runtime/isolated_session.go:48-64]()
- `components/execd/pkg/isolation/bwrap.go:45-217` [components/execd/pkg/isolation/bwrap.go:45-217]()

---

## 3. Native Helpers & Session Gate (`session-gate.c`)

To ensure a robust, fail-closed authorization boundary before running untrusted code inside the namespace, `execd` uses a native C helper called `session-gate` (`components/execd/native/session-gate.c`) [components/execd/native/session-gate.c:1-119]().

A `SOCK_SEQPACKET` UNIX socket pair is established between `execd` (the controller) and the `session-gate` to perform handshake synchronization (`components/execd/pkg/isolation/lifecycle_linux.go:223-248`) [components/execd/pkg/isolation/lifecycle_linux.go:223-248]().

### Session Gate Handshake Protocol

```mermaid
sequenceDiagram
    participant Execd as "execd (bwrapLifecycle)"
    participant Bwrap as "bubblewrap process"
    participant Gate as "session-gate.c"

    Execd->>Bwrap: "Fork bwrap with inherited gate FD"
    Bwrap->>Gate: "Exec via /proc/self/fd/gateExecFD"
    Gate->>Execd: "Send OPENSANDBOX_SESSION_WAITING_V1"
    Execd->>Execd: "Authenticate via SCM_CREDENTIALS, validate PID and NetNS"
    Execd->>Gate: "Send OPENSANDBOX_SESSION_READY_V1"
    Gate->>Gate: "Close control and exec FDs"
    Gate->>Gate: "execvp(target shell/command)"
```

The gate helper parses the received file descriptors, closes non-needed leaks, validates socket correctness, and waits for explicit "READY" confirmation from `execd` before proceeding to execute the shell or command with credentials applied.

Sources:
- `components/execd/native/session-gate.c:1-120` [components/execd/native/session-gate.c:1-119]()
- `components/execd/pkg/isolation/lifecycle_linux.go:208-248` [components/execd/pkg/isolation/lifecycle_linux.go:208-248]()

---

## 4. Capability Probing, Hardening Floor & Execd Init (OSEP-0018)

Before starting isolated sessions, `execd` probes runtime capabilities and installation details using `NewBwrap` or `NewBwrapWithProbe` (`components/execd/pkg/isolation/bwrap_linux.go:80-110`) [components/execd/pkg/isolation/bwrap_linux.go:80-110](). The `Capabilities` structure reports if essential features are available, e.g., `setpriv`, `userns`, and profiles (`components/execd/pkg/isolation/bwrap_linux.go:120-145`) [components/execd/pkg/isolation/bwrap_linux.go:120-145]().

In accordance with OSEP-0018, `execd` acts as an init-like daemon or runner inside the container boundary, handling process management, signal forwarding, namespace encapsulation, and eBPF audit instrumentation when configured.

Sources:
- `components/execd/pkg/isolation/bwrap_linux.go:80-145` [components/execd/pkg/isolation/bwrap_linux.go:80-145]()

---

## Natural Language to Code Entities for Isolation Sessions

```mermaid
graph TD
    Controller["IsolatedSessionController"] --> Runner["IsolatedRunner"]
    Runner --> Isolator["bwrapImpl"]
    Isolator --> Upper["UpperManager"]
    Isolator --> MView["MergedView"]
    Isolator --> Lifecycle["bwrapLifecycle"]
    Lifecycle --> Gate["session-gate.c"]
```

Sources:
- `components/execd/pkg/web/controller/isolated_session.go:48-60` [components/execd/pkg/web/controller/isolated_session.go:48-60]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]()
- `components/execd/pkg/isolation/bwrap_linux.go:80-172` [components/execd/pkg/isolation/bwrap_linux.go:80-172]()
- `components/execd/pkg/isolation/upper.go:37-45` [components/execd/pkg/isolation/upper.go:37-45]()
- `components/execd/pkg/isolation/merged_view.go:31-48` [components/execd/pkg/isolation/merged_view.go:31-48]()

---

## Data Model Cross-References (Go SDK & Model Layer)

| Feature | Go SDK Type | Execd Go Type(s) | API JSON Model |
|---------|-------------|------------------|----------------|
| Isolation Profile | `opensandbox.IsolatedSessionOptions` | `runtime.IsolatedSessionOptions` | JSON `profile` string |
| Workspace Overlays | `IsolatedWorkspaceSpec`, `IsolatedOverlaySpec` | `runtime.IsolatedOverlayOptions` | JSON array overlays, workspace |
| Bind Mounts | `BindMount` | `isolation.BindMount` | JSON binds array |
| Capabilities | `IsolatedCapabilities` | `isolation.Capabilities` | GET /isolated/capabilities response |

Sources:
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]()
- `components/execd/pkg/web/model/isolated_session.go:34-73` [components/execd/pkg/web/model/isolated_session.go:34-73]()

---

## References

- `components/execd/pkg/runtime/isolated_session_ctrl.go` for session control implementation [components/execd/pkg/runtime/isolated_session_ctrl.go:1-100]()
- `components/execd/pkg/isolation/bwrap.go` for bubblewrap argument logic [components/execd/pkg/isolation/bwrap.go:1-100]()
- `components/execd/pkg/isolation/upper.go` for overlay upper manager [components/execd/pkg/isolation/upper.go:1-100]()
- `components/execd/pkg/isolation/merged_view.go` for userspace overlay merged view [components/execd/pkg/isolation/merged_view.go:1-100]()
- `components/execd/native/session-gate.c` for native session gate helper code [components/execd/native/session-gate.c:1-100]()

---

# Page: Egress Sidecar

# Egress Sidecar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/egress-test.yml](.github/workflows/egress-test.yml)
- [components/egress/README.md](components/egress/README.md)
- [components/egress/docs/mitmproxy-transparent.md](components/egress/docs/mitmproxy-transparent.md)
- [components/egress/fastsandbox.go](components/egress/fastsandbox.go)
- [components/egress/fastsandbox_actions.go](components/egress/fastsandbox_actions.go)
- [components/egress/fastsandbox_owner.go](components/egress/fastsandbox_owner.go)
- [components/egress/fastsandbox_policy.go](components/egress/fastsandbox_policy.go)
- [components/egress/fastsandbox_policy_persist.go](components/egress/fastsandbox_policy_persist.go)
- [components/egress/fastsandbox_policy_snapshot.go](components/egress/fastsandbox_policy_snapshot.go)
- [components/egress/fastsandbox_server.go](components/egress/fastsandbox_server.go)
- [components/egress/fastsandbox_server_test.go](components/egress/fastsandbox_server_test.go)
- [components/egress/fastsandbox_subject_mutations_test.go](components/egress/fastsandbox_subject_mutations_test.go)
- [components/egress/fastsandbox_subject_readiness_test.go](components/egress/fastsandbox_subject_readiness_test.go)
- [components/egress/fastsandbox_subject_worker.go](components/egress/fastsandbox_subject_worker.go)
- [components/egress/fastsandbox_subject_worker_test.go](components/egress/fastsandbox_subject_worker_test.go)
- [components/egress/fastsandbox_vault.go](components/egress/fastsandbox_vault.go)
- [components/egress/fastsandbox_vault_exchange_test.go](components/egress/fastsandbox_vault_exchange_test.go)
- [components/egress/fastsandbox_vault_owner_test.go](components/egress/fastsandbox_vault_owner_test.go)
- [components/egress/fastsandbox_vault_persist.go](components/egress/fastsandbox_vault_persist.go)
- [components/egress/fastsandbox_vault_persist_test.go](components/egress/fastsandbox_vault_persist_test.go)
- [components/egress/fastsandbox_vault_snapshot.go](components/egress/fastsandbox_vault_snapshot.go)
- [components/egress/fastsandbox_vault_snapshot_test.go](components/egress/fastsandbox_vault_snapshot_test.go)
- [components/egress/fastsandbox_vault_writer.go](components/egress/fastsandbox_vault_writer.go)
- [components/egress/fastsandbox_vault_writer_test.go](components/egress/fastsandbox_vault_writer_test.go)
- [components/egress/main.go](components/egress/main.go)
- [components/egress/nft.go](components/egress/nft.go)
- [components/egress/pkg/actionhandler/actionhandler.go](components/egress/pkg/actionhandler/actionhandler.go)
- [components/egress/pkg/constants/configuration.go](components/egress/pkg/constants/configuration.go)
- [components/egress/pkg/credentialvault/vaultfile.go](components/egress/pkg/credentialvault/vaultfile.go)
- [components/egress/pkg/dnsproxy/proxy.go](components/egress/pkg/dnsproxy/proxy.go)
- [components/egress/pkg/dnsproxy/proxy_test.go](components/egress/pkg/dnsproxy/proxy_test.go)
- [components/egress/pkg/dnsproxy/upstream_test.go](components/egress/pkg/dnsproxy/upstream_test.go)
- [components/egress/pkg/fastsandboxnft/fastsandboxnft_linux_test.go](components/egress/pkg/fastsandboxnft/fastsandboxnft_linux_test.go)
- [components/egress/pkg/fastsandboxnft/upstream.go](components/egress/pkg/fastsandboxnft/upstream.go)
- [components/egress/pkg/fastsandboxnft/upstream_test.go](components/egress/pkg/fastsandboxnft/upstream_test.go)
- [components/egress/pkg/nftables/dynamic.go](components/egress/pkg/nftables/dynamic.go)
- [components/egress/pkg/nftables/manager.go](components/egress/pkg/nftables/manager.go)
- [components/egress/pkg/nftables/manager_test.go](components/egress/pkg/nftables/manager_test.go)
- [components/egress/pkg/policy/policy.go](components/egress/pkg/policy/policy.go)
- [components/egress/pkg/policy/policy_test.go](components/egress/pkg/policy/policy_test.go)
- [components/egress/policy_server.go](components/egress/policy_server.go)
- [components/egress/policy_server_test.go](components/egress/policy_server_test.go)
- [components/egress/scripts/test_ci_privileged_go_test.py](components/egress/scripts/test_ci_privileged_go_test.py)
- [components/egress/tests/fast_sandbox_upstream.py](components/egress/tests/fast_sandbox_upstream.py)
- [components/egress/tests/smoke-fast-sandbox.sh](components/egress/tests/smoke-fast-sandbox.sh)
- [components/egress/tests/test_fast_sandbox_upstream.py](components/egress/tests/test_fast_sandbox_upstream.py)
- [components/egress/upstream_proxy_config.go](components/egress/upstream_proxy_config.go)
- [components/egress/upstream_proxy_config_test.go](components/egress/upstream_proxy_config_test.go)
- [docs/architecture/fast-sandbox/networking.md](docs/architecture/fast-sandbox/networking.md)
- [docs/architecture/network/egress.md](docs/architecture/network/egress.md)
- [oseps/0001-fqdn-based-egress-control.md](oseps/0001-fqdn-based-egress-control.md)
- [oseps/0002-kubernetes-sigs-agent-sandbox-support.md](oseps/0002-kubernetes-sigs-agent-sandbox-support.md)
- [oseps/0022-multi-sandbox-egress-control-plane.md](oseps/0022-multi-sandbox-egress-control-plane.md)
- [server/opensandbox_server/services/fast_sandbox/policy_relay.py](server/opensandbox_server/services/fast_sandbox/policy_relay.py)
- [server/opensandbox_server/services/fast_sandbox/vault.py](server/opensandbox_server/services/fast_sandbox/vault.py)
- [server/tests/test_fsb_vault.py](server/tests/test_fsb_vault.py)

</details>



## Purpose and Scope

The **Egress Sidecar** is a core Go-based component deployed alongside each sandbox container, sharing the same Linux network namespace. It provides comprehensive outbound network control for sandboxed workloads by enforcing FQDN-based egress policies. This enforcement is realized through a combination of a transparent DNS proxy, dynamic IP filtering at the packet layer using `nftables`, and optional Layer 7 (L7) HTTPS interception via `mitmproxy`. The sidecar also exposes a runtime API to manage egress policies and integrates advanced features like Credential Vault secret injection and multi-sandbox fleet profiles for scaled deployments.

This page provides a high-level overview of the Egress Sidecar’s architecture, enforcement modes, policy API, and key associated components. Detailed technical information, especially on Credential Vault integration, runtime IPC, and TLS interception, is covered separately in child page [Credential Vault & TLS Interception](#4.2.1).

Sources: 
[components/egress/main.go:46-76](), [docs/architecture/network/egress.md:1-24]()

---

## Architecture & Data Flow

The Egress Sidecar’s architecture is structured around layered enforcement and modular components that cooperate to provide robust, dynamic egress control:

### Enforcement Layers

1. **DNS Proxy Layer:**
   - Implemented by `dnsproxy.Proxy`, the sidecar runs a DNS proxy listening on `127.0.0.1:15353`. All sandbox DNS traffic on port 53 is redirected here via iptables, ensuring the sidecar mediates all DNS queries [components/egress/main.go:171-177](), [components/egress/pkg/dnsproxy/proxy.go:43-81]().
   - The proxy evaluates DNS queries against the sandbox’s current `policy.NetworkPolicy`. Requests to domains disallowed by policy return `NXDOMAIN`, blocking communication at the name resolution layer.
   - Domain resolutions allowed by policy result in IP addresses which are fed downstream to the network layer for enforcement as well.

2. **Network Filter Layer (DNS + nftables):**
   - When running in `dns+nft` mode, the sidecar leverages an `nftables.Manager` to enforce IP-level allow/deny rules [components/egress/pkg/constants/configuration.go:91-92]().
   - Resolved IP addresses from the DNS proxy layer are inserted dynamically into `nftables` IP sets with leased timeouts, providing strict default-deny firewall enforcement [components/egress/pkg/dnsproxy/proxy.go:61-62]().
   - A connection tracker component periodically refreshes active TCP connection entries to maintain leases while active and expire them post-connection [components/egress/pkg/dnsproxy/proxy.go:61-62]().

3. **Transparent TLS Interception Layer:**
   - Optional transparent interception of outbound HTTPS traffic is performed by running `mitmproxy` in transparent mode within the sidecar [components/egress/main.go:122-133](), [components/egress/pkg/constants/configuration.go:109-110]().
   - The interception system decrypts TLS streams for visibility, credential injection (Credential Vault integration), and L7 policy applications.
   - The interception mode supports extensibility through custom `mitmproxy` addon scripts loaded automatically on startup [components/egress/pkg/constants/configuration.go:111]().

Sources: 
[components/egress/main.go:46-178](), [components/egress/pkg/constants/configuration.go:91-111](), [components/egress/pkg/dnsproxy/proxy.go:43-81](), [docs/architecture/network/egress.md:25-50]()

### Overview Diagram: Egress Sidecar Component Interaction (Code Entity Space)

Title: "Egress Sidecar Component Interaction"
```mermaid
graph TD
    subgraph SandboxNetNS["SandboxNetworkNamespace"]
        AppProcess["SandboxAppProcess"] -- "DNS Query UDP/53" --> IPTablesRedirect["iptables.SetupRedirect"]
        IPTablesRedirect -- "Redirect DNS to" --> DNSProxy["dnsproxy.Proxy"]
        
        subgraph EgressSidecarProc["EgressSidecarProcess"]
            DNSProxy -- "Evaluates Requests" --> NetworkPolicy["policy.NetworkPolicy"]
            NetworkPolicy -- "Policy Lookup" --> UpstreamResolvers["dnsproxy.DiscoverUpstreams"]
            DNSProxy -- "onResolved callback" --> NftMgr["nftables.Manager"]
            NftMgr -- "Manage IP sets" --> KernelNft["KernelNftablesSets"]
            PolicyServer["policyServer"] -- "Policy Updates" --> DNSProxy
            CredentialVaultStore["credentialvault.Store"] -- "Auth Headers Injection" --> MitmProxyLaunch["mitmproxy.Launch"]
        end

        MitmProxyLaunch -- "Intercepts HTTPS 80/443" --> AppProcess
    end

    subgraph KernelSpace["KernelSpace"]
        KernelNft -- "Enforces IP Allow/Deny" --> Internet["ExternalNetwork"]
    end

    subgraph External["ExternalWorld"]
        UpstreamResolvers -- "DNS Upstream Queries" --> ConfiguredNameservers["UpstreamDNSServers"]
    end

    DNSProxy -- "Filtered DNS Response" --> AppProcess
    AppProcess -- "Outbound TCP/UDP Traffic" --> KernelNft
```

Sources:  
[components/egress/main.go:46-178](), [components/egress/pkg/dnsproxy/proxy.go:43-81](), [components/egress/policy_server.go:67-136](), [docs/architecture/network/egress.md:25-50]()

---

## Enforcement Modes

The Egress Sidecar supports two enforcement modes, selected via the environment variable `OPENSANDBOX_EGRESS_MODE`.

| Mode        | Description                         | Implementation Detail                                                                                              |
|-------------|-----------------------------------|-------------------------------------------------------------------------------------------------------------------|
| `dns`       | DNS Filtering Only                | Only DNS queries are intercepted and filtered by domain. Denied domains receive `NXDOMAIN`; allowed domains resolve normally. [components/egress/pkg/dnsproxy/proxy.go:43-81]() |
| `dns+nft`   | DNS + Low-Level IP Filtering      | Resolved IPs from DNS queries are dynamically added to `nftables` IP sets with expiring leases to enforce packet-layer default-deny rules. [components/egress/pkg/dnsproxy/proxy.go:61-62]() |

The default is `dns` if not explicitly set or invalid [components/egress/pkg/constants/configuration.go:91](). In `dns+nft` mode, the sidecar tracks active connections to refresh leases continuously and runs background validation of cached entries to avoid stale IPs becoming permanently allowed [components/egress/pkg/dnsproxy/proxy.go:61-62]().

Sources:  
[components/egress/main.go:101-115](), [components/egress/pkg/constants/configuration.go:91](), [components/egress/pkg/dnsproxy/proxy.go:43-81]()

---

## Policy API, Always-Rules & Broadcaster

The Egress Sidecar exposes a REST API for runtime policy management hosted by the `policyServer` [components/egress/policy_server.go:67-136](). It listens by default on configured network addresses (`OPENSANDBOX_EGRESS_HTTP_ADDR`) [components/egress/pkg/constants/configuration.go:92]().

### `policyServer` API Features

- Supports HTTP endpoints for:
  - `GET /policy`, `POST /policy`, `PATCH /policy`, `DELETE /policy` — Runtime inspection and mutation of network policies [components/egress/policy_server.go:139]().
  - `GET /healthz` — Health check endpoint reporting service readiness [components/egress/policy_server.go:142]().
  - `GET/POST/PATCH/DELETE /credential-vault` — Manages sandbox-scoped secrets in the Credential Vault [components/egress/policy_server.go:140-141]().
  
- Secured by an authentication token provided via the `OPENSANDBOX_EGRESS_TOKEN` environment variable [components/egress/policy_server.go:76](), [components/egress/pkg/constants/configuration.go:93]().

- **Always-Rules:** Supports operator-mandated always-allow and always-deny rules (`alwaysLoader`) that hot-reload from files and take precedence over user policies [components/egress/policy_server.go:52-56]().

- **Blocked Broadcaster:** When configured with `OPENSANDBOX_EGRESS_DENY_WEBHOOK`, denied domain attempts are dispatched asynchronously via an `events.Broadcaster` webhook publisher [components/egress/main.go:174-177](), [components/egress/pkg/constants/configuration.go:99]().

Sources:  
[components/egress/main.go:174-177](), [components/egress/pkg/constants/configuration.go:92-99](), [components/egress/policy_server.go:52-142]()

---

## Fleet Profile & Multi-Sandbox Egress (OSEP-0022)

The sidecar also supports a **Fleet Profile**, activated by setting `OPENSANDBOX_EGRESS_PROFILE=fast-sandbox`. In this mode, one egress instance runs as a multi-tenant control plane serving multiple sandboxes (such as Fastlet Pods or isolation sessions) [components/egress/main.go:59-74](), [components/egress/fastsandbox_actions.go:15-50]().  

### Key Characteristics of the Fleet Profile

- **Identity-based Dispatch:** Incoming DNS requests are associated with source sandbox identities. The DNS proxy uses a `queryPolicySelector` callback to select the per-query policy specific to the originating sandbox's IP [components/egress/pkg/dnsproxy/proxy.go:75-81](). Requests from unknown identities are denied to enforce isolation.

- **Policy Isolation:** Each sandbox subject maintains its own distinct egress policy with no cross-bleed, even sharing the process and network environment [oseps/0022-multi-sandbox-egress-control-plane.md:44-55]().

- **Control Plane API:** The policy server accepts bindings and lifecycle messages for multiple sandboxes via the Fastlet Sandbox Actions Handler protocol (`/_fastlet/v1/actions`) [components/egress/fastsandbox_actions.go:15-50](), [components/egress/pkg/constants/configuration.go:45-52]().

This profile enables efficient resource usage in high-density deployments without sacrificing per-subject policy fidelity [oseps/0022-multi-sandbox-egress-control-plane.md:42-60]().

Sources:  
[components/egress/main.go:59-74](), [components/egress/fastsandbox_actions.go:15-50](), [components/egress/pkg/constants/configuration.go:30-52](), [components/egress/pkg/dnsproxy/proxy.go:75-81](), [oseps/0022-multi-sandbox-egress-control-plane.md:42-60]()

---

## Credential Vault & TLS Interception (OSEP-0012 & OSEP-0023)

The Egress Sidecar incorporates the Credential Vault for managing sandbox secrets and supports credential-bound TLS interception via an enhanced `mitmproxy` integration [components/egress/policy_server.go:118-122]().

- **Credential Vault:** Stores sandbox-scoped secrets securely within the sidecar, injected into outbound requests dynamically based on policy bindings [components/egress/policy_server.go:118-122]().

- **TLS Interception:** Runs `mitmdump` in transparent mode to intercept HTTPS traffic without requiring application proxy configuration [components/egress/main.go:122-133](), [components/egress/pkg/constants/configuration.go:109-118](). This interception allows fine-grained inspection, request rewriting, and credential injection even on encrypted traffic [docs/architecture/network/egress.md:51-59]().

- **Revision Protocol (OSEP-0023):** Supports an experimental revision bootstrap handshake to ensure a consistent view of vault state between the credential vault and mitmproxy process [components/egress/policy_server.go:118-122](), [components/egress/pkg/constants/configuration.go:119-122]().

For comprehensive details of Credential Vault lifecycle, mitmproxy launch and configuration, runtime IPC mechanisms, and upstream proxy chaining, see the child page: [Credential Vault & TLS Interception](#4.2.1).

Sources:  
[components/egress/main.go:122-133](), [components/egress/pkg/constants/configuration.go:109-122](), [components/egress/policy_server.go:118-122](), [docs/architecture/network/egress.md:51-59]()

---

## Additional Diagrams Bridging Natural Language to Code Entities

### Egress Sidecar Logical Components and Code Types

Title: "Logical Components and Code Types"
```mermaid
graph TD
  DNSProxy["dnsproxy.Proxy"]
  PolicyServer["policyServer"]
  NftManager["nftables.Manager"]
  CredentialVault["credentialvault.Store"]
  MitmProxy["mitmproxy.HealthGate"]

  DNSProxy -->|"onResolved callback"| NftManager
  PolicyServer -->|"UpdatePolicy, AlwaysRules"| DNSProxy
  PolicyServer -->|"ApplyStatic"| NftManager
  CredentialVault -->|"Inject Headers"| MitmProxy
```

Sources:  
[components/egress/main.go:46-178](), [components/egress/pkg/dnsproxy/proxy.go:43-81](), [components/egress/policy_server.go:67-136]()

### Runtime Network Flow Mappings to Code

Title: "Runtime Network Flow Mappings"
```mermaid
graph TD
  ClientApp["sandboxAppProcess"]
  IPTables["iptables.SetupRedirect"]
  DNSProxy["dnsproxy.Proxy"]
  NftMgr["nftables.Manager"]
  KernelSets["kernelNftablesSets"]
  MitmProxy["mitmproxy.HealthGate"]
  PolicyAPI["policyServer"]

  ClientApp -->|"DNS Queries UDP/53"| IPTables
  IPTables -->|"Redirect to 127.0.0.1:15353"| DNSProxy
  DNSProxy -->|"DNS Policy Eval"| PolicyAPI
  DNSProxy -->|"Allowed IPs"| NftMgr
  NftMgr -->|"Manage IP sets"| KernelSets
  ClientApp -->|"TCP/UDP Outbound"| KernelSets
  ClientApp -->|"HTTP/HTTPS Outbound"| MitmProxy
  
  PolicyAPI -->|"Policy Commands"| DNSProxy
  PolicyAPI -->|"Policy Commands"| NftMgr
```

Sources:  
[components/egress/main.go:46-178](), [components/egress/pkg/dnsproxy/proxy.go:43-81](), [components/egress/policy_server.go:67-136]()

---

## Links to Child Pages

- [Credential Vault & TLS Interception](#4.2.1): Detailed reference for the Credential Vault, TLS interception launch, mitmproxy addon scripts, revision protocol, and upstream proxy chaining.

---

# Page: Credential Vault & TLS Interception

# Credential Vault & TLS Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/credential_vault_handler_test.go](components/egress/credential_vault_handler_test.go)
- [components/egress/docs/live-vault-acceptance.md](components/egress/docs/live-vault-acceptance.md)
- [components/egress/fastsandbox_resolve_test.go](components/egress/fastsandbox_resolve_test.go)
- [components/egress/fastsandbox_subject_launch.go](components/egress/fastsandbox_subject_launch.go)
- [components/egress/fastsandbox_subject_launch_test.go](components/egress/fastsandbox_subject_launch_test.go)
- [components/egress/fastsandbox_subject_target.go](components/egress/fastsandbox_subject_target.go)
- [components/egress/fastsandbox_subject_target_test.go](components/egress/fastsandbox_subject_target_test.go)
- [components/egress/mitmproxy_transparent.go](components/egress/mitmproxy_transparent.go)
- [components/egress/mitmscripts/credential_bound.py](components/egress/mitmscripts/credential_bound.py)
- [components/egress/mitmscripts/credential_bound_h2.py](components/egress/mitmscripts/credential_bound_h2.py)
- [components/egress/mitmscripts/decision_snapshot.py](components/egress/mitmscripts/decision_snapshot.py)
- [components/egress/mitmscripts/revision_ipc.py](components/egress/mitmscripts/revision_ipc.py)
- [components/egress/mitmscripts/revision_publication.py](components/egress/mitmscripts/revision_publication.py)
- [components/egress/mitmscripts/revision_receiver.py](components/egress/mitmscripts/revision_receiver.py)
- [components/egress/mitmscripts/static_passthrough.py](components/egress/mitmscripts/static_passthrough.py)
- [components/egress/mitmscripts/subject_runtime.py](components/egress/mitmscripts/subject_runtime.py)
- [components/egress/mitmscripts/system.py](components/egress/mitmscripts/system.py)
- [components/egress/mitmscripts/tls_registry.py](components/egress/mitmscripts/tls_registry.py)
- [components/egress/mitmscripts/upstream_proxy.py](components/egress/mitmscripts/upstream_proxy.py)
- [components/egress/pkg/credentialvault/active_socket.go](components/egress/pkg/credentialvault/active_socket.go)
- [components/egress/pkg/credentialvault/active_socket_test.go](components/egress/pkg/credentialvault/active_socket_test.go)
- [components/egress/pkg/credentialvault/candidate.go](components/egress/pkg/credentialvault/candidate.go)
- [components/egress/pkg/credentialvault/candidate_test.go](components/egress/pkg/credentialvault/candidate_test.go)
- [components/egress/pkg/credentialvault/decision_snapshot.go](components/egress/pkg/credentialvault/decision_snapshot.go)
- [components/egress/pkg/credentialvault/decision_snapshot_test.go](components/egress/pkg/credentialvault/decision_snapshot_test.go)
- [components/egress/pkg/credentialvault/resolve_handler.go](components/egress/pkg/credentialvault/resolve_handler.go)
- [components/egress/pkg/credentialvault/resolve_handler_test.go](components/egress/pkg/credentialvault/resolve_handler_test.go)
- [components/egress/pkg/credentialvault/source.go](components/egress/pkg/credentialvault/source.go)
- [components/egress/pkg/credentialvault/source_exchange.go](components/egress/pkg/credentialvault/source_exchange.go)
- [components/egress/pkg/credentialvault/source_exchange_test.go](components/egress/pkg/credentialvault/source_exchange_test.go)
- [components/egress/pkg/credentialvault/source_inline.go](components/egress/pkg/credentialvault/source_inline.go)
- [components/egress/pkg/credentialvault/static_passthrough_test.go](components/egress/pkg/credentialvault/static_passthrough_test.go)
- [components/egress/pkg/credentialvault/vault.go](components/egress/pkg/credentialvault/vault.go)
- [components/egress/pkg/credentialvault/vault_test.go](components/egress/pkg/credentialvault/vault_test.go)
- [components/egress/pkg/dnsproxy/infra_test.go](components/egress/pkg/dnsproxy/infra_test.go)
- [components/egress/pkg/mitmproxy/launch.go](components/egress/pkg/mitmproxy/launch.go)
- [components/egress/pkg/mitmproxy/launch_test.go](components/egress/pkg/mitmproxy/launch_test.go)
- [components/egress/pkg/mitmproxy/subject_launch_test.go](components/egress/pkg/mitmproxy/subject_launch_test.go)
- [components/egress/pkg/mitmproxy/upstream.go](components/egress/pkg/mitmproxy/upstream.go)
- [components/egress/pkg/mitmproxy/upstream_test.go](components/egress/pkg/mitmproxy/upstream_test.go)
- [components/egress/pkg/nftables/upstream.go](components/egress/pkg/nftables/upstream.go)
- [components/egress/pkg/nftables/upstream_test.go](components/egress/pkg/nftables/upstream_test.go)
- [components/egress/pkg/revision/coordinator.go](components/egress/pkg/revision/coordinator.go)
- [components/egress/pkg/revision/coordinator_test.go](components/egress/pkg/revision/coordinator_test.go)
- [components/egress/pkg/revision/subject_ready_unix.go](components/egress/pkg/revision/subject_ready_unix.go)
- [components/egress/pkg/revision/transport_unix.go](components/egress/pkg/revision/transport_unix.go)
- [components/egress/pkg/revision/transport_unix_test.go](components/egress/pkg/revision/transport_unix_test.go)
- [components/egress/pkg/revisionruntime/bootstrap.go](components/egress/pkg/revisionruntime/bootstrap.go)
- [components/egress/pkg/revisionruntime/bootstrap_test.go](components/egress/pkg/revisionruntime/bootstrap_test.go)
- [components/egress/pkg/revisionruntime/process_session.go](components/egress/pkg/revisionruntime/process_session.go)
- [components/egress/pkg/revisionruntime/process_session_test.go](components/egress/pkg/revisionruntime/process_session_test.go)
- [components/egress/pkg/revisionruntime/update.go](components/egress/pkg/revisionruntime/update.go)
- [components/egress/pkg/revisionruntime/update_test.go](components/egress/pkg/revisionruntime/update_test.go)
- [components/egress/scripts/test_exchange_sidecar_image.py](components/egress/scripts/test_exchange_sidecar_image.py)
- [components/egress/shutdown.go](components/egress/shutdown.go)
- [components/egress/static_passthrough_mutation_test.go](components/egress/static_passthrough_mutation_test.go)
- [components/egress/static_passthrough_startup_test.go](components/egress/static_passthrough_startup_test.go)
- [components/egress/tests/fixtures/h2_production_observer.py](components/egress/tests/fixtures/h2_production_observer.py)
- [components/egress/tests/fixtures/h2_retry_client.go](components/egress/tests/fixtures/h2_retry_client.go)
- [components/egress/tests/fixtures/h2_retry_client_README.md](components/egress/tests/fixtures/h2_retry_client_README.md)
- [components/egress/tests/fixtures/h2_retry_client_test.go](components/egress/tests/fixtures/h2_retry_client_test.go)
- [components/egress/tests/fixtures/real_wire_worker.py](components/egress/tests/fixtures/real_wire_worker.py)
- [components/egress/tests/fixtures/subject_runtime_child.py](components/egress/tests/fixtures/subject_runtime_child.py)
- [components/egress/tests/resolver/resolver.py](components/egress/tests/resolver/resolver.py)
- [components/egress/tests/resolver/test_resolver.py](components/egress/tests/resolver/test_resolver.py)
- [components/egress/tests/test_credential_bound.py](components/egress/tests/test_credential_bound.py)
- [components/egress/tests/test_credential_bound_h2.py](components/egress/tests/test_credential_bound_h2.py)
- [components/egress/tests/test_credential_bound_h2_lifecycle.py](components/egress/tests/test_credential_bound_h2_lifecycle.py)
- [components/egress/tests/test_credential_bound_h2_observer.py](components/egress/tests/test_credential_bound_h2_observer.py)
- [components/egress/tests/test_credential_bound_h2_runtime.py](components/egress/tests/test_credential_bound_h2_runtime.py)
- [components/egress/tests/test_credential_bound_h2_runtime_selection.py](components/egress/tests/test_credential_bound_h2_runtime_selection.py)
- [components/egress/tests/test_credential_bound_h2_wakeup.py](components/egress/tests/test_credential_bound_h2_wakeup.py)
- [components/egress/tests/test_decision_snapshot.py](components/egress/tests/test_decision_snapshot.py)
- [components/egress/tests/test_ech_wire.py](components/egress/tests/test_ech_wire.py)
- [components/egress/tests/test_h2_retry_observation.py](components/egress/tests/test_h2_retry_observation.py)
- [components/egress/tests/test_h2_static_handoff.py](components/egress/tests/test_h2_static_handoff.py)
- [components/egress/tests/test_mitmproxy_runtime.py](components/egress/tests/test_mitmproxy_runtime.py)
- [components/egress/tests/test_mitmscripts_system.py](components/egress/tests/test_mitmscripts_system.py)
- [components/egress/tests/test_revision_installation.py](components/egress/tests/test_revision_installation.py)
- [components/egress/tests/test_revision_ipc.py](components/egress/tests/test_revision_ipc.py)
- [components/egress/tests/test_revision_receiver.py](components/egress/tests/test_revision_receiver.py)
- [components/egress/tests/test_revision_runtime.py](components/egress/tests/test_revision_runtime.py)
- [components/egress/tests/test_system_h2.py](components/egress/tests/test_system_h2.py)
- [components/egress/tests/test_system_resolve.py](components/egress/tests/test_system_resolve.py)
- [components/egress/tests/test_tls_publication.py](components/egress/tests/test_tls_publication.py)
- [components/egress/tests/test_tls_publication_h2.py](components/egress/tests/test_tls_publication_h2.py)
- [components/egress/tests/test_tls_publication_races.py](components/egress/tests/test_tls_publication_races.py)
- [components/egress/tests/test_tls_registry.py](components/egress/tests/test_tls_registry.py)
- [components/egress/tests/test_upstream_proxy.py](components/egress/tests/test_upstream_proxy.py)
- [components/egress/tests/test_upstream_proxy_runtime.py](components/egress/tests/test_upstream_proxy_runtime.py)
- [docs/architecture/network/osep-0023-h2-integration.md](docs/architecture/network/osep-0023-h2-integration.md)
- [docs/guides/credential-vault.md](docs/guides/credential-vault.md)
- [oseps/0023-credential-bound-tls-interception.md](oseps/0023-credential-bound-tls-interception.md)
- [oseps/0025-credential-vault-provider-spi.md](oseps/0025-credential-vault-provider-spi.md)
- [tests/csharp/OpenSandbox.E2ETests/CredentialVaultE2ETests.cs](tests/csharp/OpenSandbox.E2ETests/CredentialVaultE2ETests.cs)
- [tests/go/credential_vault_e2e_test.go](tests/go/credential_vault_e2e_test.go)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CredentialVaultE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/CredentialVaultE2ETest.java)
- [tests/javascript/tests/test_credential_vault_e2e.test.ts](tests/javascript/tests/test_credential_vault_e2e.test.ts)
- [tests/python/tests/support/credential_vault_echo_server.py](tests/python/tests/support/credential_vault_echo_server.py)
- [tests/python/tests/test_credential_vault_e2e.py](tests/python/tests/test_credential_vault_e2e.py)

</details>



## Purpose and Scope

This page details the implementation of the egress sidecar's **Credential Vault (OSEP-0012)** [docs/guides/credential-vault.md:6-9](), **Exchange Credential Resolution (OSEP-0025)** [oseps/0025-credential-vault-provider-spi.md:40-43](), and **Credential-Bound TLS Interception (OSEP-0023)** [oseps/0023-credential-bound-tls-interception.md:10-12](). It covers transparent MITM proxy `mitmdump` launch and management via `mitmproxy.Launch` [components/egress/pkg/mitmproxy/launch.go:40-175](), bundled Python mitmscripts (`system.py` [components/egress/mitmscripts/system.py:15-58]() and `upstream_proxy.py`), the Go revision coordinator and runtime IPC (`revisionruntime.ProcessSession`) [components/egress/pkg/revisionruntime/process_session.go:1-99](), upstream proxy chaining, and `credentialvault.Store` bindings [components/egress/pkg/credentialvault/vault.go:77-92]().

Sources: `docs/guides/credential-vault.md:6-9`(), `oseps/0023-credential-bound-tls-interception.md:10-12`(), `oseps/0025-credential-vault-provider-spi.md:40-43`(), `components/egress/pkg/mitmproxy/launch.go:40-175`(), `components/egress/mitmscripts/system.py:15-58`(), `components/egress/pkg/revisionruntime/process_session.go:1-99`(), `components/egress/pkg/credentialvault/vault.go:77-92`()

---

## Architecture & Data Flow

The egress sidecar runs a transparent `mitmproxy` (`mitmdump`) instance inside the sandbox's network namespace (`mitmTransparent`) [components/egress/mitmproxy_transparent.go:42-61](). Outbound TCP port 80/443 traffic from sandbox processes is redirected by nftables/iptables rules to this local proxy listener. The proxy uses active per-sandbox Credential Vault state via `credentialvault.Store` to selectively intercept and decrypt TLS connections only for hosts that have active credential bindings (`tls_registry.BoundConnectionRegistry`) [oseps/0023-credential-bound-tls-interception.md:48-53](), [components/egress/mitmscripts/tls_registry.py:126-175](). It injects scoped headers on matching HTTP requests, forwarding non-bound hosts transparently [components/egress/mitmscripts/system.py:20-58]().

Diagram: Code Entity Architecture and IPC Flow
```mermaid
flowchart TD
    subgraph SandboxNS["SandboxNetNS"]
        sandboxProcess["sandboxProcess"] -->|"Outbound TCP 80/443"| nftablesRedirect["nftablesRedirect"]
        nftablesRedirect -->|"Transparent REDIRECT"| mitmdumpProcess["mitmproxy.Running"]
    end

    subgraph Sidecar["EgressSidecarProcess"]
        Store["credentialvault.Store"] --> Coordinator["revision.Coordinator"]
        Coordinator -->|"Unix Domain Socket IPC"| IPCReceiver["revision_receiver.py"]
    end

    mitmdumpProcess -->|"Snapshot queries & TLS admission"| IPCReceiver
    mitmdumpProcess -->|"Injected headers / passthrough"| upstreamServer["upstreamServer"]
```
Sources: `docs/guides/credential-vault.md:40-75`(), `components/egress/mitmscripts/system.py:20-58`(), `components/egress/pkg/revision/coordinator.go:15-79`(), `components/egress/pkg/mitmproxy/launch.go:158-185]()

---

## Credential Vault, Bindings & Exchange (OSEP-0012 & OSEP-0025)

Credential Vault provides a brokered credential layer for sandboxed workloads [docs/guides/credential-vault.md:6-9](). Credentials are created and managed outside the sandbox and injected into outbound HTTP requests only when destination and request metadata match configured bindings [docs/guides/credential-vault.md:40-45]().

### Key Concepts and Types

- Sandboxed processes run with fake or empty credential values, preventing plaintext secrets in environment variables, files, or logs [docs/guides/credential-vault.md:6-9]().
- Credentials and bindings are created and mutated at runtime via the egress sidecar's API, and stored in-memory per sandbox using `credentialvault.Store` [components/egress/pkg/credentialvault/vault.go:77-92]().
- Each binding (`credentialvault.Binding`) defines a matching scope by scheme, hosts, HTTP methods, and URL paths, plus one or more authentication headers to inject if the binding matches [components/egress/pkg/credentialvault/vault.go:163-195]().
- **Exchange credentials (OSEP-0025)** introduce dynamic header resolution via a declared resolver service (Unix socket `unix://` or loopback `https://`/`http://`) queried per request [oseps/0025-credential-vault-provider-spi.md:42-45]().

### Injection Flow

1. When an intercepted request arrives, the `system.py` mitmproxy addon queries the active vault snapshot over a private Unix socket inside the sidecar [components/egress/mitmscripts/system.py:20-37]().
2. It matches the request against active credential bindings [components/egress/mitmscripts/system.py:31-36]().
3. If exactly one binding matches (scheme, hostname, port, method, path), the addon injects the configured authentication headers (or resolves dynamic headers via the exchange resolver) [components/egress/mitmscripts/system.py:31-36](), [oseps/0025-credential-vault-provider-spi.md:42-45]().
4. Credential values themselves are never logged or leaked via responses; response header values containing credentials are redacted [components/egress/mitmscripts/system.py:28-30]().

### Fail-Closed Model

- The active vault snapshot store is a hard runtime dependency of the credential proxy [docs/guides/credential-vault.md:54-56]().
- If the vault is unreachable, stale, or the snapshot fails validation, intercepted requests are failed closed with local `5xx` responses or immediate termination for streaming bodies [docs/guides/credential-vault.md:54-56]().

Sources: `oseps/0012-credential-vault.md:43-75`(), `oseps/0025-credential-vault-provider-spi.md:40-93`(), `docs/guides/credential-vault.md:40-65`(), `components/egress/mitmscripts/system.py:20-37`(), `components/egress/pkg/credentialvault/vault.go:77-195]()

---

## Credential-Bound TLS Interception (OSEP-0023)

Transparent TLS interception usually decrypts all HTTPS traffic, requiring the sandbox to trust the proxy's CA for all hosts. This raises privacy, compatibility, and attack surface concerns [oseps/0023-credential-bound-tls-interception.md:54-61]().

### Opt-In Credential-Bound Mode

OSEP-0023 adds a runtime opt-in mode where TLS is **only terminated and decrypted** for hosts that have an active credential binding [oseps/0023-credential-bound-tls-interception.md:48-53]():

- Based on SNI in the TLS ClientHello, the proxy decrypts the connection only if the hostname matches an active credential vault binding evaluated by `tls_registry.BoundConnectionRegistry` [components/egress/mitmscripts/tls_registry.py:126-175]().

- Connections with other SNI names or no SNI are forwarded transparently as opaque TLS bytes without substituting certificates. The sandbox application retains end-to-end TLS for these [oseps/0023-credential-bound-tls-interception.md:48-53]().

- After TLS termination, complete HTTP binding and policy checks still confirm authorization before injecting any credential headers [oseps/0023-credential-bound-tls-interception.md:77-82]().

- This reduces the sandbox's attack surface and prevents unnecessary trust in the MITM proxy CA for unrelated domains [oseps/0023-credential-bound-tls-interception.md:54-61]().

#### Lifecycle & Revision Semantics

- The interception mode supports revision fencing and concurrency: once a vault binding revision is acknowledged by the proxy process, new TLS connections matching that revision are decrypted while old connections may drain [oseps/0023-credential-bound-tls-interception.md:83-92]().

- If a host is removed from a binding, new TLS connections to that host immediately bypass decryption; existing connections are allowed to drain for a bounded interval [oseps/0023-credential-bound-tls-interception.md:87-92](), [components/egress/tests/test_tls_registry.py:78-179]().

Sources: `oseps/0023-credential-bound-tls-interception.md:1-129`(), `components/egress/mitmscripts/tls_registry.py:126-175`(), `components/egress/tests/test_tls_registry.py:78-179]()

---

## mitmproxy Launch & Configuration

The credential proxy functionality is implemented using a transparent `mitmdump` subprocess launched and managed by the Go egress sidecar [components/egress/pkg/mitmproxy/launch.go:40-185]().

### Launch Process

- `mitmproxy.Launch(cfg mitmproxy.Config)` starts `mitmdump` as a child process running under the system user `mitmproxy` [components/egress/pkg/mitmproxy/launch.go:40-175]().

- The `mitmproxy.Config` struct specifies [components/egress/pkg/mitmproxy/launch.go:91-112]():
  - `ListenPort` and `ListenHost` for the transparent proxy listener [components/egress/pkg/mitmproxy/launch.go:91-98]().
  - `ScriptPaths` for Python addon scripts loaded after the default system addon (`system.py`) [components/egress/pkg/mitmproxy/launch.go:102-105]().
  - `RevisionIPC` settings (`mitmproxy.RevisionIPCConfig`) that inject environment variables to communicate vault revision snapshot state to the `mitmdump` process securely [components/egress/pkg/mitmproxy/launch.go:106-131]().

- Static options such as mode (`transparent`), connection strategy, streaming buffers, and ignore hosts reside in baked-in config YAML at `/var/lib/mitmproxy/.mitmproxy/config.yaml` [components/egress/pkg/credentialvault/vault.go:46-48]().

### Environment and Permissions

- The process is run with dropped capabilities and minimum privileges by user `mitmproxy` [components/egress/pkg/mitmproxy/launch.go:40-175]().

- The `HOME` environment points to the CA and mitmproxy configuration directory (`~/.mitmproxy`) to isolate CA trust and generated certificates.

### Lifecycle Handling

- An `OnExit` callback is used for graceful shutdown and clean restart orchestration of the proxy process [components/egress/pkg/mitmproxy/launch.go:106-108]().

Sources: `components/egress/pkg/mitmproxy/launch.go:39-185]`, `components/egress/pkg/credentialvault/vault.go:45-48]()

---

## Revision Coordinator & Runtime IPC

Credential Vault revisions and policy epochs are updated at runtime and transmitted atomically to the `mitmdump` process using a revision coordinator abstraction [components/egress/pkg/revision/coordinator.go:15-79]().

### Coordinator & Mutation

- The Go-side `revision.Coordinator` serializes per-subject state mutations [components/egress/pkg/revision/coordinator.go:67-79](). The server handles the live mutation transaction by installing rendered candidate snapshots [components/egress/pkg/revision/coordinator.go:15-79]().

### Transport & IPC

- The `revisionruntime.ProcessSession` implements the transport interface, owning Unix socket transport authentication, readiness, and session lifecycle [components/egress/pkg/revisionruntime/process_session.go:1-99]().
- The `revision_receiver.py` Python script runs inside the mitmdump process, exposing an internal HTTP endpoint over the Unix socket for receiving revision state, validating snapshots, and updating the in-process cache visible to the Python mitmscript [components/egress/mitmscripts/revision_receiver.py](), [components/egress/mitmscripts/system.py:24-37]().

### Admission Pipeline

- On every new intercepted TLS connection, the system addon uses the latest snapshot revision hash to conditionally request an updated binding snapshot via this IPC [components/egress/mitmscripts/system.py:20-37]().
- Admission to decrypt the TLS connection happens only if the snapshot authorizes it for the SNI hostname (`tls_registry.BoundConnectionRegistry`) [components/egress/mitmscripts/tls_registry.py:126-175]().

Diagram: Revision IPC Transaction Sequence Mapping
```mermaid
sequenceDiagram
    participant policyServer as "policyServer"
    participant Coordinator as "revision.Coordinator"
    participant Session as "revisionruntime.ProcessSession"
    participant Receiver as "revision_receiver.py"
    participant SystemAddon as "system.py"

    policyServer->>Coordinator: "Prepare Candidate Snapshot"
    Coordinator->>Session: "Transport.Update(ctx, snapshot, epoch)"
    Session->>Receiver: "POST /prepare (exact revision + payload)"
    Receiver-->>Session: "200 OK (acknowledged Identity)"
    Session-->>Coordinator: "Ack success"
    Coordinator->>Session: "Transport.Commit(ctx, Identity)"
    Session->>Receiver: "POST /commit"
    Receiver->>Receiver: "Activate new snapshot"
    Receiver-->>Session: "200 OK"
    Session-->>Coordinator: "Confirmed"
    SystemAddon->>Receiver: "Query snapshot via BoundConnectionRegistry"
```
Sources: `components/egress/pkg/revision/coordinator.go:15-79`(), `components/egress/pkg/revisionruntime/process_session.go:1-99`(), `components/egress/mitmscripts/revision_receiver.py`()

---

## Upstream Proxy Chaining

For networks requiring an HTTP(S) proxy upstream of the sandbox, the sidecar supports chaining outbound traffic through an external authenticated HTTP `CONNECT` proxy.

### Configuration

- The environment variable `OPENSANDBOX_EGRESS_UPSTREAM_PROXY` sets the proxy URL; its userinfo is transferred for header-based authorization.
- Query parameters and paths in this URL are rejected to enforce tunnel semantics.

### Implementation

- The companion Python mitmscript `upstream_proxy.py` is loaded alongside `system.py` [components/egress/mitmscripts/system.py:59-60]().
- It intercepts connection establishment in mitmproxy and transparently proxies all connections via the external CONNECT proxy.
- Proxy authorization headers are injected only on the upstream proxy handshake, never logged or leaked.
- Direct dials outside the configured upstream proxy are rejected (fail closed).

Sources: `components/egress/mitmscripts/upstream_proxy.py`(), `components/egress/mitmscripts/system.py:59-60]()

---

# Page: Ingress Gateway

# Ingress Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ingress/DEVELOPMENT.md](components/ingress/DEVELOPMENT.md)
- [components/ingress/README.md](components/ingress/README.md)
- [components/ingress/main.go](components/ingress/main.go)
- [components/ingress/main_test.go](components/ingress/main_test.go)
- [components/ingress/pkg/activity/redis.go](components/ingress/pkg/activity/redis.go)
- [components/ingress/pkg/activity/redis_test.go](components/ingress/pkg/activity/redis_test.go)
- [components/ingress/pkg/fastpath/v2/fastpath.pb.go](components/ingress/pkg/fastpath/v2/fastpath.pb.go)
- [components/ingress/pkg/fastpath/v2/fastpath.proto](components/ingress/pkg/fastpath/v2/fastpath.proto)
- [components/ingress/pkg/flag/flags.go](components/ingress/pkg/flag/flags.go)
- [components/ingress/pkg/flag/parser.go](components/ingress/pkg/flag/parser.go)
- [components/ingress/pkg/idlepolicy/crsource.go](components/ingress/pkg/idlepolicy/crsource.go)
- [components/ingress/pkg/idlepolicy/crsource_test.go](components/ingress/pkg/idlepolicy/crsource_test.go)
- [components/ingress/pkg/idlepolicy/idlepolicy.go](components/ingress/pkg/idlepolicy/idlepolicy.go)
- [components/ingress/pkg/proxy/activity_skip_test.go](components/ingress/pkg/proxy/activity_skip_test.go)
- [components/ingress/pkg/proxy/connectivity_options.go](components/ingress/pkg/proxy/connectivity_options.go)
- [components/ingress/pkg/proxy/connectivity_options_test.go](components/ingress/pkg/proxy/connectivity_options_test.go)
- [components/ingress/pkg/proxy/fastsandbox_proxy_test.go](components/ingress/pkg/proxy/fastsandbox_proxy_test.go)
- [components/ingress/pkg/proxy/header.go](components/ingress/pkg/proxy/header.go)
- [components/ingress/pkg/proxy/host.go](components/ingress/pkg/proxy/host.go)
- [components/ingress/pkg/proxy/host_route_parse.go](components/ingress/pkg/proxy/host_route_parse.go)
- [components/ingress/pkg/proxy/http.go](components/ingress/pkg/proxy/http.go)
- [components/ingress/pkg/proxy/http_test.go](components/ingress/pkg/proxy/http_test.go)
- [components/ingress/pkg/proxy/proxy.go](components/ingress/pkg/proxy/proxy.go)
- [components/ingress/pkg/proxy/proxy_test.go](components/ingress/pkg/proxy/proxy_test.go)
- [components/ingress/pkg/proxy/renew_skip_test.go](components/ingress/pkg/proxy/renew_skip_test.go)
- [components/ingress/pkg/proxy/wake.go](components/ingress/pkg/proxy/wake.go)
- [components/ingress/pkg/proxy/wake_marker.go](components/ingress/pkg/proxy/wake_marker.go)
- [components/ingress/pkg/proxy/wake_test.go](components/ingress/pkg/proxy/wake_test.go)
- [components/ingress/pkg/proxy/websocket.go](components/ingress/pkg/proxy/websocket.go)
- [components/ingress/pkg/proxy/websocket_test.go](components/ingress/pkg/proxy/websocket_test.go)
- [components/ingress/pkg/sandbox/composite_provider.go](components/ingress/pkg/sandbox/composite_provider.go)
- [components/ingress/pkg/sandbox/composite_provider_test.go](components/ingress/pkg/sandbox/composite_provider_test.go)
- [components/ingress/pkg/sandbox/fastsandbox_lifecycle.go](components/ingress/pkg/sandbox/fastsandbox_lifecycle.go)
- [components/ingress/pkg/sandbox/fastsandbox_lifecycle_test.go](components/ingress/pkg/sandbox/fastsandbox_lifecycle_test.go)
- [components/ingress/pkg/sandbox/fastsandbox_provider.go](components/ingress/pkg/sandbox/fastsandbox_provider.go)
- [components/ingress/pkg/wake/backoff.go](components/ingress/pkg/wake/backoff.go)
- [components/ingress/pkg/wake/flight.go](components/ingress/pkg/wake/flight.go)
- [components/ingress/pkg/wake/wake.go](components/ingress/pkg/wake/wake.go)
- [components/ingress/pkg/wake/wake_test.go](components/ingress/pkg/wake/wake_test.go)
- [docs/architecture/network/ingress.md](docs/architecture/network/ingress.md)
- [manifests/charts/ingress-gateway/templates/rbac.yaml](manifests/charts/ingress-gateway/templates/rbac.yaml)
- [oseps/0024-auto-pause-and-wake-on-access-for-fast-sandbox.md](oseps/0024-auto-pause-and-wake-on-access-for-fast-sandbox.md)

</details>



The Ingress Gateway is the HTTP and WebSocket reverse proxy component of OpenSandbox (`components/ingress`), responsible for routing external traffic to ephemeral sandbox instances. It operates as a high-performance data plane proxy that dynamically discovers sandbox endpoints by watching Kubernetes custom resources (`BatchSandbox`, `AgentSandbox`) or communicating with the FastPath control plane (`FastSandboxProvider`), verifies secure access tokens, enforces access policies, publishes auto-renewal intents, records per-sandbox activity (OSEP-0024), orchestrates wake-on-access for paused fast sandboxes, and tracks connection readiness.

Sources: [components/ingress/main.go:40-157](), [components/ingress/pkg/proxy/proxy.go:40-67]()

---

## Architecture and Data Flow

The Ingress Gateway is implemented in Go and structured around several key packages and modules:

- **Entrypoint (`main.go`):** Initializes CLI flags [components/ingress/pkg/flag/parser.go:26-52](), sets up OpenTelemetry instrumentation [components/ingress/main.go:50-61](), configures `signature.Verifier` and `routescope.Verifier` for secure route verification [components/ingress/main.go:63-78](), instantiates sandbox providers [components/ingress/main.go:80-107](), wires activity recorders and wake orchestrators [components/ingress/main.go:145-152](), and binds the HTTP listener multiplexer [components/ingress/main.go:164-166]().
- **Proxy Engine (`proxy.Proxy`):** The primary reverse proxy controller struct. It intercepts incoming HTTP and WebSocket requests, resolves sandbox host definitions, executes background renew-intent publishing, records traffic activity, handles stale-route re-entry (`wakeReplay`), and delegates execution to `http.RoundTripper` or `WebSocketProxy` [components/ingress/pkg/proxy/proxy.go:40-200]().
- **Sandbox Providers:** Implement the `sandbox.Provider` interface to abstract endpoint resolution across different runtimes [components/ingress/pkg/sandbox/agent_sandbox_provider.go:194-216]().
  - `BatchSandboxProvider`: Watches `BatchSandbox` CRDs (`sandbox.opensandbox.io/v1alpha1`) and extracts addresses from endpoint annotations.
  - `AgentSandboxProvider`: Watches `Sandbox` CRDs (`agents.x-k8s.io/v1beta1`) and resolves endpoint statuses and FQDNs [components/ingress/pkg/sandbox/agent_sandbox_provider.go:51-232]().
  - `FastSandboxProvider`: Resolves endpoints via FastPath gRPC with TTL caching and stale route invalidation [components/ingress/main.go:82-86](), supporting lifecycle probes and resume intents [components/ingress/pkg/sandbox/fastsandbox_lifecycle.go:87-95]().

### Diagram: Ingress Code Entity Mapping

```mermaid
graph TD
    Request["HTTP/WS Request"]
    Proxy["proxy.Proxy"]
    ProviderIF["sandbox.Provider (Interface)"]

    BatchProvider["sandbox.BatchSandboxProvider"]
    AgentProvider["sandbox.AgentSandboxProvider"]
    FastProvider["sandbox.FastSandboxProvider"]

    BS_CRD["BatchSandbox CRD"]
    AS_CRD["AgentSandbox CRD"]
    FastPath["FastPath gRPC Service"]

    Mode["proxy.Mode"]
    Verifier["signature.Verifier"]
    Scope["routescope.Verifier"]
    Waker["wake.Waker"]
    Activity["activity.Recorder"]
    PolicySource["idlepolicy.CRPolicySource"]

    Request --> Proxy
    Proxy --> Mode
    Mode -->|header or uri parsing| ProxyHostDef["proxy.getSandboxHostDefinition"]
    ProxyHostDef --> ProviderIF

    ProviderIF --> BatchProvider
    ProviderIF --> AgentProvider
    ProviderIF --> FastProvider

    BatchProvider --> BS_CRD
    AgentProvider --> AS_CRD
    FastProvider --> FastPath

    Proxy --> Verifier
    Proxy --> Scope
    Proxy --> Waker
    Waker --> PolicySource
    Proxy --> Activity
```
Sources: [components/ingress/main.go:62-107](), [components/ingress/pkg/proxy/proxy.go:39-88](), [components/ingress/pkg/sandbox/agent_sandbox_provider.go:51-98](), [components/ingress/pkg/idlepolicy/crsource.go:47-65]()

---

## Routing Modes & Secure Access Token Verification

The Ingress Gateway supports multiple routing modes configured via the `--mode` flag [components/ingress/pkg/flag/parser.go:30-32]().

### 1. Header Mode (Default)

Routes requests based on the `OpenSandbox-Ingress-To` header, the deprecated `OPEN-SANDBOX-INGRESS` header, or the HTTP `Host` header [components/ingress/pkg/proxy/host.go:210-232](). The proxy parses the target host string to extract the target sandbox ID and port:
- The segment after the last hyphen (`-`) is interpreted as the port.
- The preceding segment is the sandbox ID.

### 2. URI Mode

Routes requests based on leading URI path segments:
- URI format: `/<sandbox-id>/<port>/<path-to-request>`
- The first path segment is parsed as the sandbox ID, the second as the port, and the remaining path is forwarded upstream.

### 3. Fleet Scope Routing and FastPath Token Integration

The ingress identifies sandboxes by `routescope` tokens for authenticated fast-path routing to dense fleets. These tokens encode tenant namespace, sandbox ID, and port with a signature verified using `routescope.Verifier` [components/ingress/main.go:68-78]().

### 4. Secure Access Token Verification (OSEP-0011)

Sandboxes may require a secure access token embedded in request headers or URL parameters. The ingress performs cryptographic verification of these tokens via `signature.Verifier` before proxying requests [components/ingress/main.go:67-79](), returning a 401 or 403 error on failure.

Sources: [components/ingress/pkg/proxy/host.go:30-232](), [components/ingress/pkg/flag/parser.go:30-46](), [components/ingress/main.go:67-79]()

---

## Provider Integration: BatchSandbox, AgentSandbox, and Fleets

The ingress supports multiple sandbox providers implementing `sandbox.Provider`:

| Provider | Description | Key Files / Packages |
|---|---|---|
| **BatchSandboxProvider** | Queries `BatchSandbox` CRDs for pod endpoints, checks readiness | `components/ingress/pkg/sandbox/batchsandbox_provider.go` |
| **AgentSandboxProvider** | Dynamic informer on `agents.x-k8s.io/v1beta1` sandboxes, resolves endpoints and secure tokens | `components/ingress/pkg/sandbox/agent_sandbox_provider.go` |
| **FastSandboxProvider** | Uses FastPath gRPC to resolve endpoints for fast-sandbox fleet routing | Configured in `main.go`, creates `sandbox.FastSandboxProvider` |

Each provider implements `GetEndpoint(sandboxId string) (*EndpointInfo, error)` returning backend URLs and secure access tokens [components/ingress/pkg/sandbox/agent_sandbox_provider.go:194-216]().

Sources: [components/ingress/pkg/sandbox/agent_sandbox_provider.go:51-232](), [components/ingress/pkg/sandbox/batchsandbox_provider.go:35-165](), [components/ingress/main.go:80-103]()

---

## Auto-Renew-on-Access (OSEP-0009) & Activity Tracking (OSEP-0024)

The ingress provides two background mechanisms tied to request traffic:

- **Auto-Renew-on-Access (`renewintent.Publisher`):** Optionally publishes "renew intent" events to Redis (`RenewIntentQueueKey`) to inform the lifecycle control plane that an active request accessed a sandbox [components/ingress/main.go:118-129](). Requests carrying `OpenSandbox-Access-Renew: skip` bypass intent publishing [components/ingress/pkg/proxy/proxy.go:165-170](). A client-side throttle (`RenewIntentMinIntervalSec`) prevents flooding Redis on hot sandboxes [components/ingress/pkg/flag/parser.go:35-39]().
- **Activity Recording (`activity.RedisRecorder`):** Every routed request feeds the sandbox idle clock asynchronously via pipelined Redis writes using `activity.Recorder` [components/ingress/pkg/activity/redis.go:15-68](). It uses a monotonic max Lua script to prevent observation regression across replicas [components/ingress/pkg/activity/redis.go:54-60](). Requests carrying `OpenSandbox-Skip-Activity: skip` bypass recording [components/ingress/pkg/proxy/proxy.go:159-161](), [components/ingress/pkg/proxy/header.go:79-83]().

Sources: [components/ingress/main.go:118-129](), [components/ingress/pkg/proxy/proxy.go:153-170](), [components/ingress/pkg/activity/redis.go:15-68](), [components/ingress/pkg/proxy/header.go:79-83]()

---

## Wake-on-Access (OSEP-0024) & Idle Policy Integration

When `wake-enabled` is active, the ingress handles resolution failures on fast-sandbox routes by inspecting sandbox phase (`sandbox.SandboxPhase`) and orchestrating automated resume workflows [components/ingress/pkg/wake/wake.go:15-71]():

- **Waker (`wake.Waker`):** Probes paused fast-sandboxes via `lifecycle.ProbeSandbox` [components/ingress/pkg/wake/wake.go:133-136](). Before triggering a resume, it consults `idlepolicy.PolicySource` (such as `idlepolicy.CRPolicySource` which reads sandbox CR annotations with a TTL cache and stampede collapse) to verify wake authorization [components/ingress/pkg/idlepolicy/crsource.go:47-124]().
- **Resume Flow (`wake.flight`):** If wakeable and permitted, it enforces a concurrency ceiling via a `parkingLot` and runs a singleflight resume flight (`wake.flight`) [components/ingress/pkg/wake/wake.go:149-168](). It submits an asynchronous `ResumeSandbox` request to FastPath with a checkpoint fence (`expectedCheckpointID`), polling until runtime and data plane reach `SandboxPhaseReady` [components/ingress/pkg/wake/flight.go:104-183]().
- **Stale-Route Re-entry (`wakeReplay`):** Buffers incoming request bodies up to 1 MiB (`wakeReplayBodyMax`) [components/ingress/pkg/proxy/wake.go:30-34](). When an upstream response returns a manufactured stale-route 503, the proxy intercepts it, parks the request on the waker until the sandbox resumes, and replays the request once on a fresh route [components/ingress/pkg/proxy/wake.go:73-187]().

Sources: [components/ingress/pkg/wake/wake.go:15-181](), [components/ingress/pkg/proxy/wake.go:30-187](), [components/ingress/pkg/sandbox/fastsandbox_lifecycle.go:28-95](), [components/ingress/pkg/idlepolicy/crsource.go:47-124]()

---

## WebSocket and HTTP Proxying

The ingress supports both HTTP and WebSocket proxying with special handling for connection upgrades.

### HTTP Proxy Flow

- The `Proxy` struct intercepts incoming HTTP requests in `ServeHTTP`, resolves the sandbox host and backend URL, then forwards via an observed `http.RoundTripper` [components/ingress/pkg/proxy/proxy.go:91-134]().
- Hop-by-hop headers are stripped, and original client connection details are propagated (`X-Forwarded-For`, `X-Real-IP`, `X-Forwarded-Proto`).
- Recovers from panics caused by abrupt connection closes gracefully to avoid corrupting streams [components/ingress/pkg/proxy/proxy.go:100-129]().

### WebSocket Proxying

- Utilizes `proxy.WebSocketProxy` which relies on the `coder/websocket` package to perform RFC 6455 handshake and bidirectional frame proxying [components/ingress/pkg/proxy/websocket.go:49-171]().
- Incoming HTTP/1.1 upgrade requests are accepted and relayed to backend sandboxes via dynamically resolved backend URLs [components/ingress/pkg/proxy/websocket.go:93-171]().
- Supports passing client subprotocols and preserves `Set-Cookie` headers from backend handshake responses [components/ingress/pkg/proxy/websocket.go:105-153]().
- Enforces message size limits (`defaultWebSocketMessageSizeLimit`) while disabling strict same-origin checks (`InsecureSkipVerify: true`) because the ingress runs behind trusted frontends [components/ingress/pkg/proxy/websocket.go:37-39,155-162]().

Sources: [components/ingress/pkg/proxy/proxy.go:80-200](), [components/ingress/pkg/proxy/websocket.go:42-171]()

---

## Health Check & Network Readiness

The ingress includes health checking and network readiness assessment baked into its HTTP server mux:
- Sets up a network readiness tracking observer via `connectivity.Tracker` [components/ingress/main.go:131-138]().
- Connectivity metrics around upstream connection attempts, failures, and latency are recorded for observability and routing health [components/ingress/main.go:140-144]().
- The readiness HTTP handler reports overall ingress health to external monitoring systems [components/ingress/main.go:164]().

Sources: [components/ingress/main.go:131-166]()

---

## Diagram: Ingress Execution Sequence

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "proxy.Proxy"
    participant Waker as "wake.Waker"
    participant Policy as "idlepolicy.CRPolicySource"
    participant Provider as "sandbox.Provider"
    participant Renew as "renewintent.Publisher"
    participant Upstream as "Upstream Sandbox"

    Client->>Proxy: "ServeHTTP()"
    Proxy->>Proxy: "getSandboxHostDefinition()"
    Proxy->>Provider: "ResolveEndpoint()"
    alt Sandbox Paused (Fast Sandbox)
        Provider-->>Proxy: "Resolution Error (Not Ready)"
        Proxy->>Waker: "Wake()"
        Waker->>Policy: "WakeAllowed()"
        Policy-->>Waker: "true (Permitted)"
        Waker->>Provider: "ProbeSandbox() & ResumeSandbox()"
        Provider-->>Waker: "SandboxPhaseReady"
        Waker-->>Proxy: "Ready"
        Proxy->>Provider: "ResolveEndpoint (Retry)"
    end
    Provider-->>Proxy: "EndpointInfo (URL + Headers)"
    Proxy->>Proxy: "signature.CheckIngressSecureAccess()"
    opt Renew Intent Enabled
        Proxy->>Renew: "PublishIntent()"
    end
    Proxy->>Upstream: "RoundTrip() / WebSocketProxy"
    Upstream-->>Proxy: "Response / Frames"
    Proxy-->>Client: "Response"
```
Sources: [components/ingress/pkg/proxy/proxy.go:136-178](), [components/ingress/pkg/wake/wake.go:132-181](), [components/ingress/pkg/idlepolicy/crsource.go:120-124]()

---

# Summary

The OpenSandbox Ingress Gateway is a modular, extensible, and secure reverse proxy that mediates external traffic to dynamic sandbox pods. It supports flexible routing modes, secure signed access, multiple backend providers, auto-renewal publishing, activity tracking, wake-on-access with policy gating, and WebSocket proxying, while incorporating health telemetry to enable robust and scalable sandbox lifecycle management.

Sources: All above sources combined

---

# Page: Code Interpreter Sandbox Image

# Code Interpreter Sandbox Image

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/pkg/flag/flags.go](components/execd/pkg/flag/flags.go)
- [components/execd/pkg/flag/parser.go](components/execd/pkg/flag/parser.go)
- [components/execd/pkg/flag/parser_test.go](components/execd/pkg/flag/parser_test.go)
- [components/execd/pkg/jupyter/execute/deadlock_repro_test.go](components/execd/pkg/jupyter/execute/deadlock_repro_test.go)
- [components/execd/pkg/jupyter/execute/execute.go](components/execd/pkg/jupyter/execute/execute.go)
- [components/execd/pkg/jupyter/execute/execute_test.go](components/execd/pkg/jupyter/execute/execute_test.go)
- [components/execd/pkg/jupyter/execute/types.go](components/execd/pkg/jupyter/execute/types.go)
- [components/execd/pkg/jupyter/execute/zz_generated.deepcopy.go](components/execd/pkg/jupyter/execute/zz_generated.deepcopy.go)
- [components/execd/pkg/runtime/jupyter.go](components/execd/pkg/runtime/jupyter.go)
- [components/execd/pkg/runtime/jupyter_hooks_test.go](components/execd/pkg/runtime/jupyter_hooks_test.go)
- [components/execd/pkg/web/controller/basic_test.go](components/execd/pkg/web/controller/basic_test.go)
- [components/execd/pkg/web/controller/command.go](components/execd/pkg/web/controller/command.go)
- [components/execd/pkg/web/controller/command_test.go](components/execd/pkg/web/controller/command_test.go)
- [components/execd/pkg/web/controller/sse_test.go](components/execd/pkg/web/controller/sse_test.go)
- [sdks/code-interpreter/javascript/tests/contexts.test.mjs](sdks/code-interpreter/javascript/tests/contexts.test.mjs)
- [sdks/code-interpreter/python/src/code_interpreter/adapters/code_adapter.py](sdks/code-interpreter/python/src/code_interpreter/adapters/code_adapter.py)
- [sdks/code-interpreter/python/src/code_interpreter/services/code.py](sdks/code-interpreter/python/src/code_interpreter/services/code.py)
- [sdks/code-interpreter/python/src/code_interpreter/sync/adapters/code_adapter.py](sdks/code-interpreter/python/src/code_interpreter/sync/adapters/code_adapter.py)
- [sdks/code-interpreter/python/src/code_interpreter/sync/services/code.py](sdks/code-interpreter/python/src/code_interpreter/sync/services/code.py)
- [sdks/code-interpreter/python/tests/test_adapter_eager_init.py](sdks/code-interpreter/python/tests/test_adapter_eager_init.py)
- [sdks/code-interpreter/python/tests/test_code_interpreter_proxy_headers.py](sdks/code-interpreter/python/tests/test_code_interpreter_proxy_headers.py)
- [sdks/code-interpreter/python/tests/test_code_service_adapter_streaming.py](sdks/code-interpreter/python/tests/test_code_service_adapter_streaming.py)
- [sdks/code-interpreter/python/tests/test_code_service_adapter_sync_headers.py](sdks/code-interpreter/python/tests/test_code_service_adapter_sync_headers.py)
- [sdks/sandbox/csharp/src/OpenSandbox/Adapters/SseParser.cs](sdks/sandbox/csharp/src/OpenSandbox/Adapters/SseParser.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SseParserTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/SseParserTests.cs)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/server_stream_event_error.py](sdks/sandbox/python/src/opensandbox/api/execd/models/server_stream_event_error.py)

</details>



## Purpose and Scope
This page documents the technical architecture, runtime environment, startup orchestration, version switching mechanics, and integration details of the `opensandbox/code-interpreter` Docker image. This image powers interactive multi-language code execution within OpenSandbox sandboxes, bridging high-level language requests to underlying Jupyter kernels and execution daemons (`execd`).

Sources: `[components/execd/pkg/web/controller/command.go:32-122](), [components/execd/pkg/runtime/jupyter.go:44-76]()`

---

## 1. Multi-Language Runtime Environment & Image Scope

The `opensandbox/code-interpreter` image provisions pre-installed language runtimes at fixed filesystem locations, enabling dynamic version selection via container environment variables.

| Language  | Environment Variable | Supported Versions (Examples)                | Installation Path       |
|-----------|----------------------|----------------------------------------------|------------------------|
| Python    | `PYTHON_VERSION`      | 3.10, 3.11, 3.12, 3.13, 3.14                | `/opt/python/versions`  |
| Java      | `JAVA_VERSION`        | 8, 11, 17, 21                                | `/usr/lib/jvm`         |
| Node.js   | `NODE_VERSION`        | 18, 20, 22                                   | `/opt/node`             |
| Go        | `GO_VERSION`          | 1.23, 1.24, 1.25                            | `/opt/go`               |

These environment variables dictate active toolchains for both direct shell invocations and Jupyter kernel execution. Sandbox template images like `opensandbox/code-interpreter` are excluded from umbrella server versioning and must be pinned explicitly by consumers.

Sources: `[components/execd/pkg/runtime/jupyter.go:44-210](), [components/execd/pkg/flag/parser.go:29-50]()`

---

## 2. Startup Orchestration (`code-interpreter.sh`)

Container bootstrap is controlled by `/opt/code-interpreter/code-interpreter.sh`. The startup script performs the following actions sequentially:

1. **Clone3 Workaround Check**: If `EXECD_CLONE3_COMPAT` is enabled on `amd64` hosts, the script re-executes via `/usr/local/bin/clone3-workaround` to accommodate container runtimes lacking `clone3` syscall support.
2. **Environment Sourcing**: Loads defaults from `/opt/code-interpreter/code-interpreter-env.sh`.
3. **Bashrc Persistence**: Executes environment setup to write environment definitions into `/root/.bashrc` and `EXECD_ENVS`.
4. **Kernel Initialization**: Concurrently provisions Jupyter kernels for Python, Java, Node.js (`tslab`), Go (`gonb`), and Bash.
5. **Jupyter Notebook Daemon**: Launches the Jupyter server on port `44771` with a fixed authentication token, writing server info files to `/tmp/opensandbox-jupyter.*/jpserver-*.json` [components/execd/pkg/runtime/jupyter.go:217-233]().

### Diagram: Natural Language Space to Code Entity Space - Startup and Kernel Initialization

```mermaid
graph TD
    UserSandboxCreateIntent["UserSandboxCreateIntent"] --> ContainerStart["ContainerStart(code-interpreter.sh)"]
    ContainerStart --> CheckEXECD_CLONE3_COMPAT["CheckEXECD_CLONE3_COMPAT"]
    CheckEXECD_CLONE3_COMPAT -- "Enabled" --> ExecClone3Workaround["ExecClone3Workaround(/usr/local/bin/clone3-workaround)"]
    CheckEXECD_CLONE3_COMPAT -- "Disabled" --> SourceEnvScript["SourceEnvScript(code-interpreter-env.sh)"]
    
    SourceEnvScript --> record_env_selection["record_env_selection()"]
    record_env_selection --> ExportPathAndEnvs["ExportPathAndEnvs(EXECD_ENVS)"]
    
    ExportPathAndEnvs --> InitCodeRunner["controller.InitCodeRunner()"]
    InitCodeRunner --> NewController["runtime.NewController()"]
    NewController --> CreateContext["runtime.Controller.CreateContext()"]
    CreateContext --> StartJupyterNotebook["StartJupyterNotebook(port:44771)"]
```

Sources: `[components/execd/pkg/runtime/jupyter.go:217-233](), [components/execd/pkg/flag/parser.go:29-50]()`

---

## 3. Version Switching Mechanism (`code-interpreter-env.sh`)

The script `/opt/code-interpreter/code-interpreter-env.sh` manages language switching:
- Prepends version-specific binaries (e.g., `/opt/python/versions/3.11/bin`) to `PATH`.
- Configures `JAVA_HOME` and `GOROOT` based on selected versions.
- Appends exports to the file specified by `EXECD_ENVS` (default: `/opt/code-interpreter/.execd_envs`).
- The `execd` daemon reads `EXECD_ENVS` on startup via `InitFlags()` `[components/execd/pkg/flag/parser.go:39-134]()` to ensure all spawned commands inherit the correct runtime toolchains.

Sources: `[components/execd/pkg/flag/parser.go:29-50](), [components/execd/pkg/runtime/jupyter.go:217-233]()`

---

## 4. Integration with `execd`, Jupyter, and Code Interpretation Controllers

Inside the sandbox, `execd` serves execution requests via HTTP endpoints. The `CodeInterpretingController` delegates execution and context lifecycle calls to `runtime.Controller` `[components/execd/pkg/runtime/jupyter.go:44-76]()`.

Key methods on `runtime.Controller`:
- `runJupyter(*context.Context, *ExecuteCodeRequest) error`: Provisions or retrieves kernel-backed sessions `[components/execd/pkg/runtime/jupyter.go:44-76]()`.
- `runJupyterCode(*context.Context, *jupyterKernel, *ExecuteCodeRequest) error`: Streams execution results over WebSockets using `execute.Client` `[components/execd/pkg/jupyter/execute/execute.go:37-87]()`.
- `RunCommand()`: Handles shell command execution and background status polling [components/execd/pkg/web/controller/command.go:32-122]().

### Diagram: Natural Language Space to Code Entity Space - Execution Routing & SSE Streaming

```mermaid
graph LR
    ClientSDKCodeRunRequest["ClientSDKCodeRunRequest"] --> CodesAdapterSyncRun["CodesAdapterSync.run()"]
    CodesAdapterSyncRun --> CodeInterpretingControllerRunCode["controller.CodeInterpretingController.RunCode()"]
    CodeInterpretingControllerRunCode --> RuntimeControllerExecute["runtime.Controller.Execute()"]
    RuntimeControllerExecute --> RunJupyterCode["runtime.Controller.runJupyterCode()"]
    RunJupyterCode --> JupyterClientExecuteCodeStream["jupyter.Client.ExecuteCodeStream()"]
    JupyterClientExecuteCodeStream --> JupyterKernelSubsystem["JupyterKernelSubsystem"]
```

Sources: `[components/execd/pkg/web/controller/command.go:32-122](), [components/execd/pkg/runtime/jupyter.go:44-122](), [components/execd/pkg/jupyter/execute/execute.go:182-203]()`

---

## 5. Deployment and Secure Runtime Compatibility

The image integrates across all OpenSandbox runtime backends:
- **Docker Backend**: Runs as a standard container with `EXECD_ENVS` injection.
- **Kubernetes Pools**: Deployed via `Pool` CRDs alongside `task-executor` and `execd` sidecars.
- **Secure Runtimes**: Fully compatible with hardware-isolated runtimes like gVisor and Kata Containers (QEMU/Firecracker).

Sources: `[components/execd/pkg/flag/parser.go:29-50](), [components/execd/pkg/runtime/jupyter.go:217-233]()`

---

# Page: Node Agent (OSEP-0019)

# Node Agent (OSEP-0019)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nodeagent-test.yml](.github/workflows/nodeagent-test.yml)
- [components/nodeagent/Makefile](components/nodeagent/Makefile)
- [components/nodeagent/README.md](components/nodeagent/README.md)
- [components/nodeagent/main.go](components/nodeagent/main.go)
- [components/nodeagent/pkg/marker/marker.go](components/nodeagent/pkg/marker/marker.go)
- [components/nodeagent/pkg/marker/marker_test.go](components/nodeagent/pkg/marker/marker_test.go)
- [components/nodeagent/pkg/registry/registry.go](components/nodeagent/pkg/registry/registry.go)
- [components/nodeagent/pkg/source/vmconsole/source.go](components/nodeagent/pkg/source/vmconsole/source.go)
- [components/nodeagent/pkg/source/vmconsole/source_test.go](components/nodeagent/pkg/source/vmconsole/source_test.go)
- [components/nodeagent/pkg/streamformat/vmconsole.go](components/nodeagent/pkg/streamformat/vmconsole.go)
- [components/nodeagent/pkg/streamformat/vmconsole_test.go](components/nodeagent/pkg/streamformat/vmconsole_test.go)
- [docs/architecture/data-plane/node-agent.md](docs/architecture/data-plane/node-agent.md)
- [docs/guides/node-agent.md](docs/guides/node-agent.md)
- [manifests/charts/node-agent/templates/rbac.yaml](manifests/charts/node-agent/templates/rbac.yaml)

</details>



## Purpose and Scope
The **Node Agent** (`opensandbox-node-agent`) is a Kubernetes DaemonSet component deployed as one pod per Linux node to provide node-level sandbox data collection [manifests/charts/node-agent/Chart.yaml:15-21](). Its primary responsibility is collecting container runtime logs (CRI `stdout` and `stderr`) from the main container (`sandbox`) across all non-pool OpenSandbox pods on the host node, enriching raw log records with precise sandbox identity metadata, and transmitting them durably to external sinks [docs/architecture/data-plane/node-agent.md:6-8](). Initial sink implementations support Alibaba Cloud OSS (Object Storage Service), local file storage, and best-effort standard output streaming [docs/architecture/data-plane/node-agent.md:21-22]().

Introduced via **OSEP-0019**, the Node Agent solves limitations of ad hoc log collection methods by offering a specialized, lifecycle-aware, checkpoint-backed pipeline designed specifically for containerized sandbox workloads [components/nodeagent/README.md:7-9]().

**Key capabilities:**
- Runs as a DaemonSet across Kubernetes cluster nodes [manifests/charts/node-agent/Chart.yaml:15-21]().
- Discovers non-pool sandbox pods by identity (`opensandbox.io/id` label, `sandbox` container) [docs/architecture/data-plane/node-agent.md:36-38]().
- Tails container log streams from the kubelet runtime directory `/var/log/pods` [docs/architecture/data-plane/node-agent.md:40-41]().
- Collects optional syscall events via eBPF [docs/architecture/data-plane/node-agent.md:42-43]().
- Collects optional Firecracker VM console output [docs/architecture/data-plane/node-agent.md:44-45]().
- Enriches log batches with sandbox context (`sandbox_id`, `namespace`, `pod_uid`, `container_name`, `node_name`, `stream`) [docs/architecture/data-plane/node-agent.md:23-24]().
- Implements a modular pipeline architecture (Sources, Queues, Sink) [docs/architecture/data-plane/node-agent.md:30-31]().
- Guarantees at-least-once delivery using local KV store state persistence and ACK-driven read cursors [docs/architecture/data-plane/node-agent.md:22-23]().

Sources: [manifests/charts/node-agent/Chart.yaml:15-21](), [docs/architecture/data-plane/node-agent.md:6-8](), [docs/architecture/data-plane/node-agent.md:21-24](), [docs/architecture/data-plane/node-agent.md:30-31](), [docs/architecture/data-plane/node-agent.md:36-38](), [docs/architecture/data-plane/node-agent.md:40-45](), [components/nodeagent/README.md:7-9]()

---

## Architecture & Pipeline Model

The Node Agent implements a modular ingestion pipeline built upon a component registry (`components/nodeagent/pkg/registry/registry.go`). The architecture decouples data ingestion, record batching, and sink persistence into three primary subsystems [docs/architecture/data-plane/node-agent.md:30-31]():

1.  **Source(s)**: Ingests raw data from runtime artifacts. Available sources include `container-logs`, `syscalls`, and `vm-console` [docs/architecture/data-plane/node-agent.md:40-59]().
2.  **Pipeline**: Aggregates records into batches, enforces memory buffer limits, handles retry orchestration, and forwards batches downstream (`components/nodeagent/pkg/pipeline/pipeline.go`) [docs/architecture/data-plane/node-agent.md:30-34]().
3.  **Sink(s)**: Durable persistence layer. Current implementations include `ossSink` and `fileSink` (`components/nodeagent/pkg/sink/`) [docs/architecture/data-plane/node-agent.md:21-22]().

The agent maintains a `SandboxStore` fed by Kubernetes informers to track local pods labeled with `opensandbox.io/id` [components/nodeagent/main.go:152-158](). Sources like `container-logs` tail log files, handle file rotation events, and update read offsets in a local checkpoint database [docs/architecture/data-plane/node-agent.md:40-41]().

### Diagram: Pipeline Model & Code Entities (Code Entity Space)

```mermaid
graph TD
    subgraph Sources ["components/nodeagent/pkg/source"]
        CRIDir["/var/log/pods/"]
        CLS["containerlogs.Source"]
        Syscalls["syscalls.Source (eBPF)"]
        VMConsole["vmconsole.Source"]
        Store["store.Store (K8s Informer)"]

        CRIDir --> CLS
        CLS --> Store
        Syscalls --> Store
        VMConsole -- "fast-sandbox.json" --> VMConsole
    end
    
    subgraph Pipeline ["components/nodeagent/pkg/pipeline"]
        CLS -- "api.SourceEvent" --> PipelineCore["Pipeline"]
        Syscalls -- "api.SourceEvent" --> PipelineCore
        VMConsole -- "api.SourceEvent" --> PipelineCore
        PipelineCore --> Batcher["Batcher"]
    end
    
    subgraph Sinks ["components/nodeagent/pkg/sink"]
        Batcher --> OSS["oss.Sink"]
        Batcher --> File["file.Sink"]
        OSS -- "api.AckResult" --> PipelineCore
        File -- "api.AckResult" --> PipelineCore
        PipelineCore -- "api.AckResult" --> CLS
        PipelineCore -- "api.AckResult" --> Syscalls
        PipelineCore -- "api.AckResult" --> VMConsole
    end
```

- `containerlogs.Source` tails log files and emits events to `Pipeline` [docs/architecture/data-plane/node-agent.md:40-41]().
- `syscalls.Source` uses eBPF to collect syscall events [docs/architecture/data-plane/node-agent.md:42-43]().
- `vmconsole.Source` collects Firecracker guest serial output [docs/architecture/data-plane/node-agent.md:44-45]().
- `Pipeline` batches events and dispatches them to configured sinks (`oss.Sink` or `file.Sink`) [docs/architecture/data-plane/node-agent.md:30-31]().
- `Sink` components return acknowledgements (`api.AckResult`) allowing sources to commit read offsets via `state.DB` [components/nodeagent/pkg/source/vmconsole/source.go:176-211]().

Sources: [components/nodeagent/pkg/registry/registry.go](), [components/nodeagent/pkg/pipeline/pipeline.go](), [components/nodeagent/pkg/sink/](), [components/nodeagent/pkg/source/containerlogs/](), [components/nodeagent/pkg/source/syscalls/](), [components/nodeagent/pkg/source/vmconsole/](), [components/nodeagent/main.go:152-158](), [docs/architecture/data-plane/node-agent.md:21-22](), [docs/architecture/data-plane/node-agent.md:30-34](), [docs/architecture/data-plane/node-agent.md:40-45](), [docs/architecture/data-plane/node-agent.md:50-59](), [components/nodeagent/pkg/source/vmconsole/source.go:176-211]()

---

## Sandbox Identity Enrichment

To attach execution context to log lines, the Node Agent utilizes a `store.Store` interacting with the Kubernetes API server. This store indexes running pods on the local node and isolates those bearing the `opensandbox.io/id` label [components/nodeagent/main.go:152-158]().

The primary container within these pods is named `sandbox`, and `containerlogs.Source` restricts its tailing scope to this designated container [docs/architecture/data-plane/node-agent.md:36-38](). Using cached Pod metadata, the agent enriches every log record with these fields:

| Field            | Description                                           |
| :--------------- | :---------------------------------------------------- |
| `sandbox_id`     | Unique sandbox identifier (`opensandbox.io/id` label) |
| `namespace`      | Kubernetes namespace of the pod                       |
| `pod_uid`        | Unique Pod UID string                                 |
| `node_name`      | Hostname of the execution node                        |
| `container_name` | Container name (`sandbox`)                            |
| `stream`         | Stream channel (`stdout` or `stderr`)                 |

This metadata model aligns with OpenTelemetry logging conventions.

Sources: [components/nodeagent/main.go:152-158](), [docs/architecture/data-plane/node-agent.md:36-38]()

---

## Checkpoint-Based Durability

The Node Agent guarantees **at-least-once delivery semantics** by maintaining read-offset checkpoints in an on-disk local KV database (`components/nodeagent/pkg/state`) [components/nodeagent/main.go:101-107](). Checkpoints ensure that consumed log bytes are durably recorded before advancing the reader cursor.

### Checkpoint Mechanics:
-   **State Persistence:** Read offsets, device/inode fingerprints, hash prefixes, and ACK tokens are stored inside `config.StateDir` [components/nodeagent/pkg/source/vmconsole/source.go:106-124]().
-   **Acknowledgements (`api.AckToken`):** The source advances its internal offset only after receiving an explicit success acknowledgment from the sink, tying file readers directly to delivery confirmation [components/nodeagent/pkg/source/vmconsole/source.go:176-211]().
-   **Rotation Handling:** The agent tracks inode and device attributes alongside content hash prefixes to handle log rotation safely without offset loss [components/nodeagent/pkg/source/vmconsole/source.go:398-405]().

### Diagram: Durability Flow Sequence

```mermaid
sequenceDiagram
    participant Source as "Source (e.g., vmconsole.Source)"
    participant Pipeline as "Pipeline"
    participant Sink as "Sink (e.g., oss.Sink)"
    participant DB as "state.DB"
    
    Source->>Source: "ReadNewData"
    Source->>Pipeline: "SendBatchOfRecords (api.SourceEvent)"
    Pipeline->>Sink: "ForwardBatchToSink"
    Sink-->>Pipeline: "AcknowledgeSuccess (api.AckResult)"
    Pipeline->>Source: "ReturnAckResult"
    Source->>DB: "CommitOffsetsCheckpoint (source.save)"
```

Sources: [components/nodeagent/main.go:101-107](), [components/nodeagent/pkg/source/vmconsole/source.go:106-124](), [components/nodeagent/pkg/source/vmconsole/source.go:176-211](), [components/nodeagent/pkg/source/vmconsole/source.go:398-405]()

---

## Sink Implementations

### OSS Sink (Alibaba Cloud OSS)
The `oss.Sink` implements durable cloud storage using the Alibaba Cloud OSS `AppendObject` API, enabling low-latency cloud object appends [docs/guides/node-agent.md:77-78](). On startup, it validates bucket configurations to ensure compatibility with append-only requirements (versioning and WORM policies must be disabled) [docs/guides/node-agent.md:103-106]().

### File Sink
The `file.Sink` provides local filesystem durability, supporting two operational modes [docs/guides/node-agent.md:55-56]():
1.  **Stdout Mode:** When unconfigured with a path, records stream to standard output for integration with other collectors.
2.  **Durable Local File Mode:** Writes records into structured directories supporting local rotation and retention [docs/guides/node-agent.md:55-56]().

Sources: [docs/guides/node-agent.md:55-56](), [docs/guides/node-agent.md:77-78](), [docs/guides/node-agent.md:103-106]()

---

## Deployment & Configuration

The Node Agent is deployed as a Kubernetes DaemonSet via the `node-agent` Helm chart, ensuring complete coverage across cluster nodes [docs/guides/node-agent.md:6-8]().

### Configuration Parameters
Configuration is managed via Helm values:
-   `config.sources`: Enabled ingestion sources (e.g., `container-logs`, `syscalls`, `vm-console`) [docs/guides/node-agent.md:116-119](), [docs/guides/node-agent.md:136-138]()
-   `sink.type`: Sink backend selector (`file` or `oss`) [docs/guides/node-agent.md:53-54](), [docs/guides/node-agent.md:93-94]()
-   `config.stateDir`: Host path for local KV checkpoint storage [docs/guides/node-agent.md:14-15]()
-   `config.clusterID`: Unique identifier for the cluster, used in record paths [docs/guides/node-agent.md:45-47]()
-   `hostPaths.vmConsole`: Path to Firecracker VM console logs for `vm-console` source [docs/guides/node-agent.md:139-140]()

### RBAC and Permissions
The DaemonSet requires cluster permissions including `list` and `watch` access for `Pods` when `container-logs` or `syscalls` sources are enabled [manifests/charts/node-agent/templates/rbac.yaml:12-14](). When only `vm-console` is enabled, no Kubernetes RBAC is required [components/nodeagent/main.go:136-137](), [docs/guides/node-agent.md:142-143](). Host volume mounts are required for `/var/log/pods`, `/var/lib/opensandbox/nodeagent`, `/sys/fs/cgroup`, and `/sys/kernel/tracing` depending on enabled sources [docs/guides/node-agent.md:14-15](), [docs/guides/node-agent.md:122-125](), [docs/guides/node-agent.md:139-140]().

Sources: [docs/guides/node-agent.md:6-8](), [docs/guides/node-agent.md:14-15](), [docs/guides/node-agent.md:45-47](), [docs/guides/node-agent.md:53-54](), [docs/guides/node-agent.md:93-94](), [docs/guides/node-agent.md:116-119](), [docs/guides/node-agent.md:122-125](), [docs/guides/node-agent.md:136-143](), [manifests/charts/node-agent/templates/rbac.yaml:12-14](), [components/nodeagent/main.go:136-137]()

---

## Summary Diagram: Node Agent Integration into OpenSandbox (Code & System Space)

```mermaid
graph TD
    subgraph KubernetesNode ["Kubernetes Node"]
        NodeAgentPod["opensandbox-node-agent DaemonSet Pod"]
        PodSandbox["OpenSandbox Pod sandbox container"]
        KubeletLogs["Kubelet CRI Log Directory /var/log/pods/..."]
        FirecrackerLogs["Firecracker VM Console Logs /var/lib/fast-sandbox/firecracker/..."]
        HostCgroup["Host cgroup v2 hierarchy /sys/fs/cgroup"]
        HostTracefs["Host tracefs /sys/kernel/tracing"]

        PodSandbox --> KubeletLogs
        NodeAgentPod -- "tail container logs" --> KubeletLogs
        NodeAgentPod -- "read VM console" --> FirecrackerLogs
        NodeAgentPod -- "eBPF syscalls" --> HostCgroup
        NodeAgentPod -- "eBPF syscalls" --> HostTracefs
        NodeAgentPod -- "SandboxStore cache" --> KubernetesAPI["Kubernetes API Server"]

        NodeAgentPod -- "emit batches" --> OSS["Alibaba Cloud OSS"]
        NodeAgentPod -- "optionally via fileSink" --> LocalFS["Local Filesystem"]
    end
```

Sources: [docs/architecture/data-plane/node-agent.md:40-45](), [docs/guides/node-agent.md:122-125](), [docs/guides/node-agent.md:139-140]()

---

## References
-   Node Agent Registry: `components/nodeagent/pkg/registry/registry.go` [components/nodeagent/pkg/registry/registry.go]()
-   VM Console Source: `components/nodeagent/pkg/source/vmconsole/source.go` [components/nodeagent/pkg/source/vmconsole/source.go]()
-   Node Agent Helm Chart: `manifests/charts/node-agent/` [manifests/charts/node-agent/]()
-   Node Agent Documentation: `docs/architecture/data-plane/node-agent.md` [docs/architecture/data-plane/node-agent.md]()
-   Node Agent Configuration Guide: `docs/guides/node-agent.md` [docs/guides/node-agent.md]()

Sources: [components/nodeagent/pkg/registry/registry.go](), [components/nodeagent/pkg/source/vmconsole/source.go](), [manifests/charts/node-agent/](), [docs/architecture/data-plane/node-agent.md](), [docs/guides/node-agent.md]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/uv.lock](cli/uv.lock)
- [docs/package.json](docs/package.json)
- [docs/pnpm-lock.yaml](docs/pnpm-lock.yaml)
- [docs/sdks/csharp.md](docs/sdks/csharp.md)
- [docs/sdks/go.md](docs/sdks/go.md)
- [docs/sdks/javascript.md](docs/sdks/javascript.md)
- [docs/sdks/kotlin.md](docs/sdks/kotlin.md)
- [docs/sdks/python.md](docs/sdks/python.md)
- [sdks/Directory.Build.props](sdks/Directory.Build.props)
- [sdks/code-interpreter/javascript/package.json](sdks/code-interpreter/javascript/package.json)
- [sdks/code-interpreter/python/pyproject.toml](sdks/code-interpreter/python/pyproject.toml)
- [sdks/code-interpreter/python/uv.lock](sdks/code-interpreter/python/uv.lock)
- [sdks/mcp/sandbox/python/pyproject.toml](sdks/mcp/sandbox/python/pyproject.toml)
- [sdks/mcp/sandbox/python/uv.lock](sdks/mcp/sandbox/python/uv.lock)
- [sdks/package.json](sdks/package.json)
- [sdks/pnpm-lock.yaml](sdks/pnpm-lock.yaml)
- [sdks/sandbox/csharp/README.md](sdks/sandbox/csharp/README.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Core/Constants.cs](sdks/sandbox/csharp/src/OpenSandbox/Core/Constants.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ConstantsTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/ConstantsTests.cs)
- [sdks/sandbox/go/README.md](sdks/sandbox/go/README.md)
- [sdks/sandbox/go/constants.go](sdks/sandbox/go/constants.go)
- [sdks/sandbox/go/constants_test.go](sdks/sandbox/go/constants_test.go)
- [sdks/sandbox/javascript/README.md](sdks/sandbox/javascript/README.md)
- [sdks/sandbox/javascript/package.json](sdks/sandbox/javascript/package.json)
- [sdks/sandbox/javascript/src/core/constants.ts](sdks/sandbox/javascript/src/core/constants.ts)
- [sdks/sandbox/javascript/tests/connection.test.mjs](sdks/sandbox/javascript/tests/connection.test.mjs)
- [sdks/sandbox/kotlin/README.md](sdks/sandbox/kotlin/README.md)
- [sdks/sandbox/kotlin/gradle.properties](sdks/sandbox/kotlin/gradle.properties)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfigUserAgentTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfigUserAgentTest.kt)
- [sdks/sandbox/python/README.md](sdks/sandbox/python/README.md)
- [sdks/sandbox/python/pyproject.toml](sdks/sandbox/python/pyproject.toml)
- [sdks/sandbox/python/src/opensandbox/config/connection.py](sdks/sandbox/python/src/opensandbox/config/connection.py)
- [sdks/sandbox/python/src/opensandbox/config/connection_sync.py](sdks/sandbox/python/src/opensandbox/config/connection_sync.py)
- [sdks/sandbox/python/tests/test_connection_config.py](sdks/sandbox/python/tests/test_connection_config.py)
- [sdks/sandbox/python/uv.lock](sdks/sandbox/python/uv.lock)
- [server/pyproject.toml](server/pyproject.toml)
- [server/uv.lock](server/uv.lock)
- [tests/javascript/package.json](tests/javascript/package.json)
- [tests/javascript/pnpm-lock.yaml](tests/javascript/pnpm-lock.yaml)
- [tests/python/pyproject.toml](tests/python/pyproject.toml)
- [tests/python/uv.lock](tests/python/uv.lock)

</details>



OpenSandbox provides a multi-language SDK ecosystem designed to offer a consistent developer experience across Python, JavaScript/TypeScript, Kotlin/Java, C#, and Go. These SDKs abstract the complexities of the underlying architecture and provide high-level domain models for sandbox lifecycle management, command execution, filesystem operations, and network policy control.

---

## Multi-Language SDK Landscape

The OpenSandbox client SDKs are organized in a layered architecture:

- **Generated Layer:** All SDKs are founded on API clients generated from the OpenAPI specification files, primarily `specs/sandbox-lifecycle.yml` for lifecycle operations. This layer ensures type safety and API schema adherence.
- **Handwritten Layer:** On top of generated clients, each SDK implements hand-crafted idiomatic abstractions including the `Sandbox` domain model, connection configuration, typed error handling, command/filesystem/egress adapters, and transport layers with retries and timeouts.

| Language | Primary Domain Class | Key Features |
|----------|---------------------|--------------|
| **Python** | `Sandbox`, `SandboxSync` | Async and synchronous APIs, Pydantic validation, rich error modeling, client-side sandbox pooling, retry-enabled transports. For details, see [Python SDK](#5.1). |
| **JavaScript/TypeScript** | `Sandbox` | TypeScript with openapi-fetch integration, SSE streaming for command output, asynchronous and Promise-based APIs, built-in client pool with Redis store support. For details, see [JavaScript/TypeScript SDK](#5.2). |
| **Kotlin/Java** | `Sandbox` | Strong typing, connection pooling, coroutine-compatible, detailed lifecycle management, retry interceptors, Redis-backed coordination for client pools. For details, see [Kotlin/Java SDK](#5.3). |
| **Go** | `SandboxManager` | Streaming-first design, low-level HTTP and execd clients, retry logic per OSEP-0017, pooling, egress controls, idiomatic Go concurrency patterns. For details, see [Go SDK](#5.4). |
| **C# (.NET)** | `Sandbox` | Async/await compatibility, strongly-typed models, commands adapter, client-side low-level execd and egress control models, code-interpreter SDK. For details, see [C# SDK](#5.5). |

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:37-117](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-87]()

---

## Shared Sandbox Protocol

OpenSandbox SDKs communicate with two main protocol surfaces:

1. **Lifecycle API (Server-side):** This REST API is managed by the OpenSandbox server and handles sandbox CRUD operations, pause/resume, snapshotting, and expiration renewals.
2. **Execd API (Sandbox Data Plane):** This protocol connects directly to the `execd` daemon running inside sandbox containers over port `44772`, providing command execution, PTY sessions, file transfers, and Server-Sent Events (SSE) log streams.

Sources: [docs/sdks/go.md:10-14](), [docs/sdks/python.md:6-14]()

---

## System Architecture: SDK to Code Entity Mapping

This diagram bridges natural language architectural concepts to concrete code entities across the client SDK layers:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_Sandbox["SandboxClient"]
        N_Config["ConnectionSettings"]
    end

    subgraph "CodeEntitySpace"
        U["Sandbox opensandbox/sandbox"]
        UC["ConnectionConfig opensandbox/config/connection.py"]
        HP["HttpClientProvider HttpClientProvider.kt"]
        AD["CommandsAdapter commands.py"]
    end

    N_Sandbox --> U
    N_Config --> UC
    U --> UC
    UC --> HP
    U --> AD
```

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:38-85](), [sdks/sandbox/python/src/opensandbox/config/connection.py:36-107]()

---

## Configuration and Error Handling Mapping

This diagram maps the natural language concepts of request retries and exception mapping to their underlying code implementations:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Retry["RetryPolicyAndTransport"]
        NL_Error["ErrorConversionMapping"]
    end

    subgraph "CodeEntitySpace"
        RP["RetryPolicy opensandbox/transport/retry.py"]
        RAT["RetryAsyncTransport opensandbox/transport/transport.py"]
        EC["ExceptionConverter opensandbox/exceptions.py"]
        SE["SandboxException opensandbox/exceptions.py"]
    end

    NL_Retry --> RP
    NL_Retry --> RAT
    NL_Error --> EC
    EC --> SE
```

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:103-110](), [sdks/sandbox/python/pyproject.toml:44-52]()

---

## Core SDK Concepts

### Connection Configuration

All SDKs provide a `ConnectionConfig` or `ConnectionConfigSync` abstraction that centralizes HTTP transport options, authentication API keys, request timeouts, user-agent strings, custom headers, endpoint caching, and retry policies. For configuration details, see [Python SDK](#5.1) or [Kotlin/Java SDK](#5.3).

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-87](), [sdks/sandbox/python/src/opensandbox/config/connection.py:37-117]()

### Model Conversion & Error Handling

SDKs maintain strict separation between generated API wire models and handwritten domain models. An internal exception mapping layer normalizes HTTP error codes and response payloads into structured exceptions (`SandboxApiException`, `SandboxRateLimitException`, etc.).

Sources: [docs/sdks/kotlin.md:40-75](), [docs/sdks/python.md:32-72]()

### Client-Side Sandbox Pool

The client-side sandbox pool abstraction (OSEP-0005) maintains pre-warmed sandbox references to minimize cold-start latency. It supports in-memory and Redis-backed stores, configurable acquisition policies, and staged warmup controls. For details, see [Client-Side Sandbox Pool](#5.6).

Sources: [docs/sdks/python.md:100-108](), [docs/sdks/javascript.md:144-150]()

### Telemetry & Tracing

SDKs optionally report sandbox creation latency and lifecycle metrics via fire-and-forget telemetry headers or payloads. OpenTelemetry tracing hooks are available for distributed context propagation across pool warmup and request paths. For details, see [SDK Telemetry & Tracing](#5.8).

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:55-74](), [sdks/sandbox/python/src/opensandbox/config/connection.py:130-141]()

### Code Interpreter SDK

Specialized sub-SDKs build on top of core sandbox clients to provide stateful multi-language code execution and Jupyter kernel protocol integrations across Python, JavaScript, and Kotlin/Java.

Sources: [sdks/code-interpreter/python/pyproject.toml:1-25]()

---

## Related Child Pages

- [Python SDK](#5.1) — Detailed async/sync APIs, `Sandbox`/`SandboxSync`, command and filesystem adapters, pool store, retry transport.
- [JavaScript/TypeScript SDK](#5.2) — Lifecycle client, `sandbox.ts`, commands adapter, execd client, health adapter, typed models, and code interpreter layer.
- [Kotlin/Java SDK](#5.3) — JVM idiomatic `Sandbox` domain model, `ConnectionConfig`, adapter factory, retry logic, Coroutine support, Redis-backed pool.
- [Go SDK](#5.4) — High-performance Go sandbox manager, execd client, streaming APIs, retry policies, pool management.
- [C# SDK](#5.5) — .NET async/await support with `Sandbox` class, command adapters, egress lifecycle tests, and code-interpreter integration.
- [Client-Side Sandbox Pool](#5.6) — Client-side sandbox pool state machine, pool config, Redis and in-memory stores, warmup strategies, and lifecycle metrics.
- [MCP Server](#5.7) — Model Context Protocol server exposing sandbox lifecycle, command, and file tools to MCP clients.
- [SDK Telemetry & Tracing](#5.8) — SDK user-agent formats, lifecycle metrics, tracing hooks, and cross-language pool warmup tracing.
- [Command, Filesystem & Isolated Session APIs](#5.9) — Cross-language API reference for execd-facing adapters: command/stream, filesystem operations, and isolated sessions.

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:37-180](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-153]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/sandbox/javascript/src/models/execution.ts](sdks/sandbox/javascript/src/models/execution.ts)
- [sdks/sandbox/javascript/src/models/executionEventDispatcher.ts](sdks/sandbox/javascript/src/models/executionEventDispatcher.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/LifecycleModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/LifecycleModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/models/SandboxLifecycleModelsTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/models/SandboxLifecycleModelsTest.kt)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/command_execution.py](sdks/sandbox/python/src/opensandbox/adapters/converter/command_execution.py)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/exception_converter.py](sdks/sandbox/python/src/opensandbox/adapters/converter/exception_converter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/execution_converter.py](sdks/sandbox/python/src/opensandbox/adapters/converter/execution_converter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/execution_event_dispatcher.py](sdks/sandbox/python/src/opensandbox/adapters/converter/execution_event_dispatcher.py)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/response_handler.py](sdks/sandbox/python/src/opensandbox/adapters/converter/response_handler.py)
- [sdks/sandbox/python/src/opensandbox/adapters/converter/sandbox_model_converter.py](sdks/sandbox/python/src/opensandbox/adapters/converter/sandbox_model_converter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py](sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py)
- [sdks/sandbox/python/src/opensandbox/api/egress/api/credential_vault/post_credential_vault.py](sdks/sandbox/python/src/opensandbox/api/egress/api/credential_vault/post_credential_vault.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_command.py](sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_command.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/filesystem/download_file.py](sdks/sandbox/python/src/opensandbox/api/execd/api/filesystem/download_file.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/filesystem/list_directory.py](sdks/sandbox/python/src/opensandbox/api/execd/api/filesystem/list_directory.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/replace_file_content_item.py](sdks/sandbox/python/src/opensandbox/api/execd/models/replace_file_content_item.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/run_command_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/run_command_request.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/run_command_request_envs.py](sdks/sandbox/python/src/opensandbox/api/execd/models/run_command_request_envs.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/post_sandboxes.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/post_sandboxes.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/__init__.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/__init__.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/create_sandbox_request.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/create_sandbox_request.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/credential_proxy_config.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/credential_proxy_config.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/sandbox_lifecycle.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/sandbox_lifecycle.py)
- [sdks/sandbox/python/src/opensandbox/exceptions/__init__.py](sdks/sandbox/python/src/opensandbox/exceptions/__init__.py)
- [sdks/sandbox/python/src/opensandbox/exceptions/sandbox.py](sdks/sandbox/python/src/opensandbox/exceptions/sandbox.py)
- [sdks/sandbox/python/src/opensandbox/models/execd.py](sdks/sandbox/python/src/opensandbox/models/execd.py)
- [sdks/sandbox/python/src/opensandbox/sandbox.py](sdks/sandbox/python/src/opensandbox/sandbox.py)
- [sdks/sandbox/python/src/opensandbox/services/sandbox.py](sdks/sandbox/python/src/opensandbox/services/sandbox.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/converter/execution_event_dispatcher.py](sdks/sandbox/python/src/opensandbox/sync/adapters/converter/execution_event_dispatcher.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/sandboxes_adapter.py](sdks/sandbox/python/src/opensandbox/sync/adapters/sandboxes_adapter.py)
- [sdks/sandbox/python/src/opensandbox/sync/sandbox.py](sdks/sandbox/python/src/opensandbox/sync/sandbox.py)
- [sdks/sandbox/python/src/opensandbox/sync/services/sandbox.py](sdks/sandbox/python/src/opensandbox/sync/services/sandbox.py)
- [sdks/sandbox/python/src/opensandbox/transport/_async_retry.py](sdks/sandbox/python/src/opensandbox/transport/_async_retry.py)
- [sdks/sandbox/python/src/opensandbox/transport/_classify.py](sdks/sandbox/python/src/opensandbox/transport/_classify.py)
- [sdks/sandbox/python/src/opensandbox/transport/_decision.py](sdks/sandbox/python/src/opensandbox/transport/_decision.py)
- [sdks/sandbox/python/src/opensandbox/transport/_sync_retry.py](sdks/sandbox/python/src/opensandbox/transport/_sync_retry.py)
- [sdks/sandbox/python/src/opensandbox/transport/retry.py](sdks/sandbox/python/src/opensandbox/transport/retry.py)
- [sdks/sandbox/python/tests/test_converters_and_error_handling.py](sdks/sandbox/python/tests/test_converters_and_error_handling.py)
- [sdks/sandbox/python/tests/test_models_stability.py](sdks/sandbox/python/tests/test_models_stability.py)
- [sdks/sandbox/python/tests/test_retry_decision.py](sdks/sandbox/python/tests/test_retry_decision.py)
- [sdks/sandbox/python/tests/test_retry_policy.py](sdks/sandbox/python/tests/test_retry_policy.py)
- [sdks/sandbox/python/tests/test_retry_transport.py](sdks/sandbox/python/tests/test_retry_transport.py)
- [sdks/sandbox/python/tests/test_sandbox_business_logic.py](sdks/sandbox/python/tests/test_sandbox_business_logic.py)
- [sdks/sandbox/python/tests/test_sandbox_service_adapter_lifecycle.py](sdks/sandbox/python/tests/test_sandbox_service_adapter_lifecycle.py)
- [sdks/sandbox/python/tests/test_sandbox_sync_business_logic.py](sdks/sandbox/python/tests/test_sandbox_sync_business_logic.py)
- [sdks/sandbox/python/tests/test_sandbox_sync_service_adapter_lifecycle.py](sdks/sandbox/python/tests/test_sandbox_sync_service_adapter_lifecycle.py)
- [sdks/sandbox/python/tests/test_template_adapter.py](sdks/sandbox/python/tests/test_template_adapter.py)
- [sdks/sandbox/python/tests/test_wake_retry_transport.py](sdks/sandbox/python/tests/test_wake_retry_transport.py)

</details>



The purpose of this page is to document the `opensandbox` Python SDK, which provides asynchronous (`Sandbox`) [sdks/sandbox/python/src/opensandbox/sandbox.py:101-110]() and synchronous (`SandboxSync`) [sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-90]() clients for managing secure, isolated container environments. Its scope covers lifecycle orchestration, command execution, filesystem access, egress networking, error conversion, connection configuration, retry transport, and client-side pooling.

Sources: 
[sdks/sandbox/python/src/opensandbox/sandbox.py:101-110](), 
[sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-90]()

---

## Architecture & Data Flow

The SDK is architected as layered abstractions separating user-facing domain logic from protocol-level communications and transport retries:
- **User Space**: Entrypoint classes `Sandbox` [sdks/sandbox/python/src/opensandbox/sandbox.py:101-149]() (async) and `SandboxSync` [sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-129]() (blocking) expose high-level domain operations.
- **Service Layer**: Protocol interfaces defining capabilities: `Commands`, `Filesystem`, `Sandboxes`, `Diagnostics`, `Metrics`, `Egress`, `CredentialVault`, and `IsolationService` [sdks/sandbox/python/src/opensandbox/sandbox.py:154-168]().
- **Adapter Layer**: Concrete implementations adapting OpenSandbox REST APIs generated via `openapi-python-client`, handling model conversions and exception mapping [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:89-148](), [sdks/sandbox/python/src/opensandbox/sync/adapters/sandboxes_adapter.py:74-121]().
- **Transport & Resilience**: Network transport layer with retry policies and error classification (OSEP-0017), implemented via `RetryAsyncTransport` and `RetrySyncTransport` [sdks/sandbox/python/src/opensandbox/transport/_async_retry.py:102-137]().

### Python SDK Entity Mapping Diagram

```mermaid
graph TD
    subgraph "UserSpace"
        SBX["Sandbox"]
        SBX_SYNC["SandboxSync"]
    end

    subgraph "ServiceLayer"
        CMD["Commands"]
        FS["Filesystem"]
        LIFECYCLE["Sandboxes"]
        EG["Egress"]
        MET["Metrics"]
        DIAG["Diagnostics"]
        CRED["CredentialVault"]
        ISO["IsolationService"]
    end

    subgraph "AdapterLayer"
        CMD_ADAPT["CommandsAdapter"]
        SBX_ADAPT["SandboxesAdapter"]
        FS_ADAPT["FilesystemAdapter"]
        EG_ADAPT["EgressAdapter"]
        CONV["SandboxModelConverter"]
        EXC_CONV["ExceptionConverter"]
    end

    subgraph "ResilientTransport"
        RAT["RetryAsyncTransport"]
        RST["RetrySyncTransport"]
        POLICY["RetryPolicy"]
    end

    subgraph "TransportProtocol"
        HTTPX["httpxClient"]
        API_GEN["GeneratedApiClients"]
    end

    SBX --> CMD
    SBX --> FS
    SBX --> LIFECYCLE
    SBX --> ISO
    SBX --> EG
    SBX --> MET
    SBX --> DIAG
    SBX --> CRED

    SBX_SYNC --> CMD
    SBX_SYNC --> FS
    SBX_SYNC --> LIFECYCLE
    SBX_SYNC --> ISO
    SBX_SYNC --> EG
    SBX_SYNC --> MET
    SBX_SYNC --> DIAG
    SBX_SYNC --> CRED

    CMD --> CMD_ADAPT
    FS --> FS_ADAPT
    LIFECYCLE --> SBX_ADAPT
    EG --> EG_ADAPT

    CMD_ADAPT --> CONV
    SBX_ADAPT --> CONV
    FS_ADAPT --> CONV
    EG_ADAPT --> CONV

    CONV --> API_GEN
    API_GEN --> RAT
    API_GEN --> RST
    RAT --> HTTPX
    RST --> HTTPX
    RAT -.-> POLICY
    RST -.-> POLICY
    
    CMD_ADAPT --> EXC_CONV
    SBX_ADAPT --> EXC_CONV
    FS_ADAPT --> EXC_CONV
    EG_ADAPT --> EXC_CONV
```

Sources:  
[sdks/sandbox/python/src/opensandbox/sandbox.py:101-149](),  
[sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-129](),  
[sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:89-148](),  
[sdks/sandbox/python/src/opensandbox/sync/adapters/sandboxes_adapter.py:74-121](),
[sdks/sandbox/python/src/opensandbox/transport/_async_retry.py:102-137]()

---

## Connection Configuration & Retry Transport

Connection parameters are encapsulated in `ConnectionConfig` (async) and `ConnectionConfigSync` (sync), governing:
- Base domain and endpoint resolution [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:134-141]().
- API key authentication via the `OPEN-SANDBOX-API-KEY` header [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:121-138]().
- Transport timeouts, limits, and redirect settings.
- Endpoint caching configuration (`AsyncEndpointCache`, `EndpointCache`) [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:110-119]().

Transport resilience is implemented through `RetryAsyncTransport` and `RetrySyncTransport` [sdks/sandbox/python/src/opensandbox/transport/_async_retry.py:102-137](), adhering to OSEP-0017 retry rules for transient network errors (DNS resolution failures, TCP resets, connection timeouts). Readiness polling uses `ReadinessBudget` to bound check execution times, validate polling intervals, and fail fast on authentication errors [sdks/sandbox/python/src/opensandbox/sandbox.py:37-40]().

Sources:
[sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:99-154](),
[sdks/sandbox/python/src/opensandbox/transport/_async_retry.py:102-137](),
[sdks/sandbox/python/src/opensandbox/sandbox.py:37-40]()

---

## Core SDK Classes: Sandbox & SandboxSync

### Sandbox (Async)
`Sandbox` [sdks/sandbox/python/src/opensandbox/sandbox.py:101-149]() is the primary asynchronous client. It exposes methods for:
- Lifecycle operations (`create`, `destroy`, `pause`, `resume`, `renew_expiration`) [sdks/sandbox/python/src/opensandbox/sandbox.py:119-121]().
- Execution services (`commands.run()`, streaming outputs) [sdks/sandbox/python/src/opensandbox/sandbox.py:117]().
- Filesystem operations (`files.write_file()`, `files.read_file()`) [sdks/sandbox/python/src/opensandbox/sandbox.py:115]().
- Health monitoring (`is_healthy()`, `check_ready()`) [sdks/sandbox/python/src/opensandbox/sandbox.py:120]().
- Diagnostics and metrics retrieval.

### SandboxSync (Blocking)
`SandboxSync` [sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-129]() provides a synchronous blocking counterpart executing all calls in the current thread without requiring an `asyncio` event loop [sdks/sandbox/python/src/opensandbox/sync/sandbox.py:78-79]().

Sources:
[sdks/sandbox/python/src/opensandbox/sandbox.py:101-186](),
[sdks/sandbox/python/src/opensandbox/sync/sandbox.py:73-165]()

---

## Adapters & Converters

The adapter layer decouples internal domain logic from generated API specs via concrete adapter implementations and model converters:
- `SandboxesAdapter` / `SandboxesAdapterSync` [sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:89-190](), [sdks/sandbox/python/src/opensandbox/sync/adapters/sandboxes_adapter.py:74-142]() manage lifecycle REST endpoints.
- `CommandsAdapter` / `FilesystemAdapter` / `EgressAdapter` handle runtime operations routed via execd or egress sidecar.
- `SandboxModelConverter` [sdks/sandbox/python/src/opensandbox/adapters/converter/sandbox_model_converter.py:73-114]() translates between `openapi-python-client` attrs models and domain dataclasses.
- `ExecutionConverter` and `FilesystemModelConverter` manage domain-specific data mapping [sdks/sandbox/python/tests/test_converters_and_error_handling.py:33-40]().

Sources:
[sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:89-190](),
[sdks/sandbox/python/src/opensandbox/adapters/converter/sandbox_model_converter.py:73-114](),
[sdks/sandbox/python/tests/test_converters_and_error_handling.py:33-40]()

---

## Error Handling & Exception Conversion

`ExceptionConverter` maps API error responses and HTTP transport exceptions into domain exceptions [sdks/sandbox/python/tests/test_converters_and_error_handling.py:28-128]():
- `parse_sandbox_error()` parses error JSON payloads into structured `SandboxError` objects [sdks/sandbox/python/tests/test_converters_and_error_handling.py:68-83]().
- `handle_api_error()` inspects response status codes, raising `SandboxRateLimitException` on `429` (with `Retry-After` parsing) and `SandboxApiException` on other failures [sdks/sandbox/python/tests/test_converters_and_error_handling.py:90-144]().
- Distinguishes retryable network/timeout exceptions (`SandboxConnectionException`, `SandboxTimeoutException`) [sdks/sandbox/python/tests/test_converters_and_error_handling.py:151-165]().

Sources:
[sdks/sandbox/python/tests/test_converters_and_error_handling.py:28-209]()

---

## Pool Store & Client-Side Pooling

OpenSandbox implements client-side pooling (OSEP-0005) via `SandboxPoolAsync` and `SandboxPoolSync` to minimize cold-start latency:
- State stores: `InMemoryPoolStateStore` (single-process testing) and `RedisPoolStateStore` (distributed Redis-backed production use).
- Features staged asynchronous warmup (OSEP-0021), acquire policies (`AcquirePolicy.FAIL_FAST`), pool sizing caps (`max_idle`), and automatic replenishment loops.

Sources:
[sdks/sandbox/python/src/opensandbox/sandbox.py:101-110]()

---

## Natural Language to Code Entity Space Mapping

The following diagrams bridge natural language SDK concepts to concrete code symbols.

### Diagram 1: SDK Capabilities to Code Entities

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        NL_SBX["AsyncSandboxLifecycle"]
        NL_FS["FilesystemManagement"]
        NL_CMD["CommandExecution"]
        NL_POOL["ClientSideSandboxPool"]
    end

    subgraph "CodeEntitySpace"
        CE_SBX["Sandbox"]
        CE_FS["FilesystemAdapter"]
        CE_CMD["CommandsAdapter"]
        CE_POOL["SandboxPoolAsync"]
    end

    NL_SBX --> CE_SBX
    NL_FS --> CE_FS
    NL_CMD --> CE_CMD
    NL_POOL --> CE_POOL
```

Sources:  
[sdks/sandbox/python/src/opensandbox/sandbox.py:101-149](),  
[sdks/sandbox/python/src/opensandbox/adapters/sandboxes_adapter.py:88-147]()

### Diagram 2: Error Handling & Conversion Mapping

```mermaid
flowchart LR
    subgraph "ErrorConcepts"
        EC_HTTP["HTTPResponseError"]
        EC_RATE["RateLimit429"]
        EC_NET["ConnectionTimeout"]
    end

    subgraph "ConverterClasses"
        CC_PARSE["parse_sandbox_error"]
        CC_HANDLE["handle_api_error"]
        CC_EXC["ExceptionConverter"]
    end

    subgraph "DomainExceptions"
        DE_API["SandboxApiException"]
        DE_RATE["SandboxRateLimitException"]
        DE_CONN["SandboxConnectionException"]
    end

    EC_HTTP --> CC_HANDLE
    EC_RATE --> CC_HANDLE
    EC_NET --> CC_EXC
    CC_HANDLE --> DE_API
    CC_HANDLE --> DE_RATE
    CC_EXC --> DE_CONN
```

Sources:  
[sdks/sandbox/python/tests/test_converters_and_error_handling.py:28-165]()

---

# Page: JavaScript/TypeScript SDK

# JavaScript/TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/code-interpreter/csharp/tests/OpenSandbox.CodeInterpreter.Tests/DataPlaneAuthTests.cs](sdks/code-interpreter/csharp/tests/OpenSandbox.CodeInterpreter.Tests/DataPlaneAuthTests.cs)
- [sdks/code-interpreter/javascript/src/adapters/openapiError.ts](sdks/code-interpreter/javascript/src/adapters/openapiError.ts)
- [sdks/code-interpreter/javascript/src/factory/defaultAdapterFactory.ts](sdks/code-interpreter/javascript/src/factory/defaultAdapterFactory.ts)
- [sdks/code-interpreter/javascript/src/interpreter.ts](sdks/code-interpreter/javascript/src/interpreter.ts)
- [sdks/code-interpreter/javascript/src/transport.ts](sdks/code-interpreter/javascript/src/transport.ts)
- [sdks/code-interpreter/javascript/tests/data-plane-auth.test.mjs](sdks/code-interpreter/javascript/tests/data-plane-auth.test.mjs)
- [sdks/code-interpreter/javascript/tests/interpreter.healthcheck.test.mjs](sdks/code-interpreter/javascript/tests/interpreter.healthcheck.test.mjs)
- [sdks/code-interpreter/javascript/tests/redirect-headers.test.mjs](sdks/code-interpreter/javascript/tests/redirect-headers.test.mjs)
- [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs](sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/HttpClientProvider.cs](sdks/sandbox/csharp/src/OpenSandbox/HttpClientProvider.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Sandbox.cs](sdks/sandbox/csharp/src/OpenSandbox/Sandbox.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/DefaultAdapterFactoryTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/DefaultAdapterFactoryTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxReadinessDiagnosticsTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxReadinessDiagnosticsTests.cs)
- [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts](sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts)
- [sdks/sandbox/javascript/src/adapters/isolatedFilesystemAdapter.ts](sdks/sandbox/javascript/src/adapters/isolatedFilesystemAdapter.ts)
- [sdks/sandbox/javascript/src/adapters/openapiError.ts](sdks/sandbox/javascript/src/adapters/openapiError.ts)
- [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts](sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts)
- [sdks/sandbox/javascript/src/adapters/uploadFailure.ts](sdks/sandbox/javascript/src/adapters/uploadFailure.ts)
- [sdks/sandbox/javascript/src/config/clientIp.ts](sdks/sandbox/javascript/src/config/clientIp.ts)
- [sdks/sandbox/javascript/src/config/connection.ts](sdks/sandbox/javascript/src/config/connection.ts)
- [sdks/sandbox/javascript/src/config/redirectFetch.ts](sdks/sandbox/javascript/src/config/redirectFetch.ts)
- [sdks/sandbox/javascript/src/factory/adapterFactory.ts](sdks/sandbox/javascript/src/factory/adapterFactory.ts)
- [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts](sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts)
- [sdks/sandbox/javascript/src/index.ts](sdks/sandbox/javascript/src/index.ts)
- [sdks/sandbox/javascript/src/internal.ts](sdks/sandbox/javascript/src/internal.ts)
- [sdks/sandbox/javascript/src/internal/lifecycleMetrics.ts](sdks/sandbox/javascript/src/internal/lifecycleMetrics.ts)
- [sdks/sandbox/javascript/src/manager.ts](sdks/sandbox/javascript/src/manager.ts)
- [sdks/sandbox/javascript/src/sandbox.ts](sdks/sandbox/javascript/src/sandbox.ts)
- [sdks/sandbox/javascript/src/services/filesystem.ts](sdks/sandbox/javascript/src/services/filesystem.ts)
- [sdks/sandbox/javascript/src/services/sandboxes.ts](sdks/sandbox/javascript/src/services/sandboxes.ts)
- [sdks/sandbox/javascript/tests/clientIp.test.mjs](sdks/sandbox/javascript/tests/clientIp.test.mjs)
- [sdks/sandbox/javascript/tests/connection.body-abort.test.mjs](sdks/sandbox/javascript/tests/connection.body-abort.test.mjs)
- [sdks/sandbox/javascript/tests/data-plane-auth.test.mjs](sdks/sandbox/javascript/tests/data-plane-auth.test.mjs)
- [sdks/sandbox/javascript/tests/filesystem.identity.test.mjs](sdks/sandbox/javascript/tests/filesystem.identity.test.mjs)
- [sdks/sandbox/javascript/tests/filesystem.upload-chunks.test.mjs](sdks/sandbox/javascript/tests/filesystem.upload-chunks.test.mjs)
- [sdks/sandbox/javascript/tests/filesystem.upload-filename.test.mjs](sdks/sandbox/javascript/tests/filesystem.upload-filename.test.mjs)
- [sdks/sandbox/javascript/tests/filesystem.upload-timeout.test.mjs](sdks/sandbox/javascript/tests/filesystem.upload-timeout.test.mjs)
- [sdks/sandbox/javascript/tests/redirect-headers.test.mjs](sdks/sandbox/javascript/tests/redirect-headers.test.mjs)
- [sdks/sandbox/javascript/tests/sandbox.create.test.mjs](sdks/sandbox/javascript/tests/sandbox.create.test.mjs)
- [sdks/sandbox/javascript/tests/sandboxes.lifecycle.test.mjs](sdks/sandbox/javascript/tests/sandboxes.lifecycle.test.mjs)
- [sdks/sandbox/python/src/opensandbox/models/__init__.py](sdks/sandbox/python/src/opensandbox/models/__init__.py)
- [sdks/sandbox/python/src/opensandbox/services/filesystem.py](sdks/sandbox/python/src/opensandbox/services/filesystem.py)
- [sdks/sandbox/python/src/opensandbox/sync/services/filesystem.py](sdks/sandbox/python/src/opensandbox/sync/services/filesystem.py)

</details>



The OpenSandbox JavaScript/TypeScript SDK provides a comprehensive suite for managing sandbox lifecycles and interacting with sandbox internals in Node.js and browser environments. It abstracts underlying REST/OpenAPI and streaming interfaces into a stable developer-friendly asynchronous interface. This SDK covers lifecycle API client communication, sandbox resource management, command execution adapters, filesystem operations with robust upload handling, the `execd` API client for in-sandbox operations, health checks, secret credential vault handling, isolated execution session management, client-side pooling, and code interpreter integration.

Sources: [sdks/sandbox/javascript/src/sandbox.ts:15-53](), [sdks/sandbox/javascript/src/index.ts:1-30]()

---

## Core Architecture and Layers

The SDK employs a layered architecture separating transport, protocol binding, and domain modeling:

- **Sandbox Class (`Sandbox`)**: The primary developer entrypoint representing an individual sandbox instance. It encapsulates lifecycle management along with subservices like commands, filesystem, health, metrics, egress, and credential vault [sdks/sandbox/javascript/src/sandbox.ts:36-112]().
- **Adapters**: Translate SDK method calls into HTTP requests to lifecycle and execd APIs, perform SSE streaming conversions, and map raw OpenAPI payloads into stable domain model objects. For example, `SandboxesAdapter`, `CommandsAdapter`, and `FilesystemAdapter` implement sandbox lifecycle, command execution, and file I/O protocols [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:99-114](), [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:1-170](), [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts:126-210]().
- **Service Interfaces**: Abstract interfaces like `Sandboxes`, `ExecdCommands`, `SandboxFiles`, `Egress`, `IsolationService`, and `CredentialVault` define capabilities accessible by the SDK [sdks/sandbox/javascript/src/sandbox.ts:26-38]().
- **OpenAPI Clients**: Auto-generated clients (`execdClient`, `lifecycleClient`) handle raw HTTP calls, retries, and error normalization [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:15-18](), [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:15-17]().
- **Adapter Factory Pattern**: An `AdapterFactory` composes stacks of adapters for lifecycle, execd, and egress interactions configured with connection details [sdks/sandbox/javascript/src/factory/adapterFactory.ts:1-41](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:110-184]().

Sources: [sdks/sandbox/javascript/src/sandbox.ts:24-35](), [sdks/sandbox/javascript/src/factory/adapterFactory.ts:1-41]()

---

## Sandbox Class & Creation Flow

The `Sandbox` class represents a running or provisioned sandbox environment instance identified by its unique ID. It bundles multiple subservices — commands, filesystem, health, metrics, isolated sessions, egress, and credential vault — providing a high-level interface for managing sandbox operations.

### Key Properties and Services

| Property               | Interface / Role                            | Description                                                  |
|------------------------|--------------------------------------------|--------------------------------------------------------------|
| `Id`                   | `SandboxId`                                | Unique sandbox identifier                                    |
| `connectionConfig`     | `ConnectionConfig`                         | SDK connection details (endpoints, auth, headers)           |
| `commands`             | `ExecdCommands`                           | Command execution API client                                 |
| `files`                | `SandboxFiles`                            | Filesystem operations interface                              |
| `health`               | `ExecdHealth`                            | Health checks and readiness verification                     |
| `metrics`              | `ExecdMetrics`                           | Resource and operational metrics                            |
| `isolation`            | `IsolationService`                        | Lightweight isolated task/session management                 |
| `credentialVault`      | `CredentialVault`                         | Secret management service for sandbox credentials            |
| `origin`               | `SandboxOrigin`                           | Sandbox deployment origin (template-based or unknown)       |

### Sandbox Creation Workflow

1. **Options input**: SDK user provides creation options including connection config, image URI or snapshot ID, entrypoint commands, environment variables, volumes, metadata, network policy, resource limits, and lifecycle hooks [sdks/sandbox/javascript/src/sandbox.ts:132-190]().

2. **Adapter Factory selection**: Either a user-supplied or default adapter factory is used to create the lifecycle adapter stack [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:120-137]().

3. **Lifecycle API call**: The `createSandbox()` method in `SandboxesAdapter` performs `POST /sandboxes` to provision a sandbox via the lifecycle API [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:48-51]().

4. **Sandbox readiness check**: After creation, the SDK polls `execd` endpoints via the health adapter to ensure sandbox readiness, respecting configured timeouts using `ReadinessBudget` [sdks/sandbox/javascript/src/internal/readiness.ts:32-117]().

5. **Return**: A fully initialized `Sandbox` instance is returned exposing composable subservices [sdks/sandbox/javascript/src/sandbox.ts:36-112]().

### Natural Language to Code Entity Space Bridge: Sandbox Creation

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Create[""Provision new sandbox container and verify readiness""]
    end

    subgraph "Code_Entity_Space"
        SbxCreate["Sandbox.create"] --> Factory["DefaultAdapterFactory.createLifecycleStack"]
        Factory --> SbxAdapter["SandboxesAdapter.createSandbox"]
        SbxAdapter --> LifeAPI["POST /sandboxes"]
        LifeAPI --> Metrics["reportSandboxCreateMetric"]
        Metrics --> Readiness["waitUntilReady"]
    end

    NL_Create --> SbxCreate
```
Sources: [sdks/sandbox/javascript/src/sandbox.ts:132-200](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:120-137](), [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:48-51](), [sdks/sandbox/javascript/src/internal/lifecycleMetrics.ts:1-25](), [sdks/sandbox/javascript/src/internal/readiness.ts:32-117]()

---

## Lifecycle API Client

The lifecycle API client in the SDK communicates with the OpenSandbox lifecycle control plane REST endpoints to manage sandbox lifecycles.

### Main Operations

| Operation           | Description                                         |
|---------------------|-----------------------------------------------------|
| Create Sandbox      | Create sandbox by image or snapshot restoration     |
| Get Sandbox Info    | Retrieve detailed sandbox status and metadata       |
| List Sandboxes      | Paginated, filtered listing                           |
| Patch Metadata      | Modify sandbox custom metadata                       |
| Pause / Resume      | Control sandbox state transitions                    |
| Delete Sandbox      | Terminate sandbox                                    |
| Renew Expiration    | Extend sandbox lifetime dynamically                  |
| Snapshot Management | Create/list snapshots tied to sandboxes             |
| Endpoint Resolution | Discover network endpoint addresses and headers     |

### Highlights

- The adapter caches endpoint lookups for efficiency via `EndpointCache` [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:99-114]().
- Date strings returned from server are parsed into JavaScript `Date` objects for consistency [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:116-153]().
- Metadata filters are URL-encoded to support special characters [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:87-97]().

Sources: [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:83-350](), [sdks/sandbox/javascript/src/api/lifecycle.ts:20-156]()

---

## Commands Adapter & Execd Integration

The SDK exposes command execution capabilities inside sandboxes via the `CommandsAdapter`. It connects to the in-sandbox `execd` daemon using streaming HTTP requests and SSE events for interactive and batch command execution.

### Features

- **Run commands** asynchronously with output handlers for stdout, stderr, and completion [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:1-170]().
- Support for background runs with explicit lifecycle control.
- Streaming log handlers consume SSE events from execd endpoints.
- Integration with sandbox lifecycle for endpoint discovery.

### Natural Language to Code Entity Space Bridge: Command Execution & Isolation

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Cmd[""Execute shell command with SSE stream""]
        NL_Iso[""Run task in secure isolated workspace""]
    end

    subgraph "Code_Entity_Space"
        CmdRun["CommandsAdapter.run"] --> ExecClient["createExecdClient.POST"]
        IsoRun["IsolatedSessionsAdapter.runOnce"] --> IsoApi["POST /v1/isolated/session"]
    end

    NL_Cmd --> CmdRun
    NL_Iso --> IsoRun
```
Sources: [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:1-170](), [sdks/sandbox/javascript/src/services/isolatedSessions.ts:50-80](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:139-184](), [sdks/sandbox/javascript/src/api/execd.ts:27-186]()

---

## Filesystem Adapter & Upload Handling

The `FilesystemAdapter` provides file and directory operations interacting with the `execd` filesystem API. 

### Key Capabilities
- Read/write files (`readFile`, `writeFiles`, `readBytes`) [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts:1-210]().
- Search files and query directory metadata [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts:1-210]().
- **Upload Resilience**: File uploads use a dedicated `uploadFetch` transport (bypassing the overall request timeout) to ensure large file payloads or slow chunk transfers do not get cut off prematurely, while still enforcing a response-header deadline [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts:195-210]().

Sources: [sdks/sandbox/javascript/src/adapters/filesystemAdapter.ts:1-210](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:156-162]()

---

## Isolation Service

The SDK offers an `IsolationService` API supporting ephemeral, isolated session executions inside the sandbox. This mechanism is useful for running code in secured, restricted environments with optional bind mounts, workspace overlays, user namespaces, and resource isolation.

### Key Methods

| Method              | Description                                               |
|---------------------|-----------------------------------------------------------|
| `create(request)`   | Create a new isolated session                             |
| `attach(sessionId)`  | Attach to an existing isolated session                    |
| `runOnce(code, workspace, opts)` | Create, run, and auto-cleanup an isolated session        |
| `withSession(...)`   | Execute arbitrary callback with controlled session lifecycle |
| `capabilities()`    | Query sandbox capabilities for isolation (setpriv, userns, commit support) |

Sources: [sdks/sandbox/javascript/src/services/isolatedSessions.ts:50-100](), [sdks/sandbox/javascript/src/sandbox.ts:67-92]()

---

## Adapter Factory & Data Plane Headers

The adapter factory pattern centralizes creation of lifecycle, execd, and egress stacks of service adapters configured with connection settings including authentication and custom headers.

- `DefaultAdapterFactory` implements lifecycle and execd stacks based on the given `ConnectionConfig` [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:110-184]().
- It injects headers from environment and configuration, handles server proxy compatibility (`createDataPlaneHeaders`), and exposes credential vault if available [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:58-92]().
- Allows advanced customization by providing user-defined adapter factories [sdks/sandbox/javascript/src/sandbox.ts:138-141]().

Sources: [sdks/sandbox/javascript/src/factory/adapterFactory.ts:1-41](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:58-184]()

---

## Health Adapter and Readiness Budget

The SDK validates sandbox readiness by periodically polling the `execd` API's `/ping` endpoint via the `HealthAdapter`. This readiness check wraps an adaptive timeout budget implemented by the `ReadinessBudget` class.

- `HealthAdapter` defines a `ping()` method which returns sandbox health as a boolean [sdks/sandbox/javascript/src/adapters/healthAdapter.ts:1-30]().
- `ReadinessBudget` enforces total timeout, retry intervals, and error aggregation during readiness polling [sdks/sandbox/javascript/src/internal/readiness.ts:32-117]().
- A readiness timeout exception is thrown if readiness times out [sdks/sandbox/javascript/src/core/exceptions.js:21-23]().

Sources: [sdks/sandbox/javascript/src/adapters/healthAdapter.ts:1-30](), [sdks/sandbox/javascript/src/internal/readiness.ts:32-117](), [sdks/sandbox/javascript/src/core/exceptions.js:21-23]()

---

## Code Interpreter JS SDK Integration

The SDK integrates with the code interpreter feature exposed by the `execd` daemon, allowing clients to maintain multi-language execution contexts with stateful Jupyter kernels.

- APIs under `/code/context` and `/code/contexts` support lifecycle and management of code execution contexts [sdks/sandbox/javascript/src/api/execd.ts:51-152]().
- Streaming real-time output and interaction is supported.
- Enables running interpreted code snippets on demand for languages like Python, JavaScript, etc.

Sources: [sdks/sandbox/javascript/src/api/execd.ts:51-152]()

---

## Client-Side Sandbox Pool

`SandboxPool` is a high-level abstraction that maintains a buffer of ready-to-use sandboxes to minimize provisioning latency.

- Acquired sandboxes are exclusive to the caller until killed [sdks/sandbox/javascript/src/pool.ts:1-100]().
- Supports in-memory and Redis-backed state stores [sdks/sandbox/javascript/src/poolStore.ts:1-50]().
- Background warmup limits concurrency and request QPS are configurable [sdks/sandbox/javascript/src/poolManager.ts:1-80]().
- Supports graceful destroy and drain mechanisms.

Sources: [sdks/sandbox/javascript/src/pool.ts:1-100](), [sdks/sandbox/javascript/src/poolStore.ts:1-50](), [sdks/sandbox/javascript/src/poolManager.ts:1-80]()

---

## Models and Error Handling

The SDK defines stable domain models and a hierarchy of exceptions for consistent error handling:

- **Sandbox Domain Models**: Types representing sandbox identifiers, lifecycle configurations, metadata, volumes, network policies, etc. [sdks/sandbox/javascript/src/models/sandboxes.ts:1-100]()
- **Filesystem Models**: File information, directory entries, read/write operations, and permissions abstractions [sdks/sandbox/javascript/src/models/filesystem.ts:1-100]()
- **Execution Models**: Execution results, logs, status, and streaming output models [sdks/sandbox/javascript/src/models/execd.ts:1-100]()
- **Core Exceptions**: `SandboxException`, `SandboxApiException`, `SandboxReadyTimeoutException`, `PoolAcquireFailedException` among others [sdks/sandbox/javascript/src/core/exceptions.js:15-30]()

Sources: [sdks/sandbox/javascript/src/models/sandboxes.ts:1-100](), [sdks/sandbox/javascript/src/core/exceptions.js:15-30]()

---

## Summary Diagram: From Natural Language to Code Entities for Sandbox Lifecycle

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Provision["Provision Sandbox"]
        NL_PauseResume["Pause/Resume Sandbox"]
        NL_Execute["Execute Command"]
        NL_Isolate["Run Code in Isolated Session"]
        NL_Pool["Manage Sandbox Pool"]
    end
    
    subgraph "SDK_Surface"
        SBX["Sandbox"]
        Pool["SandboxPool"]
        Cmds["CommandsAdapter"]
        Iso["IsolationService"]
    end
    
    subgraph "Adapters_And_Clients"
        LifeAdapter["SandboxesAdapter"]
        ExecdAdapter["CommandsAdapter"]
        IsoAdapter["IsolatedSessionsAdapter"]
        HealthAdapter["HealthAdapter"]
    end
    
    subgraph "API_Endpoints"
        LifeAPI["Lifecycle_API_Sandboxes"]
        CmdAPI["Execd_API_Command"]
        IsoAPI["Execd_API_Isolated"]
        HealthAPI["Execd_API_Ping"]
    end
    
    NL_Provision --> SBX
    NL_PauseResume --> SBX
    NL_Execute --> SBX
    NL_Isolate --> SBX
    NL_Pool --> Pool
    
    SBX --> LifeAdapter
    SBX --> ExecdAdapter
    SBX --> IsoAdapter
    SBX --> HealthAdapter
    
    LifeAdapter --> LifeAPI
    ExecdAdapter --> CmdAPI
    IsoAdapter --> IsoAPI
    HealthAdapter --> HealthAPI
```
Sources: [sdks/sandbox/javascript/src/sandbox.ts:36-112](), [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts:99-171](), [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:1-170](), [sdks/sandbox/javascript/src/services/isolatedSessions.ts:50-100](), [sdks/sandbox/javascript/src/factory/defaultAdapterFactory.ts:110-184](), [sdks/sandbox/javascript/src/adapters/healthAdapter.ts:1-30]()

---

# Page: Kotlin/Java SDK

# Kotlin/Java SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/WakeRetryTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/WakeRetryTests.cs)
- [sdks/sandbox/go/wake_retry_test.go](sdks/sandbox/go/wake_retry_test.go)
- [sdks/sandbox/javascript/src/api/lifecycle.ts](sdks/sandbox/javascript/src/api/lifecycle.ts)
- [sdks/sandbox/javascript/src/config/wakeRetry.ts](sdks/sandbox/javascript/src/config/wakeRetry.ts)
- [sdks/sandbox/javascript/src/models/sandboxes.ts](sdks/sandbox/javascript/src/models/sandboxes.ts)
- [sdks/sandbox/javascript/tests/wakeRetry.test.mjs](sdks/sandbox/javascript/tests/wakeRetry.test.mjs)
- [sdks/sandbox/kotlin/sandbox-pool-redis/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStore.kt](sdks/sandbox/kotlin/sandbox-pool-redis/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStore.kt)
- [sdks/sandbox/kotlin/sandbox-pool-redis/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStoreTest.kt](sdks/sandbox/kotlin/sandbox-pool-redis/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStoreTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolStateStore.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolStateStore.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExceptionConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExceptionConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStore.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStore.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecision.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecision.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicy.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicy.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxErrorClassificationTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxErrorClassificationTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemTransferTimeoutTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemTransferTimeoutTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStoreTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStoreTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupLoggingTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupLoggingTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupTracingTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupTracingTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcomeTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcomeTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecisionTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecisionTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptorTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptorTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicyTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicyTest.kt)
- [sdks/sandbox/python/src/opensandbox/models/sandboxes.py](sdks/sandbox/python/src/opensandbox/models/sandboxes.py)
- [server/opensandbox_server/api/schema.py](server/opensandbox_server/api/schema.py)
- [server/tests/test_schema.py](server/tests/test_schema.py)
- [specs/sandbox-lifecycle.yml](specs/sandbox-lifecycle.yml)

</details>



## Purpose and Scope

The OpenSandbox Kotlin SDK provides a type-safe, idiomatic interface for JVM applications to interact with the OpenSandbox platform. It handles sandbox lifecycle management, shell command execution, file system operations, diagnostics, credential management, metrics retrieval, and client-side sandbox pooling. Additionally, it offers a specialized code interpreter SDK layered on top for AI and data science workflows.

This page covers the Kotlin SDK architecture, domain models, core service interfaces, adapter implementations, exception handling strategies, network connection configuration, retry logic, and Gradle module layout.

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:60-111]()

---

## Architecture & Domain Model

The SDK follows a domain-driven design pattern centered around the `Sandbox` class [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:97-111](), which delegates operations to specialized service adapters created via an `AdapterFactory` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt:104-106]().

### Core Domain Services and Adapters

| Domain Service Interface | Key Responsibilities | Primary Implementation |
|-------------------------|---------------------|------------------------|
| `Sandboxes` | Sandbox lifecycle management: create, pause, resume, renew, kill, info retrieval, snapshot management | `SandboxesAdapter` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt:89-94]() |
| `Commands` | Execution of shell commands, real-time streaming output, process management | `CommandsAdapter` |
| `Filesystem` | CRUD operations for files and directories within sandbox | `FilesystemAdapter` |
| `CredentialVault` | Managing credentials within sandbox egress sidecar | `CredentialVaultAdapter` |
| `Metrics` | Resource usage metrics, performance monitoring | `MetricsAdapter` |
| `Diagnostics` | Access to logs and diagnostic events of sandbox runtime | `DiagnosticsAdapter` |
| `IsolationService` | Namespace-isolated execution sessions | `IsolationAdapter` |

### Diagram: Natural Language Space to Code Entity Space (Lifecycle & Commands)

Title: "Kotlin SDK Lifecycle and Command Execution Mapping"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CreateSandbox["Create Sandbox"]
        ExecuteCommand["Execute Command"]
        ManageFiles["Manage Files"]
        HandleErrors["Handle Errors"]
        ManageCredentials["Manage Credentials"]
    end

    subgraph "Code_Entity_Space"
        CreateSandbox --> Builder["Sandbox.builder()"]
        Builder --> CreateCall["SandboxesAdapter.createSandbox()"]

        ExecuteCommand --> SandboxCommands["Sandbox.commands()"]
        SandboxCommands --> CmdAdapter["CommandsAdapter.run()"]
        CmdAdapter --> RunCommandRequest["RunCommandRequest"]

        ManageFiles --> SandboxFiles["Sandbox.files()"]
        SandboxFiles --> FileAdapter["FilesystemAdapter"]

        ManageCredentials --> SandboxCredVault["Sandbox.credentialVault()"]
        SandboxCredVault --> CredVaultAdapter["CredentialVaultAdapter"]

        HandleErrors --> ExceptionConv["ExceptionConverter.toSandboxException()"]
        ExceptionConv --> SandboxException["SandboxApiException"]
    end
```

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:97-150](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt:89-120]()

---

## Configuration and Resilient HTTP Transport

### ConnectionConfig and HttpClientProvider

`ConnectionConfig` encapsulates domain, API key, protocol schemes, and request timeouts. The `HttpClientProvider` manages OkHttp client instances optimized for specific workflows [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:38-40]():

- **General-purpose Client:** Standard REST requests with retries and timeouts [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:75-84]().
- **Authenticated Client:** Injects the `OPEN-SANDBOX-API-KEY` header for authenticated API operations [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:127-137]().
- **SSE Client:** Disables read timeouts and retries for streaming Server-Sent Events [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:139-157]().
- **Transfer Client:** Configured for file uploads/downloads, allowing longer overall deadlines while maintaining connect/write/read timeouts [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:92-106]().
- **Single Attempt Client:** Used for health probes during staged warmup, skipping retry interceptors [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:110-124]().

### RetryInterceptor & RetryPolicy

`RetryInterceptor` applies `RetryPolicy` rules to idempotent HTTP methods (GET, PUT, DELETE) on transient server errors (HTTP 429, 502, 503) [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt:47-78](). It also handles `Retry-After` headers for rate-limited responses.

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:38-157](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt:47-78]()

---

## Command Execution and SSE Streaming

`CommandsAdapter` implements the `Commands` interface for shell command execution. Streaming operations rely on Server-Sent Events (SSE) parsed via event support helpers.

### Sequence Diagram: Command Execution and Output Streaming

Title: "Command Execution and SSE Streaming Flow"

```mermaid
sequenceDiagram
    participant Client
    participant SDK as "CommandsAdapter"
    participant Execd as "ExecdDaemon"

    Client->>SDK: run(RunCommandRequest)
    SDK->>Execd: POST /command with JSON body
    Execd-->>SDK: 200 OK, text/event-stream SSE
    loop Stream output
        Execd->>SDK: {"type": "stdout", "text": "..."}
        SDK->>Client: onStdout callback
    end
    Execd->>SDK: {"type": "execution_complete", "exitCode": 0}
    SDK->>Client: notify completion
```

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:145-155]()

---

## Filesystem, Sandbox Lifecycle, and Manager Services

- **FilesystemAdapter:** Implements the `Filesystem` interface to manage file operations through `execd` daemon HTTP APIs. It supports identity-scoped filesystem operations via `filesWithIdentity` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:125-140]().
- **SandboxesAdapter:** Interacts with the `opensandbox-server` REST API for sandbox lifecycle operations [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt:89-97](). This includes creating, getting info, pausing, resuming, renewing, and killing sandboxes, as well as managing network policies and snapshots.
- **SandboxManager:** Provides higher-level administrative APIs for listing sandboxes, batch lifecycle management, snapshots, and diagnostics retrieval [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt:45-88]().

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt:45-115](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt:89-125](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:125-140]()

---

## Exception Handling & Model Conversion

### ExceptionConverter

`ExceptionConverter` maps HTTP response codes and network failures into typed domain exceptions extending `SandboxException` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt:32-38]():
- `SandboxApiException`: General API errors with structured server `SandboxError` codes and request IDs [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt:65-78]()
- `SandboxRateLimitException`: HTTP 429 errors carrying a `retryAfter` duration [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt:124-143]()
- `SandboxNotFoundException`: Sandbox-absent errors matching `SANDBOX_NOT_FOUND` and prefixed runtime variants [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExceptionConverter.kt:75-95]()
- `SandboxCapacityExceededException`: HTTP 507 responses indicating storage exhaustion [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExceptionConverter.kt:126-130]()
- `SandboxWakeTimeoutException`: Thrown when a sandbox fails to wake up from a paused state within the configured retry budget [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt:157-175]().

### SandboxModelConverter

This utility object handles the bidirectional mapping between the SDK's internal domain models (e.g., `com.alibaba.opensandbox.sandbox.domain.models.sandboxes.SandboxInfo`) and the auto-generated API models (e.g., `com.alibaba.opensandbox.sandbox.api.models.Sandbox`) [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt:80-81](). This ensures a stable domain model for SDK users while allowing the underlying API client models to evolve with the OpenAPI specification.

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExceptionConverter.kt:73-124](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/exceptions/SandboxException.kt:32-175](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt:80-81]()

---

## Code Interpreter SDK

The `code-interpreter` module builds on top of the base sandbox SDK to support multi-language interpreter environments (Python, JavaScript, Go) for AI agents and data science use cases. It exposes adapters targeting execution endpoints for context persistence and script evaluation.

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:60-96]()

---

## Client-Side Pooling

### Pool Architecture

The SDK supports pre-warmed sandbox pooling to minimize provisioning latency:
- **SandboxPool:** Exposes acquire/release methods and asynchronous warmup routines.
- **PoolReconciler:** Manages periodic background maintenance loops.
- **PoolStateStore:** Abstracts persistence for idle tracking:
  - `InMemoryPoolStateStore` for single-process JVM apps [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStore.kt:33-40]().
  - `RedisPoolStateStore` for distributed coordination using Redis [sdks/sandbox/kotlin/sandbox-pool-redis/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStore.kt:33-50]().
- **PoolTracer:** Provides OpenTelemetry integration for tracing pool operations, including warmup [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:30-37]().

### Diagram: Natural Language Space to Code Entity Space (Pooling & Warmup)

Title: "Client-Side Pool and Warmup Mapping"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StartReconciler["Start Pool Reconciler"]
        AcquireSandbox["Acquire Pre-warmed Sandbox"]
        PersistState["Persist Pool State"]
        TracePoolOperations["Trace Pool Operations"]
    end

    subgraph "Code_Entity_Space"
        StartReconciler --> ReconcilerStart["SandboxPool.start()"]
        ReconcilerStart --> ReconcileTick["PoolReconciler.runReconcileTick()"]

        AcquireSandbox --> AcquireCall["SandboxPool.acquire()"]
        AcquireCall --> TakeIdle["PoolStateStore.tryTakeIdle()"]

        PersistState --> InMemoryStore["InMemoryPoolStateStore"]
        PersistState --> RedisStore["RedisPoolStateStore"]

        TracePoolOperations --> PoolTracer["PoolTracer"]
    end
```

Sources: [sdks/sandbox/kotlin/sandbox-pool-redis/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/RedisPoolStateStore.kt:33-65](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStore.kt:33-40](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:30-37]()

---

## Gradle Module Layout

| Module Name | Purpose |
|------------|---------|
| `sandbox-bom` | Bill of Materials for version alignment |
| `sandbox-api` | Auto-generated OpenAPI client models for lifecycle and execd APIs |
| `sandbox` | Core SDK implementation: domain models, adapters, retry logic |
| `sandbox-pool-redis` | Redis pool state store implementation for distributed pooling |
| `code-interpreter` | Specialized SDK for executing multi-language code-interpreter workflows |

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt:60-75]()

---

# Page: Go SDK

# Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Internal/ExecutionEventDispatcher.cs](sdks/sandbox/csharp/src/OpenSandbox/Internal/ExecutionEventDispatcher.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Execution.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Execution.cs)
- [sdks/sandbox/go/code_interpreter.go](sdks/sandbox/go/code_interpreter.go)
- [sdks/sandbox/go/code_interpreter_deadline_test.go](sdks/sandbox/go/code_interpreter_deadline_test.go)
- [sdks/sandbox/go/code_interpreter_test.go](sdks/sandbox/go/code_interpreter_test.go)
- [sdks/sandbox/go/config.go](sdks/sandbox/go/config.go)
- [sdks/sandbox/go/crypto_policy.go](sdks/sandbox/go/crypto_policy.go)
- [sdks/sandbox/go/egress.go](sdks/sandbox/go/egress.go)
- [sdks/sandbox/go/execd.go](sdks/sandbox/go/execd.go)
- [sdks/sandbox/go/execution.go](sdks/sandbox/go/execution.go)
- [sdks/sandbox/go/http.go](sdks/sandbox/go/http.go)
- [sdks/sandbox/go/http_config_test.go](sdks/sandbox/go/http_config_test.go)
- [sdks/sandbox/go/isolated.go](sdks/sandbox/go/isolated.go)
- [sdks/sandbox/go/opensandbox_test.go](sdks/sandbox/go/opensandbox_test.go)
- [sdks/sandbox/go/retry.go](sdks/sandbox/go/retry.go)
- [sdks/sandbox/go/retry_non_idempotent_test.go](sdks/sandbox/go/retry_non_idempotent_test.go)
- [sdks/sandbox/go/retry_test.go](sdks/sandbox/go/retry_test.go)
- [sdks/sandbox/go/sandbox.go](sdks/sandbox/go/sandbox.go)
- [sdks/sandbox/go/sandbox_endpoint_readiness_test.go](sdks/sandbox/go/sandbox_endpoint_readiness_test.go)
- [sdks/sandbox/go/sandbox_exec.go](sdks/sandbox/go/sandbox_exec.go)
- [sdks/sandbox/go/sandbox_files.go](sdks/sandbox/go/sandbox_files.go)
- [sdks/sandbox/go/sandbox_proxy_auth_test.go](sdks/sandbox/go/sandbox_proxy_auth_test.go)
- [sdks/sandbox/go/sandbox_test.go](sdks/sandbox/go/sandbox_test.go)
- [sdks/sandbox/go/sandbox_wait_running_poll_test.go](sdks/sandbox/go/sandbox_wait_running_poll_test.go)
- [sdks/sandbox/go/staleconn_diag_test.go](sdks/sandbox/go/staleconn_diag_test.go)
- [sdks/sandbox/go/staleconn_fix_test.go](sdks/sandbox/go/staleconn_fix_test.go)
- [sdks/sandbox/go/stream_wake_retry_test.go](sdks/sandbox/go/stream_wake_retry_test.go)
- [sdks/sandbox/go/streaming_timeout_test.go](sdks/sandbox/go/streaming_timeout_test.go)
- [sdks/sandbox/go/transfer_timeout_test.go](sdks/sandbox/go/transfer_timeout_test.go)
- [sdks/sandbox/go/transport.go](sdks/sandbox/go/transport.go)
- [sdks/sandbox/go/types.go](sdks/sandbox/go/types.go)
- [sdks/sandbox/go/wake_retry_inflight_deadline_test.go](sdks/sandbox/go/wake_retry_inflight_deadline_test.go)
- [sdks/sandbox/kotlin/sandbox-api/src/main/kotlin/com/alibaba/opensandbox/sandbox/api/models/execd/ExecutionModels.kt](sdks/sandbox/kotlin/sandbox-api/src/main/kotlin/com/alibaba/opensandbox/sandbox/api/models/execd/ExecutionModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/ExecutionModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/ExecutionModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExecutionEventDispatcher.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExecutionEventDispatcher.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/Serializer.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/Serializer.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/ExecdEventSupport.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/ExecdEventSupport.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ResponseBodyDecodingTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ResponseBodyDecodingTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/ExecdEventSupportTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/ExecdEventSupportTest.kt)
- [sdks/sandbox/python/src/opensandbox/models/execd_sync.py](sdks/sandbox/python/src/opensandbox/models/execd_sync.py)

</details>



The Go SDK provides a fully-featured, idiomatic Go client library located in `sdks/sandbox/go/` for interacting with the OpenSandbox platform. It covers the core OpenAPI specifications: the **Lifecycle API** for provisioning, pausing, resuming, and destroying sandbox instances; the **Execd API** for command execution, code interpretation, file manipulation, isolated sessions, and metrics streaming inside sandboxes; and the **Egress API** for runtime network security controls and policy enforcement.

---

## Core Architecture and Component Mapping

The Go SDK structures interactions via specialized client types anchored around a unified configuration model (`ConnectionConfig`), a top-level orchestration struct (`Sandbox`), and auxiliary subsystems like snapshot managers and pool state stores.

### Go SDK Code Entity to System Component Mapping

The following diagram bridges natural-language architectural surfaces to concrete code entities within the Go SDK codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CC["ConnectionConfiguration"]
        SB["SandboxInstance"]
        LC_SYS["LifecycleClientAPI"]
        EX_SYS["ExecdClientAPI"]
        EG_SYS["EgressClientAPI"]
        MGR_SYS["SandboxManagerAPI"]
    end

    subgraph "CodeEntitySpace"
        ConnectionConfig["ConnectionConfig"]
        Sandbox["Sandbox"]
        LifecycleClient["LifecycleClient"]
        ExecdClient["ExecdClient"]
        EgressClient["EgressClient"]
        SandboxManager["SandboxManager"]
    end

    CC --> ConnectionConfig
    SB --> Sandbox
    LC_SYS --> LifecycleClient
    EX_SYS --> ExecdClient
    EG_SYS --> EgressClient
    MGR_SYS --> SandboxManager

    ConnectionConfig --> Sandbox
    Sandbox --> LifecycleClient
    Sandbox --> ExecdClient
    Sandbox --> EgressClient
    SandboxManager --> LifecycleClient
```

Sources: [sdks/sandbox/go/config.go:25-98](), [sdks/sandbox/go/sandbox.go:123-134](), [sdks/sandbox/go/execd.go:32-44]()

### Data Plane vs Control Plane Architecture

```mermaid
graph TD
    subgraph "ControlPlane"
        UserApp["CallerApplication"] --> LC["LifecycleClient"]
        LC --> Server["OpenSandboxServer"]
    end

    subgraph "DataPlaneDirect"
        UserApp --> EX["ExecdClient"]
        UserApp --> EG["EgressClient"]
        EX --> SandboxExecd["execdDaemon"]
        EG --> SandboxEgress["EgressSidecar"]
    end

    subgraph "DataPlaneProxied"
        Server -.->|"ServerProxy"| SandboxExecd
        Server -.->|"ServerProxy"| SandboxEgress
    end
```

Sources: [sdks/sandbox/go/sandbox.go:26-30](), [sdks/sandbox/go/config.go:39-41](), [sdks/sandbox/go/execd.go:32-44]()

---

## Connection and Configuration (`ConnectionConfig`)

The `ConnectionConfig` struct configures connection properties, protocol selection, domain endpoints, authorization headers, timeout policies, connection pooling transport parameters, and endpoint host rewriting rules (such as mapping `host.docker.internal` to `localhost`) [sdks/sandbox/go/config.go:25-98]().

| Field | Environment Variable | Default Value | Description |
|---|---|---|---|
| `Domain` | `OPEN_SANDBOX_DOMAIN` | `localhost:8080` | Control plane server address [sdks/sandbox/go/config.go:27-29]() |
| `Protocol` | `OPEN_SANDBOX_PROTOCOL` | `http` | Transport protocol (`http` or `https`) [sdks/sandbox/go/config.go:31-33]() |
| `APIKey` | `OPEN_SANDBOX_API_KEY` | (none) | Authentication token for server APIs [sdks/sandbox/go/config.go:35-37]() |
| `UseServerProxy` | (none) | `false` | Routes execd/egress traffic via the sandbox server [sdks/sandbox/go/config.go:39-41]() |
| `AuthHeader` | (none) | `OPEN-SANDBOX-API-KEY` | Auth header name for lifecycle requests [sdks/sandbox/go/config.go:59-62]() |

When `UseServerProxy` is enabled, data-plane requests are routed through the sandbox server proxy and authenticate using the tenant API key in `OPEN-SANDBOX-API-KEY` (or the configured `AuthHeader`), while direct-mode requests use their respective data-plane tokens (`X-EXECD-ACCESS-TOKEN` or `OPENSANDBOX-EGRESS-AUTH`) and strip any tenant API keys to protect sandbox isolation [sdks/sandbox/go/sandbox.go:26-30](), [sdks/sandbox/go/sandbox_proxy_auth_test.go:90-113]().

Sources: [sdks/sandbox/go/config.go:25-98](), [sdks/sandbox/go/sandbox_proxy_auth_test.go:90-183]()

---

## HTTP Transport, Retry Logic (OSEP-0017 / OSEP-0024), and Streaming

The base HTTP `Client` manages request execution, automatic retries with exponential backoff for transient failures (`429`, `502`, `503`, `504`), and single-retry recovery on stale pooled connections for idempotent methods [sdks/sandbox/go/http.go:47-68](), [sdks/sandbox/go/retry.go:29-84]().

```mermaid
graph TD
    Req["ClientDoRequest"] --> IsReused{"IsConnectionReused"}
    IsReused -- "Yes" --> Exec["ExecuteHTTPRequest"]
    Exec --> StaleCheck{"IsStaleConnectionAndIdempotent"}
    StaleCheck -- "Yes" --> FreshConn["RetryOnFreshConnection"]
    StaleCheck -- "No" --> TransCheck{"IsTransientStatusCodeOrWake"}
    IsReused -- "No" --> ExecFresh["ExecuteHTTPRequest"]
    ExecFresh --> TransCheck
    FreshConn --> TransCheck
    TransCheck -- "Yes" --> Backoff["ApplyExponentialBackoffAndRetry"]
    TransCheck -- "No" --> Complete["ReturnResponseOrError"]
```

Sources: [sdks/sandbox/go/http.go:47-126](), [sdks/sandbox/go/retry.go:29-145]()

### Wake Retries (OSEP-0024)
Under OSEP-0024, if an API endpoint returns `503 Service Unavailable` accompanied by the `OpenSandbox-Wake: expired` header marker (`wakeMarkerHeader`), it proves that the request was parked at the gateway and never forwarded to an upstream instance [sdks/sandbox/go/retry.go:106-114](). The Go SDK automatically intercepts this response and safely replays requests across any HTTP method (including `POST` and `PATCH`) up to `WakeMaxAttempts` (default: 5) within the `WakeOverallDeadline` (default: 60s) [sdks/sandbox/go/retry.go:68-84](), [sdks/sandbox/go/retry.go:128-145](). Exhausting this budget returns a typed `SandboxWakeTimeoutError`.

### Streaming and File Transfer Clients
Streaming requests utilize a specialized `streamHTTPClient()` that disables connection pooling (`DisableKeepAlives = true`) and omits overall request timeouts while bounding response header waits to 30 seconds (`streamResponseHeaderTimeout`) [sdks/sandbox/go/http.go:107-130](). This ensures long-running command event streams are not killed by standard request timeouts and prevents stalled reads on dropped idle keep-alive connections [sdks/sandbox/go/http.go:89-106](). Similarly, file transfers use `transferHTTPClient()` which maintains connection pooling but clears the overall request timeout to accommodate large payloads [sdks/sandbox/go/http.go:141-152]().

Sources: [sdks/sandbox/go/http.go:47-152](), [sdks/sandbox/go/retry.go:29-145]()

---

## Sandbox Lifecycle Management (`Sandbox` and `LifecycleClient`)

The `Sandbox` struct encapsulates a running or paused sandbox instance, combining the `LifecycleClient`, `ExecdClient`, and `EgressClient` [sdks/sandbox/go/sandbox.go:123-134](). 

### Sandbox Provisioning Flow

```mermaid
sequenceDiagram
    participant User as CallerApplication
    participant SB as Sandbox
    participant LC as LifecycleClient
    participant Server as OpenSandboxServer
    participant Execd as execdDaemon

    User->>SB: CreateSandbox(ctx, config, opts)
    SB->>LC: CreateSandbox(ctx, CreateSandboxRequest)
    LC->>Server: POST /v1/sandboxes
    Server-->>LC: SandboxInfo
    LC-->>SB: Returns SandboxInfo
    SB->>Execd: Poll GET /ping
    Execd-->>SB: 200 OK
    SB-->>User: Returns Sandbox
```

`CreateSandbox` validates that exactly one of `Image` or `SnapshotID` is specified [sdks/sandbox/go/sandbox.go:164-167](), sets default entrypoints and resource limits [sdks/sandbox/go/sandbox.go:169-176](), submits the provisioning request, and polls the execd health endpoint until the sandbox becomes ready [sdks/sandbox/go/sandbox.go:164-203]().

Sources: [sdks/sandbox/go/sandbox.go:53-203](), [sdks/sandbox/go/types.go:28-60]()

---

## Execd Client (`ExecdClient`) and Isolated Sessions

The `ExecdClient` provides access to execution endpoints within the sandbox data plane [sdks/sandbox/go/execd.go:32-44]():
- **Code Execution Contexts**: Lifecycle management (`ListContexts`, `CreateContext`, `GetContext`, `DeleteContext`) [sdks/sandbox/go/execd.go:52-86]().
- **Code Interpretation**: Streaming code blocks via Server-Sent Events (`ExecuteCode`, `InterruptCode`) [sdks/sandbox/go/execd.go:96-108]().
- **Interactive Shell Sessions**: Creating sessions and executing commands (`CreateSession`, `RunInSession`, `DeleteSession`) [sdks/sandbox/go/execd.go:110-137]().
- **Command Execution**: Running sync and background shell commands (`RunCommand`, `InterruptCommand`, `GetCommandStatus`, `GetCommandLogs`) [sdks/sandbox/go/execd.go:139-181]().
- **Filesystem Operations**: File metadata retrieval, directory listing, uploads, downloads, and permission updates via `sandbox_files.go` and `execd.go` [sdks/sandbox/go/execd.go:32-44]().

### Isolated Sessions & Hardening
Sandboxes support running multi-step tasks inside hardened, resource-bounded environments with custom mount overlays via `Sandbox.IsolationCreate` [sdks/sandbox/go/README.md:140-185]().

Sources: [sdks/sandbox/go/README.md:140-185](), [sdks/sandbox/go/execd.go:32-181]()

---

## Egress Client and Credential Vault

The `EgressClient` allows runtime inspection and mutation of sandbox network policies [sdks/sandbox/go/README.md:5-9](), supporting rules for FQDNs, wildcard domains, IPs, and CIDRs [sdks/sandbox/go/types.go:135-154](). 

When `CredentialProxy` is enabled during creation, the Credential Vault transparent proxy injects outbound credentials from the egress sidecar while keeping real secrets out of sandbox environment variables, commands, files, and logs [sdks/sandbox/go/README.md:200-220]().

Sources: [sdks/sandbox/go/README.md:187-220](), [sdks/sandbox/go/types.go:135-154]()

---

## Pooling (`SandboxManager` & Pool State Stores)

The Go SDK provides client-side pool abstractions and `SandboxManager` support for managing snapshots, warm instance pools, and lifecycle orchestration. The pool system supports pluggable state stores (such as in-memory stores and Redis) and advanced acquire policies like fail-fast, direct creation, and retry-next-idle queue inspection [tests/go/pool_e2e_test.go:37-168]().

Sources: [sdks/sandbox/go/README.md:92-138](), [tests/go/pool_e2e_test.go:37-168]()

---

# Page: C# SDK

# C# SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/code-interpreter/csharp/src/OpenSandbox.CodeInterpreter/OpenSandbox.CodeInterpreter.csproj](sdks/code-interpreter/csharp/src/OpenSandbox.CodeInterpreter/OpenSandbox.CodeInterpreter.csproj)
- [sdks/sandbox/csharp/Directory.Build.props](sdks/sandbox/csharp/Directory.Build.props)
- [sdks/sandbox/csharp/OpenSandbox.sln](sdks/sandbox/csharp/OpenSandbox.sln)
- [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs](sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs](sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Internal/BodySentSignalingContent.cs](sdks/sandbox/csharp/src/OpenSandbox/Internal/BodySentSignalingContent.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Internal/HttpClientWrapper.cs](sdks/sandbox/csharp/src/OpenSandbox/Internal/HttpClientWrapper.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Internal/UploadFileContent.cs](sdks/sandbox/csharp/src/OpenSandbox/Internal/UploadFileContent.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Execd.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Execd.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Filesystem.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Filesystem.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/OpenSandbox.csproj](sdks/sandbox/csharp/src/OpenSandbox/OpenSandbox.csproj)
- [sdks/sandbox/csharp/src/OpenSandbox/Services/IExecdCommands.cs](sdks/sandbox/csharp/src/OpenSandbox/Services/IExecdCommands.cs)
- [sdks/sandbox/csharp/src/OpenSandbox/Services/ISandboxFiles.cs](sdks/sandbox/csharp/src/OpenSandbox/Services/ISandboxFiles.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.NetStandardCompat.Tests/OpenSandbox.NetStandardCompat.Tests.csproj](sdks/sandbox/csharp/tests/OpenSandbox.NetStandardCompat.Tests/OpenSandbox.NetStandardCompat.Tests.csproj)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/CommandsAdapterTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/CommandsAdapterTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemAdapterTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemAdapterTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ModelsTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/ModelsTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs)
- [sdks/sandbox/go/sandbox_env.go](sdks/sandbox/go/sandbox_env.go)
- [sdks/sandbox/go/sandbox_env_test.go](sdks/sandbox/go/sandbox_env_test.go)

</details>



The OpenSandbox C# SDK provides a strongly-typed, asynchronous interface for managing sandbox lifecycles, interacting with the `execd` data plane, managing files with identity scoping, configuring network policies, and evaluating code snippets. It is designed for .NET environments supporting standard modern Target Framework Monikers (TFMs).

Sources: [sdks/sandbox/csharp/README.md:1-5](), [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:26-127]()

---

## Sandbox Class & Implementation

The `Sandbox` class (`OpenSandbox.Sandbox`) serves as the primary entry point for controlling remote sandbox instances. It manages local SDK state while delegating remote orchestration to underlying control and data plane adapters.

### Core Responsibilities

- **Provisioning and Connection**: Creates or connects to sandbox instances via static factory methods such as `Sandbox.CreateAsync` and `Sandbox.ConnectAsync`, validating runtime parameters like host volume paths and manual cleanup flags [sdks/sandbox/csharp/README.md:41-105](), [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs:41-105]().
- **Adapter Access**: Exposes service interfaces across distinct execution domains:
  - `Commands` (`IExecdCommands`): Shell command execution, background tasks, and terminal streams [sdks/sandbox/csharp/README.md:125-159]().
  - `Files` (`ISandboxFiles` / `IIdentitySandboxFiles`): Filesystem read, write, search, and directory management with uid/gid scoping [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-64]().
- **Resource Lifecycle**: Implements `IAsyncDisposable` to release local HTTP client wrappers and resources while invoking remote teardown via `KillAsync` [sdks/sandbox/csharp/README.md:51-53]().

### Natural Language to Code Entity Space: Sandbox Provisioning

```mermaid
graph TD
    NaturalLanguageRequest["Natural Language: Create Sandbox Options"] -->|invokes| SandboxCreateAsync["Sandbox.CreateAsync(SandboxCreateOptions)"]
    SandboxCreateAsync -->|calls| DefaultAdapterFactoryCreate["DefaultAdapterFactory.CreateLifecycleStack(CreateLifecycleStackOptions)"]
    DefaultAdapterFactoryCreate -->|instantiates| SandboxesAdapterInstance["SandboxesAdapter"]
    SandboxesAdapterInstance -->|posts to| PostSandboxes["HttpClientWrapper.PostAsync(/sandboxes)"]

    subgraph "Code Entity Space"
        SandboxCreateAsync
        DefaultAdapterFactoryCreate
        SandboxesAdapterInstance
        PostSandboxes
    end
```
Sources: [sdks/sandbox/csharp/README.md:41-47](), [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:35-59]()

---

## Models and Configuration

The C# SDK defines configuration and data models mapping directly to OpenSandbox REST API and `execd` data plane specifications using camelCase JSON serialization policies [sdks/sandbox/csharp/src/OpenSandbox/Internal/HttpClientWrapper.cs:55-60]() and `JsonIgnoreCondition.WhenWritingNull`:

- `ConnectionConfig`: Manages base domain, API keys, headers, wake retry parameters, and default timeout thresholds [sdks/sandbox/csharp/README.md:31-38](), [sdks/sandbox/csharp/src/OpenSandbox/Internal/HttpClientWrapper.cs:62-83]().
- `SandboxInfo`: Encapsulates sandbox status, metadata, creation timestamps, and expiration attributes [sdks/sandbox/csharp/README.md:68-72]().
- `Execution` and `ExecutionLogs`: Represents captured output streams (`Stdout`, `Stderr`), execution errors, exit codes, and process completion states [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ModelsTests.cs:136-172]().
- `ServerStreamEvent`: Represents individual Server-Sent Events (`stdout`, `stderr`, `execution_complete`, `error`) emitted by `execd` [sdks/sandbox/csharp/src/OpenSandbox/Models/Execd.cs:22-74]().
- `RenewalPolicy`: Validates and serializes automatic session extension rules within specified boundaries [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ModelsTests.cs:44-78]().

Sources: [sdks/sandbox/csharp/src/OpenSandbox/Internal/HttpClientWrapper.cs:55-83](), [sdks/sandbox/csharp/src/OpenSandbox/Models/Execd.cs:22-74](), [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ModelsTests.cs:44-172]()

---

## CommandsAdapter & IExecdCommands

The `CommandsAdapter` class (`OpenSandbox.Adapters.CommandsAdapter`) implements the `IExecdCommands` interface, enabling command dispatch and execution streaming against the `execd` daemon [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs:29-30]().

### Key Features

- **Execution Modes**: Supports both raw shell command strings and structured argument vectors (`argv`) with pre-flight parameter validation against `null` or NUL bytes [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs:57-84]().
- **Server-Sent Events (SSE) Streaming**: Implements `RunStreamAsync` using HTTP stream decoders to deliver real-time execution events (`stdout`, `stderr`, completion metadata) [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs:57-97]().
- **Session & Environment Controls**: Provides helper methods such as `SetEnvAsync`, `CreateSessionAsync`, and `InterruptAsync` [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs:125-151]().

### Natural Language to Code Entity Space: Command Execution

```mermaid
classDiagram
    class NaturalLanguageCommandSpace {
        <<concept>>
        +ExecuteShellCommand()
        +StreamStdoutStderrEvents()
        +AppendEnvironmentVariable()
    }
    class IExecdCommands {
        <<interface>>
        +RunAsync(command, options, handlers, cancellationToken) Task~Execution~
        +RunStreamAsync(command, options, cancellationToken) IAsyncEnumerable~ServerStreamEvent~
        +SetEnvAsync(key, value, cancellationToken) Task
        +InterruptAsync(sessionId, cancellationToken) Task
    }
    class CommandsAdapter {
        -HttpClientWrapper _client
        -HttpClient _sseHttpClient
        -string _baseUrl
        +RunAsync()
        +RunStreamAsync()
        +SetEnvAsync()
        +InterruptAsync()
    }

    NaturalLanguageCommandSpace ..> IExecdCommands : "defined by"
    IExecdCommands <|.. CommandsAdapter : "implemented by"
```
Sources: [sdks/sandbox/csharp/src/OpenSandbox/Adapters/CommandsAdapter.cs:29-151]()

---

## Filesystem Adapter & Identity Scoping

The `FilesystemAdapter` class (`OpenSandbox.Adapters.FilesystemAdapter`) implements `IIdentitySandboxFiles` and `IDownloadSandboxFiles`, managing files and directories via `execd` [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-30]().

- **Identity Scoping**: The `WithIdentity(uint uid, uint gid)` method returns a rescoped adapter instance configured with path segments matching `/v1/filesystem/{uid}/{gid}` without mutating the parent instance [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:56-64]().
- **Multipart Uploads**: `WriteFilesAsync` streams file entries using `MultipartFormDataContent` alongside JSON metadata parts [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:131-160]().

Sources: [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-160]()

---

## Adapter Factory (`IAdapterFactory`, `DefaultAdapterFactory`)

The `IAdapterFactory` interface abstracts the instantiation of SDK communication stacks. `DefaultAdapterFactory` handles creating specific domain stacks:
- `LifecycleStack`: Instantiates `SandboxesAdapter` and endpoint caches for server-side coordination [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:35-59]().
- `ExecdStack`: Configures `CommandsAdapter`, `FilesystemAdapter`, `HealthAdapter`, `MetricsAdapter`, and `IsolatedSessionsAdapter` with transfer timeouts and data plane headers [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:62-107]().
- `EgressStack`: Builds `EgressAdapter` and binds credential vault operations [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:110-127]().
- `NetworkPolicyStack`: Configures network policy adapter layers [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:130-145]().

Sources: [sdks/sandbox/csharp/src/OpenSandbox/Factory/DefaultAdapterFactory.cs:26-145]()

---

## Egress Lifecycle Tests & Transfer Timeouts

Comprehensive test suites in `FilesystemTransferTimeoutTests` and `SandboxEgressLifecycleTests` validate sandbox operations, egress policy hooks, credential vault calls, and robustness under slow data transfers [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs:27-114](), [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs:38-72]().

- **Transfer Timeouts**: Guarantees that file uploads and downloads outlive `ConnectionConfig.RequestTimeoutSeconds` while making active progress, utilizing `BodySentSignalingContent` to prevent client-side timeouts during slow transmission phases [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs:38-72]().
- **Server Stalls**: Validates that transfers correctly time out and throw exceptions if the server stops responding after body transmission [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs:158-176]().
- **Egress Lifecycle**: Validates policy checks, network rule patching (`PatchRulesAsync`), rule deletion, and credential vault fetching through `EgressAdapter` [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs:41-82](), [sdks/sandbox/csharp/src/OpenSandbox/Adapters/EgressAdapter.cs:24-143]().

Sources: [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxEgressLifecycleTests.cs:27-114](), [sdks/sandbox/csharp/tests/OpenSandbox.Tests/FilesystemTransferTimeoutTests.cs:38-176](), [sdks/sandbox/csharp/src/OpenSandbox/Adapters/EgressAdapter.cs:24-143]()

---

## Code-Interpreter C# SDK

The code-interpreter C# client library (`OpenSandbox.CodeInterpreter`) builds upon the core OpenSandbox SDK to provide stateful Jupyter kernel session management, code snippet evaluation, multi-language execution, and interactive output rendering within secure sandboxes [sdks/code-interpreter/csharp/src/OpenSandbox.CodeInterpreter/OpenSandbox.CodeInterpreter.csproj:1-15](), [sdks/sandbox/csharp/README.md:1-5]().

Sources: [sdks/code-interpreter/csharp/src/OpenSandbox.CodeInterpreter/OpenSandbox.CodeInterpreter.csproj:1-15](), [sdks/sandbox/csharp/README.md:1-5]()

---

# Page: Client-Side Sandbox Pool

# Client-Side Sandbox Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/client-pool.md](docs/guides/client-pool.md)
- [sdks/sandbox/go/go.mod](sdks/sandbox/go/go.mod)
- [sdks/sandbox/go/go.sum](sdks/sandbox/go/go.sum)
- [sdks/sandbox/go/pool.go](sdks/sandbox/go/pool.go)
- [sdks/sandbox/go/pool_manager.go](sdks/sandbox/go/pool_manager.go)
- [sdks/sandbox/go/pool_manager_test.go](sdks/sandbox/go/pool_manager_test.go)
- [sdks/sandbox/go/pool_retry_test.go](sdks/sandbox/go/pool_retry_test.go)
- [sdks/sandbox/go/pool_test.go](sdks/sandbox/go/pool_test.go)
- [sdks/sandbox/javascript/src/core/exceptions.ts](sdks/sandbox/javascript/src/core/exceptions.ts)
- [sdks/sandbox/javascript/src/internal/abort.ts](sdks/sandbox/javascript/src/internal/abort.ts)
- [sdks/sandbox/javascript/src/internal/readiness.ts](sdks/sandbox/javascript/src/internal/readiness.ts)
- [sdks/sandbox/javascript/src/pool.ts](sdks/sandbox/javascript/src/pool.ts)
- [sdks/sandbox/javascript/src/poolManager.ts](sdks/sandbox/javascript/src/poolManager.ts)
- [sdks/sandbox/javascript/src/poolStore.ts](sdks/sandbox/javascript/src/poolStore.ts)
- [sdks/sandbox/javascript/src/poolTypes.ts](sdks/sandbox/javascript/src/poolTypes.ts)
- [sdks/sandbox/javascript/tests/pool-parity.test.mjs](sdks/sandbox/javascript/tests/pool-parity.test.mjs)
- [sdks/sandbox/javascript/tests/pool.test.mjs](sdks/sandbox/javascript/tests/pool.test.mjs)
- [sdks/sandbox/javascript/tests/public-exports.test.mjs](sdks/sandbox/javascript/tests/public-exports.test.mjs)
- [sdks/sandbox/javascript/tests/sandbox.polling-interval.test.mjs](sdks/sandbox/javascript/tests/sandbox.polling-interval.test.mjs)
- [sdks/sandbox/kotlin/sandbox-pool-redis/README.md](sdks/sandbox/kotlin/sandbox-pool-redis/README.md)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/IdleEntry.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/IdleEntry.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolConfig.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolConfig.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolCreationSpec.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolCreationSpec.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolDestroyModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolDestroyModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolSnapshot.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolSnapshot.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PooledSandboxCreateContext.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PooledSandboxCreateContext.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PooledSandboxCreator.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PooledSandboxCreator.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/StoreCounters.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/StoreCounters.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/TakeIdleResult.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/TakeIdleResult.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/WarmupPlan.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/WarmupPlan.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolManager.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolManager.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolConfigTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolConfigTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconcilerStateTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconcilerStateTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/WarmupPlanTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/WarmupPlanTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolTest.kt)
- [sdks/sandbox/python/src/opensandbox/_async_pool_reconciler.py](sdks/sandbox/python/src/opensandbox/_async_pool_reconciler.py)
- [sdks/sandbox/python/src/opensandbox/_pool_reconciler.py](sdks/sandbox/python/src/opensandbox/_pool_reconciler.py)
- [sdks/sandbox/python/src/opensandbox/pool_async.py](sdks/sandbox/python/src/opensandbox/pool_async.py)
- [sdks/sandbox/python/src/opensandbox/pool_types.py](sdks/sandbox/python/src/opensandbox/pool_types.py)
- [sdks/sandbox/python/src/opensandbox/sync/pool.py](sdks/sandbox/python/src/opensandbox/sync/pool.py)
- [sdks/sandbox/python/tests/test_pool_async.py](sdks/sandbox/python/tests/test_pool_async.py)
- [sdks/sandbox/python/tests/test_pool_config.py](sdks/sandbox/python/tests/test_pool_config.py)
- [sdks/sandbox/python/tests/test_pool_kill_discarded.py](sdks/sandbox/python/tests/test_pool_kill_discarded.py)
- [sdks/sandbox/python/tests/test_pool_sync.py](sdks/sandbox/python/tests/test_pool_sync.py)
- [tests/go/base_e2e_test.go](tests/go/base_e2e_test.go)
- [tests/go/go.mod](tests/go/go.mod)
- [tests/go/go.sum](tests/go/go.sum)
- [tests/go/pool_e2e_test.go](tests/go/pool_e2e_test.go)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolGracefulShutdownE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolGracefulShutdownE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolRedisDistributedE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolRedisDistributedE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolSingleNodeE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolSingleNodeE2ETest.java)
- [tests/javascript/tests/pool_e2e_helpers.ts](tests/javascript/tests/pool_e2e_helpers.ts)
- [tests/javascript/tests/test_sandbox_pool_acquire_lifecycle_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_acquire_lifecycle_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_pool_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_pool_redis_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_redis_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_pool_shutdown_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_shutdown_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_pool_single_node_parity_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_single_node_parity_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_pool_staged_warmup_e2e.test.ts](tests/javascript/tests/test_sandbox_pool_staged_warmup_e2e.test.ts)
- [tests/javascript/vitest.config.ts](tests/javascript/vitest.config.ts)

</details>



The client-side sandbox pool abstraction (OSEP-0005 and OSEP-0021) provides a high-performance mechanism for managing pre-warmed sandbox buffers across multi-language SDKs (Python, Kotlin, Go, and JavaScript/TypeScript) [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:74-82](). By maintaining idle sandboxes ready for immediate use, the pool reduces the latency of `acquire` operations from seconds (server-side provisioning) to milliseconds (local state lookup and health check).

## Overview

The Sandbox Pool architecture is designed for both single-node and distributed environments. It uses a **Reconciler** state machine (`PoolReconciler`) to maintain a target number of idle sandboxes (`maxIdle`) and a **State Store** (`PoolStateStore`) to coordinate membership across workers.

### Key Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `SandboxPool` | The primary entry point for users to `acquire` sandboxes and manage pool lifecycle in Kotlin. | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:108-162]() |
| `SandboxPoolAsync` | The asyncio-compatible entry point for Python. | [sdks/sandbox/python/src/opensandbox/pool_async.py:82-165]() |
| `SandboxPoolSync` | The synchronous entry point for Python. | [sdks/sandbox/python/src/opensandbox/sync/pool.py:83-165]() |
| `DefaultSandboxPool` | The Go implementation of the `SandboxPool` interface. | [sdks/sandbox/go/pool.go:27-215]() |
| `PoolReconciler` | A background state machine that replenishes or shrinks the pool to match `maxIdle`. | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt:20-164]() |
| `PoolStateStore` | Interface for tracking idle sandboxes and coordinating primary lock ownership. | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolStateStore.kt:28-30]() |
| `PoolCreationSpec` | Template defining the image, resources, and configuration for sandboxes created by the pool. | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/pool/PoolCreationSpec.kt:42-53]() |
| `ReconcileState` | Tracks failure counts, exponential backoff, and overall health (`HEALTHY` vs `DEGRADED`). | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt:28-60]() |

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt](), [sdks/sandbox/python/src/opensandbox/pool_async.py](), [sdks/sandbox/python/src/opensandbox/sync/pool.py](), [sdks/sandbox/go/pool.go](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt]()

## Code Entity Space: Pool Architecture

The following diagram bridges the natural language conceptual space to specific code entities across the Kotlin, Python, and Go SDKs.

### Pool Component Relationship
```mermaid
graph TD
    subgraph ClientApplicationSpace["Client Application Space"]
        KP["SandboxPool (SandboxPool.kt)"] --> KC["PoolConfig (PoolConfig.kt)"]
        PP["SandboxPoolAsync (pool_async.py)"] --> PC["AsyncPoolConfig (pool_types.py)"]
        GP["DefaultSandboxPool (pool.go)"] --> GC["PoolConfig (pool.go)"]
        KP --> PS["PoolStateStore (PoolStateStore.kt)"]
        PP --> PS
        GP --> PS
        KP --> PR["PoolReconciler (PoolReconciler.kt)"]
        PP --> AR["run_async_reconcile_tick (_async_pool_reconciler.py)"]
        GP --> GR["runReconcileTick (pool.go)"]
    end

    subgraph DomainModelsAndLogic["Domain Models & Logic"]
        KC --> PCS["PoolCreationSpec (PoolCreationSpec.kt)"]
        PR --> RS["ReconcileState (ReconcileState.kt)"]
        AR --> RS
        GP --> GRS["reconcileState (pool.go)"]
    end

    subgraph StateImplementations["State Store Implementations"]
        PS -.-> IM["InMemoryPoolStateStore (InMemoryPoolStateStore.kt)"]
        PS -.-> RSDS["RedisPoolStateStore (RedisPoolStateStore.kt)"]
    end

    subgraph RemoteLifecyclePlane["Remote Lifecycle Plane"]
        PR -- "SandboxManager.create()" --> OAPI["OpenSandboxServerAPI"]
    end
```
Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:108-162](), [sdks/sandbox/python/src/opensandbox/pool_async.py:82-165](), [sdks/sandbox/go/pool.go:27-215]()

## Scalable Asynchronous Warmup (OSEP-0021)

OSEP-0021 replaces the thread-per-warmup model with a staged asynchronous pipeline in the Kotlin SDK. This decouples logical in-flight warmups from platform thread count, allowing thousands of concurrent warmups without thread exhaustion [docs/guides/client-pool.md:26-39]().

### Staged Warmup Pipeline
```mermaid
flowchart TD
    RT["ReconcileTick (PoolReconciler.kt)"] --> D1["Calculate Deficit & Reserve Inflight"]
    D1 --> CE["Create Executor (ThreadPoolExecutor)"]
    CE -->|create(skipHealthCheck=true)| DQ["DelayQueue (DelayQueue<WarmupTask>)"]
    DQ --> SD["Single Dispatcher + Concurrency Permit"]
    SD --> PCE["Post-Create Executor"]
    PCE --> RC["Readiness Check (HttpClientProvider)"]
    RC -->|retry later| DQ
    RC --> PREP["PrepareOnce (SandboxPreparer)"]
    PREP --> PPC{"PostPrepareCheck Configured?"}
    PPC -->|yes| PPC2["PostPrepareCheck"]
    PPC2 -->|retry later| DQ
    PPC -->|no| RENEW["RenewSandboxTTL (Sandbox.renew)"]
    PPC2 -->|success| RENEW
    RENEW --> CLR["Close Local Resources"]
    CLR --> CS["Commit To StateStore (PoolStateStore.putIdle)"]
    CS --> RI["Release Inflight Capacity"]
```
Sources: [docs/guides/client-pool.md:26-39](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:143-160]()

### Key Performance Optimizations
- **Shared Connection Pool**: A pool-wide `ConnectionPool` is created if absent in the provided `ConnectionConfig`. It sizes connections to `max(warmupConcurrency, 1)` to reduce TCP connection churn during concurrent warmup [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:143-152]().
- **Non-Blocking Delays**: Instead of sleeping threads while polling sandbox readiness or performing health check retries, tasks wait asynchronously in a `DelayQueue`, freeing threads for other work [docs/guides/client-pool.md:26-39]().
- **Staged Executors**: Separates sandbox creation from post-create preparation and health checks via dedicated executors to improve throughput and reduce contention [docs/guides/client-pool.md:26-39]().

Sources: [docs/guides/client-pool.md](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt]()

## PoolReconciler State Machine & Backoff

The core reconciliation logic runs periodically to maintain the pool size close to the configured `maxIdle`. This state machine is realized as `PoolReconciler` in Kotlin, `_pool_reconciler.py` in Python, and `runReconcileTick` in Go.

### Reconciliation Logic Flow

```mermaid
stateDiagram-v2
    [*] --> WaitForTick: Wait for timer (1s tick)
    WaitForTick --> AcquirePrimaryLock
    AcquirePrimaryLock --> PrimaryOwner : lock acquired
    AcquirePrimaryLock --> NotPrimary : lock denied
    NotPrimary --> WaitForTick

    PrimaryOwner --> ReapExpired : remove old/expiring idle
    ReapExpired --> CheckPoolSize

    CheckPoolSize --> ShrinkPool: idleCount > maxIdle
    CheckPoolSize --> CreatePool: idleCount < maxIdle
    ShrinkPool --> CommitShrinking
    CommitShrinking --> WaitForTick

    CreatePool --> AdmitCreates: determine create batch
    AdmitCreates --> CreateExecutor
    CreateExecutor --> OnCreateSuccess
    CreateExecutor --> OnCreateFailure
    OnCreateSuccess --> CommitIdleToStore
    CommitIdleToStore --> WaitForTick
    OnCreateFailure --> BackoffCheck
    BackoffCheck --> WaitForTick

    WaitForTick --> [*]
```

**Key Points:**

- **Primary Lock**: The reconciler attempts to acquire the primary lock via `stateStore.tryAcquirePrimaryLock`. Only the node holding this lock (leader) performs replenishment [sdks/sandbox/python/src/opensandbox/pool_async.py:83-165]().
- **Expired Reaping**: Sandboxes that exceed their idle TTL or are about to expire within `acquireMinRemainingTtl` are evicted from the pool [docs/guides/client-pool.md:26-39]().
- **Pool Sizing**: If the idle count exceeds maxIdle, excess sandboxes are discarded by killing after removing from the store. If below maxIdle, creates are admitted respecting concurrency and failure backoffs [docs/guides/client-pool.md:26-39]() .
- **Failure Handling and Backoff**: Failures during creation increment failure count; past a threshold, the pool enters `DEGRADED` state and exponentially backs off admits [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt:28-60]().
- **Commit Fence**: All `putIdle` operations are fenced ensuring the primary lock is held during state updates, preventing stale writes [docs/guides/client-pool.md:26-39]().

Sources: [sdks/sandbox/python/src/opensandbox/_pool_reconciler.py:20-164](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt:60-164](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt:28-60](), [sdks/sandbox/go/pool.go:176-193]()

## Allocation and Acquire Policies

The `acquire()` API provides sandboxes to the user by either reusing an idle sandbox or doing a direct creation based on the `AcquirePolicy`.

### Acquire Policy Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Pool as "SandboxPool / Async / Go"
    participant Store as "PoolStateStore / AsyncPoolStateStore"
    participant Manager as "SandboxManager"

    Client->>Pool: acquire(policy, timeout)
    Pool->>Store: try_take_idle_with_min_ttl(poolName, minTtl)
    
    alt Idle Sandboxes Available
        Store-->>Pool: Idle SandboxID
        Pool->>Manager: connect(sandboxID)
        Pool->>Pool: run_health_check()
        Pool-->>Client: Sandbox instance
    else Idle Empty + Policy == DIRECT_CREATE
        Pool->>Manager: create(creationSpec)
        Manager-->>Pool: new sandbox
        Pool-->>Client: Sandbox instance
    else Idle Empty + Policy == FAIL_FAST
        Pool-->>Client: PoolEmptyException
    else Idle Empty + Policy == RETRY_NEXT_IDLE or RETRY_NEXT_IDLE_THEN_CREATE
        Pool->>Store: try_take_idle repeat (up to max retries)
        alt Still None and RETRY_NEXT_IDLE_THEN_CREATE
            Pool->>Manager: create(creationSpec)
            Manager-->>Pool: new sandbox
            Pool-->>Client: Sandbox instance
        else
            Pool-->>Client: PoolAcquireFailedException
        end
    end
```

### Supported Policies

- **`DIRECT_CREATE`**: If no idle sandboxes are available or candidates failed health checks, create a sandbox immediately bypassing the pool [sdks/sandbox/python/src/opensandbox/pool_types.py:44-66]().
- **`FAIL_FAST`**: Immediately throw `PoolEmptyException` if no idle sandboxes exist [sdks/sandbox/python/src/opensandbox/pool_types.py:45-65]().
- **`RETRY_NEXT_IDLE`**: Repeatedly try to take an idle sandbox up to `maxAcquireRetries` times before failing [sdks/sandbox/python/src/opensandbox/pool_types.py:56-66]().
- **`RETRY_NEXT_IDLE_THEN_CREATE`**: Attempt up to `maxAcquireRetries` idle candidates; on failure, fallback to direct creation [sdks/sandbox/python/src/opensandbox/pool_types.py:56-66]().

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt:210-270](), [sdks/sandbox/python/src/opensandbox/pool_async.py:167-245](), [sdks/sandbox/go/pool.go:225-270]()

## State Stores: InMemory & Redis

The `PoolStateStore` abstraction enables the pool to operate across various deployment modes:

### InMemory

- Implements the state store purely in local memory.
- Suitable for single-process environments or tests.
- Implemented as `InMemoryPoolStateStore` in Kotlin with a parallel `InMemoryAsyncPoolStateStore` in Python [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/InMemoryPoolStateStore.kt](), [sdks/sandbox/python/src/opensandbox/_async_pool_store.py]().

### Redis

- Provides a distributed, atomic, and durable state store for multi-node deployments.
- Uses Lua scripting for atomic operations like `tryTakeIdle` and shelving idle sandboxes.
- Maintains a fencing primary lock with TTL-based ownership.
- All mutation operations guard with fencing, ensuring no stale concurrent writes [docs/guides/client-pool.md:26-30]().

Sources: [docs/guides/client-pool.md](), [sdks/sandbox/python/src/opensandbox/pool_async.py]()

## Configuration Parameters

| Parameter | Default | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| `maxIdle` | (Required) | Target number of sandboxes to keep ready in the idle pool. Best-effort only. | [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150]() |
| `warmupConcurrency` | `ceil(maxIdle * 0.2)` | Maximum number of concurrent warmup workers during replenish. Limits thread and QPS consumption. | [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150]() |
| `acquireMinRemainingTtl` | `min(60s, idleTimeout/2)` | Minimum TTL remaining on an idle sandbox for it to be considered fresh for acquire. | [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150]() |
| `primaryLockTtl` | 60 seconds | TTL duration for the distributed primary ownership lock — controls leadership liveness. | [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150]() |
| `degradedThreshold` | 3 | Number of consecutive failures before marking pool as degraded and activating backoff. | [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150]() |

Sources: [sdks/sandbox/python/src/opensandbox/pool_async.py:122-150](), [sdks/sandbox/python/src/opensandbox/pool_types.py:120-150](), [sdks/sandbox/go/pool.go:137-143]()

---

This page detailed the client-side sandbox pool abstraction embodying OSEP-0005 and OSEP-0021, covering core implementation concepts, data flow, key code entities, and major design decisions for pool state management and asynchronous warmup.

Sources:  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPool.kt](),  
[sdks/sandbox/python/src/opensandbox/pool_async.py](),  
[sdks/sandbox/python/src/opensandbox/sync/pool.py](),  
[sdks/sandbox/go/pool.go](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/PoolReconciler.kt](),  
[docs/guides/client-pool.md](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/pool/ReconcileState.kt](),  
[sdks/sandbox/python/src/opensandbox/pool_types.py]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdks/mcp.md](docs/sdks/mcp.md)
- [sdks/mcp/sandbox/python/LICENSE](sdks/mcp/sandbox/python/LICENSE)
- [sdks/mcp/sandbox/python/README.md](sdks/mcp/sandbox/python/README.md)
- [sdks/mcp/sandbox/python/src/opensandbox_mcp/__init__.py](sdks/mcp/sandbox/python/src/opensandbox_mcp/__init__.py)
- [sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py](sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py)
- [sdks/mcp/sandbox/python/src/opensandbox_mcp/py.typed](sdks/mcp/sandbox/python/src/opensandbox_mcp/py.typed)
- [sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py](sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py)
- [sdks/mcp/sandbox/python/tests/test_cli.py](sdks/mcp/sandbox/python/tests/test_cli.py)
- [sdks/mcp/sandbox/python/tests/test_command_tools.py](sdks/mcp/sandbox/python/tests/test_command_tools.py)
- [sdks/mcp/sandbox/python/tests/test_mcp2_migration.py](sdks/mcp/sandbox/python/tests/test_mcp2_migration.py)
- [sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py](sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py)
- [sdks/mcp/sandbox/python/tests/test_server_tools.py](sdks/mcp/sandbox/python/tests/test_server_tools.py)
- [sdks/sandbox/csharp/src/OpenSandbox/Core/EndpointCache.cs](sdks/sandbox/csharp/src/OpenSandbox/Core/EndpointCache.cs)

</details>



## Purpose and Scope

The `opensandbox-mcp` server implements the Model Context Protocol (MCP) to expose OpenSandbox Python SDK capabilities directly to AI clients such as Claude Code, Cursor, and other MCP-compliant clients [sdks/mcp/sandbox/python/README.md:1-6](). It acts as a bridge between the Natural Language Space of large language models and the Code Entity Space of the underlying SDK `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:24-52]()`, enabling clients to programmatically provision and manage sandbox environments, execute shell commands, manipulate filesystem assets, and query resource metrics through a standardized 21-tool registry `[sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py:33-33]()`.

Sources: `[sdks/mcp/sandbox/python/README.md:1-6]()`, `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:24-52]()`, `[sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py:33-33]()`

---

## Architecture & Server State Management

The MCP server targets the MCP 2.x API specification via `MCPServer` and manages an in-memory state dictionary (`ServerState`) of active sandbox instances `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:55-76]()`. Thread-safe registration and in-flight connection deduplication are enforced using `asyncio.Lock` and concurrent task tracking `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:55-84]()`.

To prevent per-call operations from inadvertently tearing down shared network transports across different sandboxes, the server utilizes `_borrowed_config` to clone connection configurations with `_owns_transport = False` `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:108-115]()`.

### Tool Registry to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        T_Create["sandbox_create"]
        T_Connect["sandbox_connect"]
        T_Kill["sandbox_kill"]
        T_CommandRun["command_run"]
        T_CommandStatus["command_get_status"]
        T_CommandLogs["command_get_logs"]
        T_FileRead["file_read"]
        T_FileWrite["file_write"]
    end

    subgraph "Code_Entity_Space"
        S_State["opensandbox_mcp.server.ServerState"]
        S_Sandbox["opensandbox.Sandbox"]
        S_Manager["opensandbox.SandboxManager"]
        S_Commands["opensandbox.commands.CommandsAdapter"]
        S_Filesystem["opensandbox.files.FilesystemAdapter"]
        S_Config["opensandbox.config.ConnectionConfig"]
    end

    T_Create -->|"calls register"| S_State
    T_Create -->|"instantiates"| S_Sandbox
    T_Connect -->|"_get_or_connect_sandbox"| S_State
    T_Kill -->|"invokes kill"| S_Manager
    T_CommandRun -->|"runs via adapter"| S_Commands
    T_CommandStatus -->|"queries status"| S_Commands
    T_CommandLogs -->|"reads background logs"| S_Commands
    T_FileRead -->|"reads file via adapter"| S_Filesystem
    T_FileWrite -->|"writes file via adapter"| S_Filesystem

    S_State -->|"holds dict"| S_Sandbox
    S_Sandbox -->|"uses config"| S_Config
```

Sources: `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:55-184]()`

---

## Core Implementation Classes & Functions

The implementation is modularized around state management, tool decorators, and connection helpers `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:1-184]()`:

- **`ServerState`**: Maintains `sandboxes: dict[str, Sandbox]` and an in-flight `connecting` task mapping to prevent race conditions during concurrent `sandbox_connect` calls `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:55-76]()`.
- **`register_tools()`**: Binds all MCP tool definitions to the `MCPServer` instance, wrapping execution blocks to intercept `SandboxException` and map them to MCP `ToolError` responses `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:117-147]()`.
- **`_borrowed_config()`**: Clones the server-wide `ConnectionConfig` setting `_owns_transport = False` so individual sandbox calls do not close transport sockets prematurely `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:108-115]()`.
- **`_get_or_connect_sandbox()`**: Performs lookup in `ServerState`, leveraging asynchronous locking and task coalescing so concurrent requests for an un-registered sandbox ID only trigger a single connection attempt `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:161-184]()`.

Sources: `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:1-184]()`

---

## Tool Execution Flow

This sequence diagram details the interaction between an MCP client, the tool wrapper layer, `ServerState`, and the underlying `opensandbox.Sandbox` SDK during execution.

```mermaid
sequenceDiagram
    participant Client as "MCP_Client"
    participant Server as "opensandbox_mcp.server"
    participant State as "ServerState"
    participant SDK as "opensandbox.Sandbox"
    participant API as "OpenSandbox_API"

    Client->>Server: Call "sandbox_create"
    Server->>SDK: Sandbox.create(config)
    SDK->>API: POST /sandboxes
    API-->>SDK: Sandbox Created (id)
    SDK-->>Server: Sandbox instance
    Server->>State: add(sandbox)
    Server-->>Client: CallToolResult (sandbox_id)

    Client->>Server: Call "command_run"
    Server->>State: _get_or_connect_sandbox(sandbox_id)
    State-->>Server: Sandbox instance
    Server->>SDK: sandbox.commands.run(command)
    SDK->>API: POST /sandboxes/{id}/commands
    API-->>SDK: Execution result
    SDK-->>Server: Execution model
    Server-->>Client: CallToolResult (stdout/stderr)
```

Sources: `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:55-184]()`

---

## Tool Categories

The MCP server exposes 21 declarative tools across three functional categories `[sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py:33-33]()`:

### Sandbox Lifecycle Tools
- `sandbox_create`: Provision a new sandbox and register it in local `ServerState` `[sdks/mcp/sandbox/python/README.md:110-119]()`.
- `sandbox_connect`: Attach to an existing remote sandbox ID and register locally `[sdks/mcp/sandbox/python/README.md:111-119]()`.
- `sandbox_kill`: Terminate a sandbox by ID `[sdks/mcp/sandbox/python/README.md:112-119]()`.
- `sandbox_get_info`: Fetch sandbox metadata and status `[sdks/mcp/sandbox/python/README.md:113-119]()`.
- `sandbox_list`: List sandboxes matching an optional filter `[sdks/mcp/sandbox/python/README.md:114-119]()`.
- `sandbox_renew`: Extend sandbox expiration TTL `[sdks/mcp/sandbox/python/README.md:115-119]()`.
- `sandbox_healthcheck`: Verify container/microVM health status `[sdks/mcp/sandbox/python/README.md:116-119]()`.
- `sandbox_get_metrics`: Retrieve CPU, memory, and storage metrics `[sdks/mcp/sandbox/python/README.md:117-119]()`.
- `sandbox_get_endpoint`: Resolve network endpoints for exposed ports `[sdks/mcp/sandbox/python/README.md:118-119]()`.

### Command Execution Tools
- `command_run`: Execute a shell command synchronously or in the background (`background=true`) `[sdks/mcp/sandbox/python/README.md:122-125]()`.
- `command_get_status`: Retrieve execution running state, exit code, and error details `[sdks/mcp/sandbox/python/README.md:123-125]()`.
- `command_get_logs`: Read incremental output streams for background commands using a server-side byte offset `cursor` `[sdks/mcp/sandbox/python/README.md:124-125]()`.
- `command_interrupt`: Send an interrupt signal to a running command `[sdks/mcp/sandbox/python/README.md:125-125]()`.

### Filesystem Tools
- `file_read`, `file_write`, `file_delete`, `file_search`, `file_create_directories`, `file_delete_directories`, `file_move`, and `file_replace_contents` [sdks/mcp/sandbox/python/README.md:129-137]().

Sources: `[sdks/mcp/sandbox/python/README.md:108-137]()`, `[sdks/mcp/sandbox/python/tests/test_mcp2_protocol.py:33-33]()`

---

## CLI Entrypoint & Configuration Options

The CLI entrypoint is defined in `opensandbox_mcp.__main__`, supporting argument parsing for transport configuration, network bindings, and SDK connection overrides `[sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py:26-102]`.

| CLI Parameter               | Environment Variable       | Default           | Purpose                                                     |
|-----------------------------|----------------------------|-------------------|-------------------------------------------------------------|
| `--transport`               | N/A                        | `stdio`           | Transport mode: `stdio` or `streamable-http`                |
| `--host`                    | N/A                        | `127.0.0.1`       | Bind host for `streamable-http`                             |
| `--port`                    | N/A                        | `8000`            | Bind port for `streamable-http`                             |
| `--api-key`                 | `OPEN_SANDBOX_API_KEY`     | `None`            | API key override for authentication                         |
| `--domain`                  | `OPEN_SANDBOX_DOMAIN`      | `None`            | Target API domain endpoint                                  |
| `--protocol`                | N/A                        | `http`            | API request protocol (`http` or `https`)                    |
| `--request-timeout-seconds` | N/A                        | `30`              | HTTP request timeout in seconds                             |
| `--use-server-proxy`        | N/A                        | `False`           | Deprecated maintenance mode server proxy fallback           |

Sources: `[sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py:26-102]()`

---

## Transports & Integrations

The server supports two execution modes `[sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py:31-35]()`:
- **`stdio`**: Communicates over standard input/output streams, ideal for direct integration with local coding assistants like Claude Code or Cursor `[sdks/mcp/sandbox/python/README.md:58-87]()`.
- **`streamable-http`**: Binds an HTTP listener (`/mcp` routes) to serve multiple clients over network streams `[sdks/mcp/sandbox/python/README.md:45-55]()`.

Sources: `[sdks/mcp/sandbox/python/README.md:45-87]()`, `[sdks/mcp/sandbox/python/src/opensandbox_mcp/__main__.py:31-35]()`

---

# Summary

The `opensandbox-mcp` server provides a robust, state-managed MCP 2.x implementation over the OpenSandbox Python SDK `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:22-52]()`. By mapping natural language intent to concrete SDK adapters for lifecycles, execution, and filesystem management, it empowers AI coding agents to operate secure containerized micro-environments safely.

Sources: `[sdks/mcp/sandbox/python/src/opensandbox_mcp/server.py:22-52]()`

---

# Page: SDK Telemetry & Tracing

# SDK Telemetry & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/sandbox/csharp/src/OpenSandbox/Sandbox.cs](sdks/sandbox/csharp/src/OpenSandbox/Sandbox.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxReadinessDiagnosticsTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/SandboxReadinessDiagnosticsTests.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/WakeRetryTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/WakeRetryTests.cs)
- [sdks/sandbox/go/wake_retry_test.go](sdks/sandbox/go/wake_retry_test.go)
- [sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts](sdks/sandbox/javascript/src/adapters/sandboxesAdapter.ts)
- [sdks/sandbox/javascript/src/config/wakeRetry.ts](sdks/sandbox/javascript/src/config/wakeRetry.ts)
- [sdks/sandbox/javascript/src/factory/adapterFactory.ts](sdks/sandbox/javascript/src/factory/adapterFactory.ts)
- [sdks/sandbox/javascript/src/index.ts](sdks/sandbox/javascript/src/index.ts)
- [sdks/sandbox/javascript/src/internal/lifecycleMetrics.ts](sdks/sandbox/javascript/src/internal/lifecycleMetrics.ts)
- [sdks/sandbox/javascript/src/manager.ts](sdks/sandbox/javascript/src/manager.ts)
- [sdks/sandbox/javascript/src/sandbox.ts](sdks/sandbox/javascript/src/sandbox.ts)
- [sdks/sandbox/javascript/src/services/sandboxes.ts](sdks/sandbox/javascript/src/services/sandboxes.ts)
- [sdks/sandbox/javascript/tests/sandbox.create.test.mjs](sdks/sandbox/javascript/tests/sandbox.create.test.mjs)
- [sdks/sandbox/javascript/tests/sandboxes.lifecycle.test.mjs](sdks/sandbox/javascript/tests/sandboxes.lifecycle.test.mjs)
- [sdks/sandbox/javascript/tests/wakeRetry.test.mjs](sdks/sandbox/javascript/tests/wakeRetry.test.mjs)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecision.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecision.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptor.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicy.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicy.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemTransferTimeoutTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemTransferTimeoutTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupLoggingTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupLoggingTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupTracingTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupTracingTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcomeTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcomeTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecisionTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryDecisionTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptorTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryInterceptorTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicyTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/transport/RetryPolicyTest.kt)
- [sdks/sandbox/python/src/opensandbox/models/__init__.py](sdks/sandbox/python/src/opensandbox/models/__init__.py)

</details>



This leaf page details the SDK-side observability architecture across OpenSandbox multi-language client SDKs (Python, JS/TS, Kotlin/Java, Go, C#). It covers client identification conventions via `User-Agent` headers, fire-and-forget lifecycle metrics reporting to `POST /v1/metrics/events`, OpenTelemetry context propagation, structured pool warmup tracing (`PoolTracer` and `WarmupOutcome`), and shared telemetry initialization across Go components.

Sources:
- `oseps/0010-opentelemetry-instrumentation.md` ()
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:33-41` ()

---

## 1. SDK User-Agent Conventions & Client Identification

OpenSandbox SDKs identify themselves across HTTP request headers using a standardized `User-Agent` string format. This header allows the lifecycle server (`opensandbox-server`) to log, route, and aggregate telemetry by SDK language and precise release version.

Each language SDK maintains its version string as a constant or package metadata property, which is appended to the standard identifier prefix:

- **Kotlin / Java SDK**: `"OpenSandbox-Kotlin-SDK/<version>"`  
  Example: `OpenSandbox-Kotlin-SDK/1.0.19`  
  Reference: `HttpClientProvider.kt:56-56` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:56-56]()

- **C# SDK**: `"OpenSandbox-CSharp-SDK/<version>"`  
  Example: `OpenSandbox-CSharp-SDK/0.1.5`  
  Reference: `LifecycleMetricsReporter.cs:103-104` [sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:103-104]()

- **JavaScript / TypeScript SDK**: `"OpenSandbox-JS-SDK/<version>"`  
  Example: `OpenSandbox-JS-SDK/0.1.11`  

- **Go SDK**: `"OpenSandbox-Go-SDK/<version>"` matching the module release tag  

Title: User-Agent Propagation to Lifecycle Server
```mermaid
graph TD
    subgraph "ClientCodeSpace"
        CC["ConnectionConfig"] -->|"extracts version"| UA["UserAgentHeader"]
        UA -->|"injects via interceptor"| REQ["HttpClientRequest"]
    end
    subgraph "ServerSpace"
        REQ -->|"POST /v1/metrics/events"| SRV["opensandbox-server"]
        SRV -->|"parses User-Agent"| OTLP["OTLPPipeline"]
    end
```
Sources:
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:56-56` ()
- `sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:103-104` ()

---

## 2. Lifecycle Metrics Reporting (`POST /v1/metrics/events`)

SDKs optionally report sandbox creation latency and end-to-end success/failure state back to the lifecycle server via `POST /v1/metrics/events`.

### Design Invariants
1. **Best-Effort Execution**: Telemetry reporting is strictly fire-and-forget. Failures, timeouts, or non-2xx responses never propagate to the caller or interfere with `Sandbox.create` / `Sandbox.CreateAsync`.  
   See: `LifecycleMetricsReporter.kt:42-76` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:42-76](),  
   `LifecycleMetricsReporter.cs:67-74` [sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:67-74]()

2. **Construction and Scheduling Guard**: Payload construction and scheduling (e.g., thread or async task creation) are fully enclosed within top-level try/catch blocks. If URL formatting or payload serialization throws an exception (e.g., invalid `baseUrl`), the telemetry error is swallowed and never replaces the original creation failure.  
   See: `LifecycleMetricsReporter.kt:77-152` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:77-152]()

3. **Payload Structure**: The JSON payload contains execution telemetry excluding any user content, typically with the following shape:

```json
{
  "eventType": "sandbox.create",
  "sandboxId": "sbx_...",
  "image": "python:3.12",
  "createDurationMs": 1842,
  "success": true
}
```

### Implementation Classes

| Language | Reporter Class / Function | Location |
|----------|---------------------------|----------|
| Python   | `report_sandbox_create_metric` | `sdks/sandbox/python/src/opensandbox/internal/lifecycle_metrics.py` |
| Kotlin   | `LifecycleMetricsReporter`        | `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:42-155` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:42-155]() |
| C#       | `LifecycleMetricsReporter`        | `sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:34-125` [sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:34-125]() |

Title: Lifecycle Metrics Reporting Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["SandboxCreationRequest"] -->|"reports metrics"| NM["MetricEventPayload"]
    end
    subgraph "CodeEntitySpace"
        SC["SandboxCreate"] -->|"invokes reportSandboxCreate"| LMR["LifecycleMetricsReporter"]
        LMR -->|"checks disableMetrics"| CC["ConnectionConfig"]
        CC -->|Enabled| REQ["RequestBuilder"]
        CC -->|Disabled| SKP["SkipTelemetry"]
        REQ -->|"enqueue"| HTTP["HttpClient"]
    end
    NM -.-> LMR
```
Sources:
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:42-155` ()
- `sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:34-125` ()
- `sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporterTest.kt:55-64` ()

---

## 3. OpenTelemetry Tracing Hooks & Pool Warmup Tracing

The Kotlin/Java SDK (`com.alibaba.opensandbox:sandbox`) provides built-in, opt-in OpenTelemetry tracing for client-side `SandboxPool` warmup flows. When tracing is enabled via `ConnectionConfig.enableTracing`, the HTTP client injects W3C trace context headers (`traceparent`) into all outgoing requests via an interceptor (`HttpClientProvider.kt:59-70` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:59-70]()).

### Key Tracing Components

- **`PoolTracer`** (internal class) tracks warmup lifecycle spans and injects span IDs into SLF4J MDC for log correlation (`PoolTracer.kt:34-166` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:34-166]()).  
- **`WarmupOutcome`** enums define canonical error categories and warmup stages to standardize telemetry reporting (`WarmupOutcome.kt:26-112` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt:26-112]()).

### Traced Warmup Lifecycle Spans

| Span Name                         | Description                                                       |
|----------------------------------|-------------------------------------------------------------------|
| `pool.warmup`                    | Root span for entire warmup task lifecycle, backdated to submission time (`PoolTracer.kt:163-163` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:163-163]()) |
| `pool.warmup.create`             | Sandbox creation invocation (`PoolTracer.kt:164-164` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:164-164]()) |
| `pool.warmup.readiness`          | Pre-prepare health check (`PoolTracer.kt:165-165` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:165-165]()) |
| `pool.warmup.prepare`            | User preparation script execution (`PoolTracer.kt:166-166` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:166-166]()) |
| `pool.warmup.post_prepare_readiness` | Optional post-preparation validation                         |
| `pool.warmup.renew`              | Server-side sandbox TTL renewal                                   |
| `pool.warmup.commit`             | Registration with pool state store                                |

### Error Category Enums

| Enum Name           | Values (sample)                                      | Description                         |
|---------------------|-----------------------------------------------------|-----------------------------------|
| `WarmupStage`       | `ADMISSION`, `CREATE`, `READINESS`, `PREPARE`, `POST_PREPARE_READINESS`, `RENEW`, `COMMIT` | Warmup lifecycle stage where error occurred (`WarmupOutcome.kt:26-36` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt:26-36]()) |
| `WarmupResult`      | `SUCCESS`, `FAILURE`, `DROPPED`, `CANCELLED`        | Final outcome of a warmup task (`WarmupOutcome.kt:38-45` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt:38-45]())    |
| `WarmupErrorCategory` | `RATE_LIMIT`, `HTTP_4XX`, `HTTP_5XX`, `TIMEOUT`, `CONNECTION`, `CALLBACK`, `STATE_STORE`, `UNCLASSIFIED` | Categorization of failure reason (`WarmupOutcome.kt:65-77` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt:65-77]()) |

Title: Pool Warmup Tracing Concepts to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SandboxPoolWarmupTask"]
        B["WarmupStages"]
        C["OpenTelemetryTracing"]
    end
    subgraph "CodeEntitySpace"
        PT["PoolTracer"]
        WO["WarmupOutcome"]
        CC["ConnectionConfig"]
    end
    A --> PT
    B --> WO
    C --> CC
    PT --> WO
```
Sources:
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/PoolTracer.kt:34-166` ()
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/pool/WarmupOutcome.kt:26-112` ()
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:59-70` ()
- `sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/PoolWarmupTracingTest.kt:116-148` ()

---

## 4. Configuration & Opt-Out Controls

Telemetry and tracing behavior can be enabled or disabled via environment variables and configuration options across all SDKs.

### Disabling Metrics

- **Environment Variable**:  
  Set `OPENSANDBOX_DISABLE_METRICS=1` globally to disable all lifecycle metrics emission.

- **Language-Specific ConnectionConfig Flags**:

| SDK Language | Disable Metrics Flag |
|--------------|----------------------|
| Python       | `ConnectionConfig(disable_metrics=True)` |
| JS/TS        | `new ConnectionConfig({ disableMetrics: true })` |
| Go           | `opensandbox.ConnectionConfig{DisableMetrics: true}` |
| C#           | `new ConnectionConfig(new ConnectionConfigOptions { DisableMetrics = true })` |
| Kotlin       | `ConnectionConfig.builder().disableMetrics(true).build()` |

### Enabling Tracing

- Supported in Kotlin/Java SDK's client-side sandbox pooling:  
  Set `ConnectionConfig.builder().enableTracing(true).build()` to enable OpenTelemetry tracing hooks.

Sources:
- `sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/LifecycleMetricsReporter.kt:38-41` ()
- `sdks/sandbox/csharp/src/OpenSandbox/Internal/LifecycleMetricsReporter.cs:27-33` ()

---

## 5. Shared Go Component Telemetry Initialization

The Go runtime components (`execd`, `egress`, `ingress`) share a common OpenTelemetry metrics initialization library located in `components/internal/telemetry/init.go`. This library:

- Configures the OTLP HTTP metrics exporter with endpoint environment variables (`OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`, `OTEL_EXPORTER_OTLP_ENDPOINT`) or node IP fallback.
- Supports disabling metrics via environment variables `OTEL_SDK_DISABLED=true` or `OTEL_METRICS_EXPORTER=none`.
- Sets up `MeterProvider` with OpenTelemetry metric instruments suited for the specific component.

Sources:
- `components/internal/telemetry/init.go:15-138` ()

---

## 6. Egress Sidecar Telemetry Allow Policies

To enable metrics export from the egress sidecar when the operator applies a deny-all policy by default, an automatic egress allow policy is injected for OTLP telemetry destination hosts detected from environment variables (`components/egress/telemetry_allow.go:15-69`()).

Sources:
- `components/egress/telemetry_allow.go:15-69` ()

---

# Page: Command, Filesystem & Isolated Session APIs

# Command, Filesystem & Isolated Session APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/pkg/runtime/isolated_session_ctrl.go](components/execd/pkg/runtime/isolated_session_ctrl.go)
- [components/execd/pkg/runtime/isolated_session_test.go](components/execd/pkg/runtime/isolated_session_test.go)
- [components/execd/pkg/web/controller/isolated_session.go](components/execd/pkg/web/controller/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session.go](components/execd/pkg/web/model/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session_test.go](components/execd/pkg/web/model/isolated_session_test.go)
- [docs/guides/isolation-sessions.md](docs/guides/isolation-sessions.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs)
- [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts](sdks/sandbox/javascript/src/adapters/commandsAdapter.ts)
- [sdks/sandbox/javascript/src/adapters/downloadResponse.ts](sdks/sandbox/javascript/src/adapters/downloadResponse.ts)
- [sdks/sandbox/javascript/src/adapters/isolatedSessionsAdapter.ts](sdks/sandbox/javascript/src/adapters/isolatedSessionsAdapter.ts)
- [sdks/sandbox/javascript/src/api/execd.ts](sdks/sandbox/javascript/src/api/execd.ts)
- [sdks/sandbox/javascript/src/models/execd.ts](sdks/sandbox/javascript/src/models/execd.ts)
- [sdks/sandbox/javascript/src/models/isolated.ts](sdks/sandbox/javascript/src/models/isolated.ts)
- [sdks/sandbox/javascript/src/services/execdCommands.ts](sdks/sandbox/javascript/src/services/execdCommands.ts)
- [sdks/sandbox/javascript/src/services/isolatedSessions.ts](sdks/sandbox/javascript/src/services/isolatedSessions.ts)
- [sdks/sandbox/javascript/tests/commands.get-logs-empty-tail.test.mjs](sdks/sandbox/javascript/tests/commands.get-logs-empty-tail.test.mjs)
- [sdks/sandbox/javascript/tests/commands.run.test.mjs](sdks/sandbox/javascript/tests/commands.run.test.mjs)
- [sdks/sandbox/javascript/tests/filesystem.download-response.test.mjs](sdks/sandbox/javascript/tests/filesystem.download-response.test.mjs)
- [sdks/sandbox/javascript/tests/isolationAttach.test.mjs](sdks/sandbox/javascript/tests/isolationAttach.test.mjs)
- [sdks/sandbox/javascript/tests/isolationBackground.test.mjs](sdks/sandbox/javascript/tests/isolationBackground.test.mjs)
- [sdks/sandbox/javascript/tests/isolationRunOnce.test.mjs](sdks/sandbox/javascript/tests/isolationRunOnce.test.mjs)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/RunCommandRequest.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/RunCommandRequest.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/RunInSessionRequest.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/executions/RunInSessionRequest.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Commands.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Commands.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Filesystem.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Filesystem.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExecutionConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/ExecutionConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/DownloadResponseMapper.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/DownloadResponseMapper.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedFilesystemAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedFilesystemAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapterTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapterTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt)
- [sdks/sandbox/python/src/opensandbox/__init__.py](sdks/sandbox/python/src/opensandbox/__init__.py)
- [sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py](sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/download_response.py](sdks/sandbox/python/src/opensandbox/adapters/download_response.py)
- [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py](sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/isolated_adapter.py](sdks/sandbox/python/src/opensandbox/adapters/isolated_adapter.py)
- [sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py](sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py)
- [sdks/sandbox/python/src/opensandbox/models/isolated.py](sdks/sandbox/python/src/opensandbox/models/isolated.py)
- [sdks/sandbox/python/src/opensandbox/pool.py](sdks/sandbox/python/src/opensandbox/pool.py)
- [sdks/sandbox/python/src/opensandbox/services/command.py](sdks/sandbox/python/src/opensandbox/services/command.py)
- [sdks/sandbox/python/src/opensandbox/services/isolated.py](sdks/sandbox/python/src/opensandbox/services/isolated.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/command_adapter.py](sdks/sandbox/python/src/opensandbox/sync/adapters/command_adapter.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py](sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/isolated_adapter.py](sdks/sandbox/python/src/opensandbox/sync/adapters/isolated_adapter.py)
- [sdks/sandbox/python/src/opensandbox/sync/adapters/isolated_filesystem_adapter.py](sdks/sandbox/python/src/opensandbox/sync/adapters/isolated_filesystem_adapter.py)
- [sdks/sandbox/python/src/opensandbox/sync/services/command.py](sdks/sandbox/python/src/opensandbox/sync/services/command.py)
- [sdks/sandbox/python/src/opensandbox/sync/services/isolated.py](sdks/sandbox/python/src/opensandbox/sync/services/isolated.py)
- [sdks/sandbox/python/tests/test_command_service_adapter_streaming.py](sdks/sandbox/python/tests/test_command_service_adapter_streaming.py)
- [sdks/sandbox/python/tests/test_filesystem_download_cleanup.py](sdks/sandbox/python/tests/test_filesystem_download_cleanup.py)
- [sdks/sandbox/python/tests/test_filesystem_download_close_unread.py](sdks/sandbox/python/tests/test_filesystem_download_close_unread.py)
- [sdks/sandbox/python/tests/test_filesystem_download_response.py](sdks/sandbox/python/tests/test_filesystem_download_response.py)
- [sdks/sandbox/python/tests/test_filesystem_upload_transport.py](sdks/sandbox/python/tests/test_filesystem_upload_transport.py)
- [sdks/sandbox/python/tests/test_isolated_service_import.py](sdks/sandbox/python/tests/test_isolated_service_import.py)
- [sdks/sandbox/python/tests/test_redirect_integration.py](sdks/sandbox/python/tests/test_redirect_integration.py)
- [sdks/sandbox/python/tests/test_sync_command_service_adapter_streaming.py](sdks/sandbox/python/tests/test_sync_command_service_adapter_streaming.py)
- [specs/execd-api.yaml](specs/execd-api.yaml)

</details>



This page provides a comprehensive cross-language reference for the `execd`-facing adapters within the OpenSandbox multi-language SDK ecosystem (Python, JavaScript/TypeScript, Kotlin/Java, Go, and C#). These adapters serve as clients to the in-sandbox execution daemon (`execd`), managing command execution with live Server-Sent Events (SSE) streaming, filesystem read/write/upload operations, and support for hardened isolated sessions for run-once code execution environments [specs/execd-api.yaml:49-50]().

---

## 1. Command Execution & SSE Streaming Adapters

The command execution API enables running shell commands and scripts inside sandboxes with real-time streaming of output via Server-Sent Events (SSE). Commands can be run as one-off invocations or within persistent bash sessions, supporting both foreground and background execution modes [specs/execd-api.yaml:36-40]().

### API Overview

- **Endpoints:**
  - `POST /command`: Run a shell command with optional background execution [specs/execd-api.yaml:290-300]().
  - `POST /session`: Create a new persistent bash session [specs/execd-api.yaml:162-168]().
  - `POST /session/{sessionId}/run`: Run commands under an existing session [specs/execd-api.yaml:175-186]().
  - `DELETE /command/{executionId}/interrupt`: Interrupt a running command [specs/execd-api.yaml:302-310]().

- **Streaming:**
  Command outputs (`stdout`, `stderr`), completion events, and error events stream back over SSE, enabling incremental client-side processing [specs/execd-api.yaml:135-141]().

### Cross-Language Implementation Architecture

| Language | Client Adapter Class | HTTP Client / Streaming Mechanism | Key Files |
| -------- | ------------------- | -------------------------------- | ----------|
| **Python** | `CommandsAdapter` / `CommandsAdapterSync` | `httpx.AsyncClient` / `httpx.Client` + SSE iteration via async/sync event readers | [sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py:77-185](), [sdks/sandbox/python/src/opensandbox/sync/adapters/command_adapter.py:72-178]() |
| **JavaScript/TypeScript** | `CommandsAdapter` | `fetch` + event stream parsing with `parseJsonEventStream` | [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:174-182]() |
| **Kotlin** | `CommandsAdapter` | OkHttp HTTP + custom SSE dispatcher | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt:107-149]() |
| **Go** | `ExecdClient` | Go `net/http` client + line-by-line scanner / stream handler | [sdks/sandbox/go/execd.go:33-45]() |

Title: "Command Execution – API and Client Layers"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        User["User / Client SDK"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ClientAdapter["CommandsAdapter / CommandsAdapterSync"]
        ExecdApiClient["ExecdClient"]
    end
    subgraph ExecdRuntime["execd Daemon Service"]
        ExecdRoute["POST /command or POST /session/{sessionId}/run"]
    end

    User -->|"run(command)"| ClientAdapter
    ClientAdapter -->|"_execute_streaming_request()"| ExecdApiClient
    ExecdApiClient -->|"HTTP SSE stream"| ExecdRoute
    ExecdRoute -->|"Spawn shell / process"| ExecdRuntime
```
Sources:  
[specs/execd-api.yaml:36-40](),  
[specs/execd-api.yaml:135-141](),  
[specs/execd-api.yaml:162-168](),  
[specs/execd-api.yaml:175-186](),  
[specs/execd-api.yaml:290-300](),  
[specs/execd-api.yaml:302-310](),  
[sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py:77-185](),  
[sdks/sandbox/python/src/opensandbox/sync/adapters/command_adapter.py:72-178](),  
[sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:174-182](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt:107-149](),  
[sdks/sandbox/go/execd.go:33-45]()

---

## 2. Filesystem Adapters

Filesystem adapters enable comprehensive file system operations inside sandboxes: read, write, move, set permissions, search, upload, and download files or directories. The adapter layer uses generated API clients for metadata operations while performing direct HTTP multipart uploads and ranged downloads for binary data [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:90-100]().

### Key Features

- **File Read Patterns:**  
  Supports entire files or byte range reads (via HTTP `Range` header), and line-offset based reads using `offset` and `limit` query parameters [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:164-202](), [sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py:157-206]().

- **File Upload:**  
  Uses multipart form-data HTTP POST to `/files/upload` with safe header transmission [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:101-131](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:290-320]() (Kotlin example).

- **Streaming:**  
  Provides streaming interfaces for downloads (returning iterators over bytes) to handle large files efficiently [sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py:189-206](), [sdks/sandbox/python/tests/test_filesystem_download_response.py:139-158]().

### Cross-Language Implementation Architecture

| Language | Filesystem Adapter Class | Networking Approach | Key Files |
| -------- | ------------------------ | ------------------- | --------- |
| Python (async) | `FilesystemAdapter` | `httpx.AsyncClient` with multipart file uploads and streaming GET downloads | [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:90-146]() |
| Python (sync) | `FilesystemAdapterSync` | `httpx.Client` for sync operations and streaming | [sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py:87-125]() |
| JS/TS | `FilesystemAdapter` | `fetch` with multipart/form-data and streamed responses | [sdks/sandbox/javascript/src/adapters/downloadResponse.ts:1-50]() |
| Kotlin | `FilesystemAdapter` | OkHttp-based generated client and direct HTTP calls | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:64-90]() |
| C# | `FilesystemAdapter` | `HttpClientWrapper` with multipart form data and transfer streams | [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-64]() |

Title: "Filesystem Request Path – Metadata vs Binary Transfer"
```mermaid
graph TD
    subgraph ClientSpace["Client SDK Space"]
        UserCode["User Application Code"]
        FSAdapter["FilesystemAdapter / FilesystemAdapterSync"]
    end
    subgraph ExecdDataPlane["execd HTTP API Space"]
        UploadRoute["POST /files/upload"]
        DownloadRoute["GET /files/download"]
    end

    UserCode -->|"readFile() / writeFilesAsync()"| FSAdapter
    FSAdapter -->|"Multipart HTTP POST"| UploadRoute
    FSAdapter -->|"Range/Offset HTTP GET"| DownloadRoute
```
Sources:  
[sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:90-146](),  
[sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py:87-125](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:290-320](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:64-90](),  
[sdks/sandbox/javascript/src/adapters/downloadResponse.ts:1-50](),  
[sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-64](),  
[sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:164-202](),  
[sdks/sandbox/python/src/opensandbox/sync/adapters/filesystem_adapter.py:157-206](),  
[sdks/sandbox/python/tests/test_filesystem_download_response.py:139-158]()

---

## 3. Isolated Session & Filesystem Adapters

Isolated sessions provide a hardened, resource-bounded, ephemeral execution environment inside the sandbox, powered by Bubblewrap (`bwrap`) containerization and bind mounts [docs/guides/isolation-sessions.md:69-70](). These allow secure multi-step execution workflows without contaminating the general command environment.

### Session & Run Lifecycle

- **Creation:**  
  Clients create isolated sessions via `POST /v1/isolated/session` specifying workspace directories, overlay mounts, bind mounts, and network sharing options [specs/execd-api.yaml:1000-1010](). The `IsolatedRunner` in `execd` manages the lifecycle of these sessions, including garbage collection of idle sessions [components/execd/pkg/runtime/isolated_session_ctrl.go:138-186]().

- **Execution:**  
  Commands inside the isolated session run with specified timeouts in foreground mode or as background runs returning a session ID for asynchronous status and logs fetching [specs/execd-api.yaml:1012-1022]().

- **Cleanup:**  
  Sessions can be deleted for resource release via explicit teardown [specs/execd-api.yaml:990-998](). The `IsolatedRunner` also handles cleanup of failed startup sessions [components/execd/pkg/runtime/isolated_session_ctrl.go:197-217]().

### Cross-Language Session Adapters

| Language | Session Adapter Class | Description | Key Files |
| -------- | -------------------- | ----------- | --------- |
| Go | `ExecdClient` / session helpers | Hardening with Bubblewrap and resource limits, background task management | [components/execd/pkg/runtime/isolated_session_ctrl.go:51-61]() |
| Kotlin | `IsolatedSessionsAdapter` | Domain service wrapping isolated session API | [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt:1-50]() |
| Python | `IsolatedFilesystemAdapter` / `IsolatedSessionsAdapter` | Async and sync session lifecycle and filesystem management | [sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py:63-112]() |
| C# | `IsolatedSessionsAdapter` | Session creation, run, poll, and delete | [sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs:1-50]() |

Title: "Isolated Session Lifecycle"
```mermaid
graph TD
    Client[Client SDK] --> CreateSession["POST /v1/isolated/session"]
    CreateSession --> Execd[execd Daemon]
    Execd --> bwrap[Bubblewrap Process]
    bwrap --> Bash[Long-lived Bash Shell]

    Client --> RunCommand["POST /v1/isolated/session/{id}/run"]
    RunCommand --> Execd
    Execd --> Bash

    Client --> DeleteSession["DELETE /v1/isolated/session/{id}"]
    DeleteSession --> Execd
    Execd --> Cleanup[Resource Cleanup]

    subgraph ExecdInternal["execd Internal"]
        IsolatedRunner[IsolatedRunner]
        GC[Idle Session Garbage Collection]
    end

    Execd --> IsolatedRunner
    IsolatedRunner --> GC
    GC --> Cleanup
```
Sources:  
[docs/guides/isolation-sessions.md:69-70](),  
[specs/execd-api.yaml:990-998](),  
[specs/execd-api.yaml:1000-1010](),  
[specs/execd-api.yaml:1012-1022](),  
[components/execd/pkg/runtime/isolated_session_ctrl.go:51-61](),  
[components/execd/pkg/runtime/isolated_session_ctrl.go:138-186](),  
[components/execd/pkg/runtime/isolated_session_ctrl.go:197-217](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt:1-50](),  
[sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py:63-112](),  
[sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs:1-50]()

---

## 4. Shared Models & Exception Converters

All client SDKs map common `execd` API errors into language-specific exceptions, facilitating idiomatic error handling [sdks/sandbox/python/src/opensandbox/adapters/converter/exception_converter.py:1-40]().

### Standard Exception Mappings

| Exception Type                  | Cause                                                                       | Languages / Notes                         |
| -------------------------------| ----------------------------------------------------------------------------|------------------------------------------|
| `InvalidArgumentException`      | Validation failures on client side, e.g. empty commands, invalid env keys   | Python/Kotlin/JS enforce strict validation [sdks/sandbox/python/src/opensandbox/exceptions.py:1-50]()      |
| `SandboxApiException`           | Upstream HTTP 4xx/5xx with request ID; `CommandExecError` from execd        | Wraps HTTP and execd internal errors [sdks/sandbox/python/src/opensandbox/exceptions.py:1-50]()     |
| `SandboxRateLimitException`     | Resource token exhaustion; concurrency limits                              | Provides throttling signals               |

Shared utility functions build environment variable setting commands securely and validate keys for injecting environment variables into command sessions, such as `buildSetEnvCommand`, maintaining compatible behavior to avoid injection or NUL byte attacks [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:126-141]().

Sources:  
[sdks/sandbox/python/src/opensandbox/adapters/converter/exception_converter.py:1-40](),  
[sdks/sandbox/python/src/opensandbox/exceptions.py:1-50](),  
[sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:126-141]()

---

## 5. Summary of Key Classes per Language

| Language      | Command Class       | Filesystem Class        | Isolated Session Class         |
| ------------- | ------------------- | ----------------------- | ------------------------------|
| **Python**    | `CommandsAdapter`, `CommandsAdapterSync` [sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py:77-185]() | `FilesystemAdapter`, `FilesystemAdapterSync` [sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:90-146]() | `IsolatedFilesystemAdapter` [sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py:63-73]() |
| **JavaScript**| `CommandsAdapter` [sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:174-182]() | `FilesystemAdapter` | `IsolatedSessionsAdapter` [sdks/sandbox/javascript/src/adapters/isolatedSessionsAdapter.ts:1-50]() |
| **Kotlin**    | `CommandsAdapter` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt:107-149]() | `FilesystemAdapter` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:64-90]() | `IsolatedSessionsAdapter` [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt:1-50]() |
| **Go**        | `ExecdClient` [sdks/sandbox/go/execd.go:33-45]() | Sync adapters leveraging `http.Client` | `ExecdClient` session helpers [components/execd/pkg/runtime/isolated_session_ctrl.go:51-61]() |
| **C#**        | `CommandsAdapter` | `FilesystemAdapter` [sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-35]() | `IsolatedSessionsAdapter` |

Sources:  
[sdks/sandbox/python/src/opensandbox/adapters/command_adapter.py:77-185](),  
[sdks/sandbox/python/src/opensandbox/adapters/filesystem_adapter.py:90-146](),  
[sdks/sandbox/python/src/opensandbox/adapters/isolated_filesystem_adapter.py:63-73](),  
[sdks/sandbox/javascript/src/adapters/commandsAdapter.ts:174-182](),  
[sdks/sandbox/javascript/src/adapters/isolatedSessionsAdapter.ts:1-50](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/CommandsAdapter.kt:107-149](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/FilesystemAdapter.kt:64-90](),  
[sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt:1-50](),  
[sdks/sandbox/go/execd.go:33-45](),  
[components/execd/pkg/runtime/isolated_session_ctrl.go:51-61](),  
[sdks/sandbox/csharp/src/OpenSandbox/Adapters/FilesystemAdapter.cs:29-35]()

---

# Page: CLI (osb)

# CLI (osb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/src/opensandbox_cli/client.py](cli/src/opensandbox_cli/client.py)
- [cli/src/opensandbox_cli/commands/command.py](cli/src/opensandbox_cli/commands/command.py)
- [cli/src/opensandbox_cli/commands/config_cmd.py](cli/src/opensandbox_cli/commands/config_cmd.py)
- [cli/src/opensandbox_cli/commands/devops.py](cli/src/opensandbox_cli/commands/devops.py)
- [cli/src/opensandbox_cli/commands/diagnostics.py](cli/src/opensandbox_cli/commands/diagnostics.py)
- [cli/src/opensandbox_cli/commands/file.py](cli/src/opensandbox_cli/commands/file.py)
- [cli/src/opensandbox_cli/commands/sandbox.py](cli/src/opensandbox_cli/commands/sandbox.py)
- [cli/src/opensandbox_cli/commands/skills.py](cli/src/opensandbox_cli/commands/skills.py)
- [cli/src/opensandbox_cli/commands/snapshot.py](cli/src/opensandbox_cli/commands/snapshot.py)
- [cli/src/opensandbox_cli/commands/template.py](cli/src/opensandbox_cli/commands/template.py)
- [cli/src/opensandbox_cli/commands/terminal.py](cli/src/opensandbox_cli/commands/terminal.py)
- [cli/src/opensandbox_cli/config.py](cli/src/opensandbox_cli/config.py)
- [cli/src/opensandbox_cli/main.py](cli/src/opensandbox_cli/main.py)
- [cli/src/opensandbox_cli/output.py](cli/src/opensandbox_cli/output.py)
- [cli/src/opensandbox_cli/skill_registry.py](cli/src/opensandbox_cli/skill_registry.py)
- [cli/src/opensandbox_cli/skills/opensandbox-command-execution.md](cli/src/opensandbox_cli/skills/opensandbox-command-execution.md)
- [cli/src/opensandbox_cli/skills/opensandbox-file-operations.md](cli/src/opensandbox_cli/skills/opensandbox-file-operations.md)
- [cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md](cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md)
- [cli/src/opensandbox_cli/utils.py](cli/src/opensandbox_cli/utils.py)
- [cli/tests/test_cli_help.py](cli/tests/test_cli_help.py)
- [cli/tests/test_commands.py](cli/tests/test_commands.py)
- [cli/tests/test_config.py](cli/tests/test_config.py)
- [cli/tests/test_duration_overflow.py](cli/tests/test_duration_overflow.py)
- [cli/tests/test_output.py](cli/tests/test_output.py)
- [cli/tests/test_output_encoding.py](cli/tests/test_output_encoding.py)
- [cli/tests/test_skills.py](cli/tests/test_skills.py)
- [cli/tests/test_utils.py](cli/tests/test_utils.py)
- [docs/cli/index.md](docs/cli/index.md)

</details>



The purpose of this page is to provide a high-level overview of the `osb` command-line interface, its configuration model, command groups, agent skill installation workflows, and development setup [cli/README.md:1-13](), [cli/src/opensandbox_cli/commands/skills.py:15-17]().

`osb` is the command-line interface for OpenSandbox. It supports common daily workflows such as creating and managing sandboxes, building golden-image templates, running commands inside sandboxes, reading and modifying sandbox files, inspecting network egress policies, managing the Credential Vault, collecting diagnostics, and installing AI agent skills [cli/README.md:1-13](). It is built on top of the OpenSandbox Python SDK using the `click` framework [cli/pyproject.toml:44-56](), providing a streamlined path from the terminal to working sandbox environments [cli/README.md:1-13]().

This is a parent page. For in-depth details, see the child pages:
- [CLI Commands Reference](#6.1) — Complete reference for all command groups, options, and usage examples.
- [CLI Agent Skills](#6.2) — Bundled agent skills system, supported targets, and the install/uninstall workflow.

Sources: [cli/README.md:1-13](), [cli/src/opensandbox_cli/commands/skills.py:15-17](), [cli/pyproject.toml:44-56]()

---

## CLI Architecture & Context

The CLI is implemented with the `click` framework (`BannerGroup` and `cli`) and maintains a `ClientContext` instance (`ctx.obj`) to carry shared state, including connection configuration and resolved SDK client wrappers [cli/src/opensandbox_cli/main.py:85-167](). This context manages connection parameters resolved dynamically from CLI flags, environment variables, and configuration files [cli/src/opensandbox_cli/main.py:99-166]().

### Natural Language Space to Code Entity Space Mapping

The diagram below maps top-level natural language `osb` commands and groups to the Python command modules, configuration resolution functions, and SDK client entities [cli/src/opensandbox_cli/main.py:27-39]().

Title: CLI Command Groups to Code Entities
```mermaid
graph TD
  subgraph CLI_Root["cli/src/opensandbox_cli/main.py"]
    OSB["osb"]
    OSB --> CCTX["ClientContext"]
  end

  subgraph Command_Groups["cli/src/opensandbox_cli/commands/"]
    CCTX --> SG["sandbox_group cli/src/opensandbox_cli/commands/sandbox.py"]
    CCTX --> CG["command_group cli/src/opensandbox_cli/commands/command.py"]
    CCTX --> FG["file_group cli/src/opensandbox_cli/commands/file.py"]
    CCTX --> SKG["skills_group cli/src/opensandbox_cli/commands/skills.py"]
    CCTX --> CVG["credential_vault_group cli/src/opensandbox_cli/commands/credential_vault.py"]
    CCTX --> DG["diagnostics_group cli/src/opensandbox_cli/commands/diagnostics.py"]
    CCTX --> DVG["devops_group cli/src/opensandbox_cli/commands/devops.py"]
    CCTX --> CFG["config_group cli/src/opensandbox_cli/commands/config_cmd.py"]
    CCTX --> EGG["egress_group cli/src/opensandbox_cli/commands/egress.py"]
  end

  subgraph SDK_Layer["OpenSandbox Python SDK"]
    SG --> SBOX["SandboxSync opensandbox.sync.sandbox"]
    CG --> CMD["CommandsAdapter opensandbox.adapters.commands"]
    FG --> FS["FilesystemAdapter opensandbox.adapters.filesystem"]
    CVG --> CVA["CredentialVaultAdapter opensandbox.adapters.vault"]
    DG --> DIA["DiagnosticsAdapter opensandbox.adapters.diagnostics"]
    EGG --> EGRESSA["EgressAdapter opensandbox.adapters.egress"]
  end

  subgraph Config_Layer["Configuration Logic"]
    CFG --> RESOLVE["resolve_config opensandbox_cli.config"]
  end
```

Sources: [cli/src/opensandbox_cli/main.py:27-179](), [cli/src/opensandbox_cli/commands/sandbox.py:53-59]()

---

## Configuration Model

The CLI configuration uses a layered resolution strategy: command-line options take highest precedence, followed by environment variables (`OPEN_SANDBOX_API_KEY`, `OPEN_SANDBOX_DOMAIN`), configuration files (such as `~/.opensandbox/config.toml`), and hardcoded defaults [cli/src/opensandbox_cli/main.py:99-158](). Resolution is performed by `resolve_config()` and stored in `ClientContext` [cli/src/opensandbox_cli/main.py:151-166]().

Users manage configuration files through the `osb config` command group, which supports initialization (`osb config init`), inspecting settings (`osb config show`), and updating individual parameters (`osb config set section.field value`) [cli/tests/test_commands.py:124-187]().

For detailed configuration parameters, file schemas, and management commands, see [CLI Commands Reference](#6.1).

Sources: [cli/src/opensandbox_cli/main.py:99-166](), [cli/tests/test_commands.py:124-187]()

---

## Command Groups

The CLI organizes its capabilities into dedicated command groups implemented across modules in `cli/src/opensandbox_cli/commands/` [cli/src/opensandbox_cli/main.py:27-38]():

| Command Group          | Purpose                                                                                   | Example Commands                                          |
|-----------------------|-------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **sandbox**            | Manage sandbox lifecycle: create, list, inspect, pause, resume, kill, renew, endpoints    | `osb sandbox create`, `osb sandbox kill` [cli/tests/test_cli_help.py:63-64]() |
| **template**           | Manage golden-image templates: create, get, list, delete                                 | `osb template create`, `osb template list` [cli/tests/test_cli_help.py:72-73]() |
| **snapshot**           | Manage sandbox snapshots: create, get, list, delete                                     | `osb snapshot create`, `osb snapshot list` [cli/tests/test_cli_help.py:72-73]() |
| **command**            | Run commands inside sandboxes with foreground or background execution                     | `osb command run`, `osb command status` [cli/tests/test_cli_help.py:80-81]() |
| **file**               | Filesystem operations inside sandboxes: cat, write, upload, download, rm, mv, mkdir etc. | `osb file cat`, `osb file write` [cli/tests/test_cli_help.py:94-95]() |
| **egress**             | Inspect and patch sandbox network egress policies                                        | `osb egress get`, `osb egress patch` [cli/tests/test_cli_help.py:110-111]() |
| **credential-vault**   | Manage Credential Vault: secrets, bindings, and proxy setup                              | `osb credential-vault create`, `osb credential-vault get` [cli/tests/test_cli_help.py:118-126]() |
| **diagnostics**        | Low-level sandbox diagnostics such as logs and events                                   | `osb diagnostics logs`, `osb diagnostics events` [cli/tests/test_cli_help.py:147-164]() |
| **devops**             | Experimental diagnostics and troubleshooting commands                                   | `osb devops logs`, `osb devops inspect` [cli/tests/test_cli_help.py:141-142]() |
| **skills**             | Install, list, show, and uninstall AI agent skills                                      | `osb skills install`, `osb skills list` [cli/tests/test_cli_help.py:171-172]() |
| **config**             | CLI configuration management                                                            | `osb config init`, `osb config show` [cli/tests/test_cli_help.py:133-134]() |

For complete usage documentation and options, see [CLI Commands Reference](#6.1).

Sources: [cli/src/opensandbox_cli/main.py:27-38](), [cli/tests/test_cli_help.py:30-172]()

---

## Agent Skills

OpenSandbox bundles an agent skills system that exposes OpenSandbox development rules and APIs to AI coding assistants [cli/src/opensandbox_cli/commands/skills.py:15-17](). The CLI's `osb skills` command group interacts with the built-in registry to install, inspect, list, and remove these skills [cli/src/opensandbox_cli/commands/skills.py:15-180]().

Skills are maintained as Markdown files under `cli/src/opensandbox_cli/skills/` and are rendered for target developer tools (such as Claude Code, Cursor, Codex, GitHub Copilot, Windsurf, Cline, and OpenCode) across `project` or `global` scopes [cli/src/opensandbox_cli/commands/skills.py:65-180](), [cli/src/opensandbox_cli/skill_registry.py:1-42]().

### Agent Skills Natural Language to Code Entity Space Mapping

The diagram below correlates the natural language skill concepts with their backing code entities in the skill registry module.

Title: Agent Skills Architecture to Code Entities
```mermaid
graph TD
  subgraph CLI_Skills["cli/src/opensandbox_cli/commands/skills.py"]
    SKG["skills_group"] --> INST["install/uninstall commands"]
  end

  subgraph Skill_Registry["cli/src/opensandbox_cli/skill_registry.py"]
    INST --> REG["skill_registry.py"]
    REG --> BUILTIN["BUILTIN_SKILLS dict"]
    BUILTIN --> SPEC["SkillSpec dataclass"]
  end

  subgraph Skill_Sources["cli/src/opensandbox_cli/skills/"]
    SPEC --> MD1["opensandbox-sandbox-lifecycle.md"]
    SPEC --> MD2["opensandbox-command-execution.md"]
    SPEC --> MD3["opensandbox-file-operations.md"]
  end

  subgraph Target_Config["Target Scopes"]
    INST --> TARGETS["_TARGETS dict"]
    TARGETS --> SCOPES["project / global scope copy/append"]
  end
```

For detailed information on available skills, supported targets, and workflows, see [CLI Agent Skills](#6.2).

Sources: [cli/src/opensandbox_cli/commands/skills.py:15-180](), [cli/src/opensandbox_cli/skill_registry.py:1-42]()

---

## Development Setup

The `osb` CLI is a Python package configured via `pyproject.toml`, targeting Python 3.10+ and relying on `hatchling` as its build backend [cli/pyproject.toml:1-43](). It depends on `opensandbox`, `click`, `rich`, `pyyaml`, `tomlkit`, and `websockets` [cli/pyproject.toml:44-56]().

### Installation & Testing

To install the CLI package globally or in a tool environment:

```bash
pip install opensandbox-cli
```

or via `uv`:

```bash
uv tool install opensandbox-cli
```

For local development, install dependencies and execute the test suite using `pytest`:

```bash
uv sync --frozen
uv run pytest
```

The CLI unit test suite (`cli/tests/test_commands.py`) patches `ClientContext` and `resolve_config()` to intercept SDK calls with `MagicMock`, enabling full validation of command parsing, options, and output formatting without requiring a live server [cli/tests/test_commands.py:15-94]().

Sources: [cli/README.md:16-45](), [cli/pyproject.toml:1-56](), [cli/tests/test_commands.py:15-94]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/src/opensandbox_cli/client.py](cli/src/opensandbox_cli/client.py)
- [cli/src/opensandbox_cli/commands/command.py](cli/src/opensandbox_cli/commands/command.py)
- [cli/src/opensandbox_cli/commands/config_cmd.py](cli/src/opensandbox_cli/commands/config_cmd.py)
- [cli/src/opensandbox_cli/commands/devops.py](cli/src/opensandbox_cli/commands/devops.py)
- [cli/src/opensandbox_cli/commands/diagnostics.py](cli/src/opensandbox_cli/commands/diagnostics.py)
- [cli/src/opensandbox_cli/commands/file.py](cli/src/opensandbox_cli/commands/file.py)
- [cli/src/opensandbox_cli/commands/sandbox.py](cli/src/opensandbox_cli/commands/sandbox.py)
- [cli/src/opensandbox_cli/commands/skills.py](cli/src/opensandbox_cli/commands/skills.py)
- [cli/src/opensandbox_cli/commands/snapshot.py](cli/src/opensandbox_cli/commands/snapshot.py)
- [cli/src/opensandbox_cli/commands/template.py](cli/src/opensandbox_cli/commands/template.py)
- [cli/src/opensandbox_cli/commands/terminal.py](cli/src/opensandbox_cli/commands/terminal.py)
- [cli/src/opensandbox_cli/config.py](cli/src/opensandbox_cli/config.py)
- [cli/src/opensandbox_cli/main.py](cli/src/opensandbox_cli/main.py)
- [cli/src/opensandbox_cli/output.py](cli/src/opensandbox_cli/output.py)
- [cli/src/opensandbox_cli/skill_registry.py](cli/src/opensandbox_cli/skill_registry.py)
- [cli/src/opensandbox_cli/skills/opensandbox-command-execution.md](cli/src/opensandbox_cli/skills/opensandbox-command-execution.md)
- [cli/src/opensandbox_cli/skills/opensandbox-file-operations.md](cli/src/opensandbox_cli/skills/opensandbox-file-operations.md)
- [cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md](cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md)
- [cli/src/opensandbox_cli/utils.py](cli/src/opensandbox_cli/utils.py)
- [cli/tests/test_cli_help.py](cli/tests/test_cli_help.py)
- [cli/tests/test_commands.py](cli/tests/test_commands.py)
- [cli/tests/test_config.py](cli/tests/test_config.py)
- [cli/tests/test_duration_overflow.py](cli/tests/test_duration_overflow.py)
- [cli/tests/test_output.py](cli/tests/test_output.py)
- [cli/tests/test_output_encoding.py](cli/tests/test_output_encoding.py)
- [cli/tests/test_skills.py](cli/tests/test_skills.py)
- [cli/tests/test_utils.py](cli/tests/test_utils.py)
- [docs/cli/index.md](docs/cli/index.md)

</details>



The purpose and scope of this page is to provide a comprehensive technical reference for all OpenSandbox CLI (`osb`) command groups [cli/README.md:1-12](). It covers implementation details, data flow via the `ClientContext` class [cli/src/opensandbox_cli/client.py:33-122](), key command groups (sandbox lifecycle, command execution, file operations, egress policy, credential vault, diagnostics, devops, and agent skills) [cli/tests/test_cli_help.py:30-157](), and configuration management [cli/tests/test_commands.py:116-185]().

Sources: [cli/README.md:1-12](), [cli/src/opensandbox_cli/client.py:33-122](), [cli/tests/test_cli_help.py:30-157](), [cli/tests/test_commands.py:116-185]()

---

## Implementation Architecture

The `osb` CLI is architected as a hierarchical set of command groups implemented in Python using the Click framework. These groups correspond to OpenSandbox subsystems and map almost one-to-one to Python SDK abstractions [cli/tests/test_cli_help.py:30-157]().

### Data Flow and Context Management

The core context object is `ClientContext` [cli/src/opensandbox_cli/client.py:33-122](), which manages:

- The resolved configuration (combining config files, environment variables, and CLI flags via `resolve_config`) [cli/src/opensandbox_cli/main.py:130-168]()
- Cached SDK clients for sandbox lifecycle and runtime commands [cli/src/opensandbox_cli/client.py:87-115]()
- Output formatting via `OutputFormatter` [cli/src/opensandbox_cli/output.py:1-60]()

The root Click `cli` group creates a `ClientContext`, which is passed to all command handlers [cli/src/opensandbox_cli/main.py:113-168](). Commands call into sandbox managers or command/file adapters from the Python SDK, then use `OutputFormatter` for uniform output rendering [cli/src/opensandbox_cli/output.py:1-60]().

### Diagram: CLI Configuration & Initialization (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserCmd["User CLI Input: osb --config config.toml sandbox create"] --> CLIEntry["opensandbox_cli.main:cli"]
    CLIEntry --> ResolveCfg["opensandbox_cli.config:resolve_config"]
    ResolveCfg --> ClientCtx["opensandbox_cli.client:ClientContext"]
    ClientCtx --> ManagerSync["ClientContext.get_manager() -> SandboxManagerSync"]
    ClientCtx --> SandboxSync["ClientContext.connect_sandbox() -> SandboxSync"]
    ClientCtx --> Formatter["opensandbox_cli.output:OutputFormatter"]
```

Sources: [cli/src/opensandbox_cli/main.py:113-168](), [cli/src/opensandbox_cli/client.py:33-122](), [cli/src/opensandbox_cli/config.py:1-60](), [cli/src/opensandbox_cli/output.py:1-60]()

---

## Command Groups Reference

### 1. Sandbox Lifecycle (`osb sandbox`)

This command group manages the sandbox lifecycle: creation, listing, inspection, termination, pause/resume, renewal, health checks, endpoint resolution, and metrics [cli/src/opensandbox_cli/commands/sandbox.py:15-184]().

It interfaces with `SandboxManagerSync` and `SandboxSync` to perform these operations, precisely mapping CLI flags into SDK request models and handling validation and output formatting [cli/src/opensandbox_cli/commands/sandbox.py:83-184]().

| Command      | Implementation Function   | Key SDK Method              | Description                                                   |
|--------------|---------------------------|-----------------------------|---------------------------------------------------------------|
| `create`     | `sandbox_create`           | `SandboxSync.create`         | Create a new sandbox from image/template/snapshot or request file with full options [cli/src/opensandbox_cli/commands/sandbox.py:83-186](). |
| `list`       | `sandbox_list`             | `SandboxManagerSync.list_sandboxes` | List sandboxes by filtering on state, metadata, or labels [cli/src/opensandbox_cli/commands/sandbox.py:61-80](). |
| `get`        | `sandbox_get`              | `SandboxManagerSync.get_sandbox` | Retrieve metadata for a specific sandbox ID.                  |
| `kill`       | `sandbox_kill`             | `SandboxManagerSync.kill_sandbox` | Immediately terminate a sandbox.                             |
| `pause`      | `sandbox_pause`            | `SandboxManagerSync.pause_sandbox` | Suspend a sandbox and optionally snapshot state.           |
| `resume`     | `sandbox_resume`           | `SandboxManagerSync.resume_sandbox` | Resume a paused sandbox.                                     |
| `renew`      | `sandbox_renew`            | `SandboxManagerSync.renew_sandbox_expiration` | Extend sandbox expiration time.                      |
| `endpoint`   | `sandbox_endpoint`         | `SandboxSync.get_endpoint`  | Obtain a sandbox port endpoint for exposed services.          |
| `health`     | `sandbox_health`           | `SandboxSync.get_health`    | Check sandbox health/readiness.                               |
| `metrics`    | `sandbox_metrics`          | `SandboxSync.get_metrics`   | Retrieve Prometheus-compatible OpenTelemetry metrics.         |

Sources: [cli/src/opensandbox_cli/commands/sandbox.py:15-184](), [cli/src/opensandbox_cli/client.py:87-101]()

### Diagram: Sandbox Creation Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    CLI_Create["osb sandbox create --image python:3.12"] --> Handler["opensandbox_cli.commands.sandbox:sandbox_create"]
    Handler --> ParseArgs["Extract options & request file"]
    ParseArgs --> SDKCall["opensandbox.sync.sandbox:SandboxSync.create"]
    SDKCall --> ServerAPI["POST /v1/sandboxes"]
    ServerAPI --> Runtime["Docker/Kubernetes Runtime Backend"]
```

Sources: [cli/src/opensandbox_cli/commands/sandbox.py:15-184](), [cli/src/opensandbox_cli/client.py:87-101]()

---

### 2. Command Execution (`osb command`)

Enables running commands inside sandboxes via the `execd` daemon. This group provides:

- Foreground command execution with streamed stdout/stderr output [cli/src/opensandbox_cli/commands/command.py:45-66]()
- Background command execution returning an execution tracking ID [cli/src/opensandbox_cli/commands/command.py:69-120]()
- Status querying for running commands [cli/src/opensandbox_cli/commands/command.py:121-145]()
- Access to logs and the ability to interrupt commands [cli/src/opensandbox_cli/commands/command.py:146-183]()
- Persistent sessions for multi-command stateful runs [cli/src/opensandbox_cli/commands/command.py:15-60]()

The main dispatcher builds command payloads either as shell strings or argv lists, connects to a sandbox, runs commands with or without output streaming handlers, and handles error reporting [cli/src/opensandbox_cli/commands/command.py:69-189]().

Sources: [cli/src/opensandbox_cli/commands/command.py:15-183](), [cli/tests/test_cli_help.py:75-87]()

---

### 3. File Operations (`osb file`)

This group provides filesystem-like operations inside sandboxes, abstracting the `execd` file API. Commands include `cat`, `write`, `upload`, `download`, `rm`, `mv`, `mkdir`, `rmdir`, `search`, `info`, `chmod`, and `replace` [cli/src/opensandbox_cli/commands/file.py:15-189]().

All operations map directly to methods on the `SandboxSync.files` adapter from the Python SDK [cli/src/opensandbox_cli/commands/file.py:15-189]().

### Diagram: File Operations Routing

```mermaid
graph LR
    subgraph CLI_File_Commands["cli/src/opensandbox_cli/commands/file.py"]
        Cat["file cat"]
        Write["file write"]
        Upload["file upload"]
        Download["file download"]
    end

    subgraph SDK_File_Operations["sdk/python/opensandbox/sync/sandbox.py"]
        CatSDK["SandboxSync.files.read_file"]
        WriteSDK["SandboxSync.files.write_file"]
        UploadSDK["SandboxSync.files.upload_file"]
        DownloadSDK["SandboxSync.files.download_file"]
    end

    Cat --> CatSDK
    Write --> WriteSDK
    Upload --> UploadSDK
    Download --> DownloadSDK
```

Sources: [cli/src/opensandbox_cli/commands/file.py:15-189](), [cli/tests/test_cli_help.py:89-95]()

---

### 4. Egress Policy Management (`osb egress`)

This lightweight group manages the sandbox network egress policy enforced by the egress sidecar. It exposes operations to:

- `get` the current `NetworkPolicy` including DNS and nftables rules
- `patch` the policy incrementally, e.g., adding or modifying rules [cli/tests/test_cli_help.py:97-103]()

The CLI commands wrap the Python SDK egress methods to query or update runtime outgoing network rules, adjusting sandbox connectivity dynamically.

Sources: [cli/tests/test_cli_help.py:97-103](), [cli/README.md:212-231]()

---

### 5. Credential Vault Management (`osb credential-vault`)

This group manages sandbox-local outbound credentials and credential bindings used by the egress sidecar for transparent proxy support. Commands include:

- `create` a vault with JSON/YAML initialization payload
- `patch` existing credentials or bindings using optimistic concurrency (`expectedRevision`)
- `get` vault metadata with sanitized fields (plaintext secrets write-only)
- `credential list/get` and `binding list/get` for inspecting stored secrets and associations
- `delete` vault state to clean up persisted credentials

These commands invoke respective Python SDK credential vault adapters acting on the sandbox runtime [cli/tests/test_cli_help.py:105-118]().

Sources: [cli/tests/test_cli_help.py:105-118](), [cli/README.md:232-249]()

---

### 6. Diagnostics and DevOps (`osb diagnostics`, `osb devops`)

The CLI provides two diagnostics surfaces with overlapping scope:

#### Diagnostics (`osb diagnostics`)

Stable JSON API commands retrieving diagnostic descriptors for sandbox logs and events with rich scope selection like `container` logs and `runtime` events [cli/src/opensandbox_cli/commands/diagnostics.py:67-126]().

Uses `SandboxManagerSync.get_diagnostic_logs` and `get_diagnostic_events` to fetch structured `DiagnosticContent` objects, which print formatted and paginated data [cli/src/opensandbox_cli/commands/diagnostics.py:67-126]().

#### DevOps (`osb devops`)

A legacy plain-text diagnostics interface for `logs`, `inspect`, `events`, and combined `summary`, designed primarily for human and agent troubleshooting workflows. It hits server endpoints returning textual blobs or JSON depending on the presence of the `scope` query parameter [server/opensandbox_server/api/devops.py:62-108]().

### Diagram: Diagnostics API Flow

```mermaid
graph TD
    diagLogs["osb diagnostics logs <sandbox-id> --scope <scope>"] --> ctx["opensandbox_cli.client:ClientContext"]
    diagEvents["osb diagnostics events <sandbox-id> --scope <scope>"] --> ctx

    ctx --> mgrLogs["SandboxManagerSync.get_diagnostic_logs"]
    ctx --> mgrEvents["SandboxManagerSync.get_diagnostic_events"]

    mgrLogs --> apiLogs["GET /v1/sandboxes/{id}/diagnostics/logs?scope=<scope>"]
    mgrEvents --> apiEvents["GET /v1/sandboxes/{id}/diagnostics/events?scope=<scope>"]

    ctx -- "Renders DiagnosticContent" --> formatter["opensandbox_cli.output:OutputFormatter"]
```

Sources: [cli/src/opensandbox_cli/commands/diagnostics.py:67-126](), [cli/src/opensandbox_cli/commands/devops.py:23-116](), [cli/src/opensandbox_cli/client.py:33-122](), [server/opensandbox_server/api/devops.py:62-108]()

---

### 7. Agent Skills (`osb skills`)

This group manages AI agent instruction files ("skills") that teach coding agents how to use the `osb` CLI [cli/tests/test_skills.py:15-184]().

Commands include:

- `list`: Enumerates built-in skills and supported target agents (Claude, Codex, Copilot, etc.) [cli/tests/test_skills.py:63-80]()
- `show`: Displays the skill definition and usage [cli/tests/test_skills.py:81-97]()
- `install`: Installs skill files/templates into specified agent targets and scopes (project/global) [cli/tests/test_skills.py:135-169]()
- `uninstall`: Removes installed skills

The installation logic involves selecting skills and targets, fetching frontmatter-marked markdown skill files from a registry, optionally transforming content per target agent requirements, and writing to user or project directories [cli/src/opensandbox_cli/commands/skills.py:1-210](), [cli/src/opensandbox_cli/skill_registry.py:28-39]().

Sources: [cli/src/opensandbox_cli/commands/skills.py:1-210](), [cli/src/opensandbox_cli/skill_registry.py:28-39](), [cli/tests/test_skills.py:15-184]()

---

## Configuration Management & Output Formats

The CLI supports a multi-source configuration scheme with commands:

- `osb config init`: Creates the default config file at `~/.opensandbox/config.toml` with initial defaults [cli/tests/test_commands.py:116-122]().
- `osb config set`: Updates keys using `section.field` syntax, validates keys, and refuses flat keys [cli/tests/test_commands.py:154-176]().
- `osb config show`: Displays the resolved configuration with redacted API key for safety. Supports output formats like JSON and table [cli/tests/test_commands.py:130-146]().

Consistent output formats across commands include:

- `table` (default): Rendered with Rich tables for CLI usability [cli/src/opensandbox_cli/output.py:1-60]()
- `json`: Raw JSON serialization [cli/tests/test_commands.py:133-140]()
- `yaml`: YAML serialization for human-friendly editing
- `raw`: Raw output primarily for file content or streaming logs [cli/README.md:93-101]()

The output system is unified via the `OutputFormatter` class [cli/src/opensandbox_cli/output.py:1-60]() and is integrated deeply in all command groups for consistent error and success rendering.

Sources: [cli/src/opensandbox_cli/main.py:60-129](), [cli/tests/test_commands.py:116-185](), [cli/src/opensandbox_cli/output.py:1-60]()

---

# Summary

This CLI commands reference documents OpenSandbox's terminal interface layers in detail, bridging natural language command names to code entities spanning command handlers, client context, and SDK objects. The `osb` CLI groups map cleanly onto architectural subsystems, empowering users and AI agents to manage sandbox lifecycles, run commands, manipulate files, control network egress and credentials, collect diagnostics, and leverage AI agent skills with high fidelity.

Sources summary:  
- CLI commands and groups: [cli/src/opensandbox_cli/commands/sandbox.py:15-184](), [cli/src/opensandbox_cli/commands/command.py:15-183](), [cli/src/opensandbox_cli/commands/file.py:15-189]()  
- Client context and root CLI: [cli/src/opensandbox_cli/client.py:33-122](), [cli/src/opensandbox_cli/main.py:113-168]()  
- Tests verifying commands and output formats: [cli/tests/test_cli_help.py:30-157](), [cli/tests/test_commands.py:116-185](), [cli/tests/test_skills.py:15-184]()  
- CLI usage and install: [cli/README.md:1-12]()  
- Diagnostics and devops APIs: [server/opensandbox_server/api/devops.py:62-108](), [server/opensandbox_server/services/k8s/k8s_diagnostics.py:64-101]()

---

# Page: CLI Agent Skills

# CLI Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/opensandbox-release-notes/SKILL.md](.agents/skills/opensandbox-release-notes/SKILL.md)
- [.agents/skills/opensandbox-release-notes/package.json](.agents/skills/opensandbox-release-notes/package.json)
- [cli/README.md](cli/README.md)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/src/opensandbox_cli/client.py](cli/src/opensandbox_cli/client.py)
- [cli/src/opensandbox_cli/commands/command.py](cli/src/opensandbox_cli/commands/command.py)
- [cli/src/opensandbox_cli/commands/config_cmd.py](cli/src/opensandbox_cli/commands/config_cmd.py)
- [cli/src/opensandbox_cli/commands/devops.py](cli/src/opensandbox_cli/commands/devops.py)
- [cli/src/opensandbox_cli/commands/diagnostics.py](cli/src/opensandbox_cli/commands/diagnostics.py)
- [cli/src/opensandbox_cli/commands/file.py](cli/src/opensandbox_cli/commands/file.py)
- [cli/src/opensandbox_cli/commands/sandbox.py](cli/src/opensandbox_cli/commands/sandbox.py)
- [cli/src/opensandbox_cli/commands/skills.py](cli/src/opensandbox_cli/commands/skills.py)
- [cli/src/opensandbox_cli/commands/snapshot.py](cli/src/opensandbox_cli/commands/snapshot.py)
- [cli/src/opensandbox_cli/commands/template.py](cli/src/opensandbox_cli/commands/template.py)
- [cli/src/opensandbox_cli/commands/terminal.py](cli/src/opensandbox_cli/commands/terminal.py)
- [cli/src/opensandbox_cli/config.py](cli/src/opensandbox_cli/config.py)
- [cli/src/opensandbox_cli/main.py](cli/src/opensandbox_cli/main.py)
- [cli/src/opensandbox_cli/output.py](cli/src/opensandbox_cli/output.py)
- [cli/src/opensandbox_cli/skill_registry.py](cli/src/opensandbox_cli/skill_registry.py)
- [cli/src/opensandbox_cli/skills/opensandbox-command-execution.md](cli/src/opensandbox_cli/skills/opensandbox-command-execution.md)
- [cli/src/opensandbox_cli/skills/opensandbox-file-operations.md](cli/src/opensandbox_cli/skills/opensandbox-file-operations.md)
- [cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md](cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md)
- [cli/src/opensandbox_cli/utils.py](cli/src/opensandbox_cli/utils.py)
- [cli/tests/test_cli_help.py](cli/tests/test_cli_help.py)
- [cli/tests/test_commands.py](cli/tests/test_commands.py)
- [cli/tests/test_config.py](cli/tests/test_config.py)
- [cli/tests/test_duration_overflow.py](cli/tests/test_duration_overflow.py)
- [cli/tests/test_output.py](cli/tests/test_output.py)
- [cli/tests/test_output_encoding.py](cli/tests/test_output_encoding.py)
- [cli/tests/test_skills.py](cli/tests/test_skills.py)
- [cli/tests/test_utils.py](cli/tests/test_utils.py)
- [docs/cli/index.md](docs/cli/index.md)
- [docs/releases/1.1.0-rc.1.md](docs/releases/1.1.0-rc.1.md)
- [docs/releases/1.1.0.md](docs/releases/1.1.0.md)
- [docs/releases/1.1.1-rc.1.md](docs/releases/1.1.1-rc.1.md)
- [docs/releases/1.1.1.md](docs/releases/1.1.1.md)
- [docs/releases/1.2.0-rc.1.md](docs/releases/1.2.0-rc.1.md)
- [docs/releases/TEMPLATE.md](docs/releases/TEMPLATE.md)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py)

</details>



## Purpose and Scope

This page details the bundled agent skills system integrated into the OpenSandbox CLI (`osb`). It explains the available skills, the diverse AI assistant targets supported, and the workflow for installing and uninstalling skills via the CLI. This system allows AI agents to interact with OpenSandbox more effectively by injecting curated skill instructions at the project or global scope, thereby enhancing natural language interactions with sandbox command-line operations.

Sources: [cli/README.md:11-13](), [cli/src/opensandbox_cli/main.py:35-35]()

---

## Overview & Available Skills

OpenSandbox bundles a set of skills implemented as Markdown-based instruction files. These inject agent-specific commands and knowledge into AI tools' contexts to replace generic container or shell advice with OpenSandbox native commands like `osb sandbox create` or `osb file replace`. The skills foster better AI assistant behavior on tasks such as sandbox lifecycle management, command execution, file operations, network policy handling, credential vault usage, and diagnostics troubleshooting.

The built-in skills catalog includes:

| Skill Slug | Category | Purpose |
|------------|----------|---------|
| `sandbox-lifecycle` | Lifecycle | Guidance on provisioning, inspecting, health checking, renewing, pausing/resuming, and cleanup |
| `command-execution` | Execution | Running commands in foreground/background, managing persistent command sessions |
| `file-operations` | Files | File manipulation commands including reading, writing, searching, patching |
| `network-egress` | Network | Inspecting and modifying sandbox runtime network egress policies |
| `sandbox-troubleshooting` | Diagnostics | Using logs, events, and diagnostics for sandbox troubleshooting |

These skills allow explicit command guidance embedded in the prompt engineering for AI agents to leverage OpenSandbox APIs and CLI commands accurately.

Sources: [cli/src/opensandbox_cli/commands/skills.py:1-192](), [cli/tests/test_skills.py:32-78]()

---

## Supported Agent Targets

OpenSandbox CLI supports installing skills to various AI agent platforms. These targets differ in how skills are integrated—either by copying Markdown files directly or by appending skill content into existing shared configuration files.

| Target | Label | Integration Strategy | Destination Path |
|--------|-------|----------------------|------------------|
| `claude` | Claude Code | Copy | `.claude/skills/<skill-slug>.md` |
| `cursor` | Cursor | Copy | `.cursor/rules/<skill-slug>.mdc` |
| `codex` | Codex | Copy | `.codex/skills/<skill-slug>/SKILL.md` |
| `copilot` | GitHub Copilot | Append | `.github/copilot-instructions.md` |
| `windsurf` | Windsurf | Append | `.windsurfrules` |
| `cline` | Cline | Append | `.clinerules` |
| `opencode` | OpenCode | Copy | `.agents/skills/<skill-slug>/SKILL.md` |

Copy strategy means individual skill files are placed in their respective directories (`CopyScopeConfig`). Append strategy involves safely injecting delineated blocks of skill content inside a shared instructions file for the target (`AppendScopeConfig`).

Sources: [cli/src/opensandbox_cli/commands/skills.py:43-180]()

---

## Technical Implementation & Data Flow

The CLI's skill installation system revolves around a built-in skill registry and a configurable targets map (`_TARGETS`), enabling flexible and repeatable skill injection workflows.

### Key Components

- **Skill Registry**: The function `list_builtin_skills()` inspects package resources to discover embedded Markdown skill files, parses frontmatter (YAML), and produces skill metadata like slug and description [cli/src/opensandbox_cli/skill_registry.py:1-45](), [cli/tests/test_skills.py:32-33]().
- **Target Configuration**: The `_TARGETS` dictionary maps each AI tool to its method of integration (`copy` or `append`), destination directories or files, and available installation scopes (`project` or `global`) [cli/src/opensandbox_cli/commands/skills.py:65-180]().
- **Installation Workflow**:
  - `skills_install()` handles copy or append logic depending on target configuration.
  - For copy targets, it writes the skill Markdown file into the correct directory path.
  - For append targets, it inserts the skill content between uniquely identified marker comments (`_marker_begin()` and `_marker_end()`) inside a single instruction file [cli/src/opensandbox_cli/commands/skills.py:214-223]().
- **Uninstallation Workflow**:
  - Copy targets have files removed.
  - Append targets remove the marked blocks for the skill without altering other content.

### Data Flow Diagram: Skill Installation Data Flow

Title: "Skill Installation Data Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SkillMarkdownFile["opensandbox-sandbox-lifecycle.md"]
        YAMLFrontmatter["YAML Frontmatter (name, description)"]
        InstructionalContent["Instructional Content (Markdown body with CLI commands)"]
        SkillMarkdownFile --> YAMLFrontmatter
        SkillMarkdownFile --> InstructionalContent
    end

    subgraph "Code_Entity_Space"
        BUILTIN_SKILLS["list_builtin_skills()"]
        skills_install["skills_install()"]
        _TARGETS["_TARGETS dictionary"]
        SkillSpec["SkillSpec (slug, title, content)"]
        TargetConfig["TargetConfig (strategy, destination paths)"]

        BUILTIN_SKILLS --> SkillSpec
        skills_install --> BUILTIN_SKILLS
        skills_install --> TargetConfig
        _TARGETS --> TargetConfig
        SkillSpec --> InstructionalContent
        InstructionalContent --> skills_install
    end

    subgraph "Agent_Workspace"
        CursorTarget[".cursor/rules/sandbox-lifecycle.mdc"]
        ClineTarget[".clinerules"]
        ClaudeTarget[".claude/skills/sandbox-lifecycle.md"]
    end

    YAMLFrontmatter --> SkillSpec
    TargetConfig --> CursorTarget
    TargetConfig --> ClineTarget
    TargetConfig --> ClaudeTarget
```

Sources: [cli/src/opensandbox_cli/skill_registry.py:1-45](), [cli/src/opensandbox_cli/commands/skills.py:65-223](), [cli/tests/test_skills.py:32-33]()

---

## Skill Content Structure

Each skill Markdown source file follows a consistent structure designed to be digestible by LLMs and AI agents:

- **YAML Frontmatter**: Defines essential metadata such as `name` and `description` which trigger the AI behavior when loaded.
- **Configuration Checks**: The skill instructs the agent to verify the OpenSandbox CLI environment using commands like `osb config show -o json`.
- **Golden Path Lifecycle**: The skill details a stepwise process for sandbox lifecycle management (`create`, `get`, `health`) reflecting a verified flow rather than isolated commands.
- **Options and Schemas**: Complex CLI flags including use of JSON files for network policies and volume mounts are described to enable agents to form valid chunked sandbox creation requests.

Sources: [cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md:1-117]()

---

## Workflow: Install and Uninstall

The `skills_group` CLI command group provides user-facing subcommands to manage skills installation, listing, showing, and uninstallation.

### Listing & Showing Skills

- `osb skills list`: Enumerates all installed and available skills with structured output options (table, JSON).
- `osb skills show <skill-slug>`: Renders detailed skill content and frontmatter metadata.

### Installation Command

```bash
osb skills install sandbox-lifecycle --target cursor --scope project
osb skills install --all-builtins --target claude --scope global
```

- `--target`: Specifies the AI tool to install the skill for.
- `--scope`: Defines the location of installation, either `project` (inside current directory) or `global` (user home).
- `--all-builtins`: Installs all bundled skills for the given target and scope.
- The CLI handles creating necessary directories and writing skill content according to the target's strategy.

### Uninstallation Command

```bash
osb skills uninstall sandbox-lifecycle --target cursor --scope project
osb skills uninstall --all --target cursor --scope global
```

- Uninstall cleans up skill files or marked blocks depending on the target integration method.
- For append targets, only the marked region for the installed skill is removed.

### Skill Lifecycle State Machine

Title: "Skill Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> NotInstalled: cli_startup

    NotInstalled --> Installed: skills_install() executed
    note right: File created in target path\n(copy folder or appended block)

    Installed --> Updated: skills_install() with --force
    note right: Content overwritten with\nlatest builtin skill source

    Installed --> NotInstalled: skills_uninstall() executed
    note left: File removed or\nmarker blocks deleted

    state Installed {
        direction LR
        ProjectScope --> GlobalScope
    }
```

Sources: [cli/src/opensandbox_cli/commands/skills.py:1-223](), [cli/tests/test_skills.py:62-184]()

---

## Summary

The OpenSandbox CLI's agent skills system enables integration of AI coding assistants with OpenSandbox sandbox management semantics through curated skills content. It supports multiple AI targets with flexible installation strategies (`copy` or `append`), scoped at project or global levels. The CLI encapsulates skill discovery, rendering, and lifecycle management inside easy-to-use commands, facilitating enhanced AI-driven development workflows.

Sources: [cli/README.md:11-13](), [cli/src/opensandbox_cli/main.py:35-35](), [cli/src/opensandbox_cli/commands/skills.py:1-180]()

---

# Page: Testing & CI/CD

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/detect-changes.yml](.github/workflows/detect-changes.yml)
- [.github/workflows/pr-label-check.yml](.github/workflows/pr-label-check.yml)
- [.github/workflows/real-e2e.yml](.github/workflows/real-e2e.yml)
- [.github/workflows/release-preflight.yml](.github/workflows/release-preflight.yml)
- [.github/workflows/runner-system-prune.yml](.github/workflows/runner-system-prune.yml)
- [.github/workflows/server-test.yml](.github/workflows/server-test.yml)
- [components/execd/configs/isolation.custom.toml](components/execd/configs/isolation.custom.toml)
- [components/execd/native/launcher.c](components/execd/native/launcher.c)
- [components/execd/pkg/ebpf/audit.go](components/execd/pkg/ebpf/audit.go)
- [components/execd/pkg/runtime/exit_error.go](components/execd/pkg/runtime/exit_error.go)
- [components/execd/pkg/runtime/hardening_linux.go](components/execd/pkg/runtime/hardening_linux.go)
- [components/execd/pkg/runtime/hardening_linux_test.go](components/execd/pkg/runtime/hardening_linux_test.go)
- [components/execd/pkg/runtime/initmode_linux_test.go](components/execd/pkg/runtime/initmode_linux_test.go)
- [components/execd/pkg/runtime/initmode_other.go](components/execd/pkg/runtime/initmode_other.go)
- [components/execd/pkg/runtime/isolated_session_initmode_linux_test.go](components/execd/pkg/runtime/isolated_session_initmode_linux_test.go)
- [examples/host-volume-mount/README.md](examples/host-volume-mount/README.md)
- [examples/host-volume-mount/main.py](examples/host-volume-mount/main.py)
- [oseps/0018-execd-as-sandbox-init.md](oseps/0018-execd-as-sandbox-init.md)
- [scripts/csharp-e2e.sh](scripts/csharp-e2e.sh)
- [scripts/execd-ebpf-smoke.sh](scripts/execd-ebpf-smoke.sh)
- [scripts/java-e2e.sh](scripts/java-e2e.sh)
- [scripts/javascript-e2e.sh](scripts/javascript-e2e.sh)
- [scripts/python-e2e.sh](scripts/python-e2e.sh)
- [scripts/python-execd-hardening-e2e.sh](scripts/python-execd-hardening-e2e.sh)
- [scripts/python-k8s-execd-init-e2e.sh](scripts/python-k8s-execd-init-e2e.sh)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt)
- [server/tests/smoke.sh](server/tests/smoke.sh)
- [tests/go/code_interpreter_e2e_test.go](tests/go/code_interpreter_e2e_test.go)
- [tests/go/scenario_agent_e2e_test.go](tests/go/scenario_agent_e2e_test.go)
- [tests/java/build.gradle.kts](tests/java/build.gradle.kts)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java)
- [tests/python/tests/test_execd_hardening_e2e.py](tests/python/tests/test_execd_hardening_e2e.py)
- [tests/python/tests/test_execd_init_e2e.py](tests/python/tests/test_execd_init_e2e.py)
- [tests/python/tests/test_execd_k8s_restart_recycle_e2e.py](tests/python/tests/test_execd_k8s_restart_recycle_e2e.py)

</details>



## Purpose & Scope

This page provides an overview of the testing strategy, validation suites, and CI/CD pipelines used across the OpenSandbox codebase `[.github/workflows/real-e2e.yml:1-37]`, `[.github/workflows/server-test.yml:1-18]`. OpenSandbox employs a multi-layered testing architecture covering unit tests, component smoke tests, Kubernetes controller tests, PostgreSQL integration tests, and end-to-end (E2E) suites across all supported SDK languages `[.github/workflows/kubernetes-test.yml:27-74]`, `[.github/workflows/server-test.yml:1-174]`, `[.github/workflows/real-e2e.yml:1-37]`.

As a parent page, this document outlines the high-level testing structure, conditional change detection logic, and release automation pipelines. For deep technical details, please refer to the following child pages:

- [End-to-End Testing](#7.1) — How E2E tests work across Python, Java/Kotlin, JS/TS, C#, and Go, including infrastructure setup (Kind clusters, `execd` images, PVC seeding), lifecycle validation, code interpreter, egress enforcement, and pool tests.
- [Component Tests (egress, execd, ingress)](#7.2) — Unit and smoke tests for Go components, including egress DNS/nft smoke tests, benchmarks, `execd` smoke API tests, SIGTERM forwarding, and ingress proxy tests.
- [Publishing & Release Automation](#7.3) — How artifacts are published (server image, Helm charts, SDKs, CLI, component images), release scripts, version bumping, publish workflows, docs deploy, and umbrella release governance (OSEP-0016).

Sources: `[.github/workflows/real-e2e.yml:1-37]()`, `[.github/workflows/server-test.yml:1-18]()`, `[.github/workflows/detect-changes.yml:1-134]()`

---

## Testing Strategy Overview

The OpenSandbox verification pipeline is structured to catch regressions early across different layers, from individual unit modules to distributed container environments and Kubernetes clusters.

### Component & Unit Testing

Individual modules and services run specialized test suites across different runtimes:

- **Server & CLI**: Validated using `pytest` within the `server/` and `cli/` directories, with strict static checks and coverage requirements enforced in the server CI workflow `[.github/workflows/server-test.yml:21-63]()`. PostgreSQL repository and migration integration tests are also included in these pipelines `[.github/workflows/server-test.yml:129-169]()`.
- **execd & Components**: The Go `execd` daemon is tested for its core execution logic, signal forwarding, eBPF audit instrumentation (`scripts/execd-ebpf-smoke.sh`), and container isolation features `[scripts/execd-ebpf-smoke.sh:1-42]()`. Egress and ingress components have dedicated unit and smoke tests covering DNS proxying, traffic filtering (`nftables`), and secure reverse proxy behavior `[.github/workflows/detect-changes.yml:92-120]()`.
- **Kubernetes Controller**: The controller manager and BatchSandbox reconcilers are verified through Go unit tests and integration tests, executed via `make test` from the `kubernetes` directory `[.github/workflows/detect-changes.yml:56-61]()`.

Sources: `[.github/workflows/server-test.yml:21-169]()`, `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[.github/workflows/detect-changes.yml:56-120]()`

### Integration & End-to-End (E2E) Testing

E2E tests exercise complete sandbox lifecycles and cross-SDK interoperability involving complex infrastructure setups. These include:

- **Infrastructure Setup**: Utilizing Kind clusters for Kubernetes-based tests, local Docker bridge networks, building local `opensandbox/execd` and `opensandbox/egress` images, and seeding persistent volumes for PVC tests `[.github/workflows/real-e2e.yml:30-108]()`, `[scripts/python-e2e.sh:20-69]()`.
- **SDK Multi-language Support**: Each supported SDK language (Python, Java/Kotlin, JavaScript/TypeScript, C#, Go) has E2E test scripts that prepare environments, spawn local servers, run tests, and manage logs `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`.

Sources: `[.github/workflows/real-e2e.yml:30-108]()`, `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`

### Smoke Tests

Smoke tests provide a quick health check for essential components, such as the server running in minimal Docker network configurations (`host` and `bridge`), verifying basic API responsiveness and sandbox lifecycle `[server/tests/smoke.sh:1-136]()`, `[.github/workflows/server-test.yml:64-128]()`.

Sources: `[server/tests/smoke.sh:1-136]()`, `[.github/workflows/server-test.yml:64-128]()`

---

## CI/CD Pipeline Architecture

The CI/CD workflows connect developer contributions to automated verification gates, area-based change matchers, and artifact publication channels. These pipelines enforce quality gates on pull requests and automate release publishing.

### PR Validation and Change Detection Architecture

Title: "PR Validation and Change Detection Flow"
```mermaid
graph TD
    PR["PullRequestEvent"] --> DETECT["Workflow: detect-changes.yml"]
    DETECT -->|AreaMatch: server| SERV_TEST["Workflow: server-test.yml"]
    DETECT -->|AreaMatch: real-e2e| REAL_E2E["Workflow: real-e2e.yml"]
    DETECT -->|AreaMatch: kubernetes| K8S_TEST["Workflow: kubernetes-test.yml"]

    SERV_TEST -->|Runs| PYTEST["pytest server/tests/"]
    REAL_E2E -->|Runs| PY_E2E["scripts/python-e2e.sh"]
    K8S_TEST -->|Calls| K8S_MAKE["kubernetes Makefile tests"]
```
Sources: `[.github/workflows/server-test.yml:1-174]()`, `[.github/workflows/real-e2e.yml:1-37]()`, `[.github/workflows/detect-changes.yml:1-55]()`

---

## Detailed Testing Sub-pages

### [End-to-End Testing](#7.1)

This child page covers real E2E environment orchestration across Python, Java/Kotlin, JS/TS, C#, and Go SDKs. Infrastructure setup includes creating Kind Kubernetes clusters, building local `opensandbox/execd` and `opensandbox/egress` Docker images, and seeding Persistent Volume Claims (PVCs). It validates sandbox lifecycle management, code interpreter functionality, egress enforcement, and client-side pool tests.

For comprehensive test cases, command usage, and technical detail, see [End-to-End Testing](#7.1).

Sources: `[scripts/java-e2e.sh:1-92]()`, `[scripts/python-e2e.sh:1-96]()`, `[tests/python/tests/test_execd_init_e2e.py:1-50]()`

---

### [Component Tests (egress, execd, ingress)](#7.2)

This page details unit and smoke tests for core Go components: egress DNS and `nftables` smoke tests, performance benchmarks, `execd` smoke API tests, SIGTERM forwarding validation, ingress proxy functionality, eBPF audit verification scripts (`scripts/execd-ebpf-smoke.sh`), and the corresponding GitHub Actions testing workflows.

See [Component Tests (egress, execd, ingress)](#7.2) for test commands, API coverage, and workflow integration.

Sources: `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[.github/workflows/detect-changes.yml:92-120]()`

---

### [Publishing & Release Automation](#7.3)

Publishing and release automation workflows manage container images (`opensandbox/server`, `opensandbox/controller`, `opensandbox/execd`, `opensandbox/egress`, `opensandbox/ingress`), Helm charts, multi-language SDK binaries and packages, CLI tools, release version management, and documentation deployment.

This page also covers OSEP-0016 umbrella release governance, scripted version bumps, and publishing workflows.

For full release process and automation details, see [Publishing & Release Automation](#7.3).

Sources: `[.github/workflows/real-e2e.yml:1-187]()`

---

## Appendix: Mapping Natural Language to Code Entities in Test Pipelines

Title: "Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TD
    NL1["Python E2E Test Suite"] -->|"Executes"| SCRIPT1["scripts/python-e2e.sh"]
    NL2["Java E2E Test Suite"] -->|"Executes"| SCRIPT2["scripts/java-e2e.sh"]
    NL3["Execd eBPF Smoke Test"] -->|"Executes"| SCRIPT3["scripts/execd-ebpf-smoke.sh"]

    SCRIPT1 -->|"Spawns Server"| SRV["server/opensandbox_server/main.py"]
    SCRIPT1 -->|"Builds Execd"| EXECD["components/execd/Dockerfile"]
    SCRIPT2 -->|"Builds SDK"| SDKJAVA["sdks/sandbox/kotlin/gradlew"]
    SCRIPT3 -->|"Loads BPF Program"| BPFSRC["components/execd/pkg/ebpf/audit.go"]
```
Sources: `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`, `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[components/execd/pkg/ebpf/audit.go:1-46]()`

Title: "CI Workflow Dispatch to Job Entity Mapping"
```mermaid
graph TD
    WF["real-e2e.yml"] --> JOB1["python-e2e"]
    WF --> JOB2["python-execd-init-e2e"]
    JOB1 --> STEP1["scripts/python-e2e.sh"]
    JOB2 --> STEP2["scripts/python-execd-init-e2e.sh"]
    SERVERWF["server-test.yml"] --> JOB3["docker-smoke"]
    JOB3 --> STEP3["server/tests/smoke.sh"]
```
Sources: `[.github/workflows/real-e2e.yml:1-187]()`, `[.github/workflows/server-test.yml:1-128]()`, `[server/tests/smoke.sh:1-50]()`

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/real-e2e.yml](.github/workflows/real-e2e.yml)
- [.github/workflows/server-test.yml](.github/workflows/server-test.yml)
- [components/egress/fastsandbox_policy_persist_test.go](components/egress/fastsandbox_policy_persist_test.go)
- [components/egress/fastsandbox_policy_relay_test.go](components/egress/fastsandbox_policy_relay_test.go)
- [components/egress/fastsandbox_policy_snapshot_test.go](components/egress/fastsandbox_policy_snapshot_test.go)
- [components/egress/pkg/fastsandboxnft/fastsandboxnft.go](components/egress/pkg/fastsandboxnft/fastsandboxnft.go)
- [components/egress/pkg/fastsandboxnft/fastsandboxnft_test.go](components/egress/pkg/fastsandboxnft/fastsandboxnft_test.go)
- [examples/host-volume-mount/README.md](examples/host-volume-mount/README.md)
- [examples/host-volume-mount/main.py](examples/host-volume-mount/main.py)
- [scripts/common/kubernetes-e2e.sh](scripts/common/kubernetes-e2e.sh)
- [scripts/csharp-e2e.sh](scripts/csharp-e2e.sh)
- [scripts/java-e2e.sh](scripts/java-e2e.sh)
- [scripts/javascript-e2e.sh](scripts/javascript-e2e.sh)
- [scripts/python-e2e.sh](scripts/python-e2e.sh)
- [scripts/python-k8s-e2e-ingress.sh](scripts/python-k8s-e2e-ingress.sh)
- [scripts/python-k8s-e2e.sh](scripts/python-k8s-e2e.sh)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt)
- [server/opensandbox_server/examples/e2e.batchsandbox-template.yaml](server/opensandbox_server/examples/e2e.batchsandbox-template.yaml)
- [server/opensandbox_server/services/fast_sandbox/network_policy.py](server/opensandbox_server/services/fast_sandbox/network_policy.py)
- [server/tests/smoke.sh](server/tests/smoke.sh)
- [server/tests/test_fsb_network_policy.py](server/tests/test_fsb_network_policy.py)
- [tests/csharp/OpenSandbox.E2ETests/SandboxE2ETests.cs](tests/csharp/OpenSandbox.E2ETests/SandboxE2ETests.cs)
- [tests/go/code_interpreter_e2e_test.go](tests/go/code_interpreter_e2e_test.go)
- [tests/go/filesystem_e2e_test.go](tests/go/filesystem_e2e_test.go)
- [tests/go/scenario_agent_e2e_test.go](tests/go/scenario_agent_e2e_test.go)
- [tests/java/build.gradle.kts](tests/java/build.gradle.kts)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CodeInterpreterE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/CodeInterpreterE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxSecureAccessE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxSecureAccessE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java)
- [tests/javascript/tests/base_e2e.ts](tests/javascript/tests/base_e2e.ts)
- [tests/javascript/tests/test_code_interpreter_e2e.test.ts](tests/javascript/tests/test_code_interpreter_e2e.test.ts)
- [tests/javascript/tests/test_sandbox_e2e.test.ts](tests/javascript/tests/test_sandbox_e2e.test.ts)
- [tests/python/Makefile](tests/python/Makefile)
- [tests/python/README.md](tests/python/README.md)
- [tests/python/tests/base_e2e_test.py](tests/python/tests/base_e2e_test.py)
- [tests/python/tests/support/server-pool.yaml](tests/python/tests/support/server-pool.yaml)
- [tests/python/tests/test_code_interpreter_e2e.py](tests/python/tests/test_code_interpreter_e2e.py)
- [tests/python/tests/test_code_interpreter_e2e_sync.py](tests/python/tests/test_code_interpreter_e2e_sync.py)
- [tests/python/tests/test_fsb_e2e.py](tests/python/tests/test_fsb_e2e.py)
- [tests/python/tests/test_sandbox_e2e.py](tests/python/tests/test_sandbox_e2e.py)
- [tests/python/tests/test_sandbox_e2e_sync.py](tests/python/tests/test_sandbox_e2e_sync.py)
- [tests/python/tests/test_sandbox_manager_e2e.py](tests/python/tests/test_sandbox_manager_e2e.py)
- [tests/python/tests/test_sandbox_manager_e2e_sync.py](tests/python/tests/test_sandbox_manager_e2e_sync.py)

</details>



## Purpose and Scope

End-to-End (E2E) testing in OpenSandbox validates the entire system stack, from high-level Client SDKs down to the `execd` daemon, egress sidecar, Kubernetes controllers, and cluster control planes running inside isolated environments (`tests/`, `kubernetes/test/e2e/`) [.github/workflows/real-e2e.yml:1-37](), [kubernetes/test/e2e/e2e_test.go:37-105](). These tests ensure that the lifecycle control plane, networking policies, runtimes, and execution contracts remain consistent across Docker and Kubernetes/Kind runtimes and multiple programming languages (Python, Java/Kotlin, JavaScript/TypeScript, C#, and Go) [.github/workflows/real-e2e.yml:30-105](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:35-46](), [tests/javascript/tests/test_sandbox_e2e.test.ts:1-41]().

Sources: [.github/workflows/real-e2e.yml:1-105](), [kubernetes/test/e2e/e2e_test.go:37-105]()

---

## Infrastructure Setup & Provisioning

The E2E tests execute in both local development environments and GitHub Actions CI pipelines, targeting Docker bridge networks, Kubernetes `kind` clusters, and specialized integration environments [scripts/common/kubernetes-e2e.sh:27-140](), [kubernetes/Makefile:87-134]().

### Kubernetes Kind Cluster and Controller Deployment

For Kubernetes runtime testing, a dedicated `kind` cluster (e.g., `sandbox-k8s-test-e2e`) is provisioned using `scripts/common/kubernetes-e2e.sh` and `kubernetes/Makefile` [scripts/common/kubernetes-e2e.sh:34-45](), [kubernetes/Makefile:87-108](). The setup sequence performs the following operations:
1. Provisions the `kind` cluster and exports the `KUBECONFIG` file [scripts/common/kubernetes-e2e.sh:27-38]() via `k8s_e2e_export_kubeconfig()` and `k8s_e2e_setup_kind_and_controller()`.
2. Builds and loads the controller manager image (`CONTROLLER_IMG`) into the Kind cluster [scripts/common/kubernetes-e2e.sh:39-40]().
3. Installs Custom Resource Definitions (CRDs) via `make install` and deploys the controller manager deployment (`opensandbox-controller-manager`) into the `opensandbox-system` namespace [scripts/common/kubernetes-e2e.sh:41-43](), [kubernetes/test/e2e/e2e_test.go:35-71]().

### Runtime Image Loading and Optimization

To handle multi-architecture container images without pulling failures inside single-platform Kind nodes, the test harness utilizes specialized loading functions in `kubernetes/test/utils/utils.go` [kubernetes/test/utils/utils.go:49-160](). `LoadPulledImageToKindClusterWithName()` saves images via Docker and streams them directly into the node's containerd container runtime via `ctr` with the overlayfs snapshotter [kubernetes/test/utils/utils.go:104-160]().

### Persistent Volume Claim (PVC) Seeding

Filesystem and volume mount tests require persistent storage backed by host paths on non-tmpfs mounts (since Kind mounts `/tmp` as a `noexec` tmpfs). The test suite provisions a manual `PersistentVolume` (PV) pointing to `/var/opensandbox-e2e` and binds a `PersistentVolumeClaim` (PVC) in `scripts/common/kubernetes-e2e.sh` [scripts/common/kubernetes-e2e.sh:71-109](). A transient initialization pod (`opensandbox-e2e-pvc-seed`) seeds marker data (`/data/marker.txt` and `/data/datasets/train/marker.txt`) before executing sandbox tests [scripts/common/kubernetes-e2e.sh:110-140]().

Sources: [scripts/common/kubernetes-e2e.sh:27-140](), [kubernetes/test/utils/utils.go:49-160](), [kubernetes/Makefile:87-134]()

---

## Sandbox Lifecycle Validation

Across Python (`test_sandbox_e2e.py`, `test_sandbox_e2e_sync.py`), Java (`SandboxE2ETest.java`), JavaScript/TypeScript (`test_sandbox_e2e.test.ts`), and C# (`SandboxE2ETests.cs`), sandbox lifecycles are validated through uniform behavioral contracts [tests/python/tests/test_sandbox_e2e.py:108-198](), [tests/python/tests/test_sandbox_e2e_sync.py:105-196](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:43-175](), [tests/javascript/tests/test_sandbox_e2e.test.ts:44-122]().

### Key Lifecycle Phases Tested
- **Creation & Readiness**: Sandboxes are initialized via `Sandbox.create()` or `SandboxSync.create()` specifying image specs, resource allocations (`get_e2e_sandbox_resource()`), and environment variables [tests/python/tests/test_sandbox_e2e.py:146-164](), [tests/python/tests/test_sandbox_e2e_sync.py:146-165]().
- **Health Polling**: `sandbox.is_healthy()` continuously validates the liveness of the `execd` daemon via the server API [tests/python/tests/test_sandbox_e2e.py:183-186](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:138-141]().
- **Metrics & Endpoints**: Resource consumption metrics (`get_metrics()`) and endpoint resolution (`get_endpoint()`) verify CPU usage limits, memory totals, and correct network routing ports [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:158-170](), [tests/javascript/tests/test_sandbox_e2e.test.ts:90-103]().
- **Renewal & Re-attachment**: Expiration lifetimes are dynamically extended via `renew()` calls, and `Sandbox.connect()` validates reconnection to existing sandbox identifiers without re-provisioning [tests/javascript/tests/test_sandbox_e2e.test.ts:104-122](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:140-155]().

Diagram: Lifecycle validation sequence across SDKs and server components.

```mermaid
sequenceDiagram
    participant TestClient as "TestClient (SandboxE2ETest.java / test_sandbox_e2e.py)"
    participant SandboxAPI as "Sandbox SDK (Sandbox.create / connect)"
    participant Server as "opensandbox_server FastAPI"
    participant Execd as "execd Daemon"

    TestClient->>SandboxAPI: "Sandbox.create(image, resource, env)"
    SandboxAPI->>Server: "POST /sandboxes"
    Server-->>SandboxAPI: "Sandbox ID & Metadata"
    loop Health Check Polling
        SandboxAPI->>Server: "GET /sandboxes/{id}/health"
        Server->>Execd: "GET /health"
        Execd-->>Server: "200 OK"
        Server-->>SandboxAPI: "Healthy: true"
    end
    SandboxAPI-->>TestClient: "Sandbox Instance Ready"

    TestClient->>SandboxAPI: "sandbox.getMetrics()"
    SandboxAPI->>Server: "GET /sandboxes/{id}/metrics"
    Server->>Execd: "GET /metrics"
    Execd-->>Server: "Metrics Payload"
    Server-->>TestClient: "SandboxMetrics"

    TestClient->>SandboxAPI: "sandbox.connect(id)"
    SandboxAPI->>Server: "GET /sandboxes/{id}"
    Server-->>SandboxAPI: "SandboxInfo"
    SandboxAPI-->>TestClient: "Re-attached Sandbox Object"
```

Sources: [tests/python/tests/test_sandbox_e2e.py:108-198](), [tests/python/tests/test_sandbox_e2e_sync.py:105-196](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:43-175](), [tests/javascript/tests/test_sandbox_e2e.test.ts:44-122]()

---

## Terminal Event Contract & Command Streaming

Command execution validation relies heavily on the **Terminal Event Contract** implemented across language SDKs and tested in suites like `SandboxE2ETest.java` and `test_code_interpreter_e2e.py` [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:102-132](), [tests/python/tests/test_code_interpreter_e2e.py:88-114]().

### Contract Rules
1. **Single Initialization Event**: Exactly one `ExecutionInit` event (`initEvents.size() == 1`) must occur, bearing a non-blank execution ID matching the command request [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:107-111]().
2. **Terminal Conclusiveness**: Every execution stream must conclude with at least one terminal signal (`ExecutionComplete` or `ExecutionError`) [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:113-120]().
3. **Timestamp Validation**: Timestamps on initialization and completion objects must be checked against current system time within tolerance windows via helper utilities like `assertRecentTimestampMs()` [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:111](), [tests/python/tests/test_code_interpreter_e2e.py:66-70]().

Diagram: Terminal event contract validation data flow.

```mermaid
graph TD
    subgraph ExecdRuntime["execd Command Execution Stream"]
        CMD["RunCommand Request"] --> INIT["Emit ExecutionInit"]
        INIT --> STDOUT["Stream OutputMessage (Stdout/Stderr)"]
        STDOUT --> COMPLETE["Emit ExecutionComplete"]
        STDOUT --> ERROR["Emit ExecutionError"]
    end

    subgraph ClientValidation["SDK Event Handler Validation"]
        INIT --> VAL_INIT["assertTerminalEventContract: exactly one init"]
        COMPLETE --> VAL_TERM["assertTerminalEventContract: at least one terminal event"]
        ERROR --> VAL_TERM
        VAL_INIT --> ASSERT_TS["assertRecentTimestampMs"]
        VAL_TERM --> ASSERT_TS
    end
```

Sources: [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:102-132](), [tests/python/tests/test_code_interpreter_e2e.py:88-114]()

---

## Code Interpreter & Context Isolation Tests

Code Interpreter E2E tests (`CodeInterpreterE2ETest.java`, `test_code_interpreter_e2e.py`) test multi-language execution (Python, Java, Go, TypeScript) and session variable persistence [tests/python/tests/test_code_interpreter_e2e.py:17-28](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CodeInterpreterE2ETest.java:38-46]().

### Isolation Verification
Tests dynamically isolate sandboxes per test method (e.g., in `CodeInterpreterE2ETest.java`, `shouldIsolatePerTest()` triggers container recreation for state-sensitive tests like `testMultiLanguageAndContextIsolation`) [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CodeInterpreterE2ETest.java:93-121](). This verifies that variables declared in one execution context or notebook session do not leak into another isolated context.

Diagram: Code interpreter context isolation architecture.

```mermaid
graph TD
    subgraph TestRunner["CodeInterpreterE2ETest.java"]
        METHOD["testMultiLanguageAndContextIsolation()"]
    end

    subgraph CodeInterpreterService["CodeInterpreter Service (opensandbox/code-interpreter)"]
        CI_CLIENT["CodeInterpreter SDK Client"]
        JUPYTER["Jupyter Kernel Multiplexer"]
    end

    subgraph Contexts["Execution Contexts"]
        CTX_A["Context A (Python)"]
        CTX_B["Context B (Python)"]
    end

    METHOD --> CI_CLIENT
    CI_CLIENT --> JUPYTER
    JUPYTER --> CTX_A
    JUPYTER --> CTX_B
    CTX_A -. "Variable State: x=42" .- CTX_A
    CTX_B -. "Variable State: Undefined (Isolated)" .- CTX_B
```

Sources: [tests/python/tests/test_code_interpreter_e2e.py:17-28](), [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CodeInterpreterE2ETest.java:38-121]()

---

## Egress Policy Enforcement Testing

Egress enforcement is verified in suites like `test_sandbox_e2e.test.ts` where network policies are supplied at creation time [tests/javascript/tests/test_sandbox_e2e.test.ts:174-208]().

### Enforcement Mechanics
- **Default Deny**: Sandboxes created with `defaultAction: "deny"` and specific allowed targets (e.g., `pypi.org`) successfully resolve allowed domains while blocking general outbound traffic (e.g., `www.github.com`) [tests/javascript/tests/test_sandbox_e2e.test.ts:174-196]().
- **Dynamic Rule Patching**: `patchEgressRules()` modifies active egress rules without restarting the sandbox, immediately reflecting policy changes inside container network namespaces (`dns+nft` mode) [tests/javascript/tests/test_sandbox_e2e.test.ts:197-208]().

Sources: [tests/javascript/tests/test_sandbox_e2e.test.ts:174-218]()

---

## Fast-Sandbox (FSB) & Kubernetes Controller E2E Testing

### Fast-Sandbox Contract Testing
The fast-sandbox integration environment (`test_fsb_e2e.py`) validates deep stack behaviors including template CRUD, network policies, execd command/file interfaces, egress patching, pause/resume state fidelity, and snapshot restore [tests/python/tests/test_fsb_e2e.py:16-40]. It relies on golden-image templates built by shell scripts under `scripts/fast-sandbox-env/` [tests/python/tests/test_fsb_e2e.py:18-37].

### Kubernetes Controller Ginkgo E2E Suite
Kubernetes-specific custom resource controllers (`BatchSandbox`, `Pool`, `SandboxSnapshot`) are tested using Ginkgo/Gomega specs in `kubernetes/test/e2e/e2e_test.go` [kubernetes/test/e2e/e2e_test.go:37-183](). The suite manages the complete test lifecycle:
- **BeforeAll**: Creates the `opensandbox-system` namespace, applies PodSecurity enforcement labels, installs CRDs via `make install`, and deploys the controller manager [kubernetes/test/e2e/e2e_test.go:43-71]().
- **AfterEach**: Automatically captures diagnostic artifacts on test failure, pulling controller pod logs, Kubernetes events, metric server responses, and pod descriptions for triage [kubernetes/test/e2e/e2e_test.go:109-148]().
- **AfterAll**: Cleans up all custom resources (`batchsandboxes`, `sandboxsnapshots`, `pools`), undeploys controllers, uninstalls CRDs, and deletes the test namespace [kubernetes/test/e2e/e2e_test.go:75-105]().

Sources: [tests/python/tests/test_fsb_e2e.py:16-40](), [kubernetes/test/e2e/e2e_test.go:37-183]()

---

## Natural Language to Code Entity Mapping

Diagram: Mapping natural language test suites to codebase symbols and functions.

```mermaid
graph TD
    subgraph NL_Infra["Natural Language: Infrastructure & Provisioning"]
        Code_KindSetup["scripts/common/kubernetes-e2e.sh:k8s_e2e_setup_kind_and_controller"]
        Code_PVCSeed["scripts/common/kubernetes-e2e.sh:k8s_e2e_apply_pvc_and_seed"]
        Code_ImageLoad["kubernetes/test/utils/utils.go:LoadPulledImageToKindClusterWithName"]
    end

    subgraph NL_Lifecycle["Natural Language: Sandbox Lifecycle E2E"]
        Code_PyAsync["tests/python/tests/test_sandbox_e2e.py:TestSandboxE2E"]
        Code_PySync["tests/python/tests/test_sandbox_e2e_sync.py:TestSandboxE2ESync"]
        Code_Java["tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:SandboxE2ETest"]
        Code_JS["tests/javascript/tests/test_sandbox_e2e.test.ts:test('01 sandbox lifecycle')"]
    end

    subgraph NL_Controllers["Natural Language: Kubernetes Controller E2E"]
        Code_Ginkgo["kubernetes/test/e2e/e2e_test.go:Describe('Manager', ..."]
        Code_FSB["tests/python/tests/test_fsb_e2e.py:FSB_TEMPLATE_ID"]
    end

    Code_KindSetup --> Code_ImageLoad
    Code_PyAsync --> Code_PySync
    Code_Java --> Code_JS
    Code_Ginkgo --> Code_KindSetup
```

Sources:
- [scripts/common/kubernetes-e2e.sh:27-140]()
- [kubernetes/test/utils/utils.go:104-160]()
- [tests/python/tests/test_sandbox_e2e.py:108-198]()
- [tests/python/tests/test_sandbox_e2e_sync.py:105-196]()
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxE2ETest.java:43-175]()
- [tests/javascript/tests/test_sandbox_e2e.test.ts:44-122]()
- [kubernetes/test/e2e/e2e_test.go:37-105]()
- [tests/python/tests/test_fsb_e2e.py:16-40]()

---

# Page: Component Tests (egress, execd, ingress)

# Component Tests (egress, execd, ingress)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/execd-test.yml](.github/workflows/execd-test.yml)
- [components/egress/Dockerfile](components/egress/Dockerfile)
- [components/egress/build.sh](components/egress/build.sh)
- [components/egress/docs/mitmproxy-transparent.md](components/egress/docs/mitmproxy-transparent.md)
- [components/egress/fastsandbox.go](components/egress/fastsandbox.go)
- [components/egress/fastsandbox_vault_exchange_test.go](components/egress/fastsandbox_vault_exchange_test.go)
- [components/egress/pkg/fastsandboxnft/upstream.go](components/egress/pkg/fastsandboxnft/upstream.go)
- [components/egress/pkg/fastsandboxnft/upstream_test.go](components/egress/pkg/fastsandboxnft/upstream_test.go)
- [components/egress/requirements-mitmproxy.txt](components/egress/requirements-mitmproxy.txt)
- [components/egress/scripts/test_dockerfile_build_overrides.py](components/egress/scripts/test_dockerfile_build_overrides.py)
- [components/egress/tests/fast_sandbox_upstream.py](components/egress/tests/fast_sandbox_upstream.py)
- [components/egress/tests/smoke-fast-sandbox.sh](components/egress/tests/smoke-fast-sandbox.sh)
- [components/egress/tests/test_fast_sandbox_upstream.py](components/egress/tests/test_fast_sandbox_upstream.py)
- [components/egress/upstream_proxy_config.go](components/egress/upstream_proxy_config.go)
- [components/egress/upstream_proxy_config_test.go](components/egress/upstream_proxy_config_test.go)
- [components/execd/Dockerfile](components/execd/Dockerfile)
- [components/execd/Makefile](components/execd/Makefile)
- [components/execd/build.sh](components/execd/build.sh)
- [components/execd/pkg/ebpf/prog/audit.bpf.c](components/execd/pkg/ebpf/prog/audit.bpf.c)
- [components/execd/tests/init_container.sh](components/execd/tests/init_container.sh)
- [components/ingress/Dockerfile](components/ingress/Dockerfile)
- [components/ingress/Makefile](components/ingress/Makefile)
- [components/ingress/build.sh](components/ingress/build.sh)
- [docs/architecture/fast-sandbox/networking.md](docs/architecture/fast-sandbox/networking.md)
- [docs/architecture/network/egress.md](docs/architecture/network/egress.md)
- [kubernetes/Dockerfile](kubernetes/Dockerfile)
- [kubernetes/Makefile](kubernetes/Makefile)
- [kubernetes/README.md](kubernetes/README.md)
- [kubernetes/build.sh](kubernetes/build.sh)
- [kubernetes/config/manager/manager.yaml](kubernetes/config/manager/manager.yaml)
- [kubernetes/docs/BUILD-IMAGES.md](kubernetes/docs/BUILD-IMAGES.md)
- [kubernetes/docs/E2E-TROUBLESHOOTING.md](kubernetes/docs/E2E-TROUBLESHOOTING.md)
- [kubernetes/docs/logging.md](kubernetes/docs/logging.md)
- [kubernetes/internal/controller/sandboxsnapshot_controller.go](kubernetes/internal/controller/sandboxsnapshot_controller.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller_test.go](kubernetes/internal/controller/sandboxsnapshot_controller_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go](kubernetes/internal/controller/sandboxsnapshot_lifecycle.go)
- [kubernetes/test/e2e/e2e_suite_test.go](kubernetes/test/e2e/e2e_suite_test.go)
- [kubernetes/test/e2e/e2e_test.go](kubernetes/test/e2e/e2e_test.go)
- [kubernetes/test/e2e/testdata/registry-deployment.yaml](kubernetes/test/e2e/testdata/registry-deployment.yaml)
- [kubernetes/test/utils/cluster_mode.go](kubernetes/test/utils/cluster_mode.go)
- [kubernetes/test/utils/utils.go](kubernetes/test/utils/utils.go)
- [server/Dockerfile](server/Dockerfile)
- [server/build.sh](server/build.sh)

</details>



This page details the component-level testing infrastructure for the OpenSandbox Go data plane. These tests ensure the reliability of the execution daemon (`execd`), the network security sidecar (`egress`), and the reverse proxy gateway (`ingress`) through unit tests, benchmarking suites, smoke scripts, and automated GitHub Actions workflows.

---

## Egress Sidecar Testing

The testing suite for egress control focuses on features including FQDN-based filtering, DNS proxying, `nftables`/`iptables` dynamic rule insertion and cleanup, fast-sandbox profile actions, health gating, resolver stubs, and network policy enforcement [docs/architecture/network/egress.md:16-23]().

### Policy Server, DNS Redirect, and Nftables Logic Tests

The egress sidecar manages DNS interception and routing rules through low-level network utilities primarily using `iptables` and `nftables`:

- **DNS Redirection Rules Construction**: The function `dnsRedirectRules` creates NAT rules for `iptables` and `ip6tables` to redirect UDP and TCP port 53 traffic to the local egress proxy port while respecting packet marks to avoid looping [docs/architecture/network/egress.md:26-27]().
- **Redirect Runner Operations**: The `redirectRunner` type encapsulates command execution, including running nftables scripts and iptables commands. The method `setupRedirect` clears stale nft redirect tables and applies native nftables scripts or falls back to iptables NAT rules [docs/architecture/network/egress.md:48-50]().
- **Fast-Sandbox Smoke Tests**: The script `components/egress/tests/smoke-fast-sandbox.sh` exercises the real kernel `nftables` and network namespaces (`ip netns`) under the fast-sandbox profile (`OPENSANDBOX_EGRESS_PROFILE=fast-sandbox`), validating `SET_BINDING`, lifecycle hooks, and DNS proxying without Docker [components/egress/tests/smoke-fast-sandbox.sh:17-34]().
- **Credential Resolver Stub Tests**: Standalone credential header-resolvers are tested under `components/egress/tests/resolver/test_resolver.py`, validating Unix domain socket (UDS) and TLS transports, strict request parsing, and deterministic header/redaction mappings [.github/workflows/execd-test.yml:160-164]().
- **Health Gate Latching**: The `HealthGate` type manages `/healthz` status, returning `503` when transparent MITM is pending or latched down via `MarkDown` due to missing or unloadable pinned CAs [docs/architecture/network/egress.md:62-63]().

Title: "Egress Redirect and Policy Configuration Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Egress_DNS_Redirect_Configuration"]
    end

    subgraph Code_Entity_Space
        B["dnsRedirectRules()"] -- "Builds NAT Rules" --> C["setupRedirect()"]
        C -- "Executes Script" --> D["redirectRunner.runNft()"]
        C -- "Applies Rules" --> E["redirectRunner.runRedirectRules()"]
    end

    subgraph Kernel_Space
        D -- "nft -f -" --> F["opensandbox_dns_redirect nftables table"]
        E -- "iptables -t nat -A OUTPUT" --> G["iptables NAT Table"]
    end

    A --> B
```
Sources: [docs/architecture/network/egress.md:26-50](), [components/egress/tests/smoke-fast-sandbox.sh:17-34]()

---

## Execd (Execution Daemon) Testing

`execd` tests validate the daemon's ability to handle command executions, signal forwarding, container init mode behavior (per OSEP-0018), eBPF audit hooks, filesystem permissions, and API smoke test coverage [.github/workflows/execd-test.yml:60-88]().

### Build Automation & CI Workflows (`execd-test.yml`)

The `execd` CI pipeline (captured in `.github/workflows/execd-test.yml`) orchestrates several critical verification steps:

- **Static Analysis**:
  - Checks for code formatting with `gofmt` [.github/workflows/execd-test.yml:36-43]().
  - Runs linters through `make golint` [.github/workflows/execd-test.yml:45-48]().
- **Multi-Platform Compilation**:
  - Cross-compiles the `execd` binary for supported platforms [.github/workflows/execd-test.yml:50-54]().
- **Testing & Coverage**:
  - Executes Go unit tests under `./pkg/...` with atomic coverage [.github/workflows/execd-test.yml:55-59]().
  - Validates filesystem identity permissions and OOM watcher smoke tests under root privileges [.github/workflows/execd-test.yml:60-76]().
- **eBPF Variant Testing**:
  - Compiles the CO-RE audit bytecode using `bpf2go` and runs `execd-ebpf` tests with `clang` [.github/workflows/execd-test.yml:78-87]().
- **Smoke & Runtime Scripts**:
  - Executes `tests/smoke.sh`, `tests/smoke_api.py`, `tests/runtime_init.sh`, `tests/sigterm_forward.sh`, and container init regression scripts [.github/workflows/execd-test.yml:152-195]().

Title: "Execd CI and Smoke Testing Architecture"
```mermaid
graph LR
    subgraph Workflow_Definitions
        A[".github/workflows/execd-test.yml"] -- "Trigger" --> B["Job: test"]
        A -- "Trigger" --> C["Job: smoke"]
    end

    subgraph Test_Execution
        B -- "gofmt & golint" --> D["Code_Quality Checks"]
        B -- "go test -coverpkg=./... -coverprofile" --> E["Unit Tests with Coverage"]
        C -- "smoke.sh & smoke_api.py" --> F["API Smoke Tests"]
        C -- "runtime_init.sh" --> G["Init Mode Regression Tests"]
    end
```
Sources: [.github/workflows/execd-test.yml:16-195](), [components/execd/Dockerfile:125-133]()

---

## Ingress Gateway Testing

The ingress gateway acts as a reverse proxy routing incoming HTTP/WebSocket traffic to sandbox endpoints. It supports route-based target resolution, renew intent publishing, signature verification, and WebSockets.

### Proxy, Panic Recovery, and WebSocket Routing

Key functional areas in ingress proxy testing include:

- **HTTP Proxy Handler (`Proxy.ServeHTTP`)**:
  - Intercepts incoming requests, handles panic recovery catching connection drop panics like `http.ErrAbortHandler` [components/ingress/pkg/proxy/proxy.go:91-134]().
  - Resolves target sandbox endpoints via `sandbox.Provider` [components/ingress/pkg/proxy/proxy.go:136-154]().
  - Publishes renew intents via `renewintent.Publisher` [components/ingress/pkg/proxy/proxy.go:172-174]().
- **WebSocket Reverse Proxy (`WebSocketProxy.ServeHTTP`)**:
  - Manages WebSocket upgrade handshakes conforming to RFC 6455, copying subprotocols and headers, and establishing bidirectional frame relay [components/ingress/pkg/proxy/websocket.go:93-171]().
- **Ingress Flag Parsing & Configuration**:
  - Configures ports, discovery modes, renew-intent settings, and secure access keys via `flag.InitFlags` [components/ingress/pkg/flag/parser.go:26-70]().

Title: "Ingress Proxy and WebSocket Dispatch Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Incoming_Gateway_Request"]
    end

    subgraph Code_Entity_Space
        B["Proxy.ServeHTTP()"] -- "Resolves Target Host via getSandboxHostDefinition()" --> C["sandbox.Provider"]
        B -- "Checks if WebSocket Request via isWebSocketRequest()" --> D["Decision: WebSocket or HTTP"]
        D -- "WebSocket: true" --> E["WebSocketProxy.ServeHTTP()"]
        D -- "WebSocket: false" --> F["Proxy.handle() Normal Proxy"]
    end

    subgraph Transport_Layer
        E -- "websocket.Dial()" --> G["Backend Sandbox WebSocket"]
        F -- "http.RoundTripper" --> H["Backend Sandbox HTTP Server"]
    end

    A --> B
```
Sources: [components/ingress/pkg/proxy/proxy.go:91-134](), [components/ingress/pkg/proxy/websocket.go:93-171]()

---

## Automated Workflows & CI/CD Pipelines

Component tests are integrated into dedicated GitHub Actions pipelines:

- **Egress Workflow (`egress-test.yml`)**:
  - Validates `gofmt`, builds binaries, runs unit tests (`go test ./...`), privileged nftables/quarantine regressions, and live vault/quarantine image tests [.github/workflows/egress-test.yml:46-118]().
- **Execd Workflow (`execd-test.yml`)**:
  - Runs formatting, linting, multi-platform compilation, unit tests with coverage, and comprehensive smoke test scripts across matrix runners [.github/workflows/execd-test.yml:35-195]().
- **Containerization**:
  - Multi-stage Dockerfiles ensure hermetic builds of Go binaries, native helpers (`bwrap`, session-gate, launcher), and python mitmproxy environments [components/execd/Dockerfile:15-154]().

Sources: [.github/workflows/execd-test.yml:35-195](), [.github/workflows/egress-test.yml:46-118](), [components/execd/Dockerfile:15-154]()

---

# Page: Publishing & Release Automation

# Publishing & Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/opensandbox-release-notes/SKILL.md](.agents/skills/opensandbox-release-notes/SKILL.md)
- [.agents/skills/opensandbox-release-notes/package.json](.agents/skills/opensandbox-release-notes/package.json)
- [.github/workflows/helm-release-test.yml](.github/workflows/helm-release-test.yml)
- [.github/workflows/release-packages.yml](.github/workflows/release-packages.yml)
- [.github/workflows/release-umbrella.yml](.github/workflows/release-umbrella.yml)
- [docs/community/release-automation.md](docs/community/release-automation.md)
- [docs/community/release-verification.md](docs/community/release-verification.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/releases/1.1.0-rc.1.md](docs/releases/1.1.0-rc.1.md)
- [docs/releases/1.1.0-rc.1.yaml](docs/releases/1.1.0-rc.1.yaml)
- [docs/releases/1.1.0.md](docs/releases/1.1.0.md)
- [docs/releases/1.1.1-rc.1.md](docs/releases/1.1.1-rc.1.md)
- [docs/releases/1.1.1.md](docs/releases/1.1.1.md)
- [docs/releases/1.2.0-rc.1.md](docs/releases/1.2.0-rc.1.md)
- [docs/releases/TEMPLATE.md](docs/releases/TEMPLATE.md)
- [manifests/release/create-umbrella-release.sh](manifests/release/create-umbrella-release.sh)
- [manifests/release/umbrella-release-rc.yaml.tmpl](manifests/release/umbrella-release-rc.yaml.tmpl)
- [manifests/release/umbrella-release.yaml.tmpl](manifests/release/umbrella-release.yaml.tmpl)
- [sdks/sandbox/kotlin/code-interpreter/README.md](sdks/sandbox/kotlin/code-interpreter/README.md)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/activity_probe.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/models/idle_policy_on_idle.py)

</details>



## Purpose and Scope

This wiki page details the publishing and release automation infrastructure of OpenSandbox. It covers the end-to-end lifecycle of release artifacts under **OSEP-0016: Unified Umbrella Release Governance**, ensuring version alignment across server images, component images, Kubernetes controllers, Helm charts, CLI, and client SDKs. It explains the umbrella release orchestrator script (`manifests/release/create-umbrella-release.sh`), workflow fan-out (`.github/workflows/release-umbrella.yml`, `.github/workflows/release-packages.yml`), component build pipelines, prerelease handling, package hold-and-publish semantics, release verification, and current supply chain security postures.

Sources: [docs/community/release-automation.md:6-14](), [docs/community/release-verification.md:10-21](), [.github/workflows/release-umbrella.yml:1-11]()

---

## Unified Umbrella Release Governance (OSEP-0016)

Under **OSEP-0016: Unified Umbrella Release Governance**, OpenSandbox ships as a unified umbrella release. Independently versioned targets are replaced by a model where every artifact of an umbrella release carries the exact same `X.Y.Z` version string cut from a single release commit, built by one fan-out workflow, and pinned in a Bill of Materials (BOM) (`docs/releases/<version>.yaml`).

### Key Governance Principles & Version Mapping
*   **Unified Versioning**: Every platform image, CLI package, and SDK shares the same `X.Y.Z` release version [docs/community/release-automation.md:8-10]().
*   **Git Tag & Image Tag**: One identity string `release-X.Y.Z` for git and container images [docs/community/release-automation.md:10]().
*   **Package Registries**: PyPI, npm, Maven, and NuGet publish under bare `X.Y.Z` [docs/community/release-automation.md:69-69]().
*   **Helm Charts**: Charts ship in-repo at the release tag (`manifests/charts/…`) with `version` and `appVersion` matching the release; they are not published to an external chart repository [docs/community/release-automation.md:70-71]().
*   **Go SDK Tag**: Companion tag `sdks/sandbox/go/vX.Y.Z` on the same commit [docs/community/release-automation.md:66-67]().
*   **Cadence & Support**: A new line is cut regularly; line-birth versions anchor prerelease candidates (`X.Y.0-rc.N`) [docs/community/release-automation.md:24-26]().

Sources: [docs/community/release-automation.md:8-13](), [docs/community/release-automation.md:66-71]()

---

## Release Workflows & Orchestration

The release lifecycle is managed through GitHub Actions workflows driven by `.github/workflows/release-umbrella.yml` and its reusable helper `.github/workflows/release-packages.yml`.

### Workflow Architecture & Fan-out
The umbrella release workflow operates via a build-hold-publish fan-out model:
1.  **Resolve & Scan**: Validates parameters and runs a version-consistency scan (`manifests/release/create-umbrella-release.sh --scan-only`) [.github/workflows/release-umbrella.yml:35-84]().
2.  **Preflight**: Checks commit reachability and release notes presence (`docs/releases/<version>.md`) [.github/workflows/release-umbrella.yml:61-69]().
3.  **Build Images**: Builds platform and controller container images in parallel matrix legs (`build-images`), pushing them with `release-X.Y.Z` tags when the `UMBRELLA_PUBLISH_ENABLED` gate is open [.github/workflows/release-umbrella.yml:85-190]().
4.  **Hold Packages**: Reusable workflow `.github/workflows/release-packages.yml` builds PyPI packages, npm tarballs, Kotlin/JVM artifacts, and NuGet packages, holding them as workflow artifacts without publishing [.github/workflows/release-packages.yml:1-25]().
5.  **BOM Assembly & PR**: Pins image digests into `docs/releases/<version>.yaml` and opens/merges a PR on the release branch (`release/<version>`) [docs/community/release-automation.md:54-55]().
6.  **Publish & Tag**: Once the BOM PR merges, packages publish in a strict verify-then-continue order, followed by minting the Git tag `release-X.Y.Z` and Go companion tag `sdks/sandbox/go/vX.Y.Z` [docs/community/release-automation.md:55-56]().

### Release Orchestration & Workflow Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Release Operator / Schedule Trigger"]
        DISPATCH["Dispatch Umbrella Release"]
    end

    subgraph "WorkflowCodeEntitySpace [.github/workflows]"
        RESOLVE["resolve_job_in_release_umbrella_yml"]
        SCAN["scan_job_in_release_umbrella_yml"]
        PREFLIGHT["preflight_job_in_release_umbrella_yml"]
        BUILD["build_images_job_matrix_in_release_umbrella_yml"]
        PACKAGES["release_packages_yml_reusable_workflow"]
    end

    subgraph "PublishSpace"
        PUB_PKGS["Publish Held Packages PyPI to npm to NuGet to Maven"]
        TAGS["git tag release-X.Y.Z"]
    end

    DISPATCH --> RESOLVE
    RESOLVE --> SCAN
    RESOLVE --> PREFLIGHT
    SCAN --> BUILD
    SCAN --> PACKAGES
    BUILD --> PUB_PKGS
    PACKAGES --> PUB_PKGS
    PUB_PKGS --> TAGS
```
Sources: [.github/workflows/release-umbrella.yml:1-190](), [.github/workflows/release-packages.yml:1-30](), [docs/community/release-automation.md:45-58]()

---

## Release Driver Script (`create-umbrella-release.sh`)

The local/CI driver script `manifests/release/create-umbrella-release.sh` performs local preflight checks, version consistency validation, bump-only mutations, and BOM assembly.

### Key Driver Options & Functions
*   `--bump-only`: Performs a one-time prep commit rewriting chart versions, image references, and SDK versions across the repository [docs/community/release-automation.md:12-16]().
*   `--scan-only`: Scans version consistency across specifications and configuration files [.github/workflows/release-umbrella.yml:78-84]().
*   `--version`: Specifies the target release version (e.g., `1.1.0` or `1.1.0-rc.1`) [.github/workflows/release-umbrella.yml:23-27]().

### Driver Script Code Entity Mapping

```mermaid
graph TD
    subgraph "CommandLineSpace" ["CLI Call"]
        CLI_CALL["manifests/release/create-umbrella-release.sh --version 1.1.0 --bump-only"]
    end

    subgraph "CodeEntitySpace [manifests/release/create-umbrella-release.sh]"
        MAIN["main_loop_and_argument_parser"]
        BUMP_ROUTINE["version_bumping_logic"]
        SCAN_ROUTINE["scan_version_consistency"]
        BOM_GEN["BOM_generation_from_template"]
    end

    subgraph "WorkspaceState"
        MODIFIED_FILES["Updated Chart.yaml, SDK metadata, image references"]
    end

    CLI_CALL --> MAIN
    MAIN --> BUMP_ROUTINE
    MAIN --> SCAN_ROUTINE
    MAIN --> BOM_GEN
    BUMP_ROUTINE --> MODIFIED_FILES
```
Sources: [docs/community/release-automation.md:10-22]()

---

## Bill of Materials (BOM) & Prerelease Handling

The Bill of Materials (BOM) located at `docs/releases/<version>.yaml` acts as the single source of truth for all container image digests, chart versions, and specification hashes.

### Prerelease (`rc`) Mechanics
Release candidates (`X.Y.0-rc.N`) are cut on the line-birth version [docs/community/release-automation.md:25-26](). During an `rc` run:
*   Container images are published under the `rc` version tag [docs/community/release-automation.md:26-26]().
*   Packages (`server`, `cli`, and all SDKs) are built but **held**, NOT published to public registries until the final stable release [docs/community/release-automation.md:26-26]().
*   npm packages publish under a separate `rc` dist-tag [docs/community/release-packages.yml:171-172]().

Sources: [docs/community/release-automation.md:24-43](), [docs/releases/1.1.0-rc.1.yaml:1-92](), [docs/releases/1.1.1-rc.1.md:1-1]()

---

## Package Publication Fan-out & PyPI Dependency Order

Package publishing is handled by the reusable workflow `.github/workflows/release-packages.yml`. For PyPI, packages must be built and published in strict dependency order to prevent missing transitive references.

### PyPI Dependency Sequence & Validation
Within the `pypi` job, packages are built using `uv build` and published via `uv publish` in this exact sequence [.github/workflows/release-packages.yml:57-104](). Each package publication is guarded by an index-visibility poll (`publish_one` function) and preceded by wheel smoke imports (`uv pip install`) to guard against packaging regressions [.github/workflows/release-packages.yml:70-98]().

| Sequence Order | Package Name | Path / Context |
|---|---|---|
| 1 | `opensandbox-server` | `server/` [.github/workflows/release-packages.yml:99-99]() |
| 2 | `opensandbox` | `sdks/sandbox/python/` [.github/workflows/release-packages.yml:100-100]() |
| 3 | `opensandbox-code-interpreter` | `sdks/code-interpreter/python/` [.github/workflows/release-packages.yml:101-101]() |
| 4 | `opensandbox-mcp` | `sdks/mcp/sandbox/python/` [.github/workflows/release-packages.yml:102-102]() |
| 5 | `opensandbox-cli` | `cli/` [.github/workflows/release-packages.yml:103-103]() |

### Package Publication & Build Code Entity Mapping

```mermaid
graph TD
    subgraph "WorkflowSpace [.github/workflows/release-packages.yml]"
        JOB["pypi_job"]
        BUILD["uv_build_loop"]
        SMOKE["smoke_import_server_wheel"]
        PUB["publish_one_function"]
    end

    subgraph "PyPIIndexSpace"
        SERVER["opensandbox-server"]
        SDK["opensandbox"]
        INTERPRETER["opensandbox-code-interpreter"]
        MCP["opensandbox-mcp"]
        CLI["opensandbox-cli"]
    end

    JOB --> BUILD
    BUILD --> SMOKE
    SMOKE --> SERVER
    SERVER --> SDK
    SDK --> INTERPRETER
    INTERPRETER --> MCP
    MCP --> CLI
```
Sources: [.github/workflows/release-packages.yml:35-116]()

---

## Component Image Building & Registries

Container images for components (`server`, `execd`, `ingress`, `egress`, `controller`, `task-executor`, `image-committer`, `nodeagent`, and Fast Sandbox components like `fsb-controller`, `fsb-fastlet`, `fsb-fastlet-proxy`, `fsb-janitor`, `fsb-firecracker-runtime`, `fsb-sandboxtemplate-builder`) are built multi-architecture using Docker Buildx and pushed directly tagged as `release-X.Y.Z` or local staging tags across target registries [.github/workflows/release-umbrella.yml:85-190]().

Target registries include:
*   Docker Hub (`docker.io/opensandbox`) [.github/workflows/release-umbrella.yml:158-159]()
*   GitHub Container Registry (`ghcr.io`) [.github/workflows/release-umbrella.yml:160-160]()
*   Alibaba Cloud Container Registry (`sandbox-registry.cn-zhangjiakou.cr.aliyuncs.com`) [.github/workflows/release-umbrella.yml:161-161]()

Sources: [.github/workflows/release-umbrella.yml:85-190](), [docs/releases/1.1.0-rc.1.yaml:28-84]()

---

## Supply Chain Security & Release Verification

The current umbrella release workflow (`release-umbrella.yml`) and package release workflow (`release-packages.yml`) do not contain `cosign` signing or GitHub build-provenance attestation steps [docs/community/release-verification.md:10-14](). Declaring `attestations: write` permission does not create an attestation [docs/community/release-verification.md:12-14](). 

When pinning images or verifying deployments under the umbrella release model, deployments rely on the digests recorded in the versioned release BOM (`docs/releases/<version>.yaml`) [docs/community/release-verification.md:18-19](). Digest matching checks artifact identity; historical per-component signing procedures applied prior to the umbrella migration are no longer part of the unified pipeline [docs/community/release-verification.md:8-14]().

Sources: [docs/community/release-verification.md:10-21]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/telemetry_allow.go](components/egress/telemetry_allow.go)
- [components/egress/telemetry_allow_test.go](components/egress/telemetry_allow_test.go)
- [components/ingress/docs/opentelemetry.md](components/ingress/docs/opentelemetry.md)
- [components/ingress/pkg/telemetry/hostmetrics_linux.go](components/ingress/pkg/telemetry/hostmetrics_linux.go)
- [components/ingress/pkg/telemetry/hostmetrics_stub.go](components/ingress/pkg/telemetry/hostmetrics_stub.go)
- [components/ingress/pkg/telemetry/init.go](components/ingress/pkg/telemetry/init.go)
- [components/ingress/pkg/telemetry/metrics.go](components/ingress/pkg/telemetry/metrics.go)
- [components/internal/telemetry/endpoint.go](components/internal/telemetry/endpoint.go)
- [components/internal/telemetry/endpoint_test.go](components/internal/telemetry/endpoint_test.go)
- [components/internal/telemetry/init.go](components/internal/telemetry/init.go)
- [components/internal/telemetry/init_test.go](components/internal/telemetry/init_test.go)
- [oseps/0010-opentelemetry-instrumentation.md](oseps/0010-opentelemetry-instrumentation.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the unified **OpenTelemetry (OTel)** observability architecture across OpenSandbox, covering the lifecycle control plane (`opensandbox-server`) and the Go-based data plane components (`execd`, `egress`, and `ingress`) as specified in **OSEP-0010** [oseps/0010-opentelemetry-instrumentation.md:37-41](). The system standardizes metrics and structured logging while keeping distributed tracing out of scope to minimize sandbox overhead [oseps/0010-opentelemetry-instrumentation.md:37-61]().

For detailed metric definitions, host metrics, and process supervision, see the child pages:
- [execd & Egress Metrics](#8.1) — Reference for execd OTel metrics, egress metrics, OTLP config, and local `/metrics/watch` SSE streaming.
- [Internal Supervisor & Process Management](#8.2) — Documentation for the `components/internal/supervisor` library handling process supervision, backoff, and pgid management.

Sources: [oseps/0010-opentelemetry-instrumentation.md:37-61]()

---

## Unified Telemetry Architecture

OpenSandbox's Go components use a shared initialization module in `components/internal/telemetry` to set up OpenTelemetry metrics collection and OTLP HTTP export [components/internal/telemetry/init.go:15-16](). This module handles configuration through environment variables, resolves endpoints for export (including fallback logic using node IP or hostinfo), and registers component-specific metric instruments [components/internal/telemetry/init.go:55-138]().

The initialization follows these steps:
1. Detect service name and resource attributes [components/internal/telemetry/init.go:80-89]().
2. Determine whether metrics exporting is enabled, based on environment variables like `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`, `OTEL_SDK_DISABLED`, and `OTEL_METRICS_EXPORTER` [components/internal/telemetry/init.go:151-171]().
3. Create and register an OTLP HTTP exporter and a `MeterProvider` [components/internal/telemetry/init.go:103-112]().
4. Invoke component-specific callbacks to register their metrics [components/internal/telemetry/init.go:115-122]().

The fallback to export via the node IP address and default port `4318` is supported unless disabled per component to preserve backward compatibility [components/internal/telemetry/init.go:60-64](). Metrics export is entirely opt-in and disabled by default if no endpoint is configured [components/internal/telemetry/init.go:123-126]().

### Telemetry Initialization Flow

This diagram bridges natural language steps to Go code entities responsible for telemetry initialization on component startup.

Title: Telemetry Initialization Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ComponentStartup["Component Startup"] --> InitializeOTLPTelemetry["Initialize OTLP Telemetry"]
        InitializeOTLPTelemetry --> DetectResourceAttributes["Detect Resource Attributes"]
        InitializeOTLPTelemetry --> RegisterComponentMetrics["Register Component Metrics"]
    end

    subgraph "CodeEntitySpace"
        main["main.go"] --> Init["telemetry.Init(ctx, cfg)"]
        Init --> buildResource["buildResource(...)"]
        Init --> metricsEnabled["metricsEnabled(...)"]
        Init --> otlpmetrichttpNew["otlpmetrichttp.New(...)"]
        Init --> sdkmetricNewMeterProvider["sdkmetric.NewMeterProvider(...)"]
        sdkmetricNewMeterProvider --> RegisterMetrics["cfg.RegisterMetrics()"]
    end

    ComponentStartup -.-> main
    InitializeOTLPTelemetry -.-> Init
    DetectResourceAttributes -.-> buildResource
    RegisterComponentMetrics -.-> RegisterMetrics
```

Sources: [components/internal/telemetry/init.go:66-138]()

---

## Instrumentation Scope Across Subsystems

OpenSandbox instruments metrics primarily in its Go components as part of OSEP-0010 [oseps/0010-opentelemetry-instrumentation.md:37-41](). The following table summarizes the observability footprint across key subsystems:

| Subsystem | Primary Code Module | Metric Highlights | Export Protocol |
| --------- | ------------------- | ----------------- | --------------- |
| **Server**       | `opensandbox_server.integrations.otel` | HTTP request durations, sandbox lifecycle durations | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:37-41]() |
| **execd**        | `components/execd/pkg/telemetry`       | Execution durations, HTTP API latencies, filesystem ops, system CPU/memory/network | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:24-25]() |
| **Egress**       | `components/egress/pkg/telemetry`      | DNS query metrics, policy allow/deny counters, nftables set sizes, egress outbound access logs | OTLP HTTP [components/internal/telemetry/init.go:15-138](), [components/ingress/pkg/telemetry/metrics.go:35-42]() |
| **Ingress**      | `components/ingress/pkg/telemetry`     | HTTP and WebSocket request counts, routing resolution, request latencies, host metrics (CPU, memory, network connections) | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:26-27]() |

Metrics cover both aggregated HTTP metrics (method, route, status code) and resource usage statistics (CPU, memory, network), providing visibility into both request flows and system health [oseps/0010-opentelemetry-instrumentation.md:52-58]().

### Ingress Host Metrics

The `ingress` component collects host-level metrics such as CPU utilization, memory usage, and active network connections. These are exposed as observable gauges via OpenTelemetry [components/ingress/pkg/telemetry/metrics.go:177-213](). The implementation for these metrics is platform-specific, with a Linux-specific implementation using `gopsutil` [components/ingress/pkg/telemetry/hostmetrics_linux.go:25-53]() and a stub for other platforms [components/ingress/pkg/telemetry/hostmetrics_stub.go:19-23]().

Sources: [oseps/0010-opentelemetry-instrumentation.md:37-61](), [components/internal/telemetry/init.go:15-138](), [components/ingress/pkg/telemetry/metrics.go:35-42](), [components/ingress/pkg/telemetry/metrics.go:177-213](), [components/ingress/pkg/telemetry/hostmetrics_linux.go:25-53](), [components/ingress/pkg/telemetry/hostmetrics_stub.go:19-23]()

### Metrics Configuration and Enablement Flow

The diagram below shows the metrics configuration and request processing lifecycle, bridging natural language concepts to code modules.

Title: Metrics Configuration and Enablement Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        ConfigureMetricsEnvironment["Configure Metrics Environment"] --> EvaluateMetricsEnabled["Evaluate Metrics Enabled"]
        EvaluateMetricsEnabled --> BuildMeterProvider["Build Meter Provider"]
    end

    subgraph "Code Entity Space"
        metricsEnabled["telemetry.metricsEnabled(disableFallback)"] --> otlpEndpointFromEnv["telemetry.otlpEndpointFromEnv()"]
        otlpEndpointFromEnv --> otlpmetrichttpNew["otlpmetrichttp.New(...)"]
        otlpmetrichttpNew --> sdkmetricNewMeterProvider["sdkmetric.NewMeterProvider(...)"]
    end

    ConfigureMetricsEnvironment -.-> metricsEnabled
    EvaluateMetricsEnabled -.-> otlpEndpointFromEnv
    BuildMeterProvider -.-> sdkmetricNewMeterProvider
```

Sources: [components/internal/telemetry/init.go:96-128](), [oseps/0010-opentelemetry-instrumentation.md:82-125]()

---

## SDK Telemetry Reporting

Client SDKs written in Python, JavaScript/TypeScript, Kotlin/Java, Go, and C# report sandbox lifecycle and command execution metrics using telemetry hooks. These metrics enable end-to-end latency and health insights without requiring the client environment to configure OTLP collectors or exporters directly.

Telemetry reporting in the SDKs supports:
- Sandbox lifecycle events (create, start, pause, resume, destroy).
- Command execution counts and durations.
- Pool warmup and reuse statistics.

Sources: [oseps/0010-opentelemetry-instrumentation.md:52-58]()

---

## Child Pages & Detailed References

For in-depth detail on observability topics, consult the following child pages covering metrics and supervision mechanisms:

- **[execd & Egress Metrics](#8.1)**  
  Reference documentation for execd OpenTelemetry metrics, including CPU, memory, command counters, and SSE stream metrics, as well as egress metrics such as DNS counters, block events, and nftables set sizes.

- **[Internal Supervisor & Process Management](#8.2)**  
  Documentation for the `components/internal/supervisor` library that handles process management and observability-related control features such as burst detection, backoff strategies, process group ID (pgid) management, and event broadcasting.

Sources:  
[oseps/0010-opentelemetry-instrumentation.md:1-339]()

---

# Page: execd & Egress Metrics

# execd & Egress Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/docs/opentelemetry.md](components/egress/docs/opentelemetry.md)
- [components/egress/pkg/telemetry/metrics.go](components/egress/pkg/telemetry/metrics.go)
- [components/egress/pkg/telemetry/metrics_test.go](components/egress/pkg/telemetry/metrics_test.go)
- [components/egress/telemetry_allow.go](components/egress/telemetry_allow.go)
- [components/egress/telemetry_allow_test.go](components/egress/telemetry_allow_test.go)
- [components/execd/DEVELOPMENT.md](components/execd/DEVELOPMENT.md)
- [components/execd/README.md](components/execd/README.md)
- [components/execd/tests/smoke.sh](components/execd/tests/smoke.sh)
- [components/ingress/docs/opentelemetry.md](components/ingress/docs/opentelemetry.md)
- [components/ingress/pkg/telemetry/hostmetrics_linux.go](components/ingress/pkg/telemetry/hostmetrics_linux.go)
- [components/ingress/pkg/telemetry/hostmetrics_stub.go](components/ingress/pkg/telemetry/hostmetrics_stub.go)
- [components/ingress/pkg/telemetry/init.go](components/ingress/pkg/telemetry/init.go)
- [components/ingress/pkg/telemetry/metrics.go](components/ingress/pkg/telemetry/metrics.go)
- [components/internal/telemetry/endpoint.go](components/internal/telemetry/endpoint.go)
- [components/internal/telemetry/endpoint_test.go](components/internal/telemetry/endpoint_test.go)
- [components/internal/telemetry/init.go](components/internal/telemetry/init.go)
- [components/internal/telemetry/init_test.go](components/internal/telemetry/init_test.go)
- [oseps/0010-opentelemetry-instrumentation.md](oseps/0010-opentelemetry-instrumentation.md)

</details>



## Purpose and Scope

This page provides a technical reference for the OpenTelemetry (OTel) metrics implementation in OpenSandbox's data plane components: the **execd** execution daemon and the **egress** sidecar. It covers metric definitions—including CPU, memory, command counters, and SSE streams in execd, as well as DNS counters, block events, nftables rule counts, and failure reasons in egress. Additionally, it details OTLP export configuration, local SSE streaming endpoints (`/metrics/watch`), and the initialization architecture connecting telemetry registration, resource attributes, and process shutdown flushing.

Sources: [components/egress/docs/opentelemetry.md:1-3](), [components/internal/telemetry/init.go:15-64](), [oseps/0010-opentelemetry-instrumentation.md:37-41]()

---

## Observability Architecture & Initialization

OpenSandbox uses a unified OpenTelemetry initialization module defined in `components/internal/telemetry/init.go` to configure OTLP metric export via an HTTP `PeriodicReader` and install a `MeterProvider` [components/internal/telemetry/init.go:79-113](). Distributed tracing is intentionally omitted to reduce container overhead; telemetry relies purely on **Metrics** and **Structured Logs** correlated via `sandbox_id` and extra attribute dimensions [oseps/0010-opentelemetry-instrumentation.md:39-61]().

### Data Flow and Initialization Sequence

1.  **Bootstrap & Resource Building**: Binaries invoke `telemetry.Init()` with a `Config` specifying the service name (`opensandbox-execd` or `opensandbox-egress`), resource attributes, and metric registration hooks [components/internal/telemetry/init.go:56-89]().
2.  **Endpoint Resolution & Fallback**: `metricsEnabled()` determines if export is active based on standard OTLP environment variables or node IP fallbacks (`HOST_IP` / `/etc/hostinfo`) [components/internal/telemetry/init.go:151-199]().
3.  **Periodic Export**: Metrics are collected and exported through `otlpmetrichttp` using delta temporality when no explicit preference is configured [components/internal/telemetry/init.go:96-107]().

Title: "Telemetry Initialization Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Startup"]
        MainApp["main.go Startup"] --> InitCall["telemetry.Init(ctx, Config)"]
    end

    subgraph CodeEntitySpace ["Code Entity Initialization"]
        InitCall --> BuildRes["buildResource()"]
        BuildRes --> CheckEnabled["metricsEnabled()"]
        CheckEnabled -->|Enabled| CreateClient["otlpmetrichttp.New()"]
        CreateClient --> CreateReader["sdkmetric.NewPeriodicReader()"]
        CreateReader --> CreateMP["sdkmetric.NewMeterProvider()"]
        CreateMP --> RegMetrics["cfg.RegisterMetrics()"]
    end
```
Sources: [components/internal/telemetry/init.go:56-122](), [oseps/0010-opentelemetry-instrumentation.md:80-88]()

---

## execd Metrics & Local Streaming

The `execd` daemon instruments core runtime operations, HTTP handlers, system resources, and isolated session statistics under the `"opensandbox/execd"` meter, integrating isolation state from `IsolationStats` via observable gauges [components/execd/pkg/telemetry/init.go:60-209]().

### Key execd Metrics Reference

| Metric Name | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `execd.http.request.duration` | Histogram | ms | HTTP request duration by method and route template |
| `execd.execution.duration` | Histogram | ms | Duration per command or code execution run |
| `execd.filesystem.operations.duration` | Histogram | ms | Filesystem operation duration by type |
| `execd.system.process.count` | Observable Gauge | — | Current number of processes in the system |
| `execd.system.cpu.usage` | Observable Gauge | % | System-wide CPU usage percentage |
| `execd.system.memory.usage_bytes` | Observable Gauge | By | System memory used bytes |
| `execd.isolation.run.duration` | Histogram | ms | Duration of isolated session runs by result |
| `execd.isolation.session.count` | Observable Gauge | — | Current number of active isolated sessions |
| `execd.isolation.upper.usage_bytes` | Observable Gauge | By | Upper directory storage usage bytes for overlay workspaces |

Sources: [oseps/0010-opentelemetry-instrumentation.md:24-25](), [components/execd/pkg/telemetry/init.go:60-209]()

### Local Streaming & SSE

In addition to OTLP export, execd exposes runtime metrics and execution events locally:
-   `GET /api/metrics`: Returns snapshot JSON metrics.
-   `GET /api/watch-metrics` (or related SSE controllers): Upgrades connections to a Server-Sent Events stream forwarding real-time execution outputs (`stdout`, `stderr`, `result`, `status`, `ping`) via hook registrations [components/execd/pkg/web/controller/sse.go:69-177](). The `ServerStreamEvent` struct defines the event types and their JSON serialization. The `writeSingleEvent` function handles sending these events over the SSE connection [components/execd/pkg/web/controller/sse.go:187-220]().

Title: "execd Metrics and SSE Streaming Data Flow"
```mermaid
graph TD
    subgraph ExecdCodeEntities ["execd Runtime & Telemetry"]
        ExecInit["telemetry.Init()"] --> RegExec["registerExecdMetrics()"]
        RegExec --> Hist1["execd.http.request.duration"]
        RegExec --> Hist2["execd.execution.duration"]
        RegExec --> GaugeSys["execd.system.cpu.usage"]
        ClientReq["HTTP Request / SSE Watch"] --> GinRouter["Gin Router & Controllers"]
        GinRouter --> SSEController["CodeInterpretingController.setServerEventsHandler()"]
        SSEController --> RuntimeHooks["runtime.ExecuteResultHook"]
        RuntimeHooks --> OnExecuteInit["OnExecuteInit"]
        RuntimeHooks --> OnExecuteResult["OnExecuteResult"]
        RuntimeHooks --> OnExecuteComplete["OnExecuteComplete"]
        RuntimeHooks --> OnExecuteError["OnExecuteError"]
        RuntimeHooks --> OnExecuteStatus["OnExecuteStatus"]
        RuntimeHooks --> OnExecuteStdout["OnExecuteStdout"]
        RuntimeHooks --> OnExecuteStderr["OnExecuteStderr"]
        OnExecuteInit --> WriteEvent["writeSingleEvent(StreamEventTypeInit)"]
        OnExecuteResult --> WriteEvent
        OnExecuteComplete --> WriteEvent
        OnExecuteError --> WriteEvent
        OnExecuteStatus --> WriteEvent
        OnExecuteStdout --> WriteEvent
        OnExecuteStderr --> WriteEvent
        WriteEvent --> Client["SSE Client"]
    end
```
Sources: [components/execd/pkg/web/controller/sse.go:69-177](), [components/execd/pkg/web/controller/sse.go:187-220](), [components/execd/pkg/telemetry/init.go:60-209]()

---

## Egress Metrics & Failure Analysis

The egress sidecar registers its meter under `"opensandbox/egress"` to monitor DNS resolution, policy denials, nftables synchronization, and resource consumption [components/egress/pkg/telemetry/metrics.go:118-194]().

### Egress Metrics Reference

| Metric Name | Type | Unit | Meaning |
| :--- | :--- | :--- | :--- |
| `egress.dns.query.duration` | Histogram | s | Upstream DNS forward latency (recorded for allowed queries) [components/egress/pkg/telemetry/metrics.go:122-136]() |
| `egress.dns.query.failed_total` | Counter | — | DNS queries the proxy could not resolve, by `reason` [components/egress/pkg/telemetry/metrics.go:140-144]() |
| `egress.dns.reply.failed_total` | Counter | — | Reply writes that failed after a decision, by `stage` [components/egress/pkg/telemetry/metrics.go:148-152]() |
| `egress.policy.denied_total` | Counter | — | Number of DNS queries denied by policy [components/egress/pkg/telemetry/metrics.go:170-174]() |
| `egress.nftables.rules.count` | Observable Gauge | `{element}` | Approximate policy size after last successful static apply [components/egress/pkg/telemetry/metrics.go:193-195]() |
| `egress.nftables.updates.count` | Counter | — | Number of successful nftables updates [components/egress/pkg/telemetry/metrics.go:177-181]() |
| `egress.nftables.updates.failed_total` | Counter | — | nftables updates that failed, by `operation` [components/egress/pkg/telemetry/metrics.go:184-188]() |
| `egress.mitm.shadow.requests_total` | Counter | — | Request-weighted TLS host-scope projections after the existing vault lookup [components/egress/pkg/telemetry/metrics.go:156-159]() |
| `egress.mitm.tls.connections_total` | Counter | — | Live TLS admission decisions [components/egress/pkg/telemetry/metrics.go:163-166]() |

Sources: [components/egress/pkg/telemetry/metrics.go:118-195]()

### System vs. Process Metrics

-   **`egress.system.*`**: Sourced from gopsutil (`/proc/meminfo`, `/proc/stat`), describing the **node**. Multiple sandboxes on the same node report identical node-level numbers under their respective `sandbox_id` labels.
-   **`egress.process.*`**: Read from the sidecar's own cgroup (v2 `memory.current` and `cpu.stat`), providing true **per-sandbox** process resource consumption.

Sources: [components/egress/pkg/telemetry/metrics.go:79-85]()

### DNS Query Duration Histogram Buckets

To prevent realistic latencies from collapsing into default millisecond buckets, `egress.dns.query.duration` declares an explicit seconds ladder [components/egress/pkg/telemetry/metrics.go:122-135]():

```go
0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10,
15, 30, 60, 120, 300, 600
```

This ensures that a wide range of DNS latencies, from cache hits to serial retries through multiple upstream resolvers, are captured in distinct buckets for meaningful quantile analysis [components/egress/pkg/telemetry/metrics_test.go:34-72]().

Sources: [components/egress/pkg/telemetry/metrics.go:122-135](), [components/egress/pkg/telemetry/metrics_test.go:34-72]()

### Failure Dimensions and Cardinality Control

To keep cardinality bounded, failure counters accept values exclusively from closed constant sets:
-   **`reason` (`egress.dns.query.failed_total`)**: `no_upstreams`, `upstream_error`, `empty_response`, `rcode` [components/egress/pkg/telemetry/metrics.go:49-54]()
-   **`stage` (`egress.dns.reply.failed_total`)**: `malformed`, `unknown_source`, `deny`, `upstream_error`, `answer` [components/egress/pkg/telemetry/metrics.go:59-65]()
-   **`operation` (`egress.nftables.updates.failed_total`)**: `static_apply`, `dynamic_add`, `remove`, `upstream_proxy_add`, `upstream_proxy_sync`, `reset`, `deny_first` [components/egress/pkg/telemetry/metrics.go:67-77]()

Sources: [components/egress/pkg/telemetry/metrics.go:32-195](), [components/egress/pkg/telemetry/metrics_test.go:34-72]()

---

## OTLP Export Configuration & Shared Attributes

### Configuration Environment Variables

Telemetry behavior is configured via standard OTLP environment variables and OpenSandbox extensions:

| Environment Variable | Purpose |
| :--- | :--- |
| `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT` | Explicit OTLP metrics collector endpoint URL |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Fallback OTLP endpoint base URL |
| `OTEL_SDK_DISABLED` | Globally disables the OTel SDK when set to `true` |
| `OTEL_METRICS_EXPORTER` | Controls metrics export enablement (`none` disables export) |
| `OPENSANDBOX_ID` / `OPENSANDBOX_EGRESS_METRICS_EXTRA_ATTRS` | Injects `sandbox_id` and extra dimensions onto egress metrics |

Sources: [components/internal/telemetry/init.go:66-75](), [components/egress/pkg/constants/constants.go:15-16]()

### Automatic Egress Allow-Rules for Telemetry

When an OTLP export destination is configured, the egress sidecar automatically injects an internal always-allow rule for the destination endpoint. This ensures metric export traffic is never blocked by default-deny network policies without requiring manual operator rules.

Sources: [components/egress/telemetry_allow.go:33-55]()

---

## Process Termination and ForceFlush

Because metrics are exported periodically through `PeriodicReader`, measurements recorded shortly before a process terminates via `os.Exit()` risk being dropped. To prevent metric loss during container teardowns, OpenSandbox provides a `ForceFlush()` function [components/internal/telemetry/init.go:41-53]().

Title: "Process Termination ForceFlush Sequence"
```mermaid
sequenceDiagram
    participant Main as "main.go / Process Exit"
    participant TelemetryPkg as "internal/telemetry"
    participant MeterProv as "sdkmetric.MeterProvider"
    participant Exporter as "otlpmetrichttp Exporter"

    Main->>TelemetryPkg: "ForceFlush(ctx)"
    TelemetryPkg->>MeterProv: "meterProvider.Load().ForceFlush(ctx)"
    MeterProv->>Exporter: "Flush pending metrics immediately"
    Exporter-->>MeterProv: "Export complete"
    MeterProv-->>Main: "Exit proceeds safely"
```
Sources: [components/internal/telemetry/init.go:41-53]()

---

## Sources

- [components/egress/docs/opentelemetry.md:1-3]()
- [components/egress/pkg/constants/constants.go:15-16]()
- [components/egress/pkg/telemetry/metrics.go:15-195]()
- [components/egress/pkg/telemetry/metrics_test.go:34-72]()
- [components/egress/telemetry_allow.go:33-55]()
- [components/execd/pkg/telemetry/init.go:60-209]()
- [components/execd/pkg/web/controller/sse.go:69-220]()
- [components/internal/telemetry/init.go:15-203]()
- [oseps/0010-opentelemetry-instrumentation.md:24-61]()

---

# Page: Internal Supervisor & Process Management

# Internal Supervisor & Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/fastsandbox_subject_launch.go](components/egress/fastsandbox_subject_launch.go)
- [components/egress/fastsandbox_subject_launch_test.go](components/egress/fastsandbox_subject_launch_test.go)
- [components/egress/fastsandbox_subject_target.go](components/egress/fastsandbox_subject_target.go)
- [components/egress/fastsandbox_subject_target_test.go](components/egress/fastsandbox_subject_target_test.go)
- [components/egress/go.mod](components/egress/go.mod)
- [components/egress/go.sum](components/egress/go.sum)
- [components/egress/mitmproxy_transparent.go](components/egress/mitmproxy_transparent.go)
- [components/egress/mitmscripts/subject_runtime.py](components/egress/mitmscripts/subject_runtime.py)
- [components/egress/pkg/mitmproxy/launch.go](components/egress/pkg/mitmproxy/launch.go)
- [components/egress/pkg/mitmproxy/subject_launch_test.go](components/egress/pkg/mitmproxy/subject_launch_test.go)
- [components/egress/pkg/revision/subject_ready_unix.go](components/egress/pkg/revision/subject_ready_unix.go)
- [components/egress/shutdown.go](components/egress/shutdown.go)
- [components/egress/tests/fixtures/subject_runtime_child.py](components/egress/tests/fixtures/subject_runtime_child.py)
- [components/execd/go.mod](components/execd/go.mod)
- [components/execd/go.sum](components/execd/go.sum)
- [components/ingress/go.mod](components/ingress/go.mod)
- [components/ingress/go.sum](components/ingress/go.sum)
- [components/internal/go.mod](components/internal/go.mod)
- [components/internal/go.sum](components/internal/go.sum)
- [components/nodeagent/go.mod](components/nodeagent/go.mod)
- [components/nodeagent/go.sum](components/nodeagent/go.sum)
- [kubernetes/go.mod](kubernetes/go.mod)
- [kubernetes/go.sum](kubernetes/go.sum)

</details>



This page details the process supervision architecture provided by OpenSandbox internal supervisor mechanisms and how components such as the egress sidecar utilize process supervision to manage child subprocesses like `mitmproxy` and related proxies reliably.

---

## Overview & Purpose

The internal supervisor pattern is designed to function either as a container `ENTRYPOINT` or as an embedded process manager within Go components. Its core goal is to maintain operational continuity by orchestrating lifecycle control, crash recovery, and graceful shutdown in a fault-tolerant manner.

Key capabilities include:

- **Exponential Backoff on Restart:** Restart failing child processes with increasing delay intervals.
- **Crashburst Circuit Breaker:** Using burst budgets to detect and mitigate crash loops.
- **Generation Tagging & Event Correlation:** Tagging each process launch with a generation number (`gen`) to distinguish live processes from stale or previously killed attempts [components/egress/mitmproxy_transparent.go:36-62]().
- **Read-Write Lock Coordination:** Ensuring that process state transitions and revision mutation callbacks synchronize with supervisor lifecycle transitions [components/egress/mitmproxy_transparent.go:43-50]().
- **Graceful Shutdown Coordination:** Coordinated teardown and cleanup across multiple subprocesses with configurable timeouts [components/egress/mitmproxy_transparent.go:104-137]().

Within OpenSandbox, this supervisor pattern is prominently leveraged by the egress sidecar to manage `mitmproxy` subprocess lifecycles, DNS proxies, and policy enforcement tasks.

Sources: [components/egress/mitmproxy_transparent.go:36-62](), [components/egress/pkg/mitmproxy/launch.go:92-116]()

---

## Architecture & Data Flow

The core architecture revolves around managing subprocess lifecycles in a monotonic, generation-aware fashion with asynchronous event notification channels.

### Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        StartProc["Launch Process"]
        Monitor["Monitor Child Exit"]
        Recovery["Crash Recovery & Backoff"]
        Signal["Signal Shutdown"]
    end

    subgraph "Code Entity Space"
        MitmLaunch["mitmproxy.Launch()"]
        WatchLoop["mitmTransparent.getCurrentGen()"]
        ExitCh["exitEvent (restartCh)"]
        BackoffFunc["launchTagged()"]
        ShutdownCh["shutdownCh"]
    end

    StartProc --> MitmLaunch
    Monitor --> WatchLoop
    WatchLoop --> ExitCh
    Recovery --> BackoffFunc
    BackoffFunc --> MitmLaunch
    Signal --> ShutdownCh
    ShutdownCh --> WatchLoop
```

*Figure 1: Natural Language Space to Code Entity Space mapping for supervisor operations.*

Sources: [components/egress/mitmproxy_transparent.go:36-62](), [components/egress/mitmproxy_transparent.go:183-197]()

---

## Implementation Details

### Core Supervisor Components

| Entity | Role & Description |
|--------|-------------------|
| `mitmTransparent` struct | The primary supervisor for the `mitmproxy` child process. Tracks the current running instance, revision session, generation, and restart channels under a read-write mutex (`mu`). [components/egress/mitmproxy_transparent.go:42-62]() |
| `exitEvent` struct | Carries notifications of child process exit along with the generation tag (`gen`) to differentiate live events and stale signals from killed attempts. [components/egress/mitmproxy_transparent.go:37-40]() |
| `restartCh` (chan exitEvent) | A buffered channel through which child exit events are sent, consumed by watcher loops to decide restarts. [components/egress/mitmproxy_transparent.go:59]() |
| `shutdownCh` (chan struct{}) | A shutdown trigger channel that signals watchers and `OnExit` callbacks to cease blocking operations during termination. [components/egress/mitmproxy_transparent.go:60]() |

The `mitmTransparent` struct exposes key concurrency-safe methods:

- `publishRunning(r *mitmproxy.Running, session revisionProcessSession, gen uint64) bool`: Assigns a new running process and generation under `mu` lock [components/egress/mitmproxy_transparent.go:64-81]().
- `claimForShutdown() (*mitmproxy.Running, revisionProcessSession)`: Atomically marks the supervisor as stopping and claims ownership of the current process and session [components/egress/mitmproxy_transparent.go:83-95]().
- `shutdown(timeout time.Duration)`: Coordinates graceful shutdown by signaling the child and waiting for watcher termination [components/egress/mitmproxy_transparent.go:117-137]().

Sources: [components/egress/mitmproxy_transparent.go:36-137]()

---

## Burst Control & Exponential Backoff

The restart logic employs backoff mechanisms to handle restarts following process failures. Restarts initialize with a short delay and follow generation tags to ensure stale exit events from previously terminated generations do not trigger unintended restart loops.

Sources: [components/egress/mitmproxy_transparent.go:183-197]()

---

## Usage in Egress Sidecar

### 1. Supervising mitmproxy Transparent Mode

The egress sidecar initializes and starts `mitmproxy` in transparent mode via `mitmTransparent`, preparing configuration including listen port and script paths, then running the process with generation tagging [components/egress/mitmproxy_transparent.go:42-62](), [components/egress/mitmproxy_transparent.go:183-197]().

### Egress Supervision to Code Entities

```mermaid
graph LR
    subgraph "Supervisor Lifecycle Space"
        EntryPoint["main()"]
        MitmTrans["mitmTransparent"]
        Publish["publishRunning()"]
        Claim["claimForShutdown()"]
    end

    subgraph "Runtime Process Space"
        Launch["mitmproxy.Launch()"]
        Running["mitmproxy.Running"]
        Shutdown["shutdown()"]
        StopChild["stopChild()"]
    end

    EntryPoint --> MitmTrans
    MitmTrans --> Launch
    Launch --> Running
    Publish --> Running
    Claim --> Shutdown
    Shutdown --> StopChild
```

*Figure 2: Egress Supervisor and Managed Subprocesses architecture bridging supervisor lifecycle controls to runtime process management.*

Sources: [components/egress/mitmproxy_transparent.go:42-137](), [components/egress/pkg/mitmproxy/launch.go:92-116]()

### 2. Coordinated Graceful Shutdown

During shutdown, the supervisor coordinates cleanup of running subprocesses and associated sessions within bounded timeouts, avoiding zombie or orphaned processes [components/egress/mitmproxy_transparent.go:117-137]().

Sources: [components/egress/mitmproxy_transparent.go:117-137]()

---

## Additional Considerations

### Process Group ID (PGID) Management

The supervisor design incorporates process group management to ensure that signals (such as `SIGTERM` or `SIGKILL`) are properly propagated to the entire child process group, preventing orphaned child or grandchild processes during termination cycles [components/egress/mitmproxy_transparent.go:104-116]().

Sources: [components/egress/mitmproxy_transparent.go:104-116]()

### Event System Integration

Egress and internal components build atop this supervisor foundation to hook into event systems for policy mutations, health gating, and telemetry feedback [components/egress/mitmproxy_transparent.go:141-175]().

Sources: [components/egress/mitmproxy_transparent.go:141-175]()

---

# Summary

The internal supervisor architecture in OpenSandbox provides a foundational module responsible for resilient management of critical subprocesses. Through generation tagging, backoff, and synchronized session mutation controls, it enables robust lifecycle management within the egress sidecar and related components.

Sources: [components/egress/mitmproxy_transparent.go:36-197](), [components/egress/pkg/mitmproxy/launch.go:92-116]()

---

# Page: Web Console

# Web Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/bff/app/routes/snapshots.py](console/bff/app/routes/snapshots.py)
- [console/bff/app/shell.py](console/bff/app/shell.py)
- [console/bff/tests/test_shell.py](console/bff/tests/test_shell.py)
- [console/web/src/App.tsx](console/web/src/App.tsx)
- [console/web/src/components/SandboxColoredLogViewer.css](console/web/src/components/SandboxColoredLogViewer.css)
- [console/web/src/components/SandboxColoredLogViewer.tsx](console/web/src/components/SandboxColoredLogViewer.tsx)
- [console/web/src/components/SandboxLogPanel.tsx](console/web/src/components/SandboxLogPanel.tsx)
- [console/web/src/components/SemanticTags.tsx](console/web/src/components/SemanticTags.tsx)
- [console/web/src/components/ShellLink.tsx](console/web/src/components/ShellLink.tsx)
- [console/web/src/layout/AppLayout.tsx](console/web/src/layout/AppLayout.tsx)
- [console/web/src/pages/AdminSandboxesPage.tsx](console/web/src/pages/AdminSandboxesPage.tsx)
- [console/web/src/pages/DiagnosticsPage.tsx](console/web/src/pages/DiagnosticsPage.tsx)
- [console/web/src/pages/LoginPage.tsx](console/web/src/pages/LoginPage.tsx)
- [console/web/src/pages/SandboxCreatePage.tsx](console/web/src/pages/SandboxCreatePage.tsx)
- [console/web/src/pages/SandboxDetailPage.tsx](console/web/src/pages/SandboxDetailPage.tsx)
- [console/web/src/pages/SandboxListPage.tsx](console/web/src/pages/SandboxListPage.tsx)
- [console/web/src/pages/SandboxShellPage.tsx](console/web/src/pages/SandboxShellPage.tsx)
- [console/web/src/pages/SnapshotsPage.tsx](console/web/src/pages/SnapshotsPage.tsx)
- [console/web/src/utils/enrichLogText.ts](console/web/src/utils/enrichLogText.ts)
- [console/web/src/utils/ptyFrames.ts](console/web/src/utils/ptyFrames.ts)
- [console/web/src/utils/semanticTheme.ts](console/web/src/utils/semanticTheme.ts)

</details>



The `console/` subproject provides a web-based management interface for operating sandboxes, viewing diagnostics, managing snapshots, and administering tenants across OpenSandbox deployments [console/web/src/App.tsx:54-74](). It consists of a React single-page application (`console/web/`) and a FastAPI backend-for-frontend (`console/bff/`) [console/web/src/App.tsx:15-34]().

This page serves as a high-level overview of the Web Console architecture and core subsystems. For detailed technical specs, refer to the child pages:
- [Console Frontend (React)](#9.1) — The console/web React app: App/AppLayout routing, SandboxDetailPage, DiagnosticsPage, SnapshotsPage, log viewer components, semantic theming, API client.
- [Console BFF & Deployment](#9.2) — The console/bff FastAPI backend-for-frontend: routes (sandboxes, snapshots, auth), tenant resolution, config/secrets, env example, Kubernetes deployment manifests, console CI workflow.

Sources: [console/web/src/App.tsx:15-74]()

## Architecture Overview

The Web Console operates as a layered client-server system. The React browser client utilizes Ant Design components and `react-router-dom` to render views [console/web/src/App.tsx:15-30](). It issues asynchronous HTTP requests via client modules in `console/web/src/api/client.ts`.

The FastAPI backend-for-frontend (BFF) authenticates users, resolves tenancy via configuration, and proxies calls down to core lifecycle APIs [console/bff/app/shell.py:47-70](). Admin routes handle cross-tenant aggregation and runtime statistics, while tenant routes isolate operations to specific namespaces and credentials.

Diagram: Web Console System Architecture
```mermaid
graph TD
    User["BrowserUser"] -->|"HTTP/S"| ReactApp["ReactApp (console/web/src/App.tsx)"]
    ReactApp -->|"API Client"| ApiClient["WebApiClient (console/web/src/api/client.ts)"]
    ApiClient -->|"REST /api/*"| FastAPI_BFF["FastAPI_BFF (console/bff/app/shell.py)"]
    
    subgraph FastAPI BFF Layer
        FastAPI_BFF --> ShellRouter["shell.py proxy"]
        FastAPI_BFF --> LifecycleClient["LifecycleClient (console/bff/app/lifecycle.py)"]
    end

    LifecycleClient -->|"Lifecycle API"| OpenSandboxServer["OpenSandbox Server Core"]

    subgraph React Frontend Layer
        ReactApp --> AppLayout["AppLayout (console/web/src/layout/AppLayout.tsx)"]
        AppLayout --> SandboxDetailPage["SandboxDetailPage (console/web/src/pages/SandboxDetailPage.tsx)"]
        AppLayout --> DiagnosticsPage["DiagnosticsPage (console/web/src/pages/DiagnosticsPage.tsx)"]
    end
```
Sources: [console/web/src/App.tsx:15-30](), [console/bff/app/shell.py:47-70](), [console/web/src/layout/AppLayout.tsx:40-73]()

## Frontend-to-Backend Operations Mapping

To bridge natural user workflows to codebase entities, the console maps UI actions to specific client API objects and backend route handlers. For example, administrative sandbox lists leverage `adminApi.sandboxes()` which map to backend administrative route handlers, while PTY terminal sessions bridge browser WebSockets to execd via `connect_execd` and `bridge_pty` [console/bff/app/shell.py:110-188]().

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph LR
    UI_Action["UI Sandbox List View"] --> Client_Method["adminApi.sandboxes() (console/web/src/pages/AdminSandboxesPage.tsx)"]
    Client_Method --> BFF_Route["admin_list_sandboxes() (console/bff/app/routes/admin.py)"]
    BFF_Route --> Runtime_Helper["aggregate_runtime_stats() (console/bff/app/runtime.py)"]
    
    Shell_Action["UI Terminal Shell"] --> Shell_Client["SandboxShellPage (console/web/src/pages/SandboxShellPage.tsx)"]
    Shell_Client --> Shell_BFF["bridge_pty() (console/bff/app/shell.py)"]
    Shell_BFF --> Execd_Socket["connect_execd() (console/bff/app/shell.py)"]
```
Sources: [console/bff/app/shell.py:110-188](), [console/web/src/pages/AdminSandboxesPage.tsx:29-63](), [console/web/src/pages/SandboxShellPage.tsx:42-145]()

## Console Frontend (React)

The frontend application (`console/web/`) is structured around modular React components and pages wrapped by `AuthProvider` and `ConfigProvider` [console/web/src/App.tsx:61-66](). The router layout (`AppLayout`) renders global navigation items depending on user roles, supporting administrative views like global sandbox lists, pool controllers, and tenant-scoped workspaces [console/web/src/layout/AppLayout.tsx:40-73]().

Key frontend pages include `SandboxDetailPage` for inspecting instance states and performing lifecycle actions [console/web/src/pages/SandboxDetailPage.tsx:27-66](), `DiagnosticsPage` and `SandboxLogPanel` for log inspection [console/web/src/pages/DiagnosticsPage.tsx:26-102](), [console/web/src/components/SandboxLogPanel.tsx:33-74](), and `SandboxShellPage` for interactive terminal sessions [console/web/src/pages/SandboxShellPage.tsx:42-145](). 

For detailed information on routing, component hierarchies, state management, and semantic tags, see [Console Frontend (React)](#9.1).

Sources: [console/web/src/App.tsx:61-66](), [console/web/src/layout/AppLayout.tsx:40-73](), [console/web/src/pages/SandboxDetailPage.tsx:27-66](), [console/web/src/pages/DiagnosticsPage.tsx:26-102](), [console/web/src/components/SandboxLogPanel.tsx:33-74](), [console/web/src/pages/SandboxShellPage.tsx:42-145]()

## Console BFF & Deployment

The Backend-for-Frontend (BFF) (`console/bff/`) handles secure communication between the browser console and the core control plane. It implements session cookies, tenant configuration loaders, and robust error translation for upstream network timeouts or gateway errors [console/bff/app/shell.py:40-54]().

The BFF exposes specialized routers such as `shell.py` for bridging browser WebSockets to execd PTY sessions [console/bff/app/shell.py:173-188](), along with admin routers capable of paging across multiple tenants to build unified cluster views and aggregate runtime statistics. It also manages proxying and authentication headers for downstream lifecycle requests [console/bff/app/shell.py:95-108]().

For detailed information on BFF routes, tenant configuration schemas (`tenants.toml`), environment variables, and Kubernetes deployment manifests, see [Console BFF & Deployment](#9.2).

Sources: [console/bff/app/shell.py:40-188]()

---

# Page: Console Frontend (React)

# Console Frontend (React)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/bff/app/routes/snapshots.py](console/bff/app/routes/snapshots.py)
- [console/web/src/App.tsx](console/web/src/App.tsx)
- [console/web/src/components/SandboxColoredLogViewer.css](console/web/src/components/SandboxColoredLogViewer.css)
- [console/web/src/components/SandboxColoredLogViewer.tsx](console/web/src/components/SandboxColoredLogViewer.tsx)
- [console/web/src/components/SandboxLogPanel.tsx](console/web/src/components/SandboxLogPanel.tsx)
- [console/web/src/components/SemanticTags.tsx](console/web/src/components/SemanticTags.tsx)
- [console/web/src/layout/AppLayout.tsx](console/web/src/layout/AppLayout.tsx)
- [console/web/src/pages/DiagnosticsPage.tsx](console/web/src/pages/DiagnosticsPage.tsx)
- [console/web/src/pages/LoginPage.tsx](console/web/src/pages/LoginPage.tsx)
- [console/web/src/pages/SandboxCreatePage.tsx](console/web/src/pages/SandboxCreatePage.tsx)
- [console/web/src/pages/SandboxDetailPage.tsx](console/web/src/pages/SandboxDetailPage.tsx)
- [console/web/src/pages/SnapshotsPage.tsx](console/web/src/pages/SnapshotsPage.tsx)
- [console/web/src/utils/enrichLogText.ts](console/web/src/utils/enrichLogText.ts)
- [console/web/src/utils/semanticTheme.ts](console/web/src/utils/semanticTheme.ts)

</details>



## Purpose and Scope

This page details the React-based web frontend for the OpenSandbox console, located in the `console/web` directory. It covers the application's architecture, including routing, layout management, core operational views (`SandboxDetailPage`, `DiagnosticsPage`, `SnapshotsPage`, `AdminSandboxesPage`, `PoolsPage`, `OverviewPage`), log viewer components with syntax enrichment, semantic theming, and communication with the Backend-for-Frontend (BFF).

Sources:
- [console/web/src/App.tsx:1-109]()
- [console/web/src/layout/AppLayout.tsx:1-123]()

---

## Application Structure and Routing

The console frontend is a single-page application built using React and `react-router-dom`. The main entry point `App.tsx` configures global providers, including an Ant Design `ConfigProvider` [console/web/src/App.tsx:63]() with custom theme tokens and localization (`zhCN`), wrapped around `BrowserRouter` [console/web/src/App.tsx:64]() and authentication boundary components.

### Routing Configuration

Protected routes are guarded by `RequireAuth` and `RequireAdmin` wrappers provided by `AuthContext.tsx`. The routing map includes:
- `/login`: User authentication view (`LoginPage`) [console/web/src/App.tsx:67]().
- `/`: Overview dashboard (`OverviewPage`) [console/web/src/App.tsx:75]().
- `/sandboxes`: Tenant-scoped sandbox list (`SandboxListPage`) [console/web/src/App.tsx:76]().
- `/sandboxes/new`: Sandbox creation form (`SandboxCreatePage`) [console/web/src/App.tsx:77]().
- `/sandboxes/:id/shell`: Interactive terminal shell view (`SandboxShellPage`) [console/web/src/App.tsx:78]().
- `/sandboxes/:id`: Individual sandbox inspection and control (`SandboxDetailPage`) [console/web/src/App.tsx:79]().
- `/admin/sandboxes`: Global cross-tenant sandbox list for administrators (`AdminSandboxesPage`) [console/web/src/App.tsx:81-87]().
- `/snapshots`: Snapshot management (`SnapshotsPage`) [console/web/src/App.tsx:88]().
- `/pools`: Global runtime pool inspection and configuration (`PoolsPage`) [console/web/src/App.tsx:90-96]().
- `/diagnostics`: Diagnostics and log lookup view (`DiagnosticsPage`) [console/web/src/App.tsx:97]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      Overview["Overview Dashboard"]
      SandboxList["Sandbox List"]
      SandboxDetail["Sandbox Detail & Control"]
      AdminGlobal["Global Admin Sandbox View"]
      PoolMgmt["Pool Management"]
      DiagnosticsView["Diagnostics View"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      AppRoute["App.tsx: Routes"]
      OverviewRoute["OverviewPage.tsx"]
      SandboxListRoute["SandboxListPage.tsx"]
      SandboxDetailRoute["SandboxDetailPage.tsx"]
      AdminSandboxesRoute["AdminSandboxesPage.tsx"]
      PoolsPageRoute["PoolsPage.tsx"]
      DiagnosticsPageRoute["DiagnosticsPage.tsx"]
    end

    Overview --> AppRoute
    SandboxList --> AppRoute
    SandboxDetail --> AppRoute
    AdminGlobal --> AppRoute
    PoolMgmt --> AppRoute
    DiagnosticsView --> AppRoute

    AppRoute --> OverviewRoute
    AppRoute --> SandboxListRoute
    AppRoute --> SandboxDetailRoute
    AppRoute --> AdminSandboxesRoute
    AppRoute --> PoolsPageRoute
    AppRoute --> DiagnosticsPageRoute
```
**Figure 1: Natural Language to Code Entity Mapping for Console Routing**

Sources:
- [console/web/src/App.tsx:61-109]()

### AppLayout

The `AppLayout` component provides the standard shell structure containing a responsive sidebar (`Sider`) [console/web/src/layout/AppLayout.tsx:79]() and a header [console/web/src/layout/AppLayout.tsx:100]() with tenant/namespace badges and logout functionality. Sidebar menu items are dynamically filtered depending on whether the authenticated session holds an `admin` role or a standard `tenant` role [console/web/src/layout/AppLayout.tsx:45-73]().

Sources:
- [console/web/src/layout/AppLayout.tsx:40-123]()

---

## Core Pages

### SandboxDetailPage

The `SandboxDetailPage` component renders comprehensive information for an individual sandbox [console/web/src/pages/SandboxDetailPage.tsx:27-191](). It supports both tenant-scoped queries and admin-proxy queries via URL search parameters (`?tenant=...`) [console/web/src/pages/SandboxDetailPage.tsx:32-66]().

Key interactive sections include:
- Lifecycle state badges (`SandboxStateTag`).
- Expiration tracking and renewal modals [console/web/src/pages/SandboxDetailPage.tsx:113-129]().
- Pause and resume triggers [console/web/src/pages/SandboxDetailPage.tsx:131-144]().
- Network port endpoint inspection [console/web/src/pages/SandboxDetailPage.tsx:146-157]().
- Log viewer tabs integrated with runtime diagnostic scopes.

Sources:
- [console/web/src/pages/SandboxDetailPage.tsx:27-191]()

### DiagnosticsPage

The `DiagnosticsPage` component enables searching and reviewing system diagnostics and log outputs across sandboxes [console/web/src/pages/DiagnosticsPage.tsx:26-182](). Administrators can scope diagnostics by target tenant and sandbox identifier, querying the BFF's diagnostic log and event endpoints [console/web/src/pages/DiagnosticsPage.tsx:72-102]().

Sources:
- [console/web/src/pages/DiagnosticsPage.tsx:26-182]()

### SnapshotsPage

The `SnapshotsPage` component provides a tabular view of sandbox snapshots [console/web/src/pages/SnapshotsPage.tsx:29-194](). It includes modals for triggering snapshot creation from running sandboxes [console/web/src/pages/SnapshotsPage.tsx:110-127](), deleting obsolete snapshots [console/web/src/pages/SnapshotsPage.tsx:90-108](), and filtering by tenant in admin mode.

Sources:
- [console/web/src/pages/SnapshotsPage.tsx:29-194]()

### SandboxCreatePage

The `SandboxCreatePage` component provides a form interface for provisioning new sandboxes with custom image URIs, entrypoints, resource limits (CPU/memory), timeout settings, environment variables, and metadata dictionary inputs [console/web/src/pages/SandboxCreatePage.tsx:25-162]().

Sources:
- [console/web/src/pages/SandboxCreatePage.tsx:25-162]()

---

## Log Viewer & Enrichment Components

The console features specialized components for log rendering and formatting:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      RawLogStream["Raw Sandbox Log Stream"]
      EnrichedDisplay["ANSI-Colored Log Viewer"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      Panel["SandboxLogPanel.tsx"]
      Viewer["SandboxColoredLogViewer.tsx"]
      Enricher["enrichLogText.ts"]
    end

    RawLogStream --> Panel
    Panel --> Viewer
    Viewer --> Enricher
    Enricher --> EnrichedDisplay
```
**Figure 2: Log Viewer Architecture**

- **`SandboxLogPanel`**: Manages scope selection (`container`, `runtime`), polling/auto-refresh intervals (`10s`), and large log fallback options [console/web/src/components/SandboxLogPanel.tsx:33-146]().
- **`SandboxColoredLogViewer`**: Wraps React log view libraries (`@melloware/react-logviewer`) to display text with search and line selection capabilities [console/web/src/components/SandboxColoredLogViewer.tsx:36-64]().
- **`enrichLogTextForDisplay`**: Preprocesses raw log strings to sanitize conflicting ANSI sequences, parse JSON structured logs, colorize log levels (`ERROR`, `WARN`, `INFO`), dim timestamps, and highlight Unix file paths and OpenSandbox keywords [console/web/src/utils/enrichLogText.ts:16-120]().

Sources:
- [console/web/src/components/SandboxLogPanel.tsx:33-146]()
- [console/web/src/components/SandboxColoredLogViewer.tsx:36-64]()
- [console/web/src/utils/enrichLogText.ts:16-120]()

---

## Semantic Theming and Styling

The frontend maintains visual consistency through Ant Design tokens and semantic color mappings defined in `console/web/src/App.tsx` and `console/web/src/utils/semanticTheme.ts`:

- **Theme Tokens (`consoleTheme`)**: Sets global border radius (`8px`), primary blue brand color (`#1677ff`), base font sizes (`14px`), and custom padding rules for tables, cards, and menus [console/web/src/App.tsx:35-59]().
- **State Tags**: Maps sandbox states (`Running`, `Paused`, `Failed`, `Terminated`, etc.) to Ant Design semantic status colors via `sandboxStateTagColor()` [console/web/src/utils/semanticTheme.ts:50-78]().
- **Tenant Tags**: Generates deterministic color assignments for tenant badges across multi-tenant administrative lists via `tenantTagColor()` [console/web/src/utils/semanticTheme.ts:44-48]().
- **Log Level ANSI**: Maps log severity levels (including Zap and Python single-letter log records) to ANSI escape foreground colors via `logLevelAnsi()` [console/web/src/utils/semanticTheme.ts:81-99]().

Sources:
- [console/web/src/App.tsx:35-59]()
- [console/web/src/utils/semanticTheme.ts:19-99]()

---

# Page: Console BFF & Deployment

# Console BFF & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/bff/app/shell.py](console/bff/app/shell.py)
- [console/bff/tests/test_shell.py](console/bff/tests/test_shell.py)
- [console/web/src/components/ShellLink.tsx](console/web/src/components/ShellLink.tsx)
- [console/web/src/pages/AdminSandboxesPage.tsx](console/web/src/pages/AdminSandboxesPage.tsx)
- [console/web/src/pages/SandboxListPage.tsx](console/web/src/pages/SandboxListPage.tsx)
- [console/web/src/pages/SandboxShellPage.tsx](console/web/src/pages/SandboxShellPage.tsx)
- [console/web/src/utils/ptyFrames.ts](console/web/src/utils/ptyFrames.ts)

</details>



This page details the Console Backend-for-Frontend (BFF) service, a FastAPI application (`console/bff/`) that acts as a secure and opinionated intermediary between the React-based web console (`console/web/`) and the core OpenSandbox server. It covers the BFF's internal architecture, configuration (`Settings`), tenant resolution, PTY shell bridging, authentication flows, Kubernetes deployment manifests, and its continuous integration workflow.

Sources:
- [console/bff/app/shell.py]()
- [console/bff/tests/test_shell.py]()
- [console/web/src/pages/AdminSandboxesPage.tsx]()
- [console/web/src/pages/SandboxShellPage.tsx]()

---

## 1. FastAPI Backend-for-Frontend (BFF) Architecture

The Console BFF is built using FastAPI (`app.main.py`), utilizing a lifespan context manager (`lifespan`) to validate configurations and bind an HTTP client instance (`bind_http_client`) via `httpx.AsyncClient` [console/bff/app/main.py:28-49](). It mounts a sub-application under `/api` that includes routers for authentication (`auth.router`), sandboxes (`sandboxes.router`), shell streaming (`shell.router`), snapshots (`snapshots.router`), pools (`pools.router`), and administration (`admin.router`) [console/bff/app/main.py:74-81]().

The React frontend communicates exclusively with the BFF through an API client (`console/web/src/api/client.ts`) that manages cookie-credentials (`credentials: 'include'`) and standardizes error extraction (`ApiError`) [console/web/src/api/client.ts:33-112]().

Diagram: BFF Routing and Client Integration Architecture
```mermaid
graph TD
    subgraph "CodeEntitySpace_Frontend"
        FE_Client["client.ts:apiRequest"]
        FE_Auth["client.ts:authApi"]
        FE_Sandbox["client.ts:sandboxApi"]
        FE_Admin["client.ts:adminApi"]
    end

    subgraph "CodeEntitySpace_BFF"
        BFF_Main["main.py:app"]
        BFF_Auth["auth.py:router"]
        BFF_Sandboxes["sandboxes.py:router"]
        BFF_Shell["shell.py:router"]
        BFF_Admin["admin.py:router"]
        BFF_Settings["config.py:Settings"]
    end

    subgraph "CodeEntitySpace_Upstream"
        OS_LifecycleClient["lifecycle.py:LifecycleClient"]
        OS_Server["opensandbox-server"]
    end

    FE_Client -- "HTTP /api/*" --> BFF_Main
    FE_Auth -- "POST /api/auth/*" --> BFF_Auth
    FE_Sandbox -- "HTTP /api/sandboxes/*" --> BFF_Sandboxes
    FE_Admin -- "HTTP /api/admin/*" --> BFF_Admin
    BFF_Main -- "Validates via" --> BFF_Settings
    BFF_Sandboxes -- "Proxies via" --> OS_LifecycleClient
    BFF_Admin -- "Aggregates via" --> OS_LifecycleClient
    OS_LifecycleClient -- "Requests /v1/*" --> OS_Server
```
Sources:
- [console/bff/app/main.py:28-81]()
- [console/bff/app/config.py:20-68]()
- [console/web/src/api/client.ts:33-195]()

---

## 2. Configuration, Secrets & Environment

Configuration is managed via Pydantic's `BaseSettings` in `console/bff/app/config.py`, which reads from environment variables and `.env` files [console/bff/app/config.py:17-21]().

### 2.1. `Settings` Schema and Validation

The `Settings` class defines core parameters including `lifecycle_api_base`, `tenants_toml_path`, `bff_session_secret`, and `bff_admin_token` [console/bff/app/config.py:20-36](). A custom property validator (`cors_origins_list`) rejects wildcard CORS configurations (`*`) when credentials and session cookies are enabled [console/bff/app/config.py:58-67]().

| Variable | Required | Default | Description |
|---|---|---|---|
| `LIFECYCLE_API_BASE` | yes | `http://127.0.0.1:8090/v1` | Root URL for the OpenSandbox server lifecycle API |
| `TENANTS_TOML_PATH` | yes | *none* | Path to the `tenants.toml` configuration file |
| `BFF_SESSION_SECRET` | yes | *none* | Session cookie signing secret (at least 32 characters) |
| `BFF_ADMIN_TOKEN` | yes | *none* | Admin login token; never exposed in the frontend bundle |
| `BFF_COOKIE_SECURE` | no | `false` | Sets secure flag on session cookies (enable behind HTTPS) |
| `BFF_CORS_ORIGINS` | no | `http://localhost:5173` | Comma-separated list of allowed SPA origins |
| `BFF_SHELL_ENDPOINT_MODE`| no | `server` | PTY shell mode: `server` (lifecycle proxy) or `gateway` (public ingress) |

Sources:
- [console/bff/app/config.py:20-68]()
- [console/docs/02-bff-config-and-secrets.md:3-37]()

---

## 3. Authentication, Tenants & API Routing

Tenant context and authorization are handled differently than in the core `opensandbox-server`. The BFF relies on local parsing of `tenants.toml` via `load_tenants` [console/bff/app/tenants.py]().

### 3.1. Authentication Routes & Session Management

The `auth.router` (`console/bff/app/routes/auth.py`) implements login endpoints for tenants (using API keys mapped in `tenants.toml`) and administrators (using `BFF_ADMIN_TOKEN`). Successful authentication sets an encrypted session cookie (`opensandbox_console_session`) [console/bff/app/config.py:34]().

### 3.2. Admin Cross-Tenant Aggregation

The `admin.router` (`console/bff/app/routes/admin.py`) provides administrative routes such as `admin_list_tenants` and `admin_list_sandboxes` [console/bff/app/admin.py:121-137](). When listing sandboxes globally, the BFF fans out requests concurrently across all configured tenants using `asyncio.gather`, aggregates the items, and attaches runtime summaries (`attach_runtime_summary`) [console/bff/app/admin.py:104-182]().

Diagram: Admin Cross-Tenant Fan-Out and Aggregation Flow
```mermaid
graph TD
    subgraph "CodeEntitySpace_AdminRouter"
        Admin_List["admin.py:admin_list_sandboxes"]
        Admin_Selected["admin.py:_selected_tenants"]
        Admin_Fetch["admin.py:fetch_one"]
        Admin_Enrich["admin.py:_enrich_items"]
    end

    subgraph "CodeEntitySpace_UpstreamClient"
        LC_Client["lifecycle.py:LifecycleClient"]
    end

    Admin_List -- "Resolves tenants" --> Admin_Selected
    Admin_Selected -- "Iterates tenants" --> Admin_Fetch
    Admin_Fetch -- "Calls client.request()" --> LC_Client
    Admin_Fetch -- "Receives items" --> Admin_Enrich
    Admin_Enrich -- "Attaches runtime summary" --> Admin_List
```
Sources:
- [console/bff/app/routes/admin.py:121-182]()
- [console/bff/app/routes/auth.py]()
- [console/bff/app/tenants.py]()

---

## 4. PTY Shell Bridging

Interactive terminal access to a sandbox is managed by `console/bff/app/shell.py`. This module bridges a browser WebSocket connection directly to an instance of `execd` running inside the sandbox container or microVM [console/bff/app/shell.py:15]().

### 4.1. Shell Endpoints and Modes

The shell router supports two endpoint modes governed by `shell_endpoint_mode` [console/bff/app/shell.py:47-54]():
1.  **`server` (default)**: Dials the lifecycle proxy endpoint (`{lifecycle_api_base}/sandboxes/{sandbox_id}/proxy/44772`) via `server_proxy_endpoint` and includes the tenant API key in the `OPEN-SANDBOX-API-KEY` header through `execd_request_headers` [console/bff/app/shell.py:57-59, 105-106]().
2.  **`gateway`**: Dials the public ingress endpoint obtained from the sandbox metadata [console/bff/app/shell.py:47-54]().

### 4.2. PTY Session Lifecycle and Frontend Terminal

When a client connects to the shell WebSocket via `SandboxShellPage.tsx` [console/web/src/pages/SandboxShellPage.tsx:72](), the BFF executes the following sequence:
1.  Calls `create_pty_session` via HTTP POST to `* /pty` on the execd http base to allocate a pseudoterminal session ID [console/bff/app/shell.py:122-132]().
2.  Constructs the corresponding WebSocket URL (`execd_ws_url`) and establishes an upstream connection using the `websockets` library via `connect_execd` [console/bff/app/shell.py:81-89, 110-119]().
3.  Invokes `bridge_pty` to multiplex bidirectional I/O between the browser WebSocket and the execd PTY WebSocket [console/bff/app/shell.py:173]().
4.  Ensures cleanup by calling `delete_pty_session` upon disconnection [console/bff/app/shell.py:135-142]().
5.  Decodes incoming binary chunks using `decodePtyOutput` and encodes stdin inputs using `encodeStdin` [console/web/src/utils/ptyFrames.ts:23-40]().

Diagram: PTY Shell Bridging and WebSocket Multiplexing
```mermaid
graph TD
    subgraph "CodeEntitySpace_ShellBridge"
        Browser_WS["shell.py:WebSocket /shell/ws"]
        Create_PTY["shell.py:create_pty_session"]
        Connect_Execd["shell.py:connect_execd"]
        Bridge_Loop["shell.py:bridge_pty"]
        Delete_PTY["shell.py:delete_pty_session"]
    end

    Browser_WS -- "1. Request PTY" --> Create_PTY
    Create_PTY -- "2. POST /pty" --> Execd_Daemon["execd HTTP API"]
    Execd_Daemon -- "Returns session_id" --> Create_PTY
    Create_PTY -- "3. Open WebSocket" --> Connect_Execd
    Connect_Execd -- "4. Multiplex I/O" --> Bridge_Loop
    Bridge_Loop -- "5. On close/disconnect" --> Delete_PTY
```
Sources:
- [console/bff/app/shell.py:57-143, 173-188]()
- [console/bff/tests/test_shell.py:44-66]()
- [console/web/src/pages/SandboxShellPage.tsx:72-126]()
- [console/web/src/utils/ptyFrames.ts:23-40]()

---

## 5. Kubernetes Deployment Manifests

The Console BFF and frontend are packaged for cluster deployment using Kubernetes manifests located under `console/k8s/`.

### 5.1. Deployment Topology

The deployment architecture binds the BFF container to an internal service, mounts `tenants.toml` from a shared ConfigMap, and retrieves secrets from a Kubernetes Secret object.

Diagram: Kubernetes BFF Deployment Topology
```mermaid
graph TD
    subgraph "CodeEntitySpace_Kubernetes"
        K8s_Deployment["Deployment: opensandbox-console-bff"]
        K8s_Service["Service: opensandbox-console-bff"]
        K8s_ConfigMap["ConfigMap: opensandbox-tenants"]
        K8s_Secret["Secret: opensandbox-console-bff"]
    end

    subgraph "CodeEntitySpace_Server"
        OS_Server_Svc["Service: opensandbox-server"]
    end

    K8s_Deployment -- "Mounts tenants.toml" --> K8s_ConfigMap
    K8s_Deployment -- "Loads credentials" --> K8s_Secret
    K8s_Deployment -- "Exposes port 8091" --> K8s_Service
    K8s_Deployment -- "Connects to LIFECYCLE_API_BASE" --> OS_Server_Svc
```
Sources:
- [console/k8s/README.md]()
- [console/docs/02-bff-config-and-secrets.md:38-48]()

---

## 6. Console CI Workflow

Automated testing and verification of the web console and BFF are defined in `.github/workflows/console-test.yml`. The workflow executes two parallel tracks:
1.  **Web Build Job**: Checks out `console/web`, sets up Node.js 20, runs `npm ci` and `npm run build`.
2.  **BFF Compile & Test Job**: Checks out `console/bff`, sets up Python 3.12, installs dependencies via `requirements.txt`, runs `python -m compileall app`, validates module imports, and executes the unit test suite (`pytest` / `unittest`) including `test_shell.py` [console/bff/tests/test_shell.py:44-121]().

Sources:
- [.github/workflows/console-test.yml]()
- [console/bff/tests/test_shell.py:44-121]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/deployment/ack.md](docs/deployment/ack.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [docs/guides/multi-tenancy.md](docs/guides/multi-tenancy.md)
- [docs/public/images/osep-0019-node-agent-architecture.svg](docs/public/images/osep-0019-node-agent-architecture.svg)
- [examples/README.md](examples/README.md)
- [examples/kimi-cli/README.md](examples/kimi-cli/README.md)
- [examples/kimi-cli/main.py](examples/kimi-cli/main.py)
- [examples/qwen-code/README.md](examples/qwen-code/README.md)
- [examples/qwen-code/main.py](examples/qwen-code/main.py)
- [manifests/examples/sandboxpool-fast-sandbox.yaml](manifests/examples/sandboxpool-fast-sandbox.yaml)
- [oseps/0006-developer-console.md](oseps/0006-developer-console.md)
- [oseps/0015-pod-snapshot.md](oseps/0015-pod-snapshot.md)
- [oseps/0017-resilient-sdk-transport.md](oseps/0017-resilient-sdk-transport.md)
- [oseps/0019-node-agent-sandbox-collection.md](oseps/0019-node-agent-sandbox-collection.md)
- [oseps/0021-scalable-asynchronous-client-side-pool-warmup.md](oseps/0021-scalable-asynchronous-client-side-pool-warmup.md)
- [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md](oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md)
- [oseps/CONTRIBUTING.md](oseps/CONTRIBUTING.md)
- [oseps/README.md](oseps/README.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs)
- [sdks/sandbox/javascript/src/api/lifecycle.ts](sdks/sandbox/javascript/src/api/lifecycle.ts)
- [sdks/sandbox/javascript/src/models/sandboxes.ts](sdks/sandbox/javascript/src/models/sandboxes.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt)
- [sdks/sandbox/python/src/opensandbox/models/sandboxes.py](sdks/sandbox/python/src/opensandbox/models/sandboxes.py)
- [server/opensandbox_server/api/schema.py](server/opensandbox_server/api/schema.py)
- [server/tests/test_schema.py](server/tests/test_schema.py)
- [specs/sandbox-lifecycle.yml](specs/sandbox-lifecycle.yml)

</details>



This page defines technical terms, domain concepts, and jargon specific to the OpenSandbox codebase. It is intended for onboarding engineers to bridge the gap between architectural concepts and their concrete implementations across the server, SDKs, and data plane components.

---

## Core Domain Concepts

### Sandbox
The fundamental unit of isolation in OpenSandbox. A sandbox is a containerized environment, either a Docker container or a Kubernetes Pod, where untrusted code or agent tasks execute. It follows a strictly defined lifecycle with states such as `Pending`, `Running`, `Pausing`, `Paused`, `Resuming`, `Stopping`, `Terminated`, and `Failed`.

- **Implementation**: Sandbox lifecycle and configuration are modeled via Pydantic schemas in the lifecycle API router and API schema models [server/opensandbox_server/api/schema.py:182-192]().
- **Lifecycle API**: REST endpoints under `/sandboxes` provide CRUD operations, filtering, snapshots, pause/resume control, and metadata updates [specs/sandbox-lifecycle.yml:1-23]().
- **Service Interface**: The `SandboxService` interface manages sandbox lifecycle management, backend runtime interaction, and state transitions [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt:24-30]().

Sources:
* [server/opensandbox_server/api/schema.py:182-192]()
* [specs/sandbox-lifecycle.yml:1-23]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt:24-30]()

### Windows Sandbox
A sandbox configuration variant targeting Windows workloads. Supports provisioning from Windows container images and exposes access endpoints such as RDP or VNC.

- **Implementation**: Specified via `PlatformSpec` with OS and architecture fields to indicate Windows environments [server/opensandbox_server/api/schema.py:88-100](). The `os` field can be set to `windows` [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:131-131]().

Sources:
* [server/opensandbox_server/api/schema.py:88-100]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:131-131]()

### execd (Execution Daemon)
A Go-based daemon running inside each sandbox. In line with **OSEP-0018**, `execd` runs as the sandbox init process (PID 1), providing process management, signal forwarding, and the data plane API for command execution, filesystem access, and language-specific code interpreter integrations.

- **Code Location**: Source code lives in `components/execd/` [README.md:26-30]().
- **Bootstrap**: A bootstrap shell script (`bootstrap.sh`) sets up `execd` environment, injects certificate authorities for TLS interception, and ensures proper initialization [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/ExecdModels.kt:10-10]().
- **Isolation**: Supports bubblewrap-based isolated session execution, allowing fine-grained per-command isolation inside the sandbox (see Isolation Sessions).
- **Role as Sandbox Init**: As PID 1, it cleans up zombie processes and forwards signals properly [oseps/README.md:26-26]().

Sources:
* [README.md:26-30]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/ExecdModels.kt:10-10]()
* [oseps/README.md:26-26]()

### Egress Sidecar
A sidecar container or process running within the sandbox's network namespace to enforce network egress policies. It supports DNS proxying and nftables-based filtering to control outbound requests.

- **Code Location**: Implemented in `components/egress/` [README.md:38-38]().
- **Policy Enforcement**: Configured via environment variables and JSON policy payloads passed at pod/container startup [server/opensandbox_server/api/schema.py:191-192](). The `NetworkPolicy` schema defines the structure of these policies [server/opensandbox_server/api/schema.py:191-192]().
- **Credential Vault Integration**: Supports transparent MITM proxying for credential-bound TLS interception, facilitating secure use of secrets without exposing them inside sandboxes [oseps/README.md:31-31]().

Sources:
* [README.md:38-38]()
* [server/opensandbox_server/api/schema.py:191-192]()
* [oseps/README.md:31-31]()

### BatchSandbox
A Kubernetes Custom Resource Definition (CRD) and associated controller for managing batch workloads. A `BatchSandbox` represents a batch-run sandbox managed at the cluster level, supporting features like task scheduling, lifecycle reconciliation, and status updates.

- **Kubernetes CRD & Controller**: Managed by the BatchSandbox controller reconciliation loop [README.md:40-40]().
- **Primary Use**: Ideal for large-scale execution jobs on Kubernetes clusters [specs/sandbox-lifecycle.yml:1-10]().

Sources:
* [README.md:40-40]()
* [specs/sandbox-lifecycle.yml:1-10]()

### Pool
A resource pool of pre-warmed sandbox instances designed to reduce sandbox allocation latency.

- **Kubernetes Backend**: Represented as a `Pool` CRD managed by the pool controller, which maintains pre-warmed Pods ready for allocation [README.md:40-40]().
- **Client SDK**: On the client side, a pool abstraction manages lifecycle and warmup asynchronously, balancing concurrency and resource usage [oseps/README.md:13-29]().
- **Strategies**: The pool supports allocation algorithms, prewarming, and capacity metrics [README.md:36-40]().

Sources:
* [README.md:36-40]()
* [oseps/README.md:13-29]()

### Fleets / Fastlet
An architecture supporting high-performance sandbox runtimes with the Fast Sandbox (Fsb) microVMs and supporting components called Fastlets.

- **Fast Sandbox Runtime**: Uses Firecracker microVMs to achieve low startup latency and fast pause/resume of sandboxes with snapshotting [README.md:36-36]().
- **Fleets**: Collections of Fastlets (fast sandbox worker nodes) that can be centrally managed and scheduled for high-density sandbox placement and scaling [README.md:36-36]().

Sources:
* [README.md:36-36]()

### OSEP (OpenSandbox Enhancement Proposal)
A formalized design proposal mechanism defining major new features or platform architecture changes.

- **Management**: OSEPs are authored as markdown files under `oseps/` [oseps/README.md:1-32]().
- **Examples**: OSEPs cover architecture changes like Credential Vault, Fast Sandbox Runtime, lifecycle hooks, and secure access [oseps/README.md:1-32]().
- **Process**: Detailed in [oseps/CONTRIBUTING.md:1-1]().

Sources:
* [oseps/README.md:1-32]()
* [oseps/CONTRIBUTING.md:1-1]()

### Credential Vault
A secure delegation layer that enables sandboxes to use external credentials for outbound requests without exposing secrets within the sandbox process environment or files.

- **Mechanism**: Injects credential-bound TLS certificates, enabling transparent TLS interception via `mitmproxy` in the egress sidecar [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:100-100]().
- **API Spec**: Exposed via REST endpoints under `/sandboxes/{sandboxId}/credential-vault` [sdks/sandbox/javascript/src/api/lifecycle.ts:76-135]().

Sources:
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:100-100]()
* [sdks/sandbox/javascript/src/api/lifecycle.ts:76-135]()

### Secure Access
Mechanism introduced to secure sandbox ingress and endpoint access.

- **Features**: Uses signed tokens and metadata to verify inbound requests to sandbox endpoints, preventing unauthorized proxy traversal. The `OpenSandbox-Secure-Access` header and associated metadata keys are used for this purpose [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:300-300]().
- **Configuration**: Enabled via flags in sandbox lifecycle configurations and enforced in the ingress gateway proxy [oseps/README.md:19-19]().

Sources:
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:300-300]()
* [oseps/README.md:19-19]()

### Isolation Session
An isolated execution context inside a sandbox for running commands or scripts with separate namespaces, working directories, or environment variables.

- **Implementation**: Supported by `execd` using bubblewrap isolation; helps enforce security hardening by creating runtime "bubbles" per execution session [oseps/README.md:21-21]().
- **API**: Exposed via the Isolated Execution API [oseps/README.md:21-21]().

Sources:
* [oseps/README.md:21-21]()

### QEMU VMState Snapshot
A snapshot format supporting pause and resume operations for sandboxes with QEMU virtual machines.

- **Context**: Used primarily in the Fast Sandbox (Fsb) implementation to persist live VM state, beyond standard container filesystem snapshots [oseps/README.md:15-16]().
- **Integration**: Snapshot lifecycle is orchestrated by the snapshot service and Kubernetes controller [oseps/README.md:15-16]().

Sources:
* [oseps/README.md:15-16]()

### Sandbox Lifecycle Hooks
User-configurable commands executed at certain lifecycle phases of a sandbox.

- **Types**: Hooks include `preStart`, `periodic`, and others [server/tests/test_schema.py:45-75]().
- **Execution**: Runs inside the sandbox via `execd` before or during sandbox runtime states [server/tests/test_schema.py:45-75]().
- **Schema**: Defined by `LifecycleHook` and `PeriodicLifecycleHook` in Pydantic models [server/tests/test_schema.py:45-75]().

Sources:
* [server/tests/test_schema.py:45-75]()

---

## Technical Terms & Jargon

### Client-Side Sandbox Pool & Scalable Warmup
A client-side optimization managed by SDKs to maintain a pool of warm sandboxes ready for immediate use, reducing allocation delay.

- **OSEP-0005**: First introduced client-side pooling abstraction [oseps/README.md:13-13]().
- **OSEP-0021**: Adds asynchronous staged warmup to efficiently handle high concurrency without overloading the control plane [oseps/README.md:29-29]().
- **Key Code**: Involves classes such as pool reconcilers and warmup tasks [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]().

Sources:
* [oseps/README.md:13-13]()
* [oseps/README.md:29-29]()
* [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]()

### Subject (Egress Abstraction)
In the Multi-Sandbox Egress Control Plane, a "Subject" represents a distinct identity context for egress policy enforcement.

- **Examples**: A subject might be a whole sandbox Pod or an isolated session within a Pod.
- **Purpose**: Allows a single egress sidecar or shared egress service to apply distinct policies securely to multiple subjects [oseps/README.md:30-30]().

Sources:
* [oseps/README.md:30-30]()

### Resilient SDK Transport
A set of communication and retry patterns introduced to improve SDK client robustness against transient network or server errors.

- **Features**: Automatic retries, exponential backoff, and graceful error handling in SDK-to-server and SDK-to-execd HTTP transports [oseps/README.md:25-25]().
- **Impact**: Improves stability of long-lived operations like sandbox creation and command streaming [oseps/README.md:25-25]().

Sources:
* [oseps/README.md:25-25]()

### Multi-Tenancy & Fleet Profile
- **Multi-Tenancy**: Segregates sandboxes and their lifecycle management by tenant, enabling multiple clients or users to share infrastructure safely [oseps/README.md:22-22]().
- **Fleet Profile**: Supports scalable egress infrastructure by grouping sandboxes in fleets sharing common egress sidecars and policies [oseps/README.md:30-30]().

Sources:
* [oseps/README.md:22-22]()
* [oseps/README.md:30-30]()

---

## System Mapping: Natural Language to Code

### Diagram 1: Scalable Client-Side Pool Warmup Architecture
This diagram bridges the natural language concept of a client-side sandbox pool and warmup pipeline to concrete SDK entities and modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLPool["Client-Side Sandbox Pool"]
        NLWarmup["Asynchronous Staged Warmup"]
    end

    subgraph "CodeEntitySpace"
        PoolReconciler["PoolReconciler"]
        SandboxPool["SandboxPool"]
        StagedWarmupTask["StagedWarmupTask"]
        SandboxManager["SandboxManager"]
    end

    NLPool --> SandboxPool
    SandboxPool --> PoolReconciler
    NLWarmup --> StagedWarmupTask
    StagedWarmupTask --> SandboxManager
```

Sources:
* [README.md:36-40]()
* [oseps/README.md:13-29]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt:24-24]()
* [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]()

### Diagram 2: Sandbox Creation and Egress Workload Configuration
This diagram maps the high-level concepts of sandbox request validation and egress sidecar configuration to server-side Pydantic and dataclass models.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLEgress["Egress Policy & Credential Vault"]
        NLContext["Workload Provisioning Context"]
    end

    subgraph "CodeEntitySpace"
        CreateReq["CreateSandboxRequest"]
        NetworkPolicy["NetworkPolicy"]
        CredentialProxyConfig["CredentialProxyConfig"]
        SandboxImageSpec["SandboxImageSpec"]
    end

    NLEgress --> NetworkPolicy
    NLEgress --> CredentialProxyConfig
    CreateReq --> NetworkPolicy
    CreateReq --> CredentialProxyConfig
    CreateReq --> SandboxImageSpec
```

Sources:
* [server/opensandbox_server/api/schema.py:182-192]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:199-205]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:53-53]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:20-20]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context / Usage |
|---|---|---|
| **OSB** | OpenSandbox | CLI binary executable named `osb`. |
| **OSEP** | OpenSandbox Enhancement Proposal | Design proposals for major features and platform changes [oseps/README.md:1-32](). |
| **CRD** | Custom Resource Definition | Kubernetes resource types like `BatchSandbox` or `Pool` [README.md:40-40](). |
| **execd** | Execution Daemon | Sandbox init daemon handling commands and lifecycle hooks [oseps/README.md:26-26](). |
| **CRI** | Container Runtime Interface | Interface used by Node Agent to extract logs from runtimes [oseps/README.md:27-27](). |
| **TTL** | Time-to-Live | Expiration duration for sandbox or pool entries [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:270-270](). |
| **Fsb** | Fast Sandbox | Refers to the Fast Sandbox runtime using Firecracker microVMs [README.md:36-36](). |

Sources:
* [oseps/README.md:1-32]()
* [README.md:40-40]()
* [oseps/README.md:26-26]()
* [oseps/README.md:27-27]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:270-270]()
* [README.md:36-36]()

---
# End of Glossary