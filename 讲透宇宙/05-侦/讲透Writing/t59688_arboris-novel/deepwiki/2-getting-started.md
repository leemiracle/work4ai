<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 2 Getting Started · fetched 2026-11-12 -->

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

