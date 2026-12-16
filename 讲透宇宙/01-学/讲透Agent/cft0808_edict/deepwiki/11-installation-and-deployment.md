<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 11 Installation and Deployment · fetched 2026-11-13 -->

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

