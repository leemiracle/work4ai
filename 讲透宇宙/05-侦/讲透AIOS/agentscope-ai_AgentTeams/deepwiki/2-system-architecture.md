<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 2 System Architecture · fetched 2026-11-16 -->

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

