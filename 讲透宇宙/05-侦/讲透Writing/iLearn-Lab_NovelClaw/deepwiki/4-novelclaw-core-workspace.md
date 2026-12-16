<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 4 NovelClaw Core Workspace · fetched 2026-11-12 -->

# NovelClaw Core Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/workflow/executor.py

</details>



The **NovelClaw Core Workspace** (running on port `8012`) is the primary environment for long-form fiction generation and narrative management. It integrates a FastAPI backend with a sophisticated multi-agent workflow engine to handle complex storytelling tasks, from initial ideation to multi-chapter manuscript production.

### High-Level Architecture

The workspace is built on a decoupled architecture where the web server manages state and user interaction, while a dedicated worker process handles the computationally expensive generation logic.

```mermaid
graph TD
    subgraph "Web Layer (Port 8012)"
        A["FastAPI App [main.py]"] --> B["SQLAlchemy DB [app.db]"]
        A --> C["Jinja2 Templates [Console UI]"]
    end

    subgraph "Execution Layer"
        D["Job Runner [job_runner.py]"] --> E["CompositiveExecutor [executor.py]"]
        E --> F["OpenClawManager [claw_manager.py]"]
        E --> G["Memory System [rag/]"]
    end

    A -- "Creates Job" --> B
    D -- "Polls & Executes" --> B
    E -- "Logs Events" --> H["progress.log / worker.log"]
    A -- "Polls Progress" --> H
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:1-50](), [apps/novelclaw/workflow/executor.py:30-73]()

---

### Web Portal Backend
The backend is a FastAPI application that serves as the administrative and operational hub. It manages user authentication, provider configurations (LLM API keys), and the lifecycle of generation sessions.

*   **Route Management:** Handles endpoints for chat, storyboard editing, memory bank management, and manuscript exports.
*   **Security:** Uses Fernet encryption for sensitive API credentials and bcrypt for user passwords.
*   **Persistence:** Tracks `GenerationJob`, `IdeaCopilotSession`, and `ProviderConfig` via SQLAlchemy.

For details, see [Web Portal Backend](#4.1).

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:1-100]()

---

### Job Execution and Worker Process
To prevent long-running LLM calls from blocking the web server, NovelClaw utilizes a threaded `job_runner.py`.

*   **Worker Process:** Jobs are executed in a subprocess or dedicated thread, communicating with the frontend via filesystem IPC (`progress.log`, `claw_ask.json`).
*   **Lifecycle:** Includes stall detection and startup recovery to ensure interrupted jobs can be resumed or safely failed.

For details, see [Job Execution and Worker Process](#4.2).

---

### Console UI and Templates
The "Console" is a Jinja2-based single-page-application-like interface. It provides a specialized environment for "Human-in-the-Loop" writing.

*   **Sidebar Navigation:** Provides quick access to "Memory Zones" (Premise, Author Brief, Canon State) and "Craft Tools" (Style, Characters, World).
*   **Contextual UI:** The sidebar uses a `session_suffix` to maintain state across different views of the same project [apps/novelclaw/local_web_portal/app/templates/base.html:30-31]().

For details, see [Console UI and Templates](#4.3).

---

### Dashboard and Live Run Interface
The Dashboard is the primary workspace where the transition from ideation to generation occurs.

*   **Idea Copilot Phase:** An interactive chat interface used to refine the story premise.
*   **Live Run:** Once a job starts, the UI switches to a real-time monitoring mode, displaying the "Mission Focus" and live logs from the `CompositiveExecutor`.

For details, see [Dashboard and Live Run Interface](#4.4).

---

### Core Entity Mapping
This diagram bridges the functional workspace components to their respective code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["'Write a Sci-Fi Novel'"]
        State["'Current Chapter Progress'"]
    end

    subgraph "Code Entity Space"
        Direction --> |"POST /idea-copilot/reply"| Agent["IdeaCopilotAgent"]
        Agent --> |"Creates"| Job["GenerationJob [Model]"]
        Job --> |"Managed by"| Runner["JobRunner [job_runner.py]"]
        Runner --> |"Invokes"| Exec["CompositiveExecutor [executor.py]"]
        Exec --> |"Updates"| Mem["MemorySystem [rag/memory_system.py]"]
    end
```
**Sources:** [apps/novelclaw/workflow/executor.py:30-73](), [apps/novelclaw/local_web_portal/app/main.py:1-50]()

### Workflow Orchestration
The `CompositiveExecutor` acts as the "brain" of the workspace, coordinating various specialized agents.

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Coordinates agents and chapter loops | `CompositiveExecutor` [apps/novelclaw/workflow/executor.py:30]() |
| **Autonomous Agent** | Handles tool-use and "Claw Mode" | `OpenClawManager` [apps/novelclaw/workflow/claw_manager.py:1]() |
| **Quality Control** | Scores and evaluates drafts | `RewardSystem` [apps/novelclaw/workflow/reward_system.py:1]() |
| **Memory Manager** | Maintains narrative continuity | `MemorySystem` [apps/novelclaw/rag/memory_system.py:1]() |

**Sources:** [apps/novelclaw/workflow/executor.py:164-178]()

---

