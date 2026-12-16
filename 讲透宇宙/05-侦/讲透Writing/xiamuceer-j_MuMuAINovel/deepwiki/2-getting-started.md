<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/logger.py
- backend/scripts/entrypoint.sh
- docker-compose.yml
- frontend/package.json

</details>



This page provides a quick start guide for setting up and running MuMuAINovel. It covers the prerequisites, deployment options, initial configuration, and verification steps needed to get the system operational.

For detailed deployment instructions, see [Installation and Deployment](#2.1). For comprehensive configuration options, see [Configuration](#2.2). For authentication setup, see [Authentication Setup](#2.3).

## Purpose and Scope

This guide walks through the minimal steps required to:
- Deploy MuMuAINovel using Docker Compose.
- Configure essential settings (database, AI provider, authentication).
- Verify the system is running correctly.
- Access the application and create your first project.

The guide assumes use of Docker Compose for deployment, which is the recommended approach for both development and production environments.

---

## Prerequisites

Before starting, ensure you have the following:

| Requirement | Description | Notes |
|------------|-------------|-------|
| **Docker** | Docker Engine 20.10+ | Required for containerized deployment [README.md:173]() |
| **Docker Compose** | Version 2.0+ | Included with Docker Desktop [README.md:173]() |
| **AI API Key** | At least one LLM provider | OpenAI, Gemini, or Claude [README.md:174]() |
| **Port Availability** | Port 8000 (web) and 5432 (database) | Configurable in `.env` [backend/.env.example:13-25]() |
| **Hardware** | 2 Core CPU / 2GB RAM | Minimum requirements for personal use [README.md:136-141]() |

**Sources**: [README.md:134-175](), [backend/.env.example:13-25]()

---

## Quick Start Workflow

The following diagram illustrates the complete workflow from repository clone to first project creation:

### Deployment and Initialization Workflow

```mermaid
graph TB
    Start["User: Clone Repository"]
    
    subgraph "Phase 1: Setup Files"
        Clone["git clone MuMuAINovel"]
        CopyEnv["cp backend/.env.example .env"]
        EditEnv["Edit .env<br/>- POSTGRES_PASSWORD<br/>- OPENAI_API_KEY<br/>- LOCAL_AUTH_USERNAME/PASSWORD"]
        VerifyFiles["Verify Files Exist:<br/>- .env<br/>- docker-compose.yml<br/>- backend/scripts/init_postgres.sql"]
    end
    
    subgraph "Phase 2: Docker Deployment"
        Pull["docker pull mumujie/mumuainovel:latest<br/>(Recommended for beginners)"]
        Up["docker-compose up -d<br/>Starts services:<br/>- postgres<br/>- mumuainovel"]
        WaitDB["postgres: Run init_postgres.sql<br/>Install extensions"]
        WaitApp["mumuainovel: Run entrypoint.sh<br/>Execute migrations"]
        Ready["Services Ready<br/>postgres:5432<br/>mumuainovel:8000"]
    end
    
    subgraph "Phase 3: Verification"
        CheckLogs["docker-compose logs -f<br/>Check for Uvicorn startup"]
        CheckHealth["Check http://localhost:8000/health<br/>Healthcheck defined in docker-compose"]
        AccessUI["Open http://localhost:8000<br/>Login page loads"]
    end
    
    subgraph "Phase 4: First Use"
        Login["Login with LOCAL_AUTH credentials<br/>Defined in .env"]
        ConfigAPI["Navigate to Settings<br/>Test AI connection"]
        CreateProject["Create first project:<br/>- Wizard Mode<br/>- Inspiration Mode"]
    end
    
    Start --> Clone
    Clone --> CopyEnv
    CopyEnv --> EditEnv
    EditEnv --> VerifyFiles
    VerifyFiles --> Pull
    Pull --> Up
    Up --> WaitDB
    Up --> WaitApp
    WaitDB --> Ready
    WaitApp --> Ready
    Ready --> CheckLogs
    CheckLogs --> CheckHealth
    CheckHealth --> AccessUI
    AccessUI --> Login
    Login --> ConfigAPI
    ConfigAPI --> CreateProject
```

**Sources**: [README.md:178-197](), [README.md:207-212](), [docker-compose.yml:128-133](), [backend/scripts/entrypoint.sh:1-97]()

---

## Docker Compose Services

MuMuAINovel uses a two-container architecture managed by Docker Compose.

### Service Architecture Diagram

```mermaid
graph TB
    subgraph "Host System"
        EnvFile[".env file<br/>Shared configuration"]
        LogsDir["./logs/<br/>Application logs"]
        DataDir["postgres_data<br/>DB persistence"]
        InitScript["backend/scripts/init_postgres.sql<br/>DB Initialization"]
    end
    
    subgraph "Docker Compose Services"
        subgraph "mumuainovel-postgres [postgres:18-alpine]"
            PG["PostgreSQL Server<br/>Port: 5432"]
            PGEnv["Env Variables:<br/>- POSTGRES_DB<br/>- POSTGRES_USER<br/>- POSTGRES_PASSWORD"]
        end
        
        subgraph "mumuainovel [mumujie/mumuainovel:latest]"
            App["FastAPI Backend<br/>Port: 8000"]
            Entry["entrypoint.sh<br/>Wait for DB & Migrate"]
            Embed["Embedding Model<br/>Local resource"]
        end
    end
    
    subgraph "External AI Providers"
        OpenAI["OpenAI API"]
        Gemini["Gemini API"]
        Claude["Claude API"]
    end
    
    EnvFile -.-> PGEnv
    EnvFile -.-> App
    InitScript -.-> PG
    DataDir --- PG
    LogsDir --- App
    
    App -->|"DATABASE_URL"| PG
    App --> OpenAI
    App --> Gemini
    App --> Claude
    
    User["User Browser<br/>http://localhost:8000"] --> App
```

**Sources**: [docker-compose.yml:2-132](), [backend/scripts/entrypoint.sh:92-97]()

---

## Essential Configuration Files

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Entities"
        EnvExample["backend/.env.example<br/>Template file"]
        Env[".env<br/>Active configuration"]
        Compose["docker-compose.yml<br/>Container orchestration"]
        InitSQL["backend/scripts/init_postgres.sql<br/>PostgreSQL init script"]
    end
    
    subgraph "Key Config Groups in .env"
        DB_CFG["Database:<br/>POSTGRES_USER<br/>POSTGRES_PASSWORD<br/>DATABASE_URL"]
        AI_CFG["AI Service:<br/>OPENAI_API_KEY<br/>DEFAULT_MODEL<br/>DEFAULT_AI_PROVIDER"]
        AUTH_CFG["Auth:<br/>LOCAL_AUTH_ENABLED<br/>LOCAL_AUTH_USERNAME<br/>LOCAL_AUTH_PASSWORD"]
        SESSION_CFG["Session:<br/>SESSION_EXPIRE_MINUTES"]
    end
    
    EnvExample -- "Manual Copy" --> Env
    Env -- "Loaded by" --> Compose
    Env -- "Provides" --> DB_CFG
    Env -- "Provides" --> AI_CFG
    Env -- "Provides" --> AUTH_CFG
    Env -- "Provides" --> SESSION_CFG
    InitSQL -- "Mounted to" --> Compose
```

**Sources**: [backend/.env.example:1-125](), [docker-compose.yml:11-13]()

---

## Configuration Categories

### Required Configuration (Minimum to Start)

| Category | Variables | Purpose | Example |
|----------|-----------|---------|---------|
| **Database** | `POSTGRES_PASSWORD` | PostgreSQL connection security | `123456` [backend/.env.example:24]() |
| **AI Provider** | `OPENAI_API_KEY` | Primary LLM access | `sk-...` [backend/.env.example:62]() |
| **Default AI** | `DEFAULT_AI_PROVIDER` | Fallback provider | `openai` [backend/.env.example:66]() |
| **Authentication** | `LOCAL_AUTH_PASSWORD` | Default login password | `admin123` [backend/.env.example:87]() |

### Optional Configuration (Performance and Features)

| Category | Variables | Purpose | Default |
|----------|-----------|---------|---------|
| **Connection Pool** | `DATABASE_POOL_SIZE` | Database concurrency | `30` [docker-compose.yml:87]() |
| **LinuxDO OAuth** | `LINUXDO_CLIENT_ID` | Social login integration | `11111` [backend/.env.example:74]() |
| **Session** | `SESSION_EXPIRE_MINUTES` | Session lifetime | `120` [backend/.env.example:93]() |
| **Prompt Workshop** | `WORKSHOP_MODE` | Community prompt sharing | `client` [backend/.env.example:120]() |

---

## Deployment Steps

### Step 1: Clone Repository
```bash
git clone https://github.com/xiamuceer-j/MuMuAINovel.git
cd MuMuAINovel
```

### Step 2: Configure Environment
```bash
# Copy template
cp backend/.env.example .env

# Edit .env with your favorite editor (e.g., nano, vim)
# Ensure POSTGRES_PASSWORD and OPENAI_API_KEY are set
```

### Step 3: Start Services
```bash
# Using the recommended Docker Hub image
docker-compose up -d
```

### Step 4: Verify Deployment
```bash
# Check if containers are healthy
docker-compose ps

# Check logs for the backend startup
docker-compose logs -f mumuainovel
```

**Sources**: [README.md:178-197](), [docker-compose.yml:128-133]()

---

## Service Health Check Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Compose as "docker-compose"
    participant PG as "mumuainovel-postgres"
    participant App as "mumuainovel"
    
    User->>Compose: docker-compose up -d
    Compose->>PG: Start Container
    Compose->>App: Start Container (Depends on PG healthy)
    
    Note over PG: Running init_postgres.sql
    PG->>PG: Healthcheck (pg_isready)
    PG-->>Compose: Healthy
    
    Note over App: Running entrypoint.sh
    App->>App: Wait for DB (nc -z postgres 5432)
    App->>App: Run Alembic Migrations
    App->>App: Start Uvicorn (Port 8000)
    
    App->>App: Healthcheck (urllib.request /health)
    App-->>Compose: Healthy
    
    User->>App: Access http://localhost:8000
    App-->>User: Serve Application
```

**Sources**: [docker-compose.yml:17-22](), [docker-compose.yml:128-133](), [backend/scripts/entrypoint.sh:1-97]()

---

## First-Time Setup Tasks

### 1. Access the Application
Open your browser and navigate to: `http://localhost:8000`.

### 2. Login
Use the credentials defined in your `.env` file:
- **Username**: Value of `LOCAL_AUTH_USERNAME` (default: `admin`) [backend/.env.example:86]()
- **Password**: Value of `LOCAL_AUTH_PASSWORD` (default: `admin123`) [backend/.env.example:87]()

### 3. Configure API Settings
Navigate to the **Settings** page within the application to:
- Add or update API keys for OpenAI, Gemini, or Claude.
- Test the connection to ensure the backend can reach the AI providers.
- Select the default model for generation tasks.

### 4. Create Your First Project
You can start creating via:
- **Wizard Mode**: A structured flow for generating world-building, characters, and outlines [README.md:70]().
- **Inspiration Mode**: A conversational AI interface to brainstorm story ideas [README.md:114]().

---

## Data Persistence and Backup

MuMuAINovel persists data using Docker volumes and local directories.

| Data Type | Location | Notes |
|-----------|----------|-------|
| **Database** | `postgres_data` (Volume) | PostgreSQL data files [docker-compose.yml:138]() |
| **Logs** | `./logs` (Host Dir) | Application runtime logs [docker-compose.yml:64]() |
| **Covers** | `./storage/generated_covers` | AI generated book covers [docker-compose.yml:65]() |

**Sources**: [docker-compose.yml:137-140](), [backend/.env.example:41]()

---

## Next Steps

After completing the getting started guide:

1. **Detailed Configuration**: See [Configuration](#2.2) for comprehensive environment variable documentation.
2. **Authentication Options**: See [Authentication Setup](#2.3) for LinuxDO OAuth configuration.
3. **Architecture Overview**: See [System Architecture](#3.1) to understand the system design.
4. **Development Setup**: If you intend to contribute, see [Development Workflow](#9.2).

---

