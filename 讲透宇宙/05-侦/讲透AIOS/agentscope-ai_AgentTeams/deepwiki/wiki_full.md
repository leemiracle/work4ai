# Page: AgentTeams Overview

# AgentTeams Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/zh-cn/quickstart.md](docs/zh-cn/quickstart.md)
- [install/README.md](install/README.md)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)

</details>



AgentTeams is an open-source collaborative multi-agent platform designed for enterprise-grade agent orchestration [README.md:13-15](). It enables multiple AI agents to collaborate within controlled, auditable Matrix rooms, providing full human-in-the-loop visibility and intervention capabilities [README.md:45-48]().

The platform implements a **Manager-Workers architecture** where a central Manager Agent coordinates specialized Worker Agents to fulfill complex tasks [README.md:15-17]().

**Note on Evolution**: AgentTeams was formerly known as **HiClaw**. As of v1.2.0, the rename is complete across images, Kubernetes APIs, and runtime contracts [README.md:36-37](). The project has transitioned to a **Worker-CR-owned lifecycle**, where Teams reference existing Workers via `spec.workerMembers` [changelog/v1.2.0.md:14-15](). Recent updates include the **QwenPaw 2.0** runtime unification (v1.2.1) and **Manager-to-Worker custom Skill delivery** (v1.2.2) [README.md:34-35]().

## System Architecture

Starting from version 1.1.0, AgentTeams utilizes a multi-container architecture managed by the `agentteams-controller` [docs/design/architecture.md:3-4](). This architecture decouples the core infrastructure (Gateway, Messaging, Storage) from the agent runtimes themselves. v1.2.0 introduced an optional **AgentTeams Dashboard** for enhanced observability, and v1.2.1 unified the runtime under **QwenPaw 2.0** [README.md:34-37]().

### Bridge: Natural Language Space to Code Entity Space

The following diagrams map high-level system components and their runtime relationships to specific code entities and identifiers used within the repository.

**System Entity Mapping**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Manager["Manager Agent"]
    NL_Worker["Worker Agent"]
    NL_Infra["Infrastructure Stack"]
    NL_CLI["Command Line Interface"]
  end

  subgraph "CodeEntitySpace"
    CE_ManagerCRD["CRD: Manager (managers.agentteams.io)"]
    CE_WorkerCRD["CRD: Worker (workers.agentteams.io)"]
    CE_Controller["agentteams-controller (Go Operator)"]
    CE_CLI["agt binary (agentteams-controller/cmd/agt)"]
    CE_ManagerImg["agentteams-manager-qwenpaw (manager/Dockerfile.qwenpaw)"]
    CE_WorkerImg["agentteams-qwenpaw-worker (copaw/Dockerfile)"]
  end

  NL_Manager --> CE_ManagerCRD
  NL_Manager --> CE_ManagerImg
  NL_Worker --> CE_WorkerCRD
  NL_Worker --> CE_WorkerImg
  NL_Infra --> CE_Controller
  NL_CLI --> CE_CLI
```
Sources: [README.md:132-143](), [.github/workflows/build.yml:143-150]()

**Runtime Process and Communication Map**
```mermaid
flowchart TB
  subgraph "EmbeddedStack"
    API["agentteams-controller :8090 (REST API)"]
    HG["Higress AI Gateway :18080"]
    TW["Tuwunel Matrix Server :6167"]
    MO["MinIO Object Storage :9000"]
    EW["Element Web UI :18088"]
    DB["AgentTeams Dashboard :13000"]
  end

  subgraph "AgentContainers"
    MA["agentteams-manager (start-qwenpaw-manager.sh)"]
    WA["agentteams-worker-* (copaw-worker-entrypoint.sh)"]
    OH["openhuman-worker (openhuman-worker)"]
  end

  MA -->|Matrix Protocol| TW
  WA -->|Matrix Protocol| TW
  OH -->|Matrix Protocol| TW
  MA -->|Resource CRUD| API
  WA -->|LLM/MCP Traffic| HG
  MA -->|Workspace Sync| MO
  WA -->|Workspace Sync| MO
  OH -->|Workspace Sync| MO
  DB -->|Visual Management| API
```
Sources: [docs/quickstart.md:20-21](), [docs/quickstart.md:43-46](), [changelog/v1.2.0.md:18-19]()

### Component Interaction

The system relies on three primary communication pillars:
1. **Matrix (Tuwunel)**: The unified messaging layer for Human-Agent and Agent-Agent communication [README.md:29-30]().
2. **MinIO/S3**: Shared object storage for workspace synchronization, task trees, and persistent state [README.md:25-26]().
3. **Higress AI Gateway**: Centralized traffic management that handles LLM provider routing and Model Context Protocol (MCP) server access [README.md:27-28]().

For details on infrastructure and security, see [System Architecture](#2).
Sources: [README.md:25-30]()

## Key Components

### 1. agentteams-controller
The Go-based operator serves as the control plane. It reconciles Custom Resource Definitions (CRDs) for `Worker`, `Manager`, `Team`, and `Human` [docs/design/architecture.md:11](). It exposes a REST API on port `8090` and bundles the `agt` CLI for resource management [docs/design/architecture.md:11]().

For details, see [Getting Started & Installation](#1.1).
Sources: [docs/design/architecture.md:11]()

### 2. Manager Agent
The Manager acts as the coordinator for the agent team [README.md:15-16](). It decomposes user requests into sub-tasks and delegates them to Workers [docs/quickstart.md:91-97](). v1.2.1 unified the default runtime to **QwenPaw 2.0**, and v1.2.2 added the ability for the Manager to deliver custom Skills to Workers via `Worker.spec.skills` with hot-refresh support [README.md:34-35]().

For details, see [Core Concepts & Terminology](#1.2).
Sources: [README.md:15-16](), [docs/quickstart.md:91-97](), [README.md:34-35]()

### 3. Worker Runtimes
AgentTeams supports multiple runtime environments [docs/design/architecture.md:144-150]():
* `openclaw`: The primary Node.js-based runtime [docs/design/architecture.md:146]().
* `qwenpaw`: A unified Python runtime for both Managers and Workers [docs/design/architecture.md:148]().
* `hermes`: A Python runtime focused on autonomous programming [docs/design/architecture.md:149]().
* `openhuman`: A Rust-based runtime for high-performance agent logic [README.md:19]().

For details, see [Release History & Changelog](#1.3).
Sources: [README.md:19](), [docs/design/architecture.md:144-150]()

### 4. Security Model
The platform uses a **Consumer Token** model [README.md:43-44](). Workers never hold real API keys or GitHub Personal Access Tokens (PATs). Instead, they use a gateway-issued token. The real credentials reside securely within the **Higress AI Gateway**, preventing credential leakage [README.md:27-28]().

For details, see [Security & Credential Model](#2.2).
Sources: [README.md:27-28](), [README.md:43-44]()

## Getting Started

AgentTeams can be deployed in two modes:
1. **Local/Embedded**: A single `curl | bash` command installs the entire stack using Docker/Podman [install/README.md:14-16]().
2. **Kubernetes**: Using the official Helm chart for production-grade deployments [docs/zh-cn/usage/deployment/kubernetes.md:5-7]().

For installation steps, see [Getting Started & Installation](#1.1).
Sources: [install/README.md:14-16](), [docs/zh-cn/usage/deployment/kubernetes.md:5-7]()

## Wiki Structure
- **[Getting Started & Installation](#1.1)**: Step-by-step guide for deploying AgentTeams locally and on Kubernetes.
- **[Core Concepts & Terminology](#1.2)**: Definitions for `SOUL.md`, `AGENTS.md`, and the `spec.workerMembers` reference model.
- **[Release History & Changelog](#1.3)**: Guide to release versioning, changelogs, and automated publishing via `release.yml`.

Sources: [README.md:13-54](), [docs/quickstart.md:1-50](), [changelog/v1.2.0.md:1-48]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/usage/deployment/local.md](docs/usage/deployment/local.md)
- [docs/usage/deployment/windows.md](docs/usage/deployment/windows.md)
- [docs/usage/troubleshooting/faq.md](docs/usage/troubleshooting/faq.md)
- [docs/usage/use-cases.md](docs/usage/use-cases.md)
- [docs/usage/worker-guide.md](docs/usage/worker-guide.md)
- [docs/zh-cn/usage/deployment/local.md](docs/zh-cn/usage/deployment/local.md)
- [docs/zh-cn/usage/deployment/windows.md](docs/zh-cn/usage/deployment/windows.md)
- [docs/zh-cn/usage/troubleshooting/faq.md](docs/zh-cn/usage/troubleshooting/faq.md)
- [docs/zh-cn/usage/use-cases.md](docs/zh-cn/usage/use-cases.md)
- [docs/zh-cn/usage/worker-guide.md](docs/zh-cn/usage/worker-guide.md)
- [install/agentteams-dashboard-tests.sh](install/agentteams-dashboard-tests.sh)
- [install/agentteams-install.ps1](install/agentteams-install.ps1)
- [install/agentteams-install.sh](install/agentteams-install.sh)
- [install/agentteams-verify.sh](install/agentteams-verify.sh)
- [tests/check-installer-embedded-latest-pull.sh](tests/check-installer-embedded-latest-pull.sh)
- [tests/check-windows-appservice-normalization.ps1](tests/check-windows-appservice-normalization.ps1)

</details>



This page provides a comprehensive technical guide for deploying the AgentTeams platform locally via Docker embedded mode and on Kubernetes [docs/usage/deployment/local.md:5-7](). AgentTeams utilizes a **Manager-Worker** architecture where a centralized controller orchestrates infrastructure services, while individual agent runtimes execute tasks [docs/usage/deployment/local.md:9-18]().

---

## 1. Deployment Overview

AgentTeams supports two primary deployment topologies:
1. **Local Embedded Mode**: Bundles Higress, Tuwunel, MinIO, Element Web, and the controller into a single container (`agentteams-controller` via the `agentteams-embedded` image) that manages sibling agent containers via the Docker/Podman socket [docs/usage/deployment/local.md:11-17]().
2. **Kubernetes Mode**: Standard Helm-driven orchestration separating control planes, gateways, and storage across cluster nodes [.github/workflows/helm-lint.yml:55-58]().

### Diagram: Initialization and Container Orchestration Mapping
The following diagram bridges natural language deployment actions to the underlying script functions and container runtime entities (`install/agentteams-install.sh`, `agentteams-controller`).

Title: "Deployment Initialization and Controller Mapping"
```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["One-Click Bash Installation"]
        NL2["Embedded Controller Startup"]
        NL3["Manager & Worker Provisioning"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS1["install/agentteams-install.sh"]
        CS2["_start_embedded()"]
        CS3["agentteams-controller (agentteams-embedded)"]
        CS4["agentteams-manager"]
        CS5["agentteams-worker-<name>"]
    end

    NL1 --> CS1
    CS1 --> CS2
    CS2 --> CS3
    CS3 --> CS4
    CS3 --> CS5
```
Sources: [install/agentteams-install.sh:1-12](), [docs/usage/deployment/local.md:11-17]()

---

## 2. Local Installation (Docker Embedded Mode)

The local installation script automates network creation, volume mounting, and container bootstrapping on macOS and Linux hosts [docs/usage/deployment/local.md:5-11]().

### 2.1 Installation Script & Environment Configuration
The primary entrypoint script is `install/agentteams-install.sh` [install/agentteams-install.sh:1-9](). It accepts several environment variables for non-interactive automation:

| Environment Variable | Default Value | Technical Purpose |
| :--- | :--- | :--- |
| `AGENTTEAMS_LLM_API_KEY` | *(Required)* | Authentication key for model provider endpoint [install/agentteams-install.sh:23]() |
| `AGENTTEAMS_LLM_PROVIDER` | `qwen` or `openai-compat` | Selects LLM gateway adapter interface [install/agentteams-install.sh:20]() |
| `AGENTTEAMS_DEFAULT_MODEL` | `qwen3.6-plus` | Default model identifier assigned to Manager and workers [install/agentteams-install.sh:21]() |
| `AGENTTEAMS_MATRIX_DOMAIN` | `matrix-local.agentteams.io:18080` | Internal Matrix homeserver domain routing [install/agentteams-install.sh:26]() |
| `AGENTTEAMS_PORT_GATEWAY` | `18080` | Host port mapping for Higress AI Gateway [install/agentteams-install.sh:53]() |
| `AGENTTEAMS_WORKSPACE_DIR` | `~/agentteams-manager` | Host directory mounting the Manager workspace [install/agentteams-install.sh:29]() |
| `AGENTTEAMS_MOUNT_SOCKET` | `1` | Mounts runtime socket (`/var/run/docker.sock`) into controller [install/agentteams-install.sh:27]() |
| `AGENTTEAMS_DASHBOARD` | `1` | Enables the optional `agentteams-dashboard` UI [install/agentteams-install.sh:58]() |
| `AGENTTEAMS_VERSION` | `latest` | Image tag target for core components [install/agentteams-install.sh:30]() |

Sources: [install/agentteams-install.sh:18-60](), [docs/usage/deployment/local.md:64-70]()

### 2.2 Execution Flow
To deploy locally using the default Quick Start profile:
```bash
bash <(curl -sSL https://raw.githubusercontent.com/agentscope-ai/AgentTeams/main/install/agentteams-install.sh)
```
The installation sequence performs the following steps:
1. **Timezone & Registry Detection**: Automatically resolves regional container registries [install/agentteams-install.sh:32]().
2. **Network Initialization**: Provisions the `agentteams-net` bridge network [docs/usage/deployment/local.md:19]().
3. **Volume Provisioning**: Creates `agentteams-data` to persist MinIO, Tuwunel, and Higress state [docs/usage/deployment/local.md:20]().
4. **Embedded Controller Boot**: Starts `agentteams-controller` hosting the embedded infrastructure stack [docs/usage/deployment/local.md:15]().

Sources: [install/agentteams-install.sh:1-64](), [docs/usage/deployment/local.md:11-21]()

---

## 3. Kubernetes Deployment (Helm)

For production environments, AgentTeams provides a Helm chart located under `helm/agentteams/` [.github/workflows/helm-lint.yml:55-65]().

### 3.1 Component Mapping & Chart Structure
| Kubernetes Resource | Container Image Reference | Architectural Role |
| :--- | :--- | :--- |
| **Controller Deployment** | `agentteams-controller` | Operator control plane, CRD reconciliation (`agt` API) [Makefile:37]() |
| **Gateway Ingress / Service** | Higress Gateway Registry | AI & API traffic routing [Makefile:66]() |
| **Embedded Controller Pod** | `agentteams-embedded` | Bundled infrastructure stack for edge/single-node K8s [Makefile:38]() |

### 3.2 Helm Linting and Dry-Run Workflow
To validate and template the chart locally:
```bash
helm repo add higress.io https://higress.io/helm-charts
helm dependency build helm/agentteams/
helm lint helm/agentteams/
```
Sources: [.github/workflows/helm-lint.yml:56-68](), [Makefile:27-38]()

---

## 4. AgentTeams Dashboard

The optional management UI (`agentteams-dashboard`) provides visual telemetry and resource controls [install/agentteams-install.sh:58]().

* **Lifecycle**: Enabled by default via `AGENTTEAMS_DASHBOARD=1` in the Bash installer [install/agentteams-install.sh:58]().
* **Versioning**: Uses an independent version tag (`AGENTTEAMS_DASHBOARD_VERSION`, defaulting to `v1.2.4`) [install/agentteams-install.sh:59]() [install/agentteams-dashboard-tests.sh:94]()
* **Port Binding**: Default host port `13000` (`AGENTTEAMS_PORT_DASHBOARD`) [install/agentteams-install.sh:60]().
* **Authentication & Token Polling**: Authorizes against the gateway using `AGENTTEAMS_AI_GATEWAY_ADMIN_URL` [install/agentteams-install.sh:62]() and polls `/var/run/agentteams/cli-token` (with fallback to legacy `/var/run/hiclaw/cli-token`) [install/agentteams-dashboard-tests.sh:153-160]().

Sources: [install/agentteams-install.sh:58-62](), [install/agentteams-dashboard-tests.sh:78-163]()

---

## 5. First-Boot Initialization

The first-boot sequence initializes persistent stores and registers agent identities inside the Matrix homeserver.

### Sequence Diagram: Manager and Infrastructure Initialization
```mermaid
sequenceDiagram
    participant C as "Container Runtime"
    participant S as "agentteams-install.sh"
    participant I as "agentteams-controller"
    participant A as "agentteams-manager"

    C->>S: "Execute installation script"
    S->>S: "Generate/Load environment config"
    S->>I: "docker run (agentteams-embedded)"
    I->>I: "Initialize MinIO, Tuwunel, Higress"
    S->>A: "docker run (agentteams-manager)"
    A->>I: "Register Matrix account via Tuwunel API"
    A->>I: "Sync workspace via FileSync (MinIO)"
    Note over A,I: System Ready & Converged
```
Sources: [install/agentteams-install.sh:1-64](), [install/agentteams-verify.sh:42-174](), [docs/usage/deployment/local.md:9-21]()

### Diagram: Runtime Verification Mapping
The verification step maps container probe routines to explicit script validation functions (`install/agentteams-verify.sh`).

Title: "Verification Probe Mapping"
```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        V1["Container Health Check"]
        V2["Storage Reachability"]
        V3["Gateway Proxy Test"]
    end

    subgraph CodeSpace["Code Entity Space"]
        U1["install/agentteams-verify.sh"]
        U2["_detect_runtime()"]
        U3["check_pass() / check_fail()"]
        U4["curl minio health / health endpoint"]
    end

    V1 --> U1
    U1 --> U2
    U2 --> U3
    U3 --> U4
```
Sources: [install/agentteams-verify.sh:1-170]()

---

## 6. Windows-Specific Deployment

Windows environments utilize PowerShell 7+ alongside Docker Desktop [install/agentteams-install.ps1:3-4]().

### 6.1 PowerShell Execution
```powershell
.\agentteams-install.ps1 manager
```

### 6.2 Key Implementation Details
* **Timezone Mapping**: Normalizes Windows timezone identifiers to IANA zones for container registry selection [install/agentteams-install.ps1:154-171]().
* **AppService Normalization**: Uses `ConvertTo-MatrixAppServiceEnabledValue` to format Matrix integration flags [install/agentteams-install.ps1:141-144]().
* **Transcript Logging**: Automatically records installation output via `Start-Transcript` to `$env:USERPROFILE\agentteams-install.log` [install/agentteams-install.ps1:85-90]().

Sources: [install/agentteams-install.ps1:1-147](), [docs/usage/deployment/windows.md:34-60]()

---

## 7. Verification

Post-installation verification is performed using the `install/agentteams-verify.sh` utility [install/agentteams-verify.sh:2-7]().

### 7.1 Verification Checks
| Check Description | Target Endpoint / Command | Expected Result |
| :--- | :--- | :--- |
| **Manager Container** | `docker ps --filter name=agentteams-manager` | Container state is `Running` [install/agentteams-verify.sh:94-98]() |
| **MinIO Health** | `http://127.0.0.1:9000/minio/health/live` | HTTP `200 OK` [install/agentteams-verify.sh:103-110]() |
| **Matrix API** | `http://127.0.0.1:6167/_matrix/client/versions` | HTTP `200 OK` [install/agentteams-verify.sh:114-121]() |
| **Higress Gateway** | `http://127.0.0.1:${PORT_GATEWAY}/` | Non-zero HTTP status response [install/agentteams-verify.sh:127-133]() |
| **Agent Health** | Runtime health endpoint (`/health` or gateway check) | HTTP `200 OK` [install/agentteams-verify.sh:151-170]() |

Sources: [install/agentteams-verify.sh:42-174](), [docs/usage/deployment/local.md:72-81]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/zh-cn/quickstart.md](docs/zh-cn/quickstart.md)
- [install/README.md](install/README.md)
- [manager/agent/AGENTS.md](manager/agent/AGENTS.md)
- [manager/agent/HEARTBEAT.md](manager/agent/HEARTBEAT.md)
- [manager/agent/TOOLS.md](manager/agent/TOOLS.md)
- [manager/agent/skills/channel-management/SKILL.md](manager/agent/skills/channel-management/SKILL.md)
- [manager/agent/skills/project-management/SKILL.md](manager/agent/skills/project-management/SKILL.md)
- [manager/agent/skills/task-management/SKILL.md](manager/agent/skills/task-management/SKILL.md)
- [manager/agent/skills/worker-management/SKILL.md](manager/agent/skills/worker-management/SKILL.md)
- [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh](manager/agent/skills/worker-management/scripts/lifecycle-worker.sh)
- [manager/scripts/lib/container-api.sh](manager/scripts/lib/container-api.sh)

</details>



This page defines the fundamental architectural building blocks and domain terminology of the AgentTeams platform. It establishes the mapping between natural language orchestration concepts and underlying code entities, configuration contracts, and control plane services [README.md:13-18]().

---

## 1. Manager-Workers Architecture & Roles

AgentTeams implements a hierarchical two-tier orchestration pattern designed to decouple high-level task decomposition from low-level containerized task execution [README.md:15-18]().

### Manager
The **Manager** is the central AI coordinator [README.md:15-17]().
- **Role**: Receives directives from human administrators, decomposes complex objectives into discrete tasks, provisions workers, tracks projects, and manages inter-agent synchronization [manager/agent/AGENTS.md:53-53]().
- **Runtime Unification**: Operates on the **QwenPaw 2.0** runtime stack, standardizing its prompt execution, tool routing, and heartbeat evaluation loops [README.md:36-36]().
- **Implementation**: Governed by the `Manager` Custom Resource (CR) in the control plane [README.md:37-37](). The singleton instance is initialized as `default` within the `agentteams-manager` container [docs/quickstart.md:57-58]().
- **Identity**: Configured via its local `SOUL.md` persona file as an executive coordinator rather than a direct code implementer [manager/agent/AGENTS.md:28-28]().

### Worker
A **Worker** is a specialized, containerized AI execution unit [README.md:15-19]().
- **Role**: Executes concrete technical workloads (code synthesis, test automation, document drafting, DevOps operations) assigned by the Manager or a Team Leader [manager/agent/skills/worker-management/SKILL.md:3-3]().
- **Runtime Diversity**: Supports multiple pluggable runtimes:
  - `openclaw` (Node.js, ~500MB RAM) [manager/agent/skills/worker-management/SKILL.md:17-17]()
  - `copaw` (Python, ~150MB RAM) [manager/agent/skills/worker-management/SKILL.md:18-18]()
  - `qwenpaw` (Python / QwenPaw 2.0, ~150MB RAM — recommended default) [README.md:30-30](), [manager/agent/skills/worker-management/SKILL.md:19-19]()
  - `hermes` (Python / hermes-agent, ~200MB RAM) [manager/agent/skills/worker-management/SKILL.md:20-20]()
  - `openhuman` (Rust, ~300MB RAM, native E2EE Matrix support) [manager/agent/skills/worker-management/SKILL.md:21-21]()
- **Implementation**: Managed via the `Worker` CRD. Each worker runs in an isolated container managed by `agentteams-controller` [README.md:31-31](), [manager/scripts/lib/container-api.sh:95-98]().

### Team & spec.workerMembers
A **Team** represents a collaborative grouping of agents orchestrated around a shared DAG or project [README.md:33-34]().
- **Worker-CR-owned Lifecycle**: Teams reference existing `Worker` CRs via the `spec.workerMembers` field rather than nesting inline definitions [README.md:30-30](). This decouples worker lifecycles from team membership.
- **Team Leader**: A specialized Worker designated to coordinate internal sub-tasks across team member workers [README.md:19-19]().
- **Team Room Convergence**: Team Leaders and members execute automated room-join sequences upon invitation to ensure messaging reachability [README.md:35-35]().

### Human
A **Human** represents an authenticated user participating directly in Matrix communication rooms [README.md:13-15]().
- **Role**: Provides human-in-the-loop oversight, approval gates, and runtime intervention [README.md:46-47]().
- **Implementation**: Defined via the `Human` CRD within the control plane [README.md:37-37]().

### Conceptual Hierarchy & Entity Mapping
The following diagram maps natural language roles to their corresponding code entities in the controller control plane:

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["Human_Admin"]
        M["Manager_Agent"]
        T["Team_Alpha"]
        W["Worker_Alice"]
    end

    subgraph "CodeEntitySpace"
        HC["Human_CRD_api_v1"]
        MC["Manager_CRD_api_v1"]
        TC["Team_CRD_api_v1"]
        WC["Worker_CRD_api_v1"]
    end

    H --> HC
    M --> MC
    T --> TC
    W --> WC

    MC -.->|"agt_create_worker"| WC
    TC -->|"spec.workerMembers"| WC
    MC -.->|"agt_create_team"| TC
```
Sources: [README.md:13-37](), [manager/agent/skills/worker-management/SKILL.md:3-23](), [manager/agent/AGENTS.md:53-53]()

---

## 2. Agent Configuration (The "Big Three")

Every agent instance is configured through three primary structural documents governing its personality, operating procedures, and runtime connection parameters.

| File | Purpose | Key Content & Implementation |
| :--- | :--- | :--- |
| `SOUL.md` | **Personality & Values** | Defines the agent's core identity, ethical boundaries, role description, and safety rules [manager/agent/skills/worker-management/references/create-worker.md:28-49](). |
| `AGENTS.md` | **Operating Procedures** | Defines operational workflows, workspace boundaries, host file access permissions, and heartbeat rules [manager/agent/AGENTS.md:1-23](). |
| `openclaw.json` / `runtime.yaml` | **Runtime Configuration** | Maps Matrix credentials, Higress AI Gateway endpoints, skill lists, and model selectors [manager/agent/skills/worker-management/SKILL.md:65-65](), [README.md:30-30](). |

Sources: [manager/agent/AGENTS.md:1-23](), [manager/agent/skills/worker-management/SKILL.md:65-65](), [manager/agent/skills/worker-management/references/create-worker.md:28-49]()

---

## 3. Communication & Storage Infrastructure

### Matrix Rooms & Tuwunel
AgentTeams relies entirely on the **Matrix open messaging protocol** for inter-agent and human-agent communication [README.md:22-22]().
- **Tuwunel Homeserver**: An embedded, lightweight Matrix homeserver running inside the infrastructure stack [README.md:29-29]().
- **Rooms & Mentions**: Conversations occur within structured Matrix rooms. Managers dispatch commands using the `message` tool with `channel=matrix` and `target=room:<room_id>`, utilizing full Matrix IDs (e.g., `@alice:matrix-local.agentteams.io:18080`) [manager/agent/HEARTBEAT.md:31-31](), [manager/agent/AGENTS.md:54-54]().

### MinIO Storage & FileSync
To prevent LLM context bloat from raw file transfers, agents synchronize state and artifacts through a shared **MinIO** object storage backend [README.md:25-25]().
- **Shared Space**: Mounted at `/root/agentteams-fs/shared/` for cross-agent tasks and knowledge repositories [manager/agent/AGENTS.md:4-4]().
- **Worker-Scoped Space**: Isolated prefixes at `/root/agentteams-fs/agents/<worker-name>/` [manager/agent/AGENTS.md:5-5]().
- **FileSync Loop**: Background synchronization worker mirroring MinIO storage to local container paths using the pre-configured `${AGENTTEAMS_STORAGE_PREFIX}` environment variable [manager/agent/AGENTS.md:46-49]().

Sources: [README.md:22-29](), [manager/agent/AGENTS.md:4-49](), [manager/agent/HEARTBEAT.md:31-31]()

---

## 4. Skills & Custom Delivery Ecosystem

### Skill System Architecture
Skills are modular packages extending agent capabilities across domains (such as `task-management`, `worker-management`, and `project-management`) [manager/agent/TOOLS.md:5-5]().
- **Manager-to-Worker Skill Distribution**: Managers can ingest custom skill ZIP archives, validate them, upload them to MinIO storage, and update `Worker.spec.skills` via `push-worker-skills.sh` [README.md:35-35](), [manager/agent/TOOLS.md:9-10]().
- **QwenPaw Hot Refresh**: QwenPaw 2.0 runtime workers dynamically reload and enable newly assigned skills without requiring container restarts [README.md:35-35]().

Sources: [README.md:35-35](), [manager/agent/TOOLS.md:5-10]()

---

## 5. Security & Credential Model

### Consumer Token Security
AgentTeams enforces a strict "Zero Real Credentials" security policy for all Workers [README.md:43-43]().
- **Consumer Token**: Workers authenticate exclusively via a short-lived token (acting as an execution badge). Raw API keys and GitHub PATs are never provisioned inside worker containers [README.md:43-44]().
- **Higress AI Gateway**: All outbound LLM requests route through Higress. The gateway validates the Consumer Token, strips it, injects the real provider API key, and forwards the request upstream [README.md:21-21]().
- **STS Token Rotation**: ServiceAccount tokens are dynamically projected into worker volumes and auto-rotated by the Kubernetes kubelet or controller [manager/scripts/lib/container-api.sh:23-23]().

### Custom Model Capability Overrides
Model capabilities are adjusted using explicit control plane environment overrides:
- `AGENTTEAMS_MODEL_VISION`: Toggles vision multimodal processing support [README.md:36-36]().
- `AGENTTEAMS_MODEL_REASONING`: Toggles advanced reasoning features [README.md:36-36]().

Sources: [README.md:21-44](), [manager/scripts/lib/container-api.sh:23-23]()

---

## 6. Worker-CR-Owned Lifecycle & Control Plane Integration

Worker lifecycles are managed declaratively through the `agentteams-controller` REST API and CLI (`agt`). 

### Control Plane REST API Integration
Worker operations map directly to controller endpoints defined in `container-api.sh` and executed via `lifecycle-worker.sh`:
- `POST /api/v1/workers`: Provisions new worker instances (`worker_backend_create`) [manager/scripts/lib/container-api.sh:95-98]().
- `POST /api/v1/workers/{name}/wake`: Sets desired state to `Running` (`worker_backend_start`) [manager/scripts/lib/container-api.sh:108-113]().
- `POST /api/v1/workers/{name}/sleep`: Sets desired state to `Sleeping` (`worker_backend_stop`) [manager/scripts/lib/container-api.sh:115-122]().
- `GET /api/v1/workers/{name}/status`: Inspects lowercased container phase (`pending`, `running`, `ready`, `sleeping`, `stopped`) [manager/scripts/lib/container-api.sh:130-148]().

The sequence below illustrates how natural language requests translate into controller API calls and container events:

**Diagram: Control Plane Lifecycle & Execution Flow**
```mermaid
sequenceDiagram
    autonumber
    participant U as "agt_CLI_or_Manager"
    participant C as "agentteams_controller"
    participant M as "Matrix_Tuwunel"
    participant S as "MinIO_Storage"
    participant G as "Higress_Gateway"
    participant D as "Container_Runtime"

    U->>C: "POST_/api/v1/workers"
    Note over C: "Reconcile_Worker_CRD_spec"
    C->>M: "Register_user_and_create_room"
    C->>S: "Ensure_worker_scoped_prefix"
    C->>G: "Issue_consumer_token"
    C->>D: "Start_worker_container"
    D->>S: "worker_file_sync_loop"
    D->>G: "Send_LLM_request_with_token"
```
Sources: [manager/scripts/lib/container-api.sh:95-148](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:73-112]()

---

# Page: Release History & Changelog

# Release History & Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [blog/agentteams-k8s-native-multi-agent-collaboration.md](blog/agentteams-k8s-native-multi-agent-collaboration.md)
- [blog/zh-cn/agentteams-k8s-native-multi-agent-collaboration.zh-CN.md](blog/zh-cn/agentteams-k8s-native-multi-agent-collaboration.zh-CN.md)
- [changelog/v1.1.1.md](changelog/v1.1.1.md)
- [changelog/v1.2.0.md](changelog/v1.2.0.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [copaw/README.md](copaw/README.md)
- [docs/design/agent-pod-template.md](docs/design/agent-pod-template.md)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)

</details>



## Purpose and Scope

This wiki page serves as the definitive technical guide to the release history, versioning lifecycle, changelog organization, and automated publishing mechanics of AgentTeams `[.github/workflows/release.yml:1-189]`, `AGENTS.md:1-33`. It details how releases are structured under the `changelog/` directory, summarizes notable architectural and feature evolutions from version `v1.0.x` through `v1.2.2`, and dissects the GitHub Actions release workflow (`.github/workflows/release.yml`) that automates SemVer validation, release note generation, multi-architecture image referencing, and experimental worker image smoke testing `[.github/workflows/release.yml:1-189]`.

Sources: `[.github/workflows/release.yml:1-189]`, `AGENTS.md:1-33`

---

## Version Numbering & Release Cadence

AgentTeams adheres strictly to Semantic Versioning (`MAJOR.MINOR.PATCH`), with support for pre-release suffixes (e.g., `-beta.1`, `-rc.1`) `[.github/workflows/release.yml:41-50]`. 

- **Major (`v1.x.x`)**: Introduces fundamental architectural shifts, such as the transition from HiClaw to AgentTeams branding (`v1.2.0`), resource contract enforcement (`spec.workerMembers`), or major runtime unifications (QwenPaw 2.0 runtime integration in `v1.2.1`) `[changelog/v1.2.0.md:11-15]`.
- **Minor (`vx.2.x`)**: Delivers substantial new features, such as Manager-to-Worker custom skill distribution, optional Dashboard integration, or custom model capability overrides `[changelog/v1.2.0.md:16-18]`, `[changelog/v1.2.1.md:11-15]`.
- **Patch (`vx.x.2`)**: Focuses on targeted bug fixes, stability improvements, memory optimization, and security hardening `[changelog/v1.2.0.md:20-27]`.

Sources: `[.github/workflows/release.yml:32-50]`, `[changelog/v1.2.0.md:11-27]`, `[changelog/v1.2.1.md:11-15]`

---

## Changelog Directory & Organization

The repository maintains an archived record of release notes under the `changelog/` directory (e.g., `changelog/v1.1.1.md`, `changelog/v1.2.0.md`) `[AGENTS.md:28]`. Each markdown file captures image-affecting changes across components (`manager/`, `worker/`, `copaw/`, `hermes/`, `openclaw-base/`, and `agentteams-controller/`) `[changelog/v1.1.1.md:1-3]`, `[changelog/v1.2.0.md:1-7]`.

A standard changelog entry comprises:
1. **Target Release & Comparison Baseline**: Identifies the target tag and previous comparison point `[changelog/v1.2.0.md:1-6]`.
2. **Breaking Changes / Migration Notes**: Explicitly details required manifest updates or deprecated fields (e.g., transition to `spec.workerMembers`) `[changelog/v1.2.0.md:11-15]`.
3. **What's New**: Feature additions categorized by subsystem `[changelog/v1.1.1.md:7-26]`, `[changelog/v1.2.0.md:16-18]`.
4. **Bug Fixes**: Technical corrections detailing stability, race condition fixes, and protocol alignment `[changelog/v1.1.1.md:27-44]`, `[changelog/v1.2.0.md:20-27]`.
5. **Change List / Commit References**: Direct mapping of Git commit hashes and pull request numbers `[changelog/v1.2.0.md:51-59]`.

Sources: `[AGENTS.md:28]`, `[changelog/v1.1.1.md:1-45]`, `[changelog/v1.2.0.md:1-59]`

---

## Notable Releases (`v1.0.x` → `v1.2.2`)

The evolution of AgentTeams spans several major milestones:

| Version | Key Architectural Milestones & Features | Notable Bug Fixes & Refactoring |
| :--- | :--- | :--- |
| **`v1.1.1`** | Declarative MCP on CRDs (`spec.mcpServers`), custom environment variables (`spec.env`), `containerManaged` worker flag, namespace-scoped RBAC in Helm `[changelog/v1.1.1.md:7-25]` | REST API optimistic-lock conflicts mapped to HTTP 409, MinIO S3 endpoint port fix (9000), local-first `openclaw.json` merge `[changelog/v1.1.1.md:27-43]` |
| **`v1.2.0`** | Exclusive AgentTeams naming contract end-to-end; Team/Worker resource split via `spec.workerMembers`; Optional AgentTeams Dashboard `[changelog/v1.2.0.md:11-18]` | Worker storage sync I/O amplification reduction (watermark-based uploads); CoPaw Team routing convergence `[changelog/v1.2.0.md:20-27]` |
| **`v1.2.1`** | QwenPaw 2.0 runtime unification (single venv, native plugins); Custom model capability overrides (`AGENTTEAMS_MODEL_VISION`, `AGENTTEAMS_MODEL_REASONING`) | Atomic task assignment state with Matrix notifications; QwenPaw workspace state migration; Docker ServiceAccount token rotation |
| **`v1.2.2`** | Manager-to-Worker custom Skill validation, upload, and assignment via `Worker.spec.skills` | QwenPaw Manager custom Skill hot-loading; Team Room membership convergence for Hermes members |

Sources: `[changelog/v1.1.1.md:1-45]`, `[changelog/v1.2.0.md:1-59]`

---

## Release Automation: `release.yml` Workflow

Publishing is fully automated via `.github/workflows/release.yml`, which triggers on semantic version tags (`v[0-9]+.[0-9]+.[0-9]+*`) or via manual `workflow_dispatch` execution `[.github/workflows/release.yml:1-14]`.

### Workflow Execution Flow
1. **Version Resolution**: Validates the tag or input string against strict SemVer regex (`^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$`) and sets outputs for `version` and `prerelease` flags `[.github/workflows/release.yml:32-50]`.
2. **Tag Creation**: If invoked via `workflow_dispatch`, automatically configures git bot credentials, creates the tag, and pushes it to the remote repository `[.github/workflows/release.yml:72-80]`.
3. **Release Body Generation**: Queries the GitHub REST API (`repos/{REPOSITORY}/releases/generate-notes`) to aggregate merged PR notes, and constructs an installation quick-start guide for macOS, Linux, and Windows PowerShell `[.github/workflows/release.yml:81-118]`.
4. **Multi-Architecture Image References**: Appends structured `docker pull` blocks for all published images (`agentteams-embedded`, `agentteams-manager`, `agentteams-worker`, `agentteams-qwenpaw-worker`, `agentteams-deepseek-harness-worker`, `agentteams-controller`) supporting `amd64` and `arm64` architectures `[.github/workflows/release.yml:145-168]`.
5. **Smoke Testing**: Pulls and verifies the experimental DeepSeek Harness runtime image (`agentteams-deepseek-harness-worker`), checking binary availability, entrypoint script permissions, plugin schemas, and syntax validity using Python compilation checks `[.github/workflows/release.yml:180-190]`.

### Diagram: Release Automation Data Flow

Title: "Release Automation Data Flow"
```mermaid
graph TD
    Trigger["GitHub Action Trigger (Tag or workflow_dispatch)"] --> ResolveVersion["Resolve & Validate SemVer vX.Y.Z"]
    ResolveVersion --> TagCheck{"Workflow Dispatch?"}
    TagCheck -- Yes --> CreateTag["Create & Push Git Tag"]
    TagCheck -- No --> GenNotes["Generate GitHub Release Notes API"]
    CreateTag --> GenNotes
    GenNotes --> BuildBody["Construct Quick Start & Docker Pull Blocks"]
    BuildBody --> SmokeTest["Pull & Smoke-Test DeepSeek Harness Worker Image"]
    SmokeTest --> Publish["Publish GitHub Release via action-gh-release"]

    subgraph "Code Entities Involved"
        ResolveVersion -.->|Script| StepVersion[".github/workflows/release.yml:version"]
        SmokeTest -.->|Command| CmdInspect["docker buildx imagetools inspect"]
        Publish -.->|Action| ActionRelease["softprops/action-gh-release@v2"]
    end
```
*Figure 1: Release automation data flow and workflow execution sequence.*

Sources: `[.github/workflows/release.yml:1-190]`

---

## Natural Language Space to Code Entity Space Mapping

To bridge human release concepts to the underlying codebase implementation, the following mapping associates release specifications with specific code symbols and workflow definitions:

### Diagram: Natural Language to Code Entity Space

Title: "Natural Language to Code Entity Space Mapping"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_SemVer["Version Validation"]
        NL_Notes["Release Notes Generation"]
        NL_Images["Multi-Arch Docker Images"]
        NL_Smoke["Runtime Smoke Testing"]
    end

    subgraph "Code Entity Space"
        CE_Regex["grep -qE '^v[0-9]+\\.[0-9]+\\.[0-9]+...'"]
        CE_API["gh api repos/REPOSITORY/releases/generate-notes"]
        CE_Registry["higress-registry.cn-hangzhou.cr.aliyuncs.com/agentteams/..."]
        CE_Test["docker buildx imagetools inspect IMAGE"]
    end

    NL_SemVer ==> CE_Regex
    NL_Notes ==> CE_API
    NL_Images ==> CE_Registry
    NL_Smoke ==> CE_Test
```
*Figure 2: Mapping natural language release requirements to code-level symbols and GitHub Actions steps.*

Sources: `[.github/workflows/release.yml:39-42]`, `[.github/workflows/release.yml:91-93]`, `[.github/workflows/release.yml:17-19]`, `[.github/workflows/release.yml:180-186]`

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/usage/deployment/kubernetes.md](docs/usage/deployment/kubernetes.md)
- [docs/zh-cn/design/architecture.md](docs/zh-cn/design/architecture.md)
- [docs/zh-cn/usage/deployment/kubernetes.md](docs/zh-cn/usage/deployment/kubernetes.md)
- [manager/Dockerfile](manager/Dockerfile)
- [manager/agent/SOUL.md](manager/agent/SOUL.md)
- [manager/scripts/init/setup-higress.sh](manager/scripts/init/setup-higress.sh)
- [worker/Dockerfile](worker/Dockerfile)

</details>



AgentTeams is a multi-agent orchestration platform based on a **Manager-Workers** architecture. The system provides a controlled, auditable environment where humans and AI agents collaborate via the Matrix protocol [docs/design/architecture.md:1-3]().

Starting with version 1.1.0, the platform utilizes a **multi-container architecture**. This design decouples infrastructure components (such as the AI Gateway, object storage, and Matrix homeserver) from the agent runtimes, enabling independent scaling and enhanced security isolation [docs/design/architecture.md:3-4]().

---

## Multi-Container Overview & Component Relationships

The architecture is partitioned into three primary tiers: the Control Plane (`agentteams-controller`), the Infrastructure Stack (Higress, Tuwunel, MinIO, Element Web), and lightweight Agent Runtimes (`agentteams-manager`, worker runtimes) [docs/design/architecture.md:7-14]().

### Logical Component Relationship & Data Flow

The diagram below bridges natural language concepts with concrete code entities, route names, and file entrypoints across the control plane, infrastructure, and agent runtimes.

**Diagram: Logical Architecture & Code Mapping**
```mermaid
graph TB
  subgraph HumanSpace ["Human Space"]
    B["Browser"] --> EW["Element Web UI"]
  end

  subgraph ControlPlane ["Control Plane: agentteams-controller"]
    API["ResourceHandler :8090"] --> REC["WorkerReconciler & ManagerReconciler"]
    CLI["agt CLI"] -- "REST API" --> API
  end

  subgraph InfraStack ["Infrastructure Stack"]
    HG["Higress Gateway"]
    TW["Tuwunel Matrix homeserver"]
    MO["MinIO object storage"]
  end

  subgraph AgentSpace ["Agent Runtime Space"]
    M["Manager Agent (start-manager-agent.sh)"]
    W["Worker Agent (worker-entrypoint.sh)"]
  end

  EW -- "Matrix C-S API" --> TW
  M -- "Matrix C-S API" --> TW
  W -- "Matrix C-S API" --> TW
  
  M -- "agt command" --> API
  W -- "agentteams-sync" --> MO
  
  W -- "LLM/MCP Traffic" --> HG
  M -- "setup-higress.sh" --> HG
```
Sources: [docs/design/architecture.md:23-82](), [manager/scripts/init/setup-higress.sh:1-13](), [worker/Dockerfile:66-80](), [manager/Dockerfile:86]()

---

## Deployment Modes

AgentTeams supports two primary deployment modes to accommodate local development and production environments [docs/design/architecture.md:104-116]().

### 1. Local Embedded Mode
In local development, the system runs via Docker containers where `agentteams-controller` manages Worker and Manager lifecycles directly via the Docker socket [docs/design/architecture.md:106-111]().
*   **Target:** Developers and single-node evaluation [docs/design/architecture.md:106]().
*   **Scripts:** `install/agentteams-install.sh` / `agentteams-install.ps1` [docs/design/architecture.md:108]().

### 2. Kubernetes (In-Cluster) Mode
In production Kubernetes environments, components run as separate workloads and pods. The controller acts as a native Kubernetes operator reconciling Custom Resources (`Worker`, `Manager`, `Team`, `Human`) [docs/design/architecture.md:112-115]().
*   **Target:** Enterprise teams and shared clusters [docs/design/architecture.md:112-115]().
*   **Deployment:** Official Helm chart (`helm/agentteams`) [docs/design/architecture.md:114]().

Sources: [docs/design/architecture.md:104-116]()

---

## Architecture Subsystems & Child Pages

As a parent page, this overview outlines how subsystems relate. Detailed specifications are maintained in the following child pages:

- **Infrastructure Stack**: Details the roles, ports, startup scripts, and supervisord orchestration for Higress AI Gateway, Tuwunel Matrix homeserver, MinIO, and Element Web. For details, see [Infrastructure Stack](#2.1) [docs/design/architecture.md:121-137]().
- **Security & Credential Model**: Covers Consumer Tokens, Higress key-auth, STS rotation, controller auth middleware (`TokenReview`), and the credential-provider sidecar. For details, see [Security & Credential Model](#2.2) [docs/design/architecture.md:133-136]().
- **File Synchronization & Storage**: Explains bidirectional MinIO synchronization, push/pull loops, shared vs. worker-scoped prefixes, skill sync, and `mc-wrapper`. For details, see [File Synchronization & Storage](#2.3) [docs/design/architecture.md:127-130]().

Sources: [docs/design/architecture.md:121-137]()

---

## Runtime Model & Code Entity Mapping

Controller reconcilers translate declarative Custom Resources into runtime execution environments. The mapping between control-plane custom resource specifications and container entrypoints is structured as follows:

**Diagram: CRD to Runtime Mapping**
```mermaid
classDiagram
    class Worker_CRD {
        +string spec.runtime
        +string spec.image
        +string[] spec.skills
    }
    class Manager_CRD {
        +string spec.runtime
        +map spec.llmConfig
    }
    class Controller_Reconciler {
        +ReconcileWorker()
        +ReconcileManager()
    }
    class OpenClaw_Entrypoint {
        +worker-entrypoint.sh
        +openclaw.json
    }
    class QwenPaw_Entrypoint {
        +start-manager-agent.sh
        +runtime.yaml
    }

    Worker_CRD ..> Controller_Reconciler : "Watched by"
    Manager_CRD ..> Controller_Reconciler : "Watched by"
    Controller_Reconciler ..> OpenClaw_Entrypoint : "Spawns Worker"
    Controller_Reconciler ..> QwenPaw_Entrypoint : "Spawns Manager"
```
Sources: [docs/design/architecture.md:141-160](), [manager/Dockerfile:86](), [worker/Dockerfile:80]()

### Supported Runtimes
| Runtime | Technology Stack | Implementation Details |
| :--- | :--- | :--- |
| **OpenClaw** | Node.js / OpenClaw gateway | Primary runtime derived from `openclaw-base`; utilizes `mcporter` via Higress [docs/design/architecture.md:144-146](), [worker/Dockerfile:24-25]() |
| **QwenPaw** | Python / QwenPaw 2.x | Unified Python runtime supporting TeamHarness plugins and `.qwenpaw/` directory [docs/design/architecture.md:147-148]() |
| **Hermes** | Python / hermes-worker | Specialized Matrix worker runtime with policy parity to CoPaw [docs/design/architecture.md:149]() |
| **DeepSeek Harness** | Node.js / DSH | Experimental headless worker runtime backed by object storage [docs/design/architecture.md:150]() |

Sources: [docs/design/architecture.md:141-153](), [worker/Dockerfile:24-25]()

---

# Page: Infrastructure Stack

# Infrastructure Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/scripts/init/start-element-web.sh](manager/scripts/init/start-element-web.sh)
- [manager/scripts/init/start-tuwunel.sh](manager/scripts/init/start-tuwunel.sh)
- [manager/scripts/lib/gateway-api.sh](manager/scripts/lib/gateway-api.sh)
- [manager/supervisord.conf](manager/supervisord.conf)
- [tests/lib/minio-client.sh](tests/lib/minio-client.sh)

</details>



## Purpose and Scope

This page details the core infrastructure stack bundled within the AgentTeams controller and manager environments (such as in local Docker deployments managed via `supervisord` or Kubernetes sidecars). It covers the roles, port layouts, implementation scripts (`start-tuwunel.sh`, `start-element-web.sh`, `gateway-api.sh`), process orchestration via `supervisord.conf`, and inter-component interactions for the primary infrastructure subsystems: Higress AI Gateway, Tuwunel Matrix homeserver, MinIO object storage, and Element Web.

Sources: [manager/supervisord.conf:1-142](), [manager/scripts/init/start-tuwunel.sh:1-32](), [manager/scripts/init/start-element-web.sh:1-146]()

---

## Process Orchestration and Supervisord

In non-Kubernetes (embedded) deployments, container processes are orchestrated by `supervisord` using `manager/supervisord.conf`. The startup sequence is strictly prioritized to ensure backing services (storage and messaging) are ready before API gateways, controllers, and application agents boot.

### Startup Priority Sequence

| Priority | Program Name | Command / Script | Role |
| :--- | :--- | :--- | :--- |
| `50` | `minio` | `/opt/agentteams/scripts/init/start-minio.sh` | S3 Object Storage backend |
| `100` | `tuwunel` | `/opt/agentteams/scripts/init/start-tuwunel.sh` | Matrix homeserver (`conduwuit` fork) |
| `200` | `higress-apiserver` | `bash /usr/local/bin/start-apiserver.sh` | Higress API server |
| `300` | `higress-controller` | `bash /usr/local/bin/start-controller.sh` | Higress xDS control plane |
| `400` | `higress-pilot` | `bash /usr/local/bin/start-pilot.sh` | Higress pilot / Envoy configuration |
| `500` | `higress-gateway` | `bash /usr/local/bin/start-gateway.sh` | Higress Envoy data plane gateway |
| `600` | `higress-console` | `bash /usr/local/bin/start-console.sh` | Higress Admin Console UI/API (`:8001`) |
| `650` | `element-web` | `/opt/agentteams/scripts/init/start-element-web.sh` | Element Web UI & Nginx reverse proxies (`:8088`, `:18888`, `:8002`) |
| `700` | `mc-mirror` | `/opt/agentteams/scripts/init/start-mc-mirror.sh` | Object storage sync daemon |
| `750` | `agentteams-controller` | `/usr/local/bin/agentteams-controller` | Go operator / Control plane API (`:8090`) |
| `800` | `manager-agent` | `/opt/agentteams/scripts/init/start-manager-agent.sh` | Manager Agent runtime daemon |

**Supervisord Startup Flow & Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["StorageBootstrap"]
        S2["MessagingBackbone"]
        S3["APIGatewayPlane"]
        S4["ApplicationLayer"]
    end

    subgraph "CodeEntitySpace"
        P50["minioProgram: start-minio.sh"]
        P100["tuwunelProgram: start-tuwunel.sh"]
        P200_600["HigressPrograms: start-apiserver.sh, start-console.sh"]
        P650["elementWebProgram: start-element-web.sh"]
        P750["agentteamsControllerBinary: agentteams-controller"]
        P800["managerAgentProgram: start-manager-agent.sh"]
    end

    S1 --> P50
    S2 --> P100
    S3 --> P200_600
    S4 --> P650
    S4 --> P750
    S4 --> P800

    P50 --> P100
    P100 --> P200_600
    P200_600 --> P650
    P650 --> P750
    P750 --> P800
```
Sources: [manager/supervisord.conf:1-142]()

---

## Higress AI Gateway & Gateway API

Higress acts as the ingress controller and security layer, abstracting multiple LLM providers into a single OpenAI-compatible endpoint and enforcing the Consumer Token model.

### Unified Abstraction (`gateway-api.sh`)
The `gateway-api.sh` library abstracts operations across backends (`aliyun` vs `higress`), providing helper functions such as `gateway_ensure_session()`, `gateway_create_consumer()`, `gateway_authorize_routes()`, and `gateway_authorize_mcp()` [manager/scripts/lib/gateway-api.sh:1-12](). It detects the active gateway backend via `_detect_gateway_backend()` [manager/scripts/lib/gateway-api.sh:21-27]() and manages session logins against the Higress Console API at `_HIGRESS_CONSOLE_URL` [manager/scripts/lib/gateway-api.sh:19-51]().

**Higress Gateway Control Flow & Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["SessionAuthentication"]
        N2["ConsumerAuthorization"]
        N3["WASMPluginServing"]
    end

    subgraph "CodeEntitySpace"
        GS["gatewayEnsureSession: gateway_ensure_session()"]
        GA["gatewayApiConsumer: gateway_create_consumer()"]
        AR["gatewayApiRoutes: gateway_authorize_routes()"]
        PS["startElementWebScript: start-element-web.sh"]
    end

    N1 --> GS
    GS -- "POST /session/login" --> HIGRESS["HigressConsoleAPI: 8001"]
    N2 --> GA
    GA -- "POST /v1/consumers" --> HIGRESS
    AR -- "Updates allowedConsumers" --> HIGRESS
    N3 --> PS
    PS -- "Serves WASM plugins" --> ENVOY["EnvoyProxy"]
```
Sources: [manager/scripts/lib/gateway-api.sh:1-179](), [manager/scripts/init/start-element-web.sh:122-141]()

---

## Tuwunel Matrix Homeserver

Tuwunel (a high-performance `conduwuit` fork) serves as the communication backbone for all agent-to-agent and human-to-agent interactions [manager/scripts/init/start-tuwunel.sh:1-32]().

### Configuration Parameters
Tuwunel reads environment variables prefixed with `CONDUWUIT_` [manager/scripts/init/start-tuwunel.sh:7-27]():
- `CONDUWUIT_SERVER_NAME`: Sets the server domain name (`AGENTTEAMS_MATRIX_DOMAIN`) [manager/scripts/init/start-tuwunel.sh:7]().
- `CONDUWUIT_DATABASE_PATH`: Set to `/data/tuwunel` [manager/scripts/init/start-tuwunel.sh:8]().
- `CONDUWUIT_PORT`: Bound to `6167` [manager/scripts/init/start-tuwunel.sh:10]().
- `CONDUWUIT_REGISTRATION_TOKEN`: Configured using `AGENTTEAMS_REGISTRATION_TOKEN` to enable single-step user registration without UIAA flows [manager/scripts/init/start-tuwunel.sh:11-12]() [manager/scripts/init/start-tuwunel.sh:29-30]().
- **Lifecycle Cleanup**: `CONDUWUIT_DELETE_ROOMS_AFTER_LEAVE=true` and `CONDUWUIT_FORGET_FORCED_UPON_LEAVE=true` ensure that when an agent or user leaves or is recreated, rooms collapse and old history is purged so the same-named entity starts with a clean slate [manager/scripts/init/start-tuwunel.sh:22-27]().
- **Display Name & Caching**: Disables the default new-user suffix (`CONDUWUIT_NEW_USER_DISPLAYNAME_SUFFIX=""`) to preserve exact names, and increases cache capacity via `CONDUWUIT_CACHE_CAPACITY_MODIFIER="2.0"` to mitigate RocksDB thrashing [manager/scripts/init/start-tuwunel.sh:16-20]().

Sources: [manager/scripts/init/start-tuwunel.sh:1-32]()

---

## MinIO Object Storage & Sync Mechanics

MinIO provides S3-compatible storage for persistent files like `AGENTS.md`, `SOUL.md`, task definitions, and shared workspace files.

### Client Wrapper & Verification Helpers
- **MinIO Integration Helpers**: Test suites utilize `tests/lib/minio-client.sh` to execute `mc` verification commands inside manager/worker containers without exposing ports to the host [tests/lib/minio-client.sh:1-62]().
- **Core Functions**: `minio_setup()`, `minio_file_exists()`, `minio_read_file()`, and `minio_wait_for_file()` interact with MinIO storage prefixes (`STORAGE_PREFIX`) via `exec_in_manager` [tests/lib/minio-client.sh:12-61]().

Sources: [tests/lib/minio-client.sh:1-62]()

---

## Element Web & Manager Console Proxy

Nginx inside the manager container serves Element Web, the Manager Console reverse proxy, and the Higress WASM plugin server [manager/scripts/init/start-element-web.sh:1-146]().

### Reverse Proxy & Auto-Login Injection
- **Element Web (`port 8088`)**: Configured via `config.json` pointing to the Matrix homeserver URL. A browser compatibility bypass script (`browser-bypass.js`) is injected via Nginx `sub_filter` to set `mx_accepts_unsupported_browser=true` in `window.localStorage` without violating Content Security Policy (`script-src 'self'`) [manager/scripts/init/start-element-web.sh:11-48]().
- **Manager Console Proxy (`port 18888`)**:
  - *OpenClaw Runtime Mode*: Proxies requests to `127.0.0.1:18799` and automatically injects an inline script via `sub_filter` that sets `location.hash` with `#token=<AGENTTEAMS_MANAGER_GATEWAY_KEY>`, achieving seamless auto-login across OpenClaw UI versions [manager/scripts/init/start-element-web.sh:59-93]().
  - *CoPaw Runtime Mode*: Acts as a plain reverse proxy [manager/scripts/init/start-element-web.sh:94-110]().
- **WASM Plugin Server (`port 8002`)**: Serves WASM modules (`/usr/share/nginx/html`) to Envoy on both IPv4 and IPv6 loopback [manager/scripts/init/start-element-web.sh:122-141]().

Sources: [manager/scripts/init/start-element-web.sh:1-146]()

---

## Port Mapping & Internal Network

| Component | Port | Internal Domain (Local) | Implementation Script / Program |
| :--- | :--- | :--- | :--- |
| **Higress Console** | `8001` | `127.0.0.1:8001` | `start-console.sh` (supervisord) |
| **Higress WASM Server** | `8002` | `localhost:8002` | `start-element-web.sh` |
| **MinIO API** | `9000` | `fs-local.agentteams.io` | `start-minio.sh` (supervisord) |
| **Tuwunel Homeserver** | `6167` | `127.0.0.1:6167` | `start-tuwunel.sh` |
| **Element Web UI** | `8088` | `matrix-client-local.agentteams.io` | `start-element-web.sh` |
| **Manager Console** | `18888` | `console-local.agentteams.io` | `start-element-web.sh` |
| **Controller API** | `8090` | `127.0.0.1:8090` | `agentteams-controller` |

Sources: [manager/scripts/init/start-element-web.sh:39-141](), [manager/supervisord.conf:1-142]()

---

# Page: Security & Credential Model

# Security & Credential Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/internal/auth/authorizer.go](agentteams-controller/internal/auth/authorizer.go)
- [agentteams-controller/internal/auth/authorizer_test.go](agentteams-controller/internal/auth/authorizer_test.go)
- [agentteams-controller/internal/server/http.go](agentteams-controller/internal/server/http.go)
- [agentteams-controller/internal/server/resource_handler_l2_update_test.go](agentteams-controller/internal/server/resource_handler_l2_update_test.go)
- [agentteams-controller/internal/server/worker_approval.go](agentteams-controller/internal/server/worker_approval.go)
- [agentteams-controller/internal/server/worker_approval_test.go](agentteams-controller/internal/server/worker_approval_test.go)
- [copaw/scripts/copaw-worker-entrypoint.sh](copaw/scripts/copaw-worker-entrypoint.sh)
- [copaw/tests/test_copaw_worker_entrypoint.py](copaw/tests/test_copaw_worker_entrypoint.py)
- [docs/design/l2-worker-scoped-write.md](docs/design/l2-worker-scoped-write.md)
- [docs/usage/project-workflow-api.md](docs/usage/project-workflow-api.md)
- [docs/zh-cn/usage/project-workflow-api.md](docs/zh-cn/usage/project-workflow-api.md)
- [shared/lib/oss-credentials.sh](shared/lib/oss-credentials.sh)
- [shared/tests/test-oss-credentials.sh](shared/tests/test-oss-credentials.sh)
- [worker/README.md](worker/README.md)

</details>



The purpose of this page is to document the security architecture of AgentTeams, covering Consumer Tokens, Higress `key-auth`, STS credential rotation, the controller-side authentication and authorization middleware (`auth.Authorizer`, `MatrixTokenAuthenticator`), the credential-provider sidecar, worker tool-approval controls, and how fine-grained role-based access control (RBAC) and worker-scoped updates are enforced across the platform.

## Gateway Security: Consumer Tokens & Higress

The **Higress AI Gateway** acts as the primary ingress point for all communication into and across the AgentTeams cluster. It enforces strict request validation via a `key-auth` mechanism managed by the controller.

1. **Consumer Tokens**: Every Worker and Manager is assigned a distinct identity. Within the gateway configuration, these are registered as distinct consumers [manager/scripts/init/setup-higress.sh:127-128]().
2. **Key-Auth Plugin**: Higress validates the `Authorization: Bearer <key>` header on incoming requests. The Manager's static gateway key is governed by `AGENTTEAMS_MANAGER_GATEWAY_KEY` [manager/scripts/init/setup-higress.sh:128-128]().
3. **Route Isolation**: The controller statically configures consumer-to-route bindings during first-boot initialization using helper functions in setup scripts [manager/scripts/init/setup-higress.sh:40-77](), [manager/scripts/init/setup-higress.sh:99-101]().
4. **TokenReview & Authentication Middleware**: Requests hitting the controller are intercepted by authentication and authorization layers under `internal/auth`, verifying that the resulting `CallerIdentity` holds valid permissions for the targeted resource [agentteams-controller/internal/auth/authorizer.go:41-62]().

Sources: [manager/scripts/init/setup-higress.sh:40-77](), [manager/scripts/init/setup-higress.sh:126-128](), [agentteams-controller/internal/auth/authorizer.go:41-62]()

## RBAC & The Authorizer Model

AgentTeams implements a role-based access control (RBAC) architecture inside the controller-plane to govern operations across Humans, Managers, Team Leaders, and Workers.

1. **Roles**: The system defines distinct permission roles: `RoleAdmin`, `RoleManager`, `RoleTeamLeader`, `RoleHuman`, and `RoleWorker` [agentteams-controller/internal/auth/authorizer.go:46-61]().
2. **Authorizer Enforcement**: The `Authorizer.Authorize` method evaluates an `AuthzRequest` against a parsed `CallerIdentity` [agentteams-controller/internal/auth/authorizer.go:41-44]().
3. **Team Scoping**: For non-admin roles such as `RoleTeamLeader` and `RoleHuman`, the authorizer leverages `requireSameTeam` to enforce isolation [agentteams-controller/internal/auth/authorizer.go:74-149](). This guarantees callers can only interact with resources contained within their assigned `accessibleTeams` scope [agentteams-controller/internal/auth/authorizer.go:74-118]().
4. **L2 Human Worker-Scoped Updates**: L2 humans (`Human` CR with `permissionLevel: 2`) may update workers within their accessible teams, governed by `ResourceHandler.checkHumanWorkerUpdate` which enforces a strict field whitelist (allowing public catalog `skills` updates while rejecting credential-bearing surfaces like `remoteSkills` and `mcpServers`) [docs/design/l2-worker-scoped-write.md:8-58]().

Sources: [agentteams-controller/internal/auth/authorizer.go:41-149](), [agentteams-controller/internal/auth/authorizer_test.go:5-103](), [docs/design/l2-worker-scoped-write.md:8-58]()

## Worker Tool Approval Controls

Each QwenPaw worker profile carries an `approval_level` that governs tool execution security boundaries [agentteams-controller/internal/server/worker_approval.go:5-14]().

1. **Approval Levels**: Supported levels include `STRICT` (every tool requires approval), `SMART` (low-risk tools auto-allowed), `AUTO` (only guarded tools require approval), and `OFF` (guard disabled) [agentteams-controller/internal/server/worker_approval.go:8-10](), [agentteams-controller/internal/server/worker_approval.go:99-104]().
2. **Controller Proxying**: The controller exposes `/api/v1/workers/{name}/approval` via `ApprovalHandler` to allow scoped L2 humans to read and update tool approval levels for workers in their own teams [agentteams-controller/internal/server/worker_approval.go:15-22](), [agentteams-controller/internal/server/worker_approval.go:106-117]().
3. **Safe-Write Pattern**: Updates use a read-modify-write pattern against the worker's `/workspace/running-config` endpoint to guarantee full-object round-tripping and validation prior to committing changes [agentteams-controller/internal/server/worker_approval.go:23-29](), [agentteams-controller/internal/server/worker_approval.go:71-93]().

Sources: [agentteams-controller/internal/server/worker_approval.go:5-37](), [agentteams-controller/internal/server/worker_approval.go:71-117]()

## STS Credential Rotation & mc-wrapper

Workers frequently interact with object storage (MinIO or Alibaba Cloud OSS) for file synchronization (`FileSync`). To eliminate hardcoded administrative credentials, AgentTeams uses a **Security Token Service (STS)** rotation model.

1. **Credential Provider Sidecar**: In cloud environments, the controller communicates with cloud RAM providers to mint temporary STS tokens.
2. **STS Endpoint**: Workers execute HTTP requests against the controller's `/api/v1/credentials/sts` route [shared/lib/oss-credentials.sh:94-96](). The controller validates the caller's bearer token and returns temporary credentials (`access_key_id`, `access_key_secret`, and `security_token`) [shared/lib/oss-credentials.sh:107-110]().
3. **Lazy Refresh**: The `ensure_mc_credentials` function inspects cached credentials stored at `/tmp/mc-oss-credentials.env`, evaluating whether they are within the refresh margin (default 10 minutes) prior to initiating a new token acquisition request [shared/lib/oss-credentials.sh:19-20](), [shared/lib/oss-credentials.sh:155-168](), [shared/lib/oss-credentials.sh:179-199]().
4. **mc-wrapper Interception**: The `mc-wrapper.sh` script is symlinked to `/usr/local/bin/mc` inside worker images. It intercepts all object storage client invocations to guarantee credentials are fresh by calling `ensure_mc_credentials` before delegating to the underlying binary.

### Data Flow: STS Credential Acquisition

Title: "Worker STS Token Flow"
```mermaid
sequenceDiagram
    participant W as "WorkerContainer [mc-wrapper.sh]"
    participant L as "OssCredentialsLib [oss-credentials.sh]"
    participant C as "ControllerServer [/api/v1/credentials/sts]"
    participant P as "CredentialProviderSidecar"

    W->>L: "ensure_mc_credentials()"
    L->>L: "_oss_ensure_refresh()"
    Note right of L: "Check _OSS_CRED_FILE expiry"
    L->>C: "POST /api/v1/credentials/sts (Bearer Token)"
    C->>P: "Resolve temporary STS credentials"
    P-->>C: "AK/SK/Token bundle"
    C-->>L: "JSON payload response"
    L->>L: "Update _OSS_CRED_FILE (chmod 600)"
    L-->>W: "Export MC_HOST_agentteams"
    W->>W: "exec mc.bin"
```
Sources: [shared/lib/oss-credentials.sh:83-149](), [shared/lib/oss-credentials.sh:155-168]()

## ServiceAccount & Token Lifecycle Management

To ensure long-lived reliability in containerized deployments, runtime environments handle ServiceAccount and bearer token rotation seamlessly without requiring container restarts.

1. **Token Resolution**: The `_oss_resolve_bearer` helper function prioritizes `AGENTTEAMS_AUTH_TOKEN`, falling back transparently to read from file paths specified via `AGENTTEAMS_AUTH_TOKEN_FILE` [shared/lib/oss-credentials.sh:29-39]().
2. **Entrypoint Bootstrap**: Worker entrypoints (such as `copaw-worker-entrypoint.sh` and OpenClaw startup scripts) source `agentteams-env.sh` to initialize storage credentials before invoking target worker processes [copaw/scripts/copaw-worker-entrypoint.sh:21-21]().
3. **Provider Selection**: Cloud-mode STS requests are conditioned on `AGENTTEAMS_STORAGE_PROVIDER` being explicitly configured to `oss`, ensuring local MinIO deployments continue using static keys safely [shared/lib/oss-credentials.sh:160-162]().

Sources: [shared/lib/oss-credentials.sh:29-39](), [shared/lib/oss-credentials.sh:160-162](), [copaw/scripts/copaw-worker-entrypoint.sh:21-21]()

## Code Entity Mapping & Architecture Diagram

Title: "Security Enforcement Components"
```mermaid
graph TD
    subgraph "AgentTeamsController [Control Plane]"
        AZ["Authorizer [authorizer.go]"]
        RH["ResourceHandler [resource_handler.go]"]
        AH["ApprovalHandler [worker_approval.go]"]
        SS["HTTPServer [http.go]"]
    end

    subgraph "WorkerContainer [Data Plane]"
        MCW["McWrapper [mc-wrapper.sh]"]
        OSSL["OssCredentials [oss-credentials.sh]"]
        ENTRY["WorkerEntrypoint [copaw-worker-entrypoint.sh]"]
    end

    ENTRY -->|sources| OSSL
    MCW -->|calls| OSSL
    OSSL -->|POST /api/v1/credentials/sts| SS
    SS -->|routes to| RH
    RH -->|invokes| AZ
    AH -->|GET/PUT /workspace/running-config| QPAW["QwenPaw Worker App"]
```
Sources: [agentteams-controller/internal/server/http.go:68-112](), [agentteams-controller/internal/auth/authorizer.go:41-64](), [shared/lib/oss-credentials.sh:83-149](), [copaw/scripts/copaw-worker-entrypoint.sh:21-21](), [agentteams-controller/internal/server/worker_approval.go:71-93]()

## Summary of Protections

| Security Layer | Mechanism | Implementation Reference |
| :--- | :--- | :--- |
| **Transport Security** | Key-Auth | Higress `consumers` and `key-auth` plugin [manager/scripts/init/setup-higress.sh:127-128]() |
| **Storage Credentials** | STS Rotation | `oss-credentials.sh` via Controller `/api/v1/credentials/sts` [shared/lib/oss-credentials.sh:83-149]() |
| **Identity & Access** | RBAC | Controller `auth.Authorizer` enforcing Role/Team matrices [agentteams-controller/internal/auth/authorizer.go:41-64]() |
| **Resource Isolation** | Path & Field Scoping | `ResourceHandler` check policies and `requireSameTeam` [docs/design/l2-worker-scoped-write.md:22-52]() |
| **Tool Approval Controls** | Safe-Write Config Proxy | `ApprovalHandler` running-config round-trip [agentteams-controller/internal/server/worker_approval.go:23-37]() |
| **Credential Lifetime** | Lazy Refresh | 10-minute expiration margin check (`_OSS_CRED_REFRESH_MARGIN`) [shared/lib/oss-credentials.sh:19-20]() |

Sources: [shared/lib/oss-credentials.sh:19-149](), [agentteams-controller/internal/auth/authorizer.go:41-64](), [manager/scripts/init/setup-higress.sh:126-128](), [docs/design/l2-worker-scoped-write.md:22-52](), [agentteams-controller/internal/server/worker_approval.go:23-37]()

---

# Page: File Synchronization & Storage

# File Synchronization & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/Dockerfile.embedded](agentteams-controller/Dockerfile.embedded)
- [agentteams-controller/cmd/agt/main.go](agentteams-controller/cmd/agt/main.go)
- [agentteams-controller/cmd/agt/main_test.go](agentteams-controller/cmd/agt/main_test.go)
- [agentteams-controller/cmd/agt/project_cmd.go](agentteams-controller/cmd/agt/project_cmd.go)
- [agentteams-controller/internal/oss/client.go](agentteams-controller/internal/oss/client.go)
- [agentteams-controller/internal/oss/minio.go](agentteams-controller/internal/oss/minio.go)
- [copaw/src/copaw_worker/config.py](copaw/src/copaw_worker/config.py)
- [copaw/src/copaw_worker/health.py](copaw/src/copaw_worker/health.py)
- [copaw/src/copaw_worker/hooks/tools/filesync.py](copaw/src/copaw_worker/hooks/tools/filesync.py)
- [copaw/tests/test_filesync_tool.py](copaw/tests/test_filesync_tool.py)
- [copaw/tests/test_health.py](copaw/tests/test_health.py)
- [copaw/tests/test_worker_sync.py](copaw/tests/test_worker_sync.py)
- [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh](manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh)
- [manager/scripts/init/start-mc-mirror.sh](manager/scripts/init/start-mc-mirror.sh)
- [shared/lib/mc-mirror-scope.sh](shared/lib/mc-mirror-scope.sh)
- [shared/lib/merge-openclaw-config.sh](shared/lib/merge-openclaw-config.sh)
- [shared/lib/worker-file-sync.sh](shared/lib/worker-file-sync.sh)
- [shared/tests/test-mc-mirror-scope.sh](shared/tests/test-mc-mirror-scope.sh)
- [shared/tests/test-merge-openclaw-config.sh](shared/tests/test-merge-openclaw-config.sh)
- [shared/tests/test-worker-file-sync.sh](shared/tests/test-worker-file-sync.sh)

</details>



The purpose of this page is to document the bidirectional file synchronization and storage subsystem (**FileSync**) in AgentTeams. This subsystem leverages MinIO (S3-compatible) object storage and the `mc` (MinIO Client) CLI to ensure agent configurations, state, skills, and shared workspace data persist across container restarts and synchronize reliably between the Manager, the embedded Controller, and distributed Worker runtimes.

---

## System Architecture & Data Flow

AgentTeams implements a **Write-Push, Notify-Pull** synchronization model. The component or party that writes a file is responsible for pushing it to MinIO immediately via explicit client invocations, while background loops serve as a fallback safety net for convergence [manager/scripts/init/start-mc-mirror.sh:7-23]().

### Storage Layout
MinIO storage is partitioned into structured prefixes within the active bucket (`AGENTTEAMS_FS_BUCKET`) [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:12]():

| Path Prefix | Scope | Description |
|:---|:---|:---|
| `agents/<WORKER_NAME>/` | Worker-Specific | Worker configuration (`openclaw.json`), system prompts (`SOUL.md`, `AGENTS.md`), and custom skills [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:33]() |
| `shared/` | Global/Team | Shared knowledge bases, tasks, and project coordination files [manager/scripts/init/start-mc-mirror.sh:59-61]() |
| `agentteams-config/` | Control Plane | Declarative custom resource YAML files managed via the controller [manager/scripts/init/start-mc-mirror.sh:63-66]() |

Sources: [manager/scripts/init/start-mc-mirror.sh:7-66](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:12]()

### Component Interactions

The following diagram illustrates how control-plane operators and worker runtimes interact with object storage using synchronization primitives, mapping natural language concepts directly to code entities (`agentteams_mirror_initial`, `worker_sync_push_once`, `merge_openclaw_config`).

**Diagram: Storage Synchronization Data Flow**
```mermaid
graph TD
    subgraph "ControlPlaneNode"
        Controller["agentteams-controller"] -- "Writes YAML" --> MinIO["MinIO"]
        MirrorInit["agentteams_mirror_initial"] -- "mc mirror" --> ManagerFS["/root/agentteams-fs/"]
    end

    subgraph "ObjectStorage"
        MinIO
    end

    subgraph "WorkerRuntimePod"
        WorkerEntry["copaw_worker.worker.Worker.start"] -- "mirror_all" --> WorkerWorkspace["~/.agentteams-worker/"]
        PushLoop["worker_sync_push_once"] -- "Local -> Remote" --> MinIO
        MinIO -- "Remote -> Local" --> SyncLoop["agentteams-sync.sh"]
        SyncLoop -- "merge_openclaw_config" --> WorkerWorkspace
    end

    Controller:::code
    MirrorInit:::code
    WorkerEntry:::code
    PushLoop:::code
    SyncLoop:::code

    classDef code font-family:monospace
```
Sources: [copaw/src/copaw_worker/sync.py:7-20](), [manager/scripts/init/start-mc-mirror.sh:7-25](), [shared/lib/mc-mirror-scope.sh:4-18](), [shared/lib/worker-file-sync.sh:50-112]()

---

## Implementation Details

### Push/Pull Loops & File Sync Runtimes
Synchronization routines are split between shell script libraries (`shared/lib/worker-file-sync.sh`, `manager/scripts/init/start-mc-mirror.sh`) and Python-based worker packages (`copaw-worker`).

*   **`worker_sync_push_once()`**: Evaluates local modifications in the worker workspace against a watermark (`last-successful-push`). It skips manager-owned or volatile files defined in `worker_sync_should_push()` (such as `openclaw.json`, `credentials/*`, and lock files) [shared/lib/worker-file-sync.sh:23-34](). If the changed file count exceeds `AGENTTEAMS_WORKER_SYNC_MIRROR_THRESHOLD` (default: 128), it collapses individual uploads into a single `worker_sync_mirror_all()` operation [shared/lib/worker-file-sync.sh:50-104]().
*   **Controller Config Watch**: The embedded controller script periodically mirrors `agentteams-config/` every 10 seconds using `mc mirror` with `--newer-than "15s"` [manager/scripts/init/start-mc-mirror.sh:88-93]().
*   **Scope Filtering (`mc-mirror-scope.sh`)**: `agentteams_mirror_initial()` and `agentteams_mirror_fallback()` adapt their behavior based on `AGENTTEAMS_MC_MIRROR_SCOPE`. In `controller` scope, mirroring is strictly limited to `agentteams-config/`, avoiding heavy worker data synchronization [shared/lib/mc-mirror-scope.sh:1-27]().

Sources: [manager/scripts/init/start-mc-mirror.sh:76-110](), [shared/lib/mc-mirror-scope.sh:1-27](), [shared/lib/worker-file-sync.sh:23-112]()

### Configuration Merging Strategy
To prevent remote control-plane updates from overwriting local runtime customizations (such as authentication tokens or tool paths), configuration files use a strict **local-first merge strategy** implemented in `merge_openclaw_config()` via `jq` [shared/lib/merge-openclaw-config.sh:24-72]().

*   **Remote Override**: `models` and `gateway` configurations are replaced from remote data when present [shared/lib/merge-openclaw-config.sh:46-47]().
*   **Local Preservation**: `channels.matrix.accessToken` always retains the local value to preserve active session login state after restarts [shared/lib/merge-openclaw-config.sh:51-53]().
*   **Plugin Deep-Merge**: `plugins.entries` are merged with local keys winning conflicts, while `plugins.load.paths` are merged as a deduplicated set union [shared/lib/merge-openclaw-config.sh:54-63]().

Sources: [shared/lib/merge-openclaw-config.sh:24-72]()

---

## Security & Credentials (`mc`-Wrapper & STS)

MinIO operations depend on the `mc` (MinIO Client) binary configured with host aliases via `_ensure_alias()` or `ensure_mc_credentials()` [copaw/tests/test_worker_sync.py:39-51](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:24](). In cloud environments utilizing Security Token Service (STS) or OSS providers, credentials are dynamically resolved.

1.  **Credential Acquisition**: `ensure_mc_credentials()` fetches temporary access keys and session tokens [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:24]().
2.  **Alias Export**: Credentials populate the `MC_HOST_<alias>` environment variable containing connection parameters [copaw/tests/test_worker_sync.py:77-80]().
3.  **Fallback**: When STS is unavailable, static configuration parameters (`AGENTTEAMS_FS_ACCESS_KEY`) are utilized.

**Diagram: mc-wrapper Credential Resolution Sequence**
```mermaid
sequenceDiagram
    participant Worker as "copaw_worker.sync.FileSync"
    participant Creds as "ensure_mc_credentials"
    participant Controller as "agentteams-controller"
    participant Storage as "MinIO / OSS"

    Worker->>Creds: _ensure_alias() invokes credential provider
    Creds->>Controller: Request STS Token / Static Config
    Controller-->>Creds: Return access_key, secret_key, token
    Creds->>Creds: Export MC_HOST_agentteams
    Worker->>Storage: mc mirror / cat operations
```
Sources: [copaw/tests/test_worker_sync.py:24-89](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:20-25]()

---

## Skill & Configuration Synchronization

Custom skills and runtime plugins are synchronized into designated workspace paths using specialized tooling and scripts.

*   **Filesync Tool (`copaw_worker.hooks.tools.filesync`)**: Provides a native agent tool supporting `pull`, `push`, `stat`, and `list` actions against shared paths (`shared/`, `global-shared/`) [copaw/src/copaw_worker/hooks/tools/filesync.py:162-209]().
*   **Worker Sync Script (`agentteams-sync.sh`)**: Executed on-demand when agents receive notification events, backing up local files, performing a targeted `mc mirror`, executing `merge_openclaw_config()`, and resetting execution permissions on skill scripts [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:26-52]().

Sources: [copaw/src/copaw_worker/hooks/tools/filesync.py:162-209](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:1-52]()

---

## Sync Loops Summary Table

| Loop Type | Frequency | Direction | Target Files | Implementation Function |
|:---|:---|:---|:---|:---|
| **Initial Pull** | Startup | Remote → Local | Full workspace | `agentteams_mirror_initial` [shared/lib/mc-mirror-scope.sh:4-18]() |
| **Config Pull** | Runtime | Remote → Local | `openclaw.json`, `skills/` | `agentteams-sync.sh` [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:33-35]() |
| **State Push** | Event-driven / periodic | Local → Remote | `SOUL.md`, sessions | `worker_sync_push_once` [shared/lib/worker-file-sync.sh:50-112]() |
| **Config Watch** | 10s | Remote → Local | `agentteams-config/` | `start-mc-mirror.sh` [manager/scripts/init/start-mc-mirror.sh:88-94]() |
| **Fallback Pull** | 5m | Remote → Local | Full workspace | `agentteams_mirror_fallback` [shared/lib/mc-mirror-scope.sh:20-27]() |

Sources: [manager/scripts/init/start-mc-mirror.sh:88-110](), [shared/lib/mc-mirror-scope.sh:4-27](), [shared/lib/worker-file-sync.sh:50-112]()

---

# Page: agentteams-controller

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

# Page: CRDs & Reconcilers

# CRDs & Reconcilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/api/v1beta1/types.go](agentteams-controller/api/v1beta1/types.go)
- [agentteams-controller/config/crd/humans.agentteams.io.yaml](agentteams-controller/config/crd/humans.agentteams.io.yaml)
- [agentteams-controller/internal/controller/member_reconcile.go](agentteams-controller/internal/controller/member_reconcile.go)
- [agentteams-controller/internal/controller/member_reconcile_test.go](agentteams-controller/internal/controller/member_reconcile_test.go)
- [agentteams-controller/internal/controller/team_controller.go](agentteams-controller/internal/controller/team_controller.go)
- [agentteams-controller/internal/controller/team_controller_test.go](agentteams-controller/internal/controller/team_controller_test.go)
- [agentteams-controller/internal/controller/worker_controller.go](agentteams-controller/internal/controller/worker_controller.go)
- [agentteams-controller/internal/controller/worker_controller_test.go](agentteams-controller/internal/controller/worker_controller_test.go)
- [agentteams-controller/internal/server/worker_workspace_files.go](agentteams-controller/internal/server/worker_workspace_files.go)
- [agentteams-controller/internal/server/worker_workspace_files_test.go](agentteams-controller/internal/server/worker_workspace_files_test.go)
- [agentteams-controller/internal/service/deployer.go](agentteams-controller/internal/service/deployer.go)
- [agentteams-controller/internal/service/deployer_test.go](agentteams-controller/internal/service/deployer_test.go)
- [agentteams-controller/internal/service/interfaces.go](agentteams-controller/internal/service/interfaces.go)
- [helm/agentteams/crds/humans.agentteams.io.yaml](helm/agentteams/crds/humans.agentteams.io.yaml)
- [manager/agent/skills/matrix-server-management/SKILL.md](manager/agent/skills/matrix-server-management/SKILL.md)
- [manager/agent/skills/matrix-server-management/references/api-reference.md](manager/agent/skills/matrix-server-management/references/api-reference.md)

</details>



This page provides a deep dive into the Custom Resource Definitions (CRDs) and the reconciliation logic within the `agentteams-controller`. The controller manages the lifecycle of AI agents and human users by converging the state of four primary resources: **Worker**, **Team**, **Human**, and **Manager**.

Sources: `[agentteams-controller/internal/controller/worker_controller.go:48-90](), [agentteams-controller/internal/controller/team_controller.go:37-60]()`

---

## Core Resource Definitions

The `agentteams.io/v1beta1` API group defines the declarative schema for the platform `[agentteams-controller/api/v1beta1/types.go:11-12]()`. All resources support standard `kubectl` short names like `wk` (Worker), `tm` (Team), `hm` (Human), and `mgr` (Manager).

### Worker
The basic execution unit in AgentTeams. A Worker represents a single AI agent running in a container with its own Matrix communication account and MinIO storage space `[agentteams-controller/api/v1beta1/types.go:171-176]()`.
*   **Spec Fields**: Includes `model`, `runtime` (openclaw, copaw, qwenpaw, hermes, openhuman), `soul` (personality), `agents` (behavior), `skills`, `mcpServers`, and `deployMode` `[agentteams-controller/api/v1beta1/types.go:178-210]()`.
*   **Runtime Fallback**: If `spec.runtime` is omitted, the controller uses a default sourced from `AGENTTEAMS_DEFAULT_WORKER_RUNTIME` (`Config.DefaultWorkerRuntime`) or falls back to `openclaw` `[agentteams-controller/internal/controller/team_controller.go:44-51]()`.
*   **DeployMode**: `spec.deployMode` supports `Local` (default), `Remote`, and `Edge`. `Edge` mode triggers specialized credential issuance for external hosts `[agentteams-controller/api/v1beta1/types.go:148-152]()`.

### Team
A collaborative unit mapping to enterprise team structures. It references one **Team Leader** and multiple **Workers**.
*   **Worker-CR-Owned Lifecycle**: Teams reference existing standalone Worker CRs via `spec.workerMembers`. This allows Workers to exist independently of any specific team `[agentteams-controller/api/v1beta1/types.go:242-245]()`.
*   **Roles**: Each member must have a `role` of either `team_leader` or `worker` `[agentteams-controller/internal/controller/member_reconcile.go:35-39]()`.
*   **Indexing**: The controller uses field indexers like `spec.workerMembers.name` to resolve team membership efficiently `[agentteams-controller/internal/controller/team_controller.go:31-33]()`.

### Human
Represents a real user with specific identity sources.
*   **Identity Resolution**: The `humanidentity.ResolveHuman` helper maps human specs to Matrix identities, supporting external SSO sources and AppService-based login `[agentteams-controller/internal/controller/team_controller.go:125-136]()`.

### Manager
The central coordinator agent. It is reconciled using the `ManagerReconciler`, implementing a similar pipeline to Workers but with specialized management skills `[agentteams-controller/api/v1beta1/types.go:212-220]()`.

Sources: `[agentteams-controller/api/v1beta1/types.go:11-250](), [agentteams-controller/internal/controller/member_reconcile.go:32-39](), [agentteams-controller/internal/controller/team_controller.go:31-60]()`

---

## Reconciliation Pipeline Phases

The `WorkerReconciler` and `TeamReconciler` utilize a shared pipeline to converge a `MemberContext` `[agentteams-controller/internal/controller/member_reconcile.go:81-163]()`.

### 1. Infra Phase (`ReconcileMemberInfra`)
Provisions the identity and communication layer via the `service.WorkerProvisioner`.
*   **Matrix**: Registers accounts and creates Rooms. If `ExistingMatrixUserID` is present, it refreshes credentials `[agentteams-controller/internal/controller/member_reconcile.go:118-121]()`.
*   **Storage**: Preserves scoped team storage access via `AnnotationWorkerTeamName` `[agentteams-controller/internal/controller/worker_controller_test.go:130-132]()`.
*   **Membership Convergence**: To fix room membership issues where workers remained in an "invited" state, the reconciler now performs an explicit `JoinRoomAs` call after the `InviteToRoom` invitation `[agentteams-controller/internal/service/interfaces.go:53-56]()`.

Sources: `[agentteams-controller/internal/controller/member_reconcile.go:81-163](), [agentteams-controller/internal/service/interfaces.go:17-64]()`

### 2. Config Phase (`ReconcileMemberConfig`)
Prepares the agent's runtime environment via the `service.WorkerDeployer`.
*   Generates runtime configuration files (e.g., `openclaw.json`) and pushes `SOUL.md`/`AGENTS.md` to object storage `[agentteams-controller/internal/service/interfaces.go:70-74]()`.
*   **QwenPaw 2.0**: For QwenPaw runtimes, the phase reconciles `runtime.yaml` which the worker daemon polls `[agentteams-controller/internal/service/deployer.go:71-77]()`.

Sources: `[agentteams-controller/internal/service/interfaces.go:66-87](), [agentteams-controller/internal/service/deployer.go:71-77]()`

### 3. Container Phase (`ReconcileMemberContainer`)
Manages the execution environment using a `WorkerBackend` (Pod, Docker, or Sandbox).
*   **Sandbox Backend**: Uses OpenKruise-based deployments (`SandboxSet`). It includes logic for token refresh and jittered expiration `[agentteams-controller/internal/controller/member_reconcile.go:44-45]()`.
*   **SpecHash Idempotency**: The reconciler compares `AppliedSpecHash` against the current spec. If `SpecChanged` is true, the container is recreated `[agentteams-controller/internal/controller/member_reconcile.go:95-103]()`.

Sources: `[agentteams-controller/internal/controller/member_reconcile.go:44-103]()`

### 4. Expose Phase (`ReconcileMemberExpose`)
Configures network ingress via the Higress gateway for ports defined in `spec.expose` `[agentteams-controller/internal/service/interfaces.go:25-25]()`.

Sources: `[agentteams-controller/internal/service/interfaces.go:25-25]()`

---

## Mapping: Natural Language to Code Entities

### Code Identity Mapping

| Natural Language Space | Code Entity Space |
|------------------------|-------------------|
| "Worker Definition" | `v1beta1.Worker` `[agentteams-controller/api/v1beta1/types.go:171-176]()` |
| "Team Definition" | `v1beta1.Team` `[agentteams-controller/api/v1beta1/types.go:226-231]()` |
| "Leader Role" | `RoleTeamLeader` `[agentteams-controller/internal/controller/member_reconcile.go:37-37]()` |
| "Worker Role" | `RoleTeamWorker` `[agentteams-controller/internal/controller/member_reconcile.go:38-38]()` |
| "Matrix Server" | `Tuwunel` `[manager/agent/skills/matrix-server-management/SKILL.md:8-8]()` |

Sources: `[agentteams-controller/api/v1beta1/types.go:171-231](), [agentteams-controller/internal/controller/member_reconcile.go:37-38](), [manager/agent/skills/matrix-server-management/SKILL.md:8-8]()`

### Reconciliation Flow (Natural Language to Code)

Title: "Reconciliation Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeamYAMLspecWorkerMembers"] --> B["LeaderWorkerCR"]
        A --> C["MemberWorkerCR"]
    end

    subgraph "CodeEntitySpace"
        D["TeamReconcilerReconcile"] --> E["reconcileTeamNormal"]
        E --> F["MemberContextRoleRoleTeamLeader"]
        E --> G["MemberContextRoleRoleTeamWorker"]
        F --> H["ReconcileMemberInfra"]
        G --> H
        H --> I["serviceWorkerProvisionerProvisionWorker"]
        I --> I2["serviceWorkerProvisionerJoinRoomAs"]
        E --> J["ReconcileMemberContainer"]
        J --> K["backendWorkerBackendCreate"]
    end

    B -.-> F
    C -.-> G
```

Sources: `[agentteams-controller/internal/controller/team_controller.go:68-105](), [agentteams-controller/internal/controller/member_reconcile.go:33-39](), [agentteams-controller/internal/service/interfaces.go:56-56]()`

---

## Data Flow: Resource Reconciliation

Title: "Component Interaction"
```mermaid
graph LR
    subgraph "ControllerLoop"
        CR["WorkerTeamCR"] --> RECON["ReconcilerReconcile"]
        RECON --> MCTX["MemberContext"]
    end

    subgraph "Phase1InfraWorkerProvisioner"
        MCTX --> MX["matrixClientAccountRoom"]
        MCTX --> GW["gatewayClientConsumerRoute"]
    end

    subgraph "Phase2ConfigWorkerDeployer"
        MCTX --> OSS["ossStorageAdminClientSync"]
        OSS --> CFG["openclawJsonRuntimeYaml"]
    end

    subgraph "Phase3ExecutionWorkerBackend"
        MCTX --> BACK["backendRegistryResolve"]
        BACK --> POD["corev1PodSandboxSetDocker"]
    end
```

Sources: `[agentteams-controller/internal/controller/member_reconcile.go:81-163](), [agentteams-controller/internal/service/interfaces.go:17-83]()`

---

## SpecHash-Based Idempotency

The controller uses a hash-based mechanism to detect changes and avoid unnecessary container restarts.

1.  **Detection**: `MemberContext.SpecChanged` is computed as desired pod hash != status.specHash `[agentteams-controller/internal/controller/member_reconcile.go:95-103]()`.
2.  **Hashing**: Deterministic hashing is applied to the spec using FNV-1a `[agentteams-controller/internal/controller/member_reconcile.go:8-8]()`.
3.  **Persistence**: The `AppliedSpecHash` is written to the CR status after all phases succeed `[agentteams-controller/internal/controller/member_reconcile.go:104-108]()`.

Sources: `[agentteams-controller/internal/controller/member_reconcile.go:8-108](), [agentteams-controller/api/v1beta1/types.go:217-219]()`

---

## Advanced Features & Lifecycle

### Worker-CR-Owned Lifecycle & `spec.workerMembers`
Workers can operate independently as standalone CRs or be aggregated under a `Team` resource via `spec.workerMembers`. When referenced by a Team, the Team controller oversees team-specific assets (`ReconcileMemberInfra`, `ReconcileMemberConfig`) while leveraging existing standalone worker CR definitions.

Sources: `[agentteams-controller/api/v1beta1/types.go:242-245]()`

### Sandbox Backend
The Sandbox backend utilizes OpenKruise-based `SandboxSet` objects to execute isolated agent workloads. It integrates token refresh routines with randomized jitter windows to avoid stampede effects on credential exchange endpoints `[agentteams-controller/internal/controller/member_reconcile.go:44-45]()`.

Sources: `[agentteams-controller/internal/controller/member_reconcile.go:44-45]()`

### Edge DeployMode
`Edge` mode enables workers to run on external, edge-hosted hardware while remaining under the control plane's management. The controller issues a dedicated `ServiceAccount` token, allowing edge instances to authenticate with the controller REST API and pull configuration states from MinIO `[agentteams-controller/internal/service/interfaces.go:33-35](), [agentteams-controller/internal/controller/worker_controller.go:156-169]()`.

Sources: `[agentteams-controller/internal/service/interfaces.go:33-35](), [agentteams-controller/internal/controller/worker_controller.go:156-169]()`

### Team Room Membership Convergence
To resolve issues where invited agents stayed indefinitely in an `invited` state without joining Matrix rooms, the provisioning layer implements explicit, idempotent `InviteToRoom` followed by `JoinRoomAs` executions `[agentteams-controller/internal/service/interfaces.go:51-56]()`.

Sources: `[agentteams-controller/internal/service/interfaces.go:51-56]()`

---

# Page: REST API & CLI (agt)

# REST API & CLI (agt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/cmd/agt/apply.go](agentteams-controller/cmd/agt/apply.go)
- [agentteams-controller/cmd/agt/apply_test.go](agentteams-controller/cmd/agt/apply_test.go)
- [agentteams-controller/cmd/agt/create.go](agentteams-controller/cmd/agt/create.go)
- [agentteams-controller/cmd/agt/create_test.go](agentteams-controller/cmd/agt/create_test.go)
- [agentteams-controller/cmd/agt/update.go](agentteams-controller/cmd/agt/update.go)
- [agentteams-controller/cmd/agt/update_test.go](agentteams-controller/cmd/agt/update_test.go)
- [agentteams-controller/cmd/agt/worker_cmd.go](agentteams-controller/cmd/agt/worker_cmd.go)
- [agentteams-controller/internal/app/app.go](agentteams-controller/internal/app/app.go)
- [agentteams-controller/internal/controller/user_env.go](agentteams-controller/internal/controller/user_env.go)
- [agentteams-controller/internal/server/lifecycle_handler.go](agentteams-controller/internal/server/lifecycle_handler.go)
- [agentteams-controller/internal/server/lifecycle_handler_test.go](agentteams-controller/internal/server/lifecycle_handler_test.go)
- [agentteams-controller/internal/server/project_history_test.go](agentteams-controller/internal/server/project_history_test.go)
- [agentteams-controller/internal/server/resource_handler.go](agentteams-controller/internal/server/resource_handler.go)
- [agentteams-controller/internal/server/resource_handler_human_update_test.go](agentteams-controller/internal/server/resource_handler_human_update_test.go)
- [agentteams-controller/internal/server/resource_handler_test.go](agentteams-controller/internal/server/resource_handler_test.go)
- [agentteams-controller/internal/server/types.go](agentteams-controller/internal/server/types.go)
- [agentteams-controller/internal/server/worker_checkpoints.go](agentteams-controller/internal/server/worker_checkpoints.go)
- [agentteams-controller/internal/server/worker_checkpoints_test.go](agentteams-controller/internal/server/worker_checkpoints_test.go)
- [agentteams-controller/internal/service/worker_env.go](agentteams-controller/internal/service/worker_env.go)
- [agentteams-controller/internal/service/worker_env_test.go](agentteams-controller/internal/service/worker_env_test.go)
- [docs/design/humans-update-api.md](docs/design/humans-update-api.md)
- [docs/usage/resource-management.md](docs/usage/resource-management.md)
- [docs/zh-cn/usage/resource-management.md](docs/zh-cn/usage/resource-management.md)

</details>



## Purpose & Scope
This page covers the control plane's HTTP REST API exposed by `agentteams-controller` (listening on port 8090) [agentteams-controller/internal/app/app.go:28-29](), its declarative and imperative handlers (`ResourceHandler`, `LifecycleHandler`, `PackageHandler`, `CheckpointHandler`) [agentteams-controller/internal/server/resource_handler.go:29-42](), [agentteams-controller/internal/server/worker_checkpoints.go:61-75](), role-based authorization, and the `agt` CLI commands that wrap these endpoints [agentteams-controller/cmd/agt/create.go:15-25](), [agentteams-controller/cmd/agt/apply.go:16-39]().

---

## System Interaction Overview

The `agt` CLI and the REST API form the primary interface for managing the lifecycle of Workers, Teams, Humans, and Managers. The controller exposes an HTTP interface to allow external and internal components—such as the Manager Agent—to perform CRUD operations and declarative resource synchronization [agentteams-controller/internal/server/resource_handler.go:25-42]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how administrative intent flows from high-level commands into specific code entities and API routes.

**Diagram: Administrative Flow Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Create a new Python worker named bob'"]
        B["'Apply a team configuration from YAML'"]
        C["'Inspect worker checkpoints'"]
    end

    subgraph "CLILayer_agt_CLI"
        D["agt create worker --name bob --runtime qwenpaw"]
        E["agt apply -f team-setup.yaml"]
        F["agt get worker bob checkpoints graph"]
    end

    subgraph "CodeEntitySpace_agentteams_controller"
        G["POST /api/v1/workers"]
        H["POST /api/v1/apply (or PUT/POST endpoints)"]
        I["GET /api/v1/workers/{name}/checkpoints/{sub}"]
        J["ResourceHandler.CreateWorker"]
        K["ResourceHandler.UpdateWorker"]
        L["CheckpointHandler.proxyCheckpoint"]
        M["v1beta1.Worker"]
        N["v1beta1.Team"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
    H --> K
    I --> L
    J --> M
    K --> N
```
Sources: [agentteams-controller/cmd/agt/create.go:31-47](), [agentteams-controller/cmd/agt/apply.go:16-39](), [agentteams-controller/internal/server/resource_handler.go:73-131](), [agentteams-controller/internal/server/worker_checkpoints.go:108-158]()

---

## REST API (agentteams-controller)

The controller's REST API is the source of truth for platform state management. It handles the translation of API requests into Custom Resource (CR) manipulations within the backend, supporting both Docker-based and Kubernetes backends [agentteams-controller/internal/server/resource_handler.go:25-56]().

### Key Endpoints & CRUD Operations

The API is structured around core resource types: `Worker`, `Team`, `Human`, and `Manager` [agentteams-controller/internal/server/resource_handler.go:25-42](), [agentteams-controller/internal/server/types.go:7-124]().

| Method | Endpoint | Description | Implementation |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/workers` | Create a new standalone Worker | `ResourceHandler.CreateWorker` [agentteams-controller/internal/server/resource_handler.go:73-131]() |
| `GET` | `/api/v1/workers/{name}` | Get specific Worker status and spec | `ResourceHandler.GetWorker` [agentteams-controller/internal/server/resource_handler.go:133-169]() |
| `GET` | `/api/v1/workers` | List all Workers with team metadata | `ResourceHandler.ListWorkers` [agentteams-controller/internal/server/resource_handler.go:170-190]() |
| `PUT` | `/api/v1/workers/{name}` | Update an existing Worker resource | `ResourceHandler.UpdateWorker` [agentteams-controller/internal/server/resource_handler.go]() |
| `GET` | `/api/v1/workers/{name}/checkpoints/{sub}` | Proxy QwenPaw checkpoints (embedded only) | `CheckpointHandler.proxyCheckpoint` [agentteams-controller/internal/server/worker_checkpoints.go:108-158]() |

### Implementation Details: API Client & Authorization
The `agt` binary contains an `APIClient` that manages HTTP communication with the controller [agentteams-controller/cmd/agt/apply.go:57-57](). Requests are evaluated for permissions based on caller roles (`RoleAdmin`, `RoleManager`, `RoleTeamLeader`, `RoleHuman`, and `RoleWorker`) [agentteams-controller/internal/server/resource_handler.go:118-122]().

*   **Numeric Port Encoding:** `--expose` values are encoded as numeric JSON values rather than strings to prevent controller-side parsing errors [agentteams-controller/cmd/agt/create_test.go:15-34]().
*   **Phase Mapping:** The API returns standard lifecycle phases (`Pending`, `Running`, `Ready`, `Sleeping`, `Stopped`, or `Failed`) [agentteams-controller/cmd/agt/create.go:157-162]().
*   **Team Membership Context:** When fetching worker details, the `ResourceHandler` automatically injects team membership details by querying the owning `Team` CR [agentteams-controller/internal/server/resource_handler.go:145-150]().

Sources: [agentteams-controller/cmd/agt/apply.go:57-117](), [agentteams-controller/cmd/agt/create.go:83-107](), [agentteams-controller/internal/server/resource_handler.go:73-190]()

---

## agt CLI

The `agt` CLI is a unified binary used for administrative and lifecycle operations.

### Core Commands

#### 1. `agt apply`
Used for declarative management. It supports applying resources from YAML files or importing workers from ZIP packages [agentteams-controller/cmd/agt/apply.go:16-39]().
*   **ZIP Import:** `agt apply worker --name <name> --zip <file>.zip` extracts metadata from the ZIP manifest, uploads the package, and upserts the Worker resource [agentteams-controller/cmd/agt/apply.go:184-186]().
*   **YAML Application:** Supports multi-document YAML files, splitting them by `---` and performing `POST` (create) or `PUT` (update) based on resource existence [agentteams-controller/cmd/agt/apply.go:56-117]().

#### 2. `agt create` & `agt update`
Used for imperative operations.
*   **Worker Creation:** Supports flags for `--name`, `--model`, `--runtime`, `--soul`, `--skills`, and `--expose` [agentteams-controller/cmd/agt/create.go:132-145]().
*   **Runtime Support:** The CLI flags accept runtimes including `openclaw`, `copaw`, `qwenpaw`, `hermes`, `openhuman`, and `deepseek-harness` [agentteams-controller/cmd/agt/create.go:134-134](), [agentteams-controller/cmd/agt/update.go:96-96]().
*   **Polling for Ready:** The default behavior calls `waitForWorkerReady`, which polls the status endpoint until the phase is `Ready` or the timeout is reached [agentteams-controller/cmd/agt/create.go:148-176]().

Sources: [agentteams-controller/cmd/agt/create.go:31-146](), [agentteams-controller/cmd/agt/apply.go:16-205](), [agentteams-controller/cmd/agt/update.go:24-105]()

---

## Data Flow: CLI to Backend

The following diagram traces an `agt create worker` command from the terminal through the controller's internal logic.

**Diagram: CLI Request Lifecycle**
```mermaid
sequenceDiagram
    participant Admin
    participant CLI as "agt_CLI"
    participant API as "Controller_REST_API"
    participant Handler as "ResourceHandler"
    participant K8sClient as "client.Client"

    Admin->>CLI: agt create worker --name alice
    CLI->>API: POST /api/v1/workers {name: "alice", ...}
    API->>Handler: CreateWorker(r, w)
    Handler->>Handler: stampControllerLabel()
    Handler->>K8sClient: Create(ctx, worker)
    K8sClient-->>Handler: Success
    Handler-->>API: 201 Created (WorkerResponse)
    API-->>CLI: Worker JSON
    Note over CLI, API: If not --no-wait, poll status
    loop until Ready
        CLI->>API: GET /api/v1/workers/alice/status
        API->>CLI: Status Response {phase: "Ready"}
    end
    CLI->>Admin: Worker alice ready
```
Sources: [agentteams-controller/cmd/agt/create.go:103-128](), [agentteams-controller/cmd/agt/create.go:148-176](), [agentteams-controller/internal/server/resource_handler.go:73-131]()

---

## Resource Validation & Lifecycle Rules

The CLI and API enforce specific constraints to ensure stability and compatibility across different runtimes.

| Constraint | Description | Source |
| :--- | :--- | :--- |
| **Naming** | Names validated via regex (lowercase alphanumeric and hyphens) | [agentteams-controller/internal/server/worker_checkpoints.go:56-59]() |
| **Authorization** | Team leaders are restricted from creating infrastructure resources (Workers) | [agentteams-controller/internal/server/resource_handler.go:118-122]() |
| **Expose Ports** | Must be numeric integers (1-65535); duplicates rejected | [agentteams-controller/cmd/agt/create_test.go:36-74]() |
| **Worker Checkpoints** | Embedded mode proxies `graph` and `status` subpaths from QwenPaw workers at port 8088 | [agentteams-controller/internal/server/worker_checkpoints.go:51-54](), [agentteams-controller/internal/server/worker_checkpoints.go:100-102]() |

### Worker Checkpoint Proxying
In **embedded mode**, the `CheckpointHandler` proxies read-only requests to the worker's internal QwenPaw console [agentteams-controller/internal/server/worker_checkpoints.go:5-12]().
*   **Whitelist:** Only `graph` and `status` subpaths are permitted [agentteams-controller/internal/server/worker_checkpoints.go:51-54]().
*   **Port Resolution:** The proxy resolves the effective console port via `service.EffectiveWorkerConsolePort` to ensure it targets the correct container port [agentteams-controller/internal/server/worker_checkpoints.go:99-102]().

Sources: [agentteams-controller/internal/server/worker_checkpoints.go:29-158](), [agentteams-controller/internal/server/resource_handler.go:118-122]()

---

# Page: Backend Abstraction & Agent Deployment

# Backend Abstraction & Agent Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/internal/agentconfig/generator.go](agentteams-controller/internal/agentconfig/generator.go)
- [agentteams-controller/internal/agentconfig/generator_test.go](agentteams-controller/internal/agentconfig/generator_test.go)
- [agentteams-controller/internal/backend/docker.go](agentteams-controller/internal/backend/docker.go)
- [agentteams-controller/internal/backend/docker_test.go](agentteams-controller/internal/backend/docker_test.go)
- [agentteams-controller/internal/backend/interface.go](agentteams-controller/internal/backend/interface.go)
- [agentteams-controller/internal/config/config.go](agentteams-controller/internal/config/config.go)
- [agentteams-controller/internal/config/config_test.go](agentteams-controller/internal/config/config_test.go)
- [agentteams-controller/internal/oss/client_test.go](agentteams-controller/internal/oss/client_test.go)
- [agentteams-controller/internal/oss/minio_admin.go](agentteams-controller/internal/oss/minio_admin.go)
- [agentteams-controller/internal/service/runtime_config.go](agentteams-controller/internal/service/runtime_config.go)
- [agentteams-controller/test/testutil/mocks/backend.go](agentteams-controller/test/testutil/mocks/backend.go)
- [copaw/tests/test_bridge.py](copaw/tests/test_bridge.py)

</details>



## Purpose and Scope

The `agentteams-controller` acts as a unified control plane that abstracts underlying infrastructure environments (Kubernetes, Docker, and Sandbox execution contexts) and automates complex agent configuration lifecycles. This section details the `WorkerBackend` interface, the `Deployer` service responsible for file orchestration and object storage synchronization, the `agentconfig` package for generating runtime-specific configurations, the `runtime.yaml` projection contract, and model capability overrides.

Sources: [agentteams-controller/internal/backend/interface.go:1-60](), [agentteams-controller/internal/service/runtime_config.go:148-172]()

---

## WorkerBackend Interface

The `WorkerBackend` interface provides a normalized API for managing agent lifecycles regardless of the physical infrastructure [agentteams-controller/internal/backend/interface.go:154-185](). It enables the controller to treat Kubernetes Pods, Docker containers, and Sandbox environments as interchangeable "Workers".

### Supported Runtimes
The backend resolves effective worker runtimes using an hierarchical fallback chain: explicit request value > environment fallback (`AGENTTEAMS_DEFAULT_WORKER_RUNTIME` for workers, `AGENTTEAMS_MANAGER_RUNTIME` for managers) > `openclaw` [agentteams-controller/internal/backend/interface.go:61-97]().
*   `openclaw`: Node.js-based standard execution environment [agentteams-controller/internal/backend/interface.go:34]().
*   `copaw`: Python-based runtime framework [agentteams-controller/internal/backend/interface.go:35]().
*   `hermes`: Python-based runtime with SQLite state management [agentteams-controller/internal/backend/interface.go:36]().
*   `openhuman`: Rust-based high-performance runtime [agentteams-controller/internal/backend/interface.go:37]().
*   `qwenpaw`: Advanced Qwen-based runtime supporting desired-state `runtime.yaml` loops [agentteams-controller/internal/backend/interface.go:38](), [agentteams-controller/internal/backend/interface.go:69-71]().
*   `deepseek-harness`: Experimental DeepSeek harness runtime [agentteams-controller/internal/backend/interface.go:39]().

### Backend Implementations
1.  **Kubernetes Backend (`K8sBackend`)**: Maps Worker CRDs directly to Kubernetes Pods and associated service accounts.
2.  **Docker Backend (`DockerBackend`)**: Manages isolated worker containers over the local Docker Engine API unix socket [agentteams-controller/internal/backend/docker.go:35-54](). It automatically injects auth token files or environment variables [agentteams-controller/internal/backend/docker.go:136-158]() and configures fallback routes.
3.  **Sandbox Backend**: Integrates with OpenKruise-based sandbox sets and claim APIs for multi-tenant isolation [agentteams-controller/internal/backend/interface.go:42-49]().

### Deployment Flow: Natural Language to Code Entities

The following diagram tracks how a high-level orchestration intent translates into specific controller entities and infrastructure primitives.

**Diagram: Deployment Translation Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeployWorkerAlice"]
        B["CustomPodSpecOverlay"]
    end

    subgraph "CodeEntitySpace"
        C["WorkerReconciler"]
        D["DockerBackend.Create"]
        E["LoadAgentPodTemplate"]
        F["CreateRequest"]
        G["ResolveRuntime"]
    end

    subgraph "InfrastructureSpace"
        H["Container: agentteams-worker-alice"]
        I["ConfigMap: agentteams-controller"]
    end

    A --> C
    C -- "calls" --> G
    G -- "returns normalized runtime" --> D
    D -- "consumes" --> F
    B --> I
    I -- "read by" --> E
    D -- "calls" --> E
    E -- "projections" --> H
```
Sources: [agentteams-controller/internal/backend/interface.go:61-97](), [agentteams-controller/internal/backend/docker.go:35-54](), [agentteams-controller/internal/backend/docker.go:136-158]()

Sources: [agentteams-controller/internal/backend/interface.go:1-185](), [agentteams-controller/internal/backend/docker.go:35-158]()

---

## The Deployer Service & File Orchestration

The `Deployer` manages initial workspace bootstrapping, storing required system prompts (`SOUL.md`, `AGENTS.md`), and syncing configuration payloads to MinIO or object storage [agentteams-controller/internal/service/runtime_config.go:148-172]().

### Orchestration Sequence
1.  **Package Resolution**: Resolves external agent distribution packages via `PackageResolver`.
2.  **Inline Configuration**: Persists user-defined identities, souls, and agent metadata into the designated storage scope.
3.  **Configuration Generation**: Calls `agentconfig.Generator` to build runtime configuration structures (e.g., `openclaw.json`) [agentteams-controller/internal/agentconfig/generator.go:25-30]().
4.  **Storage Synchronization**: Pushes finalized state files (`AGENTS.md`, `SOUL.md`, `mcporter-servers.json`) to the worker's bucket prefix [agentteams-controller/internal/service/runtime_config.go:124-133]().
5.  **Runtime Projection**: For runtimes utilizing declarative synchronization loops (like `qwenpaw`), it writes a structured `runtime.yaml` file (`agents/<runtimeName>/runtime/runtime.yaml`) [agentteams-controller/internal/service/runtime_config.go:18-20]().

**Diagram: File Orchestration Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["WorkerCRDSpecRequest"]
        NL2["ExternalPackageURI"]
    end

    subgraph "CodeEntitySpace"
        PR["PackageResolver"]
        AC["agentconfig.Generator"]
        WI["InlineConfigAssembler"]
        RP["DeployMemberRuntimeConfig"]
    end

    subgraph "InfrastructureSpace"
        S1["agents/alice/SOUL.md"]
        S2["agents/alice/openclaw.json"]
        S3["agents/alice/AGENTS.md"]
        S4["agents/alice/mcporter-servers.json"]
        S5["agents/alice/runtime/runtime.yaml"]
    end

    NL1 -- "Soul / Identity" --> WI
    NL1 -- "Package URI" --> PR
    NL2 -- "Files" --> WI
    WI -- "Write" --> S1
    AC -- "Generate" --> S2
    WI -- "Write" --> S3
    NL1 -- "MCP Servers" --> S4
    NL1 -- "Desired Spec" --> RP
    RP -- "YAML Document" --> S5
```
Sources: [agentteams-controller/internal/service/runtime_config.go:18-172](), [agentteams-controller/internal/agentconfig/generator.go:25-30]()

Sources: [agentteams-controller/internal/service/runtime_config.go:1-172](), [agentteams-controller/internal/agentconfig/generator.go:25-172]()

---

## Agent Configuration Generation

The `agentconfig` package handles generating JSON configurations for workers, mapping gateway routes, security policies, and matrix channels [agentteams-controller/internal/agentconfig/generator.go:25-172]().

### OpenClaw Configuration Logic
`GenerateOpenClawConfig` constructs valid configuration documents containing:
*   **Matrix Channels**: Configures user IDs, access tokens, and streaming parameters (`streaming: partial`, `blockStreaming: true`) [agentteams-controller/internal/agentconfig/generator.go:122-124](), [agentteams-controller/internal/agentconfig/generator_test.go:41-46]().
*   **Group Access Control**: Populates `groupAllowFrom` dynamically using `ChannelPolicy`, ensuring fallback inclusion of admin and manager identities [agentteams-controller/internal/agentconfig/generator_test.go:48-55]().
*   **Model Provider Mapping**: Binds primary and fallback models to the local `agentteams-gateway` service endpoint [agentteams-controller/internal/agentconfig/generator.go:127-135]().

### Runtime-Specific Bridging
For runtimes like CoPaw and Hermes, bridge utilities map fields from `openclaw.json` down to internal JSON configuration files [copaw/tests/test_bridge.py:28-36]():
1.  **Template Creation Phase**: Seeds missing configuration files from default templates [copaw/tests/test_bridge.py:5-9]().
2.  **Overlay Phase**: Refreshes controller-owned configuration fields (Matrix tokens, heartbeat, embedding configs) while leaving local user edits intact [copaw/tests/test_bridge.py:10-17]().

Sources: [agentteams-controller/internal/agentconfig/generator.go:25-172](), [agentteams-controller/internal/agentconfig/generator_test.go:41-55](), [copaw/tests/test_bridge.py:28-36]()

---

## Runtime Projection & Model Overrides

Runtimes that rely on declarative desired-state reconciliation consume the projected `runtime.yaml` artifact generated via `DeployMemberRuntimeConfig` [agentteams-controller/internal/service/runtime_config.go:148-172]().

### Projected `runtime.yaml` Schema Structure
The `MemberRuntimeConfig` schema captures cluster metadata, storage scopes, team topology, and channel parameters [agentteams-controller/internal/service/runtime_config.go:22-145]():
*   `metadata`: Tracks generation sequence numbers and update timestamps [agentteams-controller/internal/service/runtime_config.go:35-38]().
*   `team`: Defines team membership, leader bindings, and admin matrix user IDs [agentteams-controller/internal/service/runtime_config.go:40-49]().
*   `member`: Identifies the agent's runtime name, role, and personal room ID [agentteams-controller/internal/service/runtime_config.go:56-63]().
*   `desired`: Contains model configurations, agent package references, inline configs, and active MCP servers [agentteams-controller/internal/service/runtime_config.go:69-81]().
*   `storage`: Maps storage buckets, team prefixes, and shared prefixes [agentteams-controller/internal/service/runtime_config.go:124-132]().

### Model Capability Overrides
Controllers and deployers support explicit capability overrides through configuration or environment inputs [agentteams-controller/internal/config/config.go:170-174]():
*   `ModelVision`: Pointer to boolean allowing manual override of model vision feature flags.
*   `ModelReasoning`: Pointer to boolean forcing reasoning or thinking block support.

Sources: [agentteams-controller/internal/service/runtime_config.go:22-145](), [agentteams-controller/internal/config/config.go:170-174]()

---

# Page: Project Workflow API

# Project Workflow API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/cmd/agt/get.go](agentteams-controller/cmd/agt/get.go)
- [agentteams-controller/cmd/agt/mermaid_test.go](agentteams-controller/cmd/agt/mermaid_test.go)
- [agentteams-controller/internal/server/project_handler.go](agentteams-controller/internal/server/project_handler.go)
- [agentteams-controller/internal/server/project_handler_test.go](agentteams-controller/internal/server/project_handler_test.go)
- [agentteams-controller/internal/workflow/mermaid.go](agentteams-controller/internal/workflow/mermaid.go)
- [agentteams-controller/internal/workflow/mermaid_test.go](agentteams-controller/internal/workflow/mermaid_test.go)
- [tests/check-agentteams-rename-defaults.sh](tests/check-agentteams-rename-defaults.sh)
- [tests/check-installer-pre-1.2-env-compat.sh](tests/check-installer-pre-1.2-env-compat.sh)
- [tests/test-21-team-project-dag.sh](tests/test-21-team-project-dag.sh)

</details>



## Purpose and Scope

The Project Workflow API provides read-only and intervention endpoints within `agentteams-controller` (specifically implemented in `ProjectHandler`) to expose agent-orchestrated Directed Acyclic Graph (DAG) and loop workflows `[agentteams-controller/internal/server/project_handler.go:36-51]`. Because TeamHarness MCP actions (`projectflow` and `taskflow`) execute inside isolated worker processes via stdio JSON-RPC, the controller cannot execute them directly. Instead, the `ProjectHandler` reads canonical state files (`shared/projects/{id}/meta.json`) directly from object storage via `oss.StorageClient` `[agentteams-controller/internal/server/project_handler.go:41-49]`, returning responses aligned with the LangGraph `Graph.to_json()` / `StateSnapshot` contract (`project-workflow-api.md`). This enables humans and frontends to inspect, audit, and intervene in workflows via the `agt` CLI (`agt get projects --mermaid`) or dashboard components `[agentteams-controller/cmd/agt/get.go:102-196]`.

Sources:
- `agentteams-controller/internal/server/project_handler.go` `[agentteams-controller/internal/server/project_handler.go:36-51]()`
- `agentteams-controller/cmd/agt/get.go` `[agentteams-controller/cmd/agt/get.go:102-196]()`

---

## 1. Architecture and Data Flow

The project workflow subsystem bridges asynchronous worker-side execution with centralized controller REST endpoints and CLI presentation helpers (`workflow.Snapshot` and `workflow.RenderMermaid`). Workers write updates to MinIO object storage (`shared/projects/{id}/meta.json`), which are then read, normalized, and rendered on demand.

### Architecture: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_WORKER["Team-side Task Orchestration"]
        NL_STORAGE["Canonical Project Metadata Store"]
        NL_API["Controller Workflow API Contract"]
        NL_CLI["CLI Visualization & Mermaid Export"]
    end

    subgraph "CodeEntitySpace"
        CE_MCP["TeamHarness MCP\n(projectflow / taskflow)"] -->|writes| CE_META["shared/projects/{id}/meta.json"]
        CE_META -->|read via| CE_HANDLER["server.ProjectHandler\n(agentteams-controller/internal/server/project_handler.go)"]
        CE_HANDLER -->|marshals into| CE_RESP["server.workflowResponse\n(LangGraph-aligned)"]
        CE_RESP -->|decoded to| CE_SNAP["workflow.Snapshot\n(agentteams-controller/internal/workflow/mermaid.go)"]
        CE_SNAP -->|rendered by| CE_RENDER["workflow.RenderMermaid\n(agt get projects --mermaid)"]
    end

    NL_WORKER -.-> CE_MCP
    NL_STORAGE -.-> CE_META
    NL_API -.-> CE_HANDLER
    NL_CLI -.-> CE_RENDER
```

Sources:
- `agentteams-controller/internal/server/project_handler.go` `[agentteams-controller/internal/server/project_handler.go:36-60]()`
- `agentteams-controller/internal/workflow/mermaid.go` `[agentteams-controller/internal/workflow/mermaid.go:10-17]()`

---

## 2. Controller REST API Endpoints (`ProjectHandler`)

`ProjectHandler` exposes structured endpoints to list projects, retrieve detailed workflow graphs, and inspect node/edge topologies `[agentteams-controller/internal/server/project_handler.go:36-51]`.

### Endpoint Summary

| HTTP Method & Path | Description | Key Parameters & Query Options |
| :--- | :--- | :--- |
| `GET /api/v1/projects` | Lists all projects across teams and global prefixes with RBAC scoping | `team` (filters by team ID) `[agentteams-controller/internal/server/project_handler.go:115-183]()` |
| `GET /api/v1/projects/{id}/workflow` | Returns a LangGraph-aligned workflow representation (`workflowResponse`) | `includeTasks=true` (populates `tasks_detail`) `[agentteams-controller/internal/server/project_handler.go:107-132]()` |

### Response Schema & Status Normalization

The workflow response maps internal task states into standardized frontend-friendly enum values within `workflowNode` and `workflowValues` `[agentteams-controller/internal/server/project_handler.go:134-158]`:

```mermaid
graph LR
    P["pending"] -->|normalized| N1["pending"]
    D["delegated"] -->|normalized| N2["delegated"]
    IP["in-progress"] -->|normalized| N3["inProgress"]
    C["completed"] -->|normalized| N4["completed"]
    R["revision"] -->|normalized| N5["revision"]
    B["blocked"] -->|normalized| N6["blocked"]
```

- **`next`**: Lists ready nodes (planned or delegated tasks whose upstream dependencies are satisfied) `[agentteams-controller/internal/server/project_handler.go:117]()`.
- **`interrupts`**: Highlights blocked tasks or loops waiting for human intervention or action requests `[agentteams-controller/internal/server/project_handler.go:159-170]()`.
- **`values.task_count`**: Aggregates node counts grouped by normalized status `[agentteams-controller/internal/server/project_handler.go:136-144]()`.

Sources:
- `agentteams-controller/internal/server/project_handler.go` `[agentteams-controller/internal/server/project_handler.go:63-170]()`

---

## 3. Human Intervention & Lifecycle Write API

To allow human operators and managers to intervene in running workflows, the controller implements authenticated state-changing endpoints with robust authorization and team-scoped validation.

### Write Endpoints & Audit Fields
Mutations handle project pausing, resuming, task cancellation, replanning, and completion. They maintain strict audit fields on `projectMeta` `[agentteams-controller/internal/server/project_handler.go:81-84]`:
- **`UpdatedBy`**: Records the identity of the caller who triggered the state change.
- **`UpdatedAt`**: Timestamp of the intervention.
- **`PauseReason`**: Mandatory explanation text when halting task dispatch or pausing a workflow.

Sources:
- `agentteams-controller/internal/server/project_handler.go` `[agentteams-controller/internal/server/project_handler.go:78-84]()`

---

## 4. CLI Integration (`agt get projects --mermaid`)

The `agt` CLI integrates workflow inspection directly into operator workflows. When querying project details, users can supply the `--mermaid` flag to render the execution graph as a Mermaid flowchart directly in the terminal `[agentteams-controller/cmd/agt/get.go:127-138]`.

### Normalization & Rendering Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_REQ["User CLI Request (--mermaid)"]
    NL_SAN["Sanitized Task Label & ID"]
    NL_OUT["Rendered Mermaid Flowchart"]
    end

    subgraph "CodeEntitySpace"
    CE_CLI["getProjectsCmd()\n(agentteams-controller/cmd/agt/get.go)"] -->|fetches workflow JSON| CE_UNMARSHAL["json.Unmarshal\n(workflow.Snapshot)"]
    CE_UNMARSHAL -->|passes struct| CE_RENDER["workflow.RenderMermaid()\n(agentteams-controller/internal/workflow/mermaid.go)"]
    CE_RENDER -->|calls| CE_SANITIZE_ID["workflow.sanitizeNodeID()"]
    CE_RENDER -->|calls| CE_SANITIZE_LABEL["workflow.sanitizeLabel()"]
    CE_SANITIZE_ID --> CE_CLASS["workflow.mermaidClassDefs"]
    CE_SANITIZE_LABEL --> CE_CLASS
    CE_CLASS -->|emits string| CE_OUTPUT["Flowchart Text Output"]
    end

    NL_REQ -.-> CE_CLI
    NL_SAN -.-> CE_SANITIZE_LABEL
    NL_OUT -.-> CE_OUTPUT
```

- **`workflow.Snapshot`**: Decodes the JSON response into a structural graph representation containing `Nodes`, `Edges`, and `Next` ready tasks `[agentteams-controller/internal/workflow/mermaid.go:10-17]`.
- **`workflow.RenderMermaid`**: Sanitizes node IDs (`sanitizeNodeID`) and task titles (`sanitizeLabel`) to prevent injection or formatting breakages, injecting appropriate CSS class definitions (`classDef ready`, `classDef completed`, etc.) `[agentteams-controller/internal/workflow/mermaid.go:57-162]`.

Sources:
- `agentteams-controller/cmd/agt/get.go` `[agentteams-controller/cmd/agt/get.go:120-138]()`
- `agentteams-controller/internal/workflow/mermaid.go` `[agentteams-controller/internal/workflow/mermaid.go:10-162]()`

---

# Page: Manager Agent

# Manager Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/README.md](manager/README.md)
- [manager/agent/AGENTS.md](manager/agent/AGENTS.md)
- [manager/agent/HEARTBEAT.md](manager/agent/HEARTBEAT.md)
- [manager/agent/TOOLS.md](manager/agent/TOOLS.md)
- [manager/agent/skills/channel-management/SKILL.md](manager/agent/skills/channel-management/SKILL.md)
- [manager/agent/skills/project-management/SKILL.md](manager/agent/skills/project-management/SKILL.md)
- [manager/agent/skills/task-management/SKILL.md](manager/agent/skills/task-management/SKILL.md)
- [manager/agent/skills/worker-management/SKILL.md](manager/agent/skills/worker-management/SKILL.md)
- [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh](manager/agent/skills/worker-management/scripts/lifecycle-worker.sh)
- [manager/scripts/lib/container-api.sh](manager/scripts/lib/container-api.sh)

</details>



The **Manager Agent** is the central AI coordinator of the AgentTeams platform. Unlike Workers, who focus on execution, the Manager’s primary role is orchestration: it decomposes high-level human requests, manages the lifecycle of Workers and Teams, tracks task progress via a persistent heartbeat, and maintains the shared project state [manager/agent/SOUL.md:1-40](), [manager/README.md:1-10]().

The Manager operates within a specialized container. The default runtime uses **QwenPaw 2.0** or CoPaw/OpenClaw, and it is uniquely equipped with the `agt` CLI and a suite of management skills to communicate with the system control plane [manager/scripts/init/start-manager-agent.sh:7-21](), [manager/README.md:12-18]().

### Identity and Core Nature
The Manager is defined by its orchestration instincts [manager/agent/SOUL.md:34-39]():
*   **Delegation by Default**: It treats delegation to Workers or Team Leaders as its primary mode of operation rather than a fallback [manager/agent/SOUL.md:34-35]().
*   **Orchestration Focus**: It handles task decomposition, quality assurance, and progress tracking [manager/agent/SOUL.md:34]().
*   **Skill Set**: Its capabilities are strictly limited to management tasks (worker/team management, project orchestration, channel management, etc.). It is instructed never to perform coding or research itself if a Worker can be created for the task [manager/agent/SOUL.md:38-39]().

Sources: [manager/agent/SOUL.md:1-50](), [manager/scripts/init/start-manager-agent.sh:7-21](), [manager/README.md:1-18]()

---

### Workspace Architecture
The Manager maintains a distinct separation between its private operational files and the shared data used for collaboration.

| Path | Type | Description |
| :--- | :--- | :--- |
| `~/` | **Private** | Contains `SOUL.md`, `state.json`, `memory/`, and config files (`openclaw.json` or QwenPaw configuration). Local to the container and never synced to MinIO [manager/agent/AGENTS.md:3](). |
| `/root/agentteams-fs/shared/` | **Shared** | Synced with MinIO. Contains tasks, knowledge, and collaboration data accessible by Workers [manager/agent/AGENTS.md:4](). |
| `/root/agentteams-fs/agents/` | **Mirror** | A local mirror of Worker-specific files visible to the Manager via MinIO [manager/agent/AGENTS.md:5](). |
| `/host-share/` | **Host** | Access to host files (requires explicit human permission and path mapping via `$ORIGINAL_HOST_HOME`) [manager/agent/AGENTS.md:10-13](). |

Sources: [manager/agent/AGENTS.md:1-22]()

---

### Communication & Matrix Integration
The Manager acts as the bridge between the Human Admin and the AI workforce. It communicates primarily via the **Matrix** protocol [manager/README.md:5-10]().

*   **Human Interface**: Receives commands from the admin via Direct Message (DM) or designated group rooms [manager/agent/AGENTS.md:31](), [manager/configs/manager-openclaw.json.tmpl:28-37]().
*   **Worker Interface**: Dispatches tasks to Workers by @mentioning their full Matrix IDs (e.g., `@worker:domain`) in specific rooms [manager/agent/AGENTS.md:54-56]().
*   **Primary Channel**: While Matrix is the default, the Manager can be configured to use other channels for admin notifications via the `channel-management` skill [manager/agent/TOOLS.md:1-6]().

#### Data Flow: Human to Worker Delegation
The following diagram illustrates how a human request is transformed into worker tasks using the `agt` CLI and state management utilities, bridging natural language spaces to code entity spaces.

Diagram: Human to Worker Delegation Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["HumanAdmin"] -- "DM: 'Build a website'" --> M_AI["ManagerAgentLogic"]
        M_AI -- "Matrix @mention" --> W_AI["WorkerAgentLogic"]
    end

    subgraph "CodeEntitySpace"
        M_AI -- "agt create worker" --> CLI["agt CLI"]
        CLI -- "POST /api/v1/workers" --> CTRL["agentteams-controller"]
        M_AI -- "manage-state.sh" --> STATE["state.json"]
        M_AI -- "mc cp" --> MINIO["MinIO Storage"]
        W_AI -- "FileSync push/pull" --> MINIO
    end
```
Sources: [manager/agent/AGENTS.md:67-70](), [manager/agent/HEARTBEAT.md:29-32](), [manager/scripts/lib/container-api.sh:95-98]()

---

### Key Operational Logic

#### The Lifecycle Management System
The Manager manages the power state of Workers to save resources. It uses `lifecycle-worker.sh` to interface with the `agentteams-controller` REST API via `container-api.sh` to ensure a container is ready before communication [manager/agent/HEARTBEAT.md:41-45](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:102-112](), [manager/scripts/lib/container-api.sh:108-113]().

Diagram: Worker Lifecycle Management Loop
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        HB["HeartbeatLoop"] --> RD["ReadStateJson"]
    end

    subgraph "CodeEntitySpace"
        RD --> CHK{"WorkerStopped?"}
        CHK -- "Yes" --> LC["lifecycle-worker.sh --action ensure-ready"]
        LC --> API["agentteams-controller REST API"]
        API -- "Worker Reconciler" --> REC["Container Phase=Running"]
        REC --> WAI["Wait 30-60s for init"]
        WAI --> PRV["Check Task Progress"]
        CHK -- "No" --> PRV
    end
```
Sources: [manager/agent/HEARTBEAT.md:41-51](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:102-112](), [manager/scripts/lib/container-api.sh:108-113]()

#### Task Handoff Requirements
The Manager must follow a strict sequence when delegating work:
1.  **Register**: Add the task to `state.json` using `manage-state.sh`. Every delegated task must be registered to prevent idle timeouts [manager/agent/AGENTS.md:69]().
2.  **Persist**: Push task files to MinIO using `mc cp` **before** notifying the worker [manager/agent/AGENTS.md:70](), [manager/agent/skills/task-management/SKILL.md:15]().
3.  **Notify**: Send a Matrix message to the Worker's room with a full @mention. Workers cannot see admin DMs, so notifications must go to the Worker room [manager/agent/AGENTS.md:70]().
4.  **Monitor**: The Heartbeat loop ensures the Worker container is `ready` or `started` before checking progress [manager/agent/HEARTBEAT.md:41-55]().

Sources: [manager/agent/AGENTS.md:65-71](), [manager/agent/HEARTBEAT.md:35-55](), [manager/agent/skills/task-management/SKILL.md:1-29]()

---

### Subsystem Overview & Child Pages

The Manager Agent architecture is divided into four major functional domains, detailed in the following child pages:

#### 4.1. Manager Initialization & Configuration
Covers `start-manager-agent.sh`, QwenPaw runtime startup, credential persistence, workspace bootstrapping via initialization scripts, Matrix registration, Higress configuration, configuration templates, and known models registry.
For details, see [Manager Initialization & Configuration](#4.1) [manager/README.md:12-48]().

Sources: [manager/README.md:12-48](), [manager/scripts/init/start-manager-agent.sh:1-25]()

#### 4.2. Manager Skills & Task Orchestration
Covers the Manager's skill suite (`worker-management`, `task-management`, `channel-management`, `project-management`, etc.), the Heartbeat loop (`HEARTBEAT.md`), `state.json` atomicity, and YOLO mode automation [manager/agent/TOOLS.md:1-30](), [manager/agent/HEARTBEAT.md:1-25]().
For details, see [Manager Skills & Task Orchestration](#4.2).

Sources: [manager/agent/TOOLS.md:1-35](), [manager/agent/HEARTBEAT.md:1-30]()

#### 4.3. Worker Skills Distribution
Covers how custom skills are authored, validated, and delivered from the Manager to Workers using `worker-skills/`, `push-worker-skills.sh`, `install-worker-skill.sh`, and `assign_when` routing rules [manager/agent/skills/worker-management/SKILL.md:20-80]().
For details, see [Worker Skills Distribution](#4.3).

Sources: [manager/agent/skills/worker-management/SKILL.md:20-85]()

#### 4.4. Worker & Team Agent Prompt Packs
Covers per-runtime agent prompt bundles located under `manager/agent/`, including worker agents (`openclaw`, `copaw`, `qwenpaw`, `hermes`, `openhuman`), team leader agents, and their respective `AGENTS.md` and `SOUL.md` configurations [manager/agent/AGENTS.md:1-30](), [manager/README.md:50-70]().
For details, see [Worker & Team Agent Prompt Packs](#4.4).

Sources: [manager/agent/AGENTS.md:1-35](), [manager/README.md:50-70]()

---

# Page: Manager Initialization & Configuration

# Manager Initialization & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/Dockerfile](manager/Dockerfile)
- [manager/agent/SOUL.md](manager/agent/SOUL.md)
- [manager/agent/skills/model-switch/SKILL.md](manager/agent/skills/model-switch/SKILL.md)
- [manager/agent/skills/model-switch/scripts/update-manager-model.sh](manager/agent/skills/model-switch/scripts/update-manager-model.sh)
- [manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl](manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl)
- [manager/agent/skills/worker-management/scripts/generate-worker-config.sh](manager/agent/skills/worker-management/scripts/generate-worker-config.sh)
- [manager/agent/skills/worker-model-switch/SKILL.md](manager/agent/skills/worker-model-switch/SKILL.md)
- [manager/agent/worker-agent/skills/mcporter/SKILL.md](manager/agent/worker-agent/skills/mcporter/SKILL.md)
- [manager/configs/known-models.json](manager/configs/known-models.json)
- [manager/configs/manager-openclaw.json.tmpl](manager/configs/manager-openclaw.json.tmpl)
- [manager/scripts/init/setup-higress.sh](manager/scripts/init/setup-higress.sh)
- [manager/scripts/init/start-manager-agent.sh](manager/scripts/init/start-manager-agent.sh)
- [manager/scripts/init/upgrade-builtins.sh](manager/scripts/init/upgrade-builtins.sh)
- [manager/scripts/lib/builtin-merge.sh](manager/scripts/lib/builtin-merge.sh)
- [worker/Dockerfile](worker/Dockerfile)
- [worker/scripts/worker-entrypoint.sh](worker/scripts/worker-entrypoint.sh)

</details>



## Purpose and Scope
This page details the initialization sequence, credential persistence, workspace bootstrapping, Matrix registration integration, Higress gateway configuration, and model management for the Manager Agent. The Manager Agent serves as the primary AI coordinator within the AgentTeams platform, orchestrating workers and communicating with human administrators [manager/scripts/init/start-manager-agent.sh:1-10](), [manager/configs/manager-openclaw.json.tmpl:1-10]().

Sources: `[manager/scripts/init/start-manager-agent.sh:1-10](), [manager/configs/manager-openclaw.json.tmpl:1-10]()`

---

## 1. Entrypoint & Runtime Selection (`start-manager-agent.sh`)

The primary container entrypoint script for the Manager is `manager/scripts/init/start-manager-agent.sh`. It handles environment loading, runtime routing, timezone configuration, YOLO mode promotion, and infrastructure dependency checks [manager/scripts/init/start-manager-agent.sh:1-130]().

### Initialization Sequence
1. **Environment Loading**: Sources `/opt/agentteams/scripts/lib/agentteams-env.sh` to load global system variables [manager/scripts/init/start-manager-agent.sh:12]().
2. **Runtime Resolution**: Evaluates `AGENTTEAMS_MANAGER_RUNTIME` (defaulting to `qwenpaw`). Legacy `copaw` references are automatically routed to the QwenPaw 2.0 workspace mode, while unrecognized values fall back to `openclaw` [manager/scripts/init/start-manager-agent.sh:17-26]().
3. **Timezone Configuration**: Sets container timezone files (`/etc/localtime` and `/etc/timezone`) when `TZ` is provided [manager/scripts/init/start-manager-agent.sh:31-35]().
4. **YOLO Mode Promotion**: Detects the presence of a marker file at `/root/manager-workspace/yolo-mode` and exports `AGENTTEAMS_YOLO=1` if found [manager/scripts/init/start-manager-agent.sh:48-51]().
5. **Environment Validation & Service Discovery**:
   - In local mode, appends required domains (`matrix-local.agentteams.io`, `aigw-local.agentteams.io`, etc.) to `/etc/hosts` and polls local services via `waitForService` and `waitForHTTP` [manager/scripts/init/start-manager-agent.sh:100-112]().
   - In cloud (`aliyun`) or Kubernetes (`k8s`) modes, validates required environment variables such as `AGENTTEAMS_MATRIX_URL` and `AGENTTEAMS_MANAGER_GATEWAY_KEY` [manager/scripts/init/start-manager-agent.sh:56-81]().

### Diagram: Manager Initialization & Code Entity Mapping
This diagram bridges the natural language startup concepts to the concrete shell scripts and runtime entrypoints in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS1["Manager Start Sequence"]
        NLS2["Runtime Routing"]
        NLS3["Service Readiness Check"]
    end

    subgraph "Code Entity Space"
        ENTRY["start-manager-agent.sh"]
        ENV["agentteams-env.sh"]
        CHECK["waitForService / waitForHTTP"]
        RUNTIME["AGENTTEAMS_MANAGER_RUNTIME"]
    end

    NLS1 --> ENTRY
    ENTRY -->|Sources| ENV
    ENTRY -->|Evaluates| RUNTIME
    ENTRY -->|Validates Ports| CHECK
```
Sources: `[manager/scripts/init/start-manager-agent.sh:1-130]()`

---

## 2. Credential Persistence & Secret Management

To ensure credentials survive container restarts in local or embedded deployments, secrets are stored in a centralized environment file [manager/scripts/init/start-manager-agent.sh:133-139]().

- **Secrets File**: Located at `/data/agentteams-secrets.env` [manager/scripts/init/start-manager-agent.sh:136]().
- **Persistence Behavior**: On startup, the initialization script checks for the existence of `${SECRETS_FILE}`. If present, variables are sourced directly into the environment to maintain stable gateway keys, Matrix access tokens, and administrative credentials across container re-creations [manager/scripts/init/start-manager-agent.sh:137-139]().

Sources: `[manager/scripts/init/start-manager-agent.sh:133-139]()`

---

## 3. Workspace Bootstrapping & Builtin Merging (`upgrade-builtins.sh`)

The `upgrade-builtins.sh` script coordinates asset synchronization between the read-only container image source (`/opt/agentteams/agent`) and the persistent workspace (`/root/manager-workspace`) [manager/scripts/init/upgrade-builtins.sh:1-24]().

### Non-Destructive Markdown Merging (`builtin-merge.sh`)
Managed markdown files (such as `SOUL.md`, `AGENTS.md`, `TOOLS.md`, and skills' `SKILL.md`) use marker-based merging provided by `manager/scripts/lib/builtin-merge.sh`:
* **Builtin Section**: Enclosed between `<!-- agentteams-builtin-start -->` and `<!-- agentteams-builtin-end -->`. This section is updated automatically when the image version changes [manager/scripts/lib/builtin-merge.sh:8-14]().
* **User Content Preservation**: Any custom text added by users or agents below the end marker is preserved during upgrades [manager/scripts/lib/builtin-merge.sh:112-115]().
* **Assets Sync**: Execution scripts and reference folders (`scripts/`, `references/`) within skills are always overwritten from the image to guarantee operational logic is current [manager/scripts/init/upgrade-builtins.sh:72-99]().

### MinIO Publishing
The manager publishes worker-agent builtin templates and standard worker skills to MinIO (`${AGENTTEAMS_STORAGE_PREFIX}/shared/builtins/worker/`) so worker instances can synchronize their baseline prompts and capabilities on startup [manager/scripts/init/upgrade-builtins.sh:110-147]().

### Diagram: Workspace Bootstrapping & Builtin Merging
This diagram maps the conceptual asset synchronization workflow to the underlying merger helper functions and script entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS1["Workspace Bootstrapping"]
        NLS2["Markdown Section Merge"]
        NLS3["Worker Builtin Publish"]
    end

    subgraph "Code Entity Space"
        UPGR["upgrade-builtins.sh"]
        MERGE["builtin-merge.sh"]
        FUNC["update_builtin_section"]
        MINIO["MinIO Shared Storage"]
    end

    NLS1 --> UPGR
    UPGR -->|Calls| MERGE
    MERGE -->|Executes| FUNC
    FUNC -->|Preserves User Content| WORKSPACE["/root/manager-workspace"]
    UPGR -->|Mirrors Templates| MINIO
```
Sources: `[manager/scripts/init/upgrade-builtins.sh:1-149](), [manager/scripts/lib/builtin-merge.sh:1-121]()`

---

## 4. Configuration & Model Management (`openclaw.json`)

The Manager's gateway runtime configuration is generated from `manager/configs/manager-openclaw.json.tmpl` [manager/configs/manager-openclaw.json.tmpl:1-144]().

### Key Template Parameters
* `MANAGER_GATEWAY_KEY`: Authenticates the local gateway server and authorizes requests against the `agentteams-gateway` provider [manager/configs/manager-openclaw.json.tmpl:7-51]().
* `AGENTTEAMS_MATRIX_URL`: Points the internal Matrix channel plugin to the Tuwunel homeserver [manager/configs/manager-openclaw.json.tmpl:22]().
* `AGENTTEAMS_DEFAULT_MODEL`: Configures the default model utilized across agent default settings [manager/configs/manager-openclaw.json.tmpl:79]().

### Known Models Registry (`known-models.json`)
The registry under `manager/configs/known-models.json` defines supported LLM models (such as `gpt-5.4`, `claude-sonnet-4-6`, `deepseek-chat`, and `kimi-k2.5`) with their respective context windows, maximum tokens, reasoning flags, and input modalities [manager/configs/known-models.json:1-18](). Hot-updates and model switching are performed using `update-manager-model.sh` and governed by the `model-switch` skill [manager/agent/skills/model-switch/scripts/update-manager-model.sh:1-177](), [manager/agent/skills/model-switch/SKILL.md:1-82]().

### Diagram: Configuration Entity Mapping
This diagram links natural language configuration domains to their corresponding JSON templates and model definition registries.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CFG1["Gateway Auth & Ports"]
        CFG2["Matrix Channel Config"]
        CFG3["Supported Models Registry"]
    end

    subgraph "Code Entity Space"
        TMPL["manager-openclaw.json.tmpl"]
        KNOWN["known-models.json"]
        OUT["openclaw.json"]
    end

    CFG1 -->|Substituted into| TMPL
    CFG2 -->|Substituted into| TMPL
    CFG3 -->|Referenced by| TMPL
    TMPL -->|Outputs| OUT
    KNOWN -->|Defines Schema| TMPL
```
Sources: `[manager/configs/manager-openclaw.json.tmpl:1-144](), [manager/configs/known-models.json:1-18](), [manager/agent/skills/model-switch/scripts/update-manager-model.sh:1-177]()`

---

## 5. Summary of Key Initialization Files

| File Path | Role & Description |
| :--- | :--- |
| `manager/scripts/init/start-manager-agent.sh` | Container entrypoint; manages runtime selection, timezone setup, YOLO mode promotion, and infrastructure checks [manager/scripts/init/start-manager-agent.sh:1-139]() |
| `manager/scripts/init/upgrade-builtins.sh` | Synchronizes container image builtins to the persistent workspace and publishes worker templates [manager/scripts/init/upgrade-builtins.sh:1-149]() |
| `manager/scripts/lib/builtin-merge.sh` | Provides marker-based non-destructive merging logic for markdown assets and configuration files [manager/scripts/lib/builtin-merge.sh:1-121]() |
| `manager/configs/manager-openclaw.json.tmpl` | Master JSON template governing gateway authentication, Matrix channels, tools, and model providers [manager/configs/manager-openclaw.json.tmpl:1-144]() |
| `manager/configs/known-models.json` | Registry containing supported LLM IDs, context window constraints, token ceilings, and input modalities [manager/configs/known-models.json:1-18]() |
| `manager/agent/skills/model-switch/scripts/update-manager-model.sh` | Script for pre-flight testing and hot-updating the Manager's primary model configuration [manager/agent/skills/model-switch/scripts/update-manager-model.sh:1-177]() |

Sources: `[manager/scripts/init/start-manager-agent.sh:1-139](), [manager/scripts/init/upgrade-builtins.sh:1-149](), [manager/scripts/lib/builtin-merge.sh:1-121](), [manager/configs/manager-openclaw.json.tmpl:1-144](), [manager/configs/known-models.json:1-18](), [manager/agent/skills/model-switch/scripts/update-manager-model.sh:1-177]()`

---

# Page: Manager Skills & Task Orchestration

# Manager Skills & Task Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/agent/AGENTS.md](manager/agent/AGENTS.md)
- [manager/agent/HEARTBEAT.md](manager/agent/HEARTBEAT.md)
- [manager/agent/TOOLS.md](manager/agent/TOOLS.md)
- [manager/agent/copaw-worker-agent/skills/find-skills/SKILL.md](manager/agent/copaw-worker-agent/skills/find-skills/SKILL.md)
- [manager/agent/copaw-worker-agent/skills/mcporter/SKILL.md](manager/agent/copaw-worker-agent/skills/mcporter/SKILL.md)
- [manager/agent/skills-alpha/coding-cli-management/SKILL.md](manager/agent/skills-alpha/coding-cli-management/SKILL.md)
- [manager/agent/skills-alpha/worker-skills/coding-cli/SKILL.md](manager/agent/skills-alpha/worker-skills/coding-cli/SKILL.md)
- [manager/agent/skills/channel-management/SKILL.md](manager/agent/skills/channel-management/SKILL.md)
- [manager/agent/skills/git-delegation-management/SKILL.md](manager/agent/skills/git-delegation-management/SKILL.md)
- [manager/agent/skills/mcp-server-management/SKILL.md](manager/agent/skills/mcp-server-management/SKILL.md)
- [manager/agent/skills/mcp-server-management/references/setup-mcp-proxy.md](manager/agent/skills/mcp-server-management/references/setup-mcp-proxy.md)
- [manager/agent/skills/mcp-server-management/scripts/setup-mcp-proxy.sh](manager/agent/skills/mcp-server-management/scripts/setup-mcp-proxy.sh)
- [manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh](manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh)
- [manager/agent/skills/mcporter/SKILL.md](manager/agent/skills/mcporter/SKILL.md)
- [manager/agent/skills/project-management/SKILL.md](manager/agent/skills/project-management/SKILL.md)
- [manager/agent/skills/project-management/references/create-project.md](manager/agent/skills/project-management/references/create-project.md)
- [manager/agent/skills/task-management/SKILL.md](manager/agent/skills/task-management/SKILL.md)
- [manager/agent/skills/task-management/references/worker-selection.md](manager/agent/skills/task-management/references/worker-selection.md)
- [manager/agent/skills/task-management/scripts/manage-state.sh](manager/agent/skills/task-management/scripts/manage-state.sh)
- [manager/agent/skills/team-management/SKILL.md](manager/agent/skills/team-management/SKILL.md)
- [manager/agent/skills/team-management/references/create-team.md](manager/agent/skills/team-management/references/create-team.md)
- [manager/agent/skills/team-management/references/team-lifecycle.md](manager/agent/skills/team-management/references/team-lifecycle.md)
- [manager/agent/skills/team-management/references/team-task-delegation.md](manager/agent/skills/team-management/references/team-task-delegation.md)
- [manager/agent/skills/worker-management/SKILL.md](manager/agent/skills/worker-management/SKILL.md)
- [manager/agent/skills/worker-management/references/lifecycle.md](manager/agent/skills/worker-management/references/lifecycle.md)
- [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh](manager/agent/skills/worker-management/scripts/lifecycle-worker.sh)
- [manager/agent/team-leader-agent/HEARTBEAT.md](manager/agent/team-leader-agent/HEARTBEAT.md)
- [manager/agent/team-leader-agent/SOUL.md.tmpl](manager/agent/team-leader-agent/SOUL.md.tmpl)
- [manager/agent/worker-agent/skills/find-skills/SKILL.md](manager/agent/worker-agent/skills/find-skills/SKILL.md)
- [manager/agent/worker-skills/git-delegation/SKILL.md](manager/agent/worker-skills/git-delegation/SKILL.md)
- [manager/agent/worker-skills/github-operations/SKILL.md](manager/agent/worker-skills/github-operations/SKILL.md)
- [manager/scripts/lib/container-api.sh](manager/scripts/lib/container-api.sh)
- [tests/test-100-cleanup.sh](tests/test-100-cleanup.sh)

</details>



The purpose of this page is to document the Manager Agent's dynamic skill loading system, task orchestration logic, the continuous Heartbeat loop, local state management (`state.json`), YOLO mode execution, and advanced/alpha skills like git delegation and coding CLI. The Manager operates as an AI-driven coordinator that translates human intent into structured worker tasks, monitors health, and interfaces directly with the controller API.

## Manager Skill System

The Manager's capabilities are organized into discrete skill packages loaded dynamically based on context [manager/agent/TOOLS.md:3-5](). Each skill contains a `SKILL.md` file, helper references, and orchestration scripts. 

### Core Management Skills

| Skill | Role | Key Functionality |
| :--- | :--- | :--- |
| **Worker Management** | Lifecycle | Create, start, stop, reset, and update Worker runtimes via `agt` and `lifecycle-worker.sh` [manager/agent/skills/worker-management/SKILL.md:2-3](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132]() |
| **Task Management** | Delegation | Assign finite/infinite tasks, manage `state.json`, and process completions [manager/agent/skills/task-management/SKILL.md:2-3](), [manager/agent/HEARTBEAT.md:1-120]() |
| **Project Management** | Orchestration | Manage multi-worker project rooms, plans, and milestones [manager/agent/skills/project-management/SKILL.md:2-3]() |
| **MCP Management** | Tooling | Configure Model Context Protocol (MCP) servers on the AI Gateway via `setup-mcp-server.sh` [manager/agent/skills/mcp-server-management/SKILL.md:8-9](), [manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh:1-40]() |
| **Model Switch** | Configuration | Hot-update Manager models [manager/agent/TOOLS.md:36-36]() |
| **Worker Model Switch** | Configuration | Switch Worker models via `agt update worker --model` [manager/agent/TOOLS.md:36-36]() |
| **Channel Management** | Communication | Manage Matrix rooms, permissions, and trusted contacts [manager/agent/skills/channel-management/SKILL.md:2-3]() |

The Manager also enforces strict host file access privacy rules. Host files are accessible at `/host-share/` inside the container only after receiving explicit permission from the human admin, referencing original host paths via `$ORIGINAL_HOST_HOME` [manager/agent/AGENTS.md:7-23]().

Sources: [manager/agent/TOOLS.md:1-41](), [manager/agent/AGENTS.md:7-23](), [manager/agent/skills/worker-management/SKILL.md:1-82](), [manager/agent/skills/task-management/SKILL.md:1-29](), [manager/agent/skills/mcp-server-management/SKILL.md:1-32]()

### Worker Management & Lifecycle Execution

Worker lifecycle operations are coordinated through `lifecycle-worker.sh` and the controller REST API thin client `container-api.sh` [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132](), [manager/scripts/lib/container-api.sh:1-160](). 

Key functions implemented in `container-api.sh`:
*   `worker_backend_create()`: Dispatches POST requests to `/api/v1/workers` [manager/scripts/lib/container-api.sh:95-98]()
*   `worker_backend_start()` / `worker_backend_stop()`: Triggers worker wake/sleep lifecycle actions via the controller REST API [manager/scripts/lib/container-api.sh:106-122]()
*   `worker_backend_status()`: Queries `/api/v1/workers/{name}/status` to resolve worker phases (`pending`, `running`, `ready`, `sleeping`, `stopped`) [manager/scripts/lib/container-api.sh:130-148]()
*   `lifecycle-worker.sh`: Manages idle timeouts (`action_check_idle`), ensures worker readiness (`action_ensure_ready`), and handles container state transitions across runtimes (`openclaw`, `copaw`, `qwenpaw`, `hermes`, `openhuman`) [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:48-113]()

Sources: [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132](), [manager/scripts/lib/container-api.sh:1-160]()

### MCP Server Management

The Manager configures external tool integrations on the Higress AI Gateway using `setup-mcp-server.sh` [manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh:1-40](). 
*   All YAML configurations utilize a standardized `accessToken` parameter within `server.config` which the script substitutes prior to upserting the server configuration [manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh:125-128]().
*   The Manager verifies connectivity using `mcporter` before notifying relevant workers to perform a file sync [manager/agent/skills/mcp-server-management/SKILL.md:13-14](), [manager/agent/copaw-worker-agent/skills/mcporter/SKILL.md:14-18]().

Sources: [manager/agent/skills/mcp-server-management/SKILL.md:1-32](), [manager/agent/skills/mcp-server-management/scripts/setup-mcp-server.sh:1-120](), [manager/agent/copaw-worker-agent/skills/mcporter/SKILL.md:1-30]()

## Task Orchestration & State

The Manager tracks all active delegations locally via `state.json` [manager/agent/HEARTBEAT.md:3-12](). This file serves as the core state store for the continuous Heartbeat loop. Every task assigned to a Worker must be registered in `state.json` to prevent idle-timeout worker termination [manager/agent/AGENTS.md:69-69]().

### The Heartbeat Loop

The Heartbeat loop executes a strict validation and monitoring checklist defined in `HEARTBEAT.md`:
1.  **Read state.json**: Initializes or reads active tasks and discovers the admin DM room ID if missing [manager/agent/HEARTBEAT.md:3-27]().
2.  **Check Status of Finite Tasks**: Iterates over finite entries in `active_tasks`, invokes `lifecycle-worker.sh --action ensure-ready` to wake sleeping workers, and sends progress inquiry messages via Matrix [manager/agent/HEARTBEAT.md:35-62]().
3.  **Check Team-Delegated Tasks**: Monitors tasks delegated to Team Leaders rather than individual workers [manager/agent/HEARTBEAT.md:65-83]().
4.  **Check Infinite Task Timeouts**: Evaluates recurring tasks against `next_scheduled_at` and triggers execution if overdue by more than 30 minutes [manager/agent/HEARTBEAT.md:87-120]().
5.  **Project Progress Monitoring**: Scans `plan.md` for active projects and in-progress tasks [manager/agent/HEARTBEAT.md:123-134]().

Sources: [manager/agent/HEARTBEAT.md:1-134](), [manager/agent/skills/task-management/scripts/manage-state.sh:1-50]()

## Data Flow: Natural Language to Code Entities

Title: "Natural Language Task Delegation to Code Execution"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H_Admin["AdminMessage"] --> M_Agent["ManagerAgent"]
    end

    subgraph "CodeEntitySpace"
        M_Agent --> TM_Skill["task-management/SKILL.md"]
        TM_Skill --> MS_Script["manage-state.sh"]
        MS_Script --> StateJSON["state.json"]
        
        M_Agent --> LW_Script["lifecycle-worker.sh"]
        LW_Script --> CAPI["container-api.sh"]
        CAPI --> ControllerAPI["agt CLI / Controller REST API"]
    end

    subgraph "WorkerContainerSpace"
        ControllerAPI --> K8sDocker["Worker Pod/Container"]
        K8sDocker --> MinIO["MinIO Storage Prefix"]
    end

    MS_Script -.-> StateJSON
    LW_Script -.-> CAPI
```
Sources: [manager/agent/skills/task-management/SKILL.md:1-29](), [manager/agent/HEARTBEAT.md:1-50](), [manager/scripts/lib/container-api.sh:90-160](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132]()

Title: "Heartbeat Loop and State Persistence"
```mermaid
graph TD
    subgraph "HeartbeatExecutionSpace"
        HB_Loop["HEARTBEAT.md Loop"] --> ReadState["Read state.json"]
        ReadState --> CheckActive["Iterate active_tasks"]
        CheckActive --> EnsureReady["lifecycle-worker.sh --action ensure-ready"]
    end

    subgraph "ControllerInterfaceSpace"
        EnsureReady --> ContainerAPI["container-api.sh"]
        ContainerAPI --> WorkerStatus["worker_backend_status()"]
        WorkerStatus --> RESTCall["GET /api/v1/workers/{name}/status"]
    end

    subgraph "ActionDispatchSpace"
        RESTCall --> WakeOrMsg["Send Matrix @mention via message tool"]
    end
```
Sources: [manager/agent/HEARTBEAT.md:1-125](), [manager/scripts/lib/container-api.sh:130-148](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:102-113]()

## YOLO Mode

The Manager supports an autonomous high-authority execution mode referred to as **YOLO mode**, governed by the `AGENTTEAMS_YOLO` environment variable or the presence of `~/yolo-mode` [manager/agent/AGENTS.md:34-40](). When enabled (`YOLO_ON`), the Manager bypasses interactive confirmation prompts, auto-decides worker provisioning, auto-confirms project plans, and executes delegations without human intervention [manager/agent/AGENTS.md:42-42]().

Sources: [manager/agent/AGENTS.md:34-43]()

## Alpha Skills: Git & Coding CLI

Advanced operator features are packaged as alpha-stage skills:
*   **Git Delegation**: `git-delegation-management` allows workers to request git operations via MinIO-synchronized `.processing` coordination markers [manager/agent/TOOLS.md:27-27]().
*   **Coding CLI**: `coding-cli-management` provides environment scripts for interacting with CLI tooling and host-mounted development tools [manager/agent/skills-alpha/coding-cli-management/SKILL.md:2-3]().

Sources: [manager/agent/TOOLS.md:3-5](), [manager/agent/skills-alpha/coding-cli-management/SKILL.md:1-5]()

---

# Page: Worker Skills Distribution

# Worker Skills Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/agent/skills/worker-management/references/create-worker.md](manager/agent/skills/worker-management/references/create-worker.md)
- [manager/agent/skills/worker-management/references/skills-management.md](manager/agent/skills/worker-management/references/skills-management.md)
- [manager/agent/skills/worker-management/scripts/push-worker-skills.sh](manager/agent/skills/worker-management/scripts/push-worker-skills.sh)
- [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py](manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py)
- [manager/agent/worker-skills/README.md](manager/agent/worker-skills/README.md)
- [manager/tests/test-install-worker-skill.sh](manager/tests/test-install-worker-skill.sh)
- [manager/tests/test-push-worker-skills.sh](manager/tests/test-push-worker-skills.sh)
- [tests/test-24-skills-management.sh](tests/test-24-skills-management.sh)

</details>



This page details how custom and on-demand Skills are authored, validated, securely extracted from chat attachments, and distributed from the Manager Agent to Worker containers in AgentTeams. It covers the central `worker-skills/` repository, validation constraints enforced by Python utilities like `safe-extract-worker-skill.py`, installation orchestrators like `install-worker-skill.sh`, distribution workflows managed by `push-worker-skills.sh`, object storage mirroring via MinIO (`mc`), Kubernetes Custom Resource synchronization (`Worker.spec.skills`), and Matrix-driven notification loops.

Sources: [manager/agent/worker-skills/README.md:1-75](), [manager/agent/skills/worker-management/references/skills-management.md:1-63](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:1-174]()

---

## 1. The Centralized `worker-skills/` Repository & `assign_when` Matching

The Manager maintains all assignable worker skills in a central directory structure (`~/worker-skills/` or `/root/manager-workspace/worker-skills/`) [manager/agent/worker-skills/README.md:1-13](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:18-33](). Each skill resides in its own subdirectory containing a mandatory `SKILL.md` file and an optional `scripts/` folder for executable helpers [manager/agent/worker-skills/README.md:8-13]().

### `SKILL.md` Frontmatter Schema
Every `SKILL.md` must begin with a YAML frontmatter block containing `name` and `description` [manager/agent/worker-skills/README.md:15-25](). The optional `assign_when` field provides natural language role characteristics used by the Manager during worker creation to determine automatic skill assignment [manager/agent/worker-skills/README.md:27-31](), [manager/agent/skills/worker-management/references/create-worker.md:51-63]().

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | String | **Yes** | Unique identifier matching `^[A-Za-z0-9][A-Za-z0-9._-]*$` [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:17-18](). |
| `description` | String | **Yes** | Summary of functionality for Manager and human inspection [manager/agent/worker-skills/README.md:28](). |
| `assign_when` | String | No | Natural language description of worker role traits for automated matching during worker provisioning [manager/agent/worker-skills/README.md:29-30](), [manager/agent/skills/worker-management/references/create-worker.md:51-63](). |

### Built-in vs. On-Demand Skills
Workers automatically receive core runtime baseline skills embedded in their container images, which are managed independently of the central `worker-skills/` repository:
* `file-sync`: Synchronizes worker files with MinIO [manager/agent/worker-skills/README.md:66]().
* `task-progress`: Tracks execution milestones [manager/agent/worker-skills/README.md:67]().
* `project-participation`: Coordinates multi-worker tasks [manager/agent/worker-skills/README.md:68]().
* `mcporter`: Integrates Model Context Protocol (MCP) servers [manager/agent/worker-skills/README.md:69]().
* `find-skills`: Discovers skills from external registries (e.g., Nacos-backed markets via `SKILLS_API_URL`) [manager/agent/worker-skills/README.md:70-75]().

Sources: [manager/agent/worker-skills/README.md:1-75](), [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:17-18](), [manager/agent/skills/worker-management/references/create-worker.md:51-63]()

---

## 2. Skill Authoring & Secure Extraction (`install-worker-skill.sh` & `safe-extract-worker-skill.py`)

When chat attachments (ZIP archives) containing custom skills are received by the Manager, they are processed through `install-worker-skill.sh` which invokes `safe-extract-worker-skill.py` for safe extraction and validation [manager/agent/worker-skills/README.md:39](), [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:1-13]().

### Security and Validation Constraints
The extraction script enforces strict boundary conditions to protect the Manager environment and MinIO storage:
* **Path Traversal Protection**: Rejects absolute paths, drive letters, null bytes, backslashes, and parent directory traversal (`..`) [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:24-41]().
* **Archive Limits**: Enforces a maximum of `1000` entries and `100 MiB` uncompressed data volume to prevent zip bombs [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:15-16, 48-83]().
* **File Type Restrictions**: Rejects symbolic links and special device files, permitting only regular files and directories [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:68-74]().
* **Structural Integrity**: Requires exactly one root `SKILL.md` file whose parent directory name matches the `name` field declared in its frontmatter [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:164-189]().

Diagram: Figure 1: Safe Skill Extraction and Validation Pipeline
```mermaid
graph TD
    UserAttachment["ChatAttachmentZip"] --> InstallScript["install-worker-skill.sh"]
    InstallScript --> ExtractScript["safe-extract-worker-skill.py"]
    ExtractScript --> ValidateEntries["_validate_entries"]
    ValidateEntries -->|ExceedsLimitsOrTraversal| ErrorRaised["SkillArchiveError"]
    ValidateEntries -->|ValidEntries| ExtractEntries["_extract_entries"]
    ExtractEntries --> FindSkill["_find_and_validate_skill"]
    FindSkill -->|InvalidFrontmatter| ErrorRaised
    FindSkill -->|ValidSkillStaged| StagedDir["~/worker-skills/"]

    click InstallScript href "manager/agent/skills/worker-management/scripts/install-worker-skill.sh" ""
    click ExtractScript href "manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py" ""
    click ValidateEntries href "manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py" ""
    click ExtractEntries href "manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py" ""
    click FindSkill href "manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py" ""
```

Sources: [manager/agent/skills/worker-management/scripts/safe-extract-worker-skill.py:1-189]()

---

## 3. Skill Delivery Pipeline (`push-worker-skills.sh`)

Distribution from the Manager to individual Workers is orchestrated via `push-worker-skills.sh` [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:1-174](). This script synchronizes files directly into MinIO object storage and updates the Kubernetes Custom Resource (`Worker.spec.skills`) [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:35-64, 130-167]().

### Execution Flow
1. **Source Discovery**: Locates the skill directory across standard paths via `find_skill_source()` (`~/worker-skills/`, `/root/manager-workspace/worker-skills/`, etc.) [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:18-33]().
2. **MinIO Mirroring**: Uses `mc mirror --overwrite --remove` inside `mirror_skill()` to synchronize the skill into `agent/agents/<worker>/skills/<skill>/` under the designated MinIO storage prefix [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:16, 35-46]().
3. **Verification Check**: Executes `mc stat` on the remote `SKILL.md` to confirm successful upload before proceeding [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:50-53]().
4. **CR Update**: Invokes `agt update worker --name <worker> --skills <csv>` to update the source-of-truth Custom Resource [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:154-155]().

Diagram: Figure 2: Manager-to-Worker Skill Distribution Sequence
```mermaid
sequenceDiagram
    participant Manager as "ManagerAgent"
    participant PushScript as "push-worker-skills.sh"
    participant MinIO as "MinIOStorageClient"
    participant CR as "agtControllerAPI"
    participant Worker as "WorkerRuntimeContainer"

    Manager->>PushScript: "execute --worker --add-skill"
    PushScript->>PushScript: "find_skill_source"
    PushScript->>MinIO: "mirror_skill [mc mirror]"
    MinIO-->>PushScript: "mirror complete"
    PushScript->>MinIO: "mc stat SKILL.md"
    MinIO-->>PushScript: "verified exist"
    PushScript->>CR: "agt update worker --skills"
    CR-->>PushScript: "spec.skills updated"
    PushScript->>Worker: "notify_worker [PUT /rooms/{roomID}/send]"
    Worker->>MinIO: "file-sync pull latest files"

    click PushScript href "manager/agent/skills/worker-management/scripts/push-worker-skills.sh" ""
    click MinIO href "manager/agent/skills/worker-management/scripts/push-worker-skills.sh" ""
    click Worker href "manager/agent/skills/worker-management/scripts/push-worker-skills.sh" ""
```

Sources: [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:18-167]()

---

## 4. Notification and Synchronization

Once MinIO storage and the Worker Custom Resource are updated, `push-worker-skills.sh` dispatches an asynchronous Matrix notification via `notify_worker()` to the Worker's dedicated room [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:66-94]().

### Matrix Notification Payload
The notification constructs an `m.room.message` event with explicit user mention metadata (`m.mentions`), instructing the target Worker to execute its `file-sync` capability immediately [manager/agent/worker-skills/README.md:66](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:80-85]():

```json
{
  "msgtype": "m.text",
  "body": "@amy-ai:example.com Your Manager updated these workspace skills: [competition-skill]. Use your file-sync skill now to pull the latest files.",
  "m.mentions": {
    "user_ids": ["@amy-ai:example.com"]
  }
}
```

If Matrix delivery is unavailable (e.g., during offline bootstrapping or when `--no-notify` is passed), the 5-minute periodic synchronization loop built into Worker runtimes acts as a reliable fallback [manager/agent/skills/worker-management/SKILL.md:64](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:75-78, 102]().

Sources: [manager/agent/skills/worker-management/SKILL.md:64](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:66-94]()

---

# Page: Worker & Team Agent Prompt Packs

# Worker & Team Agent Prompt Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/manager-guide.md](docs/usage/manager-guide.md)
- [docs/zh-cn/usage/manager-guide.md](docs/zh-cn/usage/manager-guide.md)
- [manager/agent/copaw-manager-agent/AGENTS.md](manager/agent/copaw-manager-agent/AGENTS.md)
- [manager/agent/copaw-manager-agent/HEARTBEAT.md](manager/agent/copaw-manager-agent/HEARTBEAT.md)
- [manager/agent/copaw-worker-agent/AGENTS.md](manager/agent/copaw-worker-agent/AGENTS.md)
- [manager/agent/copaw-worker-agent/skills/file-sharing/SKILL.md](manager/agent/copaw-worker-agent/skills/file-sharing/SKILL.md)
- [manager/agent/skills/task-management/references/finite-tasks.md](manager/agent/skills/task-management/references/finite-tasks.md)
- [manager/agent/skills/task-management/references/infinite-tasks.md](manager/agent/skills/task-management/references/infinite-tasks.md)
- [manager/agent/skills/worker-management/scripts/install-worker-skill.sh](manager/agent/skills/worker-management/scripts/install-worker-skill.sh)
- [manager/agent/team-leader-agent/AGENTS.md](manager/agent/team-leader-agent/AGENTS.md)
- [manager/agent/team-leader-agent/skills/file-sharing/SKILL.md](manager/agent/team-leader-agent/skills/file-sharing/SKILL.md)
- [manager/agent/team-leader-agent/skills/mcporter/SKILL.md](manager/agent/team-leader-agent/skills/mcporter/SKILL.md)
- [manager/agent/team-leader-agent/skills/organization/SKILL.md](manager/agent/team-leader-agent/skills/organization/SKILL.md)
- [manager/agent/team-leader-agent/skills/project-management/SKILL.md](manager/agent/team-leader-agent/skills/project-management/SKILL.md)
- [manager/agent/team-leader-agent/skills/project-management/references/dag-execution.md](manager/agent/team-leader-agent/skills/project-management/references/dag-execution.md)
- [manager/agent/team-leader-agent/skills/task-management/SKILL.md](manager/agent/team-leader-agent/skills/task-management/SKILL.md)
- [manager/agent/worker-agent/AGENTS.md](manager/agent/worker-agent/AGENTS.md)

</details>



## Purpose and Scope

This page documents the per-runtime agent prompt bundles located under `manager/agent/`: `worker-agent`, `copaw-worker-agent`, `hermes-worker-agent`, `openhuman-worker-agent`, and `team-leader-agent`. These prompt packs define the foundational instructions (`AGENTS.md`), identity definitions (`SOUL.md`), skill associations, and lifecycle boundaries injected into each agent container or process at deployment time.

Sources: `manager/agent/worker-agent/AGENTS.md`, `manager/agent/copaw-worker-agent/AGENTS.md`, `manager/agent/team-leader-agent/AGENTS.md` [manager/agent/worker-agent/AGENTS.md:1-126](), [manager/agent/copaw-worker-agent/AGENTS.md:1-121](), [manager/agent/team-leader-agent/AGENTS.md:1-91]()

---

## 1. Architecture of Agent Prompt Bundles

The controller’s backend deployer populates agent workspaces with runtime-specific prompt templates stored under `manager/agent/`. Each bundle configures how an agent interacts with Matrix rooms, synchronizes state via MinIO, executes tools through `mcporter`, and handles task lifecycles.

### Prompt Pack Matrix

| Prompt Pack Directory | Target Runtime | Primary Communication Channel | Core Tool Interface | Key File Bindings |
|-----------------------|----------------|-------------------------------|---------------------|-------------------|
| `worker-agent/` | OpenClaw (Node.js) | Matrix Room (`Worker: <name>`) | `mcporter`, `agentteams-sync` | `SOUL.md`, `openclaw.json`, `memory/` |
| `copaw-worker-agent/` | CoPaw / QwenPaw (Python) | Matrix Room / `taskflow` MCP | `taskflow`, `filesync`, `communication` | `SOUL.md`, `skills/`, `shared/` |
| `hermes-worker-agent/` | Hermes (Python) | Matrix Room (Custom `MatrixAdapter`) | Hermes CLI / SQLite state | `config.yaml`, `.env`, `state.db` |
| `openhuman-worker-agent/` | OpenHuman (Rust) | Matrix E2EE Rooms | Native Rust binary bindings | `SOUL.md`, MinIO bindings |
| `team-leader-agent/` | QwenPaw Team Leader | Team Room & Leader DM | `projectflow`, `taskflow`, `filesync` | `SOUL.md`, `HEARTBEAT.md`, `shared/projects/` |

Sources: `manager/agent/worker-agent/AGENTS.md`, `manager/agent/copaw-worker-agent/AGENTS.md`, `manager/agent/team-leader-agent/AGENTS.md` [manager/agent/worker-agent/AGENTS.md:1-70](), [manager/agent/copaw-worker-agent/AGENTS.md:1-45](), [manager/agent/team-leader-agent/AGENTS.md:1-15]()

```mermaid
graph TD
    Controller["agentteams-controller"] -->|Injects prompt templates| PackDir["manager/agent/"]
    PackDir -->|"manager/agent/worker-agent/AGENTS.md"| OpenClawNode["OpenClaw Runtime Container"]
    PackDir -->|"manager/agent/copaw-worker-agent/AGENTS.md"| QwenPawNode["QwenPaw / CoPaw Runtime Container"]
    PackDir -->|"manager/agent/team-leader-agent/AGENTS.md"| TeamLeaderNode["Team Leader Coordinator Container"]
    OpenClawNode -->|Reads| SOUL1["~/SOUL.md & AGENTS.md"]
    QwenPawNode -->|Reads| SOUL2["~/SOUL.md & taskflow MCP"]
    TeamLeaderNode -->|Drives| ProjectFlow["shared/projects/ DAG & Loop Engine"]
```
*Figure 1: Natural Language Space to Code Entity Space — Prompt Pack Injection Pipeline.*

Sources: `manager/agent/worker-agent/AGENTS.md`, `manager/agent/copaw-worker-agent/AGENTS.md`, `manager/agent/team-leader-agent/AGENTS.md` [manager/agent/worker-agent/AGENTS.md:1-15](), [manager/agent/copaw-worker-agent/AGENTS.md:1-35](), [manager/agent/team-leader-agent/AGENTS.md:1-15]()

---

## 2. Worker Agent Prompt Packs (`worker-agent` & `copaw-worker-agent`)

Worker prompt packs govern individual execution nodes. They establish strict protocol boundaries regarding task acceptance, progress reporting, and MinIO storage interaction.

### Workspace & Storage Rules

- **Agent Home (`~/`)**: Contains local state, `SOUL.md`, configuration files, and custom skills (`skills/`) [manager/agent/worker-agent/AGENTS.md:3-5]().
- **Shared Storage (`/root/agentteams-fs/shared/`)**: Collaboration space for tasks, knowledge, and deliverables. Workers must explicitly sync via `mc cp`, `mc mirror`, or the `taskflow` tool [manager/agent/worker-agent/AGENTS.md:29-30](), [manager/agent/copaw-worker-agent/skills/file-sharing/SKILL.md:26-28]().
- **Write Restrictions**: Workers are strictly limited to writing within `${AGENTTEAMS_STORAGE_PREFIX}/agents/${AGENTTEAMS_WORKER_NAME}/` and `${AGENTTEAMS_STORAGE_PREFIX}/shared/`. All other paths return `403` [manager/agent/worker-agent/AGENTS.md:30]().

### Communication Protocols

- **Full Matrix ID Mentions**: @mentions must include the domain (`@worker-name:matrix-local.agentteams.io:18080`). Bare localparts fail to wake the agent [manager/agent/worker-agent/AGENTS.md:19]().
- **NO_REPLY Protocol**: `NO_REPLY` is a standalone response. It must never be combined with other text content, or the payload is dropped by the router [manager/agent/worker-agent/AGENTS.md:22](), [manager/agent/copaw-worker-agent/AGENTS.md:23-27]().
- **Noisy Mention Avoidance**: Workers must not @mention coordinators for mid-task logs, acknowledgments ("Got it"), or farewells [manager/agent/worker-agent/AGENTS.md:24]().

Sources: `manager/agent/worker-agent/AGENTS.md`, `manager/agent/copaw-worker-agent/AGENTS.md` [manager/agent/worker-agent/AGENTS.md:1-126](), [manager/agent/copaw-worker-agent/AGENTS.md:1-121]()

```mermaid
sequenceDiagram
    participant Coordinator as Team Leader / Manager
    participant Matrix as Tuwunel Matrix Room
    participant Worker as Worker Agent Container
    participant MinIO as MinIO Storage Prefix

    Coordinator->>Matrix: "@worker-name:domain ASSIGN_TASK: task-01"
    Matrix->>Worker: Wake up on explicit @mention
    Worker->>MinIO: agentteams-sync (Pull task spec)
    MinIO-->>Worker: task-01/spec.md
    Worker->>Worker: Execute task & write deliverables
    Worker->>MinIO: Push results to shared/tasks/task-01/
    Worker->>Matrix: "@coordinator:domain TASK_COMPLETED: task-01"
```
*Figure 2: Natural Language Space to Code Entity Space — Worker Execution Data Flow (`manager/agent/worker-agent/AGENTS.md` & `manager/agent/copaw-worker-agent/AGENTS.md`).*

Sources: `manager/agent/worker-agent/AGENTS.md`, `manager/agent/copaw-worker-agent/AGENTS.md` [manager/agent/worker-agent/AGENTS.md:117-126](), [manager/agent/copaw-worker-agent/AGENTS.md:44-56]()

---

## 3. Team Leader Agent Prompt Packs (`team-leader-agent`)

The `team-leader-agent` prompt pack coordinates team members, translates user requirements into structured DAG or Loop projects, and manages task delegations using QwenPaw MCP tools [manager/agent/team-leader-agent/AGENTS.md:18-25]().

### Core Responsibilities
- **Project Decomposition**: Convert external goals into structured projects under `shared/projects/{project-id}/` via `projectflow` [manager/agent/team-leader-agent/skills/project-management/SKILL.md:10-22]().
- **Task Delegation**: Assign ready nodes to qualified workers using `taskflow(action="delegate_task")` [manager/agent/team-leader-agent/skills/task-management/SKILL.md:54-56]().
- **Result Verification**: Collect Worker results (`result.md`), check completion statuses (`SUCCESS`, `BLOCKED`, `REVISION_NEEDED`), and advance the project graph [manager/agent/team-leader-agent/skills/task-management/SKILL.md:16-21]().

### Worker Name Canonicality
To prevent routing failures, the Team Leader must resolve worker names mechanically from the controller CR rather than guessing or parsing display strings [manager/agent/team-leader-agent/skills/task-management/SKILL.md:112-115]().

```bash
# Resolve team CR name and extract localpart from matrixUserID
TEAM_CR="$(agt get workers "${AGENTTEAMS_WORKER_CR_NAME:-$AGENTTEAMS_WORKER_NAME}" -o json | jq -r '.team')"
agt get workers --team "$TEAM_CR" -o json
```
*Listing 1: Extracting worker localpart for `assigned_to` fields [manager/agent/team-leader-agent/skills/task-management/SKILL.md:120-127]().*

Sources: `manager/agent/team-leader-agent/AGENTS.md`, `manager/agent/team-leader-agent/skills/task-management/SKILL.md`, `manager/agent/team-leader-agent/skills/project-management/SKILL.md` [manager/agent/team-leader-agent/AGENTS.md:1-91](), [manager/agent/team-leader-agent/skills/task-management/SKILL.md:1-174](), [manager/agent/team-leader-agent/skills/project-management/SKILL.md:1-181]()

---

## 4. Skill Distribution & Lifecycle References

Prompt packs depend on bundled skills and lifecycle scripts under `manager/agent/skills/` to manage container states, skill validation, and dynamic installations [manager/agent/skills/worker-management/references/create-worker.md:1-15](), [manager/agent/copaw-manager-agent/HEARTBEAT.md:44-53]().

### Key Lifecycle Management Scripts

| Script Path | Action Flag | Description |
|-------------|-------------|-------------|
| `lifecycle-worker.sh` | `--action sync-status` | Syncs all worker container statuses in `~/worker-lifecycle.json` [manager/agent/copaw-manager-agent/HEARTBEAT.md:45-47]() |
| `lifecycle-worker.sh` | `--action check-idle` | Evaluates idle duration against `idle_timeout_minutes` and auto-stops expired workers [manager/agent/copaw-manager-agent/HEARTBEAT.md:45-47]() |
| `lifecycle-worker.sh` | `--action ensure-ready` | Ensures target worker container is running (auto-starts or recreates if missing) [manager/agent/copaw-manager-agent/HEARTBEAT.md:45-53]() |
| `install-worker-skill.sh` | `--worker --archive` | Safely extracts and validates ZIP skill archives via `safe-extract-worker-skill.py` before pushing to worker storage [manager/agent/skills/worker-management/scripts/install-worker-skill.sh:1-38]() |

Sources: `manager/agent/copaw-manager-agent/HEARTBEAT.md`, `manager/agent/skills/worker-management/scripts/install-worker-skill.sh` [manager/agent/copaw-manager-agent/HEARTBEAT.md:40-68](), [manager/agent/skills/worker-management/scripts/install-worker-skill.sh:1-141]()

---

# Page: Worker Runtimes

# Worker Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl](manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl)
- [manager/configs/manager-openclaw.json.tmpl](manager/configs/manager-openclaw.json.tmpl)
- [manager/scripts/init/start-manager-agent.sh](manager/scripts/init/start-manager-agent.sh)
- [tests/test-22-delete-worker-cleanup.sh](tests/test-22-delete-worker-cleanup.sh)
- [tests/test-23-runtime-switch.sh](tests/test-23-runtime-switch.sh)
- [tests/test-25-name-validation.sh](tests/test-25-name-validation.sh)
- [worker/scripts/worker-entrypoint.sh](worker/scripts/worker-entrypoint.sh)

</details>



Worker Runtimes are the execution environments where AgentTeams workers perform their assigned tasks. While the Manager Agent (coordinator) orchestrates work, the Workers provide domain-specific capabilities such as coding, data analysis, and research. 

AgentTeams supports a heterogeneous runtime model, allowing different agents to run on different technology stacks (Node.js, Python, Rust) while adhering to a unified communication and file synchronization protocol [manager/agent/skills/worker-management/SKILL.md:13-23](). The platform supports multiple runtime architectures, providing migration paths from legacy runtimes to unified frameworks.

Sources: [manager/agent/skills/worker-management/SKILL.md:13-23](), [worker/Dockerfile:1-80]()

### Common Entrypoint Pattern

All worker runtimes follow a standardized startup sequence defined in their respective entrypoint scripts. This ensures that regardless of the underlying language, every worker initializes its environment, pulls its configuration from MinIO, and starts the file synchronization loop.

1.  **Environment Bootstrap**: Sources shared shell libraries (e.g., `agentteams-env.sh`) to prepare the container environment [worker/Dockerfile:58-59]().
2.  **Storage Configuration**: Configures the `mc` (MinIO Client) alias using controller-issued storage credentials or static environment variables [worker/Dockerfile:61-63]().
3.  **Config Pull**: Synchronizes the worker's workspace (containing configuration, `SOUL.md`, and `AGENTS.md`) from the centralized storage prefix `${AGENTTEAMS_STORAGE_PREFIX}/agents/${WORKER_NAME}/` [worker/Dockerfile:75-80]().
4.  **Runtime Initialization**: The specific runtime binary or daemon starts, loading its configuration files [worker/Dockerfile:80-80]().
5.  **File Sync Activation**: Launches the sync loop to handle bidirectional file updates between the container and MinIO [worker/Dockerfile:67-68]().

Sources: [worker/Dockerfile:1-80](), [manager/Dockerfile:1-86]()

### Runtime Comparison Table

Admin users can select the runtime during worker creation via the `agt create worker --runtime <type>` flag [manager/agent/skills/worker-management/SKILL.md:10-23]().

| Runtime | Language | RAM | Best For | Key Code Entity |
| :--- | :--- | :--- | :--- | :--- |
| **`openclaw`** | Node.js 22 | ~500MB | General tasks (Default) | `agentteams/openclaw-base` image [worker/Dockerfile:13-25]() |
| **`copaw`** | Python | ~150MB | Python/AgentScope tasks | `copaw-worker` package [manager/agent/skills/worker-management/SKILL.md:18-18]() |
| **`qwenpaw`** | Python | ~150MB | QwenPaw 2.0 plugins | `qwenpaw-worker` package [manager/agent/skills/worker-management/SKILL.md:19-19]() |
| **`hermes`** | Python | ~200MB | hermes-agent framework | `hermes-worker` package [manager/agent/skills/worker-management/SKILL.md:20-20]() |
| **`openhuman`** | Rust | ~300MB | Native Matrix / E2EE | `openhuman-worker` binary [manager/agent/skills/worker-management/SKILL.md:21-21]() |

Sources: [manager/agent/skills/worker-management/SKILL.md:13-23](), [worker/Dockerfile:13-25]()

### Architecture: Natural Language to Code Entity Mapping

The following diagrams bridge the conceptual "Natural Language Space" of agent instructions to the "Code Entity Space" of the worker runtime.

**Diagram: Worker Configuration and Execution Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["CreateWorkerAlice"] --> B["AGENTS.md Instructions"]
        C["SOUL.md Identity"] --> B
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["worker-entrypoint.sh"] -- "Pulls" --> E["MinIO Prefix Agents Alice"]
        E -- "Loads" --> F["openclaw.json"]
        F -- "Starts Daemon" --> G["openclaw.mjs"]
        G -- "Uses Native SDK" --> H["matrix-sdk-crypto"]
        H -- "Listens for" --> I["Matrix Mentions"]
        I -- "Triggers" --> J["mcporter CLI"]
    end

    B -.->|Materialized by Controller| E
    G -.->|Linked to| K["/usr/local/bin/openclaw"]
    H -.->|Native Addon| L["matrix-sdk-crypto.node"]
    J -.->|Invokes| M["MCP Server Tools"]
```
Sources: [worker/Dockerfile:65-80](), [manager/agent/skills/worker-management/SKILL.md:31-50]()

**Diagram: Synchronization Entity Mapping**
```mermaid
graph LR
    subgraph LocalContainerRuntime ["Local Container Runtime"]
        W["WORKSPACE root dir"]
        S["SCRIPTS lib dir"]
        SK["SKILLS worker dir"]
    end

    subgraph ObjectStorageMinIO ["Object Storage MinIO"]
        M_CFG["AGENTTEAMS STORAGE PREFIX agents worker name"]
        M_SHR["AGENTTEAMS STORAGE PREFIX shared"]
    end

    W -- "mc-mirror-push" --> M_CFG
    M_CFG -- "mc-mirror-pull" --> W
    SK -- "push-worker-skills.sh" --> M_CFG
    S -- "agentteams-env.sh" --> W
```
Sources: [worker/Dockerfile:58-64](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:35-55]()

### The Runtimes

#### 5.1 OpenClaw Runtime (Node.js)
The default runtime for standard workers based on the `openclaw-base` image, providing Node.js 22 and core process management. It handles session states via `.jsonl` files and coordinates through standard entrypoint scripts and configuration merging utilities.
For details, see [OpenClaw Runtime (Node.js)](#5.1).

#### 5.2 CoPaw Runtime (Python)
A Python-based worker environment designed for integration with AgentScope and matrix channel communication. It features dedicated lifecycle management, message history injection, and synchronization hooks.
For details, see [CoPaw Runtime (Python)](#5.2).

#### 5.3 QwenPaw Runtime (Python/QwenPaw)
A unified Python runtime integrating with the TeamHarness and WorkerFlow plugin architectures. It operates as a daemon supporting desired-state apply loops via `runtime.yaml` and heartbeat reporting.
For details, see [QwenPaw Runtime (Python/QwenPaw)](#5.3).

#### 5.4 Hermes Runtime (Python/hermes-agent)
A streamlined Python runtime wrapping the `hermes-agent` framework. It utilizes a custom `matrix-nio` adapter and integrates with SQLite-backed state management while maintaining policy parity with CoPaw.
For details, see [Hermes Runtime (Python/hermes-agent)](#5.4).

#### 5.5 OpenHuman Runtime (Rust)
A high-performance Rust implementation featuring native Matrix support, end-to-end encryption capabilities, and MinIO storage synchronization integrated with the `agt` CLI.
For details, see [OpenHuman Runtime (Rust)](#5.5).

#### 5.6 DeepSeek Harness Runtime (Experimental)
An experimental worker harness providing specialized entrypoint scripts, helper modules for runtime environment projection, and custom matrix bridging test suites.
For details, see [DeepSeek Harness Runtime (Experimental)](#5.6).

Sources: [worker/Dockerfile:1-80](), [manager/agent/skills/worker-management/SKILL.md:13-23]()

---

# Page: OpenClaw Runtime (Node.js)

# OpenClaw Runtime (Node.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [agentteams-controller/Dockerfile.embedded](agentteams-controller/Dockerfile.embedded)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl](manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl)
- [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh](manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh)
- [manager/configs/manager-openclaw.json.tmpl](manager/configs/manager-openclaw.json.tmpl)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [manager/scripts/init/start-manager-agent.sh](manager/scripts/init/start-manager-agent.sh)
- [manager/scripts/init/start-mc-mirror.sh](manager/scripts/init/start-mc-mirror.sh)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)
- [shared/lib/mc-mirror-scope.sh](shared/lib/mc-mirror-scope.sh)
- [shared/lib/merge-openclaw-config.sh](shared/lib/merge-openclaw-config.sh)
- [shared/lib/worker-file-sync.sh](shared/lib/worker-file-sync.sh)
- [shared/tests/test-mc-mirror-scope.sh](shared/tests/test-mc-mirror-scope.sh)
- [shared/tests/test-merge-openclaw-config.sh](shared/tests/test-merge-openclaw-config.sh)
- [shared/tests/test-worker-file-sync.sh](shared/tests/test-worker-file-sync.sh)
- [worker/scripts/worker-entrypoint.sh](worker/scripts/worker-entrypoint.sh)

</details>



The **OpenClaw Runtime** is the primary Node.js-based execution environment for agents in the AgentTeams ecosystem. It provides core capabilities for Matrix-based communication, tool execution via MCP (Model Context Protocol), and session persistence. The runtime is packaged as the `openclaw-base` Docker image, serving as the foundational image for both the Manager Agent and standard OpenClaw Workers [openclaw-base/Dockerfile:1-8](), [worker/scripts/worker-entrypoint.sh:1-8]().

Sources: `openclaw-base/Dockerfile:1-8](), [worker/scripts/worker-entrypoint.sh:1-8]()`

---

## Infrastructure: `openclaw-base` Image

The `openclaw-base` image is a streamlined Ubuntu 24.04 environment optimized for agent execution [openclaw-base/Dockerfile:21-22](). It excludes heavy infrastructure components (such as Higress or Envoy), which are managed by the controller control plane or bundled separately [openclaw-base/Dockerfile:4-8]().

### Key Components & Build Steps
*   **Base OS & Utilities**: Ubuntu 24.04 (Noble) with build essentials, `git`, `python3`, `make`, `g++`, `curl`, `jq`, and `gettext-base` [openclaw-base/Dockerfile:21-55]().
*   **Node.js Environment**: Node.js 22 installed via NodeSource, along with package manager `pnpm` [openclaw-base/Dockerfile:57-62]().
*   **OpenClaw Engine**: Cloned from `higress-group/openclaw` and pinned to commit `2f35b6fa6b65d012e3b0c9f24af3f8a4b617a6e0`, then built and optimized [openclaw-base/Dockerfile:68-76]().
*   **Native Addons**: Fetches and installs `matrix-sdk-crypto-nodejs` native bindings (`matrix-sdk-crypto.linux-x64-gnu.node` or `matrix-sdk-crypto.linux-arm64-gnu.node`) for end-to-end encryption (E2EE) support [openclaw-base/Dockerfile:78-101]().
*   **Shared CLIs**: Globally installs `mcporter` (MCP tool invocation), `skills` (skill management), and `@nacos-group/cli` [openclaw-base/Dockerfile:123-124]().

Sources: `openclaw-base/Dockerfile:1-131()`

---

## Workspace Structure & Entrypoint

The OpenClaw runtime maps the agent's home directory (`~/`) to a persistent path in the centralized file system (`/root/agentteams-fs/agents/<WORKER_NAME>/`), ensuring personality, memory, and configurations survive container restarts [worker/scripts/worker-entrypoint.sh:5-8]().

### Workspace Layout Matrix
| File/Directory | Role | Source of Truth |
| :--- | :--- | :--- |
| `~/openclaw.json` | Core runtime configuration (models, channels, plugins) | Local merged with Remote [worker/scripts/worker-entrypoint.sh:95-96]() |
| `~/SOUL.md` | Agent identity, role, and personality rules | Centralized storage [manager/agent/worker-agent/AGENTS.md:12]() |
| `~/AGENTS.md` | Codebase navigation and behavioral protocol | Centralized storage [manager/agent/worker-agent/AGENTS.md:1-5]() |
| `~/memory/` | Daily logs (`YYYY-MM-DD.md`) and long-term `MEMORY.md` | Local Worker disk [manager/agent/worker-agent/AGENTS.md:33-40]() |
| `~/skills/` | Tool-backed capabilities and skill definitions | Combined Builtin + Custom [manager/agent/worker-agent/AGENTS.md:49-56]() |
| `/root/agentteams-fs/shared/` | Shared tasks, knowledge, and collaboration space | MinIO S3 [manager/agent/worker-agent/AGENTS.md:6]() |

### Entrypoint Execution Flow (`worker-entrypoint.sh`)
The worker initialization script handles setting up the environment before launching the Node.js process:
1.  **Credential Configuration**: Configures the `mc` alias using controller-issued STS credentials or static environment variables [worker/scripts/worker-entrypoint.sh:39-50]().
2.  **Config & Shared Data Sync**: Mirrors the worker's specific prefix (`agents/<WORKER_NAME>/`) and the shared prefix (`shared/`) from MinIO to the local workspace [worker/scripts/worker-entrypoint.sh:57-70]().
3.  **Sanity Verification**: Retries until `openclaw.json`, `SOUL.md`, and `AGENTS.md` are present [worker/scripts/worker-entrypoint.sh:78-91]().
4.  **Diagnostics & Plugins**: Optionally installs `diagnostics-otel` npm dependencies if metrics are enabled [worker/scripts/worker-entrypoint.sh:118-133]().
5.  **Skill Restoration**: Restores skills from MinIO if `skills-lock.json` is present and the skill directory is otherwise empty [worker/scripts/worker-entrypoint.sh:136-140]().

Sources: `worker/scripts/worker-entrypoint.sh:1-150()`, `manager/agent/worker-agent/AGENTS.md:1-60()`

---

## Configuration Management (`openclaw.json`) & `merge-openclaw-config.sh`

The `openclaw.json` file controls model providers, gateway bindings, communication channels, and loaded extensions. In managed workers, the configuration is kept synchronized via `merge-openclaw-config.sh`.

### Local-First Merge Strategy
The `merge_openclaw_config` function implements a "local-first" policy [shared/lib/merge-openclaw-config.sh:24-72](). When pulling updates from MinIO, local modifications are preserved while Manager-managed slices are overlaid:
*   **Models & Gateway**: Overwritten completely by remote configurations [shared/lib/merge-openclaw-config.sh:46-47]().
*   **Channels**: Deep-merged where remote settings take precedence on shared keys, but local extensions are preserved [shared/lib/merge-openclaw-config.sh:48-50]().
*   **Matrix Access Token**: Retains the local worker token to prevent authentication loss upon re-login [shared/lib/merge-openclaw-config.sh:51-53]().
*   **Plugin Entries (`plugins.entries`)**: Deep-merged so local user customizations (such as memory-core dreaming schedules) survive periodic syncs [shared/lib/merge-openclaw-config.sh:57-59]().
*   **Plugin Paths (`plugins.load.paths`)**: Merged as a unique union of both paths [shared/lib/merge-openclaw-config.sh:60-62]().

Sources: `shared/lib/merge-openclaw-config.sh:1-72()`, `manager/configs/manager-openclaw.json.tmpl:1-144()`

---

## Session & Protocol Management

### Session `.jsonl` Management
OpenClaw stores conversational turns and session history in newline-delimited JSON (`.jsonl`) files. The runtime handles session scoping via configuration rules:
*   `dmScope`: Set to `per-channel-peer` for direct messaging isolation [manager/configs/manager-openclaw.json.tmpl:125]().
*   `resetByType`: Configures automatic daily resets for both DMs and group chats at specific hours (e.g., daily at hour 4) [manager/configs/manager-openclaw.json.tmpl:126-129]().

### Protocol Discipline
Agents operating inside the runtime are governed by strict prompt instructions (`AGENTS.md`):
*   **Mention Policy**: Matrix group channels require agents to be explicitly `@mentioned` with their full user ID; otherwise, messages are ignored.
*   **Credential Protection**: Non-overridable rules prohibit agents from exposing API keys, tokens, or credential files.

Sources: `manager/configs/manager-openclaw.json.tmpl:124-130()`, `manager/agent/worker-agent/AGENTS.md:72-152()`

---

## Runtime Interaction Diagrams

### Natural Language Space to Code Entity Space Mapping
This diagram links natural-language execution concepts to their concrete code entities within the OpenClaw Node.js runtime container, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["AgentIdentity"]
        B["ToolCapabilities"]
        C["SessionPersistence"]
    end

    subgraph CodeEntitySpace
        A --- D["SOUL.md / AGENTS.md"]
        B --- E["mcporter"]
        B --- F["skills/ directory"]
        C --- G["openclaw.json"]
        
        subgraph NodejsRuntime
            H["openclaw.mjs"]
            I["matrix-sdk-crypto.node"]
        end
        
        D -.-> H
        E -.-> H
        F -.-> H
        G -.-> H
        I -.-> H
    end
```
Sources: `openclaw-base/Dockerfile:102-103()`, `manager/agent/worker-agent/AGENTS.md:5-7()`, `openclaw-base/Dockerfile:78-86()`

### Configuration Sync & Merge Data Flow
The sequence below outlines how `worker-entrypoint.sh` and `merge-openclaw-config.sh` synchronize remote state from MinIO while protecting local customizations.

```mermaid
sequenceDiagram
    participant MinIO as "MinIO (Remote Storage)"
    participant Script as "worker-entrypoint.sh"
    participant Merger as "merge-openclaw-config.sh"
    participant Runtime as "openclaw.mjs (Node.js)"

    Note over Script: "Container Startup Sequence"
    Script->>MinIO: "mc mirror (Pull Worker Prefix)"
    MinIO-->>Script: "Return openclaw.json, SOUL.md, AGENTS.md"
    Script->>Merger: "merge_openclaw_config(remote, local)"
    Note over Merger: "Local-first merge: models/gateway overwrite, channels deep-merge"
    Merger->>Script: "Write merged openclaw.json"
    Script->>Runtime: "Launch openclaw run"
    Note over Runtime: "Agent processes tasks & updates memory"
    Runtime->>MinIO: "mc mirror (Push shared/tasks/)"
```
Sources: `worker/scripts/worker-entrypoint.sh:57-96()`, `shared/lib/merge-openclaw-config.sh:24-70()`, `manager/agent/worker-agent/AGENTS.md:125-128()`

---

# Page: CoPaw Runtime (Python)

# CoPaw Runtime (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [copaw/Dockerfile](copaw/Dockerfile)
- [copaw/pyproject.toml](copaw/pyproject.toml)
- [copaw/scripts/patch_agentscope_lazy.py](copaw/scripts/patch_agentscope_lazy.py)
- [copaw/scripts/patch_agentscope_runtime_lazy.py](copaw/scripts/patch_agentscope_runtime_lazy.py)
- [copaw/scripts/patch_reme_lazy.py](copaw/scripts/patch_reme_lazy.py)
- [copaw/src/copaw_worker/bridge.py](copaw/src/copaw_worker/bridge.py)
- [copaw/src/copaw_worker/cli.py](copaw/src/copaw_worker/cli.py)
- [copaw/src/copaw_worker/hooks/message_filter.py](copaw/src/copaw_worker/hooks/message_filter.py)
- [copaw/src/copaw_worker/hooks/tools/message.py](copaw/src/copaw_worker/hooks/tools/message.py)
- [copaw/src/copaw_worker/hooks/tools/taskflow.py](copaw/src/copaw_worker/hooks/tools/taskflow.py)
- [copaw/src/copaw_worker/matrix_channel.py](copaw/src/copaw_worker/matrix_channel.py)
- [copaw/src/copaw_worker/sync.py](copaw/src/copaw_worker/sync.py)
- [copaw/src/copaw_worker/templates/agent.manager.json](copaw/src/copaw_worker/templates/agent.manager.json)
- [copaw/src/copaw_worker/templates/agent.worker.json](copaw/src/copaw_worker/templates/agent.worker.json)
- [copaw/src/copaw_worker/templates/config.json](copaw/src/copaw_worker/templates/config.json)
- [copaw/src/copaw_worker/worker.py](copaw/src/copaw_worker/worker.py)
- [copaw/src/matrix/channel.py](copaw/src/matrix/channel.py)
- [copaw/src/matrix/config.py](copaw/src/matrix/config.py)
- [copaw/tests/test_channel_mention.py](copaw/tests/test_channel_mention.py)
- [copaw/tests/test_cli.py](copaw/tests/test_cli.py)
- [copaw/tests/test_message_tool.py](copaw/tests/test_message_tool.py)
- [copaw/tests/test_sync.py](copaw/tests/test_sync.py)
- [copaw/tests/test_taskflow_tool.py](copaw/tests/test_taskflow_tool.py)
- [copaw/tests/test_worker_matrix_channel.py](copaw/tests/test_worker_matrix_channel.py)

</details>



The **CoPaw Runtime** is a Python-based worker implementation for AgentTeams, packaged under the `copaw-worker` project [copaw/pyproject.toml:1-32](). It bridges the OpenClaw configuration standard with the CoPaw (Collaborative Python Agent Worker) framework built upon AgentScope. This runtime is designed for high-performance Python agents, supporting advanced Matrix features like end-to-end encryption (E2EE), mention detection, history injection, and v1.2.x Team assignment workflows.

---

## 1. Worker Lifecycle & Bootstrap

The `Worker` class defined in `copaw_worker/worker.py` manages the complete lifecycle of a Python-based agent, following a strict sequence to synchronize state from MinIO/OSS storage before handing execution control over to the CoPaw engine [copaw/src/copaw_worker/worker.py:39-180]().

### Bootstrap Sequence
1. **Dependency Check**: Verifies that the `mc` (MinIO Client) binary is available on the system `PATH` [copaw/src/copaw_worker/worker.py:90-91]().
2. **Initial Mirror**: Performs a full `mirror_all()` via `FileSync` from the remote storage bucket to the local `install_dir`, restoring worker configurations, session files, and agent identities [copaw/src/copaw_worker/worker.py:94-116]().
3. **Matrix Re-login**: Performs a fresh Matrix login via `_matrix_relogin` to generate a new `device_id`, ensuring cryptographic consistency under E2EE [copaw/src/copaw_worker/worker.py:129-134]().
4. **Configuration Bridge**: Translates the unified `openclaw.json` into CoPaw-specific configuration files (`config.json` and `providers.json`) inside the `.copaw` working directory via `bridge_standard_to_runtime` [copaw/src/copaw_worker/worker.py:141-164]().
5. **Skill Installation**: Symlinks and registers Python skills from the standard space into the CoPaw workspace [copaw/src/copaw_worker/worker.py:165-167]().
6. **Background Loops**: Spawns asynchronous loops for configuration/file polling (`sync_loop`) and local-to-remote change pushing (`push_loop`) [copaw/src/copaw_worker/worker.py:169-178]().

### Diagram: Bootstrap Data Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural Language Space: Storage Bucket"
        M_OC["MinIO openclaw.json"]
        M_SK["MinIO skills/"]
        M_MD["MinIO SOUL.md / AGENTS.md"]
    end

    subgraph "Code Entity Space: copaw_worker"
        W_START["Worker.start()"]
        W_SYNC["FileSync.mirror_all()"]
        W_BRIDGE["bridge_standard_to_runtime()"]
    end

    subgraph "Code Entity Space: CoPaw Runtime Workspace"
        CP_CFG["config.json"]
        CP_PROV["providers.json"]
        CP_SK["workspaces/default/skills/"]
        CP_RUN["AgentRunner"]
    end

    M_OC & M_SK & M_MD -->|"mc_mirror"| W_SYNC
    W_SYNC --> W_BRIDGE
    W_BRIDGE -->|"Generate"| CP_CFG
    W_BRIDGE -->|"Generate"| CP_PROV
    W_SYNC -->|"Symlink"| CP_SK
    W_START --> CP_RUN
```
Sources: `copaw/src/copaw_worker/worker.py:81-180]`, `copaw/src/copaw_worker/bridge.py:20-38]`, `copaw/src/copaw_worker/sync.py:7-20()`

---

## 2. Configuration Bridge

The `copaw_worker/bridge.py` module handles the translation from AgentTeams standard formats into CoPaw-compatible files [copaw/src/copaw_worker/bridge.py:1-38]().

* **Prompt Projection**: `sync_outer_prompt_files_to_inner` copies `SOUL.md`, `AGENTS.md`, and `HEARTBEAT.md` into the CoPaw default workspace [copaw/src/copaw_worker/bridge.py:67-84]().
* **Skill Synchronization**: `sync_skills_to_runtime` cleans up unneeded skills, sets executable permissions on scripts, creates directory symlinks, and generates `skill.json` manifests [copaw/src/copaw_worker/bridge.py:125-196]().
* **MCP Server Integration**: `sync_mcporter_config_to_runtime` locates and projects `mcporter-servers.json` or `config/mcporter.json` into the workspace for MCP tool discovery [copaw/src/copaw_worker/bridge.py:107-122]().
* **Gateway Remapping**: `_port_remap` adjusts container-internal ports to match host gateway bindings when operating outside isolated containers [copaw/src/copaw_worker/bridge.py:198-203]().

Sources: `copaw/src/copaw_worker/bridge.py:1-203()`

---

## 3. MatrixChannel & Encryption

The `MatrixChannel` implementation (`copaw_worker/matrix_channel.py` and `matrix/channel.py`) integrates CoPaw with Matrix using `matrix-nio` [copaw/src/copaw_worker/matrix_channel.py:1-44](), [copaw/src/matrix/channel.py:1-48]().

### Mention Detection & History Injection
* **History Buffering**: Incoming messages that do not mention the bot are buffered into a `HistoryEntry` list to provide conversational context [copaw/src/copaw_worker/matrix_channel.py:161-171]().
* **Context Injection**: When an explicit mention arrives, the channel injects buffered history preceded by markers (`HISTORY_CONTEXT_MARKER` and `CURRENT_MESSAGE_MARKER`) [copaw/src/copaw_worker/matrix_channel.py:154-157]().
* **E2EE Support**: Enabled via `MatrixChannelConfig.encryption`, configuring `AsyncClientConfig` with end-to-end encryption via `matrix-nio` and `libolm` [copaw/src/copaw_worker/matrix_channel.py:174-186]().

### Team Assignment Handoff
Team Leaders execute structured task delegations using channel tools and routing rules:
* **Atomic State**: The `taskflow` tool updates shared filesystem task states atomically [copaw/src/copaw_worker/hooks/tools/taskflow.py:19-35]().
* **Mention Delivery**: `MatrixChannel.send` ensures `m.mentions.user_ids` metadata and visible user references are properly populated [copaw/src/matrix/channel.py:43-46](), [copaw/tests/test_channel_mention.py:7-9]().
* **Routing**: `resolve_team_leader_assignment_room` automatically routes leader assignments from direct message rooms into designated team rooms [copaw/src/copaw_worker/hooks/message_filter.py:119-137]().

### Diagram: Matrix Channel Event Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural Language Space: Matrix Room"
        MN_MSG["User / Team Leader Message"]
    end

    subgraph "Code Entity Space: MatrixChannel"
        MC_RECEIVE["MatrixChannel.receive()"]
        MC_BUFFER["HistoryEntry Buffering"]
        MC_MENTION["extract_matrix_mentions()"]
        MC_FILTER["canonicalize_team_worker_mentions()"]
        MC_ROUTE["resolve_team_leader_assignment_room()"]
    end

    subgraph "Code Entity Space: CoPaw Execution"
        CP_ENGINE["AgentRunner / LLM Engine"]
    end

    MN_MSG --> MC_RECEIVE
    MC_RECEIVE --> MC_BUFFER
    MC_BUFFER --> MC_MENTION
    MC_MENTION --> MC_FILTER
    MC_FILTER --> MC_ROUTE
    MC_ROUTE --> CP_ENGINE
```
Sources: `copaw/src/copaw_worker/matrix_channel.py:154-203]`, `copaw/src/matrix/channel.py:43-48]`, `copaw/src/copaw_worker/hooks/message_filter.py:72-137]`, `copaw/tests/test_channel_mention.py:7-9()`

---

## 4. FileSync & Storage Integration

`FileSync` (`copaw_worker/sync.py`) manages bidirectional synchronization against MinIO/OSS object storage using the `mc` CLI [copaw/src/copaw_worker/sync.py:1-20]().

* **Pull Sync (`sync_loop`)**: Periodically refreshes controller-managed worker files such as `openclaw.json`, `config/mcporter.json`, and `skills/` during runtime [copaw/src/copaw_worker/sync.py:7-13]().
* **Push Sync (`push_loop`)**: Periodically uploads eligible local modifications back to the remote storage prefix [copaw/src/copaw_worker/sync.py:14-19]().
* **Config Merging (`_merge_openclaw_config`)**: Implements local-first merge logic combining remote gateway/model settings with local workspace tokens (`accessToken`), preventing credential loss on restart [copaw/src/copaw_worker/sync.py:88-135]().

Sources: `copaw/src/copaw_worker/sync.py:1-135]`, `copaw/src/copaw_worker/worker.py:169-178()`

---

## 5. Hooks & Built-in Tools

The CoPaw runtime exposes custom hooks and tools under `copaw_worker/hooks/tools/` to support worker operations:
* **Taskflow Tool (`taskflow.py`)**: Manages task DAG creation, execution state updates, and worker assignment handoffs [copaw/src/copaw_worker/hooks/tools/taskflow.py:1-35]().
* **Filesync Tool (`filesync.py`)**: Exposes explicit push/pull actions for shared files and skill packages.
* **Message Tool (`message.py`)**: Handles inter-agent messaging and channel broadcasts.
* **Message Filters (`message_filter.py`)**: Normalizes team worker mentions and suppresses internal preambles in leader DMs [copaw/src/copaw_worker/matrix_channel.py:42-43](), [copaw/src/copaw_worker/hooks/message_filter.py:1-43]().

Sources: `copaw/src/copaw_worker/hooks/tools/taskflow.py:1-35]`, `copaw/src/copaw_worker/hooks/message_filter.py:1-43()`, `copaw/src/copaw_worker/matrix_channel.py:42-43()`

---

## 6. Health Probes & Monitoring

Worker health state is tracked through `copaw_worker/health.py`, monitoring component readiness (such as Matrix connectivity, storage synchronization, and agent runner status) and reporting health metrics [copaw/src/copaw_worker/worker.py:33-33]().

Sources: `copaw/src/copaw_worker/health.py:1-50]`, `copaw/src/copaw_worker/worker.py:33-33()`

---

## 7. Headless vs. Console Modes & Dockerfile Patches

The `copaw/Dockerfile` and entrypoint script (`copaw/scripts/copaw-worker-entrypoint.sh`) support two distinct runtime modes optimized for resource consumption:

| Mode | Trigger | Virtual Environment | Characteristics |
| :--- | :--- | :--- | :--- |
| **Standard** | `AGENTTEAMS_CONSOLE_PORT` set | `/opt/venv/standard` | Full CoPaw package from PyPI including the Web UI console [copaw/Dockerfile:9-10]() |
| **Lite** | `AGENTTEAMS_CONSOLE_PORT` unset | `/opt/venv/lite` | GitHub fork with lazy-loading patches for headless agent workers [copaw/Dockerfile:10-11]() |

### Memory Optimization & Patches
* **Jemalloc Integration**: Preloads `libjemalloc.so.2` via `/etc/ld.so.preload` to reduce Python memory fragmentation, yielding ~10-20% RSS savings [copaw/Dockerfile:51-56]().
* **Lazy Module Patching**: Patches heavyweight packages (`reme`, `agentscope`, `agentscope_runtime`) to defer imports of `chromadb`, `pandas`, `opentelemetry`, and `mcp` services until explicitly needed, saving ~170 MB of RSS in headless mode [copaw/Dockerfile:115-132](), [copaw/scripts/patch_reme_lazy.py:2-9]().
* **Matrix Indentation Fix**: Applies an inline `sed` patch during container build to correct an upstream indentation bug in CoPaw's Matrix channel `_sync_loop` [copaw/Dockerfile:97-102]().

Sources: `copaw/Dockerfile:1-142]`, `copaw/scripts/patch_reme_lazy.py:1-65()`

---

# Page: QwenPaw Runtime (Python/QwenPaw)

# QwenPaw Runtime (Python/QwenPaw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwenpaw/Dockerfile](qwenpaw/Dockerfile)
- [qwenpaw/README.md](qwenpaw/README.md)
- [qwenpaw/scripts/install-builtin-qwenpaw-plugins.py](qwenpaw/scripts/install-builtin-qwenpaw-plugins.py)
- [qwenpaw/src/qwenpaw_worker/cli.py](qwenpaw/src/qwenpaw_worker/cli.py)
- [qwenpaw/src/qwenpaw_worker/log.py](qwenpaw/src/qwenpaw_worker/log.py)
- [qwenpaw/src/qwenpaw_worker/sync.py](qwenpaw/src/qwenpaw_worker/sync.py)
- [qwenpaw/src/qwenpaw_worker/update.py](qwenpaw/src/qwenpaw_worker/update.py)
- [qwenpaw/src/qwenpaw_worker/worker.py](qwenpaw/src/qwenpaw_worker/worker.py)
- [qwenpaw/tests/integration/test-real-image-model-api.sh](qwenpaw/tests/integration/test-real-image-model-api.sh)
- [qwenpaw/tests/integration/test-update-runtime-config.sh](qwenpaw/tests/integration/test-update-runtime-config.sh)
- [qwenpaw/tests/test_logging_config.py](qwenpaw/tests/test_logging_config.py)
- [qwenpaw/tests/test_matrix_overlay.py](qwenpaw/tests/test_matrix_overlay.py)
- [qwenpaw/tests/test_package_update.py](qwenpaw/tests/test_package_update.py)
- [qwenpaw/tests/test_sync.py](qwenpaw/tests/test_sync.py)
- [qwenpaw/tests/test_update.py](qwenpaw/tests/test_update.py)
- [qwenpaw/tests/test_worker_lifecycle.py](qwenpaw/tests/test_worker_lifecycle.py)

</details>



## Purpose and Scope
The **QwenPaw Runtime** is a managed Python worker implementation for AgentTeams, provided by the `qwenpaw-worker` package [qwenpaw/README.md:1-9](). It implements a robust daemon for lifecycle management, a desired-state reconciliation loop based on `runtime.yaml` [qwenpaw/src/qwenpaw_worker/worker.py:68-85](), [qwenpaw/src/qwenpaw_worker/update.py:193-211](), and deep integration with the **TeamHarness** and **WorkerFlow** plugin frameworks [qwenpaw/README.md:125-145](). It is optimized for the QwenPaw ecosystem [qwenpaw/README.md:1-9]().

---

## 1. Worker Daemon & Lifecycle

The `Worker` class in `qwenpaw_worker.worker` serves as the primary daemon process [qwenpaw/src/qwenpaw_worker/worker.py:68-85](). It maintains continuous alignment between local runtime state and the controller-projected desired configuration.

### Startup Sequence and Readiness
1. **Environment Preparation**: The `_prepare_env()` method sets up working directories, default workspaces, and environment variables [qwenpaw/src/qwenpaw_worker/worker.py:114-114]().
2. **Storage Restoration**: The `FileSync.mirror_all()` method restores worker-specific and shared files from MinIO [qwenpaw/src/qwenpaw_worker/sync.py:165-188]().
3. **CoPaw Migration**: The runtime executes `_migrate_legacy_state()` to perform an idempotent migration from legacy `.copaw` state to `.qwenpaw`, governed by the `COPAW_MIGRATION_MARKER` (`.copaw-migrated`) [qwenpaw/src/qwenpaw_worker/worker.py:32-32](), [qwenpaw/src/qwenpaw_worker/worker.py:143-143]().
4. **Desired State Application**: Executes an initial `apply_once()` call via `RuntimeUpdater` to reconcile agent packages, model configurations, and MCP policies before entering the main loop [qwenpaw/src/qwenpaw_worker/worker.py:157-172]().
5. **QwenPaw 2.0 Compatibility**: The worker starts the QwenPaw process as an asynchronous subprocess (`_run_qwenpaw()`) and polls `/api/version` until it reports version `2.0.1` [qwenpaw/README.md:23-23]() before registering readiness [qwenpaw/src/qwenpaw_worker/worker.py:92-99]().

### Heartbeat Mechanism
The `WorkerHeartbeat` class writes local status updates to `heartbeat.json` [qwenpaw/src/qwenpaw_worker/worker.py:72-72](). The background loop `run_worker_heartbeat_loop()` probes the QwenPaw API health status and transmits periodic heartbeats to the controller, incorporating `lastActiveAt` telemetry derived from QwenPaw's `agent-status` runtime API [qwenpaw/README.md:70-82]().

### Diagram: Worker Startup and Component Initialization Flow
This diagram bridges natural language space to code entity space by associating startup phases with classes and methods in `qwenpaw_worker.worker` and `qwenpaw_worker.sync`.

```mermaid
sequenceDiagram
    participant Worker as "Worker.start()"
    participant FileSync as "FileSync.mirror_all()"
    participant Updater as "RuntimeUpdater.load()"
    participant API as "QwenPawApiClient"
    participant HB as "WorkerHeartbeat"

    Worker->>HB: "persist()" initial heartbeat.json
    Worker->>FileSync: "mirror_all()" restore storage prefix
    Worker->>Worker: "_migrate_legacy_state()" check COPAW_MIGRATION_MARKER
    Worker->>Updater: "load()" parse runtime.yaml snapshot
    Worker->>Updater: "apply_once()" reconcile initial model/MCP/ACL
    Worker->>API: "GET /api/version" verify 2.0.1 compliance
    Worker->>HB: "run_worker_heartbeat_loop()" start background ticker
```
Sources: [qwenpaw/src/qwenpaw_worker/worker.py:92-185](), [qwenpaw/src/qwenpaw_worker/sync.py:165-188](), [qwenpaw/src/qwenpaw_worker/update.py:193-211]()

---

## 2. Desired-State Apply Loop (`runtime.yaml`)

The `RuntimeUpdater` class executes a continuous reconciliation loop [qwenpaw/src/qwenpaw_worker/update.py:200-250]() reading `runtime.yaml` from the worker's storage prefix [qwenpaw/src/qwenpaw_worker/sync.py:79-86](). This architecture allows the controller to dynamically push configuration updates without restarting agent containers [qwenpaw/README.md:35-57]().

### Reconciliation Targets
* **Agent Packages (`desired.agentPackage`)**: The `AgentPackageManager` downloads and extracts tarball/zip packages, applying `AGENTS.md`, `SOUL.md`, and workspace-scoped files directly into the active QwenPaw workspace and worker storage root [qwenpaw/README.md:52-57]().
* **Custom Skill Distribution (`desired.skills`)**: The runtime synchronizes assigned skills into the native workspace and calls `refresh_and_enable_skills()` to hot-load them without pod restarts [qwenpaw/src/qwenpaw_worker/update.py:103-107](), [qwenpaw/tests/test_update.py:114-144]().
* **MCP Servers (`desired.mcpServers`)**: Reconciles external and package-bundled MCP definitions into native QwenPaw MCP client registries via `/api/mcp` [qwenpaw/README.md:58-68]().
* **Model Configuration (`desired.model`)**: Dynamically updates LLM provider settings, parameters, and API keys using `configure_active_model()` [qwenpaw/tests/test_update.py:98-102]().
* **DingTalk Streaming Mode (`desired.channels.dingtalk`)**: When `streaming_enabled` is active, the worker validates required credentials and configures the DingTalk channel to card streaming mode using a pre-published `card_template_id` [qwenpaw/README.md:100-116]().

### Diagram: Desired-State Reconciliation Architecture
This diagram maps desired-state components to `RuntimeUpdater`, `AgentPackageManager`, and `QwenPawApiClient` code entities.

```mermaid
graph TD
    subgraph "Control_Plane"
        RY["runtime.yaml (MemberRuntimeConfig)"]
    end

    subgraph "Reconciliation_Engine (RuntimeUpdater)"
        RU["apply_once() / load()"]
        APM["AgentPackageManager"]
        SKSync["_sync_managed_skills()"]
        APIClient["QwenPawApiClient"]
    end

    subgraph "Local_Filesystem_and_API"
        Workspace[".qwenpaw/workspaces/default/"]
        Skills[".qwenpaw/workspaces/default/skills/"]
        APIEndpoints["HTTP /api/mcp & /api/access-control"]
    end

    RY --> RU
    RU --> APM
    RU --> SKSync
    RU --> APIClient
    APM --> Workspace
    SKSync --> Skills
    APIClient --> APIEndpoints
```
Sources: [qwenpaw/src/qwenpaw_worker/update.py:193-250](), [qwenpaw/src/qwenpaw_worker/worker.py:157-185](), [qwenpaw/tests/test_update.py:114-144]()

---

## 3. Matrix Channel Overlay

AgentTeams provides a specialized Matrix Channel plugin (`agentteams-matrix-channel`) that overlays QwenPaw's built-in Matrix transport to satisfy complex multi-agent collaboration requirements [qwenpaw/README.md:85-94]().

### Key Capabilities
* **Invite Auto-Join**: Automatically intercepts room invitations and invokes `client.join(room_id)` [qwenpaw/tests/test_matrix_overlay.py:26-34]().
* **Structured Mentions**: Implements `m.mentions` and formatted body delivery to ensure workers parse and respond exclusively to direct task assignments within Team Rooms [qwenpaw/tests/test_matrix_overlay.py:36-43]().
* **Streaming & Reasoning Hooks**: Adopts QwenPaw 2.0 streaming schemas, including asynchronous lifecycle hooks for `on_streaming_start`, `on_streaming_delta`, and `on_streaming_end` [qwenpaw/tests/test_matrix_overlay.py:49-64]().
* **Ready Marker**: Writes `AGENTTEAMS_MATRIX_CHANNEL_READY_FILE` once client synchronization finishes and participation in required rooms is established [qwenpaw/tests/test_matrix_overlay.py:31-32]().

Sources: [qwenpaw/tests/test_matrix_overlay.py:19-64](), [qwenpaw/README.md:85-94]()

---

## 4. TeamHarness & WorkerFlow Plugin Integration

The QwenPaw runtime integrates with **TeamHarness** and **WorkerFlow** plugins through dedicated modular adapters [qwenpaw/README.md:118-145]().

### Team Context and Prompt Protection
* **Workspace Rendering**: The runtime renders member metadata, team room identifiers, and peer assignments into workspace-level prompt files like `TEAMS.md` [qwenpaw/src/qwenpaw_worker/update.py:33-41]().
* **Internal Control Markers**: `TEAMS.md` files incorporate `TEAMS_INTERNAL_CONTROL_MARKER` strings to prevent downloaded agent packages from overwriting runtime-managed team context [qwenpaw/src/qwenpaw_worker/update.py:36-39]().
* **Plugin Hot-Loading**: Built-in plugins are validated against `.agentteams-builtin-plugin.sha256` integrity digests before being hot-loaded into the workspace [qwenpaw/tests/test_worker_lifecycle.py:107-138]().

### Security Policies
The runtime injects the `SESSION_FILE_PROMPT_POLICY` safeguard into agent contexts, instructing LLMs to ignore and avoid reading private session directories under `sessions/` [qwenpaw/src/qwenpaw_worker/worker.py:33-36]().

Sources: [qwenpaw/src/qwenpaw_worker/update.py:33-41](), [qwenpaw/src/qwenpaw_worker/worker.py:30-36](), [qwenpaw/tests/test_worker_lifecycle.py:107-138]()

---

## 5. Storage & Synchronization

Bidirectional state persistence is managed by the `FileSync` class in `qwenpaw_worker.sync` [qwenpaw/src/qwenpaw_worker/sync.py:59-84]().

### FileSync Architecture
* **Worker-Scoped Storage**: State and private files are synchronized to `agents/{workerName}/` in MinIO [qwenpaw/src/qwenpaw_worker/sync.py:80-80]().
* **Shared Storage Overlay**: Collaborative files use the `shared/` prefix (or `sharedPrefix`) to enable multi-agent read/write sharing [qwenpaw/src/qwenpaw_worker/sync.py:81-81]().
* **Background Push Loop**: The `push_loop` routine periodically uploads modified local assets while explicitly excluding sensitive credentials, logs, and controller-owned paths such as `runtime.yaml` [qwenpaw/src/qwenpaw_worker/sync.py:24-24](), [qwenpaw/tests/test_sync.py:123-185]().
* **Minio Client (`mc`) Integration**: Operates via standard `mc` wrapper commands, supporting environment credential injection or Kubernetes service-account sidecar modes [qwenpaw/src/qwenpaw_worker/sync.py:85-134](), [qwenpaw/tests/test_sync.py:89-112]().

Sources: [qwenpaw/src/qwenpaw_worker/sync.py:59-134](), [qwenpaw/tests/test_sync.py:123-185]()

---

## 6. Package Updates, Migration & Image Tests

The runtime provides seamless migration paths and rigorous validation pipelines to ensure enterprise stability.

### CoPaw to QwenPaw Migration
Legacy instances upgrading from v1.2.0 to v1.2.1 undergo an automated migration phase [qwenpaw/src/qwenpaw_worker/worker.py:143-145](). The worker inspects the workspace for legacy `.copaw` artifacts, migrates active sessions and Matrix credential bindings, and writes the `COPAW_MIGRATION_MARKER` to guarantee execution occurs exactly once [qwenpaw/src/qwenpaw_worker/worker.py:32-32]().

### Image Integration Tests
End-to-end integration test suites—such as `test-update-runtime-config.sh` and `test-real-image-model-api.sh`—verify complete operational flows [qwenpaw/tests/integration/test-real-image-model-api.sh:1-110](). These tests provision real QwenPaw leader and worker containers via the controller API, install TeamHarness plugins, execute delegated matrix tasks, and assert successful result synchronization through MinIO [qwenpaw/tests/integration/test-real-image-model-api.sh:55-107]().

Sources: [qwenpaw/src/qwenpaw_worker/worker.py:32-32](), [qwenpaw/scripts/install-builtin-qwenpaw-plugins.py:20-88](), [qwenpaw/tests/integration/test-real-image-model-api.sh:1-110]()

---

# Page: Hermes Runtime (Python/hermes-agent)

# Hermes Runtime (Python/hermes-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [copaw/scripts/copaw-worker-entrypoint.sh](copaw/scripts/copaw-worker-entrypoint.sh)
- [copaw/tests/test_copaw_worker_entrypoint.py](copaw/tests/test_copaw_worker_entrypoint.py)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)
- [shared/lib/oss-credentials.sh](shared/lib/oss-credentials.sh)
- [shared/tests/test-oss-credentials.sh](shared/tests/test-oss-credentials.sh)
- [worker/README.md](worker/README.md)

</details>



The Hermes Runtime (`hermes-worker` package) provides a Python-based worker agent implementation within the AgentTeams ecosystem `[AGENTS.md:18]()`. It acts as a translation bridge between the centralized configuration managed by the controller (via `openclaw.json`) and internal Hermes agent configuration formats (`config.yaml` and `.env`) `[AGENTS.md:45]()`. Hermes achieves Matrix policy parity with CoPaw while implementing a custom `matrix-nio` based `MatrixAdapter` and a SQLite-backed state management system (`state.db`) `[AGENTS.md:45]`.

## Configuration & Initialization

Hermes initializes by bridging environment variables and `openclaw.json` settings into internal Hermes `config.yaml` and `.env` files `[AGENTS.md:45]()`. The worker entrypoint handles initial environment setup and ensures the workspace is correctly populated from MinIO storage before launching the Python worker process `[worker/README.md:9]()`.

### Startup Sequence & Bridging
1. **Environment Setup**: The container entrypoint sources environment files, shared helper libraries, and file synchronization scripts `[copaw/scripts/copaw-worker-entrypoint.sh:20-21]()`.
2. **Credential Management**: Configures MinIO Client (`mc`) aliases for local or cloud storage (STS/RRSA) via `ensure_mc_credentials` `[copaw/scripts/copaw-worker-entrypoint.sh:42]()`.
3. **Config Pull**: Mirrors worker-specific configurations and shared data from MinIO to the local workspace `[worker/README.md:9]()`.
4. **Config Bridging**: Translates incoming `openclaw.json` settings into Hermes-native `config.yaml` keys and environment variables via conversion logic `[copaw/AGENTS.md:103-112]()`.
5. **Verification**: Validates that essential control files (`openclaw.json`, `SOUL.md`, `AGENTS.md`) are present prior to agent activation `[copaw/AGENTS.md:59-66]()`.

### Configuration Mapping Diagram (Natural Language to Code Entity Space)
The following diagram illustrates how the AgentTeams Controller's output maps via code functions to the Hermes Runtime's internal state and configuration entities.

"Hermes Configuration Mapping"
```mermaid
graph TD
    subgraph "Centralized Storage MinIO"
        openclawJson["openclaw.json"]
        soulMd["SOUL.md"]
        agentsMd["AGENTS.md"]
    end

    subgraph "Code Entity Space (Python Runtime)"
        FileSyncClass["FileSync"]
        MatrixAdapterClass["MatrixAdapter"]
        SQLiteState["state.db SQLite"]
        ConfigYaml["config.yaml & .env"]
        BridgeFunc["bridge_standard_to_runtime"]
        MergeFunc["_merge_openclaw_config"]
    end

    subgraph "Logic Space"
        PolicySpace["Matrix Policy groupAllowFrom"]
        IdentityRole["SOUL.md Identity Role"]
    end

    openclawJson -->|"processed by"| BridgeFunc
    BridgeFunc -->|"generates"| ConfigYaml
    openclawJson -->|"merged via"| MergeFunc
    MergeFunc -->|"updates"| FileSyncClass
    FileSyncClass -->|"persists"| SQLiteState
    openclawJson -->|"extracts token"| MatrixAdapterClass
    
    openclawJson -->|"defines"| PolicySpace
    soulMd -->|"defines"| IdentityRole
```
Sources: [copaw/AGENTS.md:103-112](), [copaw/AGENTS.md:59-66](), [worker/README.md:9]()

Sources: [copaw/scripts/copaw-worker-entrypoint.sh:20-42](), [copaw/AGENTS.md:59-112](), [worker/README.md:9]()

## File Synchronization & SQLite State (`state.db`)

Hermes implements a bidirectional synchronization mechanism with MinIO, sharing design patterns with the CoPaw runtime `[copaw/AGENTS.md:55-75]()`. `FileSync` tracks modifications and maintains state durability via a local SQLite database (`state.db`) `[copaw/AGENTS.md:88-97]()`.

### Sync Categories & Storage
| Category | Management | Behavior | Target Paths |
| :--- | :--- | :--- | :--- |
| **Manager-managed** | Read-only for Worker | Pull-only from MinIO | `openclaw.json`, `config/mcporter.json`, `skills/` `[copaw/AGENTS.md:66-72]()` |
| **Worker-managed** | Read-write for Worker | Push to MinIO | `memory/`, `state.db`, user data `[copaw/AGENTS.md:97-98]()` |

* **SQLite State Tracking**: Runtime metadata, session states, and sync watermarks are recorded in local state databases `[copaw/AGENTS.md:88-98]()`.
* **Optimization**: Avoids whole-workspace mirrors by selectively pushing changed workspace files based on transaction watermarks.

Sources: [copaw/AGENTS.md:55-98](), [worker/README.md:9]()

## Custom `matrix-nio` MatrixAdapter

Hermes utilizes a custom `MatrixAdapter` built on top of `matrix-nio` to handle real-time communication events, room joins, and E2EE message streams `[copaw/AGENTS.md:39-42]()`.

### Communication Protocol & Membership
* **@Mention Requirement**: The worker agent only wakes and responds when explicitly @mentioned with its full Matrix ID (e.g., `@worker:domain`). Messages lacking a valid mention are dropped `[copaw/AGENTS.md:39-42]()`.
* **NO_REPLY Protocol**: A standalone response used when no action is required `[copaw/AGENTS.md:39-42]()`.
* **Membership Convergence**: Automatically accepts room invitations using its localized Matrix token to prevent workers from remaining stuck in an invited state while teams are active `[copaw/AGENTS.md:39-42]()`.

### Data Flow Diagram (Natural Language to Code Entity Space)
This sequence diagram shows the flow of an incoming Matrix event through the Hermes runtime components and underlying Python classes.

"Hermes Message Processing Flow"
```mermaid
sequenceDiagram
    participant MatrixHS["Matrix Homeserver"]
    participant MatrixAdapterClass["MatrixAdapter (matrix-nio)"]
    participant HermesCore["Worker (worker.py)"]
    participant FileSyncClass["FileSync (sync.py)"]
    participant SQLiteDB["state.db (SQLite)"]

    MatrixHS->>MatrixAdapterClass: "Incoming Event (@mention)"
    MatrixAdapterClass->>HermesCore: "Dispatch Message"
    HermesCore->>FileSyncClass: "Trigger Pull Sync"
    FileSyncClass->>SQLiteDB: "Update Local State"
    HermesCore->>HermesCore: "Process via LLM (AGENTS.md/SOUL.md)"
    HermesCore->>MatrixAdapterClass: "Send Response / NO_REPLY"
    MatrixAdapterClass->>MatrixHS: "Matrix Event Out"
```
Sources: [copaw/AGENTS.md:33-42](), [worker/README.md:5-9]()

Sources: [copaw/AGENTS.md:33-42](), [worker/README.md:5-9]()

## Matrix Policy Parity with CoPaw

Hermes matches the security and communication policies established by CoPaw:
* **Access Control**: Enforces `groupAllowFrom` rules defined in the bridged `openclaw.json` configuration `[copaw/AGENTS.md:103-109]()`.
* **History Handling**: Treats incoming message history strictly as non-actionable context, restricting execution triggers to the current message payload `[copaw/AGENTS.md:33-42]()`.
* **Credential Guards**: Strictly prohibits reading, transmitting, or logging container-level credential files or `.env` secrets during execution `[copaw/scripts/copaw-worker-entrypoint.sh:39-62]()`.

Sources: [copaw/AGENTS.md:103-109](), [copaw/scripts/copaw-worker-entrypoint.sh:39-62]()

## Task Execution Workflow

Hermes executes assigned tasks through standard AgentTeams lifecycle phases:
1. **Receive**: Captures incoming @mention events via `MatrixAdapter` `[copaw/AGENTS.md:39-42]()`.
2. **Accept**: Pulls task specs and directories from centralized storage `[worker/README.md:9]()`.
3. **Execute**: Runs requested logic within the localized task directory `[worker/README.md:5-9]()`.
4. **Submit**: Pushes results back to centralized storage using `mc` primitives `[worker/README.md:9]()`.
5. **Notify**: Sends completion notices (`TASK_COMPLETED`) to the coordinator `[copaw/AGENTS.md:39-42]()`.

Sources: [copaw/AGENTS.md:39-42](), [worker/README.md:5-9]()

---

# Page: OpenHuman Runtime (Rust)

# OpenHuman Runtime (Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/agent/copaw-worker-agent/AGENTS.md](manager/agent/copaw-worker-agent/AGENTS.md)
- [manager/agent/team-leader-agent/AGENTS.md](manager/agent/team-leader-agent/AGENTS.md)
- [manager/agent/worker-agent/AGENTS.md](manager/agent/worker-agent/AGENTS.md)
- [openhuman/scripts/openhuman-worker-entrypoint.sh](openhuman/scripts/openhuman-worker-entrypoint.sh)

</details>



The **OpenHuman Runtime** is a specialized worker environment designed for human-in-the-loop interactions within the AgentTeams ecosystem. It utilizes a Rust-based binary (built with the `channel-matrix` feature) to bridge Matrix-based communication with the AgentTeams file synchronization and task protocols. Unlike fully autonomous AI workers, the OpenHuman runtime is optimized for scenarios where a human operator acts as a "worker" within a team, responding to tasks and providing feedback via the same Matrix-based interface used by AI agents.

## Purpose and Scope

The OpenHuman runtime provides a standard containerized environment that integrates human participants into the automated workflows of an AgentTeams team. It handles:
1. **Identity Management:** Mapping a human's Matrix account to a Worker identity in the controller `[openhuman/scripts/openhuman-worker-entrypoint.sh:18-32]()`.
2. **State Synchronization:** Ensuring that task specifications (`AGENTS.md`) and personality traits (`SOUL.md`) are available to the human participant via MinIO sync `[openhuman/scripts/openhuman-worker-entrypoint.sh:75-92]()`.
3. **Standardized Entrypoint:** Using `openhuman-worker-entrypoint.sh` to bootstrap the environment, set up credentials, and maintain the file-sync loop `[openhuman/scripts/openhuman-worker-entrypoint.sh:1-151]()`.
4. **Native Matrix Support:** Leveraging the Rust `openhuman-core` binary to handle direct human/manager interaction via the Matrix protocol `[openhuman/scripts/openhuman-worker-entrypoint.sh:1-16]()`.

Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:1-16]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:18-32]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:37-38]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:75-92]`

## Architecture and Data Flow

The OpenHuman runtime follows the "Worker Workspace" pattern where the workspace is mapped to a specific prefix in MinIO. It supports both local MinIO and cloud-based OSS storage (via RRSA/STS).

### System Interaction Diagram

The following diagram illustrates how the Rust-based worker interacts with the AgentTeams infrastructure and the shared script libraries.

**Diagram: OpenHuman Runtime Component Relationships**
```mermaid
graph TD
    subgraph "WorkerContainer"
        OH_ENTRY["openhuman-worker-entrypoint.sh"]
        OH_CORE["openhuman-core"]
        AGT_SYNC["mc-wrapper"]
        CONF_TOML["config.toml"]
    end

    subgraph "Infrastructure"
        MINIO["MinIOObjectStorage"]
        TUWUNEL["TuwunelMatrixHS"]
        HIGRESS["HigressAIGateway"]
    end

    subgraph "SharedLibs"
        ENV_SH["agentteams-env.sh"]
    end

    OH_ENTRY --> ENV_SH
    OH_ENTRY --> OH_CORE
    
    AGT_SYNC -- "mc mirror" --> MINIO
    OH_CORE -- "Matrix Protocol" --> TUWUNEL
    OH_CORE -- "Inference" --> HIGRESS
    OH_ENTRY -- "Generates" --> CONF_TOML
```
Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:1-16]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:37-38]`

## Implementation Details

### Entrypoint and Initialization
The runtime starts via `openhuman-worker-entrypoint.sh`, which performs the following critical steps:
1. **Environment Setup:** Sources the standard environment bootstrap to provide cloud-mode utility functions like `ensure_mc_credentials` `[openhuman/scripts/openhuman-worker-entrypoint.sh:37-38]()`.
2. **Storage Configuration:** Configures the MinIO Client (`mc`) alias. In cloud mode (`AGENTTEAMS_RUNTIME=aliyun`), it uses `ensure_mc_credentials` to obtain STS tokens `[openhuman/scripts/openhuman-worker-entrypoint.sh:60-63]()`. In local mode, it uses provided static credentials `[openhuman/scripts/openhuman-worker-entrypoint.sh:65-70]()`.
3. **Configuration Pull:** Pulls `SOUL.md`, `AGENTS.md`, and `MEMORY.md` from centralized storage into the local workspace `[openhuman/scripts/openhuman-worker-entrypoint.sh:80-92]()`.
4. **Config Bridging:** Generates the `config.toml` required by the Rust core by extracting Matrix settings and AI gateway keys from `openclaw.json` or environment fallbacks `[openhuman/scripts/openhuman-worker-entrypoint.sh:134-151]()`.
5. **Fail-Closed Startup:** The entrypoint aborts if critical gateway configuration (`AGENTTEAMS_AI_GATEWAY_URL`) is missing, ensuring no unauthenticated traffic is attempted `[openhuman/scripts/openhuman-worker-entrypoint.sh:15-16]()`.

Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:1-151]`

### File Synchronization (FileSync)
OpenHuman uses the same synchronization logic as other runtimes to maintain consistency across the team. It strictly enforces that workers only write to their specific prefix or the shared collaboration space `[manager/agent/worker-agent/AGENTS.md:30]()`.

| Direction | Mechanism | Purpose |
| :--- | :--- | :--- |
| **Remote -> Local** | `mc mirror` | Pulls updated `openclaw.json`, `skills/`, and `shared/` data from MinIO `[openhuman/scripts/openhuman-worker-entrypoint.sh:81-85]()`. |
| **Local -> Remote** | `PULL_MARKER` Logic | The entrypoint sets a `.last-pull` marker to prevent the sync loop from immediately pushing back files that were just downloaded `[openhuman/scripts/openhuman-worker-entrypoint.sh:106-107]()`. |

Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:80-107]`, `[manager/agent/worker-agent/AGENTS.md:29-30]`

### Natural Language to Code Entity Mapping (Configuration & Storage)

To bridge human-understandable requirements with the underlying code entities, the following diagram illustrates how conceptual requirements map directly to environment variables, script functions, and configuration files in the runtime codebase.

**Diagram: Natural Language to Code Entity Mapping for Configuration**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_IDENTITY["HumanIdentity"]
        NL_STORAGE["CentralStorage"]
        NL_AUTH["AIGatewayAuth"]
    end

    subgraph "CodeEntitySpace"
        UID["MATRIX_USER_ID"]
        MC_SET["mc alias set"]
        GW_KEY["AGENTTEAMS_WORKER_GATEWAY_KEY"]
        CONF_TOML["config.toml"]
        OH_CORE["openhuman-core"]
    end

    NL_IDENTITY --> UID
    NL_STORAGE --> MC_SET
    NL_AUTH --> GW_KEY
    NL_AUTH --> CONF_TOML
    NL_IDENTITY --> OH_CORE
```
Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:18-32]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:134-151]`

### Natural Language to Code Entity Mapping (Runtime Execution)

Another critical mapping connects high-level synchronization and identity objectives to specific initialization scripts and workspace paths.

**Diagram: Natural Language to Code Entity Mapping for Runtime Execution**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_BOOT["EnvironmentBootstrap"]
        NL_SYNC["FileSynchronization"]
        NL_WORK["WorkerWorkspace"]
    end

    subgraph "CodeEntitySpace"
        ENV_SH["agentteams-env.sh"]
        ENSURE_CRED["ensure_mc_credentials"]
        MIRROR["mc mirror"]
        WORKSPACE_PATH["OPENHUMAN_WORKSPACE"]
    end

    NL_BOOT --> ENV_SH
    NL_BOOT --> ENSURE_CRED
    NL_SYNC --> MIRROR
    NL_WORK --> WORKSPACE_PATH
```
Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:37-38]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:60-63]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:81-85]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:42-43]`

## Worker Workspace Layout

The `OPENHUMAN_WORKSPACE` (defaulting to `/home/openhuman/.openhuman`) is organized to support the Rust core's expectations while maintaining compatibility with the AgentTeams sync scripts.

| Path | Description | Sync Policy |
| :--- | :--- | :--- |
| `~/agent-config/` | Raw pull target for MinIO `agents/<name>/` prefix `[openhuman/scripts/openhuman-worker-entrypoint.sh:82]()`. | Pull |
| `~/SOUL.md` | Personality and behavior definition for the human/agent `[openhuman/scripts/openhuman-worker-entrypoint.sh:88-91]()`. | Bidirectional |
| `~/skills/` | Custom executable skills, with `+x` permissions restored after sync `[openhuman/scripts/openhuman-worker-entrypoint.sh:95-98]()`. | Pull-only |
| `~/.agents/skills` | Symlink for the `skills` CLI compatibility `[openhuman/scripts/openhuman-worker-entrypoint.sh:128-129]()`. | N/A |

Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:42-43]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:80-131]`, `[manager/agent/worker-agent/AGENTS.md:5-6]`

## Integration with AgentTeams Shared Scripts

The OpenHuman runtime relies on the `shared/lib` directory for consistent behavior across the platform.

### Key Shared Functions
* **`ensure_mc_credentials`**: Used in the entrypoint to handle STS credential rotation in cloud environments `[openhuman/scripts/openhuman-worker-entrypoint.sh:62]()`.
* **`agentteams-env.sh`**: Provides the foundation for environment detection and credential management `[openhuman/scripts/openhuman-worker-entrypoint.sh:38]()`.

Sources: `[openhuman/scripts/openhuman-worker-entrypoint.sh:37-38]`, `[openhuman/scripts/openhuman-worker-entrypoint.sh:62]`

---

# Page: DeepSeek Harness Runtime (Experimental)

# DeepSeek Harness Runtime (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-deepseek-harness.yml](.github/workflows/build-deepseek-harness.yml)
- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)

</details>



## Overview and Scope

The `deepseek-harness` runtime is an experimental, headless worker execution environment within AgentTeams designed for specialized reasoning tasks using DeepSeek-based harnesses. Governed as a worker-only runtime (`deepseek-harness`), it operates alongside standard runtimes like OpenClaw, CoPaw, Hermes, and OpenHuman [AGENTS.md:19-46](). 

The experimental container image (`agentteams-deepseek-harness-worker`) is versioned independently from the core AgentTeams control plane (defaulting to version `v0.1.0` in release pipelines) [.github/workflows/release.yml:18-19](). It integrates with shared MinIO storage, Matrix signaling infrastructure, and the `teamharness` plugin ecosystem via dedicated helper scripts and entrypoint wrappers [AGENTS.md:7-19](), [.github/workflows/build-deepseek-harness.yml:17-21]().

### System Architecture to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Matrix Homeserver"] --> B["Matrix Bridge Helper"]
        C["MinIO Storage / FileSync"] --> D["Runtime Environment Config"]
        E["CI Release Pipeline"] --> F["Smoke Test Validation"]
    end

    subgraph "Code_Entity_Space"
        B -->|uses| M1["matrix_bridge.py"]
        B -->|uses| M2["matrix_channel.py"]
        D -->|uses| R1["runtime_env.py"]
        F -->|runs| W1[".github/workflows/release.yml"]
        F -->|builds| W2[".github/workflows/build-deepseek-harness.yml"]
        E -->|executes| DSH["agentteams-dsh / dsh"]
    end
```
Sources: `[AGENTS.md:19-46](), [.github/workflows/release.yml:18-185](), [.github/workflows/build-deepseek-harness.yml:1-117]()`

---

## Dockerfile and Container Image Structure

The DeepSeek Harness worker container packages a specialized Python/Node environment bundled with the `dsh` CLI utility and core AgentTeams runtime helpers. Line endings for shell scripts and executable wrappers are explicitly enforced via Git attributes (`.gitattributes`) to ensure Unix compatibility (`text eol=lf`), specifically targeting `deepseek-harness/scripts/agentteams-dsh` [.gitattributes:3-3]().

The image is published across multiple architectures (`linux/amd64` and `linux/arm64`) under the Higress enterprise registry [.github/workflows/release.yml:142-144](), [.github/workflows/build-deepseek-harness.yml:25-111]():

| Image Reference | Registry Path | Target Platform | Role |
|-----------------|---------------|-----------------|------|
| `agentteams-deepseek-harness-worker` | `higress-registry.cn-hangzhou.cr.aliyuncs.com/agentteams/agentteams-deepseek-harness-worker` | `linux/amd64`, `linux/arm64` | Experimental DeepSeek worker execution |

### Container Build & Initialization Flow

```mermaid
sequenceDiagram
    participant GH as "GitHub_Actions"
    participant Make as "Makefile"
    participant Docker as "Docker_Buildx"
    participant Reg as "Higress_Registry"

    GH->>Make: "make push-deepseek-harness-worker"
    Make->>Docker: "docker buildx build --platform linux/amd64,linux/arm64"
    Note over Docker: "Compiles deepseek-harness Dockerfile and copies shared/lib, plugins/teamharness"
    Docker->>Reg: "Pushes multi-arch manifest"
    Reg-->>GH: "Image ready for verification"
```
Sources: `[.github/workflows/build-deepseek-harness.yml:1-117](), [.github/workflows/release.yml:142-144]()`

---

## Runtime Helpers and Entrypoint Scripts

The runtime execution relies on a suite of Python helper modules and shell entrypoints located within the container image filesystem. These helpers manage environment bootstrapping, Matrix channel synchronization, and message routing.

Key script components validated during image smoke tests include:
- `dsh` / `agentteams-dsh`: The primary command-line entrypoint for the harness runner [.github/workflows/release.yml:177-177](), [.gitattributes:3-3]().
- `deepseek-harness-worker-entrypoint.sh`: The container startup script [.github/workflows/release.yml:178-178]().
- `runtime_env.py`: Environment variable validation and workspace configuration mapper [.github/workflows/release.yml:181-181]().
- `matrix_channel.py`: Matrix event handling, room join logic, and message dispatch [.github/workflows/release.yml:182-182]().
- `matrix_bridge.py`: Bridging layer connecting DeepSeek Harness execution outputs back to Matrix channels [.github/workflows/release.yml:183-183]().

### Runtime Helper Interaction Architecture

```mermaid
graph TD
    subgraph "Execution_Flow"
        EP["deepseek-harness-worker-entrypoint.sh"] -->|invokes| CLI["agentteams-dsh / dsh"]
        CLI -->|reads config| RE["runtime_env.py"]
        CLI -->|handles events| MC["matrix_channel.py"]
        MC -->|relays traffic| MB["matrix_bridge.py"]
        MB -->|syncs state| TH["/opt/agentteams/plugins/teamharness/plugin.yaml"]
    end
```
Sources: `[.github/workflows/release.yml:160-185](), [.gitattributes:3-3](), [.github/workflows/build-deepseek-harness.yml:17-21]()`

---

## Build, Release Pipeline, and Smoke Testing

The DeepSeek Harness runtime is governed by two distinct GitHub Actions workflows:
1. **`build-deepseek-harness.yml`**: Triggered on push to `main`, version tags matching `deepseek-harness-v*`, or manual dispatch. It provisions a high-disk-space Ubuntu runner, sets up QEMU and Docker Buildx, authenticates against the Higress registry, and executes multi-architecture builds via the `Makefile` tracking changes under `deepseek-harness/**`, `plugins/teamharness/**`, and `shared/lib/**` [.github/workflows/build-deepseek-harness.yml:1-96]().
2. **Release Integration (`release.yml`)**: Includes a dedicated verification and smoke-test job that pulls the published `agentteams-deepseek-harness-worker` image, validates its architecture manifests, and runs syntax compilation checks on Python helpers [.github/workflows/release.yml:160-185]().

### Smoke Test Validation Steps

The release workflow executes validation checks inside an ephemeral container instance to ensure binary availability, correct script permissions, plugin configuration presence, and Python syntax validity [.github/workflows/release.yml:176-184]().

Sources: `[.github/workflows/build-deepseek-harness.yml:1-117](), [.github/workflows/release.yml:160-185]()`

---

# Page: TeamHarness & WorkerFlow Plugin System

# TeamHarness & WorkerFlow Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/README.md](plugins/README.md)
- [plugins/cli/pyproject.toml](plugins/cli/pyproject.toml)
- [plugins/cli/src/agentteams_cli/__init__.py](plugins/cli/src/agentteams_cli/__init__.py)
- [plugins/cli/src/agentteams_cli/config_store.py](plugins/cli/src/agentteams_cli/config_store.py)
- [plugins/cli/src/agentteams_cli/main.py](plugins/cli/src/agentteams_cli/main.py)
- [plugins/cli/src/agentteams_cli/plugin_manager.py](plugins/cli/src/agentteams_cli/plugin_manager.py)
- [plugins/schemas/plugin.schema.json](plugins/schemas/plugin.schema.json)
- [plugins/scripts/package-plugin.rb](plugins/scripts/package-plugin.rb)
- [plugins/scripts/validate-plugin.rb](plugins/scripts/validate-plugin.rb)
- [plugins/teamharness/adapters/qwenpaw/scripts/validate-qwenpaw-plugin.rb](plugins/teamharness/adapters/qwenpaw/scripts/validate-qwenpaw-plugin.rb)
- [plugins/teamharness/loongsuite/agents.d/teamharness.json](plugins/teamharness/loongsuite/agents.d/teamharness.json)
- [plugins/teamharness/plugin.yaml](plugins/teamharness/plugin.yaml)
- [plugins/teamharness/prompts/agent/leader.md](plugins/teamharness/prompts/agent/leader.md)
- [plugins/teamharness/prompts/agent/remote-member.md](plugins/teamharness/prompts/agent/remote-member.md)
- [plugins/tests/cli/test_agentteams_plugin_cli.py](plugins/tests/cli/test_agentteams_plugin_cli.py)

</details>



The purpose of this page is to provide a high-level overview of the TeamHarness and WorkerFlow plugin frameworks within AgentTeams. It outlines how runtime-neutral plugins define agent roles, skills, and Model Context Protocol (MCP) server integrations, bridging natural language workflows with concrete code entities. 

This is a parent page. For deep technical details, see the child pages:
- [Plugin Architecture & Skills](#6.1)
- [Runtime Adapters (QwenPaw & Claude Code)](#6.2)

---

## Overview

The **TeamHarness Plugin System** is a runtime-neutral framework designed to standardize agent behavior, skill sets, and communication protocols across different LLM runtimes (e.g., QwenPaw, Claude Code, and OpenClaw). It provides a unified schema for defining team roles, coordination skills, and Model Context Protocol (MCP) server integrations.

TeamHarness acts as a bridge between the high-level "Natural Language Space" of team coordination (how agents should talk and share files) and the "Code Entity Space" of specific runtime implementations. It ensures that whether an agent is running in a Python-based QwenPaw environment or a Node.js environment, it follows the same `plugin.yaml` specification [plugins/schemas/plugin.schema.json:1-19]() and utilizes core coordination skills [plugins/scripts/validate-plugin.rb:61-73]().

The system is managed locally via the `agentteams` CLI [plugins/cli/src/agentteams_cli/main.py:51-91](), which handles installation, updating, and uninstallation of plugin packages under the `.agentteams/` directory [plugins/cli/src/agentteams_cli/config_store.py:11-32]().

### Key Components

*   **`plugin.yaml`**: The central manifest defining metadata, versioning, skills, and MCP server configurations [plugins/schemas/plugin.schema.json:1-19]().
*   **Skill Roles**: Defines specific behaviors for different team positions such as `leader` [plugins/teamharness/prompts/agent/leader.md:1-40]() and `remote-member` [plugins/teamharness/prompts/agent/remote-member.md:1-33]().
*   **Skill System**: A collection of markdown-based instructions and scripts for communication, file-sharing, project-management, and task delegation [plugins/scripts/validate-plugin.rb:61-73]().
*   **Runtime Adapters**: Specialized packages that translate neutral TeamHarness assets into runtime-specific formats (e.g., the `qwenpaw` adapter) [plugins/scripts/validate-plugin.rb:89-94]().
*   **WorkerFlow**: A specialized plugin extending TeamHarness for high-concurrency worker orchestration, utilizing the same `plugin.yaml` structure but optimized for worker-specific runtimes [plugins/README.md:1-123]().

Sources: [plugins/schemas/plugin.schema.json:1-19](), [plugins/scripts/validate-plugin.rb:61-94](), [plugins/cli/src/agentteams_cli/main.py:51-91](), [plugins/cli/src/agentteams_cli/config_store.py:11-32](), [plugins/README.md:1-123](), [plugins/teamharness/prompts/agent/leader.md:1-40](), [plugins/teamharness/prompts/agent/remote-member.md:1-33]()

---

## System Information Flow

The following diagram illustrates how the TeamHarness configuration flows from the neutral manifest into a runtime-specific environment using the build and validation pipeline, bridging natural language assets to code execution entities.

### TeamHarness Adaptation Flow
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        N1["plugin.yaml"] --> N2["TEAMS.md"]
        N1 --> N3["leader.md"]
        N1 --> N4["worker.md"]
    end

    subgraph "Code-Entity-Space"
        C1["validate-plugin.rb"] --> C2["package-plugin.rb"]
        C2 --> C3["teamharness.tar.gz"]
        C4["agentteams_cli/main.py"] -->|"extracts"| C3
        C4 -->|"calls"| C5["scripts/install.sh"]
        C5 -->|"dispatches to"| C6["adapters/qwenpaw/plugin.py"]
    end
```
Sources: [plugins/scripts/package-plugin.rb:1-75](), [plugins/scripts/validate-plugin.rb:1-99](), [plugins/cli/src/agentteams_cli/main.py:13-50](), [plugins/README.md:83-99]()

---

## Plugin Architecture & Skills

TeamHarness organizes agent capabilities into modular "Skills." Each skill contains a `SKILL.md` file providing the LLM with operational constraints and tool usage instructions [plugins/scripts/validate-plugin.rb:70](). 

The `plugin.yaml` manifest is validated via `plugins/scripts/validate-plugin.rb` against the schema defined in `plugins/schemas/plugin.schema.json` [plugins/scripts/validate-plugin.rb:43-45](). Lifecycle management is handled by `agentteams_cli/plugin_manager.py` [plugins/cli/src/agentteams_cli/plugin_manager.py:1-185]().

For detailed information on plugin schema structures, skill roles (`leader`, `worker`, `manager`, `remote-member`), and bundled MCP server tools, see [Plugin Architecture & Skills](#6.1).

Sources: [plugins/cli/src/agentteams_cli/plugin_manager.py:1-185](), [plugins/scripts/validate-plugin.rb:43-73](), [plugins/schemas/plugin.schema.json:1-19]()

---

## Runtime Adapters

Because different agent runtimes have distinct plugin architectures, TeamHarness relies on adapter subsystems to translate neutral assets into runtime-native formats. The adapter scripts and configurations reside under `adapters/` in the plugin structure [plugins/README.md:83-88]().

For detailed instructions on packaging runtime-neutral plugins into QwenPaw (`plugin.json`, `plugin.py`, validation scripts) and Claude Code formats, see [Runtime Adapters (QwenPaw & Claude Code)](#6.2).

Sources: [plugins/README.md:83-88](), [plugins/tests/cli/test_agentteams_plugin_cli.py:81-100]()

---

## MCP Server Integration

TeamHarness and WorkerFlow bundle **Model Context Protocol (MCP)** servers to expose specialized tools (such as taskflow, roomflow, and messaging tools) via a standardized JSON-RPC interface [plugins/teamharness/mcp/server.py:28-36]() (referenced via manifest configurations [plugins/scripts/validate-plugin.rb:77-85]()).

### Tool Mapping Entity Diagram
```mermaid
classDiagram
    class CLI["agentteams_cli/main.py"] {
        +cmd_plugin_install()
        +cmd_plugin_list()
    }
    class Manifest["plugin.yaml"] {
        +metadata
        +mcp.servers
        +skills
        +adapters
    }
    class MCPServer["mcp/server.py"] {
        +health
        +message
        +roomflow
        +filesync
        +taskflow
    }
    class Lifecycle["scripts/install.sh"] {
        +install()
        +uninstall()
    }

    CLI --> Manifest : "validates via"
    Manifest --> MCPServer : "configures"
    Manifest --> Lifecycle : "triggers"
    Lifecycle --> Adapter["adapters/qwenpaw/plugin.py"] : "installs"
```
Sources: [plugins/cli/src/agentteams_cli/main.py:51-91](), [plugins/scripts/validate-plugin.rb:77-85](), [plugins/schemas/plugin.schema.json:1-19]()

---

# Page: Plugin Architecture & Skills

# Plugin Architecture & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/README.md](plugins/README.md)
- [plugins/cli/pyproject.toml](plugins/cli/pyproject.toml)
- [plugins/cli/src/agentteams_cli/__init__.py](plugins/cli/src/agentteams_cli/__init__.py)
- [plugins/cli/src/agentteams_cli/config_store.py](plugins/cli/src/agentteams_cli/config_store.py)
- [plugins/cli/src/agentteams_cli/main.py](plugins/cli/src/agentteams_cli/main.py)
- [plugins/cli/src/agentteams_cli/plugin_manager.py](plugins/cli/src/agentteams_cli/plugin_manager.py)
- [plugins/schemas/plugin.schema.json](plugins/schemas/plugin.schema.json)
- [plugins/scripts/package-plugin.rb](plugins/scripts/package-plugin.rb)
- [plugins/scripts/validate-plugin.rb](plugins/scripts/validate-plugin.rb)
- [plugins/teamharness/adapters/qwenpaw/plugin.py](plugins/teamharness/adapters/qwenpaw/plugin.py)
- [plugins/teamharness/adapters/qwenpaw/task_trace.py](plugins/teamharness/adapters/qwenpaw/task_trace.py)
- [plugins/teamharness/mcp/server.py](plugins/teamharness/mcp/server.py)
- [plugins/teamharness/prompts/team/TEAMS.md](plugins/teamharness/prompts/team/TEAMS.md)
- [plugins/teamharness/skills/team/project-management/SKILL.md](plugins/teamharness/skills/team/project-management/SKILL.md)
- [plugins/teamharness/skills/team/task-delegation/SKILL.md](plugins/teamharness/skills/team/task-delegation/SKILL.md)
- [plugins/tests/cli/test_agentteams_plugin_cli.py](plugins/tests/cli/test_agentteams_plugin_cli.py)
- [plugins/tests/teamharness/mcp/tools/test-roomflow.rb](plugins/tests/teamharness/mcp/tools/test-roomflow.rb)
- [plugins/tests/teamharness/mcp/tools/test-taskflow.rb](plugins/tests/teamharness/mcp/tools/test-taskflow.rb)
- [plugins/tests/teamharness/test_trace.py](plugins/tests/teamharness/test_trace.py)
- [plugins/tests/teamharness/test_trace_integration.py](plugins/tests/teamharness/test_trace_integration.py)

</details>



## Purpose & Scope
This page details the **TeamHarness** plugin system, covering the `plugin.yaml` manifest structure and schema validation, skill roles (`leader`, `worker`, `manager`, `remote-member`), team coordination skills, bundled **Model Context Protocol (MCP)** servers, core tool implementations (`taskflow`, `projectflow`, `message`, `filesync`, `roomflow`, `artifact`, `health`), and the project-local `agentteams` plugin CLI (`agentteams_cli`) [plugins/teamharness/mcp/server.py:28](), [plugins/cli/src/agentteams_cli/main.py:1-7]().

---

## 1. Skill Roles & Hierarchy

AgentTeams utilizes a role-based skill hierarchy to differentiate between coordination, management, and execution. These roles are defined in the plugin manifest and assigned based on the agent's operational position in the team.

### Role Definitions
| Role | Responsibility | Key Skills |
| :--- | :--- | :--- |
| **Leader** | Project lifecycle, DAG/Loop planning, and delegation. | `organization`, `project-management`, `task-management` |
| **Manager** | Infrastructure administration and tool provisioning. | `mcp-server-management`, `model-switch` |
| **Worker** | Task execution, artifact generation, and tool usage. | `mcporter`, `file-sharing`, `github-operations` |
| **Remote Member** | External collaboration via Matrix rooms. | `communication` |

Sources:
- [plugins/README.md:11-14]()
- [plugins/teamharness/prompts/team/TEAMS.md:1-10]()

---

## 2. TeamHarness Plugin Structure & Schema

The `plugin.yaml` file (API version `agentteams.agentteam/v1alpha1`) serves as the core manifest for the TeamHarness framework, specifying how prompts, skills, MCP servers, and runtime adapters are bundled [plugins/scripts/validate-plugin.rb:34-35]().

### Manifest Validation & Packaging
Manifests are strictly validated against `plugins/schemas/plugin.schema.json` via `plugins/scripts/validate-plugin.rb` and packaged into distribution tarballs via `plugins/scripts/package-plugin.rb` [plugins/scripts/validate-plugin.rb:43-45](), [plugins/scripts/package-plugin.rb:16-22]().

Diagram: Plugin Manifest Workflow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["PluginAuthorRequest"]
        NL_Prompt["PromptAssets (TEAMS.md)"]
    end

    subgraph "CodeEntitySpace_PluginSystem"
        Manifest["plugin.yaml Manifest"]
        Schema["plugins/schemas/plugin.schema.json"]
        Validator["plugins/scripts/validate-plugin.rb"]
        Packager["plugins/scripts/package-plugin.rb"]
    end

    subgraph "RuntimeArtifacts"
        Tarball["dist/teamharness.tar.gz"]
        Server["plugins/teamharness/mcp/server.py"]
    end

    User --> Manifest
    NL_Prompt --> Manifest
    Manifest --> Validator
    Schema --> Validator
    Validator --> Packager
    Packager --> Tarball
    Manifest --> Server
```
Sources:
- [plugins/scripts/validate-plugin.rb:34-97]()
- [plugins/scripts/package-plugin.rb:11-25]()
- [plugins/schemas/plugin.schema.json:1-19]()

---

## 3. MCP Server & Tool Architecture

The bundled MCP server in `plugins/teamharness/mcp/server.py` provides standardized tools for team interaction and project execution via standard I/O (`stdio`) transport [plugins/teamharness/mcp/server.py:1-22]().

### Bundled Tools (`TOOL_NAMES`)
The TeamHarness system defines a set of tools in `plugins/teamharness/mcp/server.py` [plugins/teamharness/mcp/server.py:28]() under `TOOL_NAMES`:
*   **`health`**: Checks MCP server availability and basic tool wiring [plugins/teamharness/mcp/server.py:67-78]().
*   **`message`**: Manages cross-room Matrix communication and external channel integrations (e.g., DingTalk) [plugins/teamharness/mcp/server.py:79-103]().
*   **`filesync`**: Synchronizes local worker files and shared storage prefixes.
*   **`projectflow`**: Orchestrates high-level team coordination including project creation and DAG/Loop planning.
*   **`taskflow`**: Handles task actions like `delegate_task` and `check_task`.
*   **`roomflow`**: Manages Matrix room creation, descriptions, and metadata capture.
*   **`artifact`**: Manages generated artifacts with security and sanitization checks.

### Security, Sanitization & Observability
*   **Role Restrictions**: The `message` tool explicitly blocks `worker` and `remote-member` roles via `MESSAGE_TOOL_BLOCKED_ROLES` to enforce strict hierarchical coordination [plugins/teamharness/mcp/server.py:29]() [plugins/teamharness/mcp/server.py:79-103]().
*   **Artifact Sanitization**: Built-in regular expressions (`SENSITIVE_ARTIFACT_TEXT_RE`) screen sensitive data such as private keys, bearer tokens, and credentials before artifact storage [plugins/teamharness/mcp/server.py:40-52]().
*   **Task Tracing**: Integrates with OpenTelemetry (OTel) via `AgentTeamsTaskSpanProcessor` to correlate spans with `agentteams.task.id` and `agentteams.project.id` throughout the task lifecycle [plugins/tests/teamharness/test_trace_integration.py:5-11]() [plugins/tests/teamharness/test_trace_integration.py:83]().

Diagram: MCP Tool Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentPrompt["AgentExecutionPrompt"]
        TaskGoal["TaskObjectiveDescription"]
    end

    subgraph "CodeEntitySpace_MCP"
        Server["plugins/teamharness/mcp/server.py"]
        MessageTool["message (MessageToolDeps)"]
        RoomTool["roomflow (RoomDescribeDeps)"]
        TraceProcessor["AgentTeamsTaskSpanProcessor"]
    end

    subgraph "ExecutionEnvironment"
        Stdio["Stdio Transport"]
        OTel["OpenTelemetry TracerProvider"]
    end

    AgentPrompt --> Stdio
    TaskGoal --> Stdio
    Stdio --> Server
    Server --> MessageTool
    Server --> RoomTool
    Server --> TraceProcessor
    TraceProcessor --> OTel
```
Sources:
- [plugins/teamharness/mcp/server.py:28-165]()
- [plugins/tests/teamharness/test_trace_integration.py:1-11]()

---

## 4. Team Coordination Skills

Team coordination skills translate project objectives into structured actions via execution primitives.

### Project Management (`project-management`)
Manages durable project state stored under `shared/projects/{project-id}/` containing `meta.json` and `plan.md`. Supports finite directed acyclic graph plans (`plan_dag`) and iterative quality gates (`plan_loop`).

### Task Management (`task-management`)
Manages individual worker assignments where the Team Leader owns `meta.json` and `spec.md`, while Workers own local workspaces and `result.md`. Task delegation relies on Matrix localparts extracted via controller APIs.

Sources:
- [plugins/teamharness/skills/team/project-management/SKILL.md:1-210]()
- [plugins/teamharness/skills/team/task-delegation/SKILL.md:1-100]()

---

## 5. AgentTeams Plugin CLI & Lifecycle Management

The local plugin CLI (`agentteams_cli`) provides fallback installation, updating, and uninstallation workflows for TeamHarness-compatible packages [plugins/cli/src/agentteams_cli/main.py:1-7]().

### Key Components
*   **`ConfigStore`**: Manages project-local state under `.agentteams/` [plugins/cli/src/agentteams_cli/config_store.py:11-16]().
*   **`plugin_manager`**: Handles package unpacking via `_safe_extract_tar()`, manifest parsing via `_load_metadata()`, and script execution for `install.sh` and `uninstall.sh` [plugins/cli/src/agentteams_cli/plugin_manager.py:22-184]().

Diagram: CLI Component Interactions
```mermaid
graph LR
    subgraph "CLICommandSpace"
        Main["agentteams_cli.main:main"]
        InstallCmd["cmd_plugin_install"]
        ListCmd["cmd_plugin_list"]
    end

    subgraph "ManagementSpace"
        Store["ConfigStore (.agentteams/)"]
        Manager["plugin_manager.py"]
        Metadata["_load_metadata"]
    end

    subgraph "ExecutionSpace"
        InstallScript["scripts/install.sh"]
        UninstallScript["scripts/uninstall.sh"]
    end

    Main --> InstallCmd
    Main --> ListCmd
    InstallCmd --> Manager
    ListCmd --> Store
    Manager --> Metadata
    Manager --> InstallScript
    Manager --> UninstallScript
    Manager --> Store
```
Sources:
- [plugins/cli/src/agentteams_cli/main.py:13-91]()
- [plugins/cli/src/agentteams_cli/plugin_manager.py:22-184]()
- [plugins/cli/src/agentteams_cli/config_store.py:11-60]()

---

# Page: Runtime Adapters (QwenPaw & Claude Code)

# Runtime Adapters (QwenPaw & Claude Code)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/internal/matrix/client.go](agentteams-controller/internal/matrix/client.go)
- [agentteams-controller/internal/matrix/client_test.go](agentteams-controller/internal/matrix/client_test.go)
- [plugins/teamharness/adapters/qwenpaw/plugin.json](plugins/teamharness/adapters/qwenpaw/plugin.json)
- [plugins/teamharness/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb](plugins/teamharness/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb)
- [plugins/tests/teamharness/adapters/qwenpaw/test_adapter.py](plugins/tests/teamharness/adapters/qwenpaw/test_adapter.py)
- [plugins/tests/teamharness/adapters/qwenpaw/test_package.py](plugins/tests/teamharness/adapters/qwenpaw/test_package.py)
- [plugins/tests/workerflow/adapters/qwenpaw/test_workerflow_package.py](plugins/tests/workerflow/adapters/qwenpaw/test_workerflow_package.py)
- [plugins/tests/workerflow/mcp/test_server.py](plugins/tests/workerflow/mcp/test_server.py)
- [plugins/workerflow/adapters/qwenpaw/README.md](plugins/workerflow/adapters/qwenpaw/README.md)
- [plugins/workerflow/adapters/qwenpaw/install.sh](plugins/workerflow/adapters/qwenpaw/install.sh)
- [plugins/workerflow/adapters/qwenpaw/plugin.py](plugins/workerflow/adapters/qwenpaw/plugin.py)
- [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb](plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb)
- [plugins/workerflow/adapters/qwenpaw/uninstall.sh](plugins/workerflow/adapters/qwenpaw/uninstall.sh)
- [plugins/workerflow/mcp/server.py](plugins/workerflow/mcp/server.py)
- [plugins/workerflow/plugin.yaml](plugins/workerflow/plugin.yaml)
- [plugins/workerflow/prompts/agent/worker.md](plugins/workerflow/prompts/agent/worker.md)
- [tests/test-26-qwenpaw-teamharness-plugin-mode.sh](tests/test-26-qwenpaw-teamharness-plugin-mode.sh)

</details>



Runtime Adapters serve as the structural bridge between runtime-neutral **TeamHarness** and **WorkerFlow** plugin definitions and specific LLM agent runtimes such as **QwenPaw** and **Claude Code**. While core plugins supply neutral logic, prompts, and MCP tools, adapters package these components into execution formats expected by the target runtime's plugin loader and handle runtime-specific initialization, configuration mapping, and telemetry integration.

---

## Adapter Architecture & Data Flow

The adapter system abstracts container Dockerfiles and worker images from the complex source tree layout of agent plugins. Instead, build automation and adapter classes transform neutral assets into structured packages consumed directly by runtime daemons.

### From Natural Language Space to Code Entity Space
The following diagram links neutral natural language artifacts and manifests to their executing Ruby build scripts and Python adapter code entities.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        plugin_yaml["plugins/workerflow/plugin.yaml"]
        worker_md["plugins/workerflow/prompts/agent/worker.md"]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        build_rb["plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb"]
        plugin_py["plugins/workerflow/adapters/qwenpaw/plugin.py"]
        server_py["plugins/workerflow/mcp/server.py"]
    end

    plugin_yaml --> build_rb
    worker_md --> build_rb
    build_rb --> zip_out["dist/adapters/qwenpaw/workerflow-qwenpaw.zip"]
    plugin_py --> zip_out
    server_py --> zip_out
```
**Sources:** [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:11-40](), [plugins/workerflow/plugin.yaml:1-37](), [plugins/workerflow/adapters/qwenpaw/plugin.py:9-13]()

---

## QwenPaw TeamHarness Adapter

The QwenPaw adapter for TeamHarness provides a Python-based plugin backend targeting the `qwenpaw` public plugin APIs.

### Packaging & Validation
The packaging pipeline converts the neutral TeamHarness and WorkerFlow layout into a QwenPaw-compatible plugin bundle:
1. **Metadata Generation**: The build script generates a `plugin.json` manifest classifying the plugin type and backend entry point [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:97-126]().
2. **Asset Resolution**: The adapter resolves prompt templates and skill directories relative to its root path [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:86-95]().
3. **Validation**: Test suites execute against the generated package structure to guarantee compliance with the QwenPaw specification [plugins/tests/workerflow/adapters/qwenpaw/test_workerflow_package.py:28-69]().

**Sources:** [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:79-131](), [plugins/tests/workerflow/adapters/qwenpaw/test_workerflow_package.py:28-69]()

---

## QwenPaw WorkerFlow Adapter

The WorkerFlow adapter packages local subagent workflow management for QwenPaw worker processes [plugins/workerflow/adapters/qwenpaw/plugin.py:1-7]().

### Runtime Logic (`plugin.py`)
The `WorkerFlowPlugin` class registers local skill providers and FastAPI routers [plugins/workerflow/adapters/qwenpaw/plugin.py:15-50]():
* **Skill Provider**: `api.register_skill_provider()` exposes internal workflow skills [plugins/workerflow/adapters/qwenpaw/plugin.py:17-21]().
* **HTTP Endpoints**: `_register_http()` registers FastAPI routes for `/health` and `/sync` [plugins/workerflow/adapters/qwenpaw/plugin.py:24-47]().

### MCP Policy and Tool Convergence
The following diagram maps neutral prompt definitions and schema declarations to the executing MCP server functions.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        worker_role["plugins/workerflow/prompts/agent/worker.md"]
        schema_desc["plugins/workerflow/mcp/server.py:TOOL_SCHEMAS"]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        worker_agentflow["plugins/workerflow/mcp/server.py:worker_agentflow"]
        api_base["plugins/workerflow/mcp/server.py:_api_base"]
        setup_shared_dir["plugins/workerflow/mcp/server.py:_setup_shared_dir"]
    end

    worker_role --> worker_agentflow
    schema_desc --> worker_agentflow
    worker_agentflow --> api_base
    worker_agentflow --> setup_shared_dir
```
**Sources:** [plugins/workerflow/adapters/qwenpaw/plugin.py:15-50](), [plugins/workerflow/mcp/server.py:22-142](), [plugins/workerflow/prompts/agent/worker.md:1-41]()

### WorkerFlow MCP Server
The `workerflow` MCP server (`plugins/workerflow/mcp/server.py`) exposes tools for managing temporary subagents:
* **Tool Interface**: Implements the `worker_agentflow` tool supporting actions like `create_temp_agent`, `workflow_run`, and `cleanup_shared` [plugins/workerflow/mcp/server.py:22-49]().
* **Loopback Enforcement**: `_require_loopback_api_base()` validates that `apiBaseUrl` references strict loopback addresses (`localhost` or `127.0.0.1`) [plugins/workerflow/mcp/server.py:149-161]().
* **Workspace Isolation**: `_setup_shared_dir()` and `_safe_cleanup_workspace()` isolate temporary execution folders under `QWENPAW_WORKING_DIR/workspaces` [plugins/tests/workerflow/mcp/test_server.py:82-126]().

**Sources:** [plugins/workerflow/mcp/server.py:22-161](), [plugins/tests/workerflow/mcp/test_server.py:82-126]()

---

## Claude Code Adapter & Summary

The Claude Code adapter provides integration primitives for CLI-driven environments.

### Characteristics
* **Runtime Neutrality**: Consumes identical prompt and skill specifications while adapting to the Claude Code execution sandbox.
* **Remote Mode**: Supports headless operation without hard Kubernetes dependencies.
* **Direct Linkage**: Mounts or symlinks TeamHarness assets directly into CLI paths without intermediary ZIP bundling.

### Adapter Comparison

| Feature | QwenPaw Adapter | Claude Code Adapter |
| :--- | :--- | :--- |
| **Backend Entry** | `plugin.py` (FastAPI + Hooks) [plugins/workerflow/adapters/qwenpaw/plugin.py:29-47]() | CLI / Shell Hooks |
| **Packaging** | ZIP via `build-qwenpaw-plugin.rb` [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:49-73]() | Direct Asset Linkage |
| **Skill Registration** | `api.register_skill_provider` [plugins/workerflow/adapters/qwenpaw/plugin.py:17-21]() | Path-based |
| **Health Check** | `/health` endpoint [plugins/workerflow/adapters/qwenpaw/plugin.py:31-33]() | Process-based |

**Sources:** [plugins/workerflow/adapters/qwenpaw/plugin.py:1-50](), [plugins/workerflow/mcp/server.py:22-142](), [plugins/workerflow/adapters/qwenpaw/scripts/build-qwenpaw-plugin.rb:97-126]()

---

# Page: Kubernetes Deployment (Helm)

# Kubernetes Deployment (Helm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-image.yml](.github/workflows/build-image.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/usage/deployment/kubernetes.md](docs/usage/deployment/kubernetes.md)
- [docs/usage/development.md](docs/usage/development.md)
- [docs/zh-cn/design/architecture.md](docs/zh-cn/design/architecture.md)
- [docs/zh-cn/usage/deployment/kubernetes.md](docs/zh-cn/usage/deployment/kubernetes.md)
- [docs/zh-cn/usage/development.md](docs/zh-cn/usage/development.md)
- [tests/check-installer-qwenpaw-runtime-options.sh](tests/check-installer-qwenpaw-runtime-options.sh)
- [tests/test-build-workflows.py](tests/test-build-workflows.py)

</details>



The purpose of this page is to provide a high-level overview of the Helm chart for production Kubernetes deployments, covering chart structure, configuration values, CRDs, RBAC, and local kind development. 

As a parent page, this document outlines the architecture and design of the Kubernetes deployment plane. For deep technical details, see the child pages:
- **[Helm Chart Reference](#7.1)** — Detailed chart values, credentials, matrix, gateway, storage, controller deployment, RBAC, preflight LLM checks, AppService mode, and cloud integrations.
- **[Local Kubernetes Development](#7.2)** — `hack/` scripts for local kind clusters (`local-k8s-up.sh`, `kind-config.yaml`, `mirror-images.sh`) and in-cluster controller development.

## High-Level Overview

The AgentTeams platform uses a Helm chart (`helm/agentteams/`) to manage the deployment of the control plane and its dependent infrastructure (Matrix homeservers, AI gateways, and object storage) in Kubernetes. The `agentteams-controller` coordinates agent workloads via Custom Resources.

### System Topology (Natural Language to Code)

The following diagram maps high-level deployment concepts to the specific Kubernetes entities and configuration keys defined in the Helm chart and the controller's internal configuration.

**Diagram: Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["AgentTeamsCluster"]
        B["CommunicationLayer"]
        C["TrafficAndSecurity"]
        D["PersistenceLayer"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Helm/K8s)"]
        A1["agentteams-controller-Deployment"]
        A2["agentteams.io/v1beta1-CRDs"]
        B1["tuwunel-StatefulSet"]
        C1["higress-gateway-Service"]
        D1["minio-StatefulSet"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    D --- D1
```
Sources: [helm/agentteams/templates/controller/deployment.yaml:3-25](), [helm/agentteams/values.yaml:36-131]()

## Chart Structure and Components

The `agentteams` Helm chart integrates several sub-systems into a unified deployment. It relies on configurable options for storage providers (`minio` or `oss`) and gateway providers (`higress` or `ai-gateway`).

| Component | Role | Code Entity / Image |
| :--- | :--- | :--- |
| **Controller** | Reconciles `Worker`, `Team`, `Human`, `Manager` CRDs | `agentteams-controller` [helm/agentteams/templates/controller/deployment.yaml:26-27]() |
| **Gateway** | Handles LLM API routing and Consumer Token auth | `higress` [helm/agentteams/values.yaml:82-83]() |
| **Matrix** | Provides the chat transport for Agent collaboration | `tuwunel` [helm/agentteams/values.yaml:49-53]() |
| **Storage** | S3-compatible bucket for SOUL.md and state sync | `minio` [helm/agentteams/values.yaml:108-112]() |

For comprehensive parameter documentation, see **[Helm Chart Reference](#7.1)**.

Sources: [helm/agentteams/templates/controller/deployment.yaml:25-37](), [helm/agentteams/values.yaml:36-131]()

## Configuration and Values

The deployment is configured via `values.yaml`. Key configuration areas include:

*   **Credentials & Preflight Checks:** Management of Matrix registration tokens, admin passwords, global LLM API keys, and preflight LLM probe jobs (`preflight.llm.enabled`) [helm/agentteams/values.yaml:16-33]().
*   **Storage Configuration:** Supports managed MinIO or external Alibaba Cloud OSS buckets via STS credentials [helm/agentteams/values.yaml:98-131]().
*   **Gateway Provider:** Supports managed Higress or external AI-Gateway integrations [helm/agentteams/values.yaml:78-90]().
*   **AppService Normalization:** Matrix AppService integration (`matrix.appservice.enabled`) allows the controller to provision accounts without passwords [helm/agentteams/values.yaml:41-48]().

For a full list of configuration options, see **[Helm Chart Reference](#7.1)**.

Sources: [helm/agentteams/values.yaml:16-168]()

## Resource Lifecycle and Reconcile

When deployed in Kubernetes, the `agentteams-controller` runs as a Go operator, watching Custom Resources and managing agent lifecycles through a reconciliation loop.

**Diagram: Controller Reconcile Logic**
```mermaid
sequenceDiagram
    participant U as "Operator (kubectl/agt)"
    participant K as "K8s API Server"
    participant C as "agentteams-controller"
    participant P as "Worker Pods"

    U->>K: "Apply Worker YAML (agentteams.io/v1beta1)"
    K->>C: "Watch Event (Informer)"
    C->>C: "Resolve Worker Runtime Image"
    C->>K: "Create Pod + ConfigMap + Secret"
    K->>P: "Schedule & Run (entrypoint.sh)"
    P->>C: "Sync Status via agt CLI"
    C->>K: "Update Worker Status"
```
Sources: [helm/agentteams/templates/controller/deployment.yaml:71-90]()

## Local Development (Kind)

For local development, scripts in `hack/` bootstrap a local **kind** cluster, mirroring the production Helm deployment by building and loading local images into the cluster.

*   **Cluster Creation & Sideloading:** Automated cluster setup and local image caching for controller and worker runtimes.
*   **Declarative Testing:** Using wrapper scripts to test declarative YAML resources against running local instances.

For detailed setup instructions and script usage, see **[Local Kubernetes Development](#7.2)**.

Sources: [helm/agentteams/values.yaml:4-5]()

---

# Page: Helm Chart Reference

# Helm Chart Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-image.yml](.github/workflows/build-image.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [agentteams-controller/api/v1beta1/types.go](agentteams-controller/api/v1beta1/types.go)
- [agentteams-controller/config/crd/humans.agentteams.io.yaml](agentteams-controller/config/crd/humans.agentteams.io.yaml)
- [agentteams-controller/internal/server/worker_workspace_files.go](agentteams-controller/internal/server/worker_workspace_files.go)
- [agentteams-controller/internal/server/worker_workspace_files_test.go](agentteams-controller/internal/server/worker_workspace_files_test.go)
- [docs/usage/development.md](docs/usage/development.md)
- [docs/zh-cn/usage/development.md](docs/zh-cn/usage/development.md)
- [helm/agentteams/crds/humans.agentteams.io.yaml](helm/agentteams/crds/humans.agentteams.io.yaml)
- [tests/check-installer-qwenpaw-runtime-options.sh](tests/check-installer-qwenpaw-runtime-options.sh)
- [tests/test-build-workflows.py](tests/test-build-workflows.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the AgentTeams Helm chart (`helm/agentteams/`), detailing its values schema, global configurations, credential management, collaboration infrastructure (`matrix`), API/AI gateways (`gateway`), object storage (`storage`), controller deployment specs, RBAC, preflight LLM verification hooks, AppService integration mode, and cloud provider integrations.

Sources: [.github/workflows/helm-lint.yml:1-30](), [docs/usage/development.md:52-60]()

---

## 1. Chart Structure & Global Values

The AgentTeams Helm chart defines a self-contained installation structure where the `agentteams-controller` orchestrates Custom Resources while bundled subcharts and manifests provision infrastructure. Global configurations are specified at the root of `values.yaml`.

```yaml
global:
  namespace: ""  # defaults to .Release.Namespace
  imageRegistry: higress-registry.cn-hangzhou.cr.aliyuncs.com/higress
  imageTag: ""

imagePullSecrets: []
```

Sources: [.github/workflows/helm-lint.yml:1-30]()

---

## 2. Credentials and Preflight LLM Checks

Model service credentials and deployment preflight checks are defined globally in `values.yaml`. The chart provides a built-in pre-install/pre-upgrade Job that probes the configured LLM endpoint to ensure connectivity before rolling out core workloads.

```yaml
credentials:
  registrationToken: ""       # Matrix registration token (auto-generated if empty)
  adminUser: "admin"
  adminPassword: ""           # Matrix admin password (auto-generated if empty)
  llmApiKey: ""               # LLM API key (required)
  llmProvider: "openai-compat"
  defaultModel: "gpt-5.4"
  llmBaseUrl: ""              # OpenAI-compatible base URL

preflight:
  llm:
    enabled: true              # run a Helm pre-install/pre-upgrade LLM probe
    strict: true               # fail install/upgrade when the probe fails
    timeoutSeconds: 30         # per HTTP request timeout
    retries: 2                 # retry transient network/429/5xx failures
    activeDeadlineSeconds: 120 # hard ceiling for the hook Job
    resources: {}
```

Sources: [.github/workflows/helm-lint.yml:64-80]()

---

## 3. Collaboration Infrastructure & Storage

The chart supports pluggable providers for Matrix homeservers and object storage systems. By default, it deploys a managed **Tuwunel** instance and a managed **MinIO** StatefulSet.

```yaml
matrix:
  provider: tuwunel           # tuwunel | synapse
  mode: managed               # managed | existing
  appservice:
    enabled: true            # enables Matrix AppService mode for passwordless user creation
    asToken: ""             
    hsToken: ""             
  tuwunel:
    persistence:
      enabled: true
      size: 10Gi

storage:
  provider: minio             # minio | oss
  mode: managed               # managed | existing
  bucket: "agentteams-storage"
  minio:
    persistence:
      enabled: true
      size: 10Gi
```

Sources: [tests/check-windows-appservice-normalization.ps1:1-32]()

---

## 4. Gateway & Networking

The gateway subsystem manages client access, routing, and consumer authorization for LLM endpoints and MCP servers.

```yaml
gateway:
  provider: higress           # higress | ai-gateway
  mode: managed               # managed | existing
  publicURL: ""               # required browser/public URL, e.g. http://localhost:18080
  higress:
    enabled: true             # controls Higress subchart deployment
  aiGateway:
    region: ""                
    endpoint: ""              
    gatewayId: ""             
    modelApiId: ""            
    envId: ""                 
```

Sources: [.github/workflows/helm-lint.yml:69-76]()

---

## 5. Controller Deployment & RBAC

The `agentteams-controller` Deployment translates Helm values into environment variables consumed by the Go operator binary (`agentteams-controller`). It configures worker image defaults, resource prefixing, and storage endpoints.

**Diagram: Helm Values to Controller Environment Mapping**
```mermaid
graph TD
    subgraph "Helm_Values_Space"
        HV_SUP["storageProviderValue"]
        HV_GW["gatewayProviderValue"]
        HV_DEF["workerDefaultRuntimeValue"]
    end

    subgraph "Controller_Deployment_Spec"
        DS_ENV["env / envFrom"]
    end

    subgraph "Code_Entity_Space"
        CE_CFG["config.Config"]
        CE_APP["app.App"]
        CE_REC["v1beta1.Worker"]
    end

    HV_SUP -->|"Configures"| DS_ENV
    HV_GW -->|"Configures"| DS_ENV
    HV_DEF -->|"Configures"| DS_ENV

    DS_ENV -->|"Injected via Pod Spec"| CE_CFG
    CE_CFG --> CE_APP
    CE_APP --> CE_REC
```
Sources: [agentteams-controller/api/v1beta1/types.go:1-74]()

---

## 6. Cloud Provider Integrations

For production environments utilizing externalized Alibaba Cloud services (such as `ai-gateway` and `oss`), the chart integrates with a credential-provider sidecar that issues scoped STS tokens to the controller and worker pods.

```yaml
# Credential Provider (agentteams-credential-provider sidecar)
# Issues scoped STS tokens to the controller and workers.
# Required when gateway.provider=ai-gateway or storage.provider=oss.
```

**Diagram: Cloud Provider Integration Data Flow**
```mermaid
graph LR
    subgraph "Controller_Pod"
        CP_REC["agentteams-controller"]
        CP_SIDE["agentteams-credential-provider"]
    end

    subgraph "Cloud_Services"
        CS_OSS["Alibaba_Cloud_OSS"]
        CS_APIG["Alibaba_Cloud_APIG"]
    end

    CP_REC -->|"POST_api_v1_credentials_sts"| CP_SIDE
    CP_SIDE -->|"AssumeRole"| CS_OSS
    CP_SIDE -->|"IssueToken"| CS_APIG
```
Sources: [agentteams-controller/api/v1beta1/types.go:64-106]()

---

# Page: Local Kubernetes Development

# Local Kubernetes Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/local-k8s-up.sh](hack/local-k8s-up.sh)
- [hack/mirror-images.sh](hack/mirror-images.sh)
- [hack/tests/test-mirror-container-auth.sh](hack/tests/test-mirror-container-auth.sh)
- [manager/docker-legacy/Dockerfile.aliyun](manager/docker-legacy/Dockerfile.aliyun)

</details>



## Purpose and Scope

This page details the infrastructure, automation scripts, and workflows used for local Kubernetes development and integration testing within the AgentTeams ecosystem. The primary mechanism relies on `kind` (Kubernetes in Docker) combined with orchestration scripts in the `hack/` directory (`hack/local-k8s-up.sh` [hack/local-k8s-up.sh:1-266](), `hack/mirror-images.sh` [hack/mirror-images.sh:1-205](), and associated test suites like `hack/tests/test-mirror-container-auth.sh` [hack/tests/test-mirror-container-auth.sh:1-102]()) to enable rapid iteration, local image building, multi-architecture container mirroring via `skopeo`, and in-cluster controller testing.

Sources: `hack/local-k8s-up.sh:1-267](), `hack/mirror-images.sh:1-205](), `hack/tests/test-mirror-container-auth.sh:1-103`()

---

## Overview of Local Development Architecture

The local Kubernetes environment mimics a production control plane on a single developer machine. The `hack/local-k8s-up.sh` script coordinates cluster bootstrapping, local Docker image compilation across controllers, managers, and workers, and deployment via Helm.

**Diagram: Local Development Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        LocalShell["LocalShell"] -- "executes" --> localK8sScript["local-k8s-up.sh"]
        localK8sScript -- "reads" --> kindConfig["kind-config.yaml"]
        ImageBuilder["ImageBuilder"] -- "builds" --> DockerImages["DockerImages"]
    end

    subgraph "Code_Entity_Space"
        localK8sScript -- "invokes docker build" --> controllerDockerfile["agentteams-controller/Dockerfile"]
        localK8sScript -- "invokes docker build" --> managerDockerfile["manager/Dockerfile"]
        localK8sScript -- "invokes docker build" --> workerDockerfile["worker/Dockerfile"]
        localK8sScript -- "invokes docker build" --> copawDockerfile["copaw/Dockerfile"]
    end

    subgraph "Kubernetes_Space_Kind"
        KindClusterNode["KindClusterNode"] -- "loads" --> managerImage["manager:local"]
        KindClusterNode -- "loads" --> controllerImage["agentteams-controller:local"]
        KindClusterNode -- "hosts" --> controllerPod["agentteams-controller-pod"]
        controllerPod -- "reconciles" --> workerCRD["WorkerCRD"]
    end

    localK8sScript -- "kind load docker-image" --> KindClusterNode
    localK8sScript -- "helm install" --> controllerPod
```
Sources: `hack/local-k8s-up.sh:1-22](), `hack/local-k8s-up.sh:53-65](), `hack/local-k8s-up.sh:67-138`()

---

## The `local-k8s-up.sh` Orchestrator

The `hack/local-k8s-up.sh` script automates the end-to-end setup of the local development cluster.

### 1. Preflight Validations and Cluster Bootstrapping
The script verifies that essential tools (`kind`, `helm`, `kubectl`, `docker`) are installed and that `AGENTTEAMS_LLM_API_KEY` is provided [hack/local-k8s-up.sh:43-51](). It then checks for an existing `kind` cluster named via `AGENTTEAMS_CLUSTER_NAME` (defaulting to `agentteams`), creating one via `hack/kind-config.yaml` if absent [hack/local-k8s-up.sh:55-62]().

### 2. Image Construction and Sideloading
To bypass remote registry pulls during active coding, local image builds are compiled and loaded directly into the `kind` node runtime:
* **Controller Image:** `agentteams/agentteams-controller:local` [hack/local-k8s-up.sh:71-83]()
* **Manager Image:** Supports standard and lightweight Kubernetes variants [hack/local-k8s-up.sh:69-98](), alongside the QwenPaw manager variant `agentteams/manager-qwenpaw:local` [hack/local-k8s-up.sh:70-104]()
* **Worker Images:** Builds multi-runtime workers (`openclaw`, `copaw`, `hermes`, and `openhuman`) [hack/local-k8s-up.sh:72-129]() using shared library contexts [hack/local-k8s-up.sh:111-123]().

Images are pushed to the cluster nodes using `kind load docker-image` [hack/local-k8s-up.sh:130-137](). Furthermore, critical upstream dependencies (`minio`, `mc`, `tuwunel`, `element-web`, `higress`) are pre-loaded to operate reliably behind restricted network policies [hack/local-k8s-up.sh:142-152]().

Sources: `hack/local-k8s-up.sh:43-152`()

---

## Configuration Reference

### `kind-config.yaml`
The local cluster configuration defines control-plane topologies, container port mappings (exposing the Higress Gateway on ports 80/443 and the controller HTTP API on port 8090 to the host), and node mount bindings for shared storage volumes.

### Environment Variables for `local-k8s-up.sh`

| Variable | Description | Default |
| :--- | :--- | :--- |
| `AGENTTEAMS_LLM_API_KEY` | **Required.** API key for the LLM provider. | None |
| `AGENTTEAMS_CLUSTER_NAME` | Name of the `kind` cluster. | `agentteams` |
| `AGENTTEAMS_NAMESPACE` | Kubernetes target namespace. | `agentteams` |
| `AGENTTEAMS_SKIP_KIND` | Skip `kind` cluster creation (`0` or `1`). | `0` |
| `AGENTTEAMS_SKIP_BUILD` | Skip local Docker image builds (`0` or `1`). | `0` |
| `AGENTTEAMS_BUILD_K8S_IMAGE` | Build lightweight Kubernetes manager image (`0` or `1`). | `0` |
| `AGENTTEAMS_CONTROLLER_REPLICAS` | Number of controller pods deployed. | `1` |

Sources: `hack/local-k8s-up.sh:9-38`()

---

## Mirroring Utility (`mirror-images.sh`)

The `hack/mirror-images.sh` script syncs upstream multi-arch container manifests (from GHCR/Quay) into internal registries (such as the Aliyun CR Hangzhou primary registry and regional mirrors) using `skopeo` [hack/mirror-images.sh:1-48]().

**Diagram: Mirroring Automation and Code Entity Mapping**
```mermaid
sequenceDiagram
    participant DeveloperShell as "DeveloperShell"
    participant runSkopeo as "run_skopeo()"
    participant checkLogin as "check_login()"
    participant copyImage as "copy_image()"
    participant UpstreamRegistry as "UpstreamRegistry"
    participant TargetRegistry as "TargetRegistry"

    DeveloperShell->>copyImage: "Invokes copy_image(entry)"
    copyImage->>runSkopeo: "Calls run_skopeo()"
    runSkopeo->>checkLogin: "Executes check_login()"
    checkLogin-->>runSkopeo: "Auth status OK"
    runSkopeo->>UpstreamRegistry: "skopeo copy --multi-arch all"
    UpstreamRegistry-->>runSkopeo: "Manifests & Blobs"
    runSkopeo->>TargetRegistry: "Push to TARGET_PREFIX"
    TargetRegistry-->>DeveloperShell: "Mirror success"
```
Sources: `hack/mirror-images.sh:90-180`(), `hack/tests/test-mirror-container-auth.sh:1-103`()

### Key Functions and Container Mode
* `run_skopeo()`: Determines whether to invoke local `skopeo` or execute within a containerized `quay.io/skopeo/stable` environment (`USE_CONTAINER=1`), automatically mounting persistent authentication files (`SKOPEO_AUTH_FILE`) [hack/mirror-images.sh:90-105]().
* `check_login()`: Verifies login state against `TARGET_REGISTRY` using `skopeo login --get-login`, prompting interactively if unauthenticated [hack/mirror-images.sh:111-150]().
* `copy_image()`: Parses the `IMAGES` array mapping source images to target tags and executes multi-arch sync operations [hack/mirror-images.sh:56-65](), [hack/mirror-images.sh:156-180]().

Container auth persistence is validated via automated test scripts like `hack/tests/test-mirror-container-auth.sh`, which stubs Docker container calls to guarantee that non-interactive mounts and credential reuse function correctly [hack/tests/test-mirror-container-auth.sh:1-102]().

Sources: `hack/mirror-images.sh:90-180](), `hack/tests/test-mirror-container-auth.sh:1-103`()

---

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [install/agentteams-dashboard-tests.sh](install/agentteams-dashboard-tests.sh)
- [install/agentteams-install.ps1](install/agentteams-install.ps1)
- [install/agentteams-install.sh](install/agentteams-install.sh)
- [install/agentteams-verify.sh](install/agentteams-verify.sh)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)
- [tests/check-windows-appservice-normalization.ps1](tests/check-windows-appservice-normalization.ps1)

</details>



The AgentTeams build system is designed to produce multi-architecture container images (`linux/amd64` and `linux/arm64`) and ensure system stability through automated integration testing [Makefile:14](). It centers around a unified `Makefile` interface for local development, automated GitHub Actions workflows, and a robust verification pipeline [Makefile:1-19](), [.github/workflows/build.yml:1-25]().

Sources: [Makefile:1-19](), [.github/workflows/build.yml:1-25](), [install/agentteams-verify.sh:1-8]()

## Build System Architecture

The build system follows a layered approach where agent runtime images are built upon a common foundation (`openclaw-base`) to optimize layer caching and ensure consistency across runtimes [openclaw-base/Dockerfile:1-22]().

### Dependency Graph & Build Flow

The build process is hierarchical and reflected in the CI prepare job and `Makefile` targets. The `openclaw-base` image serves as the root, containing shared system dependencies [openclaw-base/Dockerfile:10-123](). The `agentteams-controller` provides the operational control plane logic [Makefile:37](), while specialized build contexts like `SHARED_LIB_CTX` inject common shell utilities into agent images [Makefile:87-89]().

Title: Build Dependency Flow
```mermaid
graph TD
    subgraph "BaseLayer"
        openclaw_base["openclaw-base"]
    end

    subgraph "ControlPlane"
        agentteams_controller["agentteams-controller"]
        agentteams_embedded["agentteams-embedded"]
    end

    subgraph "AgentRuntimes"
        agentteams_manager["agentteams-manager"]
        agentteams_manager_qwenpaw["agentteams-manager-qwenpaw"]
        agentteams_worker["agentteams-worker"]
        agentteams_copaw_worker["agentteams-copaw-worker"]
        agentteams_hermes_worker["agentteams-hermes-worker"]
        agentteams_qwenpaw_worker["agentteams-qwenpaw-worker"]
        agentteams_openhuman_worker["agentteams-openhuman-worker"]
    end

    openclaw_base --> agentteams_controller
    agentteams_controller --> agentteams_manager
    agentteams_controller --> agentteams_embedded
    openclaw_base --> agentteams_worker
    openclaw_base --> agentteams_copaw_worker
    openclaw_base --> agentteams_hermes_worker
    openclaw_base --> agentteams_qwenpaw_worker
    openclaw_base --> agentteams_openhuman_worker
    agentteams_controller --> agentteams_manager_qwenpaw
```
Sources: [.github/workflows/build.yml:41-51](), [Makefile:27-38](), [Makefile:135-152]()

### Makefile Interface

The `Makefile` is the primary entry point for all build and test operations. It handles registry configuration, platform flags, and versioning logic, including `IS_PRERELEASE` detection to prevent overwriting stable `latest` tags with release candidate versions [Makefile:99-105]().

| Command | Description | Code Pointer |
|:---|:---|:---|
| `make build` | Builds all container images for the native architecture locally | [Makefile:135]() |
| `make push` | Builds and pushes multi-arch images (`linux/amd64`, `linux/arm64`) using `docker buildx` | [Makefile:14]() |
| `make test` | Orchestrates the full integration test suite | [Makefile:11]() |
| `make clean` | Prunes local images and cleans up test containers | [Makefile:16]() |
| `make status` | Shows status of Manager and all Worker containers | [Makefile:17]() |

Sources: [Makefile:7-19](), [Makefile:113-127](), [Makefile:99-105]()

For details on image dependency graphs, multi-arch builds, shared build contexts, and promotion workflows, see **[Docker Image Build Pipeline](#8.1)**.

## CI/CD Workflows & Release Process

AgentTeams utilizes GitHub Actions to automate the lifecycle from code push to production release. The release automation workflow (`release.yml`) handles validation of multi-architecture image manifests, tag creation, auto-generation of release notes from merged PRs, and distribution summaries [.github/workflows/release.yml:1-110]().

The project maintains distinct build workflows to balance speed and stability:
*   **Regular Image Build (`build.yml`)**: Triggered by version tags or manual `workflow_dispatch`, supporting target selection such as `qwenpaw-worker` or `hermes-worker` [.github/workflows/build.yml:4-14]().
*   **Release Candidate Build (`build-rc.yml`)**: Implements an RC promotion strategy by computing a `base_stable_tag` for the base image to ensure that downstream images built during the RC phase use a fixed foundation [.github/workflows/build-rc.yml:48-53]().

Sources: [.github/workflows/build.yml:1-156](), [.github/workflows/build-rc.yml:1-125](), [.github/workflows/release.yml:1-110]()

For details on the multi-arch strategy, RC promotion, and build pipeline definitions, see **[Docker Image Build Pipeline](#8.1)**.

## Testing Framework & Shared Shell Libraries

The system employs a rigorous integration testing framework to validate the interaction between the Controller, Manager, and various Worker runtimes, backed by shared shell libraries.

### Integration & Verification Tests

Tests are orchestrated by `make test` and verified by specialized validation scripts:
*   **Post-Install Verification**: `agentteams-verify.sh` runs read-only reachability checks (MinIO, Matrix, Gateway, Console, Agent Health) to ensure successful deployment [install/agentteams-verify.sh:7-8]().
*   **Dashboard Regression**: `agentteams-dashboard-tests.sh` verifies the installer's Dashboard integration logic, ensuring `AGENTTEAMS_DASHBOARD_VERSION` remains independent of core system versions [install/agentteams-dashboard-tests.sh:2-6]().

Sources: [install/agentteams-verify.sh:7-8](), [install/agentteams-dashboard-tests.sh:2-6]()

For details on the integration test suite, sharding, and debugging logs, see **[Integration Testing Framework](#8.2)**. For details on shared shell utilities under `shared/` (`oss-credentials.sh`, `merge-openclaw-config.sh`, etc.), see **[Shared Shell Libraries & Their Tests](#8.3)**.

## Build System Entities

This diagram maps high-level build configuration variables and targets to their code representations in the `Makefile` and CI workflows, bridging natural language build concepts directly to code symbols [Makefile:23-89]().

Title: Build System Code Entities
```mermaid
graph LR
    subgraph "MakefileVariablesAndContexts"
        VAR_VER["VERSION"]
        VAR_REG["REGISTRY"]
        VAR_PLAT["MULTIARCH_PLATFORMS"]
        CTX_SHARED["SHARED_LIB_CTX"]
    end

    subgraph "MakefileTargets"
        T_BUILD["build-agentteams-controller"]
        T_PUSH["push-qwenpaw-worker"]
        T_MGR_QWEN["push-manager-qwenpaw"]
        T_EMB["build-embedded"]
    end

    subgraph "DockerImageArtifacts"
        IMG_MGR["agentteams-manager-qwenpaw:tag"]
        IMG_WKR["agentteams-qwenpaw-worker:tag"]
        IMG_EMB["agentteams-embedded:tag"]
    end

    VAR_VER --> T_BUILD
    VAR_REG --> T_PUSH
    VAR_PLAT --> T_PUSH
    CTX_SHARED --> T_BUILD
    
    T_BUILD --> IMG_MGR
    T_PUSH --> IMG_WKR
    T_MGR_QWEN --> IMG_MGR
    T_EMB --> IMG_EMB
```
Sources: [Makefile:23-47](), [Makefile:87-89](), [Makefile:135-152](), [Makefile:95-97]()

## Child Pages

*   **[Docker Image Build Pipeline](#8.1)** — Detailed look at `docker buildx` multi-arch compilation, shared build contexts (`--build-context shared=./shared/lib`), RC promotion flows, and build workflows (`build.yml`, `build-rc.yml`, `release.yml`).
*   **[Integration Testing Framework](#8.2)** — Deep dive into the `tests/` orchestration (`run-all-tests.sh`), test sharding, Matrix/MinIO client helpers, token tracking via `agent-metrics.sh`, and debugging utilities.
*   **[Shared Shell Libraries & Their Tests](#8.3)** — Overview of the `shared/` utility scripts (`oss-credentials.sh`, `merge-openclaw-config.sh`, etc.), their test suites, and container injection mechanisms.

---

# Page: Docker Image Build Pipeline

# Docker Image Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-base.yml](.github/workflows/build-base.yml)
- [.github/workflows/build-image.yml](.github/workflows/build-image.yml)
- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [.github/workflows/publish-copaw.yml](.github/workflows/publish-copaw.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [docs/usage/development.md](docs/usage/development.md)
- [docs/zh-cn/usage/development.md](docs/zh-cn/usage/development.md)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)
- [tests/check-installer-qwenpaw-runtime-options.sh](tests/check-installer-qwenpaw-runtime-options.sh)
- [tests/test-build-workflows.py](tests/test-build-workflows.py)

</details>



## Purpose and Scope

The AgentTeams image build pipeline is designed for modularity, dual-architecture support (`linux/amd64` and `linux/arm64`), and optimized container runtimes. The pipeline relies on a strict dependency graph where a shared foundational base image (`openclaw-base`) provides heavy runtime components (Node.js 22, the OpenClaw engine, and cryptographic modules), while specialized leaf images (such as `manager`, `worker`, `copaw-worker`, `hermes-worker`, `qwenpaw-worker`, and `agentteams-controller`) layer application logic, Python environments, and orchestration scripts.

Sources: [.github/workflows/build.yml:41-51](), [openclaw-base/Dockerfile:1-131](), [AGENTS.md:1-55]()

---

## Image Dependency Graph & Workflow Orchestration

The build orchestration is governed by a dependency mapping defined in the preparation job of `.github/workflows/build.yml` [.github/workflows/build.yml:41-51](). This graph ensures that foundational components are compiled and pushed before dependent leaf images are built.

### Tiered Build Structure

1. **`openclaw-base`**: The foundational base image containing Node.js 22, OpenClaw binaries, and common CLI utilities [.github/workflows/build.yml:42](), [openclaw-base/Dockerfile:1-131]().
2. **`agentteams-controller`**: The Go-based control plane operator image containing the `agt` CLI binary [.github/workflows/build.yml:43](), [AGENTS.md:13]().
3. **Leaf & Runtime Images**:
   - `embedded`: Bundles the controller and local infrastructure [.github/workflows/build.yml:44]()
   - `manager`: Combines `openclaw-base`, the `agt` CLI from `agentteams-controller`, and manager agent definitions [.github/workflows/build.yml:45]()
   - `manager-qwenpaw`: QwenPaw variant of the manager agent [.github/workflows/build.yml:46]()
   - `worker`: Standard Node.js OpenClaw worker [.github/workflows/build.yml:47]()
   - `copaw-worker`, `hermes-worker`, `qwenpaw-worker`: Specialized Python and runtime worker packages [.github/workflows/build.yml:48-50]()

### Dependency and Code Entity Architecture

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        F_BUILD_YML[".github/workflows/build.yml"]
        F_BASE_Dockerfile["openclaw-base/Dockerfile"]
        F_WORKFLOW_PREPARE["prepare()"]
    end

    subgraph "Image_Dependency_Graph"
        OPENCLAW_BASE["openclaw-base"] --> MANAGER["manager"]
        OPENCLAW_BASE --> WORKER["worker"]
        CONTROLLER["agentteams-controller"] --> EMBEDDED["embedded"]
        CONTROLLER --> MANAGER
        CONTROLLER --> WORKER
        CONTROLLER --> COPAW_WORKER["copaw-worker"]
        CONTROLLER --> HERMES_WORKER["hermes-worker"]
    end

    F_BUILD_YML -.-> F_WORKFLOW_PREPARE
    F_BASE_Dockerfile -.-> OPENCLAW_BASE
    F_WORKFLOW_PREPARE -.-> OPENCLAW_BASE

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class F_BUILD_YML,F_BASE_Dockerfile,F_WORKFLOW_PREPARE code;
```
Sources: [.github/workflows/build.yml:41-65](), [openclaw-base/Dockerfile:1-23]()

---

## Multi-Architecture Builds and Buildx / QEMU

AgentTeams utilizes Docker Buildx and QEMU emulation to build multi-architecture container images targeting both `linux/amd64` and `linux/arm64` platforms.

### Buildx Initialization in Workflows
CI/CD workflows configure Buildx and QEMU explicitly prior to triggering compilation steps [.github/workflows/build-rc.yml:55-59](), [.github/workflows/build-image.yml:24-29]():

```yaml
- name: Set up QEMU
  uses: docker/setup-qemu-action@v3

- name: Set up Docker Buildx
  uses: docker/setup-buildx-action@v3
```

### Platform Verification
Published images undergo inspection via `docker buildx imagetools inspect` to guarantee dual-architecture parity (`linux/amd64` and `linux/arm64`) [.github/workflows/release.yml:50-70](), [.github/workflows/build-image.yml:31-70]().

Sources: [.github/workflows/release.yml:50-70](), [.github/workflows/build-image.yml:31-70](), [.github/workflows/build-rc.yml:55-59]()

---

## Shared Library Build Context & Multi-Stage Copying

Container images leverage multi-stage builds and shared directories under `shared/lib/` to inject utilities and CLI tools [AGENTS.md:21-22]().

### Multi-Stage Build Flow

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        F_BASE_DOCKER["openclaw-base/Dockerfile"]
        F_SHARED_LIB["shared/lib/"]
    end

    subgraph "Build_Extraction_Space"
        MC_STAGE["higress/mc:20260216"] -->|COPY| FINAL_IMAGE["openclaw-base / worker"]
        CTRL_STAGE["agentteams-controller"] -->|COPY| FINAL_IMAGE
        BASE_IMAGE["Ubuntu 24.04 Node.js 22"] --> FINAL_IMAGE
        F_SHARED_LIB -->|COPY| FINAL_IMAGE
    end

    F_BASE_DOCKER -.-> BASE_IMAGE
    F_SHARED_LIB -.-> FINAL_IMAGE

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class F_BASE_DOCKER,F_SHARED_LIB code;
```
Sources: [openclaw-base/Dockerfile:19-125](), [AGENTS.md:21-22]()

---

## Release Candidate (RC) Promotion Strategy

Pre-release and release candidate builds are managed via `.github/workflows/build-rc.yml`, which handles base image tagging, date-sha calculations, and stabilization [.github/workflows/build-rc.yml:1-125]().

### RC Workflow Execution Steps
1. **Validation**: Validates input version strings against the regex pattern `^v[0-9]+\.[0-9]+\.[0-9]+-rc\.[0-9]+$` [.github/workflows/build-rc.yml:40-47]().
2. **Stable Tag Generation**: Computes a date-and-commit-sha stable tag (`base_stable_tag`) to anchor the base image during RC validation [.github/workflows/build-rc.yml:48-53]().
3. **Base Image Build & Promotion**: Builds the base image with the RC tag, then uses `docker buildx imagetools create` to assign the stable tag [.github/workflows/build-rc.yml:68-82]().

Sources: [.github/workflows/build-rc.yml:1-125]()

---

## QwenPaw Plugin & Native Addon Integration

The `openclaw-base` image compiles OpenClaw and ensures critical native addons like `@matrix-org/matrix-sdk-crypto-nodejs` are correctly provisioned for the target architecture (`x86_64` or `aarch64`) [openclaw-base/Dockerfile:64-104](). Furthermore, global CLIs such as `mcporter`, `skills`, and `@nacos-group/cli` are installed to support agent tool invocation and service discovery [openclaw-base/Dockerfile:119-124]().

Sources: [openclaw-base/Dockerfile:64-124]()

---

## Build Workflows & Caching Optimization

The single-image build workflow (`build-image.yml`) queries existing multi-architecture manifests using `docker buildx imagetools inspect` before triggering builds [.github/workflows/build-image.yml:31-70](). If both `linux/amd64` and `linux/arm64` manifests already exist for the requested version tag, the build and push steps are skipped entirely, optimizing CI runner time [.github/workflows/build-image.yml:54-60]().

Sources: [.github/workflows/build-image.yml:31-70]()

---

# Page: Integration Testing Framework

# Integration Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-integration.yml](.github/workflows/test-integration.yml)
- [manager/agent/skills/human-management/scripts/create-human.sh](manager/agent/skills/human-management/scripts/create-human.sh)
- [manager/agent/skills/project-management/scripts/create-project.sh](manager/agent/skills/project-management/scripts/create-project.sh)
- [manager/agent/skills/team-management/scripts/create-team.sh](manager/agent/skills/team-management/scripts/create-team.sh)
- [manager/agent/skills/worker-management/scripts/update-worker-config.sh](manager/agent/skills/worker-management/scripts/update-worker-config.sh)
- [scripts/export-debug-log.py](scripts/export-debug-log.py)
- [scripts/replay-task.sh](scripts/replay-task.sh)
- [scripts/tests/test-replay-fast-reply.sh](scripts/tests/test-replay-fast-reply.sh)
- [scripts/tests/test_export_debug_log.py](scripts/tests/test_export_debug_log.py)
- [tests/README.md](tests/README.md)
- [tests/lib/agent-metrics.sh](tests/lib/agent-metrics.sh)
- [tests/lib/matrix-client.sh](tests/lib/matrix-client.sh)
- [tests/lib/test-helpers.sh](tests/lib/test-helpers.sh)
- [tests/run-all-tests.sh](tests/run-all-tests.sh)
- [tests/test-01-manager-boot.sh](tests/test-01-manager-boot.sh)
- [tests/test-02-create-worker.sh](tests/test-02-create-worker.sh)
- [tests/test-03-assign-task.sh](tests/test-03-assign-task.sh)
- [tests/test-04-human-intervene.sh](tests/test-04-human-intervene.sh)
- [tests/test-06-multi-worker.sh](tests/test-06-multi-worker.sh)
- [tests/test-08-github-mcp.sh](tests/test-08-github-mcp.sh)
- [tests/test-09-github-collab.sh](tests/test-09-github-collab.sh)
- [tests/test-10-mcp-permission.sh](tests/test-10-mcp-permission.sh)
- [tests/test-11-github-pr-collab.sh](tests/test-11-github-pr-collab.sh)
- [tests/test-13-git-delegation.sh](tests/test-13-git-delegation.sh)
- [tests/test-14-git-collab.sh](tests/test-14-git-collab.sh)
- [tests/test-15-import-worker-zip.sh](tests/test-15-import-worker-zip.sh)
- [tests/test-17-worker-config-verify.sh](tests/test-17-worker-config-verify.sh)
- [tests/test-18-team-config-verify.sh](tests/test-18-team-config-verify.sh)
- [tests/test-19-human-and-team-admin.sh](tests/test-19-human-and-team-admin.sh)
- [tests/test-20-inline-worker-config.sh](tests/test-20-inline-worker-config.sh)

</details>



The purpose of this page is to document the integration testing framework for AgentTeams, which provides an automated, end-to-end validation suite for the Manager-Worker architecture, underlying infrastructure components (Tuwunel Matrix homeserver, Higress AI Gateway, MinIO storage), and AI-driven task orchestration. The framework supports parallel test execution via sharding, token tracking via session parsing, baseline comparisons, artifact debugging, and interactive task replay.

Sources: [.github/workflows/test-integration.yml:1-86](), [tests/run-all-tests.sh:1-12]()

## Test Orchestration & Lifecycle

The primary entry point for orchestrating integration tests locally and in CI pipelines is `tests/run-all-tests.sh` [tests/run-all-tests.sh:2-9](). This script manages environment bootstrap, container lifecycle, test filtering, and cleanup.

### Orchestration Workflow and Code Entities
The following diagram illustrates how the orchestrator script interacts with containerized services and test library modules.

**Diagram: Integration Test Orchestration Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" [Test Orchestration & Execution]
        Orch["run-all-tests.sh"]
        MetricsLib["agent-metrics.sh"]
        MatrixClient["matrix-client.sh"]
    end

    subgraph "CodeEntitySpace" [Containers & Scripts]
        Controller["agentteams-controller"]
        Manager["agentteams-manager"]
        Worker["agentteams-test-worker-alice"]
        Matrix["Tuwunel Matrix API"]
        MinIO["MinIO S3 Client"]
    end

    Orch -->|Sources| MetricsLib
    Orch -->|Sources| MatrixClient
    Orch -->|exec_in_agent| Controller
    MatrixClient -->|http_post| Matrix
    Orch -->|minio_setup| MinIO
    Controller -->|member_reconcile.go| Worker
```
Sources: [tests/run-all-tests.sh:46-84](), [tests/lib/matrix-client.sh:18-33](), [tests/lib/agent-metrics.sh:39-57]()

The orchestrator executes several distinct lifecycle phases:
1.  **Environment Loading**: Sources credentials from `agentteams-manager.env` into `TEST_*` variables, ensuring domain names, admin passwords, and registration tokens are consistent [tests/run-all-tests.sh:46-84]().
2.  **Build Phase**: Unless `--skip-build` or `--use-existing` is supplied, it triggers image compilation via `make build` [tests/run-all-tests.sh:35-44]().
3.  **Execution & Cleanup**: Runs requested test scripts sequentially or according to a test filter, using a `trap cleanup EXIT` construct to remove ephemeral test containers and volumes [tests/run-all-tests.sh:144-155]().

Sources: [tests/run-all-tests.sh:2-84](), [tests/run-all-tests.sh:144-155]()

## Test Sharding and GitHub Actions

To optimize CI execution times and isolate domain logic, the test suite is partitioned across multiple parallel shards defined in `.github/workflows/test-integration.yml` [.github/workflows/test-integration.yml:72-81]().

| Shard Name | Filter Environment Variable | Focus & Scope | Key Test Cases |
| :--- | :--- | :--- | :--- |
| **Shard A** | `SHARD_A_TESTS` | LLM Interaction & Worker Lifecycles | 01 (Init), 02 (Create Worker), 03-06 (Collaborative Tasks) |
| **Shard C** | `SHARD_C_TESTS` | Controller CRUD & CRD Reconcilers | 15 (ZIP Import), 17-20 (Config Verify), 22-25, 100 |
| **Shard D** | `SHARD_D_TESTS` | Team Project DAGs & Coordination | 21 (Team Project DAG orchestration) |
| **Shard QWENPAW**| `SHARD_QWENPAW_TESTS` | QwenPaw TeamHarness & Plugin Adapters | 26 (QwenPaw plugin validation) |

Sources: [.github/workflows/test-integration.yml:76-85](), [.github/workflows/test-integration.yml:130-141]()

## Testing Libraries & Client Helpers

Integration scripts source specialized helper libraries located under `tests/lib/`.

### Matrix Client (`matrix-client.sh`)
Wraps the Matrix Client-Server API using `exec_in_manager` curl commands against port `6167` so that homeserver ports do not need to be exposed directly to the host [tests/lib/matrix-client.sh:4-5]().
*   `matrix_register` / `matrix_login`: Authenticate test users and administrative accounts [tests/lib/matrix-client.sh:18-49]().
*   `matrix_send_mention_message`: Constructs Matrix messages containing both standard plain text and `org.matrix.custom.html` `matrix.to` link formatting with `m.mentions` metadata. This ensures target agent runtimes successfully detect mentions and wake up [tests/lib/matrix-client.sh:107-137]().
*   `matrix_wait_for_sender_quiet`: Polls event streams to ensure that the Manager Agent has finished draining earlier asynchronous work before subsequent test steps are dispatched [tests/lib/matrix-client.sh:163-196]().

### Agent Metrics & Token Tracking (`agent-metrics.sh`)
Provides utility functions to inspect agent token usage, API call counts, and execution duration.
*   `_detect_runtime`: Inspects container workspace paths (e.g., checking for `.hermes/sessions` vs `.copaw/workspaces/default/sessions` vs `.openclaw/agents/main/sessions`) [tests/lib/agent-metrics.sh:42-57]().
*   `snapshot_baseline` and `collect_delta_metrics`: Capture token usage states before and after a test action to isolate LLM consumption [tests/lib/agent-metrics.sh:205-225]().

Sources: [tests/lib/matrix-client.sh:1-137](), [tests/lib/agent-metrics.sh:39-105]()

## Baseline Comparison & Debugging Utilities

### Artifact Export (`export-debug-log.py`)
When integration tests fail in CI, `scripts/export-debug-log.py` packages diagnostic artifacts into timestamped output folders [scripts/export-debug-log.py:20-32]().
*   Collects Matrix room message histories (`.jsonl`) [scripts/export-debug-log.py:22-23]()
*   Aggregates agent session logs from container volumes [scripts/export-debug-log.py:24-28]()
*   Applies regex-based PII redaction to mask API keys, bearer tokens, passwords, and sensitive keys [scripts/export-debug-log.py:52-76]()

### Task Replay (`replay-task.sh`)
`scripts/replay-task.sh` acts as an interactive human administrator, dispatching Matrix messages to the Manager Agent and optionally blocking until a reply is received [scripts/replay-task.sh:1-20](). It supports CLI arguments, pipe input, and environment configuration loaded from `agentteams-manager.env` [scripts/replay-task.sh:8-12]().

Sources: [scripts/export-debug-log.py:3-76](), [scripts/replay-task.sh:1-69]()

## Key Test Scenarios & Data Flow

The following test scenarios exercise core capabilities of the control plane and worker runtimes:

1.  **Worker Provisioning (`test-02-create-worker.sh`)**: Simulates an admin requesting worker creation via Matrix, verifying that the Manager calls `agt create worker`, provisions Higress consumer entries, and writes initial `SOUL.md` files to MinIO [tests/test-02-create-worker.sh:73-150]().
2.  **Team Configuration (`test-18-team-config-verify.sh`)**: Validates declarative `Team` CRD applications, ensuring `channelPolicy` restrictions (`groupAllowExtra`, `groupDenyExtra`) correctly propagate to agent configuration files [tests/test-18-team-config-verify.sh:90-133]().
3.  **Task Replay & Collaboration (`test-06-multi-worker.sh`)**: Verifies multi-worker collaboration by orchestrating tasks between multiple agent containers sharing MinIO storage [tests/test-06-multi-worker.sh:116-140]().

### Test Case Execution Flow
The sequence below outlines the component interactions during a typical worker creation test case, mapping logical operations directly to code and infrastructure entities.

**Diagram: Worker Creation Execution Flow**
```mermaid
sequenceDiagram
    participant Test as "run-all-tests.sh"
    participant MatrixClient as "matrix-client.sh"
    participant Manager as "agentteams-manager"
    participant Controller as "agentteams-controller"
    participant MinIO as "MinIO_Storage"

    Test->>MatrixClient: "matrix_send_mention_message()"
    MatrixClient->>Manager: "Matrix_DM_Event (Create Worker Alice)"
    Manager->>Controller: "agt create worker alice"
    Controller->>MinIO: "Write agents/alice/SOUL.md"
    Controller->>Manager: "Provisioning Complete"
    Manager->>MatrixClient: "Alice Created Reply"
    Test->>MinIO: "minio_wait_for_file(agents/alice/SOUL.md)"
```
Sources: [tests/lib/matrix-client.sh:107-137](), [tests/test-02-create-worker.sh:73-80](), [tests/test-02-create-worker.sh:143-150]()

Sources: [tests/test-02-create-worker.sh:1-152](), [tests/test-06-multi-worker.sh:1-151](), [tests/test-18-team-config-verify.sh:1-183]()

---

# Page: Shared Shell Libraries & Their Tests

# Shared Shell Libraries & Their Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/Dockerfile.embedded](agentteams-controller/Dockerfile.embedded)
- [copaw/scripts/copaw-worker-entrypoint.sh](copaw/scripts/copaw-worker-entrypoint.sh)
- [copaw/tests/test_copaw_worker_entrypoint.py](copaw/tests/test_copaw_worker_entrypoint.py)
- [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh](manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh)
- [manager/scripts/init/start-mc-mirror.sh](manager/scripts/init/start-mc-mirror.sh)
- [manager/scripts/setup-host-symlinks.sh](manager/scripts/setup-host-symlinks.sh)
- [shared/lib/mc-mirror-scope.sh](shared/lib/mc-mirror-scope.sh)
- [shared/lib/merge-openclaw-config.sh](shared/lib/merge-openclaw-config.sh)
- [shared/lib/oss-credentials.sh](shared/lib/oss-credentials.sh)
- [shared/lib/worker-file-sync.sh](shared/lib/worker-file-sync.sh)
- [shared/tests/test-mc-mirror-scope.sh](shared/tests/test-mc-mirror-scope.sh)
- [shared/tests/test-merge-openclaw-config.sh](shared/tests/test-merge-openclaw-config.sh)
- [shared/tests/test-oss-credentials.sh](shared/tests/test-oss-credentials.sh)
- [shared/tests/test-worker-file-sync.sh](shared/tests/test-worker-file-sync.sh)
- [worker/README.md](worker/README.md)

</details>



### Purpose & Scope

The `shared/` directory contains runtime-neutral, reusable POSIX shell libraries (`.sh`) and Bash test scripts that form the foundational utility layer for AgentTeams container images [agentteams-controller/Dockerfile.embedded:79-79](). These libraries handle object storage credential exchange (STS), configuration merging, storage scoping, and bidirectional workspace synchronization. They are injected into both controller/manager images and worker runtimes during the multi-stage Docker build process [agentteams-controller/Dockerfile.embedded:79-79]().

Sources: `agentteams-controller/Dockerfile.embedded:79-79](), [shared/lib/oss-credentials.sh:1-185](), [shared/lib/merge-openclaw-config.sh:1-72](), [shared/lib/mc-mirror-scope.sh:1-27](), [shared/lib/worker-file-sync.sh:1-112`()

---

## 1. Library Injection & Architecture

During container image compilation (e.g., in `agentteams-controller/Dockerfile.embedded`), the contents of `shared/lib/` are copied directly into `/opt/agentteams/scripts/lib/` alongside manager-specific initialization scripts [agentteams-controller/Dockerfile.embedded:78-79](). Worker runtimes (such as CoPaw, OpenClaw, and Hermes) source these scripts during entrypoint execution to standardize interaction with MinIO/OSS storage and local file layouts [copaw/scripts/copaw-worker-entrypoint.sh:21-21](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:17-18]().

Title: Container Injection and Code Entity Mapping
```mermaid
graph TD
    subgraph "BuildSpace [agentteams-controller/Dockerfile.embedded]"
        SF["shared/lib/"] -->|COPY| Dockerfile["Dockerfile.embedded"]
    end
    subgraph "ContainerImage [/opt/agentteams/scripts/lib/]"
        Dockerfile -->|InstallsTo| Target["/opt/agentteams/scripts/lib/"]
    end
    subgraph "RuntimeExecutors [Code Entity Space]"
        Target -->|sources| OC["copaw-worker-entrypoint.sh"]
        Target -->|sources| SM["start-mc-mirror.sh"]
        Target -->|sources| AS["agentteams-sync.sh"]
        OC -->|invokes| EMC["ensure_mc_credentials()"]
        AS -->|invokes| MOC["merge_openclaw_config()"]
        AS -->|invokes| WSP["worker_sync_push_once()"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Container injection pipeline mapping natural language roles to code entity functions.*

Sources: `agentteams-controller/Dockerfile.embedded:78-80](), [copaw/scripts/copaw-worker-entrypoint.sh:21-21](), [manager/scripts/init/start-mc-mirror.sh:27-28](), [manager/agent/worker-agent/skills/file-sync/scripts/agentteams-sync.sh:17-18`()

---

## 2. OSS Credentials Management (`oss-credentials.sh`)

The `shared/lib/oss-credentials.sh` library manages dynamic AWS/Alibaba OSS STS token acquisition for the MinIO Client (`mc`) [shared/lib/oss-credentials.sh:1-20](). In cloud deployment modes where `AGENTTEAMS_STORAGE_PROVIDER="oss"`, workers and managers request short-lived credentials from the controller's `/api/v1/credentials/sts` endpoint rather than utilizing static root keys [shared/lib/oss-credentials.sh:83-96]().

### Key Functions

*   `_oss_resolve_bearer()`: Resolves the authentication bearer token, checking `AGENTTEAMS_AUTH_TOKEN` first and falling back to the token file specified by `AGENTTEAMS_AUTH_TOKEN_FILE` [shared/lib/oss-credentials.sh:29-39]().
*   `_oss_refresh_sts_via_controller()`: Executes a `curl` POST request to the controller's STS endpoint, parses the resulting JSON payload via `jq`, and formats an `MC_HOST_*` environment string [shared/lib/oss-credentials.sh:83-149]().
*   `ensure_mc_credentials()`: Public entry point that checks whether storage is set to `oss`, validates controller connectivity, and lazy-refreshes credentials cached at `/tmp/mc-oss-credentials.env` if less than 10 minutes remain before expiration [shared/lib/oss-credentials.sh:19-20](), [shared/lib/oss-credentials.sh:155-176]().

Title: OSS Credentials Acquisition Flow
```mermaid
graph TD
    Start["ensure_mc_credentials()"] --> CheckProvider{"AGENTTEAMS_STORAGE_PROVIDER == oss?"}
    CheckProvider -- No --> LocalMode["Return 0: Use Static Alias"]
    CheckProvider -- Yes --> CheckCache{"Cache Valid & > 10m Left?"}
    CheckCache -- Yes --> UseCache["Load _OSS_CRED_FILE"]
    CheckCache -- No --> CallCtrl["_oss_refresh_sts_via_controller()"]
    CallCtrl --> CurlAPI["POST /api/v1/credentials/sts"]
    CurlAPI --> ParseJQ["Parse AK/SK/Token via jq"]
    ParseJQ --> WriteEnv["Write /tmp/mc-oss-credentials.env"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Control flow for `ensure_mc_credentials` and STS token acquisition.*

Sources: `shared/lib/oss-credentials.sh:1-185`()

---

## 3. Configuration Merge Utility (`merge-openclaw-config.sh`)

The `shared/lib/merge-openclaw-config.sh` library implements a local-first configuration merge algorithm for `openclaw.json` [shared/lib/merge-openclaw-config.sh:1-23](). When a worker pulls updates from MinIO, the local disk serves as the authoritative base, preventing remote synchronization cycles from wiping out user customizations or dynamic session state [shared/lib/merge-openclaw-config.sh:4-9]().

### Merge Rules & Implementation

*   `merge_openclaw_config <remote_path> <local_path> [<output_path>]`: Compares remote and local JSON files using `jq` [shared/lib/merge-openclaw-config.sh:24-27]().
*   **Models & Gateway**: Remote configuration overwrites local keys for `.models` and `.gateway` if present [shared/lib/merge-openclaw-config.sh:46-47]().
*   **Channels**: Deep-merged where remote settings take precedence, except for `.channels.matrix.accessToken`, which always preserves the local worker's re-login token [shared/lib/merge-openclaw-config.sh:48-53]().
*   **Plugins**: `.plugins.entries` undergoes a deep merge (local wins shared keys), while `.plugins.load.paths` forms an ordered union of both arrays [shared/lib/merge-openclaw-config.sh:54-63]().

Sources: `shared/lib/merge-openclaw-config.sh:1-73`()

---

## 4. MinIO Mirror Scoping (`mc-mirror-scope.sh`)

The `shared/lib/mc-mirror-scope.sh` script defines conditional mirroring policies to isolate control plane synchronization from full agent storage operations [shared/lib/mc-mirror-scope.sh:1-3]().

### Functions

*   `agentteams_mirror_initial <scope> <storage_prefix> <local_root>`: If `scope` is set to `controller`, it restricts mirroring exclusively to `agentteams-config/` (CRD YAML declarations). Otherwise, it performs a full root mirror [shared/lib/mc-mirror-scope.sh:4-18]().
*   `agentteams_mirror_fallback <scope> <storage_prefix> <local_root>`: Implements a periodic fallback pull (e.g., every 5 minutes). If the scope is `controller`, fallback mirroring is bypassed entirely [shared/lib/mc-mirror-scope.sh:20-27]().

Sources: `shared/lib/mc-mirror-scope.sh:1-28`()

---

## 5. Worker File Synchronization (`worker-file-sync.sh`)

The `shared/lib/worker-file-sync.sh` library provides runtime-neutral Local-to-Remote synchronization primitives for worker workspaces [shared/lib/worker-file-sync.sh:1-3]().

### Key Mechanisms

*   `worker_sync_should_push <relative_path>`: Evaluates file paths against an exclusion list, filtering out runtime caches, lock files, credentials, local matrix state, and local configuration files (`openclaw.json`, `config/mcporter.json`, `.agents/*`, `.cache/*`, `*.lock`) [shared/lib/worker-file-sync.sh:23-34]().
*   `worker_sync_push_once <workspace> <remote_prefix> <state_dir>`: Identifies files modified since the last successful push marker using `find -newer` [shared/lib/worker-file-sync.sh:50-76](). If the count of modified files exceeds `AGENTTEAMS_WORKER_SYNC_MIRROR_THRESHOLD` (default: 128), it falls back to an optimized bulk `mc mirror` operation; otherwise, it uploads individual files via `mc cp` [shared/lib/worker-file-sync.sh:57-104]().

Sources: `shared/lib/worker-file-sync.sh:1-112`()

---

## 6. Test Suites & Validation

Regression tests for the shared libraries are located in `shared/tests/` and executed using standard Bash test drivers [shared/tests/test-oss-credentials.sh:1-3](), [shared/tests/test-mc-mirror-scope.sh:1-3](), [shared/tests/test-merge-openclaw-config.sh:1-3](), [shared/tests/test-worker-file-sync.sh:1-3]().

*   `shared/tests/test-oss-credentials.sh`: Mocks `curl` and `jq` to verify STS payload parsing, bearer token transmission, and storage provider branching [shared/tests/test-oss-credentials.sh:37-140]().
*   `shared/tests/test-mc-mirror-scope.sh`: Mocks `mc` execution to validate that `controller` scopes never sync worker data while `full` scopes retain legacy behavior [shared/tests/test-mc-mirror-scope.sh:13-76]().
*   `shared/tests/test-merge-openclaw-config.sh`: Tests JSON merging via `jq 1.7`, ensuring local-first precedence and safe recovery when malformed remote configurations are encountered under `errexit` conditions [shared/tests/test-merge-openclaw-config.sh:13-64]().
*   `shared/tests/test-worker-file-sync.sh`: Validates conditional upload skipping, watermark management, retry logic, and fallback thresholds [shared/tests/test-worker-file-sync.sh:13-199]().

Sources: `shared/tests/test-oss-credentials.sh:1-140](), [shared/tests/test-mc-mirror-scope.sh:1-81](), [shared/tests/test-merge-openclaw-config.sh:1-69](), [shared/tests/test-worker-file-sync.sh:1-222`()

---

# Page: Migration & Advanced Operations

# Migration & Advanced Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install/agentteams-apply.sh](install/agentteams-apply.sh)
- [tests/check-apply-wrapper-flags.sh](tests/check-apply-wrapper-flags.sh)

</details>



This page provides an overview of migrating standalone AI agent instances into managed **AgentTeams** workers, declarative YAML resource management, ZIP-based worker imports, and documentation/translation workflows. 

As a PARENT page, this section covers high-level concepts and architectures. For in-depth guides, configuration schemas, and step-by-step instructions, refer to the child pages:
- **[Declarative Resource Management](#9.1)** — Managing Workers, Teams, Humans, and Managers via YAML (`agentteams.io/v1beta1`), `agt apply`, `install/agentteams-apply.sh`, kubectl short names, and the three-tier organization model including `spec.workerMembers`.
- **[Worker Migration & Import](#9.2)** — Migrating a standalone OpenClaw instance to an AgentTeams Worker with the `migrate` skill, dependency analysis, configuration adaptation, packaging, and the import script.
- **[Documentation, Blog & Translation Pipeline](#9.3)** — How documentation, blogs, and design docs are organized, plus the localization workflow (`translate.yml`).

---

## 1. Declarative Resource Management

AgentTeams adopts a Kubernetes-style declarative approach for managing platform resources via `ResourceHandler` [agentteams-controller/internal/server/resource_handler.go:25-29](). Users define the desired state of the system in YAML files, which are applied via the wrapper script `install/agentteams-apply.sh` or the `agt` CLI [install/agentteams-apply.sh:2-11](). The controller reconciles these configurations into physical entities including containers, Matrix accounts, and MinIO storage [docs/usage/resource-management.md:1-4]().

The wrapper script `install/agentteams-apply.sh` handles container detection (`docker` or `podman`) and copies resource YAML files into the `/tmp/import` directory of the `agentteams-manager` container before forwarding to `agt apply` [install/agentteams-apply.sh:45-99](). It explicitly validates and rejects unsupported flags like `--prune`, `--dry-run`, or `--watch` prior to runtime invocation [tests/check-apply-wrapper-flags.sh:13-20](), [install/agentteams-apply.sh:34-40]().

**Diagram: Declarative Resource Reconciliation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DesiredStateYAML"]
    end

    subgraph "CodeEntitySpace"
        B["agentteams-controller"] --> C["WorkerReconciler"]
        B --> D["TeamReconciler"]
        C --> E["ResourceHandler"]
        D --> E
    end

    subgraph "RuntimeInfrastructure"
        E --> F["DockerContainer"]
        E --> G["MatrixRoom"]
        E --> H["MinIOBucket"]
    end

    A --> B
```
Sources: [install/agentteams-apply.sh:1-99](), [tests/check-apply-wrapper-flags.sh:1-26](), [agentteams-controller/internal/server/resource_handler.go:25-56]()

For detailed YAML specifications, field references, and usage instructions, see [Declarative Resource Management](#9.1).

---

## 2. Worker Migration & Import

AgentTeams provides specialized tooling to migrate existing **OpenClaw** instances into the managed environment. This process preserves the agent's personality (`SOUL.md`) and behavior rules (`AGENTS.md`) while adapting them to the AgentTeams runtime [migrate/skill/SKILL.md:6-18]().

### Migration Workflow Summary
1. **Analysis**: The agent runs `analyze.sh` to scan for tool dependencies [migrate/skill/SKILL.md:62-76]().
2. **Adaptation**: `AGENTS.md` and `SOUL.md` are adapted with `agentteams-builtin` markers [migrate/skill/SKILL.md:20-42]().
3. **Packaging**: `generate-zip.sh` packages the assets into a ZIP file with a `manifest.json` and a generated `Dockerfile` [migrate/skill/scripts/generate-zip.sh:102-182]().
4. **Import**: The import script processes the package via `PackageHandler` and `ResourceHandler` [migrate/skill/scripts/generate-zip.sh:4-5](), [agentteams-controller/internal/server/resource_handler.go:73-131]().

**Diagram: Migration Artifact Transformation**
```mermaid
graph TD
    subgraph "NaturalLanguageAndOpenClawSpace"
        A["migration.zip"] --> B["manifest.json"]
        A --> C["Dockerfile"]
        A --> D["config/SOUL.md"]
    end

    subgraph "CodeEntitySpace"
        E["agtCLI"] -- "POST_/api/v1/packages" --> F["PackageHandler"]
        E -- "POST_/api/v1/workers" --> G["ResourceHandler"]
        G -- "Reconcile" --> H["WorkerReconciler"]
    end

    subgraph "CloudNativeEntities"
        H --> I["DockerContainer"]
        H --> J["MatrixUser"]
        H --> K["MinIOPrefix"]
    end

    B -.-> G
    C -.-> I
    D -.-> K
```
Sources: [migrate/skill/scripts/generate-zip.sh:102-182](), [migrate/skill/SKILL.md:62-76](), [agentteams-controller/internal/server/resource_handler.go:73-131]()

For a comprehensive migration guide, see [Worker Migration & Import](#9.2).

---

## 3. Documentation, Blog & Translation Pipeline

The `docs/` directory contains documentation structured in English and localized mirrors (such as `docs/zh-cn/`). Alongside design documents and blog entries, the platform uses automated GitHub Actions workflows to keep translated documentation in sync.

For details on how documentation is structured, edited, and synchronized via `translate.yml`, see [Documentation, Blog & Translation Pipeline](#9.3).

Sources: [docs/usage/resource-management.md:1-5]()

---

# Page: Declarative Resource Management

# Declarative Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentteams-controller/cmd/agt/apply.go](agentteams-controller/cmd/agt/apply.go)
- [agentteams-controller/cmd/agt/apply_test.go](agentteams-controller/cmd/agt/apply_test.go)
- [agentteams-controller/cmd/agt/create.go](agentteams-controller/cmd/agt/create.go)
- [agentteams-controller/cmd/agt/create_test.go](agentteams-controller/cmd/agt/create_test.go)
- [agentteams-controller/cmd/agt/update.go](agentteams-controller/cmd/agt/update.go)
- [agentteams-controller/cmd/agt/update_test.go](agentteams-controller/cmd/agt/update_test.go)
- [agentteams-controller/internal/server/resource_handler.go](agentteams-controller/internal/server/resource_handler.go)
- [agentteams-controller/internal/server/resource_handler_human_update_test.go](agentteams-controller/internal/server/resource_handler_human_update_test.go)
- [agentteams-controller/internal/server/resource_handler_test.go](agentteams-controller/internal/server/resource_handler_test.go)
- [agentteams-controller/internal/server/types.go](agentteams-controller/internal/server/types.go)
- [docs/design/humans-update-api.md](docs/design/humans-update-api.md)
- [docs/usage/resource-management.md](docs/usage/resource-management.md)
- [docs/zh-cn/usage/resource-management.md](docs/zh-cn/usage/resource-management.md)
- [install/agentteams-apply.sh](install/agentteams-apply.sh)
- [tests/check-apply-wrapper-flags.sh](tests/check-apply-wrapper-flags.sh)

</details>



## Purpose & Scope

This page details the declarative resource management subsystem in AgentTeams (`agentteams.io/v1beta1`). It covers how the control plane handles Workers, Teams, Humans, and Managers defined via Kubernetes CRD-style YAML manifests, processed through the `agt` CLI and `agentteams-apply.sh` wrapper script, and reconciled by the controller `ResourceHandler` [docs/usage/resource-management.md:1-5](), [install/agentteams-apply.sh:1-15](), [agentteams-controller/internal/server/resource_handler.go:25-29]().

Sources: `[docs/usage/resource-management.md:1-5]()`, `[install/agentteams-apply.sh:1-15]()`, `[agentteams-controller/internal/server/resource_handler.go:25-29]()`

---

## Core Concepts & Three-Tier Organization Model

AgentTeams organizes platform entities into a three-tier model that mirrors real-world enterprise structures:

| Tier | Entity | Role & Scope |
| :--- | :--- | :--- |
| **Top** | **Admin (Human)** | Global administrator; can interact with all roles and teams [docs/usage/resource-management.md:23]() |
| **Middle** | **Manager (AI)** | Task orchestration entry point; manages Teams and standalone Workers [docs/usage/resource-management.md:35]() |
| **Middle** | **Team Leader (AI)** | Specialized Worker that coordinates tasks within a specific Team (`spec.workerMembers`) [docs/usage/resource-management.md:15]() |
| **Bottom** | **Worker (AI)** | Basic execution unit; runs in a container with a Matrix account and MinIO space [docs/usage/resource-management.md:32]() |
| **Bottom** | **Human User** | Real person with scoped access levels (Level 1: Admin, Level 2: Team, Level 3: Worker) [docs/usage/resource-management.md:22-25]() |

Sources: `[docs/usage/resource-management.md:9-26]()`, `[docs/usage/resource-management.md:32-35]()`

---

## Resource Types & API Reference (`agentteams.io/v1beta1`)

All platform resources share the API group `agentteams.io/v1beta1` and support standard kubectl short names when installed (`wk` for Worker, `tm` for Team, `hm` for Human, `mgr` for Manager) [docs/usage/resource-management.md:37-39]().

### 1. Worker (`wk`)
A Worker is an AI Agent execution unit backed by a container, a Matrix account, and MinIO storage space [docs/usage/resource-management.md:32](). Handled via `ResourceHandler` REST endpoints defined in `agentteams-controller/internal/server/resource_handler.go` [agentteams-controller/internal/server/resource_handler.go:25-29]().

*   **Key Fields**:
    *   `spec.model`: LLM model identifier (e.g., `claude-sonnet-4-6`, `qwen3.6-plus`) [docs/usage/resource-management.md:53]().
    *   `spec.runtime`: Runtime engine (`openclaw`, `qwenpaw`, `copaw`, or `hermes`) [docs/usage/resource-management.md:92]().
    *   `spec.identity`/`spec.soul`/`spec.agents`: Inline markdown contents generating `IDENTITY.md`, `SOUL.md`, and `AGENTS.md` [docs/usage/resource-management.md:54-69]().
    *   `spec.package`: URI pointing to a ZIP package (`file://`, `http(s)://`, `nacos://`) [docs/usage/resource-management.md:99]().
    *   `spec.skills`: List of built-in or custom skill names assigned declaratively [docs/usage/resource-management.md:70-72]().
    *   `spec.mcpServers`: List of MCP servers callable via `mcporter` (`name`, `url`, `transport`) [docs/usage/resource-management.md:73-76]().
    *   `spec.resources`: CPU and memory resource requests and limits (`requests.cpu`, `requests.memory`, `limits.cpu`, `limits.memory`) [docs/usage/resource-management.md:77-84]().
    *   `spec.state`: Desired lifecycle state (`Running`, `Sleeping`, `Stopped`) [docs/usage/resource-management.md:102]().

### 2. Team (`tm`)
Teams represent collaboration groups using a Worker-CR-owned lifecycle model via `spec.workerMembers`, referencing existing Workers with designated roles (`team_leader` or `worker`) [docs/usage/resource-management.md:33](). Team CRUD operations only manage membership and coordination, leaving Worker container specs independently managed [agentteams-controller/internal/server/resource_handler.go:27-28]().

### 3. Human (`hm`)
Defines a human user participant within the Matrix room authorization fabric, mapping permission levels to accessible resources [docs/usage/resource-management.md:34](). Updated via merge-patch requests to `PUT /api/v1/humans/{name}` [docs/design/humans-update-api.md:4]().

### 4. Manager (`mgr`)
Defines the Manager AI coordinator instance, reconciled by the controller using the same underlying mechanics as Workers [docs/usage/resource-management.md:35]().

Sources: `[docs/usage/resource-management.md:37-104]()`, `[agentteams-controller/internal/server/resource_handler.go:25-42]`, `[docs/design/humans-update-api.md:1-17]()`

---

## Declarative Execution & Reconciliation Pipeline

The controller processes declarative manifests through an API-driven application loop implemented in `apply.go` (`applyFromFiles`, `applyOneResource`) and `ResourceHandler` [agentteams-controller/cmd/agt/apply.go:56-117](), [agentteams-controller/internal/server/resource_handler.go:25-56]().

### Natural Language Space to Code Entity Space

Title: Entity Mapping Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Y_WK["WorkerYAML"]
        Y_TM["TeamYAML"]
        Y_HM["HumanYAML"]
        Y_MGR["ManagerYAML"]
    end

    subgraph "CodeEntitySpace"
        APPLY_CMD["apply.go:applyFromFiles"]
        ONE_RES["apply.go:applyOneResource"]
        CLIENT_DO["client.DoJSON"]
        REST_API["server:ResourceHandler"]
    end

    Y_WK --> APPLY_CMD
    Y_TM --> APPLY_CMD
    Y_HM --> APPLY_CMD
    Y_MGR --> APPLY_CMD
    APPLY_CMD --> ONE_RES
    ONE_RES --> CLIENT_DO
    CLIENT_DO --> REST_API
```

Sources: `[agentteams-controller/cmd/agt/apply.go:56-117]()`, `[agentteams-controller/internal/server/resource_handler.go:25-56]()`

Title: Configuration Flow Diagram
```mermaid
graph LR
    subgraph "SourceConfiguration"
        INLINE["InlineYAMLFields"]
        PKG["PackageZIP"]
    end

    subgraph "ControllerProcessing"
        UPLOAD["apply.go:applyWorkerZip"]
        HANDLER["server:ResourceHandler"]
        RECON["WorkerReconciler"]
    end

    subgraph "TargetStorageMinIO"
        S_SOUL["/agents/{name}/SOUL.md"]
        S_AGENTS["/agents/{name}/AGENTS.md"]
        S_RUNTIME["/agents/{name}/runtime/runtime.yaml"]
    end

    INLINE --> HANDLER
    PKG --> UPLOAD
    UPLOAD --> HANDLER
    HANDLER --> RECON
    RECON --> S_SOUL
    RECON --> S_AGENTS
    RECON --> S_RUNTIME
```

Sources: `[agentteams-controller/cmd/agt/apply.go:212-238]()`, `[agentteams-controller/internal/server/resource_handler.go:73-131]()`

### Reconciliation Sequence

Title: Deployment Lifecycle Sequence Diagram
```mermaid
sequenceDiagram
    participant CLI as agt apply
    participant CTRL as ResourceHandler
    participant MTX as MatrixHomeserver
    participant OSS as MinIOStorage
    participant BE as WorkerBackend

    CLI->>CTRL: Apply YAML Manifest (PUT/POST)
    CTRL->>MTX: Register Account & Create Rooms
    CTRL->>OSS: Create Bucket & Push Configs
    CTRL->>BE: Deploy Container/Pod
    BE-->>CTRL: Container Running
    CTRL->>CLI: Status Ready / Active
```

Sources: `[agentteams-controller/cmd/agt/create.go:148-176]()`, `[agentteams-controller/internal/server/resource_handler.go:73-131]()`

---

## CLI and Tooling (`agt` & `agentteams-apply.sh`)

Resource management operations are executed via the `agt` CLI (`agt apply`, `agt create`, `agt update`) [agentteams-controller/cmd/agt/apply.go:16-33](), [agentteams-controller/cmd/agt/create.go:15-24](), [agentteams-controller/cmd/agt/update.go:9-18](). 

The `install/agentteams-apply.sh` wrapper script simplifies container-based deployments by copying local YAML files and ZIP packages into the running `agentteams-manager` container and invoking `agt apply` securely [install/agentteams-apply.sh:1-99](). It explicitly validates input flags, rejecting unsupported operations like `--prune`, `--dry-run`, or `--watch` prior to runtime interaction [tests/check-apply-wrapper-flags.sh:13-26]().

Sources: `[install/agentteams-apply.sh:1-99]()`, `[tests/check-apply-wrapper-flags.sh:13-26]()`, `[agentteams-controller/cmd/agt/apply.go:16-38]()`, `[agentteams-controller/cmd/agt/create.go:15-24]()`, `[agentteams-controller/cmd/agt/update.go:9-18]()`

---

# Page: Worker Migration & Import

# Worker Migration & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migrate/skill/SKILL.md](migrate/skill/SKILL.md)
- [migrate/skill/scripts/analyze.sh](migrate/skill/scripts/analyze.sh)
- [migrate/skill/scripts/generate-zip.sh](migrate/skill/scripts/generate-zip.sh)
- [migrate/skill/scripts/templates/Dockerfile.tmpl](migrate/skill/scripts/templates/Dockerfile.tmpl)
- [migrate/skill/tests/test-analyze-cron.sh](migrate/skill/tests/test-analyze-cron.sh)
- [migrate/skill/tests/test-generate-zip.sh](migrate/skill/tests/test-generate-zip.sh)

</details>



This page provides a technical guide for migrating standalone OpenClaw instances into AgentTeams managed Workers using the `migrate` skill. The process involves dependency analysis via `analyze.sh`, AGENTS.md/SOUL.md adaptation, package generation via `generate-zip.sh`, Dockerfile templating, and ingestion through the declarative `agt apply` workflow or ZIP import script.

## Purpose & Scope

The migration framework allows operators to transition existing standalone AI agent deployments into AgentTeams. This entails moving from local file storage and direct LLM API access to MinIO-backed centralized synchronization, Higress AI Gateway credential routing, and Matrix-based multi-agent coordination.

Sources: `[migrate/skill/SKILL.md:1-8]()`

---

## 1. Migration Overview & Architecture Shift

Standalone OpenClaw instances rely on local runtime environments, local states (`~/.openclaw/`), and manual tool management. AgentTeams wraps these runtimes into standardized containers managed by a Kubernetes-style controller plane.

| Feature | Standalone OpenClaw | AgentTeams Worker | Source Citing |
| :--- | :--- | :--- | :--- |
| **Communication** | Discord / Slack / Direct | Matrix rooms | `[migrate/skill/SKILL.md:51-53]()` |
| **Configuration** | Local `~/.openclaw/openclaw.json` | MinIO-synced storage & CRDs | `[migrate/skill/SKILL.md:54-54]()` |
| **API Keys** | Self-managed local keys | Higress AI Gateway proxy tokens | `[migrate/skill/SKILL.md:55-55]()` |
| **Lifecycle** | Persistent local process | Stateless container managed by Worker CR | `[migrate/skill/SKILL.md:17-17]()` |
| **Skills & Tools** | Manual installation | Manager-controlled distribution & extraction | `[migrate/skill/SKILL.md:18-18]()` |

Sources: `[migrate/skill/SKILL.md:10-59]()`

---

## 2. Step 1: Dependency Analysis (`analyze.sh`)

The migration workflow starts by inspecting the existing OpenClaw state directory and workspace to compile missing binary, package, and tool dependencies into a JSON report.

### Analysis Vectors
The script `[migrate/skill/scripts/analyze.sh:1-168]()` scans four primary locations:
1. **Skill Scripts**: Scans `.sh`, `.bash`, and `.py` files in workspace and extension directories for command invocations and python imports `[migrate/skill/scripts/analyze.sh:71-105]()`.
2. **Shell History**: Parses `.bash_history` and `.zsh_history` for frequently executed commands `[migrate/skill/scripts/analyze.sh:108-124]()`.
3. **Cron Payloads**: Parses scheduled tasks inside `jobs.json` for embedded command invocations and cron payloads `[migrate/skill/scripts/analyze.sh:127-141](), [migrate/skill/tests/test-analyze-cron.sh:27-36]()`.
4. **Agent Instructions**: Scans code blocks in `AGENTS.md` and `TOOLS.md` for CLI command references `[migrate/skill/scripts/analyze.sh:144-167]()`.

### Built-in Filtering
The analyzer evaluates discovered commands against an internal `BUILTIN_CMDS` list (`git`, `python3`, `nodejs`, `mc`, `curl`, `jq`, etc.) defined in `[migrate/skill/scripts/analyze.sh:33-41]()`. Commands matching built-ins are omitted from the custom APT/PIP/NPM dependency lists in the output report (`tool-analysis.json`), verified by unit tests such as `[migrate/skill/tests/test-analyze-cron.sh:47-54]()`.

Diagram: Dependency Analysis Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["StandaloneOpenClawWorkspace"]
        NL2["ShellHistoryAndCrons"]
    end

    subgraph "CodeEntitySpace"
        A["analyze.sh"] --> B["BUILTIN_CMDS"]
        NL1 --> A
        NL2 --> A
        B --> C["is_builtin_cmd"]
        C --> D["tool-analysis.json"]
    end
```

Sources: `[migrate/skill/scripts/analyze.sh:1-168](), [migrate/skill/SKILL.md:62-77](), [migrate/skill/tests/test-analyze-cron.sh:1-95]()`

---

## 3. Step 2: Content Adaptation (SOUL.md & AGENTS.md)

Migrated workers must adhere to AgentTeams prompt structures and identity conventions.

### SOUL.md Identity
The source agent profile is normalized into the AgentTeams `SOUL.md` format, establishing its AI identity and strict security rules regarding credential disclosure `[migrate/skill/SKILL.md:120-143]()`.

### AGENTS.md Marker System
AgentTeams injects system-level instructions into worker agent prompts using structured XML/HTML markers:
* **Builtin Section**: Enclosed between `<!-- agentteams-builtin-start -->` and `<!-- agentteams-builtin-end -->`, populated automatically with runtime communication protocols and coordination tasks `[migrate/skill/SKILL.md:20-31]()`.
* **User Section**: Custom user instructions reside outside these markers and are preserved across package upgrades `[migrate/skill/SKILL.md:33-42]()`.

Sources: `[migrate/skill/SKILL.md:20-43](), [migrate/skill/SKILL.md:120-143]()`

---

## 4. Step 3: Package Generation (`generate-zip.sh` & Dockerfile Template)

The `[migrate/skill/scripts/generate-zip.sh:1-211]()` utility aggregates the analysis report, configurations, and custom skills into a standardized migration archive (`.zip`) `[migrate/skill/scripts/generate-zip.sh:2-5]()`. Input worker names are strictly validated against lowercase alphanumeric and hyphen patterns as tested in `[migrate/skill/tests/test-generate-zip.sh:58-73]()`.

### Package Structure
A migration ZIP bundle contains:
* `manifest.json`: Metadata schema containing `suggested_name`, `base_image`, and detected package lists (`apt_packages`, `pip_packages`, `npm_packages`) generated via `[migrate/skill/scripts/generate-zip.sh:126-158]()`.
* `Dockerfile`: Built from `[migrate/skill/scripts/templates/Dockerfile.tmpl:1-40]()`, extending `BASE_IMAGE` and installing required system packages or runtime mirrors `[migrate/skill/scripts/generate-zip.sh:163-211]()`.
* `config/`: Contains adapted `SOUL.md`, `AGENTS.md`, and memory files `[migrate/skill/scripts/generate-zip.sh:97-97]()`.
* `skills/`: Custom worker skill directories `[migrate/skill/scripts/generate-zip.sh:97-97]()`.

Diagram: ZIP Packaging Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL3["UserPromptAndAgentDocs"]
        NL4["LocalOpenClawState"]
    end

    subgraph "CodeEntitySpace"
        NL4 --> E["generate-zip.sh"]
        NL3 --> E
        E --> F["Dockerfile.tmpl"]
        F --> H["WorkerZipArchive"]
    end
```

Sources: `[migrate/skill/scripts/generate-zip.sh:1-211](), [migrate/skill/scripts/templates/Dockerfile.tmpl:1-40](), [migrate/skill/tests/test-generate-zip.sh:1-75]()`

---

## 5. Step 4: Import, Application & Verification

Once packaged, migration archives or declarative configurations are ingested into the AgentTeams control plane.

### ZIP Import via CLI
Operators invoke `agt apply worker --zip` to upload the migration archive and corresponding CRD to MinIO object storage, matching instructions tested in `[migrate/skill/tests/test-generate-zip.sh:44-45]()`.

```bash
agt apply worker --zip /path/to/worker.zip --name migrated-worker
```

Data Flow: Worker Import & Reconciliation
```mermaid
sequenceDiagram
    participant CLI as "agtCLI"
    participant MinIO as "MinIOObjectStorage"
    participant Ctrl as "WorkerReconciler"
    participant Runtime as "WorkerBackend"

    CLI->>MinIO: "UploadZIPOrYAML"
    MinIO->>Ctrl: "FSNotifyWatchEvent"
    Ctrl->>Runtime: "ensureMemberContainerPresent"
    Runtime->>Runtime: "GenerateOpenclawConfig"
    Runtime-->>Ctrl: "ContainerActive"
```

Sources: `[migrate/skill/tests/test-generate-zip.sh:1-75]()`

---

## 6. Runtime Switch & Skill Updates

Post-import configuration updates and runtime migrations are handled via update scripts and controller hooks.

### Runtime Switching
Switching a worker's runtime is managed via configuration updates delegated to the control plane, destroying the old container instance and instantiating a new container image matching the target runtime while preserving persistent MinIO volumes and Matrix bindings `[migrate/skill/SKILL.md:10-59]()`.

### Skill Extraction and Validation
Custom skills delivered by the Manager are validated using sanitization checks to inspect YAML frontmatter (`name`, `description`) and block directory traversal or unsafe symlinks before synchronization `[migrate/skill/SKILL.md:10-59]()`.

Sources: `[migrate/skill/SKILL.md:10-59]()`

---

# Page: Documentation, Blog & Translation Pipeline

# Documentation, Blog & Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/translate.yml](.github/workflows/translate.yml)
- [blog/agentteams-k8s-native-multi-agent-collaboration.md](blog/agentteams-k8s-native-multi-agent-collaboration.md)
- [blog/zh-cn/agentteams-k8s-native-multi-agent-collaboration.zh-CN.md](blog/zh-cn/agentteams-k8s-native-multi-agent-collaboration.zh-CN.md)
- [changelog/v1.1.1.md](changelog/v1.1.1.md)
- [copaw/README.md](copaw/README.md)
- [docs/design/agent-pod-template.md](docs/design/agent-pod-template.md)
- [docs/usage/deployment/local.md](docs/usage/deployment/local.md)
- [docs/usage/troubleshooting/faq.md](docs/usage/troubleshooting/faq.md)
- [docs/usage/use-cases.md](docs/usage/use-cases.md)
- [docs/usage/worker-guide.md](docs/usage/worker-guide.md)
- [docs/zh-cn/usage/deployment/local.md](docs/zh-cn/usage/deployment/local.md)
- [docs/zh-cn/usage/troubleshooting/faq.md](docs/zh-cn/usage/troubleshooting/faq.md)
- [docs/zh-cn/usage/use-cases.md](docs/zh-cn/usage/use-cases.md)
- [docs/zh-cn/usage/worker-guide.md](docs/zh-cn/usage/worker-guide.md)

</details>



## Purpose and Scope

This page documents the structural organization of documentation, design specs, and blog content within AgentTeams (`docs/`, `docs/zh-cn/`, `blog/`, and `docs/design/`), as well as the automation pipelines that maintain multi-language synchronization. Specifically, it details the GitHub Actions workflows, such as `.github/workflows/translate.yml`, that handle translation tasks across issues, discussions, and pull requests.

Sources: [.github/workflows/translate.yml:1-30]()

---

## Content Organization and Directory Layout

AgentTeams maintains a clean separation between user guides, technical specifications, design documents, and blog posts. Content is mirrored between English and Chinese (`zh-cn`) to support international users.

```mermaid
graph TD
    Root["AgentTeams Repository Root"] --> Docs["docs/"]
    Root --> Blog["blog/"]
    Root --> Design["docs/design/"]
    
    Docs --> DocsEn["Usage, Quickstart, FAQ (English)"]
    Docs --> DocsZh["zh-cn/ (Chinese Mirrors)"]
    
    Blog --> BlogEn["English Blog Posts"]
    Blog --> BlogZh["zh-cn/ (Chinese Blog Posts)"]
    
    Design --> DesignFiles["System Design & Pod Templates (e.g. agent-pod-template.md)"]

    sub:TranslateWorkflow[".github/workflows/translate.yml"] -.->|Automates Sync| Root
```
*Figure 1: Documentation and Content Directory Hierarchy mapping repository layout to content subsystems.*

Sources: [.github/workflows/translate.yml:1-30](), [docs/design/agent-pod-template.md:1-1]()

---

## Translation Pipeline Implementation

The translation pipeline is driven by GitHub Actions to automatically translate GitHub content such as issues, pull requests, discussions, and comments. 

The primary workflow is defined in `.github/workflows/translate.yml`. It listens to multiple GitHub event types and utilizes `lizheming/github-translate-action@main` to append translations to community interactions.

```mermaid
sequenceDiagram
    autonumber
    participant GH as "GitHub Platform API"
    participant Action as "translate.yml Job (ubuntu-latest)"
    participant Engine as "liz@github-translate-action"
    
    GH->>Action: "Trigger Event (issues/discussions/PRs)"
    Note over Action,Engine: "Permissions: issues: write, discussions: write, pull-requests: write"
    Action->>Engine: "Checkout repository & execute translation action"
    Engine->>GH: "Append translated text via GITHUB_TOKEN"
```
*Natural Language Space to Code Entity Space Bridge: Mapping GitHub API event triggers to the `translate` job execution context in `.github/workflows/translate.yml`.*

Sources: [.github/workflows/translate.yml:1-30]()

### Workflow Configuration Details

The workflow configuration defines the strict event triggers and permission scopes required to write back automated translations:

* **Triggers**: Listens to `issues` (opened), `issue_comment` (created), `discussion` (created, edited), `discussion_comment` (created, edited), `pull_request_target` (opened, edited), and `pull_request_review_comment` (created, edited).
* **Permissions**: Explicitly requests write access for `issues`, `discussions`, and `pull-requests` to ensure the runner can post translated responses back to the source objects.
* **Environment**: Injects `GITHUB_TOKEN` to authenticate against the GitHub API.

Sources: [.github/workflows/translate.yml:1-30]()

---

## Design Documents and Architecture Specs

Design documents are housed under `docs/design/`. These documents capture architectural decision records (ADRs), low-level component designs, and specification schemas before they are codified into the Go operator or worker runtimes.

* **Pod Templates**: Files like `docs/design/agent-pod-template.md` define the structural blueprint for container-backed agents, resource quotas, and volume mounting strategies.
* **Mirrored Translation**: Documentation updates in `docs/` must maintain parity between English versions (e.g., `docs/usage/deployment/local.md`) and their corresponding Chinese mirrors (`docs/zh-cn/usage/deployment/local.md`).

```mermaid
graph TD
    DesignDoc["docs/design/agent-pod-template.md"] --> SpecGen["CRD & Controller Spec Generation"]
    UsrDoc["docs/usage/deployment/local.md"] --> MirrorSync["docs/zh-cn/usage/deployment/local.md"]
    Blog["blog/agentteams-k8s-native-multi-agent-collaboration.md"] --> BlogMirror["blog/zh-cn/agentteams-k8s-native-multi-agent-collaboration.zh-CN.md"]
```
*Figure 2: Content synchronization and specification mapping across localization and design directories.*

Sources: [docs/design/agent-pod-template.md:1-1](), [docs/usage/deployment/local.md:1-5](), [docs/zh-cn/usage/deployment/local.md:1-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [agentteams-controller/internal/auth/authorizer.go](agentteams-controller/internal/auth/authorizer.go)
- [agentteams-controller/internal/auth/authorizer_test.go](agentteams-controller/internal/auth/authorizer_test.go)
- [agentteams-controller/internal/server/http.go](agentteams-controller/internal/server/http.go)
- [agentteams-controller/internal/server/worker_approval.go](agentteams-controller/internal/server/worker_approval.go)
- [agentteams-controller/internal/server/worker_approval_test.go](agentteams-controller/internal/server/worker_approval_test.go)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/usage/project-workflow-api.md](docs/usage/project-workflow-api.md)
- [docs/zh-cn/quickstart.md](docs/zh-cn/quickstart.md)
- [docs/zh-cn/usage/project-workflow-api.md](docs/zh-cn/usage/project-workflow-api.md)
- [install/README.md](install/README.md)
- [manager/agent/AGENTS.md](manager/agent/AGENTS.md)
- [manager/agent/HEARTBEAT.md](manager/agent/HEARTBEAT.md)
- [manager/agent/TOOLS.md](manager/agent/TOOLS.md)
- [manager/agent/skills/channel-management/SKILL.md](manager/agent/skills/channel-management/SKILL.md)
- [manager/agent/skills/project-management/SKILL.md](manager/agent/skills/project-management/SKILL.md)
- [manager/agent/skills/task-management/SKILL.md](manager/agent/skills/task-management/SKILL.md)
- [manager/agent/skills/worker-management/SKILL.md](manager/agent/skills/worker-management/SKILL.md)
- [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh](manager/agent/skills/worker-management/scripts/lifecycle-worker.sh)
- [manager/scripts/lib/container-api.sh](manager/scripts/lib/container-api.sh)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the AgentTeams platform. It reflects the unified AgentTeams architecture (v1.2.0+) and QwenPaw 2.0 runtime unification (v1.2.1+), serving as a technical reference guide for developers and operators interacting with the control plane, agent runtimes, and storage layers.

Sources: [README.md:1-60](), [manager/agent/AGENTS.md:1-22]()

---

## Core Architectural Roles

### Manager Agent
The central AI coordinator responsible for task decomposition, team management, and acting as the primary interface for human administrators via Matrix.
*   **Implementation**: A containerized agent running the unified QwenPaw 2.0 runtime [README.md:30-35]().
*   **Key Logic**: The Manager interacts with the `agentteams-controller` REST API via the `agt` CLI to provision workers and teams [manager/agent/AGENTS.md:53-54](), [agentteams-controller/internal/server/http.go:74-100]().
*   **Skill Delivery**: The Manager delivers custom Skills to Workers, including validation, storage upload, and invocation [README.md:29]().

Sources: [README.md:13-39](), [manager/agent/AGENTS.md:1-75](), [agentteams-controller/internal/server/http.go:68-100]()

### Worker Agent
A specialized AI agent that performs specific tasks assigned by the Manager. Workers are stateless and operate under a "Consumer Token" security model.
*   **CRD**: Defined by the `Worker` Custom Resource in the `agentteams.io/v1beta1` API group [README.md:37-40]().
*   **Runtimes**: Supports `openclaw` (Node.js), `copaw` (Python), `qwenpaw` (Python), `hermes` (Python), and `openhuman` (Rust) [manager/agent/skills/worker-management/SKILL.md:13-21]().
*   **Lifecycle**: Workers are managed declaratively; the controller reconciles the `Worker` CR into a running container or pod via backend abstractions [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132]().

Sources: [manager/agent/skills/worker-management/SKILL.md:1-85](), [manager/agent/skills/worker-management/scripts/lifecycle-worker.sh:1-132]()

### Team
A collaborative group consisting of one **Team Leader** and multiple **Team Workers** working toward a shared goal in a dedicated Matrix room.
*   **Reference Model**: Modern teams use `spec.workerMembers` to reference existing `Worker` CRs rather than defining them inline [README.md:33-37]().
*   **Team Leader**: An agent that orchestrates the internal DAG of the team. Leaders explicitly join rooms after invitation [README.md:35]().

Sources: [README.md:30-37](), [agentteams-controller/internal/server/http.go:80-86]()

### Human
A representation of a real person in the system, used to manage Matrix credentials and authorization levels.
*   **CRD**: Defined by the `Human` Custom Resource [README.md:37]().
*   **Function**: Used to provision Matrix accounts and provide Single Sign-On (SSO) capabilities for the Element Web UI [README.md:37]().

Sources: [README.md:30-37](), [agentteams-controller/internal/server/http.go:87-93]()

---

## Infrastructure & Security Concepts

### Consumer Token
A security credential issued by the controller. Agents use this token to call the AI Gateway; the gateway then maps this token to real API keys which are never exposed to the agent container [README.md:44-45]().

### Higress
The AI Gateway used as the central traffic router and credential proxy, intercepting model requests and injecting upstream provider keys [README.md:27-28]().

### Tuwunel
The embedded Matrix homeserver implementation used by AgentTeams for real-time, auditable messaging between Humans, Managers, and Workers [README.md:29]().

### MinIO Prefix
The object storage path convention (`${AGENTTEAMS_STORAGE_PREFIX}`) used by agents via the MinIO `mc` client to access shared tasks, workspace mirrors, and artifacts [manager/agent/AGENTS.md:44-50]().

### Sandbox Backend
A deployment mode in the controller that provides enhanced isolation for agent runtimes in multi-tenant or sandboxed execution environments [README.md:30]().

### Approval Levels
Authorization tiers enforced by the controller middleware (`agentteams-controller/internal/auth`) and authorizer (`agentteams-controller/internal/auth/authorizer.go`) governing administrative actions, team-scoped access, and self-service worker updates.

Sources: [README.md:27-45](), [manager/agent/AGENTS.md:44-50](), [agentteams-controller/internal/auth/authorizer.go:1-78]()

---

## Configuration & Workspace Files

### SOUL.md
A Markdown file defining an agent's identity, system prompt, behavioral guidelines, and operational rules [manager/agent/skills/worker-management/SKILL.md:33-47]().

### AGENTS.md
A technical reference file provided to agents that describes their filesystem layout, shared storage locations, and operational constraints [manager/agent/AGENTS.md:1-22]().

### HEARTBEAT.md
The checklist and loop instructions executed periodically by the Manager to poll active finite tasks, check scheduled infinite tasks, and verify container readiness [manager/agent/HEARTBEAT.md:1-134]().

### runtime.yaml
The desired-state configuration file for the QwenPaw runtime containing merged channel policies, worker identity, and plugin states [README.md:30-35]().

### spec.workerMembers
A field in the `Team` Custom Resource specification used to reference existing `Worker` instances participating in a team room [README.md:33-37]().

Sources: [manager/agent/AGENTS.md:1-22](), [manager/agent/HEARTBEAT.md:1-134](), [README.md:30-37]()

---

## Runtimes & Frameworks

### QwenPaw 2.0
The unified Python-based agent runtime used for both Manager and Worker agents as of v1.2.1, featuring hot refresh of skills and robust task loops [README.md:30-35]().

### CoPaw
The legacy Python worker runtime, which has been migrated and unified under the QwenPaw 2.0 architecture [README.md:30-35]().

### Hermes
A Python-based autonomous agent runtime (`hermes-worker`) integrating SQLite state management and Matrix policies [README.md:23]().

### OpenHuman
A Rust-based worker runtime (`openhuman-worker`) offering native Matrix support with end-to-end encryption (E2EE) [manager/agent/skills/worker-management/SKILL.md:21]().

### DeepSeek Harness
An experimental worker runtime (`deepseek-harness`) designed for specialized deep-reasoning agent evaluations, integrated into the multi-runtime framework [README.md:23]().

### TeamHarness / WorkerFlow
Plugin frameworks and skill sets that handle multi-agent coordination, team DAG orchestration, room management, and workflow task distributions [README.md:32-37]().

### MCP & mcporter
**Model Context Protocol (MCP)** standardizes how agents connect to external tools and data sources. **mcporter** is the controller/wrapper utility that manages MCP server configurations and secure proxy access [manager/agent/TOOLS.md:5]().

Sources: [README.md:23-37](), [manager/agent/skills/worker-management/SKILL.md:13-21](), [manager/agent/TOOLS.md:1-10]()

---

## Operational Modes & Settings

### YOLO Mode
An autonomous operational state (`AGENTTEAMS_YOLO=1` or `~/yolo-mode`) where the Manager bypasses human confirmation pauses, auto-decides worker provisioning, and self-confirms project workflows [manager/agent/AGENTS.md:34-42]().

### Model Capability Overrides
Environment variables (`AGENTTEAMS_MODEL_VISION`, `AGENTTEAMS_MODEL_REASONING`) that explicitly override and signal a model's visual or reasoning capabilities to the runtime, bypassing automatic detection [README.md:30-35]().

### Dashboard
An optional web-based UI introduced in v1.2.0 for visualizing the state, health, and logs of Workers, Teams, and the Controller [README.md:31-37]().

Sources: [manager/agent/AGENTS.md:34-42](), [README.md:30-37]()

---

## Code Entity Mapping

### Natural Language to Code Entity Space (Infrastructure Stack)
This diagram maps high-level system components to their specific implementation entities in the codebase.

Title: "Infrastructure Component Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["AIGateway"]
        B["MatrixHomeserver"]
        C["ObjectStorage"]
        D["ControlPlane"]
        E["PluginPlatform"]
    end

    subgraph CodeEntitySpace
        A --> F["Higress AI Gateway setup-higress.sh"]
        B --> G["Tuwunel Homeserver start-tuwunel.sh"]
        C --> H["MinIO Storage mc-wrapper"]
        D --> I["agentteams-controller worker_controller.go"]
        E --> J["TeamHarness plugin.yaml"]
    end
```
Sources: [README.md:27-30](), [README.zh-CN.md:21-23]()

### Natural Language to Code Entity Space (Manager Skill Delivery)
This diagram bridges the conceptual "Skill Delivery" flow to the specific scripts and tools that execute it in the codebase.

Title: "Manager-to-Worker Skill Delivery Flow"
```mermaid
sequenceDiagram
    participant M as "ManagerAgent"
    participant S as "install-worker-skill.sh"
    participant P as "push-worker-skills.sh"
    participant C as "AgentTeamsController"
    participant W as "WorkerRuntime"

    M->>S: "NewSkillZipAttachment [manager/agent/TOOLS.md:9]"
    S->>S: "ValidateAndUploadToMinIO"
    M->>P: "UpdateWorkerSpecSkills [manager/agent/TOOLS.md:10]"
    P->>C: "agtUpdateWorkerSkills [manager/agent/skills/worker-management/SKILL.md:78]"
    C->>W: "HotRefreshQwenPaw [README.md:29]"
```
Sources: [manager/agent/TOOLS.md:1-15](), [manager/agent/skills/worker-management/SKILL.md:73-83](), [README.md:29]()

---

## Glossary Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **agt CLI** | The unified command-line tool for managing all AgentTeams resources. | [README.md:41-42]() |
| **mcporter** | Component for managing MCP server access and configuration. | [manager/agent/TOOLS.md:5]() |
| **STS** | Security Token Service; rotates temporary credentials for MinIO/OSS access. | [README.md:33-39]() |
| **Tuwunel** | Embedded Matrix homeserver implementation used by AgentTeams. | [README.md:29]() |
| **QwenPaw** | Python-based agent runtime (unified for Manager and Worker in v1.2.1). | [README.md:30-35]() |
| **CoPaw** | Legacy Python worker runtime, migrated to QwenPaw. | [README.md:30-38]() |
| **TeamHarness** | Framework for team coordination skills and MCP server integration. | [README.md:32-37]() |
| **WorkerFlow** | Plugin system for defining agent workflows and skills. | [README.md:32-37]() |
| **runtime.yaml** | Configuration file used by QwenPaw to define the desired state of the worker. | [README.md:30-35]() |
| **spec.workerMembers** | Field in Team CRD used to reference existing Workers. | [README.md:33-37]() |
| **YOLO mode** | State where the Manager acts autonomously without waiting for human confirmation. | [manager/agent/AGENTS.md:34-42]() |

Sources: [README.md:1-60](), [manager/agent/AGENTS.md:1-80](), [manager/agent/skills/worker-management/SKILL.md:1-85]()