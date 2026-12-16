<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 4 Dashboard System (军机处看板) · fetched 2026-11-13 -->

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

