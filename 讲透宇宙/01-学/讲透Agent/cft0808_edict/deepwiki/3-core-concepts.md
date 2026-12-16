<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)
- [scripts/kanban_update.py](scripts/kanban_update.py)

</details>



## Purpose and Scope

This document covers the foundational concepts that underpin the Edict system architecture. It introduces the Three Departments & Six Ministries organizational metaphor, the task lifecycle state machine, and agent communication patterns. This page provides an overview of these concepts; for detailed implementation specifics, see:

- [Three Departments & Six Ministries Architecture](#3.1) — detailed agent roles, personalities, and workflow protocols
- [Task Lifecycle and State Machine](#3.2) — complete state transition rules and validation logic
- [Agent Permission Matrix](#3.3) — communication restrictions and enforcement mechanisms

For installation and deployment procedures, see [Installation and Deployment](#11). For dashboard usage and monitoring, see [Dashboard System (军机处看板)](#4).

---

## The Three Departments & Six Ministries Metaphor

The Edict system models its multi-agent orchestration after the "Three Departments and Six Ministries" (三省六部) bureaucratic structure used in imperial China for over 1,400 years. This is not merely a metaphorical naming convention — the system enforces the same separation of powers, mandatory review gates, and hierarchical communication protocols that characterized the historical institution.

### Architectural Mapping to Code Entities

The following diagram maps the conceptual bureaucratic hierarchy to concrete code entities in the Edict codebase:

**Diagram: Three Departments & Six Ministries → Code Entity Mapping**

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["👑 Emperor/User"]
        CHANNELS["Feishu/Telegram/Signal<br/>Message Channels"]
        DASHBOARD["dashboard/server.py<br/>Port 7891"]
    end
    
    subgraph "Triage Layer"
        TAIZI["太子 Crown Prince<br/>Agent ID: taizi<br/>agents/taizi/SOUL.md<br/>~/.openclaw/workspace-taizi"]
    end
    
    subgraph "Three Departments (三省)"
        ZHONGSHU["中书省 Planning<br/>Agent ID: zhongshu<br/>agents/zhongshu/SOUL.md<br/>State: Zhongshu"]
        MENXIA["门下省 Review<br/>Agent ID: menxia<br/>agents/menxia/SOUL.md<br/>State: Menxia<br/>Veto Power: 封驳"]
        SHANGSHU["尚书省 Dispatch<br/>Agent ID: shangshu<br/>agents/shangshu/SOUL.md<br/>State: Assigned"]
    end
    
    subgraph "Six Ministries (六部) + Extensions"
        HUBU["户部 Finance<br/>Agent ID: hubu<br/>agents/hubu/SOUL.md"]
        LIBU["礼部 Documentation<br/>Agent ID: libu<br/>agents/libu/SOUL.md"]
        BINGBU["兵部 Engineering<br/>Agent ID: bingbu<br/>agents/bingbu/SOUL.md"]
        XINGBU["刑部 Compliance<br/>Agent ID: xingbu<br/>agents/xingbu/SOUL.md"]
        GONGBU["工部 Infrastructure<br/>Agent ID: gongbu<br/>agents/gongbu/SOUL.md"]
        LIBU_HR["吏部 HR<br/>Agent ID: libu_hr<br/>agents/libu_hr/SOUL.md"]
        ZAOCHAO["早朝官 Briefing<br/>Agent ID: zaochao<br/>agents/zaochao/SOUL.md"]
    end
    
    subgraph "State Management"
        KANBAN["scripts/kanban_update.py<br/>CLI Interface<br/>STATE_TRANSITIONS"]
        TASKS["data/tasks_source.json<br/>Single Source of Truth"]
    end
    
    subgraph "OpenClaw Runtime"
        GATEWAY["OpenClaw Gateway<br/>openclaw.json<br/>Permission Matrix"]
    end
    
    USER --> CHANNELS
    USER --> DASHBOARD
    CHANNELS --> GATEWAY
    GATEWAY --> TAIZI
    TAIZI --> ZHONGSHU
    ZHONGSHU --> MENXIA
    MENXIA --> SHANGSHU
    SHANGSHU --> HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR
    DASHBOARD --> KANBAN
    TAIZI & ZHONGSHU & MENXIA & SHANGSHU & HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR --> KANBAN
    KANBAN --> TASKS
    GATEWAY -.->|"Enforces"| TASKS
```

**Sources:** [README.md:114-121](), [README_EN.md:61-77](), [agents/zhongshu/SOUL.md:1-22](), [agents/menxia/SOUL.md:1-11](), [agents/shangshu/SOUL.md:1-6](), [scripts/kanban_update.py:32-38]()

### The 12 Agents and Their Code Locations

The system consists of 12 specialized AI agents, each with a distinct role and personality defined in `SOUL.md` files. Each agent operates in an isolated workspace.

| Conceptual Role | Agent ID | SOUL.md Location | Workspace Path | Primary Responsibility |
|---|---|---|---|---|
| 太子 Crown Prince | `taizi` | `agents/taizi/SOUL.md` | `~/.openclaw/workspace-taizi` | Message triage, intent detection |
| 中书省 Planning | `zhongshu` | `agents/zhongshu/SOUL.md` | `~/.openclaw/workspace-zhongshu` | Task planning, decomposition |
| 门下省 Review | `menxia` | `agents/menxia/SOUL.md` | `~/.openclaw/workspace-menxia` | Quality review, veto power |
| 尚书省 Dispatch | `shangshu` | `agents/shangshu/SOUL.md` | `~/.openclaw/workspace-shangshu` | Task dispatch, coordination |
| 户部 Finance | `hubu` | `agents/hubu/SOUL.md` | `~/.openclaw/workspace-hubu` | Data analysis, cost tracking |
| 礼部 Documentation | `libu` | `agents/libu/SOUL.md` | `~/.openclaw/workspace-libu` | UI/UX, Documentation |
| 兵部 Engineering | `bingbu` | `agents/bingbu/SOUL.md` | `~/.openclaw/workspace-bingbu` | Infrastructure, Security |
| 刑部 Compliance | `xingbu` | `agents/xingbu/SOUL.md` | `~/.openclaw/workspace-xingbu` | Testing, Compliance |
| 工部 Infrastructure | `gongbu` | `agents/gongbu/SOUL.md` | `~/.openclaw/workspace-gongbu` | Code development, Architecture |
| 吏部 HR | `libu_hr` | `agents/libu_hr/SOUL.md` | `~/.openclaw/workspace-libu_hr` | Agent management |
| 早朝官 Briefing | `zaochao` | `agents/zaochao/SOUL.md` | `~/.openclaw/workspace-zaochao` | News aggregation |

**Sources:** [README.md:114-121](), [README_EN.md:121-128](), [scripts/kanban_update.py:93-104](), [agents/shangshu/SOUL.md:17-24]()

### Separation of Powers Principle

The Three Departments architecture enforces institutional checks and balances through three mechanisms:

1. **Mandatory Review Gate**: Every task planned by `zhongshu` must pass review by `menxia` before execution. The review agent has veto power (`封驳`), forcing re-planning up to 3 rounds [agents/zhongshu/SOUL.md:50-51]().
2. **Isolated Responsibilities**: Planning (`zhongshu`) is prohibited from performing "execution" tasks like writing code or running tests, which are delegated to the Six Ministries [agents/zhongshu/SOUL.md:17-21]().
3. **Communication Restrictions**: Agent-to-agent communication is governed by a permission matrix. Execution agents like `hubu` or `gongbu` only report back to `shangshu` [agents/shangshu/SOUL.md:38-41]().

**Sources:** [README.md:98-107](), [README_EN.md:105-114](), [agents/zhongshu/SOUL.md:5-6]()

---

## Task Lifecycle Overview

Tasks in the Edict system flow through a state machine managed by `scripts/kanban_update.py`. This ensures tasks move from creation to completion through the proper institutional channels.

### The Task State Machine

**Diagram: Task State Machine with Code Symbols**

```mermaid
stateDiagram-v2
    [*] --> Pending: "User issues command"
    
    Pending --> Taizi: "kanban_update.py state<br/>Agent: taizi"
    
    Taizi --> Zhongshu: "kanban_update.py flow<br/>Agent: zhongshu"
    
    Zhongshu --> Menxia: "kanban_update.py flow<br/>Submit for review"
    
    Menxia --> Zhongshu: "Rejection (封驳)<br/>Max 3 rounds"
    Menxia --> Assigned: "Approval (准奏)<br/>kanban_update.py flow"
    
    Assigned --> Doing: "kanban_update.py state<br/>Agent: shangshu"
    
    Doing --> Review: "kanban_update.py state<br/>Ministries complete"
    Doing --> Blocked: "kanban_update.py block<br/>Manual intervention"
    
    Blocked --> Doing: "kanban_update.py state<br/>Resume execution"
    
    Review --> Done: "kanban_update.py done<br/>Final approval"
    
    Done --> [*]
```

**Sources:** [scripts/kanban_update.py:76-91](), [agents/zhongshu/SOUL.md:26-68](), [agents/shangshu/SOUL.md:9-41]()

### State Descriptions and Code Symbols

| State Name | Code Symbol | Entered By | Purpose |
|---|---|---|---|
| `Pending` | `"Pending"` | `taizi` / API | Initial state for unassigned commands |
| `Taizi` | `"Taizi"` | `taizi` | Message is being triaged by the Crown Prince |
| `Zhongshu` | `"Zhongshu"` | `zhongshu` | Planning and task decomposition phase |
| `Menxia` | `"Menxia"` | `menxia` | Quality review and veto gate |
| `Assigned` | `"Assigned"` | `shangshu` | Approved tasks awaiting dispatch to ministries |
| `Doing` | `"Doing"` | `shangshu` | Active execution by the Six Ministries |
| `Review` | `"Review"` | Ministries | Final quality check before completion |
| `Blocked` | `"Blocked"` | Ministries / API | Task stalled due to external dependencies |
| `Done` | `"Done"` | `shangshu` / Ministries | Task completed and archived |

**Sources:** [scripts/kanban_update.py:76-81](), [agents/shangshu/SOUL.md:11]()

---

## Agent Communication Patterns

Agent communication is strictly hierarchical. The system distinguishes between "Coordination" agents and "Execution" agents.

### Agent Permission Matrix

The `kanban_update.py` script enforces an `AGENT_POLICY` that restricts which commands each agent can execute:

| Agent Category | Agents | Permitted Commands |
|---|---|---|
| **Coordination** | `taizi`, `zhongshu`, `menxia`, `shangshu` | `create`, `state`, `flow`, `progress`, `todo`, `confirm`, `delegate` |
| **Execution** | `hubu`, `libu`, `bingbu`, `xingbu`, `gongbu`, `libu_hr` | `progress`, `todo`, `done`, `block`, `delegate-result` |

**Sources:** [scripts/kanban_update.py:162-174]()

### Subagent vs. Session Communication

The system uses two primary communication patterns:
1. **Subagent Call**: A synchronous-like call where the caller waits for a response. `zhongshu` calls `menxia` and `shangshu` as subagents [agents/zhongshu/SOUL.md:48-60]().
2. **Session Send**: Asynchronous messaging between agents, typically used for long-running execution reports.

**Sources:** [agents/zhongshu/SOUL.md:43-60](), [agents/shangshu/SOUL.md:3-5]()

---

## Data Sanitization and Single Source of Truth

The Edict system uses `data/tasks_source.json` as the single source of truth for the JSON-based legacy mode [scripts/kanban_update.py:37](). All task updates are performed via the `kanban_update.py` CLI to ensure data integrity and sanitization.

### Sanitization Rules

The system automatically cleans task titles and remarks to prevent LLM noise:
- **Junk Filtering**: Rejects titles like "好的", "OK", or "?" [scripts/kanban_update.py:196-198]().
- **Path Stripping**: Automatically removes absolute or relative file paths from task titles [scripts/kanban_update.py:121]().
- **Atomic Updates**: Uses `file_lock.py` to prevent race conditions when multiple agents update the kanban simultaneously [scripts/kanban_update.py:44]().

**Sources:** [scripts/kanban_update.py:113-131](), [scripts/kanban_update.py:195-200]()

### Audit Logging

Every state change or flow update is recorded in `data/audit_log.json`, providing a complete historical trail of agent actions and permission denials [scripts/kanban_update.py:134-159]().

**Sources:** [scripts/kanban_update.py:137-147]()

---

