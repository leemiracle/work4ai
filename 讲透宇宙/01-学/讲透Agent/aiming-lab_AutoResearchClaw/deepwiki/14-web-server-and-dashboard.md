<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 14 Web Server and Dashboard · fetched 2026-11-13 -->

# Web Server and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



The AutoResearchClaw web server provides a high-level management interface and real-time monitoring system for the 23-stage research pipeline. Built on **FastAPI**, it serves as the central hub for multi-project orchestration, allowing users to initiate runs, monitor experiment logs via WebSockets, and interact with the system through a voice-enabled dashboard or external Model Context Protocol (MCP) tools.

### System Architecture Overview

The web infrastructure bridges the gap between low-level pipeline execution and the user interface. It manages project states, broadcasts real-time metrics, and handles asynchronous task dispatching to local or remote compute resources via the `TaskDispatcher` [researchclaw/servers/dispatcher.py:18-33]().

#### Code-to-System Mapping: Web Infrastructure
The following diagram illustrates how FastAPI routes and managers interact with the core pipeline entities and external protocols.

**Web Server Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        "Dashboard_UI"["Dashboard UI"]
        "Voice_Cmd"["Voice Commands"]
        "MCP_Client"["MCP Client (Claude/OpenClaw)"]
    end

    subgraph "Code Entity Space (FastAPI/MCP)"
        "APIRouter"["researchclaw.server.routes.pipeline.router"]
        "MCPServer"["researchclaw.mcp.server.ResearchClawMCPServer"]
        "ConnMgr"["ConnectionManager"]
    end

    subgraph "Pipeline Space"
        "Runner"["researchclaw.pipeline.runner.execute_pipeline"]
        "Artifacts"["/artifacts/{run_id}"]
        "Checkpoint"["checkpoint.json"]
    end

    "Dashboard_UI" <-- "WebSocket" --> "ConnMgr"
    "MCP_Client" -- "JSON-RPC" --> "MCPServer"
    "Voice_Cmd" --> "Voice_Interface"
    
    "APIRouter" -- "asyncio.create_task" --> "Runner"
    "MCPServer" -- "reads" --> "Checkpoint"
    "Runner" -- "writes" --> "Artifacts"
    "Runner" -- "updates" --> "Checkpoint"

    style "APIRouter" stroke-dasharray: 5 5
    style "MCPServer" stroke-dasharray: 5 5
```
**Sources:** [researchclaw/server/routes/pipeline.py:30-130](), [researchclaw/mcp/server.py:29-69](), [researchclaw/pipeline/__init__.py:1-2]()

---

### REST API and Routes
The web server exposes a comprehensive REST API for controlling the research lifecycle. Key functionalities include:
*   **Pipeline Control:** Endpoints like `/api/pipeline/start` [researchclaw/server/routes/pipeline.py:62-135]() and `/api/pipeline/stop` [researchclaw/server/routes/pipeline.py:138-148]() manage the background execution of the 23-stage process using `asyncio.create_task` [researchclaw/server/routes/pipeline.py:129]().
*   **Run History:** The `/api/runs` endpoint lists historical pipeline attempts by scanning the `artifacts/` directory and reading `checkpoint.json` files [researchclaw/server/routes/pipeline.py:175-193]().
*   **Status Tracking:** Real-time polling via `/api/pipeline/status` [researchclaw/server/routes/pipeline.py:151-157]() provides the current `run_id`, topic, and completion state.
*   **MCP Integration:** A `ResearchClawMCPServer` exposes pipeline operations as tools (e.g., `run_pipeline`, `get_pipeline_status`, `search_literature`) for external AI assistants via the `handle_tool_call` method [researchclaw/mcp/server.py:45-69]().

For details, see [REST API and Routes](#14.1).

**Sources:** [researchclaw/server/routes/pipeline.py:30-215](), [researchclaw/mcp/server.py:29-69]()

---

### Real-Time Dashboard and WebSocket Events
To provide live feedback during the often lengthy 23-stage process, the system utilizes a WebSocket-based event broadcaster.
*   **Live Metrics:** Real-time streaming of stage progress and experiment logs. The dashboard tracks the `checkpoint` data from the run directory [researchclaw/server/routes/pipeline.py:185-192]().
*   **Event Types:** Specialized events for stage starts, gate requirements (HITL), and terminal failures.
*   **Security:** Run ID validation ensures that directory access is restricted to the `artifacts/` root to prevent path traversal using `_validated_run_dir` [researchclaw/server/routes/pipeline.py:20-28](). Similar validation is performed in the MCP layer [researchclaw/mcp/server.py:18-26]().

For details, see [Real-Time Dashboard and WebSocket Events](#14.2).

**Sources:** [researchclaw/server/routes/pipeline.py:20-28](), [researchclaw/server/routes/pipeline.py:181-193](), [researchclaw/mcp/server.py:18-26]()

---

### Voice Interface
The dashboard includes an integrated voice interface designed for "hands-free" research monitoring and command execution.
*   **Multilingual Support:** Supports both English and Chinese command parsing for pipeline control.
*   **Workflow Integration:** Allows users to approve "Gate Stages" (Stages 5, 9, 20) via voice commands. The `auto_approve` flag in the `PipelineStartRequest` can be set to bypass these manual checks [researchclaw/server/routes/pipeline.py:33-39]().
*   **Feedback Loop:** Uses speech synthesis to announce critical pipeline milestones or errors detected during the background task execution [researchclaw/server/routes/pipeline.py:123-127]().

For details, see [Voice Interface](#14.3).

**Sources:** [researchclaw/server/routes/pipeline.py:33-39](), [researchclaw/server/routes/pipeline.py:123-127]()

---

### Dashboard Components and Visuals
The dashboard provides a visual command center for the researcher, mapping configuration settings to UI elements.

| Component | Description | Related Code/Config |
| :--- | :--- | :--- |
| **Pipeline Status** | Visual representation of the 23 stages [researchclaw/server/routes/pipeline.py:159-172](). | `Stage` Enum |
| **Log Streamer** | Real-time output from the experiment execution environment. | `execute_pipeline` |
| **Compute Monitor** | Tracks status of tasks dispatched via `TaskDispatcher` [researchclaw/servers/dispatcher.py:18-33](). | `TaskDispatcher` |
| **PRM Gate View** | Displays quality scores from the Process Reward Model judge for stages 5, 9, 15, and 20 [researchclaw/metaclaw_bridge/prm_gate.py:21-48](). | `ResearchPRMGate` |
| **Web Search Monitor** | Visualizes status of the `WebSearchAgent` as it crawls and extracts literature [researchclaw/web/agent.py:134-179](). | `WebSearchAgent` |

**Sources:** [researchclaw/server/routes/pipeline.py:159-172](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/metaclaw_bridge/prm_gate.py:21-48](), [researchclaw/web/agent.py:134-179]()

#### Data Flow: WebSocket Broadcaster
This diagram shows how internal pipeline events and checkpoints are translated into UI updates.

**Event Propagation Diagram**
```mermaid
sequenceDiagram
    participant P as Pipeline Stage
    participant C as checkpoint.json
    participant W as WebSocket (FastAPI)
    participant D as Dashboard UI

    P->>C: update(stage=9, status="done")
    Note right of C: Persistence layer
    W->>C: poll/watch checkpoint
    C-->>W: {last_completed_stage: 9}
    W->>D: Broadcast (type: "STAGE_COMPLETE", stage: 9)
    D->>D: Highlight Stage 9 Green
    Note over P,D: Real-time progress visualization
```
**Sources:** [researchclaw/server/routes/pipeline.py:185-192](), [researchclaw/mcp/server.py:88-92]()

---

