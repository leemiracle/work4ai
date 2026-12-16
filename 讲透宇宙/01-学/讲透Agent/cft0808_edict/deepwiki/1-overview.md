<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/task-dispatch-architecture.md](docs/task-dispatch-architecture.md)
- [examples/README.md](examples/README.md)
- [examples/code-review.md](examples/code-review.md)
- [examples/competitive-analysis.md](examples/competitive-analysis.md)
- [examples/weekly-report.md](examples/weekly-report.md)
- [scripts/record_demo.py](scripts/record_demo.py)

</details>



This page introduces the **Edict** system (三省六部): what it is, why it exists, and how its major components relate to each other. It provides a high-level architectural view of the multi-agent orchestration system, covering the design philosophy, agent hierarchy, data flow, and operational components.

---

## What Edict Is

**Edict** is a multi-agent AI orchestration system built on the [OpenClaw](https://openclaw.ai) platform. It implements a structured, institutional workflow by modeling the **Three Departments and Six Ministries** (三省六部) of Tang Dynasty imperial governance — a system that operated for over 1,400 years in China [[README.md:1-5](), [README_EN.md:1-5]()].

The central design principle is **institutional separation of powers with mandatory review gates**: rather than allowing agents to communicate freely and produce opaque results, every task (called an **edict** or **旨意**) travels through a fixed chain of specialized agents, each with explicit permissions [[docs/task-dispatch-architecture.md:31-41]()]. Critically, a dedicated Review Department (`menxia`) has veto power over all plans before execution begins [[README.md:98-106](), [README_EN.md:105-114]()].

**System Architecture at a Glance**

```mermaid
graph TB
    subgraph "User Layer"
        USER["User/Emperor"]
        CHANNELS["Message Channels: Feishu/Telegram/Slack/Discord"]
        BROWSER["Web Browser"]
    end
    
    subgraph "Presentation Layer"
        DASHBOARD["dashboard/server.py HTTP Server :7891"]
        REACT["edict/frontend/ React Build (Vite)"]
    end
    
    subgraph "Orchestration Layer"
        TAIZI["taizi Crown Prince Triage"]
        
        subgraph "Three Departments"
            ZHONGSHU["zhongshu Planning"]
            MENXIA["menxia Review/Veto"]
            SHANGSHU["shangshu Dispatch"]
        end
        
        subgraph "Six Ministries + HR + Briefing"
            HUBU["hubu Finance/Data"]
            LIBU["libu Documentation"]
            BINGBU["bingbu Engineering"]
            XINGBU["xingbu Compliance"]
            GONGBU["gongbu Infrastructure"]
            LIBU_HR["libu_hr HR/Agent Mgmt"]
            ZAOCHAO["zaochao Daily Briefing"]
        end
    end
    
    subgraph "Data & State Management"
        KANBAN["scripts/kanban_update.py Task State CLI"]
        TASKS_FILE["data/tasks_source.json Task Database"]
        DB["PostgreSQL (Edict v2)"]
        REDIS["Redis Event Bus (Edict v2)"]
    end
    
    subgraph "OpenClaw Platform"
        GATEWAY["OpenClaw Gateway Agent Lifecycle"]
        WORKSPACES["~/.openclaw/workspace-* SOUL.md + Skills"]
    end
    
    subgraph "Background Sync"
        RUN_LOOP["scripts/run_loop.sh 15s Sync Loop"]
        SYNC_SCRIPTS["Sync Scripts: sync_from_openclaw_runtime.py, sync_agent_config.py, sync_officials_stats.py"]
    end
    
    USER --> CHANNELS & BROWSER
    CHANNELS --> TAIZI
    BROWSER --> DASHBOARD
    DASHBOARD --> REACT
    
    TAIZI --> ZHONGSHU
    ZHONGSHU --> MENXIA
    MENXIA --> SHANGSHU
    SHANGSHU --> HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR
    
    TAIZI & ZHONGSHU & MENXIA & SHANGSHU & HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR --> KANBAN
    KANBAN --> TASKS_FILE
    
    DASHBOARD --> TASKS_FILE & DB & REDIS
    
    GATEWAY --> TAIZI & ZHONGSHU & MENXIA & SHANGSHU & HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR & ZAOCHAO
    GATEWAY --> WORKSPACES
    
    RUN_LOOP --> SYNC_SCRIPTS
    SYNC_SCRIPTS --> TASKS_FILE
    SYNC_SCRIPTS --> WORKSPACES
```

Sources: [README.md:1-30](), [README_EN.md:1-28](), [docs/task-dispatch-architecture.md:5-25](), [.github/workflows/ci.yml:69-96]()

**Core Components**

| Component | File/Directory | Description |
|---|---|---|
| **12 AI Agents** | `agents/*/SOUL.md` | Specialized roles across triage, planning, review, dispatch, and execution [[README.md:114-117]()] |
| **Kanban CLI** | `scripts/kanban_update.py` | State machine enforcement and task mutation interface used by all agents [[README.md:119]()] |
| **API Server** | `dashboard/server.py` | HTTP server (Python stdlib only) serving REST API and static files [[Dockerfile:47]()] |
| **Dashboard UI** | `edict/frontend/` | 10-panel real-time web dashboard built with React 18 [[README.md:28](), [Dockerfile:6-12]()] |
| **Data Sync Loop** | `scripts/run_loop.sh` | Background process that refreshes data every 15 seconds [[README.md:302]()] |
| **Event-Driven Backend** | `edict/backend/` | FastAPI + PostgreSQL + Redis backend for reliable event delivery [[.github/workflows/ci.yml:69-96]()] |
| **Shared Data Store** | `data/*.json` | JSON files consumed by dashboard: `tasks_source.json`, `live_status.json`, etc. [[Dockerfile:30]()] |
| **Agent Workspaces** | `~/.openclaw/workspace-*` | Per-agent directories containing `SOUL.md`, skills, and symlinks to shared data [[README.md:299-302]()] |

Sources: [README.md:123-208](), [README_EN.md:129-142](), [Dockerfile:1-48]()

---

## The Governance Metaphor and Key Differentiators

Most multi-agent frameworks (CrewAI, AutoGen, MetaGPT) allow agents to collaborate freely, producing results that are difficult to audit or interrupt. Edict enforces a strict hierarchy borrowed from imperial bureaucracy [[README.md:61-73](), [README_EN.md:61-66]()]:

```
User (Emperor) → Triage (Crown Prince) → Planning → Review → Dispatch → Six Ministries
     皇上              太子                中书省       门下省     尚书省        六部
```

**Why This Matters: Comparison with Other Frameworks**

| Feature | CrewAI | MetaGPT | AutoGen | **Edict** |
|---|:---:|:---:|:---:|:---:|
| **Mandatory Review Gate** | ❌ | ⚠️ Optional | ⚠️ Human-in-loop | **✅ Dedicated `menxia` with veto power** |
| **Real-time Dashboard** | ❌ | ❌ | ❌ | **✅ 10-panel Kanban + Timeline** |
| **Task Intervention** | ❌ | ❌ | ❌ | **✅ Stop / Cancel / Resume** |
| **Full Audit Trail** | ⚠️ | ⚠️ | ❌ | **✅ Complete Memorial Archive** |
| **Agent Health Monitoring** | ❌ | ❌ | ❌ | **✅ Heartbeat + Activity Tracking** |
| **Hot-swap LLM Models** | ❌ | ❌ | ❌ | **✅ One-click Dashboard switching** |
| **Skill Management** | ❌ | ❌ | ❌ | **✅ Remote skills from GitHub** |
| **Data Sanitization** | ❌ | ❌ | ❌ | **✅ Auto-strip paths/metadata** |

The critical architectural element is the **Review Department (门下省 · `menxia`)**: every plan produced by Planning (`zhongshu`) must pass through Review before any execution agent receives work. Review can reject ("封驳") a plan and force Planning to revise it [[README.md:98-106](), [docs/task-dispatch-architecture.md:63-68]()].

**Why the Review Gate is Essential**

Unlike optional human-in-the-loop patterns, `menxia` is a **mandatory institutional checkpoint**:
- **Audit plan quality**: Evaluates if the decomposition is complete and sound [[README_EN.md:107]()].
- **Veto subpar output**: A hard reject that forces re-planning [[README_EN.md:108]()].
- **Mandatory rework loop**: Nothing passes until it meets standards [[README_EN.md:109]()].
- **Separation of Powers**: Prevents Planning from unilaterally dictating execution without oversight [[docs/task-dispatch-architecture.md:107]()].

Sources: [README.md:77-106](), [README_EN.md:84-115](), [docs/task-dispatch-architecture.md:102-110]()

---

## The Twelve Agents

**Agent-to-Code Entity Map**

```mermaid
graph TD
    subgraph "Input Layer"
        Emperor["👑 User (Emperor)"]
        Channels["Feishu / Telegram / Slack / Discord"]
    end

    subgraph "三省 Three Departments"
        taizi["taizi Crown Prince\nagents/taizi/SOUL.md"]
        zhongshu["zhongshu Planning\nagents/zhongshu/SOUL.md"]
        menxia["menxia Review\nagents/menxia/SOUL.md"]
        shangshu["shangshu Dispatch\nagents/shangshu/SOUL.md"]
    end

    subgraph "六部 Six Ministries"
        hubu["hubu Finance/Data\nagents/hubu/SOUL.md"]
        libu["libu Docs\nagents/libu/SOUL.md"]
        bingbu["bingbu Engineering\nagents/bingbu/SOUL.md"]
        xingbu["xingbu Compliance\nagents/xingbu/SOUL.md"]
        gongbu["gongbu Infrastructure\nagents/gongbu/SOUL.md"]
        libu_hr["libu_hr HR/Agent Mgmt\nagents/libu_hr/SOUL.md"]
    end

    zaochao["zaochao Daily Briefing\nagents/zaochao/SOUL.md"]

    Emperor --> Channels --> taizi
    taizi -->|"classification"| zhongshu
    zhongshu -->|"submits plan"| menxia
    menxia -->|"reject (封驳)"| zhongshu
    menxia -->|"approve (准奏)"| shangshu
    shangshu --> hubu & libu & bingbu & xingbu & gongbu & libu_hr
    hubu & libu & bingbu & xingbu & gongbu & libu_hr -->|"execution"| shangshu
    shangshu -->|"aggregation"| zhongshu
    zhongshu -->|"final report (回奏)"| Emperor
```

Sources: [README.md:114-122](), [README_EN.md:121-128](), [docs/task-dispatch-architecture.md:43-100]()

Each agent's personality and workflow rules are defined in its `SOUL.md` file, which is deployed to the agent's workspace (e.g., `~/.openclaw/workspace-taizi/SOUL.md`) [[README.md:299-300](), [Dockerfile:33-34]()].

| Agent ID | Chinese Name | Role | Expertise |
|---|---|---|---|
| `taizi` | 太子 | Message triage | Classifies chat vs. command; extracts intent [[README.md:115]()] |
| `zhongshu` | 中书省 | Planning | Breaks commands into actionable sub-tasks [[README_EN.md:71]()] |
| `menxia` | 门下省 | Review | Audits plan quality; veto power [[README_EN.md:72]()] |
| `shangshu` | 尚书省 | Dispatch | Assigns approved tasks to specialist ministries [[README_EN.md:73]()] |
| `hubu` | 户部 | Finance & Data | Data processing, report generation [[docs/task-dispatch-architecture.md:82]()] |
| `libu` | 礼部 | Documentation | Tech docs, specifications [[docs/task-dispatch-architecture.md:81]()] |
| `bingbu` | 兵部 | Engineering | Feature development, code implementation [[docs/task-dispatch-architecture.md:83]()] |
| `xingbu` | 刑部 | Compliance | Testing, security audit [[docs/task-dispatch-architecture.md:84]()] |
| `gongbu` | 工部 | Infrastructure | CI/CD, deployment [[docs/task-dispatch-architecture.md:85]()] |
| `libu_hr` | 吏部 | HR | Agent management, token usage monitoring [[docs/task-dispatch-architecture.md:86]()] |
| `zaochao` | 早朝官 | Daily briefing | News aggregation and push [[README.md:117]()] |

---

## Task Lifecycle and State Machine

Every user command becomes a **task** (旨意) with a unique ID (e.g., `JJC-20260228-001`), stored in `data/tasks_source.json` [[docs/task-dispatch-architecture.md:239-245]()]. Tasks move through a fixed state machine enforced by `scripts/kanban_update.py` [[README.md:119]()].

**Task State Machine with Code Mappings**

```mermaid
stateDiagram-v2
    [*] --> Pending : "User Edict Issued"
    
    Pending --> Taizi : "taizi classifies message"
    
    Taizi --> Zhongshu : "kanban_update.py create\nstate=Zhongshu"
    Taizi --> [*] : "Auto-reply (Chat)"
    
    Zhongshu --> Menxia : "kanban_update.py state Menxia\nPlan submitted"
    
    Menxia --> Zhongshu : "kanban_update.py flow reject\n封驳 (max 3 rounds)"
    Menxia --> Assigned : "kanban_update.py state Assigned\n准奏 approved"
    
    Assigned --> Doing : "shangshu dispatches\nkanban_update.py state Doing"
    
    Doing --> Blocked : "kanban_update.py block\nIssue encountered"
    Blocked --> Doing : "Dashboard: Resume Action"
    
    Doing --> Review : "Ministries complete\nkanban_update.py state Review"
    
    Review --> Done : "kanban_update.py done\nFinal 回奏"
    Review --> Menxia : "Quality rejection"
    
    Done --> [*] : "Archived as Memorial"
```

**State Transition Validation**

The system enforces strict state progression. For example, a task cannot jump from `Zhongshu` directly to `Doing` without passing through `Menxia` (Review) and `Assigned` (Dispatch) [[docs/task-dispatch-architecture.md:11-12](), [README.md:119]()].

**Kanban CLI Usage by Agents**

Agents mutate task state exclusively through `kanban_update.py` commands [[README.md:119]()]:

```bash
# Create new task (taizi only)
python3 scripts/kanban_update.py create "Title" --remark "Details"

# Advance state
python3 scripts/kanban_update.py state JJC-ID NewState

# Log progress (Doing state only)
python3 scripts/kanban_update.py progress JJC-ID "Update text"

# Log flow event (Approval/Rejection)
python3 scripts/kanban_update.py flow JJC-ID --action approve --comment "Reason"

# Mark complete
python3 scripts/kanban_update.py done JJC-ID --remark "Summary"
```

Sources: [docs/task-dispatch-architecture.md:113-132](), [README.md:119](), [scripts/kanban_update.py:1-350]()

---

## Repository Structure and Data Flow

**Directory-to-Code Entity Map**

```mermaid
graph TB
    subgraph "agents/ - Soul Templates"
        TAIZI_S[agents/taizi/SOUL.md]
        ZHONG_S[agents/zhongshu/SOUL.md]
        MENXIA_S[agents/menxia/SOUL.md]
    end

    subgraph "scripts/ - Automation"
        KANBAN[scripts/kanban_update.py CLI]
        RUN_LOOP[scripts/run_loop.sh 15s Loop]
        SYNC_RT[scripts/sync_from_openclaw_runtime.py]
        SYNC_CFG[scripts/sync_agent_config.py]
    end

    subgraph "dashboard/ - UI & API"
        SERVER[dashboard/server.py :7891]
        REACT[edict/frontend/ React Build]
    end

    subgraph "edict/backend/ - Event-Driven"
        FASTAPI[app/main.py FastAPI]
        REDIS[Redis Event Bus]
        PG[PostgreSQL Database]
    end

    subgraph "data/ - Shared Store"
        TASKS[data/tasks_source.json]
        LIVE[data/live_status.json]
    end

    RUN_LOOP --> SYNC_RT & SYNC_CFG
    SYNC_RT --> TASKS
    SYNC_CFG --> LIVE
    
    KANBAN --> TASKS
    
    SERVER --> TASKS & LIVE
    SERVER --> REACT
    
    FASTAPI --> PG & REDIS
```

Sources: [Dockerfile:1-48](), [README.md:366-406](), [ROADMAP.md:9-32](), [.github/workflows/ci.yml:69-96]()

**Key Directory Roles**

| Directory | Purpose | Key Files |
|---|---|---|
| `agents/` | Source of truth for agent personalities | `*/SOUL.md` [[README.md:299-300]()] |
| `scripts/` | Data synchronization and task CLI | `run_loop.sh`, `kanban_update.py` [[README.md:302]()] |
| `dashboard/` | Legacy server and API layer | `server.py` [[Dockerfile:47]()] |
| `edict/backend/` | New event-driven FastAPI backend | `app/main.py` [[.github/workflows/ci.yml:107-124]()] |
| `edict/frontend/` | React dashboard source code | `package.json`, `src/` [[Dockerfile:6-12]()] |
| `data/` | Shared JSON data store | `tasks_source.json`, `live_status.json` [[Dockerfile:30]()] |

**Data Flow: User Command → Task Completion**

1. **Input**: User sends message via Feishu/Telegram.
2. **Triage**: `taizi` agent identifies a command and calls `kanban_update.py create` [[README.md:115]()].
3. **Planning**: `zhongshu` agent reads the task, generates a plan, and updates state to `Menxia` [[README.md:116]()].
4. **Review**: `menxia` agent audits the plan in `tasks_source.json`. If rejected, it calls `kanban_update.py flow reject` [[README.md:101-102]()].
5. **Execution**: Once approved (`Assigned`), `shangshu` dispatches to ministries. Ministries update progress via `kanban_update.py progress` [[README.md:116-117]()].
6. **Sync**: `scripts/run_loop.sh` runs `sync_from_openclaw_runtime.py` every 15s to update the dashboard data from agent logs [[README.md:302]()].
7. **Observation**: User monitors progress on the React dashboard served at port 7891 [[README.md:258-261]()].

---

## Technology Stack

| Layer | Technology | Key File |
|---|---|---|
| **Agent Runtime** | OpenClaw Platform | `~/.openclaw/openclaw.json` [[Dockerfile:34]()] |
| **Backend (Legacy)** | Python (stdlib only) | `dashboard/server.py` [[Dockerfile:15-47]()] |
| **Backend (v2)** | FastAPI + PostgreSQL + Redis | `edict/backend/` [[.github/workflows/ci.yml:69-96]()] |
| **Frontend** | React 18 + TypeScript + Vite | `edict/frontend/` [[README.md:28]()] |
| **Task Management** | JSON-based State Machine | `scripts/kanban_update.py` [[README.md:119]()] |
| **Containerization** | Docker (Multi-stage) | `Dockerfile` [[Dockerfile:1-48]()] |

Sources: [README.md:23-30](), [ROADMAP.md:30-32](), [.github/workflows/ci.yml:1-125]()

---

