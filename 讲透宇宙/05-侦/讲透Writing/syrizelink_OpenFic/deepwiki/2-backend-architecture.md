<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/projects.py
- backend/app/api/routers/tasks.py
- backend/app/core/pinyin.py
- backend/app/main.py
- backend/app/storage/database.py
- backend/app/storage/repos/project_repo.py
- backend/app/storage/services/project_service.py
- backend/tests/api/test_projects.py
- backend/tests/api/test_tasks.py
- backend/tests/test_main.py
- frontend/src/features/projects/pages/projects-page.tsx

</details>



The OpenFic backend is a high-performance asynchronous application built with **FastAPI**. It serves as the central orchestrator for the AI writing engine, managing the persistence layer, the background job worker, and the real-time agent runtime.

## Application Lifecycle & Startup

The backend follows a strict startup and shutdown sequence managed by the FastAPI `lifespan` context manager [backend/app/main.py:347-417](). During startup, the system performs critical maintenance tasks before accepting API requests.

### Maintenance Mode
If the database requires heavy operations (e.g., migrating the checkpoint database to incremental auto-vacuum or backfilling revision blobs), the application enters a **Maintenance State** [backend/app/main.py:93](). During this phase, progress is emitted via `stdout` for the desktop shell to track [backend/app/main.py:208-231]().

### Startup Sequence
1.  **Database Init**: Runs Alembic migrations to bring the SQLite schema to the latest version [backend/app/storage/database.py:73-77]().
2.  **State Recovery**: Resets tasks that were interrupted by a previous shutdown [backend/app/main.py:140-168]().
3.  **Model Seeding**: Populates the database with built-in model providers [backend/app/main.py:181-187]().
4.  **Resource Cleanup**: Prunes unreachable agent checkpoints and orphaned attachments [backend/app/main.py:189-201]().
5.  **Service Activation**: Starts the `BackgroundSupervisor` for async jobs [backend/app/main.py:389-390]() and the `AuditQueue` for LLM logging [backend/app/main.py:392-393]().

**Sources:**
- [backend/app/main.py:347-417]() (Lifespan implementation)
- [backend/app/maintenance.py:1-20]() (Maintenance state definition)
- [backend/app/storage/database.py:73-77]() (DB Initialization)

---

## System Components

The following diagram illustrates the relationship between the core backend subsystems and their corresponding code entities.

### Backend Entity Mapping
```mermaid
graph TD
    subgraph "API Layer"
        FastAPI["FastAPI App (app/main.py)"]
        Routers["Routers (app/api/routers/*)"]
        SocketIO["Socket.IO (app/socket.py)"]
    end

    subgraph "Storage Layer"
        SQLA["SQLAlchemy Engine (app/storage/database.py)"]
        Repos["Repositories (app/storage/repos/*)"]
        Checkpointer["AsyncSqliteSaver (app/agent_runtime/runner/checkpointer.py)"]
    end

    subgraph "Execution Layer"
        Supervisor["BackgroundSupervisor (app/background/runtime/supervisor.py)"]
        AgentRuntime["SessionRunner (app/agent_runtime/runner/session.py)"]
    end

    FastAPI --> Routers
    Routers --> Repos
    Routers --> AgentRuntime
    AgentRuntime --> Checkpointer
    Repos --> SQLA
    Supervisor --> SQLA
```
**Sources:**
- [backend/app/main.py:25-57]() (Router imports)
- [backend/app/storage/database.py:40-53]() (Engine creation)
- [backend/app/background/runtime/supervisor.py:1-50]() (Supervisor definition)

---

## Subsystem Overviews

### API Layer & Routers
The API is organized into functional routers (e.g., `projects`, `chapters`, `agent_runtime`). It uses **Pydantic** for request validation and response serialization. A custom `AccessLogMiddleware` handles request logging, while `AuthMiddleware` manages session security.
*   **For details, see [API Layer & Routers](#2.1).**

### Storage Layer: Database & Migrations
OpenFic uses **SQLite** with **SQLAlchemy 2.0 (Async)**. The database is optimized for local performance using `WAL` mode and custom SQLite functions for Chinese Pinyin search, allowing users to search projects and characters using initials (e.g., searching "hxxm" for "红星项目") [backend/app/storage/database.py:26-34]().
*   **For details, see [Storage Layer: Database & Migrations](#2.2).**

### Background Job System
Long-running operations such as chapter summarization, export generation, and RAG index rebuilding are handled by the `BackgroundSupervisor`. This system uses a **ZMQ-based** internal transport to communicate between the FastAPI process and worker processes, ensuring the UI remains responsive.
*   **For details, see [Background Job System](#2.3).**

### Settings & Configuration API
The settings system manages global application state, including LLM provider credentials, agent tool permissions, and editor preferences. It employs a "lazy-merge" strategy where local modifications are merged with system defaults at runtime.
*   **For details, see [Settings & Configuration API](#2.4).**

---

## Real-time Integration (Socket.IO)

The backend utilizes `python-socketio` to provide real-time updates to the frontend. This is primarily used for:
*   **Agent Streaming**: Pushing LLM token deltas and tool execution status to the sidebar.
*   **Maintenance Updates**: Streaming database vacuuming and migration progress [backend/app/main.py:221-231]().
*   **State Sync**: Notifying the UI when background tasks complete or when chapters are updated by the agent.

### Event Flow Diagram
```mermaid
sequenceDiagram
    participant FE as Frontend (React)
    participant BE as FastAPI Router
    participant AR as AgentRuntime
    participant SIO as Socket.IO Server

    FE->>BE: POST /api/v1/agent/run
    BE->>AR: Start SessionRunner
    loop Agent Execution
        AR->>SIO: emit("agent_event", delta)
        SIO-->>FE: Stream Token/Tool Status
    end
    AR->>BE: Finalize Result
    BE-->>FE: HTTP 200 OK
```

**Sources:**
- [backend/app/socket.py:1-30]() (Socket initialization)
- [backend/app/main.py:95]() (Socket integration in app)
- [backend/app/api/routers/agent_runtime.py:1-100]() (Agent execution flow)

---

