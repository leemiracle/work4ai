<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 10 Glossary · fetched 2026-11-16 -->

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