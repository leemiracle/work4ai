<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/senior-architect-coder.md
- backend/migrations/versions/007_create_bgm_table.py
- backend/src/api/schemas/generation_history.py
- backend/src/api/v1/__init__.py
- backend/src/api/v1/auth.py
- backend/src/api/v1/chapters.py
- backend/src/core/database.py
- backend/src/main.py
- backend/src/middleware/auth.py
- backend/src/middleware/error.py
- backend/src/middleware/logging.py
- backend/src/models/__init__.py
- backend/src/models/bgm.py
- backend/src/models/user.py
- backend/src/services/base.py
- backend/src/services/bgm_service.py
- backend/src/services/chapter.py
- build-docker.bat
- build-docker.sh
- frontend/nginx.conf

</details>



The AICON platform backend is a high-performance, asynchronous system built with **FastAPI**. It is designed to handle long-running AI generation workflows, multi-modal asset management (text, image, audio, video), and complex project hierarchies. The architecture follows a layered approach, separating the API presentation, business logic (services), data persistence (ORM), and background execution (Celery).

### System Overview Diagram

The following diagram illustrates the relationship between the entry point, the middleware stack, and the core internal layers.

**Backend Service Flow**
```mermaid
graph TD
    subgraph "Request Entry"
        "main.py"["main.py (FastAPI App)"]
    end

    subgraph "Middleware Stack (Execution Order)"
        "main.py" --> "error_middleware"["error_handler_middleware"]
        "error_middleware" --> "perf_middleware"["performance_monitoring_middleware"]
        "perf_middleware" --> "log_middleware"["logging_middleware"]
        "log_middleware" --> "sec_middleware"["security_middleware"]
    end

    subgraph "Routing & Logic"
        "sec_middleware" --> "api_router"["api_router (v1)"]
        "api_router" --> "services"["Service Layer (e.g., ChapterService)"]
        "services" --> "models"["SQLAlchemy Models"]
    end

    subgraph "Infrastructure"
        "services" --> "db"["PostgreSQL (AsyncSessionLocal)"]
        "services" --> "celery"["Celery Workers"]
        "services" --> "minio"["MinIO (StorageClient)"]
    end
```
**Sources:** [backend/src/main.py:29-86](), [backend/src/api/v1/__init__.py:8-75](), [backend/src/core/database.py:49-56]()

---

### Application Entry Point & Middleware

The application is initialized in `backend/src/main.py`. It utilizes a non-blocking asynchronous architecture powered by `uvicorn` [backend/src/main.py:171-181]().

The middleware stack is registered in a specific order to ensure that error handling wraps all other operations, while performance monitoring and logging capture the full request lifecycle [backend/src/main.py:64-69](). Key components include:
*   **CORS & Security**: Managed via `CORSMiddleware` and a custom `security_middleware` [backend/src/main.py:48-55]().
*   **Exception Handling**: A global `error_handler_middleware` and specific `AICGException` handlers ensure consistent JSON responses for both business logic errors and system failures [backend/src/main.py:115-142]().
*   **Process Timing**: Every response includes an `X-Process-Time` header [backend/src/main.py:73-80]().

For details on request lifecycle and security, see [API Layer & Authentication](#2.1).

---

### API Routing & Dependency Injection

Routing is centralized in `api_router`, which aggregates modules for projects, chapters, AI generation, and canvas operations [backend/src/api/v1/__init__.py:22-47](). 

The system relies heavily on **FastAPI Dependency Injection** for:
1.  **Database Sessions**: Using `get_db` to provide an `AsyncSession` to routes [backend/src/core/database.py:84-97]().
2.  **Authentication**: Using `get_current_user_required` to inject the authenticated `User` model [backend/src/api/v1/chapters.py:35]().

**Route to Service Mapping**
```mermaid
graph LR
    subgraph "API Routes (v1)"
        "R_Chapters"["/chapters/"]
        "R_BGM"["/bgms/"]
    end

    subgraph "Service Entities"
        "S_Chapter"["ChapterService"]
        "S_BGM"["BGMService"]
    end

    subgraph "Data Access"
        "M_Chapter"["Chapter (Model)"]
        "M_BGM"["BGM (Model)"]
    end

    "R_Chapters" -- "uses" --> "S_Chapter"
    "R_BGM" -- "uses" --> "S_BGM"
    "S_Chapter" -- "queries" --> "M_Chapter"
    "S_BGM" -- "queries" --> "M_BGM"
```
**Sources:** [backend/src/api/v1/chapters.py:48-49](), [backend/src/services/bgm_service.py:23-30](), [backend/src/models/bgm.py:28-31]()

---

### Service Layer & Database Management

Business logic is encapsulated in a **Service Layer**. All services inherit from `BaseService`, which provides a unified interface for database session management, including `commit()`, `rollback()`, and `execute()` [backend/src/services/base.py:18-71]().

*   **Async Persistence**: The system uses `SQLAlchemy` with an `AsyncEngine` and `async_sessionmaker` [backend/src/core/database.py:32-56]().
*   **Transaction Integrity**: Complex operations, such as `create_chapter`, use atomic transactions to ensure that the chapter, its paragraphs, and its sentences are created successfully or rolled back entirely [backend/src/services/chapter.py:115-173]().

For details on schemas and migrations, see [Data Models & Database Migrations](#2.3).

---

### Asynchronous Infrastructure

Because AI media generation (video synthesis, LLM prompt chaining) is time-intensive, the backend offloads these tasks to **Celery**.

*   **Task Dispatch**: Services trigger tasks (e.g., `VideoTask`) which are picked up by distributed workers.
*   **Asset Storage**: All generated media and uploaded files are managed via a `StorageClient` abstraction that interfaces with **MinIO** [backend/src/services/bgm_service.py:72-77]().
*   **State Tracking**: Task progress is tracked in the database via status enums (e.g., `VideoTaskStatus`, `BGMStatus`) [backend/src/models/bgm.py:20-25]().

For details on background processing, see [Celery Task Infrastructure](#2.2).
For details on object storage, see [Storage & File Handling](#2.4).

---

### Subsystem Documentation

| Subsystem | Description |
| :--- | :--- |
| **[API Layer & Authentication](#2.1)** | JWT auth flow, Pydantic schemas, and v1 router details. |
| **[Celery Task Infrastructure](#2.2)** | Worker configuration, background task modules, and scheduling. |
| **[Data Models & Database Migrations](#2.3)** | SQLAlchemy ORM definitions and Alembic migration management. |
| **[Storage & File Handling](#2.4)** | MinIO integration, presigned URLs, and file lifecycle. |

**Sources:** [backend/src/main.py](), [backend/src/api/v1/__init__.py](), [backend/src/services/base.py](), [backend/src/core/database.py]()

---

