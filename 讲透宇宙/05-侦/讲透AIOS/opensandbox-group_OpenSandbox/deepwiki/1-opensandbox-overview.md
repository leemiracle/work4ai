<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 1 OpenSandbox Overview · fetched 2026-11-16 -->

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

