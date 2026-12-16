# Page: ArcReel Overview

# ArcReel Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CLAUDE.md
- CONTEXT.md
- README.en.md
- README.md
- docs/adr/0070-prompt-forms-and-single-rendering-exit.md
- docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md
- docs/adr/0083-generation-queue-stays-in-house-for-now.md
- docs/assets/sponsors/fluxion-ai.png
- docs/assets/sponsors/metaso.png
- docs/readme-assets.md
- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py
- tests/unit/lib/i18n/test_i18n_consistency.py
- website/.gitignore
- website/.node-version
- website/docs/dev/_category_.json
- website/docs/dev/architecture.md
- website/docs/guide/_category_.json
- website/docs/guide/getting-started.md
- website/docs/ops/_category_.json
- website/i18n/en/docusaurus-plugin-content-docs/current/dev/architecture.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/getting-started.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/workflows.md
- website/i18n/translation.lock.json

</details>



ArcReel is an open-source, self-hosted AI video creation platform designed to transform novels, scripts, or product briefs into short videos [README.md:13-16](). It provides an end-to-end production pipeline—covering content analysis, asset management, script planning, media generation, billing tracking, and project export—managed through a unified web interface [README.md:76-81]().

For installation, prerequisites, and first-run configuration, see [Getting Started](#1.1). For details on layering and the on-disk layout, see [System Architecture](#1.2). For design decisions, consult [Architecture Decision Records](#1.3).

## Core Purpose and Workflow

The primary objective of ArcReel is to bridge the gap between raw textual narratives and cinematic output by orchestrating specialized AI models across structured creative workflows [README.md:74-81]().

### High-Level Workflow
1.  **Analysis & Planning**: AI agents analyze source text or product briefs to produce structured episode scripts and project overviews [README.md:87-89]().
2.  **Asset Generation**: Creation of consistent characters, scenes, props, and product reference images [README.md:88]().
3.  **Scripting & Prompts**: Detailed storyboard segmentation or reference-video unit generation with review gates [README.md:89-90]().
4.  **Media Generation**: Asynchronous task execution for images, grid storyboards, video clips, and narration audio [README.md:91-92]().
5.  **Composition & Export**: Final presentation read models, composition via `ffmpeg`, or export to professional NLEs like Jianying/CapCut [README.md:81](), [server/routers/projects.py:75-78]().

Sources: [README.md:74-82](), [server/routers/projects.py:75-78]()

## Three-Tier Architecture

ArcReel implements a strict three-tier architecture separating delivery, domain logic, and frontend interaction [AGENTS.md:3]().

### 1. Frontend (`frontend/`)
A React 19 single-page application (SPA) providing the Studio workspace and agent copilot UI [README.md:3](), [frontend/src/api.ts:1-6](). It communicates with the backend via REST endpoints and real-time Server-Sent Events (SSE) streams [frontend/src/api.ts:110-120]().

### 2. Backend (`server/`)
A FastAPI server managing request routing, authentication, project events, and hosting the Claude Agent SDK integration within `server/agent_runtime/` [AGENTS.md:3](), [server/app.py:48-80]().

### 3. Core Domain (`lib/`)
The foundational engine containing project management (`lib/project/`), the asynchronous generation queue (`lib/generation/`), media backends (`lib/backends/`), and script generation logic (`lib/script/`) [AGENTS.md:3]().

### System Mapping: Natural Language to Code Entities

**Code Entity Bridge: Core Services**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["Project Storage"]
        B["AI Agent Brain"]
        C["Task Scheduling"]
        D["Media Generation"]
    end

    subgraph "Code-Entity-Space"
        A1["ProjectManager"]
        B1["AssistantService"]
        C1["GenerationQueue"]
        D1["MediaGenerator"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"manages"| PJSON["project.json"]
    B1 -->|"drives"| SDK["Claude-Agent-SDK"]
    C1 -->|"schedules"| TBL["Task-Table-SQLAlchemy"]
    D1 -->|"dispatches"| BKD["Text/Image/Video/Audio Backends"]
```
Sources: [server/app.py:48-85](), [server/agent_runtime/service.py:1-20]()

**Code Entity Bridge: Generation Flow**
```mermaid
graph LR
    subgraph "Request-Flow"
        R["POST /api/v1/generate/..."] --> S["generate.py"]
        S --> Q["GenerationQueue.enqueue()"]
    end

    subgraph "Worker-Execution"
        W["GenerationWorker"] -->|"claims"| T["TaskItem"]
        T --> MG["execute_generation_task()"]
        MG --> B["backend_assembly"]
    end
```
Sources: [server/routers/generate.py:1-30](), [server/services/tasks/generation_tasks.py:1-35]()

## Key Capabilities

*   **Multi-Content Modes**: Supports Narration (说书), Drama (剧集), and Ad/Short Video (广告) content modes with tailored workflows [CONTRIBUTING.md:1-20](), [frontend/src/i18n/zh/dashboard.ts:29-36]().
*   **Agnostic Multi-Vendor Backends**: Pluggable support for Gemini, Volcengine (Ark), Grok, OpenAI, and custom ComfyUI or declarative HTTP endpoints [README.md:141-167](), [lib/i18n/en/errors.py:58-85]().
*   **Lease-Based Task Queue**: Asynchronous background workers with concurrency lanes, automatic restart recovery, and provider job tracking [lib/i18n/en/errors.py:58-74]().
*   **Visual Consistency**: Automatic reference image injection into prompts to maintain character and scene fidelity [README.md:126-127]().
*   **Cost Accounting & Billing**: Detailed tracking of API calls (`ApiCall`) and declarative model pricing across multiple currencies [lib/i18n/en/errors.py:1-76]().

Sources: [README.md:76-82](), [frontend/src/i18n/zh/dashboard.ts:29-36](), [lib/i18n/en/errors.py:58-85]()

## Subsystem Navigation

For detailed technical documentation, refer to the child pages:

*   **[Getting Started](#1.1)** — Setup, environment configuration, Docker Compose, and dev commands.
*   **[System Architecture](#1.2)** — Layering rules, REST+SSE communication, and project layout.
*   **[Architecture Decision Records](#1.3)** — Guide to `docs/adr/` key architectural decisions.

Additional major subsystem documentation sections:
*   **[Project Management](#2)** — Data models, asset library, and import/export.
*   **[Script and Prompt Pipeline](#3)** — Script generation, quarantine, prompt templates, and reference video units.
*   **[AI Asset Generation Pipeline](#4)** — Generation queue, execution services, media backends, and billing.
*   **[AI Agent Runtime](#5)** — Session manager, assistant SSE streaming, SDK tools, and agent profiles.
*   **[Providers, Endpoints, and Configuration](#6)** — Registry resolver, custom providers, declarative endpoints, and ComfyUI.
*   **[Database Layer](#7)** — SQLAlchemy ORM repositories and Alembic migrations.
*   **[Authentication, Files, and Security](#8)** — JWT, API keys, file serving, and security defenses.
*   **[Frontend Architecture](#9)** — Routing, studio canvas, Zustand stores, and internationalization.
*   **[Infrastructure and DevOps](#10)** — Docker deployment, CI/CD pipelines, and testing infrastructure.
*   **[Agentic Development Workflows](#11)** — AI-assisted engineering tools and review loops.
*   **[Glossary](#12)** — Domain terminology and code pointers.

Sources: [README.md:118-132](), [AGENTS.md:1-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .out-of-scope/commercial-service-promotion.md
- .release-please-config.json
- .release-please-manifest.json
- CHANGELOG.md
- CONTRIBUTING.md
- deploy/.env.example
- deploy/production/.env.example
- frontend/package.json
- pyproject.toml
- scripts/mutmut_compare.py
- server/cors_config.py
- tests/conftest.py
- tests/unit/scripts/test_mutmut_compare.py
- tests/unit/server/test_app_module.py
- tests/unit/server/test_cors_config.py
- uv.lock
- website/i18n/en/docusaurus-plugin-content-docs/current/dev/contributing.md
- website/scripts/sync-contributing.mjs

</details>



This page covers setup and deployment procedures for the ArcReel AI video creation platform, including prerequisites, environment configuration (`.env`), Docker Compose strategies (SQLite vs PostgreSQL), first-run authentication, and developer workflows using `uv`, `pnpm`, `pytest`, and `Alembic`.

## Prerequisites

Before setting up or deploying ArcReel, ensure your system provides the required runtimes and tools:
* **Python**: `>=3.12` [pyproject.toml:7-7]() for backend execution and dependency management via `uv`.
* **Node.js**: `>=20.19.0` [frontend/package.json:8-8]() for frontend compilation and tooling via `pnpm`.
* **Package Managers**: `uv` for Python packages and `pnpm` [frontend/package.json:6-6]() for frontend packages.
* **FFmpeg**: Required for media composition and rendering tasks [README.md:84-84]().

Sources: [CONTRIBUTING.md:10-10](), [frontend/package.json:8-9]()

---

## Environment Configuration (.env)

ArcReel reads infrastructure parameters and initial credentials from a root-level `.env` file (copied from `.env.example`).

| Variable | Description | Default / Behavior |
| :--- | :--- | :--- |
| `AUTH_USERNAME` | Administrator login username | `admin` [.env.example:12-12]() |
| `AUTH_PASSWORD` | Administrator login password | Auto-generated on first launch if left empty [.env.example:13-15]() |
| `AUTH_TOKEN_SECRET` | JWT signing secret key | Auto-generated if empty; tokens invalidate on restart [.env.example:16-18]() |
| `AUTH_ENABLED` | Authentication kill switch | `true` (set to `false` to disable tokens in trusted networks) [.env.example:19-24]() |
| `DATABASE_URL` | SQLAlchemy async connection string | SQLite default: `sqlite+aiosqlite:///./projects/.arcreel.db` [.env.example:75-77]() |
| `ARCREEL_DATA_DIR` | Root directory for projects and data | Defaults to `$PROJECT_ROOT/projects` [.env.example:57-61]() |
| `ARCREEL_SDK_SESSION_STORE` | Agent session transcript mirror | `db` (mirrors to project DB) or `off` [.env.example:84-87]() |

Sources: [.env.example:12-87]()

---

## Deployment Strategies: Docker Compose

ArcReel supports containerized deployment using Docker Compose, catering to both single-user local setups and enterprise multi-user environments.

### Default Deployment (SQLite)
The default configuration stores projects, media derivatives, and the database within the local `projects/` volume backed by SQLite [.env.example:73-77]().

```bash
git clone https://github.com/ArcReel/ArcReel.git
cd ArcReel
cp .env.example .env
docker compose up -d
```

### Production Deployment (PostgreSQL)
For heavy production workloads or concurrent multi-user access, switch the backend database to PostgreSQL by specifying a connection string [.env.example:76-76()]:
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/arcreel
```
Using PostgreSQL ensures robust transaction isolation and connection pooling under heavy generation loads.

### First-Run Authentication & Initialization
When ArcReel boots for the first time:
1. If `AUTH_PASSWORD` is empty in `.env`, the system generates a secure random password and writes it back to the configuration file [.env.example:13-15]().
2. The SQLAlchemy ORM establishes the database schema via Alembic migrations [CONTRIBUTING.md:23-23]().
3. Users authenticate at the web interface using `AUTH_USERNAME` and the generated password, and then configure model providers in the Settings page.

Sources: [.env.example:13-15](), [CONTRIBUTING.md:23-23]()

---

## System Initialization Architecture

The following diagram illustrates how environment files and database connections initialize the application core.

**System Initialization Diagram**
```mermaid
graph TD
    subgraph "Configuration_Space"
        ENV[".env"]
        EX[".env.example"]
    end

    subgraph "Core_Execution_Space"
        CFG["lib.config.ConfigService"]
        ENG["lib.db.engine"]
        ALM["alembic.env"]
        APP["server.app:app"]
    end

    subgraph "Persistence_Space"
        SQLITE["SQLite /projects/.arcreel.db"]
        PG["PostgreSQL asyncpg"]
    end

    EX -->|"Copy"| ENV
    ENV -->|"Read credentials & URL"| CFG
    CFG -->|"DATABASE_URL"| ENG
    ENG -->|"sqlite+aiosqlite"| SQLITE
    ENG -->|"postgresql+asyncpg"| PG
    SQLITE -->|"alembic upgrade head"| ALM
    PG -->|"alembic upgrade head"| ALM
    ALM -->|"Schema ready"| APP
```
Sources: [.env.example:12-78](), [tests/conftest.py:53-56](), [CONTRIBUTING.md:23-23]()

---

## Development Workflow Commands

Local development separates backend (FastAPI/Python) and frontend (React SPA) packages.

### Backend Commands (`uv`)
* **Sync Dependencies**: `uv sync` [CONTRIBUTING.md:16-16]()
* **Run Database Migrations**: `uv run alembic upgrade head` [CONTRIBUTING.md:23-23]()
* **Start FastAPI Server**: `uv run uvicorn server.app:app --reload --reload-dir server --reload-dir lib --port 1241` [CONTRIBUTING.md:28-28]()
* **Run Test Suite**: `uv run python -m pytest -n 4 --dist loadfile` [CONTRIBUTING.md:65-65]()
* **Linting & Formatting**: `uv run ruff check .` [CONTRIBUTING.md:19-20]()

### Frontend Commands (`pnpm`)
Located in the `frontend/` directory [CONTRIBUTING.md:17-17]():
* **Install Packages**: `cd frontend && pnpm install` [CONTRIBUTING.md:17-17]()
* **Start Dev Server**: `pnpm dev` [frontend/package.json:11-11]()
* **Typecheck & Lint Check**: `pnpm check` [frontend/package.json:17-17]()
* **Production Build**: `pnpm build` [frontend/package.json:16-16]()

Sources: [CONTRIBUTING.md:16-34](), [frontend/package.json:10-22]()

---

## Development Component Interaction

**Development Component Interaction Diagram**
```mermaid
graph LR
    subgraph "Developer_Environment"
        UV["uv run uvicorn"]
        PNPM["pnpm dev"]
    end

    subgraph "Service_Layer"
        FAST["FastAPI Server (server.app:app)"]
        SPA["React SPA (frontend/)"]
    end

    subgraph "Storage_and_Queue"
        DB["SQLAlchemy ORM / DB"]
        Q["lib.generation.generation_queue"]
    end

    UV -->|"Spawns ASGI"| FAST
    PNPM -->|"HMR Vite"| SPA
    SPA -->|"HTTP REST / SSE"| FAST
    FAST -->|"Queries"| DB
    FAST -->|"Enqueues"| Q
```
Sources: [CONTRIBUTING.md:25-34](), [frontend/package.json:10-22](), [pyproject.toml:78-78]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CLAUDE.md
- CONTEXT.md
- README.en.md
- README.md
- docs/adr/0001-image-capability-resolved-at-execution.md
- docs/adr/0002-save-validation-no-worse-semantics.md
- docs/adr/0003-agent-project-json-edits-via-tools.md
- docs/adr/0004-import-repair-stays-in-archive.md
- docs/adr/0005-sse-stream-async-context-manager.md
- docs/adr/0007-orphan-tasks-not-requeued-on-restart.md
- docs/adr/0008-custom-provider-credentials-single-field.md
- docs/adr/0009-declarative-model-pricing.md
- docs/adr/0010-tts-audio-through-generation-queue.md
- docs/adr/0011-aspect-ratio-first-media-size.md
- docs/adr/0070-prompt-forms-and-single-rendering-exit.md
- docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md
- docs/adr/0083-generation-queue-stays-in-house-for-now.md
- docs/assets/sponsors/fluxion-ai.png
- docs/assets/sponsors/metaso.png
- docs/readme-assets.md
- tests/unit/lib/i18n/test_i18n_consistency.py
- website/.gitignore
- website/.node-version
- website/docs/dev/_category_.json
- website/docs/dev/architecture.md
- website/docs/guide/_category_.json
- website/docs/guide/getting-started.md
- website/docs/ops/_category_.json
- website/i18n/en/docusaurus-plugin-content-docs/current/dev/architecture.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/getting-started.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/workflows.md
- website/i18n/translation.lock.json

</details>



## Purpose and Scope
This page provides a detailed technical walkthrough of ArcReel's system architecture. It covers the three-tier layering strategy (`lib/` domain core vs `server/` delivery vs `frontend/`), import-linter boundary enforcement, REST and SSE communication semantics, the role of the in-house `GenerationQueue` and `AgentRuntime`, and the on-disk project layout.

Sources: [website/docs/dev/architecture.md:1-179](), [AGENTS.md:1-4]()

---

## 1. Layering and the Core-Server Boundary

ArcReel enforces a strict architectural boundary separating domain business logic from delivery mechanisms and web frameworks. The system is split into three main tiers:

1. **Frontend (`frontend/`)**: A React 19 Single Page Application providing user workspaces, timelines, and the agent copilot [website/docs/dev/architecture.md:59-71]().
2. **Backend Delivery (`server/`)**: FastAPI routing, dependency injection, application services, and the Claude Agent SDK integration (`server/agent_runtime/`) [website/docs/dev/architecture.md:77-88]().
3. **Domain Core (`lib/`)**: Pure domain logic, data models, project file management, prompt engines, media generation backends, and database repositories [website/docs/dev/architecture.md:169-180]().

### Import-Linter Boundary Rules
The boundary between `lib/` and `server/` is governed by strict contract rules:
* **Core library (`lib/`) must never import from `server/` or web frameworks** (such as `fastapi` or `starlette`).
* This rule is enforced programmatically via `lint-imports` and configured in `pyproject.toml` [website/docs/dev/architecture.md:179]().
* When the core domain requires server-level orchestration (such as task executors or worker runtimes), those components are injected by `server/app.py` during application startup [website/docs/dev/architecture.md:179]().

### Natural Language Space to Code Entity Space: Architecture Layering

```mermaid
graph TD
    UI["React SPA frontend/"] -->|HTTP REST & SSE| Router["FastAPI Routers server/routers/"]
    Router -->|Application Services| Svc["App Services server/services/"]
    Svc -->|Domain Operations| PM["ProjectManager lib/project/project_manager.py"]
    Svc -->|Task Dispatch| Q["GenerationQueue lib/generation/generation_queue.py"]
    
    subgraph "Core Library (lib/)"
        PM --> FS["Project Storage / Projects Data"]
        Q --> W["GenerationWorker lib/generation/generation_worker.py"]
        W --> Backends["Backends lib/backends/"]
    end

    subgraph "Delivery Tier (server/)"
        Router --> Agent["AgentRuntime server/agent_runtime/"]
        Agent --> SDK["Claude Agent SDK"]
    end
```
Sources: [website/docs/dev/architecture.md:28-57](), [website/docs/dev/architecture.md:169-180]()

---

## 2. Communication Patterns: REST and SSE

ArcReel combines standard REST request-response cycles with Server-Sent Events (SSE) to handle asynchronous operations and real-time state synchronization.

### REST API and Payload Validation
REST routes in `server/routers/` handle synchronous operations like project CRUD, asset creation, and configuration updates [website/docs/dev/architecture.md:77-87](). Request validation and serialization are managed via Pydantic models.

### Real-Time SSE Streams and Async Context Managers
Long-running workflows (such as media generation tasks and agent conversational streams) utilize SSE [docs/adr/0005-sse-stream-async-context-manager.md:5-15](). 
* **SSE Streams**: Implemented as async context managers (`stream_messages()` and `stream_events()`) rather than raw generators to guarantee resource cleanup via `__aexit__` [docs/adr/0005-sse-stream-async-context-manager.md:7-11]().
* **Disconnection Handling**: Consumers poll `await request.is_disconnected()` during idle heartbeats (`Heartbeat` or `_idle` sentinel) to promptly detect dropped connections and release subscriptions [docs/adr/0005-sse-stream-async-context-manager.md:7-14]().

### Natural Language Space to Code Entity Space: Communication & Real-time Flow

```mermaid
graph LR
    Browser["React SPA frontend/src/api.ts"] -- "REST /api/v1" --> FastAPI["FastAPI server/routers/"]
    Browser -- "SSE stream" --> SSEChan["SseChannel server/sse_channel.py"]
    
    FastAPI --> ProjServ["ProjectEventService server/services/project_events.py"]
    FastAPI --> AsstServ["AssistantService server/services/assistant.py"]
    
    ProjServ --> StreamEv["stream_events() lib/project/"]
    AsstServ --> StreamMsg["stream_messages() server/agent_runtime/"]
    
    StreamEv -. "is_disconnected check" .-> Browser
    StreamMsg -. "is_disconnected check" .-> Browser
```
Sources: [docs/adr/0005-sse-stream-async-context-manager.md:5-15](), [website/docs/dev/architecture.md:77-88]()

---

## 3. GenerationQueue, Worker, and Task Execution

Media generation (images, videos, TTS audio, and storyboards) is offloaded from web worker threads using an in-house lease-based task queue [docs/adr/0083-generation-queue-stays-in-house-for-now.md:5-18]().

### Why an In-House Queue?
As established in `docs/adr/0083`, ArcReel maintains a self-hosted queue (`lib/generation/generation_queue.py`) because external task queue libraries (like Celery, Dramatiq, or RQ) either require external message brokers (Redis/RabbitMQ) that break local SQLite/Windows standalone zero-config deployments, or lack unified support for both SQLite and PostgreSQL dialects [docs/adr/0083-generation-queue-stays-in-house-for-now.md:9-16]().

### Execution Pipeline & Concurrency
* **`GenerationQueue`**: Stores task state, lease claims, and status transitions inside the primary database repository (`task_repo.py`) [docs/adr/0083-generation-queue-stays-in-house-for-now.md:7-18]().
* **`GenerationWorker`**: Runs in the FastAPI background lifespan loop (`server/app.py`), polling the queue and dispatching tasks through isolated concurrency lanes (`ProviderPool`) for image, video, and audio generation [website/docs/dev/architecture.md:227-251]().
* **Backends (`lib/backends/`)**: Concrete backends implement protocols (`TextBackend`, `ImageBackend`, `VideoBackend`, `AudioBackend`) to standardize API interactions across providers (Gemini, Ark, Grok, OpenAI, DashScope, ComfyUI) [website/docs/dev/architecture.md:183-225]().

Sources: [docs/adr/0083-generation-queue-stays-in-house-for-now.md:5-24](), [website/docs/dev/architecture.md:227-261]()

---

## 4. Agent Runtime Architecture

The AI Director is powered by the Claude Agent SDK integrated into `server/agent_runtime/` [website/docs/dev/architecture.md:91-151]().

### Core Components
* **`AssistantService`**: Orchestrates session lifecycles, user prompts, and event logging [website/docs/dev/architecture.md:152-168]().
* **`SessionManager`**: Manages active sessions, providing idle TTL defenses, LRU cache eviction, and session branch/prefix forks for message rewrites.
* **In-Process MCP Tools (`server/agent_runtime/sdk_tools/`)**: Deterministic tools exposed to the agent for modifying project structures, querying workflow statuses, and enqueueing media generation [website/docs/dev/architecture.md:139-151]().
* **Strict Write Isolation**: Per `docs/adr/0003`, agent edits to project JSON and script files are routed exclusively through in-process MCP tools (such as `patch_episode_script` and `patch_project`). Raw filesystem writes via Bash (`echo`, `sed`, `python -c`) are blocked at the OS sandbox level using `denyWrite` rules on protected directories [docs/adr/0003-agent-project-json-edits-via-tools.md:5-22]().

Sources: [docs/adr/0003-agent-project-json-edits-via-tools.md:5-40](), [website/docs/dev/architecture.md:91-151]()

---

## 5. On-Disk Project Layout and Persistence

ArcReel manages creative projects using a hybrid filesystem-database persistence strategy.

### Project Storage Layout
User projects are stored in the application data directory (resolved via `ARCREEL_DATA_DIR`, legacy `AI_ANIME_PROJECTS`, or defaulting to `projects/`) [website/docs/dev/architecture.md:279-285](). Each project folder contains:
* `project.json`: Metadata, assets inventory, character definitions, and configuration state [docs/adr/0003-agent-project-json-edits-via-tools.md:7]().
* `scripts/`: Episode script JSON files [docs/adr/0003-agent-project-json-edits-via-tools.md:7]().
* `source/` & media assets: Generated images, video clips, and audio stems.

### Database Layer
Relational data (tasks, API call logs, API keys, agent sessions, and system configurations) is persisted using **SQLAlchemy 2.0 Async ORM** with support for two dialects:
* **SQLite**: Default for local development and single-instance self-hosting (configured with WAL mode, busy timeouts, and foreign key enforcement) [website/docs/dev/architecture.md:291-300]().
* **PostgreSQL**: Production-grade database option for high concurrency and scaled deployments [website/docs/dev/architecture.md:301-311]().
* **Alembic Migrations**: Automatically run on application startup to handle schema upgrades (`alembic/`) [website/docs/dev/architecture.md:310-311]().

Sources: [website/docs/dev/architecture.md:262-312](), [docs/adr/0003-agent-project-json-edits-via-tools.md:5-15]()

---

# Page: Architecture Decision Records

# Architecture Decision Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0001-image-capability-resolved-at-execution.md
- docs/adr/0002-save-validation-no-worse-semantics.md
- docs/adr/0003-agent-project-json-edits-via-tools.md
- docs/adr/0004-import-repair-stays-in-archive.md
- docs/adr/0005-sse-stream-async-context-manager.md
- docs/adr/0007-orphan-tasks-not-requeued-on-restart.md
- docs/adr/0008-custom-provider-credentials-single-field.md
- docs/adr/0009-declarative-model-pricing.md
- docs/adr/0010-tts-audio-through-generation-queue.md
- docs/adr/0011-aspect-ratio-first-media-size.md
- docs/adr/0034-product-fidelity-dual-layer-anchor.md
- docs/adr/0039-builtin-backend-construction-declarative-seam.md
- docs/adr/0046-session-manager-decomposition-boundaries.md
- docs/adr/0049-generation-context-single-resolution.md
- docs/adr/0062-artifact-lifecycle-and-currency.md
- docs/adr/0063-domain-glossary-one-time-migration.md
- docs/adr/0067-custom-endpoint-declarative-definition.md
- docs/research/arcreel-vendor-integration-research.md
- docs/research/arcreel-video-api-protocol-research.md

</details>



## Purpose and Scope
This page serves as the architectural navigation guide for ArcReel's `docs/adr/` repository, which houses approximately 84 Architecture Decision Records (ADRs). These records capture binding technical constraints, domain boundary definitions, security postures, and integration patterns across the three-tier system (React SPA, FastAPI server, and the `lib/` domain core). This guide outlines how to navigate these decisions, highlighting foundational architectural choices such as declarative backend assembly, artifact currency semantics, in-house queue recovery, and agent MCP tool encapsulation.

Sources: `docs/adr/0003-agent-project-json-edits-via-tools.md:1-44` [docs/adr/0003-agent-project-json-edits-via-tools.md:1-44]

---

## ADR Directory Structure and Navigation
The `docs/adr/` directory contains sequentially numbered Markdown files (`0001-*.md` through ~`0084-*.md`). Each document follows a strict convention establishing status (`accepted`, `superseded`, or `deprecated`), contextual drivers, the core technical decision, and downstream consequences. 

Because ArcReel operates as an AI-driven video synthesis pipeline involving expensive API calls, filesystem sidecars, and dual-process agent execution, ADRs serve as the definitive defense against architectural drift. They prevent the re-introduction of common anti-patterns, such as silent failure absorption, unmanaged queue retries, or bypasses around project lock files.

Sources: `docs/adr/0005-sse-stream-async-context-manager.md:1-16` [docs/adr/0005-sse-stream-async-context-manager.md:1-16]

---

## Declarative Seams and Provider Architecture
ArcReel isolates provider configuration and model instantiation from execution orchestration using declarative registries and protocol decoupling.

### Natural Language to Code Entity Mapping: Backend Assembly
The following diagram bridges natural language concepts regarding backend construction and credential mapping to their concrete code implementations in `lib/backends/` and `server/services/tasks/`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Builtin Provider Config"] --> B["Declarative Seam Registry"]
        C["Custom Provider Credential"] --> D["Single Field API Key & Base URL"]
        E["Declarative Endpoint Definition"] --> F["JSON In/Out Submit/Poll Protocol"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> G["lib/backends/backend_assembly/assemble_backend()"]
        G --> H["lib/backends/backend_assembly/specs.py"]
        D --> I["lib/db/models/custom_provider.py"]
        I --> J["CustomProvider ORM Model"]
        F --> K["lib/custom_provider/endpoints.py"]
        K --> L["ENDPOINT_REGISTRY"]
    end
```
Sources: `docs/adr/0039-builtin-backend-construction-declarative-seam.md:1-22` [docs/adr/0039-builtin-backend-construction-declarative-seam.md:1-22], `docs/adr/0067-custom-endpoint-declarative-definition.md:1-24` [docs/adr/0067-custom-endpoint-declarative-definition.md:1-24], `docs/adr/0008-custom-provider-credentials-single-field.md:1-20` [docs/adr/0008-custom-provider-credentials-single-field.md:1-20]

### Code-Level Declarative Pricing
Pricing logic has been extracted from scattered conditional blocks into code-level declarations tied directly to `ModelInfo.pricing` and dispatched via independent strategies under `lib/billing/pricing/` [docs/adr/0009-declarative-model-pricing.md:1-23](). Historical costs are snapshotted on completion into `ApiCall.cost_amount`, avoiding the need for an active DB-backed pricing history table [docs/adr/0009-declarative-model-pricing.md:1-23]().

Sources: `docs/adr/0009-declarative-model-pricing.md:1-24` [docs/adr/0009-declarative-model-pricing.md:1-24]

---

## Artifact Lifecycle, Currency, and Validation Semantics
State validity across project files and rendered assets is maintained via sidecar manifests and strict read-time currency projections rather than scattered state flags.

### Natural Language to Code Entity Mapping: Artifact & Product Anchors
This diagram illustrates how artifact lifecycle rules and dual-layer product anchors map to core modules in `lib/artifacts/`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        M["Artifact Manifest Sidecar"] --> N["Basis Digest Comparison"]
        O["Stale Asset Usability"] --> P["Usable Equals Current Plus Stale"]
        Q["Product Fidelity Anchor"] --> R["User Uploaded Reference Images"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        N --> S["lib/artifacts/artifact_manifest.py"]
        S --> T["lib/artifacts/artifact_planner.py"]
        S --> U["lib/artifacts/artifact_activation.py"]
        P --> V["lib/artifacts/artifact_currency.py"]
        R --> W["server/routers/files.py"]
    end
```
Sources: `docs/adr/0062-artifact-lifecycle-and-currency.md:1-38` [docs/adr/0062-artifact-lifecycle-and-currency.md:1-38], `docs/adr/0034-product-fidelity-dual-layer-anchor.md:1-22` [docs/adr/0034-product-fidelity-dual-layer-anchor.md:1-22]

### Save Validation and "No Worse" Semantics
Script saves are guarded by Pydantic schema validation implemented via `_write_script_unlocked` [docs/adr/0002-save-validation-no-worse-semantics.md:1-16](). Rather than rejecting legacy malformed files outright, the system enforces a "no worse" semantic: edits are only blocked if they introduce *new* structural errors on top of a previously invalid state, while asset-writing hot paths bypass validation entirely for performance [docs/adr/0002-save-validation-no-worse-semantics.md:1-16]().

Sources: `docs/adr/0002-save-validation-no-worse-semantics.md:1-17` [docs/adr/0002-save-validation-no-worse-semantics.md:1-17]

---

## Queue, Worker Concurrency, and Restart Recovery
Media generation tasks—including images, videos, and TTS narration audio—are governed by the in-house lease-based generation queue rather than synchronous inline execution [docs/adr/0010-tts-audio-through-generation-queue.md:1-27]().

### Restart Recovery and Orphan Handling
To prevent duplicate API charges during server restarts, orphan tasks (`status='running'`) are never automatically re-queued [docs/adr/0007-orphan-tasks-not-requeued-on-restart.md:1-26](). Instead:
- Polling-based video tasks persist their `provider_job_id` and resume polling via `resume_video()` [docs/adr/0007-orphan-tasks-not-requeued-on-restart.md:1-26]().
- Synchronous tasks and un-resumable workflows are marked as `failed` with structured error codes like `[restart_lost]` [docs/adr/0007-orphan-tasks-not-requeued-on-restart.md:1-26]().
- Image capabilities are resolved strictly at execution time rather than admission time [docs/adr/0001-image-capability-resolved-at-execution.md:1-15]().

Sources: `docs/adr/0007-orphan-tasks-not-requeued-on-restart.md:1-26` [docs/adr/0007-orphan-tasks-not-requeued-on-restart.md:1-26], `docs/adr/0010-tts-audio-through-generation-queue.md:1-28` [docs/adr/0010-tts-audio-working-through-queue.md:1-28], `docs/adr/0001-image-capability-resolved-at-execution.md:1-16` [docs/adr/0001-image-capability-resolved-at-execution.md:1-16]

---

## Agent Security, MCP Tools, and State Boundaries
To protect project JSON files and episode scripts from structural corruption by LLM agents, direct filesystem writes (`Write`, `Edit`, or raw shell execution) are strictly blocked [docs/adr/0003-agent-project-json-edits-via-tools.md:1-43]().

### Double-Layer Write Protection
1. **OS-Level Enforcement**: Sandbox filesystem `denyWrite` rules cover `scripts/` and `project.json` across all child processes [docs/adr/0003-agent-project-json-edits-via-tools.md:1-43]().
2. **In-Process MCP Tools**: Agent modifications must pass through dedicated in-process MCP tools (such as `patch_episode_script` and `patch_project`) running within the server process [docs/adr/0003-agent-project-json-edits-via-tools.md:1-43](). These tools enforce strict OCC (Optimistic Concurrency Control), structural validation, and atomic updates.

SSE streaming channels similarly wrap consumption in async context managers combined with idle polling (`request.is_disconnected()`) to guarantee deterministic resource cleanup without relying entirely on garbage collection [docs/adr/0005-sse-stream-async-context-manager.md:1-15]().

Sources: `docs/adr/0003-agent-project-json-edits-via-tools.md:1-44` [docs/adr/0003-agent-project-json-edits-via-tools.md:1-44], `docs/adr/0005-sse-stream-async-context-manager.md:1-16` [docs/adr/0005-sse-stream-async-context-manager.md:1-16]

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/components/canvas/OverviewCanvas.test.tsx
- frontend/src/components/canvas/OverviewCanvas.tsx
- frontend/src/components/layout/GlobalHeader.test.tsx
- frontend/src/components/layout/GlobalHeader.tsx
- frontend/src/components/pages/AssetLibraryPage.tsx
- frontend/src/components/pages/ProjectsPage.test.tsx
- frontend/src/components/pages/ProjectsPage.tsx
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/auth.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py

</details>



Project Management in ArcReel organizes creative works from source ingestion to final video production using a filesystem-first approach where each project resides in a dedicated directory synchronized with the database layer.

## Overview of Project Organization

Projects are governed by core domain components that handle on-disk resource layouts, atomic updates, and metadata serialization [server/routers/projects.py:4-5](). The system decouples the user-facing **Project Title** from the filesystem-safe **Project Name** (`slug`) [frontend/src/i18n/en/dashboard.ts:7-8]().

### Project Lifecycle and Entity Mapping

Title: "ProjectEntityAndServiceMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserProject"]
        B["NovelText"]
        C["LoreAndCharacters"]
        D["VideoEpisodes"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        E["ProjectManager"]
        F["ProjectArchiveService"]
        G["WorkflowStateService"]
        H["ScriptBatchEditor"]
        I["server/routers/projects.py"]
    end

    A <--> E
    B --> F
    C <--> H
    D <--> G
    
    I --> E
    I --> F
    I --> G
    
    E -- "manages" --> J["project.json"]
    H -- "edits" --> K["episode_scripts"]
```
Sources: [server/routers/projects.py:50-53](), [frontend/src/i18n/en/dashboard.ts:7-16]()

---

## Child Pages & Subsystem Links

This parent page delegates technical details to the following specialized child pages:

### [ProjectManager and Data Model](#2.1)
Deep dive into `lib/project/`: covers `ProjectManager`, `project_schema`, `resource_paths`, the atomic update pattern using file locking, `DataValidator`, `project_change_hints` for SSE notifications, and `source_revision` tracking [server/routers/projects.py:50-53]().

For details, see [ProjectManager and Data Model](#2.1).

### [Content Modes and Generation Modes](#2.2)
Explains content modes (`narration` 说书, `drama` 剧集, `ad` 广告) and generation modes (`storyboard` vs `reference_video`), detailing how script skeletons (`segments`/`scenes`/`shots`/`video_units`) drive the media asset pipeline [frontend/src/i18n/en/dashboard.ts:28-36]().

For details, see [Content Modes and Generation Modes](#2.2).

### [Assets, Derivatives, and the Lorebook](#2.3)
Covers the asset domain including characters, base looks, derivatives, scenes, props, and products, along with asset inventory management, fingerprints, the global asset library, and the lorebook card UI [frontend/src/i18n/en/dashboard.ts:44-75]().

For details, see [Assets, Derivatives, and the Lorebook](#2.3).

### [Project Import, Export, and Migrations](#2.4)
Covers `ProjectArchiveService` ZIP export/import, manifests, conflict resolution policies, automatic import repair, Jianying/CapCut draft exports, and the `lib/project/project_migrations` upgrade framework [server/routers/projects.py:75-78]().

For details, see [Project Import, Export, and Migrations](#2.4).

### [Projects API and Frontend](#2.5)
Documents project CRUD endpoints in `server/routers/projects.py`, the TypeScript API client in `frontend/src/api.ts`, the UI components (`ProjectsPage`, `CreateProjectModal`, `ProjectSettingsPage`), and the real-time SSE project events stream [server/routers/projects.py:4-5](), [frontend/src/api.ts:1-10]().

For details, see [Projects API and Frontend](#2.5).

---

## Filesystem and Architecture Seam

Title: "FilesystemAndApiInteraction"
```mermaid
graph LR
    subgraph "StorageOnDisk"
        DIR["projects/{slug}/"]
        META["project.json"]
        SCR["scripts/*.json"]
    end

    subgraph "ServerFastAPI"
        PM["ProjectManager"]
        PR["server/routers/projects.py"]
    end

    subgraph "FrontendReact"
        STORE["ProjectsPage"]
        API_C["API.request"]
    end

    PR -- "calls" --> PM
    PM -- "reads/writes" --> DIR
    PM -- "locks" --> META
    
    API_C -- "GET /api/v1/projects" --> PR
    API_C -- "updates" --> STORE
```
Sources: [server/routers/projects.py:4-5](), [frontend/src/components/pages/ProjectsPage.tsx:16-18]()

---

# Page: ProjectManager and Data Model

# ProjectManager and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0034-product-fidelity-dual-layer-anchor.md
- docs/adr/0046-session-manager-decomposition-boundaries.md
- docs/adr/0049-generation-context-single-resolution.md
- docs/adr/0062-artifact-lifecycle-and-currency.md
- docs/adr/0063-domain-glossary-one-time-migration.md
- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py

</details>



## Purpose and Scope
This page provides a deep technical dive into the `lib/project/` subsystem and data model of ArcReel. It covers the core `ProjectManager` class, filesystem orchestration via `resource_paths`, schema definitions in `project_schema`, the atomic update pattern with file locking, structural validation, source revision tracking, and real-time synchronization through `project_change_hints` and Server-Sent Events (SSE).

---

## 1. Filesystem Orchestration and Resource Paths (`lib/project/resource_paths.py`)

ArcReel organizes creative projects on disk within a dedicated root directory (`projects/`). The `ProjectManager` coordinates a standardized directory layout of subdirectories, separating source inputs, intermediate agent drafts, lorebook assets, and rendered media. Path generation and safety checks are governed by helpers in `lib/project/resource_paths.py`.

### Standard Project Subdirectories
| Directory | Code Representation / Target | Purpose |
|:---|:---|:---|
| `source/` | `source/` | Raw text files, novels, or imported scripts. |
| `scripts/` | `scripts/` | JSON episode script structures (`EpisodeScript`). |
| `drafts/` | `drafts/` | Intermediate Markdown planning files (e.g., step-by-step segment outlines). |
| `characters/` | `characters/` | Character design sheets and reference images. |
| `scenes/` | `scenes/` | Environment and background reference assets. |
| `props/` | `props/` | Prop, item, and clue reference sheets. |
| `storyboards/` | `storyboards/` | AI-generated storyboard images (`scene_*.png`). |
| `videos/` | `videos/` | Rendered AI video clips (`.mp4`). |
| `thumbnails/` | `thumbnails/` | Extracted keyframe thumbnails for clips. |
| `grids/` | `grids/` | Multi-cell grid storyboards for batch review (`grid_*.json`). |
| `output/` | `output/` | Final composed video files and packaging exports. |

**Diagram: Code-to-Filesystem Resource Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space: lib/project/"
        PM["ProjectManager (project_manager.py)"]
        RP["resource_relative_path() (resource_paths.py)"]
        PS["project_schema.py"]
    end

    subgraph "Filesystem Space: projects/{project_name}/"
        PJ["project.json"]
        SRC["source/"]
        SCR["scripts/"]
        ASSET["characters/ scenes/ props/"]
        MEDIA["storyboards/ videos/ grids/ output/"]
    end

    PM -->|"Initializes layout"| SRC
    PM -->|"Initializes layout"| SCR
    PM -->|"Initializes layout"| ASSET
    PM -->|"Initializes layout"| MEDIA
    RP -->|"Resolves absolute/relative paths"| MEDIA
    PS -->|"Validates metadata contract"| PJ
```
Sources: `[lib/project/project_manager.py:65-78]()`, `[lib/project/resource_paths.py:1-45]()`

---

## 2. The Data Model and Schema (`lib/project/project_schema.py`)

The project's single source of truth is stored in `project.json` at the root of each project directory. Its structure is governed by Pydantic schemas defined in `lib/project/project_schema.py`.

### Key Components of `project.json`
*   **Metadata & Configuration:** Contains `title`, `content_mode` (`narration`, `drama`, `ad`), `generation_mode` (`storyboard`, `reference_video`), and project-level model overrides (e.g., `video_backend`, `image_provider_t2i`).
*   **Source Revision Tracking (`source_revision`):** Tracks the checksum or timestamp revision of input source text, allowing the system to detect stale script plans when source files change.
*   **Project Overview (`ProjectOverview`):** High-level AI-generated summary containing `synopsis`, `genre`, `theme`, and `world_setting`.
*   **Lorebook Buckets:** Dictionaries mapping entity names to their definitions and asset paths (`character_sheet`, `reference_image`, `scene_sheet`, `prop_sheet`).
*   **Episode Registry:** A sequential list of episode metadata dicts containing episode numbers, titles, script file paths, and target durations.

Sources: `[lib/project/project_schema.py:1-34]()`, `[lib/project/project_manager.py:100-145]()`

---

## 3. Atomic Update Pattern and Concurrency Control

Because both backend background tasks (such as the `GenerationWorker`) and the synchronous FastAPI routers or Agent SDK tools may mutate project data concurrently, `ProjectManager` enforces strict atomic update protocols.

### Implementation Mechanics
1.  **Exclusive File Locking (`portalocker`):** Mutating methods like `update_project()` acquire an exclusive cross-process lock on `.project.json.lock` using `portalocker.LOCK_EX` [lib/project/project_manager.py:273-306]().
2.  **Read-Modify-Write Closure:** State modifications are executed inside a thread-safe mutate callback function that receives the deserialized project dictionary, modifies it in memory, and writes it back atomically.
3.  **Atomic JSON Writes for Scripts (`atomic_write_json`):** Individual episode scripts and draft items are written to a temporary `.tmp` file in the target directory and swapped into place using `os.replace()`, preventing half-written JSON corruption if a crash occurs mid-write [lib/project/project_manager.py:410-442](), `[lib/infra/json_io.py:1-15]()`.

Sources: `[lib/project/project_manager.py:273-306]()`, `[lib/project/project_manager.py:410-442]()`, `[lib/infra/json_io.py:1-15]()`

---

## 4. Data Validation and `DataValidator`

To guard against structural corruption, malformed edits, or missing schema requirements, ArcReel applies validation checks across project metadata and script components.

*   **Structural Validation:** Scripts and scene lists undergo strict Pydantic validation before being written to disk (`script_structure_validator` or equivalent schema models) [lib/script/script_structure_validator.py:1-40]().
*   **Fail-Fast Error Handling:** If a schema mismatch or corruption is detected, domain errors (`ApiError`, `UnprocessableError`) are raised with localized user-facing messages rather than generic 500 exceptions, preserving system stability and informing the Agent or UI of exact corrective steps [lib/infra/api_errors.py:1-50](), `[server/routers/projects.py:1-10]().`

Sources: `[lib/infra/api_errors.py:1-50]`, `[server/routers/projects.py:1-10]()`

---

## 5. Source Revision Tracking (`source_revision`)

ArcReel manages the evolution of source documents using `source_revision` tracking. 

*   When source text is uploaded, modified, or re-imported via `source_loader`, a cryptographic hash or revision stamp is recorded in the project metadata.
*   When script generation or plan regeneration is invoked, the system compares the current source revision against the recorded script generation revision.
*   If a mismatch is detected, downstream assets or scripts are flagged as stale or requiring replanning, preventing synchronization drift between raw text inputs and generated storyboards.

Sources: `[lib/script/source_loader/migration.py:1-30]()`, `[lib/project/project_manager.py:80-110]()`

---

## 6. Project Change Hints and SSE Change Notification (`project_change_hints.py`)

When project modifications occur (via user edits, agent tool calls, or background generation tasks), the backend must notify connected frontends instantly without polling.

### Real-Time Update Flow
1.  **Hint Emission:** Mutation endpoints and workers call `emit_project_change_hint()` or `emit_project_change_batch()` with metadata identifying the change source [lib/project/project_change_hints.py:1-35]().
2.  **Event Service & Fingerprinting:** `ProjectEventService` maintains active SSE channels (`_ProjectChannel`) per project [server/services/project_events.py:55-70](). It computes a SHA-1 fingerprint of the updated project snapshot.
3.  **SSE Broadcast:** If the fingerprint changes, a lightweight `snapshot` or `change_batch` payload is pushed over `/api/v1/projects/{project_name}/events` to all connected frontend clients [server/services/project_events.py:183-258]().

**Diagram: Real-time SSE Change Notification Sequence**
```mermaid
sequenceDiagram
    participant Worker as GenerationWorker / Router
    participant PM as ProjectManager
    participant PES as ProjectEventService (project_events.py)
    participant FE as Frontend (useProjectEventsSSE)

    Worker->>PM: update_project() / atomic_write_json()
    PM-->>Worker: Write complete
    Worker->>PES: emit_project_change_hint(project_name, source)
    PES->>PES: Rebuild snapshot & compute SHA-1 fingerprint
    alt Fingerprint Changed
        PES-->>FE: SSE Event: "snapshot" (JSON payload)
        FE->>FE: Update useAppStore & rerender canvas
    end
```
Sources: `[lib/project/project_change_hints.py:1-35]`, `[server/services/project_events.py:55-70]`, `[server/services/project_events.py:183-258]()`

---

## 7. Key Functions and Classes Reference

| Class / Function | Module Path | Role |
|:---|:---|:---|
| `ProjectManager` | `lib/project/project_manager.py` | Central controller for project filesystem initialization, reading, and writing `project.json` and scripts. |
| `resource_relative_path` | `lib/project/resource_paths.py` | Resolves safe relative asset paths across character, scene, prop, and media directories. |
| `update_project()` | `lib/project/project_manager.py` | Thread-safe, portalocker-backed atomic mutation method for project metadata. |
| `ProjectEventService` | `server/services/project_events.py` | Manages SSE channels, computes snapshot fingerprints, and broadcasts updates. |
| `emit_project_change_hint` | `lib/project/project_change_hints.py` | Utility function to signal lightweight change events to the event service. |

Sources: `[lib/project/project_manager.py:50-100]()`, `[lib/project/resource_paths.py:1-30]()`, `[server/services/project_events.py:50-90]()`, `[lib/project/project_change_hints.py:1-20]()`

---

# Page: Content Modes and Generation Modes

# Content Modes and Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.ad.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.drama.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- docs/adr/0061-batch-video-admission-all-or-nothing.md
- server/agent_runtime/sdk_tools/text_generation.py

</details>



## Purpose and Scope

This page provides full technical documentation for ArcReel's dual-axis project architecture: **Content Modes** (`narration` 说书, `drama` 剧集, `ad` 广告) and **Generation Modes** (`storyboard` vs `reference_video`). It explains how these orthogonal dimensions select script skeletons (`segments[]`, `scenes[]`, `shots[]`, `video_units[]`) and drive the entire AI asset generation pipeline from source text to final media persistence.

---

## 1. Orthogonal Dimensions: Content Modes vs. Generation Modes

ArcReel decouples *what content is being made* (`content_mode`) from *how the video is rendered* (`generation_mode`). Both parameters are locked in `project.json` upon project creation and remain immutable throughout the project lifecycle (`agent_runtime_profile/.claude/references/generation-modes.md`).

| Dimension / Setting | Values | Description |
| :--- | :--- | :--- |
| **`content_mode`** | `narration`, `drama`, `ad` | Defines semantic structure, script preservation rules, voiceover handling, and narrative frameworks. |
| **`generation_mode`** | `storyboard`, `reference_video` | Defines the visual asset lineage: whether shots use intermediate storyboard keyframes (`storyboard`) or direct asset reference IDs (`reference_video`). |
| **`grid_storyboard`** | `true`, `false` | A boolean toggle valid *only* when `generation_mode="storyboard"`, switching storyboard image generation from single frames to chained grid storyboards (`agent_runtime_profile/CLAUDE.narration.md`). |

Sources: `[agent_runtime_profile/CLAUDE.narration.md:64-80]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:1-17]()`

---

## 2. Script Skeletons and Data Models

Depending on the combination of `content_mode` and `generation_mode`, the backend instantiates different Pydantic models in `lib/script_models.py` and structures the script skeletons saved under `scripts/episode_N.json`.

### Script Skeleton Taxonomy
- **`segments[]`**: Narration storytelling skeleton. Each segment pairs exact novel text prose (`novel_text`) with a storyboard or audio track (`lib/script_models.py:102-135`).
- **`scenes[]`**: Drama cinematic skeleton. Organizes plot nodes, dramatic dialogue (`utterances`), and scene descriptions (`lib/script_models.py:140-175`).
- **`shots[]`**: Advertising framework skeleton. Uses multi-stage marketing funnels (`section`), voiceover text (`voiceover_text`), and product bindings (`products_in_shot`) (`agent_runtime_profile/CLAUDE.ad.md:65-67`).
- **`video_units[]`**: Reference video mode skeleton. Replaces storyboard keyframes with self-contained text blocks referencing characters, scenes, or props via `@[Name]` syntax (`agent_runtime_profile/.claude/agents/split-reference-video-units.md:25-28`).

Sources: `[lib/script_models.py:99-201]()`, `[agent_runtime_profile/CLAUDE.ad.md:63-70]()`

---

## 3. Script Generation & Selection Pipeline

The transformation from source text or creative briefs to structured script skeletons is managed by `ScriptGenerator` (`lib/script_generator.py`) and executed through MCP tools like `mcp__arcreel__generate_script_plan` and `mcp__arcreel__generate_episode_script`.

### Diagram: Natural Language to Code Entity Space (Script Pipeline)

"Script Generation Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Source Novel / Brief (source/episode_N.txt)"]
        NL2["Project Metadata (project.json)"]
    end

    subgraph "Code Entity Space"
        SG["lib.script.script_generator:ScriptGenerator"] --> PB["lib.prompts.prompt_builders_script"]
        PB --> TB["lib.backends.TextBackend"]
        TB --> Val["lib.script.script_structure_validator"]
        Val --> Model["lib.script_models:NarrationEpisodeScript / DramaEpisodeScript / ReferenceVideoScript"]
        Model --> Disk["scripts/episode_N.json"]
    end

    NL1 --> SG
    NL2 --> SG
```
Sources: `[lib/script_generator.py:45-181]()`, `[lib/script_models.py:99-201]()`

### Key Implementation Details
- **Two-Stage Processing for Drama**: Drama scripts use a two-stage pattern (ADR 0041). Stage 1 (`normalize-drama-script`) produces structural content in `drafts/episode_N/script_plan_normalized_script.json`. Stage 2 (`create-episode-script`) invokes `ScriptGenerator` to append `image_prompt` and `video_prompt` fields without altering narrative prose (`agent_runtime_profile/.claude/references/generation-modes.md`).
- **Strict Schema Enforcement**: Pydantic models enforce valid enum values for shot types, duration boundaries, and entity references before writing to disk (`lib/script_models.py:60-98`).

Sources: `[lib/script_generator.py:109-170]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:12-16]()`

---

## 4. Driving the Asset and Generation Pipeline

Once the script skeleton is materialized into `scripts/episode_N.json`, the execution engine uses the active mode to drive asynchronous task creation in `server/services/generation_tasks.py`.

### Diagram: Natural Language to Code Entity Space (Asset Execution)

"Asset Pipeline Execution"
```mermaid
graph LR
    subgraph "Project State & Script"
        PS["scripts/episode_N.json & project.json"]
    end

    subgraph "Code Entity Space"
        GT["server.services.generation_tasks:execute_generation_task"] --> ST["execute_storyboard_task / execute_video_task"]
        ST --> Res["lib.generation.GenerationQueue"]
        Res --> Back["lib.backends.ImageBackend / VideoBackend / AudioBackend"]
        Back --> Persist["Artifact Persistence & thumbnails/"]
    end

    PS --> GT
```
Sources: `[server/services/generation_tasks.py:35-120]()`, `[lib/backends/base.py:1-50]()`

### Mode-Driven Execution Paths
- **Storyboard Path**: Tasks generate static image keyframes (`storyboards/{id}.png`) first. Subsequent video generation tasks consume these keyframes as starting frames (`image_url` or grid crops) (`agent_runtime_profile/CLAUDE.narration.md:30-31`).
- **Reference Video Path**: Skips storyboard generation entirely. Video generation tasks directly aggregate referenced asset inventory (`reference_images`) and pass them alongside `video_units[]` parameters to the underlying video backend (`agent_runtime_profile/.claude/agents/split-reference-video-units.md:6-7`).

Sources: `[agent_runtime_profile/CLAUDE.narration.md:28-31]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:6-10]()`

---

## 5. Integrity, Validation, and Draft/Quarantine Guardrails

To prevent data corruption during concurrent AI edits or UI updates, the asset and script pipelines enforce strict guardrails:

- **Atomic Writes with File Locking**: All modifications to `project.json` and script files utilize `portalocker` and atomic temporary-file replacement patterns (`lib/project_manager.py:19-25`).
- **Draft Quarantine (`.invalid.json`)**: When AI-generated script plans violate structural constraints, the parser blocks writing to the formal path. Instead, outputs are isolated in `drafts/episode_N/*.invalid.json` alongside detailed violation reports (`agent_runtime_profile/.claude/agents/split-reference-video-units.md:86-88`).
- **Revision Token Checks**: Patch operations (`patch_draft` / `patch_episode_script`) require explicit `base_revision` tokens to detect and reject concurrent write conflicts (`server/agent_runtime/sdk_tools/text_generation.py:120-143`).

Sources: `[lib/project_manager.py:19-35]()`, `[server/agent_runtime/sdk_tools/text_generation.py:120-158]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:85-90]()`

---

# Page: Assets, Derivatives, and the Lorebook

# Assets, Derivatives, and the Lorebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/references/workflow-plan.md
- agent_runtime_profile/.claude/skills/manage-project/SKILL.md
- frontend/src/components/canvas/lorebook/CharacterCard.test.tsx
- frontend/src/components/canvas/lorebook/CharacterCard.tsx
- frontend/src/components/canvas/lorebook/ProductCard.test.tsx
- frontend/src/components/canvas/lorebook/ProductCard.tsx
- frontend/src/components/canvas/lorebook/PropCard.test.tsx
- frontend/src/components/canvas/lorebook/PropCard.tsx
- frontend/src/components/canvas/lorebook/SceneCard.test.tsx
- frontend/src/components/canvas/lorebook/SceneCard.tsx
- frontend/src/i18n/en/assets.ts
- frontend/src/i18n/vi/assets.ts
- frontend/src/i18n/zh/assets.ts
- server/agent_runtime/sdk_tools/asset_inventory.py
- server/agent_runtime/sdk_tools/patch_episode_meta.py
- server/agent_runtime/sdk_tools/patch_project.py
- server/agent_runtime/sdk_tools/rename_asset.py
- server/agent_runtime/sdk_tools/retry_project_migration.py
- server/agent_runtime/sdk_tools/workflow_status.py
- server/routers/_asset_router_factory.py
- server/routers/assets.py

</details>



## Purpose and Scope
This page covers the asset domain in ArcReel, which manages persistent creative entities across projects and global pools. These include characters (with base looks and multi-derivative variations), scenes, props, and products. We detail the backend asset specifications, atomic upsert mechanisms, cascade renaming and file cleanup, asset fingerprints for cache invalidation, the global asset library, and the interactive Lorebook card UI components.

Sources: `agent_runtime_profile/.claude/skills/manage-project/SKILL.md` [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:1-20](), `server/routers/_asset_router_factory.py` [server/routers/_asset_router_factory.py:1-14]()

---

## 1. Asset Domain Models and Specifications
ArcReel organizes project-level assets inside the project metadata file (`project.json`) under four primary tables: `characters`, `scenes`, `props`, and `products`. These are governed centrally by type specifications defined in the codebase.

| Asset Type | Primary Key / Identifier | Sheet Field Name | Supports Derivatives | Description |
|---|---|---|---|---|
| `character` | `name` (slug/string) | `character_sheet` | Yes | Human or sentient entities with voice styles and appearance traits. |
| `scene` | `name` (slug/string) | `scene_sheet` | No | Locations and background settings where shots take place. |
| `prop` | `name` (slug/string) | `prop_sheet` | No | Object items interacted with by characters within a scene. |
| `product` | `name` (slug/string) | `product_sheet` | No | Commercial items featured in advertising content mode (`content_mode=ad`). |

Asset names are validated upon entry using `validate_asset_name` to prevent path traversal or unsafe characters [server/routers/_asset_router_factory.py:157-161]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User or Agent adds character '阿岚' with custom armor"]
    end
    subgraph "Code Entity Space"
        PM["ProjectManager.upsert_assets"] --> SPEC["ASSET_SPECS['character']"]
        SPEC --> VAL["validate_asset_name(req.name)"]
        VAL --> JSON["project.json -> characters"]
    end
    NL1 --> PM

    style NL1 fill:none,stroke:#000,stroke-width:1px
    style PM fill:none,stroke:#000,stroke-width:1px
    style SPEC fill:none,stroke:#000,stroke-width:1px
    style VAL fill:none,stroke:#000,stroke-width:1px
    style JSON fill:none,stroke:#000,stroke-width:1px
```

Sources: `server/routers/_asset_router_factory.py` [server/routers/_asset_router_factory.py:34-40](), `server/agent_runtime/sdk_tools/patch_project.py` [server/agent_runtime/sdk_tools/patch_project.py:46-68]()

---

## 2. Character Derivatives Architecture
Characters support a `derivatives` sub-table representing alternate lasting looks (e.g., battle armor, formal wear) that persist across scenes. 

- **Storage Structure**: Derivatives are stored under a character's entry as a mapping of derivative names to their appearance changes (`derivatives: { derivative_name: { description, image_path } }`) [server/agent_runtime/sdk_tools/patch_project.py:66-68]().
- **Script Mention**: In scripts and prompt authoring, derivatives are referenced using the syntax `@[character/derivative]`.
- **RMW Semantics**: Updates to derivatives merge by name: matching names update their descriptions, new names are inserted, and unmentioned derivatives are retained along with their generated sheets [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:39-43]().

Sources: `agent_runtime_profile/.claude/skills/manage-project/SKILL.md` [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:39-43](), `server/agent_runtime/sdk_tools/patch_project.py` [server/agent_runtime/sdk_tools/patch_project.py:62-68]()

---

## 3. Asset Upsert via `patch_project` and API Factories
Asset creation and modification are consolidated through the `mcp__arcreel__patch_project` SDK tool and the unified asset router factory (`server/routers/_asset_router_factory.py`) [server/routers/_asset_router_factory.py:1-13](), [server/agent_runtime/sdk_tools/patch_project.py:1-11]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UReq["Agent patch request: upsert character entry"]
    end
    subgraph "Code Entity Space"
        Tool["patch_project_tool._handler"] --> ReqVal["PatchProjectRequest.model_validate"]
        ReqVal --> CoreFunc["patch_project(...)"]
        CoreFunc --> RMW["ProjectManager Read-Modify-Write"]
        RMW --> Disk["Write updated project.json"]
    end
    UReq --> Tool

    style UReq fill:none,stroke:#000,stroke-width:1px
    style Tool fill:none,stroke:#000,stroke-width:1px
    style ReqVal fill:none,stroke:#000,stroke-width:1px
    style CoreFunc fill:none,stroke:#000,stroke-width:1px
    style RMW fill:none,stroke:#000,stroke-width:1px
    style Disk fill:none,stroke:#000,stroke-width:1px
```

- **Upsert Semantics**: If an asset name does not exist within the specified table, it is created. If it already exists, fields are merged cleanly without destroying un-targeted properties [server/agent_runtime/sdk_tools/patch_project.py:48-53]().
- **Validation Guards**: Field types (strings, string lists) are strictly enforced at the API boundary, throwing `UnprocessableError` on violations [server/routers/_asset_router_factory.py:83-91]().

Sources: `server/routers/_asset_router_factory.py` [server/routers/_asset_router_factory.py:1-14](), `server/agent_runtime/sdk_tools/patch_project.py` [server/agent_runtime/sdk_tools/patch_project.py:1-11]()

---

## 4. Renaming, Cleanup, and Fingerprints
Renaming assets across a project requires cascade updates to all referencing episodes, scripts, draft structures, associated files, and version histories [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:16-16]().

- **Cascade Renaming (`rename_asset`)**: The `mcp__arcreel__rename_asset` tool handles reference array updates, speaker field adjustments, and `@[name]` mention replacements across scripts [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:16-16](). It supports a `dry_run` mode to preview affected counts, episodes, and file movements [server/routers/_asset_router_factory.py:101-107]().
- **Asset Fingerprints**: Frontend stores (`useProjectsStore`) track asset cache validity via file fingerprints (`getAssetFingerprint(path)`). When a sheet image or reference file updates on disk, its fingerprint updates, forcing UI components (`CharacterCard`, `SceneCard`, `PropCard`) to bypass browser image caches safely [frontend/src/components/canvas/lorebook/CharacterCard.tsx:99-107](), [frontend/src/components/canvas/lorebook/SceneCard.tsx:60-62]().

Sources: `agent_runtime_profile/.claude/skills/manage-project/SKILL.md` [agent_runtime_profile/.claude/skills/manage-project/SKILL.md:16-16](), `server/routers/_asset_router_factory.py` [server/routers/_asset_router_factory.py:101-107](), `frontend/src/components/canvas/lorebook/CharacterCard.tsx:99-107]()

---

## 5. Global Asset Library
The global asset library enables cross-project reuse of characters, scenes, and props [server/routers/assets.py:1-49]().

- **Backend Architecture**: Managed via `AssetRepository` over SQLAlchemy models (`Asset`, `AssetDerivative`) backed by an async session factory [server/routers/assets.py:20-22](), [server/routers/assets.py:147-151]().
- **File Pools**: Files imported into the global library are copied into `_global_assets/{type}/{uuid}{ext}` relative to the projects root directory [server/routers/assets.py:90-96]().
- **API Endpoints**: 
  - `GET /assets`: Lists and filters global library assets by type or search query (`q`) [server/routers/assets.py:139-151]().
  - `POST /assets`: Creates a global asset with optional image uploads and size validation [server/routers/assets.py:164-192]().

Sources: `server/routers/assets.py` [server/routers/assets.py:1-49](), [server/routers/assets.py:139-192]()

---

## 6. Lorebook Card UI Components
The frontend provides dedicated React component cards for each asset type within the Lorebook / asset sidebar view (`CharacterCard`, `SceneCard`, `PropCard`) [frontend/src/components/canvas/lorebook/CharacterCard.tsx:86-97](), [frontend/src/components/canvas/lorebook/SceneCard.tsx:48-58](), [frontend/src/components/canvas/lorebook/PropCard.tsx:48-58]().

- **Interactive Capabilities**:
  - **Prompt Preview**: Invokes `API.previewAssetPrompt` to inspect rendered image prompts from current description drafts without saving [frontend/src/components/canvas/lorebook/CharacterCard.test.tsx:32-47]().
  - **Library Integration**: Includes `AddToLibraryButton` to export local assets back to the global pool [frontend/src/components/canvas/lorebook/CharacterCard.tsx:6-6]().
  - **Busy Guards**: `rejectIfAssetBusy` prevents modifications, file uploads, or library exports while background generation or image editing tasks are in flight for that specific resource [frontend/src/components/canvas/lorebook/CharacterCard.tsx:134-135](), [frontend/src/components/canvas/lorebook/CharacterCard.test.tsx:117-132]().
  - **Character Derivatives Modal/UI**: Manages secondary appearance variants (`CharacterDerivativesButton`) alongside voice sample playback (`VoiceSampleButton`) [frontend/src/components/canvas/lorebook/CharacterCard.tsx:17-19]().

Sources: `frontend/src/components/canvas/lorebook/CharacterCard.tsx` [frontend/src/components/canvas/lorebook/CharacterCard.tsx:1-53](), `frontend/src/components/canvas/lorebook/CharacterCard.test.tsx` [frontend/src/components/canvas/lorebook/CharacterCard.test.tsx:32-47]()

---

# Page: Project Import, Export, and Migrations

# Project Import, Export, and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agents/project-migrations.md
- docs/security/threat-model.md
- lib/artifacts/version_manager.py
- server/auth.py
- server/services/presentation/presentation_read_model.py
- server/services/project/project_archive.py
- server/services/tasks/narration_delivery_tasks.py
- tests/integration/server/services/project/test_project_archive_service.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_auth.py
- website/docs/guide/faq.md
- website/docs/guide/jianying-export.md
- website/docs/guide/market.md
- website/docs/guide/providers.md
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/faq.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/jianying-export.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/market.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/providers.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



This page covers the subsystems responsible for the portability, structural validation, and version-to-version schema migrations of ArcReel projects. It details the `ProjectArchiveService` ZIP export and import lifecycle, data conflict policies, repair-on-import behavior, the `lib/project/project_migrations` framework with failure guards, and specialized exports for external post-production tools such as Jianying (CapCut).

---

## 1. Project Archive Service

The `ProjectArchiveService` handles conversion between the on-disk project directory structure and a portable ZIP archive. It ensures projects can be transferred between different ArcReel instances while preserving assets, metadata, and version history.

### 1.1 Export Scopes and Manifest
The archive system supports two distinct export scopes defined in `ProjectArchiveService`:
*   **Full (`full`)**: Includes all project data, including the complete version history under the `versions/` directory [server/services/project_archive.py:178]().
*   **Current (`current`)**: A flattened export containing only the files currently referenced by `project.json` and episode scripts [server/services/project_archive.py:178]().

Every export package includes an `arcreel-export.json` manifest file at the root of the archive [server/services/project_archive.py:23](). This manifest stores metadata about the export version, original project name, archive format version, and timestamps [server/services/project_archive.py:213-219]().

### 1.2 Data Flow: Export Process
The export workflow follows a snapshot-then-archive pattern to ensure consistency on disk.

Title: Project Archive Export Flow
```mermaid
graph TD
    A["API Request: GET /api/v1/projects/{name}/export"] --> B["ProjectArchiveService.export_project"]
    B --> C["ProjectArchiveService._prepare_export_snapshot"]
    C --> D["ArchiveDiagnostics.get_export_diagnostics"]
    D --> E["Write arcreel-export.json Manifest"]
    E --> F["Compress Snapshot to ZIP"]
    F --> G["Remove Temporary Snapshot Directory"]
    G --> H["Return Streaming Response / File"]
```
Sources: [server/services/project_archive.py:22-114](), [server/services/project_archive.py:174-270]()

---

## 2. Import Conflict Resolution and Policies

Importing a project extracts a ZIP archive, validates its structure, and resolves potential naming collisions with existing projects in the data directory.

### 2.1 Conflict Policies
When the project name inside the imported archive already exists locally, `ProjectArchiveService.import_project_archive` applies one of three conflict policies:
*   **Prompt**: Returns a `409 Conflict` HTTP status carrying the conflicting name, prompting the frontend to display a resolution dialog [server/routers/projects.py:114-122]().
*   **Overwrite**: Deletes the existing project directory recursively and replaces it with the imported contents [server/services/project_archive.py:343-345]().
*   **Rename**: Generates a new unique project name (appending a numeric suffix) and updates internal metadata accordingly [server/services/project_archive.py:339-341]().

### 2.2 Import and Validation Data Flow

Title: Import Request Handling and Data Validation
```mermaid
graph TD
    A["POST /api/v1/projects/import"] --> B["ProjectArchiveService.import_project_archive"]
    B --> C{"Project Exists?"}
    C -- "Yes" --> D{"ImportConflictPolicy"}
    D -- "prompt" --> E["Return 409 Conflict"]
    D -- "overwrite" --> F["shutil.rmtree existing directory"]
    D -- "rename" --> G["Generate unique name suffix"]
    C -- "No" --> H["Extract ZIP to Temporary Dir"]
    F --> H
    G --> H
    H --> I["DataValidator.validate_project_directory"]
    I --> J{"Valid Structure?"}
    J -- "No" --> K["Return 400 with ArchiveDiagnostics"]
    J -- "Yes" --> L["Move to projects/ and Return 200"]
```
Sources: [server/routers/projects.py:90-146](), [server/services/project_archive.py:317-425](), [lib/data_validator.py:330-380]()

---

## 3. Data Validation and Repair-on-Import

The `DataValidator` class maintains project health and structural integrity, operating during imports to prevent corrupted data entry and during exports to compile diagnostic health reports.

### 3.1 Validation Levels
Diagnostic results are categorized into three severity buckets in `ArchiveDiagnostics`:
1.  **Blocking**: Critical structural errors (such as a missing `project.json` or invalid JSON schema) that halt the operation [server/services/project_archive.py:54]().
2.  **Auto-Fixed**: Minor discrepancies corrected automatically by the validator [server/services/project_archive.py:55]().
3.  **Warnings**: Non-critical issues (such as a referenced character image missing from disk, while the project remains loadable) [server/services/project_archive.py:56]().

### 3.2 Repair Mechanics
During imports, the validator performs targeted repairs:
*   **Path Normalization**: Converts backslashes to forward slashes and trims whitespace from asset references [lib/data_validator.py:93-94]().
*   **Reference Resolution**: Verifies that paths cited in scripts exist relative to the project root directory [lib/data_validator.py:111-117]().
*   **Schema Check**: Ensures consistency across `ARCHIVE_FORMAT_VERSION` boundaries [server/services/project_archive.py:24]().

**Key Functions:**
*   `DataValidator.validate_project_directory`: [lib/data_validator.py:330-380]()
*   `DataValidator._resolve_existing_path`: [lib/data_validator.py:87-119]()
*   `ProjectArchiveService._prepare_import_snapshot`: [server/services/project_archive.py:440-520]()

Sources: [lib/data_validator.py:19-68](), [lib/data_validator.py:87-119](), [server/services/project_archive.py:52-114]()

---

## 4. Project Schema Migrations Framework

When project structures evolve across versions, the `lib/project/project_migrations/` framework automatically upgrades older project directories to match current runtime expectations [docs/agents/project-migrations.md:1-11]().

### 4.1 Migration Architecture and Failure Guards
The migration runner iterates through ordered version steps, applying transformations to project metadata, scripts, and asset inventories.
*   **Backups**: Input directories are safely backed up using `lib/project/project_migrations/backups.py` before any mutation occurs. Migrators that manage their own backups are registered under `_MIGRATORS_WITH_OWNED_BACKUP` [docs/agents/project-migrations.md:33-39]().
*   **Artifact Backfill Outcomes**: Changes to artifact inventories return an `ArtifactBackfillOutcome` report (`lib/project/project_migration_report.py`), which the runner serializes into `.migration_report.json` inside the project directory [docs/agents/project-migrations.md:3-11]().
*   **Failure Protection**: If a project schema exhibits an unrecoverable shape (such as missing bound episode identifiers or conflicting binding formats), the migration runner halts with a precheck rejection, naming the offending file without modifying disk state [docs/agents/project-migrations.md:33-39]().

Title: Project Schema Migration Pipeline
```mermaid
graph TD
    A["Project Load / Startup Check"] --> B["Check Project Schema Version"]
    B -- "Older Schema" --> C["lib/project/project_migrations.migrate_project_dir"]
    C --> D["Create Safe Backup via backups.py"]
    D --> E["Execute Sequential Migration Steps v_n -> v_n+1"]
    E --> F{"Migration Successful?"}
    F -- "No" --> G["Halt & Emit Precheck Rejection (No Disk Mutation)"]
    F -- "Yes" --> H["Generate .migration_report.json"]
    H --> I["Update project.json Schema Version"]
    B -- "Current Schema" --> J["Pass-through"]
```
Sources: [docs/agents/project-migrations.md:1-39]()

---

## 5. Jianying (CapCut) Draft Export

The `JianyingDraftService` generates a `.zip` containing a Jianying-compatible draft folder structure, enabling users to perform final multi-track video editing, timeline adjustments, subtitle styling, and color grading in desktop NLE software [server/services/jianying_draft_service.py:1-45]().

### 5.1 Implementation Details
The service utilizes the `pyJianYingDraft` library to construct the target JSON metadata (`draft_info.json` for version 6+ or `draft_content.json` for version 5.x) [server/services/jianying_draft_service.py:17]().

**Process Flow:**
1.  **Asset Collection**: The service scans episode scripts for segments containing valid `video_clip` paths [server/services/jianying_draft_service.py:57-87]().
2.  **Timeline Construction**:
    *   **Video Track**: Media clips are arranged sequentially on the primary video track [server/services/jianying_draft_service.py:120-166]().
    *   **Subtitle Track**: For narration mode, original novel text blocks are synchronized as text clips aligned with video boundaries [server/services/jianying_draft_service.py:169-178]().
3.  **Path Mapping**: Because Jianying requires absolute paths for media assets, relative clip references are resolved against the user's local draft directory [server/services/jianying_draft_service.py:184-206]().

### 5.2 System Integration Diagram

Title: Jianying Draft Generation and Code Mapping
```mermaid
graph LR
    subgraph "FastAPI Router"
        R["server/routers/projects.py"] -- "calls" --> S["JianyingDraftService.export_episode_draft"]
    end

    subgraph "JianyingDraftService"
        S -- "1. Load" --> L["ProjectManager.load_script"]
        S -- "2. Build" --> B["_generate_draft"]
        S -- "3. Patch" --> P["_replace_paths_in_draft"]
    end

    subgraph "External Libs"
        B -- "uses" --> JD["pyJianYingDraft"]
    end

    P -- "output" --> Z["ZIP File Archive"]
```
Sources: [server/services/jianying_draft_service.py:35-206](), [server/routers/projects.py:218-250]()

---

## 6. Frontend Integration

The React frontend manages archival tasks, export scopes, and specialized NLE formats through dedicated modal workflows.

### 6.1 Export Workflow
1.  The user clicks the export control within the interface shell [frontend/src/components/layout/GlobalHeader.test.tsx:163]().
2.  The `ExportScopeDialog` component opens, offering "Full", "Current", or "Jianying Draft" choices [frontend/src/components/layout/ExportScopeDialog.tsx:8-125]().
3.  Standard archive exports request a short-lived download token from the API [frontend/src/components/layout/GlobalHeader.test.tsx:170]().
4.  A hidden anchor element triggers a browser download using the authentication token [frontend/src/components/layout/GlobalHeader.tsx:21-29]().

### 6.2 Jianying Export Parameters
When Jianying export is selected, the dialog presents specialized configuration fields [frontend/src/components/layout/ExportScopeDialog.tsx:128-180]().
*   **Episode Selector**: Allows targeting specific episodes for export [frontend/src/components/layout/ExportScopeDialog.tsx:143-161]().
*   **Draft Path**: A path input field for the local Jianying project directory, stored in browser `localStorage` [frontend/src/components/layout/ExportScopeDialog.tsx:41-43]().
*   **Version Selection**: Targets either Jianying 5.x or 6.0+ format schemas [frontend/src/components/layout/ExportScopeDialog.tsx:164-178]().

Sources: [frontend/src/components/layout/ExportScopeDialog.tsx:1-180](), [frontend/src/components/layout/GlobalHeader.test.tsx:129-174](), [frontend/src/components/layout/GlobalHeader.tsx:21-29]()

---

# Page: Projects API and Frontend

# Projects API and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/canvas/OverviewCanvas.test.tsx
- frontend/src/components/canvas/OverviewCanvas.tsx
- frontend/src/components/layout/GlobalHeader.test.tsx
- frontend/src/components/layout/GlobalHeader.tsx
- frontend/src/components/pages/AssetLibraryPage.tsx
- frontend/src/components/pages/CreateProjectModal.test.tsx
- frontend/src/components/pages/CreateProjectModal.tsx
- frontend/src/components/pages/ProjectSettingsPage.tsx
- frontend/src/components/pages/ProjectsPage.test.tsx
- frontend/src/components/pages/ProjectsPage.tsx
- frontend/src/components/pages/settings/MediaModelSection.test.tsx
- frontend/src/components/pages/settings/MediaModelSection.tsx
- frontend/src/components/shared/LayeredModelFields.test.tsx
- frontend/src/components/shared/LayeredModelFields.tsx
- frontend/src/components/shared/ModelConfigSection.test.tsx
- frontend/src/components/shared/ModelConfigSection.tsx
- frontend/src/components/shared/VideoModelSpecBar.test.tsx
- frontend/src/components/shared/VideoModelSpecBar.tsx
- frontend/src/hooks/useModelCandidates.test.tsx
- frontend/src/hooks/useModelCandidates.ts
- frontend/src/hooks/useProjectEventsSSE.test.tsx
- frontend/src/hooks/useProjectEventsSSE.ts
- frontend/src/i18n/en/templates.ts
- frontend/src/i18n/types.ts
- frontend/src/i18n/vi/auth.ts
- frontend/src/i18n/vi/templates.ts
- frontend/src/i18n/zh/templates.ts
- frontend/src/stores/app-store.ts
- frontend/src/stores/projects-store.test.ts
- frontend/src/stores/projects-store.ts
- frontend/src/stores/stores.test.ts
- frontend/src/types/workspace.ts
- frontend/src/utils/project-changes.test.ts
- frontend/src/utils/project-changes.ts

</details>



This section documents the integration between the FastAPI backend and the React frontend for project management. It covers the RESTful lifecycle of projects, the real-time event system via Server-Sent Events (SSE), project dashboard UI (`ProjectsPage`), creation flows (`CreateProjectModal`), project settings (`ProjectSettingsPage`), and workspace navigation.

## REST API for Projects

The project API is implemented in `server/routers/projects.py` and provides endpoints for CRUD operations, importing/exporting archives, and generating project-level metadata. It initializes a global `ProjectManager` and `StatusCalculator` instance to interface with the filesystem [server/routers/projects.py:50-51]().

### Project Lifecycle Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/projects` | Lists all projects with computed status summaries [server/routers/projects.py:284](). |
| `POST` | `/api/v1/projects` | Creates a new project directory and initializes `project.json` [server/routers/projects.py:330](). |
| `GET` | `/api/v1/projects/{name}` | Retrieves full project data, including script content and enriched status [server/routers/projects.py:387](). |
| `PATCH` | `/api/v1/projects/{name}` | Updates project metadata (title, style, backends) [server/routers/projects.py:438](). |
| `DELETE` | `/api/v1/projects/{name}` | Deletes the project directory from disk [server/routers/projects.py:557](). |

### Project Data Flow
The API serves as a thin wrapper around `ProjectManager` and `StatusCalculator`. When a project is requested, the server reads the filesystem, calculates progress metrics (e.g., number of generated storyboards), and injects these into the response.

**Project Data Transformation:**
1.  **Read:** `ProjectManager.load_project(name)` reads the raw `project.json` [server/routers/projects.py:397]().
2.  **Calculate:** `StatusCalculator.enrich_project(name, data)` computes `current_phase` and `phase_progress` [server/routers/projects.py:408]().
3.  **Fingerprint:** `compute_asset_fingerprints(project_path)` generates hashes for images/videos to enable cache busting [server/routers/projects.py:31, 410]().

### Project Import and Export
The system uses `ProjectArchiveService` to handle ZIP-based portability [server/routers/projects.py:68]().
- **Export:** To prevent unauthorized downloads, the frontend first calls `/export/token` to get a short-lived JWT [server/routers/projects.py:208-214](). This token is used as a query parameter for the native browser download at `/export` [server/routers/projects.py:237-241]().
- **Import:** Supports conflict policies (`prompt`, `overwrite`, `rename`) via the `/projects/import` endpoint [server/routers/projects.py:137-143](). It uses `asyncio.to_thread` to prevent blocking the event loop during large file writes [server/routers/projects.py:162]().

Sources: `server/routers/projects.py`, `frontend/src/api.ts`, `frontend/src/types/project.ts`

## Projects Dashboard and Creation UI (`ProjectsPage` & `CreateProjectModal`)

The project lobby interface (`ProjectsPage.tsx`) implements the director's darkroom aesthetic. It renders active project cards, summary statistics, and highlights the currently active editing project via `NowEditingCard` [frontend/src/components/pages/ProjectsPage.tsx:123-186]().

### Key UI Subsystems
- **Project Activity Score:** `projectActivityScore` ranks projects based on phase progression and production status, picking the top candidate as the featured project [frontend/src/components/pages/ProjectsPage.tsx:77-98]().
- **CreateProjectModal:** Manages multi-step project initialization, accepting template selections, content modes (`narration`, `drama`, `ad`), and generation modes (`storyboard` vs `reference_video`).

Sources: `frontend/src/components/pages/ProjectsPage.tsx`, `frontend/src/components/pages/CreateProjectModal.tsx`

## Project Settings and Model Configuration (`ProjectSettingsPage`)

The project settings page (`ProjectSettingsPage.tsx`) allows directors to override global defaults for video/image/audio backends, custom model selections, narration speeds, and character voice bindings on a per-project basis [frontend/src/components/pages/ProjectSettingsPage.tsx:104-160]().

- **ModelConfigSection:** Encapsulates tiered media model configurations, resolution pickers, and duration constraints [frontend/src/components/shared/ModelConfigSection.tsx:1-124](). It performs layered fallback resolution: project-level overrides → project default model → global channel default → system default.

Sources: `frontend/src/components/pages/ProjectSettingsPage.tsx`, `frontend/src/components/shared/ModelConfigSection.tsx`

## TypeScript API Client

The frontend interacts with the backend through a typed `API` class in `frontend/src/api.ts`.

### Key Functions
- `API.request<T>(endpoint, options)`: Core fetch wrapper that injects `Authorization` headers [frontend/src/api.ts:246-249]().
- `API.openProjectEventStream(options)`: Establishes an `EventSource` connection for project-specific updates [frontend/src/api.ts:120-125]().
- `ConflictError`: Thrown during file uploads (HTTP 409) to allow the UI to prompt for rename or replace [frontend/src/api.ts:72-81]().

Sources: `frontend/src/api.ts`

## Real-time Updates via SSE (`useProjectEventsSSE`)

ArcReel uses Server-Sent Events to keep the UI in sync with background workers and filesystem changes.

### useProjectEventsSSE Hook
This hook manages the lifecycle of the project event stream (`useProjectEventsSSE.ts`). It listens for two primary event types:
1.  **Snapshot:** A full state of the project sent upon connection [frontend/src/api.ts:126]().
2.  **Changes:** A batch of incremental updates processed via `groupChangesByType` and prioritized using `getChangePriority` [frontend/src/hooks/useProjectEventsSSE.ts:37-65](). Completion actions like `storyboard_ready` and `video_ready` are tracked via `COMPLETION_ACTIONS` [frontend/src/utils/project-changes.ts:14-21]().

Title: "Event Propagation Pipeline (Natural Language Space to Code Entity Space)"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Worker Finishes Video Generation"] --> NL2["User Receives Live Progress Notification"]
    end

    subgraph "CodeEntitySpace"
        CE1["GenerationWorker"] -- "completes task" --> CE2["project_change_source"]
        CE2 -- "broadcast via SSE" --> CE3["API.openProjectEventStream"]
        CE3 -- "onChanges callback" --> CE4["useProjectEventsSSE"]
        CE4 -- "groupChangesByType" --> CE5["useProjectsStore.refreshProject"]
        CE5 -- "re-render" --> CE6["TimelineCanvas"]
    end

    CE2 -.->|"notifies"| CE3
    CE4 -.->|"consumes"| CE3
```

Sources: `frontend/src/hooks/useProjectEventsSSE.ts`, `frontend/src/utils/project-changes.ts`, `frontend/src/api.ts`

## Studio UI and Workspace Navigation (`GlobalHeader` & `OverviewCanvas`)

The workspace header (`GlobalHeader.tsx`) coordinates phase progress tracking, project switching (`ProjectMenu`), and export triggers including ZIP bundles and Jianying/CapCut draft exports [frontend/src/components/layout/GlobalHeader.tsx:44-171]().

- **OverviewCanvas:** Orchestrates project synopses, asset counts, cost breakdowns via `useCostStore`, and asynchronous file uploads with 409 conflict handling [frontend/src/components/canvas/OverviewCanvas.tsx:46-184]().
- **Asset Fingerprinting:** Because AI assets are frequently overwritten while retaining filenames, backend-computed hashes (`asset_fingerprints`) are appended as query parameters (e.g., `?v=abc123`) to bypass browser caching [server/routers/projects.py:31, 410]().

Title: "Workspace Navigation and Component Resolution"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Director Switches Project View"] --> NL2["Workspace Renders Active Sub-Resources"]
    end

    subgraph "CodeEntitySpace"
        R1["/characters"] --> C1["CharactersPage"] --> E1["CharacterCard"]
        R2["/episodes/:id"] --> C2["TimelineCanvas"] --> E2["VersionTimeMachine"]
        R3["/settings"] --> C3["ProjectSettingsPage"] --> E3["ModelConfigSection"]
    end

    NL1 -.-> R1
    NL1 -.-> R2
    NL1 -.-> R3
```

Sources: `frontend/src/components/layout/GlobalHeader.tsx`, `frontend/src/components/canvas/OverviewCanvas.tsx`, `frontend/src/components/canvas/StudioCanvasRouter.tsx`

---

# Page: Script and Prompt Pipeline

# Script and Prompt Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md
- docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md
- server/draft_workflow.py
- server/text_generation.py
- tests/integration/server/agent_runtime/sdk_tools/sdk_tools_support.py
- tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py
- tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_narration_segments.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py
- tests/integration/server/agent_runtime/sdk_tools/test_text_generation.py

</details>



## Purpose and Scope

The Script and Prompt Pipeline manages the transformation of raw source material—such as novels, scripts, or product briefs—into structured, validated, and executable video scripts with rendered AI prompts. This subsystem bridges textual narratives and media generation engines by applying rigid schema validations, multi-stage draft workflows, quarantine mechanisms for malformed outputs, and a template rendering engine. 

For deep technical details, see the child pages:
- [Script Plan and Review Gate](#3.1)
- [Drafts, Quarantine, and Prompt Authoring](#3.2)
- [Prompt Template Engine](#3.3)
- [Reference Video Units](#3.4)

***

## Pipeline Architecture Overview

The transformation pipeline coordinates several domain modules across `lib/script/`, `lib/prompts/`, and `server/`. Requests are structured via `TextGenerationRequest` [server/text_generation.py:105-133]() and processed through specialized generation handlers that enforce schema compliance before committing artifacts to disk.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Novel / Script Source Text"] --> B["Script Plan Generation"]
        B --> C["Review Gate & Materialization"]
        C --> D["Prompt Authoring & Visual Layer"]
    end

    subgraph "Code Entity Space"
        E["server/text_generation.py:TextGenerationRequest"] --> F["lib/script/script_generator.py:ScriptGenerator"]
        F --> G["server/draft_workflow.py:revalidate_reference_script_plan_draft"]
        G --> H["lib/artifacts/formal_write.py:formal_write_transaction"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [server/text_generation.py:105-133](), [server/draft_workflow.py:148-195]()

***

## 3.1 Script Plan and Review Gate

The first phase of script processing normalizes raw source texts into structured intermediate representations known as script plans. This tier involves source loading, script generation via Large Language Models, structural validation, and review gates [docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md:1-27](). Once reviewed, the script plan materializes into the formal project script [docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md:1-31]().

For detailed implementations involving `source_loader`, `script_generator`, `script_structure_validator`, and the frontend `ScriptReviewGate`, see [Script Plan and Review Gate](#3.1).

Sources: [docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md:1-27](), [docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md:1-31]()

***

## 3.2 Drafts, Quarantine, and Prompt Authoring

When edits or automated generations fail schema validation or contain structural violations, the pipeline diverts payloads into a quarantine workflow. The draft subsystem manages open, patch, discard, and promotion operations while isolating invalid outputs into `.invalid.json` quarantine envelopes [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent/User Draft Edit"] --> B["Draft Validation & Schema Check"]
        B -- "Valid" --> C["Promote to Formal Script"]
        B -- "Violation Detected" --> D["Quarantine Envelope (.invalid.json)"]
        D --> E["Manual or Agent Repair"]
        E --> B
    end

    subgraph "Code Entity Space"
        F["server/draft_workflow.py:PatchDraftRequest"] --> G["lib/script/draft_violation.py:collect_violations"]
        G --> H["lib/script/draft_quarantine.py:quarantine_and_report"]
        H --> I["server/draft_workflow.py:PromoteDraftRequest"]
    end

    A -.-> F
    B -.-> G
    D -.-> H
    C -.-> I
```

Sources: [server/draft_workflow.py:92-118](), [lib/script/draft_quarantine.py:1-60](), [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]()

For detailed documentation on revision conflict handling and `ShotDetail` prompt editors, see [Drafts, Quarantine, and Prompt Authoring](#3.2).

Sources: [server/draft_workflow.py:92-118](), [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]()

***

## 3.3 Prompt Template Engine

The prompt template engine, located within `lib/prompts/`, is responsible for assembling prompts using structured templates, variable binding, and variant partials. It supports distinct generation modes (storyboard, narration, drama, and reference video) through a unified rendering architecture.

For full coverage of prompt forms, built-in templates, and the prompt template settings API, see [Prompt Template Engine](#3.3).

Sources: [server/text_generation.py:45-46]()

***

## 3.4 Reference Video Units

The `reference_video` generation mode introduces specialised unit-splitting agents, duration prechecks, and speech-rate-driven validation [tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py:48-89](). This pipeline handles batch admissions and ensures generated video units conform to model capability constraints.

For end-to-end details on unit splitting, the `reference_videos` router, and validation rules, see [Reference Video Units](#3.4).

Sources: [tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py:48-89]()

---

# Page: Script Plan and Review Gate

# Script Plan and Review Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md
- docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md
- frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.test.tsx
- frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx
- frontend/src/components/canvas/timeline/ScriptReviewGate.test.tsx
- frontend/src/components/canvas/timeline/ScriptReviewGate.tsx
- frontend/src/components/shared/VideoModelUnresolvedNotice.tsx
- frontend/src/components/ui/ConfirmDialog.tsx
- frontend/src/hooks/useScriptReviewDraft.test.tsx
- frontend/src/hooks/useScriptReviewDraft.ts
- server/draft_workflow.py
- server/text_generation.py
- tests/integration/server/agent_runtime/sdk_tools/sdk_tools_support.py
- tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py
- tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_narration_segments.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py
- tests/integration/server/agent_runtime/sdk_tools/test_text_generation.py

</details>



## Purpose and Scope

Section 3.1 covers the `lib/script/` domain core and the associated frontend review UI. This subsystem handles the transformation of raw narrative or text sources into validated, structured script plans, manages draft quarantines when structural or constraint violations occur, and provides the review gates (`ScriptReviewGate` and reference script preview panels) where users inspect, edit, and confirm script structures before materializing them into formal project scripts.

---

## Backend Subsystem: `lib/script/`

The backend script pipeline is structured around several modular components within `lib/script/` and orchestration services in `server/text_generation.py` and `server/draft_workflow.py`.

### Key Modules and Roles

*   **`source_loader`**: Responsible for locating, reading, and parsing raw source text files from disk using path resolution utilities defined in `lib/episode/episode_paths.py` [server/text_generation.py:31-36]().
*   **`script_generator` (`ScriptGenerator`)**: Integrates with `TextGenerator` and text backends to execute LLM-driven structuring tasks [server/text_generation.py:27](). It builds specialized prompts (`lib/prompts/prompt_builders_script.py`) to chunk novels or scripts into structured formats [server/text_generation.py:45-46]().
*   **`script_models`**: Defines Pydantic models and skeleton structures for various content modes, including `NarrationScriptPlanDraft`, `build_drama_normalized_script_model()`, and `build_reference_units_script_plan_model()` [server/text_generation.py:80-84]().
*   **`script_structure_validator` & `draft_violation`**: Validates generated script plans against strict schema rules, duration tier bounds, and reference constraints, collecting `DraftViolation` objects via `collect_violations()` [server/text_generation.py:61]().
*   **`script_review`**: Computes content fingerprints (`script_review.content_fingerprint()`) to track formal script currencies and verify integrity across revisions [server/text_generation.py:48,165]().
*   **`draft_quarantine`**: Manages quarantined draft artifacts (`.invalid.json`) when script generation or patch operations fail validation checks. It provides isolation, reporting, and repair workflows (`quarantine_and_report()`, `read_quarantine()`, `clear_quarantine()`) [server/text_generation.py:49-60]().

Sources: [server/text_generation.py:1-93](), [server/draft_workflow.py:1-71]()

---

## Script Pipeline Data Flow (ADR-0041 & ADR-0080)

ArcReel employs a structured pipeline where text source materials pass through generation, validation, review, and materialization phases. Per **ADR-0041** and **ADR-0080**, content confirmation transitions the script plan directly into the formal episode script.

```mermaid
graph TD
    "RawSourceText"["Raw Source Text (Novel / Brief)"] -->|"source_loader / ScriptGenerator"| "ScriptPlanGen"["Script Plan Generation"]
    "ScriptPlanGen" -->|"collect_violations"| "Validator"{"Validation Pass?"}
    
    Validator -->|"Fails Constraints"| "Quarantine"["Quarantine (.invalid.json) via draft_quarantine"]
    Quarantine -->|"Agent Repair / patch_draft"| "Validator"
    
    Validator -->|"Passes"| "ReviewGate"["Web Review Gate (ScriptReviewGate)"]
    ReviewGate -->|"User Confirmation (ADR-0080)"| "Materialize"["Formal Script Materialization (scripts/episode_N.json)"]
    Materialize -->|"Prompt Authoring"| "PromptAuth"["Visual Prompt Generation (image_prompt / video_prompt)"]

    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```

Sources: [docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md:1-27](), [docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md:1-31]()

---

## Review Gate and Frontend Integration

The frontend materializes script review through dedicated React components that interface with script review state endpoints.

### `ScriptReviewGate` Component

Located at `frontend/src/components/canvas/timeline/ScriptReviewGate.tsx`, this component renders structured review interfaces for `drama` and `narration` content modes.

*   **Pending Review State**: Renders editable scene cards (`DramaSceneCard`) with utterance list editors (`UtteranceListEditor`) and source text inputs (`AutoTextarea`) [frontend/src/components/canvas/timeline/ScriptReviewGate.tsx:117-164]().
*   **Confirmed State**: Locks inputs, displays read-only utterances or text summaries, and provides navigation to the episode timeline (`onOpenTimeline`) [frontend/src/components/canvas/timeline/ScriptReviewGate.tsx:108-155]().
*   **Conflict Handling**: Automatically transitions to read-only mode if a save operation is rejected due to concurrent confirmation [frontend/src/components/canvas/timeline/ScriptReviewGate.test.tsx:156-172]().

### `ReferenceScriptPlanPreviewPanel` Component

Located at `frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx`, this panel manages reference-video script plans.

*   **Structured Display Units**: Transforms draft or formal units into uniform display items with syntax highlighting (`ScriptHighlight`) and mention lookups (`MentionLookup`) [frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx:51-104]()
*   **Duration Tier Validation**: Dynamically evaluates whether selected unit durations conform to model capabilities and reference image constraints (`unitDurationTiers`) [frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx:134-150]()
*   **Scene Reference Warnings**: Warns users if a video unit fails to reference a registered scene asset while allowing review confirmation to proceed [frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.test.tsx:136-146]()

Sources: [frontend/src/components/canvas/timeline/ScriptReviewGate.tsx:1-197](), [frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx:1-177]()

---

## System-to-Code Mapping

To bridge natural language requirements with concrete codebase entities, the following component mapping details the script planning and review subsystem:

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_PLAN["Script Planning"]
        NL_VAL["Draft Validation & Quarantine"]
        NL_REV["Review Gate Confirmation"]
        NL_MAT["Formal Script Materialization"]
    end

    subgraph "Code Entity Space"
        NL_PLAN -->|"Executes via"| SG["lib/script/script_generator.py : ScriptGenerator"]
        NL_VAL -->|"Enforces via"| DQ["lib/script/draft_quarantine.py : quarantine_and_report"]
        NL_VAL -->|"Checks via"| SV["lib/script/script_structure_validator.py"]
        NL_REV -->|"Rendered in"| SRG["frontend/src/components/canvas/timeline/ScriptReviewGate.tsx"]
        NL_REV -->|"Rendered in"| RPP["frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx"]
        NL_MAT -->|"Recorded in"| DW["server/draft_workflow.py : revalidate_reference_script_plan_draft"]
    end

    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```

Sources: [server/text_generation.py:44-84](), [server/draft_workflow.py:148-205](), [frontend/src/components/canvas/timeline/ScriptReviewGate.tsx:33-53](), [frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx:27-34]()

---

# Page: Drafts, Quarantine, and Prompt Authoring

# Drafts, Quarantine, and Prompt Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/canvas/timeline/ShotDetail.pending-prompt.test.tsx
- frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx
- frontend/src/components/canvas/timeline/ShotDetail.tsx
- frontend/src/components/canvas/timeline/ShotList.ad.test.tsx
- frontend/src/components/canvas/timeline/ShotList.pending-authoring.test.tsx
- frontend/src/components/canvas/timeline/ShotList.tsx
- frontend/src/components/shared/PromptPreviewButton.test.tsx
- frontend/src/components/shared/PromptPreviewButton.tsx
- frontend/src/test/factories.ts
- frontend/src/types/script.ts
- server/agent_runtime/sdk_tools/episode_planning.py
- server/draft_workflow.py
- server/text_generation.py
- tests/integration/server/agent_runtime/sdk_tools/sdk_tools_support.py
- tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py
- tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_narration_segments.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py
- tests/integration/server/agent_runtime/sdk_tools/test_text_generation.py

</details>



## Purpose and Scope
This document details the engineering architecture governing script and prompt drafting, validation quarantine (`.invalid.json`), revision conflict mitigation, pending prompt fill-in states, and the frontend `ShotDetail` prompt editors. It sits at the seam between raw text decomposition (Script Planning) and structured asset generation in ArcReel.

Sources: `server/draft_workflow.py:1-70`(), `server/text_generation.py:1-50`()

---

## 1. Revisioned Draft Workflow (`open`, `patch`, `discard`, `promote_draft`)

When agents or users modify intermediate script plans or prompt authoring targets, changes are isolated through a revisioned draft lifecycle handled by `server/draft_workflow.py` and exposed via MCP SDK tools in `server/agent_runtime/sdk_tools/text_generation.py`.

The workflow consists of four primitives:
1. `open_draft`: Loads existing formal scripts or opens a scratchpad draft without modifying official project files [tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py:117-126]().
2. `patch_draft`: Applies partial dictionary edits against a `base_revision`, verifying hashes to prevent race conditions.
3. `discard_draft`: Clears the quarantine/draft envelope and restores state.
4. `promote_draft`: Re-validates the draft structure, computes hash changes, and commits it into formal project storage (`server/draft_workflow.py`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        OD["open_draft_tool()"]
        PD["patch_draft_tool()"]
        REV["revalidate_reference_script_plan_draft()"]
        PRO["promote_draft_tool()"]
    end

    subnlp["Natural Language / Agent Space"]
        AgentEdit["Agent Modifies Draft Text"]
    end

    OD -->|Reads Formal Script| AgentEdit
    AgentEdit -->|Submits Patch| PD
    PD -->|Stores in Quarantine| REV
    REV -->|Validates Schema & Rules| PRO
    PRO -->|Commits Formal JSON| FormalStorage["Official Disk Storage"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language / Agent workflow bridged to core Python functions for draft lifecycle management.*

Sources: `server/draft_workflow.py:90-145`(), `tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py:93-145`()

---

## 2. Quarantine and Validation (`.invalid.json`)

When generated script plans or prompt payloads fail structural schemas or business rule validation (e.g., unregistered assets `@[Unregistered]`, unclosed braces `{`, or invalid duration tiers), the payload is intercepted instead of crashing the pipeline. It is serialized into a quarantine file with an `.invalid.json` extension (`lib/script/draft_quarantine.py`).

The quarantine envelope preserves:
- `kind`: The documentation type (`QUARANTINE_KIND_SCRIPT_PLAN`, `QUARANTINE_KIND_PROMPT_AUTHORING`, etc.) [server/text_generation.py:49-60]().
- `violations`: A list of explicit `DraftViolation` objects pinpointing the exact error code, offending label, and rule description [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:94-118]().
- `content`: The raw payload modified by the agent, keeping malformed parameters intact so the agent can inspect and repair them [tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py:173-187]().

Sources: `server/text_generation.py:176-189`(), `tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:94-118`()

---

## 3. Revision Conflict Handling and Formal Script Overwrites

To prevent concurrent writes or race conditions between background generation tasks and manual edits, `server/text_generation.py` uses content hashing and base revision tracking.

- **Draft Revision Assertion**: Functions such as `_assert_draft_revision` check the hash of draft files via `prefixed_sha256_file` against an expected `base_revision` [server/text_generation.py:154-174](). If the draft changed mid-generation, a `TextGenerationError` with code `draft_revision_conflict` is raised [server/text_generation.py:168-173]().
- **Formal Script Overwrite Guard**: When generating scripts that would overwrite existing formal entries, `ScriptOverwriteRequiredError` is raised if the caller has not supplied an explicit overwrite acknowledgment carrying the correct formal revision [server/text_generation.py:142-152]().

Sources: `server/text_generation.py:154-189`()

---

## 4. Pending Prompts and Prompt Authoring State

In the frontend UI and data models, prompts transition through unwritten, pending, and structured/text states. 

- **Pending Authoring Flag**: Items marked with `pending_authoring: true` indicate that the script structure has been generated or imported, but visual prompt authoring has not yet run for this specific entry [frontend/src/components/canvas/timeline/ShotDetail.pending-prompt.test.tsx:65-68]().
- **Prompt Value Types**: `ImagePromptValue` and `VideoPromptValue` are union types `ImagePrompt | string | null` [frontend/src/components/canvas/timeline/ShotDetail.tsx:61-66](). A value of `null` indicates an unwritten prompt field where textareas remain blank without displaying error badges [frontend/src/components/canvas/timeline/ShotDetail.pending-prompt.test.tsx:31-42]().

Sources: `frontend/src/components/canvas/timeline/ShotDetail.tsx:61-66`(), `frontend/src/components/canvas/timeline/ShotDetail.pending-prompt.test.tsx:31-74`()

---

## 5. ShotDetail Prompt Editors and Form Switching

The `ShotDetail` component manages editing image and video prompts through specialized sub-components (`ImagePromptEditor` and `VideoPromptEditor`) [frontend/src/components/canvas/timeline/ShotDetail.tsx:25-28]().

```mermaid
graph TD
    subcode["Code Entity Space & UI Components"]
        SD["ShotDetail.tsx"]
        IPE["ImagePromptEditor.tsx"]
        VPE["VideoPromptEditor.tsx"]
        API_CALL["API.previewScriptItemPrompts()"]
    end

    subui["User Actions"]
        SwitchToText["Toggle Structured to Text"]
        SwitchToStruct["Toggle Text to Structured"]
        PreviewClick["Click Preview Prompt"]
    end

    SwitchToText -->|Calls| API_CALL
    API_CALL -->|Returns Final String| SD
    SD -->|Renders| IPE
    SD -->|Renders| VPE
    SwitchToStruct -->|Prompts Confirmation| SD
    PreviewClick -->|Opens Modal Dialog| SD

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Frontend component architecture for prompt form switching, previewing, and editing.*

- **Form Switching**: Users can toggle between *Structured* form parameters (composition, camera motion, dialogue lists) and *Flat Text* form. Switching to text calls `API.previewScriptItemPrompts` to resolve the final prompt string rendered by backend templates [frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx:54-72](). Switching back to structured requires explicit user confirmation to discard raw text edits [frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx:74-87]().
- **Dirty State Guard**: If unmanaged edits exist in the prompt fields, form-switching buttons are automatically disabled to prevent silent data loss [frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx:104-112]().

Sources: `frontend/src/components/canvas/timeline/ShotDetail.tsx:25-30`(), `frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx:53-113`()

---

# Page: Prompt Template Engine

# Prompt Template Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/pages/settings/PromptTemplateDetailView.tsx
- frontend/src/components/pages/settings/PromptTemplateSource.test.tsx
- frontend/src/components/pages/settings/PromptTemplateSource.tsx
- frontend/src/components/pages/settings/PromptTemplatesSection.test.tsx
- frontend/src/components/pages/settings/PromptTemplatesSection.tsx
- frontend/src/components/pages/settings/promptTemplateShared.tsx
- lib/prompts/prompt_templates/engine.py
- lib/prompts/prompt_templates/templates/asset/sheet.md
- lib/prompts/prompt_templates/templates/reference_video/unit.md
- lib/prompts/prompt_templates/templates/storyboard/grid.md
- lib/prompts/prompt_templates/templates/storyboard/image.md
- lib/prompts/prompt_templates/templates/storyboard/video.md
- lib/prompts/prompt_templates/templates/style/01_live_cinematic_ancient.md
- lib/prompts/prompt_templates/templates/style/02_live_zhang_yimou.md
- lib/prompts/prompt_templates/templates/style/03_live_ancient_xianxia.md
- lib/prompts/prompt_templates/templates/style/04_live_premium_drama.md
- lib/prompts/prompt_templates/templates/style/05_live_cinema.md
- lib/prompts/prompt_templates/templates/style/06_live_spartan.md
- lib/prompts/prompt_templates/templates/text/ad_reference_video_prompt_authoring.md
- lib/prompts/prompt_templates/templates/text/ad_reference_video_script.md
- lib/prompts/prompt_templates/templates/text/ad_storyboard_prompt_authoring.md
- lib/prompts/prompt_templates/templates/text/ad_storyboard_script.md
- lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md
- lib/prompts/prompt_templates/templates/text/drama_script_plan.md
- lib/prompts/prompt_templates/templates/text/narration_prompt_authoring.md
- lib/prompts/prompt_templates/templates/text/narration_script_plan.md
- server/routers/prompt_templates.py
- tests/unit/lib/prompts/prompt_templates/test_engine.py
- tests/unit/server/routers/test_prompt_templates_router.py

</details>



This page covers the prompt template architecture located in `lib/prompts/` and its supporting FastAPI router and React settings interface. The prompt template engine provides a directory-backed, Jinja2-sandboxed template system designed to manage whole-prompt files, variant partials, slot constraints, and output JSON schema validation across narrative, drama, and advertisement content modes.

---

## 1. Engine Core and Sandboxed Environment (`lib/prompts/`)

The prompt template engine is anchored by the `PromptTemplates` class defined in `lib/prompts/prompt_templates/engine.py` [lib/prompts/prompt_templates/engine.py:122](). It loads prompt definitions from a directory of markdown files containing YAML frontmatter and Jinja2 template bodies [lib/prompts/prompt_templates/engine.py:141-147]().

To ensure safety and predictable output formatting, `PromptTemplates` initializes a `SandboxedEnvironment` from Jinja2 with strict configuration rules [lib/prompts/prompt_templates/engine.py:124-131]():
- `undefined=StrictUndefined`: Fails loudly if a template attempts to reference an undefined variable or slot.
- `trim_blocks=True` and `lstrip_blocks=True`: Controls whitespace around control flow tags.
- `keep_trailing_newline=True`: Preserves formatting consistency.
- Restricted global functions (`partial`, `variant`) and limited filters (`join`, `indent`, `trim`) [lib/prompts/prompt_templates/engine.py:132-133]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Markdown Prompt File (*.md)"]
        B["YAML Frontmatter (Metadata & Slots)"]
        C["Jinja2 Body & Partial Inclusions"]
    end

    subgraph "Code Entity Space"
        D["lib/prompts/prompt_templates/engine.py:PromptTemplates"]
        E["jinja2.sandbox.SandboxedEnvironment"]
        F["lib/prompts/prompt_templates/engine.py:TemplateMeta"]
        G["server/routers/prompt_templates.py:get_prompt_templates"]
    end

    A --> D
    B --> F
    C --> E
    D --> E
    D --> F
    G --> D
```

Sources: [lib/prompts/prompt_templates/engine.py:122-168](), [server/routers/prompt_templates.py:18-23]()

---

## 2. Prompt Forms, Validation, and Single Rendering Exit

Every template file loaded by `PromptTemplates` must declare its metadata block conforming to `TemplateMeta` [lib/prompts/prompt_templates/engine.py:89-103]() and `TemplateTrigger` [lib/prompts/prompt_templates/engine.py:83-86](). Triggers are strictly typed into three categories [lib/prompts/prompt_templates/engine.py:53-80]():
- `AgentToolTrigger`: Rendered when an agent calls an MCP tool (e.g., `generate_script_plan`) [lib/prompts/prompt_templates/engine.py:57-66]().
- `UserActionTrigger`: Triggered directly by user workflows (e.g., `agent_session`, `source_overview`) [lib/prompts/prompt_templates/engine.py:68-73]().
- `GenerationTaskTrigger`: Rendered during media generation tasks (`asset`, `storyboard`, `video`, `reference_video`, `grid`) [lib/prompts/prompt_templates/engine.py:75-80]().

### Slot Validation and Rendering Flow

When `PromptTemplates.render(template_id, **slots)` is invoked, the engine enforces strict structural validation [lib/prompts/prompt_templates/engine.py:169-177]():
1. **Slot Completeness**: All declared slots in `metadata.slots` must be present in the keyword arguments [lib/prompts/prompt_templates/engine.py:171-172](). Missing slots raise a `TemplateError` (explicit `None` must be passed if optional).
2. **Extra Slots**: Passing undeclared slot keys raises a `TemplateError` [lib/prompts/prompt_templates/engine.py:173-174]().
3. **Axis Constraints**: If `applies_to` axes are restricted (e.g., `content_mode: ["drama"]`), provided slot values are validated against allowed axis lists [lib/prompts/prompt_templates/engine.py:175-177]().

```mermaid
graph TD
    subgraph "Code Execution Flow"
        H["PromptTemplates.render(template_id, **slots)"] --> I["Check Metadata & Slot Completeness"]
        I --> J{"Valid Axes & Slots?"}
        J -- "No" --> K["Raise TemplateError"]
        J -- "Yes" --> L["SandboxedEnvironment.from_string(body)"]
        L --> M["Evaluate Jinja2 Template & Partials"]
        M --> N["Single Rendering Exit (String)"]
    end
```

Sources: [lib/prompts/prompt_templates/engine.py:83-103](), [lib/prompts/prompt_templates/engine.py:169-192]()

---

## 3. Whole-Prompt Templates and Named Variant Partials

Prompt files often compose modular pieces through partials stored in the `partials/` subdirectory [lib/prompts/prompt_templates/engine.py:135](). 

### Partials and Variants
- **Standard Partials**: Included via `{{ partial("name") }}`. They inherit the rendering context and strip trailing newlines [lib/prompts/prompt_templates/engine.py:183-187]().
- **Variant Partials**: Included via `{{ variant("name", axis_name) }}`. Variant partials dynamically resolve file paths based on axis values (e.g., character vs. scene assets).

### Frontmatter Metadata Structure
A typical whole-prompt template frontmatter defines its invocation trigger, applicable content axes, slots, and optional output schema [lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md:1-28]():

```yaml
---
id: text/drama_prompt_authoring
category: text
title: 剧情演绎 · 提示词编写
description: 为剧情演绎已定稿的分镜补全画面与视频提示词
stage: prompt_authoring
invoked_by:
  kind: agent_tool
  name: generate_episode_script
applies_to:
  content_mode: [drama]
  generation_mode: [storyboard]
output_schema: lib.script.script_models:DramaVisualScript
slots:
  target_language: 输出语言
  episode: 集号
  instructions: 附加指令正文
protected: false
---
```

Sources: [lib/prompts/prompt_templates/engine.py:135-192](), [lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md:1-28]()

---

## 4. Builtin Templates and Schema Mapping

The engine ships with builtin templates categorised into `text`, `storyboard`, `reference_video`, and `style` [lib/prompts/prompt_templates/builtin.py](). 

When a client queries a template detail endpoint, the server resolves `output_schema` strings (e.g., `"lib.script.script_models:ImagePrompt"`) into complete JSON Schema specifications using `_output_json_schema()` [server/routers/prompt_templates.py:73-81]() via dynamic module loading and Pydantic's `model_json_schema()` method [tests/unit/server/routers/test_prompt_templates_router.py:155-162]().

| Category | Typical Stages | Example Template ID | Purpose |
| :--- | :--- | :--- | :--- |
| **text** | `script_plan`, `prompt_authoring` | `text/drama_prompt_authoring` | Generates structured JSON visual scripts for drama episodes. |
| **storyboard** | `storyboard_image`, `grid` | `storyboard/image` | Renders image generation prompts for individual shots. |
| **reference_video** | `reference_video` | `reference_video/unit` | Prepares multi-unit reference video generation parameters. |
| **style** | `style`, `style_analysis` | `style/01_live_cinematic_ancient` | Injects stylistic guidelines and visual tone markers. |

Sources: [server/routers/prompt_templates.py:73-81](), [tests/unit/server/routers/test_prompt_templates_router.py:155-162]()

---

## 5. Prompt Template Settings API and Frontend UI

### REST API Endpoints (`server/routers/prompt_templates.py`)
The prompt template API provides read-only access to builtin prompt metadata, sources, partial trees, and JSON schemas under the `/api/v1/prompt-templates` prefix [server/routers/prompt_templates.py:18]():

- `GET /api/v1/prompt-templates`: Returns `PromptTemplateListResponse` listing all template metadata (excluding agent session rules) [server/routers/prompt_templates.py:30-47]().
- `GET /api/v1/prompt-templates/{template_id}`: Returns `PromptTemplateDetailResponse` containing template metadata, raw source text, partial catalog entries, and resolved Pydantic JSON schemas [server/routers/prompt_templates.py:34-40]().
- `GET /api/v1/prompt-templates/partials/{name}`: Reads a single partial entry by path [server/routers/prompt_templates.py:51-57]().

### Frontend Components (`frontend/src/components/pages/settings/`)
The system settings page includes a prompt template explorer UI:
- `PromptTemplatesSection.tsx`: Manages query parameters (`template`, `partial`) to support deep-linking and browser navigation history [frontend/src/components/pages/settings/PromptTemplatesSection.tsx:12-50]().
- `PromptTemplateDetailView.tsx`: Displays template metadata, applicable axes, slot definitions, and source bodies [frontend/src/components/pages/settings/PromptTemplateDetailView.tsx:13-62]().
- `PromptTemplateSource.tsx`: Parses template syntax blocks, renders interactive slot badges, and allows inline expansion of partial references and variants [frontend/src/components/pages/settings/PromptTemplateSource.tsx:21-27]().

Sources: [server/routers/prompt_templates.py:18-81](), [frontend/src/components/pages/settings/PromptTemplatesSection.tsx:12-50](), [frontend/src/components/pages/settings/PromptTemplateDetailView.tsx:13-62]()

---

# Page: Reference Video Units

# Reference Video Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/components/canvas/StudioCanvasRouter.test.tsx
- frontend/src/components/canvas/StudioCanvasRouter.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.test.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.tsx
- frontend/src/components/layout/AssetSidebar.tsx
- frontend/src/hooks/useModelCapabilities.test.tsx
- frontend/src/hooks/useModelCapabilities.ts
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- frontend/src/types/project.ts
- frontend/src/types/reference-video.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py
- server/services/tasks/generation_tasks.py
- server/services/tasks/reference_video_tasks.py
- server/services/tasks/resume_executor.py
- tests/integration/lib/generation/test_restart_recovery.py
- tests/integration/lib/generation/test_video_resume.py
- tests/integration/server/routers/test_reference_videos_router.py
- tests/integration/server/services/tasks/test_derivative_sheet_tasks.py
- tests/unit/lib/references/test_reference_compression.py

</details>



## Purpose and Scope
This document details the end-to-end architecture of ArcReel's `reference_video` generation mode. Unlike traditional storyboard-to-video workflows (`storyboard`), the reference video mode operates on discrete **Video Units** (`ReferenceVideoUnit`), which combine raw script text, reference images, and strict duration constraints driven by speech rates and provider capabilities. This page covers the domain core (`lib/script/reference_video`), unit splitting agents, batch admission and duration prechecking services, the FastAPI router (`server/routers/reference_videos.py`), and speech-rate-driven validation mechanics.

---

## 1. Core Domain Models and Data Structures

In `reference_video` mode, episode scripts are structured around `ReferenceVideoUnit` items instead of fine-grained frames or independent narration segments. These units encapsulate script lines, visual descriptions, selected model durations, and tracking identifiers.

The TypeScript and Python type definitions share standard structures for units, batch admissions, and duration prechecks [frontend/src/api.ts:73-82](). Each unit maintains state indicators evaluated by components like `ReferenceVideoCanvas` [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:53-59]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ProjectManager["ProjectManager"] -->|Loads| EpisodeScript["EpisodeScript"]
    EpisodeScript -->|Contains| ReferenceVideoUnit["ReferenceVideoUnit"]
    ReferenceVideoUnit -->|Drives| ReferenceDurationPrecheck["ReferenceDurationPrecheck"]
    ReferenceVideoUnit -->|ProcessedBy| ReferenceBatchAdmission["ReferenceBatchAdmission"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class ProjectManager,EpisodeScript,ReferenceVideoUnit,ReferenceDurationPrecheck,ReferenceBatchAdmission default;
```
*Diagram 1: Natural Language to Code Entity mapping for Reference Video structures.*

Sources: `frontend/src/api.ts:73-82()`, `frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:53-59()`

---

## 2. Unit Splitting Agents and Workflow Integration

Source scripts are decomposed into reference video units via specialized subagents configured in the agent runtime profile [src/agent/agent_runtime_profile/]() (e.g., the `split-reference-video-units` subagent). 

When a project is initialized in `reference_video` generation mode, the script generation service parses raw source text into cohesive conversational or narrative blocks. The unit-splitting agent analyzes sentence boundaries, speaker changes, and target durations to construct normalized `ReferenceVideoUnit` objects. These units are then persisted to the episode script file (e.g., `scripts/episode_N.json`).

Sources: `frontend/src/i18n/en/dashboard.ts:107()`, `server/routers/projects.py:53()`

---

## 3. The `reference_videos` Router and API Endpoints

The backend exposes reference video operations through a dedicated FastAPI router (`server/routers/reference_videos.py`). This router handles individual unit modifications, prompt previews, single-unit generation queuing, and batch operations.

```mermaid
sequenceDiagram
    participant UI as "ReferenceVideoCanvas"
    participant Router as "server/routers/reference_videos.py"
    participant TaskSvc as "ReferenceVideoTasks"
    participant Worker as "GenerationWorker"

    UI->>Router: POST /projects/{name}/episodes/{ep}/units/batch-generate
    Router->>TaskSvc: Enqueue reference video batch tasks
    TaskSvc->>Worker: Dispatch jobs to capacity lanes
    Worker-->>UI: SSE Project Events / Task Status Update
```
*Diagram 2: Request execution flow from the reference video canvas through the router to generation workers.*

Key endpoints managed by this subsystem include:
- Unit CRUD operations and reordering.
- Prompt preview generation (`ReferenceUnitPromptPreview`) [frontend/src/api.ts:84]().
- Batch admission endpoints verifying resource locks and model limits before dispatching background rendering tasks [frontend/src/api.ts:80-81]().

Sources: `frontend/src/api.ts:73-82()`, `server/app.py:71()`

---

## 4. Batch Admission, Duration Precheck, and Speech-Rate Validation

Before video units are queued for generation, they pass through a strict admission and precheck pipeline. This prevents runtime rejections from video generation backends due to unsupported durations, mismatched resolutions, or overflow conditions.

### Duration Prechecks and Model Constraints
The `ReferenceDurationPrecheck` service evaluates requested unit durations against provider capability declarations [frontend/src/api.ts:78](). If a unit's text length exceeds the maximum character limit for a target duration tier, or if speech-rate calculations yield an incompatible audio/video length, the precheck raises validation errors (e.g., `needs_replan`, `mixed_speech`) [lib/i18n/en/errors.py:106-107]().

### Speech-Rate-Driven Validation
To maintain synchronization between spoken narration and visual pacing, ArcReel enforces speech-rate bounds (`SPEECH_RATE_FIELD`, `is_valid_speech_rate`) [server/routers/projects.py:60](). 
- **Boolean Guard**: `_reject_bool_speech_rate` prevents loose JSON serialization from casting boolean flags into speech rate floats [server/routers/projects.py:163-171]().
- **Range Constraints**: Speech rates must fall strictly within allowed multipliers (`MIN_SPEECH_RATE_UPS` to `MAX_SPEECH_RATE_UPS`) [server/routers/projects.py:60]() to ensure text-to-speech rendering fits within the allotted video unit duration.

Sources: `frontend/src/api.ts:78()`, `lib/i18n/en/errors.py:106-108()`, `server/routers/projects.py:60-175()`

---

# Page: AI Asset Generation Pipeline

# AI Asset Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/23c60be146cc_retire_cancelling_task_status.py
- docs/adr/0006-cancel-only-queued-tasks.md
- lib/generation/generation_worker.py
- lib/generation/restart_recovery.py
- lib/generation/video_resume.py
- server/routers/characters.py
- server/routers/generate.py
- server/routers/versions.py
- tests/integration/lib/db/migrations/test_alembic_retire_cancelling_task_status.py
- tests/integration/lib/generation/conftest.py
- tests/integration/lib/generation/test_generation_worker_module.py

</details>



The AI Asset Generation Pipeline is the core media synthesis engine of ArcReel, transforming textual scripts, prompts, and assets into synchronized visual and audio media. It implements an asynchronous, lease-based queuing architecture to decouple long-running API calls (such as video synthesis) from the synchronous FastAPI delivery layer. 

### High-Level Flow
1. **Request Entry**: Users or agents trigger media creation via API endpoints in `server/routers/generate.py` [server/routers/generate.py:108-115]().
2. **Admission & Enqueueing**: Requests pass admission checks and are persisted in the SQLite/PostgreSQL database via `GenerationQueue` [lib/generation/generation_queue.py:27-28]().
3. **Concurrency & Execution**: The background `GenerationWorker` claims tasks according to provider capacity lanes and executes them via `server/services/tasks/` [lib/generation/generation_worker.py:66-72]().
4. **Backend Dispatch**: Media backends (`lib/backends/`) interact with external AI providers or local runtimes (e.g., ComfyUI) to render assets.
5. **Versioning & Persistence**: Artifacts are validated, saved to disk, tracked by `VersionManager`, and broadcast to clients via Server-Sent Events (SSE) [server/routers/versions.py:67-70]().

## Pipeline Architecture

The following diagrams illustrate the mapping from user actions in the frontend to underlying code entities, as well as the task execution lifecycle.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    User[""User (Web UI)""] -- "Trigger Generation" --> Router[""server/routers/generate.py:router""]
    Router -- "Enqueue Task" --> Queue[""lib/generation/generation_queue.py:GenerationQueue""]
    
    subgraph "Background Processing"
        Worker[""lib/generation/generation_worker.py:GenerationWorker""] -- "claim_next_task()" --> Queue
        Worker -- "Execute Task" --> TaskRunner[""server/services/tasks/""]
        TaskRunner -- "Invoke Backend" --> Backend[""lib/backends/""]
    end

    Backend -- "API Call / Polling" --> Provider[""External AI Provider / ComfyUI""]
    Provider -- "Stream / File Result" --> Backend
    Backend -- "Persist & Version" --> Disk[""projects/{name}/videos/""]
```
Sources: [server/routers/generate.py:108-184](), [lib/generation/generation_worker.py:66-72]()

### Data Flow and Task Lifecycle
```mermaid
graph LR
    subgraph "Request Phase"
        REQ[""API Request""] --> VAL[""Admission & Validation""]
        VAL --> ENQ[""lib/generation/generation_queue.py:enqueue_task""]
    end

    subgraph "Queue State"
        ENQ --> DB_TASK[("lib/db/models/task.py:Task (queued)")]
    end

    subgraph "Worker Phase"
        DB_TASK --> CLAIM[""Capacity & Slot Check""]
        CLAIM --> EXEC[""Task Execution""]
        EXEC --> SUCCESS[""mark_task_succeeded""]
        EXEC --> FAIL[""mark_task_failed""]
    end
```
Sources: [lib/generation/generation_worker.py:120-142](), [lib/db/models/task.py:1-40]()

## Generation Queue and Worker

ArcReel features an in-house, lease-based task queue designed to manage provider concurrency limits safely. The `GenerationWorker` coordinates background execution across independent capacity lanes for images, videos, and audio [lib/generation/generation_worker.py:120-158]().

* **Concurrency Lanes & Capacity Table**: The `CapacityTable` tracks concurrency limits per provider and media type, preventing overload on limited hardware or rate-limited APIs [lib/generation/generation_worker.py:120-142]().
* **Restart Recovery**: Upon process restart, `RestartRecovery` scans for orphaned running tasks, safely abandoning unrecoverable states or dispatching video tasks to `VideoResumeRunner` using persisted `provider_job` identifiers [lib/generation/restart_recovery.py:45-77]().
* **Cancel Semantics**: Cancellation is strictly restricted to queued tasks. Per [docs/adr/0006-cancel-only-queued-tasks.md](), running tasks cannot be cancelled to protect against wasted billing and partial state corruption [docs/adr/0006-cancel-only-queued-tasks.md:5-9]().

For details, see [Generation Queue and Worker](#4.1).

Sources: [lib/generation/generation_worker.py:120-158](), [lib/generation/restart_recovery.py:45-77](), [docs/adr/0006-cancel-only-queued-tasks.md:1-39]()

## Generation Task Execution

The execution layer in `server/services/tasks/` orchestrates individual task types, including storyboards, videos, assets (characters, scenes, props, products), grids, reference videos, and narration audio.

* **Task Context**: Resolves unified single resolutions and collects required reference images or style weights via `generation_context` [server/routers/generate.py:64-68]().
* **Artifact Persistence**: Validates output integrity, writes files to project storage paths, generates thumbnails, and emits SSE notifications to update the React frontend state.
* **Admission & Cost Estimation**: Integrates with admission services and pricing ledgers to ensure budget compliance prior to dispatching expensive generation requests [server/routers/generate.py:61-62]().

For details, see [Generation Task Execution](#4.2).

Sources: [server/routers/generate.py:61-68](), [server/routers/versions.py:35-44]()

## Media Backends

Communication with AI providers is abstracted through underlying backend protocols in `lib/backends/` (`TextBackend`, `ImageBackend`, `VideoBackend`, `AudioBackend`).

* **Backend Assembly**: The `backend_assembly` module dynamically resolves provider credentials, endpoint specifications, and capability requirements at runtime.
* **Concrete Providers**: Implements integrations for Gemini/Veo, Volcengine Ark, Grok, OpenAI, DashScope TTS, and ComfyUI nodes.
* **Download Guards**: Protects against incomplete file downloads and network timeouts during heavy media transfers.

For details, see [Media Backends](#4.3).

Sources: [lib/generation/generation_worker.py:31-41]()

## Grid Storyboards and Image Editing

The grid pipeline (宫格图) allows batch generation and editing of multiple storyboard frames in a single unified image composite.

* **Grid Templates & Tools**: `server/media_tools/grid.py` manages grid prompt structures, slicing composite images into individual storyboard assets.
* **Canvas Integration**: Supports grid-to-video canvas workflows, interactive `GridPreviewPanel` inspection, image editing tasks, and precise end-frame selection.

For details, see [Grid Storyboards and Image Editing](#4.4).

Sources: [server/routers/versions.py:34-41]()

## Speech, Narration Audio, and Composition

Audio generation and video post-production composition are handled via `lib/speech/`.

* **Narration Delivery Modes**: Supports character voice configuration, speech rate adjustment, and narration delivery modes (TTS vs post-production) routed through the generation queue.
* **Composition**: Uses the `compose-video` FFmpeg skill to merge visual assets and generated narration audio into final deliverable video files.

For details, see [Speech, Narration Audio, and Composition](#4.5).

Sources: [server/routers/generate.py:46-57]()

## Usage Tracking, Billing, and Versioning

Comprehensive accounting and artifact version control protect against accidental data loss and uncontrolled spending.

* **Accounting & Ledger**: Tracks every API invocation via `ApiCall` records and `lib/billing` declarative model pricing with multi-currency support [tests/integration/lib/generation/test_generation_worker_module.py:8-15]().
* **Version Management**: The `VersionManager` enables time-machine rollbacks for all generated media resources, keeping immutable history of assets [server/routers/versions.py:25-70]().

For details, see [Usage Tracking, Billing, and Versioning](#4.6).

Sources: [server/routers/versions.py:17-70](), [tests/integration/lib/generation/test_generation_worker_module.py:8-15]()

---

# Page: Generation Queue and Worker

# Generation Queue and Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/23c60be146cc_retire_cancelling_task_status.py
- alembic/versions/3649100774fa_drop_task_events_table.py
- alembic/versions/e167b56a3e79_add_resource_type_column_to_tasks_for_.py
- docs/adr/0006-cancel-only-queued-tasks.md
- lib/db/models/task.py
- lib/db/repositories/task_repo.py
- lib/generation/generation_worker.py
- lib/generation/restart_recovery.py
- lib/generation/video_resume.py
- scripts/migrate_sqlite_to_orm.py
- server/routers/tasks.py
- server/services/tasks/generation_tasks.py
- server/services/tasks/reference_video_tasks.py
- server/services/tasks/resume_executor.py
- tests/integration/lib/db/migrations/test_alembic_retire_cancelling_task_status.py
- tests/integration/lib/db/repositories/test_task_repo.py
- tests/integration/lib/generation/conftest.py
- tests/integration/lib/generation/test_generation_worker_module.py
- tests/integration/lib/generation/test_restart_recovery.py
- tests/integration/lib/generation/test_video_resume.py
- tests/integration/server/services/tasks/test_derivative_sheet_tasks.py
- tests/unit/lib/references/test_reference_compression.py

</details>



The **Generation Queue** and **Generation Worker** manage ArcReel's asynchronous media production pipeline. This subsystem decouples high-latency AI generation calls (images, videos, derivatives, and narration) from the user interface and agent runtime, using lease-based concurrency controls, provider-specific capacity tables, robust restart recovery, and structured failure encoding.

## Purpose and Scope

This page covers the architectural design and implementation of `lib/generation/` and its database interfaces in `lib/db/models/task.py` and `lib/db/repositories/task_repo.py`. It details how tasks are enqueued, leased, executed across concurrency lanes, recovered after crashes, resumed via provider jobs, cancelled, and encoded on failure.

Sources: [lib/db/models/task.py:1-101](), [lib/db/repositories/task_repo.py:1-144]()

---

## In-House Lease-Based Queue & Database Schema

The queue is backed by persistent SQLAlchemy ORM models defined in `lib/db/models/task.py`. The schema enforces uniqueness, concurrency control, and clean state partitioning.

### Core ORM Models
*   `Task`: Represents an individual unit of generation work. Contains payload data, status (`queued`, `running`, `succeeded`, `failed`, `cancelled`), retry metadata, execution checkpoints, and provider job identifiers [lib/db/models/task.py:13-51]().
*   `GenerationBatch`: Groups multiple atomic task admissions for batched operations (such as reference video batches) [lib/db/models/task.py:72-82]().
*   `BatchTask`: Association table linking batches to individual tasks with deduplication tracking flags [lib/db/models/task.py:84-93]().
*   `WorkerLease`: Maintains distributed worker locks using timestamp leases (`lease_until`) to coordinate concurrent worker processes [lib/db/models/task.py:95-101]().

### Active Task Deduplication Index
To prevent redundant execution of identical work streams, the database enforces a unique index `idx_tasks_dedupe_active` over active tasks (`queued` or `running`) [lib/db/models/task.py:57-68](). The deduplication key combines `project_name`, `user_id`, `task_type`, `resource_id`, and normalized optional fields (`script_file`, `resource_type`) [lib/db/models/task.py:57-68]().

```mermaid
graph TD
    subgraph "Database Schema Space"
        Task["Task (lib/db/models/task.py)"]
        Batch["GenerationBatch (lib/db/models/task.py)"]
        Lease["WorkerLease (lib/db/models/task.py)"]
        DedupeIdx["idx_tasks_dedupe_active (Unique Index)"]
    end

    subgraph "Repository Operations Space"
        Repo["TaskRepository (lib/db/repositories/task_repo.py)"]
        Enqueue["TaskRepository.enqueue()"]
        Claim["TaskRepository.claim_next()"]
    end

    Enqueue -->|Inserts Row| Task
    Enqueue -->|Checks Unique| DedupeIdx
    Claim -->|Updates Status| Task
    WorkerProcess["GenerationWorker"] -->|Acquires/Renews| Lease
    Batch -->|Foreign Key| Task
```
Sources: [lib/db/models/task.py:13-101](), [lib/db/repositories/task_repo.py:37-60]()

---

## Worker Concurrency Lanes and Capacity Table

The `GenerationWorker` coordinates execution across discrete provider pools and concurrency lanes using an internal capacity table (`SlotTable`) [tests/integration/lib/generation/test_restart_recovery.py:8-19]().

### Concurrency Isolation
*   **Image Lane**: Governed by `image_max` (defaulting to 5 workers), handling storyboard generation, asset sheets, and grid compositions [lib/generation_worker.py:137-148]().
*   **Video Lane**: Governed by `video_max` (defaulting to 3 workers), handling text-to-video, image-to-video, and reference video units [lib/generation_worker.py:138-149]().

Tasks are claimed from `TaskRepository` only when the target provider's specific media lane has available slot capacity [lib/generation_worker.py:54-58]().

Sources: [lib/generation_worker.py:45-149](), [tests/integration/lib/generation/test_restart_recovery.py:8-19]()

---

## Restart Recovery and Video Resume via Provider Job

When worker processes terminate unexpectedly, running tasks become orphans. The restart recovery pipeline inspects orphaned tasks and applies strict checkpoint-and-job matrices to determine whether execution can resume or must fail safely [tests/integration/lib/generation/test_restart_recovery.py:53-145]().

### Four-State Checkpoint/Job Matrix
Orphaned running tasks are evaluated based on the presence of `provider_job_id` and `execution_checkpoint_json`:
1.  **Neither present**: Marked as `restart_lost_no_job_id` failure [tests/integration/lib/generation/test_restart_recovery.py:78]().
2.  **Checkpoint only, no job ID**: Marked as `restart_lost_checkpoint_no_job_id` [tests/integration/lib/generation/test_restart_recovery.py:140]().
3.  **Job ID only (missing checkpoint)**: Marked as `execution_identity_unrecoverable` [tests/integration/lib/generation/test_restart_recovery.py:141]().
4.  **Both present**: Validated against current provider endpoints and resumed asynchronously via `resume_executor` [lib/generation_worker.py:218]().

```mermaid
graph TD
    subgraph "Recovery and Resume Execution Space"
        Worker["GenerationWorker (lib/generation_worker.py)"]
        Recovery["HandleOrphans (_recovery.handle_orphans)"]
        Resume["VideoResumeRunner.run()"]
        Cleanup["cleanup_video_staging()"]
    end

    subgraph "Database & Storage"
        TaskRow["Task Row (status='running')"]
        StagingDir["Task Video Staging (.arcreel/tasks/)"]
    end

    Worker -->|Startup Check| Recovery
    Recovery -->|Inspects Checkpoint & Job ID| TaskRow
    TaskRow -->|Valid Identity| Resume
    TaskRow -->|Unrecoverable| FailTask["Mark Failed ([restart_lost] / [unrecoverable])"]
    Resume -->|Success| CompleteTask["Mark Succeeded"]
    Resume -->|Expired / Error| FailResume["Mark Failed ([resume_expired])"]
    FailTask --> Cleanup
    Cleanup --> StagingDir
```
Sources: [tests/integration/lib/generation/test_restart_recovery.py:53-145](), [tests/integration/lib/generation/test_video_resume.py:25-86]()

---

## Cancel Semantics and Status Transition

Task cancellation semantics are strictly enforced at the queue boundary [docs/adr/0006-cancel-only-queued-tasks.md](). 

### Cancellation Rules
*   **Queued Only**: Cancellation is permitted exclusively for tasks in the `queued` state via `TaskRepository` and `GenerationQueue`. Running tasks cannot be cancelled mid-execution (`TaskNotCancellableError`) [lib/db/repositories/task_repo.py:129-135]().
*   **Retirement of Cancelling Status**: The transitional `cancelling` state has been retired via database migrations [alembic/versions/23c60be146cc_retire_cancelling_task_status.py:1-89](). Cancellation directly transitions tasks to `cancelled` with an explicit `cancelled_by` attribute (`user` or `cascade`) [alembic/versions/23c60be146cc_retire_cancelling_task_status.py:61-68]().
*   **Cascade Cancellation**: When a parent task is cancelled, any queued dependent downstream tasks (`dependency_task_id`) are recursively updated to `cancelled` with `cancelled_by = 'cascade'`, preventing orphaned tasks from lingering in the queue and locking deduplication slots [alembic/versions/23c60be146cc_retire_cancelling_task_status.py:49-68]().

Sources: [lib/db/repositories/task_repo.py:129-135](), [alembic/versions/23c60be146cc_retire_cancelling_task_status.py:1-89]()

---

## Task Failure Encoding and Localization

Error reporting uses a structured serialization format to preserve machine-readable error codes while rendering localized messages on the client side [server/routers/tasks.py:52-89]().

### Error Encoding & Cascade Folding
*   **Encoding**: Failures are encoded via `encode_failure(code, **params)` into structured JSON strings stored in `Task.error_message` [lib/db/repositories/task_repo.py:61-81]().
*   **Length Budgeting**: To prevent unbounded growth and database truncation corruption, error messages are bound by `_MAX_ERROR_MESSAGE_LEN = 2000` [lib/db/repositories/task_repo.py:34-81]().
*   **Cascade Folding**: When upstream dependencies fail, nested cascade reasons are collapsed to their root cause via `collapse_cascade_reason()` before re-encoding as `cascade_blocked_dependency`, avoiding exponential JSON nesting growth [lib/db/repositories/task_repo.py:61-81]().
*   **API Localization**: The FastAPI router inspects task error messages using `parse_failure()` and renders localized texts using the request locale while retaining raw error codes and parameters for API clients [server/routers/tasks.py:52-89]().

Sources: [lib/db/repositories/task_repo.py:23-82](), [server/routers/tasks.py:52-89]()

---

# Page: Generation Task Execution

# Generation Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/skills/generate-grid/SKILL.md
- docs/adr/0054-media-model-capability-buckets.md
- lib/backends/backend_assembly/assembler.py
- lib/config/resolver.py
- lib/custom_provider/default_models.py
- lib/custom_provider/loader.py
- lib/db/repositories/custom_provider_repo.py
- lib/generation/task_failure_encoding.py
- server/agent_runtime/sdk_tools/enqueue_assets.py
- server/agent_runtime/sdk_tools/enqueue_grid.py
- server/agent_runtime/sdk_tools/enqueue_narration_audio.py
- server/agent_runtime/sdk_tools/enqueue_storyboards.py
- server/routers/characters.py
- server/routers/generate.py
- server/routers/versions.py
- server/services/tasks/generation_context.py
- server/services/tasks/generation_tasks.py
- server/services/tasks/reference_video_tasks.py
- server/services/tasks/resume_executor.py
- tests/integration/lib/config/test_config_resolver.py
- tests/integration/lib/custom_provider/test_custom_provider_loader.py
- tests/integration/lib/generation/test_restart_recovery.py
- tests/integration/lib/generation/test_task_failure_capability.py
- tests/integration/lib/generation/test_video_resume.py
- tests/integration/server/services/tasks/test_derivative_sheet_tasks.py
- tests/integration/server/services/tasks/test_generation_context.py
- tests/unit/lib/custom_provider/test_custom_provider_resolution.py
- tests/unit/lib/db/repositories/test_custom_provider_repo.py
- tests/unit/lib/references/test_reference_compression.py

</details>



The generation task execution system coordinates the transformation of structured AI generation requests into persisted physical assets. It bridges the asynchronous `GenerationQueue` (`lib/generation/generation_queue.py`) and low-level media backends (`lib/backends/`), managing configuration resolution through `ConfigResolver`, context unification, reference image collection, artifact versioning, thumbnails, and real-time Server-Sent Event (SSE) notifications.

## Purpose and Scope

Located primarily under `server/services/tasks/` and associated service layers, this subsystem executes dispatched tasks for storyboards, videos, standalone lorebook assets, grids, reference videos, and narration audio. It also incorporates pre-flight admission checks and cost estimation services to ensure request validity before hitting paid upstream APIs.

---

## Task Execution Architecture & Context Resolution

When the `GenerationWorker` claims a task, it dispatches execution to specialized handlers via service modules in `server/services/tasks/`. Before hitting media backends, tasks resolve their runtime configuration and environment using `generation_context` and admission services.

### Diagram: Task Execution & Context Mapping
```mermaid
graph TD
    subgraph "Queue & Dispatch"
        A["GenerationWorker"] --> B["execute_generation_task"]
    end

    subgraph "Context & Admission (server/services/tasks/)"
        B --> C["resolve_generation_context"]
        C --> D["ConfigResolver"]
        D --> E["Admission & Cost Estimation (server/services/admission/)"]
    end

    subgraph "Media & Persistence"
        E --> F["MediaGenerator"]
        F --> G["VersionManager"]
        G --> H["ProjectManager.update_scene_asset"]
    end

    subgraph "Real-time Notification"
        H --> I["emit_project_change_batch"]
    end
```
**Sources:** [server/routers/generate.py:64-73](), [lib/config/resolver.py:1-45]()

### Generation Context Single Resolution

The `generation_context` module (`server/services/tasks/generation_context.py`) resolves unified execution options—such as audio lanes, model selections, and parameter configurations—into a single context payload before a task is executed. This prevents split-brain parameter resolution between the router, pre-check validators, and worker execution threads.

*   **Audio Lane Request (`AudioLaneRequest`):** Unifies audio track generation settings for video tasks [server/services/tasks/generation_context.py:64-64]().
*   **Context Resolution (`resolve_generation_context`):** Aggregates project settings, script metadata, and payload overrides into a consistent state container.

**Sources:** [server/routers/generate.py:64-73](), [server/services/tasks/generation_context.py:1-74]()

---

## Admission and Cost Estimation Services

Before execution, requests pass through admission checks and cost estimation routines located in `server/services/admission/`.

*   **Cost Estimation (`server/services/admission/cost_estimation.py`):** Calculates expected credit or financial consumption for video and image generation requests (e.g., `quote_video_request`), factoring in duration and whether visual segments are reused [server/routers/generate.py:61-61]().
*   **Reference Admission (`server/services/admission/reference_admission.py`):** Validates that required reference images and character sheets exist and satisfy constraints before reference-driven generation tasks are admitted [server/routers/generate.py:62-62]().

**Sources:** [server/routers/generate.py:60-62]()

---

## Task Types and Implementation

The generation system handles several distinct task types, each managed by dedicated execution procedures.

### 1. Storyboard Generation
Produces initial keyframes for script shots.
*   **Prompt Normalization:** Converts structured prompt objects into text/YAML representations suitable for image backends.
*   **Reference Collection:** Gathers character sheets, prop/clue items, and sequential context (prior storyboard frames) to maintain visual continuity.

### 2. Video Generation
Transforms storyboard keyframes into motion video clips.
*   **Source Image:** Uses the existing storyboard (`scene_{id}.png`) as the starting reference frame.
*   **Prompting:** Normalizes video action, camera motion, and dialogue parameters.
*   **Thumbnails:** Extracts preview frames upon successful video generation using `lib/thumbnail.py`.

### 3. Asset & Lorebook Generation
Handles standalone creative assets: characters, scenes, props, and products.
*   Invokes dedicated prompt builders (`build_character_prompt`, `build_clue_prompt`) to generate consistent design sheets and reference derivatives.

### 4. Grid Generation (`execute_grid_task`)
High-throughput batch generation grouping scenes by segment breaks into large multi-frame grid images, which are subsequently split into individual scene assets.
*   **Grouping:** Groups scenes via `group_scenes_by_segment_break`.
*   **Reference Aggregation:** `_collect_grid_reference_images` aggregates references across the entire batch.
*   **Splitting:** Slices the grid into individual frames and updates project records [agent_runtime_profile/.claude/skills/generate-grid/SKILL.md:1-34]().

### 5. Reference Video Generation
Managed via `lib/script/reference_video/` and `server/services/tasks/reference_video_tasks.py`, this mode splits scripts into reference video units, performs batch admission checks, duration prechecks, and validates speech-rate constraints.

### 6. Narration Audio Generation
Handled via `server/services/tasks/narration_delivery_tasks.py` and SDK adapters (`server/agent_runtime/sdk_tools/enqueue_narration_audio.py`), generating voiceovers via TTS backends and synchronizing audio assets with timeline segments.

**Sources:** [server/routers/generate.py:63-73](), [server/agent_runtime/sdk_tools/enqueue_narration_audio.py:1-9](), [agent_runtime_profile/.claude/skills/generate-grid/SKILL.md:1-34]()

---

## Artifact Persistence and Thumbnails

Generated assets flow through a strict persistence pipeline ensuring version provenance and rollback capabilities.

### Diagram: Artifact Lifecycle & Persistence
```mermaid
graph TD
    subgraph "Backend Execution"
        A["MediaBackend"] --> B["Binary Output"]
    end

    subgraph "Persistence & Versioning"
        B --> C["VersionManager.ensure_current_tracked"]
        C --> D["FileSystem Storage (projects/)"]
        D --> E["Thumbnail Generation (lib/thumbnail.py)"]
    end

    subgraph "Database & Metadata"
        E --> F["UsageTracker (ApiCall Ledger)"]
        F --> G["ProjectManager (project.json updates)"]
    end
```
**Sources:** [lib/media_generator.py:160-240](), [server/routers/versions.py:25-45]()

*   **VersionManager:** Manages `.versions/` directories within project spaces, allowing safe rollbacks and history tracking [server/routers/versions.py:25-70]().
*   **Thumbnails:** Automatically generated for video outputs and grid assets to optimize frontend timeline rendering performance.

**Sources:** [lib/media_generator.py:24-34](), [server/routers/versions.py:25-70]()

---

## Real-Time SSE Notification

Once assets are written to disk and project metadata is updated, the system notifies connected clients.

1.  **Batching:** Multiple resource changes (asset updates, status shifts, new thumbnails) are collected into change batches [server/routers/generate.py:34-34]().
2.  **Emission:** `emit_project_change_batch` dispatches change hints to the project's event stream [server/routers/generate.py:34-34]().
3.  **Broadcast:** SSE subscribers receive real-time updates, triggering immediate UI state synchronization without requiring manual page reloads.

**Sources:** [server/routers/generate.py:34-34]()

---

# Page: Media Backends

# Media Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0039-builtin-backend-construction-declarative-seam.md
- docs/adr/0067-custom-endpoint-declarative-definition.md
- docs/research/arcreel-vendor-integration-research.md
- docs/research/arcreel-video-api-protocol-research.md
- lib/backends/artifact_download_guard.py
- lib/backends/audio_backends/dashscope.py
- lib/backends/audio_backends/openai.py
- lib/backends/backend_runtime.py
- lib/backends/image_backends/base.py
- lib/custom_provider/declarative_backend.py
- lib/custom_provider/discovery.py
- tests/unit/lib/backends/test_backend_runtime.py
- tests/unit/lib/custom_provider/test_declarative_video_backend.py
- tests/unit/lib/custom_provider/test_discover_anthropic_path.py
- tests/unit/lib/custom_provider/test_model_discovery.py

</details>



This wiki page documents the media backend subsystem in `lib/backends/`, which abstracts AI text, image, video, and audio generation behind provider-agnostic protocols. It covers the core backend protocols (`TextBackend`, `ImageBackend`, `VideoBackend`, `AudioBackend`), the `backend_assembly` and runtime infrastructure (`lib/backends/backend_assembly/`, `lib/backends/backend_runtime.py`), the artifact download guard (`lib/backends/artifact_download_guard.py`), and concrete provider implementations (Gemini/Veo, Ark, Grok, OpenAI, DashScope TTS).

---

## 1. Backend Protocols

ArcReel defines four core protocols in `lib/` to standardize interactions across diverse AI providers. Each concrete backend must implement one of these protocols to be registered and invoked by the GenerationWorker.

### TextBackend
Responsible for story generation, script writing, and vision-based analysis.
- **Key Function**: `generate(request: TextGenerationRequest) -> TextGenerationResult` [lib/text_backends/ark.py:61-64]()
- **Capabilities**: `TEXT_GENERATION`, `STRUCTURED_OUTPUT` (Pydantic/JSON), and `VISION` [lib/text_backends/ark.py:36-47]().

### ImageBackend
Handles character design, clue generation, and storyboard frames.
- **Key Function**: `generate(request: ImageGenerationRequest) -> ImageGenerationResult` [lib/image_backends/ark.py:54-83]()
- **Capabilities**: `TEXT_TO_IMAGE` and `IMAGE_TO_IMAGE` (Reference-based) [lib/image_backends/ark.py:37-40]().

### VideoBackend
Generates final cinematic clips, defining advanced constraints via `VideoCapabilities` and `VideoCapability` flags.
- **Key Function**: `generate(request: VideoGenerationRequest) -> VideoGenerationResult` [lib/video_backends/ark.py:83-86]()
- **Capabilities**: Defined by `VideoCapability` flags [lib/video_backends/base.py:112-122]().

### AudioBackend
Handles speech synthesis and narration audio delivery modes.
- **Key Function**: `generate(request: AudioGenerationRequest) -> AudioGenerationResult` [lib/backends/audio_backends/openai.py:30-45]()
- **Capabilities**: Text-to-speech (TTS), voice cloning, and timing extraction.

| Flag / Capability | Description |
| :--- | :--- |
| `TEXT_TO_VIDEO` | Generate video from a text prompt. |
| `IMAGE_TO_VIDEO` | Use a start frame or reference images to guide motion. |
| `GENERATE_AUDIO` | Provider generates lip-sync or ambient audio alongside video. |
| `SEED_CONTROL` | Supports deterministic generation via seeds. |
| `FLEX_TIER` | Supports lower-priority, cheaper billing tiers (e.g., Ark). |
| `VIDEO_EXTEND` | Supports extending existing clips (e.g., Gemini Veo). |

Sources: [lib/text_backends/ark.py:36-64](), [lib/image_backends/ark.py:37-83](), [lib/video_backends/base.py:102-181](), [lib/backends/audio_backends/openai.py:30-45]()

---

## 2. Backend Assembly and Runtime

ArcReel unifies built-in provider configuration loading and concrete backend instantiation through a dedicated seam under `lib/backends/backend_assembly/` (as established in ADR 0039). 

### Backend Resolution and Assembly Architecture

```mermaid
graph TD
    Worker["GenerationWorker (lib/generation/generation_queue.py)"] -- "dispatches task" --> Task["Task Execution Service"]
    Task -- "requests instance" --> Assembly["assemble_backend(provider_id, media_type, model_id)"]
    Assembly -- "splits to" --> Builtin["Builtin Adapter Registry (ProviderSpec)"]
    Assembly -- "splits to" --> Custom["Custom Provider Factory (lib/custom_provider/factory.py)"]
    Builtin -- "returns" --> Concrete["GeminiVideoBackend / ArkVideoBackend / OpenAIVideoBackend"]
    Custom -- "returns" --> Declarative["DeclarativeVideoBackend / CustomOpenAIBackend"]
```

The runtime support module `lib/backends/backend_runtime.py` provides shared utilities for submission, polling, error classification, credential scoping, and provider job ID persistence [lib/backends/backend_runtime.py:1-7](). Specifically, `ProviderJobIdPersistenceMixin` allows submit-poll style video backends to automatically persist provider job IDs upon successful submission so that tasks can resume across worker restarts [lib/backends/backend_runtime.py:135-146]().

Sources: [docs/adr/0039-builtin-backend-construction-declarative-seam.md:5-21](), [lib/backends/backend_runtime.py:1-146]()

---

## 3. Artifact Download Guard

Because media artifacts originate from external provider endpoints, ArcReel treats all download URLs as untrusted input. The `lib/backends/artifact_download_guard.py` module enforces strict security and resource limits [lib/backends/artifact_download_guard.py:1-13]():

- **Destination Verification**: Before any request or redirect is executed, `check_destination()` resolves the target host and rejects non-`http`/`https` schemes as well as addresses mapping to link-local networks, loopback-adjacent cloud metadata endpoints (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254/128`, `100.100.100.200`, `192.0.0.192`) [lib/backends/artifact_download_guard.py:48-115](). Private and loopback subnets (such as local ComfyUI or Ollama instances) are explicitly permitted.
- **Size Capping**: Response bodies are streamed through `_capped_chunks()`, which enforces strict byte limits per media type (`VIDEO_ARTIFACT_MAX_BYTES` = 2 GiB, `IMAGE_ARTIFACT_MAX_BYTES` = 256 MiB, `AUDIO_ARTIFACT_MAX_BYTES` = 256 MiB) [lib/backends/artifact_download_guard.py:33-40]().
- **Atomic File Writing**: `stream_body_to_file()` writes incoming chunks to a temporary `.part` file in the destination directory and performs an atomic rename upon completion, ensuring partial or truncated downloads never corrupt the asset store [lib/backends/artifact_download_guard.py:166-196]().

Sources: [lib/backends/artifact_download_guard.py:1-196]()

---

## 4. Concrete Provider Implementations

ArcReel includes robust adapters for major AI media providers.

```mermaid
graph TD
    Req["VideoGenerationRequest"] --> Router["Video Backend Router"]
    Router --> Gemini["GeminiBackend (lib/video_backends/gemini.py)"]
    Router --> Ark["ArkBackend (lib/video_backends/ark.py)"]
    Router --> Grok["GrokBackend (lib/video_backends/grok.py)"]
    Router --> OpenAI["OpenAIBackend (lib/video_backends/openai.py)"]
    Router --> TTS["DashScopeTTSBackend (lib/backends/audio_backends/dashscope.py)"]
```

### 1. Gemini (Google Vertex AI / AI Studio)
The primary backend for high-reasoning text and Veo video generation.
- **Video (Veo)**: Implements `poll_with_retry` to track `operation` status [lib/video_backends/gemini.py:185-205](). Supports `last_frame` interpolation and up to 3 reference images [lib/video_backends/gemini.py:111-113]().
- **Vertex vs AI Studio**: Vertex mode adds `GENERATE_AUDIO` capability and requires Google service account credentials [lib/video_backends/gemini.py:55-77]().

### 2. Ark / Volcengine (ByteDance)
Provides integration with Doubao (豆包) and Seedance models.
- **Text**: Supports native `json_schema` with a fallback to `Instructor` [lib/text_backends/ark.py:77-100]().
- **Image (Seedream)**: Supports T2I and I2I using base64 data URIs [lib/image_backends/ark.py:63-66]().
- **Video (Seedance)**: `Seedance-2.0` supports `last_frame` and up to 9 reference images [lib/image_backends/ark.py:79-81](), requiring explicit role fields (`first_frame`, `last_frame`, `reference_image`) for inputs [lib/image_backends/ark.py:94-134]().

### 3. Grok / xAI
Integrated via the `xai-sdk`.
- **Image**: `grok-imagine-image` supports specific ratios including `19.5:9` and `20:9` [lib/image_backends/grok.py:23-38]().
- **Video**: `grok-imagine-video` supports up to 7 reference images [lib/image_backends/grok.py:58-59]() with a single generate call and a 15-minute timeout [lib/image_backends/grok.py:82-111]().

### 4. OpenAI
Integration for DALL-E 3 and Sora.
- **Image**: Supports generations-only, edits-only, or combined modes [lib/image_backends/openai.py:36-37](), mapping size tokens to resolution strings [lib/image_backends/openai.py:39-65]().
- **Sora (Video)**: Maps resolutions and aspect ratios to size strings (e.g., `720p` + `9:16` -> `720x1280`) [lib/video_backends/openai.py:29-36]() and handles non-standard status gateways via custom polling [lib/video_backends/openai.py:132-137]().

### 5. DashScope & OpenAI TTS
- **DashScope TTS**: Implements `AudioBackend` to synthesize narration and character speech using Alibaba DashScope WebSocket/HTTP APIs [lib/backends/audio_backends/dashscope.py]().
- **OpenAI TTS**: Implements `AudioBackend` using standard OpenAI audio generation endpoints (`tts-1`, `tts-1-hd`) [lib/backends/audio_backends/openai.py:1-45]().

Sources: [lib/video_backends/gemini.py](), [lib/video_backends/ark.py](), [lib/video_backends/grok.py](), [lib/video_backends/openai.py](), [lib/image_backends/openai.py](), [lib/backends/audio_backends/dashscope.py]()

---

## 5. Polling, Retry Logic, and Structured Output

Asynchronous media generation tasks leverage shared polling primitives (`poll_with_retry`) to track remote task states across providers without holding open database locks or blocking execution threads unnecessarily [lib/backends/backend_runtime.py:1-7]().

For `TextBackend` implementations, ArcReel enforces structured JSON outputs using a tiered fallback strategy:
1. **Native Path**: Utilizes provider-native `json_schema` parameters when available [lib/text_backends/ark.py:80-96]().
2. **Instructor Fallback**: Employs the `instructor` library to enforce Pydantic schemas via iterative repair prompts [lib/text_backends/ark.py:102-114]().
3. **Dynamic Model Generation**: Converts JSON schemas into dynamic Pydantic models for parsing calls where schemas are dynamically defined [lib/text_backends/grok.py:134-166]().

Sources: [lib/backends/backend_runtime.py:1-7](), [lib/text_backends/ark.py:77-114](), [lib/text_backends/grok.py:92-166]()

---

# Page: Grid Storyboards and Image Editing

# Grid Storyboards and Image Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/actions/generation.test.ts
- frontend/src/actions/generation.ts
- frontend/src/components/canvas/grid/GridImageToVideoCanvas.tsx
- frontend/src/components/canvas/lorebook/assetBusyGuard.ts
- frontend/src/components/canvas/timeline/EndFramePicker.test.tsx
- frontend/src/components/canvas/timeline/EndFramePicker.tsx
- frontend/src/components/canvas/timeline/EndFrameRow.test.tsx
- frontend/src/components/canvas/timeline/EndFrameRow.tsx
- frontend/src/components/canvas/timeline/GridPreviewPanel.test.tsx
- frontend/src/components/canvas/timeline/GridPreviewPanel.tsx
- frontend/src/components/canvas/timeline/ImageEditButton.test.tsx
- frontend/src/components/canvas/timeline/ImageEditButton.tsx
- frontend/src/hooks/useTaskRefresh.test.tsx
- frontend/src/hooks/useTaskRefresh.ts
- frontend/src/stores/tasks-store.test.ts
- frontend/src/stores/tasks-store.ts
- server/media_tools/grid.py
- server/routers/grids.py
- tests/integration/server/media_tools/test_grid.py
- tests/unit/server/routers/test_grids_router.py

</details>



## Purpose and Scope

This document covers the **Grid Storyboard (宫格图) and Image Editing** pipeline in ArcReel. This subsystem enables generating multi-scene storyboard image grids in a single model call, splitting them into individual scene assets, managing image-to-image (I2I) editing tasks across resources, and configuring video end-frames. It bridges backend media generation tools (`server/media_tools/grid.py`), FastAPI routes (`server/routers/grids.py`), state management (`tasks-store.ts`, `generation.ts`), and frontend canvas views (`GridImageToVideoCanvas.tsx`, `GridPreviewPanel.tsx`, `EndFrameRow.tsx`).

---

## 1. Grid Prompt Templates and Layout Planning

Grid storyboards aggregate multiple storyboard segments into a single grid image based on segment boundaries and layout heuristics. 

The layout engine groups scenes by segment breaks (`group_scenes_by_segment_break`) and determines grid dimensions (`plan_grid_chunks`) [server/routers/grids.py:126-152](). Large grids (4x4 or 5x5) are restricted by `resolve_large_grid_allowed`, which gates high-density layouts behind 4K project resolution settings [server/routers/grids.py:123-124]().

```mermaid
graph TD
    A["ScriptSegments"] --> B["group_scenes_by_segment_break"]
    B --> C["plan_grid_chunks"]
    C --> D{"allow_large_grid"}
    D -- "True (4K)" --> E["Grid16 (4x4) or Grid25 (5x5)"]
    D -- "False" --> F["Grid9 (3x3) or Grid4 (2x2)"]
    E --> G["build_grid_prompt"]
    F --> G
    
    classDef default stroke:#000,fill:none;
```
*Sources: [server/routers/grids.py:123-152](), [server/media_tools/grid.py:130-154]()*

---

## 2. Backend Routing and Media Tooling

Grid generation requests are submitted via REST endpoints or invoked directly through the agent tool runtime.

### REST Router (`server/routers/grids.py`)
The `/projects/{project_name}/generate/grid/{episode}` route validates project state, loads the admitted script, cleans up superseded grid records using `GridManager.cleanup_superseded`, and enqueues individual grid tasks into the `GenerationQueue` [server/routers/grids.py:96-179]().

### Host-Neutral Tooling (`server/media_tools/grid.py`)
The tool handler `handle_generate_grid` exposes grid generation to the agent runtime [server/media_tools/grid.py:167-183](). Failures are mapped back to individual scene artifacts via `_fail_scenes` [server/media_tools/grid.py:85-123](), ensuring that tool callers addressing scenes receive granular failure semantics. Once generated, grid images are processed via `apply_grid_split` to crop and register individual cell images into the project artifact system [server/media_tools/grid.py:68]().

```mermaid
sequenceDiagram
    participant Client as "Client / Agent"
    participant Router as "grids.py router"
    participant GM as "GridManager"
    participant Q as "GenerationQueue"
    participant Worker as "GenerationWorker"
    
    Client->>Router: POST /generate/grid/{episode}
    Router->>GM: cleanup_superseded(script_file, episode, scene_ids)
    Router->>Q: Enqueue grid tasks (TaskType: grid)
    Q-->>Router: Return task_ids and mapping
    Router-->>Client: GenerateGridResponse (success, task_ids_by_grid)
    Note over Worker: Async execution
    Worker->>Worker: execute_grid_task
    Worker->>GM: apply_grid_split()
```
*Sources: [server/routers/grids.py:96-179](), [server/media_tools/grid.py:167-183]()*, [server/media_tools/grid.py:68-68]()

---

## 3. Frontend Grids Canvas and Panels

The frontend provides specialized UI components for managing grid workflows and previewing generation progress.

### Grid Image-to-Video Canvas (`GridImageToVideoCanvas.tsx`)
`GridImageToVideoCanvas` coordinates script review gates, preprocessing tabs, grid preview views, and execution units for narration and drama content modes [frontend/src/components/canvas/grid/GridImageToVideoCanvas.tsx:62-94](). It tracks script-file level activity (`useHasActiveTaskForScriptFile`) to prevent conflicting edits during grid splitting [frontend/src/components/canvas/grid/GridImageToVideoCanvas.tsx:137-142]().

### Grid Preview Panel (`GridPreviewPanel.tsx`)
`GridPreviewPanel` inspects individual grid generation statuses (`pending`, `generating`, `completed`, `failed`), renders reference image strips (`ReferenceImageStrip`), and provides triggers for regeneration (`enqueueGridRegenerate`), manual grid splitting, file uploads, and version time machine rollbacks [frontend/src/components/canvas/timeline/GridPreviewPanel.tsx:31-173]().

```mermaid
graph TD
    A["GridImageToVideoCanvas"] --> B["GridPreviewView"]
    B --> C["GridPreviewPanel"]
    C --> D["StatusBadge"]
    C --> E["ReferenceImageStrip"]
    C --> F["VersionTimeMachine"]
    C --> G["enqueueGridRegenerate"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [frontend/src/components/canvas/grid/GridImageToVideoCanvas.tsx:62-94](), [frontend/src/components/canvas/timeline/GridPreviewPanel.tsx:31-173]()*

---

## 4. Image Editing Pipeline (`image_edit`)

Image-to-image editing actions are routed through the unified generation action layer (`generation.ts`) and managed via Zustand resource locking (`tasks-store.ts`).

### Resource Kinds and Slots
`ImageEditResourceKind` extracts editable resource categories (`character`, `character_derivative`, `scene`, `prop`, `product`, `storyboard`) [frontend/src/stores/tasks-store.ts:29-33](). The helper `taskResourceKind` normalizes `image_edit` task types so they map directly into their target resource slot, enforcing mutual exclusion between generation and editing tasks [frontend/src/stores/tasks-store.ts:114-132]().

### Action Encapsulation (`ImageEditButton.tsx`)
`ImageEditButton` presents an inline Wand icon and modal for entering transformation instructions [frontend/src/components/canvas/timeline/ImageEditButton.tsx:41-123](). Before submitting via `enqueueImageEdit`, it performs active resource checks (`isResourceBusy` and script-file concurrency checks) to prevent race conditions during asset updates [frontend/src/components/canvas/timeline/ImageEditButton.tsx:67-93]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Btn as "ImageEditButton"
    participant Store as "useTasksStore"
    participant Act as "enqueueImageEdit"
    participant API as "API client"
    
    User->>Btn: Click Edit & Provide Instruction
    Btn->>Store: isResourceBusy(resourceType, resourceId)
    alt Resource Busy
        Store-->>Btn: Locked
        Btn-->>User: Show Busy Toast
    else Resource Free
        Btn->>Act: enqueueImageEdit(...)
        Act->>Store: beginOptimisticActive()
        Act->>API: generateImageEdit()
        API-->>Act: Task ID
        Act->>Store: Settle Optimistic Handle
    end
```
*Sources: [frontend/src/components/canvas/timeline/ImageEditButton.tsx:41-109](), [frontend/src/stores/tasks-store.ts:114-132](), [frontend/src/actions/generation.ts:1-32]()*

---

## 5. End-Frame Selection and Validation

Shot end-frames are managed using `EndFrameRow` and `EndFramePicker` components, allowing users to designate existing storyboard images or uploaded files as video end-frames.

### End-Frame Operations (`EndFrameRow.tsx`)
`EndFrameRow` provides collapsible UI to inspect, select (`selectEndFrame`), upload (`uploadEndFrame`), or clear (`clearEndFrame`) a shot's end-frame snapshot [frontend/src/components/canvas/timeline/EndFrameRow.tsx:45-148](). 

### Capability Guarding
Model capabilities are evaluated via `useModelCapabilities` to check whether the active video backend supports `last_frame` generation [frontend/src/components/canvas/timeline/EndFrameRow.tsx:63-68](). If a model lacks end-frame support while an end-frame is configured, a warning notice is rendered with a direct "Clear" action without completely disabling write controls [frontend/src/components/canvas/timeline/EndFrameRow.tsx:84-166]().

```mermaid
graph TD
    A["EndFrameRow"] --> B["useModelCapabilities"]
    B --> C{"last_frame supported?"}
    C -- "No & Has EndFrame" --> D["Show Inline Warning & Clear Action"]
    C -- "Yes / Unset" --> E["Standard Controls Enabled"]
    A --> F["EndFramePicker"]
    F --> G["API.selectEndFrame"]
    F --> H["API.uploadEndFrame"]
    F --> I["API.clearEndFrame"]

    classDef default stroke:#000,fill:none;
```
*Sources: [frontend/src/components/canvas/timeline/EndFrameRow.tsx:45-148](), [frontend/src/components/canvas/timeline/EndFramePicker.tsx:1-50]()*

---

# Page: Speech, Narration Audio, and Composition

# Speech, Narration Audio, and Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/skills/compose-video/SKILL.md
- agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py
- agent_runtime_profile/.claude/skills/generate-assets/SKILL.md
- agent_runtime_profile/.claude/skills/generate-storyboard/SKILL.md
- agent_runtime_profile/.claude/skills/generate-video/SKILL.md
- lib/artifacts/version_manager.py
- lib/infra/subprocess_deadline.py
- lib/infra/thumbnail.py
- lib/speech/audio_utils.py
- server/agent_runtime/sdk_tools/enqueue_image_edits.py
- server/agent_runtime/sdk_tools/enqueue_videos.py
- server/services/presentation/presentation_read_model.py
- server/services/project/project_archive.py
- server/services/tasks/narration_delivery_tasks.py
- tests/fakes.py
- tests/integration/lib/infra/__init__.py
- tests/integration/lib/infra/test_subprocess_deadline.py
- tests/integration/lib/speech/test_audio_utils.py
- tests/integration/server/services/project/test_project_archive_service.py
- tests/unit/lib/infra/test_subprocess_deadline.py
- tests/unit/lib/infra/test_thumbnail_fallback.py
- tests/unit/test_compose_video_ffmpeg_resolution.py

</details>



## Purpose and Scope

This page documents the speech domain core (`lib/speech/`), text-to-speech (TTS) integration through the generation queue and task services, the presentation read model, and the local FFmpeg video composition skill (`compose-video`). It details how scripts are bound to character voices, how narration delivery modes (`post_production` versus `use_tts`) affect timing and queue execution, and how final production deliverables are assembled.

---

## 1. Speech Domain Core (`lib/speech/`)

The core speech domain manages character voice assignments, speech rates, narration delivery modes, audio inspection utilities, and script unit admission. 

### Narration Delivery Modes
ArcReel supports two explicit narration delivery mechanisms for narrative content modes (`narration`), defined dynamically per request without persisting stale delivery defaults [agent_runtime_profile/.claude/skills/generate-video/SKILL.md:67-75]():
- `post_production`: Videos are generated normally with visual tracks and native audio. Narration is deferred to external post-production tools (such as Jianying/CapCut) [agent_runtime_profile/.claude/skills/generate-video/SKILL.md:71-72]().
- `use_tts`: Synthesizes fresh narration audio using configured TTS backends. Actual media durations are used during timeline projection and time-budget validation [agent_runtime_profile/.claude/skills/generate-video/SKILL.md:73-74]().

### Audio Utilities & Composition
Audio inspection relies on FFmpeg/FFprobe wrappers (`lib/speech/audio_utils.py`) to probe existing media durations without full decoding. Script units are validated and admitted through helper functions such as `admit_script_unit` [lib/speech/speech_composition.py](), ensuring voice parameters, speech rate multipliers, and target durations match downstream constraints.

```mermaid
graph TD
    A["User Narration Request"] --> B{"Delivery Mode Selection"}
    B -->|"post_production"| C["Skip TTS / Defer to External Editor"]
    B -->|"use_tts"| D["Resolve TTS Settings & Speed"]
    D --> E["Queue Narration Audio Task"]
    E --> F["Probe Audio Duration via audio_utils.py"]
    F --> G["Project Timeline & Validate Durations"]

    subsch ["Code Entity Space"]
    D -.-> H["lib/speech/narration_delivery.py"]
    E -.-> I["server/services/tasks/narration_delivery_tasks.py"]
    F -.-> J["lib/speech/audio_utils.py"]
    end
```

Sources: [agent_runtime_profile/.claude/skills/generate-video/SKILL.md:67-85](), [lib/speech/audio_utils.py](), [lib/speech/speech_composition.py]()

---

## 2. TTS through the Generation Queue

Narration audio generation and duration preparation are orchestrated via task services in `server/services/tasks/narration_delivery_tasks.py`. 

### Key Components & Data Flow
- `CurrentTtsSettingsResolver`: Resolves freshness inputs through the active audio lane model configuration [server/services/tasks/narration_delivery_tasks.py:98-128]().
- `ResolvedTtsSettingsResolver`: Serves a specific audio lane snapshot to current-state delivery projections [server/services/tasks/narration_delivery_tasks.py:76-96]().
- Duration & Artifact Checks: `_selected_current_video_record` inspects version histories and artifact manifests to verify video currency against narrative audio bindings [server/services/tasks/narration_delivery_tasks.py:130-177]().

```mermaid
graph TD
    Task["Narration Generation Task"] --> Resolver["CurrentTtsSettingsResolver"]
    Resolver --> AudioLane["Resolve Audio Lane Context"]
    AudioLane --> Synthesize["Backend TTS Synthesis"]
    Synthesize --> Artifact["Commit Staged Audio Version"]
    Artifact --> Manifest["Update Project Artifact Manifest"]

    subsch ["Code Entity Space"]
    Resolver -.->|server/services/tasks/narration_delivery_tasks.py| CodeA["CurrentTtsSettingsResolver"]
    AudioLane -.->|server/services/tasks/generation_context.py| CodeB["resolve_generation_context"]
    end
```

Sources: [server/services/tasks/narration_delivery_tasks.py:1-177]()

---

## 3. Presentation Read Model

The presentation read model (`server/services/presentation/presentation_read_model.py`) unifies script timelines, audio track positioning, and visual asset manifests into a coherent state model consumed by export services and preview components.

It computes timing synchronization boundaries, handles missing audio placeholders, and correlates script segments with physical media files on disk, ensuring that downstream rendering and export flows (such as CapCut/Jianying draft generation) receive a consistent structural view.

Sources: [server/services/presentation/presentation_read_model.py]()

---

## 4. Video Composition & The `compose-video` Skill

For drama content modes utilizing top-level `scenes[]` scripts, ArcReel provides a local composition skill and script located at `agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py` [agent_runtime_profile/.claude/skills/compose-video/SKILL.md:1-12]().

### Script Implementation Details
- **FFmpeg Binary Resolution**: `resolve_ffmpeg_tools` scans the system `PATH` and platform-specific fallback directories (`candidate_ffmpeg_dirs`) for `ffmpeg` and `ffprobe` [agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py:104-178]().
- **Subprocess Execution**: `run_with_deadline` (`lib/infra/subprocess_deadline.py`) executes external video encoding processes with strict timeout enforcement, automatic termination/kill fallback graces, and partial output cleanup [lib/infra/subprocess_deadline.py:92-130]().
- **Transitions and BGM**: Maps scene-level `transition_to_next` properties (e.g. `cut`, `fade`, `dissolve`, `wipe`) to FFmpeg `xfade` filter graphs and mixes optional BGM streams with fixed volume attenuation [agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py:64-74](), [agent_runtime_profile/.claude/skills/compose-video/SKILL.md:38-46]().

```mermaid
graph TD
    Script["Script File scenes[]"] --> Load["ProjectManager.load_script()"]
    Load --> Collect["Collect generated_assets.video_clip"]
    Collect --> Check["resolve_ffmpeg_tools()"]
    Check --> Run["run_with_deadline() (FFmpeg Process)"]
    Run --> Music{"--music specified?"}
    Music -->|Yes| Mix["Audio Mix amix / BGM volume=0.3"]
    Music -->|No| Output["Final Output in output/"]
    Mix --> Output

    subsch ["Code Entity Space"]
    Load -.->|agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py| CodeA["_require_project_cwd"]
    Check -.->|agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py| CodeB["resolve_ffmpeg_tools"]
    Run -.->|lib/infra/subprocess_deadline.py| CodeC["run_with_deadline"]
    end
```

Sources: [agent_runtime_profile/.claude/skills/compose-video/SKILL.md:1-97](), [agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py:1-207](), [lib/infra/subprocess_deadline.py:92-130]()

---

# Page: Usage Tracking, Billing, and Versioning

# Usage Tracking, Billing, and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/b66f6d617e3f_api_calls_generate_audio_no_default.py
- frontend/src/components/canvas/reference/UnitList.tsx
- frontend/src/components/canvas/reference/UnitPreviewPanel.test.tsx
- frontend/src/components/canvas/reference/UnitPreviewPanel.tsx
- frontend/src/components/canvas/reference/UnitRail.tsx
- frontend/src/components/canvas/reference/advisory-problems.ts
- frontend/src/components/canvas/reference/unit-status.tsx
- frontend/src/components/canvas/timeline/VersionTimeMachine.test.tsx
- frontend/src/components/canvas/timeline/VersionTimeMachine.tsx
- frontend/src/components/usage/CancelConfirmDialog.tsx
- frontend/src/components/usage/UsageActiveRow.tsx
- frontend/src/components/usage/UsageAttentionCard.tsx
- frontend/src/components/usage/UsageBreakdownCard.tsx
- frontend/src/components/usage/UsageFilterBar.tsx
- frontend/src/components/usage/UsagePopover.cancel.test.tsx
- frontend/src/components/usage/UsageRecordsCard.tsx
- frontend/src/components/usage/UsageRecordsSection.breakdown.test.tsx
- frontend/src/components/usage/UsageRecordsSection.filters.test.tsx
- frontend/src/components/usage/UsageRecordsSection.records.test.tsx
- frontend/src/components/usage/UsageRecordsSection.trend.test.tsx
- frontend/src/components/usage/UsageRecordsSection.tsx
- frontend/src/components/usage/UsageTrendCard.tsx
- frontend/src/components/usage/UsageTrendChart.tsx
- frontend/src/components/usage/usage-fixtures.ts
- frontend/src/components/usage/usage-record-view.test.ts
- frontend/src/components/usage/usage-record-view.ts
- frontend/src/components/usage/usage-trend.test.ts
- frontend/src/components/usage/usage-trend.ts
- frontend/src/components/usage/use-task-cancellation.ts
- frontend/src/stores/reference-video-store.test.ts
- frontend/src/stores/reference-video-store.ts
- frontend/src/stores/usage-header-store.test.ts
- frontend/src/stores/usage-header-store.ts
- frontend/src/stores/usage-records-store.ts
- lib/billing/ledger.py
- lib/db/models/api_call.py
- lib/db/repositories/usage_repo.py
- server/routers/cost_estimation.py
- server/routers/usage.py
- tests/integration/lib/db/migrations/test_alembic_generate_audio_no_default.py
- tests/integration/lib/db/repositories/test_usage_repo.py
- tests/integration/server/routers/test_usage_router.py
- tests/unit/lib/backends/test_accounting_characterization.py
- tests/unit/lib/billing/test_ledger.py

</details>



## Purpose and Scope

This page documents the end-to-end subsystem responsible for tracking AI provider API invocations (`ApiCall`), calculating costs via the billing ledger and declarative pricing engine, supporting multi-currency handling, estimating project costs, managing artifact versioning and rollback (`VersionTimeMachine`), and powering the frontend usage analytics UI (records, trends, breakdowns, and active task cancellation).

---

## 1. `ApiCall` Accounting and `UsageRepository`

The core data structure for usage accounting is the `ApiCall` ORM model defined in [lib/db/models/api_call.py:13-61](). Every invocation to an external AI backend (text, image, video, audio) or internal generation task creates or updates an `ApiCall` record through `UsageRepository` [lib/db/repositories/usage_repo.py:163-185]().

### Lifecycle and State Machine
Calls transition through standard statuses managed by `UsageRepository`:
1. **Start Call (`start_call`)**: Records initial metadata (`project_name`, `call_type`, `model`, `prompt`, `resolution`, `duration_seconds`, `aspect_ratio`, `generate_audio`, `provider`, `task_id`, `purpose`) with `status = "pending"` [lib/db/repositories/usage_repo.py:170-185]().
2. **Response Bounding (`bound_provider_response`)**: Raw provider payloads are guarded against column bloat by `bound_provider_response`, ensuring that `last_provider_response` does not exceed `MAX_PROVIDER_RESPONSE_BYTES` (64 KiB) [lib/db/repositories/usage_repo.py:32-61]().
3. **Finish/Settle (`finish_call` / `finalize_pending_by_call_id`)**: Resolves pending calls into terminal states (`success`, `failed`, `cancelled`), calculates or applies the exact cost using `SettlementInput`, and computes `duration_ms` [lib/db/repositories/usage_repo.py:112-140]() [tests/integration/lib/db/repositories/test_usage_repo.py:112-170]().

**Title: ApiCall Accounting Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["User / Agent Media Request"]
    end

    subgraph "Code Entity Space"
        Repo["UsageRepository (lib/db/repositories/usage_repo.py)"]
        Model["ApiCall (lib/db/models/api_call.py)"]
        Calc["CostCalculator (lib/billing/cost_calculator.py)"]
        DB[(PostgreSQL / SQLite DB)]
    end

    Req --> Repo
    Repo -- "1. start_call()" --> Model
    Model -- "INSERT status='pending'" --> DB
    Repo -- "2. update_last_provider_response()" --> Model
    Model -- "Bound to 64KiB" --> DB
    Repo -- "3. finalize_pending_by_call_id()" --> Calc
    Calc -- "Compute cost & tokens" --> Repo
    Repo -- "UPDATE status='success' + cost" --> DB
```
Sources: [lib/db/models/api_call.py:13-61](), [lib/db/repositories/usage_repo.py:32-185](), [tests/integration/lib/db/repositories/test_usage_repo.py:32-170]()

---

## 2. Billing Ledger and Declarative Model Pricing

The billing domain core (`lib/billing/`) calculates precise financial expenditures and token consumption across diverse vendor models.

### Pricing Strategies and Parameters
- **`PricingParams`**: Encapsulates normalized pricing inputs such as duration, resolution, audio generation flags, input/output tokens, image tokens, and service tiers.
- **Cost Calculation**: `CostCalculator` resolves pricing formulas per provider (e.g., Gemini/Veo, OpenAI, Grok, Volcengine Ark) [tests/integration/lib/db/repositories/test_usage_repo.py:124-170](). Service tiers (e.g., `priority` vs. `default`) are passed directly into pricing calculations to apply correct multipliers [tests/integration/lib/db/repositories/test_usage_repo.py:146-170]().

---

## 3. Multi-Currency Handling and Cost Estimation Endpoints

ArcReel supports native multi-currency handling (primarily USD and CNY) depending on the underlying model provider [server/routers/cost_estimation.py:23-84]().

### Cost Estimation Service
The `/projects/{project_name}/cost-estimate` endpoint (`server/routers/cost_estimation.py`) aggregates script skeletons, existing project assets, and reference units to compute projected expenditures before job admission [server/routers/cost_estimation.py:23-84]().

```python
@router.get("/projects/{project_name}/cost-estimate")
async def get_cost_estimate(
    project_name: str,
    _t: Translator,
    reference_unit_id: str | None = None,
    narration_delivery: NarrationDelivery = POST_PRODUCTION,
):
    ...
```
Sources: [server/routers/cost_estimation.py:23-84]()

---

## 4. Artifact Version Management and Rollback

To ensure non-destructive asset iteration, generation tasks store outputs through version-controlled storage directories managed by `VersionManager`.

### `VersionTimeMachine` Component
The frontend component `VersionTimeMachine` (`frontend/src/components/canvas/timeline/VersionTimeMachine.tsx`) allows users to inspect historical versions, preview assets using `PresentationPlayer`, and roll back to previous iterations via REST mutations [frontend/src/components/canvas/timeline/VersionTimeMachine.tsx:60-159]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        UI["VersionTimeMachine.tsx"]
        API["API.restoreVersion()"]
        VM["VersionManager (lib/version_manager.py)"]
        Store["useProjectsStore / Fingerprints"]
    end

    UI -- "1. handleRestore(version)" --> API
    API -- "2. Restore version file" --> VM
    VM -- "3. Update current pointer & asset_fingerprints" --> Store
    Store -- "4. Cache-bust UI preview" --> UI
```
Sources: [frontend/src/components/canvas/timeline/VersionTimeMachine.tsx:60-159](), [frontend/src/components/canvas/reference/UnitPreviewPanel.tsx:142-152]()

---

## 5. Usage UI: Records, Trends, Breakdowns, and Task Cancellation

The usage dashboard and administration views provide comprehensive visibility into system consumption:
- **`UsageRecordsSection`**: Lists historical `UsageRecord` items with keyset pagination, filtering (`UsageFilterOptions`), and detailed call payloads [server/routers/usage.py:105-148]() [frontend/src/components/usage/UsageRecordsSection.tsx]().
- **`UsageTrendCard`**: Renders daily or weekly aggregated consumption trends (`UsageTrendChart`) for call counts and reference costs [frontend/src/components/usage/UsageTrendCard.tsx:22-120]() [frontend/src/components/usage/UsageRecordsSection.trend.test.tsx:35-130]().
- **`UsageBreakdownCard`**: Breaks down costs across projects, providers, and models.
- **Task Cancellation**: Active tasks and API calls can be canceled in real time via dedicated hooks and confirmation dialogs (`use-task-cancellation.ts`, `CancelConfirmDialog.tsx`) [frontend/src/components/usage/use-task-cancellation.ts]().

Sources: [server/routers/usage.py:31-220](), [frontend/src/components/usage/usage-record-view.ts:14-142](), [frontend/src/components/usage/UsageTrendCard.tsx:22-120](), [frontend/src/components/usage/UsageRecordsSection.trend.test.tsx:35-130]()

---

# Page: AI Agent Runtime

# AI Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- lib/db/models/session.py
- lib/db/repositories/session_repo.py
- server/agent_runtime/models.py
- server/agent_runtime/sdk_tools/text_generation.py
- server/agent_runtime/service.py
- server/agent_runtime/session_branch.py
- server/agent_runtime/session_manager.py
- server/agent_runtime/session_store.py
- server/routers/assistant.py

</details>



The AI Agent Runtime is the core orchestration layer that integrates the Claude Agent SDK into ArcReel. It provides a stateful, interactive environment where AI agents can examine project workspaces, execute specialized skills, manage drafts, and stream real-time responses to users via Server-Sent Events (SSE).

### High-Level Architecture

The runtime bridges stateless HTTP client requests with stateful, background-running `ClaudeSDKClient` sessions. It maintains session concurrency controls, translates transcripts into application-level turns, and enforces project security boundaries through in-process MCP (Model Context Protocol) tools and access policies.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Chat Input"]
    end

    subgraph "Code_Entity_Space"
        FE["server/routers/assistant.py:send_message"]
        Svc["server/agent_runtime/service.py:AssistantService"]
        Mgr["server/agent_runtime/session_manager.py:SessionManager"]
        Actor["server/agent_runtime/session_actor.py:SessionActor"]
        SDK["claude_agent_sdk:ClaudeSDKClient"]
    end

    User -->|POST /sessions/send| FE
    FE -->|invokes| Svc
    Svc -->|manages| Mgr
    Mgr -->|spawns| Actor
    Actor -->|wraps| SDK
```
Sources: [server/routers/assistant.py:146-162](), [server/agent_runtime/service.py:84-111](), [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/session_actor.py:25-50]()

---

### Core Subsystems and Child Pages

#### 1. Session Manager
The `SessionManager` and `ManagedSession` classes handle the complete lifecycle of Claude agent instances. This includes idle timeout defenses, LRU cache eviction, session ID key-swaps, forced interrupts on startup, and session branch/prefix forking for message rewrites.
- For details, see [Session Manager](#5.1).

Sources: [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/service.py:148-156]()

#### 2. Assistant Service and SSE Streaming
`AssistantService` coordinates request parsing, event log persistence, and entry pipeline processing. It delivers real-time assistant output via SSE streams with `Last-Event-ID` resume support, handle `AskUserQuestion` interactions, and project entries onto the frontend assistant store.
- For details, see [Assistant Service and SSE Streaming](#5.2).

Sources: [server/agent_runtime/service.py:84-126](), [server/routers/assistant.py:84-92]()

#### 3. SDK Tools and Remote MCP
Implements the in-process MCP tools (`mcp__arcreel__*`) located in `server/agent_runtime/sdk_tools/` for drafts, script plans, media queueing, and project patching. It handles tool execution runtime safety and sandbox access policies.
- For details, see [SDK Tools and Remote MCP](#5.3).

Sources: [server/agent_runtime/sdk_tools/text_generation.py:65-77](), [agent_runtime_profile/CLAUDE.narration.md:44-48]()

#### 4. Agent Profile, Skills, and Subagents
Defines the runtime profiles (`CLAUDE.narration.md`, `CLAUDE.drama.md`, `CLAUDE.ad.md`), content-mode video workflows, specialized subagents (`split-narration-segments`, `normalize-drama-script`, `split-reference-video-units`, `create-episode-script`), and external distributable skills.
- For details, see [Agent Profile, Skills, and Subagents](#5.4).

Sources: [agent_runtime_profile/CLAUDE.narration.md:1-15](), [agent_runtime_profile/CLAUDE.drama.md:1-15](), [agent_runtime_profile/CLAUDE.ad.md:1-15](), [agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-6]()

#### 5. Agent Configuration and Credentials
Manages agent configuration APIs, Anthropic/Claude credential storage, settings UI tabs (`AgentConfigTab`, `AddCredentialModal`), language rules, and project/user-level agent memory paths.
- For details, see [Agent Configuration and Credentials](#5.5).

Sources: [lib/agent/agent_memory_paths.py:1-15](), [server/agent_runtime/session_manager.py:17-23]()

---

### End-to-End Agent Execution Flow

The following sequence diagram illustrates how a user message flows from the React frontend through the assistant router into the underlying agent runtime and SDK client.

```mermaid
sequenceDiagram
    participant UI as "React Frontend (useAssistantSession)"
    participant Router as "server/routers/assistant.py"
    participant Service as "server/agent_runtime/service.py:AssistantService"
    participant Manager as "server/agent_runtime/session_manager.py:SessionManager"
    participant Actor as "server/agent_runtime/session_actor.py:SessionActor"
    participant SDK as "claude_agent_sdk:ClaudeSDKClient"

    UI->>Router: POST /sessions/send (content, session_id)
    Router->>Service: send_or_create(...)
    Service->>Manager: send_message(...)
    Manager->>Actor: enqueue(SessionCommand)
    Actor->>SDK: query(prompt)
    SDK-->>Actor: stream_event chunks
    Actor->>Manager: process stream events
    Manager->>Service: dispatch via SSE channel
    Service-->>UI: Server-Sent Events (deltas, tool calls)
```
Sources: [server/routers/assistant.py:146-162](), [server/agent_runtime/service.py:84-126](), [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/session_actor.py:25-50]()

---

# Page: Session Manager

# Session Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/db/models/session.py
- lib/db/repositories/session_repo.py
- server/agent_runtime/agent_access_policy.py
- server/agent_runtime/models.py
- server/agent_runtime/options_assembler.py
- server/agent_runtime/service.py
- server/agent_runtime/session_branch.py
- server/agent_runtime/session_manager.py
- server/agent_runtime/session_store.py
- server/routers/assistant.py
- tests/unit/server/agent_runtime/test_agent_access_policy.py
- tests/unit/server/agent_runtime/test_options_assembler.py
- tests/unit/server/agent_runtime/test_session_manager_sandbox.py

</details>



The `SessionManager` serves as the central orchestrator for the AI Agent runtime, handling the full lifecycle of `ClaudeSDKClient` instances [server/agent_runtime/session_manager.py:2-3](). It bridges stateless HTTP/SSE requests from the frontend and API routers with stateful, long-running Claude Agent SDK subagent processes using a managed actor-based concurrency architecture.

Sources: [server/agent_runtime/session_manager.py:1-60]()

---

## ManagedSession Lifecycle

A `ManagedSession` encapsulates a single active or idle agentic session [server/agent_runtime/session_manager.py:200-205](). It tracks connection states, event streams, background execution state via `SessionActor` [server/agent_runtime/session_manager.py:204](), and pending user queries or echoes [server/agent_runtime/session_manager.py:210-211]().

### 1. Creation and Connection
Sessions are initialized via `get_or_connect` or `send_new_session`:
* **`send_new_session`**: Bootstraps a new session with project context, generating a temporary UUID until the SDK provides the authoritative `sdk_session_id` [server/agent_runtime/session_manager.py:203]().
* **`get_or_connect`**: Retrieves an active session from memory or reconnects/re-initializes an idle session from the persistence store.

### 2. Message Flow and Buffering
Each session maintains an event channel (`SseChannel`) with an overflow defense strategy that evicts non-critical telemetry events while preserving critical message types (e.g., results, runtime status, and completions) [server/agent_runtime/session_manager.py:186-196]().

### 3. Interruption and Closure
* **`interrupt`**: Signals the underlying `SessionActor` to halt the active turn [server/agent_runtime/session_manager.py:613-644]().
* **`send_disconnect`**: Gracefully terminates the SDK client and shifts the session status to `closed` [server/agent_runtime/session_manager.py:163-169]().

### Session State Transition Diagram

The following diagram maps the logical session states to code entities within the runtime module.

```mermaid
graph TD
    classDef code font-family:monospace,font-size:14px;
    
    Start[""START""] --> Idle[""SessionStatus: idle""]:::code
    Idle -->|"send_message()"| Running[""SessionStatus: running""]:::code
    Running -->|"SDK_Completion"| Completed[""SessionStatus: completed""]:::code
    Running -->|"interrupt()"| Interrupted[""SessionStatus: interrupted""]:::code
    Interrupted -->|"cleanup"| Idle
    Completed -->|"cleanup"| Idle
    Running -->|"Exception"| Error[""SessionStatus: error""]:::code
    Error -->|"reconnect"| Idle

    subgraph "Code Entity Space"
    Idle
    Running
    Completed
    Interrupted
    Error
    end
```
*(Diagram: Session State Transitions and Code Entities)*

Sources: [server/agent_runtime/models.py:9-9](), [server/agent_runtime/session_manager.py:200-210]()

---

## Memory Leak Defense Mechanisms

Because each Claude SDK process consumes substantial memory and system descriptors, `SessionManager` implements a three-layer memory defense strategy to prevent resource exhaustion:

| Defense Layer | Mechanism / Function | Description |
| :--- | :--- | :--- |
| **Idle TTL** | `_schedule_cleanup` | After a session finishes execution, a timer begins. If no new interaction occurs within the configured delay, the session is disconnected and reaped [server/agent_runtime/session_manager.py:734-754](). |
| **LRU Eviction** | `_ensure_capacity` | When active sessions reach maximum concurrent limits, the manager identifies and force-closes the least-recently-used non-running session [server/agent_runtime/session_manager.py:458-482](). |
| **Patrol Loop** | `_patrol_loop` | A periodic background task that sweeps for abandoned sessions whose cleanup timers failed or encountered race conditions [server/agent_runtime/session_manager.py:756-779](). |

Sources: [server/agent_runtime/session_manager.py:458-482](), [server/agent_runtime/session_manager.py:734-779]()

---

## SDK Session ID Key-Swap

When a client creates a new session, the system assigns a temporary UUID for immediate routing. However, the external Claude SDK generates its own internal `sdk_session_id` upon subprocess startup. `SessionManager` handles this asynchronous discrepancy via a key-swap mechanism:

1. The session is temporarily registered in memory using the client-facing UUID [server/agent_runtime/session_manager.py:203]().
2. The background inbox consumer reads the initial status event from the SDK subprocess containing the real `sdk_session_id` [server/agent_runtime/session_manager.py:821-835]().
3. The manager updates `ManagedSession.resolved_sdk_id` and fires `sdk_id_event` to release any waiting threads [server/agent_runtime/session_manager.py:207-208]().

Sources: [server/agent_runtime/session_manager.py:203-208](), [server/agent_runtime/session_manager.py:821-835]()

---

## Interrupts and Force-Close Escalation

When stopping or destroying a session, `SessionManager` utilizes `SessionActor` to escalate termination stages cleanly and prevent zombie subprocesses:

1. **Graceful Disconnect**: Enqueues a `disconnect` command to the actor, awaiting a clean shutdown [server/agent_runtime/session_manager.py:163-167]().
2. **SIGTERM Signal**: If the subprocess does not exit within the grace window, a software termination signal is sent [server/agent_runtime/session_manager.py:702-710]().
3. **SIGKILL Escalation**: As a final defense against hung processes, `SIGKILL` is transmitted to the process group [server/agent_runtime/session_manager.py:712-720]().

Sources: [server/agent_runtime/session_manager.py:163-167](), [server/agent_runtime/session_manager.py:702-720]()

---

## SessionMetaStore Persistence

While `SessionManager` manages active runtimes in memory, `SessionMetaStore` persists session metadata using SQLAlchemy models and repositories. This separation provides several durability guarantees:

* **Crash Recovery**: Survives service restarts by inspecting stored states [server/agent_runtime/service.py:92-100]().
* **Project Mapping**: Links sessions directly to their respective project workspace names (`AgentSession.project_name`) [lib/db/models/session.py:16-16]().
* **Status Tracking**: Maintains global records for session statuses (`idle`, `running`, `error`, `interrupted`, `closed`) even when unmounted from memory [server/agent_runtime/models.py:9-9](), [lib/db/models/session.py:18-18]().
* **Transcript Mirroring**: Integrates with `DbSessionStore` when `ARCREEL_SDK_SESSION_STORE` is active [server/agent_runtime/service.py:102-104]().

Sources: [server/agent_runtime/session_store.py:29-109](), [lib/db/models/session.py:11-32]()

---

## Session Branch and Prefix Fork for Message Rewrite

ArcReel supports editing past user messages ("message rewrite") via session branching (`docs/adr/0058`). When a user edits a historical message, `SessionBranchService` forks the existing session rather than mutating history in-place [server/agent_runtime/session_branch.py:49-64]().

### Workflow and Code Entities
1. **Anchor Validation**: `SessionBranchService.branch` verifies that the target anchor matches a valid user message within the event log [server/agent_runtime/session_branch.py:65-89]().
2. **Prefix Copying**: `copy_session_prefix` duplicates transcript entries up to the anchor point into a new `new_session_id` namespace [server/agent_runtime/session_branch.py:98-104]().
3. **Supersession Marking**: The original session row is marked as superseded (`AgentSession.superseded_by`) pointing to the new branched session [server/agent_runtime/session_branch.py:114-115](), [lib/db/models/session.py:22-22]().

```mermaid
sequenceDiagram
    participant API as "assistant.py"
    participant SBS as "SessionBranchService"
    participant Store as "SessionStoreLike"
    participant Meta as "SessionMetaStore"
    participant Repo as "SessionRepository"

    API->>SBS: branch(session_id, anchor_uuid)
    SBS->>Meta: get(session_id)
    SBS->>Store: copy_session_prefix(...)
    SBS->>Meta: create(project_name, new_session_id, ...)
    SBS->>Meta: mark_superseded(session_id, new_session_id)
    Meta->>Repo: update superseded_by column
    SBS-->>API: BranchedSession(new_session_id, resumable=True)
```
*(Data Flow: Session Branching and Message Rewrite)*

Sources: [server/agent_runtime/session_branch.py:49-133](), [lib/db/repositories/session_repo.py:96-105]()

---

# Page: Assistant Service and SSE Streaming

# Assistant Service and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/9c41ad2f7be5_add_agent_session_fork_lineage.py
- docs/adr/0058-session-branch-prefix-fork.md
- frontend/src/components/copilot/TodoListPanel.test.tsx
- frontend/src/components/copilot/TodoListPanel.tsx
- frontend/src/components/copilot/chat/ContentBlockRenderer.tsx
- frontend/src/components/copilot/chat/ToolCallWithResult.test.tsx
- frontend/src/components/copilot/chat/ToolCallWithResult.tsx
- frontend/src/stores/assistant-store.ts
- frontend/src/types/assistant.ts
- frontend/src/utils/entry-projection.test.ts
- frontend/src/utils/entry-projection.ts
- lib/db/models/session.py
- lib/db/repositories/session_repo.py
- server/agent_runtime/entry_pipeline.py
- server/agent_runtime/event_log.py
- server/agent_runtime/models.py
- server/agent_runtime/service.py
- server/agent_runtime/session_branch.py
- server/agent_runtime/session_manager.py
- server/agent_runtime/session_store.py
- server/agent_runtime/turn_schema.py
- server/routers/assistant.py

</details>



## Purpose and Scope

This page covers the core architecture of the ArcReel assistant runtime, focusing on `AssistantService` orchestration, the session event log (`EventLogStore`), the draft entry pipeline (`SessionEntryPipeline`), turn and block schemas (`turn_schema.py`), Server-Sent Events (SSE) streaming with resume support (`Last-Event-ID`), interactive tooling such as `AskUserQuestion`, and the client-side Zustand store and incremental projector (`entry-projection.ts`).

Sources: [server/agent_runtime/service.py:1-126](), [server/agent_runtime/event_log.py:1-10](), [frontend/src/utils/entry-projection.ts:1-20]()

## AssistantService Orchestration and Session Lifecycle

The `AssistantService` class (`server/agent_runtime/service.py`) acts as the central coordinator for agent interactions, integrating `SessionManager`, `SessionMetaStore`, `EventLogStore`, and `SessionBranchService` [server/agent_runtime/service.py:84-111](). It manages session persistence, lifecycle cleanups, and multi-turn message routing.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserQuery["User Chat Input & Image Attachments"]
        AgentResponse["Assistant Markdown & Tool Calls"]
        UserAnswers["AskUserQuestion Interactive Answers"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Router["server/routers/assistant.py:send_message"]
        Service["server/agent_runtime/service.py:AssistantService"]
        Manager["server/agent_runtime/session_manager.py:SessionManager"]
        Store["server/agent_runtime/session_store.py:SessionMetaStore"]
        Log["server/agent_runtime/event_log.py:EventLogStore"]
    end

    UserQuery --> Router
    Router --> Service
    Service --> Manager
    Manager --> Store
    Manager --> Log
    Log --> Service
    Service --> AgentResponse
    UserAnswers --> Router
```
*Diagram 1: Bridging natural language messaging and interactive tool prompts to backend orchestration services.*

Sources: [server/agent_runtime/service.py:84-126](), [server/routers/assistant.py:146-162]()

## Event Log and Entry Pipeline

The event log (`server/agent_runtime/event_log.py`) serves as the single source of truth for the UI timeline. All raw SDK outputs are normalized at the write point: `tool_result` items become independent log entries, subagent messages are tagged with `parent_tool_use_id`, and transient stream events are filtered out [server/agent_runtime/event_log.py:1-8]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RawSDKStream["Raw SDK Transcript & Stream Chunks"]
        NormalizedEvents["Normalized Timeline Entries (seq, uuid, type)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Pipeline["server/agent_runtime/entry_pipeline.py:SessionEntryPipeline"]
        EventStore["server/agent_runtime/event_log.py:EventLogStore"]
        DbModel["lib/db/models/session_event.py:AgentSessionEventLogEntry"]
        Projector["frontend/src/utils/entry-projection.ts:createTimelineProjector"]
    end

    RawSDKStream --> Pipeline
    Pipeline --> EventStore
    EventStore --> DbModel
    DbModel --> Projector
    Projector --> NormalizedEvents
```
*Diagram 2: Mapping raw agent streams through the entry pipeline and persistence layer to the frontend projector.*

Sources: [server/agent_runtime/event_log.py:1-48](), [server/agent_runtime/entry_pipeline.py:1-50](), [frontend/src/utils/entry-projection.ts:116-147]()

## Turn Schema and Content Blocks

Data payloads in the assistant system strictly adhere to the schema defined in `server/agent_runtime/turn_schema.py`. Every content block is normalized to include an explicit `type` (`text`, `thinking`, `tool_use`, `tool_result`, `skill_invocation`, `task_progress`, `interrupt_notice`, `question_answer`, `agent_failure`, or `image`) [server/agent_runtime/turn_schema.py:50-101]().

| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| `Turn` | `frontend/src/types/assistant.ts:87-93` | Logical grouping of user, assistant, or system content blocks. |
| `ContentBlock` | `server/agent_runtime/turn_schema.py:8-19` | Atomic building block representing text, tool executions, or status updates. |
| `DraftState` | `frontend/src/types/assistant.ts:136-144` | Server-side streaming preview state associated with an active message ID. |
| `TimelineEntry` | `frontend/src/types/assistant.ts:106-134` | Persisted, sequence-ordered event log entry used as the primary timeline read source. |

Sources: [server/agent_runtime/turn_schema.py:8-112](), [frontend/src/types/assistant.ts:28-134]()

## SSE Entry Streaming and Last-Event-ID Resume

Real-time streaming to the client is managed via Server-Sent Events (SSE). Clients can resume interrupted streams by supplying the standard `Last-Event-ID` HTTP header (or query parameter), which the backend uses to replay missed event log entries starting from the specified sequence number before transitioning back into live streaming mode [server/agent_runtime/service.py:270-344]().

Sources: [server/agent_runtime/service.py:270-344](), [server/routers/assistant.py:207-227]()

## AskUserQuestion and Interactive Tooling

When the agent invokes the `AskUserQuestion` tool (`_ASK_USER_QUESTION_TOOL`), the runtime pauses execution or awaits structured option selections from the user. These answers are captured and normalized into `question_answer` timeline entries, which backfill the corresponding tool use blocks [server/agent_runtime/event_log.py:64-176]().

Sources: [server/agent_runtime/event_log.py:64-176](), [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:105-107]()

## Frontend Entry Projection and Assistant Store

The frontend manages assistant state via `useAssistantStore` (`frontend/src/stores/assistant-store.ts`) and `createTimelineProjector` (`frontend/src/utils/entry-projection.ts`). The projector performs incremental folding over incoming `TimelineEntry` lists to produce `Turn` arrays without full-history re-renders, while maintaining draft replacement rules and optimistic UI updates [frontend/src/utils/entry-projection.ts:116-216](), [frontend/src/stores/assistant-store.ts:110-150]().

Sources: [frontend/src/stores/assistant-store.ts:1-150](), [frontend/src/utils/entry-projection.ts:116-216]()

---

# Page: SDK Tools and Remote MCP

# SDK Tools and Remote MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/references/workflow-plan.md
- agent_runtime_profile/.claude/skills/compose-video/SKILL.md
- agent_runtime_profile/.claude/skills/compose-video/scripts/compose_video.py
- agent_runtime_profile/.claude/skills/generate-assets/SKILL.md
- agent_runtime_profile/.claude/skills/generate-storyboard/SKILL.md
- agent_runtime_profile/.claude/skills/generate-video/SKILL.md
- agent_runtime_profile/.claude/skills/manage-project/SKILL.md
- server/agent_runtime/agent_access_policy.py
- server/agent_runtime/options_assembler.py
- server/agent_runtime/sdk_tools/__init__.py
- server/agent_runtime/sdk_tools/asset_inventory.py
- server/agent_runtime/sdk_tools/enqueue_image_edits.py
- server/agent_runtime/sdk_tools/enqueue_videos.py
- server/agent_runtime/sdk_tools/patch_episode_meta.py
- server/agent_runtime/sdk_tools/patch_project.py
- server/agent_runtime/sdk_tools/rename_asset.py
- server/agent_runtime/sdk_tools/retry_project_migration.py
- server/agent_runtime/sdk_tools/workflow_status.py
- server/media_tools/narration_audio.py
- server/media_tools/videos.py
- server/remote_mcp.py
- server/tool_runtime.py
- tests/integration/server/test_remote_mcp.py
- tests/integration/server/test_text_task_queue.py
- tests/unit/server/agent_runtime/test_agent_access_policy.py
- tests/unit/server/agent_runtime/test_options_assembler.py
- tests/unit/server/agent_runtime/test_session_manager_sandbox.py
- tests/unit/server/test_tool_runtime.py
- tests/unit/test_compose_video_ffmpeg_resolution.py

</details>



## Purpose and Scope

This page documents ArcReel's Model Context Protocol (MCP) tool architecture, comprising in-process Claude SDK tools (`server/agent_runtime/sdk_tools/`) [server/agent_runtime/sdk_tools/__init__.py:1-10](), the host-independent execution runtime (`server/tool_runtime.py`) [server/tool_runtime.py:1-3](), remote MCP hosting via Streamable HTTP (`server/remote_mcp.py`) [server/remote_mcp.py:1-3](), and agent access policies for sandboxing (`server/agent_runtime/options_assembler.py`) [server/agent_runtime/options_assembler.py:1-11](). 

---

## 1. In-Process MCP SDK Tools Catalogue

ArcReel registers a comprehensive set of MCP tools that run directly in the server main process rather than inside the isolated agent sandbox [server/agent_runtime/sdk_tools/__init__.py:1-6](). This enables direct access to `projects/.arcreel.db` and HTTP media providers without punching security holes in filesystem read denials or network allowlists [server/agent_runtime/sdk_tools/__init__.py:3-6]().

The single source of truth for tool identifiers is `ARCREEL_MCP_TOOL_IDS` defined in `server/agent_runtime/sdk_tools/__init__.py` [server/agent_runtime/sdk_tools/__init__.py:75-82](). Frontend i18n dictionaries cross-check these IDs during CI builds (`tests/unit/test_frontend_mcp_tool_i18n.py`) [server/agent_runtime/sdk_tools/__init__.py:78-81]().

```mermaid
graph TD
    sub53_Natural_Language["Natural Language Space"] --> sub53_MCP_Tool["mcp__arcreel__generate_videos"]
    sub53_MCP_Tool --> sub53_SdkAdapter["server/agent_runtime/sdk_tools/enqueue_videos.py:generate_videos_tool"]
    sub53_SdkAdapter --> sub53_MediaTool["server/media_tools/videos.py:_definition"]
    sub53_MediaTool --> sub53_ToolRuntime["server/tool_runtime.py"]

    Sources: server/agent_runtime/sdk_tools/enqueue_videos.py:1-10, server/agent_runtime/sdk_tools/__init__.py:75-121
```

Tools are categorized by function:
- **Project & Entry**: `list_projects`, `create_project`, `upload_source`, `patch_project`, `rename_asset` [server/agent_runtime/sdk_tools/__init__.py:83-121]().
- **Drafts & Script Plans**: `generate_script_plan`, `open_draft`, `patch_draft`, `promote_draft`, `discard_draft`, `confirm_script_review` [server/agent_runtime/sdk_tools/__init__.py:106-112]().
- **Media Generation Enqueueing**: `generate_assets`, `generate_storyboards`, `edit_images`, `generate_grid`, `generate_videos`, `generate_narration_audio` [server/agent_runtime/sdk_tools/__init__.py:100-105]().
- **Batch & Workflow Status**: `get_generation_batch`, `cancel_generation_batch`, `get_workflow_plan`, `complete_script_plan_rebuild` [server/agent_runtime/sdk_tools/__init__.py:87-91]().

Sources: [server/agent_runtime/sdk_tools/__init__.py:1-162]()

---

## 2. Host-Independent Tool Runtime

The execution logic for all tools is centralized in `server/tool_runtime.py` [server/tool_runtime.py:1-3](). It decouples tool handlers from transport layers (such as embedded Claude SDK sessions or remote MCP HTTP endpoints).

```mermaid
graph TD
    sub53_Caller["Caller / Remote MCP Client"] --> sub53_ServerRuntime["server/remote_mcp.py"]
    sub53_ServerRuntime --> sub53_ToolRuntimeCore["server/tool_runtime.py"]
    sub53_ToolRuntimeCore --> sub53_ProjectManager["lib/project/project_manager.py:ProjectManager"]
    sub53_ToolRuntimeCore --> sub53_GenerationQueue["lib/generation/generation_queue.py:GenerationQueue"]

    Sources: server/remote_mcp.py:1-108, server/tool_runtime.py:170-193
```

### Key Typed Contracts and Dataclasses
- `ToolRequest[RequestT]`: Wraps strongly typed Pydantic or dataclass payloads [server/tool_runtime.py:170-172]().
- `ProjectScope`: Binds execution to a specific `project_name` and `projects_root` path [server/tool_runtime.py:175-178]().
- `CallerContext`: Distinguishes between `embedded` agent calls and `mcp` remote invocations along with `user_id` tracking [server/tool_runtime.py:181-184]().
- `Services`: Bundles domain dependencies including `ProjectManager`, `WorkflowPlanner`, `ConfigResolver`, and `GenerationQueue` [server/tool_runtime.py:187-192]().
- `ToolOutcome[T]`: Contains either a successfully resolved value or a structured `ToolProblem` [server/tool_runtime.py:195-209]().

Sources: [server/tool_runtime.py:170-211]()

---

## 3. Remote MCP Hosting and Transport

ArcReel exposes its complete MCP capability over Streamable HTTP via `server/remote_mcp.py` [server/remote_mcp.py:1-3](). This permits external agents or remote clients to interact with projects under token-based authorization.

### Authentication and API Key Verification
The `ArcApiKeyVerifier` bridges MCP `Bearer` authentication tokens to ArcReel's native API key validation infrastructure (`_verify_api_key`), verifying `arc-` prefixed keys and establishing client identities (`AccessToken`) [server/remote_mcp.py:125-138]().

### Outcome Formatting
Domain outcomes are translated into MCP `CallToolResult` objects by `_to_mcp_result`, which encodes structured problem payloads when execution fails (`isError=True`) or serializes successful return models [server/remote_mcp.py:148-164]().

Sources: [server/remote_mcp.py:1-164]()

---

## 4. Agent Access Policy and Sandboxing

Security boundaries and execution options are configured via `server/agent_runtime/options_assembler.py` and `server/agent_runtime/agent_access_policy.py`.

### Environment Injection and Isolation
`OptionsAssembler.build_provider_env_overrides` loads active Anthropic credentials securely from the database while explicitly blanking out competing provider environment variables to ensure strict isolation within child agent processes [server/agent_runtime/options_assembler.py:52-71]().

### System Prompt Preset Assembly
The assembler dynamically compiles system prompt segments, including locale language directives (`_build_append_prompt`), session-invariant project context, and user memory indexes [server/agent_runtime/options_assembler.py:121-143]().

Sources: [server/agent_runtime/options_assembler.py:1-167](), [server/agent_runtime/agent_access_policy.py:1-35]()

---

# Page: Agent Profile, Skills, and Subagents

# Agent Profile, Skills, and Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .out-of-scope/alternative-agent-runtime-backends.md
- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.ad.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.drama.md
- agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- docs/adr/0061-batch-video-admission-all-or-nothing.md
- frontend/src/components/pages/ExternalAgentModal.test.tsx
- frontend/src/components/pages/ExternalAgentModal.tsx
- public/agent-installation-guide.md
- server/agent_runtime/sdk_tools/text_generation.py
- skills/setup-arcreel-skills/SKILL.md
- skills/setup-arcreel-skills/agents/openai.yaml
- skills/video-workflow/SKILL.md
- skills/video-workflow/references/generation-modes.md
- skills/video-workflow/references/generation-results.md
- skills/video-workflow/references/plan-safety.md
- tests/unit/test_distributed_skills.py
- tests/unit/test_public_contract.py

</details>



## Purpose and Scope

This page documents the agent runtime architecture located in `agent_runtime_profile/` and `skills/`. It covers the content-mode-specific runtime profiles (`CLAUDE.narration.md`, `CLAUDE.drama.md`, and `CLAUDE.ad.md`), the orchestration logic of the `video-workflow` skill across different modes, focused subagents (`split-narration-segments`, `normalize-drama-script`, `split-reference-video-units`, and `create-episode-script`), and distributable external agent skills.

---

## 1. Content-Specific Runtime Profiles (`agent_runtime_profile/`)

The agent runtime customizes its behavior based on the project's content mode (`narration`, `drama`, or `ad`) defined in `project.json`. Each mode utilizes a dedicated profile that governs formatting rules, prompt authoring constraints, and tool usage boundaries `[agent_runtime_profile/CLAUDE.narration.md:2-68]`, `[agent_runtime_profile/CLAUDE.drama.md:2-68]`, `[agent_runtime_profile/CLAUDE.ad.md:2-72]`.

*   **Narration (`CLAUDE.narration.md`)**: Focuses on preserving verbatim source text (`novel_text`) for voiceover/narration, pairing segments with visual storyboards or reference units `[agent_runtime_profile/CLAUDE.narration.md:6-12]`.
*   **Drama (`CLAUDE.drama.md`)**: Tailored for dramatic adaptations and screenplays. Employs a two-stage process (script plan normalization followed by prompt authoring) to handle dialogue, actions, and character emotional arcs `[agent_runtime_profile/CLAUDE.drama.md:6-12]`.
*   **Ad / Short Film (`CLAUDE.ad.md`)**: Operates on creative briefs (`brief`) and structured product inventories (`products`), maintaining a single-episode workflow (`target_duration`) with strict product fidelity checks `[agent_runtime_profile/CLAUDE.ad.md:6-23]`.

### Natural Language Space to Code Entity Space (Runtime Profiles)

```mermaid
graph TD
    subgraph "Natural-Language-Space-(Agent-Profile)"
        A["Narration Content Mode"]
        B["Drama Content Mode"]
        C["Ad Content Mode"]
    end

    subgraph "Code-Entity-Space-(Runtime-Profiles-&-Tools)"
        direction TB
        P1["agent_runtime_profile/CLAUDE.narration.md"]
        P2["agent_runtime_profile/CLAUDE.drama.md"]
        P3["agent_runtime_profile/CLAUDE.ad.md"]
        T1["server/agent_runtime/sdk_tools/text_generation.py:get_video_capabilities_tool"]
        T2["server/tool_runtime/drafts.py:open_draft"]
        T3["server/tool_runtime/drafts.py:patch_draft"]
    end

    A --> P1
    B --> P2
    C --> P3

    P1 --> T1
    P2 --> T2
    P3 --> T3
```
Sources: [agent_runtime_profile/CLAUDE.narration.md:1-70](), [agent_runtime_profile/CLAUDE.drama.md:1-70](), [agent_runtime_profile/CLAUDE.ad.md:1-75](), [server/agent_runtime/sdk_tools/text_generation.py:65-158]()

Sources: [agent_runtime_profile/CLAUDE.narration.md](), [agent_runtime_profile/CLAUDE.drama.md](), [agent_runtime_profile/CLAUDE.ad.md]()

---

## 2. Video-Workflow Orchestration Skill per Content Mode

The orchestrator skill (`video-workflow`) acts as the central coordinator for user projects. Rather than hardcoding a rigid execution path, the orchestrator queries the FastAPI server for the current workflow plan and executes the next authorized action `[agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md:35-47]`, `[agent_runtime_profile/.claude/skills/video-workflow/SKILL.drama.md:35-47]`.

### Orchestration Flow
1. **Plan Inspection**: The orchestrator invokes `mcp__arcreel__get_workflow_plan({})` to retrieve `steps[]` and the singular `next_action` `[agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md:44-46]()`.
2. **Subagent Dispatch**: Based on `next_action.type` (e.g., `analyze_assets`, `prepare_script_plan`), the orchestrator dispatches the appropriate specialized subagent `[agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md:123-132]()`.
3. **User Confirmation**: After each subagent returns, the orchestrator presents a summary and waits for user confirmation via `AskUserQuestion` before proceeding `[agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md:66-74]()`.

### Natural Language Space to Code Entity Space (Orchestration)

```mermaid
graph TD
    subgraph "Natural-Language-Space-(User-Workflow)"
        U1["'Create New Video Project'"]
        U2["'Check Workflow Progress'"]
        U3["'Proceed to Next Step'"]
    end

    subgraph "Code-Entity-Space-(Orchestration-Engine)"
        direction TB
        SK["agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md"]
        EP["server/tool_runtime/workflow.py:get_workflow_plan"]
        PM["lib/project/project_manager.py:ProjectManager"]
        SRV["server/routers/projects.py"]
    end

    U1 --> SRV
    SRV --> PM
    U2 --> SK
    U3 --> SK
    SK --> EP
    EP --> PM
```
Sources: [agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md:1-47](), [agent_runtime_profile/.claude/skills/video-workflow/SKILL.drama.md:1-47](), [server/agent_runtime/sdk_tools/text_generation.py:65-77]()

Sources: [agent_runtime_profile/.claude/skills/video-workflow/SKILL.narration.md](), [agent_runtime_profile/.claude/skills/video-workflow/SKILL.drama.md]()

---

## 3. Specialized Subagents and Draft Workflows

Subagents protect the main agent's context by taking on focused, high-context generation and parsing tasks. They interact with project data through atomic SDK MCP tools `[server/agent_runtime/sdk_tools/text_generation.py:103-184]()`.

### Key Subagents
*   **`split-narration-segments`**: Parses narration source text into structured chunks (`script_plan_segments.json`), aligning with reading cadence and model constraints `[agent_runtime_profile/.claude/agents/split-narration-segments.md:6-16]()`.
*   **`normalize-drama-script`**: Converts drama source texts into structured scene plans (`script_plan_normalized_script.json`) preserving verbatim dialogue or adapting narrative arcs `[agent_runtime_profile/.claude/agents/normalize-drama-script.md:6-16]()`.
*   **`split-reference-video-units`**: Splits source text into self-contained video units (`script_plan_reference_units.json`) for reference-video generation modes `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:6-16]()`.
*   **`create-episode-script`**: Invokes the `generate-script` skill to populate visual prompts (`image_prompt`, `video_prompt`) for confirmed script plans `[agent_runtime_profile/.claude/agents/create-episode-script.md:3-8]()`.

### Draft Quarantine and Promotion Lifecycle
To prevent concurrent editing conflicts and validate data integrity, script plans utilize a draft lifecycle managed by `open_draft`, `patch_draft`, and `promote_draft` `[server/agent_runtime/sdk_tools/text_generation.py:103-184]()`.

**Script Plan Draft Lifecycle**
```mermaid
sequenceDiagram
    participant SA as Subagent
    participant OD as server/tool_runtime/drafts.py:open_draft
    participant PD as server/tool_runtime/drafts.py:patch_draft
    participant PR as server/tool_runtime/drafts.py:promote_draft
    participant FS as File System (drafts/episode_N/)

    SA->>OD: open_draft(locator)
    OD->>FS: Load draft or create from formal
    OD-->>SA: Content, Violations, Revision
    SA->>PD: patch_draft(content, base_revision)
    PD->>FS: Atomically write draft with revision check
    PD-->>SA: New Revision
    SA->>PR: promote_draft(base_revision)
    PR->>PR: Validate constraints & syntax
    alt Validation Passed
        PR->>FS: Write formal script, clear draft
        PR-->>SA: Promotion Success
    else Validation Failed
        PR->>FS: Write *.invalid.json with violations[]
        PR-->>SA: Problem Report
    end
```
Sources: [server/agent_runtime/sdk_tools/text_generation.py:103-184](), [agent_runtime_profile/.claude/agents/split-narration-segments.md:98-134](), [agent_runtime_profile/.claude/agents/normalize-drama-script.md:90-135]()

Sources: [agent_runtime_profile/.claude/agents/split-narration-segments.md](), [agent_runtime_profile/.claude/agents/normalize-drama-script.md](), [agent_runtime_profile/.claude/agents/split-reference-video-units.md](), [agent_runtime_profile/.claude/agents/create-episode-script.md](), [server/agent_runtime/sdk_tools/text_generation.py]()

---

## 4. Distributable External Skills (`skills/`)

In addition to internal runtime profiles, ArcReel packages modular skills under `skills/` that can be installed into external agent environments (such as Claude Desktop, Cursor, or custom OpenAI-based harnesses) `[skills/setup-arcreel-skills/SKILL.md:1-10]()`.

*   **`skills/setup-arcreel-skills/`**: Initializes agent configuration bridges and environmental assumptions for external tool runners.
*   **`skills/video-workflow/`**: Standalone portable versions of the workflow orchestrator for external multi-agent teams.

Sources: [skills/setup-arcreel-skills/SKILL.md]()

---

# Page: Agent Configuration and Credentials

# Agent Configuration and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/agent/AddCredentialModal.test.tsx
- frontend/src/components/agent/AddCredentialModal.tsx
- frontend/src/components/agent/AgentLanguageRuleSection.tsx
- frontend/src/components/pages/AgentConfigTab.test.tsx
- frontend/src/components/pages/AgentConfigTab.tsx
- frontend/src/components/pages/SystemConfigPage.test.tsx
- frontend/src/components/pages/SystemConfigPage.tsx
- frontend/src/components/pages/settings/PromptTemplateList.test.tsx
- frontend/src/components/pages/settings/PromptTemplateList.tsx
- frontend/src/stores/config-status-store.test.ts
- frontend/src/stores/config-status-store.ts
- frontend/src/types/agent-credential.ts
- frontend/src/types/system.ts
- lib/prompts/prompt_templates/__init__.py
- server/routers/agent_config.py
- server/routers/system_config.py

</details>



This page covers the technical architecture and implementation of agent configuration, Anthropic/Claude credential management, the `AgentConfigTab` and `AddCredentialModal` UI components, agent language enforcement rules, and agent memory (both user-level and project-level) within the ArcReel system.

---

## Purpose and Scope

The agent subsystem provides the configuration and credential infrastructure required to run the embedded Claude Agent SDK and connect to Anthropic or custom-routed LLM endpoints. Accessible via the system settings "Control Booth" (`SystemConfigPage`), this subsystem handles global runtime tuning parameters, multi-credential switching, base URL validation, connection diagnostics, prompt-driven language rules, and persistent memory cabinets.

Sources:
- `frontend/src/components/pages/SystemConfigPage.tsx:1-122`
- `server/routers/system_config.py:1-48`
- `frontend/src/components/pages/AgentConfigTab.tsx:1-54`

---

## Agent Configuration API & Runtime Tuning

Global agent parameters—such as session cleanup delays and concurrency ceilings—are managed through the system configuration API (`server/routers/system_config.py`) and rendered in the frontend via `AgentConfigTab`.

### Data Model and Patching

The system configuration payload (`GetSystemConfigResponse`) exposes agent settings alongside media backend choices [frontend/src/types/system.ts:1-27](). When administrators adjust runtime parameters, the frontend computes a minimal `SystemConfigPatch` and dispatches an update [frontend/src/components/pages/AgentConfigTab.tsx:42-49]().

```typescript
export interface SystemConfigSettings {
  anthropic_api_key: { is_set: boolean; masked: string | null };
  anthropic_base_url: string;
  anthropic_model: string;
  anthropic_default_haiku_model: string;
  anthropic_default_opus_model: string;
  anthropic_default_sonnet_model: string;
  claude_code_subagent_model: string;
  agent_session_cleanup_delay_seconds: number;
  agent_max_concurrent_sessions: number;
  // ... media backend settings
}
```

### Natural Language to Code Entity Space: Configuration Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Control Booth Settings UI""]
        B[""Runtime Tuning Panel""]
    end

    subgraph "Code Entity Space"
        C[""SystemConfigPage.tsx""] --> D[""AgentConfigTab.tsx""]
        D --> E[""API.updateSystemConfig(patch)""]
        E --> F[""server/routers/system_config.py""]
        F --> G[""ConfigService / DB""]
    end

    A --> C
    B --> D
```

Sources:
- `frontend/src/types/system.ts:1-42`
- `frontend/src/components/pages/AgentConfigTab.tsx:42-121`
- `server/routers/system_config.py:1-48`

---

## Anthropic and Claude Credential Management

ArcReel supports multiple agent credentials through `server/routers/agent_config.py` and `AgentCredentialRepository`. Users can configure official Anthropic keys, custom API proxies, or import keys directly from existing custom media providers.

### Preset Providers and Custom Sentinels

The backend maintains a preset catalog via `lib/agent/agent_provider_catalog.py`, exposed through `/api/v1/agent/preset-providers` [server/routers/agent_config.py:59-80](). 

```typescript
export interface PresetProvider {
  id: string;
  display_name: string;
  icon_key: string;
  messages_url: string;
  discovery_url: string | null;
  default_model: string;
  suggested_models: string[];
  is_recommended: boolean;
}
```

### Credential Source Resolution

When creating or updating credentials (`CreateCredentialRequest`), the backend resolves the key source via `_resolve_key_source` [server/routers/agent_config.py:106-182](). Keys can be supplied directly in the request body or imported from an existing custom provider (`from_custom_provider_id`), avoiding duplicate secret entry.

```python
async def _resolve_key_source(
    body: CreateCredentialRequest, _t: Translator, session: AsyncSession
) -> tuple[str, str | None]:
    if body.from_custom_provider_id is None:
        if not body.api_key:
            raise HTTPException(status_code=422, detail=_t("agent_api_key_required"))
        return body.api_key, body.base_url
    if body.api_key is not None:
        raise HTTPException(status_code=422, detail=_t("agent_api_key_source_conflict"))
    provider = await CustomProviderRepository(session).get_provider(body.from_custom_provider_id)
    ...
    return provider.api_key, body.base_url or provider.base_url
```

### Base URL Validation

All custom base URLs undergo strict sanitization and validation through `validate_anthropic_base_url` to prevent SSRF and injection vulnerabilities [server/routers/agent_config.py:151-160]().

### Natural Language to Code Entity Space: Credential Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Add Credential Modal""]
        B[""Import from Custom Provider""]
    end

    subgraph "Code Entity Space"
        C[""AddCredentialModal.tsx""] --> D[""POST /api/v1/agent/credentials""]
        D --> E[""server/routers/agent_config.py:create_credential()""]
        E --> F[""AgentCredentialRepository""]
        F --> G[""Database Credential Record""]
    end

    A --> C
    B --> C
```

Sources:
- `server/routers/agent_config.py:1-200`
- `frontend/src/types/agent-credential.ts:1-62`

---

## UI Components: AgentConfigTab and AddCredentialModal

The user interface for agent management is organized around `AgentConfigTab` [frontend/src/components/pages/AgentConfigTab.tsx:55-] and `AddCredentialModal`.

### Component Composition

`AgentConfigTab` coordinates several child components:
- `AgentPageIntro`: Introduces the embedded vs. external agent architectural paths [frontend/src/components/pages/AgentConfigTab.tsx:171]()
- `CredentialsSection`: Renders the credential directory and active credential indicator
- `AgentLanguageRuleSection`: Displays and edits the system language prompt template [frontend/src/components/pages/AgentConfigTab.tsx:6]()
- `AgentMemoryCabinet`: Exposes user-level memory files and status [frontend/src/components/pages/AgentConfigTab.tsx:7]()

### Unsaved Changes Protection

Using `useWarnUnsaved(isDirty)`, the tab detects modifications to cleanup delays or concurrent session limits, prompting users before navigation [frontend/src/components/pages/AgentConfigTab.tsx:92-93](). Successful saves trigger `useConfigStatusStore` refresh and push a toast notification [frontend/src/components/pages/AgentConfigTab.tsx:114-115]().

Sources:
- `frontend/src/components/pages/AgentConfigTab.tsx:1-231`
- `frontend/src/stores/config-status-store.ts:1-164`

---

## Agent Language Rules and Memory Cabinet

### Agent Language Rules

Agent dialogue and generation prompts are bound to language rules governed by prompt templates. Specifically, `AgentLanguageRuleSection` reads and writes the `text/agent_language_rule` template, ensuring the agent consistently replies in the user's selected locale (e.g., `始终使用 {{ language }} 回复用户`) [frontend/src/components/pages/AgentConfigTab.test.tsx:97-99]().

### Agent Memory (User-Level and Project-Level)

The agent runtime maintains memory stores to preserve context across sessions:
1. **User-Level Memory**: Stored under user-specific directories (e.g., `/data/.arcreel/users/default/memory`), accessed via `API.getAgentMemory({ level: "user" })` [frontend/src/components/pages/AgentConfigTab.test.tsx:92-96]().
2. **Project-Level Memory**: Scoped to individual project directories for workflow-specific persistent lore and notes.

The `AgentMemoryCabinet` component visualizes line counts, byte sizes, and file lists for these memory cabinets directly within the configuration UI.

Sources:
- `frontend/src/components/pages/AgentConfigTab.test.tsx:175-198`

---

# Page: Providers, Endpoints, and Configuration

# Providers, Endpoints, and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/i18n/vi/errors.ts
- lib/config/registry.py
- lib/config/service.py
- lib/i18n/__init__.py
- lib/i18n/vi/__init__.py
- server/routers/providers.py
- tests/unit/server/routers/test_providers_api.py
- tests/unit/server/routers/test_system_version_api.py

</details>



The **Providers, Endpoints, and Configuration** system provides a centralized framework for managing AI model vendors, custom integrations, declarative endpoints, ComfyUI workflows, and global platform settings. It handles static capability registries, layered model resolution, credential persistence, and runtime dispatch.

## System Architecture Overview

The following diagram illustrates how static configuration registries, database-backed services, and runtime resolvers interact across the system domain layers.

**Providers and Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "Storage_Layer"
        DB_Settings["SystemSettingRepository (lib/config/repository.py)"]
        DB_Providers["ProviderConfigRepository (lib/config/repository.py)"]
        DB_Creds["CredentialRepository (lib/db/repositories/credential_repository.py)"]
    end

    subgraph "Service_Layer"
        SVC["ConfigService (lib/config/service.py)"]
        REG["PROVIDER_REGISTRY (lib/config/registry.py)"]
        RESOLVER["ConfigResolver (lib/config/resolver.py)"]
    end

    subgraph "Delivery_Routers"
        ROUTER_PROV["server/routers/providers.py"]
        ROUTER_SYS["server/routers/system_config.py"]
        ROUTER_CUSTOM["server/routers/custom_providers.py"]
    end

    DB_Settings --> SVC
    DB_Providers --> SVC
    DB_Creds --> SVC
    REG --> SVC
    SVC --> RESOLVER
    ROUTER_PROV --> SVC
    ROUTER_SYS --> SVC
    ROUTER_CUSTOM --> SVC
```
Sources: [lib/config/service.py:117-153](), [lib/config/registry.py:38-91](), [server/routers/providers.py:25-35]()

---

## 6.1 Provider Registry and Config Resolution

The **Provider Registry** serves as the static source of truth for all built-in model vendors, defining model metadata, capabilities, default concurrency lanes, and pricing structures through `ProviderMeta` and `ModelInfo` [lib/config/registry.py:38-90](). The `ConfigService` integrates these static definitions with active database credentials [lib/config/service.py:117-168](), while `ConfigResolver` handles layered model and capability resolution at runtime.

For details, see [Provider Registry and Config Resolution](#6.1).

Sources: [lib/config/registry.py:38-90](), [lib/config/service.py:117-168](), [server/routers/providers.py:53-118]()

---

## 6.2 Custom Providers

The **Custom Providers** subsystem enables integration with any OpenAI-compatible or Google-compatible API backend. It provides automated model discovery (`discover_models`), custom endpoint mapping, capability parsing, and secure credential storage via dedicated database repositories.

For details, see [Custom Providers](#6.2).

Sources: [server/routers/providers.py:53-118](), [lib/config/registry.py:38-90]()

---

## 6.3 Declarative Endpoint Definitions

ArcReel supports **Declarative Endpoint Definitions** to let administrators and advanced users define custom API integration schemas without writing Python code. This layer includes JSON schema validation, response extractors using a subset of JSONPath, trial-run testing tools, and import/export utilities.

For details, see [Declarative Endpoint Definitions](#6.3).

Sources: [lib/config/service.py:117-153]()

---

## 6.4 ComfyUI Workflow Integration

The **ComfyUI Workflow Integration** extends custom backends to support localized or cloud-hosted ComfyUI node graphs. It parses workflow JSON structures, infers node bindings, builds execution requests dynamically, and retrieves rendered media artifacts through specialized runtime adapters.

For details, see [ComfyUI Workflow Integration](#6.4).

Sources: [lib/config/registry.py:38-90]()

---

## 6.5 Endpoint Market

The **Endpoint Market** acts as an extensible marketplace and distribution channel for community-created provider integrations, declarative endpoints, and workflow templates. It manages remote registry sources, local package installation, update tracking, and automated validation in CI publishing workflows.

For details, see [Endpoint Market](#6.5).

Sources: [lib/config/service.py:117-168]()

---

## 6.6 System Configuration UI

The **System Configuration UI** is a comprehensive settings interface divided into dedicated management tabs (agent parameters, provider credentials, media defaults, usage metrics, API keys, endpoints, market integrations, and system version info). It is powered by the `system_config` router and monitors configuration health using the `ConfigStatusStore`.

For details, see [System Configuration UI](#6.6).

Sources: [server/routers/providers.py:53-118](), [lib/config/service.py:117-153]()

---

# Page: Provider Registry and Config Resolution

# Provider Registry and Config Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0035-frontend-provider-config-fetched-fresh-no-cache.md
- docs/adr/0054-media-model-capability-buckets.md
- frontend/src/components/pages/ApiKeysTab.test.tsx
- frontend/src/components/pages/ApiKeysTab.tsx
- frontend/src/components/pages/CredentialList.tsx
- frontend/src/components/pages/ProviderDetail.test.tsx
- frontend/src/components/pages/ProviderDetail.tsx
- frontend/src/components/pages/ProviderSection.test.tsx
- frontend/src/components/pages/ProviderSection.tsx
- frontend/src/components/pages/settings/CustomProviderForm.test.tsx
- frontend/src/components/ui/CopyButton.test.tsx
- frontend/src/components/ui/CopyButton.tsx
- frontend/src/i18n/vi/errors.ts
- frontend/src/types/provider.ts
- frontend/src/utils/provider-models.test.ts
- frontend/src/utils/provider-models.ts
- lib/backends/backend_assembly/assembler.py
- lib/config/registry.py
- lib/config/resolver.py
- lib/config/service.py
- lib/custom_provider/default_models.py
- lib/custom_provider/loader.py
- lib/db/repositories/custom_provider_repo.py
- lib/generation/task_failure_encoding.py
- lib/i18n/__init__.py
- lib/i18n/vi/__init__.py
- server/routers/providers.py
- server/services/tasks/generation_context.py
- tests/integration/lib/config/test_config_resolver.py
- tests/integration/lib/custom_provider/test_custom_provider_loader.py
- tests/integration/lib/generation/test_task_failure_capability.py
- tests/integration/server/services/tasks/test_generation_context.py
- tests/unit/lib/custom_provider/test_custom_provider_resolution.py
- tests/unit/lib/db/repositories/test_custom_provider_repo.py
- tests/unit/server/routers/test_providers_api.py
- tests/unit/server/routers/test_system_version_api.py

</details>



## Purpose and Scope
This page documents the provider registry, configuration services, layered resolution model, capability buckets, credentials management, the providers API router, and provider UI components in ArcReel. It governs how models and vendors are registered, configured, and resolved at runtime across global and project levels.

## Provider Registry and ProviderMeta
The `PROVIDER_REGISTRY` in `lib/config/registry.py` acts as the single source of truth for built-in AI providers and their models. Each provider is mapped to a `ProviderMeta` dataclass instance [lib/config/registry.py:35-200]().

- **`ModelInfo`**: Declares model display names, media types (`text`, `image`, `video`), capabilities (`ModelCapability`), default status, supported durations, and pricing [lib/config/registry.py:39-65]().
- **`ProviderMeta`**: Aggregates `ModelInfo` entries, defines `required_keys`, `optional_keys`, `secret_keys`, default base URLs, `credential_groups` (e.g. for Keling dual-key auth), and `default_concurrency` per worker lane (`image`, `video`, `audio`) [lib/config/registry.py:72-124]().

Title: "ProviderRegistryMapping"
```mermaid
graph TD
    subgraph "lib/config/registry.py"
        PR["PROVIDER_REGISTRY"] --> PM["ProviderMeta"]
        PM --> MI["ModelInfo"]
        MI --> MC["ModelCapability"]
    end
    subgraph "Capabilities"
        MC --> TGEN["text_generation"]
        MC --> TTI["text_to_image"]
        MC --> ITI["image_to_image"]
        MC --> TTS["text_to_speech"]
    end
```
*Sources: [lib/config/registry.py:28-140]()*

---

## ConfigService and Credentials Management
`ConfigService` (in `lib/config/service.py`) and `ProviderConfigRepository` manage system-wide settings and per-provider configuration persistence.

- **Status Determination**: `get_all_providers_status()` computes whether a provider is `ready`, `unconfigured`, or `error` by inspecting active credentials and configuration keys [lib/config/service.py:154-168]().
- **Credential Storage**: Managed via `CredentialRepository`, handling API keys, access/secret keys, and Vertex AI service account credentials paths [server/routers/providers.py:38-144]().

*Sources: [lib/config/service.py:117-168](), [server/routers/providers.py:38-144]()*

---

## ConfigResolver and Layered Model Resolution
`ConfigResolver` in `lib/config/resolver.py` implements a four-tier fallback priority model for media backends and capabilities, as established in ADR 0054 (`docs/adr/0054-media-model-capability-buckets.md`).

### Four-Tier Resolution Priority
1. **Project Bucket / Override**: Project-specific capability bucket or model override (e.g. `image_provider_t2i`, `video_provider_i2v`).
2. **Project Default**: Project-level default backend setting in `project.json`.
3. **Global Bucket**: Global setting for specific capability buckets (e.g. `default_image_backend_t2i`).
4. **Global Default / Auto-Resolution**: Global default backend setting, falling back to the first `ready` provider in `PROVIDER_REGISTRY`.

Title: "ConfigResolverLayeredModelResolution"
```mermaid
graph TD
    CR["ConfigResolver._resolve_layered_backend"] --> PB["Project Capability Bucket"]
    PB -- "Missing" --> PD["Project Default Backend"]
    PD -- "Missing" --> GB["Global Capability Bucket"]
    GB -- "Missing" --> GD["Global Default Backend"]
    GD -- "Missing" --> AR["Auto-Resolve First Ready Provider"]
```
*Sources: [lib/config/resolver.py:164-194](), [docs/adr/0054-media-model-capability-buckets.md:5-15]()*

*Sources: [lib/config/resolver.py:1-194](), [docs/adr/0054-media-model-capability-buckets.md:1-26]()*

---

## Providers API Router
The FastAPI router in `server/routers/providers.py` exposes provider management endpoints:
- `GET /providers`: Returns `ProvidersListResponse` containing summaries and model info with audio tracks and voice consistency [server/routers/providers.py:53-123]().
- `GET /providers/{id}/config`: Returns credential fields, masked values, and secret field groups [server/routers/providers.py:147-163]().
- `POST /providers/{id}/test-connection`: Verifies provider credentials and returns available models [server/routers/providers.py:165-190]().

*Sources: [server/routers/providers.py:53-190]()*

---

## Provider UI Sections and Client Utilities
The frontend features dedicated components for managing providers and inspecting model configurations:
- **`ProviderSection`**: Renders the sidebar navigation for preset and custom providers and manages active route selection via `wouter` search params [frontend/src/components/pages/ProviderSection.tsx:55-152]().
- **`ProviderDetail`**: Displays form editors for secret API keys, worker counts, and status badges (`ready`, `unconfigured`, `error`) [frontend/src/components/pages/ProviderDetail.tsx:51-191]().
- **`provider-models.ts`**: Provides helper functions like `lookupSupportedDurations`, `lookupCatalogVideoAudio`, and `lookupVideoAudioControl` to query model capabilities freshly on demand [frontend/src/utils/provider-models.ts:22-180]().

Title: "ProviderUIComponentFlow"
```mermaid
graph TD
    PS["ProviderSection.tsx"] --> PD["ProviderDetail.tsx"]
    PS --> CPS["CustomProviderSection.tsx"]
    PS --> UP["useProviderCatalog.ts"]
    UP --> API["API Client"]
    API --> RT["server/routers/providers.py"]
```
*Sources: [frontend/src/components/pages/ProviderSection.tsx:61-115](), [frontend/src/components/pages/ProviderDetail.tsx:74-191](), [frontend/src/utils/provider-models.ts:22-31]()*

*Sources: [frontend/src/components/pages/ProviderSection.tsx:1-253](), [frontend/src/components/pages/ProviderDetail.tsx:1-194](), [frontend/src/utils/provider-models.ts:1-180]()*

---

# Page: Custom Providers

# Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/pages/settings/CustomProviderDetail.tsx
- frontend/src/components/pages/settings/CustomProviderForm.tsx
- frontend/src/components/pages/settings/EndpointSelect.tsx
- frontend/src/components/pages/settings/customProviderHelpers.test.ts
- frontend/src/components/pages/settings/customProviderHelpers.ts
- frontend/src/stores/endpoint-catalog-store.test.ts
- frontend/src/stores/endpoint-catalog-store.ts
- frontend/src/types/custom-provider.ts
- lib/backends/backend_runtime.py
- lib/custom_provider/__init__.py
- lib/custom_provider/backends.py
- lib/custom_provider/builtin_definitions.py
- lib/custom_provider/capabilities.py
- lib/custom_provider/discovery.py
- lib/custom_provider/factory.py
- lib/db/models/custom_provider.py
- server/routers/custom_providers.py
- tests/unit/lib/backends/test_backend_runtime.py
- tests/unit/lib/custom_provider/test_builtin_endpoint_definitions.py
- tests/unit/lib/custom_provider/test_custom_provider_endpoints.py
- tests/unit/lib/custom_provider/test_discover_anthropic_path.py
- tests/unit/lib/custom_provider/test_model_discovery.py

</details>



## Purpose and Scope

This page covers the **Custom Provider** subsystem in ArcReel (`lib/custom_provider/` and related routers/UI components). The custom provider architecture enables ArcReel to integrate with any LLM, image, video, or audio generation service that implements OpenAI, Google, Anthropic, or ComfyUI-style API formats. It includes the provider factory, backend wrappers, model discovery services, capability override synthesis, credential storage, the `/api/v1/custom-providers` router, and the corresponding React frontend views (`CustomProviderForm` and `CustomProviderDetail`).

Sources: [server/routers/custom_providers.py:1-40](), [lib/custom_provider/factory.py:1-20]()

---

## System Overview and Onboarding Flow

Custom providers are managed via dedicated API endpoints and stored with an explicit identification prefix (`custom:{id}:{model_id}`) to distinguish them from builtin or preset providers during runtime resolution. The onboarding lifecycle involves model discovery against a remote base URL, validation of endpoints via the `ENDPOINT_REGISTRY`, and transactional persistence.

**Custom Provider Onboarding Flow**
```mermaid
sequenceDiagram
    participant UI as "CustomProviderForm.tsx"
    participant API as "server/routers/custom_providers.py"
    participant Discovery as "lib/custom_provider/discovery.py"
    participant DB as "CustomProviderRepository"

    UI->>API: "POST /api/v1/custom-providers/discover"
    API->>Discovery: "discover_models(discovery_format, base_url, api_key)"
    Discovery-->>API: "list[dict] (discovered models)"
    API-->>UI: "DiscoveredModel[]"
    
    Note over UI: "User configures models, prices, and capabilities"
    
    UI->>API: "POST /api/v1/custom-providers"
    API->>API: "_validate_endpoint(value)"
    API->>DB: "save_provider_with_models()"
    API-->>UI: "CustomProviderInfo"
```
Sources: [server/routers/custom_providers.py:54-58](), [lib/custom_provider/discovery.py:27-46](), [frontend/src/components/pages/settings/CustomProviderForm.tsx:1-50]()

---

## Database Schema and Credentials

Custom providers are persisted via SQLAlchemy ORM models separating provider-level connection parameters from model-specific routing and pricing attributes.

| Table Name | ORM Class | Key Fields | Description |
| :--- | :--- | :--- | :--- |
| `custom_provider` | `CustomProvider` | `id`, `display_name`, `discovery_format`, `base_url`, `api_key` | Stores provider connection details and encrypted credentials. |
| `custom_provider_model` | `CustomProviderModel` | `provider_id`, `model_id`, `endpoint`, `is_default`, `price_*`, `capability_overrides` | Stores model configurations, pricing structures, and sparse capability overrides. |

**Key Constraints & Validations:**
- `endpoint`: Must match an entry in the global `ENDPOINT_REGISTRY`. [server/routers/custom_providers.py:54-58]()
- `capability_overrides`: Restricted to the open allowlist (`last_frame`, `reference_audio_mode`, `max_reference_audio_count`) to prevent protocol mismatch. [server/routers/custom_providers.py:76-94]()

Sources: [lib/db/models/custom_provider.py:1-55](), [server/routers/custom_providers.py:71-94]()

---

## Endpoint Catalog and Backend Factory

The custom provider execution model relies on the `ENDPOINT_REGISTRY` located in `lib/custom_provider/endpoints.py`, which acts as the single source of truth for available endpoints across Python-native code, declarative definitions, and ComfyUI workflows.

**Backend Resolution and Factory Dispatch**
```mermaid
graph TD
    subgraph "lib/custom_provider/factory.py"
        FC["create_custom_backend"]
    end

    subgraph "lib/custom_provider/endpoints.py"
        REG["ENDPOINT_REGISTRY"]
        SPEC["EndpointSpec"]
    end

    subgraph "lib/custom_provider/capabilities.py"
        SYN["synthesize_video_capabilities_with_overrides"]
    end

    FC --> REG
    REG --> SPEC
    SPEC -- "build_backend()" --> BT["CustomTextBackend"]
    SPEC -- "build_backend()" --> BI["CustomImageBackend"]
    SPEC -- "build_backend()" --> BV["CustomVideoBackend"]
    BV --> SYN
```
Sources: [lib/custom_provider/factory.py:20-54](), [lib/custom_provider/endpoints.py:34-45](), [lib/custom_provider/capabilities.py:1-13]()

- `EndpointSpec`: Defines request methods, path templates, media types, and backend builders. [lib/custom_provider/endpoints.py:111-182]()
- `create_custom_backend`: Instantiates the appropriate backend and injects synthesized video capabilities when handling video models. [lib/custom_provider/factory.py:20-54]()

Sources: [lib/custom_provider/factory.py:20-54](), [lib/custom_provider/endpoints.py:111-182]()

---

## Model Discovery Services

Model discovery (`lib/custom_provider/discovery.py`) queries remote providers based on their declared `discovery_format` (`openai`, `google`, `anthropic`).

- `discover_models`: Routes discovery execution to protocol-specific helpers (`_discover_openai`, `_discover_google`, `_discover_anthropic`). [lib/custom_provider/discovery.py:27-46]()
- Security Guard: Outbound discovery requests for Anthropic-compatible or custom gateways utilize `artifact_http_client` to block local/cloud metadata IP ranges while permitting private networks for local deployments. [lib/custom_provider/discovery.py:87-111]()

Sources: [lib/custom_provider/discovery.py:27-127]()

---

## Frontend Management UI

The management UI is split into dedicated components in `frontend/src/components/pages/settings/`:

1. **`CustomProviderForm`**: Handles both creation and editing flows. It supports model discovery integration, duration parsing (`parseDurationInput`), and endpoint selection via `EndpointSelect`. [frontend/src/components/pages/settings/CustomProviderForm.tsx:1-186]()
2. **`CustomProviderDetail`**: Renders a read-only breakdown of provider configuration, model capabilities, global bucket references, and connectivity test triggers (`API.checkCustomConnectivityById`). [frontend/src/components/pages/settings/CustomProviderDetail.tsx:54-147]()
3. **`EndpointSelect`**: A popover dropdown component that derives available endpoints from `useEndpointCatalogStore`, sorting options by media type and filtering by protocol constraints. [frontend/src/components/pages/settings/EndpointSelect.tsx:59-114]()
4. **`customProviderHelpers.ts`**: Pure utility functions including `priceLabel`, `urlPreviewFor`, `toggleDefaultReducer`, and `mergeDiscoveredModels`. [frontend/src/components/pages/settings/customProviderHelpers.ts:1-170]()

Sources: [frontend/src/components/pages/settings/CustomProviderForm.tsx:1-186](), [frontend/src/components/pages/settings/CustomProviderDetail.tsx:54-147](), [frontend/src/components/pages/settings/EndpointSelect.tsx:59-114](), [frontend/src/components/pages/settings/customProviderHelpers.ts:1-170]()

---

# Page: Declarative Endpoint Definitions

# Declarative Endpoint Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0039-builtin-backend-construction-declarative-seam.md
- docs/adr/0067-custom-endpoint-declarative-definition.md
- docs/research/arcreel-vendor-integration-research.md
- docs/research/arcreel-video-api-protocol-research.md
- frontend/src/components/pages/settings/endpoints/ComfyuiBindingTable.tsx
- frontend/src/components/pages/settings/endpoints/ComfyuiEndpointDetail.test.tsx
- frontend/src/components/pages/settings/endpoints/ComfyuiEndpointDetail.tsx
- frontend/src/components/pages/settings/endpoints/EndpointImportDialog.test.tsx
- frontend/src/components/pages/settings/endpoints/EndpointImportDialog.tsx
- frontend/src/components/pages/settings/endpoints/EndpointTestSection.test.tsx
- frontend/src/components/pages/settings/endpoints/EndpointTestSection.tsx
- frontend/src/components/pages/settings/endpoints/comfyui-bindings.test.ts
- frontend/src/components/pages/settings/endpoints/comfyui-bindings.ts
- frontend/src/components/pages/settings/endpoints/comfyui-import.ts
- frontend/src/types/custom-endpoint.ts
- lib/custom_provider/comfyui/artifacts.py
- lib/custom_provider/comfyui/request_builder.py
- lib/custom_provider/endpoint_definition/__init__.py
- lib/custom_provider/endpoint_definition/jsonpath_subset.py
- lib/custom_provider/endpoint_definition/response_extractor.py
- lib/custom_provider/endpoint_definition/schema.json
- lib/custom_provider/endpoint_definition/validator.py
- lib/custom_provider/endpoint_test/__init__.py
- lib/custom_provider/endpoint_test/comfyui.py
- lib/custom_provider/endpoint_test/kinds.py
- lib/custom_provider/endpoint_test/modes.py
- lib/custom_provider/endpoint_test/preview.py
- lib/custom_provider/endpoint_test/trial_run.py
- lib/custom_provider/endpoints.py
- lib/db/repositories/custom_endpoint_repo.py
- lib/generation/task_failure.py
- lib/i18n/en/validation.py
- lib/i18n/vi/validation.py
- lib/i18n/zh/validation.py
- server/routers/endpoint_tests.py
- tests/factories.py
- tests/integration/lib/generation/test_generation_worker_capacity_table.py
- tests/integration/server/routers/test_model_candidates_api.py
- tests/integration/test_imports.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_video_backend.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_jsonpath.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_response_extractor.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py
- tests/unit/lib/custom_provider/test_endpoint_resolution.py
- tests/unit/lib/custom_provider/test_endpoint_test_modes.py
- tests/unit/lib/custom_provider/test_endpoint_test_trial_run.py
- tests/unit/server/routers/test_custom_endpoints_api.py
- tests/unit/server/routers/test_custom_providers_api.py
- tests/unit/server/routers/test_custom_providers_comfyui.py
- tests/unit/server/routers/test_endpoint_tests_api.py

</details>



## Purpose and Scope

This page documents ArcReel's declarative endpoint definition system (`lib/custom_provider/endpoint_definition/`) [lib/custom_provider/endpoint_test/trial_run.py]() and its supporting runtime infrastructure. The endpoint definition system enables integration with arbitrary third-party REST AI providers and ComfyUI workflows without writing custom Python backend code. It governs schema validation (`schema.json`), custom JSONPath extraction (`jsonpath_subset.py`, `response_extractor.py`), endpoint registration and prefix routing (`endpoints.py`, `endpoint_resolution.py`), live endpoint testing and trial-runs (`server/routers/endpoint_tests.py`, `trial_run.py`), and the frontend settings UI (`frontend/src/types/custom-endpoint.ts`).

---

## 1. Schema Architecture & Validation

Declarative endpoint definitions are governed by strict JSON schemas located in `lib/custom_provider/endpoint_definition/schema.json` [lib/custom_provider/endpoint_definition/__init__.py]() and validated by `lib/custom_provider/endpoint_definition/validator.py` [tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py()]. 

The validation engine verifies structural integrity, SemVer compliance for `min_app_version`, and capability-to-input coherency (e.g., ensuring a definition declaring `text_to_video: true` matches its required input specifications) [tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py()].

```
+-------------------------------------------------------------+
              "Declarative Endpoint Definition Pipeline"
+-------------------------------------------------------------+

  [Raw Definition JSON] 
         │
         ▼
  validate_definition() [lib/custom_provider/endpoint_definition/validator.py]
         ├── Structural & SemVer Check [schema.json]
         ├── Input Mapping Verification
         └── Capability Coherency Check [test_endpoint_definition_validator.py]
         │
         ├──► [Valid]   ──► Registry / DB Storage [custom_endpoint_repo.py]
         └──► [Invalid] ──► DefinitionDiagnostics [errors & warnings]
```

**Sources:** `lib/custom_provider/endpoint_definition/validator.py`, `tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py`, `frontend/src/types/custom-endpoint.ts`

---

## 2. Response Extractor and JSONPath Subset

To parse asynchronous polling responses, task IDs, error messages, and video/image artifact URLs from arbitrary provider response payloads, ArcReel implements a specialized JSONPath subset (`lib/custom_provider/endpoint_definition/jsonpath_subset.py`) and a response extraction engine (`lib/custom_provider/endpoint_definition/response_extractor.py`).

### Extraction Capabilities

* **Path Priority Arrays**: Fallback extraction chains allowing multiple JSONPath queries.
* **JSON-in-String Decoding (`json_decode`)**: Automatically parses stringified JSON payloads embedded within response fields before applying downstream path extractions.
* **Conditional Filters (`?@...`)**: Filters arrays based on property conditions during extraction [tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py()].

```
+-----------------------------------------------------------------------------+
                       "Response Extraction Data Flow"
+-----------------------------------------------------------------------------+

  [Provider Response Body]
         │
         ▼
  parse_response_body() [server/routers/endpoint_tests.py]
         │
         ▼
  extract_field() [lib/custom_provider/endpoint_definition/response_extractor.py]
         ├── Match JSONPath [jsonpath_subset.py]
         ├── Decode JSON-in-string if "json_decode: true"
         └── Return Scalar / Array / URL
```

**Sources:** `lib/custom_provider/endpoint_definition/jsonpath_subset.py`, `lib/custom_provider/endpoint_definition/response_extractor.py`, `tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py`

---

## 3. Builtin Endpoint Definitions and Endpoint Resolution

ArcReel manages endpoints through a unified registry (`ENDPOINT_REGISTRY`) defined in `lib/custom_provider/endpoints.py` [lib/custom_provider/endpoints.py()]. Endpoints are categorized into two execution paradigms:
1. **Python Backends**: Hardcoded protocol implementations (e.g., OpenAI, Kling, Gemini) [lib/custom_provider/endpoints.py()].
2. **Declarative Definitions**: JSON-driven specs loaded from `builtin_endpoints/*.json` or stored in the database (`custom_endpoint` table) [lib/custom_provider/endpoints.py()].

### Resolution and Prefix Routing

The endpoint resolution system (`lib/custom_provider/endpoint_resolution.py`) routes endpoint identifiers based on their prefix:
* Builtin endpoints use descriptive protocol keys (e.g., `openai-chat`) [lib/custom_provider/endpoints.py()].
* Database-backed custom endpoints use the `ce-{id}` prefix (e.g., `ce-7`), projecting database records into standard `EndpointSpec` instances [tests/unit/lib/custom_provider/test_endpoint_resolution.py()].

```
+-----------------------------------------------------------------------------+
                  "Endpoint Resolution & Dispatch Architecture"
+-----------------------------------------------------------------------------+

  [Endpoint Key / ID]
         │
         ├──► Starts with "ce-" ──► CustomEndpointRepository [lib/db/repositories/custom_endpoint_repo.py]
         │                            │
         │                            ▼
         │                        endpoint_spec_from_row() [lib/custom_provider/endpoint_resolution.py]
         │                            │
         │                            ▼
         │                        [EndpointSpec (custom)]
         │
         └──► Standard Key      ──► ENDPOINT_REGISTRY [lib/custom_provider/endpoints.py]
                                      │
                                      ▼
                                  [EndpointSpec (builtin)]
```

**Sources:** `lib/custom_provider/endpoints.py`, `lib/custom_provider/endpoint_resolution.py`, `tests/unit/lib/custom_provider/test_endpoint_resolution.py`

---

## 4. Endpoint Testing, Trial-Runs, and Preview

The server provides diagnostic APIs in `server/routers/endpoint_tests.py` that enable users to preview rendered HTTP requests, validate responses, and execute live trial runs without linking to a project [server/routers/endpoint_tests.py()].

### Trial-Run Lifecycle

Trial runs are managed by `TrialRunManager` (`lib/custom_provider/endpoint_test/trial_run.py`) [tests/unit/server/routers/test_endpoint_tests_api.py()]. They capture individual execution stages (`submit`, `poll`, `result`), record API ledger transactions, and track task failures using ArcReel's standardized encoding framework (`lib/generation/task_failure.py`) [server/routers/endpoint_tests.py()].

```
+-----------------------------------------------------------------------------+
                   "Trial-Run Manager & Execution Pipeline"
+-----------------------------------------------------------------------------+

  [Client Test Request] 
         │
         ▼
  POST /api/v1/custom-endpoints/trial-run [server/routers/endpoint_tests.py]
         │
         ▼
  TrialRunManager.execute() [lib/custom_provider/endpoint_test/trial_run.py]
         ├── Stage 1: Submit Request ──► Extract task_id
         ├── Stage 2: Poll Status    ──► Check completion / progress
         └── Stage 3: Fetch Artifact ──► Download media binary
         │
         ▼
  [TrialRunResponse] ──► Status, Extractions, Artifact URL, Error Codes
```

**Sources:** `server/routers/endpoint_tests.py`, `lib/custom_provider/endpoint_test/trial_run.py`, `tests/unit/server/routers/test_endpoint_tests_api.py`

---

## 5. Endpoints Settings UI, ComfyUI Bindings, and Import/Export

The frontend delivers a comprehensive settings interface for managing declarative and ComfyUI endpoints (`frontend/src/components/pages/settings/endpoints/`). 

### Key Frontend Components

* **Types (`frontend/src/types/custom-endpoint.ts`)**: Defines TypeScript interfaces for `EndpointDefinition`, `ComfyuiEndpointDefinition`, authentication headers, input mappings, and capability matrices [frontend/src/types/custom-endpoint.ts()].
* **ComfyUI Bindings (`ComfyuiBindingTable.tsx`, `comfyui-bindings.ts`)**: Maps semantic video generation keys (`prompt`, `negative_prompt`, `start_image`, `end_image`, `reference_images`, `width`, `height`, `frames`, `fps`, `seed`, `output`) to underlying ComfyUI workflow nodes and inputs [frontend/src/types/custom-endpoint.ts()].
* **Import/Export (`EndpointImportDialog.tsx`)**: Supports zero-envelope JSON file import and export, preserving raw definition structures.

| Component / Module | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| **Endpoint Types** | `frontend/src/types/custom-endpoint.ts` | TypeScript interfaces for declarative and ComfyUI schemas. |
| **ComfyUI Inspector** | `frontend/src/components/pages/settings/endpoints/ComfyuiEndpointDetail.tsx` | Node binding table and capability derivation. |
| **Test Section** | `frontend/src/components/pages/settings/endpoints/EndpointTestSection.tsx` | Interactive request preview and trial-run execution UI. |
| **Import Dialog** | `frontend/src/components/pages/settings/endpoints/EndpointImportDialog.tsx` | JSON file import with validation feedback. |

**Sources:** `frontend/src/types/custom-endpoint.ts`, `frontend/src/components/pages/settings/endpoints/ComfyuiEndpointDetail.tsx`, `frontend/src/components/pages/settings/endpoints/EndpointTestSection.tsx`, `frontend/src/components/pages/settings/endpoints/EndpointImportDialog.tsx`

---

# Page: ComfyUI Workflow Integration

# ComfyUI Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/pages/settings/endpoints/ComfyuiEndpointTestSection.test.tsx
- frontend/src/components/pages/settings/endpoints/ComfyuiEndpointTestSection.tsx
- lib/custom_provider/comfyui/artifacts.py
- lib/custom_provider/comfyui/graph.py
- lib/custom_provider/comfyui/inference.py
- lib/custom_provider/comfyui/inference_rules.image.json
- lib/custom_provider/comfyui/inference_rules.py
- lib/custom_provider/comfyui/inference_rules.schema.json
- lib/custom_provider/comfyui/inference_rules.video.json
- lib/custom_provider/comfyui/request_builder.py
- lib/custom_provider/endpoints.py
- lib/generation/task_failure.py
- tests/factories.py
- tests/integration/lib/generation/test_generation_worker_capacity_table.py
- tests/integration/server/routers/test_model_candidates_api.py
- tests/integration/test_imports.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_inference.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_rematch.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py
- tests/unit/lib/custom_provider/comfyui/test_comfyui_video_backend.py
- tests/unit/lib/custom_provider/test_endpoint_resolution.py
- tests/unit/server/routers/test_custom_endpoints_api.py
- tests/unit/server/routers/test_custom_providers_api.py
- tests/unit/server/routers/test_custom_providers_comfyui.py
- website/docs/guide/comfyui.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/comfyui.md

</details>



## Purpose and Scope

This page covers the technical implementation of ComfyUI workflow integration housed in `lib/custom_provider/comfyui/` and its associated frontend components. ArcReel allows custom ComfyUI API-format JSON workflows to be bound directly as image or video generation endpoints [website/docs/guide/comfyui.md:10](). This subsystem manages graph parsing, automatic node binding inference, request parameter mapping (dimensions, frames, fps, seeds, and image slot adjustments), artifact retrieval and container validation, and the execution/testing frontend interface.

Sources: [lib/custom_provider/endpoints.py:53-65](), [website/docs/guide/comfyui.md:1-12]()

---

## 1. Architecture and Data Flow

ArcReel interacts with ComfyUI instances purely over HTTP REST APIs (`POST /prompt`, `GET /history/{prompt_id}`, `POST /upload/image`, `GET /system_stats`, and `POST /interrupt`), eliminating the need for a shared filesystem [website/docs/guide/comfyui.md:22](). 

The following diagram bridges the natural language concepts of workflow configuration to the underlying Python code entities:

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Workflow Import"] --> B["Node Binding Inference"]
    B --> C["Request Building & Asset Upload"]
    C --> D["Task Execution & Polling"]
    D --> E["Artifact Retrieval & Container Sniffing"]
  end

  subgraph "Code Entity Space"
    A --> F["endpoint_spec_from_row() / load_builtin_definitions()"]
    B --> G["infer_bindings() / lib/custom_provider/comfyui/inference.py"]
    C --> H["build_workflow() / lib/custom_provider/comfyui/request_builder.py"]
    D --> I["ComfyuiVideoBackend.generate() / ComfyuiImageBackend"]
    E --> J["output_artifacts() & container_matches() / lib/custom_provider/comfyui/artifacts.py"]
  end
```
Sources: [lib/custom_provider/comfyui/artifacts.py:1-128](), [website/docs/guide/comfyui.md:22-38]()

---

## 2. Graph Parsing and Node Binding Inference Rules

ComfyUI exports its graphs in two distinct formats. ArcReel explicitly rejects canvas archives (which contain `nodes` and `links` arrays without `class_type`) and requires **API-format JSON exports** keyed by node ID [website/docs/guide/comfyui.md:34-38]().

### Inference Mechanism
Because ComfyUI lacks a rigid parameter schema, ArcReel uses an inference rule engine (`lib/custom_provider/comfyui/inference.py`) combining:
1. **Node Class and Input Name Matching**: Heuristics defined in `inference_rules.video.json` and `inference_rules.image.json`.
2. **Title Conventions**: Nodes prefixed or containing `ARCREEL:<semantic_key>` (case-insensitive) outrank all structural guesses [website/docs/guide/comfyui.md:70-71]().
3. **External Node Families**: Recognition of standard wrapper nodes such as `ComfyUIDeployExternal` (ComfyUI-Deploy), `CPackInput` (comfy-pack), and `ServingInput` (ComfyUI-Serving-Toolkit) [website/docs/guide/comfyui.md:72-78]().

The inference engine generates scored candidates. High-scoring matches are automatically selected, ties are left for user confirmation, and unmapped capabilities are marked as unsupported to prevent invalid graph injection [website/docs/guide/comfyui.md:51-52]().

Sources: [lib/custom_provider/endpoints.py:53-62](), [website/docs/guide/comfyui.md:34-82]()

---

## 3. Request Builder and Parameter Normalization

The request builder (`lib/custom_provider/comfyui/request_builder.py`) transforms incoming generation parameters into a valid ComfyUI prompt payload without mutating the underlying template definition [tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py:33-42]().

### Dimension and Resolution Alignment
* **Fixed Size Behavior**: Dimensions are rewritten only when **both** width and height are bound. If only one side is bound, scaling is disabled because derived values cannot be applied symmetrically [website/docs/guide/comfyui.md:86-88]().
* **Alignment Steps**: Derived dimensions from aspect ratios and resolution tiers (`480p`, `720p`, `1080p`, `4K`, or image tiers `512px`, `1K`, `2K`, `4K`) are rounded down to alignment step boundaries [website/docs/guide/comfyui.md:60](), [website/docs/guide/comfyui.md:92]().

### Frame Count and Duration
* Video lengths are converted from seconds using the bound frame rate and aligned to the formula `step × n + 1` [website/docs/guide/comfyui.md:61]().
* If `frames` is unbound, duration is fixed by the workflow [website/docs/guide/comfyui.md:97-98]().

### Seed Policies
Each seed binding supports three policies:
* **Unbound**: ArcReel leaves the workflow's literal seed untouched [website/docs/guide/comfyui.md:110]().
* **`random`**: Injects either the requested task seed or generates a new pseudo-random integer (bounded by `SEED_UPPER_BOUND`), synchronizing all `random` nodes within the same graph [tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py:4-16](), [website/docs/guide/comfyui.md:111]().
* **`keep`**: Preserves the workflow's literal seed verbatim [website/docs/guide/comfyui.md:112]().

### Missing Asset Handling
When optional image assets (start frame, end frame, reference images) are omitted in a request:
* Unused `LoadImage` nodes and their dependent upstream branches are pruned [website/docs/guide/comfyui.md:120-121]().
* If structural pruning breaks downstream output paths, execution fails safely with `comfyui_image_drop_unsupported` [tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py:10](), [website/docs/guide/comfyui.md:122-123]().

Sources: [lib/custom_provider/comfyui/request_builder.py:1-25](), [tests/unit/lib/custom_provider/comfyui/test_comfyui_request_builder.py:1-120](), [website/docs/guide/comfyui.md:84-124]()

---

## 4. Artifacts Retrieval and Validation

Once execution completes, `lib/custom_provider/comfyui/artifacts.py` evaluates the ComfyUI history entry to extract outputs from designated output nodes and verify media integrity [lib/custom_provider/comfyui/artifacts.py:1-13]().

```mermaid
graph TD
  A["ComfyUI History Entry"] --> B["Inspect status.messages (Check for execution_error / interrupted)"]
  B --> C{"Terminal Success?"}
  C -- "Error / Interrupted" --> D["Raise ComfyuiError with Failure Code"]
  C -- "Success" --> E["Locate Output Nodes from bindings.output"]
  E --> F["Extract files from images, gifs, audio matching type=output"]
  F --> G["Filter by ARTIFACT_SUFFIXES_BY_MEDIA_TYPE"]
  G --> H["Download payload & verify container_matches() via file header"]
  H --> I["Commit artifact to project path"]
```
Sources: [lib/custom_provider/comfyui/artifacts.py:60-128](), [tests/unit/lib/custom_provider/comfyui/test_comfyui_video_backend.py:1-40]()

### Extension and Container White-listing
* **Video Media Type**: Permitted extensions include `.mp4`, `.mov`, `.m4v`. Container validation verifies the file header matches ISO BMFF (`video/mp4`) via `sniff_container()` [lib/custom_provider/comfyui/artifacts.py:36-46](), [lib/custom_provider/comfyui/artifacts.py:117-127](). `.webm` outputs are rejected due to container mismatches [website/docs/guide/comfyui.md:148]().
* **Image Media Type**: Permitted extensions include `.png`, `.jpg`, `.jpeg`, `.webp` (animated formats like `.gif` or `.apng` are excluded to prevent misinterpreting video-combine nodes as single images) [lib/custom_provider/comfyui/artifacts.py:36-40]().

Sources: [lib/custom_provider/comfyui/artifacts.py:1-128](), [website/docs/guide/comfyui.md:147-149]()

---

## 5. Frontend Integration: Endpoint Detail, Binding Table, and Import Flow

The frontend provides management views for configuring custom ComfyUI endpoints:
* **Import Flow**: Users upload an API-format JSON workflow, assign a display name, select the media type (`image` or `video`), and inspect detected bindings [website/docs/guide/comfyui.md:39-46]().
* **Binding Table UI**: Displays mapping rows for prompt inputs, dimension nodes, frame rates, and artifact output targets [website/docs/guide/comfyui.md:53-65]().
* **Re-import Rematching**: When updating an existing endpoint via re-import, the system attempts to rematch previous node IDs and prompts users to manually verify items flagged for confirmation [website/docs/guide/comfyui.md:47]().

Sources: [website/docs/guide/comfyui.md:33-82]()

---

## 6. Endpoint Test Section and Connectivity Check

Endpoint verification is handled through dedicated test sections (`ComfyuiEndpointTestSection.tsx`) and backend service probes [tests/unit/server/routers/test_custom_providers_comfyui.py:141-164]().

* **Connectivity Check**: When saving a `comfyui` provider, a test probe sends a bare Bearer token (or no credentials if blank) to `GET /system_stats` and reports the remote version [website/docs/guide/comfyui.md:28-29]().
* **Preview Request**: Renders the exact JSON payload, headers, and parameter conversions scheduled for `/prompt` without triggering generation [website/docs/guide/comfyui.md:135]().
* **Test Connection**: Uploads test assets to ComfyUI (`POST /upload/image`), submits a trial generation task, polls execution progress, and downloads the output [website/docs/guide/comfyui.md:136]().
* **Cancellation Semantics**: Cancellation requests trigger remote interruption via `/interrupt` or queue cleanup, ensuring rogue GPU jobs are halted safely [website/docs/guide/comfyui.md:138]().

Sources: [tests/unit/server/routers/test_custom_providers_comfyui.py:1-164](), [website/docs/guide/comfyui.md:25-32](), [website/docs/guide/comfyui.md:132-139]()

---

# Page: Endpoint Market

# Endpoint Market

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/pages/settings/endpoints/EndpointDetail.tsx
- frontend/src/components/pages/settings/endpoints/EndpointsSection.test.tsx
- frontend/src/components/pages/settings/endpoints/EndpointsSection.tsx
- frontend/src/components/pages/settings/endpoints/endpoint-definition-draft.test.ts
- frontend/src/components/pages/settings/endpoints/endpoint-definition-draft.ts
- frontend/src/components/pages/settings/endpoints/export-endpoint-definition.ts
- frontend/src/components/pages/settings/market/MarketEntryCard.test.tsx
- frontend/src/components/pages/settings/market/MarketEntryCard.tsx
- frontend/src/components/pages/settings/market/MarketInstallDialog.test.tsx
- frontend/src/components/pages/settings/market/MarketInstallDialog.tsx
- frontend/src/components/pages/settings/market/MarketSection.test.tsx
- frontend/src/types/market.ts
- lib/market/__init__.py
- lib/market/address.py
- lib/market/entries.py
- lib/market/entry.py
- lib/market/generate.py
- lib/market/installations.py
- lib/market/issues.py
- lib/market/source.py
- lib/market/sources.py
- server/routers/_market_installations.py
- server/routers/market.py
- tests/integration/server/routers/test_market_installations_api.py
- tests/unit/lib/market/test_market_entries.py
- tests/unit/lib/market/test_market_generate.py
- tests/unit/lib/market/test_market_installations.py
- tests/unit/lib/market/test_market_source_check.py

</details>



The Endpoint Market subsystem provides a decentralized discovery, validation, and installation pipeline for custom endpoint definitions (declarative REST APIs and ComfyUI workflows) within ArcReel. It allows users to browse external or local market sources, verify definition safety and application version compatibility, install endpoints with digest pinning, track updates, and manage custom endpoint lifecycles through both a backend domain package (`lib/market/`) and a frontend settings UI (`frontend/src/components/pages/settings/market/`).

---

## 1. Market Domain Core (`lib/market/`)

The core business logic resides in `lib/market/`, managing source addresses, index projection, entry discovery, and strict conformance rules.

- **Address & Identity (`lib/market/address.py`)**: Resolves and normalizes source URLs, extracting canonical keys for deduplication and handling GitHub repository shorthand or direct index JSON endpoints.
- **Index Generation (`lib/market/generate.py`)**: Projects local source directory structures (`endpoints/<slug>/definition.json` and optional `icon.*`) into a structured index document (`arcreel-market.json`) [lib/market/generate.py:1-24](). Functions like `build_index` and `write_index` enforce directory conventions and catch format errors via `GenerateError` [lib/market/generate.py:37-87]().
- **Issue Checks (`lib/market/issues.py`, `tests/unit/lib/market/test_market_source_check.py`)**: The `check_source` validation engine evaluates index documents against strict rules: index readability, schema versions, duplicate or mismatched slugs, banned symlinks, and valid icon assets (`.png`, `.webp`, `.svg`) [tests/unit/lib/market/test_market_source_check.py:113-182]().

### Diagram: Market Domain Core Entity Mapping

```mermaid
graph TD
    MarketSourceDirectory["Market Source Directory on Disk"] -->|lib/market/generate.py:build_index| IndexGeneration["generate.build_index()"]
    IndexGeneration -->|lib/market/index.py| MarketIndex["MarketIndex & MarketIndexEntry"]
    MarketIndex -->|lib/market/check_source| SourceValidation["lib/market/check_source()"]
    SourceValidation -->|lib/market/issues.py| MarketIssue["MarketIssue / MarketIssueCode"]
    AddressInput["Source URL / Address"] -->|lib/market/address.py| CanonicalKey["source_identity() & canonical_key"]

    subgraph "Code Entity Space"
        IndexGeneration
        MarketIndex
        SourceValidation
        MarketIssue
        CanonicalKey
    end
```
Sources: [lib/market/generate.py:1-87](), [tests/unit/lib/market/test_market_source_check.py:113-182]()

---

## 2. Market and Installation Routers

The FastAPI backend exposes market management, source synchronization, entry browsing, and installation state mapping through `server/routers/market.py` and `server/routers/_market_installations.py`.

- **Market Router (`server/routers/market.py`)**: Manages CRUD operations for `MarketSource` records, background or on-demand index fetching via `MarketSourceService`, and read-only access to cached entries, definitions, and icons [server/routers/market.py:1-167]().
- **Installation Status Mapper (`server/routers/_market_installations.py`)**: Projects SQLAlchemy `MarketInstallation` and `CustomEndpoint` records into `EntryInstallationResponse` and `EndpointInstallationResponse` DTOs [server/routers/_market_installations.py:21-43](). It computes states (`current`, `update_available`, `unavailable`) and modification flags by comparing installed digests against live index entries [server/routers/_market_installations.py:44-86]().

### Diagram: API Router and Installation Mapping Flow

```mermaid
graph TD
    ClientRequest["HTTP Request (/market/*)"] --> MarketRouter["server/routers/market.py:router"]
    MarketRouter --> MarketService["lib/market/entries.py:MarketEntryService"]
    MarketRouter --> InstMapping["server/routers/_market_installations.py:entry_installations()"]
    InstMapping --> DB[(lib/db/models/market_installation.py:MarketInstallation)]
    InstMapping --> EndpointsDB[(lib/db/models/custom_endpoint.py:CustomEndpoint)]
    InstMapping --> StatusChecker["lib/market/installations.py:installation_status()"]

    subgraph "Code Entity Space"
        MarketRouter
        MarketService
        InstMapping
        DB
        EndpointsDB
        StatusChecker
    end
```
Sources: [server/routers/market.py:1-210](), [server/routers/_market_installations.py:1-86]()

---

## 3. Installation, Update, and Uninstall Lifecycle

The installation transaction binds a market entry to a local `CustomEndpoint` record while maintaining provenance via `MarketInstallation`.

- **Install Flow**: Initiated via `POST /market/sources/{source_id}/entries/{slug}/install`. The server fetches the remote definition, recalculates its `definition_digest`, and verifies version constraints and validation rules [tests/integration/server/routers/test_market_installations_api.py:86-121](). If an `overwrite_endpoint_id` is supplied or an update is requested, it performs an in-place update of the existing custom endpoint [tests/integration/server/routers/test_market_installations_api.py:29-34]().
- **Rejection Guards**: Installations failing schema validation, signature/digest mismatches, or `min_app_version` requirements are aborted immediately, leaving no dangling endpoints or records [tests/integration/server/routers/test_market_installations_api.py:123-148]().
- **Cascade Uninstall**: Deleting the underlying `CustomEndpoint` via `DELETE /custom-endpoints/{id}` automatically cascades and removes the associated `MarketInstallation` row [tests/integration/server/routers/test_market_installations_api.py:117-120]().

Sources: [tests/integration/server/routers/test_market_installations_api.py:1-148]()

---

## 4. Market Frontend UI

The frontend provides management interfaces within the settings panel (`frontend/src/components/pages/settings/`).

- **Endpoints Section (`frontend/src/components/pages/settings/endpoints/EndpointsSection.tsx`)**: Groups endpoints by origin (Mine, Builtin Python, Builtin Declarative) and integrates market discovery catalogs [frontend/src/components/pages/settings/endpoints/EndpointsSection.tsx:167-182]().
- **Endpoint Detail (`frontend/src/components/pages/settings/endpoints/EndpointDetail.tsx`)**: Displays endpoint configuration, validation diagnostics, and market installation badges (`MarketInstallBadges`) [frontend/src/components/pages/settings/endpoints/EndpointDetail.tsx:24-133]().
- **Market Install Dialog (`frontend/src/components/pages/settings/market/MarketInstallDialog.tsx`)**: Renders a pre-installation preview dialog. It fetches remote definitions, displays trust warnings, inspects variable hints (`base_url`, suggested models), and offers direct transition to custom provider creation upon success [frontend/src/components/pages/settings/market/MarketInstallDialog.test.tsx:124-140]().

Sources: [frontend/src/components/pages/settings/endpoints/EndpointsSection.tsx:1-182](), [frontend/src/components/pages/settings/endpoints/EndpointDetail.tsx:1-133](), [frontend/src/components/pages/settings/market/MarketInstallDialog.tsx:1-172](), [frontend/src/components/pages/settings/market/MarketInstallDialog.test.tsx:1-140]()

---

## 5. CI Index Publish and Validate Workflows

Market source publishers rely on automated validation workflows powered by `lib/market/generate.py` and `lib/market/issues.py`.
- **Integrity Checks**: Before publishing an index, maintainers run source validations that execute `check_source()`. Any missing definition files, invalid JSON structures, root symlink violations, or ambiguous icon formats trigger `MarketIssue` error codes [tests/unit/lib/market/test_market_source_check.py:113-182]().
- **Schema Version Compliance**: Indexes must declare a compatible `schema_version`. Higher major versions or malformed indices are rejected by both the CI validator and the backend ingestion service [tests/unit/lib/market/test_market_source_check.py:157-167]().

Sources: [lib/market/generate.py:37-87](), [tests/unit/lib/market/test_market_source_check.py:113-182]()

---

# Page: System Configuration UI

# System Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/agent/AgentLanguageRuleSection.tsx
- frontend/src/components/assets/AddToLibraryButton.test.tsx
- frontend/src/components/assets/AssetCard.test.tsx
- frontend/src/components/assets/AssetFormModal.test.tsx
- frontend/src/components/assets/AssetPickerModal.test.tsx
- frontend/src/components/canvas/timeline/DialogueListEditor.test.tsx
- frontend/src/components/canvas/timeline/DialogueListEditor.tsx
- frontend/src/components/pages/AgentConfigTab.test.tsx
- frontend/src/components/pages/AgentConfigTab.tsx
- frontend/src/components/pages/AssetLibraryPage.test.tsx
- frontend/src/components/pages/SystemConfigPage.test.tsx
- frontend/src/components/pages/SystemConfigPage.tsx
- frontend/src/components/pages/settings/AboutSection.test.tsx
- frontend/src/components/pages/settings/AboutSection.tsx
- frontend/src/components/pages/settings/PromptTemplateList.test.tsx
- frontend/src/components/pages/settings/PromptTemplateList.tsx
- frontend/src/components/shared/PresentationPlayer.test.tsx
- frontend/src/components/ui/AutoTextarea.tsx
- frontend/src/components/ui/CompactInput.tsx
- frontend/src/components/ui/ProviderModelSelect.test.tsx
- frontend/src/components/ui/ProviderModelSelect.tsx
- frontend/src/hooks/useAutoResizeTextarea.ts
- frontend/src/stores/config-status-store.test.ts
- frontend/src/stores/config-status-store.ts
- frontend/src/types/system.ts
- lib/prompts/prompt_templates/__init__.py
- server/routers/system_config.py

</details>



The System Configuration UI provides a centralized interface for managing global settings, AI provider credentials, model selection, prompt templates, endpoints, market extensions, usage monitoring, and system version control. It bridges the frontend React application with the backend `ConfigService` and `PROVIDER_REGISTRY` to ensure the AI pipeline is correctly initialized.

## Overview and Scope

The `SystemConfigPage` serves as the primary administrative hub for the ArcReel platform ("Control Booth"). It is organized into three functional groups containing nine distinct management sections:
1.  **Configuration Group:**
    *   **Providers (供应商):** Credential management for preset and custom image, video, and text backends [frontend/src/components/pages/SystemConfigPage.tsx:75-85]().
    *   **Agent (智能体):** Configuration for the Anthropic/Claude SDK, credentials directory, memory cabinet, and session lifecycle parameters [frontend/src/components/pages/SystemConfigPage.tsx:75-85](), [frontend/src/components/pages/AgentConfigTab.tsx:170-172]().
    *   **Endpoints (端点):** Declarative endpoint definitions and custom bindings [frontend/src/components/pages/SystemConfigPage.tsx:75-85]().
    *   **Market (市场):** Extension market sources and installations [frontend/src/components/pages/SystemConfigPage.tsx:75-85]().
    *   **Media Selection (模型选择):** Global default model routing and task-type bucket configuration [frontend/src/components/pages/SystemConfigPage.tsx:75-85]().
2.  **Access Group:**
    *   **Usage (用量统计):** Real-time cost tracking, API call history, and records [frontend/src/components/pages/SystemConfigPage.tsx:87-92]().
    *   **API Keys (API 令牌):** Management of internal ArcReel API keys (`arc-` prefix) for external integrations [frontend/src/components/pages/SystemConfigPage.tsx:87-92]().
3.  **System Group:**
    *   **Prompt Templates (提示词模版):** Pipeline prompt template inspection, staging, and filtering [frontend/src/components/pages/SystemConfigPage.tsx:94-99]().
    *   **About (关于):** Version tracking, diagnostics export, and update checks against GitHub releases [frontend/src/components/pages/SystemConfigPage.tsx:94-99](), [frontend/src/components/pages/settings/AboutSection.tsx:39-72]().

Sources: [frontend/src/components/pages/SystemConfigPage.tsx:43-100](), [frontend/src/components/pages/AgentConfigTab.tsx:170-172]()

---

## Architecture and Data Flow

The configuration system follows a request-response pattern for partial updates, while utilizing a specialized Zustand store (`ConfigStatusStore`) to track system completeness across the application.

### Configuration Update Flow

The following sequence diagram illustrates how a user interaction in the UI propagates through the FastAPI router to persist in the database and synchronize with the operating system environment.

**System Configuration Update Sequence**
```mermaid
sequenceDiagram
    participant U as "User"
    participant UI as "SystemConfigPage (React)"
    participant API as "FastAPI Router (system_config.py)"
    participant SVC as "ConfigService (lib/config/service.py)"
    participant DB as "SQLAlchemy (AsyncSession)"
    participant ENV as "OS Environment"

    U->>UI: "Modify Agent or System Settings"
    UI->>UI: "buildPatch(draft, saved)"
    UI->>API: "PATCH /api/v1/system/config"
    API->>API: "validate_backend_value()"
    API->>SVC: "set_setting(key, value)"
    SVC->>DB: "UPDATE config SET value = ..."
    API->>SVC: "sync_anthropic_env(all_settings)"
    SVC->>ENV: "os.environ['ANTHROPIC_API_KEY'] = value"
    API-->>UI: "200 OK (GetSystemConfigResponse)"
    UI->>UI: "fetchConfigStatus()"
```
Sources: [frontend/src/components/pages/AgentConfigTab.tsx:103-121](), [server/routers/system_config.py:179-225](), [server/routers/_validators.py:10-46](), [lib/config/service.py:172-177]()

### Code Entity Mapping: UI Sections to Backend Modules

| UI Section | Frontend Component | Backend Router / Service |
| :--- | :--- | :--- |
| **Providers** | `ProviderSection` | `server/routers/providers.py` / `ConfigService` [frontend/src/components/pages/SystemConfigPage.tsx:79]() |
| **Agent** | `AgentConfigTab` | `server/routers/system_config.py` / `lib/agent_runtime` [frontend/src/components/pages/AgentConfigTab.tsx:170-190]() |
| **Endpoints** | `EndpointsSection` | `server/routers/endpoints.py` [frontend/src/components/pages/SystemConfigPage.tsx:81]() |
| **Market** | `MarketSection` | `server/routers/market.py` [frontend/src/components/pages/SystemConfigPage.tsx:82]() |
| **Media Selection** | `MediaModelSection` | `server/routers/system_config.py` (`_enumerate_candidates`) [frontend/src/components/pages/SystemConfigPage.tsx:83](), [server/routers/system_config.py:176-199]() |
| **Usage** | `UsageRecordsSection` | `server/routers/usage.py` [frontend/src/components/pages/SystemConfigPage.tsx:89]() |
| **API Keys** | `ApiKeysTab` | `server/routers/api_keys.py` [frontend/src/components/pages/SystemConfigPage.tsx:90]() |
| **Prompt Templates** | `PromptTemplatesSection` | `server/routers/prompt_templates.py` [frontend/src/components/pages/SystemConfigPage.tsx:96]() |
| **About** | `AboutSection` | `server/routers/system_config.py` (`_get_latest_release`) [frontend/src/components/pages/settings/AboutSection.tsx:56-72](), [server/routers/system_config.py:127-164]() |

Sources: [frontend/src/components/pages/SystemConfigPage.tsx:75-99](), [server/routers/system_config.py:127-199]()

---

## Detailed Section Breakdown

### 1. Agent Configuration (`AgentConfigTab`)
The agent tab coordinates credentials for Claude/Anthropic models, runtime tuning parameters, agent language rules, and user memory cabinets [frontend/src/components/pages/AgentConfigTab.tsx:170-192]().
*   **Runtime Tuning**: Manages `agent_session_cleanup_delay_seconds` (default 300s idle TTL) and `agent_max_concurrent_sessions` (default 5) [frontend/src/components/pages/AgentConfigTab.tsx:27-31](), [frontend/src/components/pages/AgentConfigTab.test.tsx:35-36]().
*   **Credentials & Memory**: Integrates `CredentialsSection`, `AgentLanguageRuleSection` (fetching `text/agent_language_rule`), and `AgentMemoryCabinet` at user-level paths [frontend/src/components/pages/AgentConfigTab.tsx:6-8](), [frontend/src/components/pages/AgentConfigTab.test.tsx:182-197]().

### 2. Providers (`ProviderSection`)
Manages both preset vendor integrations (Gemini, OpenAI, DashScope, Grok, etc.) and custom provider configurations. It monitors API key validity, missing required keys, and readiness status across `media_types` (`image`, `video`, `text`, `audio`) [frontend/src/components/pages/SystemConfigPage.test.tsx:48-60](), [frontend/src/stores/config-status-store.ts:28-47]().

### 3. Declarative Endpoints (`EndpointsSection`)
Provides management for custom endpoint definitions (`schema.json`, response extractors, JSONPath subsets) and trial-run previews [frontend/src/components/pages/SystemConfigPage.tsx:81]().

### 4. Extension Market (`MarketSection`)
Interfaces with `lib/market/` to allow browsing, installing, updating, and uninstalling extension packages and proxy prefix configurations (`market_github_proxy_prefix`) [frontend/src/components/pages/SystemConfigPage.tsx:82](), [frontend/src/types/system.ts:26]().

### 5. Media Model Selection (`MediaModelSection`)
Configures default models for `default_video_backend`, `default_image_backend`, `default_text_backend`, and task-type buckets (`t2i`, `i2i`, `i2v`, `r2v`) via `ProviderModelSelect` components [frontend/src/types/system.ts:1-13](), [frontend/src/components/ui/ProviderModelSelect.tsx:17-53]().

### 6. Usage & Billing (`UsageRecordsSection`)
Tracks API calls, token counts, and cost ledgers across providers, surfacing usage trends and breakdowns [frontend/src/components/pages/SystemConfigPage.tsx:89]().

### 7. API Keys (`ApiKeysTab`)
Manages internal application API keys prefixed with `arc-`, supporting hashing, expiration policies, and external client access control [frontend/src/components/pages/SystemConfigPage.tsx:90]().

### 8. Prompt Templates (`PromptTemplateList`)
Surfaces the prompt template engine's registered templates categorized by pipeline stage (`text`, `asset`, `storyboard`, `video`, `style`) with axis filtering (`content_mode`, `generation_mode`, `source_kind`) [frontend/src/components/pages/settings/PromptTemplateList.tsx:11-35](), [frontend/src/components/pages/settings/PromptTemplateList.test.tsx:1-10]().

### 9. About Section (`AboutSection`)
Displays current app version (read from `pyproject.toml` via `_read_app_version`), checks GitHub releases (`_get_latest_release` with a 5-minute cache), and permits downloading diagnostic archives (`API.downloadDiagnostics()`) [server/routers/system_config.py:84-164](), [frontend/src/components/pages/settings/AboutSection.tsx:39-72]().

Sources: [frontend/src/components/pages/SystemConfigPage.tsx:75-99](), [frontend/src/components/pages/AgentConfigTab.tsx:170-192](), [server/routers/system_config.py:84-164]()

---

## ConfigStatusStore and Missing-Config Warnings

The `ConfigStatusStore` is a global Zustand store that aggregates system health. It performs asynchronous checks across `API.getProviders()`, `API.listCustomProviders()`, and `API.getSystemConfig()` [frontend/src/stores/config-status-store.ts:22-26]().

**Configuration Health & Warning Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Are Required Media Types Configured?"]
    end

    subgraph "Code Entity Space"
        B["ConfigStatusStore.fetch()"]
        C["API.getProviders()"]
        D["API.listCustomProviders()"]
        E["hasMediaType(type)"]
        F["issues[] ConfigIssue"]
        G["ConfigStatusStore State"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: [frontend/src/stores/config-status-store.ts:15-80]()

The store generates warning issues (`ConfigIssue`) when ready providers do not support required media types (`video`, `image`, `text`) [frontend/src/stores/config-status-store.ts:49-69](). Audio is treated as an optional capability [frontend/src/stores/config-status-store.ts:71-74]().

Sources: [frontend/src/stores/config-status-store.ts:15-80](), [frontend/src/stores/config-status-store.test.ts:64-78]()

---

## Media Model Selection Components

The model selection components rely on `ProviderModelSelect` and backend candidate enumeration (`_enumerate_candidates`) [server/routers/system_config.py:176-199](), [frontend/src/components/ui/ProviderModelSelect.tsx:17-53]().

**Model Resolution and Selection Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Select Preferred Video or Image Model"]
    end

    subgraph "Code Entity Space"
        B["ProviderModelSelect.tsx"]
        C["groupByProvider(options)"]
        D["_enumerate_candidates()"]
        E["PROVIDER_REGISTRY"]
        F["GenerationTypeBucket (t2i, i2i, i2v, r2v)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```
Sources: [server/routers/system_config.py:176-199](), [frontend/src/components/ui/ProviderModelSelect.tsx:60-71](), [frontend/src/types/system.ts:44-51]()

The `ProviderModelSelect` component renders grouped provider options with search filtering, accessibility controls (`useId`), and Floating-UI positioning [frontend/src/components/ui/ProviderModelSelect.tsx:97-129]().

Sources: [frontend/src/components/ui/ProviderModelSelect.tsx:1-130]()

---

## Backend API and Environment Synchronization

The backend router `server/routers/system_config.py` handles non-provider global settings and version metadata.

### Key Router Endpoints
*   `GET /api/v1/system/config`: Returns `GetSystemConfigResponse` containing settings and available model options grouped by media type [server/routers/system_config.py:130-171](), [frontend/src/types/system.ts:39-42]().
*   `PATCH /api/v1/system/config`: Validates and persists configuration updates via `ConfigService` and synchronizes environment variables [server/routers/system_config.py:179-225](), [lib/config/service.py:172-177]().
*   `GET /api/v1/system/version`: Returns current package version and latest GitHub release info [server/routers/system_config.py:84-164](), [frontend/src/types/system.ts:71-77]().

Sources: [server/routers/system_config.py:84-225](), [frontend/src/types/system.ts:39-77]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/env.py
- alembic/versions/3649100774fa_drop_task_events_table.py
- alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py
- alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py
- alembic/versions/e167b56a3e79_add_resource_type_column_to_tasks_for_.py
- alembic/versions/ecbb53758daa_add_api_keys_table.py
- frontend/src/types/api-key.ts
- lib/db/__init__.py
- lib/db/models/task.py
- lib/db/repositories/__init__.py
- lib/db/repositories/task_repo.py
- scripts/migrate_sqlite_to_orm.py
- tests/integration/lib/db/repositories/test_task_repo.py

</details>



The Database Layer provides a unified persistence architecture for ArcReel, supporting both local development with **SQLite** and production deployments with **PostgreSQL**. It handles the storage of task states, AI usage metrics, agent session metadata, and system configurations using an asynchronous SQLAlchemy stack.

### Persistence Architecture Overview

ArcReel uses `SQLAlchemy` with `aiosqlite` and `asyncpg` to provide a fully asynchronous data access layer. The system is designed to be dialect-aware, allowing it to optimize performance for different backends (e.g., enabling WAL mode for SQLite) while maintaining a single set of ORM models.

#### Natural Language to Code Entity Space: Database Infrastructure

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Async Engine** | `async_engine` | [lib/db/engine.py:7-7]() |
| **Session Factory** | `async_session_factory` | [lib/db/engine.py:8-8]() |
| **SSE-Safe Factory** | `safe_session_factory` | [lib/db/engine.py:12-12]() |
| **Schema Initialization** | `init_db()` | [lib/db/__init__.py:18-67]() |
| **Dependency Injection** | `get_async_session` | [lib/db/engine.py:9-9]() |

**Sources:** [lib/db/engine.py:1-13](), [lib/db/__init__.py:1-90]()

### ORM Models and Repositories
ArcReel employs the **Repository Pattern** to decouple business logic from SQLAlchemy queries. All persistence entities are defined as SQLAlchemy models inheriting from a common `Base` class.

*   **Models:** Core entities include `Task` and `BatchTask` (generation tracking) [lib/db/models/task.py:13-93](), `ApiCall` (detailed usage and cost tracking) [lib/db/models/api_call.py:14-14](), `ApiKey` (authentication), and `AgentSession` (LLM state). Models use mixins like `TimestampMixin` and `UserOwnedMixin` to standardize common fields [lib/db/models/task.py:13-101]().
*   **Usage and Cost Tracking:** The `ApiCall` model tracks granular token usage and calculates costs via the cost calculator subsystem.
*   **Engine Configuration:** The system automatically resolves the database URL via `get_database_url()`, defaulting to a local SQLite file at `projects/.arcreel.db` [alembic/env.py:4-5]().
*   **Safe Session Management:** The `safe_session_factory` is a specialized wrapper used to suppress `OperationalError` and `CancelledError` that occur during Server-Sent Events (SSE) disconnections [lib/db/engine.py:12-12]().
*   **Repository Pattern:** Classes like `TaskRepository` [lib/db/repositories/task_repo.py:137-137]() encapsulate complex SQL logic and transaction scopes.

For details, see [ORM Models and Repositories](#7.1).

**Sources:** [lib/db/models/task.py:1-101](), [lib/db/repositories/task_repo.py:1-144](), [lib/db/engine.py:1-13]()

### Alembic Migrations
Schema evolution is managed via **Alembic**, supporting asynchronous migration execution during application startup.

*   **Bootstrapping Strategy:** The `init_db()` function detects "pre-Alembic" databases and automatically stamps them with the base revision before upgrading to the head [lib/db/__init__.py:34-63]().
*   **Dialect-Aware Handling:** Migrations include logic to handle differences between SQLite and PostgreSQL. For example, `env.py` suppresses type drift between `VARCHAR` and `DateTime` on SQLite because SQLAlchemy handles the conversion at the Python level [alembic/env.py:52-65]().
*   **Critical Fixes:** The migration history includes specific fixes for SQLite's `batch_alter_table` CAST truncation bug [alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py:1-16](), which previously corrupted ISO datetime strings [alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py:4-7](). Recent migrations also unified timestamp types to `TIMESTAMP WITH TIME ZONE` for PostgreSQL compatibility [alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py:49-55]().

For details, see [Alembic Migrations](#7.2).

**Sources:** [lib/db/__init__.py:34-63](), [alembic/env.py:52-65](), [alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py:1-60](), [alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py:49-55]()

### Database Lifecycle and Integration

The database lifecycle is integrated into the FastAPI application `lifespan`. On startup, `init_db()` ensures the schema is current. On shutdown, `close_db()` disposes of the connection pool to prevent resource leaks [lib/db/__init__.py:69-79]().

Diagram: Data Flow: Application to Persistence
```mermaid
graph TD
    subgraph "ApplicationLayer"
        FastAPI_Router["FastAPI Router"] -->|"Depends"| get_async_session["get_async_session"]
        GenerationWorker["GenerationWorker"] -->|"Direct Call"| safe_session_factory["safe_session_factory"]
        UsageTracker["UsageTracker"] -->|"Wraps"| UsageRepository["UsageRepository"]
    end

    subgraph "PersistenceLayer"
        get_async_session --> async_session_factory["async_session_factory"]
        safe_session_factory --> async_session_factory
        async_session_factory --> async_engine["async_engine"]
        async_engine --> DB[".arcreel.db or PostgreSQL"]
    end

    subgraph "SchemaManagement"
        init_db["init_db()"] -->|"Programmatic Call"| Alembic_Command["Alembic Command"]
        Alembic_Command -->|"Uses"| target_metadata["target_metadata"]
        target_metadata -->|"Reflects"| Base_metadata["Base.metadata"]
    end
```

**Sources:** [lib/db/engine.py:7-12](), [lib/db/__init__.py:18-67](), [alembic/env.py:29-33]()

### Key Files and Locations
*   **`lib/db/engine.py`**: Async engine setup, SQLite PRAGMA configuration, and session factories [lib/db/engine.py:1-13]().
*   **`lib/db/models/`**: Central definition of SQLAlchemy ORM models like `Task` and `ApiCall` [lib/db/models/task.py:13-25]().
*   **`lib/db/repositories/`**: Concrete repository implementations for encapsulated CRUD operations [lib/db/repositories/task_repo.py:137-144]().
*   **`alembic/env.py`**: Configuration for the migration environment, supporting async engines [alembic/env.py:78-88]().
*   **`projects/.arcreel.db`**: Default SQLite database location [alembic/env.py:4-5]().

**Sources:** [lib/db/engine.py:1-13](), [lib/db/models/task.py:1-25](), [lib/db/repositories/task_repo.py:137-144](), [alembic/env.py:1-98]()

---

# Page: ORM Models and Repositories

# ORM Models and Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/3649100774fa_drop_task_events_table.py
- alembic/versions/b66f6d617e3f_api_calls_generate_audio_no_default.py
- alembic/versions/e167b56a3e79_add_resource_type_column_to_tasks_for_.py
- lib/billing/ledger.py
- lib/custom_provider/backends.py
- lib/custom_provider/factory.py
- lib/db/models/api_call.py
- lib/db/models/custom_provider.py
- lib/db/models/task.py
- lib/db/repositories/task_repo.py
- lib/db/repositories/usage_repo.py
- scripts/migrate_sqlite_to_orm.py
- server/routers/cost_estimation.py
- server/routers/usage.py
- tests/integration/lib/db/migrations/test_alembic_generate_audio_no_default.py
- tests/integration/lib/db/repositories/test_task_repo.py
- tests/integration/lib/db/repositories/test_usage_repo.py
- tests/integration/server/routers/test_usage_router.py
- tests/unit/lib/backends/test_accounting_characterization.py
- tests/unit/lib/billing/test_ledger.py

</details>



This page documents the persistence layer of ArcReel, covering SQLAlchemy ORM models, the asynchronous database engine configuration, fork-safe pooling, and the repository pattern used to abstract data access.

## Database Engine and Session Management

ArcReel uses `sqlalchemy.ext.asyncio` for all database operations. It supports both SQLite (default for development) and PostgreSQL (recommended for production) [lib/db/engine.py:28-35]().

### Engine Configuration
The engine is initialized via `_create_engine()` with dialect-specific optimizations:
*   **SQLite**: Configured with `PRAGMA journal_mode=WAL` to allow concurrent reads and writes, a 30-second busy timeout, and enforced foreign key constraints [lib/db/engine.py:62-70]().
*   **PostgreSQL**: Configured with a connection pool (`pool_size=10`, `max_overflow=20`) and `pool_recycle` to prevent stale connections [lib/db/engine.py:51-52]().

### Safe Session Factory
To handle the specific challenges of Server-Sent Events (SSE), ArcReel implements a `safe_session_factory`. When an SSE client disconnects, the underlying Starlette task is cancelled, which can cause `aiosqlite` to raise `OperationalError` during the implicit rollback of a closing session.

The `_SafeSessionFactory` and `_SafeSessionContext` classes catch and suppress these harmless errors to prevent log pollution [lib/db/engine.py:83-114]().

Title: SSE Cancellation Safety Flow
```mermaid
graph TD
    subgraph "Session Lifecycle"
        A["Request/Task Start"] --> B["safe_session_factory()"]
        B --> C["AsyncSession Context"]
        C --> D["Database Operations"]
        D --> E["Client Disconnect / Task Cancel"]
        E --> F["_SafeSessionContext.__aexit__"]
        F --> G["Suppress OperationalError/CancelledError"]
        G --> H["Session Closed Safely"]
    end
```
Sources: [lib/db/engine.py:1-135](), [lib/db/__init__.py:69-80]()

## ORM Models

Models are defined using SQLAlchemy's Declarative Mapping. Common functionality is shared via mixins:
*   `TimestampMixin`: Provides `created_at` and `updated_at` columns with automatic UTC defaults [lib/db/base.py:26-34]().
*   `UserOwnedMixin`: Adds a `user_id` column (defaulting to `"default"`) to support future multi-tenancy [lib/db/base.py:37-41]().

### Core Models

| Model | Table Name | Purpose |
| :--- | :--- | :--- |
| `Task` | `tasks` | Stores generation task state, payloads, and results [lib/db/models/task.py:13-50](). |
| `GenerationBatch` | `batches` | Tracks batch generation admissions [lib/db/models/task.py:72-82](). |
| `BatchTask` | `batch_tasks` | Links batch items to generated tasks [lib/db/models/task.py:84-93](). |
| `WorkerLease` | `worker_lease` | Distributed worker locking mechanism [lib/db/models/task.py:95-101](). |
| `ApiCall` | `api_calls` | Tracks LLM/Media API usage, token counts, error codes, and costs [lib/db/models/api_call.py:13-61](). |
| `CustomProvider` | `custom_provider` | Configuration for OpenAI/Google-compatible custom providers [lib/db/models/custom_provider.py:22-61](). |
| `CustomProviderModel` | `custom_provider_model` | Specific models configured under custom providers [lib/db/models/custom_provider.py:62-93](). |

### Task Deduplication Logic
The `Task` model includes a partial index `idx_tasks_dedupe_active` to prevent duplicate generation requests for the same resource while a task is already `queued` or `running` [lib/db/models/task.py:57-68]().

Sources: [lib/db/models/task.py:1-101](), [lib/db/models/api_call.py:1-61](), [lib/db/base.py:1-42](), [lib/db/models/custom_provider.py:1-93]()

## Repository Pattern

ArcReel uses the Repository pattern to encapsulate query logic and ensure that domain logic does not depend directly on SQLAlchemy internals. All repositories inherit from `BaseRepository` [lib/db/repositories/base.py]().

### Key Repositories

#### TaskRepository
Manages the generation queue. 
*   `enqueue()`: Adds a task to the database, handling deduplication via the unique index. If a duplicate active task is found, it returns the existing task details [lib/db/repositories/task_repo.py:137-210]().
*   `claim_next()`: Atomically transitions a task from `queued` to `running` using update queries to prevent race conditions between workers [lib/db/repositories/task_repo.py:178-221]().

#### UsageRepository
Calculates costs and tracks API consumption.
*   `start_call()`: Initializes an `ApiCall` record [lib/db/repositories/usage_repo.py:170-185]().
*   `finish_call()`: Updates the record with final status and calculates cost based on model pricing strategies [lib/db/repositories/usage_repo.py:1-185]().
*   `list_records()`: Queries usage records supporting keyset pagination and filtering [lib/db/repositories/usage_repo.py:1-911]().

### Data Flow: Natural Language to Code Entities

The following diagrams illustrate how high-level concepts map to specific code entities within the database layer.

Title: Mapping Domain Concepts to Repository Entities
```mermaid
graph LR
    subgraph "Natural Language Concept"
        NL_Task[""Generate a Video Task""]
        NL_Usage[""Track API Call Usage""]
        NL_Custom[""Configure Custom Provider""]
    end

    subgraph "Code Entity Space"
        CE_TaskRepo[""TaskRepository.enqueue()""]
        CE_TaskModel[""Task (ORM Model)""]
        CE_UsageRepo[""UsageRepository.start_call()""]
        CE_ApiCall[""ApiCall (ORM Model)""]
        CE_CustomModel[""CustomProvider (ORM Model)""]
    end

    NL_Task --> CE_TaskRepo
    CE_TaskRepo --> CE_TaskModel
    NL_Usage --> CE_UsageRepo
    CE_UsageRepo --> CE_ApiCall
    NL_Custom --> CE_CustomModel
```
Sources: [lib/db/repositories/task_repo.py:137](), [lib/db/repositories/usage_repo.py:170](), [lib/db/models/custom_provider.py:22]()

Title: Task Claiming and Execution Seam
```mermaid
graph TD
    subgraph "Queue & Worker Domain"
        W[""GenerationWorker""] -->|Calls| TR[""TaskRepository.claim_next()""]
        TR -->|Updates| T[""Task ORM (status='running')""]
        T -->|Returns| W
    end
```
Sources: [lib/db/repositories/task_repo.py:178-221](), [lib/db/models/task.py:13-51]()

## Schema Transitions and Constraints

The system uses `alembic` for database migrations. Key constraints and indices include:

1.  **Active Task Deduplication**: `idx_tasks_dedupe_active` unique index on `tasks` conditioned on `status IN ('queued', 'running')` [lib/db/models/task.py:57-68]().
2.  **Worker Leases**: The `WorkerLease` model provides a locking mechanism to coordinate concurrent worker nodes [lib/db/models/task.py:95-101]().
3.  **Check Constraints**: Positive worker count limits on `custom_provider` ensure configuration invariants at the database level [lib/db/models/custom_provider.py:30-41]().

Title: Atomic Task Claiming Sequence
```mermaid
sequenceDiagram
    participant W as GenerationWorker
    participant R as TaskRepository
    participant DB as Database (SQLAlchemy)

    W->>R: claim_next(media_type="video")
    R->>DB: SELECT task_id FROM tasks WHERE status='queued'
    DB-->>R: task_123
    R->>DB: UPDATE tasks SET status='running' WHERE task_id='task_123' AND status='queued'
    DB-->>R: rowcount=1 (Success)
    R-->>W: Task Object
```
Sources: [lib/db/repositories/task_repo.py:178-221](), [lib/db/models/task.py:13-73]()

---

# Page: Alembic Migrations

# Alembic Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql.yml
- .github/workflows/docker-edge.yml
- .github/workflows/docker-release.yml
- .github/workflows/market-publish-index.yml
- .github/workflows/market-validate.yml
- .github/workflows/release-please.yml
- .github/workflows/test.yml
- Dockerfile
- alembic/env.py
- alembic/versions/3649100774fa_drop_task_events_table.py
- alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py
- alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py
- alembic/versions/e167b56a3e79_add_resource_type_column_to_tasks_for_.py
- alembic/versions/ecbb53758daa_add_api_keys_table.py
- frontend/src/types/api-key.ts
- lib/db/__init__.py
- lib/db/models/task.py
- lib/db/repositories/__init__.py
- lib/db/repositories/task_repo.py
- scripts/migrate_sqlite_to_orm.py
- tests/integration/lib/db/repositories/test_task_repo.py

</details>



## Purpose and Scope
This page covers schema management via Alembic in ArcReel, detailing `alembic/env.py` configurations, the asynchronous migration runner, the stamp-and-upgrade bootstrap mechanism for legacy databases, dialect-aware type handling, SQLite `batch_alter_table` rendering, migration compatibility testing loops, and the SQLite-to-PostgreSQL production migration path.

Sources: `[alembic/env.py:1-99]()`, `[.github/workflows/test.yml:188-210]()`

## Migration Environment and Configuration
The migration environment is configured in `alembic/env.py` [alembic/env.py:1-6]() and supports asynchronous database engines (`aiosqlite` and `asyncpg`) by wrapping execution in a `run_sync()` call [alembic/env.py:80-87]().

### Configuration Parameters
* **URL Resolution**: The database URL is resolved dynamically via `get_database_url()` [alembic/env.py:17-17](), defaulting to a local SQLite file located at `projects/.arcreel.db`.
* **Target Metadata**: Uses `Base.metadata` populated by registering application ORM models via `register_db_models()` and `register_agent_session_models()` [alembic/env.py:15-22](), [alembic/env.py:33-33]().
* **Batch Mode**: Configured with `render_as_batch=True` [alembic/env.py:44-44](), [alembic/env.py:71-71]() to accommodate SQLite's restricted `ALTER TABLE` capabilities.
* **Type Comparison**: Custom type comparison is implemented through `_compare_type()` to suppress SQLite `VARCHAR` vs `DateTime` drift warnings [alembic/env.py:52-65]().

Sources: `[alembic/env.py:1-99]()`

## Stamp-and-Upgrade Bootstrap Sequence
ArcReel provides a programmatic bootstrap mechanism that inspects existing tables on application startup and determines whether to stamp baseline revisions or upgrade directly to `head`.

**Database Bootstrapping & Migration Flow**
```mermaid
graph TD
    subgraph "Application_Initialization"
        A["server.app.lifespan"] --> B["lib.db.init_db"]
    end

    subgraph "Bootstrap_Inspection"
        B --> C["sa_inspect(connection)"]
        C --> D{"Tablesexist?"}
        D -- "Yes, no version" --> E["need_stamp = True"]
        D -- "Clean or versioned" --> F["need_stamp = False"]
        E --> G["_run_alembic()"]
        F --> G
    end

    subgraph "Alembic_Runner"
        G --> H["alembic.config.Config()"]
        H --> I{"need_stamp?"}
        I -- "Yes" --> J["alembic.command.stamp(cfg, 'base')"]
        I -- "No" --> K["alembic.command.upgrade(cfg, 'head')"]
        J --> K
    end

    subgraph "Execution_Engine"
        K --> L["alembic.env.run_async_migrations()"]
        L --> M["create_async_engine()"]
        M --> N["connection.run_sync(do_run_migrations)"]
    end
```
Sources: `[alembic/env.py:68-89]()`

## Dialect-Aware Types and SQLite Batch Alteration
To maintain cross-dialect compatibility between SQLite and PostgreSQL, Alembic migrations apply specific type handling rules and rendering strategies.

### Type Comparison and SQLite Workarounds
In `alembic/env.py`, `_compare_type()` verifies the dialect name and returns `False` when comparing `String` against `DateTime` columns on SQLite [alembic/env.py:52-65](). This ensures datetime columns stored as `VARCHAR` strings in SQLite DDL do not trigger unwanted autogenerate alterations.

### Batch Alteration Support
Because SQLite does not support dropping columns or altering constraints directly in a single `ALTER TABLE` statement, `render_as_batch=True` is enabled in both `run_migrations_offline()` and `do_run_migrations()` [alembic/env.py:44-44](), [alembic/env.py:71-71](). This instructs Alembic to perform table copies via temporary tables automatically.

Sources: `[alembic/env.py:36-77]()`

## Migration Compatibility Testing and CI Integration
To prevent breaking schema changes, CI pipelines enforce strict migration validation routines, including upgrade/downgrade loops and dialect verification against PostgreSQL.

### Postgres-Compat Workflow Job
The GitHub Actions workflow defined in `.github/workflows/test.yml` includes the `postgres-compat` job, which spins up a PostgreSQL 16 container to test schema compatibility and migration execution [.github/workflows/test.yml:188-210]().

**CI Migration Compatibility Pipeline**
```mermaid
graph LR
    subgraph "GitHub_Actions_CI"
        A[".github/workflows/test.yml"] --> B["postgres-compat"]
    end

    subgraph "PostgreSQL_Service"
        B --> C["postgres:16"]
    end

    subgraph "Alembic_Lifecycle_Validation"
        C --> D["alembic upgrade head"]
        D --> E["alembic downgrade base"]
        E --> F["alembic upgrade head (Idempotent)"]
    end
```
Sources: `[.github/workflows/test.yml:188-210]()`

## SQLite to PostgreSQL Production Migration Path
When transitioning production deployments from the default local SQLite store (`projects/.arcreel.db`) to PostgreSQL, operators follow a structured migration path:

1. **Backup SQLite Database**: Ensure the local SQLite file is safely backed up.
2. **Initialize PostgreSQL Instance**: Deploy PostgreSQL (e.g., via Docker Compose) and configure the `DATABASE_URL` environment variable.
3. **Data Transfer**: Utilize tools such as `pgloader` to transfer table data and schema definitions from SQLite to PostgreSQL.
4. **Stamp Version**: Execute `alembic stamp head` against the PostgreSQL database to synchronize version tracking if tables were transferred without the `alembic_version` tracking table.

Sources: `[alembic/env.py:1-99]()`, `[.github/workflows/test.yml:188-210]()`

---

# Page: Authentication, Files, and Security

# Authentication, Files, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0071-browser-native-request-credential-carrier.md
- docs/agents/project-migrations.md
- docs/security/threat-model.md
- server/auth.py
- server/error_handlers.py
- server/routers/end_frames.py
- server/routers/files.py
- server/routers/shot_uploads.py
- tests/integration/server/routers/test_files_router.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_auth.py
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



This page provides an overview of ArcReel's security posture, covering authentication mechanisms, API keys, credential handling, file serving safeguards, and the underlying threat model. As a self-hosted single-operator platform, ArcReel isolates operations through strict token validation, cryptographic password handling, secure file path confinement, and narrow public media endpoints.

For detailed technical documentation, refer to the child pages:
- [Authentication and API Keys](#8.1)
- [File Serving, Uploads, and Download Tokens](#8.2)

Sources: [server/auth.py:1-25](), [docs/security/threat-model.md:1-25]()

## Security Posture and Threat Model

ArcReel is designed as a single-operator administrative application [docs/security/threat-model.md:13-14](). The security model separates trusted administrative callers from unauthenticated clients while assuming a trusted deployment boundary (such as loopback or private network access). Key protective invariants include administrative authorization on protected endpoints, narrow public delivery for static media, path traversal confinement, and isolation of agent execution environments [docs/security/threat-model.md:88-95]().

**Security Architecture & Trust Boundaries**
```mermaid
graph TD
    subgraph "Client Tier"
        Browser["React SPA / Browser"]
        Client["Programmatic Client / MCP"]
    end
    subgraph "Gateway / Server Tier"
        FastAPI["FastAPI Server server/app.py"]
        Auth["Auth & JWT / server/auth.py"]
        PublicRouter["Public Media Router server/routers/files.py"]
        ProtectedRouter["Protected API Routers server/routers/"]
    end
    subgraph "Storage Tier"
        Files["Project Filesystem / projects/"]
        DB["SQLite / PostgreSQL DB .arcreel.db"]
    end

    Browser -->|Bearer Token / JWT| FastAPI
    Client -->|arc- API Key| FastAPI
    Browser -->|Anonymous Media src| PublicRouter
    FastAPI --> Auth
    Auth -->|Validate| ProtectedRouter
    PublicRouter -->|safe_join & Whitelist| Files
    ProtectedRouter --> DB
    ProtectedRouter --> Files
```
Sources: [docs/security/threat-model.md:21-34](), [server/auth.py:1-15](), [server/routers/files.py:64-111]()

## 8.1. Authentication and API Keys

ArcReel implements a dual-layer authentication architecture supporting browser sessions via HS256 JSON Web Tokens (JWT) and programmatic automation via `arc-` prefixed API keys [server/auth.py:1-15](). On first execution, if no administrative password is provided in the environment, the system automatically generates a strong credential and persists it back to the local `.env` file [server/auth.py:225-245](). 

The `CurrentUser` dependency enforces authentication across all protected API routes, while integration tests continuously audit OpenAPI specifications to ensure zero unauthorized leakage [tests/integration/server/test_auth_enforcement.py:1-45]().

For deep technical details, implementation specifics, hashing strategies, and the API keys management UI, see [Authentication and API Keys](#8.1).

Sources: [server/auth.py:1-50](), [server/auth.py:225-245](), [tests/integration/server/test_auth_enforcement.py:1-45]()

## 8.2. File Serving, Uploads, and Download Tokens

File handling encompasses source document ingestion, asset uploads, static media delivery, and archive exports. To accommodate browser limitations where media elements (`<img>`, `<video>`) cannot transmit `Authorization` headers, ArcReel implements ADR 0071, which maintains strict separation between anonymous public media routes and authenticated management endpoints [server/routers/files.py:64-111](), [docs/adr/0071-browser-native-request-credential-carrier.md:1-15](). 

Path traversal defenses utilize `safe_join` to ensure all filesystem operations remain securely confined within designated project boundaries [server/routers/files.py:35-36](), [server/routers/shot_uploads.py:80-85](). For exports and sensitive downloads, short-lived purpose-bound download tokens provide secure temporary access [server/auth.py:158-197]().

For detailed coverage of upload specifications, path safety, and error handling, see [File Serving, Uploads, and Download Tokens](#8.2).

Sources: [server/routers/files.py:20-111](), [server/routers/shot_uploads.py:49-86](), [server/auth.py:158-197](), [docs/adr/0071-browser-native-request-credential-carrier.md:1-25]()

## Code Entity Mapping

**Security and File Entity Mapping**
```mermaid
classDiagram
    class AuthModule["server.auth"] {
        +check_credentials(username, password)
        +create_token(username)
        +verify_token(token)
        +verify_download_token(token, project_name)
    }
    class FilesRouter["server.routers.files"] {
        +is_public_media_path(relative_parts)
        +public_router
    }
    class ShotUploadsRouter["server.routers.shot_uploads"] {
        +upload_shot_media()
    }
    class PathSafety["lib.infra.path_safety"] {
        +safe_join()
    }

    FilesRouter ..> PathSafety : "uses"
    ShotUploadsRouter ..> PathSafety : "uses"
    AuthModule ..> AuthRouter["server.routers.auth"] : "supports"
```
Sources: [server/auth.py:1-197](), [server/routers/files.py:64-111](), [server/routers/shot_uploads.py:49-86]()

---

# Page: Authentication and API Keys

# Authentication and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agents/project-migrations.md
- docs/security/threat-model.md
- frontend/src/components/pages/ApiKeysTab.test.tsx
- frontend/src/components/pages/ApiKeysTab.tsx
- frontend/src/components/pages/CredentialList.tsx
- frontend/src/components/pages/ProviderDetail.test.tsx
- frontend/src/components/pages/ProviderDetail.tsx
- frontend/src/components/pages/ProviderSection.test.tsx
- frontend/src/components/pages/ProviderSection.tsx
- frontend/src/components/pages/settings/CustomProviderForm.test.tsx
- frontend/src/components/ui/CopyButton.test.tsx
- frontend/src/components/ui/CopyButton.tsx
- server/auth.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_auth.py
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



ArcReel implements a dual-layer authentication system designed for administrative web access (via browser JWT sessions) and programmatic integration (via `arc-` prefixed API keys). The architecture prioritizes security through salted password hashing, short-lived download tokens, and cached API key lookups, alongside zero-configuration bootstrap capabilities for first-time deployments.

Sources: [server/auth.py:1-12](), [docs/security/threat-model.md:13-20]()

## Authentication Overview and JWT Login

The platform supports two primary authentication paths:
1. **JWT Tokens (HS256):** Issued for browser sessions following a successful username and password exchange. By default, tokens carry a 7-day expiry [server/auth.py:49-50]().
2. **API Keys:** Prefixed with `arc-`, validated against SHA-256 hashes stored in the database, and accelerated via an in-memory LRU cache [server/auth.py:5-11]().

### Data Flow: Authentication Request

The sequence below illustrates how client credentials traverse the router and authentication domain core to yield an administrative JWT.

**Auth Logic Flow**
```mermaid
sequenceDiagram
    participant U as "User/Client"
    participant R as "server.routers.auth"
    participant A as "server.auth"
    participant E as ".env / Environment"

    U->>R: "POST /api/v1/auth/token (username, password)"
    R->>A: "check_credentials(username, password)"
    A->>E: "Get AUTH_USERNAME & AUTH_PASSWORD"
    A->>A: "_password_hash.verify(password, pw_hash)"
    alt "Valid Credentials"
        A-->>R: "True"
        R->>A: "create_token(username)"
        A->>A: "jwt.encode(payload, get_token_secret(), 'HS256')"
        A-->>R: "jwt_token"
        R-->>U: "200 OK {access_token, token_type: 'bearer'}"
    else "Invalid Credentials"
        A-->>R: "False"
        R-->>U: "401 Unauthorized"
    end
```
Sources: [server/auth.py:119-136](), [server/auth.py:208-222](), [server/routers/auth.py:37-56]()

## Security Implementation Details

### First-Run Password Auto-Generation
When deploying ArcReel without pre-configured credentials, the application automatically handles password initialization during startup:
* The `ensure_auth_password()` function inspects the `AUTH_PASSWORD` environment variable [server/auth.py:225-243]().
* If unconfigured, it generates a 16-character alphanumeric string via `generate_password()` [server/auth.py:94-97](), writes it back to the local `.env` file, updates `os.environ`, and emits a console warning [server/auth.py:225-270]().
* If `AUTH_ENABLED` is set to `false`, authentication guards are disabled, returning an anonymous administrative fallback session [server/auth.py:60-83]().

### API Key Cryptography and Caching
Programmatic credentials utilize strict security measures:
* **Prefix Convention:** All generated API keys strictly begin with the `arc-` prefix [server/auth.py:5-6]().
* **Hashing:** Raw keys are never persisted. They are hashed using SHA-256 before being stored in the database via repository interfaces [server/auth.py:14-16]().
* **LRU Caching:** To avoid database latency during rapid programmatic calls, validated API keys are cached in a bounded `OrderedDict` structure with a strict TTL and eviction policy [server/auth.py:20-25]().

### Download Tokens and Self-Authenticating Routes
Because native browser elements (`<img>`, `<video>`, and anchor downloads) cannot supply custom HTTP `Authorization` headers, ArcReel issues short-lived, purpose-bound tokens:
* **Expiry:** Download tokens expire after 300 seconds (5 minutes) [server/auth.py:158]().
* **Scope Binding:** Each token is explicitly bound to a specific `username` and `project_name` [server/auth.py:161-171]().
* **Verification:** `verify_download_token()` validates the signature and ensures the `purpose == "download"` and project assertions match before serving files [server/auth.py:174-196]().

Sources: [server/auth.py:60-97](), [server/auth.py:158-196](), [server/auth.py:225-270]()

## Code Entities and Dependencies

FastAPI routes enforce security boundaries by injecting the `CurrentUser` dependency, which evaluates incoming `Bearer` headers against session JWTs or cached API key records.

**Entity Mapping: Auth Code Space**
```mermaid
classDiagram
    class auth_module["server.auth"] {
        +check_credentials(username, password)
        +create_token(username)
        +verify_token(token)
        +create_download_token(username, project_name)
        +ensure_auth_password()
        +is_auth_enabled()
    }
    class auth_router["server.routers.auth"] {
        +login_for_access_token()
        +verify_token_route()
    }
    class CurrentUserInfo["server.auth.CurrentUserInfo"] {
        +id: str
        +sub: str
        +role: str
    }
    class AuthEnforcementTest["tests.integration.server.test_auth_enforcement"] {
        +test_every_protected_endpoint_rejects_anonymous()
        +test_sse_endpoints_accept_api_key()
    }

    auth_router ..> auth_module : "delegates validation"
    auth_module ..> CurrentUserInfo : "yields instance"
    AuthEnforcementTest ..> auth_module : "validates rules"
```
Sources: [server/auth.py:36-43](), [server/routers/auth.py:1-67](), [tests/integration/server/test_auth_enforcement.py:1-122]()

### Auth Enforcement Testing
To prevent regressions where newly added endpoints bypass security, ArcReel utilizes an integration test suite that programmatically inspects the FastAPI `app.openapi()` specification. Every non-exempt operation is tested against unauthenticated requests to guarantee a strict `401 Unauthorized` response [tests/integration/server/test_auth_enforcement.py:107-122]().

Sources: [tests/integration/server/test_auth_enforcement.py:1-122]()

## API Keys UI and Frontend Integration

Human operators manage programmatic access tokens through the settings interface.

### Frontend ApiKeysTab Component
The `ApiKeysTab` React component provides workflows for generating and revoking programmatic tokens [frontend/src/components/pages/ApiKeysTab.tsx:3-12]().
* **Creation Modal:** Allows operators to specify key names and expiration intervals (with `0` representing permanent keys) [frontend/src/components/pages/ApiKeysTab.tsx:70-100]().
* **One-Time Secret Display:** The full plain-text API key is rendered exactly once inside a secure modal dialog equipped with clipboard copy utilities [frontend/src/components/pages/ApiKeysTab.tsx:112-193]().
* **Table Inventory:** Lists active keys, highlighting prefix identifiers, creation timelines, and expiration flags.

Sources: [frontend/src/components/pages/ApiKeysTab.tsx:3-193]()

---

# Page: File Serving, Uploads, and Download Tokens

# File Serving, Uploads, and Download Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0071-browser-native-request-credential-carrier.md
- docs/agents/project-migrations.md
- docs/security/threat-model.md
- server/auth.py
- server/error_handlers.py
- server/routers/end_frames.py
- server/routers/files.py
- server/routers/shot_uploads.py
- tests/integration/server/routers/test_files_router.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_auth.py
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



This page covers the implementation of file management, media delivery routes, asset and source upload specifications, shot-level upload handling, download tokens for project exports, path traversal defenses, and centralized error handling across `server/routers/files.py` [server/routers/files.py:1-1124](), `server/routers/shot_uploads.py` [server/routers/shot_uploads.py:1-155](), and `server/auth.py` [server/auth.py:1-469]().

---

## 1. Browser-Native Request Credential Carrier (ADR 0071)

Browser-native requests—such as `<img>` tags, `<video>` element `src` attributes, and direct anchor navigation—cannot supply custom HTTP request headers like `Authorization: Bearer <token>`. ArcReel separates these flows into distinct mechanisms based on security and operational requirements, as defined in ADR 0071 [docs/adr/0071-browser-native-request-credential-carrier.md:5-10]().

```mermaid
title "Authentication Carrier Strategy to Code Entities"

graph TD
    BrowserReq["Browser Request Type"] --> ImgTag["<img> / <video> / Audio Element"]
    BrowserReq --> DownloadNav["Direct Anchor Navigation"]
    BrowserReq --> EventStream["SSE EventStream Client"]

    ImgTag -->|Relies on| PublicRouter["server/routers/files.py : public_router"]
    DownloadNav -->|Relies on| DownloadToken["server/auth.py : create_download_token / verify_download_token"]
    EventStream -->|Relies on| FetchAuth["server/auth.py : get_current_user via fetch Authorization header"]

    PublicRouter -->|Checks| IsPublic["files.py : is_public_media_path()"]
    DownloadToken -->|Validates| VerifyDL["server/auth.py : verify_download_token()"]
```

Sources: [docs/adr/0071-browser-native-request-credential-carrier.md:5-17](), [server/routers/files.py:64-111](), [server/auth.py:161-196]()

---

## 2. File Serving and Path Traversal Defenses

Static media assets are served via public routes in `server/routers/files.py` [server/routers/files.py:64-111](). To prevent arbitrary file disclosure while keeping media readable by browser elements, the server enforces strict path validation rules.

### Public Media White-listing
The `is_public_media_path()` function inspects relative path segments against a pre-defined set of allowed directories (`PUBLIC_MEDIA_DIRS`) and extensions (`PUBLIC_MEDIA_EXTENSIONS`) [server/routers/files.py:73-111]().

```mermaid
title "Static File Request Validation Flow"

graph TD
    Req["GET /api/v1/files/{project_name}/{path}"] --> ParsePath["Split Path into Segments"]
    ParsePath --> CheckExt["is_public_media_path() checks extension"]
    CheckExt -->|Invalid Ext| Reject404["Return 404 Not Found"]
    CheckExt -->|Valid Ext| CheckDir["Check PUBLIC_MEDIA_DIRS / versions / style_reference"]
    CheckDir -->|Not Whitelisted| Reject404
    CheckDir -->|Whitelisted| SafeJoin["lib.infra.path_safety : safe_join()"]
    SafeJoin -->|Traversal Attempt| ErrTraversal["PathTraversalError -> 400/404"]
    SafeJoin -->|Safe Path| ServeFile["FileResponse with X-Content-Type-Options: nosniff"]
```

- **Allowed Directories (`PUBLIC_MEDIA_DIRS`)**: `storyboards`, `end_frames`, `videos`, `reference_videos`, `thumbnails`, `characters`, `scenes`, `props`, `products`, `grids`, and `audio` [server/routers/files.py:73-87]().
- **Versioning**: Snapshots under `versions/{bucket}/...` are permitted if the bucket is within `PUBLIC_MEDIA_DIRS` [server/routers/files.py:108-109]().
- **Root Media**: `style_reference.*` images at the project root are explicitly permitted [server/routers/files.py:105-106]().
- **Security Headers**: All file responses include `X-Content-Type-Options: nosniff` to block MIME-sniffing execution vectors [server/routers/files.py:94-95]().
- **Path Traversal Defense**: All target paths are resolved using `safe_join()` from `lib.infra.path_safety` to guarantee containment within the project root directory [server/routers/files.py:35]().

Sources: [server/routers/files.py:64-111](), [docs/security/threat-model.md:92-95]()

---

## 3. Upload Specifications and Media Pipelines

File uploads are managed centrally via `UploadSpec` definitions in `server/routers/files.py` [server/routers/files.py:136-193]() or via dedicated shot-level routers in `server/routers/shot_uploads.py` [server/routers/shot_uploads.py:1-155]().

### General Asset and Source Uploads (`UploadSpec`)
`UPLOAD_SPECS` maps upload types (`source`, `character`, `character_ref`, `prop`, etc.) to specific behaviors [server/routers/files.py:171-193]():
- `allowed_exts`: Tuple of allowed file extensions [server/routers/files.py:147]().
- `subdir`: Target subdirectories within the project container [server/routers/files.py:148]().
- `naming`: Strategy (`stable_png`, `keep_ext`, `sequenced`, `delegated`) [server/routers/files.py:124-125]().
- `content_check`: Pre-processing pipeline (`normalize_image`, `validate_image`, `audio`, `delegated`) [server/routers/files.py:130-131]().
- `metadata_setter`: Optional callback to update project metadata upon successful commit [server/routers/files.py:133,154]().

### Shot-Level Uploads (`server/routers/shot_uploads.py`)
Shot-level storyboard and video replacements bypass generic asset rules [server/routers/shot_uploads.py:1-11](). They bind directly to a script file and shot ID, update versioned records via `VersionManager`, and trigger SSE change broadcasts [server/routers/shot_uploads.py:49-140]().

Sources: [server/routers/files.py:136-193](), [server/routers/shot_uploads.py:1-155]()

---

## 4. Download Tokens for Exports

To support browser-native download navigations (e.g., project ZIP exports or Jianying draft exports) without exposing long-lived user credentials in query parameters, ArcReel utilizes short-lived download tokens (`purpose=download`) [server/auth.py:161-196]().

- **Issuance**: `create_download_token(username, project_name)` generates a JWT signed with `get_token_secret()` containing `purpose: "download"` and an expiration of 5 minutes (`DOWNLOAD_TOKEN_EXPIRY_SECONDS = 300`) [server/auth.py:158-171]().
- **Verification**: `verify_download_token(token, project_name)` validates the signature, asserts `purpose == "download"`, and confirms the target project name matches [server/auth.py:174-196]().
- **Enforcement**: Export endpoints such as `GET /api/v1/projects/{name}/export` accept the token strictly via query parameters and reject standard bearer session tokens or unauthenticated calls [tests/integration/server/test_auth_enforcement.py:32-38]().

Sources: [server/auth.py:158-196](), [tests/integration/server/test_auth_enforcement.py:32-38]()

---

## 5. Centralized Error Handlers

ArcReel centralizes exception handling via `server/error_handlers.py`, mapping domain-specific errors (such as `UploadTooLargeError`, `PathTraversalError`, `ScriptEditError`, and `NotFoundError`) into clean HTTP status codes and localized error responses using `Translator` [server/routers/files.py:32,56](), [server/routers/shot_uploads.py:31-35]().

- Unhandled exceptions are caught, logged securely via `logger.exception()` (preventing raw server paths from leaking to clients), and returned as translated internal server errors [server/routers/shot_uploads.py:150-155]().

Sources: [server/routers/files.py:32-58](), [server/routers/shot_uploads.py:31-35,141-155]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.env.example
- frontend/index.html
- frontend/src/branding.ts
- frontend/src/components/layout/PhaseStepper.tsx
- frontend/src/components/layout/StudioLayout.tsx
- frontend/src/components/layout/ToastOverlay.tsx
- frontend/src/components/pages/LoginPage.test.tsx
- frontend/src/components/pages/LoginPage.tsx
- frontend/src/components/pages/NotFoundPage.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/ui/Typewriter.tsx
- frontend/src/css/app.css
- frontend/src/i18n/index.ts
- frontend/src/index.css
- frontend/src/main.tsx
- frontend/src/router.test.tsx
- frontend/src/router.tsx
- frontend/src/test/setup.ts

</details>



The ArcReel frontend is a modern Single Page Application (SPA) built with **React 19** and **TypeScript**. It serves as a comprehensive creative workspace for AI-driven video production, emphasizing real-time feedback, internationalization, and a multi-column "Studio" environment. The architecture is designed to handle complex state transitions—from initial storyboarding to final video composition—while maintaining a persistent connection to the backend via Server-Sent Events (SSE).

### High-Level Tech Stack
| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | React 19 | Component-based UI and hook-driven logic [frontend/src/router.tsx:3-4]() |
| **Routing** | wouter | Lightweight routing with support for nested studio paths [frontend/src/router.tsx:4]() |
| **State** | Zustand | Global stores for auth, project data, and assistant sessions [frontend/src/router.tsx:24-28]() |
| **Styling** | Tailwind CSS 4 | Utility-first styling with custom OKLCH theme variables [frontend/src/index.css:5-81]() |
| **Build Tool** | Vite | Fast HMR and optimized production bundling [frontend/index.html:23]() |

---

### System Overview Diagram

```mermaid
graph TD
    subgraph "Browser SPA"
        Router["AppRoutes (router.tsx)"]
        Layout["StudioLayout (StudioLayout.tsx)"]
        Canvas["StudioCanvasRouter (StudioCanvasRouter.tsx)"]
        Copilot["AgentCopilot (AgentCopilot.tsx)"]
        
        subgraph "Zustand Stores"
            ProjectsStore["useProjectsStore (projects-store.ts)"]
            AuthStore["useAuthStore (auth-store.ts)"]
            AssistantStore["useAssistantStore (assistant-store.ts)"]
            AppStore["useAppStore (app-store.ts)"]
        end
    end

    subgraph "Backend Services"
        ProjectsApi["Projects API (/api/v1/projects)"]
        AgentRuntime["Agent Sessions (/api/v1/agent)"]
    end

    Router --> AuthStore
    Router --> Layout
    Layout --> Canvas
    Layout --> Copilot
    Canvas --> ProjectsStore
    Copilot --> AssistantStore
    ProjectsStore --> ProjectsApi
    AssistantStore --> AgentRuntime
```
**Sources:** [frontend/src/router.tsx:3-36](), [frontend/src/components/layout/StudioLayout.tsx:33-180]()

---

### Core Architectural Pillars

#### 9.1 [Routing, Layout, and UI Shell](#9.1)
The frontend utilizes `wouter` for routing, featuring an `AuthGuard` that protects all `/app` prefixed routes by checking the `isAuthenticated` flag from `useAuthStore` [frontend/src/router.tsx:82-110](). The `StudioLayout` component orchestrates the primary three-column workspace comprising the `AssetSidebar`, the main canvas view, and the resizable AI assistant panel [frontend/src/components/layout/StudioLayout.tsx:33-180](). Global notifications are managed via `ToastOverlay` [frontend/src/router.tsx:15](), [frontend/src/components/layout/ToastOverlay.tsx:29-76]().

For details, see [Routing, Layout, and UI Shell](#9.1).

#### 9.2 [Studio Canvas and Timeline](#9.2)
The heart of the authoring environment is `StudioCanvasRouter`, which dynamically loads overview canvases, timeline editors, shot lists, dialogue editors, and lorebook management views [frontend/src/router.tsx:8](). It synchronizes user actions with project stores and asset sidebars.

For details, see [Studio Canvas and Timeline](#9.2).

#### 9.3 [State Management and Real-time Updates](#9.3)
Global state is organized into modular **Zustand** stores (`app`, `projects`, `tasks`, `usage`, `assistant`, `endpoint-catalog`, `reference-video`, `config-status`). Real-time updates from background generation tasks and assistant streams are bridged into the UI via SSE hooks (`useTaskRefresh`, `useProjectEventsSSE`) [frontend/src/components/layout/StudioLayout.tsx:72-73]().

For details, see [State Management and Real-time Updates](#9.3).

#### 9.4 [Agent Copilot UI](#9.4)
The `AgentCopilot` component provides a conversational interface backed by `useAssistantSession`, supporting streaming content block renderers, tool call inspections, todo lists, and slash command skill pills.

For details, see [Agent Copilot UI](#9.4).

#### 9.5 [Reference-to-Video Editor](#9.5)
The specialized reference-video canvas allows users to manage video units, script plans, batch admission workflows, and entity mentions through the dedicated reference-video store and UI components.

For details, see [Reference-to-Video Editor](#9.5).

#### 9.6 [Internationalization and Onboarding](#9.6)
ArcReel includes a trilingual i18n system (`zh`, `en`, `vi`) powered by `i18next` with on-demand namespace loading via `import.meta.glob` [frontend/src/i18n/index.ts:10-37](). It is coupled with an interactive onboarding tour engine to guide new users.

For details, see [Internationalization and Onboarding](#9.6).

---

### Component Hierarchy and Code Mapping

```mermaid
graph LR
    Main["main.tsx"] --> Router["router.tsx (AppRoutes)"]
    
    subgraph "Pages & Views"
        Router --> ProjPage["ProjectsPage.tsx"]
        Router --> SysConfig["SystemConfigPage.tsx"]
        Router --> StudioSpace["StudioWorkspace (router.tsx)"]
        Router --> Login["LoginPage.tsx"]
    end

    subgraph "Workspace Shell"
        StudioSpace --> Layout["StudioLayout.tsx"]
        Layout --> Sidebar["AssetSidebar.tsx"]
        Layout --> CanvasRouter["StudioCanvasRouter.tsx"]
        Layout --> Copilot["AgentCopilot.tsx"]
    end
```
**Sources:** [frontend/src/router.tsx:3-190](), [frontend/src/components/layout/StudioLayout.tsx:33-180]()

---

### Layering and Styling
The UI adheres to a strict z-index stacking order defined in `UI_LAYERS` to prevent modal, popover, and toast collisions [frontend/src/components/layout/StudioLayout.tsx:24](), [frontend/src/components/layout/ToastOverlay.tsx:55](). Styles are authored using Tailwind CSS 4 with custom OKLCH design tokens [frontend/src/index.css:5-81]().

| Layer Key | Z-Index | Usage |
| :--- | :--- | :--- |
| `assistantLocalPopover` | `z-20` | Copilot-specific tooltips |
| `workspaceFloating` | `z-30` | Floating canvas actions |
| `workspacePopover` | `z-40` | Lorebook detail popovers |
| `modal` | `z-50` | Dialogs and settings modals |
| `toast` | `z-60` | Global status notifications [frontend/src/components/layout/ToastOverlay.tsx:55]() |

**Sources:** [frontend/src/components/layout/StudioLayout.tsx:24](), [frontend/src/components/layout/ToastOverlay.tsx:54-56](), [frontend/src/index.css:5-81]()

---

# Page: Routing, Layout, and UI Shell

# Routing, Layout, and UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/canvas/reference/ReferenceBatchAdmissionDialog.tsx
- frontend/src/components/canvas/reference/batch-outcome.ts
- frontend/src/components/canvas/timeline/ImagePromptEditor.tsx
- frontend/src/components/canvas/timeline/VideoPromptEditor.tsx
- frontend/src/components/layout/ExportScopeDialog.tsx
- frontend/src/components/layout/StudioLayout.tsx
- frontend/src/components/layout/ToastOverlay.tsx
- frontend/src/components/layout/WorkspaceNotificationsDrawer.tsx
- frontend/src/components/pages/LoginPage.test.tsx
- frontend/src/components/pages/LoginPage.tsx
- frontend/src/components/pages/NotFoundPage.tsx
- frontend/src/components/shared/TaskElapsedReadout.tsx
- frontend/src/components/ui/AvatarStack.tsx
- frontend/src/components/ui/ClueStack.tsx
- frontend/src/components/ui/DropdownPill.tsx
- frontend/src/components/workflow/TaskChips.tsx
- frontend/src/components/workflow/WorkflowPanel.test.tsx
- frontend/src/components/workflow/WorkflowPanel.tsx
- frontend/src/components/workflow/action-language.test.ts
- frontend/src/components/workflow/problem-views.ts
- frontend/src/css/app.css
- frontend/src/hooks/useNowTick.ts
- frontend/src/i18n/en/common.ts
- frontend/src/i18n/en/workflow.ts
- frontend/src/i18n/vi/common.ts
- frontend/src/i18n/vi/workflow.ts
- frontend/src/i18n/zh/common.ts
- frontend/src/i18n/zh/workflow.ts
- frontend/src/router.test.tsx
- frontend/src/router.tsx
- frontend/src/types/workflow.ts
- frontend/src/utils/date-format.ts
- frontend/src/utils/task-elapsed.ts
- tests/unit/test_frontend_task_type_i18n.py

</details>



This section documents the frontend navigation architecture, the structural layout components of the Studio workspace, the global UI shell elements (including the workflow panel, notifications drawer, and toasts), shared UI primitives, and global styling conventions.

## 1. Routing Architecture

ArcReel uses `wouter` for lightweight, hook-based routing. The routing logic is centralized in `frontend/src/router.tsx`, which defines the top-level route tree, application-wide singletons, and project data bootstrapping.

### Route Definitions and Guarding
The application routing tree configures several primary modules:
*   Root and app base redirection to projects: `[frontend/src/router.tsx:1-36]()`.
*   `ConfigStatusLoader`: A singleton component mounted at the routing root that checks configuration integrity (such as provider and embedded agent setup) with exponential backoff [frontend/src/router.tsx:47-76]().
*   `AuthGuard`: Intercepts unauthenticated navigation attempts and redirects users to `/login` with an encoded `from` parameter `[frontend/src/router.tsx:82-110]()`.
*   `StudioWorkspace`: Bootstraps individual project views, handles assistant state reset, and manages API read-only mode for demo projects `[frontend/src/router.tsx:116-190]()`.

**Routing and Bootstrapping Code Entity Mapping**
```mermaid
graph TD
    subgraph "RoutingSpace"
        R["AppRoutes (router.tsx)"] --> CG["ConfigStatusLoader"]
        R --> AG["AuthGuard"]
        AG --> SW["StudioWorkspace"]
    end

    subgraph "StoreAndAPI"
        SW --> PS["useProjectsStore (projects-store.ts)"]
        SW --> AS["useAssistantStore (assistant-store.ts)"]
        SW --> API["API.getProject (api.ts)"]
    end

    subgraph "CanvasSpace"
        SW --> SL["StudioLayout (StudioLayout.tsx)"]
        SL --> SCR["StudioCanvasRouter"]
    end
```
Sources: `[frontend/src/router.tsx:47-190]()`, `[frontend/src/components/layout/StudioLayout.tsx:33-180]()`

---

## 2. Studio Layout and UI Shell

The UI shell provides a consistent three-column workspace layout via `StudioLayout` `[frontend/src/components/layout/StudioLayout.tsx:33-180]()`. It coordinates top-level listeners, state sync hooks, and resizable auxiliary panels.

### Layout Components and SSE Integration
`StudioLayout` mounts several global event and repair components:
*   `TaskFailureListener` and `ScriptGenerationNoticeListener` for background generation tasks `[frontend/src/components/layout/StudioLayout.tsx:163-164]()`.
*   `MigrationRepairBanner` for handling backward-incompatible project schemas `[frontend/src/components/layout/StudioLayout.tsx:167]()`.
*   Real-time synchronization hooks: `useTaskRefresh` and `useProjectEventsSSE` are bound to the active project context, skipping execution during demo mode `[frontend/src/components/layout/StudioLayout.tsx:70-73]()`.

### Assistant Panel Resizing
The right-hand AI assistant panel supports drag-to-resize behavior. During drag operations, a `draftWidth` state provides instant frame feedback without flooding the Zustand store `[frontend/src/components/layout/StudioLayout.tsx:51-64]()`. Final widths are committed to local storage via `persistAssistantPanelWidth` upon `mouseup` or `blur` events `[frontend/src/components/layout/StudioLayout.tsx:110-120]()`.

Sources: `[frontend/src/components/layout/StudioLayout.tsx:33-180]()`

---

## 3. Workflow Status and Panel

The production status of episodes and projects is tracked via structured workflow plans rendered through components like `WorkflowPanel` and styled with localized terminology (`frontend/src/i18n/en/workflow.ts`, `zh.ts`, `vi.ts`).

### Workflow Steps and Artifact Currency
Steps track distinct production phases (`step_project_input`, `step_script_plan_content`, `step_storyboard`, `step_video`, etc.) mapped across multiple states (`completed`, `ready`, `active`, `blocked`, `pending`, `skipped`) `[frontend/src/i18n/en/workflow.ts:16-36]()`. 

Artifacts are categorized into currency classifications:
*   `artifact_current`: Matches the current content `[frontend/src/i18n/en/workflow.ts:38]()`.
*   `artifact_stale`: Older than current source content but preserved as usable files `[frontend/src/i18n/en/workflow.ts:39,57]()`.
*   `artifact_missing`: Not yet generated `[frontend/src/i18n/en/workflow.ts:40]()`.
*   `artifact_blocked`: Unable to be read due to filesystem or parse errors `[frontend/src/i18n/en/workflow.ts:41]()`.

Sources: `[frontend/src/i18n/en/workflow.ts:1-131]()`, `[frontend/src/i18n/zh/workflow.ts:1-170]()`, `[frontend/src/i18n/vi/workflow.ts:1-133]()`

---

## 4. Notification and Feedback Systems

The UI shell decouples transient user feedback from persistent logs and workspace alerts.

### ToastOverlay and WorkspaceNotificationsDrawer
*   `ToastOverlay`: Renders ephemeral feedback banners with auto-dismiss timers (`AUTO_DISMISS_MS = 4000`), hover-pause handlers, and tone-specific styling (`info`, `success`, `error`, `warning`) `[frontend/src/components/layout/ToastOverlay.tsx:1-76]()`. It uses UI layer utilities to sit above modal canvases (`z-60`).
*   `WorkspaceNotificationsDrawer`: Manages persistent alerts and deep-links users directly to target items using store triggers.

**Export and Notification Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant GH as "GlobalHeader"
    participant TO as "ToastOverlay"
    participant WND as "WorkspaceNotificationsDrawer"
    participant Store as "useAppStore"

    User->>GH: Trigger Action / Export
    GH->>Store: pushToast(text, tone)
    Store-->>TO: Render Banner
    Note over TO: Auto-dismisses after 4s<br/>Pauses on hover
    User->>GH: Open Notifications
    GH->>WND: Toggle Drawer Visibility
    User->>WND: Click Notification Item
    WND->>Store: triggerScrollTo(targetId)
    Store->>WND: Close Drawer & Navigate
```
Sources: `[frontend/src/components/layout/ToastOverlay.tsx:1-76]`, `[frontend/src/stores/app-store.ts]()`

---

## 5. Shared UI Primitives and Styling Conventions

### Shared Primitives
*   `AvatarStack`: Handles asset avatar presentation for entities like characters and props, displaying overlapping thumbnails with overflow counters (`maxShow`) resolved via asset helper utilities `[frontend/src/components/ui/AvatarStack.tsx:1-42]()`.

### Styling Conventions
Global application themes are governed by `frontend/src/css/app.css` using utility tokens and CSS variables:
*   `.app-shell`: Applies a composite radial and linear gradient background with fixed attachment to prevent transparency bugs `[frontend/src/css/app.css:16-22]`.
*   Panel styling: Uses `backdrop-filter: blur()` alongside custom hairline borders to enforce a glassmorphic aesthetic (`.app-panel`, `.app-panel-strong`, `.app-sidebar`) `[frontend/src/css/app.css:36-54]`.
*   Animations: Defines keyframe transitions like `slide-down` and `fadeIn` for toasts and overlays, honoring `prefers-reduced-motion` settings `[frontend/src/css/app.css:80-104]`.

Sources: `[frontend/src/components/ui/AvatarStack.tsx:1-42]()`, `[frontend/src/css/app.css:1-188]()`

---

# Page: Studio Canvas and Timeline

# Studio Canvas and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/canvas/StudioCanvasRouter.test.tsx
- frontend/src/components/canvas/StudioCanvasRouter.tsx
- frontend/src/components/canvas/lorebook/CharacterCard.test.tsx
- frontend/src/components/canvas/lorebook/CharacterCard.tsx
- frontend/src/components/canvas/lorebook/ProductCard.test.tsx
- frontend/src/components/canvas/lorebook/ProductCard.tsx
- frontend/src/components/canvas/lorebook/PropCard.test.tsx
- frontend/src/components/canvas/lorebook/PropCard.tsx
- frontend/src/components/canvas/lorebook/SceneCard.test.tsx
- frontend/src/components/canvas/lorebook/SceneCard.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.tsx
- frontend/src/components/canvas/timeline/ShotDetail.pending-prompt.test.tsx
- frontend/src/components/canvas/timeline/ShotDetail.prompt-form.test.tsx
- frontend/src/components/canvas/timeline/ShotDetail.tsx
- frontend/src/components/canvas/timeline/ShotList.ad.test.tsx
- frontend/src/components/canvas/timeline/ShotList.pending-authoring.test.tsx
- frontend/src/components/canvas/timeline/ShotList.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.test.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.tsx
- frontend/src/components/layout/AssetSidebar.tsx
- frontend/src/components/shared/PromptPreviewButton.test.tsx
- frontend/src/components/shared/PromptPreviewButton.tsx
- frontend/src/hooks/useModelCapabilities.test.tsx
- frontend/src/hooks/useModelCapabilities.ts
- frontend/src/i18n/en/assets.ts
- frontend/src/i18n/vi/assets.ts
- frontend/src/i18n/zh/assets.ts
- frontend/src/test/factories.ts
- frontend/src/types/project.ts
- frontend/src/types/reference-video.ts
- frontend/src/types/script.ts
- tests/integration/server/routers/test_reference_videos_router.py

</details>



The Studio Canvas and Timeline represent the primary creative workspace of ArcReel. This subsystem orchestrates the transition from raw script data to visual assets, providing a multi-view interface for managing project overview, character/clue lorebooks, and the sequential production timeline. It includes several integrated components:
- `StudioCanvasRouter` for routing between different canvas views.
- `OverviewCanvas` for project metadata and style reference.
- `TimelineCanvas` with `ShotList`, `ShotDetail`, and dialogue editors.
- Reference video editing with the `ReferenceVideoCanvas`.
- Lorebook cards for characters, scenes, props, and products.
- Asset sidebar and preview components.
- A version time machine for artifact rollback.

---

## Studio Workspace Routing

The main routing and view selection for the studio workspace is controlled by the `StudioCanvasRouter` component. It consumes project state from the `useProjectsStore` Zustand store to determine the current project context, content mode, and user permissions.

`StudioCanvasRouter` maps URL nested paths under `/app/projects/:projectName` to proper canvas views that correspond to different aspects of the project:

| Route Path                     | Component              | Purpose                                                       |
|-------------------------------|------------------------|---------------------------------------------------------------|
| `/`                           | `OverviewCanvas`       | Displays project overview, synopsis, style guides, and uploads.|
| `/characters`                 | `CharactersPage`       | Management and visualization of character assets.             |
| `/scenes`                     | `ScenesPage`           | Management of scene/location assets.                           |
| `/props`                      | `PropsPage`            | Management of props and key objects.                           |
| `/products`                   | `ProductsPage`         | Management of product/brand assets (ads mode).                 |
| `/episodes/:episodeId`        | `TimelineCanvas`       | Main timeline interface for editing segments/scenes/shots.    |
| `/reference-video`            | `ReferenceVideoCanvas` | Reference-to-video unit level editing and generation.         |
| `/source/:file`               | `SourceFileViewer`     | View uploaded source documents raw text.                       |
| `/grid`                      | `GridImageToVideoCanvas`| Grid storyboard generation and video stitching.               |

The router integrates multiple enqueuing actions for asset generation (storyboard, video, narration, grid) and watches resource busy states to disable commands when tasks are running. It also queries model capabilities and project content mode to conditionally enable feature sets.

```mermaid
graph LR
    SCR[StudioCanvasRouter]
    Overview[OverviewCanvas] --> SCR
    Characters[CharactersPage] --> SCR
    Scenes[ScenesPage] --> SCR
    Props[PropsPage] --> SCR
    Products[ProductsPage] --> SCR
    Timeline[TimelineCanvas] --> SCR
    RefVideo[ReferenceVideoCanvas] --> SCR
    SourceViewer[SourceFileViewer] --> SCR
    GridCanvas[GridImageToVideoCanvas] --> SCR
```

**Key implementation notes:**
- Enqueuing generation tasks are triggered by callbacks within `StudioCanvasRouter` that invoke API methods or dispatch generation actions.
- Capability checking via `useModelCapabilities` is integral for enabling or disabling timeline editing operations.
- Generating resource IDs from Zustand task stores provide loading signals.
- Demo mode (`useDemoWorkbench`) disables generation capabilities and enforces read-only states.
- Metadata (like episode scripts and scripts per content mode) are read from `useProjectsStore`.

Sources: [frontend/src/components/canvas/StudioCanvasRouter.tsx:1-166]()  
---

## Overview Canvas

The `OverviewCanvas` acts as the project's center for setting metadata and style references and managing source document ingestion:

- **Style and Synopsis**: Users can trigger style generation with `API.generateOverview`, which updates project synopsis and overview data.
- **Source Documents Upload**: Upload workflows handle conflict resolution by prompting the user to rename or replace files, maintaining consistency in the project's source directory.
- **Cost Tracking**: API usage cost is displayed on a per-project and per-episode basis using the `useCostStore` hooks.
- **Initial Project State**: If no overview or episodes exist, the `WelcomeCanvas` guides the user through an initial upload and analysis phase.

```mermaid
sequenceDiagram
    participant User
    participant OverviewCanvas
    participant API
    participant ProjectStore

    User->>OverviewCanvas: Upload source file
    OverviewCanvas->>User: Show ConflictModal if needed
    User->>OverviewCanvas: Confirm Replace/Rename
    OverviewCanvas->>API: Upload file
    API-->>OverviewCanvas: Upload success
    OverviewCanvas->>ProjectStore: Refresh project data
    User->>OverviewCanvas: Click generate style
    OverviewCanvas->>API: generateOverview request
    API-->>OverviewCanvas: Return updated overview
    OverviewCanvas->>ProjectStore: Update synopsis and style
```

Sources: [frontend/src/components/canvas/OverviewCanvas.tsx:16-40](), [frontend/src/components/canvas/WelcomeCanvas.tsx:13-20](), [server/routers/projects.py:203-220]()  
---

## Timeline and Segment Management

The `TimelineCanvas` is the primary production interface presenting a sequential timeline of script segments/scenes/shots for editing, previewing, and generating assets.

### Data Flow: Script to Canvas

The timeline renders content based on the project’s script in episodes. The script's content mode (narration, drama, ad) dictates the type of segments shown (segments, scenes, shots).

```mermaid
graph TD
    subgraph "Backend Space (server/routers/projects.py)"
        PM[ProjectManager]
        SR[ScriptReviewState]
        EP[Episode Script JSON]
    end

    subgraph "Frontend Space (frontend/src/components/canvas/timeline/)"
        TC[TimelineCanvas]
        SL[ShotList]
        SD[ShotDetail]
        VTM[VersionTimeMachine]
        DE[DialogueEditor]
    end

    PM --> SR
    SR --> EP
    EP --> TC
    TC --> SL
    SL --> SD
    SD --> DE
    SD --> VTM
```

### TimelineCanvas Features:

- Provides tabs for preprocessing (script plan) and timeline editing if drafts exist.
- Supports editing prompt fields, duration adjustment, navigation between segments.
- Tracks generation status for storyboard, video, narration per segment.
- Integrates with version rollback UI (`VersionTimeMachine`).
- Supports segment insertion, deletion, and shot reordering (especially for ad mode).
- Performs capability-based filtering on prompt durations to prevent invalid generation requests.
- Auto-updates cost and task state via hooks.

### ShotDetail

`ShotDetail` is a subcomponent that presents detailed editing capabilities for a single segment or shot, including:

- Editors for `ImagePrompt` and `VideoPrompt` structured inputs.
- Dialogue editor for drama scenes.
- Duration pickers respecting model-provided duration options.
- Asset generation buttons with status badges.
- Restore versions buttons driven by `VersionTimeMachine`.

The component ensures editing states sync with upstream project store, supports promises for update calls, and provides UI blocking during ongoing generation.

Sources: [frontend/src/components/canvas/timeline/TimelineCanvas.tsx:1-181](), [frontend/src/components/canvas/timeline/ShotDetail.tsx:1-183]()  
---

## Version Time Machine

The `VersionTimeMachine` component allows users to view and rollback to historical versions of assets such as prompts or video clips. It operates based on the project `versions/` directory containing time-stamped versions.

- Users can preview older versions via thumbnails or metadata.
- The rollback invokes `API.restoreVersion`, which syncs project metadata and triggers project refreshes.
- The backend then invalidates caches and updates project state with the correct asset references.
- This mechanism is crucial for safely managing edited prompt histories and recovering prior asset states.

Sources: [frontend/src/components/canvas/timeline/VersionTimeMachine.tsx:1-25](), [server/routers/versions.py:118-194]()  
---

## Reference Video Canvas and Units

The `ReferenceVideoCanvas` manages the reference-to-video production mode, focusing on small "units"—discrete video clips derived from script text.

- Units are simple objects with `unit_id`, free-form text (the true source of content), duration, and generated asset metadata.
- Units are listed, created, modified, and deleted within the canvas.
- The body text supports mention linking to project assets (`@[角色]` etc.) and uses the inline mention picker with tokenized highlights.
- Units can be edited live with optimistic UI updates and back-end syncing.
- Duration options follow model capability declarations, and TTS delivery vs post-production narration modes are selectable.
- Unit generation dispatches asynchronous tasks to produce video clips.
- The system ensures units are never created with empty text and rejects old client requests embedding incompatible reference lists.

```mermaid
graph TD
    RVCanvas[ReferenceVideoCanvas]
    UnitList[UnitList]
    UnitCard[ReferenceVideoCard]
    MentionPicker[MentionPicker]
    ProjectsStore[useProjectsStore]
    TasksStore[useTasksStore]
    API[API]

    RVCanvas --> UnitList
    UnitList --> UnitCard
    UnitCard --> MentionPicker

    UnitCard --> ProjectsStore
    RVCanvas --> TasksStore
    RVCanvas --> API
```

Key hooks used:
- `useReferenceVideoStore` maintains the unit list state.
- `useActiveResourceIds` tracks running units to block concurrent edits.
- `useAppStore` used for toast notifications on errors.

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:1-195](), [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:1-180](), [frontend/src/components/canvas/reference/ReferenceVideoCanvas.test.tsx:1-169]()  
---

## Lorebook Cards and Asset Sidebar

The ArcReel lorebook is a metadata and asset inventory system for project entities like characters, scenes, props, and products. Each entity type has a card component (e.g., `CharacterCard`) that shows visual references and metadata.

- Lorebook cards visually reflect generation loading state when assets are being generated.
- Assets are managed via the lorebook pages that route under `/characters`, `/scenes`, `/props`, and `/products`.
- The `AssetSidebar` component aggregates displayed assets and provides editing/searching capabilities.
- Inter-entity referencing is surfaced and editable (e.g., segment references to characters).
- Entities include support for derivatives (character skins), voice styles, and reference images/audio.

Sources: [frontend/src/components/canvas/lorebook/CharacterCard.tsx:1-50](), [frontend/src/components/layout/AssetSidebar.tsx:1-85](), [frontend/src/components/canvas/StudioCanvasRouter.tsx:100-125](), [server/routers/characters.py:1-7]()  
---

## Preview Components and Utilities

### PreviewableImageFrame

A reusable component used widely across the Studio to display images in a full-screen lightbox with zoom and pan capabilities. It supports stepping through sequences for storyboards and grid frames.

### Dialogues and Prompt Preview

- Dialogues are managed through editors like `DialogueListEditor` and `UtteranceListEditor` within timeline shot details.
- `PromptPreviewButton` is provided to generate and preview rendered prompts.

### ArchiveDiagnosticsDialog

Used during project export/import cycles, it displays validation results for project integrity and migration completeness, with categories for blocking issues, auto-fixed problems, and warnings.

Sources: [frontend/src/components/ui/PreviewableImageFrame.tsx:1-30](), [frontend/src/components/canvas/timeline/ShotDetail.tsx:30-40](), [server/routers/projects.py:176-190]()  
---

## Real-time Updates and SSE Synchronization

The studio workspace stays synchronized with backend project state changes via Server-Sent Events (SSE):

- `useProjectEventsSSE` hook subscribes to project event streams.
- Project change events trigger entity invalidations, project data refreshes, and UI updates.
- Caching is synchronized using asset fingerprint timestamps.
- Notification priorities for different events ensure user notification UX is coherent (e.g. generation complete, character asset updated).
- SSE hooks feed updates down to stores like `useProjectsStore` and trigger re-renders of canvases.

```mermaid
graph LR
    PM["ProjectManager (server)"]
    PES["openProjectEventStream (server)"]
    SSE["useProjectEventsSSE (client)"]
    PS["useProjectsStore"]
    AS["useAppStore"]

    PM --> PES
    PES --> SSE
    SSE --> PS
    SSE --> AS
    PS --> TC["TimelineCanvas"]
    SSE --> Overview["OverviewCanvas"]
```

Sources: [server/routers/projects.py:49-51](), [frontend/src/hooks/useProjectEventsSSE.ts:22-43](), [frontend/src/hooks/useProjectEventsSSE.ts:166-188]()  
---

# Summary Diagram of Natural Language Components to Code Entities

```mermaid
graph TD
    NL1["Studio Canvas and Timeline"]
    NL2["Overview / Metadata Management"]
    NL3["Timeline and Segment Editing"]
    NL4["Reference-to-Video Units"]
    NL5["Lorebook and Asset Management"]
    NL6["Preview & Diagnostics"]
    NL7["Real-time Event Sync (SSE)"]

    CE1["StudioCanvasRouter (frontend/src/components/canvas/StudioCanvasRouter.tsx)"]
    CE2["OverviewCanvas (frontend/src/components/canvas/OverviewCanvas.tsx)"]
    CE3["TimelineCanvas (frontend/src/components/canvas/timeline/TimelineCanvas.tsx)"]
    CE4["ShotDetail (frontend/src/components/canvas/timeline/ShotDetail.tsx)"]
    CE5["ReferenceVideoCanvas (frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx)"]
    CE6["CharacterCard / Lorebook (frontend/src/components/canvas/lorebook/*.tsx)"]
    CE7["PreviewableImageFrame (frontend/src/components/ui/PreviewableImageFrame.tsx)"]
    CE8["useProjectEventsSSE (frontend/src/hooks/useProjectEventsSSE.ts)"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL3 --> CE4
    NL4 --> CE5
    NL5 --> CE6
    NL6 --> CE7
    NL7 --> CE8
```

# Natural Language Studio Subsystems Bridged to Major Code Modules

```mermaid
graph LR
    StudioCanvasRouter["StudioCanvasRouter (main entry)"]
    ProjectStore["useProjectsStore (Zustand Project State)"]
    TasksStore["useTasksStore / useActiveResourceIds (Task State)"]
    APIClient["API (frontend/src/api)"]
    GenerationActions["generation actions (enqueueVideo, enqueueNarration, etc.)"]

    StudioCanvasRouter --> ProjectStore
    StudioCanvasRouter --> TasksStore
    StudioCanvasRouter --> GenerationActions
    GenerationActions --> APIClient
```

---

This completes the detailed coverage of the Studio Canvas and Timeline subsystems in ArcReel.  
All components cooperate through consistent project state, real-time event streaming, and well-defined API interfaces to deliver a seamless creative workflow for AI video production.

---

# References

- frontend/src/components/canvas/StudioCanvasRouter.tsx:1-166  
- frontend/src/components/canvas/OverviewCanvas.tsx:16-40  
- frontend/src/components/canvas/TimelineCanvas.tsx:1-181  
- frontend/src/components/canvas/timeline/ShotDetail.tsx:1-183  
- frontend/src/components/canvas/timeline/VersionTimeMachine.tsx:1-25  
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:1-195  
- frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:1-180  
- frontend/src/components/ui/PreviewableImageFrame.tsx:1-30  
- frontend/src/hooks/useProjectEventsSSE.ts:22-43,166-188  
- server/routers/projects.py:49-51,176-220  
- server/routers/versions.py:118-194  
- server/routers/characters.py:1-16

---

# Page: State Management and Real-time Updates

# State Management and Real-time Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/rules/frontend-async-race.md
- .claude/rules/frontend-ui-conventions.md
- .claude/rules/onboarding-anchors.md
- frontend/src/actions/generation.test.ts
- frontend/src/actions/generation.ts
- frontend/src/components/canvas/grid/GridImageToVideoCanvas.tsx
- frontend/src/components/canvas/lorebook/assetBusyGuard.ts
- frontend/src/components/canvas/timeline/GridPreviewPanel.test.tsx
- frontend/src/components/canvas/timeline/GridPreviewPanel.tsx
- frontend/src/components/canvas/timeline/ImageEditButton.test.tsx
- frontend/src/components/canvas/timeline/ImageEditButton.tsx
- frontend/src/hooks/useProjectEventsSSE.test.tsx
- frontend/src/hooks/useProjectEventsSSE.ts
- frontend/src/hooks/useTaskFailureNotifications.test.tsx
- frontend/src/hooks/useTaskFailureNotifications.ts
- frontend/src/hooks/useTaskRefresh.test.tsx
- frontend/src/hooks/useTaskRefresh.ts
- frontend/src/stores/app-store.ts
- frontend/src/stores/projects-store.test.ts
- frontend/src/stores/projects-store.ts
- frontend/src/stores/stores.test.ts
- frontend/src/stores/tasks-store.test.ts
- frontend/src/stores/tasks-store.ts
- frontend/src/types/workspace.ts
- frontend/src/utils/project-changes.test.ts
- frontend/src/utils/project-changes.ts
- frontend/src/utils/task-target.test.ts
- frontend/src/utils/task-target.ts

</details>



This page documents the state management architecture of ArcReel's React 19 SPA, powered by **Zustand** [frontend/src/stores/app-store.ts:1](), and the real-time synchronization mechanisms driven by Server-Sent Events (SSE) and polling hooks [frontend/src/hooks/useProjectEventsSSE.ts:1](), along with mandatory frontend asynchronous race conventions [file:.claude/rules/frontend-async-race.md:1]().

---

## 1. Store Architecture & Domain Partitioning

The frontend state is partitioned into specialized Zustand stores to minimize re-renders, isolate functional domains, and prevent cross-cutting data contamination.

| Store Name | Primary Domain & Purpose | Key State Slices & Actions |
| :--- | :--- | :--- |
| `useAppStore` | Global UI orchestration, cache invalidation, toasts, and focus context [frontend/src/stores/app-store.ts:71-130](). | `scrollTarget`, `entityRevisions`, `workspaceNotifications`, `invalidateEntities()` [frontend/src/stores/app-store.ts:71-130]() |
| `useProjectsStore` | Project metadata, active project loading, and script caches [frontend/src/stores/stores.test.ts:158-187](). | `currentProjectName`, `currentProjectData`, `setCurrentProject()`, `refreshProject()` [frontend/src/stores/stores.test.ts:158-187]() |
| `useTasksStore` | Generation queue tracking, stats, resource occupancy, and optimistic handles [frontend/src/stores/tasks-store.ts:60-94](). | `tasks`, `stats`, `optimisticActive`, `refreshTasks()`, `beginOptimisticActive()` [frontend/src/stores/tasks-store.ts:60-94]() |
| `useAssistantStore` | Assistant session lifecycle, tool activity, and message streams [frontend/src/stores/stores.test.ts:189-195](). | `sessions`, `activeSessionId`, `messages`, `setSessions()` [frontend/src/stores/stores.test.ts:189-195]() |
| `useCostStore` | API consumption accounting, cost records, and currency settings [frontend/src/hooks/useProjectEventsSSE.ts:8](). | Cost metrics, spend summaries, currency configuration. |
| `useConfigStatusStore` | System readiness monitoring and configuration gaps (missing API keys/providers) [frontend/src/stores/config-status-store.ts:1-13](). | `issues`, `refresh()`, checks for video/image/text providers [frontend/src/stores/config-status-store.ts:9-76]() |
| `useReferenceVideoStore` | Reference-to-video workflow state, unit caching per project and episode [frontend/src/stores/reference-video-store.ts:1-116](). | `unitsByEpisode`, `loadUnits()`, `addUnit()`, `patchUnit()`, `deleteUnit()` [frontend/src/stores/reference-video-store.ts:31-102]() |
| `useUsageHeaderStore` | Global usage header tracking and cost counters [frontend/src/hooks/useProjectEventsSSE.ts:10](). | Live usage telemetry and header badges. |

### Data Flow: Natural Language to Code Entity Space

The following diagram bridges user actions and backend events to the Zustand store layer and UI components.

**State Update Pipeline**
```mermaid
graph TD
    subgraph "Backend Space"
        API_REST["API Client (frontend/src/api.ts)"]
        SSE_PROJ["Project Events SSE (FastAPI server/routers/projects.py)"]
        SSE_TASK["Tasks Polling (server/routers/tasks.py)"]
    end

    subgraph "State Management Layer"
        APS["useAppStore (frontend/src/stores/app-store.ts)"]
        PJS["useProjectsStore (frontend/src/stores/projects-store.ts)"]
        TKS["useTasksStore (frontend/src/stores/tasks-store.ts)"]
        CSS["useConfigStatusStore (frontend/src/stores/config-status-store.ts)"]
    end

    subgraph "UI Component Space"
        StudioCanvas["StudioCanvasRouter"]
        Timeline["TimelineCanvas"]
        TaskHud["TaskHud"]
        ConfigTab["SystemConfigPage"]
    end

    SSE_PROJ -- "Entity Change Hint" --> APS
    APS -- "invalidateEntities()" --> APS
    APS -- "Trigger Refresh" --> PJS
    PJS -- "API.getProject()" --> API_REST
    
    SSE_TASK -- "poll()" --> TKS
    TKS -- "API.listTasks()" --> API_REST
    
    APS -- "entityRevisions" --> StudioCanvas
    PJS -- "currentProjectData" --> Timeline
    TKS -- "tasks / stats" --> TaskHud

    ConfigTab -- "API.updateSystemConfig()" --> API_REST
    API_REST -- "Success" --> CSS
    CSS -- "refresh()" --> API_REST
```
**Sources:** [frontend/src/stores/stores.test.ts:41-137](), [frontend/src/hooks/useProjectEventsSSE.ts:166-188](), [frontend/src/stores/config-status-store.ts:105-114]()

---

## 2. Real-time Synchronization (SSE & Polling)

ArcReel employs a hybrid real-time architecture: **Server-Sent Events (SSE)** for project structural changes and high-frequency polling for task queues.

### useProjectEventsSSE
The `useProjectEventsSSE` hook connects to `/api/v1/projects/{projectName}/events/stream` [frontend/src/hooks/useProjectEventsSSE.ts:1](). It processes project change batches (`ProjectChangeBatchPayload`), manages focus navigation, and triggers project refreshes [frontend/src/hooks/useProjectEventsSSE.ts:139-204]().

1. **Batch Reception**: Receives changes via `onChanges` callback (`character:updated`, `video_ready`, `reference_unit:created`, etc.) [frontend/src/hooks/useProjectEventsSSE.ts:110-135]().
2. **Project Refresh**: Dispatches `refreshProject()` to update the local store with fresh data from disk [frontend/src/hooks/useProjectEventsSSE.ts:193-204]().
3. **Workspace Notifications**: Groups changes by entity type and action, pushing human-readable notifications (`formatGroupedNotificationText`) into the app store [frontend/src/utils/project-changes.ts:37-164]().
4. **Auto-Focus & Scrolling**: If changes include focus metadata (`anchor_type` and `anchor_id`), it triggers `triggerScrollTo` to navigate and highlight elements in the timeline or asset sidebars [frontend/src/hooks/useProjectEventsSSE.ts:167-181]().

### Tasks Polling and Optimistic Occupancy
To prevent WebSocket exhaustion under HTTP/1.1 limits, task monitoring relies on a robust polling hook (`useTaskRefresh`) coupled with `useTasksStore` [frontend/src/stores/tasks-store.ts:1-94]().

* **Resource Occupancy & Mutexes**: `isResourceBusy` checks if characters, scenes, props, or storyboards have active tasks (`queued` or `running`), preventing concurrent conflicting operations [frontend/src/stores/tasks-store.ts:18-33]().
* **Optimistic Handles**: `beginOptimisticActive` issues an optimistic lease handle *before* network requests settle, preventing race windows during user-initiated generation clicks [frontend/src/stores/tasks-store.ts:55-88]().

**Task Polling & State Flow**
```mermaid
sequenceDiagram
    participant Hook as useTaskRefresh (frontend/src/hooks/useTaskRefresh.ts)
    participant API as API Client (frontend/src/api.ts)
    participant Store as useTasksStore (frontend/src/stores/tasks-store.ts)
    participant Srv as FastAPI (server/routers/tasks.py)

    Hook->>Hook: setInterval (3000ms)
    Hook->>API: listTasks(projectName)
    API->>Srv: GET /api/v1/tasks
    Srv-->>API: { items: TaskItem[], total: N, ... }
    Hook->>API: getTaskStats(projectName)
    API->>Srv: GET /api/v1/tasks/stats
    Srv-->>API: { stats: { running: X, queued: Y, ... } }
    API-->>Hook: Results
    Hook->>Store: setTasks(items)
    Hook->>Store: setStats(stats)
```
**Sources:** [frontend/src/stores/tasks-store.ts:60-94](), [frontend/src/hooks/useProjectEventsSSE.ts:139-204](), [frontend/src/utils/project-changes.ts:37-164]()

---

## 3. Async Race Conventions & Concurrency Control

To prevent stale closures, race conditions, and out-of-order writes in asynchronous workflows, the frontend adheres to strict concurrency patterns defined in core repository rules [file:.claude/rules/frontend-async-race.md:1]().

### AbortSignal Propagation
When asynchronous operations cross function boundaries (e.g., effects calling loaders, or dependent API calls), cancellations are propagated via `AbortSignal`:
* API client methods accept `options?: { signal?: AbortSignal }` and pass them directly to `fetch` [file:.claude/rules/frontend-async-race.md:14]().
* Non-network checkpoints (such as store writes or SSE streams) explicitly check `signal.aborted` [file:.claude/rules/frontend-async-race.md:15]().
* Controllers are rotated per lifecycle boundary (e.g., switching projects or sessions) so slow responses from a previous context never overwrite current state [file:.claude/rules/frontend-async-race.md:16]().

### Store Action In-Flight Merging
When multiple entry points trigger refreshes for the same data entity concurrently, the logic is consolidated inside store actions (e.g., `refreshProject` in `projects-store.ts` or `refreshTasks` in `tasks-store.ts`) [file:.claude/rules/frontend-async-race.md:28](). 
* If a refresh is already in flight, subsequent calls are queued to run *after* the active one completes [file:.claude/rules/frontend-async-race.md:30]().
* Callers resolve independently for their specific round, preventing older responses from overwriting newer database states [file:.claude/rules/frontend-async-race.md:30]().

### Hook Function-Type Options
Custom hooks receiving function-type options (such as callbacks or selectors) require stable references (`useCallback` or module-level functions) and list them explicitly in internal effect dependency arrays. Storing callbacks in mutable refs to bypass dependency warnings is strictly prohibited, as it silently masks stale state closures [file:.claude/rules/frontend-async-race.md:24-26]().

**Sources:** [file:.claude/rules/frontend-async-race.md:1-42](), [frontend/src/stores/tasks-store.ts:198-210]()

---

## 4. Entity Invalidation & Cache Management Pattern

Components bypass browser caching for generated media (images, videos, audio) and trigger re-fetches using version counters maintained in `useAppStore` [frontend/src/stores/app-store.ts:113-130]().

| Invalidation Key / Signal | Store Method | Scope & Purpose |
| :--- | :--- | :--- |
| `entityRevisions` | `invalidateEntities(keys[])` | Increments version numbers for specific entities (`character:hero`, `segment:S1`) to bust image/video src query parameters [frontend/src/stores/app-store.ts:125-129](). |
| `gridsRevision` | `invalidateGrids()` | Triggered on `grid_ready` SSE events, causing grid components to reload multi-frame canvases [frontend/src/stores/app-store.ts:116-118](). |
| `referenceVideoUnitsRevision` | `invalidateReferenceVideoUnits()` | Incremented when reference-video background tasks complete, updating the reference canvas automatically [frontend/src/stores/app-store.ts:120-123](). |
| `sourceFilesVersion` | `invalidateSourceFiles()` | Incremented when raw source files or novels are uploaded/normalized [frontend/src/stores/app-store.ts:113-114](). |

**Sources:** [frontend/src/stores/app-store.ts:113-130](), [frontend/src/hooks/useProjectEventsSSE.ts:139-204]()

---

# Page: Agent Copilot UI

# Agent Copilot UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/copilot/AgentCopilot.test.tsx
- frontend/src/components/copilot/AgentCopilot.tsx
- frontend/src/components/copilot/TodoListPanel.test.tsx
- frontend/src/components/copilot/TodoListPanel.tsx
- frontend/src/components/copilot/chat/ChatMessage.tsx
- frontend/src/components/copilot/chat/ContentBlockRenderer.tsx
- frontend/src/components/copilot/chat/MessageRow.test.tsx
- frontend/src/components/copilot/chat/MessageRow.tsx
- frontend/src/components/copilot/chat/ToolCallWithResult.test.tsx
- frontend/src/components/copilot/chat/ToolCallWithResult.tsx
- frontend/src/components/copilot/chat/utils.test.ts
- frontend/src/components/copilot/chat/utils.ts
- frontend/src/hooks/useAssistantSession.test.tsx
- frontend/src/hooks/useAssistantSession.ts
- frontend/src/types/assistant.ts
- server/agent_runtime/turn_schema.py

</details>



The Agent Copilot is the primary interface for interacting with the AI Agent in ArcReel. It provides a real-time, SSE-driven chat environment where users can trigger automated workflows, monitor task progress, manage project-specific AI interactions, edit messages in-place, and execute slash commands or skill pills.

## Purpose and Scope

This page documents the architecture, state management, and component breakdown of the Agent Copilot UI within the React single-page application (SPA). It covers session synchronization via `useAssistantSession`, message rendering through `MessageRow`, `ChatMessage`, and `ContentBlockRenderer`, tool call inspection via `ToolCallWithResult`, workflow status tracking via `TodoListPanel`, and command entry mechanisms.

Sources: [frontend/src/components/copilot/AgentCopilot.tsx:1-164](), [frontend/src/hooks/useAssistantSession.ts:1-176](), [frontend/src/components/copilot/chat/ChatMessage.tsx:1-98]()

---

## Copilot Architecture and Session Management

The Copilot UI synchronizes local state with the backend `AssistantService` via Server-Sent Events (SSE) and Zustand stores.

### State Management via `useAssistantStore` and `useAssistantSession`

1. **`useAssistantStore`**: Manages session metadata (`sessions`, `currentSessionId`), message turns (`turns`), live streaming state (`draftTurn`), pending user questions (`pendingQuestion`), and skill inventories (`skills`) [frontend/src/types/assistant.ts:12-181]().
2. **`useAssistantSession`**: A custom React hook responsible for establishing and maintaining the SSE entry stream (`API.openAssistantEntriesStream`), performing cold reads (`API.listAssistantEntries`), managing abortion controllers (`loadAbortRef`, `projectAbortRef`), handling idempotency keys for message sending, and supporting session switching, deletion, and branch forking [frontend/src/hooks/useAssistantSession.ts:1-176]().
3. **`AgentCopilot`**: The root component rendering the header session selector, main chat scroll area (`MessageRow`), input textarea with image attachment handling (`useImageAttachments`), and contextual overlays [frontend/src/components/copilot/AgentCopilot.tsx:1-164]().

Sources: [frontend/src/components/copilot/AgentCopilot.tsx:1-164](), [frontend/src/hooks/useAssistantSession.ts:1-176](), [frontend/src/types/assistant.ts:1-181]()

---

## Chat Rendering Engine

The agent returns a complex stream of content blocks. The rendering pipeline normalizes blocks and dispatches them to specialized components.

### Component Hierarchy and Dispatching

* **`ChatMessage`**: Renders full conversation turns (`user`, `assistant`, or `system`), normalizes raw content via `normalizeContent`, and applies role-based styling [frontend/src/components/copilot/chat/ChatMessage.tsx:27-98]().
* **`MessageRow`**: Wraps `ChatMessage` with an action hover row providing timestamp display, copy utilities, and an in-place edit button for eligible user turns (`canEditUserTurn`) [frontend/src/components/copilot/chat/MessageRow.tsx:50-117]().
* **`ContentBlockRenderer`**: Dispatches individual `ContentBlock` structures to specialized sub-renderers based on their `type` field [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:36-130]().

### Supported Content Block Types

| Block Type | Component / Renderer | Description |
| :--- | :--- | :--- |
| `text` | `TextBlock` | Markdown rendering of agent text responses [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:47-48]() |
| `thinking` | `ThinkingBlock` | Collapsible section for internal agent reasoning chains [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:85-92]() |
| `tool_use` | `ToolCallWithResult` / `SubagentCard` / `SkillChip` | Displays tool names, input parameters, and execution results [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:50-70]() |
| `tool_result` | `StandaloneToolResult` | Fallback view for standalone tool results [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:72-74]() |
| `skill_invocation` | `SkillChip` | Renders invoked skills with name and argument pills [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:76-83]() |
| `task_progress` | `TaskProgressBlock` | In-place updated task state for long-running jobs [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:94-100]() |
| `interrupt_notice` | `InterruptNoticeBlock` | Inline warning indicating user interruption [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:102-103]() |
| `question_answer` | `QuestionAnswerBlock` | Structured display of `AskUserQuestion` answers [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:105-106]() |
| `agent_failure` | `AgentFailureCard` | Structured observation card for agent startup or turn failures [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:108-109]() |
| `image` | `ChatImageBlock` | Base64 image payload renderer with lightbox support [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:111-120]() |

Sources: [frontend/src/components/copilot/chat/ChatMessage.tsx:27-98](), [frontend/src/components/copilot/chat/MessageRow.tsx:50-117](), [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:36-130](), [frontend/src/types/assistant.ts:28-69]()

---

## Workflow Panels, Slash Commands, and Skill Pills

### TodoListPanel
The `TodoListPanel` component renders active project to-do items, displaying their execution state (`pending`, `in_progress`, `completed`) and active workflow form [frontend/src/types/assistant.ts:177-181]().

### Slash Commands and Skill Pills
* **`SlashCommandMenu`**: Triggered by typing `/` in the message input [frontend/src/components/copilot/AgentCopilot.tsx:16-17](). It exposes available agent skills filtered by project or user scope [frontend/src/types/assistant.ts:168-175]().
* **Skill Pills**: Rendered via `SkillChip` when an agent invokes a skill or tool, displaying the skill identifier, arguments, and execution status (`running`, `error`, `ok`) [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:55-64]() [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:76-83]().

Sources: [frontend/src/components/copilot/AgentCopilot.tsx:1-164](), [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:55-83](), [frontend/src/types/assistant.ts:168-181]()

---

## Natural Language Space to Code Entity Space Mappings

The following diagrams illustrate how user-facing interactions in natural language bridge to concrete code entities in the frontend and backend.

### Diagram 1: Slash Command and Skill Invocation Pipeline

```mermaid
graph TD
    User[""User Types '/plan' in Textarea""] --> SCM[""SlashCommandMenu.tsx""]
    SCM -- "Selects Skill" --> AC[""AgentCopilot.tsx""]
    AC -- "Calls sendMessage()" --> UAS[""useAssistantSession.ts""]
    UAS -- "POST /api/v1/assistant/{project_name}/messages" --> AS[""AssistantService (Backend)""]
    AS -- "Invokes turn grouper" --> TG[""turn_grouper.py""]
    TG -- "Normalizes via" --> TS[""turn_schema.py""]
    TS -- "Streams SSE Delta/Entry" --> CR[""ContentBlockRenderer.tsx""]
    CR -- "Renders SkillChip" --> UI[""SkillChip / Skill Invocation UI""]

    subgraph "Frontend Code Space"
        SCM
        AC
        UAS
        CR
        UI
    end

    subgraph "Backend Code Space"
        AS
        TG
        TS
    end
```
Sources: [frontend/src/components/copilot/AgentCopilot.tsx:1-164](), [frontend/src/hooks/useAssistantSession.ts:1-176](), [frontend/src/components/copilot/chat/ContentBlockRenderer.tsx:36-130](), [server/agent_runtime/turn_schema.py:71-112]()

### Diagram 2: In-Place Message Rewrite and Branch Forking

```mermaid
graph TD
    User[""User Clicks Edit on MessageRow""] --> MR[""MessageRow.tsx (MessageEditor)""]
    MR -- "Submits Rewritten Text/Images" --> UAS[""useAssistantSession.ts (rewriteMessage)""]
    UAS -- "POST /api/v1/assistant/{project_name}/sessions/{id}/rewrite" --> Svc[""AssistantService.rewrite_session()""]
    Svc -- "Forks session branch & truncates log" --> Store[""SessionMetaStore (DB)""]
    Store -- "Emits SSE event stream" --> Hook[""useAssistantSession.ts (SSE Stream)""]
    Hook -- "Updates store turns" --> State[""useAssistantStore""]
    State -- "Re-renders chat timeline" --> View[""ChatMessage.tsx""]

    subgraph "Frontend Component Space"
        MR
        UAS
        Hook
        State
        View
    end

    subgraph "Backend Service Space"
        Svc
        Store
    end
```
Sources: [frontend/src/components/copilot/chat/MessageRow.tsx:131-204](), [frontend/src/hooks/useAssistantSession.ts:1-176](), [frontend/src/types/assistant.ts:12-20]()

---

# Page: Reference-to-Video Editor

# Reference-to-Video Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/canvas/StudioCanvasRouter.test.tsx
- frontend/src/components/canvas/StudioCanvasRouter.tsx
- frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.test.tsx
- frontend/src/components/canvas/reference/ReferenceScriptPlanPreviewPanel.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.test.tsx
- frontend/src/components/canvas/reference/ReferenceVideoCard.tsx
- frontend/src/components/canvas/reference/UnitList.tsx
- frontend/src/components/canvas/reference/UnitPreviewPanel.test.tsx
- frontend/src/components/canvas/reference/UnitPreviewPanel.tsx
- frontend/src/components/canvas/reference/UnitRail.tsx
- frontend/src/components/canvas/reference/unit-status.tsx
- frontend/src/components/canvas/timeline/ScriptReviewGate.test.tsx
- frontend/src/components/canvas/timeline/ScriptReviewGate.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.test.tsx
- frontend/src/components/canvas/timeline/TimelineCanvas.tsx
- frontend/src/components/canvas/timeline/VersionTimeMachine.test.tsx
- frontend/src/components/canvas/timeline/VersionTimeMachine.tsx
- frontend/src/components/layout/AssetSidebar.tsx
- frontend/src/components/shared/VideoModelUnresolvedNotice.tsx
- frontend/src/components/ui/ConfirmDialog.tsx
- frontend/src/hooks/useModelCapabilities.test.tsx
- frontend/src/hooks/useModelCapabilities.ts
- frontend/src/hooks/useScriptReviewDraft.test.tsx
- frontend/src/hooks/useScriptReviewDraft.ts
- frontend/src/stores/reference-video-store.test.ts
- frontend/src/stores/reference-video-store.ts
- frontend/src/types/project.ts
- frontend/src/types/reference-video.ts
- tests/integration/server/routers/test_reference_videos_router.py

</details>



The Reference-to-Video Editor provides a specialized canvas for fine-grained video generation control under the `reference_video` generation mode. Unlike standard timelines, it allows users to define discrete "Units" composed of free-form text, manage explicit asset references via a mention system (`@[名称]`), inspect script plan previews, handle batch video admissions, and orchestrate generation tasks using `useReferenceVideoStore`.

## Overview and Architecture

The system is centered around `ReferenceVideoCanvas`, which orchestrates sub-components to provide a multi-column editing experience (Unit List/Rail, Editor card, and Preview Panel). 

### Key Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `ReferenceVideoCanvas` | Main container and orchestrator. Handles layout switching, optimistic UI, and delivery mode states. | [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:162-175]() |
| `ReferenceVideoCard` | Primary editor for a Unit. Includes the shot-prompt textarea with `@mention` highlighting and overlay rendering. | [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:105-113]() |
| `UnitList` / `UnitRail` | Sidebar navigation for selecting, reordering, and creating `ReferenceVideoUnit` objects. | [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:13-14]() |
| `UnitPreviewPanel` | Displays generated storyboard and video assets, duration gates, and action triggers for the selected Unit. | [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:15]() |
| `ReferenceScriptPlanPreviewPanel` | Previews the structured script plan and source mapping before unit generation. | [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:27]() |
| `ReferenceBatchAdmissionDialog` | Manages batch video admission checks, cost quotes, and skipped unit handling. | [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:21]() |

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:13-37](), [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:105-113]()

## Data Flow: Prompt to Task

The editor bridges natural language space to code entity space, translating user edits into robust backend Pydantic models and task records.

### Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        RVC["ReferenceVideoCard (text/textarea)"]
        MP["MentionPicker (Floating UI)"]
    end

    subgraph "Code Entity Space (State/API)"
        RVStore["useReferenceVideoStore (Zustand)"]
        ProjStore["useProjectsStore (Lorebook)"]
        Unit["ReferenceVideoUnit (Type)"]
        Task["Task (TaskType: reference_video)"]
    end

    RVC -- "onChange" --> RVStore
    MP -- "onSelect" --> RVC
    ProjStore -- "characters/scenes/props" --> MP
    RVStore -- "patchUnit" --> API["REST API: /reference-videos/episodes/{e}/units/{id}"]
    RVStore -- "generate" --> Task
    Task -- "resource_id" --> Unit
```

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:101-103](), [frontend/src/stores/reference-video-store.ts:1-120](), [frontend/src/types/reference-video.ts:58-74]()

## The @mention System

The mention system allows users to link Lorebook entities directly into shot prompts. The backend resolves character sheets, scenes, props, and product derivatives from these `@[名称]` mentions dynamically at execution time.

### Mention Implementation and Resolution

1. **Detection**: The `MENTION_RE` regex identifies entity references in unit prompts.
2. **Highlighting**: The `useUnitPromptHighlight` hook tokenizes prompts into structured tokens (`mention`, `speech`, or plain text) [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:127-129]().
3. **UI Overlay**: `ReferenceVideoCard` renders a `<pre>` layer behind the `textarea` displaying color-coded mention pills without shifting cursor offsets [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:113-140]().
4. **Caret Anchoring**: A zero-width `span` (`__caret_anchor__`) is inserted at the caret offset to anchor the `MentionPicker` popover via floating-ui [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:39-46]().

### Natural Language to Code Entity Space: Mention Resolution

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Text: 镜头1：@张三 推门"]
        Mention["Mention Token: @张1"]
    end

    subgraph "Code Entity Space"
        Parser["extractMentions() / buildMentionLookup()"]
        ProjectMeta["ProjectData.characters['张三']"]
        Asset["CharacterSheet: characters/张三.png"]
    end

    Input --> Parser
    Mention --> Parser
    Parser --> ProjectMeta
    ProjectMeta --> Asset
```

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCard.tsx:31-93](), [frontend/src/utils/reference-mentions.ts:1-55](), [frontend/src/types/project.ts:40-53]()

## Script Plan Preview and Batch Admission Dialog

Before generating video clips across an entire episode, the reference-video editor provides inspection and admission guardrails.

- **Script Plan Preview**: `ReferenceScriptPlanPreviewPanel` renders the upstream script skeleton and source mapping, ensuring creative intent is aligned before batch rendering [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:27]().
- **Batch Admission Dialog**: `ReferenceBatchAdmissionDialog` evaluates a `ReferenceBatchAdmission` payload, reporting skipped unit IDs, duration prechecks, and cost estimates (`VideoRequestCostQuote`) before queue admission [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:21](), [frontend/src/types/reference-video.ts:152-167]().

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:21-27](), [frontend/src/types/reference-video.ts:152-167]()

## Reference-Video Store (`useReferenceVideoStore`)

State management for reference units is centralized in `useReferenceVideoStore`, which prevents cross-project state pollution.

- **Composite Cache Key**: Units are cached by episode using `referenceVideoCacheKey(projectName, episode)` [frontend/src/stores/reference-video-store.ts:1-40]().
- **Async Actions**: Provides `loadUnits`, `addUnit`, `patchUnit`, `deleteUnit`, and generation triggers that interface directly with `/api/v1/projects/{name}/reference-videos/...` [tests/integration/server/routers/test_reference_videos_router.py:89-156]().
- **Optimistic UI Integration**: `ReferenceVideoCanvas` consumes active resource states and task queues via `useTasksStore` and `isResourceBusy` to reflect running generation states instantly [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:39-45]().

Sources: [frontend/src/stores/reference-video-store.ts:1-120](), [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:39-45](), [tests/integration/server/routers/test_reference_videos_router.py:89-156]()

## System Integration Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Card as ReferenceVideoCard
    participant Store as useReferenceVideoStore
    participant API as Backend API
    participant Queue as GenerationQueue

    User->>Card: Type "@张三 推门"
    Card->>Store: patchUnit(unitId, { text })
    Store->>API: PATCH /api/v1/projects/{p}/reference-videos/episodes/{e}/units/{id}
    User->>Card: Click "Generate Video"
    Card->>Store: enqueueReferenceVideoUnit()
    Store->>API: POST /api/v1/.../generate
    API->>Queue: Enqueue "reference_video" task
    Queue-->>Store: SSE Task Update (running/completed)
    Store-->>Card: UI updates via tasks-store subscription
```

Sources: [frontend/src/components/canvas/reference/ReferenceVideoCanvas.tsx:30-33](), [frontend/src/stores/reference-video-store.ts:1-120](), [tests/integration/server/routers/test_reference_videos_router.py:100-110]()

---

# Page: Internationalization and Onboarding

# 9.6 Internationalization and Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.env.example
- frontend/index.html
- frontend/src/branding.ts
- frontend/src/components/layout/PhaseStepper.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/ui/Typewriter.tsx
- frontend/src/i18n/en/onboarding.ts
- frontend/src/i18n/index.ts
- frontend/src/i18n/vi/onboarding.ts
- frontend/src/i18n/zh/onboarding.ts
- frontend/src/index.css
- frontend/src/main.tsx
- frontend/src/onboarding/OnboardingTour.test.tsx
- frontend/src/onboarding/OnboardingTour.tsx
- frontend/src/onboarding/anchors.test.tsx
- frontend/src/onboarding/anchors.ts
- frontend/src/onboarding/steps.test.ts
- frontend/src/onboarding/steps.ts
- frontend/src/onboarding/tour.test.ts
- frontend/src/onboarding/tour.ts
- frontend/src/test/setup.ts
- lib/custom_provider/endpoint_definition/__init__.py
- lib/custom_provider/endpoint_definition/jsonpath_subset.py
- lib/custom_provider/endpoint_definition/response_extractor.py
- lib/custom_provider/endpoint_definition/schema.json
- lib/custom_provider/endpoint_definition/validator.py
- lib/db/repositories/custom_endpoint_repo.py
- lib/i18n/en/providers.py
- lib/i18n/en/validation.py
- lib/i18n/vi/providers.py
- lib/i18n/vi/validation.py
- lib/i18n/zh/providers.py
- lib/i18n/zh/validation.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_jsonpath.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_response_extractor.py
- tests/unit/lib/custom_provider/endpoint_definition/test_endpoint_definition_validator.py

</details>



This section documents the implementation details of ArcReel's internationalization (i18n) system supporting Chinese, English, and Vietnamese languages, as well as the onboarding tour feature in the frontend. The i18n system provides comprehensive multilingual support for frontend UI, error messages, validation catalogs, and provider metadata, with mechanisms for consistency testing. The onboarding tour guides new users through the key UI elements and workflow in an interactive step-by-step manner.

---

## 9.6.1 Internationalization (i18n) System

ArcReel's i18n system is integrated at multiple layers of the application stack, combining translation dictionaries, validation and error message catalogs, and consistency checks to ensure robust multilingual support across the platform.

### Supported Locales and Languages

The platform supports three locales:

- Simplified Chinese (`zh`)
- English (`en`)
- Vietnamese (`vi`)

Each locale has corresponding translation dictionaries for:

- Frontend UI strings
- Validation and archival diagnostic messages used primarily in backend validation and project loading
- Provider registry metadata (provider and model names, descriptions, and agent preset notes)

---

### Frontend Dictionaries for UI and Onboarding

The frontend source tree under `frontend/src/i18n/` contains translated strings organized by language and feature. For instance, the onboarding tour copy is stored in:

- `frontend/src/i18n/en/onboarding.ts`
- `frontend/src/i18n/zh/onboarding.ts`
- `frontend/src/i18n/vi/onboarding.ts`

Each file exports a default object mapping translation keys to localized strings. Example keys cover titles, bodies, demo project descriptions, tour controls, and read-only demo notices.

Sample (English onboarding excerpt):

```typescript
// frontend/src/i18n/en/onboarding.ts
export default {
  'welcome_title': 'Welcome to [[brand]]',
  'welcome_body': '[[brand]] turns a novel or script into short videos: ...',
  'lobby_create_title': 'Create a project',
  // ...
  'finish_body': 'Create a project and import a novel or script to start production. ...',
  'next': 'Next',
  'prev': 'Back',
  'done': 'Done',
  'skip': 'Skip',
  'close': 'Close the tour',
  'progress': 'Step {{current}} of {{total}}',
  // Demo project titles, characters, scenes, etc...
}
```

The Vietnamese and Chinese versions hold conceptually identical keys with language-specific content.

---

### Validation and Archive Diagnostic Message Catalogs

The backend library `lib/i18n/` provides locale-specific modules defining message dictionaries for validation and error diagnostics, prominently for project data validation and archival operations. These messages feed into parts like `lib.project.data_validator`, `server.services.project.project_archive`, and `lib.script.script_skeleton`.

Locale-specific validation message files include:

- `lib/i18n/zh/validation.py`
- `lib/i18n/en/validation.py`
- `lib/i18n/vi/validation.py`

Each defines a `MESSAGES` dictionary mapping validation message keys to localized message templates, containing placeholders for dynamic data.

Excerpt from `lib/i18n/zh/validation.py`:

```python
MESSAGES = {
    "val_literal": "{text}",
    "val_missing_field": "缺少必填字段: {field}",
    "val_field_type_string": "字段类型错误: {field} 应为字符串",
    # ... many other validation error templates keyed by standardized codes
}
```

Equivalently, the English and Vietnamese files provide the same keys with appropriate translations.

---

### Provider Registry Metadata Catalogs

Translations for provider registry metadata are maintained under `lib/i18n/{locale}/providers.py`. These define names and descriptions for AI model providers, model names, and agent preset notes.

For example, `lib/i18n/en/providers.py` includes:

```python
MESSAGES = {
    "provider_name_gemini-aistudio": "AI Studio",
    "provider_desc_gemini-aistudio": "Google AI Studio provides Gemini models with image and video generation...",
    # ... more providers and model display names
    "model_name_ark_doubao-seed-2-0-pro-260215": "Doubao Seed 2.0 Pro",
    # Agent preset notes are also localized
    "preset_notes_deepseek": "DeepSeek official Anthropic-compat endpoint; needs sk- prefixed key.",
    # ...
}
```

Similar files exist for Chinese and Vietnamese variants with translated content.

---

### Data Flow: How i18n Works in ArcReel

```mermaid
flowchart TD
  A[User Browser Locale / User Setting] -->|locale code (zh/en/vi)| B[Frontend i18n Provider]
  B --> C{Load Locale Dictionaries}
  C --> D[UI Strings Dictionary]
  C --> E[Onboarding Strings]
  C --> F[Validation/Provider messages (via API)]
  D --> G[Displayed UI Text]
  E --> H[Onboarding Tour UI]
  F --> I[Server Validation/Provider Translations]
  subgraph Frontend
    B
    D
    E
    G
    H
  end
  subgraph Backend
    F
    I
  end
```

1. The frontend determines the active locale from user preferences and loads the relevant dictionaries for UI and onboarding text at startup.
2. The backend provides validation and provider messages in the active locale for error responses and project validation via API.
3. Onboarding tour strings drive the step titles, descriptions, and controls shown during the interactive guided tour.
4. Provider metadata translations ensure consistent display names and descriptions for third-party service configurations across languages.

---

### Key Code Entities for i18n

```mermaid
graph TD
  subgraph Backend i18n
    zh_val[lib/i18n/zh/validation.py]
    en_val[lib/i18n/en/validation.py]
    vi_val[lib/i18n/vi/validation.py]
    zh_prov[lib/i18n/zh/providers.py]
    en_prov[lib/i18n/en/providers.py]
    vi_prov[lib/i18n/vi/providers.py]
  end
  subgraph Frontend i18n
    en_onb[frontend/src/i18n/en/onboarding.ts]
    zh_onb[frontend/src/i18n/zh/onboarding.ts]
    vi_onb[frontend/src/i18n/vi/onboarding.ts]
  end
```

- Backend message catalogs define error and validation strings used by validators and API error reporting.
- Frontend dictionaries are consumed by `src/i18n/index.ts` and components to render localized UI.
- Onboarding tour strings reside in language-specific onboarding files.

---

### Multilingual Consistency Testing

The repository includes tests that verify consistency between different locale translations, ensuring that keys and message placeholders remain coherent across language variants. This prevents missing keys or mismatched placeholder usage.

---

## 9.6.2 Onboarding Tour

The onboarding tour is an interactive UI walkthrough that introduces new users to the core ArcReel interface and guides them through the basic workflow.

---

### Onboarding Tour Components

The onboarding tour is architected with the following main parts:

- **Anchors**: UI element identifiers and React refs to attach tour steps to.
- **Steps**: An ordered sequence of step definitions including `title` and `body` strings drawn from i18n.
- **Tour Engine**: A stateful React component managing the current step, navigation controls, progress tracking, and rendering tooltip/popover overlays.

These interact to display a highlighted UI element with a step description and navigation buttons.

---

### Anchors

Anchors are identifiers matching UI elements in the layout. Each anchor associates the tour step with a specific React element rendered in the UI to highlight.

- Anchors are defined in `frontend/src/onboarding/anchors.ts`.
- Corresponding anchor elements in the layout are rendered with `ref` hooks to enable the tour engine to position overlays.

---

### Steps

Step data define:

- `title`: step heading text
- `body`: descriptive text or instructions
- `anchorId`: matching the UI anchor to display the step near

Step strings derive from the onboarding i18n dictionaries for the current locale.

Steps are declared in `frontend/src/onboarding/steps.ts`.

---

### Tour Engine

Implemented in `frontend/src/onboarding/OnboardingTour.tsx`, the tour engine is a React component that:

- Receives the list of steps and anchors.
- Tracks current step index.
- Provides navigation functions (`next`, `prev`, `skip`, `close`).
- Renders overlays with step content positioned relative to anchor elements using refs.
- Supports highlighting anchor elements and handling user interactions controlling the tour progress.

---

### Onboarding Tour Data Flow

```mermaid
flowchart TD
  A[User Opens App First Time or Requests Tour] --> B[OnboardingTour Component]
  B --> C{Load Current Locale Strings}
  C --> D[Steps Dictionary (title/body from i18n)]
  B --> E[Anchors (UI element refs)]
  B --> F[Render Tooltip Near Anchor with Step Content]
  F -->|User Clicks Next/Back/Skip| B
```

1. The onboarding runs when triggered by user action or first run.
2. It loads step content from the i18n dictionaries matching the active locale.
3. Anchors link steps to specific UI elements by React refs.
4. The tour engine positions popover elements accordingly and provides step navigation controls.
5. The tour guides the user through project creation, settings, agent overview, timeline, export, and demo project walkthrough.

---

### Frontend File Structure for Onboarding

- Anchors: `frontend/src/onboarding/anchors.ts`
- Steps: `frontend/src/onboarding/steps.ts`
- Main Tour Component: `frontend/src/onboarding/OnboardingTour.tsx`
- Tests: `frontend/src/onboarding/OnboardingTour.test.tsx`, `frontend/src/onboarding/anchors.test.tsx`, `frontend/src/onboarding/steps.test.ts`

---

## 9.6.3 Summary Diagrams

### Natural Language to Frontend Code Entities Mapping

```mermaid
graph LR
  UIStrings["UI Strings\n(frontend/src/i18n/<locale>/)"] --> OnboardingTour[OnboardingTour\n(frontend/src/onboarding/OnboardingTour.tsx)]
  OnboardingTour --> Steps["Steps Data\n(frontend/src/onboarding/steps.ts)"]
  OnboardingTour --> Anchors["Anchors Data\n(frontend/src/onboarding/anchors.ts)"]
```

### Natural Language to Backend i18n Code Entities Mapping

```mermaid
graph TB
  ValidationMessages["Validation Messages\n(lib/i18n/<locale>/validation.py)"]
  ProviderMessages["Provider Metadata\n(lib/i18n/<locale>/providers.py)"]

  ValidationMessages -.-> DataValidator[lib.project.data_validator]
  ValidationMessages -.-> ScriptSkeleton[lib.script.script_skeleton]
  ProviderMessages -.-> ProviderRegistry[lib/providers/registry.py (not shown)]

```

---

## 9.6.4 Cross-References in the Codebase

| Feature                    | Files / Locations                                                                                                |
|----------------------------|-----------------------------------------------------------------------------------------------------------------|
| Frontend onboarding text    | `frontend/src/i18n/en/onboarding.ts`<br>`frontend/src/i18n/zh/onboarding.ts`<br>`frontend/src/i18n/vi/onboarding.ts` |
| Onboarding anchors          | `frontend/src/onboarding/anchors.ts`, anchors test in `anchors.test.tsx`                                        |
| Onboarding steps            | `frontend/src/onboarding/steps.ts` and `steps.test.ts`                                                          |
| Onboarding tour implementation | `frontend/src/onboarding/OnboardingTour.tsx` and `OnboardingTour.test.tsx`                                      |
| Backend validation messages | `lib/i18n/zh/validation.py`, `lib/i18n/en/validation.py`, `lib/i18n/vi/validation.py`                           |
| Backend provider messages   | `lib/i18n/zh/providers.py`, `lib/i18n/en/providers.py`, `lib/i18n/vi/providers.py`                               |

---

# Summary

ArcReel implements a comprehensive trilingual internationalization system covering user interface text, validation diagnostics, provider metadata, and onboarding tour instructions. The backend provides locale-specific error and validation messages ensuring that user feedback is consistent and localized. The frontend dynamically loads locale dictionaries to render the UI and an interactive onboarding tour guiding users step-by-step through the core workflow of the system.

---

Sources:  
- `lib/i18n/zh/validation.py`  
- `lib/i18n/en/validation.py`  
- `lib/i18n/vi/validation.py`  
- `lib/i18n/zh/providers.py`  
- `lib/i18n/en/providers.py`  
- `lib/i18n/vi/providers.py`  
- `frontend/src/i18n/en/onboarding.ts`  
- `frontend/src/i18n/vi/onboarding.ts`  
- `frontend/src/onboarding/anchors.ts`  
- `frontend/src/onboarding/steps.ts`  
- `frontend/src/onboarding/OnboardingTour.tsx`

---

# Page: Infrastructure and DevOps

# Infrastructure and DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql.yml
- .github/workflows/docker-edge.yml
- .github/workflows/docker-release.yml
- .github/workflows/market-publish-index.yml
- .github/workflows/market-validate.yml
- .github/workflows/release-please.yml
- .github/workflows/test.yml
- Dockerfile

</details>



This page provides a high-level overview of the ArcReel infrastructure and DevOps practices, describing the continuous integration and delivery (CI/CD) pipeline, containerization strategy, testing infrastructure, and documentation site management. These systems work together to ensure code quality, deployment reliability, and ease of contribution. For detailed information, each sub-topic links to corresponding child pages.

---

## System Lifecycle and Tooling

ArcReel's infrastructure relies on a modern, consistent toolchain that covers both backend and frontend workflows, creating reproducible builds and reliable deployments.

| Component                | Tooling                       | Purpose                                                                                  |
|-------------------------|------------------------------|------------------------------------------------------------------------------------------|
| **Backend Runtime**      | `python 3.12`                | Core runtime environment for the FastAPI server and domain logic [Dockerfile:25-58]()   |
| **Package Management**   | `uv`                         | Python dependency and virtualenv manager; also orchestrates CLI tooling [Dockerfile:57-58]()  |
| **Frontend Runtime**     | `Node.js 22`                 | Builds the React + Vite single-page application (SPA) [Dockerfile:4-20]()               |
| **Frontend Dependency**  | `pnpm`                       | Fast and reliable package manager for the frontend [Dockerfile:15-16]()                 |
| **Database Migrations**  | `Alembic`                    | Handles SQL schema versioning and migrations [lib/db/__init__.py:18-27]()                |
| **CI Automation**        | `GitHub Actions`             | Orchestrates builds, linting, testing, security scans, and docker image publishing [.github/workflows/test.yml:1-115]() |

These components synergize to maintain code health and streamline deployments.

**Sources:** [Dockerfile:4-58](), [lib/db/__init__.py:18-27](), [.github/workflows/test.yml:1-115]().

---

## Containerization and Deployment

ArcReel is containerized for easy, consistent deployment environments. The project uses a multi-stage Docker build process capturing both frontend assets and backend dependencies.

### Build and Runtime Image

- **Multi-Stage Dockerfile:** 
  - Stage 1 uses `node:22-slim` to build the React SPA frontend with `pnpm` and outputs static assets.
  - Stage 2 uses `python:3.12-slim` to prepare the runtime image installing necessary system dependencies such as `ffmpeg`, `bubblewrap`, and `socat` for media processing and sandboxing [Dockerfile:4-83]().

- **Python Dependency Management:** Dependencies are installed via `uv sync` from the `pyproject.toml` and `uv.lock` files, leveraging cached layers and excluding development dependencies for production [Dockerfile:57-58]().

- **Volumes and Health:** The container creates directories `projects/` and `vertex_keys/` for persistent data storage and exposes port `1241` with a health check endpoint `/health` to confirm the backend’s responsiveness [Dockerfile:73-80]().

### Deployment Strategies

- **Single-Container vs Multi-Container:** 
  For development or lightweight usage, a SQLite-backed single container setup suffices. For production, PostgreSQL is recommended with a multi-container orchestrated approach using Docker Compose.

- **Legacy Migration Support:** A script `migrate_sqlite_to_orm.py` facilitates migrating legacy SQLite project files to the new unified ORM database schema [scripts/migrate_sqlite_to_orm.py:1-13]().

- **Multi-Architecture Docker Images:** GitHub Actions build and publish images supporting `linux/amd64` and `linux/arm64` via Docker Buildx, pushing to both GitHub Container Registry (GHCR) and Docker Hub with automated Trivy vulnerability scans at multiple levels [.github/workflows/docker-edge.yml:1-132](), [.github/workflows/docker-release.yml:1-178]().

**Diagram: Deployment Artifacts and Code Entity Relationships**

```mermaid
graph TD
    subgraph "Deployment_Space"
        DC["docker-compose.yml / deploy/ compose files"]
        DF["Dockerfile (multi-stage build)"]
        ENV[".env (configuration)"]
    end

    subgraph "Code_Entity_Space"
        DB_E["lib.db.engine.async_engine (DB engine)"]
        APP["server.app:app (FastAPI app)"]
        MIG["scripts.migrate_sqlite_to_orm.py (legacy migration)"]
        LS["server.app:lifespan (app startup/shutdown)"]
    end

    DC -->|Starts container| DF
    DF -->|Launches service| APP
    ENV -->|Configures DB connection| DB_E
    APP -->|Exposes API on port 1241| PORT["Port 1241"]
    LS -->|Initializes DB engine| DB_E
    MIG -->|Migrates data to| DB_E
```

**Sources:** [Dockerfile:4-83](), [scripts/migrate_sqlite_to_orm.py:1-13](), [server/app.py:43-52](), [lib/db/engine.py:5-20]().

For deployment details, multi-arch publishing, volume mounting, and environment configuration, see **[Docker and Deployment](#10.1)**.

---

## CI/CD Pipelines and Static Analysis

ArcReel maintains a robust GitHub Actions workflow that runs on pushes to `main`, pull requests, and scheduled nightly triggers.

### Workflow Highlights

- **Domain-Specific Filtering:** Changes are analyzed by domain (backend, frontend, docker, website), allowing selective job execution for efficiency [.github/workflows/test.yml:26-78]().

- **Static Analysis and Security:**
  - `ruff`: Python linting and formatting checks 
  - `basedpyright`: Type checking for the backend code 
  - `lint-imports`: Enforces import-layering boundaries 
  - `deptry`: Detects unused or missing dependencies 
  - `zizmor`: Security-oriented workflow audit 
  - `CodeQL`: Deep security scanning on both Python and Typescript [.github/workflows/test.yml:100-114](), [.github/workflows/codeql.yml:1-88]().

- **Testing Matrix:** Backend tests are run in unit and integration modes with concurrency and test isolation. Frontend tests and typechecks also run conditionally depending on detected code changes [.github/workflows/test.yml:135-179]().

- **Release Versioning:** `release-please` manages semantic version tagging and changelog generation automatically when merging release pull requests or pushing version tags [.github/workflows/release-please.yml:1-68]().

**Diagram: CI/CD Quality Gates Mapping**

```mermaid
graph LR
    subgraph "CI Workflow"
        GHA_Backend["GitHub Actions (Backend jobs)"]
        GHA_Frontend["GitHub Actions (Frontend jobs)"]
        Security["CodeQL & Security Scans"]
    end

    subgraph "Codebase Checks"
        RUFF["ruff (Python lint/format)"]
        TYPECHK["basedpyright (Python typecheck)"]
        IMP_LINT["lint-imports (layering checks)"]
        DEPTRY["deptry (dependency hygiene)"]
        ZIZMOR["zizmor (workflow audit)"]
        PYTEST["pytest (unit & integration tests)"]
        CODEQL["CodeQL analysis (security)"]
    end

    GHA_Backend --> RUFF
    GHA_Backend --> TYPECHK
    GHA_Backend --> IMP_LINT
    GHA_Backend --> DEPTRY
    GHA_Backend --> PYTEST
    GHA_Backend --> CODEQL
    GHA_Frontend --> CODEQL
    GHA_Frontend --> ZIZMOR
```

**Sources:** [.github/workflows/test.yml:25-114](), [.github/workflows/codeql.yml:1-88](), [.github/workflows/release-please.yml:1-68]().

For complete CI/CD workflow details, domain filters, versioning, and security audits, see **[CI/CD Pipelines and Release](#10.2)**.

---

## Testing Infrastructure and Test Strategy

ArcReel enforces a comprehensive testing strategy to maintain code correctness, coverage, and robustness.

### Test Tiers and Coverage

- **Unit and Integration Tests:** Backend tests (both unit and integration) cover core domain logic, API routers, and data handling. Tests run with `pytest`, using multiprocessing and markers for fine control [.github/workflows/test.yml:135-179]().

- **Database Compatibility:** Tests run against both SQLite and PostgreSQL to ensure migration consistency and compatibility, verified with Alembic-based schema upgrades and downgrades [.github/workflows/test.yml:188-200]().

- **Frontend Testing:** Frontend code uses strong typing (via `pnpm typecheck`) and lint rules before production builds, ensuring UI correctness and consistency [.github/workflows/test.yml:99-105]().

- **Test Hygiene:** Custom scripts like `scripts/audit_tests.py` enforce standards and detect inactive tests. Mutation testing using `mutmut` is documented in the child pages for deep quality feedback.

- **Mocked Media Testing:** End-to-end tests generate minimal valid `ffmpeg` video artifacts with the `lavfi` filter to simulate real media pipeline effects without heavy dependencies [tests/conftest.py:30-50]().

**Sources:** [.github/workflows/test.yml:115-180](), [tests/conftest.py:30-50]().

For thorough exploration of test marker enforcement, fixture usage, frontend test setup, and mutation testing, see **[Testing Infrastructure](#10.3)**.

---

## Documentation Site and Contribution Workflow

ArcReel hosts its documentation site using Docusaurus, supporting bilingual (Chinese-English) content with local search and continuous quality checks.

- **Site Organization:** The `/website` directory contains the Docusaurus site configuration, markdown docs, and translation lock files to maintain consistency in multilingual content.

- **Consistency and Scanning:** Scripts scan markdown for broken links, language consistency, and formatting to maintain high documentation quality.

- ** CONTRIBUTING.md Synchronization:** The contributor guide is kept synchronized with repo changes to onboard new developers effectively.

- **Contributor Quality Gates:** Pull requests are enforced with linting, testing, and CI gates, ensuring contributions meet the project’s standards.

For details on the documentation site setup, scripts, and quality gates, see **[Documentation Site and Contribution Workflow](#10.4)**.

---

# Summary of Infrastructure and DevOps Subsystems

```mermaid
graph LR
    subgraph "Natural Language Topics"
        Docker["Docker and Deployment (#10.1)"]
        CICD["CI/CD Pipelines and Release (#10.2)"]
        Tests["Testing Infrastructure (#10.3)"]
        Docs["Documentation Site & Contribution (#10.4)"]
    end

    subgraph "Codebase Files and Entities"
        DockerfileFile["Dockerfile"]
        DockerWorkflows[".github/workflows/docker-edge.yml / docker-release.yml"]
        CIWorkflows[".github/workflows/test.yml / codeql.yml / release-please.yml"]
        TestCode["tests/ / scripts/audit_tests.py"]
        DocsConfig["website/ Docusaurus config"]
    end

    Docker --> DockerfileFile
    Docker --> DockerWorkflows
    CICD --> CIWorkflows
    Tests --> TestCode
    Docs --> DocsConfig
```

This diagram bridges the high-level system topics to their concrete code implementations and workflow files, helping developers quickly locate relevant infrastructure code.

---

For in-depth exploration of these topics, see the linked child pages:

- [Docker and Deployment](#10.1) — Details the multi-stage Dockerfile, compose files, multi-arch image publishing, Trivy vulnerability scanning, environment examples, and deployment instructions.
- [CI/CD Pipelines and Release](#10.2) — Documents the GitHub Actions workflows covering domain filtering, static analysis tools, test matrices, CodeQL scans, nightly runs, market integration, and release automation with release-please.
- [Testing Infrastructure](#10.3) — Explains the layered testing strategy (unit, integration, e2e), fixtures, frontend testing setup with Vitest, coverage gating, audit scripts, and mutation testing runbook.
- [Documentation Site and Contribution Workflow](#10.4) — Covers Docusaurus site config and scripts, bilingual docs maintenance, local search integration, markdown consistency checks, and contribution quality gates.

---

**Sources:**  
[.github/workflows/test.yml:1-200](), [.github/workflows/codeql.yml:1-88](), [.github/workflows/release-please.yml:1-68](),  
[.github/workflows/docker-edge.yml:1-132](), [.github/workflows/docker-release.yml:1-178](),  
[Dockerfile:1-83](), [scripts/migrate_sqlite_to_orm.py:1-13](), [server/app.py:39-52](), [lib/db/engine.py:1-20](),  
[tests/conftest.py:30-54](), [website/ (config files and scripts)].

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/workflows/codeql.yml
- .github/workflows/docker-edge.yml
- .github/workflows/docker-release.yml
- .github/workflows/market-publish-index.yml
- .github/workflows/market-validate.yml
- .github/workflows/release-please.yml
- .github/workflows/test.yml
- Dockerfile
- deploy/.env.example
- deploy/production/.env.example
- docs/agents/project-migrations.md
- docs/security/threat-model.md
- server/auth.py
- server/cors_config.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_app_module.py
- tests/unit/server/test_auth.py
- tests/unit/server/test_cors_config.py
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



This page explains the containerization approach, deployment configurations, environment setups, volume mounts, multi-architecture image building and publishing, static vulnerability scanning, and the ops deployment processes employed in ArcReel. It covers the multi-stage Dockerfile for building frontend and backend, usage of docker-compose files with examples for SQLite default and PostgreSQL production modes, environment variable examples, persistent data handling, and guidelines for operators deploying ArcReel services.

---

## Container Architecture

ArcReel leverages a multi-stage Dockerfile to produce a production-ready container image, combining the React frontend build and the FastAPI backend in one optimized image.

### Multi-Stage Build Process

The build splits into two stages to optimize caching and final image size:

1. **Frontend Builder Stage (`node:22-slim`)**  
   - Runs in `/build/frontend` directory.  
   - Enables Corepack and installs dependencies via `pnpm` using `--frozen-lockfile` to guarantee exact versions.  
   - Builds the frontend static assets into `frontend/dist/`.  
   (See Dockerfile lines 4-20)

2. **Production Image Stage (`python:3.12-slim`)**  
   - Installs system dependencies: `ffmpeg` for video processing, `curl`, `bubblewrap`, `socat`, and timezone data. The base system packages are upgraded on build to keep security updated.  
   - Upgrades `pip` to avoid known CVEs in the base Python slim image.  
   - Copies the `uv` tool from `ghcr.io/astral-sh/uv`, which is used for Python dependency management and execution.  
   - Synchronizes Python dependencies with `uv sync --no-dev --no-install-project`.  
   - Copies application python code plus the frontend static assets from the builder stage into the image filesystem.  
   - Creates necessary runtime directories (`projects` and `vertex_keys`).  
   - Exposes port `1241` on the container.  
   - Adds a health check using `curl` to `http://localhost:1241/health`.  
   - Command starts server using `uv run uvicorn server.app:app` to serve the FastAPI backend.  
   (See Dockerfile lines 25-83)

#### Summary table for key Dockerfile features:
| Stage          | Base Image       | Key Steps                                     | Output                         |
|----------------|------------------|-----------------------------------------------|--------------------------------|
| Frontend Build | `node:22-slim`   | pnpm install, pnpm build                       | Compiled `frontend/dist/`       |
| Production     | `python:3.12-slim` | apt upgrade + install dependencies, pip upgrade, uv install, copy code + frontend dist | Final server image, port 1241 exposed |

---

## Deployment Modes and Volume Mounts

ArcReel supports two main deployment configurations tailored for different use cases:

### 1. Default Deployment with SQLite

- Uses a single Docker container and SQLite database stored in the project directory.  
- Simplest setup, ideal for personal or low-concurrency use.  
- Requires persistent volume mounts to host filesystem to keep projects, database, logs, and credentials.  
- Default volume mapping in `deploy/docker-compose.yml` includes:  

| Host Path           | Container Path        | Description                               |
|---------------------|-----------------------|-------------------------------------------|
| `deploy/.env`       | `/app/.env`            | Configuration environment variables         |
| `deploy/projects/`  | `/app/projects`       | Project data, assets, and `.arcreel.db` SQLite file  
| `deploy/logs/`      | `/app/logs`           | Application logs                           |
| `deploy/vertex_keys/` | `/app/vertex_keys`    | Google Vertex AI API credential files     |
| `deploy/claude_data/` | `/root/.claude`       | Agent runtime persistent data             |

Filesystem schema ensures that both SQLite DB and project media/assets persist consistently. It is critical never to back up only the database without the media assets folder as the data together reflect coherent state.  
(Sources: `deploy/docker-compose.yml` lines 10-80, `website/docs/ops/deployment.md:24-78`)

### 2. Production Deployment with PostgreSQL

- Supports more robust concurrent access, backup, and operational needs.  
- Uses a PostgreSQL database running inside a sidecar container, accessed via an environment variable-based `DATABASE_URL`.  
- Required password configuration for the PostgreSQL instance must be set in a `.env` file in the production deployment directory `deploy/production/.env`.  
- If password contains URL-reserved characters, an additional environment variable with the percent-encoded password suffix `_URLENCODED` must be defined and referenced in the `docker-compose.yml`.  
- Volume mounts include persistent paths for PostgreSQL data, project assets, logs, credentials, and agent data:  

| Host Path                 | Container Path       | Description                             |
|---------------------------|----------------------|---------------------------------------|
| `deploy/production/pgdata/` | PostgreSQL data dir | PostgreSQL cluster persistent storage |
| `deploy/production/projects/` | `/app/projects`    | Project data and media assets          |
| `deploy/production/logs/`  | `/app/logs`          | Application logs                      |
| `deploy/production/vertex_keys/` | `/app/vertex_keys` | Vertex AI credentials                  |
| `deploy/production/claude_data/` | `/root/.claude`   | Agent persistent data                  |
| `deploy/production/.env`  | `/app/.env`          | Authentication and PostgreSQL config   |

- The production deployment **does not** use SQLite at all and the `.arcreel.db` file in the projects directory is ignored.  
- Database migrations are run automatically by Alembic on startup to adjust schema versions.  
(Sources: `deploy/production/docker-compose.yml:1-50`, `website/docs/ops/deployment.md:80-142`)

---

## Environment Variables

ArcReel's environment variables configure authentication, database connection, logging, and more.

Key variables include:

| Variable            | Default / Notes                                                           | Recommendation                  |
|---------------------|--------------------------------------------------------------------------|--------------------------------|
| `AUTH_USERNAME`     | `admin`                                                                    | Change as needed                |
| `AUTH_PASSWORD`     | Empty initially; auto-generated on first run if unset                    | Always set strong passwords in production for security |
| `AUTH_TOKEN_SECRET` | Empty initially; auto-generated if unset (forces logouts on restart)    | Use fixed, long-lived secret in production |
| `AUTH_ENABLED`      | `true`                                                                    | Do not disable for remote setups; disables auth if set to false |
| `LOG_LEVEL`         | `INFO`                                                                    | Change to `DEBUG` to troubleshoot temporarily |
| `POSTGRES_PASSWORD` | No default; required only for production                                 | Use a strong password, preferably hex for ease in URIs |
| `POSTGRES_PASSWORD_URLENCODED` | For passwords with special chars; percent-encoded                | Use with altering DATABASE_URL in compose file |
| `DATABASE_URL`      | `sqlite+aiosqlite:///./projects/.arcreel.db` (default)                   | Override for production PostgreSQL deployment |
| `TZ`                | `Asia/Shanghai`                                                           | Override in compose for correct timezone |
| `CORS_ORIGINS`      | `"*"` (permissive)                                                        | Set to explicit Origins for credentialed CORS requests |
| `MCP_PUBLIC_URL`    | Optional URL to the MCP endpoint                                         | Fill only if you use OAuth-discovery clients |

Sensitive credentials such as provider API keys and Google Vertex credentials must be kept outside git and managed via the WebUI or environment, not committed.  
(Sources: `.env.example:6-119`, `website/docs/ops/deployment.md:150-191`)

---

## Database Initialization, Alembic Migrations, and Repository Layer

ArcReel uses SQLAlchemy ORM with Alembic for managing schema, compatible with both SQLite (via `aiosqlite`) and PostgreSQL (`asyncpg`) asynchronous drivers.

### Key Migration Details

- Alembic environment (`alembic/env.py`) defines dialect-aware functions and migration logic:  
  - Suppresses false drift reports on SQLite due to type differences (e.g., `VARCHAR` vs `DateTime`) by customizing `_compare_type`.  
  - Migration `3c8b0ae43345` fixes truncated ISO timestamp values caused by SQLite batch alters by backing them out to placeholder timestamps.  
  - PostgreSQL migrations use native features such as `ALTER COLUMN TYPE TIMESTAMP WITH TIME ZONE`.  

- Automatic migrations run at application startup to keep the database schema current.  
- The database engine URL is injected from `DATABASE_URL` environment variable and used uniformly by all repositories managing data models.  
(Sources: `alembic/env.py:1-97`, `alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py:1-64`, `alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py:26-93`)

---

## SQLite to PostgreSQL Migration Guide

Users upgrading from the default single-container SQLite setup to production-grade PostgreSQL deployment are advised to follow a manual migration process using `pgloader` to transfer data safely.

### Migration Steps Summary

1. Backup the current SQLite database file (`.arcreel.db`) inside the projects volume.  
2. Configure PostgreSQL password and environment in production deployment `.env`.  
3. Use the `pgloader` tool inside the ArcReel container to map and copy tables from SQLite to PostgreSQL, carefully mapping source/destination tables.  
4. Verify row counts between old and new databases for important tables such as `tasks`, `api_calls`, `agent_sessions`, and `api_keys`.  

This method ensures consistency and safety during the upgrade process.  
(Sources: `deploy/production/MIGRATE-TO-POSTGRES.md:1-100`)

---

## Image Publishing, Multi-Arch Builds, and CI/CD Integration

ArcReel leverages GitHub Actions workflows for CI/CD, building, scanning, and publishing container images.

### Multi-Architecture Image Build and Push

- Builds Docker images for both `linux/amd64` and `linux/arm64` platforms, ensuring broad compatibility.  
- Tags images with branch names, git SHAs, and semantic version tags on release versions (e.g., `v1.2.3`, `latest`).  
- Pushes images to both GitHub Container Registry (`ghcr.io/arcreel/arcreel`) and Docker Hub repositories, synchronizing tags and digests.  
- Uses [`docker/setup-qemu-action`](https://github.com/docker/setup-qemu-action) and [`docker/setup-buildx-action`](https://github.com/docker/setup-buildx-action) for cross-platform builds.  

### Security and Vulnerability Scanning

- Scans each architecture variant with `Trivy` for critical and high vulnerabilities, producing SARIF reports uploaded as check annotations.  
- The release pipeline blocks deployment on critical unpatched vulnerabilities.  
- Reports non-blocking high severity issues without failing the pipeline.  

### Integration with Testing Pipeline

- The CI pipeline (in `.github/workflows/test.yml`) runs backend unit and integration tests, frontend builds and lint checks, type checking, import layering validation, and dependency hygiene checks before allowing container builds.  
- The test pipeline is optimized by domain filtering to run affected jobs only when related files change.  
(Sources: `.github/workflows/docker-edge.yml:1-133`, `.github/workflows/docker-release.yml:1-178`, `.github/workflows/test.yml:1-110`)

---

## Operator Deployment Guide

ArcReel officially supports two main deployment methods, detailed in `website/docs/ops/deployment.md` (also available in Chinese):

1. **Default Lightweight Deployment (SQLite)**  
   - Copy the `deploy/.env.example` to `.env` and configure authentication credentials.  
   - Use `docker compose up -d` inside the `deploy` directory to start the container.  
   - Validate service health via `curl http://localhost:1241/health`.  
   - Configure volume mounts as above to persist projects and logs.  

2. **Production Deployment (PostgreSQL)**  
   - Copy `deploy/production/.env.example` to `.env` and configure authentication and database passwords.  
   - Run `docker compose up -d` inside `deploy/production` folder.  
   - Review logs for both `arcreel` and `postgres` containers.  
   - Handle database migrations automatically at startup; ensure backups beforehand.  
   - Maintain volume mounts for PostgreSQL data and media assets distinctly.  

### Important Considerations

- Never disable authentication (`AUTH_ENABLED=false`) on publicly reachable systems.  
- Always back up both the database and the projects/media directories consistently.  
- For PostgreSQL passwords containing URL-special characters, define encoded variants and update the compose files accordingly.  
- Use environment variables to override logging levels and timezones if needed.  
- Keep sensitive API keys out of environment files and manage them securely via WebUI or secret stores.  
- Logs and database files are stored outside of the projects directory to avoid mistaken enumeration as project data.  

Operator commands for startup, logs, and health check:

```bash
# Start service
docker compose up -d

# Check running containers
docker compose ps

# Tail logs
docker compose logs -f arcreel

# Query health endpoint
curl -f http://localhost:1241/health
```

(Sources: `website/docs/ops/deployment.md:8-251`, `website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md:7-162`)

---

## Diagrams

### Deployment Volume Mounts and Component Mapping

```mermaid
graph TD
  subgraph HostFilesystem
    ENV_FILE["deploy/.env"]
    PROJECTS["deploy/projects/ / deploy/production/projects/"]
    LOGS["deploy/logs/ / deploy/production/logs/"]
    VERTEX_KEYS["deploy/vertex_keys/ / deploy/production/vertex_keys/"]
    CLAUDE_DATA["deploy/claude_data/ / deploy/production/claude_data/"]
    PG_DATA["deploy/production/pgdata/ (PostgreSQL only)"]
  end

  subgraph Container
    APP["server.app:app (FastAPI backend)"]
    DB_ENG["lib.db.engine:get_database_url()"]
    PROJ_MGR["lib.project_manager:ProjectManager"]
    SES_MGR["server.agent_runtime.session_manager:SessionManager"]
  end

  subgraph ExternalServices
    PG_DB["PostgreSQL (Postgres:18-alpine)"]
  end

  ENV_FILE -->|Loads| APP
  PROJECTS <--> PROJ_MGR
  VERTEX_KEYS --> SES_MGR
  CLAUDE_DATA <--> SES_MGR
  APP --> DB_ENG
  DB_ENG --> PG_DB
  PG_DATA --> PG_DB
```

### Multi-Architecture CI/CD Workflow Overview

```mermaid
flowchart LR
  A[GitHub push / tag]
    --> B[Check changed files (domain filter)]
    --> C[Run tests and static analysis]
    --> D{Success?}
    D -- Yes --> E[Build multi-arch images (amd64, arm64) using buildx]
    E --> F[Push images to GHCR and Docker Hub with tags]
    F --> G[Run Trivy vulnerability scans per arch]
    G --> H{Block on critical vulnerabilities?}
    H -- No --> I[Publish image tags: latest, semver, gitsha]
    I --> J[Mark release success]
    H -- Yes --> K[Fail release pipeline]
    D -- No --> L[Stop CI/Release]
```

---

## Summary

- ArcReel is containerized using a multi-stage Dockerfile producing a minimal runtime with frontend static files and FastAPI backend.  
- Deployment supports single-container SQLite mode for light usage, and multi-container production mode using PostgreSQL and persistent storage.  
- Environment variables configure authentication, database URL, and runtime options.  
- Alembic manages database schema migrations in a dialect-aware manner, with scripts to help migrate SQLite to PostgreSQL.  
- CI/CD pipelines automate multi-arch builds, scans, tests, and image publishing to GHCR and Docker Hub with security gates.  
- Operators have comprehensive deployment guidance covering configuration, volume mounts, upgrade paths, and logs monitoring.

**Sources:**  
- [Dockerfile:1-83]()  
- [deploy/docker-compose.yml:1-31]()  
- [deploy/production/docker-compose.yml:1-50]()  
- [website/docs/ops/deployment.md:8-251]()  
- [website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md:7-162]()  
- [alembic/env.py:1-97]()  
- [alembic/versions/3c8b0ae43345_fix_truncated_datetime_values.py:1-62]()  
- [alembic/versions/b942e8c5d545_unify_timestamps_and_add_fk.py:26-93]()  
- [.github/workflows/test.yml:1-110]()  
- [.github/workflows/docker-edge.yml:1-132]()  
- [.github/workflows/docker-release.yml:1-178]()

---

# Page: CI/CD Pipelines and Release

# 10.2 CI/CD Pipelines and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/afk-team-workflow/references/herdr-teammate.md
- .agents/skills/pr-ai-review-loop/references/faults.md
- .github/actionlint.yaml
- .github/actions/domain-filter/action.yml
- .github/dependabot.yml
- .github/workflows/codeql.yml
- .github/workflows/docker-edge.yml
- .github/workflows/docker-release.yml
- .github/workflows/market-publish-index.yml
- .github/workflows/market-validate.yml
- .github/workflows/nightly-full.yml
- .github/workflows/project-status-sync.yml
- .github/workflows/release-please.yml
- .github/workflows/sync-public-skills.yml
- .github/workflows/test.yml
- .pre-commit-config.yaml
- .release-please-config.json
- .release-please-manifest.json
- CHANGELOG.md
- Dockerfile
- frontend/package.json
- frontend/pnpm-lock.yaml
- pyproject.toml
- tests/conftest.py
- uv.lock
- website/docs/index.mdx
- website/docusaurus.config.ts
- website/package.json
- website/pnpm-lock.yaml
- website/tsconfig.json

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipelines utilized in the ArcReel project, detailing how GitHub Actions workflows are configured and orchestrated to ensure code quality, security, automated testing, market integration, and version management through release-please.

The CI/CD setup is designed to support the multi-domain ArcReel codebase, including backend (`server`), frontend (`frontend`), documentation site (`website`), and infrastructure configurations, enabling efficiency, consistency, and safety in automated code validation and releases.

---

## 1. Domain Filtering with Custom GitHub Action

### Purpose

ArcReel uses a specialized domain filtering step early in the workflow to detect which parts of the codebase are affected by a given change. This selective approach allows downstream jobs to run conditionally, saving time by skipping irrelevant workflows.

### Implementation

- The domain filter GitHub Action is defined in `.github/actions/domain-filter` and invoked by other workflows.
- It analyzes the changed files in the PR or push event and outputs booleans flags corresponding to domains:
  - `backend` — changes under `lib/`, `server/`, and related backend code.
  - `frontend` — changes under `frontend/`.
  - `docker` — changes involving Dockerfiles and compose configs.
  - `website` — changes in the documentation site.
  - `workflow` — changes in GitHub workflow files.

### Usage

- Example in `.github/workflows/test.yml` at lines 26–46:
  ```yaml
  jobs:
    changes:
      steps:
        - uses: actions/checkout@v7.0.1
        - uses: ./.github/actions/domain-filter
          id: domains
          with:
            full: ${{ inputs.full == true || (github.event_name == 'pull_request' && startsWith(github.head_ref, 'release-please--')) }}
      outputs:
        backend: ${{ steps.domains.outputs.backend }}
        frontend: ${{ steps.domains.outputs.frontend }}
        docker: ${{ steps.domains.outputs.docker }}
        website: ${{ steps.domains.outputs.website }}
        workflow: ${{ steps.domains.outputs.workflow }}
  ```
- Downstream jobs use these outputs in `if` expressions to selectively run based on affected domains.

---

## 2. Static Analysis Workflows

ArcReel enforces code quality and stricter standards through multiple static analysis tools running in parallel or chained jobs, primarily on the backend.

### Tools Integrated

- **Ruff** — A fast Python linter and formatter checker.
- **BasedPyright** — Static type checking for Python code.
- **Import-Linter** — Ensures import layering and module dependency constraints.
- **Deptry** — Dependency hygiene checker for unused or missing dependencies.
- **Zizmor** — Workflow configuration security check.

### Backend Static Analysis Job

- Runs on Ubuntu with Python 3.12.
- Steps include:
  - Lockfile consistency (`uv lock --check`).
  - Dependency installation (`uv sync`).
  - Ruff lint and format checks.
  - BasedPyright warnings.
  - Import layering validation.
  - Dependency hygiene checks.
  - Agent Runtime Profile integrity (`scripts/lint_agent_runtime_profile.py`).

- Defined in `.github/workflows/test.yml` under `backend-static` (lines ~71-114).

### Workflow Static Analysis

- Checks the YAML workflow files syntax and shell scripts through `actionlint`.
- Performs workflow security audit by running `zizmor` with medium severity threshold.
- Runs only if workflow files changed.

- Defined in `.github/workflows/test.yml` under `workflow-static` (lines ~47-70).

---

## 3. Test Matrix and Test Hygiene

### Test Jobs Setup

- The core test workflow divides tests into **unit** and **integration** suites:
  - Uses `pytest` with concurrency (`-n 4`).
  - Integration tests install system dependencies like `ffmpeg` for media processing.
- Coverage reports are generated and uploaded to Codecov.
- Test hygiene checks are run separately on both backend and frontend test files including a static audit of tests using `scripts/audit_tests.py`.

### Conditional Execution

- Test jobs only run if relevant backend or frontend files have changed, leveraging domain filter outputs.
- Test hygiene job runs if either backend or frontend domains changed.

### PostgreSQL Compatibility Checks

- Special compatibility tests run Alembic migrations and DB-touching tests on PostgreSQL 16 in a service container.
- Ensures schema migrations and DB queries remain compatible beyond default SQLite testing.

---

## 4. CodeQL Security Analysis

ArcReel integrates GitHub's CodeQL for static security analysis focused on code vulnerabilities.

### Key Details

- Runs on push, pull request to `main`, and weekly scheduled runs (Wednesdays at 09:22 UTC).
- Uses the domain filter to check which languages to analyze (`python` and/or `javascript-typescript`).
- Runs CodeQL analysis jobs only for affected languages and if relevant backend/frontend domains are touched.
- Applies a configuration file `.github/codeql/codeql-config.yml` for fine-tuning.

This ensures regular scanning of critical security issues in both backend Python and frontend TypeScript code.

---

## 5. Nightly Full Pipeline

- A scheduled workflow (`nightly-full.yml`) triggers full CI runs outside of pull requests.
- This pipeline usually runs on schedule to validate the entire codebase including all domains.
- Guarantees integration sanity and stability.

---

## 6. Market Workflows

- The ArcReel market integration has dedicated GitHub workflows for validating and publishing market index files.
- `market-validate.yml` runs checks on market data sources for correctness.
- `market-publish-index.yml` manages index publishing flows to make market entries available via the ArcReel UI.
- These workflows are triggered on pushes to market source files and run in conjunction with domain filter checks.

---

## 7. Release Versioning with release-please

### Purpose

- ArcReel uses `release-please` GitHub Action for automated semantic versioning and changelog maintenance.

### Workflow Details

- Located in `.github/workflows/release-please.yml`.
- Runs on `push` to `main` branch.
- Authenticates as a GitHub App with permissions to write to contents, issues, and pull requests.
- Automatically generates release PRs that update version markers (e.g., `pyproject.toml` version).
- Includes a step that checks out the generated release PR branch and synchronizes the Python `uv.lock` lockfile with the new version in `pyproject.toml`, committing and pushing the updated lockfile back to the release PR branch.
  
This synchronization resolves consistency between version metadata and dependency lock files.

### Release Manifest

- `.release-please-manifest.json` holds the current version `"0.31.0"` tracked by release-please.

---

## 8. Data Flow Across CI/CD Pipelines

The pipelines flow through these general phases:

1. **Domain Filtering**: Changes analyzed to determine affected domains.
2. **Static Analysis**:
   - Workflow security (zizmor), syntax linting (actionlint)
   - Backend linting (ruff), type-checking (basedpyright), dependency audit (deptry), import layer rules (import-linter)
3. **Testing**:
   - Unit/integration test matrix with concurrency
   - PG compatibility and test hygiene gate
4. **Security Scan**: CodeQL runs on relevant backend/frontend code
5. **Market Validation & Publishing**: For endpoint market integration
6. **Release Automation**: 
   - `release-please` triggers version bump and changelog management
   - Lockfile sync after version update

---

## 9. Diagram: CI/CD Job Domains and Corresponding Code Areas

```mermaid
flowchart TB
    subgraph Domain_Filter["Domain Filter Action"]
        DOM["Changed files analysis"]
    end

    subgraph Backend["Backend (lib/, server/)"]
        RUFF["Ruff Lint"]
        BPY["BasedPyright Typecheck"]
        IMP["Import-Linter"]
        DEP["Deptry"]
        TEST["Pytest (Unit & Integration)"]
        PG_COMP["Postgres Compatibility"]
        CODEQL["CodeQL Security Scan"]
    end

    subgraph Frontend["Frontend (frontend/)"]
        ESLINT["Typecheck & ESLint (Vitest)"]
        TEST_FE["Vitest Test Suite"]
        CODEQL_FE["CodeQL Security Scan"]
    end

    subgraph Docs["Documentation (website/)"]
        DOCS_BUILD["Docs Build & Lint"]
    end

    subgraph Market["Endpoint Market"]
        MK_VAL["Market Validation"]
        MK_PUB["Market Publish"]
    end

    subgraph Release["Release Automation"]
        REL_PLS["release-please PR and Version Sync"]
    end

    DOM -->|backend=True|RUFF
    DOM -->|backend=True|BPY
    DOM -->|backend=True|IMP
    DOM -->|backend=True|DEP
    DOM -->|backend=True|TEST
    DOM -->|backend=True|PG_COMP
    DOM -->|backend=True|CODEQL
    DOM -->|frontend=True|ESLINT
    DOM -->|frontend=True|TEST_FE
    DOM -->|frontend=True|CODEQL_FE
    DOM -->|website=True|DOCS_BUILD
    DOM -->|market_source_changed|MK_VAL
    DOM -->|market_source_changed|MK_PUB

    RUFF --> REL_PLS
    TEST --> REL_PLS
    MK_PUB --> REL_PLS
```

---

## 10. Diagram: Release-please Workflow and Lockfile Synchronization Steps

```mermaid
sequenceDiagram
    participant GH as GitHub
    participant RP as release-please Action
    participant Checkout as Checkout Release PR Branch
    participant UV as uv CLI Tool

    GH->>RP: Push on main triggers workflow
    RP->>GH: Create release PR with version bump
    RP->>Checkout: Checkout release PR branch
    Checkout->>UV: Run `uv lock` (update uv.lock)
    UV->>Checkout: Detect lockfile changes
    Checkout->>GH: Commit and push uv.lock sync
    GH->>RP: Merge release PR triggers actual release
```

---

## Summary

- ArcReel leverages a sophisticated, domain-aware CI pipeline with diverse static analyses ensuring code correctness, dependency hygiene, and layering contracts.
- The testing is split into unit, integration, and database compatibility matrices, with additional hygiene audits.
- Security is enforced with scheduled and event-triggered CodeQL scans.
- Market-specific validation and publishing pipelines maintain endpoint ecosystem health.
- Automated release-please integration ensures semantic versioning consistency and metadata synchronization, including Python dependency lockfile updates.

This orchestration fosters a robust development lifecycle, balancing efficiency with thorough validation.

---

**Sources:**

- `.github/workflows/test.yml:1-200`  
- `.github/workflows/codeql.yml:1-90`  
- `.github/workflows/release-please.yml:1-70`  
- `.release-please-manifest.json:1-3`  
- `.github/actions/domain-filter/action.yml` (implicit by usage in workflows)  
- `pyproject.toml:1-179` (tool dependencies for static analysis and versioning)

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .codecov.yml
- .release-please-config.json
- .release-please-manifest.json
- CHANGELOG.md
- docs/testing/mutmut-runbook.md
- frontend/package.json
- frontend/vitest.config.ts
- lib/infra/subprocess_deadline.py
- lib/infra/thumbnail.py
- lib/speech/audio_utils.py
- pyproject.toml
- scripts/audit_tests.py
- scripts/decorator_census.py
- tests/conftest.py
- tests/fakes.py
- tests/integration/lib/db/test_db_engine_fork.py
- tests/integration/lib/infra/__init__.py
- tests/integration/lib/infra/test_subprocess_deadline.py
- tests/integration/lib/speech/test_audio_utils.py
- tests/integration/server/routers/test_capability_overrides_api.py
- tests/integration/test_mutmut_fork_isolation.py
- tests/mutmut_plugin.py
- tests/unit/lib/custom_provider/test_custom_backends.py
- tests/unit/lib/custom_provider/test_custom_provider_factory.py
- tests/unit/lib/infra/test_subprocess_deadline.py
- tests/unit/lib/infra/test_thumbnail_fallback.py
- tests/unit/scripts/test_audit_tests.py
- tests/unit/scripts/test_decorator_census.py
- uv.lock

</details>



ArcReel utilizes a robust testing infrastructure centered around `pytest` for the Python backend and a zero-warning ESLint/TypeScript policy for the React frontend. The suite is designed to ensure high reliability across the media generation pipeline, the AI agent runtime, and the database layer.

## Backend Testing Suite

The backend test suite is built on `pytest` and `pytest-asyncio`. It targets the core logic in `lib/` and the API layer in `server/`.

### Core Configuration and Fixtures

Shared testing logic is centralized in `tests/conftest.py`. This file provides critical fixtures that manage global state and external dependencies during test execution.

*   **Database Isolation**: The `meta_store` fixture provides an async `SessionMetaStore` backed by an in-memory SQLite database [tests/conftest.py:300-308](). This ensures that tests do not leak state between runs and operate on a clean schema defined by the `Base` metadata [tests/conftest.py:299](). For `mutmut` mutation testing, a unique temporary SQLite database is created for each worker process to ensure isolation and prevent implicit dependencies between tests [tests/conftest.py:53-56]().
*   **Singleton Management**: Fixtures for `SessionManager` [tests/conftest.py:311-318]() and `GenerationQueue` [tests/conftest.py:321-336]() handle the initialization and teardown of system singletons. The `generation_queue` fixture specifically resets the `_QUEUE_INSTANCE` module-level variable to `None` after each test to prevent cross-test contamination [tests/conftest.py:332-334]().
*   **Media Mocking**: The `make_test_video` utility uses `ffmpeg` with the `lavfi` (Libavfilter) `color` source to generate valid, minimal (64x64) MP4 files for testing video processing logic without requiring real AI generation [tests/conftest.py:220-240]().
*   **I18n Testing**: The `make_translator` fixture allows testing of localized strings by binding a fixed locale to the `lib.i18n` translation function [tests/conftest.py:340-347]().
*   **Sandbox Check Stub**: The `stub_sandbox_check` fixture mocks `server.app.check_sandbox_available` to return `True`, preventing tests from failing due to host-specific sandbox environment issues, except for `test_startup_assertions.py` which specifically tests this functionality [tests/conftest.py:111-124]().
*   **Offline DNS**: The `offline_dns` fixture monkeypatches `asyncio.base_events.BaseEventLoop.getaddrinfo` to resolve all hostnames (except IP literals and "localhost") to a private IP address (`203.0.113.10`), preventing real DNS lookups during tests [tests/conftest.py:137-145]().
*   **Profile Environment**: The `profile_env` fixture sets up a minimal agent runtime profile directory for each pytest worker, ensuring isolated profile configurations [tests/conftest.py:156-172]().

### Test Factories and Fakes

To facilitate complex integration tests, the suite uses "Fakes" to simulate external AI SDKs and backends, and "Factories" to reduce boilerplate when creating data models.

*   **FakeSDKClient**: Simulates the Claude Agent SDK. It implements the async-context-manager protocol and the narrow surface the actor touches: `query`, `interrupt`, and `receive_response` [tests/fakes.py:174-194]().
*   **Model Factories**: `tests/factories.py` provides helpers which return objects with sensible defaults for `GenerationQueue` or `SessionMetaStore` tests.
*   **Import Smoke Tests**: `tests/test_imports.py` performs parameterized imports of core modules to catch circular dependencies and import-time side effects [tests/test_imports.py:1-73]().
*   **Registry Consistency**: `tests/test_registry_consistency.py` ensures that the keys in `MediaGenerator.OUTPUT_PATTERNS`, `VersionManager.RESOURCE_TYPES`, and `VersionManager.EXTENSIONS` are always in sync [tests/test_registry_consistency.py:1-31]().
*   **Fake Project Asset Mutation**: The `FakeProjectAssetMutationMixin` provides production-shaped asset mutation contracts for router fakes, allowing tests to simulate project asset updates, renames, and deletions [tests/fakes.py:44-134]().

### Testing Tiers and Marker Enforcement

The backend tests are categorized into distinct tiers using `pytest` markers, enforced by `pyproject.toml` [pyproject.toml:92-97]():

*   `@pytest.mark.unit`: Fast, isolated tests that do not touch real I/O or external services.
*   `@pytest.mark.integration`: Tests for real collaboration across modules; mocking of public entry points of the module under test is forbidden.
*   `@pytest.mark.e2e`: End-to-end tests that depend on real external resources (remote APIs, large language models, heavy `ffmpeg` operations). These are skipped by default in CI.
*   `@pytest.mark.sqlite_only`: Tests specific to SQLite behavior or fixtures, skipped by PostgreSQL CI jobs.
*   `@pytest.mark.uses_db`: Tests that interact with a real database (repository, DAO, ORM, migrations). This marker is automatically injected by `conftest.py` based on fixture usage.

The `pyproject.toml` also configures `pytest` with strict markers, a timeout of 120 seconds (using the `signal` method for graceful failure), and `asyncio_mode = "auto"` [pyproject.toml:80-89]().

### Infrastructure Integration Diagram

The following diagram illustrates how the testing infrastructure bridges the gap between natural language test requirements and code entities.

**Testing Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Test the Agent Session'"]
        B["'Test Video Generation'"]
        C["'Test DB Persistence'"]
        D["'Test Registry Sync'"]
        E["'Test Project Asset Mutations'"]
        F["'Test Sandbox Availability'"]
        G["'Test Network Isolation'"]
    end

    subgraph "Code Entity Space (tests/)"
        A --> A1["session_manager fixture"]
        A1 --> A2["FakeSDKClient"]
        B --> B1["make_test_video()"]
        B1 --> B2["ffmpeg lavfi"]
        C --> C1["meta_store fixture"]
        C1 --> C2["sqlite+aiosqlite:///:memory:"]
        D --> D1["test_resource_registries_have_consistent_keys"]
        E --> E1["FakeProjectAssetMutationMixin"]
        F --> F1["stub_sandbox_check fixture"]
        G --> G1["offline_dns fixture"]
    end

    subgraph "System Implementation"
        A2 -.-> S1["server.agent_runtime.session_manager.SessionManager"]
        B2 -.-> S2["lib.generation.media_generator.MediaGenerator"]
        C2 -.-> S3["lib.db.base.Base"]
        D1 -.-> S4["lib.artifacts.version_manager.VersionManager"]
        E1 -.-> S5["lib.project.project_manager.ProjectManager"]
        F1 -.-> S6["server.app.check_sandbox_available"]
        G1 -.-> S7["asyncio.base_events.BaseEventLoop.getaddrinfo"]
    end
```
**Sources:** [tests/conftest.py:35-124](), [tests/fakes.py:44-134](), [tests/fakes.py:174-194](), [tests/test_registry_consistency.py:1-31]()

---

## Frontend Testing

The frontend uses `Vitest` for its testing framework, configured via `frontend/vitest.config.ts`.

*   **Test File Inclusion**: Only files matching `src/**/*.test.{ts,tsx}` are included, ensuring consistency with ESLint rules and `scripts/audit_tests.py` [frontend/vitest.config.ts:23]().
*   **Environment**: Tests run in a `jsdom` environment [frontend/vitest.config.ts:24]().
*   **Setup Files**: `src/test/setup.ts` is used for global test setup [frontend/vitest.config.ts:25]().
*   **Mocks and Cleanup**: `restoreMocks: true` and `clearMocks: true` ensure a clean state between tests [frontend/vitest.config.ts:26-27]().
*   **Module Aliases**: `@lobehub/icons` and its subpath imports are mocked to avoid ESM directory import errors [frontend/vitest.config.ts:11-17]().
*   **Coverage**: `v8` is used as the coverage provider, including `src/**/*.{ts,tsx}` and excluding test-related files, mock files, `main.tsx`, and `vite-env.d.ts` [frontend/vitest.config.ts:28-32](). Coverage reports are generated in `text`, `json-summary`, and `lcov` formats [frontend/vitest.config.ts:33]().
*   **Scripts**: `package.json` defines scripts for running tests (`vitest run`), watching tests (`vitest`), and generating coverage reports (`vitest run --coverage`) [frontend/package.json:19-21]().

**Sources:** [frontend/vitest.config.ts:1-35](), [frontend/package.json:19-21]()

## Code Quality and CI Workflow

ArcReel enforces strict code quality standards through automated tools and GitHub Actions.

### GitHub Actions Pipelines

The `test.yml` workflow defines the primary CI pipeline [ .github/workflows/test.yml:1-109]():

1.  **Backend Tests**:
    *   Installs system dependencies (`ffmpeg`, `mediainfo`) [.github/workflows/test.yml:23]().
    *   Performs linting and formatting checks using `ruff` [.github/workflows/test.yml:29]().
    *   Runs tests with a mandatory **80% coverage threshold** for `lib/` and `server/` [.github/workflows/test.yml:32]().
2.  **Postgres Integration**:
    *   Specifically tests the `agent_session_store` against a real PostgreSQL 16 service [.github/workflows/test.yml:34-73]().
    *   Runs `alembic upgrade head` to verify migration compatibility [.github/workflows/test.yml:68]().
3.  **Frontend Tests**:
    *   Uses `pnpm` to run type checking, linting, and vitest coverage [.github/workflows/test.yml:75-108]().

### Docker and Deployment CI

The `docker.yml` workflow automates the build and push of multi-platform images (`linux/amd64`, `linux/arm64`) to the GitHub Container Registry (GHCR) [.github/workflows/docker.yml:42-53]().

### CI Pipeline Data Flow

This diagram shows the flow of a code change through the automated testing infrastructure.

**CI/CD Pipeline Data Flow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant UV as uv (Backend)
    participant PG as PostgreSQL Service
    participant PNPM as pnpm (Frontend)

    Dev->>GHA: git push
    rect rgb(240, 240, 240)
        Note right of GHA: backend-tests job
        GHA->>UV: ruff check
        GHA->>UV: pytest --cov-fail-under=80
    end
    rect rgb(240, 240, 240)
        Note right of GHA: session-store-postgres job
        GHA->>PG: spin up container
        GHA->>UV: alembic upgrade head
        GHA->>UV: pytest tests/agent_session_store/
    end
    rect rgb(240, 240, 240)
        Note right of GHA: frontend-tests job
        GHA->>PNPM: pnpm typecheck
        GHA->>PNPM: pnpm test:coverage
    end
```
**Sources:** [.github/workflows/test.yml:1-109](), [Dockerfile:1-66]()

---

## Coverage Gates

Backend code coverage is enforced at an 80% threshold for `lib/` and `server/` directories [pyproject.toml:100-101](). The `pytest-cov` plugin is used for this purpose. Configuration for `coverage.py` specifies `show_missing = true` and `skip_empty = true`, with common boilerplate lines excluded from coverage calculations [pyproject.toml:105-110]().

Frontend code coverage is also enforced, with `vitest` configured to include `src/**/*.{ts,tsx}` and exclude specific test-related and boilerplate files [frontend/vitest.config.ts:29-31]().

**Sources:** [pyproject.toml:100-110](), [frontend/vitest.config.ts:29-31]()

## `scripts/audit_tests.py`

The `scripts/audit_tests.py` script performs static analysis on test files to identify and flag anti-patterns that reduce test effectiveness or maintainability. It acts as a gate, exiting with a non-zero code if violations are found, enforcing a zero-tolerance policy without baselines or exemptions [scripts/audit_tests.py:29-30]().

The script checks for several categories of violations:

*   **"Testing the Mock Itself" (`NO-ASSERTION`, `DOUBLE-ONLY`)**: Identifies test functions where all assertions are on mock call records (`assert_called*`, `call_args*`) without any assertions on return values, state, or side effects [scripts/audit_tests.py:3-6](). It also flags cases where mock attributes like `called` or `call_count` are asserted on non-mock objects [scripts/audit_tests.py:63-92]().
*   **Patching Public Entry Points or Private Symbols (`PATCH-PUBLIC`, `PATCH-PRIVATE`)**: Detects `patch` or `monkeypatch.setattr` calls targeting `lib.` or `server.` modules that modify private symbols (prefixed with `_`) or, for integration tests, patch the public entry points of the module under test [scripts/audit_tests.py:7-10]().
*   **Shared Facility Structure (`CONFTEST-IMPORT`, `CONFTEST-OVERRIDE`, `CONFTEST-DUPLICATE`, `CONFTEST-LOCAL`)**: Flags issues related to `conftest.py` files, such as importing `conftest` directly, defining fixtures with the same name as an active `conftest`, or duplicate fixture definitions across multiple files [scripts/audit_tests.py:11-13]().
*   **File Morphology (`NAME-SPLIT`, `SIZE-LIMIT`, `FE-TESTS-DIR`)**: Checks for undesirable file naming conventions (e.g., `_more`, `_full` suffixes), files exceeding a line limit (3000 lines) [scripts/audit_tests.py:44](), and frontend test files located in `__tests__/` directories [scripts/audit_tests.py:14-16]().
*   **Duplicate Test Cases (`DUPLICATE-TEST`)**: Identifies identical test function bodies within the same file, or parameterized test cases that are effectively duplicates [scripts/audit_tests.py:17-20]().

**Sources:** [scripts/audit_tests.py:1-214](), [tests/unit/scripts/test_audit_tests.py:1-192]()

## Mutation Testing with `mutmut`

Mutation testing is performed using `mutmut` to assess the quality of the test suite by introducing small changes (mutations) to the code and checking if existing tests fail. A dedicated runbook `docs/testing/mutmut-runbook.md` guides the process.

### Environment Setup

`mutmut` is installed into a separate dependency group `mutation` using `uv sync --group mutation` [docs/testing/mutmut-runbook.md:10](). This ensures `mutmut` is available in the `.venv` for the mutation process.

### Running a Batch

1.  **Module Selection**: Modules are selected from `lib/` and `server/` (excluding `server/routers`) based on criteria like test coverage and code volume. A `scripts/decorator_census.py` script helps identify files with a high percentage of decorator-skipped lines, which are less suitable for mutation testing [docs/testing/mutmut-runbook.md:20-25]().
2.  **Execution**: The `mutmut run` command is executed with the `only_mutate` option in `pyproject.toml` specifying the target modules [docs/testing/mutmut-runbook.md:36-39](). Parallel execution is enabled by default, with `tests/mutmut_plugin.py` and `tests/conftest.py` ensuring isolation and proper cleanup of temporary databases for each worker [docs/testing/mutmut-runbook.md:41-42]().
3.  **Baseline Storage**: After a run, `mutants/**/*.meta` files are copied to a baseline directory for comparison in subsequent runs [docs/testing/mutmut-runbook.md:43-44]().

### Interpreting Results

`mutmut` results are primarily read from the `.meta` files, which contain the `pytest` exit code for each mutant. Exit codes other than `1` (killed) or `0` (survived) are reviewed, especially timeouts and segmentation faults [docs/testing/mutmut-runbook.md:55-62]().

### Timeout Review

Timeouts are re-verified by running only the associated tests for a specific mutant in a new process. This process uses `mutmut tests-for-mutant` to identify relevant test node IDs and then executes `pytest` with those IDs [docs/testing/mutmut-runbook.md:70-75]().

### Three-Layer Acceptance

After test suite modifications, a full re-run of `mutmut` is performed, and the results are compared against the baseline using `scripts/mutmut_compare.py` [docs/testing/mutmut-runbook.md:87-91](). This script generates a three-layer report:

*   **Reworked Mutants**: All mutants targeted by the current changes must be killed.
*   **Baseline Killed Mutants**: No previously killed mutants should become survivors.
*   **Baseline Survived Mutants (Untouched)**: If these are killed, it's noted, and equivalent mutants are handled specifically.

The process involves iterative refinement and re-evaluation, with strict rules for handling changes in source code that might invalidate previous mutation results [docs/testing/mutmut-runbook.md:96-116]().

**Sources:** [docs/testing/mutmut-runbook.md:1-123](), [pyproject.toml:69-71](), [pyproject.toml:80-89](), [pyproject.toml:92-97](), [scripts/decorator_census.py:1-194](), [tests/conftest.py:53-56](), [tests/mutmut_plugin.py:1-48]()

---

## Migration and DB Testing

Testing the database layer involves verifying both the current ORM schema and the migration path from legacy SQLite files.

*   **Alembic Lifecycle**: The `init_db` function handles the transition from `Base.metadata.create_all` to Alembic. It detects if tables exist without an `alembic_version` table and stamps the base revision to ensure smooth upgrades [lib/db/__init__.py:18-67]().
*   **Migration Verification**: The script `scripts/migrate_sqlite_to_orm.py` is used to verify the data transfer from legacy files (`.task_queue.db`, `.api_usage.db`, `.agent_data/sessions.db`) into the unified ORM database [scripts/migrate_sqlite_to_orm.py:1-203]().
*   **App Lifespan**: Tests in `tests/test_app_module.py` verify that the FastAPI lifespan correctly initializes the database via `init_db` and starts the `GenerationWorker` [tests/test_app_module.py:34-51]().

**Sources:** [lib/db/__init__.py:18-67](), [scripts/migrate_sqlite_to_orm.py:44-47](), [tests/test_app_module.py:34-51]()

---

# Page: Documentation Site and Contribution Workflow

# Documentation Site and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/afk-team-workflow/references/herdr-teammate.md
- .agents/skills/pr-ai-review-loop/references/faults.md
- .claude/skills/translate-docs/SKILL.md
- .claude/skills/translate-docs/scripts/translation-lock.mjs
- .claude/skills/translate-docs/scripts/translation-lock.test.mjs
- .github/dependabot.yml
- .out-of-scope/commercial-service-promotion.md
- CONTRIBUTING.md
- frontend/pnpm-lock.yaml
- scripts/mutmut_compare.py
- tests/unit/scripts/test_mutmut_compare.py
- website/docs/guide/faq.md
- website/docs/guide/jianying-export.md
- website/docs/guide/market.md
- website/docs/guide/providers.md
- website/docs/index.mdx
- website/docusaurus.config.ts
- website/i18n/en/docusaurus-plugin-content-docs/current.json
- website/i18n/en/docusaurus-plugin-content-docs/current/dev/contributing.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/faq.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/jianying-export.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/market.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/providers.md
- website/package.json
- website/pnpm-lock.yaml
- website/scripts/check-consistency.mjs
- website/scripts/markdown-scan.mjs
- website/scripts/markdown-scan.test.mjs
- website/scripts/sync-contributing.mjs
- website/scripts/update-docs-inventory.mjs
- website/tsconfig.json

</details>



This page describes the architecture and implementation details of the ArcReel documentation site, located in the `website/` directory, as well as the contribution workflow synchronizing the repository root `CONTRIBUTING.md` with the documentation site, and the quality gates contributors must meet. It covers configuration, bilingual documentation, local search, consistency checking scripts, translation lock, synchronization of contribution guidelines, and contributor quality gates enforced by CI.

---

## 1. Docusaurus Documentation Site (`website/`)

### Overview

The documentation site is implemented as a standalone Docusaurus v3 project within the `website/` subdirectory. It differs from the main frontend SPA in that it is a static documentation portal designed for developer and user reference.

Key features include:  
- Bilingual content with Chinese and English locales  
- Local full-text search on the built site  
- Strict consistency and link checking for quality control  
- Integration of markdown scan scripts to check headings and anchors  
- Translation locks to prevent outdated or orphaned translations

This site has an independent package root and lockfile (`website/package.json` and `website/pnpm-lock.yaml`), separated from the main frontend workspace to isolate docs dependencies and allow independent deployment.

### Configuration

The `website/package.json` scripts define the core commands for site lifecycle:  
- `start`: runs `pnpm sync-contributing` to synchronize `CONTRIBUTING.md`, then launches the Docusaurus dev server (`docusaurus start`).  
- `build`: runs the same sync script prior to a full dual-locale static site build (`docusaurus build`). Broken links or anchors cause build failures to maintain quality.  
- `serve`: serves the static build locally for preview.  
- `sync-contributing`: runs `scripts/sync-contributing.mjs` to copy the root `CONTRIBUTING.md` into the docs as a page.  
- `check-consistency`: runs checks on page inventory, orphan translations, heading anchor presence, and UI JSON key completeness (all described below).  
- lint, format, typecheck: standard static analysis and formatting commands.

The site uses core Docusaurus packages plus:  
- `@easyops-cn/docusaurus-search-local` for client-side local full-text search indexing (only works on static builds, not on dev server).  
- `@docusaurus/theme-mermaid` to support mermaid diagrams embedded in markdown.  

These dependencies and versions are locked in `website/pnpm-lock.yaml` (e.g., Docusaurus `3.10.2`, React `19.2.8`) to ensure stability.

### Bilingual Documentation and Localization

Localization follows Docusaurus conventions with separate locale subdirectories under `website/i18n/en/` and `website/i18n/zh/`, containing parallel translation files and docs. The bilingual docs live under corresponding subpath namespaces with ID and anchor consistency ensured by scripts and rules.

The `check-consistency.mjs` script validates consistency across locales, ensuring all source markdown pages and headings have explicit anchors `{#id}` shared by all locales to maintain uniform linking. It also detects orphan or stale translation files via integration with a translation-lock skill (see below).

### Local Search

Local search is powered by `@easyops-cn/docusaurus-search-local`, which builds a search index at site build time supporting English and Chinese tokenization. Because it requires static assets, search functionality is disabled in development mode (`pnpm start`) and only works after `pnpm build && pnpm serve`.

---

## 2. Consistency and Validation Scripts

### Markdown Scan (`website/scripts/markdown-scan.mjs`)

This utility exports functions for line-by-line scanning of markdown files to extract heading hashes, texts, and check for explicit anchors. It supports walking the docs directory trees recursively, enabling the following checks:

- Enforcing that **all headings** carry explicit anchor IDs of the form `{#id}` appended, which are used as cross-link targets.  
- Detecting duplicates or missing anchors.  
- Tracking JSX `<h2>`-style headings (except in exempted pages like `index.mdx`) which do not support `{#id}` syntax and should be explicitly exempted.

### Consistency Check (`website/scripts/check-consistency.mjs`)

The central CI consistency gate script executes multiple validations in sequence, failing the CI pipeline with a nonzero exit code if any issues are detected.

It validates:  
1. **Page Inventory**: uses `update-docs-inventory.mjs` (another script) to verify that documentation pages and their meta-data align with defined page responsibilities and inventory.  
2. **Orphan translations**: uses the `.claude/`-based translation-lock skill to detect translation files in the doc locales that no longer have corresponding source files, or otherwise orphaned translations.  
3. **Mandatory explicit anchors**: verifies via markdown scan that all doc headings have explicit `{#id}` anchors. Fails if missing or duplicates are found.  
4. **UI JSON completeness**: validates that localized UI JSON files (`i18n/en/...json`) contain all keys generated by the `docusaurus write-translations` command, ignoring some known omitted keys like dynamic copyright years.

This script ensures high-quality, consistent bilingual docs with reliable anchors and no stale translations.

---

## 3. Contribution Workflow and Synchronization of `CONTRIBUTING.md`

### Repository Root `CONTRIBUTING.md`

The main contribution guidelines are authored as `CONTRIBUTING.md` in the repository root. This file is the truth source of contribution process documentation in markdown with standard headings.

### Synchronization Script (`website/scripts/sync-contributing.mjs`)

Because the documentation site hosts developer reference docs separately under `website/docs/dev/contributing.md`, a custom sync script copies and transforms the root `CONTRIBUTING.md` into the site doc page.

Key points of this sync process:  
- Injects explicit heading anchors (`{#id}`) for each heading, matching the anchor IDs used for multilingual linking and anchors in the docs site.  
- Validates that all headings in the root `CONTRIBUTING.md` appear in a registered anchor map (`ANCHORS`) to avoid anchor drift.  
- Throws errors if duplicate anchors are created or if the anchor list and markdown heading structure diverge, enforcing synchronized anchor stability between root doc and site.  
- The resulting synced markdown file is placed at `website/docs/dev/contributing.md`, ignored by git (`.gitignore`).  

The sync script is invoked automatically before `pnpm start` and `pnpm build` in the `website/` scripts section.

### Mermaid Diagram: Contribution Doc Sync Workflow

```mermaid
flowchart TD
  RepoRoot["Repo Root CONTRIBUTING.md"]
  SyncScript["website/scripts/sync-contributing.mjs"]
  InjectAnchors["Inject explicit anchors {#id} validating ANCHORS map"]
  CheckDuplicates["Check duplicate / missing anchors"]
  WebsiteDoc["website/docs/dev/contributing.md (ignored by git)"]
  DocusaurusBuild["Docusaurus Build / Start scripts"]

  RepoRoot --> SyncScript
  SyncScript --> InjectAnchors --> CheckDuplicates --> WebsiteDoc
  DocusaurusBuild --> SyncScript
```

---

## 4. Contributor Quality Gates

### Quality Gates in CI

ArcReel imposes strict quality gates in CI on pull requests, which includes executing the docs consistency checks alongside code linting and testing.

The main gates related to the docs and contribution process are:  
- `pnpm sync-contributing` must run successfully and keep `dev/contributing.md` in sync with root.  
- `pnpm check-consistency` must pass without issues; failures indicate:  
  - Missing or duplicated heading anchors anywhere in docs, including the CONTRIBUTING page  
  - Orphan translation files existing in locale directories (detected via translation lock)  
  - UI JSON key omissions indicating incomplete translation keys  
  - Page inventory issues in the `update-docs-inventory` check

These checks ensure that contributions do not degrade documentation consistency, break cross-locale anchors, or accumulate stale translations.

### Contributor Workflow Summary

1. Contributors edit the root `CONTRIBUTING.md` to update contribution guidelines.  
2. Prior to documentation site build or start, the sync script copies and injects anchors into the site `contributing.md`.  
3. CI runs validation checks on anchors and translation consistency across all docs.  
4. If all pass, PR may be merged; otherwise contributors must fix detected issues.  

This maintains a single source of truth for contribution instructions while exposing it cleanly in the docs site for easy discoverability.

---

## 5. Summary and Data Flow Mermaid Diagram: Natural Language to Code Entities

```mermaid
flowchart TD
  SubgraphNaturalLanguage["Natural Language Space"]
  DocText["CONTRIBUTING.md text with headings"]
  Translations["Translated docs in i18n/<locale>/"]
  MarkdownDocs["Docs Markdown files in website/docs/"]
  Frontmatter["YAML Frontmatter with metadata"]

  end

  SubgraphCodeEntity["Code Entity Space"]
  SyncScriptJS["sync-contributing.mjs (website/scripts/)"]
  MarkdownScanJS["markdown-scan.mjs: scanMarkdownLines(), walkMarkdownFiles()"]
  ConsistencyCheckJS["check-consistency.mjs (CI CI/CD integration)"]
  DocusaurusConfig["docusaurus.config.ts (site config)"]
  NpmScripts["package.json scripts (start, build, check-consistency)"]
  LocalSearch["@easyops-cn/docusaurus-search-local plugin"]
  AnchorMap["ANCHORS Map (sync-contributing.mjs)"]

  end

  %% Flows
  DocText -->|read & anchor inject| SyncScriptJS
  Translations -->|check orphan translations| ConsistencyCheckJS
  MarkdownDocs -->|scan headings & anchors| MarkdownScanJS
  MarkdownScanJS --> ConsistencyCheckJS
  SyncScriptJS --> AnchorMap
  SyncScriptJS --> MarkdownDocs
  ConsistencyCheckJS -->|fail/pass| NpmScripts
  NpmScripts -->|invoke sync-check| DocusaurusConfig
  DocusaurusConfig --> LocalSearch

  classDef code fill:#f9f,stroke:#333,stroke-width:1px;
  class SyncScriptJS,MarkdownScanJS,ConsistencyCheckJS,DocusaurusConfig,NpmScripts,AnchorMap code;
```

---

## Appendix: Key Code and Config Locations

- **Docusaurus config and dependencies:** `website/package.json` and `website/pnpm-lock.yaml`.  
- **CONTRIBUTING.md root:** `./CONTRIBUTING.md`  
- **Contribution sync script:** `website/scripts/sync-contributing.mjs`  
- **Markdown scanning utility:** `website/scripts/markdown-scan.mjs`  
- **CI consistency check:** `website/scripts/check-consistency.mjs`  
- **Bilingual docs under:** `website/i18n/en/...` and `website/i18n/zh/...`  
- **Local search plugin:** configured within `docusaurus.config.ts` (not fully shown here)  

---

Sources:  
`website/package.json:1-64`  
`website/pnpm-lock.yaml:1-79`  
`CONTRIBUTING.md:1-142`  
`website/i18n/en/docusaurus-plugin-content-docs/current/dev/contributing.md:1-72`  
`website/scripts/sync-contributing.mjs:1-102`  
`website/scripts/check-consistency.mjs:1-188`  
`website/scripts/markdown-scan.mjs:1-...` (referenced but content partial)

---

# Page: Agentic Development Workflows

# Agentic Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/agent-browser/SKILL.md
- .agents/skills/frontend-design/SKILL.md
- .agents/skills/grilling/SKILL.md
- .agents/skills/handoff/SKILL.md
- .agents/skills/prototype/LOGIC.md
- .agents/skills/prototype/SKILL.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-github.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-gitlab.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-local.md
- .agents/skills/to-tickets/SKILL.md
- .agents/skills/triage/SKILL.md
- .agents/skills/wayfinder/SKILL.md
- .claude/settings.json
- .out-of-scope/per-model-output-token-limits.md
- .worktreeinclude
- skills-lock.json

</details>



This section documents how ArcReel leverages AI-assisted engineering tools and agentic workflows embedded within the repository itself, primarily in the `.agents/` and `.claude/` directories. These workflows define skills, rules, and automation pipelines that enable the AI agents to participate actively in ArcReel's own development process, including code review, issue management, and task execution.

As a **parent page**, this overview introduces the key agentic workflows, their roles, and interactions, while directing readers to detailed child pages for deep dives into workflow mechanics and governance.

---

## Overview of Agentic Development Tooling

The ArcReel repo is augmented by in-repo AI agents configured with specialized "skills" and governed by defined rulesets to automate and augment development tasks. These agents possess capabilities such as creating and triaging tickets, prototyping code, conducting PR reviews, and enforcing repo-specific etiquette and policies.

Agent abilities are codified as:

- **Skills**: Modular behavioral units stored under `.agents/skills/`, each describing a usage pattern or workflow.
- **Rules and Settings**: Configuration in `.claude/` defines agent permissions, environment integrations, and post-processing hooks.
- **Automation Integration**: Scripts and skill invocations automate common devops and codebase maintenance commands.

This agentic infrastructure turns traditional software pipelines into a collaborative human+AI workflow, notably improving iteration speed, code quality, and consistency.

---

## Major Agentic Workflows

### PR AI Review Loop

One of the core agent workflows is the **PR AI Review Loop**, implemented as a skill that continuously polls for PR snapshots and applies layered analysis and reviewer protocols using multiple LLMs and code analyzers.

- Employs polling scripts `poll.sh` and `query.sh` to obtain snapshots.
- Maintains decision indexes and ledgers to track reviewed rounds and consensus.
- Invokes multiple reviewer agents such as CodeRabbit, Gemini, Codex, and static analysis via CodeQL.
- Defines convergence criteria to determine when review consensus is reached.

This loop orchestrates automated, multi-tiered PR inspection resulting in actionable feedback and review decisions.

For implementation details, see the [PR AI Review Loop](#11.1) page.

---

### AFK Team Workflow and Repository Rules

The **AFK Team Workflow** skill structures multi-agent collaboration to manage code changes asynchronously and at scale.

- Supports spawn prompts to bootstrap agent roles: implementing, local reviewing, and review looping.
- Coordinates ledger and batch polling to track task status and progress across the agent teams.
- Includes robust recovery and handoff mechanisms to handle failures and agent shifts.
- The `.claude/rules` directory encodes behavioral constraints, command permissions, and settings governing agent conduct and capabilities.

Together, these elements form a resilient backbone ensuring disciplined and effective AI participation within the ArcReel repo development lifecycle.

For in-depth explanations, see the [AFK Team Workflow and Repo Rules](#11.2) page.

---

## Permissions and Automation

Agent permissions and automation hooks configured in `.claude/settings.json` define the commands and tools agents may invoke when operating inside this repo.

- Agents are granted scoped access to essential bash commands (`git`, `pnpm`, `uv`, `pytest`, `ruff`, etc.) enabling them to run tests, lint code, manage Git branches, and perform deployment tasks automatically.
- Several specialized MCP skills (e.g., `commit-commands:commit-push-pr`, `claude-api`, and GitHub API read actions) empower agents with contextual and external platform integration.
- Post-tool-use hooks automatically trigger linters and formatters to maintain code hygiene right after edits or writes.

This meticulous permission and hook design ensure agent operations are safe, auditable, and maintain consistency.

---

## Skills Library Composition

The agentic workflows rely on a rich set of open-source skills managed in `skills-lock.json`.

Among the curated skills are:

- Engineering-focused skills: `code-review`, `triage`, `to-tickets`, `handoff`, `prototype`, `diagnosing-bugs`, `research`, `wayfinder`, and others that provide structured cognitive workflows.
- Productivity and interactive skills: `grilling` (interviewing and probing), `teach`, and `wait-what`.
- Specialized support skills for frontend design, domain modeling, and codebase architecture enhancements.

This library offers a comprehensive palette of skills for the ArcReel agents to perform high-level and low-level dev tasks.

---

## Bridging Natural Language to Code Entities

A cornerstone of agentic development in ArcReel is the mapping from **Natural Language Space** (requirements, specs, and discussions) to **Code Entity Space** (classes, functions, files). This mapping enables agents to connect human intentions with concrete code targets for edits, reviews, and tests.

### Diagram: Natural Language to Code Entity Mapping for AI Review Loop

```mermaid
graph TD
  subgraph "Natural_Language_Space_(Review_Domain)"
    NL1["PR Description & Change Rationale"]
    NL2["Issue and Comment Threads"]
    NL3["Review Decision Criteria"]
  end

  subgraph "Agentic_Workflow_Components"
    SK1["pr-ai-review-loop Skill"]
    PS1["poll.sh / query.sh Scripts"]
    DI1["Decision Index / Ledgers"]
  end

  subgraph "Code_Entity_Space_(repo/.agents)"
    AG1[".agents/skills/pr-ai-review-loop/SKILL.md"]
    SC1[".agents/scripts/poll.sh"]
    SC2[".agents/scripts/query.sh"]
    DS1[".agents/decision-index/*"]
  end

  NL1 --> SK1
  NL2 --> SK1
  NL3 --> SK1
  SK1 --> PS1
  PS1 --> SC1
  PS1 --> SC2
  SK1 --> DI1
  DI1 --> DS1
  AG1 -. documents .-> SK1
```

### Diagram: Natural Language to Code Entity Mapping for AFK Team Workflow

```mermaid
graph TD
  subgraph "Natural_Language_Space_(Team_Workflow)"
    NL4["Agent Role Definitions"]
    NL5["Workflow Rules and Policies"]
    NL6["Task & Ledger Coordination"]
  end

  subgraph "Agentic_Workflow_Components"
    SK2["afk-team-workflow Skill"]
    RU1[".claude/rules"]
    SE1[".claude/settings.json"]
  end

  subgraph "Code_Entity_Space_(repo/.agents_and_.claude)"
    AF1[".agents/skills/afk-team-workflow/SKILL.md"]
    CU1[".claude/rules/*.yaml"]
    CS1[".claude/settings.json"]
  end

  NL4 --> SK2
  NL5 --> RU1
  NL6 --> SK2
  RU1 --> CU1
  SK2 -. documents .-> AF1
  SE1 -. configures .-> CS1
```

---

## Interrelation of Agentic Workflows

The two major workflows—PR AI Review Loop and AFK Team Workflow—integrate tightly:

- The PR AI Review Loop continuously scans the repository for new pull requests and applies multi-agent reviews and analysis.
- The AFK Team Workflow takes the outputs of reviews, spawning implementer and local reviewer roles autonomously, facilitating asynchronous task handoffs.
- Rulesets and credentials configured in `.claude/` govern both workflows to maintain repository integrity and agent discipline.

Together, they form a closed feedback and development automation loop that assists maintainers and developers in continuously improving ArcReel.

---

## Summary

ArcReel's own development is substantially agent-assisted. The multi-agent workflows encoded as skills provide structured, automated, and AI-augmented methods for reviewing code, triaging issues, generating prototypes, and enforcing repository rules.

- The **PR AI Review Loop** skill automates comprehensive code review using multiple LLMs and code analyzers.
- The **AFK Team Workflow** skill orchestrates multi-agent collaboration with defined roles and recovery mechanisms.
- Permissions and post-edit hooks securely integrate these agents into the repository for seamless automation.
- The agent skill library spans many engineering and productivity disciplines to enhance dev workflows.

For detailed operational and technical descriptions, see the linked child pages:

- [PR AI Review Loop](#11.1)  
- [AFK Team Workflow and Repo Rules](#11.2)

---

## References and Sources

- `.claude/settings.json:2-80`  
- `.agents/skills/grilling/SKILL.md:1-29`  
- `.agents/skills/agent-browser/SKILL.md:1-53`  
- `skills-lock.json:1-167`  
- `.agents/skills/to-tickets/SKILL.md:1-106`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-local.md:1-31`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-github.md:1-46`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-gitlab.md:1-47`  

---

This high-level overview serves as the gateway to understanding the integration of AI-assisted workflows in ArcReel's own engineering processes. Deeper operational mechanics and implementation details lie in the subsequent child pages referenced above.

---

# Page: PR AI Review Loop

# 11.1 PR AI Review Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/pr-ai-review-loop/SKILL.md
- .agents/skills/pr-ai-review-loop/references/reviewers.md
- .agents/skills/pr-ai-review-loop/scripts/classify_commits.sh
- .agents/skills/pr-ai-review-loop/scripts/poll.sh
- .agents/skills/pr-ai-review-loop/scripts/query.sh
- .agents/skills/pr-ai-review-loop/scripts/repo-context.sh
- .agents/skills/pr-ai-review-loop/scripts/test_quota_alerts.sh
- .agents/skills/pr-ai-review-loop/scripts/test_walkthrough_head.sh
- .agents/skills/pr-ai-review-loop/scripts/testdata/coderabbit_walkthrough_full_pr2620.txt
- .agents/skills/pr-ai-review-loop/scripts/testdata/coderabbit_walkthrough_incremental_pr2614.txt

</details>



This page documents the **pr-ai-review-loop** skill used in the ArcReel repository. This skill orchestrates the process of continuously polling, querying, and managing AI-assisted code reviews on pull requests (PRs). It ensures convergence of AI feedback from multiple reviewers and enables controlled, evidence-based decision-making towards PR acceptance with sufficient code quality assurance.

---

## Purpose and Scope

The **pr-ai-review-loop** skill automates the collection, indexing, and interpretation of AI-generated reviews on GitHub pull requests. It is designed for use by local implementers or delegated review-loop runners—not directly for GitHub UI reviewers.

Its key roles are:

- Poll AI reviewers' states and merge them into a minimal decision index.
- Expose query tools for deep inspection of review details on demand.
- Maintain ledgers of seen comments, review rounds, and decisions.
- Enforce reviewer protocols for multiple AI reviewers (CodeRabbit, Gemini, Codex, CodeQL).
- Define convergence criteria and progress metrics to declare PR review completion.

This page thoroughly explains the skill's snapshot architecture, data flow, key functions, reviewer protocols, and the metrics used to assess review convergence.

---

## 1. Snapshot Architecture: poll.sh and query.sh

At the core of the pr-ai-review-loop skill are two Bash scripts:

- `poll.sh`: Polls all AI reviewer states for a given PR and emits a minimal **decision index** alongside a large **full snapshot** of detailed review data.
- `query.sh`: Performs layer-2 lookups against the full snapshot to fetch detailed comment bodies, history, and other review artifacts on demand.

### 1.1 poll.sh — Polling and Indexing

`poll.sh` runs GitHub API queries to extract all relevant AI review artifacts for a PR: reviews, comments, reactions, CI checks, security alerts, etc. It then:

- Creates a **minimal index JSON** on stdout. This index exposes the essential decision-making facts without embedding large review bodies.
- Stores the **full snapshot** JSON with rich, full review bodies and metadata in a secure per-user temp directory (e.g. `/tmp/pr-ai-review-loop-<uid>/`), specifically named by repo and PR.
- Reads and leverages auxiliary ledgers:
  - A **rounds ledger** records per-PR review round completions and their timestamps, maintained by `round.sh`.
  - A **seen ledger** tracks every review/comment ID observed in any prior poll to detect new findings.

This architecture optimizes the loop for limited context budgets: only the minimal index is fed to an AI agent in real time, while full bodies are fetched as needed by `query.sh`.

The **index schema** ([.agents/skills/pr-ai-review-loop/scripts/poll.sh:1-94]()) includes:

- PR metadata: PR number, creation time, latest HEAD commit SHA, last push timestamp.
- Historical commits post PR creation (to identify incremental fix rounds).
- Per-reviewer summary objects:
  - CodeRabbit state, walkthrough comment, reviews, comments, and flags (e.g., paused, rate limited).
  - Gemini reviews and comments.
  - Codex reviews, comments, and reactions.
  - CodeQL checks and security alert status.
- Inline comments by reviewer bots, with severity and acknowledgment records.
- Convergence budgets: the number of completed review rounds (disposal batches).

Index entries contain IDs, flags, timestamps, and text previews (max 120 chars) but **never include full review bodies** for efficiency.

The snapshot file and ledger files are fully rebuilt on each poll to maintain a consistent, current state.

### 1.2 query.sh — Layer-2 Detail Lookup

`query.sh` runs queries against the full snapshot JSON to extract various detailed views:

- `details <id>...`: Fetch full text bodies of comments or review entries by their IDs.
- `gemini-latest-body`: Fetch the latest Gemini review summary body.
- `history`: Output a merged chronological history of all AI review comments and reviews, cleaned of noisy badges and HTML.
- `unacked <bot[bot]>`: List old inline comments from a given bot that remain unacknowledged.
- `index`: Reprint the last poll's decision index.

It aborts loudly with error codes and messages if the snapshot is missing, unknown commands are given, or invalid IDs requested.

Querying is thus layered: the AI agents receive the minimal index from `poll.sh` and asynchronously fetch details on demand via `query.sh`, balancing context size and latency.

See the query.sh script header for usage details and the jq filters used ([.agents/skills/pr-ai-review-loop/scripts/query.sh:1-161]()).

---

## 2. Decision Index and Ledgers

The core data objects maintained externally as files alongside the snapshot are:

### 2.1 Decision Index

- A minimal, derived JSON index emitted by `poll.sh` to stdout.
- Summarizes AI reviewers’ states, votes, findings, flags, and progress counters.
- Enables fast diff/compare logic to detect unchanged poll states (outputs `{no_change: true, ... }` lines).
- Used by review loop controllers to drive logic for when to react, re-poll, or conclude.

### 2.2 Round Ledger (`rounds.json`)

- Tracks the number of review **rounds** completed (batches of disposition on review findings).
- Each round corresponds to one full batch of fixes or disposition actions.
- Counts towards the **convergence budget**, typically defaulting evaluation at 3 rounds and hard stop at 6 rounds (configurable).
- Written and read by `round.sh` and `poll.sh`.

### 2.3 Seen Ledger (`seen.json`)

- Logs every review/comment ID observed in past polls.
- Used to detect new findings or new comments in current polls.
- Supports the `is_new` flag on findings.
- Ensures unique discovery and guards against missing stragglers.

---

## 3. Reviewer Protocols

The skill orchestrates four AI reviewers, each with specialized protocols:

| Reviewer       | Triggering                         | Coverage Completion                                    | Finding Extraction                          | Comments                                                          |
|----------------|----------------------------------|--------------------------------------------------------|---------------------------------------------|-------------------------------------------------------------------|
| **CodeRabbit** | Auto on PR open and on demand: sends `@coderabbitai resume` or `review` commands. | `walkthrough.reviewed_current_head == true` and not paused or in progress. | Reads new inline comments and review body. | Rate-limited states set `is_rate_limited` to suppress false positives. Only replies that actually advance the walkthrough count as coverage. |
| **Gemini**     | Auto on PR open, manual `/gemini review` with quota limits. | `reviewed_current_head == true` in submitted reviews or along-adopted review of commits with no new risks. | Reads inline and review summary bodies. | Reuses last coverage if commits since last review are only minor edits. Requires re-reviewed commits when touching new files or APIs. |
| **Codex**      | Auto triggered on PR open if no existing review after 5 minutes; manual fallback via `@codex review`. | Completion triggered by presence of special review comments signaling pass or acknowledgment reactions. | Reads inline and review body comments with priority on high severity. | Eyes (`👀`) reaction means ongoing review; `+1` reaction means silent pass for HEAD. |
| **CodeQL**     | Runs on every push automatically. | Exit gate requires all required CodeQL analyses to pass (`all_ok == true`) and no unresolved critical alerts. | Reads security alerts and their status in PR topology. | Human verification of alert legitimacy required; documented in PR comments and queries. |

These protocols are detailed in the reviewers.md reference file and implemented mainly in `poll.sh` logic ([.agents/skills/pr-ai-review-loop/scripts/poll.sh:1-94]()).

---

## 4. Convergence Criteria and Loop Progression

The goal of the PR AI review loop is **convergence** on mergeable code quality.

### 4.1 Review Judgment Principles

- Responsibility lies with the loop operator to validate AI findings for correctness, necessity, and root-cause resolution.
- Evidence must come from actual test failures, code causality, or contracts.
- Only defects introduced or aggravated by this PR are prioritized for fixing.
- Accepted fixes must form a coherent whole PR; multiple partial patches should be consolidated to the root cause.
- Non-blocking or out-of-scope issues may be recorded as pushback or deferred.

### 4.2 Completion Preconditions

At the time of convergence declaration, the PR's latest HEAD must:

- Have **effective coverage**: each participating reviewer’s findings cover all relevant code changes in this HEAD.
- All **substantial findings** must have been fixed, proven acceptable (via evidence), or clearly marked non-blocking.
- All required CI **quality gates are passing**, including CodeQL and security thresholds.
- No critical, unresolved risks remain, per the QA and security policy.

### 4.3 Round Advancement and Budget

- Each batch of fixes and dispositions counts as a **round**.
- The loop advances by polling updated reviewer states, integrating new findings, applying fixes, and marking rounds via `round.sh`.
- Budget defaults to 3 rounds of progressive review; 6 rounds is the hard maximum.
- Upon reaching the hard stop, final rounds for verification run, then the loop exits with either success or pending issues to hand back to the team lead.

### 4.4 Reporting and Handoff

- Loop status reports include current HEAD commit, rounds completed, verified fixes, and any pushback on comments.
- Any conflicting evidence or critical unresolved issues are elevated to the team lead (the "委派方") for final adjudication.
- Follow-up issues beyond documented scope are referenced separately.
- All decision logs and disposition are preserved along with the snapshot and ledgers.

---

## 5. Data Flow and Execution Sequence

```mermaid
flowchart TD
  A["Manual Trigger or Team Lead Request"]
  B["poll.sh runs: Fetch AI Reviews & PR Data"]
  C["Build Full Snapshot JSON (full review bodies)"]
  D["Derive Minimal Decision Index JSON"]
  E["Store snapshot, index, rounds ledger, and seen ledger"]
  F["query.sh performs detailed lookups on snapshot (on demand)"]
  G["Review Loop Agent processes the index and invokes fixes"]
  H["round.sh records fix batch completion rounds"]

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  H -.-> B
```

This design isolates large review bodies to snapshot files fetched asynchronously, allowing minimal inputs to AI agents and efficient processing of incremental reviewer states.

---

## 6. Bridging Natural Language Reviewers to Code Entities

Two diagrams show how natural reviewer bots correspond to code entities and scripts.

### 6.1 Reviewers and Corresponding Code Entities

```mermaid
graph TD
  CR[/"CodeRabbit"/]
  GEM["Gemini"]
  CA["Codex"]
  CQ["CodeQL"]

  CR -->|Bot user login: coderabbitai[bot]| poll[`poll.sh` JSON fields: .coderabbit.walkthrough, .coderabbit.reviews, .coderabbit.comments]
  GEM -->|Bot user login: gemini-code-assist[bot]| poll
  CA -->|Bot user login: chatgpt-codex-connector[bot]| poll
  CQ -->|Bot user login: github-advanced-security[bot]| poll

  poll -->|Snapshot JSON stored at /tmp/pr-ai-review-loop-<uid>/| snapshot_files["Full Snapshot JSON + ledgers"]
  poll -->|Minimal Decision Index| decision_index

  decision_index -->|query.sh reads snapshot for details| query_scripts["query.sh"]
```

### 6.2 Scripts and Ledger File Relationships

```mermaid
graph TD
  poll.sh["poll.sh (pr-ai-review-loop/scripts/poll.sh)"]
  query.sh["query.sh (pr-ai-review-loop/scripts/query.sh)"]
  round.sh["round.sh (records rounds ledger)"]
  ledger_seen["seen.json (comment/review IDs seen)"]
  ledger_rounds["rounds.json (round completions)"]
  snapshot["Full snapshot JSON (poll-<owner>-<repo>-<PR>.json)"]

  poll.sh --> snapshot
  poll.sh --> ledger_seen
  poll.sh --> ledger_rounds

  query.sh --> snapshot
  round.sh --> ledger_rounds
  round.sh --> ledger_seen
```

---

## 7. Key Utilities and Tests

- **classify_commits.sh**: Helps identify whether recent commits are "nit-only" or substantive, influencing review triggering and reuse policies ([classify_commits.sh:1-123]()).
- **test_walkthrough_head.sh**: Regression tests the correctness of CodeRabbit walkthrough commit anchoring logic, crucial for judging review coverage ([test_walkthrough_head.sh:1-144]()).
- **test_quota_alerts.sh**: Regression validates detection of CodeRabbit rate-limit banners and quota alerts to prevent invalid "completion" signals ([test_quota_alerts.sh:1-140]()).
- The reviewers.md document details the handling of identity, trigger logic, review coverage, comment extraction, and completion signals per bot ([references/reviewers.md]()).

---

## 8. Usage Notes and Commands

All commands run from `.agents/skills/pr-ai-review-loop` directory.

- To poll and index the entire AI review state for a PR:

```bash
bash scripts/poll.sh --repo-root <repo-root> <PR_NUMBER>
```

- To query full detail bodies by comment/review IDs or other views:

```bash
bash scripts/query.sh --repo-root <repo-root> <PR_NUMBER> details <id>...
bash scripts/query.sh --repo-root <repo-root> <PR_NUMBER> gemini-latest-body
bash scripts/query.sh --repo-root <repo-root> <PR_NUMBER> history
bash scripts/query.sh --repo-root <repo-root> <PR_NUMBER> unacked <bot[bot]>
bash scripts/query.sh --repo-root <repo-root> <PR_NUMBER> index
```

- To mark a review round as disposed and record fix batch outcomes:

```bash
bash scripts/round.sh --repo-root <repo-root> <PR_NUMBER> mark --implemented <n> --pushback <n> --note "根因与处置"
```

- To wait for new review input or automated results when blocking:

```bash
bash scripts/wait.sh --repo-root <repo-root> <PR_NUMBER>
```

---

## Summary

The **pr-ai-review-loop** skill provides an automated, repeatable workflow for polling and processing AI reviewer feedback on PRs with focus on actionable findings, root-cause disposition, and quality convergence. Its snapshot + index + ledger architecture enforces a minimal, reliable decision context for AI agents, while supporting multiple AI bots and continuous integration signals. This mechanism enables robust, evidence-driven, end-to-end AI-assisted code review cycles from PR creation to merge readiness.

---

## Sources

- `.agents/skills/pr-ai-review-loop/SKILL.md:1-58`  
- `.agents/skills/pr-ai-review-loop/references/reviewers.md:1-72`  
- `.agents/skills/pr-ai-review-loop/scripts/poll.sh:1-94`  
- `.agents/skills/pr-ai-review-loop/scripts/query.sh:1-161`  
- `.agents/skills/pr-ai-review-loop/scripts/classify_commits.sh:1-123`  
- `.agents/skills/pr-ai-review-loop/scripts/test_walkthrough_head.sh:1-144`  
- `.agents/skills/pr-ai-review-loop/scripts/test_quota_alerts.sh:1-140`  
- `.agents/skills/pr-ai-review-loop/scripts/repo-context.sh:1-65`

---

# Page: AFK Team Workflow and Repo Rules

# AFK Team Workflow and Repo Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/afk-team-workflow/SKILL.md
- .agents/skills/afk-team-workflow/references/handoff.md
- .agents/skills/afk-team-workflow/references/implementer.md
- .agents/skills/afk-team-workflow/references/local-reviewer.md
- .agents/skills/afk-team-workflow/references/recovery.md
- .agents/skills/afk-team-workflow/references/review-looper.md
- .agents/skills/afk-team-workflow/references/spawn-prompts.md
- .agents/skills/afk-team-workflow/scripts/batch-poll.sh
- .agents/skills/afk-team-workflow/scripts/ledger.sh
- .claude/rules/frontend-async-race.md
- .claude/rules/frontend-ui-conventions.md
- .claude/rules/onboarding-anchors.md
- .claude/settings.json
- .out-of-scope/per-model-output-token-limits.md
- .worktreeinclude

</details>



This page documents the detailed implementation and governance of the **afk-team-workflow** skill, the core automation that drives unattended multi-issue Spec or explicit-issue batches towards full integration or explicit shelving. It also covers the related `.claude/rules` and configuration settings that define agent permissions and behaviors specific to this repo's autonomous engineering workflows.

---

## Purpose and Scope

The **afk-team-workflow** skill orchestrates a multi-role, multi-stage AI agent team to execute and integrate a batch of GitHub issues with minimal human intervention (AFK = Away From Keyboard). It is designed to manage the entire lifecycle from planning an execution batch, through staged implementer/local-reviewer collaboration, to looping AI-based review and finally batch completion or pausing for manual input.

In addition, there are repo-level Claude agent rules and policies that govern permissible CLI/Skill commands, model calls, GitHub API scopes, and post-tool hooks essential for safe autonomous operations in this repository.

This documentation targets engineers and architects responsible for understanding, maintaining, or extending the AFK team orchestration skill and its operational guardrails.

---

## 1. AFK Team Workflow Overview

The AFK Team Workflow implements an unattended team-lead style execution of a batch of related issues (a Spec's child issues or a user-selected explicit issue list). The goal is to progress all issues to merged or shelved state without manual step-by-step intervention.

### Workflow Roles

- **Team-lead**: Plans, schedules, integrates, arbitrates; does not write code.
- **Implementer**: Independently realizes each issue's code changes.
- **Local reviewer**: Reuses the implementer's worktree to review, fix, and finalize the issue commit for integration.
- **Review looper**: Orchestrates automated review cycles for the staged batch PR until convergence or pausing conditions.

### High-Level Lifecycle Stages

1. **Batch Planning**: Generate a unique batch-id, fetch the full issue set and dependencies, confirm batch scope and approvals, create ledger for batch events.
2. **Executing Task Graph**: For each stage of the dependency graph, spawn agents for implementing and reviewing issues, integrate checked commits serially, and run automated review loops.
3. **Pause Boundaries**: Detect and pause on real business choices or uncovered Spec gaps, suspend agents, notify user.
4. **Closing**: Finalize the batch ledger, clean resources, produce retrospective and quality reports.

The key workflow runs unattended from batch start until full integration or explicit pausing, with the team-lead agent only intervening on critical conflicts or business policy decisions.

---

## 2. Batch Planning and Polling

The batch planning logic starts by assigning a **batch-id** for the run. For Spec-based batches, the format is:

```
spec-<N>-<UTC YYYYMMDD-HHMMSS>-<6 hex random>
```

For explicit issue lists, a shorter timestamped slug is used. If a previous ledger exists for the same scope and is open, user input is requested to either take over or create a new batch. This prevents overlapping unattended runs.

### Batch Poll Script

`batch-poll.sh` gathers issue data from GitHub:

- For Spec batches, fetches sub-issues of the Spec issue.
- For explicit issue batches, fetches each issue explicitly.

It extracts metadata including issue number, state, labels, assignees, and blocks relationships.

It queries GitHub's native dependency API if available, falling back on parsing issue body text for "Blocked by" sections if not.

The script outputs a JSON structure including all issues with their dependency graph and initial frontier of issues that are ready for autonomous action based on labels and blocker status.

This frontier set is then manually triaged by the team-lead for executable readiness.

---

## 3. Team Roles and Delegation via Spawn Prompts

Delegation of work to agents is done via structured spawn prompts in text format, passed absolute paths and contextual data.

### Implementer Prompt Example

```text
你是 afk-team-workflow 批次中 issue #<N> 的 implementer。读 <skill 目录绝对路径>/references/implementer.md 并按契约工作。
输入：repo-root=<path>；stage-branch=<branch>；issue-branch=issue/<N>；handoff=<repo-root>/.afk/<batch-id>/handoff-<N>.md。
补充：<必要背景信息；无则省略>
```

The implementer works in an isolated worktree branch `issue/<N>`, committing changes after passing TDD and quality gates, then appends a handoff note for the local reviewer.

### Local Reviewer Prompt Example

```text
你是 afk-team-workflow 批次中 issue #<N> 的 local-reviewer，未参与该 issue 实现。读 <skill 目录绝对路径>/references/local-reviewer.md 并按契约工作。
输入：worktree=<path>；issue-branch=issue/<N>；stage-branch=<branch>；start-sha=<implementer handoff 中的起始 SHA>；handoff=<repo-root>/.afk/<batch-id>/handoff-<N>.md。
补充：<必要背景信息；无则省略>
```

The local reviewer uses the implementer's worktree, performs code review, fixes, and quality gate validation, then delivers a single conventional commit with references.

### Review Looper Prompt Example

```text
你负责 afk-team-workflow 批次 stage <K> 的 AI review loop。读 <skill 目录绝对路径>/references/review-looper.md 并按契约工作。
输入：PR=#<M>；stage-branch=<branch>；worktree=<path>；issues=<N,...>；handoffs=<repo-root>/.afk/<batch-id>/；stage-handoff=<repo-root>/.afk/<batch-id>/handoff-stage-<K>.md；rounds=<评估点/硬停；省略即 skill 默认，接力延长时给出>。
补充：<必要背景信息；无则省略>
```

The review looper is responsible for progressing the stage PR to a *green HEAD* with converged reviews and passes integration quality gates by orchestrating repeat review cycles, incremental fixes, and rebase merges.

---

## 4. Ledger and Batch State Persistence

The AFK batch uses a **thin ledger** stored as JSONL lines in `.afk/<batch-id>.jsonl`.

### Ledger Characteristics

- Records only facts Git/GitHub cannot reconstruct: team-lead decisions, user authorizations, fault absorptions, batch shelving, retrospectives.
- Stage progress (e.g., completed commits) tracked via Git history on remote stage branches.
- Ledger lines have a fixed schema with fields for timestamp, kind (decision, authorization, fault, gap, shelve, retrospective, closed), optional issue and PR IDs, scope metadata, and free-text details.
- The first ledger line must include batch scope (Spec number or explicit issues) to allow deterministic batch recovery.
- Ledger file and `.afk/<batch-id>/` directory are `.gitignore`d for local operational state only.

### Ledger Script

The `ledger.sh` script enforces JSON correctness using `jq`, manages scope passing, and guards against reuse of closed batch IDs.

It appends events atomically, ensuring all critical user decisions and fault handling are recorded for recovery and audit.

---

## 5. Recovery and Handoff Protocols

### Recovery

When taking over an existing batch run, the system:

- Loads batch scope and queries remote issues, PRs, and branches for current state.
- Stops all old agents, cleans stale worktrees and local branches.
- Restarts the workflow from last known completed issues found on remote stage branch.
- Requires fresh user authorization before merging incomplete stages again.

### Handoff Files

Each issue has a `.afk/<batch-id>/handoff-<N>.md` which is a handoff note recording:

- Implementation start SHA.
- Local review results.
- Base sync points before rebases.
- Review loop status notes.

The review loop stage has its own stage-level handoff note `.afk/<batch-id>/handoff-stage-<K>.md`.

Handoff notes help next agents understand prior decisions, environment limitations, unresolved risks, and serve as a continuity mechanism without having to rebuild state from Git metadata alone.

### Pause Boundaries

If real business decisions or missing Spec coverage occur, the batch pauses:

- Marks involved issues as `ready-for-human` and removes `ready-for-agent`.
- Stops relevant agents and the review looper.
- Waits for user input to resume or cancel.
- User decisions are recorded in the ledger.
- Batch stages may be rebuilt excluding paused issues.

---

## 6. Review Loop Contract Overview

The **review-looper** skill drives a stage PR towards a green, merge-ready state:

- Confirms local worktree and remote stage branch are in sync.
- Collects all issue handoffs and stage diffs, removes temporary implementation details.
- Runs cumulative quality gates, fails are pushed as integration-fix commits.
- Uses the `pr-ai-review-loop` skill with defined wait and reevaluation rounds.
- Handles rebase-on-demand and conflict resolution, runs final squash integration commit.
- If any review opinions exceed batch scope or require business choices, halts and escalates to team-lead.
- On successful review loop completion, logs handoff and batch ledger entries.

---

## 7. Repo Rules and Agent Permissions (.claude/settings.json)

The `.claude/settings.json` defines the Claude agent permissions and operational hooks specific to this repo:

- Explicit `allow` entries for shell commands related to GitHub CLI (`gh`), Git commands (`git branch`, `git diff`, `git fetch`, etc.), and repo-local scripts (e.g., `uv run ruff`, `pnpm build`).
- Allowed Skill tool invocations include commit commands (`commit`, `commit-push-pr`), the Claude API skill itself, and `verify`.
- GitHub MCP permission scopes include issue and PR reading.
- Web fetch permissions are restricted to raw GitHubusercontent and docs.claude.com and github.com domains.
- PostToolUse hooks automatically run formatting (Ruff, ESLint) on Python and frontend TypeScript files after edits.

These rules ensure that autonomous agents operate safely within intended boundaries, have necessary but limited system access, and maintain code quality standards through automatic formatting.

---

## 8. Code Entity Relationship Diagrams

### Diagram 1: AFK Team Workflow Natural Language to Code Entities

```mermaid
flowchart TD
  NLBatchPlanning["Natural Language: Batch Planning"]
  NLTeamLead["Natural Language: Team-lead role"]
  NLImplementer["Natural Language: Implementer role"]
  NLLocalReviewer["Natural Language: Local Reviewer role"]
  NLReviewLooper["Natural Language: Review Looper role"]

  CodeBatchPoll["Script: scripts/batch-poll.sh"]
  CodeLedgerScript["Script: scripts/ledger.sh"]
  CodeImplementerRef["Reference: references/implementer.md"]
  CodeLocalReviewerRef["Reference: references/local-reviewer.md"]
  CodeReviewLooperRef["Reference: references/review-looper.md"]
  CodeSpawnPrompts["Reference: references/spawn-prompts.md"]
  CodeHandoff["Reference: references/handoff.md"]
  CodeRecovery["Reference: references/recovery.md"]

  NLBatchPlanning --> CodeBatchPoll
  NLBatchPlanning --> CodeLedgerScript
  NLTeamLead --> CodeLedgerScript
  NLImplementer --> CodeImplementerRef
  NLLocalReviewer --> CodeLocalReviewerRef
  NLReviewLooper --> CodeReviewLooperRef
  NLReviewLooper --> CodeLedgerScript
  NLImplementer --> CodeSpawnPrompts
  NLLocalReviewer --> CodeSpawnPrompts
  NLReviewLooper --> CodeSpawnPrompts
  NLTeamLead --> CodeRecovery
  NLRecovery --> CodeRecovery
  NLRecovery --> CodeLedgerScript
  CodeImplementerRef --> CodeHandoff
  CodeLocalReviewerRef --> CodeHandoff
  CodeReviewLooperRef --> CodeHandoff
```

### Diagram 2: AFK Skill Execution Data Flow and Files

```mermaid
flowchart LR
  subgraph RepoRoot["<repo-root>"]
    direction TB
    LedgerFile[".afk/<batch-id>.jsonl (Ledger)"]
    HandoffDir[".afk/<batch-id>/handOff-*.md (Handoff Notes)"]
    BatchScript["scripts/batch-poll.sh"]
    LedgerScript["scripts/ledger.sh"]
  end

  GitHubApi["GitHub API (gh CLI)"]
  TeamLeadAgent["afk-team-workflow team-lead skill"]
  ImplementerAgent["Implementer agent"]
  LocalReviewerAgent["Local reviewer agent"]
  ReviewLooperAgent["Review looper agent"]

  BatchScript --> GitHubApi
  TeamLeadAgent --> BatchScript
  TeamLeadAgent --> LedgerScript
  TeamLeadAgent --> LedgerFile
  ImplementerAgent --> HandoffDir
  LocalReviewerAgent --> HandoffDir
  ReviewLooperAgent --> HandoffDir
  ReviewLooperAgent --> LedgerFile
  TeamLeadAgent --> GitHubApi
  ImplementerAgent --> GitHubApi
  LocalReviewerAgent --> GitHubApi
  ReviewLooperAgent --> GitHubApi
```

---

## 9. Summary of Key Files and Their Roles

| File Path                                        | Role Summary                                                           |
|-------------------------------------------------|----------------------------------------------------------------------|
| `.agents/skills/afk-team-workflow/SKILL.md`      | Main skill manifest detailing AFK team-lead workflow steps & design   |
| `.agents/skills/afk-team-workflow/references/implementer.md`          | Implementer agent responsibilities and contract                      |
| `.agents/skills/afk-team-workflow/references/local-reviewer.md`       | Local reviewer responsibilities and contract                        |
| `.agents/skills/afk-team-workflow/references/review-looper.md`        | Automated review loop behavior and contract                        |
| `.agents/skills/afk-team-workflow/references/spawn-prompts.md`        | Text prompt templates for delegating roles                          |
| `.agents/skills/afk-team-workflow/references/handoff.md`             | Handoff note format and content guidelines                          |
| `.agents/skills/afk-team-workflow/references/recovery.md`            | Recovery logic and how to resume interrupted batches               |
| `.agents/skills/afk-team-workflow/scripts/batch-poll.sh`             | Issue fetching and dependency graph projection script               |
| `.agents/skills/afk-team-workflow/scripts/ledger.sh`                 | Ledger append script for recording batch state events               |
| `.claude/settings.json`                                             | Claude agent permission config and behavior hooks                   |

---

## 10. Operational Details and Considerations

- **Worktrees & Branches**: The workflow isolates each issue's implementer and reviewer work in separate Git worktrees, based on branches prefixed with `issue/<N>`. Stages run in their own branch `afk/<batch-id>/stage-<K>`.

- **Stage Execution**: Stages are executed strictly serially to maintain linear merge history and deterministic quality gate evaluation.

- **Concurrency within Frontiers**: Issues whose changesets and dependencies do not conflict may proceed concurrently at the frontier stage. Otherwise, natural serial bottlenecks occur from dependency chaining.

- **Auth & Authorization**: User authorization is requested once upfront for stage PR merge rights and late-stage issue creation for follow-ups, minimizing prompt fatigue.

- **Failure Handling**: The team-lead agent absorbs technical faults if non-blocking. For blocking or business-rule conflicts, workflow pauses, notifies the user, and awaits input.

- **Review Process**: The review loop ensures commits conform to project conventions, integrates fixes, and confirms no regressions—automating much of continuous integration.

- **Batch Closure**: Upon completion, the ledger is closed, local resources cleaned, and a retrospective evaluation is made available.

---

## Sources

- `.agents/skills/afk-team-workflow/SKILL.md:1-41`  
- `.agents/skills/afk-team-workflow/references/batch-poll.sh:1-163`  
- `.agents/skills/afk-team-workflow/references/review-looper.md:1-13`  
- `.agents/skills/afk-team-workflow/references/spawn-prompts.md:1-34`  
- `.agents/skills/afk-team-workflow/references/local-reviewer.md:1-11`  
- `.agents/skills/afk-team-workflow/references/implementer.md:1-11`  
- `.agents/skills/afk-team-workflow/references/recovery.md:1-11`  
- `.agents/skills/afk-team-workflow/references/handoff.md:1-12`  
- `.agents/skills/afk-team-workflow/scripts/ledger.sh:1-155`  
- `.claude/settings.json:1-80`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTEXT.md
- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- docs/adr/0034-product-fidelity-dual-layer-anchor.md
- docs/adr/0046-session-manager-decomposition-boundaries.md
- docs/adr/0049-generation-context-single-resolution.md
- docs/adr/0062-artifact-lifecycle-and-currency.md
- docs/adr/0063-domain-glossary-one-time-migration.md
- docs/adr/0070-prompt-forms-and-single-rendering-exit.md
- docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md
- docs/adr/0083-generation-queue-stays-in-house-for-now.md
- server/agent_runtime/sdk_tools/text_generation.py
- tests/unit/lib/i18n/test_i18n_consistency.py
- website/.gitignore
- website/.node-version
- website/docs/dev/_category_.json
- website/docs/dev/architecture.md
- website/docs/guide/_category_.json
- website/docs/guide/getting-started.md
- website/docs/ops/_category_.json

</details>



This glossary provides precise definitions of ArcReel-specific terms, Chinese domain concepts, and abbreviations with detailed pointers to the codebase. The goal is to bridge the natural language concepts familiar to users and content creators with the underlying implementations in ArcReel, including data structures, key classes/functions, and workflows.

---

## 1. Provider, Backend, Model, Credential

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Provider (供应商)**        | An external service offering text, image, video, or audio generation capabilities to ArcReel. Not to be confused with model or backend.                                                                 | Concept in `CONTEXT.md:9-20`                                      |
| **Backend (调用通道)**       | A runnable concrete API client formed from a (provider_id, model_id) pair, representing the actual request channel to the provider. Not called "backend" in typical server sense.                      | `lib/backends/` and `lib/custom_provider/factory.py`             |
| **Model (模型)**            | A concrete generation service offered by a provider. A provider may have multiple models with different capabilities.                                                        | `lib/backends/model.py` (definitions implied)                    |
| **Credential (凭证)**       | The authentication info required to access a provider. Uniquely stored and configured separately from models or providers.                                                 | `lib/credentials.py` and `server/routers/credentials.py` (implied) |

Other relevant concepts:

- **Built-in Provider (内置供应商)**: Included in ArcReel releases, readily useable.
- **Custom Provider (自定义供应商)**: User-created at runtime with simple `api_key` and `base_url`; models linked with endpoints.
- **Active Credential (生效凭证)**: Among multiple credentials per provider, the user-selected one currently used system-wide.

**Sources:** `[CONTEXT.md:9-110]()`, `[lib/custom_provider/factory.py:1-40]()`

---

## 2. Generation Task vs Provider Call

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Generation Task (生成任务)**    | A single queued unit representing the work to generate a media asset in ArcReel. Tasks can spawn zero or more provider calls. Not to be confused with API calls.                          | `lib/generation_queue.py`, `server/services/generation_tasks.py` |
| **Provider Call (供应商调用 / api_call)** | A single API request sent to an external provider. It accounts for billing usage and can serve a generation task or be independent (e.g., script generation or endpoint test).                | `lib/generation_queue.py` and `server/routers/api_calls.py`      |
| **Provider Job (供应商任务)**      | Remote asynchronous jobs on provider side (e.g., a generation job id tracked remotely). Tracked separately from local generation task state.                                               | `lib/generation_queue.py`, `server/services/generation_tasks.py`  |

Other key terms:

- **Orphan Task (孤儿任务)**: A task marked as running but no worker is actually processing it (due to restart etc.).
- **Cancel (取消)**: User-initiated task removal allowed only in `queued` state. Does not interrupt running provider calls.

**Sources:** `[CONTEXT.md:130-163]()`, `[lib/generation_queue.py:10-90]()`

---

## 3. Content Mode and Generation Mode

ArcReel separates _what content is being created_ (`content_mode`) from _how the video is generated_ (`generation_mode`).

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Content Mode (创作类型)**    | Content type: `narration` (说书) or `drama` (剧集) or `ad` (广告). Determines data structures and video style.                                                         | `agent_runtime_profile/CLAUDE.narration.md`, `CLAUDE.drama.md`, `CLAUDE.ad.md` |
| **Generation Mode (生成模式)**  | Specifies the video generation path: `storyboard` (分镜图生视频) or `reference_video` (参考生视频). Decided at project creation, immutable per project.                            | `agent_runtime_profile/.claude/references/generation-modes.md`    |
| **Grid Storyboard (宫格图)** | Feature flag under `storyboard` mode to control using a multi-panel grid (4,6,9 blocks) for batch generation of storyboard frames. Controlled by user, agent cannot override.           | Mentioned in `CLAUDE.narration.md` and `CLAUDE.drama.md`          |

### Content Mode Details

- `narration`: Novel text preserved verbatim, split by reading rhythm to segments.
- `drama`: Novel adapted into scenes, with dialogue and visual direction.
- `ad`: Promotional video from briefs or product assets, single episode without segmentation.

### Generation Mode Details

| generation_mode   | content_mode          | Data Main Structure                 | Script Planning Agent          | Script Plan File                       | Visual Reference Source                 |
|-------------------|----------------------|-----------------------------------|-------------------------------|---------------------------------------|---------------------------------------|
| storyboard        | narration            | `segments[]`                      | `split-narration-segments`    | `script_plan_segments.json`            | One storyboard frame per segment (or grid tiles when `grid_storyboard=true`)  |
| storyboard        | drama                | `scenes[]`                       | `normalize-drama-script`      | `script_plan_normalized_script.json`  | One storyboard frame per scene (or grid tiles)                             |
| reference_video   | narration/drama      | `video_units[]`                  | `split-reference-video-units` | `script_plan_reference_units.json`    | Reference images directly derived from assets                            |

**Notes:**

- The `grid_storyboard` flag is effective only under `storyboard`.
- Switching generation modes is locked at project creation time.
- Episodes use data structures aligned to content and generation modes.

**Sources:** `[agent_runtime_profile/CLAUDE.narration.md:1-155]()`, `[agent_runtime_profile/CLAUDE.drama.md:1-154]()`, `[agent_runtime_profile/CLAUDE.ad.md:1-126]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:1-65]()`

---

## 4. Script Plan, Skeleton, Draft Quarantine, and Prompt Form

| Term                  | Definition                                                                                                                                                       | Key Code & Files                                                       |
|-----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| **Script Plan (脚本规划)**   | Intermediate structured JSON representing parsed and segmented source text, ready for content confirmation. File names vary by content/generation modes (e.g. `script_plan_segments.json`). | `agent_runtime_profile/.claude/agents/*.md` (split-narration-segments, normalize-drama-script, split-reference-video-units)  |
| **Skeleton (骨架)**          | The minimal structure defining story segmentation and asset assignments before full prompt authoring. Closely overlaps with script plan.                        | See prompt building in `lib/prompts/prompt_builders_script.py` (implied) |
| **Draft Quarantine**          | Temporary holding of drafts edited by users or generated that fail validations. Stored with `.invalid.json` suffix, preventing them from becoming official.     | Managed by `open_draft`, `patch_draft`, `promote_draft` tools in `server/agent_runtime/sdk_tools/text_generation.py`        |
| **Prompt Form (提示词表单)**   | A user-facing or programmatic form interface producing prompt text or data to drive media generation. Uses a unified prompt template engine with named partials and variants. | Defined in `lib/prompts/`, implemented by `prompt_builders_*`, described in ADR 0077.  |

### Workflow for Script Plan and Draft Quarantine

1. The system generates an initial script plan JSON via MCP tools (`mcp__arcreel__generate_script_plan`), invoking text models for structured output.
2. Validation occurs; if violations found, output is stored as a draft quarantine file (`*.invalid.json`).
3. Drafts can be opened, patched, and then promoted, retrying validation before becoming formal script plan.
4. Final confirmation converts script plans into the official JSON scripts (`scripts/episode_N.json`).

### Prompt Forms Structure

- Prompt templates are rendered via a highly modular system with reusable fragments, guarded by Pydantic schemas.
- They strictly separate axis concerns (e.g., content_mode, source_kind) and forbid conditional logic on such axes inside templates themselves.
- Prompts style includes soft constraints about content, no rigid keywords, and separate prompt layers for text, image, and video generation.

**Sources:** `[server/agent_runtime/sdk_tools/text_generation.py:50-180]()`, `[agent_runtime_profile/.claude/agents/split-narration-segments.md:1-135]()`, `[agent_runtime_profile/.claude/agents/normalize-drama-script.md:1-160]()`, `[agent_runtime_profile/CLAUDE.narration.md:40-58]()`, `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`

---

## 5. Artifact Currency and Grid Storyboard

| Term                  | Definition                                                                                                          | Key Code & Files                        |
|-----------------------|---------------------------------------------------------------------------------------------------------------------|---------------------------------------|
| **Artifact Currency (产物状态)**    | A lifecycle tracking system ensuring artifact validity, staleness, and versioning. Guarantees only finalized and consistent assets are consumed.                | `lib/media_generator.py:70-85`        |
| **Grid Storyboard (宫格图)**       | Generates a grid of storyboard cells (4/6/9 variations) in a single image for batch processing, improving generation efficiency and variety.                  | `server/routers/generate.py:50-65`    |

Artifact currency is part of the generation orchestration ensuring old or obsolete outputs aren’t used during rendering or composition.

Grid storyboard is toggled via a project setting, actuating specialized prompt templates and generation flows to produce grid images rather than separate frames.

**Sources:** `[lib/media_generator.py:70-85]()`, `[server/routers/generate.py:50-65]()`, `[agent_runtime_profile/CLAUDE.narration.md:70-75]()`

---

## 6. Batch Admission and Reference Video Unit

| Term                   | Definition                                                                                                                        | Key Code & Files                                    |
|------------------------|-----------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| **Batch Admission (整批准入判定)** | A pre-creation check on a batch of generation targets to decide all-or-nothing admission, user confirmation needed if costs are aggregated, or rejection.                  | Seen in generation task execution & admission code `server/services/generation_tasks.py` and conversations `[CONTEXT.md:142-145]` |
| **Reference Video Unit (参考视频单元)** | Minimal generation unit in `reference_video` mode, corresponding to a single generation call with associated text, duration, and asset references.                  | Splitting agent: `split-reference-video-units.md` |

The batch admission mechanism aggregates and validates generation request cost and feasibility up front before any task is created, preventing wasted resources.

Reference video units replace segmented scenes or segments and embed detailed asset references using @[name] syntax. They use a quoting system of asset mentions instead of visual storyboard images.

**Sources:** `[CONTEXT.md:142-145]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-132]()`

---

## 7. Derivative and Lorebook

| Term            | Definition                                                                                       | Key Code & Files              |
|-----------------|------------------------------------------------------------------------------------------------|------------------------------|
| **Derivative (衍生)**    | A variant appearance or style of an asset (character or prop) stored under its base entity, such as outfit or mood variants.                   | `project.json` `derivatives` field in `lib/project_manager.py` and editor UI. |
| **Lorebook (资料库)**    | An asset management UI card interface containing characters, scenes, props, products and their variants, serving as a global asset inventory. | Implemented in frontend (React) and synced with `project.json` assets tables.  |

Derivatives allow precise visual references per context or storyline, while the Lorebook provides a curated searchable panel for managing all creative assets used in projects.

**Sources:** `[agent_runtime_profile/CLAUDE.narration.md:29-38]()`, `[lib/project_manager.py:66-78]()` (implied lorebook structure)

---

## 8. Endpoint Definition, Market Entry, Seam, Mutant

| Term                 | Definition                                                                                                          | Key Code & Files                                             |
|----------------------|---------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **Endpoint Definition (端点定义)** | JSON describing how a call endpoint behaves (request template, response extraction, status mapping), either declarative or ComfyUI workflow based.           | `lib/endpoints/schema.json`, `server/routers/endpoints.py`  |
| **Market Entry (市场条目)**           | An installable item listed in a market source repo, identified by slug and containing an endpoint definition payload.                                   | `lib/market/`, `server/routers/_market_installations.py`    |
| **Seam (Seam)**                      | An architectural boundary where different implementations can be plugged in or switched, e.g., provider backends, prompt forms, or generation queue.        | Architectural concept across `lib/`, `server/`, and `frontend/` |
| **Mutant (变种)**                   | Variants of system state or generated items, often used in testing or multi-version artifact management.                                               | Testing scripts and mutation testing in `tests/`, repo-wide  |

Endpoint definitions encapsulate protocol details, templating, and response handling, serving as a stable contract for generation calls.

Markets let users browse and install community or official endpoints, enabling easy integration of third-party or custom providers.

Seams and mutants relate to modular design and robustness, allowing easy extension and fault-tolerant workflows.

**Sources:** `[CONTEXT.md:33-78]()`, `[lib/market/index.py:1-80]()` (implied), `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`

---

## 9. Overall Natural Language to Code Entity Mapping (Diagrams)

### A. Generation Pipeline: From User Request to Media Output

```mermaid
graph TD
    NL["User: 'Generate video for segment 5'"]

    subgraph Frontend_and_API
        Router["server/routers/generate.py\ngenerate_video()"]
    end

    subgraph GenerationInfrastructure
        GenQueue["lib/generation_queue.py\nGenerationQueue"]
        GenWorker["lib/generation_worker.py\nGenerationWorker"]
        TaskExec["server/services/generation_tasks.py\nexecute_generation_task()"]
        MediaGen["lib/media_generator.py\nMediaGenerator"]
        Backend["lib/video_backends/gemini.py\nGeminiVideoBackend"]
    end

    subgraph Persistence
        DB["SQLAlchemy ORM\nTask Repository, ApiCalls"]
        FS["projects/{id}/videos/segment5.mp4"]
    end

    NL --> Router
    Router --> GenQueue
    GenQueue -->|enqueue_task| DB
    GenWorker -->|claim_task| DB
    GenWorker --> TaskExec
    TaskExec --> MediaGen
    MediaGen --> Backend
    Backend -->|store artifact| FS
```

---

### B. Agent Session Lifecycle: Conversation to SDK Calls

```mermaid
graph TD
    NL["User Chat: 'Help me split novel'"]

    subgraph AgentRuntime
        Assistant["server/agent_runtime/service.py\nAssistantService"]
        SessMgr["server/agent_runtime/session_manager.py\nSessionManager"]
        MSession["server/agent_runtime/session_manager.py\nManagedSession"]
        Actor["server/agent_runtime/session_actor.py\nSessionActor"]
    end

    SDK["Claude Agent SDK\nClaudeSDKClient"]

    NL --> Assistant
    Assistant --> SessMgr
    SessMgr --> MSession
    MSession --> Actor
    Actor --> SDK
    SDK -->|SSE Events| Actor
    Actor -->|messages| MSession
    MSession -->|project state| Assistant
    Assistant -->|UI Update| NL
```

---

## 10. Additional Key Terms

| Term                 | Description                                                                                                             | File Reference                                |
|----------------------|-------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **Script Plan Review Gate** | Validation and user confirmation step for script plans before formal script generation.                               | `server/tool_runtime.py` & `agent_runtime_profile/.claude/skills/*.md` |
| **Artifact Lifecycle**    | Defines states like draft, promoted, stale, used in artifact retention and versioning.                                  | `docs/adr/0062-artifact-lifecycle-and-currency.md`                 |
| **Batch Video Admission** | See Batch Admission above; ensures cost aggregation and all-or-nothing policy for batch media generation.                | `server/services/generation_tasks.py:70-90`                        |
| **Prompt Authoring**      | Stage of generating final prompt fields (image_prompt, video_prompt) from script plan using text generation providers. | `agent_runtime_profile/.claude/skills/generate-script/SKILL.md`    |
| **Seam**                  | A pluggable architectural boundary—for backends, providers, prompt forms, data layers.                                  | Conceptual, systemic across `lib/` and `server/`                   |

---

## 11. Notes on Namespaces and Conventions

- Terms explicitly avoid certain confusing synonyms (`backend` vs provider backend, `task` vs `api_call`, etc.) for clarity.
- Project file structures:
  - `scripts/episode_N.json` — confirmed final scripts
  - `drafts/episode_N/` — working drafts for script plan and prompt authoring
  - `storyboards/`, `videos/`, `reference_videos/` — generated media
- MCP tools (`mcp__arcreel__*`) invoke key transformation steps as subagents or skills within the agent framework; usually running in server main process, sandboxed for safety.

---

# Summary Table of Terms (excerpt)

| Term                     | Description                                         | Location Example                 |
|--------------------------|-----------------------------------------------------|--------------------------------|
| Provider                 | External generation service provider                 | `CONTEXT.md`                   |
| Backend                  | Callable endpoint constructed from provider+model   | `lib/custom_provider/factory.py`|
| Model                    | Concrete generation model under a provider           | `lib/backends`                 |
| Credential               | Authentication info needed for access                 | `lib/credentials.py`           |
| Generation Task          | Queued work unit representing one media generation   | `lib/generation_queue.py`      |
| Provider Call            | Single external API request, billing unit             | `lib/generation_queue.py`      |
| Content Mode             | Creative type: narration / drama / ad                  | `agent_runtime_profile/CLAUDE.*.md`|
| Generation Mode          | Video generation approach: storyboard / reference_video | `agent_runtime_profile/.claude/references/generation-modes.md` |
| Script Plan              | Structured intermediate JSON plan                       | `agent_runtime_profile/.claude/agents/*.md` |
| Draft Quarantine         | Invalid or temporarily stored draft files               | `server/agent_runtime/sdk_tools/text_generation.py` |
| Prompt Form              | Unified prompt template and schema system                | `lib/prompts/`, ADR 0077       |
| Artifact Currency        | Artifact lifecycle and validity system                    | `lib/media_generator.py`       |
| Grid Storyboard          | Multi-panel storyboard generation                         | `server/routers/generate.py`   |
| Batch Admission          | All-or-none cost and feasibility check for batch tasks  | `server/services/generation_tasks.py` |
| Reference Video Unit     | Minimal generation unit in reference_video mode          | `split-reference-video-units.md`|
| Derivative               | Variant appearance of an asset                            | `project.json` and editors     |
| Lorebook                 | Asset inventory UI and metadata repository                | Frontend and `lib/project_manager.py` |
| Endpoint Definition      | JSON description of invocation protocol and template      | `lib/endpoints/schema.json`    |
| Market Entry             | Installable item in ArcReel marketplace                    | `lib/market/`                  |

---

This glossary is intended as a living document, updated with evolving project architecture and domain terms. For usage and more detailed explanations, refer to the linked files and ADRs within the ArcReel repository.

---

**Sources:**  
`[CONTEXT.md:1-208]()`, `[agent_runtime_profile/CLAUDE.narration.md:1-155]()`, `[agent_runtime_profile/CLAUDE.drama.md:1-154]()`, `[agent_runtime_profile/CLAUDE.ad.md:1-126]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:1-65]()`, `[server/agent_runtime/sdk_tools/text_generation.py:1-184]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-132]()`, `[agent_runtime_profile/.claude/agents/split-narration-segments.md:1-135]()`, `[agent_runtime_profile/.claude/agents/normalize-drama-script.md:1-160]()`, `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`, `[lib/media_generator.py:70-85]()`, `[server/routers/generate.py:50-65]()`, `[server/services/generation_tasks.py:70-90]()`, `[lib/custom_provider/factory.py:1-40]()`, `[lib/generation_queue.py:10-90]()`, `[server/agent_runtime/session_manager.py:88-109]()`, `[server/agent_runtime/session_actor.py:25-26]()`, `[server/agent_runtime/service.py:54-68]()`, `[lib/project_manager.py:32-78]()`, `[agent_runtime_profile/.claude/skills/generate-script/SKILL.md:1-86]()`