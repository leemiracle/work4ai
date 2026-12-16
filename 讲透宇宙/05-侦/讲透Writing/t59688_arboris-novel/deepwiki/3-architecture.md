<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 3 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/routers/__init__.py
- backend/app/main.py

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Arboris system architecture, covering the major components, their interactions, and the overall design philosophy. It describes the high-level structure of the application, the technology stack, and the flow of requests and data through the system.

For detailed information about specific areas:
- System-level overview and technology decisions: see [System Overview](#3.1)
- Backend implementation details: see [Backend Architecture](#3.2)
- Database schema and ORM models: see [Database Design](#3.3)
- LLM, email, and OAuth integrations: see [External Integrations](#3.4)

---

## System Architecture Overview

Arboris is a full-stack web application designed to assist novel writers with AI-powered tools. The system follows a three-tier architecture with a clear separation between presentation (Vue frontend), business logic (FastAPI backend), and data persistence (SQLite/MySQL database).

### High-Level Component Diagram

```mermaid
graph TB
    User["User (Web Browser)"]
    Frontend["Frontend Application<br/>(Vue.js + TailwindCSS)"]
    FastAPIApp["FastAPI Application<br/>(app.main:app)"]
    APIRouter["api_router<br/>(api.routers.__init__)"]
    
    AuthRouter["auth.router<br/>(api.routers.auth)"]
    NovelsRouter["novels.router<br/>(api.routers.novels)"]
    WriterRouter["writer.router<br/>(api.routers.writer)"]
    AdminRouter["admin.router<br/>(api.routers.admin)"]
    UpdatesRouter["updates.router<br/>(api.routers.updates)"]
    LLMConfigRouter["llm_config.router<br/>(api.routers.llm_config)"]
    
    Services["Service Layer<br/>(services/*)"]
    Models["ORM Models<br/>(models/*)"]
    AsyncSessionLocal["AsyncSessionLocal<br/>(db.session)"]
    Database[("Database<br/>(SQLite/MySQL)")]
    
    ExternalLLM["LLM API<br/>(OpenAI Compatible)"]
    VectorDB[("LibSQL Vector DB")]
    SMTP["SMTP Server"]
    OAuth["Linux.do OAuth"]
    
    User --> Frontend
    Frontend -- "REST API" --> FastAPIApp
    FastAPIApp --> APIRouter
    
    APIRouter --> AuthRouter
    APIRouter --> NovelsRouter
    APIRouter --> WriterRouter
    APIRouter --> AdminRouter
    APIRouter --> UpdatesRouter
    APIRouter --> LLMConfigRouter
    
    AuthRouter --> Services
    NovelsRouter --> Services
    WriterRouter --> Services
    AdminRouter --> Services
    UpdatesRouter --> Services
    LLMConfigRouter --> Services
    
    Services --> Models
    Services --> AsyncSessionLocal
    AsyncSessionLocal --> Database
    
    Services --> ExternalLLM
    Services --> VectorDB
    Services --> SMTP
    AuthRouter --> OAuth
```

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13](), [README.md:1-215]()

---

## Technology Stack

The system is built on modern, production-ready technologies chosen for developer productivity and operational simplicity.

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Vue.js 3 + TailwindCSS | Reactive UI framework with utility-first styling |
| **Backend** | Python 3.10+ with FastAPI | High-performance async web framework with automatic API documentation |
| **Database** | SQLite (default) or MySQL | Relational data storage with support for embedded or server-based deployment |
| **Vector DB** | LibSQL | Embedding storage for RAG (Retrieval-Augmented Generation) |
| **AI Integration** | OpenAI API (compatible) | Large Language Model integration for content generation |
| **Authentication** | JWT + OAuth 2.0 | Token-based authentication with optional social login |
| **Email** | SMTP | User verification and notifications |
| **Deployment** | Docker + Docker Compose | Containerized deployment with orchestration |
| **ORM** | SQLAlchemy 2.0 (async) | Asynchronous database access layer |

**Sources:** [README.md:134-141](), [backend/app/main.py:1-106]()

---

## Application Structure

### FastAPI Application Initialization

The main application is defined in `backend/app/main.py` and follows a structured initialization sequence:

```mermaid
flowchart TD
    Start["Application Startup"]
    LogConfig["Configure Logging<br/>(dictConfig)"]
    Lifespan["lifespan Context Manager"]
    InitDB["init_db()<br/>(db.init_db)"]
    PreloadPrompts["PromptService.preload()<br/>(services.prompt_service)"]
    CreateApp["Create FastAPI Instance<br/>(app)"]
    AddCORS["Add CORSMiddleware"]
    IncludeRouter["Include api_router<br/>(api.routers)"]
    HealthCheck["Register Health Endpoints<br/>(/health, /api/health)"]
    Ready["Application Ready"]
    
    Start --> LogConfig
    LogConfig --> CreateApp
    CreateApp --> Lifespan
    Lifespan --> InitDB
    InitDB --> PreloadPrompts
    PreloadPrompts --> AddCORS
    AddCORS --> IncludeRouter
    IncludeRouter --> HealthCheck
    HealthCheck --> Ready
```

**Sources:** [backend/app/main.py:17-106]()

### Key Application Components

1. **Logging Configuration** [backend/app/main.py:17-64]()
   - Structured logging with configurable levels via `settings.logging_level`
   - Separate loggers for different modules: `backend`, `app`, `backend.app`, `backend.api`, `backend.services`

2. **Lifespan Management** [backend/app/main.py:67-74]()
   - Asynchronous context manager using `@asynccontextmanager`
   - Database initialization via `init_db()`
   - Prompt cache preloading via `PromptService.preload()`

3. **CORS Middleware** [backend/app/main.py:85-91]()
   - Configured to allow all origins in development (should be restricted in production)
   - Supports credentials and all HTTP methods/headers

4. **Router Aggregation** [backend/app/api/routers/__init__.py:1-13]()
   - Central `api_router` aggregates all sub-routers
   - Modular organization by functional area

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13]()

---

## Request Flow Architecture

### HTTP Request Processing Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant CORS["CORSMiddleware"]
    participant FastAPI["FastAPI App"]
    participant Router["APIRouter"]
    participant Dependency["Dependencies<br/>(get_db, get_current_user)"]
    participant Endpoint["Endpoint Function"]
    participant Service["Service Layer"]
    participant DB["AsyncSessionLocal"]
    participant External["External APIs<br/>(LLM, SMTP, etc.)"]
    
    Client->>CORS: HTTP Request
    CORS->>FastAPI: Validated Request
    FastAPI->>Router: Route to Endpoint
    Router->>Dependency: Inject Dependencies
    Dependency->>DB: Create Session
    Dependency->>Endpoint: Provide session, user
    Endpoint->>Service: Call Business Logic
    Service->>DB: Query/Update Data
    Service->>External: External Service Calls
    External-->>Service: Response
    DB-->>Service: Data
    Service-->>Endpoint: Result
    Endpoint-->>Client: JSON Response
```

**Sources:** [backend/app/main.py:77-106]()

### Router Hierarchy

The application organizes endpoints into six main routers, each handling a distinct functional area:

```mermaid
graph LR
    APIRouter["api_router"]
    
    Auth["auth.router<br/>Authentication & User Mgmt"]
    Novels["novels.router<br/>Novel CRUD & Concepts"]
    Writer["writer.router<br/>Chapter Generation"]
    Admin["admin.router<br/>System Administration"]
    Updates["updates.router<br/>Update Logs"]
    LLMConfig["llm_config.router<br/>User LLM Settings"]
    
    APIRouter --> Auth
    APIRouter --> Novels
    APIRouter --> Writer
    APIRouter --> Admin
    APIRouter --> Updates
    APIRouter --> LLMConfig
    
    Auth --> AuthEndpoints["- /api/auth/users<br/>- /api/auth/token<br/>- /api/auth/oauth/*"]
    Novels --> NovelEndpoints["- /api/novels<br/>- /api/novels/{id}<br/>- /api/novels/{id}/concepts"]
    Writer --> WriterEndpoints["- /api/writer/chapters<br/>- /api/writer/outlines<br/>- /api/writer/evaluate"]
    Admin --> AdminEndpoints["- /api/admin/users<br/>- /api/admin/prompts<br/>- /api/admin/stats"]
    Updates --> UpdateEndpoints["- /api/updates"]
    LLMConfig --> LLMEndpoints["- /api/llm-config"]
```

**Sources:** [backend/app/api/routers/__init__.py:1-13]()

---

## Data Flow Architecture

### Service Layer Pattern

Arboris implements a service layer pattern where routers delegate business logic to service classes. This provides clean separation of concerns and improves testability.

```mermaid
graph TD
    Router["API Router<br/>(Endpoint Handler)"]
    Service["Service Class<br/>(Business Logic)"]
    Model["SQLAlchemy Model<br/>(ORM)"]
    Session["AsyncSession<br/>(Database Connection)"]
    External["External Service<br/>(LLM, Email, etc.)"]
    
    Router -- "1. Call service method" --> Service
    Service -- "2. Query/Create/Update" --> Model
    Model -- "3. Execute SQL" --> Session
    Service -- "4. Call external API" --> External
    Service -- "5. Return result" --> Router
    
    style Service fill:#f9f9f9
```

**Sources:** [backend/app/api/routers/__init__.py:1-13]()

### Database Session Management

Database sessions are managed using FastAPI's dependency injection system:

```mermaid
flowchart LR
    Request["HTTP Request"]
    GetDB["get_db() Dependency<br/>(core.dependencies)"]
    AsyncSessionLocal["AsyncSessionLocal<br/>(db.session)"]
    YieldSession["Yield Session"]
    EndpointExec["Endpoint Execution"]
    CloseSession["Close Session"]
    Response["HTTP Response"]
    
    Request --> GetDB
    GetDB --> AsyncSessionLocal
    AsyncSessionLocal --> YieldSession
    YieldSession --> EndpointExec
    EndpointExec --> CloseSession
    CloseSession --> Response
```

This pattern ensures that:
- Each request gets its own database session
- Sessions are automatically closed after request completion
- Transactions are properly managed
- Database connections are efficiently pooled

**Sources:** [backend/app/main.py:1-106]()

---

## Configuration Management

### Settings Loading and Propagation

Configuration is centralized in the `Settings` class using Pydantic's `BaseSettings`:

```mermaid
graph TD
    EnvFile[".env File"]
    EnvVars["Environment Variables"]
    Settings["Settings Class<br/>(core.config)"]
    
    App["FastAPI App"]
    DB["Database Config"]
    LLM["LLM Client Config"]
    Email["SMTP Config"]
    Auth["JWT Config"]
    
    EnvFile --> Settings
    EnvVars --> Settings
    
    Settings --> App
    Settings --> DB
    Settings --> LLM
    Settings --> Email
    Settings --> Auth
```

The `settings` instance is a global singleton that provides type-safe access to all configuration values throughout the application.

**Sources:** [backend/app/main.py:10-10](), [README.md:99-115]()

---

## Deployment Architecture

### Docker Compose Orchestration

The system supports multiple deployment configurations through Docker Compose profiles:

```mermaid
graph TB
    Compose["docker-compose.yml"]
    
    Backend["backend Service<br/>(FastAPI Container)"]
    Frontend["frontend Service<br/>(Nginx + Vue Build)"]
    MySQL["mysql Service<br/>(MySQL 8.0)<br/>--profile mysql"]
    
    SQLiteVol[("SQLite Volume<br/>(default storage)")]
    MySQLVol[("MySQL Volume")]
    
    Compose --> Backend
    Compose --> Frontend
    Compose --> MySQL
    
    Backend -- "DB_PROVIDER=sqlite" --> SQLiteVol
    Backend -- "DB_PROVIDER=mysql" --> MySQL
    MySQL --> MySQLVol
```

**Deployment Modes:**

| Mode | Command | Database |
|------|---------|----------|
| **SQLite (default)** | `docker compose up -d` | Embedded SQLite in volume |
| **MySQL (containerized)** | `DB_PROVIDER=mysql docker compose --profile mysql up -d` | MySQL container included |
| **MySQL (external)** | `DB_PROVIDER=mysql docker compose up -d` | External MySQL server (configured in `.env`) |

**Sources:** [README.md:62-96]()

---

## Security Architecture

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant AuthRouter["auth.router"]
    participant Security["core.security"]
    participant DB["Database"]
    participant OAuth["OAuth Provider"]
    
    alt Standard Login
        User->>Frontend: Enter credentials
        Frontend->>AuthRouter: POST /api/auth/token
        AuthRouter->>DB: Verify user
        AuthRouter->>Security: create_access_token()
        Security-->>AuthRouter: JWT Token
        AuthRouter-->>Frontend: Token + User Data
    else OAuth Login
        User->>Frontend: Click OAuth login
        Frontend->>AuthRouter: GET /api/auth/oauth/authorize
        AuthRouter-->>OAuth: Redirect to OAuth
        OAuth-->>AuthRouter: Callback with code
        AuthRouter->>OAuth: Exchange code for token
        OAuth-->>AuthRouter: User info
        AuthRouter->>DB: Create/Update user
        AuthRouter->>Security: create_access_token()
        Security-->>AuthRouter: JWT Token
        AuthRouter-->>Frontend: Token + User Data
    end
    
    Frontend->>Frontend: Store token
    Frontend->>AuthRouter: API requests with<br/>Authorization: Bearer {token}
```

**Security Components:**

1. **Password Hashing**: Uses bcrypt for secure password storage (handled by `core.security`)
2. **JWT Tokens**: Stateless authentication tokens with configurable expiration
3. **Dependency-Based Protection**: `get_current_user` dependency protects authenticated endpoints
4. **OAuth 2.0**: Optional Linux.do OAuth integration for social login

**Sources:** [README.md:99-115]()

---

## Monitoring and Health Checks

The application exposes health check endpoints for monitoring and orchestration:

```mermaid
graph LR
    Monitor["Monitoring System<br/>(Docker, K8s, etc.)"]
    Health1["/health"]
    Health2["/api/health"]
    Response["{ status: 'healthy',<br/>  app: '...',<br/>  version: '1.0.0' }"]
    
    Monitor --> Health1
    Monitor --> Health2
    Health1 --> Response
    Health2 --> Response
```

Both endpoints return identical health status and are designed for different routing scenarios (with or without `/api` prefix).

**Sources:** [backend/app/main.py:96-106]()

---

## Summary

The Arboris architecture is designed with these core principles:

1. **Modularity**: Clear separation between routers, services, and models
2. **Async-First**: Leverages Python's async/await for high concurrency
3. **Configurability**: Environment-based configuration for different deployment scenarios
4. **Extensibility**: Service layer pattern allows easy addition of new features
5. **Deployment Flexibility**: Supports both embedded (SQLite) and server-based (MySQL) databases
6. **Security**: JWT-based authentication with optional OAuth integration

For implementation details on specific subsystems, refer to the child pages under this Architecture section.

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13](), [README.md:1-215]()

---

