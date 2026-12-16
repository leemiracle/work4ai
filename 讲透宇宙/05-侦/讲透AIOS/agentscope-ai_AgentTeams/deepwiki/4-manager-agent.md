<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 4 Manager Agent · fetched 2026-11-16 -->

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

