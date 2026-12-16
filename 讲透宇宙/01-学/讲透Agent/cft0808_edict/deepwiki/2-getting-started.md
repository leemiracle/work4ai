<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 2 Getting Started · fetched 2026-11-13 -->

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

