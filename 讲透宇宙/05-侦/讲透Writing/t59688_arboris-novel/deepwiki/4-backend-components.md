<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 4 Backend Components · fetched 2026-11-12 -->

# Backend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/__init__.py
- backend/app/api/routers/__init__.py
- backend/app/main.py

</details>



## Purpose and Scope

This document provides a comprehensive overview of the backend components in the Arboris system, organized by functional area. It covers the module structure, application initialization, and how different backend subsystems interconnect. 

For detailed documentation of specific subsystems:
- Core functionality (configuration, security, dependencies): see [Core Modules](#4.1)
- Database layer (models, sessions, initialization): see [Database Layer](#4.2)  
- REST API endpoints: see [API Routers](#4.3)

For architectural patterns and design decisions, see [Backend Architecture](#3.2).

---

## Module Organization

The backend codebase is organized into a hierarchical structure with clear separation of concerns:

```
backend/app/
├── core/              # Core utilities and configuration
│   ├── config.py      # Settings management
│   ├── security.py    # Authentication and security
│   └── dependencies.py # FastAPI dependency injection
├── db/                # Database layer
│   ├── base.py        # Base model definitions
│   ├── session.py     # Session management
│   └── init_db.py     # Database initialization
├── models/            # SQLAlchemy ORM models
├── services/          # Business logic layer
│   └── prompt_service.py # Prompt management service
├── api/               # REST API layer
│   └── routers/       # API endpoint routers
│       ├── auth.py    # Authentication endpoints
│       ├── novels.py  # Novel management endpoints
│       ├── writer.py  # Writing assistance endpoints
│       ├── admin.py   # Administrative endpoints
│       ├── updates.py # System updates endpoints
│       └── llm_config.py # LLM configuration endpoints
└── main.py            # Application entry point
```

This structure follows a layered architecture pattern where:
- **Core modules** provide foundational functionality used across the application
- **Database layer** abstracts data persistence and ORM models
- **Services layer** implements business logic and orchestrates operations
- **API layer** exposes HTTP endpoints and handles request/response serialization

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13]()

---

## Application Entry Point

### FastAPI Application Initialization

The `main.py` module serves as the application entry point and orchestrates the assembly of all backend components.

#### Main Application Flow Diagram

```mermaid
graph TD
    main["main.py"]
    app["FastAPI app instance"]
    lifespan["lifespan() context manager"]
    init_db["init_db()"]
    preload["PromptService.preload()"]
    cors["CORSMiddleware"]
    api_router["api_router"]
    health["health_check endpoints"]
    
    main --> app
    app --> lifespan
    lifespan --> init_db
    lifespan --> preload
    app --> cors
    app --> api_router
    app --> health
    
    init_db -.->|"creates tables"| db[("Database")]
    preload -.->|"caches prompts"| cache["In-memory cache"]
```

**Sources:** [backend/app/main.py:67-106]()

### Key Components in main.py

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `lifespan` | Async context manager for startup/shutdown logic | [backend/app/main.py:67-74]() |
| `app` | FastAPI application instance | [backend/app/main.py:77-82]() |
| CORSMiddleware | Cross-origin resource sharing configuration | [backend/app/main.py:85-91]() |
| `api_router` | Aggregated router from all API modules | [backend/app/main.py:93]() |
| `health_check` | Health monitoring endpoints | [backend/app/main.py:97-105]() |

### Logging Configuration

The application configures structured logging with level control via `settings.logging_level`. Loggers are organized by namespace:

- `backend.*` - Backend module loggers
- `app.*` - Application-level loggers  
- `backend.api.*` - API layer loggers
- `backend.services.*` - Service layer loggers

**Sources:** [backend/app/main.py:17-64]()

---

## API Router Aggregation

The API layer uses FastAPI's `APIRouter` to organize endpoints into logical groups. The root router aggregates all sub-routers in a centralized location.

### Router Composition Diagram

```mermaid
graph LR
    api_router["api_router<br/>(APIRouter)"]
    auth_router["auth.router<br/>/api/auth/*"]
    novels_router["novels.router<br/>/api/novels/*"]
    writer_router["writer.router<br/>/api/writer/*"]
    admin_router["admin.router<br/>/api/admin/*"]
    updates_router["updates.router<br/>/api/updates/*"]
    llm_config_router["llm_config.router<br/>/api/llm-config/*"]
    
    api_router --> auth_router
    api_router --> novels_router
    api_router --> writer_router
    api_router --> admin_router
    api_router --> updates_router
    api_router --> llm_config_router
    
    main["main.py"] --> api_router
```

**Sources:** [backend/app/api/routers/__init__.py:1-13](), [backend/app/main.py:93]()

### Router Module Imports

The router aggregation is defined in [backend/app/api/routers/__init__.py:3]() with imports:

```python
from . import admin, auth, llm_config, novels, updates, writer
```

Each router is then included in sequence [backend/app/api/routers/__init__.py:7-12]():

```python
api_router.include_router(auth.router)
api_router.include_router(novels.router)
api_router.include_router(writer.router)
api_router.include_router(admin.router)
api_router.include_router(updates.router)
api_router.include_router(llm_config.router)
```

**Sources:** [backend/app/api/routers/__init__.py:1-13]()

---

## Module Categories

### Core Modules

Core modules provide fundamental infrastructure used throughout the backend:

| Module | File Path | Primary Responsibility |
|--------|-----------|----------------------|
| Configuration | `core/config.py` | Environment variable management and settings via `Settings` class |
| Security | `core/security.py` | Password hashing, JWT token generation/validation |
| Dependencies | `core/dependencies.py` | FastAPI dependency injection for auth and database sessions |

See [Core Modules](#4.1) for detailed documentation.

**Sources:** [backend/app/main.py:10]()

---

### Database Layer

The database layer provides ORM models and session management:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Session Factory | `db/session.py` | Creates `AsyncSessionLocal` for database connections |
| Models | `models/*` | SQLAlchemy ORM model definitions |
| Initialization | `db/init_db.py` | Database schema creation and default data via `init_db()` |
| Base | `db/base.py` | Common base classes for models |

The `init_db()` function is called during application startup in the lifespan context manager [backend/app/main.py:70]().

See [Database Layer](#4.2) for detailed documentation.

**Sources:** [backend/app/main.py:11-13,70]()

---

### Services Layer

Services encapsulate business logic and orchestrate operations across multiple models or external systems:

| Service | File Path | Responsibility |
|---------|-----------|---------------|
| PromptService | `services/prompt_service.py` | Manages system prompts with in-memory caching via `preload()` |

The `PromptService.preload()` method is called during startup [backend/app/main.py:71-73]() to warm the cache:

```python
async with AsyncSessionLocal() as session:
    prompt_service = PromptService(session)
    await prompt_service.preload()
```

Additional services exist for novel management, user management, LLM integration, and other business operations. These services are used by API routers to implement endpoint logic.

**Sources:** [backend/app/main.py:12,71-73]()

---

### API Routers

API routers define REST endpoints organized by functional domain:

| Router Module | URL Prefix | Functional Area |
|---------------|------------|-----------------|
| `auth.py` | `/api/auth/*` | User registration, login, OAuth, tokens |
| `novels.py` | `/api/novels/*` | Novel CRUD, concept development, blueprints |
| `writer.py` | `/api/writer/*` | Chapter generation, version management, outlines |
| `admin.py` | `/api/admin/*` | User management, system config, statistics |
| `updates.py` | `/api/updates/*` | System update logs and announcements |
| `llm_config.py` | `/api/llm-config/*` | User-specific LLM configuration |

Each router module exports a `router` object of type `APIRouter` that is included in the main `api_router`. See [API Routers](#4.3) for endpoint-level documentation.

**Sources:** [backend/app/api/routers/__init__.py:3,7-12]()

---

## Application Lifecycle

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Lifespan as lifespan()
    participant InitDB as init_db()
    participant DB as Database
    participant PromptSvc as PromptService
    participant App as FastAPI app
    
    Main->>App: Create FastAPI instance
    Main->>App: Add CORSMiddleware
    Main->>App: Include api_router
    App->>Lifespan: Enter startup context
    Lifespan->>InitDB: await init_db()
    InitDB->>DB: Create tables, load defaults
    Lifespan->>PromptSvc: Create PromptService(session)
    Lifespan->>PromptSvc: await preload()
    PromptSvc->>PromptSvc: Cache prompts in memory
    Lifespan-->>App: Startup complete
    App->>App: Ready to accept requests
```

**Sources:** [backend/app/main.py:67-93]()

### Request Handling Flow

```mermaid
graph TD
    Request["HTTP Request"]
    CORS["CORSMiddleware"]
    Router["api_router"]
    SubRouter["Sub-router<br/>(auth/novels/writer/etc)"]
    Endpoint["Endpoint Handler"]
    Deps["Dependencies<br/>(auth, db session)"]
    Service["Service Layer"]
    Model["ORM Models"]
    DB[("Database")]
    Response["HTTP Response"]
    
    Request --> CORS
    CORS --> Router
    Router --> SubRouter
    SubRouter --> Endpoint
    Endpoint --> Deps
    Deps --> Endpoint
    Endpoint --> Service
    Service --> Model
    Model --> DB
    DB --> Model
    Model --> Service
    Service --> Endpoint
    Endpoint --> Response
```

The request flow demonstrates:
1. CORS validation via middleware
2. Router dispatching to appropriate sub-router
3. Dependency injection for authentication and database sessions
4. Service layer processing business logic
5. ORM model interaction with database
6. Response serialization and return

**Sources:** [backend/app/main.py:85-93]()

---

## Health Monitoring

The application exposes health check endpoints at both `/health` and `/api/health` [backend/app/main.py:97-98]():

```python
@app.get("/health", tags=["Health"])
@app.get("/api/health", tags=["Health"])
async def health_check():
    """健康检查接口，返回应用状态。"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": "1.0.0",
    }
```

These endpoints are used for:
- Docker container health checks
- Load balancer health probes
- Monitoring system integration

**Sources:** [backend/app/main.py:97-105]()

---

## Configuration Integration

All backend components access configuration through the `Settings` class imported from `core.config` [backend/app/main.py:10](). The settings are referenced throughout the application:

- Application metadata: `settings.app_name`, `settings.debug` [backend/app/main.py:78-79]()
- Logging levels: `settings.logging_level` [backend/app/main.py:34,39,44,49,54]()
- Database connections (in db/session.py)
- External service configuration (LLM APIs, SMTP, OAuth)

See [Configuration Management](#4.1.1) for detailed configuration documentation.

**Sources:** [backend/app/main.py:10,34-54,78-79]()

---

## Summary

The backend is structured as a modular FastAPI application with clear separation between:

- **Core infrastructure** providing configuration, security, and dependency injection
- **Database layer** handling persistence through SQLAlchemy ORM
- **Services layer** implementing business logic
- **API layer** exposing REST endpoints through organized routers

The application initialization process in `main.py` orchestrates component assembly, configures logging and middleware, and ensures proper startup sequencing through the async lifespan context manager. All routers are aggregated through a single `api_router` that maintains a clean module structure.

For implementation details of specific components, refer to the child pages [Core Modules](#4.1), [Database Layer](#4.2), and [API Routers](#4.3).

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13]()

---

