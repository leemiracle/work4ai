<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 7 Backend Guide · fetched 2026-11-12 -->

# Backend Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/database.py
- backend/app/main.py
- backend/app/models/__init__.py

</details>



## Purpose and Scope

This document provides a comprehensive overview of the FastAPI backend architecture, including application structure, service layer design, API organization, and core implementation patterns. It covers how the backend components work together to provide multi-user data isolation, AI content generation, and real-time streaming updates.

For detailed information on specific aspects:
- API structure and organization: see [API Structure](#7.1)
- Database session management details: see [Database Session Management](#7.2)
- Authentication implementation: see [User Authentication and Authorization](#7.3)
- SSE streaming patterns: see [SSE Streaming Implementation](#7.4)

---

## Backend Architecture Overview

The backend is built with **FastAPI** and follows a layered architecture pattern with clear separation between API routes, business logic services, and data access. The system supports multiple users with data isolation and integrates with multiple AI providers through a unified abstraction layer.

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| Application Entry | `backend/app/main.py` | FastAPI app initialization, middleware setup, route registration [backend/app/main.py:1-210]() |
| Configuration | `backend/app/config.py` | Environment variable management and settings validation |
| API Routes | `backend/app/api/` | REST and SSE endpoints organized by domain [backend/app/main.py:144-176]() |
| Database | `backend/app/database.py` | Multi-user session management and connection pooling [backend/app/database.py:1-190]() |
| Models | `backend/app/models/` | SQLAlchemy ORM models [backend/app/models/__init__.py:1-52]() |
| Middleware | `backend/app/middleware/` | CORS, authentication, and request ID tracking [backend/app/main.py:95-113]() |

### Backend Module Structure

```mermaid
graph TB
    subgraph "backend/app/"
        Main["main.py<br/>FastAPI(lifespan=lifespan)"]
        
        subgraph "API Layer (api/)"
            Auth["auth.py"]
            Projects["projects.py"]
            Chapters["chapters.py"]
            Outlines["outlines.py"]
            WizardStream["wizard_stream.py"]
            Inspiration["inspiration.py"]
        end
        
        subgraph "Services"
            AIService["ai_service.py"]
            MCPClient["mcp.py<br/>mcp_client"]
        end
        
        subgraph "Data Layer"
            Database["database.py<br/>get_db dependency"]
            Models["models/<br/>SQLAlchemy Base"]
        end
        
        subgraph "Infrastructure"
            Middleware["middleware/<br/>AuthMiddleware"]
            Logger["logger.py"]
        end
    end
    
    Main --> Auth
    Main --> Projects
    Main --> Chapters
    Main --> Outlines
    Main --> WizardStream
    Main --> Middleware
    
    Projects --> Database
    Chapters --> AIService
    WizardStream --> AIService
    
    Database --> Models
    Main --> MCPClient
```

**Sources:** [backend/app/main.py:144-176](), [backend/app/database.py:14-26](), [backend/app/main.py:28-62]()

---

## Application Entry Point

The FastAPI application is initialized in `main.py`, which serves as the central orchestration point.

### FastAPI Application Setup

The application uses a **lifespan context manager** for startup and shutdown operations, handles CORS configuration, and registers all API routers.

**Key initialization steps:**

1. **Logging Setup** - Initialized via `setup_logging` using configuration settings [backend/app/main.py:17-23]().
2. **Lifespan management** - Handles MCP status synchronization, background task table initialization, cleanup of HTTP client pools, and closing database connections [backend/app/main.py:28-62]().
3. **Middleware registration** - Includes `RequestIDMiddleware` and `AuthMiddleware` [backend/app/main.py:95-96]().
4. **Global Exception Handlers** - Custom handlers for `RequestValidationError` and general `Exception` to return structured JSON responses [backend/app/main.py:71-93]().
5. **Static file serving** - Mounts directories for `/assets` and `/generated-assets/covers` to serve the frontend and AI-generated content [backend/app/main.py:178-184]().

### Application Lifecycle

```mermaid
sequenceDiagram
    participant OS
    participant main as main.py
    participant DB as database.py
    participant AI as ai_service.py
    participant MCP as mcp.py

    OS->>main: uvicorn startup
    main->>main: lifespan start
    main->>MCP: register_status_sync()
    main->>main: check BackgroundTask table
    
    Note over main: Application Running
    
    OS->>main: Shutdown signal
    main->>main: lifespan end
    main->>MCP: mcp_client.cleanup()
    main->>AI: cleanup_http_clients()
    main->>DB: close_db()
    main-->>OS: Process Exit
```

**Sources:** [backend/app/main.py:28-62](), [backend/app/main.py:116-120]()

---

## API Layer Organization

The API layer is organized into domain-specific routers. Each router handles a specific area of functionality and follows consistent patterns for dependency injection.

### Router Structure

| Router | Path Prefix | Key Features |
|--------|-------------|--------------|
| `auth.py` | `/api/auth` | Login and OAuth callback handling [backend/app/main.py:153]() |
| `projects.py` | `/api/projects` | Project lifecycle and covers [backend/app/main.py:158-159]() |
| `chapters.py` | `/api/chapters` | CRUD and AI chapter generation [backend/app/main.py:165]() |
| `wizard_stream.py` | `/api/wizard-stream` | SSE streaming for project creation wizard [backend/app/main.py:160]() |
| `mcp_plugins.py` | `/api/mcp-plugins` | Model Context Protocol integration [backend/app/main.py:171]() |

### Request Flow Through Backend

```mermaid
sequenceDiagram
    participant Client
    participant Auth as AuthMiddleware
    participant Router
    participant DB as get_db
    participant AI as AIService

    Client->>Auth: Request + Cookie/Header
    Auth->>Auth: Extract user_id
    Auth->>Router: Forward with state.user_id
    
    Router->>DB: Request session (Depends)
    DB->>DB: get_engine(user_id)
    DB-->>Router: AsyncSession
    
    alt AI Generation
        Router->>AI: AI Service Call
        AI-->>Router: Chunk yield
        Router-->>Client: SSE Event
    else Standard Query
        Router->>DB: commit()
        Router-->>Client: JSON Response
    end
```

**Sources:** [backend/app/database.py:146-174](), [backend/app/main.py:95-96](), [backend/app/main.py:116-141]()

---

## Database Architecture

The backend implements a flexible database layer supporting both **PostgreSQL** and **SQLite**. It uses a shared engine approach for PostgreSQL while providing data isolation via a `user_id` field on all core models.

### Multi-User Data Isolation

The `get_db` dependency retrieves the `user_id` from the request state (populated by `AuthMiddleware`) and provides a scoped `AsyncSession` [backend/app/database.py:146-164]().

**Key Database Features:**
- **Engine Caching**: Engines are cached in `_engine_cache` to optimize connection reuse [backend/app/database.py:29-33]().
- **PostgreSQL Connection Pool**: Configurable via `pool_size`, `max_overflow`, and `pool_recycle` settings [backend/app/database.py:97-105]().
- **SQLite Concurrency**: When using SQLite, the system automatically enables **WAL (Write-Ahead Logging)** mode to support concurrent read/write operations [backend/app/database.py:125-139]().
- **Session Monitoring**: The `_session_stats` dictionary tracks created, active, and closed sessions to detect potential connection leaks [backend/app/database.py:36-43]().

For detailed session lifecycle and transaction management, see [Database Session Management](#7.2).

**Sources:** [backend/app/database.py:1-143](), [backend/app/main.py:122-141]()

---

## Middleware and Request Processing

### Authentication Middleware
The `AuthMiddleware` is responsible for extracting identity information from incoming requests and attaching it to the `request.state.user_id` for use by downstream dependencies like `get_db` [backend/app/main.py:96]().

### CORS Configuration
In debug mode, the backend allows all origins. In production, it restricts access to origins defined in `config_settings.cors_origins` [backend/app/main.py:98-113]().

### Health and Monitoring
The backend provides a specialized endpoint at `/health/db-sessions` that returns real-time statistics on database connection usage, including active session counts and SSE disconnection counts (`generator_exits`) [backend/app/main.py:122-141]().

---

## Summary

The FastAPI backend architecture provides:

✅ **Modular Routing** - Domain-driven endpoint organization.  
✅ **Hybrid Database Support** - Optimized for both PostgreSQL and SQLite with WAL mode.  
✅ **Lifecycle Management** - Clean startup/shutdown of AI clients and MCP plugins.  
✅ **Resource Monitoring** - Built-in session tracking to prevent leaks.  
✅ **Multi-User Security** - Isolation enforced at the database session level.

For implementation details of specific subsystems:
- API structure and routers: [API Structure](#7.1)
- Database transactions: [Database Session Management](#7.2)
- Authentication flows: [User Authentication and Authorization](#7.3)
- SSE implementation: [SSE Streaming Implementation](#7.4)

**Sources:** [backend/app/main.py:1-210](), [backend/app/database.py:1-190]()

---

