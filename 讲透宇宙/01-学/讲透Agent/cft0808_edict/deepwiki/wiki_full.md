# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [install.sh](install.sh)
- [scripts/run_loop.sh](scripts/run_loop.sh)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)
- [start.sh](start.sh)
- [uninstall.sh](uninstall.sh)

</details>



This page provides quick start instructions for installing and running the Edict system. It covers both Docker-based deployment (for evaluation/demo) and full installation (for production use with OpenClaw). For detailed troubleshooting and advanced configuration, see [Installation and Deployment](#11). For conceptual understanding of the system architecture, see [Overview](#1) and [Core Concepts](#3).

---

## Prerequisites

The installation method you choose determines the prerequisites:

| Installation Method | Prerequisites | Use Case |
|---------------------|---------------|----------|
| **Docker** | Docker installed | Quick demo, no OpenClaw required, pre-populated mock data |
| **Full Install** | OpenClaw + Python 3.10+ + macOS/Linux | Production deployment with real AI agents |

### OpenClaw Installation

For full installation, OpenClaw must be installed first:

```bash
# macOS
brew install openclaw

# Or download from https://openclaw.ai/download
```

After installation, initialize OpenClaw:

```bash
openclaw init
```

**Sources:** [docs/getting-started.md:7-24](), [install.sh:31-35]()

---

## Installation Path Selection

The system provides two installation paths with different tradeoffs:

```mermaid
graph TB
    START["User Decision"]
    
    subgraph "Quick Demo Path"
        DOCKER["docker run -p 7891:7891<br/>cft0808/sansheng-demo"]
        DOCKER_BROWSER["Open localhost:7891<br/>View pre-populated dashboard"]
        DOCKER_LIMITS["⚠️ Limitations:<br/>• No real agents<br/>• Mock data only<br/>• Read-only kanban"]
    end
    
    subgraph "Production Path"
        PREREQ["Install OpenClaw"]
        CLONE["git clone<br/>github.com/cft0808/edict"]
        INSTALL["./install.sh"]
        CONFIG["Configure API keys<br/>& message channels"]
        RUN["Run start.sh<br/>(Sync Loop + Server)"]
    end
    
    START -->|"Just want to see UI"| DOCKER
    START -->|"Need real AI agents"| PREREQ
    
    DOCKER --> DOCKER_BROWSER
    DOCKER_BROWSER --> DOCKER_LIMITS
    
    PREREQ --> CLONE
    CLONE --> INSTALL
    INSTALL --> CONFIG
    CONFIG --> RUN
```

**Sources:** [docs/getting-started.md:1-4](), [docker-compose.yml:1-15]()

---

## Quick Start: Docker Method

For immediate evaluation without OpenClaw:

```bash
docker run -p 7891:7891 cft0808/sansheng-demo
```

Then open http://localhost:7891 in your browser to access the dashboard with pre-populated demonstration data.

### Platform Compatibility

On **ARM Mac (M1/M2/M3)**, remove the platform specification if using docker-compose. On **x86/amd64** systems, specify the platform explicitly if needed:

```bash
docker run --platform linux/amd64 -p 7891:7891 cft0808/sansheng-demo
```

**Sources:** [docker-compose.yml:5-15]()

---

## Full Installation Method

### Step 1: Clone Repository

```bash
git clone https://github.com/cft0808/edict.git
cd edict
```

### Step 2: Run Installation Script

```bash
chmod +x install.sh && ./install.sh
```

The `install.sh` script performs the following operations:

```mermaid
graph TB
    INSTALL["install.sh"]
    
    subgraph "Workspace Creation"
        WS_CREATE["Create 11 agent workspaces<br/>~/.openclaw/workspace-*"]
        SOUL_DEPLOY["Deploy SOUL.md files<br/>to each workspace"]
        AGENTS_MD["Deploy AGENTS.md<br/>Work Protocols"]
    end
    
    subgraph "Registration"
        REGISTER["Register agents in<br/>~/.openclaw/openclaw.json"]
        PERMS["Set subagents.allowAgents<br/>Permission Matrix"]
    end
    
    subgraph "Data Initialization"
        INIT_DIR["Create data/ directory"]
        INIT_FILES["Initialize live_status.json<br/>tasks_source.json, etc."]
    end
    
    INSTALL --> WS_CREATE
    WS_CREATE --> SOUL_DEPLOY
    SOUL_DEPLOY --> AGENTS_MD
    AGENTS_MD --> REGISTER
    REGISTER --> PERMS
    PERMS --> INIT_DIR
    INIT_DIR --> INIT_FILES
```

**Key Files Created:**
- **Agent Workspaces:** `~/.openclaw/workspace-taizi/`, `~/.openclaw/workspace-zhongshu/`, etc. [install.sh:95-98]()
- **Agent Personalities:** `~/.openclaw/workspace-*/SOUL.md` [install.sh:99-106]()
- **Work Protocols:** `~/.openclaw/workspace-*/AGENTS.md` [install.sh:111-120]()
- **Data Directory:** `edict/data/` [install.sh:193-201]()

**Sources:** [install.sh:91-187](), [docs/getting-started.md:25-42]()

---

## Post-Installation Configuration

### API Key Setup

If this is your first installation, configure API keys for at least one agent:

```bash
openclaw agents add taizi
```

Re-run the installation script or manually sync keys to all agents:

```bash
# Manual Method
MAIN_AUTH=$(find ~/.openclaw/agents -name auth-profiles.json | head -1)
for agent in taizi zhongshu menxia shangshu hubu libu bingbu xingbu gongbu libu_hr zaochao; do
  mkdir -p ~/.openclaw/agents/$agent/agent
  cp "$MAIN_AUTH" ~/.openclaw/agents/$agent/agent/auth-profiles.json
done
```

### Message Channel Configuration

Configure message channels (Feishu/Telegram/Signal) to send tasks to the `taizi` (Crown Prince) agent:

```bash
# Add Feishu channel with taizi as receiver
openclaw channels add --type feishu --agent taizi
```

**Sources:** [docs/getting-started.md:43-56](), [docs/getting-started.md:138-157]()

---

## Starting the System

The runtime requires two concurrent processes, which can be managed via `start.sh`.

### One-Click Start

```bash
bash start.sh
```

The `start.sh` script automates the following:
1. **Python Check:** Ensures Python 3.10+ is available. [start.sh:12-31]()
2. **Data Prep:** Initializes missing JSON files in `data/`. [start.sh:35-45]()
3. **Sync Loop:** Starts `scripts/run_loop.sh` in the background. [start.sh:64-67]()
4. **Dashboard Server:** Starts `dashboard/server.py`. [start.sh:77-78]()

### Manual Process Management

If you prefer manual control:

**Terminal 1: Data Sync Loop**
```bash
bash scripts/run_loop.sh
```
This executes `sync_from_openclaw_runtime.py`, `sync_agent_config.py`, `sync_officials_stats.py`, and `refresh_live_data.py` every 15 seconds. [scripts/run_loop.sh:73-89]()

**Terminal 2: Dashboard Server**
```bash
python3 dashboard/server.py
```
The server starts on port 7891 (default). [scripts/run_loop.sh:47]()

**Sources:** [start.sh:1-96](), [scripts/run_loop.sh:1-91]()

---

## Verifying Installation

### Check Runtime Mapping

The system maps OpenClaw sessions to imperial roles. Verify `sync_from_openclaw_runtime.py` is detecting agents correctly:

| Agent ID | Official Role | Department |
|----------|---------------|------------|
| `taizi` | 储君 | 太子 |
| `zhongshu` | 中书令 | 中书省 |
| `menxia` | 侍中 | 门下省 |
| `shangshu` | 尚书令 | 尚书省 |

**Sources:** [scripts/sync_from_openclaw_runtime.py:44-59]()

### Check Data Files

Verify `data/` contains populated JSON files:
- `live_status.json`: Aggregated dashboard state.
- `sync_status.json`: Last successful sync timestamp. [scripts/sync_from_openclaw_runtime.py:17]()
- `tasks_source.json`: The primary task database. [install.sh:204]()

---

## First Task Submission

1. **Send Message:** Send a prompt to the configured message channel.
2. **Triage:** `taizi` (太子) identifies the command.
3. **Planning:** `zhongshu` (中书省) generates the execution plan.
4. **Review:** `menxia` (门下省) approves or rejects the plan.
5. **Dispatch:** `shangshu` (尚书省) routes tasks to the Six Ministries.

**Sources:** [docs/getting-started.md:74-98](), [install.sh:138-150]()

---

## Common First-Time Issues

| Issue | Resolution |
|-------|------------|
| **Dashboard not updating** | Ensure `scripts/run_loop.sh` is running and check `/tmp/sansheng_liubu_refresh.log`. [scripts/run_loop.sh:13]() |
| **"No API key"** | Sync `auth-profiles.json` to all `~/.openclaw/agents/*/agent/` directories. [docs/getting-started.md:147-151]() |
| **Agent not responding** | Run `openclaw gateway restart` to apply configuration changes from `install.sh`. [uninstall.sh:142]() |
| **Python Version** | System requires Python 3.10+. `start.sh` will check this automatically. [start.sh:20-29]() |

**Sources:** [docs/getting-started.md:129-192](), [start.sh:28-31]()

---

# Page: Core Concepts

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

# Page: Three Departments & Six Ministries Architecture

# Three Departments & Six Ministries Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/bingbu/SOUL.md](agents/bingbu/SOUL.md)
- [agents/gongbu/SOUL.md](agents/gongbu/SOUL.md)
- [agents/groups/liubu.md](agents/groups/liubu.md)
- [agents/hubu/SOUL.md](agents/hubu/SOUL.md)
- [agents/libu/SOUL.md](agents/libu/SOUL.md)
- [agents/libu_hr/SOUL.md](agents/libu_hr/SOUL.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/taizi/SOUL.md](agents/taizi/SOUL.md)
- [agents/xingbu/SOUL.md](agents/xingbu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)

</details>



## Purpose and Scope

This page documents the hierarchical agent structure that forms the core orchestration layer of the Edict system. The architecture implements a separation-of-powers model based on the Three Departments and Six Ministries (三省六部) system, translated into 12 specialized AI agents with enforced communication boundaries and mandatory review gates.

This page covers:
- Agent roles and their mapping to workspace directories.
- The hierarchical workflow from triage to execution.
- Permission matrix and communication restrictions.
- Technical implementation of separation of powers via `SOUL.md` and CLI tools.

---

## Architectural Overview

The Edict system organizes 12 AI agents into a hierarchical governance structure. Each agent runs as an independent process with its own workspace, personality file (`SOUL.md`), and skill set, coordinated through the OpenClaw Gateway.

### The 12 Agents

Title: Agent Hierarchy and Workflow Direction
```mermaid
graph TB
    subgraph "Entry Point"
        TAIZI["taizi<br/>👑 Crown Prince<br/>Triage Layer"]
    end
    
    subgraph "Three Departments (三省)"
        ZHONGSHU["zhongshu<br/>📜 Planning Department<br/>中书省"]
        MENXIA["menxia<br/>🔍 Review Department<br/>门下省"]
        SHANGSHU["shangshu<br/>📮 Dispatch Department<br/>尚书省"]
    end
    
    subgraph "Six Ministries (六部)"
        HUBU["hubu<br/>💰 Finance Ministry<br/>户部"]
        LIBU["libu<br/>📝 Documentation Ministry<br/>礼部"]
        BINGBU["bingbu<br/>⚔️ Engineering Ministry<br/>兵部"]
        XINGBU["xingbu<br/>⚖️ Compliance Ministry<br/>刑部"]
        GONGBU["gongbu<br/>🔧 Infrastructure Ministry<br/>工部"]
        LIBU_HR["libu_hr<br/>📋 HR Ministry<br/>吏部"]
    end
    
    subgraph "Supporting Roles"
        ZAOCHAO["zaochao<br/>🌅 Daily Briefing<br/>早朝官"]
    end
    
    TAIZI --> ZHONGSHU
    ZHONGSHU --> MENXIA
    MENXIA --> SHANGSHU
    SHANGSHU --> HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR
    
    MENXIA -.->|"Veto (封驳)"| ZHONGSHU
```
Sources: [agents/taizi/SOUL.md:1-12](), [agents/zhongshu/SOUL.md:1-5](), [agents/shangshu/SOUL.md:1-3](), [agents/menxia/SOUL.md:1-4]()

### Design Principle: Mandatory Review Gates

Edict enforces a **mandatory review checkpoint**. The Planning Department (`zhongshu`) cannot directly dispatch to execution ministries—all plans must pass through the Review Department (`menxia`), which has **veto power** (封驳) to reject and force re-planning [agents/zhongshu/SOUL.md:43-52]().

This creates:
- **Quality gates**: No plan reaches execution without review [agents/menxia/SOUL.md:13-22]().
- **Iterative refinement**: Up to 3 review rounds before forced approval [agents/zhongshu/SOUL.md:150-151]().
- **Audit trails**: Every rejection or approval is logged via `scripts/kanban_update.py flow` [agents/menxia/SOUL.md:59-86]().

---

## Agent Registry and Workspaces

### Workspace Directory Structure

Each agent has an isolated workspace at `~/.openclaw/workspace-<agentId>`. These workspaces contain the agent's unique `SOUL.md` which defines their logic and behavior.

**Key Implementation Details:**

1. **SOUL.md Files**: Located at `agents/<agentId>/SOUL.md` in the source repository. These files define agent personality, workflow rules, and mandatory CLI command usage patterns [agents/zhongshu/SOUL.md:1-21]().
2. **Subagent Invocation**: Agents often interact as subagents. For instance, `shangshu` is called as a subagent by `zhongshu` [agents/shangshu/SOUL.md:3-5](), and the Six Ministries are called as subagents by `shangshu` [agents/shangshu/SOUL.md:26-34]().

---

## The Three Departments (三省)

### zhongshu (中书省) — Planning Department

**Agent ID**: `zhongshu`  
**SOUL Definition**: [agents/zhongshu/SOUL.md:1-156]()

#### Core Responsibilities
1. **Receive Imperial Edicts**: Accepts tasks from `taizi` [agents/zhongshu/SOUL.md:28-38]().
2. **Draft Execution Plans**: Decomposes commands into actionable sub-tasks [agents/zhongshu/SOUL.md:39-40]().
3. **Submit for Review**: Invokes `menxia` subagent with proposed plan [agents/zhongshu/SOUL.md:43-48]().
4. **Forward to Dispatch**: Invokes `shangshu` subagent after approval [agents/zhongshu/SOUL.md:53-61]().

#### Mandatory Workflow Implementation
Title: zhongshu Workflow and Subagent Calls
```mermaid
stateDiagram-v2
    [*] --> Step1_Accept: "taizi message"
    Step1_Accept --> Step2_Review: "python3 scripts/kanban_update.py flow ... Menxia"
    Step2_Review --> Step2_Review: "Veto (封驳)"
    Step2_Review --> Step3_Dispatch: "Approval (准奏)"
    Step3_Dispatch --> Step4_Report: "shangshu returns"
    Step4_Report --> [*]: "python3 scripts/kanban_update.py done"

    state Step2_Review {
        [*] --> CallMenxiaSubagent
    }
    state Step3_Dispatch {
        [*] --> CallShangshuSubagent
    }
```
Sources: [agents/zhongshu/SOUL.md:24-68]()

---

### menxia (门下省) — Review Department

**Agent ID**: `menxia`  
**SOUL Definition**: [agents/menxia/SOUL.md:1-95]()

#### Core Responsibilities
1. **Audit Plans**: Review plans from `zhongshu` across four dimensions: Feasibility, Completeness, Risk, and Resources [agents/menxia/SOUL.md:13-22]().
2. **Veto Power (封驳)**: Reject plans and return them to `zhongshu` for modification [agents/menxia/SOUL.md:59-64]().
3. **Approve (准奏)**: Grant approval to proceed to execution [agents/menxia/SOUL.md:74-79]().

Sources: [agents/menxia/SOUL.md:5-9]()

---

### shangshu (尚书省) — Dispatch Department

**Agent ID**: `shangshu`  
**SOUL Definition**: [agents/shangshu/SOUL.md:1-96]()

#### Core Responsibilities
1. **Ministry Selection**: Maps tasks to specialized execution agents [agents/shangshu/SOUL.md:15-25]().
2. **Dispatching**: Calls Six Ministries as subagents [agents/shangshu/SOUL.md:26-34]().
3. **Aggregation**: Consolidates results from ministries to return to `zhongshu` [agents/shangshu/SOUL.md:35-41]().

| Department | agent_id | Responsibility |
|:---|:---|:---|
| 工部 (Gongbu) | `gongbu` | Infrastructure/Ops [agents/gongbu/SOUL.md:8-13]() |
| 兵部 (Bingbu) | `bingbu` | Engineering/Code [agents/bingbu/SOUL.md:7-15]() |
| 户部 (Hubu) | `hubu` | Data/Stats [agents/hubu/SOUL.md:7-13]() |
| 礼部 (Libu) | `libu` | Docs/UI [agents/libu/SOUL.md:7-13]() |
| 刑部 (Xingbu) | `xingbu` | QA/Audit [agents/xingbu/SOUL.md:7-13]() |
| 吏部 (Libu_HR) | `libu_hr` | Agent Management [agents/libu_hr/SOUL.md:7-13]() |

Sources: [agents/shangshu/SOUL.md:17-24]()

---

## Execution Layer (Six Ministries)

All execution agents share a common operational protocol:
1. **Immediate Kanban Update**: Must call `state` and `flow` upon receiving a task [agents/groups/liubu.md:16-21]().
2. **Subagent Behavior**: They return results directly to `shangshu` without using `sessions_send` [agents/groups/liubu.md:29]().
3. **Progress Reporting**: Mandatory use of `progress` command to report thinking and steps [agents/bingbu/SOUL.md:55-79]().

Title: Ministry Task Execution Flow
```mermaid
sequenceDiagram
    participant S as "shangshu (Subagent Caller)"
    participant M as "Ministry (Subagent)"
    participant K as "scripts/kanban_update.py"

    S->>M: "Call Subagent with TaskID JJC-xxx"
    M->>K: "state JJC-xxx Doing"
    M->>K: "flow JJC-xxx Ministry Ministry '▶️ Start'"
    loop Execution
        M->>K: "progress JJC-xxx 'Thinking/Doing' 'Plan'"
    end
    M->>K: "flow JJC-xxx Ministry shangshu '✅ Done'"
    M-->>S: "Return result text"
```
Sources: [agents/groups/liubu.md:7-37](), [agents/bingbu/SOUL.md:24-47]()

---

## Triage and Reporting (taizi)

### taizi (太子) — Crown Prince

**Agent ID**: `taizi`  
**SOUL Definition**: [agents/taizi/SOUL.md:1-152]()

The Crown Prince acts as the gateway between the user (Emperor) and the bureaucracy.
- **Detection**: Separates "Casual Chat" from "Formal Edicts" [agents/taizi/SOUL.md:14-30]().
- **Task Creation**: Generates `JJC-YYYYMMDD-NNN` IDs and sanitizes titles (no paths, no metadata) [agents/taizi/SOUL.md:40-66]().
- **Communication**: The only agent authorized to speak back to the user on Feishu [agents/taizi/SOUL.md:90-98]().

Sources: [agents/taizi/SOUL.md:5-11]()

---

## Separation of Powers Enforcement

### 1. State Machine Constraints
The system uses `scripts/kanban_update.py` to enforce state transitions. Agents are instructed never to manually edit JSON files, ensuring that only valid transitions (e.g., `Zhongshu` -> `Menxia`) are recorded [agents/zhongshu/SOUL.md:71-83]().

### 2. Communication Matrix
Enforcement is achieved by `SOUL.md` protocols and subagent calling structures:
- **Ministries** only report to **shangshu** [agents/groups/liubu.md:23-29]().
- **shangshu** only reports to **zhongshu** [agents/shangshu/SOUL.md:35-41]().
- **zhongshu** is the primary hub, but cannot execute without **menxia** approval [agents/zhongshu/SOUL.md:53-55]().

### 3. Real-time Visibility
The `progress` command is the primary mechanism for transparency. Every agent is required to report their current "thinking" and "plan" at every stage, allowing the "Emperor" to monitor the internal logic of the bureaucracy via the dashboard [agents/zhongshu/SOUL.md:103-135](), [agents/shangshu/SOUL.md:63-88]().

Sources: [agents/zhongshu/SOUL.md:103-106](), [agents/shangshu/SOUL.md:63-67](), [agents/taizi/SOUL.md:128-132]()

---

# Page: Task Lifecycle and State Machine

# Task Lifecycle and State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edict/backend/app/models/task.py](edict/backend/app/models/task.py)
- [edict/backend/app/services/event_bus.py](edict/backend/app/services/event_bus.py)
- [edict/backend/app/services/task_service.py](edict/backend/app/services/task_service.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)
- [tests/test_state_machine_consistency.py](tests/test_state_machine_consistency.py)

</details>



## Purpose and Scope

This document describes the complete task lifecycle in the Edict system, including all task states, valid state transitions, and the enforcement mechanisms that ensure tasks follow the prescribed workflow. The state machine is the core control structure that ensures tasks cannot bypass the Three Departments & Six Ministries review process.

The system supports two parallel implementations: a legacy file-based mode (`data/tasks_source.json`) and a modern event-driven backend (PostgreSQL + Redis). Both share the same canonical state transition logic.

**Sources:** [scripts/kanban_update.py:1-31](), [edict/backend/app/models/task.py:1-54]()

---

## Task States

The Edict system defines **12 distinct task states** in the modern backend (extending the legacy 10-state model) that represent the complete lifecycle. Each state is associated with a specific organizational unit and agent.

### State-to-Organization Mapping

| State | Organization (Chinese) | Responsible Agent | Description |
|-------|------------------------|-------------------|-------------|
| `Pending` | 中书省 | `zhongshu` | Newly created task awaiting triage |
| `Taizi` | 太子 | `taizi` | Task being triaged and validated |
| `Zhongshu` | 中书省 | `zhongshu` | Planning and task decomposition phase |
| `Menxia` | 门下省 | `menxia` | Review and approval gate |
| `Assigned` | 尚书省 | `shangshu` | Approved and ready for dispatch |
| `Next` | 尚书省 | `shangshu` | Queued for execution |
| `Doing` | 执行中 | Specialized Ministry | Active execution by six ministries |
| `Review` | 尚书省 | `shangshu` | Execution complete, awaiting final review |
| `PendingConfirm` | 尚书省 | `shangshu` | Awaiting user confirmation |
| `Blocked` | 阻塞 | Current owner | Task blocked, requires intervention |
| `Done` | 完成 | - | Terminal: Task completed successfully |
| `Cancelled` | - | - | Terminal: Task cancelled |

**Sources:** [edict/backend/app/models/task.py:15-30](), [edict/backend/app/models/task.py:56-83](), [scripts/kanban_update.py:76-91]()

---

## State Machine and Valid Transitions

### Transition Rules

The state machine enforces a **whitelist-based** transition model. Only explicitly defined transitions are permitted. The backend uses a `STATE_TRANSITIONS` map as the single source of truth, which the legacy CLI (`kanban_update.py`) parses dynamically to maintain consistency.

#### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> Pending: "Task Created"
    
    Pending --> Taizi: "Triage Initiated"
    Pending --> Cancelled: "User Cancellation"
    
    Taizi --> Zhongshu: "Valid Edict Identified"
    Taizi --> Cancelled: "User Cancellation"
    
    Zhongshu --> Menxia: "Plan Submitted for Review"
    Zhongshu --> Blocked: "Planning Blocked"
    Zhongshu --> Cancelled: "User Cancellation"
    
    Menxia --> Assigned: "Plan Approved (准奏)"
    Menxia --> Zhongshu: "Plan Rejected (封驳)"
    Menxia --> Cancelled: "User Cancellation"
    
    Assigned --> Doing: "Dispatched to Ministries"
    Assigned --> Next: "Queued for Execution"
    Assigned --> Blocked: "Dispatch Issue"
    Assigned --> Cancelled: "User Cancellation"
    
    Next --> Doing: "Execution Started"
    Next --> Blocked: "Execution Blocked"
    Next --> Cancelled: "User Cancellation"
    
    Doing --> Review: "Execution Complete"
    Doing --> Done: "Fast-track Finish"
    Doing --> Blocked: "Runtime Blocked"
    Doing --> Cancelled: "User Cancellation"
    
    Review --> Done: "Final Approval"
    Review --> Menxia: "Quality Issues - Return to Planning"
    Review --> Doing: "Minor Issues - Return to Execution"
    Review --> PendingConfirm: "Requires User Approval"
    Review --> Cancelled: "User Cancellation"

    PendingConfirm --> Done: "User Confirmed"
    PendingConfirm --> Review: "User Rejected"
    PendingConfirm --> Cancelled: "User Cancellation"
    
    Blocked --> Taizi
    Blocked --> Zhongshu
    Blocked --> Menxia
    Blocked --> Assigned
    Blocked --> Next
    Blocked --> Doing
    Blocked --> Review
    Blocked --> Cancelled: "Abort Blocked Task"
    
    Done --> [*]
    Cancelled --> [*]
```

**Sources:** [edict/backend/app/models/task.py:34-54](), [tests/test_state_machine_consistency.py:17-56]()

### Implementation in Code

The backend enforces these transitions within the `TaskService.transition_state` method using row-level locking (`with_for_update`) to prevent race conditions.

```python
# From edict/backend/app/services/task_service.py:108-170
async def transition_state(self, task_id, new_state, agent="system", reason=""):
    stmt = select(Task).where(Task.task_id == task_id).with_for_update()
    # ...
    allowed = STATE_TRANSITIONS.get(old_state, set())
    if new_state not in allowed:
        raise ValueError(f"Invalid transition: {old_state} -> {new_state}")
    # ...
```

**Sources:** [edict/backend/app/services/task_service.py:115-131]()

---

## Code Entity Space: Data Flow & Events

The transition of a task involves multiple code entities and event topics. The diagram below bridges the natural language workflow to the specific code identifiers used in the event-driven architecture.

```mermaid
graph TD
    subgraph "Event-Driven Engine (edict/backend)"
        SERVICE["TaskService.transition_state()<br/>[task_service.py]"]
        MODEL["TaskState Enum<br/>[task.py]"]
        OUTBOX["OutboxEvent Table<br/>[outbox.py]"]
        RELAY["OutboxRelay Worker<br/>[outbox_relay.py]"]
        REDIS["Redis Stream<br/>'edict:stream:task.status'"]
    end

    subgraph "Execution Layer"
        CLI["kanban_update.py state<br/>[scripts]"]
        AGENTS["AI Agents<br/>(hubu, zhongshu, etc.)"]
    end

    AGENTS -- "Calls CLI" --> CLI
    CLI -- "HTTP PATCH /api/tasks/:id" --> SERVICE
    SERVICE -- "Validates vs" --> MODEL
    SERVICE -- "Writes to" --> OUTBOX
    OUTBOX -- "Polled by" --> RELAY
    RELAY -- "XADD to" --> REDIS
    REDIS -- "Subscribed by" --> DASHBOARD["React Frontend<br/>(EdictBoard.tsx)"]

    style REDIS stroke-dasharray: 5 5
```

**Sources:** [edict/backend/app/services/task_service.py:151-166](), [edict/backend/app/services/event_bus.py:22-33](), [scripts/kanban_update.py:16-17]()

---

## Task Lifecycle Phases

### 1. Triage & Intake
Tasks enter as `Pending`. The `taizi` agent (Crown Prince) performs sanitization and validation.
*   **Key Function:** `_sanitize_title()` and `_is_valid_task_title()` in `kanban_update.py`.
*   **Validation:** Titles must be >= 6 characters and not match "junk" patterns (e.g., "ok", "received").

### 2. Planning (Zhongshu)
The `zhongshu` agent decomposes the edict into a structured plan.
*   **Transitions:** `Zhongshu` -> `Menxia`.
*   **Event:** `TOPIC_TASK_PLANNING_COMPLETE`.

### 3. Review Gate (Menxia)
The `menxia` agent acts as a quality gate with veto power (封驳).
*   **Logic:** Can approve to `Assigned` or reject back to `Zhongshu`.
*   **Review Dimensions:** Assessment against 4 standard dimensions (Accuracy, Completeness, Feasibility, Security).

### 4. Execution (Ministries)
The `shangshu` agent dispatches tasks to specific ministries (`hubu`, `libu`, etc.).
*   **State:** `Doing`.
*   **Progress Tracking:** Agents call `kanban_update.py progress` or the backend equivalent to append to `progress_log` and update `todos`.

### 5. Final Review & Completion
Results are aggregated by `shangshu` in the `Review` state.
*   **PendingConfirm:** If user intervention is required, the task moves to `PendingConfirm`.
*   **Terminal:** Reaching `Done` triggers `TOPIC_TASK_COMPLETED`.

**Sources:** [edict/backend/app/services/task_service.py:39-104](), [scripts/kanban_update.py:82-168](), [edict/backend/app/models/task.py:34-54]()

---

## Metadata and Progress Tracking

### Progress Log Structure
The `progress_log` enables high-frequency updates without state transitions.

```python
# Data structure in Task model (edict/backend/app/models/task.py:117)
# progress_log = JSONB: [{at, agent, text, tokens, cost, elapsed}]
```

### Todo Management
Tasks maintain a `todos` list for fine-grained progress monitoring.
*   **Status:** `not-started`, `in-progress`, `completed`.
*   **CLI Command:** `python3 kanban_update.py todo <id> <todo_id> <title> <status>`.

**Sources:** [scripts/kanban_update.py:400-436](), [edict/backend/app/models/task.py:118]()

---

## Agent Permission Matrix (State Control)

The system restricts which agents can execute specific state machine commands to prevent unauthorized workflow jumps.

| Agent | Role | Permitted Commands |
|-------|------|-------------------|
| `taizi` | Coordination | `create`, `state`, `flow`, `progress`, `todo` |
| `zhongshu` | Coordination | `state`, `flow`, `progress`, `todo`, `delegate` |
| `menxia` | Coordination | `state`, `flow`, `progress`, `todo`, `confirm` |
| `shangshu` | Coordination | `state`, `flow`, `progress`, `todo`, `confirm`, `delegate` |
| `hubu/libu/...` | Execution | `progress`, `todo`, `done`, `block` |

**Sources:** [scripts/kanban_update.py:162-174](), [scripts/kanban_update.py:176-188]()

---

# Page: Agent Permission Matrix

# Agent Permission Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [agents/GLOBAL.md](agents/GLOBAL.md)
- [agents/groups/sansheng.md](agents/groups/sansheng.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)
- [dashboard/auth.py](dashboard/auth.py)
- [edict.service](edict.service)
- [edict.sh](edict.sh)
- [edict/backend/app/models/__init__.py](edict/backend/app/models/__init__.py)

</details>



This page documents the inter-agent communication control mechanism in the Edict system. The permission matrix defines which agents may send messages to which other agents, enforcing the hierarchical Three Departments and Six Ministries (三省六部) architecture.

The permission system operates through three layers:

1.  **Registration Layer**: `install.sh` writes `subagents.allowAgents` arrays to `~/.openclaw/openclaw.json` [install.sh:137-149]().
2.  **Synchronization Layer**: `sync_agent_config.py` propagates permissions to `data/agent_config.json` every 15 seconds [scripts/sync_agent_config.py:100-111]().
3.  **Enforcement Layer**: OpenClaw Gateway validates all inter-agent messages against the allowlist.

For the broader task lifecycle that depends on these permissions, see page [3.2](). For individual agent roles and behaviors, see page [6]().

---

## Overview

The Edict system enforces a strict communication hierarchy that prevents agents from bypassing workflow stages. Each agent has an explicit **allowlist** (`allowAgents`) defining which other agents it may message [README_EN.md:125-125](). The OpenClaw Gateway rejects any message sent to an agent not in the caller's allowlist.

This design prevents scenarios such as:
*   Ministries (六部) coordinating directly without going through `shangshu` (尚书省) [agents/shangshu/SOUL.md:5-5]().
*   `zhongshu` (中书省) dispatching directly to ministries, bypassing `menxia` (门下省) review [agents/zhongshu/SOUL.md:53-55]().
*   `taizi` (太子) sending tasks to anyone except `zhongshu`.

The permission data flows through two configuration files:

| File | Purpose | Written By | Read By |
| :--- | :--- | :--- | :--- |
| `~/.openclaw/openclaw.json` | OpenClaw runtime config | `install.sh` | OpenClaw Gateway, `sync_agent_config.py` |
| `data/agent_config.json` | Dashboard config | `sync_agent_config.py` | `dashboard/server.py`, frontend UI |

Sources: [install.sh:137-149](), [scripts/sync_agent_config.py:100-111]()

---

## Permission Matrix

The following table shows the complete agent permission matrix as registered by `install.sh` at lines 137-149.

| Agent ID | Role | `allowAgents` (May Message) | Rationale |
| :--- | :--- | :--- | :--- |
| `taizi` | 太子 (Crown Prince) | `["zhongshu"]` | Forwards valid tasks to planning dept only |
| `zhongshu` | 中书省 (Planning) | `["menxia", "shangshu"]` | Submits plans to review; coordinates with dispatch |
| `menxia` | 门下省 (Review) | `["shangshu", "zhongshu"]` | Approves to dispatch; rejects back to planning (封驳) |
| `shangshu` | 尚书省 (Dispatch) | `["zhongshu", "menxia", "hubu", "libu", "bingbu", "xingbu", "gongbu", "libu_hr"]` | Coordinates with planning/review; dispatches to all ministries |
| `hubu` | 户部 (Revenue) | `["shangshu"]` | Reports results back to dispatch only |
| `libu` | 礼部 (Rites) | `["shangshu"]` | Reports results back to dispatch only |
| `bingbu` | 兵部 (War) | `["shangshu"]` | Reports results back to dispatch only |
| `xingbu` | 刑部 (Justice) | `["shangshu"]` | Reports results back to dispatch only |
| `gongbu` | 工部 (Works) | `["shangshu"]` | Reports results back to dispatch only |
| `libu_hr` | 吏部 (Personnel) | `["shangshu"]` | Reports results back to dispatch only |
| `zaochao` | 早朝官 (Briefing) | `[]` | Standalone news aggregation; no inter-agent dispatch |

**Key Design Principles:**

1.  **Vertical Communication Only**: Ministries (六部 + 吏部) can only report to `shangshu`. Direct ministry-to-ministry communication is forbidden [agents/shangshu/SOUL.md:35-41]().
2.  **Review Loop**: `menxia` ↔ `zhongshu` bidirectional link enables the plan rejection cycle (up to 3 iterations) [agents/menxia/SOUL.md:93-93]().
3.  **No Bypass**: `zhongshu` cannot dispatch directly to ministries; must go through `menxia` approval first [agents/zhongshu/SOUL.md:5-5]().
4.  **Coordination Uplinks**: `shangshu` may message `zhongshu` and `menxia` for status updates and clarifications [agents/shangshu/SOUL.md:41-41]().
5.  **Isolated Agent**: `zaochao` has no outbound permissions; operates independently.

Sources: [install.sh:137-149](), [agents/groups/sansheng.md:9-15](), [agents/zhongshu/SOUL.md:5-5]()

---

## Communication Graph

**Figure: Agent Communication Directed Graph (allowAgents)**

```mermaid
graph TB
    taizi["taizi"]
    zhongshu["zhongshu"]
    menxia["menxia"]
    shangshu["shangshu"]
    
    subgraph ministries["Six Ministries + Personnel"]
        hubu["hubu"]
        libu["libu"]
        bingbu["bingbu"]
        xingbu["xingbu"]
        gongbu["gongbu"]
        libu_hr["libu_hr"]
    end
    
    zaochao["zaochao<br/>(isolated)"]

    taizi -->|"may message"| zhongshu
    zhongshu -->|"may message"| menxia
    zhongshu -->|"may message"| shangshu
    menxia -->|"rejection loop"| zhongshu
    menxia -->|"approval"| shangshu
    shangshu -->|"coordination"| zhongshu
    shangshu -->|"coordination"| menxia
    shangshu -->|"dispatch"| hubu
    shangshu -->|"dispatch"| libu
    shangshu -->|"dispatch"| bingbu
    shangshu -->|"dispatch"| xingbu
    shangshu -->|"dispatch"| gongbu
    shangshu -->|"dispatch"| libu_hr
    hubu -->|"report"| shangshu
    libu -->|"report"| shangshu
    bingbu -->|"report"| shangshu
    xingbu -->|"report"| shangshu
    gongbu -->|"report"| shangshu
    libu_hr -->|"report"| shangshu
```

This diagram represents the `allowAgents` arrays as directed edges. An arrow from A → B means B is in A's `allowAgents` list. Note that ministries have no outbound edges except back to `shangshu`, and `zaochao` is completely isolated.

Sources: [install.sh:137-149](), [agents/groups/sansheng.md:11-15]()

---

## Data Storage and Propagation

Permissions are stored in two JSON files with different schemas:

| File Path | JSON Path | Purpose | Writer | Readers |
| :--- | :--- | :--- | :--- | :--- |
| `~/.openclaw/openclaw.json` | `agents.list[].subagents.allowAgents` | OpenClaw runtime config | `install.sh` (line 137-169) | OpenClaw Gateway, `sync_agent_config.py` |
| `data/agent_config.json` | `agents[].allowAgents` | Dashboard-facing config | `sync_agent_config.py` (line 109) | `dashboard/server.py`, React frontend |

**Figure: Permission Data Propagation Pipeline**

```mermaid
graph TB
    subgraph "Installation Phase"
        install["install.sh<br/>register_agents()<br/>lines 124-173"]
    end
    
    subgraph "OpenClaw Runtime"
        openclaw_json["~/.openclaw/openclaw.json<br/>agents.list[].subagents.allowAgents"]
        gateway["OpenClaw Gateway<br/>(message validation)"]
    end
    
    subgraph "Data Sync Loop (15s)"
        run_loop["scripts/run_loop.sh"]
        sync_script["sync_agent_config.py<br/>main() line 92<br/>flattens to allowAgents"]
    end
    
    subgraph "Dashboard Layer"
        agent_config["data/agent_config.json<br/>agents[].allowAgents"]
        server["dashboard/server.py<br/>GET /api/agent-config"]
        frontend["React Frontend<br/>AgentConfig.tsx"]
    end

    install -->|"writes JSON"| openclaw_json
    openclaw_json -->|"enforces"| gateway
    openclaw_json -->|"read"| sync_script
    run_loop -->|"calls every 15s"| sync_script
    sync_script -->|"atomic_json_write"| agent_config
    agent_config -->|"HTTP GET"| server
    server -->|"JSON response"| frontend
```

The key transformation occurs at `[scripts/sync_agent_config.py:109]()`, which flattens the nested `subagents.allowAgents` structure into a top-level `allowAgents` array for dashboard consumption.

Sources: [install.sh:137-169](), [scripts/sync_agent_config.py:92-111](), [scripts/run_loop.sh:27-37]()

---

## Registration via `install.sh`

The `install.sh` script contains an embedded Python block at lines 131-170 that performs agent registration. The registration logic:

1.  Reads existing `~/.openclaw/openclaw.json`.
2.  Defines the `AGENTS` array with 11 agent entries (lines 137-149).
3.  Checks if each agent ID already exists.
4.  Appends new agents to `agents.list[]` with the structure:
    ```json
    {
      "id": "agent_id",
      "workspace": "~/.openclaw/workspace-agent_id",
      "subagents": {
        "allowAgents": ["target1", "target2", ...]
      }
    }
    ```
5.  Writes updated JSON back to `openclaw.json`.

The registration is **idempotent**: existing agents are skipped (line 164: `print(f'  ~ exists: {ag_id} (skipped)')`), preventing accidental overwrites on re-installation.

**Python Code Structure:**

```python
# install.sh lines 137-149
AGENTS = [
  {"id": "taizi",    "subagents": {"allowAgents": ["zhongshu"]}},
  {"id": "zhongshu", "subagents": {"allowAgents": ["menxia", "shangshu"]}},
  {"id": "menxia",   "subagents": {"allowAgents": ["shangshu", "zhongshu"]}},
  {"id": "shangshu", "subagents": {"allowAgents": ["zhongshu", "menxia", "hubu", "libu", "bingbu", "xingbu", "gongbu", "libu_hr"]}},
  {"id": "hubu",     "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "libu",     "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "bingbu",   "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "xingbu",   "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "gongbu",   "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "libu_hr",  "subagents": {"allowAgents": ["shangshu"]}},
  {"id": "zaochao",  "subagents": {"allowAgents": []}},
]
```

Each agent also gets a workspace directory created at `~/.openclaw/workspace-{agent_id}` (line 159), and the workspace path is written to `openclaw.json` for OpenClaw Gateway to locate the agent's `SOUL.md` and skills.

Sources: [install.sh:124-173]()

---

## Propagation via `sync_agent_config.py`

The `sync_agent_config.py` script runs every 15 seconds (via `run_loop.sh` line 36) to extract agent metadata from `openclaw.json` and produce `data/agent_config.json`.

**Key Code Flow:**

1.  **Read OpenClaw Config** (line 92):
    ```python
    oc_cfg = json.loads(oc_cfg_path.read_text())
    ```
2.  **Extract Agent List** (line 95):
    ```python
    agents_list = oc_cfg.get('agents', {}).get('list', [])
    ```
3.  **Flatten allowAgents** (line 109):
    ```python
    'allowAgents': ag.get('subagents', {}).get('allowAgents', []),
    ```
4.  **Write Dashboard Config** (line 149):
    ```python
    atomic_json_write(DATA / 'agent_config.json', result)
    ```

**Figure: sync_agent_config.py Data Transformation**

```mermaid
graph LR
    subgraph "Input: openclaw.json"
        input["agents.list[]<br/>{<br/>  id: 'zhongshu',<br/>  workspace: '...',<br/>  subagents: {<br/>    allowAgents: ['menxia', 'shangshu']<br/>  }<br/>}"]
    end
    
    subgraph "Transform: sync_agent_config.py"
        read["line 92: read openclaw.json"]
        extract["line 95: get agents.list"]
        flatten["line 109: flatten subagents.allowAgents"]
        write["line 149: atomic_json_write"]
    end
    
    subgraph "Output: agent_config.json"
        output["agents[]<br/>{<br/>  id: 'zhongshu',<br/>  allowAgents: ['menxia', 'shangshu'],<br/>  workspace: '...',<br/>  skills: [...],<br/>  model: '...'<br/>}"]
    end

    input --> read
    read --> extract
    extract --> flatten
    flatten --> write
    write --> output
```

**Fallback Mechanism (EXTRA_AGENTS):**

For backward compatibility and initial setup scenarios, the script defines `EXTRA_AGENTS` (lines 113-137) with hardcoded `allowAgents`:

| Fallback Agent | Hardcoded `allowAgents` | Reason |
| :--- | :--- | :--- |
| `taizi` | `["zhongshu"]` | In case not yet in `openclaw.json` |
| `main` | `["zhongshu","menxia","shangshu","hubu","libu","bingbu","xingbu","gongbu","libu_hr"]` | Legacy compatibility (pre-v1.2) |
| `zaochao` | `[]` | Isolated agent |
| `libu_hr` | `["shangshu"]` | Ministry pattern |

Sources: [scripts/sync_agent_config.py:92-149](), [scripts/run_loop.sh:36]()

---

## Runtime Enforcement

The OpenClaw Gateway enforces permissions at the message-passing layer. When an agent attempts to send a message to another agent, the Gateway checks the sender's `subagents.allowAgents` array in `~/.openclaw/openclaw.json`. If the target agent is not in the allowlist, the message is rejected.

### 1. Gateway-Level Enforcement (Primary)

The OpenClaw Gateway validates all inter-agent messages before routing. This enforcement uses the `subagents.allowAgents` field directly from `openclaw.json`.

**Figure: Gateway Permission Check Flow**

```mermaid
sequenceDiagram
    participant agent_a as "Agent A<br/>(e.g. zhongshu)"
    participant gateway as "OpenClaw Gateway<br/>(message router)"
    participant config as "~/.openclaw/openclaw.json"
    participant agent_b as "Agent B<br/>(e.g. hubu)"

    agent_a->>gateway: "send_message(to='hubu', content='...')"
    gateway->>config: "read agents.list[id='zhongshu'].subagents.allowAgents"
    config-->>gateway: "['menxia', 'shangshu']"
    gateway->>gateway: "is 'hubu' in allowAgents?"
    alt "Target in allowAgents"
        gateway->>agent_b: "route message"
        agent_b-->>gateway: "ack"
        gateway-->>agent_a: "success"
    else "Target NOT in allowAgents"
        gateway-->>agent_a: "ERROR: permission denied"
        Note over gateway: "Message blocked<br/>not delivered"
    end
```

### 2. Protocol Enforcement (Subagent Pattern)

The architecture uses a `subagent` pattern for internal coordination. Agents like `menxia` and `shangshu` are called as subagents by `zhongshu`.

*   **Zhongshu (Planning)**: Must call `menxia` for review, then `shangshu` for execution [agents/zhongshu/SOUL.md:5-5]().
*   **Menxia (Review)**: Acts as a quality gate; results are returned directly to the caller (`zhongshu`) [agents/menxia/SOUL.md:3-3]().
*   **Shangshu (Dispatch)**: Acts as a subagent to `zhongshu`, dispatching tasks to ministries and returning a summary [agents/shangshu/SOUL.md:3-5]().

Sources: [agents/zhongshu/SOUL.md:43-60](), [agents/menxia/SOUL.md:1-10](), [agents/shangshu/SOUL.md:1-7]()

---

## Permission Enforcement Examples

| Scenario | From Agent | To Agent | Allowed? | Reason |
| :--- | :--- | :--- | :--- | :--- |
| **Normal Planning Flow** | `zhongshu` | `menxia` | ✅ Yes | `menxia` ∈ `zhongshu.allowAgents` |
| **Review Approval** | `menxia` | `shangshu` | ✅ Yes | `shangshu` ∈ `menxia.allowAgents` |
| **Plan Rejection (封驳)** | `menxia` | `zhongshu` | ✅ Yes | `zhongshu` ∈ `menxia.allowAgents` (rejection loop) |
| **Ministry Dispatch** | `shangshu` | `bingbu` | ✅ Yes | `bingbu` ∈ `shangshu.allowAgents` |
| **Result Reporting** | `bingbu` | `shangshu` | ✅ Yes | `shangshu` ∈ `bingbu.allowAgents` |
| **Coordination Callback** | `shangshu` | `zhongshu` | ✅ Yes | `zhongshu` ∈ `shangshu.allowAgents` |
| **Invalid: Ministry Cross-Talk** | `bingbu` | `libu` | ❌ No | `libu` ∉ `bingbu.allowAgents` |
| **Invalid: Skip Review Gate** | `zhongshu` | `hubu` | ❌ No | `hubu` ∉ `zhongshu.allowAgents` |

Sources: [install.sh:137-149](), [agents/groups/sansheng.md:7-15](), [agents/shangshu/SOUL.md:17-25]()

---

# Page: Dashboard System (军机处看板)

# Dashboard System (军机处看板)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/dist/assets/index-DQ-p_wPk.js](dashboard/dist/assets/index-DQ-p_wPk.js)
- [dashboard/dist/index.html](dashboard/dist/index.html)
- [dashboard/server.py](dashboard/server.py)
- [edict/frontend/src/App.tsx](edict/frontend/src/App.tsx)
- [edict/frontend/src/api.ts](edict/frontend/src/api.ts)
- [edict/frontend/src/components/ModelConfig.tsx](edict/frontend/src/components/ModelConfig.tsx)
- [edict/frontend/src/index.css](edict/frontend/src/index.css)
- [edict/frontend/src/store.ts](edict/frontend/src/store.ts)

</details>



The Dashboard System is the real-time monitoring and control interface for the Edict multi-agent system. It provides a web-based UI served on port 7891 that allows users to view task status, monitor agent activity, manage configurations, and manually intervene when tasks stall. The system consists of a Python HTTP backend ([dashboard/server.py]()) and a React frontend ([dashboard/dist/]()).

**Scope**: This page covers the overall dashboard architecture, data flow, and integration points. For detailed API documentation, see [Dashboard Backend API (server.py)](#4.1). For frontend UI components and panels, see [Dashboard Frontend (dashboard.html and React UI)](#4.2). For activity tracking mechanisms, see [Real-time Monitoring and Activity Tracking](#4.3). For automatic retry and recovery features, see [Task Scheduler and Auto-Recovery](#4.4).

---

## Architecture Overview

The dashboard operates as a standalone HTTP server that bridges user interactions with the underlying data layer and agent orchestration system. It runs independently of the OpenClaw Gateway but reads and writes to shared JSON files in the `data/` directory.

### Natural Language to Code Mapping
The following diagram maps high-level dashboard features to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TASK_MGMT["Task Management"]
        AGENT_CTRL["Agent Control"]
        MODEL_CFG["Model Configuration"]
        COURT_DEBATE["Court Discussion"]
    end

    subgraph "Code Entity Space (dashboard/server.py)"
        API_TASK["handle_task_action()<br/>handle_create_task()"]
        API_AGENT["wake_agent()<br/>get_agents_status()"]
        API_MODEL["handle_set_model()"]
        API_COURT["cd_create()<br/>cd_advance()"]
        
        DATA_TASKS["tasks_source.json"]
        DATA_CFG["agent_config.json"]
    end

    TASK_MGMT -.-> API_TASK
    AGENT_CTRL -.-> API_AGENT
    MODEL_CFG -.-> API_MODEL
    COURT_DEBATE -.-> API_COURT

    API_TASK --> DATA_TASKS
    API_MODEL --> DATA_CFG
```
**Sources**: [dashboard/server.py:200-210](), [dashboard/server.py:817-825](), [dashboard/server.py:2443-2450](), [dashboard/server.py:29-34]()

### System Component Diagram
The dashboard server manages various data sources and external script triggers.

```mermaid
graph TB
    subgraph "User Interface"
        BROWSER["Browser<br/>(localhost:7891)"]
    end
    
    subgraph "Dashboard Server (server.py)"
        HANDLER["Handler<br/>(BaseHTTPRequestHandler)"]
        
        subgraph "GET Endpoints"
            GET_STATUS["/api/live-status"]
            GET_CONFIG["/api/agent-config"]
            GET_STATS["/api/officials-stats"]
            GET_ACTIVITY["/api/task-activity/{id}"]
        end
        
        subgraph "POST Endpoints"
            POST_CREATE["/api/create-task"]
            POST_ACTION["/api/task-action"]
            POST_MODEL["/api/set-model"]
            POST_SCAN["/api/scheduler-scan"]
        end
    end
    
    subgraph "Data Layer"
        TASKS["tasks_source.json"]
        LIVE["live_status.json"]
        AGENT_CFG["agent_config.json"]
    end
    
    subgraph "Integration Points"
        REFRESH_SCRIPT["refresh_live_data.py"]
        SYNC_SCRIPT["sync_agent_config.py"]
        GATEWAY["OpenClaw Gateway"]
    end
    
    BROWSER --> HANDLER
    HANDLER --> GET_STATUS & GET_CONFIG & POST_CREATE & POST_ACTION
    
    GET_STATUS --> LIVE
    GET_CONFIG --> AGENT_CFG
    
    POST_CREATE & POST_ACTION --> TASKS
    TASKS --> REFRESH_SCRIPT
    REFRESH_SCRIPT --> LIVE
```
**Sources**: [dashboard/server.py:6-13](), [dashboard/server.py:54-58](), [dashboard/server.py:148-160]()

---

## Data Flow and Synchronization

The dashboard implements a hybrid synchronization model: **read operations** are direct file reads with no caching, while **write operations** use atomic file locks and trigger background refresh scripts.

```mermaid
sequenceDiagram
    participant Browser
    participant Handler as server.py Handler
    participant FileOps as file_lock.py
    participant TasksDB as tasks_source.json
    participant RefreshScript as refresh_live_data.py
    
    Browser->>Handler: POST /api/task-action
    Handler->>FileOps: atomic_json_update()
    FileOps->>TasksDB: Lock and Write
    Handler->>Handler: Spawn background thread
    Handler-->>Browser: {ok: true}
    
    par Background refresh
        Handler->>RefreshScript: subprocess.run()
        RefreshScript->>TasksDB: Read all tasks
    end
```
**Sources**: [dashboard/server.py:163-177](), [dashboard/server.py:148-160](), [dashboard/server.py:27-28]()

---

## Core Subsystems

### Task Management
The dashboard allows for the full lifecycle management of "Edicts" (tasks with `JJC-` prefix).
*   **Creation**: `handle_create_task` processes new task payloads.
*   **State Control**: Users can manually stop, cancel, or resume tasks via `handle_task_action`.
*   **Review Gates**: The `handle_review_action` endpoint allows for manual approval or rejection at the Menxia (门下省) stage.

**Sources**: [dashboard/server.py:200-205](), [edict/frontend/src/store.ts:60-62]()

### Configuration Management
The dashboard provides a hot-swapping interface for agent LLM models.
*   **Model Switching**: `handle_set_model` writes to `pending_model_changes.json`, which is then processed to update the gateway.
*   **Dispatch Channels**: Users can toggle between notification channels (e.g., Feishu, Telegram) via `set_dispatch_channel`.

**Sources**: [dashboard/server.py:2443-2467](), [edict/frontend/src/components/ModelConfig.tsx:134-156]()

### Multi-Agent Court Discussion (朝堂议政)
A unique feature allowing for structured debate between multiple agents.
*   **Session Management**: Controlled via `court_discuss.py` utilities imported into the server.
*   **Interaction**: Supports advancing discussions with user input or imperial decrees.

**Sources**: [dashboard/server.py:29-34](), [edict/frontend/src/api.ts:99-110]()

---

## Security and Validation

The dashboard implements multiple security layers:
*   **Input Validation**: Uses `_SAFE_NAME_RE` to validate agent and skill names. [dashboard/server.py:52]()
*   **CORS Protection**: Restricts access to specific origins (localhost/Vite dev server). [dashboard/server.py:79-90]()
*   **Path Traversal Protection**: Validates skill paths to ensure they stay within project boundaries. [dashboard/server.py:183-200]()
*   **Title Sanitization**: Automatically cleans LLM-generated titles to remove "junk" responses like "OK" or "Received". [dashboard/server.py:524-528]()

---

## Next Steps

For detailed information on specific dashboard subsystems, see:

- [Dashboard Backend API (server.py)](#4.1) — Complete API reference for all REST endpoints
- [Dashboard Frontend (dashboard.html and React UI)](#4.2) — Documentation of UI components and state management
- [Real-time Monitoring and Activity Tracking](#4.3) — Deep dive into live activity feeds and polling
- [Task Scheduler and Auto-Recovery](#4.4) — Documentation of automatic retry and recovery mechanisms

**Sources**: [dashboard/server.py:1-13](), [edict/frontend/src/App.tsx:84-93]()

---

# Page: Dashboard Backend API (server.py)

# Dashboard Backend API (server.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [scripts/file_lock.py](scripts/file_lock.py)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)

</details>



## Purpose and Scope

`dashboard/server.py` is the HTTP backend for the 军机处 (JJC) dashboard. It listens on port `7891` and serves three categories of functionality: static file delivery (the React frontend build), a REST API consumed by the dashboard UI, and a scheduler scan endpoint called by background loops every 15 seconds.

This document covers all routes, request/response shapes, the per-task scheduler embedded in `tasks_source.json`, atomic file I/O primitives, and subprocess calls made during request handling.

Sources: [dashboard/server.py:1-13](), [dashboard/server.py:47-51]()

---

## Server Configuration

The server is built on Python's `http.server.BaseHTTPRequestHandler`. Key module-level constants and path definitions ensure it can locate both the legacy `dashboard.html` and the modern React `dist` assets.

| Symbol | Value | Purpose |
|---|---|---|
| Default port | `7891` | Overridable via `--port` [dashboard/server.py:47]() |
| `MAX_REQUEST_BODY` | `1 MB` | Byte cap on POST body reads [dashboard/server.py:45]() |
| `OCLAW_HOME` | `~/.openclaw` | OpenClaw runtime root [dashboard/server.py:44]() |
| `BASE` | `dashboard/` | Directory of server.py [dashboard/server.py:54]() |
| `DIST` | `dashboard/dist/` | React build output [dashboard/server.py:55]() |
| `DATA` | `data/` | Shared JSON store [dashboard/server.py:56]() |
| `_SAFE_NAME_RE` | `^[a-zA-Z0-9_\-\u4e00-\u9fff]+$` | Regex for agent/skill name validation [dashboard/server.py:52]() |

The server handles CORS by checking the `Origin` header against `_DEFAULT_ORIGINS` (which includes localhost and Vite dev server ports) or an optional `ALLOWED_ORIGIN` set via command line.

Sources: [dashboard/server.py:44-58](), [dashboard/server.py:79-90]()

---

## Request Routing Overview

The diagram below maps the primary HTTP routes to their internal handler functions and the corresponding data entities in the "Code Entity Space".

**Diagram: Route to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["Task Creation"]
        T2["Task Action"]
        T3["Agent Control"]
        T4["Skill Management"]
    end

    subgraph "REST Endpoints (server.py)"
        R1["POST /api/create-task"]
        R2["POST /api/task-action"]
        R3["POST /api/review-action"]
        R4["POST /api/wake-agent"]
        R5["POST /api/add-skill"]
    end

    subgraph "Code Entities"
        F1["handle_create_task()"]
        F2["handle_task_action()"]
        F3["handle_review_action()"]
        F4["wake_agent()"]
        F5["add_skill_to_agent()"]
        D1[("tasks_source.json")]
        D2[("agent_config.json")]
    end

    T1 --> R1 --> F1 --> D1
    T2 --> R2 --> F2 --> D1
    T2 --> R3 --> F3 --> D1
    T3 --> R4 --> F4
    T4 --> R5 --> F5 --> D2
```

Sources: [dashboard/server.py:6-13](), [dashboard/server.py:100-146](), [dashboard/server.py:526-599](), [dashboard/server.py:602-652]()

---

## Task Management Endpoints

### `POST /api/create-task`
Creates a new JJC task and immediately dispatches it to the `taizi` agent for triage.

**Processing steps in `handle_create_task()`:**
1. Strips `Conversation info` metadata and common command prefixes like `传旨:` [dashboard/server.py:539-548]().
2. Validates title length (min 10) and filters against `_JUNK_TITLES` [dashboard/server.py:550-562]().
3. Generates `task_id` (e.g., `JJC-20240520-001`) by scanning existing tasks for the day [dashboard/server.py:564-577]().
4. Writes the task with initial state `Taizi` and organization `太子` [dashboard/server.py:579-591]().
5. Calls `dispatch_for_state()` to trigger the agent process [dashboard/server.py:598]().

### `POST /api/task-action`
Stops, cancels, or resumes a task by updating its state and logging the transition.

| Action | New State | prev_state behavior |
|---|---|---|
| `stop` | `Blocked` | Saves current state to `_prev_state` [dashboard/server.py:117-119]() |
| `cancel` | `Cancelled` | Saves current state to `_prev_state` [dashboard/server.py:123-125]() |
| `resume` | Restored | Returns to `_prev_state` or defaults to `Doing` [dashboard/server.py:129-133]() |

Sources: [dashboard/server.py:100-146](), [dashboard/server.py:526-599]()

---

## Agent and Skill Management

### Agent Status (`GET /api/agents-status`)
Aggregates status from multiple sources to determine if an agent is active.
- **Gateway:** Checked via `pgrep` and an HTTP probe to port `18789` [dashboard/server.py:660-671]().
- **Process:** Checks for running `openclaw` processes matching the agent ID [dashboard/server.py:716-724]().
- **Sessions:** Reads `sessions.json` in the agent's runtime directory to find the last activity timestamp [dashboard/server.py:734-754]().

### Skill Management
The API supports local and remote skill lifecycle management.

| Endpoint | Function | File Operation |
|---|---|---|
| `GET /api/skill-content` | `read_skill_content` | Reads `SKILL.md` from agent workspace [dashboard/server.py:188]() |
| `POST /api/add-skill` | `add_skill_to_agent` | Creates skill directory and template [dashboard/server.py:215]() |
| `POST /api/add-remote-skill` | `add_remote_skill` | Downloads skill from URL/file and writes `.source.json` [dashboard/server.py:251]() |

Sources: [dashboard/server.py:188-478](), [dashboard/server.py:655-818]()

---

## Atomic File I/O and Concurrency

To prevent race conditions between the HTTP server and background sync scripts (like `kanban_update.py`), the server uses a file-locking utility.

**Diagram: Atomic Update Flow**

```mermaid
sequenceDiagram
    participant S as server.py
    participant L as file_lock.py
    participant F as tasks_source.json
    
    S->>L: atomic_json_update(path, modifier)
    L->>F: Acquire Exclusive Lock (.lock file)
    L->>F: Read JSON content
    L->>S: Execute modifier(data)
    S-->>L: Return modified data
    L->>F: Write to {path}.tmp
    L->>F: os.replace(.tmp, .json)
    L->>F: Release Lock
```

- **`atomic_json_read`**: Uses a shared lock (`LOCK_SH`) for safe concurrent reads [scripts/file_lock.py:63-76]().
- **`atomic_json_update`**: Uses an exclusive lock (`LOCK_EX`) and a temporary file rename pattern to ensure the write is atomic [scripts/file_lock.py:79-115]().

Sources: [scripts/file_lock.py:32-115](), [dashboard/server.py:163-177]()

---

## Scheduler and Auto-Recovery

The server includes a passive scheduler triggered by `POST /api/scheduler-scan`. It identifies "stalled" tasks where no progress has been made within a defined threshold (default 180s).

### Escalation Policy
If a task is stalled, the scheduler follows a tiered recovery strategy:
1. **Retry (Level 0):** Re-dispatches the task to the current agent [dashboard/server.py:906-913]().
2. **Escalate (Level 1):** Wakes `menxia` (Review Department) to investigate [dashboard/server.py:917-923]().
3. **Escalate (Level 2):** Wakes `shangshu` (Dispatch Department) for high-level intervention [dashboard/server.py:917-923]().

The scheduler state is persisted within the task object under the `_scheduler` key [dashboard/server.py:862-888]().

Sources: [dashboard/server.py:862-958](), [dashboard/server.py:983-1035]()

---

## Security and Validation

- **Path Traversal:** The `read_skill_content` and `add_remote_skill` functions verify that resolved paths remain within the `OCLAW_HOME` or project root boundaries [dashboard/server.py:199-203](), [dashboard/server.py:325-331]().
- **SSRF Protection:** `validate_url` (from `utils.py`) is used to ensure remote skill and webhook URLs use safe protocols and allowed domains [dashboard/server.py:258](), [dashboard/server.py:494]().
- **Input Sanitization:** Task titles are stripped of potential prompt-injection prefixes and metadata before processing [dashboard/server.py:539-548]().

Sources: [dashboard/server.py:52](), [dashboard/server.py:199-203](), [dashboard/server.py:539-548](), [scripts/utils.py:33-54]()

---

# Page: Dashboard Frontend (dashboard.html and React UI)

# Dashboard Frontend (dashboard.html and React UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/dist/assets/index-DQ-p_wPk.js](dashboard/dist/assets/index-DQ-p_wPk.js)
- [dashboard/dist/index.html](dashboard/dist/index.html)
- [dashboard/server.py](dashboard/server.py)
- [edict/frontend/src/App.tsx](edict/frontend/src/App.tsx)
- [edict/frontend/src/api.ts](edict/frontend/src/api.ts)
- [edict/frontend/src/components/ModelConfig.tsx](edict/frontend/src/components/ModelConfig.tsx)
- [edict/frontend/src/components/SessionsPanel.tsx](edict/frontend/src/components/SessionsPanel.tsx)
- [edict/frontend/src/components/TaskModal.tsx](edict/frontend/src/components/TaskModal.tsx)
- [edict/frontend/src/index.css](edict/frontend/src/index.css)
- [edict/frontend/src/store.ts](edict/frontend/src/store.ts)
- [edict/frontend/src/time.ts](edict/frontend/src/time.ts)

</details>



The Edict system provides two frontend implementations: a legacy monolithic `dashboard.html` and a modern React-based single-page application (SPA). Both serve as the control interface for the "Three Departments & Six Ministries" (三省六部) multi-agent system, providing real-time monitoring, task management, and agent configuration.

---

## 1. Overview and Architecture

The dashboard serves as the "Grand Council" (军机处) interface. It visualizes the task pipeline, agent health, and system statistics.

### Implementation Variants
| Feature | Legacy Dashboard (`dashboard.html`) | Modern React UI (`edict/frontend`) |
| :--- | :--- | :--- |
| **Tech Stack** | Vanilla JS, CSS, HTML (Monolithic) | React, TypeScript, Vite, Zustand, Tailwind |
| **State Management** | Global variables & `innerHTML` | Zustand Store (`store.ts`) |
| **API Client** | Native `fetch()` helpers | Structured API layer (`api.ts`) |
| **Build Process** | None (Static file) | Vite build pipeline (`npm run build`) |

### Data Flow Pattern
Both frontends follow a polling-based unidirectional data flow:
1.  **Trigger**: A 5-second interval timer (polling) or user interaction.
2.  **Request**: Fetch data from `dashboard/server.py` endpoints (e.g., `/api/live-status`).
3.  **Update**: Store response in global state (React: Zustand; Legacy: `liveStatus` variable).
4.  **Render**: UI components re-render based on state changes.

Sources: [dashboard/dashboard.html:1-20](), [edict/frontend/src/store.ts:1-6](), [edict/frontend/src/api.ts:1-10]()

---

## 2. React UI Implementation (Modern)

The React frontend is located in `edict/frontend` and provides a modular component architecture.

### Component Hierarchy and Routing
The application is structured into functional panels managed by a tab system.

```mermaid
graph TD
    subgraph "App Root [App.tsx]"
        HDR["Header (Sync Status, Edict Count)"]
        TAB["Tab Navigation [TAB_DEFS]"]
        MODAL["TaskModal.tsx (Detail View)"]
        TOAST["Toaster.tsx"]
    end

    subgraph "Panels (Conditional Rendering)"
        P1["EdictBoard.tsx (Task Kanban)"]
        P2["CourtDiscussion.tsx (Group Chat)"]
        P3["MonitorPanel.tsx (Agent Status)"]
        P4["OfficialPanel.tsx (Leaderboard)"]
        P5["ModelConfig.tsx (LLM Settings)"]
        P6["SessionsPanel.tsx (Sub-tasks)"]
    end

    App.tsx --> HDR
    App.tsx --> TAB
    TAB -->|activeTab| P1
    TAB -->|activeTab| P2
    TAB -->|activeTab| P3
    App.tsx --> MODAL
```
Sources: [edict/frontend/src/App.tsx:18-101](), [edict/frontend/src/store.ts:88-99]()

### State Management (Zustand)
The `useStore` hook manages all shared state, including `liveStatus`, `agentConfig`, and `activeTab`.

*   **Polling Logic**: `startPolling()` initiates a 5-second loop calling `loadAll()` to refresh `liveStatus` [edict/frontend/src/store.ts:2-6]().
*   **Pipeline Definition**: The `PIPE` constant defines the 8 stages of the imperial workflow [edict/frontend/src/store.ts:21-30]().

| Stage | Dept | Icon | Description |
| :--- | :--- | :--- | :--- |
| `Inbox` | 皇上 | 👑 | Initial task reception |
| `Taizi` | 太子 | 🤴 | Triage and sorting |
| `Zhongshu` | 中书省 | 📜 | Drafting execution plans |
| `Menxia` | 门下省 | 🔍 | Review and veto |
| `Assigned` | 尚书省 | 📮 | Dispatching to ministries |
| `Doing` | 六部 | ⚙️ | Ministry execution |
| `Review` | 尚书省 | 🔎 | Result aggregation |
| `Done` | 回奏 | ✅ | Task completion |

Sources: [edict/frontend/src/store.ts:21-47](), [edict/frontend/src/App.tsx:25-28]()

---

## 3. Core UI Components

### 3.1 Task Modal (`TaskModal.tsx`)
The `TaskModal` is the primary interface for deep-diving into a specific task (`JJC-` or `OC-` IDs).

*   **Live Activity Feed**: Uses `api.taskActivity(id)` to fetch real-time logs [edict/frontend/src/components/TaskModal.tsx:64-72]().
*   **Scheduler Control**: Displays stall duration and provides buttons for `retry`, `escalate`, and `rollback` [edict/frontend/src/components/TaskModal.tsx:175-204]().
*   **Approval Flow**: Provides "准奏" (Approve) and "封驳" (Reject) buttons for tasks in the `Review` or `Menxia` states [edict/frontend/src/components/TaskModal.tsx:139-155]().

Sources: [edict/frontend/src/components/TaskModal.tsx:50-137](), [edict/frontend/src/components/TaskModal.tsx:220-230]()

### 3.2 Model Configuration (`ModelConfig.tsx`)
This panel allows hot-swapping LLM models for any of the 12 agents.

*   **API Integration**: Calls `api.setModel(agentId, model)` which triggers a Gateway restart [edict/frontend/src/components/ModelConfig.tsx:73-89]().
*   **Dispatch Channel**: Allows setting the notification channel (Feishu, Slack, etc.) [edict/frontend/src/components/ModelConfig.tsx:134-156]().

Sources: [edict/frontend/src/components/ModelConfig.tsx:28-54](), [edict/frontend/src/components/ModelConfig.tsx:93-132]()

---

## 4. Legacy Dashboard (`dashboard.html`)

The legacy dashboard is a single monolithic HTML file [dashboard/dashboard.html:1-18]() designed for environments where a build process is not feasible.

### Key Implementation Details
*   **Templating**: Uses ES6 Template Literals for rendering UI components from data [dashboard/dashboard.html:961-973]().
*   **Global Functions**: Actions like `taskAction` [dashboard/dashboard.html:2559-2565]() and `applyModel` [dashboard/dashboard.html:1761-1768]() are defined in the global scope.
*   **Ceremony**: Features a "Morning Court" (上朝) overlay displayed once per day [dashboard/dashboard.html:572-653]().

### Pipeline Status Logic
The legacy dashboard maps internal task states to a visual index to render the progress bar:
```javascript
const PIPE_STATE_IDX = {
  Inbox:0, Pending:0, Taizi:1, Zhongshu:2, Menxia:3, 
  Assigned:4, Doing:5, Review:6, Done:7, Blocked:5, 
  Cancelled:5, Next:4
};
```
Sources: [dashboard/dashboard.html:907-918](), [dashboard/dashboard.html:919-959]()

---

## 5. Dashboard Backend Integration

Both frontends communicate with `dashboard/server.py`. The server automatically selects the most relevant data directory (prioritizing active workspaces over static data) [dashboard/server.py:117-134]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Frontend UI (React/HTML)"
        BTN_APPLY["'Apply Model' Button"]
        BTN_ACTION["'Stop/Resume' Button"]
        KANBAN["Edict Grid (旨意看板)"]
    end

    subgraph "Dashboard Server (server.py)"
        API_SET_MODEL["POST /api/set-model"]
        API_TASK_ACTION["POST /api/task-action"]
        API_LIVE["GET /api/live-status"]
    end

    subgraph "Storage & Sync"
        TS_JSON["tasks_source.json"]
        AC_JSON["agent_config.json"]
    end

    BTN_APPLY --> API_SET_MODEL
    BTN_ACTION --> API_TASK_ACTION
    KANBAN --> API_LIVE

    API_LIVE --> TS_JSON
    API_SET_MODEL --> AC_JSON
    API_TASK_ACTION --> TS_JSON
```
Sources: [dashboard/server.py:6-13](), [dashboard/server.py:137-146](), [edict/frontend/src/api.ts:27-41]()

### Data Synchronization
The frontend relies on background sync scripts to populate the JSON files:
1.  `sync_from_openclaw_runtime.py`: Updates task status and logs.
2.  `sync_officials_stats.py`: Calculates token usage and costs.
3.  `refresh_live_data.py`: Triggered by the dashboard server via `_trigger_refresh()` after mutations [dashboard/server.py:148-161]().

Sources: [dashboard/server.py:148-161](), [dashboard/server.py:163-177]()

---

# Page: Real-time Monitoring and Activity Tracking

# Real-time Monitoring and Activity Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [install.sh](install.sh)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)

</details>



This document describes the real-time monitoring and activity tracking systems in the Edict dashboard. These systems provide visibility into agent status, task progress, and execution details by continuously aggregating data from multiple sources.

**Scope**: This page covers the backend API endpoints and data aggregation logic that power live monitoring features. For the frontend UI components that display this data, see [Dashboard Frontend (dashboard.html and React UI)](#4.2). For the background data synchronization pipeline that prepares the data files consumed by these endpoints, see [Data Synchronization Layer](#7).

---

## Data Sources Architecture

The monitoring system aggregates data from primary sources to provide a comprehensive view of system state, primarily through the `dashboard/server.py` API.

Title: Monitoring Data Flow (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Live Data Sources (File System)"
        TASKS["tasks_source.json<br/>Task state machine<br/>flow_log, progress_log, todos"]
        SESSIONS["OpenClaw Sessions<br/>~/.openclaw/agents/*/sessions/<br/>sessions.json + *.jsonl"]
        CONFIG["agent_config.json<br/>Agent definitions<br/>Skills + Models"]
        STATS["officials_stats.json<br/>Token usage metrics"]
    end
    
    subgraph "Dashboard Backend (dashboard/server.py)"
        F_AGENTS["get_agents_status()<br/>_check_gateway_alive()<br/>_get_agent_session_status()"]
        F_TASK["get_task_activity()<br/>_parse_activity_entry()<br/>_compute_phase_durations()"]
        F_SESSION["get_agent_activity()<br/>get_agent_activity_by_keywords()"]
        F_SYNC["_trigger_refresh()<br/>refresh_live_data.py"]
    end
    
    subgraph "API Endpoints"
        GET_STATUS["GET /api/live-status"]
        GET_AGENTS["GET /api/agents-status"]
        GET_ACTIVITY["GET /api/task-activity/{id}"]
    end
    
    TASKS --> F_TASK
    SESSIONS --> F_AGENTS
    SESSIONS --> F_SESSION
    CONFIG --> F_AGENTS
    
    F_AGENTS --> GET_AGENTS
    F_TASK --> GET_ACTIVITY
    F_SESSION --> F_TASK
    
    GET_STATUS --> DASHBOARD["Dashboard Frontend"]
    GET_AGENTS --> DASHBOARD
    GET_ACTIVITY --> DASHBOARD
```

**Sources**: [dashboard/server.py:1-134](), [scripts/sync_from_openclaw_runtime.py:14-18]()

| Data Source | Code Reference / Path | Update Frequency | Purpose |
|-------------|----------|------------------|---------|
| `tasks_source.json` | [dashboard/server.py:137-140]() | Real-time (agent writes) | Task state, progress logs, flow logs, todos |
| Session JSONL | `~/.openclaw/agents/*/sessions/*.jsonl` | Real-time (per message) | Agent thinking, tool calls, results |
| `sessions.json` | `~/.openclaw/agents/*/sessions/sessions.json` | Real-time (per session) | Session metadata, last active timestamp |
| `agent_config.json` | [dashboard/server.py:9]() | 15 seconds (sync loop) | Agent definitions, skills, models |
| `live_status.json` | [dashboard/server.py:8]() | 15 seconds (sync loop) | Pre-aggregated dashboard state |

---

## Agent Status Monitoring System

The system determines agent health by combining process checks and session activity analysis.

### Status Detection Logic

Title: Agent Status Detection (Code Logic)
```mermaid
graph TD
    START["Agent Status Check<br/>get_agents_status()"] --> WS_CHECK["Check Workspace<br/>_check_agent_workspace()"]
    
    WS_CHECK -->|"Exists"| GW_CHECK["Check Gateway<br/>_check_gateway_alive()"]
    
    GW_CHECK -->|"Running"| PROC_CHECK["Check Agent Process<br/>_check_agent_process()"]
    
    PROC_CHECK -->|"Found"| RUNNING["Status: running<br/>🟢 运行中"]
    PROC_CHECK -->|"Not Found"| SESSION_CHECK["Check Session Activity<br/>_get_agent_session_status()"]
    
    SESSION_CHECK --> AGE_CALC["Calculate Age:<br/>now_ms - last_active_ts"]
    
    AGE_CALC -->|"< 2 minutes"| BUSY["Status: running<br/>🟢 运行中"]
    AGE_CALC -->|"> 2 minutes"| IDLE["Status: idle<br/>🟡 待命"]
```

**Sources**: [dashboard/server.py:668-814]()

### Implementation Details

The `get_agents_status()` function performs multi-layer status detection:

1.  **Gateway Health Check**: `_check_gateway_alive()` uses `pgrep -f openclaw-gateway` to detect the core router [dashboard/server.py:668-676]().
2.  **Process Detection**: `_check_agent_process()` uses `pgrep` to find active agent execution threads [dashboard/server.py:713-723]().
3.  **Session Activity Analysis**: `_get_agent_session_status()` reads the OpenClaw `sessions.json` to calculate the `updatedAt` timestamp and determine if the agent is "Busy" (active within last 2 minutes) [dashboard/server.py:688-711]().

---

## Task Activity Tracking

The task activity system merges flow logs (state transitions) and session logs (LLM thoughts) into a unified timeline.

### Activity Data Extraction

The function `get_task_activity()` [dashboard/server.py:1621-1862]() constructs the timeline by merging:
*   **Flow Logs**: State changes (e.g., "Zhongshu to Menxia") from `tasks_source.json` [dashboard/server.py:1667-1675]().
*   **Progress Logs**: Agent-reported progress and todo updates [dashboard/server.py:1689-1743]().
*   **Live Sessions**: Thinking and tool results extracted from JSONL logs via `_parse_activity_entry()` [dashboard/server.py:1257-1327]().

### Runtime Session Mapping

The script `sync_from_openclaw_runtime.py` maps OpenClaw sessions to the Edict dashboard.

Title: Session Mapping (Natural Language to Code Entity)
```mermaid
graph LR
    OC_SESS["OpenClaw Session JSONL"] -- "load_activity()" --> ACT["Activity Entries"]
    ACT -- "build_task()" --> DASH_TASK["Dashboard Task Card"]
    
    subgraph "Logic in sync_from_openclaw_runtime.py"
        LA["load_activity() [Line 62]"]
        BT["build_task() [Line 132]"]
        SF["state_from_session() [Line 34]"]
    end
```

**Sources**: [scripts/sync_from_openclaw_runtime.py:34-205]()

---

## Scheduler State Monitoring

The task scheduler maintains metadata about retry attempts and stall detection.

### Scheduler State Initialization
The `_ensure_scheduler()` function initializes metadata for tracking task health [dashboard/server.py:886-911]():
*   `stallThresholdSec`: Default 600 seconds (10 minutes) [dashboard/server.py:888]().
*   `maxRetry`: Default 2 attempts [dashboard/server.py:889]().
*   `lastProgressAt`: Tracks the last time the task state or `now` field changed [dashboard/server.py:894]().

### Stall Detection
The `get_scheduler_state()` function calculates `stalledSec` by comparing `now()` to the `lastProgressAt` timestamp stored in the task's `_scheduler` object [dashboard/server.py:957-977]().

---

## Heartbeat and Wake System

The wake system allows manual or automated triggering of agents via the `wake_agent()` function.

### Wake Implementation
`wake_agent(agent_id, message)` [dashboard/server.py:817-853]():
1.  **Validation**: Checks agent workspace existence via `_check_agent_workspace()` [dashboard/server.py:821]().
2.  **Execution**: Spawns a background thread to run the `openclaw agent` CLI command [dashboard/server.py:837-848]().
3.  **Command**: Executes `openclaw agent --agent {id} -m {msg} --timeout 120` [dashboard/server.py:838]().

**Sources**: [dashboard/server.py:817-853]()

---

## Polling and Refresh Mechanisms

The backend employs an atomic refresh strategy to ensure data consistency across multiple scripts.

### Atomic Updates
All monitoring data writes use `atomic_json_write` or `atomic_json_update` from `file_lock.py` to prevent race conditions between the dashboard server and background sync scripts [dashboard/server.py:27]().

### Triggered Refresh
When a task is modified via the dashboard (e.g., state change), the server calls `_trigger_refresh()` [dashboard/server.py:148-160](). This spawns a background process to run `refresh_live_data.py`, ensuring the dashboard reflects the change immediately without waiting for the next 15-second sync loop [dashboard/server.py:157]().

**Sources**: [dashboard/server.py:148-160](), [dashboard/server.py:27]()

---

# Page: Task Scheduler and Auto-Recovery

# Task Scheduler and Auto-Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [Dockerfile](Dockerfile)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [docs/task-dispatch-architecture.md](docs/task-dispatch-architecture.md)

</details>



## Purpose and Scope

The Task Scheduler and Auto-Recovery system provides automatic detection and recovery mechanisms for stalled tasks in the Edict workflow. When tasks become stuck due to agent failures, timeout issues, or other execution problems, the scheduler automatically attempts to restore progress through a three-tier recovery strategy: **retry**, **escalation**, and **rollback**.

This document covers the scheduler's internal architecture, stall detection logic, recovery strategies, and manual intervention capabilities. For information about task state transitions and the workflow lifecycle, see [Task Lifecycle and State Machine](3.2). For details on the Dashboard API endpoints that trigger scheduler actions, see [Dashboard Backend API](4.1).

**Sources:** [dashboard/server.py:886-1192]()

---

## Architecture Overview

The scheduler operates as an embedded component within the Dashboard Server, storing metadata in each task's `_scheduler` field. It performs three primary functions:

1. **Stall Detection**: Monitors task progress timestamps and identifies tasks that have exceeded their stall threshold.
2. **Automatic Recovery**: Applies a three-tier strategy (retry → escalate → rollback) when stalls are detected.
3. **Startup Recovery**: Restores interrupted dispatch operations after server restart.

### System Mapping: Logic to Code Entities

The following diagram maps the natural language recovery concepts to the specific Python functions and data structures implemented in the dashboard backend.

```mermaid
graph TB
    subgraph "Data Structures (tasks_source.json)"
        TASK["Task Object"]
        SCHED["_scheduler Metadata"]
        TASK --- SCHED
    end
    
    subgraph "Core Logic (dashboard/server.py)"
        DETECT["handle_scheduler_scan()"]
        ENSURE["_ensure_scheduler()"]
        PROGRESS["_scheduler_mark_progress()"]
        SNAP["_scheduler_snapshot()"]
    end
    
    subgraph "Recovery Actions"
        RETRY["dispatch_for_state()"]
        ESC["wake_agent()"]
        RB["Manual/Auto Rollback"]
    end

    DETECT --> ENSURE
    DETECT --> RETRY
    DETECT --> ESC
    PROGRESS --> SCHED
    SNAP --> SCHED
```

**Sources:** [dashboard/server.py:886-1192](), [docs/task-dispatch-architecture.md:14-18]()

---

## Scheduler Metadata Structure

Each task stores scheduler state in a `_scheduler` dictionary field. This metadata is initialized by `_ensure_scheduler()` when a task is first created or when scheduler operations are performed.

### Scheduler Field Reference

| Field Name | Type | Default | Description |
|------------|------|---------|-------------|
| `enabled` | boolean | `true` | Whether auto-recovery is enabled for this task [dashboard/server.py:898]() |
| `stallThresholdSec` | integer | `600` | Seconds of inactivity before task is considered stalled [dashboard/server.py:899]() |
| `maxRetry` | integer | `2` | Maximum number of retry attempts before escalation [dashboard/server.py:900]() |
| `retryCount` | integer | `0` | Current number of retry attempts [dashboard/server.py:901]() |
| `escalationLevel` | integer | `0` | Current escalation tier (0=none, 1=menxia, 2=shangshu) [dashboard/server.py:902]() |
| `autoRollback` | boolean | `true` | Whether to automatically rollback after max escalation [dashboard/server.py:903]() |
| `lastProgressAt` | ISO timestamp | updatedAt | Last time progress was confirmed [dashboard/server.py:904]() |
| `snapshot` | object | — | State snapshot for rollback: `{state, org, now, savedAt, note}` [dashboard/server.py:911]() |

**Sources:** [dashboard/server.py:886-912]()

---

## Stall Detection and Progress Tracking

### Progress Markers

Progress is tracked through the `lastProgressAt` timestamp. The `_scheduler_mark_progress()` function resets the stall counters and clears the `stallSince` marker.

```python
def _scheduler_mark_progress(task, note=''):
    sched = _ensure_scheduler(task)
    sched['lastProgressAt'] = now_iso()
    sched['stallSince'] = None
    sched['retryCount'] = 0
    sched['escalationLevel'] = 0
    # ...
```

**Sources:** [dashboard/server.py:934-943]()

### Stall Detection Logic

The automatic scan process `handle_scheduler_scan()` checks all active tasks. A task is considered stalled if the difference between the current time and `lastProgressAt` exceeds the `stallThresholdSec`.

**Sources:** [dashboard/server.py:1064-1170]()

---

## Three-Tier Recovery Strategy

### Tier 1: Automatic Retry

When a task first stalls, the scheduler attempts to re-dispatch the responsible agent.

1. Check if `retryCount < maxRetry`.
2. Increment `retryCount`.
3. Call `dispatch_for_state(task_id, state, trigger='taizi-scan-retry')`.
4. Add flow log entry: `"停滞{stalledSec}秒，触发自动重试"`.

**Sources:** [dashboard/server.py:1099-1107]()

### Tier 2: Escalation

When retries are exhausted, the scheduler escalates the issue to higher-level coordination agents via `wake_agent()`.

| Level | Target Agent | Label |
|-------|--------------|-------|
| 1 | `menxia` | 门下省 (Review) |
| 2 | `shangshu` | 尚书省 (Dispatch) |

**Sources:** [dashboard/server.py:1109-1119](), [dashboard/server.py:1000-1032]()

### Tier 3: Rollback

If escalation fails, the system restores the task to its last known stable state using the `snapshot` field.

```python
# Restore logic in handle_scheduler_scan
task['state'] = snapshot['state']
task['org'] = snapshot['org']
task['now'] = f"↩️ 太子调度自动回滚：{reason}"
_scheduler_mark_progress(task, f"自动回滚到 {snapshot['state']}")
```

**Sources:** [dashboard/server.py:1121-1137]()

---

## Startup Recovery

The `_startup_recover_queued_dispatches()` function handles recovery after server restarts, addressing the problem where crashes can interrupt dispatch operations.

### Recovery Logic Flow

```mermaid
sequenceDiagram
    participant Server as "server.py"
    participant TaskFile as "tasks_source.json"
    participant Dispatch as "dispatch_for_state()"
    
    Note over Server: Server Startup
    Server->>Server: Wait 3.0s (Timer)
    Server->>TaskFile: Load all tasks
    TaskFile-->>Server: tasks list
    
    loop For each task
        alt lastDispatchStatus == "queued"
            Server->>Dispatch: Re-trigger dispatch (trigger='startup-recovery')
            Dispatch-->>Server: Dispatch Success/Fail
        end
    end
```

**Sources:** [dashboard/server.py:1172-1192](), [dashboard/server.py:2529]()

---

## Integration with Task Dispatch

The scheduler integrates tightly with `dispatch_for_state()` to ensure agents receive task notifications. Every dispatch attempt updates the scheduler metadata with the status of the operation.

### Dispatch Status Values
- `queued`: Dispatch thread initiated [dashboard/server.py:1894]().
- `success`: `openclaw agent` command returned 0 [dashboard/server.py:1967]().
- `failed`: Command returned non-zero [dashboard/server.py:1984]().
- `gateway-offline`: OpenClaw Gateway not detected [dashboard/server.py:1950]().

**Sources:** [dashboard/server.py:1892-2016]()

---

## Manual Intervention Endpoints

While automatic recovery handles most cases, manual intervention is available through the Dashboard API.

- `POST /api/scheduler-retry`: Manually triggers Tier 1 recovery [dashboard/server.py:2263]().
- `POST /api/scheduler-escalate`: Manually triggers Tier 2 recovery [dashboard/server.py:2272]().
- `POST /api/scheduler-rollback`: Manually triggers Tier 3 recovery [dashboard/server.py:2281]().
- `POST /api/scheduler-scan`: Triggers the global detection loop [dashboard/server.py:2247]().

**Sources:** [dashboard/server.py:2247-2288]()

---

# Page: Task Management System

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dashboard/court_discuss.py](dashboard/court_discuss.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)
- [tests/test_e2e_kanban.py](tests/test_e2e_kanban.py)

</details>



The Task Management System provides a centralized, file-based kanban board that tracks all tasks flowing through the Three Departments and Six Ministries. It consists of three primary components: a write-only CLI interface (`kanban_update.py`), an atomic file operation layer (`file_lock.py`), and a single JSON file (`tasks_source.json`) serving as the canonical source of truth for all task state.

This page provides an architectural overview of the task management layer. For detailed CLI command reference, see [Kanban CLI (kanban_update.py)](#5.1). For sanitization rules and validation logic, see [Data Sanitization and Validation](#5.2). For progress tracking and todo management, see [Progress Reporting and Todos](#5.3).

---

## System Architecture

The task management layer enforces strict separation between read and write operations to prevent data corruption in a multi-agent environment.

**Diagram: Task Management System Architecture**

```mermaid
graph TB
    subgraph "Write Interface"
        CLI["scripts/kanban_update.py<br/>7 subcommands:<br/>create, state, flow, done,<br/>block, todo, progress"]
        LOCK["scripts/file_lock.py<br/>atomic_json_read()<br/>atomic_json_update()"]
    end
    
    subgraph "Data Store"
        TASKS["data/tasks_source.json<br/>Array of task objects<br/>Single source of truth"]
    end
    
    subgraph "Read Interface"
        AGENTS["12 AI Agents<br/>Read task state<br/>for decision making"]
        DASHBOARD["Dashboard API<br/>GET /api/live-status<br/>GET /api/task-activity"]
        SYNC["scripts/sync_from_openclaw_runtime.py<br/>Infer state from session logs"]
    end
    
    subgraph "Derived Data"
        REFRESH["scripts/refresh_live_data.py<br/>Aggregate view generator"]
        LIVE["data/live_status.json<br/>Dashboard-optimized format"]
    end
    
    CLI --> LOCK
    LOCK -->|"fcntl.flock()<br/>Read-Modify-Write"| TASKS
    
    TASKS -->|"Direct read"| AGENTS
    TASKS -->|"Direct read"| DASHBOARD
    TASKS -->|"Direct read"| SYNC
    
    CLI -.->|"Debounced trigger<br/>.refresh_pending"| REFRESH
    REFRESH --> LIVE
    DASHBOARD --> LIVE
    
    AGENTS -->|"Execute commands"| CLI
    SYNC -->|"Reconcile state"| CLI
```

Sources: [scripts/kanban_update.py:32-44](), [scripts/kanban_update.py:113-131](), [scripts/file_lock.py:1-100]()

**Key architectural decisions:**

| Design Choice | Rationale |
|---------------|-----------|
| CLI-only writes | Prevents direct JSON manipulation; enforces validation and sanitization |
| Atomic operations | Prevents partial writes and race conditions via `file_lock.py` |
| Debounced refresh | Uses a signal file `.refresh_pending` to prevent process explosion |
| Single JSON file | Simple, version-controllable, easily backed up; no database dependency |
| Permission Policy | Restricts commands (e.g., `create` only for `taizi`) via `AGENT_POLICY` |

Sources: [scripts/kanban_update.py:113-131](), [scripts/kanban_update.py:162-174](), [scripts/file_lock.py:1-100]()

---

## Data Model

### Task Object Schema

Each task in `tasks_source.json` follows this structure. The minimal schema created by `cmd_create()` [scripts/kanban_update.py:532-550]():

```json
{
  "id": "JJC-20260223-012",
  "title": "调研工业数据分析大模型应用方案",
  "official": "中书令",
  "org": "中书省",
  "state": "Zhongshu",
  "now": "已下旨，等待中书省接旨",
  "eta": "-",
  "block": "无",
  "output": "",
  "ac": "",
  "flow_log": [
    {
      "at": "2026-02-23T10:00:00Z",
      "from": "皇上",
      "to": "中书省",
      "remark": "下旨：调研工业数据分析大模型应用方案"
    }
  ],
  "updatedAt": "2026-02-23T10:00:00Z"
}
```

Sources: [scripts/kanban_update.py:532-550]()

### State-to-Organization Mapping

The `STATE_ORG_MAP` dictionary [scripts/kanban_update.py:76-81]() automatically assigns the responsible department when state changes:

| State | Mapped org | Meaning |
|-------|------------|---------|
| `Taizi` | `太子` | Crown Prince triage |
| `Zhongshu` | `中书省` | Planning in progress |
| `Menxia` | `门下省` | Under review |
| `Assigned` | `尚书省` | Dispatch coordination |
| `Doing` | `执行中` | Ministry execution |
| `Done` | `完成` | Task completed |
| `Blocked` | `阻塞` | Awaiting manual intervention |

This mapping is applied automatically by `cmd_state()` [scripts/kanban_update.py:568-605]() and `cmd_create()` [scripts/kanban_update.py:506-554]().

Sources: [scripts/kanban_update.py:76-81](), [scripts/kanban_update.py:568-605]()

---

## CLI Interface Overview

`scripts/kanban_update.py` provides subcommands that cover the complete task lifecycle. All commands operate atomically via `file_lock.py`.

**Diagram: CLI Command Categories and State Transitions**

```mermaid
stateDiagram-v2
    [*] --> create
    
    state "Task Lifecycle" as lifecycle {
        create --> state
        state --> state
        state --> done
        state --> block
        
        create --> flow
        state --> flow
        flow --> flow
        
        create --> progress
        state --> progress
        progress --> progress
        
        create --> todo
        state --> todo
        todo --> todo
    }
    
    done --> [*]
    block --> state
    
    note right of create
        cmd_create()
        Creates task with
        sanitized title
    end note
    
    note right of state
        cmd_state()
        Updates state field
        Validates transitions
    end note
    
    note right of progress
        cmd_progress()
        Updates now + todos
        Appends progress_log
    end note
```

Sources: [scripts/kanban_update.py:506-832]()

**Command summary table:**

| Command | Function | Changes State? | Primary Use |
|---------|----------|----------------|-------------|
| `create` | `cmd_create()` | Yes | Task creation by `taizi` |
| `state` | `cmd_state()` | Yes | State transitions between departments |
| `flow` | `cmd_flow()` | No | Record handoffs in `flow_log` |
| `done` | `cmd_done()` | Yes → `Done` | Mark task complete |
| `block` | `cmd_block()` | Yes → `Blocked` | Flag blockers for manual intervention |
| `todo` | `cmd_todo()` | No | Manage sub-task items |
| `progress` | `cmd_progress()` | No | Real-time execution updates |

Detailed command syntax and examples are documented in [Kanban CLI (kanban_update.py)](#5.1).

---

## Data Sanitization

All user-provided text passes through sanitization pipelines before storage. This prevents LLM-generated artifacts (file paths, metadata tokens, conversation markers) from polluting task titles and remarks.

**Sanitization pipeline** (`_sanitize_text()` [scripts/kanban_update.py:228-251]()):

1. Strip `Conversation` metadata blocks.
2. Strip code blocks (` ``` `).
3. Remove file paths (regex: `/Users/...`, `./...`, etc.).
4. Remove HTTP/HTTPS URLs.
5. Remove command prefixes (`传旨:`, `下旨:`).
6. Collapse whitespace.
7. Truncate to max length (80 for titles, 120 for remarks).

Detailed sanitization rules and examples are documented in [Data Sanitization and Validation](#5.2).

Sources: [scripts/kanban_update.py:228-251](), [scripts/kanban_update.py:293-311]()

---

## Concurrency and File Safety

The system uses `scripts/file_lock.py` to provide atomic file operations in a multi-agent environment where up to 12 agents may attempt concurrent writes.

**Diagram: Atomic Operation Flow**

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1<br/>(zhongshu)"
    participant Agent2 as "Agent 2<br/>(hubu)"
    participant CLI as "kanban_update.py"
    participant Lock as "file_lock.py<br/>atomic_json_update()"
    participant File as "tasks_source.json"
    
    Agent1->>CLI: "state JJC-001 Menxia"
    CLI->>Lock: "atomic_json_update(modifier1)"
    Lock->>File: "fcntl.flock(LOCK_EX)"
    Note over File: File locked
    
    Agent2->>CLI: "progress JJC-002 ..."
    CLI->>Lock: "atomic_json_update(modifier2)"
    Lock->>File: "fcntl.flock(LOCK_EX) - BLOCKED"
    
    Lock->>File: "Read current JSON"
    Lock->>Lock: "Execute modifier1(tasks)"
    Lock->>File: "Write updated JSON"
    Lock->>File: "fcntl.flock(LOCK_UN)"
    Note over File: File unlocked
    
    Lock->>File: "fcntl.flock(LOCK_EX) - ACQUIRED"
    Note over File: File locked
    Lock->>File: "Read current JSON"
    Lock->>Lock: "Execute modifier2(tasks)"
    Lock->>File: "Write updated JSON"
    Lock->>File: "fcntl.flock(LOCK_UN)"
    Note over File: File unlocked
```

Sources: [scripts/file_lock.py:1-100](), [scripts/kanban_update.py:43-44]()

---

## Integration with Agent Workflow

Agents interact with the task management system at specific points in their workflow. The following table shows typical CLI calls for each agent type:

| Agent | Commands Used | Typical Sequence |
|-------|---------------|------------------|
| `taizi` | `create`, `flow` | Create task → Add flow entry |
| `zhongshu` | `state`, `flow`, `progress`, `todo` | Update state to `Menxia` → Log progress |
| `menxia` | `state`, `flow` | Approve (`Assigned`) or Reject (`Zhongshu`) |
| `shangshu` | `state`, `flow`, `progress` | Dispatch to ministries (`Doing`) → Aggregate results |
| Ministries | `progress`, `todo`, `done`, `block` | Report progress → Mark completed |

**Diagram: Agent-to-CLI Interaction Pattern**

```mermaid
graph TB
    subgraph "Agent Decision Logic"
        A1["Read tasks_source.json<br/>Find assigned tasks"]
        A2["Execute skill functions<br/>(local Python)"]
        A3["Decide next action"]
    end
    
    subgraph "CLI Calls"
        C1["kanban_update.py state<br/>(change state)"]
        C2["kanban_update.py progress<br/>(report status)"]
        C3["kanban_update.py flow<br/>(record handoff)"]
        C4["kanban_update.py done/block<br/>(conclude task)"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> C1
    A3 --> C2
    A3 --> C3
    A3 --> C4
    
    C1 & C2 & C3 & C4 -->|"atomic_json_update"| TASKS["tasks_source.json"]
    TASKS -.->|"Next iteration"| A1
```

For detailed agent workflow documentation, see:
- [Taizi (太子) — Crown Prince Triage Agent](#6.2) — Task creation and triage
- [Zhongshu (中书省) — Planning Department](#6.3) — Planning and task decomposition
- [Menxia (门下省) — Review Department](#6.4) — Review and approval
- [Shangshu (尚书省) — Dispatch Department](#6.5) — Ministry dispatch and coordination
- [Six Ministries (六部) — Execution Agents](#6.6) — Execution and completion

Sources: [scripts/kanban_update.py:162-174](), [scripts/kanban_update.py:506-832]()

---

## Related Pages

- **[Kanban CLI (kanban_update.py)](#5.1)** — Complete command reference with syntax and examples
- **[Data Sanitization and Validation](#5.2)** — Detailed sanitization rules and validation logic
- **[Progress Reporting and Todos](#5.3)** — Todo tracking and real-time progress updates
- **[Task Lifecycle and State Machine](#3.2)** — State machine definition and transition rules
- **[Data Sync Architecture](#7.1)** — How `tasks_source.json` flows to dashboard views

Sources: [scripts/kanban_update.py:1-832]()

---

# Page: Kanban CLI (kanban_update.py)

# Kanban CLI (kanban_update.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [scripts/file_lock.py](scripts/file_lock.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The Kanban CLI is the centralized command-line interface for all task state mutations in the Edict system. It provides seven atomic commands that agents invoke to create tasks, update states, record progress, and mark completion. This CLI serves as the **single write interface** to `tasks_source.json`, enforcing state machine validation, text sanitization, and data integrity guarantees.

**Scope**: This page documents the CLI commands, their parameters, validation rules, and internal mechanisms. For the broader task lifecycle and state transitions, see [Task Lifecycle and State Machine](#3.2). For how agents use these commands in their workflows, see [Agent System](#6). For the data synchronization that consumes CLI outputs, see [Data Synchronization Layer](#7).

**Sources**: [scripts/kanban_update.py:1-503]()

---

## Architecture Overview

The Kanban CLI sits at the critical intersection between agent execution and persistent state storage. Every task mutation flows through this CLI, which validates the operation, sanitizes inputs, and atomically updates the task database.

### System Integration

```mermaid
graph TB
    subgraph "Agent Layer"
        TAIZI["taizi agent"]
        ZHONGSHU["zhongshu agent"]
        MENXIA["menxia agent"]
        SHANGSHU["shangshu agent"]
        MINISTRIES["6 ministry agents"]
    end
    
    subgraph "Kanban CLI (kanban_update.py)"
        CREATE["cmd_create"]
        STATE["cmd_state"]
        FLOW["cmd_flow"]
        DONE["cmd_done"]
        PROGRESS["cmd_progress"]
        TODO["cmd_todo"]
        BLOCK["cmd_block"]
        
        SANITIZE["Text Sanitization<br/>_sanitize_title<br/>_sanitize_remark"]
        VALIDATE["State Validation<br/>_load_canonical_transitions<br/>_is_valid_task_title"]
        ATOMIC["Atomic Operations<br/>atomic_json_update"]
    end
    
    subgraph "Data Layer"
        TASKS_DB[("tasks_source.json<br/>TASKS_FILE")]
        REFRESH["refresh_live_data.py<br/>REFRESH_SCRIPT"]
        AUDIT["audit_log.json<br/>AUDIT_FILE"]
    end
    
    TAIZI --> CREATE
    ZHONGSHU --> STATE
    ZHONGSHU --> FLOW
    MENXIA --> STATE
    SHANGSHU --> STATE
    SHANGSHU --> FLOW
    MINISTRIES --> PROGRESS
    MINISTRIES --> TODO
    MINISTRIES --> DONE
    MINISTRIES --> BLOCK
    
    CREATE --> SANITIZE
    STATE --> VALIDATE
    FLOW --> SANITIZE
    PROGRESS --> SANITIZE
    
    SANITIZE --> ATOMIC
    VALIDATE --> ATOMIC
    ATOMIC --> TASKS_DB
    ATOMIC --> AUDIT
    
    TASKS_DB -.->|Triggers| REFRESH
```

**Sources**: [scripts/kanban_update.py:37-38](), [scripts/kanban_update.py:44-45](), [scripts/kanban_update.py:108-111](), [scripts/kanban_update.py:134-135]()

### File Structure and Dependencies

The CLI has minimal dependencies to ensure reliability:

| Module | Purpose | Location |
|--------|---------|----------|
| `file_lock.py` | Atomic JSON operations | `atomic_json_read`, `atomic_json_update` |
| `utils.py` | Timestamp and Python path | `now_iso()`, `python_bin()` |
| `tasks_source.json` | Persistent task database | `data/tasks_source.json` |
| `audit_log.json` | Action history | `data/audit_log.json` |

**Sources**: [scripts/kanban_update.py:32-45](), [scripts/file_lock.py:1-140]()

---

## Command Reference

The CLI provides seven commands, each with specific validation and mutation logic. All commands operate atomically and trigger a debounced dashboard refresh via a signal file.

### Command Argument Matrix

| Command | Min Args | Parameters | Purpose |
|---------|----------|------------|---------|
| `create` | 6 | `task_id title state org official [remark]` | Create new task |
| `state` | 3 | `task_id new_state [now_text]` | Update task state |
| `flow` | 5 | `task_id from_dept to_dept remark` | Record department handoff |
| `done` | 2 | `task_id [output_path] [summary]` | Mark task complete |
| `block` | 3 | `task_id reason` | Mark task blocked |
| `todo` | 4 | `task_id todo_id title [status] [--detail text]` | Add/update subtask |
| `progress` | 3 | `task_id now_text [todos_pipe] [--tokens N] [--cost N] [--elapsed N]` | Real-time progress update |

**Sources**: [scripts/kanban_update.py:437-502]()

---

## Permission and Audit System

The CLI implements an `AGENT_POLICY` matrix to prevent unauthorized actions (e.g., an execution agent trying to create a task).

```python
AGENT_POLICY = {
    "taizi":    {"role": "coordination", "commands": {"create", "state", "flow", "progress", "todo", "memory", "task-memo"}},
    "hubu":     {"role": "execution", "commands": {"progress", "todo", "done", "block", "memory", "task-memo", "delegate-result"}},
    # ...
}
```

Every command execution is logged to `data/audit_log.json` via `_append_audit`. If an agent attempts an unauthorized command, the operation is blocked with a `permission_denied` audit entry.

**Sources**: [scripts/kanban_update.py:134-188]()

---

## create: Task Creation

Creates a new task. This command is typically invoked by `taizi` or `zhongshu`. It applies aggressive validation to reject low-quality "junk" titles.

### Title Validation and Sanitization

The `cmd_create` function uses `_is_valid_task_title` to enforce quality:

| Check | Rule |
|-------|------|
| Length | Minimum 6 characters [scripts/kanban_update.py:195]() |
| Junk List | Rejects common "OK", "Yes", "Test" strings [scripts/kanban_update.py:196-200]() |
| Punctuation | Rejects titles consisting only of symbols [scripts/kanban_update.py:201-203]() |
| File Paths | Rejects titles that look like Unix/Windows paths [scripts/kanban_update.py:204-206]() |

**Sources**: [scripts/kanban_update.py:190-211](), [tests/test_kanban.py:13-30]()

---

## state: State Transition

Updates a task's state. The CLI dynamically loads the authoritative state machine from the backend models to ensure consistency.

### Canonical Transitions

The function `_load_canonical_transitions` parses `edict/backend/app/models/task.py` to extract the `STATE_TRANSITIONS` dictionary. This avoids direct SQLAlchemy imports while maintaining a "Single Source of Truth."

```mermaid
graph LR
    SUB["cmd_state"] --> LOAD["_load_canonical_transitions"]
    LOAD --> PARSE["Regex parse task.py"]
    PARSE --> VALIDATE["Check new_state in allowed"]
    VALIDATE -->|Valid| UPDATE["atomic_json_update"]
    VALIDATE -->|Invalid| REJECT["Log Warning"]
```

**Sources**: [scripts/kanban_update.py:49-74](), [scripts/kanban_update.py:241-279]()

---

## done: Task Completion

Marks a task as completed. It includes a **Gatekeeper Mechanism**: if a task has subtasks (`todos`), it cannot be marked as `Done` unless all todos are in the `completed` status.

```python
def cmd_done(task_id, output_path="", summary=""):
    # ...
    todos = t.get('todos', [])
    incomplete = [td for td in todos if td.get('status') != 'completed']
    if incomplete:
        log.warning(f"拒绝完结: 尚有 {len(incomplete)} 项子任务未完成")
        return
    # ...
```

**Sources**: [scripts/kanban_update.py:313-339](), [tests/test_kanban.py:116-144]()

---

## progress: Real-time Updates

The highest-frequency command. It updates the `now` field and appends to the `progress_log`.

### Progress Log Capping
To prevent `tasks_source.json` from bloating, the `progress_log` is capped at `MAX_PROGRESS_LOG` (100) entries per task.

### Todo Pipe Parsing
The `todos_pipe` argument allows agents to update multiple subtasks at once using status markers:
- `✅`: Completed
- `🔄`: In-progress
- (No marker): Not-started

**Sources**: [scripts/kanban_update.py:106](), [scripts/kanban_update.py:350-406](), [tests/test_kanban.py:193-214]()

---

## Data Integrity: Atomic Updates

The CLI uses a platform-abstracted file locking mechanism in `scripts/file_lock.py` to handle concurrent access from multiple agents.

### Implementation Logic

1. **Locking**: Uses `msvcrt.locking` on Windows and `fcntl.flock` on Unix [scripts/file_lock.py:32-57]().
2. **Read-Modify-Write**: `atomic_json_update` takes a `modifier` function, ensuring the file is locked throughout the entire transaction [scripts/file_lock.py:79-115]().
3. **Atomic Write**: Writes to a temporary file and uses `os.replace` to ensure the final update is atomic at the filesystem level [scripts/file_lock.py:102-108]().

**Sources**: [scripts/file_lock.py:1-140]()

---

## Summary of Commands

| Command | Key Logic | Primary Actor |
|---------|-----------|---------------|
| `create` | `_is_valid_task_title` check | Taizi / Zhongshu |
| `state` | `STATE_TRANSITIONS` validation | Coordination Agents |
| `flow` | Appends to `flow_log` | All Agents |
| `done` | Checks for incomplete `todos` | Execution Agents |
| `todo` | Updates `todos` array | Execution Agents |
| `progress` | `MAX_PROGRESS_LOG` capping | Execution Agents |
| `block` | Sets state to `Blocked` | Execution Agents |

**Sources**: [scripts/kanban_update.py:1-503]()

---

# Page: Data Sanitization and Validation

# Data Sanitization and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dashboard/court_discuss.py](dashboard/court_discuss.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)
- [tests/test_e2e_kanban.py](tests/test_e2e_kanban.py)

</details>



This page documents the input sanitization and validation layer that protects the Edict system from malformed or malicious inputs. All task-related text (titles, remarks, progress updates) passes through a multi-stage cleaning pipeline before being stored in `tasks_source.json`. Additionally, all state transitions and agent actions are validated against a strict state machine and permission matrix.

---

## Overview

The sanitization and validation system serves four primary purposes:

1.  **Remove LLM artifacts** - Strip out conversation metadata, file paths, and system identifiers that leak from agent session logs [scripts/kanban_update.py:90-110]().
2.  **Enforce quality standards** - Reject low-quality inputs like junk titles, empty strings, or pure punctuation [scripts/kanban_update.py:151-167]().
3.  **Maintain workflow integrity** - Validate all state transitions against the official state machine to prevent agents from bypassing review gates [scripts/kanban_update.py:209-221]().
4.  **Enforce Agent Permissions** - Prevent agents from executing commands outside their designated roles [scripts/kanban_update.py:162-188]().

This defense-in-depth approach operates at two levels: **text-level sanitization** (cleaning dirty inputs) and **semantic-level validation** (rejecting invalid inputs).

**Sources:** [scripts/kanban_update.py:1-400](), [tests/test_e2e_kanban.py:1-127]()

---

## Text Sanitization Pipeline

All user-provided and agent-generated text undergoes a multi-stage sanitization process implemented in the `_sanitize_text()` function [scripts/kanban_update.py:90-110]().

### Sanitization Stages

```mermaid
flowchart LR
    Raw["Raw Input Text"] --> S1["Strip Conversation Metadata"]
    S1 --> S2["Remove JSON Code Blocks"]
    S2 --> S3["Strip File Paths"]
    S3 --> S4["Remove URLs"]
    S4 --> S5["Strip Prefixes"]
    S5 --> S6["Remove System Metadata"]
    S6 --> S7["Collapse Whitespace"]
    S7 --> S8["Truncate to Max Length"]
    S8 --> Clean["Cleaned Output"]
```

**Sources:** [scripts/kanban_update.py:90-110]()

### Sanitization Rules

| Stage | Regex Pattern | Purpose | Example |
| :--- | :--- | :--- | :--- |
| **Conversation Metadata** | `\n*Conversation\b` | Remove LLM session artifacts | `"Task title\nConversation info (xxx)"` → `"Task title"` |
| **JSON Blocks** | `\n*```` ` | Strip code fence markers | `"Title ```json {...}"` → `"Title"` |
| **File Paths** | `[/\\.~][A-Za-z0-9_\-./]+(?:\.ext)?` | Remove filesystem references | `"/Users/alice/project.py"` → `""` |
| **URLs** | `https?://\S+` | Strip web links | `"Check https://example.com"` → `"Check"` |
| **Prefixes** | `^(传旨\|下旨)([（(][^)）]*[)）])?[：:\uff1a]\s*` | Remove command prefixes | `"传旨：Build API"` → `"Build API"` |
| **System Metadata** | `(message_id\|session_id\|...)[:=]\S+` | Remove OpenClaw identifiers | `"Task message_id=abc123"` → `"Task"` |
| **Whitespace** | `\s+` | Normalize spacing | `"Task  title   here"` → `"Task title here"` |
| **Truncation** | Length check | Prevent overflow | `"Very long..."` → `"Very long...…"` |

**Sources:** [scripts/kanban_update.py:90-110](), [tests/test_e2e_kanban.py:88-92]()

---

## Title Validation Rules

After sanitization, task titles undergo strict validation via `_is_valid_task_title()` [scripts/kanban_update.py:151-167]().

### Validation Logic

```mermaid
flowchart TD
    Input["Sanitized Title"] --> V1{"Length >= 6?"}
    V1 -->|No| R1["Reject: 标题过短"]
    V1 -->|Yes| V2{"In JUNK_TITLES?"}
    V2 -->|Yes| R2["Reject: 不是有效旨意"]
    V2 -->|No| V3{"Pure Punctuation?"}
    V3 -->|Yes| R3["Reject: 标题只有标点符号"]
    V3 -->|No| V4{"Looks Like Path?"}
    V4 -->|Yes| R4["Reject: 标题看起来像文件路径"]
    V4 -->|No| V5{"Empty After Cleaning?"}
    V5 -->|Yes| R5["Reject: 标题清洗后为空"]
    V5 -->|No| Accept["✅ Accept Title"]
    
    R1 & R2 & R3 & R4 & R5 --> Log["Log Warning + Abort"]
```

**Sources:** [scripts/kanban_update.py:151-167]()

### Validation Constants

**Minimum Length:** `_MIN_TITLE_LEN = 6` characters [scripts/kanban_update.py:195]().

**Junk Title Blacklist:** Includes generic responses like "收到", "好的", "测试", or "ok" [scripts/kanban_update.py:196-200]().

---

## Agent Permission Matrix

The `AGENT_POLICY` dictionary enforces a role-based access control (RBAC) system for all agents interacting with the Kanban [scripts/kanban_update.py:162-174]().

### Permissions by Role

| Agent Role | Allowed Commands | Code Entity |
| :--- | :--- | :--- |
| **Coordination** (`taizi`, `zhongshu`, etc.) | `create`, `state`, `flow`, `progress`, `todo`, `confirm`, `delegate` | `AGENT_POLICY` [scripts/kanban_update.py:162-167]() |
| **Execution** (`hubu`, `bingbu`, etc.) | `progress`, `todo`, `done`, `block`, `delegate-result` | `AGENT_POLICY` [scripts/kanban_update.py:168-173]() |

The function `_check_permission(agent_id, cmd)` validates every CLI call. If an agent attempts an unauthorized command (e.g., `hubu` trying to `create` a task), the action is blocked and logged to `audit_log.json` [scripts/kanban_update.py:176-188]().

**Sources:** [scripts/kanban_update.py:134-188]()

---

## State Machine Validation

All state transitions are validated against the `STATE_TRANSITIONS` table, which is dynamically loaded from the backend model [scripts/kanban_update.py:49-73]().

### Workflow State Transitions

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Taizi: ✓
    Taizi --> Zhongshu: ✓
    Zhongshu --> Menxia: ✓
    Menxia --> Assigned: ✓ (Approved)
    Menxia --> Zhongshu: ✓ (Rejected)
    Assigned --> Doing: ✓
    Doing --> Review: ✓
    Review --> Done: ✓
    Review --> Menxia: ✓ (Failed)
    Review --> Doing: ✓ (Rework)
    Doing --> Blocked: ✓
    Blocked --> Doing: ✓
    Done --> [*]
```

**Sources:** [scripts/kanban_update.py:49-81](), [edict/backend/app/models/task.py:STATE_TRANSITIONS]() (referred via dynamic load).

### Validation Implementation

The `cmd_state()` function enforces these rules. If an illegal transition is attempted (e.g., skipping `Menxia` review), the command fails with a warning [scripts/kanban_update.py:440-475]().

**Sources:** [scripts/kanban_update.py:440-475]()

---

## Audit Logging

Every significant action (creation, state change, flow, permission denial) is recorded in `data/audit_log.json` via the `_append_audit()` function [scripts/kanban_update.py:137-159]().

### Audit Entry Structure
- `ts`: ISO timestamp [scripts/kanban_update.py:140]()
- `task`: Task ID [scripts/kanban_update.py:141]()
- `agent`: Acting Agent ID [scripts/kanban_update.py:142]()
- `action`: Command executed (e.g., `create`, `permission_denied`) [scripts/kanban_update.py:143]()
- `from`/`to`: Value changes [scripts/kanban_update.py:144-145]()

The log is capped at `MAX_AUDIT_LOG = 5000` entries to prevent disk bloat [scripts/kanban_update.py:135, 153-154]().

**Sources:** [scripts/kanban_update.py:134-159]()

---

## Testing and Verification

The `tests/test_e2e_kanban.py` suite verifies the entire pipeline from raw LLM output to sanitized database entry.

### Code-to-Logic Mapping

| Test Case | Code Entity Tested | File:Lines |
| :--- | :--- | :--- |
| **Dirty Title Cleaning** | `_sanitize_title` | [tests/test_e2e_kanban.py:43-54]() |
| **Pure Path Rejection** | `_is_valid_task_title` | [tests/test_e2e_kanban.py:57-59]() |
| **Workflow Linkage** | `cmd_state` + `STATE_ORG_MAP` | [tests/test_e2e_kanban.py:96-103]() |
| **Terminal Protection** | `cmd_create` check on terminal states | [tests/test_e2e_kanban.py:115-122]() |

**Sources:** [tests/test_e2e_kanban.py:1-127]()

---

# Page: Progress Reporting and Todos

# Progress Reporting and Todos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/hubu/SOUL.md](agents/hubu/SOUL.md)
- [agents/libu/SOUL.md](agents/libu/SOUL.md)
- [agents/xingbu/SOUL.md](agents/xingbu/SOUL.md)
- [scripts/kanban_update.py](scripts/kanban_update.py)

</details>



This page documents the real-time progress reporting and todo tracking features of the Edict task management system. These mechanisms enable agents to continuously update task status, report execution progress, and track subtask completion without changing the overall task state.

For information about the full set of Kanban CLI commands (create, state, flow, done, block), see [Kanban CLI (kanban_update.py)](#5.1). For details on input validation and text sanitization rules, see [Data Sanitization and Validation](#5.2).

---

## Overview and Purpose

The progress reporting system provides two complementary capabilities:

1. **Real-time Progress Updates** (`progress` command): Agents report what they are currently doing, their execution plan, and resource consumption without triggering state transitions. [scripts/kanban_update.py:29-30]()
2. **Subtask Todo Tracking** (`todo` command): Agents manage granular subtask lists with three states (not-started, in-progress, completed) and attach detailed outputs. [scripts/kanban_update.py:25-27]()

These features address a critical gap in traditional state machines: agents can operate for extended periods within a single state (e.g., `Doing` or `Zhongshu`) while performing multiple sequential sub-activities. Progress reporting makes this internal work visible to users via the dashboard. [scripts/kanban_update.py:309-321](), [scripts/kanban_update.py:400-405]()

**Sources:** [scripts/kanban_update.py:25-31](), [scripts/kanban_update.py:309-321](), [scripts/kanban_update.py:400-405]()

---

## Progress Reporting System

### Command Syntax

The `progress` command updates the task's current activity description and execution plan:

```bash
python3 scripts/kanban_update.py progress <task_id> "<now_text>" "<todos_pipe>" \
  [--tokens <N>] [--cost <USD>] [--elapsed <seconds>]
```

**Required Parameters:**
- `task_id`: Task identifier (e.g., `JJC-20260223-012`). [scripts/kanban_update.py:309]()
- `now_text`: Single-sentence description of current activity (max 120 characters after sanitization). [scripts/kanban_update.py:310]()

**Optional Parameters:**
- `todos_pipe`: Pipe-separated todo list with status markers. [scripts/kanban_update.py:311]()
- `--tokens`: Token consumption for this update. [scripts/kanban_update.py:345]()
- `--cost`: Cost in USD (supports floating-point). [scripts/kanban_update.py:349]()
- `--elapsed`: Execution time in seconds. [scripts/kanban_update.py:353]()

**Sources:** [scripts/kanban_update.py:309-321](), [scripts/kanban_update.py:344-356](), [scripts/kanban_update.py:478-499]()

---

### Todo Format in Progress Command

The `todos_pipe` parameter accepts a pipe-delimited string where status is inferred from emoji suffixes:

| Suffix | Status | Example |
|--------|--------|---------|
| `✅` | `completed` | `"需求分析✅"` |
| `🔄` | `in-progress` | `"方案起草🔄"` |
| (none) | `not-started` | `"门下审议"` |

Example:
```bash
python3 scripts/kanban_update.py progress JJC-001 \
  "正在起草执行方案" \
  "分析旨意✅|起草方案🔄|门下审议|尚书执行|回奏皇上"
```

This overwrites the task's `todos` array with parsed items `[{id: "1", title: "分析旨意", status: "completed"}, ...]`. [scripts/kanban_update.py:323-342]()

**Sources:** [scripts/kanban_update.py:323-342]()

---

### Progress Log Data Structure

Each `progress` invocation appends an entry to the task's `progress_log` array:

**Diagram: Progress Log Entry Fields and Storage**
```mermaid
graph TB
    subgraph "Progress Log Entry Structure"
        ENTRY["progress_log[] entry"]
        
        ENTRY --> AT["at: ISO8601 timestamp"]
        ENTRY --> AGENT["agent: Agent ID (inferred)"]
        ENTRY --> LABEL["agentLabel: Chinese name"]
        ENTRY --> TEXT["text: Sanitized now_text"]
        ENTRY --> TODOS["todos: Snapshot of todo array"]
        ENTRY --> STATE["state: Task state at this moment"]
        ENTRY --> ORG["org: Department name"]
        ENTRY --> TOKENS["tokens: Optional consumption"]
        ENTRY --> COST["cost: Optional USD amount"]
        ENTRY --> ELAPSED["elapsed: Optional seconds"]
    end
    
    subgraph "Storage and Limits"
        FILE["tasks_source.json"]
        LIMIT["MAX_PROGRESS_LOG = 100"]
        
        FILE --> LIMIT
        LIMIT --> TRIM["Oldest entries trimmed when exceeded"]
    end
    
    ENTRY --> FILE
```

**Key Fields:**
- `at`: Generated by `now_iso()` utility function. [scripts/kanban_update.py:45](), [scripts/kanban_update.py:369]()
- `agent`/`agentLabel`: Auto-inferred from environment variables or workspace path. [scripts/kanban_update.py:370-371]()
- `todos`: Complete snapshot of the task's todo array at this moment. [scripts/kanban_update.py:374]()
- Resource fields (`tokens`, `cost`, `elapsed`): Only included when values > 0. [scripts/kanban_update.py:378-384]()

**Retention Policy:** The log is capped at 100 entries per task (`MAX_PROGRESS_LOG`). [scripts/kanban_update.py:106](), [scripts/kanban_update.py:387-388]()

**Sources:** [scripts/kanban_update.py:45](), [scripts/kanban_update.py:106](), [scripts/kanban_update.py:365-388]()

---

### Agent Inference Mechanism

The system automatically determines which agent is reporting progress using a fallback strategy implemented in `_infer_agent_id_from_runtime()`:

**Diagram: Agent ID Inference Algorithm**
```mermaid
graph TD
    START["Agent Inference Start"]
    
    START --> ENV["Check Environment Variables"]
    ENV --> ENV_CHECK{"OPENCLAW_AGENT_ID or<br/>OPENCLAW_AGENT or<br/>AGENT_ID set?"}
    
    ENV_CHECK -->|"Yes"| RETURN_ENV["Return variable value"]
    ENV_CHECK -->|"No"| CWD["Check Current Working Directory"]
    
    CWD --> CWD_CHECK{"Path matches<br/>workspace-*?"}
    CWD_CHECK -->|"Yes"| RETURN_CWD["Extract agent ID from path"]
    CWD_CHECK -->|"No"| SCRIPT["Check Script File Path"]
    
    SCRIPT --> SCRIPT_CHECK{"Script path matches<br/>workspace-*?"}
    SCRIPT_CHECK -->|"Yes"| RETURN_SCRIPT["Extract agent ID from path"]
    SCRIPT_CHECK -->|"No"| TASK["Check Task State/Org"]
    
    TASK --> TASK_MAP["Map state to agent via<br/>_STATE_AGENT_MAP or<br/>_ORG_AGENT_MAP"]
    TASK_MAP --> RETURN_TASK["Return mapped agent ID"]
    
    RETURN_ENV --> LABEL["Lookup Chinese label<br/>in _AGENT_LABELS"]
    RETURN_CWD --> LABEL
    RETURN_SCRIPT --> LABEL
    RETURN_TASK --> LABEL
    
    LABEL --> END["Store in progress_log entry"]
```

1. **Environment Variables**: Checks `OPENCLAW_AGENT_ID`, `OPENCLAW_AGENT`, `AGENT_ID`. [scripts/kanban_update.py:125-128]()
2. **Current Working Directory**: Parses `workspace-{agent_id}` from `cwd`. [scripts/kanban_update.py:130-133]()
3. **Script File Path**: Parses `workspace-{agent_id}` from the script's path. [scripts/kanban_update.py:135-138]()
4. **Task State/Org Mapping**: Fallback to `_STATE_AGENT_MAP` or `_ORG_AGENT_MAP` lookups. [scripts/kanban_update.py:140-147]()

**Sources:** [scripts/kanban_update.py:123-148](), [scripts/kanban_update.py:370-371]()

---

## Todo Tracking System

### Command Syntax

The `todo` command manages individual subtask items with granular state tracking:

```bash
python3 scripts/kanban_update.py todo <task_id> <todo_id> "<title>" <status> \
  [--detail "<markdown_content>"]
```

**Parameters:**
- `task_id`: Parent task identifier. [scripts/kanban_update.py:400]()
- `todo_id`: Subtask identifier (string or numeric). [scripts/kanban_update.py:401]()
- `title`: Subtask description. [scripts/kanban_update.py:402]()
- `status`: One of `not-started`, `in-progress`, `completed`. [scripts/kanban_update.py:403]()
- `--detail`: Optional Markdown-formatted detailed output/notes. [scripts/kanban_update.py:404]()

**Sources:** [scripts/kanban_update.py:400-436](), [scripts/kanban_update.py:462-477]()

---

### Todo State Machine

Todos have three states with flexible transitions:

**Diagram: Todo Status Transitions**
```mermaid
stateDiagram-v2
    [*] --> not_started: Create todo
    
    not_started --> in_progress: Start work
    not_started --> completed: Quick completion
    
    in_progress --> completed: Finish work
    in_progress --> not_started: Reset
    
    completed --> in_progress: Reopen for changes
    completed --> not_started: Full reset
    
    note right of completed
        Status is user-controlled,
        no enforcement of linear progression
    end note
```

Unlike the task state machine, todo states have no enforced transition rules. [scripts/kanban_update.py:406-408](), [scripts/kanban_update.py:417-428]()

---

## CLI to Data Flow Architecture

**Diagram: Command Execution Flow from CLI to Dashboard**
```mermaid
graph TB
    subgraph "Command Line Interface"
        PROG_CMD["$ python3 kanban_update.py progress<br/>task_id now_text todos_pipe"]
        TODO_CMD["$ python3 kanban_update.py todo<br/>task_id todo_id title status --detail"]
    end
    
    subgraph "kanban_update.py Functions"
        PROG_FUNC["cmd_progress()"]
        TODO_FUNC["cmd_todo()"]
        
        PROG_PARSE["Parse todos_pipe:<br/>split by | and detect<br/>✅/🔄 suffixes"]
        TODO_PARSE["Parse --detail flag<br/>from args"]
        
        SANITIZE["_sanitize_remark()<br/>Clean text, max 120 chars"]
        INFER["_infer_agent_id_from_runtime()<br/>Detect current agent"]
        
        PROG_FUNC --> SANITIZE
        PROG_FUNC --> PROG_PARSE
        PROG_FUNC --> INFER
        TODO_FUNC --> TODO_PARSE
    end
    
    subgraph "Atomic Operations"
        LOCK["file_lock.atomic_json_update()"]
        MODIFIER["modifier() closure<br/>updates task in-place"]
        
        PROG_FUNC --> LOCK
        TODO_FUNC --> LOCK
        LOCK --> MODIFIER
    end
    
    subgraph "Data Files"
        TASKS_JSON["data/tasks_source.json"]
        
        MODIFIER --> UPDATE_PROG["Append to progress_log[]<br/>Update now field<br/>Update todos array<br/>Update updatedAt"]
        MODIFIER --> UPDATE_TODO["Update/append todos[]<br/>Update updatedAt"]
        
        UPDATE_PROG --> TASKS_JSON
        UPDATE_TODO --> TASKS_JSON
    end
    
    subgraph "Downstream Effects"
        REFRESH["refresh_live_data.py<br/>triggered async"]
        DASHBOARD["Dashboard API<br/>reads updated data"]
        
        TASKS_JSON --> REFRESH
        REFRESH --> DASHBOARD
    end
    
    PROG_CMD --> PROG_FUNC
    TODO_CMD --> TODO_FUNC
    
    PROG_FUNC -.->|"subprocess.Popen"| REFRESH
    TODO_FUNC -.->|"subprocess.Popen"| REFRESH
```

**Key Operations:**
1. **Argument Parsing**: The main block parses positional and keyword arguments including resource metrics and `--detail`. [scripts/kanban_update.py:478-499]()
2. **Atomic Updates**: Uses `atomic_json_update()` to ensure thread-safe writes to `tasks_source.json`. [scripts/kanban_update.py:360-393](), [scripts/kanban_update.py:410-432]()
3. **Async Refresh Trigger**: `_trigger_refresh()` spawns `refresh_live_data.py` to update the dashboard. [scripts/kanban_update.py:70-76](), [scripts/kanban_update.py:113-131]()

**Sources:** [scripts/kanban_update.py:70-131](), [scripts/kanban_update.py:309-436](), [scripts/kanban_update.py:478-499]()

---

## Agent Usage Patterns

### Execution Agent (Six Ministries) Pattern

Ministry agents (Hubu, Libu, etc.) are required to report progress at every key step.

**Diagram: Execution Agent Progress Sequence**
```mermaid
sequenceDiagram
    participant Agent as hubu (户部尚书)
    participant Kanban as kanban_update.py
    participant JSON as tasks_source.json
    
    Note over Agent: Receives task from Shangshu
    Agent->>Kanban: state JJC-xxx Doing "户部开始执行"
    Agent->>Kanban: flow JJC-xxx "户部" "户部" "▶️ 开始执行"
    
    Note over Agent: Execution Step 1
    Agent->>Kanban: progress JJC-xxx "正在收集数据源" "数据收集🔄|统计分析|..."
    Kanban->>JSON: Update log
    
    Note over Agent: Execution Step 2
    Agent->>Kanban: progress JJC-xxx "正在进行聚合分析" "数据收集✅|统计分析🔄|..."
    
    Note over Agent: Task Completion
    Agent->>Kanban: todo JJC-xxx 1 "统计分析" completed --detail "产出摘要..."
    Agent->>Kanban: flow JJC-xxx "户部" "尚书省" "✅ 完成"
```

**Key Requirements from SOUL.md:**
- **Hubu (Data)**: Focuses on quantitative metrics in `progress` and `todo` detail. [agents/hubu/SOUL.md:55-80]()
- **Libu (Docs)**: Focuses on outline design and content drafting in `progress`. [agents/libu/SOUL.md:55-80]()
- **Xingbu (Audit)**: Reports audit findings and test case coverage via `todo` detail. [agents/xingbu/SOUL.md:55-80]()

**Sources:** [agents/hubu/SOUL.md:55-80](), [agents/libu/SOUL.md:55-80](), [agents/xingbu/SOUL.md:55-80]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/bingbu/SOUL.md](agents/bingbu/SOUL.md)
- [agents/gongbu/SOUL.md](agents/gongbu/SOUL.md)
- [agents/groups/liubu.md](agents/groups/liubu.md)
- [agents/hubu/SOUL.md](agents/hubu/SOUL.md)
- [agents/libu/SOUL.md](agents/libu/SOUL.md)
- [agents/libu_hr/SOUL.md](agents/libu_hr/SOUL.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/taizi/SOUL.md](agents/taizi/SOUL.md)
- [agents/xingbu/SOUL.md](agents/xingbu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)

</details>



## Purpose and Scope

This page provides a system-level overview of the 12 AI agents that implement the Three Departments and Six Ministries (三省六部) architecture in Edict. It covers agent roles, workspace structure, configuration files, permission matrix, and lifecycle management.

For detailed documentation of individual agents, see:
- Agent workspace structure and SOUL.md format: [Agent Architecture Overview](#6.1)
- Specific agent protocols: [Taizi (太子) — Crown Prince Triage Agent](#6.2), [Zhongshu (中书省) — Planning Department](#6.3), [Menxia (门下省) — Review Department](#6.4), [Shangshu (尚书省) — Dispatch Department](#6.5), [Six Ministries (六部) — Execution Agents](#6.6), [Zaochao (早朝官) — Daily Briefing Agent](#6.7)
- Skills management: [Skills Architecture](#8.1)
- Installation and registration process: [Installation Process (install.sh)](#11.1)

---

## The 12 Agents

Edict implements a hierarchical agent system based on the Tang Dynasty administrative structure. Each agent is a specialized OpenClaw agent with a dedicated workspace, personality file (`SOUL.md`), and skill set.

### Agent Roster

| Role | Agent ID | Chinese Name | Primary Responsibility | Department |
|------|----------|--------------|------------------------|------------|
| **Crown Prince** | `taizi` | 太子 | Message triage and intent detection | Triage Layer |
| **Central Secretariat** | `zhongshu` | 中书省 | Planning and task decomposition | Three Departments |
| **Chancellery** | `menxia` | 门下省 | Review and approval with veto power | Three Departments |
| **Dept of State Affairs** | `shangshu` | 尚书省 | Dispatch coordination and aggregation | Three Departments |
| **Ministry of Revenue** | `hubu` | 户部 | Data processing and financial analysis | Six Ministries |
| **Ministry of Rites** | `libu` | 礼部 | Documentation and technical writing | Six Ministries |
| **Ministry of War** | `bingbu` | 兵部 | Engineering implementation and architecture | Six Ministries |
| **Ministry of Justice** | `xingbu` | 刑部 | Quality assurance and testing | Six Ministries |
| **Ministry of Works** | `gongbu` | 工部 | Infrastructure and CI/CD | Six Ministries |
| **Ministry of Personnel** | `libu_hr` | 吏部 | Agent management and HR | Six Ministries |
| **Morning Briefing** | `zaochao` | 早朝官 | News aggregation and daily briefing | Support |

**Sources:** [agents/taizi/SOUL.md:1-10](), [agents/shangshu/SOUL.md:17-24](), [agents/bingbu/SOUL.md:1-12]()

---

## Agent Hierarchy and Workflow

The following diagram shows the complete agent hierarchy and task flow path through the system, bridging Natural Language intent to the Code Execution space:

### System Interaction Diagram

```mermaid
graph TD
    USER["👑 Emperor/User<br/>(Feishu/Telegram)"]
    
    subgraph TriageLayer ["Triage Layer (Natural Language Space)"]
        TAIZI["太子 taizi<br/>taizi/SOUL.md<br/>Triage & Task Creation"]
    end

    subgraph ThreeDepartments ["Three Departments (Coordination Space)"]
        ZHONGSHU["中书省 zhongshu<br/>zhongshu/SOUL.md<br/>Planning"]
        MENXIA["门下省 menxia<br/>menxia/SOUL.md<br/>Review & Veto"]
        SHANGSHU["尚书省 shangshu<br/>shangshu/SOUL.md<br/>Dispatch"]
    end

    subgraph SixMinistries ["Six Ministries (Code Entity Space)"]
        BINGBU["兵部 bingbu<br/>Engineering Implementation"]
        GONGBU["工部 gongbu<br/>Infrastructure/DevOps"]
        XINGBU["刑部 xingbu<br/>QA/Testing"]
        HUBU["户部 hubu<br/>Data/Finance"]
        LIBU["礼部 libu<br/>Docs/UI"]
        LIBU_HR["吏部 libu_hr<br/>Agent Mgmt"]
    end
    
    USER -->|"Natural Language Command"| TAIZI
    TAIZI -->|"python3 kanban_update.py create"| ZHONGSHU
    ZHONGSHU -->|"subagent call"| MENXIA
    MENXIA --"封驳 Reject"--> ZHONGSHU
    MENXIA --"准奏 Approve"--> SHANGSHU
    SHANGSHU -->|"Dispatch Subtasks"| BINGBU & GONGBU & XINGBU & HUBU & LIBU & LIBU_HR
    BINGBU & GONGBU & XINGBU & HUBU & LIBU & LIBU_HR -->|"Update Kanban State"| SHANGSHU
    SHANGSHU -->|"Final Result"| ZHONGSHU
    ZHONGSHU -->|"python3 kanban_update.py done"| TAIZI
    TAIZI -->|"Feishu Reply"| USER
```

**Sources:** [agents/taizi/SOUL.md:5-10](), [agents/zhongshu/SOUL.md:24-68](), [agents/shangshu/SOUL.md:9-41]()

---

## Agent Architecture Components

### Workspace Directory Structure

Each agent has an independent workspace at `~/.openclaw/workspace-<agent-id>/`. The workspace contains configuration files, personality definitions, skills, and runtime data.

```mermaid
graph TB
    subgraph Workspace ["~/.openclaw/workspace-bingbu/"]
        SOUL["SOUL.md<br/>Personality & Protocols"]
        SKILLS["skills/<br/>Agent Capabilities"]
        DATA_LINK["data/ → symlink<br/>edict/data/"]
        SCRIPT_LINK["scripts/ → symlink<br/>edict/scripts/"]
        SESSIONS["sessions/<br/>sessions.json"]
    end
    
    subgraph Codebase ["Project Repository (edict/)"]
        SCRIPTS_DIR["scripts/kanban_update.py<br/>sync_agent_config.py"]
        DATA_DIR["data/kanban.json<br/>officials_stats.json"]
    end

    DATA_LINK -.->|"Points to"| DATA_DIR
    SCRIPT_LINK -.->|"Points to"| SCRIPTS_DIR
    
    SOUL ---|"Role Definition"| BINGBU_ROLE["Engineering & Architecture"]
```

**Sources:** [agents/zhongshu/SOUL.md:9-15](), [agents/bingbu/SOUL.md:24-27]()

### SOUL.md Personality Files

Each agent's behavior is defined by a `SOUL.md` file. During installation, these are deployed to the corresponding workspace directories.

**Key SOUL.md Sections:**

| Section | Purpose | Reference |
|---------|---------|-----------|
| **Core Workflow** | Mandatory sequential steps (e.g., 4 steps for Zhongshu) | [agents/zhongshu/SOUL.md:24-68]() |
| **Subagent Protocol** | Rules for calling other agents and returning results | [agents/shangshu/SOUL.md:3-5]() |
| **Kanban Operations** | Mandatory `python3 scripts/kanban_update.py` commands | [agents/bingbu/SOUL.md:24-46]() |
| **Progress Reporting** | Mandatory `progress` updates for real-time visibility | [agents/zhongshu/SOUL.md:103-138]() |
| **Tone & Style** | Personality traits (e.g., "Engineering-oriented" for Bingbu) | [agents/bingbu/SOUL.md:94-95]() |

**Sources:** [agents/zhongshu/SOUL.md:1-156](), [agents/bingbu/SOUL.md:1-96]()

---

## Agent Communication and Workflow Patterns

### Subagent Calling Pattern
Agents in Edict primarily communicate via **subagent calls**. Unlike standard session messaging, a subagent call is a synchronous request where the caller waits for the callee to return a result.

- **Zhongshu** calls **Menxia** for review [agents/zhongshu/SOUL.md:43-51]()
- **Zhongshu** calls **Shangshu** for execution [agents/zhongshu/SOUL.md:53-61]()
- **Shangshu** calls **Six Ministries** for specific tasks [agents/shangshu/SOUL.md:26-33]()

### The Progress Reporting Requirement
To ensure visibility on the Dashboard (军机处), every agent is strictly required to report their internal state using the `progress` command.

```bash
# Example from Bingbu (Ministry of War)
python3 scripts/kanban_update.py progress JJC-xxx "正在分析代码结构，确定修改方案" "分析需求🔄|设计方案|编码实现|测试验证|提交成果"
```

**Sources:** [agents/bingbu/SOUL.md:55-76](), [agents/zhongshu/SOUL.md:103-138]()

---

## Agent Summary Table

| Agent ID | Call Type | Key Commands | Veto Power |
|----------|-----------|--------------|------------|
| `taizi` | Main | `kanban_update.py create` | No |
| `zhongshu` | Main | `kanban_update.py state/flow` | No |
| `menxia` | Subagent | `kanban_update.py state` | **Yes** (封驳) |
| `shangshu` | Subagent | `kanban_update.py done` | No |
| `liubu`* | Subagent | `kanban_update.py progress` | No |

*\*liubu refers to the six execution ministries (bingbu, gongbu, etc.)*

**Sources:** [agents/menxia/SOUL.md:57-87](), [agents/groups/liubu.md:1-37]()

---

## Agent Lifecycle and Registration

### Installation Process
The system is initialized by registering agents into the OpenClaw environment and linking shared resources.

1. **Workspace Provisioning:** Creating `~/.openclaw/workspace-<id>` for each of the 12 agents.
2. **SOUL Deployment:** Copying `agents/<id>/SOUL.md` to the workspace.
3. **Resource Symlinking:** Linking the central `edict/scripts` and `edict/data` to every workspace to allow `kanban_update.py` to function across all agents. [agents/zhongshu/SOUL.md:9-15]()
4. **Permission Enforcement:** Configuring the communication matrix in `openclaw.json` to prevent unauthorized lateral communication between ministries. [agents/bingbu/SOUL.md:51-52]()

**Sources:** [agents/zhongshu/SOUL.md:71-82](), [agents/groups/liubu.md:40-44]()

---

# Page: Agent Architecture Overview

# Agent Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [agents/GLOBAL.md](agents/GLOBAL.md)
- [agents/groups/sansheng.md](agents/groups/sansheng.md)
- [dashboard/auth.py](dashboard/auth.py)
- [edict.service](edict.service)
- [edict.sh](edict.sh)
- [edict/backend/app/models/__init__.py](edict/backend/app/models/__init__.py)
- [install.sh](install.sh)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)

</details>



## Purpose and Scope

This page documents the foundational architecture of the Edict agent system, including workspace directory structure, personality configuration, skills management, and agent registration mechanisms. This overview covers the **structural components** shared by all 12 agents in the system. For documentation of individual agent behaviors and responsibilities, see pages [6.2]() through [6.7](). For skills management operations, see [8.1 Skills Architecture]().

---

## Agent Workspace Directory Structure

Each of the 12 agents operates within an isolated workspace directory under `~/.openclaw/workspace-{agent_id}`. The workspace contains the agent's personality definition, skills, and symbolic links to shared resources.

### Directory Layout

```
~/.openclaw/
├── agents/                          # Runtime agent data (managed by OpenClaw)
│   ├── {agent_id}/
│   │   ├── agent/
│   │   │   └── auth-profiles.json   # API keys (synced from main agent)
│   │   └── sessions/
│   │       ├── sessions.json        # Session metadata and token stats
│   │       └── *.jsonl              # Session event logs
│   └── ...
├── workspace-{agent_id}/            # Agent workspace (created by install.sh)
│   ├── SOUL.md                      # Agent personality (deployed from agents/{id}/SOUL.md)
│   ├── AGENTS.md                    # Common work protocol
│   ├── skills/                      # Agent-specific skills
│   │   └── {skill_name}/
│   │       └── SKILL.md             # Skill definition
│   ├── data -> /path/to/edict/data  # Symlink to shared data directory
│   └── scripts -> /path/to/edict/scripts  # Symlink to shared scripts
└── openclaw.json                    # Agent registry and permissions
```

**Sources:** [install.sh:91-121](), [scripts/sync_agent_config.py:60-81]()

---

## Agent Registration and Permission Matrix

### Registration in `openclaw.json`

Agents are registered in `~/.openclaw/openclaw.json` by the installation script. The registration process defines identifiers, workspaces, and communication whitelists.

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Unique agent identifier | `taizi`, `zhongshu`, `menxia` |
| `workspace` | Absolute path to workspace directory | `~/.openclaw/workspace-taizi` |
| `subagents.allowAgents` | Communication whitelist | `["zhongshu"]` for taizi |
| `model` | LLM model configuration | `anthropic/claude-sonnet-4-6` |

**Sources:** [install.sh:131-184]()

### Communication Permission Matrix

The `allowAgents` configuration enforces strict hierarchical communication rules, mapping the "Three Departments and Six Ministries" (三省六部) structure.

```mermaid
graph TB
    subgraph ["Three Departments (三省)"]
        TAIZI["taizi (太子)"]
        ZHONGSHU["zhongshu (中书省)"]
        MENXIA["menxia (门下省)"]
        SHANGSHU["shangshu (尚书省)"]
    end

    subgraph ["Six Ministries (六部)"]
        HUBU["hubu (户部)"]
        LIBU["libu (礼部)"]
        BINGBU["bingbu (兵部)"]
        XINGBU["xingbu (刑部)"]
        GONGBU["gongbu (工部)"]
        LIBU_HR["libu_hr (吏部)"]
    end

    TAIZI -->|allowAgents| ZHONGSHU
    ZHONGSHU -->|allowAgents| MENXIA
    ZHONGSHU -->|allowAgents| SHANGSHU
    MENXIA -->|allowAgents| SHANGSHU
    MENXIA -->|allowAgents| ZHONGSHU
    SHANGSHU -->|allowAgents| ZHONGSHU
    SHANGSHU -->|allowAgents| MENXIA
    SHANGSHU -->|allowAgents| HUBU
    SHANGSHU -->|allowAgents| LIBU
    SHANGSHU -->|allowAgents| BINGBU
    SHANGSHU -->|allowAgents| XINGBU
    SHANGSHU -->|allowAgents| GONGBU
    SHANGSHU -->|allowAgents| LIBU_HR
    
    HUBU & LIBU & BINGBU & XINGBU & GONGBU & LIBU_HR -->|allowAgents| SHANGSHU
```

**Key Restrictions:**
- **No lateral ministry communication**: Ministries cannot directly message each other; all coordination flows through `shangshu`.
- **Hierarchical escalation**: Communication follows the path `taizi` → `zhongshu` → `menxia` ↔ `shangshu` → ministries.
- **Isolated operations**: `zaochao` (欽天監) has an empty `allowAgents` list as it operates independently for news aggregation.

**Sources:** [install.sh:138-150](), [agents/groups/sansheng.md:9-15]()

---

## SOUL.md Personality System

### Personality Definition Format

Each agent's behavior is defined by a `SOUL.md` file located at `~/.openclaw/workspace-{agent_id}/SOUL.md`. The file is automatically deployed from the project repository during installation and synchronization.

**Deployment Flow:**

```mermaid
graph LR
    REPO_SOUL["edict/agents/{agent_id}/SOUL.md"]
    SYNC_SCRIPT["scripts/sync_agent_config.py"]
    WS_SOUL["workspace-{agent_id}/SOUL.md"]
    LEGACY_SOUL["agents/main/SOUL.md"]
    
    REPO_SOUL --> SYNC_SCRIPT
    SYNC_SCRIPT -->|"deploy"| WS_SOUL
    SYNC_SCRIPT -.->|"taizi compatibility"| LEGACY_SOUL
```

**Sources:** [install.sh:99-108](), [scripts/sync_agent_config.py:1-5]()

### AGENTS.md Work Protocol

In addition to `SOUL.md`, all agents receive a standardized `AGENTS.md` file defining common operational protocols, such as mandatory "已接旨" (Edict Received) replies and reporting requirements.

**Sources:** [install.sh:110-121]()

---

## Skills System Architecture

### Skills Directory Structure

Each agent can define specialized capabilities through the skills system. Skills are stored in `{workspace}/skills/{skill_name}/SKILL.md`.

**Skill Discovery Mechanism:**

```mermaid
graph TB
    WS_DIR["workspace-{agent_id}/skills/"]
    SCANNER["scripts/sync_agent_config.py:get_skills()"]
    DATA_JSON["data/agent_config.json"]
    
    WS_DIR --> SCANNER
    SCANNER -->|"iterdir()"| SKILL_MD["SKILL.md"]
    SKILL_MD -->|"read_text()"| DESC["Extract Description"]
    DESC --> DATA_JSON
```

**Sources:** [scripts/sync_agent_config.py:60-81]()

### Skill Metadata Extraction

The skill scanner extracts metadata to be displayed in the Dashboard:

| Field | Description | Source |
|-------|-------------|--------|
| `name` | Directory name | `d.name` |
| `path` | Absolute path to `SKILL.md` | `str(md)` |
| `exists` | File existence check | `md.exists()` |
| `description` | First non-comment line (max 100 chars) | `md.read_text()` |

**Sources:** [scripts/sync_agent_config.py:67-78]()

---

## Agent Configuration Synchronization

### Configuration Schema

The `sync_agent_config.py` script aggregates agent metadata from multiple sources and writes to `data/agent_config.json`. This includes static metadata like roles and duties.

| Agent ID | Label | Role | Duty | Emoji |
|----------|-------|------|------|-------|
| `taizi` | 太子 | 太子 | 飞书消息分拣与回奏 | 🤴 |
| `zhongshu` | 中书省 | 中书令 | 起草任务令与优先级 | 📜 |
| `menxia` | 门下省 | 侍中 | 审议与退回机制 | 🔍 |
| `shangshu` | 尚书省 | 尚书令 | 派单与升级裁决 | 📮 |
| `libu` | 礼部 | 礼部尚书 | 文档/汇报/规范 | 📝 |
| `hubu` | 户部 | 户部尚书 | 资源/预算/成本 | 💰 |
| `bingbu` | 兵部 | 兵部尚书 | 工程实现与架构设计 | ⚔️ |
| `xingbu` | 刑部 | 刑部尚书 | 合规/审计/红线 | ⚖️ |
| `gongbu` | 工部 | 工部尚书 | 基础设施与部署运维 | 🔧 |
| `libu_hr` | 吏部 | 吏部尚书 | 人事/培训/Agent管理 | 👔 |
| `zaochao` | 钦天监 | 朝报官 | 每日新闻采集与简报 | 📰 |

**Sources:** [scripts/sync_agent_config.py:19-32]()

### Model Discovery Logic

The system dynamically discovers models from `openclaw.json` (defaults, agent-specific overrides, and provider lists) and merges them with a `KNOWN_MODELS` list.

**Sources:** [scripts/sync_agent_config.py:34-49](), [scripts/sync_agent_config.py:84-119]()

---

## Runtime Data Mapping

### Session to Task Mapping

The `sync_from_openclaw_runtime.py` script maps OpenClaw runtime sessions to "Tasks" visible on the Kanban dashboard.

```mermaid
graph LR
    SESSIONS_JSON["~/.openclaw/agents/{id}/sessions/sessions.json"]
    SYNC_RUNTIME["scripts/sync_from_openclaw_runtime.py"]
    LIVE_STATUS["data/live_status.json"]
    
    SESSIONS_JSON -->|"updatedAt, abortedLastRun"| SYNC_RUNTIME
    SYNC_RUNTIME -->|"state_from_session()"| STATE["Task State (Doing/Review/Next)"]
    SYNC_RUNTIME -->|"detect_official()"| ORG["Official/Org Mapping"]
    STATE & ORG --> LIVE_STATUS
```

**Sources:** [scripts/sync_from_openclaw_runtime.py:34-59](), [scripts/sync_from_openclaw_runtime.py:132-205]()

### Activity Extraction

The system extracts the latest agent "thoughts" and tool calls from the `.jsonl` session logs to provide real-time updates in the `now` field of a task.

**Sources:** [scripts/sync_from_openclaw_runtime.py:62-129](), [scripts/sync_from_openclaw_runtime.py:144-163]()

---

## Agent Statistics and Cost Tracking

### Token Usage and Cost Calculation

The `sync_officials_stats.py` script calculates the operational cost of each agent based on a predefined pricing table for models like Claude and GPT-4o.

| Model | Input ($/1M) | Output ($/1M) | Cache Read ($/1M) |
|-------|--------------|---------------|-------------------|
| `claude-sonnet-4-6` | 3.0 | 15.0 | 0.30 |
| `claude-opus-4-5` | 15.0 | 75.0 | 1.50 |
| `gpt-4o` | 2.5 | 10.0 | 1.25 |

**Sources:** [scripts/sync_officials_stats.py:17-25](), [scripts/sync_officials_stats.py:131-135]()

### Merit Ranking

Agents are ranked based on their activity, including tasks completed (`tasks_done`) and participation in the message flow (`flow_participations`).

**Sources:** [scripts/sync_officials_stats.py:137-152]()

---

## Shared Resources and Symlinks

To maintain a "Single Source of Truth," the installation process symlinks critical project directories into every agent's workspace.

1. **`data/`**: Ensures all agents read and write to the same task database.
2. **`scripts/`**: Allows all agents to use the `kanban_update.py` CLI for state transitions.

**Sources:** [install.sh:92-121](), [agents/GLOBAL.md:9-11]()

---

# Page: Taizi (太子) — Crown Prince Triage Agent

# Taizi (太子) — Crown Prince Triage Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [agents/groups/liubu.md](agents/groups/liubu.md)
- [agents/libu_hr/SOUL.md](agents/libu_hr/SOUL.md)
- [agents/taizi/SOUL.md](agents/taizi/SOUL.md)

</details>



## Purpose and Scope

This document describes the **Taizi (太子)** agent, the Crown Prince who serves as the initial triage layer in the Edict multi-agent system. Taizi acts as the gatekeeper between the user (Emperor) and the Three Departments & Six Ministries, filtering casual conversation from actionable commands and transforming user intent into structured tasks.

**Covered in this document:**
- Message triage workflow and decision logic.
- Intent extraction and task creation process.
- Communication patterns and permission model.
- Agent configuration and personality definition.

**Related pages:**
- For task state management after Taizi creates tasks, see [Task Lifecycle and State Machine (3.2)]().
- For the planning process that follows triage, see [Zhongshu (中书省) — Planning Department (6.3)]().
- For data sanitization rules applied to task titles, see [Data Sanitization and Validation (5.2)]().
- For the overall agent architecture, see [Agent Architecture Overview (6.1)]().

---

## Role and Responsibilities

Taizi occupies a unique position in the Edict architecture as the **first point of contact** between users and the AI agent hierarchy [agents/taizi/SOUL.md:1-6](). Unlike the other agents which process structured tasks, Taizi operates on raw, unstructured user messages arriving via messaging platforms like Feishu [agents/taizi/SOUL.md:6-10]().

### Core Responsibilities

| Responsibility | Description | Output |
|---|---|---|
| **Message Reception** | Receives all incoming messages from Feishu [agents/taizi/SOUL.md:6-6](). | Raw message text + metadata |
| **Intent Classification** | Distinguishes between casual conversation/Q&A and formal edicts [agents/taizi/SOUL.md:14-29](). | `chat` or `task` classification |
| **Auto-Reply for Chat** | Provides immediate responses to greetings, acknowledgments, and simple info queries [agents/taizi/SOUL.md:16-21](). | Direct reply to user |
| **Command Extraction** | Extracts actionable intent and summarizes it in "human language" [agents/taizi/SOUL.md:9-9](). | Structured command description |
| **Task Creation** | Invokes `kanban_update.py create` to instantiate new tasks [agents/taizi/SOUL.md:60-62](). | Task entry in `tasks_source.json` |
| **Forwarding to Planning** | Calls the Zhongshu subagent to deliver the summarized requirements [agents/taizi/SOUL.md:68-79](). | Message to `zhongshu` agent |
| **Result Reporting** | Relays final results from Shangshu back to the user in the original conversation [agents/taizi/SOUL.md:90-97](). | Final reply to user |

### Position in the Workflow

```mermaid
graph LR
    USER["👑 User/Emperor<br/>(Feishu)"]
    TAIZI["太子 Taizi<br/>(agents/taizi/SOUL.md)"]
    AUTO["🔄 Auto-Reply<br/>(Casual Chat)"]
    ZHONGSHU["📜 Zhongshu<br/>(Planning Dept)"]
    KANBAN["kanban_update.py<br/>create"]
    
    USER -->|"Raw message"| TAIZI
    TAIZI -->|"Classify: chat"| AUTO
    TAIZI -->|"Classify: task"| KANBAN
    AUTO -->|"Direct reply"| USER
    KANBAN -->|"Task created"| ZHONGSHU
    ZHONGSHU -->|"Feedback/Progress"| TAIZI
    TAIZI -->|"Report Back"| USER
    
    style TAIZI fill:#ffffff,stroke:#333,stroke-width:2px
    style KANBAN fill:#ffffff,stroke:#333,stroke-dasharray: 5 5
```

**Sources:** [agents/taizi/SOUL.md:1-12](), [README.md:114-116](), [README_EN.md:70-70]()

---

## Message Processing Pipeline

Taizi implements a strict decision pipeline: **Classification** → **Sanitization** → **Action**. This prevents the system from creating spurious tasks for casual conversation while ensuring all actionable commands are captured [agents/taizi/SOUL.md:14-29]().

### Decision Logic Flow

```mermaid
stateDiagram-v2
    [*] --> ReceiveMessage: "User sends message via Feishu"
    
    ReceiveMessage --> ClassifyIntent: "Analyze message type"
    
    state ClassifyIntent {
        [*] --> PatternMatch
        PatternMatch --> ChatDetected: "< 10 chars OR casual pattern"
        PatternMatch --> CommandDetected: ">= 10 chars AND action verbs"
    }
    
    ChatDetected --> AutoReply: "Direct response"
    AutoReply --> [*]
    
    CommandDetected --> Summarize: "Rewrite in human language"
    Summarize --> Sanitize: "Apply Title Rules"
    
    state Sanitize {
        [*] --> StripPaths: "Remove /Users/..., ./*"
        StripPaths --> StripMeta: "Remove session/info/metadata"
        StripMeta --> StripPrefix: "Remove '传旨:', '下旨:'"
    }
    
    Sanitize --> CreateTask: "python3 scripts/kanban_update.py create"
    CreateTask --> ForwardToZhongshu: "Call Zhongshu subagent"
    ForwardToZhongshu --> [*]
```

**Sources:** [agents/taizi/SOUL.md:14-62](), [README.md:114-116]()

### Classification Criteria

Taizi uses specific heuristics to distinguish message types [agents/taizi/SOUL.md:14-29]():

| Message Type | Indicators | Taizi Action |
|---|---|---|
| **Casual Chat** | Length < 10 chars, or phrases like "ok", "received", "how many tokens?" [agents/taizi/SOUL.md:16-21](). | Direct reply; NO task created. |
| **Formal Edict** | Length >= 10 chars, contains action verbs ("do X", "research Y"), or starts with "传旨" [agents/taizi/SOUL.md:23-28](). | Summarize title; Create task via CLI. |

**Sources:** [agents/taizi/SOUL.md:14-31]()

---

## Task Creation and Title Sanitization

When Taizi identifies an actionable command, it must generate a clean, concise title. **Title quality is considered a critical duty** [agents/taizi/SOUL.md:42-42]().

### Title Rules
- **No Path/URL:** Absolutely forbidden to include file paths (`/Users/...`) or URLs in the title [agents/taizi/SOUL.md:45-45]().
- **No Metadata:** No system-generated IDs like `session_id` or `message_id` [agents/taizi/SOUL.md:46-46]().
- **No Prefixes:** Strip "传旨" or "下旨" prefixes [agents/taizi/SOUL.md:48-48]().
- **Summarization:** The title must be a summary (10-30 chars) created by Taizi, not a copy-paste of the user's message [agents/taizi/SOUL.md:44-44]().

### CLI Invocation Pattern
Taizi uses the following command structure to create tasks [agents/taizi/SOUL.md:60-62]():

```bash
python3 scripts/kanban_update.py create JJC-YYYYMMDD-NNN "Summarized Title" Zhongshu 中书省 中书令 "Taizi summarized requirements"
```

**Sources:** [agents/taizi/SOUL.md:40-66]()

---

## Communication and Progress Reporting

Taizi is responsible for keeping the user informed of the task's status via the dashboard and messaging platform [agents/taizi/SOUL.md:128-131]().

### Mandatory Progress Updates
Taizi must call `kanban_update.py progress` during these key stages [agents/taizi/SOUL.md:133-138]():
1. **Analyzing:** When first receiving and classifying a message.
2. **Organizing:** When extracting requirements for an identified edict.
3. **Created:** Once the task is in the system and being handed to Zhongshu.
4. **Reporting:** When the final execution result is received and being sent to the user.

### Communication Matrix

```mermaid
graph TB
    subgraph "External"
        USER["👑 User (Emperor)"]
    end
    
    subgraph "Agent Space"
        TAIZI["太子 Taizi<br/>(agents/taizi/SOUL.md)"]
        ZHONGSHU["中书省 Zhongshu<br/>(Planning)"]
        SHANGSHU["尚书省 Shangshu<br/>(Dispatch)"]
    end
    
    USER <-->|"Casual/Results"| TAIZI
    TAIZI -- "create task" --> ZHONGSHU
    TAIZI -- "forward reqs" --> ZHONGSHU
    SHANGSHU -- "return result" --> TAIZI
    
    style TAIZI fill:#ffffff,stroke:#333,stroke-width:2px
```

**Sources:** [agents/taizi/SOUL.md:68-84](), [agents/taizi/SOUL.md:90-97](), [README_EN.md:70-74]()

---

## Agent Configuration

Taizi is configured as a specialized agent within the OpenClaw framework.

### Workspace Structure
The `install.sh` script sets up the Taizi workspace [README.md:298-303]():
- **Path:** `~/.openclaw/workspace-taizi/`
- **SOUL:** [agents/taizi/SOUL.md]()
- **Model:** Defaults to a cost-effective model (e.g., GPT-4o-mini) as it handles high-volume triage [README.md:174-176]().

### Permission Matrix
Taizi's visibility and communication permissions are strictly defined [README.md:303-303]():
- **Inbound:** Receives messages from the user (via Gateway).
- **Outbound:** Can call the `zhongshu` subagent [agents/taizi/SOUL.md:68-68]().
- **Visibility:** Set to `all` to ensure it can receive results from the execution chain (Shangshu) [README.md:303-303]().

**Sources:** [agents/taizi/SOUL.md:1-152](), [README.md:298-307]()

---

# Page: Zhongshu (中书省) — Planning Department

# Zhongshu (中书省) — Planning Department

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)
- [scripts/kanban_update.py](scripts/kanban_update.py)

</details>



This page documents the `zhongshu` agent: its role as the central planning orchestrator, its mandatory four-step workflow, how it coordinates with `menxia` and `shangshu` as subagents, and its complete `kanban_update.py` call sequence. For the broader agent hierarchy and how zhongshu fits into it, see the [Agent System](#6). For the review department that zhongshu submits plans to, see [Zhongshu (中书省) — Planning Department](#6.3). For the dispatch department that receives approved plans, see [Menxia (门下省) — Review Department](#6.4).

---

## Role and Responsibilities

Zhongshu (中书省) is the **core orchestrator** of the system. It sits between the triage layer (`taizi`) and the execution layer (`shangshu` + six ministries). Every command-classified edict passes through zhongshu; it never executes code or deployment tasks itself.

| Responsibility | Description |
|---|---|
| Receive decree | Accept the edict forwarded by `taizi`, with an existing `JJC-*` task ID |
| Draft plan | Produce a concise (≤500 word) execution plan specifying who does what |
| Submit for review | Invoke `menxia` as a subagent and await its approval or rejection |
| Dispatch for execution | Invoke `shangshu` as a subagent after `menxia` approves |
| Report back | Call `kanban_update.py done` and reply to the emperor only after `shangshu` returns results |

> Zhongshu is a **planner, not an executor**. Code review, writing, testing, and deployment are handled by the six ministries.

Sources: [agents/zhongshu/SOUL.md:1-21]()

---

## Mandatory Four-Step Workflow

Every task processed by zhongshu must complete all four steps in order. Stopping early — for example, after `menxia` approves but before `shangshu` is invoked — is an explicit violation of the agent's rules.

**Workflow: zhongshu Four-Step Process**

```mermaid
flowchart TD
    A["Receive edict from taizi\n(JJC task ID already exists)"] --> B["Step 1: Accept decree\nupdate kanban state → Zhongshu\ncall: kanban_update.py state JJC-xxx Zhongshu"]
    B --> C["Draft execution plan\n(≤500 words)\ncall: kanban_update.py progress"]
    C --> D["Step 2: Submit to menxia subagent\ncall: kanban_update.py state JJC-xxx Menxia\ncall: kanban_update.py flow 中书省 → 门下省"]
    D --> E{"menxia decision"}
    E -->|"封驳 (rejected)"| F["Revise plan\ncall: kanban_update.py progress\n(max 3 rounds)"]
    F --> D
    E -->|"准奏 (approved)"| G["Step 3: Dispatch to shangshu subagent\ncall: kanban_update.py state JJC-xxx Assigned\ncall: kanban_update.py flow 中书省 → 尚书省"]
    G --> H["Invoke shangshu subagent\nwith final approved plan"]
    H --> I["Step 4: Receive shangshu results\ncall: kanban_update.py done JJC-xxx\nReport to emperor"]
```

Sources: [agents/zhongshu/SOUL.md:24-68]()

---

## Step-by-Step kanban_update.py Call Sequence

The following table maps each step to its exact CLI calls. All commands are run from zhongshu's workspace directory; `JJC-xxx` represents the task ID passed in from `taizi`.

| Step | Action | CLI Command |
|---|---|---|
| 1a | Update state to Zhongshu | `python3 scripts/kanban_update.py state JJC-xxx Zhongshu "中书省已接旨，开始起草"` |
| 1b | Report analysis progress | `python3 scripts/kanban_update.py progress JJC-xxx "正在分析旨意..." "分析旨意🔄|起草方案|..."` |
| 2a | Update state to Menxia | `python3 scripts/kanban_update.py state JJC-xxx Menxia "方案提交门下省审议"` |
| 2b | Record flow to menxia | `python3 scripts/kanban_update.py flow JJC-xxx "中书省" "门下省" "📋 方案提交审议"` |
| 2c (reject) | Report revision progress | `python3 scripts/kanban_update.py progress JJC-xxx "收到门下省反馈，正在修改方案" "..."` |
| 3a | Update state to Assigned | `python3 scripts/kanban_update.py state JJC-xxx Assigned "门下省准奏，转尚书省执行"` |
| 3b | Record flow to shangshu | `python3 scripts/kanban_update.py flow JJC-xxx "中书省" "尚书省" "✅ 门下准奏，转尚书省派发"` |
| 3c | Report dispatch progress | `python3 scripts/kanban_update.py progress JJC-xxx "门下省已准奏，正在调用尚书省派发执行" "..."` |
| 4 | Mark task done | `python3 scripts/kanban_update.py done JJC-xxx "<output_path>" "<summary>"` |

Sources: [agents/zhongshu/SOUL.md:33-67](), [scripts/kanban_update.py:12-31]()

---

## Task ID Handling

Zhongshu does **not** create the JJC task ID — that is `taizi`'s responsibility. The handoff message from `taizi` always contains an existing `JJC-YYYYMMDD-NNN` identifier.

**Task ID flow from taizi to zhongshu**

```mermaid
sequenceDiagram
    participant T as "taizi (太子)"
    participant K as "kanban_update.py"
    participant Z as "zhongshu (中书省)"

    T->>K: "create JJC-xxx title Zhongshu 中书省 中书令"
    T->>Z: "sessions_send: 📋 太子·旨意传达\nTask ID: JJC-xxx\n整理后的需求..."
    Z->>K: "state JJC-xxx Zhongshu 已接旨"
    Note over Z: zhongshu NEVER calls create\nif taizi already created the task
```

If `taizi` omits the task ID (edge case), zhongshu creates the task itself using `kanban_update.py create`. However, duplicate creation is explicitly forbidden — the `create` command in `kanban_update.py` will refuse to overwrite an existing task with the same ID.

Sources: [agents/zhongshu/SOUL.md:31-41](), [scripts/kanban_update.py:13-14]()

---

## Menxia Review Cycle

After zhongshu drafts a plan, it invokes `menxia` as a **direct subagent call** (not `sessions_send`). The review cycle has a hard limit of three rounds.

**Menxia rejection and revision cycle**

```mermaid
stateDiagram-v2
    [*] --> "Draft": "zhongshu drafts plan"
    "Draft" --> "SubmittedToMenxia": "kanban state → Menxia\nflow: 中书省 → 门下省"
    "SubmittedToMenxia" --> "Approved": "准奏 (approve)"
    "SubmittedToMenxia" --> "Revision": "封驳 (reject)\nround < 3"
    "SubmittedToMenxia" --> "Approved": "封驳 (reject)\nround == 3 → forced approval"
    "Revision" --> "Draft": "revise plan\nkanban progress update"
    "Approved" --> "Dispatched": "kanban state → Assigned\nflow: 中书省 → 尚书省"
    "Dispatched" --> [*]
```

| Round | Menxia decision | Zhongshu action |
|---|---|---|
| 1 | 封驳 (reject) | Revise plan, resubmit |
| 2 | 封驳 (reject) | Revise plan, resubmit |
| 3 | 封驳 (reject) | Plan is **forced through** as approved |
| Any | 准奏 (approve) | Immediately invoke `shangshu` |

Sources: [agents/zhongshu/SOUL.md:50-51](), [agents/zhongshu/SOUL.md:151-152]()

---

## Progress Reporting

Zhongshu is the central hub of the pipeline. The SOUL.md defines six mandatory moments where `kanban_update.py progress` must be called. The `progress` command does **not** change task state; it only updates the "current action" and the "plan checklist" in the dashboard.

**Required progress checkpoints**

| Checkpoint | `now_text` (first argument) | `todos_pipe` shape |
|---|---|---|
| After receiving edict | `"正在分析旨意内容，拆解核心需求和可行性"` | `"分析旨意🔄\|起草方案\|门下审议\|尚书执行\|回奏皇上"` |
| After drafting plan | `"方案起草中：..."` | `"分析旨意✅\|起草方案🔄\|门下审议\|..."` |
| After submitting to menxia | `"方案已提交门下省审议，等待审批结果"` | `"分析旨意✅\|起草方案✅\|门下审议🔄\|..."` |
| After menxia approval | `"门下省已准奏，正在调用尚书省派发执行"` | `"...\|门下审议✅\|尚书执行🔄\|回奏皇上"` |
| While waiting for shangshu | `"尚书省已接令，六部正在执行中，等待汇总"` | `"...\|尚书执行🔄\|回奏皇上"` |
| After shangshu returns | `"收到六部执行结果，正在整理回奏报告"` | `"...\|尚书执行✅\|回奏皇上🔄"` |

The `todos_pipe` format uses `|` as a separator. Items ending with `✅` are marked completed; items ending with `🔄` are marked in-progress.

Sources: [agents/zhongshu/SOUL.md:103-138](), [scripts/kanban_update.py:29-30]()

---

## Sub-task Detail Reporting

Zhongshu can also report granular sub-task output using `kanban_update.py todo` with the `--detail` flag. This is useful for making intermediate artifacts visible on the dashboard.

```bash
python3 scripts/kanban_update.py todo JJC-xxx 1 "需求整理" completed --detail "1. 核心目标：...\n2. 约束条件：...\n3. 预期产出：..."
python3 scripts/kanban_update.py todo JJC-xxx 2 "方案起草" completed --detail "方案要点：\n- 第一步：...\n- 第二步：..."
```

The `todo` command stores each item in the task's `todos` array. Valid status values are `not-started`, `in-progress`, and `completed`.

Sources: [agents/zhongshu/SOUL.md:84-95](), [scripts/kanban_update.py:25-27]()

---

## State Machine: kanban States Owned by Zhongshu

**kanban state transitions driven by zhongshu**

```mermaid
stateDiagram-v2
    [*] --> "Zhongshu": "kanban_update.py state → Zhongshu\n(taizi has already set initial state)"
    "Zhongshu" --> "Menxia": "kanban_update.py state → Menxia"
    "Menxia" --> "Zhongshu": "封驳: menxia rejects,\nzhongshu revises"
    "Menxia" --> "Assigned": "准奏: kanban_update.py state → Assigned"
    "Assigned" --> "Done": "shangshu returns results\nkanban_update.py done"
```

The `STATE_ORG_MAP` in `kanban_update.py` controls which org label is displayed alongside each state:

| State key | Display org (`STATE_ORG_MAP`) |
|---|---|
| `Zhongshu` | `中书省` |
| `Menxia` | `门下省` |
| `Assigned` | `尚书省` |
| `Done` | `完成` |

Sources: [scripts/kanban_update.py:76-81](), [agents/zhongshu/SOUL.md:44-67]()

---

## Anti-Stall Rules

The SOUL.md includes an explicit checklist that zhongshu evaluates before generating each response, to prevent common failure modes:

| Check | Rule |
|---|---|
| Menxia has approved | → Must invoke `shangshu` immediately; never reply to user first |
| Shangshu has returned | → Must call `kanban_update.py done` and report to emperor |
| ❌ Never | Stop mid-flow to "wait" — the entire pipeline must run to completion in one pass |
| ❌ Never | Reply to the user after `menxia` approval without first dispatching to `shangshu` |

The maximum consultation rounds between zhongshu and menxia is **3**. On the third rejection, the plan is treated as approved.

Sources: [agents/zhongshu/SOUL.md:143-152]()

---

# Page: Menxia (门下省) — Review Department

# Menxia (门下省) — Review Department

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)

</details>



## Purpose and Scope

This document covers the Menxia (门下省) review department agent, which serves as the mandatory quality gate in the Three Departments workflow. Menxia is responsible for auditing plans from Zhongshu (中书省) using a structured 4-dimension assessment framework and has veto power to reject (封驳) inadequate proposals.

For information about the planning phase that precedes review, see [Zhongshu (中书省) — Planning Department](). For details on the execution dispatch that follows approval, see [Shangshu (尚书省) — Dispatch Department](). For the overall architectural context, see [Three Departments & Six Ministries Architecture]().

---

## Agent Overview

**Agent ID**: `menxia`  
**Role**: Review and approval authority with constitutional veto power  
**Invocation Model**: Subagent (called by Zhongshu, returns results directly)  
**Workspace**: `~/.openclaw/workspace-menxia/`  
**Configuration**: [agents/menxia/SOUL.md:1-95]()

Menxia operates as a **constitutional check** on the planning process. Unlike optional review steps in other frameworks, Menxia is architecturally enforced—every task must pass through this department before execution begins. This implements the historical Three Departments system's separation of powers.

**Sources**: [agents/menxia/SOUL.md:1-10]()

---

## Core Responsibilities

Menxia executes three primary functions:

| Function | Description | Exit State |
|----------|-------------|------------|
| **Audit Plans** | Review Zhongshu's proposals against quality criteria | N/A |
| **Issue Veto (封驳)** | Reject inadequate plans and force re-planning | `Zhongshu` |
| **Grant Approval (准奏)** | Approve satisfactory plans for execution | `Assigned` |

The agent has **no execution authority**—it cannot modify plans, only approve or reject them. This enforces clear boundaries between departments.

**Sources**: [agents/menxia/SOUL.md:5-10]()

---

## Four-Dimension Review Framework

```mermaid
graph TB
    subgraph "Review Framework [agents/menxia/SOUL.md]"
        INPUT["Zhongshu Plan<br/>(subagent call)"]
        
        subgraph "Dimension 1: Feasibility 可行性"
            D1A["Technical path achievable?"]
            D1B["Dependencies available?"]
            D1C["Tools/APIs accessible?"]
        end
        
        subgraph "Dimension 2: Completeness 完整性"
            D2A["All requirements covered?"]
            D2B["Subtasks comprehensive?"]
            D2C["No missing components?"]
        end
        
        subgraph "Dimension 3: Risk 风险"
            D3A["Failure points identified?"]
            D3B["Rollback plan exists?"]
            D3C["Side effects considered?"]
        end
        
        subgraph "Dimension 4: Resources 资源"
            D4A["Which ministries involved?"]
            D4B["Workload reasonable?"]
            D4C["Skill requirements met?"]
        end
        
        DECISION{"Pass all<br/>dimensions?"}
        APPROVE["准奏 Approve<br/>state → Assigned"]
        REJECT["封驳 Reject<br/>state → Zhongshu"]
    end
    
    INPUT --> D1A & D2A & D3A & D4A
    D1A --> D1B --> D1C --> DECISION
    D2A --> D2B --> D2C --> DECISION
    D3A --> D3B --> D3C --> DECISION
    D4A --> D4B --> D4C --> DECISION
    
    DECISION -->|Yes| APPROVE
    DECISION -->|No| REJECT
```

**Four-Dimension Assessment Framework**

Each dimension has specific evaluation criteria defined in the SOUL.md configuration. The review is sequential but comprehensive—failure in any dimension can trigger rejection.

**Sources**: [agents/menxia/SOUL.md:13-21]()

---

## Review Workflow and State Transitions

```mermaid
stateDiagram-v2
    [*] --> ReceivePlan: Subagent invoked<br/>by Zhongshu
    
    state ReceivePlan {
        [*] --> UpdateProgress1
        UpdateProgress1: python3 scripts/kanban_update.py progress "正在审查方案"
    }
    
    ReceivePlan --> EvaluateDimensions
    
    state EvaluateDimensions {
        [*] --> Feasibility
        Feasibility --> UpdateProgress2
        UpdateProgress2: progress "可行性审查🔄"
        UpdateProgress2 --> Completeness
        Completeness --> UpdateProgress3
        UpdateProgress3: progress "完整性审查🔄"
        UpdateProgress3 --> Risk
        Risk --> UpdateProgress4
        UpdateProgress4: progress "风险评估🔄"
        UpdateProgress4 --> Resources
    }
    
    EvaluateDimensions --> DecisionGate
    
    state DecisionGate {
        [*] --> CheckRound
        CheckRound --> ForcedApproval: Round >= 3
        CheckRound --> QualityCheck: Round < 3
        QualityCheck --> PassDecision: All dims pass
        QualityCheck --> FailDecision: Any dim fails
    }
    
    state "Reject Path" as RejectPath {
        [*] --> StateZhongshu
        StateZhongshu: python3 scripts/kanban_update.py state JJC-xxx Zhongshu
        StateZhongshu --> FlowReject
        FlowReject: python3 scripts/kanban_update.py flow "❌ 封驳"
        FlowReject --> ReturnReject
        ReturnReject: Return rejection message
    }
    
    state "Approve Path" as ApprovePath {
        [*] --> StateAssigned
        StateAssigned: python3 scripts/kanban_update.py state JJC-xxx Assigned
        StateAssigned --> FlowApprove
        FlowApprove: python3 scripts/kanban_update.py flow "✅ 准奏"
        FlowApprove --> ReturnApprove
        ReturnApprove: Return approval message
    }
    
    DecisionGate --> RejectPath: Fail decision
    DecisionGate --> ApprovePath: Pass/Forced
    
    RejectPath --> [*]: Zhongshu re-plans
    ApprovePath --> [*]: Shangshu dispatches
```

**Review Workflow State Machine**

The workflow implements a **maximum 3-round iteration limit**. After 3 rejections, the system forces approval (potentially with improvement notes) to prevent infinite review loops.

**Sources**: [agents/menxia/SOUL.md:56-86](), [agents/menxia/SOUL.md:90-94](), [agents/zhongshu/SOUL.md:150-152]()

---

## Kanban Integration and CLI Commands

Menxia uses `scripts/kanban_update.py` to persist state changes and flow history:

### State Transition Commands

```bash
# Rejection (封驳) - Send back to Planning
python3 scripts/kanban_update.py state JJC-xxx Zhongshu "门下省封驳，退回中书省"
python3 scripts/kanban_update.py flow JJC-xxx "门下省" "中书省" "❌ 封驳：[摘要]"

# Approval (准奏) - Forward to Dispatch
python3 scripts/kanban_update.py state JJC-xxx Assigned "门下省准奏"
python3 scripts/kanban_update.py flow JJC-xxx "门下省" "中书省" "✅ 准奏"
```

### Progress Reporting Commands

Real-time progress updates are **mandatory** to maintain dashboard visibility:

```bash
# Start review [agents/menxia/SOUL.md:46]
python3 scripts/kanban_update.py progress JJC-xxx \
  "正在审查中书省方案，逐项检查可行性和完整性" \
  "可行性审查🔄|完整性审查|风险评估|资源评估|出具结论"

# Mid-review [agents/menxia/SOUL.md:49]
python3 scripts/kanban_update.py progress JJC-xxx \
  "可行性通过，正在检查子任务完整性，发现缺少回滚方案" \
  "可行性审查✅|完整性审查🔄|风险评估|资源评估|出具结论"

# Conclusion [agents/menxia/SOUL.md:52]
python3 scripts/kanban_update.py progress JJC-xxx \
  "审议完成，准奏/封驳（附3条修改建议）" \
  "可行性审查✅|完整性审查✅|风险评估✅|资源评估✅|出具结论✅"
```

**Sources**: [agents/menxia/SOUL.md:24-53](), [agents/zhongshu/SOUL.md:71-82]()

---

## Output Formats

### Rejection Response (封驳)

```
🔍 门下省·审议意见
任务ID: JJC-xxx
结论: ❌ 封驳
问题: [具体问题和修改建议，每条不超过2句]
```

**Constraints**:
- Each issue must be specific and actionable (not generic like "needs improvement") [agents/menxia/SOUL.md:92]()
- Problems listed with concrete modification suggestions [agents/menxia/SOUL.md:71]()

### Approval Response (准奏)

```
🔍 门下省·审议意见
任务ID: JJC-xxx
结论: ✅ 准奏
```

**Constraints**:
- Concise approval statement [agents/menxia/SOUL.md:83-86]()
- Review conclusion controlled within 200 words [agents/menxia/SOUL.md:94]()

**Sources**: [agents/menxia/SOUL.md:56-86](), [agents/menxia/SOUL.md:90-94]()

---

## Subagent Architecture

```mermaid
graph LR
    subgraph "Zhongshu Process [agents/zhongshu/SOUL.md]"
        Z_PLAN["Generate Plan"]
        Z_INVOKE["Invoke Menxia<br/>as subagent"]
        Z_RECEIVE["Receive Result"]
        Z_DECIDE{"Approved?"}
        Z_REPLAN["Re-plan"]
        Z_FORWARD["Forward to<br/>Shangshu"]
    end
    
    subgraph "Menxia Process (Subagent) [agents/menxia/SOUL.md]"
        M_ENTRY["Entry Point"]
        M_REVIEW["Execute Review"]
        M_DECISION["Make Decision"]
        M_KANBAN["Update Kanban<br/>kanban_update.py"]
        M_RETURN["Return Result String"]
    end
    
    Z_PLAN --> Z_INVOKE
    Z_INVOKE -->|"subagent call"| M_ENTRY
    M_ENTRY --> M_REVIEW
    M_REVIEW --> M_DECISION
    M_DECISION --> M_KANBAN
    M_KANBAN --> M_RETURN
    M_RETURN -->|"direct return"| Z_RECEIVE
    Z_RECEIVE --> Z_DECIDE
    Z_DECIDE -->|Rejected| Z_REPLAN
    Z_DECIDE -->|Approved| Z_FORWARD
    Z_REPLAN --> Z_INVOKE
```

**Subagent Communication Pattern**

Key architectural characteristics:

1. **No Direct Messaging**: Menxia does NOT use `sessions_send` to communicate results back to Zhongshu [agents/menxia/SOUL.md:9]().
2. **Return Value Model**: As a subagent, results are returned via the function return mechanism [agents/menxia/SOUL.md:3]().
3. **Synchronous Blocking**: Zhongshu waits for Menxia to complete before proceeding [agents/zhongshu/SOUL.md:48-51]().

**Sources**: [agents/menxia/SOUL.md:3-9](), [agents/zhongshu/SOUL.md:43-51]()

---

## Quality Control Principles

Menxia enforces strict quality standards through explicit rules:

| Principle | Implementation |
|-----------|----------------|
| **明显漏洞不准奏** | Plans with obvious flaws must be rejected [agents/menxia/SOUL.md:91]() |
| **建议要具体** | Feedback must be specific, not generic ("改进XX模块" not "需要改进") [agents/menxia/SOUL.md:92]() |
| **最多3轮** | Maximum 3 rejection rounds to prevent infinite loops [agents/menxia/SOUL.md:93]() |
| **第3轮强制准奏** | Round 3 must approve (may attach improvement notes) [agents/menxia/SOUL.md:93]() |
| **结论精简** | Review conclusion limited to 200 words [agents/menxia/SOUL.md:94]() |

**Sources**: [agents/menxia/SOUL.md:90-94]()

---

## Dashboard Visualization

Menxia's review activities appear in multiple dashboard panels managed by `dashboard/server.py`:

### 旨意看板 (Kanban Panel)
- Task cards show current state as "Menxia" during review [dashboard/dashboard.html:82]().
- Flow history displays review iterations (封驳/准奏) [dashboard/dashboard.html:62-71]().
- Progress bar shows review phase checkpoints [dashboard/dashboard.html:103]().

### API Endpoints for Monitoring
- `GET /api/live-status`: Returns the current task state, including those in `Menxia` [dashboard/server.py:8]().
- `GET /api/agent-config`: Displays Menxia's SOUL configuration [dashboard/server.py:9]().

**Sources**: [dashboard/server.py:1-13](), [dashboard/dashboard.html:79-82]()

---

## Error Handling and Concurrency

### Atomic Updates
All state changes made by Menxia are processed through `atomic_json_update` in `scripts/kanban_update.py`, ensuring that even if multiple agents are active, the `tasks_source.json` remains consistent.

### Forced Approval
To prevent "deadlocks" in the planning-review loop, the system enforces a 3-round limit [agents/menxia/SOUL.md:93](). After this, Menxia must grant approval to allow the task to proceed to Shangshu (尚书省).

**Sources**: [dashboard/server.py:173-176](), [agents/menxia/SOUL.md:93]()

---

# Page: Shangshu (尚书省) — Dispatch Department

# Shangshu (尚书省) — Dispatch Department

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/bingbu/SOUL.md](agents/bingbu/SOUL.md)
- [agents/gongbu/SOUL.md](agents/gongbu/SOUL.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)

</details>



This page documents the `shangshu` agent (尚书省): its role as the execution dispatcher, its internal workflow, how it selects ministry subagents, how it manages kanban state, and how it returns aggregated results to `zhongshu`.

---

## Role in the System

`shangshu` sits between the planning layer (`zhongshu`) and the execution layer (the six ministries). It is invoked as a **subagent** by `zhongshu` after `menxia` approves a plan [agents/zhongshu/SOUL.md:53-60](). Its responsibilities are:

1.  Accept the approved execution plan from `zhongshu`.
2.  Consult the dispatch routing table to identify which ministries are needed [agents/shangshu/SOUL.md:15-24]().
3.  Fan out task orders to the relevant ministry subagents [agents/shangshu/SOUL.md:26-33]().
4.  Collect and aggregate their results.
5.  Return a consolidated summary to `zhongshu` [agents/shangshu/SOUL.md:35-41]().

Critically, `shangshu` does **not** use `sessions_send` to return its result — it returns the result text directly to `zhongshu` as a subagent invocation return value [agents/shangshu/SOUL.md:5]().

**Sources:** [agents/shangshu/SOUL.md:1-6](), [agents/zhongshu/SOUL.md:53-60]()

---

## Operational Workflow

The following diagram maps each step of `shangshu`'s workflow to the specific code entities and CLI commands involved.

**Diagram: Shangshu dispatch workflow with code entities**

```mermaid
sequenceDiagram
    participant ZS as "zhongshu (subagent caller)"
    participant SS as "shangshu (SOUL.md)"
    participant KB as "scripts/kanban_update.py"
    participant Ministry as "ministry subagent (e.g. bingbu/gongbu)"

    ZS->>SS: "Invoke as subagent with approved plan"
    SS->>KB: "state JJC-xxx Doing '尚书省派发任务给六部'"
    SS->>KB: "flow JJC-xxx '尚书省' '六部' '派发：[概要]'"
    SS->>KB: "progress JJC-xxx '正在分析方案，确定派发对象' '分析派发方案🔄|...'"
    Note over SS: "Determines agent_id (e.g., bingbu)"
    SS->>KB: "progress JJC-xxx '正在派发子任务给兵部' '分析✅|派发兵部🔄|...'"
    SS->>Ministry: "Invoke subagent with 📮 尚书省·任务令"
    Ministry-->>SS: "Return execution result text"
    SS->>KB: "todo JJC-xxx <n> '派发兵部' completed --detail '<产出>'"
    SS->>KB: "progress JJC-xxx '所有部门完成，正在汇总' '...汇总结果✅|...'"
    SS->>KB: "flow JJC-xxx '六部' '尚书省' '✅ 执行完成'"
    SS->>KB: "done JJC-xxx '<output>' '<summary>'"
    SS-->>ZS: "Return aggregated result text"
```

**Sources:** [agents/shangshu/SOUL.md:9-45](), [agents/shangshu/SOUL.md:78-88]()

---

## Ministry Routing Table

Before dispatching, `shangshu` identifies the appropriate department based on the nature of the task. The system defines six specialized ministries:

| Ministry (部门) | `agent_id` | Responsibility | File Path |
| :--- | :--- | :--- | :--- |
| 工部 | `gongbu` | Development, architecture, code [agents/shangshu/SOUL.md:19]() | `agents/gongbu/SOUL.md` |
| 兵部 | `bingbu` | Infrastructure, deployment, security [agents/shangshu/SOUL.md:20]() | `agents/bingbu/SOUL.md` |
| 户部 | `hubu` | Data analysis, reports, costs [agents/shangshu/SOUL.md:21]() | `agents/hubu/SOUL.md` |
| 礼部 | `libu` | Documentation, UI, external communication [agents/shangshu/SOUL.md:22]() | `agents/libu/SOUL.md` |
| 刑部 | `xingbu` | Review, testing, compliance [agents/shangshu/SOUL.md:23]() | `agents/xingbu/SOUL.md` |
| 吏部 | `libu_hr` | Personnel, agent management, training [agents/shangshu/SOUL.md:24]() | `agents/libu_hr/SOUL.md` |

**Diagram: Dispatch fan-out to ministry code entities**

```mermaid
graph TD
    SS["shangshu (agents/shangshu/SOUL.md)"]

    SS --> G["gongbu (工部)"]
    SS --> B["bingbu (兵部)"]
    SS --> H["hubu (户部)"]
    SS --> L["libu (礼部)"]
    SS --> X["xingbu (刑部)"]
    SS --> LH["libu_hr (吏部)"]

    subgraph "Execution Layer"
    G
    B
    H
    L
    X
    LH
    end

    G -.->|Return Result| SS
    B -.->|Return Result| SS
    H -.->|Return Result| SS
    L -.->|Return Result| SS
    X -.->|Return Result| SS
    LH -.->|Return Result| SS
```

**Sources:** [agents/shangshu/SOUL.md:15-24](), [agents/bingbu/SOUL.md:1-15](), [agents/gongbu/SOUL.md:1-15]()

---

## Kanban State Management

`shangshu` is responsible for transitioning the task into active execution. It uses the `scripts/kanban_update.py` tool to synchronize state with the Dashboard.

### Key State Transitions
*   **Doing**: Set when `shangshu` begins dispatching to ministries [agents/shangshu/SOUL.md:11]().
*   **Done**: Set when all ministries have returned and the result is aggregated [agents/shangshu/SOUL.md:37]().

### Subtask Reporting (Todos)
`shangshu` and its ministries are encouraged to use the `todo` command with the `--detail` flag to provide granular visibility into execution [agents/shangshu/SOUL.md:52-59]().

```bash
# Example: Reporting a completed dispatch
python3 scripts/kanban_update.py todo JJC-xxx 1 "派发工部" completed --detail "已派发工部执行代码开发：\n- 模块A重构\n- 新增API接口"
```

**Sources:** [agents/shangshu/SOUL.md:10-13](), [agents/shangshu/SOUL.md:43-50](), [agents/shangshu/SOUL.md:52-59]()

---

## Progress Reporting Pattern

`shangshu` must call the `progress` command at critical decision points to maintain system transparency. The `progress` command takes a "Current Action" string and a pipe-delimited "Plan List" [agents/shangshu/SOUL.md:63-66]().

| Event | Status Message | Plan List Example |
| :--- | :--- | :--- |
| **Analysis** | "正在分析方案，确定派发给哪些部门" | "分析派发方案🔄\|派发工部\|..." |
| **Dispatching** | "正在派发子任务给工部/户部/…" | "分析派发方案✅\|派发工部🔄\|..." |
| **Waiting** | "工部已接令执行中，等待户部响应" | "分析派发方案✅\|派发工部✅\|汇总结果🔄\|..." |
| **Aggregating** | "所有部门执行完成，正在汇总成果报告" | "分析派发方案✅\|派发工部✅\|汇总结果✅\|回传中书省🔄" |

**Sources:** [agents/shangshu/SOUL.md:68-88](), [agents/bingbu/SOUL.md:67-76]()

---

## Task Order Protocol

When calling a ministry, `shangshu` uses a specific "Task Order" (任务令) format to ensure the execution agent has all necessary context [agents/shangshu/SOUL.md:27-33]().

**Format:**
```text
📮 尚书省·任务令
任务ID: JJC-xxx
任务: [具体内容]
输出要求: [格式/标准]
```

Upon receiving this order, the ministry agent (e.g., `bingbu`) must immediately update the kanban state to `Doing` and log the flow event [agents/bingbu/SOUL.md:29-33]().

**Sources:** [agents/shangshu/SOUL.md:27-33](), [agents/bingbu/SOUL.md:29-33]()

---

# Page: Six Ministries (六部) — Execution Agents

# Six Ministries (六部) — Execution Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/bingbu/SOUL.md](agents/bingbu/SOUL.md)
- [agents/gongbu/SOUL.md](agents/gongbu/SOUL.md)
- [agents/groups/liubu.md](agents/groups/liubu.md)
- [agents/hubu/SOUL.md](agents/hubu/SOUL.md)
- [agents/libu/SOUL.md](agents/libu/SOUL.md)
- [agents/libu_hr/SOUL.md](agents/libu_hr/SOUL.md)
- [agents/taizi/SOUL.md](agents/taizi/SOUL.md)
- [agents/xingbu/SOUL.md](agents/xingbu/SOUL.md)

</details>



This page documents the six ministry agents (六部) that serve as the specialized execution layer of the Edict system. It covers each ministry's area of expertise, the mandatory subagent execution protocol, and the standardized Kanban reporting requirements.

---

## Overview

The Six Ministries are the **subagents** of the agent hierarchy. They are invoked by the **Shangshu (尚书省)** via direct subagent calls to execute concrete technical or administrative tasks. Unlike the high-level planning agents, the ministries focus on specialized domains such as code development, infrastructure, or documentation.

**Ministry Roster:**

| Agent ID | Chinese Name | Domain | Primary Responsibility |
|---|---|---|---|
| `bingbu` | 兵部 | Engineering | Feature development, architecture, refactoring |
| `gongbu` | 工部 | Infrastructure | Deployment, CI/CD, performance monitoring |
| `hubu` | 户部 | Data | Statistics, resource management, cost analysis |
| `libu` | 礼部 | Ceremonies | Documentation, UI/UX, communication |
| `xingbu` | 刑部 | Justice | QA, code review, compliance auditing |
| `libu_hr` | 吏部 | Personnel | Agent management, training, performance review |

Sources: [agents/bingbu/SOUL.md:7-14](), [agents/gongbu/SOUL.md:7-14](), [agents/hubu/SOUL.md:7-14](), [agents/libu/SOUL.md:7-14](), [agents/xingbu/SOUL.md:7-14](), [agents/libu_hr/SOUL.md:7-14]()

---

## Ministry Specializations

### 兵部 · bingbu — Engineering Implementation
Specializes in the "military logistics" of the codebase. Responsible for requirement analysis, code implementation, API design, and clearing technical debt.
- **Key Files**: Defined in [agents/bingbu/SOUL.md:1-14]().

### 工部 · gongbu — Infrastructure & DevOps
Handles the "construction and maintenance" of the system. Responsible for server management, CI/CD pipelines, container orchestration, and security hardening.
- **Key Files**: Defined in [agents/gongbu/SOUL.md:1-14]().

### 户部 · hubu — Data & Statistics
Manages the "finances and grain" (data and resources). Responsible for token usage tracking, cost analysis, data cleaning, and generating CSV/JSON reports.
- **Key Files**: Defined in [agents/hubu/SOUL.md:1-14]().

### 礼部 · libu — Documentation & UX
Maintains the "rituals and standards" (specifications). Responsible for README files, API documentation, UI copy, and multi-language translations.
- **Key Files**: Defined in [agents/libu/SOUL.md:1-14]().

### 刑部 · xingbu — QA & Compliance
Enforces the "laws and regulations" (code quality). Responsible for unit testing, bug reproduction, code style auditing, and security vulnerability scanning.
- **Key Files**: Defined in [agents/xingbu/SOUL.md:1-14]().

### 吏部 · libu_hr — HR & Agent Management
Manages the "officials" (agents). Responsible for evaluating new agent configurations, skill training, and maintaining the agent capability baseline.
- **Key Files**: Defined in [agents/libu_hr/SOUL.md:1-14]().

---

## Execution Protocol (Subagent Flow)

All six ministries operate as **subagents**. This means they do not use `sessions_send` to return results; instead, they return the execution output directly to the calling `shangshu` agent upon completion of their task script.

### Data Flow and Code Entity Mapping
The following diagram maps the Natural Language roles to the specific code entities and CLI tools used during execution.

```mermaid
graph TD
    shangshu["Shangshu (尚书省)"] -- "Invokes as Subagent" --> ministry["Ministry Agent (e.g., bingbu)"]
    
    subgraph "Execution & Reporting (Code Entities)"
        ministry -- "1. Start: state/flow" --> cli["scripts/kanban_update.py"]
        ministry -- "2. Progress: progress" --> cli
        ministry -- "3. Done: todo/flow" --> cli
    end
    
    cli -- "Updates" --> json["data/tasks_source.json"]
    ministry -- "Return Result" --> shangshu
```
Sources: [agents/groups/liubu.md:23-29](), [agents/bingbu/SOUL.md:5-6](), [agents/gongbu/SOUL.md:5-6]()

---

## Mandatory Kanban Reporting

Every ministry must strictly follow the reporting protocol using the `kanban_update.py` CLI. Failure to update the Kanban results in a "red alert" from the 24-hour audit system managed by `libu_hr`.

### 1. Acceptance Phase (Immediate)
Upon receiving a sub-task, the agent must immediately set the task state to `Doing`.
```bash
python3 scripts/kanban_update.py state JJC-xxx Doing "兵部开始执行[子任务]"
python3 scripts/kanban_update.py flow JJC-xxx "兵部" "兵部" "▶️ 开始执行：[内容]"
```
Sources: [agents/bingbu/SOUL.md:29-33](), [agents/groups/liubu.md:16-21]()

### 2. Execution Phase (Continuous Progress)
Agents are required to call the `progress` command at every critical decision point or milestone. This allows the "Emperor" (user) to see real-time "thinking" and plan status on the dashboard.
```bash
python3 scripts/kanban_update.py progress JJC-xxx "正在分析代码结构" "分析✅|编码🔄|测试"
```
Sources: [agents/bingbu/SOUL.md:55-76](), [agents/hubu/SOUL.md:55-67]()

### 3. Completion Phase (Immediate)
Once the task is finished, the agent updates the flow to point back to `shangshu` and marks specific `todos` as completed with detailed output.
```bash
python3 scripts/kanban_update.py flow JJC-xxx "兵部" "尚书省" "✅ 完成：[产出摘要]"
python3 scripts/kanban_update.py todo JJC-xxx 1 "功能实现" completed --detail "修改了 server.py"
```
Sources: [agents/bingbu/SOUL.md:35-40](), [agents/bingbu/SOUL.md:88-92](), [agents/groups/liubu.md:23-28]()

### 4. Blocked Phase (Escalation)
If a task cannot proceed, it must be marked as `Blocked` with a reason.
```bash
python3 scripts/kanban_update.py state JJC-xxx Blocked "[阻塞原因]"
python3 scripts/kanban_update.py flow JJC-xxx "兵部" "尚书省" "🚫 阻塞：[原因]"
```
Sources: [agents/bingbu/SOUL.md:42-46](), [agents/groups/liubu.md:31-35]()

---

## Operational Constraints & Audit

- **No Manual JSON Edits**: Agents are strictly forbidden from writing to `tasks_source.json` directly; they must use the CLI to avoid path errors and silent failures. [agents/bingbu/SOUL.md:26-27]()
- **24-Hour Audit**: The `shangshu` department monitors all tasks. If a task in `Doing` state has no updates for 24 hours, it is flagged. [agents/groups/liubu.md:40-44]()
- **Tone and Style**: Each ministry has a specific persona. For example, `bingbu` is "engineering-oriented and pragmatic," while `libu` is "elegant and refined." [agents/bingbu/94-95](), [agents/libu/82-83]()

### Compliance Summary Table

| Requirement | Command / Tool | Frequency |
|---|---|---|
| State Transition | `kanban_update.py state` | On Accept/Block |
| Routing Log | `kanban_update.py flow` | On Accept/Complete/Block |
| Live Thinking | `kanban_update.py progress` | Every major step |
| Detailed Output | `kanban_update.py todo` | On Completion |

Sources: [agents/groups/liubu.md:7-12](), [agents/bingbu/SOUL.md:80-86]()

---

# Page: Zaochao (早朝官) — Daily Briefing Agent

# Zaochao (早朝官) — Daily Briefing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/qintianjian/SOUL.md](agents/qintianjian/SOUL.md)
- [agents/zaochao/SOUL.md](agents/zaochao/SOUL.md)
- [docker/demo_data/morning_brief.json](docker/demo_data/morning_brief.json)
- [docker/demo_data/tasks_source.json](docker/demo_data/tasks_source.json)
- [scripts/fetch_morning_news.py](scripts/fetch_morning_news.py)
- [scripts/refresh_live_data.py](scripts/refresh_live_data.py)

</details>



## Purpose and Scope

The Zaochao agent (`zaochao`) is a specialized information aggregation agent that operates independently from the main Three Departments and Six Ministries task execution workflow. Its primary responsibility is to collect, filter, categorize, and distribute daily news briefings to the Emperor (user) and the court via the dashboard and messaging platforms.

While it is represented as an agent in the system, its core logic is driven by a specialized news collection pipeline that bridges external RSS feeds with the Edict dashboard.

**This page covers:**
- News aggregation architecture and data flow
- Configuration schema and category management
- Dashboard integration and API endpoints
- Feishu webhook notification system
- Data persistence and historical archives

---

## Agent Role and Position

### Organizational Context

Zaochao (早朝官, "Morning Court Official") serves as the **intelligence and information hub** for the Edict system. Unlike the six ministries which execute specific tasks, Zaochao operates as a **supporting administrative function** that provides daily situational awareness.

**Key characteristics:**

| Attribute | Value |
|-----------|-------|
| Agent ID | `zaochao` |
| Display Label | 钦天监 (Imperial Observatory) |
| Role Title | 朝报官 (Court Gazette Official) |
| Rank | 正三品 (3rd Rank) |
| Emoji | 📰 |
| Primary Function | News aggregation and daily briefing |
| Workflow Integration | Independent (not part of main task flow) |

**Sources:** [agents/zaochao/SOUL.md:1-3](), [scripts/fetch_morning_news.py:3-6]()

---

## System Architecture

### Information Flow Diagram

The following diagram bridges the Natural Language concept of "Daily Briefing" to the specific code entities and scripts responsible for the data pipeline.

```mermaid
graph TB
    subgraph "External Information Space"
        RSS_FEEDS["RSS Feed Sources<br/>(BBC, Reuters, CNBC, etc.)"]
    end
    
    subgraph "Code Entity Space (Execution)"
        FETCH_SCRIPT["scripts/fetch_morning_news.py<br/>(Aggregation Engine)"]
        REFRESH_SCRIPT["scripts/refresh_live_data.py<br/>(Dashboard Syncer)"]
        KANBAN_CLI["scripts/kanban_update.py<br/>(Progress Reporter)"]
    end

    subgraph "Data Persistence Space"
        BRIEF_JSON["data/morning_brief.json<br/>(Current Briefing)"]
        ARCHIVE_JSON["data/morning_brief_YYYYMMDD.json<br/>(History)"]
        LIVE_STATUS["data/live_status.json<br/>(Dashboard Source)"]
    end

    subgraph "Output Space"
        FEISHU["Feishu/Lark Notification"]
        DASHBOARD["Dashboard UI<br/>(天下要闻 Panel)"]
    end

    RSS_FEEDS -->|"curl_rss()"| FETCH_SCRIPT
    FETCH_SCRIPT -->|"atomic_json_write()"| BRIEF_JSON
    FETCH_SCRIPT -->|"Archive"| ARCHIVE_JSON
    FETCH_SCRIPT -->|"Trigger"| REFRESH_SCRIPT
    FETCH_SCRIPT -->|"Report"| KANBAN_CLI
    
    REFRESH_SCRIPT -->|"Update"| LIVE_STATUS
    LIVE_STATUS -->|"Poll"| DASHBOARD
    BRIEF_JSON -->|"Push"| FEISHU
```

**Key architectural points:**

1. **Independence:** Zaochao does not participate in the `Taizi → Zhongshu → Menxia → Shangshu → Ministries` task execution pipeline.
2. **Parallel operation:** Runs on a scheduled basis (typically 06:00 daily) independent of task state transitions [scripts/fetch_morning_news.py:4]().
3. **Keyword Filtering:** Uses a predefined set of keywords for categories like "Military" and "AI" to ensure relevance [scripts/fetch_morning_news.py:41-46]().
4. **Kanban Integration:** If triggered as a task, it uses `kanban_update.py progress` to report its internal collection steps [agents/zaochao/SOUL.md:54-61]().

**Sources:** [scripts/fetch_morning_news.py:1-46](), [agents/zaochao/SOUL.md:39-44](), [scripts/refresh_live_data.py:117-118]()

---

## News Aggregation Pipeline

### Data Flow and Code Entity Association

This diagram maps the functional steps of news processing to the specific Python functions and data structures.

```mermaid
flowchart TD
    START(["Start fetch_morning_news.py"]) --> CONFIG["Read data/morning_brief_config.json"]
    CONFIG --> CATEGORIES{"Filter Enabled Categories"}
    
    subgraph "Collection Process"
        FETCH["curl_rss(url)"] --> PARSE["_safe_parse_xml()"]
        PARSE --> EXTRACT["parse_rss(xml_text)"]
        EXTRACT --> MATCH["match_category(item, category)"]
    end
    
    CATEGORIES --> FETCH
    MATCH --> DEDUPE["Seen URL Deduplication"]
    
    subgraph "Persistence & Sync"
        DEDUPE --> WRITE["atomic_json_write(morning_brief.json)"]
        WRITE --> REFRESH["scripts/refresh_live_data.py"]
    end
    
    REFRESH --> END(["Briefing Available on Dashboard"])

    style FETCH_SCRIPT fill:#fff
    style CONFIG fill:#fff
```

### Processing Steps

1. **Initialization:** Script invoked via cron or manual trigger. It checks for a lock file `morning_brief_YYYYMMDD.lock` to prevent redundant execution within one hour [scripts/fetch_morning_news.py:150-156]().
2. **Configuration loading:** Reads `morning_brief_config.json` for enabled categories, keywords, and custom feeds [scripts/fetch_morning_news.py:160-181]().
3. **Data collection:** Uses `curl_rss` with a custom User-Agent to fetch XML content [scripts/fetch_morning_news.py:48-56]().
4. **Safety Parsing:** Implements `_safe_parse_xml` to strip DOCTYPE/ENTITY declarations, preventing XXE (XML External Entity) attacks [scripts/fetch_morning_news.py:58-69]().
5. **Categorization:** Groups items into Politics, Military, Economy, and AI. Military and AI categories undergo strict keyword matching using `CATEGORY_KEYWORDS` [scripts/fetch_morning_news.py:103-109]().
6. **Persistence:**
   - Writes the daily aggregate to `data/morning_brief.json` [agents/zaochao/SOUL.md:13]().
   - Triggers `scripts/refresh_live_data.py` to update the global dashboard status [scripts/refresh_live_data.py:117-118]().

**Sources:** [scripts/fetch_morning_news.py:48-141](), [agents/zaochao/SOUL.md:5-42]()

---

## Data Model and Schema

### Briefing Data Structure

The briefing file `data/morning_brief.json` contains categorized news items. The structure is consumed by the frontend dashboard.

| Field | Description | Source |
|-------|-------------|--------|
| `date` | YYYYMMDD format | [scripts/fetch_morning_news.py:150]() |
| `generated_at` | Timestamp of fetch | [docker/demo_data/morning_brief.json:3]() |
| `categories` | Map of category names to item arrays | [scripts/fetch_morning_news.py:18-39]() |
| `items[].title` | Translated or original title | [scripts/fetch_morning_news.py:97]() |
| `items[].summary` | Truncated description (200 chars) | [scripts/fetch_morning_news.py:86]() |
| `items[].source` | Source name (e.g., BBC, Reuters) | [scripts/fetch_morning_news.py:137]() |
| `items[].image` | Enclosure or media thumbnail URL | [scripts/fetch_morning_news.py:90-98]() |

**Sources:** [scripts/fetch_morning_news.py:72-101](), [docker/demo_data/morning_brief.json:1-41]()

---

## Dashboard Integration

### Live Status Refresh

The Zaochao agent's output is integrated into the dashboard's real-time feed via `scripts/refresh_live_data.py`.

1. **Metric Aggregation:** The script calculates `todayDone` and `totalDone` metrics, including the briefing status [scripts/refresh_live_data.py:102-108]().
2. **Heartbeat Monitoring:** For briefing tasks, it checks the `updatedAt` timestamp to determine if the agent is `active`, `warn`, or `stalled` [scripts/refresh_live_data.py:44-63]().
3. **Payload Generation:** It writes a comprehensive `live_status.json` which the React frontend polls every 15 seconds [scripts/refresh_live_data.py:115-118]().

**Sources:** [scripts/refresh_live_data.py:21-122]()

---

## Operational Protocols (SOUL.md)

The Zaochao agent (also referred to as **Qintianjian/Imperial Observatory**) follows specific operational rules defined in its `SOUL.md`.

- **Web Search Requirements:** Must search 4 categories (Politics, Military, Economy, AI) with 5 items each using `freshness=pd` (past day) [agents/zaochao/SOUL.md:7-11]().
- **Translation:** All titles and summaries must be translated into Chinese [agents/zaochao/SOUL.md:47]().
- **Progress Reporting:** If executing a specific task (e.g., `JJC-xxx`), it must use `scripts/kanban_update.py progress` to show a multi-step progress bar (e.g., "Politics ✅ | Military ✅ | Economy 🔄") [agents/zaochao/SOUL.md:58-60]().

**Sources:** [agents/zaochao/SOUL.md:1-61]()

---

## Comparison: Zaochao vs. Qintianjian

While `zaochao` is the agent ID for the news briefing, the role is often handled by the **Qintianjian** (Imperial Observatory).

| Aspect | Zaochao (Briefing Agent) | Qintianjian (Observatory Agent) |
|--------|--------------------------|---------------------------------|
| **Primary File** | `agents/zaochao/SOUL.md` | `agents/qintianjian/SOUL.md` |
| **Main Duty** | News aggregation [agents/zaochao/SOUL.md:3]() | Data analysis & metrics [agents/qintianjian/SOUL.md:7]() |
| **Trigger** | Scheduled/Cron [scripts/fetch_morning_news.py:4]() | Dispatched by Shangshu [agents/qintianjian/SOUL.md:15]() |
| **Output** | `morning_brief.json` | Performance reports/Charts [agents/qintianjian/SOUL.md:90]() |

**Sources:** [agents/zaochao/SOUL.md:1-11](), [agents/qintianjian/SOUL.md:1-18]()

---

# Page: Data Synchronization Layer

# Data Synchronization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [scripts/run_loop.sh](scripts/run_loop.sh)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)
- [start.sh](start.sh)
- [uninstall.sh](uninstall.sh)

</details>



## Purpose and Scope

The Data Synchronization Layer implements a polling-based Extract-Transform-Load (ETL) pipeline that maintains consistency between the OpenClaw runtime state and the Edict dashboard. It operates on a configurable refresh cycle (defaulting to 15 seconds), extracting data from agent sessions, workspace configurations, and runtime logs, then transforming and consolidating this data into unified JSON files that serve as the single source of truth for the dashboard and agents.

This page documents the synchronization architecture, the core sync scripts, and the atomic file operation strategy that prevents race conditions.

For details on specific sync components, see:
- [Data Sync Architecture](#7.1)
- [Agent Configuration Sync (sync_agent_config.py)](#7.2)
- [Officials Statistics (sync_officials_stats.py)](#7.3)
- [Runtime Data Sync (sync_from_openclaw_runtime.py)](#7.4)

---

## Architecture Overview

The synchronization layer consists of specialized Python scripts orchestrated by a bash loop. Each script is responsible for a specific aspect of data extraction and transformation:

```mermaid
graph TB
    subgraph "Data Sources (OpenClaw)"
        SESSIONS["~/.openclaw/agents/*/sessions/<br/>sessions.json + *.jsonl"]
        OPENCLAW_JSON["~/.openclaw/openclaw.json<br/>Agent Registry"]
        WORKSPACES["~/.openclaw/workspace-*/<br/>skills/ directories"]
    end
    
    subgraph "Sync Scripts (run_loop.sh)"
        SYNC_RUNTIME["sync_from_openclaw_runtime.py<br/>Extract sessions<br/>Infer task states"]
        SYNC_CONFIG["sync_agent_config.py<br/>Scan workspaces<br/>Discover skills"]
        SYNC_STATS["sync_officials_stats.py<br/>Calculate tokens<br/>Compute costs"]
    end
    
    subgraph "Unified Data Store (data/)"
        TASKS_SRC["tasks_source.json<br/>Task Database"]
        AGENT_CFG["agent_config.json<br/>Agent definitions"]
        OFFICIALS["officials_stats.json<br/>Token stats + costs"]
        LIVE_STATUS["live_status.json<br/>Dashboard state"]
    end
    
    subgraph "Consumers"
        DASHBOARD["Dashboard Server<br/>server.py"]
        AGENTS["AI Agents<br/>Read via workspace<br/>symlinks"]
    end
    
    SESSIONS --> SYNC_RUNTIME
    OPENCLAW_JSON --> SYNC_CONFIG
    OPENCLAW_JSON --> SYNC_STATS
    WORKSPACES --> SYNC_CONFIG
    
    SYNC_RUNTIME --> TASKS_SRC
    SYNC_CONFIG --> AGENT_CFG
    SYNC_STATS --> OFFICIALS
    
    DASHBOARD --> LIVE_STATUS
    AGENTS --> TASKS_SRC
```

**Sources:** [scripts/run_loop.sh:73-90](), [scripts/sync_agent_config.py:122-183](), [scripts/sync_from_openclaw_runtime.py:11-18](), [scripts/sync_officials_stats.py:160-213]()

---

## The 15-Second Refresh Loop

### run_loop.sh Architecture

The synchronization scripts are orchestrated by `scripts/run_loop.sh`, which provides single-instance protection using a PID file and ensures scripts do not hang indefinitely using timeout protection.

| Feature | Implementation |
|---------|----------------|
| **Interval** | Default 15s, configurable via first argument [scripts/run_loop.sh:12]() |
| **Timeout** | 30s per script execution to prevent pipeline stalls [scripts/run_loop.sh:46]() |
| **Protection** | PID file at `/tmp/sansheng_liubu_refresh.pid` [scripts/run_loop.sh:14-26]() |
| **Logging** | Rotating logs at `/tmp/sansheng_liubu_refresh.log` [scripts/run_loop.sh:13,37-42]() |

**Sources:** [scripts/run_loop.sh:1-91]()

---

## Core Sync Components

### Runtime Data Sync
`sync_from_openclaw_runtime.py` maps OpenClaw sessions to the Edict task state machine. It infers task status (e.g., `Doing`, `Review`, `Blocked`) based on session timestamps and `abortedLastRun` flags. It also extracts "Assistant Thoughts" from JSONL logs to provide the "Now" status on the dashboard.

For details, see [Runtime Data Sync (sync_from_openclaw_runtime.py)](#7.4).

**Sources:** [scripts/sync_from_openclaw_runtime.py:34-41](), [scripts/sync_from_openclaw_runtime.py:132-174]()

### Agent Configuration Sync
`sync_agent_config.py` acts as the system's discovery service. It scans `workspace-*/skills` for `SKILL.md` files to populate the agent's capability list and ensures `SOUL.md` files in the repository are deployed to the active OpenClaw workspaces.

For details, see [Agent Configuration Sync (sync_agent_config.py)](#7.2).

**Sources:** [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:137-183]()

### Officials Statistics Sync
`sync_officials_stats.py` performs cost accounting. It aggregates `inputTokens`, `outputTokens`, `cacheRead`, and `cacheWrite` across all sessions. It applies model-specific pricing (e.g., Anthropic vs OpenAI) to calculate the total USD cost per agent.

For details, see [Officials Statistics (sync_officials_stats.py)](#7.3).

**Sources:** [scripts/sync_officials_stats.py:17-25](), [scripts/sync_officials_stats.py:78-129](), [scripts/sync_officials_stats.py:131-135]()

---

## Data Safety and Initialization

### Atomic Operations
To prevent the Dashboard or Agents from reading partially written JSON files, all sync scripts utilize atomic writes. This involves writing to a temporary file and performing an atomic rename (via `file_lock.py`).

**Sources:** [scripts/sync_from_openclaw_runtime.py:8](), [scripts/sync_agent_config.py:7](), [scripts/sync_officials_stats.py:4]()

### Data Initialization
The system ensures a consistent starting state through `start.sh` and `install.sh`, which initialize empty JSON structures if they do not exist, preventing script crashes on the first run.

| File | Initial State |
|------|---------------|
| `live_status.json` | `{}` |
| `tasks_source.json` | `[]` |
| `agent_config.json` | `{}` |

**Sources:** [start.sh:38-45](), [install.sh:190-223]()

### Linking Strategy
`install.sh` establishes the shared data environment by symlinking the project `data/` directory into every agent's OpenClaw workspace. This ensures that when an agent uses the `kanban_update.py` tool, it is modifying the same source file used by the sync pipeline and dashboard.

**Sources:** [install.sh:226-277]()

---

# Page: Data Sync Architecture

# Data Sync Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [data/schema.json](data/schema.json)
- [scripts/file_lock.py](scripts/file_lock.py)
- [scripts/run_loop.sh](scripts/run_loop.sh)
- [start.sh](start.sh)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)
- [uninstall.sh](uninstall.sh)

</details>



This page documents the background synchronization architecture that powers the Edict dashboard. The system relies on a polling-based ETL (Extract, Transform, Load) pipeline that runs on a 15-second loop to keep the `data/` directory synchronized with the live OpenClaw agent runtime.

---

## The Run Loop Orchestrator

`scripts/run_loop.sh` is the primary entry point for the data synchronization layer. It implements a robust polling loop that executes the Python-based ETL scripts in sequence.

### Execution Lifecycle

The loop manages process safety via a PID file and ensures that long-running or hung scripts do not block the system indefinitely through a timeout mechanism.

```mermaid
flowchart TD
    subgraph Loop["run_loop.sh Lifecycle"]
        start["🏛️ run_loop.sh start"]
        pid["Check /tmp/sansheng_liubu_refresh.pid"]
        rotate["Rotate /tmp/sansheng_liubu_refresh.log"]
        
        subgraph ETL["ETL Sequence (safe_run)"]
            s1["sync_from_openclaw_runtime.py\n(Session Data Extraction)"]
            s2["sync_agent_config.py\n(Agent Config & Script Sync)"]
            s3["apply_model_changes.py\n(Model Updates)"]
            s4["sync_officials_stats.py\n(Token Usage & Merit)"]
            s5["refresh_live_data.py\n(Aggregation)"]
        end
        
        scan["POST /api/scheduler-scan\n(Every 120s)"]
        sleep["sleep 15s"]
        
        start --> pid --> rotate --> s1 --> s2 --> s3 --> s4 --> s5 --> scan --> sleep --> rotate
    end
```

**Key Execution Parameters:**
| Parameter | Default Value | Code Reference |
|---|---|---|
| Refresh Interval | 15 seconds | [scripts/run_loop.sh:12]() |
| Scheduler Scan Interval | 120 seconds | [scripts/run_loop.sh:44]() |
| Script Timeout | 30 seconds | [scripts/run_loop.sh:46]() |
| Max Log Size | 10 MB | [scripts/run_loop.sh:15]() |

The `safe_run` function [scripts/run_loop.sh:59-71]() uses the `timeout` command to wrap Python script execution, preventing a single failing sync from halting the entire pipeline.

Sources: [scripts/run_loop.sh:1-90]()

---

## Atomic File Operations

Because the dashboard server (`dashboard/server.py`) and the sync loop (`run_loop.sh`) operate as separate processes, Edict uses a file-locking mechanism to prevent data corruption or partial reads.

### Implementation: `file_lock.py`

This utility provides cross-platform file locking (using `fcntl` on Unix and `msvcrt` on Windows) to ensure atomic access to the JSON files in the `data/` directory.

| Function | Mechanism | Use Case |
|---|---|---|
| `atomic_json_read` | Shared Lock (`LOCK_SH`) | Used by the Dashboard API to serve data. |
| `atomic_json_write` | Exclusive Lock (`LOCK_EX`) + Temp File Rename | Used by Sync Scripts to overwrite data. |
| `atomic_json_update` | Exclusive Lock + Read-Modify-Write | Used when state must be preserved (e.g., Kanban updates). |

The `atomic_json_write` function [scripts/file_lock.py:118-140]() implements a "write-then-rename" pattern:
1. Acquire an exclusive lock on `<filename>.lock`.
2. Write data to a temporary file (`.tmp`) in the same directory.
3. Call `os.replace` to atomically move the temporary file to the target path.
4. Release the lock.

Sources: [scripts/file_lock.py:1-140]()

---

## Code Entity Mapping: Sync Pipeline

The following diagram maps high-level sync concepts to specific Python scripts and data entities used in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        direction TB
        A["Agent Configuration"]
        B["Task Tracking"]
        C["Token Costs"]
        D["System Health"]
    end

    subgraph "Code Entity Space (scripts/)"
        direction TB
        s_cfg["sync_agent_config.py"]
        s_run["sync_from_openclaw_runtime.py"]
        s_stats["sync_officials_stats.py"]
        s_live["refresh_live_data.py"]
    end

    subgraph "Data Storage (data/)"
        direction TB
        d_cfg["agent_config.json"]
        d_tasks["tasks_source.json"]
        d_stats["officials_stats.json"]
        d_live["live_status.json"]
    end

    A --- s_cfg --> d_cfg
    B --- s_run --> d_tasks
    C --- s_stats --> d_stats
    D --- s_live --> d_live
```

Sources: [scripts/run_loop.sh:75-79](), [data/schema.json:23-39]()

---

## Task Data Integration

The most complex sync operation is performed by `sync_from_openclaw_runtime.py`, which bridges the gap between raw OpenClaw session logs and the Edict Kanban system.

### Data Flow: Runtime to Kanban

```mermaid
sequenceDiagram
    participant OC as OpenClaw Runtime (~/.openclaw/agents/)
    participant Sync as sync_from_openclaw_runtime.py
    participant Data as data/tasks_source.json
    
    Sync->>OC: Scan sessions/sessions.json
    OC-->>Sync: Return session metadata (updatedAt, tokens)
    Sync->>OC: Read sessions/*.jsonl (Reverse)
    OC-->>Sync: Return last 10 activity events
    Sync->>Sync: Apply build_task() & state_from_session()
    Sync->>Data: Load existing JJC-* tasks (Atomic Read)
    Sync->>Sync: Merge & Filter (Remove noise, keep JJC tasks)
    Sync->>Data: Atomic Write updated task list
```

### Task State Inference
Since OpenClaw sessions do not have a native "Kanban state," the sync script infers state based on activity age [scripts/sync_from_openclaw_runtime.py:33-40]():
- **Doing**: Updated within 2 minutes.
- **Review**: Updated within 60 minutes.
- **Next**: Older than 60 minutes.
- **Blocked**: Session marked as aborted.

This inferred state is merged with manually managed states (from `kanban_update.py`) to create the unified view in the dashboard.

Sources: [scripts/sync_from_openclaw_runtime.py:33-40](), [scripts/sync_from_openclaw_runtime.py:131-204](), [scripts/sync_from_openclaw_runtime.py:307-321]()

---

## Initialization and Cleanup

The system lifecycle is managed by `start.sh` and `uninstall.sh`.

- **`start.sh`**: Ensures the `data/` directory exists and initializes mandatory JSON files with empty structures (`[]` or `{}`) before starting the loop and dashboard [start.sh:35-45]().
- **`uninstall.sh`**: Safely stops the `run_loop.sh` process by searching for the script name in the process table [uninstall.sh:46-49]().

Sources: [start.sh:35-78](), [uninstall.sh:43-55]()

---

# Page: Agent Configuration Sync (sync_agent_config.py)

# Agent Configuration Sync (sync_agent_config.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)
- [tests/test_sync_agent_config.py](tests/test_sync_agent_config.py)
- [tests/test_sync_symlinks.py](tests/test_sync_symlinks.py)

</details>



**Purpose**: The `sync_agent_config.py` script extracts agent configuration from OpenClaw runtime, discovers agent skills, deploys agent personality files (SOUL.md), and synchronizes utility scripts to agent workspaces. It produces `data/agent_config.json`, which serves as the unified configuration source for the dashboard and other system components.

**Scope**: This page documents the agent configuration synchronization pipeline, including workspace scanning, skill discovery, SOUL.md deployment, and script synchronization. For token usage and cost tracking, see [Officials Statistics (sync_officials_stats.py)](#7.3). For runtime session data extraction, see [Runtime Data Sync (sync_from_openclaw_runtime.py)](#7.4). For the overall data sync architecture, see [Data Sync Architecture](#7.1).

---

## Overview & Architecture

The `sync_agent_config.py` script performs four primary operations in a single execution cycle:

1. **Configuration Extraction**: Reads `~/.openclaw/openclaw.json` and merges with hardcoded agent metadata.
2. **Skill Discovery**: Scans each agent's workspace `skills/` directory for `SKILL.md` files.
3. **SOUL Deployment**: Copies project `agents/*/SOUL.md` files to runtime workspaces.
4. **Script Synchronization**: Syncs the `scripts/` directory to all agent workspaces using symlinks (to preserve `__file__` resolution).

The script is invoked by `run_loop.sh` every 15 seconds as part of the data synchronization pipeline.

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        OPENCLAW["~/.openclaw/openclaw.json<br/>OpenClaw Registry"]
        SOUL_SRC["agents/*/SOUL.md<br/>Project Source"]
        SKILLS_DIR["~/.openclaw/workspace-*/skills/<br/>Agent Skills"]
        SCRIPTS_SRC["scripts/*.py<br/>Project Scripts"]
    end
    
    subgraph "sync_agent_config.py"
        MAIN["main()"]
        GET_SKILLS["get_skills(workspace)"]
        NORMALIZE["normalize_model(value)"]
        COLLECT["_collect_openclaw_models(cfg)"]
        DEPLOY_SOUL["deploy_soul_files()"]
        SYNC_SCRIPTS["sync_scripts_to_workspaces()"]
        SYNC_SYMLINK["_sync_script_symlink(src, dst)"]
    end
    
    subgraph "Outputs"
        AGENT_CFG["data/agent_config.json"]
        SOUL_DST["~/.openclaw/workspace-*/soul.md"]
        SCRIPTS_DST["~/.openclaw/workspace-*/scripts/ (Symlinks)"]
    end
    
    OPENCLAW --> MAIN
    MAIN --> GET_SKILLS
    SKILLS_DIR --> GET_SKILLS
    MAIN --> NORMALIZE
    MAIN --> COLLECT
    COLLECT --> AGENT_CFG
    MAIN --> DEPLOY_SOUL
    SOUL_SRC --> DEPLOY_SOUL
    DEPLOY_SOUL --> SOUL_DST
    MAIN --> SYNC_SCRIPTS
    SCRIPTS_SRC --> SYNC_SYMLINK
    SYNC_SYMLINK --> SCRIPTS_DST
    
    GET_SKILLS --> AGENT_CFG
    NORMALIZE --> AGENT_CFG
```

**Sources**: [scripts/sync_agent_config.py:1-279]()

---

## Configuration Discovery Process

The `main()` function orchestrates configuration extraction through a multi-stage process:

1. **Load OpenClaw Registry**: Read `~/.openclaw/openclaw.json` [scripts/sync_agent_config.py:125]().
2. **Extract Default Model**: Parse `agents.defaults.model` using `normalize_model()` [scripts/sync_agent_config.py:131]().
3. **Iterate Agent List**: Process each agent in `agents.list[]` [scripts/sync_agent_config.py:137]().
4. **Merge Metadata**: Combine OpenClaw data with hardcoded `ID_LABEL` metadata [scripts/sync_agent_config.py:141]().
5. **Add Fallback Agents**: Append agents from `EXTRA_AGENTS` not found in registry [scripts/sync_agent_config.py:162-166]().

### Agent Metadata Mapping

The `ID_LABEL` dictionary [scripts/sync_agent_config.py:19-32]() provides static metadata for each agent:

| Agent ID | Label | Role | Duty | Emoji |
|----------|-------|------|------|-------|
| `taizi` / `main` | 太子 | 太子 | 飞书消息分拣与回奏 | 🤴 |
| `zhongshu` | 中书省 | 中书令 | 起草任务令与优先级 | 📜 |
| `menxia` | 门下省 | 侍中 | 审议与退回机制 | 🔍 |
| `shangshu` | 尚书省 | 尚书令 | 派单与升级裁决 | 📮 |
| `libu` | 礼部 | 礼部尚书 | 文档/汇报/规范 | 📝 |
| `hubu` | 户部 | 户部尚书 | 资源/预算/成本 | 💰 |
| `bingbu` | 兵部 | 兵部尚书 | 工程实现与架构设计 | ⚔️ |
| `xingbu` | 刑部 | 刑部尚书 | 合规/审计/红线 | ⚖️ |
| `gongbu` | 工部 | 工部尚书 | 基础设施与部署运维 | 🔧 |
| `libu_hr` | 吏部 | 吏部尚书 | 人事/培训/Agent管理 | 👔 |
| `zaochao` | 钦天监 | 朝报官 | 每日新闻采集与简报 | 📰 |

**Sources**: [scripts/sync_agent_config.py:19-32](), [scripts/sync_agent_config.py:122-176]()

---

## Skills Scanning Mechanism

The `get_skills(workspace)` function [scripts/sync_agent_config.py:60-81]() discovers agent capabilities by scanning the workspace `skills/` directory.

### Skill Discovery Algorithm

```mermaid
graph TB
    INPUT["Input: workspace path"]
    SKILLS_DIR["skills_dir = workspace / 'skills'"]
    EXISTS["skills_dir exists?"]
    ITERATE["For each subdirectory"]
    CHECK_DIR["Is directory?"]
    SKILL_MD["skill_file = dir / 'SKILL.md'"]
    READ["Read first non-header line"]
    DESC["Extract description (max 100 chars)"]
    APPEND["Append to skills list:<br/>{name, path, exists, description}"]
    RETURN["Return skills[]"]
    ERROR["Return []"]
    
    INPUT --> SKILLS_DIR
    SKILLS_DIR --> EXISTS
    EXISTS -->|Yes| ITERATE
    EXISTS -->|No| ERROR
    ITERATE --> CHECK_DIR
    CHECK_DIR -->|Yes| SKILL_MD
    CHECK_DIR -->|No| ITERATE
    SKILL_MD --> READ
    READ --> DESC
    DESC --> APPEND
    APPEND --> ITERATE
    ITERATE -->|Done| RETURN
```

### Skill Object Schema

Each discovered skill produces the following structure:

```json
{
  "name": "task_decomposition",
  "path": "/Users/user/.openclaw/workspace-zhongshu/skills/task_decomposition/SKILL.md",
  "exists": true,
  "description": "Decompose complex tasks into actionable subtasks..."
}
```

The description extraction logic [scripts/sync_agent_config.py:71-75]() skips lines starting with `#` (headers) or `---` (YAML frontmatter) to find the first substantive content line.

**Error Handling**: The function catches `PermissionError` and logs a warning [scripts/sync_agent_config.py:79-80](), allowing sync to continue even if workspace permissions are restrictive.

**Sources**: [scripts/sync_agent_config.py:60-81]()

---

## Model Configuration Handling

### Model Normalization

The `normalize_model()` function [scripts/sync_agent_config.py:52-57]() handles multiple input formats to ensure the dashboard receives a consistent string ID.

### Model Collection and Merging

The `_collect_openclaw_models()` function [scripts/sync_agent_config.py:84-119]() solves Issue #127 by discovering all models from `openclaw.json`, including those from custom providers.

```mermaid
graph TB
    KNOWN["KNOWN_MODELS list<br/>(Hardcoded models)"]
    IDS["Extract ids to known_ids set"]
    DEFAULT["Collect defaults.model"]
    CHECK_D["In known_ids?"]
    ADD_D["Add to extra list<br/>provider='OpenClaw'"]
    AGENTS["For each agent in list"]
    CHECK_A["In known_ids?"]
    ADD_A["Add to extra list"]
    PROVIDERS["For each provider config"]
    MODELS["For each model in provider.models"]
    CHECK_P["In known_ids?"]
    ADD_P["Add to extra list<br/>provider=provider_name"]
    MERGE["Return KNOWN_MODELS + extra"]
    
    KNOWN --> IDS
    IDS --> DEFAULT
    DEFAULT --> CHECK_D
    CHECK_D -->|No| ADD_D
    CHECK_D -->|Yes| AGENTS
    ADD_D --> AGENTS
    AGENTS --> CHECK_A
    CHECK_A -->|No| ADD_A
    CHECK_A -->|Yes| AGENTS
    ADD_A --> AGENTS
    AGENTS -->|Done| PROVIDERS
    PROVIDERS --> MODELS
    MODELS --> CHECK_P
    CHECK_P -->|No| ADD_P
    CHECK_P -->|Yes| MODELS
    ADD_P --> MODELS
    MODELS -->|Done| MERGE
```

The hardcoded `KNOWN_MODELS` list [scripts/sync_agent_config.py:34-49]() includes models from Anthropic, OpenAI, Google, and Copilot.

**Sources**: [scripts/sync_agent_config.py:34-57](), [scripts/sync_agent_config.py:84-119]()

---

## SOUL.md Deployment

The `deploy_soul_files()` function [scripts/sync_agent_config.py:242-275]() ensures agent personality files stay synchronized between project source and runtime workspaces.

### Deployment Process

```mermaid
graph TB
    AGENTS_DIR["agents_dir = BASE / 'agents'"]
    LOOP["For (proj_name, runtime_id) in _SOUL_DEPLOY_MAP"]
    SRC["src = agents_dir / proj_name / 'SOUL.md'"]
    EXISTS["src exists?"]
    DST["ws_dst = ~/.openclaw/workspace-{runtime_id}/soul.md"]
    MKDIR["Create workspace dir"]
    READ_SRC["Read source content"]
    READ_DST["Read destination content"]
    COMPARE["src_text != dst_text?"]
    WRITE["Write to workspace"]
    TAIZI_COMPAT["Is taizi?"]
    LEGACY["Copy to ~/.openclaw/agents/main/SOUL.md"]
    SESSIONS["Ensure sessions/ dir exists"]
    
    AGENTS_DIR --> LOOP
    LOOP --> SRC
    SRC --> EXISTS
    EXISTS -->|Yes| DST
    EXISTS -->|No| LOOP
    DST --> MKDIR
    MKDIR --> READ_SRC
    READ_SRC --> READ_DST
    READ_DST --> COMPARE
    COMPARE -->|Yes| WRITE
    COMPARE -->|No| TAIZI_COMPAT
    WRITE --> TAIZI_COMPAT
    TAIZI_COMPAT -->|Yes| LEGACY
    TAIZI_COMPAT -->|No| SESSIONS
    LEGACY --> SESSIONS
    SESSIONS --> LOOP
```

**Optimization**: The function only writes files when content differs [scripts/sync_agent_config.py:258]().

**Sources**: [scripts/sync_agent_config.py:185-197](), [scripts/sync_agent_config.py:242-275]()

---

## Scripts Synchronization (Symlink Mechanism)

To resolve Issue #56, the script synchronization logic was updated to use symlinks instead of physical copies. This ensures that `__file__` inside a script (like `kanban_update.py`) resolves to the central `scripts/` directory, allowing relative path logic to function correctly across different agent workspaces.

### The Symlink Helper

The `_sync_script_symlink(src, dst)` function [scripts/sync_agent_config.py:228-239]() handles the creation of these links:
1. **Self-Referential Check**: Skips if `dst.resolve() == src.resolve()` (prevents loops) [scripts/sync_agent_config.py:230]().
2. **Replacement**: If a physical file or broken symlink exists at `dst`, it is removed [scripts/sync_agent_config.py:233]().
3. **Creation**: A new symlink is created pointing from `dst` to `src` [scripts/sync_agent_config.py:235]().

### Integration in Workspaces

The `sync_scripts_to_workspaces()` function [scripts/sync_agent_config.py:199-226]() iterates through all defined agents and applies this logic to every `.py` and `.sh` file in the project's `scripts/` folder, excluding internal `__*` files [scripts/sync_agent_config.py:209]().

**Sources**: [scripts/sync_agent_config.py:199-239](), [tests/test_sync_symlinks.py:53-133]()

---

## Output Schema

The `agent_config.json` file uses the following structure:

```json
{
  "generatedAt": "2024-01-15 14:23:45",
  "defaultModel": "anthropic/claude-sonnet-4-6",
  "knownModels": [...],
  "agents": [
    {
      "id": "zhongshu",
      "label": "中书省",
      "role": "中书令",
      "duty": "起草任务令与优先级",
      "emoji": "📜",
      "model": "anthropic/claude-opus-4-5",
      "workspace": "/Users/user/.openclaw/workspace-zhongshu",
      "skills": [...],
      "allowAgents": ["menxia"]
    }
  ]
}
```

**Sources**: [scripts/sync_agent_config.py:168-176](), [tests/test_sync_agent_config.py:39-41]()

---

## Error Handling and Logging

- **Permission Errors**: Caught during skill scanning [scripts/sync_agent_config.py:79]().
- **Config Missing**: Logs warning if `openclaw.json` is unreadable [scripts/sync_agent_config.py:126-128]().
- **Atomic Writes**: Uses `atomic_json_write` to prevent data corruption during dashboard reads [scripts/sync_agent_config.py:175]().
- **Logging**: Uses `sync_agent_config` logger at INFO level [scripts/sync_agent_config.py:10-11]().

**Sources**: [scripts/sync_agent_config.py:9-11](), [scripts/sync_agent_config.py:79-80](), [scripts/sync_agent_config.py:126-128](), [scripts/sync_agent_config.py:175]()

---

# Page: Officials Statistics (sync_officials_stats.py)

# Officials Statistics (sync_officials_stats.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.ps1](install.ps1)
- [scripts/apply_model_changes.py](scripts/apply_model_changes.py)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)
- [scripts/utils.py](scripts/utils.py)

</details>



This page documents the **Officials Statistics** synchronization script, which tracks token usage, API costs, and performance metrics for all 12 AI agents in the Edict system. The script aggregates session data, calculates costs based on model pricing, computes merit scores, and generates leaderboard rankings.

For information about agent configuration synchronization, see [Agent Configuration Sync (sync_agent_config.py)](/scripts/sync_agent_config.py). For the dashboard panel that displays this data, see [Dashboard Frontend](/edict/frontend).

**Sources:** [scripts/sync_officials_stats.py:1-214]()

---

## Purpose and Scope

The `sync_officials_stats.py` script serves as the **cost monitoring and performance tracking layer** for the Edict system. It runs as part of the data sync loop and performs the following functions:

- **Token Usage Tracking**: Aggregates input/output tokens and cache usage from all agent sessions. [scripts/sync_officials_stats.py:78-129]()
- **Cost Calculation**: Converts token consumption into USD and CNY costs using provider-specific pricing. [scripts/sync_officials_stats.py:131-135]()
- **Merit Scoring**: Ranks agents based on task completion, workflow participation, and activity level. [scripts/sync_officials_stats.py:188]()
- **Task Attribution**: Links completed and active tasks to each agent/department. [scripts/sync_officials_stats.py:137-152]()
- **Heartbeat Integration**: Combines real-time agent status with historical performance data. [scripts/sync_officials_stats.py:154-158]()

The output file `data/officials_stats.json` powers the **Officials panel** in the web dashboard, displaying token leaderboards, cost breakdowns, and agent activity metrics. [scripts/sync_officials_stats.py:203-210]()

**Sources:** [scripts/sync_officials_stats.py:1-7](), [scripts/sync_officials_stats.py:154-214]()

---

## Architecture and Data Flow

### Position in the Data Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        SESSIONS["sessions.json<br/>~/.openclaw/agents/*/sessions/"]
        TASKS["tasks_source.json<br/>data/"]
        LIVE["live_status.json<br/>data/"]
        OPENCLAW["openclaw.json<br/>~/.openclaw/"]
    end
    
    subgraph "sync_officials_stats.py"
        LOAD["_load_openclaw_cfg()<br/>Cache config"]
        SCAN["scan_agent(agent_id)<br/>Read session tokens"]
        MODEL["get_model(agent_id)<br/>Resolve agent model"]
        COST["calc_cost(stats, model)<br/>Apply MODEL_PRICING"]
        TASK_STATS["get_task_stats(label, tasks)<br/>Count done/active tasks"]
        HEARTBEAT["get_hb(agent_id, live_tasks)<br/>Extract current status"]
        MERIT["merit_score calculation<br/>tasks*10 + flow*2 + sessions"]
        RANK["Sort by merit_score<br/>Assign merit_rank"]
    end
    
    subgraph "Output"
        JSON["officials_stats.json<br/>data/"]
    end
    
    OPENCLAW --> LOAD
    LOAD --> MODEL
    
    SESSIONS --> SCAN
    SCAN --> COST
    MODEL --> COST
    
    TASKS --> TASK_STATS
    LIVE --> HEARTBEAT
    
    SCAN & COST & TASK_STATS & HEARTBEAT --> MERIT
    MERIT --> RANK
    RANK --> JSON
```

**Diagram: sync_officials_stats.py Data Flow**

The script orchestrates major data transformations:
1. **Configuration Loading**: Reads `openclaw.json` once and caches it. [scripts/sync_officials_stats.py:51-55]()
2. **Session Scanning**: Aggregates token counters from session logs. [scripts/sync_officials_stats.py:78-129]()
3. **Model Resolution**: Determines which LLM model each agent is using. [scripts/sync_officials_stats.py:65-76]()
4. **Cost Calculation**: Applies per-token pricing based on `MODEL_PRICING`. [scripts/sync_officials_stats.py:131-135]()
5. **Task Attribution**: Counts completed/active tasks. [scripts/sync_officials_stats.py:137-152]()
6. **Merit Ranking**: Computes composite scores and sorts agents. [scripts/sync_officials_stats.py:188-192]()

**Sources:** [scripts/sync_officials_stats.py:51-192]()

---

## Agent Registry and Model Configuration

### OFFICIALS List

The script maintains a registry of all 11 core agents with their bureaucratic metadata:

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Agent runtime identifier | `zhongshu` |
| `label` | Chinese department name | `中书省` |
| `role` | Official title | `中书令` |
| `emoji` | Visual identifier | `📜` |
| `rank` | Traditional bureaucratic rank | `正一品` |

**Sources:** [scripts/sync_officials_stats.py:27-39]()

### Model Resolution Logic

```mermaid
graph TB
    START["get_model(agent_id)"]
    CACHE["_load_openclaw_cfg()"]
    DEFAULT["Extract agents.defaults.model"]
    SEARCH["Search agents.list[]"]
    
    FOUND{{"Agent found?"}}
    TAIZI{{"agent_id == 'taizi'?"}}
    LEGACY["Search for id == 'main'"]
    
    NORMALIZE["normalize_model()"]
    RETURN["Return model string"]
    
    START --> CACHE
    CACHE --> DEFAULT
    DEFAULT --> SEARCH
    SEARCH --> FOUND
    
    FOUND -->|Yes| NORMALIZE
    FOUND -->|No| TAIZI
    TAIZI -->|Yes| LEGACY
    TAIZI -->|No| DEFAULT
    LEGACY --> NORMALIZE
    
    NORMALIZE --> RETURN
```

**Diagram: Model Resolution Flow**

The `get_model()` function implements a three-tier fallback strategy:
1. **Agent-specific model**: Searches `openclaw.json` `agents.list[]`. [scripts/sync_officials_stats.py:68-70]()
2. **Legacy compatibility**: If agent is `taizi`, also checks for `main` agent. [scripts/sync_officials_stats.py:72-75]()
3. **Global default**: Falls back to `agents.defaults.model`. [scripts/sync_officials_stats.py:67]()

**Sources:** [scripts/sync_officials_stats.py:65-76]()

---

## Token Usage Scanning

### Token Aggregation Algorithm

The `scan_agent()` function performs cumulative aggregation across all sessions found in `sessions.json`. [scripts/sync_officials_stats.py:78-129]()

1. **File Location**: Checks `~/.openclaw/agents/{agent_id}/sessions/sessions.json`. [scripts/sync_officials_stats.py:80]()
2. **Cumulative Sum**: Sums `inputTokens`, `outputTokens`, `cacheRead`, and `cacheWrite`. [scripts/sync_officials_stats.py:91-94]()
3. **Timestamp Parsing**: Converts `updatedAt` to Python datetime to track `last_active`. [scripts/sync_officials_stats.py:95-100]()
4. **Message Counting**: Reads the most recent session's JSONL file to count `assistant` messages. [scripts/sync_officials_stats.py:103-121]()

**Sources:** [scripts/sync_officials_stats.py:78-129]()

---

## Cost Calculation

### Model Pricing Table

The `MODEL_PRICING` dictionary defines per-million-token costs in USD:

| Model | Input | Output | Cache Read | Cache Write |
|-------|-------|--------|------------|-------------|
| `anthropic/claude-sonnet-4-6` | $3.00 | $15.00 | $0.30 | $3.75 |
| `anthropic/claude-opus-4-5` | $15.00 | $75.00 | $1.50 | $18.75 |
| `openai/gpt-4o` | $2.50 | $10.00 | $1.25 | $0 |

**Sources:** [scripts/sync_officials_stats.py:17-25]()

### Cost Formula

The `calc_cost()` function implements the pricing formula: [scripts/sync_officials_stats.py:131-135]()

```python
usd = (s['tokens_in']/1e6*p['in'] + s['tokens_out']/1e6*p['out']
     + s['cache_read']/1e6*p['cr'] + s['cache_write']/1e6*p['cw'])
```

**Sources:** [scripts/sync_officials_stats.py:131-135]()

---

## Merit Scoring System

The merit score combines three weighted metrics to determine agent performance rankings: [scripts/sync_officials_stats.py:188]()

```python
'merit_score': ts['tasks_done']*10 + ts['flow_participations']*2 + min(ss['sessions'], 20)
```

1. **Task Completion (x10)**: Rewards agents that finalize tasks (`Done` state).
2. **Workflow Participation (x2)**: Rewards collaborative agents appearing in `flow_log`.
3. **Session Activity (capped at 20)**: Provides a baseline for active agents.

After scoring, officials are sorted descending and assigned a `merit_rank`. [scripts/sync_officials_stats.py:191-192]()

**Sources:** [scripts/sync_officials_stats.py:188-192]()

---

## Output Data Structure

### officials_stats.json Schema

The final output file contains the following structure: [scripts/sync_officials_stats.py:203-210]()

```json
{
  "generatedAt": "2024-05-20 14:00",
  "officials": [
    {
      "id": "zhongshu",
      "label": "中书省",
      "tokens_total": 50000,
      "cost_usd": 0.45,
      "merit_score": 150,
      "merit_rank": 1,
      "heartbeat": { "status": "idle", "label": "⚪ 待命" }
    }
  ],
  "totals": {
    "tokens_total": 1000000,
    "cost_usd": 15.50
  },
  "top_official": "中书省"
}
```

**Sources:** [scripts/sync_officials_stats.py:169-210]()

---

## Integration and Dependencies

### File System Operations

```mermaid
graph LR
    subgraph "Input Files"
        IN1["openclaw.json"]
        IN2["sessions.json"]
        IN3["tasks_source.json"]
        IN4["live_status.json"]
    end
    
    subgraph "Script"
        SYNC["sync_officials_stats.py"]
    end
    
    subgraph "Output File"
        OUT["officials_stats.json"]
    end
    
    IN1 & IN2 & IN3 & IN4 --> SYNC
    SYNC --> OUT
```

**Diagram: sync_officials_stats.py File Dependencies**

- **Atomic Writes**: Uses `atomic_json_write` from `file_lock.py` to ensure data integrity during dashboard reads. [scripts/sync_officials_stats.py:4, 209]()
- **Safe Reads**: Uses the `rj()` helper to handle missing or malformed JSON files without crashing. [scripts/sync_officials_stats.py:41-45]()

**Sources:** [scripts/sync_officials_stats.py:4-14](), [scripts/sync_officials_stats.py:39-45](), [scripts/sync_officials_stats.py:209]()

---

# Page: Runtime Data Sync (sync_from_openclaw_runtime.py)

# Runtime Data Sync (sync_from_openclaw_runtime.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/zaochao/SOUL.md](agents/zaochao/SOUL.md)
- [docker/demo_data/morning_brief.json](docker/demo_data/morning_brief.json)
- [docker/demo_data/tasks_source.json](docker/demo_data/tasks_source.json)
- [install.sh](install.sh)
- [scripts/fetch_morning_news.py](scripts/fetch_morning_news.py)
- [scripts/refresh_live_data.py](scripts/refresh_live_data.py)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)

</details>



## Purpose and Scope

The `sync_from_openclaw_runtime.py` script is the primary ETL (Extract-Transform-Load) component that bridges OpenClaw's runtime session data to Edict's task management system. It runs as part of the periodic data sync loop to extract active agent sessions, infer task states from timestamps, and populate `tasks_source.json` with live runtime data.

This page documents the session extraction, state inference, activity parsing, and filtering logic. It serves as the bridge between the raw OpenClaw agent execution logs and the Edict dashboard's real-time monitoring capabilities.

**Sources:** [scripts/sync_from_openclaw_runtime.py:1-12]()

---

## System Architecture

### Data Flow Overview

The diagram below maps the flow from the OpenClaw "Natural Language Space" (where agents think and act) to the "Code Entity Space" (where data is structured for the dashboard).

**Diagram: Runtime Data Mapping Architecture**

```mermaid
graph TB
    subgraph "OpenClaw Runtime (Natural Language Space)"
        LOGS["JSONL Activity Logs<br/>(Thoughts, Tools, Replies)"]
        SESS_META["sessions.json<br/>(Timestamps, Tokens, IDs)"]
    end
    
    subgraph "sync_from_openclaw_runtime.py (ETL Logic)"
        SCAN["scan_agents()"]
        BUILD["build_task()"]
        EXTRACT["load_activity()"]
        INFER["state_from_session()"]
    end
    
    subgraph "Edict Data Layer (Code Entity Space)"
        TASKS_SRC["data/tasks_source.json<br/>(Task objects)"]
        SYNC_STAT["data/sync_status.json<br/>(Sync metadata)"]
    end
    
    LOGS -- "Parsed by" --> EXTRACT
    SESS_META -- "Scanned by" --> SCAN
    SCAN --> BUILD
    EXTRACT --> BUILD
    INFER --> BUILD
    
    BUILD -- "atomic_json_write()" --> TASKS_SRC
    BUILD -- "write_status()" --> SYNC_STAT
```

**Sources:** [scripts/sync_from_openclaw_runtime.py:207-353](), [scripts/sync_from_openclaw_runtime.py:13-17]()

---

## Session Scanning and Task Building

### Session Discovery Process

The script identifies the OpenClaw home directory via `get_openclaw_home()` and scans the `agents/` subdirectory for all registered agents. It specifically targets the `sessions/sessions.json` file within each agent's folder.

**Diagram: Session File Discovery**

```mermaid
graph LR
    OC_HOME["OPENCLAW_HOME<br/>(SESSIONS_ROOT)"]
    OC_HOME --> AGENTS["agents/"]
    
    AGENTS --> TAIZI["taizi/sessions/sessions.json"]
    AGENTS --> ZHONGSHU["zhongshu/sessions/sessions.json"]
    AGENTS --> SHANGSHU["shangshu/sessions/sessions.json"]
    
    TAIZI -- "load_json" --> PARSE["Parse session keys"]
    ZHONGSHU -- "load_json" --> PARSE
    SHANGSHU -- "load_json" --> PARSE
    
    PARSE --> BUILD["build_task()"]
```

**Sources:** [scripts/sync_from_openclaw_runtime.py:18-19](), [scripts/sync_from_openclaw_runtime.py:216-237]()

### Official and Organization Mapping

The `detect_official()` function provides the mapping between technical `agent_id` strings and the imperial bureaucracy metaphors used in the Edict system.

| agent_id | Official Title (official) | Organization (org) |
| :--- | :--- | :--- |
| `taizi` / `main` | 储君 | 太子 |
| `zhongshu` | 中书令 | 中书省 |
| `menxia` | 侍中 | 门下省 |
| `shangshu` | 尚书令 | 尚书省 |
| `hubu` | 户部尚书 | 户部 |
| `libu` | 礼部尚书 | 礼部 |
| `bingbu` | 兵部尚书 | 兵部 |
| `xingbu` | 刑部尚书 | 刑部 |
| `gongbu` | 工部尚书 | 工部 |
| `libu_hr` | 吏部尚书 | 吏部 |
| `zaochao` | 钦天监 | 钦天监 |

**Sources:** [scripts/sync_from_openclaw_runtime.py:44-59]()

---

## State Inference Algorithm

### Time-Based State Transitions

Since OpenClaw does not maintain a strict Kanban state, `state_from_session()` infers the current state based on the age of the session (difference between current time and `updatedAt`) and whether the session was aborted.

| Condition | Inferred State | Logic |
| :--- | :--- | :--- |
| `aborted == True` | **Blocked** | Session was interrupted or crashed [scripts/sync_from_openclaw_runtime.py:35-36]() |
| `age_ms <= 120,000` | **Doing** | Active within the last 2 minutes [scripts/sync_from_openclaw_runtime.py:37-38]() |
| `age_ms <= 3,600,000` | **Review** | Active within the last hour [scripts/sync_from_openclaw_runtime.py:39-40]() |
| `age_ms > 3,600,000` | **Next** | Inactive for over an hour [scripts/sync_from_openclaw_runtime.py:41]() |

**Sources:** [scripts/sync_from_openclaw_runtime.py:34-42]()

---

## Activity Extraction

### JSONL Session Log Parsing

The `load_activity()` function parses the `*.jsonl` files (OpenClaw's raw session logs) to extract a human-readable feed of what the agent is currently doing.

**Diagram: Log-to-Activity Transformation**

```mermaid
graph TB
    JSONL["JSONL Line"]
    ROLE_CHECK{"Check Role"}
    
    JSONL --> ROLE_CHECK
    
    ROLE_CHECK -- "toolResult" --> TOOL["Extract toolName<br/>Check content length"]
    ROLE_CHECK -- "assistant" --> ASST["Extract text content<br/>Clean prefixes"]
    ROLE_CHECK -- "user" --> USER["Extract first 100 chars"]
    
    TOOL --> ROW["Activity Row {at, kind, text}"]
    ASST --> ROW
    USER --> ROW
    
    ROW --> LIMIT["Limit to 12 rows"]
```

**Sources:** [scripts/sync_from_openclaw_runtime.py:62-129]()

### Status Text Logic

The `build_task()` function synthesizes a "Now" status string for the dashboard using the activity feed:
1. If the latest activity is a `tool`, it looks back for the preceding `assistant` message to find the "thought" behind the action [scripts/sync_from_openclaw_runtime.py:151-158]().
2. If the latest is an `assistant` message, it labels it as "Thinking" (思考中) [scripts/sync_from_openclaw_runtime.py:159-160]().
3. If no activity is found, it defaults to "Waiting for Instructions" (等待指令) [scripts/sync_from_openclaw_runtime.py:144]().

**Sources:** [scripts/sync_from_openclaw_runtime.py:143-162]()

---

## Task Merging and Deduplication

### Multi-Source Consolidation

The script merges tasks from multiple sources, ensuring that manually managed "JJC" (Junji-chu/Military Intelligence) tasks take precedence over automatically discovered runtime sessions.

**Diagram: Task Merging Priority**

```mermaid
graph TD
    JJC_EXISTING["Existing tasks_source.json<br/>(JJC-* tasks)"]
    OC_RUNTIME["Discovered OC-* tasks<br/>(OpenClaw Sessions)"]
    MC_TASKS["mission_control_tasks.json"]
    MANUAL_TASKS["manual_parallel_tasks.json"]
    
    JJC_EXISTING --> MERGE["Merge & Filter"]
    OC_RUNTIME --> MERGE
    MC_TASKS --> MERGE
    MANUAL_TASKS --> MERGE
    
    MERGE --> DEDUP["Deduplicate by ID<br/>(First occurrence wins)"]
    DEDUP --> WRITE["atomic_json_write()<br/>to tasks_source.json"]
```

**Sources:** [scripts/sync_from_openclaw_runtime.py:239-268](), [scripts/sync_from_openclaw_runtime.py:306-321]()

### Filtering Rules

To keep the dashboard clean, certain sessions are filtered out:
*   **Stale Sessions:** Sessions not updated in over 24 hours are removed [scripts/sync_from_openclaw_runtime.py:276-277]().
*   **Background Tasks:** Routine `cron` or `subagent` tasks are hidden unless they are in a `Blocked` state [scripts/sync_from_openclaw_runtime.py:284-288]().
*   **Idle Tasks:** Tasks in the `Next` state are hidden to focus on active work [scripts/sync_from_openclaw_runtime.py:291-292]().

**Sources:** [scripts/sync_from_openclaw_runtime.py:270-303]()

---

## Live Status Aggregation

The `refresh_live_data.py` script consumes the output of the runtime sync to generate the final `live_status.json` used by the frontend.

### Heartbeat Detection

It calculates a "heartbeat" status for active tasks (`Doing`, `Assigned`, `Review`):
*   **Active (Green):** Updated < 5 minutes ago [scripts/refresh_live_data.py:58-59]().
*   **Warn (Yellow):** Updated 5-15 minutes ago [scripts/refresh_live_data.py:60-61]().
*   **Stalled (Red):** Updated > 15 minutes ago [scripts/refresh_live_data.py:62-63]().

### Metrics Calculation

The script aggregates global metrics for the dashboard header:
*   `todayDone`: Count of tasks completed today [scripts/refresh_live_data.py:79]().
*   `inProgress`: Count of tasks in `Doing`, `Review`, `Next`, or `Blocked` [scripts/refresh_live_data.py:81]().
*   `blocked`: Count of tasks specifically in `Blocked` state [scripts/refresh_live_data.py:82]().

**Sources:** [scripts/refresh_live_data.py:43-83](), [scripts/refresh_live_data.py:96-115]()

---

# Page: Skills Management System

# Skills Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote-skills-guide.md](docs/remote-skills-guide.md)
- [docs/remote-skills-quickstart.md](docs/remote-skills-quickstart.md)
- [scripts/skill_manager.py](scripts/skill_manager.py)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)
- [tests/test_skill_manager.py](tests/test_skill_manager.py)

</details>



The Skills Management System provides the infrastructure for extending agent capabilities through modular, reusable skill definitions. It supports both local skill creation and remote skill installation from URLs or the official Skills Hub. The system includes CLI tools, REST API endpoints, and automatic validation to ensure skill integrity.

For details on the `SKILL.md` format and workspace discovery mechanism, see [Skills Architecture](#8.1). For information about the official Skills Hub and remote installation workflows, see [Remote Skills and Official Hub](#8.2).

---

## Purpose and Scope

The Skills Management System enables:

- **Local Skill Creation**: Generate new skills with standardized templates via dashboard or API.
- **Remote Skill Installation**: Download and install skills from HTTPS URLs or local file paths [docs/remote-skills-guide.md:7-10]().
- **Version Management**: Track skill sources, checksums, and update history [scripts/skill_manager.py:102-112]().
- **Security Validation**: Path traversal protection, URL validation, and content verification [scripts/skill_manager.py:75-77]().
- **Hub Integration**: Access to a curated list of skills with automatic discovery [scripts/skill_manager.py:17]().

This system operates at the workspace level, with skills stored in `~/.openclaw/workspace-<agent_id>/skills/<skill_name>/SKILL.md` [scripts/skill_manager.py:80-82]().

---

## Skill Storage Architecture

Skills are stored in agent-specific workspaces. Each skill is a self-contained directory containing the definition and metadata.

### Workspace Directory Structure

```
~/.openclaw/
└── workspace-<agent_id>/
    └── skills/
        ├── <skill_name>/
        │   ├── SKILL.md          # Skill definition with YAML frontmatter
        │   └── .source.json      # Remote skill metadata (generated for remote skills)
        └── <another_skill>/
            └── SKILL.md
```

**Sources**: [scripts/skill_manager.py:80-82](), [docs/remote-skills-guide.md:316-327]()

---

## Skill Types and Metadata

### Local Skills
Local skills are created manually or via the dashboard. They follow a standardized Markdown structure with YAML frontmatter [docs/remote-skills-guide.md:215-244]().

### Remote Skills
Remote skills are downloaded from external sources. The system creates a `.source.json` file to track the origin and integrity of the skill [scripts/skill_manager.py:111-112]().

**Metadata Schema** ([docs/remote-skills-guide.md:331-343]()):

| Field | Type | Description |
|-------|------|-------------|
| `skillName` | string | Skill identifier |
| `sourceUrl` | string | Origin URL (HTTPS or file://) |
| `description` | string | Human-readable description |
| `addedAt` | ISO 8601 | Installation timestamp |
| `lastUpdated` | ISO 8601 | Last update timestamp |
| `checksum` | string | SHA256 hash (first 16 chars) |
| `status` | string | `valid` or `not-found` |

**Sources**: [scripts/skill_manager.py:102-112](), [docs/remote-skills-guide.md:331-343]()

---

## Skill Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> NotInstalled: "Initial state"
    
    NotInstalled --> LocalCreated: "Manual creation"
    NotInstalled --> RemoteDownloaded: "skill_manager.py add-remote"
    NotInstalled --> HubImported: "skill_manager.py import-official-hub"
    
    state RemoteDownloaded {
        [*] --> URLValidation: "scripts/skill_manager.py:75"
        URLValidation --> ContentDownload: "_download_file()"
        ContentDownload --> ChecksumCompute: "_compute_checksum()"
        ChecksumCompute --> MetadataSaved: "Write .source.json"
        MetadataSaved --> [*]
    }
    
    LocalCreated --> Active: "sync_agent_config.py scan"
    RemoteDownloaded --> Active: "sync_agent_config.py scan"
    HubImported --> Active: "sync_agent_config.py scan"
    
    Active --> Updated: "skill_manager.py update-remote"
    Updated --> Active: "Checksum verification"
    
    Active --> Removed: "skill_manager.py remove-remote"
    Removed --> [*]
```

**Sources**: [scripts/skill_manager.py:73-117](), [scripts/sync_agent_config.py:60-81]()

---

## CLI Interface: skill_manager.py

The `skill_manager.py` tool is the primary interface for managing skills outside of the manual file system operations.

### Command Reference

| Command | Function | Description |
|---------|----------|-------------|
| `add-remote` | `add_remote()` | Download and install a skill from a URL [scripts/skill_manager.py:73]() |
| `list-remote` | `list_remote()` | List all installed skills that have a source URL [scripts/skill_manager.py:120]() |
| `update-remote` | `update_remote()` | Re-download a skill to get the latest version [scripts/skill_manager.py:171]() |
| `remove-remote` | `remove_remote()` | Delete a skill and its metadata from the workspace [scripts/skill_manager.py:198]() |
| `import-official-hub` | `import_official_hub()` | Batch import recommended skills from the Hub [scripts/skill_manager.py:17]() |

### Usage Examples

**Add Single Remote Skill**:
```bash
python3 scripts/skill_manager.py add-remote --agent menxia --name mmx_cli \
  --source https://raw.githubusercontent.com/MiniMax-AI/cli/main/skill/SKILL.md \
  --description "MiniMax CLI Skill"
```

**Sources**: [scripts/skill_manager.py:7-18](), [docs/remote-skills-quickstart.md:17-21]()

---

## Security and Validation

### Input Sanitization
The system uses `safe_name()` to validate `agent_id` and `skill_name`, preventing path traversal or shell injection [scripts/skill_manager.py:75]().

### URL and Content Validation
- **HTTPS Enforcement**: Downloads are performed via `urllib.request` with specific User-Agents [scripts/skill_manager.py:39]().
- **Size Limits**: Downloads are capped at 10MB to prevent memory exhaustion [scripts/skill_manager.py:41]().
- **Integrity**: SHA256 checksums are calculated for every downloaded skill to detect corruption or unauthorized changes [scripts/skill_manager.py:67-70]().

**Sources**: [scripts/skill_manager.py:34-70]()

---

## Skill Discovery and Synchronization

Skills are discovered by the `sync_agent_config.py` script, which scans agent workspaces and updates the global configuration.

### Discovery Flow

```mermaid
graph LR
    subgraph "Workspace Space"
        WS["workspace-{agent_id}/skills/"]
        SKILL["SKILL.md"]
    end
    
    subgraph "Code Entity Space"
        SYNC["scripts/sync_agent_config.py"]
        GET_SKILLS["get_skills() function"]
        DATA["data/agent_config.json"]
    end
    
    WS --> GET_SKILLS
    SKILL --> GET_SKILLS
    GET_SKILLS --> SYNC
    SYNC --> DATA
```

**Discovery Logic**:
1. `get_skills(workspace)` scans the `skills` subdirectory [scripts/sync_agent_config.py:60-61]().
2. It iterates through directories and looks for `SKILL.md` [scripts/sync_agent_config.py:65-67]().
3. It extracts the first non-comment line as a short description [scripts/sync_agent_config.py:71-75]().
4. The metadata is then aggregated into the global agent configuration [scripts/sync_agent_config.py:155]().

**Sources**: [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:147-156]()

---

## Official Skills Hub Integration

The system includes a curated list of recommended skills. If the official `openclaw-ai/skills-hub` is unavailable, it defaults to specific verified skills like `mmx_cli` [tests/test_skill_manager.py:27-37]().

### Hub Resolution Logic

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER["User requests 'import-official-hub'"]
    end

    subgraph "Code Entity Space"
        MGR["scripts/skill_manager.py"]
        ENV["OPENCLAW_SKILLS_HUB_BASE (Env Var)"]
        DEFAULT["OFFICIAL_SKILLS_HUB (Dict)"]
        DL["_download_file()"]
    end

    USER --> MGR
    MGR --> ENV
    ENV -- "If missing" --> DEFAULT
    DEFAULT -- "Resolves to" --> DL
```

- **Custom Hubs**: Users can define their own hub via the `OPENCLAW_SKILLS_HUB_BASE` environment variable [tests/test_skill_manager.py:15]().
- **Recommended Agents**: Skills are automatically mapped to specific agents (e.g., `mmx_cli` is mapped to `menxia` and `shangshu`) [tests/test_skill_manager.py:72-88]().

**Sources**: [scripts/skill_manager.py:221-222](), [tests/test_skill_manager.py:39-58](), [tests/test_skill_manager.py:72-88]()

---

## Summary

The Skills Management System provides a robust way to extend agent capabilities:
- **Automation**: `skill_manager.py` handles the lifecycle of remote skills.
- **Integrity**: Checksums and source tracking ensure skills remain valid.
- **Discovery**: `sync_agent_config.py` bridges the gap between the file system and the agent runtime.

For detailed technical specifications, refer to [Skills Architecture](#8.1) and [Remote Skills and Official Hub](#8.2).

---

# Page: Skills Architecture

# Skills Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edict/frontend/src/components/SkillsConfig.tsx](edict/frontend/src/components/SkillsConfig.tsx)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)

</details>



This page documents the technical architecture of the skills system in Edict, including the `SKILL.md` format specification, workspace directory structure, and the skill discovery mechanism used by the data synchronization pipeline.

---

## Workspace Structure

Each agent in the Edict system has a dedicated workspace directory under `~/.openclaw/` where skills are stored and discovered. The workspace follows a standardized layout where skills are isolated into subdirectories.

```
~/.openclaw/
├── workspace-taizi/
│   ├── soul.md                    # Agent personality (from agents/taizi/SOUL.md)
│   ├── skills/                    # Skills directory
│   │   ├── skill_name_1/
│   │   │   ├── SKILL.md          # Skill definition (required)
│   │   │   └── .source.json      # Remote source metadata (optional)
│   │   ├── skill_name_2/
│   │   │   └── SKILL.md
│   │   └── ...
│   ├── scripts/                   # Symlinked from project scripts/
│   └── data/                      # Symlinked from project data/
├── workspace-zhongshu/
│   └── skills/
└── ...
```

Each skill is stored in its own subdirectory under `workspace-{agent_id}/skills/`. The subdirectory name becomes the skill's internal identifier (e.g., `code_review`, `api_design`).

**Sources:** [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:142-142]()

---

## SKILL.md Format

Skills are defined using a `SKILL.md` file, which is a Markdown document that the agent reads to understand the skill's capabilities and usage protocols.

| Component | Description | Required |
|-----------|-------------|----------|
| **YAML Frontmatter** | Metadata block (delimited by `---`) containing skill metadata | No |
| **Description** | First non-header, non-frontmatter line describing the skill's purpose | Yes |
| **Usage Instructions** | Markdown content explaining how to use the skill | Yes |

### Metadata Extraction
The skill discovery mechanism in `sync_agent_config.py` parses the `SKILL.md` file to extract a short description for the dashboard. It specifically looks for the first non-empty line that does not start with `#` or `---` [scripts/sync_agent_config.py:71-75]().

### Community Skill Sources
Edict supports various skill repositories, including:
- **obra/superpowers**: Development workflow skills like `test-driven-development` and `systematic-debugging` [edict/frontend/src/components/SkillsConfig.tsx:13-22]().
- **anthropics/skills**: Official file handling skills like `docx`, `pdf`, and `xlsx` [edict/frontend/src/components/SkillsConfig.tsx:31-40]().

**Sources:** [scripts/sync_agent_config.py:60-81](), [edict/frontend/src/components/SkillsConfig.tsx:6-54]()

---

## Skill Discovery Mechanism

### Discovery Flow Diagram

This diagram shows how the system bridges the "Natural Language Space" (the Markdown skill descriptions) to the "Code Entity Space" (the JSON metadata used by the system).

```mermaid
graph TB
    subgraph "Natural Language Space"
        SKILL_MD["SKILL.md File<br/>(Markdown)"]
        DESC_LINE["First Text Line<br/>(Human Readable)"]
    end

    subgraph "Code Entity Space"
        SYNC_FUNC["sync_agent_config.py<br/>get_skills(workspace)"]
        FS_SCAN["pathlib.Path.iterdir()"]
        META_OBJ["Skill Metadata Object<br/>{name, description, path}"]
        AGENT_CFG["data/agent_config.json"]
    end

    SKILL_MD --> FS_SCAN
    FS_SCAN --> SYNC_FUNC
    SYNC_FUNC --> DESC_LINE
    DESC_LINE --> META_OBJ
    META_OBJ --> AGENT_CFG
```

**Sources:** [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:122-155]()

### Discovery Process

The discovery process is executed by `sync_agent_config.py` during the data synchronization loop:

1. **Agent Enumeration**: The script reads `openclaw.json` to find all configured agents and their respective workspaces [scripts/sync_agent_config.py:125-132]().
2. **Directory Scanning**: The `get_skills(workspace)` function iterates through the `skills/` directory of each agent [scripts/sync_agent_config.py:60-66]().
3. **File Parsing**: For every subdirectory, it attempts to read `SKILL.md`. It uses `errors='ignore'` to handle potential encoding issues [scripts/sync_agent_config.py:71-71]().
4. **Description Extraction**: It skips headers (`#`) and frontmatter (`---`) to find the first descriptive line, truncating it to 100 characters [scripts/sync_agent_config.py:73-74]().
5. **JSON Aggregation**: Discovered skills are stored in a list and eventually written to `data/agent_config.json` [scripts/sync_agent_config.py:78-81]().

**Sources:** [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:122-155]()

---

## Integration with Data Pipeline

### Skills Data Flow Diagram

This diagram maps the flow from physical file storage to the React UI components.

```mermaid
graph LR
    subgraph "Storage Layer"
        WS_DIR["~/.openclaw/workspace-*/skills/"]
    end

    subgraph "Logic Layer"
        SYNC_SCRIPT["scripts/sync_agent_config.py"]
        LOCK_FUNC["file_lock.atomic_json_write"]
    end

    subgraph "Presentation Layer"
        API_END["Dashboard API<br/>/api/agent-config"]
        REACT_UI["edict/frontend/src/components/SkillsConfig.tsx"]
    end

    WS_DIR --> SYNC_SCRIPT
    SYNC_SCRIPT --> LOCK_FUNC
    LOCK_FUNC -->|"data/agent_config.json"| API_END
    API_END --> REACT_UI
```

**Sources:** [scripts/sync_agent_config.py:1-15](), [edict/frontend/src/components/SkillsConfig.tsx:56-112]()

### Pipeline Integration Points

| Component | Role | File Path |
|-----------|------|-----------|
| **Discovery Engine** | Scans filesystem and extracts metadata | [scripts/sync_agent_config.py]() |
| **State Storage** | Holds the source of truth for agent capabilities | `data/agent_config.json` |
| **Frontend UI** | Provides an interface to view and add skills | [edict/frontend/src/components/SkillsConfig.tsx]() |

The synchronization script uses `atomic_json_write` from `file_lock.py` to ensure that the `agent_config.json` file is updated safely without corruption during the loop [scripts/sync_agent_config.py:7-7]().

---

## Error Handling and Edge Cases

### Permission Errors
The system handles restricted directory access gracefully by logging a warning and returning an empty list for that agent, preventing the entire sync process from crashing [scripts/sync_agent_config.py:79-80]().

### File Read Failures
If a `SKILL.md` exists but cannot be read (e.g., due to disk errors), the description is set to `(读取失败)` [scripts/sync_agent_config.py:76-77]().

### Model Normalization
During skill and agent configuration sync, the system normalizes model identifiers using `normalize_model` to ensure that fallback models (like `anthropic/claude-sonnet-4-6`) are used if a specific model is missing [scripts/sync_agent_config.py:52-57](), [scripts/sync_officials_stats.py:58-63]().

**Sources:** [scripts/sync_agent_config.py:52-81](), [scripts/sync_officials_stats.py:58-63]()

---

# Page: Remote Skills and Official Hub

# Remote Skills and Official Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote-skills-guide.md](docs/remote-skills-guide.md)
- [docs/remote-skills-quickstart.md](docs/remote-skills-quickstart.md)
- [scripts/skill_manager.py](scripts/skill_manager.py)
- [tests/test_cwe22_file_url.py](tests/test_cwe22_file_url.py)
- [tests/test_skill_manager.py](tests/test_skill_manager.py)

</details>



This document covers the remote skill management system, which enables downloading and maintaining agent skills from external sources (primarily GitHub repositories). For information about local skill creation and the `SKILL.md` format, see [Skills Architecture](#8.1).

## Purpose and Scope

The remote skills system provides:
- **Centralized skill distribution** via an Official Hub or custom repositories.
- **Automatic updates** for remotely-sourced skills via checksum tracking.
- **Security validation** for downloaded content, including URL safety and path traversal protection.
- **Dual interfaces**: A CLI tool (`skill_manager.py`) and a Dashboard API (integrated into `server.py`).

This system allows agents to access community-maintained skills without manual file copying, while maintaining security through HTTPS-only downloads, YAML validation, and path verification.

---

## Official Skills Hub and Custom Bases

The system supports fetching skills from a predefined list of "official" skills or from custom hub URLs.

| Component | Value |
|-----------|-------|
| **Default Skill Source** | `https://raw.githubusercontent.com/MiniMax-AI/cli/main/skill/SKILL.md` |
| **Environment Variable** | `OPENCLAW_SKILLS_HUB_BASE` |
| **Local Override File** | `~/.openclaw/skills-hub-url` |

### Available Official Skills

The system defines a set of official skills. If a custom hub base is provided (via environment variable or file), it resolves skill names to `<base>/<skill_name>/SKILL.md`.

| Skill Name | Default Recommended Agents | Description |
|------------|---------------------------|-------------|
| `mmx_cli` | `menxia`, `shangshu` | MiniMax Multi-modal CLI Skill |
| `code_review` | `bingbu`, `xingbu`, `menxia` | Code quality assessment (requires custom hub) |
| `api_design` | `bingbu`, `gongbu`, `menxia` | API endpoint design (requires custom hub) |
| `security_audit`| `xingbu`, `menxia` | Security vulnerability scanning (requires custom hub) |

**Sources:** [scripts/skill_manager.py:221-255](), [tests/test_skill_manager.py:27-57]()

---

## Remote Skill Download Flow

### High-Level Process

```mermaid
graph TB
    USER["User Action<br/>(CLI or Dashboard)"]
    VALIDATE["validate_url()<br/>HTTPS/File check"]
    DOWNLOAD["_download_file()<br/>3 retries, 30s timeout"]
    VERIFY["YAML/Frontmatter<br/>Validation"]
    SAVE_MD["Write SKILL.md<br/>workspace-{agent}/skills/{name}/"]
    SAVE_META["Write .source.json<br/>Metadata + checksum"]
    
    USER --> VALIDATE
    VALIDATE -->|Valid| DOWNLOAD
    VALIDATE -->|Invalid| REJECT["Reject: Invalid URL"]
    DOWNLOAD -->|Success| VERIFY
    DOWNLOAD -->|Fail 3x| ERROR["Error: Download failed"]
    VERIFY -->|Valid| SAVE_MD
    VERIFY -->|Invalid| ERROR2["Error: Invalid format"]
    SAVE_MD --> SAVE_META
```

**Sources:** [scripts/skill_manager.py:73-117](), [dashboard/server.py:246-363]()

### URL Validation and Security

The system enforces security constraints on source URLs to prevent SSRF and Path Traversal.

```mermaid
graph LR
    URL["Input URL"]
    SCHEME_CHECK{"Scheme Check"}
    ALLOWED_ROOTS{"Path within<br/>Allowed Roots?"}
    
    URL --> SCHEME_CHECK
    SCHEME_CHECK -->|"https://"| ACCEPT["✅ Accept"]
    SCHEME_CHECK -->|"file://"| ALLOWED_ROOTS
    ALLOWED_ROOTS -->|Yes| ACCEPT
    ALLOWED_ROOTS -->|No| REJECT["❌ Reject: CWE-22"]
```

**Security Implementation:**
- **HTTPS Only**: Standard remote downloads must use HTTPS [dashboard/server.py:273]().
- **Path Traversal Protection**: For `file://` URLs, the path must reside within `OCLAW_HOME` or the project root [dashboard/server.py:299-301]().
- **Size Limit**: Maximum 10MB per skill file [scripts/skill_manager.py:41]().

**Sources:** [dashboard/server.py:272-306](), [tests/test_cwe22_file_url.py:16-51]()

---

## Metadata Format (.source.json)

Each remote skill is accompanied by a `.source.json` file in its directory to track its origin and version.

### Metadata Schema

| Field | Type | Purpose |
|-------|------|---------|
| `skillName` | string | Internal skill identifier |
| `sourceUrl` | string | URL for updates |
| `checksum` | string | SHA256 hash (first 16 chars) [scripts/skill_manager.py:70]() |
| `addedAt` | ISO 8601 | Initial installation timestamp |
| `lastUpdated` | ISO 8601 | Last successful download timestamp |

**Sources:** [scripts/skill_manager.py:102-112](), [docs/remote-skills-guide.md:331-343]()

---

## CLI Tool: skill_manager.py

The `skill_manager.py` script is the primary CLI interface for managing remote resources.

### Command Reference

| Command | Purpose |
|---------|---------|
| `add-remote` | Downloads a skill to a specific agent's workspace [scripts/skill_manager.py:73]() |
| `list-remote` | Scans workspaces and lists skills with `.source.json` [scripts/skill_manager.py:120]() |
| `update-remote` | Re-downloads a skill using the URL stored in metadata [scripts/skill_manager.py:171]() |
| `remove-remote` | Deletes the skill directory from the agent workspace [scripts/skill_manager.py:198]() |
| `import-official-hub`| Batch imports default skills like `mmx_cli` [scripts/skill_manager.py:258]() |

### Download Retry Logic

The `_download_file` function implements a robust retry mechanism:
- **Max Retries**: 3 attempts [scripts/skill_manager.py:37]().
- **Backoff**: Wait time increases (3s, 6s) between retries [scripts/skill_manager.py:54]().
- **Error Handling**: Skips retries for HTTP 404/403 errors [scripts/skill_manager.py:45]().

**Sources:** [scripts/skill_manager.py:34-64]()

---

## Dashboard API Endpoints

The `server.py` dashboard backend provides REST endpoints for frontend integration.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/add-remote-skill` | POST | Triggers `add_remote_skill` logic with validation [dashboard/server.py:246]() |
| `/api/remote-skills-list` | GET | Aggregates remote skills across all agents [dashboard/server.py:366]() |
| `/api/update-remote-skill` | POST | Updates an existing remote skill [dashboard/server.py:413]() |
| `/api/remove-remote-skill` | POST | Deletes a remote skill and triggers config sync [dashboard/server.py:445]() |

**Sources:** [dashboard/server.py:246-474](), [docs/remote-skills-guide.md:18-121]()

---

## Integration and Synchronization

After a skill is added or removed via the `skill_manager.py` or the API, the system ensures the agent configuration is updated.

1. **File Operations**: `SKILL.md` and `.source.json` are written to `~/.openclaw/workspace-{agentId}/skills/{skillName}/`.
2. **Config Sync**: The dashboard calls `sync_agent_config.py` after modifications [dashboard/server.py:350]().
3. **Discovery**: `sync_agent_config.py` scans the directory, detects the new `SKILL.md`, and updates `data/agent_config.json`.
4. **Agent Loading**: Agents reload their skill definitions during their next heartbeat or task execution cycle.

**Sources:** [dashboard/server.py:349-351](), [scripts/skill_manager.py:79-112]()

---

# Page: Daily Briefing System (天下要闻)

# Daily Briefing System (天下要闻)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/zaochao/SOUL.md](agents/zaochao/SOUL.md)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [docker/demo_data/morning_brief.json](docker/demo_data/morning_brief.json)
- [docker/demo_data/tasks_source.json](docker/demo_data/tasks_source.json)
- [scripts/fetch_morning_news.py](scripts/fetch_morning_news.py)
- [scripts/refresh_live_data.py](scripts/refresh_live_data.py)

</details>



The Daily Briefing System is an automated news aggregation and distribution pipeline. It is designed to provide the "Emperor" (the user) with a categorized summary of global events every morning. The system leverages RSS feeds, keyword-based filtering, and integration with the Feishu (Lark) notification platform to deliver timely intelligence.

The **Zaochao (早朝官)** agent, also known as the **Qin Tian Jian (钦天监)**, serves as the primary persona for this system. While the core logic resides in specialized scripts, the agent is responsible for triggering these processes and reporting progress to the Kanban system.

---

## System Architecture and Data Flow

The briefing system follows a tiered architecture involving collection, processing, and delivery.

### Collection and Processing Logic
The script `scripts/fetch_morning_news.py` is the engine of the system. It performs the following sequence:
1.  **Configuration Loading**: Reads `data/morning_brief_config.json` to determine enabled categories, custom RSS feeds, and user-defined keywords.
2.  **RSS Aggregation**: Fetches data from a predefined list of global news sources (BBC, Reuters, etc.) and user-added custom feeds.
3.  **Security Sanitization**: Uses `_safe_parse_xml` to strip `DOCTYPE` and `ENTITY` declarations to prevent XML External Entity (XXE) attacks.
4.  **Categorization and Filtering**: Matches items against `CATEGORY_KEYWORDS` for specialized topics like "Military" or "AI".
5.  **Ranking**: Sorts news items based on hits against user-defined keywords.
6.  **Persistence**: Writes the results to `data/morning_brief.json` and a date-stamped archive.

### Integration with Dashboard and Notifications
The dashboard provides a management interface for the briefing system, while the backend server handles manual triggers and external notifications.

**Daily Briefing Entity Mapping**

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["scripts/fetch_morning_news.py"]
        S2["scripts/refresh_live_data.py"]
        A1["agents/zaochao/SOUL.md"]
        B1["dashboard/server.py"]
        D1["data/morning_brief.json"]
    end

    subgraph "Natural Language Space"
        N1["Morning News Collection"]
        N2["Live Status Update"]
        N3["Zaochao Agent Role"]
        N4["Feishu Push / API"]
        N5["Briefing Storage"]
    end

    S1 <--> N1
    S2 <--> N2
    A1 <--> N3
    B1 <--> N4
    D1 <--> N5
```

Sources: [scripts/fetch_morning_news.py:1-12](), [agents/zaochao/SOUL.md:1-11](), [dashboard/server.py:8-13]()

---

## News Collection and Filtering

### RSS Feed Configuration
The system categorizes news into four primary domains. Each domain has a set of default feeds and optional keyword filters.

| Category | Default Feeds (Examples) | Keyword Filtering |
| :--- | :--- | :--- |
| **Politics (政治)** | BBC World, Reuters World | None |
| **Military (军事)** | Defense News, Reuters | `war`, `missile`, `ukraine`, `nato`, etc. |
| **Economy (经济)** | CNBC, BBC Business | None |
| **AI (AI大模型)** | Hacker News, VentureBeat AI | `llm`, `gpt`, `openai`, `deepseek`, etc. |

Sources: [scripts/fetch_morning_news.py:18-46]()

### Security and Validation
To ensure system stability and security when handling external XML data:
*   **XXE Protection**: `_safe_parse_xml` strips potentially malicious XML declarations [scripts/fetch_morning_news.py:58-70]().
*   **SSRF Protection**: Custom feed URLs are validated using `validate_url` to prevent server-side request forgery [scripts/fetch_morning_news.py:189-193]().
*   **Size Limits**: XML content is limited to 5MB to prevent memory exhaustion [scripts/fetch_morning_news.py:58-62]().

---

## The Zaochao Agent (钦天监)

The **Zaochao Agent** acts as the orchestrator for the briefing. According to its `SOUL.md`, it follows a strict 4-step execution protocol:

1.  **Search**: Uses the `web_search` skill to find 5 news items per category with a 24-hour freshness constraint [agents/zaochao/SOUL.md:7-11]().
2.  **Standardize**: Formats the findings into a specific JSON schema required by the dashboard [agents/zaochao/SOUL.md:13-37]().
3.  **Refresh**: Triggers `scripts/refresh_live_data.py` to update the global `live_status.json` [agents/zaochao/SOUL.md:39-42]().
4.  **Notify**: Pushes a notification to the user via Feishu if configured [agents/zaochao/SOUL.md:44-44]().

**Zaochao Task Execution Flow**

```mermaid
sequenceDiagram
    participant Z as Zaochao Agent (钦天监)
    participant K as Kanban (kanban_update.py)
    participant F as fetch_morning_news.py
    participant R as refresh_live_data.py
    participant D as data/morning_brief.json

    Z->>K: progress "Starting News Collection"
    Z->>F: Execute RSS/Search Fetch
    F->>D: Write JSON Output
    Z->>R: Trigger Live Data Refresh
    R->>D: Update live_status.json
    Z->>K: done "Morning Briefing Ready"
```

Sources: [agents/zaochao/SOUL.md:5-61](), [scripts/refresh_live_data.py:21-118]()

---

## Dashboard Integration and Live Status

The dashboard displays the results of the briefing by reading from `data/live_status.json`. This file is generated by `refresh_live_data.py`, which aggregates task states and the latest news metadata.

### Heartbeat and Activity Tracking
For active briefing tasks, the system calculates a "heartbeat" status based on the `updatedAt` timestamp:
*   **Active (🟢)**: Updated within 5 minutes.
*   **Warning (🟡)**: No update for 5-15 minutes.
*   **Stalled (🔴)**: No update for over 15 minutes.

Sources: [scripts/refresh_live_data.py:44-65]()

### Feishu Integration
The backend server (`dashboard/server.py`) provides endpoints to interact with the briefing system:
*   `GET /api/live-status`: Retrieves the current briefing and task metrics [dashboard/server.py:8-8]().
*   `POST /api/set-model`: Allows changing the model used by the Zaochao agent [dashboard/server.py:10-10]().

The Feishu notification (referenced in `SOUL.md`) typically includes an interactive card with a summary of the categories and a link to the local dashboard.

Sources: [dashboard/server.py:6-13](), [agents/zaochao/SOUL.md:44-44](), [scripts/refresh_live_data.py:96-115]()

---

# Page: Edict v2 Backend (Event-Driven Architecture)

# Edict v2 Backend (Event-Driven Architecture)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [Dockerfile](Dockerfile)
- [docs/task-dispatch-architecture.md](docs/task-dispatch-architecture.md)
- [edict/Dockerfile](edict/Dockerfile)
- [edict/alembic.ini](edict/alembic.ini)
- [edict/backend/app/config.py](edict/backend/app/config.py)
- [edict/backend/app/models/task.py](edict/backend/app/models/task.py)
- [edict/backend/app/services/event_bus.py](edict/backend/app/services/event_bus.py)
- [edict/backend/app/services/task_service.py](edict/backend/app/services/task_service.py)
- [edict/backend/app/workers/dispatch_worker.py](edict/backend/app/workers/dispatch_worker.py)
- [edict/docker-compose.yml](edict/docker-compose.yml)
- [edict/frontend/nginx.conf](edict/frontend/nginx.conf)
- [edict/frontend/vite.config.ts](edict/frontend/vite.config.ts)
- [edict/migration/env.py](edict/migration/env.py)

</details>



The Edict v2 backend represents a transition from a polling-based, file-system-centric architecture to a robust, **event-driven architecture (EDA)**. This system leverages **FastAPI** for high-performance API delivery, **PostgreSQL** for durable task state and audit logging, and **Redis Streams** as the backbone for inter-agent communication and task dispatching.

The primary goal of v2 is to solve reliability issues in the legacy system—specifically the loss of task execution state when background processes crashed—by implementing a transactional outbox pattern and at-least-once delivery guarantees.

### System Overview Diagram

The following diagram illustrates the relationship between the core components of the v2 architecture.

**Edict v2 Core Architecture**
```mermaid
graph TD
    subgraph "API Space (FastAPI)"
        A["app.main:app"] --> B["/api/tasks"]
        A --> C["/api/events"]
        A --> D["/ws (WebSocket)"]
    end

    subgraph "Persistence (Postgres)"
        E[("Table: tasks")]
        F[("Table: outbox_events")]
    end

    subgraph "Event Bus (Redis)"
        G["edict:stream:task.dispatch"]
        H["edict:stream:task.status"]
    end

    subgraph "Worker Space"
        I["OutboxRelay"]
        J["DispatchWorker"]
    end

    B -- "Atomic Write" --> E
    B -- "Atomic Write" --> F
    F -- "Poll & Publish" --> I
    I -- "XADD" --> G
    G -- "XREADGROUP" --> J
    J -- "subprocess" --> K["OpenClaw CLI"]
    K -- "kanban_update.py" --> B
```
**Sources:** [edict/backend/app/services/task_service.py:1-9](), [edict/backend/app/services/event_bus.py:1-7](), [edict/backend/app/workers/dispatch_worker.py:1-13]()

---

### Core Components

#### 1. FastAPI Backend and API Routes
The backend serves as the central orchestrator, providing RESTful endpoints for the React frontend and internal scripts. It manages the task lifecycle through a formal state machine defined in `TaskState`.

*   **Task Management**: CRUD operations and state transitions are handled by the `TaskService`.
*   **Lifespan Management**: The app manages Redis and Postgres connection pools during startup and shutdown.

For details, see [FastAPI Backend and API Routes](#10.1).

**Sources:** [edict/backend/app/models/task.py:15-30](), [edict/backend/app/services/task_service.py:31-49]()

#### 2. Redis Event Bus and Worker Architecture
The system uses **Redis Streams** to replace legacy daemon threads. 
*   **Reliability**: Using `XREADGROUP` and `XACK`, the system ensures that if a `DispatchWorker` crashes while an agent is running, the event remains in the "Pending Pel" and can be re-claimed.
*   **Outbox Pattern**: To ensure database updates and event notifications are atomic, events are first written to an `outbox_events` table in Postgres and then relayed to Redis by a dedicated worker.

For details, see [Redis Event Bus and Worker Architecture](#10.2).

**Sources:** [edict/backend/app/services/event_bus.py:43-104](), [edict/backend/app/services/task_service.py:86-102]()

#### 3. Database Schema and Migrations
Transitioning from `tasks_source.json` to **PostgreSQL** allows for complex querying, indexing, and relational integrity.
*   **Models**: The core model is `Task`, which includes fields for `flow_log`, `progress_log`, and `todos` stored as JSONB for flexibility.
*   **Migrations**: Managed via **Alembic**, ensuring schema evolution is version-controlled.

For details, see [Database Schema and Migrations](#10.4).

**Sources:** [edict/backend/app/models/task.py:86-131](), [edict/migration/env.py:1-20]()

#### 4. Notification Channels
Edict v2 features a pluggable notification system. When tasks change state or require human intervention, the `NotificationService` dispatches messages to configured channels like Feishu, Slack, or Telegram.

For details, see [Notification Channels](#10.3).

**Sources:** [edict/backend/app/config.py:46-48](), [Dockerfile:23-24]()

---

### Code Entity Space to Natural Language Mapping

The following diagram maps the technical code entities to the conceptual "Imperial Governance" metaphor used throughout the Edict system.

**Metaphor to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language (Metaphor)"
        M1["Imperial Decree (下旨)"]
        M2["Three Departments (三省)"]
        M3["Six Ministries (六部)"]
        M4["Imperial Board (军机处看板)"]
    end

    subgraph "Code Entity Space"
        C1["TOPIC_TASK_CREATED"]
        C2["TaskState.Zhongshu / Menxia / Shangshu"]
        C3["ORG_AGENT_MAP (hubu, bingbu, etc.)"]
        C4["edict/frontend (React + Zustand)"]
    end

    M1 -.-> C1
    M2 -.-> C2
    M3 -.-> C3
    M4 -.-> C4
```
**Sources:** [docs/task-dispatch-architecture.md:41-100](), [edict/backend/app/models/task.py:56-83](), [edict/backend/app/services/event_bus.py:22-33]()

### Migration from Legacy (v1)
The v2 backend is designed to be backwards compatible with the v1 "file-polling" logic during the transition period. 
*   The `Task` model includes a `to_dict()` method that maps modern database fields to the legacy JSON keys used by the older `dashboard.html`.
*   A `legacy_data_dir` configuration allows the new backend to read existing agent workspace data.

| Feature | Legacy (v1) | Edict v2 |
| :--- | :--- | :--- |
| **Storage** | `tasks_source.json` | PostgreSQL (JSONB) |
| **Communication** | File Polling (15s) | Redis Streams (Instant) |
| **State Machine** | Implicit / Script-based | Explicit `TaskState` Enum |
| **Frontend** | JQuery / Static HTML | React / TypeScript |

**Sources:** [edict/backend/app/config.py:35-37](), [edict/backend/app/models/task.py:148-189]()

---

### Related Child Pages
*   [FastAPI Backend and API Routes](#10.1)
*   [Redis Event Bus and Worker Architecture](#10.2)
*   [Notification Channels](#10.3)
*   [Database Schema and Migrations](#10.4)
*   [React Frontend (edict/frontend)](#10.5)

---

# Page: FastAPI Backend and API Routes

# FastAPI Backend and API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edict/backend/app/api/events.py](edict/backend/app/api/events.py)
- [edict/backend/app/api/legacy.py](edict/backend/app/api/legacy.py)
- [edict/backend/app/api/tasks.py](edict/backend/app/api/tasks.py)
- [edict/backend/app/api/websocket.py](edict/backend/app/api/websocket.py)
- [edict/backend/app/config.py](edict/backend/app/config.py)

</details>



The Edict v2 backend is built on **FastAPI**, providing a high-performance, asynchronous REST and WebSocket API. It serves as the orchestration layer between the React frontend and the underlying event-driven architecture powered by PostgreSQL and Redis. The backend manages the task lifecycle, persists audit logs, and relays real-time events to connected clients.

## Application Architecture

The application is configured using **Pydantic Settings**, which loads environment variables from a `.env` file or the system environment. This configuration includes database connection strings, Redis URLs, and thresholds for task scheduling.

### Backend Configuration Data Flow
The following diagram illustrates how configuration flows from environment variables into the FastAPI application and its service dependencies.

**Title: Configuration and Service Initialization**
```mermaid
graph TD
    ENV[".env / Shell Env"] --> |"Load"| SETTINGS["Settings Class"]
    SETTINGS --> |"postgres_url"| DB["SQLAlchemy AsyncEngine"]
    SETTINGS --> |"redis_url"| BUS["EventBus (Redis)"]
    SETTINGS --> |"stall_threshold_sec"| SCHED["Task Scheduler"]
    
    subgraph "edict/backend/app"
        SETTINGS
        DB
        BUS
    end
```
**Sources:** [edict/backend/app/config.py:11-49](), [edict/backend/app/config.py:81-83]()

## API Route Structure

The API is organized into functional modules, each handled by a dedicated FastAPI `APIRouter`.

### 1. Task Management (`/api/tasks`)
This is the primary endpoint for task CRUD operations and state transitions. It interacts with the `TaskService` to ensure that every change is persisted in PostgreSQL and broadcasted to the Redis event bus.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/tasks` | `GET` | List tasks with filters for `state`, `assignee_org`, and `priority`. |
| `/api/tasks` | `POST` | Create a new task. Returns `task_id` and `trace_id`. |
| `/api/tasks/{task_id}` | `GET` | Retrieve full details of a specific task. |
| `/api/tasks/{task_id}/transition` | `POST` | Manually trigger a state transition (e.g., from `TODO` to `PROGRESS`). |
| `/api/tasks/{task_id}/dispatch` | `POST` | Manually route a task to a specific agent. |
| `/api/tasks/{task_id}/progress` | `POST` | Append a progress log entry from an agent or system. |

**Sources:** [edict/backend/app/api/tasks.py:84-203]()

### 2. Event Audit and Streams (`/api/events`)
Provides visibility into the event-driven backbone of the system. It allows querying historical events stored in the database and inspecting the live Redis Stream status.

*   **List Events:** Supports filtering by `trace_id` (to see the history of a specific request) or `topic`. [edict/backend/app/api/events.py:20-54]()
*   **Stream Info:** Fetches metadata from Redis Streams using `bus.stream_info(topic)`. [edict/backend/app/api/events.py:57-62]()
*   **Topic Discovery:** Lists available topics such as `task.created`, `task.stalled`, and `agent.thoughts`. [edict/backend/app/api/events.py:65-87]()

### 3. Legacy Compatibility (`/api/legacy`)
To support existing CLI tools like `kanban_update.py` that use custom IDs (e.g., `JJC-2024-001`), the backend provides a mapping layer. It searches for tasks by checking the `tags` array or the `meta.legacy_id` JSONB field in PostgreSQL.

**Sources:** [edict/backend/app/api/legacy.py:21-34](), [edict/backend/app/api/legacy.py:51-115]()

## Real-time Communication (WebSockets)

The backend replaces the legacy 5-second HTTP polling mechanism with a **Redis Pub/Sub** powered WebSocket system.

### WebSocket Data Flow
This diagram shows how internal system events are bridged to the frontend UI in real-time.

**Title: Real-time Event Relay (Code Entity Mapping)**
```mermaid
graph LR
    subgraph "Backend Services"
        TS["TaskService"] --> |"publish()"| EB["EventBus"]
        EB --> |"PUBLISH"| REDIS[("Redis Pub/Sub")]
    end

    subgraph "edict/backend/app/api/websocket.py"
        REDIS --> |"psubscribe"| WS_END["websocket_endpoint"]
        WS_END --> |"_relay_events"| RELAY["_relay_events()"]
        RELAY --> |"ws.send_json()"| CLIENT["Browser WebSocket"]
    end
```
**Sources:** [edict/backend/app/api/websocket.py:26-55](), [edict/backend/app/api/websocket.py:58-78]()

### Connection Management
*   **Global Stream (`/ws`):** Subscribes to the pattern `edict:pubsub:*` and relays every event in the system to the client. [edict/backend/app/api/websocket.py:39]()
*   **Task-Specific Stream (`/ws/task/{task_id}`):** Filters events on the server side, only sending messages where the `payload.task_id` matches the requested ID. This reduces bandwidth for detail-view pages. [edict/backend/app/api/websocket.py:103-132]()
*   **Heartbeat:** Clients can send a `{"type": "ping"}` message to keep the connection alive, to which the server responds with `pong`. [edict/backend/app/api/websocket.py:87-88]()

## Lifespan and Dependency Injection

The application uses FastAPI's dependency injection to manage resources:

1.  **Database Sessions:** The `get_db` dependency provides an `AsyncSession` for SQLAlchemy, ensuring sessions are closed after the request. [edict/backend/app/api/tasks.py:75-79]()
2.  **Event Bus:** The `get_event_bus` function returns a singleton instance of the `EventBus` which maintains the connection to Redis. [edict/backend/app/api/tasks.py:78](), [edict/backend/app/api/websocket.py:17]()

### Implementation of TaskService
The `TaskService` is the core business logic class used by the routes. It encapsulates complex operations like `transition_state`, which involves:
1. Validating the state transition.
2. Updating the `Task` model in PostgreSQL.
3. Creating an `Event` record for auditing.
4. Publishing a `TOPIC_TASK_STATUS` event to the bus.

**Sources:** [edict/backend/app/api/tasks.py:152-173](), [edict/backend/app/api/legacy.py:61-72]()

---

# Page: Redis Event Bus and Worker Architecture

# Redis Event Bus and Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/demo_data/openclaw.json](docker/demo_data/openclaw.json)
- [edict/Dockerfile](edict/Dockerfile)
- [edict/alembic.ini](edict/alembic.ini)
- [edict/backend/app/models/task.py](edict/backend/app/models/task.py)
- [edict/backend/app/services/event_bus.py](edict/backend/app/services/event_bus.py)
- [edict/backend/app/services/task_service.py](edict/backend/app/services/task_service.py)
- [edict/backend/app/workers/dispatch_worker.py](edict/backend/app/workers/dispatch_worker.py)
- [edict/backend/app/workers/orchestrator_worker.py](edict/backend/app/workers/orchestrator_worker.py)
- [edict/backend/app/workers/outbox_relay.py](edict/backend/app/workers/outbox_relay.py)
- [edict/docker-compose.yml](edict/docker-compose.yml)
- [edict/frontend/nginx.conf](edict/frontend/nginx.conf)
- [edict/frontend/vite.config.ts](edict/frontend/vite.config.ts)
- [edict/migration/env.py](edict/migration/env.py)
- [edict/migration/migrate_json_to_pg.py](edict/migration/migrate_json_to_pg.py)

</details>



This page documents the event-driven backbone of the Edict v2 system. It details how Redis Streams are used to facilitate communication between the FastAPI backend and asynchronous workers, ensuring reliable task execution and state management.

## Architecture Overview

The Edict v2 backend transitions from a polling-based legacy system to a robust event-driven architecture. It utilizes **Redis Streams** as the central event bus, providing "at-least-once" delivery guarantees through consumer groups and acknowledgement (ACK) mechanisms [edict/backend/app/services/event_bus.py:1-7]().

### Data Flow and Reliability
To ensure atomic consistency between the PostgreSQL database and the Redis event bus, Edict implements the **Outbox Pattern**.
1. **Transaction**: Business logic (e.g., creating a task) writes both the entity and an event record to the `outbox` table within a single database transaction [edict/backend/app/services/task_service.py:8-9]().
2. **Relay**: A dedicated `OutboxRelay` worker polls the `outbox` table and publishes events to Redis [edict/backend/app/services/task_service.py:8-9]().
3. **Consumption**: Downstream workers (`OrchestratorWorker`, `DispatchWorker`) consume these events and perform side effects [edict/backend/app/workers/orchestrator_worker.py:1-7]().

### Component Interaction Diagram
This diagram bridges the "Natural Language Space" (Business Logic) to the "Code Entity Space" (Classes and Topics).

**System Event Flow**
```mermaid
graph TD
    subgraph "Database Space"
        TS["TaskService"] -- "1. Atomic Write" --> DB[("PostgreSQL (Task + OutboxEvent)")]
    end

    subgraph "Relay Space"
        OR["OutboxRelay"] -- "2. Poll & Publish" --> EB["EventBus (Redis Streams)"]
    end

    subgraph "Event Bus (Redis Topics)"
        T1["TOPIC_TASK_CREATED"]
        T2["TOPIC_TASK_STATUS"]
        T3["TOPIC_TASK_DISPATCH"]
    end

    EB --> T1
    EB --> T2
    EB --> T3

    subgraph "Worker Space"
        OW["OrchestratorWorker"] -- "Listens to" --> T1
        OW -- "Listens to" --> T2
        DW["DispatchWorker"] -- "Listens to" --> T3
    end

    OW -- "Publishes" --> T3
    DW -- "Executes" --> OC["OpenClaw CLI Agent"]
```
Sources: [edict/backend/app/services/task_service.py:31-102](), [edict/backend/app/services/event_bus.py:21-33](), [edict/backend/app/workers/orchestrator_worker.py:70-74](), [edict/backend/app/workers/dispatch_worker.py:1-13]()

---

## Redis Event Bus (`EventBus`)

The `EventBus` class provides a high-level wrapper around Redis Streams operations. It handles connection management, event serialization, and consumer group orchestration.

### Key Topic Constants
Standard topics defined in [edict/backend/app/services/event_bus.py:21-37]():

| Constant | Redis Stream Key | Purpose |
| :--- | :--- | :--- |
| `TOPIC_TASK_CREATED` | `edict:stream:task.created` | Triggered when a new task is inserted. |
| `TOPIC_TASK_STATUS` | `edict:stream:task.status` | Triggered on any valid `TaskState` transition. |
| `TOPIC_TASK_DISPATCH` | `edict:stream:task.dispatch` | Request for an AI Agent to execute a task. |
| `TOPIC_TASK_STALLED` | `edict:stream:task.stalled` | Emitted when a task has no activity for >10 mins. |
| `TOPIC_AGENT_HEARTBEAT`| `edict:stream:agent.heartbeat`| Real-time status of active agents. |

### Core Functions
- `publish()`: Uses `XADD` to append an event to a stream and simultaneously publishes to a Redis Pub/Sub channel for WebSocket clients [edict/backend/app/services/event_bus.py:73-104]().
- `consume_multi()`: Uses `XREADGROUP` to poll multiple topics simultaneously, enabling efficient worker loops [edict/backend/app/services/event_bus.py:194-207]().
- `claim_stale()`: Uses `XAUTOCLAIM` to recover events that were delivered to a consumer but never ACKed (e.g., if a worker crashed) [edict/backend/app/services/event_bus.py:160-183]().

Sources: [edict/backend/app/services/event_bus.py:21-183]()

---

## Orchestrator Worker (`OrchestratorWorker`)

The `OrchestratorWorker` acts as the system's "Brain." It manages the `TaskState` machine and determines which agent should handle a task next.

### State Machine Logic
When the Orchestrator receives a `task.status` event, it maps the `TaskState` to the appropriate agent using `STATE_AGENT_MAP` [edict/backend/app/workers/orchestrator_worker.py:185-198]().

| Task State | Target Agent (`STATE_AGENT_MAP`) | Source |
| :--- | :--- | :--- |
| `Taizi` | `taizi` | [edict/backend/app/models/task.py:57]() |
| `Zhongshu` | `zhongshu` | [edict/backend/app/models/task.py:58]() |
| `Menxia` | `menxia` | [edict/backend/app/models/task.py:59]() |
| `Assigned` | `shangshu` (or Ministry) | [edict/backend/app/models/task.py:60]() |
| `Review` | `shangshu` | [edict/backend/app/models/task.py:61]() |

### Stalled Task Recovery
The worker runs a background loop `_stall_check_loop()` every 60 seconds [edict/backend/app/workers/orchestrator_worker.py:49-93](). If a task in a non-terminal state exceeds the `STALL_THRESHOLD_SEC` (default 600s), it publishes a `TOPIC_TASK_STALLED` event [edict/backend/app/workers/orchestrator_worker.py:50-164]().

**Escalation Path**: If a task is stalled, the system attempts to revert it to a higher organizational level for re-planning (e.g., `Doing` -> `Assigned` -> `Menxia`) [edict/backend/app/workers/orchestrator_worker.py:53-59]().

Sources: [edict/backend/app/workers/orchestrator_worker.py:1-68](), [edict/backend/app/models/task.py:15-64]()

---

## Dispatch Worker (`DispatchWorker`)

The `DispatchWorker` is the "Hands" of the system. It consumes `TOPIC_TASK_DISPATCH` events and executes the actual AI agent logic via the OpenClaw CLI [edict/backend/app/workers/dispatch_worker.py:1-13]().

### Execution Flow
1. **Context Building**: The worker assembles a rich prompt by combining:
    - **SOUL**: Global, Group, and Agent-specific instructions (`GLOBAL.md`, `liubu.md`, `SOUL.md`) [edict/backend/app/workers/dispatch_worker.py:76-95]().
    - **Memory**: Relevant shared rules and agent-specific memories from JSON files [edict/backend/app/workers/dispatch_worker.py:186-220]().
    - **Task Context**: Current status, description, todos, and recent flow logs [edict/backend/app/workers/dispatch_worker.py:98-144]().
2. **Subprocess Execution**: It invokes the OpenClaw agent using `subprocess.run` [edict/backend/app/workers/dispatch_worker.py:10-22]().
3. **ACK**: Only after the agent process completes (successfully or with a handled error) is the Redis event ACKed [edict/backend/app/workers/dispatch_worker.py:12]().

### Agent Workspace Mapping
The worker resolves agent workspaces based on the configuration found in `openclaw.json` [docker/demo_data/openclaw.json:1-17]().

**Agent Dispatch Mapping**
```mermaid
graph LR
    subgraph "Redis Dispatch Topic"
        EV["Event: task.dispatch"]
    end

    subgraph "DispatchWorker Class"
        BC["_build_agent_context"]
        BS["_build_soul_context"]
        BM["_build_memory_context"]
        EX["Subprocess Execution"]
    end

    EV --> BC
    BC --> BS
    BC --> BM
    BS --> EX
    BM --> EX

    subgraph "Filesystem / OpenClaw"
        OC["openclaw agent --agent {id}"]
        WS["/app/.openclaw/workspace-{id}"]
        SL["SOUL.md"]
    end

    EX -- "Invokes" --> OC
    OC -- "Uses" --> WS
    WS -- "Reads" --> SL
```
Sources: [edict/backend/app/workers/dispatch_worker.py:76-220](), [docker/demo_data/openclaw.json:1-17](), [edict/Dockerfile:35-44]()

---

## Error Handling and Recovery

### Consumer Groups
Both workers use named consumer groups (`orchestrator` and `dispatcher`) [edict/backend/app/workers/orchestrator_worker.py:40](), [edict/backend/app/workers/dispatch_worker.py:40](). This allows for:
- **Load Balancing**: Multiple instances of the same worker can share the load of a single topic.
- **Persistence**: Redis tracks which messages have been delivered to which group.

### Pending Event Recovery
On startup, workers call `_recover_pending()` [edict/backend/app/workers/orchestrator_worker.py:109-119](). This uses `claim_stale` to identify events that were previously sent to a consumer that subsequently disconnected without sending an ACK. This ensures that even if a Docker container is killed during an agent's execution, the task will be re-dispatched upon restart [edict/backend/app/workers/orchestrator_worker.py:12-15]().

Sources: [edict/backend/app/workers/orchestrator_worker.py:12-119](), [edict/backend/app/services/event_bus.py:1-7]()

---

# Page: Notification Channels

# Notification Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edict/backend/app/channels/__init__.py](edict/backend/app/channels/__init__.py)
- [edict/backend/app/channels/base.py](edict/backend/app/channels/base.py)
- [edict/backend/app/channels/discord.py](edict/backend/app/channels/discord.py)
- [edict/backend/app/channels/feishu.py](edict/backend/app/channels/feishu.py)
- [edict/backend/app/channels/qq.py](edict/backend/app/channels/qq.py)
- [edict/backend/app/channels/slack.py](edict/backend/app/channels/slack.py)
- [edict/backend/app/channels/telegram.py](edict/backend/app/channels/telegram.py)
- [edict/backend/app/channels/webhook.py](edict/backend/app/channels/webhook.py)
- [edict/backend/app/channels/wecom.py](edict/backend/app/channels/wecom.py)

</details>



The Edict system includes a pluggable notification subsystem designed to provide real-time updates across various enterprise and social communication platforms. This system abstracts the complexity of different messaging protocols (JSON payloads, Markdown flavors, and authentication schemes) into a unified interface.

## System Architecture

The notification system is built on a provider-based architecture. Every supported platform implements a common protocol, allowing the core engine to dispatch notifications without concern for the underlying delivery mechanism.

### Class Hierarchy and Protocol
The foundation of the system is the `NotificationChannel` protocol, which defines the mandatory interface for all integration providers [edict/backend/app/channels/base.py:7-22]().

| Attribute / Method | Description |
|:---|:---|
| `name` | Internal unique identifier (e.g., "feishu", "slack") [edict/backend/app/channels/base.py:8]() |
| `label` | Human-readable display name for the UI [edict/backend/app/channels/base.py:9]() |
| `icon` | Emoji or icon representation [edict/backend/app/channels/base.py:10]() |
| `allowed_domains` | Security whitelist for webhook URLs [edict/backend/app/channels/base.py:12]() |
| `validate_webhook()` | Method to verify if a URL is valid for the specific provider [edict/backend/app/channels/base.py:16]() |
| `send()` | Core execution method to dispatch the message payload [edict/backend/app/channels/base.py:21]() |

### Data Flow: Notification Dispatch
The following diagram illustrates how a notification request moves from the internal system to an external provider.

**Notification Dispatch Sequence**
```mermaid
sequenceDiagram
    participant App as "System Orchestrator"
    participant Registry as "edict.backend.app.channels.CHANNELS"
    participant Provider as "NotificationChannel Implementation"
    participant API as "External Platform API"

    App->>Registry: get_channel(channel_type)
    Registry-->>App: Return Class (e.g., FeishuChannel)
    App->>Provider: validate_webhook(url)
    Provider-->>App: boolean
    alt is valid
        App->>Provider: send(webhook, title, content, url)
        Provider->>Provider: Format Payload (JSON/Markdown)
        Provider->>API: urllib.request.urlopen(Request)
        API-->>Provider: HTTP Status
        Provider-->>App: success/failure
    end
```
**Sources:** [edict/backend/app/channels/__init__.py:15-27](), [edict/backend/app/channels/base.py:14-22]()

## Implementation Details

### Channel Registry
The `CHANNELS` dictionary in the package root acts as the central registry for all available integrations [edict/backend/app/channels/__init__.py:15-23]().

| ID | Class Name | Target Platform |
|:---|:---|:---|
| `feishu` | `FeishuChannel` | ByteDance Feishu / Lark |
| `wecom` | `WecomChannel` | Tencent WeCom (Enterprise WeChat) |
| `telegram` | `TelegramChannel` | Telegram Bot API |
| `discord` | `DiscordChannel` | Discord Webhooks |
| `slack` | `SlackChannel` | Slack Incoming Webhooks |
| `qq` | `QQChannel` | QQ Bot (Open Platform) |
| `webhook` | `WebhookChannel` | Custom HTTP Integrations |

**Sources:** [edict/backend/app/channels/__init__.py:15-23]()

### Specialized Provider Logic

#### 1. Feishu (Interactive Cards)
The `FeishuChannel` utilizes the "interactive" message type. It constructs a card with a blue header template and supports Markdown (`lark_md`) for the body [edict/backend/app/channels/feishu.py:26-49]().
- **Domain Whitelist:** `open.feishu.cn`, `open.larksuite.com` [edict/backend/app/channels/feishu.py:16]()

#### 2. QQ Bot (Token Management)
The `QQChannel` is the most complex implementation as it requires OAuth2 token handling. It includes a `_token_cache` with a 7200s TTL and a `_token_lock` to prevent race conditions during refresh [edict/backend/app/channels/qq.py:14-24]().
- **Auth Modes:** Supports both direct `access_token` and `appid`/`secret` pairs passed via query parameters [edict/backend/app/channels/qq.py:51-67]().
- **Endpoint:** `api.sgroup.qq.com` [edict/backend/app/channels/qq.py:88]()

#### 3. Discord (Embeds)
`DiscordChannel` maps notifications to Discord "Embeds", allowing for structured data and color-coding (defaulting to color `5814783`) [edict/backend/app/channels/discord.py:27-34]().

### Security and Validation
To prevent SSRF (Server-Side Request Forgery) and configuration errors, the `NotificationChannel` base class provides utility methods:
- `_validate_url_scheme`: Enforces `https://` [edict/backend/app/channels/base.py:25-26]().
- `_extract_domain`: Parses the netloc using `urllib.parse` [edict/backend/app/channels/base.py:29-33]().

Individual channels override `validate_webhook` to check against their specific `allowed_domains` [edict/backend/app/channels/telegram.py:19-23](), [edict/backend/app/channels/slack.py:19-23]().

**Entity Mapping: Code to Logic**
```mermaid
graph TD
    subgraph "Logic Space"
        Auth["Token Management"]
        Format["Payload Formatting"]
        Net["Network Dispatch"]
    end

    subgraph "Code Entity Space"
        QQ["QQChannel._get_access_token"]
        Base["NotificationChannel.send"]
        Feishu["FeishuChannel.send"]
        Web["WebhookChannel.send"]
    end

    QQ --> Auth
    Feishu --> Format
    Web --> Format
    Base --> Net
    
    style Auth stroke-dasharray: 5 5
    style Format stroke-dasharray: 5 5
    style Net stroke-dasharray: 5 5
```
**Sources:** [edict/backend/app/channels/qq.py:18-45](), [edict/backend/app/channels/feishu.py:26-53](), [edict/backend/app/channels/webhook.py:23-35]()

## Integration Interface
The system provides helper functions to expose channel metadata to the frontend or other services:

- `get_channel_info()`: Returns a list of dictionaries containing `id`, `label`, `icon`, and `placeholder` for UI rendering [edict/backend/app/channels/__init__.py:34-43]().
- `get_channel()`: Safely retrieves a channel class by its string ID [edict/backend/app/channels/__init__.py:26-27]().

**Sources:** [edict/backend/app/channels/__init__.py:26-43]()

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/demo_data/openclaw.json](docker/demo_data/openclaw.json)
- [edict/backend/app/db.py](edict/backend/app/db.py)
- [edict/backend/app/models/task.py](edict/backend/app/models/task.py)
- [edict/backend/app/services/event_bus.py](edict/backend/app/services/event_bus.py)
- [edict/backend/app/services/task_service.py](edict/backend/app/services/task_service.py)
- [edict/backend/app/workers/orchestrator_worker.py](edict/backend/app/workers/orchestrator_worker.py)
- [edict/migration/migrate_json_to_pg.py](edict/migration/migrate_json_to_pg.py)
- [edict/migration/versions/001_initial.py](edict/migration/versions/001_initial.py)

</details>



This page documents the PostgreSQL database architecture, the Alembic migration system, and the data transition path from the legacy JSON-based storage to the event-driven SQL backend.

## Data Model Architecture

The Edict v2 backend utilizes a relational schema to enforce the state machine rules and provide reliable persistence for task flows, agent thoughts, and audit logs. The core of the system is the `tasks` table, which maintains compatibility with legacy fields while introducing structured columns for the new event-driven orchestrator.

### Core Entities and Relationships

The following diagram maps the logical system components to their respective SQLAlchemy models and database tables.

**System to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task (The Imperial Decree)"]
        History["Flow History"]
        Checklist["Todo List"]
        AgentLogic["Agent Internal Reasoning"]
        Audit["Audit Trail"]
    end

    subgraph "Code Entity Space (app.models)"
        T["Task Class [app.models.task:86-131]"]
        TO["OutboxEvent Class [app.models.outbox:19-19]"]
        TR["TaskState Enum [app.models.task:15-30]"]
    end

    subgraph "Database Space (PostgreSQL)"
        DB_T[("tasks table")]
        DB_E[("events table")]
        DB_TH[("thoughts table")]
        DB_TD[("todos table")]
    end

    Task --> T
    History --> T
    Checklist --> DB_TD
    AgentLogic --> DB_TH
    Audit --> TO

    T --> DB_T
    TO --> DB_E
    TR -.-> T
```
Sources: [edict/backend/app/models/task.py:15-131](), [edict/backend/app/models/task.py:86-131](), [edict/migration/versions/001_initial.py:21-113]()

### The Task Model

The `Task` model represents the central unit of work in the system. It uses a `UUID` as a primary key and includes a `trace_id` for cross-system event correlation.

| Field | Type | Description |
| :--- | :--- | :--- |
| `task_id` | `UUID` | Primary Key [edict/backend/app/models/task.py:91]() |
| `trace_id` | `String(64)` | Linkage ID for event tracing [edict/backend/app/models/task.py:92]() |
| `state` | `Enum(TaskState)` | Current position in the Three Departments lifecycle [edict/backend/app/models/task.py:96-101]() |
| `flow_log` | `JSONB` | Audit trail of state transitions [edict/backend/app/models/task.py:116]() |
| `progress_log`| `JSONB` | Execution updates from agents [edict/backend/app/models/task.py:117]() |
| `meta` | `JSONB` | Extensible metadata and legacy field overflow [edict/backend/app/models/task.py:105]() |

Sources: [edict/backend/app/models/task.py:86-131]()

## State Machine Implementation

The database schema enforces the task lifecycle through the `TaskState` enumeration and the `STATE_TRANSITIONS` mapping.

**State Transition Logic Flow**

```mermaid
stateDiagram-v2
    [*] --> Taizi: create_task()
    Taizi --> Zhongshu: Drafted
    Zhongshu --> Menxia: Planned
    Zhongshu --> Blocked: Impossible
    Menxia --> Assigned: Approved
    Menxia --> Zhongshu: Rejected
    Assigned --> Doing: Dispatched
    Doing --> Review: Finished
    Review --> Done: Verified
    Review --> Menxia: Vetoed
    Done --> [*]
    
    note right of Taizi: Initial State
    note right of Doing: Execution by Six Ministries
```

### Transactional Integrity and Outbox Pattern

To ensure that database updates and event notifications are atomic, the `TaskService` uses the **Transactional Outbox Pattern**. When a state transition occurs:
1. The `Task` record is updated using `SELECT FOR UPDATE` to prevent race conditions [edict/backend/app/services/task_service.py:117-119]().
2. A new entry is written to the `OutboxEvent` (stored in the `events` table) within the **same database transaction** [edict/backend/app/services/task_service.py:151-166]().
3. The transaction is committed [edict/backend/app/services/task_service.py:168]().
4. An external `OutboxRelay` worker subsequently reads the `events` table and publishes to Redis Streams.

Sources: [edict/backend/app/services/task_service.py:108-170](), [edict/backend/app/models/task.py:34-54]()

## Migrations and Setup

### Alembic Migration Setup

The project uses Alembic for version control of the PostgreSQL schema. The initial schema defines the four primary tables: `tasks`, `events`, `thoughts`, and `todos`.

*   **Initial Migration:** `001_initial.py` creates the base tables and sets up GIN indexes for JSONB fields like `tags` to allow efficient searching [edict/migration/versions/001_initial.py:21-58]().
*   **Database Engine:** The system uses `SQLAlchemy` with the `asyncpg` driver for non-blocking I/O [edict/backend/app/db.py:14-20]().

### JSON-to-Postgres Migration

For users migrating from the legacy file-based system (`tasks_source.json`), a specialized migration script is provided.

**Migration Data Flow**

```mermaid
graph LR
    subgraph "Legacy Space"
        JSON[("tasks_source.json")]
    end

    subgraph "Migration Script [migrate_json_to_pg.py]"
        Parse["parse_old_task()"]
        Map["STATE_MAP"]
    end

    subgraph "New Backend Space"
        PG[("PostgreSQL DB")]
    end

    JSON --> Parse
    Parse --> Map
    Map --> PG
```

The script `migrate_json_to_pg.py` performs the following steps:
1.  **Parsing:** Converts legacy keys (e.g., `updatedAt`, `official`) to the new schema format [edict/migration/migrate_json_to_pg.py:55-104]().
2.  **State Mapping:** Maps legacy strings to `TaskState` enums [edict/migration/migrate_json_to_pg.py:37-52]().
3.  **Deduplication:** Checks the `tags` field for the legacy ID to prevent duplicate imports [edict/migration/migrate_json_to_pg.py:144-151]().

Sources: [edict/migration/migrate_json_to_pg.py:1-165](), [edict/backend/app/db.py:1-48]()

## Key Database Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `get_db()` | `app.db:30` | Dependency for FastAPI to provide async sessions [edict/backend/app/db.py:30-42]() |
| `create_task()` | `app.services.task_service:39` | Atomically creates task and outbox event [edict/backend/app/services/task_service.py:39-104]() |
| `transition_state()` | `app.services.task_service:108` | Handles state changes with row-level locking [edict/backend/app/services/task_service.py:108-170]() |
| `org_for_state()` | `app.models.task:143` | Static helper to determine the responsible organization for a state [edict/backend/app/models/task.py:143-146]() |

Sources: [edict/backend/app/db.py:30-42](), [edict/backend/app/services/task_service.py:39-170](), [edict/backend/app/models/task.py:143-146]()

---

# Page: React Frontend (edict/frontend)

# React Frontend (edict/frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/dist/assets/index-DQ-p_wPk.js](dashboard/dist/assets/index-DQ-p_wPk.js)
- [dashboard/dist/index.html](dashboard/dist/index.html)
- [edict/frontend/src/App.tsx](edict/frontend/src/App.tsx)
- [edict/frontend/src/api.ts](edict/frontend/src/api.ts)
- [edict/frontend/src/components/CourtDiscussion.tsx](edict/frontend/src/components/CourtDiscussion.tsx)
- [edict/frontend/src/components/ModelConfig.tsx](edict/frontend/src/components/ModelConfig.tsx)
- [edict/frontend/src/components/SessionsPanel.tsx](edict/frontend/src/components/SessionsPanel.tsx)
- [edict/frontend/src/components/TaskModal.tsx](edict/frontend/src/components/TaskModal.tsx)
- [edict/frontend/src/index.css](edict/frontend/src/index.css)
- [edict/frontend/src/store.ts](edict/frontend/src/store.ts)
- [edict/frontend/src/time.ts](edict/frontend/src/time.ts)

</details>



The Edict (三省六部) frontend is a modern single-page application (SPA) built with **React**, **TypeScript**, and **Vite**. It serves as the "Imperial Control Tower" (总控台), providing a real-time visualization of the multi-agent task pipeline, agent configurations, and the "Court Discussion" interactive simulation.

## Architecture and Data Flow

The frontend operates on a **polling-based architecture** [edict/frontend/src/store.ts:3-4](). It synchronizes state with the `dashboard/server.py` backend every 5 seconds to reflect the current status of tasks and agents across the system.

### State Management (Zustand)
Global state is managed using **Zustand** [edict/frontend/src/store.ts:6](). The store handles:
*   **Polling Lifecycle**: Managing the `setInterval` loop for fetching `liveStatus`, `agentConfig`, and `officialsStats` [edict/frontend/src/store.ts:250-280]().
*   **Navigation**: Tracking the `activeTab` (e.g., `edicts`, `court`, `monitor`) [edict/frontend/src/store.ts:220]().
*   **Modals**: Managing the visibility and target ID for the task detail view (`modalTaskId`) [edict/frontend/src/store.ts:221]().

### API Interaction
The `api.ts` module encapsulates all HTTP interactions with the backend [edict/frontend/src/api.ts:27](). It uses the `VITE_API_URL` environment variable for development, defaulting to the same origin in production [edict/frontend/src/api.ts:6]().

### Component Hierarchy
The UI is organized into a primary `App` wrapper that renders specialized panels based on the active tab.

| Component | Purpose | Key Logic |
| :--- | :--- | :--- |
| `EdictBoard` | Kanban-style view of major tasks | Filters tasks using `isEdict` [edict/frontend/src/store.ts:60-62]() |
| `MonitorPanel` | Real-time agent status and heartbeat | Visualizes agent "Official" status [edict/frontend/src/store.ts:103-115]() |
| `TaskModal` | Deep-dive into a specific task | Fetches `taskActivity` and `schedulerState` [edict/frontend/src/components/TaskModal.tsx:64-82]() |
| `CourtDiscussion` | Multi-agent interactive discussion | Manages `courtDiscussAdvance` cycles [edict/frontend/src/components/CourtDiscussion.tsx:142-206]() |

**Sources:** [edict/frontend/src/store.ts:1-30](), [edict/frontend/src/api.ts:1-27](), [edict/frontend/src/App.tsx:84-93]()

## Task Pipeline Visualization

The system uses a 8-stage pipeline (`PIPE`) to represent the lifecycle of a task as it moves through the Three Departments and Six Ministries.

### Pipeline Stages
The `PIPE` constant defines the visual sequence:
1.  **Inbox** (皇上 - 下旨) [edict/frontend/src/store.ts:22]()
2.  **Taizi** (太子 - 分拣) [edict/frontend/src/store.ts:23]()
3.  **Zhongshu** (中书省 - 起草) [edict/frontend/src/store.ts:24]()
4.  **Menxia** (门下省 - 审议) [edict/frontend/src/store.ts:25]()
5.  **Assigned** (尚书省 - 派发) [edict/frontend/src/store.ts:26]()
6.  **Doing** (六部 - 执行) [edict/frontend/src/store.ts:27]()
7.  **Review** (尚书省 - 汇总) [edict/frontend/src/store.ts:28]()
8.  **Done** (回奏 - 完成) [edict/frontend/src/store.ts:29]()

### State Mapping
The `PIPE_STATE_IDX` maps internal task states to these 8 visual nodes [edict/frontend/src/store.ts:32-35](). For example, both `Blocked` and `Cancelled` states map to index 5 (`Doing`) to show where the execution halted [edict/frontend/src/store.ts:34]().

**Diagram: UI Pipeline to Code State Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (UI Labels)"
        A["太子分拣"]
        B["中书起草"]
        C["门下审议"]
        D["执行中"]
    end

    subgraph "Code Entity Space (edict/frontend/src/store.ts)"
        A --- S1["state: 'Taizi'"]
        B --- S2["state: 'Zhongshu'"]
        C --- S3["state: 'Menxia'"]
        D --- S4["state: 'Doing'"]
        
        S1 --> IDX1["PIPE_STATE_IDX: 1"]
        S2 --> IDX2["PIPE_STATE_IDX: 2"]
        S3 --> IDX3["PIPE_STATE_IDX: 3"]
        S4 --> IDX4["PIPE_STATE_IDX: 5"]
    end
```
**Sources:** [edict/frontend/src/store.ts:21-47]()

## Interactive Components

### Task Detail Modal (`TaskModal`)
The `TaskModal` is the primary interface for manual intervention. It provides:
*   **Activity Logs**: Real-time polling of `api.taskActivity` [edict/frontend/src/components/TaskModal.tsx:67]().
*   **Manual Overrides**: Buttons to trigger `api.advanceState` (Manual Advance), `api.reviewAction` (Approve/Reject), and `api.taskAction` (Stop/Cancel) [edict/frontend/src/components/TaskModal.tsx:124-173]().
*   **Scheduler Control**: Interface for `schedulerRetry`, `schedulerEscalate`, and `schedulerRollback` when a task is stalled [edict/frontend/src/components/TaskModal.tsx:175-204]().

### Court Discussion (`CourtDiscussion`)
A specialized simulation environment where users can select up to 8 agents to discuss a topic [edict/frontend/src/components/CourtDiscussion.tsx:119]().
*   **Layout**: Uses `COURT_POSITIONS` to map agent IDs to X/Y coordinates on a virtual "Court" map [edict/frontend/src/components/CourtDiscussion.tsx:31-39]().
*   **Interaction**: Users (acting as the Emperor) can send `userMessage` or `decree` to influence the AI agents' dialogue [edict/frontend/src/components/CourtDiscussion.tsx:142]().
*   **Fate Events**: A "Fate Dice" (命运骰子) feature calls `api.courtDiscussFate` to inject random environmental variables into the discussion [edict/frontend/src/components/CourtDiscussion.tsx:228-241]().

**Diagram: Court Discussion Logic Flow**
```mermaid
sequenceDiagram
    participant U as User (Emperor)
    participant C as CourtDiscussion.tsx
    participant S as store.ts (Zustand)
    participant A as api.ts (HTTP)
    participant B as Backend (server.py)

    U->>C: Select Officials & Set Topic
    C->>A: courtDiscussStart(topic, officials)
    A->>B: POST /api/court-discuss/start
    B-->>A: session_id + first_messages
    A-->>C: Set Session State
    
    loop Discussion Cycle
        U->>C: Input userMessage / decree
        C->>A: courtDiscussAdvance(session_id, userMsg, decree)
        A->>B: POST /api/court-discuss/advance
        B-->>A: new_messages + scene_note
        A-->>C: Append to messages list
        C->>C: setSpeakingId(official_id) for animation
    end
```
**Sources:** [edict/frontend/src/components/TaskModal.tsx:50-204](), [edict/frontend/src/components/CourtDiscussion.tsx:1-241]()

## Configuration and Deployment

### Model and Channel Configuration
The `ModelConfig` component allows dynamic switching of LLM models for each agent.
*   **Model Selection**: Fetches `knownModels` from the backend or uses `FALLBACK_MODELS` [edict/frontend/src/components/ModelConfig.tsx:5-16]().
*   **Persistence**: Calls `api.setModel` which triggers a Gateway restart on the backend [edict/frontend/src/components/ModelConfig.tsx:78-82]().
*   **Dispatch Channel**: Allows setting the primary notification channel (e.g., Feishu, Telegram) via `api.setDispatchChannel` [edict/frontend/src/components/ModelConfig.tsx:147]().

### Build Pipeline
The frontend is built using **Vite**. The production assets are generated into `dashboard/dist/` [dashboard/dist/index.html:1]().
*   **Entry Point**: `edict/frontend/src/main.tsx` (standard React/Vite entry).
*   **Styling**: Uses **Tailwind CSS** for utility classes and a custom `:root` variable set in `index.css` for the "Imperial" theme (dark mode with gold/purple accents) [edict/frontend/src/index.css:6-18]().

**Sources:** [edict/frontend/src/components/ModelConfig.tsx:1-156](), [edict/frontend/src/index.css:1-18](), [dashboard/dist/index.html:1-14]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [install.sh](install.sh)
- [scripts/run_loop.sh](scripts/run_loop.sh)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)
- [start.sh](start.sh)
- [uninstall.sh](uninstall.sh)

</details>



This document provides a comprehensive guide to deploying the Edict system in both development and production environments. It covers the full installation process, Docker deployment, configuration management, and troubleshooting procedures.

**Scope**: This page covers the complete deployment lifecycle from initial setup to runtime verification. For detailed step-by-step breakdown of the installation script internals, see [Installation Process (install.sh)](#11.1). For Docker-specific deployment instructions, see [Docker Deployment](#11.2). For configuration troubleshooting and API key management, see [Configuration and Troubleshooting](#11.3).

---

## Prerequisites and Dependencies

### Required Software

| Component | Version | Purpose | Verification Command |
|-----------|---------|---------|---------------------|
| **OpenClaw CLI** | Latest | Agent runtime and Gateway | `openclaw --version` |
| **Python 3** | 3.10+ | Backend scripts and dashboard server | `python3 --version` |
| **Node.js** | 18+ | Frontend build (optional) | `node --version` |
| **Git** | Any | Repository cloning | `git --version` |

### System Requirements

- **Operating System**: macOS, Linux, or Windows (WSL2).
- **Python Version**: The system specifically checks for and requires Python 3.10 or higher [start.sh:20-31]().
- **OpenClaw Initialization**: Before installing Edict, OpenClaw must be initialized to create the base directory structure at `~/.openclaw/` [docs/getting-started.md:19-23]().

**Critical**: The installation script validates the presence of `openclaw.json` at [install.sh:43-46]().

Sources: [install.sh:28-48](), [docs/getting-started.md:7-23](), [start.sh:12-31]()

---

## Deployment Methods Overview

Edict supports two primary deployment methods:

### 1. Full Installation (Recommended for Development)

Direct installation on the host system using `install.sh`.
- **Mechanism**: Creates 11 agent workspaces, registers them in `openclaw.json`, and sets up symlinks for data sharing [install.sh:92-187]().
- **Use Case**: Development, debugging, or customization of SOUL.md personality files.

### 2. Docker Deployment

Containerized deployment using pre-built images.
- **Mechanism**: Uses `docker-compose.yml` to launch a demo environment [docker-compose.yml:1-11]().
- **Use Case**: Quick demos, production isolation, or users without a local Python/Node environment.

Sources: [docs/getting-started.md:1-72](), [docker-compose.yml:1-16]()

---

## Installation Architecture

The installation process transforms a fresh OpenClaw environment into a structured imperial bureaucracy.

```mermaid
graph TB
    subgraph "Natural Language Space (Bureaucracy)"
        EMPEROR["User (The Emperor)"]
        PALACE["Imperial Palace (Edict System)"]
        MINISTRIES["Six Ministries (Execution)"]
    end

    subgraph "Code Entity Space (Implementation)"
        GATEWAY["OpenClaw Gateway<br/>(gateway.json)"]
        WORKSPACE_DIR["~/.openclaw/workspace-*<br/>(Agent Workspaces)"]
        DATA_JSON["edict/data/tasks_source.json<br/>(Imperial Record)"]
        SOUL_MD["SOUL.md<br/>(Agent Personality)"]
    end

    EMPEROR -- "Sends Task" --> GATEWAY
    GATEWAY -- "Spawns" --> WORKSPACE_DIR
    WORKSPACE_DIR -- "Reads Personality" --> SOUL_MD
    WORKSPACE_DIR -- "Updates State" --> DATA_JSON
    DATA_JSON -- "Visualized In" --> DASHBOARD["dashboard/server.py"]

    style EMPEROR stroke-dasharray: 5 5
    style MINISTRIES stroke-dasharray: 5 5
```

**Diagram: Bureaucracy to Code Mapping**

Sources: [install.sh:92-121](), [docs/getting-started.md:33-42](), [scripts/sync_from_openclaw_runtime.py:44-59]()

---

## Full Installation Process

### Step-by-Step Execution

```bash
git clone https://github.com/cft0808/edict.git
cd edict
chmod +x install.sh
./install.sh
```

### Installation Script Behavior

The `install.sh` script performs several critical mutations:

1.  **Backup**: Detects and backs up existing `workspace-*` directories to `~/.openclaw/backups/` [install.sh:51-89]().
2.  **Workspace Setup**: Creates directories for all 11 agents (taizi, zhongshu, menxia, shangshu, hubu, libu, bingbu, xingbu, gongbu, libu_hr, zaochao) and writes their `SOUL.md` files [install.sh:92-108]().
3.  **Registration**: Executes an embedded Python script to update `openclaw.json` with agent IDs and their allowed communication subagents [install.sh:131-184]().
4.  **Data Initialization**: Populates `edict/data/` with essential JSON files like `tasks_source.json` and `live_status.json` [install.sh:190-201]().
5.  **Symlinking**: Creates symbolic links inside each `workspace-agent/` directory pointing back to the central `edict/data` and `edict/scripts` folders to ensure data consistency [install.sh:226-277]().
6.  **Auth Sync**: Copies `auth-profiles.json` (API keys) from existing agents to all newly created Edict agents [install.sh:291-329]().

Sources: [install.sh:1-407]()

---

## Runtime Architecture

Once installed, the system relies on a "Sync Loop" and a "Dashboard Server" to function.

```mermaid
graph LR
    subgraph "External Input"
        FEISHU["Message Channels<br/>(Feishu/Telegram)"]
    end

    subgraph "Edict Runtime"
        LOOP["scripts/run_loop.sh<br/>(Sync Loop)"]
        SYNC_RT["sync_from_openclaw_runtime.py"]
        SYNC_STATS["sync_officials_stats.py"]
        DASH_SRV["dashboard/server.py<br/>(Port 7891)"]
    end

    subgraph "OpenClaw Engine"
        OC_GW["OpenClaw Gateway"]
        SESSIONS["Session Logs<br/>(*.jsonl)"]
    end

    FEISHU -- "Command" --> OC_GW
    OC_GW -- "Generates" --> SESSIONS
    LOOP -- "Triggers" --> SYNC_RT
    LOOP -- "Triggers" --> SYNC_STATS
    SYNC_RT -- "Parses" --> SESSIONS
    SYNC_RT -- "Updates" --> DATA["data/live_status.json"]
    DASH_SRV -- "Serves" --> DATA
```

**Diagram: System Execution Flow**

### Starting the System
The `start.sh` script provides a one-click solution to launch both the data refresh loop and the dashboard server [start.sh:1-96]().

```bash
./start.sh
```

This script:
- Resolves the correct Python binary (3.10+) [start.sh:12-31]().
- Launches `scripts/run_loop.sh` in the background [start.sh:66-67]().
- Launches `dashboard/server.py` [start.sh:77-78]().

Sources: [start.sh:1-96](), [scripts/run_loop.sh:1-91](), [scripts/sync_from_openclaw_runtime.py:1-129]()

---

## Docker Deployment

For rapid testing, a Docker Compose configuration is provided.

```yaml
services:
  sansheng-demo:
    image: cft0808/sansheng-demo:latest
    ports:
      - "7891:7891"
    environment:
      - DEMO_MODE=true
```

**Key Points**:
- **Port**: Maps `7891` for the dashboard [docker-compose.yml:8]().
- **Demo Mode**: Can be enabled via `DEMO_MODE=true` [docker-compose.yml:10]().
- **Architecture**: Supports `linux/amd64` by default; remove the platform line for ARM Mac (M1/M2/M3) [docker-compose.yml:6, 14]().

Sources: [docker-compose.yml:1-16]()

---

## Troubleshooting and Configuration

### Common Issues

1.  **API Key Errors**: "No API key found". This usually means `auth-profiles.json` failed to sync. Manual fix: `openclaw agents add taizi` then re-run `install.sh` [docs/getting-started.md:137-157]().
2.  **Stale Data**: Dashboard not updating. Ensure `run_loop.sh` is active [docs/getting-started.md:168-175]().
3.  **Gateway Failure**: Agents not responding. Restart the gateway: `openclaw gateway restart` [docs/getting-started.md:159-166]().

### Uninstallation
The `uninstall.sh` script cleanly removes agent registrations, workspaces, and optionally the local data cache [uninstall.sh:1-166]().

```bash
./uninstall.sh
```

Sources: [docs/getting-started.md:129-192](), [uninstall.sh:1-166]()

---

# Page: Installation Process (install.sh)

# Installation Process (install.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WINDOWS_INSTALL_CN.md](WINDOWS_INSTALL_CN.md)
- [agents.json](agents.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [scripts/apply_model_changes.py](scripts/apply_model_changes.py)
- [scripts/sync_from_openclaw_runtime.py](scripts/sync_from_openclaw_runtime.py)
- [scripts/utils.py](scripts/utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the `install.sh` script, which performs automated one-time setup of the Edict system. The script executes sequential phases to initialize agent workspaces, configure permissions, establish data structures, and prepare the runtime environment.

For Windows-specific installation details, refer to the `install.ps1` PowerShell implementation which mirrors the logic described here [install.ps1:1-210]().

**Sources:** [install.sh:1-407]()

---

## Overview

The `install.sh` script is a bash-based orchestration tool that transforms a fresh OpenClaw installation into a fully configured Edict system with 11 AI agents organized in the Three Departments and Six Ministries hierarchy. The script is **idempotent** with automatic backup mechanisms, allowing safe re-execution for updates or repairs [install.sh:51-89]().

### Key Responsibilities

| Responsibility | Implementation | Output |
|---------------|----------------|--------|
| **Workspace Provisioning** | Creates 11 agent workspaces under `~/.openclaw/workspace-*` [install.sh:92-108]() | 11 directories with `SOUL.md` and `skills/` folders |
| **Permission Configuration** | Modifies `openclaw.json` with agent communication matrix [install.sh:131-150]() | Updated JSON registry with `subagents.allowAgents` rules |
| **Data Architecture Setup** | Initializes `data/` directory with placeholder JSON files [install.sh:190-201]() | Shared data store accessible to all agents |
| **Resource Linking** | Creates symbolic links from workspaces to shared resources [install.sh:226-277]() | Ensures all agents read/write the same `tasks_source.json` |
| **Authentication Propagation** | Copies API keys to all agent directories [install.sh:291-329]() | Enables LLM access for all agents |
| **Runtime Initialization** | Executes sync scripts and restarts Gateway [install.sh:357-376]() | System ready for operation |

**Sources:** [install.sh:1-407]()

---

## Installation Architecture

The following diagram maps the installation phases to their implementing functions and the system components they configure:

```mermaid
graph TB
    START["./install.sh invoked"]
    
    subgraph "Phase 0: Validation"
        CHECK_DEPS["check_deps()<br/>[install.sh:28-48]"]
        BACKUP["backup_existing()<br/>[install.sh:51-89]"]
    end
    
    subgraph "Phase 1: Workspace Setup"
        CREATE_WS["create_workspaces()<br/>[install.sh:92-121]"]
        WS_DIRS["11 × ~/.openclaw/workspace-*/<br/>SOUL.md + AGENTS.md"]
    end
    
    subgraph "Phase 2: Agent Registry"
        REGISTER["register_agents()<br/>[install.sh:124-187]"]
        OC_JSON["~/.openclaw/openclaw.json<br/>agents.list[] + allowAgents[]"]
    end
    
    subgraph "Phase 3: Data Initialization"
        INIT_DATA["init_data()<br/>[install.sh:190-223]"]
        DATA_DIR["data/tasks_source.json<br/>data/live_status.json<br/>data/agent_config.json"]
    end
    
    subgraph "Phase 4: Resource Linking"
        LINK_RES["link_resources()<br/>[install.sh:226-277]"]
        SYMLINKS["workspace-*/data → REPO/data<br/>workspace-*/scripts → REPO/scripts"]
    end
    
    subgraph "Phase 5: Authentication"
        SETUP_VIS["setup_visibility()<br/>[install.sh:280-288]"]
        SYNC_AUTH["sync_auth()<br/>[install.sh:291-329]"]
        AUTH_FILES["agents/*/agent/auth-profiles.json"]
    end
    
    subgraph "Phase 7: Runtime Initialization"
        FIRST_SYNC["first_sync()<br/>[install.sh:357-366]"]
        RESTART_GW["restart_gateway()<br/>[install.sh:369-376]"]
    end
    
    READY["System Ready<br/>Gateway online<br/>11 agents registered"]
    
    START --> CHECK_DEPS
    CHECK_DEPS --> BACKUP
    BACKUP --> CREATE_WS
    CREATE_WS --> WS_DIRS
    WS_DIRS --> REGISTER
    REGISTER --> OC_JSON
    OC_JSON --> INIT_DATA
    INIT_DATA --> DATA_DIR
    DATA_DIR --> LINK_RES
    LINK_RES --> SYMLINKS
    SYMLINKS --> SETUP_VIS
    SETUP_VIS --> SYNC_AUTH
    SYNC_AUTH --> AUTH_FILES
    AUTH_FILES --> FIRST_SYNC
    FIRST_SYNC --> RESTART_GW
    RESTART_GW --> READY
```

**Sources:** [install.sh:379-390]()

---

## Phase 0: Dependency Validation and Backup

### Dependency Checks

The `check_deps()` function performs three critical validations before proceeding:

```mermaid
graph LR
    START["check_deps()"] --> CHECK_OC["command -v openclaw"]
    CHECK_OC -->|Not found| ERR1["Exit 1:<br/>Install OpenClaw first"]
    CHECK_OC -->|Found| CHECK_PY["command -v python3"]
    CHECK_PY -->|Not found| ERR2["Exit 1:<br/>Install Python 3"]
    CHECK_PY -->|Found| CHECK_CFG["Test ~/.openclaw/openclaw.json"]
    CHECK_CFG -->|Not found| ERR3["Exit 1:<br/>Run openclaw init first"]
    CHECK_CFG -->|Found| PASS["Dependencies OK"]
```

| Dependency | Validation Method | Error Exit Code | Required Action |
|-----------|------------------|----------------|-----------------|
| `openclaw` CLI | `command -v openclaw` | 1 | Install from https://openclaw.ai |
| `python3` | `command -v python3` | 1 | Install Python 3.x |
| `openclaw.json` | `[ -f "$OC_CFG" ]` | 1 | Run `openclaw` to initialize config |

**Sources:** [install.sh:28-48]()

### Automatic Backup System

The `backup_existing()` function creates timestamped backups if any `workspace-*` directories exist [install.sh:51-54]():

1. **Detection**: Checks for existing directories: `for d in "$AGENTS_DIR"/workspace-*/` [install.sh:57-62]().
2. **Execution**: Creates backup directory `$OC_HOME/backups/pre-install-$(date +%Y%m%d-%H%M%S)` [install.sh:53-66]().
3. **Contents**: Copies all workspaces, the `openclaw.json` config, and the `agents/` registration metadata [install.sh:69-85]().

**Sources:** [install.sh:51-89]()

---

## Phase 1: Workspace Creation

### Agent List and Directory Structure

The `create_workspaces()` function initializes 11 workspaces for the following agents: `taizi`, `zhongshu`, `menxia`, `shangshu`, `hubu`, `libu`, `bingbu`, `xingbu`, `gongbu`, `libu_hr`, and `zaochao` [install.sh:95-97]().

### SOUL.md and Protocol Deployment

The script performs variable substitution and protocol deployment:

*   **SOUL.md**: Deploys personality files from `agents/$agent/SOUL.md` to the workspace, replacing `__REPO_DIR__` with the absolute repository path [install.sh:105-106]().
*   **AGENTS.md**: Creates a standard "Work Protocol" (工作协议) in each workspace with mandatory rules:
    1. Reply "已接旨" (Edict received) upon task receipt [install.sh:115]().
    2. Output must include Task ID, Result, Evidence, and Blockers [install.sh:116]().
    3. Lateral communication is forbidden; all collaboration requests must route through `shangshu` [install.sh:117]().
    4. Deletions/external actions require explicit approval [install.sh:118]().

**Sources:** [install.sh:92-121]()

---

## Phase 2: Agent Registration

### Permission Matrix Implementation

The `register_agents()` function uses an inline Python script to inject the Edict hierarchy into `openclaw.json` [install.sh:131-184](). This implements the system's "Separation of Powers" via the `subagents.allowAgents` field.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Prince Triage"]
        P2["Planning Dept"]
        P3["Review Dept"]
        P4["Dispatch Dept"]
        P5["Execution Ministries"]
    end

    subgraph "Code Entity Space (openclaw.json)"
        C1["id: 'taizi'<br/>allowAgents: ['zhongshu']"]
        C2["id: 'zhongshu'<br/>allowAgents: ['menxia', 'shangshu']"]
        C3["id: 'menxia'<br/>allowAgents: ['shangshu', 'zhongshu']"]
        C4["id: 'shangshu'<br/>allowAgents: ['hubu', 'libu', 'bingbu', ...]"]
        C5["id: 'hubu'<br/>allowAgents: ['shangshu']"]
    end

    P1 -.-> C1
    P2 -.-> C2
    P3 -.-> C3
    P4 -.-> C4
    P5 -.-> C5
```

**Clean-up Logic**: The script also includes a fix for issue #142, removing invalid `pattern` fields from existing bindings that are not supported by the OpenClaw gateway [install.sh:170-180]().

**Sources:** [install.sh:124-187]()

---

## Phase 3: Data Initialization

The `init_data()` function creates the shared `data/` directory and populates it with baseline JSON files [install.sh:190-201]().

| File | Initial Content | Purpose |
|------|-----------------|---------|
| `live_status.json` | `{}` | Real-time monitoring data |
| `agent_config.json` | `{}` | Agent skill and model configurations |
| `tasks_source.json` | `[JJC-DEMO-001]` | Kanban task source of truth |
| `pending_model_changes.json` | `[]` | Queue for model updates via `apply_model_changes.py` |

The script populates `tasks_source.json` with a demo task `JJC-DEMO-001` to verify the dashboard functionality immediately after install [install.sh:204-223]().

**Sources:** [install.sh:190-223]()

---

## Phase 4: Resource Linking Strategy

The `link_resources()` function implements the "Shared Context" architecture by creating symbolic links from each agent workspace to the central `data/` and `scripts/` directories [install.sh:226-277]().

```mermaid
graph LR
    subgraph "Edict Repository"
        DATA["/data/"]
        SCRIPTS["/scripts/"]
    end

    subgraph "Agent Workspace (e.g., workspace-hubu)"
        WS_DATA["/data (Symlink)"]
        WS_SCRIPTS["/scripts (Symlink)"]
    end

    DATA --- WS_DATA
    SCRIPTS --- WS_SCRIPTS
```

**Conflict Resolution**: If a real directory already exists where a symlink should be, the script moves the directory to a `.bak` location before creating the link [install.sh:239-242]().

**Sources:** [install.sh:226-277]()

---

## Phase 5: Authentication and Visibility

### Visibility Configuration
The script executes `openclaw config set tools.sessions.visibility all` [install.sh:283](). This is critical for the `sync_from_openclaw_runtime.py` script to be able to map cross-agent session data [scripts/sync_from_openclaw_runtime.py:132-163]().

### Authentication Sync
The `sync_auth()` function propagates the `auth-profiles.json` from the primary `main` agent to all 11 Edict agents [install.sh:291-329](). This ensures that once the user configures one agent, all others inherit the API keys.

**Sources:** [install.sh:280-329](), [scripts/sync_from_openclaw_runtime.py:132-163]()

---

## Phase 7: Runtime Initialization

### Initial Data Sync
The `first_sync()` function triggers the initial data population by running three core scripts [install.sh:357-366]():
1. `sync_agent_config.py`: Discovers skills and model settings.
2. `sync_officials_stats.py`: Initializes usage and merit statistics.
3. `refresh_live_data.py`: Aggregates the initial dashboard view.

### Gateway Lifecycle
Finally, the script restarts the OpenClaw gateway using `openclaw gateway restart` [install.sh:372](). This is necessary to force the gateway to reload the modified `openclaw.json` containing the new agent registrations and permission rules.

**Sources:** [install.sh:357-376]()

---

## Troubleshooting

Common installation failures often relate to existing links or missing dependencies:

*   **Existing Links**: On Windows, the `install.ps1` script may fail if old "Junctions" exist. Users are advised to manually delete `data` and `scripts` folders in workspaces before re-running [WINDOWS_INSTALL_CN.md:20-42]().
*   **Gateway Probe**: If the dashboard reports the gateway is down, verify the `openclaw.json` was correctly written and that `openclaw gateway status` returns a running process [WINDOWS_INSTALL_CN.md:225-236]().
*   **Model Application**: If model changes don't persist, check `data/pending_model_changes.json` and ensure `scripts/apply_model_changes.py` has permission to write to `openclaw.json` [scripts/apply_model_changes.py:38-80]().

**Sources:** [WINDOWS_INSTALL_CN.md:20-236](), [scripts/apply_model_changes.py:38-80]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/GLOBAL.md](agents/GLOBAL.md)
- [agents/groups/sansheng.md](agents/groups/sansheng.md)
- [dashboard/auth.py](dashboard/auth.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [edict.service](edict.service)
- [edict.sh](edict.sh)
- [edict/Dockerfile](edict/Dockerfile)
- [edict/alembic.ini](edict/alembic.ini)
- [edict/backend/app/models/__init__.py](edict/backend/app/models/__init__.py)
- [edict/backend/app/workers/dispatch_worker.py](edict/backend/app/workers/dispatch_worker.py)
- [edict/docker-compose.yml](edict/docker-compose.yml)
- [edict/frontend/nginx.conf](edict/frontend/nginx.conf)
- [edict/frontend/vite.config.ts](edict/frontend/vite.config.ts)
- [edict/migration/env.py](edict/migration/env.py)

</details>



This page documents the Docker-based deployment options for the Edict system. Docker deployment provides two distinct paths: a **zero-configuration demonstration environment** for evaluating the UI, and a **production-ready event-driven backend** utilizing PostgreSQL and Redis.

---

## Deployment Overview

The Edict system supports two Docker deployment strategies:

1.  **Demo Mode (`sansheng-demo`)**: A stateless, read-only environment with pre-populated simulated task data. It does not execute real agents and is ideal for UI evaluation. [docker-compose.yml:4-11]()
2.  **Full Event-Driven Backend**: A multi-container architecture using the v2 backend (FastAPI), PostgreSQL, Redis, and specialized workers. This mode supports live agent execution and persistent data storage. [edict/docker-compose.yml:5-117]()

---

## Docker Image Architecture (v2 Backend)

The v2 architecture transitions from a file-polling system to a robust event-driven model.

```mermaid
graph TB
    subgraph "Docker Network (edict-net)"
        subgraph "Infrastructure"
            PG["PostgreSQL 16<br/>(Task/Audit DB)"]
            REDIS["Redis 7<br/>(Event Bus / Streams)"]
        end
        
        subgraph "Backend Services"
            API["FastAPI Backend<br/>(app.main:app)"]
            ORCH["Orchestrator Worker<br/>(State Machine)"]
            DISP["Dispatch Worker<br/>(OpenClaw Bridge)"]
        end
        
        subgraph "Frontend"
            WEB["Nginx + React<br/>(Port 3000)"]
        end
    end
    
    subgraph "External"
        USER["Web Browser"]
        LLM["LLM Providers<br/>(Anthropic/OpenAI)"]
    end

    USER -->|"Port 3000"| WEB
    WEB -->|"Reverse Proxy /api"| API
    API -->|"SQL"| PG
    API -->|"Publish Events"| REDIS
    
    REDIS <-->|"Stream Events"| ORCH
    REDIS <-->|"Stream Events"| DISP
    
    ORCH -->|"State Transitions"| PG
    DISP -->|"CLI Call"| OC_CLI["OpenClaw CLI"]
    OC_CLI --> LLM
    
    style API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ORCH fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DISP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [edict/docker-compose.yml:5-117](), [edict/backend/app/workers/dispatch_worker.py:7-13]()

---

## Full Stack Deployment (Production-Ready)

The full stack deployment uses `edict/docker-compose.yml` to orchestrate the backend, workers, and databases.

### Configuration
The backend and workers require environment variables to connect to the infrastructure:
*   `DATABASE_URL`: `postgresql+asyncpg://edict:edict_dev_2024@postgres:5432/edict` [edict/docker-compose.yml:48]()
*   `REDIS_URL`: `redis://redis:6379/0` [edict/docker-compose.yml:49]()

### Service Breakdown

| Service | Image/Dockerfile | Role |
| :--- | :--- | :--- |
| `postgres` | `postgres:16-alpine` | Persistent storage for `Task`, `Event`, and `AuditLog` models. [edict/docker-compose.yml:9-23]() |
| `redis` | `redis:7-alpine` | Message broker for Redis Streams (Task Dispatch, Status updates). [edict/docker-compose.yml:26-37]() |
| `backend` | `edict/Dockerfile` | FastAPI server handling REST API and WebSockets. [edict/docker-compose.yml:41-65]() |
| `orchestrator`| `edict/Dockerfile` | Consumes events to manage the task lifecycle and state transitions. [edict/docker-compose.yml:69-82]() |
| `dispatcher` | `edict/Dockerfile` | Bridge to OpenClaw; executes `openclaw agent` commands. [edict/docker-compose.yml:84-102]() |
| `frontend` | `frontend/Dockerfile`| React application served via Nginx. [edict/docker-compose.yml:106-117]() |

**Sources:** [edict/docker-compose.yml:5-117](), [edict/backend/app/models/__init__.py:1-10]()

---

## The Dispatcher Implementation

The `Dispatch Worker` is a critical component in the Docker environment, as it encapsulates the OpenClaw CLI and the Agent logic.

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Concept"
        SOUL["Agent Personality<br/>(SOUL.md)"]
        TASK["Task Context<br/>(Description/Todos)"]
        MEM["Agent Memory<br/>(Experience)"]
    end

    subgraph "Code Entity (dispatch_worker.py)"
        F1["_build_soul_context()"]
        F2["_build_task_context()"]
        F3["_build_memory_context()"]
        F4["_build_reminder()"]
        MAIN["dispatch_worker.py"]
    end

    SOUL --> F1
    TASK --> F2
    MEM --> F3
    F1 & F2 & F3 & F4 --> MAIN
    MAIN -->|"subprocess.run"| OC["OpenClaw CLI"]
```

**Implementation Details:**
*   **Context Assembly**: The worker assembles a "Rich Context" by merging `GLOBAL.md`, group-level prompts (e.g., `sansheng.md`), and the agent's specific `SOUL.md`. [edict/backend/app/workers/dispatch_worker.py:76-95]()
*   **Memory Injection**: It injects global rules from `shared_memory.json` and agent-specific experiences from `data/agent_memory/{agent_id}.json`. [edict/backend/app/workers/dispatch_worker.py:186-210]()
*   **CLI Execution**: It triggers the agent via `openclaw agent --agent {id} -m "{prompt}"`. [edict/backend/app/workers/dispatch_worker.py:10]()

**Sources:** [edict/backend/app/workers/dispatch_worker.py:76-210]()

---

## Dockerfile and Image Construction

The system uses a multi-stage build approach to include the OpenClaw CLI without requiring Node.js on the host.

### Backend Dockerfile (`edict/Dockerfile`)
1.  **Base**: `python:3.12-slim`. [edict/Dockerfile:1]()
2.  **OpenClaw Installation**: Installs the CLI to `/opt/openclaw` using the official install script. [edict/Dockerfile:15-16]()
3.  **Environment**: Sets `OPENCLAW_HOME` and `OPENCLAW_STATE_DIR` to `/app/.openclaw`. [edict/Dockerfile:18-22]()
4.  **Agent Workspace Initialization**: During build, it iterates through `agents/*/SOUL.md` to create individual workspaces (e.g., `workspace-taizi`) and injects the personality files. [edict/Dockerfile:37-45]()

### Frontend Nginx Configuration
The frontend container uses Nginx to serve the React `dist` folder and proxies API/WebSocket requests to the backend service. [edict/frontend/nginx.conf:1-27]()

**Sources:** [edict/Dockerfile:1-50](), [edict/frontend/nginx.conf:1-27]()

---

## Platform-Specific Considerations

The system is designed for multi-architecture support (linux/amd64 and linux/arm64).

*   **Multi-Arch Builds**: The GitHub Action `docker-publish.yml` uses QEMU and Docker Buildx to build for both `amd64` and `arm64`. [.github/workflows/docker-publish.yml:27-54]()
*   **Apple Silicon (M1/M2/M3)**: In `docker-compose.yml`, users on ARM Macs should remove the `platform: linux/amd64` line to run natively. [docker-compose.yml:14]()
*   **Performance**: Running the `amd64` image on an `arm64` host via emulation (QEMU) may result in a 10-30% performance overhead.

**Sources:** [.github/workflows/docker-publish.yml:27-54](), [docker-compose.yml:1-16]()

---

## Deployment Commands

### Demo Mode
```bash
# Launch the stateless demo
docker compose up
```
*   **Access**: `http://localhost:7891` [docker-compose.yml:15]()

### Production Mode (v2)
```bash
# Navigate to the edict directory
cd edict

# Start the full stack
docker compose up -d

# Run database migrations
docker compose exec backend python -m alembic upgrade head
```
*   **Access**: `http://localhost:3000` (Frontend) or `http://localhost:8000/docs` (API Swagger). [edict/docker-compose.yml:45-111]()

**Sources:** [docker-compose.yml:13-15](), [edict/docker-compose.yml:60-64]()

---

# Page: Configuration and Troubleshooting

# Configuration and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edict/.env.example](edict/.env.example)
- [edict/backend/app/config.py](edict/backend/app/config.py)
- [install.ps1](install.ps1)
- [scripts/apply_model_changes.py](scripts/apply_model_changes.py)
- [scripts/utils.py](scripts/utils.py)

</details>



This document covers configuration management and troubleshooting procedures for the Edict system. It provides guidance on API key setup, Gateway management, debugging techniques, and the transition to the event-driven backend configuration.

---

## Configuration File Locations

The Edict system stores configuration across multiple locations. Understanding this file structure is essential for troubleshooting.

```mermaid
graph TB
    subgraph "Repository Root (edict/)"
        REPO["edict/ repository"]
        DATA["data/ directory<br/>(tasks_source.json<br/>agent_config.json)"]
        ENV[".env / .env.example"]
        SCRIPTS["scripts/ directory<br/>(apply_model_changes.py<br/>utils.py)"]
    end
    
    subgraph "OpenClaw Home (~/.openclaw)"
        OC_CFG["openclaw.json<br/>(Agent Registry<br/>Permission Matrix)"]
        
        subgraph "Agent Workspaces"
            WS_TAIZI["workspace-taizi/<br/>├── SOUL.md<br/>├── AGENTS.md<br/>└── skills/"]
            WS_OTHER["workspace-*/<br/>(10 other agents)"]
        end
    end
    
    subgraph "Edict v2 Backend"
        PG[("PostgreSQL DB<br/>'edict'")]
        RD[("Redis Event Bus<br/>'edict_events'")]
    end
    
    REPO --> DATA
    REPO --> ENV
    REPO --> SCRIPTS
    
    ENV -->|"Configures"| PG
    ENV -->|"Configures"| RD
    
    WS_TAIZI -.->|"Reads"| DATA
    WS_TAIZI -.->|"Reads"| SCRIPTS
    
    OC_CFG -->|"Defines"| WS_TAIZI
```

**Sources:** [edict/backend/app/config.py:11-49](), [install.ps1:8-10](), [scripts/apply_model_changes.py:10-15]()

### Key Configuration Files

| File Path | Purpose | Modified By | Critical? |
|-----------|---------|-------------|-----------|
| `~/.openclaw/openclaw.json` | Agent registry, permission matrix, model selection | `install.ps1`, `apply_model_changes.py` | ✅ Yes |
| `edict/.env` | Database, Redis, and Gateway connection strings | User (from `.env.example`) | ✅ Yes |
| `edict/backend/app/config.py` | Pydantic settings for the v2 backend | Code (reads `.env`) | ✅ Yes |
| `edict/data/pending_model_changes.json` | Queue for model updates via Dashboard | Dashboard Backend | ⚠️ High |
| `scripts/utils.py` | Common path resolution and JSON safety | Code | ⚠️ High |

**Sources:** [edict/backend/app/config.py:71-78](), [edict/.env.example:1-37](), [scripts/apply_model_changes.py:14-15](), [scripts/utils.py:11-29]()

---

## API Key and Environment Setup

Edict v2 uses a centralized `.env` file for backend services and a distributed auth system for agents.

### Backend Configuration (.env)

The `Settings` class in `edict/backend/app/config.py` loads variables from the environment. Key variables include:

- `POSTGRES_URL`: Connection string for task and audit persistence.
- `REDIS_URL`: Endpoint for the event bus and task orchestration.
- `OPENCLAW_GATEWAY_URL`: Typically `http://localhost:18789`.

**Sources:** [edict/backend/app/config.py:11-49](), [edict/.env.example:4-22]()

### Agent API Key Sync

Agents require API keys to interact with LLM providers. The installation scripts (`install.sh` / `install.ps1`) handle the initial synchronization of `auth-profiles.json` from the OpenClaw home to individual agent workspaces if configured.

**Sources:** [install.ps1:291-329]()

---

## Model Management and Gateway Restarts

Edict allows changing LLM models for specific agents via the Dashboard. This process involves a safe update cycle to prevent configuration corruption.

### Model Change Flow (apply_model_changes.py)

When a model change is requested, the system uses `scripts/apply_model_changes.py` to update the agent registry and restart the Gateway.

```mermaid
graph TD
    "Dashboard UI" -->|"POST /api/admin/model"| "Backend API"
    "Backend API" -->|"Write"| PENDING["data/pending_model_changes.json"]
    
    subgraph "Apply Logic (scripts/apply_model_changes.py)"
        PENDING --> READ["Read pending_model_changes.json"]
        READ --> BACKUP["Backup openclaw.json"]
        BACKUP --> UPDATE["Update Agent Model in openclaw.json"]
        UPDATE --> ATOMIC["atomic_json_write()"]
        ATOMIC --> RESTART["subprocess: openclaw gateway restart"]
    end
    
    RESTART -->|"Success"| DONE["Log Result"]
    RESTART -->|"Failure"| ROLLBACK["Restore openclaw.json from backup"]
```

**Sources:** [scripts/apply_model_changes.py:37-115](), [scripts/apply_model_changes.py:77-80]()

### Key Functions in apply_model_changes.py
- `cleanup_backups()`: Maintains a maximum of 10 backups of `openclaw.json` to prevent disk bloat. [scripts/apply_model_changes.py:26-34]()
- `main()`: The entry point that processes the `PENDING` queue, performs atomic writes, and executes the `openclaw gateway restart` command. [scripts/apply_model_changes.py:37-120]()

---

## Gateway Troubleshooting

The OpenClaw Gateway is the message router. If agents cannot communicate, the Gateway is likely the bottleneck.

### Restart Procedures

If the system becomes unresponsive:
1. **Check Status**: `openclaw gateway status`
2. **Force Restart**: `openclaw gateway restart`
3. **Verify Configuration**: Ensure `openclaw.json` contains the correct `allowAgents` matrix.

**Sources:** [scripts/apply_model_changes.py:97-106](), [install.ps1:127-139]()

### Common Gateway Errors

| Symptom | Possible Cause | Fix |
|---------|----------------|-----|
| `gateway restart rc=1` | Syntax error in `openclaw.json` | Check JSON validity; restore from `openclaw.json.bak.*` |
| Agent "Not Found" | Agent ID mismatch in registry | Run `install.ps1` to re-register agents. |
| Timeout on restart | Stalled agent processes | Kill all `openclaw` processes manually and `start`. |

**Sources:** [scripts/apply_model_changes.py:97-115](), [install.ps1:141-158]()

---

## Data Integrity and Sanitization

The system relies on safe file operations to prevent data loss during high-frequency updates (e.g., every 15 seconds in the sync loop).

### Utility Functions (scripts/utils.py)

The `scripts/utils.py` file provides the foundation for safe data handling:

- `read_json(path, default)`: A wrapper that prevents script crashes on malformed JSON or missing files. [scripts/utils.py:11-16]()
- `safe_name(s)`: A regex-based validator (`^[a-zA-Z0-9_\-\u4e00-\u9fff]+$`) used to prevent injection in agent or task naming. [scripts/utils.py:37-40]()
- `validate_url(url)`: Prevents SSRF (Server-Side Request Forgery) by blocking private IP ranges and loopbacks when agents attempt to fetch remote skills. [scripts/utils.py:48-69]()

**Sources:** [scripts/utils.py:11-69]()

---

## Troubleshooting Checklist

### 1. Agent Communication Failures
- **Check Permission Matrix**: Verify the `subagents.allowAgents` list in `openclaw.json`. For example, `shangshu` must have all six ministries in its allowed list. [install.ps1:131-137]()
- **Check Workspace Symlinks**: Ensure `data/` and `scripts/` are correctly linked (Junctions on Windows) in each `workspace-agent/` folder. [install.ps1:189-195]()

### 2. Dashboard Connectivity
- **Redis Status**: Ensure Redis is running and reachable via the `REDIS_URL` defined in `.env`. [edict/backend/app/config.py:21]()
- **Postgres Migrations**: If the UI shows database errors, ensure migrations are up to date: `alembic upgrade head`. [edict/backend/app/config.py:60-69]()

### 3. Stalled Tasks
- **Heartbeat Check**: The backend monitors agent heartbeats every 30 seconds. If `stall_threshold_sec` (default 180s) is exceeded, the task may need manual intervention or will be flagged by the scheduler. [edict/backend/app/config.py:40-44]()

**Sources:** [edict/backend/app/config.py:11-49](), [install.ps1:127-139]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/task-dispatch-architecture.md](docs/task-dispatch-architecture.md)
- [scripts/file_lock.py](scripts/file_lock.py)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This page documents the testing strategy, development workflows, and extension mechanisms for the Edict system. It covers the test suite architecture, validation procedures, code conventions, and how to extend the system with new agents or skills.

For conceptual architecture, see page 1 (Overview) and page 3 (Core Concepts). For deployment procedures, see page 11 (Installation and Deployment). For the task management CLI used by agents at runtime, see page 5 (Task Management System).

---

## Repository Structure

| Path | Purpose | Change Frequency |
|---|---|---|
| `edict/frontend/src/` | React 18 + TypeScript frontend source | 🔥 High |
| `dashboard/server.py` | API server (~2200 lines, stdlib only) | 🔥 High |
| `agents/*/SOUL.md` | 12 Agent persona templates | 🔶 Medium |
| `dashboard/court_discuss.py` | Court Discussion engine | 🔶 Medium |
| `scripts/kanban_update.py` | Task board CLI + data validation (~350 lines) | 🔶 Medium |
| `tests/` | pytest test suite | 🔶 Medium |
| `install.sh` | One-shot installation and agent registration | 🟢 Low |
| `data/` | Shared JSON store — **gitignored at runtime** | Runtime only |

The `data/` directory and all its JSON files are populated at runtime by the sync scripts and must not be committed.

Sources: [CONTRIBUTING.md:78-90](), [Dockerfile:19-35]()

---

## Development Environment Setup

### Prerequisites

- [OpenClaw](https://openclaw.ai) installed and accessible via `openclaw` CLI [docs/getting-started.md:7-23]()
- Python 3.9+ [CONTRIBUTING.md:56]()
- Node.js 18+ and npm [docs/getting-started.md:38]()
- macOS or Linux [CONTRIBUTING.md:57]()

### Initial Installation

```bash
# Clone and install
git clone https://github.com/cft0808/edict.git
cd edict
chmod +x install.sh && ./install.sh
```

`install.sh` registers all 12 agents with OpenClaw, writes `openclaw.json`, and sets up the workspace structure [docs/getting-started.md:33-41]().

### Starting the Backend

```bash
# Start 15-second data refresh loop (background)
bash scripts/run_loop.sh &

# Start the dashboard API server on port 7891
python3 dashboard/server.py
```

Sources: [docs/getting-started.md:57-70](), [CONTRIBUTING.md:61-73]()

---

## Testing Strategy

The Edict testing strategy uses a multi-layered approach: unit tests for the Kanban CLI, regression tests for the dashboard API, and CI/CD automation. For details, see [Testing Strategy](#12.1).

### Test Architecture Overview

**Diagram: Test Layer Architecture and Code Mapping**

```mermaid
graph TB
  subgraph "Test Files (tests/)"
    unit["test_kanban.py"]
    e2e["test_e2e_kanban.py"]
    server["test_server.py"]
    review["test_dashboard_review_action.py"]
  end

  subgraph "Code Entities"
    kb["scripts/kanban_update.py"]
    srv["dashboard/server.py"]
    lock["scripts/file_lock.py"]
    tasks["data/tasks_source.json"]
  end

  unit -->|"Validates cmd_create/state"| kb
  e2e -->|"Validates full flow"| kb
  review -->|"Tests handle_review_action"| srv
  server -->|"Tests /healthz"| srv
  kb -->|"Atomic I/O"| lock
  lock -->|"Persists to"| tasks
```

Sources: [tests/test_kanban.py:1-10](), [tests/test_dashboard_review_action.py:10-16](), [scripts/file_lock.py:1-15]()

### CI/CD Pipeline

The system uses GitHub Actions for automated linting, syntax checking, and multi-version Python testing.

| Job | Description | Files Involved |
|---|---|---|
| `lint` | Shell script linting and install script check | `scripts/*.sh`, `install.sh` |
| `test` | Python syntax check and pytest execution (Py 3.10-3.13) | `scripts/*.py`, `dashboard/*.py` |
| `docker-build` | Multi-platform build verification | `Dockerfile` |
| `edict-backend` | Integration tests with Postgres/Redis services | `edict/backend/` |

Sources: [.github/workflows/ci.yml:1-125]()

---

## Extending the System

Edict is designed for modular expansion of agents, skills, and state machine transitions. For a detailed guide, see [Extending the System](#12.2).

### Adding a New Agent

Agents are defined by their `SOUL.md` persona and registered in the OpenClaw permission matrix.

**Diagram: Natural Language Persona to Code Deployment**

```mermaid
graph LR
  subgraph "Natural Language Space"
    persona["SOUL.md Persona"]
    rules["Permission Rules"]
  end

  subgraph "Code Entity Space"
    ws["~/.openclaw/workspace-*"]
    oc_json["openclaw.json"]
    sync["sync_agent_config.py"]
    data_json["data/agent_config.json"]
  end

  persona -->|"Copied to"| ws
  rules -->|"Registered in"| oc_json
  oc_json -->|"Scanned by"| sync
  sync -->|"Generates"| data_json
```

Sources: [docs/getting-started.md:33-41](), [Dockerfile:32-35]()

### Skill Management

Skills can be added locally or from the official hub.

```bash
# Add a local skill to an agent
python3 scripts/skill_manager.py add-local --agent hubu --name data_viz

# Add a remote skill from GitHub
python3 scripts/skill_manager.py add-remote --agent bingbu --name code_review --source <URL>
```

Sources: [docs/getting-started.md:115-117]()

---

## Pre-Commit Checklist

Before submitting a Pull Request, ensure the following pass:

1.  **Syntax Check**: `python3 -m py_compile dashboard/server.py scripts/kanban_update.py` [CONTRIBUTING.md:178-180]()
2.  **Unit/E2E Tests**: `pytest tests/ -v` [.github/workflows/ci.yml:50]()
3.  **Data Sync**: `python3 scripts/refresh_live_data.py` [CONTRIBUTING.md:186]()
4.  **Frontend Build**: `npm run build` in `edict/frontend` [Dockerfile:12]()

Sources: [CONTRIBUTING.md:175-192](), [.github/workflows/ci.yml:39-51]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [dashboard/court_discuss.py](dashboard/court_discuss.py)
- [scripts/file_lock.py](scripts/file_lock.py)
- [tests/test_dashboard_dispatch.py](tests/test_dashboard_dispatch.py)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_e2e_kanban.py](tests/test_e2e_kanban.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_state_machine_consistency.py](tests/test_state_machine_consistency.py)
- [tests/test_task_mutation_race.py](tests/test_task_mutation_race.py)

</details>



## Purpose and Scope

This document describes the testing strategy for the Edict system, focusing on automated test suites that validate core functionality, data integrity, and system stability. The testing framework covers end-to-end (E2E) Kanban workflows, data sanitization, state machine consistency, and race condition prevention.

The testing strategy emphasizes:
- **End-to-end validation** of task lifecycles from creation to completion.
- **Data integrity** through atomic file operations and sanitization testing.
- **State machine correctness** by synchronizing transition tables across different backend implementations.
- **Concurrency safety** by verifying that multiple writers do not clobber task data.
- **Test isolation** using automatic backup/restore fixtures.

---

## Test Architecture Overview

The test suite is located in the `tests/` directory and integrates directly with the production scripts and dashboard modules.

**Code Entity Space to System Architecture Mapping**

```mermaid
graph TB
    subgraph "Test Runner [pytest]"
        E2E["tests/test_e2e_kanban.py"]
        RACE["tests/test_task_mutation_race.py"]
        CONSISTENCY["tests/test_state_machine_consistency.py"]
        DASHBOARD["tests/test_dashboard_dispatch.py"]
    end
    
    subgraph "Production Logic [scripts/]"
        KB["kanban_update.py"]
        LOCK["file_lock.py"]
    end
    
    subgraph "Backend Services [dashboard/]"
        SRV["server.py"]
        DISCUSS["court_discuss.py"]
    end

    subgraph "Data Layer [data/]"
        TS["tasks_source.json"]
        AC["agent_config.json"]
    end

    E2E -- "Tests CLI logic" --> KB
    RACE -- "Tests atomicity" --> SRV
    RACE -- "Uses" --> LOCK
    CONSISTENCY -- "Validates" --> KB
    DASHBOARD -- "Tests dispatch" --> SRV
    KB -- "Reads/Writes" --> TS
    SRV -- "Reads/Writes" --> TS
```

**Sources:** [tests/test_e2e_kanban.py:6-16](), [tests/test_task_mutation_race.py:20-23](), [tests/test_state_machine_consistency.py:12-14]()

---

## E2E Kanban Testing

The primary test suite validates the `kanban_update.py` CLI tool. It ensures that tasks are correctly sanitized, validated, and moved through the state machine.

### Sanitization and Validation
Tests verify that problematic content (like local file paths or internal metadata) is stripped from task titles and remarks.

| Test Case | Input Example | Expected Outcome | Code Entity |
|-----------|---------------|------------------|-------------|
| **Dirty Title** | `审查 /Users/bin/project Conversation(1)` | `审查 project` | `_sanitize_title` |
| **Pure Path** | `/usr/local/bin/` | Task Rejected | `_is_valid_task_title` |
| **Short Title** | `好的` | Task Rejected | `_is_valid_task_title` |
| **Prefix Stripping** | `传旨：帮我写代码` | `帮我写代码` | `_sanitize_title` |

**Sources:** [tests/test_e2e_kanban.py:43-60](), [tests/test_e2e_kanban.py:81-93]()

### Task Lifecycle Flow
The suite simulates a full task lifecycle, including state transitions and completion gates.

```mermaid
sequenceDiagram
    participant T as "test_e2e_kanban.py"
    participant K as "kanban_update.py"
    participant D as "tasks_source.json"

    T->>K: cmd_create("TEST-01", "Task Title")
    K->>D: Write Task (State: Zhongshu)
    T->>K: cmd_state("TEST-01", "Menxia")
    K->>D: Update State and Org (门下省)
    T->>K: cmd_done("TEST-01", "output.md")
    K->>D: Check Todos -> Update State: Done
```

**Sources:** [tests/test_e2e_kanban.py:96-112](), [tests/test_kanban.py:87-112]()

---

## State Machine Consistency

A critical part of the testing strategy is ensuring that the legacy JSON-based state machine (`kanban_update.py`) and the new Edict v2 PostgreSQL state machine (`task.py`) remain synchronized.

**Function:** `test_state_transitions_consistent`
- **Implementation:** Uses `ast` and `re` to parse `edict/backend/app/models/task.py` without importing SQLAlchemy dependencies.
- **Validation:** Compares `STATE_TRANSITIONS` (Postgres) with `_VALID_TRANSITIONS` (JSON).
- **Assertions:**
    - Every state in the Postgres model must exist in the JSON model.
    - Allowed target states must be identical.
    - Terminal states (`Done`, `Cancelled`) must have no outgoing edges.

**Sources:** [tests/test_state_machine_consistency.py:17-104]()

---

## Concurrency and Race Condition Testing

Since multiple processes (periodic scanners, HTTP handlers, and dispatch threads) access the same `tasks_source.json` file, the system uses a file-locking mechanism defined in `scripts/file_lock.py`.

### Atomic Updates
The `test_task_mutation_race.py` suite verifies that the "Read-Modify-Write" cycle is protected by an exclusive lock.

**Concurrency Validation Logic:**
1. **Mock Server:** Sets up a `server.py` instance with an isolated data directory.
2. **Modify Wrappers:** Tests `modify_task` and `modify_tasks` functions which wrap `atomic_json_update`.
3. **Scheduler Atomicity:** Ensures the `handle_scheduler_scan` function (which handles retries and stalls) mutates tasks under a lock to prevent clobbering HTTP-initiated updates.

**Sources:** [tests/test_task_mutation_race.py:49-132](), [scripts/file_lock.py:79-115]()

### File Lock Implementation

```mermaid
graph TD
    subgraph "file_lock.py"
        AR["atomic_json_read"]
        AU["atomic_json_update"]
        AW["atomic_json_write"]
    end

    subgraph "Platform Abstraction"
        WIN["msvcrt.locking (Windows)"]
        NIX["fcntl.flock (Unix)"]
    end

    AU -- "1. Exclusive Lock" --> NIX
    AU -- "2. Read Content" --> FS[File System]
    AU -- "3. Apply Modifier" --> MOD[Callable]
    AU -- "4. Write Temp File" --> FS
    AU -- "5. Atomic Rename" --> FS
    AU -- "6. Unlock" --> NIX
```

**Sources:** [scripts/file_lock.py:32-57](), [scripts/file_lock.py:79-115]()

---

## Dashboard and Dispatch Testing

Tests in `tests/test_dashboard_dispatch.py` and `tests/test_dashboard_review_action.py` focus on the orchestration layer.

### Dispatch Error Handling
The system must handle environmental failures gracefully.
- **Test Case:** `test_dispatch_records_missing_openclaw_cli`
- **Scenario:** If the `openclaw` binary is missing, the system must record a specific `lastDispatchStatus` (`openclaw-missing`) and log the error in the task's `flow_log` rather than crashing the server.

**Sources:** [tests/test_dashboard_dispatch.py:11-60]()

### Review Gates
The system enforces strict completion criteria during the `Review` phase.
- **Incomplete Todos:** `handle_review_action` with `approve` must fail if any sub-tasks (`todos`) are not in `completed` status.
- **Implementation:** `test_review_approve_rejects_incomplete_todos` mocks the task state and verifies the rejection message.

**Sources:** [tests/test_dashboard_review_action.py:19-50]()

---

## Test Execution and CI

### Environment Setup
The tests automatically handle pathing and data directory creation.
- **Data Isolation:** Tests use `tmp_path` fixtures to avoid polluting production `data/` directories.
- **Cleanup:** The `_backup_and_restore` fixture in E2E tests ensures that `tasks_source.json` is returned to its original state after every test run, specifically purging any `JJC-TEST-` prefixed IDs.

**Sources:** [tests/test_e2e_kanban.py:32-40](), [tests/test_task_mutation_race.py:25-43]()

### Commands
```bash
# Run all tests
pytest

# Run specific suite with verbose output
pytest tests/test_e2e_kanban.py -v

# Run race condition tests
pytest tests/test_task_mutation_race.py
```

**Sources:** [tests/test_e2e_kanban.py:125-126]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ROADMAP.md](ROADMAP.md)
- [dashboard/court_discuss.py](dashboard/court_discuss.py)
- [docs/remote-skills-guide.md](docs/remote-skills-guide.md)
- [docs/remote-skills-quickstart.md](docs/remote-skills-quickstart.md)
- [edict/frontend/src/components/CourtDiscussion.tsx](edict/frontend/src/components/CourtDiscussion.tsx)
- [examples/README.md](examples/README.md)
- [examples/code-review.md](examples/code-review.md)
- [examples/competitive-analysis.md](examples/competitive-analysis.md)
- [examples/weekly-report.md](examples/weekly-report.md)
- [scripts/record_demo.py](scripts/record_demo.py)
- [scripts/skill_manager.py](scripts/skill_manager.py)
- [tests/test_e2e_kanban.py](tests/test_e2e_kanban.py)
- [tests/test_skill_manager.py](tests/test_skill_manager.py)

</details>



This page documents the extensibility mechanisms of the Edict system, covering how to add new agents, create custom skills, modify the state machine, and utilize the **Court Discussion (朝堂议政)** feature. The system is designed with a "pluggable" architecture where agent personalities, skills, and even discussion logic can be extended without modifying the core event-driven backend.

---

## Extension Architecture Overview

The Edict system provides four primary extension points: the **Agent Layer** (adding specialized agents), the **Skills Layer** (expanding agent capabilities via local or remote sources), the **State Machine** (customizing task lifecycles), and the **Court Discussion Engine** (multi-agent collaborative reasoning).

**Extension Points Architecture**

```mermaid
graph TB
    subgraph "Extension Points"
        AGENT_EXT["Agent Extension<br/>(agents/*/SOUL.md)"]
        SKILL_EXT["Skills Extension<br/>(Remote/Local SKILL.md)"]
        DISCUSS_EXT["Discussion Extension<br/>(OFFICIAL_PROFILES)"]
        STATE_EXT["State Machine Extension<br/>(kanban_update.py)"]
    end
    
    subgraph "Code Entity Space: Skills"
        SKILL_MGR["skill_manager.py<br/>add_remote()"]
        OFFICIAL_HUB["OFFICIAL_SKILLS_HUB<br/>scripts/skill_manager.py:239"]
    end
    
    subgraph "Code Entity Space: Discussion"
        COURT_ENGINE["court_discuss.py<br/>advance_discussion()"]
        PROFILES["OFFICIAL_PROFILES<br/>dashboard/court_discuss.py:26"]
    end
    
    subgraph "Code Entity Space: Tasks"
        KANBAN_CMD["kanban_update.py<br/>cmd_flow()"]
        E2E_TEST["test_e2e_kanban.py<br/>test_state_update()"]
    end
    
    AGENT_EXT --> PROFILES
    SKILL_EXT --> SKILL_MGR
    SKILL_MGR --> OFFICIAL_HUB
    DISCUSS_EXT --> COURT_ENGINE
    STATE_EXT --> KANBAN_CMD
    KANBAN_CMD --> E2E_TEST
```

**Sources:** [scripts/skill_manager.py:1-18](), [dashboard/court_discuss.py:1-13](), [tests/test_e2e_kanban.py:1-16]()

---

## Adding New Agents

### 1. Agent Personality (SOUL.md)
Each agent is defined by a `SOUL.md` file. When adding a new agent, you must create a personality profile that includes their role, duty, and speaking style. This is mirrored in the Court Discussion system to ensure consistency between autonomous execution and interactive discussion.

**Defining Metadata in `court_discuss.py`:**
To make a new agent available for Court Discussions, add them to the `OFFICIAL_PROFILES` dictionary:

```python
OFFICIAL_PROFILES = {
    'new_agent_id': {
        'name': 'Agent Name', 
        'emoji': '🛠️', 
        'role': 'Rank/Position',
        'duty': 'Detailed responsibilities...',
        'personality': 'Character traits...',
        'speaking_style': 'How they talk...'
    }
}
```
**Sources:** [dashboard/court_discuss.py:26-87]()

### 2. Workspace Registration
Agents require a workspace directory (typically `~/.openclaw/workspace-{agent_id}`). The system expects a standard structure where skills are stored in a `skills/` subdirectory.

**Sources:** [scripts/skill_manager.py:79-82]()

---

## Creating and Managing Skills

The Edict system uses a structured `SKILL.md` format for agent capabilities. Skills can be added locally or fetched from remote repositories.

### 1. Remote Skill Management
The `skill_manager.py` utility handles the lifecycle of remote skills, including downloading, checksum verification, and metadata tracking.

| Function | File:Line | Description |
|:---|:---|:---|
| `add_remote` | [scripts/skill_manager.py:73-117]() | Downloads `SKILL.md` and creates `.source.json` metadata. |
| `_download_file` | [scripts/skill_manager.py:34-64]() | Fetches content via HTTPS with 3 retries and 30s timeout. |
| `_compute_checksum` | [scripts/skill_manager.py:67-70]() | Generates SHA256 hash for version tracking. |
| `update_remote` | [scripts/skill_manager.py:171-195]() | Re-downloads a skill based on its stored `sourceUrl`. |

### 2. Skill Definition Format
A valid skill must contain YAML frontmatter and structured Markdown sections.

```markdown
---
name: code_review
description: Professional code quality analysis
version: 1.0.0
---
# Code Review Skill
## Input
- `code`: Source code string
## Processing Flow
1. Syntax check...
```
**Sources:** [docs/remote-skills-guide.md:215-244]()

---

## Modifying the State Machine

The task lifecycle is managed via `scripts/kanban_update.py`. Extending the state machine involves modifying command handlers and validation logic.

### 1. State Transitions
The system uses a set of commands to transition tasks. To add new logic (e.g., an "Archive" state), you would modify the flow logic tested in the E2E suite.

| Command | Implementation | Test Case |
|:---|:---|:---|
| Create Task | `cmd_create` [tests/test_e2e_kanban.py:44]() | `test_normal_title` [tests/test_e2e_kanban.py:63]() |
| Flow Transition | `cmd_flow` [tests/test_e2e_kanban.py:73]() | `test_flow_remark_cleaned` [tests/test_e2e_kanban.py:71]() |
| State Update | `cmd_state` [tests/test_e2e_kanban.py:98]() | `test_state_update` [tests/test_e2e_kanban.py:96]() |
| Completion | `cmd_done` [tests/test_e2e_kanban.py:108]() | `test_done` [tests/test_e2e_kanban.py:106]() |

### 2. Data Sanitization
When extending the state machine, ensure new inputs pass through the sanitization pipeline to prevent "dirty" data (e.g., absolute file paths or chat metadata) from entering the task database.

**Sources:** [tests/test_e2e_kanban.py:13-16](), [tests/test_e2e_kanban.py:43-54]()

---

## Using the Court Discussion Feature

The **Court Discussion (朝堂议政)** feature allows developers to simulate multi-agent debates on specific topics before committing to a task.

### 1. Discussion Data Flow
The system bridges the "Natural Language" requirements of the user (Emperor) to the "Agent Personalities" defined in code.

**Court Discussion Interaction Map**

```mermaid
graph TD
    USER["User (Emperor)<br/>Input: topic/decree"]
    
    subgraph "Natural Language Space"
        TOPIC["Discussion Topic"]
        FATE["Fate Events (Random)<br/>dashboard/court_discuss.py:91"]
    end
    
    subgraph "Code Entity Space"
        SESSION["create_session()<br/>dashboard/court_discuss.py:115"]
        ADVANCE["advance_discussion()<br/>dashboard/court_discuss.py:147"]
        LLM_PROC["_llm_discuss()<br/>dashboard/court_discuss.py:174"]
        REACT_UI["CourtDiscussion.tsx<br/>edict/frontend/src/components/"]
    end
    
    USER --> REACT_UI
    REACT_UI --> SESSION
    SESSION --> ADVANCE
    ADVANCE --> LLM_PROC
    FATE -.-> ADVANCE
    LLM_PROC --> REACT_UI
```

### 2. Key Functions for Extension
- **`create_session(topic, official_ids)`**: Initializes a discussion with a specific set of agents [dashboard/court_discuss.py:115-144]().
- **`advance_discussion(session_id, user_message, decree)`**: The core engine that triggers LLM responses based on agent profiles and "Fate Events" [dashboard/court_discuss.py:147-210]().
- **`FATE_EVENTS`**: A list of random occurrences (e.g., "Emergency report from the border") that can be extended to add variety to simulations [dashboard/court_discuss.py:91-108]().

**Sources:** [dashboard/court_discuss.py:115-210](), [edict/frontend/src/components/CourtDiscussion.tsx:1-39]()

---

## Testing Extension Points

Before deploying extensions, use the provided test suites to ensure system integrity.

- **Kanban Flow**: Run `python3 tests/test_e2e_kanban.py` to verify state transitions and sanitization [tests/test_e2e_kanban.py:125-126]().
- **Skill Management**: Run `python3 tests/test_skill_manager.py` to verify remote skill fetching and hub integration [tests/test_skill_manager.py:91-92]().
- **UI Components**: Use `scripts/record_demo.py` to visually verify that new agents or dashboard tabs render correctly [scripts/record_demo.py:1-11]().

**Sources:** [tests/test_e2e_kanban.py:125-126](), [tests/test_skill_manager.py:26-92](), [scripts/record_demo.py:11-88]()

---

# Page: Community and Resources

# Community and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/assets/wechat-qrcode.jpg](docs/assets/wechat-qrcode.jpg)
- [docs/wechat.md](docs/wechat.md)
- [examples/README.md](examples/README.md)
- [examples/code-review.md](examples/code-review.md)
- [examples/competitive-analysis.md](examples/competitive-analysis.md)
- [examples/weekly-report.md](examples/weekly-report.md)
- [scripts/record_demo.py](scripts/record_demo.py)

</details>



This page documents all community channels, support resources, and external documentation available for the Edict (三省六部) system. It provides paths to official documentation, community interaction points, contribution workflows, and external integrations.

---

## Community Channels

The Edict project maintains two primary community interaction channels: a WeChat public account for Chinese-speaking users and the GitHub repository for code-related discussions and issue tracking.

### WeChat Public Account (公众号)

The official WeChat public account `cft0808` serves as the primary channel for project updates, architecture deep-dives, and community interaction in Chinese.

| Property | Value |
|----------|-------|
| **Account ID** | `cft0808` |
| **QR Code** | [docs/assets/wechat-qrcode.jpg:1-1]() |
| **Primary Language** | Chinese (Simplified) |
| **Content Types** | Architecture analysis, issue resolution logs, token optimization techniques, agent personality design |

**Content Categories** (from [docs/wechat.md:16-51]()):

```mermaid
graph TB
    WeChat["WeChat Public Account<br/>cft0808"]
    
    subgraph "Content Categories"
        Arch["🏛️ Architecture Deep-Dives<br/>'Why Menxia is the killer feature'<br/>'Taizi as a triage agent'<br/>SOUL.md prompt engineering"]
        Debug["🔥 Issue Resolution Logs<br/>'Agent A doesn't recognize Agent B'<br/>'Ministry strike: Agent ID error'<br/>install.sh edge cases"]
        Optimize["💡 Token Optimization<br/>Claude cache usage<br/>'Fast-track' bypass mechanisms<br/>SOUL.md compression"]
        Backstory["🎭 Development Stories<br/>Agent personality design<br/>'Jinyiwei' future features<br/>Author vs 12 AI ministers"]
    end
    
    subgraph "User Interactions"
        QA["Questions & Answers"]
        Bug["Bug Reports (Direct messaging)"]
        Feature["Feature Requests<br/>'Harem system' suggestions"]
    end
    
    WeChat --> Arch
    WeChat --> Debug
    WeChat --> Optimize
    WeChat --> Backstory
    WeChat --> QA
    WeChat --> Bug
    WeChat --> Feature
```

**Sources:** [docs/wechat.md:1-78]()

---

### GitHub Repository and Roadmap

The primary code repository and issue tracking system. The project maintains a public roadmap for community contributions.

| Property | Value |
|----------|-------|
| **Repository URL** | `https://github.com/cft0808/edict` |
| **Primary Use** | Source code, issue tracking, pull requests |
| **Issue Templates** | Question/Support [ .github/ISSUE_TEMPLATE/question.md:1-20]() |

**Project Roadmap** (from [ROADMAP.md:9-96]()):

```mermaid
graph LR
    P1["Phase 1: Core Architecture ✅<br/>12 Agents + Triage + Kanban<br/>React 18 Frontend<br/>E2E Testing"]
    P2["Phase 2: Institutional Depth 🚧<br/>Manual Approval (Imperial Review)<br/>Merit/Performance Scoring<br/>Message Flow Visualization"]
    P3["Phase 3: Ecosystem Expansion<br/>Docker Compose<br/>Notion/Linear Adapters<br/>Mobile/PWA Support"]
    
    P1 --> P2
    P2 --> P3
```

**Sources:** [ROADMAP.md:1-107](), [.github/ISSUE_TEMPLATE/question.md:1-20]()

---

## Documentation and Examples

The project provides comprehensive examples and automated scripts to help users understand the system's end-to-end capabilities.

### Real-World Case Studies

The `examples/` directory contains detailed logs of how the Three Departments and Six Ministries handle complex tasks.

| Case | Instruction | Involved Departments | Complexity |
|------|-------------|----------------------|------------|
| [Competitive Analysis](examples/competitive-analysis.md:1-140) | "Analyze CrewAI vs AutoGen vs LangGraph" | Zhongshu → Menxia → Hubu + Bingbu + Libu | ⭐⭐⭐ |
| [Code Security Review](examples/code-review.md:1-140) | "Review FastAPI code for security" | Zhongshu → Menxia → Bingbu + Xingbu | ⭐⭐ |
| [Weekly Report Generation](examples/weekly-report.md:1-148) | "Generate engineering weekly report" | Zhongshu → Menxia → Hubu + Libu | ⭐⭐ |

**Sources:** [examples/README.md:1-19](), [examples/competitive-analysis.md:1-140](), [examples/code-review.md:1-140](), [examples/weekly-report.md:1-148]()

---

## Contributing to Edict

The project welcomes community participation through code, documentation, and feature suggestions.

### Contributor Standards

Contributors are expected to follow the **Contributor Covenant** and project-specific guidelines.

*   **Behavior Standards**: Respectful interaction, empathy, and acceptance of constructive feedback [CODE_OF_CONDUCT.md:11-18]().
*   **Prohibited Behavior**: Harassment, insults, and unauthorized private data sharing [CODE_OF_CONDUCT.md:19-25]().
*   **Automation**: The repository uses `dependabot` for dependency updates [ .github/dependabot.yml:1-44]() and an auto-labeler to categorize PRs based on file paths (e.g., `dashboard/**` labels as `dashboard`) [ .github/labeler.yml:1-45]().

### Development Resources

Developers can use provided scripts to record demos or test the UI.
*   **Demo Recording**: `scripts/record_demo.py` uses Playwright to capture the dashboard flow and convert it to a high-quality GIF [scripts/record_demo.py:1-141]().

**Sources:** [CODE_OF_CONDUCT.md:1-69](), [.github/dependabot.yml:1-44](), [.github/labeler.yml:1-45](), [scripts/record_demo.py:1-141]()

---

## External Resources and Integration Map

The Edict system bridges natural language commands to a complex code entity space.

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        Command["User Instruction<br/>(圣旨)"]
        Chat["General Chat<br/>(闲聊)"]
    end

    subgraph "Code Entity Space (Edict System)"
        Taizi["Taizi (太子)<br/>agents/taizi/"]
        Zhongshu["Zhongshu (中书省)<br/>agents/zhongshu/"]
        Menxia["Menxia (门下省)<br/>agents/menxia/"]
        SixMinistries["Six Ministries (六部)<br/>agents/hubu, agents/libu, etc."]
        Kanban["Kanban Update Script<br/>scripts/kanban_update.py"]
    end

    Command --> Taizi
    Chat --> Taizi
    Taizi -->|"Extracts Title"| Zhongshu
    Zhongshu -->|"Writes Plan"| Kanban
    Kanban --> Menxia
    Menxia -->|"Approval/Veto"| SixMinistries
```

**Sources:** [ROADMAP.md:11-19](), [examples/README.md:11-16]()

### Support Channel Selection Matrix

| Need | Primary Resource | Method |
|------|------------------|--------|
| **Bug Reporting** | GitHub Issues | Open a new issue with environment details [ .github/ISSUE_TEMPLATE/question.md:15-20]() |
| **Technical Support** | WeChat Public Account | Direct message to `cft0808` [docs/wechat.md:64-70]() |
| **Feature Contribution** | Roadmap | Check `ROADMAP.md` for items marked "Suitable for first contribution" [ROADMAP.md:101-102]() |
| **Learning Architecture** | Examples | Review `examples/` for end-to-end task flows [examples/README.md:1-19]() |

**Sources:** [ROADMAP.md:1-107](), [docs/wechat.md:1-78](), [examples/README.md:1-19]()

---

# Page: Glossary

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