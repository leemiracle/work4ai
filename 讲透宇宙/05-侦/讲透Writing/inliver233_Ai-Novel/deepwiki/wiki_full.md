# Page: Project Overview

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- backend/app/core/config.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/services/user_usage_service.py
- backend/tests/test_user_usage_stats.py
- frontend/README.md
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/RegisterPage.tsx

</details>



`ainovel` (Atelier) is a professional web-based creative writing platform designed for long-form novel orchestration and AI-assisted generation [README.md:1-7](). It combines a high-performance **FastAPI** backend with a modern **React SPA** frontend to provide a structured workflow for authors, from initial world-building to batch chapter generation.

## System Architecture

The project follows a decoupled architecture using a RESTful API and Server-Sent Events (SSE) for real-time generation feedback.

### High-Level Component Interaction
The following diagram illustrates how the frontend components interact with backend services and code entities.

**Diagram: System Component Bridge**
```mermaid
graph LR
    subgraph "Frontend (React SPA)"
        UI["AppShell Layout"] -- "apiClient" --> API
        UI -- "SSEPostClient" --> SSE["SSE Stream Handler"]
    end

    subgraph "Backend (FastAPI)"
        API["router.py"] -- "Depends(get_db)" --> DB[("SQLAlchemy Models")]
        API -- "call_llm" --> LLM["LLM Client Dispatcher"]
        API -- "enqueue" --> Worker["RQ Worker / Task Queue"]
    end

    subgraph "Storage & Services"
        DB --- M["app.models.*"]
        Worker --- T["ProjectTask System"]
        LLM --- P["LLM Profiles / Presets"]
    end
```
Sources: [backend/app/main.py:15-27](), [backend/app/api/router.py:1-15](), [README.md:9-13]()

### Tech Stack
*   **Frontend**: React, TypeScript, Vite, Tailwind CSS (using the "Paper-Ink" design system) [frontend/README.md:1-8](), [frontend/src/index.css:40-60]().
*   **Backend**: FastAPI, SQLAlchemy (ORM), Pydantic (Settings/Validation) [backend/app/main.py:9-18](), [backend/app/core/config.py:61-68]().
*   **Data Store**: PostgreSQL (Production) or SQLite (Local/Dev) [backend/app/core/config.py:192-198]().
*   **Task Queue**: Redis + `rq` for background generation and heavy RAG tasks [backend/app/core/config.py:95-97]().
*   **Vector Search**: `pgvector` or `Chroma` for RAG capabilities [backend/app/core/config.py:119-125]().

## Key Capabilities

The system is built around a "Writing Workflow" that leverages structured memory to maintain long-term consistency.

| Capability | Code Entity / Model | Description |
| :--- | :--- | :--- |
| **Writing Workflow** | `Chapter`, `Outline` | SSE-based streaming generation for outlines and chapters [backend/app/models/__init__.py:46-56](). |
| **Knowledge Management** | `WorldBookEntry`, `Character` | Keyword-triggered world-building entries and character cards [backend/app/models/__init__.py:47-85](). |
| **Fractal Memory** | `FractalMemory` | Hierarchical context compression (Scenes → Arcs → Sagas) to bypass LLM context limits [backend/app/models/__init__.py:48](). |
| **Structured Memory** | `MemoryEntity`, `MemoryRelation` | A graph-based memory system for tracking character relationships and plot events [backend/app/models/__init__.py:73-77](). |
| **Task Orchestration** | `ProjectTask`, `BatchGenerationTask` | Async background workers for bulk chapter generation and index rebuilding [backend/app/models/__init__.py:44-62](). |

Sources: [README.md:14-48](), [backend/app/models/__init__.py:1-86]()

## Code Entity Relationship
This diagram maps natural language concepts to the specific Python classes and database models that implement them.

**Diagram: Entity Mapping**
```mermaid
classDiagram
    class Project {
        +UUID id
        +String title
    }
    class ProjectSettings {
        +String genre
        +String writing_style
    }
    class Outline {
        +Integer chapter_number
        +String title
    }
    class Chapter {
        +String content
        +String status
    }
    class LLMProfile {
        +String api_key_encrypted
        +String provider
    }

    Project "1" *-- "1" ProjectSettings : "configures"
    Project "1" *-- "n" Outline : "defines structure"
    Outline "1" -- "1" Chapter : "realizes"
    Project "1" -- "n" LLMProfile : "uses for generation"
```
Sources: [backend/app/models/__init__.py:1-86](), [README.md:18-21]()

## Getting Started

To get the project running locally, you can use the provided Docker Compose configuration or a manual setup.

1.  **Environment Setup**: Copy `.env.docker.example` to `.env.docker` and configure your `AUTH_ADMIN_PASSWORD` [README.md:53-58]().
2.  **Deployment**: Run `docker compose up -d --build` to start the backend, frontend, worker, and database [README.md:60-65]().
3.  **Local Dev (SQLite)**: For simple development, the backend can run with SQLite using `uvicorn app.main:app --workers 1` [backend/app/main.py:68-79](), [README.md:94-102]().

For detailed instructions on deployment and environment configuration, see **[Getting Started & Deployment](#1.1)** and **[Application Configuration (Settings)](#1.2)**.

## Project Navigation

*   **[Backend Architecture](#2)**: Deep dive into the FastAPI application, database layer, and task queue.
*   **[LLM Integration Layer](#3)**: How the system handles multiple providers and prompt engineering.
*   **[Writing Workflow](#4)**: Details on the end-to-end process from project wizard to batch generation.
*   **[Memory & Knowledge Systems](#5)**: Technical details on RAG, World Book, and Fractal Memory.
*   **[Frontend Architecture](#6)**: Overview of the React application structure and design system.
*   **[Task Center & Observability](#9)**: Monitoring background jobs and user activity.

Sources: [frontend/src/lib/uiCopy.ts:11-44]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- backend/.env.example
- backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py
- backend/app/models/generation_run.py
- backend/app/models/user_activity_stat.py
- backend/app/models/user_usage_stat.py
- backend/app/services/outline_payload_normalizer.py
- backend/app/services/run_store.py
- backend/tests/test_chapter_bulk_create_schema_limits.py
- backend/tests/test_outline_large_payload_endpoints.py
- backend/tests/test_outline_manual_json_parse_endpoints.py
- backend/tests/test_outline_schema_limits.py
- frontend/README.md
- frontend/nginx.conf

</details>



This page provides technical instructions for setting up the `ainovel` codebase in both development and production environments. It covers the architecture transition from a lightweight SQLite setup to a robust, distributed Docker-based deployment using Postgres, Redis, and asynchronous workers.

## Quick-Start with Docker Compose

The recommended method for deploying `ainovel` is via Docker Compose. This setup orchestrates the React frontend (served via Nginx), the FastAPI backend, a Postgres database with vector support, and a Redis-backed task queue [README.md:49-51]().

### Deployment Steps

1.  **Environment Preparation**: Copy the example environment file and configure the mandatory `AUTH_ADMIN_PASSWORD` (minimum 8 characters) [README.md:53-58]().
    ```bash
    cp .env.docker.example .env.docker
    ```
2.  **Service Orchestration**: Launch the stack using the provided compose file.
    ```bash
    docker compose --env-file .env.docker up -d --build
    ```
3.  **Access**:
    *   **Frontend**: `http://localhost:5173`
    *   **Backend API**: `http://localhost:8000/api` (Proxied via Nginx) [README.md:67-70]()

### Production Hardening
For production environments, use the extended configuration to ensure internal services like Postgres and Redis are not exposed to the public network [README.md:72-76]().
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml --env-file .env.docker up -d --build
```

**Sources:** [README.md:49-85](), [frontend/nginx.conf:1-46]()

---

## System Architecture & Data Flow

The following diagram illustrates the interaction between the frontend, the reverse proxy, and the backend subsystems during a standard deployment.

### Deployment Entity Map
```mermaid
graph TD
    subgraph "Client Space"
        User["User Browser"]
    end

    subgraph "Docker Stack"
        Nginx["Nginx (frontend/nginx.conf)"]
        FastAPI["FastAPI (backend/app/main.py)"]
        RQ["RQ Worker (rq_worker)"]
        
        subgraph "Data Tier"
            DB[("Postgres/SQLite")]
            Redis[("Redis")]
            Chroma[("ChromaDB")]
        end
    end

    User -->|":5173"| Nginx
    Nginx -->|"/assets"| Nginx
    Nginx -->|"/api"| FastAPI
    FastAPI --> DB
    FastAPI --> Redis
    RQ --> Redis
    RQ --> DB
    FastAPI -.-> Chroma
```
**Sources:** [README.md:49-51](), [frontend/nginx.conf:16-30](), [backend/.env.example:46-50]()

---

## Local Development Setup

For rapid iteration, the backend can run in a simplified mode using SQLite. Note that SQLite mode is restricted to a single worker process to prevent database locking issues [README.md:104-107]().

### Backend (SQLite + Virtualenv)
1.  **Environment**: Create a Python 3.10+ virtual environment and install dependencies [README.md:97-99]().
2.  **Configuration**: Set `DATABASE_URL=sqlite:///./ainovel.db` in `backend/.env` [backend/.env.example:40]().
3.  **Execution**: Run via Uvicorn with `--workers 1` [README.md:101]().

### Frontend (Vite)
1.  **Installation**: Run `npm install` in the `frontend/` directory [README.md:112]().
2.  **Execution**: Run `npm run dev` to start the Vite HMR server [README.md:113]().

**Sources:** [README.md:92-113](), [backend/.env.example:38-40]()

---

## Environment Configuration

The system behavior is governed by environment variables defined in `backend/.env`.

### Key Configuration Variables

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `APP_ENV` | Deployment mode (`dev` or `prod`). `prod` enforces stricter security [backend/.env.example:5](). | `dev` |
| `SECRET_ENCRYPTION_KEY` | Fernet key for encrypting LLM API keys in the DB [backend/.env.example:9](). | (Required in prod) |
| `AUTH_DEV_FALLBACK_USER_ID` | Bypasses auth in `dev` mode. **Must be empty in prod** [backend/.env.example:18](). | `local-user` |
| `TASK_QUEUE_BACKEND` | `rq` for Redis-based queue, or `inline` for synchronous execution [backend/.env.example:48](). | `rq` |
| `VECTOR_BACKEND` | Choice of `chroma` or `pgvector` for RAG capabilities [backend/.env.example:64](). | `auto` |

### Security Implementation: Secret Storage
Secrets like LLM API keys are never stored in plaintext. The system uses the `SECRET_ENCRYPTION_KEY` to encrypt sensitive fields before they reach the database [README.md:39-40](). When writing generation logs via `write_generation_run`, the system redacts sensitive info and ensures usage stats are updated atomically [backend/app/services/run_store.py:22-38]().

**Sources:** [backend/.env.example:1-80](), [backend/app/services/run_store.py:22-87](), [README.md:124-128]()

---

## Data Persistence & Reliability

The application manages data through two primary mechanisms: the relational database (Postgres/SQLite) and specialized vector stores.

### Write Pattern: Generation Runs
To prevent long-lived LLM transactions from blocking the main database session, `write_generation_run` utilizes an independent `SessionLocal` [backend/app/services/run_store.py:40-44](). It also handles potential race conditions when updating `UserUsageStat` by catching `IntegrityError` and retrying with exponential backoff [backend/app/services/run_store.py:78-83]().

### Code Entity Association: Task & Usage
```mermaid
classDiagram
    class GenerationRun {
        +str id
        +str project_id
        +str output_text
        +str error_json
    }
    class UserUsageStat {
        +str user_id
        +int total_generated_chars
        +datetime last_generation_at
    }
    class run_store {
        <<service>>
        +write_generation_run()
        +count_generated_chars()
    }
    
    run_store ..> GenerationRun : Persists
    run_store ..> UserUsageStat : Updates via bump_user_usage
```
**Sources:** [backend/app/services/run_store.py:9-10](), [backend/app/models/user_usage_stat.py:12-26](), [backend/app/models/generation_run.py:1-20]()

---

## Deployment Checklist
*   [ ] Set `APP_ENV=prod` [backend/.env.example:5]().
*   [ ] Generate a unique `SECRET_ENCRYPTION_KEY` [backend/.env.example:7-9]().
*   [ ] Configure `AUTH_ADMIN_PASSWORD` with at least 8 characters [backend/.env.example:33]().
*   [ ] Verify `CORS_ORIGINS` matches the production domain [backend/.env.example:44]().
*   [ ] Ensure `postgres_data` and `app_data` volumes are backed up [README.md:87-90]().

**Sources:** [README.md:118-128](), [backend/.env.example:1-50]()

---

# Page: Application Configuration (Settings)

# Application Configuration (Settings)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/config.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/services/user_usage_service.py
- backend/tests/test_config_env_contract.py
- backend/tests/test_user_usage_stats.py

</details>



This page provides a technical deep dive into the configuration management system of the Ai-Novel backend. The system is centered around the `Settings` class, which utilizes Pydantic for validation, environment variable parsing, and enforcing security contracts based on the application's runtime environment.

## The Settings Class

The `Settings` class in `backend/app/core/config.py` is the single source of truth for all application configurations. It inherits from Pydantic's `BaseSettings` [backend/app/core/config.py:61-61](), enabling automatic mapping of environment variables to class attributes with type safety.

### Configuration Loading Flow
The application follows a specific hierarchy when loading settings:
1.  **Environment Variables**: Variables set in the shell or via Docker Compose.
2.  **Dotenv File**: Values loaded from a `.env` file located in the backend root [backend/app/core/config.py:164-164]().
3.  **Defaults**: Hardcoded default values defined within the `Settings` class attributes.

### Environment Modes (`AppEnv`)
The system operates in one of three modes, defined by the `app_env` variable [backend/app/core/config.py:24-24]():
*   `dev`: Optimized for local development. Enables features like `auth_dev_fallback_user_id` [backend/app/core/config.py:74-74]() and auto-bootstrapping of the database schema [backend/app/main.py:129-131]().
*   `test`: Used during CI/CD and local unit testing.
*   `prod`: Production mode. Enforces strict security checks and requires explicit configuration for critical components.

**Sources:** [backend/app/core/config.py:61-181](), [backend/app/main.py:126-142]()

---

## Security Enforcement & Production Hardening

When `app_env` is set to `prod`, the `Settings` class executes several `model_validator` functions to ensure the system is not deployed with insecure defaults.

### Production Constraints
The following validations are enforced for production environments:
*   **CORS Restrictions**: `cors_origins` cannot be empty or a wildcard (`*`) [backend/tests/test_config_env_contract.py:26-44]().
*   **No Dev Fallback**: `auth_dev_fallback_user_id` must be `None` to prevent unauthorized local-user access [backend/tests/test_config_env_contract.py:31-34]().
*   **Admin Password Strength**: The `auth_admin_password` must not be in the `WEAK_PROD_ADMIN_PASSWORDS` list and must be at least 8 characters long [backend/app/core/config.py:41-58]().
*   **Encryption Keys**: Critical keys like `secret_encryption_key` must be provided [backend/app/core/config.py:71-71]().

### Security Data Flow
The diagram below illustrates how `Settings` enforces the security contract during the `FastAPI` initialization.

**Title: Security Contract Enforcement Flow**
```mermaid
graph TD
    subgraph "Environment_Space"
        ENV_VAR["Environment Variables / .env"]
    end

    subgraph "Code_Entity_Space"
        S["Settings (app/core/config.py)"]
        MV["@model_validator (check_prod_security)"]
        F_APP["FastAPI Instance (app/main.py)"]
        LS["lifespan (app/main.py)"]
    end

    ENV_VAR -->|loads| S
    S -->|triggers| MV
    MV -->|app_env == 'prod'| VALIDATE{"Validate Security"}
    VALIDATE -->|Weak Password| ERROR["ValueError (Abort Startup)"]
    VALIDATE -->|Wildcard CORS| ERROR
    VALIDATE -->|Success| F_APP
    F_APP -->|startup| LS
```
**Sources:** [backend/app/core/config.py:41-61](), [backend/app/main.py:142-151](), [backend/tests/test_config_env_contract.py:9-53]()

---

## Task Queue & Backend Services

The system supports two primary backends for handling long-running tasks (e.g., batch chapter generation).

### Task Queue Backends (`TaskQueueBackend`)
Defined by `task_queue_backend` [backend/app/core/config.py:95-95]():
1.  **`rq` (Redis Queue)**: Recommended for production. Requires a `redis_url` [backend/app/core/config.py:96-96](). Tasks are processed by separate worker processes.
2.  **`inline`**: Processes tasks within the main FastAPI request/response cycle or via immediate background tasks. Useful for lightweight local development.

### Vector & RAG Backends
The system abstracts vector operations through the `VectorBackend` setting [backend/app/core/config.py:119-119]():
*   **`chroma`**: Uses ChromaDB for vector storage. Configured via `vector_chroma_persist_dir` [backend/app/core/config.py:108-108]().
*   **`pgvector`**: Uses PostgreSQL with the `pgvector` extension.
*   **`auto`**: Attempts to detect the best available backend based on the `database_url`.

**Sources:** [backend/app/core/config.py:95-137]()

---

## Fractal Memory Tuning

Fractal Memory is a hierarchical context management system that compresses story history into different "windows" (Recent, Mid-term, Long-term) to fit within LLM context limits.

### Tuning Parameters
Key variables in `Settings` control the granularity of this memory [backend/app/core/config.py:152-161]():

| Variable | Default | Description |
| :--- | :--- | :--- |
| `fractal_recent_window_chapters` | 80 | Number of recent chapters kept in full detail. |
| `fractal_mid_window_chapters` | 200 | Range for medium-term summary compression. |
| `fractal_long_window_chapters` | 600 | Maximum lookback for long-term retrieval. |
| `fractal_char_limit` | 6000 | Maximum characters allocated to fractal context in prompts. |
| `fractal_done_chapters_per_rebuild` | 1000 | Threshold for triggering a full memory index rebuild. |

**Sources:** [backend/app/core/config.py:152-162]()

---

## System Integration Map

The following diagram bridges the high-level configuration concepts to the specific code entities that consume them.

**Title: Configuration Consumption Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        DB_CONFIG["Database Connection"]
        AUTH_CONFIG["Authentication Rules"]
        TASK_CONFIG["Background Workers"]
    end

    subgraph "Code_Entity_Space"
        S["Settings (app/core/config.py)"]
        SL["SessionLocal (app/db/session.py)"]
        ASM["auth_session_middleware (app/main.py)"]
        PTW["start_project_task_watchdog (app/main.py)"]
        BUMP["bump_user_generation_usage (app/services/user_usage_service.py)"]
    end

    DB_CONFIG -.-> S
    AUTH_CONFIG -.-> S
    TASK_CONFIG -.-> S

    S -->|database_url| SL
    S -->|auth_cookie_user_id_name| ASM
    S -->|project_task_watchdog_interval_seconds| PTW
    S -->|auth_activity_touch_interval_seconds| BUMP
```
**Sources:** [backend/app/core/config.py:64-102](), [backend/app/main.py:126-175](), [backend/app/services/user_usage_service.py:24-31]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/versions/6a97ad76d9c1_add_llm_task_presets.py
- backend/alembic/versions/a4f9e5c7d2b1_add_llm_profile_template_fields.py
- backend/app/api/router.py
- backend/app/api/routes/chapter_analysis.py
- backend/app/api/routes/memory.py
- backend/app/core/config.py
- backend/app/db/datetime_compat.py
- backend/app/db/session.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/services/user_usage_service.py
- backend/tests/test_user_usage_stats.py

</details>



This section provides a high-level overview of the `ainovel` backend, a **FastAPI** application designed for complex LLM orchestration, long-running creative writing workflows, and multi-layered memory management.

The backend serves as the coordination hub between the React frontend, the relational database, the vector search engine, and various LLM providers. It is designed to handle both synchronous API requests and asynchronous background tasks (such as batch chapter generation).

### Application Lifecycle & Bootstrap

The application lifecycle is managed via a FastAPI `lifespan` context manager [backend/app/main.py:127-140](). Upon startup, the system performs several bootstrap steps:
1.  **Logging Configuration**: Initializes structured logging [backend/app/main.py:128]().
2.  **Schema Enforcement**: Ensures the database schema is up-to-date [backend/app/main.py:130]().
3.  **Admin & Dev User Setup**: Bootstraps the initial admin user and, in `dev` mode, a local fallback user [backend/app/main.py:131-133]().
4.  **Watchdog Startup**: Launches the `project_task_watchdog` to monitor and reconcile background tasks [backend/app/main.py:134]().

On shutdown, it gracefully stops the watchdog and closes the shared LLM HTTP client [backend/app/main.py:138-139]().

### Middleware Stack

The backend employs a standard middleware stack to handle cross-cutting concerns:

| Middleware | Responsibility | Source |
| :--- | :--- | :--- |
| `CORSMiddleware` | Handles cross-origin requests from the React frontend. | [backend/app/main.py:144-151]() |
| `auth_session_middleware` | Decodes session cookies and populates `request.state.user_id`. | [backend/app/main.py:155-175]() |
| `request_id_and_logging` | Assigns a unique `X-Request-Id` and logs request latency. | [backend/app/main.py:179-218]() |
| `touch_user_activity` | Throttled tracking of user activity for usage statistics. | [backend/app/main.py:208-214]() |

### System Entity Map (Request Flow)

The following diagram illustrates how a request flows through the system components.

**Request Processing Architecture**
```mermaid
graph TD
    User["User/Frontend"] -- "HTTP Request" --> FastAPI["FastAPI (app)"]
    subgraph "Middleware Stack"
        FastAPI --> Auth["auth_session_middleware"]
        Auth --> ReqID["request_id_and_logging_middleware"]
    end
    ReqID --> Router["api_router (app/api/router.py)"]
    Router --> Routes["Route Handlers (app/api/routes/*)"]
    
    subgraph "Dependency Injection"
        Routes --> DbDep["DbDep (SessionLocal)"]
        Routes --> UserDep["UserIdDep"]
    end
    
    Routes --> Services["Services Layer (app/services/*)"]
    Services --> Models["SQLAlchemy Models (app/models/*)"]
    Models --> DB[("Database (SQLite/Postgres)")]
    
    Services -- "Background Job" --> TaskQueue["Task Queue (RQ/Inline)"]
    TaskQueue --> Worker["Worker Process"]
```
Sources: [backend/app/main.py:142-180](), [backend/app/api/router.py:40-73](), [backend/app/db/session.py:50-59]()

### Database Layer

The persistence layer uses **SQLAlchemy ORM**. It is designed to be database-agnostic, supporting **SQLite** for local development and **PostgreSQL** for production.

*   **Session Management**: `SessionLocal` provides non-autoflush sessions [backend/app/db/session.py:50]().
*   **DateTime Compatibility**: A custom `datetime_compat` module ensures consistent UTC handling across different database engines by intercepting SQLAlchemy "load" and "refresh" events [backend/app/db/datetime_compat.py:68-76]().
*   **SQLite Optimization**: When using SQLite, the system automatically enables WAL mode and foreign key constraints [backend/app/db/session.py:36-48]().

**Core Data Model Relations**
```mermaid
erDiagram
    User ||--o{ ProjectMembership : has
    Project ||--o{ ProjectMembership : includes
    Project ||--o{ Chapter : contains
    Project ||--o{ Outline : defines
    Project ||--o{ WorldBookEntry : owns
    Project ||--o{ LLMPreset : configures
    Chapter ||--o{ StoryMemory : generates
    Chapter ||--o{ GenerationRun : records
    Project ||--o{ ProjectTask : executes
```
Sources: [backend/app/models/__init__.py:1-41]()

### Subsystem Navigation

For detailed technical documentation on specific backend areas, see the following child pages:

*   **[API Routes & Request Lifecycle](#2.1)**: Details on `api_router`, dependency injection (e.g., `DbDep`, `UserIdDep`), and RBAC guards.
*   **[Database Models & Migrations](#2.2)**: Comprehensive catalog of the 30+ SQLAlchemy models and Alembic migration strategy.
*   **[Authentication & User Management](#2.3)**: Session management, LinuxDo OIDC integration, and user activity tracking via `touch_user_activity` [backend/app/services/user_activity_service.py]().
*   **[Task Queue & Background Jobs](#2.4)**: Architecture of the background worker system, supporting both `rq` (Redis) and `inline` backends [backend/app/core/config.py:27]().

Sources: [backend/app/main.py](), [backend/app/core/config.py](), [backend/app/db/session.py](), [backend/app/api/router.py]()

---

# Page: API Routes & Request Lifecycle

# API Routes & Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/versions/6a97ad76d9c1_add_llm_task_presets.py
- backend/alembic/versions/a4f9e5c7d2b1_add_llm_profile_template_fields.py
- backend/app/api/router.py
- backend/app/api/routes/chapter_analysis.py
- backend/app/api/routes/chapters.py
- backend/app/api/routes/memory.py
- backend/app/api/routes/outlines.py
- backend/app/schemas/chapters.py
- backend/app/schemas/limits.py
- backend/app/schemas/outline.py
- backend/app/services/project_task_runtime_service.py
- backend/app/utils/sse_response.py
- backend/tests/test_project_task_runtime_reconcile.py

</details>



This page describes the organization of the FastAPI backend routes, the dependency injection system used for authentication and authorization, and the lifecycle of an API request from entry to response.

## Route Organization

The API is structured into modular route files located in `backend/app/api/routes/`. These are aggregated into a single `api_router` which is then included in the main FastAPI application.

### Router Aggregation
The `api_router` defines a global `/api` prefix and includes over 30 sub-routers covering functional areas such as projects, chapters, LLM configuration, and background tasks [backend/app/api/router.py:5-73]().

| Tag | Route Module | Primary Responsibility |
| :--- | :--- | :--- |
| `projects` | `projects.py` | Project CRUD and metadata management. |
| `chapters` | `chapters.py` | Chapter content, AI generation, and planning. |
| `outlines` | `outlines.py` | Story structure and hierarchical outline management. |
| `memory` | `memory.py` | RAG retrieval, structured memory updates, and previews. |
| `tasks` | `tasks.py` | Monitoring and controlling background jobs. |
| `prompts` | `prompts.py` | Prompt preset and block configuration. |

### Request Lifecycle Diagram
The following diagram illustrates the flow of a typical request through the middleware and route layers.

**Diagram: Request Flow and Dependency Injection**
```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as FastAPI Framework
    participant Deps as app.api.deps
    participant Route as Route Handler (e.g. chapters.py)
    participant Service as Service Layer (e.g. generation_service)
    participant DB as SQLAlchemy (Postgres/SQLite)

    Client->>FastAPI: POST /api/chapters/{id}/generate
    FastAPI->>Deps: Resolve UserIdDep (JWT/Session)
    Deps-->>FastAPI: user_id
    FastAPI->>Deps: require_chapter_editor(db, chapter_id, user_id)
    Note over Deps: Validates project membership<br/>and permissions
    Deps-->>Route: chapter object
    Route->>Service: prepare_llm_call(...)
    Service->>DB: Fetch Presets & Context
    DB-->>Service: Data
    Service-->>Route: Prompt & Config
    Route->>Client: HTTP 200 (Streaming SSE Response)
```
Sources: [backend/app/api/router.py:40-73](), [backend/app/api/routes/chapters.py:16-24](), [backend/app/api/routes/chapters.py:901-915]()

## Dependency Injection & RBAC

The system uses FastAPI's `Depends` mechanism to enforce Role-Based Access Control (RBAC) and manage database sessions. These dependencies are defined in `app.api.deps`.

### Core Dependencies
*   **`DbDep`**: Provides a scoped SQLAlchemy `Session` that is automatically closed after the request [backend/app/api/deps.py]().
*   **`UserIdDep`**: Extracts and validates the `user_id` from the session cookie or JWT.

### RBAC Guards
Guard functions verify that a user has sufficient permissions for a specific resource. They raise an `AppError.forbidden()` if checks fail.

| Guard Function | Resource Checked | Requirement |
| :--- | :--- | :--- |
| `require_project_viewer` | `Project` | User is a member or owner of the project. |
| `require_project_editor` | `Project` | User has editor/admin role in the project. |
| `require_chapter_viewer` | `Chapter` | User has view access to the parent project. |
| `require_chapter_editor` | `Chapter` | User has edit access to the parent project. |
| `require_outline_viewer` | `Outline` | User has view access to the parent project. |

Sources: [backend/app/api/routes/chapters.py:16-24](), [backend/app/api/routes/outlines.py:8-15](), [backend/app/api/routes/memory.py:12-13]()

## SSE Response Utilities

For long-running AI generations, the backend utilizes Server-Sent Events (SSE) to provide real-time feedback. The `app.utils.sse_response` module provides standardized utilities for formatting these streams.

### Key SSE Functions
*   **`create_sse_response`**: Wraps a generator into a `StreamingResponse` with appropriate headers (`text/event-stream`, `no-cache`) [backend/app/utils/sse_response.py:105-123]().
*   **`sse_chunk`**: Formats a single token or string for incremental UI updates [backend/app/utils/sse_response.py:55-56]().
*   **`sse_progress`**: Sends status messages and percentage completion [backend/app/utils/sse_response.py:42-52]().
*   **`stream_blocking_call_with_heartbeat`**: Executes a blocking function in a `ThreadPoolExecutor` while yielding heartbeat events to prevent connection timeouts [backend/app/utils/sse_response.py:78-102]().

**Diagram: SSE Generation Lifecycle**
```mermaid
graph TD
    subgraph "app.utils.sse_response"
        START["sse_start()"]
        PROGRESS["sse_progress()"]
        CHUNK["sse_chunk()"]
        RESULT["sse_result()"]
        DONE["sse_done()"]
        ERROR["sse_error()"]
    end

    Route["Chapter Route"] --> START
    Route --> PROC["Generation Process"]
    PROC --> PROGRESS
    PROC --> CHUNK
    PROC --> RESULT
    PROC --> DONE
    PROC -- "On Exception" --> ERROR
```
Sources: [backend/app/utils/sse_response.py:32-75](), [backend/app/api/routes/chapters.py:83-93]()

## Implementation Example: Chapter Generation

The chapter generation route (`POST /chapters/{chapter_id}/generate`) demonstrates the full lifecycle:
1.  **Authorization**: Uses `require_chapter_editor` to ensure the user can modify the chapter [backend/app/api/routes/chapters.py:901]().
2.  **Context Assembly**: Calls `build_chapter_generate_render_values` to gather world book entries, previous chapter summaries, and character cards [backend/app/api/routes/chapters.py:917]().
3.  **Prompt Rendering**: Uses `render_preset_for_task` to merge context into Jinja2 templates [backend/app/api/routes/chapters.py:931-939]().
4.  **Streaming**: Returns a `create_sse_response` that streams tokens from the LLM provider directly to the frontend [backend/app/api/routes/chapters.py:985]().

Sources: [backend/app/api/routes/chapters.py:900-1000](), [backend/app/services/chapter_context_service.py]()

---

# Page: Database Models & Migrations

# Database Models & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py
- backend/app/core/config.py
- backend/app/db/datetime_compat.py
- backend/app/db/session.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/models/generation_run.py
- backend/app/models/user_activity_stat.py
- backend/app/models/user_usage_stat.py
- backend/app/services/run_store.py
- backend/app/services/user_usage_service.py
- backend/tests/test_chapter_generate_stream_keepalive.py
- backend/tests/test_migrations_admin_user_stats.py
- backend/tests/test_sqlite_datetime_compat.py
- backend/tests/test_user_usage_stats.py

</details>



The database layer of **Ai-Novel** is built on **SQLAlchemy ORM** and managed via **Alembic** migrations. It supports both **SQLite** (for local development) and **PostgreSQL** (recommended for production). The system manages over 30 models covering project structure, LLM configurations, hierarchical memory, and user activity tracking.

## Database Architecture & Session Management

The application uses a centralized session management pattern defined in `backend/app/db/session.py`. 

### Engine Configuration
The `engine` is initialized based on the `DATABASE_URL` provided in the environment [backend/app/db/session.py:12-33]().
- **SQLite Support**: When using SQLite, the system enforces `PRAGMA foreign_keys=ON` and `journal_mode=WAL` to improve concurrency [backend/app/db/session.py:36-47]().
- **Postgres Support**: In production, the engine utilizes a connection pool with configurable `pool_size` and `max_overflow` [backend/app/db/session.py:27-31]().

### Session Lifecycle
- `SessionLocal`: A `sessionmaker` instance used for manual session management [backend/app/db/session.py:50]().
- `get_db()`: A FastAPI dependency that provides a database session per request, ensuring it is closed after the response is sent [backend/app/db/session.py:53-58]().
- `write_generation_run`: A specialized service that uses an independent session to persist LLM audit trails, preventing long-lived LLM calls from blocking main request transactions [backend/app/services/run_store.py:22-44]().

### Datetime Compatibility (SQLite vs Postgres)
SQLite does not natively store timezone information. To ensure consistency across backends, the system implements a `datetime_compat` layer:
- **Automatic Normalization**: An SQLAlchemy event listener `_normalize_datetime_fields_on_load` intercepts model loading and coerces naive timestamps into UTC [backend/app/db/datetime_compat.py:68-70]().
- **Coercion Logic**: All incoming datetime values are processed via `coerce_utc_datetime` to ensure they are timezone-aware UTC objects [backend/app/db/datetime_compat.py:16-34]().

**Sources:** [backend/app/db/session.py:1-59](), [backend/app/db/datetime_compat.py:1-76](), [backend/app/services/run_store.py:22-44]()

---

## Model Catalog & Key Relationships

The system's entities are organized into several functional groups. The primary hierarchy follows the path: **User → Project → Chapter → GenerationRun**.

### Core Writing Entities
| Model | Purpose | Key Relationships |
| :--- | :--- | :--- |
| `Project` | Root container for a story. | One-to-Many with `Chapter`, `Outline`, `Character`. |
| `Chapter` | Represents a single manuscript unit. | Belongs to `Project`. Tracks content and status. |
| `Outline` | Structural plan for the novel. | Belongs to `Project`. |
| `Character` | Character profiles/cards. | Belongs to `Project`. |

### LLM & Prompt Configuration
The system separates identity (Profiles) from configuration (Presets).
- `LLMProfile`: Stores provider credentials (e.g., OpenAI API Key) encrypted via Fernet [backend/app/models/__init__.py:8]().
- `LLMPreset`: Project-level settings for which model/parameters to use [backend/app/models/__init__.py:9]().
- `PromptPreset` & `PromptBlock`: Hierarchical prompt assembly system [backend/app/models/__init__.py:21-22]().

### Memory & Knowledge Systems
- **Fractal Memory**: `FractalMemory` stores hierarchical summaries (Scenes, Arcs, Sagas) [backend/app/models/__init__.py:6]().
- **Structured Memory**: Includes `MemoryEntity`, `MemoryRelation`, and `MemoryChangeSet` for graph-based knowledge tracking [backend/app/models/__init__.py:26-34]().
- **World Book**: `WorldBookEntry` for global lore and keyword-triggered context [backend/app/models/__init__.py:41]().

### System Data Flow: Writing to Code
The following diagram bridges the creative writing concepts (Natural Language Space) to the specific SQLAlchemy models (Code Entity Space).

**Writing Flow Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI_Project["Novel Project"]
        UI_Chapter["Chapter Content"]
        UI_LLM["AI Model Settings"]
        UI_Audit["Generation History"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        M_Project["Project (app/models/project.py)"]
        M_Chapter["Chapter (app/models/chapter.py)"]
        M_LlmPreset["LLMPreset (app/models/llm_preset.py)"]
        M_GenRun["GenerationRun (app/models/generation_run.py)"]
    end

    UI_Project --> M_Project
    UI_Chapter --> M_Chapter
    UI_LLM --> M_LlmPreset
    UI_Audit --> M_GenRun

    M_Project -- "1:N" --> M_Chapter
    M_Project -- "1:1" --> M_LlmPreset
    M_Chapter -- "1:N" --> M_GenRun
```
**Sources:** [backend/app/models/__init__.py:1-86](), [backend/app/services/run_store.py:45-77]()

---

## Migrations & Schema Management

**Alembic** is used to handle schema evolution. The system includes logic to automatically ensure the schema is up-to-date during the application startup lifecycle in development environments.

### Bootstrap Process
In `app/main.py`, the `lifespan` event calls `ensure_db_schema()` [backend/app/main.py:127-131](). This is controlled by the `AINOVEL_BOOTSTRAP_IN_APP` environment variable [backend/app/main.py:54-66]().

### Recent Migration History
- **Admin & Usage Stats**: Recent migrations added tables for tracking user activity and generation usage [backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py:1-10]().
- **User Usage Tracking**: The `UserUsageStat` model tracks `total_generated_chars` and `total_generation_calls` per user [backend/app/models/user_usage_stat.py:12-25]().

### Data Integrity & Race Conditions
The system implements retry logic for statistics updates to handle high-concurrency scenarios, specifically catching `IntegrityError` when multiple tasks attempt to update the same user's usage stats simultaneously [backend/app/services/run_store.py:13-21, 78-83]().

**Database Evolution Mapping**
```mermaid
graph LR
    subgraph "Migration Management"
        Alembic["Alembic CLI / app.db.migrations"]
        Versions["alembic/versions/"]
    end

    subgraph "Schema State"
        DB_User["User (app/models/user.py)"]
        DB_Usage["UserUsageStat (app/models/user_usage_stat.py)"]
        DB_Activity["UserActivityStat (app/models/user_activity_stat.py)"]
    end

    Alembic --> Versions
    Versions -- "upgrade()" --> DB_User
    Versions -- "upgrade()" --> DB_Usage
    Versions -- "upgrade()" --> DB_Activity
```
**Sources:** [backend/app/main.py:126-134](), [backend/app/models/user_usage_stat.py:1-29](), [backend/app/services/run_store.py:1-88]()

---

## Key Model Implementation Details

### User Usage Tracking
The `bump_user_generation_usage` function in `user_usage_service.py` is responsible for updating the `UserUsageStat` table. It uses a `db.flush()` call to ensure that subsequent updates within the same transaction recognize the newly created row, preventing duplicate key errors [backend/app/services/user_usage_service.py:24-60]().

### Activity Throttling
User activity is tracked via `UserActivityStat`. To minimize database write load, updates are throttled by `AUTH_ACTIVITY_TOUCH_INTERVAL_SECONDS` (default 30s) [backend/app/core/config.py:78](). This logic is executed in the `auth_session_middleware` but only triggers for `/api/` paths [backend/app/main.py:199-214]().

### Project Task Monitoring
The `ProjectTask` and `ProjectTaskEvent` models store the state of background jobs (like batch generation). The `ProjectTask` model tracks progress, status (queued, running, paused, etc.), and links to a `ProjectTaskRuntime` JSON blob for detailed execution history [backend/app/models/__init__.py:16-17]().

**Sources:** [backend/app/services/user_usage_service.py:24-60](), [backend/app/main.py:199-214](), [backend/app/core/config.py:78](), [backend/app/models/__init__.py:1-86]()

---

# Page: Authentication & User Management

# Authentication & User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/auth.py
- backend/app/services/user_activity_service.py
- backend/tests/test_admin_user_stats.py
- backend/tests/test_auth_session.py
- frontend/src/App.tsx
- frontend/src/lib/lazyImportRetry.ts
- frontend/src/pages/AdminUsersPage.tsx
- frontend/src/pages/LoginPage.tsx
- frontend/src/pages/RouteErrorPage.tsx

</details>



This page details the implementation of identity verification, session management, and administrative user control within the Ai-Novel system. The architecture supports both traditional local credentials and modern OIDC-based single sign-on (SSO), specifically integrated with LinuxDo.

## Local Authentication Flow

Ai-Novel provides a standard local login and registration system. Passwords are never stored in plain text; they are processed using `bcrypt` via the `hash_password` and `verify_password` utilities [backend/app/services/auth_service.py:30-30]().

### Data Flow: Local Login
1.  **Request**: The frontend `LoginPage` [frontend/src/pages/LoginPage.tsx:44-58]() sends a `POST` request to `/api/auth/local/login` [backend/app/api/routes/auth.py:109-109]() containing the `user_id` and `password`.
2.  **Validation**: The backend retrieves the `UserPassword` record [backend/app/api/routes/auth.py:535-535](). If the user is marked as disabled, the request is rejected with a 401 [backend/app/api/routes/auth.py:541-541]().
3.  **Verification**: The system compares the provided password against the stored hash [backend/app/api/routes/auth.py:548-548]().
4.  **Session Establishment**: Upon success, the server generates session cookies via `set_session_cookies` [backend/app/api/routes/auth.py:557-557]().

### Registration Constraints
Registration via `/api/auth/local/register` enforces several security policies:
*   **Reserved IDs**: Users cannot register with the ID defined in `settings.auth_admin_user_id` [backend/app/api/routes/auth.py:596-601]().
*   **Password Strength**: A minimum length (default 8 characters) is enforced [backend/app/api/routes/auth.py:603-608]().
*   **Uniqueness**: Duplicate `user_id` values trigger a 409 Conflict error [backend/app/api/routes/auth.py:633-637]().

## LinuxDo OIDC Integration (PKCE)

The system supports OpenID Connect (OIDC) via LinuxDo, utilizing the Proof Key for Code Exchange (PKCE) flow to enhance security for public clients.

### OIDC Implementation Details
*   **Discovery**: The system dynamically fetches OIDC configuration (endpoints for authorization, token, and userinfo) from the discovery URL [backend/app/api/routes/auth.py:85-123]().
*   **PKCE**: It generates a cryptographically strong `code_verifier` [backend/app/api/routes/auth.py:78-82]() and a corresponding `code_challenge` using SHA-256 [backend/app/api/routes/auth.py:73-75]().
*   **State Management**: Security tokens (state and verifier) are stored in temporary HttpOnly cookies during the redirect flow [backend/app/api/routes/auth.py:175-183]().

### Data Flow: OIDC Authentication
The following diagram illustrates the interaction between the User, Ai-Novel Backend, and the LinuxDo Identity Provider.

**OIDC PKCE Sequence Diagram**
```mermaid
sequenceDiagram
    participant User as "Browser (LoginPage.tsx)"
    participant Backend as "FastAPI (auth.py)"
    participant LinuxDo as "LinuxDo OIDC Provider"

    User->>Backend: GET /api/auth/linuxdo/login
    Backend->>Backend: Generate state & pkce_verifier
    Backend-->>User: Redirect to LinuxDo Auth URL (with code_challenge)
    User->>LinuxDo: Authenticate & Authorize
    LinuxDo-->>User: Redirect to /api/auth/linuxdo/callback?code=XYZ
    User->>Backend: GET /api/auth/linuxdo/callback
    Backend->>Backend: Validate state cookie
    Backend->>LinuxDo: POST /token (code + pkce_verifier)
    LinuxDo-->>Backend: access_token
    Backend->>LinuxDo: GET /userinfo
    LinuxDo-->>Backend: User Profile (linuxdo_id)
    Backend->>Backend: Map to local User or Create New
    Backend-->>User: Set Session Cookies & Redirect to App
```
Sources: [backend/app/api/routes/auth.py:35-40](), [backend/app/api/routes/auth.py:236-285](), [backend/app/api/routes/auth.py:288-438]()

## Session & Cookie Management

Ai-Novel uses a stateless session approach where identity is encoded into signed cookies. This avoids the need for a server-side session store (like Redis) for basic authentication, though it requires a secure `SECRET_KEY`.

| Cookie Name | Purpose | Attributes |
| :--- | :--- | :--- |
| `auth_user_id` | Signed user identifier | HttpOnly, Secure (in prod), SameSite=Lax |
| `auth_expire_at` | Signed expiration timestamp | HttpOnly, Secure (in prod), SameSite=Lax |

The `auth_session_middleware` [backend/app/main.py:17-17]() intercepts every request to decode these cookies. If valid, the `user_id` is attached to `request.state.user_id` for downstream use by dependency injectors like `AuthenticatedUserIdDep` [backend/app/api/deps.py:17-17]().

Sources: [backend/app/core/auth_session.py:18-18](), [backend/tests/test_auth_session.py:50-57]()

## User Activity Tracking

To provide administrators with visibility into system usage, the backend implements a throttled activity tracking mechanism.

### Throttled Touch Cache
Directly updating the database on every API request would create excessive write load. Instead, the `touch_user_activity` service uses an in-memory `_TOUCH_CACHE` [backend/app/services/user_activity_service.py:13-13]() to rate-limit updates.

*   **Logic**: A user's activity is only persisted to the database if the time since their last recorded activity exceeds `settings.auth_activity_touch_interval_seconds` (default 30s) [backend/app/services/user_activity_service.py:50-50]().
*   **Memory Management**: The cache is bounded by `_TOUCH_CACHE_MAX_ENTRIES` (20,000) and automatically trimmed when full to prevent memory leaks in long-running worker processes [backend/app/services/user_activity_service.py:66-72]().

### Activity Data Model
The system tracks the following metrics in the `UserActivityStat` [backend/app/models/user_activity_stat.py]() and `UserUsageStat` [backend/app/models/user_usage_stat.py]() models:
*   **Last Seen**: Timestamp, HTTP method, path, and status code of the last request [backend/app/services/user_activity_service.py:123-127]().
*   **Generation Usage**: Total LLM calls, error counts, and total characters generated [backend/tests/test_admin_user_stats.py:94-101]().

Sources: [backend/app/services/user_activity_service.py:76-128](), [backend/tests/test_admin_user_stats.py:145-150]()

## Admin Management & RBAC

Administrators (users with `is_admin=True`) have access to the `AdminUsersPage` [frontend/src/pages/AdminUsersPage.tsx:87-87]() and associated API endpoints.

### Admin Capabilities
*   **User Oversight**: View all users with keyset pagination (using `cursor`) [backend/tests/test_admin_user_stats.py:171-182]().
*   **Account Control**: Disable/Enable users or reset passwords [frontend/src/pages/AdminUsersPage.tsx:100-101]().
*   **Global Stats**: View aggregate system stats, including total generated characters and online user counts [backend/tests/test_admin_user_stats.py:145-150]().

### Project Memberships (RBAC)
While `is_admin` provides global control, project-level access is governed by memberships. Routes use guards to enforce permissions:
*   `require_project_editor`: Ensures the user can modify project content.
*   `require_chapter_viewer`: Ensures the user has at least read access to chapters.

**User Management Entity Map**
```mermaid
classDiagram
    class User {
        +String id
        +Boolean is_admin
        +DateTime created_at
    }
    class UserPassword {
        +String password_hash
        +DateTime disabled_at
    }
    class UserActivityStat {
        +DateTime last_seen_at
        +String last_seen_path
    }
    class UserUsageStat {
        +Integer total_generation_calls
        +Integer total_generated_chars
    }
    class ProjectMembership {
        +String user_id
        +String project_id
        +String role
    }

    User "1" -- "1" UserPassword : authenticates
    User "1" -- "1" UserActivityStat : tracks
    User "1" -- "1" UserUsageStat : meters
    User "1" -- "n" ProjectMembership : participates
```
Sources: [backend/app/models/user.py](), [backend/app/models/user_password.py](), [backend/app/models/user_activity_stat.py](), [backend/app/models/user_usage_stat.py]()

---

# Page: Task Queue & Background Jobs

# Task Queue & Background Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/versions/b7c4f2e6a901_add_project_task_events_and_runtime_fields.py
- backend/alembic/versions/c4a2b7e91d13_add_batch_generation_runtime_linkage.py
- backend/app/api/routes/batch_generation.py
- backend/app/api/routes/llm_capabilities.py
- backend/app/api/routes/tasks.py
- backend/app/llm/audit.py
- backend/app/models/project_task.py
- backend/app/models/project_task_event.py
- backend/app/services/project_task_event_service.py
- backend/app/services/project_task_service.py
- backend/app/services/task_queue.py

</details>



The Ai-Novel system utilizes a robust background task architecture to handle long-running operations such as batch chapter generation, document ingestion, and automated world-book updates. This system is designed to provide real-time observability to the frontend while ensuring reliability through heartbeats, runtime reconciliation, and flexible backend support (Redis/RQ or In-memory).

## Architecture Overview

The task system is built on three primary layers:
1.  **Persistence Layer**: The `ProjectTask` model tracks the lifecycle and metadata of every background operation [backend/app/models/project_task.py:12-32]().
2.  **Queue Layer**: An abstraction (`TaskQueue`) that supports either a production-ready Redis-backed `rq` queue or a local `inline` thread-pool for development [backend/app/services/task_queue.py:17-18]().
3.  **Observability Layer**: A sequence-based event stream (`ProjectTaskEvent`) that allows the frontend to subscribe to granular updates via Server-Sent Events (SSE) [backend/app/models/project_task_event.py:12-21]().

### Data Flow & Entity Association

The following diagram illustrates how natural language task requests translate into specific code entities and their transitions.

**Diagram: Task Lifecycle and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'Batch Generate'"]
        SystemMonitor["'Is the task stuck?'"]
    end

    subgraph "Code Entity Space (Backend)"
        API["API Route: create_batch_generation_task"]
        Model["Model: ProjectTask (status='queued')"]
        Queue["Service: get_task_queue()"]
        Worker["Worker: run_project_task()"]
        Watchdog["Watchdog: project_task_watchdog"]
        Event["Model: ProjectTaskEvent"]
    end

    UserAction --> API
    API -->|"[app/services/batch_generation_service.py:20]"| Model
    API -->|"[app/services/task_queue.py:136]"| Queue
    Queue -->|"[app/services/project_task_service.py:183]"| Worker
    Worker -->|"[app/services/project_task_event_service.py:68]"| Event
    SystemMonitor --> Watchdog
    Watchdog -->|"[backend/app/models/project_task.py:29]"| Model
```
Sources: [backend/app/api/routes/batch_generation.py:130-140](), [backend/app/services/task_queue.py:136-140](), [backend/app/services/project_task_service.py:181-186](), [backend/app/services/project_task_event_service.py:68-75]().

## ProjectTask Model & Lifecycle

The `ProjectTask` class is the central authority for any background job. It includes fields for idempotency, attempt tracking, and high-resolution timing [backend/app/models/project_task.py:15-32]().

### Task Statuses
*   **queued**: Initial state. Task is waiting for a worker [backend/app/models/project_task.py:20]().
*   **running**: Worker has picked up the task and is updating the `heartbeat_at` timestamp [backend/app/models/project_task.py:29]().
*   **paused**: Execution suspended (primarily used in `BatchGenerationTask`) [backend/app/api/routes/batch_generation.py:57]().
*   **failed**: Task terminated with an error, stored in `error_json` [backend/app/models/project_task.py:25]().
*   **done / succeeded**: Task completed successfully [backend/app/services/project_task_service.py:29]().
*   **canceled**: Manually stopped by the user [backend/app/services/project_task_service.py:28]().

### Heartbeat & Watchdog
To handle worker crashes or "zombie" tasks, the system implements a heartbeat mechanism. Active workers update `heartbeat_at` periodically [backend/app/services/project_task_runtime_service.py:23](). A global watchdog process (runtime reconciliation) identifies tasks in the `running` state with stale heartbeats and marks them as `failed` or re-enqueues them [backend/alembic/versions/b7c4f2e6a901_add_project_task_events_and_runtime_fields.py:23-25]().

Sources: [backend/app/models/project_task.py:12-42](), [backend/app/services/project_task_service.py:28-30]().

## Queue Backends: RQ vs Inline

The system abstracts the queue implementation via the `TaskQueue` protocol [backend/app/services/task_queue.py:10]().

| Feature | `rq` (Redis Queue) | `inline` (In-memory) |
| :--- | :--- | :--- |
| **Use Case** | Production / Scaled deployments | Local development / Testing |
| **Concurrency** | Managed by `rq worker` processes | Managed by `threading.Thread` pool [backend/app/services/task_queue.py:131-134]() |
| **Persistence** | Tasks survive backend restart | Tasks lost on restart |
| **Dependencies** | Requires Redis server | None |
| **Max Concurrency** | Configurable via workers | Default 4, Max 8 [backend/app/services/task_queue.py:26,42]() |

The `inline` worker uses a `queue.Queue` to manage `(TaskKind, task_id)` pairs and dispatches them to specialized runners like `run_batch_generation_task` or `run_import_task` [backend/app/services/task_queue.py:164-184]().

Sources: [backend/app/services/task_queue.py:17-47, 122-140, 163-187]().

## Batch Generation Lifecycle

Batch generation is the most complex task type, involving multiple sub-items (chapters). It utilizes `BatchGenerationTask` and `BatchGenerationTaskItem` models to track progress at a granular level [backend/app/models/batch_generation_task.py:12-43]().

**Diagram: Batch Generation State Machine**
```mermaid
stateDiagram-v2
    [*] --> queued: create_batch_generation_task
    queued --> running: Worker starts processing
    running --> running: Update heartbeat_at
    running --> paused: pause_requested=True
    paused --> queued: resume (requeue_batch_project_task)
    running --> failed: Unhandled Exception
    running --> done: All items processed
    failed --> queued: retry_project_task
```

### Runtime Control Functions
*   **`pause_batch_generation`**: Sets `pause_requested = True` in the DB. The worker checks this flag between chapter generations to stop gracefully [backend/app/api/routes/batch_generation.py:22, 26]().
*   **`sync_batch_generation_checkpoint`**: Saves the current state (e.g., current chapter index) to `checkpoint_json` so the task can resume from where it left off [backend/app/api/routes/batch_generation.py:25, 27]().
*   **`recalculate_batch_generation_counts`**: Updates the `failed_count` and `skipped_count` to ensure the UI progress bar is accurate [backend/app/api/routes/batch_generation.py:23]().

Sources: [backend/app/api/routes/batch_generation.py:16-27, 57-78](), [backend/alembic/versions/c4a2b7e91d13_add_batch_generation_runtime_linkage.py:22-42]().

## Task Events & Real-time Streaming

The `ProjectTaskEvent` system provides a transaction-safe way to log task progress. Instead of polling the `ProjectTask` table, the frontend connects to an SSE stream [backend/app/api/routes/tasks.py:40-41]().

### SSE Implementation (`stream_project_task_events`)
1.  **Initial Snapshot**: Upon connection, the server sends a `snapshot` event containing all currently active tasks (`queued` or `running`) for the project [backend/app/api/routes/tasks.py:62-72]().
2.  **Incremental Events**: The server polls for new rows in `project_task_events` where `seq > last_event_id` [backend/app/api/routes/tasks.py:77-91]().
3.  **Heartbeat**: If no events occur, a `keep-alive` comment is sent every 10 seconds to prevent proxy timeouts [backend/app/api/routes/tasks.py:95-97]().

### Event Payload
Events include a `kind` (e.g., `batch_generation`), an `event_type` (e.g., `started`, `progress`, `failed`), and a `payload_json` which often contains a redacted snapshot of the task's current state [backend/app/services/project_task_event_service.py:68-90]().

Sources: [backend/app/api/routes/tasks.py:40-100](), [backend/app/services/project_task_event_service.py:12-15, 68-90, 189-213](), [backend/app/models/project_task_event.py:12-26]().

## Runtime Reconciliation

The system performs "Runtime Reconciliation" to ensure the database state matches the physical reality of the workers. This is handled by the `ProjectTaskRuntimeViewService`.

### Key Functions
*   **`build_project_task_runtime_view`**: Aggregates the `ProjectTask` data with its associated `ProjectTaskEvent` history to build a "Timeline" of execution [backend/app/api/routes/tasks.py:17, 135-147]().
*   **`cancel_project_task`**: Transitions a task to `canceled` status. If using the `rq` backend, it attempts to kill the remote job; if `inline`, it marks the task for abandonment [backend/app/api/routes/tasks.py:166-179]().
*   **`retry_project_task`**: Increments the `attempt` counter, resets the status to `queued`, and re-inserts it into the `TaskQueue` [backend/app/api/routes/tasks.py:150-163]().

Sources: [backend/app/api/routes/tasks.py:135-179](), [backend/app/services/project_task_service.py:115-135](), [backend/app/services/project_task_event_service.py:93-110]().

---

# Page: LLM Integration Layer

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/llm.py
- backend/app/api/routes/llm_preset.py
- backend/app/api/routes/llm_profiles.py
- backend/app/api/routes/projects.py
- backend/app/core/logging.py
- backend/app/llm/capabilities.py
- backend/app/llm/client.py
- backend/app/schemas/llm_test.py
- backend/app/services/generation_service.py
- backend/requirements.lock.txt
- backend/requirements.txt
- backend/tests/test_llm_client_logging.py
- backend/tests/test_llm_profile_sync_preset_defaults.py
- backend/tests/test_llm_test_endpoint_retry_details.py
- backend/tests/test_logging_setup.py

</details>



The **LLM Integration Layer** is the core subsystem responsible for communicating with Large Language Model providers. It abstracts the complexities of different API protocols (OpenAI, Anthropic, Gemini) into a unified internal interface, manages user credentials via encrypted profiles, and provides a sophisticated prompt engineering engine based on modular blocks.

### System Architecture

The layer is structured into three distinct tiers that bridge high-level writing tasks to low-level network requests:

1.  **Client Abstraction**: A unified calling interface (`call_llm` / `call_llm_stream`) that handles provider dispatching, retry logic, and parameter filtering.
2.  **Configuration Management**: A hierarchy of `LLMProfile` (credentials), `LLMPreset` (project defaults), and `LLMTaskPreset` (task-specific overrides).
3.  **Prompt Engineering**: A block-based assembly system that uses Jinja2 templates to build complex context windows while staying within model token limits.

#### Data Flow: Task to API Call
The following diagram illustrates how a generation request (e.g., "Write Chapter") resolves its configuration and prompts before hitting the network.

**Configuration & Prompt Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Generation Task (e.g., Write Chapter)"]
        PromptReq["Prompt Template (Jinja2)"]
    end

    subgraph "Code Entity Space"
        Preset["LLMPreset (Project Level)"]
        TaskPreset["LLMTaskPreset (Task Level)"]
        Profile["LLMProfile (User Credentials)"]
        
        Client["call_llm / call_llm_stream"]
        Dispatcher["Provider Dispatcher"]
        
        subgraph "Providers"
            OAI["OpenAI Provider"]
            ANT["Anthropic Provider"]
            GEM["Gemini Provider"]
        end
    end

    Task --> TaskPreset
    TaskPreset -- "Overrides" --> Preset
    Preset -- "Uses ID" --> Profile
    
    Profile -- "API Key / Base URL" --> Client
    TaskPreset -- "Model / Params" --> Client
    PromptReq -- "System/User String" --> Client
    
    Client --> Dispatcher
    Dispatcher --> OAI
    Dispatcher --> ANT
    Dispatcher --> GEM
```
**Sources:** [backend/app/llm/client.py:122-205](), [backend/app/api/routes/llm_profiles.py:67-94](), [backend/app/api/routes/llm_preset.py:74-108]()

---

### 3.1 LLM Client & Provider Abstraction
The system provides a unified interface for both blocking and streaming LLM calls. It supports multiple backends including OpenAI (and compatible APIs), Anthropic, and Google Gemini.

*   **Unified Interface**: Functions like `call_llm` and `call_llm_stream` accept a standard set of parameters and handle the conversion to provider-specific payloads [backend/app/llm/client.py:84-110]().
*   **Parameter Filtering**: Since providers support different hyperparameters (e.g., `top_k` for Gemini/Anthropic vs `presence_penalty` for OpenAI), the client automatically filters unsupported keys to prevent API errors [backend/app/llm/client.py:17-41]().
*   **Resilience**: Implements automatic retry logic with exponential backoff for retryable errors (e.g., rate limits, timeouts) [backend/app/api/routes/llm.py:93-147]().
*   **Security**: All logs are passed through a redaction engine that masks API keys and sensitive tokens using regex patterns [backend/app/core/logging.py:128-141]().

For details, see [LLM Client & Provider Abstraction](#3.1)

---

### 3.2 LLM Profiles, Presets & Task Modules
Configuration is managed through a tiered system to balance global ease-of-use with granular control.

| Entity | Scope | Purpose |
| :--- | :--- | :--- |
| **LLMProfile** | User | Stores encrypted API keys, base URLs, and default provider settings [backend/app/models/llm_profile.py](). |
| **LLMPreset** | Project | Defines the default model and parameters for an entire project [backend/app/models/llm_preset.py](). |
| **LLMTaskPreset** | Task | Overrides settings for specific tasks (e.g., using a cheaper model for "Outline" but a premium one for "Chapter Write") [backend/app/models/llm_task_preset.py](). |

*   **Encryption**: API keys are encrypted at rest using `SECRET_ENCRYPTION_KEY` [backend/app/api/routes/llm_profiles.py:128-135]().
*   **Synchronization**: Updating a Profile can automatically propagate changes (like base URL or model) to all bound Project Presets [backend/app/api/routes/llm_profiles.py:67-94]().
*   **Capability Registry**: The system normalizes `max_tokens` and context window limits based on the detected model to ensure prompts don't exceed provider constraints [backend/app/llm/capabilities.py:18-38]().

For details, see [LLM Profiles, Presets & Task Modules](#3.2)

---

### 3.3 Prompt Presets & Prompt Engineering
The "Prompt Studio" architecture allows for complex, context-aware prompt generation without hardcoding strings in the backend logic.

*   **Block-Based Assembly**: Prompts are composed of `PromptBlock` entities, which can be shared across different presets.
*   **Jinja2 Templating**: Supports dynamic variable injection (e.g., `{{ chapter_title }}`, `{{ world_settings }}`) for rich context [backend/app/services/prompt_presets.py]().
*   **Budgeting & Enforcement**: The system calculates the token cost of each block and can "audit" or "enforce" limits, ensuring the most important information (like the current scene) is prioritized over less critical context (like distant world-building entries).

**Prompt Component Mapping**
```mermaid
classDiagram
    class PromptPreset {
        +String name
        +String active_for_task
        +List blocks
    }
    class PromptBlock {
        +String identifier
        +String template_content
        +Int priority_rank
        +Int injection_order
    }
    class JinjaRenderer {
        +render(template, context)
    }
    PromptPreset "1" *-- "many" PromptBlock : contains
    PromptBlock ..> JinjaRenderer : processed by
```
**Sources:** [backend/app/services/prompt_presets.py](), [backend/app/api/routes/llm_profiles.py:15-28]()

For details, see [Prompt Presets & Prompt Engineering](#3.3)

---

# Page: LLM Client & Provider Abstraction

# LLM Client & Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/llm.py
- backend/app/core/logging.py
- backend/app/llm/client.py
- backend/app/llm/registry.py
- backend/app/llm/utils.py
- backend/requirements.lock.txt
- backend/requirements.txt
- backend/tests/test_llm_client_logging.py
- backend/tests/test_llm_config_audit.py
- backend/tests/test_llm_config_registry.py
- backend/tests/test_llm_test_endpoint_retry_details.py
- backend/tests/test_logging_setup.py

</details>



This section describes the abstraction layer used to interact with various Large Language Model (LLM) providers. The system provides a unified interface for both blocking and streaming requests, handling provider-specific parameter filtering, error normalization, and secure logging.

## Unified Interface: `call_llm` and `call_llm_stream`

The core of the LLM integration resides in `backend/app/llm/client.py`. It abstracts away the differences between providers like OpenAI, Anthropic, and Google Gemini.

### Implementation Details
- **`call_llm`**: Executes a synchronous completion request. It constructs the message list (system + user), normalizes the `base_url`, filters parameters based on the provider's capabilities, and dispatches the call to the specific provider module [backend/app/llm/client.py:217-235]().
- **`call_llm_stream`**: Provides an `Iterator[str]` for real-time token streaming. It returns a tuple containing the generator and an `LLMStreamState` object to track metadata like latency and dropped parameters [backend/app/llm/client.py:84-109]().
- **HTTP Client Management**: Both functions utilize `get_llm_http_client()` to retrieve a shared `httpx.Client` optimized for LLM workloads [backend/app/llm/client.py:131]().

### Provider Dispatching
The system dispatches requests based on the `provider` string:
- `openai` / `openai_compatible`: Uses `call_openai_chat_completions` [backend/app/llm/client.py:139-154]().
- `openai_responses`: Specialized handler for OpenAI's response format [backend/app/llm/client.py:156-171]().
- `anthropic`: Uses `call_anthropic_messages` [backend/app/llm/client.py:173-187]().
- `gemini`: Uses `call_gemini_generate_content` [backend/app/llm/client.py:189-203]().

**Sources:** [backend/app/llm/client.py:1-235](), [backend/app/llm/http_client.py:1-15]()

## Parameter Filtering & Normalization

Different providers support different hyperparameters. The `_filter_params` function ensures that only supported keys are sent to the upstream API, preventing `400 Bad Request` errors due to unknown parameters.

| Provider Group | Supported Parameters |
| :--- | :--- |
| **OpenAI / Responses** | `temperature`, `top_p`, `max_tokens`, `presence_penalty`, `frequency_penalty`, `stop` |
| **OpenAI Compatible** | `temperature`, `top_p`, `max_tokens`, `stop` |
| **Anthropic / Gemini** | `temperature`, `top_p`, `max_tokens`, `top_k`, `stop` |

Any parameters passed in the `params` dictionary that are not in the "supported" set for that provider are moved to a `dropped_params` list, which is returned in the `LLMCallResult` [backend/app/llm/client.py:17-41]().

**Sources:** [backend/app/llm/client.py:17-41](), [backend/app/llm/registry.py:99-153]()

## LLM Call Data Flow

The following diagram illustrates how a high-level request (e.g., from a test endpoint or a background task) flows through the abstraction layer to the specific provider implementation.

### System Call Flow
```mermaid
graph TD
    subgraph "API / Task Space"
        A["llm_test (api/routes/llm.py)"]
        B["Background Task"]
    end

    subgraph "Abstraction Layer (app/llm/client.py)"
        C["call_llm"]
        D["_filter_params"]
        E["_attach_llm_error_context"]
    end

    subgraph "Provider Modules (app/llm/providers/)"
        F["openai_chat.py"]
        G["anthropic_messages.py"]
        H["gemini_generate_content.py"]
    end

    A --> C
    B --> C
    C --> D
    D --> C
    C -- "dispatch by provider" --> F
    C -- "dispatch by provider" --> G
    C -- "dispatch by provider" --> H
    F -- "raises httpx.Timeout" --> E
    G -- "raises AppError" --> E
```
**Sources:** [backend/app/api/routes/llm.py:95-105](), [backend/app/llm/client.py:138-205](), [backend/tests/test_llm_client_logging.py:13-40]()

## Retry Logic & Timeout Calculation

The system implements a robust retry mechanism, particularly visible in the `llm_test` endpoint and background generation tasks.

- **Timeout Configuration**: Timeouts are calculated dynamically. The `read_timeout` is based on `timeout_seconds`, while `connect`, `write`, and `pool` timeouts are capped at 10 seconds to ensure the system doesn't hang indefinitely on connection issues [backend/app/llm/client.py:132-136]().
- **Retry Strategy**: The `is_retryable_llm_error` utility determines if an error (like `LLM_TIMEOUT` or `LLM_UPSTREAM_ERROR`) warrants a retry [backend/app/api/routes/llm.py:108]().
- **Exponential Backoff**: Retries use `compute_backoff_seconds` with jitter to prevent thundering herd problems [backend/app/api/routes/llm.py:137-143]().

**Sources:** [backend/app/api/routes/llm.py:90-147](), [backend/app/llm/client.py:132-136](), [backend/tests/test_llm_test_endpoint_retry_details.py:42-67]()

## Logging & Security (API Key Redaction)

To prevent sensitive information from leaking into logs, the system employs a multi-layered redaction strategy in `backend/app/core/logging.py`.

### Sensitive Data Masking
The `_redact_secrets` function uses several regular expressions to identify and mask:
- **API Keys**: Patterns like `sk-****`, `AIza****`, and `Bearer ****` [backend/app/core/logging.py:128-136]().
- **URL Credentials**: Passwords embedded in connection strings [backend/app/core/logging.py:130]().
- **Query Parameters**: Sensitive keys in URLs (e.g., `?key=...`) [backend/app/core/logging.py:131]().

### Safe Detail Filtering
When an `AppError` is logged, the `safe_log_details` function filters the `details` dictionary. It only allows keys defined in `_SAFE_LOG_DETAIL_KEYS`, such as `status_code`, `provider`, `model`, and `latency_ms` [backend/app/core/logging.py:143-163]().

### LLM Context Enrichment
The system automatically enriches error logs with LLM-specific metadata (provider, model, host) via `_attach_llm_error_context` to facilitate debugging without exposing the full request payload [backend/app/llm/client.py:65-81]().

### Logging Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        L1["log_event (core/logging.py)"]
        L2["_redact_secrets (core/logging.py)"]
        L3["safe_log_details (core/logging.py)"]
        E1["AppError (core/errors.py)"]
    end

    subgraph "Data Space"
        D1["API Keys (sk-...)"]
        D2["Upstream Errors"]
        D3["Request Metadata"]
    end

    D1 --> L2
    L2 --> L1
    E1 -- "contains" --> D2
    D2 --> L3
    L3 --> L1
    D3 --> L1
```
**Sources:** [backend/app/core/logging.py:32-49](), [backend/app/core/logging.py:115-136](), [backend/app/llm/client.py:53-81]()

---

# Page: LLM Profiles, Presets & Task Modules

# LLM Profiles, Presets & Task Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/llm_models.py
- backend/app/api/routes/llm_preset.py
- backend/app/api/routes/llm_profiles.py
- backend/app/api/routes/llm_task_presets.py
- backend/app/api/routes/projects.py
- backend/app/llm/capabilities.py
- backend/app/schemas/llm_preset.py
- backend/app/schemas/llm_profiles.py
- backend/app/schemas/llm_task_presets.py
- backend/app/schemas/llm_test.py
- backend/app/services/batch_generation_service.py
- backend/app/services/characters_auto_update_service.py
- backend/app/services/generation_service.py
- backend/app/services/graph_auto_update_service.py
- backend/app/services/llm_profile_template.py
- backend/app/services/llm_task_preset_resolver.py
- backend/tests/test_llm_profile_sync_preset_defaults.py
- backend/tests/test_llm_task_preset_resolver.py

</details>



The LLM Integration Layer utilizes a three-tier configuration hierarchy to manage provider credentials, project-wide defaults, and specialized task overrides. This system ensures that sensitive API keys are stored securely while providing granular control over model parameters (temperature, top_p, token limits) for different stages of the writing pipeline.

## Configuration Hierarchy

The system resolves LLM configurations through a fallback chain, allowing a project to have a "Main Module" (Project Default) and multiple "Task Modules" (Task Overrides).

| Level | Entity | Scope | Purpose |
| :--- | :--- | :--- | :--- |
| **User** | `LLMProfile` | Global (per User) | Holds credentials (encrypted API keys) and base templates for model parameters. |
| **Project** | `LLMPreset` | Project-wide | The "Main Module". Defines the default model and parameters for a specific project. |
| **Task** | `LLMTaskPreset` | Task-specific | The "Task Module". Overrides the project default for specific operations (e.g., `chapter_generate`, `graph_auto_update`). |

### Data Flow: Profile to Preset Synchronization
When a user updates an `LLMProfile`, the changes can automatically propagate to all `LLMPreset` and `LLMTaskPreset` rows bound to that profile ID [backend/app/api/routes/llm_profiles.py:67-94]().

**Entity Relationship and Sync Flow**
```mermaid
graph TD
    subgraph "User Space"
        P["LLMProfile (Credentials & Template)"]
    end

    subgraph "Project Space"
        PR["Project (llm_profile_id)"]
        PS["LLMPreset (Main Module)"]
        TP["LLMTaskPreset (Task Module)"]
    end

    P -- "syncs to" --> PS
    P -- "syncs to" --> TP
    PR -- "references" --> P
    
    PS -- "fallback for" --> TP
    
    style P stroke-width:4px
```
Sources: [backend/app/api/routes/llm_profiles.py:67-94](), [backend/app/models/project.py:1-20](), [backend/app/services/llm_profile_template.py:57-70]()

---

## LLMProfile: User Credentials & Security

`LLMProfile` acts as the primary container for API credentials. To protect sensitive data, API keys are never stored in plain text.

- **Encryption**: API keys are encrypted using `encrypt_secret` before being stored in `api_key_ciphertext` [backend/app/api/routes/llm_profiles.py:132]().
- **Masking**: A masked version (e.g., `sk-...abcd`) is stored in `api_key_masked` for UI display [backend/app/api/routes/llm_profiles.py:135]().
- **Normalization**: Base URLs and Model names are normalized using the `llm_contract_service` to ensure compatibility across providers [backend/app/api/routes/llm_profiles.py:110-116]().

Sources: [backend/app/api/routes/llm_profiles.py:107-139](), [backend/app/core/secrets.py:1-10]()

---

## LLM Task Modules & Resolution

The system supports specialized overrides for different AI tasks. If a task (e.g., `outline_generate`) has a corresponding `LLMTaskPreset` entry in the database, the `resolve_task_llm_config` function will prioritize it over the project's `LLMPreset` [backend/app/services/llm_task_preset_resolver.py:99-133]().

### Resolution Logic
1. **Check Task Override**: Look for `LLMTaskPreset` matching `(project_id, task_key)` [backend/app/services/llm_task_preset_resolver.py:93-95]().
2. **Fallback to Project Default**: If no override exists, use `LLMPreset` for the project [backend/app/services/llm_task_preset_resolver.py:96-96]().
3. **Resolve API Key**: 
    - Use header-provided key if available.
    - Otherwise, look up the `LLMProfile` bound to the preset (or project) and decrypt its stored key [backend/app/services/llm_task_preset_resolver.py:111-123]().

**Task Configuration Resolution**
```mermaid
sequenceDiagram
    participant S as Service (e.g. graph_auto_update)
    participant R as llm_task_preset_resolver
    participant DB as SQLAlchemy (SQLite/Postgres)
    participant C as llm_contract_service

    S->>R: resolve_task_llm_config(project, task_key)
    R->>DB: get LLMTaskPreset(project_id, task_key)
    alt Task Preset Exists
        DB-->>R: LLMTaskPreset
    else No Task Preset
        R->>DB: get LLMPreset(project_id)
        DB-->>R: LLMPreset
    end
    R->>C: normalize_max_tokens_for_provider(...)
    R->>R: _to_prepared_llm_call(row)
    R-->>S: ResolvedTaskPreset (with api_key & PreparedLlmCall)
```
Sources: [backend/app/services/llm_task_preset_resolver.py:87-133](), [backend/app/services/graph_auto_update_service.py:60-93]()

---

## Capability Registry & Token Normalization

The system maintains a registry of model capabilities to prevent context overflow and optimize output lengths.

- **Token Limits**: `max_output_tokens_limit` and `max_context_tokens_limit` are retrieved from the `llm.registry` to enforce safety boundaries [backend/app/llm/capabilities.py:26-31]().
- **Normalization**: The `normalize_max_tokens_for_provider` function ensures that if a user requests "0" or "null" tokens, the system defaults to a recommended value for that specific model (e.g., 4096 for GPT-4o) [backend/app/services/llm_contract_service.py:18-20]().
- **Timeout Management**: Default timeouts are set to 180 seconds but can be customized per profile or preset [backend/app/services/llm_profile_template.py:14-14]().

### Model Capability Structure
| Function | Return Type | Description |
| :--- | :--- | :--- |
| `get_model_token_caps` | `ModelTokenCaps` | Returns both output and context limits [backend/app/llm/capabilities.py:18-23](). |
| `recommended_max_tokens` | `int` | Returns a safe default (e.g., 8192) if registry lookup fails [backend/app/llm/capabilities.py:34-38](). |

Sources: [backend/app/llm/capabilities.py:1-39](), [backend/app/services/llm_contract_service.py:9-20]()

---

## Implementation Detail: PreparedLlmCall

Before an LLM is invoked, the preset is transformed into a `PreparedLlmCall` object. This object contains sanitized parameters ready for the `llm.client`.

```python
@dataclass(frozen=True, slots=True)
class PreparedLlmCall:
    provider: str
    model: str
    base_url: str
    timeout_seconds: int
    params: dict[str, Any] # temperature, top_p, max_tokens, stop, etc.
    params_json: str
    extra: dict[str, Any]
```
[backend/app/services/generation_service.py:18-26]()

### Key Functions
- `prepare_llm_call(preset)`: Converts a database `LLMPreset` into the dataclass, parsing JSON strings for `stop` sequences and `extra` parameters [backend/app/services/generation_service.py:74-97]().
- `with_param_overrides(llm_call, overrides)`: Allows runtime modification of parameters (e.g., reducing temperature for a specific retry) [backend/app/services/generation_service.py:100-118]().

Sources: [backend/app/services/generation_service.py:1-118]()

---

# Page: Prompt Presets & Prompt Engineering

# Prompt Presets & Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/fractal.py
- backend/app/api/routes/prompts.py
- backend/app/resources/prompt_presets/content_optimize_v1/preset.json
- backend/app/resources/prompt_presets/fractal_v2_v1/preset.json
- backend/app/resources/prompt_presets/post_edit_v1/preset.json
- backend/app/schemas/batch_generation.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/llm_contract_service.py
- backend/app/services/prompt_preset_canary.py
- backend/app/services/prompt_preset_integrity.py
- backend/app/services/prompt_presets.py
- backend/tests/test_fractal_memory_service.py
- backend/tests/test_prompt_task_reachability_registry.py
- frontend/src/components/writing/ContentOptimizeCompareDrawer.tsx
- frontend/src/components/writing/PromptInspectorDrawer.tsx
- frontend/src/components/writing/types.ts
- frontend/src/lib/promptTaskCatalog.ts
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx
- frontend/src/pages/writing/useBatchGeneration.ts

</details>



This page details the architecture and implementation of the Prompt Engineering layer in Ai-Novel. The system uses a modular, block-based approach to construct LLM prompts, allowing for dynamic context injection, template-based rendering, and granular control over token budgets and provider-specific formatting.

## Prompt Architecture Overview

The system decomposes a prompt into hierarchical entities: **PromptPresets** and **PromptBlocks**. This modularity allows the engine to assemble complex instructions and context from reusable components.

### Core Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `PromptPreset` | A collection of blocks associated with specific tasks (e.g., chapter generation). It defines the scope and versioning. | [backend/app/models/prompt_preset.py:1-25]() |
| `PromptBlock` | The atomic unit of a prompt. Contains a Jinja2 template, injection logic, and role (system/user/assistant). | [backend/app/models/prompt_block.py:1-35]() |
| `PromptTask` | A registry of supported LLM tasks (e.g., `outline_generate`, `chapter_analyze`) that presets can bind to. | [backend/app/services/prompt_task_catalog.py:1-40]() |

### Assembly and Rendering Pipeline

Prompts are assembled by the `render_preset_for_task` function. It fetches the active preset for a given task, filters blocks based on triggers, and renders templates using Jinja2.

**Prompt Assembly Logic:**
1. **Resolution**: The system identifies the `PromptPreset` marked as `active_for` the requested task. [backend/app/api/routes/prompts.py:45-46]()
2. **Filtering**: `PromptBlock` entries are evaluated against `triggers`. If a block has triggers, it is only included if the trigger conditions (passed in the context) are met. [backend/app/models/prompt_block.py:22-25]()
3. **Ordering**: Blocks are sorted by `injection_order`. [backend/app/api/routes/prompts.py:172-175]()
4. **Templating**: Each block's `template` is rendered using `render_template`, which provides access to project variables, characters, and memory context. [backend/app/services/prompting.py:24-25]()

**Sources:** [backend/app/models/prompt_preset.py](), [backend/app/models/prompt_block.py](), [backend/app/services/prompt_presets.py]()

---

## Block-Based Prompt Assembly

Prompt assembly uses specific metadata on `PromptBlock` to determine how fragments are stitched together into a final LLM payload.

### Injection Logic

- **injection_order**: An integer determining the sequence of blocks. Lower numbers appear first. [backend/app/api/routes/prompts.py:79-80]()
- **role**: Assigns the block to a specific LLM message role (`system`, `user`, `assistant`). [backend/app/models/prompt_block.py:15-16]()
- **marker_key**: Used for identifying specific segments during post-processing or for UI highlighting in the Prompt Inspector. [backend/app/api/routes/prompts.py:76-77]()

### Natural Language to Code Entity Space: Prompt Rendering

The following diagram illustrates how raw template strings in the database are transformed into structured LLM messages.

**Diagram: Prompt Assembly Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Templates)"
        T1["Jinja2 Template: 'Write a chapter about {{char_name}}'"]
        T2["Jinja2 Template: 'Style: {{style_guide}}'"]
    end

    subgraph "Code Entity Space (Backend Logic)"
        PB1["PromptBlock (identifier='char_intro', role='system')"]
        PB2["PromptBlock (identifier='style', role='system')"]
        PP["PromptPreset (active_for='chapter_generate')"]
        
        RS["render_preset_for_task()"]
        RT["render_template()"]
        CO["ContextOptimizer"]
    end

    T1 --> PB1
    T2 --> PB2
    PB1 --> PP
    PB2 --> PP
    
    PP --> RS
    RS --> RT
    RT --> CO
    CO --> FinalPayload["List[ChatMessage]"]
```
**Sources:** [backend/app/services/prompt_presets.py:45-46](), [backend/app/services/prompting.py:24-25](), [backend/app/models/prompt_block.py]()

---

## Context Budgeting & Optimization

To prevent exceeding LLM token limits while maximizing useful context, the system employs a unified budgeting strategy.

### Priority and Budgeting
Each `PromptBlock` can define a `budget_json` containing:
- **Max Tokens**: Hard limit for the specific block. [backend/app/services/prompt_presets.py:106-107]()
- **Priority Rank**: Used by the `ContextOptimizer` to decide which blocks to truncate or drop if the total token count exceeds the model's `max_context_tokens_limit`. [backend/app/llm/capabilities.py:16-17]()

### Fractal Memory Injection
The `FractalMemory` system provides a hierarchical summary of the story (Scenes → Arcs → Sagas). This is injected into prompts via the `fractal` memory module.
- **Deterministic Mode**: Rebuilds memory based on fixed chapter windows. [backend/app/services/fractal_memory_service.py:24-25]()
- **LLM-v2 Mode**: Uses an LLM to generate more nuanced summaries for the fractal layers. [backend/app/services/fractal_memory_service.py:28-29]()

**Sources:** [backend/app/services/prompt_budget.py](), [backend/app/services/context_optimizer.py](), [backend/app/services/fractal_memory_service.py]()

---

## LLM Contract Enforcement

The system enforces "contracts" on LLM outputs to ensure they follow required formats (e.g., JSON schemas or specific XML tags).

### Audit vs. Enforce Mode
- **Audit Mode**: Logs violations of the contract but allows the generation to proceed.
- **Enforce Mode**: If the LLM fails to meet the contract (e.g., missing required JSON fields), the system may trigger a retry or fail the task.

The `llm_contract_service.py` handles the validation of outputs against the expected schema defined in the `PromptPreset`. [backend/app/services/llm_contract_service.py]()

**Sources:** [backend/app/services/llm_contract_service.py](), [backend/app/services/prompt_preset_integrity.py]()

---

## Prompt Studio & Resource Files

The **Prompt Studio** is the primary UI for engineering and testing prompts.

### Resource Files
Default presets are stored as JSON resource files in `backend/app/resources/prompt_presets/`. These serve as "blueprints" that are imported into the database when a project is initialized.
- **Example Resource**: `content_optimize_v1/preset.json` defines the default blocks for the content optimization task. [backend/app/services/prompt_preset_resources.py:23-24]()

### Prompt Preview and Inspection
The `PromptStudioPage` allows users to:
1. **Preview**: Render a prompt for a specific task using real project data. [frontend/src/pages/PromptStudioPage.tsx:47-51]()
2. **Inspect**: Use the `PromptInspectorDrawer` during writing to see exactly what is being sent to the LLM, including all injected memory blocks. [frontend/src/components/writing/PromptInspectorDrawer.tsx]()

**Diagram: Prompt Studio Data Interaction**
```mermaid
graph LR
    subgraph "Frontend (React)"
        PSP["PromptStudioPage"]
        PTP["PromptTemplatesPage"]
        PID["PromptInspectorDrawer"]
    end

    subgraph "API Routes"
        PR["/api/projects/{id}/prompt_presets"]
        PV["/api/prompt_presets/preview"]
    end

    subgraph "Services"
        PPS["prompt_presets.py"]
        PRS["prompt_preset_resources.py"]
    end

    PSP --> PR
    PTP --> PV
    PV --> PPS
    PR --> PRS
```
**Sources:** [frontend/src/pages/PromptStudioPage.tsx](), [backend/app/api/routes/prompts.py](), [backend/app/services/prompt_preset_resources.py]()

## Key Implementation Summary

| Component | File | Role |
| :--- | :--- | :--- |
| **Jinja2 Rendering** | `app/services/prompting.py` | Handles variable substitution in templates. |
| **Budget Estimation** | `app/services/prompt_budget.py` | Token counting and text trimming logic. |
| **Task Catalog** | `app/services/prompt_task_catalog.py` | Defines valid task keys like `chapter_generate`. |
| **Resource Loading** | `app/services/prompt_preset_resources.py` | Manages filesystem-based default presets. |
| **Fractal Logic** | `app/services/fractal_memory_service.py` | Constructs the hierarchical story context block. |

**Sources:** [backend/app/services/prompting.py](), [backend/app/services/prompt_budget.py](), [backend/app/services/prompt_task_catalog.py](), [backend/app/services/prompt_preset_resources.py](), [backend/app/services/fractal_memory_service.py]()

---

# Page: Writing Workflow

# Writing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/outline.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/tests/test_outline_generation_guidance.py
- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/pages/OutlinePage.tsx
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/writing/useChapterGeneration.ts
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts

</details>



The creative writing workflow in Ai-Novel is a multi-stage pipeline designed to transition from a high-level concept to a fully realized long-form novel. It leverages a combination of structured data (JSON schemas) and Large Language Models (LLMs) to ensure consistency across plot, characters, and style.

### Workflow Overview

The system follows a linear progression for project initialization, but allows for iterative loops between outline management and chapter generation.

1.  **Project Setup**: Defining the "Seed" (Genre, Logline, World Settings).
2.  **Outline Generation**: Creating the "Skeleton" (Chapters, Beats, and Plot Arcs).
3.  **Chapter Writing**: Developing the "Body" (Scene generation, Post-editing, Optimization).
4.  **Batch Generation**: Automated mass production of chapters based on the outline.
5.  **Post-Processing**: Refining content via specialized AI pipelines.

### Creative Lifecycle Diagram

The following diagram illustrates how user intent flows through the frontend components into the backend services and persistence layers.

**Creative Flow: Concept to Content**
```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["ProjectWizardPage"] -- "Configure Seed" --> B["OutlinePage"]
        B -- "Generate Structure" --> C["WritingPage"]
        C -- "Iterative Polish" --> D["BatchGenerationModal"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "POST /api/projects/:id/outline/generate" --> E["outline.py"]
        E -- "calls" --> F["call_llm_stream_messages"]
        F -- "validates" --> G["OutlinePayloadNormalizer"]
        
        C -- "POST /api/chapters/:id/generate" --> H["generation_pipeline.py"]
        H -- "records" --> I["write_generation_run"]
        
        D -- "POST /api/projects/:id/batch_generate" --> J["BatchGenerationTask"]
    end

    subgraph "Persistence (Database)"
        G -- "Save" --> K[("Outline Table")]
        I -- "Save" --> L[("GenerationRun Table")]
        J -- "Save" --> M[("ProjectTask Table")]
    end
```
**Sources:** [frontend/src/pages/ProjectWizardPage.tsx:122-182](), [backend/app/api/routes/outline.py:121-188](), [frontend/src/pages/writing/useChapterGeneration.ts:106-140](), [backend/app/services/run_store.py:37-37]()

---

### 4.1 Project Setup & Wizard
The `ProjectWizardPage` serves as the entry point for new projects. It tracks the state of initialization via `computeWizardProgress` [frontend/src/pages/ProjectWizardPage.tsx:89-98](). 

*   **Initialization Macro**: The `autoOutlineAndChapters` function allows for a one-click setup that generates a 12-chapter starting point [frontend/src/pages/ProjectWizardPage.tsx:122-153]().
*   **Contextual Seed**: Settings include `genre`, `logline`, `world_setting`, and `style_guide` [backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md:1-25]().

For details, see [Project Setup & Wizard](#4.1).

### 4.2 Outline Generation & Management
The `OutlinePage` manages the structural integrity of the story. For long-form novels (≥80 chapters), the system switches to a **Segmented Generation Mode** [backend/app/api/routes/outline.py:67-67]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Batch Sizing** | Calculates optimal chapter chunks (6-18) for generation. | [backend/app/api/routes/outline.py:56-57]() |
| **Gap Repair** | Identifies and fills missing chapter numbers in the sequence. | [backend/app/api/routes/outline.py:62-65]() |
| **Normalization** | Enforces JSON schema for chapter numbers and beats. | [backend/app/services/outline_payload_normalizer.py:52-52]() |

For details, see [Outline Generation & Management](#4.2).

### 4.3 Chapter Writing & AI Generation
The `WritingPage` provides an IDE-like environment for drafting. The `useChapterGeneration` hook manages the lifecycle of a generation request, including pre-flight checks and SSE (Server-Sent Events) streaming [frontend/src/pages/writing/useChapterGeneration.ts:106-136]().

*   **Plan-First Mode**: Forces the LLM to generate a scene plan before the prose [frontend/src/pages/writing/useChapterGeneration.ts:68-68]().
*   **Marker Stream Parser**: A specialized utility `createChapterMarkerStreamParser` identifies structural markers in the AI stream to update the UI in real-time [frontend/src/services/chapterMarkerStreamParser.ts:9-9]().

For details, see [Chapter Writing & AI Generation](#4.3).

### 4.4 Batch Generation
For high-volume production, the `BatchGenerationTask` handles asynchronous chapter creation. 

**Batch Execution Architecture**
```mermaid
sequenceDiagram
    participant UI as BatchGenerationModal
    participant API as api/routes/projects.py
    participant Worker as BatchGenerationWorker
    participant LLM as generation_pipeline.py

    UI->>API: POST /batch_generate
    API->>Worker: Queue ProjectTask
    loop For Each Chapter
        Worker->>LLM: run_step("generate")
        LLM-->>Worker: Content MD
        Worker->>Worker: Update Progress (SSE)
    end
    Worker-->>UI: Task Complete
```
**Sources:** [frontend/src/pages/writing/useChapterGeneration.ts:133-140](), [backend/app/api/routes/outline.py:41-49]()

For details, see [Batch Generation](#4.4).

### 4.5 Generation Pipeline & Post-Processing
The backend `generation_pipeline.py` defines the discrete steps of text production. Each generation is recorded as a `GenerationRun` to allow for comparison and audit [backend/app/services/run_store.py:37-37]().

*   **Post-Edit**: An optional pass to sanitize and refine AI prose [frontend/src/pages/writing/useChapterGeneration.ts:69-70]().
*   **Content-Optimize**: A high-level rewrite pass based on style guides [frontend/src/pages/writing/useChapterGeneration.ts:71-71]().
*   **Prompt Inspector**: A debugging tool to view the final rendered prompt before it hits the LLM [frontend/src/components/writing/AiGenerateDrawer.tsx:28-28]().

For details, see [Generation Pipeline & Post-Processing](#4.5).

---
**Sources:**
- `frontend/src/pages/ProjectWizardPage.tsx`
- `frontend/src/pages/WritingPage.tsx`
- `frontend/src/pages/OutlinePage.tsx`
- `backend/app/api/routes/outline.py`
- `frontend/src/pages/writing/useChapterGeneration.ts`
- `backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md`
- `frontend/src/services/sseClient.ts`

---

# Page: Project Setup & Wizard

# Project Setup & Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/prompts/PromptsVectorRagSection.tsx
- frontend/src/pages/prompts/llmApiError.test.ts
- frontend/src/pages/prompts/llmApiError.ts
- frontend/src/pages/prompts/promptsCopy.test.ts
- frontend/src/pages/prompts/promptsCopy.ts
- frontend/src/pages/prompts/usePromptsPageState.ts
- frontend/src/pages/settings/SettingsCoreSections.tsx
- frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx
- frontend/src/pages/settings/useSettingsPageState.ts
- frontend/src/pages/writing/useChapterGeneration.ts

</details>



The **Project Setup & Wizard** system provides a structured, multi-step onboarding experience for new novel projects. It ensures that critical configurations—such as LLM credentials, genre definitions, world-building constraints, and character profiles—are established before the user proceeds to outline generation or chapter writing.

## ProjectWizardPage & One-Click Initialization

The `ProjectWizardPage` serves as the entry point for project creation and configuration. It tracks the completion state of various setup phases to guide the user through a logical workflow.

### Wizard Step States
The system uses a progression model to determine the status of each setup step: `todo`, `done`, or `skipped`. This state is managed via the `useWizardProgress` hook [frontend/src/hooks/useWizardProgress.ts](), which interacts with the backend to verify if prerequisites for subsequent writing stages are met.

| Step | Requirement | Code Reference |
| :--- | :--- | :--- |
| **LLM Setup** | Successful connection test to a provider | [frontend/src/pages/prompts/usePromptsPageState.ts:16-17]() |
| **Project Info** | Name, Genre, and Logline saved | [frontend/src/pages/settings/useSettingsPageState.ts:17-18]() |
| **World Setting** | Content in world_setting or style_guide | [frontend/src/pages/settings/SettingsCoreSections.tsx:117-121]() |
| **Characters** | At least one character card created | [frontend/src/pages/WritingPage.tsx:28]() |

### The autoOutlineAndChapters Macro
During the final stage of the wizard, users can trigger a "one-click" initialization. This macro automates the transition from a logline to a full project structure by:
1. Calling the LLM to expand the logline into a multi-chapter outline.
2. Initializing the chapter list based on the generated outline segments.
3. Setting default writing styles for the project.

## Project Settings & Metadata

Project settings are divided into core metadata and technical generation constraints. These are managed primarily through the `SettingsCoreSections` component.

### Genre, Logline, and World Settings
The backend stores these as part of the `Project` and `ProjectSettings` models. The UI provides a dedicated interface for defining the creative boundaries of the story:

*   **Project Info**: Includes the project name, genre (e.g., "Xuanhuan", "Sci-Fi"), and a high-level logline [frontend/src/pages/settings/SettingsCoreSections.tsx:85-114]().
*   **Creative Settings**: Three primary text blocks that inform the LLM's creative direction:
    *   `world_setting`: Geography, magic systems, or historical context.
    *   `style_guide`: Tone, perspective (1st/3rd person), and prose requirements.
    *   `constraints`: "Do-not-do" lists (e.g., "no modern slang").
    *   *Source*: [frontend/src/pages/settings/SettingsCoreSections.tsx:122-153]()

### Auto-Update Mechanisms
The system includes background workers that trigger after a chapter is marked as `done`. Users can toggle these in the settings to maintain consistency automatically:
*   `auto_update_worldbook_enabled`: Extracts new terms into the World Book.
*   `auto_update_characters_enabled`: Updates character status based on recent events.
*   *Source*: [frontend/src/pages/settings/SettingsCoreSections.tsx:156-193]()

## Writing Styles & Character Cards

### Writing Styles
Writing styles are managed via `WritingStyle` entities. They allow users to switch between different prose "flavors" (e.g., "Action-oriented", "Descriptive"). 
*   **Presets**: Global styles provided by the system [frontend/src/components/writing/AiGenerateDrawer.tsx:90]().
*   **User Styles**: Custom styles defined by the user for specific project needs [frontend/src/components/writing/AiGenerateDrawer.tsx:91]().
*   **Default Selection**: A project-wide default style can be set to ensure consistency across AI-generated chapters [frontend/src/components/writing/AiGenerateDrawer.tsx:92]().

### Character Cards
Character cards are essential components of the prompt assembly process. Each card contains:
*   **Metadata**: Name, age, role.
*   **Description**: Physical appearance and personality traits.
*   **Dynamic Context**: Injected into the `AiGenerateDrawer` during chapter generation to ensure the LLM maintains character voice and attributes [frontend/src/components/writing/AiGenerateDrawer.tsx:20-21]().

## Technical Data Flow

The following diagram illustrates how the Wizard state interacts with the Project and LLM configuration entities.

**Wizard Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        Input_Logline["Story Idea / Logline"]
        Input_Genre["Genre Selection"]
        Input_API["API Key / Provider"]
    end

    subgraph "Code Entity Space (System State)"
        WizProgress["useWizardProgress (Hook)"]
        LlmForm["LlmForm (Interface)"]
        ProjForm["ProjectForm (Interface)"]
        apiClient["apiJson (Service)"]
    end

    Input_API -->|Tests Connection| LlmForm
    LlmForm -->|Success| markWizardLlmTestOk["markWizardLlmTestOk()"]
    markWizardLlmTestOk --> WizProgress

    Input_Logline --> ProjForm
    Input_Genre --> ProjForm
    ProjForm -->|POST /api/projects| apiClient
    apiClient -->|Updates| markWizardProjectChanged["markWizardProjectChanged()"]
    markWizardProjectChanged --> WizProgress

    WizProgress -->|Determines| WizardNextBar["WizardNextBar (Component)"]
```
*Sources: [frontend/src/pages/prompts/usePromptsPageState.ts](), [frontend/src/pages/settings/useSettingsPageState.ts](), [frontend/src/services/wizard.ts]()*

## Configuration UI Structure

The `useSettingsPageState` hook orchestrates the data flow between the backend and the various settings sections.

**Settings Page Component Hierarchy**
```mermaid
graph TD
    subgraph "SettingsPage (Container)"
        direction TB
        SettingsCore["SettingsCoreSections"]
        SettingsRAG["SettingsVectorRagSection"]
        SettingsQP["SettingsQueryPreprocessingSection"]
        SettingsFeat["SettingsFeatureDefaultsSection"]
    end

    subgraph "Data Entities (frontend/src/types/index.ts)"
        Project["Project Model"]
        ProjectSettings["ProjectSettings Model"]
    end

    SettingsCore ---|syncs| Project
    SettingsRAG ---|syncs| ProjectSettings
    SettingsQP ---|syncs| ProjectSettings
    SettingsFeat ---|syncs| LocalStorage["localStorage (Memory Injection)"]
```
*Sources: [frontend/src/pages/settings/useSettingsPageState.ts:54-65](), [frontend/src/pages/settings/SettingsCoreSections.tsx:9-36]()*

### Memory Injection Defaults
A unique aspect of the setup is the `writing_memory_injection_default`. This setting determines whether the AI writing assistant automatically queries the World Book and Story Memory. This is stored in `localStorage` per user/project to provide a persistent UI state across sessions [frontend/src/pages/settings/useSettingsPageState.ts:130-148]().

| Feature | Scope | Persistence |
| :--- | :--- | :--- |
| World Setting | Project | Database (`ProjectSettings`) |
| API Keys | User/Global | Database (`LLMProfile` - Encrypted) |
| Memory Injection | User/Project | `localStorage` |

*Sources: [frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx:25-55](), [frontend/src/pages/writing/useChapterGeneration.ts:98-104]()*

---

# Page: Outline Generation & Management

# Outline Generation & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/outline.py
- backend/app/api/routes/outlines.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/app/schemas/chapters.py
- backend/app/schemas/limits.py
- backend/app/schemas/outline.py
- backend/app/services/outline_payload_normalizer.py
- backend/tests/test_chapter_bulk_create_schema_limits.py
- backend/tests/test_outline_generation_guidance.py
- backend/tests/test_outline_large_payload_endpoints.py
- backend/tests/test_outline_manual_json_parse_endpoints.py
- backend/tests/test_outline_schema_limits.py
- backend/tests/test_run_store_retry.py
- frontend/nginx.conf
- frontend/src/pages/OutlinePage.tsx
- frontend/src/pages/outline/OutlinePageSections.tsx
- frontend/src/pages/outline/outlineCopy.ts
- frontend/src/pages/outline/outlineModels.test.ts
- frontend/src/pages/outline/outlineModels.ts
- frontend/src/pages/outline/useOutlineGenerationState.ts
- frontend/src/pages/outline/useOutlinePageState.ts
- frontend/src/pages/outlineParsing.test.ts
- frontend/src/pages/outlineParsing.ts
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts

</details>



The **Outline Generation & Management** system handles the creation and maintenance of a novel's structural blueprint. It supports two primary modes: a standard single-pass generation for shorter works and a **Segmented Generation Mode** for long-form novels (≥80 chapters). The system utilizes Server-Sent Events (SSE) for real-time progress tracking, gap repair algorithms for structural integrity, and a normalization layer to handle manually pasted or malformed LLM outputs.

## OutlinePage UI & State

The `OutlinePage` is the primary interface for managing the novel's structure. It is composed of several specialized sections coordinated by a central state hook.

- **`OutlinePage`**: The root component that renders the header, action bar, editor, and modals [frontend/src/pages/OutlinePage.tsx:15-31]().
- **`useOutlinePageState`**: Manages the loading state, dirty (unsaved) status, and visibility of modals [frontend/src/pages/OutlinePage.tsx:16-16]().
- **`OutlineGenerationModal`**: Provides the UI for configuring generation requirements, such as target chapter count and style overrides [frontend/src/pages/OutlinePage.tsx:28-28]().
- **`UnsavedChangesGuard`**: Prevents data loss by intercepting navigation if the outline has unsaved modifications [frontend/src/pages/OutlinePage.tsx:22-22]().

### UI Component Interaction

The following diagram illustrates how the frontend components interact with the backend via the `SSEPostClient`.

**Outline Generation Data Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["OutlinePage"] --> B["useOutlinePageState"]
        B --> C["OutlineGenerationModal"]
        C --> D["SSEPostClient"]
    end

    subgraph "Backend (FastAPI)"
        D -- "POST /api/projects/{id}/outline/generate" --> E["outline.py:generate_outline_handler"]
        E --> F["_prepare_outline_generation"]
        F --> G["_generate_outline_segmented_with_llm"]
        G -- "SSE Events" --> D
    end

    subgraph "Storage"
        E --> H["Outline Model (DB)"]
    end
```
**Sources:** [frontend/src/pages/OutlinePage.tsx:15-32](), [backend/app/api/routes/outline.py:121-130](), [frontend/src/services/sseClient.ts:76-90]().

## Generation Modes & Logic

The backend determines the generation strategy based on the `target_chapter_count` extracted from the request body [backend/app/api/routes/outline.py:172-172]().

### 1. Standard Generation
Used when the target chapter count is below the `OUTLINE_SEGMENT_TRIGGER_CHAPTER_COUNT` (80 chapters) [backend/app/api/routes/outline.py:67-67](). The LLM attempts to generate the entire outline in a single response.

### 2. Segmented Generation Mode
Triggered for long-form content (≥80 chapters). This mode breaks the generation into smaller batches to avoid LLM context window limits and output truncation [backend/app/api/routes/outline.py:67-67]().

- **Batch Size Calculation**: The batch size is dynamically adjusted based on the total target. For 200 chapters, it defaults to 10 chapters per batch [backend/tests/test_outline_generation_guidance.py:65-69]().
- **Context Window**: Each batch generation includes a "recent context window" (last 24 chapters) to maintain narrative continuity [backend/app/api/routes/outline.py:73-73]().
- **Gap Repair**: If the LLM skips chapter numbers, the `_enforce_outline_chapter_coverage` function identifies missing indices [backend/tests/test_outline_generation_guidance.py:151-166](). A subsequent "Gap Repair" phase uses `_fill_outline_missing_chapters_with_llm` to target these specific gaps [backend/tests/test_outline_generation_guidance.py:18-18]().
- **Final Sweep**: A final pass ensures no single chapters are left missing, with up to 3 attempts per missing chapter [backend/app/api/routes/outline.py:65-66]().

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `OUTLINE_SEGMENT_TRIGGER` | 80 | Threshold for segmented mode |
| `OUTLINE_SEGMENT_MAX_BATCH` | 12 | Maximum chapters per LLM call |
| `OUTLINE_GAP_REPAIR_MAX` | 120 | Max missing chapters allowed for repair |
| `OUTLINE_RECENT_WINDOW` | 24 | Chapters provided as context for next batch |

**Sources:** [backend/app/api/routes/outline.py:56-77](), [backend/tests/test_outline_generation_guidance.py:59-69]().

## Data Normalization & Schema Limits

The system must handle various output formats, including raw Markdown and structured JSON.

### OutlinePayloadNormalizer
The `normalize_outline_content_and_structure` function is responsible for converting inconsistent LLM outputs or manual pastes into a standard format [backend/app/services/outline_payload_normalizer.py:18-35]().
1. It attempts to parse the `content_md` as JSON if no explicit structure is provided [backend/app/services/outline_payload_normalizer.py:29-29]().
2. It extracts the `chapters` array and `outline_md` summary [backend/app/services/outline_payload_normalizer.py:30-34]().
3. This ensures that manually pasted outlines are correctly indexed into the system's chapter management tools [backend/tests/test_outline_manual_json_parse_endpoints.py:101-118]().

### Schema Limits
To support massive novels, the outline schemas use higher limits than standard text fields:
- **`MAX_OUTLINE_MD_CHARS`**: 400,000 characters for the summary [backend/tests/test_outline_schema_limits.py:20-20]().
- **`MAX_OUTLINE_STRUCTURE_JSON_CHARS`**: 1,000,000 characters for the detailed chapter beats [backend/tests/test_outline_schema_limits.py:43-43]().
- **Bulk Chapter Creation**: Supports up to 800 chapters in a single operation [backend/tests/test_chapter_bulk_create_schema_limits.py:12-17]().

**Sources:** [backend/app/services/outline_payload_normalizer.py:1-36](), [backend/tests/test_outline_schema_limits.py:7-52](), [backend/tests/test_chapter_bulk_create_schema_limits.py:7-35]().

## Implementation Details

### Progress Hooks via SSE
During segmented generation, the backend emits progress updates to the frontend via `sse_progress` [backend/app/api/routes/outline.py:47-47]().
- **`OutlineSegmentProgressHook`**: A callback function used to send real-time status (e.g., "Generating chapters 10-20...") back to the UI [backend/app/api/routes/outline.py:80-80]().
- **Heartbeats**: The system sends heartbeats every 1.0 seconds to prevent proxy timeouts (e.g., Nginx) during long LLM calls [backend/app/api/routes/outline.py:60-60]().

### Backend Logic Association
The following diagram maps the logical generation steps to the specific functions in `backend/app/api/routes/outline.py`.

**Segmented Generation Logic Map**
```mermaid
graph TD
    subgraph "API Entry"
        R["POST /outline/generate"] --> P["_prepare_outline_generation"]
    end

    subgraph "Generation Pipeline"
        P --> S{"Should Segment?"}
        S -- "No" --> G["_generate_outline_with_llm"]
        S -- "Yes" --> SG["_generate_outline_segmented_with_llm"]
        
        SG --> B["_build_outline_segment_prompts"]
        B --> CALL["call_llm_and_record"]
        CALL --> PARSE["_parse_outline_batch_output"]
        PARSE --> GAP{"Gaps Found?"}
        GAP -- "Yes" --> REPAIR["_fill_outline_missing_chapters_with_llm"]
    end

    subgraph "Contract Enforcement"
        REPAIR --> C["_enforce_outline_chapter_coverage"]
        C --> N["normalize_outline_content_and_structure"]
    end
```
**Sources:** [backend/app/api/routes/outline.py:121-130](), [backend/tests/test_outline_generation_guidance.py:10-29](), [backend/app/services/outline_payload_normalizer.py:18-20]().

### Output Contracts
The system uses a strict JSON contract for outline generation to ensure the LLM returns a parseable structure [backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md:1-9]().
- **`outline_md`**: Contains high-level plot planning and suspense distribution [line 19]().
- **`chapters`**: An array of objects containing `number`, `title`, and `beats` [line 7]().
- **Dynamic Rules**: The contract template injects `chapter_count_rule` and `chapter_detail_rule` based on the target length to guide the LLM's verbosity [line 13-15]().

**Sources:** [backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md:1-20](), [backend/tests/test_outline_generation_guidance.py:130-149]().

---

# Page: Chapter Writing & AI Generation

# Chapter Writing & AI Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/chapters.py
- backend/requirements-dev.txt
- backend/ruff.toml
- backend/scripts/run_quality_gate.py
- backend/tests/test_chapters_meta_contract.py
- backend/tests/test_rbac_project_memberships.py
- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/components/writing/ChapterListPanel.tsx
- frontend/src/components/writing/ChapterVirtualList.tsx
- frontend/src/components/writing/chapterVirtualList.test.ts
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/writing/WritingPageSections.tsx
- frontend/src/pages/writing/useChapterGeneration.ts
- frontend/src/pages/writing/useWritingPageState.ts
- frontend/src/pages/writing/writingPageModels.ts

</details>



The `WritingPage` is the primary workspace for authors, facilitating chapter CRUD operations, real-time AI generation, and advanced content optimization. The system utilizes a sophisticated streaming architecture to provide immediate feedback while managing complex background tasks like memory retrieval and post-generation editing.

## Writing Workspace Layout

The writing interface is a multi-layered React application that synchronizes local editor state with backend persistence.

### Component Structure
- **WritingWorkspace**: The main container for the editor, toolbar, and status indicators [frontend/src/pages/writing/WritingPageSections.tsx:60-70]().
- **ChapterListPanel**: A virtualized list providing navigation across the project's chapters [frontend/src/components/writing/ChapterListPanel.tsx:5-24]().
- **AiGenerateDrawer**: The configuration interface for AI generation, allowing users to tune instructions, styles, and memory modules [frontend/src/components/writing/AiGenerateDrawer.tsx:41-145]().
- **WritingStreamFloatingCard**: Displays real-time status and character counts during SSE streaming [frontend/src/pages/WritingPage.tsx:27-27]().

### Chapter CRUD
Chapter management is handled by the `useChapterCrud` hook, which manages chapter creation, deletion, and selection [frontend/src/pages/writing/useWritingPageState.ts:185-195]().
- **Creation**: Chapters are created via `POST /api/projects/{id}/chapters` [backend/app/api/routes/chapters.py:110-125]().
- **Bulk Creation**: The `ProjectWizardPage` supports `bulkCreateProjectChapters` to initialize an entire project structure from an AI-generated outline [frontend/src/pages/ProjectWizardPage.tsx:173-182]().

## AI Generation Lifecycle

The generation process is managed by the `useChapterGeneration` hook, which coordinates between the frontend UI and the FastAPI SSE endpoints [frontend/src/pages/writing/useChapterGeneration.ts:106-118]().

### 1. Pre-flight & Payload Construction
Before initiating a request, the system validates the current state and constructs a `ChapterGenerateRequest`.
- **Validation**: Checks for missing prerequisite chapters if `require_sequential` is enabled [frontend/src/pages/writing/useChapterGeneration.ts:14-19]().
- **Context Injection**: The backend builds a "context pack" including World Book entries, character cards, and previous chapter summaries [backend/app/api/routes/chapters.py:71-76]().
- **Macro Seeds**: A seed is generated (or provided) to ensure deterministic outputs where possible [backend/app/api/routes/chapters.py:120-125]().

### 2. SSE Streaming & Parsing
The system uses `SSEPostClient` to handle long-running LLM calls while maintaining a heartbeat to prevent timeouts [frontend/src/services/sseClient.ts]().

| Event Type | Description |
| :--- | :--- |
| `start` | Initialization of the generation task [backend/app/utils/sse_response.py:91](). |
| `progress` | Updates on internal steps (e.g., "Retrieving Memory", "Planning") [backend/app/utils/sse_response.py:89](). |
| `chunk` | Incremental text fragments from the LLM [backend/app/utils/sse_response.py:85](). |
| `result` | Final payload containing the full markdown and metadata [backend/app/utils/sse_response.py:90](). |

### 3. Chapter Marker Stream Parser
To handle structured LLM outputs during a stream, the `createChapterMarkerStreamParser` is used to identify boundaries between "Plan", "Content", and "Summary" sections within a single stream [frontend/src/pages/writing/useChapterGeneration.ts:9-9]().

### Generation Data Flow
The following diagram maps the frontend hooks to the backend service entities.

**Diagram: Writing Generation Pipeline**
```mermaid
sequenceDiagram
    participant UI as "AiGenerateDrawer [frontend]"
    participant Hook as "useChapterGeneration [frontend]"
    participant SSE as "SSEPostClient [frontend]"
    participant API as "chapters.py [backend]"
    participant Svc as "generation_pipeline.py [backend]"

    UI->>Hook: triggerGenerate(mode)
    Hook->>Hook: saveChapter() (if dirty)
    Hook->>SSE: post("/api/chapters/{id}/generate_stream")
    SSE->>API: ChapterGenerateRequest
    API->>Svc: run_chapter_generate_llm_step()
    Svc-->>API: SSE Chunks (Plan/Content)
    API-->>SSE: sse_chunk()
    SSE-->>Hook: onChunk()
    Hook->>UI: Update streamProgress
```
*Sources: [frontend/src/pages/writing/useChapterGeneration.ts:106-210](), [backend/app/api/routes/chapters.py:47-56](), [backend/app/services/generation_pipeline.py:50-56]()*

## Advanced Generation Modes

### Plan-First Mode
When `plan_first` is enabled, the generation is split into two distinct LLM phases:
1. **Planning**: The LLM generates a detailed chapter beat/outline based on the project context [backend/app/services/generation_pipeline.py:54-54]().
2. **Expansion**: The generated plan is injected back into the prompt context for the final prose generation [backend/app/services/chapter_context_service.py:73-74]().

### Post-Edit & Content-Optimize
These modes involve a secondary pass after the initial generation to improve quality.
- **Post-Edit**: Focuses on style consistency and technical errors [backend/app/services/generation_pipeline.py:55-55]().
- **Content-Optimize**: Enhances narrative flow and character depth [backend/app/services/generation_pipeline.py:52-52]().

**Comparison Flow**:
The UI provides a "Compare" view where users can see the `raw` vs `edited` content side-by-side. The user's choice is recorded via the `post_edit_adoption` endpoint [backend/app/api/routes/chapters.py:106-110]().

**Diagram: Post-Generation Comparison Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Author Instruction"] --> B["AI Generated Prose"]
        B --> C["Post-Edited Version"]
    end

    subgraph "Code Entity Space"
        B -- "Stored in" --> R1["GenerationRun [backend/models/generation_run.py]"]
        C -- "Stored in" --> R2["GenerationRun [backend/models/generation_run.py]"]
        D["PostEditCompare [frontend/src/pages/writing/useChapterGeneration.ts]"] -- "Tracks" --> R1
        D -- "Tracks" --> R2
        E["applyPostEditVariant()"] -- "Calls" --> F["/api/chapters/{id}/post_edit_adoption"]
    end
```
*Sources: [frontend/src/pages/writing/useChapterGeneration.ts:46-53](), [backend/app/api/routes/chapters.py:106-110](), [backend/app/models/generation_run.py:34-34]()*

## Error Handling & Fallbacks

The writing system implements several layers of resilience:
- **SSE Heartbeat**: `SSE_BLOCKING_STEP_HEARTBEAT_SECONDS` ensures the connection remains open during long "thinking" or "retrieval" phases [backend/app/api/routes/chapters.py:103-103]().
- **Retry Logic**: LLM calls use `compute_backoff_seconds` to handle rate limits or transient provider errors [backend/app/services/llm_retry.py:58-65]().
- **Unsaved Changes Guard**: The `UnsavedChangesGuard` prevents data loss by blocking navigation if the editor `dirty` state is true [frontend/src/pages/WritingPage.tsx:23-23]().

*Sources: [backend/app/api/routes/chapters.py:1-103](), [frontend/src/pages/writing/useChapterGeneration.ts:1-210](), [frontend/src/components/writing/AiGenerateDrawer.tsx:1-145](), [frontend/src/pages/WritingPage.tsx:1-31]()*

---

# Page: Batch Generation

# Batch Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/fractal.py
- backend/app/models/batch_generation_task.py
- backend/app/schemas/batch_generation.py
- backend/app/services/prompt_presets.py
- backend/tests/test_batch_generation_runtime_linkage.py
- backend/tests/test_batch_generation_worker_pause_recovery.py
- backend/tests/test_batch_generation_worker_terminal_noop.py
- frontend/index.html
- frontend/public/favicon.svg
- frontend/src/components/atelier/WizardNextBar.tsx
- frontend/src/components/writing/BatchGenerationModal.tsx
- frontend/src/components/writing/ContentOptimizeCompareDrawer.tsx
- frontend/src/components/writing/PromptInspectorDrawer.tsx
- frontend/src/components/writing/types.ts
- frontend/src/lib/routes.test.ts
- frontend/src/lib/routes.ts
- frontend/src/pages/writing/useBatchGeneration.ts

</details>



Batch Generation is a high-level orchestration system that allows users to generate multiple chapters sequentially without manual intervention. It leverages the `BatchGenerationTask` entity to manage a queue of `BatchGenerationTaskItem` records, providing a robust lifecycle that supports pausing, resuming, and error recovery.

## BatchGenerationTask Lifecycle

The lifecycle of a batch generation task is managed by both the backend worker and the frontend `useBatchGeneration` hook. A task progresses through several statuses defined in the schema [backend/app/schemas/batch_generation.py:12-13]().

### Task Statuses
- **queued**: Task is created and waiting for a background worker.
- **running**: Worker is actively processing items in the batch.
- **paused**: Processing is halted by the user or a recoverable error; state is preserved for resumption.
- **succeeded**: All items in the batch have been processed successfully.
- **failed**: The task encountered a non-recoverable error or exceeded retry limits.
- **canceled**: The task was terminated by the user.

### Item Statuses
Each chapter within a batch has its own status [backend/app/schemas/batch_generation.py:13-13](): `queued`, `running`, `succeeded`, `failed`, `canceled`, or `skipped`.

### Implementation Flow
The frontend interacts with this lifecycle through the `useBatchGeneration` hook [frontend/src/pages/writing/useBatchGeneration.ts:25-38](). This hook encapsulates the logic for refreshing task data, handling real-time updates, and executing control actions.

Sources: [backend/app/schemas/batch_generation.py:12-64](), [frontend/src/pages/writing/useBatchGeneration.ts:25-152](), [frontend/src/components/writing/types.ts:85-122]()

## Real-time Updates and Polling

The system ensures the UI reflects the current state of the background worker using a hybrid approach of Server-Sent Events (SSE) and fallback polling.

### useProjectTaskEvents Hook
The `useBatchGeneration` hook utilizes `useProjectTaskEvents` to listen for real-time task transitions [frontend/src/pages/writing/useBatchGeneration.ts:171-186](). 
- **onSnapshot**: Synchronizes the full state of active tasks when the connection is established.
- **onEvent**: Triggers a specific refresh when a `BatchGenerationProjectTaskKind` event is received.

### Fallback Polling
If the SSE connection is lost or unavailable, the hook implements a safety interval to poll the backend every few seconds, ensuring the `BatchGenerationModal` remains accurate even in unstable network conditions [frontend/src/pages/writing/useBatchGeneration.ts:188-192]().

### Request Sequencing
To prevent race conditions during frequent updates, the system uses `createRequestSeqGuard` to ensure only the latest API responses update the React state [frontend/src/pages/writing/useBatchGeneration.ts:60-61]().

Sources: [frontend/src/pages/writing/useBatchGeneration.ts:60-192](), [frontend/src/hooks/useProjectTaskEvents.ts]()

## Task Controls

The `BatchGenerationModal` provides a control interface for the task lifecycle [frontend/src/components/writing/BatchGenerationModal.tsx:82-87]().

| Action | Code Entity | Description |
| :--- | :--- | :--- |
| **Pause** | `pauseBatchGenerationTask` | Requests the worker to stop after the current item finishes. |
| **Resume** | `resumeBatchGenerationTask` | Continues a `paused` task from the first non-succeeded item. |
| **Retry** | `retryFailedBatchGenerationTask` | Resets `failed` items to `queued` and resumes the task. |
| **Skip** | `skipFailedBatchGenerationTask` | Marks a `failed` item as `skipped` to proceed to the next chapter. |
| **Cancel** | `cancelBatchGenerationTask` | Immediately terminates the entire task. |

### Control Logic Diagram
This diagram maps the UI control actions to the underlying service functions and their impact on the `BatchGenerationTask` state.

```mermaid
graph TD
    subgraph "UI Layer (BatchGenerationModal)"
        BTN_PAUSE["Pause Button"]
        BTN_RESUME["Resume Button"]
        BTN_RETRY["Retry Failed Button"]
    end

    subgraph "Service Layer (projectTaskRuntime.ts)"
        FN_PAUSE["pauseBatchGenerationTask()"]
        FN_RESUME["resumeBatchGenerationTask()"]
        FN_RETRY["retryFailedBatchGenerationTask()"]
    end

    subgraph "Backend State (BatchGenerationTaskStatus)"
        ST_RUNNING["running"]
        ST_PAUSED["paused"]
    end

    BTN_PAUSE --> FN_PAUSE
    FN_PAUSE -- "set pause_requested=true" --> ST_RUNNING
    ST_RUNNING -- "Worker yields" --> ST_PAUSED
    
    BTN_RESUME --> FN_RESUME
    FN_RESUME -- "set status=queued" --> ST_PAUSED
    
    BTN_RETRY --> FN_RETRY
    FN_RETRY -- "reset failed items" --> ST_PAUSED
```

Sources: [frontend/src/pages/writing/useBatchGeneration.ts:9-21](), [frontend/src/components/writing/BatchGenerationModal.tsx:110-115](), [backend/app/schemas/batch_generation.py:58-59]()

## Validation and Prerequisites

Before a batch generation task can be initiated, the system validates several prerequisites to prevent runtime failures.

1. **Active Chapter**: The task determines its starting point based on the `activeChapterNumber` [frontend/src/components/writing/BatchGenerationModal.tsx:162-163]().
2. **LLM Preset**: A valid `LLMPreset` must be selected and saved in the project settings [frontend/src/pages/writing/useBatchGeneration.ts:27-27]().
3. **Missing Prerequisites**: The system checks for missing chapter outlines or structural gaps. It uses `extractMissingNumbers` to identify chapters that lack the necessary context for generation [frontend/src/pages/writing/useBatchGeneration.ts:23-23]().

Sources: [frontend/src/pages/writing/useBatchGeneration.ts:23-48](), [frontend/src/components/writing/BatchGenerationModal.tsx:160-167]()

## BatchGenerationModal UI

The `BatchGenerationModal` [frontend/src/components/writing/BatchGenerationModal.tsx:68-89]() serves as the primary interface for configuring and monitoring batch tasks.

### UI Components
- **Progress Bar**: Displays the overall completion percentage based on `completed_count`, `failed_count`, and `total_count` [frontend/src/components/writing/BatchGenerationModal.tsx:102-105]().
- **Item List**: Renders each `BatchGenerationTaskItem` with its current status, attempt count, and any error messages [frontend/src/components/writing/BatchGenerationModal.tsx:61-66]().
- **Runtime SSE Status**: Indicates whether the live update stream is `connected`, `reconnecting`, or using `fallback polling` [frontend/src/components/writing/BatchGenerationModal.tsx:109-109]().
- **Action Logs**: Displays the `ProjectTaskRuntime` timeline, showing detailed checkpoints and worker steps [frontend/src/components/writing/BatchGenerationModal.tsx:106-108]().

### Data Flow Diagram
The following diagram illustrates how data flows from the backend models to the modal UI.

```mermaid
graph LR
    subgraph "Backend Data"
        BGT["BatchGenerationTask (DB)"]
        BGTI["BatchGenerationTaskItem (DB)"]
        PTR["ProjectTaskRuntime (Memory/Redis)"]
    end

    subgraph "Frontend Hook (useBatchGeneration)"
        STATE_TASK["batchTask state"]
        STATE_ITEMS["batchItems state"]
        STATE_RUNTIME["batchRuntime state"]
    end

    subgraph "UI (BatchGenerationModal)"
        UI_PROGRESS["ProgressBar"]
        UI_LIST["Task Item List"]
        UI_LOGS["Timeline/Logs"]
    end

    BGT -- "api/batch-generation" --> STATE_TASK
    BGTI -- "api/batch-generation" --> STATE_ITEMS
    PTR -- "api/task-runtime" --> STATE_RUNTIME

    STATE_TASK --> UI_PROGRESS
    STATE_ITEMS --> UI_LIST
    STATE_RUNTIME --> UI_LOGS
```

Sources: [frontend/src/components/writing/BatchGenerationModal.tsx:91-115](), [frontend/src/pages/writing/useBatchGeneration.ts:51-57](), [backend/app/schemas/batch_generation.py:30-64]()

---

# Page: Generation Pipeline & Post-Processing

# Generation Pipeline & Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py
- backend/app/api/routes/fractal.py
- backend/app/models/generation_run.py
- backend/app/models/user_activity_stat.py
- backend/app/models/user_usage_stat.py
- backend/app/schemas/batch_generation.py
- backend/app/services/prompt_presets.py
- backend/app/services/run_store.py
- frontend/src/components/writing/ContentOptimizeCompareDrawer.tsx
- frontend/src/components/writing/PromptInspectorDrawer.tsx
- frontend/src/components/writing/types.ts
- frontend/src/pages/writing/useApplyGenerationRun.ts
- frontend/src/pages/writing/useBatchGeneration.ts
- frontend/src/pages/writing/useChapterAnalysis.ts

</details>



The generation pipeline is the core engine of Ai-Novel, responsible for transforming project context, user instructions, and memory into creative content. It encompasses a multi-step execution flow including planning, drafting, and iterative refinement, while maintaining a robust audit trail via the `GenerationRun` system.

## 1. Pipeline Execution Flow

The generation process is structured as a sequence of specialized steps, often referred to as the "Generation Pipeline." This pipeline can be triggered for a single chapter or as part of a `BatchGenerationTask` [backend/app/schemas/batch_generation.py:16-27]().

### 1.1 Step Functions
The pipeline utilizes several distinct LLM task modules to refine output quality:

| Step | Function | Purpose |
| :--- | :--- | :--- |
| **Plan** | `plan_chapter` | Generates a detailed structural plan/outline for a specific chapter before drafting [backend/app/services/prompt_presets.py:28-28](). |
| **Generate** | `chapter_generate` | The primary drafting phase that produces the narrative content [backend/app/services/prompt_presets.py:32-32](). |
| **Post-Edit** | `post_edit` | Performs a "first-pass" cleanup, focusing on grammar, flow, and basic consistency [backend/app/services/prompt_presets.py:29-29](). |
| **Content Optimize** | `content_optimize` | A high-level refinement step that enhances prose, style, and thematic depth [backend/app/services/prompt_presets.py:30-30](). |
| **MCP Research** | `memory_context` | Gathers relevant data from various memory modules (World Book, Fractal, etc.) to inject into the prompt [frontend/src/components/writing/types.ts:55-66](). |

### 1.2 Pipeline Logic Diagram
The following diagram illustrates how the frontend `useBatchGeneration` hook and backend services coordinate to execute the pipeline.

**Pipeline State Machine**
```mermaid
graph TD
    subgraph "Frontend (useBatchGeneration.ts)"
        START["Start Batch"] --> REQ["POST /api/batch_gen"]
        REQ --> WATCH["useProjectTaskEvents"]
        WATCH --> POLLING["refreshBatchTask / refreshBatchRuntime"]
    end

    subgraph "Backend Pipeline (generation_pipeline.py)"
        INIT["Initialize Task"] --> PLAN_CHECK{"Plan First?"}
        PLAN_CHECK -- "Yes" --> PLAN["Step: plan_chapter"]
        PLAN_CHECK -- "No" --> GEN["Step: chapter_generate"]
        PLAN --> GEN
        GEN --> PE_CHECK{"Post-Edit?"}
        PE_CHECK -- "Yes" --> PE["Step: post_edit"]
        PE_CHECK -- "No" --> CO_CHECK{"Optimize?"}
        PE --> CO_CHECK
        CO_CHECK -- "Yes" --> CO["Step: content_optimize"]
        CO_CHECK -- "No" --> FINISH["Finalize Chapter"]
        CO --> FINISH
    end

    FINISH --> |"Record Run"| RS["run_store.py"]
```
Sources: [frontend/src/pages/writing/useBatchGeneration.ts:171-186](), [backend/app/services/prompt_presets.py:28-34](), [backend/app/schemas/batch_generation.py:16-27]().

---

## 2. Run Recording & run_store Patterns

Every LLM interaction within the pipeline is recorded as a `GenerationRun`. This provides an immutable audit trail of prompts, parameters, and outputs.

### 2.1 The GenerationRun Model
The `GenerationRun` model stores the complete context of an LLM call, including the system prompt, user prompt, and any errors encountered [backend/app/models/generation_run.py:12-29]().

### 2.2 Independent Session Pattern
The `run_store.py` service implements a critical pattern: **Independent Database Sessions**. LLM calls are long-lived operations. To prevent holding database transactions open for the duration of an API request, `write_generation_run` uses its own `SessionLocal` to persist data immediately upon completion of an LLM step [backend/app/services/run_store.py:42-44]().

### 2.3 User Usage Tracking
Simultaneously with run recording, the system updates `UserUsageStat`. This involves calculating the number of characters generated via `count_generated_chars` and incrementing the user's total calls and character counts [backend/app/services/run_store.py:46-75](). The system handles potential race conditions during these updates with a retry loop and specific integrity error checking [backend/app/services/run_store.py:13-19](), [backend/app/services/run_store.py:78-83]().

**Data Flow: Run Persistence**
```mermaid
sequenceDiagram
    participant P as Generation Pipeline
    participant RS as run_store.py
    participant DB as SQLAlchemy (SessionLocal)
    participant U as user_usage_service.py

    P->>RS: write_generation_run(run_data)
    RS->>DB: Open New Session
    RS->>U: bump_user_generation_usage()
    U->>DB: UPDATE user_usage_stats
    RS->>DB: INSERT INTO generation_runs
    RS->>DB: Commit & Close
    RS-->>P: Return run_id
```
Sources: [backend/app/services/run_store.py:22-87](), [backend/app/models/generation_run.py:12-29](), [backend/app/models/user_usage_stat.py:12-26]().

---

## 3. Post-Processing & Chapter Analysis

Once the raw text is generated, it undergoes post-processing to extract metadata and provide feedback to the user.

### 3.1 Chapter Marker Parsing
Generated text often contains structural markers (e.g., summaries or content sections). The `createChapterMarkerStreamParser` is used to split the raw LLM output into distinct fields like `content_md` and `summary` before applying them to the chapter form [frontend/src/pages/writing/useApplyGenerationRun.ts:70-84]().

### 3.2 Chapter Analysis
The `chapter_analyze` task (utilizing `DEFAULT_CHAPTER_ANALYZE_PRESET_NAME`) evaluates the generated chapter for:
*   **Plot Points**: Key narrative beats [frontend/src/components/writing/types.ts:138-138]().
*   **Foreshadowing**: Open loops and future setup [frontend/src/components/writing/types.ts:137-137]().
*   **Suggestions**: Issues regarding prose, pacing, or logic [frontend/src/components/writing/types.ts:139-139]().

Sources: [backend/app/services/prompt_presets.py:33-33](), [frontend/src/components/writing/types.ts:134-141](), [frontend/src/pages/writing/useApplyGenerationRun.ts:70-81]().

---

## 4. PromptInspector & Precheck Flow

Before a generation begins, the `PromptInspector` (UI component `PromptInspectorDrawer.tsx`) allows users to preview the assembled prompt. This is a critical debugging tool for verifying:
1.  **Context Injection**: Ensuring World Book and Memory entries are correctly included.
2.  **Template Rendering**: Validating Jinja2 templates via `render_template` [backend/app/services/prompt_presets.py:24-24]().
3.  **Token Budgeting**: Checking if the prompt exceeds the model's `max_context_tokens_limit` [backend/app/services/prompt_presets.py:16-16]().

The precheck flow ensures that variables like `target_word_count` and `instruction` are properly mapped to the `GenerateForm` before being sent to the backend [frontend/src/components/writing/types.ts:19-53]().

### Technical Entity Mapping
| Code Entity | System Role |
| :--- | :--- |
| `GenerationRun` [backend/app/models/generation_run.py:12]() | DB model for the audit trail. |
| `BatchGenerationTask` [backend/app/schemas/batch_generation.py:47]() | Schema for long-running batch jobs. |
| `useBatchGeneration` [frontend/src/pages/writing/useBatchGeneration.ts:25]() | Frontend hook managing batch UI and SSE events. |
| `write_generation_run` [backend/app/services/run_store.py:22]() | Core logic for atomic run recording. |
| `PromptPreset` [backend/app/models/prompt_preset.py:20]() | Configuration for specific pipeline steps. |

Sources: [backend/app/services/run_store.py:22-38](), [frontend/src/components/writing/types.ts:19-53](), [backend/app/services/prompt_presets.py:16-24]().

---

# Page: Memory & Knowledge Systems

# Memory & Knowledge Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/prompts.py
- backend/app/services/context_budget_observability.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_fractal_memory_service.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_memory_preview_endpoints.py
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx

</details>



The **Memory & Knowledge Systems** in Ai-Novel provide the Large Language Model (LLM) with persistent, structured, and retrieved context to ensure narrative consistency. These systems bridge the gap between the LLM's limited context window and the massive amount of data in a long-form novel (world settings, plot history, and character relationships).

The core orchestration occurs in `retrieve_memory_context_pack`, which aggregates data from multiple subsystems into a unified context block for the LLM [backend/app/services/memory_retrieval_service.py:27-27]().

### Context Orchestration Architecture

The system uses a "Modular Context" approach where different memory types are enabled, budgeted, and formatted independently before being injected into the prompt.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["User Query / Chapter Plan"]
    end

    subgraph "Code Entity Space (FastAPI Service Layer)"
        RMS["memory_retrieval_service.py<br/>retrieve_memory_context_pack()"]
        WBS["worldbook_service.py"]
        VRS["vector_rag_service.py"]
        GCS["graph_context_service.py"]
        FMS["fractal_memory_service.py"]
    end

    subgraph "Data Storage"
        DB_WB[("WorldBookEntry Table")]
        DB_VEC[("pgvector / Chroma")]
        DB_Graph[("MemoryEntity / Relation")]
        DB_Frac[("FractalMemory Table")]
    end

    Query --> RMS
    RMS --> WBS & VRS & GCS & FMS
    WBS --> DB_WB
    VRS --> DB_VEC
    GCS --> DB_Graph
    FMS --> DB_Frac

    RMS --> FinalContext["Unified Context Pack<br/>(XML-tagged Markdown)"]
```
**Sources:** [backend/app/services/memory_retrieval_service.py:27-40](), [backend/app/services/graph_context_service.py:17-27]()

---

### 5.1 World Book
The World Book handles explicit setting definitions. It supports **Constant** entries (always injected) and **Keyword-triggered** entries (injected only when specific terms appear in the query) [backend/app/models/worldbook_entry.py:1-30](). It supports recursive triggering, where one entry's content can trigger another.

For details, see [World Book](#5.1).

### 5.2 Story Memory & Structured Memory
**Story Memory** stores linear plot summaries and metadata per chapter [backend/app/models/story_memory.py:1-25](). **Structured Memory** decomposes these into atomic entities (Characters, Locations) and their relations (Friendship, Rivalry) [backend/app/models/structured_memory.py:1-35]().

For details, see [Story Memory & Structured Memory](#5.2).

### 5.3 Vector RAG & Knowledge Base
The Vector RAG system provides semantic search across the entire project. It supports multiple backends including `pgvector` and `Chroma` [backend/app/services/vector_rag_service.py:92-98](). It utilizes Hybrid Search (Vector + Full-Text Search) with Reciprocal Rank Fusion (RRF) for high-precision retrieval [backend/app/services/vector_rag_service.py:115-123]().

For details, see [Vector RAG & Knowledge Base](#5.3).

### 5.4 Graph Context & Knowledge Graph
The Graph Context system performs n-hop traversal of entities and relations. It uses alias expansion to find entities even when referred to by nicknames [backend/app/services/graph_context_service.py:96-120](). It is specifically designed to provide the LLM with a "social map" of the current scene.

For details, see [Graph Context & Knowledge Graph](#5.4).

### 5.5 Fractal Memory
Fractal Memory implements a hierarchical compression strategy (Scenes → Arcs → Sagas) to maintain long-term plot awareness [backend/app/services/fractal_memory_service.py:82-90](). It maintains three windows: **Recent** (high detail), **Mid-term** (summarized stages), and **Long-term** (highly compressed index) [backend/app/tests/test_fractal_memory_service.py:32-42]().

For details, see [Fractal Memory](#5.5).

---

### Context Budgeting & Observability
Each memory subsystem is subject to a strict character budget to prevent prompt overflow. The `build_budget_observability` utility tracks how many items were "dropped" and for what reason (e.g., `prompt_char_budget`, `edge_budget`) [backend/app/services/context_budget_observability.py:48-62]().

| System | Primary Limit Entity | Budget Logic |
| :--- | :--- | :--- |
| **World Book** | `char_limit` | Priority-based truncation [backend/app/services/worldbook_service.py]() |
| **Vector RAG** | `vector_final_max_chunks` | RRF Rank + Reranking [backend/app/services/vector_rag_service.py:52-56]() |
| **Graph** | `max_nodes` / `max_edges` | Hop-limited traversal [backend/app/services/graph_context_service.py:200-206]() |
| **Fractal** | `recent_window_chapters` | Sliding window + compression [backend/app/services/fractal_memory_service.py:36-41]() |

### Code Entity Mapping

```mermaid
classDiagram
    class MemoryRetrievalService {
        +retrieve_memory_context_pack()
    }
    class VectorRagService {
        +query_project()
        +rerank_candidates()
    }
    class GraphContextService {
        +query_graph_context()
        +match_entities()
    }
    class FractalMemoryService {
        +rebuild_fractal_memory()
        +get_fractal_context()
    }
    
    MemoryRetrievalService --> VectorRagService : "fetches chunks"
    MemoryRetrievalService --> GraphContextService : "fetches n-hop graph"
    MemoryRetrievalService --> FractalMemoryService : "fetches compressed history"
```
**Sources:** [backend/app/services/memory_retrieval_service.py:15-23](), [backend/app/services/graph_context_service.py:122-151](), [backend/app/services/fractal_memory_service.py:22-29]()

---

# Page: World Book

# World Book

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx
- frontend/src/pages/taskCenter/taskCenterModels.ts
- frontend/src/pages/taskCenter/useTaskCenterPageState.ts
- frontend/src/pages/worldbook/WorldBookPageSections.tsx
- frontend/src/pages/worldbook/useWorldBookFilters.ts
- frontend/src/pages/worldbook/useWorldBookPageState.ts
- frontend/src/pages/worldbook/useWorldBookPagination.ts
- frontend/src/pages/worldbook/worldbookCopy.test.ts
- frontend/src/pages/worldbook/worldbookCopy.ts
- frontend/src/pages/worldbook/worldbookModels.tsx

</details>



The **World Book** is a central knowledge repository that stores project-specific lore, character details, and world-building rules. It provides context to the LLM during the writing process by injecting relevant entries based on keyword triggers or constant inclusion.

## System Overview

The World Book system manages `WorldBookEntry` entities. These entries are retrieved during the generation pipeline to ensure consistency in names, settings, and plot logic. The system supports advanced matching techniques, including Pinyin for Chinese character support and recursive triggering to pull in related lore.

### Data Flow: Entry Retrieval
The following diagram illustrates how entries move from the database to the LLM context.

**World Book Retrieval Flow**
```mermaid
graph TD
    subgraph "Request Context"
        A["Query Text (Chapter/Outline)"] --> B["worldbookApi.previewWorldBookTrigger"]
    end

    subgraph "Backend Logic (worldbook_service.py)"
        B --> C{"Trigger Type"}
        C -- "constant=true" --> D["Always Included"]
        C -- "keyword match" --> E["Keyword/Alias Matching"]
        E --> F["Recursive Check"]
        F -- "New Keywords Found" --> E
        D --> G["Context Assembly"]
        E --> G
    end

    subgraph "LLM Integration"
        G --> H["Prompt Assembly (injection_order)"]
        H --> I["LLM Context Window"]
    end
```
Sources: [frontend/src/services/worldbookApi.ts:19-21](), [frontend/src/pages/worldbook/useWorldBookPageState.ts:112-119](), [frontend/src/pages/worldbook/worldbookModels.tsx:120-132]()

## World Book Entry Configuration

Each `WorldBookEntry` contains metadata that dictates how and when it is injected into the prompt.

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | `string` | The primary identifier of the entry. |
| `keywords` | `string[]` | List of triggers. Supports Pinyin and alias matching. |
| `content_md` | `string` | The actual lore text provided to the LLM. |
| `constant` | `boolean` | If true, the entry is always included regardless of keywords. |
| `priority` | `enum` | Controls injection order: `must`, `important`, `optional`, `drop_first`. |
| `exclude_recursion` | `boolean` | If true, this entry's content won't trigger other entries. |
| `prevent_recursion` | `boolean` | If true, this entry cannot be triggered by others. |

Sources: [frontend/src/pages/worldbook/worldbookModels.tsx:8-18](), [frontend/src/pages/worldbook/worldbookCopy.ts:42-47]()

## Matching and Recursive Triggering

The system employs a multi-stage matching process to find relevant entries:

1.  **Direct Matching**: Checks if keywords appear in the input text.
2.  **Pinyin/Alias Matching**: Uses `containsPinyinMatch` to handle Chinese character variations and `tokenizeSearch` for fuzzy matching [frontend/src/pages/worldbook/worldbookModels.tsx:160-169]().
3.  **Recursive Triggering**: Once an entry is selected, its `content_md` is scanned for keywords belonging to *other* entries. This allows a "Character" entry to automatically pull in a "Location" entry mentioned in their bio.
4.  **Character Limits**: Entries are truncated or omitted based on the `char_limit` to prevent context window overflow [frontend/src/pages/worldbook/worldbookModels.tsx:134-136]().

Sources: [frontend/src/pages/worldbook/worldbookModels.tsx:153-173](), [frontend/src/pages/worldbook/useWorldBookFilters.ts:143-160]()

## Auto-Update Tasks

The World Book can be automatically updated based on finalized chapters. When a chapter is marked as "done," a background task is triggered via `triggerWorldBookAutoUpdate` [frontend/src/pages/worldbook/useWorldBookPageState.ts:121-138]().

*   **Extraction**: The system uses LLMs to extract new entities or updates to existing ones from the new text.
*   **Task Monitoring**: Updates are tracked as `ProjectTask` entities. Users can monitor progress, retry failed extractions, or view the specific `run_id` associated with an update in the **Task Center** [frontend/src/pages/worldbook/WorldBookPageSections.tsx:106-149]().

Sources: [frontend/src/pages/worldbook/useWorldBookPageState.ts:81-86](), [frontend/src/pages/worldbook/WorldBookPageSections.tsx:156-192]()

## UI Implementation: WorldBookPage

The `WorldBookPage` provides a comprehensive interface for managing entries, featuring filtering, pagination, and bulk operations.

### Filtering and Sorting
The `useWorldBookFilters` hook manages search state, persisting preferences to `localStorage` using `worldBookFilterStorageKey` [frontend/src/pages/worldbook/useWorldBookFilters.ts:79-92]().
*   **Search**: Supports title and keyword filtering with Pinyin highlighting [frontend/src/pages/worldbook/worldbookModels.tsx:43-86]().
*   **Sorting**: Entries can be sorted by `updated_at`, `priority`, or `enabled` status [frontend/src/pages/worldbook/worldbookModels.tsx:186-194]().

### Pagination
To maintain performance with thousands of entries, the UI uses `useWorldBookPagination`.
*   **Threshold**: Virtualization/Pagination kicks in after `WORLD_BOOK_ENTRY_RENDER_THRESHOLD` (150 entries) [frontend/src/pages/worldbook/worldbookModels.tsx:31]().
*   **Page Size**: Defaulted to 100 entries per page [frontend/src/pages/worldbook/worldbookModels.tsx:32]().

### Bulk Operations and Import/Export
*   **Bulk Actions**: Supports `bulkUpdateWorldBookEntries` and `bulkDeleteWorldBookEntries` [frontend/src/pages/worldbook/useWorldBookPageState.ts:10-11]().
*   **Import**: Features a `dry_run` mode to preview changes before applying them. Modes include `merge` (update existing) and `overwrite` (clear and replace) [frontend/src/pages/worldbook/worldbookCopy.ts:75-78]().
*   **Export**: Generates a JSON bundle of all entries via `exportAllWorldBookEntries` [frontend/src/pages/worldbook/useWorldBookPageState.ts:167-183]().

**Component Hierarchy**
```mermaid
graph TD
    subgraph "WorldBookPage (React)"
        WBP["WorldBookPage.tsx"] --> AB["WorldBookPageActionsBar"]
        WBP --> AUS["WorldBookAutoUpdateSection"]
        WBP --> ES["WorldBookEntriesSection"]
        WBP --> PP["WorldBookPreviewPanel"]
        WBP --> ID["WorldBookImportDrawer"]
        WBP --> ED["WorldBookEditorDrawer"]
    end

    subgraph "State & Services"
        WBP -- "useWorldBookPageState" --> WBPS["State Logic"]
        WBPS -- "apiClient" --> WBA["worldbookApi.ts"]
        WBPS -- "Filtering" --> UBF["useWorldBookFilters"]
        WBPS -- "Pagination" --> UBP["useWorldBookPagination"]
    end
```
Sources: [frontend/src/pages/WorldBookPage.tsx:11-30](), [frontend/src/pages/worldbook/WorldBookPageSections.tsx:64-94](), [frontend/src/pages/worldbook/useWorldBookPageState.ts:71-120]()

---

# Page: Story Memory & Structured Memory

# Story Memory & Structured Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/versions/6a97ad76d9c1_add_llm_task_presets.py
- backend/alembic/versions/a4f9e5c7d2b1_add_llm_profile_template_fields.py
- backend/app/api/router.py
- backend/app/api/routes/chapter_analysis.py
- backend/app/api/routes/memory.py
- backend/app/services/plot_analysis_service.py
- backend/tests/test_chapter_trigger_auto_updates_endpoint.py
- frontend/src/pages/StructuredMemoryPage.tsx
- frontend/src/pages/prompts/models.ts
- frontend/src/pages/settings/models.ts
- frontend/src/pages/structuredMemory/CharacterRelationsView.tsx
- frontend/src/pages/taskCenter/StatusBadge.tsx
- frontend/src/pages/taskCenter/helpers.ts

</details>



The memory system in Ai-Novel is designed to maintain long-term narrative consistency and track complex character relationships. It is divided into two primary layers: **Story Memory** (unstructured/semi-structured narrative beats) and **Structured Memory** (formal graph-like entities and relations). These systems work in tandem through a **Propose-Review-Apply** cycle to ensure that the LLM's understanding of the story remains synchronized with the generated content.

## 1. Story Memory Model

`StoryMemory` represents narrative-focused data points extracted from chapters. Unlike the World Book, which contains static facts, Story Memory is dynamic and tied to the story's timeline.

### Key Components
*   **Chapter Summaries:** High-level narrative overviews [backend/app/models/story_memory.py:23]().
*   **Plot Points:** Specific "beats" or events that occur within a chapter [backend/app/services/plot_analysis_service.py:44]().
*   **Foreshadowing:** "Open loops" that are tracked until they are resolved in later chapters [backend/app/services/plot_analysis_service.py:63]().
*   **Character States:** Tracking a character's psychological or physical status before and after a chapter [backend/app/services/plot_analysis_service.py:65]().

### Data Structure
The `StoryMemory` model includes fields for `importance_score` and `story_timeline` to help the retrieval system prioritize context [backend/app/api/routes/memory.py:171-185]().

**Sources:** [backend/app/models/story_memory.py](), [backend/app/services/plot_analysis_service.py](), [backend/app/api/routes/memory.py]()

---

## 2. Structured Memory Entities

Structured Memory provides a formal schema for the story's world, enabling graph-based retrieval and complex relationship tracking.

### Entity Types
| Model | Description | Key Fields |
| :--- | :--- | :--- |
| `MemoryEntity` | Core objects (Characters, Locations, Items). | `entity_type`, `name`, `summary_md` |
| `MemoryRelation` | Directed links between entities. | `from_entity_id`, `to_entity_id`, `relation_type` |
| `MemoryEvent` | Specific occurrences tied to chapters. | `chapter_id`, `event_type`, `content_md` |
| `MemoryForeshadow` | Tracked narrative promises. | `resolved`, `resolved_at_chapter_id` |
| `MemoryEvidence` | Citations linking memory to text. | `source_type`, `source_id`, `quote_md` |

### Character Relations
The system emphasizes character dynamics using `RECOMMENDED_RELATION_TYPES` such as `ally`, `enemy`, `mentor`, and `betrayed` [frontend/src/pages/structuredMemory/CharacterRelationsView.tsx:50-64]().

**Sources:** [backend/app/models/structured_memory.py:22-29](), [frontend/src/pages/StructuredMemoryPage.tsx:19-66](), [frontend/src/pages/structuredMemory/CharacterRelationsView.tsx]()

---

## 3. The Memory Update Cycle

Memory updates follow a rigorous lifecycle to prevent "hallucinated" facts from corrupting the story's knowledge base.

### Propose-Review-Apply Flow
1.  **Propose:** The LLM analyzes a chapter and generates a `MemoryChangeSet` containing proposed operations (`ops`) [backend/app/api/routes/memory.py:37-46]().
2.  **Review:** Users view the change set in the UI. Change sets can have statuses like `proposed`, `applied`, or `failed` [frontend/src/pages/taskCenter/StatusBadge.tsx:8-14]().
3.  **Apply:** Validated changes are written to the database via `apply_memory_change_set` [backend/app/services/memory_update_service.py:38]().
4.  **Rollback:** If an update is incorrect, `rollback_memory_change_set` reverts the state [backend/app/services/memory_update_service.py:45]().

### Memory Space Mapping
The following diagram bridges the LLM's natural language analysis to the code-level structured entities.

**Diagram: Analysis to Structured Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["Chapter Analysis JSON"] -- "contains" --> B["plot_points"]
        A -- "contains" --> C["character_states"]
        A -- "contains" --> D["foreshadows"]
    end

    subgraph "Code Entity Space (Backend Models)"
        B1["MemoryEvent (id, event_type='plot_point')"]
        C1["MemoryRelation (id, relation_type)"]
        D1["MemoryForeshadow (id, resolved=0)"]
        E1["MemoryEvidence (quote_md)"]
    end

    B -->|propose_chapter_memory_change_set| B1
    C -->|propose_chapter_memory_change_set| C1
    D -->|propose_chapter_memory_change_set| D1
    A -.->|Cites Text| E1
```
**Sources:** [backend/app/services/plot_analysis_service.py:50-67](), [backend/app/api/routes/chapter_analysis.py:21](), [backend/app/models/structured_memory.py]()

---

## 4. Implementation & Data Flow

### The Update Trigger
Auto-updates are typically triggered after a chapter is marked as `done` [backend/app/api/routes/memory.py:80-94](). The `analyze_chapter` endpoint can optionally trigger an `auto_propose_memory_update` [backend/app/api/routes/chapter_analysis.py:76-78]().

### LLM Task Configuration
Memory updates use specific `task_key` identifiers to resolve the correct LLM prompt and parameters:
*   `chapter_analyze`: General plot extraction [backend/app/api/routes/chapter_analysis.py:100]().
*   `memory_update`: Specifically for structured memory proposals [backend/app/api/routes/chapter_analysis.py:140]().

**Diagram: Memory Update Data Flow**
```mermaid
sequenceDiagram
    participant UI as "StructuredMemoryPage.tsx"
    participant API as "memory.py / chapter_analysis.py"
    participant SVC as "memory_update_service.py"
    participant DB as "SQLAlchemy (MemoryChangeSet)"

    UI->>API: POST /chapters/{id}/memory/propose
    API->>SVC: propose_chapter_memory_change_set()
    SVC->>DB: Create MemoryChangeSet (status='proposed')
    DB-->>UI: Return change_set_id
    Note over UI, DB: User reviews changes in Drawer
    UI->>API: POST /api/memory_change_sets/{id}/apply
    API->>SVC: apply_memory_change_set()
    SVC->>DB: Update Entities/Relations & Set status='applied'
```

**Sources:** [backend/app/api/routes/chapter_analysis.py:58-170](), [frontend/src/pages/StructuredMemoryPage.tsx:156-203](), [backend/app/services/memory_update_service.py]()

### Validation and Schema
The system enforces `ANALYSIS_SCHEMA_V1` to ensure LLM outputs are compatible with the database models. This includes checking for required fields in `hooks`, `plot_points`, and `character_states` [backend/app/services/plot_analysis_service.py:50-67]().

**Sources:** [backend/app/services/plot_analysis_service.py:119-184]()

---

# Page: Vector RAG & Knowledge Base

# Vector RAG & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/app/services/context_budget_observability.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_memory_preview_endpoints.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts
- frontend/src/pages/prompts/PromptsVectorRagSection.tsx
- frontend/src/pages/prompts/llmApiError.test.ts
- frontend/src/pages/prompts/llmApiError.ts
- frontend/src/pages/prompts/promptsCopy.test.ts
- frontend/src/pages/prompts/promptsCopy.ts
- frontend/src/pages/prompts/usePromptsPageState.ts
- frontend/src/pages/settings/SettingsCoreSections.tsx
- frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx
- frontend/src/pages/settings/SettingsVectorRagSection.tsx

</details>



The Vector RAG (Retrieval-Augmented Generation) and Knowledge Base system provides the application with a scalable mechanism to store and retrieve unstructured information from external documents and large-scale project data. It leverages semantic search to augment LLM prompts with relevant context that exceeds the immediate story memory or world book limits.

## Vector Backend Strategy

The system supports a flexible vector backend strategy, primarily relying on `pgvector` (via PostgreSQL) or `Chroma` for vector storage and similarity search.

### Hybrid Search and RRF
To improve retrieval precision, the system implements hybrid search by combining semantic vector results with traditional keyword-based search.
- **RRF (Reciprocal Rank Fusion):** Used to merge results from different search algorithms into a single ranked list.
- **Hybrid Alpha:** A configurable parameter (`vector_rerank_effective_hybrid_alpha`) determines the weight between vector search and keyword search [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:122-123]().

### Embedding and Reranking
- **Embedding Providers:** Supports multiple providers including OpenAI, Anthropic, Gemini, and OpenAI-compatible services [frontend/src/components/prompts/LlmPresetPanel.tsx:138-145]().
- **Reranking Methods:** After initial retrieval, results can be refined using a reranking model (e.g., Cohere or BGE) to ensure the most contextually relevant chunks are prioritized for the LLM prompt [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:118-126]().

## Ingest & Rebuild Lifecycle

The ingestion process transforms raw documents into searchable vector entities. This is handled through a multi-stage pipeline.

### Document Ingest Pipeline
1. **Upload:** Files are uploaded and tracked via the `ImportDocument` model [frontend/src/pages/importState.ts:1-15]().
2. **Chunking:** Documents are split into smaller segments for embedding [frontend/src/pages/ImportPage.tsx:19-24]().
3. **Vector Ingest:** Chunks are sent to the `vector_rag_service` to generate embeddings and store them in the configured vector database [frontend/src/pages/ImportPage.tsx:14-14]().
4. **Proposal Generation:** During ingest, the system can automatically generate "proposals" for World Book entries or Story Memory records based on the document content [frontend/src/pages/ImportPage.tsx:15-16]().

### Lifecycle States
Documents progress through a state machine: `queued` → `running` → `done` or `failed` [frontend/src/pages/importState.ts:23-32](). Users can monitor progress and apply generated proposals only after the status is `done` [frontend/src/pages/importState.ts:78-87]().

**Sources:** [frontend/src/pages/ImportPage.tsx:1-50](), [frontend/src/pages/importState.ts:1-88](), [backend/app/api/routes/tables.py:1-50]().

## Knowledge Base Management

Knowledge bases are project-specific repositories of vectorized information.

### RagPage UI & Dry-Run Testing
The system provides a dedicated interface for configuring and testing the RAG pipeline:
- **Embedding Dry-Run:** Validates that the embedding provider, model, and API key are functioning correctly by attempting to vectorize a test string [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:143-147]().
- **Rerank Dry-Run:** Tests the reranking logic and connectivity [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:148-162]().
- **Error Handling:** Detailed error reporting includes `request_id` tracking and upstream status codes to facilitate debugging [frontend/src/pages/prompts/llmApiError.ts:3-38]().

### Configuration Logic
The `PromptsVectorRagSection` component manages settings such as `top_k` (number of chunks to retrieve), search timeouts, and hybrid search weights [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:21-38]().

**Sources:** [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:55-160](), [frontend/src/pages/prompts/usePromptsPageState.ts:114-144](), [frontend/src/pages/prompts/llmApiError.ts:39-54]().

## Data Flow Diagrams

### Ingestion Data Flow
The following diagram traces a document from upload to its storage in the vector database and the generation of knowledge base proposals.

Title: Document Ingestion and Vectorization Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Document (PDF/TXT)"] --> B["ImportPage UI"]
    end

    subgraph "Code Entity Space"
        B --> C["apiJson('/api/projects/:id/imports')"]
        C --> D["ImportDocument Model"]
        D --> E["vector_rag_service.ingest"]
        E --> F["Embedding Provider (LLM)"]
        F --> G["Vector DB (pgvector/Chroma)"]
        
        E --> H["WorldBook Proposal Gen"]
        E --> I["StoryMemory Proposal Gen"]
        H --> J["WorldBookEntry"]
        I --> K["StoryMemory"]
    end
    
    D -.->|"status: running/done"| B
```
**Sources:** [frontend/src/pages/ImportPage.tsx:161-180](), [frontend/src/pages/importState.ts:1-15](), [frontend/src/pages/ImportPage.tsx:11-17]().

### Retrieval and Reranking Flow
This diagram illustrates how a query is processed to retrieve relevant context during AI generation.

Title: RAG Retrieval and Reranking Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["User Prompt / Context"]
    end

    subgraph "Code Entity Space"
        Query --> Search["memory_retrieval_service.search"]
        Search --> VecSearch["Vector Similarity Search"]
        Search --> KwSearch["Keyword Search"]
        
        VecSearch --> RRF["RRF (Reciprocal Rank Fusion)"]
        KwSearch --> RRF
        
        RRF --> Rerank["vector_rerank_effective_method"]
        Rerank --> TopK["vector_rerank_effective_top_k"]
        TopK --> FinalContext["Augmented Prompt"]
    end
```
**Sources:** [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:118-126](), [frontend/src/pages/prompts/usePromptsPageState.ts:114-123]().

## Key Components and Functions

| Component/Function | File Path | Role |
|:---|:---|:---|
| `PromptsVectorRagSection` | [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:55]() | UI for configuring Vector RAG, including dry-run controls. |
| `ImportPage` | [frontend/src/pages/ImportPage.tsx:49]() | Manages the document upload and ingestion lifecycle. |
| `mergeImportDocuments` | [frontend/src/pages/importState.ts:50]() | Logic for reconciling local state with server-side document status. |
| `deriveLlmModuleAccessState` | [frontend/src/components/prompts/llmConnectionState.ts:45]() | Determines if a profile is ready for RAG operations (Key/Provider validation). |
| `formatLlmTestApiError` | [frontend/src/pages/prompts/llmApiError.ts:3]() | Normalizes errors from embedding/reranking providers for the UI. |

**Sources:** [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:55-91](), [frontend/src/pages/ImportPage.tsx:49-83](), [frontend/src/pages/importState.ts:50-76](), [frontend/src/components/prompts/llmConnectionState.ts:45-90]().

---

# Page: Graph Context & Knowledge Graph

# Graph Context & Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/context_budget_observability.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_graph_auto_update_task_error_details.py
- backend/tests/test_graph_auto_update_trigger_endpoint.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_memory_preview_endpoints.py

</details>



The Knowledge Graph system provides a structured, multi-hop memory retrieval mechanism that complements Vector RAG by maintaining explicit relationships between entities (characters, locations, items). It utilizes a graph-based data model to navigate complex story webs, enabling the LLM to understand indirect connections that might be missed by purely semantic search.

## Data Model & Schema

The graph is built upon the **Structured Memory** layer, consisting of entities, relations, and evidence. These models are defined in `app.models.structured_memory`.

| Model | Code Entity | Description |
| :--- | :--- | :--- |
| **MemoryEntity** | `MemoryEntity` [backend/app/models/structured_memory.py:15-32]() | Nodes in the graph. Stores `entity_type`, `name`, and `attributes_json` (aliases, traits). |
| **MemoryRelation** | `MemoryRelation` [backend/app/models/structured_memory.py:48-68]() | Edges in the graph. Connects two entities with a `relation_type` and `description_md`. |
| **MemoryEvidence** | `MemoryEvidence` [backend/app/models/structured_memory.py:71-87]() | Provenance. Links entities or relations to specific `chapter_id` or `source_id`. |

### Alias Expansion
To improve retrieval recall, the system extracts aliases from the `attributes_json` of a `MemoryEntity`. This allows the graph to be queried using nicknames or titles that are not the primary entity name [backend/app/services/graph_context_service.py:96-119]().

## Retrieval Pipeline

The graph retrieval process is triggered during prompt assembly to provide context for generation tasks. It follows an n-hop expansion strategy starting from entities identified in the query text.

### Implementation Flow: `query_graph_context`
The core logic resides in `query_graph_context` [backend/app/services/graph_context_service.py:236-403]().

1.  **Phrase Extraction**: The `query_text` is tokenized into n-grams (up to 4-grams) to identify potential entity names [backend/app/services/graph_context_service.py:158-197]().
2.  **Entity Matching**: Matches extracted phrases against `MemoryEntity` names and aliases using SQL `LIKE` patterns and in-memory scoring [backend/app/services/graph_context_service.py:122-151]().
3.  **N-Hop Expansion**:
    *   **Hop 0**: Initial matched entities.
    *   **Hop 1+**: Queries `MemoryRelation` to find all entities connected to the current set.
    *   The expansion is governed by `graph_max_hop` (default 1, max 2) [backend/app/services/graph_context_service.py:201-205]().
4.  **Budgeting & Truncation**: Nodes and edges are added until `graph_max_nodes` or `graph_max_edges` are reached. If the resulting Markdown exceeds `graph_prompt_char_limit`, the text is truncated with a marker [backend/app/services/graph_context_service.py:20-27]().

### Graph to Code Mapping
The following diagram illustrates how natural language concepts map to the graph implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Alice meets Bob's father'"]
        EntityName["'Alice'"]
        Relation["'Father of'"]
    end

    subgraph "Code Entity Space (backend/app/models/)"
        UserQuery -->|Extract Phrases| EP["_extract_query_phrases()"]
        EP -->|Query| ME["MemoryEntity (name='Alice')"]
        ME -->|Hop 1| MR["MemoryRelation (relation_type='father_of')"]
        MR -->|Target| ME2["MemoryEntity (name='Charlie')"]
    end

    subgraph "Prompt Assembly"
        ME2 -->|Format| GC["<GraphContext> block"]
    end
    
    Sources["Sources: [backend/app/services/graph_context_service.py:158-197](), [backend/app/models/structured_memory.py:15-68]()"]
```

## Graph Auto-Update Tasks

The knowledge graph is updated via background tasks that analyze chapter content to propose new entities and relations.

*   **Task Kind**: `graph_auto_update` [backend/tests/test_graph_auto_update_trigger_endpoint.py:125-125]().
*   **Trigger**: Triggered via the `/api/projects/{project_id}/graph/auto_update` endpoint [backend/app/api/routes/graph.py]().
*   **Workflow**:
    1.  The system identifies a chapter that needs analysis.
    2.  An LLM call is made to extract structured data (entities, relations) from the chapter text.
    3.  The results are returned as a change set (proposals).
    4.  If the LLM call fails or the schema is invalid, the task records detailed error information, including "how to fix" suggestions [backend/tests/test_graph_auto_update_task_error_details.py:47-75]().

## Budget Observability

The graph system provides detailed observability into why certain data was excluded from the LLM context. This is handled by the `build_budget_observability` utility [backend/app/services/context_budget_observability.py:48-63]().

### Dropped Reason Codes
| Reason | Explanation |
| :--- | :--- |
| `node_budget` | New node would exceed `max_nodes`. [backend/app/services/graph_context_service.py:25-25]() |
| `edge_budget` | Relation count exceeds `max_edges`. [backend/app/services/graph_context_service.py:24-24]() |
| `prompt_char_budget` | Formatted Markdown exceeds character limit. [backend/app/services/graph_context_service.py:26-26]() |

## Graph Integration in Memory Pack

The `MemoryContextPack` aggregates the graph context alongside other memory systems (Vector RAG, World Book) before sending it to the LLM [backend/app/services/memory_retrieval_service.py:17-17]().

```mermaid
sequenceDiagram
    participant MR as MemoryRetrievalService
    participant GS as GraphContextService
    participant DB as SQLAlchemy (Postgres/SQLite)

    MR->>GS: query_graph_context(project_id, query_text)
    GS->>DB: SELECT MemoryEntity (Alias Match)
    DB-->>GS: Seed Entities
    loop N-Hops
        GS->>DB: SELECT MemoryRelation (Connected Nodes)
        DB-->>GS: Related Entities
    end
    GS->>GS: _build_prompt_block() (Apply Limits)
    GS-->>MR: GraphContext Markdown Block
    
    Sources["Sources: [backend/app/services/graph_context_service.py:236-403](), [backend/app/services/memory_retrieval_service.py:17-17]()"]
```

## UI: GraphPage

The **GraphPage** (accessible via `/graph`) provides a visual representation of the project's knowledge graph.

*   **Visualization**: Uses a force-directed graph to display entities as nodes and relations as edges.
*   **Interaction**: Users can filter by entity type, search for specific nodes, and view the "Evidence" (source chapters) for any relation.
*   **Manual Edits**: While auto-update tasks populate the graph, the UI allows for manual correction of relations and entity attributes to ensure narrative consistency.

Sources:
- `backend/app/models/structured_memory.py`
- `backend/app/services/graph_context_service.py`
- `backend/app/services/memory_retrieval_service.py`
- `backend/app/services/context_budget_observability.py`
- `backend/tests/test_graph_context_prompt_block_limits.py`
- `backend/tests/test_graph_auto_update_task_error_details.py`

---

# Page: Fractal Memory

# Fractal Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/fractal.py
- backend/app/api/routes/prompts.py
- backend/app/schemas/batch_generation.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/prompt_presets.py
- backend/tests/test_fractal_memory_service.py
- frontend/src/components/writing/ContentOptimizeCompareDrawer.tsx
- frontend/src/components/writing/PromptInspectorDrawer.tsx
- frontend/src/components/writing/types.ts
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx
- frontend/src/pages/writing/useBatchGeneration.ts

</details>



Fractal Memory is a hierarchical context compression system designed to maintain long-range story coherence without exceeding LLM token limits. It organizes narrative data into a nested structure (Scenes → Arcs → Sagas) and provides multi-layered retrieval based on temporal distance and keyword relevance.

## Core Concepts

The system operates on the principle of "fractal" expansion and contraction:
*   **Recent Window:** High-fidelity detail for the most recent chapters.
*   **Mid-term Window:** Summarized "stages" or arcs of the story.
*   **Long-term Window:** Highly compressed global summaries (Sagas) with keyword-indexed retrieval for specific historical segments.

### Hierarchy Definitions
| Level | Source | Aggregation Logic |
| :--- | :--- | :--- |
| **Scene** | `Chapter` | Direct representation of a single chapter's summary or content [backend/app/services/fractal_memory_service.py:59-72](). |
| **Arc** | `scenes` | Groups of scenes defined by `scene_window` [backend/app/services/fractal_memory_service.py:83-84](). |
| **Saga** | `arcs` | Groups of arcs defined by `arc_window` [backend/app/services/fractal_memory_service.py:84-85](). |

---

## Technical Architecture

The Fractal Memory lifecycle involves a deterministic computation phase and an optional LLM-driven enhancement phase.

### Data Flow: Rebuild and Retrieval
This diagram illustrates the transition from raw database entities to the structured prompt blocks used during generation.

**Fractal Memory Generation Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space (SQLAlchemy Models)"
        DB_CH["Chapter"]
        DB_SM["StoryMemory"]
        DB_FM["FractalMemory"]
    end

    subgraph "Natural Language Space (Context Windows)"
        RW["Recent Window (High Frequency)"]
        MT["Mid-term Stages"]
        LT["Long-term Sagas/Index"]
    end

    subgraph "Service Layer (fractal_memory_service.py)"
        REBUILD["rebuild_fractal_memory()"]
        COMPUTE["compute_fractal()"]
        ENRICH["enrich_fractal_context_for_query()"]
    end

    DB_CH -->|Load Done Chapters| REBUILD
    DB_SM -->|Load Summaries| REBUILD
    REBUILD --> COMPUTE
    COMPUTE -->|Deterministic Grouping| DB_FM
    
    DB_FM --> ENRICH
    ENRICH --> RW
    ENRICH --> MT
    ENRICH --> LT
    
    RW & MT & LT -->|Jinja2 Rendering| PB["PromptBlock (fractal_memory)"]
```
Sources: [backend/app/services/fractal_memory_service.py:27-28](), [backend/app/services/fractal_memory_service.py:154-197](), [backend/app/models/fractal_memory.py:1-20]()

---

## Rebuild Modes

The system supports two distinct modes for refreshing the fractal structure, accessible via the `FractalPage` UI or API [backend/app/api/routes/fractal.py:21-24]().

### 1. Deterministic Mode
This mode uses local algorithmic logic to group chapters and extract keywords.
*   **Logic:** Uses `Counter` to rank tokens and `_chunks` to group chapters into arcs/sagas [backend/app/services/fractal_memory_service.py:7-13]().
*   **Keyword Extraction:** Extracts the top $N$ keywords (defined by `long_index_terms`) from chapter summaries [backend/app/services/fractal_memory_service.py:102-113]().
*   **Function:** `rebuild_fractal_memory` [backend/app/services/fractal_memory_service.py:557-610]().

### 2. LLM-v2 Rebuild Mode
A more advanced mode that utilizes an LLM to synthesize summaries for the compressed layers.
*   **Resource:** Uses the `fractal_v2_v1` prompt resource [backend/app/services/fractal_memory_service.py:33-34]().
*   **Workflow:** The LLM analyzes clusters of chapters to write cohesive "Arc Summaries" rather than just concatenating individual chapter summaries.
*   **Function:** `rebuild_fractal_memory_v2` [backend/app/services/fractal_memory_service.py:613-740]().

---

## Memory Retrieval & Windows

When a query is made (e.g., generating a new chapter), the system retrieves context through `get_fractal_context` [backend/app/services/fractal_memory_service.py:743-800]().

### Context Budgeting
The system enforces strict character limits to prevent context overflow.

| Window | Logic | Config Key |
| :--- | :--- | :--- |
| **Recent** | Last $N$ chapters | `recent_window_chapters` |
| **Mid-term** | Stages covering middle history | `mid_window_chapters` |
| **Long-term** | Global saga summaries | `long_window_chapters` |
| **Retrieval** | Keyword-based hits from history | `long_retrieval_hits` |

**Budget Observability**
The system tracks "dropped" content through `_fractal_dropped_reason_explain`, providing reasons such as `prompt_char_budget` or `long_retrieval_budget` [backend/app/services/fractal_memory_service.py:36-41]().

---

## Implementation Details

### Race Condition Handling
To prevent multiple simultaneous rebuilds from corrupting the state, the system utilizes SQLAlchemy's `IntegrityError` handling during the `upsert` phase. It attempts to create a new `FractalMemory` record and falls back to updating the existing one if a unique constraint (usually `project_id`) is triggered [backend/app/services/fractal_memory_service.py:596-607]().

### Keyword-Based Long-term Retrieval
For the long-term window, the system performs a "hit" analysis:
1.  Extracts tokens from the current query/instruction [backend/app/services/fractal_memory_service.py:102-113]().
2.  Matches these tokens against the `retrievable_index` stored in the `FractalMemory` model [backend/app/services/fractal_memory_service.py:780-795]().
3.  Includes the summaries of the top $N$ matching historical segments in the final prompt [backend/app/services/fractal_memory_service.py:185-195]().

**System Component Interaction**
```mermaid
sequenceDiagram
    participant UI as FractalPage (Frontend)
    participant API as fractal.py (FastAPI)
    participant SVC as fractal_memory_service.py
    participant DB as SQLite/Postgres

    UI->>API: POST /rebuild (mode="deterministic")
    API->>SVC: rebuild_fractal_memory(project_id)
    SVC->>DB: SELECT Chapters WHERE status="done"
    SVC->>SVC: compute_fractal(chapters)
    SVC->>DB: INSERT/UPDATE FractalMemory
    SVC-->>UI: 200 OK (FractalContext)
```
Sources: [backend/app/api/routes/fractal.py:38-45](), [backend/app/services/fractal_memory_service.py:557-560](), [backend/tests/test_fractal_memory_service.py:184-185]()

---

## Configuration: FractalConfig

The `FractalConfig` dataclass governs the behavior of the compression algorithm [backend/app/services/fractal_memory_service.py:82-91]():

*   `scene_window`: Number of chapters per Arc.
*   `arc_window`: Number of Arcs per Saga.
*   `char_limit`: Total character budget for the fractal prompt block.
*   `long_index_terms`: Number of keywords to extract per historical segment.
*   `long_retrieval_hits`: Maximum number of historical segments to inject based on keyword matches.

Sources: [backend/app/services/fractal_memory_service.py:81-91](), [backend/tests/test_fractal_memory_service.py:32-42]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/components/atelier/GhostwriterIndicator.tsx
- frontend/src/components/atelier/MarkdownEditor.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/appShellNavConfig.test.tsx
- frontend/src/components/layout/appShellNavConfig.tsx
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/index.css
- frontend/src/lib/lazyImportRetry.ts
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/LoginPage.tsx
- frontend/src/pages/RegisterPage.tsx
- frontend/src/pages/RouteErrorPage.tsx

</details>



The **ainovel** frontend is a modern React Single Page Application (SPA) designed for complex creative writing workflows. It emphasizes a "Paper-Ink" aesthetic, robust state management for long-form content, and a resilient routing system capable of handling background AI generation tasks.

## System Overview

The frontend communicates with the FastAPI backend via a RESTful API and Server-Sent Events (SSE) for real-time updates. The architecture is organized into several layers:

*   **Routing & Layout**: Managed by `react-router-dom`, featuring nested layouts and navigation guards.
*   **Provider Hierarchy**: A deep tree of React Contexts managing authentication, project state, and UI notifications.
*   **Design System**: A custom Tailwind-based system utilizing CSS variables for theme switching and motion tokens for animations.
*   **Service Layer**: Abstractions for API communication, local storage, and real-time event streaming.

### Code-to-System Mapping
The following diagram illustrates how core frontend concepts map to specific code entities.

**Frontend Entity Map**
```mermaid
graph TD
    subgraph "Navigation & Layout"
        A["AppShell Layout"] --> B["appShellNavConfig.tsx"]
        A --> C["App.tsx (Router)"]
        C --> D["AuthGuard.tsx"]
        C --> E["ProjectProviderGuard.tsx"]
    end

    subgraph "UI & Design"
        F["Paper-Ink Theme"] --> G["index.css"]
        H["Localization"] --> I["uiCopy.ts"]
        J["Components"] --> K["ProgressBar.tsx"]
        J --> L["MarkdownEditor.tsx"]
    end

    subgraph "Logic & State"
        M["Auth Context"] --> N["AuthContext.tsx"]
        O["Project State"] --> P["ProjectsContext.tsx"]
        Q["API Client"] --> R["apiClient.ts"]
    end
```
**Sources:** [frontend/src/App.tsx:1-13](), [frontend/src/components/layout/AppShell.tsx:1-27](), [frontend/src/lib/uiCopy.ts:1-20]().

---

## Routing, App Shell & Navigation

The application uses a centralized route table defined in `App.tsx` [frontend/src/App.tsx:154-213](). It employs **Lazy Loading** for all major pages to optimize initial bundle size, wrapped in a `importWithChunkRetry` utility to handle network failures during version deployments [frontend/src/lib/lazyImportRetry.ts:72-91]().

### Key Components:
*   **AuthGuard**: Protects private routes and redirects unauthenticated users to `/login` [frontend/src/App.tsx:166-168]().
*   **ProjectProviderGuard**: Ensures a valid `projectId` is present in the URL and loads the corresponding project context before rendering child pages [frontend/src/App.tsx:187-189]().
*   **AppShell**: The primary layout providing the sidebar navigation, project switcher, and theme toggles [frontend/src/components/layout/AppShell.tsx:170-203]().
*   **Navigation Groups**: Sidebar items are organized into functional groups: `workbench`, `view`, `aiConfig`, and `advancedDebug` [frontend/src/components/layout/appShellNavConfig.tsx:25-44]().

For details, see [Routing, App Shell & Navigation](#6.1).

**Sources:** [frontend/src/App.tsx:154-213](), [frontend/src/components/layout/AppShell.tsx:29-66](), [frontend/src/components/layout/appShellNavConfig.tsx:46-207]().

---

## Design System & UI Components

The visual identity is defined by the **Paper-Ink** theme, which uses a specific color palette (Canvas, Ink, Accent) to mimic the feel of traditional writing tools [frontend/src/index.css:40-77]().

### Design Architecture:
*   **CSS Variables**: All colors and fonts are controlled via `--theme-*` variables, supporting both light and dark modes [frontend/src/index.css:6-38]().
*   **Tailwind Components**: Common UI patterns are abstracted into classes like `.btn`, `.input`, and `.surface` [frontend/src/index.css:185-226]().
*   **Motion Tokens**: Standardized animation durations and easings are defined to ensure a consistent feel across the app [frontend/src/index.css:29-35]().
*   **Localization**: All user-facing strings are centralized in `UI_COPY`, facilitating easy translation and maintenance [frontend/src/lib/uiCopy.ts:1-53]().

For details, see [Design System & UI Components](#6.2).

**Sources:** [frontend/src/index.css:5-161](), [frontend/src/lib/uiCopy.ts:1-108](), [frontend/src/components/ui/ProgressBar.tsx:17-50]().

---

## State Management & Service Layer

State is managed through a combination of React Context for global concerns (Auth, Projects) and specialized stores for page-specific data (e.g., `chapterStore`).

### Service Patterns:
*   **apiClient**: A unified wrapper for `fetch` that handles authentication headers, error normalization, and request IDs [frontend/src/pages/LoginPage.tsx:7-9]().
*   **Real-time Updates**: The system uses `useProjectTaskEvents` to listen for backend task progress (like AI generation) via SSE [frontend/src/lib/uiCopy.ts:24-27]().
*   **Persistence**: User preferences, such as sidebar collapse state, are persisted to `localStorage` using specific keys [frontend/src/components/layout/AppShell.tsx:16-20]().

For details, see [State Management & Service Layer](#6.3).

**Sources:** [frontend/src/components/layout/AppShell.tsx:29-66](), [frontend/src/pages/LoginPage.tsx:44-58](), [frontend/src/lib/uiCopy.ts:68-70]().

---

## Component Interaction Diagram

This diagram shows the relationship between the top-level providers and the layout components.

**Provider & Layout Hierarchy**
```mermaid
graph TD
    subgraph "Root Contexts"
        A["AuthProvider"] --> B["ToastProvider"]
        B --> C["ConfirmProvider"]
    end

    subgraph "App Layout"
        C --> D["RouterProvider"]
        D --> E["AuthGuard"]
        E --> F["ProjectsProvider"]
        F --> G["AppShell"]
    end

    subgraph "Project Scoped"
        G --> H["ProjectProviderGuard"]
        H --> I["WritingPage"]
        H --> J["OutlinePage"]
    end
```
**Sources:** [frontend/src/App.tsx:4-10](), [frontend/src/App.tsx:154-213]().

---

## Child Pages

*   **[Routing, App Shell & Navigation](#6.1)**: Deep dive into `App.tsx` routes, navigation configurations, and layout components.
*   **[Design System & UI Components](#6.2)**: Detailed documentation of the Paper-Ink theme, Tailwind classes, and reusable UI components.
*   **[State Management & Service Layer](#6.3)**: Overview of hooks, contexts, and the API communication layer.

---

# Page: Routing, App Shell & Navigation

# Routing, App Shell & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/index.html
- frontend/public/favicon.svg
- frontend/src/App.tsx
- frontend/src/components/atelier/GhostwriterIndicator.tsx
- frontend/src/components/atelier/MarkdownEditor.tsx
- frontend/src/components/atelier/WizardNextBar.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/appShellNavConfig.test.tsx
- frontend/src/components/layout/appShellNavConfig.tsx
- frontend/src/components/writing/BatchGenerationModal.tsx
- frontend/src/lib/lazyImportRetry.ts
- frontend/src/lib/routes.test.ts
- frontend/src/lib/routes.ts
- frontend/src/pages/LoginPage.tsx
- frontend/src/pages/RouteErrorPage.tsx
- frontend/src/services/unauthorizedPolicy.test.ts
- frontend/src/services/unauthorizedPolicy.ts

</details>



The application is built as a React Single Page Application (SPA) using `react-router-dom`. The routing architecture is designed to handle complex nested states, project-level scoping, and resilient module loading for large-scale creative writing workflows.

## App.tsx Route Table

The root of the application is defined in `App.tsx`, utilizing `createBrowserRouter` for data-driven routing. The structure is hierarchical, separating public authentication routes from protected project-specific content.

### Core Route Hierarchy
1.  **Public Routes**: `/login` and `/register` are accessible without authentication [frontend/src/App.tsx:154-164]().
2.  **AuthGuard Wrapper**: All other routes are wrapped in `AuthGuard`, ensuring a valid session exists before rendering children [frontend/src/App.tsx:166-168]().
3.  **AppShell Layout**: The primary layout component that provides the sidebar and navigation infrastructure [frontend/src/App.tsx:173]().
4.  **Project Scoping**: Routes under `/projects/:projectId` are wrapped in `ProjectProviderGuard`, which ensures the project context is loaded and valid [frontend/src/App.tsx:187-189]().

### Lazy Loading & Chunk Resilience
All page components are loaded using `React.lazy`. To handle issues where the server may have updated and old chunk hashes are no longer valid, the system uses `importWithChunkRetry` [frontend/src/App.tsx:11]().

*   **Logic**: If a `ChunkLoadError` occurs, the utility attempts a single page reload to fetch the latest manifest [frontend/src/lib/lazyImportRetry.ts:72-91]().
*   **Safety**: It uses `sessionStorage` to track reload attempts and avoid infinite loops [frontend/src/lib/lazyImportRetry.ts:57-64]().

**Sources:** [frontend/src/App.tsx:154-213](), [frontend/src/lib/lazyImportRetry.ts:72-91]()

## Navigation Configuration

The navigation is structured into functional groups defined in `appShellNavConfig.tsx`. This allows the `AppShell` to dynamically render sidebar links based on the current project context.

### Navigation Groups
The system categorizes features into four primary groups [frontend/src/components/layout/appShellNavConfig.tsx:39-44]():

| Group ID | UI Label | Purpose |
| :--- | :--- | :--- |
| `workbench` | Workbench | Core creative tools (Writing, Outline, Characters, World Book). |
| `view` | View | Analysis and output (Chapter Analysis, Preview, Reader, Export). |
| `aiConfig` | AI Config | LLM and Prompt settings (Prompts, Prompt Studio, Styles). |
| `advancedDebug` | Advanced Debug | Technical oversight (RAG, Search, Fractal Memory, Tasks). |

### Navigation Flow Diagram
This diagram shows how `AppShell` translates the navigation config into the UI.

Title: Navigation Config to UI Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        config["APP_SHELL_PROJECT_NAV_ITEMS"]
        groupWorkbench["group: 'workbench'"]
        groupAiConfig["group: 'aiConfig'"]
        groupDebug["group: 'advancedDebug'"]
        
        navItem1["{ id: 'writing', ... }"]
        navItem2["{ id: 'prompts', ... }"]
        navItem3["{ id: 'tasks', ... }"]
    end

    subgraph "Natural Language Space (UI)"
        sidebar["Sidebar"]
        section1["Workbench Section"]
        section2["AI Config Section"]
        section3["Advanced Debug Section"]
    end

    config --> groupWorkbench
    config --> groupAiConfig
    config --> groupDebug

    groupWorkbench --> navItem1
    groupAiConfig --> navItem2
    groupDebug --> navItem3

    navItem1 -.->|renders in| section1
    navItem2 -.->|renders in| section2
    navItem3 -.->|renders in| section3
    
    section1 --> sidebar
    section2 --> sidebar
    section3 --> sidebar
```
**Sources:** [frontend/src/components/layout/appShellNavConfig.tsx:46-207](), [frontend/src/components/layout/AppShell.tsx:136-156]()

## AppShell Layout

The `AppShell` component serves as the primary UI frame. It manages the sidebar state (collapsed/expanded), project switching, and the persistent outlet for smooth transitions.

### Key Components
*   **Sidebar**: Contains the `ProjectSwitcher` and grouped navigation links [frontend/src/components/layout/AppShell.tsx:7-8]().
*   **PersistentOutlet**: A custom implementation that caches specific routes (like `/writing`) to prevent re-renders when navigating between frequently used tools [frontend/src/components/layout/AppShell.tsx:170-203]().
*   **State Persistence**: Sidebar collapse state and "Advanced Debug" visibility are persisted in `localStorage` per user [frontend/src/components/layout/AppShell.tsx:29-66]().

### Authentication & Authorization Guards
*   **AuthGuard**: Checks the `authenticated` status from `useAuth`. If unauthenticated, it redirects to `/login` while preserving the `next` path in search parameters [frontend/src/pages/LoginPage.tsx:12-24]().
*   **Unauthorized Policy**: The `shouldNotifyUnauthorized` utility determines if a 401 error from the backend should trigger a logout or if it's a specific LLM-related auth error that should be handled locally [frontend/src/services/unauthorizedPolicy.ts:1-8]().

**Sources:** [frontend/src/components/layout/AppShell.tsx:170-203](), [frontend/src/services/unauthorizedPolicy.ts:1-8]()

## Error Handling

The application implements a robust error boundary strategy using `RouteErrorPage`.

### RouteErrorPage
When a route fails to load (e.g., network error, chunk failure, or 404), `react-router-dom` catches the error and renders this page [frontend/src/pages/RouteErrorPage.tsx:14-15]().

*   **Chunk Error Detection**: Uses `isChunkLoadError` to provide specific UI instructions ("Page resources updated, please refresh") when a deployment has invalidated current assets [frontend/src/pages/RouteErrorPage.tsx:24-29]().
*   **Summary Logic**: Extracts status codes and messages from `isRouteErrorResponse` to assist in debugging [frontend/src/pages/RouteErrorPage.tsx:5-12]().

### System Routing Flow
This diagram illustrates the lifecycle of a request from the user hitting a URL to the final page render.

Title: Routing & Guard Lifecycle
```mermaid
sequenceDiagram
    participant User
    participant Router as "createBrowserRouter"
    participant AG as "AuthGuard"
    participant PG as "ProjectProviderGuard"
    participant AS as "AppShell"
    participant Page as "TargetPage (Lazy)"

    User->>Router: Navigates to /projects/123/writing
    Router->>AG: Validate Auth Status
    alt Not Authenticated
        AG-->>User: Redirect to /login?next=...
    else Authenticated
        AG->>AS: Render Shell Layout
        AS->>PG: Load Project Context (123)
        alt Project Not Found
            PG-->>User: Render NotFoundPage
        else Project Valid
            PG->>Page: Trigger Lazy Load
            Page-->>User: Render WritingPage
        end
    end
```
**Sources:** [frontend/src/App.tsx:154-213](), [frontend/src/pages/RouteErrorPage.tsx:14-50](), [frontend/src/lib/lazyImportRetry.ts:47-55]()

---

# Page: Design System & UI Components

# Design System & UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/atelier/GhostwriterIndicator.tsx
- frontend/src/components/atelier/MarkdownEditor.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/appShellNavConfig.test.tsx
- frontend/src/components/layout/appShellNavConfig.tsx
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/RegisterPage.tsx

</details>



The ainovel Design System, codenamed **Paper-Ink**, is a cohesive visual and functional framework designed to support the creative writing process. It focuses on legibility, tactile feedback, and a seamless transition between light and dark environments. The system is implemented using Tailwind CSS, CSS Variables, and Framer Motion for a fluid, high-performance experience.

## Paper-Ink Theme & CSS Variables

The core of the visual system is defined in `frontend/src/index.css`. It utilizes a semantic variable strategy where functional colors (e.g., `--color-canvas`, `--color-ink`) are mapped to theme-specific values.

### Color Tokens
The system provides two modes: a warm, high-contrast light mode and a deep, low-glare dark mode.

| Variable | Light Mode (Paper) | Dark Mode (Ink) | Purpose |
|:---|:---|:---|:---|
| `--theme-canvas` | `251 249 246` | `26 25 24` | Main background color. |
| `--theme-surface` | `242 239 233` | `36 35 33` | Card and panel backgrounds. |
| `--theme-ink` | `44 41 38` | `232 230 227` | Primary text color. |
| `--theme-accent` | `188 93 67` | `217 119 87` | Action and focus indicators. |
| `--theme-subtext` | `110 106 102` | `185 182 178` | Secondary labels and hints. |

### Typography
The system distinguishes between UI elements and content consumption:
*   **UI Font**: `Inter`, `Geist Sans`. Used for buttons, menus, and labels [frontend/src/index.css:54]().
*   **Content Font**: `Merriweather`, `Source Serif 4`. Used for the actual novel text and Markdown previews [frontend/src/index.css:55]().
*   **Mono Font**: `JetBrains Mono`. Used for technical data, JSON, and IDs [frontend/src/index.css:56-58]().

**Sources:** [frontend/src/index.css:6-77]().

---

## Tailwind Component Classes

The design system is exposed through a set of reusable Tailwind utility classes defined in the `@layer components` section of the global CSS.

### Surface & Panels
*   `.surface`: The primary container class. It provides a background color, border, and rounded corners [frontend/src/index.css:242-246]().
*   `.panel`: A hoverable variant of the surface with elevation (shadow) transitions [frontend/src/index.css:248-251]().

### Buttons & Inputs
Buttons and inputs share a common `.rounded-atelier` (12px) radius and `.ui-transition-fast` (150ms) duration.

*   `.btn`: Base class for actions. Variants include `.btn-primary` (accent color), `.btn-secondary` (outlined), and `.btn-danger` [frontend/src/index.css:185-215]().
*   `.input` / `.textarea`: Standard form elements with focus rings that change to the accent color [frontend/src/index.css:216-226]().
*   `.input-underline`: Minimalist inputs used in editors and settings for a cleaner look [frontend/src/index.css:228-234]().

### Motion Tokens
Animation is governed by a standard easing curve: `cubic-bezier(0.25, 0.1, 0.25, 1)` [frontend/src/index.css:29]().
*   **Standard Duration**: 250ms (`--motion-duration-base`).
*   **Fast Duration**: 150ms (`--motion-duration-fast`).
*   **Reduced Motion**: All animations are automatically disabled or set to 1ms if the user has `prefers-reduced-motion` enabled [frontend/src/index.css:144-160]().

**Sources:** [frontend/src/index.css:163-251]().

---

## Key UI Components

### ProgressBar
A semantic progress indicator used in the Task Center and Chapter Generation flows.

*   **Implementation**: Uses `aria-progressbar` roles for accessibility [frontend/src/components/ui/ProgressBar.tsx:34]().
*   **Logic**: Clamps input values between `min` and `max` to ensure the visual width never exceeds 100% [frontend/src/components/ui/ProgressBar.tsx:13-15]().
*   **Animation**: Uses `motion-safe:transition-[width]` to animate progress changes only if the user permits motion [frontend/src/components/ui/ProgressBar.tsx:43]().

### MarkdownEditor
A dual-mode editor used for character descriptions, world-building entries, and chapter content.

*   **Tabs**: Supports "Edit" (raw text) and "Preview" (rendered Markdown) modes [frontend/src/components/atelier/MarkdownEditor.tsx:9-20]().
*   **Scroll Sync**: Maintains a `followOutputRef` to automatically scroll the textarea to the bottom during AI generation if the user is already at the bottom [frontend/src/components/atelier/MarkdownEditor.tsx:63-68]().
*   **Rendering**: Uses `react-markdown` with `remark-gfm` for tables and GitHub-flavored markdown support [frontend/src/components/atelier/MarkdownEditor.tsx:145]().

### GhostwriterIndicator
A visual feedback component indicating active AI generation.
*   **Implementation**: Combines a pulsing dot (`animate-ping`) with a label [frontend/src/components/atelier/GhostwriterIndicator.tsx:20-29]().
*   **Accessibility**: Marked as `role="status"` with `aria-live="polite"` to inform screen readers of background activity [frontend/src/components/atelier/GhostwriterIndicator.tsx:17-18]().

**Sources:** [frontend/src/components/ui/ProgressBar.tsx:1-50](), [frontend/src/components/atelier/MarkdownEditor.tsx:1-151](), [frontend/src/components/atelier/GhostwriterIndicator.tsx:1-31]().

---

## UI_COPY Localization Dictionary

All user-facing strings are centralized in the `UI_COPY` object. This ensures consistency and facilitates future localization.

### Dictionary Structure
The dictionary is organized by functional area:
*   `common`: Shared labels like "Loading" or "Copy" [frontend/src/lib/uiCopy.ts:2-7]().
*   `nav`: Navigation menu labels for all workbench, view, and debug pages [frontend/src/lib/uiCopy.ts:11-53]().
*   `search`: Labels for the VSCode-style global search, including source type mappings (e.g., `chapter`, `worldbookEntry`) [frontend/src/lib/uiCopy.ts:77-108]().
*   `auth`: Strings for login, registration, and LinuxDo OIDC integration [frontend/src/lib/uiCopy.ts:159-196]().

### Usage in Components
Components import `UI_COPY` to render text. For example, `RegisterPage` uses `UI_COPY.auth.registerTitle` and `UI_COPY.auth.userIdLabel` to build its form [frontend/src/pages/RegisterPage.tsx:70, 87]().

**Sources:** [frontend/src/lib/uiCopy.ts:1-196](), [frontend/src/pages/RegisterPage.tsx:5, 70-87]().

---

## Technical Diagrams

### Theme and Component Mapping
This diagram bridges the visual "Paper-Ink" concept to the specific CSS variables and Tailwind classes used in code.

```mermaid
graph TD
    subgraph "Natural Language Space (Design)"
        A["'Paper' Theme (Light)"]
        B["'Ink' Theme (Dark)"]
        C["Tactile Components"]
    end

    subgraph "Code Entity Space (Implementation)"
        D[":root / [data-theme='paper-ink']"]
        E[".dark class"]
        F["CSS Variables: --theme-canvas, --theme-accent"]
        G[".btn, .surface, .panel, .input"]
        H["frontend/src/index.css"]
    end

    A --> D
    B --> E
    D --> F
    E --> F
    F --> G
    H -- "defines" --> D
    H -- "defines" --> G
```
**Sources:** [frontend/src/index.css:5-77, 163-251]().

### Navigation and Shell Structure
This diagram maps the application's layout components to the configuration that drives them.

```mermaid
graph TD
    subgraph "App Shell Components"
        Shell["AppShell.tsx"]
        Switcher["ProjectSwitcher.tsx"]
        Nav["SidebarLink / SidebarButton"]
    end

    subgraph "Configuration Entities"
        Config["appShellNavConfig.tsx"]
        Items["APP_SHELL_PROJECT_NAV_ITEMS"]
        Groups["APP_SHELL_PRIMARY_PROJECT_NAV_GROUPS"]
        Copy["UI_COPY.nav"]
    end

    Shell --> Switcher
    Shell --> Nav
    Nav -- "maps over" --> Items
    Items -- "belongs to" --> Groups
    Items -- "labels from" --> Copy
    Config -- "exports" --> Items
```
**Sources:** [frontend/src/components/layout/AppShell.tsx:1-105](), [frontend/src/components/layout/appShellNavConfig.tsx:36-46](), [frontend/src/lib/uiCopy.ts:11-53]().

---

# Page: State Management & Service Layer

# State Management & Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/outline.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/tests/test_outline_generation_guidance.py
- frontend/src/pages/OutlinePage.tsx
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts
- frontend/src/services/storageKeys.ts
- frontend/src/services/unauthorizedPolicy.test.ts
- frontend/src/services/unauthorizedPolicy.ts
- frontend/src/types.ts

</details>



The State Management & Service Layer facilitates communication between the React SPA and the FastAPI backend while managing local application state, real-time updates via Server-Sent Events (SSE), and persistent storage synchronization.

## Communication Patterns

The frontend utilizes two primary patterns for backend interaction: a standard JSON-based `apiClient` for CRUD operations and an `SSEPostClient` for long-running generative tasks.

### apiClient
The `apiJson` function serves as the core utility for standard HTTP requests. It implements a global timeout (defaulting to 120 seconds), handles request cancellation via `AbortController`, and standardizes error parsing into the `ApiError` class [frontend/src/services/apiClient.ts:35-145]().

### SSEPostClient
For AI generation tasks (e.g., writing chapters or generating outlines), the `SSEPostClient` is used to handle `text/event-stream` responses over POST requests [frontend/src/services/sseClient.ts:76-90]().

**Key Event Types:**
*   `start`: Indicates the initiation of a task, often providing initial progress or metadata [frontend/src/services/sseClient.ts:188-197]().
*   `progress`: Updates the UI with percentage completion and status messages [frontend/src/services/sseClient.ts:198-206]().
*   `chunk` / `token`: Streams raw text fragments directly to the editor [frontend/src/services/sseClient.ts:21-21]().
*   `result`: Delivers the final structured payload (e.g., a completed JSON outline) [frontend/src/services/sseClient.ts:22-22]().

### Unauthorized Policy
Both clients integrate with `unauthorizedPolicy.ts` to detect session expiration. If a request returns a `401 Unauthorized` status with the specific error code `UNAUTHORIZED`, the system dispatches a global `ainovel:unauthorized` event to trigger the login redirect [frontend/src/services/unauthorizedPolicy.ts:1-8]().

**Service Interaction Flow**
Title: Frontend Service Layer Data Flow
```mermaid
graph TD
    subgraph "Frontend Code Entity Space"
        UI["React Component"]
        AC["apiClient.ts"]
        SSE["SSEPostClient"]
        UP["unauthorizedPolicy.ts"]
    end

    subgraph "Backend API Space"
        FAPI["FastAPI Router"]
        SSE_R["SSE Response Utility"]
    end

    UI -->|JSON Request| AC
    UI -->|Generation Request| SSE
    AC -->|fetch| FAPI
    SSE -->|fetch POST| SSE_R
    
    FAPI -->|401 Response| AC
    SSE_R -->|401 Response| SSE
    
    AC -->|check| UP
    SSE -->|check| UP
    UP -->|dispatch event| UI
```
Sources: [frontend/src/services/apiClient.ts:1-145](), [frontend/src/services/sseClient.ts:1-206](), [frontend/src/services/unauthorizedPolicy.ts:1-8]()

## Persistent Storage & State

### Storage Keys
The application uses a centralized key generation utility to manage `localStorage`. All keys are prefixed with `ainovel::` to prevent collisions [frontend/src/services/storageKeys.ts:1-5](). Examples include user ID storage and project-specific filters [frontend/src/services/storageKeys.ts:8-12]().

### Unsaved Changes Guard
The `UnsavedChangesGuard` component (utilizing the `useUnsavedChangesGuard` hook) prevents data loss by intercepting navigation attempts when a page's `dirty` state is true [frontend/src/pages/OutlinePage.tsx:2-22](). This is particularly critical in the `OutlinePage` and `WritingPage` where heavy editing occurs.

### Real-time Task Monitoring
The `useProjectTaskEvents` hook (used extensively in `BatchGeneration` and `TaskCenter`) provides real-time updates on background jobs. It listens for events related to the `ProjectTaskRuntime` model, allowing the UI to reflect progress, checkpoints, and failures without manual polling.

## Implementation Example: Outline Generation

The generation of an outline demonstrates the bridge between the frontend service layer and backend logic.

**Outline Generation Logic Flow**
Title: Outline Generation Lifecycle (Code Entity Space)
```mermaid
graph TD
    subgraph "Frontend Entities"
        OP["OutlinePage.tsx"]
        O_STATE["useOutlinePageState.ts"]
        SSE_C["SSEPostClient"]
    end

    subgraph "Backend Entities"
        O_ROUTE["api/routes/outline.py"]
        O_NORM["outline_payload_normalizer.py"]
        LLM_S["call_llm_stream_messages"]
    end

    OP -->|Trigger| O_STATE
    O_STATE -->|POST /api/outline/generate| SSE_C
    SSE_C -->|Request| O_ROUTE
    
    O_ROUTE -->|1. Resolve Config| LLM_S
    LLM_S -->|2. Stream Chunks| O_ROUTE
    O_ROUTE -->|3. SSE Chunk| SSE_C
    
    O_ROUTE -->|4. Final Payload| O_NORM
    O_NORM -->|5. Normalize JSON| O_ROUTE
    O_ROUTE -->|6. SSE Result| SSE_C
    SSE_C -->|Update UI| OP
```

### Backend Processing
1.  **Preparation**: The backend resolves the LLM configuration and renders prompt templates using project-specific context (genre, logline, world settings) [backend/app/api/routes/outline.py:121-176]().
2.  **Segmented Mode**: If the target chapter count is high (≥80), the system switches to segmented generation to avoid context window limitations [backend/app/api/routes/outline.py:67-77]().
3.  **Normalization**: Raw LLM output is passed through `normalize_outline_content_and_structure` to ensure the resulting JSON conforms to the expected schema (`outline_md` and `chapters` array) [backend/app/api/routes/outline.py:52-52](), [backend/app/api/routes/outline.py:84-85]().
4.  **Contract Enforcement**: The system uses a "Output Format Contract" prompt to force the LLM into returning strictly valid JSON [backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md:1-9]().

Sources: [frontend/src/pages/OutlinePage.tsx:1-32](), [backend/app/api/routes/outline.py:1-189](), [backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md:1-20](), [frontend/src/services/storageKeys.ts:1-13]()

## Chapter State Management

The `chapterStore` (often accessed via `useChapterStore`) manages the local cache of chapter metadata and content.

| Entity | Description | File Reference |
| :--- | :--- | :--- |
| `ChapterListItem` | Lightweight metadata for list views (title, status, flags). | [frontend/src/types.ts:140-145]() |
| `ChapterDetail` | Full content including `plan`, `content_md`, and `summary`. | [frontend/src/types.ts:132-136]() |
| `useAutoSave` | Hook that monitors `content_md` changes and debounces sync to backend. | `contexts/hooks` |
| `useChapterGeneration` | Manages the lifecycle of SSE streaming for a single chapter. | `contexts/hooks` |

Sources: [frontend/src/types.ts:122-168]()

---

# Page: Configuration & Settings Pages

# Configuration & Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/pages/PromptsPage.tsx
- frontend/src/pages/SettingsPage.tsx
- frontend/src/pages/prompts/PromptsVectorRagSection.tsx
- frontend/src/pages/prompts/llmApiError.test.ts
- frontend/src/pages/prompts/llmApiError.ts
- frontend/src/pages/prompts/promptsCopy.test.ts
- frontend/src/pages/prompts/promptsCopy.ts
- frontend/src/pages/prompts/usePromptsPageState.ts
- frontend/src/pages/settings/SettingsCoreSections.tsx
- frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx

</details>



The configuration interface in Ai-Novel provides users with granular control over the Large Language Model (LLM) orchestration, retrieval-augmented generation (RAG) parameters, and project-level creative constraints. These settings are primarily managed through two main interfaces: the **Prompts Page** (focusing on model connectivity and RAG) and the **Settings Page** (focusing on project metadata and automation).

## Overview of Configuration Modules

The configuration system is divided into functional modules that govern how the AI interacts with the project data. The frontend utilizes specialized hooks like `usePromptsPageState` and `useSettingsPageState` to manage the complex state of these forms, including dirty checking and unsaved changes guards [frontend/src/pages/prompts/usePromptsPageState.ts:85-160](), [frontend/src/pages/SettingsPage.tsx:114-141]().

### LLM & Prompt Configuration
The system distinguishes between a **Main Module** (default model for all tasks) and **Task Modules** (specific overrides for tasks like "Chapter Generation" or "Outline Planning").
*   **LLM Profiles**: User-level credentials and API keys [frontend/src/pages/prompts/usePromptsPageState.ts:104-106]().
*   **LLM Presets**: Project-level configurations that link a project to specific profiles and parameters [frontend/src/pages/prompts/usePromptsPageState.ts:108-112]().
*   **Prompt Studio**: A specialized editor for fine-tuning the block-based prompt templates used by the backend [frontend/src/pages/PromptsPage.tsx:88-98]().

For details, see [Prompts Page & LLM Preset Panel](#7.1).

### Project & RAG Settings
Project-specific settings control the "Creative DNA" of the novel and the technical behavior of the knowledge retrieval system.
*   **Core Settings**: Metadata such as `genre`, `logline`, and creative guides (`world_setting`, `style_guide`) [frontend/src/pages/settings/SettingsCoreSections.tsx:85-154]().
*   **Vector RAG**: Configuration for embeddings and reranking, including provider selection and top-k filtering [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:108-127]().
*   **Automation**: Toggles for `auto_update_worldbook_enabled`, `auto_update_characters_enabled`, and other background tasks that trigger upon chapter completion [frontend/src/pages/settings/SettingsCoreSections.tsx:174-193]().

For details, see [Settings Page & Project Configuration](#7.2).

## System Configuration Mapping

The following diagram illustrates how the frontend configuration components map to backend entities and the flow of settings data.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend UI (React)"
        PP["PromptsPage"]
        SP["SettingsPage"]
        LPP["LlmPresetPanel"]
        VRS["PromptsVectorRagSection"]
    end

    subgraph "Code Entities (Frontend)"
        UPPS["usePromptsPageState"]
        USPS["useSettingsPageState"]
        DLM["deriveLlmModuleAccessState"]
    end

    subgraph "Backend API & Models"
        LMP["LLMPreset Model"]
        LTP["LLMTaskPreset Model"]
        PS["ProjectSettings Model"]
        API_P["/api/projects/{id}/llm_preset"]
        API_S["/api/projects/{id}/settings"]
    end

    PP --> UPPS
    SP --> USPS
    UPPS --> LPP
    UPPS --> VRS
    LPP -- "saves to" --> API_P
    VRS -- "saves to" --> API_S
    API_P -- "persists" --> LMP
    API_P -- "persists" --> LTP
    API_S -- "persists" --> PS
    UPPS -- "logic" --> DLM
```
Sources: [frontend/src/pages/PromptsPage.tsx:66-105](), [frontend/src/pages/SettingsPage.tsx:114-141](), [frontend/src/pages/prompts/usePromptsPageState.ts:160-200](), [frontend/src/components/prompts/llmConnectionState.ts:6]().

## Connectivity & Validation

The configuration interface includes built-in "Dry Run" capabilities to validate connectivity before starting expensive generation tasks. This is particularly important for Vector RAG and LLM providers.

| Feature | Validation Mechanism | Code Reference |
| :--- | :--- | :--- |
| **LLM Connection** | Tests model list fetching and basic completion | [frontend/src/pages/prompts/usePromptsPageState.ts:98-101]() |
| **Embedding** | Validates API key and model against the vector provider | [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:143-147]() |
| **Rerank** | Tests the reranking pipeline (e.g., Cohere, Jina) | [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:148-162]() |
| **Error Handling** | Formats upstream LLM errors (e.g., `LLM_BAD_REQUEST`) | [frontend/src/pages/prompts/llmApiError.ts:3-54]() |

**LLM Validation Flow**
```mermaid
sequenceDiagram
    participant UI as LlmPresetPanel
    participant Hook as usePromptsPageState
    participant Client as apiClient
    participant Srv as LLM Provider

    UI->>Hook: onRunTest()
    Hook->>Client: apiJson("/api/llm_test")
    Client->>Srv: Request Completion
    Srv-->>Client: 400 Bad Request (Invalid Model)
    Client-->>Hook: ApiError (LLM_BAD_REQUEST)
    Hook->>Hook: formatLlmTestApiError(err)
    Hook-->>UI: Display "请求参数有误..."
```
Sources: [frontend/src/pages/prompts/usePromptsPageState.ts:155-156](), [frontend/src/pages/prompts/llmApiError.ts:45-48](), [frontend/src/pages/prompts/llmApiError.test.ts:17-35]().

## Child Pages

*   **[Prompts Page & LLM Preset Panel](#7.1)**: Detailed breakdown of the multi-module LLM configuration, thinking budget settings, and provider-specific parameter mapping.
*   **[Settings Page & Project Configuration](#7.2)**: Deep dive into project metadata, RBAC member management, and the query preprocessing pipeline for RAG.
*   **[Prompt Studio & Template Editor](#7.3)**: Technical guide to the block-based prompt editor, Jinja2 template strings, and the prompt preview system.

---

# Page: Prompts Page & LLM Preset Panel

# Prompts Page & LLM Preset Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/PromptsPage.tsx
- frontend/src/pages/SettingsPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts

</details>



The **Prompts Page** and the **LlmPresetPanel** component serve as the primary interface for configuring Large Language Model (LLM) settings at the project level. This system manages the relationship between **LLM Profiles** (reusable credentials) and **LLM Presets** (project-specific task configurations), ensuring that different AI tasks (e.g., outline generation vs. chapter writing) can use optimized models and parameters.

## PromptsPage Layout

The `PromptsPage` is organized as a vertical stack of configuration panels. It acts as a container that coordinates state between the LLM presets, Vector RAG settings, and the entry point to the Prompt Studio.

### Key Components
- **LlmPresetPanel**: The primary interface for model selection, provider settings, and task-specific overrides [frontend/src/pages/PromptsPage.tsx:85-85]().
- **PromptsVectorRagSection**: Configures vector database settings specific to the project's prompts [frontend/src/pages/PromptsPage.tsx:86-86]().
- **Prompt Studio Entry**: A specialized section for advanced prompt engineering [frontend/src/pages/PromptsPage.tsx:88-98]().
- **WizardNextBar**: Navigation control for the project setup wizard flow [frontend/src/pages/PromptsPage.tsx:102-102]().

### Data Flow & State Management
The page uses the `usePromptsPageState` hook to manage loading states, error handling, and unsaved changes [frontend/src/pages/PromptsPage.tsx:67-84]().

| Feature | Implementation |
| :--- | :--- |
| **Loading State** | Displays `PromptsPageSkeleton` during data fetching [frontend/src/pages/PromptsPage.tsx:69-69](). |
| **Error Handling** | Displays `PromptsPageErrorState` with `request_id` for debugging [frontend/src/pages/PromptsPage.tsx:71-80](). |
| **Unsaved Changes** | `UnsavedChangesGuard` blocks navigation if configuration is dirty [frontend/src/pages/PromptsPage.tsx:84-84](). |
| **Hotkeys** | Supports `Ctrl/Cmd + S` for quick saving of LLM configurations [frontend/src/pages/PromptsPage.tsx:100-100](). |

**Sources:** [frontend/src/pages/PromptsPage.tsx:1-106]()

---

## LlmPresetPanel Component

The `LlmPresetPanel` is a complex component that handles the binding of LLM Profiles to the project's **Main Module** and optional **Task Modules**.

### Module Architecture
The system distinguishes between two types of configurations:
1. **Main Module**: The default LLM configuration used for all tasks unless overridden [frontend/src/components/prompts/LlmPresetPanel.tsx:22-35]().
2. **Task Modules**: Specific overrides for individual tasks (e.g., "Chapter Writing", "Outline Generation"). These can either use the Main Module's profile or bind to a unique one [frontend/src/components/prompts/LlmPresetPanel.tsx:52-68]().

### Provider Selection
The system supports multiple providers via the `LLMProvider` type, including:
- `openai` / `openai_responses`
- `openai_compatible` / `openai_responses_compatible`
- `anthropic`
- `gemini`
[frontend/src/components/prompts/LlmPresetPanel.tsx:138-145]()

### Thinking Budget & Parameters
For models supporting "Thinking" modes (like specialized reasoning models), the panel provides inputs for:
- **Max Tokens**: Configurable with recommended hints and limits [frontend/src/components/prompts/LlmPresetPanel.tsx:147-160]().
- **Extra JSON**: Allows passing provider-specific parameters (e.g., `top_p`, `frequency_penalty`) with real-time JSON validation [frontend/src/components/prompts/LlmPresetPanel.tsx:118-136]().

**Sources:** [frontend/src/components/prompts/LlmPresetPanel.tsx:1-193]()

---

## Connection Logic & Access State

The system uses a deterministic logic flow to determine if a module (Main or Task) is ready to make remote API calls (e.g., fetching model lists or testing connections).

### deriveLlmModuleAccessState Logic
The `deriveLlmModuleAccessState` function evaluates the state of a module based on its bound profile and provider [frontend/src/components/prompts/llmConnectionState.ts:45-90]().

#### Access Stages
| Stage | Description |
| :--- | :--- |
| `missing_profile` | No profile is selected or bound to the module [frontend/src/components/prompts/llmConnectionState.ts:52-60](). |
| `provider_mismatch` | The module's provider (e.g., Anthropic) does not match the bound profile's provider (e.g., OpenAI) [frontend/src/components/prompts/llmConnectionState.ts:62-70](). |
| `missing_key` | A profile is bound, but no API Key has been saved to the backend [frontend/src/components/prompts/llmConnectionState.ts:72-80](). |
| `ready` | All requirements are met; the module can communicate with the LLM provider [frontend/src/components/prompts/llmConnectionState.ts:82-89](). |

### Model List Interaction
The `describeModelListState` function provides user feedback based on the result of `deriveLlmModuleAccessState` and the status of the remote model fetch [frontend/src/components/prompts/llmConnectionState.ts:92-104]().

**Sources:** [frontend/src/components/prompts/llmConnectionState.ts:1-105](), [frontend/src/components/prompts/llmConnectionState.test.ts:1-71]()

---

## Prompt Studio Entry Point

The Prompts Page serves as the gateway to the **Prompt Studio**, a professional interface for manipulating prompt templates.

- **Purpose**: Unlike the high-level settings on the Prompts Page, the Studio allows for block-level editing and real-time previewing of the exact prompt sent to the LLM [frontend/src/pages/PromptsPage.tsx:91-93]().
- **Navigation**: Triggered via `state.goToPromptStudio`, which typically redirects the user to the `PromptStudioPage` [frontend/src/pages/PromptsPage.tsx:94-96]().

**Sources:** [frontend/src/pages/PromptsPage.tsx:88-98]()

---

## Technical Diagrams

### Model Configuration Data Flow
This diagram illustrates how user input in the `LlmPresetPanel` interacts with the underlying `LLMProfile` and `LLMPreset` entities.

```mermaid
graph TD
    subgraph "Frontend (React)"
        A["PromptsPage"] --> B["LlmPresetPanel"]
        B --> C["ModuleEditor (Main)"]
        B --> D["ModuleEditor (Task)"]
        C -- "deriveLlmModuleAccessState" --> E{"Ready?"}
        D -- "deriveLlmModuleAccessState" --> E
    end

    subgraph "State Logic (llmConnectionState.ts)"
        E -- "Yes" --> F["fetchModelList()"]
        E -- "No" --> G["Show RemoteStateNotice"]
    end

    subgraph "Data Entities"
        H["LLMProfile (Credentials)"]
        I["LLMPreset (Project Config)"]
        J["LLMTaskPreset (Task Override)"]
    end

    C -.->|Selects| H
    D -.->|Binds to| H
    B -.->|Saves to| I
    D -.->|Saves to| J
```
**Sources:** [frontend/src/components/prompts/LlmPresetPanel.tsx:1-193](), [frontend/src/components/prompts/llmConnectionState.ts:45-90]()

### LLM Module Access State Machine
This diagram maps the natural language "Connection Status" to the code entities and logic used to validate LLM readiness.

```mermaid
stateDiagram-v2
    [*] --> CheckProfile: "User selects Profile"
    
    state CheckProfile {
        direction LR
        if_profile: "effectiveProfile == null?"
        missing_profile: "LlmModuleAccessStage: missing_profile"
        if_profile --> missing_profile: "Yes"
        if_profile --> CheckProvider: "No"
    }

    state CheckProvider {
        direction LR
        if_provider: "profile.provider != module.provider?"
        provider_mismatch: "LlmModuleAccessStage: provider_mismatch"
        if_provider --> provider_mismatch: "Yes"
        if_provider --> CheckApiKey: "No"
    }

    state CheckApiKey {
        direction LR
        if_key: "profile.has_api_key == false?"
        missing_key: "LlmModuleAccessStage: missing_key"
        if_key --> missing_key: "Yes"
        if_key --> Ready: "No"
    }

    Ready: "LlmModuleAccessStage: ready"
    Ready --> [*]: "Enable 'Fetch Models' / 'Test Connection'"
```
**Sources:** [frontend/src/components/prompts/llmConnectionState.ts:45-90](), [frontend/src/components/prompts/llmConnectionState.test.ts:20-70]()

---

# Page: Settings Page & Project Configuration

# Settings Page & Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/pages/prompts/PromptsVectorRagSection.tsx
- frontend/src/pages/prompts/llmApiError.test.ts
- frontend/src/pages/prompts/llmApiError.ts
- frontend/src/pages/prompts/promptsCopy.test.ts
- frontend/src/pages/prompts/promptsCopy.ts
- frontend/src/pages/prompts/usePromptsPageState.ts
- frontend/src/pages/settings/SettingsCoreSections.tsx
- frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx
- frontend/src/pages/settings/SettingsQueryPreprocessingSection.tsx
- frontend/src/pages/settings/queryPreprocessing.ts
- frontend/src/pages/settings/settingsCopy.ts
- frontend/src/pages/settings/useSettingsPageState.ts

</details>



The **Settings Page** serves as the primary administrative interface for project-level configuration. It manages metadata (name, genre), creative constraints (world settings, style guides), automated background tasks, and advanced retrieval pipelines like Vector RAG and Query Preprocessing. It also facilitates Role-Based Access Control (RBAC) via membership management.

## System Architecture & Data Flow

The configuration state is synchronized between the React frontend and the FastAPI backend. Settings are persisted in the `Project` and `ProjectSettings` SQLAlchemy models.

### Configuration Lifecycle Diagram

This diagram illustrates how natural language settings in the UI map to the backend `ProjectSettings` entity and the internal `QueryPreprocessingConfig`.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_Core["SettingsCoreSections"]
        UI_QP["SettingsQueryPreprocessingSection"]
        UI_RAG["SettingsVectorRagSection"]
    end

    subgraph "Code Entity Space (Backend)"
        API_Update["PUT /api/projects/{id}/settings"]
        DB_Settings["ProjectSettings Model"]
        QP_Logic["query_preprocessing.ts"]
        RAG_Logic["vector_rag_service.py"]
    end

    UI_Core -- "ProjectForm / SettingsForm" --> API_Update
    UI_QP -- "queryPreprocessFromForm()" --> API_Update
    API_Update -- "commit()" --> DB_Settings
    DB_Settings -- "effective_config" --> QP_Logic
    DB_Settings -- "vector_rerank_effective" --> RAG_Logic
```

**Sources:** [frontend/src/pages/settings/useSettingsPageState.ts:89-90](), [frontend/src/pages/settings/queryPreprocessing.ts:12-19](), [frontend/src/pages/settings/SettingsCoreSections.tsx:69-115]()

---

## Core Project Settings

The core sections manage the identity and creative foundation of the project. These fields are heavily utilized by the `generation_pipeline` to provide high-level context to the LLM.

| Field | Code Entity | Description |
| :--- | :--- | :--- |
| **Project Name** | `projectForm.name` | The display name of the project. |
| **Genre** | `projectForm.genre` | Used in prompts to set tone (e.g., "Fantasy", "Sci-Fi"). |
| **Logline** | `projectForm.logline` | A one-sentence summary of the plot. |
| **World Setting** | `settingsForm.world_setting` | Global world-building constraints. |
| **Style Guide** | `settingsForm.style_guide` | Specific writing style instructions (e.g., "First person", "Noir"). |
| **Constraints** | `settingsForm.constraints` | Hard rules for the AI (e.g., "No gore", "Max 2000 words"). |

**Sources:** [frontend/src/pages/settings/SettingsCoreSections.tsx:85-153](), [frontend/src/pages/settings/models.ts:36-50]()

---

## Auto-Update Toggles

The system features an automated background update mechanism that triggers when a chapter is marked as `done`. These toggles in `SettingsCoreSections` control which subsystems are updated.

*   **World Book:** `auto_update_worldbook_enabled` updates entries based on new content.
*   **Characters:** `auto_update_characters_enabled` refreshes character cards.
*   **Story Memory:** `auto_update_story_memory_enabled` updates plot summaries and open loops.
*   **Vector/Graph:** `auto_update_vector_enabled` and `auto_update_graph_enabled` manage RAG index freshness.

**Sources:** [frontend/src/pages/settings/SettingsCoreSections.tsx:158-215](), [frontend/src/pages/settings/useSettingsPageState.ts:149-160]()

---

## Query Preprocessing Pipeline

Query Preprocessing (QP) is a "denoising" step that standardizes user or system queries before they reach the retrieval engines (WorldBook, Vector RAG, Graph).

### Data Flow: Query Normalization

```mermaid
sequenceDiagram
    participant U as User/System Query
    participant QP as queryPreprocessing.ts
    participant T as Tag Extractor
    participant E as Exclusion Filter
    participant R as Index Ref Enhancer
    participant O as normalized_query_text

    U->>QP: "Review Chapter 1 #character_arc REMOVE_THIS"
    QP->>T: parseLineList(tags)
    T-->>QP: Extracted: ["character_arc"]
    QP->>E: filter(exclusion_rules)
    E-->>QP: Stripped "REMOVE_THIS"
    QP->>R: index_ref_enhance
    R-->>QP: Added Chapter 1 token
    QP->>O: Return Normalized Query
```

### Implementation Details
*   **Validation:** Configured via `validateQueryPreprocess`, which enforces limits of 50 tags and 50 exclusion rules to prevent prompt injection or performance degradation. [frontend/src/pages/settings/queryPreprocessing.ts:48-60]()
*   **Preview:** The `SettingsQueryPreprocessingSection` provides a dry-run interface to test normalization against the currently saved "effective" configuration. [frontend/src/pages/settings/SettingsQueryPreprocessingSection.tsx:120-153]()

**Sources:** [frontend/src/pages/settings/queryPreprocessing.ts:5-29](), [frontend/src/pages/settings/SettingsQueryPreprocessingSection.tsx:36-118]()

---

## Vector RAG Configuration

While the primary LLM credentials reside in the "Prompts" page, the **Settings Page** manages the project-specific application of Vector RAG.

*   **Effective Configuration:** Displays the current `vector_embedding_effective_provider` and `vector_rerank_effective_method` to help users debug configuration inheritance. [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:108-127]()
*   **Dry Run Testing:** Includes buttons to test Embedding and Rerank connectivity independently. Error handling is managed by `formatLlmTestApiError`, which parses upstream provider errors (e.g., `LLM_BAD_REQUEST` from OpenAI/Anthropic). [frontend/src/pages/prompts/llmApiError.ts:3-54](), [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:133-163]()
*   **Hybrid Alpha:** Controls the weight between vector search and keyword search during reranking (`vector_rerank_effective_hybrid_alpha`). [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:123-125]()

**Sources:** [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:55-106](), [frontend/src/pages/prompts/usePromptsPageState.ts:114-144]()

---

## Project RBAC & Membership

Project access is governed by a membership system managed in `SettingsCoreSections`.

*   **Roles:** Supports `viewer` and `editor` roles, humanized via `humanizeMemberRole`. [frontend/src/pages/settings/SettingsCoreSections.tsx:3-4]()
*   **Operations:**
    *   **Invite:** `onInviteMember` adds users by `user_id`. [frontend/src/pages/settings/SettingsCoreSections.tsx:32]()
    *   **Update:** `onUpdateMemberRole` allows promoting/demoting members. [frontend/src/pages/settings/SettingsCoreSections.tsx:34]()
    *   **Remove:** `onRemoveMember` revokes access. [frontend/src/pages/settings/SettingsCoreSections.tsx:35]()
*   **Permission Guard:** The UI conditionally renders management controls based on `canManageMemberships`. [frontend/src/pages/settings/SettingsCoreSections.tsx:23]()

**Sources:** [frontend/src/pages/settings/SettingsCoreSections.tsx:23-36](), [frontend/src/pages/settings/useSettingsPageState.ts:210-230]()

---

## Feature Defaults & Context Optimizer

The `SettingsFeatureDefaultsSection` manages UI-level defaults and local storage overrides.

*   **Memory Injection:** Toggles `writing_memory_injection_default`. This is stored in `localStorage` via `writingMemoryInjectionEnabledStorageKey` and affects whether story memory is automatically injected into the writing context. [frontend/src/pages/settings/useSettingsPageState.ts:121-136]()
*   **Context Optimizer:** A toggle for `context_optimizer_enabled` (found in `SettingsCoreSections`) which triggers backend logic to compress or prune LLM context windows to save tokens. [frontend/src/pages/settings/SettingsCoreSections.tsx:232-248]()

**Sources:** [frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx:11-58](), [frontend/src/pages/settings/useSettingsPageState.ts:141-147]()

---

# Page: Prompt Studio & Template Editor

# Prompt Studio & Template Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/prompts.py
- backend/app/services/fractal_memory_service.py
- backend/tests/test_fractal_memory_service.py
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx
- frontend/src/pages/StructuredMemoryPage.tsx
- frontend/src/pages/prompts/models.ts
- frontend/src/pages/settings/models.ts
- frontend/src/pages/structuredMemory/CharacterRelationsView.tsx
- frontend/src/pages/taskCenter/StatusBadge.tsx
- frontend/src/pages/taskCenter/helpers.ts

</details>



The **Prompt Studio** and **Template Editor** provide a professional-grade interface for managing the system's prompt engineering lifecycle. This subsystem allows developers and advanced users to manipulate `PromptPreset` and `PromptBlock` entities, map them to specific AI tasks, and preview the final rendered prompt against real project data.

## System Architecture

The prompt system is built on a block-based assembly model. Instead of monolithic prompt strings, the system assembles prompts from multiple `PromptBlock` entities associated with a `PromptPreset`.

### Core Data Entities

*   **PromptPreset**: A collection of blocks defined for a specific scope (e.g., project-wide). It manages versioning and defines which tasks (`active_for`) it should handle [backend/app/api/routes/prompts.py:12-13]().
*   **PromptBlock**: An individual unit of a prompt containing a Jinja2 `template`, a `role` (system/user/assistant), and metadata for assembly like `injection_order` and `injection_position` [backend/app/api/routes/prompts.py:11](), [backend/app/api/routes/prompts.py:67-86]().

### Prompt Assembly Flow

The following diagram illustrates how the `PromptStudioPage` interacts with the backend to render a preview, bridging the gap between UI configuration and the `PromptPreset` logic.

**Prompt Rendering & Preview Lifecycle**

```mermaid
sequenceDiagram
    participant UI as "PromptStudioPage (Frontend)"
    participant API as "Prompt API (/api/prompt_presets/...)"
    participant Service as "prompt_presets.py (Backend)"
    participant DB as "SQLAlchemy (PromptPreset/Block)"

    UI->>API: GET /projects/{id}/prompt_presets
    API->>DB: select(PromptPreset)
    DB-->>UI: List of Presets
    
    UI->>API: POST /prompt_presets/preview
    Note over API, Service: PromptPreviewRequest received
    API->>Service: render_preset_for_task(db, preset_id, task_key, values)
    Service->>DB: select(PromptBlock) where preset_id
    Service->>Service: sort by injection_order
    Service->>Service: render_template(block.template, values)
    Service-->>UI: PromptPreviewOut (Rendered Blocks + Full Text)
```
Sources: [backend/app/api/routes/prompts.py:89-110](), [backend/app/api/routes/prompts.py:440-475](), [frontend/src/pages/PromptStudioPage.tsx:47-52]()

## Prompt Studio Interface

The `PromptStudioPage` is the primary "Pro" interface. It supports deep manipulation of the prompt structure.

### Key Features
1.  **Preset Management**: Users can create, update, or delete presets. The system ensures baseline presets (like `plan`, `post_edit`) exist via idempotent initialization functions [backend/app/api/routes/prompts.py:94-102]().
2.  **Block Reordering**: The UI allows drag-and-drop style reordering, which updates the `injection_order` in the database to control the final string concatenation sequence [backend/app/api/routes/prompts.py:270-300]().
3.  **Active Task Mapping**: Presets are mapped to specific backend tasks (e.g., `chapter_generate`, `outline_generate`) using the `active_for` JSON field [backend/app/api/routes/prompts.py:61]().
4.  **Import/Export**: Supports bulk migration of prompt configurations via JSON files [backend/app/api/routes/prompts.py:488-550]().

Sources: [frontend/src/pages/PromptStudioPage.tsx:136-163](), [backend/app/api/routes/prompts.py:143-160]()

## Template Editor

The `PromptTemplatesPage` provides a simplified view focused on editing the Jinja2 template strings of `PromptBlock` entities. It is designed for rapid iteration on the natural language instructions.

### Variable Extraction and Validation
The editor uses regex to identify Jinja2 variables within the templates to help users understand what context data is required.

*   **Variable Tokenizer**: `TEMPLATE_VAR_TOKEN_RE = /{{\s*([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*)\s*}}/g` [frontend/src/pages/PromptTemplatesPage.tsx:20]().
*   **Macro Filtering**: Standard macros like `date` and `time` are excluded from the required variable list [frontend/src/pages/PromptTemplatesPage.tsx:21-32]().

### Code-to-Template Mapping

The system maps internal project state to template variables via `guessPreviewValues`. This bridges the "Code Entity Space" (Database Models) to the "Natural Language Space" (Prompt Variables).

**Entity Mapping Diagram**

```mermaid
graph TD
    subgraph "Code Entity Space (Backend Models)"
        P["Project Model"]
        S["ProjectSettings Model"]
        O["Outline Model"]
        C["Character Model"]
    end

    subgraph "Prompt Studio (Frontend)"
        GPV["guessPreviewValues()"]
        PV["previewValues Object"]
    end

    subgraph "Natural Language Space (Jinja2)"
        T1["{{ project.name }}"]
        T2["{{ settings.world_setting }}"]
        T3["{{ characters[0].name }}"]
    end

    P --> GPV
    S --> GPV
    O --> GPV
    C --> GPV
    GPV --> PV
    PV --> T1
    PV --> T2
    PV --> T3
```
Sources: [frontend/src/pages/PromptStudioPage.tsx:53-56](), [frontend/src/pages/promptStudio/utils.ts](), [backend/app/api/routes/prompts.py:440-450]()

## API Endpoints for Prompting

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/projects/{id}/prompt_presets` | GET | Lists all presets available for a project [backend/app/api/routes/prompts.py:89]() |
| `/api/prompt_presets/{id}` | GET | Fetches a specific preset and all its associated `PromptBlock` rows [backend/app/api/routes/prompts.py:163]() |
| `/api/prompt_presets/preview` | POST | Renders a preset for a specific task without saving [backend/app/api/routes/prompts.py:440]() |
| `/api/prompt_presets/import_all` | POST | Bulk imports a set of presets and blocks [backend/app/api/routes/prompts.py:553]() |

## Prompt Preview Logic

The `render_preset_for_task` function in the backend service layer is responsible for the final assembly. It performs the following steps:
1.  Retrieves the `PromptPreset` and its `PromptBlock` entities [backend/app/api/routes/prompts.py:445-455]().
2.  Filters blocks based on their `enabled` status and `triggers` [backend/app/api/routes/prompts.py:74-80]().
3.  Executes `render_template` for each block using the provided context values [backend/app/api/routes/prompts.py:460-470]().
4.  Concatenates the blocks into a final string, often separating System and User roles into the format required by LLM providers [backend/app/api/routes/prompts.py:470-475]().

Sources: [backend/app/api/routes/prompts.py:440-475](), [backend/app/services/prompt_presets.py]()

---

# Page: Data Management & Import/Export

# Data Management & Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/SearchPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts

</details>



This section covers the lifecycle of external and internal data within the Ai-Novel ecosystem. It encompasses the ingestion of reference documents, the management of structured numeric data, and the retrieval/distribution of project assets through search and export utilities.

## Overview

The system treats data not just as static storage but as active context for the LLM. Data management is divided into three primary functional areas:

1.  **Knowledge Ingestion**: Transforming raw files (PDF, TXT, etc.) into vector embeddings and structured proposals for the World Book and Story Memory.
2.  **Structured Data**: Managing numeric and tabular information with strict schema enforcement, allowing AI-driven updates to complex datasets (e.g., character stats, inventory).
3.  **Discovery & Portability**: Full-text search across all entity types and the ability to export entire projects as portable bundles.

### System Data Flow

The following diagram illustrates how external data is ingested and flows into the core project entities.

**Data Ingestion and Entity Mapping**
```mermaid
graph TD
    subgraph "External Space"
        "Raw_File[.txt, .pdf]" --> "Upload_Action"
    end

    subgraph "Code Entity Space (Ingestion Pipeline)"
        "Upload_Action" --> "ImportPage"
        "ImportPage" -- "POST /api/projects/:id/imports" --> "ImportDocument_Model[ImportDocument]"
        "ImportDocument_Model" --> "Vector_Ingest_Service"
        "ImportDocument_Model" --> "Proposal_Generator"
    end

    subgraph "Project Knowledge Space"
        "Vector_Ingest_Service" --> "Vector_Store[pgvector/Chroma]"
        "Proposal_Generator" -- "WorldBookProposal" --> "WorldBookEntry_Model[WorldBookEntry]"
        "Proposal_Generator" -- "StoryMemoryProposal" --> "StoryMemory_Model[StoryMemory]"
    end

    "SearchPage" -- "query" --> "FTS_Index_Service"
    "FTS_Index_Service" --> "Project_Bundle_Export"
```
Sources: [frontend/src/pages/ImportPage.tsx:11-24](), [frontend/src/pages/importState.ts:1-15](), [backend/app/api/routes/tables.py:15-18]().

---

## 8.1 Document Import & RAG Ingestion

The ingestion pipeline handles the transition of unstructured text into the project's knowledge base. When a file is uploaded, it creates an `ImportDocument` which tracks the lifecycle from `queued` to `done` [frontend/src/pages/importState.ts:23-32](). 

Key features include:
*   **File-to-Chunk Pipeline**: Automatic segmentation of documents for vector storage.
*   **AI Proposals**: The system generates "proposals" for new World Book entries or Story Memories based on the imported content [frontend/src/pages/ImportPage.tsx:14-16]().
*   **Reconciliation**: The `mergeImportDocuments` utility handles state synchronization between the frontend and backend during long-running ingest tasks [frontend/src/pages/importState.ts:50-76]().

For details, see [Document Import & RAG Ingestion](#8.1).

---

## 8.2 Numeric Tables & AI Updates

Numeric tables provide a way to track structured data that requires more precision than standard prose. This is managed via the `ProjectTable` and `ProjectTableRow` models [backend/app/api/routes/tables.py:16-16]().

Key technical constraints:
*   **Schema Enforcement**: Supports `string`, `number`, `boolean`, `md`, and `json` types [backend/app/api/routes/tables.py:24-24]().
*   **Validation**: Strict row validation ensures data integrity against the defined `ProjectTable.schema_json` [backend/app/api/routes/tables.py:89-149]().
*   **AI Integration**: The `table_ai_update_service` allows the LLM to update specific rows (e.g., deducting gold from an inventory table after a scene) [backend/app/api/routes/tables.py:18-18]().

**Numeric Table Entity Relationship**
```mermaid
classDiagram
    class ProjectTable {
        +String table_key
        +JSON schema_json
        +Integer schema_version
        +Boolean auto_update_enabled
    }
    class ProjectTableRow {
        +Integer row_index
        +JSON data
    }
    class TableAiUpdateService {
        +schedule_table_ai_update_task()
    }

    ProjectTable "1" -- "*" ProjectTableRow : contains
    TableAiUpdateService ..> ProjectTable : updates
```
Sources: [backend/app/api/routes/tables.py:16-18](), [backend/app/api/routes/tables.py:152-168]().

For details, see [Numeric Tables & AI Updates](#8.2).

---

## 8.3 Search, Export & Glossary

The discovery layer provides a unified interface for finding information across the entire project.

*   **Global Search**: The `SearchPage` queries a wide range of entities including Chapters, Outlines, World Book entries, and even specific Memory Evidence [frontend/src/pages/SearchPage.tsx:26-37]().
*   **Full-Text Search (FTS)**: Uses a dedicated indexing service to provide snippets and jump URLs for rapid navigation [frontend/src/pages/SearchPage.tsx:10-17]().
*   **Project Bundles**: Facilitates the export of project data into JSON or Markdown formats for backup or external use.
*   **Glossary**: Manages specialized terminology to ensure consistency in AI generation.

For details, see [Search, Export & Glossary](#8.3).

---

### Related Services & Components

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| **Import Logic** | `frontend/src/pages/importState.ts` | State management for document ingestion. |
| **Table API** | `backend/app/api/routes/tables.py` | Backend CRUD and validation for numeric tables. |
| **Search UI** | `frontend/src/pages/SearchPage.tsx` | Frontend interface for multi-source search. |
| **LLM Access State** | `frontend/src/components/prompts/llmConnectionState.ts` | Logic to verify if LLM is ready for data-driven tasks. |

Sources: [frontend/src/pages/importState.ts:1-15](), [backend/app/api/routes/tables.py:1-20](), [frontend/src/pages/SearchPage.tsx:1-50](), [frontend/src/components/prompts/llmConnectionState.ts:5-14]().

---

# Page: Document Import & RAG Ingestion

# Document Import & RAG Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts

</details>



The Document Import system provides a robust pipeline for ingesting external knowledge into a project. It handles the transformation of raw files into searchable vector chunks and generates structured proposals for the **World Book** and **Story Memory** systems. This allows the LLM to utilize external reference material (e.g., lore bibles, previous novels, or research notes) during the creative writing process.

## Import Lifecycle & State Management

The ingestion process is asynchronous and managed through the `ImportDocument` model. A document transitions through a series of states as it moves from initial upload to full vectorization and proposal generation.

### Document States
- **Queued**: The file has been uploaded and is waiting for a background worker.
- **Running**: The file is currently being parsed, chunked, and processed by LLMs for knowledge extraction.
- **Done**: The file is fully indexed in the vector database and proposals are ready for review.
- **Failed**: An error occurred during processing; the `error_message` field contains the stack trace or reason.

### Reconciliation Strategy
The frontend utilizes a reconciliation pattern to handle updates from the backend while maintaining local optimistic state. The `mergeImportDocuments` function ensures that the UI always displays the most recent and "advanced" status for a document, even if polling responses arrive out of order.

| Status | Rank | Description |
| :--- | :--- | :--- |
| `done` | 4 | Highest priority; ingestion complete. |
| `failed` | 3 | Error state; requires user intervention. |
| `running` | 2 | Active processing. |
| `queued` | 1 | Pending. |

**Sources:**
- [frontend/src/pages/importState.ts:1-15]() (ImportDocument type definition)
- [frontend/src/pages/importState.ts:23-32]() (Status ranking logic)
- [frontend/src/pages/importState.ts:50-76]() (mergeImportDocuments implementation)

## Data Flow: File to RAG

The ingestion pipeline transforms unstructured text into structured knowledge through several stages.

### Processing Pipeline
1.  **File-to-Chunk**: The document is split into manageable segments (chunks).
2.  **Vector Ingest**: Chunks are sent to an embedding provider and stored in the vector backend (e.g., `pgvector`).
3.  **Knowledge Extraction**: The system analyzes chunks to generate:
    *   **WorldBook Proposals**: Suggested entries for characters, locations, or concepts.
    *   **StoryMemory Proposals**: Suggested summaries or plot points to be added to the project timeline.

### System Interaction Diagram
This diagram illustrates how the `ImportPage` interacts with the backend services and data entities.

```mermaid
graph TD
    subgraph "Frontend (React)"
        A["ImportPage.tsx"] -- "POST /api/projects/:id/imports" --> B["Upload File"]
        A -- "Polling" --> C["loadList()"]
        A -- "Reconciliation" --> D["mergeImportDocuments"]
    end

    subgraph "Backend (FastAPI)"
        B --> E["ImportDocument (DB)"]
        E --> F["Background Worker"]
        F --> G["Chunking Service"]
        G --> H["Vector Backend (pgvector)"]
        G --> I["LLM Extraction"]
    end

    subgraph "Data Entities"
        I --> J["WorldBook Proposals"]
        I --> K["StoryMemory Proposals"]
        H --> L["Vector Ingest Result"]
    end

    D -.-> |"Displays Status"| E
    A -.-> |"Review & Apply"| J
    A -.-> |"Review & Apply"| K
```

**Sources:**
- [frontend/src/pages/ImportPage.tsx:11-17]() (ImportDocumentDetail definition)
- [frontend/src/pages/ImportPage.tsx:161-180]() (loadList implementation)
- [frontend/src/pages/ImportPage.tsx:49-151]() (ImportPage component logic)

## Proposal Generation & Application

Once a document is in the `done` state, users can review the extracted knowledge. The system generates two types of proposals based on the document content.

### WorldBook & StoryMemory Proposals
The proposals are stored as JSON blobs in the `ImportDocumentDetail`. The frontend provides a summary view using the `ProposalPreview` type to show sample titles and keys before the user commits to applying them.

| Feature | Description |
| :--- | :--- |
| **WorldBook Proposal** | Extracts "entries", "items", or "worldbook_entries". Includes titles/names and descriptions. |
| **StoryMemory Proposal** | Extracts "memories", "items", or "records". Focuses on plot-relevant events. |

### Application Logic
Proposals can only be applied when the document status is `done`. The `getImportProposalDisabledReason` function enforces this constraint, preventing users from applying incomplete or failed extractions.

**Sources:**
- [frontend/src/pages/ImportPage.tsx:84-127]() (Proposal summary logic)
- [frontend/src/pages/importState.ts:78-87]() (getImportProposalDisabledReason implementation)
- [frontend/src/pages/ImportPage.tsx:147-150]() (Usage of disabled reason in UI)

## LLM Configuration for Ingestion

Ingestion and proposal generation rely on the project's LLM configuration. The `LlmPresetPanel` and its associated state management ensure that the background tasks have access to valid credentials and models.

### Connection State Pipeline
The system validates the connection through a lifecycle:
1.  **Missing Profile**: No `LLMProfile` is bound to the module.
2.  **Provider Mismatch**: The profile provider (e.g., `openai`) does not match the task's required provider.
3.  **Missing Key**: Profile is bound but no API key is stored.
4.  **Ready**: Connection is validated and can be used for ingestion tasks.

```mermaid
graph LR
    subgraph "Code Entities"
        P["LLMProfile"]
        S["deriveLlmModuleAccessState"]
        D["describeModelListState"]
    end

    P --> |"Inputs"| S
    S --> |"Stage: missing_profile"| B["Block Ingest"]
    S --> |"Stage: provider_mismatch"| B
    S --> |"Stage: ready"| C["Allow Ingest"]
    
    C --> D
    D --> |"Result"| R["Remote Model List"]
```

**Sources:**
- [frontend/src/components/prompts/llmConnectionState.ts:5-14]() (LlmModuleAccessState type)
- [frontend/src/components/prompts/llmConnectionState.ts:45-90]() (deriveLlmModuleAccessState logic)
- [frontend/src/components/prompts/LlmPresetPanel.tsx:147-160]() (Max tokens and context window hints)

## Polling Strategy

The `ImportPage` implements a polling strategy to provide real-time updates without taxing the server excessively.

- **Active Polling**: Occurs when a document is in `queued` or `running` status.
- **Stall Detection**: If a document has not been updated for 5 minutes (based on `updated_at`), it is flagged as `isPollingStalled`.
- **Request Guarding**: The `createRequestSeqGuard` is used to prevent race conditions where an older polling response might overwrite newer data if it arrives late.

**Sources:**
- [frontend/src/pages/ImportPage.tsx:132-146]() (Polling and stall detection logic)
- [frontend/src/pages/ImportPage.tsx:74-75]() (Sequence guard initialization)
- [frontend/src/pages/ImportPage.tsx:163-178]() (Sequence validation in loadList)

---

# Page: Numeric Tables & AI Updates

# Numeric Tables & AI Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/app/services/table_ai_update_service.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts

</details>



This page details the implementation of the numeric table system in Ai-Novel, which provides a structured, schema-enforced environment for tracking quantitative or categorical data (e.g., character attributes, inventory, or plot flags). It also covers the `table_ai_update_service`, which automates table updates based on chapter content using LLMs.

## ProjectTable Model & Schema Enforcement

The system uses a strict schema-first approach to data management. Tables are defined by the `ProjectTable` model, and individual entries are stored in the `ProjectTableRow` model.

### Data Structures

*   **ProjectTable**: Represents the table definition, including a `table_key` (unique within a project) and a `schema_json` field [backend/app/models/project_table.py:1-40]().
*   **ProjectTableRow**: Stores the actual data for each row in `data_json` [backend/app/models/project_table.py:42-80]().

### Schema Validation Logic
The backend enforces schema integrity through several private utility functions in the table routes:
1.  **`_normalize_schema`**: Validates the schema object, ensuring a `version` (defaulting to 1) and a valid list of `columns`. It checks that column keys are alphanumeric and types are within the allowed set [backend/app/api/routes/tables.py:44-86]().
2.  **`_validate_row_data`**: Compares incoming row data against the table's schema. It performs type checking for `string`, `number`, `boolean`, `md`, and `json` types, and enforces `required` field constraints [backend/app/api/routes/tables.py:89-149]().

### Allowed Column Types
| Type | Description | Validation Rule |
| :--- | :--- | :--- |
| `string` | Plain text | Must be a JSON string. |
| `number` | Numeric values | Must be an int or float; converted to float for storage. |
| `boolean` | True/False | Must be a JSON boolean. |
| `md` | Markdown text | Treated as string but rendered as Markdown in UI. |
| `json` | Structured data | Must be a serializable JSON object/array. |

Sources: [backend/app/models/project_table.py:1-80](), [backend/app/api/routes/tables.py:22-149]()

## Data Flow: Table Update Lifecycle

The following diagram illustrates the flow from a user request to update a table's schema or data, including the validation layers.

**Diagram: Table Data & Schema Write Flow**
```mermaid
graph TD
    User["User/Client"] -- "POST /api/projects/{id}/tables" --> Route["tables.py: router.post"]
    Route -- "Validates Keys" --> RE["_TABLE_KEY_RE / _COLUMN_KEY_RE"]
    Route -- "Normalizes" --> Norm["_normalize_schema"]
    Norm -- "Checks Types" --> Types["_ALLOWED_TYPES"]
    
    User -- "POST /api/.../rows" --> RowRoute["tables.py: create_row"]
    RowRoute -- "Enforce Schema" --> Val["_validate_row_data"]
    Val -- "Fail-Closed" --> DB[("SQLAlchemy: ProjectTableRow")]
    
    subgraph "Validation Logic"
        Norm
        Val
        RE
    end
```
Sources: [backend/app/api/routes/tables.py:20-150]()

## Table AI Update Service

The `table_ai_update_service.py` handles the "Natural Language to Structured Data" bridge. It allows the AI to read a chapter and propose updates (upserts or deletes) to specific numeric tables.

### Key Components

*   **`TABLE_AI_UPDATE_KIND`**: A specific task key (`table_ai_update`) used to resolve LLM configurations and presets [backend/app/services/table_ai_update_service.py:41-41]().
*   **`build_table_ai_update_prompt_v1`**: Constructs the system and user prompts. It includes the table schema, existing rows (limited to 80), and the chapter content (truncated to 16,000 characters) [backend/app/services/table_ai_update_service.py:151-210]().
*   **Fail-Closed Schema Checks**: The service verifies that the AI's proposed `ops` (operations) match the current `schema_version`. If the table schema has changed since the task was queued, the update is rejected to prevent data corruption.

### LLM Call Resolution
The service attempts to resolve the LLM configuration in a specific order:
1.  Check for a task-specific preset (`TABLE_AI_UPDATE_KIND`) [backend/app/services/table_ai_update_service.py:63-76]().
2.  Fallback to the project's main `LLMPreset` [backend/app/services/table_ai_update_service.py:81-88]().

### AI Update Workflow
1.  **Extraction**: The AI identifies changes in state (e.g., "Health dropped to 50") from the chapter text.
2.  **JSON Output**: The AI must return a `table_update_v1` JSON object containing an `ops` array [backend/app/services/table_ai_update_service.py:195-202]().
3.  **Repair & Parse**: The service uses `repair_json_once` and `extract_json_value` to handle malformed LLM outputs [backend/app/services/table_ai_update_service.py:22-34]().
4.  **Proposal**: Changes are not applied immediately; they are sent to `propose_project_table_change_set` for review [backend/app/services/table_ai_update_service.py:33-33]().

Sources: [backend/app/services/table_ai_update_service.py:1-210]()

## LLM Connection & Access State

On the frontend, table updates and other AI tasks rely on the `LlmPresetPanel` and its associated state logic to ensure the selected profile is compatible with the task.

### Access State Stages
The `deriveLlmModuleAccessState` function determines if a task can proceed based on the profile status:
*   `missing_profile`: No `LLMProfile` is bound to the task or project.
*   `missing_key`: A profile is selected but lacks an API key.
*   `provider_mismatch`: The profile's provider (e.g., `anthropic`) does not match the module's requirements.
*   `ready`: All checks pass, and the remote can be queried.

**Diagram: LLM Access State Machine**
```mermaid
graph LR
    Start["deriveLlmModuleAccessState"] --> P{Profile Bound?}
    P -- "No" --> MP["stage: missing_profile"]
    P -- "Yes" --> M{Provider Match?}
    M -- "No" --> PM["stage: provider_mismatch"]
    M -- "Yes" --> K{Has API Key?}
    K -- "No" --> MK["stage: missing_key"]
    K -- "Yes" --> R["stage: ready (tone: success)"]
```
Sources: [frontend/src/components/prompts/llmConnectionState.ts:45-90](), [frontend/src/components/prompts/LlmPresetPanel.tsx:5-19]()

## Implementation Details: Schema Version Tracking

To prevent race conditions during AI updates, the system tracks `schema_version`.

1.  **Schema Update**: When a table's schema is modified via `PUT /api/projects/{id}/tables/{table_id}`, the `schema_version` is incremented [backend/app/api/routes/tables.py:46-54]().
2.  **Task Queuing**: When an AI update task is scheduled, the current `schema_version` is captured.
3.  **Execution Check**: During the background execution in `table_ai_update_service`, the service compares the captured version with the database's current version. If they differ, the task fails safely to avoid applying data to an incompatible schema.

Sources: [backend/app/api/routes/tables.py:152-168](), [backend/app/services/table_ai_update_service.py:151-160]()

---

# Page: Search, Export & Glossary

# Search, Export & Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/search_index_service.py
- frontend/src/pages/SearchPage.tsx

</details>



This section details the information retrieval and data portability systems of Ai-Novel. It covers the full-text search (FTS) infrastructure, the glossary term management system, and the project-wide data export mechanisms.

## Search Index Service

The system implements a unified search interface that aggregates data from multiple entity types into a single `SearchDocument` model. This allows for cross-entity querying without complex joins across the entire schema.

### Searchable Entity Types
The `search_index_service` indexes the following entities:
*   **Chapter**: Title and full content [backend/app/services/search_index_service.py:230-239]().
*   **Outline**: Content from the project's outline [backend/app/services/search_index_service.py:241-250]().
*   **World Book**: Entries, including titles and descriptions [backend/app/services/search_index_service.py:252-262]().
*   **Character**: Character names and descriptions [backend/app/services/search_index_service.py:264-274]().
*   **Story Memory**: Chapter summaries and plot points [backend/app/services/search_index_service.py:276-286]().
*   **Structured Memory**: Entities, Relations, and Evidence [backend/app/services/search_index_service.py:313-357]().
*   **Numeric Tables**: Data rows from `ProjectTableRow` [backend/app/services/search_index_service.py:298-311]().

### Implementation & FTS
The service uses a dual-storage strategy:
1.  **Relational Storage**: The `SearchDocument` model stores the normalized text, source IDs, and metadata [backend/app/models/search_index.py:10-25]().
2.  **SQLite FTS5**: When running on SQLite, the system creates a virtual table `search_index` using the FTS5 extension for high-performance full-text indexing [backend/app/services/search_index_service.py:113-114]().

The `upsert_search_document` function handles the synchronization between the ORM and the FTS virtual table. Because FTS5 external content tables require the previous values for deletion/updates, the service performs a `delete` with old values before inserting new ones [backend/app/services/search_index_service.py:190-192]().

### Data Flow: Indexing and Retrieval

```mermaid
graph TD
    subgraph "Entity Update Triggers"
        A["Chapter/Outline/Character Save"] --> B["upsert_search_document"]
        C["Chapter/Outline/Character Delete"] --> D["delete_search_document"]
    end

    subgraph "Search Service (search_index_service.py)"
        B --> E{"FTS Enabled?"}
        E -- "Yes (SQLite FTS5)" --> F["INSERT INTO search_index"]
        E -- "No" --> G["Update SearchDocument Table"]
        
        H["query_search_index"] --> I{"Use FTS?"}
        I -- "Yes" --> J["SELECT ... FROM search_index WHERE content MATCH :q"]
        I -- "No" --> K["SELECT ... FROM SearchDocument WHERE content LIKE :q"]
    end

    subgraph "Frontend (SearchPage.tsx)"
        L["SearchPage UI"] --> M["apiJson('/api/projects/:id/search/query')"]
        M --> H
    end
```
**Sources:** [backend/app/services/search_index_service.py:132-194](), [backend/app/services/search_index_service.py:440-520](), [frontend/src/pages/SearchPage.tsx:69-105]()

---

## Glossary & Term Management

The Glossary system allows users to define specific terminology, name translations, or stylistic rules that the LLM should adhere to during generation.

### Glossary Rebuild Process
The glossary is not just a static list; it can be "rebuilt" to extract terms from existing content or synchronize with the World Book.
*   **Task Execution**: Rebuilding is handled as a `ProjectTask` via `rebuild_project_glossary_task` [backend/app/services/search_index_service.py:408-415]().
*   **Storage**: Terms are stored in the `ProjectGlossary` model.

### Term Extraction
When rebuilding, the system iterates through the Project's World Book entries and Chapters to identify recurring keywords and definitions, populating the search index specifically for glossary-type lookups [backend/app/services/search_index_service.py:365-375]().

**Sources:** [backend/app/services/search_index_service.py:365-438](), [backend/app/models/search_index.py:10-25]()

---

## Project Export

Ai-Novel supports exporting entire projects into a portable "Project Bundle."

### Export Formats
1.  **JSON Bundle**: A comprehensive export of the `Project` model and all related entities (Chapters, Outlines, WorldBook, etc.) into a single JSON file. This is intended for backup and migration between instances.
2.  **Markdown Archive**: A zip file containing all chapters as individual `.md` files, organized by their sequence in the story.

### Export Logic
The export logic resides in the backend services, ensuring that sensitive data (like API keys in LLM profiles) is redacted before the bundle is generated. The frontend provides a `ProjectExportModal` (referenced in project management flows) to trigger these background tasks.

**Sources:** [backend/app/services/search_index_service.py:223-230](), [frontend/src/pages/SearchPage.tsx:145-200]()

---

## SearchPage UI

The `SearchPage` component provides a centralized interface for querying the project's indexed data.

### Key Features
*   **Source Filtering**: Users can toggle specific sources (e.g., only search within "Chapters" or "World Book") [frontend/src/pages/SearchPage.tsx:26-37]().
*   **Infinite Scroll**: Results are paginated using `next_offset` provided by the backend [frontend/src/pages/SearchPage.tsx:78-92]().
*   **Smart Jump**: Depending on the `source_type` of the search result, the `jump` function navigates the user to the correct sub-page (e.g., `WritingPage` for chapters, `WorldBookPage` for entries) [frontend/src/pages/SearchPage.tsx:161-199]().

### UI-to-Code Mapping

| UI Element | Code Entity | Description |
| :--- | :--- | :--- |
| Search Input | `setQuery` | Updates the query string state [frontend/src/pages/SearchPage.tsx:56]() |
| Source Checkboxes | `SOURCE_OPTIONS` | Map of internal keys to UI labels [frontend/src/pages/SearchPage.tsx:26-37]() |
| Result Snippet | `SearchItem.snippet` | Highlighted text fragment from the index [frontend/src/pages/SearchPage.tsx:14]() |
| Jump Button | `jump(it)` | Logic to resolve internal routing based on `source_id` [frontend/src/pages/SearchPage.tsx:161]() |

```mermaid
graph LR
    subgraph "SearchPage.tsx (Frontend)"
        UI["SearchPage Component"] -- "1. query + sources" --> API["apiJson POST"]
        API -- "3. SearchItem[]" --> UI
    end

    subgraph "Backend API (router.py)"
        API -- "2. JSON Payload" --> SR["search_query_endpoint"]
        SR --> SVC["query_search_index"]
    end

    subgraph "Data Access"
        SVC -- "FTS Query" --> DB[("search_index (SQLite)")]
        SVC -- "Metadata Lookup" --> SD[("SearchDocument (SQL)")]
    end
```
**Sources:** [frontend/src/pages/SearchPage.tsx:10-24](), [frontend/src/pages/SearchPage.tsx:161-199](), [backend/app/services/search_index_service.py:440-460]()

---

# Page: Task Center & Observability

# Task Center & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/auth.py
- backend/app/services/project_task_runtime_view_service.py
- backend/app/services/user_activity_service.py
- backend/tests/test_admin_user_stats.py
- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx
- frontend/src/pages/taskCenter/TaskCenterPageSections.tsx
- frontend/src/pages/taskCenter/taskCenterCopy.ts
- frontend/src/pages/taskCenter/taskCenterModels.ts
- frontend/src/pages/taskCenter/useTaskCenterPageState.ts
- frontend/src/pages/worldbook/WorldBookPageSections.tsx
- frontend/src/pages/worldbook/useWorldBookPageState.ts
- frontend/src/pages/worldbook/worldbookCopy.test.ts

</details>



The **Task Center** is the central diagnostic and monitoring hub for the Ai-Novel system. It provides real-time visibility into background operations, including memory updates, project-level batch jobs, and system health. It bridges the gap between high-level user actions (like "Generate 50 Chapters") and the underlying execution state.

## Overview of Observability Components

The system's observability is split into three primary layers:
1.  **System Health & Infrastructure**: Monitoring the task queue backends (RQ vs. Inline) and Redis connectivity [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:49-96]().
2.  **Task & Runtime Tracking**: Granular tracking of `ProjectTask` execution, including step-by-step timelines, checkpoints, and artifact links [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:14-67]().
3.  **User Activity & Analytics**: Admin-level insights into user engagement, generation usage, and online status [backend/app/services/user_activity_service.py:76-128]().

### Task Center Architecture

The `TaskCenterPage` organizes tasks into three distinct categories to simplify debugging:

| Category | Description | Source Entities |
| :--- | :--- | :--- |
| **Change Sets** | Proposals for updating the Story or Structured Memory. | `MemoryChangeSet` |
| **Memory Tasks** | Background jobs specifically for memory maintenance. | `MemoryTask` |
| **Project Tasks** | Long-running workflow tasks (Batch Gen, World Book Auto-Update). | `ProjectTask` |

**Sources:** [frontend/src/pages/TaskCenterPage.tsx:38-42](), [frontend/src/pages/taskCenter/taskCenterModels.ts:63-67]()

---

## Project Task Runtime & Monitoring

For long-running operations like batch chapter generation, the system maintains a `ProjectTaskRuntime` object. This provides a "flight recorder" view of the task's lifecycle, allowing users to inspect exactly where a process stalled or failed.

### Runtime Data Structure
The runtime object tracks four key dimensions of a task:
*   **Timeline**: A chronological log of events and state transitions [frontend/src/pages/taskCenter/taskCenterModels.ts:162-166]().
*   **Checkpoints**: Snapshots of progress (completed/failed/skipped counts) used for recovery [frontend/src/pages/taskCenter/taskCenterModels.ts:128-135]().
*   **Steps**: Granular status of individual sub-tasks (e.g., specific chapter numbers) [frontend/src/pages/taskCenter/taskCenterModels.ts:168-172]().
*   **Artifacts**: Links to generated outputs, such as `generation_run` records [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:160-165]().

### Interactive Controls
The `ProjectTaskRuntimePanel` provides administrative controls to manage active batch jobs:
*   **Pause/Resume**: Stop execution at the next checkpoint or resume from a paused state [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:81-102]().
*   **Retry/Skip**: Selectively handle failed batch items (chapters) without restarting the entire task [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:103-124]().
*   **Cancel**: Hard stop of the task and cleanup [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:125-135]().

For details on the data model and reconciliation logic, see **[Project Task Runtime & Monitoring](#9.1)**.

**Sources:** [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:1-165](), [frontend/src/pages/taskCenter/taskCenterModels.ts:128-172]()

---

## User Activity & Usage Statistics

The system tracks user engagement and resource consumption through a throttled activity service. This data is aggregated in the Admin Dashboard to provide a global view of system utilization.

### Activity Tracking Lifecycle
To prevent database bottlenecks, the `touch_user_activity` service utilizes an in-memory `_TOUCH_CACHE` [backend/app/services/user_activity_service.py:12-15](). Activity is only persisted to the `UserActivityStat` table if a minimum interval (default 30s) has passed since the last update [backend/app/services/user_activity_service.py:48-57]().

### System Observability Flow

The following diagram illustrates how user requests translate into observability data and task records.

Title: User Activity and Task Monitoring Flow
```mermaid
graph TD
    User["User Client"] -- "API Request" --> FastAPI["FastAPI App"]
    
    subgraph "Observability Tier"
        FastAPI -- "touch_user_activity()" --> Cache["_TOUCH_CACHE (In-Memory)"]
        Cache -- "Interval > 30s" --> DB_Stat["UserActivityStat (DB)"]
        FastAPI -- "bump_usage()" --> DB_Usage["UserUsageStat (DB)"]
    end
    
    subgraph "Task Execution Tier"
        FastAPI -- "Trigger Task" --> PT["ProjectTask (DB)"]
        PT -- "Runtime Updates" --> PTR["ProjectTaskRuntime (JSON)"]
        PTR -- "Artifacts" --> GR["GenerationRun (DB)"]
    end
    
    Admin["Admin Dashboard"] -- "Query Stats" --> DB_Stat
    Admin -- "Query Stats" --> DB_Usage
    TaskCenter["Task Center UI"] -- "Watch SSE/Poll" --> PTR
```

For details on the admin dashboard and usage aggregation, see **[User Activity & Usage Statistics](#9.2)**.

**Sources:** [backend/app/services/user_activity_service.py:60-128](), [backend/tests/test_admin_user_stats.py:133-159]()

---

## Observability in Specific Modules

### World Book Auto-Update Monitoring
The World Book system includes a dedicated observability section to track the status of its auto-update tasks. It displays the `kind`, `status`, and `request_id` of the latest maintenance task, with direct links to the Task Center for deep inspection [frontend/src/pages/worldbook/WorldBookPageSections.tsx:156-189]().

### Memory Change Set Auditing
Every change proposed to the story's structured memory is tracked as a `MemoryChangeSet`. The Task Center allows developers to view the `summary_md` and current status (`proposed`, `applied`, `failed`) of these changes to audit the AI's reasoning [frontend/src/pages/taskCenter/taskCenterModels.ts:3-13](), [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:144-185]().

**Sources:** [frontend/src/pages/worldbook/WorldBookPageSections.tsx:106-149](), [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:144-185]()

---

# Page: Project Task Runtime & Monitoring

# Project Task Runtime & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/project_task_runtime_service.py
- backend/app/services/project_task_runtime_view_service.py
- backend/app/utils/sse_response.py
- backend/tests/test_project_task_runtime_reconcile.py
- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx

</details>



The Project Task Runtime system provides real-time observability and control over background operations, specifically focusing on complex, long-running processes like batch chapter generation and automated project updates. It bridges the gap between the static `ProjectTask` database record and the live execution state by aggregating discrete `ProjectTaskEvent` records into a unified runtime view.

## ProjectTaskRuntime Data Model

The `ProjectTaskRuntime` is a transient data structure constructed by the backend to represent the full lifecycle of a task. It is not stored as a single blob but is reconstructed from the task's event stream.

### Runtime Structure
The runtime view aggregates several key components:
*   **Timeline**: A chronological list of all events (`ProjectTaskEvent`) associated with the task [backend/app/services/project_task_runtime_view_service.py:122-149]().
*   **Checkpoints**: Snapshots of the task state at specific milestones, allowing for recovery or inspection of intermediate data [backend/app/services/project_task_runtime_view_service.py:151-159]().
*   **Steps**: Granular tracking of individual units of work within a task (e.g., specific chapters in a batch) [backend/app/services/project_task_runtime_view_service.py:164-190]().
*   **Artifacts**: Links to generated data, such as `GenerationRun` IDs or external request IDs [backend/app/services/project_task_runtime_view_service.py:192-205]().
*   **Batch**: If the task is a `BatchGenerationTask`, this includes the status and progress of every individual item in the batch [backend/app/services/project_task_runtime_view_service.py:81-103]().

### Data Flow: Event to Runtime View
The `build_project_task_runtime_view` function serves as the primary engine for this transformation.

**Runtime Construction Logic**
| Component | Logic Source | Description |
| :--- | :--- | :--- |
| **Event Normalization** | `_normalize_step` | Extracts `request_id` and standardizes step metadata [backend/app/services/project_task_runtime_view_service.py:31-38](). |
| **Timeline Assembly** | `build_project_task_runtime_view` | Iterates through events, extracting `checkpoint`, `step`, and `error` payloads [backend/app/services/project_task_runtime_view_service.py:128-149](). |
| **Batch Linking** | `_load_linked_batch_payload` | Queries `BatchGenerationTaskItem` records if the task parameters include a `batch_task_id` [backend/app/services/project_task_runtime_view_service.py:81-103](). |

**Sources:** [backend/app/services/project_task_runtime_view_service.py:1-205](), [frontend/src/services/projectTaskRuntime.ts:1-50]()

## Monitoring & Lifecycle Management

The system uses a watchdog and heartbeat mechanism to ensure that the "Running" status in the UI accurately reflects the backend worker state.

### Heartbeat & Watchdog
*   **Heartbeat**: Active workers periodically call `touch_project_task_heartbeat` to update the `heartbeat_at` timestamp [backend/app/services/project_task_runtime_service.py:64-76]().
*   **Watchdog**: A background thread runs `reconcile_project_tasks_once` to identify tasks that have stopped sending heartbeats [backend/app/services/project_task_runtime_service.py:110-120]().
*   **Timeout**: If a task's heartbeat is older than the `stale_running_timeout_seconds` (default 120s), the watchdog marks it as `failed` with the code `PROJECT_TASK_HEARTBEAT_TIMEOUT` [backend/app/services/project_task_runtime_service.py:142-153]().

### System Reconciliation Diagram
This diagram shows how the `ProjectTaskWatchdog` interacts with the database to maintain runtime integrity.

```mermaid
graph TD
    subgraph "Background Services"
        WD["ProjectTaskWatchdog"]
        HB["ProjectTaskHeartbeatHandle"]
    end

    subgraph "Database Space"
        PT["ProjectTask Table"]
        PTE["ProjectTaskEvent Table"]
    end

    HB -- "touch_project_task_heartbeat()" --> PT
    WD -- "reconcile_project_tasks_once()" --> PT
    PT -- "Heartbeat Stale?" --> F["Mark Status: failed"]
    F -- "append_project_task_event()" --> PTE
```
**Sources:** [backend/app/services/project_task_runtime_service.py:64-166](), [backend/tests/test_project_task_runtime_reconcile.py:87-119]()

## ProjectTaskRuntimePanel Component

The `ProjectTaskRuntimePanel` is the primary UI component for monitoring task execution within the Task Center. It provides real-time status updates and administrative controls.

### Batch Control Actions
The panel exposes several actions for managing `BatchGenerationTask` execution:
*   **Pause**: Sets `pause_requested` on the batch task [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:29]().
*   **Resume**: Clears pause flags if no items are currently failed [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:30]().
*   **Retry Failed**: Re-queues only the items with a `failed` status [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:31]().
*   **Skip Failed**: Marks failed items as `skipped` to allow the batch to proceed [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:32]().
*   **Cancel**: Sets `cancel_requested` to terminate the entire batch [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:33-35]().

### UI Formatting Utilities
The component relies on specialized formatters to render the complex runtime state:
*   `formatRuntimeTimelineStep`: Converts raw step metadata into human-readable descriptions [frontend/src/pages/taskCenter/taskCenterModels.ts:10]().
*   `formatRuntimeBatchProgress`: Displays completion ratios (e.g., "12/50") [frontend/src/pages/taskCenter/taskCenterModels.ts:7]().
*   `formatRuntimeBatchItemSummary`: Summarizes individual chapter status and attempt counts [frontend/src/pages/taskCenter/taskCenterModels.ts:6]().

**Sources:** [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:14-158](), [frontend/src/pages/taskCenter/taskCenterModels.ts:1-12]()

## Timeline Event Types

The runtime timeline is composed of specific event types that indicate state transitions or significant actions.

| Event Type | Source | Description |
| :--- | :--- | :--- |
| `start` | `sse_start` | Initial event when a task moves from `queued` to `running` [backend/app/utils/sse_response.py:32-39](). |
| `progress` | `sse_progress` | Periodic update containing percentage and status message [backend/app/utils/sse_response.py:42-52](). |
| `timeout` | `reconcile_project_tasks_once` | Emitted by the watchdog when a heartbeat fails [backend/app/services/project_task_runtime_service.py:157](). |
| `reconcile` | `reconcile_project_tasks_once` | Emitted when an orphan `queued` task is re-inserted into the queue [backend/app/services/project_task_runtime_service.py:202-205](). |
| `checkpoint` | Generation Pipeline | Contains a snapshot of the `GenerationRun` state for recovery [backend/app/services/project_task_runtime_view_service.py:151-159](). |

### Runtime View Generation Logic
The relationship between API calls and the construction of the runtime view is mapped below.

```mermaid
sequenceDiagram
    participant UI as ProjectTaskRuntimePanel
    participant API as project_task_runtime_view_service
    participant DB as SQLAlchemy Session

    UI->>API: build_project_task_runtime_view(task_id)
    API->>DB: get(ProjectTask, task_id)
    API->>DB: select(ProjectTaskEvent).where(task_id)
    API->>API: _load_linked_batch_payload()
    DB-->>API: BatchGenerationTask + Items
    API->>API: Iterative Timeline Construction
    API-->>UI: ProjectTaskRuntime Object (JSON)
```
**Sources:** [backend/app/services/project_task_runtime_view_service.py:106-205](), [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:58-66]()

---

# Page: User Activity & Usage Statistics

# User Activity & Usage Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py
- backend/app/api/routes/auth.py
- backend/app/models/generation_run.py
- backend/app/models/user_activity_stat.py
- backend/app/models/user_usage_stat.py
- backend/app/services/run_store.py
- backend/app/services/user_activity_service.py
- backend/tests/test_admin_user_stats.py
- frontend/src/pages/AdminUsersPage.tsx

</details>



This page details the implementation of user activity tracking and generation usage statistics. The system employs a multi-tiered approach—utilizing an in-memory cache to throttle database writes for frequent activity ("touching") while maintaining persistent counters for LLM generation usage. These statistics power the administrative dashboard and system observability.

## Activity Tracking & Throttling

To minimize database overhead from high-frequency API requests, the system implements a "touch" mechanism. Every authenticated request triggers a potential update to the user's "last seen" status, but this is throttled by both a memory-level cache and a database-level timestamp check.

### Throttling Logic
The `touch_user_activity` function handles the lifecycle of an activity update:
1.  **Memory Cache Check**: It first checks `_TOUCH_CACHE` (a global dictionary) to see if the user has been "touched" within the `min_interval_seconds` (defaulting to 30 seconds via `settings.auth_activity_touch_interval_seconds`) [[backend/app/services/user_activity_service.py:76-95]]().
2.  **Memory Management**: If the cache exceeds 20,000 entries, it trims the oldest 5,000 entries to prevent memory leaks in long-running worker processes [[backend/app/services/user_activity_service.py:66-70]]().
3.  **Database Persistence**: If the memory cache allows the update, the system attempts to update the `UserActivityStat` model in the database [[backend/app/services/user_activity_service.py:103-115]](). It performs a final server-side check against the stored `last_seen_at` timestamp before committing the transaction [[backend/app/services/user_activity_service.py:119-128]]().

### Data Flow: Request to Activity Stat
The following diagram illustrates how a standard API request flows through the activity service to update the database.

**User Activity "Touch" Pipeline**
```mermaid
sequenceDiagram
    participant R as FastAPI Middleware/Route
    participant S as user_activity_service
    participant C as _TOUCH_CACHE (Memory)
    participant DB as UserActivityStat (SQL)

    R->>S: touch_user_activity(user_id, path, method)
    S->>C: _cache_allows_touch?
    alt Interval not met
        C-->>S: False
        S-->>R: Return (No DB write)
    else Interval met
        C-->>S: True
        S->>DB: Fetch UserActivityStat
        alt Row exists
            S->>DB: Update last_seen_at & metadata
        else New User
            S->>DB: Create UserActivityStat row
        end
        S->>DB: commit()
    end
```
Sources: [[backend/app/services/user_activity_service.py:76-128]](), [[backend/app/models/user_activity_stat.py:12-26]]()

## Usage Statistics Models

Usage tracking is split into two primary models to separate transient activity from cumulative resource consumption.

### UserActivityStat
Stores the most recent interaction metadata for a user.
*   **Fields**: `last_seen_at`, `last_seen_path`, `last_seen_method`, and `last_seen_status` [[backend/app/models/user_activity_stat.py:15-26]]().
*   **Indexing**: Indexed by `last_seen_at` to facilitate "online user" queries [[backend/app/models/user_activity_stat.py:29]]().

### UserUsageStat
Stores cumulative counters for AI generation activities.
*   **Fields**: `total_generation_calls`, `total_generation_error_calls`, and `total_generated_chars` [[backend/app/models/user_usage_stat.py:15-25]]().
*   **Updates**: Updated via `bump_user_generation_usage` whenever a `GenerationRun` is completed [[backend/app/services/run_store.py:70-75]]().

### Usage Update Lifecycle
When an LLM generation completes, the `run_store` service ensures both the audit trail and the usage counters are updated atomically.

**Generation Usage Increment**
```mermaid
graph TD
    subgraph "run_store.py"
        WR["write_generation_run()"]
    end

    subgraph "user_usage_service.py"
        BU["bump_user_generation_usage()"]
    end

    subgraph "Database Entities"
        GR[("GenerationRun Table")]
        UUS[("UserUsageStat Table")]
    end

    WR -->|1. Create Audit| GR
    WR -->|2. Call| BU
    BU -->|3. Atomic Increment| UUS
    
    style WR stroke-dasharray: 5 5
```
Sources: [[backend/app/services/run_store.py:22-87]](), [[backend/app/models/user_usage_stat.py:12-26]]()

## Administrative Dashboard

The `AdminUsersPage` provides a comprehensive view of system usage and user behavior. It aggregates data from the `User`, `UserActivityStat`, and `UserUsageStat` tables.

### Global Aggregate Statistics
The admin API returns a `summary` object containing system-wide totals:
*   `total_online_users`: Calculated based on users seen within the `AUTH_ONLINE_WINDOW_SECONDS` (default 300s) [[backend/.env.example:24]](), [[backend/tests/test_admin_user_stats.py:148]]().
*   `total_generation_calls` & `total_generated_chars`: Global sums across all `UserUsageStat` entries [[backend/tests/test_admin_user_stats.py:149-150]]().

### Pagination and Filtering
The user list uses **keyset pagination** (cursor-based) to handle large user bases efficiently.
*   **Query Parameters**: Supports `limit`, `cursor`, `q` (search by ID/email/display name), and `online_only` [[frontend/src/pages/AdminUsersPage.tsx:155-162]]().
*   **Keyset Strategy**: The `next_cursor` is typically the ID of the last user in the current page, ensuring stable results even as new users register [[backend/tests/test_admin_user_stats.py:175-182]]().

### Implementation Details

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Online Calculation** | `AdminUserActivity.online` | `true` if `last_seen_at` is within the online window [[frontend/src/pages/AdminUsersPage.tsx:13]](). |
| **Usage Increment** | `bump_user_generation_usage` | Increments counters and handles potential `IntegrityError` race conditions during first-time stat creation [[backend/app/services/run_store.py:70-83]](). |
| **Database Migration** | `64ef818ef343` | Alembic migration that backfills `UserUsageStat` from existing `GenerationRun` records [[backend/alembic/versions/64ef818ef343_add_admin_user_stats_tables.py:21-50]](). |
| **Frontend State** | `useMemo` & `useState` | Manages `cursorHistory` for back/forward navigation and `rowBusy` for UI optimistic locking during admin actions [[frontend/src/pages/AdminUsersPage.tsx:92-101]](). |

Sources: [[backend/app/api/routes/auth.py:14-28]](), [[frontend/src/pages/AdminUsersPage.tsx:87-130]](), [[backend/tests/test_admin_user_stats.py:133-159]]()

---

# Page: Testing & Quality Gates

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/requirements-dev.txt
- backend/ruff.toml
- backend/scripts/run_quality_gate.py
- backend/tests/test_chapter_generate_stream_keepalive.py
- backend/tests/test_chapters_meta_contract.py
- backend/tests/test_gate_runner.py
- backend/tests/test_rbac_project_memberships.py
- backend/tests/test_sqlite_datetime_compat.py
- frontend/src/components/writing/ChapterListPanel.tsx
- frontend/src/components/writing/ChapterVirtualList.tsx
- frontend/src/components/writing/chapterVirtualList.test.ts

</details>



The Ai-Novel codebase implements a multi-layered testing strategy designed to ensure reliability across its FastAPI backend and React frontend. The suite includes 142 backend tests covering API contracts, RBAC, and database compatibility, alongside frontend unit tests for complex UI logic like virtualized lists and state models.

## Backend Testing Infrastructure

The backend test suite leverages `unittest` and `FastAPI.testclient` to validate the system. A critical component of this infrastructure is the use of an in-memory SQLite database for rapid test execution, which requires specific handling for cross-database compatibility (e.g., datetime normalization).

### Key Backend Testing Components
*   **In-Memory Database**: Tests utilize `sqlite:///:memory:` with a `StaticPool` to ensure a clean state for every test case [backend/tests/test_rbac_project_memberships.py:56-60]().
*   **Datetime Compatibility**: Because SQLite stores datetimes as strings, the suite includes explicit checks to ensure `SQLAlchemy` models correctly normalize these to UTC `timezone` objects [backend/tests/test_sqlite_datetime_compat.py:51-64]().
*   **SSE & Keepalives**: Specialized tests validate that long-running LLM calls emit heartbeats via `stream_blocking_call_with_heartbeat` to prevent proxy timeouts [backend/tests/test_chapter_generate_stream_keepalive.py:10-29]().
*   **RBAC Validation**: Tests simulate different user roles (`owner`, `editor`, `viewer`) using a custom middleware to verify that permissions are strictly enforced across project and chapter endpoints [backend/tests/test_rbac_project_memberships.py:26-51]().

For details, see [Backend Test Patterns](#10.1).

### System Integration Diagram
The following diagram illustrates how the test environment bridges natural language requirements to code entities.

**Test Environment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Only editors can write"]
        R2["Keep connection alive"]
        R3["Consistent timestamps"]
    end

    subgraph "Code Entity Space"
        E1["TestProjectMembershipRbac"]
        E2["stream_blocking_call_with_heartbeat"]
        E3["TestSQLiteDatetimeCompat"]
        
        M1["ProjectMembership"]
        M2["sse_heartbeat"]
        M3["utc_now"]
    end

    R1 -.-> E1
    E1 --> M1
    R2 -.-> E2
    E2 --> M2
    R3 -.-> E3
    E3 --> M3
```
Sources: [backend/tests/test_rbac_project_memberships.py:54-55](), [backend/tests/test_chapter_generate_stream_keepalive.py:6-6](), [backend/tests/test_sqlite_datetime_compat.py:18-18]()

---

## Frontend Testing Patterns

The frontend utilizes `Vitest` for unit testing, focusing on high-complexity logic such as the chapter virtualization engine and data models.

### Core Frontend Test Areas
*   **Virtualization Logic**: The `ChapterVirtualList` uses helper functions to calculate the visible window of chapters. Tests verify that `getChapterVirtualWindow` correctly handles overscan and clamps ranges when the list size changes [frontend/src/components/writing/chapterVirtualList.test.ts:6-37]().
*   **Scroll Management**: Tests ensure that `getChapterScrollTopForIndex` accurately calculates scroll positions to reveal active chapters above or below the current viewport [frontend/src/components/writing/chapterVirtualList.test.ts:66-84]().
*   **Model Validation**: Logic for writing pages and outline generation is covered by model tests to ensure state transitions are deterministic.

For details, see [Frontend Test Patterns](#10.2).

---

## Quality Gates & Automation

The project employs a "Quality Gate" runner to enforce code standards before merging. This is managed via `run_quality_gate.py`, which orchestrates compilation, linting, and security guards.

### Quality Gate Pipeline
1.  **Compilation**: `compileall` is run across `app`, `tests`, and `scripts` to catch syntax errors [backend/scripts/run_quality_gate.py:19-19]().
2.  **Linting**: `ruff` is used for high-performance linting and formatting checks [backend/scripts/run_quality_gate.py:20-20]().
3.  **Security Guards**: Custom scripts in `scripts/guards/run.py` perform specialized project-level checks [backend/scripts/run_quality_gate.py:21-21]().

**Quality Gate Execution Flow**
```mermaid
graph LR
    subgraph "scripts/run_gate.py"
        G1["build_layers"]
        G2["layer_coverage"]
    end

    subgraph "Quality Layers"
        L1["smoke"]
        L2["contract"]
        L3["full"]
    end

    subgraph "Execution Entities"
        E1["backend-quality"]
        E2["playwright-api-contracts"]
        E3["playwright-full-regression"]
    end

    G1 --> L1 & L2 & L3
    L1 --> E1
    L2 --> E2
    L3 --> E3
```
Sources: [backend/tests/test_gate_runner.py:12-14](), [backend/scripts/run_quality_gate.py:12-22]()

### Configuration
The project uses `ruff.toml` to define linting rules, targeting Python 3.11 with a 120-character line limit [backend/ruff.toml:1-5](). Development dependencies are tracked in `requirements-dev.txt` [backend/requirements-dev.txt:1-2]().

Sources: [backend/scripts/run_quality_gate.py:1-27](), [backend/tests/test_gate_runner.py:1-82](), [backend/ruff.toml:1-7](), [backend/requirements-dev.txt:1-4]()

---

# Page: Backend Test Patterns

# Backend Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/tests/test_chapter_generate_stream_keepalive.py
- backend/tests/test_gate_runner.py
- backend/tests/test_sqlite_datetime_compat.py

</details>



The backend test suite for Ai-Novel is designed to ensure stability across database operations, LLM integrations, and real-time streaming endpoints. The system utilizes a layered testing approach, ranging from unit tests with in-memory databases to complex integration tests that simulate long-running AI generation tasks.

## Test Fixtures and Database Setup

To ensure isolation and performance, the backend test suite primarily uses an in-memory SQLite database. This allows for rapid setup and teardown of the application state without persisting data to disk.

### SQLite In-Memory Database
The test environment initializes an engine using `sqlite:///:memory:` with a `StaticPool` to maintain a single connection across the test lifecycle [backend/tests/test_sqlite_datetime_compat.py:20-24](). 

### Datetime Compatibility
A critical pattern in the test suite is ensuring that SQLite (which stores datetimes as strings) correctly handles UTC timezone normalization to match the behavior of production PostgreSQL databases.
*   **Normalization Check**: Tests verify that timestamps loaded from SQLite are automatically converted to `timezone.utc` objects [backend/tests/test_sqlite_datetime_compat.py:51-64]().
*   **Legacy Data Handling**: The `_seed_legacy_activity_row` function simulates raw SQL inserts of string-based timestamps to verify that the SQLAlchemy models can parse and update them without `TypeError` exceptions [backend/tests/test_sqlite_datetime_compat.py:30-49]().

### Data Flow: Test Database Initialization
Title: Test Database Setup Flow
```mermaid
graph TD
    subgraph "TestRunner [unittest.TestCase]"
        "setUp()" --> "create_engine('sqlite:///:memory:')"
        "create_engine('sqlite:///:memory:')" --> "Base.metadata.create_all()"
        "Base.metadata.create_all()" --> "sessionmaker(bind=engine)"
    end

    subgraph "Database Entities [SQLAlchemy]"
        "Base.metadata.create_all()" -- "creates" --> "UserTable[users]"
        "Base.metadata.create_all()" -- "creates" --> "ActivityTable[user_activity_stats]"
    end

    subgraph "Data Normalization"
        "SessionLocal.get()" --> "UTC_Converter"
        "UTC_Converter" --> "Model_Instance"
    end
```
Sources: [backend/tests/test_sqlite_datetime_compat.py:18-28](), [backend/tests/test_sqlite_datetime_compat.py:51-64]()

## Testing SSE and Keepalive Patterns

The application relies heavily on Server-Sent Events (SSE) for streaming AI content. Testing these endpoints requires validating that heartbeats are sent during long-running blocking calls to prevent proxy timeouts.

### Heartbeat Validation
The `stream_blocking_call_with_heartbeat` utility is tested by mocking a blocking operation (e.g., `time.sleep`) and asserting that the generator yields `sse_heartbeat` frames before the final result [backend/tests/test_chapter_generate_stream_keepalive.py:10-16]().

*   **`sse_progress`**: Initial event sent to indicate the start of a task [backend/tests/test_chapter_generate_stream_keepalive.py:13]().
*   **`sse_heartbeat`**: Periodic frames sent to keep the connection alive [backend/tests/test_chapter_generate_stream_keepalive.py:14]().
*   **Frame Assertion**: The test iterates through the generator and counts the occurrence of heartbeat frames to ensure the interval logic is functioning [backend/tests/test_chapter_generate_stream_keepalive.py:18-27]().

Sources: [backend/tests/test_chapter_generate_stream_keepalive.py:6-29]()

## Quality Gate and Regression Runner

The codebase includes a sophisticated "Quality Gate" system (`run_gate.py`) and a regression suite (`run_regression.py`) to manage test execution across different layers of the application.

### Layered Testing Architecture
Tests are organized into layers, allowing developers to run subsets of the suite based on the scope of their changes.

| Layer | Description | Key Components |
| :--- | :--- | :--- |
| **smoke** | Rapid health check | Backend unit tests, basic API reachability |
| **contract** | API Schema validation | Playwright API contract tests |
| **critical** | Core workflow validation | Outline generation, chapter writing |
| **full** | Exhaustive regression | Full Playwright suite, DB snapshot releases |
| **perf-smoke**| Performance baseline | Playwright performance quick checks |

### Quality Gate Implementation
The `run_gate.py` script orchestrates these layers. The `TestGateRunner` class validates that:
1.  **Layer Integrity**: The layers built by `build_layers` match the defined `LAYER_ORDER` [backend/tests/test_gate_runner.py:17-19]().
2.  **Coverage Areas**: The contract matrix covers essential areas like `route`, `task`, `config`, and `prompt` [backend/tests/test_gate_runner.py:21-26]().
3.  **CLI Support**: The runner supports dry-runs for multiple layers and specific profiles like `perf-smoke` [backend/tests/test_gate_runner.py:28-66]().

### Entity Mapping: Quality Gate to Scripts
Title: Quality Gate Execution Mapping
```mermaid
graph LR
    subgraph "CLI Interface [scripts/]"
        "run_gate.py" -- "calls" --> "build_layers()"
        "run_regression.py" -- "references" --> "PROFILE_LAYERS"
    end

    subgraph "Execution Layers [LAYER_ORDER]"
        "smoke" --> "backend-quality"
        "contract" --> "playwright-api-contracts"
        "full" --> "playwright-full-regression"
        "full" --> "db-snapshot-release"
    end

    subgraph "Coverage Verification [COVERAGE_AREAS]"
        "test_contract_matrix" -- "verifies" --> "route"
        "test_contract_matrix" -- "verifies" --> "task"
        "test_contract_matrix" -- "verifies" --> "config"
        "test_contract_matrix" -- "verifies" --> "prompt"
    end
```
Sources: [backend/tests/test_gate_runner.py:12-27](), [backend/tests/test_gate_runner.py:29-79]()

## Summary of Key Test Functions

| Function/Class | File | Purpose |
| :--- | :--- | :--- |
| `TestSQLiteDatetimeCompat` | `test_sqlite_datetime_compat.py` | Validates UTC normalization for SQLite in-memory tests. |
| `touch_user_activity` | `user_activity_service.py` | Targeted by tests to ensure activity tracking doesn't crash on legacy timestamps. |
| `stream_blocking_call_with_heartbeat` | `sse_response.py` | Utility for wrapping blocking AI calls in an SSE stream with heartbeats. |
| `build_layers` | `run_gate.py` | Logic for grouping tests into execution layers (smoke, contract, etc.). |
| `layer_coverage` | `run_gate.py` | Calculates which functional areas are covered by a specific test layer. |

Sources: [backend/tests/test_sqlite_datetime_compat.py:18-94](), [backend/tests/test_chapter_generate_stream_keepalive.py:6-29](), [backend/tests/test_gate_runner.py:12-27]()

---

# Page: Frontend Test Patterns

# Frontend Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/requirements-dev.txt
- backend/ruff.toml
- backend/scripts/run_quality_gate.py
- backend/tests/test_chapters_meta_contract.py
- backend/tests/test_rbac_project_memberships.py
- backend/tests/test_run_store_retry.py
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/writing/ChapterListPanel.tsx
- frontend/src/components/writing/ChapterVirtualList.tsx
- frontend/src/components/writing/chapterVirtualList.test.ts
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/RegisterPage.tsx
- frontend/src/pages/outline/OutlinePageSections.tsx
- frontend/src/pages/outline/outlineCopy.ts
- frontend/src/pages/outline/outlineModels.test.ts
- frontend/src/pages/outline/outlineModels.ts
- frontend/src/pages/outline/useOutlineGenerationState.ts
- frontend/src/pages/writing/writingPageModels.test.ts
- frontend/src/services/unauthorizedPolicy.test.ts
- frontend/src/services/unauthorizedPolicy.ts

</details>



This page documents the testing strategy and implementation patterns for the **ainovel** React frontend. The suite utilizes **Vitest** for unit and integration testing, focusing on business logic validation (models), utility reliability, and critical UI component behavior.

## Overview of Testing Scope

The frontend test suite is designed to ensure stability across several key layers:
1.  **Model Logic**: Validation of pure functions that handle data transformation, title generation, and text processing.
2.  **UI Components**: Testing rendering logic and ARIA compliance for reusable components (e.g., `ProgressBar`).
3.  **Service Policies**: Verification of security and error-handling logic (e.g., `unauthorizedPolicy`).
4.  **Complex UI Interactions**: Logic verification for performance-critical components like the virtualized chapter list.
5.  **Localization/Copy Consistency**: Ensuring that the `UI_COPY` and feature-specific copy dictionaries remain structured and accessible.

## Core Implementation Patterns

### 1. Model and Utility Testing
Logic residing in `*Models.ts` files is tested to ensure deterministic behavior for UI state calculations. A primary example is the outline generation metadata and title construction.

*   **Title Generation**: Ensuring that new outlines follow the versioning or timestamped naming conventions [frontend/src/pages/outline/outlineModels.test.ts:14-18]().
*   **Text Processing**: Testing the `appendCappedRawText` function, which manages the "rolling window" for LLM stream previews to prevent browser memory overflow [frontend/src/pages/outline/outlineModels.test.ts:6-12]().

### 2. Component Testing (Vitest + React DOM)
Component tests verify that UI elements render the correct HTML attributes based on props, particularly for accessibility and dynamic styling.

**Diagram: Component Test Data Flow**
This diagram shows how `ProgressBar.test.tsx` validates the mapping from React props to the rendered DOM.

```mermaid
graph TD
    subgraph "Test Space (Vitest)"
        A["Test Case: ProgressBar Props"] -->|"{ value: 120, max: 100 }"| B["renderToStaticMarkup"]
    end

    subgraph "Code Entity Space"
        B --> C["ProgressBar.tsx"]
        C --> D["clamp() Function"]
        D --> E["Rendered HTML String"]
    end

    subgraph "Assertion Space"
        E --> F["expect(html).toContain('aria-valuenow=100')"]
        E --> G["expect(html).toContain('width:100%')"]
    end
```
Sources: [frontend/src/components/ui/ProgressBar.tsx:13-50](), [frontend/src/components/ui/ProgressBar.test.tsx:6-33]()

### 3. Service and Policy Testing
Critical security logic, such as determining when a `401 Unauthorized` error should trigger a global notification versus when it is a localized LLM credential error, is isolated and tested.

*   **Unauthorized Policy**: The `shouldNotifyUnauthorized` function is tested against various HTTP status codes and error string payloads [frontend/src/services/unauthorizedPolicy.test.ts:5-26](). It ensures that only generic application-level authorization failures trigger the global auth guard [frontend/src/services/unauthorizedPolicy.ts:1-8]().

### 4. Specialized List Logic
The `ChapterVirtualList` (used in the Writing Page) is a high-performance component. Tests for this area (found in `chapterVirtualList.test.ts`) verify that the virtualizer correctly calculates offsets and indices when the chapter list is modified or scrolled.

## Key Test Entities

| Test File | Target Entity | Purpose |
| :--- | :--- | :--- |
| `ProgressBar.test.tsx` | `ProgressBar` | Validates ARIA attributes, clamping logic, and percentage calculations [frontend/src/components/ui/ProgressBar.test.tsx:1-33](). |
| `outlineModels.test.ts` | `outlineModels.ts` | Validates title builders and stream text truncation [frontend/src/pages/outline/outlineModels.test.ts:1-19](). |
| `unauthorizedPolicy.test.ts`| `shouldNotifyUnauthorized` | Validates error filtering for 401 status codes [frontend/src/services/unauthorizedPolicy.test.ts:1-27](). |
| `writingPageModels.test.ts` | `writingPageModels.ts` | Validates state transitions for the AI generation lifecycle in the writing editor. |
| `chapterVirtualList.test.ts`| `ChapterVirtualList` | Validates scroll positioning and item rendering in the virtualized sidebar. |

## Data Flow: Outline Generation Testing

Testing the outline generation involves mocking the `SSEPostClient` and verifying how the UI reacts to partial chunks and final results.

**Diagram: Outline Stream Logic Mapping**
Associating the generation hook logic with the testable state transitions.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        S1["LLM Streams Text"]
        S2["UI Shows Progress"]
        S3["User Saves Result"]
    end

    subgraph "Code Entity Space (useOutlineGenerationState.ts)"
        S1 -->|"onChunk"| E1["appendCappedRawText"]
        S2 -->|"onProgress"| E2["setStreamProgress"]
        S3 -->|"onResult"| E3["normalizeOutlineGenResult"]
    end

    subgraph "Test Verification (outlineModels.test.ts)"
        E1 --> T1["it('caps streamed raw text')"]
        E3 --> T2["it('builds stable outline titles')"]
    end
```
Sources: [frontend/src/pages/outline/useOutlineGenerationState.ts:159-167](), [frontend/src/pages/outline/outlineModels.test.ts:1-19](), [frontend/src/pages/outline/outlineModels.ts:1-20]()

## Localization and Copy Verification
The `UI_COPY` [frontend/src/lib/uiCopy.ts:1-196]() and `OUTLINE_COPY` [frontend/src/pages/outline/outlineCopy.ts:1-107]() objects are central to the application's interface. While not always tested via automated scripts, their structure is enforced by TypeScript interfaces to ensure that:
1.  All keys required by components (e.g., `OutlineHeaderSection`) are present [frontend/src/pages/outline/OutlinePageSections.tsx:25-67]().
2.  Dynamic label functions like `getOutlineTitleModalLabel` return the correct strings for different UI modes ("create" vs "rename") [frontend/src/pages/outline/outlineCopy.ts:109-111]().

Sources:
- [frontend/src/lib/uiCopy.ts:1-196]()
- [frontend/src/pages/outline/outlineCopy.ts:1-128]()
- [frontend/src/components/ui/ProgressBar.test.tsx:1-34]()
- [frontend/src/pages/outline/outlineModels.test.ts:1-20]()
- [frontend/src/services/unauthorizedPolicy.test.ts:1-27]()
- [frontend/src/pages/outline/useOutlineGenerationState.ts:100-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/auth.py
- backend/app/api/routes/llm_preset.py
- backend/app/api/routes/llm_profiles.py
- backend/app/api/routes/outline.py
- backend/app/api/routes/projects.py
- backend/app/api/routes/prompts.py
- backend/app/core/config.py
- backend/app/llm/capabilities.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/app/schemas/llm_test.py
- backend/app/services/context_budget_observability.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/generation_service.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/user_activity_service.py
- backend/app/services/user_usage_service.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_admin_user_stats.py
- backend/tests/test_fractal_memory_service.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_llm_profile_sync_preset_defaults.py
- backend/tests/test_memory_preview_endpoints.py
- backend/tests/test_outline_generation_guidance.py
- backend/tests/test_user_usage_stats.py
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/OutlinePage.tsx
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx
- frontend/src/pages/RegisterPage.tsx
- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx
- frontend/src/pages/writing/useChapterGeneration.ts
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts

</details>



This page defines the core technical terms, domain concepts, and architectural abbreviations used throughout the **ainovel** codebase. It serves as a reference for onboarding engineers to bridge the gap between creative writing terminology and the underlying implementation.

## Core Domain Concepts

### Project & Project Settings
A **Project** is the root entity for all creative work. It contains metadata like `genre`, `logline`, and `world_setting`. **ProjectSettings** [backend/app/models/project_settings.py]() extends this by storing configuration for the writing process, such as the `style_guide` and `constraints` [backend/app/api/routes/outline.py:145-148]().

### Outline
The structural backbone of a story. An **Outline** [backend/app/models/outline.py:50]() consists of a `content_md` (human-readable text) and a `structure_json` [backend/app/api/routes/outline.py:84-85]().
*   **Segmented Generation**: A mode triggered for projects with $\ge 80$ chapters [backend/app/api/routes/outline.py:67](). It generates the outline in batches to avoid LLM context window limits and output truncation [backend/tests/test_outline_generation_guidance.py:59-64]().

### Chapter Marker
A specific syntax used in LLM streaming responses to denote structural boundaries. The `createChapterMarkerStreamParser` [frontend/src/services/chapterMarkerStreamParser.ts:9]() in the frontend identifies these markers to provide real-time UI feedback during generation.

### World Book
A collection of `WorldBookEntry` items. These are "lore" snippets (characters, locations, items) that are conditionally injected into the LLM prompt based on keyword triggers found in the current writing context [frontend/src/pages/writing/useChapterGeneration.ts:205-209]().

---

## Technical Infrastructure

### SSE (Server-Sent Events)
The primary protocol for real-time AI generation. The backend uses `create_sse_response` [backend/app/api/routes/outline.py:41]() to stream tokens, progress updates, and results. The frontend utilizes a specialized `SSEPostClient` [frontend/src/services/sseClient.ts:76]() to handle these streams, which supports standard events like `progress`, `chunk`, and `result` [frontend/src/services/sseClient.ts:4-24]().

### Request ID (`request_id`)
A unique UUID assigned to every HTTP request via the `request_id_and_logging_middleware` [backend/app/main.py:179-182](). It is used for distributed tracing and log correlation. In the frontend, it is often displayed in error messages to facilitate debugging [frontend/src/lib/uiCopy.ts:6]().

### Task Queue & Watchdog
The system manages long-running background jobs (like batch chapter generation) via `ProjectTask`. The `project_task_watchdog` [backend/app/main.py:134]() is a background process started during the FastAPI lifespan that monitors and reconciles these tasks [backend/app/services/project_task_runtime_service.py:26]().

---

## Memory & Context Systems

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Fractal Memory** | Hierarchical compression of story context (Scenes $\to$ Arcs $\to$ Sagas). | `FractalMemoryService` [backend/app/services/fractal_memory_service.py]() |
| **Structured Memory** | Graph-based storage of entities and relationships. | `MemoryEntity`, `MemoryRelation` [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx]() |
| **Vector RAG** | Retrieval-Augmented Generation using embeddings and vector search. | `VectorRagService` [backend/app/services/vector_rag_service.py]() |
| **Story Memory** | Tracking of plot points, hooks, and open loops. | `StoryMemory` [frontend/src/lib/uiCopy.ts:89]() |

---

## System Interaction Diagrams

### Diagram: From User Intent to Code Entity
This diagram maps the natural language writing process to specific classes and routes in the codebase.

Title: Writing Workflow Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate an Outline'"]
        B["'Write Chapter 5'"]
        C["'Look up Character lore'"]
    end

    subgraph "Code Entity Space"
        A -->|POST /api/outline/generate| RA["outline.py:router"]
        RA -->|Uses| PN["OutlinePayloadNormalizer"]
        
        B -->|useChapterGeneration| UC["useChapterGeneration.ts"]
        UC -->|POST /api/chapters/generate| RC["chapters.py:router"]
        RC -->|Calls| GS["generation_pipeline.py"]
        
        C -->|Trigger| WB["WorldBookEntry"]
        WB -->|Retrieval| MRS["memory_retrieval_service.py"]
    end
```
Sources: [backend/app/api/routes/outline.py:54](), [frontend/src/pages/writing/useChapterGeneration.ts:106](), [backend/app/services/outline_payload_normalizer.py:52](), [backend/app/services/memory_retrieval_service.py]()

### Diagram: AI Generation Data Flow
This diagram illustrates how the system assembles context and handles the LLM response.

Title: AI Generation Context Assembly
```mermaid
graph LR
    subgraph "Input Assembly"
        P["ProjectSettings"]
        S["StyleGuide"]
        M["MemoryContextPack"]
    end

    subgraph "Processing Layer"
        P & S & M --> GS["generation_service.py"]
        GS -->|render_preset| PP["prompt_presets"]
        PP -->|call_llm_stream| LLM["LLM Provider"]
    end

    subgraph "Output Handling"
        LLM -->|Stream| SSE["SSEPostClient"]
        SSE -->|Parse| CM["chapterMarkerStreamParser.ts"]
        CM -->|Update| UI["WritingPage UI"]
    end
```
Sources: [backend/app/services/generation_service.py](), [frontend/src/services/sseClient.ts:76](), [frontend/src/services/chapterMarkerStreamParser.ts:9](), [backend/app/api/routes/outline.py:145-165]()

---

## Abbreviations Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **MCP** | Memory Context Pack | A unified data structure containing all retrieved memory items for a prompt [frontend/src/pages/writing/writingPageCopy.ts:200](). |
| **RRF** | Reciprocal Rank Fusion | Algorithm used to combine results from keyword search and vector search [backend/app/services/vector_rag_service.py](). |
| **RBAC** | Role-Based Access Control | Permissions system checking if a `user_id` can edit a `project_id` [backend/app/api/deps.py:15](). |
| **OIDC** | OpenID Connect | Protocol used for LinuxDo external authentication [backend/app/api/routes/auth.py:191](). |
| **SSE** | Server-Sent Events | Unidirectional real-time communication for LLM token streaming [backend/app/utils/sse_response.py](). |

Sources: [frontend/src/pages/writing/writingPageCopy.ts:200](), [backend/app/api/deps.py:15](), [backend/app/api/routes/auth.py:191](), [backend/app/utils/sse_response.py]()