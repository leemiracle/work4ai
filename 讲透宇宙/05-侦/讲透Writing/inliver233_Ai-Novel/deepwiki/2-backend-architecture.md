<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 2 Backend Architecture · fetched 2026-11-12 -->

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

