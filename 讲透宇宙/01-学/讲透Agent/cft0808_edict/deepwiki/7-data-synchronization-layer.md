<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 7 Data Synchronization Layer · fetched 2026-11-13 -->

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

