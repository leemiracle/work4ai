<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Session Management · fetched 2026-11-12 -->

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/config.py
- backend/app/db/session.py

</details>



This document explains how Arboris manages database sessions in its backend, focusing on the creation, configuration, and lifecycle of asynchronous SQLAlchemy sessions. It covers the technical details of session instantiation, connection pooling, and integration with FastAPI dependency injection. This page is intended for developers who need to understand or modify how the backend interacts with the database at the session level.

For information about ORM models and table definitions, see [Database Models](#4.2.1). For details on database initialization and schema creation, see [Database Initialization](#4.2.3). For dependency injection patterns in general, see [Dependency Injection](#4.1.3).

---

## Purpose and Scope

- **Purpose:**  
  To document the mechanisms and code entities responsible for managing database sessions in Arboris, including asynchronous session creation, connection pooling strategies, and session lifecycle management.

- **Scope:**  
  - Asynchronous session management using SQLAlchemy.
  - Configuration differences for SQLite and MySQL backends.
  - Integration with FastAPI's dependency system.
  - Code-level references for session-related constructs.

---

## Overview of Session Management

Arboris uses SQLAlchemy's asynchronous engine and session system to manage database connections. The session management layer is responsible for:

- Creating and configuring the async database engine.
- Providing a session factory (`AsyncSessionLocal`) for use throughout the backend.
- Managing connection pooling and engine options based on the database backend (SQLite or MySQL).
- Exposing a FastAPI dependency (`get_session`) that yields a session per request.

This ensures that all database operations are performed within a properly scoped, asynchronous session, supporting both concurrency and transactional integrity.

**Sources:**  
[backend/app/db/session.py:1-31](), [backend/app/core/config.py:10-262]()

---

## Key Code Entities

| Symbol                | Type                | Description                                                                 |
|-----------------------|---------------------|-----------------------------------------------------------------------------|
| `engine`              | SQLAlchemy Engine   | The asynchronous database engine instance.                                  |
| `AsyncSessionLocal`   | Session Factory     | Factory for creating new `AsyncSession` objects.                            |
| `get_session`         | FastAPI Dependency  | Async generator yielding a session per request.                             |
| `settings`            | Config Object       | Provides database URI and backend type for engine configuration.            |

**Sources:**  
[backend/app/db/session.py:6-31](), [backend/app/core/config.py:10-262]()

---

## Session Creation and Engine Configuration

Session management begins with the creation of an asynchronous SQLAlchemy engine. The configuration of this engine is determined by the backend type (SQLite or MySQL), which is resolved from the application's settings.

### Engine Configuration Logic

- **SQLite Backend:**
  - Disables connection pooling (`NullPool`).
  - Sets `check_same_thread` to `False` to allow multi-threaded access.
- **MySQL Backend:**
  - Enables connection health checks (`pool_pre_ping=True`).
  - Sets `pool_recycle=3600` to recycle connections every hour.

The engine is created using the URI provided by `settings.sqlalchemy_database_uri`.

#### Diagram: Engine and Session Factory Construction

```mermaid
flowchart TD
    "settings:Settings"["settings:Settings (core/config.py)"]
    "sqlalchemy_database_uri"["sqlalchemy_database_uri (property)"]
    "is_sqlite_backend"["is_sqlite_backend (property)"]
    "engine_kwargs"["engine_kwargs (dict)"]
    "engine"["engine (create_async_engine)"]
    "AsyncSessionLocal"["AsyncSessionLocal (async_sessionmaker)"]

    "settings:Settings" --> "sqlalchemy_database_uri"
    "settings:Settings" --> "is_sqlite_backend"
    "sqlalchemy_database_uri" --> "engine"
    "is_sqlite_backend" --> "engine_kwargs"
    "engine_kwargs" --> "engine"
    "engine" --> "AsyncSessionLocal"
```
**Sources:**  
[backend/app/core/config.py:211-247](), [backend/app/db/session.py:6-24]()

---

## FastAPI Dependency: `get_session`

The `get_session` function is an asynchronous generator that provides a database session for each request. It is designed to be used as a FastAPI dependency, ensuring that:

- Each request handler receives a fresh, properly scoped `AsyncSession`.
- The session is automatically closed after the request is processed.

This pattern supports safe, concurrent access to the database in an async context.

#### Diagram: Session Lifecycle in FastAPI Request

```mermaid
sequenceDiagram
    participant "FastAPI"
    participant "get_session"
    participant "AsyncSessionLocal"
    participant "AsyncSession"

    "FastAPI"->>"get_session": Call as dependency
    "get_session"->>"AsyncSessionLocal": Create session
    "AsyncSessionLocal"->>"AsyncSession": Instantiate
    "get_session"->>"FastAPI": Yield session
    "FastAPI"->>"get_session": Request complete
    "get_session"->>"AsyncSession": Close session
```
**Sources:**  
[backend/app/db/session.py:27-31]()

---

## Backend-Specific Connection Pooling

The session management layer adapts its connection pooling strategy based on the backend:

| Backend Type | Pooling Strategy         | Rationale                                                      |
|--------------|-------------------------|----------------------------------------------------------------|
| SQLite       | `NullPool` (no pooling) | Avoids concurrency issues with SQLite's file-based storage.     |
| MySQL        | Default Pooling         | Supports long-lived connections and health checks for scaling.  |

This logic is implemented in the `engine_kwargs` dictionary before engine creation.

**Sources:**  
[backend/app/db/session.py:8-20](), [backend/app/core/config.py:245-247]()

---

## Bridging System Concepts to Code Entities

#### Diagram: "Session Management" System to Code Entities

```mermaid
flowchart TD
    "SessionManagementSystem"["Session Management System"]
    "backend/app/db/session.py"["backend/app/db/session.py"]
    "engine"["engine"]
    "AsyncSessionLocal"["AsyncSessionLocal"]
    "get_session"["get_session"]
    "backend/app/core/config.py"["backend/app/core/config.py"]
    "settings"["settings"]
    "sqlalchemy_database_uri"["sqlalchemy_database_uri"]
    "is_sqlite_backend"["is_sqlite_backend"]

    "SessionManagementSystem" --> "backend/app/db/session.py"
    "SessionManagementSystem" --> "backend/app/core/config.py"
    "backend/app/db/session.py" --> "engine"
    "backend/app/db/session.py" --> "AsyncSessionLocal"
    "backend/app/db/session.py" --> "get_session"
    "backend/app/core/config.py" --> "settings"
    "settings" --> "sqlalchemy_database_uri"
    "settings" --> "is_sqlite_backend"
    "sqlalchemy_database_uri" --> "engine"
    "is_sqlite_backend" --> "engine"
```
**Sources:**  
[backend/app/db/session.py:1-31](), [backend/app/core/config.py:10-262]()

---

## Summary Table: Session Management Flow

| Step                | Code Entity / File                | Description                                      |
|---------------------|-----------------------------------|--------------------------------------------------|
| Load config         | `settings` (`core/config.py`)     | Loads DB URI and backend type                    |
| Configure engine    | `engine` (`db/session.py`)        | Sets up async engine with backend-specific opts  |
| Create sessionmaker | `AsyncSessionLocal` (`db/session.py`) | Factory for async sessions                   |
| Provide dependency  | `get_session` (`db/session.py`)   | Yields session per FastAPI request               |

**Sources:**  
[backend/app/db/session.py:1-31](), [backend/app/core/config.py:10-262]()

---

## Additional Notes

- The session management layer is designed for extensibility and can be adapted for other SQLAlchemy-supported backends if needed.
- The use of `expire_on_commit=False` in the session factory ensures that ORM objects remain usable after commit, which is important for returning data in API responses.

**Sources:**  
[backend/app/db/session.py:24]()

---

## Related Topics

- For ORM model definitions, see [Database Models](#4.2.1).
- For database initialization and schema creation, see [Database Initialization](#4.2.3).
- For dependency injection patterns, see [Dependency Injection](#4.1.3).

---

---

