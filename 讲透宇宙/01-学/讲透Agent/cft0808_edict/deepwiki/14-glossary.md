<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [edict/backend/app/models/task.py](edict/backend/app/models/task.py)
- [edict/backend/app/services/event_bus.py](edict/backend/app/services/event_bus.py)
- [edict/backend/app/services/task_service.py](edict/backend/app/services/task_service.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)

</details>



This page provides a comprehensive reference for the technical terms, imperial metaphors, and system-specific jargon used within the Edict codebase. It serves as an onboarding guide for engineers to map the "Natural Language Space" (Imperial Bureaucracy) to the "Code Entity Space" (Python classes, JSON schemas, and API routes).

## 1. Core Metaphor: The Three Departments & Six Ministries

Edict uses an organizational structure modeled after the Tang Dynasty (618–907 AD) to enforce separation of powers and quality control in AI multi-agent collaboration [README.md:69-73]().

### The Decision-Making Core (Three Departments)
| Term | Chinese | Code Identity | Primary Responsibility |
|:---|:---|:---|:---|
| **Zhongshu** | 中书省 | `zhongshu` | **Planning:** Receives imperial decrees, drafts execution plans, and manages the task lifecycle [agents/zhongshu/SOUL.md:1-3](). |
| **Menxia** | 门下省 | `menxia` | **Review:** Acts as a quality gate. Audits plans for feasibility and risk; possesses veto power ("Fengbo") [agents/menxia/SOUL.md:1-9](). |
| **Shangshu** | 尚书省 | `shangshu` | **Dispatch:** Coordination hub. Routes approved plans to specific execution ministries [agents/shangshu/SOUL.md:1-3](). |

### The Execution Layer (Six Ministries)
The execution agents are collectively referred to as the **Six Ministries (六部)**. They are called as `subagents` by Shangshu [agents/shangshu/SOUL.md:26-33]().

| Ministry | Role | Code Identity | Functional Domain |
|:---|:---|:---|:---|
| **Gongbu** | 工部 | `gongbu` | Engineering, architecture, and code development [agents/shangshu/SOUL.md:19](). |
| **Bingbu** | 兵部 | `bingbu` | Infrastructure, deployment, and security [agents/shangshu/SOUL.md:20](). |
| **Hubu** | 户部 | `hubu` | Finance, data analysis, and cost reporting [agents/shangshu/SOUL.md:21](). |
| **Libu** | 礼部 | `libu` | Documentation, UI, and external communication [agents/shangshu/SOUL.md:22](). |
| **Xingbu** | 刑部 | `xingbu` | Compliance, testing, and auditing [agents/shangshu/SOUL.md:23](). |
| **Libu_HR** | 吏部 | `libu_hr` | Agent management and personnel training [agents/shangshu/SOUL.md:24](). |

### System Diagram: Metaphor to Code Mapping
The following diagram illustrates how the imperial roles map to specific system components and files.

**Metaphor to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Imperial)"
        Emp["皇上 (Emperor/User)"]
        TZ["太子 (Crown Prince)"]
        ZS["中书省 (Planning)"]
        MX["门下省 (Review)"]
        SS["尚书省 (Dispatch)"]
        LB["六部 (Execution)"]
    end

    subgraph "Code Entity Space (System)"
        CLI["kanban_update.py"]
        API["/api/tasks (server.py)"]
        SOUL_TZ["agents/taizi/SOUL.md"]
        SOUL_ZS["agents/zhongshu/SOUL.md"]
        SOUL_MX["agents/menxia/SOUL.md"]
        SOUL_SS["agents/shangshu/SOUL.md"]
        JSON["tasks_source.json"]
    end

    Emp -- "Sends Command" --> SOUL_TZ
    TZ -- "Creates Task" --> CLI
    CLI -- "Persists" --> JSON
    SOUL_ZS -- "Drafts Plan" --> CLI
    SOUL_MX -- "Veto/Approve" --> CLI
    SOUL_SS -- "Route Task" --> LB
    JSON -- "Reads" --> API
```
**Sources:** [README.md:71-73](), [agents/zhongshu/SOUL.md:1-3](), [agents/menxia/SOUL.md:1-9](), [agents/shangshu/SOUL.md:1-3](), [scripts/kanban_update.py:1-31]().

---

## 2. Technical Subsystems & Terms

### Junjichu (军机处)
The **Grand Council** or **Command Center**. Technically refers to the Dashboard system (both the React frontend and the legacy `dashboard.html`) used to monitor all agent activities [dashboard/dashboard.html:6](), [README.md:123]().

### Edict (旨意)
A high-level command or task. In the system, an Edict is represented as a `Task` object.
* **Legacy Mode:** Stored in `data/tasks_source.json` [scripts/kanban_update.py:5]().
* **v2 Mode:** Stored in the `tasks` table in PostgreSQL [edict/backend/app/models/task.py:89]().

### Memorial (奏折)
An archived record of a completed task, including its full timeline and final output [README.md:145-148]().

### Fengbo (封驳)
The act of the **Menxia (Review)** agent rejecting a plan drafted by **Zhongshu (Planning)**. This triggers a mandatory rework loop [agents/menxia/SOUL.md:59-64](). The system enforces a maximum of 3 rounds of `Fengbo` before mandatory approval to prevent infinite loops [agents/zhongshu/SOUL.md:151-152]().

### Heartbeat (心跳)
A real-time status indicator on the dashboard.
* **Active (🟢):** Task updated within the last 5 minutes.
* **Stalled (🟡):** No update for 5-15 minutes.
* **Alarm (🔴):** No update for >15 minutes [README.md:131]().

---

## 3. State Machine Terminology

The task state machine is the "single source of truth" for the system's workflow. It is defined in `edict/backend/app/models/task.py` and parsed dynamically by utility scripts [scripts/kanban_update.py:48-73]().

| State | Internal Name | Meaning |
|:---|:---|:---|
| **Taizi** | `TaskState.Taizi` | Initial triage by the Crown Prince agent [edict/backend/app/models/task.py:18](). |
| **Zhongshu** | `TaskState.Zhongshu` | Planning phase; drafting sub-tasks [edict/backend/app/models/task.py:19](). |
| **Menxia** | `TaskState.Menxia` | Review phase; waiting for veto or approval [edict/backend/app/models/task.py:20](). |
| **Assigned** | `TaskState.Assigned` | Plan approved; handed to Shangshu for routing [edict/backend/app/models/task.py:21](). |
| **Doing** | `TaskState.Doing` | Currently being executed by one of the Six Ministries [edict/backend/app/models/task.py:23](). |
| **Review** | `TaskState.Review` | Post-execution check by Shangshu [edict/backend/app/models/task.py:24](). |
| **Done** | `TaskState.Done` | Terminal state: Task completed successfully [edict/backend/app/models/task.py:25](). |
| **Blocked** | `TaskState.Blocked` | Task halted due to external dependencies or errors [edict/backend/app/models/task.py:26](). |

### Task Lifecycle Flow
The following diagram shows the technical state transitions enforced by the `TaskService`.

**Task State Transition Logic**
```mermaid
stateDiagram-v2
    [*] --> Taizi: Create Task
    Taizi --> Zhongshu: Triage Done
    Zhongshu --> Menxia: Plan Submitted
    Menxia --> Zhongshu: Fengbo (Veto)
    Menxia --> Assigned: Zhun-zou (Approve)
    Assigned --> Doing: Dispatch
    Doing --> Review: Work Finished
    Review --> Done: Final Audit OK
    Review --> Menxia: Reject Execution
    Doing --> Blocked: Dependency Error
    Blocked --> Zhongshu: Re-plan
    Done --> [*]
```
**Sources:** [edict/backend/app/models/task.py:34-54](), [edict/backend/app/services/task_service.py:108-131]().

---

## 4. Codebase Components

### `kanban_update.py`
The primary CLI tool used by agents to interact with the task database. It handles `create`, `state`, `flow`, `progress`, and `todo` updates [scripts/kanban_update.py:12-31](). It also implements **Permission Policies** to ensure execution agents (like `hubu`) cannot create tasks or veto plans [scripts/kanban_update.py:162-174]().

### `server.py`
The backend for the Junjichu Dashboard. It provides REST endpoints like `/api/live-status` and `/api/set-model` [dashboard/server.py:6-13](). It uses **Atomic JSON Updates** to prevent race conditions when multiple agents write to the same file [dashboard/server.py:163-172]().

### `EventBus` (v2)
A Redis-based messaging system that replaces the legacy polling-based architecture. It uses **Redis Streams** for reliable delivery [edict/backend/app/services/event_bus.py:1-7]().
* **Topics:** Standardized channels such as `task.created`, `task.dispatch`, and `agent.heartbeat` [edict/backend/app/services/event_bus.py:22-37]().

### `SOUL.md`
The "personality" and protocol file for each agent. It defines the agent's role, core workflow, and specific CLI commands they are expected to run [agents/zhongshu/SOUL.md:1-7]().

---

## 5. Summary Table: File to Function

| File Path | Functional Role |
|:---|:---|
| `dashboard/server.py` | API provider for the monitoring dashboard [dashboard/server.py:1-13](). |
| `scripts/kanban_update.py` | CLI for task state management and audit logging [scripts/kanban_update.py:1-31](). |
| `edict/backend/app/models/task.py` | SQLAlchemy model and state transition definitions [edict/backend/app/models/task.py:1-30](). |
| `edict/backend/app/services/event_bus.py` | Redis Stream event publishing and consumption [edict/backend/app/services/event_bus.py:43-81](). |
| `agents/*/SOUL.md` | Agent behavior, prompt engineering, and operational rules [agents/zhongshu/SOUL.md:1-7](). |

**Sources:** [dashboard/server.py:1-13](), [scripts/kanban_update.py:1-31](), [edict/backend/app/models/task.py:1-30](), [edict/backend/app/services/event_bus.py:43-81](), [agents/zhongshu/SOUL.md:1-7]().