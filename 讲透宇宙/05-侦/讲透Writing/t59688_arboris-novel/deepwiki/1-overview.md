<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gitignore
- README.md

</details>



## Purpose and Scope

This document provides a high-level introduction to the Arboris system, an AI-assisted novel writing application. It covers the system's purpose, technology stack, architectural design, and major components. For detailed setup instructions, see [Getting Started](#2). For in-depth architectural documentation, see [Architecture](#3). For component-level documentation, see [Backend Components](#4).

## System Purpose

Arboris is a self-hosted web application designed to assist fiction writers throughout the creative process. The system provides:

- **Novel project management**: Create and organize multiple writing projects with metadata, genres, and publication status tracking
- **World-building tools**: Manage characters, locations, factions, and other story elements with structured attributes
- **Outline generation**: Develop story structures through AI-assisted concept development and blueprint creation
- **Chapter writing**: Generate, revise, and manage chapter content with multi-version support and evaluation
- **Knowledge persistence**: Store and retrieve contextual information to maintain story consistency across chapters

The system integrates Large Language Models (LLMs) to provide intelligent writing assistance while maintaining user control over the creative process.

Sources: [README.md:1-58]()

## Technology Stack

Arboris uses the following technologies:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend Framework | FastAPI | Asynchronous REST API server with automatic OpenAPI documentation |
| Backend Language | Python 3.10+ | Core application logic and service layer |
| ORM | SQLAlchemy (async) | Database abstraction and model definitions |
| Primary Database | SQLite or MySQL | Relational data storage for users, novels, chapters, etc. |
| Vector Database | LibSQL | Embedding storage for retrieval-augmented generation (RAG) |
| Frontend Framework | Vue.js 3 | Reactive user interface components |
| Frontend Styling | TailwindCSS | Utility-first CSS framework |
| Authentication | JWT + OAuth (Linux.do) | Token-based authentication with optional social login |
| LLM Integration | OpenAI API (compatible) | AI-powered content generation and analysis |
| Email Delivery | SMTP | User verification and notifications |
| Containerization | Docker + Docker Compose | Deployment orchestration and environment isolation |

Sources: [README.md:134-140]()

## System Architecture

### Overall Architecture

The following diagram illustrates the high-level system architecture and component relationships:

```mermaid
graph TB
    User["User<br/>(Web Browser)"]
    Frontend["Frontend<br/>Vue.js App<br/>(Port 80/443)"]
    Backend["Backend<br/>app/main.py<br/>FastAPI App<br/>(Port 8000)"]
    DB[("Primary Database<br/>SQLite or MySQL<br/>(User data, Novels, Chapters)")]
    VectorDB[("Vector Database<br/>LibSQL<br/>(Embeddings)")]
    LLM["LLM API<br/>OpenAI Compatible<br/>(Content Generation)"]
    SMTP["SMTP Server<br/>(Email Verification)"]
    OAuth["OAuth Provider<br/>Linux.do<br/>(Social Login)"]
    Storage[("Persistent Storage<br/>SQLite File or<br/>Docker Volume")]
    
    User -->|"HTTP/HTTPS"| Frontend
    Frontend -->|"REST API<br/>/api/*"| Backend
    Backend -->|"SQLAlchemy ORM<br/>app/db/session.py"| DB
    Backend -->|"app/services/llm_service.py"| LLM
    Backend -->|"app/services/email_service.py"| SMTP
    Backend -->|"app/api/routers/auth.py"| OAuth
    Backend -->|"RAG Queries"| VectorDB
    DB -.->|"Persists to"| Storage
    VectorDB -.->|"Persists to"| Storage
```

**Key Architectural Characteristics:**

- **Three-tier architecture**: Presentation (Vue), Application (FastAPI), Data (SQLite/MySQL)
- **API-first design**: Frontend communicates exclusively through REST endpoints defined in `app/api/routers/`
- **Asynchronous I/O**: Backend uses async/await patterns for database and external API calls
- **Stateless authentication**: JWT tokens stored client-side, no server-side session storage
- **Containerized deployment**: All components run in Docker containers orchestrated by Docker Compose

Sources: [README.md:62-115]()

### Backend Component Structure

The backend is organized into distinct layers following a modular architecture:

```mermaid
graph TD
    Main["app/main.py<br/>FastAPI Application"]
    Router["app/api/api.py<br/>Main Router"]
    
    AuthRouter["app/api/routers/auth.py<br/>Authentication"]
    NovelsRouter["app/api/routers/novels.py<br/>Novel Management"]
    WriterRouter["app/api/routers/writer.py<br/>Chapter Writing"]
    AdminRouter["app/api/routers/admin.py<br/>Administration"]
    LLMConfigRouter["app/api/routers/llm_config.py<br/>LLM Config"]
    UpdatesRouter["app/api/routers/updates.py<br/>System Updates"]
    
    Services["app/services/<br/>Business Logic Layer"]
    Models["app/models/<br/>SQLAlchemy ORM Models"]
    DBSession["app/db/session.py<br/>Database Session Management"]
    DBBase["app/db/base.py<br/>Model Base Class"]
    
    Config["app/core/config.py<br/>Settings Class"]
    Security["app/core/security.py<br/>Password & JWT Handling"]
    Dependencies["app/core/dependencies.py<br/>FastAPI Dependencies"]
    
    Main --> Router
    Router --> AuthRouter
    Router --> NovelsRouter
    Router --> WriterRouter
    Router --> AdminRouter
    Router --> LLMConfigRouter
    Router --> UpdatesRouter
    
    AuthRouter --> Services
    NovelsRouter --> Services
    WriterRouter --> Services
    AdminRouter --> Services
    LLMConfigRouter --> Services
    UpdatesRouter --> Services
    
    Services --> Models
    Models --> DBSession
    DBSession --> DBBase
    
    Main --> Config
    Main --> DBSession
    Main --> Security
    Main --> Dependencies
    
    AuthRouter --> Security
    AuthRouter --> Dependencies
    Services --> Config
```

**Layer Responsibilities:**

- **Routers** (`app/api/routers/`): Define REST endpoints, validate request/response schemas, handle HTTP concerns
- **Services** (`app/services/`): Implement business logic, coordinate between database and external APIs
- **Models** (`app/models/`): Define database schema using SQLAlchemy ORM declarative classes
- **Core** (`app/core/`): Provide cross-cutting concerns (configuration, security, dependency injection)
- **Database** (`app/db/`): Manage database connections, sessions, and initialization

Sources: Provided architecture diagrams

## Core Components

### FastAPI Application Entry Point

The main application is initialized in `app/main.py`, which:

- Creates the FastAPI application instance
- Configures CORS middleware for frontend communication
- Includes all API routers under the `/api` prefix
- Sets up application lifecycle events (startup/shutdown)
- Serves static files and the frontend SPA

The application exposes automatic OpenAPI documentation at `/docs` and `/redoc`.

### Configuration System

Configuration is centralized in the `Settings` class defined in `app/core/config.py`. This class uses Pydantic's `BaseSettings` to load and validate environment variables from `.env` files. Key configuration categories include:

- **Database**: Connection strings, provider selection (SQLite/MySQL)
- **Security**: JWT secret key, token expiration, password requirements
- **LLM Integration**: API endpoints, model names, API keys
- **Email**: SMTP server configuration for user verification
- **OAuth**: Linux.do OAuth application credentials
- **Admin**: Default administrator account credentials
- **Feature Flags**: User registration toggle, email verification requirements

The `Settings` instance is accessed throughout the application using FastAPI's dependency injection system.

### Authentication and Security

The authentication system is implemented in `app/core/security.py` and `app/api/routers/auth.py`:

- **Password Security**: Uses bcrypt hashing via `passlib` library
- **JWT Tokens**: Created and validated using the `python-jose` library with HS256 algorithm
- **Token Flow**: Login returns access token; subsequent requests include token in `Authorization` header
- **OAuth Integration**: Supports Linux.do OAuth 2.0 flow with PKCE
- **Email Verification**: Optional email verification with time-limited codes
- **Dependency Guards**: `get_current_user()` and `get_current_admin()` dependencies enforce authentication requirements

Sources: [README.md:106-111]()

### Database Layer

The database layer provides an abstraction over SQLite and MySQL:

- **Session Management**: `app/db/session.py` creates async SQLAlchemy sessions using connection pooling
- **Model Base**: `app/db/base.py` defines the declarative base class for ORM models
- **Models**: Located in `app/models/`, define tables for User, Novel, Chapter, Character, Location, Faction, Outline, etc.
- **Initialization**: Database tables are created on first startup using `Base.metadata.create_all()`
- **Default Data**: Admin user and default prompts are seeded during initialization

The system supports switching between SQLite and MySQL by changing the `DB_PROVIDER` environment variable.

Sources: Provided architecture diagrams

### API Router Structure

The API is organized into six primary router modules:

| Router | Path Prefix | Purpose |
|--------|------------|---------|
| `auth.py` | `/api/auth` | User registration, login, token refresh, OAuth callback, email verification |
| `novels.py` | `/api/novels` | CRUD operations for novels, characters, locations, factions, concepts, blueprints |
| `writer.py` | `/api/writer` | Chapter generation, outline management, version selection, content evaluation |
| `admin.py` | `/api/admin` | User management, system statistics, prompt templates, global configuration |
| `llm_config.py` | `/api/llm-config` | User-specific LLM API configuration (custom API keys, base URLs, models) |
| `updates.py` | `/api/updates` | System update logs and announcement retrieval |

Each router follows REST conventions and returns standardized JSON responses.

Sources: Provided architecture diagrams

## Data Flow Patterns

### Novel Writing Workflow

The typical data flow for AI-assisted chapter writing:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend as "Backend<br/>app/api/routers/writer.py"
    participant Service as "Service Layer<br/>app/services/"
    participant DB as "Database<br/>SQLAlchemy"
    participant LLM as "LLM API<br/>OpenAI Compatible"
    participant VectorDB as "Vector DB<br/>LibSQL"

    User->>Frontend: "Request chapter generation"
    Frontend->>Backend: "POST /api/writer/generate-chapter"
    Backend->>Service: "Call chapter generation service"
    Service->>DB: "Load novel, outline, characters"
    Service->>VectorDB: "Retrieve relevant context<br/>(RAG query)"
    Service->>LLM: "Send prompt with context"
    LLM-->>Service: "Return generated content"
    Service->>DB: "Store chapter version"
    Service-->>Backend: "Return chapter data"
    Backend-->>Frontend: "JSON response"
    Frontend-->>User: "Display generated chapter"
```

This pattern demonstrates:
- **Context retrieval**: Previous chapters and character details are loaded to maintain story consistency
- **RAG integration**: Vector database provides semantically relevant background information
- **Version management**: Multiple generation attempts are stored for comparison
- **Asynchronous processing**: Long-running LLM calls are handled using async/await patterns

Sources: Provided architecture diagrams

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant AuthRouter as "app/api/routers/auth.py"
    participant Security as "app/core/security.py"
    participant DB as "Database"
    participant SMTP as "SMTP Server"
    participant OAuth as "Linux.do OAuth"

    alt Email/Password Registration
        User->>Frontend: "Register with email/password"
        Frontend->>AuthRouter: "POST /api/auth/users"
        AuthRouter->>Security: "hash_password()"
        AuthRouter->>DB: "Create user record"
        AuthRouter->>SMTP: "Send verification code"
        SMTP-->>User: "Verification email"
        User->>Frontend: "Enter verification code"
        Frontend->>AuthRouter: "POST /api/auth/verify-email"
        AuthRouter->>DB: "Mark email as verified"
    end

    alt OAuth Login
        User->>Frontend: "Login with Linux.do"
        Frontend->>OAuth: "Redirect to authorization URL"
        OAuth-->>Frontend: "Authorization code"
        Frontend->>AuthRouter: "POST /api/auth/oauth/callback"
        AuthRouter->>OAuth: "Exchange code for token"
        OAuth-->>AuthRouter: "Access token"
        AuthRouter->>OAuth: "Fetch user info"
        AuthRouter->>DB: "Create or update user"
    end

    AuthRouter->>Security: "create_access_token()"
    AuthRouter-->>Frontend: "JWT token"
    Frontend-->>User: "Logged in"
```

Sources: Provided architecture diagrams, [README.md:106-111]()

## Deployment Models

Arboris supports three primary deployment configurations:

### Docker Compose with SQLite (Default)

The simplest deployment uses a single container with SQLite:

```mermaid
graph LR
    Compose["docker-compose.yml<br/>Orchestration"]
    AppContainer["arboris Container<br/>Backend + Frontend<br/>Port 8000"]
    SQLiteVol[("Docker Volume<br/>arboris-storage<br/>SQLite Database")]
    
    Compose -->|"Defines"| AppContainer
    AppContainer -->|"Mounts"| SQLiteVol
```

**Characteristics:**
- Single container deployment
- SQLite database file stored in Docker volume
- Suitable for single-user or small team deployments
- No external database management required

### Docker Compose with MySQL (Included)

Uses Docker Compose profiles to add a MySQL container:

```mermaid
graph LR
    Compose["docker-compose.yml<br/>--profile mysql"]
    AppContainer["arboris Container<br/>Backend + Frontend"]
    MySQLContainer["MySQL Container<br/>Database Server"]
    MySQLVol[("Docker Volume<br/>mysql-data")]
    
    Compose -->|"Defines"| AppContainer
    Compose -->|"Defines"| MySQLContainer
    AppContainer -->|"DB_PROVIDER=mysql"| MySQLContainer
    MySQLContainer -->|"Mounts"| MySQLVol
```

**Characteristics:**
- Two-container deployment
- MySQL container managed by Docker Compose
- Better performance for concurrent users
- Automatic database initialization

### Docker Compose with External MySQL

Connects to an existing MySQL server:

```mermaid
graph LR
    Compose["docker-compose.yml<br/>No MySQL Profile"]
    AppContainer["arboris Container<br/>Backend + Frontend"]
    ExternalDB[("External MySQL<br/>User-Managed")]
    
    Compose -->|"Defines"| AppContainer
    AppContainer -->|"DB_PROVIDER=mysql<br/>DB_HOST=external-host"| ExternalDB
```

**Characteristics:**
- Single container deployment (app only)
- Connects to pre-existing MySQL instance
- Suitable for shared hosting environments
- Requires manual database creation and credential configuration

Sources: [README.md:64-96]()

## Configuration and Environment Variables

Configuration is managed through environment variables loaded from `.env` files. The system uses a hierarchical loading strategy:

1. `.env` file in the project root
2. Environment variables set in the shell
3. Docker Compose `environment` directives

Critical configuration parameters:

| Variable | Required | Purpose |
|----------|----------|---------|
| `SECRET_KEY` | Yes | JWT token signing key (must be kept secret) |
| `OPENAI_API_KEY` | Yes | LLM API authentication key |
| `ADMIN_DEFAULT_PASSWORD` | Recommended | Initial admin account password |
| `DB_PROVIDER` | No | Database type: `sqlite` (default) or `mysql` |
| `ALLOW_USER_REGISTRATION` | No | Enable/disable public registration (default: `false`) |
| `SMTP_SERVER` | If registration enabled | Email server for verification codes |
| `OAUTH_LINUX_DO_CLIENT_ID` | If OAuth enabled | Linux.do OAuth application ID |

The complete configuration schema is defined in `app/core/config.py` as the `Settings` class, which provides validation, type checking, and default values.

Sources: [README.md:99-111](), [.env.example]() (referenced but not provided), [.dockerignore:27-38]()

## Development vs Production

The codebase distinguishes between development and production modes:

### Development Mode

- **Backend**: Run with `uvicorn app.main:app --reload` for hot reloading
- **Frontend**: Run with `npm run dev` for Vite development server with HMR
- **Database**: Uses SQLite file in `backend/storage/` directory
- **Configuration**: Loads from `backend/.env`
- **Dependencies**: Installed directly on host machine

### Production Mode

- **Backend**: Containerized with optimized Dockerfile
- **Frontend**: Built to static files served by backend
- **Database**: SQLite in Docker volume or MySQL container/external server
- **Configuration**: Loads from root `.env` or Docker Compose environment
- **Dependencies**: Isolated in container images

The deployment configuration is defined in:
- `deploy/Dockerfile`: Multi-stage build for frontend and backend
- `docker-compose.yml`: Service definitions and orchestration
- `.dockerignore`: Build context exclusions

Sources: [README.md:145-189](), [.dockerignore:1-100](), [.gitignore:1-26]()

## System Extensions

The system is designed for extensibility in several areas:

- **LLM Providers**: Any OpenAI-compatible API can be used by configuring `OPENAI_API_BASE_URL`
- **Authentication Methods**: Additional OAuth providers can be added alongside Linux.do
- **Database Backends**: PostgreSQL support could be added through SQLAlchemy
- **Services**: New routers can be added to `app/api/routers/` and registered in `app/api/api.py`
- **Prompt Templates**: Stored in database, customizable through admin interface

The modular architecture allows independent modification of frontend, backend, and infrastructure components.

Sources: [README.md:126-130]()

---

