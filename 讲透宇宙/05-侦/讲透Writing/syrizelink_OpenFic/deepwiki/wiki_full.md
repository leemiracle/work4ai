# Page: OpenFic Overview

# OpenFic Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- .release-please-manifest.json
- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- backend/README.md
- backend/pyproject.toml
- backend/uv.lock
- demo.png
- desktop/README.md
- desktop/package.json
- docker-compose.yml
- docs/develop/commit-conventions.md
- frontend/README.md
- frontend/package.json
- frontend/src/components/circular-progress.tsx

</details>



OpenFic is an all-in-one, AI-native writing tool designed specifically for fiction authors. Unlike generic text generators, OpenFic emphasizes **Human-AI co-writing**, where AI agents assist with world-building, character consistency, and plot expansion while leaving creative control in the hands of the author [README.md:20-31](). 

The system is built as a cross-platform monorepo, supporting deployment via Docker, Python package (pip), or a native Desktop application [README.md:53-84]().

### System Architecture

OpenFic utilizes a three-tier architecture to provide a seamless experience across different environments. The backend serves as the core engine, handling LLM orchestration and data persistence, while the frontend provides a specialized writing environment. The desktop tier wraps these into a single executable for local-first usage.

#### High-Level Component Relationship
This diagram bridges the conceptual "Three Tiers" to the actual code entry points and packages defined in the repository.

```mermaid
graph TD
    subgraph "Frontend Space (React/Vite)"
        UI["openfic-frontend"] -- "Socket.IO / REST" --> API
    end

    subgraph "Backend Space (FastAPI)"
        API["FastAPI App"]
        Agent["LangGraph Agent Runtime"]
        DB[("SQLite (SQLModel)")]
        Vector[("LanceDB Vector Store")]
        
        API --> Agent
        Agent --> DB
        Agent --> Vector
    end

    subgraph "Desktop Space (Electron)"
        Shell["openfic-desktop"] -- "Manages" --> Runtime["Portable Python Runtime"]
        Runtime -- "Executes" --> API
        Shell -- "Loads" --> UI
    end

    %% Code Entity Associations
    style UI stroke-dasharray: 5 5
    style API stroke-dasharray: 5 5
    style Shell stroke-dasharray: 5 5
```
**Sources:** [frontend/package.json:1-5](), [backend/pyproject.toml:5-8](), [desktop/package.json:1-5](), [README.md:37-50]()

---

### Key Capabilities

OpenFic integrates several advanced technical subsystems to support long-form fiction writing:

*   **AI Agent Runtime:** Powered by `langgraph`, the system uses a ReAct-style loop to allow agents to read and write chapters, query world information, and interact with the user [backend/pyproject.toml:54]().
*   **Multi-Provider LLM Support:** Native integration for OpenAI, Anthropic, Google Gemini, DeepSeek, and OpenRouter, as well as any OpenAI-compatible API [backend/pyproject.toml:43-53]().
*   **Agentic RAG (Retrieval-Augmented Generation):** Uses `lancedb` and `fastembed` to perform semantic search across millions of words, ensuring agents maintain context of past chapters and world settings [backend/pyproject.toml:42,73]().
*   **Local-First Persistence:** Data is stored in a local SQLite database using `SQLModel` and `aiosqlite`, ensuring privacy and offline availability [backend/pyproject.toml:30,67-68]().
*   **Specialized Writing Editor:** A custom Tiptap-based editor optimized for fiction, featuring auto-indentation and punctuation conversion [frontend/package.json:45-63]().

---

### Technical Navigation

The following diagram maps the logical subsystems to their primary implementation directories in the codebase.

```mermaid
graph LR
    Root["/ (Monorepo Root)"] --> Backend["backend/app/"]
    Root --> Frontend["frontend/src/"]
    Root --> Desktop["desktop/src/"]

    subgraph "Backend Entities"
        Backend --> Agents["agents/ (LangGraph logic)"]
        Backend --> Storage["storage/ (SQLModel & Migrations)"]
        Backend --> Routers["api/routers/ (FastAPI endpoints)"]
    end

    subgraph "Frontend Entities"
        Frontend --> Editor["components/editor/ (Tiptap)"]
        Frontend --> Sidebar["components/assistant/ (AI UI)"]
        Frontend --> Store["store/ (Zustand state)"]
    end

    subgraph "Desktop Entities"
        Desktop --> Main["main/ (Electron bootstrap)"]
        Desktop --> Setup["setup/ (Runtime provisioning)"]
    end
```
**Sources:** [backend/pyproject.toml:109](), [frontend/package.json:2-5](), [desktop/package.json:20]()

---

### Wiki Structure & Child Pages

To dive deeper into specific areas of the codebase, please refer to the following sections:

#### 1.1 [Getting Started & Deployment](#1.1)
Covers how to get the system running. It includes instructions for:
*   **Docker:** Using the `ghcr.io/syrizelink/openfic` image [README.md:55-61]().
*   **Pip:** Installing the `openfic` package and using the `openfic serve` CLI command [backend/pyproject.toml:83-84]().
*   **Desktop:** Running the Electron-based native application [desktop/package.json:23-25]().

#### 1.2 [Project Structure & Monorepo Layout](#1.2)
Detailed breakdown of the repository organization:
*   **`backend/`**: FastAPI application, Python dependencies managed via `uv` [backend/pyproject.toml:1-81]().
*   **`frontend/`**: React SPA built with Vite and pnpm [frontend/package.json:1-125]().
*   **`desktop/`**: Electron wrapper and runtime provisioning scripts [desktop/package.json:1-67]().

For a full list of terminology used throughout this documentation, see the [Glossary](#9).

**Sources:** [README.md:53-84](), [backend/pyproject.toml:1-131](), [frontend/package.json:1-125](), [desktop/package.json:1-67]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- CONTRIBUTING.md
- Dockerfile
- README.md
- README_EN.md
- backend/README.md
- backend/app/api/routers/background.py
- backend/app/api/routers/health.py
- backend/app/background/jobs/definitions/session_title.py
- backend/app/background/jobs/repos.py
- backend/app/background/jobs/service.py
- backend/app/background/runtime/supervisor.py
- backend/app/background/runtime/worker.py
- backend/app/cli.py
- backend/app/retrieval/engine.py
- backend/justfile
- backend/tests/api/test_health.py
- backend/tests/api/test_retrieval_index.py
- backend/tests/background/test_background_jobs.py
- backend/tests/background/test_retrieval_chapter_index_batch.py
- backend/tests/background/test_supervisor_socket_bridge.py
- backend/tests/retrieval/test_service.py
- backend/tests/test_cli.py
- demo.png
- desktop/README.md
- docker-compose.yml
- docs/develop/commit-conventions.md
- frontend/README.md
- frontend/patches/streamdown@2.5.0.patch
- frontend/pnpm-lock.yaml
- frontend/pnpm-workspace.yaml
- frontend/src/components/circular-progress.tsx

</details>



OpenFic is a multi-tier application designed for AI-native fiction writing. This page covers the technical procedures for installing, configuring, and running the system across different environments, including Docker, Python (pip), and the standalone Desktop application.

## Deployment Overview

OpenFic can be deployed in three primary ways, each targeting different use cases:
*   **Docker**: Recommended for self-hosting and server environments.
*   **pip/PyPI**: Best for developers and users who prefer managing their own Python environment.
*   **Desktop App**: Targeted at end-users, providing a zero-config native experience with a bundled runtime.

### Data Flow & Architecture Diagram

The following diagram illustrates the relationship between the deployment entrypoints and the core system components.

"System Deployment & Data Flow"
```mermaid
graph TD
    subgraph "Entrypoints"
        [CLI_Entry] --> |"app.cli:main"| [FastAPI_App]
        [Docker_Entry] --> |"uvicorn app.main:app"| [FastAPI_App]
        [Desktop_Entry] --> |"IPC / Local Process"| [FastAPI_App]
    end

    subgraph "Core Backend"
        [FastAPI_App] --> [BackgroundSupervisor]
        [FastAPI_App] --> [Database_SQLite]
        [BackgroundSupervisor] --> [BackgroundWorker]
        [BackgroundWorker] --> [ZmqTransport]
    end

    subgraph "Storage"
        [Database_SQLite] -.-> |"Default: ~/.openfic"| [Data_Dir]
        [LanceDB_Index] -.-> |"Vector Store"| [Data_Dir]
    end

    [FastAPI_App] -- "Socket.IO / REST" --> [Frontend_React]

    %% Source Citations
    %% [backend/app/cli.py:54-78]()
    %% [backend/app/background/runtime/supervisor.py:36-65]()
    %% [Dockerfile:40-47]()
```
Sources: `[backend/app/cli.py:54-78]()`, `[backend/app/background/runtime/supervisor.py:36-65]()`, `[Dockerfile:40-47]()`.

---

## Environment Configuration

OpenFic uses environment variables for global configuration. When using the CLI, these are typically resolved in `app.cli` before the server starts `[backend/app/cli.py:54-61]()`.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `OPENFIC_DATA_DIR` | Directory for SQLite DB, logs, and vector indexes. | `~/.openfic` |
| `OPENFIC_SERVER_HOST` | The host address the backend binds to. | `127.0.0.1` |
| `OPENFIC_SERVER_PORT` | The port the backend listens on. | `8000` |
| `OPENFIC_AUTH_PASSWORD` | Optional password for application-level protection. | `None` |
| `OPENFIC_FRONTEND_DIST` | Path to pre-built frontend assets (used in production). | `None` |

### Data Directory Setup
The `_ensure_data_dir` function in `app.cli` guarantees that the storage location exists. If `OPENFIC_DATA_DIR` is not provided, it defaults to a hidden directory in the user's home folder `[backend/app/cli.py:32-39]()`.

---

## Docker Deployment (Recommended)

The Docker image is a multi-stage build that compiles the React frontend using Node.js and packages it with a Python 3.12-slim backend `[Dockerfile:4-47]()`.

### Docker Run
```bash
docker run -d \
  -p 8000:8000 \
  -v "openfic_data:/data" \
  -e OPENFIC_DATA_DIR=/data \
  --name openfic \
  ghcr.io/syrizelink/openfic:latest
```

### Docker Compose
A standard `docker-compose.yml` is provided for simplified orchestration.
```yaml
services:
  openfic:
    image: ghcr.io/syrizelink/openfic:latest
    ports:
      - "8000:8000"
    volumes:
      - openfic_data:/data
    environment:
      - OPENFIC_DATA_DIR=/data
volumes:
  openfic_data:
```
Sources: `[Dockerfile:40-47]()`, `[docker-compose.yml:1-11]()`.

---

## Pip / CLI Installation

For local Python environments, OpenFic is distributed as a standard package.

### Installation
```bash
pip install openfic
```

### CLI Usage
The package exposes an `openfic` entrypoint defined in `app.cli:main` `[backend/app/cli.py:100-113]()`.

*   **Start Server**: `openfic serve`
*   **Custom Host/Port**: `openfic serve --host 0.0.0.0 --port 9000`
*   **Auth Protection**: `openfic serve --auth-password mysecret`
*   **Check Version**: `openfic version`

### Windows Loop Factory
On Windows, OpenFic forces the use of `asyncio.SelectorEventLoop` via a custom factory `_windows_selector_loop_factory` `[backend/app/cli.py:21-29]()`. This is required because `pyzmq` (used in the background job system) requires `add_reader` support, which is unavailable in the default Proactor loop on Windows `[backend/app/cli.py:25-29]()`.

Sources: `[backend/app/cli.py:80-97]()`, `[backend/app/cli.py:21-29]()`.

---

## Desktop Application

The desktop version wraps the backend and frontend into an Electron shell. It handles the "Portable Python" runtime provisioning automatically.

### Runtime Provisioning Logic
When the desktop app starts, it executes the following sequence:
1.  **Environment Check**: Locates or downloads a portable Python 3.12 distribution.
2.  **Venv Management**: Creates a virtual environment and installs `openfic` using the `uv` package manager.
3.  **Backend Lifecycle**: Invokes `openfic serve` as a child process and manages its lifecycle through the Electron main process.

---

## Background Services Initialization

Regardless of the deployment method, the `BackgroundSupervisor` is responsible for starting the job infrastructure during the FastAPI startup sequence `[backend/app/background/runtime/supervisor.py:36-65]()`.

"Background System Initialization"
```mermaid
sequenceDiagram
    participant CLI as app.cli:handle_serve
    participant Main as app.main:app
    participant Super as BackgroundSupervisor
    participant ZMQ as ZmqBackgroundTransport

    CLI->>Main: Start Uvicorn
    Main->>Super: start()
    Super->>Super: register_all_background_jobs()
    Super->>ZMQ: start() (Job/Event Endpoints)
    Super->>Super: _recover_stale_jobs()
    Note over Super: Spawns Workers & Watchdog
    Super->>Super: _run_event_bridge()
```
Sources: `[backend/app/cli.py:54-78]()`, `[backend/app/background/runtime/supervisor.py:36-65]()`, `[backend/app/background/runtime/supervisor.py:109-122]()`.

### Stale Job Recovery
During startup, the supervisor runs `_recover_stale_jobs`, which utilizes the `BackgroundWatchdog` to identify jobs that were interrupted (e.g., due to a crash or sudden shutdown) and moves them to terminal states to prevent orphaned locks `[backend/app/background/runtime/supervisor.py:123-135]()`.

---

# Page: Project Structure & Monorepo Layout

# Project Structure & Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/package-check.yml
- .github/workflows/package.yml
- .github/workflows/pr-check.yml
- .github/workflows/pr-template.yml
- .github/workflows/release.yml
- .release-please-manifest.json
- CHANGELOG.md
- backend/pyproject.toml
- backend/tests/agent_runtime/runner/test_session_runner_persistence.py
- backend/uv.lock
- desktop/electron-builder.yml
- desktop/package.json
- desktop/pnpm-lock.yaml
- desktop/src/main/protocol.ts
- desktop/src/ui/main.tsx
- desktop/src/ui/ui.html
- desktop/tests/main/runtime-smoke.mjs
- frontend/package.json
- frontend/scripts/generate-precachelist.mjs
- frontend/src/components/streaming-markdown.tsx
- frontend/src/lib/limited-code-highlighter.ts
- frontend/vite.config.ts
- release-please-config.json

</details>



OpenFic is organized as a monorepo containing three distinct architectural tiers: a FastAPI backend, a React-based frontend, and an Electron desktop wrapper. This structure allows the application to be deployed as a standard web service (via Docker/PyPI) or as a standalone desktop application with a bundled Python runtime.

## Monorepo Overview

The repository is divided into three primary directories, each managed by its own package manager and configuration suite.

| Directory | Role | Technology Stack | Package Manager |
| :--- | :--- | :--- | :--- |
| `backend/` | API, Agent Runtime, & RAG | FastAPI, LangGraph, SQLAlchemy, LanceDB | `uv` |
| `frontend/` | Web User Interface | React, Vite, Tiptap, Zustand | `pnpm` |
| `desktop/` | Desktop Shell & Provisioning | Electron, TypeScript | `pnpm` |

### System Tier Interaction

The following diagram illustrates the relationship between the three tiers and the data flow during local execution.

**Tier Interaction and Data Flow**
```mermaid
graph TD
    subgraph "Desktop Tier (Electron)"
        DesktopApp["desktop/src/main/main.ts"]
        Preload["desktop/src/main/preload.ts"]
        RuntimeProv["desktop/src/main/runtime.ts"]
    end

    subgraph "Frontend Tier (React)"
        UI["frontend/src/App.tsx"]
        SocketClient["socket.io-client"]
        ApiClient["axios"]
    end

    subgraph "Backend Tier (FastAPI)"
        FastAPI["backend/app/main.py"]
        AgentRuntime["backend/app/agent_runtime/"]
        Storage["backend/app/storage/"]
    end

    UI -->|IPC via openficDesktop| DesktopApp
    DesktopApp -->|Manage Process| FastAPI
    UI -->|HTTP Requests| ApiClient
    ApiClient -->|REST API| FastAPI
    UI -->|Events| SocketClient
    SocketClient -->|WebSocket/WSIO| FastAPI
    RuntimeProv -->|Provision Python| FastAPI
    FastAPI -->|ORM/SQL| Storage
    FastAPI -->|Invoke| AgentRuntime
```
Sources: [desktop/package.json:20-20](), [backend/pyproject.toml:35-35](), [frontend/package.json:83-83](), [frontend/package.json:98-98]()

---

## Backend (`backend/`)

The backend is a Python package named `openfic` [backend/pyproject.toml:6-7](). It serves as the core intelligence engine, handling LLM orchestration and data persistence.

*   **Configuration**: Managed via `pyproject.toml`. It defines the CLI entry point `openfic = "app.cli:main"` [backend/pyproject.toml:83-84]().
*   **Build System**: Uses `hatchling` as the build backend [backend/pyproject.toml:1-3]().
*   **Key Dependencies**:
    *   `fastapi`: Web framework [backend/pyproject.toml:35-35]().
    *   `langgraph`: Agent state machine orchestration [backend/pyproject.toml:54-54]().
    *   `lancedb`: Vector database for RAG [backend/pyproject.toml:42-42]().
    *   `sqlalchemy` & `sqlmodel`: Database ORM [backend/pyproject.toml:67-68]().

Sources: [backend/pyproject.toml:1-84]()

---

## Frontend (`frontend/`)

The frontend is a Single Page Application (SPA) built with React and Vite [frontend/package.json:114-122]().

*   **Build Pipeline**: The `build` script runs `vp build` (Vite Plus) followed by a precache list generation for service workers [frontend/package.json:6-7]().
*   **Editor**: Built on `@tiptap/core` with extensive extensions for fiction writing [frontend/package.json:45-63]().
*   **Visualization**: Uses `@nivo` for writing activity charts and `@xyflow/react` for agent graph visualizations [frontend/package.json:33-36](), [frontend/package.json:64-64]().
*   **State Management**: Utilizes `zustand` for client-side state and `@tanstack/react-query` for server-state synchronization [frontend/package.json:106-106](), [frontend/package.json:44-44]().

Sources: [frontend/package.json:1-125]()

---

## Desktop (`desktop/`)

The desktop tier provides a native shell for the web application, specifically handling the complexities of local environment setup.

*   **Main Process**: Entry point is `dist/main/main.js` [desktop/package.json:20-20]().
*   **Runtime Provisioning**: A critical feature of the desktop app is the automatic provisioning of a portable Python environment, ensuring the backend can run without requiring the user to install Python manually.
*   **Build Configuration**: Defined in `electron-builder.yml`. It packages the frontend assets from `../frontend/dist` into the `extraResources` directory [desktop/electron-builder.yml:22-26]().
*   **Distribution**: Supports Windows (NSIS, ZIP), macOS (DMG, ZIP), and Linux (AppImage, tar.gz) [desktop/electron-builder.yml:30-61]().

Sources: [desktop/package.json:1-67](), [desktop/electron-builder.yml:1-61]()

---

## Build & Release Pipeline

OpenFic uses GitHub Actions to automate the build and distribution process across all tiers.

**Build Artifact Mapping**
```mermaid
graph LR
    Repo["GitHub Repository"]
    
    subgraph "CI Workflows"
        PC["package-check.yml"]
        REL["release.yml"]
        PKG["package.yml"]
    end

    Repo --> PC
    Repo --> REL
    REL -->|Triggers Tag| PKG

    subgraph "Artifacts"
        PyPI["PyPI: openfic (Wheel)"]
        Docker["Docker Hub: openfic (Image)"]
        Desktop["GitHub Releases: .exe, .dmg, .AppImage"]
    end

    PKG -->|uv build| PyPI
    PKG -->|docker build| Docker
    PKG -->|electron-builder| Desktop
```

### Release Process
1.  **Version Management**: Managed by `release-please`. It tracks changes across `backend/pyproject.toml`, `frontend/package.json`, and `desktop/package.json` to keep versions synchronized [release-please-config.json:22-38]().
2.  **Lockfile Synchronization**: When a release PR is created, a workflow automatically runs `uv lock` in the `backend/` directory to ensure the Python dependency graph is up to date [ .github/workflows/release.yml:42-67]().
3.  **Desktop Packaging**: The `package.yml` workflow performs a multi-stage build:
    *   Builds the frontend SPA [ .github/workflows/package.yml:67-71]().
    *   Builds the Python Wheel [ .github/workflows/package.yml:140-142]().
    *   Combines them into the Electron shell using `electron-builder` [ .github/workflows/package.yml:164-166]().

Sources: [release-please-config.json:1-41](), [ .github/workflows/release.yml:1-67](), [ .github/workflows/package.yml:1-203]()

---

# Page: Backend Architecture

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

# Page: API Layer & Routers

# API Layer & Routers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/audit.py
- backend/app/api/routers/dashboard.py
- backend/app/api/routers/projects.py
- backend/app/api/routers/settings.py
- backend/app/api/routers/tasks.py
- backend/app/api/schemas/audit.py
- backend/app/api/schemas/dashboard.py
- backend/app/api/schemas/setting.py
- backend/app/core/pinyin.py
- backend/app/main.py
- backend/app/storage/database.py
- backend/app/storage/migrations/versions/1021_optimize_dashboard_queries.py
- backend/app/storage/repos/dashboard_repo.py
- backend/app/storage/repos/project_repo.py
- backend/app/storage/repos/writing_activity_repo.py
- backend/app/storage/services/chapter_service.py
- backend/app/storage/services/dashboard_service.py
- backend/app/storage/services/project_service.py
- backend/app/storage/services/writing_activity_service.py
- backend/tests/agent_runtime/tools/test_dispatch_subagent.py
- backend/tests/api/test_chapters.py
- backend/tests/api/test_dashboard_llm.py
- backend/tests/api/test_dashboard_writing.py
- backend/tests/api/test_projects.py
- backend/tests/api/test_settings.py
- backend/tests/api/test_tasks.py
- backend/tests/api/test_volumes.py
- backend/tests/test_main.py
- frontend/src/features/projects/pages/projects-page.tsx
- frontend/src/features/settings/components/editor-settings.tsx
- frontend/src/features/settings/lib/settings-api.ts
- frontend/src/features/settings/lib/settings.types.ts
- frontend/src/features/writing/components/chapter-editor.tsx
- frontend/src/features/writing/lib/editor-config.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/styles/overrides/tiptap.css

</details>



The API layer of OpenFic is built on **FastAPI**, providing a structured, asynchronous interface for the frontend and desktop tiers. It handles request validation via Pydantic schemas, manages the application lifespan (including database and background worker initialization), and exposes a wide array of routers for project management, AI agent interaction, and system configuration.

## Application Entry Point & Lifespan

The backend application is initialized in `backend/app/main.py`. It utilizes an `asynccontextmanager` to handle the `lifespan` of the application, ensuring that resources like the database, ZMQ background supervisor, and AI audit queues are correctly started and stopped [backend/app/main.py:5-84]().

### Startup Sequence
1.  **Database Initialization**: Connects to SQLite and runs maintenance tasks like `vacuum` and `incremental auto-vacuum` migrations if necessary [backend/app/main.py:96-97, 221-231]().
2.  **State Recovery**: Resets tasks that were interrupted by previous shutdowns and cancels orphaned agent runs [backend/app/main.py:140-168]().
3.  **Service Boot**: Starts the `BackgroundSupervisor` for long-running jobs and the `AuditQueue` for LLM logging [backend/app/main.py:59, 81-82]().
4.  **Model Seeding**: Loads built-in model definitions into the database [backend/app/main.py:91, 181-187]().

**Sources:** [backend/app/main.py:1-202](), [backend/app/storage/database.py:1-100]()

---

## Router Architecture

OpenFic uses a modular router structure. Each functional area is isolated into its own router file within `backend/app/api/routers/` and registered in the main FastAPI app [backend/app/main.py:25-57]().

### Request & Response Flow
The following diagram illustrates how a request (e.g., updating a chapter) flows through the API layer to the storage layer.

**Data Flow: API to Storage**
```mermaid
graph TD
    Client["Frontend Client"] -- "PUT /api/v1/chapters/{id}" --> API["FastAPI Router (chapters.py)"]
    API -- "Schema Validation" --> Pydantic["ChapterUpdateRequest"]
    Pydantic -- "Valid Data" --> Service["ChapterService"]
    Service -- "Transaction" --> Repo["ChapterRepo"]
    Repo -- "SQLAlchemy Async" --> DB[("SQLite (WAL Mode)")]
    DB -. "Result" .-> Repo
    Repo -. "Model" .-> Service
    Service -. "DTO" .-> API
    API -- "JSON Response" --> Client
```
**Sources:** [backend/app/api/routers/chapters.py:1-50](), [backend/app/storage/services/chapter_service.py:1-100](), [backend/app/main.py:25-57]()

---

## Key API Routers

### Settings & Configuration
The `settings` router manages application-wide preferences, including UI themes, editor behavior, and AI tool permissions [backend/app/api/routers/settings.py:75-93]().

*   **Persistence**: Settings are stored as key-value pairs in the `setting` table. The backend merges user-defined values with hardcoded `DEFAULT_SETTINGS` [backend/app/api/routers/settings.py:95-123]().
*   **Agent Settings Lock**: To prevent configuration drift during active AI operations, certain settings are locked if `has_active_agent_sessions` returns true [backend/app/api/routers/settings.py:126-136]().
*   **Tool Permissions**: Manages the `AgentToolPermissionItem` list, which controls whether the agent can execute specific tools (modes: `allow`, `ask`, `deny`) [backend/app/api/schemas/setting.py:9-15](), [backend/app/api/routers/settings.py:139-160]().

**Sources:** [backend/app/api/routers/settings.py:1-200](), [backend/app/api/schemas/setting.py:1-160](), [backend/tests/api/test_settings.py:20-64]()

### Writing & Project Management
*   **Projects**: Handles CRUD for story projects, including title, description, and metadata [backend/app/api/routers/projects.py:1-50]().
*   **Chapters & Volumes**: Manages the hierarchy of the manuscript. Chapters support content limits (lines/characters) enforced during updates [frontend/src/features/writing/components/chapter-editor.tsx:164-180]().
*   **World Info & Characters**: APIs for managing the "World Book," allowing agents and users to define setting details and character profiles [backend/app/main.py:33, 55-56]().

**Sources:** [backend/app/api/routers/projects.py:1-50](), [backend/app/storage/services/project_service.py:1-50](), [frontend/src/features/writing/components/chapter-editor.tsx:127-180]()

### Dashboard & Analytics
The `dashboard` router provides aggregated data for the author's writing activity and LLM usage [backend/app/api/routers/dashboard.py:1-30]().
*   **Writing Activity**: Tracks word counts and edit frequency via `writing_activity_repo` [backend/app/storage/repos/writing_activity_repo.py:1-50]().
*   **LLM Audit Logs**: Exposes usage statistics (tokens, costs) by querying the `LLMAuditLog` table [backend/app/api/schemas/audit.py:1-40]().

**Sources:** [backend/app/api/routers/dashboard.py:1-30](), [backend/app/storage/services/dashboard_service.py:1-50](), [backend/app/api/schemas/dashboard.py:1-50]()

---

## Middleware & Exception Handling

### Middleware Stack
OpenFic implements several custom middlewares to handle cross-cutting concerns:
1.  **AuthMiddleware**: Validates session tokens or passwords for protected endpoints [backend/app/main.py:58]().
2.  **AccessLogMiddleware**: Logs incoming HTTP requests, durations, and status codes for debugging [backend/app/api/middleware.py:24]().
3.  **CORSMiddleware**: Configures allowed origins, specifically supporting the communication between the Electron shell and the local FastAPI server [backend/app/main.py:16]().

### Exception Handling
The `register_exception_handlers` function in `backend/app/api/exceptions.py` maps Python exceptions to standardized JSON responses. For example, database integrity errors or validation failures are converted into readable error messages for the frontend [backend/app/main.py:23]().

**Sources:** [backend/app/main.py:15-24](), [backend/app/api/middleware.py:1-50]()

---

## Editor Integration (Frontend Bridge)

The API layer is tightly coupled with the **Tiptap-based editor** in the frontend. The editor uses the `Settings` API to determine features like `editor_auto_indent` and `editor_auto_convert_punctuation` [frontend/src/features/writing/components/chapter-editor.tsx:122-135]().

**Editor Configuration Logic**
```mermaid
graph LR
    subgraph "Frontend (React)"
        Editor["ChapterEditor"] -- "useQuery" --> SettingsHook["fetchSettings"]
        Editor -- "Extension" --> AutoIndent["paragraphAutoIndent"]
        Editor -- "Extension" --> Punctuation["autoConvertPunctuation"]
    end
    subgraph "Backend (FastAPI)"
        SettingsHook -- "GET /api/v1/settings" --> SettingsRouter["Settings Router"]
        SettingsRouter -- "Read" --> DB[("SQLite")]
    end
```

| Setting Key | Logic Implementation | Effect |
| :--- | :--- | :--- |
| `editor_auto_indent` | `createParagraphAutoIndent` | Adds `\u3000\u3000` to new paragraphs if the previous one has it [frontend/src/features/writing/lib/editor-config.ts:158-183](). |
| `editor_auto_convert_punctuation` | `createAutoConvertPunctuation` | Maps characters like `,` to `，` or `.` to `。` [frontend/src/features/writing/lib/editor-config.ts:185-212](). |
| `editor_auto_pair_symbols` | `createAutoPairSymbols` | Automatically inserts closing brackets/quotes [frontend/src/features/writing/lib/editor-config.ts:214-240](). |

**Sources:** [frontend/src/features/writing/lib/editor-config.ts:1-240](), [frontend/src/features/settings/lib/settings.types.ts:28-54](), [frontend/src/features/writing/components/chapter-editor.tsx:127-180]()

---

# Page: Storage Layer: Database & Migrations

# Storage Layer: Database & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/model_providers.py
- backend/app/api/routers/projects.py
- backend/app/api/routers/retrieval_index.py
- backend/app/core/pinyin.py
- backend/app/retrieval/chapter_index.py
- backend/app/skills/loader.py
- backend/app/storage/database.py
- backend/app/storage/models/__init__.py
- backend/app/storage/models/revision_character_snapshot.py
- backend/app/storage/models/revision_world_entry_snapshot.py
- backend/app/storage/repos/__init__.py
- backend/app/storage/repos/chapter_repo.py
- backend/app/storage/repos/project_repo.py
- backend/app/storage/repos/retrieval_chapter_index_state_repo.py
- backend/app/storage/repos/retrieval_index_repo.py
- backend/app/storage/repos/revision_character_snapshot_repo.py
- backend/app/storage/repos/revision_repo.py
- backend/app/storage/repos/revision_world_entry_snapshot_repo.py
- backend/app/storage/services/__init__.py
- backend/app/storage/services/project_service.py
- backend/tests/agent_runtime/conftest.py
- backend/tests/agent_runtime/test_checkpoint_maintenance.py
- backend/tests/agent_runtime/tools/test_skill_tools.py
- backend/tests/api/test_projects.py
- backend/tests/conftest.py
- backend/tests/model_registry.py
- backend/tests/storage/test_revision_cascade.py
- backend/tests/storage/test_revision_content_backfill.py
- backend/tests/storage/test_revision_orphan_cleanup.py
- frontend/src/features/projects/pages/projects-page.tsx

</details>



The OpenFic storage layer provides a robust, asynchronous persistence mechanism using **SQLite** as the primary engine and **SQLAlchemy/SQLModel** as the Object-Relational Mapper (ORM). It handles project content, AI agent session states, vector retrieval metadata, and a comprehensive revision history with automated maintenance routines.

## Database Engine & Configuration

OpenFic utilizes `aiosqlite` for non-blocking database operations [backend/app/storage/database.py:101-103](). The engine is configured with specific SQLite pragmas to optimize for concurrent read-heavy workloads typical of an AI writing assistant.

### WAL Mode & Performance Tuning
The system enforces **Write-Ahead Logging (WAL)** mode to allow concurrent readers and a single writer without blocking.
- **`journal_mode=WAL`**: Enables high-concurrency [backend/app/storage/database.py:29-29]().
- **`busy_timeout=30000`**: Sets a 30-second wait for locks before failing [backend/app/storage/database.py:30-30]().
- **`synchronous=NORMAL`**: Balances integrity and performance by reducing disk sync frequency [backend/app/storage/database.py:31-31]().

### Custom SQL Functions
To support efficient Chinese language search and sorting, OpenFic registers custom pinyin functions directly into the SQLite connection:
- `pinyin_full`: Converts text to full pinyin [backend/app/storage/database.py:33-33]().
- `pinyin_initials`: Extracts pinyin initials for quick prefix matching [backend/app/storage/database.py:34-34]().

### Maintenance & Space Reclamation
Since SQLite does not automatically shrink the database file on disk after large deletions (e.g., deleting a project), OpenFic implements a `vacuum_database_if_needed` utility. It triggers a `VACUUM` command only when the free page count exceeds `_VACUUM_MIN_FREE_BYTES` (default 64MB) [backend/app/storage/database.py:93-122]().

**Sources:** [backend/app/storage/database.py:20-53](), [backend/app/storage/database.py:93-122]()

---

## Migrations with Alembic

OpenFic uses **Alembic** for schema versioning. Migrations are automatically applied to the "head" version during application startup via the `init_db` function [backend/app/storage/database.py:73-78]().

### Migration Workflow
1. **Schema Definition**: Models are defined using `SQLModel` [backend/app/storage/models/]() and registered in a central catalog.
2. **Auto-Upgrade**: On startup, `_upgrade_db_to_head` reads `alembic.ini` and applies pending scripts [backend/app/storage/database.py:68-71]().
3. **Versioning**: The `alembic_version` table in the SQLite file tracks the current state.

**Sources:** [backend/app/storage/database.py:9-10](), [backend/app/storage/database.py:68-78]()

---

## ORM Model Catalog

The data model is split into core entities (Projects, Chapters) and system entities (Tasks, Revisions, Retrieval States).

### Core Content Entities
| Entity | Role | Key Relationships |
| :--- | :--- | :--- |
| `Project` | Root container for all writing data [backend/app/storage/models/project.py]() | Has many Volumes, Chapters, Characters. |
| `Volume` | Logical grouping of chapters [backend/app/storage/models/volume.py]() | Belongs to Project. |
| `Chapter` | Primary text unit [backend/app/storage/models/chapter.py]() | Belongs to Volume and Project. |
| `Character` | Character metadata and descriptions. | Belongs to Project. |
| `WorldInfo` | World-building entries (World Book). | Belongs to Project. |

### System & Agent Entities
| Entity | Role |
| :--- | :--- |
| `Revision` | A point-in-time snapshot of project state, often created by AI agents [backend/app/storage/models/revision.py](). |
| `Task` | Represents a background or agent job (e.g., "Summarize Chapter") [backend/app/storage/models/task.py](). |
| `RetrievalIndex` | Metadata for vector search indexes [backend/app/storage/models/retrieval_index.py](). |
| `RetrievalChapterIndexState` | Tracks which chapters are currently indexed/stale [backend/app/storage/models/retrieval_chapter_index_state.py](). |

### Entity Relationship Overview
"Code Entity Space Mapping"

```mermaid
classDiagram
    class Project {
        +String id
        +String title
    }
    class Volume {
        +String id
        +String project_id
        +Int order
    }
    class Chapter {
        +String id
        +String volume_id
        +String content
        +Int order
    }
    class Revision {
        +String id
        +String project_id
        +String agent_session_id
        +String status
    }
    class RevisionContentBlob {
        +String id
        +String content_hash
        +String raw_text
    }

    Project "1" -- "*" Volume : contains
    Volume "1" -- "*" Chapter : contains
    Project "1" -- "*" Revision : history
    Revision "*" -- "*" RevisionContentBlob : deduplicated_storage
```
**Sources:** [backend/app/storage/models/project.py](), [backend/app/storage/models/chapter.py](), [backend/app/storage/models/revision.py](), [backend/app/storage/models/revision_content_blob.py]()

---

## Revision & Snapshot System

OpenFic implements a sophisticated revision system to allow "undo" and "fork" operations for AI-generated content.

### Deduplicated Content Storage
To save space, chapter content in revisions is stored in `RevisionContentBlob`. If multiple revisions contain the same text, they point to the same blob ID [backend/tests/storage/test_revision_cascade.py:54-60]().

### Cascade Deletion & GC
The system includes specialized services to clean up orphaned data:
- **`delete_revision_data_by_project`**: Removes all revisions and snapshots when a project is deleted [backend/app/storage/services/revision_service.py:17-18]().
- **Garbage Collection**: Blobs are deleted only when the last reference from a `Commit` or `RevisionChapterSnapshot` is removed [backend/tests/storage/test_revision_cascade.py:127-144]().
- **Orphan Cleanup**: `cleanup_orphaned_revision_data` identifies and deletes dangling snapshots whose parent `Revision` or `Project` no longer exists [backend/tests/storage/test_revision_orphan_cleanup.py:21-21]().

**Sources:** [backend/app/storage/services/revision_service.py](), [backend/tests/storage/test_revision_cascade.py:105-144](), [backend/tests/storage/test_revision_orphan_cleanup.py:55-98]()

---

## Retrieval Index Persistence

The database tracks the synchronization state between the SQLite text content and the LanceDB vector store.

### Index State Machine
Chapters move through several states defined in `ChapterIndexStatus`:
- `not_indexed`: New chapter.
- `indexing`: Currently being processed by a background worker [backend/app/retrieval/chapter_index.py:45-45]().
- `ready`: Successfully indexed and searchable [backend/app/retrieval/chapter_index.py:46-46]().
- `stale`: Content changed since last index [backend/app/retrieval/chapter_index.py:47-47]().
- `needs_rebuild`: Global settings (like embedding model) changed [backend/app/retrieval/chapter_index.py:49-49]().

### Implementation Logic
The `compute_project_index_status` function aggregates these states to inform the UI and the AI agent whether the "World Knowledge" is up to date [backend/app/api/routers/retrieval_index.py:62-65]().

"Natural Language to Code Mapping: Retrieval Flow"

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Router as "retrieval_index.py"
    participant Repo as "retrieval_chapter_index_state_repo"
    participant DB as "SQLite (RetrievalChapterIndexState)"

    User->>Router: GET /projects/{id}/retrieval/index/status
    Router->>Repo: list_by_project(session, project_id)
    Repo->>DB: SELECT * FROM retrieval_chapter_index_state
    DB-->>Repo: List[States]
    Repo-->>Router: List[Entities]
    Router-->>User: IndexProjectStatusResponse
```
**Sources:** [backend/app/retrieval/chapter_index.py:43-107](), [backend/app/api/routers/retrieval_index.py:56-65]()

---

## Repository Pattern

Data access is encapsulated in the `repos` layer, ensuring that complex queries (like pinyin search) are centralized.

- **`chapter_repo.search_with_volume_by_project`**: Performs a complex search across chapter and volume titles using `CASE` statements for ranking [backend/app/storage/repos/chapter_repo.py:200-240]().
- **`revision_repo.latest_active_agent_revision_before_seq`**: Retrieves the correct state for a session rollback by filtering out `rolled_back` statuses [backend/app/storage/repos/revision_repo.py:99-114]().
- **`project_repo.list_all`**: Handles pagination and fuzzy search for the project dashboard [backend/app/storage/services/project_service.py:103-113]().

**Sources:** [backend/app/storage/repos/chapter_repo.py](), [backend/app/storage/repos/revision_repo.py](), [backend/app/storage/services/project_service.py]()

---

# Page: Background Job System

# Background Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/graph/llm_invoke.py
- backend/app/api/routers/background.py
- backend/app/api/routers/health.py
- backend/app/background/jobs/base.py
- backend/app/background/jobs/definitions/chapter_summary.py
- backend/app/background/jobs/definitions/session_title.py
- backend/app/background/jobs/definitions/summary_batch.py
- backend/app/background/jobs/repos.py
- backend/app/background/jobs/service.py
- backend/app/background/jobs/session_title_jobs.py
- backend/app/background/llm/resolver.py
- backend/app/background/runtime/supervisor.py
- backend/app/background/runtime/worker.py
- backend/app/cli.py
- backend/app/models/clients/llm_client.py
- backend/app/retrieval/engine.py
- backend/app/settings.py
- backend/justfile
- backend/tests/agent_runtime/graph/test_llm_invoke.py
- backend/tests/api/test_health.py
- backend/tests/api/test_retrieval_index.py
- backend/tests/background/test_background_jobs.py
- backend/tests/background/test_retrieval_chapter_index_batch.py
- backend/tests/background/test_session_title_jobs.py
- backend/tests/background/test_supervisor_socket_bridge.py
- backend/tests/retrieval/test_service.py
- backend/tests/test_cli.py

</details>



The Background Job System provides a reliable, persistent, and asynchronous execution environment for long-running or resource-intensive tasks such as LLM-based summarization, vector index rebuilding, and file exports. It utilizes a producer-consumer architecture backed by a SQLite database for persistence and ZeroMQ (ZMQ) for inter-process communication.

## System Architecture

The system consists of three primary layers: the **Persistence Layer** (SQLite), the **Transport Layer** (ZMQ), and the **Runtime Layer** (Supervisor and Workers).

### Code Entity Mapping
The following diagram maps high-level system components to their corresponding classes and files in the codebase.

"Background Job System Mapping"
```mermaid
graph TD
    subgraph "Runtime Space"
        Supervisor["BackgroundSupervisor (app/background/runtime/supervisor.py)"]
        Worker["BackgroundWorker (app/background/runtime/worker.py)"]
        Watchdog["BackgroundWatchdog (app/background/runtime/watchdog.py)"]
    end

    subgraph "Transport Space"
        ZMQ["ZmqBackgroundTransport (app/background/transport/zmq.py)"]
        Pub["BackgroundEventPublisher (app/background/events/publisher.py)"]
    end

    subgraph "Persistence Space"
        DB[("SQLite DB (app/storage/database.py)")]
        Repo["Job Repository (app/background/jobs/repos.py)"]
    end

    Supervisor --> ZMQ
    Worker --> ZMQ
    Worker --> Repo
    Repo --> DB
    Supervisor --> Worker
    Supervisor --> Watchdog
```
**Sources:** [backend/app/background/runtime/supervisor.py:23-35](), [backend/app/background/runtime/worker.py:25-45](), [backend/app/background/transport/zmq.py:1-20](), [backend/app/background/jobs/repos.py:1-10]()

## Job Lifecycle and States

Jobs transition through several states managed by the `BackgroundWorker` and `job_service`. The system ensures that jobs are claimed by workers via a lease mechanism to prevent duplicate execution in concurrent environments.

### State Transitions
| State | Description |
| :--- | :--- |
| `pending` | Initial state after `submit_job`. Awaiting a worker to claim it. |
| `running` | The job has been claimed by a `BackgroundWorker` and the handler is executing. |
| `succeeded` | Handler completed successfully; result is persisted in `result_json`. |
| `failed` | Handler raised an unhandled exception or reached `max_attempts`. |
| `cancelled` | Job was manually stopped or cleaned up during `pending` state. |
| `cancel_requested` | A signal sent to a `running` job to stop execution gracefully. |
| `skipped` | Job was bypassed (e.g., due to missing LLM configuration). |

**Sources:** [backend/app/background/jobs/states.py:25-34](), [backend/app/background/jobs/service.py:202-217](), [backend/app/background/runtime/worker.py:115-121]()

### Execution Flow
The `BackgroundSupervisor` coordinates the bridge between the backend API and the worker processes.

"Job Lifecycle Flow"
```mermaid
sequenceDiagram
    participant API as "FastAPI Router"
    participant Srv as "job_service.submit_job"
    participant DB as "SQLite (BackgroundJob)"
    participant ZMQ as "ZmqBackgroundTransport"
    participant W as "BackgroundWorker"

    API->>Srv: Request Task (e.g. session_title)
    Srv->>DB: Create Job (status=pending)
    Srv->>ZMQ: notify_job(job_id)
    ZMQ-->>W: Receive Notification
    W->>DB: claim_job(worker_id, lease)
    W->>W: dispatch_job(handler)
    W->>DB: mark_succeeded / mark_failed
    W->>ZMQ: publish_event(EVENT_JOB_SUCCEEDED)
```
**Sources:** [backend/app/background/jobs/service.py:64-99](), [backend/app/background/runtime/worker.py:73-92](), [backend/app/background/runtime/dispatcher.py:1-20]()

## Core Components

### 1. BackgroundSupervisor
The `BackgroundSupervisor` is the entry point for the background system within the FastAPI application lifecycle. It manages the `ZmqBackgroundTransport` and spawns one or more `BackgroundWorker` instances based on `settings.background_worker_concurrency`.

*   **Event Bridge:** It runs a task `_run_event_bridge` that listens for ZMQ events and emits them to frontend clients via Socket.IO [backend/app/background/runtime/supervisor.py:109-122]().
*   **Recovery:** During startup, it calls `_recover_stale_jobs` to handle jobs stuck in `running` state from previous crashes [backend/app/background/runtime/supervisor.py:123-135]().

### 2. BackgroundWorker
The `BackgroundWorker` implements the main execution loop. It listens for `JobNotification` messages over ZMQ. If no notification is received, it periodically polls the database for `pending` jobs via `_run_pending_once` [backend/app/background/runtime/worker.py:94-105]().

### 3. ZMQ Transport
Uses `inproc` or TCP endpoints for messaging.
*   **Job Endpoint:** Used for `notify_job` to wake up workers immediately when a new job is submitted [backend/app/settings.py:108]().
*   **Event Endpoint:** Used for `publish_event` to broadcast progress and status updates [backend/app/settings.py:109]().

## Job Types and Definitions

Every job must be registered in the `JobRegistry`. Definitions include the handler function, input validation schemas (Pydantic), and retry policies.

| Job Type | Description | Handler |
| :--- | :--- | :--- |
| `session_title` | Generates a title for a chat session based on the first message. | `handle_session_title` |
| `summary_batch` | Processes multiple chapter summaries in a single batch. | `handle_summary_batch` |
| `retrieval_chapter_index_batch` | Rebuilds vector index for specific chapters. | `handle_index_batch` |
| `chapter_export` | Generates downloadable files (EPUB/PDF) for chapters. | `handle_chapter_export` |

**Sources:** [backend/app/background/jobs/definitions/session_title.py:179-190](), [backend/app/background/jobs/definitions/summary_batch.py:1-15](), [backend/app/background/jobs/constants.py:10-13]()

### LLM Integration in Jobs
Background jobs that require AI (like `session_title`) use `resolve_background_llm` to obtain an `LLMClient`. This utility resolves the "light model" or "default model" from system settings and decrypts the necessary API keys [backend/app/background/llm/resolver.py:29-35]().

## Health and Shutdown
The system supports graceful shutdown. When `Supervisor.stop()` is called:
1.  Workers stop accepting new jobs [backend/app/background/runtime/worker.py:46-47]().
2.  Running tasks for specific types (summary, index, export) are cancelled if they support it [backend/app/background/runtime/worker.py:49-71]().
3.  The ZMQ context is closed [backend/app/background/runtime/supervisor.py:82-84]().

The `BackgroundWatchdog` periodically checks for "stale" jobs (jobs in `running` state whose lease has expired) and marks them for retry or failure [backend/app/background/runtime/watchdog.py:1-20]().

**Sources:** [backend/app/background/runtime/supervisor.py:67-90](), [backend/app/api/routers/health.py:1-15]()

---

# Page: Settings & Configuration API

# Settings & Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/settings.py
- backend/app/api/schemas/setting.py
- backend/tests/api/test_settings.py
- frontend/src/features/settings/components/editor-settings.tsx
- frontend/src/features/settings/components/settings-content.tsx
- frontend/src/features/settings/lib/settings-api.ts
- frontend/src/features/settings/lib/settings-categories.tsx
- frontend/src/features/settings/lib/settings-route.ts
- frontend/src/features/settings/lib/settings.types.ts
- frontend/src/features/writing/components/chapter-editor.tsx
- frontend/src/features/writing/lib/editor-config.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/styles/overrides/tiptap.css

</details>



The Settings & Configuration system provides a unified interface for managing global application state, editor preferences, AI agent behaviors, and retrieval parameters. It employs a lazy-merge persistence strategy to ensure that new system-level settings are automatically available to users while preserving their customized overrides.

## 1. Global Settings Schema

The system uses a centralized schema for all configuration fields, ranging from UI themes to deep AI agent permissions. The backend utilizes Pydantic models to validate incoming requests and structure outgoing responses.

### SettingsResponse Schema
The `SettingsResponse` [backend/app/api/schemas/setting.py:36-94]() defines the structure of the settings object returned to the frontend.

| Field | Type | Description |
| :--- | :--- | :--- |
| `language` | `str` | UI language (e.g., `zh-CN`, `en`). |
| `theme` | `str` | Theme mode (`light` / `dark`). |
| `index_mode` | `str` | RAG indexing scope (`off`, `all`, `selected`). |
| `index_auto_strategy` | `str` | Strategy for index updates (`immediate`, `agent_decided`, `off`). |
| `agent_tool_permissions`| `list` | List of `AgentToolPermissionItem` defining tool execution modes. |
| `audit_persist_details` | `bool` | Toggle for saving full LLM prompt/response bodies in logs. |
| `editor_auto_indent` | `bool` | Tiptap editor behavior for paragraph indentation. |

Sources: [backend/app/api/schemas/setting.py:36-94](), [frontend/src/features/settings/lib/settings.types.ts:28-54]()

## 2. Persistence & Lazy-Merge Strategy

Settings are stored in the database as key-value pairs. The backend uses a "Lazy-Merge" approach when retrieving settings: it fetches stored values and merges them with hardcoded defaults defined in `DEFAULT_SETTINGS` [backend/app/api/routers/settings.py:95-123]().

### Data Flow: Settings Retrieval
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User opens Settings UI"]
    end

    subgraph "Code Entity Space"
        Frontend["SettingsContent (React)"]
        API["/api/v1/settings (FastAPI)"]
        Repo["setting_repo (SQLAlchemy)"]
        Defaults["DEFAULT_SETTINGS (Python Dict)"]
        Merge["_merge_default_agent_tool_permissions"]
    end

    User --> Frontend
    Frontend -- "fetchSettings()" --> API
    API -- "get_all()" --> Repo
    API -- "Merge with" --> Defaults
    API -- "Inject defaults" --> Merge
    Merge --> Frontend
```
Sources: [backend/app/api/routers/settings.py:95-123](), [backend/app/api/routers/settings.py:186-202](), [frontend/src/features/settings/lib/settings-api.ts:61-64]()

## 3. Agent Tool Permissions

OpenFic implements a granular permission system for AI agent tools. Each tool is assigned one of three modes:
*   **`allow`**: The agent executes the tool automatically.
*   **`ask`**: The agent must request user approval via the UI before execution.
*   **`deny`**: The tool is disabled for the agent.

The `agent_tool_permissions` list [backend/app/api/schemas/setting.py:9-14]() contains `AgentToolPermissionItem` objects. By default, destructive tools (e.g., `delete_chapter`, `edit_world_entry`) are set to `ask`, while read-only tools (e.g., `read_chapter`, `list_characters`) are set to `allow` [backend/tests/api/test_settings.py:20-64]().

Sources: [backend/app/api/schemas/setting.py:9-14](), [backend/tests/api/test_settings.py:20-64](), [backend/app/api/routers/settings.py:186-202]()

## 4. Retrieval Index Contract

The RAG (Retrieval-Augmented Generation) system is configured through the settings API, defining how chapters are processed for vector search.

| Setting Key | Code Symbol | Default |
| :--- | :--- | :--- |
| Chunk Size | `index_chunk_size` | 800 |
| Chunk Overlap | `index_chunk_overlap` | 100 |
| Rerank Toggle | `index_rerank_enabled` | `False` |
| Index Mode | `index_mode` | `off` |

When these settings are updated via `PUT /api/v1/settings`, the system triggers `schedule_emit_index_config` [backend/app/api/routers/settings.py:67-67]() to notify the retrieval engine of the new contract requirements.

Sources: [backend/app/api/routers/settings.py:50-66](), [backend/app/api/schemas/setting.py:52-61]()

## 5. Audit Log & Persistence

To manage storage usage, OpenFic allows users to toggle the persistence of full LLM interaction details (prompts and completions).
*   **Toggle**: `audit_persist_details` [backend/app/api/schemas/setting.py:69-69]().
*   **Cleanup**: The `clearAuditDetails` [frontend/src/features/settings/lib/settings-api.ts:98-100]() function calls `DELETE /api/v1/settings/audit-details` to purge large text blobs from the `LLMAuditLog` table while keeping the metadata.

Sources: [backend/app/api/schemas/setting.py:22-34](), [frontend/src/features/settings/lib/settings-api.ts:87-100]()

## 6. Agent Settings Lock Mechanism

To prevent race conditions and configuration drift during AI execution, the system implements a lock mechanism. When an agent session is active, certain settings (like model selection or tool permissions) are locked.

### Lock Implementation
*   **Backend Check**: `has_active_agent_sessions(session)` [backend/app/api/routers/settings.py:135-135]() queries the session registry.
*   **API Endpoint**: `GET /api/v1/settings/agent-session-lock` [backend/app/api/routers/settings.py:126-137]().
*   **Frontend Guard**: The `useAgentSettingsLock` hook [frontend/src/features/settings/components/settings-content.tsx:115-116]() disables editing components in the `SettingsContent` UI when `is_locked` is true.

```mermaid
sequenceDiagram
    participant UI as Settings UI
    participant Hook as useAgentSettingsLock
    participant API as /settings/agent-session-lock
    participant Runtime as AgentRuntime

    Runtime->>Runtime: Start Session
    UI->>Hook: Request Lock Status
    Hook->>API: GET
    API->>Runtime: check active sessions
    Runtime-->>API: sessions_active = true
    API-->>Hook: { is_locked: true }
    Hook-->>UI: Disable Save Buttons / Inputs
```

Sources: [backend/app/api/routers/settings.py:126-137](), [frontend/src/features/settings/components/settings-content.tsx:115-116](), [backend/app/api/agent_settings_lock.py:17]()

## 7. Editor Preferences

The Tiptap-based chapter editor consumes settings directly to modify its extension behavior.

*   **`paragraphAutoIndent`**: If enabled, pressing Enter in a paragraph starting with `　　` (two full-width spaces) will automatically indent the new paragraph [frontend/src/features/writing/lib/editor-config.ts:158-183]().
*   **`autoConvertPunctuation`**: Intercepts `handleTextInput` to convert half-width symbols (like `,`) to full-width (like `，`) [frontend/src/features/writing/lib/editor-config.ts:185-212]().
*   **`autoPairSymbols`**: Automatically inserts closing brackets or quotes [frontend/src/features/writing/lib/editor-config.ts:214-230]().

Sources: [frontend/src/features/writing/lib/editor-config.ts:158-230](), [frontend/src/features/settings/components/editor-settings.tsx:121-217]()

---

# Page: AI Agent Runtime

# AI Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/runner/session_runner.py
- backend/app/agent_runtime/runner/subagent_runner.py
- backend/app/api/routers/agent_runtime.py
- backend/app/api/schemas/agent.py
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/test_session_runner.py
- backend/tests/agent_runtime/tools/test_search_chapters.py
- backend/tests/api/test_agent.py
- frontend/src/features/assistant/components/agent/agent-sidebar.tsx
- frontend/src/features/assistant/hooks/use-agent-session.ts
- frontend/src/lib/agent.types.ts
- frontend/src/lib/api-client.ts

</details>



The AI Agent Runtime is the orchestration core of OpenFic, responsible for managing interactive sessions between users and specialized AI agents. Built on **LangGraph**, it implements a robust **ReAct (Reason + Act)** loop that allows agents to plan, use tools to modify project data (chapters, characters, world info), and delegate tasks to subagents.

## System Overview

The runtime operates through a multi-layered architecture that bridges high-level user intent with low-level tool execution and state persistence.

### Core Architecture Diagram
This diagram illustrates how the `SessionRunner` orchestrates the flow between the LangGraph state machine and the underlying system entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Msg["Agent Message Stream"]
    end

    subgraph "Orchestration Layer (app.agent_runtime.runner)"
        SR["SessionRunner"]
        SAR["SubagentRunner"]
        ET["EventTranslator"]
    end

    subgraph "Graph Logic (app.agent_runtime.graph)"
        OG["Orchestrator Graph"]
        RA["ReAct Agent Loop"]
        LLM["LLM Invoke (invoke_model_with_retry)"]
    end

    subgraph "Code Entity Space"
        TR["ToolRegistry"]
        DB[("AsyncSqliteSaver (Checkpointer)")]
        Repo["Message Repository (repo.py)"]
    end

    User --> SR
    SR --> OG
    OG --> RA
    RA --> LLM
    RA --> TR
    TR --> Repo
    LLM -.-> ET
    ET --> Msg
    RA -- "checkpoint" --> DB
    SR -- "delegate" --> SAR
```
**Sources:** [backend/app/agent_runtime/runner/session_runner.py:117-140](), [backend/app/agent_runtime/graph/orchestrator/graph.py:25-25](), [backend/app/agent_runtime/graph/react_agent.py:1-6]()

## Session Lifecycle & Orchestration

Every interaction begins with a `SessionRunner`. It manages the lifecycle of a single AI task, including message persistence, event streaming via Socket.IO, and handling long-running execution.

*   **Initialization:** Sessions are created via the `/api/v1/agent/sessions` endpoint, which instantiates a `SessionRunner` [backend/app/api/routers/agent_runtime.py:269-290]().
*   **The Orchestrator:** The `build_orchestrator_graph` function defines the high-level routing between primary agents and the management of subagent lifecycles [backend/app/agent_runtime/graph/orchestrator/graph.py:25-25]().
*   **ReAct Loop:** Individual agents execute within a `create_react_agent` subgraph, following a cycle of `llm_call` → `dispatch_tools` → `tool_exec` → `tools_join` [backend/app/agent_runtime/graph/react_agent.py:1-6]().
*   **Event Streaming:** The `EventTranslator` converts internal graph events (node starts, tool calls, LLM chunks) into `AgentEvent` payloads for real-time frontend rendering [backend/app/agent_runtime/runner/event_translator.py:39-39]().

For details, see [Session Runner & Orchestrator Graph](#3.1).

**Sources:** [backend/app/agent_runtime/runner/session_runner.py:127-140](), [backend/app/api/routers/agent_runtime.py:48-50]()

## Subagents and Delegation

The runtime supports a hierarchical agent model where a primary agent (e.g., "Writer") can spawn subagents to handle concurrent or specialized sub-tasks.

*   **SubagentRunner:** Handles the execution of child runs, maintaining a separate LangGraph thread while remaining linked to the parent session [backend/app/agent_runtime/runner/subagent_runner.py:1-7]().
*   **Orchestration Tools:** Agents use tools like `dispatch_subagent` and `notify_subagent` to manage these child processes [backend/app/agent_runtime/runner/subagent_runner.py:77-79]().
*   **State Projection:** The parent session tracks the status of all active subagents (queued, running, waiting) via the `ActiveSubagentStateResponse` [backend/app/api/schemas/agent.py:191-205]().

**Sources:** [backend/app/agent_runtime/runner/subagent_runner.py:23-31](), [backend/app/api/routers/agent_runtime.py:192-206]()

## Tool Execution & Permissions

Agents interact with the OpenFic ecosystem through a structured `ToolRegistry`. Tools are categorized to define agent capabilities and security boundaries.

| Category | Purpose | Example Tools |
| :--- | :--- | :--- |
| **chapter_write** | Modify manuscript content | `write_chapter`, `edit_chapter` |
| **world_write** | Update setting/lore | `create_world_entry`, `edit_character` |
| **interaction** | Human-in-the-loop | `ask_user` |
| **orchestration** | Manage other agents | `dispatch_subagent`, `recycle_subagent` |

Each tool call is governed by a permission system (`allow`, `ask`, `deny`) that can trigger mandatory user approval interrupts [backend/app/api/routers/agent_runtime.py:100-144]().

For details, see [Agent Tools & Permissions](#3.2).

**Sources:** [backend/app/agent_runtime/tools/base.py:12-14](), [backend/app/api/routers/agent_runtime.py:100-144]()

## Context & State Management

The runtime manages massive amounts of project data by dynamically building LLM context and applying compaction when token limits are reached.

*   **Context Building:** The system injects relevant project rules, character bios, and world entries into the prompt based on the agent's current task [backend/app/agent_runtime/graph/react_agent.py:37-37]().
*   **Compaction:** When the context window overflows, the `select_compaction_window` and `compact_window` functions summarize older history to free up space [backend/app/agent_runtime/graph/react_agent.py:45-51]().
*   **Persistence:** The `AsyncSqliteSaver` checkpointer ensures that every step of the agent's reasoning is saved, allowing for recovery after crashes or manual interrupts [backend/app/agent_runtime/runner/checkpointer.py:27-27]().

For details, see [Context Management & Compaction](#3.3) and [Checkpointing, Revisions & Human-in-the-Loop](#3.4).

**Sources:** [backend/app/agent_runtime/graph/react_agent.py:45-51](), [backend/app/agent_runtime/runner/session_runner.py:14-19]()

## Built-in Agent Definitions

OpenFic provides a set of pre-configured agents defined via YAML, each with a specific persona and toolset.

```mermaid
graph LR
    subgraph "Agent Definitions (app.agent_runtime.agents.definitions)"
        B["build (Primary)"]
        W["writer (Subagent)"]
        R["reviewer (Subagent)"]
        P["plan (Specialized)"]
    end

    subgraph "Tool Categories"
        CW["chapter_write"]
        CR["chapter_read"]
        OR["orchestration"]
    end

    B -- "delegates to" --> W
    B -- "delegates to" --> R
    W --> CW
    W --> CR
    B --> OR
    P --> CR
```

For details, see [Agent Definitions & Built-in Agents](#3.5).

**Sources:** [backend/app/agent_runtime/agents/definitions.py:18-18](), [backend/app/api/routers/agent_runtime.py:18-24]()

---

# Page: Session Runner & Orchestrator Graph

# Session Runner & Orchestrator Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/persistence/child_runs.py
- backend/app/agent_runtime/persistence/persister.py
- backend/app/agent_runtime/revisions.py
- backend/app/agent_runtime/runner/run_registry.py
- backend/app/agent_runtime/runner/session_runner.py
- backend/app/agent_runtime/runner/subagent_runner.py
- backend/app/agent_runtime/tools/base.py
- backend/app/agent_runtime/tools/impls/orchestration/__init__.py
- backend/app/agent_runtime/tools/impls/orchestration/common.py
- backend/app/agent_runtime/tools/impls/orchestration/dispatch_subagent.py
- backend/app/agent_runtime/tools/impls/orchestration/list_subagents.py
- backend/app/agent_runtime/tools/impls/orchestration/notify_subagent.py
- backend/app/api/routers/agent_runtime.py
- backend/app/api/schemas/agent.py
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/persistence/test_child_runs.py
- backend/tests/agent_runtime/persistence/test_persister.py
- backend/tests/agent_runtime/runner/test_subagent_runner.py
- backend/tests/agent_runtime/test_orchestrator_graph.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/test_session_runner.py
- backend/tests/agent_runtime/tools/test_list_subagents.py
- backend/tests/agent_runtime/tools/test_search_chapters.py
- backend/tests/api/test_agent.py
- backend/tests/api/test_agent_settings_lock.py
- frontend/src/features/assistant/components/agent/agent-sidebar.tsx
- frontend/src/features/assistant/hooks/use-agent-session.ts
- frontend/src/lib/agent.types.ts
- frontend/src/lib/api-client.ts

</details>



The AI Agent Runtime in OpenFic is powered by a multi-agent orchestration system built on **LangGraph**. It manages the lifecycle of primary agents (SessionRunner) and delegated agents (SubagentRunner), coordinating tool execution, human-in-the-loop interrupts, and state persistence.

## SessionRunner & Lifecycle

The `SessionRunner` is the primary entry point for managing an agent session. It acts as the bridge between the FastAPI request layer and the LangGraph orchestrator.

### Session Creation and Initialization
When a session is created via `POST /api/v1/agent/sessions`, the backend initializes a `SessionRunner` instance [backend/app/api/routers/agent_runtime.py:156-157](). It seeds the initial state, including the project context, model configuration, and the target agent key (e.g., "writer" or "build") [backend/app/api/routers/agent_runtime.py:159-182]().

### The Run Loop
The `run()` method in `SessionRunner` executes the LangGraph:
1.  **Context Injection**: Injects user messages and attachments into the graph state [backend/app/agent_runtime/runner/session_runner.py:214-224]().
2.  **Graph Execution**: Calls `astream_events` on the compiled orchestrator graph [backend/app/agent_runtime/runner/session_runner.py:246-250]().
3.  **Event Translation**: Uses `EventTranslator` to convert internal LangGraph events into standardized `AgentEvent` objects for Socket.IO streaming [backend/app/agent_runtime/runner/session_runner.py:139-140]().
4.  **Task Management**: Registers the running task in the `RunRegistry` to allow for cancellation or status tracking [backend/app/agent_runtime/runner/session_runner.py:252-254]().

### Data Flow: Request to Execution
The following diagram illustrates how a user request flows from the API into the execution graph.

**Request Flow to Graph Execution**
```mermaid
graph TD
    subgraph "API Layer"
        R["POST /message"] --> |"AgentSendMessageRequest"| AR["agent_runtime.py"]
    end

    subgraph "Runner Space"
        AR --> |"runner.run()"| SR["SessionRunner"]
        SR --> |"inject_message()"| IQ["_inject_queue"]
        IQ --> |"next iteration"| OG["Orchestrator Graph"]
    end

    subgraph "State & Persistence"
        OG --> |"checkpoint"| CS["AsyncSqliteSaver"]
        OG --> |"append"| MP["MessagePersister"]
        MP --> |"SQLAlchemy"| DB[("SQLite DB")]
    end
    
    SR -.-> |"emit(agent:event)"| SIO["Socket.IO Client"]
```
Sources: [backend/app/api/routers/agent_runtime.py:656-680](), [backend/app/agent_runtime/runner/session_runner.py:117-140](), [backend/app/agent_runtime/runner/session_runner.py:214-224]()

## LangGraph Orchestrator Graph

The orchestrator graph is a high-level `StateGraph` that manages transitions between different agents and handles global concerns like planning and subagent delegation.

### Key Nodes
*   **`call_agent`**: The primary node that invokes the current active agent (e.g., the "Writer" agent) [backend/app/agent_runtime/graph/orchestrator/graph.py:207]().
*   **`route_agent`**: Determines if the session should continue, terminate, or switch to a different agent definition [backend/app/agent_runtime/graph/orchestrator/graph.py:222]().
*   **`subagent_node`**: Handles the execution of delegated sub-tasks [backend/app/agent_runtime/graph/orchestrator/graph.py:222]().

Sources: [backend/app/agent_runtime/graph/orchestrator/graph.py:20-50]()

## ReAct Agent Loop

Every individual agent (Primary or Subagent) is implemented as a **ReAct** (Reason + Act) loop using the `create_react_agent` factory [backend/app/agent_runtime/graph/react_agent.py:19-30]().

### Execution Stages
The ReAct loop follows a strict cycle:
1.  **`llm_call`**: The LLM receives the current context and decides whether to respond with text or call tools [backend/app/agent_runtime/graph/react_agent.py:142-188]().
2.  **`dispatch_tools`**: Analyzes the `tool_calls` from the LLM. If a tool requires manual approval (based on `AgentTool` metadata), the graph triggers an `interrupt` [backend/app/agent_runtime/graph/react_agent.py:348-360]().
3.  **`tool_exec`**: Executes the approved tools in parallel or sequence [backend/app/agent_runtime/graph/react_agent.py:420-435]().
4.  **`tools_join`**: Collects all tool outputs and feeds them back into the message history for the next `llm_call` [backend/app/agent_runtime/graph/react_agent.py:440-450]().

**ReAct Agent Internal Loop**
```mermaid
graph LR
    subgraph "ReAct Loop (react_agent.py)"
        START --> LLM["llm_call"]
        LLM --> |"Tool Calls"| DISPATCH["dispatch_tools"]
        DISPATCH --> |"Interrupt (Ask User)"| HITL["Human-in-the-Loop"]
        HITL --> |"Resume"| EXEC["tool_exec"]
        DISPATCH --> |"Auto-Approve"| EXEC
        EXEC --> JOIN["tools_join"]
        JOIN --> LLM
        LLM --> |"Final Answer"| END
    end
```
Sources: [backend/app/agent_runtime/graph/react_agent.py:460-520](), [backend/app/agent_runtime/graph/react_agent.py:535-550]()

## SubagentRunner & Delegation

Subagents are isolated agent instances created by the `dispatch_subagent` tool. They allow the primary agent to offload specific tasks (like "researching world info" or "reviewing a chapter") without cluttering the main session's context.

### Subagent Implementation
*   **`SubagentRunner`**: Manages a child thread in LangGraph. It inherits the model configuration from the parent but maintains its own message history and checkpointer [backend/app/agent_runtime/runner/subagent_runner.py:7-40]().
*   **Sync vs Async**: Subagents can run synchronously (parent waits for result) or asynchronously (parent continues while subagent runs in background) [backend/app/agent_runtime/persistence/model.py:25-30]().
*   **Tool Restrictions**: Subagents are restricted from calling certain orchestration tools (like `ask_user`) to prevent complex nested interrupt chains [backend/app/agent_runtime/runner/subagent_runner.py:77-79]().

Sources: [backend/app/agent_runtime/runner/subagent_runner.py:133-157](), [backend/app/agent_runtime/tools/impls/orchestration/dispatch_subagent.py:10-40]()

## RunRegistry & Task Management

The `RunRegistry` is a singleton that tracks all active `SessionRunner` and `SubagentRunner` instances across the application.

### Functions
*   **Registration**: When `SessionRunner.run()` starts, it registers the task ID and a cancellation event [backend/app/agent_runtime/runner/run_registry.py:40-50]().
*   **Cancellation**: Provides a mechanism to gracefully abort LangGraph execution by setting an `asyncio.Event` that the runner monitors [backend/app/agent_runtime/runner/run_registry.py:60-75]().
*   **Concurrency Control**: Ensures that only one active run exists per session to prevent state corruption in the checkpointer [backend/app/api/routers/agent_runtime.py:660-665]().

Sources: [backend/app/agent_runtime/runner/run_registry.py:15-30](), [backend/app/agent_runtime/runner/session_runner.py:252-254]()

## Context Building & Event Translation

### Context Building
Before each LLM call, the system builds a rich prompt context. This includes:
*   **System Prompt**: Derived from the `AgentDefinition` [backend/app/agent_runtime/agents/definitions.py:20-40]().
*   **History**: Loaded from the `MessagePersister` and checkpointer [backend/app/agent_runtime/persistence/loader.py:10-30]().
*   **World Info/Skills**: Injected based on mentions in the user request [backend/app/agent_runtime/context/helpers.py:41-44]().

### Event Translation
The `EventTranslator` maps LangGraph's internal `on_chat_model_stream` or `on_tool_end` events into a unified `AgentEvent` schema [backend/app/agent_runtime/runner/event_translator.py:10-50](). This ensures the frontend receives consistent data for:
*   Streaming text deltas.
*   Tool call status (running, succeeded, failed).
*   Token usage and cost tracking [backend/app/agent_runtime/runner/session_runner.py:43-47]().

Sources: [backend/app/agent_runtime/runner/session_runner.py:139-140](), [backend/app/agent_runtime/runner/event_translator.py:60-100]()

---

# Page: Agent Tools & Permissions

# Agent Tools & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/agents/tool_categories.py
- backend/app/agent_runtime/tools/hooks/chapter_refresh.py
- backend/app/agent_runtime/tools/hooks/note_refresh.py
- backend/app/agent_runtime/tools/impls/_locks.py
- backend/app/agent_runtime/tools/impls/chapter/create_volume.py
- backend/app/agent_runtime/tools/impls/chapter/delete_chapter.py
- backend/app/agent_runtime/tools/impls/chapter/diff_preview.py
- backend/app/agent_runtime/tools/impls/chapter/edit_chapter.py
- backend/app/agent_runtime/tools/impls/chapter/list_chapters.py
- backend/app/agent_runtime/tools/impls/chapter/move_chapter_to_volume.py
- backend/app/agent_runtime/tools/impls/chapter/read_chapter.py
- backend/app/agent_runtime/tools/impls/chapter/search_chapters.py
- backend/app/agent_runtime/tools/impls/chapter/write_chapter.py
- backend/app/agent_runtime/tools/impls/context/character.py
- backend/app/agent_runtime/tools/impls/context/world_entry.py
- backend/app/agent_runtime/tools/impls/note/create_note_category.py
- backend/app/agent_runtime/tools/impls/note/edit_note.py
- backend/app/agent_runtime/tools/impls/note/edit_note_category.py
- backend/app/agent_runtime/tools/impls/note/write_note.py
- backend/app/agent_runtime/tools/impls/web_fetch/__init__.py
- backend/app/agent_runtime/tools/impls/web_fetch/service.py
- backend/app/agent_runtime/tools/impls/web_fetch/web_fetch.py
- backend/app/agent_runtime/tools/impls/web_search/__init__.py
- backend/app/agent_runtime/tools/impls/web_search/config.py
- backend/app/agent_runtime/tools/impls/web_search/providers/__init__.py
- backend/app/agent_runtime/tools/permission_metadata.py
- backend/app/agent_runtime/tools/text_match.py
- backend/app/retrieval/service.py
- backend/tests/agent_runtime/tools/test_chapter_refresh_hook.py
- backend/tests/agent_runtime/tools/test_chapter_tools.py
- backend/tests/agent_runtime/tools/test_context_tools.py
- backend/tests/agent_runtime/tools/test_note_refresh_hook.py
- backend/tests/agent_runtime/tools/test_note_tools.py
- backend/tests/agent_runtime/tools/test_permission_metadata.py
- backend/tests/agent_runtime/tools/test_text_match.py
- frontend/src/features/assistant/components/agent/message-blocks/tools/shared/tool-message-catalog.ts
- frontend/src/features/assistant/components/agent/message-blocks/tools/shared/tool-message-registry.tsx
- frontend/src/features/assistant/lib/entity-list-cache.ts
- frontend/src/features/settings/components/agent-tools-settings.tsx
- frontend/src/features/world-info/components/entry-editor.tsx

</details>



This section documents the agent tool system, including the categorization of capabilities, the permission model (allow/ask/deny), and the synchronization mechanisms (hooks) that keep the frontend state in sync with agent actions.

## Tool Registry & Categories

OpenFic uses a centralized `ToolRegistry` to manage all capabilities available to the AI agents. Tools are organized into logical categories to facilitate assignment to different agent definitions (e.g., a "Writer" agent needs `chapter_write`, while a "Reviewer" might only need `chapter_read`).

### Tool Categories Mapping
Tools are grouped into functional categories defined in `backend/app/agent_runtime/agents/tool_categories.py`.

| Category | Description | Key Tools |
| :--- | :--- | :--- |
| `orchestration` | Agent lifecycle and sub-tasking | `dispatch_subagent`, `notify_subagent`, `recycle_subagent` |
| `interaction` | Human-in-the-loop communication | `ask_user` |
| `chapter_read` | Project structure and content access | `list_chapters`, `read_chapter`, `search_chapters` |
| `chapter_write` | Content creation and modification | `write_chapter`, `edit_chapter`, `delete_chapter`, `create_volume` |
| `world_read/write` | World-building metadata | `read_world_entry`, `create_world_entry`, `edit_world_entry` |
| `note_read/write` | Internal planning and scratchpad | `read_note`, `write_note`, `edit_note`, `move_note` |
| `web_search/fetch` | External knowledge retrieval | `web_search`, `web_fetch` |
| `plan` | Long-term planning persistence | `write_plan` |

**Sources:** [backend/app/agent_runtime/agents/tool_categories.py:6-64](), [frontend/src/features/assistant/components/agent/message-blocks/tools/shared/tool-message-catalog.ts:49-57]()

### Natural Language to Code Entity Space: Tool Invocation
The following diagram illustrates how a natural language request from an LLM maps to specific backend tool implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["tool_calls: edit_chapter(...)"]
    end

    subgraph "Code Entity Space (Backend Runtime)"
        B["ToolRegistry.get('edit_chapter')"]
        C["EditChapterTool._execute()"]
        D["fuzzy_replace()"]
        E["chapter_repo.update_chapter()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
**Sources:** [backend/app/agent_runtime/tools/registry.py:45](), [backend/app/agent_runtime/tools/impls/chapter/edit_chapter.py:83-125](), [backend/app/agent_runtime/tools/text_match.py:10-15]()

---

## Permission System

OpenFic implements a granular permission system for tools, allowing users to control the level of autonomy granted to the agent.

### Permission Modes
Every tool is assigned one of three modes in the global settings:
1.  **`allow`**: The tool executes immediately without user intervention.
2.  **`ask`**: The agent must provide a "preview" of the intended change, and the system interrupts execution to wait for user approval.
3.  **`deny`**: The tool is blocked from execution.

### Metadata Definition
Default permissions are defined in `backend/app/agent_runtime/tools/permission_metadata.py`. Destructive or creative tools (like `delete_chapter` or `write_chapter`) default to `ask`, while read-only tools default to `allow`.

**Sources:** [backend/app/agent_runtime/tools/permission_metadata.py:17-61](), [frontend/src/features/settings/components/agent-tools-settings.tsx:23-23]()

### Approval Flow Logic
```mermaid
sequenceDiagram
    participant LLM as LLM Agent
    participant SR as SessionRunner
    participant TR as ToolRegistry
    participant UI as Frontend UI

    LLM->>SR: Tool Call (e.g., write_chapter)
    SR->>TR: Check Permission Mode
    alt mode == "ask"
        TR->>SR: Return Interrupt Preview
        SR->>UI: Emit 'interrupt' Event (with diff)
        UI->>SR: User Approves / Rejects
    else mode == "allow"
        SR->>TR: Execute Tool Directly
    end
    SR->>LLM: Return Tool Result
```
**Sources:** [backend/app/agent_runtime/tools/base.py:89-115](), [backend/app/agent_runtime/tools/impls/chapter/diff_preview.py:106-119]()

---

## Tool Implementation Details

### The `text_match` Utility
The `edit_chapter` and `edit_note` tools use a `fuzzy_replace` utility to perform precise edits on large text blocks without requiring the LLM to output the entire document.

*   **Implementation**: It searches for the `old_content` string within the target text. If an exact match isn't found, it can utilize fuzzy matching to handle minor discrepancies in whitespace or punctuation.
*   **Safety**: If the `old_content` is not found or is ambiguous, the tool raises a `ToolExecutionError`.

**Sources:** [backend/app/agent_runtime/tools/text_match.py:10-60](), [backend/app/agent_runtime/tools/impls/chapter/edit_chapter.py:149-154]()

### Data Refresh Hooks
When an agent modifies the database (e.g., creating a character or editing a chapter), the frontend state must be synchronized. OpenFic uses **Tool Hooks** to trigger Socket.IO events.

*   **`chapter_refresh`**: Triggered by `write_chapter`, `edit_chapter`, `delete_chapter`. Emits `project:chapters_updated`.
*   **`note_refresh`**: Triggered by `write_note`, `edit_note`. Emits `project:notes_updated`.
*   **`character_refresh`**: Triggered by character write tools. Emits `project:characters_updated`.

**Sources:** [backend/app/agent_runtime/tools/hooks/chapter_refresh.py:5-15](), [backend/app/agent_runtime/tools/hooks/note_refresh.py:5-15](), [frontend/src/features/assistant/lib/entity-list-cache.ts:10-20]()

---

## Frontend Integration

The frontend provides a rich UI for tool interactions, including diff previews for `ask` mode tools.

### Tool Message Registry
The `TOOL_REGISTRY` in the frontend maps backend tool names to Lucide icons and specialized rendering components.

| Tool Name | Icon | Component |
| :--- | :--- | :--- |
| `write_chapter` | `FilePenLine` | `ChapterToolMessage` |
| `ask_user` | `MessageCircleQuestionMark` | `AskUserToolMessage` |
| `web_search` | `Globe` | `WebSearchToolMessage` |
| `write_plan` | `ListTodo` | `PlanToolMessage` |

**Sources:** [frontend/src/features/assistant/components/agent/message-blocks/tools/shared/tool-message-registry.tsx:122-220]()

### Entity Mapping Diagram
This diagram shows how UI components relate to backend repositories during tool execution.

```mermaid
graph LR
    subgraph "Frontend Components"
        UI_Chapter["ChapterToolMessage"]
        UI_Note["NoteToolMessage"]
    end

    subgraph "Backend Repositories"
        Repo_Chapter["chapter_repo"]
        Repo_Note["note_repo"]
    end

    subgraph "Tool Hooks"
        Hook_C["chapter_refresh"]
        Hook_N["note_refresh"]
    end

    UI_Chapter -- "edit_chapter" --> Repo_Chapter
    Repo_Chapter -- "triggers" --> Hook_C
    Hook_C -- "Socket.IO" --> UI_Chapter

    UI_Note -- "write_note" --> Repo_Note
    Repo_Note -- "triggers" --> Hook_N
    Hook_N -- "Socket.IO" --> UI_Note
```
**Sources:** [backend/app/agent_runtime/tools/hooks/chapter_refresh.py:10-20](), [backend/app/agent_runtime/tools/hooks/note_refresh.py:10-20](), [frontend/src/features/assistant/components/agent/message-blocks/tools/chapter/chapter-tool-message.tsx:10-30]()

---

# Page: Context Management & Compaction

# Context Management & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/build_context.py
- backend/app/agent_runtime/context/compaction/service.py
- backend/app/agent_runtime/context/compaction/window.py
- backend/app/agent_runtime/context/parts/rules.py
- backend/app/agent_runtime/context/parts/system_prompt.py
- backend/app/agent_runtime/context/processors/compress.py
- backend/app/agent_runtime/fork.py
- backend/app/agent_runtime/graph/orchestrator/graph.py
- backend/app/agent_runtime/plan/service.py
- backend/app/agent_runtime/tools/impls/plan/write_plan.py
- backend/app/api/routers/agent_rules.py
- backend/app/api/schemas/agent_rule.py
- backend/app/memory/chapter/summary_generator.py
- backend/app/memory/prompt_chain_runner.py
- backend/app/prompts/builtin-agents/actor.yaml
- backend/app/prompts/builtin-agents/auditor.yaml
- backend/app/prompts/builtin-agents/build.yaml
- backend/app/prompts/builtin-agents/composer.yaml
- backend/app/prompts/builtin-agents/plan.yaml
- backend/app/prompts/builtin-agents/reviewer.yaml
- backend/app/prompts/builtin-agents/writer.yaml
- backend/app/prompts/loader.py
- backend/app/storage/migrations/versions/1016_add_scope_to_agent_rules.py
- backend/app/storage/models/agent_rule.py
- backend/app/storage/repos/agent_rule_repo.py
- backend/app/storage/services/agent_rule_service.py
- backend/app/storage/services/prompt_chain_service.py
- backend/tests/agent_runtime/context/parts/test_rules.py
- backend/tests/agent_runtime/context/test_build_context.py
- backend/tests/agent_runtime/context/test_compaction_primitives.py
- backend/tests/agent_runtime/context/test_compaction_service.py
- backend/tests/agent_runtime/context/test_compression.py
- backend/tests/agent_runtime/plan/test_service.py
- backend/tests/agent_runtime/tools/test_plan_tools.py
- backend/tests/api/test_agent_rules.py
- backend/tests/memory/test_chapter_summary_generator.py
- backend/tests/memory/test_prompt_chain_runner.py
- frontend/src/components/select.tsx
- frontend/src/features/settings/components/rules-settings.tsx
- frontend/src/features/settings/components/skills-settings.css

</details>



The OpenFic agent runtime manages a dynamic context window that integrates static instructions (system prompts, rules), project-specific knowledge (skills, world info), and session history. To handle long-running creative writing tasks that exceed LLM token limits, the system employs a sophisticated **Compaction** mechanism that summarizes historical turns while preserving essential planning information.

## Context Assembly Pipeline

The context is built by `build_context_parts` in `backend/app/agent_runtime/context/build_context.py` [22-38](). It aggregates several components into a list of `ContextMessage` objects before they are converted to LangChain messages for the LLM.

### Context Components
1.  **System Prompt**: Built via `build_system_prompt`, incorporating agent-specific definitions [backend/app/agent_runtime/context/parts/system_prompt.py:9-9]().
2.  **Rules**: Project-level behavioral constraints fetched via `build_rules` [backend/app/agent_runtime/context/parts/rules.py:7-7]().
3.  **Skills**: Contextual capabilities injected based on the current node state [backend/app/agent_runtime/context/parts/skills.py:8-8]().
4.  **History**: The sequence of previous messages in the current session [backend/app/agent_runtime/context/parts/history.py:6-6]().

### Context Data Flow
The following diagram illustrates how the `AgentRuntimeState` and database entities are transformed into the final LLM prompt.

**Diagram: Context Assembly & Overlay**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SP["System Prompt (YAML)"]
        AR["Agent Rules"]
        AS["Agent Skills"]
        HIST["Session History"]
    end

    subgraph "Code Entity Space"
        ARS["AgentRuntimeState"]
        BCP["build_context_parts"]
        COR["compaction_repo.list_by_session"]
        ACO["apply_compaction_overlay"]
        LC["to_langchain_messages"]
    end

    ARS --> BCP
    SP --> BCP
    AR --> BCP
    AS --> BCP
    HIST --> BCP
    
    BCP --> COR
    COR --> ACO
    ACO --> LC
    LC --> LLM["LLM Chat Completion"]
```
**Sources:** [backend/app/agent_runtime/context/build_context.py:22-66](), [backend/app/agent_runtime/context/compaction/overlay.py:4-4]()

---

## Compaction System

Compaction is the process of summarizing old conversation turns to free up token space. It is triggered automatically when the history length exceeds defined thresholds.

### The Compaction Window
The system selects a "window" of messages to compact using `select_compaction_window`.
- **Lower Bound**: Starts after the last existing compaction or the first user message [backend/app/agent_runtime/context/compaction/window.py:43-55]().
- **Tail Protection**: A specific budget of recent messages (defined by `TAIL_TOKEN_BUDGET`) is always kept as raw history to maintain immediate conversational coherence [backend/app/agent_runtime/context/compaction/window.py:94-96]().
- **Transcript Generation**: The selected messages are converted into a structured XML-like transcript using `to_transcript` for the summarization LLM [backend/app/agent_runtime/context/compaction/transcript.py:8-8]().

### Implementation of `compact_window`
The core logic resides in `backend/app/agent_runtime/context/compaction/service.py`.
1.  **Start Event**: Emits `agent:compaction_start` [91-116]().
2.  **LLM Summarization**: Uses a specialized prompt to generate a concise summary of the transcript [142-157]().
3.  **Plan Integration**: If a plan exists for the session, the current plan state is appended to the summary to ensure the agent never loses track of its goals [171-176]().
4.  **Persistence**: The result is saved as a `PersistedCompaction` record via `compaction_repo.insert_compaction` [183-194]().

### Overlay Logic
When building context, `apply_compaction_overlay` replaces the original range of messages (identified by `seq` numbers) with a single `user` message containing the summary wrapped in `<compaction-summary>` tags [backend/app/agent_runtime/context/compaction/overlay.py:6-6]().

**Sources:** [backend/app/agent_runtime/context/compaction/service.py:91-215](), [backend/app/agent_runtime/context/compaction/window.py:79-126](), [backend/tests/agent_runtime/context/test_compaction_primitives.py:45-61]()

---

## Planning & PlanRecord

The `write_plan` tool allows agents to maintain a structured TODO list. This is critical for compaction because raw history of "what we planned to do" is often lost, but the `PlanRecord` ensures the current roadmap is always injected into the compacted summary.

### Data Structures
- **PlanRecord**: The root record for a session's plan [backend/app/agent_runtime/persistence/model.py:12-12]().
- **PlanTodoRecord**: Individual tasks with `status` (pending, in_progress, completed) and `priority` (low, medium, high) [backend/app/agent_runtime/plan/service.py:15-16]().

### Plan Tool Integration
The `WritePlanTool` performs a full replacement of the session's plan.
- **Service Call**: `plan_service.write_plan` replaces all existing todos for the session [backend/app/agent_runtime/plan/service.py:81-117]().
- **Formatting**: Todos are formatted into a numbered list for LLM consumption [backend/app/agent_runtime/plan/service.py:19-23]().

**Diagram: Plan Persistence & Injection**
```mermaid
graph LR
    subgraph "Agent Tools"
        WPT["WritePlanTool"]
    end

    subgraph "Persistence Layer"
        PS["plan_service.write_plan"]
        PR["PlanRecord (DB)"]
        PTR["PlanTodoRecord (DB)"]
    end

    subgraph "Compaction"
        CPB["_current_plan_block"]
        SUM["Compaction Summary"]
    end

    WPT --> PS
    PS --> PR
    PS --> PTR
    PTR -- "fetch" --> CPB
    CPB -- "append" --> SUM
```
**Sources:** [backend/app/agent_runtime/tools/impls/plan/write_plan.py:23-77](), [backend/app/agent_runtime/context/compaction/service.py:66-82](), [backend/app/agent_runtime/plan/service.py:81-117]()

---

## Auto-Compaction Triggers

Compaction is not just manual; it is integrated into the `SessionRunner` lifecycle. 
- **Token Thresholds**: Triggered when `source_input_tokens` exceeds `MIN_COMPACTABLE_TOKENS` [backend/app/agent_runtime/context/compaction/window.py:104-105]().
- **Event Streaming**: The UI receives `agent:compaction_start` and `agent:compaction_success` events to update the "Context Usage" visualization [backend/app/agent_runtime/context/compaction/service.py:105-116]().

**Sources:** [backend/app/agent_runtime/context/compaction/service.py:105-221](), [backend/app/agent_runtime/context/compaction/window.py:6-10]()

---

# Page: Checkpointing, Revisions & Human-in-the-Loop

# Checkpointing, Revisions & Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/persistence/loader.py
- backend/app/agent_runtime/persistence/model.py
- backend/app/agent_runtime/persistence/task_projection.py
- backend/app/agent_runtime/revisions.py
- backend/app/agent_runtime/runner/checkpointer.py
- backend/app/agent_runtime/runner/event_translator.py
- backend/app/agent_runtime/runner/run_registry.py
- backend/app/agent_runtime/tool_call_recovery.py
- backend/app/agent_runtime/tools/errors.py
- backend/app/agent_runtime/tools/impls/chapter/update_index.py
- backend/app/agent_runtime/tools/impls/interaction/ask_user.py
- backend/app/agent_runtime/tools/impls/orchestration/common.py
- backend/app/agent_runtime/tools/impls/orchestration/dispatch_subagent.py
- backend/app/agent_runtime/tools/impls/orchestration/notify_subagent.py
- backend/tests/agent_runtime/persistence/test_loader.py
- backend/tests/agent_runtime/test_agent_compaction_api.py
- backend/tests/agent_runtime/test_agent_revision_rollback.py
- backend/tests/agent_runtime/test_checkpointer.py
- backend/tests/agent_runtime/test_event_translator.py
- backend/tests/agent_runtime/tools/test_ask_user.py
- backend/tests/api/test_agent_settings_lock.py
- frontend/src/features/assistant/components/agent/agent-special-panels-state.ts
- frontend/src/features/assistant/components/agent/message-blocks/panels/clarification-special-panel.tsx

</details>



OpenFic implements a robust persistence and interaction layer designed to manage long-running AI agent sessions. This system ensures that agent states are durable, user-controlled through a revision history, and capable of pausing for human intervention via interrupts.

## 1. AsyncSqliteSaver Checkpointer

The `AsyncSqliteSaver` is the core persistence engine for agent execution states, leveraging SQLite with Write-Ahead Logging (WAL) for high-concurrency performance [backend/app/agent_runtime/runner/checkpointer.py:17-30]().

### 1.1 Maintenance and Optimization
To prevent database bloat and ensure data integrity, the checkpointer implements several maintenance routines:
*   **Incremental Auto-Vacuum**: Configured to reclaim space from deleted checkpoints in small batches to avoid blocking the event loop [backend/app/agent_runtime/runner/checkpointer.py:38-41]().
*   **Checkpoint Pruning**: Automatically removes unreachable checkpoints (orphans) that are no longer referenced by the active thread history [backend/app/agent_runtime/runner/checkpointer.py:20-27]().
*   **Sanitization**: Before serialization, the `_CheckpointSerializer` scrubs sensitive information (like plaintext API keys) and handles cyclic references in `AIMessage` objects to prevent serialization failures [backend/app/agent_runtime/runner/checkpointer.py:45-90]().

### 1.2 Data Flow: Checkpoint Persistence
```mermaid
graph TD
    subgraph "Agent Runtime"
        A["LangGraph State"] --> B["_CheckpointSerializer"]
        B --> C["Sanitize Cyclic Refs"]
        C --> D["Strip API Keys"]
    end
    
    subgraph "AsyncSqliteSaver"
        D --> E["aiosqlite Connection"]
        E --> F[("agent_checkpoints.db (WAL Mode)")]
    end
    
    F --> G["Maintenance: Incremental Vacuum"]
    F --> H["Maintenance: Prune Orphans"]
```
**Sources:** [backend/app/agent_runtime/runner/checkpointer.py:17-181](), [backend/tests/agent_runtime/test_checkpointer.py:45-103]()

---

## 2. Revision Tracking & Rollback

OpenFic maintains a `Revision` model that acts as a version control system for the entire project state, including chapters, world info, and agent message history [backend/app/agent_runtime/revisions.py:23-31]().

### 2.1 Snapshots and Content Deduplication
When a revision is created, the system takes "images" of modified entities. To optimize storage, large text content is deduplicated using a `RevisionContentBlob` table. Content exceeding the `INLINE_THRESHOLD` is compressed and stored as a blob, while smaller updates remain inline [backend/app/agent_runtime/revisions.py:198-209]().

### 2.2 Rollback Logic
The `AgentRollbackResult` encapsulates the state change when a user reverts to a previous point in time. The process involves:
1.  Identifying the target `Revision`.
2.  Restoring `Chapter`, `Note`, and `WorldInfoEntry` states from snapshots [backend/app/agent_runtime/revisions.py:107-119]().
3.  Cleaning up `AgentChildRun` boundaries and deleting attachments associated with rolled-back messages [backend/app/agent_runtime/revisions.py:12-14]().

**Sources:** [backend/app/agent_runtime/revisions.py:54-120](), [backend/app/agent_runtime/persistence/model.py:1-50]()

---

## 3. Human-in-the-Loop (HITL)

The system supports explicit interrupts where the agent must wait for human input or approval before proceeding.

### 3.1 The `ask_user` Mechanism
The `AskUserTool` allows agents to pose structured questions to the user. It utilizes the LangGraph `interrupt` function, which suspends the graph execution and saves the current state as a checkpoint [backend/app/agent_runtime/tools/impls/interaction/ask_user.py:28-54]().

| Entity | Role |
| :--- | :--- |
| `Question` | Pydantic model defining the title, description, and options [backend/app/agent_runtime/tools/impls/interaction/ask_user.py:15-21](). |
| `interrupt(payload)` | LangGraph primitive that halts execution until a `resume` signal is received [backend/app/agent_runtime/tools/impls/interaction/ask_user.py:54](). |
| `ClarificationSpecialPanel` | React UI component that renders the question and captures user answers [frontend/src/features/assistant/components/agent/message-blocks/panels/clarification-special-panel.tsx:31-50](). |

### 3.2 Tool Approval Flow
Certain sensitive tools (e.g., `write_chapter`, `delete_chapter`) trigger a `tool_approval` interrupt. The backend emits a preview event to the frontend via Socket.IO, allowing the user to inspect the proposed changes before the agent executes the tool [backend/app/agent_runtime/tools/impls/orchestration/common.py:130-163]().

**Sources:** [backend/app/agent_runtime/tools/impls/interaction/ask_user.py:28-66](), [frontend/src/features/assistant/components/agent/agent-special-panels-state.ts:83-127](), [backend/app/agent_runtime/tools/impls/orchestration/common.py:130-163]()

---

## 4. Subagent Orchestration Persistence

When a `primary` agent dispatches a `subagent`, the system creates an `AgentChildRun` record. This links the parent thread to the child thread and tracks the revision boundaries [backend/app/agent_runtime/tools/impls/orchestration/dispatch_subagent.py:67-94]().

### 4.1 Subagent Lifecycle Data Flow
```mermaid
sequenceDiagram
    participant P as Primary Agent (Runner)
    participant D as DispatchSubagentTool
    participant DB as SQLite (Revisions/Tasks)
    participant S as Subagent (Runner)

    P->>D: invoke(agent_type, prompt)
    D->>DB: create_child_run(dispatch_id)
    D->>DB: enqueue_child_run_request
    D->>S: make_subagent_runner()
    S->>S: Execute ReAct Loop
    S->>DB: Update Checkpoints
    S->>D: return assistant_content
    D->>P: return ToolOutput
```

### 4.2 Resuming Subagents
The `NotifySubagentTool` allows a primary agent to send follow-up messages to an existing subagent session. It resolves the `dispatch_id`, ensures the thread is active, and appends a new request to the child run's queue [backend/app/agent_runtime/tools/impls/orchestration/notify_subagent.py:44-94]().

**Sources:** [backend/app/agent_runtime/tools/impls/orchestration/dispatch_subagent.py:135-162](), [backend/app/agent_runtime/tools/impls/orchestration/notify_subagent.py:90-170](), [backend/app/agent_runtime/persistence/child_runs.py:1-100]()

---

# Page: Agent Definitions & Built-in Agents

# Agent Definitions & Built-in Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/agents/definitions.py
- backend/app/agent_runtime/context/parts/system_prompt.py
- backend/app/agent_runtime/model_config.py
- backend/app/agent_runtime/tools/impls/__init__.py
- backend/app/prompts/builtin-agents/actor.yaml
- backend/app/prompts/builtin-agents/auditor.yaml
- backend/app/prompts/builtin-agents/build.yaml
- backend/app/prompts/builtin-agents/composer.yaml
- backend/app/prompts/builtin-agents/plan.yaml
- backend/app/prompts/builtin-agents/reviewer.yaml
- backend/app/prompts/builtin-agents/writer.yaml
- backend/app/prompts/loader.py
- backend/app/storage/services/agent_definition_service.py
- backend/app/storage/services/prompt_chain_service.py
- backend/tests/agent_runtime/test_agent_definitions.py
- backend/tests/agent_runtime/tools/test_dispatch_description_hook.py
- backend/tests/api/test_agent_definitions.py
- backend/tests/storage/test_agent_definition_service.py
- frontend/src/features/settings/components/agent-definitions-settings.tsx
- frontend/src/features/settings/components/settings-dialog.css
- frontend/src/features/settings/lib/agent-definitions.types.ts
- frontend/src/lib/model.types.ts

</details>



The **Agent Definition** system in OpenFic provides a structured way to define AI agent personas, their tool capabilities, and their orchestration relationships. It distinguishes between **Built-in Agents** (shipped with the core system) and **Custom Agents** (created by users), while providing a shadowing mechanism that allows users to override default behaviors without modifying source code.

## 1. AgentDefinition System Architecture

Agents are defined by the `AgentDefinition` dataclass, which encapsulates their persona, technical constraints (model, tools), and branding.

### Core Entity: AgentDefinition
Defined in `[backend/app/agent_runtime/agents/definitions.py:16-30]()`, the class includes:
*   **key**: Unique identifier (e.g., `writer`, `reviewer`).
*   **kind**: Either `primary` (can start sessions and interact with users) or `subagent` (delegated to by primary agents).
*   **prompt_agent_name**: The identifier used to look up the system prompt in the `PromptChain` system.
*   **enabled_tool_categories**: A tuple of tool groups the agent is permitted to use (e.g., `chapter_read`, `web_search`).
*   **delegatable_agents**: For primary agents, a list of subagent keys they are allowed to call via the `dispatch_subagent` tool.
*   **source**: `builtin` or `custom`.

### Data Flow & Shadowing Mechanism
OpenFic employs a shadowing mechanism where database records in the `AgentDefinitionRecord` table override the hardcoded `DEFAULT_AGENT_DEFINITIONS`.

| Source | Priority | Persistence |
| :--- | :--- | :--- |
| **Built-in Defaults** | Low | Hardcoded in `definitions.py` |
| **Database Records** | High | `agent_definition` table (SQLAlchemy) |

When `load_all_agent_definitions` is called, it first loads all built-in keys and then merges them with records from the database [backend/app/storage/services/agent_definition_service.py:61-73]().

### Diagram: Definition Resolution Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User selects 'Writer' in UI"]
    end

    subgraph "Code Entity Space"
        Service["agent_definition_service.get_definition()"]
        DefaultMap["DEFAULT_AGENT_DEFINITIONS (Hardcoded)"]
        DB["AgentDefinitionRecord (SQLite)"]
        FinalDef["AgentDefinition Object"]
    end

    UserAction --> Service
    Service -->|1. Check DB| DB
    Service -->|2. Fallback to| DefaultMap
    DB -->|Merge/Override| FinalDef
    DefaultMap -->|Provide Defaults| FinalDef
    FinalDef -->|Inject into| SessionRunner["SessionRunner (Agent Context)"]
```
**Sources:** `[backend/app/agent_runtime/agents/definitions.py:45-232]()`, `[backend/app/storage/services/agent_definition_service.py:61-80]()`

---

## 2. Built-in Agents & YAML Prompts

OpenFic ships with eight specialized built-in agents. Each has a dedicated YAML prompt file located in `backend/app/prompts/builtin-agents/`.

### Built-in Agent Catalog
| Key | Kind | Primary Role | Key Tool Categories |
| :--- | :--- | :--- | :--- |
| `build` | Primary | General purpose writing and orchestration. | All (Orchestration, Read/Write, Web) |
| `plan` | Primary | Long-term planning and subagent coordination. | Plan, Orchestration, Interaction |
| `explore` | Subagent | Information gathering and research. | Web Search, Read Tools |
| `composer` | Subagent | Plot design and outline structure. | Plan, Note Write, World Write |
| `writer` | Subagent | Drafting and editing chapter text. | Chapter Write, Plan, Read Tools |
| `reviewer` | Subagent | Critical review of drafted content. | Plan, Read Tools |
| `actor` | Subagent | Executing specific state changes/actions. | Plan, All Write Tools |
| `auditor` | Subagent | Reviewing plans and logic consistency. | Plan, Read Tools |

**Sources:** `[backend/app/agent_runtime/agents/definitions.py:33-231]()`

### Prompt Structure (YAML)
Built-in agents use a multi-entry system prompt structure. For example, the `composer` agent [backend/app/prompts/builtin-agents/composer.yaml]() defines entries for:
*   **Role Definition**: Professional web novel writer persona.
*   **Two-Level Granularity**: Instructions for "Dramatic Units" and "Beats".
*   **Self-Check**: A list of criteria for the agent to verify before finishing.

---

## 3. Tool Category & Delegation Constraints

The system enforces strict rules on how agents can interact with tools and each other.

### Tool Category Assignment
Tools are grouped into categories. The `AgentDefinition` determines which categories an agent can access.
*   **Restricted Categories**: Subagents are strictly prohibited from using `orchestration` (calling other agents) and `interaction` (asking the user questions) [backend/app/storage/services/agent_definition_service.py:22-23]().
*   **Normalization**: The `agent_definition_service` automatically filters out these restricted categories if a user attempts to assign them to a subagent via the API [backend/app/storage/services/agent_definition_service.py:39-49]().

### Delegation Mechanism
Primary agents (like `build` and `plan`) define a `delegatable_agents` list. This list populates the `dispatch_subagent` tool's valid targets. If an agent is not in this list, the primary agent cannot delegate tasks to it [backend/app/agent_runtime/agents/definitions.py:74-81]().

---

## 4. Agent Branding & UI Integration

The frontend uses branding metadata to distinguish agents in the `AssistantSidebar`.

*   **Color & Icon**: Defined in `AgentDefinition` (e.g., `build` is "blue" with "pen-tool" icon) [backend/app/agent_runtime/agents/definitions.py:72-73]().
*   **Branding Utilities**: The `getAgentDisplayDescription` and `AgentBrandIcon` components handle the visual rendering of these properties [frontend/src/features/settings/components/agent-definitions-settings.tsx:35-40]().

### Dispatch Description Hook
To help the orchestrator decide which agent to call, the system uses a `dispatch_description_hook`. This allows the agent definition to provide a dynamic description of its capabilities to the LLM during the tool-calling phase.

---

## 5. Implementation Details

### Database Schema
Custom agents and overrides are stored in the `agent_definition` table.
```python
class AgentDefinitionRecord(SQLModel, table=True):
    key: str = Field(primary_key=True)
    display_name: str
    kind: str # primary | subagent
    prompt_agent_name: str
    model_id: str | None
    enabled_tool_categories: list[str]
    enabled_skills: list[str]
    source: str # builtin | custom
    delegatable_agents: list[str]
```
**Sources:** `[backend/app/agent_runtime/persistence/model.py:12]()` (implied by usage in `[backend/app/agent_runtime/agents/definitions.py:12]()`)

### Logic for Custom Agents
When a user creates a custom agent via the `create_definition` service:
1.  A new `AgentDefinitionRecord` is created with `source="custom"` [backend/app/storage/services/agent_definition_service.py:119]().
2.  A new `PromptChain` is initialized for the agent's system prompt [backend/tests/api/test_agent_definitions.py:133-140]().
3.  The agent becomes immediately available for delegation (if added to a primary agent's `delegatable_agents` list).

### Diagram: Agent Runtime Initialization
```mermaid
sequenceDiagram
    participant API as Agent Router
    participant Service as AgentDefinitionService
    participant Repo as AgentDefinitionRepo
    participant Prompt as PromptChainService
    participant Runner as SessionRunner

    API->>Service: list_definitions(session)
    Service->>Repo: list_all(session)
    Repo-->>Service: Return DB Records
    Service->>Service: Merge with Built-in Defaults
    Service-->>API: Return Final Definitions
    
    Note over Runner: During Agent Start
    Runner->>Service: get_definition(agent_key)
    Service-->>Runner: Return AgentDefinition
    Runner->>Prompt: get_latest_version(prompt_agent_name)
    Prompt-->>Runner: Return System Prompt Text
```
**Sources:** `[backend/app/storage/services/agent_definition_service.py:61-80]()`, `[backend/app/agent_runtime/context/parts/system_prompt.py]()`

---

# Page: LLM Model Provider System

# LLM Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/models.py
- backend/app/api/schemas/model.py
- backend/app/models/adapters/__init__.py
- backend/app/models/catalog/service.py
- backend/app/models/clients/model_factory.py
- backend/app/models/entities/model_provider.py
- backend/app/models/registry.py
- backend/app/models/services/model_provider_service.py
- backend/app/models/services/model_service.py
- backend/tests/agent_runtime/test_model_factory.py
- backend/tests/api/test_model_providers.py
- backend/tests/api/test_models.py
- backend/tests/models/test_model_provider_catalog_service.py
- backend/tests/models/test_model_provider_service.py
- backend/tests/models/test_model_registry.py
- frontend/src/components/model-capability-tags.tsx
- frontend/src/components/model-id-select.tsx
- frontend/src/components/provider-id-select.css
- frontend/src/components/provider-id-select.tsx
- frontend/src/features/settings/components/connection-form-dialog.tsx
- frontend/src/features/settings/components/connections-settings.tsx
- frontend/src/features/settings/components/model-form-dialog.tsx
- frontend/src/features/settings/components/models-settings.tsx
- frontend/src/features/settings/lib/model-api.ts
- frontend/src/features/settings/lib/provider-utils.ts

</details>



The LLM Model Provider System is a multi-layered abstraction designed to unify disparate AI service providers (OpenAI, Anthropic, Google Gemini, etc.) into a consistent interface for the [AI Agent Runtime](#3). It handles model configuration, API compatibility adapters, credential encryption, and a dynamic model catalog.

## System Architecture

The system follows a factory pattern where a `ModelConfig` is transformed into a `Runnable` chat model via an adapter registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Selection (UI)"]
    end

    subgraph "Code Entity Space"
        CatalogService["ModelProviderCatalogService"]
        ProviderService["ModelProviderService"]
        Registry["AdapterRegistry"]
        Factory["model_factory.py"]
        
        subgraph "Adapters"
            OA["OpenAIAdapter"]
            ANT["AnthropicAdapter"]
            GEM["GeminiAdapter"]
        end
    end

    User -->|CRUD| ProviderService
    ProviderService -->|Matches| CatalogService
    ProviderService -->|Requests Adapter| Registry
    Registry --> OA & ANT & GEM
    Factory -->|create_chat_model| Registry
    Factory -->|Returns| LangChainModel["Runnable[LanguageModelInput, BaseMessage]"]

    style OA stroke-dasharray: 5 5
    style ANT stroke-dasharray: 5 5
    style GEM stroke-dasharray: 5 5
```
**Sources:** [backend/app/models/clients/model_factory.py:137-140](), [backend/app/models/registry.py:1-20](), [backend/app/models/services/model_provider_service.py:34-50]()

## Provider Abstraction & Adapters

OpenFic supports both native and compatible provider types. The `AdapterRegistry` manages these mappings, allowing the system to treat a custom OpenAI-compatible endpoint the same as the official OpenAI API while maintaining specific logic for unique providers like DeepSeek or Anthropic.

### Supported Provider Types
| Category | Types | Role |
| :--- | :--- | :--- |
| **Native** | `openai`, `anthropic`, `google-genai`, `deepseek` | Optimized native SDK integrations. |
| **Compatible** | `openai-compatible`, `anthropic-compatible`, `gemini-compatible` | Allows custom URLs and headers for gateways (e.g., OpenRouter, OneAPI). |
| **Specialized** | `ollama`, `nvidia-ai-endpoints`, `groq` | Pre-configured for specific inference backends. |

For implementation details on specific adapters and the factory logic, see **[Model Factory & Adapters](#4.1)**.

**Sources:** [backend/app/models/entities/model_provider.py:38-46](), [backend/app/models/services/model_provider_service.py:24-31](), [backend/app/models/clients/model_factory.py:142-200]()

## Model Catalog & Discovery

The system maintains a comprehensive catalog of AI models via the `ModelProviderCatalogService`. This service bridges the gap between raw API endpoints and human-readable metadata.

*   **Models.dev Integration:** The catalog synchronizes with `models.dev` to provide up-to-date information on model capabilities (e.g., reasoning, tool calling) and pricing [backend/app/models/catalog/service.py:34-66]().
*   **Capability Tags:** Models are tagged with capabilities such as `reasoning` or `tool_use`, which the UI uses to render visual badges [frontend/src/components/model-capability-tags.tsx]().
*   **Automatic Matching:** When a user adds a custom provider, the `match_saved_provider` method attempts to identify the underlying service by URL normalization to apply the correct icon and metadata [backend/app/models/catalog/service.py:228-250]().

For details on CRUD operations and the catalog snapshot mechanism, see **[Provider & Model Management](#4.2)**.

**Sources:** [backend/app/models/catalog/service.py:87-113](), [backend/app/models/services/model_provider_service.py:67-70]()

## Security & Persistence

Sensitive credentials and custom configurations are handled with strict isolation:
*   **Encryption:** `api_key` and `custom_headers` are encrypted using `EncryptionService` before being stored in the SQLite database `model_providers` table [backend/app/models/entities/model_provider.py:33-37](), [backend/app/models/services/model_provider_service.py:205-221]().
*   **Header Normalization:** Custom providers support arbitrary headers (e.g., `X-Title` for OpenRouter), which are normalized and securely retrieved only at runtime [backend/app/models/services/model_provider_service.py:97-157]().
*   **Settings Lock:** During active agent sessions, a "Settings Lock" mechanism prevents modification of providers to ensure execution stability [frontend/src/features/settings/components/connections-settings.tsx:50-55]().

### Data Flow: Configuration to Runtime

```mermaid
sequenceDiagram
    participant UI as Connections UI
    participant MPS as ModelProviderService
    participant DB as SQLite (model_providers)
    participant MF as ModelFactory
    participant LC as LangChain Adapter

    UI->>MPS: Create Provider (API Key + Headers)
    MPS->>MPS: Encrypt Sensitive Data
    MPS->>DB: Persist ModelProvider Entity
    Note over UI, DB: --- Runtime Initiation ---
    MF->>DB: Load ModelProvider
    MF->>MPS: Decrypt API Key & Headers
    MF->>MF: Construct ModelConfig
    MF->>LC: Instantiate Chat Model (e.g. ChatOpenAI)
    LC-->>MF: Return Runnable
```
**Sources:** [backend/app/models/services/model_provider_service.py:180-223](), [backend/app/models/clients/model_factory.py:137-140](), [backend/tests/api/test_model_providers.py:45-74]()

## Reasoning Effort Normalization

A key feature of the OpenFic model system is the normalization of "reasoning effort" across different providers. The `ModelConfig` and `create_chat_model` factory translate a unified `ReasoningEffort` enum (low, medium, high) into provider-specific parameters:
*   **OpenAI:** Maps to the `reasoning_effort` field [backend/app/models/clients/model_factory.py:116]().
*   **Google Gemini:** Maps to `thinking_level` [backend/app/models/clients/model_factory.py:169]().
*   **DeepSeek:** Handled via a specific payload patcher to ensure compatibility with their unique reasoning output format [backend/app/models/clients/model_factory.py:9]().

**Sources:** [backend/app/models/clients/model_factory.py:74-85](), [backend/app/models/clients/model_params.py:19-22]()

---

# Page: Model Factory & Adapters

# Model Factory & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/graph/llm_invoke.py
- backend/app/background/jobs/base.py
- backend/app/background/jobs/definitions/chapter_summary.py
- backend/app/background/jobs/definitions/summary_batch.py
- backend/app/background/llm/resolver.py
- backend/app/models/adapters/__init__.py
- backend/app/models/adapters/anthropic_compatible.py
- backend/app/models/adapters/gemini_compatible.py
- backend/app/models/adapters/google_genai.py
- backend/app/models/adapters/openai_compatible.py
- backend/app/models/adapters/openai_responses_compatible.py
- backend/app/models/adapters/openrouter.py
- backend/app/models/catalog/service.py
- backend/app/models/clients/embedding_client.py
- backend/app/models/clients/llm_client.py
- backend/app/models/clients/model_factory.py
- backend/app/models/clients/rerank_client.py
- backend/app/models/entities/model_provider.py
- backend/app/models/helpers/__init__.py
- backend/app/models/helpers/openrouter_attribution.py
- backend/app/models/registry.py
- backend/app/models/services/model_provider_service.py
- backend/app/settings.py
- backend/tests/agent_runtime/graph/test_llm_invoke.py
- backend/tests/agent_runtime/test_model_factory.py
- backend/tests/api/test_model_providers.py
- backend/tests/models/test_anthropic_compatible_adapter.py
- backend/tests/models/test_gemini_compatible_adapter.py
- backend/tests/models/test_google_genai_adapter.py
- backend/tests/models/test_model_provider_catalog_service.py
- backend/tests/models/test_model_provider_service.py
- backend/tests/models/test_model_registry.py
- backend/tests/models/test_openai_compatible_adapter.py
- backend/tests/models/test_openai_responses_compatible_adapter.py
- backend/tests/models/test_openrouter_attribution.py
- backend/tests/providers/test_fastembed_clients.py
- frontend/src/features/settings/lib/provider-utils.ts

</details>



The LLM Model Provider System abstracts multiple AI service providers into a unified interface for the OpenFic agent runtime and background tasks. This system handles provider-specific payloads, reasoning effort normalization, and secure credential management.

## Architecture Overview

The system follows a factory pattern where `ModelConfig` objects are transformed into executable LangChain `Runnable` instances via the `create_chat_model` entry point.

### Data Flow: Config to Client
The following diagram illustrates how a raw configuration is processed through the factory into a provider-specific adapter.

**Model Factory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Selection (Provider + Model)"]
    end

    subgraph "Code Entity Space"
        Config["ModelConfig [backend/app/models/clients/model_factory.py]"]
        Factory["create_chat_model() [backend/app/models/clients/model_factory.py]"]
        Registry["AdapterRegistry [backend/app/models/registry.py]"]
        
        subgraph "Adapters [backend/app/models/adapters/]"
            OAI["OpenAIAdapter"]
            ANT["AnthropicAdapter"]
            GEM["GoogleGenAIAdapter"]
            DSK["DeepSeekAdapter"]
        end
        
        LC["LangChain Runnable (ChatOpenAI / ChatAnthropic / etc)"]
    end

    User -->|API Request| Config
    Config --> Factory
    Factory --> Registry
    Registry -->|Lookup| OAI
    Registry -->|Lookup| ANT
    Registry -->|Lookup| GEM
    Registry -->|Lookup| DSK
    OAI & ANT & GEM & DSK --> LC
```
**Sources:** `[backend/app/models/clients/model_factory.py:137-234]()`, `[backend/app/models/registry.py:32-53]()`.

---

## Model Configuration & Factory

The `ModelConfig` dataclass serves as the central contract for initializing any LLM. It includes standard sampling parameters and OpenFic-specific reasoning controls.

### ModelConfig Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `provider_type` | `str` | - | Identifier (e.g., `openai`, `anthropic`, `openrouter`) |
| `base_url` | `str` | - | The API endpoint for the provider |
| `api_key` | `str` | - | Decrypted credential |
| `reasoning_effort` | `ReasoningEffort` | `None` | Normalization for o1/o3/DeepSeek-R1/Gemini Thinking |
| `custom_headers` | `dict` | `None` | Encrypted headers for custom gateways |

**Sources:** `[backend/app/models/clients/model_factory.py:31-47]()`.

### The `create_chat_model` Function
This function is the primary factory method. It performs several critical normalization steps:
1.  **Tiktoken Seeding:** Calls `seed_bundled_encodings()` to ensure offline availability of tokenizers `[backend/app/models/clients/model_factory.py:138]()`.
2.  **Reasoning Normalization:** Maps `xhigh` or `max` effort to provider-specific strings like `high` for Anthropic or Gemini `[backend/app/models/clients/model_factory.py:78-83]()`.
3.  **Timeout Injection:** Injects global settings for `llm_connect_timeout` and `llm_request_timeout` `[backend/app/models/clients/model_factory.py:86-90]()`.
4.  **DeepSeek Patching:** Specifically handles DeepSeek's unique reasoning payload requirements `[backend/app/models/clients/model_factory.py:221-234]()`.

---

## Provider Adapters

OpenFic supports a wide range of providers through specific adapters registered in the `AdapterRegistry` `[backend/app/models/registry.py:36-53]()`.

### Reasoning Effort Normalization
Different providers use different schemas for "Reasoning" or "Thinking" models. The factory normalizes these:
-   **OpenAI:** Passed directly as `reasoning_effort` in the body `[backend/app/models/clients/model_factory.py:116]()`.
-   **Anthropic:** Mapped to the `effort` parameter `[backend/app/models/clients/model_factory.py:154]()`.
-   **Google Gemini:** Mapped to `thinking_level` (e.g., "high" for max effort) `[backend/app/models/clients/model_factory.py:169]()`.
-   **DeepSeek:** Patches the payload to ensure reasoning is correctly handled `[backend/app/models/clients/model_factory.py:230-234]()`.

### OpenRouter Integration
For OpenRouter, the factory injects specific attribution headers to identify the application:
-   `HTTP-Referer`: `https://openfic.com`
-   `X-Title`: `OpenFic`
**Sources:** `[backend/app/models/helpers/openrouter_attribution.py:5-7]()`, `[backend/app/models/clients/model_factory.py:23-27]()`.

---

## Embedding & Rerank Clients

Beyond Chat models, the system manages clients for RAG (Retrieval-Augmented Generation) workflows.

### Embedding Client Logic
The system supports both remote (OpenAI/Ollama) and local embeddings.
-   **Provider Types:** `openai`, `ollama`, `huggingface`, `nvidia-ai-endpoints`.
-   **Local Fallback:** Built-in providers for offline use.
**Sources:** `[frontend/src/features/settings/lib/provider-utils.ts:9-15]()`, `[backend/app/models/services/model_provider_service.py:77-78]()`.

### Rerank Support
Specific providers like `nvidia-ai-endpoints`, `cohere`, and `bge` (via custom providers) are supported for reranking search results. The `AdapterRegistry` validates these capabilities via `is_supported(provider_type, "rerank")` `[backend/app/models/registry.py:97-98]()`.

---

## Tiktoken Offline Support

OpenFic bundles tiktoken encoding files to prevent network requests during runtime, which is critical for the Electron desktop environment.

**Tiktoken Initialization Sequence**
```mermaid
sequenceDiagram
    participant App as Agent Runtime
    participant Factory as create_chat_model
    participant TT as tiktoken.load [backend/app/core/utils/tiktoken.py]
    participant Registry as tiktoken.registry

    App->>Factory: Request LLM Client
    Factory->>TT: seed_bundled_encodings()
    TT->>TT: check _BUNDLED_ENCODINGS_SEEDED
    alt Not Seeded
        TT->>Registry: Register "cl100k_base" / "o200k_base"
        Note over TT: Loads from local assets/tiktoken/*.load
        TT->>TT: Set _BUNDLED_ENCODINGS_SEEDED = True
    end
    Factory-->>App: Return Client
```
**Sources:** `[backend/app/models/clients/model_factory.py:138]()`, `[backend/app/core/utils/tiktoken.py]()`.

---

## Implementation Details: Custom Headers

For "Compatible" provider types (e.g., `openai-compatible`), OpenFic allows users to specify custom HTTP headers. These are:
1.  **Encrypted at Rest:** Stored in `ModelProvider.custom_headers_encrypted` using the system's `EncryptionService` `[backend/app/models/entities/model_provider.py:34-37]()`.
2.  **Decrypted at Runtime:** Decrypted by `ModelProviderService.get_decrypted_custom_headers` before being passed to the factory `[backend/app/models/services/model_provider_service.py:97-118]()`.
3.  **Injected into Client:** Passed as `default_headers` to the underlying LangChain client `[backend/app/models/clients/model_factory.py:108]()`.

**Sources:** `[backend/app/models/services/model_provider_service.py:97-122]()`, `[backend/tests/api/test_model_providers.py:45-74]()`.

---

# Page: Provider & Model Management

# Provider & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- backend/app/agent_runtime/tools/hooks/__init__.py
- backend/app/agent_runtime/tools/hooks/character_refresh.py
- backend/app/api/routers/model_icons.py
- backend/app/api/routers/models.py
- backend/app/api/schemas/model.py
- backend/app/api/schemas/model_provider.py
- backend/app/models/catalog/icon_proxy.py
- backend/app/models/repos/model_provider_repo.py
- backend/app/models/services/model_service.py
- backend/tests/agent_runtime/tools/test_character_refresh_hook.py
- backend/tests/api/test_model_icons.py
- backend/tests/api/test_model_provider_catalog.py
- backend/tests/api/test_models.py
- backend/tests/models/test_catalog_icon_proxy.py
- frontend/src/components/model-capability-tags.tsx
- frontend/src/components/model-id-select.tsx
- frontend/src/components/provider-id-select.css
- frontend/src/components/provider-id-select.tsx
- frontend/src/features/settings/components/connection-form-dialog.tsx
- frontend/src/features/settings/components/connections-settings.tsx
- frontend/src/features/settings/components/model-form-dialog.tsx
- frontend/src/features/settings/components/models-settings.tsx
- frontend/src/features/settings/lib/model-api.ts
- frontend/src/features/settings/lib/provider-icon-request-queue.ts

</details>



The **Provider & Model Management** system handles the lifecycle of LLM service connections and individual model configurations. It bridges the gap between raw API endpoints (OpenAI, Anthropic, etc.) and the OpenFic Agent Runtime by providing a unified interface for CRUD operations, credential encryption, and a standardized model catalog.

## ModelProviderService & Lifecycle

The management logic is centered around `ModelProviderService` (backend) and `ConnectionsSettings` (frontend). The system supports both **Built-in Providers** (hardcoded snapshots of popular services) and **Custom Providers** (OpenAI-compatible, Anthropic-compatible, etc.).

### Key Functions and Data Flow
1.  **Creation & Validation**: When a user adds a provider, the system performs a "probe" via `validate_provider` [frontend/src/features/settings/lib/model-api.ts:249-270](). This calls the backend `validate_provider` endpoint, which attempts to fetch the `/models` list from the remote URL to verify the API key and connectivity [frontend/src/features/settings/components/connection-form-dialog.tsx:172-219]().
2.  **Credential Encryption**: API keys are never stored in plain text. The `EncryptionService` [backend/tests/api/test_models.py:24-25]() uses a system-level `encryption_key` to secure sensitive headers and keys before persisting them to the database via `model_provider_repo` [backend/tests/api/test_models.py:27-33]().
3.  **URL Resolution**: The system uses `getProviderUrl` to resolve fixed endpoints for known providers (e.g., DeepSeek, OpenRouter) while allowing manual overrides for custom compatible types [frontend/src/features/settings/components/connection-form-dialog.tsx:18-23]().

### Connection Management Diagram
This diagram maps the UI interaction to the underlying service and repository entities.

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["ConnectionsSettings Component"] -- "calls" --> B["validateProvider (API)"]
        A -- "submits" --> C["ConnectionFormDialog"]
    end

    subgraph "Backend API Space (FastAPI)"
        B -- "POST /api/v1/model-providers/validate" --> D["Provider Router"]
        C -- "POST /api/v1/model-providers" --> D
    end

    subgraph "Code Entity Space"
        D -- "uses" --> E["EncryptionService"]
        D -- "invokes" --> F["ModelProviderService"]
        F -- "persists" --> G["model_provider_repo"]
        G -- "writes to" --> H[("SQLite: model_providers table")]
    end

    subgraph "External"
        F -- "GET /models" --> I["Remote LLM Provider"]
    end
```
**Sources:** [frontend/src/features/settings/components/connections-settings.tsx:78-115](), [frontend/src/features/settings/components/connection-form-dialog.tsx:172-219](), [backend/tests/api/test_models.py:21-34]().

## Model Management & Task Types

Models in OpenFic are categorized by `TaskType`: `llm`, `embedding`, or `rerank` [backend/app/api/schemas/model.py:23]().

### Model Configuration Parameters
The `ModelFormDialog` [frontend/src/features/settings/components/model-form-dialog.tsx:37-58]() manages a wide array of parameters normalized across providers:
*   **LLM Params**: `temperature`, `top_p`, `top_k`, `min_p`, `top_a`, `frequency_penalty`, `presence_penalty`, and `repetition_penalty`.
*   **Context & Limits**: `context_length` and `max_tokens`.
*   **Pricing**: `input_price`, `output_price`, `cache_read_price`, and `cache_write_price` (all normalized to USD per Million Tokens) [backend/app/api/schemas/model.py:51-54]().
*   **Embedding**: `dimensions` [backend/app/api/schemas/model.py:55]().

### The Model Probe Endpoint
To ensure a model is actually functional before use in a long-running agent session, the `validate_model_connection` endpoint [backend/app/api/routers/models.py:104-126]() performs a **Non-streaming Probe**. It sends a minimal user message (`"hi"`) and expects a valid response [backend/tests/api/test_models.py:63-115]().

## Model Provider Catalog

The `ModelProviderCatalogService` provides a curated list of known models and providers, including metadata like capability tags and release dates.

### Capability Tags & Metadata
The system uses metadata to drive UI hints and agent behavior. The `getModelCapabilityKeys` function [frontend/src/components/model-capability-tags.tsx:66-84]() extracts specific traits:
*   **Modalities**: `text`, `image`, `video`, `audio`, `pdf`.
*   **Special Logic**: `reasoning` (e.g., O1/DeepSeek-R1) and `tool-call` support [frontend/src/components/model-capability-tags.tsx:7-14]().

### Catalog Matching
When a custom provider is added, `match_saved_provider` (internal logic) attempts to link it to a catalog entry to fetch icons and default pricing [frontend/src/features/settings/lib/model-api.ts:106-122](). The `ModelIdSelect` component then uses this to show rich information like "Reasoning" badges or "Tool Call" warnings [frontend/src/components/model-id-select.tsx:115-139]().

### Provider & Model Relationship Diagram
Associates UI components with the backend models and schemas.

```mermaid
graph LR
    subgraph "UI Components"
        PIS["ProviderIdSelect"]
        MIS["ModelIdSelect"]
        CT["CapabilityIcon"]
    end

    subgraph "Backend Schemas"
        MR["ModelResponse"]
        PR["ModelProviderResponse"]
    end

    subgraph "Logic Entities"
        MS["ModelService"]
        MPS["ModelProviderService"]
    end

    PIS -- "selects type" --> PR
    MIS -- "configures" --> MR
    MR -- "belongs to" --> PR
    MS -- "CRUD" --> MR
    MPS -- "CRUD" --> PR
    CT -- "visualizes" --> MR
```
**Sources:** [frontend/src/components/provider-id-select.tsx:64-94](), [frontend/src/components/model-id-select.tsx:141-162](), [backend/app/api/schemas/model.py:26-59](), [backend/app/models/services/model_service.py:27-40]().

## Settings Lock Mechanism

To prevent race conditions and configuration drift during active AI operations, the system implements an **Agent Settings Lock**.

1.  **Enforcement**: The backend router uses `require_agent_settings_unlocked(session)` [backend/app/api/routers/models.py:181]() during `create`, `update`, or `delete` operations. If an agent session is active, these requests return a 403-equivalent error.
2.  **UI Feedback**: The `ConnectionsSettings` and `ModelsSettings` components listen for the lock state. If `isAgentSettingsLocked` is true, all editing buttons are disabled, and an `AgentSettingsLockNotice` is displayed [frontend/src/features/settings/components/connections-settings.tsx:176-198](), [frontend/src/features/settings/components/models-settings.tsx:54-76]().

| Feature | Locked Behavior |
| :--- | :--- |
| **Provider CRUD** | Disabled in UI; Blocked by backend `require_agent_settings_unlocked` |
| **Model CRUD** | Disabled in UI; Blocked by backend `require_agent_settings_unlocked` |
| **Validation** | Allowed (read-only probe) |
| **Default Model Switch** | Blocked |

**Sources:** [backend/app/api/routers/models.py:181](), [frontend/src/features/settings/components/connections-settings.tsx:50-55](), [frontend/src/features/settings/components/models-settings.tsx:71-76]().

---

# Page: Retrieval-Augmented Generation (RAG)

# Retrieval-Augmented Generation (RAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/tools/impls/chapter/diff_preview.py
- backend/app/agent_runtime/tools/impls/chapter/edit_chapter.py
- backend/app/agent_runtime/tools/impls/note/edit_note.py
- backend/app/api/routers/model_providers.py
- backend/app/api/routers/retrieval_index.py
- backend/app/retrieval/chapter_index.py
- backend/app/skills/loader.py
- backend/app/storage/repos/chapter_repo.py
- backend/app/storage/repos/retrieval_chapter_index_state_repo.py
- backend/app/storage/repos/retrieval_index_repo.py
- backend/tests/agent_runtime/tools/test_chapter_tools.py
- backend/tests/agent_runtime/tools/test_note_tools.py
- backend/tests/agent_runtime/tools/test_skill_tools.py
- frontend/src/features/world-info/components/entry-editor.tsx

</details>



The Retrieval-Augmented Generation (RAG) system in OpenFic provides the AI agents with the ability to perform semantic and full-text searches over extensive project data. This system bridges the gap between the LLM's static training data and the dynamic, evolving content of a creative writing project, such as thousands of chapters and complex world-building notes.

## System Overview

The RAG architecture is divided into an **Indexing Engine** (responsible for data ingestion and vectorization) and a **Retrieval Service** (responsible for querying and ranking). It primarily targets `Chapter` entities and `WorldInfo` (notes/characters), allowing the agent to "remember" details from early in a story without exhausting the LLM's context window.

### High-Level Architecture

The following diagram illustrates the flow from raw content in the SQLite database to the vector space in LanceDB, and finally to the Agent via tools.

**Diagram: RAG Data Flow**
```mermaid
graph TD
    subgraph "Relational Space (SQLite)"
        DB_Chapter["Chapter Table"]
        DB_State["RetrievalChapterIndexState"]
    end

    subgraph "Indexing Pipeline"
        Chunker["RecursiveCharacterChunker"]
        Embedder["Embedding Model (LLM Provider)"]
        LanceDB[("LanceDB Vector Store")]
    end

    subgraph "Agent Runtime"
        SearchTool["SearchChaptersTool"]
        RetService["OpenFicRetrievalService"]
    end

    DB_Chapter -->|Fetch Content| Chunker
    Chunker -->|Text Chunks| Embedder
    Embedder -->|Vectors| LanceDB
    DB_State -->|Track Freshness| Chunker

    SearchTool -->|Query| RetService
    RetService -->|Hybrid Search| LanceDB
    LanceDB -->|Top K Results| SearchTool
```
**Sources:** [backend/app/retrieval/chapter_index.py:18-41](), [backend/app/retrieval/service.py:1-20]()

---

## Indexing Engine & Lifecycle

The indexing process is managed as an asynchronous background task. It monitors the state of chapters and triggers updates when content changes.

*   **Chunking Strategy**: Uses `RecursiveCharacterChunker` to split long chapters into manageable pieces while maintaining semantic coherence [backend/app/retrieval/internal/indexing/chunking.py]().
*   **Vector Storage**: Powered by **LanceDB**, utilizing `IvfHnswSq` indexes for efficient vector similarity searches and `ngram` FTS for Chinese full-text search [backend/app/retrieval/chapter_index.py:75-88]().
*   **Freshness Tracking**: The `RetrievalChapterIndexState` table tracks whether an index is `ready`, `stale`, or `needs_rebuild` [backend/app/retrieval/chapter_index.py:43-49]().

For technical details on the indexing pipeline and concurrency locks, see **[LanceDB Retrieval Engine & Indexing (#5.1)]**.

**Sources:** [backend/app/storage/models/retrieval_chapter_index_state.py:1-20](), [backend/app/retrieval/chapter_index.py:75-88]()

---

## Retrieval Service & Agent Integration

The `OpenFicRetrievalService` provides a unified interface for the AI Agent to interact with the indexed data.

*   **Hybrid Search**: Combines vector similarity (semantic) with BM25 (keyword) results to ensure high recall for specific names and broad concepts [backend/app/retrieval/service.py]().
*   **Agent Tools**: The `SearchChaptersTool` allows the ReAct agent to programmatically search the project history during its planning or writing phases [backend/app/api/routers/retrieval_index.py:68-85]().
*   **Reranking**: Supports an optional reranking step using a dedicated cross-encoder model to improve the precision of the final results [backend/app/retrieval/chapter_index.py:58-59]().

For details on search parameters, reranking, and tool integration, see **[Retrieval Service & Search Tools (#5.2)]**.

**Sources:** [backend/app/retrieval/service.py:18-30](), [backend/app/api/routers/retrieval_index.py:68-85]()

---

## Natural Language to Code Mapping

The following diagram maps the conceptual "Search" actions in the UI/Agent to the specific code entities that handle them.

**Diagram: Search Execution Path**
```mermaid
sequenceDiagram
    participant Agent as "Agent (LangGraph)"
    participant Tool as "SearchChaptersTool"
    participant Svc as "OpenFicRetrievalService"
    participant Engine as "LanceDBRetrievalEngine"

    Agent->>Tool: ainvoke({"query": "Who is the antagonist?"})
    Tool->>Svc: search_chapters(project_id, query)
    Svc->>Engine: vector_search(query_vector)
    Svc->>Engine: fts_search(query_text)
    Engine-->>Svc: merge_results()
    Svc-->>Tool: list[SearchResult]
    Tool-->>Agent: JSON formatted snippets
```
**Sources:** [backend/app/retrieval/service.py:1-50](), [backend/app/agent_runtime/tools/impls/chapter/read_chapter.py:68]()

### Key Data Structures

| Code Entity | Description | File Path |
| :--- | :--- | :--- |
| `RetrievalIndexContract` | Defines chunk size, overlap, and the embedding model used. | [backend/app/retrieval/types.py]() |
| `RetrievalChapterIndexState` | ORM model tracking the sync status of each chapter. | [backend/app/storage/models/retrieval_chapter_index_state.py]() |
| `IndexSettingsConfig` | Snapshot of global RAG settings (mode, auto-strategy). | [backend/app/retrieval/chapter_index.py:161-173]() |
| `ChapterIndexSource` | Lightweight view of chapter content for indexing. | [backend/app/storage/repos/chapter_repo.py:19-25]() |

**Sources:** [backend/app/retrieval/types.py:28-29](), [backend/app/retrieval/chapter_index.py:161-173](), [backend/app/storage/repos/chapter_repo.py:19-25]()

---

# Page: LanceDB Retrieval Engine & Indexing

# LanceDB Retrieval Engine & Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/background.py
- backend/app/api/routers/health.py
- backend/app/api/routers/model_providers.py
- backend/app/api/routers/retrieval_index.py
- backend/app/background/jobs/definitions/session_title.py
- backend/app/background/jobs/repos.py
- backend/app/background/jobs/service.py
- backend/app/background/runtime/supervisor.py
- backend/app/background/runtime/worker.py
- backend/app/cli.py
- backend/app/retrieval/chapter_index.py
- backend/app/retrieval/engine.py
- backend/app/skills/loader.py
- backend/app/storage/repos/chapter_repo.py
- backend/app/storage/repos/retrieval_chapter_index_state_repo.py
- backend/app/storage/repos/retrieval_index_repo.py
- backend/justfile
- backend/tests/agent_runtime/tools/test_skill_tools.py
- backend/tests/api/test_health.py
- backend/tests/api/test_retrieval_index.py
- backend/tests/background/test_background_jobs.py
- backend/tests/background/test_retrieval_chapter_index_batch.py
- backend/tests/background/test_supervisor_socket_bridge.py
- backend/tests/retrieval/test_service.py
- backend/tests/test_cli.py
- frontend/src/features/settings/components/index-settings-global-config.tsx
- frontend/src/features/settings/components/index-settings-section-header.tsx
- frontend/src/features/settings/components/index-settings.tsx
- frontend/src/features/settings/components/project-index-list.tsx

</details>



The LanceDB Retrieval Engine serves as the core vector storage and semantic search component for OpenFic. It handles the transformation of project chapters into searchable vector embeddings, manages the lifecycle of document indices, and provides a hybrid search interface combining vector similarity with Full-Text Search (FTS).

## Engine Architecture & Pipeline

The `LanceDBRetrievalEngine` manages persistent vector indices stored in the Lance format. Each project typically maps to a specific index key (e.g., `chapters:{project_id}`) [backend/app/retrieval/chapter_index.py:121-122]().

### Chunking & Embedding Pipeline
1.  **Extraction**: The system reads chapter content and metadata via `ChapterIndexSource` [backend/app/storage/repos/chapter_repo.py:19-25]().
2.  **Chunking**: The `RecursiveCharacterChunker` splits long text into manageable segments based on `index_chunk_size` and `index_chunk_overlap` settings [backend/app/retrieval/chapter_index.py:55-56]().
3.  **Batch Processing**: Embeddings are generated in batches using the configured `default_embedding_model` [backend/app/retrieval/chapter_index.py:51]().
4.  **Indexing**: Chunks are written to LanceDB with multiple index types for optimized retrieval.

### Data Flow: Text to Vector Space
This diagram illustrates the transformation of a `Chapter` entity into searchable `IndexChunk` vectors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter.content (Markdown/Text)"]
    end

    subgraph "Code Entity Space"
        B["RecursiveCharacterChunker"]
        C["ModelFactory.create_embedding_client"]
        D["LanceDBRetrievalEngine.add_documents"]
        E[("Lance Table (.lance)")]
    end

    A -->|"split_text()"| B
    B -->|"List[str] chunks"| C
    C -->|"List[float] vectors"| D
    D -->|"write_lock & commit"| E
```
**Sources:** [backend/app/retrieval/internal/indexing/chunking.py:19-19](), [backend/app/retrieval/engine.py:10-50](), [backend/app/retrieval/chapter_index.py:202-207]()

---

## Indexing Implementation

OpenFic utilizes three distinct indexing strategies within LanceDB to ensure performance across different query types:

| Index Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Vector Index** | `IvfHnswSq` | Semantic similarity search using Euclidean or Cosine distance. |
| **Full-Text (FTS)** | `ngram` (2-gram) | Keyword matching, optimized for Chinese characters (disabling English stemming). |
| **Scalar Index** | `BTree` | Fast filtering on metadata like `project_id`, `chapter_id`, and `created_at`. |

### FTS Configuration
For Chinese text retrieval, the engine uses a specific N-gram tokenizer configuration:
- `base_tokenizer`: "ngram"
- `ngram_min_length`: 2
- `ngram_max_length`: 2
- `stem`: False (prevents destructive English-centric stemming)

**Sources:** [backend/app/retrieval/chapter_index.py:80-88](), [backend/app/retrieval/types.py:24-29]()

---

## Index Freshness & Lifecycle States

The system tracks the state of each chapter's index in the `RetrievalChapterIndexState` table [backend/app/storage/models/retrieval_chapter_index_state.py:10-20]().

### Freshness States
*   **`fresh`**: The index is up-to-date with the current chapter content and schema.
*   **`stale`**: The chapter content has changed since the last indexing [backend/app/retrieval/chapter_index.py:47]().
*   **`needs_rebuild`**: The global indexing configuration (e.g., chunk size, embedding model) or the `CURRENT_CHUNK_SCHEMA_VERSION` has changed [backend/app/retrieval/chapter_index.py:49, 77]().
*   **`indexing`**: A background job is currently processing this chapter [backend/app/retrieval/chapter_index.py:45]().

### Concurrency & Locking
The `LanceDBRetrievalEngine` implements a `write_lock` mechanism to prevent concurrent writes to the same Lance table, which is critical for maintaining data integrity during high-concurrency background batch jobs [backend/app/retrieval/engine.py:45-60]().

---

## Background Job: `retrieval_chapter_index_batch`

Indexing is performed asynchronously by the `BackgroundWorker` to avoid blocking the main API thread [backend/app/background/runtime/worker.py:12-13]().

### Job Execution Flow
1.  **Trigger**: Triggered via `enqueue_project_index_update` when settings change or user clicks "Start Indexing" [backend/app/api/routers/retrieval_index.py:87]().
2.  **Dispatch**: The `BackgroundSupervisor` routes the job to an available `BackgroundWorker` [backend/app/background/runtime/supervisor.py:53-59]().
3.  **Handler**: The `handle_retrieval_chapter_index_batch` function:
    *   Identifies `stale` or `needs_rebuild` chapters.
    *   Invokes the embedding pipeline.
    *   Updates the `RetrievalChapterIndexState` upon success [backend/app/retrieval/chapter_index.py:46-50]().

### System Interaction Diagram
This diagram shows how background jobs interact with the retrieval engine and storage layers.

```mermaid
sequenceDiagram
    participant API as "retrieval_index.py"
    participant DB as "SQLite (SQLAlchemy)"
    participant Worker as "BackgroundWorker"
    participant Engine as "LanceDBRetrievalEngine"

    API->>DB: "enqueue_project_index_update()"
    API->>Worker: "notify_job(JOB_TYPE_RETRIEVAL_CHAPTER_INDEX_BATCH)"
    Worker->>DB: "claim_job()"
    Worker->>Engine: "add_documents(chunks)"
    Engine->>Engine: "acquire write_lock"
    Engine->>DB: "Update RetrievalChapterIndexState to 'ready'"
    Engine->>Engine: "release write_lock"
    Worker->>DB: "mark_succeeded()"
```
**Sources:** [backend/app/background/runtime/worker.py:106-163](), [backend/app/api/routers/retrieval_index.py:68-94](), [backend/app/retrieval/engine.py:40-80]()

---

## Configuration Settings

Indexing behavior is governed by global settings managed via `setting_repo` [backend/app/retrieval/chapter_index.py:39]():

*   **`index_mode`**: Controls scope (`off`, `all`, or `selected` projects) [backend/app/retrieval/chapter_index.py:61-63]().
*   **`index_auto_strategy`**: Determines if indexing triggers immediately on save or is deferred (`immediate`, `agent_decided`, `off`) [backend/app/retrieval/chapter_index.py:64-66]().
*   **`index_chunk_size`**: Default 800 characters [backend/app/retrieval/chapter_index.py:70]().
*   **`index_chunk_overlap`**: Default 100 characters [backend/app/retrieval/chapter_index.py:71]().

**Sources:** [backend/app/retrieval/chapter_index.py:53-74](), [frontend/src/features/settings/components/index-settings.tsx:57-61]()

---

# Page: Retrieval Service & Search Tools

# Retrieval Service & Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/tools/impls/chapter/delete_chapter.py
- backend/app/agent_runtime/tools/impls/chapter/list_chapters.py
- backend/app/agent_runtime/tools/impls/chapter/move_chapter_to_volume.py
- backend/app/agent_runtime/tools/impls/chapter/read_chapter.py
- backend/app/agent_runtime/tools/impls/chapter/search_chapters.py
- backend/app/retrieval/service.py
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/tools/test_search_chapters.py

</details>



The **Retrieval Service** provides semantic and full-text search capabilities for OpenFic, primarily enabling agents to "read" and "research" project chapters. It abstracts the underlying vector database (LanceDB) and implements a hybrid search pipeline that combines vector embeddings with BM25 text matching, followed by an optional reranking stage to maximize precision.

## OpenFicRetrievalService

`OpenFicRetrievalService` is the high-level coordinator for all retrieval operations. It manages the lifecycle of indices (registration, rebuilding, deletion) and serves as the entry point for executing queries against specific project tables.

### Index Registration & Contracts
Indices are defined by a `RetrievalIndexContract` [backend/app/retrieval/types.py:28](). When an index is registered via `register_index` [backend/app/retrieval/service.py:43-50](), the service validates the contract against the available model providers and persists the configuration in the `RetrievalIndex` database model [backend/app/storage/models/retrieval_index.py]().

| Parameter | Description |
| :--- | :--- |
| `chunk_size` | The target size of text chunks (default: 1000 tokens). |
| `chunk_overlap` | Overlap between consecutive chunks (default: 200 tokens). |
| `embedding_model` | The reference ID of the model used for vectorization. |
| `distance_metric` | The metric for vector similarity (e.g., `L2`, `cosine`, `ip`). |

### Hybrid Search Pipeline
The retrieval service implements a multi-stage search flow to ensure both semantic relevance and keyword accuracy:

1.  **Vector Search**: Uses the `EmbeddingClient` [backend/app/models/clients/embedding_client.py]() to generate a query vector and searches the HNSW index.
2.  **BM25 Search**: Performs a Full-Text Search (FTS) for exact keyword matches.
3.  **Reciprocal Rank Fusion (RRF)**: Merges the results from vector and BM25 searches.
4.  **Rerank (Optional)**: If a rerank model is configured, the top candidates are re-scored using a `RerankClient` [backend/app/models/clients/rerank_client.py]() for final ordering [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:122-146]().

**Sources:** [backend/app/retrieval/service.py:39-190](), [backend/app/retrieval/types.py:23-29](), [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:45-51]()

## SearchChaptersTool Integration

The `SearchChaptersTool` [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:170]() is a built-in ReAct agent tool that allows agents to perform semantic searches across a project's chapters.

### Data Flow: Agent to Retrieval
When an agent invokes `search_chapters`, the tool performs an index freshness check before executing the query. If the index is stale, the tool may trigger a background rebuild or warn the agent based on the `force` flag [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:53-59]().

### Search Execution Logic
The tool utilizes the `OpenFicRetrievalService` to fetch the top `SEARCH_CHAPTERS_CHUNK_LIMIT` (default 5) most relevant chunks [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:46]().

**Retrieval Search Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Agent Query (Natural Language)"]
    end

    subgraph "Code Entity Space"
        SCT["SearchChaptersTool._execute()"]
        ORS["OpenFicRetrievalService.query()"]
        EC["EmbeddingClient.embed_query()"]
        RC["RerankClient.rerank()"]
        LDB["LanceDBRetrievalEngine"]
    end

    UserQuery --> SCT
    SCT --> ORS
    ORS --> EC
    EC -- "Vector" --> LDB
    ORS -- "Keyword" --> LDB
    LDB -- "Top K Candidates" --> RC
    RC -- "Scored Results" --> SCT
    SCT -- "JSON Chunks" --> UserQuery
```
**Sources:** [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:37-120](), [backend/app/retrieval/service.py:192-200]()

## Index Management & Freshness

Retrieval indices must stay synchronized with the SQLite database content. The system tracks this via the `RetrievalChapterIndexState` model [backend/app/storage/models/retrieval_chapter_index_state.py]().

### Freshness States
The `_compute_index_freshness` function [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:159]() determines the index status by comparing the `source_hash` of stored chapters against the indexed state:

*   **`INDEX_STATUS_FRESH`**: All chapters are indexed and hashes match.
*   **`INDEX_STATUS_STALE`**: Some chapters have been modified since the last index.
*   **`INDEX_STATUS_NEEDS_REBUILD`**: The embedding model or schema version has changed.
*   **`INDEX_STATUS_NO_INDEX`**: No index exists for the project.

### Retrieval Index API Endpoints
The backend provides endpoints for managing the retrieval lifecycle:
*   `GET /api/v1/retrieval/indices/{index_key}`: Returns the status and contract of an index.
*   `POST /api/v1/retrieval/indices/{index_key}/rebuild`: Triggers a full re-indexing job.
*   `DELETE /api/v1/retrieval/indices/{index_key}`: Drops the vector table and associated metadata.

**Sources:** [backend/app/agent_runtime/tools/impls/chapter/search_chapters.py:18-32](), [backend/app/retrieval/service.py:98-110](), [backend/app/retrieval/chapter_index.py:18-32]()

## Data Mapping Diagram

This diagram bridges the conceptual "Retrieval Request" to the specific code entities and database models involved.

**Retrieval Data Mapping**
```mermaid
classDiagram
    class AgentTool {
        +project_id
        +_execute(query)
    }
    class OpenFicRetrievalService {
        +query(index_key, text)
        +index_documents(documents)
    }
    class RetrievalIndex {
        +index_key: String
        +embedding_model_ref_id: String
        +status: String
    }
    class RetrievalChapterIndexState {
        +chapter_id: String
        +source_hash: String
    }
    class LanceDBRetrievalEngine {
        +table_name: String
        +search(vector)
    }

    AgentTool --> OpenFicRetrievalService : calls
    OpenFicRetrievalService --> RetrievalIndex : manages metadata
    OpenFicRetrievalService --> LanceDBRetrievalEngine : delegates search
    RetrievalIndex "1" -- "*" RetrievalChapterIndexState : tracks freshness
```
**Sources:** [backend/app/retrieval/service.py:39-42](), [backend/app/storage/models/retrieval_index.py](), [backend/app/storage/models/retrieval_chapter_index_state.py](), [backend/app/retrieval/engine.py]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/src/preload/frontend-host-preload.cts
- frontend/src/components/global-loading.css
- frontend/src/components/global-loading.tsx
- frontend/src/features/app-shell/components/app-sidebar.tsx
- frontend/src/features/app-shell/components/recent-projects-nav.css
- frontend/src/features/app-shell/components/recent-projects-nav.tsx
- frontend/src/features/app-shell/components/status-bar.css
- frontend/src/features/app-shell/components/status-bar.tsx
- frontend/src/features/assistant/lib/agent-socket.ts
- frontend/src/features/projects/components/project-card.tsx
- frontend/src/lib/desktop-appearance-bridge.ts
- frontend/src/lib/recent-projects.ts
- frontend/src/lib/runtime-config.ts
- frontend/src/lib/socket-client.ts
- frontend/src/main.tsx

</details>



The OpenFic frontend is a Single Page Application (SPA) built with **React**, **Vite**, and **TypeScript**. It serves as the primary interface for authors, providing a high-performance environment for writing, AI-assisted world-building, and project management. The application utilizes a modern stack featuring **Zustand** for lightweight state, **TanStack Query** for server-state synchronization, and **Socket.IO** for real-time agent interactions.

### Application Initialization Sequence

The frontend follows a multi-stage initialization sequence to ensure the backend and required assets are ready before the UI is rendered. This process is managed in `frontend/src/main.tsx` and visualised via the `GlobalLoading` component.

| Stage | Purpose | Entity |
| :--- | :--- | :--- |
| **Runtime Config** | Loads `runtime-config.json` to resolve the backend URL. | `loadRuntimeConfig` |
| **Health Check** | Verifies the backend API is reachable and responsive. | `checkHealth` |
| **Auth & Prefs** | Fetches authentication status and user preferences (language, theme). | `fetchAuthStatus` |
| **Settings** | Loads global application settings to configure the UI and agents. | `fetchSettings` |
| **Tiktoken** | Preloads the BPE tokenizer for local token counting. | `preloadTiktokenEncoding` |
| **Socket** | Establishes the real-time communication channel. | `connectSocket` |

**Initialization Flow**
```mermaid
graph TD
    START["Start Application"] --> CFG["loadRuntimeConfig()"]
    CFG --> HEALTH["checkHealth()"]
    HEALTH --> AUTH["fetchAuthStatus() & fetchAuthPreferences()"]
    AUTH --> SETTINGS["fetchSettings()"]
    SETTINGS --> ASSETS["preloadTiktokenEncoding()"]
    ASSETS --> SOCKET["connectSocket()"]
    SOCKET --> RENDER["Render Root & BrowserRouter"]
    
    subgraph "Error Handling"
        FAIL["InitializationError"] --> UI["GlobalLoading (Error State)"]
        UI --> RETRY["onRetry()"]
        RETRY --> START
    end
    
    style FAIL stroke-width:2px,stroke-dasharray: 5 5
```
Sources: [frontend/src/main.tsx:63-150](), [frontend/src/main.tsx:215-280](), [frontend/src/lib/runtime-config.ts:18-40](), [frontend/src/components/global-loading.tsx:19-68]()

### App Shell & Routing

The `AppLayout` provides the persistent framework for the application, including the sidebar navigation and a status bar for system health monitoring. Routing is handled by `react-router`.

*   **AppSidebar**: Manages navigation between core features (Projects, World Info, Characters, Prompt Chains, Dashboard). It includes a `RecentProjectsNav` that persists project history in local storage.
*   **StatusBar**: Displays the application version, Socket.IO connection status, and a vector indexing progress bar for RAG.
*   **Desktop Bridge**: When running within the Electron shell, the frontend communicates appearance and language changes back to the host process via `openficDesktopHost`.

**Core Routes**
| Path | Component | Description |
| :--- | :--- | :--- |
| `/` | `App` | Project selection and creation dashboard. |
| `/projects/:projectId` | `WritingPage` | The primary Tiptap-based writing environment. |
| `/world-info` | `WorldInfoPage` | Management of the World Book (RAG context). |
| `/characters` | `CharactersPage` | Character profiles and metadata management. |
| `/dashboard` | `DashboardPage` | LLM usage analytics and writing activity. |

Sources: [frontend/src/main.tsx:168-213](), [frontend/src/features/app-shell/components/app-sidebar.tsx:136-172](), [frontend/src/features/app-shell/components/status-bar.tsx:209-240](), [frontend/src/lib/desktop-appearance-bridge.ts:27-47]()

### Real-time Communication (Socket.IO)

The `socket-client.ts` manages a singleton Socket.IO instance. It handles automatic reconnection, transport upgrading (Websocket/Polling), and diagnostic reporting.

*   **State Management**: The connection status is exposed via `useSyncExternalStore` to components like the `StatusBar`.
*   **Agent Sessions**: The `subscribeAgentSessionEvents` function facilitates room-based communication for specific AI agent runs, allowing the UI to receive streaming deltas and tool execution updates.

Sources: [frontend/src/lib/socket-client.ts:166-202](), [frontend/src/lib/socket-client.ts:53-65](), [frontend/src/features/assistant/lib/agent-socket.ts:10-50]()

---

## Feature Areas

### [Writing Editor](#6.1)
The core writing interface based on **Tiptap**. It includes specialized extensions for creative writing, such as auto-indentation, punctuation conversion, and an agent-lock mechanism that prevents manual editing while an AI agent is modifying a chapter.

### [AI Assistant Sidebar](#6.2)
The interaction hub for AI agents. It handles the rendering of agent reasoning, tool approval workflows, and streaming message deltas. It supports session forking and rollback for iterative drafting.

### [World Info, Characters & Projects](#6.3)
Interfaces for managing the structured data of a story. This includes the three-panel layout for World Book entries and character profile management, including image uploads and token counting for LLM context windows.

### [Settings UI](#6.4)
A centralized dialog for application configuration, covering LLM provider credentials, model assignments for specific tasks, and agent tool permissions.

### [Dashboard & Analytics](#6.5)
Visualizes author productivity and LLM costs. Uses `@nivo` for calendar heatmaps of writing activity and line charts for token consumption over time.

### [Prompt Chains & Skills](#6.6)
An editor for advanced users to define custom AI workflows (Prompt Chains) and reusable capabilities (Skills) that can be injected into agent contexts.

---

# Page: Writing Editor

# Writing Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/settings.py
- backend/app/api/schemas/setting.py
- backend/tests/api/test_settings.py
- frontend/src/components/editor-clipboard.ts
- frontend/src/components/index.ts
- frontend/src/components/markdown-editor-config.ts
- frontend/src/components/markdown-editor.tsx
- frontend/src/components/panel-layout-loading.tsx
- frontend/src/features/assistant/components/agent/agent-mention-suggestions.tsx
- frontend/src/features/assistant/components/agent/mention-chip.tsx
- frontend/src/features/characters/components/character-editor.tsx
- frontend/src/features/prompt-chains/pages/prompt-chains-page.tsx
- frontend/src/features/settings/components/editor-settings.tsx
- frontend/src/features/settings/lib/settings-api.ts
- frontend/src/features/settings/lib/settings.types.ts
- frontend/src/features/writing/components/chapter-editor.tsx
- frontend/src/features/writing/components/editor-tabs.tsx
- frontend/src/features/writing/components/note-editor.tsx
- frontend/src/features/writing/components/note-tree-item.tsx
- frontend/src/features/writing/hooks/use-writing-editor-entity.ts
- frontend/src/features/writing/hooks/use-writing-working-copy.ts
- frontend/src/features/writing/lib/editor-config.ts
- frontend/src/features/writing/lib/tab.types.ts
- frontend/src/features/writing/lib/writing-working-copy.ts
- frontend/src/features/writing/store/use-tabs-store.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/styles/overrides/tiptap.css

</details>



The **Writing Editor** is a sophisticated, Tiptap-based text editing environment specifically optimized for long-form fiction and AI-assisted creative writing. It provides a distraction-free "plain-text" experience while supporting advanced features like automatic punctuation conversion, paragraph auto-indentation, and a robust "Working Copy" system for local persistence.

## Editor Architecture

The editor is implemented primarily in `ChapterEditorContent` [frontend/src/features/writing/components/chapter-editor.tsx:92-106](), which manages the lifecycle of the Tiptap instance, local state synchronization, and UI interactions like search-and-replace.

### Code Entity Space to System Mapping

The following diagram maps high-level editor features to their underlying implementation classes and functions.

**Editor System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Editor UI"]
        B["Auto Formatting"]
        C["Draft Persistence"]
        D["AI Protection"]
    end

    subgraph "Code Entity Space"
        A --> E["ChapterEditorContent"]
        A --> F["EditorToolbar"]
        B --> G["createEditorExtensions"]
        B --> H["paragraphAutoIndent"]
        B --> I["autoConvertPunctuation"]
        C --> J["useWritingWorkingCopy"]
        C --> K["useAutoSave"]
        D --> L["isAgentLocked"]
    end

    E -- "uses" --> G
    E -- "manages" --> J
    G -- "includes" --> H
    G -- "includes" --> I
    J -- "handles" --> K
```
**Sources:** [frontend/src/features/writing/components/chapter-editor.tsx:92-150](), [frontend/src/features/writing/lib/editor-config.ts:158-212](), [frontend/src/features/writing/hooks/use-writing-working-copy.ts:1-41]()

## Tiptap Extensions & Formatting

OpenFic uses a customized Tiptap configuration defined in `createEditorExtensions` [frontend/src/features/writing/lib/editor-config.ts:326-360](). Unlike standard rich-text editors, it defaults to a plain-text workflow with smart automation.

### Smart Formatting Features
1.  **Paragraph Auto-Indent**: Automatically inserts two full-width spaces (`\u3000\u3000`) at the start of a new paragraph if the previous paragraph was indented [frontend/src/features/writing/lib/editor-config.ts:158-183]().
2.  **Auto-Convert Punctuation**: Transforms half-width English punctuation (e.g., `, . ? !`) into full-width Chinese equivalents (e.g., `， 。 ？ ！`) in real-time [frontend/src/features/writing/lib/editor-config.ts:185-212]().
3.  **Auto-Pair Symbols**: Automatically inserts closing brackets or quotes (e.g., `「」`, `（）`, `“”`) when the opening symbol is typed [frontend/src/features/writing/lib/editor-config.ts:214-257]().
4.  **Plain-Text Mode**: The editor serializes content to standard newlines using `htmlToNewlines` and `newlinesToHtml` to ensure compatibility with LLM context windows [frontend/src/features/writing/components/chapter-editor.tsx:28-28]().

**Sources:** [frontend/src/features/writing/lib/editor-config.ts:25-56](), [frontend/src/features/writing/lib/editor-config.ts:111-136]()

## State Management & Working Copy

To prevent data loss, the editor implements a "Working Copy" (Draft) system. This allows users to continue writing even if the network is unstable or the backend is unreachable.

### Data Flow: Local vs. Remote
The editor tracks three states of a document:
*   **Remote Entity**: The version currently saved in the SQLite database.
*   **Working Copy (`WritingDraft`)**: The version stored in the browser's local storage via `useWritingWorkingCopy` [frontend/src/features/writing/hooks/use-writing-working-copy.ts:38-41]().
*   **Editor State**: The volatile state inside the Tiptap instance.

**Data Synchronization Flow**
```mermaid
sequenceDiagram
    participant User
    participant Editor as Tiptap Editor
    participant WC as WritingWorkingCopy (Local)
    participant API as FastAPI Backend

    User->>Editor: Type text
    Editor->>WC: persistWorkingCopy (Debounced)
    Note over WC: Stores title/content/timestamp
    
    loop Auto-Save Loop
        WC->>API: useAutoSave (Every 30s or Manual)
        API-->>WC: Save Success (Update baseUpdatedAt)
        WC->>WC: clearWorkingCopy (If remote is newer)
    end
```
**Sources:** [frontend/src/features/writing/components/chapter-editor.tsx:31-48](), [frontend/src/features/writing/hooks/use-auto-save.ts:1-31]()

## Search and Replace

The editor includes a specialized `FindReplacePanel` [frontend/src/features/writing/components/find-replace-panel.tsx:49-49](). This is powered by a custom Tiptap extension `SearchAndReplace` [frontend/src/features/writing/lib/search-and-replace.ts:21-21]().

*   **Highlighting**: Uses ProseMirror decorations to highlight all matches in the document [frontend/src/styles/overrides/tiptap.css:151-159]().
*   **Navigation**: Supports "Find Next" and "Find Previous" by scrolling the editor to the decoration position.
*   **Batch Operations**: Supports "Replace All" across the entire chapter content.

**Sources:** [frontend/src/features/writing/components/chapter-editor.tsx:149-149](), [frontend/src/styles/overrides/tiptap.css:151-159]()

## Agent Lock Mechanism

To ensure data integrity during AI operations, the editor implements an **Agent Lock**. When an AI agent is actively writing to a chapter or performing a complex task, the editor UI is disabled.

*   **Trigger**: The backend `has_active_agent_sessions` check [backend/app/api/routers/settings.py:126-136]().
*   **Frontend Enforcement**: The `isAgentLocked` prop is passed to `ChapterEditorContent` [frontend/src/features/writing/components/chapter-editor.tsx:102-102]().
*   **UI Behavior**: When locked, the editor becomes read-only, and a throttled toast notification informs the user if they attempt to type [frontend/src/features/writing/components/chapter-editor.tsx:158-161]().

**Sources:** [backend/app/api/routers/settings.py:126-136](), [frontend/src/features/writing/components/chapter-editor.tsx:102-102]()

## Tab and Note Management

The writing workspace is managed by `useTabsStore` [frontend/src/features/writing/store/use-tabs-store.ts](), which handles:
*   **Multi-tab Editing**: Switching between different chapters and world info entries.
*   **Note Editor**: A separate instance of the editor used for project-specific notes, often utilizing Markdown extensions `createMarkdownEditorExtensions` [frontend/src/components/markdown-editor-config.ts:111-137]().
*   **Dirty State Tracking**: Tabs display an unsaved indicator based on `isChapterEditorDraftDirty` [frontend/src/features/writing/lib/chapter-editor-draft.ts:21]().

**Sources:** [frontend/src/features/writing/store/use-tabs-store.ts:1-48](), [frontend/src/features/writing/components/chapter-editor.tsx:114-114](), [frontend/src/components/markdown-editor-config.ts:111-137]()

---

# Page: AI Assistant Sidebar

# AI Assistant Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/parts/history.py
- backend/app/agent_runtime/graph/state.py
- frontend/e2e/question-panel-collapse.spec.ts
- frontend/src/features/app-shell/components/app-layout.css
- frontend/src/features/app-shell/components/app-layout.tsx
- frontend/src/features/app-shell/components/app-shell-context.tsx
- frontend/src/features/app-shell/components/assistant-sidebar-host-state.ts
- frontend/src/features/app-shell/components/assistant-sidebar-host.tsx
- frontend/src/features/app-shell/components/assistant-sidebar-position.ts
- frontend/src/features/app-shell/index.ts
- frontend/src/features/assistant/components/agent/agent-composer-editor.tsx
- frontend/src/features/assistant/components/agent/agent-input.tsx
- frontend/src/features/assistant/components/agent/agent-markdown-content.tsx
- frontend/src/features/assistant/components/agent/agent-message-blocks.css
- frontend/src/features/assistant/components/agent/agent-messages-scroll.ts
- frontend/src/features/assistant/components/agent/agent-messages.tsx
- frontend/src/features/assistant/components/agent/agent-running-status.ts
- frontend/src/features/assistant/components/agent/agent-special-panels.tsx
- frontend/src/features/assistant/components/agent/agent-status-message.tsx
- frontend/src/features/assistant/components/agent/display/agent-message-blocks.ts
- frontend/src/features/assistant/components/agent/display/agent-message-display-items.ts
- frontend/src/features/assistant/components/agent/message-blocks/blocks/exploration/exploration-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/blocks/reasoning/agent-thinking-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/messages/special/agent-output-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/messages/special/clarification-question-flow.tsx
- frontend/src/features/assistant/components/agent/message-blocks/messages/user/user-request-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/panels/special-panel-shell.tsx
- frontend/src/features/assistant/components/agent/message-blocks/shared/message-shell.tsx
- frontend/src/features/assistant/components/agent/message-blocks/tools/shared/tool-message-utils.ts
- frontend/src/features/assistant/components/agent/virtualized-message-content.css
- frontend/src/features/assistant/components/agent/virtualized-message-content.tsx
- frontend/src/features/assistant/components/assistant-sidebar.css
- frontend/src/features/assistant/components/assistant-sidebar.tsx
- frontend/src/features/assistant/components/tasks/all-tasks-page.tsx
- frontend/src/features/assistant/components/tasks/recent-tasks-card.tsx
- frontend/src/features/assistant/components/tasks/task-list.tsx
- frontend/src/features/assistant/components/tasks/task-rename-input.tsx
- frontend/src/features/assistant/hooks/use-agent-input-history.ts
- frontend/src/features/assistant/hooks/use-subagent-session.ts
- frontend/src/features/assistant/hooks/use-tasks.ts
- frontend/src/features/assistant/lib/agent-input-history-state.ts
- frontend/src/features/assistant/lib/agent-transcript-state.ts
- frontend/src/features/projects/hooks/use-projects.ts
- frontend/src/lib/local-db.ts

</details>



The AI Assistant Sidebar is the primary interface for interacting with the LangGraph-based agentic system. It facilitates real-time streaming, multi-agent orchestration, human-in-the-loop tool approvals, and context management. The component is built around a session stack that allows users to drill down into subagent executions while maintaining the state of the primary conversation.

## Component Architecture

The sidebar is anchored by the `AssistantSidebar` component [frontend/src/features/assistant/components/assistant-sidebar.tsx:83-90](), which manages the global state of the AI interaction, including token usage tracking, reasoning effort selection, and the session stack.

### Session Stack Management
OpenFic supports nested agent executions. The `AssistantSidebar` uses a conversation stack to manage navigation between the primary agent and subagents:
*   **Primary Conversation**: The top-level interaction initiated by the user.
*   **Subagent Drill-down**: When a subagent is dispatched, a new session is pushed onto the stack via `openSubagentConversation` [frontend/src/features/assistant/lib/assistant-conversation-state.ts:87-92]().
*   **Breadcrumb Navigation**: Users can return to parent sessions using the `returnToPrimaryConversation` utility [frontend/src/features/assistant/lib/assistant-conversation-state.ts:92]().

### UI Layout & Data Flow
The sidebar follows a three-part layout:
1.  **Header**: Displays token metrics, cost estimation, and the active agent's brand icon [frontend/src/features/assistant/components/assistant-sidebar.tsx:327-375]().
2.  **Message Area (`AgentMessages`)**: A virtualized list that renders the conversation history and streaming updates.
3.  **Input Area (`AgentInput`)**: A complex composer for text, image attachments, and model selection.

Sources: [frontend/src/features/assistant/components/assistant-sidebar.tsx:1-120](), [frontend/src/features/assistant/lib/assistant-conversation-state.ts:1-92]()

## Message Virtualization & Coalescing

To handle long-running creative sessions with thousands of messages, OpenFic employs virtualization and streaming optimization.

### AgentMessages Virtualization
The `AgentMessages` component uses `react-virtuoso` to efficiently render large message histories [frontend/src/features/assistant/components/agent/agent-messages.tsx:11-16](). It categorizes messages into "Blocks" (User, Agent, or Node) to provide a structured visual flow [frontend/src/features/assistant/components/agent/agent-messages.tsx:32-37]().

### Streaming Delta Coalescing
As the backend streams partial tokens or tool arguments, the frontend uses `createStreamingDeltaCoalescer` to aggregate these updates before triggering a re-render [frontend/src/features/assistant/lib/streaming-delta-coalescer.ts:1-50](). This prevents UI stuttering during high-velocity LLM output.

### Code-to-Entity Mapping: Message Rendering
| System Concept | Frontend Code Entity |
| :--- | :--- |
| Virtualized List | `Virtuoso` [frontend/src/features/assistant/components/agent/agent-messages.tsx:212-260]() |
| Message Grouping | `buildAgentMessageBlocks` [frontend/src/features/assistant/components/agent/agent-messages.tsx:32-37]() |
| Status Timer | `AgentStatusMessage` [frontend/src/features/assistant/components/agent/agent-status-message.tsx:11-49]() |
| Markdown Parser | `AgentMarkdownContent` [frontend/src/features/assistant/components/agent/agent-markdown-content.tsx:1-20]() |

Sources: [frontend/src/features/assistant/components/agent/agent-messages.tsx:1-100](), [frontend/src/features/assistant/lib/streaming-delta-coalescer.ts:1-50]()

## Human-in-the-Loop Flows

OpenFic implements two primary mechanisms for agent-human interaction: Tool Approvals and Clarification Questions.

### Tool Approval Panels
When an agent attempts a tool execution that requires permission (e.g., `write_chapter`), the runtime interrupts and sends a `tool_approval` event.
*   **UI Representation**: Rendered via `SpecialPanelShell` with `kind="approval"` [frontend/src/features/assistant/components/agent/message-blocks/panels/special-panel-shell.tsx:17-28]().
*   **Bypass Logic**: Users can toggle "Auto-approve" via `toolApprovalBypassEnabled` in the `AgentInput` [frontend/src/features/assistant/components/agent/agent-input.tsx:92-94]().

### Clarification Question Flow
Agents can request missing information using the `ask_user` tool.
*   **ClarificationPanel**: Displays structured questions and options provided by the agent [frontend/src/features/assistant/components/agent/message-blocks/messages/special/clarification-question-flow.tsx:1-50]().
*   **Answer Submission**: Once the user provides an answer, the runtime resumes the node execution.

### Rollback and Forking
The sidebar supports "Time Travel" debugging:
*   **Rollback**: Users can revert the session to a specific `revisionId` [frontend/src/features/assistant/components/agent/agent-messages.tsx:100-105]().
*   **Fork**: Creates a new branch of the conversation from a previous state, preventing the destruction of the original path [frontend/src/features/assistant/components/agent/agent-messages.tsx:101-106]().

Sources: [frontend/src/features/assistant/components/agent/message-blocks/panels/special-panel-shell.tsx:1-91](), [frontend/src/features/assistant/components/agent/agent-messages.tsx:93-113]()

## Agent Input Composer

The `AgentInput` component is a specialized editor designed for complex prompting.

### Key Features
*   **Composer Editor**: A Tiptap-based editor supporting `@` mentions for chapters and characters [frontend/src/features/assistant/components/agent/agent-composer-editor.tsx:1-50]().
*   **Image Attachments**: Supports drag-and-drop for vision-capable models, validated by `validateAgentImageFiles` [frontend/src/features/assistant/lib/agent-image-attachments.ts:1-40]().
*   **Reasoning Effort**: A selector for models supporting variable reasoning depths (e.g., OpenAI o1), mapped to `ReasoningEffort` [frontend/src/features/assistant/components/agent/agent-input.tsx:151-158]().
*   **Input History**: Persists previous prompts in IndexedDB via `useAgentInputHistory` [frontend/src/features/assistant/hooks/use-agent-input-history.ts:1-30]().

### Input State Machine
```mermaid
graph TD
    subgraph "AgentInput State [agent-input-state.ts]"
        Idle["Idle / Ready"]
        Dragging["Dragging Images"]
        Sending["Sending (isSending=true)"]
        Locked["Locked (hasPendingMessage=true)"]
    end

    Idle -->|onDragEnter| Dragging
    Dragging -->|onDrop| Idle
    Idle -->|onSend| Sending
    Sending -->|Agent Event: Interrupt| Locked
    Locked -->|onCancelPendingMessage| Idle
    Sending -->|Agent Event: Complete| Idle
```
Sources: [frontend/src/features/assistant/components/agent/agent-input.tsx:68-158](), [frontend/src/features/assistant/components/agent/agent-input-state.ts:1-47]()

## Context & Metrics

The sidebar provides transparency into how the AI uses the project context.

### Context Usage Display
The `AssistantSidebar` calculates context saturation based on `TokenUsageState` [frontend/src/lib/agent.types:41-42]().
*   **Input Tokens**: Total tokens sent in the current request.
*   **Cache Tokens**: Tokens retrieved from the provider's prompt cache (e.g., Anthropic Prompt Caching).
*   **Context Length**: The maximum window allowed by the selected model (e.g., 128k).

### Subagent Monitoring
The `ActiveSubagentList` component renders real-time status for background agents [frontend/src/features/assistant/components/agent/active-subagent-list.tsx:1-30](). It uses Socket.IO events (`subagent_status`) to update the "Active Subagents" panel without interrupting the main chat flow.

### Code-to-Entity Mapping: State Management
| Logic Area | Code Entity |
| :--- | :--- |
| Subagent Socket | `joinSubagentStatusStream` [frontend/src/features/assistant/lib/subagent-socket.ts:1-20]() |
| Task History | `useTasks` [frontend/src/features/assistant/hooks/use-tasks.ts:1-15]() |
| Token Formatting | `formatTokenCount` [frontend/src/features/assistant/components/assistant-sidebar.tsx:181-185]() |
| History Storage | `agentInputHistories` [frontend/src/lib/local-db.ts:166-168]() |

Sources: [frontend/src/features/assistant/components/assistant-sidebar.tsx:129-205](), [frontend/src/lib/agent.types:1-50]()

---

# Page: World Info, Characters & Projects

# World Info, Characters & Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/characters.py
- backend/app/api/routers/import_router.py
- backend/app/api/routers/projects.py
- backend/app/api/routers/world_info_entries.py
- backend/app/api/schemas/character.py
- backend/app/api/schemas/import_schema.py
- backend/app/api/schemas/world_info.py
- backend/app/core/pinyin.py
- backend/app/core/resources/tiktoken/cl100k_base.tiktoken
- backend/app/core/resources/tiktoken/o200k_base.tiktoken
- backend/app/core/txt_parser.py
- backend/app/core/utils/tiktoken.py
- backend/app/storage/database.py
- backend/app/storage/repos/character_repo.py
- backend/app/storage/repos/project_repo.py
- backend/app/storage/repos/world_info_entry_repo.py
- backend/app/storage/services/character_service.py
- backend/app/storage/services/import_service.py
- backend/app/storage/services/project_service.py
- backend/app/storage/services/world_info_entry_service.py
- backend/tests/api/test_characters.py
- backend/tests/api/test_import.py
- backend/tests/api/test_projects.py
- backend/tests/api/test_world_info_entries.py
- backend/tests/core/test_tiktoken.py
- backend/tests/storage/test_world_info_entry_service.py
- frontend/src/components/context-menu.tsx
- frontend/src/features/assistant/lib/agent-socket-events.ts
- frontend/src/features/characters/pages/characters-page.css
- frontend/src/features/characters/pages/characters-page.tsx
- frontend/src/features/projects/components/import-dialog.css
- frontend/src/features/projects/components/import-dialog.tsx
- frontend/src/features/projects/lib/import-api.ts
- frontend/src/features/projects/pages/projects-page.tsx
- frontend/src/features/settings/lib/provider-icon-url.ts
- frontend/src/features/settings/lib/provider-icons.tsx
- frontend/src/features/world-info/components/entry-list-drag.ts
- frontend/src/features/world-info/components/entry-list-item.tsx
- frontend/src/features/world-info/components/entry-list.tsx
- frontend/src/features/world-info/pages/world-info-entry-cache.ts
- frontend/src/features/world-info/pages/world-info-page.css
- frontend/src/features/world-info/pages/world-info-page.tsx
- frontend/src/features/writing/pages/writing-page.tsx
- frontend/src/lib/character.types.ts
- frontend/src/lib/clipboard.ts

</details>



This section documents the management of narrative assets within OpenFic, including the World Info (World Book), Character management, and Project infrastructure. These features utilize a consistent three-panel layout and real-time synchronization via Socket.IO.

## Three-Panel Layout & UI Architecture

The World Info and Character pages share a common UI pattern implemented using `react-resizable-panels`. This layout provides a navigation sidebar, a central editor, and a right-hand utility panel (often hosting the AI Assistant).

### Layout Components
- **Navigation Panel**: Displays a list of entries (Characters or World Info) for the selected project.
- **Editor Panel**: The primary workspace for editing content.
- **Utility Panel**: Hosted via `AssistantSidebarHost`, providing real-time AI collaboration [frontend/src/features/world-info/pages/world-info-page.tsx:20-21]().

Persistence of panel sizes is handled by `usePersistedPanelLayout`, ensuring user preferences for workspace distribution are saved across sessions [frontend/src/features/world-info/pages/world-info-page.tsx:92]().

### UI State Flow
```mermaid
graph TD
    subgraph "Frontend Components"
        A["WorldInfoPage / CharactersPage"] --> B["EntryList"]
        A --> C["EntryEditor / CharacterEditor"]
        A --> D["AssistantSidebarHost"]
    end

    subgraph "State Management"
        B -->|"setCurrentEntry"| E["Zustand Store (useWorldInfoStore)"]
        E -->|"Selects Data"| C
    end

    subgraph "Persistence"
        E -->|"Last Selected ID"| F["IndexedDB (local-db)"]
    end
```
**Sources:** [frontend/src/features/world-info/pages/world-info-page.tsx:71-106](), [frontend/src/features/characters/pages/characters-page.tsx:65-87](), [frontend/src/features/writing/pages/writing-page.tsx:37-57]().

---

## World Info (World Book)

The World Info system allows authors to define setting details, lore, and rules. It supports high-volume entry management with optimized caching and drag-and-drop reordering.

### Entry Cache & Reordering
To maintain UI performance when handling hundreds of lore entries, OpenFic employs an optimistic UI update strategy:
1. **Local Cache Update**: Functions like `mergeWorldInfoEntryOrder` and `updateWorldInfoEntryBrief` modify the `TanStack Query` cache immediately [frontend/src/features/world-info/pages/world-info-entry-cache.ts:1-44]().
2. **Background Sync**: The `moveWorldInfoEntry` API call is dispatched to persist the new `order` values in the SQLite database [frontend/src/features/world-info/pages/world-info-page.tsx:31]().

### SillyTavern Import
OpenFic supports importing World Books from SillyTavern format. The `parse_sillytavern_worldbook` service decodes the JSON, extracts UIDs, comments (used as entry names), and content, then normalizes them into OpenFic's schema [backend/app/storage/services/world_info_entry_service.py:129-182]().

**Sources:** [backend/app/storage/services/world_info_entry_service.py:185-238](), [frontend/src/features/world-info/pages/world-info-page.tsx:24-34]().

---

## Character Management

The Characters page facilitates detailed character profiling, including image uploads and automatic token counting for AI context budgeting.

### Image Uploads & Processing
Character avatars are handled via the `update_character` service. If a `cover_file` (avatar) is provided, it is saved to the storage layer, and the old file is purged to save space [backend/app/storage/services/project_service.py:147-153](). The frontend uses a custom cropper and `ProviderIcon` utilities for display [frontend/src/features/characters/pages/characters-page.tsx:272-279]().

### Token Counting
Accurate token counting is critical for fitting character descriptions into LLM context windows.
- **Frontend**: Uses `countTokens` from `tiktoken-utils` for real-time feedback [frontend/src/features/characters/pages/characters-page.tsx:50]().
- **Backend**: The `_calculate_token_count` function uses the `cl100k_base` encoding (via `tiktoken`) to persist the count in the database [backend/app/storage/services/world_info_entry_service.py:86-91]().

**Sources:** [backend/app/storage/services/character_service.py:1-50](), [frontend/src/features/characters/pages/characters-page.tsx:44-55]().

---

## Project Import (TXT Parser)

OpenFic includes a sophisticated TXT import pipeline that converts plain text files into structured projects with volumes and chapters.

### Import Pipeline
1. **Preview**: `previewTxtFile` calls the `/import/preview` endpoint to detect encoding and identify potential chapter splits [frontend/src/features/projects/lib/import-api.ts:44-55]().
2. **Streamed Confirmation**: `confirmImportStream` uses Server-Sent Events (SSE) to provide real-time progress updates during the chapter creation and database insertion phase [frontend/src/features/projects/lib/import-api.ts:129-206]().

### Database Integration
The `create_project` service initializes a project with a default volume and handles cover image persistence [backend/app/storage/services/project_service.py:30-58]().

**Sources:** [frontend/src/features/projects/lib/import-api.ts:8-36](), [backend/app/storage/services/project_service.py:159-183]().

---

## Real-time Refresh Pipeline

To ensure the UI stays in sync when an AI Agent modifies the world or characters (e.g., via `world_write` tool), OpenFic uses a Socket.IO event pipeline.

### Agent Socket Events
The backend emits specific refresh events when data is modified by an agent:
- `agent:world_entry_refresh`: Triggers a refetch of world info entries [frontend/src/features/assistant/lib/agent-socket-events.ts:22]().
- `agent:character_refresh`: Triggers a refetch of character data [frontend/src/features/assistant/lib/agent-socket-events.ts:23]().
- `agent:chapter_refresh`: Forces the editor to reload the current chapter [frontend/src/features/assistant/lib/agent-socket-events.ts:20]().

### Event Handling Logic
The `toAgentEvent` function translates raw Socket.IO payloads into structured `AgentEvent` objects that the frontend stores can react to [frontend/src/features/assistant/lib/agent-socket-events.ts:70-89]().

### Data Synchronization Flow
```mermaid
sequenceDiagram
    participant A as Agent (LangGraph)
    participant B as Backend (FastAPI/Socket.IO)
    participant C as Frontend (React Store)
    participant D as UI (Editor/List)

    A->>B: Execute world_write tool
    B->>B: Update SQLite Database
    B-->>C: Emit "agent:world_entry_refresh"
    C->>B: fetchWorldInfoEntries (TanStack Query)
    B-->>C: Return updated entries
    C->>D: Trigger Re-render (Zustand)
```
**Sources:** [frontend/src/features/assistant/lib/agent-socket-events.ts:6-29](), [frontend/src/features/assistant/lib/agent-socket-events.ts:165-190]().

---

## Database Concurrency & Maintenance

OpenFic uses SQLite in WAL (Write-Ahead Logging) mode to support concurrent read/write operations, which is essential when the AI Agent is writing lore while the user is reading.

### Optimization & Cleanup
- **WAL Mode**: Set via `PRAGMA journal_mode=WAL` during connection [backend/app/storage/database.py:29]().
- **Vacuuming**: The `vacuum_database_if_needed` function reclaims disk space if the database's freelist exceeds 64MB [backend/app/storage/database.py:93-123]().
- **Pinyin Search**: Custom SQLite functions `pinyin_full` and `pinyin_initials` are registered to support localized search across projects and characters [backend/app/storage/database.py:33-34]().

**Sources:** [backend/app/storage/database.py:26-37](), [backend/app/storage/database.py:73-78]().

---

# Page: Settings UI

# Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/build_context.py
- backend/app/agent_runtime/context/parts/rules.py
- backend/app/agent_runtime/context/parts/skills.py
- backend/app/agent_runtime/tools/impls/skill/skill.py
- backend/app/api/routers/agent_rules.py
- backend/app/api/routers/skills.py
- backend/app/api/schemas/agent_rule.py
- backend/app/storage/migrations/versions/1016_add_scope_to_agent_rules.py
- backend/app/storage/models/agent_rule.py
- backend/app/storage/repos/agent_rule_repo.py
- backend/app/storage/repos/skill_repo.py
- backend/app/storage/services/agent_rule_service.py
- backend/app/storage/services/skill_service.py
- backend/tests/agent_runtime/context/parts/test_rules.py
- backend/tests/agent_runtime/context/parts/test_skills.py
- backend/tests/api/test_agent_rules.py
- backend/tests/api/test_skills.py
- frontend/.oxfmtrc.json
- frontend/src/components/select.tsx
- frontend/src/features/settings/components/general-settings.tsx
- frontend/src/features/settings/components/import-skill-dialog.tsx
- frontend/src/features/settings/components/rules-settings.tsx
- frontend/src/features/settings/components/settings-content.tsx
- frontend/src/features/settings/components/settings-dialog.tsx
- frontend/src/features/settings/components/skills-settings.css
- frontend/src/features/settings/components/skills-settings.tsx
- frontend/src/features/settings/lib/settings-categories.tsx
- frontend/src/features/settings/lib/settings-route.ts
- frontend/src/lib/font-utils.ts

</details>



The **Settings UI** in OpenFic provides a centralized interface for configuring application behavior, AI model connections, agent capabilities, and environment-wide rules. It is implemented as a multi-category dialog utilizing a sidebar-based navigation structure and reactive data synchronization with the backend.

## Dialog Structure and Routing

The settings interface is anchored by the `SettingsDialog` component, which wraps `SettingsContent`. It uses a category-based routing system to manage the display of different configuration panels.

### Navigation Categories
The UI is divided into several logical categories defined in `SETTINGS_CATEGORY_ITEMS` [frontend/src/features/settings/lib/settings-categories.tsx:37-98]():

| Category | Icon | Purpose |
| :--- | :--- | :--- |
| `general` | `SettingsIcon` | Language, theme, and global font scaling. |
| `editor` | `Type` | Typography and behavior settings for the Tiptap editor. |
| `connections` | `Cable` | CRUD for LLM providers (OpenAI, Anthropic, etc.). |
| `models` | `Brain` | Mapping task types (LLM, Embedding, Rerank) to specific models. |
| `index` | `Database` | RAG configuration (chunk size, overlap) and index status. |
| `agent-tools` | `ShieldAlert` | Permission management (Allow/Ask/Deny) for agent tools. |
| `rules` | `FileText` | System-wide or project-specific behavioral constraints. |
| `skills` | `Package` | Definition and management of reusable agent prompt modules. |
| `agents` | `Bot` | Customization of subagent definitions and tool access. |

### Data Flow and State Management
Settings are managed using **TanStack Query** for server synchronization and local React state for "dirty" edits before committing to the backend.

1.  **Fetching**: `fetchSettings` is called within `useQuery` to retrieve the global configuration [frontend/src/features/settings/components/settings-content.tsx:111-114]().
2.  **Editing**: User changes are tracked in the `editedSettings` state [frontend/src/features/settings/components/settings-content.tsx:108]().
3.  **Merging**: The `displaySettings` memoized object merges `serverSettings` with `editedSettings` to provide immediate UI feedback [frontend/src/features/settings/components/settings-content.tsx:164-172]().
4.  **Persistence**: The `saveMutation` sends a `SettingsUpdateRequest` to the backend [frontend/src/features/settings/components/settings-content.tsx:174-189]().

### Code Entity Space: Settings Navigation
```mermaid
graph TD
    subgraph "Frontend Components"
        Dialog["SettingsDialog"] --> Content["SettingsContent"]
        Content --> Sidebar["SettingsSidebar"]
        Content --> Panels["Category Panels (General, Models, etc.)"]
    end

    subgraph "State & Routing"
        Route["SettingsDialogRoute"] -- defines --> Category["SettingsCategory"]
        API["settings-api.ts"] -- fetch/update --> Backend["FastAPI /api/v1/settings"]
    end

    subgraph "Logic"
        Lock["useAgentSettingsLock"] -- disables UI if --> AgentRunning["Agent Runtime Active"]
    end

    Content -.-> Lock
    Content -.-> API
```
Sources: [frontend/src/features/settings/components/settings-dialog.tsx:61-67](), [frontend/src/features/settings/components/settings-content.tsx:115-116](), [frontend/src/features/settings/lib/settings-route.ts:21-24]()

---

## Configuration Categories

### General Settings
Controls the visual and linguistic environment. It includes:
*   **Language**: Persistence via `saveLanguagePreference` [frontend/src/features/settings/components/settings-content.tsx:10]().
*   **Typography**: Implements a scaling system for `baseFontSize` (Radix UI tokens) and `editorFontSize` [frontend/src/lib/font-utils.ts:63-106]().
*   **Theme**: Toggle between "light" and "dark" modes [frontend/src/features/settings/components/general-settings.tsx:143-145]().

### Models and Connections
*   **Connections**: Manages API keys and base URLs for LLM providers.
*   **Models**: Allows users to assign specific models to functional roles (e.g., a high-reasoning model for `llm` tasks and a faster model for `light` tasks) [frontend/src/features/settings/lib/settings-route.ts:16-19]().

### Rules Settings
Rules are behavioral instructions injected into the agent's context.
*   **Scopes**: Rules can be `global` or scoped to a specific `project` [frontend/src/features/settings/components/rules-settings.tsx:88-96]().
*   **Context Injection**: The backend `build_rules` function retrieves active rules for the current project to include in the LLM prompt [backend/app/agent_runtime/context/build_context.py:46-47]().

### Skills Settings
Skills are reusable prompt fragments (YAML/Text) that provide agents with specific capabilities (e.g., "Style Consistency Checker").
*   **Source Types**: Skills are either `builtin` (read-only) or `custom` [backend/tests/api/test_skills.py:38-40]().
*   **Reference Docs**: Each skill can have associated documentation used by the agent for few-shot learning or RAG-based retrieval [frontend/src/features/settings/components/skills-settings.tsx:52]().
*   **Forking**: Built-in skills can be forked to create custom versions [frontend/src/features/settings/components/skills-settings.tsx:46]().

### Agent Tools Settings
Manages permissions for tools registered in the `AgentRuntime`.
*   **Permission Modes**: `allow` (auto-execute), `ask` (require user approval), or `deny` (tool disabled) [frontend/src/features/settings/components/settings-content.tsx:183-186]().

---

## Technical Implementation Details

### Font Application Logic
OpenFic uses a custom scaling logic to ensure that changing the base font size affects all UI elements, including those in Portals (like dropdowns and dialogs).

| Function | Logic | Target |
| :--- | :--- | :--- |
| `applyBaseFontSize` | Calculates a `scale` ratio and updates CSS variables `--font-size-1` through `--font-size-9`. | `document.documentElement` & `.radix-themes` |
| `applyFontFamily` | Builds a font stack with fallbacks and updates `--app-font-family`. | `document.documentElement` |

Sources: [frontend/src/lib/font-utils.ts:63-90](), [frontend/src/lib/font-utils.ts:117-132]()

### Agent Settings Lock
To prevent race conditions and configuration drift during AI execution, the settings UI implements a lock mechanism. When an agent session is active, certain settings (like tool permissions or model mappings) are disabled.
*   **Hook**: `useAgentSettingsLock` [frontend/src/features/settings/lib/agent-settings-lock.ts]().
*   **UI Feedback**: `AgentSettingsLockNotice` is displayed to inform the user why inputs are disabled [frontend/src/features/settings/components/rules-settings.tsx:43]().

### Skill/Rule Context Building
The following diagram illustrates how settings defined in the UI are transformed into the LLM context.

```mermaid
graph LR
    subgraph "UI Layer (React)"
        RuleUI["RulesSettings"]
        SkillUI["SkillsSettings"]
    end

    subgraph "Storage (SQLite)"
        RuleTable["agent_rules table"]
        SkillTable["skills table"]
    end

    subgraph "Agent Runtime (Python)"
        Builder["build_context.py"]
        BR["build_rules()"]
        BS["build_skills()"]
    end

    RuleUI -- CRUD --> RuleTable
    SkillUI -- CRUD --> SkillTable

    RuleTable -- fetch --> BR
    SkillTable -- fetch --> BS

    BR -- ContextMessage --> Builder
    BS -- ContextMessage --> Builder
    Builder -- to_langchain_messages --> LLM["LLM Chat Call"]
```
Sources: [backend/app/agent_runtime/context/build_context.py:43-50](), [frontend/src/features/settings/components/rules-settings.tsx:157-165](), [frontend/src/features/settings/components/skills-settings.tsx:150-153]()

---
**Sources:**
*   `frontend/src/features/settings/components/settings-content.tsx` [1-189]()
*   `frontend/src/features/settings/components/settings-dialog.tsx` [39-71]()
*   `frontend/src/features/settings/lib/settings-categories.tsx` [17-98]()
*   `frontend/src/features/settings/lib/settings-route.ts` [1-28]()
*   `frontend/src/features/settings/components/general-settings.tsx` [130-250]()
*   `frontend/src/lib/font-utils.ts` [63-168]()
*   `backend/app/agent_runtime/context/build_context.py` [22-66]()
*   `frontend/src/features/settings/components/rules-settings.tsx` [88-202]()
*   `frontend/src/features/settings/components/skills-settings.tsx` [109-221]()
*   `backend/tests/api/test_skills.py` [11-60]()

---

# Page: Dashboard & Analytics

# Dashboard & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/audit.py
- backend/app/api/routers/dashboard.py
- backend/app/api/schemas/audit.py
- backend/app/api/schemas/dashboard.py
- backend/app/storage/migrations/versions/1021_optimize_dashboard_queries.py
- backend/app/storage/repos/dashboard_repo.py
- backend/app/storage/repos/writing_activity_repo.py
- backend/app/storage/services/dashboard_service.py
- backend/app/storage/services/writing_activity_service.py
- backend/tests/api/test_dashboard_llm.py
- backend/tests/api/test_dashboard_writing.py
- frontend/src/features/dashboard/components/chart-panel.tsx
- frontend/src/features/dashboard/components/llm-dashboard-tab.tsx
- frontend/src/features/dashboard/components/writing-dashboard-tab.tsx
- frontend/src/features/dashboard/lib/dashboard-chart-axis.ts
- frontend/src/features/dashboard/lib/dashboard-chart-options.ts
- frontend/src/features/dashboard/lib/dashboard-date-range.ts
- frontend/src/features/dashboard/pages/dashboard-page.css
- frontend/src/features/dashboard/pages/dashboard-page.tsx

</details>



The Dashboard and Analytics system provides authors with comprehensive insights into their writing habits and LLM resource consumption. It serves as a centralized hub for monitoring productivity through writing activity charts and auditing AI agent performance via detailed token usage and latency logs.

## System Architecture & Data Flow

The dashboard architecture bridges the frontend visualization layer (using React and Nivo) with a high-performance backend aggregation layer (using FastAPI and SQLAlchemy CTEs).

### Dashboard Data Orchestration

The following diagram illustrates how user interactions in the `DashboardPage` trigger data retrieval through specialized services and repositories.

**Diagram: Dashboard Data Retrieval Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        DP["DashboardPage [dashboard-page.tsx]"]
        DF["DashboardFilters [dashboard-filters.tsx]"]
        CP["ChartPanel [chart-panel.tsx]"]
        
        DP -->|"useQuery"| API["dashboard-api.ts"]
    end

    subgraph "Backend API (FastAPI)"
        R["dashboard.py [routers/dashboard.py]"]
        API -->|GET /api/v1/dashboard/llm-api/stats| R
        API -->|GET /api/v1/dashboard/writing| R
    end

    subgraph "Service Layer"
        DS["dashboard_service.py"]
        WS["writing_activity_service.py"]
        R --> DS
        R --> WS
    end

    subgraph "Storage Layer (SQLAlchemy)"
        DR["dashboard_repo.py"]
        WAR["writing_activity_repo.py"]
        DB[("SQLite (WAL Mode)")]
        
        DS -->|"get_stats()"| DR
        WS -->|"get_aggregates()"| WAR
        DR --> DB
        WAR --> DB
    end

    DP -.->|"renders"| CP
    DF -.->|"updates"| DP
```
**Sources:** [frontend/src/features/dashboard/pages/dashboard-page.tsx:106-137](), [backend/app/api/routers/dashboard.py:120-150](), [backend/app/storage/services/dashboard_service.py:86-98](), [backend/app/storage/repos/dashboard_repo.py:206-209]()

## Writing Activity Analytics

The Writing Dashboard tracks word count changes across projects, distinguishing between human input, AI agent contributions, and imported text.

### Implementation Details
- **Event Capture**: The `WritingActivityEvent` model records deltas every time a chapter is created, updated, or deleted [backend/app/storage/services/writing_activity_service.py:71-104]().
- **Timezone Normalization**: Since SQLite lacks native timezone support, the `writing_activity_repo` uses `strftime` with a calculated offset modifier to group events by the user's local date rather than UTC [backend/app/storage/repos/writing_activity_repo.py:81-99](), [backend/app/storage/repos/writing_activity_repo.py:208-221]().
- **Performance**: Queries are optimized using Common Table Expressions (CTEs) and specific indexes on `(project_id, created_at)` and `(source, created_at)` [backend/app/storage/migrations/versions/1021_optimize_dashboard_queries.py:30-40](), [backend/app/storage/repos/writing_activity_repo.py:94]().

### Visualizations
The frontend utilizes `@nivo` to render:
- **Calendar Heatmap**: Displays active writing days over the year.
- **Line Charts**: Shows word count trends (User vs. Agent) over a selected date range.
- **Pie Charts**: Illustrates the distribution of content sources within a project.

**Sources:** [frontend/src/features/dashboard/components/chart-panel.tsx:1-20](), [backend/app/storage/repos/writing_activity_repo.py:148-166](), [backend/app/storage/services/writing_activity_service.py:122-155]()

## LLM Usage & Audit Logs

The LLM Dashboard provides transparency into AI operations, tracking costs (tokens) and performance (latency).

### Data Entities
The system relies on the `LLMAuditLog` model, which stores:
- **Metadata**: `model_id`, `provider`, `operation` (e.g., writer, reviewer), and `status` [backend/app/storage/models/llm_audit_log.py]().
- **Metrics**: `tokens_input`, `tokens_output`, `token_cache`, `latency_ms`, and `first_token_ms` [backend/app/storage/repos/dashboard_repo.py:88-93]().
- **Payloads**: `request_messages` (stored but not returned in list views for performance), `response_content`, and `response_tool_calls` [backend/app/storage/repos/dashboard_repo.py:99-102]().

### Optimization Strategy
To handle large volumes of audit logs, the `dashboard_repo` uses a single complex SQL query with `MATERIALIZED` CTEs to calculate summary statistics, time-series data, and breakdowns (by model and project) in one round-trip [backend/app/storage/repos/dashboard_repo.py:210-229]().

**Sources:** [backend/app/storage/repos/dashboard_repo.py:210-250](), [backend/app/api/routers/dashboard.py:153-180](), [backend/tests/api/test_dashboard_llm.py:32-78]()

## Frontend Components & Utilities

### Chart Rendering (`ChartPanel`)
The `ChartPanel` component abstracts `@nivo` complexities, providing consistent theming and responsive behavior.
- **Axis Utilities**: `getDashboardXAxisTickValues` prevents axis label crowding by calculating optimal tick intervals based on a `maxXAxisTickCount` of 7 [frontend/src/features/dashboard/lib/dashboard-chart-axis.ts:1-8]().
- **Formatting**: `formatChartValue` handles compact number formatting (e.g., "1.2k", "3.4m") and time conversions [frontend/src/features/dashboard/components/chart-panel.tsx:82-93]().

### Date Range Management
The dashboard defaults to a 30-day rolling window, managed by `getDefaultDashboardDateRange` [frontend/src/features/dashboard/lib/dashboard-date-range.ts:13-20](). Dates are converted to ISO strings with start/end of day boundaries before being sent to the backend [frontend/src/features/dashboard/pages/dashboard-page.tsx:79-80]().

### LLM Record Inspection
Users can drill down into specific AI interactions. The `DashboardRecordsTab` fetches paginated records, and the `get_record_prompt` endpoint allows viewing the full prompt history for a specific log entry without bloating the main list query [backend/app/storage/services/dashboard_service.py:132-137](), [backend/app/api/routers/dashboard.py:216-228]().

**Sources:** [frontend/src/features/dashboard/components/chart-panel.tsx:21-80](), [frontend/src/features/dashboard/lib/dashboard-chart-axis.ts:3-8](), [frontend/src/features/dashboard/pages/dashboard-page.tsx:51-60]()

## API Endpoints Summary

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/llm-api/stats` | GET | Aggregated metrics (totals, time-series, breakdowns) |
| `/llm-api/records` | GET | Paginated list of `LLMAuditLog` entries |
| `/llm-api/records/{id}/prompt` | GET | Full prompt/message history for a single log |
| `/writing` | GET | Word count aggregates and daily activity series |

**Sources:** [backend/app/api/routers/dashboard.py:120-249]()

---

# Page: Prompt Chains & Skills

# Prompt Chains & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/parts/skills.py
- backend/app/agent_runtime/context/processors/compress.py
- backend/app/agent_runtime/tools/impls/skill/skill.py
- backend/app/api/routers/skills.py
- backend/app/memory/chapter/summary_generator.py
- backend/app/memory/prompt_chain_runner.py
- backend/app/storage/repos/skill_repo.py
- backend/app/storage/services/skill_service.py
- backend/tests/agent_runtime/context/parts/test_skills.py
- backend/tests/agent_runtime/context/test_build_context.py
- backend/tests/agent_runtime/context/test_compression.py
- backend/tests/api/test_skills.py
- backend/tests/memory/test_chapter_summary_generator.py
- backend/tests/memory/test_prompt_chain_runner.py
- frontend/src/features/prompt-chains/components/entries-sidebar.tsx
- frontend/src/features/prompt-chains/components/local-changes-warning.css
- frontend/src/features/prompt-chains/components/local-changes-warning.tsx
- frontend/src/features/prompt-chains/components/prompt-editor.css
- frontend/src/features/prompt-chains/components/prompt-editor.tsx
- frontend/src/features/settings/components/import-skill-dialog.tsx
- frontend/src/features/settings/components/skills-settings.tsx
- frontend/src/lib/html-utils.ts

</details>



Prompt Chains and Skills provide the mechanism for extending agent capabilities and structuring complex LLM workflows. While **Prompt Chains** define sequences of instructions (macros) for specific tasks like summarization, **Skills** act as modular, reusable instruction sets that agents can dynamically "install" and "use" to perform specialized operations.

## Prompt Chains

Prompt Chains are sequences of prompt entries that are compiled into a final message list for the LLM. They support macro expansion and role-based ordering.

### Prompt Chain Compiler
The `PromptChainCompiler` is responsible for transforming raw entries into executable prompts [backend/app/macro/compiler.py](). It processes `EntryInput` objects, which include role, content, and ordering metadata [backend/app/memory/chapter/summary_generator.py:70-78]().

Key behaviors of the compiler and runner include:
*   **Role Ordering**: Entries are typically sorted by `order_index` to ensure the system instructions, user requests, and assistant examples follow the correct sequence [backend/app/memory/chapter/summary_generator.py:74]().
*   **Macro Expansion**: The compiler replaces placeholders (macros) within the content strings.
*   **History Compaction**: When running a prompt chain, the `prompt_chain_runner` compacts task history to fit within context limits [backend/app/memory/prompt_chain_runner.py:180-210](). It specifically drops "thinking" or "reasoning" message types that are meant for UI display only [backend/app/memory/prompt_chain_runner.py:109-113]().

### Prompt Chain Editor (Frontend)
The frontend provides a specialized editor for managing these chains:
*   **Entries Sidebar**: Allows users to manage the sequence of messages within a chain.
*   **Local Changes Warning**: The `LocalChangesWarning` component alerts users if they have unsaved modifications in the editor [frontend/src/features/prompt-chains/components/local-changes-warning.tsx]().
*   **ProseMirror Integration**: Uses a code-styled editor for writing prompt content [frontend/src/features/prompt-chains/components/prompt-editor.css:68-79]().

### Data Flow: Summary Generation Example
The following diagram illustrates how `PromptChainCompiler` is used during chapter summarization.

**Diagram: Summary Generation Prompt Construction**
```mermaid
sequenceDiagram
    participant SG as summary_generator.py
    participant PCS as prompt_chain_service
    participant PCC as PromptChainCompiler
    participant DB as SQLite (WAL)

    SG->>PCS: get_latest_version_with_entries_or_default("memory-chapter-summary")
    PCS->>DB: Query PromptChain + Entries
    DB-->>PCS: Chain Data
    PCS-->>SG: list[EntryInput]
    SG->>PCC: compile(entries)
    PCC-->>SG: CompileResult (Expanded Macros)
    SG->>SG: _build_system_messages()
    Note over SG: Injects <previous_chapter> and <target_chapter>
```
Sources: [backend/app/memory/chapter/summary_generator.py:60-94](), [backend/app/macro/compiler.py]()

---

## Skills System

Skills are YAML-defined or user-created packages of instructions and reference documentation that can be attached to an agent.

### Skill Definition and Types
*   **Built-in Skills**: Defined in the codebase (YAML) and loaded via `load_builtin_skills` [backend/app/storage/services/skill_service.py:91](). These are immutable; they cannot be updated or deleted, only toggled [backend/tests/api/test_skills.py:64-78]().
*   **Custom Skills**: Created by users via the API. They support full CRUD operations [backend/app/api/routers/skills.py:51-66]().
*   **Reference Docs**: Each skill can have multiple `SkillReferenceDoc` entries providing deep context (e.g., style guides, lore) [backend/app/storage/services/skill_service.py:160-171]().

### Skill Tool Implementation
The `use_skill` tool allows agents to explicitly invoke a skill's content into their active reasoning.
*   **Registry**: Agents like `writer` or `designer` have `use_skill` and `uninstall_skill` in their allowed toolsets [backend/app/memory/prompt_chain_runner.py:33-38]().
*   **Persistence**: Skills are linked to agents via `enabled_skills` in the `AgentDefinition` [frontend/src/features/settings/components/skills-settings.tsx:164-171]().

### Skill Injection into Context
When an agent runs, the `build_skills` function fetches all enabled skills for the session and formats them into the system prompt [backend/app/agent_runtime/context/parts/skills.py]().

**Diagram: Skill Context Injection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSkill["Skill: 'High Fantasy Style'"]
        RefDoc["RefDoc: 'Magic System Rules'"]
    end

    subgraph "Code Entity Space"
        SR["skill_repo.py"]
        SS["skill_service.py"]
        BC["build_context.py"]
        AM["AgentRuntimeState"]
    end

    UserSkill -- "Stored as" --> SR
    RefDoc -- "Linked to" --> SR
    AM -- "installed_skill_ids" --> BC
    BC -- "calls" --> SS
    SS -- "fetch" --> SR
    SS -- "returns" --> SkillData["SkillData (Protocol)"]
    SkillData -- "formatted into" --> ContextMessage["ContextMessage (role=system)"]
```
Sources: [backend/app/storage/services/skill_service.py:23-46](), [backend/app/agent_runtime/context/parts/skills.py](), [backend/app/agent_runtime/graph/state.py:17]()

---

## System Prompt Compression

To optimize token usage, OpenFic includes a processor to merge consecutive system messages.

### Implementation
The `compress_system_prompts` function iterates through a list of messages and joins adjacent `system` roles using a double newline `\n\n` [backend/app/agent_runtime/context/processors/compress.py:49-61]().

*   **Toggle**: Controlled by the `compress_system_prompts` setting [backend/app/agent_runtime/context/processors/compress.py:14]().
*   **Scope**: It only merges consecutive system messages; if a `user` or `assistant` message intervenes, the sequence breaks [backend/tests/agent_runtime/context/test_compression.py:34-44]().

### Compression Logic Comparison
| Function | Input Type | Behavior |
| :--- | :--- | :--- |
| `merge_consecutive_system_dicts` | `list[dict]` | Merges dictionary-based messages [backend/app/agent_runtime/context/processors/compress.py:64](). |
| `merge_consecutive_system_messages` | `list[BaseMessage]` | Merges LangChain message objects [backend/app/agent_runtime/context/processors/compress.py:88](). |
| `compress_system_prompts` | `list[ContextMessage]` | Merges internal `ContextMessage` types [backend/app/agent_runtime/context/processors/compress.py:49](). |

Sources: [backend/app/agent_runtime/context/processors/compress.py:1-103](), [backend/tests/agent_runtime/context/test_compression.py:19-32]()

## Skill Management API

The `SkillRouter` handles the lifecycle of skills and their associated documentation.

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/v1/skills` | `POST` | Create a new custom skill [backend/app/api/routers/skills.py:51](). |
| `/api/v1/skills/{id}/toggle` | `POST` | Enable/Disable a skill [backend/app/api/routers/skills.py:154](). |
| `/api/v1/skills/{id}/fork` | `POST` | Clone a skill (built-in or custom) to a new custom skill [backend/app/api/routers/skills.py:170](). |
| `/api/v1/skills/import` | `POST` | Import skill via file upload [backend/app/api/routers/skills.py:86](). |

### Validation Rules
1.  **Completeness**: A skill cannot be enabled unless `name`, `summary`, and `content` are all non-empty [backend/app/storage/services/skill_service.py:59-60]().
2.  **Uniqueness**: The system automatically appends a suffix (e.g., `(2)`) if a skill name conflicts with an existing one [backend/app/storage/services/skill_service.py:120-130]().
3.  **Locking**: Skill modifications are prohibited if the `agent_settings_lock` is active [backend/app/api/routers/skills.py:57]().

Sources: [backend/app/api/routers/skills.py:1-198](), [backend/app/storage/services/skill_service.py:59-150](), [backend/tests/api/test_skills.py:144-166]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/src/main/ipc.ts
- desktop/src/main/main.ts
- desktop/src/main/runtime/archive.ts
- desktop/src/main/runtime/openfic-commands.ts
- desktop/src/main/runtime/openfic.ts
- desktop/src/main/runtime/python-assets.ts
- desktop/src/main/runtime/python.ts
- desktop/src/main/runtime/setup-runner.ts
- desktop/src/preload/preload.mts
- desktop/src/shared/ipc.ts
- desktop/src/ui/app.tsx
- desktop/src/ui/components/header.tsx
- desktop/src/ui/global.d.ts
- desktop/src/ui/locales/en.json
- desktop/src/ui/locales/zh-CN.json
- desktop/src/ui/pages/setup/page.tsx
- desktop/src/ui/pages/setup/setup.css
- desktop/src/ui/styles.css

</details>



The OpenFic desktop application provides a self-contained shell for the OpenFic ecosystem. It is responsible for managing the lifecycle of the local Python backend, provisioning the necessary runtime environment (Portable Python and the OpenFic CLI), and providing a unified UI for both local and remote instances.

### System Architecture Overview

The desktop application is built on Electron and consists of three primary layers:
1.  **Main Process**: Manages system-level concerns including the Python backend lifecycle, configuration persistence, and the auto-update state machine [desktop/src/main/main.ts:26-30]().
2.  **Preload Script**: Exposes a secure `openficDesktop` API to the frontend via a `contextBridge`, enabling IPC communication without exposing full Node.js capabilities [desktop/src/preload/preload.mts:76-130]().
3.  **Shell UI**: A React-based interface that handles the setup wizard, instance switching, and the custom title bar [desktop/src/ui/app.tsx:183-205]().

#### Code Entity Mapping

```mermaid
graph TD
    subgraph "Desktop Shell (Renderer)"
        UI["App Component"] -- "calls" --> API["openficDesktop API"]
        Header["DesktopHeader"] -- "pings" --> Ping["pingInstance"]
    end

    subgraph "Electron Main Process"
        IPC["ipcMain Handlers"] -- "manages" --> Config["DesktopConfig"]
        IPC -- "controls" --> Runtime["OpenFic Runtime Manager"]
        Runtime -- "spawns" --> PyProc["Python Backend Process"]
        Updater["AppUpdater"] -- "notifies" --> IPC
    end

    API -- "IpcChannels" --> IPC
    PyProc -- "HTTP/Socket.IO" --> UI
```
**Sources:** [desktop/src/main/main.ts:7-13](), [desktop/src/preload/preload.mts:76-130](), [desktop/src/shared/ipc.ts:3-52]()

---

### Instance & Session Management

OpenFic supports multiple "instances," which can be either **local** (running a managed Python backend on the user's machine) or **remote** (connecting to a FastAPI server via URL) [desktop/src/shared/ipc.ts:142-148]().

*   **Session Isolation**: Each instance is assigned a unique `partition`. The Electron shell ensures that webview sessions and local storage are isolated between instances [desktop/src/preload/preload.mts:82-83]().
*   **Lifecycle Control**: The `switchInstance` flow involves stopping the current backend (if local), updating the `DesktopConfig`, and re-initializing the startup sequence for the new instance [desktop/src/main/main.ts:172-190]().
*   **Health Checks**: The shell uses a ping system to monitor the latency and availability of both local and remote instances, displaying status indicators in the instance switcher [desktop/src/ui/components/header.tsx:156-177]().

**Sources:** [desktop/src/main/main.ts:196-204](), [desktop/src/ui/components/header.tsx:124-132](), [desktop/src/shared/ipc.ts:91-93]()

---

### IPC Architecture

The application utilizes a structured IPC (Inter-Process Communication) pattern using the `IpcChannels` constant to prevent string-based errors [desktop/src/shared/ipc.ts:3-52]().

| Channel Group | Purpose | Key Functions |
| :--- | :--- | :--- |
| `config:*` | Persistent desktop settings | `getConfig`, `saveConfig` |
| `app:*` | Startup and initialization | `initializeApp`, `cancelStartup` |
| `setup:*` | Runtime provisioning | `installRuntime`, `inspectLocalRuntime` |
| `instance:*` | Instance lifecycle | `switchInstance`, `deleteInstance`, `pingInstance` |
| `data:*` | Database & file management | `migrateData`, `backupData`, `restoreData` |
| `window:*` | Shell window control | `minimizeWindow`, `toggleFullScreen` |

**Sources:** [desktop/src/shared/ipc.ts:3-52](), [desktop/src/main/ipc.ts:163-177]()

---

### Subsystems

#### [Local Runtime Provisioning](#7.1)
OpenFic automates the setup of a local AI environment. This includes downloading a **Portable Python** distribution, bootstrapping the `uv` package manager, and installing the `openfic` Python package into a dedicated virtual environment [desktop/src/main/runtime/openfic.ts:23-24](). It also handles database maintenance phases (pruning, vacuuming) during the backend startup [desktop/src/shared/ipc.ts:150-164]().
*   *For details, see [Local Runtime Provisioning](#7.1).*

#### [Desktop Shell UI & IPC](#7.2)
The shell provides a custom frame with a specialized title bar (`DesktopHeader`) that includes navigation (back/forward), instance switching, and system status pings [desktop/src/ui/components/header.tsx:102-121](). It manages the **Setup Wizard** for first-time users and provides the `openficDesktop` bridge for the frontend [desktop/src/preload/preload.mts:76-130]().
*   *For details, see [Desktop Shell UI & IPC](#7.2).*

#### [Auto-Update System](#7.3)
The application integrates `electron-updater` to provide seamless background updates. The system tracks update states (checking, downloading, downloaded) and surfaces them through `DesktopNotices` and progress indicators in the header [desktop/src/shared/ipc.ts:196-207]().
*   *For details, see [Auto-Update System](#7.3).*

---

### Startup Flow

The startup sequence is a multi-step state machine that ensures the environment is ready before showing the editor.

```mermaid
sequenceDiagram
    participant UI as BootPage
    participant Main as Main Process
    participant Runtime as Runtime Manager
    participant Backend as Python Backend

    UI->>Main: initializeApp()
    Main->>Main: loadConfig()
    alt Mode: Local
        Main->>Runtime: ensurePortablePython()
        Runtime-->>Main: Python Ready
        Main->>Runtime: ensureOpenFicRuntime()
        Runtime-->>Main: CLI Ready
        Main->>Backend: startLocalOpenFicBackend()
        Backend->>Backend: maintainDatabase (Pruning/Vacuum)
        Backend-->>Main: Port Bound
    else Mode: Remote
        Main->>Backend: verifyRemoteUrl()
    end
    Main->>Main: checkCompatibility()
    Main-->>UI: status: "ready"
```
**Sources:** [desktop/src/main/main.ts:114-190](), [desktop/src/main/runtime/openfic.ts:180-186](), [desktop/src/shared/ipc.ts:150-164]()

---

# Page: Local Runtime Provisioning

# Local Runtime Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/scripts/dev-local.mjs
- desktop/src/main/backend-stop.ts
- desktop/src/main/config.ts
- desktop/src/main/data-manager.ts
- desktop/src/main/main.ts
- desktop/src/main/process.ts
- desktop/src/main/runtime/archive.ts
- desktop/src/main/runtime/dev-backend.ts
- desktop/src/main/runtime/openfic-commands.ts
- desktop/src/main/runtime/openfic.ts
- desktop/src/main/runtime/python-assets.ts
- desktop/src/main/runtime/python.ts
- desktop/src/main/runtime/setup-runner.ts
- desktop/src/main/runtime/tar-extract.ts
- desktop/src/shared/config.ts

</details>



The Local Runtime Provisioning system handles the end-to-end lifecycle of the OpenFic Python environment on the desktop. It ensures that a compatible, isolated Python distribution is available, bootstraps a virtual environment (`venv`), installs the OpenFic backend via the `uv` package manager, and maintains runtime integrity across updates.

## Provisioning Pipeline Overview

The provisioning process is triggered during application startup if the active instance is set to `local` mode [desktop/src/main/main.ts:114-119](). It follows a strictly ordered sequence to ensure dependencies are met at each stage.

### 1. Portable Python Provisioning
OpenFic uses `python-build-standalone` to provide a consistent environment without requiring a system-level Python installation.

*   **Asset Resolution**: The system identifies the correct pre-built Python binary based on the host platform and architecture [desktop/src/main/runtime/python-assets.ts:28-34]().
*   **Download & Extraction**: Assets are downloaded from GitHub (with a fallback to a proxy mirror) [desktop/src/main/runtime/python-assets.ts:24-24](). Extraction is performed using either the system `tar` or a built-in `tar-stream` implementation [desktop/src/main/runtime/tar-extract.ts:173-200]().
*   **Integrity Check**: The system verifies the `python` executable exists and matches the expected version string before proceeding [desktop/src/main/runtime/python.ts:88-100]().

### 2. Venv & Package Management Bootstrap
Once a base Python is available, the system prepares the execution environment:

*   **Venv Creation**: A dedicated virtual environment is created within the `runtime/venv` directory [desktop/src/main/runtime/openfic.ts:42-44]().
*   **uv Bootstrap**: The `uv` package manager is used for high-speed, reliable package installation. The system installs `uv` into the venv to manage subsequent OpenFic CLI updates [desktop/src/main/runtime/openfic.ts:23-23]().

### 3. PyPI Mirror Probing & Fallback
To ensure reliable installation in restricted network environments, the runtime probes multiple PyPI mirrors:

*   **Speed Test**: The system concurrently probes the default PyPI and the Tsinghua mirror [desktop/src/main/runtime/openfic.ts:146-150]().
*   **Validation**: A probe is successful only if the mirror responds within 5 seconds and contains the specific version of the `openfic` package [desktop/src/main/runtime/openfic.ts:105-133]().
*   **Environment Configuration**: The fastest mirror is set via `PIP_INDEX_URL` and `UV_INDEX_URL` environment variables for the installation command [desktop/src/main/runtime/openfic.ts:135-144]().

### 4. OpenFic CLI Installation
The backend is installed using `pip install` (via `uv`) targeting the specific version of the desktop application [desktop/src/main/runtime/openfic-commands.ts:18-26](). This ensures the frontend and backend versions remain synchronized.

### Runtime Provisioning Logic
The following diagram bridges the high-level steps to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Phase: Python Setup"
        A["ensurePortablePython"] --> B["resolvePythonAsset"]
        B --> C["downloadFile"]
        C --> D["extractTarGz"]
        D --> E["inspectPortablePython"]
    end

    subgraph "Phase: OpenFic Setup"
        E --> F["ensureOpenFicRuntime"]
        F --> G["getPypiEnvironmentsBySpeed"]
        G --> H["probePypiIndex"]
        H --> I["createOpenFicInstallCommand"]
        I --> J["run (uv/pip)"]
    end

    subgraph "Phase: Execution"
        J --> K["startLocalOpenFicBackend"]
        K --> L["createOpenFicServeCommand"]
        L --> M["startBackendProcess"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
    style K stroke-width:2px
```
**Sources:** [desktop/src/main/runtime/python.ts:102-148](), [desktop/src/main/runtime/openfic.ts:146-160](), [desktop/src/main/runtime/openfic-commands.ts:28-33]()

---

## Backend Process Lifecycle

The backend is managed as a child process with specific environment variables to control its behavior and data location.

### Startup & Port Discovery
The system finds a free port and spawns the backend using the `serve` command [desktop/src/main/runtime/openfic-commands.ts:28-33]().
*   **Environment Injection**: Variables like `OPENFIC_DATA_DIR` and `OPENFIC_SHUTDOWN_TOKEN` are passed to the child process [desktop/src/main/process.ts:76-89]().
*   **UTF-8 Enforcement**: `PYTHONIOENCODING` and `PYTHONUTF8` are set to `1` to prevent encoding issues on Windows [desktop/src/main/process.ts:84-85]().

### Startup Log Rule Parser
During the startup phase, the desktop app monitors the backend's `stdout/stderr` for specific log patterns. This is used to detect and report database maintenance phases (e.g., migrations) to the UI via the `StartupProgressTracker` [desktop/src/main/main.ts:180-186]().

### Graceful Shutdown
Shutdown follows a two-stage escalation:
1.  **Graceful**: A `POST` request is sent to `/api/v1/health/shutdown` with a unique `X-OpenFic-Shutdown-Token` [desktop/src/main/process.ts:137-143]().
2.  **Forced**: If the process does not exit within 10 seconds, the system issues a `SIGTERM` (or `taskkill /F` on Windows) [desktop/src/main/process.ts:115-129]().

### Process Management Entities
This diagram maps the process management abstractions to their implementation files.

```mermaid
classDiagram
    class BackendProcessHandle {
        +ChildProcess process
        +string baseUrl
        +string shutdownToken
        +Promise logsClosed
    }

    class process_ts {
        +startBackendProcess(options)
        +stopBackendProcess(handle)
        +forceStopBackendProcess(handle)
    }

    class openfic_ts {
        +startLocalOpenFicBackend()
        +ensureOpenFicRuntime()
    }

    class backend_stop_ts {
        +requestBackendStop(handle, deps)
        +BACKED_GRACEFUL_STOP_TIMEOUT_MS
    }

    process_ts ..> BackendProcessHandle : creates
    openfic_ts ..> process_ts : invokes
    process_ts ..> backend_stop_ts : uses for logic
```
**Sources:** [desktop/src/main/process.ts:11-18](), [desktop/src/main/process.ts:50-113](), [desktop/src/main/backend-stop.ts:3-4](), [desktop/src/main/backend-stop.ts:31-78]()

---

## Runtime Integrity & Maintenance

### Integrity Checks
Before every launch, `inspectLocalRuntime` performs a verification:
1.  Checks if the `runtime` directory exists [desktop/src/main/runtime/setup-runner.ts:78-85]().
2.  Validates the portable Python installation [desktop/src/main/runtime/python.ts:88-100]().
3.  Checks if the `openfic` package is installed in the venv and matches the app version [desktop/src/main/runtime/setup-runner.ts:90-91]().

### Data Directory Isolation
The runtime provisioning is strictly separated from the data directory. While the runtime resides in a `runtime/` subdirectory, the application data (database, covers, keys) is stored in a location resolved by `resolveDataDir` [desktop/src/main/data-location.ts](). The `summarizeDirectory` function identifies valid data directories by looking for `openfic.db` or `.key` files [desktop/src/main/data-manager.ts:45-69]().

### Exclusion Rules
During data operations (like backup or migration), the system explicitly excludes runtime-generated cache and lock files to prevent corruption and reduce size:
*   `Cache`, `Code Cache`, `GPUCache`
*   `SingletonLock`, `SingletonSocket`
*   `Crashpad`

**Sources:** [desktop/src/main/runtime/tar-extract.ts:12-28](), [desktop/src/main/data-manager.ts:52-53]()

---

# Page: Desktop Shell UI & IPC

# Desktop Shell UI & IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/eslint.config.js
- desktop/src/main/health.ts
- desktop/src/main/ipc.ts
- desktop/src/main/proxy.ts
- desktop/src/main/window-state.ts
- desktop/src/main/windows.ts
- desktop/src/preload/frontend-host-preload-path.mts
- desktop/src/preload/preload.mts
- desktop/src/shared/ipc.ts
- desktop/src/ui/app.tsx
- desktop/src/ui/components/header.tsx
- desktop/src/ui/global.d.ts
- desktop/src/ui/locales/en.json
- desktop/src/ui/locales/zh-CN.json
- desktop/src/ui/pages/boot/page.tsx
- desktop/src/ui/pages/frontend/page.tsx
- desktop/src/ui/pages/setup/page.tsx
- desktop/src/ui/pages/setup/setup.css
- desktop/src/ui/styles.css
- desktop/tsconfig.main.json

</details>



The Desktop Shell serves as the Electron-based container for the OpenFic application. It manages the lifecycle of local and remote backend instances, provides a unified user interface for instance switching, and bridges the gap between the frontend React application and the underlying operating system via a secure Inter-Process Communication (IPC) layer.

## Architecture Overview

OpenFic Desktop utilizes a multi-process architecture consisting of the **Main Process** (Node.js runtime), the **Preload Script** (isolated context bridge), and the **Renderer Process** (React UI).

### Process Relationship Diagram

```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        Main["main/index.ts"]
        IPC_H["main/ipc.ts"]
        WinM["main/windows.ts"]
        ProcM["main/process.ts"]
    end

    subgraph "Preload (Context Bridge)"
        Bridge["preload/preload.mts"]
    end

    subgraph "Renderer Process (React)"
        App["ui/app.tsx"]
        Header["ui/components/header.tsx"]
        FrontendPage["ui/pages/frontend/page.tsx"]
    end

    subgraph "External"
        LocalBackend["FastAPI Backend (Local)"]
        RemoteBackend["FastAPI Backend (Remote)"]
    end

    App -- "calls" --> Bridge
    Bridge -- "ipcRenderer.invoke" --> IPC_H
    IPC_H -- "manages" --> ProcM
    ProcM -- "spawns/kills" --> LocalBackend
    FrontendPage -- "webviewTag" --> RemoteBackend
    FrontendPage -- "webviewTag" --> LocalBackend
```

**Sources:** [desktop/src/main/ipc.ts:1-28](), [desktop/src/preload/preload.mts:76-130](), [desktop/src/ui/app.tsx:183-205]()

---

## IPC Bridge (`openficDesktop` API)

The `openficDesktop` API is exposed to the renderer process via `contextBridge`. It provides a strictly typed interface for the frontend to interact with system-level features without compromising security.

### Key IPC Channels

| Channel | Description | Implementation |
| :--- | :--- | :--- |
| `app:initialize` | Bootstraps the app, loads config, and determines if setup is needed. | `initializeApp` [desktop/src/main/ipc.ts:170-170]() |
| `instance:switch` | Stops current backend (if local) and switches to a new instance. | `switchInstance` [desktop/src/main/ipc.ts:172-172]() |
| `instance:delete` | Removes instance configuration and optionally wipes local data. | `deleteInstance` [desktop/src/main/ipc.ts:93-94]() |
| `data:migrate` | Moves instance data to a new directory and updates configuration. | `migrateData` [desktop/src/main/ipc.ts:105-106]() |
| `zoom:save-factor` | Persists the user's preferred zoom level for the shell. | `saveZoomFactor` [desktop/src/preload/preload.mts:49-50]() |

### Context Bridge Definition
The preload script maps `ipcRenderer.invoke` calls to the `window.openficDesktop` object [desktop/src/preload/preload.mts:76-130](). It also handles `ipcRenderer.on` listeners for events like `zoomFactorChanged` [desktop/src/preload/preload.mts:71-74]() and `onStartupProgress` [desktop/src/ui/global.d.ts:69-69]().

**Sources:** [desktop/src/shared/ipc.ts:3-52](), [desktop/src/preload/preload.mts:76-130](), [desktop/src/ui/global.d.ts:20-71]()

---

## Instance Lifecycle & Session Isolation

OpenFic supports multiple instances (local or remote). Each instance is isolated using Electron's session partitioning to prevent data leakage between projects.

### Session Management
When a user switches instances, the frontend calls `ensureInstanceSession(partition)` [desktop/src/preload/preload.mts:82-83](). The main process ensures that the protocol handlers and session settings are correctly initialized for that specific partition [desktop/src/main/ipc.ts:30-30]().

### Local Instance Management
For local instances, the shell manages the Python runtime and FastAPI backend process:
1.  **Start:** `startLocalBackend` invokes `startLocalBackendFromInstall` [desktop/src/main/ipc.ts:32-32]().
2.  **Stop:** Before switching or quitting, `stopActiveBackend` is called to gracefully terminate the Python process [desktop/src/main/ipc.ts:176-176]().
3.  **Cleanup:** `removeInstanceResources` handles the deletion of the `runtimeDir` and `dataDir` while checking for shared paths to prevent accidental data loss [desktop/src/main/ipc.ts:123-154]().

**Sources:** [desktop/src/main/ipc.ts:82-121](), [desktop/src/main/ipc.ts:183-185](), [desktop/src/ui/app.tsx:188-192]()

---

## Desktop Shell UI Components

The shell UI is built with React and provides the wrapper around the main application content (which is rendered inside a `<webview>`).

### Custom Title Bar (`DesktopHeader`)
Since the application uses `titleBarStyle: "hidden"` [desktop/src/main/windows.ts:146-146](), a custom React component implements the window controls and navigation:
*   **Window Controls:** Minimize, Maximize, and Close buttons calling `minimizeWindow`, `toggleMaximizeWindow`, and `closeWindow` via IPC [desktop/src/preload/preload.mts:114-119]().
*   **Navigation:** Forward/Back buttons for the webview content using `canGoBack()` and `canGoForward()` [desktop/src/ui/app.tsx:98-107]().
*   **Instance Switcher:** A dropdown menu that lists all configured instances, their latency (ping), and favorite status [desktop/src/ui/components/header.tsx:131-132]().

### Ping System
The header periodically pings instances to check availability.
*   The `refreshPings` function iterates through `config.instances` [desktop/src/ui/components/header.tsx:156-177]().
*   It calls `window.openficDesktop.pingInstance(instance)` which measures the latency of the backend service [desktop/src/ui/components/header.tsx:165-171]().

### Startup & Setup Wizard
If no valid instance is found during `initializeApp`, the shell enters the `setup` state [desktop/src/ui/app.tsx:13-15]().
*   **BootPage:** Displays progress during backend initialization or database maintenance [desktop/src/ui/pages/boot/page.tsx]().
*   **SetupPage:** A multi-step wizard for selecting between "Local" and "Remote" modes, choosing directories, and installing the runtime [desktop/src/ui/pages/setup/page.tsx:22-22]().

**Sources:** [desktop/src/ui/components/header.tsx:102-121](), [desktop/src/ui/app.tsx:183-205](), [desktop/src/ui/styles.css:11-30]()

---

## Data Management & Migration

The shell provides a dedicated UI for managing local instance data (SQLite databases, retrieval indexes, and assets).

### Data Operations Workflow

```mermaid
sequenceDiagram
    participant UI as DataManagementPage
    participant Main as Main Process (ipc.ts)
    participant DM as Data Manager (data-manager.ts)

    UI->>Main: migrateData(instanceId, newDir, deleteOld)
    Main->>Main: stopActiveBackend()
    Main->>DM: migrateDataDir(old, new)
    DM-->>Main: success
    Main->>Main: updateDesktopConfig()
    Main->>Main: startLocalBackend()
    Main-->>UI: MigrateDataResult
```

### Key Functions
*   **Backup/Restore:** Uses `backupDataDir` and `restoreDataDir` to package instance data into compressed archives [desktop/src/main/ipc.ts:38-45]().
*   **Inspection:** `inspectDataDir` verifies if a target directory contains valid OpenFic data structures before attaching it [desktop/src/main/ipc.ts:40-40]().
*   **Safe Deletion:** `assertSafeRuntimeDataPaths` ensures that deleting a data directory won't accidentally delete the runtime (or vice versa) if paths are nested [desktop/src/main/ipc.ts:114-121]().

**Sources:** [desktop/src/main/ipc.ts:35-45](), [desktop/src/shared/ipc.ts:209-245](), [desktop/src/ui/pages/data-management/page.tsx]()

---

## Keyboard Shortcuts & Zoom

The shell intercepts global keyboard shortcuts and manages web frame scaling.

### Shortcuts Implementation
Shortcuts are handled in `DesktopHeader` via a `keydown` listener [desktop/src/ui/components/header.tsx:197-197]().
*   `Ctrl + +/-/0`: Triggers `zoom-in`, `zoom-out`, and `reset-zoom` [desktop/src/ui/components/header.tsx:63-65]().
*   `F11`: Toggles full screen [desktop/src/ui/components/header.tsx:55-55]().
*   `Alt + W/I/H`: Opens Window, Instance, or Help menus [desktop/src/ui/components/header.tsx:51-53]().

### Zoom Logic
Zooming is synchronized between the shell and the webview:
1.  `applyZoomFactor` clamps the value between 0.7x and 2.0x [desktop/src/preload/preload.mts:41-43]().
2.  `webFrame.setZoomFactor` applies the scale to the current process [desktop/src/preload/preload.mts:47-47]().
3.  The factor is persisted to the config file via `IpcChannels.saveZoomFactor` [desktop/src/preload/preload.mts:49-50]().

**Sources:** [desktop/src/preload/preload.mts:37-67](), [desktop/src/ui/components/header.tsx:49-68]()

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/electron-builder.local-update.yml
- desktop/electron-builder.yml
- desktop/pnpm-lock.yaml
- desktop/resources/app-update.local.yml
- desktop/resources/app-update.yml
- desktop/scripts/normalize-artifact-names.mjs
- desktop/scripts/package-local-update.mjs
- desktop/scripts/prepare-windows-update.mjs
- desktop/src/main/protocol.ts
- desktop/src/main/update-support.ts
- desktop/src/main/updater.ts
- desktop/src/ui/components/desktop-notices.tsx
- desktop/src/ui/components/startup-progress.tsx
- desktop/src/ui/main.tsx
- desktop/src/ui/ui.html
- frontend/scripts/generate-precachelist.mjs
- frontend/src/components/streaming-markdown.tsx
- frontend/src/lib/limited-code-highlighter.ts
- frontend/vite.config.ts

</details>



The Auto-Update System in OpenFic manages the lifecycle of application updates for the desktop client. It leverages `electron-updater` to handle background checks, differential downloads, and installation of new releases. The system is designed to support multi-architecture Windows builds (x64 and ARM64) and provides a specialized UI for progress tracking and release note visualization.

## Architecture Overview

The update system follows a state-machine pattern where the Electron main process manages the `autoUpdater` instance and synchronizes state to the renderer process via IPC.

### Update State Machine
The system transitions through several states defined in `UpdateState` [desktop/src/shared/ipc.js:5]().

| State | Description |
| :--- | :--- |
| `idle` | Initial state, no update activity. |
| `checking` | Querying the update server (GitHub Releases or Local). |
| `available` | A newer version is found but not yet downloaded. |
| `downloading` | Update artifacts are being fetched. Includes progress metrics. |
| `downloaded` | Update is ready for installation. |
| `error` | An issue occurred during check or download. |
| `unsupported` | The current platform/architecture does not support auto-updates. |

### Component Interaction Diagram
The following diagram bridges the natural language concepts to the specific code entities involved in the update flow.

**Update System Entity Mapping**
```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        Updater["main/updater.ts"]
        Support["main/update-support.ts"]
        AutoUpdater["electron-updater (autoUpdater)"]
    end

    subgraph "Renderer Process (React)"
        NoticeUI["ui/components/desktop-notices.tsx"]
        StartupUI["ui/components/startup-progress.tsx"]
    end

    subgraph "External"
        GitHub["GitHub Releases API"]
        Artifacts["Update Artifacts (.exe, .blockmap)"]
    end

    Updater -- "configures" --> AutoUpdater
    Updater -- "calls" --> Support
    AutoUpdater -- "fetches metadata" --> GitHub
    AutoUpdater -- "downloads" --> Artifacts
    Updater -- "IpcChannels.updateState" --> NoticeUI
    Updater -- "IpcChannels.updateState" --> StartupUI
```
Sources: [desktop/src/main/updater.ts:9-20](), [desktop/src/ui/components/desktop-notices.tsx:49-60](), [desktop/src/main/update-support.ts:1-5]()

## Core Implementation

### Initialization and Configuration
The updater is initialized in `initializeUpdater` [desktop/src/main/updater.ts:99](). Key configurations include:
- **Architecture-Specific Channels**: OpenFic uses custom channels to differentiate between architectures, e.g., `latest-win-x64` or `latest-win-arm64` [desktop/src/main/updater.ts:121]().
- **Manual Control**: `autoDownload` and `autoInstallOnAppQuit` are set to `false` to give the user explicit control over the update process [desktop/src/main/updater.ts:119-120]().
- **Proxy Support**: System proxies are automatically configured for the update fetcher [desktop/src/main/updater.ts:101]().

### Artifact Normalization
During the build process, OpenFic uses `normalize-artifact-names.mjs` to ensure that generated files match the expected patterns for the architecture-specific update channels. This is critical for supporting ARM64 alongside x64 on Windows.

### Release Notes Enrichment
While `electron-updater` provides basic release notes, OpenFic performs "enrichment" by calling the GitHub API directly to fetch full Markdown release bodies [desktop/src/main/updater.ts:40-60](). These are then rendered in the UI using `ReactMarkdown` with `rehype-raw` and `rehype-sanitize` for safety [desktop/src/ui/components/desktop-notices.tsx:34-47]().

Sources: [desktop/src/main/updater.ts:40-70](), [desktop/src/ui/components/desktop-notices.tsx:3-5]()

## UI Components

### Desktop Notices
The `DesktopNotices` component [desktop/src/ui/components/desktop-notices.tsx:49]() provides a slide-out panel that handles:
1. **Compatibility Warnings**: Alerts users if the environment doesn't meet requirements.
2. **Update Found**: Displays the new version number and an expandable release notes section.
3. **Download Progress**: Shows a progress bar, transfer speed, and total size [desktop/src/ui/components/desktop-notices.tsx:72-81]().
4. **Action Buttons**: Triggers `onDownloadUpdate`, `onCancelDownload`, or `onInstallUpdate`.

### Startup Progress Tracker
During the application bootstrap, the `StartupProgress` component tracks the initial update check. If an update is mandatory or already downloaded, the startup screen reflects this state to prevent users from entering an outdated application.

## Local Update Testing

OpenFic includes a suite of scripts and configurations to test the update flow without publishing to GitHub:
- **`electron-builder.local-update.yml`**: Configures a `generic` provider pointing to `http://127.0.0.1:4567` [desktop/electron-builder.local-update.yml:32-34]().
- **`package-local-update.mjs`**: Builds the application with local update metadata.
- **`prepare-windows-update.mjs`**: Prepares the local directory structure required by the `generic` provider to simulate a release server.

Sources: [desktop/electron-builder.local-update.yml:1-36](), [desktop/scripts/package-local-update.mjs:1-5]()

## Data Flow: Update Execution

The following sequence diagram details the interaction between the user UI and the Electron backend during an update download.

**Update Download Sequence**
```mermaid
sequenceDiagram
    participant UI as DesktopNotices (Renderer)
    participant Main as updater.ts (Main)
    participant SDK as autoUpdater (electron-updater)
    participant SRV as GitHub/Local Server

    UI->>Main: invoke(downloadUpdate)
    Main->>Main: publishState("downloading")
    Main->>SDK: downloadUpdate(cancellationToken)
    SDK->>SRV: GET update artifacts
    loop Progress Updates
        SRV-->>SDK: Data Chunk
        SDK->>Main: emit("download-progress")
        Main->>UI: send(IpcChannels.updateState, progressInfo)
    end
    SDK->>Main: emit("update-downloaded")
    Main->>UI: send(IpcChannels.updateState, "downloaded")
```
Sources: [desktop/src/main/updater.ts:163-184](), [desktop/src/ui/components/desktop-notices.tsx:168-173]()

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `initializeUpdater` | `main/updater.ts` | Attaches listeners to `autoUpdater` and sets the architecture channel. |
| `checkForUpdates` | `main/updater.ts` | Triggers the asynchronous check; handles 404 errors for missing metadata. |
| `getUpdateArchitectureName` | `main/update-support.ts` | Maps `process.arch` (e.g., `x64`, `arm64`) to update channel suffixes. |
| `enrichReleaseNotes` | `main/updater.ts` | Fetches high-fidelity release data from GitHub API. |
| `DesktopNotices` | `ui/components/desktop-notices.tsx` | The primary React component for user interaction with the update system. |

Sources: [desktop/src/main/updater.ts:99](), [desktop/src/main/updater.ts:144](), [desktop/src/main/update-support.ts:1-10](), [desktop/src/ui/components/desktop-notices.tsx:49]()

---

# Page: Infrastructure & CI/CD

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/package-check.yml
- .github/workflows/package.yml
- .github/workflows/pr-check.yml
- .github/workflows/pr-template.yml
- .github/workflows/release.yml
- backend/tests/agent_runtime/runner/test_session_runner_persistence.py
- desktop/tests/main/runtime-smoke.mjs
- release-please-config.json

</details>



This section provides a high-level overview of the OpenFic release pipeline, automated testing strategies, and the containerization infrastructure. The project utilizes a monorepo structure, requiring coordinated workflows to build backend (Python/FastAPI), frontend (React/Vite), and desktop (Electron) artifacts.

For detailed documentation on specific workflows and test suites, see the following child pages:
*   [Release Pipeline & CI Workflows](#8.1) — Covers `release-please` automation, artifact building, and commit conventions.
*   [Testing Infrastructure](#8.2) — Covers `pytest` backend suites, `Playwright` E2E tests, and desktop smoke tests.

## CI/CD Pipeline Overview

OpenFic uses GitHub Actions to manage the lifecycle of the application, from pull request validation to multi-platform releases. The pipeline is divided into three main stages: validation, packaging, and release.

### Workflow Orchestration

The system uses specific triggers to ensure code quality and automate versioning:

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `PR Check` | `pull_request` | Lints, type checks, and runs unit/integration tests for affected components. |
| `Package Check` | `pull_request` | Verifies that Docker images, Python wheels, and Desktop installers build correctly. |
| `Release` | `push` to `main` | Uses `release-please` to manage versioning and generate changelogs. |
| `Package` | `push` tags (`v*`) | Builds and publishes final artifacts to PyPI, GHCR, and GitHub Releases. |

**Sources:**
*   [.github/workflows/pr-check.yml:1-6]()
*   [.github/workflows/package-check.yml:1-6]()
*   [.github/workflows/release.yml:1-5]()
*   [.github/workflows/package.yml:1-5]()

### Release Automation
OpenFic implements `release-please` to automate versioning across the monorepo. It synchronizes versions in `backend/pyproject.toml`, `frontend/package.json`, and `desktop/package.json` based on Conventional Commits.

**Sources:**
*   [release-please-config.json:17-40]()
*   [.github/workflows/pr-template.yml:25-46]()

---

## Build & Artifact Infrastructure

The build system produces three primary distribution formats: a Python Package (PyPI), a Docker Image (GHCR), and Desktop Installers (Windows/macOS/Linux).

### Code Entity to Artifact Mapping

The following diagram illustrates how source directories are processed into distributable artifacts through the CI pipeline.

```mermaid
graph TD
    subgraph "Source Space"
        B["backend/"]
        F["frontend/"]
        D["desktop/"]
    end

    subgraph "Build Process"
        UV["uv build"]
        PNPM["pnpm build"]
        EB["electron-builder"]
        DB["docker buildx"]
    end

    subgraph "Artifact Space"
        WHL["openfic-*.whl (PyPI)"]
        IMG["ghcr.io/openfic:latest (Docker)"]
        EXE["OpenFic-Setup.exe (Desktop)"]
    end

    B --> UV
    F --> PNPM
    PNPM --> WHL
    UV --> WHL
    WHL --> DB
    DB --> IMG
    PNPM --> EB
    EB --> EXE
    
    style WHL stroke-dasharray: 5 5
    style IMG stroke-dasharray: 5 5
    style EXE stroke-dasharray: 5 5
```

**Sources:**
*   [.github/workflows/package.yml:67-75]() (Frontend build)
*   [.github/workflows/package.yml:140-142]() (Backend `uv build`)
*   [.github/workflows/package.yml:190-199]() (Docker build-push)
*   [.github/workflows/package-check.yml:164-166]() (Electron-builder)

---

## Testing Infrastructure

Testing is categorized into unit tests, integration tests, and smoke tests to ensure stability across the distributed architecture.

### Backend & Integration Testing
The backend uses `pytest` with `pytest-asyncio` for asynchronous testing. A critical component is the `isolated_db` fixture, which sets up an in-memory SQLite database using `StaticPool` to allow for rapid, isolated testing of ORM models and the `SessionRunner` persistence logic.

**Sources:**
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:97-112]() (`isolated_db` fixture)
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:154-179]() (Integration test example)

### Desktop Runtime Smoke Tests
Because the desktop application bundles a portable Python environment, the CI pipeline includes a specialized `runtime-smoke.mjs` test. This script:
1.  Downloads/extracts `Portable Python` via `ensurePortablePython`.
2.  Installs the generated `.whl` artifact using `uv`.
3.  Launches the `startLocalOpenFicBackend` to verify API availability.

**Sources:**
*   [desktop/tests/main/runtime-smoke.mjs:79-88]()
*   [.github/workflows/package-check.yml:159-163]()

### Test Component Relationship

This diagram bridges the test suites (Natural Language) to the code entities they exercise.

```mermaid
graph LR
    subgraph "Test Suites"
        PYT["Pytest Suite"]
        SMK["Desktop Smoke Test"]
        PRC["PR Check"]
    end

    subgraph "Code Entities"
        SR["SessionRunner"]
        DB["app.storage.database"]
        EPP["ensurePortablePython"]
        RUF["ruff / pyright"]
    end

    PYT -- "validates" --> SR
    PYT -- "mocks" --> DB
    SMK -- "calls" --> EPP
    PRC -- "executes" --> RUF

    classDef entity font-family:monospace;
    class SR,DB,EPP,RUF entity;
```

**Sources:**
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:24-25]()
*   [desktop/tests/main/runtime-smoke.mjs:8]()
*   [.github/workflows/pr-check.yml:91-96]()

For details on test fixtures and Playwright configuration, see [Testing Infrastructure](#8.2).

---

# Page: Release Pipeline & CI Workflows

# Release Pipeline & CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- .github/workflows/package-check.yml
- .github/workflows/package.yml
- .github/workflows/pr-check.yml
- .github/workflows/pr-template.yml
- .github/workflows/release.yml
- CONTRIBUTING.md
- README.md
- README_EN.md
- backend/README.md
- backend/tests/agent_runtime/runner/test_session_runner_persistence.py
- demo.png
- desktop/README.md
- desktop/tests/main/runtime-smoke.mjs
- docs/develop/commit-conventions.md
- frontend/README.md
- frontend/src/components/circular-progress.tsx
- release-please-config.json

</details>



OpenFic utilizes a multi-stage CI/CD pipeline to automate versioning, artifact generation, and quality assurance. The system relies on **Conventional Commits** to drive automated releases via `release-please`, while GitHub Actions handles cross-platform builds for Docker, PyPI, and Electron desktop binaries.

## Release Automation (`release-please`)

The project uses `google-github-actions/release-please-action` to manage versioning and changelogs. It operates based on a manifest file and a configuration that tracks versions across the backend, frontend, and desktop components.

### Manifest and Configuration
The release process is governed by two primary files:
*   `.release-please-manifest.json`: Tracks the current version of the project [release-please-config.json:24-24]().
*   `release-please-config.json`: Defines how different files are updated. It synchronizes versions across `frontend/package.json`, `desktop/package.json`, and `backend/pyproject.toml` [release-please-config.json:22-38]().

### Sync Workflow
When a release PR is generated, the `Release` workflow automatically updates the `backend/uv.lock` file to ensure the lockfile version matches the new package version before the PR is merged [.github/workflows/release.yml:42-67]().

Sources: [.github/workflows/release.yml:15-67](), [release-please-config.json:1-41]()

## Build & Package Pipeline (`package.yml`)

The `Package` workflow is triggered by version tags (e.g., `v1.0.0`) and produces the official distribution artifacts.

### 1. Frontend Build
Builds the React application using `pnpm`. The version is injected via the `OPENFIC_BUILD_VERSION` environment variable [.github/workflows/package.yml:67-71]().

### 2. PyPI Distribution
Builds the Python backend package using `uv`. A normalization script processes `backend/uv.lock` to generate a cache key that excludes the local version string, ensuring stable CI caching [.github/workflows/package.yml:110-132](). The resulting `.whl` and source distributions are published to PyPI [.github/workflows/package.yml:153-157]().

### 3. Docker Images
Builds multi-arch images (`linux/amd64`, `linux/arm64`) using `docker/build-push-action`. Images are tagged with `:latest`, `:${VERSION}`, and `:${MAJOR_MINOR}` [.github/workflows/package.yml:182-198]().

### 4. Desktop Artifacts
Builds native binaries for Windows, macOS, and Linux using `electron-builder`. This job depends on the successful completion of the frontend and Python package builds [.github/workflows/package.yml:209-210]().

### Artifact Flow Diagram

```mermaid
graph TD
    Tag["Git Tag (v*)"] --> Context["Job: Context (Metadata)"]
    Context --> FE["Job: Build Frontend"]
    Context --> Docker["Job: Docker Multi-arch"]
    FE --> PyPI["Job: Build & Publish PyPI"]
    PyPI --> Desktop["Job: Build Desktop (Electron)"]
    FE --> Desktop
    
    subgraph "Desktop Artifacts"
        Desktop --> Win["OpenFic-Setup.exe (x64/arm64)"]
        Desktop --> Mac["OpenFic.dmg / .zip (Intel/Apple)"]
        Desktop --> Lin["OpenFic.AppImage / .tar.gz"]
    end
```
Sources: [.github/workflows/package.yml:1-210]()

## CI Checks & Quality Gate

Every Pull Request undergoes a series of automated checks to ensure code integrity and buildability.

### PR Template & Convention Validation
The `PR Template Check` workflow enforces the **Conventional Commits** standard. It validates:
*   **Title Format**: Must match `^(feat|fix|build|chore|ci|docs|style|refactor|perf|test)(\([^)]+\))?!?: .+` [.github/workflows/pr-template.yml:26-30]().
*   **Description**: Ensures the "Change Description" section is not empty [.github/workflows/pr-template.yml:32-37]().
*   **Change Type**: Requires at least one checkbox to be selected in the PR body [.github/workflows/pr-template.yml:39-41]().

### Package Verification (`package-check.yml`)
This workflow performs "dry-run" builds for all platforms to prevent regression:
*   **Frontend**: Executes `pnpm build` [.github/workflows/package-check.yml:38-40]().
*   **Python**: Executes `uv build` [.github/workflows/backend-check.yml:67-69]().
*   **Desktop Smoke Test**: On macOS, it launches the built Electron app and attempts to start the local backend using the newly built wheel to verify runtime integrity [.github/workflows/package-check.yml:159-163]().
*   **Archive Verification**: Uses `7z`, `tar`, and `hdiutil` to verify the integrity of generated installers [.github/workflows/package-check.yml:167-198]().

### Desktop Runtime Smoke Test Logic
The `smokeTestRuntime` function in `runtime-smoke.mjs` simulates a clean installation:
1.  Creates a temporary `userData` directory [desktop/tests/main/runtime-smoke.mjs:68-75]().
2.  Bootstraps a Python virtual environment [desktop/tests/main/runtime-smoke.mjs:83-84]().
3.  Installs the OpenFic wheel using `uv` [desktop/tests/main/runtime-smoke.mjs:85-85]().
4.  Invokes `startLocalOpenFicBackend` to confirm the FastAPI server reaches a ready state [desktop/tests/main/runtime-smoke.mjs:87-89]().

Sources: [.github/workflows/package-check.yml:1-198](), [.github/workflows/pr-template.yml:1-46](), [desktop/tests/main/runtime-smoke.mjs:67-109]()

## Commit Conventions

OpenFic follows the **Conventional Commits 1.0.0** specification to enable automated changelog generation [docs/develop/commit-conventions.md:1-3]().

| Type | Description |
| :--- | :--- |
| `feat` | A new feature [docs/develop/commit-conventions.md:25-25]() |
| `fix` | A bug fix [docs/develop/commit-conventions.md:26-26]() |
| `build` | Changes that affect the build system or external dependencies [docs/develop/commit-conventions.md:27-27]() |
| `chore` | Other changes that don't modify src or test files [docs/develop/commit-conventions.md:28-28]() |
| `ci` | Changes to CI configuration files and scripts [docs/develop/commit-conventions.md:29-29]() |
| `refactor` | A code change that neither fixes a bug nor adds a feature [docs/develop/commit-conventions.md:32-32]() |

Sources: [docs/develop/commit-conventions.md:1-35]()

## Data Flow: Code to Artifact

The following diagram maps CI components to the specific code entities they interact with during the build process.

```mermaid
graph LR
    subgraph "Source Entities"
        PYP["backend/pyproject.toml"]
        UVL["backend/uv.lock"]
        PJS["frontend/package.json"]
        EBC["desktop/electron-builder.yml"]
    end

    subgraph "CI Workflows"
        RP["release-please-action"]
        UVB["uv build"]
        EB["electron-builder"]
    end

    subgraph "Outputs"
        WHL["Python Wheel (.whl)"]
        APP["Desktop App (.exe/.dmg)"]
    end

    RP -- "Updates Version" --> PYP
    RP -- "Updates Version" --> PJS
    UVL -- "Dependency Lock" --> UVB
    PYP -- "Metadata" --> UVB
    UVB -- "Bundles Backend" --> WHL
    WHL -- "Embedded in" --> EB
    EBC -- "Configures" --> EB
    EB -- "Generates" --> APP
```
Sources: [release-please-config.json:22-38](), [.github/workflows/package.yml:142-142](), [.github/workflows/package.yml:226-226](), [desktop/tests/main/runtime-smoke.mjs:85-85]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/package-check.yml
- .github/workflows/pr-check.yml
- .github/workflows/pr-template.yml
- backend/app/agent_runtime/persistence/persister.py
- backend/app/agent_runtime/tools/base.py
- backend/tests/agent_runtime/conftest.py
- backend/tests/agent_runtime/persistence/test_persister.py
- backend/tests/agent_runtime/runner/test_session_runner_persistence.py
- backend/tests/agent_runtime/runner/test_subagent_runner.py
- backend/tests/agent_runtime/test_checkpoint_maintenance.py
- backend/tests/agent_runtime/test_orchestrator_graph.py
- backend/tests/conftest.py
- backend/tests/storage/test_revision_cascade.py
- backend/tests/storage/test_revision_content_backfill.py
- backend/tests/storage/test_revision_orphan_cleanup.py
- desktop/tests/main/runtime-smoke.mjs
- frontend/.gitignore
- frontend/e2e/approval-resume.spec.ts
- frontend/e2e/cancel-flow.spec.ts
- frontend/e2e/compaction.spec.ts
- frontend/e2e/helpers.ts
- frontend/e2e/queueing.spec.ts
- frontend/playwright.config.ts
- frontend/tsconfig.e2e.json
- frontend/tsconfig.json
- frontend/tsconfig.node.json

</details>



The OpenFic testing infrastructure spans three primary domains: backend unit and integration testing via `pytest`, frontend end-to-end (E2E) testing via Playwright, and desktop runtime smoke testing. The suite is designed to ensure data integrity across the LangGraph agent runtime, SQLite storage layer, and the Electron-based distribution.

## Backend Testing Framework

The backend uses `pytest` and `pytest-asyncio` to validate the FastAPI application, background workers, and agent runtime.

### Conftest & Fixtures
The root configuration in `backend/tests/conftest.py` manages the lifecycle of the test database and the FastAPI application instance.

*   **Database Isolation**: Tests use a module-scoped SQLite in-memory engine `[backend/tests/conftest.py:143-154]()`. Isolation between individual tests is achieved through connection-level transactions: each test starts a transaction and rolls it back upon completion `[backend/tests/conftest.py:172-189]()`.
*   **Fast Checkpoint Mocking**: The `fast_checkpoint_sqlite` fixture patches `sqlite3.connect` to set `PRAGMA synchronous = OFF`, significantly reducing FS latency during agent checkpointing tests `[backend/tests/conftest.py:65-74]()`.
*   **Prompt Isolation**: The `isolated_prompts_dir` fixture copies the production YAML prompts to a temporary directory for each test, preventing side effects on the repository's prompt definitions `[backend/tests/conftest.py:193-208]()`.

### Test Model Registry
Because the codebase relies on `sqlmodel` (a wrapper around SQLAlchemy and Pydantic), all models must be explicitly registered before the metadata is generated for the test database. This is handled by `register_sqlmodel_models()` `[backend/tests/conftest.py:145-145]()`.

### Async Test Patterns
Most backend tests utilize `pytest.mark.asyncio` and custom factories. For instance, `test_subagent_runner.py` defines a `db_session_factory` fixture that pre-seeds a project, volume, and chapter to verify subagent model resolution logic `[backend/tests/agent_runtime/runner/test_subagent_runner.py:37-77]()`.

### Data Flow: Backend Test Execution
| Component | Responsibility |
| :--- | :--- |
| `db_engine` | Creates `sqlite+aiosqlite:///:memory:` engine and runs `SQLModel.metadata.create_all` `[backend/tests/conftest.py:143-154]()`. |
| `client` | Provides an `httpx.AsyncClient` pointing to a FastAPI app with `get_session` overridden to use the per-test transaction `[backend/tests/conftest.py:166-191]()`. |
| `register_exception_handlers` | Ensures test client receives the same JSON error responses as the production API `[backend/tests/conftest.py:121-121]()`. |

**Sources**: `[backend/tests/conftest.py:1-220]()`, `[backend/tests/agent_runtime/runner/test_subagent_runner.py:1-222]()`

---

## Frontend End-to-End (E2E) Testing

Frontend testing is powered by Playwright and focuses on complex state transitions in the AI Assistant sidebar and editor.

### Key E2E Test Scenarios
*   **Approval-Resume**: Validates the human-in-the-loop flow where an agent pauses for tool approval and resumes execution after user interaction `[frontend/e2e/approval-resume.spec.ts]()`.
*   **Cancel-Flow**: Ensures that interrupting an agent session correctly stops the ZMQ background worker and cleans up the UI state `[frontend/e2e/cancel-flow.spec.ts]()`.
*   **Queueing**: Tests the behavior of multiple agent requests, ensuring they are processed sequentially by the `BackgroundSupervisor`.
*   **Compaction**: Validates the UI's ability to handle context compaction events, where the assistant sidebar collapses older message history into a summary `[frontend/e2e/compaction.spec.ts]()`.
*   **Question Panel**: Tests the `ClarificationSpecialPanel` to ensure subagent questions are rendered correctly and block execution until answered.

### Playwright Configuration
The frontend uses a dedicated `playwright.config.ts` and `tsconfig.e2e.json` `[frontend/tsconfig.json:6-6]()`. The E2E suite typically runs against a local dev server or a production build of the Vite application.

**Sources**: `[frontend/tsconfig.json:1-15]()`, `[frontend/tsconfig.node.json:1-29]()`

---

## Desktop Runtime Smoke Tests

To ensure the portability of the Electron application, the project includes a runtime smoke test executed during CI.

### `runtime-smoke.mjs`
This script simulates a fresh installation of the OpenFic desktop application:
1.  **Portable Python Bootstrap**: Calls `ensurePortablePython` to set up a local Python environment in a temporary directory `[desktop/tests/main/runtime-smoke.mjs:79-79]()`.
2.  **Package Installation**: Uses `uv` to install the backend wheel (`.whl`) artifact built during the CI pipeline `[desktop/tests/main/runtime-smoke.mjs:84-85]()`.
3.  **Backend Startup**: Launches the FastAPI server via `startLocalOpenFicBackend` and verifies it reaches a healthy state `[desktop/tests/main/runtime-smoke.mjs:87-89]()`.
4.  **Cleanup**: Forcefully kills the backend process and removes the temporary user data directory `[desktop/tests/main/runtime-smoke.mjs:99-108]()`.

**Sources**: `[desktop/tests/main/runtime-smoke.mjs:1-117]()`, `[.github/workflows/package-check.yml:159-163]()`

---

## Storage & Maintenance Testing

Specific suites validate the SQLite storage layer's robustness, particularly regarding the agent checkpointer and revision history.

### Checkpoint Maintenance
Tests in `test_checkpoint_maintenance.py` verify the SQLite WAL and auto-vacuum settings:
*   **Incremental Vacuum**: Ensures `PRAGMA auto_vacuum = INCREMENTAL` (value `2`) is set for new and migrated databases `[backend/tests/agent_runtime/test_checkpoint_maintenance.py:18-36]()`.
*   **Page Reclamation**: Validates that `incremental_vacuum_checkpoint_database` successfully reclaims free pages after large deletions `[backend/tests/agent_runtime/test_checkpoint_maintenance.py:73-98]()`.

### Revision Lifecycle
*   **Cascade Deletion**: `test_revision_cascade.py` ensures that deleting a project or task correctly removes associated `Revision`, `Commit`, and `RevisionChapterSnapshot` records `[backend/tests/storage/test_revision_cascade.py:105-144]()`.
*   **Orphan Cleanup**: `test_revision_orphan_cleanup.py` validates `cleanup_orphaned_revision_data`, which removes dangling snapshots whose parent revisions or projects no longer exist `[backend/tests/storage/test_revision_orphan_cleanup.py:55-98]()`.
*   **Content Backfill**: `test_revision_content_backfill.py` tests the migration of long text content from inline columns to the `RevisionContentBlob` table for deduplication `[backend/tests/storage/test_revision_content_backfill.py:36-94]()`.

### Entity Mapping: Revision Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Deletes Project"]
        B["Agent Creates Checkpoint"]
    end

    subgraph "Code Entity Space (app.storage)"
        A --> C["delete_revision_data_by_project()"]
        C --> D["Revision (ORM Model)"]
        D -- "Cascade" --> E["Commit"]
        D -- "Cascade" --> F["RevisionChapterSnapshot"]
        
        B --> G["AsyncSqliteSaver"]
        G --> H["checkpoints.db"]
        H --> I["migrate_checkpoint_database_to_incremental()"]
    end
```
**Sources**: `[backend/tests/storage/test_revision_cascade.py:17-20]()`, `[backend/tests/storage/test_revision_orphan_cleanup.py:21-21]()`, `[backend/tests/agent_runtime/test_checkpoint_maintenance.py:6-11]()`

---

## Continuous Integration (CI) Integration

The testing infrastructure is orchestrated via GitHub Actions:

*   **PR Check (`pr-check.yml`)**: Runs `pytest` for the backend, `lint`/`type-check` for the frontend, and builds the desktop application on every pull request `[.github/workflows/pr-check.yml:91-102]()`.
*   **Package Check (`package-check.yml`)**: Performs the heavy-duty builds and the macOS/Windows smoke tests. It verifies the integrity of the generated archives (ZIP, TAR.GZ, DMG) `[.github/workflows/package-check.yml:164-198]()`.
*   **PR Template Check**: A bash script ensures PR descriptions contain actual content and follow Conventional Commits `[.github/workflows/pr-template.yml:21-46]()`.

### CI Workflow Architecture
```mermaid
graph LR
    subgraph "CI Pipelines"
        PR["pr-check.yml"]
        PKG["package-check.yml"]
    end

    subgraph "Test Suites"
        PR --> PY["uv run pytest"]
        PR --> FE["pnpm type-check"]
        PKG --> SMOKE["runtime-smoke.mjs"]
        PKG --> BUILD["electron-builder"]
    end

    subgraph "Artifacts"
        PY --> COV["Coverage Report"]
        BUILD --> WHL["backend.whl"]
        BUILD --> EXE["OpenFic-Setup.exe"]
    end
```
**Sources**: `[.github/workflows/pr-check.yml:1-185]()`, `[.github/workflows/package-check.yml:1-211]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .release-please-manifest.json
- CHANGELOG.md
- backend/app/agent_runtime/context/compaction/service.py
- backend/app/agent_runtime/context/compaction/window.py
- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/fork.py
- backend/app/agent_runtime/graph/orchestrator/graph.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/plan/service.py
- backend/app/agent_runtime/runner/checkpointer.py
- backend/app/agent_runtime/runner/session_runner.py
- backend/app/agent_runtime/runner/subagent_runner.py
- backend/app/agent_runtime/tools/impls/interaction/ask_user.py
- backend/app/agent_runtime/tools/impls/plan/write_plan.py
- backend/app/api/routers/agent_runtime.py
- backend/app/api/routers/background.py
- backend/app/api/routers/health.py
- backend/app/api/routers/settings.py
- backend/app/api/schemas/agent.py
- backend/app/api/schemas/setting.py
- backend/app/background/jobs/definitions/session_title.py
- backend/app/background/jobs/repos.py
- backend/app/background/jobs/service.py
- backend/app/background/runtime/supervisor.py
- backend/app/background/runtime/worker.py
- backend/app/cli.py
- backend/app/models/adapters/__init__.py
- backend/app/models/catalog/service.py
- backend/app/models/clients/model_factory.py
- backend/app/models/entities/model_provider.py
- backend/app/models/registry.py
- backend/app/models/services/model_provider_service.py
- backend/app/retrieval/engine.py
- backend/justfile
- backend/pyproject.toml
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/context/test_compaction_primitives.py
- backend/tests/agent_runtime/context/test_compaction_service.py
- backend/tests/agent_runtime/plan/test_service.py
- backend/tests/agent_runtime/test_checkpointer.py
- backend/tests/agent_runtime/test_model_factory.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/test_session_runner.py
- backend/tests/agent_runtime/tools/test_ask_user.py
- backend/tests/agent_runtime/tools/test_plan_tools.py
- backend/tests/agent_runtime/tools/test_search_chapters.py
- backend/tests/api/test_agent.py
- backend/tests/api/test_health.py
- backend/tests/api/test_model_providers.py
- backend/tests/api/test_retrieval_index.py
- backend/tests/api/test_settings.py
- backend/tests/background/test_background_jobs.py
- backend/tests/background/test_retrieval_chapter_index_batch.py
- backend/tests/background/test_supervisor_socket_bridge.py
- backend/tests/models/test_model_provider_catalog_service.py
- backend/tests/models/test_model_provider_service.py
- backend/tests/models/test_model_registry.py
- backend/tests/retrieval/test_service.py
- backend/tests/test_cli.py
- backend/uv.lock
- desktop/package.json
- desktop/src/main/ipc.ts
- desktop/src/preload/preload.mts
- desktop/src/shared/ipc.ts
- desktop/src/ui/app.tsx
- desktop/src/ui/components/header.tsx
- desktop/src/ui/global.d.ts
- desktop/src/ui/locales/en.json
- desktop/src/ui/locales/zh-CN.json
- desktop/src/ui/pages/setup/page.tsx
- desktop/src/ui/pages/setup/setup.css
- desktop/src/ui/styles.css
- frontend/e2e/question-panel-collapse.spec.ts
- frontend/package.json
- frontend/src/features/assistant/components/agent/agent-markdown-content.tsx
- frontend/src/features/assistant/components/agent/agent-messages.tsx
- frontend/src/features/assistant/components/agent/agent-sidebar.tsx
- frontend/src/features/assistant/components/agent/agent-special-panels-state.ts
- frontend/src/features/assistant/components/agent/agent-status-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/blocks/reasoning/agent-thinking-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/messages/special/agent-output-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/panels/clarification-special-panel.tsx
- frontend/src/features/assistant/components/agent/message-blocks/panels/special-panel-shell.tsx
- frontend/src/features/assistant/components/agent/virtualized-message-content.css
- frontend/src/features/assistant/components/agent/virtualized-message-content.tsx
- frontend/src/features/assistant/components/assistant-sidebar.css
- frontend/src/features/assistant/components/assistant-sidebar.tsx
- frontend/src/features/assistant/hooks/use-agent-session.ts
- frontend/src/features/assistant/hooks/use-subagent-session.ts
- frontend/src/features/settings/components/editor-settings.tsx
- frontend/src/features/settings/lib/provider-utils.ts
- frontend/src/features/settings/lib/settings-api.ts
- frontend/src/features/settings/lib/settings.types.ts
- frontend/src/features/writing/components/chapter-editor.tsx
- frontend/src/features/writing/lib/editor-config.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/lib/agent.types.ts
- frontend/src/lib/api-client.ts
- frontend/src/styles/overrides/tiptap.css

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout OpenFic. It serves as a technical reference for engineers to map natural language concepts to their underlying code entities.

## 1. Agent Runtime Concepts

The Agent Runtime is the orchestration layer responsible for managing AI interactions, tool execution, and state persistence.

### Agent Definition & Types
*   **Agent Definition**: A YAML-based configuration that defines an agent's identity (icon, color), system prompts, and available tool categories. Built-in agents include `writer`, `reviewer`, and `composer` [backend/app/api/routers/agent_runtime.py:18-18]().
*   **Main Agent**: The primary entry point for a user session, typically the `build` agent [backend/app/api/routers/agent_runtime.py:165-165]().
*   **Subagent**: A specialized agent dispatched by the Main Agent to handle specific sub-tasks (e.g., searching world info). Managed via `SubagentRunner` [backend/app/api/routers/agent_runtime.py:49-49]().

### Execution & State
*   **Session**: A continuous conversation thread between a user and an agent, identified by a `session_id` [backend/app/api/routers/agent_runtime.py:169-169]().
*   **Checkpoint**: A persisted snapshot of the LangGraph state, allowing for session recovery, rollbacks, and forks. Stored in `checkpoints.db` [backend/tests/api/test_agent.py:53-54]().
*   **Interrupt**: A pause in agent execution requiring human intervention, such as a `ToolApproval` or a `Clarification` request [backend/app/api/routers/agent_runtime.py:64-74]().
*   **Compaction**: The process of summarizing or pruning conversation history to fit within LLM context limits [backend/app/api/routers/agent_runtime.py:25-25]().

### Natural Language to Code Entity Map: Agent Flow
This diagram maps the logical agent lifecycle to the internal classes and API schemas.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User sends a message"]
        AgentThink["Agent decides to use a tool"]
        UserApprove["User approves tool execution"]
    end

    subgraph "Code Entity Space"
        API_Msg["POST /agent/sessions/{id}/message"]
        Schema_Req["AgentSendMessageRequest"]
        Runner["SessionRunner.run()"]
        Registry["RunRegistry"]
        Interrupt["AgentInterruptResumeRequest"]
        
        API_Msg --> Schema_Req
        Schema_Req --> Runner
        Runner --> Registry
        Registry -- "Wait for Human-in-the-loop" --> Interrupt
    end

    UserMsg --> API_Msg
    AgentThink --> Registry
    UserApprove --> Interrupt
```
**Sources:** [backend/app/api/routers/agent_runtime.py:68-74](), [backend/app/agent_runtime/runner/session_runner.py:1-20](), [backend/app/agent_runtime/runner/run_registry.py:1-20]()

---

## 2. LLM & Model Provider System

OpenFic abstracts various LLM providers through a unified factory pattern.

*   **Model Provider**: A service (OpenAI, Anthropic, DeepSeek, etc.) that hosts LLMs. Managed by `ModelProviderService` [backend/app/models/services/model_provider_service.py:1-20]().
*   **Model Config**: A structure containing parameters like `temperature`, `top_p`, and `reasoning_effort` used to instantiate a model [backend/app/models/clients/model_factory.py:31-47]().
*   **Reasoning Effort**: A normalized parameter (`low`, `medium`, `high`) used for models with internal reasoning capabilities like DeepSeek Reasoner or OpenAI o1 [backend/app/models/clients/model_factory.py:78-84]().
*   **Tiktoken Bundling**: Offline encoding support for token counting, initialized via `seed_bundled_encodings` [backend/app/models/clients/model_factory.py:8-8]().

### Model Provider Mapping
| Term | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| Provider Record | `ModelProvider` | Database entity for API keys/URLs [backend/app/models/entities/model_provider.py:1-20]() |
| Model Factory | `create_chat_model` | Returns a LangChain `Runnable` [backend/app/models/clients/model_factory.py:137-137]() |
| Reasoning Patch | `patch_deepseek_reasoning_payload` | Handles provider-specific API quirks [backend/app/models/clients/model_params.py:1-20]() |

**Sources:** [backend/app/models/clients/model_factory.py:31-157](), [backend/app/models/services/model_provider_service.py:1-20]()

---

## 3. Desktop & Infrastructure

Concepts specific to the Electron-based distribution and monorepo management.

*   **Portable Python**: A self-contained Python environment downloaded and managed by the desktop app [desktop/package.json:35-39]().
*   **Instance**: A specific workspace directory containing a database and configuration, isolated from other instances.
*   **IPC (Inter-Process Communication)**: The bridge between Electron's Main process and the Renderer process, defined in `preload.mts` and `ipc.ts` [desktop/src/preload/preload.mts:1-10](), [desktop/src/main/ipc.ts:1-10]().
*   **Release-Please**: The automated versioning and changelog system used in the CI/CD pipeline [CHANGELOG.md:1-10](), [.release-please-manifest.json:1-3]().

### System Architecture Diagram
Mapping the three-tier architecture to specific project directories and communication protocols.

```mermaid
graph LR
    subgraph "Desktop Shell (desktop/)"
        Electron["Electron Main"]
        IPC["IPC Handler (ipc.ts)"]
    end

    subgraph "Frontend (frontend/)"
        React["React UI"]
        Zustand["Zustand Store"]
    end

    subgraph "Backend (backend/)"
        FastAPI["FastAPI App"]
        LangGraph["LangGraph Engine"]
        SQLite["SQLite (app.db)"]
    end

    React -- "Socket.IO / REST" --> FastAPI
    Electron -- "Spawn Process" --> FastAPI
    React -- "window.openficDesktop" --> IPC
    FastAPI -- "SQLAlchemy" --> SQLite
    LangGraph -- "Checkpointer" --> SQLite
```
**Sources:** [frontend/package.json:1-20](), [backend/pyproject.toml:1-30](), [desktop/package.json:1-20]()

---

## 4. Writing & Editor Domain

Domain-specific terms for the fiction writing workflow.

*   **World Book (Workspace)**: A collection of "World Info" entries (lore, settings) and "Characters" [frontend/src/i18n/locales/en.json:70-71]().
*   **Chapter Snapshot**: A versioned copy of a chapter's content stored during an agent run, mapped via `RevisionChapterSnapshot` [backend/tests/api/test_agent.py:43-43]().
*   **Writing Draft**: The local-first, unsaved state of the editor before it is committed to the database.
*   **Skill**: A reusable prompt snippet or tool capability that can be "injected" into an agent's context [backend/app/api/routers/agent_runtime.py:140-141]().

**Sources:** [frontend/src/i18n/locales/en.json:120-175](), [backend/app/api/routers/agent_runtime.py:100-144]()