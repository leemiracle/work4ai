<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 10 Edict v2 Backend (Event-Driven Architecture) · fetched 2026-11-13 -->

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

