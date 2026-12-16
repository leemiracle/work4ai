<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 7 Database Layer · fetched 2026-11-12 -->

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

