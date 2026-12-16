# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example

</details>



## Purpose and Scope

This document provides a high-level guide for deploying and running Arboris for the first time. It covers the minimal steps required to get a working instance running, basic configuration requirements, and initial verification. For detailed installation procedures, see [Installation and Dependencies](#2.1). For comprehensive configuration options, see [Configuration Guide](#2.2). For production deployment strategies, see [Deployment Options](#2.3).

## Prerequisites

Before starting, ensure you have the following installed on your system:

| Requirement | Minimum Version | Purpose |
|------------|----------------|----------|
| Docker | 20.10+ | Container runtime for application deployment |
| Docker Compose | 2.0+ | Multi-container orchestration |
| Text Editor | Any | Editing `.env` configuration files |

**Sources:** [README.md:120-121](), [README.md:146-151]()

## Deployment Overview

Arboris uses a containerized architecture where all components run as Docker containers. The deployment process involves three main steps: configuration, initialization, and startup.

### System Component Relationships

```mermaid
graph TB
    env[".env file"]
    example[".env.example"]
    compose["docker-compose.yml"]
    backend["Backend Container<br/>(FastAPI)"]
    frontend["Frontend Container<br/>(Vue.js)"]
    db["Database<br/>(SQLite or MySQL)"]
    volume["Docker Volume<br/>(arboris_storage)"]
    
    example -.copy.-> env
    env --> compose
    compose --> backend
    compose --> frontend
    compose --> db
    backend --> db
    backend --> volume
    db --> volume
    
    subgraph "Configuration Files"
        example
        env
    end
    
    subgraph "Deployed Services"
        backend
        frontend
        db
    end
```

**Sources:** [README.md:64-96](), [backend/.env.example:1-50]()

### Configuration to Runtime Flow

```mermaid
flowchart LR
    envExample[".env.example"]
    envFile[".env"]
    dockerCompose["docker-compose.yml"]
    settingsClass["core/config.py<br/>Settings class"]
    backendMain["app/main.py<br/>FastAPI app"]
    dbSession["db/session.py<br/>engine"]
    
    envExample -- "1. Copy" --> envFile
    envFile -- "2. Load vars" --> dockerCompose
    dockerCompose -- "3. Pass env" --> settingsClass
    settingsClass -- "4. Configure" --> backendMain
    settingsClass -- "5. Configure" --> dbSession
    
    envFile -- "Required vars:<br/>SECRET_KEY<br/>OPENAI_API_KEY" --> settingsClass
```

**Sources:** [backend/.env.example:1-50](), [README.md:67-78]()

## Quick Start Process

### Step 1: Configuration File Setup

Copy the example environment file and configure required variables:

```bash
cp .env.example .env
```

Edit `.env` to set the following required variables:

| Variable | Required | Example Value | Description |
|----------|----------|---------------|-------------|
| `SECRET_KEY` | Yes | `your-random-secret-key-here-min-32-chars` | JWT token encryption key |
| `OPENAI_API_KEY` | Yes | `sk-...` | LLM API key for AI features |
| `ADMIN_DEFAULT_PASSWORD` | Yes | `SecurePassword123!` | Initial admin account password |
| `DB_PROVIDER` | No | `sqlite` (default) | Database type: `sqlite` or `mysql` |

**Sources:** [backend/.env.example:1-50](), [README.md:99-115]()

### Step 2: Database Provider Selection

Arboris supports two database configurations:

#### Option A: SQLite (Default)

No additional configuration needed. Data is stored in a Docker volume or local directory.

```bash
docker compose up -d
```

To persist data to a local directory instead of a Docker volume, set in `.env`:

```
SQLITE_DB_PATH=./storage/arboris.db
```

#### Option B: MySQL with Bundled Container

Modify `.env` to enable MySQL:

```
DB_PROVIDER=mysql
```

Start with the MySQL profile:

```bash
DB_PROVIDER=mysql docker compose --profile mysql up -d
```

#### Option C: External MySQL Server

Configure MySQL connection in `.env`:

```
DB_PROVIDER=mysql
MYSQL_HOST=your-mysql-host
MYSQL_PORT=3306
MYSQL_USER=your-username
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=arboris
```

Start without the bundled MySQL container:

```bash
DB_PROVIDER=mysql docker compose up -d
```

**Sources:** [README.md:81-96](), [backend/.env.example:8-19]()

### Step 3: Service Startup

The `docker compose up -d` command performs the following initialization:

```mermaid
sequenceDiagram
    participant Compose as docker-compose.yml
    participant Backend as Backend Container
    participant DB as Database
    participant Init as db/init_db.py
    
    Compose->>Backend: Start with .env variables
    Backend->>DB: Connect using DB_PROVIDER config
    Backend->>Init: Execute database initialization
    Init->>DB: Create tables (SQLAlchemy models)
    Init->>DB: Insert default admin user
    Init->>DB: Insert default system_configs
    Init-->>Backend: Initialization complete
    Backend-->>Compose: Service ready
```

**Sources:** [backend/.env.example:21-29](), [README.md:76-78]()

## Post-Deployment Verification

### Service Health Check

Verify all containers are running:

```bash
docker compose ps
```

Expected output should show containers in "Up" state.

### Access Points

| Service | Default URL | Purpose |
|---------|------------|---------|
| Frontend | `http://localhost:<FRONTEND_PORT>` | Web interface |
| Backend API | `http://localhost:<BACKEND_PORT>/docs` | API documentation (Swagger UI) |
| Backend Health | `http://localhost:<BACKEND_PORT>/health` | Service health endpoint |

Port numbers are determined by the `docker-compose.yml` configuration and exposed container ports.

**Sources:** [README.md:78]()

### Initial Admin Login

1. Navigate to the frontend URL
2. Login with credentials from `.env`:
   - Username: Value of `ADMIN_DEFAULT_USERNAME` (default: `admin`)
   - Password: Value of `ADMIN_DEFAULT_PASSWORD`

**Sources:** [backend/.env.example:21-24]()

## Configuration Priority

Environment variables are processed in the following order:

```mermaid
flowchart TD
    envExample[".env.example<br/>(defaults)"]
    envFile[".env<br/>(user overrides)"]
    shellEnv["Shell environment<br/>(runtime overrides)"]
    settings["core/config.py<br/>Settings"]
    
    envExample --> settings
    envFile --> settings
    shellEnv --> settings
    
    envFile -.overrides.-> envExample
    shellEnv -.overrides.-> envFile
    
    settings --> backendApp["Backend Application"]
```

This means shell environment variables take highest precedence, followed by `.env` file values, then `.env.example` defaults.

**Sources:** [backend/.env.example:1-50]()

## Common First-Run Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing `SECRET_KEY` | Backend fails to start | Set `SECRET_KEY` in `.env` to a random string (32+ characters) |
| Missing `OPENAI_API_KEY` | AI features unavailable | Set valid API key in `.env` |
| Database connection failed | Backend crashes on startup | Verify `DB_PROVIDER` and MySQL credentials if using MySQL |
| Port already in use | Container fails to start | Change exposed ports in `docker-compose.yml` or stop conflicting services |
| Permission denied (SQLite) | Backend cannot write database | Ensure Docker has write access to `SQLITE_DB_PATH` directory |

**Sources:** [README.md:118-131](), [backend/.env.example:1-50]()

## Optional Configuration

### Email Verification (Required if `ALLOW_USER_REGISTRATION=true`)

Configure SMTP settings for user registration verification codes:

```
SMTP_SERVER=smtp.example.com
SMTP_PORT=465
SMTP_USERNAME=no-reply@example.com
SMTP_PASSWORD=your_smtp_password
EMAIL_FROM=Arboris Novel Writer
```

**Sources:** [backend/.env.example:32-37]()

### OAuth Integration (Linux.do)

Enable third-party login by setting:

```
ENABLE_LINUXDO_LOGIN=true
LINUXDO_CLIENT_ID=your_client_id
LINUXDO_CLIENT_SECRET=your_client_secret
LINUXDO_REDIRECT_URI=https://your-domain.com/api/auth/linuxdo/register
```

**Sources:** [backend/.env.example:39-49]()

## Next Steps

After successful deployment:

1. **Review Configuration:** See [Configuration Guide](#2.2) for detailed explanation of all environment variables
2. **Production Setup:** See [Deployment Options](#2.3) for production-grade deployment strategies
3. **Development Setup:** See [Development Environment Setup](#5.1) if you plan to modify the codebase
4. **Architecture Understanding:** See [System Overview](#3.1) to understand how components interact

**Sources:** [README.md:1-215]()

## Data Persistence

### SQLite Mode

Data is stored in:
- Docker volume named `arboris_storage` (default)
- Local directory if `SQLITE_DB_PATH` points to a mounted path

### MySQL Mode

Data is stored in:
- Bundled MySQL container volume (if using `--profile mysql`)
- External MySQL server (if using external database)

**Important:** Docker volumes persist data across container restarts but are removed with `docker compose down -v`. For production, use explicit volume mounts or external databases.

**Sources:** [README.md:113-114](), [backend/.env.example:18-19]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md

</details>



## Purpose and Scope

This document details the prerequisites, dependencies, and installation procedures required to run Arboris in both development and production environments. It covers system requirements, software dependencies, and step-by-step installation instructions for different deployment scenarios.

For environment variable configuration after installation, see [Configuration Guide](#2.2). For detailed deployment strategies and production setup, see [Deployment Options](#2.3).

## Prerequisites

### System Requirements

Arboris can be deployed on any system that supports Docker, or on systems meeting the following requirements for local development:

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| Operating System | Linux, macOS, Windows 10+ | Linux (Ubuntu 20.04+) |
| CPU | 2 cores | 4+ cores |
| RAM | 2 GB | 4+ GB |
| Disk Space | 2 GB | 5+ GB |
| Network | Internet access for LLM API | Stable connection |

### Required Software

The specific software requirements depend on your installation method:

#### For Docker Deployment (Recommended)

| Software | Version | Purpose |
|----------|---------|---------|
| Docker | 20.10+ | Container runtime |
| Docker Compose | 2.0+ | Multi-container orchestration |

#### For Local Development

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.10+ | Backend runtime |
| Node.js | 18+ | Frontend build tooling |
| npm | 8+ | Frontend package manager |
| pip | Latest | Python package manager |
| virtualenv | Latest (optional) | Python environment isolation |

Sources: [README.md:146-151]()

## Dependency Architecture

### Dependency Hierarchy Diagram

```mermaid
graph TB
    Arboris["Arboris Application"]
    
    subgraph Backend["Backend (FastAPI)"]
        FastAPI["fastapi"]
        Uvicorn["uvicorn"]
        SQLAlchemy["sqlalchemy"]
        Pydantic["pydantic-settings"]
        JWT["python-jose"]
        Passlib["passlib"]
        HTTPX["httpx"]
        Email["aiosmtplib"]
    end
    
    subgraph Frontend["Frontend (Vue.js)"]
        Vue["vue@3.x"]
        VueRouter["vue-router"]
        Pinia["pinia"]
        TailwindCSS["tailwindcss"]
        Vite["vite"]
    end
    
    subgraph Database["Database Layer"]
        SQLite["sqlite3 (default)"]
        MySQL["mysql-connector-python"]
        LibSQL["libsql-client"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        SMTP["SMTP Server"]
        OAuth["Linux.do OAuth"]
    end
    
    Arboris --> Backend
    Arboris --> Frontend
    Backend --> Database
    Backend --> External
    Frontend -.HTTP API.-> Backend
```

Sources: [README.md:134-141]()

### Installation Dependency Flow

```mermaid
flowchart LR
    Start["Installation Start"]
    
    subgraph Prerequisites["Prerequisites Check"]
        CheckDocker["Docker installed?"]
        CheckPython["Python 3.10+?"]
        CheckNode["Node.js 18+?"]
    end
    
    subgraph EnvSetup["Environment Setup"]
        CopyEnv["cp .env.example .env"]
        EditEnv["Edit .env file"]
    end
    
    subgraph BackendDeps["Backend Dependencies"]
        CreateVenv["python3 -m venv .venv"]
        ActivateVenv["source .venv/bin/activate"]
        PipInstall["pip install -r requirements.txt"]
    end
    
    subgraph FrontendDeps["Frontend Dependencies"]
        NpmInstall["npm install"]
    end
    
    subgraph DockerDeps["Docker Dependencies"]
        DockerPull["docker compose pull"]
        DockerBuild["docker compose build"]
    end
    
    Ready["Ready to Run"]
    
    Start --> Prerequisites
    CheckDocker -->|Yes| EnvSetup
    CheckPython -->|Yes, for dev| EnvSetup
    CheckNode -->|Yes, for dev| EnvSetup
    
    EnvSetup --> CopyEnv
    CopyEnv --> EditEnv
    
    EditEnv -->|Docker deploy| DockerDeps
    EditEnv -->|Local dev| BackendDeps
    
    BackendDeps --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> PipInstall
    PipInstall --> FrontendDeps
    
    FrontendDeps --> NpmInstall
    
    DockerDeps --> DockerPull
    DockerPull --> DockerBuild
    
    DockerBuild --> Ready
    NpmInstall --> Ready
```

Sources: [README.md:64-97](), [README.md:146-174]()

## Backend Dependencies

### Core Python Dependencies

The backend is built on FastAPI and requires the following core dependencies installed via `pip`:

| Package | Purpose | Configuration Reference |
|---------|---------|------------------------|
| `fastapi` | Web framework and API routing | [main.py]() |
| `uvicorn` | ASGI server for FastAPI | [README.md:160]() |
| `sqlalchemy` | ORM and database abstraction | [db/session.py](), [db/base.py]() |
| `pydantic` | Data validation and settings management | [core/config.py]() |
| `pydantic-settings` | Environment variable loading | [core/config.py]() |
| `python-jose[cryptography]` | JWT token generation and validation | [core/security.py]() |
| `passlib[bcrypt]` | Password hashing | [core/security.py]() |
| `httpx` | Async HTTP client for LLM API calls | External API integration |
| `aiosmtplib` | Async SMTP client for email | Email verification |
| `mysql-connector-python` | MySQL database driver | Optional, for MySQL deployments |
| `libsql-client` | LibSQL vector database client | Optional, for vector search |

### Installing Backend Dependencies

For local development:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The `requirements.txt` file at [backend/requirements.txt]() contains all pinned versions to ensure reproducible builds.

Sources: [README.md:155-161]()

## Frontend Dependencies

### Core Node.js Dependencies

The frontend is built with Vue 3 and managed by npm:

| Package | Purpose | Configuration Reference |
|---------|---------|------------------------|
| `vue` | Frontend framework | [frontend/src/main.js]() |
| `vue-router` | Client-side routing | [frontend/src/router/]() |
| `pinia` | State management | [frontend/src/stores/]() |
| `tailwindcss` | Utility-first CSS framework | [frontend/tailwind.config.js]() |
| `vite` | Build tool and dev server | [frontend/vite.config.js]() |
| `axios` | HTTP client for API calls | API communication |

### Installing Frontend Dependencies

For local development:

```bash
cd frontend
npm install
```

The `package.json` file at [frontend/package.json]() contains all dependency declarations and version constraints. The `package-lock.json` file ensures reproducible installations.

Sources: [README.md:166-171]()

## Database Dependencies

### Supported Database Backends

Arboris supports multiple database backends:

#### SQLite (Default)

- **No installation required**: Built into Python standard library
- **Storage location**: Configured via `SQLITE_STORAGE_SOURCE` in `.env`
- **Default path**: Docker volume or `./storage/*.db` for local development
- **Use case**: Single-instance deployments, development, small-scale production

#### MySQL

- **Driver**: `mysql-connector-python` (included in backend dependencies)
- **Configuration**: Set `DB_PROVIDER=mysql` in `.env`
- **Connection parameters**: `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`
- **Use case**: Multi-instance deployments, production with high concurrency

#### LibSQL (Vector Database)

- **Driver**: `libsql-client` (optional dependency)
- **Purpose**: Vector embeddings for RAG (Retrieval-Augmented Generation)
- **Configuration**: Requires separate connection configuration
- **Use case**: AI-enhanced features with semantic search

Sources: [README.md:113-114](), [.gitignore:8]()

## Installation Methods

### Method 1: Docker Compose (Production)

This is the recommended method for production deployments. It bundles all dependencies and services into containers.

#### File Mapping Diagram

```mermaid
graph TB
    EnvExample[".env.example"]
    EnvFile[".env"]
    DockerCompose["docker-compose.yml"]
    Dockerfile["deploy/Dockerfile"]
    
    subgraph Containers["Docker Containers"]
        BackendContainer["backend container"]
        FrontendContainer["frontend container (embedded)"]
        MySQLContainer["mysql container (optional)"]
    end
    
    subgraph Volumes["Persistent Storage"]
        SQLiteVol["SQLite volume / ./storage"]
        MySQLVol["MySQL data volume"]
    end
    
    EnvExample -->|cp| EnvFile
    EnvFile --> DockerCompose
    DockerCompose --> Dockerfile
    Dockerfile --> BackendContainer
    Dockerfile --> FrontendContainer
    DockerCompose -.profile mysql.-> MySQLContainer
    
    BackendContainer --> SQLiteVol
    MySQLContainer --> MySQLVol
```

#### Installation Steps

1. **Copy environment template**:
   ```bash
   cp .env.example .env
   ```

2. **Configure required variables** in `.env`:
   ```bash
   # Minimum required configuration
   SECRET_KEY=<generate-random-string>
   OPENAI_API_KEY=<your-api-key>
   ADMIN_DEFAULT_PASSWORD=<secure-password>
   ```

3. **Start with SQLite** (default):
   ```bash
   docker compose up -d
   ```

4. **Start with bundled MySQL**:
   ```bash
   DB_PROVIDER=mysql docker compose --profile mysql up -d
   ```

5. **Start with external MySQL**:
   ```bash
   # Configure MySQL connection in .env
   DB_PROVIDER=mysql docker compose up -d
   ```

Sources: [README.md:64-97]()

### Method 2: Local Development Setup

For active development on backend or frontend code:

#### Backend Development Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with required values
   ```

5. **Start development server**:
   ```bash
   uvicorn app.main:app --reload
   ```
   
   The backend will be available at `http://127.0.0.1:8000`.

#### Frontend Development Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```
   
   The frontend will be available at `http://127.0.0.1:5173`.

Sources: [README.md:153-173]()

### Method 3: Production Build Without Docker

For environments where Docker is not available:

#### Backend Production Build

1. **Install dependencies in production mode**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure production environment**:
   ```bash
   cp .env.example .env
   # Set production values in .env
   ```

3. **Run with production ASGI server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

#### Frontend Production Build

1. **Build static assets**:
   ```bash
   cd frontend
   npm install
   npm run build
   ```

2. **Serve static files**:
   - The build output is in `frontend/dist/`
   - Serve with Nginx, Apache, or any static file server
   - Configure reverse proxy to backend API

Sources: [README.md:176-180]()

## Dependency Version Management

### Backend Version Locking

Python dependencies are locked in `requirements.txt` with specific versions:

```bash
# View installed versions
pip list

# Update dependencies (use with caution)
pip install --upgrade -r requirements.txt

# Freeze current environment
pip freeze > requirements.txt
```

The `requirements.txt` file should be updated only when explicitly upgrading dependencies.

### Frontend Version Locking

Node.js dependencies are locked in `package-lock.json`:

```bash
# View dependency tree
npm list

# Update all dependencies to latest compatible versions
npm update

# Install exact versions from lock file
npm ci
```

The `package-lock.json` file is automatically updated when `npm install` adds or removes packages.

Sources: [README.md:159](), [README.md:169]()

## Ignored Files and Generated Artifacts

### Files Excluded from Version Control

The following dependency-related files and directories are excluded from version control via `.gitignore`:

| Path | Type | Reason |
|------|------|--------|
| `/.venv` | Python virtual environment | Machine-specific, regenerated from `requirements.txt` |
| `/frontend/node_modules` | Node.js packages | Machine-specific, regenerated from `package.json` |
| `/backend/app/__pycache__/` | Python bytecode cache | Generated at runtime |
| `*.pyc`, `*.pyo`, `*.pyd` | Python compiled files | Generated at runtime |
| `.env*` | Environment configuration | Contains secrets, machine-specific |
| `/backend/storage/*.db` | SQLite database files | Contains user data |

Only `.env.example` is version controlled as a template.

Sources: [.gitignore:1-26]()

## Verification

### Backend Verification

After installing backend dependencies, verify the installation:

```bash
# Activate virtual environment
source backend/.venv/bin/activate

# Check Python version
python --version  # Should be 3.10+

# Verify FastAPI installation
python -c "import fastapi; print(fastapi.__version__)"

# Verify all core dependencies
python -c "import sqlalchemy, pydantic, jose, passlib"

# Start development server (should not error)
cd backend
uvicorn app.main:app --reload
```

The server should start without errors. Access `http://127.0.0.1:8000/docs` to view the API documentation.

### Frontend Verification

After installing frontend dependencies:

```bash
# Check Node.js version
node --version  # Should be 18+

# Check npm version
npm --version  # Should be 8+

# Verify Vue installation
npm list vue

# Start development server (should not error)
cd frontend
npm run dev
```

The development server should start and display the local URL. The browser should show the Arboris interface.

### Docker Verification

After Docker deployment:

```bash
# Check running containers
docker compose ps

# Should show backend and frontend containers as "running"

# Check logs for errors
docker compose logs backend
docker compose logs frontend

# Verify backend is responding
curl http://localhost:<BACKEND_PORT>/api/health

# Verify frontend is responding
curl http://localhost:<FRONTEND_PORT>/
```

All services should be in "running" state with no critical errors in logs.

Sources: [README.md:78](), [README.md:160](), [README.md:170]()

## Next Steps

After completing installation and verifying dependencies:

1. **Configure environment variables**: See [Configuration Guide](#2.2) for detailed configuration options
2. **Deploy to production**: See [Deployment Options](#2.3) for deployment strategies
3. **Set up development environment**: See [Development Environment Setup](#5.1) for development workflows

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/core/config.py

</details>



## Purpose and Scope

This document provides comprehensive documentation for configuring the Arboris application through environment variables and the configuration management system. It covers all available configuration options, their defaults, validation rules, and how to customize Arboris for different deployment scenarios.

For information about the actual deployment process, see [Deployment Options](#2.3). For production-specific configuration best practices, see [Environment Configuration for Production](#6.2). For the underlying code structure of the configuration system, see [Configuration Management](#4.1.1).

---

## Configuration System Overview

Arboris uses a centralized configuration management system based on Pydantic's `BaseSettings` class. All configuration parameters are loaded from environment variables, validated, and made available through a singleton `Settings` instance.

### Configuration Loading Flow

```mermaid
graph TD
    EnvFiles[".env files"] --> |"read by"|Pydantic["pydantic_settings"]
    EnvVars["Environment Variables"] --> |"read by"|Pydantic
    Pydantic --> |"instantiate"|Settings["Settings class"]
    Settings --> |"validate"|Validators["@validator methods"]
    Validators --> |"compute"|Properties["@property methods"]
    Properties --> |"cached by"|LRUCache["@lru_cache"]
    LRUCache --> |"expose as"|SettingsInstance["settings singleton"]
    SettingsInstance --> |"imported by"|Backend["Backend modules"]
    Backend --> DB["Database connection"]
    Backend --> LLM["LLM integration"]
    Backend --> Email["Email service"]
    Backend --> OAuth["OAuth providers"]
```

**Configuration Loading Process:**
The application searches for `.env` files in multiple locations (specified in `model_config`) and merges them with system environment variables. The `Settings` class validates all values and computes derived properties like database connection strings.

Sources: [backend/app/core/config.py:176-180](), [backend/app/core/config.py:255-258]()

---

## Environment File Locations

The configuration system searches for environment files in the following order:

| Priority | Path | Usage |
|----------|------|-------|
| 1 | `new-backend/.env` | Alternative backend location |
| 2 | `.env` | Root directory |
| 3 | `backend/.env` | Backend directory |
| 4 | System environment variables | Highest priority (overrides files) |

A template with all available options is provided at [backend/.env.example]().

Sources: [backend/app/core/config.py:176-180]()

---

## Configuration Categories

### Basic Application Settings

These parameters control the fundamental behavior of the FastAPI application.

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `APP_NAME` | string | `"AI Novel Generator API"` | Application name shown in API documentation |
| `ENVIRONMENT` | string | `"development"` | Environment identifier (development, production, etc.) |
| `DEBUG` | boolean | `true` | Enable debug mode with verbose logging |
| `ALLOW_USER_REGISTRATION` | boolean | `true` | Allow new users to self-register |
| `LOGGING_LEVEL` | string | `"INFO"` | Log verbosity level (CRITICAL, ERROR, WARNING, INFO, DEBUG, NOTSET) |
| `ENABLE_LINUXDO_LOGIN` | boolean | `false` | Enable Linux.do OAuth integration |

**Code Reference:**
- Settings class fields: [backend/app/core/config.py:14-31]()
- Logging level validation: [backend/app/core/config.py:202-209]()

**Example Configuration:**
```bash
ENVIRONMENT=production
DEBUG=false
LOGGING_LEVEL=WARNING
ALLOW_USER_REGISTRATION=true
```

Sources: [backend/app/core/config.py:14-31](), [backend/.env.example:1-6]()

---

### Security and Authentication

These settings control JWT token generation, session management, and cryptographic operations.

| Environment Variable | Type | Default | Required | Description |
|---------------------|------|---------|----------|-------------|
| `SECRET_KEY` | string | N/A | **Yes** | JWT signing key; must be random and complex |
| `JWT_ALGORITHM` | string | `"HS256"` | No | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | integer | `10080` (7 days) | No | Token validity duration in minutes |

**Security Requirements:**
- `SECRET_KEY` must be a strong, randomly-generated string (minimum 32 characters recommended)
- Never commit `SECRET_KEY` to version control
- Use different keys for development and production environments

**Code Reference:**
- Security settings fields: [backend/app/core/config.py:33-40]()
- Token creation logic uses these settings: [backend/app/core/security.py]()

Sources: [backend/app/core/config.py:33-40](), [backend/.env.example:2]()

---

### Database Configuration

Arboris supports both SQLite and MySQL databases. The `DB_PROVIDER` variable determines which database system is used.

#### Database Provider Selection

```mermaid
graph LR
    DBProvider["DB_PROVIDER"] --> |"= sqlite"|SQLite["SQLite mode"]
    DBProvider --> |"= mysql"|MySQL["MySQL mode"]
    SQLite --> SQLiteDB["sqlite+aiosqlite:///path"]
    MySQL --> MySQLDB["mysql+asyncmy://user:pass@host:port/db"]
    SQLiteDB --> Engine["SQLAlchemy AsyncEngine"]
    MySQLDB --> Engine
```

Sources: [backend/app/core/config.py:48-52](), [backend/app/core/config.py:228-242]()

#### Database Configuration Parameters

| Environment Variable | Type | Default | Applies To | Description |
|---------------------|------|---------|------------|-------------|
| `DATABASE_URL` | string | `None` | Both | Complete connection string (overrides all other DB settings) |
| `DB_PROVIDER` | string | `"mysql"` | Both | Database type: `mysql` or `sqlite` |
| `SQLITE_DB_PATH` | string | `"storage/arboris.db"` | SQLite | Path to SQLite database file |
| `MYSQL_HOST` | string | `"localhost"` | MySQL | MySQL server hostname |
| `MYSQL_PORT` | integer | `3306` | MySQL | MySQL server port |
| `MYSQL_USER` | string | `"root"` | MySQL | MySQL username |
| `MYSQL_PASSWORD` | string | `""` | MySQL | MySQL password |
| `MYSQL_DATABASE` | string | `"arboris"` | MySQL | MySQL database name |

**Important Notes:**
- If `DATABASE_URL` is provided, it overrides all individual database parameters
- MySQL passwords with special characters are automatically URL-encoded: [backend/app/core/config.py:235-237]()
- SQLite paths are resolved to absolute paths to avoid directory issues: [backend/app/core/config.py:230-232]()

**SQLite Example:**
```bash
DB_PROVIDER=sqlite
SQLITE_DB_PATH=storage/arboris.db
```

**MySQL Example:**
```bash
DB_PROVIDER=mysql
MYSQL_HOST=host.docker.internal
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=MyP@ssw0rd!
MYSQL_DATABASE=arboris
```

**Custom Connection String:**
```bash
DATABASE_URL=mysql+asyncmy://user:pass@remote-host:3306/arboris
```

Sources: [backend/app/core/config.py:43-57](), [backend/app/core/config.py:212-242](), [backend/.env.example:8-19]()

---

### Administrator Initialization

These settings control the default administrator account created on first startup.

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `ADMIN_DEFAULT_USERNAME` | string | `"admin"` | Default admin username |
| `ADMIN_DEFAULT_PASSWORD` | string | `"ChangeMe123!"` | Default admin password |
| `ADMIN_DEFAULT_EMAIL` | string | `None` | Default admin email address |

**Security Warning:** 
Change `ADMIN_DEFAULT_PASSWORD` immediately after first deployment. These credentials are written to the database during initialization: [backend/app/db/init_db.py]()

Sources: [backend/app/core/config.py:59-62](), [backend/.env.example:21-24]()

---

### LLM and AI Configuration

These parameters configure the integration with Large Language Model APIs for content generation.

#### Core LLM Settings

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `OPENAI_API_KEY` | string | `None` | Default LLM API key |
| `OPENAI_API_BASE_URL` | URL | `None` | LLM API endpoint (OpenAI-compatible) |
| `OPENAI_MODEL_NAME` | string | `"gpt-4o-mini"` | Default model name for generation |
| `WRITER_CHAPTER_VERSION_COUNT` | integer | `2` | Number of chapter versions to generate per request |

**Alias Support:**
- `OPENAI_API_BASE_URL` can also be set as `OPENAI_BASE_URL`: [backend/app/core/config.py:66-71]()
- `WRITER_CHAPTER_VERSION_COUNT` can also be set as `WRITER_CHAPTER_VERSIONS`: [backend/app/core/config.py:73-79]()

Sources: [backend/app/core/config.py:64-79](), [backend/.env.example:26-30]()

---

### Vector Database and Embedding Configuration

The vector database enables Retrieval-Augmented Generation (RAG) for maintaining story context. This is an optional but recommended feature.

#### Vector Store Architecture

```mermaid
graph TD
    Content["Novel content"] --> Chunker["Vector chunking"]
    Chunker --> |"VECTOR_CHUNK_SIZE"|Chunks["Text chunks"]
    Chunks --> Embedder["Embedding provider"]
    Embedder --> |"EMBEDDING_MODEL"|VectorDB["libsql vector DB"]
    VectorDB --> |"VECTOR_TOP_K_CHUNKS"|Retrieval["Context retrieval"]
    Retrieval --> LLM["LLM generation"]
```

Sources: [backend/app/core/config.py:116-149]()

#### Embedding Provider Configuration

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `EMBEDDING_PROVIDER` | string | `"openai"` | Provider type: `openai` or `ollama` |
| `EMBEDDING_BASE_URL` | URL | `None` | Base URL for embedding API |
| `EMBEDDING_API_KEY` | string | `None` | API key for embedding service |
| `EMBEDDING_MODEL` | string | `"text-embedding-3-large"` | Embedding model name |
| `EMBEDDING_MODEL_VECTOR_SIZE` | integer | `None` | Vector dimension (auto-detected if not set) |

**Ollama-Specific Settings:**

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `OLLAMA_EMBEDDING_BASE_URL` | URL | `None` | Ollama service endpoint |
| `OLLAMA_EMBEDDING_MODEL` | string | `"nomic-embed-text:latest"` | Ollama model name |

**Vector Database Settings:**

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `VECTOR_DB_URL` | string | `None` | libsql connection URL |
| `VECTOR_DB_AUTH_TOKEN` | string | `None` | libsql authentication token |

**Retrieval Configuration:**

| Environment Variable | Type | Default | Min | Description |
|---------------------|------|---------|-----|-------------|
| `VECTOR_TOP_K_CHUNKS` | integer | `5` | 0 | Number of story chunks to retrieve |
| `VECTOR_TOP_K_SUMMARIES` | integer | `3` | 0 | Number of chapter summaries to retrieve |
| `VECTOR_CHUNK_SIZE` | integer | `480` | 128 | Target character count per chunk |
| `VECTOR_CHUNK_OVERLAP` | integer | `120` | 0 | Overlap between adjacent chunks |

**Validation:**
- `EMBEDDING_PROVIDER` must be `openai` or `ollama`: [backend/app/core/config.py:194-200]()
- Vector store availability is checked via `vector_store_enabled` property: [backend/app/core/config.py:250-252]()

**Example - OpenAI Embeddings:**
```bash
EMBEDDING_PROVIDER=openai
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_API_KEY=sk-...
EMBEDDING_MODEL=text-embedding-3-large
VECTOR_DB_URL=libsql://your-db.turso.io
VECTOR_DB_AUTH_TOKEN=your-token
```

**Example - Ollama Embeddings:**
```bash
EMBEDDING_PROVIDER=ollama
OLLAMA_EMBEDDING_BASE_URL=http://localhost:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text:latest
VECTOR_DB_URL=file:///storage/vector.db
```

Sources: [backend/app/core/config.py:80-149]()

---

### Linux.do OAuth Configuration

Optional OAuth integration with Linux.do community platform for single sign-on.

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `ENABLE_LINUXDO_LOGIN` | boolean | `false` | Enable OAuth integration |
| `LINUXDO_CLIENT_ID` | string | `None` | OAuth client ID |
| `LINUXDO_CLIENT_SECRET` | string | `None` | OAuth client secret |
| `LINUXDO_REDIRECT_URI` | URL | `None` | OAuth callback URL |
| `LINUXDO_AUTH_URL` | URL | `None` | OAuth authorization endpoint |
| `LINUXDO_TOKEN_URL` | URL | `None` | OAuth token endpoint |
| `LINUXDO_USER_INFO_URL` | URL | `None` | User info API endpoint |

**Configuration Steps:**
1. Set `ENABLE_LINUXDO_LOGIN=true`
2. Register your application with Linux.do to obtain client credentials
3. Configure callback URL to point to your deployment: `https://your-domain.com/api/auth/linuxdo/register`
4. Fill in all OAuth endpoints and credentials

Sources: [backend/app/core/config.py:151-167](), [backend/.env.example:39-49]()

---

### Email Configuration

SMTP settings for sending verification codes and notifications.

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `SMTP_SERVER` | string | `None` | SMTP server hostname |
| `SMTP_PORT` | integer | `587` | SMTP server port (typically 587 for TLS, 465 for SSL) |
| `SMTP_USERNAME` | string | `None` | SMTP authentication username |
| `SMTP_PASSWORD` | string | `None` | SMTP authentication password |
| `EMAIL_FROM` | string | `None` | Sender name or email address |

**Common SMTP Ports:**
- `25`: Unencrypted (not recommended)
- `587`: STARTTLS (recommended)
- `465`: SSL/TLS

**Example - Gmail:**
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=Arboris Novel Generator
```

Sources: [backend/app/core/config.py:169-174](), [backend/.env.example:32-37]()

---

## Configuration Loading and Access

### Singleton Pattern

The configuration system uses the `@lru_cache` decorator to ensure the `Settings` class is instantiated only once:

```mermaid
graph LR
    Import["import settings"] --> Cache{"settings cached?"}
    Cache --> |"No"|LoadEnv["Load .env files"]
    LoadEnv --> Validate["Validate all fields"]
    Validate --> Compute["Compute properties"]
    Compute --> CacheIt["Store in @lru_cache"]
    CacheIt --> Return["Return settings"]
    Cache --> |"Yes"|Return
```

Sources: [backend/app/core/config.py:255-261]()

### Accessing Configuration

Throughout the codebase, configuration is accessed by importing the singleton:

```python
from app.core.config import settings

# Access configuration values
api_key = settings.openai_api_key
db_url = settings.sqlalchemy_database_uri
```

### Computed Properties

Several properties are computed from environment variables rather than set directly:

| Property | Computation | Source Lines |
|----------|-------------|--------------|
| `sqlalchemy_database_uri` | Builds async database URL based on `DB_PROVIDER` and related variables | [backend/app/core/config.py:212-242]() |
| `is_sqlite_backend` | Determines if database is SQLite by parsing connection string | [backend/app/core/config.py:245-247]() |
| `vector_store_enabled` | Returns `True` if `VECTOR_DB_URL` is configured | [backend/app/core/config.py:250-252]() |

Sources: [backend/app/core/config.py:211-253]()

---

## Configuration Validation

The `Settings` class includes several validators that ensure configuration consistency:

### Database Provider Validation

```mermaid
graph TD
    Input["DB_PROVIDER value"] --> Normalize["Strip and lowercase"]
    Normalize --> Check{"Value in {mysql, sqlite}?"}
    Check --> |"Yes"|Return["Return normalized"]
    Check --> |"No"|Error["Raise ValueError"]
```

**Validator:** [backend/app/core/config.py:187-193]()

### Embedding Provider Validation

Similar validation ensures `EMBEDDING_PROVIDER` is either `openai` or `ollama`: [backend/app/core/config.py:194-200]()

### Logging Level Validation

Validates that `LOGGING_LEVEL` is one of: `CRITICAL`, `ERROR`, `WARNING`, `INFO`, `DEBUG`, `NOTSET`: [backend/app/core/config.py:202-209]()

### Database URL Normalization

When `DATABASE_URL` is provided, it's parsed and normalized to ensure consistent formatting: [backend/app/core/config.py:182-185]()

Sources: [backend/app/core/config.py:182-209]()

---

## Deployment Scenarios

### Development with SQLite

Minimal configuration for local development:

```bash
SECRET_KEY=dev-secret-change-in-production
ENVIRONMENT=development
DEBUG=true
DB_PROVIDER=sqlite
ALLOW_USER_REGISTRATION=true
OPENAI_API_KEY=your-key
OPENAI_API_BASE_URL=https://api.openai.com/v1
```

### Production with MySQL

Production-ready configuration with external database:

```bash
SECRET_KEY=<strong-random-key>
ENVIRONMENT=production
DEBUG=false
LOGGING_LEVEL=WARNING
DB_PROVIDER=mysql
MYSQL_HOST=prod-db-host
MYSQL_PORT=3306
MYSQL_USER=arboris_user
MYSQL_PASSWORD=<secure-password>
MYSQL_DATABASE=arboris_prod
ACCESS_TOKEN_EXPIRE_MINUTES=10080
ALLOW_USER_REGISTRATION=false
```

### Production with Vector Store and OAuth

Full-featured production deployment:

```bash
# Base settings
SECRET_KEY=<strong-random-key>
ENVIRONMENT=production
DEBUG=false

# Database
DB_PROVIDER=mysql
MYSQL_HOST=db.example.com
MYSQL_PORT=3306
MYSQL_USER=arboris
MYSQL_PASSWORD=<secure-password>
MYSQL_DATABASE=arboris

# LLM
OPENAI_API_KEY=<your-key>
OPENAI_API_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL_NAME=gpt-4o-mini

# Vector store
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-large
VECTOR_DB_URL=libsql://your-db.turso.io
VECTOR_DB_AUTH_TOKEN=<token>
VECTOR_TOP_K_CHUNKS=5
VECTOR_TOP_K_SUMMARIES=3

# OAuth
ENABLE_LINUXDO_LOGIN=true
LINUXDO_CLIENT_ID=<client-id>
LINUXDO_CLIENT_SECRET=<client-secret>
LINUXDO_REDIRECT_URI=https://your-domain.com/api/auth/linuxdo/register
LINUXDO_AUTH_URL=https://connect.linux.do/oauth2/authorize
LINUXDO_TOKEN_URL=https://connect.linux.do/oauth2/token
LINUXDO_USER_INFO_URL=https://connect.linux.do/api/user

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=notifications@example.com
SMTP_PASSWORD=<app-password>
EMAIL_FROM=Arboris
```

### Docker with Host Database

When running in Docker but connecting to host MySQL (common in Docker Compose):

```bash
DB_PROVIDER=mysql
MYSQL_HOST=host.docker.internal
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=password
MYSQL_DATABASE=arboris
```

Sources: [backend/.env.example:1-50]()

---

## Configuration Best Practices

### Security Recommendations

1. **Never commit secrets** to version control
   - Use `.env` files (which should be in `.gitignore`)
   - Use secret management systems in production

2. **Generate strong SECRET_KEY**
   ```bash
   # Generate a random secret key
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **Change default credentials** immediately after first deployment
   - Update `ADMIN_DEFAULT_PASSWORD` from the default value
   - Create additional admin users and disable the default account

4. **Use environment-specific configurations**
   - Different keys for development and production
   - Stricter settings in production (`DEBUG=false`, reduced token expiration)

### Performance Optimization

1. **Database connection pooling** is handled automatically by SQLAlchemy
2. **Configuration caching** via `@lru_cache` ensures zero-cost repeated access
3. **Vector store** configuration should match your embedding model's dimensions

### Validation Checklist

Before deploying, verify:

- [ ] `SECRET_KEY` is set and unique
- [ ] Database credentials are correct
- [ ] `ADMIN_DEFAULT_PASSWORD` has been changed
- [ ] LLM API key is valid and has sufficient quota
- [ ] Email configuration works (send test email)
- [ ] OAuth credentials match registered application
- [ ] Vector store is accessible (if enabled)
- [ ] Log level is appropriate for environment

Sources: [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md

</details>



## Purpose and Scope

This document covers the available deployment strategies for Arboris, focusing on Docker Compose-based deployment with different database backend configurations. It provides practical guidance for deploying the application in development and production environments using SQLite (default), MySQL with a containerized database, or MySQL with an external database server.

For detailed environment variable configuration, see [Configuration Guide](#2.2). For production-specific deployment considerations and best practices, see [Docker Compose Deployment](#6.1). For database-specific configuration and migration procedures, see [Database Configuration and Migration](#6.3).

---

## Deployment Strategy Overview

Arboris supports three primary deployment configurations, all utilizing Docker Compose for container orchestration:

| Deployment Mode | Database Backend | Use Case | Complexity |
|----------------|------------------|----------|------------|
| **Standard** | SQLite (embedded) | Development, small-scale production, single-server deployments | Low |
| **Containerized MySQL** | MySQL (Docker container) | Medium-scale production, need for relational DB features | Medium |
| **External MySQL** | MySQL (external server) | Large-scale production, existing database infrastructure | Medium-High |

All deployment modes share the same frontend and backend container architecture, differing only in database configuration and persistence strategy.

Sources: [README.md:64-96]()

---

## Standard Deployment (SQLite)

### Overview

The default deployment configuration uses SQLite as the embedded database, requiring no external database services. This mode is ideal for development environments and small to medium-scale production deployments.

### Deployment Process

```bash
# 1. Copy environment configuration template
cp .env.example .env

# 2. Configure required environment variables
# Edit .env to set:
#   - SECRET_KEY (JWT signing key)
#   - OPENAI_API_KEY (LLM API credentials)
#   - ADMIN_DEFAULT_PASSWORD (initial admin password)

# 3. Start the application stack
docker compose up -d
```

The system will automatically:
- Build the backend and frontend containers from [deploy/Dockerfile]()
- Initialize the SQLite database at the path specified by `SQLITE_DATABASE_URL`
- Create Docker volumes for data persistence
- Expose the application on the configured port (default: 8000)

### Architecture

```mermaid
graph TB
    subgraph "Host System"
        EnvFile[".env file"]
        ComposeFile["docker-compose.yml"]
    end
    
    subgraph "Docker Compose Stack"
        subgraph "Backend Container"
            FastAPI["FastAPI App<br/>(app.main:app)"]
            SQLAlchemy["SQLAlchemy ORM"]
            SQLiteDB[("SQLite DB<br/>(app.db)")]
        end
        
        subgraph "Frontend Container"
            VueApp["Vue.js App<br/>(dist/)"]
            Nginx["Nginx Server"]
        end
    end
    
    subgraph "Docker Volumes"
        DataVolume["Data Volume<br/>(sqlite_data)"]
    end
    
    EnvFile -->|"DB_PROVIDER=sqlite"| FastAPI
    ComposeFile -->|"orchestrates"| FastAPI
    ComposeFile -->|"orchestrates"| VueApp
    FastAPI --> SQLAlchemy
    SQLAlchemy --> SQLiteDB
    SQLiteDB -.->|"persisted to"| DataVolume
    Nginx -->|"serves static files"| VueApp
    Nginx -->|"proxies /api"| FastAPI
```

**Diagram: SQLite Deployment Architecture**

Sources: [README.md:64-79](), [.dockerignore:66-68]()

### Storage Configuration

By default, SQLite data is stored in a Docker-managed volume. To map the database to the host filesystem:

```bash
# In .env file
SQLITE_STORAGE_SOURCE=./storage
```

This creates a `./storage` directory on the host containing the SQLite database file, enabling direct backup and inspection.

Sources: [README.md:113-114]()

---

## Containerized MySQL Deployment

### Overview

This deployment mode starts a MySQL server container alongside the application containers, providing enhanced database features while maintaining deployment simplicity through Docker Compose profiles.

### Deployment Process

```bash
# 1. Copy and configure environment
cp .env.example .env

# 2. Edit .env to set:
#   - DB_PROVIDER=mysql
#   - MYSQL_ROOT_PASSWORD (MySQL root password)
#   - MYSQL_DATABASE (database name, default: arboris)
#   - SECRET_KEY, OPENAI_API_KEY, etc.

# 3. Start with MySQL profile
DB_PROVIDER=mysql docker compose --profile mysql up -d
```

The `--profile mysql` flag activates the MySQL service definition in `docker-compose.yml`, which includes:
- MySQL 8.0 server container
- Dedicated MySQL data volume
- Network connectivity between backend and MySQL containers
- Health checks for MySQL readiness

### Architecture

```mermaid
graph TB
    subgraph "Docker Compose Stack"
        subgraph "Backend Container"
            FastAPI["FastAPI App"]
            SQLAlchemy["SQLAlchemy ORM"]
            MySQLConnector["asyncmy/aiomysql"]
        end
        
        subgraph "Frontend Container"
            VueApp["Vue.js App"]
            Nginx["Nginx Server"]
        end
        
        subgraph "MySQL Container (profile: mysql)"
            MySQLServer["MySQL 8.0 Server"]
            MySQLDB[("Database<br/>(MYSQL_DATABASE)")]
        end
    end
    
    subgraph "Docker Volumes"
        MySQLVolume["MySQL Data Volume<br/>(mysql_data)"]
    end
    
    subgraph "Environment Variables"
        DBProvider["DB_PROVIDER=mysql"]
        DBHost["MYSQL_HOST=mysql"]
        DBUser["MYSQL_USER"]
        DBPass["MYSQL_PASSWORD"]
        DBName["MYSQL_DATABASE"]
    end
    
    DBProvider --> FastAPI
    DBHost --> MySQLConnector
    DBUser --> MySQLConnector
    DBPass --> MySQLConnector
    DBName --> MySQLConnector
    
    FastAPI --> SQLAlchemy
    SQLAlchemy --> MySQLConnector
    MySQLConnector -->|"TCP 3306"| MySQLServer
    MySQLServer --> MySQLDB
    MySQLDB -.->|"persisted to"| MySQLVolume
```

**Diagram: Containerized MySQL Deployment Architecture**

Sources: [README.md:81-87]()

### Database Connection Configuration

The backend automatically constructs the database URL from environment variables when `DB_PROVIDER=mysql`:

```
mysql+asyncmy://${MYSQL_USER}:${MYSQL_PASSWORD}@${MYSQL_HOST}:${MYSQL_PORT}/${MYSQL_DATABASE}
```

Key environment variables:
- `MYSQL_HOST`: Container service name (default: `mysql`)
- `MYSQL_PORT`: MySQL port (default: `3306`)
- `MYSQL_USER`: Database user (default: `root`)
- `MYSQL_PASSWORD`: Database password (required)
- `MYSQL_DATABASE`: Database name (default: `arboris`)

Sources: [README.md:103-111]()

---

## External MySQL Deployment

### Overview

This deployment mode connects to a pre-existing MySQL server (external to Docker Compose), suitable for production environments with dedicated database infrastructure, managed database services, or when database persistence must be independent of the application stack.

### Deployment Process

```bash
# 1. Copy and configure environment
cp .env.example .env

# 2. Edit .env to set external MySQL connection:
#   - DB_PROVIDER=mysql
#   - MYSQL_HOST=<external-mysql-host>
#   - MYSQL_PORT=<mysql-port>
#   - MYSQL_USER=<database-user>
#   - MYSQL_PASSWORD=<database-password>
#   - MYSQL_DATABASE=<database-name>

# 3. Start without MySQL profile (no containerized MySQL)
DB_PROVIDER=mysql docker compose up -d
```

The application containers will connect to the external MySQL server using the provided credentials. Ensure the external MySQL server is accessible from the Docker network and has the necessary user permissions configured.

### Architecture

```mermaid
graph TB
    subgraph "Docker Compose Stack"
        subgraph "Backend Container"
            FastAPI["FastAPI App"]
            SQLAlchemy["SQLAlchemy ORM"]
            MySQLConnector["asyncmy/aiomysql"]
        end
        
        subgraph "Frontend Container"
            VueApp["Vue.js App"]
            Nginx["Nginx Server"]
        end
    end
    
    subgraph "External Infrastructure"
        ExternalMySQL["External MySQL Server<br/>(MYSQL_HOST)"]
        ExternalDB[("Database<br/>(MYSQL_DATABASE)")]
        DBBackup["Backup System"]
        DBMonitoring["Monitoring/Alerting"]
    end
    
    subgraph "Environment Variables"
        DBProvider["DB_PROVIDER=mysql"]
        DBHost["MYSQL_HOST=external-ip"]
        DBUser["MYSQL_USER"]
        DBPass["MYSQL_PASSWORD"]
        DBName["MYSQL_DATABASE"]
    end
    
    DBProvider --> FastAPI
    DBHost --> MySQLConnector
    DBUser --> MySQLConnector
    DBPass --> MySQLConnector
    DBName --> MySQLConnector
    
    FastAPI --> SQLAlchemy
    SQLAlchemy --> MySQLConnector
    MySQLConnector -->|"TCP 3306"| ExternalMySQL
    ExternalMySQL --> ExternalDB
    ExternalMySQL --> DBBackup
    ExternalMySQL --> DBMonitoring
```

**Diagram: External MySQL Deployment Architecture**

Sources: [README.md:89-96]()

### Network Considerations

When using an external MySQL server:

1. **Network Accessibility**: Ensure the MySQL host is reachable from the Docker network. This may require:
   - Configuring firewall rules
   - Using the host machine's IP address (not `localhost`)
   - Setting up Docker network bridge configuration

2. **Database Initialization**: The backend will automatically create tables on first run, but ensure:
   - The target database exists
   - The user has sufficient privileges (`CREATE`, `ALTER`, `DROP`, `SELECT`, `INSERT`, `UPDATE`, `DELETE`)

3. **SSL/TLS**: For production deployments, consider enabling SSL connections using additional MySQL connection parameters in the database URL.

---

## Deployment Decision Flow

```mermaid
flowchart TD
    Start["Start Deployment"]
    CheckDB{"Database<br/>Requirements?"}
    
    Start --> CheckDB
    
    CheckDB -->|"Simple, embedded,<br/>low traffic"| SQLite["Use SQLite Deployment"]
    CheckDB -->|"Need relational features,<br/>moderate traffic"| CheckInfra{"Existing<br/>MySQL<br/>Infrastructure?"}
    
    CheckInfra -->|"No"| ContainerMySQL["Use Containerized<br/>MySQL Deployment<br/>(--profile mysql)"]
    CheckInfra -->|"Yes"| ExternalMySQL["Use External<br/>MySQL Deployment"]
    
    SQLite --> ConfigSQLite["Set DB_PROVIDER=sqlite<br/>Configure SQLITE_DATABASE_URL"]
    ContainerMySQL --> ConfigContainer["Set DB_PROVIDER=mysql<br/>Configure MYSQL_* vars<br/>Set MYSQL_HOST=mysql"]
    ExternalMySQL --> ConfigExternal["Set DB_PROVIDER=mysql<br/>Configure MYSQL_* vars<br/>Set MYSQL_HOST=<external-ip>"]
    
    ConfigSQLite --> Deploy["docker compose up -d"]
    ConfigContainer --> DeployProfile["docker compose<br/>--profile mysql up -d"]
    ConfigExternal --> Deploy
    
    Deploy --> Done["Deployment Complete"]
    DeployProfile --> Done
```

**Diagram: Deployment Configuration Decision Flow**

Sources: [README.md:64-96]()

---

## Docker Compose Configuration Files

### Primary Compose File

The main Docker Compose configuration is located at `docker-compose.yml` (or `deploy/docker-compose.yml` for production builds). This file defines:

- **Backend service**: Built from [deploy/Dockerfile](), runs the FastAPI application
- **Frontend service**: Built from [deploy/Dockerfile](), serves the Vue.js application via Nginx
- **MySQL service** (profile: `mysql`): Optional MySQL 8.0 container
- **Volumes**: Data persistence volumes for SQLite and MySQL
- **Networks**: Internal Docker network for inter-service communication

### Dockerfile Structure

The [deploy/Dockerfile]() uses a multi-stage build process:

1. **Frontend build stage**: Compiles Vue.js application using Node.js
2. **Backend stage**: Prepares Python environment and installs dependencies
3. **Final stage**: Combines frontend static files with backend runtime

The [.dockerignore]() file ensures unnecessary files are excluded from the Docker build context, reducing image size and build time.

Sources: [.dockerignore:1-100](), [README.md:185-189]()

---

## Environment Variable Configuration

### Core Deployment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DB_PROVIDER` | No | `sqlite` | Database backend: `sqlite` or `mysql` |
| `SQLITE_DATABASE_URL` | Conditional | `sqlite:///./app.db` | SQLite database file path (if `DB_PROVIDER=sqlite`) |
| `SQLITE_STORAGE_SOURCE` | No | Docker volume | Host path for SQLite storage mapping |
| `MYSQL_HOST` | Conditional | `mysql` | MySQL server hostname (if `DB_PROVIDER=mysql`) |
| `MYSQL_PORT` | No | `3306` | MySQL server port |
| `MYSQL_USER` | Conditional | `root` | MySQL username (if `DB_PROVIDER=mysql`) |
| `MYSQL_PASSWORD` | Conditional | - | MySQL password (if `DB_PROVIDER=mysql`) |
| `MYSQL_DATABASE` | No | `arboris` | MySQL database name |
| `MYSQL_ROOT_PASSWORD` | Conditional | - | MySQL root password (containerized MySQL only) |

### Service Dependencies

The backend service startup depends on database availability:
- **SQLite**: No dependencies, immediate startup
- **Containerized MySQL**: Backend waits for MySQL container health check
- **External MySQL**: Backend attempts connection with retry logic

For comprehensive environment variable documentation, see [Configuration Guide](#2.2).

Sources: [README.md:99-114]()

---

## Data Persistence and Backup

### SQLite Persistence

**Docker Volume (Default)**:
- Data stored in `sqlite_data` volume managed by Docker
- Persists across container restarts and updates
- Backup: `docker cp <container>:/app/app.db ./backup.db`

**Host Filesystem Mapping**:
- Set `SQLITE_STORAGE_SOURCE=./storage` in `.env`
- Database file accessible at `./storage/app.db`
- Backup: Standard filesystem copy

### MySQL Persistence

**Containerized MySQL**:
- Data stored in `mysql_data` Docker volume
- Persists independently of container lifecycle
- Backup: `docker exec <mysql-container> mysqldump -u root -p arboris > backup.sql`

**External MySQL**:
- Data persistence managed by external infrastructure
- Backup procedures depend on external database setup

Sources: [README.md:113-114](), [.dockerignore:62-63]()

---

## Deployment Command Reference

### Standard Commands

```bash
# SQLite deployment (default)
docker compose up -d

# MySQL deployment (containerized)
DB_PROVIDER=mysql docker compose --profile mysql up -d

# MySQL deployment (external)
DB_PROVIDER=mysql docker compose up -d

# Stop all services
docker compose down

# Stop and remove volumes (data loss)
docker compose down -v

# View logs
docker compose logs -f

# Rebuild containers
docker compose up -d --build
```

### Service Management

```bash
# Restart backend only
docker compose restart backend

# Scale frontend (multiple instances)
docker compose up -d --scale frontend=3

# Execute command in backend container
docker compose exec backend python -m app.db.init_db
```

Sources: [README.md:64-96](), [README.md:185-189]()

---

## Related Documentation

- [Installation and Dependencies](#2.1): Prerequisites and dependency installation
- [Configuration Guide](#2.2): Comprehensive environment variable reference
- [Docker Compose Deployment](#6.1): Production deployment best practices
- [Database Configuration and Migration](#6.3): Database-specific configuration and schema management
- [Environment Configuration for Production](#6.2): Production security and secrets management

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/core/config.py
- backend/app/main.py

</details>



## Purpose and Scope

This document provides a high-level technical overview of the Arboris system architecture, including the technology stack, major components, and how they interact. It serves as an entry point for understanding the system design before diving into specific subsystems.

For detailed information about specific components:
- Backend implementation details: see [Backend Architecture](#3.2)
- Database schema and models: see [Database Design](#3.3)
- External service integrations: see [External Integrations](#3.4)
- Deployment procedures: see [Deployment Options](#2.3)

## Technology Stack

Arboris is a full-stack web application designed for AI-assisted novel writing. The following table summarizes the core technologies:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend Framework** | FastAPI (Python) | REST API server, async request handling |
| **Frontend Framework** | Vue.js 3 + TailwindCSS | Single-page application, responsive UI |
| **Primary Database** | SQLite (default) / MySQL | Relational data storage (users, novels, chapters) |
| **Vector Database** | LibSQL | Embedding storage for RAG (Retrieval-Augmented Generation) |
| **ORM** | SQLAlchemy (async) | Database abstraction and async query interface |
| **AI Integration** | OpenAI-compatible APIs | LLM for content generation, embeddings |
| **Authentication** | JWT + OAuth 2.0 | Token-based auth, Linux.do OAuth provider |
| **Email** | SMTP | Verification codes, notifications |
| **Containerization** | Docker + Docker Compose | Deployment packaging and orchestration |
| **Web Server** | Uvicorn (ASGI) | Production-grade async server |

**Sources:** [README.md:134-140](), [backend/app/main.py:1-106]()

## High-Level System Architecture

The following diagram shows the overall system architecture and how major components interact:

```mermaid
graph TB
    User["User (Web Browser)"]
    
    subgraph Frontend["Frontend Container"]
        Vue["Vue.js SPA<br/>(TailwindCSS)"]
    end
    
    subgraph Backend["Backend Container<br/>(FastAPI + Uvicorn)"]
        MainApp["main.py<br/>(FastAPI app)"]
        APIRouter["api/routers/*<br/>(APIRouter modules)"]
        Services["services/*<br/>(Business logic)"]
        CoreConfig["core/config.py<br/>(Settings)"]
        CoreSecurity["core/security.py<br/>(JWT, hashing)"]
        DBSession["db/session.py<br/>(AsyncSessionLocal)"]
        Models["models/*<br/>(SQLAlchemy ORM)"]
    end
    
    subgraph Storage["Data Storage"]
        SQLiteDB[("SQLite<br/>(arboris.db)")]
        MySQLDB[("MySQL<br/>(optional)")]
        VectorDB[("LibSQL Vector DB<br/>(embeddings)")]
    end
    
    subgraph External["External Services"]
        LLM["OpenAI API<br/>(or compatible)"]
        SMTP["SMTP Server<br/>(email)"]
        LinuxDO["Linux.do OAuth"]
    end
    
    User --> Vue
    Vue -- "REST API (HTTP/JSON)" --> MainApp
    MainApp --> APIRouter
    APIRouter --> Services
    Services --> Models
    Models --> DBSession
    
    DBSession --> SQLiteDB
    DBSession --> MySQLDB
    
    MainApp --> CoreConfig
    MainApp --> CoreSecurity
    Services --> CoreConfig
    
    Services -- "LLM requests" --> LLM
    Services -- "Store/query vectors" --> VectorDB
    Services -- "Send emails" --> SMTP
    APIRouter -- "OAuth flow" --> LinuxDO
```

**Sources:** [backend/app/main.py:77-93](), [backend/app/core/config.py:10-262](), [README.md:1-215]()

## Component Overview

### Frontend Layer

The frontend is a Vue.js 3 single-page application that provides the user interface for novel writing and management. It communicates with the backend exclusively through REST API calls.

**Key characteristics:**
- Built with Vue 3 Composition API
- Styled with TailwindCSS for responsive design
- Served as static files in production
- Development server runs on port 5173 by default

**Sources:** [README.md:165-173]()

### Backend Layer

#### FastAPI Application (`main.py`)

The central FastAPI application serves as the entry point for all backend operations. It performs the following initialization tasks:

1. **Logging Configuration**: Sets up structured logging with configurable levels via `LOGGING_LEVEL` environment variable [backend/app/main.py:17-64]()
2. **Lifespan Management**: Uses async context manager to initialize database and preload prompt cache on startup [backend/app/main.py:67-74]()
3. **CORS Middleware**: Enables cross-origin requests (configured for all origins in development) [backend/app/main.py:85-91]()
4. **Router Registration**: Includes the main API router that aggregates all endpoint modules [backend/app/main.py:93]()

**Sources:** [backend/app/main.py:1-106]()

#### Configuration System (`core/config.py`)

The `Settings` class centralizes all configuration using Pydantic settings management:

```mermaid
graph LR
    EnvFiles[".env files"]
    SettingsClass["Settings class<br/>(BaseSettings)"]
    
    subgraph ConfigSections["Configuration Sections"]
        AppConfig["App config<br/>(app_name, debug, etc)"]
        SecurityConfig["Security<br/>(secret_key, JWT)"]
        DBConfig["Database<br/>(db_provider, urls)"]
        LLMConfig["LLM config<br/>(API keys, models)"]
        EmailConfig["SMTP config"]
        OAuthConfig["OAuth config<br/>(Linux.do)"]
        VectorConfig["Vector DB config"]
    end
    
    EnvFiles --> SettingsClass
    SettingsClass --> AppConfig
    SettingsClass --> SecurityConfig
    SettingsClass --> DBConfig
    SettingsClass --> LLMConfig
    SettingsClass --> EmailConfig
    SettingsClass --> OAuthConfig
    SettingsClass --> VectorConfig
    
    SettingsClass --> GetSettings["get_settings()<br/>(cached)"]
```

The `Settings` class provides computed properties for database connection strings and environment detection:
- `sqlalchemy_database_uri`: Generates async-compatible connection strings for SQLite or MySQL [backend/app/core/config.py:211-242]()
- `is_sqlite_backend`: Boolean helper for backend-specific logic [backend/app/core/config.py:244-247]()
- `vector_store_enabled`: Determines if vector database is configured [backend/app/core/config.py:249-252]()

**Sources:** [backend/app/core/config.py:10-262]()

#### API Router System

The backend uses a modular router architecture where each functional area has its own router module:

| Router Module | Route Prefix | Purpose |
|--------------|--------------|---------|
| `api/routers/auth.py` | `/api/auth` | User registration, login, OAuth, token management |
| `api/routers/novels.py` | `/api/novels` | Novel CRUD, concept development, blueprint generation |
| `api/routers/writer.py` | `/api/writer` | Chapter generation, version management, outline editing |
| `api/routers/admin.py` | `/api/admin` | User management, system stats, prompt configuration |
| `api/routers/llm_config.py` | `/api/llm-config` | User-specific LLM settings |
| `api/routers/updates.py` | `/api/updates` | System announcements and update logs |

All routers are aggregated in `api/routers/__init__.py` and included in the main FastAPI app.

**Sources:** [backend/app/main.py:14](), [README.md:35-51]()

### Service Layer

The service layer implements business logic and coordinates between API routers, database models, and external services. Key service modules include:

- **Novel Services**: Manage novel metadata, world-building elements (characters, locations, factions)
- **Writer Services**: Handle chapter generation, version comparison, and outline management
- **Prompt Service**: Manage and cache system prompts for LLM interactions
- **Vector Service**: Handle embedding generation and similarity search for RAG
- **Email Service**: Send verification codes and notifications

Services receive database sessions via dependency injection and interact with ORM models.

**Sources:** [backend/app/main.py:12-13]()

### Data Storage Layer

#### Primary Database (SQLite/MySQL)

The system supports two database backends, controlled by the `DB_PROVIDER` environment variable:

**SQLite Mode** (default):
- Connection string: `sqlite+aiosqlite:///storage/arboris.db` [backend/app/core/config.py:228-232]()
- Suitable for single-server deployments
- No external database service required
- Data persisted in Docker volume or mapped local directory

**MySQL Mode**:
- Connection string: `mysql+asyncmy://user:pass@host:port/database` [backend/app/core/config.py:235-242]()
- Suitable for distributed deployments
- Requires external MySQL server (or container)
- Password automatically URL-encoded for special characters

Both modes use SQLAlchemy's async engine with the `AsyncSessionLocal` factory for session management.

**Sources:** [backend/app/core/config.py:42-57](), [backend/app/core/config.py:211-242](), [README.md:81-95]()

#### Vector Database (LibSQL)

Optional vector database for storing chapter embeddings and enabling semantic search:

- Configured via `VECTOR_DB_URL` and `VECTOR_DB_AUTH_TOKEN` [backend/app/core/config.py:116-125]()
- Stores embeddings generated by OpenAI or Ollama embedding models
- Supports configurable chunk sizes and retrieval parameters [backend/app/core/config.py:126-149]()
- Enables RAG (Retrieval-Augmented Generation) for context-aware chapter generation

**Sources:** [backend/app/core/config.py:116-149]()

## Request Flow Architecture

The following diagram illustrates a typical authenticated API request flow through the system:

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Vue as "Vue.js App"
    participant FastAPI as "main.py<br/>(FastAPI)"
    participant Router as "APIRouter"
    participant Deps as "core/dependencies.py<br/>(get_current_user)"
    participant Security as "core/security.py<br/>(decode_token)"
    participant Service as "Service Layer"
    participant Models as "ORM Models"
    participant DB as "Database"
    participant LLM as "LLM API"
    
    Browser->>Vue: User action
    Vue->>FastAPI: POST /api/writer/generate-chapter<br/>(Authorization: Bearer token)
    FastAPI->>Router: Route to writer router
    Router->>Deps: Dependency injection (get_current_user)
    Deps->>Security: decode_access_token(token)
    Security-->>Deps: User payload
    Deps->>DB: Query user by ID
    DB-->>Deps: User object
    Deps-->>Router: Authenticated user
    Router->>Service: Call writer service method
    Service->>Models: Query chapter/outline data
    Models->>DB: SQL query
    DB-->>Models: Results
    Models-->>Service: ORM objects
    Service->>LLM: Generate chapter with context
    LLM-->>Service: Generated content
    Service->>Models: Save new chapter version
    Models->>DB: INSERT/UPDATE
    Service-->>Router: Response data
    Router-->>FastAPI: HTTP response
    FastAPI-->>Vue: JSON response
    Vue-->>Browser: Update UI
```

**Sources:** [backend/app/main.py:1-106](), [backend/app/core/config.py:10-262]()

## Configuration and Environment Management

Configuration flows from environment variables through the `Settings` class to all components:

```mermaid
graph TD
    EnvExampleFile[".env.example<br/>(template)"]
    EnvFile[".env<br/>(actual config)"]
    EnvVars["Environment Variables<br/>(Docker, shell)"]
    
    SettingsInit["Settings.__init__()<br/>(Pydantic validation)"]
    SettingsCached["get_settings()<br/>(LRU cached)"]
    SettingsInstance["settings instance<br/>(global)"]
    
    MainApp["main.py"]
    Routers["API Routers"]
    Services["Service Layer"]
    DBSession["db/session.py<br/>(engine creation)"]
    
    EnvExampleFile -.->|"template for"| EnvFile
    EnvFile --> EnvVars
    EnvVars --> SettingsInit
    SettingsInit --> SettingsCached
    SettingsCached --> SettingsInstance
    
    SettingsInstance --> MainApp
    SettingsInstance --> Routers
    SettingsInstance --> Services
    SettingsInstance --> DBSession
```

**Key configuration categories:**

| Category | Key Variables | Location |
|----------|--------------|----------|
| **Application** | `APP_NAME`, `DEBUG`, `LOGGING_LEVEL` | [backend/app/core/config.py:14-31]() |
| **Security** | `SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | [backend/app/core/config.py:34-40]() |
| **Database** | `DB_PROVIDER`, `DATABASE_URL`, `MYSQL_*` | [backend/app/core/config.py:42-57]() |
| **LLM** | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL_NAME` | [backend/app/core/config.py:65-72]() |
| **Vector DB** | `VECTOR_DB_URL`, `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL` | [backend/app/core/config.py:80-149]() |
| **Email** | `SMTP_SERVER`, `SMTP_USERNAME`, `SMTP_PASSWORD` | [backend/app/core/config.py:170-174]() |
| **OAuth** | `ENABLE_LINUXDO_LOGIN`, `LINUXDO_CLIENT_ID`, `LINUXDO_CLIENT_SECRET` | [backend/app/core/config.py:27-31](), [backend/app/core/config.py:152-167]() |

The `get_settings()` function uses `@lru_cache` to ensure configuration is loaded only once per application lifecycle [backend/app/core/config.py:255-258]().

**Sources:** [backend/app/core/config.py:10-262](), [README.md:99-114]()

## Deployment Architecture

Arboris supports containerized deployment via Docker Compose with multiple configuration profiles:

```mermaid
graph TB
    subgraph DockerCompose["docker-compose.yml"]
        ComposeFile["Docker Compose<br/>Orchestration"]
    end
    
    subgraph Profiles["Deployment Profiles"]
        DefaultProfile["Default Profile<br/>(SQLite)"]
        MySQLProfile["MySQL Profile<br/>(with MySQL container)"]
        ExternalProfile["External Profile<br/>(external MySQL)"]
    end
    
    subgraph Containers["Running Containers"]
        BackendContainer["Backend Container<br/>(FastAPI + Uvicorn)"]
        FrontendContainer["Frontend Container<br/>(Nginx + static files)"]
        MySQLContainer["MySQL Container<br/>(optional)"]
        VectorContainer["LibSQL Container<br/>(optional)"]
    end
    
    subgraph Volumes["Persistent Storage"]
        SQLiteVolume["storage/<br/>(SQLite data)"]
        MySQLVolume["MySQL data volume"]
        VectorVolume["Vector DB volume"]
    end
    
    ComposeFile --> DefaultProfile
    ComposeFile --> MySQLProfile
    ComposeFile --> ExternalProfile
    
    DefaultProfile --> BackendContainer
    DefaultProfile --> FrontendContainer
    
    MySQLProfile --> BackendContainer
    MySQLProfile --> FrontendContainer
    MySQLProfile --> MySQLContainer
    
    ExternalProfile --> BackendContainer
    ExternalProfile --> FrontendContainer
    
    BackendContainer --> SQLiteVolume
    MySQLContainer --> MySQLVolume
    VectorContainer --> VectorVolume
    
    BackendContainer -.->|"optional"| VectorContainer
```

**Deployment modes:**

1. **SQLite (Default)**: Single-container deployment with embedded database
   - Command: `docker compose up -d` [README.md:76]()
   - Data stored in Docker volume or mapped directory
   - Suitable for development and small deployments

2. **MySQL (Containerized)**: Multi-container with managed MySQL
   - Command: `DB_PROVIDER=mysql docker compose --profile mysql up -d` [README.md:86]()
   - MySQL runs in separate container with persistent volume
   - Automatic database initialization

3. **MySQL (External)**: Backend container with external database
   - Command: `DB_PROVIDER=mysql docker compose up -d` [README.md:94]()
   - Connects to existing MySQL server
   - Requires `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD` configuration

**Sources:** [README.md:64-95](), [backend/app/core/config.py:42-57]()

## Initialization and Lifecycle

The FastAPI application follows this initialization sequence:

```mermaid
sequenceDiagram
    participant Docker as "Docker"
    participant Main as "main.py"
    participant Lifespan as "lifespan()<br/>(async context)"
    participant InitDB as "db/init_db.py<br/>(init_db)"
    participant Engine as "SQLAlchemy Engine"
    participant PromptService as "PromptService"
    participant App as "FastAPI app"
    
    Docker->>Main: Start application
    Main->>Lifespan: Enter lifespan context
    Lifespan->>InitDB: await init_db()
    InitDB->>Engine: Create tables (CREATE IF NOT EXISTS)
    InitDB->>Engine: Insert default admin user
    InitDB->>Engine: Insert default prompts
    Engine-->>InitDB: Complete
    InitDB-->>Lifespan: Complete
    Lifespan->>PromptService: Preload prompt cache
    PromptService-->>Lifespan: Complete
    Lifespan-->>Main: Ready
    Main->>App: Start accepting requests
    
    Note over App: Application running...
    
    Docker->>Main: Shutdown signal
    Main->>Lifespan: Exit lifespan context
    Lifespan->>Engine: Close connections
    Lifespan-->>Main: Cleanup complete
```

**Startup sequence:**

1. **Logging Configuration**: Dictionary-based logging setup with configurable levels [backend/app/main.py:17-64]()
2. **Database Initialization**: Tables created, default admin user and prompts inserted [backend/app/main.py:70]()
3. **Prompt Cache Preload**: System prompts loaded into memory for fast access [backend/app/main.py:71-73]()
4. **CORS Middleware**: Cross-origin request handling configured [backend/app/main.py:85-91]()
5. **Router Registration**: All API endpoints mounted [backend/app/main.py:93]()
6. **Health Check Endpoints**: Monitoring endpoints registered [backend/app/main.py:97-105]()

**Sources:** [backend/app/main.py:67-106]()

## External Service Integration

The system integrates with multiple external services for extended functionality:

| Service | Purpose | Configuration | Used By |
|---------|---------|---------------|---------|
| **OpenAI API** | LLM content generation | `OPENAI_API_KEY`, `OPENAI_BASE_URL` | Writer services, concept development |
| **Embedding API** | Vector embeddings for RAG | `EMBEDDING_API_KEY`, `EMBEDDING_BASE_URL` | Vector service |
| **LibSQL** | Vector similarity search | `VECTOR_DB_URL`, `VECTOR_DB_AUTH_TOKEN` | Writer service (RAG context) |
| **SMTP** | Email verification, notifications | `SMTP_SERVER`, `SMTP_USERNAME` | Auth service |
| **Linux.do OAuth** | Third-party authentication | `LINUXDO_CLIENT_ID`, `LINUXDO_REDIRECT_URI` | Auth router |

All external integrations are optional except for the LLM API (required for core writing features). The system gracefully handles missing configurations by disabling optional features.

**Sources:** [backend/app/core/config.py:65-167](), [README.md:121-127]()

## Security Architecture

The security model implements multiple layers of protection:

**Authentication Flow:**
- JWT tokens issued on successful login [backend/app/core/config.py:36-40]()
- Tokens validated via dependency injection (`get_current_user`) on protected routes
- Password hashing using secure algorithms (implemented in `core/security.py`)
- Optional OAuth 2.0 flow with Linux.do provider [backend/app/core/config.py:152-167]()

**Key Security Features:**
- Configurable token expiration (default: 7 days) [backend/app/core/config.py:36-40]()
- Secret key for JWT signing (must be set via `SECRET_KEY`) [backend/app/core/config.py:34]()
- Email verification for registration (when enabled) [backend/app/core/config.py:170-174]()
- Admin-only endpoints protected by role-based access control
- API keys stored server-side, never exposed to frontend [README.md:123-124]()

**Sources:** [backend/app/core/config.py:34-40](), [README.md:123-124]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/__init__.py
- backend/app/api/routers/__init__.py
- backend/app/main.py

</details>



## Purpose and Scope

This document details the internal architecture of the Arboris FastAPI backend, focusing on the application structure, routing organization, middleware configuration, and request processing flow. It covers the modular design patterns used to organize API endpoints, the service layer that encapsulates business logic, and how core modules are integrated into the application lifecycle.

For information about specific API endpoints and their functionality, see [API Routers](#4.3). For details on database models and session management, see [Database Layer](#4.2). For configuration and security mechanisms, see [Core Modules](#4.1).

---

## Application Entry Point

The FastAPI application is initialized in `backend/app/main.py`, which serves as the central orchestration point for the entire backend system. This file configures logging, sets up middleware, registers routers, and manages the application lifecycle.

### FastAPI Application Instance

The main application instance is created at [backend/app/main.py:77-82]():

```python
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="1.0.0",
    lifespan=lifespan,
)
```

The application is configured using settings from `core.config.settings` and includes a custom lifespan context manager for startup and shutdown operations.

**Sources:** [backend/app/main.py:1-106]()

---

## Application Initialization Flow

The following diagram illustrates how the backend application is initialized and how its major components are connected:

```mermaid
graph TD
    main["main.py"]
    FastAPI["FastAPI(lifespan=lifespan)"]
    lifespan["@asynccontextmanager lifespan()"]
    init_db["init_db()"]
    preload["PromptService.preload()"]
    CORS["CORSMiddleware"]
    api_router["api_router from api.routers"]
    health["/health, /api/health endpoints"]
    settings["core.config.settings"]
    
    main --> FastAPI
    main --> CORS
    main --> api_router
    main --> health
    main --> settings
    FastAPI --> lifespan
    lifespan --> init_db
    lifespan --> preload
```

**Initialization Sequence:**

1. **Logging Configuration**: [backend/app/main.py:17-64]() - Structured logging using `dictConfig` with separate loggers for different modules
2. **Lifespan Management**: [backend/app/main.py:67-74]() - Async context manager that runs database initialization and prompt cache preloading on startup
3. **FastAPI Instance Creation**: [backend/app/main.py:77-82]() - Application instance with title, debug mode, and version
4. **CORS Middleware**: [backend/app/main.py:85-91]() - Configured to allow all origins (should be restricted in production)
5. **Router Registration**: [backend/app/main.py:93]() - Main API router is included
6. **Health Endpoints**: [backend/app/main.py:97-105]() - Two health check endpoints for monitoring

**Sources:** [backend/app/main.py:1-106]()

---

## Router System Architecture

The backend uses a hierarchical router system where individual feature routers are aggregated into a single `api_router` that is then mounted on the main FastAPI application.

### Router Aggregation Structure

```mermaid
graph TD
    app["FastAPI app (main.py)"]
    api_router["api_router (api.routers.__init__)"]
    auth["auth.router"]
    novels["novels.router"]
    writer["writer.router"]
    admin["admin.router"]
    updates["updates.router"]
    llm_config["llm_config.router"]
    
    app -->|include_router| api_router
    api_router -->|include_router| auth
    api_router -->|include_router| novels
    api_router -->|include_router| writer
    api_router -->|include_router| admin
    api_router -->|include_router| updates
    api_router -->|include_router| llm_config
```

The router aggregation is defined in [backend/app/api/routers/__init__.py:1-13]():

| Router Module | Purpose | Typical Endpoints |
|---------------|---------|-------------------|
| `auth.router` | Authentication and user management | `/api/auth/token`, `/api/auth/users` |
| `novels.router` | Novel project management | `/api/novels`, `/api/novels/{id}` |
| `writer.router` | Chapter generation and writing assistance | `/api/writer/generate`, `/api/writer/chapters` |
| `admin.router` | Administrative operations | `/api/admin/users`, `/api/admin/stats` |
| `updates.router` | System updates and announcements | `/api/updates` |
| `llm_config.router` | User-specific LLM configuration | `/api/llm-config` |

**Sources:** [backend/app/api/routers/__init__.py:1-13](), [backend/app/main.py:93]()

---

## Modular Architecture Pattern

The backend follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    Client["HTTP Client"]
    Router["API Router Layer"]
    Dependencies["Dependency Injection Layer"]
    Service["Service Layer"]
    Models["ORM Models"]
    Database["Database"]
    External["External Services (LLM, SMTP, OAuth)"]
    
    Client -->|"HTTP Request"| Router
    Router -->|"uses"| Dependencies
    Router -->|"calls"| Service
    Dependencies -->|"provides"| Service
    Service -->|"queries/updates"| Models
    Service -->|"interacts with"| External
    Models -->|"persists to"| Database
    
    subgraph "Core Modules"
        config["core.config.settings"]
        security["core.security"]
        deps["core.dependencies"]
    end
    
    Dependencies --> deps
    Service --> config
    Service --> security
```

### Layer Responsibilities

| Layer | Module Location | Responsibility |
|-------|----------------|----------------|
| **API Router** | `backend/app/api/routers/` | HTTP endpoint definitions, request/response validation, route parameters |
| **Dependency Injection** | `backend/app/core/dependencies.py` | Authentication, database session management, user context |
| **Service** | `backend/app/services/` | Business logic, external API calls, data transformation |
| **ORM Models** | `backend/app/models/` | Database table definitions, relationships, data validation |
| **Database Session** | `backend/app/db/session.py` | Connection management, session lifecycle |

**Sources:** Based on diagram 2 from the provided high-level architecture

---

## Request Processing Flow

The following diagram shows how an authenticated API request flows through the backend:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI app"
    participant CORS as "CORSMiddleware"
    participant Router as "APIRouter"
    participant Deps as "get_current_user"
    participant Service as "Service Layer"
    participant DB as "AsyncSession"
    participant Model as "SQLAlchemy Model"
    
    Client->>FastAPI: "HTTP Request + JWT Token"
    FastAPI->>CORS: "Process CORS headers"
    CORS->>Router: "Forward to route handler"
    Router->>Deps: "Dependency: get_current_user()"
    Deps->>DB: "Query user by token"
    DB->>Model: "SQLAlchemy query"
    Model-->>Deps: "User instance"
    Deps-->>Router: "Authenticated user"
    Router->>Service: "Service method call"
    Service->>DB: "Business logic queries"
    DB->>Model: "ORM operations"
    Model-->>Service: "Result data"
    Service-->>Router: "Processed result"
    Router-->>Client: "JSON response"
```

### Request Processing Steps

1. **CORS Middleware Processing**: [backend/app/main.py:85-91]() - Handles cross-origin requests and adds appropriate headers
2. **Route Matching**: FastAPI matches the request path to the appropriate router handler
3. **Dependency Injection**: Dependencies like `get_current_user` are resolved before the handler executes (see [Dependency Injection](#4.1.3))
4. **Handler Execution**: Router handler function processes the request
5. **Service Layer Invocation**: Business logic is delegated to service classes
6. **Database Operations**: Services interact with ORM models and database sessions
7. **Response Serialization**: Results are serialized to JSON according to Pydantic schemas

**Sources:** [backend/app/main.py:85-91](), general FastAPI request lifecycle

---

## Middleware Configuration

The backend currently uses CORS middleware to handle cross-origin requests. The configuration at [backend/app/main.py:85-91]() permits all origins, methods, and headers:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Note:** The wildcard configuration (`["*"]`) is suitable for development but should be restricted to specific domains in production environments. See [Environment Configuration for Production](#6.2) for security best practices.

**Sources:** [backend/app/main.py:85-91]()

---

## Logging Configuration

The backend implements structured logging with hierarchical logger configuration using Python's `dictConfig`. The logging setup at [backend/app/main.py:17-64]() creates separate loggers for different modules:

| Logger Name | Purpose | Level Source |
|-------------|---------|--------------|
| `backend` | Root backend logger | `settings.logging_level` |
| `app` | Application-level events | `settings.logging_level` |
| `backend.app` | Backend application module | `settings.logging_level` |
| `backend.api` | API router events | `settings.logging_level` |
| `backend.services` | Service layer operations | `settings.logging_level` |
| Root logger | Default for all other loggers | `WARNING` |

All loggers use a console handler with a timestamp-level-name-message format. The logging level is configured via the `LOGGING_LEVEL` environment variable (see [Configuration Management](#4.1.1)).

**Sources:** [backend/app/main.py:17-64]()

---

## Lifecycle Management

The backend uses FastAPI's lifespan context manager pattern to manage startup and shutdown operations.

### Startup Operations

The `lifespan` async context manager at [backend/app/main.py:67-74]() performs these operations on startup:

```mermaid
graph LR
    startup["Application Startup"]
    init_db["init_db() - Database Initialization"]
    session["Create AsyncSessionLocal"]
    prompt["PromptService.preload()"]
    ready["Application Ready"]
    
    startup --> init_db
    init_db --> session
    session --> prompt
    prompt --> ready
```

1. **Database Initialization**: Calls `init_db()` to create tables and load default data
2. **Session Creation**: Creates a temporary async database session
3. **Prompt Cache Preload**: Uses `PromptService.preload()` to load all prompts into memory cache
4. **Ready State**: Application is ready to accept requests

The lifespan context ensures these operations complete before any HTTP requests are processed.

**Sources:** [backend/app/main.py:67-74](), [backend/app/main.py:11](), [backend/app/main.py:12]()

---

## Health Check Endpoints

The application exposes two health check endpoints for monitoring and Docker health checks:

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `GET /health` | Root-level health check | JSON status object |
| `GET /api/health` | API-prefixed health check | JSON status object |

Both endpoints return at [backend/app/main.py:97-105]():

```json
{
  "status": "healthy",
  "app": "<app_name from settings>",
  "version": "1.0.0"
}
```

These endpoints are unauthenticated and can be used by load balancers, container orchestration systems, and monitoring tools to verify the application is running.

**Sources:** [backend/app/main.py:97-105]()

---

## Service Layer Pattern

While the service layer implementation is not shown in the provided files, the architecture follows a clear pattern where routers delegate business logic to service classes. This is evidenced by:

- The import of `PromptService` in [backend/app/main.py:12]()
- References in the high-level architecture diagrams showing `services/*` modules
- The modular structure where routers focus on HTTP concerns while services handle business logic

Services are typically instantiated with a database session and provide methods that encapsulate complex operations like:
- Novel concept development
- Chapter generation using LLMs
- User management operations
- Prompt template management
- Statistics aggregation

For detailed documentation of specific services, see [Backend Components](#4).

**Sources:** [backend/app/main.py:12](), [backend/app/main.py:72-73](), architecture diagrams

---

## Core Module Integration

The backend integrates several core modules that provide cross-cutting functionality:

```mermaid
graph TD
    settings["core.config.settings (Settings class)"]
    security["core.security (password hashing, JWT)"]
    dependencies["core.dependencies (FastAPI dependencies)"]
    
    main["main.py"]
    routers["API Routers"]
    services["Services"]
    
    main -->|"imports"| settings
    routers -->|"uses"| dependencies
    routers -->|"uses"| security
    services -->|"uses"| settings
    services -->|"uses"| security
    dependencies -->|"uses"| security
    dependencies -->|"uses"| settings
```

| Core Module | Import Location | Purpose |
|-------------|----------------|---------|
| `core.config.settings` | [backend/app/main.py:10]() | Application configuration and environment variables |
| `core.security` | Via dependencies | Password hashing, JWT token operations |
| `core.dependencies` | Via routers | Database session and authentication dependencies |

These core modules are documented in detail in [Core Modules](#4.1).

**Sources:** [backend/app/main.py:10](), architecture diagrams

---

## Module Organization Summary

The backend codebase is organized into the following top-level packages:

| Package | Purpose | Entry Point |
|---------|---------|-------------|
| `api/` | API routers and endpoint definitions | `api.routers.api_router` |
| `core/` | Configuration, security, and shared utilities | `core.config.settings` |
| `db/` | Database configuration and initialization | `db.session.AsyncSessionLocal` |
| `models/` | SQLAlchemy ORM models | Individual model classes |
| `services/` | Business logic and external integrations | Service classes |
| `schemas/` | Pydantic request/response schemas | Schema classes |

The main application at [backend/app/main.py:77-82]() ties these modules together through dependency injection, middleware, and the router system.

**Sources:** [backend/app/main.py:1-106](), [backend/app/api/routers/__init__.py:1-13](), architecture diagrams

---

# Page: Database Design

# Database Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/base.py
- backend/app/db/init_db.py
- backend/app/models/admin_setting.py

</details>



## Purpose and Scope

This document describes the database design architecture of the Arboris system, including the database technology choices, ORM patterns, table schema organization, and initialization processes. It covers the overall design philosophy and core database infrastructure components.

For detailed documentation of individual database models and their fields, see [Database Models](#4.2.1). For session management implementation details, see [Session Management](#4.2.2). For the complete database initialization workflow, see [Database Initialization](#4.2.3).

**Sources:** [backend/app/db/base.py:1-10](), [backend/app/db/init_db.py:1-123]()

---

## Database Technology Stack

The Arboris system supports multiple database backends through SQLAlchemy's async ORM layer:

| Database | Driver | Use Case |
|----------|--------|----------|
| **SQLite** | `aiosqlite` | Development, single-server deployments |
| **MySQL** | `aiomysql` | Production, multi-server deployments |

The database connection is configured via the `SQLALCHEMY_DATABASE_URI` environment variable, which is loaded by the `Settings` class in [backend/app/core/config.py](). The system uses SQLAlchemy 2.0's async API throughout the codebase for non-blocking database operations.

**Connection String Format:**
- SQLite: `sqlite+aiosqlite:///./data/arboris.db`
- MySQL: `mysql+aiomysql://user:pass@host:port/database`

**Sources:** [backend/app/db/init_db.py:73-106]()

---

## ORM Architecture

### Base Class Structure

All database models inherit from a custom `Base` class that extends SQLAlchemy's `DeclarativeBase`:

```mermaid
classDiagram
    class DeclarativeBase {
        <<SQLAlchemy>>
    }
    class Base {
        +__tablename__() str
    }
    class User {
        +id: int
        +username: str
        +email: str
    }
    class Novel {
        +id: int
        +title: str
        +user_id: int
    }
    class SystemConfig {
        +key: str
        +value: str
    }
    
    DeclarativeBase <|-- Base
    Base <|-- User
    Base <|-- Novel
    Base <|-- SystemConfig
```

**Diagram: ORM Class Hierarchy**

The `Base` class provides automatic table name generation based on the class name:

[backend/app/db/base.py:4-9]()

```python
class Base(DeclarativeBase):
    @declared_attr.directive
    def __tablename__(cls) -> str:
        return cls.__name__.lower()
```

This converts class names to lowercase table names (e.g., `User` → `user`, `SystemConfig` → `systemconfig`).

**Sources:** [backend/app/db/base.py:1-10]()

---

## Database Models Overview

The system uses SQLAlchemy 2.0's `Mapped` type annotations for type-safe model definitions. Models are organized in the `backend/app/models/` directory:

| Model | Table Name | Primary Purpose |
|-------|------------|-----------------|
| `User` | `user` | User accounts and authentication |
| `Novel` | `novel` | Novel projects and metadata |
| `Chapter` | `chapter` | Novel chapters and content |
| `ChapterVersion` | `chapterversion` | Version control for chapters |
| `Outline` | `outline` | Story outlines and structure |
| `Prompt` | `prompt` | LLM prompt templates |
| `SystemConfig` | `systemconfig` | System-wide configuration |
| `AdminSetting` | `admin_settings` | Administrative settings |
| `LLMConfig` | `llmconfig` | User-specific LLM settings |
| `UpdateLog` | `updatelog` | System update announcements |

### Example Model Structure

The `AdminSetting` model demonstrates the basic pattern:

[backend/app/models/admin_setting.py:7-13]()

```python
class AdminSetting(Base):
    __tablename__ = "admin_settings"
    
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
```

This uses:
- `Mapped[type]` for type annotations
- `mapped_column()` for column definitions
- Explicit `__tablename__` override when needed

**Sources:** [backend/app/models/admin_setting.py:1-14]()

---

## Database Session Architecture

The database session layer uses SQLAlchemy's async session factory pattern:

```mermaid
graph TD
    Settings["Settings (config.py)"]
    engine["create_async_engine()"]
    AsyncSessionLocal["AsyncSessionLocal (sessionmaker)"]
    Session["AsyncSession instance"]
    API["API Routers"]
    
    Settings -->|"SQLALCHEMY_DATABASE_URI"| engine
    engine -->|creates| AsyncSessionLocal
    AsyncSessionLocal -->|yields| Session
    Session -->|"used by"| API
```

**Diagram: Session Factory Pattern**

Key components:
- **`engine`**: Created in [backend/app/db/session.py]() from `settings.sqlalchemy_database_uri`
- **`AsyncSessionLocal`**: Session factory using `async_sessionmaker`
- **`get_db()`**: Dependency function that yields session instances

Sessions are managed per-request through FastAPI's dependency injection system, ensuring proper lifecycle management and connection pooling.

**Sources:** [backend/app/db/init_db.py:15-16]()

---

## Database Initialization Process

The `init_db()` function in [backend/app/db/init_db.py]() handles complete database initialization:

```mermaid
flowchart TD
    Start["init_db()"]
    EnsureDB["_ensure_database_exists()"]
    CheckSQLite{{"Backend is SQLite?"}}
    CreateDir["Create parent directory"]
    CheckMySQL{{"Has database name?"}}
    AdminURL["Create admin connection URL"]
    CreateDB["CREATE DATABASE IF NOT EXISTS"]
    CreateTables["Base.metadata.create_all()"]
    CheckAdmin{{"Admin user exists?"}}
    CreateAdmin["Create default admin user"]
    SyncConfig["Sync SYSTEM_CONFIG_DEFAULTS"]
    SyncPrompts["_ensure_default_prompts()"]
    End["Commit and complete"]
    
    Start --> EnsureDB
    EnsureDB --> CheckSQLite
    CheckSQLite -->|Yes| CreateDir
    CheckSQLite -->|No| CheckMySQL
    CheckMySQL -->|Yes| AdminURL
    CheckMySQL -->|No| CreateTables
    AdminURL --> CreateDB
    CreateDir --> CreateTables
    CreateDB --> CreateTables
    CreateTables --> CheckAdmin
    CheckAdmin -->|No| CreateAdmin
    CheckAdmin -->|Yes| SyncConfig
    CreateAdmin --> SyncConfig
    SyncConfig --> SyncPrompts
    SyncPrompts --> End
```

**Diagram: Database Initialization Flow**

### Initialization Steps

#### Step 1: Ensure Database Exists

[backend/app/db/init_db.py:73-106]()

The `_ensure_database_exists()` function handles database creation based on the backend:

**SQLite**: Creates parent directory structure for the database file
```python
db_path.parent.mkdir(parents=True, exist_ok=True)
```

**MySQL**: Connects with admin credentials and executes:
```sql
CREATE DATABASE IF NOT EXISTS `{database}`
```

#### Step 2: Create Table Schema

[backend/app/db/init_db.py:25-28]()

```python
async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
```

This creates all tables defined in models that inherit from `Base`.

#### Step 3: Create Default Admin User

[backend/app/db/init_db.py:31-48]()

If no admin user exists, creates one using:
- `settings.admin_default_username`
- `settings.admin_default_email`
- `settings.admin_default_password` (hashed via `hash_password()`)

#### Step 4: Sync System Configuration

[backend/app/db/init_db.py:51-66]()

Synchronizes `SYSTEM_CONFIG_DEFAULTS` from [backend/app/db/system_config_defaults.py]() to the `SystemConfig` table, creating missing entries and updating descriptions.

#### Step 5: Load Default Prompts

[backend/app/db/init_db.py:109-122]()

The `_ensure_default_prompts()` function loads prompt templates from `backend/prompts/*.md` files into the `Prompt` table, using the filename (without extension) as the prompt name.

**Sources:** [backend/app/db/init_db.py:20-123]()

---

## Schema Management Strategy

The Arboris system uses a **direct schema creation** approach rather than migration-based versioning:

### Schema Creation Mechanism

All schema changes are applied through SQLAlchemy's `metadata.create_all()`:

```mermaid
graph LR
    Models["Model Classes (models/)"]
    Base["Base.metadata"]
    Engine["Database Engine"]
    DDL["CREATE TABLE statements"]
    Database[("Database")]
    
    Models -->|"register with"| Base
    Base -->|"generates"| DDL
    DDL -->|"executed via"| Engine
    Engine -->|"applies to"| Database
```

**Diagram: Schema Creation Pipeline**

This approach:
- ✅ Automatically creates missing tables on startup
- ✅ Preserves existing tables and data
- ✅ Simple for single-server deployments
- ⚠️ Does not handle column modifications or deletions
- ⚠️ Requires manual intervention for breaking schema changes

### Default Data Management

Three types of default data are managed:

1. **Admin User**: Created if no admin exists ([backend/app/db/init_db.py:31-48]())
2. **System Configuration**: Synced from code definitions ([backend/app/db/init_db.py:51-66]())
3. **Prompt Templates**: Loaded from markdown files ([backend/app/db/init_db.py:109-122]())

These ensure the system has required data even on fresh installations.

**Sources:** [backend/app/db/init_db.py:25-70]()

---

## Key Design Patterns

### 1. Async-First Architecture

All database operations use async/await patterns:
- `AsyncSession` for transactions
- `create_async_engine()` for connection pooling
- `async with` for proper resource management

### 2. Configuration-Driven Design

Database behavior is controlled via environment variables:
- `SQLALCHEMY_DATABASE_URI`: Connection string
- `ADMIN_DEFAULT_USERNAME`: Initial admin username
- `ADMIN_DEFAULT_EMAIL`: Initial admin email
- `ADMIN_DEFAULT_PASSWORD`: Initial admin password

### 3. Idempotent Initialization

The `init_db()` function can be safely called multiple times:
- Creates database only if missing
- Creates tables only if they don't exist
- Creates admin only if none exists
- Updates configuration descriptions without overwriting values

### 4. Type-Safe ORM

Models use SQLAlchemy 2.0's `Mapped` annotations for compile-time type checking and IDE support.

**Sources:** [backend/app/db/base.py:1-10](), [backend/app/db/init_db.py:1-123]()

---

## Related Documentation

- For detailed model field definitions and relationships, see [Database Models](#4.2.1)
- For async session lifecycle and dependency injection, see [Session Management](#4.2.2)
- For complete initialization workflow and default data loading, see [Database Initialization](#4.2.3)
- For configuration of database URIs and credentials, see [Configuration Guide](#2.2)
- For switching between SQLite and MySQL in production, see [Database Configuration and Migration](#6.3)

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/core/config.py

</details>



## Purpose and Scope

This document describes the external service integrations that enable Arboris' AI-assisted writing features and user management capabilities. The system integrates with four primary external services: LLM APIs for content generation, vector databases for retrieval-augmented generation (RAG), SMTP servers for email notifications, and OAuth providers for authentication. 

For information about how these integrations are configured, see [Configuration Guide](#2.2). For details on the authentication flow, see [Authentication API](#4.3.1). For service layer implementations that use these integrations, see [Backend Components](#4).

---

## Integration Architecture Overview

The following diagram shows how external services connect to the Arboris backend and the configuration classes that manage them:

```mermaid
graph TB
    Settings["Settings class<br/>(core/config.py)"]
    Backend["FastAPI Backend<br/>(app/main.py)"]
    
    LLM["LLM API<br/>(OpenAI-compatible)"]
    VectorDB["LibSQL Vector Database"]
    SMTP["SMTP Server"]
    OAuth["Linux.do OAuth Provider"]
    
    Settings -->|"openai_api_key<br/>openai_base_url<br/>openai_model_name"| Backend
    Settings -->|"vector_db_url<br/>vector_db_auth_token"| Backend
    Settings -->|"smtp_server<br/>smtp_username<br/>smtp_password"| Backend
    Settings -->|"linuxdo_client_id<br/>linuxdo_client_secret"| Backend
    
    Backend -->|"HTTP API Calls"| LLM
    Backend -->|"SQL + libsql-client"| VectorDB
    Backend -->|"SMTP Protocol"| SMTP
    Backend -->|"OAuth 2.0 Flow"| OAuth
```

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50](), [README.md:1-215]()

---

## LLM API Integration

### Overview

Arboris integrates with Large Language Model (LLM) APIs using the OpenAI-compatible interface. This allows the system to work with OpenAI's official API or any compatible provider (e.g., Gemini, Claude via proxy, local models via Ollama).

### Configuration Parameters

The following environment variables control LLM API integration:

| Parameter | Field Name | Required | Default | Description |
|-----------|-----------|----------|---------|-------------|
| `OPENAI_API_KEY` | `openai_api_key` | Yes | None | API authentication key |
| `OPENAI_API_BASE_URL` | `openai_base_url` | No | None | Base URL for API endpoint |
| `OPENAI_MODEL_NAME` | `openai_model_name` | No | `gpt-4o-mini` | Model identifier to use |
| `WRITER_CHAPTER_VERSION_COUNT` | `writer_chapter_versions` | No | 2 | Number of chapter versions to generate |

**Sources:** [backend/app/core/config.py:64-79](), [backend/.env.example:26-30]()

### Integration Flow

```mermaid
sequenceDiagram
    participant Service["Service Layer<br/>(services/*)"]
    participant Config["Settings Instance<br/>(core/config.py)"]
    participant LLM["LLM API<br/>(OpenAI-compatible)"]
    
    Service->>Config: "get_settings().openai_api_key"
    Config-->>Service: "API credentials"
    Service->>Config: "get_settings().openai_base_url"
    Config-->>Service: "API endpoint"
    
    Service->>LLM: "POST /v1/chat/completions<br/>Headers: Authorization: Bearer {key}"
    LLM-->>Service: "Generated content response"
    
    Service->>Service: "Process and store response"
```

**Sources:** [backend/app/core/config.py:64-79]()

### Usage in Codebase

The LLM configuration is accessed through the `Settings` class and typically used by service layers that perform content generation. The system expects an OpenAI-compatible `/v1/chat/completions` endpoint.

**Key Configuration Properties:**

- `settings.openai_api_key`: Retrieved via [backend/app/core/config.py:65]()
- `settings.openai_base_url`: Retrieved via [backend/app/core/config.py:66-71]()
- `settings.openai_model_name`: Retrieved via [backend/app/core/config.py:72]()
- `settings.writer_chapter_versions`: Retrieved via [backend/app/core/config.py:73-79]()

**Sources:** [backend/app/core/config.py:64-79]()

---

## Vector Database Integration

### Overview

The vector database integration uses LibSQL for storing and retrieving embeddings, enabling retrieval-augmented generation (RAG) features. This allows the system to find relevant context from previously written content when generating new chapters.

### Architecture

```mermaid
graph TB
    Service["Service Layer"]
    Settings["Settings<br/>(core/config.py)"]
    EmbedProvider["Embedding Provider"]
    
    OpenAI["OpenAI Embeddings API"]
    Ollama["Ollama Embeddings API"]
    
    VectorDB["LibSQL Vector Database"]
    
    Settings -->|"vector_db_url<br/>vector_db_auth_token"| Service
    Settings -->|"embedding_provider"| Service
    
    Service --> EmbedProvider
    EmbedProvider -.->|"if provider==openai"| OpenAI
    EmbedProvider -.->|"if provider==ollama"| Ollama
    
    OpenAI -->|"embedding vectors"| Service
    Ollama -->|"embedding vectors"| Service
    
    Service -->|"SQL queries with<br/>vector operations"| VectorDB
    VectorDB -->|"similar chunks"| Service
```

**Sources:** [backend/app/core/config.py:80-149](), [backend/.env.example:1-50]()

### Configuration Parameters

#### Vector Database Connection

| Parameter | Field Name | Required | Default | Description |
|-----------|-----------|----------|---------|-------------|
| `VECTOR_DB_URL` | `vector_db_url` | No | None | LibSQL connection URL |
| `VECTOR_DB_AUTH_TOKEN` | `vector_db_auth_token` | No | None | LibSQL authentication token |

#### Embedding Provider Configuration

| Parameter | Field Name | Required | Default | Description |
|-----------|-----------|----------|---------|-------------|
| `EMBEDDING_PROVIDER` | `embedding_provider` | No | `openai` | Provider: `openai` or `ollama` |
| `EMBEDDING_BASE_URL` | `embedding_base_url` | No | None | API endpoint for embeddings |
| `EMBEDDING_API_KEY` | `embedding_api_key` | No | None | API key for embedding provider |
| `EMBEDDING_MODEL` | `embedding_model` | No | `text-embedding-3-large` | Embedding model identifier |
| `EMBEDDING_MODEL_VECTOR_SIZE` | `embedding_model_vector_size` | No | None | Vector dimension (auto-detected if unset) |

#### Ollama-Specific Configuration

| Parameter | Field Name | Default | Description |
|-----------|-----------|---------|-------------|
| `OLLAMA_EMBEDDING_BASE_URL` | `ollama_embedding_base_url` | None | Ollama service URL |
| `OLLAMA_EMBEDDING_MODEL` | `ollama_embedding_model` | `nomic-embed-text:latest` | Ollama model name |

#### RAG Retrieval Parameters

| Parameter | Field Name | Default | Description |
|-----------|-----------|---------|-------------|
| `VECTOR_TOP_K_CHUNKS` | `vector_top_k_chunks` | 5 | Number of content chunks to retrieve |
| `VECTOR_TOP_K_SUMMARIES` | `vector_top_k_summaries` | 3 | Number of chapter summaries to retrieve |
| `VECTOR_CHUNK_SIZE` | `vector_chunk_size` | 480 | Target character count per chunk |
| `VECTOR_CHUNK_OVERLAP` | `vector_chunk_overlap` | 120 | Overlapping characters between chunks |

**Sources:** [backend/app/core/config.py:80-149]()

### Integration Details

The vector database integration is optional and controlled by the `vector_store_enabled` property:

```python
@property
def vector_store_enabled(self) -> bool:
    return bool(self.vector_db_url)
```

This property is defined at [backend/app/core/config.py:250-252]() and allows services to conditionally enable RAG features only when the vector database is configured.

### Embedding Provider Selection

The system supports two embedding providers, selected via the `embedding_provider` field:

- **OpenAI**: Uses OpenAI's embedding models (default)
- **Ollama**: Uses locally-hosted Ollama embedding models

The provider validation is enforced at [backend/app/core/config.py:194-200]().

**Sources:** [backend/app/core/config.py:80-149](), [backend/app/core/config.py:194-200](), [backend/app/core/config.py:250-252]()

---

## SMTP Email Integration

### Overview

SMTP integration enables the system to send verification codes during user registration and other email notifications. This integration is required when `ALLOW_USER_REGISTRATION=true`.

### Configuration Parameters

| Parameter | Field Name | Required | Default | Description |
|-----------|-----------|----------|---------|-------------|
| `SMTP_SERVER` | `smtp_server` | When registration enabled | None | SMTP server hostname |
| `SMTP_PORT` | `smtp_port` | No | 587 | SMTP server port |
| `SMTP_USERNAME` | `smtp_username` | When registration enabled | None | SMTP authentication username |
| `SMTP_PASSWORD` | `smtp_password` | When registration enabled | None | SMTP authentication password |
| `EMAIL_FROM` | `email_from` | No | None | Display name or address for sent emails |

**Sources:** [backend/app/core/config.py:169-174](), [backend/.env.example:32-37]()

### Email Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant AuthRouter["auth.py<br/>(api/routers/auth.py)"]
    participant EmailService["Email Service"]
    participant Settings["Settings<br/>(core/config.py)"]
    participant SMTP["SMTP Server"]
    
    User->>Frontend: "Register with email"
    Frontend->>AuthRouter: "POST /api/auth/users"
    AuthRouter->>EmailService: "send_verification_code(email)"
    
    EmailService->>Settings: "get smtp_server, smtp_username,<br/>smtp_password, smtp_port"
    Settings-->>EmailService: "SMTP credentials"
    
    EmailService->>SMTP: "SMTP connection<br/>AUTH LOGIN"
    SMTP-->>EmailService: "Authentication success"
    
    EmailService->>SMTP: "Send verification code email"
    SMTP-->>EmailService: "250 OK"
    
    EmailService-->>AuthRouter: "Email sent"
    AuthRouter-->>Frontend: "Registration initiated"
    Frontend-->>User: "Check your email"
```

**Sources:** [backend/app/core/config.py:169-174](), [backend/.env.example:32-37]()

### Configuration Access

SMTP configuration is accessed through the `Settings` class properties:

- `settings.smtp_server`: Defined at [backend/app/core/config.py:170]()
- `settings.smtp_port`: Defined at [backend/app/core/config.py:171]()
- `settings.smtp_username`: Defined at [backend/app/core/config.py:172]()
- `settings.smtp_password`: Defined at [backend/app/core/config.py:173]()
- `settings.email_from`: Defined at [backend/app/core/config.py:174]()

**Sources:** [backend/app/core/config.py:169-174]()

---

## OAuth Integration (Linux.do)

### Overview

Arboris supports OAuth 2.0 authentication via Linux.do, a community platform. This integration is optional and controlled by the `ENABLE_LINUXDO_LOGIN` environment variable.

### Configuration Parameters

| Parameter | Field Name | Required | Default | Description |
|-----------|-----------|----------|---------|-------------|
| `ENABLE_LINUXDO_LOGIN` | `enable_linuxdo_login` | No | `false` | Enable OAuth login feature |
| `LINUXDO_CLIENT_ID` | `linuxdo_client_id` | When enabled | None | OAuth client ID |
| `LINUXDO_CLIENT_SECRET` | `linuxdo_client_secret` | When enabled | None | OAuth client secret |
| `LINUXDO_REDIRECT_URI` | `linuxdo_redirect_uri` | When enabled | None | OAuth callback URL |
| `LINUXDO_AUTH_URL` | `linuxdo_auth_url` | No | None | OAuth authorization endpoint |
| `LINUXDO_TOKEN_URL` | `linuxdo_token_url` | No | None | OAuth token exchange endpoint |
| `LINUXDO_USER_INFO_URL` | `linuxdo_user_info_url` | No | None | User info API endpoint |

**Sources:** [backend/app/core/config.py:151-167](), [backend/.env.example:39-49]()

### OAuth 2.0 Flow

```mermaid
sequenceDiagram
    participant User["User Browser"]
    participant Frontend["Frontend"]
    participant Backend["Backend<br/>(api/routers/auth.py)"]
    participant Settings["Settings<br/>(core/config.py)"]
    participant LinuxDO["Linux.do OAuth"]
    participant DB["Database"]
    
    User->>Frontend: "Click 'Login with Linux.do'"
    Frontend->>Backend: "GET /api/auth/linuxdo/authorize"
    Backend->>Settings: "get linuxdo_auth_url,<br/>linuxdo_client_id,<br/>linuxdo_redirect_uri"
    Backend-->>User: "Redirect to Linux.do authorization"
    
    User->>LinuxDO: "Authorize application"
    LinuxDO-->>User: "Redirect to callback with code"
    
    User->>Backend: "GET /api/auth/linuxdo/register?code={code}"
    Backend->>Settings: "get linuxdo_token_url,<br/>linuxdo_client_secret"
    Backend->>LinuxDO: "POST /oauth2/token<br/>(exchange code for token)"
    LinuxDO-->>Backend: "Access token"
    
    Backend->>Settings: "get linuxdo_user_info_url"
    Backend->>LinuxDO: "GET /api/user<br/>Authorization: Bearer {token}"
    LinuxDO-->>Backend: "User profile data"
    
    Backend->>DB: "Find or create user record"
    Backend->>Backend: "Generate JWT token"
    Backend-->>Frontend: "JWT token + user info"
    Frontend-->>User: "Logged in successfully"
```

**Sources:** [backend/app/core/config.py:151-167](), [backend/.env.example:39-49]()

### Configuration Access in Code

OAuth configuration is accessed through `Settings` properties:

- `settings.enable_linuxdo_login`: Control flag at [backend/app/core/config.py:27-31]()
- `settings.linuxdo_client_id`: Defined at [backend/app/core/config.py:152]()
- `settings.linuxdo_client_secret`: Defined at [backend/app/core/config.py:153-155]()
- `settings.linuxdo_redirect_uri`: Defined at [backend/app/core/config.py:156-158]()
- `settings.linuxdo_auth_url`: Defined at [backend/app/core/config.py:159-161]()
- `settings.linuxdo_token_url`: Defined at [backend/app/core/config.py:162-164]()
- `settings.linuxdo_user_info_url`: Defined at [backend/app/core/config.py:165-167]()

**Sources:** [backend/app/core/config.py:151-167](), [backend/app/core/config.py:27-31]()

---

## Configuration Management

### Settings Class Architecture

All external integration configurations are centralized in the `Settings` class, which uses Pydantic for validation and environment variable loading.

```mermaid
classDiagram
    class Settings {
        +str secret_key
        +Optional~str~ openai_api_key
        +Optional~HttpUrl~ openai_base_url
        +str openai_model_name
        +Optional~str~ vector_db_url
        +Optional~str~ vector_db_auth_token
        +str embedding_provider
        +Optional~str~ smtp_server
        +int smtp_port
        +Optional~str~ smtp_username
        +bool enable_linuxdo_login
        +Optional~str~ linuxdo_client_id
        +Optional~str~ linuxdo_client_secret
        +sqlalchemy_database_uri() str
        +vector_store_enabled() bool
        +is_sqlite_backend() bool
    }
    
    class BaseSettings {
        <<pydantic>>
    }
    
    class get_settings {
        <<function>>
        +returns Settings
        +cached with lru_cache
    }
    
    BaseSettings <|-- Settings
    get_settings --> Settings : "creates and caches"
```

**Sources:** [backend/app/core/config.py:10-262]()

### Environment Variable Loading

The `Settings` class uses Pydantic's `BaseSettings` to automatically load configuration from environment variables. The loading order is defined at [backend/app/core/config.py:176-180]():

1. `new-backend/.env`
2. `.env` 
3. `backend/.env`

The configuration is cached using `@lru_cache` at [backend/app/core/config.py:255-258]() to ensure single initialization:

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()
```

### Validation and Normalization

The `Settings` class implements several validators to ensure configuration integrity:

| Validator | Field | Purpose | Location |
|-----------|-------|---------|----------|
| `_normalize_database_url` | `database_url` | Strips whitespace from database URL | [backend/app/core/config.py:182-185]() |
| `_normalize_db_provider` | `db_provider` | Validates database type (mysql/sqlite) | [backend/app/core/config.py:187-193]() |
| `_normalize_embedding_provider` | `embedding_provider` | Validates embedding provider (openai/ollama) | [backend/app/core/config.py:194-200]() |
| `_normalize_logging_level` | `logging_level` | Validates logging level | [backend/app/core/config.py:202-209]() |

**Sources:** [backend/app/core/config.py:182-209]()

### Configuration Defaults

The following table summarizes default values for external integrations:

| Integration | Parameter | Default Value |
|-------------|-----------|---------------|
| LLM | `openai_model_name` | `gpt-4o-mini` |
| LLM | `writer_chapter_versions` | `2` |
| Embedding | `embedding_provider` | `openai` |
| Embedding | `embedding_model` | `text-embedding-3-large` |
| Embedding | `ollama_embedding_model` | `nomic-embed-text:latest` |
| Vector | `vector_top_k_chunks` | `5` |
| Vector | `vector_top_k_summaries` | `3` |
| Vector | `vector_chunk_size` | `480` |
| Vector | `vector_chunk_overlap` | `120` |
| SMTP | `smtp_port` | `587` |
| OAuth | `enable_linuxdo_login` | `false` |

**Sources:** [backend/app/core/config.py:10-262]()

---

## Integration Status Detection

### Runtime Feature Flags

The `Settings` class provides properties for runtime detection of enabled integrations:

```python
@property
def vector_store_enabled(self) -> bool:
    """是否已经配置向量库,用于在业务逻辑中快速判断。"""
    return bool(self.vector_db_url)

@property  
def is_sqlite_backend(self) -> bool:
    """辅助属性:判断当前连接串是否指向 SQLite,用于差异化初始化流程。"""
    return make_url(self.sqlalchemy_database_uri).get_backend_name() == "sqlite"
```

These properties are defined at:
- `vector_store_enabled`: [backend/app/core/config.py:250-252]()
- `is_sqlite_backend`: [backend/app/core/config.py:245-247]()

### Integration Dependency Matrix

| Feature | Required Integrations | Optional Integrations | Configuration Check |
|---------|----------------------|----------------------|---------------------|
| Basic Authentication | None | None | Always available |
| User Registration | SMTP Server | None | Check `allow_registration` |
| OAuth Login | Linux.do OAuth | None | Check `enable_linuxdo_login` |
| Content Generation | LLM API | None | Check `openai_api_key` |
| RAG Features | LLM API, Vector DB | Embedding API | Check `vector_store_enabled` |
| Email Notifications | SMTP Server | None | Check `smtp_server` |

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

## Deployment Considerations

### Docker Compose Integration

When deploying with Docker Compose, external integrations are configured via environment variables passed to containers. The environment file loading is specified at [backend/app/core/config.py:176-180]().

### Security Best Practices

1. **Secrets Management**: All sensitive credentials (`SECRET_KEY`, `OPENAI_API_KEY`, `SMTP_PASSWORD`, `LINUXDO_CLIENT_SECRET`) should be stored securely and never committed to version control.

2. **API Key Isolation**: API keys are stored server-side only and never exposed to the frontend or client applications.

3. **SMTP Security**: Use TLS/SSL-enabled SMTP connections (port 587 with STARTTLS or port 465 with SSL).

4. **OAuth Security**: Ensure `LINUXDO_REDIRECT_URI` matches exactly with the configured callback URL in the OAuth provider settings.

### Example Configuration (.env)

```bash
# LLM Integration
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
OPENAI_API_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL_NAME=gpt-4o-mini

# Vector Database (Optional)
VECTOR_DB_URL=libsql://your-database.turso.io
VECTOR_DB_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9...

# SMTP Integration (Required if registration enabled)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=Arboris Novel Generator

# OAuth Integration (Optional)
ENABLE_LINUXDO_LOGIN=true
LINUXDO_CLIENT_ID=your-client-id
LINUXDO_CLIENT_SECRET=your-client-secret
LINUXDO_REDIRECT_URI=https://your-domain.com/api/auth/linuxdo/register
```

**Sources:** [backend/.env.example:1-50](), [README.md:64-115]()

---

# Page: Backend Components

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

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/security.py

</details>



## Purpose and Scope

This document covers the three fundamental backend modules located in `backend/app/core/` that provide essential cross-cutting functionality for the Arboris application. These modules handle configuration management, security operations, and dependency injection patterns that are used throughout the backend.

The core modules are:
- **Configuration Management** - Centralized environment variable loading and validation
- **Security** - Password hashing and JWT token operations
- **Dependency Injection** - FastAPI dependency patterns for authentication and database access

For API-level authentication flows and endpoints, see [Authentication API](#4.3.1). For database session management details, see [Session Management](#4.2.2).

## Module Architecture

The core modules form the foundation of the backend application. All other components depend on these modules for configuration access, security operations, and dependency injection.

**Core Module Dependencies**

```mermaid
graph TD
    ConfigPy["core/config.py<br/>Settings class"]
    SecurityPy["core/security.py<br/>Password & JWT"]
    DependenciesPy["core/dependencies.py<br/>FastAPI dependencies"]
    
    Routers["api/routers/*<br/>API endpoints"]
    Services["services/*<br/>Business logic"]
    DB["db/session.py<br/>Database"]
    Models["models/*<br/>ORM models"]
    
    ConfigPy --> SecurityPy
    ConfigPy --> DB
    ConfigPy --> Services
    
    SecurityPy --> DependenciesPy
    DB --> DependenciesPy
    
    DependenciesPy --> Routers
    SecurityPy --> Routers
    ConfigPy --> Routers
    
    Routers --> Services
    Services --> Models
    Services --> DB
```

**Sources:** [backend/app/core/config.py](), [backend/app/core/security.py]()

## Configuration Management

The configuration system is implemented in [backend/app/core/config.py:10-261]() through the `Settings` class, which uses Pydantic's `BaseSettings` for environment variable loading and validation.

### Settings Class Structure

The `Settings` class organizes configuration into logical groups:

| Category | Key Fields | Purpose |
|----------|-----------|---------|
| Application | `app_name`, `environment`, `debug`, `allow_registration`, `logging_level` | Basic application behavior |
| Security | `secret_key`, `jwt_algorithm`, `access_token_expire_minutes` | JWT and authentication |
| Database | `database_url`, `db_provider`, `mysql_*` fields | Database connection configuration |
| LLM | `openai_api_key`, `openai_base_url`, `openai_model_name` | AI model integration |
| Embedding | `embedding_provider`, `embedding_model`, `vector_*` fields | Vector database and embeddings |
| OAuth | `linuxdo_*` fields, `enable_linuxdo_login` | Linux.do OAuth integration |
| Email | `smtp_server`, `smtp_port`, `smtp_username`, `smtp_password` | SMTP configuration |
| Admin | `admin_default_username`, `admin_default_password` | Default admin account |

**Sources:** [backend/app/core/config.py:10-175]()

### Configuration Loading Flow

```mermaid
flowchart LR
    EnvFiles[".env files<br/>(.env, backend/.env)"]
    EnvVars["Environment<br/>Variables"]
    SettingsClass["Settings class<br/>__init__()"]
    Validators["Pydantic<br/>validators"]
    SettingsInstance["settings<br/>singleton"]
    GetSettings["get_settings()<br/>@lru_cache"]
    
    EnvFiles --> SettingsClass
    EnvVars --> SettingsClass
    SettingsClass --> Validators
    Validators --> SettingsInstance
    GetSettings --> SettingsInstance
    
    Application["Application<br/>Code"] --> GetSettings
```

**Sources:** [backend/app/core/config.py:176-261]()

### Key Configuration Features

**Environment File Loading**

The `Settings` class automatically loads from multiple `.env` file locations defined in [backend/app/core/config.py:176-180]():

```python
model_config = SettingsConfigDict(
    env_file=("new-backend/.env", ".env", "backend/.env"),
    env_file_encoding="utf-8",
    extra="ignore"
)
```

**Validation with Pydantic Validators**

Several validators normalize and validate configuration values:

- `_normalize_database_url` [backend/app/core/config.py:182-185]() - Strips whitespace from DATABASE_URL
- `_normalize_db_provider` [backend/app/core/config.py:187-193]() - Ensures db_provider is either "mysql" or "sqlite"
- `_normalize_embedding_provider` [backend/app/core/config.py:194-200]() - Restricts embedding provider to "openai" or "ollama"
- `_normalize_logging_level` [backend/app/core/config.py:202-209]() - Validates logging level against standard Python levels

**Computed Properties**

The `Settings` class provides computed properties for derived configuration:

- `sqlalchemy_database_uri` [backend/app/core/config.py:211-242]() - Generates the SQLAlchemy async connection string based on db_provider
- `is_sqlite_backend` [backend/app/core/config.py:244-247]() - Boolean indicating if SQLite is being used
- `vector_store_enabled` [backend/app/core/config.py:249-252]() - Boolean indicating if vector database is configured

**Singleton Pattern**

Configuration is accessed through a singleton pattern using `@lru_cache`:

```python
@lru_cache
def get_settings() -> Settings:
    """使用 LRU 缓存确保配置只初始化一次，减少 IO 与解析开销。"""
    return Settings()

settings = get_settings()
```

This ensures the configuration is loaded only once, reducing I/O overhead. The module-level `settings` variable [backend/app/core/config.py:261]() provides direct access throughout the codebase.

**Sources:** [backend/app/core/config.py:255-261]()

### Database URL Construction

The `sqlalchemy_database_uri` property handles three scenarios:

**Configuration-Based Database URL Construction**

```mermaid
flowchart TD
    Start["sqlalchemy_database_uri<br/>property called"]
    CheckDatabaseUrl{"database_url<br/>configured?"}
    UseDatabaseUrl["Parse and normalize<br/>DATABASE_URL"]
    CheckProvider{"db_provider<br/>== 'sqlite'?"}
    BuildSQLite["Build SQLite URL<br/>sqlite+aiosqlite:///storage/arboris.db"]
    BuildMySQL["Build MySQL URL<br/>mysql+asyncmy://user:pass@host:port/db"]
    Return["Return<br/>connection string"]
    
    Start --> CheckDatabaseUrl
    CheckDatabaseUrl -->|Yes| UseDatabaseUrl
    CheckDatabaseUrl -->|No| CheckProvider
    CheckProvider -->|Yes| BuildSQLite
    CheckProvider -->|No| BuildMySQL
    UseDatabaseUrl --> Return
    BuildSQLite --> Return
    BuildMySQL --> Return
```

**Sources:** [backend/app/core/config.py:211-242]()

1. **Direct DATABASE_URL** [backend/app/core/config.py:214-226]() - If `database_url` is provided, it parses and normalizes it using SQLAlchemy's `make_url()`
2. **SQLite Mode** [backend/app/core/config.py:228-232]() - Constructs path to `storage/arboris.db` relative to project root
3. **MySQL Mode** [backend/app/core/config.py:234-242]() - Builds MySQL connection string with URL-encoded password

## Security Module

The security module [backend/app/core/security.py]() provides cryptographic operations for password management and JWT token handling.

### Password Hashing

Password hashing uses the `passlib` library with bcrypt algorithm, configured in [backend/app/core/security.py:11]():

```python
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

**Password Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `hash_password(password: str)` | [backend/app/core/security.py:14-16]() | Hashes plaintext passwords for storage |
| `verify_password(plain_password: str, hashed_password: str)` | [backend/app/core/security.py:19-21]() | Verifies password against stored hash |

These functions are used by authentication services to securely store and validate user passwords. The system never stores plaintext passwords.

**Sources:** [backend/app/core/security.py:11-21]()

### JWT Token Operations

JWT (JSON Web Token) operations use the `python-jose` library for token creation and validation.

**JWT Token Lifecycle**

```mermaid
sequenceDiagram
    participant Auth as "auth router"
    participant Security as "core/security.py"
    participant Config as "core/config.py"
    
    Note over Auth,Config: Token Creation
    Auth->>Security: create_access_token(user_id)
    Security->>Config: get access_token_expire_minutes
    Config-->>Security: expiration time
    Security->>Security: Build payload (sub, iat, exp)
    Security->>Security: jwt.encode() with secret_key
    Security-->>Auth: JWT token string
    
    Note over Auth,Config: Token Validation
    Auth->>Security: decode_access_token(token)
    Security->>Security: jwt.decode() with secret_key
    alt Valid Token
        Security-->>Auth: Payload dict
    else Invalid/Expired
        Security-->>Auth: HTTPException 401
    end
```

**Sources:** [backend/app/core/security.py:24-58]()

**Token Creation**

The `create_access_token()` function [backend/app/core/security.py:24-41]() generates JWT tokens with:

- **Subject (`sub`)** - User identifier (typically user ID)
- **Issued At (`iat`)** - Token creation timestamp
- **Expiration (`exp`)** - Token expiration time (default from `settings.access_token_expire_minutes`)
- **Extra Claims** - Optional additional data

The token is encoded using the `secret_key` and algorithm from configuration [backend/app/core/config.py:34-35]().

**Token Validation**

The `decode_access_token()` function [backend/app/core/security.py:44-58]() validates and decodes tokens:

1. Decodes the JWT using the configured secret key and algorithm
2. Validates the token signature and expiration
3. Ensures the `sub` claim is present
4. Returns the payload dictionary or raises `HTTPException` with 401 status

**Sources:** [backend/app/core/security.py:24-58](), [backend/app/core/config.py:34-40]()

### Security Configuration Integration

The security module depends on configuration values from `Settings`:

```mermaid
graph LR
    Settings["Settings<br/>(core/config.py)"]
    SecretKey["secret_key"]
    Algorithm["jwt_algorithm"]
    Expiration["access_token_expire_minutes"]
    
    Security["Security Module<br/>(core/security.py)"]
    CreateToken["create_access_token()"]
    DecodeToken["decode_access_token()"]
    
    Settings --> SecretKey
    Settings --> Algorithm
    Settings --> Expiration
    
    SecretKey --> CreateToken
    Algorithm --> CreateToken
    Expiration --> CreateToken
    
    SecretKey --> DecodeToken
    Algorithm --> DecodeToken
```

**Sources:** [backend/app/core/security.py:8](), [backend/app/core/config.py:33-40]()

## Dependency Injection

The third core module provides FastAPI dependency functions for common operations. While the source file `backend/app/core/dependencies.py` is not included in the provided files, it is referenced in the architecture diagrams and is a standard component of the system.

### Common Dependency Patterns

Based on the architecture diagrams and FastAPI best practices, this module typically provides:

**Authentication Dependencies**
- `get_current_user()` - Extracts and validates JWT token from request headers, returns current user
- `get_current_active_user()` - Extends `get_current_user()` to ensure user is active
- `require_admin()` - Validates user has admin privileges

**Database Dependencies**
- `get_db()` - Provides database session for request lifecycle, automatically handles commit/rollback

These dependencies are used throughout the API routers via FastAPI's dependency injection system using the `Depends()` function.

**Sources:** Architecture diagrams (Backend Internal Architecture)

### Dependency Usage Flow

```mermaid
flowchart TD
    Request["HTTP Request<br/>with JWT token"]
    FastAPI["FastAPI<br/>Dependency System"]
    GetDB["get_db()<br/>dependency"]
    GetCurrentUser["get_current_user()<br/>dependency"]
    DecodeToken["decode_access_token()<br/>core/security.py"]
    DBSession["Database<br/>Session"]
    UserModel["User<br/>model"]
    
    Endpoint["API Endpoint<br/>Function"]
    
    Request --> FastAPI
    FastAPI --> GetDB
    FastAPI --> GetCurrentUser
    
    GetDB --> DBSession
    GetCurrentUser --> DecodeToken
    DecodeToken --> UserModel
    
    DBSession --> Endpoint
    UserModel --> Endpoint
    
    Endpoint --> Response["HTTP Response"]
```

**Sources:** Architecture diagrams (Backend Internal Architecture)

## Module Integration

The core modules work together to provide the foundation for the entire backend application.

### Cross-Module Dependencies

```mermaid
graph TD
    Config["core/config.py<br/>Settings"]
    Security["core/security.py<br/>Password & JWT"]
    Dependencies["core/dependencies.py<br/>FastAPI deps"]
    
    AuthRouter["api/routers/auth.py"]
    NovelsRouter["api/routers/novels.py"]
    WriterRouter["api/routers/writer.py"]
    AdminRouter["api/routers/admin.py"]
    
    DBSession["db/session.py<br/>SessionLocal"]
    Services["services/*"]
    
    Config -->|"settings object"| Security
    Config -->|"database_uri"| DBSession
    
    Security -->|"decode_access_token"| Dependencies
    DBSession -->|"get_db"| Dependencies
    
    Dependencies -->|"Depends()"| AuthRouter
    Dependencies -->|"Depends()"| NovelsRouter
    Dependencies -->|"Depends()"| WriterRouter
    Dependencies -->|"Depends()"| AdminRouter
    
    Security -->|"hash_password,<br/>create_access_token"| AuthRouter
    
    AuthRouter --> Services
    NovelsRouter --> Services
    WriterRouter --> Services
    AdminRouter --> Services
    
    Services --> DBSession
```

**Sources:** [backend/app/core/config.py](), [backend/app/core/security.py](), Architecture diagrams

### Initialization Order

The core modules are initialized in a specific order during application startup:

1. **Configuration Loading** - `Settings` object is created and cached via `get_settings()` [backend/app/core/config.py:255-261]()
2. **Security Context** - `pwd_context` is initialized with bcrypt scheme [backend/app/core/security.py:11]()
3. **Database Session** - Database engine and session factory are created using `settings.sqlalchemy_database_uri`
4. **Dependency Functions** - FastAPI dependencies are registered and become available for route handlers

This initialization happens before any API routes are registered, ensuring all core functionality is available when the application starts serving requests.

**Sources:** [backend/app/core/config.py:255-261](), [backend/app/core/security.py:11]()

## Usage Examples

### Accessing Configuration

Throughout the codebase, configuration is accessed via the `settings` singleton:

```python
from app.core.config import settings

# Direct access to configuration values
api_key = settings.openai_api_key
db_uri = settings.sqlalchemy_database_uri
is_debug = settings.debug
```

**Sources:** [backend/app/core/config.py:261]()

### Password Operations

User registration and authentication use the security functions:

```python
from app.core.security import hash_password, verify_password

# During registration
hashed = hash_password(plain_password)
# Store hashed in database

# During login
is_valid = verify_password(input_password, stored_hash)
```

**Sources:** [backend/app/core/security.py:14-21]()

### JWT Token Operations

Authentication endpoints use JWT functions:

```python
from app.core.security import create_access_token, decode_access_token

# After successful login
token = create_access_token(
    subject=str(user.id),
    extra_claims={"role": user.role}
)

# In protected endpoints
payload = decode_access_token(token)
user_id = payload["sub"]
```

**Sources:** [backend/app/core/security.py:24-58]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/core/config.py

</details>



## Purpose and Scope

This document explains the configuration management system in the Arboris backend, focusing on the `Settings` class and environment variable handling. It covers how configuration parameters are loaded, validated, normalized, and accessed throughout the application.

For information about deploying with specific configurations, see [Configuration Guide](#2.2). For database-specific configuration details, see [Database Configuration and Migration](#6.3).

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

## Configuration System Overview

The Arboris backend uses a centralized configuration management approach through the `Settings` class defined in `backend/app/core/config.py`. This class leverages Pydantic's `BaseSettings` to automatically load and validate environment variables from `.env` files or system environment.

**Configuration Loading Flow Diagram**

```mermaid
graph TD
    EnvFiles[".env files<br/>(new-backend/.env, .env, backend/.env)"]
    SystemEnv["System Environment Variables"]
    Settings["Settings class<br/>(pydantic_settings.BaseSettings)"]
    Validators["Pydantic Validators<br/>(_normalize_database_url,<br/>_normalize_db_provider, etc.)"]
    Properties["Computed Properties<br/>(sqlalchemy_database_uri,<br/>is_sqlite_backend,<br/>vector_store_enabled)"]
    LRUCache["@lru_cache decorator<br/>get_settings()"]
    SettingsInstance["settings singleton"]
    Application["FastAPI Application<br/>and Services"]
    
    EnvFiles --> Settings
    SystemEnv --> Settings
    Settings --> Validators
    Validators --> Properties
    Properties --> LRUCache
    LRUCache --> SettingsInstance
    SettingsInstance --> Application
```

**Sources:** [backend/app/core/config.py:1-11](), [backend/app/core/config.py:176-180](), [backend/app/core/config.py:255-261]()

---

## The Settings Class

The `Settings` class is defined in [backend/app/core/config.py:10-253]() and inherits from `pydantic_settings.BaseSettings`. It serves as the single source of truth for all application configuration.

**Settings Class Structure Diagram**

```mermaid
classDiagram
    class BaseSettings {
        <<pydantic_settings>>
    }
    
    class Settings {
        +str app_name
        +str environment
        +bool debug
        +str secret_key
        +str db_provider
        +Optional[str] database_url
        +Optional[str] openai_api_key
        +Optional[HttpUrl] openai_base_url
        +str openai_model_name
        +Optional[str] smtp_server
        +bool allow_registration
        +bool enable_linuxdo_login
        +model_config: SettingsConfigDict
        +_normalize_database_url()
        +_normalize_db_provider()
        +_normalize_embedding_provider()
        +_normalize_logging_level()
        +sqlalchemy_database_uri: str
        +is_sqlite_backend: bool
        +vector_store_enabled: bool
    }
    
    class SettingsConfigDict {
        +env_file: tuple
        +env_file_encoding: str
        +extra: str
    }
    
    BaseSettings <|-- Settings
    Settings --> SettingsConfigDict
```

**Sources:** [backend/app/core/config.py:10-253]()

---

## Configuration Categories

The `Settings` class organizes configuration parameters into logical categories, each documented inline with `Field` descriptors.

### Basic Application Settings

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `app_name` | N/A | `str` | `"AI Novel Generator API"` | FastAPI documentation title |
| `environment` | `ENVIRONMENT` | `str` | `"development"` | Current environment identifier |
| `debug` | `DEBUG` | `bool` | `True` | Debug mode toggle |
| `allow_registration` | `ALLOW_USER_REGISTRATION` | `bool` | `True` | User self-registration toggle |
| `logging_level` | `LOGGING_LEVEL` | `str` | `"INFO"` | Application log level |
| `enable_linuxdo_login` | `ENABLE_LINUXDO_LOGIN` | `bool` | `False` | Linux.do OAuth toggle |

**Sources:** [backend/app/core/config.py:14-31](), [backend/.env.example:1-6](), [backend/.env.example:39-41]()

### Security Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `secret_key` | `SECRET_KEY` | `str` | *Required* | JWT encryption key |
| `jwt_algorithm` | `JWT_ALGORITHM` | `str` | `"HS256"` | JWT algorithm |
| `access_token_expire_minutes` | `ACCESS_TOKEN_EXPIRE_MINUTES` | `int` | `10080` (7 days) | Token expiration time |

**Sources:** [backend/app/core/config.py:33-40](), [backend/.env.example:2](), [backend/.env.example:6]()

### Database Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `database_url` | `DATABASE_URL` | `Optional[str]` | `None` | Complete database connection string (overrides other DB settings) |
| `db_provider` | `DB_PROVIDER` | `str` | `"mysql"` | Database type: `mysql` or `sqlite` |
| `mysql_host` | `MYSQL_HOST` | `str` | `"localhost"` | MySQL hostname |
| `mysql_port` | `MYSQL_PORT` | `int` | `3306` | MySQL port |
| `mysql_user` | `MYSQL_USER` | `str` | `"root"` | MySQL username |
| `mysql_password` | `MYSQL_PASSWORD` | `str` | `""` | MySQL password |
| `mysql_database` | `MYSQL_DATABASE` | `str` | `"arboris"` | MySQL database name |

**Sources:** [backend/app/core/config.py:42-57](), [backend/.env.example:8-19]()

### Admin Initialization Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `admin_default_username` | `ADMIN_DEFAULT_USERNAME` | `str` | `"admin"` | Default admin username |
| `admin_default_password` | `ADMIN_DEFAULT_PASSWORD` | `str` | `"ChangeMe123!"` | Default admin password |
| `admin_default_email` | `ADMIN_DEFAULT_EMAIL` | `Optional[str]` | `None` | Default admin email |

**Sources:** [backend/app/core/config.py:59-62](), [backend/.env.example:21-24]()

### LLM Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `openai_api_key` | `OPENAI_API_KEY` | `Optional[str]` | `None` | Default LLM API key |
| `openai_base_url` | `OPENAI_API_BASE_URL` | `Optional[HttpUrl]` | `None` | LLM API base URL |
| `openai_model_name` | `OPENAI_MODEL_NAME` | `str` | `"gpt-4o-mini"` | Default LLM model name |
| `writer_chapter_versions` | `WRITER_CHAPTER_VERSION_COUNT` | `int` | `2` | Number of chapter versions to generate |
| `embedding_provider` | `EMBEDDING_PROVIDER` | `str` | `"openai"` | Embedding provider: `openai` or `ollama` |
| `embedding_base_url` | `EMBEDDING_BASE_URL` | `Optional[AnyUrl]` | `None` | Embedding model base URL |
| `embedding_api_key` | `EMBEDDING_API_KEY` | `Optional[str]` | `None` | Embedding API key |
| `embedding_model` | `EMBEDDING_MODEL` | `str` | `"text-embedding-3-large"` | Embedding model name |
| `embedding_model_vector_size` | `EMBEDDING_MODEL_VECTOR_SIZE` | `Optional[int]` | `None` | Embedding vector dimensions |
| `ollama_embedding_base_url` | `OLLAMA_EMBEDDING_BASE_URL` | `Optional[AnyUrl]` | `None` | Ollama service address |
| `ollama_embedding_model` | `OLLAMA_EMBEDDING_MODEL` | `str` | `"nomic-embed-text:latest"` | Ollama model name |
| `vector_db_url` | `VECTOR_DB_URL` | `Optional[str]` | `None` | LibSQL vector database URL |
| `vector_db_auth_token` | `VECTOR_DB_AUTH_TOKEN` | `Optional[str]` | `None` | LibSQL auth token |
| `vector_top_k_chunks` | `VECTOR_TOP_K_CHUNKS` | `int` | `5` | Number of plot chunks to retrieve |
| `vector_top_k_summaries` | `VECTOR_TOP_K_SUMMARIES` | `int` | `3` | Number of chapter summaries to retrieve |
| `vector_chunk_size` | `VECTOR_CHUNK_SIZE` | `int` | `480` | Target character count per chunk |
| `vector_chunk_overlap` | `VECTOR_CHUNK_OVERLAP` | `int` | `120` | Character overlap between chunks |

**Sources:** [backend/app/core/config.py:64-149](), [backend/.env.example:26-30]()

### Email Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `smtp_server` | `SMTP_SERVER` | `Optional[str]` | `None` | SMTP server address |
| `smtp_port` | `SMTP_PORT` | `int` | `587` | SMTP port |
| `smtp_username` | `SMTP_USERNAME` | `Optional[str]` | `None` | SMTP username |
| `smtp_password` | `SMTP_PASSWORD` | `Optional[str]` | `None` | SMTP password |
| `email_from` | `EMAIL_FROM` | `Optional[str]` | `None` | Email sender display name |

**Sources:** [backend/app/core/config.py:169-174](), [backend/.env.example:32-37]()

### OAuth Configuration (Linux.do)

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `linuxdo_client_id` | `LINUXDO_CLIENT_ID` | `Optional[str]` | `None` | OAuth client ID |
| `linuxdo_client_secret` | `LINUXDO_CLIENT_SECRET` | `Optional[str]` | `None` | OAuth client secret |
| `linuxdo_redirect_uri` | `LINUXDO_REDIRECT_URI` | `Optional[HttpUrl]` | `None` | OAuth redirect URI |
| `linuxdo_auth_url` | `LINUXDO_AUTH_URL` | `Optional[HttpUrl]` | `None` | OAuth authorization URL |
| `linuxdo_token_url` | `LINUXDO_TOKEN_URL` | `Optional[HttpUrl]` | `None` | OAuth token URL |
| `linuxdo_user_info_url` | `LINUXDO_USER_INFO_URL` | `Optional[HttpUrl]` | `None` | User info endpoint |

**Sources:** [backend/app/core/config.py:151-167](), [backend/.env.example:43-49]()

---

## Environment Variable Loading

The `Settings` class uses `SettingsConfigDict` to define how environment variables are loaded:

```mermaid
graph LR
    File1["new-backend/.env"]
    File2[".env"]
    File3["backend/.env"]
    SystemEnv["System Environment<br/>Variables"]
    SettingsConfigDict["model_config:<br/>SettingsConfigDict"]
    Settings["Settings Instance"]
    
    File1 --> SettingsConfigDict
    File2 --> SettingsConfigDict
    File3 --> SettingsConfigDict
    SystemEnv --> SettingsConfigDict
    SettingsConfigDict --> Settings
```

The configuration defined at [backend/app/core/config.py:176-180]():

```python
model_config = SettingsConfigDict(
    env_file=("new-backend/.env", ".env", "backend/.env"),
    env_file_encoding="utf-8",
    extra="ignore"
)
```

**Loading Priority:**
1. System environment variables (highest priority)
2. `.env` files in order: `new-backend/.env`, `.env`, `backend/.env`
3. Field defaults (lowest priority)

The `extra="ignore"` setting allows environment variables not defined in the `Settings` class to exist without causing validation errors.

**Sources:** [backend/app/core/config.py:176-180]()

---

## Validation and Normalization

The `Settings` class includes several Pydantic validators that normalize and validate configuration values during initialization.

**Validator Flow Diagram**

```mermaid
graph TD
    RawEnv["Raw Environment<br/>Variables"]
    PreValidators["Pre-Validators<br/>(pre=True)"]
    TypeConversion["Pydantic Type<br/>Conversion"]
    PostValidators["Post-Validators<br/>(pre=False)"]
    FinalSettings["Final Settings<br/>Instance"]
    
    RawEnv --> PreValidators
    PreValidators --> TypeConversion
    TypeConversion --> PostValidators
    PostValidators --> FinalSettings
    
    PreValidators -.-> NormalizeDB["_normalize_db_provider"]
    PreValidators -.-> NormalizeEmbed["_normalize_embedding_provider"]
    PreValidators -.-> NormalizeLog["_normalize_logging_level"]
    PostValidators -.-> NormalizeURL["_normalize_database_url"]
```

### Database URL Validator

The `_normalize_database_url` validator at [backend/app/core/config.py:182-185]() strips whitespace from the `DATABASE_URL` environment variable:

```python
@validator("database_url", pre=True, always=True)
def _normalize_database_url(cls, value: Optional[str]) -> Optional[str]:
    """当环境变量中提供 DATABASE_URL 时，原样返回，便于自定义。"""
    return value.strip() if isinstance(value, str) and value.strip() else value
```

### Database Provider Validator

The `_normalize_db_provider` validator at [backend/app/core/config.py:187-193]() ensures `DB_PROVIDER` is lowercase and valid:

```python
@validator("db_provider", pre=True)
def _normalize_db_provider(cls, value: Optional[str]) -> str:
    """统一数据库类型大小写，并限制为受支持的驱动。"""
    candidate = (value or "mysql").strip().lower()
    if candidate not in {"mysql", "sqlite"}:
        raise ValueError("DB_PROVIDER 仅支持 mysql 或 sqlite")
    return candidate
```

**Accepted values:** `"mysql"`, `"sqlite"` (case-insensitive)

### Embedding Provider Validator

The `_normalize_embedding_provider` validator at [backend/app/core/config.py:194-200]() validates the embedding provider:

```python
@validator("embedding_provider", pre=True)
def _normalize_embedding_provider(cls, value: Optional[str]) -> str:
    """限制嵌入模型提供方的取值范围。"""
    candidate = (value or "openai").strip().lower()
    if candidate not in {"openai", "ollama"}:
        raise ValueError("EMBEDDING_PROVIDER 仅支持 openai 或 ollama")
    return candidate
```

**Accepted values:** `"openai"`, `"ollama"` (case-insensitive)

### Logging Level Validator

The `_normalize_logging_level` validator at [backend/app/core/config.py:202-209]() ensures the logging level is uppercase and valid:

```python
@validator("logging_level", pre=True)
def _normalize_logging_level(cls, value: Optional[str]) -> str:
    """规范日志级别配置。"""
    candidate = (value or "INFO").strip().upper()
    valid_levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}
    if candidate not in valid_levels:
        raise ValueError("LOGGING_LEVEL 仅支持 CRITICAL/ERROR/WARNING/INFO/DEBUG/NOTSET")
    return candidate
```

**Accepted values:** `"CRITICAL"`, `"ERROR"`, `"WARNING"`, `"INFO"`, `"DEBUG"`, `"NOTSET"` (case-insensitive)

**Sources:** [backend/app/core/config.py:182-209]()

---

## Configuration Access Patterns

The recommended pattern for accessing configuration throughout the application uses the singleton instance created by the `get_settings()` function.

**Configuration Access Flow**

```mermaid
graph TD
    Module["Application Module<br/>(Router, Service, etc.)"]
    GetSettings["get_settings() function"]
    LRUCache["@lru_cache decorator"]
    SettingsInstance["Cached Settings Instance"]
    Property["Access config properties"]
    
    Module --> GetSettings
    GetSettings --> LRUCache
    LRUCache --> SettingsInstance
    SettingsInstance --> Property
```

### Singleton Pattern with LRU Cache

The `get_settings()` function at [backend/app/core/config.py:255-258]() uses `@lru_cache` to ensure the `Settings` instance is created only once:

```python
@lru_cache
def get_settings() -> Settings:
    """使用 LRU 缓存确保配置只初始化一次，减少 IO 与解析开销。"""
    return Settings()
```

A module-level `settings` variable is provided at [backend/app/core/config.py:261]():

```python
settings = get_settings()
```

### Usage Example

```python
from app.core.config import settings

# Access configuration directly
api_key = settings.openai_api_key
database_uri = settings.sqlalchemy_database_uri
is_debug = settings.debug
```

**Sources:** [backend/app/core/config.py:255-261]()

---

## Computed Properties

The `Settings` class provides several computed properties that derive values from the configured settings.

### sqlalchemy_database_uri Property

The `sqlalchemy_database_uri` property at [backend/app/core/config.py:211-242]() generates a SQLAlchemy-compatible connection string:

**Database URI Generation Logic**

```mermaid
graph TD
    Start["sqlalchemy_database_uri<br/>property"]
    CheckDatabaseURL{"database_url<br/>configured?"}
    NormalizeURL["Parse and normalize<br/>DATABASE_URL"]
    CheckProvider{"db_provider == 'sqlite'?"}
    BuildSQLite["Build SQLite URI:<br/>sqlite+aiosqlite:///storage/arboris.db"]
    BuildMySQL["Build MySQL URI:<br/>mysql+asyncmy://user:password@host:port/database"]
    EncodePassword["URL-encode password<br/>(quote_plus)"]
    Return["Return connection string"]
    
    Start --> CheckDatabaseURL
    CheckDatabaseURL -->|Yes| NormalizeURL
    CheckDatabaseURL -->|No| CheckProvider
    NormalizeURL --> Return
    CheckProvider -->|Yes| BuildSQLite
    CheckProvider -->|No| EncodePassword
    EncodePassword --> BuildMySQL
    BuildSQLite --> Return
    BuildMySQL --> Return
```

**Key behaviors:**
- If `database_url` is set, it is normalized and returned directly
- For SQLite: Uses absolute path `{project_root}/storage/arboris.db`
- For MySQL: Uses `asyncmy` driver and URL-encodes the password to handle special characters

**Sources:** [backend/app/core/config.py:211-242]()

### is_sqlite_backend Property

The `is_sqlite_backend` property at [backend/app/core/config.py:244-247]() determines if the current database is SQLite:

```python
@property
def is_sqlite_backend(self) -> bool:
    """辅助属性：判断当前连接串是否指向 SQLite，用于差异化初始化流程。"""
    return make_url(self.sqlalchemy_database_uri).get_backend_name() == "sqlite"
```

This property is used to conditionally execute SQLite-specific initialization logic.

**Sources:** [backend/app/core/config.py:244-247]()

### vector_store_enabled Property

The `vector_store_enabled` property at [backend/app/core/config.py:249-252]() checks if vector database is configured:

```python
@property
def vector_store_enabled(self) -> bool:
    """是否已经配置向量库，用于在业务逻辑中快速判断。"""
    return bool(self.vector_db_url)
```

This enables conditional feature activation based on vector database availability.

**Sources:** [backend/app/core/config.py:249-252]()

---

## Field Validation Aliases

Several configuration fields support multiple environment variable names using Pydantic's `validation_alias` with `AliasChoices`:

| Field | Primary Variable | Aliases |
|-------|-----------------|---------|
| `openai_base_url` | `OPENAI_API_BASE_URL` | `OPENAI_BASE_URL` |
| `writer_chapter_versions` | `WRITER_CHAPTER_VERSION_COUNT` | `WRITER_CHAPTER_VERSIONS` |
| `embedding_model` | `EMBEDDING_MODEL` | `VECTOR_EMBEDDING_MODEL` |

This provides backward compatibility with different naming conventions.

**Example from [backend/app/core/config.py:66-71]():**

```python
openai_base_url: Optional[HttpUrl] = Field(
    default=None,
    env="OPENAI_API_BASE_URL",
    validation_alias=AliasChoices("OPENAI_API_BASE_URL", "OPENAI_BASE_URL"),
    description="LLM API Base URL",
)
```

**Sources:** [backend/app/core/config.py:66-71](), [backend/app/core/config.py:73-78](), [backend/app/core/config.py:95-100]()

---

## Summary

The configuration management system in Arboris provides:

- **Centralized Configuration:** All settings in a single `Settings` class
- **Environment-based Loading:** Automatic loading from `.env` files and system environment
- **Type Safety:** Pydantic validation ensures type correctness
- **Normalization:** Automatic value normalization for consistency
- **Computed Properties:** Derived values like database URIs
- **Singleton Pattern:** LRU-cached settings instance for performance
- **Backward Compatibility:** Alias support for multiple environment variable names

The system supports multiple deployment scenarios including SQLite and MySQL databases, different LLM providers, optional vector search, and OAuth integration, all configurable through environment variables.

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/dependencies.py
- backend/app/core/security.py

</details>



This document describes the security and authentication mechanisms implemented in the Arboris backend. It covers password hashing, JWT token creation and validation, and the authentication middleware that protects API endpoints. The focus is on the core modules and code constructs that enforce user identity, session management, and access control.

For information about API endpoints related to authentication (such as registration, login, and OAuth flows), see [Authentication API](#4.3.1). For details on dependency injection patterns used for authentication, see [Dependency Injection](#4.1.3).

---

## Purpose and Scope

This page documents:

- How user credentials are securely handled (password hashing and verification)
- How JWT access tokens are created, validated, and decoded
- The authentication middleware and dependencies that enforce user and admin access
- The main code entities and files responsible for these security features

It does **not** cover API endpoint definitions, OAuth provider integration details, or frontend authentication flows.

---

## Security Architecture Overview

The Arboris backend uses a layered security model:

- Passwords are never stored in plaintext; they are hashed using a secure algorithm.
- Authentication is stateless and based on JWT (JSON Web Token) access tokens.
- FastAPI dependency injection is used to enforce authentication and authorization on protected routes.
- Admin-only routes require an additional privilege check.

### Diagram: Security and Authentication Flow in Code

```mermaid
flowchart TD
    subgraph "User Request"
        A["HTTP Request (with JWT Bearer token)"]
    end
    subgraph "FastAPI Dependency Layer"
        B["Depends(get_current_user)"]
        C["Depends(get_current_admin)"]
    end
    subgraph "Token Handling"
        D["decode_access_token(token)"]
        E["UserRepository.get_by_username"]
        F["AuthService.requires_password_reset"]
    end
    subgraph "Password Handling"
        G["hash_password"]
        H["verify_password"]
    end
    subgraph "JWT Management"
        I["create_access_token"]
    end

    A --> B
    B --> D
    D --> E
    E --> F
    B --> C
    G -.-> I
    H -.-> D
```

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Password Hashing and Verification

Passwords are never stored or transmitted in plaintext. The backend uses the `passlib` library with the `bcrypt` algorithm for password hashing and verification.

| Function Name      | Purpose                                      | File/Line                                 |
|--------------------|----------------------------------------------|-------------------------------------------|
| `hash_password`    | Hashes a plaintext password                  | [backend/app/core/security.py:14-17]()    |
| `verify_password`  | Verifies a plaintext password against a hash | [backend/app/core/security.py:19-22]()    |

### Diagram: Password Hashing and Verification

```mermaid
flowchart TD
    A["User submits password"]
    B["hash_password(password)"]
    C["Store hashed_password in DB"]
    D["verify_password(plain_password, hashed_password)"]
    E["Authentication Success/Failure"]

    A --> B --> C
    A --> D --> E
```

**Sources:**  
- [backend/app/core/security.py:14-22]()

---

## JWT Access Token Management

JWTs are used for stateless authentication. The backend issues JWTs upon successful login, and validates them on each protected request.

| Function Name         | Purpose                                               | File/Line                                 |
|-----------------------|-------------------------------------------------------|-------------------------------------------|
| `create_access_token` | Creates a JWT with subject, expiry, and extra claims  | [backend/app/core/security.py:24-42]()    |
| `decode_access_token` | Decodes and validates a JWT, raises on failure        | [backend/app/core/security.py:44-59]()    |

### Diagram: JWT Token Lifecycle

```mermaid
sequenceDiagram
    participant "AuthService"
    participant "create_access_token"
    participant "User"
    participant "decode_access_token"
    participant "get_current_user"

    "AuthService"->>"create_access_token": Generate JWT (on login)
    "create_access_token"->>"User": Return JWT
    "User"->>"get_current_user": Send JWT in Authorization header
    "get_current_user"->>"decode_access_token": Validate and decode JWT
    "decode_access_token"->>"get_current_user": Return payload or raise error
```

**Sources:**  
- [backend/app/core/security.py:24-59]()
- [backend/app/core/dependencies.py:14-27]()

---

## Authentication Middleware and Dependencies

Authentication and authorization are enforced using FastAPI dependencies:

- `oauth2_scheme` extracts the Bearer token from the request.
- `get_current_user` decodes the token, loads the user from the database, and attaches user info to the request context.
- `get_current_admin` checks if the user has admin privileges.

| Dependency Function    | Purpose                                         | File/Line                                 |
|------------------------|-------------------------------------------------|-------------------------------------------|
| `oauth2_scheme`        | Extracts Bearer token from request              | [backend/app/core/dependencies.py:11]()   |
| `get_current_user`     | Validates JWT, loads user, checks status        | [backend/app/core/dependencies.py:14-27]()|
| `get_current_admin`    | Ensures user is admin                           | [backend/app/core/dependencies.py:30-33]()|

### Diagram: Dependency Injection for Authentication

```mermaid
flowchart TD
    A["Depends(oauth2_scheme)"]
    B["get_current_user"]
    C["decode_access_token"]
    D["UserRepository.get_by_username"]
    E["AuthService.requires_password_reset"]
    F["get_current_admin"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
```

**Sources:**  
- [backend/app/core/dependencies.py:11-34]()
- [backend/app/core/security.py:44-59]()

---

## Key Code Entities and Their Roles

| Code Entity / Symbol                | Role                                                                 |
|-------------------------------------|----------------------------------------------------------------------|
| `hash_password` / `verify_password` | Password hashing and verification                                    |
| `create_access_token`               | JWT creation                                                         |
| `decode_access_token`               | JWT decoding and validation                                          |
| `oauth2_scheme`                     | FastAPI OAuth2 Bearer token extractor                                |
| `get_current_user`                  | Dependency: validates token, loads user, attaches to request context |
| `get_current_admin`                 | Dependency: checks for admin privilege                               |

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Summary Table: Security-Related Functions

| Function / Symbol         | Description                                  | Used In                                 |
|---------------------------|----------------------------------------------|-----------------------------------------|
| `hash_password`           | Hashes user passwords                        | User registration, password change      |
| `verify_password`         | Verifies password during login               | Login                                   |
| `create_access_token`     | Issues JWT tokens                            | Login, token refresh                    |
| `decode_access_token`     | Validates and decodes JWT tokens             | All protected endpoints                 |
| `get_current_user`        | Loads and validates current user             | API route dependencies                  |
| `get_current_admin`       | Checks for admin privileges                  | Admin-only API route dependencies       |

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Security System in Context

The security and authentication system is a core part of the Arboris backend, providing the foundation for user identity, access control, and session management. It is tightly integrated with the API routers and service layer, and is essential for protecting sensitive operations and data.

For further details on how these dependencies are injected into API routes, see [Dependency Injection](#4.1.3). For API-level documentation, see [Authentication API](#4.3.1).

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

# Page: Dependency Injection

# Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/dependencies.py
- backend/app/db/session.py

</details>



## Purpose and Scope

This document explains FastAPI's dependency injection patterns used throughout the Arboris backend for authentication and database session management. It covers the core dependency functions defined in the `core` and `db` modules that provide reusable components for API endpoints.

For details on the security mechanisms (password hashing, JWT tokens) used within these dependencies, see [Security and Authentication](#4.1.2). For information on API endpoint implementation that uses these dependencies, see [API Routers](#4.3).

## Overview

FastAPI's dependency injection system uses the `Depends()` function to declare reusable components that can be injected into endpoint handlers. Arboris uses this pattern primarily for:

1. **Database Session Management** - Providing scoped database sessions to endpoints
2. **Authentication** - Extracting and validating user credentials from requests
3. **Authorization** - Enforcing role-based access control

Dependencies can be composed, where one dependency relies on another, creating a dependency chain that FastAPI resolves automatically.

**Sources:** [backend/app/core/dependencies.py:1-34]()

## Database Session Dependency

### `get_session` Function

The `get_session` function is an async generator that provides a scoped `AsyncSession` instance to API endpoints. It ensures proper session lifecycle management using context managers.

```mermaid
flowchart TD
    Endpoint["API Endpoint Handler"]
    GetSession["get_session()"]
    AsyncSessionLocal["AsyncSessionLocal"]
    Engine["engine (SQLAlchemy)"]
    Database[("Database\n(SQLite/MySQL)")]
    
    Endpoint -->|"Depends(get_session)"| GetSession
    GetSession -->|"creates session via"| AsyncSessionLocal
    AsyncSessionLocal -->|"bound to"| Engine
    Engine -->|"connects to"| Database
    GetSession -.->|"yields session"| Endpoint
    GetSession -.->|"cleanup on exit"| AsyncSessionLocal
```

**Dependency Generator Pattern**

The function uses the async generator pattern with `yield` [backend/app/db/session.py:27-30]():

| Component | Description |
|-----------|-------------|
| **Entry Point** | `async def get_session() -> AsyncGenerator[AsyncSession, None]` |
| **Context Manager** | `async with AsyncSessionLocal() as session:` |
| **Yield** | Provides session to endpoint handler |
| **Cleanup** | Automatic session cleanup when context exits |

The session factory `AsyncSessionLocal` is configured with `expire_on_commit=False` [backend/app/db/session.py:24]() to allow returning model objects from endpoints without triggering lazy loading errors.

**Engine Configuration**

The database engine is configured differently based on the database backend [backend/app/db/session.py:9-20]():

```mermaid
graph LR
    Settings["settings.is_sqlite_backend"]
    SQLiteConfig["SQLite Config\nNullPool\ncheck_same_thread=False"]
    MySQLConfig["MySQL Config\npool_pre_ping=True\npool_recycle=3600"]
    Engine["create_async_engine"]
    
    Settings -->|"True"| SQLiteConfig
    Settings -->|"False"| MySQLConfig
    SQLiteConfig --> Engine
    MySQLConfig --> Engine
```

**Sources:** [backend/app/db/session.py:1-31]()

## Authentication Dependencies

### OAuth2 Password Bearer Scheme

The `oauth2_scheme` object implements the OAuth2 password bearer flow for token extraction [backend/app/core/dependencies.py:11]():

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
```

This configures FastAPI to:
- Look for the `Authorization: Bearer <token>` header in requests
- Direct unauthenticated requests to `/api/auth/token` for documentation purposes
- Raise `401 Unauthorized` if the header is missing

**Sources:** [backend/app/core/dependencies.py:1-11]()

### Current User Dependency

The `get_current_user` function extracts and validates user identity from JWT tokens [backend/app/core/dependencies.py:14-27]():

```mermaid
sequenceDiagram
    participant Endpoint
    participant get_current_user
    participant oauth2_scheme
    participant decode_access_token
    participant UserRepository
    participant AuthService
    participant Database
    
    Endpoint->>get_current_user: Depends()
    get_current_user->>oauth2_scheme: extract token
    oauth2_scheme-->>get_current_user: JWT token string
    get_current_user->>decode_access_token: validate token
    decode_access_token-->>get_current_user: payload {"sub": username}
    get_current_user->>UserRepository: get_by_username(username)
    UserRepository->>Database: SELECT query
    Database-->>UserRepository: User model
    UserRepository-->>get_current_user: user or None
    alt user not found
        get_current_user-->>Endpoint: HTTPException 401
    else user found
        get_current_user->>AuthService: requires_password_reset(user)
        AuthService-->>get_current_user: bool
        get_current_user->>get_current_user: create UserInDB schema
        get_current_user-->>Endpoint: UserInDB
    end
```

**Dependency Chain**

The function composes multiple dependencies [backend/app/core/dependencies.py:14-16]():

| Parameter | Type | Dependency | Purpose |
|-----------|------|------------|---------|
| `token` | `str` | `Depends(oauth2_scheme)` | JWT token from Authorization header |
| `session` | `AsyncSession` | `Depends(get_session)` | Database session for user lookup |

**Execution Flow**

1. **Token Decoding** - Calls `decode_access_token` from security module to extract username [backend/app/core/dependencies.py:18-19]()
2. **User Lookup** - Creates `UserRepository` and queries database [backend/app/core/dependencies.py:20-21]()
3. **Validation** - Raises `HTTP_401_UNAUTHORIZED` if user not found [backend/app/core/dependencies.py:22-23]()
4. **Password Reset Check** - Uses `AuthService` to check if password reset required [backend/app/core/dependencies.py:24-26]()
5. **Schema Return** - Returns validated `UserInDB` schema with all user data [backend/app/core/dependencies.py:25-27]()

**Sources:** [backend/app/core/dependencies.py:14-27](), [backend/app/core/security.py:5](), [backend/app/repositories/user_repository.py]()

### Admin Authorization Dependency

The `get_current_admin` function implements role-based access control for administrative endpoints [backend/app/core/dependencies.py:30-33]():

```mermaid
flowchart LR
    Endpoint["Admin API Endpoint"]
    GetAdmin["get_current_admin"]
    GetUser["get_current_user"]
    CheckRole{"is_admin == True?"}
    ReturnUser["Return UserInDB"]
    Raise403["HTTPException\nHTTP_403_FORBIDDEN"]
    
    Endpoint -->|"Depends(get_current_admin)"| GetAdmin
    GetAdmin -->|"Depends(get_current_user)"| GetUser
    GetUser -->|"UserInDB"| GetAdmin
    GetAdmin --> CheckRole
    CheckRole -->|"Yes"| ReturnUser
    CheckRole -->|"No"| Raise403
    ReturnUser --> Endpoint
```

**Function Signature**

```python
async def get_current_admin(
    current_user: UserInDB = Depends(get_current_user)
) -> UserInDB
```

This dependency:
- **Composes** with `get_current_user`, so authentication is automatically verified first
- **Checks** the `is_admin` flag on the user model [backend/app/core/dependencies.py:31]()
- **Raises** `HTTP_403_FORBIDDEN` if user lacks admin privileges [backend/app/core/dependencies.py:32]()
- **Returns** the same `UserInDB` object if authorized [backend/app/core/dependencies.py:33]()

**Sources:** [backend/app/core/dependencies.py:30-33]()

## Dependency Composition and Chains

FastAPI resolves dependency chains automatically. The following diagram maps how dependencies compose in Arboris:

```mermaid
graph TD
    EndpointPublic["Public Endpoint"]
    EndpointAuth["Authenticated Endpoint"]
    EndpointAdmin["Admin Endpoint"]
    
    GetSession["get_session()"]
    OAuth2["oauth2_scheme"]
    GetUser["get_current_user()"]
    GetAdmin["get_current_admin()"]
    
    DecodeToken["decode_access_token()"]
    UserRepo["UserRepository"]
    AuthService["AuthService"]
    
    AsyncSessionLocal["AsyncSessionLocal"]
    Engine["engine"]
    
    EndpointPublic -->|"Depends()"| GetSession
    EndpointAuth -->|"Depends()"| GetUser
    EndpointAdmin -->|"Depends()"| GetAdmin
    
    GetSession --> AsyncSessionLocal
    AsyncSessionLocal --> Engine
    
    GetUser -->|"Depends()"| OAuth2
    GetUser -->|"Depends()"| GetSession
    GetUser --> DecodeToken
    GetUser --> UserRepo
    GetUser --> AuthService
    
    GetAdmin -->|"Depends()"| GetUser
    
    UserRepo --> GetSession
    AuthService --> GetSession
```

### Dependency Resolution Order

When an endpoint uses `Depends(get_current_admin)`, FastAPI executes:

1. `oauth2_scheme` - Extracts token from header
2. `get_session` - Creates database session (shared across all dependencies)
3. `decode_access_token` - Validates JWT token signature and expiration
4. `UserRepository` - Instantiates with session from step 2
5. `get_current_user` - Queries database, builds `UserInDB` schema
6. `get_current_admin` - Validates admin role

**Session Sharing**

FastAPI's dependency cache ensures `get_session` is called only once per request, even when multiple dependencies require it [backend/app/core/dependencies.py:16](), [backend/app/core/dependencies.py:24](). This prevents multiple database connections and ensures transaction consistency.

**Sources:** [backend/app/core/dependencies.py:1-34](), [backend/app/db/session.py:27-30]()

## Usage Patterns in API Routers

Dependencies are injected into router endpoint functions using the `Depends()` function in parameter annotations. Here are common patterns:

### Database-Only Endpoints

Endpoints that need database access but no authentication:

```python
@router.get("/public-data")
async def get_public_data(
    session: AsyncSession = Depends(get_session)
):
    # session available for queries
```

### Authenticated Endpoints

Endpoints requiring user authentication:

```python
@router.get("/user-profile")
async def get_profile(
    current_user: UserInDB = Depends(get_current_user)
):
    # current_user.username, current_user.id available
    # session automatically managed within get_current_user
```

### Admin Endpoints

Endpoints restricted to administrators:

```python
@router.delete("/admin/delete-user/{user_id}")
async def delete_user(
    user_id: int,
    current_admin: UserInDB = Depends(get_current_admin),
    session: AsyncSession = Depends(get_session)
):
    # current_admin.is_admin verified
    # explicit session for business logic
```

### Code Entity Mapping

The following table maps dependency functions to their usage locations:

| Dependency Function | Defined In | Used In Router Modules |
|---------------------|------------|------------------------|
| `get_session` | [backend/app/db/session.py:27-30]() | All routers requiring database access |
| `oauth2_scheme` | [backend/app/core/dependencies.py:11]() | Internal to `get_current_user` |
| `get_current_user` | [backend/app/core/dependencies.py:14-27]() | `auth.py`, `novels.py`, `writer.py`, `llm_config.py`, `updates.py` |
| `get_current_admin` | [backend/app/core/dependencies.py:30-33]() | `admin.py` router exclusively |

**Sources:** [backend/app/core/dependencies.py:1-34](), [backend/app/db/session.py:27-30]()

## Error Handling

Dependencies raise specific HTTP exceptions that FastAPI automatically converts to HTTP responses:

| Exception | Status Code | Raised By | Condition |
|-----------|-------------|-----------|-----------|
| `HTTPException` | 401 Unauthorized | `oauth2_scheme` | Missing or malformed Authorization header |
| `HTTPException` | 401 Unauthorized | `decode_access_token` | Invalid JWT signature or expired token |
| `HTTPException` | 401 Unauthorized | `get_current_user` | User not found or disabled [backend/app/core/dependencies.py:23]() |
| `HTTPException` | 403 Forbidden | `get_current_admin` | User lacks admin privileges [backend/app/core/dependencies.py:32]() |

These exceptions propagate to the FastAPI exception handler, which returns appropriate JSON error responses to clients.

**Sources:** [backend/app/core/dependencies.py:22-23](), [backend/app/core/dependencies.py:31-32]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/__init__.py
- backend/app/db/base.py
- backend/app/db/session.py

</details>



## Purpose and Scope

This document describes the database abstraction layer in Arboris, which provides the foundation for all data persistence operations. It covers the SQLAlchemy-based ORM setup, asynchronous engine configuration, session management patterns, and how the system supports both SQLite and MySQL backends.

For specific details about individual ORM models and table schemas, see [Database Models](#4.2.1). For the database initialization and default data loading process, see [Database Initialization](#4.2.3). For broader database design and schema documentation, see [Database Design](#3.3).

## Overview

The database layer in Arboris is built on SQLAlchemy's asynchronous ORM capabilities. It provides a thin but robust abstraction that handles database connectivity, session management, and platform-specific optimizations for both development (SQLite) and production (MySQL) environments.

**Key Components:**
- Base declarative class for ORM models
- Asynchronous database engine with backend-specific optimizations
- Session factory for creating scoped database sessions
- Dependency injection integration for FastAPI routes

Sources: [backend/app/db/base.py:1-10](), [backend/app/db/session.py:1-31]()

## Database Layer Architecture

The following diagram shows how the database layer components interact with each other and the broader application:

```mermaid
graph TD
    Settings["settings (core.config.Settings)"]
    Engine["engine (AsyncEngine)"]
    AsyncSessionLocal["AsyncSessionLocal (async_sessionmaker)"]
    GetSession["get_session() (AsyncGenerator)"]
    Base["Base (DeclarativeBase)"]
    Models["ORM Models (User, Novel, etc.)"]
    APIRouters["API Routers"]
    
    Settings -->|"sqlalchemy_database_uri"| Engine
    Settings -->|"is_sqlite_backend"| Engine
    Settings -->|"debug"| Engine
    Engine --> AsyncSessionLocal
    AsyncSessionLocal --> GetSession
    GetSession -->|"yields AsyncSession"| APIRouters
    Base --> Models
    Engine -->|"binds"| Models
```

**Database Layer Component Flow**

Sources: [backend/app/db/session.py:6-31](), [backend/app/db/base.py:4-9]()

## Base Declarative Class

The `Base` class serves as the foundation for all ORM models in Arboris. It extends SQLAlchemy's `DeclarativeBase` and implements automatic table name generation.

### Implementation

The `Base` class is defined in [backend/app/db/base.py:4-9]():

| Feature | Description |
|---------|-------------|
| Base Class | `DeclarativeBase` from SQLAlchemy |
| Automatic Table Naming | Converts class names to lowercase for table names |
| Inheritance Pattern | All ORM models inherit from this class |

**Table Name Generation:**
- Class name `User` → table name `user`
- Class name `NovelProject` → table name `novelproject`

The automatic naming is implemented using SQLAlchemy's `@declared_attr.directive` decorator, which processes the class name at model definition time [backend/app/db/base.py:7-9]().

Sources: [backend/app/db/base.py:1-10]()

## Engine Configuration

The database engine is configured with backend-specific optimizations to ensure stable operation in both SQLite (development) and MySQL (production) environments.

### Backend Detection and Configuration

```mermaid
flowchart TD
    Start["Engine Configuration Start"]
    CheckBackend{"settings.is_sqlite_backend"}
    SQLiteConfig["SQLite Configuration:\n- poolclass=NullPool\n- check_same_thread=False\n- pool_pre_ping=False"]
    MySQLConfig["MySQL Configuration:\n- pool_pre_ping=True\n- pool_recycle=3600"]
    CreateEngine["create_async_engine(settings.sqlalchemy_database_uri)"]
    
    Start --> CheckBackend
    CheckBackend -->|"True"| SQLiteConfig
    CheckBackend -->|"False"| MySQLConfig
    SQLiteConfig --> CreateEngine
    MySQLConfig --> CreateEngine
```

**Engine Configuration Decision Flow**

### Configuration Parameters

| Parameter | SQLite Value | MySQL Value | Purpose |
|-----------|--------------|-------------|---------|
| `echo` | `settings.debug` | `settings.debug` | SQL query logging for debugging |
| `poolclass` | `NullPool` | Default | SQLite disables pooling to avoid conflicts |
| `connect_args` | `{"check_same_thread": False}` | Not set | Allows SQLite multi-threaded access |
| `pool_pre_ping` | `False` | `True` | MySQL connection health checking |
| `pool_recycle` | Not set | `3600` | MySQL connection recycling (1 hour) |

The engine is created at [backend/app/db/session.py:21]() using the connection string from configuration settings.

Sources: [backend/app/db/session.py:8-21]()

## Session Factory and Lifecycle

The database layer uses SQLAlchemy's asynchronous session factory pattern to create database sessions on demand.

### AsyncSessionLocal Factory

The `AsyncSessionLocal` factory is configured at [backend/app/db/session.py:24]():

```mermaid
graph LR
    Engine["engine (AsyncEngine)"]
    Factory["AsyncSessionLocal (async_sessionmaker)"]
    Session1["AsyncSession Instance 1"]
    Session2["AsyncSession Instance 2"]
    SessionN["AsyncSession Instance N"]
    
    Engine -->|"bind=engine"| Factory
    Factory -->|"expire_on_commit=False"| Session1
    Factory -->|"expire_on_commit=False"| Session2
    Factory -->|"expire_on_commit=False"| SessionN
```

**AsyncSessionLocal Factory Pattern**

**Key Configuration:**
- `bind=engine` - Ties sessions to the configured engine
- `expire_on_commit=False` - Allows model objects to be returned from functions without becoming detached

Sources: [backend/app/db/session.py:23-24]()

## Dependency Injection Pattern

The `get_session()` function provides FastAPI dependency injection for database sessions, ensuring proper session lifecycle management across API requests.

### get_session Implementation

The function is defined at [backend/app/db/session.py:27-30]():

```mermaid
sequenceDiagram
    participant Router as "API Router Endpoint"
    participant GetSession as "get_session()"
    participant Factory as "AsyncSessionLocal"
    participant Session as "AsyncSession"
    
    Router->>GetSession: "Request session (via Depends)"
    GetSession->>Factory: "Create session"
    Factory->>Session: "Instantiate AsyncSession"
    Session-->>GetSession: "Session object"
    GetSession-->>Router: "Yield session"
    Note over Router: "Execute route logic"
    GetSession->>Session: "Close session (async with)"
    Session-->>GetSession: "Cleanup complete"
```

**Database Session Lifecycle in API Request**

### Usage Pattern

API routers inject database sessions using FastAPI's dependency system:

```python
# Typical usage in routers
async def some_endpoint(session: AsyncSession = Depends(get_session)):
    # session is automatically provided and cleaned up
    pass
```

The `get_session()` function:
1. Creates a new session from `AsyncSessionLocal` factory
2. Yields the session to the caller (API endpoint)
3. Automatically closes the session when the request completes (via `async with`)

This pattern ensures:
- Each request gets an isolated database session
- Sessions are properly closed even if exceptions occur
- No manual session management required in route handlers

Sources: [backend/app/db/session.py:27-31]()

## Backend-Specific Optimizations

The database layer implements specific optimizations for each supported database backend to ensure optimal performance and stability.

### SQLite Optimizations

**Configuration at [backend/app/db/session.py:11-16]():**

| Optimization | Purpose |
|--------------|---------|
| `poolclass=NullPool` | Disables connection pooling to prevent SQLite locking issues in concurrent environments |
| `check_same_thread=False` | Allows SQLite database to be accessed from multiple asyncio coroutines |
| `pool_pre_ping=False` | Skips connection health checks (not needed for file-based database) |

**Rationale:** SQLite is a file-based database that doesn't handle concurrent connections well. The `NullPool` ensures each operation gets a fresh connection, avoiding thread-safety conflicts in the async environment.

### MySQL Optimizations

**Configuration at [backend/app/db/session.py:18-19]():**

| Optimization | Purpose |
|--------------|---------|
| `pool_pre_ping=True` | Tests connection health before using it, preventing stale connection errors |
| `pool_recycle=3600` | Recycles connections every hour to avoid server-side timeouts |

**Rationale:** MySQL is a network-based database server that maintains persistent connections. These settings ensure connection stability in production deployments with long-running processes.

Sources: [backend/app/db/session.py:8-19]()

## Database Layer Entry Point

The database package exposes its components through the `__init__.py` module, though currently it serves as a namespace marker rather than re-exporting specific symbols.

```mermaid
graph LR
    DBPackage["db/ package"]
    BaseModule["db/base.py"]
    SessionModule["db/session.py"]
    InitModule["db/__init__.py"]
    
    DBPackage --> BaseModule
    DBPackage --> SessionModule
    DBPackage --> InitModule
    
    BaseModule -->|"exports"| Base["Base class"]
    SessionModule -->|"exports"| Engine["engine"]
    SessionModule -->|"exports"| AsyncSessionLocal["AsyncSessionLocal"]
    SessionModule -->|"exports"| GetSession["get_session()"]
```

**Database Package Structure**

Components are typically imported directly from their respective modules:
- `from app.db.base import Base`
- `from app.db.session import get_session, engine`

Sources: [backend/app/db/__init__.py:1](), [backend/app/db/base.py:1-10](), [backend/app/db/session.py:1-31]()

## Integration with Application Configuration

The database layer tightly integrates with the application's configuration system to determine database backend and connection parameters.

### Configuration Dependencies

```mermaid
graph TD
    EnvVars["Environment Variables"]
    Settings["Settings (core.config.Settings)"]
    SessionModule["db/session.py"]
    Engine["AsyncEngine"]
    
    EnvVars -->|"DATABASE_URL, etc."| Settings
    Settings -->|"sqlalchemy_database_uri"| SessionModule
    Settings -->|"is_sqlite_backend"| SessionModule
    Settings -->|"debug"| SessionModule
    SessionModule --> Engine
```

**Configuration Flow to Database Layer**

### Key Configuration Properties

| Setting Property | Usage | Location |
|------------------|-------|----------|
| `sqlalchemy_database_uri` | Database connection string | [backend/app/db/session.py:21]() |
| `is_sqlite_backend` | Backend detection for optimization | [backend/app/db/session.py:10]() |
| `debug` | SQL query echo logging | [backend/app/db/session.py:9]() |

The configuration is imported at [backend/app/db/session.py:6]() and accessed via the `settings` singleton.

Sources: [backend/app/db/session.py:6-21]()

## Summary

The database layer provides a clean abstraction for data persistence in Arboris with the following characteristics:

**Design Principles:**
- Asynchronous operations throughout for non-blocking I/O
- Backend-agnostic session management with platform-specific optimizations
- Automatic resource cleanup via dependency injection
- Minimal boilerplate for route handlers

**Components:**
- `Base` class for ORM model inheritance with automatic table naming
- `engine` configured with backend-specific connection pooling strategies
- `AsyncSessionLocal` factory for creating database sessions
- `get_session()` dependency for FastAPI route integration

**Supported Backends:**
- SQLite with `NullPool` for development and single-instance deployments
- MySQL with connection pooling for production environments

This foundation enables all higher-level database operations including model definitions, queries, and transactions throughout the application.

Sources: [backend/app/db/base.py:1-10](), [backend/app/db/session.py:1-31]()

---

# Page: Database Models

# Database Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/base.py
- backend/app/models/admin_setting.py

</details>



## Purpose and Scope

This document details the SQLAlchemy ORM models that define the database schema for the Arboris application. These models serve as the primary data structures for all persistent storage, representing entities such as users, novels, chapters, and system configurations. Each model class maps to a database table and defines the structure, constraints, and relationships for that table.

For information about database session management and connection pooling, see [Session Management](#4.2.2). For details on database initialization and schema creation, see [Database Initialization](#4.2.3).

---

## Overview

The Arboris backend uses SQLAlchemy 2.0+ with the declarative mapping style to define database models. All models inherit from a common `Base` class that provides automatic table naming and SQLAlchemy's declarative base functionality. Models are organized in the `backend/app/models/` directory, with each model typically defined in its own Python module.

**Sources:** [backend/app/db/base.py:1-10]()

---

## Base Class Architecture

### The `Base` Declarative Class

All database models inherit from the `Base` class defined in `backend/app/db/base.py`. This class extends SQLAlchemy's `DeclarativeBase` and provides automatic table name generation based on the class name.

```mermaid
classDiagram
    class DeclarativeBase {
        <<SQLAlchemy>>
    }
    class Base {
        +__tablename__() str
    }
    class AdminSetting {
        +key: str
        +value: str
    }
    class User {
        <<model>>
    }
    class Novel {
        <<model>>
    }
    class Chapter {
        <<model>>
    }
    
    DeclarativeBase <|-- Base
    Base <|-- AdminSetting
    Base <|-- User
    Base <|-- Novel
    Base <|-- Chapter
```

**Diagram: Model Inheritance Hierarchy**

The `Base` class implements a `__tablename__` class attribute using SQLAlchemy's `declared_attr.directive` decorator. This automatically converts the class name to lowercase to generate the corresponding database table name. For example, a class named `AdminSetting` will map to a table named `adminsetting`.

Key implementation details:
- Located at [backend/app/db/base.py:4-9]()
- Uses `@declared_attr.directive` for dynamic table name generation
- Converts class names to lowercase for table names
- Provides a single inheritance point for all models

**Sources:** [backend/app/db/base.py:1-10]()

---

## Model Organization

Models are organized in the `backend/app/models/` directory with the following structure:

```mermaid
graph TD
    ModelsDir["backend/app/models/"]
    AdminSetting["admin_setting.py"]
    User["user.py"]
    Novel["novel.py"]
    Chapter["chapter.py"]
    Others["...other models"]
    
    ModelsDir --> AdminSetting
    ModelsDir --> User
    ModelsDir --> Novel
    ModelsDir --> Chapter
    ModelsDir --> Others
    
    AdminSetting --> AdminSettingClass["AdminSetting class"]
    User --> UserClass["User class"]
    Novel --> NovelClass["Novel class"]
    Chapter --> ChapterClass["Chapter class"]
```

**Diagram: Model File Organization**

Each model module typically contains:
- A single model class definition
- Column definitions using SQLAlchemy's `Mapped` type hints
- Relationship definitions (if applicable)
- Table-specific constraints and indexes

**Sources:** [backend/app/models/admin_setting.py:1-14]()

---

## Model Definition Patterns

### Column Definitions

Models use SQLAlchemy 2.0's type annotation style with `Mapped` and `mapped_column`:

| Pattern Element | Purpose | Example |
|----------------|---------|---------|
| `Mapped[type]` | Type hint for the column | `Mapped[str]`, `Mapped[int]` |
| `mapped_column()` | Column definition with constraints | `mapped_column(String(64), primary_key=True)` |
| Column types | SQLAlchemy types | `String`, `Text`, `Integer`, `DateTime` |
| Constraints | Database constraints | `primary_key`, `nullable`, `unique` |

### The `AdminSetting` Model

The `AdminSetting` model demonstrates a simple key-value store pattern used for system configuration:

```mermaid
erDiagram
    admin_settings {
        string key PK "Primary key, max 64 chars"
        text value "Configuration value, not null"
    }
```

**Diagram: AdminSetting Table Schema**

Key characteristics:
- **Table name:** `admin_settings` (explicitly set via `__tablename__` attribute at [backend/app/models/admin_setting.py:10]())
- **Primary key:** `key` field, constrained to 64 characters [backend/app/models/admin_setting.py:12]()
- **Value storage:** `Text` type for flexible content storage [backend/app/models/admin_setting.py:13]()
- **Purpose:** Simple key-value configuration storage for backend settings

Column definitions:
- `key`: `String(64)` type, serves as primary key for direct lookup
- `value`: `Text` type with `nullable=False`, stores configuration data as text

**Sources:** [backend/app/models/admin_setting.py:1-14]()

---

## Model Implementation Pattern

### Standard Model Structure

A typical model in Arboris follows this pattern:

```mermaid
flowchart TD
    Import["Import SQLAlchemy types<br/>(String, Text, Integer, etc.)"]
    ImportBase["Import Base from db.base"]
    DefineClass["Define model class<br/>inheriting from Base"]
    SetTableName["Set __tablename__<br/>(if overriding default)"]
    DefineColumns["Define columns using<br/>Mapped[] and mapped_column()"]
    DefineRelations["Define relationships<br/>(if applicable)"]
    
    Import --> ImportBase
    ImportBase --> DefineClass
    DefineClass --> SetTableName
    SetTableName --> DefineColumns
    DefineColumns --> DefineRelations
```

**Diagram: Model Definition Workflow**

### Code Mapping: AdminSetting Implementation

The `AdminSetting` model implementation maps to this pattern:

| Pattern Step | Code Location | Implementation |
|--------------|--------------|----------------|
| Import types | [backend/app/models/admin_setting.py:1-2]() | `from sqlalchemy import String, Text`<br/>`from sqlalchemy.orm import Mapped, mapped_column` |
| Import Base | [backend/app/models/admin_setting.py:4]() | `from ..db.base import Base` |
| Define class | [backend/app/models/admin_setting.py:7]() | `class AdminSetting(Base):` |
| Set table name | [backend/app/models/admin_setting.py:10]() | `__tablename__ = "admin_settings"` |
| Define columns | [backend/app/models/admin_setting.py:12-13]() | `key: Mapped[str] = mapped_column(...)`<br/>`value: Mapped[str] = mapped_column(...)` |

**Sources:** [backend/app/models/admin_setting.py:1-14](), [backend/app/db/base.py:1-10]()

---

## Common Model Patterns

### Primary Key Strategies

Based on the models in the codebase, Arboris uses different primary key strategies:

| Strategy | Use Case | Example |
|----------|----------|---------|
| String PK | Natural keys for configuration | `AdminSetting.key` |
| Integer PK | Auto-incrementing for entities | User IDs, Novel IDs (inferred) |
| Composite PK | Many-to-many relationships | Junction tables (inferred) |

### Nullable vs. Non-Nullable Fields

The `nullable` parameter on `mapped_column()` controls whether a column can contain NULL values:

- `nullable=False`: Required field, must have a value (e.g., `AdminSetting.value`)
- `nullable=True` (default): Optional field, can be NULL
- Primary keys are implicitly non-nullable

**Sources:** [backend/app/models/admin_setting.py:12-13]()

---

## Table Name Convention

### Automatic Table Naming

The `Base` class provides automatic table name generation:

```mermaid
flowchart LR
    ClassName["Class Name<br/>(PascalCase)"]
    Method["__tablename__ method"]
    TableName["Table Name<br/>(lowercase)"]
    
    ClassName -->|"cls.__name__"| Method
    Method -->|"lowercase()"| TableName
    
    Example1["AdminSetting"] -.->|becomes| Table1["adminsetting"]
    Example2["UserProfile"] -.->|becomes| Table2["userprofile"]
```

**Diagram: Automatic Table Name Generation**

### Manual Table Name Override

Models can override the automatic naming by explicitly setting `__tablename__`:

- `AdminSetting` explicitly sets `__tablename__ = "admin_settings"` [backend/app/models/admin_setting.py:10]()
- This allows for custom naming conventions (e.g., using underscores: `admin_settings` instead of `adminsetting`)

**Sources:** [backend/app/db/base.py:7-9](), [backend/app/models/admin_setting.py:10]()

---

## Type Safety and Modern SQLAlchemy Features

### Mapped Type Annotations

Arboris uses SQLAlchemy 2.0's type annotation system for improved type safety:

```mermaid
graph LR
    PythonType["Python Type Hint"]
    Mapped["Mapped[] wrapper"]
    Column["mapped_column()"]
    DBType["Database Column Type"]
    
    PythonType -->|"wrapped by"| Mapped
    Mapped -->|"combined with"| Column
    Column -->|"translates to"| DBType
    
    Example["Mapped[str]"] -.-> MappedCol["mapped_column(String(64))"]
    MappedCol -.-> SQL["VARCHAR(64)"]
```

**Diagram: Type Mapping from Python to Database**

Benefits of this approach:
- Type checkers (mypy, pyright) can validate model usage
- IDE autocomplete works correctly for model attributes
- Runtime type information available for SQLAlchemy
- Clear separation between Python type and database type

**Sources:** [backend/app/models/admin_setting.py:12-13]()

---

## Model Import and Usage

### Import Pattern

Models are imported from their individual modules and used in services and API routers:

```mermaid
flowchart TD
    ModelModule["backend/app/models/<br/>admin_setting.py"]
    ServiceLayer["Service Classes"]
    APIRouters["API Router Endpoints"]
    DBSession["Database Session"]
    
    ModelModule -->|"from models.admin_setting<br/>import AdminSetting"| ServiceLayer
    ModelModule -->|"import for type hints"| APIRouters
    ServiceLayer -->|"Query using model"| DBSession
    DBSession -->|"Returns model instances"| ServiceLayer
```

**Diagram: Model Usage Flow**

The models are typically imported in:
- Service classes for business logic
- API router modules for type hints and response schemas
- Database initialization scripts
- Background task modules

**Sources:** [backend/app/models/admin_setting.py:4]()

---

## Summary

The database models in Arboris provide a type-safe, maintainable abstraction over the relational database schema. Key characteristics include:

| Aspect | Implementation |
|--------|----------------|
| **Base class** | `Base` from `backend/app/db/base.py` |
| **SQLAlchemy version** | 2.0+ with modern type annotations |
| **Type system** | `Mapped[]` with `mapped_column()` |
| **Table naming** | Automatic lowercase conversion, overridable |
| **Organization** | One model per file in `backend/app/models/` |
| **Pattern** | Declarative mapping with class-based definitions |

All models inherit from `Base`, use SQLAlchemy 2.0 type annotations for type safety, and follow consistent patterns for column definitions and table naming. The `AdminSetting` model exemplifies the simple, clean approach used throughout the codebase for defining database structures.

**Sources:** [backend/app/db/base.py:1-10](), [backend/app/models/admin_setting.py:1-14]()

---

# Page: Session Management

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

# Page: Database Initialization

# Database Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/init_db.py
- backend/app/db/system_config_defaults.py

</details>



This document describes the database initialization process in Arboris, including schema creation, default data loading, and the mechanisms that ensure the system is ready for operation on first launch. It covers the logic, code entities, and configuration involved in setting up the database layer.

For details on database models and table structures, see [Database Models](#4.2.1).  
For information about session management and connection pooling, see [Session Management](#4.2.2).  
For database backend configuration and migration, see [Database Configuration and Migration](#6.3).

---

## Purpose and Scope

This page explains:

- How Arboris initializes its database schema and tables.
- How default data (such as the admin user, system configuration, and prompts) is loaded.
- The code entities and files responsible for these tasks.
- How the initialization process adapts to different database backends (SQLite, MySQL).

---

## Overview of the Initialization Process

The database initialization is performed by the asynchronous function `init_db()` in `backend/app/db/init_db.py`. This function is responsible for:

1. Ensuring the physical database exists (creating it if necessary).
2. Creating all tables as defined by the ORM models.
3. Ensuring at least one admin user exists.
4. Synchronizing default system configuration values.
5. Loading default prompt templates from the `prompts/` directory.

### High-Level Initialization Flow

```mermaid
flowchart TD
    "init_db()"["init_db() (backend/app/db/init_db.py)"]
    "EnsureDB"["Ensure DB Exists (_ensure_database_exists)"]
    "CreateTables"["Create Tables (Base.metadata.create_all)"]
    "EnsureAdmin"["Ensure Admin User"]
    "SyncConfig"["Sync SystemConfig Defaults"]
    "LoadPrompts"["Load Default Prompts"]

    "init_db()" --> "EnsureDB"
    "init_db()" --> "CreateTables"
    "init_db()" --> "EnsureAdmin"
    "init_db()" --> "SyncConfig"
    "init_db()" --> "LoadPrompts"
```
Sources: [backend/app/db/init_db.py:20-71]()

---

## Code Entities and Their Roles

| Code Entity / File                | Role                                                                                 |
|-----------------------------------|--------------------------------------------------------------------------------------|
| `init_db()`                       | Main entry point for database initialization.                                        |
| `_ensure_database_exists()`       | Ensures the physical database exists (creates DB file or schema as needed).          |
| `Base.metadata.create_all`        | Creates all tables as defined by ORM models.                                         |
| `User` (model)                    | Represents user accounts, including admin.                                           |
| `SystemConfig` (model)            | Stores system-wide configuration key-value pairs.                                    |
| `Prompt` (model)                  | Stores prompt templates for LLM interactions.                                        |
| `SYSTEM_CONFIG_DEFAULTS`          | List of default system configuration entries.                                        |
| `_ensure_default_prompts()`       | Loads prompt templates from the `prompts/` directory into the database.              |
| `AsyncSessionLocal`, `engine`     | Provide async DB session and engine for operations.                                  |

Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

## Detailed Steps in Initialization

### 1. Ensuring Database Existence

- For SQLite: Ensures the parent directory for the database file exists.
- For MySQL: Connects to the server and issues a `CREATE DATABASE IF NOT EXISTS` statement.

This is handled by `_ensure_database_exists()`.

#### Diagram: Database Existence Check

```mermaid
flowchart TD
    "init_db()"["init_db()"]
    "ensure_database_exists"["_ensure_database_exists()"]
    "settings.sqlalchemy_database_uri"["settings.sqlalchemy_database_uri"]
    "SQLitePath"["Path Handling (SQLite)"]
    "MySQLCreate"["CREATE DATABASE (MySQL)"]

    "init_db()" --> "ensure_database_exists"
    "ensure_database_exists" --> "settings.sqlalchemy_database_uri"
    "ensure_database_exists" --> "SQLitePath"
    "ensure_database_exists" --> "MySQLCreate"
```
Sources: [backend/app/db/init_db.py:73-107]()

---

### 2. Creating Tables

- Uses `Base.metadata.create_all` within an async context to create all tables defined by ORM models.

Sources: [backend/app/db/init_db.py:26-28]()

---

### 3. Ensuring Default Admin User

- Checks if any user with `is_admin=True` exists.
- If not, creates a default admin user using credentials from `settings`.
- Handles possible race conditions (e.g., concurrent startups) with error handling.

Sources: [backend/app/db/init_db.py:31-49]()

---

### 4. Synchronizing System Configuration Defaults

- Iterates over `SYSTEM_CONFIG_DEFAULTS` (from `system_config_defaults.py`).
- For each entry:
  - Retrieves the value from `settings`.
  - If not present in the DB, inserts it.
  - If present, updates the description if needed.

#### Table: Example SystemConfig Defaults

| Key                        | Value Source (settings attribute) | Description                                 |
|----------------------------|-----------------------------------|---------------------------------------------|
| `llm.api_key`              | `openai_api_key`                  | Default LLM API Key                         |
| `smtp.server`              | `smtp_server`                     | SMTP server address                         |
| `auth.allow_registration`  | `allow_registration`              | Whether user self-registration is allowed   |
| ...                        | ...                               | ...                                         |

Sources: [backend/app/db/init_db.py:50-67](), [backend/app/db/system_config_defaults.py:24-110]()

---

### 5. Loading Default Prompts

- Scans the `prompts/` directory for `.md` files.
- For each file not already present in the `Prompt` table, loads its content as a new prompt entry.

Sources: [backend/app/db/init_db.py:109-123]()

---

## Bridging System Concepts to Code Entities

### Diagram: System Initialization to Code Mapping

```mermaid
flowchart TD
    "ArborisDBInit"["Database Initialization (System Concept)"]
    "init_db_py"["init_db.py"]
    "init_db_func"["init_db()"]
    "ensure_db_func"["_ensure_database_exists()"]
    "BaseMeta"["Base.metadata.create_all"]
    "UserModel"["User (models.User)"]
    "SystemConfigModel"["SystemConfig (models.SystemConfig)"]
    "PromptModel"["Prompt (models.Prompt)"]
    "SystemConfigDefaults"["SYSTEM_CONFIG_DEFAULTS"]

    "ArborisDBInit" --> "init_db_py"
    "init_db_py" --> "init_db_func"
    "init_db_func" --> "ensure_db_func"
    "init_db_func" --> "BaseMeta"
    "init_db_func" --> "UserModel"
    "init_db_func" --> "SystemConfigModel"
    "init_db_func" --> "PromptModel"
    "init_db_func" --> "SystemConfigDefaults"
```
Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

### Diagram: Data Flow for Default Data Loading

```mermaid
flowchart TD
    "settings"["settings (core.config.Settings)"]
    "SYSTEM_CONFIG_DEFAULTS"["SYSTEM_CONFIG_DEFAULTS"]
    "init_db()"["init_db()"]
    "SystemConfig"["SystemConfig (models.SystemConfig)"]
    "prompts_dir"["prompts/ directory"]
    "Prompt"["Prompt (models.Prompt)"]

    "settings" --> "SYSTEM_CONFIG_DEFAULTS"
    "SYSTEM_CONFIG_DEFAULTS" --> "init_db()"
    "init_db()" --> "SystemConfig"
    "prompts_dir" --> "init_db()"
    "init_db()" --> "Prompt"
```
Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

## Error Handling and Idempotency

- The initialization process is designed to be idempotent: running it multiple times will not create duplicate data.
- Admin user creation is wrapped in a try/except to handle race conditions (e.g., concurrent startups).
- System configuration and prompts are only inserted if not already present.

Sources: [backend/app/db/init_db.py:44-48](), [backend/app/db/init_db.py:55-66](), [backend/app/db/init_db.py:119-122]()

---

## Summary

- Database initialization in Arboris is managed by `init_db()` in `backend/app/db/init_db.py`.
- The process ensures the database exists, tables are created, a default admin user is present, system configuration is loaded, and prompt templates are imported.
- The process is robust to repeated runs and supports both SQLite and MySQL backends.

---

**Sources:**  
[backend/app/db/init_db.py]()  
[backend/app/db/system_config_defaults.py]()

---

# Page: API Routers

# API Routers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/__init__.py
- backend/app/main.py

</details>



This document describes the organization, structure, and purpose of the API routers in the Arboris backend. It covers how REST API endpoints are grouped, how routers are registered with the FastAPI application, and how this modular routing system supports maintainability and extensibility.

**Scope:**  
- This page documents the API router system, including router registration, endpoint grouping, and the relationship between routers and the overall backend architecture.
- For details on individual endpoint specifications (such as authentication, novel management, or admin APIs), see their dedicated pages:  
  - Authentication API: [4.3.1]  
  - Novel Management API: [4.3.2]  
  - Writer API: [4.3.3]  
  - Admin API: [4.3.4]  
  - LLM Configuration API: [4.3.5]  
  - Updates API: [4.3.6]
- For backend architecture and service layer details, see [Backend Architecture](#3.2).

---

## Purpose of API Routers

API routers in Arboris modularize the REST API by grouping related endpoints into separate modules. This enables:
- Logical separation of concerns (e.g., authentication, novel management, admin).
- Easier maintenance and extensibility.
- Clear mapping between business domains and code structure.

Routers are registered with the main FastAPI application and are responsible for exposing all public API endpoints.

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/main.py:14,93]()

---

## Router Registration and Structure

The main API router (`api_router`) is defined in `backend/app/api/routers/__init__.py`. It aggregates sub-routers from different modules, each responsible for a specific domain.

### Router Registration Table

| Router Module         | Code Symbol         | Purpose/Endpoints Covered                |
|---------------------- |--------------------|------------------------------------------|
| `auth.py`             | `auth.router`      | User authentication, registration, OAuth |
| `novels.py`           | `novels.router`    | Novel CRUD, concept, blueprint           |
| `writer.py`           | `writer.router`    | Chapter generation, outline, evaluation  |
| `admin.py`            | `admin.router`     | Admin operations, user/system mgmt       |
| `updates.py`          | `updates.router`   | System update logs, announcements        |
| `llm_config.py`       | `llm_config.router`| LLM configuration endpoints              |

All these routers are included in the main `api_router`, which is then registered with the FastAPI app in `main.py`.

**Sources:**  
- [backend/app/api/routers/__init__.py:3,7-12]()
- [backend/app/main.py:14,93]()

---

## Code Entity Mapping Diagram

**Diagram: "API Router Aggregation and Registration"**

```mermaid
graph TD
    subgraph "backend/app/api/routers/__init__.py"
        APIRouter["api_router: APIRouter"]
        AuthRouter["auth.router"]
        NovelsRouter["novels.router"]
        WriterRouter["writer.router"]
        AdminRouter["admin.router"]
        UpdatesRouter["updates.router"]
        LLMConfigRouter["llm_config.router"]
    end
    subgraph "backend/app/main.py"
        FastAPIApp["app: FastAPI"]
    end

    APIRouter --> AuthRouter
    APIRouter --> NovelsRouter
    APIRouter --> WriterRouter
    APIRouter --> AdminRouter
    APIRouter --> UpdatesRouter
    APIRouter --> LLMConfigRouter
    FastAPIApp --> APIRouter
```

**Sources:**  
- [backend/app/api/routers/__init__.py:5-12]()
- [backend/app/main.py:14,93]()

---

## Natural Language to Code Mapping

**Diagram: "API Domain to Router Module Mapping"**

```mermaid
flowchart TD
    "Authentication API"["Authentication API"] --> "auth.router"["auth.router (auth.py)"]
    "Novel Management API"["Novel Management API"] --> "novels.router"["novels.router (novels.py)"]
    "Writer API"["Writer API"] --> "writer.router"["writer.router (writer.py)"]
    "Admin API"["Admin API"] --> "admin.router"["admin.router (admin.py)"]
    "Updates API"["Updates API"] --> "updates.router"["updates.router (updates.py)"]
    "LLM Config API"["LLM Config API"] --> "llm_config.router"["llm_config.router (llm_config.py)"]
```

**Sources:**  
- [backend/app/api/routers/__init__.py:3,7-12]()

---

## Router Inclusion in FastAPI Application

The main FastAPI application is created in `main.py`. The `api_router` is included using `app.include_router(api_router)`, making all endpoints from the sub-routers available under the main API path.

**Key Steps:**
1. Import `api_router` from `api/routers`.
2. Register `api_router` with the FastAPI app.
3. All sub-routers become active and accessible.

**Relevant Code Entities:**
- `app = FastAPI(...)`
- `app.include_router(api_router)`

**Sources:**  
- [backend/app/main.py:14,77-94]()

---

## Router System in Backend Architecture

The router system is a central part of the backend architecture, as shown in the following diagram.

**Diagram: "Router System in Backend Architecture"**

```mermaid
graph TD
    MainApp["main.py (FastAPI app)"]
    APIRouter["api_router (APIRouter)"]
    Auth["auth.router"]
    Novels["novels.router"]
    Writer["writer.router"]
    Admin["admin.router"]
    Updates["updates.router"]
    LLMConfig["llm_config.router"]

    MainApp --> APIRouter
    APIRouter --> Auth
    APIRouter --> Novels
    APIRouter --> Writer
    APIRouter --> Admin
    APIRouter --> Updates
    APIRouter --> LLMConfig
```

**Sources:**  
- [backend/app/api/routers/__init__.py:5-12]()
- [backend/app/main.py:14,93]()

---

## Summary

- API routers in Arboris modularize the backend API by grouping endpoints by domain.
- The main `api_router` aggregates all sub-routers and is registered with the FastAPI app.
- This structure supports maintainability, extensibility, and clear separation of concerns.
- For detailed documentation of each API domain, refer to their respective pages ([4.3.1]–[4.3.6]).

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/main.py:14,77-94]()

---

# Page: Authentication API

# Authentication API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/auth.py
- backend/app/core/dependencies.py
- backend/app/core/security.py

</details>



This document describes the Authentication API of the Arboris backend, focusing on the REST endpoints, request/response schemas, and the supporting code entities that implement user registration, login, token management, and OAuth integration. It covers the API router, service layer, and security mechanisms involved in authentication.

For details on password hashing, JWT token creation/validation, and authentication middleware, see [Security and Authentication](#4.1.2).  
For information about dependency injection and how authentication is enforced on endpoints, see [Dependency Injection](#4.1.3).

---

## Purpose and Scope

This page documents:

- The `/api/auth` API endpoints for user authentication and registration.
- Email-based verification code flow.
- OAuth login via Linux.do.
- JWT-based session management.
- The main code entities and their relationships.

It does **not** cover user authorization logic, admin APIs, or the underlying database models. For those, see [Admin API](#4.3.4) and [Database Models](#4.2.1).

---

## High-Level Authentication Flow

The following diagram shows the main actors and code entities involved in the authentication process, from the frontend to the backend, and how they map to code constructs.

### Diagram: "Authentication Flow and Code Entities"

```mermaid
sequenceDiagram
    participant "User"
    participant "Frontend"
    participant "APIRouter:/api/auth [auth.py]"
    participant "AuthService [auth_service.py]"
    participant "AsyncSession [db/session.py]"
    participant "UserRepository [repositories/user_repository.py]"
    participant "Email (SMTP)"
    participant "LinuxdoOAuth"
    participant "JWT (core/security.py)"

    "User"->>"Frontend": "Register/Login"
    "Frontend"->>"APIRouter:/api/auth": "POST /users, /token, /send-code"
    "APIRouter:/api/auth"->>"AuthService": "register_user(), authenticate_user(), send_verification_code()"
    "AuthService"->>"AsyncSession": "DB access"
    "AuthService"->>"UserRepository": "get_by_username(), create()"
    "AuthService"->>"Email (SMTP)": "send_verification_code()"
    "APIRouter:/api/auth"->>"JWT (core/security.py)": "create_access_token(), decode_access_token()"
    "Frontend"->>"APIRouter:/api/auth": "GET /linuxdo/login, /linuxdo/register"
    "APIRouter:/api/auth"->>"LinuxdoOAuth": "OAuth flow"
    "LinuxdoOAuth"->>"APIRouter:/api/auth": "OAuth callback"
    "APIRouter:/api/auth"->>"JWT (core/security.py)": "Issue JWT"
    "APIRouter:/api/auth"->>"Frontend": "Return JWT"
```
Sources:  
- [backend/app/api/routers/auth.py:1-107]()
- [backend/app/core/security.py:1-59]()
- [backend/app/core/dependencies.py:1-34]()

---

## API Endpoints

The authentication API is implemented in `backend/app/api/routers/auth.py` as a FastAPI `APIRouter` with the prefix `/api/auth`. The following table summarizes the main endpoints:

| Endpoint                       | Method | Purpose                                 | Request Body / Params         | Response Model      |
|---------------------------------|--------|-----------------------------------------|------------------------------|---------------------|
| `/api/auth/send-code`           | POST   | Send email verification code            | `email` (query param)        | 204 No Content      |
| `/api/auth/options`             | GET    | Get authentication options              | None                         | `AuthOptions`       |
| `/api/auth/users`               | POST   | Register new user                       | `UserRegistration`           | `User`              |
| `/api/auth/token`               | POST   | Login and obtain JWT token              | `OAuth2PasswordRequestForm`  | `Token`             |
| `/api/auth/users/me`            | GET    | Get current authenticated user info     | JWT in Authorization header  | `User`              |
| `/api/auth/linuxdo/login`       | GET    | Start Linux.do OAuth login              | None                         | Redirect            |
| `/api/auth/linuxdo/register`    | GET    | Linux.do OAuth callback (register/login)| `code` (query param)         | HTML (redirects)    |

Sources:  
- [backend/app/api/routers/auth.py:19-107]()

---

## Endpoint Details

### 1. Send Verification Code

- **Route:** `POST /api/auth/send-code`
- **Purpose:** Sends a verification code to the specified email address for registration or password reset.
- **Handler:** `send_verification_code(email: str, service: AuthService)`
- **Implementation:** Delegates to `AuthService.send_verification_code(email)`.

Sources:  
- [backend/app/api/routers/auth.py:26-30]()

---

### 2. Get Authentication Options

- **Route:** `GET /api/auth/options`
- **Purpose:** Returns authentication feature flags (e.g., whether registration or OAuth is enabled).
- **Handler:** `read_auth_options(service: AuthService)`
- **Response Model:** `AuthOptions`

Sources:  
- [backend/app/api/routers/auth.py:32-37]()

---

### 3. Register User

- **Route:** `POST /api/auth/users`
- **Purpose:** Registers a new user with email, username, and password.
- **Handler:** `register_user(payload: UserRegistration, service: AuthService)`
- **Response Model:** `User`

Sources:  
- [backend/app/api/routers/auth.py:39-44]()

---

### 4. Login (Obtain JWT Token)

- **Route:** `POST /api/auth/token`
- **Purpose:** Authenticates a user and returns a JWT access token.
- **Handler:** `login(form_data: OAuth2PasswordRequestForm, service: AuthService)`
- **Response Model:** `Token`
- **Notes:** Also indicates if the user must change their password.

Sources:  
- [backend/app/api/routers/auth.py:46-53]()

---

### 5. Get Current User

- **Route:** `GET /api/auth/users/me`
- **Purpose:** Returns the current authenticated user's information.
- **Handler:** `read_current_user(current_user: UserInDB)`
- **Dependency:** Uses `get_current_user` to extract user from JWT.

Sources:  
- [backend/app/api/routers/auth.py:55-59]()
- [backend/app/core/dependencies.py:14-28]()

---

### 6. Linux.do OAuth Login

- **Route:** `GET /api/auth/linuxdo/login`
- **Purpose:** Initiates OAuth login with Linux.do.
- **Handler:** `login_with_linuxdo(service: AuthService)`
- **Behavior:** Redirects to Linux.do authorization URL.

Sources:  
- [backend/app/api/routers/auth.py:61-81]()

---

### 7. Linux.do OAuth Callback

- **Route:** `GET /api/auth/linuxdo/register`
- **Purpose:** Handles the OAuth callback from Linux.do, registers/logs in the user, and issues a JWT.
- **Handler:** `register_with_linuxdo(code: str, service: AuthService)`
- **Behavior:** Returns an HTML page with a script that stores the JWT in localStorage and redirects to `/`.

Sources:  
- [backend/app/api/routers/auth.py:83-107]()

---

## JWT Token Management

JWT tokens are used for stateless session management. The following functions in `core/security.py` are responsible for token creation and validation:

- `create_access_token(subject: str, expires_delta: Optional[timedelta], extra_claims: Optional[Dict]) -> str`
- `decode_access_token(token: str) -> Dict[str, Any>`

These functions use the secret key and algorithm defined in the application settings.

### Diagram: "JWT Token Lifecycle in Code Entities"

```mermaid
flowchart TD
    "login [auth.py]" -->|"calls"| "AuthService.create_access_token()"
    "AuthService.create_access_token()" -->|"calls"| "create_access_token() [core/security.py]"
    "create_access_token() [core/security.py]" -->|"returns"| "JWT string"
    "JWT string" -->|"sent to"| "Frontend"
    "Frontend" -->|"sends JWT in Authorization header"| "Protected API Endpoints"
    "Protected API Endpoints" -->|"Depends(get_current_user)"| "get_current_user() [core/dependencies.py]"
    "get_current_user() [core/dependencies.py]" -->|"calls"| "decode_access_token() [core/security.py]"
    "decode_access_token() [core/security.py]" -->|"returns"| "payload (user info)"
```
Sources:  
- [backend/app/api/routers/auth.py:46-53]()
- [backend/app/core/security.py:24-59]()
- [backend/app/core/dependencies.py:14-28]()

---

## Dependency Injection and User Extraction

Authentication is enforced on protected endpoints using FastAPI's dependency injection. The main dependency is `get_current_user`, which:

- Extracts the JWT from the `Authorization` header.
- Decodes and validates the token.
- Loads the user from the database.
- Returns a `UserInDB` schema.

This is implemented in `core/dependencies.py`.

Sources:  
- [backend/app/core/dependencies.py:14-28]()

---

## OAuth Integration (Linux.do)

The authentication API supports OAuth login via Linux.do. The flow is as follows:

1. The frontend redirects the user to `/api/auth/linuxdo/login`.
2. The backend constructs the Linux.do authorization URL and redirects the user.
3. After user authorization, Linux.do redirects back to `/api/auth/linuxdo/register?code=...`.
4. The backend exchanges the code for user info, registers/logs in the user, and issues a JWT.
5. The JWT is stored in the browser and the user is redirected to the main app.

Sources:  
- [backend/app/api/routers/auth.py:61-107]()

---

## Key Code Entities

| Entity / Function                  | File / Location                        | Role                                      |
|-------------------------------------|----------------------------------------|-------------------------------------------|
| `APIRouter(prefix="/api/auth")`     | `api/routers/auth.py`                  | Defines authentication endpoints          |
| `AuthService`                       | `services/auth_service.py`             | Business logic for authentication         |
| `get_current_user`                  | `core/dependencies.py`                 | Extracts user from JWT for endpoints      |
| `create_access_token`               | `core/security.py`                     | Issues JWT tokens                         |
| `decode_access_token`               | `core/security.py`                     | Validates and decodes JWT tokens          |
| `OAuth2PasswordBearer`              | `core/dependencies.py`                 | FastAPI security scheme for JWT           |

Sources:  
- [backend/app/api/routers/auth.py:1-107]()
- [backend/app/core/security.py:1-59]()
- [backend/app/core/dependencies.py:1-34]()

---

## Summary Table: Endpoint to Code Mapping

| Endpoint                        | Handler Function (auth.py)         | Service Method (auth_service.py)         |
|----------------------------------|------------------------------------|------------------------------------------|
| `/send-code`                    | `send_verification_code`           | `send_verification_code`                 |
| `/options`                      | `read_auth_options`                | `get_auth_options`                       |
| `/users`                        | `register_user`                    | `register_user`                          |
| `/token`                        | `login`                            | `authenticate_user`, `create_access_token`|
| `/users/me`                     | `read_current_user`                | (uses `get_current_user` dependency)     |
| `/linuxdo/login`                | `login_with_linuxdo`               | `is_linuxdo_login_enabled`, config access|
| `/linuxdo/register`             | `register_with_linuxdo`            | `handle_linuxdo_callback`                |

Sources:  
- [backend/app/api/routers/auth.py:1-107]()

---

## Related Pages

- For password hashing, JWT internals, and authentication middleware, see [Security and Authentication](#4.1.2).
- For dependency injection patterns, see [Dependency Injection](#4.1.3).
- For user and admin management endpoints, see [Admin API](#4.3.4).

---

---

# Page: Novel Management API

# Novel Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/novels.py
- backend/app/api/routers/writer.py

</details>



## Purpose and Scope

This document describes the REST API endpoints and backend logic for managing novel projects in Arboris. It covers the creation, retrieval, updating, and deletion of novel projects, as well as concept development and blueprint generation workflows. The focus is on the `/api/novels` API router and its associated service layer.

For endpoints related to chapter writing, version selection, and outline management, see [Writer API](#4.3.3). For user authentication endpoints, see [Authentication API](#4.3.1).

---

## System Overview

The Novel Management API is implemented as a FastAPI router in `backend/app/api/routers/novels.py`. It provides endpoints for:

- Creating and listing novel projects
- Retrieving and deleting projects
- Managing concept conversations with an LLM
- Generating, saving, and patching novel blueprints

The API is protected by authentication and operates on a per-user basis.

### Diagram: "Novel Management API" in Backend Context

```mermaid
flowchart TD
    subgraph "FastAPI App"
        A["main.py"]
        B["api/routers/novels.py (APIRouter)"]
        C["services/novel_service.py (NovelService)"]
        D["services/llm_service.py (LLMService)"]
        E["services/prompt_service.py (PromptService)"]
        F["schemas/novel.py"]
        G["db/session.py (get_session)"]
        H["core/dependencies.py (get_current_user)"]
    end
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    C --> G
    D --> G
    E --> G
```
Sources:  
- [backend/app/api/routers/novels.py:1-302]()
- [backend/app/services/novel_service.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/schemas/novel.py]()
- [backend/app/db/session.py]()
- [backend/app/core/dependencies.py]()

---

## API Endpoints

The following table summarizes the main endpoints provided by the Novel Management API:

| HTTP Method | Path                                         | Description                                      | Response Model                |
|-------------|----------------------------------------------|--------------------------------------------------|-------------------------------|
| POST        | `/api/novels`                               | Create a new novel project                       | `NovelProjectSchema`          |
| GET         | `/api/novels`                               | List all novel projects for the user             | `List[NovelProjectSummary]`   |
| GET         | `/api/novels/{project_id}`                  | Get details of a specific novel project          | `NovelProjectSchema`          |
| DELETE      | `/api/novels`                               | Delete one or more novel projects                | Status message                |
| GET         | `/api/novels/{project_id}/sections/{section}` | Get a specific section of a novel project        | `NovelSectionResponse`        |
| GET         | `/api/novels/{project_id}/chapters/{chapter_number}` | Get a specific chapter of a novel project | `ChapterSchema`               |
| POST        | `/api/novels/{project_id}/concept/converse` | Converse with the concept designer (LLM)         | `ConverseResponse`            |
| POST        | `/api/novels/{project_id}/blueprint/generate` | Generate a novel blueprint from conversation     | `BlueprintGenerationResponse` |
| POST        | `/api/novels/{project_id}/blueprint/save`   | Save or overwrite a novel blueprint              | `NovelProjectSchema`          |
| PATCH       | `/api/novels/{project_id}/blueprint`        | Patch (partially update) a novel blueprint       | `NovelProjectSchema`          |

Sources:  
- [backend/app/api/routers/novels.py:30-302]()

---

## Endpoint Details

### 1. Create a Novel Project

- **Route:** `POST /api/novels`
- **Description:** Create a new novel project for the authenticated user.
- **Request Body:** `title` (str), `initial_prompt` (str)
- **Response:** Full project schema

**Key Logic:**
- Uses `NovelService.create_project` to create a new project.
- Returns the serialized project schema.

Sources:  
- [backend/app/api/routers/novels.py:56-68]()

---

### 2. List User's Novel Projects

- **Route:** `GET /api/novels`
- **Description:** List all novel projects for the current user.
- **Response:** List of project summaries

**Key Logic:**
- Uses `NovelService.list_projects_for_user`.

Sources:  
- [backend/app/api/routers/novels.py:70-80]()

---

### 3. Retrieve a Novel Project

- **Route:** `GET /api/novels/{project_id}`
- **Description:** Get the full details of a specific novel project.
- **Response:** Full project schema

**Key Logic:**
- Uses `NovelService.get_project_schema`.

Sources:  
- [backend/app/api/routers/novels.py:82-91]()

---

### 4. Delete Novel Projects

- **Route:** `DELETE /api/novels`
- **Description:** Delete one or more novel projects by ID.
- **Request Body:** `project_ids` (list of str)
- **Response:** Status message

**Key Logic:**
- Uses `NovelService.delete_projects`.

Sources:  
- [backend/app/api/routers/novels.py:117-127]()

---

### 5. Get Novel Section

- **Route:** `GET /api/novels/{project_id}/sections/{section}`
- **Description:** Retrieve a specific section (e.g., world, characters) of a novel project.
- **Response:** Section data

**Key Logic:**
- Uses `NovelService.get_section_data`.

Sources:  
- [backend/app/api/routers/novels.py:93-103]()

---

### 6. Get Chapter

- **Route:** `GET /api/novels/{project_id}/chapters/{chapter_number}`
- **Description:** Retrieve a specific chapter of a novel project.
- **Response:** Chapter schema

**Key Logic:**
- Uses `NovelService.get_chapter_schema`.

Sources:  
- [backend/app/api/routers/novels.py:105-115]()

---

### 7. Concept Conversation (LLM-Assisted)

- **Route:** `POST /api/novels/{project_id}/concept/converse`
- **Description:** Converse with the concept designer (LLM) to develop the novel's concept and prepare for blueprint generation.
- **Request Body:** `ConverseRequest`
- **Response:** `ConverseResponse` (includes AI message, UI control, conversation state, completion flag)

**Key Logic:**
- Loads prompt via `PromptService.get_prompt("concept")`
- Calls `LLMService.get_llm_response` with conversation history
- Appends conversation records to the project

Sources:  
- [backend/app/api/routers/novels.py:129-191]()

---

### 8. Generate Blueprint

- **Route:** `POST /api/novels/{project_id}/blueprint/generate`
- **Description:** Generate a novel blueprint from the completed concept conversation.
- **Response:** `BlueprintGenerationResponse` (includes blueprint and AI message)

**Key Logic:**
- Formats conversation history for LLM input
- Loads prompt via `PromptService.get_prompt("screenwriting")`
- Calls `LLMService.get_llm_response`
- Saves the generated blueprint to the project

Sources:  
- [backend/app/api/routers/novels.py:193-262]()

---

### 9. Save Blueprint

- **Route:** `POST /api/novels/{project_id}/blueprint/save`
- **Description:** Save or overwrite the blueprint for a project (manual or external edits).
- **Request Body:** `Blueprint`
- **Response:** Updated project schema

**Key Logic:**
- Uses `NovelService.replace_blueprint` to save the blueprint.

Sources:  
- [backend/app/api/routers/novels.py:264-285]()

---

### 10. Patch Blueprint

- **Route:** `PATCH /api/novels/{project_id}/blueprint`
- **Description:** Partially update blueprint fields (e.g., tweak world or character details).
- **Request Body:** `BlueprintPatch`
- **Response:** Updated project schema

**Key Logic:**
- Uses `NovelService.patch_blueprint` for partial updates.

Sources:  
- [backend/app/api/routers/novels.py:287-302]()

---

## Data Flow: From User Request to Database

### Diagram: "Novel Project Lifecycle" (API, Service, and Data Flow)

```mermaid
sequenceDiagram
    participant "User"
    participant "Frontend"
    participant "APIRouter:/api/novels"
    participant "NovelService"
    participant "AsyncSession"
    participant "Database"

    "User"->>"Frontend": "Create Project" (title, prompt)
    "Frontend"->>"APIRouter:/api/novels": POST /api/novels
    "APIRouter:/api/novels"->>"NovelService": create_project(user_id, title, prompt)
    "NovelService"->>"AsyncSession": DB insert (NovelProject)
    "AsyncSession"->>"Database": SQL INSERT
    "Database"-->>"AsyncSession": Result
    "AsyncSession"-->>"NovelService": Commit
    "NovelService"-->>"APIRouter:/api/novels": Project object
    "APIRouter:/api/novels"-->>"Frontend": Project schema
    "Frontend"-->>"User": Project info
```
Sources:  
- [backend/app/api/routers/novels.py:56-68]()
- [backend/app/services/novel_service.py]()

---

## Bridging Natural Language and Code Entities

### Diagram: "Concept Conversation and Blueprint Generation" (LLM Integration)

```mermaid
flowchart TD
    subgraph "API Layer"
        A["POST /api/novels/{project_id}/concept/converse"]
        B["POST /api/novels/{project_id}/blueprint/generate"]
    end
    subgraph "Service Layer"
        C["NovelService"]
        D["PromptService"]
        E["LLMService"]
    end
    subgraph "Utility Layer"
        F["remove_think_tags"]
        G["unwrap_markdown_json"]
    end
    subgraph "Schema Layer"
        H["ConverseRequest"]
        I["ConverseResponse"]
        J["Blueprint"]
        K["BlueprintGenerationResponse"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    E --> F
    E --> G
    A --> H
    A --> I
    B --> J
    B --> K
```
Sources:  
- [backend/app/api/routers/novels.py:129-191]()
- [backend/app/api/routers/novels.py:193-262]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/utils/json_utils.py]()

---

## Error Handling

- All endpoints use FastAPI's `HTTPException` for error signaling.
- Common error cases include missing prompts, invalid JSON from LLM, missing or unauthorized projects, and malformed requests.
- Errors are logged using the standard Python `logging` module.

Sources:  
- [backend/app/api/routers/novels.py:50-54, 172-180, 208-232, 247-248, 282]()

---

## Related Systems

- For chapter writing, versioning, and outline management, see [Writer API](#4.3.3).
- For authentication and user management, see [Authentication API](#4.3.1).
- For administrative endpoints, see [Admin API](#4.3.4).

---

## Summary

The Novel Management API provides a structured set of endpoints for managing the lifecycle of novel projects, from initial creation and concept development to blueprint generation and project deletion. It integrates with LLMs for AI-assisted concept and blueprint workflows, and is designed for extensibility and robust error handling.

Sources:  
- [backend/app/api/routers/novels.py:1-302]()

---

# Page: Writer API

# Writer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/novels.py
- backend/app/api/routers/writer.py

</details>



## Purpose and Scope

This document describes the **Writer API** subsystem of Arboris, which provides REST endpoints for AI-assisted novel writing operations. The Writer API covers chapter generation, version selection, evaluation, outline management, editing, and deletion of chapters within a novel project. It is implemented as a FastAPI router and is responsible for orchestrating interactions between the user, the LLM service, the vector store, and the database.

- For endpoints related to novel project creation, concept design, and blueprint management, see [Novel Management API](#4.3.2).
- For authentication and user management endpoints, see [Authentication API](#4.3.1).

---

## System Overview

The Writer API is implemented in `backend/app/api/routers/writer.py` as a FastAPI `APIRouter` with the prefix `/api/writer`. It exposes endpoints for chapter-level operations, including:

- Generating new chapter drafts using LLMs and retrieval-augmented generation (RAG)
- Selecting a preferred version among generated drafts
- Evaluating chapter drafts via LLM
- Generating and updating chapter outlines
- Editing and deleting chapters

The API interacts with several service classes, including `NovelService`, `LLMService`, `PromptService`, `VectorStoreService`, and `ChapterIngestionService`.

**Key Data Flow:**
- User requests are authenticated and authorized.
- The API coordinates with the database (via SQLAlchemy ORM) and external LLM/vector store services.
- Results are returned as structured schemas defined in `backend/app/schemas/novel.py`.

---

### Diagram: Writer API High-Level Data Flow

```mermaid
flowchart TD
    "User" -->|"HTTP POST/GET"| "APIRouter:/api/writer"
    "APIRouter:/api/writer" -->|"Depends(get_current_user)"| "UserInDB"
    "APIRouter:/api/writer" -->|"Depends(get_session)"| "AsyncSession"
    "APIRouter:/api/writer" -->|"NovelService, LLMService, PromptService, VectorStoreService"| "Service Layer"
    "Service Layer" -->|"SQLAlchemy ORM"| "models.novel"
    "Service Layer" -->|"LLM API"| "LLMService"
    "Service Layer" -->|"Vector DB"| "VectorStoreService"
    "Service Layer" -->|"Prompt Management"| "PromptService"
    "Service Layer" -->|"Chapter Ingestion"| "ChapterIngestionService"
    "Service Layer" -->|"Returns"| "schemas.novel"
```
Sources:  
- [backend/app/api/routers/writer.py:1-614]()
- [backend/app/schemas/novel.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/vector_store_service.py]()
- [backend/app/services/chapter_ingest_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/models/novel.py]()

---

## Endpoints and Operations

### 1. Generate Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/generate`

**Purpose:**  
Generates one or more draft versions of a chapter using the LLM, optionally with RAG context from the vector store.

**Key Steps:**
- Validates user ownership of the project.
- Retrieves the chapter outline and previous chapter summaries.
- Assembles a prompt with blueprint, context, and outline.
- Calls the LLM to generate multiple versions (configurable).
- Stores generated versions in the database.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:52-254]()

**Request Schema:**  
- `GenerateChapterRequest` (see `schemas/novel.py`)

**Response Schema:**  
- `NovelProjectSchema` (updated project state)

---

### 2. Select Chapter Version

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/select`

**Purpose:**  
Marks one of the generated chapter versions as the selected version for the chapter.

**Key Steps:**
- Validates user and chapter existence.
- Updates the selected version in the database.
- Generates a summary for the selected version using the LLM.
- Ingests the selected version into the vector store for future RAG.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:277-341]()

**Request Schema:**  
- `SelectVersionRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 3. Evaluate Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/evaluate`

**Purpose:**  
Uses the LLM to evaluate all generated versions of a chapter, providing feedback or scoring.

**Key Steps:**
- Validates user and chapter existence.
- Assembles evaluation prompt with blueprint and chapter versions.
- Calls the LLM for evaluation.
- Stores evaluation results.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:343-396]()

**Request Schema:**  
- `EvaluateChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 4. Generate Chapter Outline

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/outline`

**Purpose:**  
Generates outlines for a range of chapters using the LLM.

**Key Steps:**
- Validates user and project.
- Assembles prompt with blueprint and outline parameters.
- Calls the LLM to generate outlines.
- Updates or creates `ChapterOutline` records in the database.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:398-473]()

**Request Schema:**  
- `GenerateOutlineRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 5. Update Chapter Outline

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/update-outline`

**Purpose:**  
Updates the title and summary of a specific chapter outline.

**Key Steps:**
- Validates user and project.
- Updates or creates the `ChapterOutline` record.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:475-513]()

**Request Schema:**  
- `UpdateChapterOutlineRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 6. Delete Chapters

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/delete`

**Purpose:**  
Deletes one or more chapters from a project and removes their content from the vector store.

**Key Steps:**
- Validates user and chapter numbers.
- Deletes chapters from the database.
- Removes chapter content from the vector store if enabled.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:515-557]()

**Request Schema:**  
- `DeleteChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 7. Edit Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/edit`

**Purpose:**  
Edits the content of a selected chapter version and updates its summary and vector store entry.

**Key Steps:**
- Validates user and chapter existence.
- Updates the selected version's content.
- Regenerates summary using the LLM.
- Updates the vector store with the new content.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:559-614]()

**Request Schema:**  
- `EditChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

## Diagram: Mapping Writer API Endpoints to Code Entities

```mermaid
graph TD
    "POST:/api/writer/novels/{project_id}/chapters/generate" -->|"generate_chapter"| "writer.py:generate_chapter"
    "POST:/api/writer/novels/{project_id}/chapters/select" -->|"select_chapter_version"| "writer.py:select_chapter_version"
    "POST:/api/writer/novels/{project_id}/chapters/evaluate" -->|"evaluate_chapter"| "writer.py:evaluate_chapter"
    "POST:/api/writer/novels/{project_id}/chapters/outline" -->|"generate_chapter_outline"| "writer.py:generate_chapter_outline"
    "POST:/api/writer/novels/{project_id}/chapters/update-outline" -->|"update_chapter_outline"| "writer.py:update_chapter_outline"
    "POST:/api/writer/novels/{project_id}/chapters/delete" -->|"delete_chapters"| "writer.py:delete_chapters"
    "POST:/api/writer/novels/{project_id}/chapters/edit" -->|"edit_chapter"| "writer.py:edit_chapter"
    "writer.py:generate_chapter" -->|"NovelService, LLMService, PromptService, VectorStoreService"| "Service Layer"
    "writer.py:select_chapter_version" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
    "writer.py:evaluate_chapter" -->|"NovelService, LLMService, PromptService"| "Service Layer"
    "writer.py:generate_chapter_outline" -->|"NovelService, LLMService, PromptService"| "Service Layer"
    "writer.py:update_chapter_outline" -->|"NovelService"| "Service Layer"
    "writer.py:delete_chapters" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
    "writer.py:edit_chapter" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
```
Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Table: Writer API Endpoints Overview

| Endpoint Path                                             | Method | Handler Function             | Description                        | Request Schema              | Response Schema         |
|-----------------------------------------------------------|--------|------------------------------|-------------------------------------|-----------------------------|------------------------|
| /api/writer/novels/{project_id}/chapters/generate         | POST   | generate_chapter             | Generate chapter drafts             | GenerateChapterRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/select           | POST   | select_chapter_version        | Select a chapter version            | SelectVersionRequest        | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/evaluate         | POST   | evaluate_chapter              | Evaluate chapter versions           | EvaluateChapterRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/outline          | POST   | generate_chapter_outline      | Generate chapter outlines           | GenerateOutlineRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/update-outline   | POST   | update_chapter_outline        | Update a chapter outline            | UpdateChapterOutlineRequest | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/delete           | POST   | delete_chapters               | Delete chapters                     | DeleteChapterRequest        | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/edit             | POST   | edit_chapter                  | Edit chapter content                | EditChapterRequest          | NovelProjectSchema      |

Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Diagram: Writer API Service Interactions

```mermaid
sequenceDiagram
    participant "User"
    participant "APIRouter:/api/writer"
    participant "NovelService"
    participant "LLMService"
    participant "PromptService"
    participant "VectorStoreService"
    participant "ChapterIngestionService"
    participant "AsyncSession"
    participant "models.novel"

    "User"->>"APIRouter:/api/writer": "POST /novels/{project_id}/chapters/generate"
    "APIRouter:/api/writer"->>"NovelService": "ensure_project_owner, get_outline, etc."
    "APIRouter:/api/writer"->>"PromptService": "get_prompt"
    "APIRouter:/api/writer"->>"LLMService": "get_llm_response"
    "APIRouter:/api/writer"->>"VectorStoreService": "retrieve_for_generation (optional)"
    "APIRouter:/api/writer"->>"NovelService": "replace_chapter_versions"
    "APIRouter:/api/writer"->>"AsyncSession": "commit"
    "NovelService"->>"models.novel": "ORM operations"
    "VectorStoreService"->>"ChapterIngestionService": "ingest_chapter (on select/edit)"
```
Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Configuration and Versioning

- The number of chapter versions generated is configurable via the `writer.chapter_versions` system config key or the `WRITER_CHAPTER_VERSION_COUNT` environment variable.  
  See: [backend/app/api/routers/writer.py:256-275]()

---

## Error Handling

- All endpoints validate user ownership and input data.
- HTTP 404 is returned for missing chapters or outlines.
- HTTP 500 is returned for LLM or prompt failures.
- Vector store operations are optional and gracefully degrade if not enabled or if initialization fails.

---

## Related Systems

- **Novel Management API** ([#4.3.2](#4.3.2)): For project, blueprint, and concept-level operations.
- **LLM Service** ([#4.3.5](#4.3.5)): For LLM configuration and management.
- **Database Layer** ([#4.2](#4.2)): For ORM models and session management.

---

## Summary

The Writer API provides a comprehensive set of endpoints for AI-assisted chapter writing, version management, evaluation, and outline operations. It is tightly integrated with the LLM service, vector store, and database, and is designed for extensibility and robust error handling.

---

Sources:  
- [backend/app/api/routers/writer.py:1-614]()
- [backend/app/schemas/novel.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/vector_store_service.py]()
- [backend/app/services/chapter_ingest_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/models/novel.py]()

---

# Page: Admin API

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/admin.py
- backend/app/core/dependencies.py

</details>



This document describes the Admin API subsystem of Arboris, focusing on its purpose, endpoints, access control, and the main code entities that implement its functionality. The Admin API provides administrative capabilities for user management, system configuration, prompt management, statistics, and update logs. It is intended for use by users with administrator privileges.

For documentation on other API routers, such as user authentication or novel management, see [Authentication API](#4.3.1), [Novel Management API](#4.3.2), and [Writer API](#4.3.3).

---

## Purpose and Scope

The Admin API exposes REST endpoints under the `/api/admin` prefix. Its main responsibilities are:

- Managing users and their data
- Accessing and modifying system-wide configuration
- Managing prompts used for AI writing
- Viewing and editing update logs and announcements
- Retrieving system statistics
- Enforcing administrative access control

This document covers the API endpoints, their request/response schemas, and the main service and dependency patterns used in the implementation.

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()

---

## High-Level Structure

The Admin API is implemented as a FastAPI `APIRouter` in `backend/app/api/routers/admin.py`. It uses dependency injection to enforce admin-only access and delegates business logic to service classes.

### Diagram: Admin API Router and Service Layer

```mermaid
flowchart TD
    "APIRouter[/api/admin]" --> "Depends(get_current_admin)"
    "APIRouter[/api/admin]" --> "UserService"
    "APIRouter[/api/admin]" --> "NovelService"
    "APIRouter[/api/admin]" --> "PromptService"
    "APIRouter[/api/admin]" --> "ConfigService"
    "APIRouter[/api/admin]" --> "AdminSettingService"
    "APIRouter[/api/admin]" --> "UpdateLogService"
    "APIRouter[/api/admin]" --> "AuthService"
    "Depends(get_current_admin)" --> "get_current_user"
    "get_current_user" --> "UserRepository"
    "UserService" --> "db/session.py"
    "NovelService" --> "db/session.py"
    "PromptService" --> "db/session.py"
    "ConfigService" --> "db/session.py"
    "AdminSettingService" --> "db/session.py"
    "UpdateLogService" --> "db/session.py"
    "AuthService" --> "db/session.py"
```

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()  
[backend/app/core/dependencies.py:1-34]()

---

## Access Control

All Admin API endpoints require the caller to be an authenticated administrator. This is enforced by the `get_current_admin` dependency, which checks the user's `is_admin` flag.

- Dependency: `get_current_admin` ([backend/app/core/dependencies.py:30-34]())
- If the user is not an admin, a 403 Forbidden error is returned.

**Sources:**  
[backend/app/core/dependencies.py:30-34]()  
[backend/app/api/routers/admin.py:71,84,94,105,116,127,136,147,158,173,187,199,210,225,236,250,261,271,282,297,310,324,337]()

---

## Endpoint Overview

The following table summarizes the main endpoints provided by the Admin API.

| HTTP Method | Path                                         | Purpose                                 | Response Model           |
|-------------|----------------------------------------------|-----------------------------------------|-------------------------|
| GET         | /api/admin/stats                             | Get system statistics                   | `Statistics`            |
| GET         | /api/admin/users                             | List all users                          | `List[User]`            |
| GET         | /api/admin/novel-projects                    | List all novel projects                 | `List[AdminNovelSummary]`|
| GET         | /api/admin/novel-projects/{project_id}       | Get details of a novel project          | `NovelProject`          |
| GET         | /api/admin/novel-projects/{project_id}/sections/{section} | Get section data for a project | `NovelSectionResponse`   |
| GET         | /api/admin/novel-projects/{project_id}/chapters/{chapter_number} | Get chapter details | `Chapter`                |
| GET         | /api/admin/prompts                           | List all prompts                        | `List[PromptRead]`      |
| POST        | /api/admin/prompts                           | Create a new prompt                     | `PromptRead`            |
| GET         | /api/admin/prompts/{prompt_id}               | Get a prompt by ID                      | `PromptRead`            |
| PATCH       | /api/admin/prompts/{prompt_id}               | Update a prompt                         | `PromptRead`            |
| DELETE      | /api/admin/prompts/{prompt_id}               | Delete a prompt                         | None                    |
| GET         | /api/admin/update-logs                       | List update logs                        | `List[UpdateLogRead]`   |
| POST        | /api/admin/update-logs                       | Create an update log                    | `UpdateLogRead`         |
| DELETE      | /api/admin/update-logs/{log_id}              | Delete an update log                    | None                    |
| PATCH       | /api/admin/update-logs/{log_id}              | Update an update log                    | `UpdateLogRead`         |
| GET         | /api/admin/settings/daily-request-limit      | Get daily request limit                 | `DailyRequestLimit`     |
| PUT         | /api/admin/settings/daily-request-limit      | Set daily request limit                 | `DailyRequestLimit`     |
| GET         | /api/admin/system-configs                    | List system configs                     | `List[SystemConfigRead]`|
| GET         | /api/admin/system-configs/{key}              | Get a system config by key              | `SystemConfigRead`      |
| PUT         | /api/admin/system-configs/{key}              | Upsert a system config                  | `SystemConfigRead`      |
| PATCH       | /api/admin/system-configs/{key}              | Patch a system config                   | `SystemConfigRead`      |
| DELETE      | /api/admin/system-configs/{key}              | Delete a system config                  | None                    |
| POST        | /api/admin/password                          | Change admin password                   | None                    |

**Sources:**  
[backend/app/api/routers/admin.py:68-341]()

---

## Endpoint Details

### System Statistics

- **GET `/api/admin/stats`**  
  Returns the total number of novel projects, users, and API requests.
  - Response: `Statistics` schema

**Sources:**  
[backend/app/api/routers/admin.py:68-79]()

---

### User Management

- **GET `/api/admin/users`**  
  Returns a list of all users.
  - Response: `List[User]` schema

**Sources:**  
[backend/app/api/routers/admin.py:81-89]()

---

### Novel Project Management

- **GET `/api/admin/novel-projects`**  
  List all novel projects (summary view).
- **GET `/api/admin/novel-projects/{project_id}`**  
  Get details of a specific novel project.
- **GET `/api/admin/novel-projects/{project_id}/sections/{section}`**  
  Get data for a specific section of a novel project.
- **GET `/api/admin/novel-projects/{project_id}/chapters/{chapter_number}`**  
  Get details for a specific chapter.

**Sources:**  
[backend/app/api/routers/admin.py:91-131]()

---

### Prompt Management

- **GET `/api/admin/prompts`**  
  List all prompts.
- **POST `/api/admin/prompts`**  
  Create a new prompt.
- **GET `/api/admin/prompts/{prompt_id}`**  
  Get a prompt by ID.
- **PATCH `/api/admin/prompts/{prompt_id}`**  
  Update a prompt.
- **DELETE `/api/admin/prompts/{prompt_id}`**  
  Delete a prompt.

**Sources:**  
[backend/app/api/routers/admin.py:133-194]()

---

### Update Log Management

- **GET `/api/admin/update-logs`**  
  List all update logs.
- **POST `/api/admin/update-logs`**  
  Create a new update log.
- **DELETE `/api/admin/update-logs/{log_id}`**  
  Delete an update log.
- **PATCH `/api/admin/update-logs/{log_id}`**  
  Update an update log.

**Sources:**  
[backend/app/api/routers/admin.py:196-245]()

---

### System Settings and Configuration

- **GET `/api/admin/settings/daily-request-limit`**  
  Get the current daily API request limit.
- **PUT `/api/admin/settings/daily-request-limit`**  
  Set the daily API request limit.

- **GET `/api/admin/system-configs`**  
  List all system configuration entries.
- **GET `/api/admin/system-configs/{key}`**  
  Get a specific system configuration by key.
- **PUT `/api/admin/system-configs/{key}`**  
  Upsert (create or update) a system configuration.
- **PATCH `/api/admin/system-configs/{key}`**  
  Partially update a system configuration.
- **DELETE `/api/admin/system-configs/{key}`**  
  Delete a system configuration.

**Sources:**  
[backend/app/api/routers/admin.py:247-331]()

---

### Admin Password Management

- **POST `/api/admin/password`**  
  Change the password for the current admin user.

**Sources:**  
[backend/app/api/routers/admin.py:333-341]()

---

## Code Entity Mapping

The following diagram maps natural language admin operations to the main code entities (functions, classes, and files) that implement them.

### Diagram: Admin API Operations to Code Entities

```mermaid
graph TD
    "AdminAPI[Admin API Operation]" --> "read_statistics"
    "AdminAPI" --> "list_users"
    "AdminAPI" --> "list_novel_projects"
    "AdminAPI" --> "get_novel_project"
    "AdminAPI" --> "list_prompts"
    "AdminAPI" --> "create_prompt"
    "AdminAPI" --> "get_prompt"
    "AdminAPI" --> "update_prompt"
    "AdminAPI" --> "delete_prompt"
    "AdminAPI" --> "list_update_logs"
    "AdminAPI" --> "create_update_log"
    "AdminAPI" --> "delete_update_log"
    "AdminAPI" --> "update_update_log"
    "AdminAPI" --> "get_daily_limit"
    "AdminAPI" --> "update_daily_limit"
    "AdminAPI" --> "list_system_configs"
    "AdminAPI" --> "get_system_config"
    "AdminAPI" --> "upsert_system_config"
    "AdminAPI" --> "patch_system_config"
    "AdminAPI" --> "delete_system_config"
    "AdminAPI" --> "change_password"

    "read_statistics" -->|"backend/app/api/routers/admin.py:68-79"| "Statistics"
    "list_users" -->|"backend/app/api/routers/admin.py:81-89"| "UserService"
    "list_novel_projects" -->|"backend/app/api/routers/admin.py:91-99"| "NovelService"
    "get_novel_project" -->|"backend/app/api/routers/admin.py:101-109"| "NovelService"
    "list_prompts" -->|"backend/app/api/routers/admin.py:133-141"| "PromptService"
    "create_prompt" -->|"backend/app/api/routers/admin.py:143-151"| "PromptService"
    "get_prompt" -->|"backend/app/api/routers/admin.py:154-166"| "PromptService"
    "update_prompt" -->|"backend/app/api/routers/admin.py:168-181"| "PromptService"
    "delete_prompt" -->|"backend/app/api/routers/admin.py:183-194"| "PromptService"
    "list_update_logs" -->|"backend/app/api/routers/admin.py:196-204"| "UpdateLogService"
    "create_update_log" -->|"backend/app/api/routers/admin.py:206-219"| "UpdateLogService"
    "delete_update_log" -->|"backend/app/api/routers/admin.py:221-229"| "UpdateLogService"
    "update_update_log" -->|"backend/app/api/routers/admin.py:231-245"| "UpdateLogService"
    "get_daily_limit" -->|"backend/app/api/routers/admin.py:247-254"| "AdminSettingService"
    "update_daily_limit" -->|"backend/app/api/routers/admin.py:257-265"| "AdminSettingService"
    "list_system_configs" -->|"backend/app/api/routers/admin.py:268-275"| "ConfigService"
    "get_system_config" -->|"backend/app/api/routers/admin.py:278-289"| "ConfigService"
    "upsert_system_config" -->|"backend/app/api/routers/admin.py:292-303"| "ConfigService"
    "patch_system_config" -->|"backend/app/api/routers/admin.py:305-317"| "ConfigService"
    "delete_system_config" -->|"backend/app/api/routers/admin.py:320-330"| "ConfigService"
    "change_password" -->|"backend/app/api/routers/admin.py:333-341"| "AuthService"
```

**Sources:**  
[backend/app/api/routers/admin.py:68-341]()

---

## Dependency Injection and Access Enforcement

All endpoints use FastAPI's dependency injection to:

- Obtain a database session (`get_session`)
- Retrieve the current admin user (`get_current_admin`)
- Instantiate the appropriate service class (e.g., `UserService`, `PromptService`)

This pattern ensures that only authenticated admins can access these endpoints and that all business logic is encapsulated in service classes.

### Diagram: Dependency Flow for Admin Endpoints

```mermaid
flowchart TD
    "AdminEndpoint" --> "Depends(get_current_admin)"
    "AdminEndpoint" --> "Depends(get_session)"
    "Depends(get_current_admin)" --> "get_current_user"
    "get_current_user" --> "decode_access_token"
    "get_current_user" --> "UserRepository"
    "Depends(get_session)" --> "AsyncSession"
    "AdminEndpoint" --> "ServiceClass"
    "ServiceClass" --> "AsyncSession"
```

**Sources:**  
[backend/app/api/routers/admin.py:40-66]()  
[backend/app/core/dependencies.py:1-34]()

---

## Error Handling

- If a resource is not found (e.g., prompt, config), a 404 error is returned.
- If the user is not an admin, a 403 error is returned.
- All errors use FastAPI's `HTTPException`.

**Sources:**  
[backend/app/api/routers/admin.py:161-163,177-178,191-192,285-287,314-315,328-329]()  
[backend/app/core/dependencies.py:31-32]()

---

## Summary

The Admin API provides a comprehensive set of endpoints for system administration, all protected by strict access control. Its design leverages FastAPI's dependency injection and service layer patterns to ensure maintainability and security. All business logic is delegated to service classes, and all endpoints are documented with clear request and response schemas.

For further details on related systems, see:
- [Authentication API](#4.3.1)
- [Novel Management API](#4.3.2)
- [LLM Configuration API](#4.3.5)
- [Updates API](#4.3.6)

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()  
[backend/app/core/dependencies.py:1-34]()

---

# Page: LLM Configuration API

# LLM Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/llm_config.py
- backend/app/core/config.py

</details>



This document describes the LLM Configuration API in Arboris, which provides REST endpoints for users to manage their personal Large Language Model (LLM) settings. The API allows users to retrieve, update, and delete their LLM configuration, which controls how the backend interacts with LLM providers (such as OpenAI) on a per-user basis.

This page covers the API endpoints, request/response schemas, and the backend service flow for LLM configuration management.  
For information about global LLM and embedding configuration at the system level, see [Configuration Management](#4.1.1).  
For details on how LLMs are used in writing assistance, see [Writer API](#4.3.3).

---

## Purpose and Scope

- **Purpose:**  
  To document the REST API endpoints and backend logic for user-specific LLM configuration management in Arboris.

- **Scope:**  
  - API endpoints under `/api/llm-config`
  - Request and response schemas for LLM configuration
  - Service and dependency flow for LLM configuration
  - Relationship to other backend components

---

## High-Level Overview

The LLM Configuration API is implemented as a FastAPI router (`api/routers/llm_config.py`). It exposes endpoints for authenticated users to:

- Retrieve their current LLM configuration
- Create or update their LLM configuration
- Delete their LLM configuration

The API interacts with the `LLMConfigService` for business logic and uses dependency injection to access the current user and database session.

### Diagram: LLM Configuration API in Backend Router System

```mermaid
flowchart TD
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_llm_config_service)"| "LLMConfigService[services/llm_config_service.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_current_user)"| "UserInDB[schemas/user.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_session)"| "AsyncSession[db/session.py]"
    "LLMConfigService[services/llm_config_service.py]" -->|"DB access"| "AsyncSession[db/session.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Uses"| "LLMConfigCreate, LLMConfigRead[schemas/llm_config.py]"
```
Sources:  
[backend/app/api/routers/llm_config.py:1-55]()

---

## API Endpoints

The LLM Configuration API exposes the following endpoints under the `/api/llm-config` prefix. All endpoints require authentication.

| Method | Path                | Description                       | Request Body         | Response Model      | Status Codes      |
|--------|---------------------|-----------------------------------|----------------------|---------------------|-------------------|
| GET    | `/api/llm-config`   | Get current user's LLM config     | None                 | `LLMConfigRead`     | 200, 404          |
| PUT    | `/api/llm-config`   | Create or update LLM config       | `LLMConfigCreate`    | `LLMConfigRead`     | 200               |
| DELETE | `/api/llm-config`   | Delete current user's LLM config  | None                 | None                | 204, 404          |

### Endpoint Details

#### GET `/api/llm-config`

- Returns the current user's LLM configuration.
- If no configuration is set, returns 404.

#### PUT `/api/llm-config`

- Creates or updates the current user's LLM configuration.
- Accepts a payload matching the `LLMConfigCreate` schema.
- Returns the updated configuration.

#### DELETE `/api/llm-config`

- Deletes the current user's LLM configuration.
- Returns 204 No Content on success.
- Returns 404 if no configuration exists.

Sources:  
[backend/app/api/routers/llm_config.py:15-55]()

---

## Request and Response Schemas

The API uses the following Pydantic schemas for request and response validation:

- `LLMConfigCreate`: Used for creating or updating a configuration.
- `LLMConfigRead`: Used for reading a configuration.

These schemas are defined in `schemas/llm_config.py`.

| Schema           | Usage         | Description                                 |
|------------------|--------------|---------------------------------------------|
| LLMConfigCreate  | Request Body  | Fields required to create/update config     |
| LLMConfigRead    | Response      | Fields returned when reading config         |

Sources:  
[backend/app/api/routers/llm_config.py:8]()

---

## Dependency and Service Flow

The router uses FastAPI's dependency injection to obtain:

- The current authenticated user (`get_current_user`)
- The database session (`get_session`)
- The LLM configuration service (`LLMConfigService`)

The service layer (`LLMConfigService`) encapsulates all business logic for reading, upserting, and deleting user LLM configurations.

### Diagram: Dependency Injection and Service Flow

```mermaid
sequenceDiagram
    participant "Client"
    participant "APIRouter[api/routers/llm_config.py]"
    participant "LLMConfigService[services/llm_config_service.py]"
    participant "AsyncSession[db/session.py]"
    participant "UserInDB[schemas/user.py]"

    "Client"->>"APIRouter[api/routers/llm_config.py]": "GET/PUT/DELETE /api/llm-config"
    "APIRouter[api/routers/llm_config.py]"->>"UserInDB[schemas/user.py]": "Depends(get_current_user)"
    "APIRouter[api/routers/llm_config.py]"->>"AsyncSession[db/session.py]": "Depends(get_session)"
    "APIRouter[api/routers/llm_config.py]"->>"LLMConfigService[services/llm_config_service.py]": "get_llm_config_service(session)"
    "LLMConfigService[services/llm_config_service.py]"->>"AsyncSession[db/session.py]": "DB operations"
    "APIRouter[api/routers/llm_config.py]"-->>"Client": "Response (LLMConfigRead or status)"
```
Sources:  
[backend/app/api/routers/llm_config.py:18-55]()

---

## Error Handling

- If a user tries to read or delete a configuration that does not exist, the API returns a 404 error with a descriptive message.
- All endpoints require authentication; unauthenticated requests will be rejected by the dependency system.

Sources:  
[backend/app/api/routers/llm_config.py:27-31, 50-53]()

---

## Relationship to System Configuration

User-specific LLM configuration managed by this API is distinct from the global LLM and embedding settings defined in the system configuration (`core/config.py`, `Settings` class).  
- System-wide defaults (such as `OPENAI_API_KEY`, `OPENAI_MODEL_NAME`) are set via environment variables and loaded at startup.
- User-level overrides are managed via the LLM Configuration API.

For more on system configuration, see [Configuration Management](#4.1.1).

Sources:  
[backend/app/core/config.py:10-150]()

---

## Summary Table: Key Code Entities

| Entity                        | File Path                                 | Role                                      |
|-------------------------------|-------------------------------------------|-------------------------------------------|
| `APIRouter`                   | `api/routers/llm_config.py`               | Defines the LLM config API endpoints      |
| `LLMConfigService`            | `services/llm_config_service.py`          | Business logic for LLM config             |
| `LLMConfigCreate`, `LLMConfigRead` | `schemas/llm_config.py`                | Request/response schemas                  |
| `get_current_user`            | `core/dependencies.py`                    | Authenticated user dependency             |
| `get_session`                 | `db/session.py`                           | Database session dependency               |
| `Settings`                    | `core/config.py`                          | System-wide configuration                 |

Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---

## System Context Diagram: LLM Configuration API in the Arboris Backend

```mermaid
flowchart LR
    "User[Authenticated User]" -->|"HTTP (JWT)"| "APIRouter[api/routers/llm_config.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_llm_config_service)"| "LLMConfigService[services/llm_config_service.py]"
    "LLMConfigService[services/llm_config_service.py]" -->|"DB access"| "AsyncSession[db/session.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_current_user)"| "UserInDB[schemas/user.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Uses"| "LLMConfigCreate, LLMConfigRead[schemas/llm_config.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"System config fallback"| "Settings[core/config.py]"
```
Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---

## Conclusion

The LLM Configuration API provides a user-facing interface for managing LLM settings in Arboris. It is implemented as a FastAPI router with clear separation of concerns, leveraging dependency injection and a service layer for maintainability. This API enables per-user customization of LLM provider settings, supporting flexible and secure AI-assisted writing workflows.

Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---

# Page: Updates API

# Updates API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/updates.py

</details>



## Purpose and Scope

This document describes the Updates API subsystem in Arboris. The Updates API provides endpoints for retrieving system update logs and announcements, allowing clients (such as the frontend) to display recent changes or news to users. This documentation covers the API router, endpoint, service integration, and data flow for update logs.

For information about other API routers, such as authentication, novel management, or administrative endpoints, see:
- [Authentication API](#4.3.1)
- [Admin API](#4.3.4)

---

## Overview

The Updates API is implemented as a FastAPI router located at `backend/app/api/routers/updates.py`. It exposes a REST endpoint for fetching the latest update logs. The endpoint interacts with the `UpdateLogService` service class, which handles database access and business logic for update logs.

---

## System Context

The Updates API is part of the backend API router cluster. It is responsible for serving update log data to the frontend or other clients. The following diagram shows how the Updates API fits into the backend router system and how it interacts with other components.

#### Diagram: Updates API in Backend Router System

```mermaid
graph TD
    MainApp["main.py (FastAPI app)"]
    Routers["api/routers/"]
    UpdatesRouter["updates.py (APIRouter)"]
    UpdateLogService["UpdateLogService"]
    DBSession["get_session (db/session.py)"]
    UpdateLogModel["UpdateLog (models)"]
    UpdateLogSchema["UpdateLogRead (schemas/admin.py)"]

    MainApp --> Routers
    Routers --> UpdatesRouter
    UpdatesRouter --> UpdateLogService
    UpdatesRouter --> DBSession
    UpdateLogService --> UpdateLogModel
    UpdatesRouter --> UpdateLogSchema
```
Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## API Endpoint

The Updates API exposes a single endpoint for retrieving the latest update logs:

| Method | Path              | Description                        | Response Model           |
|--------|-------------------|------------------------------------|-------------------------|
| GET    | `/api/updates/latest` | Returns the latest update logs (limit 5) | `List[UpdateLogRead]`   |

- The endpoint is defined using FastAPI's `@router.get` decorator.
- The response model is a list of `UpdateLogRead` schema objects.
- The endpoint uses dependency injection to obtain an instance of `UpdateLogService`, which is responsible for fetching update logs from the database.

#### Diagram: Endpoint and Dependency Flow

```mermaid
flowchart TD
    Client["Client (Frontend or API Consumer)"]
    Endpoint["GET /api/updates/latest"]
    DependsService["Depends(get_update_log_service)"]
    UpdateLogService["UpdateLogService"]
    DBSession["AsyncSession (get_session)"]
    DB["Database"]

    Client --> Endpoint
    Endpoint --> DependsService
    DependsService --> UpdateLogService
    UpdateLogService --> DBSession
    DBSession --> DB
```
Sources:  
- [backend/app/api/routers/updates.py:10-23]()

---

## Code Entities and Data Flow

### Router Definition

- The router is defined as `APIRouter(prefix="/api/updates", tags=["Updates"])`.
- The endpoint `/latest` is registered with the router.

### Dependency Injection

- `get_update_log_service` is a dependency that provides an instance of `UpdateLogService` using an async database session.

### Endpoint Logic

- The endpoint `read_latest_updates` calls `UpdateLogService.list_logs(limit=5)` to fetch the latest 5 update logs.
- The results are validated and serialized using the `UpdateLogRead` schema.

#### Table: Key Code Entities

| Entity                        | Type         | Location                                 | Role                                      |
|-------------------------------|--------------|------------------------------------------|-------------------------------------------|
| `router`                      | APIRouter    | `api/routers/updates.py`                 | Defines the Updates API endpoints         |
| `get_update_log_service`      | function     | `api/routers/updates.py`                 | Provides `UpdateLogService` via DI        |
| `read_latest_updates`         | endpoint     | `api/routers/updates.py`                 | Handles GET `/latest` requests            |
| `UpdateLogService`            | class        | `services/update_log_service.py`         | Business logic for update logs            |
| `UpdateLogRead`               | Pydantic model | `schemas/admin.py`                      | Response schema for update logs           |
| `get_session`                 | function     | `db/session.py`                          | Provides async DB session                 |

Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## Natural Language to Code Entity Mapping

The following diagram maps the natural language concept of "fetching recent update logs" to the specific code entities involved in the process.

#### Diagram: "Fetch Recent Update Logs" - Natural Language to Code Mapping

```mermaid
graph LR
    "UserRequest[\"User requests latest updates\"]" --> "GETLatest[\"GET /api/updates/latest\"]"
    "GETLatest" --> "read_latest_updates[\"read_latest_updates (function)\"]"
    "read_latest_updates" --> "get_update_log_service[\"get_update_log_service (function)\"]"
    "get_update_log_service" --> "UpdateLogService[\"UpdateLogService (class)\"]"
    "UpdateLogService" --> "list_logs[\"list_logs (method)\"]"
    "list_logs" --> "DBSession[\"AsyncSession\"]"
    "DBSession" --> "UpdateLogModel[\"UpdateLog (DB Model)\"]"
    "read_latest_updates" --> "UpdateLogRead[\"UpdateLogRead (schema)\"]"
```
Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## Example Response Schema

The endpoint returns a list of `UpdateLogRead` objects. Each object typically contains fields such as:

| Field         | Type     | Description                |
|---------------|----------|----------------------------|
| `id`          | int      | Unique identifier          |
| `title`       | str      | Title of the update        |
| `content`     | str      | Content/description        |
| `created_at`  | datetime | Timestamp of the update    |

*Note: The exact schema is defined in `schemas/admin.py` as `UpdateLogRead`.*

Sources:  
- [backend/app/api/routers/updates.py:7]()
- [backend/app/api/routers/updates.py:17-22]()

---

## Summary

- The Updates API provides a single endpoint for retrieving the latest update logs.
- It uses FastAPI's dependency injection to manage service and database access.
- The endpoint is designed for frontend consumption to display recent system changes or announcements.
- All business logic is delegated to the `UpdateLogService`, ensuring separation of concerns.

Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gitignore
- README.md

</details>



This document provides practical guidance for developers working on the Arboris codebase. It covers local development setup, recommended workflows, project structure, and best practices for contributing to the system. The focus is on enabling efficient backend and frontend development, understanding the codebase organization, and leveraging containerization for consistent environments.

- For information about initial installation and user setup, see [Getting Started](#2).
- For details on configuration options and environment variables, see [Configuration Guide](#2.2).
- For deployment strategies and production configuration, see [Deployment](#6).

---

## Purpose and Scope

This guide is intended for developers who wish to contribute to, extend, or maintain Arboris. It covers:

- Setting up a local development environment for both backend (FastAPI) and frontend (Vue.js).
- Understanding the project structure and mapping high-level system concepts to code entities.
- Using Docker and Docker Compose for development and testing.
- Best practices for code contributions and collaboration.

---

## 1. Local Development Environment Setup

Arboris is a full-stack application with a Python FastAPI backend and a Vue.js frontend. Development can be performed natively or using Docker containers.

### Backend Setup

Requirements:

- Python 3.10+
- pip (or preferred Python dependency manager)
- (Recommended) Virtual environment tool (e.g., `venv`)

Typical setup steps:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- The backend will run at `http://127.0.0.1:8000` by default.
- Use `--reload` for hot-reloading during development.

### Frontend Setup

Requirements:

- Node.js 18+
- npm

Typical setup steps:

```bash
cd frontend
npm install
npm run dev
```

- The frontend will run at `http://127.0.0.1:5173` by default.

### Using Docker for Development

Docker and Docker Compose can be used to run the entire stack in containers, ensuring consistency across environments.

```bash
# Copy and edit environment variables
cp .env.example .env
# Start all services
docker compose -f deploy/docker-compose.yml up -d --build
```

- See [Docker and Containerization](#5.3) for more details.

#### Sources:
- [README.md:146-174]()
- [README.md:185-187]()
- [.dockerignore:27-38]()
- [.gitignore:10-19]()

---

## 2. Project Structure

Arboris follows a modular structure, separating backend and frontend code, and further organizing backend code by functional area.

### High-Level Directory Layout

| Directory/File         | Purpose                                      |
|-----------------------|----------------------------------------------|
| `backend/`            | FastAPI backend application                  |
| `frontend/`           | Vue.js frontend application                  |
| `deploy/`             | Docker and deployment configuration          |
| `.env.example`        | Example environment variable file            |
| `README.md`           | Project overview and quickstart              |

### Backend Structure

| Subdirectory/File         | Purpose                                      |
|--------------------------|----------------------------------------------|
| `app/main.py`            | FastAPI app entry point                      |
| `app/api/routers/`       | API route definitions (modular)              |
| `app/services/`          | Business logic and service classes           |
| `app/models/`            | ORM models (SQLAlchemy)                      |
| `app/db/`                | Database session and base classes            |
| `app/core/`              | Configuration, security, dependencies        |

### Frontend Structure

| Subdirectory/File         | Purpose                                      |
|--------------------------|----------------------------------------------|
| `src/`                   | Vue.js source code                           |
| `public/`                | Static assets                                |
| `vite.config.js`         | Vite build configuration                     |

#### Sources:
- [README.md:134-141]()
- [README.md:175-180]()

---

### Diagram: Mapping System Concepts to Code Entities

**"System Concepts to Code Entities"**

```mermaid
graph TD
    "FastAPIApp[app/main.py]" --> "APIRouters[app/api/routers/]"
    "APIRouters" --> "AuthRouter[auth.py]"
    "APIRouters" --> "NovelsRouter[novels.py]"
    "APIRouters" --> "WriterRouter[writer.py]"
    "APIRouters" --> "AdminRouter[admin.py]"
    "APIRouters" --> "UpdatesRouter[updates.py]"
    "APIRouters" --> "LLMConfigRouter[llm_config.py]"
    "APIRouters" --> "Services[app/services/]"
    "Services" --> "Models[app/models/]"
    "FastAPIApp" --> "Config[app/core/config.py]"
    "FastAPIApp" --> "DB[app/db/session.py,app/db/base.py]"
    "FastAPIApp" --> "Security[app/core/security.py]"
    "FastAPIApp" --> "Dependencies[app/core/dependencies.py]"
```

#### Sources:
- [README.md:134-141]()

---

## 3. Development Workflow

### Recommended Workflow

1. **Clone the repository and set up your environment** (see above).
2. **Create a new branch** for your feature or bugfix.
3. **Edit code and add tests** as needed.
4. **Run backend and frontend locally** to verify changes.
5. **Commit and push your branch**.
6. **Open a Pull Request** for review.

### Hot Reloading

- Backend: Use `uvicorn app.main:app --reload` for automatic reload on code changes.
- Frontend: Use `npm run dev` for hot module replacement.

### Testing

- Place backend tests under `backend/tests/` (if present).
- Use standard Python testing tools (e.g., pytest).
- Frontend tests can be placed under `frontend/tests/`.

#### Sources:
- [README.md:129-131]()
- [README.md:193-201]()

---

## 4. Bridging System Architecture and Code Entities

The following diagram connects high-level system components to their corresponding code modules and files, providing a reference for navigating the codebase.

### Diagram: "System Architecture to Code Modules"

```mermaid
graph LR
    "User[Web Browser]" -- "HTTP(S)" --> "Frontend[frontend/src/]"
    "Frontend" -- "REST API" --> "Backend[backend/app/main.py]"
    "Backend" -- "APIRouter" --> "Routers[backend/app/api/routers/]"
    "Backend" -- "SQLAlchemy ORM" --> "DBSession[backend/app/db/session.py]"
    "Backend" -- "Models" --> "Models[backend/app/models/]"
    "Backend" -- "Config" --> "Config[backend/app/core/config.py]"
    "Backend" -- "Security" --> "Security[backend/app/core/security.py]"
    "Backend" -- "Dependencies" --> "Dependencies[backend/app/core/dependencies.py]"
    "Backend" -- "LLM API" --> "LLMService[backend/app/services/llm_service.py]"
    "Backend" -- "Vector DB" --> "VectorDBService[backend/app/services/vector_db_service.py]"
    "Backend" -- "SMTP" --> "EmailService[backend/app/services/email_service.py]"
    "Backend" -- "OAuth" --> "OAuthService[backend/app/services/oauth_service.py]"
```

#### Sources:
- [README.md:134-141]()

---

## 5. Docker and Containerization

Arboris uses Docker and Docker Compose for local development, testing, and production deployment. This ensures consistent environments and simplifies dependency management.

### Key Files

| File/Directory                | Purpose                                      |
|-------------------------------|----------------------------------------------|
| `deploy/Dockerfile`           | Builds backend and frontend images           |
| `deploy/docker-compose.yml`   | Orchestrates services (backend, frontend, db)|
| `.env.example`                | Example environment variables                |
| `.dockerignore`               | Excludes files from Docker build context     |

### Typical Workflow

1. Copy `.env.example` to `.env` and edit as needed.
2. Build and start all services:

   ```bash
   docker compose -f deploy/docker-compose.yml up -d --build
   ```

3. Access the application at the configured frontend URL.

### Diagram: "Docker Compose Service Orchestration"

```mermaid
graph TD
    "Dev[Developer]" -- "edits" --> "EnvFile[.env/.env.example]"
    "EnvFile" -- "configures" --> "Dockerfile[deploy/Dockerfile]"
    "EnvFile" -- "configures" --> "Compose[deploy/docker-compose.yml]"
    "Dockerfile" -- "builds" --> "Backend[backend/]"
    "Dockerfile" -- "builds" --> "Frontend[frontend/]"
    "Compose" -- "orchestrates" --> "Backend"
    "Compose" -- "orchestrates" --> "Frontend"
    "Compose" -- "orchestrates" --> "DB[Database]"
    "Compose" -- "orchestrates" --> "VectorDB[Vector DB]"
```

#### Sources:
- [README.md:185-187]()
- [.dockerignore:27-38]()
- [README.md:66-87]()

---

## 6. Best Practices for Contribution

- **Follow code style guidelines** (PEP8 for Python, Prettier/ESLint for JS).
- **Write clear commit messages** and document your changes.
- **Add or update tests** for new features or bugfixes.
- **Keep dependencies up to date** and document any new requirements.
- **Use Pull Requests** for all changes; all PRs are reviewed.

For more information on contributing, see the "参与贡献" section in [README.md:193-201]().

---

## 7. Additional Resources

- [Project Overview](#1)
- [Getting Started](#2)
- [Configuration Guide](#2.2)
- [Backend Components](#4)
- [Deployment](#6)

---

**End of Development Guide**

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md

</details>



This document provides a step-by-step guide for setting up a local development environment for the Arboris codebase, covering both backend (FastAPI) and frontend (Vue.js) components. It is intended for developers who wish to contribute to or extend Arboris. The focus is on local development workflows, dependency management, and environment configuration.

- For information about project structure and code organization, see [Project Structure](#5.2).
- For details on Docker-based deployment and containerization, see [Docker and Containerization](#5.3).
- For production deployment, see [Deployment](#6).

---

## Purpose and Scope

This page covers:

- Prerequisites for backend and frontend development
- Setting up Python and Node.js environments
- Installing dependencies
- Running backend and frontend development servers
- Environment variable management for local development
- Common development workflows

This page does **not** cover production deployment, advanced Docker usage, or database migration strategies.

**Sources:**  
[README.md:144-181]()

---

## Prerequisites

Before starting, ensure you have the following installed:

| Tool            | Version (Recommended) | Purpose                        |
|-----------------|----------------------|--------------------------------|
| Python          | 3.10+                | Backend (FastAPI)              |
| Node.js         | 18+                  | Frontend (Vue.js)              |
| npm             | 8+                   | Frontend package management    |
| pip/virtualenv  | Latest               | Python dependency management   |
| Docker & Compose| Latest (optional)    | Containerized development      |

**Sources:**  
[README.md:148-151]()

---

## Environment Files and Configuration

Arboris uses environment variables for configuration. The main environment file is `.env`, with a template provided as `.env.example`. For local development, copy `.env.example` to `.env` and adjust values as needed.

**Key steps:**

1. Copy the example environment file:
   ```
   cp .env.example .env
   ```
2. Edit `.env` to set required values (e.g., `SECRET_KEY`, `OPENAI_API_KEY`, `ADMIN_DEFAULT_PASSWORD`).

**Relevant files:**
- `.env.example` (template)
- `.env` (your local config, not committed)
- `.gitignore` (ensures `.env` is not tracked)

**Sources:**  
[README.md:67-74]()  
[.gitignore:10-19]()

---

### Diagram: Environment Variable Propagation

```mermaid
graph TD
    EnvFile[".env/.env.example"]
    ConfigPy["core/config.py (Settings)"]
    FastAPIApp["app.main:app"]
    DBSession["db/session.py"]
    LLMAPI["OpenAI API (via config)"]
    SMTP["SMTP (via config)"]
    OAuth["Linux.do OAuth (via config)"]
    VectorDB["LibSQL (via config)"]

    EnvFile --> ConfigPy
    ConfigPy --> FastAPIApp
    ConfigPy --> DBSession
    ConfigPy --> LLMAPI
    ConfigPy --> SMTP
    ConfigPy --> OAuth
    ConfigPy --> VectorDB
```

**Sources:**  
[README.md:99-114]()  
[.gitignore:10-19]()

---

## Backend Development Setup

### 1. Create and Activate Python Virtual Environment

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the FastAPI Development Server

```bash
uvicorn app.main:app --reload
```

- The server listens on `http://127.0.0.1:8000` by default.
- Use `--host` and `--port` to customize.
- The `--reload` flag enables hot-reloading on code changes.

**Sources:**  
[README.md:155-163]()

---

### Diagram: Backend Startup Flow

```mermaid
flowchart TD
    Venv[".venv (Python virtualenv)"]
    Req["requirements.txt"]
    MainApp["app.main:app (FastAPI)"]
    Uvicorn["uvicorn"]
    DevEnv[".env"]
    Config["core/config.py"]
    DB["db/session.py"]

    Venv --> Req
    Req --> MainApp
    DevEnv --> Config
    Config --> MainApp
    MainApp --> DB
    Uvicorn --> MainApp
```

**Sources:**  
[README.md:155-163]()

---

## Frontend Development Setup

### 1. Install Node.js Dependencies

```bash
cd frontend
npm install
```

### 2. Start the Vue Development Server

```bash
npm run dev
```

- The development server runs at `http://127.0.0.1:5173` by default.
- Use `--host` to expose to your LAN.

**Sources:**  
[README.md:168-173]()

---

### Diagram: Frontend Development Flow

```mermaid
flowchart TD
    Node["Node.js"]
    Npm["npm"]
    Src["frontend/src/"]
    DevServer["npm run dev"]
    Browser["Web Browser"]

    Node --> Npm
    Npm --> Src
    Npm --> DevServer
    DevServer --> Browser
```

**Sources:**  
[README.md:168-173]()

---

## Common Development Workflows

### Backend

- Use `uvicorn app.main:app --reload` for hot-reloading.
- Edit `.env` to change configuration without restarting the server (if supported by the config system).
- Database files (SQLite) are stored in `backend/storage/` by default.

### Frontend

- Use `npm run dev` for hot-reloading.
- Static assets are built to `frontend/dist/` with `npm run build`.

### Full Stack

- By default, backend and frontend run on different ports. Configure CORS in the backend if needed.
- For integrated development, you may use Docker Compose (see [Docker and Containerization](#5.3)).

**Sources:**  
[README.md:163-180]()

---

## Bridging System Concepts to Code Entities

### Diagram: System-to-Code Mapping

```mermaid
graph TD
    "FastAPIApp[app.main:app]" --> "APIRouters[api/routers/*]"
    "APIRouters[api/routers/*]" --> "AuthRouter[api/routers/auth.py]"
    "APIRouters[api/routers/*]" --> "NovelsRouter[api/routers/novels.py]"
    "APIRouters[api/routers/*]" --> "WriterRouter[api/routers/writer.py]"
    "APIRouters[api/routers/*]" --> "AdminRouter[api/routers/admin.py]"
    "APIRouters[api/routers/*]" --> "UpdatesRouter[api/routers/updates.py]"
    "APIRouters[api/routers/*]" --> "LLMConfigRouter[api/routers/llm_config.py]"
    "FastAPIApp[app.main:app]" --> "Settings[core/config.py]"
    "FastAPIApp[app.main:app]" --> "DBSession[db/session.py]"
    "FastAPIApp[app.main:app]" --> "Security[core/security.py]"
    "FastAPIApp[app.main:app]" --> "Dependencies[core/dependencies.py]"
    "Frontend[frontend/src/]" --> "VueComponents[frontend/src/components/]"
    "Frontend[frontend/src/]" --> "APICalls[frontend/src/api/]"
```

**Sources:**  
[README.md:134-141]()

---

### Diagram: Local Development Data Flow

```mermaid
flowchart TD
    Browser["Web Browser"]
    VueDev["frontend (npm run dev)"]
    FastAPIDev["backend (uvicorn --reload)"]
    DBFile["backend/storage/*.db (SQLite)"]
    EnvFile[".env"]
    ConfigPy["core/config.py"]

    Browser --> VueDev
    VueDev --> FastAPIDev
    FastAPIDev --> DBFile
    EnvFile --> ConfigPy
    ConfigPy --> FastAPIDev
```

**Sources:**  
[README.md:163-174]()  
[.gitignore:8]()

---

## Troubleshooting and Tips

- If you encounter issues with missing dependencies, ensure your virtual environment is activated and all requirements are installed.
- If ports are in use, change the default ports using `--port` for backend or `--host` for frontend.
- For database persistence, check the `SQLITE_STORAGE_SOURCE` variable in `.env`.
- `.env` files are ignored by git for security; do not commit secrets.

**Sources:**  
[README.md:113-114, 120-124]()  
[.gitignore:10-19]()

---

## Summary Table: Key Development Commands

| Task                        | Command                                             |
|-----------------------------|----------------------------------------------------|
| Create Python venv          | `python3 -m venv .venv`                            |
| Activate venv (Linux/Mac)   | `source .venv/bin/activate`                        |
| Activate venv (Windows)     | `.venv\Scripts\activate`                           |
| Install backend deps        | `pip install -r requirements.txt`                  |
| Run backend (dev)           | `uvicorn app.main:app --reload`                    |
| Install frontend deps       | `npm install` (in `frontend/`)                     |
| Run frontend (dev)          | `npm run dev` (in `frontend/`)                     |
| Build frontend static files | `npm run build` (in `frontend/`)                   |

**Sources:**  
[README.md:155-180]()

---

This concludes the setup guide for local Arboris development. For further details on code structure, see [Project Structure](#5.2). For Docker-based workflows, see [Docker and Containerization](#5.3).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/__init__.py
- backend/app/api/__init__.py
- backend/app/api/routers/__init__.py
- backend/app/core/__init__.py
- backend/app/db/__init__.py

</details>



This document describes the organization and hierarchy of the Arboris codebase, focusing on the backend directory structure, package layout, and the responsibilities of key modules. It is intended for developers and contributors who need to understand how the codebase is organized and how different components relate to each other.

For details on setting up a development environment, see [Development Environment Setup](#5.1). For in-depth documentation of individual backend modules, see [Backend Components](#4).

---

## Purpose and Scope

This page covers:

- The high-level directory and package structure of the backend.
- The mapping between system concepts (e.g., "API Router", "Configuration") and code entities (e.g., files, classes, functions).
- The relationships and dependencies between major modules.
- How the codebase structure supports modularity and maintainability.

This page does **not** cover:

- How to set up or run the development environment ([see 5.1](#5.1)).
- Detailed API endpoint documentation ([see 4.3](#4.3)).
- Database schema or ORM model details ([see 4.2.1](#4.2.1)).

---

## High-Level Directory Layout

The backend code is located in the `backend/app/` directory. The main subpackages are:

| Directory                | Purpose                                                                 |
|--------------------------|-------------------------------------------------------------------------|
| `api/`                   | API routers and endpoint definitions                                    |
| `core/`                  | Core utilities: configuration, security, dependency injection           |
| `db/`                    | Database session management and initialization                          |
| `models/`                | ORM models (not shown in provided files, but referenced in architecture)|
| `services/`              | Business logic and service classes (not shown in provided files)        |

**Note:** The `__init__.py` files in each package mark them as Python packages and may contain package-level imports or initialization logic.

**Sources:**  
- [backend/app/__init__.py:1-1]()
- [backend/app/api/__init__.py:1-1]()
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/core/__init__.py:1-1]()
- [backend/app/db/__init__.py:1-1]()

---

## Backend Package Hierarchy

### Diagram: "Backend Directory Structure and Key Packages"

```mermaid
graph TD
    A["backend/app/"]
    A1["__init__.py"]
    B["api/"]
    B1["__init__.py"]
    B2["routers/"]
    B2a["__init__.py"]
    B2b["admin.py"]
    B2c["auth.py"]
    B2d["llm_config.py"]
    B2e["novels.py"]
    B2f["updates.py"]
    B2g["writer.py"]
    C["core/"]
    C1["__init__.py"]
    D["db/"]
    D1["__init__.py"]
    E["models/"]
    F["services/"]

    A --> A1
    A --> B
    B --> B1
    B --> B2
    B2 --> B2a
    B2 --> B2b
    B2 --> B2c
    B2 --> B2d
    B2 --> B2e
    B2 --> B2f
    B2 --> B2g
    A --> C
    C --> C1
    A --> D
    D --> D1
    A --> E
    A --> F
```

**Sources:**  
- [backend/app/__init__.py:1-1]()
- [backend/app/api/__init__.py:1-1]()
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/core/__init__.py:1-1]()
- [backend/app/db/__init__.py:1-1]()

---

## Mapping System Concepts to Code Entities

The following table maps high-level system concepts to their corresponding code entities in the codebase:

| System Concept         | Code Entity / File Path                        | Description                                                      |
|-----------------------|------------------------------------------------|------------------------------------------------------------------|
| API Router            | `api/routers/__init__.py`                      | Aggregates and includes all API routers                          |
| Authentication Router | `api/routers/auth.py`                          | Handles user authentication endpoints                            |
| Novel Router          | `api/routers/novels.py`                        | Endpoints for novel management                                   |
| Writer Router         | `api/routers/writer.py`                        | Endpoints for writing assistance                                 |
| Admin Router          | `api/routers/admin.py`                         | Administrative endpoints                                         |
| Updates Router        | `api/routers/updates.py`                       | System update and announcement endpoints                         |
| LLM Config Router     | `api/routers/llm_config.py`                    | Endpoints for LLM configuration                                 |
| Core Configuration    | `core/`                                        | Configuration, security, and dependency injection modules        |
| Database Layer        | `db/`                                          | Database session and initialization                             |
| ORM Models            | `models/`                                      | SQLAlchemy ORM models (not shown in provided files)              |
| Business Logic        | `services/`                                    | Service classes for business logic (not shown in provided files) |

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()

---

## Example: API Router Aggregation

The file `api/routers/__init__.py` is responsible for aggregating all API routers into a single `APIRouter` instance. This is where the main API endpoints are registered with the FastAPI application.

**Key code constructs:**

- `api_router = APIRouter()`
- `api_router.include_router(auth.router)`
- `api_router.include_router(novels.router)`
- `api_router.include_router(writer.router)`
- `api_router.include_router(admin.router)`
- `api_router.include_router(updates.router)`
- `api_router.include_router(llm_config.router)`

This modular approach allows each functional area (authentication, novels, writing, admin, updates, LLM config) to be developed and maintained independently.

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()

---

## Diagram: "System Concepts to Code Entities Mapping"

```mermaid
graph TD
    SysAPI["API Router"]
    SysAuth["Authentication"]
    SysNovel["Novel Management"]
    SysWriter["Writing Assistance"]
    SysAdmin["Admin"]
    SysUpdates["Updates"]
    SysLLM["LLM Config"]
    SysConfig["Configuration"]
    SysDB["Database Layer"]
    SysModels["ORM Models"]
    SysServices["Business Logic"]

    FileAPIRouter["api/routers/__init__.py"]
    FileAuth["api/routers/auth.py"]
    FileNovels["api/routers/novels.py"]
    FileWriter["api/routers/writer.py"]
    FileAdmin["api/routers/admin.py"]
    FileUpdates["api/routers/updates.py"]
    FileLLM["api/routers/llm_config.py"]
    FileCore["core/"]
    FileDB["db/"]
    FileModels["models/"]
    FileServices["services/"]

    SysAPI --> FileAPIRouter
    SysAuth --> FileAuth
    SysNovel --> FileNovels
    SysWriter --> FileWriter
    SysAdmin --> FileAdmin
    SysUpdates --> FileUpdates
    SysLLM --> FileLLM
    SysConfig --> FileCore
    SysDB --> FileDB
    SysModels --> FileModels
    SysServices --> FileServices
```

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()

---

## Modularization and Maintainability

The Arboris backend is structured to maximize modularity:

- **API routers** are separated by functional area, making it easy to locate and modify endpoints for a specific domain.
- **Core utilities** (configuration, security, dependencies) are centralized in the `core/` package, promoting reuse and consistency.
- **Database logic** is isolated in the `db/` package, simplifying session management and database initialization.
- **Business logic** is intended to reside in the `services/` package, decoupling it from API and database layers.

This structure supports:

- Independent development and testing of features.
- Clear separation of concerns.
- Easier onboarding for new contributors.

**Sources:**  
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/core/__init__.py:1-1]()
- [backend/app/db/__init__.py:1-1]()

---

## Summary

- The Arboris backend is organized into clear, functional packages.
- API routers are modular and aggregated in `api/routers/__init__.py`.
- Core utilities and database logic are separated for maintainability.
- The structure is designed for extensibility and ease of navigation.

For further details on individual modules, see the [Backend Components](#4) section.

**Sources:**  
- [backend/app/__init__.py:1-1]()
- [backend/app/api/__init__.py:1-1]()
- [backend/app/api/routers/__init__.py:1-13]()
- [backend/app/core/__init__.py:1-1]()
- [backend/app/db/__init__.py:1-1]()

---

# Page: Docker and Containerization

# Docker and Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md

</details>



This document explains how Arboris uses Docker and containerization to build, run, and orchestrate its full-stack application. It covers the structure and purpose of Docker-related files, the build and orchestration process, and how containers map to code entities in the repository. This page is intended for developers and operators who need to understand or modify the containerization and deployment aspects of Arboris.

For information about deployment strategies and production best practices, see [Deployment Options](#2.3) and [Docker Compose Deployment](#6.1).

---

## Purpose and Scope

- **Purpose:**  
  To document how Docker and Docker Compose are used to containerize Arboris, including the backend (FastAPI), frontend (Vue.js), and supporting services (databases, vector DB, SMTP, etc.).
- **Scope:**  
  - Dockerfile and docker-compose.yml structure  
  - Build and orchestration flow  
  - Mapping between containers and code modules  
  - File ignore patterns for Docker context  
  - Environment variable propagation

Sources:  
- [README.md:62-189]()
- [.dockerignore:1-100]()

---

## Overview of Containerization in Arboris

Arboris uses Docker to encapsulate its backend, frontend, and supporting services into isolated containers. Docker Compose is used to orchestrate multi-container deployments, enabling easy setup for both development and production.

### High-Level Containerization Flow

**Diagram: "Arboris Docker Compose Orchestration"**

```mermaid
graph TD
    "docker-compose.yml"["deploy/docker-compose.yml"]
    "Dockerfile"["deploy/Dockerfile"]
    "BackendApp"["backend (FastAPI)"]
    "FrontendApp"["frontend (Vue.js)"]
    "DBService"["db/session.py (SQLAlchemy)"]
    "VectorDBService"["Vector DB (LibSQL)"]
    "SMTPService"["SMTP Server"]
    "LLMAPI"["LLM API (OpenAI/Compatible)"]
    "OAuthService"["OAuth (Linux.do)"]
    "EnvFile"[".env / .env.example"]

    "docker-compose.yml" -- "builds" --> "Dockerfile"
    "Dockerfile" -- "builds" --> "BackendApp"
    "Dockerfile" -- "builds" --> "FrontendApp"
    "docker-compose.yml" -- "orchestrates" --> "BackendApp"
    "docker-compose.yml" -- "orchestrates" --> "FrontendApp"
    "docker-compose.yml" -- "orchestrates" --> "DBService"
    "docker-compose.yml" -- "orchestrates" --> "VectorDBService"
    "BackendApp" -- "uses" --> "DBService"
    "BackendApp" -- "uses" --> "VectorDBService"
    "BackendApp" -- "uses" --> "SMTPService"
    "BackendApp" -- "uses" --> "LLMAPI"
    "BackendApp" -- "uses" --> "OAuthService"
    "EnvFile" -- "configures" --> "docker-compose.yml"
    "EnvFile" -- "configures" --> "BackendApp"
    "EnvFile" -- "configures" --> "FrontendApp"
```

Sources:  
- [README.md:64-87]()
- [README.md:134-141]()
- [.dockerignore:36-38, 66-67]()

---

## Dockerfile and Docker Compose Structure

### Key Files

| File Path                      | Purpose                                                                 |
|------------------------------- |------------------------------------------------------------------------|
| `deploy/Dockerfile`            | Defines build steps for backend and frontend containers                 |
| `deploy/docker-compose.yml`    | Orchestrates all containers and service dependencies                   |
| `.env.example` / `.env`        | Stores environment variables for configuration                         |
| `.dockerignore`                | Excludes files from Docker build context                               |

Sources:  
- [.dockerignore:1-100]()
- [README.md:66-69, 185-187]()

---

### Dockerfile: Build Process

The `deploy/Dockerfile` is responsible for building both the backend and frontend images. It typically performs the following:

- Installs backend dependencies (Python, FastAPI, requirements)
- Installs frontend dependencies (Node.js, npm, Vue.js)
- Builds frontend static assets
- Copies backend and frontend code into the image
- Sets up entrypoints for running the backend API and serving frontend assets

**Note:**  
For details on the exact build steps, refer to the `deploy/Dockerfile` in the repository.

Sources:  
- [README.md:178-179, 189]()
- [.dockerignore:36, 67]()

---

### docker-compose.yml: Service Orchestration

The `deploy/docker-compose.yml` file defines and orchestrates the following services:

- **Backend:** Runs the FastAPI application
- **Frontend:** Serves the Vue.js application
- **Database:** Provides persistent storage (SQLite by default, MySQL optional)
- **Vector DB:** Used for AI retrieval-augmented generation (LibSQL)
- **SMTP:** For email verification and notifications
- **LLM API:** External, not containerized, but configured via environment variables
- **OAuth:** External, not containerized, but configured via environment variables

**Profiles:**  
- The Compose file supports profiles (e.g., `mysql`) to enable or disable certain services based on deployment needs.

**Example Compose Commands:**
```bash
docker compose up -d
DB_PROVIDER=mysql docker compose --profile mysql up -d
```

Sources:  
- [README.md:75-87, 185-187]()
- [.dockerignore:37, 66]()

---

## Environment Variable Propagation

Environment variables are managed using `.env` and `.env.example` files. These variables are loaded by Docker Compose and injected into the containers at runtime. The backend loads these variables using its configuration system (see [Configuration Management](#4.1.1)).

**Diagram: "Environment Variable Flow"**

```mermaid
graph TD
    "EnvFile"[".env / .env.example"]
    "docker-compose.yml"["deploy/docker-compose.yml"]
    "BackendConfig"["core/config.py (Settings)"]
    "BackendApp"["backend (FastAPI)"]
    "FrontendApp"["frontend (Vue.js)"]

    "EnvFile" -- "loaded by" --> "docker-compose.yml"
    "docker-compose.yml" -- "injects" --> "BackendApp"
    "docker-compose.yml" -- "injects" --> "FrontendApp"
    "BackendApp" -- "reads" --> "BackendConfig"
    "BackendConfig" -- "parses" --> "EnvFile"
```

Sources:  
- [README.md:68-74, 99-115]()
- [.dockerignore:28-35]()

---

## Docker Context and Ignore Patterns

The `.dockerignore` file is used to exclude unnecessary files and directories from the Docker build context. This reduces build time, image size, and potential leakage of sensitive or irrelevant files.

**Key Patterns in `.dockerignore`:**

| Pattern                        | Purpose                                      |
|--------------------------------|----------------------------------------------|
| `.git`, `.github/`             | Exclude VCS metadata and CI/CD configs       |
| `*.md`, `docs/`                | Exclude documentation                        |
| `frontend/node_modules/`       | Exclude frontend dependencies (rebuilt in image) |
| `backend/__pycache__/`         | Exclude Python bytecode                      |
| `*.env`, `*.log`, `uploads/`   | Exclude sensitive, temporary, or user data   |
| `docker-compose*.yml`, `Dockerfile` | Only include relevant deployment files   |

Sources:  
- [.dockerignore:1-100]()

---

## Mapping Containers to Code Entities

This section bridges the natural language system names to the actual code entities and files in the repository.

**Diagram: "Container to Code Mapping"**

```mermaid
flowchart TD
    "backend_container"["Backend (FastAPI)"]
    "frontend_container"["Frontend (Vue.js)"]
    "db_container"["Database (SQLite/MySQL)"]
    "vectordb_container"["Vector DB (LibSQL)"]

    "backend_main"["backend/app/main.py"]
    "backend_config"["backend/app/core/config.py"]
    "backend_db"["backend/app/db/session.py"]
    "backend_models"["backend/app/models/"]
    "frontend_main"["frontend/src/main.js"]

    "backend_container" -- "runs" --> "backend_main"
    "backend_container" -- "uses" --> "backend_config"
    "backend_container" -- "uses" --> "backend_db"
    "backend_container" -- "uses" --> "backend_models"
    "frontend_container" -- "runs" --> "frontend_main"
    "db_container" -- "stores data for" --> "backend_db"
    "vectordb_container" -- "stores embeddings for" --> "backend_main"
```

Sources:  
- [README.md:134-141, 153-180]()
- [README.md:185-187]()

---

## Build and Deployment Workflow

The typical workflow for building and deploying Arboris using Docker is as follows:

1. **Copy and Edit Environment File:**  
   Copy `.env.example` to `.env` and edit required variables (e.g., `SECRET_KEY`, `OPENAI_API_KEY`, `ADMIN_DEFAULT_PASSWORD`).

2. **Build and Start Containers:**  
   Use Docker Compose to build and start all services:
   ```bash
   docker compose up -d --build
   ```

3. **Access the Application:**  
   - Frontend: http://localhost:[frontend_port]
   - Backend API: http://localhost:[backend_port]/api

4. **Optional: Use MySQL or External Database:**  
   - Set `DB_PROVIDER=mysql` in `.env`
   - Use Compose profile for MySQL:
     ```bash
     DB_PROVIDER=mysql docker compose --profile mysql up -d
     ```

5. **Data Persistence:**  
   - SQLite data is stored in Docker volumes by default.
   - To map to a local directory, set `SQLITE_STORAGE_SOURCE=./storage` in `.env`.

**Table: Build and Deployment Steps**

| Step | Command / Action | Description |
|------|------------------|-------------|
| 1    | `cp .env.example .env` | Copy example env file |
| 2    | Edit `.env`      | Set required secrets and config |
| 3    | `docker compose up -d --build` | Build and start all containers |
| 4    | Access app via browser | Use configured ports |
| 5    | (Optional) Use MySQL | Set `DB_PROVIDER` and use profile |

Sources:  
- [README.md:66-87, 185-187]()
- [README.md:113-115]()

---

## Frequently Asked Questions

| Question | Answer |
|----------|--------|
| I am new to Docker. What do I need? | Install Docker Desktop (Windows/Mac) or Docker Engine (Linux), then use the provided commands. |
| Where are my API keys stored? | In the `.env` file, not exposed to the frontend or users. |
| Can I use other LLM providers? | Yes, as long as they provide an OpenAI-compatible API. Set `OPENAI_API_BASE_URL` in `.env`. |
| How do I persist data? | By default, SQLite data is stored in Docker volumes. To map to a local directory, set `SQLITE_STORAGE_SOURCE` in `.env`. |

Sources:  
- [README.md:120-128, 113-115]()

---

## Summary

- Arboris uses Docker and Docker Compose for full-stack containerization.
- The build and orchestration process is defined in `deploy/Dockerfile` and `deploy/docker-compose.yml`.
- Environment variables are managed via `.env` files and injected into containers.
- The `.dockerignore` file optimizes build context and security.
- Containers map directly to code modules, making the system modular and maintainable.

For more details on deployment scenarios, see [Deployment Options](#2.3) and [Docker Compose Deployment](#6.1).

---

**Sources:**  
- [README.md:62-189]()
- [.dockerignore:1-100]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- backend/.env.example

</details>



This document provides comprehensive technical documentation for deploying the Arboris system in production environments. It covers the deployment architecture, configuration propagation, container orchestration, and operational considerations for running Arboris at scale. The focus is on production deployment, scaling, and maintenance.

For information about initial setup, installation, and local development, see [Getting Started](#2) and [Development Guide](#5). For details on Docker Compose usage, see [Docker Compose Deployment](#6.1). For environment variable and configuration specifics, see [Configuration Guide](#2.2) and [Environment Configuration for Production](#6.2). For database backend configuration and migration, see [Database Configuration and Migration](#6.3).

---

## Purpose and Scope

This page documents:

- The deployment architecture of Arboris, including backend, frontend, and supporting services.
- How configuration and environment variables are propagated and managed in production.
- The use of Docker, Docker Compose, and related files for orchestrating the system.
- Best practices for production deployment, scaling, and operational maintenance.

It does **not** cover local development setup, code contribution workflows, or detailed configuration of individual services.

**Sources:**  
README.md:61-215  
deploy/docker-compose.yml  
deploy/Dockerfile  
backend/.env.example  
.dockerignore

---

## 1. Deployment Architecture Overview

Arboris is designed for containerized deployment using Docker and Docker Compose. The system consists of the following main components:

- **Backend**: FastAPI application, responsible for API logic, authentication, database access, and integration with external services.
- **Frontend**: Vue.js application, served as static files or via a web server.
- **Database**: SQLite (default) or MySQL, managed as a service or connected externally.
- **Vector Database**: LibSQL, for retrieval-augmented generation (RAG) and embeddings.
- **External Services**: LLM API (e.g., OpenAI), SMTP server, OAuth provider.

### Diagram: "Deployment System Overview"

```mermaid
graph TB
    "User[WebBrowser]" -- "HTTP(S)" --> "Frontend[frontend/dist]"
    "Frontend[frontend/dist]" -- "REST API" --> "Backend[app.main:app (FastAPI)]"
    "Backend[app.main:app (FastAPI)]" -- "SQLAlchemy ORM" --> "DB[db/session.py]"
    "Backend[app.main:app (FastAPI)]" -- "HTTP" --> "LLM[OpenAI/Compatible API]"
    "Backend[app.main:app (FastAPI)]" -- "SQL" --> "VectorDB[LibSQL]"
    "Backend[app.main:app (FastAPI)]" -- "SMTP" --> "Email[SMTP Server]"
    "Backend[app.main:app (FastAPI)]" -- "OAuth" --> "OAuth[Linux.do OAuth]"
    "Backend[app.main:app (FastAPI)]" -- "File I/O" --> "Storage[Persistent Storage]"
```

**Sources:**  
README.md:134-141  
deploy/docker-compose.yml  
backend/.env.example:1-50

---

## 2. Configuration and Environment Variable Propagation

Arboris uses environment variables for all critical configuration. These are defined in `.env` files and referenced in the code via the `core/config.py` module (see [Configuration Management](#4.1.1)). The deployment process ensures that these variables are available to all containers and services.

### Diagram: "Configuration Flow from .env to Code Entities"

```mermaid
graph TD
    "EnvFile[.env/.env.example]" -- "load_dotenv()" --> "core/config.py[Settings]"
    "core/config.py[Settings]" -- "import" --> "app.main:app"
    "core/config.py[Settings]" -- "DB config" --> "db/session.py"
    "core/config.py[Settings]" -- "LLM config" --> "services/llm_service.py"
    "core/config.py[Settings]" -- "SMTP config" --> "services/email_service.py"
    "core/config.py[Settings]" -- "OAuth config" --> "api/routers/auth.py"
    "core/config.py[Settings]" -- "VectorDB config" --> "services/vector_service.py"
```

**Sources:**  
backend/.env.example:1-50  
README.md:99-115  
deploy/docker-compose.env.example

---

## 3. Containerization and Orchestration

Arboris is deployed using Docker containers, orchestrated by Docker Compose. The main files involved are:

- `deploy/Dockerfile`: Defines the build process for backend and frontend images.
- `deploy/docker-compose.yml`: Orchestrates the backend, frontend, database, and vector database containers.
- `.env` and `deploy/docker-compose.env.example`: Provide environment variables to containers.

### Diagram: "Code Entities in Docker Compose Orchestration"

```mermaid
graph LR
    "DockerCompose[deploy/docker-compose.yml]" -- "builds" --> "BackendImage[deploy/Dockerfile:backend]"
    "DockerCompose[deploy/docker-compose.yml]" -- "builds" --> "FrontendImage[deploy/Dockerfile:frontend]"
    "DockerCompose[deploy/docker-compose.yml]" -- "runs" --> "DBService[mysql or sqlite]"
    "DockerCompose[deploy/docker-compose.yml]" -- "runs" --> "VectorDBService[libsql]"
    "BackendImage[deploy/Dockerfile:backend]" -- "runs" --> "app.main:app"
    "FrontendImage[deploy/Dockerfile:frontend]" -- "serves" --> "frontend/dist"
    "BackendImage[deploy/Dockerfile:backend]" -- "mounts" --> "PersistentVolume[storage/]"
    "DBService[mysql or sqlite]" -- "mounts" --> "DBVolume[data/]"
```

**Sources:**  
deploy/docker-compose.yml  
deploy/Dockerfile  
.dockerignore

---

## 4. Deployment Steps and Profiles

Arboris supports multiple deployment profiles:

- **Default (SQLite)**: Easiest to start, uses SQLite as the database.
- **MySQL (Bundled)**: Uses a MySQL container managed by Docker Compose.
- **External MySQL**: Connects to an existing MySQL server.

### Deployment Steps (Summary)

| Step | Description | Example Command |
|------|-------------|----------------|
| 1 | Copy `.env.example` to `.env` and edit required fields | `cp .env.example .env` |
| 2 | (Optional) Edit database provider in `.env` | `DB_PROVIDER=mysql` |
| 3 | Start containers (default: SQLite) | `docker compose up -d` |
| 4 | Start with MySQL profile | `DB_PROVIDER=mysql docker compose --profile mysql up -d` |
| 5 | Start with external MySQL | `DB_PROVIDER=mysql docker compose up -d` |

**Sources:**  
README.md:62-95  
backend/.env.example:1-50

---

## 5. File and Data Persistence

- **Database Data**: By default, SQLite data is stored in a Docker volume or mapped to a local directory via `SQLITE_DB_PATH` (see [backend/.env.example:19]()).
- **Uploads and Static Files**: Persistent storage is mounted to ensure user uploads and generated files are not lost on container restart.
- **Environment Files**: `.env` files are not committed to version control (see [.dockerignore:27-35]()).

**Sources:**  
backend/.env.example:18-20  
.dockerignore:27-35  
README.md:113-115

---

## 6. Production Considerations

- **Secrets Management**: Always set a strong `SECRET_KEY` and change the default admin password.
- **API Keys**: Store LLM and SMTP credentials securely in `.env`.
- **Network Security**: Expose only necessary ports, use HTTPS in production.
- **Scaling**: For high-availability, run multiple backend instances behind a load balancer and use an external database.
- **Backups**: Regularly back up database volumes and persistent storage.

**Sources:**  
README.md:70-74, 99-115, 134-141  
backend/.env.example:1-50

---

## 7. Bridging System Concepts to Code Entities

### Diagram: "Deployment Entities and Code Mapping"

```mermaid
flowchart TD
    "deploy/docker-compose.yml" -->|"service: backend"| "backend/app.main:app"
    "deploy/docker-compose.yml" -->|"service: frontend"| "frontend/dist"
    "deploy/docker-compose.yml" -->|"service: db"| "backend/db/session.py"
    "deploy/docker-compose.yml" -->|"service: vectordb"| "services/vector_service.py"
    "backend/.env.example" -->|"env: DB_PROVIDER, MYSQL_*"| "backend/db/session.py"
    "backend/.env.example" -->|"env: OPENAI_API_KEY"| "services/llm_service.py"
    "backend/.env.example" -->|"env: SMTP_SERVER"| "services/email_service.py"
    "backend/.env.example" -->|"env: LINUXDO_CLIENT_ID"| "api/routers/auth.py"
```

**Sources:**  
deploy/docker-compose.yml  
backend/.env.example  
README.md:134-141

---

## 8. Maintenance and Upgrades

- **Rebuilding Images**: After code changes, rebuild images with `docker compose build` or `docker compose up -d --build`.
- **Logs and Monitoring**: Use `docker compose logs` to view logs for each service.
- **Upgrading Database**: For schema changes, follow migration procedures as described in [Database Configuration and Migration](#6.3).
- **Static Assets**: Rebuild frontend assets with `npm run build` before deploying new frontend code.

**Sources:**  
README.md:175-190  
deploy/Dockerfile  
deploy/docker-compose.yml

---

## 9. Example: Minimal Production Deployment

```bash
# 1. Prepare environment
cp .env.example .env
# 2. Edit .env (set SECRET_KEY, OPENAI_API_KEY, etc.)
# 3. Start all services
docker compose -f deploy/docker-compose.yml up -d --build
# 4. Access at http://localhost:<configured_port>
```

**Sources:**  
README.md:62-79, 185-187  
deploy/docker-compose.yml

---

## 10. Reference: Key Deployment Files

| File | Purpose |
|------|---------|
| `.env.example` / `.env` | Main environment variable definitions |
| `deploy/docker-compose.yml` | Orchestrates all containers and services |
| `deploy/Dockerfile` | Builds backend and frontend images |
| `.dockerignore` | Excludes files from Docker build context |
| `backend/.env.example` | Backend-specific environment variables |

**Sources:**  
.dockerignore  
deploy/docker-compose.yml  
deploy/Dockerfile  
backend/.env.example

---

This page should be used as the primary reference for production deployment of Arboris. For further details on configuration, see [Configuration Guide](#2.2) and [Environment Configuration for Production](#6.2). For database-specific deployment, see [Database Configuration and Migration](#6.3).

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md

</details>



This document provides a step-by-step guide for deploying the Arboris application using Docker Compose. It covers the structure, configuration, and orchestration of backend, frontend, and supporting services using Docker Compose, referencing the actual code and configuration files in the repository. 

This page is focused on the practical deployment process and the mapping between system components and their code/configuration representations. For information about production environment best practices, see [Environment Configuration for Production](#6.2). For details on database backend selection and migration, see [Database Configuration and Migration](#6.3). For a general overview of deployment strategies, see [Deployment Options](#2.3).

---

## Purpose and Scope

- **Purpose:**  
  To enable operators and developers to deploy Arboris in a reproducible, maintainable, and scalable way using Docker Compose, with clear mapping to the codebase and configuration files.

- **Scope:**  
  - Docker Compose file structure and orchestration
  - Environment variable management
  - Service configuration (backend, frontend, database, vector DB)
  - Profiles for SQLite, MySQL, and external database usage
  - Data persistence and storage mapping

**Sources:**  
- [README.md:62-95]()
- [deploy/docker-compose.yml]()
- [deploy/docker-compose.env.example]()
- [.dockerignore:27-39]()

---

## System Overview: Docker Compose in Arboris

Arboris uses Docker Compose to orchestrate multiple services required for the application, including:

- Backend API (FastAPI)
- Frontend (Vue.js)
- Relational Database (SQLite or MySQL)
- Vector Database (LibSQL)
- Optional: SMTP, OAuth, and LLM API integrations

### Diagram: "Arboris Docker Compose Service Orchestration"

```mermaid
graph TB
    "docker-compose.yml"["docker-compose.yml"]
    "BackendService"["backend (FastAPI)"]
    "FrontendService"["frontend (Vue.js)"]
    "RelationalDB"["db (SQLite/MySQL)"]
    "VectorDB"["vectordb (LibSQL)"]
    "PersistentVolume"["persistent storage (Docker volume)"]
    "EnvFile"[".env / .env.example"]

    "docker-compose.yml" -- "defines" --> "BackendService"
    "docker-compose.yml" -- "defines" --> "FrontendService"
    "docker-compose.yml" -- "defines" --> "RelationalDB"
    "docker-compose.yml" -- "defines" --> "VectorDB"
    "BackendService" -- "mounts" --> "PersistentVolume"
    "RelationalDB" -- "mounts" --> "PersistentVolume"
    "EnvFile" -- "configures" --> "docker-compose.yml"
    "EnvFile" -- "configures" --> "BackendService"
    "EnvFile" -- "configures" --> "FrontendService"
    "EnvFile" -- "configures" --> "RelationalDB"
    "EnvFile" -- "configures" --> "VectorDB"
```

**Sources:**  
- [deploy/docker-compose.yml]()
- [deploy/docker-compose.env.example]()
- [README.md:62-95]()

---

## Key Files and Their Roles

| File Path                        | Purpose                                                                 |
|-----------------------------------|-------------------------------------------------------------------------|
| `deploy/docker-compose.yml`       | Main Docker Compose configuration, defines all services and volumes      |
| `deploy/docker-compose.env.example` | Example environment variable file for Compose, to be copied/edited      |
| `.env` / `.env.example`           | Root environment variable file, referenced by Compose and services       |
| `.dockerignore`                   | Excludes files from Docker build context                                |

**Sources:**  
- [deploy/docker-compose.yml]()
- [deploy/docker-compose.env.example]()
- [.dockerignore:27-39]()
- [README.md:62-95]()

---

## Environment Variable Management

Environment variables are the primary mechanism for configuring Arboris deployments. The `.env.example` file provides a template. Operators should copy this to `.env` and fill in required values.

### Example: Required Environment Variables

| Variable Name         | Required | Description                                  |
|----------------------|----------|----------------------------------------------|
| `SECRET_KEY`         | Yes      | JWT encryption key for backend               |
| `OPENAI_API_KEY`     | Yes      | API key for LLM integration                  |
| `ADMIN_DEFAULT_PASSWORD` | Yes  | Initial admin password                       |
| `DB_PROVIDER`        | No       | `sqlite` (default) or `mysql`                |
| `SQLITE_STORAGE_SOURCE` | No    | Path for SQLite file storage                 |
| `MYSQL_USER`/`MYSQL_PASSWORD`/`MYSQL_DATABASE`/`MYSQL_HOST` | If using MySQL | MySQL connection details |
| `SMTP_SERVER`        | If using email | SMTP server for email verification      |

**Sources:**  
- [deploy/docker-compose.env.example]()
- [README.md:99-115]()

---

## Deployment Scenarios

Arboris supports several deployment scenarios via Docker Compose profiles and environment variables:

### 1. Default: SQLite (No External Database)

- No external database required.
- Data is stored in a Docker volume or mapped directory.
- Start with:

  ```
  docker compose up -d
  ```

### 2. MySQL (Bundled with Compose)

- Set `DB_PROVIDER=mysql` in `.env`.
- Use Compose profile to start MySQL container:

  ```
  DB_PROVIDER=mysql docker compose --profile mysql up -d
  ```

### 3. External MySQL

- Set `DB_PROVIDER=mysql` and provide external MySQL connection details in `.env`.
- Start as usual:

  ```
  DB_PROVIDER=mysql docker compose up -d
  ```

**Sources:**  
- [README.md:81-95]()
- [deploy/docker-compose.yml]()
- [deploy/docker-compose.env.example]()

---

## Diagram: "Mapping Docker Compose Services to Code Entities"

This diagram shows how each Docker Compose service maps to code directories and key files.

```mermaid
flowchart TD
    "docker-compose.yml"["docker-compose.yml"]
    "backend_service"["service: backend"]
    "frontend_service"["service: frontend"]
    "mysql_service"["service: mysql"]
    "libsql_service"["service: libsql"]
    "BackendCode"["backend/"]
    "FrontendCode"["frontend/"]
    "BackendEnv"["backend/.env"]
    "FrontendEnv"["frontend/.env"]
    "BackendDockerfile"["deploy/Dockerfile"]
    "FrontendDockerfile"["deploy/Dockerfile"]
    "BackendMain"["backend/app/main.py"]
    "FrontendDist"["frontend/dist/"]

    "docker-compose.yml" -- "defines" --> "backend_service"
    "docker-compose.yml" -- "defines" --> "frontend_service"
    "docker-compose.yml" -- "defines" --> "mysql_service"
    "docker-compose.yml" -- "defines" --> "libsql_service"
    "backend_service" -- "builds from" --> "BackendCode"
    "backend_service" -- "uses" --> "BackendEnv"
    "backend_service" -- "uses" --> "BackendDockerfile"
    "backend_service" -- "runs" --> "BackendMain"
    "frontend_service" -- "builds from" --> "FrontendCode"
    "frontend_service" -- "uses" --> "FrontendEnv"
    "frontend_service" -- "uses" --> "FrontendDockerfile"
    "frontend_service" -- "serves" --> "FrontendDist"
```

**Sources:**  
- [deploy/docker-compose.yml]()
- [deploy/Dockerfile]()
- [backend/app/main.py]()
- [frontend/dist/]()

---

## Data Persistence and Storage

- **SQLite:**  
  By default, SQLite database files are stored in a Docker volume or a mapped directory, as specified by `SQLITE_STORAGE_SOURCE` in `.env`. This ensures data persists across container restarts.

- **MySQL:**  
  When using MySQL, data is stored in a Docker-managed volume or can be mapped to a host directory for backup and migration.

- **Uploads and Static Files:**  
  Directories such as `uploads/`, `media/`, and `static/files/` are excluded from the Docker build context by `.dockerignore` but should be mapped as volumes if persistent user uploads are required.

**Sources:**  
- [deploy/docker-compose.yml]()
- [.dockerignore:96-99]()
- [README.md:113-115]()

---

## Example: Minimal Deployment Workflow

1. **Copy and Edit Environment File:**
   ```bash
   cp .env.example .env
   # Edit .env to set SECRET_KEY, OPENAI_API_KEY, ADMIN_DEFAULT_PASSWORD, etc.
   ```

2. **Start Services:**
   ```bash
   docker compose up -d
   # or for MySQL:
   DB_PROVIDER=mysql docker compose --profile mysql up -d
   ```

3. **Access Application:**
   - Open `http://localhost:<frontend_port>` in your browser.

**Sources:**  
- [README.md:62-79]()

---

## Advanced: Customizing Compose for Production

- Use `deploy/docker-compose.env.example` as a template for production-specific environment variables.
- Map volumes for database and uploads to host directories for backup and disaster recovery.
- Use Compose overrides or profiles to enable/disable services as needed.

**Sources:**  
- [deploy/docker-compose.env.example]()
- [deploy/docker-compose.yml]()
- [README.md:113-115]()

---

## Diagram: "End-to-End Deployment Flow (Operator to Running Services)"

```mermaid
graph LR
    "Operator"["Operator"]
    "EnvFile"[".env"]
    "DockerComposeYML"["deploy/docker-compose.yml"]
    "Dockerfile"["deploy/Dockerfile"]
    "BackendImage"["backend image"]
    "FrontendImage"["frontend image"]
    "BackendContainer"["backend container"]
    "FrontendContainer"["frontend container"]
    "DBContainer"["db container"]
    "VectorDBContainer"["vectordb container"]

    "Operator" -- "edits" --> "EnvFile"
    "EnvFile" -- "configures" --> "DockerComposeYML"
    "DockerComposeYML" -- "references" --> "Dockerfile"
    "Dockerfile" -- "builds" --> "BackendImage"
    "Dockerfile" -- "builds" --> "FrontendImage"
    "DockerComposeYML" -- "runs" --> "BackendContainer"
    "DockerComposeYML" -- "runs" --> "FrontendContainer"
    "DockerComposeYML" -- "runs" --> "DBContainer"
    "DockerComposeYML" -- "runs" --> "VectorDBContainer"
    "BackendImage" -- "used by" --> "BackendContainer"
    "FrontendImage" -- "used by" --> "FrontendContainer"
```

**Sources:**  
- [deploy/docker-compose.yml]()
- [deploy/Dockerfile]()
- [README.md:62-95]()

---

## Troubleshooting and Common Questions

- **Docker not installed:**  
  Install Docker Desktop (Windows/Mac) or Docker Engine (Linux).

- **Environment variables not loaded:**  
  Ensure `.env` is present and correctly filled.

- **Data not persisting:**  
  Check volume mappings in `docker-compose.yml` and `SQLITE_STORAGE_SOURCE` or MySQL volume settings.

- **API Key security:**  
  API keys are only stored in `.env` and not exposed to the frontend.

**Sources:**  
- [README.md:120-125]()

---

## Summary

Docker Compose provides a unified, reproducible way to deploy Arboris and its dependencies. The deployment process is controlled by a small set of configuration files, with clear mapping to code and persistent storage. For further customization, see related deployment and configuration documentation.

**Sources:**  
- [README.md]()
- [deploy/docker-compose.yml]()
- [deploy/docker-compose.env.example]()
- [.dockerignore]()

---

# Page: Environment Configuration for Production

# Environment Configuration for Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/core/config.py
- backend/app/core/security.py

</details>



This document describes how to configure Arboris for secure, reliable, and maintainable production deployments. It covers the use of environment variables, secrets management, and best practices for production settings. The focus is on the backend system, including how configuration is loaded, validated, and propagated to all major components.

For information about general configuration options and development setup, see [Configuration Guide](#2.2) and [Development Environment Setup](#5.1). For database-specific configuration and migration, see [Database Configuration and Migration](#6.3).

---

## Purpose and Scope

- **Purpose:**  
  To provide a reference for operators and administrators on how to securely and correctly configure Arboris in a production environment, with emphasis on secrets, environment variables, and security-sensitive settings.

- **Scope:**  
  - Environment variable usage and management
  - Secure secrets handling
  - Production-specific configuration recommendations
  - How configuration is loaded and accessed in code

---

## Overview: Configuration Flow in Production

The Arboris backend loads all configuration from environment variables, typically defined in a `.env` file. These variables are parsed and validated by the `Settings` class in `core/config.py`. The configuration is then made available to all backend components, including database, authentication, LLM integration, email, and vector database.

### Diagram: Environment Variable Propagation

```mermaid
graph TD
    EnvFile[".env/.env.example"]
    Settings["Settings (core/config.py:Settings)"]
    FastAPIApp["main.py (FastAPI app)"]
    DB["db/session.py"]
    Security["core/security.py"]
    LLM["api/routers/llm_config.py"]
    Email["SMTP (via core/config.py)"]
    VectorDB["Vector DB (libsql, via core/config.py)"]
    OAuth["Linux.do OAuth (via core/config.py)"]

    EnvFile --> Settings
    Settings --> FastAPIApp
    Settings --> DB
    Settings --> Security
    Settings --> LLM
    Settings --> Email
    Settings --> VectorDB
    Settings --> OAuth
```
Sources:  
- [backend/.env.example:1-50]()
- [backend/app/core/config.py:10-262]()

---

## Key Production Environment Variables

The following table summarizes the most important environment variables for production deployments. All variables should be set in the `.env` file or injected via the container/orchestration environment.

| Variable Name                | Description                                      | Required | Example / Recommendation                |
|------------------------------|--------------------------------------------------|----------|------------------------------------------|
| `SECRET_KEY`                 | JWT signing key (must be random & secret)        | Yes      | Use a long, random string                |
| `ENVIRONMENT`                | Environment label (`production` recommended)     | Yes      | `production`                             |
| `DEBUG`                      | Debug mode (should be `false` in production)     | Yes      | `false`                                  |
| `LOGGING_LEVEL`              | Logging verbosity                                | Yes      | `INFO` or `WARNING`                      |
| `DB_PROVIDER`                | Database type (`mysql` or `sqlite`)              | Yes      | `mysql` (recommended for production)     |
| `MYSQL_*` / `SQLITE_DB_PATH` | Database connection details                      | Yes      | Set according to your DB backend         |
| `ADMIN_DEFAULT_*`            | Initial admin credentials                        | Yes      | Change defaults before deployment        |
| `OPENAI_API_KEY`             | LLM API key                                      | Yes      | Set to your provider's key               |
| `SMTP_*`                     | SMTP server for email                            | Yes      | Use a production mail server             |
| `ALLOW_USER_REGISTRATION`    | Allow public registration                        | As needed| `false` for closed systems               |
| `ENABLE_LINUXDO_LOGIN`       | Enable Linux.do OAuth                            | As needed| `true` or `false`                        |
| `LINUXDO_*`                  | Linux.do OAuth credentials                       | If used  | Set to real OAuth values                 |
| `VECTOR_DB_URL`              | Vector DB connection string                      | If used  | Set for RAG features                     |

**Note:**  
Never use default or example values for secrets in production. Always generate strong, unique values for `SECRET_KEY`, admin passwords, and API keys.

Sources:  
- [backend/.env.example:1-50]()
- [backend/app/core/config.py:10-262]()

---

## Secure Secrets Management

### Recommendations

- **Do not commit secrets to version control.**  
  The `.env` file should be excluded from git and only `.env.example` should be tracked.

- **Inject secrets via environment variables** in your deployment platform (e.g., Docker secrets, Kubernetes secrets, CI/CD environment).

- **Rotate secrets** periodically and after any suspected compromise.

- **Set strong initial admin credentials** using `ADMIN_DEFAULT_USERNAME`, `ADMIN_DEFAULT_PASSWORD`, and `ADMIN_DEFAULT_EMAIL`. Change these after first login.

### Example: Secure `.env` File

```ini
SECRET_KEY=replace_with_a_long_random_string
ENVIRONMENT=production
DEBUG=false
LOGGING_LEVEL=INFO
DB_PROVIDER=mysql
MYSQL_HOST=prod-db.example.com
MYSQL_PORT=3306
MYSQL_USER=arboris
MYSQL_PASSWORD=strong_db_password
MYSQL_DATABASE=arboris
ADMIN_DEFAULT_USERNAME=admin
ADMIN_DEFAULT_PASSWORD=change_this_immediately
ADMIN_DEFAULT_EMAIL=admin@yourdomain.com
OPENAI_API_KEY=your_openai_key
SMTP_SERVER=smtp.yourdomain.com
SMTP_PORT=465
SMTP_USERNAME=mailer@yourdomain.com
SMTP_PASSWORD=strong_smtp_password
EMAIL_FROM=Arboris System
ALLOW_USER_REGISTRATION=false
ENABLE_LINUXDO_LOGIN=true
LINUXDO_CLIENT_ID=your_client_id
LINUXDO_CLIENT_SECRET=your_client_secret
LINUXDO_REDIRECT_URI=https://yourdomain.com/api/auth/linuxdo/register
LINUXDO_AUTH_URL=https://connect.linux.do/oauth2/authorize
LINUXDO_TOKEN_URL=https://connect.linux.do/oauth2/token
LINUXDO_USER_INFO_URL=https://connect.linux.do/api/user
VECTOR_DB_URL=libsql://vector-db:port
VECTOR_DB_AUTH_TOKEN=your_vector_db_token
```

Sources:  
- [backend/.env.example:1-50]()

---

## How Configuration is Loaded and Used

### Code Entity Mapping

- The `Settings` class in `core/config.py` is the single source of truth for all configuration.
- It loads values from `.env` files and environment variables, validates them, and exposes them as attributes.
- The `settings` object is imported and used throughout the backend for all configuration access.

#### Diagram: Code Entities Consuming Configuration

```mermaid
flowchart TD
    EnvFile[".env"]
    SettingsClass["Settings (core/config.py:Settings)"]
    get_settings["get_settings() (core/config.py:256-258)"]
    settingsObj["settings (core/config.py:261)"]
    Security["core/security.py (uses settings.secret_key, settings.jwt_algorithm, etc)"]
    DBSession["db/session.py (uses settings.sqlalchemy_database_uri)"]
    LLMRouter["api/routers/llm_config.py (uses settings.openai_api_key, etc)"]
    Email["SMTP (uses settings.smtp_server, etc)"]
    OAuth["Linux.do OAuth (uses settings.linuxdo_client_id, etc)"]

    EnvFile --> SettingsClass
    SettingsClass --> get_settings
    get_settings --> settingsObj
    settingsObj --> Security
    settingsObj --> DBSession
    settingsObj --> LLMRouter
    settingsObj --> Email
    settingsObj --> OAuth
```
Sources:  
- [backend/app/core/config.py:10-262]()
- [backend/app/core/security.py:8-59]()

---

## Production-Specific Configuration Guidelines

### 1. Set `ENVIRONMENT=production` and `DEBUG=false`
- Disables debug features and enables production optimizations.

### 2. Use Strong, Unique Secrets
- Set `SECRET_KEY` to a long, random value.
- Change all default admin credentials before first use.

### 3. Use a Production-Grade Database
- Prefer `DB_PROVIDER=mysql` for production.
- Set all `MYSQL_*` variables to point to your production database.
- For SQLite, ensure the database file is on persistent, secure storage.

### 4. Configure Logging
- Set `LOGGING_LEVEL` to `INFO` or `WARNING` to reduce log noise.

### 5. Secure Email and OAuth Integrations
- Use production SMTP credentials.
- If enabling OAuth, set all `LINUXDO_*` variables to real values.

### 6. Restrict User Registration if Needed
- Set `ALLOW_USER_REGISTRATION=false` for closed deployments.

### 7. Vector Database (RAG) Configuration
- Set `VECTOR_DB_URL` and `VECTOR_DB_AUTH_TOKEN` if using retrieval-augmented generation features.

### 8. Validate All Configuration Before Deployment
- The `Settings` class performs validation and will raise errors for invalid or missing values.

#### Table: Validation and Normalization in `Settings`

| Field Name                | Validation/Normalization Logic                                      | Reference                |
|---------------------------|---------------------------------------------------------------------|--------------------------|
| `db_provider`             | Must be `mysql` or `sqlite` (case-insensitive)                     | [core/config.py:187-193]()|
| `logging_level`           | Must be one of `CRITICAL/ERROR/WARNING/INFO/DEBUG/NOTSET`           | [core/config.py:202-209]()|
| `embedding_provider`      | Must be `openai` or `ollama`                                       | [core/config.py:194-200]()|
| `database_url`            | Stripped and used as-is if provided                                | [core/config.py:182-186]()|

Sources:  
- [backend/app/core/config.py:10-262]()

---

## Example: Secure Production Configuration Flow

```mermaid
sequenceDiagram
    participant Operator as "Operator"
    participant EnvFile as ".env"
    participant Settings as "Settings (core/config.py)"
    participant FastAPI as "FastAPI App"
    participant DB as "db/session.py"
    participant Security as "core/security.py"
    participant LLM as "api/routers/llm_config.py"

    Operator->>EnvFile: Set production environment variables
    EnvFile->>Settings: Load and validate variables
    Settings->>FastAPI: Provide config via settings object
    Settings->>DB: Provide DB URI and credentials
    Settings->>Security: Provide JWT secrets and expiry
    Settings->>LLM: Provide LLM API keys and endpoints
    FastAPI->>DB: Connect using provided URI
    FastAPI->>Security: Use JWT config for auth
    FastAPI->>LLM: Use LLM config for AI features
```
Sources:  
- [backend/app/core/config.py:10-262]()
- [backend/app/core/security.py:8-59]()

---

## Summary

- All production configuration is managed via environment variables, loaded and validated by the `Settings` class.
- Secrets and sensitive values must never be committed to version control.
- Use strong, unique values for all secrets and credentials.
- Validate configuration before deploying to production.
- The configuration system is designed to propagate settings to all backend components in a consistent and secure manner.

For further details on configuration options, see [Configuration Guide](#2.2). For database-specific setup, see [Database Configuration and Migration](#6.3).

---

**Sources:**  
- [backend/.env.example:1-50]()
- [backend/app/core/config.py:10-262]()
- [backend/app/core/security.py:8-59]()

---

# Page: Database Configuration and Migration

# Database Configuration and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/config.py
- backend/app/db/init_db.py
- backend/app/db/session.py

</details>



This document explains how Arboris configures its database backend, supports switching between SQLite and MySQL, and manages database initialization and migration. It covers the relevant configuration options, environment variables, and the initialization process that ensures the database schema and default data are set up correctly.

For details on the database schema and ORM models, see [Database Design](#3.3). For information about session management and database access patterns, see [Session Management](#4.2.2).

---

## Purpose and Scope

This page covers:

- How to configure Arboris to use either SQLite or MySQL as its primary database.
- The environment variables and configuration fields that control database selection and connection.
- The initialization and migration process, including schema creation and default data loading.
- The code entities responsible for database configuration and setup.

This page does **not** cover:

- The structure of database models and tables ([Database Models](#4.2.1)).
- The details of database session management ([Session Management](#4.2.2)).
- Vector database configuration (see [Configuration Guide](#2.2) for vector DB options).

---

## Database Backend Selection and Configuration

Arboris supports two database backends: SQLite and MySQL. The backend is selected and configured via environment variables, which are loaded and validated by the `Settings` class in `core/config.py`.

### Key Configuration Options

| Setting / Env Variable      | Description                                 | Example Value                | Location in Code                |
|----------------------------|---------------------------------------------|------------------------------|----------------------------------|
| `DB_PROVIDER`              | Database type: `mysql` or `sqlite`          | `mysql`                      | `core/config.py` (line 48)       |
| `DATABASE_URL`             | Full SQLAlchemy connection string (optional)| `mysql+asyncmy://...`        | `core/config.py` (line 43)       |
| `MYSQL_HOST`               | MySQL host                                  | `localhost`                  | `core/config.py` (line 53)       |
| `MYSQL_PORT`               | MySQL port                                  | `3306`                       | `core/config.py` (line 54)       |
| `MYSQL_USER`               | MySQL username                              | `root`                       | `core/config.py` (line 55)       |
| `MYSQL_PASSWORD`           | MySQL password                              | `password`                   | `core/config.py` (line 56)       |
| `MYSQL_DATABASE`           | MySQL database name                         | `arboris`                    | `core/config.py` (line 57)       |

- If `DATABASE_URL` is set, it overrides all other database connection settings.
- If `DB_PROVIDER` is set to `sqlite`, Arboris uses a file-based SQLite database at `storage/arboris.db`.

#### Code Entity Mapping

- `Settings` class: Loads and validates all configuration ([core/config.py:10-262]()).
- `Settings.sqlalchemy_database_uri`: Constructs the SQLAlchemy connection string ([core/config.py:211-243]()).
- `settings.is_sqlite_backend`: Helper property to check backend type ([core/config.py:245-247]()).

**Sources:**  
[backend/app/core/config.py:10-262]()

---

### Diagram: Configuration Flow from Environment to SQLAlchemy Engine

```mermaid
flowchart TD
    "EnvFile[.env/.env.example]" -->|"Loaded by"| "Settings[core/config.py:Settings]"
    "Settings" -->|"Builds"| "sqlalchemy_database_uri[Settings.sqlalchemy_database_uri]"
    "sqlalchemy_database_uri" -->|"Used by"| "engine[db/session.py:engine]"
    "engine" -->|"Provides"| "AsyncSessionLocal[db/session.py:AsyncSessionLocal]"
```

**Sources:**  
[backend/app/core/config.py:10-262]()  
[backend/app/db/session.py:1-31]()

---

## Database Initialization and Migration Process

Arboris handles database initialization and basic migration tasks automatically at startup. The process is managed by the `init_db` function in `db/init_db.py`.

### Initialization Steps

1. **Ensure Database Exists**  
   - For SQLite: Ensures the database file and its parent directory exist.
   - For MySQL: Connects to the server and creates the database if it does not exist.

2. **Create All Tables**  
   - Uses SQLAlchemy's `Base.metadata.create_all` to create tables as defined by ORM models.

3. **Ensure Default Admin User**  
   - Checks if an admin user exists; if not, creates one using credentials from configuration.

4. **Sync System Config Defaults**  
   - Loads default system configuration values into the `SystemConfig` table if not present.

5. **Load Default Prompts**  
   - Loads prompt templates from the `prompts/` directory into the database if missing.

#### Code Entity Mapping

- `init_db`: Orchestrates the initialization ([db/init_db.py:20-71]()).
- `_ensure_database_exists`: Ensures the physical database exists ([db/init_db.py:73-107]()).
- `Base.metadata.create_all`: Creates tables ([db/init_db.py:26-27]()).
- `AsyncSessionLocal`: Provides DB session ([db/session.py:24]()).

### Diagram: Initialization Sequence

```mermaid
sequenceDiagram
    participant "init_db[db/init_db.py:init_db]"
    participant "engine[db/session.py:engine]"
    participant "AsyncSessionLocal[db/session.py:AsyncSessionLocal]"
    participant "Base[db/base.py:Base]"
    participant "User[models/User]"
    participant "SystemConfig[models/SystemConfig]"
    participant "Prompt[models/Prompt]"

    "init_db"->>"engine": "engine.begin()"
    "init_db"->>"Base": "Base.metadata.create_all"
    "init_db"->>"AsyncSessionLocal": "session = AsyncSessionLocal()"
    "init_db"->>"User": "Check/Create admin user"
    "init_db"->>"SystemConfig": "Sync config defaults"
    "init_db"->>"Prompt": "Load default prompts"
```

**Sources:**  
[backend/app/db/init_db.py:20-123]()  
[backend/app/db/session.py:1-31]()

---

## Switching Between SQLite and MySQL

Arboris can be switched between SQLite and MySQL by changing the `DB_PROVIDER` environment variable and related settings. The system automatically adapts connection parameters and initialization logic.

### Switching Steps

1. **Set `DB_PROVIDER`**  
   - Use `sqlite` for file-based local development, or `mysql` for production.

2. **Configure Connection Parameters**  
   - For MySQL, set `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_DATABASE`.
   - For SQLite, no additional parameters are needed.

3. **(Optional) Use `DATABASE_URL`**  
   - To override all other settings, provide a full SQLAlchemy connection string.

4. **Restart the Application**  
   - On startup, Arboris will detect the backend and initialize accordingly.

### Table: Backend Differences

| Backend   | Connection String Example                      | Storage Location           | Pooling Behavior         |
|-----------|-----------------------------------------------|----------------------------|--------------------------|
| SQLite    | `sqlite+aiosqlite:///storage/arboris.db`      | `storage/arboris.db`       | No connection pool       |
| MySQL     | `mysql+asyncmy://user:pass@host:port/dbname`  | External MySQL server      | Connection pool enabled  |

**Sources:**  
[backend/app/core/config.py:211-243]()  
[backend/app/db/session.py:8-20]()

---

### Diagram: Backend Selection Logic in Code

```mermaid
flowchart TD
    "Settings[core/config.py:Settings]" -->|"db_provider"| "is_sqlite_backend[Settings.is_sqlite_backend]"
    "is_sqlite_backend" -->|"Affects"| "engine_kwargs[db/session.py:engine_kwargs]"
    "engine_kwargs" -->|"Used by"| "engine[db/session.py:engine]"
    "engine" -->|"Used by"| "init_db[db/init_db.py:init_db]"
```

**Sources:**  
[backend/app/core/config.py:245-247]()  
[backend/app/db/session.py:8-21]()  
[backend/app/db/init_db.py:20-71]()

---

## Migration and Schema Evolution

Arboris does not use a dedicated migration tool (such as Alembic) by default. Instead, it relies on SQLAlchemy's `create_all` to ensure tables exist. This approach is suitable for initial deployments and simple schema changes, but for production systems with evolving schemas, integrating a migration tool is recommended.

- **Current Approach:**  
  - Tables are created if missing; existing tables are not altered automatically.
  - Manual intervention is required for destructive or complex schema changes.

- **Recommended for Production:**  
  - Use Alembic or a similar tool for versioned migrations if you plan to evolve the schema.

**Sources:**  
[backend/app/db/init_db.py:26-27]()

---

## Summary Table: Key Code Entities

| Code Entity                                 | Role                                              | File/Location                  |
|---------------------------------------------|---------------------------------------------------|-------------------------------|
| `Settings`                                  | Loads and validates all configuration             | `core/config.py` (class)      |
| `Settings.sqlalchemy_database_uri`           | Constructs SQLAlchemy connection string           | `core/config.py` (property)   |
| `settings.is_sqlite_backend`                 | Helper for backend type                           | `core/config.py` (property)   |
| `engine`                                    | SQLAlchemy async engine                           | `db/session.py`               |
| `AsyncSessionLocal`                         | Async session factory                             | `db/session.py`               |
| `init_db`                                   | Orchestrates DB initialization                    | `db/init_db.py`               |
| `_ensure_database_exists`                    | Ensures DB file or schema exists                  | `db/init_db.py`               |

**Sources:**  
[backend/app/core/config.py:10-262]()  
[backend/app/db/session.py:1-31]()  
[backend/app/db/init_db.py:1-123]()

---

## Summary

- Arboris supports both SQLite and MySQL, with backend selection and connection fully controlled by environment variables and the `Settings` class.
- Database initialization, including schema creation and default data loading, is handled automatically at startup by `init_db`.
- For advanced schema migrations, consider integrating a migration tool such as Alembic.

---

**Sources for this page:**  
[backend/app/core/config.py:10-262]()  
[backend/app/db/session.py:1-31]()  
[backend/app/db/init_db.py:1-123]()