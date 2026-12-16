# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- backend/.env.example
- backend/requirements.txt
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx
- images/1-1.png
- images/1.png
- images/2-1.png
- images/2.png
- images/3-1.png
- images/3.png
- images/4-1.png
- images/4.png

</details>



## Purpose and Scope

This document provides a high-level introduction to the MuMuAINovel system, covering its purpose, core capabilities, and architectural foundations. It serves as the starting point for understanding the codebase and should be read before diving into specific subsystems.

MuMuAINovel is an AI-powered novel creation assistant designed to help authors move from initial inspiration to a completed manuscript through a structured, AI-guided workflow. It orchestrates complex interactions between Large Language Models (LLMs), character relationship mapping, and plot analysis.

**Sources:** [README.md:1-15](), [README.md:110-127]()

## What is MuMuAINovel

MuMuAINovel is a full-stack application that transforms the novel-writing process into a collaborative experience between the author and AI. Unlike simple text editors, it maintains a deep understanding of the story's "World State," including character arcs, organizational hierarchies, and plot threads.

The application consists of:
- **FastAPI backend**: A high-performance Python backend serving REST APIs and real-time Server-Sent Events (SSE) for streaming AI responses [backend/requirements.txt:2-3]().
- **React frontend**: A modern, responsive interface built with TypeScript, Ant Design, and specialized components for visualization [frontend/package.json:20,25,41]().
- **PostgreSQL Database**: A production-grade database ensuring data integrity and multi-user isolation [README.md:75](), [backend/requirements.txt:7-9]().
- **AI Abstraction Layer**: A unified service for interacting with OpenAI, Gemini, Claude, and custom model providers [backend/.env.example:61-70]().

**Key Features:**
- **Intelligent Wizard**: Automated generation of world-building, characters, and outlines [README.md:70]().
- **Inspiration Mode**: A conversational interface for brainstorming story ideas [README.md:114]().
- **Character Management**: Visual tools for managing character relationships and organizational structures [README.md:71]().
- **Plot Analysis**: AI-driven analysis of chapter logic and semantic storage using ChromaDB [README.md:120-124](), [backend/requirements.txt:29-30]().
- **Multi-tenant Architecture**: Secure data isolation using PostgreSQL and session management [README.md:75](), [backend/.env.example:91-94]().

**Sources:** [README.md:67-77](), [backend/.env.example:10-15](), [backend/requirements.txt:1-43]()

## System Components

The following diagram bridges the Natural Language concepts (like "Novel Projects") to the Code Entity space (like `Project` models and `api/projects.py` routes).

**System Component Map**
```mermaid
graph TB
    subgraph "Frontend [frontend/src/]"
        App["App.tsx<br/>Router & Auth Guard"]
        ProjectList["pages/ProjectList.tsx<br/>Dashboard"]
        ProjectWizard["pages/ProjectWizardNew.tsx<br/>SSE Wizard"]
        Inspiration["pages/Inspiration.tsx<br/>Brainstorming UI"]
        WorldSetting["pages/WorldSetting.tsx<br/>World View UI"]
        
        subgraph "State & Services"
            Store["store/index.ts<br/>Zustand Store"]
            ProjectAPI["services/api/projectApi.ts"]
            WizardAPI["services/api/wizardStreamApi.ts"]
        end
    end
    
    subgraph "Backend [backend/app/]"
        Main["main.py<br/>FastAPI Entry"]
        
        subgraph "API Routers [api/]"
            AuthRoute["api/auth.py<br/>/api/auth"]
            WizardRoute["api/wizard_stream.py<br/>/api/wizard-stream"]
            ProjectRoute["api/projects.py<br/>/api/projects"]
            ChapterRoute["api/chapters.py<br/>/api/chapters"]
        end
        
        subgraph "Core Services [services/]"
            AIService["services/ai_service.py<br/>LLM Abstraction"]
            PromptService["services/prompt_service.py<br/>Template Engine"]
            CharacterService["services/auto_character_service.py"]
        end
        
        subgraph "Data Layer"
            DB["database.py<br/>get_db() Dependency"]
            Models["models/*.py<br/>SQLAlchemy Entities"]
            VectorDB["ChromaDB<br/>Semantic Memory"]
        end
    end
    
    subgraph "External"
        Postgres[("PostgreSQL<br/>mumuai_novel DB")]
        LLMs["AI Providers<br/>OpenAI/Gemini/Claude"]
    end
    
    ProjectList --> ProjectAPI
    ProjectWizard --> WizardAPI
    WorldSetting --> WizardAPI
    WizardAPI --> WizardRoute
    ProjectAPI --> ProjectRoute
    
    WizardRoute --> AIService
    ChapterRoute --> AIService
    AIService --> LLMs
    
    ProjectRoute --> DB
    DB --> Postgres
    DB -.-> Models
```
**Sources:** [frontend/src/pages/ProjectList.tsx:55-81](), [frontend/src/pages/WorldSetting.tsx:12-32](), [backend/.env.example:22-29](), [backend/requirements.txt:29-30]()

## Core Data Model

MuMuAINovel uses a structured relational model to maintain story consistency. The relationship between a project, its characters, and its chapters is central to the system's ability to provide context to the AI.

**Entity Relationship Overview**
```mermaid
erDiagram
    USER ||--o{ PROJECT : "owns"
    PROJECT ||--o{ CHARACTER : "contains"
    PROJECT ||--o{ CHAPTER : "contains"
    PROJECT ||--o{ OUTLINE : "has"
    CHARACTER ||--o{ CHARACTER_RELATIONSHIP : "source"
    CHARACTER ||--o{ CHARACTER_RELATIONSHIP : "target"
    CHAPTER ||--o{ CHAPTER_ANALYSIS : "analyzed_by"
    
    PROJECT {
        string id PK
        string title
        string world_time_period
        string world_location
        string world_rules
        json wizard_status
    }
    
    CHARACTER {
        string id PK
        string name
        string personality
        boolean is_organization
    }
    
    CHAPTER {
        string id PK
        int chapter_number
        string content
        string summary
    }
```
**Sources:** [README.md:67-77](), [frontend/src/pages/WorldSetting.tsx:24-29](), [frontend/src/pages/ProjectList.tsx:171-176]()

## AI Integration Architecture

The system uses a sophisticated abstraction layer to handle various AI providers and streaming responses. This allows the frontend to receive real-time updates while the backend manages prompt construction and model-specific logic.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Service Layer** | `AIService` | Handles API calls to OpenAI, Gemini, and Claude; manages retries and JSON parsing [backend/requirements.txt:18-19](). |
| **Prompt Factory** | `PromptService` | Injects project context (world-building, characters) into templates [frontend/src/pages/WorldSetting.tsx:50-51](). |
| **Streaming** | `wizard_stream.py` | Implements FastAPI streaming for real-time content delivery [frontend/src/pages/WorldSetting.tsx:50-51](). |
| **Memory System** | `ChromaDB` | Provides long-term memory via vector embeddings for plot analysis [backend/requirements.txt:29-30](). |

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept1["'Write Chapter 1'"]
        Concept2["'Regenerate World View'"]
    end
    
    subgraph "Code Entity Space"
        Route1["api/chapters.py<br/>generate_chapter()"]
        Route2["api/wizard_stream.py<br/>regenerateWorldBuildingStream()"]
        
        Svc["services/ai_service.py<br/>AIService.generate_text_stream()"]
        Prompt["services/prompt_service.py<br/>get_chapter_prompt()"]
    end
    
    Concept1 --> Route1
    Concept2 --> Route2
    Route1 --> Prompt
    Route2 --> Prompt
    Prompt --> Svc
    Svc --> Provider["OpenAI/Claude/Gemini"]
```
**Sources:** [backend/.env.example:61-70](), [frontend/src/pages/WorldSetting.tsx:50-84](), [backend/requirements.txt:18-22]()

## Technology Stack

### Backend
- **FastAPI**: Asynchronous web framework for high-concurrency SSE streaming [backend/requirements.txt:2]().
- **PostgreSQL**: Production-grade relational database [README.md:75]().
- **SQLAlchemy & Alembic**: Database ORM and migration tools [backend/requirements.txt:7,10]().
- **Transformers/Sentence-Transformers**: Local embedding models for semantic search and plot analysis [Dockerfile:82-89](), [backend/requirements.txt:33-36]().

### Frontend
- **React (Vite)**: Frontend framework and build tool [frontend/package.json:25,43]().
- **Ant Design**: UI component library [frontend/package.json:20]().
- **Zustand**: Lightweight state management [frontend/package.json:29]().
- **React Flow (@xyflow/react)**: Used for visualizing story relationships [frontend/package.json:19]().

### Deployment
- **Docker & Docker Compose**: Multi-stage builds supporting amd64/arm64 architectures [Dockerfile:1-10](), [README.md:176-197]().
- **PostgreSQL Container**: Configured with optimized memory settings (shared_buffers, etc.) [README.md:243-267]().

**Sources:** [README.md:5-9](), [frontend/package.json:1-30](), [Dockerfile:38-127](), [backend/requirements.txt:1-43]()

---

# Page: Getting Started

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

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-build.yml
- Dockerfile
- README.md
- backend/.env.example
- backend/app/logger.py
- backend/app/services/email_service.py
- backend/requirements.txt
- backend/scripts/entrypoint.sh
- docker-compose.yml
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx
- install-termux.sh

</details>



This page provides complete instructions for deploying MuMuAINovel in a production or development environment using Docker. It covers the containerized deployment process, service orchestration, database initialization, and essential operational commands.

For detailed environment variable configuration, see [Configuration](#2.2). For authentication setup (local accounts and LinuxDO OAuth), see [Authentication Setup](#2.3). For local development without Docker, see [Development Workflow](#9.2).

---

## Purpose and Scope

This document guides you through deploying MuMuAINovel using Docker Compose, which is the recommended deployment method for both production and development environments. The deployment includes:

- **PostgreSQL 18** database with performance tuning.
- **FastAPI backend** application with embedded React frontend.
- **Automatic database initialization** and Alembic migrations.
- **Volume management** for data persistence and model caching.
- **Health checking** and service dependencies.

**Sources**: [docker-compose.yml:1-141](), [Dockerfile:1-127](), [README.md:169-197]()

---

## Prerequisites

Before deploying MuMuAINovel, ensure the following requirements are met:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Docker | 20.10+ | Container runtime |
| Docker Compose | 2.0+ | Service orchestration |
| Available Memory | 2GB+ | Minimum for personal use [README.md:136-144]() |
| Storage | 10GB+ | Database, logs, and models [README.md:142-142]() |
| AI Service API Key | N/A | OpenAI, Gemini, or Claude [README.md:174-174]() |

**Recommended Configuration**: 4-core CPU and 8GB RAM for small teams. [README.md:145-153]()

---

## Quick Start with Docker Compose

### Deployment Architecture

```mermaid
graph TB
    subgraph "Host System"
        DockerEngine["Docker Engine"]
        
        subgraph "Docker Network: ai-story-network"
            PostgresContainer["[postgres]<br/>Image: postgres:18-alpine<br/>Port: 5432"]
            AppContainer["[mumuainovel]<br/>Image: mumujie/mumuainovel:latest<br/>Port: 8000"]
        end
        
        subgraph "Volumes (Host-Mounted)"
            PostgresData["postgres_data<br/>/var/lib/postgresql"]
            LogsDir["./logs<br/>/app/logs"]
            EnvFile[".env<br/>/app/.env"]
            CoversDir["./storage/generated_covers<br/>/app/backend/storage/generated_covers"]
        end
        
        subgraph "Network Ports"
            Port8000["Host:8000 → Container:8000"]
        end
    end
    
    subgraph "External Services"
        Browser["Web Browser<br/>http://localhost:8000"]
        AIProviders["AI Services<br/>OpenAI/Gemini/Claude"]
        LinuxDO["LinuxDO OAuth<br/>(optional)"]
    end
    
    DockerEngine --> PostgresContainer
    DockerEngine --> AppContainer
    
    PostgresContainer --> PostgresData
    AppContainer --> LogsDir
    AppContainer --> EnvFile
    AppContainer --> CoversDir
    
    AppContainer --> Port8000
    Port8000 --> Browser
    
    AppContainer -- "SQLAlchemy AsyncSession" --> PostgresContainer
    AppContainer -- "AIService" --> AIProviders
    AppContainer -- "OAuth" --> LinuxDO
    
    EnvFile -. "Settings" .-> AppContainer
```

**Sources**: [docker-compose.yml:1-141](), [Dockerfile:102-106](), [README.md:218-280]()

---

### Step 1: Clone the Repository

```bash
git clone https://github.com/xiamuceer-j/MuMuAINovel.git
cd MuMuAINovel
```

---

### Step 2: Configure Environment Variables

Copy the example environment file and edit it with your configuration:

```bash
cp backend/.env.example .env
```

**Minimal Required Configuration**:

```bash
# PostgreSQL Database
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql+asyncpg://mumuai:your_secure_password@postgres:5432/mumuai_novel

# AI Service (at least one required)
OPENAI_API_KEY=sk-your-openai-key-here
DEFAULT_AI_PROVIDER=openai
DEFAULT_MODEL=gpt-4o-mini

# Local Authentication
LOCAL_AUTH_ENABLED=true
LOCAL_AUTH_USERNAME=admin
LOCAL_AUTH_PASSWORD=your_secure_password
```

**Sources**: [backend/.env.example:1-127](), [docker-compose.yml:6-15](), [docker-compose.yml:76-81]()

---

### Step 3: Verify Required Files

Ensure these files exist before starting:

```
MuMuAINovel/
├── .env                                    # Required: Environment configuration
├── docker-compose.yml                      # Required: Service orchestration
└── backend/
    └── scripts/
        ├── init_postgres.sql              # Required: Database initialization
        └── entrypoint.sh                  # Required: Startup logic
```

The initialization script `init_postgres.sql` is automatically mounted to `/docker-entrypoint-initdb.d/init.sql` and executed on first database startup. [docker-compose.yml:13-13]()

---

### Step 4: Start Services

```bash
docker-compose up -d
```

This command:
1. Creates the `ai-story-network` bridge network. [docker-compose.yml:142-144]()
2. Starts the `postgres` container and waits for the `pg_isready` healthcheck. [docker-compose.yml:17-22]()
3. Starts the `mumuainovel` container. [docker-compose.yml:52-57]()
4. Runs the `entrypoint.sh` script inside the app container to wait for DB and run Alembic migrations. [backend/scripts/entrypoint.sh:37-84]()

---

### Step 5: Verify Deployment

```bash
# Check service status
docker-compose ps

# View logs (follow mode)
docker-compose logs -f mumuainovel
```

**Expected Output**:
- `mumuainovel` container: `✅ 数据库迁移成功` and `Uvicorn running on http://0.0.0.0:8000`. [backend/scripts/entrypoint.sh:79-97]()

---

## Service Architecture

### Docker Build Process

MuMuAINovel uses a multi-stage Dockerfile to minimize image size and handle complex dependencies.

```mermaid
graph TD
    subgraph "Stage 1: frontend-builder"
        NPM["npm install"] --> Build["npm run build"]
        Build --> Dist["/frontend/dist"]
    end
    
    subgraph "Stage 2: final-image"
        Base["python:3.11-slim"] --> SysDeps["apt-get install gcc/psql-client/netcat"]
        SysDeps --> PyDeps["pip install requirements.txt"]
        PyDeps --> ModelDL["Pre-download Embedding Model"]
        ModelDL --> CopyCode["Copy backend/"]
        Dist -- "COPY --from" --> Static["/app/static"]
        CopyCode --> Entry["ENTRYPOINT entrypoint.sh"]
    end
```

**Key Build Steps**:
- **Embedding Model**: The model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` is pre-downloaded during build to `/app/embedding` to support offline runtime. [Dockerfile:74-89]()
- **Frontend Integration**: Vite is configured to output to `dist`, which is then copied to `/app/static` in the final image. [Dockerfile:31-35](), [Dockerfile:94-95]()
- **Offline Mode**: Environment variables `TRANSFORMERS_OFFLINE=1`, `HF_DATASETS_OFFLINE=1`, and `HF_HUB_OFFLINE=1` are set to prevent runtime network calls for models. [Dockerfile:118-120]()

**Sources**: [Dockerfile:8-35](), [Dockerfile:38-127]()

---

## Database Initialization and Migration

### entrypoint.sh Workflow

The `entrypoint.sh` script is the orchestrator for the application container's startup phase.

1.  **Wait for DB**: Uses `nc -z` to check the port and `psql` to verify the PostgreSQL service is fully ready to accept queries. [backend/scripts/entrypoint.sh:37-65]()
2.  **Alembic Migration**: Executes `alembic upgrade head` to ensure the schema is up to date before the app starts. [backend/scripts/entrypoint.sh:77-77]()
3.  **Start Uvicorn**: Launches the FastAPI application using `exec uvicorn` with the app entry point `app.main:app`. [backend/scripts/entrypoint.sh:92-97]()

**Sources**: [backend/scripts/entrypoint.sh:1-97]()

---

## Connection Pool Configuration

The application uses an optimized PostgreSQL connection pool configured via environment variables in `docker-compose.yml`.

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_POOL_SIZE` | 30 | Base connections in the pool |
| `DATABASE_MAX_OVERFLOW` | 20 | Additional connections allowed during peaks |
| `DATABASE_POOL_TIMEOUT` | 60 | Seconds to wait for a connection |
| `DATABASE_POOL_RECYCLE` | 1800 | Seconds before recycling a connection |
| `DATABASE_POOL_PRE_PING` | True | Verify connection health before use |

**Sources**: [docker-compose.yml:87-92]()

---

## Special Environment: Termux Deployment

For Android users, a dedicated shell script `install-termux.sh` is provided. This script handles:
1. **System Dependencies**: Installing `python`, `nodejs`, and `git` via `pkg`. [install-termux.sh:76-79]()
2. **Compatibility Patches**: Modifying `memory_service.py` and API files to handle missing `chromadb` or `sentence-transformers` on mobile architectures. [install-termux.sh:115-170]()
3. **SQLite Switch**: Automatically configuring `DATABASE_URL` to use `sqlite+aiosqlite` instead of PostgreSQL. [install-termux.sh:183-184]()

**Sources**: [install-termux.sh:1-200]()

---

## Common Operations

### Updating the Deployment
To update to the latest version while preserving data:
```bash
docker-compose pull
docker-compose up -d
```
The `entrypoint.sh` will automatically run `alembic upgrade head` to apply any new database schema changes. [backend/scripts/entrypoint.sh:77-77]()

### Data Persistence
MuMuAINovel persists data in the following locations:
- **PostgreSQL**: `postgres_data` volume. [docker-compose.yml:138-139]()
- **Covers**: `./storage/generated_covers` on host. [docker-compose.yml:65-65]()
- **Logs**: `./logs` on host. [docker-compose.yml:64-64]()

**Sources**: [docker-compose.yml:63-66](), [docker-compose.yml:11-13]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/api/auth.py
- backend/app/config.py
- backend/scripts/init_postgres.sql
- frontend/package.json

</details>



This page provides detailed documentation for configuring MuMuAINovel through environment variables, AI provider setup, and user-specific settings. Configuration occurs at two levels: system-wide defaults defined in `.env` files, and per-user settings stored in the database.

For information about deploying the application, see Installation and Deployment. For configuring authentication providers, see Authentication Setup. For runtime AI provider configuration through the UI, see MCP Plugin System.

## Configuration Architecture

MuMuAINovel uses a two-tier configuration system managed by the `Settings` class in `backend/app/config.py`. It leverages `pydantic-settings` for type-safe environment variable parsing and validation.

### Configuration Hierarchy Diagram

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env File<br/>System Defaults"]
        EnvVars["Environment Variables<br/>(Docker/Shell)"]
    end
    
    subgraph "Application Layer"
        ConfigModule["backend/app/config.py<br/>Settings Class<br/>(Pydantic BaseSettings)"]
        AppSettings["settings<br/>Global Instance"]
    end
    
    subgraph "Database Layer"
        SettingsTable["settings Table<br/>Per-User Records"]
        GlobalDB["_global_users_ DB<br/>Admin Settings"]
    end
    
    subgraph "Runtime"
        UserSettings["User-Specific Settings<br/>(API Provider, Model, etc)"]
        AIService["AIService Instance<br/>Per Request"]
    end
    
    EnvFile --> ConfigModule
    EnvVars --> ConfigModule
    ConfigModule --> AppSettings
    
    AppSettings --> SettingsTable
    AppSettings --> AIService
    
    GlobalDB -- "SMTP/Auth Overrides" --> AppSettings
    SettingsTable --> UserSettings
    UserSettings --> AIService
    
    note1["Priority:<br/>1. User DB Settings<br/>2. Admin Global Settings<br/>3. .env File<br/>4. Code Defaults"]
    
    style SettingsTable fill:#f9f9f9
    style UserSettings fill:#f9f9f9
    style AIService fill:#e8e8e8
```

**Sources:** [backend/app/config.py:24-138](), [backend/app/api/auth.py:125-168]()

### Configuration Loading Flow

The application initializes a global `settings` instance from `backend/app/config.py` during startup. For authentication and system emails, it additionally checks the global database for administrator-defined overrides via the `_get_auth_runtime_settings` function.

```mermaid
sequenceDiagram
    participant App as "FastAPI Application"
    participant Config as "app.config.settings"
    participant DB as "PostgreSQL / SQLite"
    participant AuthAPI as "auth.py<br/>_get_auth_runtime_settings()"
    
    Note over App,Config: Application Startup
    App->>Config: Load .env + Environment Variables
    Config->>Config: Validate with Pydantic BaseSettings
    Config-->>App: Global settings Instance
    
    Note over AuthAPI,DB: Runtime Auth/SMTP Config
    AuthAPI->>DB: SELECT FROM settings JOIN users WHERE is_admin=True
    alt Admin Settings Found
        DB-->>AuthAPI: Custom SMTP/Auth Config
        AuthAPI->>AuthAPI: Update runtime dict with DB values
    else No Admin Settings
        DB-->>AuthAPI: None
        AuthAPI->>AuthAPI: Use .env defaults from settings
    end
    AuthAPI-->>App: Final Runtime Configuration
```

**Sources:** [backend/app/config.py:130-138](), [backend/app/api/auth.py:125-168]()

## Environment Variables

All environment variables are defined in the `.env` file at the project root. The `backend/.env.example` file provides a template for these values.

### Required Configuration

| Variable | Description | Default/Example |
|----------|-------------|---------|
| `DATABASE_URL` | SQLAlchemy connection string | `postgresql+asyncpg://mumuai:123456@postgres:5432/mumuai_novel` |
| `OPENAI_API_KEY` | Primary AI service key | `your_openai_api_key_here` |
| `LOCAL_AUTH_PASSWORD` | Default admin password | `admin123` |

**Sources:** [backend/.env.example:28-87](), [backend/app/config.py:19-22]()

### Database and Connection Pool

MuMuAINovel is optimized for high concurrency (80-150 users) through specific PostgreSQL connection pool parameters defined in the `Settings` class.

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_POOL_SIZE` | `50` | Core number of persistent connections in the pool. |
| `DATABASE_MAX_OVERFLOW` | `30` | Maximum number of connections allowed beyond `pool_size`. |
| `DATABASE_POOL_TIMEOUT` | `90` | Seconds to wait before throwing an error when no connections are available. |
| `DATABASE_POOL_RECYCLE` | `1800` | Seconds after which a connection is automatically recycled (30 mins). |
| `DATABASE_POOL_PRE_PING` | `True` | Checks connection validity before use to prevent stale connection errors. |
| `DATABASE_SESSION_MAX_ACTIVE`| `50` | Threshold for warning about active session counts. |

**Sources:** [backend/app/config.py:47-62](), [README.md:154-162]()

### AI Service Configuration

The system supports multiple providers. Defaults are set in `.env` but can be overridden by users in the UI settings.

#### Default Provider Settings
```bash
DEFAULT_AI_PROVIDER=openai
DEFAULT_MODEL=gpt-4o-mini
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=32000
```

#### Provider-Specific Keys
- `OPENAI_API_KEY` / `OPENAI_BASE_URL`
- `GEMINI_API_KEY` / `GEMINI_BASE_URL`
- `ANTHROPIC_API_KEY` / `ANTHROPIC_BASE_URL`

**Sources:** [backend/.env.example:61-70](), [backend/app/config.py:70-79]()

### SMTP and Email Configuration

System emails for registration and verification are configured via SMTP. The `_get_auth_runtime_settings` function allows administrators to override these via the system settings UI.

| Variable | Default | Description |
|----------|---------|-------------|
| `SMTP_HOST` | `smtp.qq.com` | SMTP server address. |
| `SMTP_PORT` | `465` | SMTP server port. |
| `SMTP_USE_SSL` | `True` | Whether to use SSL for connection. |
| `EMAIL_AUTH_ENABLED` | `True` | Enables email-based login/registration. |
| `EMAIL_VERIFICATION_CODE_TTL_MINUTES` | `10` | Expiration time for email codes. |

**Sources:** [backend/.env.example:98-111](), [backend/app/api/auth.py:125-168](), [backend/app/config.py:110-123]()

## User Settings System

### Configuration Persistence Logic

When a user logs in or makes a request, the system retrieves their specific configuration. The `Settings` model (referenced in `auth.py`) stores per-user AI preferences and global system configurations.

```mermaid
graph LR
    User["User Request"] --> Auth["AuthMiddleware"]
    Auth --> GetID["Get user_id"]
    GetID --> QueryDB["SELECT FROM SettingsModel WHERE user_id = :uid"]
    QueryDB -- "Record Found" --> Apply["Apply User Settings"]
    QueryDB -- "Not Found" --> Env["Load Defaults from config.settings"]
    Apply --> AIService["Initialize AIService"]
    Env --> AIService
```

**Sources:** [backend/app/api/auth.py:143-168](), [backend/app/config.py:130-134]()

## Prompt Workshop Configuration

The Prompt Workshop (`提示词工坊`) can operate in two modes defined by `WORKSHOP_MODE` in `backend/app/config.py`:

1.  **Client Mode (`client`)**: The default mode for local deployments. It connects to a central cloud server (`WORKSHOP_CLOUD_URL`) to fetch community prompts.
2.  **Server Mode (`server`)**: Used only for the central authority (e.g., `mumuverse.space`).

Each instance generates a unique `INSTANCE_ID` via `get_or_create_instance_id()` which is stored in a `.instance_id` file to identify itself to the workshop cloud.

**Sources:** [backend/app/config.py:125-181](), [backend/.env.example:114-124]()

## Logging Configuration

MuMuAINovel uses a rotating file logger for production stability, configured within the `Settings` class.

| Variable | Default | Description |
|----------|---------|-------------|
| `LOG_LEVEL` | `INFO` | Logging threshold (DEBUG, INFO, WARNING, ERROR). |
| `LOG_TO_FILE` | `True` | Enables persistence to disk. |
| `LOG_MAX_BYTES` | `10485760` | Max size per log file (10MB). |
| `LOG_BACKUP_COUNT` | `30` | Number of old log files to keep. |

**Sources:** [backend/.env.example:39-43](), [backend/app/config.py:34-39]()

---

# Page: Authentication Setup

# Authentication Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/postgres/versions/20260424_1006_9a1b2c3d4e5f_expand_password_hash_length.py
- backend/alembic/sqlite/versions/20260424_1006_ab12cd34ef56_expand_password_hash_length.py
- backend/app/api/admin.py
- backend/app/api/auth.py
- backend/app/api/changelog.py
- backend/app/api/users.py
- backend/app/api/writing_styles.py
- backend/app/config.py
- backend/app/middleware/auth_middleware.py
- backend/app/security.py
- backend/app/services/oauth_service.py
- frontend/src/components/AnnouncementModal.tsx
- frontend/src/index.css
- frontend/src/pages/AuthCallback.tsx
- frontend/src/pages/Login.tsx
- frontend/src/pages/UserManagement.tsx

</details>



## Purpose and Scope

This page provides a technical guide to configuring authentication in MuMuAINovel. The system implements a multi-tier authentication architecture supporting **Local Username/Password**, **Email Verification Code (Login/Register)**, and **LinuxDO OAuth2**. It details the session management logic, database-backed user models, and the `AuthMiddleware` responsible for request validation and multi-user data isolation.

---

## Authentication System Overview

MuMuAINovel utilizes a flexible authentication stack managed by `user_manager.py` and `auth.py`. User identities are persisted in a PostgreSQL global users table, and sessions are maintained via secure signed session tokens.

### Key Components
- **Local Auth**: Traditional credential-based access enabled via `LOCAL_AUTH_ENABLED` [backend/app/config.py:101-101]().
- **Email Auth**: Passwordless login and registration using SMTP-based verification codes [backend/app/api/auth.py:63-82]().
- **OAuth2**: Integration with LinuxDO for third-party identity provider support [backend/app/api/auth.py:39-40]().
- **Middleware**: `AuthMiddleware` extracts identity from signed session cookies and injects it into `request.state` [backend/app/middleware/auth_middleware.py:14-15]().
- **Password Logic**: `PasswordManager` handles hashing and verification using `passlib` [backend/app/user_password.py]().

### Code-to-Entity Mapping
| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **User Data Model** | `class User(Base)` | [backend/app/models/user.py:10-45]() |
| **Auth Controller** | `router = APIRouter(prefix="/auth")` | [backend/app/api/auth.py:37-37]() |
| **OAuth Service** | `class LinuxDOOAuthService` | [backend/app/services/oauth_service.py:10-10]() |
| **Identity Injection** | `class AuthMiddleware` | [backend/app/middleware/auth_middleware.py:14-14]() |
| **Session Security** | `create_session_token` / `verify_session_token` | [backend/app/security.py]() |

```mermaid
graph TB
    subgraph "Frontend Space"
        Login["Login.tsx Component"]
        AuthCallback["AuthCallback.tsx Component"]
    end

    subgraph "Backend API Space"
        AuthRouter["auth.py Router"]
        AdminRouter["admin.py Router"]
    end

    subgraph "Logic & Data Space"
        UserManager["user_manager.py"]
        PasswordMgr["user_password.py"]
        OAuthSvc["LinuxDOOAuthService"]
        UserModel["UserModel (PostgreSQL)"]
    end

    Login -- "POST /api/auth/login" --> AuthRouter
    AuthRouter -- "verify" --> PasswordMgr
    AuthRouter -- "fetch/create" --> UserManager
    UserManager -- "persist" --> UserModel
    
    Login -- "OAuth Flow" --> OAuthSvc
    AuthCallback -- "GET /api/auth/current" --> AuthRouter
    
    AdminRouter -- "CRUD Users" --> UserManager
```
**Sources**: [backend/app/api/auth.py:37-40](), [backend/app/models/user.py:10-45](), [frontend/src/pages/Login.tsx:30-30](), [frontend/src/pages/AuthCallback.tsx:31-31]()

---

## Configuration Reference

Authentication behavior is governed by `Settings` in `backend/app/config.py`. These values are typically sourced from the `.env` file.

### Core Settings
| Parameter | Default | Description |
|:---|:---|:---|
| `LOCAL_AUTH_ENABLED` | `True` | Enables username/password login [backend/app/config.py:101-101]() |
| `EMAIL_AUTH_ENABLED` | `True` | Enables email verification code login [backend/app/config.py:122-122]() |
| `LINUXDO_CLIENT_ID` | `None` | OAuth Client ID [backend/app/config.py:85-85]() |
| `SESSION_EXPIRE_MINUTES` | `120` | Session duration (2 hours) [backend/app/config.py:107-107]() |
| `SESSION_SECRET_KEY` | `None` | Key for signing session tokens [backend/app/config.py:109-109]() |
| `SMTP_HOST` | `smtp.qq.com` | Host for sending verification emails [backend/app/config.py:114-114]() |

**Sources**: [backend/app/config.py:84-123]()

---

## Authentication Methods

### 1. Local Authentication
Local auth uses credentials stored in the database. 
- **Implementation**: The `auth.py` router validates input against the `password_manager` [backend/app/api/auth.py:57-61]().
- **Admin Users**: The `INITIAL_ADMIN_LINUXDO_ID` can be used to bootstrap the first administrative account via LinuxDO ID matching [backend/app/config.py:98-98]().

### 2. Email Verification & Registration
Supports passwordless entry and user self-registration.
- **Flow**: User requests code -> `email_service` sends SMTP mail -> Code stored in `_email_verification_storage` -> User submits code to `/api/auth/email-login` [backend/app/api/auth.py:63-74]().
- **TTL**: Codes expire based on `EMAIL_VERIFICATION_CODE_TTL_MINUTES` (default 10) [backend/app/config.py:124-124]().

### 3. LinuxDO OAuth2
A full OAuth2 Authorization Code flow.
- **State Storage**: CSRF protection using `_state_storage` in `auth.py` [backend/app/api/auth.py:43-43]().
- **Callback**: Handled at `/api/auth/callback`, which exchanges the `code` for an `access_token` and fetches profile data via `USERINFO_URL` [backend/app/services/oauth_service.py:44-105]().
- **First Login**: New OAuth users are automatically provisioned with a default password (e.g., `username@666`) to allow future local login [frontend/src/pages/AuthCallback.tsx:40-40]().

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant BE as auth.py
    participant OA as LinuxDOOAuthService
    participant LDO as LinuxDO Server

    U->>BE: GET /api/auth/linuxdo
    BE->>OA: generate_state()
    BE->>OA: get_authorization_url(state)
    BE-->>U: Redirect to LinuxDO
    U->>LDO: Authorize
    LDO-->>U: Redirect to /callback?code=xxx
    U->>BE: GET /api/auth/callback
    BE->>OA: get_access_token(code)
    OA->>LDO: POST /oauth2/token
    LDO-->>OA: access_token
    BE->>OA: get_user_info(access_token)
    OA->>LDO: GET /api/user
    LDO-->>OA: {id, username, avatar}
    BE->>BE: create_or_update_user()
    BE-->>U: Set Cookie & Redirect
```
**Sources**: [backend/app/api/auth.py:39-45](), [backend/app/services/oauth_service.py:44-105](), [frontend/src/pages/AuthCallback.tsx:27-88]()

---

## Session Management & Middleware

### AuthMiddleware Logic
The `AuthMiddleware` executes for every request to populate `request.state` [backend/app/middleware/auth_middleware.py:17-81]().
1. **Proxy Check**: Checks `X-Instance-ID` for Prompt Workshop requests [backend/app/middleware/auth_middleware.py:25-26]().
2. **Token Verification**: Calls `verify_session_token` on the `session_token` cookie [backend/app/middleware/auth_middleware.py:51-51]().
3. **Trust Validation**: If `user.trust_level == -1`, the user is treated as unauthorized (banned) [backend/app/middleware/auth_middleware.py:57-58]().
4. **Injection**: Attaches `user_id`, `user` object, and `is_admin` flag to the request state [backend/app/middleware/auth_middleware.py:65-67]().

### Multi-User Isolation
MuMuAINovel enforces data isolation by using the injected `request.state.user_id`. For example, in writing styles or project management, the `get_current_user_id` helper extracts this state to filter database queries [backend/app/api/writing_styles.py:24-29]().

```mermaid
graph LR
    subgraph "Request Processing"
        Req["Incoming Request"]
        Mid["AuthMiddleware"]
        Dep["get_current_user_id"]
        Route["API Route Logic"]
    end

    subgraph "Code Entities"
        Cookie["Cookie: session_token"]
        State["request.state.user_id"]
        DB["PostgreSQL / AsyncSession"]
    end

    Req -- "Extract" --> Cookie
    Cookie --> Mid
    Mid -- "Verify & Inject" --> State
    State --> Dep
    Dep -- "Filter Query" --> DB
    DB --> Route
```
**Sources**: [backend/app/middleware/auth_middleware.py:17-81](), [backend/app/api/writing_styles.py:24-29](), [backend/app/security.py:9-9]()

---

## Administrative User Management

Administrators can manage the user lifecycle through the `UserManagement.tsx` interface and associated `/admin` endpoints [backend/app/api/admin.py:20-20]().

### Capabilities:
- **User Creation**: `adminApi.createUser` allows manual account provisioning with auto-generated passwords [backend/app/api/admin.py:118-173]().
- **Status Toggling**: Disabling a user (setting `trust_level` to `-1`) immediately revokes access via middleware [backend/app/api/admin.py:231-252]().
- **Password Resets**: Admins can force-reset passwords to specific values or system-generated temporary ones [backend/app/api/admin.py:255-296]().
- **Permission Escalation**: Granting or revoking `is_admin` status, with a safety check to prevent revoking the last administrator [backend/app/api/admin.py:215-219]().

**Key Functions**:
- `handleToggleStatus`: Calls `adminApi.toggleUserStatus` [frontend/src/pages/UserManagement.tsx:240-252]().
- `handleResetPassword`: Calls `adminApi.resetPassword` [frontend/src/pages/UserManagement.tsx:254-254]().
- `check_admin`: FastAPI dependency ensuring only privileged users access these routes [backend/app/api/admin.py:77-86]().

**Sources**: [frontend/src/pages/UserManagement.tsx:146-255](), [backend/app/api/admin.py:76-121](), [backend/app/api/users.py:20-25]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/database.py
- backend/app/main.py
- backend/app/models/__init__.py
- frontend/package.json

</details>



## Purpose and Scope

This document provides a comprehensive overview of the MuMuAINovel system architecture, describing the overall structure, component organization, and key architectural patterns that enable AI-powered novel creation. It explains how the frontend, backend, database, and external services interact to deliver the application's functionality.

For detailed information about specific architectural layers, see:
- Frontend structure and components: [Frontend Architecture](#3.2)
- Backend services and API design: [Backend Architecture](#3.3)
- Multi-user database isolation strategy: [Database Architecture](#3.4)
- Entity relationships and data schemas: [Data Model](#3.5)

For deployment and configuration details, see [Installation and Deployment](#2.1) and [Configuration](#2.2).

## System Overview

MuMuAINovel employs a three-tier architecture with strict separation between presentation (React SPA frontend), business logic (FastAPI backend with service layer), and data persistence (PostgreSQL for relational data). The system is designed for Docker Compose deployment with separate containers for application and database services, supporting 80-150 concurrent users with multi-tenant data isolation at the application layer.

### Technology Stack Summary

| Layer | Technologies | Key Files |
|-------|-------------|-----------|
| **Frontend** | React 18.3, TypeScript 5.9, Ant Design 5.27, Zustand 5.0, Axios | [frontend/package.json:12-30]() |
| **Backend** | FastAPI 0.109, SQLAlchemy 2.x (async), Python 3.11, asyncpg | [backend/app/main.py:1-69](), [README.md:6-7]() |
| **Database** | PostgreSQL 18 with connection pooling, SQLite support | [backend/app/database.py:1-143](), [README.md:219-268]() |
| **AI Services** | OpenAI SDK, Google Gemini, Anthropic Claude, httpx pooling | [backend/app/main.py:54-56](), [backend/.env.example:61-70]() |
| **Specialized Services** | PlotAnalyzer, MemoryService, MCP Registry, PromptService | [backend/app/main.py:15-16](), [backend/app/models/__init__.py:1-50]() |
| **Deployment** | Docker Compose (multi-container), uvicorn ASGI server | [README.md:176-204](), [backend/app/main.py:178-210]() |

Sources: [README.md:1-10](), [backend/.env.example:10-15](), [frontend/package.json:12-30](), [backend/app/main.py:144-177]()

## High-Level Architecture

The following diagram shows the major architectural layers and how they communicate:

### Diagram: System Layers and Communication Paths

```mermaid
graph TB
    subgraph Client["Client Layer"]
        Browser["Web Browser"]
        ReactApp["React Application<br/>frontend/package.json"]
    end
    
    subgraph Backend["Backend Container - FastAPI"]
        subgraph API["API Router Layer - app/api/"]
            AuthAPI["auth.py<br/>/api/auth"]
            ProjectAPI["projects.py<br/>/api/projects"]
            WizardAPI["wizard_stream.py<br/>/api/wizard-stream"]
            OutlineAPI["outlines.py<br/>/api/outlines"]
            ChapterAPI["chapters.py<br/>/api/chapters"]
            CharacterAPI["characters.py<br/>/api/characters"]
            SettingsAPI["settings.py<br/>/api/settings"]
            InspirationAPI["inspiration.py<br/>/api/inspiration"]
        end
        
        subgraph Services["Service Layer - app/services/"]
            AIService["ai_service.py<br/>AIService"]
            PromptService["prompt_service.py<br/>PromptService"]
            PlotAnalyzer["plot_analyzer.py<br/>PlotAnalyzer"]
            MemoryService["memory_service.py<br/>MemoryService"]
            MCPClient["mcp.py<br/>mcp_client"]
        end
        
        Database["database.py<br/>get_db()<br/>shared_postgres engine"]
    end
    
    subgraph Data["Data Layer - Docker Volumes"]
        PostgresDB[("PostgreSQL Container<br/>postgres:18-alpine<br/>Port 5432")]
        Covers["./storage/generated_covers"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        Claude["Anthropic Claude API"]
        LinuxDO["LinuxDO OAuth"]
    end
    
    Browser --> ReactApp
    ReactApp -->|"REST/SSE"| AuthAPI
    ReactApp -->|"REST/SSE"| ProjectAPI
    ReactApp -->|"SSE"| WizardAPI
    ReactApp -->|"REST/SSE"| OutlineAPI
    ReactApp -->|"REST/SSE"| ChapterAPI
    ReactApp -->|"REST"| CharacterAPI
    ReactApp -->|"REST"| SettingsAPI
    
    WizardAPI --> AIService
    OutlineAPI --> AIService
    ChapterAPI --> AIService
    ChapterAPI --> PlotAnalyzer
    InspirationAPI --> AIService
    
    AIService --> OpenAI
    AIService --> Gemini
    AIService --> Claude
    AIService --> MCPClient
    
    API --> Database
    Database --> PostgresDB
```

Sources: [backend/app/main.py:144-177](), [backend/app/database.py:46-143](), [backend/.env.example:61-78](), [README.md:219-268]()

## Key Architectural Patterns

### 1. Application-Level Multi-Tenant Data Isolation

The system uses a single shared PostgreSQL database with application-level data isolation. All queries automatically filter by `user_id` through SQLAlchemy, ensuring complete data separation between users.

**Shared Connection Pool Architecture:**
- Single `shared_postgres` engine serves all users in PostgreSQL mode [backend/app/database.py:57-59]().
- Connection pool configuration: `pool_size` (default 30), `max_overflow` (default 20) [backend/app/database.py:107-118]().
- `pool_pre_ping=True` validates connections before use [backend/app/database.py:100]().
- SQLite support includes WAL mode for better concurrency [backend/app/database.py:124-138]().

**User Isolation Mechanism:**
1. `AuthMiddleware` extracts `user_id` from session/token and sets `request.state.user_id` [backend/app/main.py:96]().
2. `get_db()` dependency reads `request.state.user_id` and injects it into session context [backend/app/database.py:151-154]().
3. All models include a `user_id` field for row-level isolation [backend/app/database.py:49]().

**Session Statistics and Monitoring:**
The system tracks connection health with `_session_stats` [backend/app/database.py:36-43]():
- `active`: Currently active sessions (warning threshold: >10) [backend/app/main.py:140]().
- `generator_exits`: SSE disconnections tracking [backend/app/database.py:177-178]().

Sources: [backend/app/database.py:1-190](), [backend/app/main.py:122-141](), [backend/.env.example:22-34]()

### 2. AI Provider Abstraction with MCP Integration

The `AIService` provides a unified interface for multiple AI providers, abstracting differences in API formats and streaming mechanisms.

**Provider Support:**
- **OpenAI**: Configured via `OPENAI_API_KEY` and `OPENAI_BASE_URL` [backend/.env.example:62-63]().
- **Google Gemini & Anthropic Claude**: Supported as mainstream models [README.md:69]().
- **MCP (Model Context Protocol)**: Integrated via `mcp_client` to allow AI to use external tools [backend/app/main.py:15, 52]().

**Resource Management:**
- `cleanup_http_clients()` ensures proper shutdown of AI connection pools [backend/app/main.py:55-56]().
- `lifespan` manager handles registration and cleanup of MCP status sync [backend/app/main.py:28-61]().

Sources: [backend/app/main.py:15-61](), [backend/.env.example:61-70](), [README.md:69-70]()

### 3. Server-Sent Events (SSE) for Real-Time Progress

All long-running AI generation operations (World Building, Chapter Generation, etc.) use SSE to stream progress updates to the client.

**Implementation Pattern:**
- `wizard_stream.router` handles multi-step project creation [backend/app/main.py:160]().
- `chapters.router` provides streaming chapter generation [backend/app/main.py:165]().
- `_session_stats` explicitly tracks `generator_exits` to handle SSE disconnects without leaking database connections [backend/app/database.py:177-185]().

Sources: [backend/app/main.py:160-165](), [backend/app/database.py:177-186]()

### Diagram: Request Flow Through Backend Stack

This diagram shows a typical AI generation request flowing through the backend, using actual code identifiers:

```mermaid
sequenceDiagram
    participant Client as "React Frontend<br/>axios client"
    participant Route as "chapters.py<br/>generate_chapter()"
    participant Auth as "auth_middleware.py<br/>AuthMiddleware"
    participant DB as "database.py<br/>get_db()"
    participant AI as "ai_service.py<br/>AIService"
    participant MCP as "mcp.py<br/>mcp_client"
    participant Postgres as "PostgreSQL<br/>mumuai_novel DB"
    
    Client->>Route: "POST /api/chapters/generate"
    Route->>Auth: "Process Request"
    Auth-->>Route: "Set request.state.user_id"
    
    Route->>DB: "get_db(request)"
    DB->>Postgres: "Checkout Connection"
    DB-->>Route: "AsyncSession"
    
    Route->>AI: "generate_text_stream()"
    AI->>MCP: "Check available tools"
    
    loop "Streaming"
        AI-->>Route: "Yield Content Chunk"
        Route-->>Client: "SSE Event"
    end
    
    Route->>Postgres: "UPDATE chapters SET content=..."
    Postgres-->>Route: "Commit"
    Route-->>Client: "SSE Done"
```

Sources: [backend/app/main.py:96](), [backend/app/database.py:146-165](), [backend/app/main.py:28-52](), [backend/app/database.py:173-186]()

## Scalability and Performance Characteristics

### Connection Management
The system is optimized for high concurrency by using `asyncpg` for asynchronous PostgreSQL communication and connection pooling [backend/app/database.py:86-118]().

### Hardware Requirements
- **Minimum**: 2 Core CPU, 2GB RAM [README.md:140-141]().
- **High Concurrency (80-150 users)**: 8 Core CPU, 16GB RAM [README.md:158-159]().
- **Embedding Storage**: Approximately 400MB disk space for models [README.md:164]().

### Deployment Structure
The application is containerized using Docker, with volumes for:
- `./logs`: Application logs [README.md:278]().
- `./storage/generated_covers`: AI-generated book covers [README.md:280]().
- `postgres_data`: Persistent relational data [README.md:229]().

Sources: [README.md:134-168](), [README.md:218-300](), [backend/app/database.py:86-118]()

## Summary

MuMuAINovel's architecture balances simplicity with production-grade features:
- **FastAPI** provides a high-performance asynchronous backend.
- **React & Ant Design** deliver a responsive, feature-rich writing interface.
- **SQLAlchemy** ensures data integrity and multi-user isolation.
- **SSE & MCP** enable sophisticated, real-time AI interactions.

The system is designed to be easily extensible, allowing developers to add new AI providers or specialized writing tools within the established service-oriented framework.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- backend/.env.example
- backend/app/logger.py
- backend/app/main.py
- backend/requirements.txt
- docker-compose.yml
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx

</details>



## Purpose and Scope

This document describes the overall architecture of MuMuAINovel, a web-based AI-powered novel creation assistant. It covers the system's major components, their interactions, deployment strategy, and integration with external services.

For detailed information about specific architectural layers, see:
- Frontend component structure and state management: [3.2]()
- Backend API organization and service patterns: [3.3]()
- Multi-user database session management: [3.4]()
- Entity-relationship data model: [3.5]()

## System Overview

MuMuAINovel follows a three-tier architecture with clear separation between the client layer, application layer, and data layer. The system is typically deployed as two Docker containers: one for the FastAPI application (which serves the pre-built React frontend) and one for the PostgreSQL database. A ChromaDB vector database runs within the application container for semantic memory storage.

### High-Level System Layers

```mermaid
graph TB
    subgraph ClientLayer["Client Layer (frontend/)"]
        Browser["Web Browser (React SPA)"]
    end
    
    subgraph AppContainer["Application Container - mumuainovel"]
        subgraph FastAPIApp["FastAPI Application (app.main:app)"]
            StaticMount["StaticFiles mount<br/>/assets/ & /generated-assets/"]
            APIRoutes["API Routers<br/>app.include_router()"]
        end
        
        subgraph APILayer["backend/app/api/"]
            AuthAPI["auth.py (OAuth & Local)"]
            ProjectsAPI["projects.py"]
            ChaptersAPI["chapters.py"]
            OutlinesAPI["outlines.py"]
            CharactersAPI["characters.py"]
            SettingsAPI["settings.py"]
            WizardStreamAPI["wizard_stream.py (SSE)"]
            InspirationAPI["inspiration.py"]
            MCPPluginsAPI["mcp_plugins.py"]
        end
        
        subgraph ServiceLayer["backend/app/services/"]
            AIService["ai_service.py (LLM Abstraction)"]
            PromptService["prompt_service.py (Templates)"]
            PlotAnalyzer["plot_analyzer.py (Analysis)"]
            MemoryService["memory_service.py (RAG)"]
            EmailService["email_service.py (SMTP)"]
        end
        
        subgraph DatabaseLayer["backend/app/"]
            DatabasePy["database.py (get_db dependency)"]
            ModelsPy["models/ (SQLAlchemy ORM)"]
        end
        
        subgraph VectorDB["Vector Storage"]
            ChromaDB["ChromaDB (chromadb==1.3.2)"]
        end
        
        subgraph MCPSystem["MCP System"]
            mcp_client["mcp/client.py (Context Protocol)"]
        end
    end
    
    subgraph DBContainer["Database Container - postgres"]
        PostgreSQL["PostgreSQL 18<br/>Connection Pool: database_pool_size=50"]
    end
    
    subgraph ExternalServices["External Services"]
        OpenAIAPI["OpenAI API"]
        GeminiAPI["Google Gemini API"]
        ClaudeAPI["Anthropic Claude API"]
        LinuxDOOAuth["LinuxDO OAuth (connect.linux.do)"]
        SMTPServer["SMTP Server (e.g. smtp.qq.com)"]
    end
    
    Browser -->|"HTTP :8000"| StaticMount
    Browser -->|"REST + SSE"| APIRoutes
    
    APIRoutes --> APILayer
    APILayer --> ServiceLayer
    ServiceLayer --> AIService
    AIService --> ExternalServices
    
    AuthAPI --> LinuxDOOAuth
    AuthAPI --> EmailService
    EmailService --> SMTPServer
    
    APILayer --> DatabasePy
    DatabasePy --> PostgreSQL
    MemoryService --> ChromaDB
```

**Sources:** [backend/app/main.py:153-176](), [backend/app/main.py:183-184](), [docker-compose.yml:2-50](), [backend/requirements.txt:30](), [backend/app/main.py:51-59]()

## Application Layer Architecture

The application layer consists of a FastAPI backend that serves both the React frontend (as static files) and provides REST/SSE APIs for dynamic operations. The backend follows a layered service pattern with API routers delegating to specialized services.

### Backend Service Structure

```mermaid
graph TB
    subgraph MainApp["backend/app/main.py"]
        AppInstance["app = FastAPI()"]
        Middleware["AuthMiddleware<br/>RequestIDMiddleware"]
        Lifespan["@asynccontextmanager lifespan"]
    end
    
    subgraph APILayer["API Layer - backend/app/api/"]
        AuthAPI["auth.py (Login/Register)"]
        ProjectsAPI["projects.py"]
        ChaptersAPI["chapters.py"]
        SettingsAPI["settings.py"]
        WizardAPI["wizard_stream.py (SSE)"]
        WorkshopAPI["prompt_workshop.py"]
    end
    
    subgraph CoreServices["Core Service Layer - backend/app/services/"]
        AIService["ai_service.py<br/>- generate_text_stream()<br/>- generate_text_with_mcp()"]
        PromptService["prompt_service.py<br/>- Template management"]
        PlotAnalyzer["plot_analyzer.py<br/>- Narrative extraction"]
        MemoryService["memory_service.py<br/>- Vector search"]
        EmailService["email_service.py<br/>- Verification codes"]
    end
    
    subgraph DatabaseLayer["Database Layer"]
        DatabasePy["database.py<br/>- get_db(request)<br/>- shared_postgres engine"]
        ModelsDir["models/<br/>User, Project, Chapter,<br/>Settings, WritingStyle"]
    end
    
    subgraph ConfigLayer["Configuration"]
        SettingsClass["config.py: Settings<br/>- database_pool_size=30<br/>- database_max_overflow=20"]
        EnvFile[".env"]
    end
    
    AppInstance --> Middleware
    AppInstance --> APILayer
    APILayer --> CoreServices
    CoreServices --> DatabasePy
    DatabasePy --> ModelsDir
    DatabasePy --> SettingsClass
    SettingsClass --> EnvFile
```

**Key Services:**

| Service | Responsibility | Key Components/References |
|---------|---------------|-------------|
| `AIService` | LLM provider abstraction, streaming, MCP integration | [backend/app/services/ai_service.py](), [backend/requirements.txt:18-19]() |
| `PromptService` | Template management, user customization | [backend/app/api/prompt_templates.py]() |
| `PlotAnalyzer` | Chapter narrative analysis, memory extraction | [backend/app/api/chapters.py]() |
| `MemoryService` | Semantic memory storage and retrieval | [backend/app/api/memories.py]() |
| `EmailService` | SMTP communication for registration and verification | [backend/requirements.txt:25](), [backend/.env.example:99-114]() |
| `MCPClient` | Model Context Protocol implementation | [backend/app/mcp.py](), [backend/requirements.txt:27]() |

**Sources:** [backend/app/main.py:64-113](), [backend/app/main.py:153-176](), [docker-compose.yml:87-92](), [backend/requirements.txt:2-30]()

## Communication Patterns

MuMuAINovel uses two primary communication patterns between the frontend and backend:

### REST API Communication

Standard HTTP REST endpoints handle CRUD operations. These use JSON request/response payloads with standard HTTP methods.

| Endpoint Pattern | Module | Primary Operations |
|-----------------|---------|-------------------|
| `/api/auth/*` | [backend/app/api/auth.py]() | OAuth, Local login, Email registration |
| `/api/projects/*` | [backend/app/api/projects.py]() | Project CRUD, export/import, cover generation |
| `/api/chapters/*` | [backend/app/api/chapters.py]() | Chapter management, batch generation |
| `/api/settings/*` | [backend/app/api/settings.py]() | API key presets, model configuration |
| `/api/writing-styles/*` | [backend/app/api/writing_styles.py]() | Style management |
| `/api/prompt-workshop/*` | [backend/app/api/prompt_workshop.py]() | Template sharing (Client/Server modes) |
| `/api/tasks/*` | [backend/app/api/tasks.py]() | Background task status monitoring |

### Server-Sent Events (SSE) Streaming

For long-running AI generation (e.g., world-building, character generation, chapter drafting), the system uses SSE via the `EventSource` pattern to provide real-time progress updates and incremental text generation.

#### SSE Generation Flow

```mermaid
sequenceDiagram
    participant FE as "React Frontend (wizardStreamApi)"
    participant API as "wizard_stream.py / chapters.py"
    participant AI as "AIService"
    participant Provider as "LLM Provider (OpenAI/Claude)"
    
    FE->>API: "POST /api/wizard-stream/world-building"
    API->>AI: "generate_text_stream(prompt)"
    loop "Streaming Chunks"
        AI->>Provider: "httpx stream request"
        Provider-->>AI: "Chunk data"
        AI-->>API: "yield chunk"
        API-->>FE: "data: {type:'progress', chunk:'...'}"
    end
    API-->>FE: "data: {type:'result', data:{...}}"
    API-->>FE: "data: {type:'done'}"
```

**Sources:** [backend/app/main.py:160-165](), [frontend/src/pages/WorldSetting.tsx:50-84](), [backend/app/api/wizard_stream.py]()

## Deployment Architecture

MuMuAINovel is optimized for Docker deployment, typically using PostgreSQL for production and supporting SQLite for development.

### Docker Container Structure

```mermaid
graph TB
    subgraph Host["Host System"]
        Port8000[":8000"]
        EnvFile[".env"]
        LogVol["./logs/"]
    end
    
    subgraph AppContainer["Container: mumuainovel"]
        Uvicorn["Uvicorn (app.main:app)"]
        FastAPI["FastAPI Backend"]
        ReactStatic["React Static Build (/app/static)"]
        Storage["/app/storage/generated_covers/"]
        Embeddings["/app/embedding (Sentence Transformers)"]
    end
    
    subgraph DBContainer["Container: mumuainovel-postgres"]
        Postgres["PostgreSQL 18 Alpine"]
        DataVol["/var/lib/postgresql/data"]
    end
    
    Port8000 --> Uvicorn
    Uvicorn --> FastAPI
    FastAPI --> ReactStatic
    FastAPI -->|AsyncPG| Postgres
    EnvFile --> FastAPI
    LogVol --> FastAPI
```

**Key architectural decisions:**
1. **Multi-Stage Build**: The frontend is built using Node.js and then copied into the final Python-based image to minimize size [Dockerfile:7-95]().
2. **Offline Embeddings**: Sentence-Transformer models are pre-downloaded during the Docker build process to ensure the system can run in air-gapped or restricted network environments [Dockerfile:80-89]().
3. **Production-grade Pooling**: PostgreSQL pool is configured via environment variables, defaulting to `database_pool_size=30` and `database_max_overflow=20` [docker-compose.yml:87-88]().
4. **Health Monitoring**: Uvicorn serves a `/health` endpoint for Docker health checks, and a specialized `/health/db-sessions` endpoint allows administrators to monitor connection statistics [backend/app/main.py:116-141]().

**Sources:** [Dockerfile:1-127](), [docker-compose.yml:1-145](), [backend/app/main.py:116-141]()

## Technology Stack Summary

### Backend Stack
- **Framework**: FastAPI 0.121.0 [backend/requirements.txt:2]()
- **Server**: Uvicorn 0.38.0 [backend/requirements.txt:3]()
- **ORM**: SQLAlchemy 2.0 [backend/requirements.txt:7]()
- **Database**: PostgreSQL (via asyncpg) or SQLite (via aiosqlite) [backend/requirements.txt:8-11]()
- **AI Integration**: OpenAI, Anthropic, Gemini, MCP [backend/requirements.txt:18-27]()
- **Vector DB**: ChromaDB [backend/requirements.txt:30]()
- **NLP**: Sentence-Transformers (for semantic search/memory) [backend/requirements.txt:36]()

### Frontend Stack
- **Framework**: React 18.3.1 [frontend/package.json:25]()
- **Build Tool**: Vite 7.1.7 [frontend/package.json:43]()
- **State Management**: Zustand 5.0.8 [frontend/package.json:29]()
- **UI Components**: Ant Design 5.27.6 [frontend/package.json:20]()
- **Visualizations**: React Flow (@xyflow/react), Dagre [frontend/package.json:19-23]()

**Sources:** [backend/requirements.txt:1-43](), [frontend/package.json:1-45]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/components/AppFooter.tsx
- frontend/src/components/ChangelogModal.tsx
- frontend/src/components/ThemeSwitch.tsx
- frontend/src/config/version.ts
- frontend/src/main.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx
- frontend/src/services/api.ts
- frontend/src/services/changelogService.ts
- frontend/src/services/versionService.ts
- frontend/src/theme/ThemeProvider.tsx
- frontend/src/theme/themeConfig.ts
- frontend/src/theme/themeContext.ts
- frontend/src/theme/themeStorage.ts
- frontend/src/theme/useThemeMode.ts
- frontend/src/types/index.ts
- frontend/vite.config.ts

</details>



## Purpose and Scope

This document describes the architecture of the React-based frontend application for MuMuAINovel. The frontend is a Single Page Application (SPA) built with React 18, TypeScript, and Ant Design. It follows a modular architecture centered around state management with Zustand and real-time communication via Server-Sent Events (SSE) for AI generation tasks.

---

## Technology Stack

The frontend utilizes a modern web stack optimized for developer experience and performance:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.x | Core UI library [frontend/vite.config.ts:29]() |
| TypeScript | ~5.6.2 | Static typing and interface definitions [frontend/src/types/index.ts:1-62]() |
| Ant Design | 5.x | UI component library [frontend/src/App.tsx:3]() |
| Zustand | 5.0.1 | Global state management [frontend/vite.config.ts:33]() |
| Axios | 1.7.7 | HTTP client for REST APIs [frontend/src/services/api.ts:1]() |
| Vite | 5.4.10 | Build tool and development server [frontend/vite.config.ts:12]() |

Sources: [frontend/vite.config.ts:27-38](), [frontend/src/types/index.ts:1-62](), [frontend/src/services/api.ts:1-76]()

---

## Application Initialization

### Entry Point and Theme Provider
The application initializes by wrapping the `App` component with a custom `ThemeProvider`. This provider manages dark/light mode transitions using the Browser's `matchMedia` API and the `startViewTransition` API for smooth visual updates.

- **Theme Logic**: Supports `light`, `dark`, and `system` modes. It calculates a `resolvedMode` based on system preferences if set to `system` [frontend/src/theme/ThemeProvider.tsx:9-18]().
- **Ant Design Integration**: Uses `ConfigProvider` to inject localized Chinese (`zhCN`) settings and custom theme tokens derived from the current mode [frontend/src/theme/ThemeProvider.tsx:144-150]().
- **CSS Variables**: Dynamically sets CSS variables like `--app-tooltip-bg` on the root element for consistent styling across components [frontend/src/theme/ThemeProvider.tsx:115-123]().

Sources: [frontend/src/theme/ThemeProvider.tsx:35-155](), [frontend/src/App.tsx:32-78]()

---

## Routing Architecture

The application uses `react-router-dom` (v6) to manage navigation. Routes are split between public authentication pages and protected application content.

### Route Entity Mapping

```mermaid
graph TD
    subgraph "Public Space"
        Login["/login (Login.tsx)"]
        Callback["/auth/callback (AuthCallback.tsx)"]
    end

    subgraph "Protected Space (ProtectedRoute.tsx)"
        Dashboard["/ (ProjectList.tsx)"]
        Wizard["/wizard (ProjectWizardNew.tsx)"]
        Inspiration["/inspiration (Inspiration.tsx)"]
        Settings["/settings (Settings.tsx)"]
        
        subgraph "Project Workspace (ProjectDetail.tsx)"
            World["world-setting"]
            Outline["outline"]
            Chars["characters"]
            Chaps["chapters"]
            Analysis["chapter-analysis"]
            Styles["writing-styles"]
            Orgs["organizations"]
        end
    end

    App["App.tsx"] --> Login
    App --> Dashboard
    Dashboard --> Wizard
    Dashboard --> Inspiration
    Dashboard --> ProjectDetail["ProjectDetail.tsx"]
    ProjectDetail --> World
    ProjectDetail --> Outline
    ProjectDetail --> Chaps
    ProjectDetail --> Orgs
```

### Route Table and Components

| Path Pattern | Component | Logic |
|--------------|-----------|-------|
| `/login` | `Login` | Handles local, email, and LinuxDO OAuth login [frontend/src/App.tsx:44]() |
| `/wizard` | `ProjectWizardNew` | Multi-step AI-guided project creation [frontend/src/App.tsx:49]() |
| `/project/:projectId` | `ProjectDetail` | Layout container with sidebar navigation [frontend/src/App.tsx:56]() |
| `.../outline` | `Outline` | Story structure management [frontend/src/App.tsx:60]() |
| `.../chapters` | `Chapters` | Content editor and AI generation [frontend/src/App.tsx:65]() |
| `.../organizations`| `Organizations` | Management of factions and groups [frontend/src/App.tsx:64]() |

Sources: [frontend/src/App.tsx:43-73](), [frontend/src/pages/ProjectDetail.tsx:116-189]()

---

## State Management

MuMuAINovel uses **Zustand** for centralized state management. The `ProjectDetail` component acts as the primary orchestrator for synchronizing server data with the client-side store.

### Store Organization and Data Flow

```mermaid
graph LR
    subgraph "Zustand Store (useStore)"
        ProjectState["currentProject"]
        OutlineState["outlines[]"]
        CharacterState["characters[]"]
        ChapterState["chapters[]"]
        LoadingState["loading"]
    end

    subgraph "Synchronization Hooks"
        SyncOutline["useOutlineSync()"]
        SyncChar["useCharacterSync()"]
        SyncChap["useChapterSync()"]
    end

    API["api.ts (Axios)"] --> SyncOutline
    SyncOutline --> OutlineState
    ProjectDetail["ProjectDetail.tsx"] -- "projectId" --> SyncOutline
    ProjectDetail -- "projectId" --> SyncChar
    ProjectDetail -- "projectId" --> SyncChap
```

**Key Patterns:**
- **Automatic Sync**: `ProjectDetail` utilizes custom hooks (`useCharacterSync`, `useOutlineSync`, `useChapterSync`) to fetch data automatically when a `projectId` is present in the URL [frontend/src/pages/ProjectDetail.tsx:78-81]().
- **Data Lifecycle**: Upon entering a project, `loadProjectData` is triggered. When leaving, `clearProjectData` is called to prevent state leakage between projects [frontend/src/pages/ProjectDetail.tsx:84-111]().
- **Global Loading**: A central `loading` state in the store manages UI spinners across the project workspace [frontend/src/pages/ProjectDetail.tsx:86-100]().

Sources: [frontend/src/pages/ProjectDetail.tsx:67-111](), [frontend/src/services/api.ts:222-285]()

---

## API Service Layer

The frontend communicates with the backend via a centralized Axios instance configured for session-based security.

### Axios Configuration
- **Base URL**: Prefixed with `/api` [frontend/src/services/api.ts:70]().
- **Timeout**: Set to 120,000ms to accommodate long-running AI tasks [frontend/src/services/api.ts:71]().
- **Interceptors**: 
    - **Request**: Injects `withCredentials: true` for cookie-based session management [frontend/src/services/api.ts:75]().
    - **Response**: Centralized error handling. It handles `401 Unauthorized` by redirecting to `/login` and provides specific error messages for `422 Validation Error` and `500 Internal Server Error` [frontend/src/services/api.ts:87-151]().

### Service Modules
The API is organized into functional objects:
- `authApi`: Session management, local login, and LinuxDO OAuth URLs [frontend/src/services/api.ts:153-199]().
- `projectApi`: CRUD operations and wizard-related metadata [frontend/src/services/api.ts:254-285]().
- `writingStyleApi`: Management of project-specific and global AI prose styles [frontend/src/pages/WritingStyles.tsx:26]().
- `ssePost`: A utility for handling Server-Sent Events, used for streaming AI generation [frontend/src/services/api.ts:3]().

Sources: [frontend/src/services/api.ts:69-151](), [frontend/src/pages/WritingStyles.tsx:67-86]()

---

## Key UI Components and Patterns

### 1. Global Footer and Versioning
The `AppFooter` component provides real-time version feedback. It polls a GitHub-based badge API via `checkLatestVersion` to notify users of new releases [frontend/src/components/AppFooter.tsx:23-39](). It also displays build timestamps injected during the Vite build process [frontend/src/components/AppFooter.tsx:140-142]().

### 2. Writing Style Management
The `WritingStyles` page manages the "voice" of the AI.
- **Logic**: Styles are categorized as `preset` (system-provided) or `custom` (user-created) [frontend/src/pages/WritingStyles.tsx:162-169]().
- **Defaulting**: Users can set a specific style as the "Default" for a project, which is then used by the backend as the primary prompt injection for chapter generation [frontend/src/pages/WritingStyles.tsx:142-155]().

### 3. Changelog and Updates
The `ChangelogModal` dynamically parses GitHub commit messages into categorized updates (feature, fix, style, etc.) using `parseCommitType` [frontend/src/services/changelogService.ts:84-148](). This allows users to see technical progress directly within the application UI [frontend/src/components/ChangelogModal.tsx:195-220]().

Sources: [frontend/src/components/AppFooter.tsx:51-143](), [frontend/src/pages/WritingStyles.tsx:32-156](), [frontend/src/services/changelogService.ts:1-205]()

---

## Build and Optimization

The project uses Vite for bundling, with specific configurations for the FastAPI integration:

- **Proxy Configuration**: During development, `/api` and `/generated-assets` requests are proxied to `localhost:8000` [frontend/vite.config.ts:43-53]().
- **Code Splitting**: Large dependencies are isolated into separate chunks to optimize caching and load performance:
    - `vendor-antd`: Ant Design components and icons [frontend/vite.config.ts:31]().
    - `vendor-utils`: Core utilities like `axios`, `dayjs`, and `zustand` [frontend/vite.config.ts:33]().
    - `vendor-dnd`: Drag-and-drop libraries used in outline reordering [frontend/vite.config.ts:37]().
- **Output Directory**: The build targets `../backend/static`, allowing the backend to serve the SPA directly [frontend/vite.config.ts:22]().

Sources: [frontend/vite.config.ts:21-54]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/postgres/versions/20260424_1006_9a1b2c3d4e5f_expand_password_hash_length.py
- backend/alembic/sqlite/versions/20260424_1006_ab12cd34ef56_expand_password_hash_length.py
- backend/app/__init__.py
- backend/app/api/__init__.py
- backend/app/api/admin.py
- backend/app/api/changelog.py
- backend/app/api/users.py
- backend/app/api/writing_styles.py
- backend/app/logger.py
- backend/app/main.py
- backend/app/middleware/auth_middleware.py
- docker-compose.yml

</details>



## Purpose and Scope

This document describes the FastAPI backend architecture of MuMuAINovel, including the API layer structure, service layer design, dependency injection patterns, and request handling flow. The backend is built on **FastAPI** and utilizes **SQLAlchemy 2.0** with **asyncpg** for asynchronous PostgreSQL interactions. It is designed to handle high-concurrency AI generation tasks through connection pooling and efficient session management.

---

## Directory Structure

The backend follows a layered architecture pattern with clear separation of concerns:

```
backend/
├── app/
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration management (Pydantic Settings)
│   ├── database.py                # PostgreSQL session and pool management
│   ├── logger.py                  # Structured logging configuration
│   ├── api/                       # API route handlers (Controllers)
│   │   ├── auth.py                # OAuth2 and Local Authentication
│   │   ├── users.py               # User profile and permission management
│   │   ├── admin.py               # Administrative user management
│   │   ├── projects.py            # Project CRUD and metadata
│   │   ├── chapters.py            # Chapter generation and editing
│   │   ├── outlines.py            # Outline management and expansion
│   │   ├── characters.py          # Character and relationship CRUD
│   │   ├── writing_styles.py      # Writing style management
│   │   ├── wizard_stream.py       # SSE-based project creation wizard
│   │   ├── inspiration.py         # Conversational AI-guided creation
│   │   ├── tasks.py               # Background task management
│   │   └── ...                    # Other domain-specific routers
│   ├── services/                  # Business logic layer
│   │   ├── ai_service.py          # Multi-provider AI abstraction
│   │   └── ...                    # Domain services
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py                # User and Account models
│   │   ├── background_task.py     # Task persistence models
│   │   └── ...                    # Domain models
│   ├── middleware/                # Request/response middleware
│   │   ├── auth_middleware.py     # Cookie/Header based authentication
│   │   └── request_id.py          # Request tracing middleware
│   └── mcp/                       # Model Context Protocol integration
└── requirements.txt               # Python dependencies
```

**Sources**: [backend/app/main.py:1-160](), [backend/app/api/writing_styles.py:1-20](), [backend/app/api/admin.py:1-20]()

---

## Application Entry Point

### FastAPI Application Structure

The main FastAPI application is defined in `backend/app/main.py` [backend/app/main.py:64-69](). It configures routing, middleware, and application lifecycles using the `lifespan` context manager.

**Key Application Setup Diagram**

```mermaid
graph TB
    Main["main.py: FastAPI(lifespan=lifespan)"]
    
    subgraph "Lifespan Management"
        Start["lifespan() start"]
        Sync["register_status_sync(): MCP Status"]
        BTCheck["BackgroundTask Table Check"]
        Stop["lifespan() stop"]
        CleanupAI["cleanup_http_clients(): AI Service"]
        CloseDB["close_db(): Database"]
        CleanupMCP["mcp_client.cleanup()"]
    end
    
    subgraph "Router Registration"
        AuthRouter["auth.py: /api/auth"]
        UserRouter["users.py: /api/users"]
        AdminRouter["admin.py: /api/admin"]
        WizardRouter["wizard_stream.py: /api/wizard-stream"]
        TaskRouter["tasks.py: /api/tasks"]
    end
    
    subgraph "Middleware Stack"
        RID["RequestIDMiddleware"]
        AuthM["AuthMiddleware"]
        CORS["CORSMiddleware"]
    end
    
    Main --> Start
    Start --> Sync
    Start --> BTCheck
    Main --> RID
    RID --> AuthM
    AuthM --> CORS
    CORS --> AuthRouter
    CORS --> UserRouter
    CORS --> AdminRouter
    CORS --> WizardRouter
    CORS --> TaskRouter
    
    Stop --> CleanupAI
    Stop --> CloseDB
    Stop --> CleanupMCP
```

The `lifespan` manager ensures that the `BackgroundTask` table exists for backward compatibility [backend/app/main.py:33-43]() and performs a graceful shutdown by cleaning up the `mcp_client` [backend/app/main.py:52-52]() and AI HTTP client pools [backend/app/main.py:55-56]().

**Sources**: [backend/app/main.py:28-62](), [backend/app/main.py:144-177]()

---

## API Layer Architecture

### Router Organization

The API layer is organized into feature-based routers mounted under the `/api` prefix [backend/app/main.py:153-176]().

| Router | File | Primary Purpose |
|--------|------|----------------|
| **Auth** | `auth.py` | Handles LinuxDO OAuth2 and Local Login [backend/app/main.py:153-153]() |
| **Users** | `users.py` | Current user info and basic user management [backend/app/api/users.py:10-10]() |
| **Admin** | `admin.py` | Advanced user management, permission toggling, and password resets [backend/app/api/admin.py:20-20]() |
| **Writing Styles** | `writing_styles.py` | Global preset and user-specific writing style management [backend/app/api/writing_styles.py:20-21]() |
| **Tasks** | `tasks.py` | Background task monitoring and management [backend/app/main.py:176-176]() |

### Authentication and Authorization

The backend supports a hybrid authentication model implemented in `AuthMiddleware` [backend/app/middleware/auth_middleware.py:14-15]().

1.  **Local/OAuth Session**: Uses a `session_token` cookie which is verified via `verify_session_token` [backend/app/middleware/auth_middleware.py:50-51]().
2.  **Proxy Requests**: Supports "Prompt Workshop" by accepting `X-Instance-ID` and `X-User-ID` headers [backend/app/middleware/auth_middleware.py:25-37]().
3.  **Trust Levels**: Users with a `trust_level` of `-1` are blocked [backend/app/middleware/auth_middleware.py:55-62]().

**Sources**: [backend/app/middleware/auth_middleware.py:14-81](), [backend/app/api/users.py:13-26]()

---

## Dependency Injection Pattern

### Database Session Injection

The system utilizes a shared PostgreSQL connection pool. Configuration is passed via environment variables in `docker-compose.yml` [docker-compose.yml:86-92]().

**Database Injection Flow**

```mermaid
graph TB
    subgraph "database.py"
        GetDB["get_db(): AsyncGenerator[AsyncSession]"]
        Stats["_session_stats: Monitoring"]
    end
    
    subgraph "auth_middleware.py"
        Verify["verify_session_token()"]
        Inject["request.state.user = User"]
    end
    
    subgraph "API Endpoint"
        Handler["@router.get('/current')<br/>async def get_current_user(<br/>  user: User = Depends(require_login)<br/>)"]
    end
    
    Verify --> Inject
    Inject --> Handler
    GetDB --> Handler
```

Monitoring is provided via the `/health/db-sessions` endpoint, which returns `_session_stats` to track potential connection leaks [backend/app/main.py:122-141]().

**Sources**: [backend/app/main.py:122-141](), [backend/app/middleware/auth_middleware.py:50-67](), [docker-compose.yml:78-92]()

---

## Service Layer Design

### AI Service Abstraction

The `AIService` manages interactions with multiple providers (OpenAI, Gemini, Anthropic). It maintains an internal HTTP client pool to optimize performance for streaming responses, which is cleaned up during application shutdown [backend/app/main.py:55-56]().

### Writing Style System

The `WritingStyle` system provides a layered approach to generation prompts [backend/app/api/writing_styles.py:148-158]():
1.  **Global Presets**: Built-in styles where `user_id` is `NULL` [backend/app/api/writing_styles.py:43-47]().
2.  **User Styles**: Custom styles created by users [backend/app/api/writing_styles.py:118-126]().
3.  **Project Defaults**: Association of a specific style to a project via `ProjectDefaultStyle` [backend/app/api/writing_styles.py:229-232]().

**Sources**: [backend/app/api/writing_styles.py:32-63](), [backend/app/api/writing_styles.py:148-199]()

---

## Configuration Management

The backend uses environment variables defined in the `docker-compose.yml` and managed via a `.env` file [docker-compose.yml:66-67]().

| Category | Key Settings | Purpose |
|----------|--------------|---------|
| **Database** | `DATABASE_URL`, `DATABASE_POOL_SIZE` | PostgreSQL connection and pooling [docker-compose.yml:79-87]() |
| **AI** | `DEFAULT_AI_PROVIDER`, `OPENAI_API_KEY` | LLM service configuration [docker-compose.yml:100-106]() |
| **Auth** | `LOCAL_AUTH_ENABLED`, `LINUXDO_CLIENT_ID` | Authentication provider toggles [docker-compose.yml:111-118]() |
| **Logging** | `DEBUG` | Log level and exception detail toggle [backend/app/main.py:91-91]() |

**Sources**: [docker-compose.yml:67-126](), [backend/app/main.py:98-113]()

---

## Request Processing Flow

### Logging and Tracing

The backend uses a unified **Uvicorn-style** logging system defined in `logger.py` [backend/app/logger.py:1-20]().
1.  **Request ID**: Every log entry includes a `request_id` injected by the `RequestIDMiddleware` [backend/app/logger.py:43-45]().
2.  **Colorized Output**: Console logs use ANSI colors for different levels (e.g., Green for INFO, Red for ERROR) [backend/app/logger.py:13-20]().
3.  **Rotation**: File logs are handled by `RotatingFileHandler` with configurable size and backup counts [backend/app/logger.py:102-107]().

### Error Handling

Global exception handlers capture specific and generic errors [backend/app/main.py:71-93]():
-   `RequestValidationError`: Returns 422 with detailed error locations [backend/app/main.py:71-81]().
-   `Exception`: Returns 500; in `DEBUG` mode, it includes the full exception message [backend/app/main.py:83-93]().

**Sources**: [backend/app/logger.py:8-53](), [backend/app/main.py:71-93](), [backend/app/middleware/auth_middleware.py:14-81]()

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic-postgres.ini
- backend/alembic-sqlite.ini
- backend/alembic/README
- backend/alembic/postgres/.gitkeep
- backend/alembic/postgres/env.py
- backend/alembic/postgres/script.py.mako
- backend/alembic/sqlite/env.py
- backend/app/database.py
- backend/app/models/__init__.py
- backend/scripts/init_postgres.sql

</details>



This document describes the database connection management, connection pooling strategy, multi-user data isolation, session lifecycle, and health monitoring systems in MuMuAINovel. The system supports both **PostgreSQL** (production) and **SQLite** (development) with SQLAlchemy async for data persistence, implementing application-level multi-user isolation through a shared connection pool architecture.

For information about the data models and their relationships, see [Data Model](#3.5). For backend session management details, see [Database Session Management](#7.2). For authentication and user isolation, see [User Authentication and Authorization](#7.3).

---

## Overview

MuMuAINovel employs a **shared database** architecture where all users access the same database instance through a single connection pool. Data isolation is enforced at the **application layer** through `user_id` filtering in SQLAlchemy queries, rather than using separate database instances per user. This design maximizes connection efficiency while maintaining security boundaries.

The architecture supports **80-150 concurrent users** when using PostgreSQL, with a connection pool configuration of 50 core connections plus 30 overflow connections. Health monitoring tracks session lifecycle, connection pool usage, and potential leaks.

**Sources:** [backend/app/database.py:1-55]() [backend/app/models/__init__.py:1-50]()

---

## Connection Pool Architecture

### Shared Engine Model

The system uses a single `AsyncEngine` instance shared by all users, cached with the key `"shared_postgres"`. This approach maximizes connection reuse and simplifies connection management.

**Shared Connection Pool Logic**
```mermaid
graph TB
    subgraph "Request Layer"
        Req1["Request (user_id='alice')"]
        Req2["Request (user_id='bob')"]
        Req3["Request (user_id='charlie')"]
    end
    
    subgraph "Engine Cache (_engine_cache)"
        CacheKey["cache_key = 'shared_postgres'"]
        SharedEngine["AsyncEngine instance<br/>(created by create_async_engine)"]
    end
    
    subgraph "Connection Pool (PostgreSQL)"
        PoolConfig["Pool Configuration:<br/>pool_size=50<br/>max_overflow=30<br/>pool_timeout=90s<br/>pool_recycle=1800s<br/>pool_pre_ping=True<br/>pool_use_lifo=True"]
        
        CoreConns["Core Connections (50)"]
        OverflowConns["Overflow Connections (30)"]
        TotalCap["Total Capacity: 80 connections"]
    end
    
    subgraph "PostgreSQL Server"
        PG["PostgreSQL Database<br/>application_name='MuMuAINovel'<br/>jit='off'<br/>statement_cache_size=500"]
    end
    
    Req1 --> CacheKey
    Req2 --> CacheKey
    Req3 --> CacheKey
    
    CacheKey --> SharedEngine
    SharedEngine --> PoolConfig
    PoolConfig --> CoreConns
    PoolConfig --> OverflowConns
    CoreConns --> TotalCap
    OverflowConns --> TotalCap
    
    TotalCap --> PG
```

**Sources:** [backend/app/database.py:45-142]() [backend/app/config.py:43-67]()

### Engine Creation and Caching

The `get_engine()` function implements thread-safe engine creation with caching using an `asyncio.Lock` mechanism.

**Engine Creation Flow**
```mermaid
sequenceDiagram
    participant Req as "Request Handler"
    participant GetEngine as "get_engine(user_id)"
    participant Cache as "_engine_cache dict"
    participant Lock as "_cache_lock"
    participant Factory as "create_async_engine"
    
    Req->>GetEngine: get_engine(user_id)
    GetEngine->>Cache: Check cache_key='shared_postgres'
    
    alt Engine exists in cache
        Cache-->>GetEngine: Return cached engine
        GetEngine-->>Req: engine
    else Engine not cached
        GetEngine->>Lock: async with _cache_lock
        Lock->>GetEngine: Acquired lock
        GetEngine->>Cache: Double-check cache
        
        alt Still not in cache
            GetEngine->>Factory: create_async_engine(DATABASE_URL, **engine_args)
            Factory-->>GetEngine: AsyncEngine instance
            GetEngine->>Cache: _engine_cache['shared_postgres'] = engine
            Cache-->>GetEngine: engine
        end
        
        GetEngine->>Lock: Release lock
        GetEngine-->>Req: engine
    end
```

**Key Implementation Details:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `pool_size` | 50 | Core connections maintained in pool (PostgreSQL) [backend/app/database.py:97]() |
| `max_overflow` | 30 | Additional connections when pool exhausted (PostgreSQL) [backend/app/database.py:98]() |
| `pool_timeout` | 90s | Max wait time for connection availability [backend/app/database.py:99]() |
| `pool_recycle` | 1800s | Recycle connections after 30 minutes [backend/app/database.py:101]() |
| `pool_pre_ping` | `True` | Test connection validity before use [backend/app/database.py:100]() |
| `pool_use_lifo` | `True` | LIFO strategy for better connection reuse [backend/app/database.py:102]() |
| `pool_reset_on_return` | `"rollback"` | Auto-rollback on connection return [backend/app/database.py:103]() |

**Sources:** [backend/app/database.py:45-142]() [backend/app/config.py:46-57]()

---

## Multi-User Data Isolation

### Application-Level Filtering

All database tables containing user data include a `user_id` column. The system enforces data isolation by automatically filtering queries based on the authenticated user's ID, extracted from `request.state.user_id`.

**Isolation Architecture**
```mermaid
graph TB
    subgraph "Authentication Layer"
        AuthMiddleware["AuthMiddleware"]
        RequestState["request.state.user_id<br/>(set by middleware)"]
    end
    
    subgraph "Database Dependency"
        GetDB["get_db(request)"]
        UserIDExtract["user_id = getattr(request.state, 'user_id')"]
        GetEngineCall["engine = await get_engine(user_id)"]
        SessionFactory["AsyncSessionLocal = async_sessionmaker(engine)"]
    end
    
    subgraph "Database Tables"
        Projects["projects table<br/>(user_id='alice')"]
        Chapters["chapters table<br/>(user_id='alice')"]
        Characters["characters table<br/>(user_id='alice')"]
        Outlines["outlines table<br/>(user_id='alice')"]
        
        ProjectsB["projects table<br/>(user_id='bob')"]
        ChaptersB["chapters table<br/>(user_id='bob')"]
    end
    
    subgraph "SQLAlchemy Query Layer"
        QueryFilter["SELECT * FROM projects<br/>WHERE user_id = 'alice'"]
    end
    
    subgraph "Shared Data"
        WritingStyles["writing_styles table<br/>(user_id IS NULL)<br/>Global Presets"]
        RelTypes["relationship_types table<br/>(user_id IS NULL)<br/>Global Types"]
    end
    
    AuthMiddleware --> RequestState
    RequestState --> GetDB
    GetDB --> UserIDExtract
    UserIDExtract --> GetEngineCall
    GetEngineCall --> SessionFactory
    
    SessionFactory --> QueryFilter
    QueryFilter --> Projects
    QueryFilter --> Chapters
    QueryFilter --> Characters
    QueryFilter --> Outlines
    
    QueryFilter -.does not access.-> ProjectsB
    QueryFilter -.does not access.-> ChaptersB
    
    QueryFilter -.reads global data.-> WritingStyles
    QueryFilter -.reads global data.-> RelTypes
```

**Sources:** [backend/app/database.py:145-154]() [backend/app/database.py:226-344]()

### Global Shared Data

Some data is globally shared across all users using `user_id=NULL`:

| Data Type | Table | Initialization Function | Usage |
|-----------|-------|------------------------|-------|
| Writing Style Presets | `writing_styles` | `_init_global_writing_styles()` | Preset styles like "natural", "classical" [backend/app/database.py:291-344]() |
| Relationship Types | `relationship_types` | `_init_relationship_types()` | Preset relationships like "父亲", "朋友" [backend/app/database.py:226-287]() |

**Sources:** [backend/app/database.py:226-344]()

---

## Session Lifecycle Management

### get_db() Dependency

The `get_db()` function is a FastAPI dependency that manages the complete session lifecycle for each request.

**Session Lifecycle**
```mermaid
sequenceDiagram
    participant Endpoint as "API Endpoint"
    participant GetDB as "get_db(request)"
    participant Stats as "_session_stats dict"
    participant SessionFactory as "AsyncSessionLocal"
    participant Session as "AsyncSession instance"
    
    Endpoint->>GetDB: Inject dependency
    GetDB->>GetDB: user_id = request.state.user_id
    
    alt user_id is None
        GetDB-->>Endpoint: HTTPException 401
    end
    
    GetDB->>GetDB: engine = await get_engine(user_id)
    GetDB->>SessionFactory: Create AsyncSessionLocal
    GetDB->>Session: session = AsyncSessionLocal()
    
    GetDB->>Stats: _session_stats['created'] += 1
    GetDB->>Stats: _session_stats['active'] += 1
    
    GetDB-->>Endpoint: yield session
    
    Note over Endpoint: Endpoint uses session
    
    alt GeneratorExit (SSE disconnect)
        GetDB->>Stats: _session_stats['generator_exits'] += 1
        GetDB->>Session: if in_transaction: rollback()
    else Exception during request
        GetDB->>Stats: _session_stats['errors'] += 1
        GetDB->>Session: if in_transaction: rollback()
    end
    
    GetDB->>Session: Check if in_transaction
    
    alt Transaction still active
        GetDB->>Session: await session.rollback()
    end
    
    GetDB->>Session: await session.close()
    GetDB->>Stats: _session_stats['closed'] += 1
    GetDB->>Stats: _session_stats['active'] -= 1
```

**Sources:** [backend/app/database.py:145-224]()

---

## Database Health Monitoring

### get_database_stats() Function

The `get_database_stats()` function provides comprehensive monitoring data, including session metrics and pool utilization.

**Health Monitoring System**
```mermaid
graph TB
    subgraph "Statistics Collection"
        GetStats["get_database_stats()"]
        
        subgraph "Session Metrics"
            SessionCreated["created: total sessions"]
            SessionClosed["closed: total closed"]
            SessionActive["active: current active"]
            SessionErrors["errors: error count"]
            SessionGenExit["generator_exits: SSE disconnects"]
        end
        
        subgraph "Pool Metrics"
            PoolSize["size: current pool size"]
            CheckedIn["checked_in: available connections"]
            CheckedOut["checked_out: in-use connections"]
            Overflow["overflow: overflow connections"]
            UsagePercent["usage_percent: utilization %"]
        end
        
        subgraph "Health Assessment"
            Status["status: healthy/warning/critical"]
            Warnings["warnings: list of warnings"]
            ErrorRate["error_rate: percentage"]
        end
    end
    
    subgraph "Health Checks"
        Check1["active > leak_threshold<br/>→ status = critical"]
        Check2["active > max_active<br/>→ status = warning"]
        Check3["usage_percent > 95%<br/>→ status = critical"]
        Check4["usage_percent > 90%<br/>→ status = warning"]
        Check5["error_rate > 5%<br/>→ status = warning"]
    end
    
    GetStats --> SessionCreated
    GetStats --> SessionClosed
    GetStats --> SessionActive
    GetStats --> SessionErrors
    GetStats --> SessionGenExit
    
    GetStats --> PoolSize
    GetStats --> CheckedIn
    GetStats --> CheckedOut
    GetStats --> Overflow
    GetStats --> UsagePercent
    
    SessionActive --> Check1
    SessionActive --> Check2
    UsagePercent --> Check3
    UsagePercent --> Check4
    SessionErrors --> Check5
    
    Check1 --> Status
    Check2 --> Status
    Check3 --> Status
    Check4 --> Status
    Check5 --> Status
```

**Leak Detection Thresholds:**

| Threshold | Value | Action |
|-----------|-------|--------|
| `database_session_max_active` | 50 | Log warning [backend/app/config.py:59]() |
| `database_session_leak_threshold` | 100 | Log critical alert [backend/app/config.py:60]() |

**Sources:** [backend/app/database.py:382-473]() [backend/app/config.py:59-61]()

---

## Database Initialization and Migrations

### init_db() Workflow

The `init_db()` function handles table creation via `Base.metadata.create_all` and the insertion of preset data during system setup.

**Sources:** [backend/app/database.py:347-366]() [backend/app/database.py:226-344]()

### Alembic Migration Profiles

The system maintains independent migration profiles for PostgreSQL and SQLite to handle dialect-specific differences.

| Profile | Config File | Script Location | Batch Mode |
|---------|-------------|-----------------|------------|
| PostgreSQL | `alembic-postgres.ini` | `alembic/postgres` | `False` [backend/alembic/postgres/env.py:69]() |
| SQLite | `alembic-sqlite.ini` | `alembic/sqlite` | `True` [backend/alembic/sqlite/env.py:56]() |

**Sources:** [backend/alembic-postgres.ini:1-13]() [backend/alembic-sqlite.ini:1-13]() [backend/alembic/README:1-145]()

### Manual Setup Scripts

For PostgreSQL environments, setup scripts automate database and extension creation.

| Script | Purpose |
|--------|---------|
| `backend/scripts/init_postgres.sql` | SQL script to enable `uuid-ossp` and `pg_trgm` extensions [backend/scripts/init_postgres.sql:1-22]() |

---

## Performance and Resilience

### Connection Pool Configuration

The connection pool is optimized for production high-concurrency scenarios.

**SQLite Optimization (WAL Mode):**
When using SQLite, the system automatically enables **Write-Ahead Logging (WAL)** mode to improve read/write concurrency.

```python
# SQLite WAL Mode Configuration
cursor.execute("PRAGMA journal_mode=WAL")
cursor.execute("PRAGMA synchronous=NORMAL")
cursor.execute("PRAGMA busy_timeout=30000") # 30s timeout
```

**Sources:** [backend/app/database.py:124-141]()

### Special Handling: GeneratorExit

SSE streaming endpoints (used for AI generation) can disconnect mid-stream. The `get_db` dependency handles this by:
1. Catching `GeneratorExit` [backend/app/database.py:177]().
2. Incrementing the `generator_exits` statistic [backend/app/database.py:178]().
3. Rolling back any active transaction to prevent partial data corruption [backend/app/database.py:182]().
4. Ensuring the session is closed.

**Sources:** [backend/app/database.py:176-185]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/foreshadows.py
- backend/app/models/chapter.py
- backend/app/models/character.py
- backend/app/models/foreshadow.py
- backend/app/models/memory.py
- backend/app/models/project.py
- backend/app/models/relationship.py
- backend/app/models/user.py
- backend/app/models/writing_style.py
- backend/app/schemas/foreshadow.py
- backend/app/schemas/project.py
- backend/app/schemas/relationship.py
- backend/app/schemas/writing_style.py
- backend/app/services/character_state_update_service.py
- backend/app/user_password.py

</details>



## Purpose and Scope

This document describes the data model used in MuMuAINovel, including all database entities, their relationships, and the multi-user data isolation strategy. It covers the structure of Projects, Chapters, Outlines, Characters, and specialized subsystems like Foreshadowing and Writing Styles.

For database session management and connection pooling, see Database Architecture. For API endpoints that interact with these entities, see API Reference.

---

## Multi-User Data Isolation Strategy

MuMuAINovel uses **PostgreSQL with application-level data isolation**. All users share a single PostgreSQL database with a unified connection pool, and data isolation is enforced through `user_id` filtering at the application layer.

### Shared Database Architecture

```mermaid
graph TB
    subgraph "All_Users"
        UserA["User A"]
        UserB["User B"]
        UserN["User N"]
    end
    
    subgraph "Shared_Engine_Layer"
        SharedEngine["shared_postgres_engine<br/>cache_key: 'shared_postgres'"]
        ConnectionPool["SQLAlchemy_QueuePool<br/>pool_size: 50<br/>max_overflow: 30"]
    end
    
    subgraph "PostgreSQL_Database"
        Projects["projects_table<br/>user_id_column"]
        Chapters["chapters_table<br/>user_id_column"]
        Characters["characters_table<br/>user_id_column"]
        Outlines["outlines_table<br/>user_id_column"]
    end
    
    UserA --> SharedEngine
    UserB --> SharedEngine
    UserN --> SharedEngine
    
    SharedEngine --> ConnectionPool
    ConnectionPool --> Projects
    ConnectionPool --> Chapters
    ConnectionPool --> Characters
    ConnectionPool --> Outlines
```

**Sources:** [backend/app/models/user.py:9-22](), [backend/app/models/project.py:8-44]()

---

### Application-Level Data Isolation

Data isolation is enforced through SQLAlchemy query filtering. The `user_id` is a primary filter for all business entities including `Project`, `Chapter`, and `Character`.

Some entities like `RelationshipType` use `user_id = NULL` or are system-wide to indicate globally shared data. Global settings for user passwords are managed via a specialized session that targets a global user identifier.

**Sources:** [backend/app/models/project.py:13-13](), [backend/app/models/relationship.py:12-20](), [backend/app/models/user.py:13-13](), [backend/app/user_password.py:26-35]()

---

## Core Entities

### User and Authentication

The `User` entity stores profile information, while `UserPassword` handles hashed credentials using PBKDF2 with SHA256.

```mermaid
erDiagram
    "User" ||--o| "UserPassword" : "has_credentials"
    "User" {
        string user_id PK "linuxdo_{id} or local_{id}"
        string username "Unique username"
        string display_name "Display name"
        string avatar_url "Avatar link"
        int trust_level "LinuxDO trust level"
        boolean is_admin "Admin flag"
        string linuxdo_id "OAuth ID"
        datetime created_at "Creation time"
        datetime last_login "Last login time"
    }
    "UserPassword" {
        string user_id PK "FK to User"
        string password_hash "pbkdf2_sha256 hash"
        boolean has_custom_password "Flag for default password"
    }
```

**Sources:** [backend/app/models/user.py:9-47](), [backend/app/user_password.py:37-60]()

---

### Project Entity

The `Project` entity represents a novel project and serves as the root container for all related data.

#### Project Fields

```mermaid
erDiagram
    "Project" {
        string id PK "UUID"
        string user_id "Owner ID"
        string title "Title"
        string description "Description"
        string theme "Theme"
        string genre "Genre"
        int target_words "Target"
        int current_words "Calculated"
        string status "planning/writing/etc"
        string wizard_status "incomplete/completed"
        int wizard_step "0-4"
        string outline_mode "one-to-one/one-to-many"
        string world_time_period "World Building"
        string world_location "World Building"
        string world_atmosphere "World Building"
        string world_rules "World Building"
        int chapter_count "Config"
        string narrative_perspective "Config"
        string cover_status "none/generating/ready/failed"
    }
```

The `outline_mode` field determines whether an outline entry maps to exactly one chapter (`one-to-one`) or multiple chapters (`one-to-many`).

**Sources:** [backend/app/models/project.py:8-58]()

---

### Chapter Entity

The `Chapter` entity stores chapter content and supports **one-to-many outline expansion** through the `expansion_plan` field.

```mermaid
erDiagram
    "Chapter" {
        string id PK "UUID"
        string project_id FK "FK to Project"
        int chapter_number "Global sequence"
        string title "Title"
        string content "Text"
        string summary "AI Summary"
        int word_count "Calculated"
        string status "draft/completed"
        string outline_id FK "FK to Outline"
        int sub_index "Sub-index for outline"
        text expansion_plan "JSON structure"
    }
```

**Key Fields:**
- `outline_id`: Links the chapter to its parent outline [backend/app/models/chapter.py:22-22]().
- `sub_index`: Used in `one-to-many` mode to order multiple chapters belonging to the same outline [backend/app/models/chapter.py:23-23]().
- `expansion_plan`: Stores JSON data including `key_events`, `character_focus`, and `scenes` used by the AI to generate content [backend/app/models/chapter.py:26-26]().

**Sources:** [backend/app/models/chapter.py:8-32]()

---

### Character and Organization Entities

MuMuAINovel uses a unified `Character` model where organizations are specialized character entities linked to extended organizational metadata.

```mermaid
erDiagram
    "Character" ||--o| "Organization" : "is_represented_by"
    "Organization" ||--o{ "OrganizationMember" : "has"
    "Character" ||--o{ "OrganizationMember" : "belongs_to"
    "Character" {
        string id PK "UUID"
        string project_id FK "FK to Project"
        string name "Name"
        boolean is_organization "Type flag"
        string role_type "protagonist/supporting/antagonist"
        text personality "Traits"
        text background "History"
        string status "active/deceased/missing"
        text current_state "Psychological state"
    }
    "Organization" {
        string id PK "UUID"
        string character_id FK "Unique FK to Character"
        string parent_org_id FK "Self-referential FK"
        int level "Hierarchy level"
        int power_level "0-100"
        string location "Base"
        string motto "Slogan"
    }
    "OrganizationMember" {
        string id PK "UUID"
        string organization_id FK "FK to Organization"
        string character_id FK "FK to Character"
        string position "Job title"
        int rank "Numeric rank"
        int loyalty "0-100"
    }
```

**Dynamic State Updates:**
The system includes a `CharacterStateUpdateService` that parses chapter analysis to automatically update character `current_state`, `status`, and relationship `intimacy_level`.

**Sources:** [backend/app/models/character.py:8-54](), [backend/app/models/relationship.py:59-116](), [backend/app/services/character_state_update_service.py:33-165]()

---

## Specialized Data Subsystems

### Foreshadowing System

The `Foreshadow` model manages the "planting" and "resolving" of plot points. It supports AI reminders during generation.

```mermaid
erDiagram
    "Foreshadow" {
        string id PK
        string project_id FK
        string title "Title"
        string content "Description"
        string status "pending/planted/resolved/abandoned"
        int plant_chapter_number "Target Plant"
        int target_resolve_chapter_number "Target Resolve"
        boolean is_long_term "Flag"
        int urgency "0-3"
        json related_characters "List of names"
    }
```

**Sources:** [backend/app/models/foreshadow.py:9-89](), [backend/app/schemas/foreshadow.py:8-32]()

---

### Writing Style System

The `WritingStyle` model allows users to define or select preset prose styles. Styles can be global (`user_id` is NULL) or user-specific.

```mermaid
erDiagram
    "WritingStyle" {
        int id PK
        string user_id FK "Owner or NULL"
        string name "Natural/Classical/etc"
        string style_type "preset/custom"
        text prompt_content "Style instructions"
        int order_index "Sort order"
    }
```

**Sources:** [backend/app/models/writing_style.py:7-21](), [backend/app/schemas/writing_style.py:37-51]()

---

## Complete Entity Relationship Diagram (Code Space)

This diagram bridges the system logic by mapping the primary backend models.

```mermaid
erDiagram
    "User" ||--o{ "Project" : "owns"
    "Project" ||--o{ "Chapter" : "contains"
    "Project" ||--o{ "Character" : "includes"
    "Project" ||--o{ "Foreshadow" : "tracks"
    "Project" ||--o{ "WritingStyle" : "applies"
    "Chapter" ||--o{ "Foreshadow" : "plants_at"
    "Chapter" ||--o{ "Foreshadow" : "resolves_at"
    "Character" ||--o{ "CharacterRelationship" : "relates_to"
    "CharacterRelationship" }o--|| "RelationshipType" : "categorized_by"
    "Character" ||--o| "Organization" : "represents"
    "Organization" ||--o{ "OrganizationMember" : "contains"

    "Project" {
        string id
        string user_id
        string outline_mode
    }
    "Chapter" {
        string id
        int chapter_number
        text expansion_plan
    }
    "Foreshadow" {
        string id
        string status
        int urgency
    }
```

**Sources:** [backend/app/models/project.py:8-44](), [backend/app/models/chapter.py:8-32](), [backend/app/models/character.py:8-54](), [backend/app/models/foreshadow.py:9-89](), [backend/app/models/relationship.py:25-56]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- backend/.env.example
- backend/requirements.txt
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx

</details>



This document provides a comprehensive overview of MuMuAINovel's core features and workflows. It describes the major functional capabilities of the system and how they integrate to support AI-assisted novel creation from initial concept through completed chapters.

For detailed API specifications, see [API Reference](#8). For AI integration details including prompt engineering and streaming, see [AI Integration](#5). For frontend component implementation, see [Frontend Guide](#6).

## Overview

MuMuAINovel provides several primary feature areas that work together to support the complete novel writing workflow:

| Feature | Primary Purpose | Key Components |
|---------|----------------|----------------|
| **Project Creation Wizard** | Guided AI-assisted project initialization | `wizard_stream.py`, `ProjectWizardNew.tsx` |
| **Inspiration Mode** | Conversational AI-assisted project creation | `inspiration.py`, `Inspiration.tsx` |
| **Outline Management** | Story structure planning and expansion | `outlines.py`, `Outline.tsx` |
| **Chapter Writing** | AI-generated chapter content with context awareness | `chapters.py`, `Chapters.tsx` |
| **Chapter Analysis** | Plot memory extraction and semantic storage | `PlotAnalyzer`, `ChapterAnalysis.tsx` |
| **Character Management** | Profiles, relationships, and organizations | `characters.py`, `Characters.tsx`, `Relationships.tsx` |
| **Writing Styles** | Customizable AI writing style presets | `WritingStyle` model, `WritingStyles.tsx` |

These features share common infrastructure including the `AIService` abstraction layer [backend/app/services/ai_service.py:20-50](), `PromptService` template system [backend/app/services/prompt_service.py:10-30](), and PostgreSQL database management for multi-user isolation [backend/app/database.py:15-40]().

## Feature Architecture

### Feature-to-Code Mapping

```mermaid
graph TB
    subgraph "Feature Layer"
        ProjectWizard["Project Creation Wizard"]
        InspirationMode["Inspiration Mode"]
        OutlineMgmt["Outline Management"]
        ChapterWrite["Chapter Writing"]
        ChapterAnalysis["Chapter Analysis System"]
        CharacterMgmt["Character & Relationship Management"]
        StyleMgmt["Writing Styles"]
    end
    
    subgraph "Frontend Components (frontend/src/pages/)"
        WizardUI["ProjectWizardNew.tsx"]
        InspirationUI["Inspiration.tsx"]
        OutlineUI["Outline.tsx"]
        ChapterUI["Chapters.tsx"]
        AnalysisUI["ChapterAnalysis.tsx"]
        CharacterUI["Characters.tsx<br/>Relationships.tsx<br/>Organizations.tsx"]
        StyleUI["WritingStyles.tsx"]
    end
    
    subgraph "Backend API Routes (backend/app/api/)"
        WizardAPI["wizard_stream.py<br/>/api/wizard-stream/*"]
        InspirationAPI["inspiration.py<br/>/api/inspiration/*"]
        OutlineAPI["outlines.py<br/>/api/outlines/*"]
        ChapterAPI["chapters.py<br/>/api/chapters/*"]
        CharacterAPI["characters.py<br/>/api/characters/*<br/>/api/relationships/*<br/>/api/organizations/*"]
        ProjectAPI["projects.py<br/>/api/projects/*"]
    end
    
    subgraph "Service Layer (backend/app/services/)"
        AIServiceLayer["ai_service.py<br/>AIService class"]
        PromptServiceLayer["prompt_service.py<br/>PromptService class"]
        PlotAnalyzerLayer["plot_analyzer.py<br/>PlotAnalyzer class"]
    end
    
    subgraph "Data Models (backend/app/models/)"
        ProjectModel["project.py<br/>Project"]
        OutlineModel["outline.py<br/>Outline"]
        ChapterModel["chapter.py<br/>Chapter"]
        CharacterModel["character.py<br/>Character<br/>CharacterRelationship<br/>Organization"]
        StyleModel["writing_style.py<br/>WritingStyle"]
        MemoryModel["memory.py<br/>Memory"]
    end
    
    ProjectWizard --> WizardUI
    InspirationMode --> InspirationUI
    OutlineMgmt --> OutlineUI
    ChapterWrite --> ChapterUI
    ChapterAnalysis --> AnalysisUI
    CharacterMgmt --> CharacterUI
    StyleMgmt --> StyleUI
    
    WizardUI --> WizardAPI
    InspirationUI --> InspirationAPI
    OutlineUI --> OutlineAPI
    ChapterUI --> ChapterAPI
    AnalysisUI --> ChapterAPI
    CharacterUI --> CharacterAPI
    StyleUI --> ProjectAPI
    
    WizardAPI --> AIServiceLayer
    InspirationAPI --> AIServiceLayer
    OutlineAPI --> AIServiceLayer
    ChapterAPI --> AIServiceLayer
    
    AIServiceLayer --> PromptServiceLayer
    ChapterAPI --> PlotAnalyzerLayer
    PlotAnalyzerLayer --> MemoryModel
    
    WizardAPI --> ProjectModel
    WizardAPI --> CharacterModel
    OutlineAPI --> OutlineModel
    ChapterAPI --> ChapterModel
    CharacterAPI --> CharacterModel
    ProjectAPI --> StyleModel
```

**Sources:** [backend/app/main.py:128-160](), [frontend/src/pages/ProjectList.tsx:45-53](), [backend/app/services/ai_service.py:20-40](), [README.md:67-77]()

### Feature Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Wizard as "Project Wizard<br/>(wizard_stream.py)"
    participant Outline as "Outline Mgmt<br/>(outlines.py)"
    participant Chapter as "Chapter Writing<br/>(chapters.py)"
    participant Analyzer as "Plot Analyzer<br/>(plot_analyzer.py)"
    participant AI as "AIService"
    participant DB as "PostgreSQL & ChromaDB"
    
    Note over User,DB: Complete Novel Creation Flow
    
    User->>Wizard: "Start wizard (step 0-3)"
    Wizard->>AI: "generate_world_building()"
    AI-->>Wizard: "World data (SSE stream)"
    Wizard->>DB: "Save to Project fields"
    
    Wizard->>AI: "generate_characters()"
    AI-->>Wizard: "Character list (SSE stream)"
    Wizard->>DB: "Save to Character table"
    
    User->>Outline: "Generate Expansion Plan"
    Outline->>AI: "generate_expansion_plan()"
    AI-->>Outline: "Scene breakdowns"
    Outline->>DB: "Save to Outline structure"
    
    User->>Chapter: "Generate chapter 1"
    Chapter->>AI: "generate_chapter(outline, characters)"
    AI-->>Chapter: "Chapter content (SSE stream)"
    Chapter->>DB: "Save to Chapter table"
    
    Chapter->>Analyzer: "Analyze Chapter 1"
    Analyzer->>AI: "extract_memories()"
    AI-->>Analyzer: "Plot points & character arcs"
    Analyzer->>DB: "Store in ChromaDB (Vector)"
    
    User->>Chapter: "Generate chapter 2"
    Chapter->>Analyzer: "query_relevant_memories()"
    Analyzer-->>Chapter: "Context from Chapter 1"
    Chapter->>AI: "generate_chapter(context, outline)"
    AI-->>Chapter: "Chapter 2 content"
    Chapter->>DB: "Save to Chapter table"
```

**Sources:** [backend/app/api/wizard_stream.py:20-60](), [frontend/src/pages/WorldSetting.tsx:35-94](), [README.md:110-127]()

## Feature Details

### Project Creation Wizard
The wizard provides a 4-step guided process for initializing novel projects with AI assistance. It uses Server-Sent Events (SSE) to stream generation for world-building, characters, and initial outlines. Users can regenerate world settings via `wizardStreamApi.regenerateWorldBuildingStream` [frontend/src/pages/WorldSetting.tsx:50-84]().
For details, see [Project Creation Wizard](#4.1).

**Sources:** [backend/app/api/wizard_stream.py:1-50](), [frontend/src/pages/WorldSetting.tsx:35-120]()

### Inspiration Mode
A conversational alternative to the structured wizard. It allows users to iterate on ideas through a step-by-step dialogue with the AI, generating multiple options for themes, settings, and plots before finalizing a project [README.md:114]().
For details, see [Inspiration Mode](#4.2).

**Sources:** [backend/app/api/inspiration.py:10-40](), [README.md:114]()

### Outline Management
Supports the full lifecycle of story planning, including initial generation, manual CRUD operations, and reordering. It features two modes: one-to-one (simple chapter summaries) and one-to-many (detailed expansion).
For details, see [Outline Management](#4.3).

**Sources:** [backend/app/api/outlines.py:1-100](), [README.md:70]()

### Outline Expansion System
The expansion system takes a high-level outline and breaks it down into a detailed "Expansion Plan." This plan includes scene-by-scene breakdowns, character appearances, and specific plot beats to guide precise chapter generation.
For details, see [Outline Expansion System](#4.4).

**Sources:** [backend/app/api/outlines.py:230-300](), [README.md:119]()

### Chapter Writing
The core generation engine for novel content. It supports streaming generation, batch generation for multiple chapters, and smart context building that incorporates world settings, characters, and previous plot points. It includes word count limits [README.md:118]() and rewrite suggestions [README.md:120]().
For details, see [Chapter Writing](#4.5).

**Sources:** [backend/app/api/chapters.py:100-250](), [README.md:72]()

### Chapter Analysis System
Powered by the `PlotAnalyzer`, this system automatically extracts key plot points, character developments, and "memories" from generated chapters. These are stored in a semantic vector database (ChromaDB) [backend/requirements.txt:30]() to maintain long-term narrative consistency.
For details, see [Chapter Analysis System](#4.6).

**Sources:** [backend/app/services/plot_analyzer.py:1-100](), [backend/requirements.txt:30]()

### Character and Relationship Management
A comprehensive database for story actors. It manages detailed character profiles, complex multi-way relationships, and organizational hierarchies [README.md:71](). It also supports importing/exporting character and organization cards [README.md:123]().
For details, see [Character and Relationship Management](#4.7).

**Sources:** [backend/app/api/characters.py:1-150](), [README.md:123]()

### Writing Styles
Allows users to control the "voice" of the AI. It includes preset styles and allows for custom style creation [README.md:115]() by defining specific prompt instructions that are injected into the generation process.
For details, see [Writing Styles](#4.8).

**Sources:** [backend/app/models/writing_style.py:1-60](), [README.md:115]()

---

# Page: Project Creation Wizard

# Project Creation Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- backend/app/api/characters.py
- backend/app/api/wizard_stream.py
- backend/requirements.txt
- frontend/src/components/AIProjectGenerator.tsx
- frontend/src/components/SSEProgressModal.tsx
- frontend/src/pages/Inspiration.tsx
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/ProjectWizardNew.tsx
- frontend/src/pages/WorldSetting.tsx

</details>



## Purpose and Scope

The Project Creation Wizard provides a structured interface for creating new novel projects with AI-guided generation of world-building, characters, and outlines. Users fill out a form with basic project information (title, description, theme, genre, etc.), and the system automatically generates a complete project setup through three sequential phases using Server-Sent Events (SSE) for real-time progress updates.

This document covers the **structured form-based wizard** (`/wizard` route). For the alternative conversational AI-assisted creation mode, see Inspiration Mode. For details on outline generation and expansion, see Outline Management and Outline Expansion System.

**Sources**: [frontend/src/pages/ProjectWizardNew.tsx:1-115](), [backend/app/api/wizard_stream.py:1-26]()

---

## System Architecture

### Component Overview

The wizard architecture bridges the React frontend components with FastAPI backend generators through a specialized SSE streaming layer.

Title: Project Creation Wizard Architecture
```mermaid
graph TB
    subgraph "Frontend Components"
        WizardForm["ProjectWizardNew<br/>(Form Page)"]
        AIGenerator["AIProjectGenerator<br/>(Orchestrator)"]
        ProgressModal["SSEProgressModal<br/>(Progress Display)"]
        SSEClient["wizardStreamApi<br/>(SSE Client)"]
    end
    
    subgraph "Backend API Routes"
        WorldRoute["/wizard-stream/world-building<br/>POST"]
        CharRoute["/wizard-stream/characters<br/>POST"]
        OutlineRoute["/wizard-stream/complete-outline<br/>POST"]
    end
    
    subgraph "Backend Generators"
        WorldGen["world_building_generator()<br/>AsyncGenerator"]
        CharGen["characters_generator()<br/>AsyncGenerator"]
        OutlineGen["complete_outline_generator()<br/>AsyncGenerator"]
    end
    
    subgraph "Core Services"
        AIService["AIService<br/>generate_text_stream()"]
        PromptService["PromptService<br/>get_template()"]
    end
    
    subgraph "Data Layer"
        DB[("PostgreSQL DB")]
        Project["Project Model<br/>wizard_status"]
        Character["Character Model"]
        Outline["Outline Model"]
    end
    
    WizardForm -->|1. Submit Form| AIGenerator
    AIGenerator -->|2. Call SSE APIs| SSEClient
    SSEClient -->|3. HTTP SSE| WorldRoute
    SSEClient -->|4. HTTP SSE| CharRoute
    SSEClient -->|5. HTTP SSE| OutlineRoute
    
    WorldRoute --> WorldGen
    CharRoute --> CharGen
    OutlineRoute --> OutlineGen
    
    WorldGen --> PromptService
    WorldGen --> AIService
    CharGen --> PromptService
    CharGen --> AIService
    OutlineGen --> PromptService
    OutlineGen --> AIService
    
    WorldGen -->|Save| Project
    CharGen -->|Save| Character
    OutlineGen -->|Save| Outline
    
    Project --> DB
    Character --> DB
    Outline --> DB
    
    AIGenerator -->|6. Display Progress| ProgressModal
```

**Sources**: [frontend/src/pages/ProjectWizardNew.tsx:16-103](), [backend/app/api/wizard_stream.py:25-46](), [frontend/src/components/AIProjectGenerator.tsx:1-73]()

### Key Code Entities

| Component | File | Key Entities | Responsibility |
|-----------|------|-------------|----------------|
| **Frontend Form** | `ProjectWizardNew.tsx` | `ProjectWizardNew`, `WizardBasicInfo` | Collect user input, validate form [frontend/src/pages/ProjectWizardNew.tsx:16-135]() |
| **Generation Orchestrator** | `AIProjectGenerator.tsx` | `AIProjectGenerator`, `GenerationSteps` | Coordinate three-phase workflow [frontend/src/components/AIProjectGenerator.tsx:48-73]() |
| **SSE Client** | `frontend/src/services/api.ts` | `wizardStreamApi` | Handle SSE connections, parse events [frontend/src/components/AIProjectGenerator.tsx:5-5]() |
| **Backend Router** | `wizard_stream.py` | `router`, `APIRouter` | Define SSE endpoints [backend/app/api/wizard_stream.py:26-26]() |
| **World Generator** | `wizard_stream.py` | `world_building_generator()` | Phase 1: Generate world settings [backend/app/api/wizard_stream.py:42-46]() |
| **Character Generator** | `wizard_stream.py` | `characters_generator()` | Phase 2: Generate characters [backend/app/api/wizard_stream.py:289-293]() |
| **Outline Generator** | `wizard_stream.py` | `complete_outline_generator()` | Phase 3: Generate outlines [backend/app/api/wizard_stream.py:861-865]() |
| **SSE Progress UI** | `SSEProgressModal.tsx` | `SSEProgressModal` | Unified progress display component [frontend/src/components/SSEProgressModal.tsx:20-29]() |

**Sources**: [frontend/src/pages/ProjectWizardNew.tsx:1-135](), [frontend/src/components/AIProjectGenerator.tsx:1-73](), [backend/app/api/wizard_stream.py:1-865]()

---

## Three-Phase Generation Workflow

### Workflow Sequence

The generation follows a strict sequence: World -> Characters -> Outline. Each phase updates the `wizard_status` and `wizard_step` in the database to support resumption.

Title: Sequential Wizard Workflow
```mermaid
sequenceDiagram
    participant User
    participant Form as ProjectWizardNew
    participant Gen as AIProjectGenerator
    participant SSE as wizardStreamApi
    participant API as wizard_stream.py
    participant AI as AIService
    participant DB as PostgreSQL
    
    rect rgb(240, 248, 255)
        Note over User,DB: Phase 1: World Building
        User->>Form: Fill form & submit
        Form->>Gen: GenerationConfig
        Gen->>SSE: generateWorldBuildingStream()
        SSE->>API: POST /wizard-stream/world-building
        
        API->>AI: PromptService.get_template("WORLD_BUILDING")
        API->>AI: generate_text_stream(base_prompt)
        
        loop Streaming
            AI-->>API: Content chunks
            API-->>SSE: SSE events (generating_chunk, progress)
            SSE-->>Gen: onProgress(), onResult()
        end
        
        API->>DB: INSERT Project (wizard_status='incomplete')
        API-->>SSE: Result with project_id
    end
    
    rect rgb(240, 255, 240)
        Note over User,DB: Phase 2: Characters
        Gen->>SSE: generateCharactersStream()
        SSE->>API: POST /wizard-stream/characters
        
        API->>AI: generate_text_stream(batch_prompt)
        AI-->>API: Character JSON
        
        API->>DB: INSERT Characters + CharacterRelationship
        API->>DB: UPDATE Project (wizard_step=2)
        API-->>SSE: Result with characters[]
    end
    
    rect rgb(255, 248, 240)
        Note over User,DB: Phase 3: Outline
        Gen->>SSE: generateCompleteOutlineStream()
        SSE->>API: POST /wizard-stream/complete-outline
        
        API->>AI: generate_text_stream(outline_prompt)
        AI-->>API: Outline JSON
        API->>DB: INSERT Outline
        
        API->>DB: UPDATE Project (wizard_status='completed')
        API-->>SSE: Result with outlines[]
        Gen->>User: Navigate to /project/:id
    end
```

**Sources**: [frontend/src/components/AIProjectGenerator.tsx:106-183](), [backend/app/api/wizard_stream.py:42-255](), [backend/app/api/wizard_stream.py:289-858](), [backend/app/api/wizard_stream.py:861-1529]()

### Phase Progression Table

| Phase | Route | Generator Function | Progress Range | Database Changes | `wizard_step` |
|-------|-------|-------------------|----------------|-----------------|-------------|
| **World Building** | `/wizard-stream/world-building` | `world_building_generator()` | 0-33% | Create `Project`, set world fields [backend/app/api/wizard_stream.py:238-241]() | 0 → 1 |
| **Characters** | `/wizard-stream/characters` | `characters_generator()` | 33-66% | Create `Character`, `CharacterRelationship`, `Organization` [backend/app/api/wizard_stream.py:806-810]() | 1 → 2 |
| **Outline** | `/wizard-stream/complete-outline` | `complete_outline_generator()` | 66-100% | Create `Outline`, optionally `Chapter` [backend/app/api/wizard_stream.py:1471-1475]() | 2 → 3 |

**Sources**: [backend/app/api/wizard_stream.py:29-1529](), [frontend/src/components/AIProjectGenerator.tsx:150-175]()

---

## Frontend Implementation

### ProjectWizardNew Component

The entry point is a form-based page that collects project metadata using Ant Design components. It supports resuming projects that were started but not finished by checking the `project_id` URL parameter.

**Key Form Fields**:
- **outline_mode**: `'one-to-one' | 'one-to-many'` - Determines if outlines are 1:1 with chapters or expanded later [frontend/src/pages/ProjectWizardNew.tsx:189-249]().
- **genre**: `Select mode="tags"` - Allows multiple genre tags [frontend/src/pages/ProjectWizardNew.tsx:163-186]().
- **character_count**: `InputNumber` - Number of characters to generate [frontend/src/pages/ProjectWizardNew.tsx:251-262]().

**Sources**: [frontend/src/pages/ProjectWizardNew.tsx:107-319](), [frontend/src/pages/ProjectWizardNew.tsx:37-44]()

### AIProjectGenerator Component

The orchestrator component manages the three-phase workflow with state tracking and `localStorage` persistence. It utilizes `wizardStreamApi` to communicate with the backend via SSE.

**State Management**:
```typescript
interface GenerationSteps {
  worldBuilding: GenerationStep;  // 'pending' | 'processing' | 'completed' | 'error'
  careers: GenerationStep;
  characters: GenerationStep;
  outline: GenerationStep;
}
```
[frontend/src/components/AIProjectGenerator.tsx:33-38]()

**Key Methods**:
- `handleAutoGenerate()`: Starts a new project generation workflow [frontend/src/components/AIProjectGenerator.tsx:113-113]().
- `handleResumeGenerate()`: Resumes incomplete projects by checking `wizard_step` from the backend [frontend/src/components/AIProjectGenerator.tsx:120-192]().
- `saveProgress()`: Persists `project_id` and `GenerationConfig` to `localStorage` [frontend/src/components/AIProjectGenerator.tsx:88-96]().

**Sources**: [frontend/src/components/AIProjectGenerator.tsx:48-192]()

---

## Backend Generator Implementation

### World Building Generator

**Function**: `world_building_generator()` [backend/app/api/wizard_stream.py:42-46]()

The generator uses the `WORLD_BUILDING` prompt template and supports MCP (Model Context Protocol) tool enhancement if enabled.

1. **Prompt Construction**: Fetches template and formats it with user input (title, theme, genre, description) [backend/app/api/wizard_stream.py:78-85]().
2. **Streaming**: Calls `user_ai_service.generate_text_stream()` and yields progress updates via `WizardProgressTracker` [backend/app/api/wizard_stream.py:116-126]().
3. **JSON Cleaning**: Uses `user_ai_service._clean_json_response()` to ensure valid JSON before parsing with `loads_json` [backend/app/api/wizard_stream.py:169-173]().
4. **Data Model**: Saves results into `Project` model fields: `world_time_period`, `world_location`, `world_atmosphere`, `world_rules` [backend/app/api/wizard_stream.py:238-241]().

**Sources**: [backend/app/api/wizard_stream.py:42-269](), [backend/app/services/json_helper.py:1-20]()

### Characters Generator

**Function**: `characters_generator()` [backend/app/api/wizard_stream.py:289-293]()

Generates characters and organizations in batches to manage context window and reliability.

1. **Batch Loop**: Iterates until the requested `character_count` is reached [backend/app/api/wizard_stream.py:384-386]().
2. **Relationship Network**: AI is prompted to link new characters to existing ones in the batch or project [backend/app/api/wizard_stream.py:448-460]().
3. **Validation**: Strictly validates that the returned JSON array matches the requested batch size [backend/app/api/wizard_stream.py:534-540]().
4. **Relationship Storage**: Creates `CharacterRelationship`, `Organization`, and `OrganizationMember` records after entities are flushed to the DB [backend/app/api/wizard_stream.py:719-810]().

**Sources**: [backend/app/api/wizard_stream.py:289-858]()

### Complete Outline Generator

**Function**: `complete_outline_generator()` [backend/app/api/wizard_stream.py:861-865]()

Generates the initial narrative structure based on the previously generated world-view and characters.

1. **Prompt Construction**: Includes character names and world rules to ensure narrative consistency [backend/app/api/wizard_stream.py:1003-1015]().
2. **Outline Mode Logic**: 
   - If `one-to-one`, it creates a `Chapter` for every `Outline` node immediately [backend/app/api/wizard_stream.py:1416-1430]().
   - If `one-to-many`, it creates the `Outline` structure but defers chapter creation to the expansion phase [backend/app/api/wizard_stream.py:1432-1433]().

**Sources**: [backend/app/api/wizard_stream.py:861-1529]()

---

## Error Handling and Retry

### SSE Progress Modal

The `SSEProgressModal` provides visual feedback during the long-running generation process. It displays a progress bar, status messages, and a "Cancel Task" button to abort the SSE stream [frontend/src/components/SSEProgressModal.tsx:20-29]().

### Smart Retry and Resumption

The `AIProjectGenerator` includes logic to resume from the last failed step.
- **Backend Persistence**: The `Project.wizard_step` (0-3) tracks progress [backend/app/api/wizard_stream.py:245]().
- **Frontend Logic**: Upon initialization, the component checks if a `resumeProjectId` is provided and queries the project status to skip completed phases [frontend/src/components/AIProjectGenerator.tsx:120-183]().

**Sources**: [frontend/src/components/SSEProgressModal.tsx:1-151](), [frontend/src/components/AIProjectGenerator.tsx:120-192](), [backend/app/api/wizard_stream.py:245-250]()

---

# Page: Inspiration Mode

# Inspiration Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/inspiration.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- frontend/src/components/AIProjectGenerator.tsx
- frontend/src/components/SSEProgressModal.tsx
- frontend/src/pages/Inspiration.tsx
- frontend/src/pages/ProjectWizardNew.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



This document describes the Inspiration Mode feature, a conversational AI-guided project creation workflow that uses a chat-style interface to collect project information through step-by-step dialogue.

**Scope**: This page covers the conversational project creation interface, AI-powered option generation, conversation caching, and the integration with the project generation pipeline. For the structured form-based project creation, see Project Creation Wizard. Both modes share the same `AIProjectGenerator` component for the final generation phase.

---

## Overview

Inspiration Mode provides an alternative project creation workflow that guides users through a natural conversation. Unlike the wizard's structured forms, this mode:

- Presents one question at a time in a chat interface.
- AI generates 3-10 contextual options at each step using the `inspirationApi` [backend/app/api/inspiration.py:44-49]().
- Users can select options or input custom values via a `TextArea` [frontend/src/pages/Inspiration.tsx:71-73]().
- Conversation state persists in `localStorage` for 24 hours [frontend/src/pages/Inspiration.tsx:47-49]().
- Supports automatic retry on AI generation failures with a `max_retries` limit of 3 [backend/app/api/inspiration.py:96-98]().
- Eventually delegates to the same `AIProjectGenerator` used by the wizard [frontend/src/pages/Inspiration.tsx:420-451]().

**Key difference from Project Wizard**: The wizard collects all information upfront in a single form [frontend/src/pages/ProjectWizardNew.tsx:116-128](), while Inspiration Mode builds context progressively through conversation, making the AI suggestions more relevant at each step [backend/app/api/inspiration.py:131-137]().

---

## Architecture Overview

The following diagram shows the high-level architecture and data flow between the React frontend and FastAPI backend.

### System Interaction Diagram

```mermaid
graph TB
    subgraph "Frontend - Inspiration.tsx"
        ChatUI["Chat Interface<br/>(Messages + Options)"]
        StateManager["StateManager<br/>(currentStep, wizardData)"]
        CacheManager["CacheManager<br/>(localStorage: CACHE_KEY)"]
    end
    
    subgraph "Backend - inspiration.py"
        GenerateOptionsEndpoint["/inspiration/generate-options"]
        TemplateSystem["Prompt Template System<br/>(INSPIRATION_TITLE_SYSTEM, etc.)"]
        ValidationLayer["validate_options_response()"]
        RetryMechanism["Retry Logic<br/>(max_retries=3)"]
    end
    
    subgraph "AI Service Layer"
        AIService["AIService<br/>(generate_text_stream)"]
        PromptService["PromptService<br/>(get_template)"]
    end
    
    subgraph "Shared Generation"
        AIProjectGenerator["AIProjectGenerator<br/>(Shared Component)"]
    end
    
    ChatUI --> StateManager
    StateManager --> CacheManager
    StateManager -->|inspirationApi.generateOptions| GenerateOptionsEndpoint
    
    GenerateOptionsEndpoint --> TemplateSystem
    GenerateOptionsEndpoint --> ValidationLayer
    GenerateOptionsEndpoint --> RetryMechanism
    
    TemplateSystem --> PromptService
    RetryMechanism --> AIService
    ValidationLayer -->|Valid| StateManager
    ValidationLayer -->|Invalid| RetryMechanism
    
    StateManager -->|Confirm Creation| AIProjectGenerator
```

**Sources**: [frontend/src/pages/Inspiration.tsx:5-50](), [backend/app/api/inspiration.py:14-25](), [frontend/src/components/AIProjectGenerator.tsx:48-54](), [backend/app/api/inspiration.py:70-76]()

---

## Conversation Step Flow

The conversation progresses through a fixed sequence of steps defined in the `Step` type, collecting project information incrementally.

```mermaid
graph LR
    Idea["idea<br/>(Initial concept)"]
    Title["title<br/>(Book name)<br/>temp=0.8"]
    Description["description<br/>(Synopsis)<br/>temp=0.65"]
    Theme["theme<br/>(Theme)<br/>temp=0.55"]
    Genre["genre<br/>(Types)<br/>temp=0.45"]
    Perspective["perspective<br/>(Narrative POV)"]
    OutlineMode["outline_mode<br/>(1-to-1 or 1-to-N)"]
    Confirm["confirm<br/>(Review)"]
    Generating["generating<br/>(AIProjectGenerator)"]
    Complete["complete<br/>(Navigate)"]
    
    Idea -->|AI generates titles| Title
    Title -->|AI generates descriptions| Description
    Description -->|AI generates themes| Theme
    Theme -->|AI generates genres| Genre
    Genre -->|Predefined| Perspective
    Perspective -->|Predefined| OutlineMode
    OutlineMode -->|Summary| Confirm
    Confirm -->|Confirm| Generating
    Generating -->|Success| Complete
```

**Temperature Strategy**: The backend `TEMPERATURE_SETTINGS` map defines a decreasing temperature from 0.8 (creative titles) to 0.45 (specific genres) to maintain consistency with previously selected values [backend/app/api/inspiration.py:18-24]().

**Sources**: [frontend/src/pages/Inspiration.tsx:11-11](), [backend/app/api/inspiration.py:18-23]()

---

## Data Model

### Message Interface
The `Message` interface defines the structure of each chat bubble in the UI.

```typescript
interface Message {
  type: 'ai' | 'user';
  content: string;
  options?: string[];
  isMultiSelect?: boolean;
  optionsDisabled?: boolean; // Marks options as used
  canRefine?: boolean;      // Supports multi-turn refinement
  step?: Step;              // Tracks step for feedback
}
```
**Sources**: [frontend/src/pages/Inspiration.tsx:13-21]()

### WizardData and Cache
The `WizardData` interface stores the accumulated project configuration, while `CacheData` wraps it for persistent storage.

```typescript
interface WizardData {
  title: string;
  description: string;
  theme: string;
  genre: string[];
  narrative_perspective: string;
  outline_mode: 'one-to-one' | 'one-to-many';
}

interface CacheData {
  messages: Message[];
  currentStep: Step;
  wizardData: Partial<WizardData>;
  initialIdea: string;
  selectedOptions: string[];
  lastFailedRequest: { ... } | null;
  timestamp: number;
}
```
**Sources**: [frontend/src/pages/Inspiration.tsx:23-44]()

---

## Cache Management Implementation

Caching is handled via `localStorage` with a 24-hour expiry (`CACHE_EXPIRY`).

| Function | Logic |
| :--- | :--- |
| `saveToCache` | Saves current state if `currentStep` is not 'generating' or 'complete' [frontend/src/pages/Inspiration.tsx:117-144](). |
| `restoreFromCache` | Validates `timestamp` against `CACHE_EXPIRY` before restoring state [frontend/src/pages/Inspiration.tsx:147-188](). |
| `clearCache` | Removes `CACHE_KEY` from `localStorage` [frontend/src/pages/Inspiration.tsx:107-114](). |

**Auto-save Trigger**: A `useEffect` hook monitors state changes and executes a debounced `saveToCache` every 500ms [frontend/src/pages/Inspiration.tsx:201-210]().

**Sources**: [frontend/src/pages/Inspiration.tsx:47-49](), [frontend/src/pages/Inspiration.tsx:117-188](), [frontend/src/pages/Inspiration.tsx:201-210]()

---

## Backend Implementation

### API Endpoint: `/inspiration/generate-options`

This endpoint (`router.post("/generate-options")`) is the core of the conversational intelligence. It performs the following steps:

1.  **Template Mapping**: Maps the current `step` to specific prompt keys (e.g., `INSPIRATION_TITLE_SYSTEM` and `INSPIRATION_TITLE_USER`) [backend/app/api/inspiration.py:110-116]().
2.  **Prompt Formatting**: Uses `PromptService.get_template` and formats it with existing `context` (previous selections) [backend/app/api/inspiration.py:128-137]().
3.  **AI Invocation**: Calls `ai_service.generate_text_stream` with the step-specific temperature [backend/app/api/inspiration.py:154-159]().
4.  **Response Cleaning**: Uses `ai_service._clean_json_response` to handle potential Markdown artifacts in AI output [backend/app/api/inspiration.py:168-168]().
5.  **Validation**: `validate_options_response` ensures the AI returned a valid JSON array with 3-10 options [backend/app/api/inspiration.py:173-173]().

**Sources**: [backend/app/api/inspiration.py:70-205](), [backend/app/api/inspiration.py:27-67]()

### Validation Thresholds
- **Options Count**: Minimum 3, Maximum 10 [backend/app/api/inspiration.py:45-49]().
- **Option Length**: Maximum 500 characters [backend/app/api/inspiration.py:57-58]().
- **Genre Constraints**: Tags must be between 2-10 characters [backend/app/api/inspiration.py:61-65]().

**Sources**: [backend/app/api/inspiration.py:44-64]()

---

## Integration with Project Generation

Once the conversation reaches the `confirm` step and the user selects "确认创建", the `Inspiration` component mounts the `AIProjectGenerator`.

### Transition Logic

```mermaid
sequenceDiagram
    participant I as Inspiration.tsx
    participant A as AIProjectGenerator.tsx
    participant W as wizardStreamApi
    
    I->>I: clearCache()
    I->>I: setGenerationConfig(wizardData)
    I->>A: Render <AIProjectGenerator config={...} />
    A->>W: generateWorldBuildingStream()
    W-->>A: SSE Stream (World Data)
    A->>W: generateCharactersStream()
    W-->>A: SSE Stream (Characters)
    A->>W: generateOutlineStream()
    W-->>A: SSE Stream (Outline)
    A->>I: onComplete(projectId)
```

**Sources**: [frontend/src/pages/Inspiration.tsx:420-451](), [frontend/src/components/AIProjectGenerator.tsx:106-117](), [frontend/src/components/AIProjectGenerator.tsx:198-230]()

### Shared Component Usage
The `AIProjectGenerator` accepts a `storagePrefix` prop (set to `'inspiration'` here) to isolate its own generation progress in `localStorage` from the standard Wizard mode [frontend/src/components/AIProjectGenerator.tsx:24-25]().

**Sources**: [frontend/src/components/AIProjectGenerator.tsx:22-29](), [frontend/src/components/AIProjectGenerator.tsx:81-85]()

---

## Error Handling and Recovery

### Retry Mechanism
The backend includes a `max_retries = 3` loop [backend/app/api/inspiration.py:96-96](). If validation fails, it appends a warning to the `system_prompt` emphasizing the JSON format for the next attempt [backend/app/api/inspiration.py:144-145](). If all retries fail, it returns a fallback response allowing manual input [backend/app/api/inspiration.py:181-186]().

**Sources**: [backend/app/api/inspiration.py:96-145](), [backend/app/api/inspiration.py:181-186]()

### Frontend Recovery
The frontend tracks `lastFailedRequest` [frontend/src/pages/Inspiration.tsx:96-99](). If an error occurs, the UI displays a "重新生成" (Retry) button which calls `handleRetry`, re-invoking the API with the saved context [frontend/src/pages/Inspiration.tsx:230-249]().

**Sources**: [frontend/src/pages/Inspiration.tsx:96-99](), [frontend/src/pages/Inspiration.tsx:230-249]()

---

# Page: Outline Management

# Outline Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/outlines.py
- backend/app/schemas/outline.py
- frontend/src/pages/Outline.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This document covers the Outline Management subsystem, which handles the creation, editing, AI-assisted generation, and expansion of story outlines. The system supports two distinct operational modes:

- **One-to-One Mode** (Traditional): Each outline corresponds to exactly one chapter.
- **One-to-Many Mode** (Expansion): Each outline serves as a plot summary that can be expanded into multiple detailed chapters.

Outlines define the high-level structure of a novel project. In one-to-many mode, they act as logical containers for a sequence of events that the `PlotExpansionService` later breaks down into specific chapter plans.

For information about AI-generated chapter prose, see [Chapter Writing (4.5)](). For outline expansion logic, see [Outline Expansion System (4.4)](). For project-level settings, see [Project Creation Wizard (4.1)]().

---

## Data Model and Relationships

The `Outline` entity represents a high-level structural element. Its relationship with the `Chapter` entity is governed by the project's `outline_mode`.

### Dual-Mode Relationship Architecture

```mermaid
erDiagram
    "Project" ||--|{ "Outline" : "has"
    "Project" ||--|{ "Chapter" : "has"
    "Project" {
        string id PK
        string outline_mode "one-to-one | one-to-many"
    }
    
    "Outline" {
        string id PK
        string project_id FK
        int order_index
        string title
        string content
        json structure "Parsed AI data"
    }
    
    "Chapter" {
        string id PK
        string project_id FK
        string outline_id FK "Nullable"
        int chapter_number
        int sub_index
        string status "pending | writing | completed"
    }
    
    "Outline" ||--o{ "Chapter" : "one-to-many: references outline_id"
    "Outline" ||--o| "Chapter" : "one-to-one: matched by order_index"
```

**Sources**: [backend/app/models/outline.py:10-30](), [backend/app/models/project.py:167-167](), [backend/app/api/outlines.py:76-88]()

### Implementation Details by Mode

| Feature | One-to-One Mode | One-to-Many Mode |
| :--- | :--- | :--- |
| **Chapter Creation** | Auto-created during `create_outline` [backend/app/api/outlines.py:76-88]() | Created via Expansion System [backend/app/api/outlines.py:2262-2308]() |
| **Mapping Key** | `Outline.order_index` == `Chapter.chapter_number` | `Chapter.outline_id` FK |
| **Syncing** | Updates to Outline title/content sync to Chapter [backend/app/api/outlines.py:237-256]() | Chapters are independent plans [backend/app/api/outlines.py:220-235]() |
| **`outline_id` FK** | Usually `NULL` [backend/app/api/outlines.py:83-83]() | Required for association |

**Sources**: [backend/app/api/outlines.py:59-92](), [backend/app/api/outlines.py:194-260]()

---

## Outline CRUD Operations

### API Structure

The `router` in `backend/app/api/outlines.py` handles the lifecycle of outline entities.

```mermaid
graph TD
    subgraph "Frontend: Outline.tsx"
        UI["Outline Component"]
        Sync["useOutlineSync() Hook"]
    end

    subgraph "Backend: outlines.py"
        GET["GET /outlines"]
        POST["POST /outlines"]
        PUT["PUT /outlines/{outline_id}"]
        DELETE["DELETE /outlines/{outline_id}"]
    end

    UI --> Sync
    Sync --> GET
    Sync --> POST
    POST -->|"one-to-one"| AC["Auto-create Chapter"]
    Sync --> PUT
    Sync --> DELETE
```

**Sources**: [backend/app/api/outlines.py:40-40](), [frontend/src/pages/Outline.tsx:145-149](), [backend/app/api/outlines.py:59-92]()

### Optimized List Retrieval
The `get_outlines` endpoint [backend/app/api/outlines.py:95-159]() performs a "Deep Parse" of the `structure` JSON field. It extracts `title` and `summary` from the JSON to ensure the UI has the most up-to-date AI-generated fields without extra frontend processing. It also performs a batch query to check `has_chapters` status for each outline to avoid N+1 query issues in the frontend [backend/app/api/outlines.py:121-133]().

### Update Logic
When updating an outline via `update_outline` [backend/app/api/outlines.py:194-260](), the system:
1. Updates the `Outline` record.
2. Synchronizes the `structure` JSON field with the new `title` and `content` [backend/app/api/outlines.py:220-235]().
3. In `one-to-one` mode, it locates the corresponding `Chapter` (by `order_index`) and updates its title and summary [backend/app/api/outlines.py:237-256]().

**Sources**: [backend/app/api/outlines.py:95-159](), [backend/app/api/outlines.py:194-260]()

---

## AI Generation and Continuation

The system provides streaming generation via Server-Sent Events (SSE). It supports three primary modes: `new` (fresh start), `continue` (append to existing), and `auto` (intelligent selection).

### Generation Logic Flow

```mermaid
sequenceDiagram
    participant FE as "Outline.tsx (ssePost)"
    participant BE as "outlines.py (generate_outline_stream)"
    participant AI as "AIService"
    participant MCP as "MCPToolService"
    participant DB as "SQLite (AsyncSession)"

    FE->>BE: POST /generate-stream (mode="continue")
    BE->>DB: Load Project & Existing Outlines
    BE->>BE: build_smart_outline_context()
    
    alt Character Prediction Enabled
        BE->>AI: Predict new characters needed?
        AI-->>BE: Predicted Characters JSON
        BE-->>FE: SSE event: "character_confirmation_required"
        Note over FE: User confirms characters in Modal
    end

    loop Batch Processing
        BE->>MCP: Get reference materials (if enabled)
        BE->>AI: generate_text (Prompt + Context)
        AI-->>BE: JSON Outline Batch
        BE->>DB: _save_outlines()
        BE-->>FE: SSE event: "progress"
    end
    
    BE-->>FE: SSE event: "result"
```

**Sources**: [backend/app/api/outlines.py:1451-1480](), [backend/app/api/outlines.py:1944-2010](), [frontend/src/services/api.ts:3-3]()

### Smart Context Building
To handle large projects, `build_smart_outline_context` [backend/app/api/outlines.py:643-726]() implements a sampling strategy:
- **Story Skeleton**: Includes every 50th outline for long-range context [backend/app/api/outlines.py:683-694]().
- **Recent Summary**: Includes the last 20 outlines with titles and partial summaries [backend/app/api/outlines.py:696-707]().
- **Recent Detail**: Includes the full content of the last 2 outlines [backend/app/api/outlines.py:709-715]().

**Sources**: [backend/app/api/outlines.py:643-726]()

### Character Prediction and Confirmation
During continuation, the `auto_character_service` analyzes the plot direction to see if new characters should be introduced [backend/app/api/outlines.py:1614-1640]().
- If the AI suggests new characters, the backend yields a `character_confirmation_required` event [backend/app/api/outlines.py:1648-1658]().
- The frontend `Outline.tsx` catches this, pauses the generation, and displays a confirmation modal [frontend/src/pages/Outline.tsx:270-283]().
- Once confirmed, the characters are created, and the generation resumes.

**Sources**: [backend/app/api/outlines.py:1614-1658](), [frontend/src/pages/Outline.tsx:270-283]()

---

## Outline Expansion (One-to-Many)

The expansion system transforms a single `Outline` into multiple `ChapterPlanItem` objects.

### Expansion Strategies
Users can select strategies that influence the `PlotExpansionService` [backend/app/schemas/outline.py:95-103]():
- `balanced`: Even distribution of plot points.
- `climax`: Focuses more chapters on high-tension events.
- `detail`: Maximizes world-building and character interaction details.

### The Expansion Preview Flow
1. **Request**: `POST /outlines/{outline_id}/expand-stream` [backend/app/api/outlines.py:2013-2161]().
2. **AI Generation**: AI returns a list of chapter plans containing `plot_summary`, `key_events`, `scenes`, and `emotional_tone` [backend/app/schemas/outline.py:81-93]().
3. **Preview**: The frontend displays these plans in the `ExpansionPlanEditor` [frontend/src/pages/Outline.tsx:1095-1189]().
4. **Commit**: Upon user confirmation, `create-chapters-from-plans` [backend/app/api/outlines.py:2262-2308]() is called to persist the `Chapter` records.

**Sources**: [backend/app/api/outlines.py:2013-2161](), [backend/app/api/outlines.py:2262-2308](), [backend/app/schemas/outline.py:81-113]()

---

## Technical Components Summary

### Backend Classes and Models
| Symbol | File | Role |
| :--- | :--- | :--- |
| `Outline` | [backend/app/models/outline.py:10-30]() | Database model for story outlines. |
| `OutlineGenerateRequest` | [backend/app/schemas/outline.py:45-65]() | Pydantic schema for AI generation parameters. |
| `ChapterPlanItem` | [backend/app/schemas/outline.py:81-93]() | Schema for a single chapter's detailed expansion plan. |
| `WizardProgressTracker` | [backend/app/utils/sse_response.py:38-38]() | Tracks and emits SSE progress percentages. |

### Frontend Functions
| Symbol | File | Role |
| :--- | :--- | :--- |
| `parseOutlineStructure` | [frontend/src/pages/Outline.tsx:85-93]() | Safely parses the `structure` JSON from the backend. |
| `handleGenerateOutline` | [frontend/src/pages/Outline.tsx:223-300]() | Initiates the SSE connection for outline generation. |
| `handleConfirmBatchCreate` | [frontend/src/pages/Outline.tsx:1535-1593]() | Finalizes batch chapter creation from expanded plans. |

**Sources**: [backend/app/models/outline.py](), [backend/app/schemas/outline.py](), [frontend/src/pages/Outline.tsx]()

---

# Page: Outline Expansion System

# Outline Expansion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/inspiration.py
- backend/app/api/outlines.py
- backend/app/schemas/outline.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- frontend/src/components/ExpansionPlanEditor.tsx
- frontend/src/pages/Outline.tsx

</details>



## Purpose and Scope

The Outline Expansion System enables users to transform high-level outlines into detailed, multi-chapter content in projects using the **one-to-many** outline mode. Instead of each outline corresponding to a single chapter (one-to-one mode), this system allows a single outline to be expanded into 1–10 detailed chapters with specific plot elements, character focus, emotional tones, and scene breakdowns.

This system implements a **two-phase workflow**: first, AI generates chapter plans with preview capability via Server-Sent Events (SSE); second, after user confirmation, chapters are created in the database. The expansion process supports batch generation for large expansions (>5 chapters) and enforces sequential expansion to maintain chapter numbering consistency.

Sources: [backend/app/models/project.py:15-30](), [backend/app/schemas/outline.py:95-125](), [backend/app/services/plot_expansion_service.py:24-36]()

---

## System Architecture

The expansion system bridges the gap between high-level plot nodes and individual chapter records.

### Logic Flow and Code Entities

```mermaid
graph TB
    subgraph "Frontend - Outline.tsx"
        UI["Outline List UI"]
        ExpandBtn["Expand Button<br/>(handleExpandOutline)"]
        ConfigForm["Expansion Form<br/>target_chapter_count<br/>expansion_strategy"]
        SSEModal["SSEProgressModal"]
        PreviewModal["Expansion Preview Modal"]
        ConfirmBtn["Confirm Button<br/>(handleConfirmExpansion)"]
    end
    
    subgraph "Backend API - outlines.py"
        ExpandStream["/api/outlines/{outline_id}/expand-stream<br/>(SSE Endpoint)"]
        CreateChaptersAPI["/api/outlines/{outline_id}/create-chapters<br/>(POST)"]
    end
    
    subgraph "Service Layer - plot_expansion_service.py"
        PlotExpansionService["PlotExpansionService"]
        AnalyzeMethod["analyze_outline_for_chapters()"]
        BatchMethod["_generate_chapters_in_batches()"]
        SingleBatch["_generate_chapters_single_batch()"]
        ContextMethod["_get_outline_context()"]
    end
    
    subgraph "AI Integration"
        AIService["AIService"]
        PromptService["PromptService<br/>OUTLINE_EXPAND_SINGLE<br/>OUTLINE_EXPAND_MULTI"]
    end
    
    subgraph "Database Models"
        OutlineTable[("Outline Model<br/>structure: JSON string")]
        ChapterTable[("Chapter Model<br/>expansion_plan: JSON string")]
    end
    
    UI --> ExpandBtn
    ExpandBtn --> ConfigForm
    ConfigForm -->|SSE Request| ExpandStream
    ExpandStream --> PlotExpansionService
    PlotExpansionService --> AnalyzeMethod
    AnalyzeMethod --> BatchMethod
    AnalyzeMethod --> SingleBatch
    SingleBatch --> AIService
    BatchMethod --> AIService
    AIService --> PromptService
    
    ExpandStream -->|Stream Progress| SSEModal
    ExpandStream -->|Return Plans| PreviewModal
    PreviewModal --> ConfirmBtn
    ConfirmBtn --> CreateChaptersAPI
    CreateChaptersAPI --> ChapterTable
    
    AnalyzeMethod --> OutlineTable
```

Sources: [backend/app/api/outlines.py:1200-1250](), [backend/app/services/plot_expansion_service.py:18-84](), [frontend/src/pages/Outline.tsx:628-812]()

---

## Two-Phase Workflow

The expansion process follows a strict two-phase pattern to allow user review before committing records to the database.

### Phase 1: Generate and Preview (SSE)

1. **Trigger**: User clicks "Expand" on an outline card in `Outline.tsx`.
2. **Configuration**: User selects `target_chapter_count` (1-10) and `expansion_strategy` (`balanced`, `climax`, or `detail`).
3. **SSE Stream**: The frontend uses `SSEPostClient` to connect to `/api/outlines/{outline_id}/expand-stream`.
4. **Service Logic**: `PlotExpansionService.analyze_outline_for_chapters` determines if it needs single-batch or multi-batch generation based on `batch_size` (default 5).
5. **Real-time Feedback**: `SSEProgressModal` displays progress updates (0-100%) as the AI processes chapters.
6. **Preview**: Once complete, a JSON array of `ChapterPlanItem` is returned and displayed in a preview modal.

Sources: [backend/app/api/outlines.py:1335-1481](), [backend/app/services/plot_expansion_service.py:24-84](), [frontend/src/pages/Outline.tsx:730-810]()

### Phase 2: Confirm and Create

1. **Review**: The user reviews the AI-generated titles, summaries, and key events in the `Expansion Preview Modal`.
2. **Submission**: User clicks "Confirm and Create", sending the plan array to `/api/outlines/{outline_id}/create-chapters`.
3. **Record Creation**: The backend creates multiple `Chapter` entries.
    - `chapter_number` is calculated based on previous outlines to maintain global order.
    - `sub_index` tracks the order within the specific outline expansion.
    - The original plan is saved in the `expansion_plan` column.
4. **Renumbering**: The system automatically calls `_renumber_subsequent_chapters` to shift the numbering of any existing chapters that appear later in the novel.

Sources: [backend/app/api/outlines.py:1483-1549](), [backend/app/services/plot_expansion_service.py:352-453](), [frontend/src/pages/Outline.tsx:1082-1139]()

---

## Core Service: PlotExpansionService

The `PlotExpansionService` is responsible for the heavy lifting of contextual AI generation.

### Batch Generation Logic

To maintain quality and avoid token limits for large expansions (e.g., 10 chapters), the service splits the request:

| Feature | Single Batch (≤5) | Multi-Batch (>5) |
| :--- | :--- | :--- |
| **Function** | `_generate_chapters_single_batch` | `_generate_chapters_in_batches` |
| **Context** | Previous/Next outline summaries | Previous/Next outlines + summaries of previous batches |
| **Prompt** | `OUTLINE_EXPAND_SINGLE` | `OUTLINE_EXPAND_MULTI` |

Sources: [backend/app/services/plot_expansion_service.py:86-166](), [backend/app/services/plot_expansion_service.py:167-260]()

### Contextual Awareness

The service calls `_get_outline_context` to fetch the content of the outline immediately preceding and following the current one. This ensures that the expanded chapters bridge the narrative gap correctly.

```python
# Context Retrieval Example in PlotExpansionService
async def _get_outline_context(self, outline: Outline, project_id: str, db: AsyncSession) -> str:
    # Logic to fetch prev/next outlines for AI context
    ...
```

Sources: [backend/app/services/plot_expansion_service.py:455-492]()

---

## Data Models and Schemas

### ChapterPlanItem (Pydantic)
This schema defines the structure returned by the AI and used for the preview.

```python
class ChapterPlanItem(BaseModel):
    sub_index: int = Field(..., description="子章节序号", ge=1)
    title: str = Field(..., description="章节标题")
    plot_summary: str = Field(..., description="剧情摘要(200-300字)")
    key_events: list[str] = Field(..., description="关键事件列表")
    character_focus: list[str] = Field(..., description="主要涉及的角色")
    emotional_tone: str = Field(..., description="情感基调")
    narrative_goal: str = Field(..., description="叙事目标")
    conflict_type: str = Field(..., description="冲突类型")
    estimated_words: int = Field(3000, description="预计字数", ge=1000)
    scenes: Optional[list[str]] = Field(None, description="场景列表(可选)")
```

Sources: [backend/app/schemas/outline.py:81-93]()

### Chapter (SQLAlchemy)
The database model stores the expanded plan for use during the actual writing phase.

| Column | Type | Description |
| :--- | :--- | :--- |
| `outline_id` | String (FK) | Links the chapter to the source outline |
| `chapter_number` | Integer | Global sequence number in the book |
| `sub_index` | Integer | Local sequence (e.g., Chapter 1.2) |
| `expansion_plan` | Text (JSON) | Stores the `ChapterPlanItem` data |

Sources: [backend/app/models/chapter.py:10-40]()

---

## Expansion Plan Editor

The `ExpansionPlanEditor` component provides a dedicated interface for manual refinement of the AI-generated plans.

### Component Features
- **Project Context**: Automatically loads the project character list via `characterApi.getCharacters` to ensure consistency.
- **Detailed Control**: Allows editing of `emotional_tone`, `conflict_type`, and `estimated_words`.
- **Event Management**: Supports dynamic addition and removal of `key_events` using Ant Design `Tag` components.
- **Validation**: Enforces requirements such as at least one key event and one focused character before saving.

Sources: [frontend/src/components/ExpansionPlanEditor.tsx:39-70](), [frontend/src/components/ExpansionPlanEditor.tsx:115-153](), [frontend/src/components/ExpansionPlanEditor.tsx:205-238]()

---

## Frontend Preview and Interaction

The `Outline.tsx` component manages the state for the preview and the sequential expansion check.

### Sequential Expansion Enforcement
The system prevents "gaps" in the story. Before expanding Outline N, it checks if Outline N-1 has already been expanded.

```typescript
// Frontend check in handleExpandOutline
for (const prevOutline of previousOutlines) {
  if (!outlineExpandStatus[prevOutline.id]) {
    message.warning(`请先按顺序展开：${prevOutline.title}`);
    return;
  }
}
```

Sources: [frontend/src/pages/Outline.tsx:633-684]()

### Preview Modal Features
- **Tabbed Navigation**: Users can click through the generated chapters.
- **Scene Breakdown**: If `enable_scene_analysis` was checked, the modal displays specific locations and character purposes for each scene.
- **Batch Mode**: In `BatchOutlineExpansionRequest`, multiple outlines can be queued for expansion at once, with the results displayed in a consolidated view.

Sources: [frontend/src/pages/Outline.tsx:897-1080](), [backend/app/schemas/outline.py:116-128]()

---

## API Reference Summary

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/outlines/{id}/expand-stream` | POST | SSE stream for AI plan generation |
| `/outlines/{id}/create-chapters` | POST | Persists previewed plans to Chapter table |
| `/outlines/batch-expand` | POST | Batch expansion for multiple outlines |
| `/outlines/{id}/chapters` | GET | Retrieves existing chapters for an outline |

Sources: [backend/app/api/outlines.py:1335-1613]()

---

# Page: Chapter Writing

# Chapter Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/api/tasks.py
- backend/app/schemas/chapter.py
- backend/app/services/chapter_context_service.py
- backend/app/services/chapter_regenerator.py
- backend/app/services/prompt_service.py
- frontend/src/components/FloatingTaskPanel.tsx
- frontend/src/pages/Chapters.tsx
- frontend/src/services/backgroundTaskService.ts
- frontend/src/store/hooks.ts

</details>



## Purpose and Scope

This document describes the chapter writing functionality in MuMuAINovel, which enables users to generate and manage novel chapter content using AI assistance. The system leverages the **RTCO (Requirement-Task-Context-Output)** framework for intelligent context building, supports real-time streaming via Server-Sent Events (SSE), and provides a robust background task system for single and batch generation.

The chapter writing system enforces sequential generation (chapters must be created in order) and gathers extensive context from world-building, characters, and outlines.

---

## Chapter Data Model

The `Chapter` entity represents a single chapter. Each chapter is tied to a specific project and must have a sequential chapter number.

**Key Attributes:**
- `id`: Unique identifier (UUID) [backend/app/schemas/chapter.py:45]()
- `project_id`: Foreign key to the parent Project [backend/app/schemas/chapter.py:46]()
- `chapter_number`: Sequential integer (1, 2, 3...) [backend/app/schemas/chapter.py:48]()
- `title`: Chapter title [backend/app/schemas/chapter.py:47]()
- `content`: Full chapter text content [backend/app/schemas/chapter.py:49]()
- `word_count`: Automatically calculated character count [backend/app/schemas/chapter.py:51]()
- `expansion_plan`: JSON string containing detailed scene breakdowns (used in 1-N expansion mode) [backend/app/schemas/chapter.py:55]()

**Sources:** [backend/app/models/chapter.py:1-40](), [backend/app/schemas/chapter.py:7-68]()

---

## Chapter CRUD Operations

The chapter management API provides standard CRUD operations with automatic word count tracking and project-level synchronization.

### API Endpoints

| Method | Endpoint | Purpose | Key Behavior |
|--------|----------|---------|--------------|
| POST | `/chapters` | Create new chapter | Validates project access, calculates word count, updates `Project.current_words` [backend/app/api/chapters.py:78-103]() |
| GET | `/chapters/project/{project_id}` | List all chapters | Returns chapters ordered by `chapter_number` with outline metadata [backend/app/api/chapters.py:106-170]() |
| GET | `/chapters/{chapter_id}` | Get chapter details | Returns single chapter data with linked outline title [backend/app/api/chapters.py:173-193]() |
| PUT | `/chapters/{chapter_id}` | Update chapter | Recalculates word count, updates project statistics [backend/app/api/chapters.py:276-324]() |
| DELETE | `/chapters/{chapter_id}` | Delete chapter | Decrements `Project.current_words` [backend/app/api/chapters.py:327-351]() |

**Sources:** [backend/app/api/chapters.py:78-351]()

---

## Smart Context Building (RTCO Framework)

MuMuAINovel uses the `OneToManyContextBuilder` and `OneToOneContextBuilder` to implement the RTCO framework, ensuring narrative consistency by providing the AI with tiered context.

### Context Tiers (1-N Mode)

| Tier | Component | Implementation |
|------|-----------|----------------|
| **P0 - Core** | Chapter Outline | Current `expansion_plan` plus the last 10 chapters' plans [backend/app/services/chapter_context_service.py:34-35]() |
| **P0 - Core** | Continuation Point | The last 500 characters of the previous chapter [backend/app/services/chapter_context_service.py:146]() |
| **P1 - Important** | Characters | Full character details including relationships, organizations, and careers [backend/app/services/chapter_context_service.py:53-57]() |
| **P2 - Reference** | Memories | Semantic search via `StoryMemory` (similarity > 0.6) and foreshadow reminders [backend/app/services/chapter_context_service.py:58-61]() |

### Data Flow for Context Construction

```mermaid
graph TD
    subgraph "Code Entity Space"
        CB["OneToManyContextBuilder"]
        MS["memory_service"]
        FS["foreshadow_service"]
        DB[("SQLite/Postgres")]
    end

    subgraph "Natural Language Space"
        P0["P0: Core (Outline & Continuation)"]
        P1["P1: Important (Character/Career)"]
        P2["P2: Reference (Memories/Foreshadows)"]
    end

    CB -->|query_memories| MS
    CB -->|get_reminders| FS
    CB -->|fetch_data| DB
    
    CB -.->|formats| P0
    CB -.->|formats| P1
    CB -.->|formats| P2
```

**Sources:** [backend/app/services/chapter_context_service.py:22-128](), [backend/app/services/chapter_context_service.py:132-220]()

---

## AI Generation Architecture

MuMuAINovel supports two generation modes: **Direct Streaming** (for immediate feedback) and **Background Tasks** (for long-running or batch operations).

### Generation Workflow

```mermaid
sequenceDiagram
    participant FE as "frontend/src/pages/Chapters.tsx"
    participant API as "backend/app/api/chapters.py"
    participant BTS as "app.services.background_task_service"
    participant AI as "app.services.ai_service:AIService"

    FE->>API: POST /generate-background
    API->>BTS: create_task('chapter_generate')
    BTS-->>FE: task_id
    
    Note over BTS, AI: Async execution starts
    BTS->>AI: generate_text_stream()
    AI-->>BTS: content chunks
    BTS->>BTS: update progress/content in DB
    
    loop Polling
        FE->>API: GET /tasks/{task_id}
        API-->>FE: task status & progress
    end
```

### Key Generation Components
1. **Streaming**: Real-time content delivery via `AIService.generate_text_stream` [backend/app/services/ai_service.py]().
2. **Background Task Service**: Manages the lifecycle of generation tasks, allowing users to close the browser while AI continues writing [backend/app/services/background_task_service.py]().
3. **Style Application**: The `WritingStyleManager` injects style constraints into the system prompt to ensure consistent tone [backend/app/services/prompt_service.py:6-25]().

**Sources:** [backend/app/api/chapters.py:1126-1142](), [frontend/src/services/backgroundTaskService.ts:246-270](), [backend/app/services/prompt_service.py:6-25]()

---

## Batch Chapter Generation

The system can generate multiple chapters sequentially using the `BatchGenerationTask`.

**Execution Logic:**
1. **Queueing**: Chapters are added to a batch task [backend/app/api/chapters.py:1924-1960]().
2. **Sequential Processing**: The worker iterates through the chapters, ensuring Chapter N-1 is finished before starting Chapter N [backend/app/api/chapters.py:2188-2385]().
3. **Automatic Analysis**: If `enable_analysis` is true, the `PlotAnalyzer` runs after each chapter to update the story memory [backend/app/api/chapters.py:127-138]().

**Sources:** [backend/app/api/chapters.py:1924-2015](), [backend/app/models/batch_generation_task.py]()

---

## Chapter Regeneration and Partial Rewrite

Users can refine content through two specialized systems:

### 1. Full Chapter Regeneration
Triggered via `ChapterRegenerator`, this process uses AI feedback and analysis suggestions to rewrite an entire chapter while preserving specific elements like key dialogues or character traits [backend/app/services/chapter_regenerator.py:22-46]().

### 2. Partial Rewrite (Frontend Integration)
The `Chapters.tsx` component includes a `handleTextSelection` mechanism. When a user selects text in the editor, a `PartialRegenerateToolbar` appears, allowing the user to request a rewrite of only the selected block [frontend/src/pages/Chapters.tsx:128-161]().

**Sources:** [backend/app/services/chapter_regenerator.py:15-109](), [frontend/src/pages/Chapters.tsx:128-161]()

---

## Task Progress Monitoring

The frontend uses a `FloatingTaskPanel` to monitor background generation.

- **Polling**: Uses `pollTaskUntilComplete` to fetch updates from `/api/tasks/{task_id}` [frontend/src/services/backgroundTaskService.ts:147-200]().
- **Event Bus**: Listens for `background-task-created` to automatically expand the task panel [frontend/src/components/FloatingTaskPanel.tsx:56-67]().
- **Status Mapping**: Displays states including `pending`, `running`, `completed`, `failed`, and `cancelled` [frontend/src/components/FloatingTaskPanel.tsx:128-143]().

**Sources:** [frontend/src/components/FloatingTaskPanel.tsx:1-240](), [frontend/src/services/backgroundTaskService.ts:7-49]()

---

# Page: Chapter Analysis System

# Chapter Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gitignore
- backend/app/api/chapters.py
- backend/app/api/inspiration.py
- backend/app/api/memories.py
- backend/app/schemas/chapter.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/memory_service.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- frontend/src/components/AnnotatedText.tsx
- frontend/src/components/ChapterAnalysis.tsx
- frontend/src/pages/ChapterAnalysis.tsx
- frontend/src/pages/Chapters.tsx
- frontend/src/store/hooks.ts

</details>



## Purpose and Scope

The Chapter Analysis System automatically analyzes completed chapter content to extract narrative elements such as hooks, foreshadows, plot points, character states, and conflicts. These extracted elements are stored as semantic memories in a vector database (ChromaDB), enabling intelligent context retrieval for future chapter generation. The system operates through the `PlotAnalyzer` service and can be triggered manually or automatically after chapter generation.

For information about chapter generation itself, see Chapter Writing. For details on how extracted memories are used during generation, see the smart context building mechanism in Chapter Writing.

---

## System Overview

The Chapter Analysis System consists of three primary components:

1.  **PlotAnalyzer Service**: The core engine that uses AI to perform structural and narrative analysis of chapter text [backend/app/services/plot_analyzer.py:19-30]().
2.  **Foreshadow Service**: Manages the lifecycle of plot plants and payoffs, ensuring consistent tracking across chapters [backend/app/services/foreshadow_service.py:51-52]().
3.  **Memory & Vector Storage**: Persists extracted elements in PostgreSQL (`StoryMemory`) and ChromaDB for semantic search via the `MemoryService` [backend/app/services/memory_service.py:69-80]().

**Sources:** [backend/app/services/plot_analyzer.py:1-443](), [backend/app/services/foreshadow_service.py:1-228](), [backend/app/services/memory_service.py:1-300]()

---

## Analysis Pipeline Architecture

The following diagram illustrates the flow from raw chapter text to structured semantic storage.

### Data Flow: Text to Semantic Memory

```mermaid
graph TB
    subgraph "Input Layer"
        Chapter["Chapter Entity<br/>models/chapter.py"]
        Content["Chapter Content<br/>(up to 8000 chars)"]
    end
    
    subgraph "Analysis Engine [PlotAnalyzer]"
        Trigger["analyze_chapter()<br/>plot_analyzer.py:32"]
        AI["AIService.generate_text_stream<br/>(temp=0.3)"]
        Retry["Retry Logic<br/>(max_retries=3)"]
        Parse["_parse_analysis_response()<br/>plot_analyzer.py:141"]
    end
    
    subgraph "Extraction Logic"
        MemExtract["extract_memories_from_analysis()<br/>plot_analyzer.py:146"]
        PosMatch["_find_text_position()<br/>plot_analyzer.py:329"]
    end
    
    subgraph "Persistence [PostgreSQL]"
        PlotAnalysis["PlotAnalysis Record<br/>models/memory.py"]
        StoryMemory["StoryMemory Record<br/>models/memory.py"]
        Foreshadow["Foreshadow Record<br/>models/foreshadow.py"]
    end
    
    subgraph "Vector Storage [ChromaDB]"
        Vector["MemoryService.add_memory()<br/>memory_service.py:220"]
        Embed["SentenceTransformer<br/>(paraphrase-multilingual)"]
    end

    Chapter --> Content
    Content --> Trigger
    Trigger --> AI
    AI --> Retry
    Retry --> Parse
    Parse --> MemExtract
    MemExtract --> PosMatch
    
    MemExtract --> PlotAnalysis
    MemExtract --> StoryMemory
    MemExtract --> Foreshadow
    StoryMemory --> Vector
    Vector --> Embed

    style Trigger fill:#f9f9f9
    style MemExtract fill:#f9f9f9
    style Vector fill:#f9f9f9
```

**Sources:** [backend/app/services/plot_analyzer.py:32-149](), [backend/app/services/memory_service.py:94-100](), [backend/app/services/plot_analyzer.py:146-327]()

---

## Core Components

### PlotAnalyzer Service

The `PlotAnalyzer` class is the primary service responsible for analyzing chapter content using AI. It uses a specific temperature (0.3) to ensure stable JSON formatting of narrative elements [backend/app/services/plot_analyzer.py:104]().

| Method | Purpose | Key Parameters | Returns |
| :--- | :--- | :--- | :--- |
| `analyze_chapter` | Analyzes chapter content using AI with a focus on structural elements [backend/app/services/plot_analyzer.py:32-149]() | `chapter_number`, `title`, `content`, `existing_foreshadows` | `Dict[str, Any]` containing hooks, foreshadows, plot_points, etc. |
| `extract_memories_from_analysis` | Converts analysis results into memory records with text positions [backend/app/services/plot_analyzer.py:146-327]() | `analysis`, `chapter_id`, `chapter_number` | `List[Dict[str, Any]]` of memory objects |
| `_find_text_position` | Locates keyword positions in full text using exact, cleaned, and fuzzy matching [backend/app/services/plot_analyzer.py:329-372]() | `full_text`, `keyword` | `(position, length)` tuple |
| `generate_analysis_summary` | Generates human-readable analysis report [backend/app/services/plot_analyzer.py:374-432]() | `analysis_result` | Formatted string |

**Sources:** [backend/app/services/plot_analyzer.py:18-433]()

### Semantic Memory (ChromaDB)

The `MemoryService` provides semantic search capabilities using a local `PersistentClient` [backend/app/services/memory_service.py:92]().

*   **Embedding Model**: Uses `paraphrase-multilingual-MiniLM-L12-v2` for high-quality Chinese semantic representation [backend/app/services/memory_service.py:144]().
*   **Offline Support**: The system includes logic to detect pre-packaged models in the `backend/embedding` directory for offline deployment [backend/app/services/memory_service.py:18-67]().
*   **Search Mechanism**: Provides `search_memories` which filters by `project_id` and uses cosine similarity to find relevant plot points [backend/app/services/memory_service.py:255-300]().

**Sources:** [backend/app/services/memory_service.py:69-300]()

### Foreshadow Management

The system tracks "Foreshadows" (伏笔) through their lifecycle: `pending` -> `planted` -> `resolved`.

*   **Stable ID Generation**: Uses `generate_stable_foreshadow_id` (hash of chapter ID and content) to prevent duplicate entries when re-analyzing the same chapter [backend/app/services/foreshadow_service.py:24-48]().
*   **Manual vs. Auto**: Supports both manual creation [backend/app/services/foreshadow_service.py:139-186]() and syncing from AI analysis [backend/app/services/foreshadow_service.py:348-400]().

**Sources:** [backend/app/services/foreshadow_service.py:24-400]()

---

## Chapter Analysis UI

The frontend `Chapters` page and `ChapterAnalysis` component provide the interface for triggering and viewing results.

### Analysis Workflow in Frontend

```mermaid
sequenceDiagram
    participant UI as "Chapters.tsx"
    participant Comp as "ChapterAnalysis.tsx"
    participant API as "FastAPI (chapters.py)"
    participant Task as "BackgroundTasks"

    UI->>Comp: Open Analysis Modal
    Comp->>API: GET /analysis/status
    API-->>Comp: { status: 'none' }
    Comp->>API: POST /analyze
    API->>Task: Start PlotAnalyzer.analyze_chapter()
    API-->>Comp: { status: 'pending' }
    loop Polling every 2s
        Comp->>API: GET /analysis/status
        API-->>Comp: { status: 'running', progress: 50 }
    end
    API-->>Comp: { status: 'completed' }
    Comp->>API: GET /analysis
    API-->>Comp: JSON Analysis Result
```

**Key Features:**
*   **Batch Analysis**: Users can trigger analysis for all unanalyzed chapters at once [backend/app/api/chapters.py:1134-1150]().
*   **Real-time Polling**: The UI uses a polling interval (2s) to track background task progress [frontend/src/components/ChapterAnalysis.tsx:138-158]().
*   **Word Count Cache**: Frontend caches the target word count to maintain user preference across sessions [frontend/src/pages/Chapters.tsx:25-47]().

**Sources:** [frontend/src/components/ChapterAnalysis.tsx:1-264](), [frontend/src/pages/Chapters.tsx:69-116](), [backend/app/api/chapters.py:1042-1150]()

---

## Integration with Context Building

Extracted memories are the backbone of the context framework used during chapter generation.

*   **Reference Information**: Relevant memories are retrieved from ChromaDB based on the current chapter's outline and injected into the generation prompt via `ChapterContextService`.
*   **JSON Helper**: AI analysis responses are cleaned and parsed using `json_helper.py`, which handles common LLM formatting errors like unescaped quotes or Chinese punctuation [backend/app/services/json_helper.py:110-258]().

**Sources:** [backend/app/services/json_helper.py:1-260](), [backend/app/api/chapters.py:53-57]()

---

# Page: Character and Relationship Management

# Character and Relationship Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/careers.py
- backend/app/api/characters.py
- backend/app/api/organizations.py
- backend/app/api/relationships.py
- backend/app/api/wizard_stream.py
- backend/app/schemas/character.py
- backend/app/services/auto_character_service.py
- backend/app/services/auto_organization_service.py
- frontend/package-lock.json
- frontend/pnpm-lock.yaml
- frontend/src/components/CharacterCard.tsx
- frontend/src/pages/Careers.tsx
- frontend/src/pages/Characters.tsx
- frontend/src/pages/Organizations.tsx
- frontend/src/pages/RelationshipGraph.tsx
- frontend/src/pages/Relationships.tsx

</details>



## Purpose and Scope

This page documents the character and relationship management system in MuMuAINovel. The system provides a dual-nature character model where entities can represent both individual characters and organizations, a sophisticated relationship tracking system, a hierarchical organization membership system, and an integrated career (profession) system. It also details the `AutoCharacterService` and `AutoOrganizationService` which handle predictive entity introduction during story expansion.

---

## Character and Organization Data Model

### Unified Character Entity
The system uses a unified `Character` model [backend/app/models/character.py:11]() that represents both individual characters and organizations via the `is_organization` flag.

| Field | Type | Description |
|-------|------|-------------|
| `id` | String (UUID) | Primary key. |
| `is_organization` | Boolean | If `True`, the entity is an organization. |
| `role_type` | String | protagonist, supporting, antagonist. [backend/app/schemas/character.py:31]() |
| `main_career_id` | String (FK) | References the primary `Career`. [backend/app/schemas/character.py:48]() |
| `main_career_stage`| Integer | Current level in the main career. |
| `sub_careers` | JSON String | List of secondary careers and stages. [backend/app/schemas/character.py:50]() |
| `traits` | JSON String | Personality or organizational traits. [backend/app/api/characters.py:167]() |

### Organization Extension
When `is_organization` is `True`, a record in the `Organization` table [backend/app/models/relationship.py:11]() stores metadata:
*   **Power Level**: Influence rating (0-100). [backend/app/api/organizations.py:83]()
*   **Location**: Physical headquarters. [backend/app/api/organizations.py:84]()
*   **Motto**: Organizational slogan. [backend/app/api/organizations.py:85]()
*   **Color**: Theme color for UI/Graph visualization. [backend/app/api/organizations.py:86]()

**Diagram: Character and Organization Logic Space**

```mermaid
graph LR
    subgraph "Code Entity Space (SQLAlchemy Models)"
        C["Character (app.models.character)"]
        O["Organization (app.models.relationship)"]
        OM["OrganizationMember (app.models.relationship)"]
        CC["CharacterCareer (app.models.career)"]
    end

    subgraph "Natural Language Space (AI Generation)"
        AI_C["'Character Description'"]
        AI_O["'Sect/Guild Details'"]
        AI_M["'Member Ranks'"]
    end

    AI_C -->|is_organization=false| C
    AI_O -->|is_organization=true| C
    C -->|1:1 Optional| O
    O -->|1:N| OM
    C -->|1:N| CC
    
    C -- "character_id" --> O
    O -- "organization_id" --> OM
    C -- "character_id" --> CC
```
Sources: [backend/app/models/character.py:11](), [backend/app/models/relationship.py:11-30](), [backend/app/schemas/character.py:24-51]()

---

## Relationship Management System

### CharacterRelationship Model
Captures directed relationships between characters (A → B). Relationships can be asymmetric (e.g., A loves B, B hates A).

*   **Intimacy Level**: 0-100 score. [frontend/src/pages/Relationships.tsx:15]()
*   **Relationship Name**: Custom label (e.g., "师徒", "仇人"). [frontend/src/pages/Relationships.tsx:14]()
*   **Status**: active, broken, past, complicated. [frontend/src/pages/Relationships.tsx:190-197]()

### Organization Membership
The `OrganizationMember` model [backend/app/models/relationship.py:133]() manages the many-to-many relationship between characters and organizations.
*   **Position**: Role title (e.g., "Elder", "Sect Leader"). [backend/app/api/organizations.py:230]()
*   **Rank**: Numeric hierarchy level (higher is more senior). [backend/app/api/organizations.py:97-98]()
*   **Loyalty**: Member's commitment to the organization (0-100). [frontend/src/pages/Organizations.tsx:28]()

**Diagram: Relationship Graph Data Flow**

```mermaid
sequenceDiagram
    participant UI as RelationshipGraph.tsx
    participant API as relationships.py (get_relationship_graph)
    participant DB as SQLite/PostgreSQL
    
    UI->>API: GET /api/relationships/graph/{project_id}
    API->>DB: select(Character)
    API->>DB: select(CharacterRelationship)
    API->>DB: select(OrganizationMember) JOIN Organization
    DB-->>API: Row Data
    API->>API: Map to GraphNode & GraphLink
    API-->>UI: GraphData (JSON)
    Note right of UI: Rendered via @xyflow/react with Dagre layout
```
Sources: [backend/app/api/relationships.py:77-157](), [frontend/src/pages/RelationshipGraph.tsx:209-251]()

---

## Career (Profession) System

MuMuAINovel features a structured career system where characters progress through "Stages" (阶).

*   **Career Types**: `main` (primary cultivation/job) and `sub` (secondary skills like alchemy). [backend/app/api/careers.py:88-91]()
*   **Stages**: Defined as a JSON list containing level, name, and description. [backend/app/api/careers.py:66-67]()
*   **AI Generation**: The system can generate a complete career system for a world context via SSE using the `generate_career_system` endpoint. [backend/app/api/careers.py:159-171]()

---

## Auto-Entity Introduction System

The system includes automated services to maintain world consistency during plot expansion.

### AutoCharacterService
Handles the identification and generation of missing characters required by a plot outline.
*   **Analysis**: Uses `AUTO_CHARACTER_ANALYSIS` prompt to check for required roles. [backend/app/services/auto_character_service.py:218]()
*   **Generation**: Uses `AUTO_CHARACTER_GENERATION` to create profiles. [backend/app/services/auto_character_service.py:87]()
*   **Validation**: Ensures `main_career_stage` does not exceed the career's `max_stage`. [backend/app/services/auto_character_service.py:168-170]()

### AutoOrganizationService
Handles the identification and generation of missing organizations.
*   **Dual Creation**: Creates both a `Character` record (with `is_organization=True`) and an `Organization` metadata record. [backend/app/services/auto_organization_service.py:121-154]()
*   **Member Linkage**: Automatically creates `OrganizationMember` records for characters identified as belonging to the new organization. [backend/app/services/auto_organization_service.py:156-200]()

---

## Implementation Details: Character API

The character API [backend/app/api/characters.py]() provides enriched data by aggregating information from multiple tables.

### Enriched Character Retrieval
When fetching character lists via `get_characters`, the backend dynamically builds summaries:
*   **Relationships Summary**: Uses `_build_relationships_summary` to concatenate all `CharacterRelationship` records into a readable string. [backend/app/api/characters.py:35-81]()
*   **Organization Summary**: Uses `_build_org_members_summary` to serialize `OrganizationMember` lists into JSON. [backend/app/api/characters.py:84-118]()
*   **Career Resolution**: Parses `sub_careers` JSON and links `main_career_id`. [backend/app/api/characters.py:175-177]()

### Streaming Generation (SSE)
Character and organization generation use Server-Sent Events to provide real-time progress via `WizardProgressTracker`.
*   **Character Stream**: `/api/characters/generate-stream` [backend/app/api/characters.py:255]()
*   **Organization Stream**: `/api/organizations/generate-stream` [backend/app/api/organizations.py:330]()

**Table: Character Management API Reference**

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/characters` | List all characters with relationship/org summaries. [backend/app/api/characters.py:121]() |
| POST | `/api/characters/generate-stream` | SSE endpoint for AI character batch generation. [backend/app/api/characters.py:255]() |
| GET | `/api/organizations/project/{project_id}` | List all organizations and member counts. [backend/app/api/organizations.py:47]() |
| GET | `/api/relationships/types` | Fetch predefined relationship categories. [frontend/src/pages/Relationships.tsx:74]() |
| POST | `/api/careers/generate-system` | SSE endpoint for AI career system generation. [backend/app/api/careers.py:159]() |

Sources: [backend/app/api/characters.py:35-195](), [backend/app/api/organizations.py:47-330](), [backend/app/services/auto_character_service.py:17-170](), [backend/app/services/auto_organization_service.py:17-154]()

---

# Page: Writing Styles

# Writing Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/postgres/versions/20260424_1006_9a1b2c3d4e5f_expand_password_hash_length.py
- backend/alembic/sqlite/versions/20260424_1006_ab12cd34ef56_expand_password_hash_length.py
- backend/app/api/admin.py
- backend/app/api/changelog.py
- backend/app/api/users.py
- backend/app/api/writing_styles.py
- backend/app/middleware/auth_middleware.py
- backend/app/models/writing_style.py
- backend/app/schemas/writing_style.py
- frontend/src/App.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx

</details>



## Purpose and Scope

The Writing Styles system in MuMuAINovel allows users to define and apply specific narrative tones, linguistic patterns, and structural preferences to AI-generated content. This feature ensures stylistic consistency across a novel's chapters by injecting specialized instructions into the prompt engineering pipeline. The system supports both global presets (e.g., "Classical", "Modern") and user-defined custom styles stored in the database.

**Sources:** [backend/app/models/writing_style.py:7-20](), [backend/app/api/writing_styles.py:1-21]()

---

## System Architecture

The writing style architecture is split between a centralized database for persistence and a logic layer within the prompt service for application.

### Style Management and Application Flow

The following diagram illustrates how a style moves from the database/preset definition through the backend API and into the AI generation prompt.

```mermaid
graph TD
    subgraph "Frontend Space"
        WS_Page["WritingStyles.tsx"]
        Store["useStore (currentProject)"]
    end

    subgraph "Backend Code Entities"
        WS_Router["writing_styles.py (APIRouter)"]
        WS_Model["WritingStyle (SQLAlchemy Model)"]
        PDS_Model["ProjectDefaultStyle (SQLAlchemy Model)"]
        PromptService["PromptService (Logic Layer)"]
    end

    subgraph "Data Storage"
        DB[("PostgreSQL / SQLite")]
    end

    WS_Page -- "GET /api/writing-styles/project/{id}" --> WS_Router
    WS_Router -- "query" --> WS_Model
    WS_Router -- "check default" --> PDS_Model
    DB --- WS_Model
    
    Store -- "projectId + styleId" --> Gen_API["/api/chapters/generate"]
    Gen_API -- "calls" --> PromptService
    PromptService -- "appends prompt_content" --> AI_Request["AIService.generate_text_stream"]
```

**Sources:** [frontend/src/pages/WritingStyles.tsx:25-34](), [backend/app/api/writing_styles.py:202-213](), [backend/app/models/writing_style.py:7-21](), [frontend/src/pages/ProjectDetail.tsx:178-181]()

---

## Data Models and Schema

Styles are categorized into two types: **Preset** (global, provided by the system) and **Custom** (user-created).

### WritingStyle Model
The `WritingStyle` model [backend/app/models/writing_style.py:7-21]() serves as the primary entity:
- `user_id`: If `NULL`, the style is a global preset available to everyone [backend/app/models/writing_style.py:12-12]().
- `style_type`: Distinguished as `preset` or `custom` [backend/app/models/writing_style.py:14-14]().
- `prompt_content`: The actual text instructions sent to the LLM [backend/app/models/writing_style.py:17-17]().
- `order_index`: Used for determining the display order in the UI [backend/app/models/writing_style.py:18-18]().

### Project Default Styles
The system tracks which style is the "active" default for a specific project via the `ProjectDefaultStyle` model [backend/app/api/writing_styles.py:10-10](). This allows the UI to highlight the selected style and the backend to automatically apply it during chapter generation.

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Display name (e.g., "Cyberpunk Noir") [backend/app/models/writing_style.py:13-13]() |
| `preset_id` | String | Unique identifier for system presets (e.g., "natural") [backend/app/models/writing_style.py:15-15]() |
| `prompt_content`| Text | The specific LLM instructions [backend/app/models/writing_style.py:17-17]() |
| `style_type` | String | Indicates if the style is `preset` or `custom` [backend/app/models/writing_style.py:14-14]() |

**Sources:** [backend/app/schemas/writing_style.py:7-50](), [backend/app/models/writing_style.py:7-21]()

---

## Writing Style Application

Styles are applied by the backend during the prompt construction phase for chapter generation.

### Code Entity Association

This diagram maps the natural language concept of "Applying a Style" to the specific backend functions and database fields involved.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        Selection["User selects 'Classical' style"]
        Instruction["'Use elegant, rhythmic language'"]
    end

    subgraph "Code Entity Space"
        API_Route["writing_styles.py: get_project_styles()"]
        Model_Field["WritingStyle.prompt_content"]
        Schema_Model["WritingStyleResponse"]
    end

    Selection --> API_Route
    API_Route --> Model_Field
    Instruction --> Model_Field
    Model_Field -- "Populates" --> Schema_Model
```

**Sources:** [backend/app/api/writing_styles.py:202-233](), [backend/app/models/writing_style.py:17-17](), [backend/app/schemas/writing_style.py:37-49]()

### Application Logic
When generating content, the system retrieves the style configuration:
1. **Retrieval**: The API fetches the styles and identifies the one marked as default for the project [backend/app/api/writing_styles.py:202-233]().
2. **Injection**: The `prompt_content` is retrieved from the `WritingStyle` table [backend/app/models/writing_style.py:17-17]().
3. **User Customization**: Users can create their own styles by providing a `name` and `prompt_content` via the `WritingStyleCreate` schema [backend/app/schemas/writing_style.py:16-22]().

---

## User Interface and Interaction

The `WritingStyles` page [frontend/src/pages/WritingStyles.tsx:32-40]() provides the management interface, accessible via the Project Detail sidebar [frontend/src/pages/ProjectDetail.tsx:178-181]().

### Key Frontend Functions
- `loadStyles`: Fetches a combined list of system presets and user-custom styles, sorting default styles to the top [frontend/src/pages/WritingStyles.tsx:62-86]().
- `handleSetDefault`: Persists the project-style association via `writingStyleApi.setDefaultStyle` [frontend/src/pages/WritingStyles.tsx:142-155]().
- `handleCreate`: Allows users to define new `prompt_content` for personalized narrative voices [frontend/src/pages/WritingStyles.tsx:88-105]().
- `handleDelete`: Removes custom styles from the database [frontend/src/pages/WritingStyles.tsx:132-140]().

### UI Components
The interface uses an Ant Design `Row` and `Col` grid to display style cards [frontend/src/pages/WritingStyles.tsx:201-218](). 
- **Highlighting**: Cards for the project's active style are rendered with a thicker primary color border [frontend/src/pages/WritingStyles.tsx:226-226]().
- **Visual Cues**: Active styles display a `StarFilled` icon, while others show a clickable `StarOutlined` icon [frontend/src/pages/WritingStyles.tsx:241-241]().
- **Modals**: Separate modals handle the creation [frontend/src/pages/WritingStyles.tsx:157-160]() and editing [frontend/src/pages/WritingStyles.tsx:107-115]() of style definitions.

**Sources:** [frontend/src/pages/WritingStyles.tsx:1-241](), [frontend/src/App.tsx:68-68](), [frontend/src/pages/ProjectDetail.tsx:178-181]()

---

## Preset Styles Reference

The system includes built-in presets stored in the database where `user_id` is `NULL` [backend/app/api/writing_styles.py:43-49](). These are retrieved via the `/presets/list` endpoint [backend/app/api/writing_styles.py:32-33]().

| Preset ID | Style Type | Access Level |
|-----------|------------|--------------|
| `natural` | `preset`   | Global (System) |
| `classical`| `preset`   | Global (System) |
| `custom`  | `custom`   | User-specific |

**Sources:** [backend/app/api/writing_styles.py:32-63](), [backend/app/models/writing_style.py:12-15](), [backend/app/schemas/writing_style.py:10-10]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_service.py
- backend/app/services/chapter_context_service.py
- backend/app/services/prompt_service.py

</details>



This page documents how AI services are integrated throughout MuMuAINovel. It covers the core `AIService` abstraction layer, provider management, connection pooling, streaming architecture, and error handling patterns. For specific sub-topics, see:
- Provider configuration and API key management: [AI Provider Configuration](#5.4)
- Prompt template system: [Prompt System](#5.2)
- MCP plugin architecture: [MCP Plugin System](#5.3)
- Server-Sent Events (SSE) for streaming: [Server-Sent Events (SSE) for Streaming](#5.5)

The AI integration layer serves as the foundation for all AI-powered features in the system, including world building, character generation, outline creation, and chapter writing.

---

## Core Architecture Overview

The AI integration is built around the `AIService` class, which provides a unified interface to multiple LLM providers while handling connection pooling, rate limiting, retry logic, and format validation.

### AIService Class Structure

```mermaid
classDiagram
    class AIService {
        +api_provider: str
        +default_model: str
        +user_id: str
        +db_session: AsyncSession
        -enable_mcp: bool
        -_openai_provider: OpenAIProvider
        -_anthropic_provider: AnthropicProvider
        -_gemini_provider: GeminiProvider
        +generate_text(prompt, provider, model) Dict
        +generate_text_stream(prompt, provider, model) AsyncGenerator
        +generate_text_with_mcp(prompt, mcp_max_rounds) Dict
        +call_with_json_retry(prompt, max_retries) Dict|List
        -_get_provider(provider) BaseAIProvider
        -_clean_json_response(text) str
        -_add_json_format_hint(original_prompt, failed_response) str
    }
    
    class BaseAIProvider {
        <<interface>>
        +generate_text()
        +generate_text_stream()
    }
    
    class OpenAIProvider {
        -client: OpenAIClient
    }
    
    class OpenAIClient {
        -api_key: str
        -base_url: str
        -http_client: httpx.AsyncClient
    }
    
    AIService --> OpenAIProvider
    AIService --> AnthropicProvider
    AIService --> GeminiProvider
    OpenAIProvider --|> BaseAIProvider
    OpenAIProvider --> OpenAIClient
```

**Sources:** [backend/app/services/ai_service.py:37-125](), [backend/app/services/ai_service.py:156-165]()

---

## Provider Abstraction Layer

The `AIService` class abstracts away provider-specific implementation details using a Provider pattern. It standardizes naming via `normalize_provider` and routes requests to specific implementations like `OpenAIProvider`, `AnthropicProvider`, or `GeminiProvider`.

### Provider Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application/User"
    participant AIS as "AIService.__init__"
    participant Norm as "normalize_provider"
    participant OAI as "OpenAIProvider"
    participant OAC as "OpenAIClient"
    
    App->>AIS: Initialize(api_provider, api_key, ...)
    AIS->>Norm: normalize_provider("mumu")
    Norm-->>AIS: "openai"
    
    alt Provider is OpenAI
        AIS->>OAC: Initialize(api_key, base_url, config)
        Note over OAC: Uses global httpx client pool
        OAC-->>AIS: client_instance
        AIS->>OAI: Initialize(client_instance)
        OAI-->>AIS: _openai_provider
    end
    
    Note over AIS: ✅ AIService ready
```

**Sources:** [backend/app/services/ai_service.py:30-34](), [backend/app/services/ai_service.py:88-125](), [backend/app/services/ai_clients/openai_client.py:11-18]()

---

## HTTP Client Pooling Architecture

To optimize performance, the system implements global HTTP client pooling via `cleanup_all_clients` and provider-specific client classes (e.g., `OpenAIClient`, `AnthropicClient`, `GeminiClient`).

### Connection Pool Management

| Component | Code Entity | Purpose |
|-----------|--------------|---------|
| **Pool Manager** | `cleanup_http_clients` | Manages lifecycle of underlying `httpx.AsyncClient` instances [backend/app/services/ai_service.py:25-25]() |
| **Config** | `AIClientConfig` | Defines timeout and retry parameters for all clients [backend/app/services/ai_config.py:12-45]() |
| **Default Config** | `default_config` | 60s timeout, 3 max retries, exponential backoff [backend/app/services/ai_config.py:12-45]() |
| **Provider Logic** | `BaseAIProvider` | Abstract base for provider-specific API call logic [backend/app/services/ai_providers/base_provider.py:1-21]() |

**Sources:** [backend/app/services/ai_service.py:17-25](), [backend/app/services/ai_config.py:12-45]()

---

## Generation Methods

The `AIService` provides multiple generation methods tailored for different reliability and interactivity requirements:

### Method Comparison

| Method | Return Type | Streaming | Use Case |
|--------|------------|-----------|----------|
| `generate_text()` | `Dict[str, Any]` | No | Standard one-off generation [backend/app/services/ai_service.py:194-230]() |
| `generate_text_stream()` | `AsyncGenerator[str, None]` | Yes | Real-time chapter writing and world building [backend/app/services/ai_service.py:232-269]() |
| `generate_text_with_mcp()` | `Dict[str, Any]` | No | Tool-augmented generation (web search, file access) [backend/app/services/ai_service.py:271-337]() |
| `call_with_json_retry()` | `Dict \| List` | No | Strict structured data generation (Characters, Outlines) [backend/app/services/ai_service.py:271-337]() |

**Sources:** [backend/app/services/ai_service.py:194-337]()

---

## Streaming Architecture

The streaming implementation uses `AsyncGenerator` to yield text chunks as they arrive from the provider. This is heavily utilized in the Project Wizard and Chapter Generation.

### Streaming Generation Flow

```mermaid
sequenceDiagram
    participant API as "wizard_stream.py"
    participant AIS as "AIService.generate_text_stream"
    participant Prov as "OpenAIProvider"
    participant Client as "OpenAIClient"
    participant Remote as "LLM API"
    
    API->>AIS: generate_text_stream(prompt, model)
    AIS->>Prov: generate_text_stream(prompt, model, ...)
    Prov->>Client: chat_completion_stream(messages, ...)
    Client->>Remote: POST /v1/chat/completions (stream=true)
    
    loop Chunks
        Remote-->>Client: data: {"choices": [{"delta": {"content": "..."}}]}
        Client-->>Prov: yield chunk
        Prov-->>AIS: yield chunk
        AIS-->>API: yield chunk
        Note over API: Send via SSE to Frontend
    end
```

**Key Implementation Details:**
- **Cleaning:** `clean_json_response` is used to strip markdown artifacts like ` ```json ` from AI output [backend/app/services/json_helper.py:22-22]().
- **Progress Tracking:** The `WizardProgressTracker` in `wizard_stream.py` manages percentage updates and heartbeats during the stream [backend/app/api/wizard_stream.py:37-42]().
- **Context Construction:** The `ChapterContextService` uses the RTCO framework to build rich prompts for streaming generation [backend/app/services/chapter_context_service.py:1-31]().

**Sources:** [backend/app/services/ai_service.py:232-269](), [backend/app/services/ai_clients/openai_client.py:89-106](), [backend/app/services/chapter_context_service.py:22-31]()

---

## JSON Retry Mechanism

MuMuAINovel relies on structured JSON for its data models. The `call_with_json_retry` method ensures that even if an AI model produces malformed JSON, the system attempts to fix it or retries with a corrective prompt.

### JSON Correction Logic

1. **Extraction:** Uses `clean_json_response` to find the first `{` or `[` and the last matching bracket [backend/app/services/json_helper.py:22-22]().
2. **Validation:** Attempts `parse_json()` [backend/app/services/json_helper.py:22-22]().
3. **Retry:** If parsing fails, it appends a "format hint" explaining the error and the expected JSON structure to the next prompt [backend/app/services/ai_service.py:381-413]().

**Sources:** [backend/app/services/ai_service.py:271-337](), [backend/app/services/json_helper.py:22-22]()

---

## MCP Tool Integration

The Model Context Protocol (MCP) integration allows the AI to perform external actions. This is managed via the `enable_mcp` flag and the `generate_text_with_mcp` method.

### MCP Integration Flow

```mermaid
graph TB
    subgraph "AIService"
        MCP_Check{"enable_mcp == True?"}
        LoadTools["_load_mcp_tools()"]
        CallAI["Provider.generate_text(tools=...)"]
    end
    
    subgraph "MCP System"
        PluginRegistry["MCPPlugin Registry"]
        ToolExecution["Tool Executor"]
    end
    
    MCP_Check -->|Yes| LoadTools
    LoadTools --> PluginRegistry
    CallAI -->|Tool Call| ToolExecution
    ToolExecution -->|Results| CallAI
```

**Sources:** [backend/app/services/ai_service.py:37-72](), [backend/app/services/ai_service.py:271-337]()

---

## Writing Style Integration

AI generation is further customized through the `WritingStyleManager`, which injects specific stylistic requirements into the base prompts before they are sent to the `AIService`.

### Style Application Pattern

The `WritingStyleManager.apply_style_to_prompt` method takes a base prompt and a `style_content` string, combining them to ensure the AI follows specific prose guidelines without duplicating information already in the system prompt [backend/app/services/prompt_service.py:6-25]().

**Sources:** [backend/app/services/prompt_service.py:6-25]()

---

# Page: AI Service Architecture

# AI Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_metrics.py
- backend/app/services/ai_providers/anthropic_provider.py
- backend/app/services/ai_providers/base_provider.py
- backend/app/services/ai_providers/gemini_provider.py
- backend/app/services/ai_providers/openai_provider.py
- backend/app/services/ai_service.py

</details>



## Purpose and Scope

This document describes the `AIService` architecture, which provides a unified abstraction layer for interacting with multiple Large Language Model (LLM) providers including OpenAI, Anthropic, and Google Gemini. The `AIService` class handles provider switching, HTTP connection pooling via `httpx.AsyncClient`, request metrics tracking, JSON response parsing with automatic retry, and integration with the Model Context Protocol (MCP) for tool calling.

**Sources:** [backend/app/services/ai_service.py:1-7]()

---

## AIService Class Structure

The `AIService` class is the central component that encapsulates all AI provider interactions. It maintains provider-specific adapter instances (`OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`) and routes requests based on the standardized `api_provider` name.

### Class Initialization and Provider Mapping

```mermaid
graph TB
    Init["AIService.__init__()"]
    
    subgraph "Configuration Resolution"
        UserSettings["User Settings<br/>(api_provider, api_key, api_base_url)"]
        GlobalSettings["Global Settings<br/>(app_settings)"]
        FinalConfig["Final AIClientConfig"]
    end
    
    subgraph "Provider Initialization"
        OpenAIInit["OpenAIClient + OpenAIProvider"]
        AnthropicInit["AnthropicClient + AnthropicProvider"]
        GeminiInit["GeminiClient + GeminiProvider"]
    end
    
    subgraph "Standardization"
        Normalize["normalize_provider()<br/>(mumu -> openai)"]
    end
    
    Init --> UserSettings
    UserSettings --> FinalConfig
    GlobalSettings --> FinalConfig
    
    FinalConfig --> Normalize
    Normalize --> OpenAIInit
    Normalize --> AnthropicInit
    Normalize --> GeminiInit
    
    OpenAIInit --> P1["self._openai_provider"]
    AnthropicInit --> P2["self._anthropic_provider"]
    GeminiInit --> P3["self._gemini_provider"]
```

**Provider Normalization**
The system uses `normalize_provider` to map internal aliases like `mumu` to standard provider names like `openai` [backend/app/services/ai_service.py:30-34]().

**Sources:** [backend/app/services/ai_service.py:74-125]()

---

## HTTP Client Pooling and Client Layer

Unlike direct SDK usage for all providers, the architecture uses custom client classes (`OpenAIClient`, `GeminiClient`) that wrap `httpx.AsyncClient` to implement pooling and timeout logic.

### Client Configuration and Pooling

| Parameter | Source | Default Value | Purpose |
|-----------|--------|---------------|---------|
| `connect_timeout` | `AIClientConfig` | 10.0s | Max time to establish connection |
| `read_timeout` | `AIClientConfig` | 60.0s | Max time to receive response |
| `pool_timeout` | `AIClientConfig` | 10.0s | Max time to acquire connection from pool |

**Implementation Details:**
- **OpenAI:** Uses `OpenAIClient` (inheriting from `BaseAIClient`) which manages a shared `httpx.AsyncClient` with retry logic [backend/app/services/ai_clients/openai_client.py:11-12]().
- **Gemini:** Manages its own `httpx.AsyncClient` instance per client with specific timeout settings [backend/app/services/ai_clients/gemini_client.py:18-25]().
- **Anthropic:** Uses the official `AsyncAnthropic` SDK [backend/app/services/ai_clients/anthropic_client.py:20]().

**Cleanup:**
The system provides a `cleanup_http_clients` function (aliased from `cleanup_all_clients`) to ensure all underlying `httpx` connections are closed on server shutdown [backend/app/services/ai_service.py:25]().

**Sources:** [backend/app/services/ai_clients/gemini_client.py:13-25](), [backend/app/services/ai_service.py:107-125](), [backend/app/services/ai_clients/openai_client.py:11-12]()

---

## Provider Abstraction Layer

The `AIService` class provides a unified interface that transparently routes requests to the appropriate provider adapter.

### Text Generation Methods

```mermaid
graph TB
    subgraph "Public API Methods"
        GenerateText["generate_text()<br/>(non-streaming)"]
        GenerateStream["generate_text_stream()<br/>(streaming)"]
        JSONRetry["call_with_json_retry()<br/>(with auto-retry)"]
    end
    
    subgraph "Provider Logic"
        GetProvider["_get_provider()"]
        Metrics["_build_call_metrics()"]
    end
    
    subgraph "Provider Implementations"
        OA["OpenAIProvider"]
        AN["AnthropicProvider"]
        GE["GeminiProvider"]
    end
    
    GenerateText --> GetProvider
    GenerateStream --> GetProvider
    
    GetProvider --> OA
    GetProvider --> AN
    GetProvider --> GE
    
    OA --> Metrics
    AN --> Metrics
    GE --> Metrics
```

**Metrics Tracking**
Every AI call generates an `AICallMetrics` object that tracks performance and usage:
- `ttft_ms`: Time to first token (for streaming) [backend/app/services/ai_metrics.py:102]().
- `duration_ms`: Total request duration [backend/app/services/ai_metrics.py:114]().
- `usage`: Token consumption (prompt, completion, total) [backend/app/services/ai_metrics.py:94]().
- `success`: Boolean status of the call [backend/app/services/ai_metrics.py:88]().
- `to_log_message()`: Formats metrics into a structured Chinese log string [backend/app/services/ai_metrics.py:130-163]().

**Sources:** [backend/app/services/ai_service.py:156-187](), [backend/app/services/ai_metrics.py:72-125]()

---

## JSON Retry and Cleaning Mechanism

MuMuAINovel requires structured JSON for many operations (outlines, character profiles). The system implements robust cleaning and retry logic to handle LLM non-determinism.

### JSON Cleaning Process

The `clean_json_response` utility performs the following:
1. Strips markdown code blocks (e.g., ` ```json ... ``` `).
2. Extracts the first valid JSON object `{...}` or array `[...]` found in the text.
3. Sanitizes input before passing it to `parse_json`.

**Sources:** [backend/app/services/ai_service.py:22]()

### call_with_json_retry Flow

This method (abstracted via `AIService`) wraps the standard generation with an error-correction loop. If parsing fails, it re-prompts the AI with a "format hint" including the previous error.

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant Service as AIService
    participant AI as LLM Provider
    
    App->>Service: call_with_json_retry(prompt)
    Service->>AI: generate_text(prompt)
    AI-->>Service: "Here is your JSON: ```json {...}```"
    Service->>Service: clean_json_response()
    Service->>Service: parse_json()
    
    alt Parse Success
        Service-->>App: Parsed Object
    else Parse Failure (Attempt 1)
        Service->>Service: Build Error Hint Prompt
        Service->>AI: generate_text(Hint + Original)
        AI-->>Service: "{...}"
        Service->>Service: parse_json()
        Service-->>App: Parsed Object
    end
```

**Sources:** [backend/app/services/ai_service.py:22]()

---

## MCP Tool Calling Architecture

The `AIService` supports the Model Context Protocol (MCP) for dynamic tool discovery and execution.

### MCP Lifecycle in AIService

1. **Discovery:** When `AIService` is initialized with a `user_id` and `db_session`, it checks for enabled MCP plugins [backend/app/services/ai_service.py:50-54]().
2. **Caching:** Available tools are cached in `_cached_tools` to avoid redundant database lookups [backend/app/services/ai_service.py:100]().
3. **Execution:**
    - **Streaming:** Providers (e.g., `OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`) buffer `tool_calls` from the stream [backend/app/services/ai_providers/openai_provider.py:62-76](), [backend/app/services/ai_providers/anthropic_provider.py:67-69]().
    - **Resolution:** Once the stream ends, `batch_call_tools` is executed via the `mcp_client` [backend/app/services/ai_providers/openai_provider.py:83-86]().
    - **Injection:** Tool results are formatted into a `tool_context` and injected into a recursive AI call to generate the final answer [backend/app/services/ai_providers/openai_provider.py:88-91]().

**Sources:** [backend/app/services/ai_service.py:37-72](), [backend/app/services/ai_providers/openai_provider.py:58-102](), [backend/app/services/ai_providers/anthropic_provider.py:50-103]()

---

## Provider Implementation Comparison

| Feature | OpenAI | Anthropic | Gemini |
|---------|--------|-----------|--------|
| **Client Class** | `OpenAIClient` [backend/app/services/ai_clients/openai_client.py:11]() | `AnthropicClient` [backend/app/services/ai_clients/anthropic_client.py:12]() | `GeminiClient` [backend/app/services/ai_clients/gemini_client.py:10]() |
| **Stream Support** | `data: ` SSE parsing [backend/app/services/ai_clients/openai_client.py:115-117]() | SDK Native Stream [backend/app/services/ai_clients/anthropic_client.py:111]() | `alt=sse` Query Param [backend/app/services/ai_clients/gemini_client.py:135]() |
| **Tool Format** | OpenAI Tools JSON | Anthropic Content Blocks | Gemini Function Declarations |
| **Tool Conversion** | Native [backend/app/services/ai_clients/openai_client.py:38-48]() | Native | `_convert_tools_to_gemini` [backend/app/services/ai_clients/gemini_client.py:27-45]() |

**Gemini Tool Conversion:**
The `GeminiClient` specifically converts OpenAI-formatted tools by stripping `$schema` and `additionalProperties` fields which are unsupported by the Google Generative Language API [backend/app/services/ai_clients/gemini_client.py:27-45]().

**Sources:** [backend/app/services/ai_clients/openai_client.py:11-35](), [backend/app/services/ai_clients/anthropic_client.py:12-21](), [backend/app/services/ai_clients/gemini_client.py:10-45]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/prompt_templates.py
- backend/app/constants/prompt_categories.py
- backend/app/models/prompt_workshop.py
- backend/app/schemas/prompt_template.py
- backend/app/schemas/prompt_workshop.py
- backend/app/services/chapter_context_service.py
- backend/app/services/prompt_service.py
- frontend/src/pages/PromptTemplates.tsx

</details>



## Purpose and Scope

The Prompt System in MuMuAINovel is a sophisticated orchestration layer that manages over 20 specialized AI instructions. It is designed to bridge the gap between high-level creative intent and structured machine-readable output. The system handles template management, user-level customization, context-aware variable injection, and strict JSON enforcement to ensure that AI-generated content—ranging from world-building to chapter text—remains consistent and parseable.

---

## System Architecture

The prompt system is primarily managed by the `PromptService` class [backend/app/services/prompt_service.py:28-30](). It operates as a centralized repository for system-default templates while providing a fallback mechanism that allows users to override any prompt with their own custom versions.

### Core Components and Data Flow

```mermaid
graph TD
    subgraph "Frontend Layer"
        PTPage["PromptTemplates.tsx"]
        Editor["Template Editor"]
    end

    subgraph "Backend Service Layer"
        PS["PromptService"]
        WSM["WritingStyleManager"]
        DB["PostgreSQL (PromptTemplate Table)"]
    end

    subgraph "AI Integration"
        AIS["AIService"]
        LLM["LLM Provider (OpenAI/Claude/etc.)"]
    end

    PTPage -->|axios.get| PS
    Editor -->|axios.post| DB
    PS -->|1. get_template_with_fallback| DB
    PS -->|2. get_all_system_templates| PS
    PS -->|3. format_prompt| PS
    PS -->|4. apply_style_to_prompt| WSM
    PS -->|5. Final Prompt| AIS
    AIS -->|generate_text_stream| LLM
```

**Sources:** [backend/app/services/prompt_service.py:28-75](), [frontend/src/pages/PromptTemplates.tsx:69-80](), [backend/app/api/prompt_templates.py:77-152]()

---

## Template Management and Customization

MuMuAINovel supports a multi-tier template management strategy. Every generation task in the system (World Building, Character Generation, etc.) has a unique `template_key`.

### Fallback Logic

When a service requests a prompt, the system follows a specific resolution order via `get_template_with_fallback` [backend/app/services/prompt_service.py:66-70]():
1. **User Customization**: Check the `PromptTemplate` table for a record matching the `user_id` and `template_key` where `is_active` is true [backend/app/api/prompt_templates.py:190-201]().
2. **System Default**: If no user record exists, the system retrieves the hardcoded constant from the `PromptService` class [backend/app/services/prompt_service.py:78-320]().

### Data Model: PromptTemplate

The `PromptTemplate` model stores these overrides:

| Field | Type | Description |
|-------|------|-------------|
| `template_key` | String | Unique identifier (e.g., `WORLD_BUILDING`) [backend/app/schemas/prompt_template.py:9]() |
| `template_name` | String | Display name for the UI [backend/app/schemas/prompt_template.py:10]() |
| `template_content` | Text | The actual prompt string with `{placeholders}` [backend/app/schemas/prompt_template.py:11]() |
| `is_system_default` | Boolean | Flag indicating if it's a factory setting [backend/app/schemas/prompt_template.py:39]() |
| `parameters` | JSON | Metadata about available variables [backend/app/schemas/prompt_template.py:14]() |

**Sources:** [backend/app/models/prompt_template.py:1-25](), [backend/app/schemas/prompt_template.py:7-42]()

---

## RTCO Framework and Prompt Design

MuMuAINovel utilizes the **RTCO (Role, Task, Context, Output)** framework for its V2 prompts to maximize LLM adherence to complex instructions.

### 1. World Building (`WORLD_BUILDING`)
Generates the foundational "bible" of the story.
- **Task**: Create a JSON object with `time_period`, `location`, `atmosphere`, and `rules` [backend/app/services/prompt_service.py:139-164]().
- **Constraints**: Enforces genre-specific logic (e.g., avoiding "apocalyptic" themes in modern romance) [backend/app/services/prompt_service.py:104-133]().

### 2. Batch Character Generation (`CHARACTERS_BATCH_GENERATION`)
Generates multiple entities and their relationships simultaneously.
- **Entity Types**: Protagonists, supporting characters, and high-influence organizations [backend/app/services/prompt_service.py:208-212]().
- **Relationship Integrity**: Includes a "no-hallucination" constraint where relationships can only reference characters within the same generated batch [backend/app/services/prompt_service.py:303-307]().

### 3. Smart Context Construction
The `ChapterContextService` implements the RTCO framework by categorizing data into priority tiers (P0, P1, P2) before prompt injection [backend/app/services/chapter_context_service.py:27-31]().

**Sources:** [backend/app/services/prompt_service.py:81-320](), [backend/app/services/chapter_context_service.py:22-63]()

---

## Context Injection and Style Application

The system dynamically builds the prompt by injecting database entities into templates.

### Writing Style Manager
The `WritingStyleManager` class [backend/app/services/prompt_service.py:6-25]() appends specific stylistic requirements to the base prompt. Note that the style content itself is typically injected via the `system_prompt` to avoid redundancy [backend/app/services/prompt_service.py:14-15]().

```python
# Implementation of style application
@staticmethod
def apply_style_to_prompt(base_prompt: str, style_content: str) -> str:
    # Append output format instructions only
    return f"{base_prompt}\n\n请直接输出章节正文内容，不要包含章节标题和其他说明文字。"
```

### Context Mapping (Natural Language to Code)

The following diagram illustrates how database models are transformed into the structured "Context" section of an AI prompt using the `OneToManyContext` structure [backend/app/services/chapter_context_service.py:23-63]().

```mermaid
graph LR
    subgraph "Code Entity Space (SQLAlchemy Models)"
        M_Project["Project Model"]
        M_Char["Character Model"]
        M_Outline["Outline Model"]
        M_Memory["StoryMemory Model"]
    end

    subgraph "Context Object (OneToManyContext)"
        C_Core["P0-Core Information"]
        C_Imp["P1-Important Information"]
        C_Ref["P2-Reference Information"]
    end

    subgraph "Natural Language Space (AI Prompt)"
        P_Task["<task> Section"]
        P_Input["<input> Section"]
        P_Rules["<guidelines> Section"]
    end

    M_Project -->|mapped to| C_Core
    M_Outline -->|mapped to| C_Core
    M_Char -->|mapped to| C_Imp
    M_Memory -->|mapped to| C_Ref
    
    C_Core -->|injected into| P_Input
    C_Imp -->|injected into| P_Input
    C_Ref -->|injected into| P_Input
```

**Sources:** [backend/app/services/prompt_service.py:10-25](), [backend/app/services/chapter_context_service.py:23-63]()

---

## Prompt Workshop

MuMuAINovel includes a "Prompt Workshop" system for sharing and discovering community-contributed prompts.

- **`PromptWorkshopItem`**: Represents approved, public prompts [backend/app/models/prompt_workshop.py:7-25]().
- **`PromptSubmission`**: Tracks user submissions pending review [backend/app/models/prompt_workshop.py:38-62]().
- **Categorization**: Prompts are categorized by genre (e.g., `fantasy`, `scifi`, `romance`) to help users find relevant templates [backend/app/constants/prompt_categories.py:3-14]().

### Prompt Parameter Reference (Partial)

| Template Key | Parameters | Role |
|--------------|------------|------|
| `WORLD_BUILDING` | `title`, `genre`, `theme`, `description` | Sets the global setting [backend/app/services/prompt_service.py:81-194]() |
| `CHARACTERS_BATCH` | `count`, `time_period`, `rules`, `theme` | Generates character rosters [backend/app/services/prompt_service.py:197-320]() |
| `NOVEL_COVER` | `title`, `genre`, `theme`, `description` | Generates image generation prompts [backend/app/services/prompt_service.py:31-50]() |

**Sources:** [backend/app/services/prompt_service.py:31-320](), [backend/app/models/prompt_workshop.py:7-82](), [backend/app/constants/prompt_categories.py:3-14]()

---

# Page: MCP Plugin System

# MCP Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/mcp_plugins.py
- backend/app/mcp/config.py
- backend/app/mcp/facade.py
- backend/app/mcp/status_sync.py
- backend/app/models/batch_generation_task.py
- backend/app/schemas/career.py
- backend/app/services/mcp_test_service.py
- backend/app/services/mcp_tools_loader.py
- backend/app/utils/sse_response.py
- frontend/public/WX.png
- frontend/public/qq.jpg
- frontend/src/components/UserMenu.tsx
- frontend/src/pages/MCPPlugins.tsx
- frontend/src/pages/Sponsor.tsx
- frontend/src/utils/sseClient.ts

</details>



The MCP (Model Context Protocol) Plugin System enables external tool integration with the AI generation pipeline. This system allows the AI to query reference materials, call APIs, and access external data sources during content generation, enhancing the quality and accuracy of generated novels.

For information about the core AI service architecture, see AI Service Architecture. For details on how MCP integrates with the prompt system, see Prompt System.

---

## Purpose and Scope

The MCP Plugin System provides:

- **Plugin Management**: Registration, configuration, and lifecycle management of HTTP, SSE, and Streamable HTTP MCP servers [backend/app/mcp/facade.py:63-72]().
- **Tool Discovery**: Automatic detection of available tools from MCP servers using the Model Context Protocol [backend/app/mcp/facade.py:302-332]().
- **AI Integration**: Seamless tool calling during AI text generation via Function Calling [backend/app/services/mcp_test_service.py:192-211]().
- **Testing Framework**: Connection testing and AI-driven tool validation [backend/app/services/mcp_test_service.py:121-137]().
- **Multi-User Isolation**: Per-user plugin configurations with separate MCP client instances [backend/app/mcp/facade.py:179-181]().

This document covers the plugin architecture, tool calling workflow, testing mechanisms, and integration points with the AI generation system.

**Sources**: [backend/app/mcp/facade.py:1-46](), [backend/app/services/mcp_test_service.py:1-25]()

---

## System Architecture

The MCP Plugin System is centered around the `MCPClientFacade`, which acts as a unified entry point for all MCP operations [backend/app/mcp/facade.py:146-163]().

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer [frontend/src/pages/MCPPlugins.tsx]"
        SettingsUI["MCPPluginsPage<br/>Plugin Management"]
        TestButton["handleTestPlugin()"]
    end
    
    subgraph "API Layer [backend/app/api/mcp_plugins.py]"
        MCPRouter["/mcp/plugins<br/>list_plugins() / create_plugin()"]
        TestEndpoint["/test_plugin<br/>test_plugin()"]
        ToolsEndpoint["/{plugin_id}/tools<br/>get_plugin_tools()"]
    end
    
    subgraph "Service Layer"
        MCPFacade["MCPClientFacade [backend/app/mcp/facade.py]<br/>Unified Entry Point"]
        MCPTestService["MCPTestService [backend/app/services/mcp_test_service.py]<br/>AI-Driven Testing"]
        StatusSync["status_sync [backend/app/mcp/status_sync.py]<br/>DB State Sync"]
    end
    
    subgraph "MCP Clients"
        SSEClient["sse_client<br/>Server-Sent Events"]
        StreamHTTP["streamablehttp_client<br/>HTTP Stream"]
    end
    
    subgraph "Database"
        MCPPluginTable[("MCPPlugin Table<br/>models/mcp_plugin.py")]
    end
    
    SettingsUI -->|mcpPluginApi| MCPRouter
    MCPRouter --> MCPFacade
    MCPRouter --> MCPTestService
    
    MCPTestService -->|test_connection()| MCPFacade
    MCPFacade --> SSEClient
    MCPFacade --> StreamHTTP
    
    MCPFacade -->|StatusCallback| StatusSync
    StatusSync -->|Async Update| MCPPluginTable
```

**Sources**: [backend/app/mcp/facade.py:146-201](), [backend/app/api/mcp_plugins.py:30-140](), [backend/app/mcp/status_sync.py:1-15]()

---

## Plugin Types and Configuration

The system supports various HTTP-based MCP protocols. Configuration is often handled via a standard MCP JSON format in the frontend [frontend/src/pages/MCPPlugins.tsx:195-204]().

### Plugin Type Comparison

| Feature | HTTP / Streamable HTTP | SSE (Server-Sent Events) |
|---------|-----------------------|--------------------------|
| **Communication** | REST / Streaming HTTP | Persistent Event Stream |
| **Client Class** | `streamablehttp_client` | `sse_client` |
| **Required Fields** | `server_url`, `headers` | `server_url`, `headers` |
| **Typical Use** | Fast API-based tools | Long-running stateful tools |

### Data Model

The `MCPPlugin` configuration is managed through the `MCPPluginConfig` dataclass in the backend [backend/app/mcp/facade.py:64-72]().

**Key Configuration Fields**:
- `user_id`: For multi-user isolation [backend/app/mcp/facade.py:66]().
- `plugin_name`: Unique identifier for the session key [backend/app/mcp/facade.py:202-204]().
- `url`: The endpoint of the MCP server [backend/app/mcp/facade.py:68]().
- `plugin_type`: One of `streamable_http`, `sse`, or `http` [backend/app/mcp/facade.py:69]().

**Sources**: [backend/app/mcp/facade.py:64-72](), [backend/app/mcp/config.py:7-39]()

---

## Tool Discovery Mechanism

The `MCPClientFacade` handles tool discovery by communicating with the remote server and caching the results to improve performance [backend/app/mcp/facade.py:184-186]().

### Discovery Workflow

```mermaid
sequenceDiagram
    participant UI as MCPPluginsPage
    participant API as mcp_plugins.py
    participant Facade as MCPClientFacade
    participant Session as ClientSession
    participant Server as Remote MCP Server
    
    UI->>API: GET /mcp/plugins/{id}/tools
    API->>Facade: get_tools(user_id, plugin_name)
    
    Facade->>Facade: Check _tool_cache
    alt Cache Miss
        Facade->>Session: session.list_tools()
        Session->>Server: [MCP Protocol] listTools
        Server-->>Session: { tools: [...] }
        Session-->>Facade: List[Tool]
        Facade->>Facade: Update _tool_cache
    end
    
    Facade-->>API: List[Tool]
    API-->>UI: Return tools to frontend
```

### Tool Format Conversion

To integrate with LLMs, MCP tools are converted to the OpenAI Function Calling format using `format_tools_for_openai()` [backend/app/mcp/facade.py:382-414]().

**Conversion Logic**:
- `name`: Prefixed with the plugin name (e.g., `plugin_name__tool_name`) to avoid collisions [backend/app/mcp/facade.py:404]().
- `description`: Mapping the MCP tool description [backend/app/mcp/facade.py:407]().
- `parameters`: Mapping the `inputSchema` from MCP to OpenAI `parameters` [backend/app/mcp/facade.py:408]().

**Sources**: [backend/app/mcp/facade.py:382-414](), [backend/app/services/mcp_test_service.py:192-196]()

---

## Integration with AI Generation

The system uses `AIService` to bridge the gap between user prompts and MCP tools.

### Tool Calling Workflow

1. **Discovery**: `AIService` retrieves enabled tools for the user [backend/app/api/mcp_plugins.py:140-164]().
2. **Formatting**: Tools are converted to OpenAI format [backend/app/mcp/facade.py:382]().
3. **LLM Interaction**: The LLM is called with `tools` and `tool_choice="auto"` [backend/app/services/mcp_test_service.py:206-211]().
4. **Execution**: If the LLM returns `tool_calls`, the `MCPClientFacade` executes them via `call_tool()` [backend/app/mcp/facade.py:334-380]().

**Sources**: [backend/app/mcp/facade.py:334-380](), [backend/app/services/mcp_test_service.py:206-215]()

---

## Testing System

The `MCPTestService` provides sophisticated validation including "AI-Driven Testing" where an AI model is used to generate valid test arguments for the plugin's tools [backend/app/services/mcp_test_service.py:121-137]().

### AI-Driven Testing Flow

```mermaid
graph TD
    subgraph "Test Logic [backend/app/services/mcp_test_service.py]"
        Start["test_plugin_with_ai()"] --> Conn["test_plugin_connection()"]
        Conn --> GetTools["mcp_client.get_tools()"]
        GetTools --> AISetup["create_user_ai_service()"]
        AISetup --> Prompt["prompt_service.get_mcp_tool_test_prompts()"]
        Prompt --> AICall["ai_service.generate_text() with tools"]
        AICall --> Exec["mcp_client.call_tool()"]
        Exec --> Result["Return MCPTestResult"]
    end
```

**Sources**: [backend/app/services/mcp_test_service.py:121-295](), [backend/app/mcp/facade.py:72-100]()

---

## Plugin Management and Safety

### Configuration Consistency Check
The frontend monitors for changes in the global AI model configuration (e.g., changing from GPT-4 to a model that might not support Function Calling). If a change is detected, it automatically disables all MCP plugins to prevent errors [frontend/src/pages/MCPPlugins.tsx:116-143]().

### Status Synchronization
The system uses a background worker and an `asyncio.Queue` to synchronize in-memory plugin status (e.g., `active`, `degraded`, `error`) to the database without blocking the main request thread [backend/app/mcp/status_sync.py:21-37]().

### Multi-User Isolation
Isolation is enforced via the `SessionInfo` structure and unique keys generated from `user_id` and `plugin_name` [backend/app/mcp/facade.py:76-88]().
- **User Locks**: Fine-grained `asyncio.Lock` per user ensures that one user's slow MCP server doesn't block another user [backend/app/mcp/facade.py:206-211]().
- **Session Expiry**: Inactive sessions are cleaned up automatically based on `CLEANUP_INTERVAL_SECONDS` [backend/app/mcp/facade.py:231-241]().

**Sources**: [frontend/src/pages/MCPPlugins.tsx:116-143](), [backend/app/mcp/status_sync.py:67-88](), [backend/app/mcp/facade.py:179-181](), [backend/app/mcp/config.py:11-13]()

---

# Page: AI Provider Configuration

# AI Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/project_covers.py
- backend/app/api/settings.py
- backend/app/models/settings.py
- backend/app/schemas/settings.py
- backend/app/services/ai_metrics.py
- backend/app/services/ai_providers/anthropic_provider.py
- backend/app/services/ai_providers/gemini_provider.py
- backend/app/services/ai_providers/openai_provider.py
- backend/app/services/cover_generation_service.py
- backend/app/services/cover_providers/gemini_cover_provider.py
- frontend/src/pages/Settings.tsx

</details>



## Purpose and Scope

This document describes how users configure AI provider settings in MuMuAINovel, including API keys, base URLs, model selection, and generation parameters. These settings control how the application interacts with external AI services (OpenAI, Anthropic Claude, Google Gemini) for content generation and specialized tasks like novel cover creation.

The system supports a multi-provider architecture where users can maintain global settings or create "API Presets" to quickly switch between different models and providers.

---

## Configuration Data Model

The system uses a `Settings` entity to store per-user AI provider configuration. Each user maintains their own independent settings in the database, enabling multi-tenant configuration isolation.

### Settings Schema

```mermaid
classDiagram
    class Settings {
        +string id PK
        +string user_id UK
        +string api_provider
        +string api_key
        +string api_base_url
        +string llm_model
        +float temperature
        +int max_tokens
        +string system_prompt
        +string cover_api_provider
        +string cover_api_key
        +string cover_api_base_url
        +string cover_image_model
        +boolean cover_enabled
        +string preferences
        +datetime created_at
        +datetime updated_at
    }
    
    class SettingsBase {
        +Optional~string~ api_provider = "openai"
        +Optional~string~ api_key = None
        +Optional~string~ api_base_url = None
        +Optional~string~ llm_model = "gpt-4"
        +Optional~float~ temperature = 0.7
        +Optional~int~ max_tokens = 2000
        +Optional~string~ system_prompt = None
        +Optional~boolean~ cover_enabled = False
    }
    
    class SettingsResponse {
        <<inherits SettingsBase>>
        +string id
        +string user_id
        +datetime created_at
        +datetime updated_at
    }
    
    SettingsBase <|-- SettingsResponse
```

**Sources:** [backend/app/schemas/settings.py:7-44](), [backend/app/models/settings.py:8-46]()

---

## Configuration Parameters

### API Provider

The `api_provider` field determines which AI service backend to use for text generation. The system currently supports:

| Provider | Value | Default Base URL | Implementation Class |
|----------|-------|------------------|----------------------|
| OpenAI | `openai` | `https://api.openai.com/v1` | `OpenAIProvider` |
| Anthropic Claude | `anthropic` | `https://api.anthropic.com` | `AnthropicProvider` |
| Google Gemini | `gemini` | `https://generativelanguage.googleapis.com/v1beta` | `GeminiProvider` |

**Sources:** [backend/app/services/ai_service.py:27-30](), [backend/app/api/settings.py:47-53](), [backend/app/services/ai_providers/openai_provider.py:11-12](), [backend/app/services/ai_providers/anthropic_provider.py:11-12]()

### Cover Generation Providers

Separate configuration is available for image generation. Supported providers include Gemini and Grok.

- **Gemini**: Uses `GeminiCoverProvider` via the `generateContent` endpoint [backend/app/services/cover_providers/gemini_cover_provider.py:15-30]().
- **Grok**: Uses `GrokCoverProvider` [backend/app/services/cover_generation_service.py:22]().

### API Key and Base URL

- **API Key**: Required for authentication. Stored per user in `Settings.api_key` [backend/app/models/settings.py:15]().
- **Base URL**: Allows customization for proxies or regional endpoints. For Gemini, the API key is passed via headers (`x-goog-api-key`) [backend/app/services/cover_providers/gemini_cover_provider.py:47]().

---

## API Key Presets

MuMuAINovel allows users to save multiple configurations as "Presets". This is useful for switching between models without re-entering API keys. Users can also designate a specific preset for "Chapter Analysis" to use a different model for background processing [backend/app/api/settings.py:75-78]().

### Preset Logic Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Settings.tsx
    participant Backend as settings.py
    participant DB as SQLite (Settings/Preferences)

    User->>Frontend: Select "Presets" Tab
    Frontend->>Backend: GET /settings/presets
    Backend->>DB: Parse JSON from Settings.preferences
    DB-->>Frontend: List of APIKeyPreset objects
    
    User->>Frontend: Click "Activate" on Preset
    Frontend->>Backend: POST /settings/presets/{id}/activate
    Backend->>DB: Update Settings.api_key, .llm_model, etc.
    Backend-->>User: Success (Main Settings Updated)
```

**Sources:** [frontend/src/pages/Settings.tsx:46-54](), [backend/app/api/settings.py:64-72](), [backend/app/schemas/settings.py:102-146]()

---

## Connection Testing

Before saving settings, users can test the connection to ensure the API key and Base URL are valid.

### Test Workflow

1. **Frontend**: Collects form values and sends to `/settings/test` [frontend/src/pages/Settings.tsx:210-255]().
2. **Backend**: Uses `_build_ai_service_from_config` to create a temporary `AIService` [backend/app/api/settings.py:81-100]().
3. **Execution**: Sends a minimal "Hello" prompt and returns `AICallMetrics` [backend/app/services/ai_metrics.py:72-96]().
4. **Cover Test**: A specific endpoint `/settings/test-cover` exists to verify image generation credentials [backend/app/services/cover_generation_service.py:124-160]().

---

## Provider Implementation Details

### OpenAI Implementation
The `OpenAIProvider` handles both standard generation and stream generation. It includes logic to intercept tool calls (MCP) and recursively call the AI with tool results [backend/app/services/ai_providers/openai_provider.py:58-102]().

### Anthropic Implementation
The `AnthropicProvider` uses `AnthropicClient`. It maps the system prompt to the specific `system_prompt` parameter required by the Messages API [backend/app/services/ai_providers/anthropic_provider.py:23-36]().

### Gemini Implementation
The `GeminiProvider` interacts with the Google Generative AI API. For image generation, it specifically looks for `inlineData` with `mimeType` in the response candidates [backend/app/services/cover_providers/gemini_cover_provider.py:72-85]().

---

## Summary of Configuration Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'I want to use Gemini for covers and Claude for writing'"]
    end

    subgraph "Code Entity Space"
        UI["SettingsPage (React)"]
        S_Update["SettingsUpdate (Schema)"]
        S_Model["Settings (SQLAlchemy Model)"]
        S_Factory["create_user_ai_service_with_mcp"]
        C_Svc["CoverGenerationService"]
    end

    UserIntent -->|Saves Settings| UI
    UI -->|Validates| S_Update
    S_Update -->|Persists| S_Model
    S_Model -->|Text Gen| S_Factory
    S_Model -->|Image Gen| C_Svc
    S_Factory -->|Instantiates| Providers["OpenAI/Anthropic/Gemini Provider"]
    C_Svc -->|Instantiates| CoverProviders["Gemini/Grok CoverProvider"]
```

**Sources:** [frontend/src/pages/Settings.tsx:132-151](), [backend/app/api/settings.py:197-210](), [backend/app/services/cover_generation_service.py:73-79]()

---

# Page: Server-Sent Events (SSE) for Streaming

# Server-Sent Events (SSE) for Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/api/mcp_plugins.py
- backend/app/mcp/facade.py
- backend/app/schemas/career.py
- backend/app/schemas/chapter.py
- backend/app/utils/sse_response.py
- frontend/src/components/SSELoadingOverlay.tsx
- frontend/src/components/SSEProgressBar.tsx
- frontend/src/pages/Chapters.tsx
- frontend/src/store/hooks.ts
- frontend/src/utils/sseClient.ts

</details>



This page provides technical details on the Server-Sent Events (SSE) implementation in MuMuAINovel. SSE is the primary mechanism for real-time AI generation, progress tracking, and long-running background tasks, ensuring a responsive user experience during intensive AI operations.

## SSE Architecture Overview

MuMuAINovel utilizes a hybrid "POST-to-Stream" pattern. While standard SSE uses `GET` requests, the system implements a custom `SSEPostClient` that uses the `fetch` API to send complex JSON configurations via `POST` and then processes the response body as a stream of events. This allows sending detailed generation parameters (e.g., character lists, plot requirements) that would exceed URL length limits.

### System-to-Code Mapping

The following diagram bridges the high-level streaming concepts to specific backend and frontend entities.

**Streaming Data Flow**
```mermaid
graph TD
    subgraph "Frontend_React"
        A["SSEPostClient(sseClient.ts)"] -->|"POST_/api/.../stream"| B["SSELoadingOverlay.tsx"]
        A -->|"onChunk_callback"| C["Chapters.tsx"]
    end

    subgraph "Backend_FastAPI"
        D["APIRouter(chapters.py)"] -->|"create_sse_response"| E["SSEResponse(sse_response.py)"]
        E -->|"uses"| F["WizardProgressTracker"]
    end

    subgraph "AI_&_Data_Layer"
        F -->|"monitors"| G["AIService(ai_service.py)"]
        D -->|"writes"| H["AsyncSession(SQLAlchemy)"]
        D -->|"acquires"| I["db_write_locks"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style G stroke-width:2px
```
Sources: [backend/app/utils/sse_response.py:1-20](), [frontend/src/utils/sseClient.ts:125-140](), [backend/app/api/chapters.py:61-67](), [frontend/src/components/SSELoadingOverlay.tsx:11-15]()

---

## Backend Implementation

### SSEResponse Utility
The `SSEResponse` class in `backend/app/utils/sse_response.py` standardizes the event format sent to the client. It wraps data into a specific JSON structure recognized by the frontend.

| Event Type | Method | Payload Key | Purpose |
| :--- | :--- | :--- | :--- |
| `progress` | `send_progress` | `progress`, `message` | Updates UI progress bars and status text. |
| `chunk` | `send_chunk` | `content` | Incremental text fragments from the LLM. |
| `result` | `send_result` | `data` | Final structured data (e.g., a created Project ID). |
| `error` | `send_error` | `error`, `code` | Reports failures and stops the stream. |
| `done` | `send_done` | N/A | Signals successful completion of the generator. |

Sources: [backend/app/utils/sse_response.py:210-250](), [frontend/src/utils/sseClient.ts:2-12]()

### WizardProgressTracker
The `WizardProgressTracker` class provides a high-level API for managing standardized progress stages (INIT, LOADING, PREPARING, GENERATING, PARSING, SAVING, COMPLETE). It ensures that progress values are mapped correctly to percentage ranges (e.g., GENERATING is 20-85%).

| Stage | Range | Logic |
| :--- | :--- | :--- |
| `INIT` | 0-5% | Task initialization [backend/app/utils/sse_response.py:41]() |
| `GENERATING` | 20-85% | Based on `current_chars` vs `estimated_total` [backend/app/utils/sse_response.py:142-146]() |
| `SAVING` | 92-98% | Database commit phase [backend/app/utils/sse_response.py:46]() |

Sources: [backend/app/utils/sse_response.py:51-100](), [backend/app/utils/sse_response.py:124-163]()

---

## Frontend Implementation

### SSEPostClient
The frontend uses a custom client located in `frontend/src/utils/sseClient.ts`. Unlike the native `EventSource`, this client supports `POST` bodies and `AbortController` for cancelling generations.

**Key Logic:**
- **Connection**: Uses `fetch` with a `POST` method and `credentials: 'include'` for session persistence [frontend/src/utils/sseClient.ts:149-155]().
- **Reading**: Uses a `ReadableStreamDefaultReader` to process chunks of bytes [frontend/src/utils/sseClient.ts:163-170]().
- **Buffering**: Accumulates partial lines and splits by `\n\n` to handle the SSE protocol format [frontend/src/utils/sseClient.ts:180-182]().

Sources: [frontend/src/utils/sseClient.ts:125-214]()

### UI Integration
Components like `Chapters.tsx` use the `SSELoadingOverlay` to display real-time feedback.

```mermaid
sequenceDiagram
    participant UI as Chapters.tsx
    participant Client as SSEPostClient
    participant Overlay as SSELoadingOverlay.tsx
    participant API as FastAPI Backend

    UI->>Client: connect(url, data)
    Client->>API: POST /chapters/generate
    API-->>Client: data: {"type": "progress", "progress": 45, "message": "AI生成中..."}
    Client->>UI: onProgress("AI生成中...", 45)
    UI->>Overlay: <SSELoadingOverlay progress={45} />
    API-->>Client: data: {"type": "chunk", "content": "The knight..."}
    Client->>UI: onChunk("The knight...")
    API-->>Client: data: {"type": "done"}
    Client->>UI: onComplete()
```
Sources: [frontend/src/pages/Chapters.tsx:98-102](), [frontend/src/components/SSELoadingOverlay.tsx:11-15](), [frontend/src/utils/sseClient.ts:217-250]()

---

## Specialized Streaming Workflows

### 1. Chapter Generation
In `Chapters.tsx`, the `isGenerating` state triggers the `SSELoadingOverlay` [frontend/src/pages/Chapters.tsx:56](). The generation logic involves:
- **Style Selection**: Passing `style_id` to the generation request [backend/app/schemas/chapter.py:114]().
- **Word Count Control**: `target_word_count` (500-10000) is sent to the backend to guide the LLM [backend/app/schemas/chapter.py:115-120]().

### 2. Batch Generation
The system supports generating multiple chapters in a single batch.
- **Task Tracking**: Uses `BatchGenerateRequest` to specify chapter count and start index [backend/app/schemas/chapter.py:126-141]().
- **Progress Feedback**: The `BatchGenerateStatusResponse` provides `completed` vs `total` counts [backend/app/schemas/chapter.py:152-162]().

### 3. Database Write Locks
To prevent SQLite database contention during high-concurrency streaming (e.g., multiple users generating simultaneously), the backend implements per-user locks.
- **Implementation**: `db_write_locks` dictionary stores `asyncio.Lock` objects keyed by `user_id` [backend/app/api/chapters.py:66-67]().
- **Usage**: The `get_db_write_lock` function ensures serial access to write operations for a specific user [backend/app/api/chapters.py:70-75]().

Sources: [backend/app/api/chapters.py:66-75](), [backend/app/schemas/chapter.py:112-162]()

---

## Performance and Reliability

### Error Handling & Rollback
The `SSEPostClient` handles HTTP errors and stream parsing failures. If the backend encounters an exception during generation, it yields an `error` type message [backend/app/utils/sse_response.py:208-214](). The client catches this and rejects the connection promise [frontend/src/utils/sseClient.ts:246-250]().

### Buffer Management
On the frontend, `SSEPostClient` maintains an `accumulatedContent` string. This allows the UI to access the entire generated text at the end of the stream via `getAccumulatedContent()` without needing to manually piece together every chunk [frontend/src/utils/sseClient.ts:130-131](), [frontend/src/utils/sseClient.ts:231-236]().

Sources: [frontend/src/utils/sseClient.ts:125-250](), [backend/app/utils/sse_response.py:208-214]()

---

# Page: Frontend Guide

# Frontend Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Overview

This document provides a comprehensive overview of the MuMuAINovel React frontend application. The frontend is a single-page application (SPA) built with React 18, TypeScript, and Ant Design 5.x, communicating with the FastAPI backend via REST APIs and Server-Sent Events (SSE) for streaming AI generation.

**Key Architectural Characteristics:**

- **Component-Based Architecture:** Modular React components organized by feature [frontend/src/App.tsx:2-26]().
- **Type-Safe Development:** Full TypeScript coverage with shared interfaces matching backend schemas [frontend/src/types/index.ts:1-300]().
- **Lightweight State Management:** Zustand for global state management with minimal boilerplate [frontend/src/store/index.ts]().
- **Real-Time Streaming:** Custom SSE client integration for live AI generation progress [frontend/src/services/api.ts:3]().
- **Protected Routing:** React Router with authentication guards [frontend/src/components/ProtectedRoute.tsx]().
- **Modular API Layer:** Service objects for clean backend integration using Axios [frontend/src/services/api.ts:152-250]().

For detailed information on specific subsystems, see:

- **[Routing and Navigation](#6.1)** - React Router configuration and protected routes.
- **[API Client Layer](#6.2)** - Axios-based API services and error handling.
- **[State Management](#6.3)** - Zustand stores and synchronization hooks.
- **[Wizard and Inspiration Interfaces](#6.4)** - Project creation workflows.
- **[Chapter Interface](#6.5)** - Chapter writing and generation UI.
- **[Outline Interface](#6.6)** - Outline management and expansion UI.
- **[Expansion Plan Editor](#6.7)** - Chapter planning interface.
- **[Settings Interface](#6.8)** - AI provider and API key configuration UI.

**Sources:** [frontend/src/App.tsx:1-80](), [frontend/src/services/api.ts:1-150](), [frontend/src/types/index.ts:1-250]()

## Technology Stack

The frontend is built with the following core technologies:

| Technology | Version | Purpose | Key Files |
|------------|---------|---------|-----------|
| **React** | 18.x | UI component library | [frontend/src/App.tsx]() |
| **TypeScript** | 5.x | Type-safe JavaScript | [frontend/src/types/index.ts]() |
| **Ant Design** | 5.x | UI component framework | [frontend/src/App.tsx:3-23]() |
| **React Router** | 6.x | Client-side routing | [frontend/src/App.tsx:1]() |
| **Zustand** | 4.x | State management | [frontend/src/store/index.ts]() |
| **Axios** | 1.x | HTTP client | [frontend/src/services/api.ts:1-75]() |

**Sources:** [frontend/src/App.tsx:1-30](), [frontend/src/services/api.ts:68-75]()

## Directory Structure

The frontend follows a feature-organized structure with clear separation of concerns:

```
frontend/
├── src/
│   ├── App.tsx                     # Root component with BrowserRouter
│   ├── pages/                      # Page-level route components
│   │   ├── Login.tsx               # Auth entry [frontend/src/pages/Login.tsx]()
│   │   ├── ProjectList.tsx         # Dashboard [frontend/src/pages/ProjectList.tsx]()
│   │   ├── ProjectWizardNew.tsx    # Guided creation [frontend/src/pages/ProjectWizardNew.tsx]()
│   │   ├── Inspiration.tsx         # Conversational mode [frontend/src/pages/Inspiration.tsx]()
│   │   ├── ProjectDetail.tsx       # Layout for project routes [frontend/src/pages/ProjectDetail.tsx]()
│   │   ├── Chapters.tsx            # Chapter management [frontend/src/pages/Chapters.tsx]()
│   │   └── WritingStyles.tsx       # Style management [frontend/src/pages/WritingStyles.tsx]()
│   ├── components/                 # Reusable UI components
│   │   ├── ProtectedRoute.tsx      # Auth guard [frontend/src/components/ProtectedRoute.tsx]()
│   │   └── SpringFestival.tsx      # Seasonal UI [frontend/src/components/SpringFestival.tsx]()
│   ├── services/                   # API client layer
│   │   └── api.ts                  # Central API definitions [frontend/src/services/api.ts]()
│   ├── store/                      # Zustand state management
│   │   ├── index.ts                # Main store [frontend/src/store/index.ts]()
│   │   └── hooks.ts                # Sync hooks [frontend/src/store/hooks.ts]()
│   └── types/                      # TS definitions [frontend/src/types/index.ts]()
```

**Sources:** [frontend/src/App.tsx:2-30](), [frontend/src/pages/ProjectDetail.tsx:115-188]()

## Frontend Architecture Diagram

### System Entity Mapping

This diagram bridges the Natural Language concepts to the specific Code Entities used in the frontend implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Writer"]
        Project["Novel Project"]
        Chapter["Story Chapter"]
        AI["AI Assistant"]
    end

    subgraph "Code Entity Space (Frontend)"
        Auth["authApi / ProtectedRoute"]
        P_Store["useStore / currentProject"]
        C_Page["Chapters.tsx / ChapterReader.tsx"]
        SSE["ssePost / SSEClientOptions"]
        API["api (AxiosInstance)"]
    end

    User --> Auth
    Project --> P_Store
    Chapter --> C_Page
    AI --> SSE
    SSE --> API
    API --> Auth
```

**Sources:** [frontend/src/services/api.ts:68-150](), [frontend/src/App.tsx:43-73](), [frontend/src/store/index.ts]()

### Navigation and Data Flow

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        LocalStorage["localStorage<br/>- sidebarCollapsed"]
    end
    
    subgraph ReactApp["React Application (App.tsx)"]
        Routes["Routes"]
        
        subgraph Public["Public"]
            Login["Login.tsx"]
        end
        
        subgraph Protected["Protected (ProtectedRoute)"]
            Dashboard["ProjectList.tsx"]
            Wizard["ProjectWizardNew.tsx"]
            Detail["ProjectDetail.tsx (Parent)"]
            
            subgraph Nested["Project Sub-pages"]
                World["WorldSetting.tsx"]
                Outline["Outline.tsx"]
                Chars["Characters.tsx"]
                Chaps["Chapters.tsx"]
                Styles["WritingStyles.tsx"]
            end
        end
    end
    
    subgraph Services["Services & State"]
        Store["useStore (Zustand)"]
        SyncHooks["useCharacterSync / useOutlineSync"]
        APILayer["api.ts (Axios)"]
    end

    Login --> LocalStorage
    Dashboard --> Store
    Detail --> SyncHooks
    SyncHooks --> APILayer
    APILayer --> Store
    Detail --> Nested
```

**Sources:** [frontend/src/App.tsx:43-73](), [frontend/src/pages/ProjectDetail.tsx:78-110](), [frontend/src/services/api.ts:152-230]()

## Routing Overview

The application uses React Router v6 with nested routes and authentication protection. The configuration is defined in `App.tsx` [frontend/src/App.tsx:43-73]().

### Key Routes

| Path | Component | Description |
|------|-----------|-------------|
| `/login` | `Login` | Auth entry point [frontend/src/App.tsx:44]() |
| `/projects` | `ProjectList` | Main dashboard [frontend/src/App.tsx:48]() |
| `/wizard` | `ProjectWizardNew` | Guided project setup [frontend/src/App.tsx:49]() |
| `/project/:projectId` | `ProjectDetail` | Parent layout for project content [frontend/src/App.tsx:56]() |
| `.../chapters` | `Chapters` | Chapter management sub-page [frontend/src/App.tsx:65]() |
| `.../writing-styles`| `WritingStyles` | Style management sub-page [frontend/src/App.tsx:68]() |

For details on navigation flow and guards, see **[Routing and Navigation](#6.1)**.

**Sources:** [frontend/src/App.tsx:43-73]()

## State Management and Data Sync

The frontend utilizes **Zustand** for global state and custom hooks for synchronizing data with the backend.

- **`useStore`**: Central store for projects, current project context, and loading states [frontend/src/store/index.ts]().
- **Synchronization Hooks**: Specialized hooks like `useCharacterSync`, `useOutlineSync`, and `useChapterSync` handle the fetching and store updates for specific project domains [frontend/src/pages/ProjectDetail.tsx:78-81]().
- **Initialization**: `ProjectDetail` orchestrates the initial data load when a project is selected, calling `refreshOutlines`, `refreshCharacters`, and `refreshChapters` in parallel [frontend/src/pages/ProjectDetail.tsx:83-106]().

For details, see **[State Management](#6.3)**.

**Sources:** [frontend/src/pages/ProjectDetail.tsx:66-110](), [frontend/src/store/index.ts]()

## API and Communication

The API layer is built on **Axios** with interceptors for global error handling and authentication status monitoring [frontend/src/services/api.ts:86-151]().

- **Auth Interceptor**: Detects `401 Unauthorized` responses, checks if the user is unauthenticated, and redirects to `/login` if necessary [frontend/src/services/api.ts:102-118]().
- **Streaming (SSE)**: Uses `ssePost` for real-time AI content generation, such as world building and chapter writing [frontend/src/services/api.ts:3]().
- **Service Objects**: Grouped API calls (e.g., `authApi`, `userApi`, `settingsApi`, `writingStyleApi`) provide a clean interface for components [frontend/src/services/api.ts:153-230]().

For details, see **[API Client Layer](#6.2)**.

**Sources:** [frontend/src/services/api.ts:1-151]()

## Core Feature Interfaces

The frontend is divided into several specialized interfaces:

- **Creation Interfaces**: `ProjectWizardNew` and `Inspiration` provide structured and conversational paths to start new projects. For details, see **[Wizard and Inspiration Interfaces](#6.4)**.
- **Content Management**: `Chapters` and `Outline` manage the core story structure. `Chapters` supports batch generation and analysis [frontend/src/pages/Chapters.tsx](). For details, see **[Chapter Interface](#6.5)** and **[Outline Interface](#6.6)**.
- **Writing Tools**: `WritingStyles` allows users to define custom AI prompts for specific prose styles [frontend/src/pages/WritingStyles.tsx:88-105](). It supports setting a default style for a project [frontend/src/pages/WritingStyles.tsx:142-155](). For details, see **[Settings Interface](#6.8)**.

**Sources:** [frontend/src/pages/ProjectDetail.tsx:115-188](), [frontend/src/pages/WritingStyles.tsx:32-60]()

---

# Page: Routing and Navigation

# Routing and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/components/ProtectedRoute.tsx
- frontend/src/pages/BookshelfPage.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx
- frontend/src/utils/sidebarState.ts

</details>



## Purpose and Scope

This document describes the frontend routing architecture in MuMuAINovel, including route configuration, authentication protection, and navigation patterns. The routing system uses React Router v6 to manage client-side navigation between different views of the application.

For information about state management during navigation, see State Management. For details on the authentication mechanism that protects routes, see User Authentication and Authorization.

## Route Configuration Overview

The application uses a centralized route configuration defined in `App.tsx`. All routes are managed by a `BrowserRouter` component with future compatibility flags enabled [frontend/src/App.tsx:37-42]().

**Route Hierarchy Diagram**

```mermaid
graph TB
    BrowserRouter["BrowserRouter<br/>(with v7 future flags)"]
    
    subgraph "Public Routes"
        LoginRoute["/login → Login"]
        CallbackRoute["/auth/callback → AuthCallback"]
    end
    
    subgraph "Protected Top-Level Routes"
        RootRoute["/ → ProjectList"]
        ProjectsRoute["/projects → ProjectList"]
        WizardRoute["/wizard → ProjectWizardNew"]
        InspirationRoute["/inspiration → Inspiration"]
        SettingsRoute["/settings → Settings"]
        PromptTemplatesRoute["/prompt-templates → PromptTemplates"]
        MCPPluginsRoute["/mcp-plugins → MCPPlugins"]
        UserManagementRoute["/user-management → UserManagement"]
        ChapterReaderRoute["/chapters/:chapterId/reader → ChapterReader"]
    end
    
    subgraph "Protected Nested Routes"
        ProjectRoute["/project/:projectId → ProjectDetail"]
        
        subgraph "Nested Under ProjectDetail"
            IndexRedirect["index → Navigate to sponsor"]
            WorldRoute["world-setting → WorldSetting"]
            CareersRoute["careers → Careers"]
            OutlineRoute["outline → Outline"]
            CharactersRoute["characters → Characters"]
            RelationshipsRoute["relationships → Relationships"]
            RelGraphRoute["relationships-graph → RelationshipGraph"]
            OrganizationsRoute["organizations → Organizations"]
            ChaptersRoute["chapters → Chapters"]
            ChapterAnalysisRoute["chapter-analysis → ChapterAnalysis"]
            ForeshadowsRoute["foreshadows → Foreshadows"]
            StylesRoute["writing-styles → WritingStyles"]
            WorkshopRoute["prompt-workshop → PromptWorkshop"]
            SponsorRoute["sponsor → Sponsor"]
        end
    end
    
    BrowserRouter --> LoginRoute
    BrowserRouter --> CallbackRoute
    BrowserRouter --> RootRoute
    BrowserRouter --> ProjectsRoute
    BrowserRouter --> WizardRoute
    BrowserRouter --> InspirationRoute
    BrowserRouter --> SettingsRoute
    BrowserRouter --> PromptTemplatesRoute
    BrowserRouter --> MCPPluginsRoute
    BrowserRouter --> UserManagementRoute
    BrowserRouter --> ChapterReaderRoute
    BrowserRouter --> ProjectRoute
    
    ProjectRoute --> IndexRedirect
    ProjectRoute --> WorldRoute
    ProjectRoute --> CareersRoute
    ProjectRoute --> OutlineRoute
    ProjectRoute --> CharactersRoute
    ProjectRoute --> RelationshipsRoute
    ProjectRoute --> RelGraphRoute
    ProjectRoute --> OrganizationsRoute
    ProjectRoute --> ChaptersRoute
    ProjectRoute --> ChapterAnalysisRoute
    ProjectRoute --> ForeshadowsRoute
    ProjectRoute --> StylesRoute
    ProjectRoute --> WorkshopRoute
    ProjectRoute --> SponsorRoute
```

Sources: [frontend/src/App.tsx:32-77]()

## Public Routes

The application defines two public routes that do not require authentication:

| Route | Component | Purpose |
|-------|-----------|---------|
| `/login` | `Login` | User authentication entry point (local or OAuth) [frontend/src/App.tsx:44]() |
| `/auth/callback` | `AuthCallback` | OAuth callback handler for LinuxDO integration [frontend/src/App.tsx:45]() |

Sources: [frontend/src/App.tsx:44-45]()

## Protected Routes and Authentication Guard

All application features except login are protected by the `ProtectedRoute` component [frontend/src/App.tsx:27](). This component performs an asynchronous authentication check using `authApi.getCurrentUser()` [frontend/src/components/ProtectedRoute.tsx:17-29]().

**Protected Route Logic**

```mermaid
graph LR
    Route["Route Definition"]
    ProtectedRoute["ProtectedRoute"]
    AuthCheck{"authApi.getCurrentUser()"}
    SessionMgr["sessionManager.start()"]
    PageComponent["Page Component"]
    LoginRedirect["Navigate to /login"]
    
    Route --> ProtectedRoute
    ProtectedRoute --> AuthCheck
    AuthCheck -->|Success| SessionMgr
    SessionMgr --> PageComponent
    AuthCheck -->|Failure| LoginRedirect
```

If the user is not authenticated, the component redirects to `/login` while preserving the original path in a `redirect` query parameter [frontend/src/components/ProtectedRoute.tsx:50]().

Sources: [frontend/src/components/ProtectedRoute.tsx:12-54](), [frontend/src/App.tsx:47-56]()

## Nested Project Routes

The `/project/:projectId` route uses React Router's nested routing. `ProjectDetail` serves as the layout wrapper containing a sidebar and a main content area defined by an `<Outlet />` [frontend/src/pages/ProjectDetail.tsx:2]().

### Navigation Mapping

| Nested Path | Component | Purpose |
|-------------|-----------|---------|
| index | `Navigate` | Redirects to `sponsor` [frontend/src/App.tsx:57]() |
| `world-setting` | `WorldSetting` | World-building management [frontend/src/App.tsx:58]() |
| `outline` | `Outline` | Story outlines and expansion [frontend/src/App.tsx:60]() |
| `chapters` | `Chapters` | Chapter management and AI generation [frontend/src/App.tsx:65]() |
| `writing-styles` | `WritingStyles` | AI style configuration [frontend/src/App.tsx:68]() |

### Data Synchronization on Navigation

When `ProjectDetail` mounts or the `projectId` parameter changes, it triggers a sequence of data loading operations to populate the `Zustand` store [frontend/src/pages/ProjectDetail.tsx:83-111]().

1. Calls `projectApi.getProject(id)` to set the `currentProject` [frontend/src/pages/ProjectDetail.tsx:88-89]().
2. Parallelizes data fetching using `refreshOutlines`, `refreshCharacters`, and `refreshChapters` hooks [frontend/src/pages/ProjectDetail.tsx:92-96]().
3. Clears project data on unmount via `clearProjectData` [frontend/src/pages/ProjectDetail.tsx:109]().

Sources: [frontend/src/pages/ProjectDetail.tsx:36-111](), [frontend/src/App.tsx:56-72]()

## Navigation Patterns

**Route-to-Component Mapping**

This diagram associates URL patterns with specific code entities:

```mermaid
graph LR
    subgraph "URL Paths"
        P1["/projects"]
        P2["/wizard"]
        P3["/project/:projectId/outline"]
        P4["/project/:projectId/chapters"]
        P5["/chapters/:chapterId/reader"]
    end
    
    subgraph "React Components"
        C1["ProjectList.tsx"]
        C2["ProjectWizardNew.tsx"]
        C3["Outline.tsx"]
        C4["Chapters.tsx"]
        C5["ChapterReader.tsx"]
    end
    
    P1 --- C1
    P2 --- C2
    P3 --- C3
    P4 --- C4
    P5 --- C5
```

### Sidebar and Responsive Navigation

The `ProjectDetail` component manages sidebar state using `localStorage` through utility functions `getStoredSidebarCollapsed` and `setStoredSidebarCollapsed` [frontend/src/pages/ProjectDetail.tsx:40](), [frontend/src/utils/sidebarState.ts:3-26](). 

It handles mobile responsiveness by detecting window width:
- **Mobile Mode**: Uses an Ant Design `Drawer` for navigation [frontend/src/pages/ProjectDetail.tsx:41-42]().
- **Desktop Mode**: Uses a standard `Sider` with collapsible state [frontend/src/pages/ProjectDetail.tsx:31]().

### Programmatic Navigation Examples

- **Bookshelf**: The `BookshelfPage` component receives navigation callbacks like `onEnterProject` and `onStartWizard` to transition users into specific project contexts [frontend/src/pages/BookshelfPage.tsx:21-23]().
- **Writing Styles**: The `WritingStyles` component allows setting a default style for a specific project, which internally relies on the `currentProject.id` from the route context [frontend/src/pages/WritingStyles.tsx:142-155]().

Sources: [frontend/src/pages/ProjectDetail.tsx:34-66](), [frontend/src/utils/sidebarState.ts:1-29](), [frontend/src/pages/BookshelfPage.tsx:35-56](), [frontend/src/pages/WritingStyles.tsx:32-60]()

---

# Page: API Client Layer

# API Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/services/api.ts
- frontend/src/types/index.ts
- frontend/src/utils/sessionManager.ts

</details>



## Purpose and Scope

The API Client Layer provides a centralized, type-safe interface for all HTTP communication between the React frontend and the FastAPI backend. This layer abstracts REST API calls and Server-Sent Events (SSE) streaming, handling authentication, error management, and response transformation automatically.

For information about SSE streaming implementation details, see [Server-Sent Events (SSE) for Streaming](#5.5). For state management integration with API data, see [State Management](#6.3). For backend API endpoint specifications, see [API Reference](#8).

**Sources**: [frontend/src/services/api.ts:1-878]()

---

## Core Architecture

The API client is built on an axios instance configured with global settings for `baseURL`, `timeout`, `credentials`, and `headers`. All API communication flows through this central instance, enabling consistent request/response handling.

### Axios Instance Configuration

The base axios instance is configured at [frontend/src/services/api.ts:69-76]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `baseURL` | `/api` | Base path for all API requests |
| `timeout` | `120000` (120s) | Maximum request duration for AI generation |
| `headers.Content-Type` | `application/json` | Default content type |
| `withCredentials` | `true` | Include cookies for session-based authentication |

**Sources**: [frontend/src/services/api.ts:69-76]()

---

### API Client Architecture Diagram

```mermaid
graph TB
    subgraph "React Components"
        Pages["Pages<br/>(ProjectList, Chapters, etc.)"]
        Hooks["Custom Hooks<br/>(useChapterSync, useProjectSync)"]
    end
    
    subgraph "API Client Layer - api.ts"
        AxiosInstance["axios.create()<br/>baseURL: /api<br/>timeout: 120s<br/>withCredentials: true"]
        
        subgraph "Interceptors"
            RequestInterceptor["Request Interceptor<br/>lines 78-85"]
            ResponseInterceptor["Response Interceptor<br/>lines 87-151"]
        end
        
        subgraph "Service Objects"
            AuthApi["authApi<br/>lines 153-199"]
            UserApi["userApi<br/>lines 201-220"]
            SettingsApi["settingsApi<br/>lines 222-305"]
            ProjectApi["projectApi<br/>lines 307-387"]
            OutlineApi["outlineApi<br/>lines 389-514"]
            CharacterApi["characterApi<br/>lines 516-561"]
            ChapterApi["chapterApi<br/>lines 563-605"]
            WritingStyleApi["writingStyleApi<br/>lines 607-641"]
            InspirationApi["inspirationApi<br/>lines 650-680"]
            WizardStreamApi["wizardStreamApi<br/>lines 685-778"]
            McpPluginApi["mcpPluginApi<br/>lines 780-821"]
        end
    end
    
    subgraph "SSE Client"
        SseClient["sseClient.ssePost()<br/>utils/sseClient"]
    end
    
    subgraph "Backend API"
        FastAPI["FastAPI Routers<br/>/api/auth<br/>/api/projects<br/>/api/chapters<br/>..."]
    end
    
    Pages --> Hooks
    Hooks --> AuthApi
    Hooks --> ProjectApi
    Hooks --> ChapterApi
    Hooks --> OutlineApi
    
    AuthApi --> AxiosInstance
    UserApi --> AxiosInstance
    SettingsApi --> AxiosInstance
    ProjectApi --> AxiosInstance
    OutlineApi --> AxiosInstance
    CharacterApi --> AxiosInstance
    ChapterApi --> AxiosInstance
    WritingStyleApi --> AxiosInstance
    InspirationApi --> AxiosInstance
    
    WizardStreamApi --> SseClient
    
    AxiosInstance --> RequestInterceptor
    RequestInterceptor --> FastAPI
    FastAPI --> ResponseInterceptor
    ResponseInterceptor --> AxiosInstance
    
    SseClient --> FastAPI
```

**Sources**: [frontend/src/services/api.ts:69-821](), [frontend/src/types/index.ts:1-294]()

---

## Request and Response Interceptors

Interceptors provide a centralized mechanism for request preprocessing and response transformation/error handling.

### Request Interceptor

The request interceptor [frontend/src/services/api.ts:78-85]() is currently minimal, primarily serving as an extension point for future authentication token injection or request logging.

### Response Interceptor

The response interceptor [frontend/src/services/api.ts:87-151]() handles two critical functions:

1. **Automatic data extraction**: Returns `response.data` directly, simplifying API usage [frontend/src/services/api.ts:88-90]().
2. **Comprehensive error handling**: Transforms HTTP errors into user-friendly messages and handles session expiration [frontend/src/services/api.ts:91-150]().

**Sources**: [frontend/src/services/api.ts:78-151]()

---

### Error Handling Flow

```mermaid
graph TB
    Response["HTTP Response"]
    
    Success{"Status 2xx?"}
    
    ExtractData["Extract response.data<br/>line 89"]
    
    ErrorHandler{"Error Type?"}
    
    ResponseError{"Has response?"}
    
    StatusHandler{"HTTP Status?"}
    
    Status400["400: Bad Request<br/>请求参数错误<br/>lines 99-101"]
    Status401["401: Unauthorized<br/>redirect to /login<br/>lines 102-118"]
    Status403["403: Forbidden<br/>没有权限访问<br/>lines 119-121"]
    Status404["404: Not Found<br/>请求的资源不存在<br/>lines 122-124"]
    Status422["422: Validation Error<br/>请求参数验证失败<br/>lines 125-130"]
    Status500["500: Server Error<br/>服务器内部错误<br/>lines 131-133"]
    Status503["503: Service Unavailable<br/>服务暂时不可用<br/>lines 134-136"]
    StatusOther["Other Status<br/>Extract detail/message<br/>lines 137-139"]
    
    NetworkError["Network Error<br/>网络错误，请检查网络连接<br/>lines 140-141"]
    
    OtherError["Other Error<br/>Extract error.message<br/>lines 142-144"]
    
    ShowMessage["message.error()<br/>Display error<br/>line 146"]
    
    LogError["console.error()<br/>Log details<br/>line 147"]
    
    RejectPromise["Promise.reject(error)<br/>line 149"]
    
    Response --> Success
    Success -->|Yes| ExtractData
    Success -->|No| ErrorHandler
    
    ErrorHandler --> ResponseError
    ResponseError -->|Yes| StatusHandler
    ResponseError -->|No<br/>Has request?| NetworkError
    ResponseError -->|No<br/>No request| OtherError
    
    StatusHandler -->|400| Status400
    StatusHandler -->|401| Status401
    StatusHandler -->|403| Status403
    StatusHandler -->|404| Status404
    StatusHandler -->|422| Status422
    StatusHandler -->|500| Status500
    StatusHandler -->|503| Status503
    StatusHandler -->|Other| StatusOther
    
    Status400 --> ShowMessage
    Status401 --> ShowMessage
    Status403 --> ShowMessage
    Status404 --> ShowMessage
    Status422 --> ShowMessage
    Status500 --> ShowMessage
    Status503 --> ShowMessage
    StatusOther --> ShowMessage
    NetworkError --> ShowMessage
    OtherError --> ShowMessage
    
    ShowMessage --> LogError
    LogError --> RejectPromise
```

**Key Error Handling Features**:
- **Automatic 401 redirect**: [frontend/src/services/api.ts:114-116]() redirects to `/login` on unauthorized access if the user is not already on the login page.
- **Detailed validation errors**: [frontend/src/services/api.ts:125-130]() logs validation details from FastAPI's 422 responses.
- **User-friendly messages**: Extracts `detail` or `message` fields from backend error responses.
- **Automatic error display**: Uses Ant Design's `message.error()` for immediate UI feedback [frontend/src/services/api.ts:146]().

**Sources**: [frontend/src/services/api.ts:87-151]()

---

## Session Management

The `SessionManager` class handles client-side session monitoring, automatic token refreshing, and activity tracking to prevent unexpected logouts.

### Session Management Flow

```mermaid
graph TD
    Start["sessionManager.start()<br/>line 24"]
    Check["checkSession()<br/>line 78"]
    GetExpire["getSessionExpireTime()<br/>line 174"]
    Refresh["refreshSession()<br/>line 124"]
    Expired["handleSessionExpired()<br/>line 144"]
    
    Start --> GetExpire
    GetExpire --> Check
    Check -- "remaining < REFRESH_THRESHOLD" --> Refresh
    Check -- "remaining <= 0" --> Expired
    Refresh -- "authApi.refreshSession()" --> Check
```

**Key Logic**:
- **Automatic Refresh**: Triggers when the session has less than 30 minutes remaining (`REFRESH_THRESHOLD`) [frontend/src/utils/sessionManager.ts:15, 108-115]().
- **Activity Tracking**: Only refreshes if user activity (clicks, scrolls, etc.) has been detected within the last 30 minutes [frontend/src/utils/sessionManager.ts:16, 112, 192-225]().
- **Cookie-based Monitoring**: Reads the `session_expire_at` cookie to determine expiration [frontend/src/utils/sessionManager.ts:174-187]().

**Sources**: [frontend/src/utils/sessionManager.ts:1-241]()

---

## Service Objects Organization

The API client exports specialized service objects, each encapsulating related endpoints. This organization promotes maintainability and discoverability.

### Complete Service Method Reference

| Service | Methods | Purpose |
|---------|---------|---------|
| **authApi** | `getAuthConfig`, `localLogin`, `emailLogin`, `getLinuxDOAuthUrl`, `getCurrentUser`, `refreshSession`, `logout` | Authentication and session management [frontend/src/services/api.ts:153-199]() |
| **userApi** | `getCurrentUser`, `listUsers`, `setAdmin`, `deleteUser`, `getUser`, `resetPassword` | User profile management [frontend/src/services/api.ts:201-220]() |
| **settingsApi** | `getSettings`, `saveSettings`, `getAvailableModels`, `testApiConnection`, `getPresets`, `activatePreset` | API key and LLM configuration management [frontend/src/services/api.ts:222-305]() |
| **projectApi** | `getProjects`, `getProject`, `createProject`, `updateProject`, `deleteProject`, `exportProject`, `importProject` | Project CRUD and import/export [frontend/src/services/api.ts:307-387]() |
| **outlineApi** | `getOutlines`, `createOutline`, `updateOutline`, `reorderOutlines`, `generateOutline`, `expandOutline`, `batchExpandOutlines` | Outline management and AI expansion [frontend/src/services/api.ts:389-514]() |
| **characterApi** | `getCharacters`, `getCharacter`, `createCharacter`, `updateCharacter`, `deleteCharacter`, `generateCharacter` | Character CRUD and AI generation [frontend/src/services/api.ts:516-561]() |
| **chapterApi** | `getChapters`, `getChapter`, `createChapter`, `updateChapter`, `deleteChapter`, `checkCanGenerate` | Chapter management and generation [frontend/src/services/api.ts:563-605]() |
| **wizardStreamApi** | `generateWorldBuildingStream`, `generateCharactersStream`, `generateCompleteOutlineStream` | SSE-based wizard generation [frontend/src/services/api.ts:685-778]() |
| **mcpPluginApi** | `getPlugins`, `createPlugin`, `updatePlugin`, `testPlugin`, `getPluginTools`, `callTool` | MCP plugin management [frontend/src/services/api.ts:780-821]() |

**Sources**: [frontend/src/services/api.ts:153-821]()

---

## Type Safety with TypeScript

All API methods are fully typed using TypeScript interfaces defined in [frontend/src/types/index.ts](). The axios instance is configured with generic types that enforce type safety at compile time.

### Type Flow Diagram

```mermaid
graph TB
    subgraph "Type Definitions - types/index.ts"
        RequestTypes["Request Types<br/>ProjectCreate [line 184]<br/>ChapterUpdate [line 373]<br/>OutlineExpansionRequest [line 309]"]
        ResponseTypes["Response Types<br/>Project [line 156]<br/>Chapter [line 343]<br/>OutlineExpansionResponse [line 315]"]
    end
    
    subgraph "API Client - services/api.ts"
        ApiMethod["API Method<br/>api.get&lt;unknown, ResponseType&gt;<br/>api.post&lt;unknown, ResponseType&gt;"]
    end
    
    subgraph "React Components"
        HookUsage["Custom Hook<br/>const data = await projectApi.getProject(id)"]
        TypedData["Typed Data<br/>data: Project"]
    end
    
    RequestTypes --> ApiMethod
    ResponseTypes --> ApiMethod
    ApiMethod --> HookUsage
    HookUsage --> TypedData
```

**Key Type Safety Examples**:
- **Project Operations**: Uses `Project` [frontend/src/types/index.ts:156](), `ProjectCreate` [frontend/src/types/index.ts:184](), and `ProjectUpdate` [frontend/src/types/index.ts:199]().
- **Outline Operations**: Uses `Outline` [frontend/src/types/index.ts:249](), `OutlineCreate` [frontend/src/types/index.ts:261](), and `OutlineUpdate` [frontend/src/types/index.ts:269]().
- **Settings**: Uses `Settings` [frontend/src/types/index.ts:74]() and `SettingsUpdate` [frontend/src/types/index.ts:94]().

**Sources**: [frontend/src/services/api.ts:153-878](), [frontend/src/types/index.ts:1-733]()

---

## SSE Integration

The `wizardStreamApi` service object integrates with the SSE client for real-time AI generation streaming. Unlike regular REST APIs, SSE methods use the `ssePost()` function from [frontend/src/utils/sseClient.ts]().

### SSE Method Pattern

All `wizardStreamApi` methods follow a consistent pattern [frontend/src/services/api.ts:685-778]():

```typescript
generateWorldBuildingStream: (
  data: { /* request parameters */ },
  options?: SSEClientOptions  // Callbacks for progress/complete/error
) => ssePost<WorldBuildingResponse>(
  '/api/wizard-stream/world-building',
  data,
  options
)
```

**SSE Methods**:
- `generateWorldBuildingStream` [frontend/src/services/api.ts:685-699]()
- `generateCharactersStream` [frontend/src/services/api.ts:701-715]()
- `generateCompleteOutlineStream` [frontend/src/services/api.ts:717-731]()
- `updateWorldBuildingStream` [frontend/src/services/api.ts:733-747]()
- `regenerateWorldBuildingStream` [frontend/src/services/api.ts:749-763]()

**Sources**: [frontend/src/services/api.ts:685-763](), [frontend/src/utils/sseClient.ts:1-50]()

---

## Special Request Handling

### File Upload and Download

#### File Upload (FormData)

[frontend/src/services/api.ts:358-371]() and [frontend/src/services/api.ts:374-386]() demonstrate `FormData` handling for project import:

```typescript
validateImportFile: (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post<unknown, BookImportPreview>('/projects/validate-import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
}
```

#### File Download (Blob)

[frontend/src/services/api.ts:324-355]() demonstrates blob handling for project export. It uses a raw `axios` instance to bypass the default response interceptor that extracts `.data`, allowing access to headers for filename extraction.

**Key Steps**:
1. Request with `responseType: 'blob'`.
2. Extract filename from `content-disposition` header.
3. Create a temporary `ObjectURL` and trigger a programmatic click on an `<a>` element.
4. Revoke the URL to free memory.

**Sources**: [frontend/src/services/api.ts:324-386]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/schemas/chapter.py
- frontend/src/pages/BookshelfPage.tsx
- frontend/src/pages/Chapters.tsx
- frontend/src/store/eventBus.ts
- frontend/src/store/hooks.ts
- frontend/src/utils/sidebarState.ts

</details>



This document describes the frontend state management architecture in MuMuAINovel. The system uses **Zustand** for global state management and custom hooks to synchronize state with the backend APIs. For information about backend data persistence, see Database Architecture. For API communication patterns, see SSE Streaming Implementation.

## Overview

The frontend maintains global state for:
- User projects list
- Current project details
- Story outlines
- Chapters
- Characters and relationships
- Loading states

State is managed through:
1. **Zustand Store**: Central state container located in `frontend/src/store/index.ts`.
2. **Custom Sync Hooks**: Hooks like `useProjectSync` and `useOutlineSync` that bridge API calls and state updates.
3. **Event Bus**: A singleton event emitter for cross-component communication that doesn't fit the unidirectional state flow [frontend/src/store/eventBus.ts:13-83]().
4. **Component Consumption**: React components access state via the `useStore` hook.

---

## Zustand Store Architecture

The application uses Zustand for lightweight, hook-based state management. The store is structured as a single global state object with typed interfaces.

### Store Structure

The following diagram illustrates the relationship between the Zustand store, custom sync hooks, and page components.

**Diagram: Frontend State Flow Architecture**
```mermaid
graph TB
    subgraph ZustandStore["Zustand Store (store/index.ts)"]
        StoreInterface["Store Interface"]
        
        subgraph StateSlices["State Slices"]
            Projects["projects: Project[]"]
            CurrentProject["currentProject: Project | null"]
            Outlines["outlines: Outline[]"]
            Chapters["chapters: Chapter[]"]
            Characters["characters: Character[]"]
            Loading["loading: boolean"]
        end
        
        subgraph Actions["Actions (Setters)"]
            SetProjects["setProjects(projects)"]
            AddProject["addProject(project)"]
            UpdateProject["updateProject(id, project)"]
            RemoveProject["removeProject(id)"]
            SetOutlines["setOutlines(outlines)"]
            AddOutline["addOutline(outline)"]
            UpdateOutline["updateOutline(id, outline)"]
            RemoveOutline["removeOutline(id)"]
            SetChapters["setChapters(chapters)"]
            AddChapter["addChapter(chapter)"]
            UpdateChapter["updateChapter(id, chapter)"]
            RemoveChapter["removeChapter(id)"]
            SetCharacters["setCharacters(characters)"]
            AddCharacter["addCharacter(character)"]
            RemoveCharacter["removeCharacter(id)"]
            SetLoading["setLoading(loading)"]
        end
    end
    
    subgraph CustomHooks["Custom Hooks (store/hooks.ts)"]
        UseProjectSync["useProjectSync"]
        UseOutlineSync["useOutlineSync"]
        UseChapterSync["useChapterSync"]
        UseCharacterSync["useCharacterSync"]
    end
    
    subgraph Components["Page Components"]
        ProjectPages["BookshelfPage.tsx"]
        OutlinePages["Outline.tsx"]
        ChapterPages["Chapters.tsx"]
    end
    
    ProjectPages -->|"useStore()"| Projects
    ProjectPages -->|"useStore()"| Loading
    OutlinePages -->|"useStore()"| CurrentProject
    OutlinePages -->|"useStore()"| Outlines
    ChapterPages -->|"useStore()"| Chapters
    
    UseProjectSync -->|"updates"| SetProjects
    UseProjectSync -->|"updates"| AddProject
    UseProjectSync -->|"updates"| UpdateProject
    UseProjectSync -->|"updates"| RemoveProject
    
    UseOutlineSync -->|"updates"| SetOutlines
    UseOutlineSync -->|"updates"| AddOutline
    UseOutlineSync -->|"updates"| UpdateOutline
    UseOutlineSync -->|"updates"| RemoveOutline
    
    UseChapterSync -->|"updates"| SetChapters
    UseChapterSync -->|"updates"| AddChapter
    UseChapterSync -->|"updates"| UpdateChapter
    UseChapterSync -->|"updates"| RemoveChapter
    
    UseCharacterSync -->|"updates"| SetCharacters
    UseCharacterSync -->|"updates"| AddCharacter
    UseCharacterSync -->|"updates"| RemoveCharacter
    
    ProjectPages -->|"uses"| UseProjectSync
    OutlinePages -->|"uses"| UseOutlineSync
    ChapterPages -->|"uses"| UseChapterSync
```

**Store State Schema**

| State Property | Type | Description |
|---|---|---|
| `projects` | `Project[]` | List of all user projects |
| `currentProject` | `Project \| null` | Currently selected project for detail view |
| `outlines` | `Outline[]` | Story outline items for current project |
| `chapters` | `Chapter[]` | Chapter content for current project |
| `characters` | `Character[]` | Characters for current project |
| `loading` | `boolean` | Global loading indicator |

**Sources**: [frontend/src/store/hooks.ts:30-30](), [frontend/src/store/hooks.ts:96-96](), [frontend/src/store/hooks.ts:149-149](), [frontend/src/store/hooks.ts:229-229]()

---

## Custom Sync Hooks Pattern

Custom hooks encapsulate the logic for syncing backend data with the Zustand store. They provide a clean API for components to trigger data operations without directly managing API calls or state updates.

### Hook Architecture

**Diagram: Data Synchronization Flow**
```mermaid
graph LR
    Component["Component<br/>(Chapters.tsx)"]
    Hook["Custom Hook<br/>(useChapterSync)"]
    API["API Service<br/>(services/api.ts)"]
    Store["Zustand Store"]
    Backend["Backend API<br/>(api/chapters.py)"]
    
    Component -->|"1. Call hook function<br/>refreshChapters()"| Hook
    Hook -->|"2. HTTP Request"| API
    API -->|"3. REST/SSE"| Backend
    Backend -->|"4. Response data"| API
    API -->|"5. Return data"| Hook
    Hook -->|"6. setChapters(data)"| Store
    Store -->|"7. Trigger re-render"| Component
```

### useProjectSync Hook

The `useProjectSync` hook manages project-level operations. Components call hook methods, which handle API communication and state synchronization [frontend/src/store/hooks.ts:29-90]().

**Hook Implementation**
The hook extracts store setters and wraps them with API calls [frontend/src/store/hooks.ts:30-30]():
```typescript
const { setProjects, setLoading, addProject, updateProject, removeProject } = useStore();
```

| Method | Description | API Endpoint | State Updates |
|---|---|---|---|
| `refreshProjects()` | Fetches all projects from API | `GET /api/projects` | Calls `setProjects()` [frontend/src/store/hooks.ts:33-47]() |
| `createProject(data)` | Creates new project | `POST /api/projects` | Calls `addProject()` [frontend/src/store/hooks.ts:50-59]() |
| `updateProjectSync(id, data)` | Updates project details | `PUT /api/projects/{id}` | Calls `updateProject()` [frontend/src/store/hooks.ts:62-71]() |
| `deleteProject(id)` | Deletes project | `DELETE /api/projects/{id}` | Calls `removeProject()` [frontend/src/store/hooks.ts:74-82]() |

**Sources**: [frontend/src/store/hooks.ts:29-90](), [frontend/src/pages/BookshelfPage.tsx:5-5]()

---

### useChapterSync Hook

The `useChapterSync` hook manages chapter CRUD operations and provides SSE-based streaming generation [frontend/src/store/hooks.ts:228-408]().

**Hook Implementation**
```typescript
const { currentProject, setChapters, addChapter, updateChapter, removeChapter } = useStore();
```

**SSE Streaming Generation Implementation**
The `generateChapterContentStream` method uses the native `fetch` API to handle Server-Sent Events (SSE) for real-time content generation [frontend/src/store/hooks.ts:284-399]().

| Message Type | Action |
|---|---|
| `start` | Initialize progress callback [frontend/src/store/hooks.ts:347-350]() |
| `content` | Accumulate content and trigger `onProgress` callback [frontend/src/store/hooks.ts:358-361]() |
| `done` | Trigger 100% progress and call `refreshChapters()` [frontend/src/store/hooks.ts:370-374]() |
| `error` | Throw error to interrupt generation [frontend/src/store/hooks.ts:366-368]() |

**Sources**: [frontend/src/store/hooks.ts:228-408](), [frontend/src/pages/Chapters.tsx:6-6]()

---

### useOutlineSync Hook

The `useOutlineSync` hook manages outline CRUD operations and AI generation [frontend/src/store/hooks.ts:148-223]().

| Method | Description | API Endpoint | State Updates |
|---|---|---|---|
| `refreshOutlines(projectId?)` | Fetches outlines for project | `GET /api/outlines/project/{id}` | Calls `setOutlines()` [frontend/src/store/hooks.ts:152-166]() |
| `generateOutlines(data)` | AI generates multiple outlines | `POST /api/outlines/generate` | Calls `addOutline()` for each item [frontend/src/store/hooks.ts:204-214]() |

**Sources**: [frontend/src/store/hooks.ts:148-223]()

---

### useCharacterSync Hook

The `useCharacterSync` hook manages character CRUD operations and AI generation [frontend/src/store/hooks.ts:95-143]().

| Method | Description | API Endpoint | State Updates |
|---|---|---|---|
| `refreshCharacters(projectId?)` | Fetches characters for project | `GET /api/characters/project/{id}` | Calls `setCharacters()` [frontend/src/store/hooks.ts:99-113]() |
| `generateCharacter(data)` | AI generates single character | `POST /api/characters/generate` | Calls `addCharacter()` [frontend/src/store/hooks.ts:127-136]() |

**Sources**: [frontend/src/store/hooks.ts:95-143]()

---

## Event Bus and Persistence

### Event Bus (`eventBus.ts`)
For scenarios where unidirectional state flow is insufficient (e.g., cross-component notifications without a shared parent), the system uses an `EventBus` class [frontend/src/store/eventBus.ts:13-83]().

- **PROJECT_NEEDS_REFRESH**: Signals that project list should be re-fetched [frontend/src/store/eventBus.ts:94-94]().
- **CHAPTER_UPDATED**: Notifies other components of chapter changes [frontend/src/store/eventBus.ts:112-112]().

### Local Storage Persistence
Certain UI states and preferences are persisted in `localStorage` rather than the global store:
- **Sidebar State**: Tracked via `SIDEBAR_COLLAPSED_STORAGE_KEY` [frontend/src/utils/sidebarState.ts:1-26]().
- **Chapter Word Count**: Cached using `WORD_COUNT_CACHE_KEY` in the Chapters page [frontend/src/pages/Chapters.tsx:21-47]().

---

## State Consumption in Components

Components consume state by calling the `useStore` hook, which returns the current state and triggers re-renders when state changes.

### Local vs Global State
The application uses a hybrid approach:
- **Global State**: Managed via Zustand for data shared across pages (e.g., `projects`, `chapters`) [frontend/src/pages/Chapters.tsx:50-50]().
- **Local State**: Managed via `useState` for UI-only concerns (e.g., modal visibility, form inputs) [frontend/src/pages/Chapters.tsx:53-59]().

**Sources**: [frontend/src/pages/Chapters.tsx:49-59]()

---

## State Update Flow Diagrams

### Standard CRUD Operation Flow
**Diagram: Delete Project Flow**
```mermaid
sequenceDiagram
    participant C as BookshelfPage.tsx
    participant H as useProjectSync
    participant A as projectApi (services/api.ts)
    participant B as Backend (FastAPI)
    participant S as Zustand Store
    
    C->>C: User clicks delete button
    C->>H: deleteProject(id)
    H->>A: projectApi.deleteProject(id)
    A->>B: DELETE /api/projects/{id}
    B-->>A: 200 OK
    A-->>H: Success response
    H->>S: removeProject(id)
    Note over S: Store filters projects array
    S-->>C: Zustand triggers re-render
```

**Sources**: [frontend/src/store/hooks.ts:74-82](), [frontend/src/pages/BookshelfPage.tsx:48-48]()

### Chapter Generation Sync Flow
**Diagram: Chapter Streaming Flow**
```mermaid
sequenceDiagram
    participant C as Chapters.tsx
    participant H as useChapterSync
    participant F as fetch (Native)
    participant B as Backend SSE (api/chapters.py)
    participant S as Zustand Store
    
    C->>H: generateChapterContentStream(id, onProgress)
    H->>F: POST /api/chapters/{id}/generate-stream
    F->>B: Start SSE
    loop Stream
        B-->>F: data: {"type": "content", "content": "..."}
        F->>H: Decode
        H->>C: onProgress(text)
    end
    B-->>F: data: {"type": "done"}
    F->>H: Complete
    H->>H: refreshChapters()
    H->>S: setChapters(data)
    S-->>C: Update UI
```

**Sources**: [frontend/src/store/hooks.ts:284-399](), [backend/app/api/chapters.py:63-63]()

---

## Code Entity Reference Map

| Code Entity | Purpose | Source File |
|---|---|---|
| `useStore` | Central Zustand hook | [frontend/src/store/index.ts]() |
| `useProjectSync` | Project data synchronization | [frontend/src/store/hooks.ts:29-90]() |
| `useChapterSync` | Chapter data synchronization and SSE | [frontend/src/store/hooks.ts:228-408]() |
| `useOutlineSync` | Outline data synchronization | [frontend/src/store/hooks.ts:148-223]() |
| `useCharacterSync` | Character data synchronization | [frontend/src/store/hooks.ts:95-143]() |
| `eventBus` | Singleton for cross-component events | [frontend/src/store/eventBus.ts:86-86]() |
| `ChapterCreate` | Pydantic model for chapter creation | [backend/app/schemas/chapter.py:20-31]() |
| `ChapterResponse` | Pydantic model for chapter API response | [backend/app/schemas/chapter.py:43-61]() |
| `ExpansionPlanUpdate` | Model for chapter planning updates | [backend/app/schemas/chapter.py:176-186]() |

**Sources**: [frontend/src/store/hooks.ts:1-408](), [backend/app/schemas/chapter.py:1-200](), [frontend/src/store/eventBus.ts:1-118]()

---

# Page: Wizard and Inspiration Interfaces

# Wizard and Inspiration Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/characters.py
- backend/app/api/wizard_stream.py
- frontend/src/components/AIProjectGenerator.tsx
- frontend/src/components/SSEProgressModal.tsx
- frontend/src/pages/Inspiration.tsx
- frontend/src/pages/ProjectWizardNew.tsx

</details>



This document describes the two frontend interfaces for creating new novel projects: **ProjectWizardNew** (traditional form-based wizard) and **Inspiration** (conversational AI-guided mode). Both interfaces collect project parameters and orchestrate multi-step AI generation through a shared `AIProjectGenerator` component.

---

## Overview

The system provides two distinct user experiences for project creation, both culminating in the same multi-phase generation pipeline (world-building → careers → characters → outline):

| Interface | Component | Route | User Experience | Caching Strategy |
|-----------|-----------|-------|----------------|------------------|
| **Wizard** | `ProjectWizardNew` | `/wizard` | Form-based parameter collection | Resume via URL parameter |
| **Inspiration** | `Inspiration` | `/inspiration` | Conversational step-by-step guidance | LocalStorage-based conversation cache |

Both interfaces delegate generation to `AIProjectGenerator`, which manages Server-Sent Events (SSE) streaming, progress tracking, and error recovery.

**Sources:** [frontend/src/pages/ProjectWizardNew.tsx:16-103](), [frontend/src/pages/Inspiration.tsx:51-104]()

---

## Wizard Flow Architecture

### Diagram: ProjectWizardNew Component Flow

```mermaid
graph TB
    subgraph "ProjectWizardNew [frontend/src/pages/ProjectWizardNew.tsx]"
        FormStep["Form Step<br/>(currentStep: 'form')"]
        FormComponent["Ant Design Form<br/>- title<br/>- description<br/>- theme<br/>- genre[]<br/>- narrative_perspective<br/>- target_words<br/>- character_count<br/>- outline_mode"]
        
        GeneratingStep["Generating Step<br/>(currentStep: 'generating')"]
        
        GenConfig["GenerationConfig<br/>[frontend/src/components/AIProjectGenerator.tsx]"]
        
        AIGen["AIProjectGenerator<br/>Component"]
    end
    
    subgraph "URL Parameters"
        URLCheck["searchParams.get('project_id')"]
        ResumeFlow["handleResumeGeneration()"]
    end
    
    subgraph "State Management"
        LocalState["Local State:<br/>- currentStep: 'form' | 'generating'<br/>- generationConfig<br/>- resumeProjectId"]
    end
    
    FormComponent -->|"form.onFinish"| FormValidation["Form Validation"]
    FormValidation -->|"handleAutoGenerate()"| GenConfig
    GenConfig --> GeneratingStep
    GeneratingStep --> AIGen
    
    URLCheck -->|"if project_id exists"| ResumeFlow
    ResumeFlow -->|"Fetch project data"| GenConfig
    
    AIGen -->|"onComplete(projectId)"| Complete["Navigate to<br/>/project/:projectId"]
    AIGen -->|"onBack()"| FormStep
    
    LocalState -.->|"stores"| FormStep
    LocalState -.->|"stores"| GeneratingStep
```

**Sources:** [frontend/src/pages/ProjectWizardNew.tsx:16-103](), [frontend/src/pages/ProjectWizardNew.tsx:105-319]()

### Form Configuration

The wizard renders an Ant Design `Form` with the following fields:

| Field | Name | Type | Validation | Default |
|-------|------|------|------------|---------|
| Title | `title` | `Input` | Required | - |
| Description | `description` | `TextArea` | Required, maxLength: 300 | - |
| Theme | `theme` | `TextArea` | Required, maxLength: 500 | - |
| Genre | `genre` | `Select` (tags mode) | Required | `['玄幻']` |
| Outline Mode | `outline_mode` | `Radio.Group` | Required | `'one-to-one'` |
| Character Count | `character_count` | `InputNumber` | Required, min: 3, max: 20 | `5` |
| Target Words | `target_words` | `InputNumber` | Required, min: 10000 | `100000` |

The outline mode field uses interactive `Card` components that highlight on selection [frontend/src/pages/ProjectWizardNew.tsx:192-248](). The two modes are:
- `'one-to-one'` - Traditional mode (one outline per chapter) [frontend/src/pages/ProjectWizardNew.tsx:206-215]().
- `'one-to-many'` - Refinement mode (one outline expands to multiple chapters) [frontend/src/pages/ProjectWizardNew.tsx:216-231]().

**Sources:** [frontend/src/pages/ProjectWizardNew.tsx:116-249]()

### Resume Functionality

The wizard supports resuming interrupted generation via URL parameters:

1. URL check: `searchParams.get('project_id')` [frontend/src/pages/ProjectWizardNew.tsx:38-44]().
2. Fetch project data: `fetch('/api/projects/${projectId}')` [frontend/src/pages/ProjectWizardNew.tsx:47-55]().
3. Reconstruct `GenerationConfig` from project metadata [frontend/src/pages/ProjectWizardNew.tsx:57-66]().
4. Pass `resumeProjectId` to `AIProjectGenerator` [frontend/src/pages/ProjectWizardNew.tsx:68-69]().

**Sources:** [frontend/src/pages/ProjectWizardNew.tsx:36-75]()

---

## Inspiration Flow Architecture

### Diagram: Inspiration Conversational State Machine

```mermaid
stateDiagram-v2
    [*] --> idea: Initial greeting
    
    idea --> title: handleSendMessage()<br/>inspirationApi.generateOptions('title')
    
    title --> description: handleSelectOption()<br/>or handleCustomInput()<br/>generateOptions('description')
    
    description --> theme: generateOptions('theme')
    
    theme --> genre: generateOptions('genre')
    
    genre --> perspective: handleConfirmGenres()<br/>(multi-select)
    
    perspective --> outline_mode: Fixed options
    
    outline_mode --> confirm: Show summary
    
    confirm --> generating: '✅ 确认创建'<br/>clearCache()<br/>setGenerationConfig()
    confirm --> idea: '🔄 重新开始'<br/>handleRestart()
    
    generating --> complete: AIProjectGenerator<br/>onComplete()
    
    complete --> [*]
    
    note right of idea
        Step type: 'idea' | 'title' | 
        'description' | 'theme' | 'genre' | 
        'perspective' | 'outline_mode' | 
        'confirm' | 'generating' | 'complete'
    end note
```

**Sources:** [frontend/src/pages/Inspiration.tsx:11-12](), [frontend/src/pages/Inspiration.tsx:254-665]()

### Conversational Message Flow

The Inspiration interface maintains a `messages` array with a structured message format:

```typescript
interface Message {
  type: 'ai' | 'user';
  content: string;
  options?: string[];
  isMultiSelect?: boolean;
  optionsDisabled?: boolean;
  canRefine?: boolean;
  step?: Step;
}
```

**Key functions:**

- **handleSendMessage()** [frontend/src/pages/Inspiration.tsx:254-314]() - Processes user text input, calls backend API for next step.
- **handleSelectOption()** [frontend/src/pages/Inspiration.tsx:316-483]() - Handles option selection, manages multi-select for genres.
- **handleRetry()** [frontend/src/pages/Inspiration.tsx:230-249]() - Re-triggers the last failed step using `lastFailedRequest`.
- **generateNextStep()** [frontend/src/pages/Inspiration.tsx:560-665]() - Orchestrates transition between conversation stages.

**Sources:** [frontend/src/pages/Inspiration.tsx:13-21](), [frontend/src/pages/Inspiration.tsx:254-665]()

---

## Caching and State Persistence

### Inspiration Conversation Cache

The Inspiration interface implements caching to preserve conversation progress across refreshes:

**Cache Data Structure:**

```typescript
interface CacheData {
  messages: Message[];
  currentStep: Step;
  wizardData: Partial<WizardData>;
  initialIdea: string;
  selectedOptions: string[];
  lastFailedRequest: { ... } | null;
  timestamp: number;
}
```

**Cache Management Functions:**

| Function | Purpose | Trigger |
|----------|---------|---------|
| `saveToCache()` [frontend/src/pages/Inspiration.tsx:117-144]() | Saves state to localStorage | Debounced on state change (500ms) |
| `restoreFromCache()` [frontend/src/pages/Inspiration.tsx:147-188]() | Restores cached state | Component mount |
| `clearCache()` [frontend/src/pages/Inspiration.tsx:107-114]() | Removes cache | Generation starts or manual restart |

**Cache Key and Expiry:**
- Key: `'inspiration_conversation_cache'` [frontend/src/pages/Inspiration.tsx:47]().
- Expiry: 24 hours (86400000ms) [frontend/src/pages/Inspiration.tsx:49]().

**Sources:** [frontend/src/pages/Inspiration.tsx:33-50](), [frontend/src/pages/Inspiration.tsx:107-210]()

---

## AIProjectGenerator Component

### Diagram: Generation Pipeline and State Management

```mermaid
graph TB
    subgraph "AIProjectGenerator Props"
        Config["GenerationConfig:<br/>- title, description, theme<br/>- genre, narrative_perspective<br/>- target_words, chapter_count<br/>- character_count, outline_mode"]
        StoragePrefix["storagePrefix:<br/>'wizard' | 'inspiration'"]
        ResumeID["resumeProjectId?: string"]
    end
    
    subgraph "Generation States"
        GenSteps["GenerationSteps:<br/>- worldBuilding: GenerationStep<br/>- careers: GenerationStep<br/>- characters: GenerationStep<br/>- outline: GenerationStep"]
        
        Progress["Progress State:<br/>- progress: 0-100<br/>- progressMessage: string<br/>- errorDetails: string"]
    end
    
    subgraph "Generation Flow"
        Init["useEffect on mount"]
        CheckResume{"resumeProjectId?"}
        
        NewFlow["handleAutoGenerate()"]
        ResumeFlow["handleResumeGenerate()"]
        
        World["wizardStreamApi<br/>.generateWorldBuildingStream()"]
        Careers["wizardStreamApi<br/>.generateCareersStream()"]
        Chars["wizardStreamApi<br/>.generateCharactersStream()"]
        Outline["wizardStreamApi<br/>.generateCompleteOutlineStream()"]
        
        Complete["onComplete(projectId)<br/>navigate to project"]
    end
    
    Config --> Init
    Init --> CheckResume
    CheckResume -->|"No"| NewFlow
    CheckResume -->|"Yes"| ResumeFlow
    
    NewFlow --> World
    ResumeFlow --> CheckStep{"Check wizard_step"}
    
    CheckStep -->|"0"| World
    CheckStep -->|"1"| Careers
    CheckStep -->|"2"| Chars
    CheckStep -->|"3"| Outline
    
    World -->|"Success"| Careers
    Careers -->|"Success"| Chars
    Chars -->|"Success"| Outline
    Outline -->|"Success"| Complete
```

**Sources:** [frontend/src/components/AIProjectGenerator.tsx:33-103](), [frontend/src/components/AIProjectGenerator.tsx:106-192]()

### Generation Step States

The component tracks four distinct phases, each updating the global `progress` state:
1. **World Building**: 0-20% progress [frontend/src/components/AIProjectGenerator.tsx:336](). Calls `world_building_generator` in the backend [backend/app/api/wizard_stream.py:42-180]().
2. **Careers**: 20-40% progress [frontend/src/components/AIProjectGenerator.tsx:361]().
3. **Characters**: 40-70% progress [frontend/src/components/AIProjectGenerator.tsx:386]().
4. **Outline**: 70-100% progress [frontend/src/components/AIProjectGenerator.tsx:418]().

**SSE Streaming Integration:**
Each phase uses `wizardStreamApi` to handle SSE events. Results are stored in the database at each step, updating the project's `wizard_step` (0-4) to allow for recovery [frontend/src/components/AIProjectGenerator.tsx:137-140]().

**Sources:** [frontend/src/components/AIProjectGenerator.tsx:31-38](), [frontend/src/components/AIProjectGenerator.tsx:323-437](), [backend/app/api/wizard_stream.py:42-180]()

---

## UI Components and Integration

### SSE Progress Modal

The `SSEProgressModal` provides a unified loading interface for long-running generation tasks:
- **Progress Bar**: Displays percentage and a gradient background [frontend/src/components/SSEProgressModal.tsx:72-92]().
- **Status Message**: Displays real-time updates from the SSE stream [frontend/src/components/SSEProgressModal.tsx:109-118]().
- **Cancel Button**: Optional button to stop the task [frontend/src/components/SSEProgressModal.tsx:131-145]().

**Sources:** [frontend/src/components/SSEProgressModal.tsx:5-149]()

### Code Entity Reference Table

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `ProjectWizardNew` | Component | Form-based creation | [frontend/src/pages/ProjectWizardNew.tsx:16]() |
| `Inspiration` | Component | Conversational creation | [frontend/src/pages/Inspiration.tsx:51]() |
| `AIProjectGenerator` | Component | Shared SSE pipeline | [frontend/src/components/AIProjectGenerator.tsx:48]() |
| `SSEProgressModal` | Component | Unified progress UI | [frontend/src/components/SSEProgressModal.tsx:20]() |
| `wizardStreamApi` | API Service | Multi-step SSE generation | [frontend/src/components/AIProjectGenerator.tsx:5]() |
| `WizardProgressTracker` | Backend Class | Standardizes SSE messages | [backend/app/api/wizard_stream.py:23]() |

**Sources:** [frontend/src/pages/ProjectWizardNew.tsx:16](), [frontend/src/pages/Inspiration.tsx:51](), [frontend/src/components/AIProjectGenerator.tsx:48](), [frontend/src/components/SSEProgressModal.tsx:20](), [backend/app/api/wizard_stream.py:23]()

---

# Page: Chapter Interface

# Chapter Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/schemas/chapter.py
- frontend/src/components/ChapterContentComparison.tsx
- frontend/src/components/ChapterReader.tsx
- frontend/src/components/ChapterRegenerationModal.tsx
- frontend/src/components/CharacterCareerCard.tsx
- frontend/src/components/PartialRegenerateModal.tsx
- frontend/src/components/PartialRegenerateToolbar.tsx
- frontend/src/pages/Chapters.tsx
- frontend/src/store/hooks.ts

</details>



## Purpose and Scope

The Chapter Interface is the primary page component for managing and creating novel chapters within a project. It provides comprehensive chapter management including listing, editing metadata and content, AI-powered content generation (both single and batch), chapter analysis integration, and expansion plan editing. The interface adapts to the project's outline mode (one-to-one or one-to-many) to display chapters in different organizational structures.

For information about the backend chapter APIs that this interface calls, see [Chapter APIs](). For details on the AI generation services, see [AI Service Architecture](). For expansion plan editing functionality, see [Expansion Plan Editor](). For chapter analysis features, see [Chapter Analysis System]().

**Sources**: [frontend/src/pages/Chapters.tsx:1-123](), [backend/app/api/chapters.py:1-62]()

---

## Component Architecture

### Component Structure

The `Chapters` component is located at [frontend/src/pages/Chapters.tsx:49-2469]() and serves as the main container for all chapter-related functionality. It integrates multiple child components and manages complex state for chapter operations.

**Component Hierarchy Diagram**

```mermaid
graph TB
    Chapters["Chapters Component<br/>(pages/Chapters.tsx)"]
    
    subgraph "State Management"
        ZustandStore["useStore Hook<br/>currentProject, chapters, outlines"]
        ChapterSync["useChapterSync Hook<br/>refreshChapters, updateChapter"]
        LocalState["Local State<br/>modals, forms, progress"]
    end
    
    subgraph "Display Components"
        List["Ant Design List<br/>Chapter Items"]
        Collapse["Ant Design Collapse<br/>Grouped by Outline"]
        Reader["ChapterReader<br/>Full Screen Reading"]
    end
    
    subgraph "Modal Components"
        MetadataModal["Modal: Edit Metadata<br/>title, status"]
        EditorModal["Modal: Edit Content<br/>TextArea + AI Generate"]
        BatchModal["Modal: Batch Generate<br/>Configuration Form"]
        RegenModal["ChapterRegenerationModal<br/>AI Rewrite"]
        PartialRegen["PartialRegenerateModal<br/>Selected Text Rewrite"]
    end
    
    subgraph "Analysis & Planning"
        Analysis["ChapterAnalysis<br/>Plot & Memory View"]
        PlanEditor["ExpansionPlanEditor<br/>Plan Details"]
        Comparison["ChapterContentComparison<br/>Diff Viewer"]
    end
    
    Chapters --> ZustandStore
    Chapters --> ChapterSync
    Chapters --> LocalState
    
    Chapters --> List
    Chapters --> Collapse
    Chapters --> Reader
    
    Chapters --> MetadataModal
    Chapters --> EditorModal
    Chapters --> BatchModal
    Chapters --> RegenModal
    Chapters --> PartialRegen
    
    Chapters --> Analysis
    Chapters --> PlanEditor
    Chapters --> Comparison
```

**Sources**: [frontend/src/pages/Chapters.tsx:4-16](), [frontend/src/pages/Chapters.tsx:49-115](), [frontend/src/store/hooks.ts:228-246]()

---

### Key State Variables

The component manages extensive state for different operations:

| State Category | Variables | Purpose | Lines |
|----------------|-----------|---------|-------|
| **Modal Visibility** | `isModalOpen`, `isEditorOpen`, `batchGenerateVisible`, `planEditorVisible`, `analysisVisible` | Control visibility of different modals | [frontend/src/pages/Chapters.tsx:53-69]() |
| **Generation State** | `isGenerating`, `isContinuing`, `batchGenerating` | Track AI generation operations | [frontend/src/pages/Chapters.tsx:55-104]() |
| **Selection State** | `selectedStyleId`, `selectedModel`, `batchSelectedModel` | User selections for AI generation | [frontend/src/pages/Chapters.tsx:62-67]() |
| **Progress Tracking** | `singleChapterProgress`, `batchProgress`, `analysisTasksMap` | Track generation and analysis progress | [frontend/src/pages/Chapters.tsx:98-115]() |
| **Partial Rewrite** | `selectedTextForRegenerate`, `selectionStartPosition`, `selectionEndPosition` | Metadata for selective text regeneration | [frontend/src/pages/Chapters.tsx:91-94]() |

**Sources**: [frontend/src/pages/Chapters.tsx:50-115]()

---

## AI Content Generation & Regeneration

### Partial Text Regeneration

A key feature of the interface is the ability to rewrite specific sections of a chapter. When a user selects text in the editor, the `handleTextSelection` function detects the range and displays a floating `PartialRegenerateToolbar` [frontend/src/pages/Chapters.tsx:128-176]().

**Partial Rewrite Flow**
```mermaid
sequenceDiagram
    participant User
    participant Toolbar as "PartialRegenerateToolbar"
    participant Modal as "PartialRegenerateModal"
    participant API_Client as "chapterApi.partialRegenerateStream"
    participant Backend as "FastAPI (chapters.py)"

    User->>User: Selects >10 chars in Editor
    Toolbar->>User: Appears at selection position
    User->>Toolbar: Click "AI重写"
    Modal->>User: Prompt for rewrite instructions & length mode
    User->>Modal: Submit instructions
    Modal->>API_Client: Invoke with start_position & end_position
    API_Client->>Backend: POST /api/chapters/{id}/partial-regenerate
    Backend-->>API_Client: SSE Stream (new content chunks)
    API_Client-->>Modal: onChunk callback updates state
    Modal->>User: Show Comparison & Accept Option
```

**Sources**: [frontend/src/pages/Chapters.tsx:128-176](), [frontend/src/components/PartialRegenerateModal.tsx:69-126](), [frontend/src/components/PartialRegenerateToolbar.tsx:16-84]()

---

### Chapter Analysis & Comparison

The system integrates a "Chapter Analysis" suite. After generation or manual editing, users can compare versions using `ChapterContentComparison` which uses `react-diff-viewer-continued` to visualize changes [frontend/src/components/ChapterContentComparison.tsx:19-33]().

**Key Functions**:
- **Version Application**: `handleApply` in the comparison modal updates the database via `PUT /api/chapters/${chapterId}` and immediately triggers a background analysis task via `POST /api/chapters/${chapterId}/analyze` [frontend/src/components/ChapterContentComparison.tsx:88-138]().
- **Analysis Polling**: The `Chapters` component maintains `analysisTasksMap` and uses `analysisPollingIntervalRef` to track the status of background plot extraction [frontend/src/pages/Chapters.tsx:71-74]().
- **Reader Integration**: `ChapterReader` provides a distraction-free mode with navigation fetched from the `/api/chapters/{id}/navigation` endpoint [frontend/src/components/ChapterReader.tsx:108-127]().

**Sources**: [frontend/src/components/ChapterContentComparison.tsx:88-138](), [frontend/src/pages/Chapters.tsx:71-74](), [frontend/src/components/ChapterReader.tsx:108-127]()

---

## Batch Generation

Batch generation allows creating multiple chapter contents sequentially. The interface manages this through a dedicated modal and a polling mechanism that tracks `BatchGenerationTask` status.

**Batch Generation Logic**
```mermaid
graph TD
    "BatchForm[BatchGenerateRequest]" --> "POST /api/chapters/project/{id}/batch-generate"
    "POST /api/chapters/project/{id}/batch-generate" --> "TaskID[batch_id]"
    "TaskID[batch_id]" --> "batchPollingIntervalRef[setInterval]"
    "batchPollingIntervalRef[setInterval]" --> "GET /api/chapters/batch-generate/{taskId}/status"
    "GET /api/chapters/batch-generate/{taskId}/status" --> "UpdateUI[Update batchProgress state]"
    "UpdateUI[Update batchProgress state]" --> "CheckStatus{status == 'completed' | 'failed'?}"
    "CheckStatus{status == 'completed' | 'failed'?}" -- "No" --> "batchPollingIntervalRef[setInterval]"
    "CheckStatus{status == 'completed' | 'failed'?}" -- "Yes" --> "StopPolling[clearInterval]"
```

**Sources**: [frontend/src/pages/Chapters.tsx:102-116](), [backend/app/api/chapters.py:126-167](), [backend/app/schemas/chapter.py:152-167]()

---

## Chapter Data Models

The interface interacts with the backend using Pydantic schemas for type safety and structure.

| Schema | Purpose | Key Fields |
|--------|---------|------------|
| `ChapterCreate` | Creating new chapters manually | `project_id`, `title`, `chapter_number`, `outline_id` |
| `ChapterUpdate` | Saving content or status | `title`, `content`, `summary`, `status` |
| `ChapterGenerateRequest` | AI generation parameters | `style_id`, `target_word_count`, `model`, `narrative_perspective` |
| `ExpansionPlanUpdate` | Saving chapter scene plans | `key_events`, `scenes` (List of `SceneData`), `emotional_tone` |
| `PartialRegenerateRequest` | Selective AI rewrite | `selected_text`, `start_position`, `end_position`, `user_instructions` |

**Sources**: [backend/app/schemas/chapter.py:20-42](), [backend/app/schemas/chapter.py:112-124](), [backend/app/schemas/chapter.py:176-195](), [backend/app/schemas/chapter.py:211-220]()

---

## Component Lifecycle Summary

**Component Flow Diagram**

```mermaid
graph TD
    Mount["Component Mount"]
    
    LoadData["Load Data:<br/>- useChapterSync.refreshChapters<br/>- fetchWritingStyles<br/>- fetchAvailableModels"]
    
    Display["Render Display:<br/>- Chapter List (AntD List)<br/>- Grouped by Outline (AntD Collapse)"]
    
    subgraph "Editor Interactions"
        TextSelect["handleTextSelection<br/>(Show Partial Toolbar)"]
        AIGen["generateChapterContentStream<br/>(SSE Streaming)"]
        ManualEdit["Manual TextArea Input<br/>(Auto-save Sync)"]
    end
    
    subgraph "Modals & Views"
        Reader["ChapterReader<br/>(Navigation: Prev/Next)"]
        Analysis["ChapterAnalysis<br/>(Memory/Plot Extraction)"]
        Regen["ChapterRegenerationModal<br/>(Full Rewrite)"]
    end
    
    Refresh["Refresh Store via useChapterSync"]
    
    Mount --> LoadData
    LoadData --> Display
    Display --> EditorInteractions
    Display --> ModalsViews
    EditorInteractions --> Refresh
    ModalsViews --> Refresh
    Refresh --> Display
```

**Sources**: [frontend/src/pages/Chapters.tsx:118-125](), [frontend/src/pages/Chapters.tsx:128-176](), [frontend/src/store/hooks.ts:228-246]()

---

# Page: Outline Interface

# Outline Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/outlines.py
- backend/app/schemas/outline.py
- frontend/src/pages/Outline.tsx

</details>



## Purpose and Scope

The Outline Interface (`Outline.tsx`) is the frontend page component responsible for managing story outlines within a project. It provides a UI for creating, editing, and deleting outlines, AI-powered generation and continuation of outlines, expansion of high-level outlines into detailed chapter plans, and intelligent character prediction with user confirmation workflows.

The interface supports two distinct operational modes:
1.  **One-to-One (1→1)**: Each outline entry directly corresponds to a single chapter.
2.  **One-to-Many (1→N)**: A high-level outline (volume/arc) is expanded into multiple detailed chapter plans.

**Sources**: [frontend/src/pages/Outline.tsx:1-25](), [backend/app/api/outlines.py:65-89]()

---

## Component Architecture

### Component Structure

The `Outline` component is a complex page that manages multiple workflows through state and modal dialogs. The component structure follows this hierarchy:

```mermaid
graph TB
    Outline["Outline Component<br/>(Outline.tsx)"]
    
    subgraph "State Management"
        Store["useStore()<br/>- currentProject<br/>- outlines<br/>- setCurrentProject"]
        Hooks["useOutlineSync()<br/>- refreshOutlines()<br/>- updateOutline()<br/>- deleteOutline()"]
        LocalState["Local State<br/>- isGenerating<br/>- isExpanding<br/>- sseProgress<br/>- outlineContentExpandStatus<br/>- cachedBatchExpansionResponse"]
    end
    
    subgraph "Forms"
        EditForm["editForm<br/>Form.useForm()"]
        GenerateForm["generateForm<br/>Form.useForm()"]
        ExpansionForm["expansionForm<br/>Form.useForm()"]
        BatchExpansionForm["batchExpansionForm<br/>Form.useForm()"]
        ManualCreateForm["manualCreateForm<br/>Form.useForm()"]
    end
    
    subgraph "Modals"
        SSEModal["SSEProgressModal<br/>SSE progress display"]
        CharacterModal["Character Confirmation<br/>renderCharacterConfirmModal()"]
        ExpansionPreview["Expansion Preview<br/>showExpansionPreview()"]
        BatchPreview["Batch Preview<br/>batchPreviewVisible"]
        EditModal["Edit Modal<br/>modalApi.confirm()"]
    end
    
    Outline --> Store
    Outline --> Hooks
    Outline --> LocalState
    Outline --> Forms
    Outline --> Modals
```

**Sources**: [frontend/src/pages/Outline.tsx:108-129](), [frontend/src/pages/Outline.tsx:144-150]()

---

### Data Models and Parsing

The frontend interacts with structured JSON data stored in the `structure` field of the `Outline` model.

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Outline Schema** | `OutlineResponse` | The Pydantic model returned by the backend. |
| **Structure Data** | `OutlineStructureData` | Interface for parsing the JSON `structure` field. |
| **Character Entry** | `CharacterEntry` | Unified format for characters/organizations within an outline. |
| **Chapter Plan** | `ChapterPlanItem` | Schema for AI-generated chapter plans during expansion. |

The component uses `parseOutlineStructure` to safely decode the backend's JSON strings and `parseCharacterEntries` to handle legacy string arrays versus new object-based character definitions.

**Sources**: [frontend/src/pages/Outline.tsx:28-93](), [backend/app/schemas/outline.py:30-43](), [backend/app/schemas/outline.py:81-93]()

---

## Outline Generation Workflow

### Generation Flow with Character Confirmation

The outline generation process includes a character prediction and confirmation mechanism when using "Continue" (续写) mode:

```mermaid
sequenceDiagram
    participant User
    participant UI["Outline.tsx"]
    participant SSE["SSEPostClient"]
    participant API["/api/outlines/generate-stream"]
    participant CharModal["Character Confirmation Modal"]
    
    User->>UI: Submit GenerateForm
    UI->>SSE: connect(apiUrl, requestData)
    SSE->>API: POST OutlineGenerateRequest
    
    alt Character Confirmation Required
        API-->>SSE: event: character_confirmation_required
        SSE->>UI: onCharacterConfirmation(data)
        UI->>CharModal: setCharacterConfirmVisible(true)
        User->>CharModal: Select characters & confirm
        CharModal->>UI: handleConfirmCharacters()
        UI->>SSE: Reconnect with confirmed_characters
        SSE->>API: POST with character data
    end
    
    loop Progress
        API-->>SSE: event: progress
        SSE->>UI: setSSEProgress(n)
    end
    
    API-->>SSE: event: result (Outlines)
    SSE->>UI: refreshOutlines()
```

**Sources**: [frontend/src/pages/Outline.tsx:13-26](), [backend/app/schemas/outline.py:45-66]()

---

## Outline Expansion System

### One-to-Many Expansion

Expansion converts a high-level volume/arc into multiple detailed chapter plans. The backend `PlotExpansionService` performs the heavy lifting, while the frontend provides a two-step confirmation UI.

1.  **Expansion Request**: User specifies `target_chapter_count` and `expansion_strategy` (balanced, climax, or detail).
2.  **Preview**: The system displays generated `ChapterPlanItem` objects in a tabbed interface.
3.  **Confirmation**: User clicks "确认并创建章节", triggering `createChaptersFromPlans` which persists the chapters to the database.

```mermaid
graph LR
    subgraph "Frontend UI"
        Btn["BranchesOutlined Button"]
        Form["ExpansionForm"]
        Preview["showExpansionPreview()"]
    end
    
    subgraph "Backend Services"
        ExpSrv["PlotExpansionService"]
        OutAPI["/api/outlines/{id}/expand-stream"]
        PlanAPI["/api/outlines/create-chapters-from-plans"]
    end
    
    Btn --> Form
    Form --> OutAPI
    OutAPI --> ExpSrv
    ExpSrv --"Stream Plans"--> Preview
    Preview --"User Confirm"--> PlanAPI
```

**Sources**: [backend/app/schemas/outline.py:95-115](), [backend/app/api/outlines.py:33]()

---

## UI Components and Features

### Content Management
*   **Expandable Cards**: The UI uses `outlineContentExpandStatus` to toggle the visibility of full outline summaries, preventing long lists from becoming unreadable.
*   **Scene Breakdown**: If an outline contains structured scene data, it is rendered in a collapsible section showing locations and participating characters.
*   **Search and Pagination**: Supports keyword filtering via `outlineSearchKeyword` and server-side pagination through `outlinePage` and `outlinePageSize`.

**Sources**: [frontend/src/pages/Outline.tsx:125-142](), [backend/app/api/outlines.py:106-159]()

### Batch Operations
The "Batch Expansion" feature allows users to process multiple outlines at once.
*   **Request**: `BatchOutlineExpansionRequest` includes `outline_ids` and `chapters_per_outline`.
*   **Response**: `BatchOutlineExpansionResponse` provides results for all successful expansions and a list of `skipped_outlines` (e.g., those already expanded).

**Sources**: [backend/app/schemas/outline.py:116-135]()

---

## Technical Implementation Details

### Backend Data Enrichment
The backend `get_outlines` endpoint (in `outlines.py`) performs "on-the-fly" enrichment of outline objects. It parses the JSON `structure` field and populates the `title` and `content` fields dynamically if they are missing or outdated in the primary columns. It also performs a batch query to determine `has_chapters` status to avoid N+1 query problems on the frontend.

**Sources**: [backend/app/api/outlines.py:120-159]()

### Manual Creation Logic
When manually creating an outline via `manualCreateForm`, the system automatically calculates the next `order_index`. If the project is in `one-to-one` mode, the backend `create_outline` function automatically generates a corresponding `Chapter` record with status `pending`.

**Sources**: [backend/app/api/outlines.py:75-89]()

---

# Page: Expansion Plan Editor

# Expansion Plan Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/outlines.py
- backend/app/schemas/outline.py
- frontend/src/components/ExpansionPlanEditor.tsx
- frontend/src/pages/Outline.tsx

</details>



## Purpose and Scope

The Expansion Plan Editor is a specialized frontend component used to manage detailed chapter plans before they are committed as full chapters. It allows authors to refine AI-generated plot structures, ensuring that key events, character involvement, and narrative goals align with the project's creative direction. This document details the `ExpansionPlanEditor` component, its data models, and its integration with the chapter generation workflow.

For the high-level workflow, see Outline Expansion System. For the data structures, see Data Model.

**Sources:** [frontend/src/components/ExpansionPlanEditor.tsx:9-25](), [backend/app/schemas/outline.py:81-93]()

## Component Architecture

The `ExpansionPlanEditor` is a React functional component utilizing Ant Design's `Modal` and `Form` systems. It acts as a bridge between raw AI suggestions and the final chapter configuration stored in the database.

### Component Structure and Data Flow

```mermaid
graph TD
    subgraph "ExpansionPlanEditor (React Component)"
        FormInstance["Form.useForm()"]
        LocalState["Local State:<br/>keyEvents (string[])<br/>characters (string[])<br/>availableCharacters (Character[])"]
        
        subgraph "UI Sections"
            Overview["Section: Overview<br/>Summary (TextArea)"]
            DetailDivider["Divider: 详细规划"]
            Details["Section: Detailed Planning<br/>Key Events (Tag Input)<br/>Character Focus (Select)<br/>Emotional Tone (Input)<br/>Conflict Type (Input)<br/>Est. Words (InputNumber)<br/>Narrative Goal (TextArea)"]
        end
        
        Validation["Validation Logic:<br/>validateFields()<br/>Check empty tags"]
    end

    subgraph "External Integration"
        API_Char["characterApi.getCharacters()"]
        Parent_Save["onSave(updatedPlan)"]
        Store["Project Store (projectId)"]
    end

    Store -->|projectId| API_Char
    API_Char -->|Character List| LocalState
    LocalState -->|Options| Details
    FormInstance -->|Initial Values| Overview
    FormInstance -->|Initial Values| Details
    
    UserInteraction["User Input"] --> Overview
    UserInteraction --> Details
    
    Details --> Validation
    Validation -->|Success| Parent_Save
```

**Sources:** [frontend/src/components/ExpansionPlanEditor.tsx:26-36](), [frontend/src/components/ExpansionPlanEditor.tsx:179-202](), [frontend/src/components/ExpansionPlanEditor.tsx:205-346]()

### Props Interface

| Prop | Type | Description |
|------|------|-------------|
| `visible` | `boolean` | Controls modal visibility. |
| `planData` | `ExpansionPlanData \| null` | The AI-generated plan data to be edited. |
| `chapterSummary` | `string \| null` | The high-level summary for the chapter. |
| `projectId` | `string` | Used to fetch valid characters for selection. |
| `onSave` | `(data) => Promise<void>` | Callback to persist the edited plan. |
| `onCancel` | `() => void` | Callback to close the editor without saving. |

**Sources:** [frontend/src/components/ExpansionPlanEditor.tsx:9-25]()

## Data Model

The editor operates on data structures defined in the `outline.py` schema, specifically mapping to the `ChapterPlanItem` which encapsulates the "blueprint" for a chapter.

### Schema Definition

| Field | Code Entity | Type | Description |
|-------|-------------|------|-------------|
| Summary | `summary` | `Optional[str]` | High-level plot summary. |
| Key Events | `key_events` | `List[str]` | Specific plot points to cover. |
| Characters | `character_focus` | `List[str]` | Characters featured in this chapter. |
| Tone | `emotional_tone` | `str` | Predominant mood (e.g., "Tense"). |
| Conflict | `conflict_type` | `str` | Primary driver (e.g., "Internal"). |
| Words | `estimated_words` | `int` | Target length (min 1000). |
| Goal | `narrative_goal` | `str` | Purpose of the chapter in the story. |

**Sources:** [backend/app/schemas/outline.py:81-93](), [frontend/src/components/ExpansionPlanEditor.tsx:134-143]()

## Key Implementation Details

### Character Integration
The component fetches the project's character list via `characterApi.getCharacters` to ensure that the `character_focus` field uses established names rather than hallucinated ones.

```mermaid
sequenceDiagram
    participant Editor as ExpansionPlanEditor
    participant API as characterApi (frontend)
    participant Backend as OutlinesRouter (backend)
    
    Editor->>API: getCharacters(projectId)
    API->>Backend: GET /api/characters/project/{id}
    Backend-->>API: List[Character]
    API-->>Editor: setAvailableCharacters(chars)
    Note over Editor: Filter options to exclude<br/>already selected tags
```

**Sources:** [frontend/src/components/ExpansionPlanEditor.tsx:39-70](), [backend/app/api/outlines.py:50-56]()

### Tag-Based Input Management
For `key_events` and `character_focus`, the editor uses a tag system.
- **Key Events:** Managed via `handleAddKeyEvent` which pushes strings to a local state array. [frontend/src/components/ExpansionPlanEditor.tsx:102-107]()
- **Character Focus:** Managed via an Ant Design `Select` component that filters out characters already present in the `characters` state array. [frontend/src/components/ExpansionPlanEditor.tsx:260-267]()

### Validation Logic
Before calling `onSave`, the component performs manual validation beyond standard form rules:
1. **Key Events:** Must have at least one entry. [frontend/src/components/ExpansionPlanEditor.tsx:121-125]()
2. **Characters:** Must have at least one entry. [frontend/src/components/ExpansionPlanEditor.tsx:128-132]()
3. **Form Fields:** Must pass Pydantic-aligned constraints (e.g., `estimated_words` minimum). [backend/app/schemas/outline.py:91-91]()

## Integration with Chapter Workflow

The editor is a critical step in the "One-to-Many" expansion flow, specifically used when refining `ChapterPlanItem` objects generated during outline expansion.

1. **Generation:** The backend `PlotExpansionService` generates `ChapterPlanItem` objects. [backend/app/api/outlines.py:33-33]()
2. **Review:** The frontend displays these plans in the `Outline` page after an expansion request. [frontend/src/pages/Outline.tsx:113-118]()
3. **Editing:** Clicking "Edit" on a plan card opens the `ExpansionPlanEditor`.
4. **Persistence:** The `onSave` function updates the local state which is eventually sent to the backend via `CreateChaptersFromPlansRequest`. [backend/app/schemas/outline.py:137-140]()

### Data Persistence Mapping

| Frontend State | Backend Schema | Storage Purpose |
|----------------|---------------|----------------|
| `values.summary` | `ChapterPlanItem.plot_summary` | Plot context for AI writing |
| `updatedPlan` | `ChapterPlanItem` | Structured plan for SSE generation |

**Sources:** [frontend/src/components/ExpansionPlanEditor.tsx:134-145](), [backend/app/schemas/outline.py:81-93]()

## User Interface Layout

The modal is divided into two logical sections:

1.  **Overview Section:** Contains the `summary` field, providing the broad context for the chapter. [frontend/src/components/ExpansionPlanEditor.tsx:189-200]()
2.  **Detailed Planning Section:** Separated by a `<Divider>`, containing granular controls for events, characters, and stylistic parameters. [frontend/src/components/ExpansionPlanEditor.tsx:202-344]()

The footer contains a primary "Save" button that triggers `handleSubmit`, which manages the `loading` state during the asynchronous `onSave` operation. [frontend/src/components/ExpansionPlanEditor.tsx:115-153]()

---

# Page: Settings Interface

# Settings Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/settings.py
- backend/app/models/settings.py
- backend/app/schemas/settings.py
- frontend/src/pages/Settings.tsx
- frontend/src/pages/SystemSettings.tsx

</details>



## Purpose and Scope

The Settings Interface provides the frontend UI layer for managing user-specific AI configuration, including API keys, provider selection, model parameters, and reusable configuration presets. This page documents the `SettingsPage` component, the backend `settings` router, and the data flow between them. It also covers the system-level SMTP configuration accessible only to administrators.

For architectural details on how these settings are consumed, see AI Service Architecture. For provider-specific setup, see AI Provider Configuration.

---

## Settings Data Model

The system manages active settings, reusable presets, and system-level SMTP configurations.

### Core Settings and Presets
The `Settings` model stores the user's current active AI configuration. If a user has no saved settings, the system defaults to values defined in the `.env` file via `read_env_defaults` [backend/app/api/settings.py:44-53]().

[backend/app/schemas/settings.py:7-23]()
```python
class SettingsBase(BaseModel):
    api_provider: Optional[str] = Field(default="openai")
    api_key: Optional[str] = Field(default=None)
    api_base_url: Optional[str] = Field(default=None)
    llm_model: Optional[str] = Field(default="gpt-4")
    temperature: Optional[float] = Field(default=0.7)
    max_tokens: Optional[int] = Field(default=2000)
    system_prompt: Optional[str] = Field(default=None)
    cover_enabled: Optional[bool] = Field(default=False)
```

### API Key Presets
Presets allow users to save multiple configurations and switch between them. Activating a preset copies its `APIKeyPresetConfig` into the main `Settings` record. Presets are stored within the `preferences` JSON field of the `Settings` model [backend/app/models/settings.py:44]().

### System SMTP Settings
Administrators can configure global mail settings for user registration and verification. These settings are also stored in the `Settings` table but are only manageable by users with admin privileges [backend/app/models/settings.py:29-42]().

**Sources:** [backend/app/schemas/settings.py:7-151](), [backend/app/api/settings.py:44-53](), [backend/app/models/settings.py:8-53]()

---

## Component Architecture

The interface is split into two primary pages: `SettingsPage` for general users and `SystemSettingsPage` for administrators.

### Settings UI Logic Flow
The `SettingsPage` component manages complex state including model discovery and connection testing.

```mermaid
graph TD
    subgraph "SettingsPage [frontend/src/pages/Settings.tsx]"
        Init["useEffect: loadSettings()"]
        TabState["activeTab: 'current' | 'presets'"]
        FormState["AntD Form Instance"]
        TestState["testingApi / testResult"]
    end

    subgraph "API Client [frontend/src/services/api.ts]"
        GetS["settingsApi.getSettings()"]
        GetP["settingsApi.getPresets()"]
        TestConn["settingsApi.testApiConnection()"]
    end

    subgraph "Backend Router [backend/app/api/settings.py]"
        S_Route["GET /settings"]
        P_Route["GET /settings/presets"]
        T_Route["POST /settings/test-connection"]
    end

    Init --> GetS
    TabState -- "onTabChange" --> GetP
    TestState -- "onTestClick" --> TestConn

    GetS --> S_Route
    GetP --> P_Route
    TestConn --> T_Route
```

**Sources:** [frontend/src/pages/Settings.tsx:13-62](), [backend/app/api/settings.py:34-147]()

---

## Implementation Details

### Settings Loading and Defaults
When a user accesses the settings, the backend first checks for a record in the `Settings` table. If missing, it performs an "auto-sync" from environment variables [backend/app/api/settings.py:168-179]().

In the frontend, `loadSettings` [frontend/src/pages/Settings.tsx:88-130]() populates the form. It identifies "default" settings (those not yet modified by the user) by checking if the ID is `'0'` [frontend/src/pages/Settings.tsx:103-109]().

### Model Discovery
The interface dynamically fetches available models when a provider or API key is changed. This is handled via `settingsApi.getAvailableModels()` which proxies the request through the backend to the LLM provider's metadata endpoints [frontend/src/pages/Settings.tsx:23-26]().

### MCP Plugin Integration
Saving settings triggers a check for Model Context Protocol (MCP) consistency. If the AI provider or model changes, the frontend clears the `mcp_verified_config` cache [frontend/src/pages/Settings.tsx:135-150]() and triggers a global event via `eventBus.emit(EventNames.MCP_CONFIG_CHANGED)` [frontend/src/pages/Settings.tsx:180-185]().

**Sources:** [frontend/src/pages/Settings.tsx:88-185](), [backend/app/api/settings.py:150-199]()

---

## Connection Testing and Validation

The system provides robust testing for both LLM connections and Cover Image APIs.

### LLM Connectivity Test
The frontend calls `settingsApi.testApiConnection` [frontend/src/pages/Settings.tsx:27-36](). The backend implementation uses `_build_ai_service_from_config` to create a transient `AIService` instance and calls its `test_connection` method [backend/app/api/settings.py:81-100]().

### Cover API Test
The `test_cover_settings` endpoint validates image generation providers (like OpenAI DALL-E or Stability) [backend/app/api/settings.py:37-41]().

```mermaid
sequenceDiagram
    participant UI as "SettingsPage [frontend/src/pages/Settings.tsx]"
    participant API as "settingsApi [frontend/src/services/api.ts]"
    participant BE as "settings.py [backend/app/api/settings.py]"
    participant AI as "AIService [backend/app/services/ai_service.py]"

    UI->>API: testApiConnection(config)
    API->>BE: POST /settings/test-connection
    BE->>BE: _build_ai_service_from_config()
    BE->>AI: test_connection()
    AI-->>BE: TestResult (success, latency, preview)
    BE-->>API: JSON Response
    API-->>UI: setTestResult(data)
    UI->>UI: setShowTestResult(true)
```

**Sources:** [frontend/src/pages/Settings.tsx:27-44](), [backend/app/api/settings.py:81-100]()

---

## Administrative System Settings

The `SystemSettingsPage` is restricted to users where `is_admin` is true [frontend/src/pages/SystemSettings.tsx:118-124]().

### SMTP Configuration
This interface manages the `SystemSMTPSettings` which are stored on the administrator's settings record via `get_or_create_admin_settings` [backend/app/api/settings.py:117-147]().

Key features include:
- **Provider Presets**: Quick configuration for common providers like QQ Mail [frontend/src/pages/SystemSettings.tsx:10-16]().
- **Live Testing**: The `handleTest` function allows sending a test email via `settingsApi.testSystemSMTPSettings` to verify SMTP credentials [frontend/src/pages/SystemSettings.tsx:87-108]().
- **Auth Toggles**: Enable/disable email-based registration and set verification code TTL [backend/app/schemas/settings.py:59-62]().

**Sources:** [frontend/src/pages/SystemSettings.tsx:18-157](), [backend/app/api/settings.py:110-147](), [backend/app/schemas/settings.py:46-85]()

---

## API Preset Workflow

The preset system enables rapid switching between different AI models or providers (e.g., switching from "Creative GPT-4" to "Fast Claude-3-Haiku").

### Activation Logic
When a preset is activated, the backend updates the user's primary `Settings` record with the preset's `config` values. This logic is handled in the `POST /settings/presets/{preset_id}/activate` endpoint.

### Chapter Analysis Preset
A specific preset can be designated for chapter analysis tasks [backend/app/schemas/settings.py:147-151](). This allows the system to use a more powerful (and perhaps more expensive) model for plot analysis while using a faster model for standard writing [frontend/src/pages/Settings.tsx:51-52]().

**Sources:** [frontend/src/pages/Settings.tsx:46-63](), [backend/app/schemas/settings.py:89-151](), [backend/app/api/settings.py:64-79]()

---

# Page: Backend Guide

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

# Page: API Structure

# API Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/__init__.py
- backend/app/api/__init__.py
- backend/app/api/common.py
- backend/app/main.py

</details>



## Purpose and Scope

This document describes the organization and architectural patterns of the FastAPI backend API layer, including route organization, middleware stack, dependency injection, error handling, and response patterns. The backend is designed to handle standard RESTful JSON requests, static asset serving, and long-running AI generation tasks via Server-Sent Events (SSE).

---

## Router Organization

The backend API is organized into modular routers, each responsible for a specific domain of functionality. All API route modules are located in `backend/app/api/`.

### API Module Structure

The following diagram maps the logical API domains to their corresponding code entities and registration points within the main FastAPI application.

```mermaid
graph TB
    subgraph "Code Entity Space (backend/app/api/)"
        WizardStream["wizard_stream.py<br/>Router: /api/wizard-stream"]
        Projects["projects.py<br/>Router: /api/projects"]
        Chapters["chapters.py<br/>Router: /api/chapters"]
        Outlines["outlines.py<br/>Router: /api/outlines"]
        Characters["characters.py<br/>Router: /api/characters"]
        Settings["settings.py<br/>Router: /api/settings"]
        Auth["auth.py<br/>Router: /api/auth"]
        McpPlugins["mcp_plugins.py<br/>Router: /api/mcp-plugins"]
        Tasks["tasks.py<br/>Router: /api/tasks"]
    end
    
    MainApp["backend/app/main.py<br/>FastAPI(app)"]
    
    MainApp -- "app.include_router(auth.router, ...)" --> Auth
    MainApp -- "app.include_router(projects.router, ...)" --> Projects
    MainApp -- "app.include_router(chapters.router, ...)" --> Chapters
    MainApp -- "app.include_router(wizard_stream.router, ...)" --> WizardStream
    MainApp -- "app.include_router(mcp_plugins.router, ...)" --> McpPlugins
    MainApp -- "app.include_router(tasks.router, ...)" --> Tasks
    
    style MainApp stroke-width:2px
```

**Sources:** [backend/app/main.py:153-176]()

### Router Declaration Pattern

Each API module follows a consistent pattern for declaring routers using FastAPI's `APIRouter`. Routers are included in `backend/app/main.py` typically using the `/api` prefix.

| Module | Prefix (at include) | Primary Purpose |
|--------|--------|-----------------|
| `auth.py` | `/api` | Authentication and OAuth (LinuxDO) [backend/app/main.py:153]() |
| `projects.py` | `/api` | Project CRUD and metadata management [backend/app/main.py:158]() |
| `wizard_stream.py` | `/api` | SSE-based AI project creation wizard [backend/app/main.py:160]() |
| `chapters.py` | `/api` | Chapter generation, batching, and analysis [backend/app/main.py:165]() |
| `outlines.py` | `/api` | Outline CRUD and expansion logic [backend/app/main.py:162]() |
| `characters.py` | `/api` | Character, organization, and relationship management [backend/app/main.py:163-167]() |
| `mcp_plugins.py` | `/api` | Model Context Protocol (MCP) tool management [backend/app/main.py:171]() |
| `tasks.py` | `/api` | Background task monitoring and management [backend/app/main.py:176]() |

---

## Middleware Stack

The application uses a stack of middlewares to handle cross-cutting concerns before requests reach the route handlers.

| Middleware | Implementation | Purpose |
|------------|----------------|---------|
| `RequestIDMiddleware` | [backend/app/middleware/__init__.py]() | Injects a unique UUID into every request for tracing. [backend/app/main.py:95]() |
| `AuthMiddleware` | [backend/app/middleware/auth_middleware.py]() | Validates sessions/tokens and populates `request.state.user_id`. [backend/app/main.py:96]() |
| `CORSMiddleware` | `fastapi.middleware.cors` | Handles Cross-Origin Resource Sharing. Uses `*` in debug mode or `config_settings.cors_origins` in production. [backend/app/main.py:98-113]() |

---

## Dependency Injection System

The API layer uses FastAPI's `Depends` system to inject shared resources like database sessions and AI services.

### Dependency Flow Architecture

The following diagram shows how high-level route handlers interact with lower-level services through the dependency injection system.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Req["Incoming Request"]
        Logic["Business Logic"]
    end

    subgraph "Code Entity Space"
        Handler["Route Handler<br/>(e.g., generate_world_building_stream)"]
        GetDB["get_db()<br/>(Dependency Provider)"]
        VerifyAccess["verify_project_access_from_request()"]
        GetUserID["get_user_id()"]
        
        Handler -- "Depends(get_db)" --> GetDB
        Logic -- "Calls" --> VerifyAccess
        VerifyAccess -- "Uses" --> GetUserID
        VerifyAccess -- "Uses" --> GetDB
    end

    Req --> Handler
    Handler --> Logic
```

**Sources:** [backend/app/api/common.py:75-100]()

### Core Dependencies and Utilities

*   **`get_db`**: Yields an `AsyncSession` for the current user. It manages per-user SQLite connection pools. [backend/app/main.py:11-11]().
*   **`get_user_id`**: Extracts the `user_id` from `request.state`. [backend/app/api/common.py:60-72]().
*   **`verify_project_access_from_request`**: A common utility that checks if the `user_id` in the request state has permission to access the requested `project_id` in the database. [backend/app/api/common.py:75-100]().

---

## Response Patterns

### Standard JSON Responses
Used for CRUD operations. These return Pydantic models serialized to JSON. [backend/app/main.py:75-81]()

### Server-Sent Events (SSE)
Used for real-time AI generation. The backend streams progress, content chunks, and final results using `text/event-stream`.
**Sources:** [backend/app/main.py:132-141]()

### Static File Serving
The application serves the React frontend (SPA) and generated assets (like covers) using `StaticFiles`.
*   `/assets`: Static frontend assets. [backend/app/main.py:183]()
*   `/generated-assets/covers`: AI-generated project covers stored in `storage/generated_covers`. [backend/app/main.py:184]()
*   `/{full_path:path}`: A catch-all route that serves `index.html` for non-API paths to support client-side routing. [backend/app/main.py:186-211]()

---

## Exception Handling

The application defines global exception handlers in `backend/app/main.py` to ensure consistent error responses.

### Validation Errors
`RequestValidationError` is caught to return a `422 Unprocessable Entity` status with a detailed JSON error list. [backend/app/main.py:71-81]()

### Global Exception Handler
All unhandled exceptions are caught. In debug mode, it returns the specific error message; in production, it returns a generic "Please try again later" message. [backend/app/main.py:83-93]()

---

## Application Lifespan

The `lifespan` async context manager handles application startup and shutdown tasks:

1.  **Startup**: 
    *   Registers MCP status synchronization. [backend/app/main.py:31]()
    *   Ensures the `background_tasks` table exists in the system database. [backend/app/main.py:33-43]()
2.  **Shutdown**:
    *   Cleans up the MCP client. [backend/app/main.py:52]()
    *   Cleans up the AI Service HTTP client pool. [backend/app/main.py:55-56]()
    *   Closes all active database connections. [backend/app/main.py:59]()

**Sources:** [backend/app/main.py:27-62]()

---

# Page: Database Session Management

# Database Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/postgres/env.py
- backend/alembic/sqlite/env.py
- backend/app/database.py
- backend/app/models/__init__.py

</details>



## Purpose and Scope

This document details the database session management system in MuMuAINovel's backend, specifically covering how database connections and sessions are created, managed, and monitored throughout request lifecycles. The system uses a shared connection pool architecture with application-level data isolation to support multiple concurrent users efficiently.

For information about the overall database architecture and multi-user data isolation strategy, see [3.4 Database Architecture](). For authentication and user context setup, see [7.3 User Authentication and Authorization]().

**Sources:** [backend/app/database.py:1-43](), [backend/app/database.py:146-156]()

---

## Core Architecture

### Shared Engine Model

MuMuAINovel uses a **single shared PostgreSQL engine** for all users rather than per-user database instances. This design provides several benefits:

- **Connection Pool Efficiency**: One large pool serves all users, maximizing connection reuse. [backend/app/database.py:57-60]()
- **Resource Optimization**: Configurable core connections and overflow connections support high concurrency. [backend/app/database.py:108-119]()
- **Simplified Management**: No need to create/destroy engines per user. [backend/app/database.py:46-56]()
- **Cost Effective**: Single database instance reduces infrastructure costs.

Data isolation is enforced at the **application layer** through automatic `user_id` filtering on all queries, not at the database level. [backend/app/database.py:49-49]()

**Sources:** [backend/app/database.py:46-143](), [backend/app/config.py:46-62]()

---

## Session Dependency Function

### The `get_db` Dependency

The `get_db` function is the primary FastAPI dependency for obtaining database sessions. It integrates with the request lifecycle and user authentication system. [backend/app/database.py:146-151]()

**Key Responsibilities:**
1. Extract `user_id` from `request.state` (set by `AuthMiddleware`). [backend/app/database.py:151-151]()
2. Obtain shared engine via `get_engine(user_id)`. [backend/app/database.py:156-156]()
3. Create session-scoped `AsyncSession` instance using `async_sessionmaker`. [backend/app/database.py:158-164]()
4. Track session statistics for monitoring. [backend/app/database.py:167-169]()
5. Handle cleanup and transaction rollbacks in `finally` block. [backend/app/database.py:197-225]()

**Sources:** [backend/app/database.py:146-226]()

### Request Integration Flow

```mermaid
sequenceDiagram
    participant Client
    participant AuthMiddleware
    participant Router as "FastAPI Router"
    participant GetDB as "get_db(request)"
    participant Engine as "shared_postgres Engine"
    participant Session as "AsyncSession"
    participant Handler as "Endpoint Handler"

    Client->>AuthMiddleware: "HTTP Request with JWT"
    AuthMiddleware->>AuthMiddleware: "Validate JWT/Session"
    AuthMiddleware->>AuthMiddleware: "Extract user_id"
    AuthMiddleware->>Router: "request.state.user_id = 'xxx'"
    
    Router->>GetDB: "Dependency injection"
    GetDB->>GetDB: "user_id = request.state.user_id"
    
    alt No user_id
        GetDB-->>Router: "HTTPException(401)"
    end
    
    GetDB->>Engine: "get_engine(user_id)"
    Engine-->>GetDB: "shared engine instance"
    
    GetDB->>Session: "AsyncSessionLocal()"
    GetDB->>GetDB: "_session_stats[created] += 1"
    GetDB->>GetDB: "_session_stats[active] += 1"
    GetDB->>Handler: "yield session"
    
    Handler->>Session: "Query operations (e.g. Project, Chapter)"
    Session-->>Handler: "Results"
    
    Handler-->>GetDB: "Return/Exception"
    
    GetDB->>GetDB: "Handle exceptions"
    GetDB->>Session: "rollback() if in_transaction()"
    GetDB->>Session: "close()"
    GetDB->>GetDB: "_session_stats[closed] += 1"
    GetDB->>GetDB: "_session_stats[active] -= 1"
    
    GetDB-->>Router: "Session cleaned up"
```

**Sources:** [backend/app/database.py:146-226](), [backend/app/models/__init__.py:1-25]()

---

## Connection Pool Configuration

### PostgreSQL Pool Parameters

The connection pool is configured via `settings` for high-concurrency scenarios:

| Parameter | Purpose | Code Reference |
|-----------|---------|----------------|
| `pool_size` | Core persistent connections always available | [backend/app/database.py:97-97]() |
| `max_overflow` | Additional connections created under load | [backend/app/database.py:98-98]() |
| `pool_timeout` | Max wait time to acquire connection | [backend/app/database.py:99-99]() |
| `pool_recycle` | Recycle connections to avoid stale links | [backend/app/database.py:101-101]() |
| `pool_pre_ping` | Test connection validity before use | [backend/app/database.py:100-100]() |
| `pool_use_lifo` | Reuse recently-used connections | [backend/app/database.py:102-102]() |

**Sources:** [backend/app/database.py:96-119]()

### Engine Creation and Caching

```mermaid
graph TB
    subgraph "Engine Cache Strategy"
        GetEngine["get_engine(user_id)"]
        CacheCheck{"'shared_postgres' in<br/>_engine_cache?"}
        ReturnCached["Return cached engine"]
        
        AcquireLock["Acquire _cache_lock"]
        DoubleCheck{"Double-check<br/>cache after lock"}
        CreateEngine["create_async_engine()"]
        ConfigurePool["Configure pool parameters<br/>from app.config.settings"]
        StoreCache["_engine_cache['shared_postgres'] = engine"]
        ReturnNew["Return new engine"]
    end
    
    GetEngine --> CacheCheck
    CacheCheck -->|Yes| ReturnCached
    CacheCheck -->|No| AcquireLock
    AcquireLock --> DoubleCheck
    DoubleCheck -->|Still missing| CreateEngine
    DoubleCheck -->|Now exists| ReturnCached
    CreateEngine --> ConfigurePool
    ConfigurePool --> StoreCache
    StoreCache --> ReturnNew
```

**Key Implementation Details:**

1. **Cache Key**: Always `"shared_postgres"` regardless of `user_id` to enforce sharing. [backend/app/database.py:58-58]()
2. **Thread Safety**: Uses `asyncio.Lock` (`_cache_lock`) to prevent race conditions during engine creation. [backend/app/database.py:33-33, 62-62]()
3. **Double-Check Pattern**: Re-checks cache after acquiring lock to avoid duplicate engine creation. [backend/app/database.py:63-63]()
4. **Lazy Initialization**: Engine created on first database access, not at startup. [backend/app/database.py:46-56]()

**Sources:** [backend/app/database.py:28-33, 46-143]()

### SQLite Fallback Support

For development or single-user deployments, the system supports SQLite with specialized handling:

- Uses `NullPool` (no connection pooling) if not otherwise configured. [backend/app/database.py:75-75, 128-128]()
- Enables **WAL mode** (Write-Ahead Logging) for better read-write concurrency via SQLAlchemy events. [backend/app/database.py:130-137]()
- Sets `busy_timeout=30000` (30 seconds) to handle locks. [backend/app/database.py:136-136]()

**Sources:** [backend/app/database.py:65-142]()

---

## Session Lifecycle Management

### Session Creation

When a session is created through `get_db`, the following steps occur:

1. **User ID Validation**: Checks `request.state.user_id` is not `None`, else raises 401. [backend/app/database.py:151-154]()
2. **Engine Retrieval**: Calls `get_engine(user_id)` to get shared engine. [backend/app/database.py:156-156]()
3. **Session Factory**: Creates `async_sessionmaker` with `expire_on_commit=False`. [backend/app/database.py:158-162]()
4. **Session Instantiation**: Calls `AsyncSessionLocal()` to create session. [backend/app/database.py:164-164]()
5. **Statistics Update**: Increments `_session_stats["created"]` and `_session_stats["active"]`. [backend/app/database.py:168-169]()

**Sources:** [backend/app/database.py:146-172]()

### Exception Handling

The `get_db` function implements comprehensive exception handling:

#### 1. GeneratorExit Exception
Occurs when SSE connections (Server-Sent Events) are prematurely closed (e.g., user navigates away). The system rolls back any active transactions. [backend/app/database.py:177-186]()

#### 2. General Exceptions
Application or database errors trigger a rollback and log the error before propagating the exception. [backend/app/database.py:187-196]()

#### 3. Finally Block Cleanup
**Always executes** to ensure resources are released:
- Check for uncommitted transactions and rollback with warning. [backend/app/database.py:199-205]()
- Close session (`await session.close()`). [backend/app/database.py:208-208]()
- Update statistics (`closed += 1`, `active -= 1`). [backend/app/database.py:211-212]()
- Check against leak thresholds (default 50 for warning, 100 for critical). [backend/app/database.py:214-218]()

**Sources:** [backend/app/database.py:173-226]()

---

## Monitoring and Health Checks

### Session Statistics Tracking

The system maintains real-time statistics in the `_session_stats` dictionary. [backend/app/database.py:36-43]()

| Metric | Description |
|--------|-------------|
| `created` | Total sessions created since startup |
| `closed` | Total sessions properly closed |
| `active` | Currently active sessions |
| `errors` | Errors during session lifecycle |
| `generator_exits` | SSE disconnections |

**Leak Detection Logic:**
If `active` sessions exceed thresholds, the system logs alerts during the session cleanup phase. [backend/app/database.py:214-218]()

**Sources:** [backend/app/database.py:35-43, 211-218]()

### Migration Management

The codebase includes Alembic environment configurations for both PostgreSQL and SQLite, ensuring that the `Base.metadata` and all models (e.g., `Project`, `Chapter`, `User`) are discovered correctly for schema migrations.

**Sources:** [backend/alembic/postgres/env.py:22-30](), [backend/alembic/sqlite/env.py:22-30]()

---

## Best Practices

### For Endpoint Developers

1. **Always use `Depends(get_db)`**: Never create sessions manually in routers. [backend/app/database.py:146-150]()
2. **Commit explicitly**: Use `await db.commit()` when making changes to models like `Project`, `Chapter`, or `Character`.
3. **Let exceptions propagate**: Don't catch database errors silently; let `get_db` handle cleanup and rollback. [backend/app/database.py:187-196]()
4. **Avoid long-lived sessions**: Complete database work within single request; don't store sessions in global state.

**Sources:** [backend/app/database.py:146-226](), [backend/app/models/__init__.py:1-52]()

### For SSE Streaming Endpoints

Special considerations for Server-Sent Events (SSE) endpoints:

1. **Expect GeneratorExit**: Client disconnections are normal; system handles them gracefully. [backend/app/database.py:177-179]()
2. **Rollback on Disconnect**: The system automatically rolls back transactions if a stream is cut. [backend/app/database.py:180-183]()
3. **Monitor `generator_exits`**: High counts may indicate network instability or UI issues. [backend/app/database.py:179-179]()

**Sources:** [backend/app/database.py:177-186]()

---

# Page: User Authentication and Authorization

# User Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/alembic/postgres/versions/20260424_1006_9a1b2c3d4e5f_expand_password_hash_length.py
- backend/alembic/sqlite/versions/20260424_1006_ab12cd34ef56_expand_password_hash_length.py
- backend/app/api/admin.py
- backend/app/api/changelog.py
- backend/app/api/users.py
- backend/app/api/writing_styles.py
- backend/app/middleware/auth_middleware.py
- backend/app/models/user.py
- backend/app/security.py
- backend/app/services/oauth_service.py
- backend/app/user_password.py

</details>



## Purpose and Scope

This document describes the authentication and authorization mechanisms in MuMuAINovel. It covers:

- **Authentication methods**: Local username/password authentication and LinuxDO OAuth2 integration.
- **AuthMiddleware**: Secure session token verification, user identity extraction, and support for proxy requests.
- **Session management**: Signed token-based sessions with integrity protection.
- **User Management**: Administrative interfaces for user lifecycle, password hashing (PBKDF2), and trust levels.
- **Multi-user data isolation**: Application-level data segregation in the shared database.

For information about database connection management and session lifecycle, see [7.2](). For details on API endpoint structure, see [7.1]().

---

## Authentication Architecture Overview

The system employs a secure backend gatekeeper via `AuthMiddleware`, which verifies signed session tokens. Identity is managed by the `user_manager` and password security is handled by the `password_manager`.

### Authentication Flow Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        [Browser]
        ["Login_UI"]
    end
    
    subgraph "Backend Middleware"
        ["AuthMiddleware" backend/app/middleware/auth_middleware.py]
        ["verify_session_token" backend/app/security.py]
    end
    
    subgraph "Identity Management"
        ["user_manager" backend/app/user_manager.py]
        ["password_manager" backend/app/user_password.py]
    end
    
    subgraph "Authentication Providers"
        ["Local_Auth" username/password]
        ["LinuxDO_OAuth" backend/app/services/oauth_service.py]
    end
    
    subgraph "Persistence"
        ["User_Model" backend/app/models/user.py]
        ["UserPassword_Model" backend/app/models/user.py]
    end
    
    [Browser] --> ["Login_UI"]
    ["Login_UI"] --> ["Local_Auth"]
    ["Login_UI"] --> ["LinuxDO_OAuth"]
    
    ["Local_Auth"] --> ["password_manager"]
    ["AuthMiddleware"] --> ["verify_session_token"]
    ["AuthMiddleware"] --> ["user_manager"]
    
    ["user_manager"] --> ["User_Model"]
    ["password_manager"] --> ["UserPassword_Model"]
```

**Sources**: [backend/app/middleware/auth_middleware.py:14-15](), [backend/app/security.py:44-63](), [backend/app/user_password.py:15-16](), [backend/app/services/oauth_service.py:10-11]()

---

## Authentication Methods

### 1. Local Authentication
Uses username and password credentials. MuMuAINovel utilizes a robust hashing mechanism to protect user secrets.
- **Hashing**: Uses PBKDF2 with SHA256, 260,000 iterations, and a unique salt [backend/app/user_password.py:37-42]().
- **Legacy Support**: Maintains compatibility with unsalted SHA-256 for older deployments, automatically upgrading them to PBKDF2 upon successful login [backend/app/user_password.py:58-60](), [backend/app/user_password.py:131-135]().
- **Password Storage**: Stored in the `user_passwords` table with a 255-character hash limit [backend/app/models/user.py:40-47](), [backend/alembic/postgres/versions/20260424_1006_9a1b2c3d4e5f_expand_password_hash_length.py:22-30]().

### 2. LinuxDO OAuth2 Integration
Provides social authentication through the LinuxDO platform.
- **Service**: Managed by `LinuxDOOAuthService` [backend/app/services/oauth_service.py:10-17]().
- **Flow**: Generates a random `state` parameter [backend/app/services/oauth_service.py:44-46](), redirects to the authorize URL [backend/app/services/oauth_service.py:48-67](), and exchanges the code for an access token [backend/app/services/oauth_service.py:69-99]().
- **User Sync**: Fetches user info using the access token with specific headers to avoid Cloudflare blocks [backend/app/services/oauth_service.py:105-130]().

---

## AuthMiddleware Implementation

The `AuthMiddleware` [backend/app/middleware/auth_middleware.py:14-81]() is the primary security layer for FastAPI.

### Identity Extraction Logic

1. **Proxy Request Detection**: Checks for `X-Instance-ID` and `X-User-ID` headers to support "Prompt Workshop" requests. These requests do not have a local `User` object [backend/app/middleware/auth_middleware.py:25-39]().
2. **Token Verification**: For standard requests, it retrieves the `session_token` from cookies and verifies its signature using `verify_session_token` [backend/app/middleware/auth_middleware.py:50-51]().
3. **User Validation**: It fetches the user via `user_manager.get_user(user_id)` [backend/app/middleware/auth_middleware.py:54]().
4. **Status Enforcement**: If a user's `trust_level` is `-1`, they are treated as disabled and access is revoked [backend/app/middleware/auth_middleware.py:57-62]().
5. **State Injection**: Successful authentication populates `request.state.user_id`, `request.state.user`, and `request.state.is_admin` [backend/app/middleware/auth_middleware.py:65-67]().

**Sources**: [backend/app/middleware/auth_middleware.py:14-81](), [backend/app/security.py:44-63]()

---

## Authorization and Admin Privileges

The system uses FastAPI dependencies to enforce access control based on the `request.state` populated by the middleware.

### Permission Dependencies
- `require_login`: Raises 401 if `request.state.user` is missing [backend/app/api/users.py:13-17]().
- `require_admin` / `check_admin`: Raises 403 if the user is not an administrator [backend/app/api/users.py:20-25](), [backend/app/api/admin.py:77-86]().

### Administrative Capabilities
Administrators use the `admin` router [backend/app/api/admin.py:20]() to manage the user base:
- **User Creation**: `create_user` generates a unique ID and sets an initial password [backend/app/api/admin.py:118-173]().
- **Privilege Control**: `set_admin` allows granting/revoking admin status, with a safety check to prevent revoking the last administrator [backend/app/api/users.py:53-92](), [backend/app/api/admin.py:215-218]().
- **Password Reset**: `reset_user_password` allows setting a specific password or generating a random 12-character secure token [backend/app/api/users.py:134-188]().
- **Status Management**: Users can be disabled by setting `trust_level` to `-1` via `update_user` [backend/app/api/admin.py:182-213]().

---

## Session Management

Sessions are implemented as signed, timestamped tokens to prevent tampering and ensure expiration.

| Feature | Implementation |
| :--- | :--- |
| **Token Creation** | `create_session_token` builds a JSON payload with `uid`, `exp`, and a random `nonce`, signed with HMAC-SHA256 [backend/app/security.py:31-41](). |
| **Token Verification** | `verify_session_token` checks the signature against `SESSION_SECRET_KEY` and validates the `exp` (expiration) claim [backend/app/security.py:44-63](). |
| **Secret Selection** | The system falls back through several keys (Settings, LinuxDO Secret, OpenAI Key) to ensure a secret is always available for signing [backend/app/security.py:18-28](). |
| **Data Isolation** | APIs like `get_user_styles` filter results by `user_id` extracted from the session [backend/app/api/writing_styles.py:159-176](). |

### Session Verification Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant M as AuthMiddleware
    participant S as security.py
    participant DB as PostgreSQL
    
    C->>M: Request (Cookie: session_token)
    M->>S: verify_session_token(token)
    Note over S: HMAC-SHA256 Signature Check
    Note over S: Expiration (exp) Check
    S-->>M: user_id (or None)
    M->>DB: user_manager.get_user(user_id)
    DB-->>M: User Object
    M->>M: Set request.state.user
    M->>C: 200 OK (Response)
```

**Sources**: [backend/app/security.py:31-63](), [backend/app/middleware/auth_middleware.py:50-67](), [backend/app/api/writing_styles.py:159-176]()

---

# Page: SSE Streaming Implementation

# SSE Streaming Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/api/characters.py
- backend/app/api/mcp_plugins.py
- backend/app/api/wizard_stream.py
- backend/app/mcp/facade.py
- backend/app/schemas/career.py
- backend/app/schemas/chapter.py
- backend/app/utils/sse_response.py
- frontend/src/pages/Chapters.tsx
- frontend/src/store/hooks.ts
- frontend/src/utils/sseClient.ts

</details>



## Purpose and Scope

This document details the Server-Sent Events (SSE) streaming architecture used throughout MuMuAINovel to deliver real-time AI generation progress to the frontend. SSE enables long-running AI operations—such as world-building, character generation, outline creation, and chapter expansion—to stream progress updates, content chunks, and results without timeout issues.

The implementation covers standardized backend response utilities, async generator patterns for FastAPI, transaction management during streaming, and a custom frontend client for handling POST-based SSE.

---

## SSE Response Format

MuMuAINovel uses a standardized SSE message format defined in the `SSEResponse` utility class. All SSE events follow the Server-Sent Events specification with `event:` and `data:` fields.

### Message Types

| Event Type | Purpose | Data Format |
|------------|---------|-------------|
| `progress` | Progress updates with percentage | `{"message": str, "progress": int, "status": str, "word_count": int}` [frontend/src/utils/sseClient.ts:3-7]() |
| `chunk` | Streaming content fragments | `{"content": str}` [frontend/src/utils/sseClient.ts:8]() |
| `result` | Final generation result | `{"data": any}` [frontend/src/utils/sseClient.ts:9]() |
| `error` | Error notification | `{"error": str, "code": int}` [frontend/src/utils/sseClient.ts:10-11]() |
| `done` | Stream completion signal | `{}` [frontend/src/utils/sseClient.ts:3]() |

### SSEResponse Utility Class

The backend provides helper methods for generating standardized SSE messages in `backend/app/utils/sse_response.py`.

```python
# backend/app/utils/sse_response.py
class SSEResponse:
    @staticmethod
    async def send_progress(message: str, progress: int, status: str = "info", word_count: int = None) -> str:
        # Returns formatted "data: {...}\n\n" string
```

The system also includes a `WizardProgressTracker` to manage standardized progress stages:
*   `INIT`: 0-5% [backend/app/utils/sse_response.py:41]()
*   `LOADING`: 5-15% [backend/app/utils/sse_response.py:42]()
*   `PREPARING`: 15-20% [backend/app/utils/sse_response.py:43]()
*   `GENERATING`: 20-85% [backend/app/utils/sse_response.py:44]()
*   `PARSING`: 85-92% [backend/app/utils/sse_response.py:45]()
*   `SAVING`: 92-98% [backend/app/utils/sse_response.py:46]()
*   `COMPLETE`: 100% [backend/app/utils/sse_response.py:47]()

**Sources:** [backend/app/utils/sse_response.py:1-210]()

---

## Backend SSE Implementation

### Async Generator Pattern

SSE endpoints are implemented as async generators that yield SSE-formatted strings. FastAPI's `StreamingResponse` handles the delivery.

**SSE Data Flow (Code Entity Space)**

```mermaid
graph TB
    subgraph "Frontend (React)"
        C["SSEPostClient (sseClient.ts)"]
    end

    subgraph "Backend (FastAPI)"
        R["Router (wizard_stream.py / chapters.py)"]
        G["world_building_generator (wizard_stream.py)"]
        T["WizardProgressTracker (sse_response.py)"]
        AI["AIService (ai_service.py)"]
    end

    C -->|"POST Request"| R
    R -->|"calls"| G
    G -->|"yield tracker.start()"| T
    G -->|"async for chunk in AI.generate_text_stream()"| AI
    AI -->>|"yields chunk"| G
    G -->>|"yield tracker.generating_chunk(chunk)"| C
    G -->|"db.commit()"| DB[("SQLite (SQLAlchemy)")]
```

**Sources:** [backend/app/utils/sse_response.py:51-65](), [backend/app/api/wizard_stream.py:42-141](), [backend/app/api/chapters.py:61]()

### Core Generator Structure

All SSE generators follow a robust pattern to handle database integrity:

1.  **Initialization:** Define a `db_committed` flag as `False`. [backend/app/api/wizard_stream.py:49]()
2.  **Streaming Phase:** Use `async for` to consume chunks from `AIService.generate_text_stream`. [backend/app/api/wizard_stream.py:116-141]()
3.  **Progress Updates:** Use `WizardProgressTracker` to send periodic updates based on generated character counts. [backend/app/utils/sse_response.py:124-163]()
4.  **Finalization:** Perform database operations, commit, and set `db_committed = True`. [backend/app/api/wizard_stream.py:49]()
5.  **Cleanup:** Use a `finally` block or `except GeneratorExit` to rollback if the client disconnects before the commit.

---

## Transaction Management in SSE

SSE streams present challenges because the connection can be interrupted at any time. MuMuAINovel uses a per-user lock and careful commit logic.

### User-Level Locking

For SQLite stability during async operations, the backend implements a `db_write_locks` dictionary to protect concurrent write access.

```python
# backend/app/api/chapters.py
db_write_locks: dict[str, Lock] = {}

async def get_db_write_lock(user_id: str) -> Lock:
    if user_id not in db_write_locks:
        db_write_locks[user_id] = Lock()
    return db_write_locks[user_id]
```

**Sources:** [backend/app/api/chapters.py:66-75]()

### Transaction Lifecycle

```mermaid
sequenceDiagram
    participant FE as "SSEPostClient (Frontend)"
    participant BE as "FastAPI Endpoint"
    participant AI as "AIService"
    participant DB as "SQLAlchemy Session"

    FE->>BE: POST /wizard-stream/world-building
    BE->>BE: Initialize WizardProgressTracker
    BE->>DB: get_db dependency
    BE->>AI: generate_text_stream()
    loop Stream Content
        AI-->>BE: chunk
        BE-->>FE: SSE: chunk + progress
    end
    BE->>BE: parse JSON results
    BE->>DB: db.add(Project)
    BE->>DB: db.commit()
    BE-->>FE: SSE: result + done
    Note over BE,DB: If FE disconnects early, rollback occurs in finally/except
```

**Sources:** [backend/app/api/wizard_stream.py:42-175](), [backend/app/utils/sse_response.py:208-210]()

---

## Frontend SSE Client Implementation

### SSEPostClient Class

Since standard browser `EventSource` only supports GET requests, the frontend implements `SSEPostClient` using the `fetch` API and `ReadableStream`.

**Key Methods:**
*   `connect()`: Initiates the fetch request and starts reading the stream via `response.body.getReader()`. [frontend/src/utils/sseClient.ts:139-163]()
*   `handleMessage()`: Dispatches events based on the `type` field, updating internal `accumulatedContent` for `chunk` types. [frontend/src/utils/sseClient.ts:217-258]()

**Sources:** [frontend/src/utils/sseClient.ts:125-260]()

### UI Integration (Chapters.tsx)

The `Chapters` component uses these progress states to update the UI during chapter generation and batch operations.

```typescript
// frontend/src/pages/Chapters.tsx
// Single chapter generation progress
const [singleChapterProgress, setSingleChapterProgress] = useState(0);
const [singleChapterProgressMessage, setSingleChapterProgressMessage] = useState('');

// Batch generation status
const [batchProgress, setBatchProgress] = useState<{
  status: string;
  total: number;
  completed: number;
  current_chapter_number: number | null;
  estimated_time_minutes?: number;
} | null>(null);
```

**Sources:** [frontend/src/pages/Chapters.tsx:97-115]()

---

## Complex Workflows

### MCP Tool Integration

SSE generators support MCP (Model Context Protocol) tool enhancement. During the `GENERATING` stage, the `AIService` may invoke external tools via the `MCPClientFacade`.
*   The `world_building_generator` passes `enable_mcp=True` and handles potential tool-calling phases. [backend/app/api/wizard_stream.py:69-120]()
*   `MCPClientFacade` manages tool discovery and execution. [backend/app/mcp/facade.py:146-200]()

### Batch Generation Progress

Batch operations (like generating up to 20 chapters at once) use a polling mechanism to track sub-tasks managed by a background task system.
*   `BatchGenerateRequest`: Specifies start number, count, and retry logic. [backend/app/schemas/chapter.py:126-142]()
*   `BatchGenerateStatusResponse`: Tracks `total`, `completed`, and `current_retry_count`. [backend/app/schemas/chapter.py:152-167]()

**Sources:** [backend/app/schemas/chapter.py:126-167](), [backend/app/api/wizard_stream.py:47-120](), [backend/app/mcp/facade.py:1-200]()

---

## Summary of Key Entities

| Code Entity | File Path | Role |
|:---|:---|:---|
| `SSEResponse` | `backend/app/utils/sse_response.py` | Low-level SSE string formatting and protocol implementation [backend/app/utils/sse_response.py:101-210]() |
| `WizardProgressTracker` | `backend/app/utils/sse_response.py` | High-level progress stage management and calculation [backend/app/utils/sse_response.py:51]() |
| `SSEPostClient` | `frontend/src/utils/sseClient.ts` | Frontend fetch-based SSE consumer for POST requests [frontend/src/utils/sseClient.ts:125]() |
| `ChapterGenerateRequest` | `backend/app/schemas/chapter.py` | Schema for chapter generation inputs [backend/app/schemas/chapter.py:112]() |
| `db_write_locks` | `backend/app/api/chapters.py` | Per-user Mutex for SQLite write safety [backend/app/api/chapters.py:67]() |

**Sources:** [backend/app/utils/sse_response.py:1-210](), [frontend/src/utils/sseClient.ts:125-260](), [backend/app/api/chapters.py:66-75]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/main.py
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This document provides a complete reference for all REST and Server-Sent Events (SSE) endpoints in the MuMuAINovel backend API. It covers endpoint specifications, authentication requirements, request/response formats, and common patterns used throughout the API.

For detailed implementation patterns of specific features, see:
- Authentication implementation details: [User Authentication and Authorization](#7.3)
- SSE streaming implementation: [SSE Streaming Implementation](#7.4)
- AI provider integration: [AI Service Architecture](#5.1)
- Database session management: [Database Session Management](#7.2)

For detailed documentation of each endpoint category, see the child pages:
- [Wizard Stream APIs](#8.1) — Document `/wizard-stream` endpoints for world-building, character generation, and outline generation with SSE.
- [Outline APIs](#8.2) — Document outline CRUD endpoints, generation, expansion, character prediction, and reordering.
- [Chapter APIs](#8.3) — Document chapter CRUD endpoints, AI generation, batch generation, analysis, and regeneration.
- [Character and Relationship APIs](#8.4) — Document character CRUD endpoints, relationship management, organization APIs, and auto-character services.
- [Project APIs](#8.5) — Document project CRUD endpoints, export/import functionality, and project statistics.
- [Settings and Configuration APIs](#8.6) — Document settings endpoints, API key preset management, model discovery, and connection testing.
- [Inspiration APIs](#8.7) — Document inspiration mode endpoints for step-by-step AI-guided option generation.

---

## API Architecture Overview

The MuMuAINovel backend is built with FastAPI and exposes a RESTful API with additional SSE streaming endpoints for long-running AI generation operations. All API routes are organized under the `/api` prefix [frontend/src/services/api.ts:70-70]().

### Base URL Structure

```
http://localhost:8000/api/{resource}/{operation}
```

- **Base URL**: `http://localhost:8000` (configurable via environment variables)
- **API Prefix**: `/api` [frontend/src/services/api.ts:70-70]()
- **Resources**: `auth`, `projects`, `chapters`, `outlines`, `characters`, `settings`, `wizard-stream`, `inspiration`, `mcp-plugins` [backend/app/main.py:153-176]()

### Route Organization

The frontend interacts with these routes through specialized API objects defined in `frontend/src/services/api.ts`:

| API Object | Resource Path | Primary Responsibility |
|--------|-----------|----------------------|
| `authApi` | `/auth` | Login (Local/Email/LinuxDO), session management, password status [frontend/src/services/api.ts:153-199]() |
| `projectApi` | `/projects` | Project CRUD, statistics, export/import [frontend/src/services/api.ts:323-388]() |
| `chapterApi` | `/chapters` | Chapter CRUD, AI generation, batch analysis [frontend/src/services/api.ts:517-640]() |
| `outlineApi` | `/outlines` | Outline CRUD, expansion, reordering, character prediction [frontend/src/services/api.ts:430-515]() |
| `characterApi` | `/characters` | Character/organization CRUD, relationships [frontend/src/services/api.ts:390-428]() |
| `settingsApi` | `/settings` | User AI provider configuration and model discovery [frontend/src/services/api.ts:222-252]() |
| `wizardApi` | `/wizard-stream` | SSE endpoints for structured project creation [frontend/src/services/api.ts:286-321]() |
| `inspirationApi` | `/inspiration` | Step-by-step conversational AI guidance [frontend/src/services/api.ts:654-672]() |

**Sources**: [frontend/src/services/api.ts:152-672](), [backend/app/main.py:153-176]()

---

## API Route Structure Diagram

This diagram maps the logical API resources to their respective frontend service implementations and backend router logic.

```mermaid
graph TB
    subgraph "Frontend API Layer (api.ts)"
        Axios["axios instance (baseURL: /api)"]
        
        subgraph "Service Objects"
            AuthSvc["authApi"]
            ProjSvc["projectApi"]
            ChapSvc["chapterApi"]
            OutSvc["outlineApi"]
            CharSvc["characterApi"]
            SetSvc["settingsApi"]
            WizSvc["wizardApi (SSE)"]
            InspSvc["inspirationApi"]
        end
    end
    
    subgraph "Backend FastAPI Routers (main.py)"
        AuthRouter["auth.router"]
        ProjRouter["projects.router"]
        ChapRouter["chapters.router"]
        OutRouter["outlines.router"]
        CharRouter["characters.router"]
        SetRouter["settings.router"]
        WizRouter["wizard_stream.router"]
        InspRouter["inspiration.router"]
    end
    
    Axios --> AuthSvc & ProjSvc & ChapSvc & OutSvc & CharSvc & SetSvc & WizSvc & InspSvc
    
    AuthSvc --> AuthRouter
    ProjSvc --> ProjRouter
    ChapSvc --> ChapRouter
    OutSvc --> OutRouter
    CharSvc --> CharRouter
    SetSvc --> SetRouter
    WizSvc --> WizRouter
    InspSvc --> InspRouter
```

**Sources**: [frontend/src/services/api.ts:69-76](), [backend/app/main.py:153-176]()

---

## Authentication and Authorization

### Authentication Methods

MuMuAINovel supports multiple authentication methods [frontend/src/services/api.ts:154-159]():

1. **Local Account Login**: Traditional username/password [frontend/src/services/api.ts:161-162]().
2. **Email Login/Register**: Verification code based auth with SMTP support [frontend/src/services/api.ts:167-177]().
3. **LinuxDO OAuth**: Third-party OAuth2 integration [frontend/src/services/api.ts:179-179]().

### Session Management

- **Persistence**: Sessions are managed via cookies (`withCredentials: true`) [frontend/src/services/api.ts:75-75]().
- **Interceptors**: The API client automatically handles 401 Unauthorized errors by redirecting to `/login` [frontend/src/services/api.ts:102-118]().
- **Data Isolation**: Each user session is associated with a unique `user_id` [frontend/src/types/index.ts:3-3](), which the backend uses to route requests to the correct user-specific SQLite database via the `AuthMiddleware` [backend/app/main.py:96-96]().

---

## Common Patterns

### Request/Response Format

The system uses standard HTTP status codes to communicate request results [frontend/src/services/api.ts:98-139]():

| Status Code | Meaning | Frontend Handling |
|-------------|---------|-------------------|
| 200/201 | Success | Returns `response.data` [frontend/src/services/api.ts:88-90]() |
| 401 | Unauthorized | Redirects to `/login` [frontend/src/services/api.ts:114-116]() |
| 422 | Validation Error | Logs validation details and shows error message [frontend/src/services/api.ts:125-130]() |
| 500 | Server Error | Shows "服务器内部错误" (Internal Server Error) [frontend/src/services/api.ts:131-133]() |

### SSE Streaming Pattern

For long-running AI operations (like chapter generation or world-building), the API uses Server-Sent Events (SSE) via the `ssePost` utility [frontend/src/services/api.ts:3-3]().

```mermaid
sequenceDiagram
    participant UI as Frontend Component
    participant SSE as sseClient (ssePost)
    participant API as Backend SSE Endpoint
    
    UI->>SSE: Call ssePost(url, data, options)
    SSE->>API: POST request with streaming headers
    
    loop Stream Events
        API-->>SSE: event: progress (text chunk)
        SSE->>UI: onMessage(chunk)
    end
    
    API-->>SSE: event: result (JSON data)
    SSE->>UI: onSuccess(parsedData)
    
    API-->>SSE: event: error
    SSE->>UI: onError(error)
```

**Sources**: [frontend/src/services/api.ts:286-321](), [frontend/src/utils/sseClient.ts]()

---

## Data Model Reference

The API operates on several core entities defined in `frontend/src/types/index.ts`.

| Entity | Description | Key Fields |
|--------|-------------|------------|
| `Project` | The root container for a story [frontend/src/types/index.ts:156-182](). | `id`, `title`, `outline_mode`, `wizard_status` |
| `Outline` | Structural components (chapters/arcs) [frontend/src/types/index.ts:249-259](). | `id`, `project_id`, `content`, `order_index` |
| `Chapter` | The actual narrative text [frontend/src/types/index.ts:316-333](). | `id`, `project_id`, `content`, `chapter_number` |
| `Character` | Entities within the story [frontend/src/types/index.ts:277-302](). | `id`, `name`, `is_organization`, `role_type` |
| `Settings` | AI provider and model configurations [frontend/src/types/index.ts:74-92](). | `api_provider`, `api_key`, `llm_model` |

**Sources**: [frontend/src/types/index.ts]()

---

## Summary of Endpoint Groups

For detailed documentation, please refer to the specific child pages:

- **[Wizard Stream APIs](#8.1)**: Handles `world-building`, `characters`, and `outline` generation steps using SSE.
- **[Outline APIs](#8.2)**: Manages story structure, including expansion from "one-to-one" to "one-to-many" modes.
- **[Chapter APIs](#8.3)**: Handles narrative content, including batch analysis and smart regeneration.
- **[Character and Relationship APIs](#8.4)**: Manages the "Dramatis Personae" and organizational hierarchies.
- **[Project APIs](#8.5)**: High-level management, including full project export and import.
- **[Settings and Configuration APIs](#8.6)**: Manages LLM provider keys, writing styles, and MCP plugins.
- **[Inspiration APIs](#8.7)**: Provides a conversational interface for generating creative options.

**Sources**: [frontend/src/services/api.ts:152-672](), [backend/app/main.py:153-176]()

---

# Page: Wizard Stream APIs

# Wizard Stream APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/characters.py
- backend/app/api/wizard_stream.py
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

The Wizard Stream APIs provide Server-Sent Events (SSE) streaming endpoints for the project creation wizard workflow. These APIs handle long-running AI content generation operations that would otherwise timeout with standard HTTP responses. Each wizard step (world building, character creation, outline generation) uses streaming to provide real-time progress updates, heartbeats, and intermediate results to the frontend.

For the overall wizard workflow and UI components, see [Project Creation Wizard](). For the AI service integration details, see [AI Service Architecture](). For SSE implementation patterns on the backend, see [SSE Streaming Implementation]().

**Sources:** [backend/app/api/wizard_stream.py:1-26]()

---

## API Endpoint Overview

All endpoints in this module are mounted under the `/wizard-stream` prefix and use SSE for streaming responses via async generators.

| Endpoint | Method | Purpose | Generator Function |
|----------|--------|---------|-------------------|
| `/wizard-stream/world-building` | POST | Generate world setting from basic project info | `world_building_generator()` |
| `/wizard-stream/characters` | POST | Batch generate characters and organizations | `characters_generator()` |
| `/wizard-stream/outline` | POST | Generate 5-chapter opening outline | `outline_generator()` |
| `/wizard-stream/world-building/{project_id}` | POST | Update world building fields manually | `update_world_building_generator()` |
| `/wizard-stream/world-building/{project_id}/regenerate` | POST | Regenerate world building via AI | `regenerate_world_building_generator()` |
| `/wizard-stream/cleanup/{project_id}` | POST | Delete project and all related wizard data | `cleanup_wizard_data_generator()` |

**Sources:** [backend/app/api/wizard_stream.py:26](), [backend/app/api/wizard_stream.py:191-201](), [backend/app/api/wizard_stream.py:718-727](), [backend/app/api/wizard_stream.py:984-993](), [backend/app/api/wizard_stream.py:1058-1074](), [backend/app/api/wizard_stream.py:1197-1212](), [backend/app/api/wizard_stream.py:1297-1306]()

---

## Generator Pattern and SSE Lifecycle

All wizard stream endpoints follow a consistent async generator pattern that yields SSE-formatted messages throughout the operation lifecycle.

### Wizard Stream Generator Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Frontend EventSource"
    participant Router as "FastAPI Route Handler"
    participant Generator as "Async Generator Function"
    participant Tracker as "WizardProgressTracker"
    participant AIService as "AIService"
    participant DB as "AsyncSession"
    
    Client->>Router: POST /wizard-stream/* (request body)
    Router->>Generator: Call generator(data, db, ai_service)
    Router->>Client: Return SSEResponse (StreamingResponse)
    
    Note over Generator: Start transaction
    Generator->>Tracker: tracker.start()
    Tracker-->>Client: event: start
    
    Generator->>AIService: generate_text_stream(prompt)
    
    loop AI Streaming
        AIService-->>Generator: yield chunk
        Generator->>Tracker: tracker.generating_chunk(chunk)
        Tracker-->>Client: event: chunk (content)
        Generator->>Tracker: tracker.generating(progress_info)
        Tracker-->>Client: event: progress (%)
        Note over Generator: Every 20 chunks
        Generator->>Tracker: tracker.heartbeat()
        Tracker-->>Client: event: heartbeat
    end
    
    Generator->>Generator: Parse & Clean JSON
    Generator->>DB: Create/Update models
    Generator->>DB: commit()
    
    Generator->>Tracker: tracker.result(data)
    Tracker-->>Client: event: result (final data)
    Generator->>Tracker: tracker.done()
    Tracker-->>Client: event: done (end stream)
    
    Note over Generator: Close generator
    Router-->>Client: Close SSE connection
```

**Sources:** [backend/app/api/wizard_stream.py:42-189](), [backend/app/utils/sse_response.py:1-120]()

### Progress Tracking Helper

The `WizardProgressTracker` class from `app.utils.sse_response` provides standardized message formatting for the wizard workflow:

| Method | Event Type | Purpose |
|--------|-----------|---------|
| `start()` | `start` | Initialize the wizard step stream |
| `preparing(msg)` | `preparing` | Report pre-generation tasks (e.g., loading prompts) |
| `generating(...)` | `generating` | Report generation stats (chars, retries, total) |
| `generating_chunk(text)` | `chunk` | Send AI-generated text fragment |
| `parsing(msg)` | `parsing` | Report JSON parsing and data cleaning phase |
| `saving(msg)` | `saving` | Report database persistence phase |
| `result(data)` | `result` | Send final structured result data |
| `done()` | `done` | Signal stream completion |

**Sources:** [backend/app/api/wizard_stream.py:23](), [backend/app/api/wizard_stream.py:51](), [backend/app/api/wizard_stream.py:55](), [backend/app/api/wizard_stream.py:105](), [backend/app/api/wizard_stream.py:126]()

---

## World Building Generation

The world building generator creates the foundational setting for a new project based on metadata like title, theme, and genre.

### Endpoint: POST /wizard-stream/world-building

**Request Body:**
```typescript
{
  title: string;
  description: string;
  theme: string;
  genre: string;
  narrative_perspective?: string;
  target_words?: number;
  chapter_count?: number;
  character_count?: number;
  outline_mode?: "one-to-one" | "one-to-many";
  provider?: string;
  model?: string;
}
```

**Sources:** [backend/app/api/wizard_stream.py:57-70]()

### World Building Data Flow

```mermaid
graph TB
    Request["POST /world-building<br/>{title, theme, genre}"]
    Generator["world_building_generator()"]
    PromptService["PromptService.get_template('WORLD_BUILDING')"]
    AIService["user_ai_service.<br/>generate_text_stream()"]
    Parser["AIService._clean_json_response()"]
    ProjectModel["Project Model<br/>(create new)"]
    StyleModel["ProjectDefaultStyle<br/>(set first preset)"]
    Response["SSE: result event<br/>{project_id, world_data}"]
    
    Request-->Generator
    Generator-->PromptService
    PromptService-->AIService
    AIService-->Parser
    Parser-->ProjectModel
    ProjectModel-->StyleModel
    StyleModel-->Response
```

**Sources:** [backend/app/api/wizard_stream.py:42-189](), [backend/app/services/prompt_service.py:78-191]()

### Implementation Details

1. **Validation**: Checks required fields (title, description, theme, genre) [backend/app/api/wizard_stream.py:72-74]().
2. **Prompt Generation**: Uses the template `WORLD_BUILDING` [backend/app/api/wizard_stream.py:78-85]().
3. **AI Streaming**: Implements a retry mechanism (`MAX_WORLD_RETRIES = 3`) for empty or invalid AI responses [backend/app/api/wizard_stream.py:93-146]().
4. **JSON Cleaning**: Uses `user_ai_service._clean_json_response()` to handle markdown and formatting issues [backend/app/api/wizard_stream.py:169]().
5. **Project Creation**: Stores the four core world fields: `time_period`, `location`, `atmosphere`, and `rules` [backend/app/api/wizard_stream.py:152-157]().
6. **Style Assignment**: Automatically assigns a default style if available to `ProjectDefaultStyle` [backend/app/api/wizard_stream.py:139-158]().

---

## Character Batch Generation

The character generator creates multiple character and organization entities in batches (default size 3) to ensure quality and avoid context window limitations.

### Endpoint: POST /wizard-stream/characters

**Request Body:**
```typescript
{
  project_id: string;
  count?: number;           // Total entities to generate
  world_context?: {
    time_period: string;
    location: string;
    atmosphere: string;
    rules: string;
  };
  requirements?: string;
}
```

**Sources:** [backend/app/api/wizard_stream.py:204-222]()

### Character Generation Architecture

```mermaid
graph TB
    subgraph "Batch Processing (BATCH_SIZE=3)"
        BatchLoop["For each batch"]
        RetryLoop["Retry Loop (3 times)"]
        PromptGen["PromptService.format_prompt(<br/>'CHARACTERS_BATCH_GENERATION')"]
        AIStream["AIService.generate_text_stream()"]
        CleanJSON["AIService._clean_json_response()"]
    end
    
    subgraph "Data Cleaning & Linking"
        BuildEntitySet["Collect all valid names"]
        CleanRels["Filter hallucinated relationships"]
        CleanOrgMems["Filter hallucinated organizations"]
    end
    
    subgraph "Database Persistence"
        CreateChars["Phase 1: Character records"]
        CreateOrgs["Phase 2: Organization records"]
        CreateRels["Phase 3: CharacterRelationship"]
        CreateMembers["Phase 4: OrganizationMember"]
    end
    
    BatchLoop-->RetryLoop
    RetryLoop-->PromptGen
    PromptGen-->AIStream
    AIStream-->CleanJSON
    CleanJSON-->BuildEntitySet
    BuildEntitySet-->CleanRels
    CleanRels-->CleanOrgMems
    CleanOrgMems-->CreateChars
    CreateChars-->CreateOrgs
    CreateOrgs-->CreateRels
    CreateRels-->CreateMembers
```

**Sources:** [backend/app/api/wizard_stream.py:236-716](), [backend/app/services/prompt_service.py:193-317]()

### Hallucination Cleaning Logic

To prevent foreign key violations, the generator implements strict cleaning:
1. **Valid Entity Set**: A set of all names generated in the current session is maintained [backend/app/api/wizard_stream.py:403-412]().
2. **Relationship Filtering**: The `relationships_array` is filtered to only include targets present in the valid entity set [backend/app/api/wizard_stream.py:418-428]().
3. **Membership Filtering**: `organization_memberships` are filtered to ensure the organization exists in the generated batch [backend/app/api/wizard_stream.py:431-441]().

---

## Outline Generation

The outline generator creates a fixed 5-chapter opening for the project, establishing the initial plot and conflict.

### Endpoint: POST /wizard-stream/outline

**Behavior:**
- Generates 5 `Outline` records with `order_index` 1-5 [backend/app/api/wizard_stream.py:925-942]().
- Creates 5 corresponding `Chapter` records with `status="draft"` [backend/app/api/wizard_stream.py:934-941]().
- Uses the `OUTLINE_CREATE` template which focuses on "opening chapters" rather than a full story arc [backend/app/api/wizard_stream.py:756-764]().
- Updates the project `wizard_status` to `"completed"` upon success [backend/app/api/wizard_stream.py:948]().

**Sources:** [backend/app/api/wizard_stream.py:730-982](), [backend/app/services/prompt_service.py:320-385]()

---

## Transaction and Error Management

### Transaction Rollback Pattern

All wizard stream generators implement a manual transaction management pattern to handle the unique requirements of long-running SSE connections.

```python
db_committed = False
try:
    # ... logic ...
    await db.commit()
    db_committed = True
except Exception as e:
    if not db_committed:
        await db.rollback()
    yield await tracker.error(str(e))
```

**Sources:** [backend/app/api/wizard_stream.py:49](), [backend/app/api/wizard_stream.py:176-188]()

### Key Model Integrations

| Model | Creation Step | Purpose |
|-------|---------------|---------|
| `Project` | World Building | Core project container [backend/app/models/project.py]() |
| `Character` | Characters | Individual entities [backend/app/models/character.py]() |
| `Organization` | Characters | Groups/Factions [backend/app/models/relationship.py]() |
| `CharacterRelationship` | Characters | Social/Conflict links [backend/app/models/relationship.py]() |
| `Outline` | Outline | Chapter plot summaries [backend/app/models/outline.py]() |
| `Chapter` | Outline | Actual writing containers [backend/app/models/chapter.py]() |

**Sources:** [backend/app/api/wizard_stream.py:10-17]()

---

# Page: Outline APIs

# Outline APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/outlines.py
- backend/app/schemas/outline.py
- frontend/src/pages/Outline.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



This document provides comprehensive reference documentation for all outline-related API endpoints in the MuMuAINovel system. Outlines represent high-level story structures that can be created manually, generated by AI, or expanded into detailed chapters.

**Scope**: This page covers the `/api/outlines` router including CRUD operations, AI generation (both streaming and non-streaming), outline expansion, character prediction, and reordering. For chapter-related endpoints, see Chapter APIs. For the AI generation wizard, see Wizard Stream APIs.

---

## Endpoint Overview

The outline API router is implemented in [backend/app/api/outlines.py:40-41]() and provides the following categories of endpoints:

| Endpoint | Method | Purpose | Streaming |
|----------|--------|---------|-----------|
| `/outlines` | POST | Create a single outline manually | No |
| `/outlines` | GET | List all outlines for a project | No |
| `/outlines/project/{project_id}` | GET | List outlines (path parameter variant) | No |
| `/outlines/{outline_id}` | GET | Get outline details | No |
| `/outlines/{outline_id}` | PUT | Update outline | No |
| `/outlines/{outline_id}` | DELETE | Delete outline and associated chapters | No |
| `/outlines/generate-stream` | POST | AI generate/continue outlines | Yes (SSE) |
| `/outlines/predict-characters` | POST | Predict characters needed for continuation | No |
| `/outlines/{outline_id}/expand-stream` | POST | Expand single outline to multiple chapters | Yes (SSE) |
| `/outlines/batch-expand-stream` | POST | Batch expand multiple outlines | Yes (SSE) |
| `/outlines/create-chapters-from-plans` | POST | Create chapters from generated plans | No |

**Sources**: [backend/app/api/outlines.py:40-41](), [backend/app/api/outlines.py:59-60](), [backend/app/api/outlines.py:95-96](), [backend/app/api/outlines.py:194-195](), [backend/app/api/outlines.py:262-263]()

---

## Data Models

### Outline Schema

The `Outline` model represents a high-level story structure:

```python
class Outline(Base):
    __tablename__ = "outlines"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    structure = Column(Text, nullable=True) # JSON string with extended metadata
    order_index = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
```

The `order_index` field determines the sequential position. In **one-to-one mode**, this corresponds to the chapter number. In **one-to-many mode**, this represents the "volume" or "arc" number.

**Sources**: [backend/app/models/outline.py:10-23](), [backend/app/api/outlines.py:76-88]()

### Request/Response Schemas

Key schemas defined in `app.schemas.outline`:

| Schema | Purpose |
|--------|---------|
| `OutlineCreate` | Create outline request [backend/app/schemas/outline.py:13-20]() |
| `OutlineUpdate` | Update outline request [backend/app/schemas/outline.py:22-28]() |
| `OutlineResponse` | Single outline response with `has_chapters` [backend/app/schemas/outline.py:30-42]() |
| `OutlineGenerateRequest` | AI generation parameters including `mode` [backend/app/schemas/outline.py:45-65]() |
| `OutlineExpansionRequest` | Strategy and target count for expansion [backend/app/schemas/outline.py:95-103]() |
| `ChapterPlanItem` | Structure for a single expanded chapter plan [backend/app/schemas/outline.py:81-93]() |

**Sources**: [backend/app/schemas/outline.py:7-147]()

---

## CRUD Operations

### Create Outline

**Endpoint**: `POST /outlines`

**Behavior**:
- Creates outline record in database [backend/app/api/outlines.py:71-72]().
- **One-to-one mode**: Automatically creates a corresponding `Chapter` with `chapter_number = order_index` and `sub_index = 1` [backend/app/api/outlines.py:76-88]().
- **One-to-many mode**: Only creates the outline record; user must use expansion APIs to create chapters.

**Sources**: [backend/app/api/outlines.py:59-92]()

### Get Outlines (Optimized)

**Endpoint**: `GET /outlines?project_id={id}`

**Implementation Detail**:
The backend performs a batch query on the `chapters` table to determine which outlines have already been expanded, attaching a dynamic `has_chapters` boolean to each item to prevent N+1 frontend requests [backend/app/api/outlines.py:121-133](). It also parses the `structure` JSON field to populate `title` and `content` if they are missing or stored within the structure [backend/app/api/outlines.py:140-153]().

**Sources**: [backend/app/api/outlines.py:95-159]()

### Update and Delete

- **Update**: `PUT /outlines/{outline_id}`. Syncs changes to the `structure` field and, in one-to-one mode, updates the associated chapter title [backend/app/api/outlines.py:194-256]().
- **Delete**: `DELETE /outlines/{outline_id}`. Deletes the outline and its associated chapters. It automatically reorders subsequent outlines by decrementing their `order_index` [backend/app/api/outlines.py:262-362]().

---

## AI Generation and Continuation

### Generation Modes

The `/outlines/generate-stream` endpoint (SSE) supports:
- `new`: Deletes existing outlines and generates a fresh set based on project theme [backend/app/schemas/outline.py:60]().
- `continue`: Appends new outlines to the existing story, using smart context building to maintain consistency [backend/app/schemas/outline.py:60]().

### Smart Context Building
To handle long stories, `_build_smart_outline_context` builds a prompt containing:
1. **Skeleton**: Titles of every 50th outline for long-term structure [backend/app/api/outlines.py:679-688]().
2. **Recent Summaries**: Titles and snippets of the last 20 outlines [backend/app/api/outlines.py:692-702]().
3. **Immediate Context**: Full content of the last 2 outlines [backend/app/api/outlines.py:706-714]().

**Sources**: [backend/app/api/outlines.py:643-726]()

### Character Prediction and Confirmation
When continuing a story, the AI can predict if new characters are needed.
- If `enable_auto_characters` is true and new characters are detected, the API sends a `character_confirmation_required` SSE event [backend/app/api/outlines.py:1649-1658]().
- The frontend `Outline.tsx` component intercepts this and shows a modal for the user to approve or edit the new characters before proceeding [frontend/src/pages/Outline.tsx:1717-1854]().

---

## Outline Expansion (One-to-Many)

This system allows a single outline (an arc) to be broken down into detailed chapter plans.

### Expansion Logic Flow

```mermaid
graph TD
    A["OutlineExpansionRequest"] --> B["PlotExpansionService.analyze_outline_for_chapters"]
    B --> C["Generate ChapterPlanItems (JSON)"]
    C --> D["SSE Stream to Frontend"]
    D --> E["User Reviews Plans in ExpansionPlanEditor"]
    E --> F["POST /create-chapters-from-plans"]
    F --> G["Database: Create Chapter records"]
```

**Key Entities**:
- `PlotExpansionService`: Orchestrates the AI calls to split plot points into scenes and chapters [backend/app/api/outlines.py:33]().
- `ChapterPlanItem`: Contains `plot_summary`, `key_events`, `character_focus`, and `scenes` [backend/app/schemas/outline.py:81-93]().

**Sources**: [backend/app/api/outlines.py:2013-2162](), [backend/app/schemas/outline.py:81-113]()

---

## Code Mapping: Natural Language to Code Entity

This diagram bridges user actions in the UI to specific backend logic and data models.

```mermaid
graph LR
    subgraph "User_Action_Space"
        UA1["Generate_Outlines_Button"]
        UA2["Expand_Icon_on_Card"]
        UA3["Drag_and_Drop_Reorder"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        CE1["ssePost_utility"]
        CE2["outline_router.generate_outline_stream"]
        CE3["PlotExpansionService"]
        CE4["outline_router.reorder_outlines"]
        CE5["Outline_Model"]
        CE6["ChapterPlanItem_Schema"]
    end

    UA1 -- "calls" --> CE1
    CE1 -- "POST /generate-stream" --> CE2
    UA2 -- "triggers" --> CE3
    CE3 -- "returns" --> CE6
    UA3 -- "PUT /reorder" --> CE4
    CE2 -- "writes_to" --> CE5
    CE4 -- "updates" --> CE5
```

**Sources**: [frontend/src/pages/Outline.tsx:210-308](), [backend/app/api/outlines.py:1944-2010](), [backend/app/api/outlines.py:2013-2162](), [backend/app/models/outline.py:10-23]()

---

## Reordering Logic

Outlines can be reordered via `PUT /outlines/reorder`. The backend takes a list of IDs in the desired order and updates the `order_index` for each. In **one-to-one mode**, it also updates the `chapter_number` of the corresponding chapters to ensure the narrative sequence remains synchronized [backend/app/api/outlines.py:1137-1202]().

```mermaid
sequenceDiagram
    participant FE as "Frontend (Outline.tsx)"
    participant BE as "Backend (outlines.py)"
    participant DB as "PostgreSQL (outlines table)"

    FE->>BE: "PUT /outlines/reorder {outline_ids: [id3, id1, id2]}"
    BE->>DB: "SELECT * FROM outlines WHERE id IN [...]"
    loop "For each ID in new order"
        BE->>DB: "UPDATE outline SET order_index = current_loop_index"
        opt "one-to-one mode"
            BE->>DB: "UPDATE chapter SET chapter_number = current_loop_index"
        end
    end
    BE->>DB: "commit()"
    BE-->>FE: "200 OK"
```

**Sources**: [backend/app/api/outlines.py:1137-1202](), [frontend/src/services/api.ts:325-330]()

---

# Page: Chapter APIs

# Chapter APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/chapters.py
- backend/app/schemas/chapter.py
- backend/app/services/chapter_regenerator.py
- frontend/src/pages/Chapters.tsx
- frontend/src/services/api.ts
- frontend/src/store/hooks.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This page documents the REST API endpoints defined in [backend/app/api/chapters.py:1-63]() for managing chapters in novel projects. These endpoints handle CRUD operations, AI-powered chapter generation with streaming support, batch generation tasks, and the automated plot analysis system.

The chapter system integrates deeply with the `PlotAnalyzer` for memory extraction [backend/app/api/chapters.py:55](), the `ChapterRegenerator` for partial rewriting [backend/app/api/chapters.py:58](), and various context builders for one-to-one or one-to-many outline modes [backend/app/api/chapters.py:14-17]().

**Sources:** [backend/app/api/chapters.py:1-63]()

---

## API Router Configuration

The chapter API is mounted at the `/chapters` prefix [backend/app/api/chapters.py:63](). It utilizes a per-user global database write lock `db_write_locks` to protect SQLite concurrent write operations during intensive tasks like batch generation [backend/app/api/chapters.py:66-75]().

```python
router = APIRouter(prefix="/chapters", tags=["章节管理"])
db_write_locks: dict[str, Lock] = {}
```

**Sources:** [backend/app/api/chapters.py:62-75]()

---

## Endpoint Overview

### API Endpoints Summary

| HTTP Method | Endpoint Path | Purpose | Response Model |
|------------|---------------|---------|----------------|
| POST | `/chapters` | Create new chapter | `ChapterResponse` |
| GET | `/chapters/project/{project_id}` | List chapters with outline info | `ChapterListResponse` |
| GET | `/chapters/{chapter_id}` | Get single chapter details | `ChapterResponse` |
| PUT | `/chapters/{chapter_id}` | Update content/expansion plan | `ChapterResponse` |
| DELETE | `/chapters/{chapter_id}` | Delete chapter & update word count | `{"message": str}` |
| POST | `/chapters/{chapter_id}/generate-stream` | AI generate chapter (SSE) | `SSEResponse` |
| POST | `/chapters/batch-generate` | Start batch generation task | `BatchGenerateResponse` |
| POST | `/chapters/{chapter_id}/analyze` | Trigger plot analysis | `AnalysisTaskStatusResponse` |
| POST | `/chapters/{chapter_id}/regenerate-partial` | Partial text rewriting (SSE) | `SSEResponse` |

**Sources:** [backend/app/api/chapters.py:78-103](), [backend/app/api/chapters.py:106-170](), [backend/app/api/chapters.py:251-305](), [backend/app/api/chapters.py:510-750](), [backend/app/api/chapters.py:1350-1450]()

---

## CRUD Operations

### Create Chapter
**Endpoint:** `POST /chapters`
Creates a new chapter record. It automatically calculates `word_count` and increments the project's `current_words` counter [backend/app/api/chapters.py:89-99]().

### List Project Chapters
**Endpoint:** `GET /chapters/project/{project_id}`
Retrieves all chapters ordered by `chapter_number`. This endpoint performs a manual join-like operation by mapping `Outline` titles and order indices to the chapter objects [backend/app/api/chapters.py:131-168]().

### Update Chapter and Expansion Plan
**Endpoint:** `PUT /chapters/{chapter_id}`
Updates chapter metadata or content. If the `content` is updated, it recalculates the word count delta and updates the `Project.current_words` accordingly [backend/app/api/chapters.py:270-282](). This endpoint also handles updating the `expansion_plan` JSON field [backend/app/api/chapters.py:285-288]().

**Sources:** [backend/app/api/chapters.py:78-103](), [backend/app/api/chapters.py:106-170](), [backend/app/api/chapters.py:251-305]()

---

## AI Generation Architecture

### Diagram: Chapter Generation System Mapping

This diagram associates the natural language concepts of "Chapter Writing" with the specific backend service entities and frontend components.

```mermaid
graph LR
    subgraph "Frontend Space (React)"
        UI["Chapters.tsx"]
        Editor["ExpansionPlanEditor.tsx"]
        Reader["ChapterReader.tsx"]
    end

    subgraph "Code Entity Space (FastAPI/Services)"
        API["api/chapters.py"]
        Ctx1["OneToOneContextBuilder"]
        Ctx2["OneToManyContextBuilder"]
        AI["AIService"]
        Regen["ChapterRegenerator"]
    end

    subgraph "Data Space (SQL/Chroma)"
        DB[("SQLite: Chapter Table")]
        Mem[("ChromaDB: StoryMemory")]
    end

    UI -- "POST /generate-stream" --> API
    Editor -- "PUT /chapters/{id}" --> API
    API -- "build_context()" --> Ctx2
    Ctx2 -- "query_memory()" --> Mem
    API -- "generate_text_stream()" --> AI
    AI -- "UPDATE" --> DB
```

**Sources:** [backend/app/api/chapters.py:14-17](), [frontend/src/pages/Chapters.tsx:48-115](), [backend/app/services/chapter_regenerator.py:15-21]()

---

## Sequential Generation and Context

The system utilizes `OneToManyContextBuilder` or `OneToOneContextBuilder` to assemble the prompt based on the project's `outline_mode` [backend/app/api/chapters.py:14-17]().

### Context Strategy
The context building process involves:
1.  **Project Info:** Theme, genre, and world-building rules [backend/app/api/chapters.py:560-565]().
2.  **Character Profiles:** Detailed traits and relationships [backend/app/api/chapters.py:568-575]().
3.  **Story Memory:** Semantic retrieval of past events from `ChromaDB` via `memory_service` [backend/app/api/chapters.py:56]().
4.  **Expansion Plan:** If the chapter has a detailed plan (scenes, events), it is parsed from JSON and prioritized in the prompt [backend/app/schemas/chapter.py:176-185]().

**Sources:** [backend/app/api/chapters.py:510-650](), [backend/app/schemas/chapter.py:112-124]()

---

## Plot Analysis System

Every generated chapter can be analyzed to update the "Story Memory."

### Analysis Workflow
1.  **Trigger:** User clicks "Analyze" or it's triggered automatically after generation [frontend/src/pages/Chapters.tsx:105]().
2.  **Task Creation:** An `AnalysisTask` is created in the DB with status `pending` [backend/app/api/chapters.py:1225-1235]().
3.  **Background Processing:** `PlotAnalyzer.analyze_chapter` is called via `BackgroundTasks` [backend/app/api/chapters.py:1247]().
4.  **Memory Extraction:** The analyzer extracts key plot points and character status changes.
5.  **Storage:** Data is saved to `PlotAnalysis` (SQL) and `StoryMemory` (Vector DB) [backend/app/api/chapters.py:27]().

**Sources:** [backend/app/api/chapters.py:1210-1255](), [frontend/src/pages/Chapters.tsx:69-75]()

---

## Batch Generation

The batch generation system allows generating up to 20 chapters sequentially [backend/app/schemas/chapter.py:129]().

### Implementation Logic

```mermaid
flowchart TD
    Start["POST /batch-generate"] --> Lock["Acquire db_write_lock"]
    Lock --> Task["Create BatchGenerationTask (SQL)"]
    Task --> Loop["For each chapter in range"]
    Loop --> Gen["Generate content via AIService"]
    Gen --> Save["Save Chapter & Update Project Word Count"]
    Save --> Analyze["Optional: Trigger Background Analysis"]
    Analyze --> Next{"More chapters?"}
    Next -->|Yes| Loop
    Next -->|No| Finish["Set task status = completed"]
    Finish --> Unlock["Release Lock"]
```

**Sources:** [backend/app/api/chapters.py:1350-1450](), [backend/app/schemas/chapter.py:126-142]()

---

## Partial Regeneration

Users can highlight text in the frontend and request a partial rewrite [frontend/src/pages/Chapters.tsx:89-95]().

**Endpoint:** `POST /chapters/{chapter_id}/regenerate-partial`

-   **Input:** Original text, selected text, and a rewrite instruction (e.g., "make it more dramatic") [backend/app/schemas/chapter.py:46]().
-   **Service:** `ChapterRegenerator.regenerate_with_feedback` processes the request using the surrounding text as context [backend/app/services/chapter_regenerator.py:22-46]().
-   **Streaming:** Returns an SSE stream of the new text segment [backend/app/api/chapters.py:1650-1700]().

**Sources:** [backend/app/api/chapters.py:1634-1710](), [backend/app/services/chapter_regenerator.py:22-108]()

---

## Frontend Integration

The `Chapters.tsx` page manages the UI for these APIs [frontend/src/pages/Chapters.tsx:49]().

### Key Components
-   **SSELoadingOverlay:** Displays real-time progress for batch generation or long single-chapter tasks [frontend/src/pages/Chapters.tsx:13]().
-   **ExpansionPlanEditor:** A modal for editing the `expansion_plan` JSON structure before generation [frontend/src/pages/Chapters.tsx:12]().
-   **useChapterSync:** A custom hook that wraps `chapterApi` calls and synchronizes the local Zustand store [frontend/src/store/hooks.ts:228-255]().

**Sources:** [frontend/src/pages/Chapters.tsx:1-17](), [frontend/src/store/hooks.ts:228-260]()

---

# Page: Character and Relationship APIs

# Character and Relationship APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/careers.py
- backend/app/api/characters.py
- backend/app/api/organizations.py
- backend/app/api/relationships.py
- backend/app/api/wizard_stream.py
- backend/app/services/auto_character_service.py
- backend/app/services/auto_organization_service.py
- frontend/package-lock.json
- frontend/pnpm-lock.yaml
- frontend/src/pages/Careers.tsx
- frontend/src/pages/RelationshipGraph.tsx
- frontend/src/pages/Relationships.tsx

</details>



This page documents the Character and Relationship APIs, covering character CRUD operations, organization management, relationship tracking, career systems, and auto-character introduction services. These APIs manage the complex social ecosystem of a novel project, including individual actors, hierarchical organizations, and professional progression.

## Overview

The character management system is split into four primary functional areas:

| Area | Purpose | Key File |
|------|---------|----------|
| **Character Management** | Core CRUD for individual and organizational entities. | [backend/app/api/characters.py]() |
| **Relationship Tracking** | Interpersonal connections, intimacy levels, and graph data. | [backend/app/api/relationships.py]() |
| **Organization Hierarchy** | Managing memberships, ranks, and organizational attributes. | [backend/app/api/organizations.py]() |
| **Career System** | Professional stages, requirements, and character progression. | [backend/app/api/careers.py]() |

Characters are unified entities in the database; an organization is a `Character` record with `is_organization=True`, linked to specialized details in the `Organization` table.

Sources: [backend/app/api/characters.py:11-14](), [backend/app/api/organizations.py:11-13](), [backend/app/api/careers.py:11-12]()

---

## Character CRUD and AI Generation

### Data Flow: Character Enrichment
When fetching characters, the backend enriches the base model with relationship summaries, career IDs, and organizational details.

```mermaid
graph TD
    A["GET /api/characters"] --> B["verify_project_access"]
    B --> C["Query Character Table"]
    C --> D["_build_relationships_summary"]
    C --> E["_build_org_members_summary (if org)"]
    C --> G["Query Career Info"]
    D --> F["Query CharacterRelationship"]
    E --> H["Query Organization & Members"]
    F --> I["Enriched CharacterResponse"]
    H --> I
    G --> I
```

**Key Implementation Details:**
- **Relationship Summary**: `_build_relationships_summary` constructs a human-readable string (e.g., "与张三：朋友；与李四：敌人") by querying the `CharacterRelationship` table. [backend/app/api/characters.py:35-81]()
- **Career Integration**: Characters link to a `main_career_id` and `main_career_stage`, allowing the system to track power progression. [backend/app/api/characters.py:175-177]()
- **Organization Summary**: `_build_org_members_summary` returns a JSON string array of members and their positions. [backend/app/api/characters.py:84-118]()

### AI-Assisted Generation
Characters can be generated via a streaming SSE endpoint that supports Model Context Protocol (MCP) for external knowledge retrieval.

- **Endpoint**: `POST /api/characters/generate-stream`
- **Implementation**: Uses `AIService` on the backend to stream character profiles. The frontend handles this via a fetch-based reader to process JSON chunks. [backend/app/api/characters.py:252-308](), [frontend/src/pages/Characters.tsx:189-215]()

Sources: [backend/app/api/characters.py:121-195](), [backend/app/api/characters.py:252-308]()

---

## Relationship and Graph Visualization

The relationship system tracks bidirectional links between characters with metadata like `intimacy_level` and `status`.

### Relationship Graph Data Structure
The API provides a specialized graph endpoint for visual mapping (used by `RelationshipGraph.tsx`).

```mermaid
classDiagram
    class RelationshipGraphData {
        nodes: RelationshipGraphNode[]
        links: RelationshipGraphLink[]
    }
    class RelationshipGraphNode {
        id: string
        name: string
        type: string
        role_type: string
        avatar: string
    }
    class RelationshipGraphLink {
        source: string
        target: string
        relationship: string
        intimacy: number
        status: string
    }
```

**Data Aggregation Logic:**
1. Fetches all `Character` records as nodes. [backend/app/api/relationships.py:95-110]()
2. Fetches `CharacterRelationship` records as interpersonal links. [backend/app/api/relationships.py:112-129]()
3. Fetches `OrganizationMember` records and converts them into "Organization -> Member" links. [backend/app/api/relationships.py:132-152]()

Sources: [backend/app/api/relationships.py:77-158](), [frontend/src/pages/RelationshipGraph.tsx:27-46]()

---

## Career System

The Career system allows for complex professional progression, defining stages and requirements for characters.

- **Career Types**: Divided into `main` (primary path) and `sub` (secondary skills). [backend/app/api/careers.py:88-91]()
- **Stage Management**: Each career has multiple `stages` stored as JSON, including `level`, `name`, and `description`. [backend/app/api/careers.py:67-77]()
- **AI Generation**: Supports incremental generation of a career system based on project theme and existing careers. [backend/app/api/careers.py:160-210]()

Sources: [backend/app/api/careers.py:37-97](), [frontend/src/pages/Careers.tsx:11-30]()

---

## Auto-Character and Organization Services

The `AutoCharacterService` and `AutoOrganizationService` are triggered during outline expansion to ensure all characters or groups mentioned in the plot exist in the database.

- **Character Matching**: Automatically matches AI-suggested characters to existing database records by name. [backend/app/services/auto_character_service.py:156-174]()
- **Career Validation**: When creating characters automatically, the service ensures the `main_career_stage` does not exceed the career's `max_stage`. [backend/app/services/auto_character_service.py:168-171]()
- **Organization Creation**: Creates both a `Character` record (as the entity) and an `Organization` record (for metadata). [backend/app/services/auto_organization_service.py:122-154]()

Sources: [backend/app/services/auto_character_service.py:17-40](), [backend/app/services/auto_organization_service.py:113-154]()

---

## Organization and Membership

Organizations represent collective entities. They are managed through a dedicated router that handles both the entity's attributes and its membership list.

### Organization Entity Architecture

```mermaid
graph LR
    subgraph "Character Space"
        C["Character (is_organization=True)"]
    end
    subgraph "Organization Space"
        O["Organization Table"]
        M["OrganizationMember Table"]
    end
    C --- O
    O --- M
    M --- C2["Character (Member)"]
```

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/organizations/project/{id}` | Lists all organizations with member counts and power levels. [backend/app/api/organizations.py:47-90]() |
| `POST` | `/api/organizations/{id}/members` | Adds a character to an organization with a specific `position`. [backend/app/api/organizations.py:231-274]() |
| `PUT` | `/api/organizations/members/{id}` | Updates member loyalty, contribution, or status. [backend/app/api/organizations.py:313-345]() |

Sources: [backend/app/api/organizations.py:115-156](), [frontend/src/pages/Relationships.tsx:199-207]()

---

## Relationship Types and Categories

The system supports categorized relationship types which influence visual representation and AI generation.

| Category | UI Color (Frontend) | Example Types |
|----------|---------------------|---------------|
| `family` | Magenta | Parent, Sibling |
| `social` | Blue | Friend, Acquaintance |
| `hostile`| Red | Rival, Enemy |
| `professional` | Cyan | Colleague, Mentor |

Sources: [frontend/src/pages/Relationships.tsx:199-207](), [frontend/src/pages/RelationshipGraph.tsx:105-115]()

---

# Page: Project APIs

# Project APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- backend/app/api/projects.py
- backend/app/schemas/import_export.py
- backend/app/services/import_export_service.py
- backend/requirements.txt
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



This page documents the REST API endpoints for project management, including CRUD operations, export/import functionality, data validation, and the specialized "Book Import" (拆书) system. These endpoints handle the core project entity lifecycle and bulk data ingestion.

For project creation using AI wizards, see [Wizard Stream APIs](#8.1). For project-related content like outlines, chapters, and characters, see [Outline APIs](#8.2), [Chapter APIs](#8.3), and [Character and Relationship APIs](#8.4).

---

## Overview

The Project APIs provide endpoints for managing novel projects, which serve as the top-level container for all content (world-building, characters, outlines, chapters). Each project includes metadata (title, theme, genre), status tracking (planning, writing, revising, completed), word count statistics, and configuration (outline mode, narrative perspective).

The system also includes a sophisticated **Book Import Service** (`BookImportService`) that allows users to upload existing TXT files. It uses a rule-based parser (`TxtParserService`) to split text into chapters and an AI-driven pipeline to reconstruct project metadata, world-building, and character systems from the imported text.

**API Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (UI/Concepts)"
        UI_Project["Project Dashboard"]
        UI_Import["Book Import (拆书)"]
        UI_Export["JSON Export/Import"]
    end

    subgraph "Code Entity Space (Backend/Frontend)"
        Router_Proj["backend/app/api/projects.py"]
        Router_Import["backend/app/api/book_import.py"]
        Service_Import["BookImportService<br/>(backend/app/services/book_import_service.py)"]
        Service_Parser["TxtParserService<br/>(backend/app/services/txt_parser_service.py)"]
        Model_Project["Project Model<br/>(backend/app/models/project.py)"]
        Export_Service["ImportExportService<br/>(backend/app/services/import_export_service.py)"]
    end

    UI_Project --> Router_Proj
    UI_Import --> Router_Import
    Router_Import --> Service_Import
    Service_Import --> Service_Parser
    Router_Proj --> Export_Service
    Export_Service --> Model_Project
```

**Sources**: [backend/app/api/projects.py:42](), [backend/app/api/book_import.py:23](), [backend/app/services/book_import_service.py:82](), [backend/app/services/import_export_service.py:41]()

---

## CRUD Operations

### List Projects
Retrieves all projects belonging to the authenticated user, ordered by most recently updated.

**Endpoint**: `GET /api/projects`
**Frontend API**: `projectApi.getProjects()` [frontend/src/services/api.ts:242]()

**Implementation**:
The backend uses `select(Project).where(Project.user_id == user_id)` to ensure strict data isolation. It returns a `ProjectListResponse` containing the total count and a list of project objects.
[backend/app/api/projects.py:79-111]()

### Create Project
Creates a new project for the authenticated user.

**Endpoint**: `POST /api/projects`
**Frontend API**: `projectApi.createProject(data: ProjectCreate)` [frontend/src/services/api.ts:246]()

**Data Model**:
- `title`: Required string.
- `outline_mode`: `'one-to-one'` or `'one-to-many'`. Default is `'one-to-many'`.
[frontend/src/types/index.ts:183-196]()

### Update & Delete Project
Standard lifecycle operations. Deleting a project triggers a cascade of deletions for all associated chapters, outlines, characters, and AI analysis history.
[backend/app/api/projects.py:156-215]()

---

## Project Export & Import

The `ImportExportService` handles full project backups in JSON format. This is distinct from the "Book Import" feature as it preserves all AI-generated metadata, writing styles, and career systems.

**Export Options**:
Users can choose to include or exclude specific modules via the `ExportOptions` schema:
- Generation History (`include_generation_history`)
- Writing Styles (`include_writing_styles`)
- Career Systems (`include_careers`)
- Story Memories (`include_memories`)
- Plot Analysis (`include_plot_analysis`)
[backend/app/schemas/import_export.py:7-14]()

**Data Flow for Export**:
1. `ImportExportService.export_project` verifies the existence of the `Project` record [backend/app/services/import_export_service.py:75-78]().
2. It sequentially executes private methods to gather associated entities:
   - `_export_chapters`: Captures chapter content, word counts, and expansion plans [backend/app/services/import_export_service.py:186-187]().
   - `_export_characters`: Exports character profiles and organizational metadata [backend/app/services/import_export_service.py:106-107]().
   - `_export_careers`: Includes the professional/power systems and character progression [backend/app/services/import_export_service.py:138-144]().
3. It bundles all data into a `ProjectExportData` object (current version 1.1.0) [backend/app/services/import_export_service.py:163-180]().

---

## Book Import (拆书) System

The "Book Import" system allows users to bootstrap a project from a raw TXT file. It follows a multi-stage pipeline: **Upload -> Parse -> Preview -> AI Reconstruction**.

**System Data Flow**

```mermaid
sequenceDiagram
    participant FE as "BookImport.tsx"
    participant API as "api/book_import.py"
    participant Service as "BookImportService"
    participant Parser as "TxtParserService"
    participant AI as "AIService"

    FE->>API: POST /tasks (Upload TXT)
    API->>Service: create_task()
    Service->>Parser: decode_bytes() & split_chapters()
    Parser-->>Service: List of Chapters
    Service-->>FE: task_id (Status: pending)

    Note over FE, Service: FE polls /tasks/{id} until status="completed"

    FE->>API: GET /tasks/{id}/preview
    API-->>FE: ProjectSuggestion + Chapters + Outlines

    FE->>API: POST /tasks/{id}/apply-stream (SSE)
    Service->>AI: Generate World-building
    AI-->>FE: SSE: progress (25%)
    Service->>AI: Generate Careers
    AI-->>FE: SSE: progress (50%)
    Service->>AI: Generate Characters
    AI-->>FE: SSE: progress (100%)
    Service-->>FE: SSE: result (project_id)
```

### 1. TXT Parsing (`TxtParserService`)
The parser uses a "Rule-First" approach:
- **Encoding**: Attempts `utf-8`, `gb18030`, `gbk` before falling back to `utf-8(ignore)`. [backend/app/services/txt_parser_service.py:21-37]()
- **Chapter Splitting**: Uses `STRONG_CHAPTER_PATTERNS` (e.g., `第...章`, `Chapter \d`) to identify boundaries. [backend/app/services/txt_parser_service.py:15-19]()
- **Fallback**: If no headings are found, it performs a fixed-window split (3000-5000 characters) at punctuation boundaries. [backend/app/services/txt_parser_service.py:135-168]()

### 2. Task Management
Import tasks are managed in-memory within the `BookImportService`.
- **Create Task**: `POST /api/book-import/tasks`. [backend/app/api/book_import.py:29-64]()
- **Cancel Task**: `DELETE /api/book-import/tasks/{task_id}`. [backend/app/api/book_import.py:104-110]()

### 3. AI Reconstruction (SSE Apply)
When a user "applies" an import, the system doesn't just save text; it uses SSE (`apply_book_import_stream`) to provide real-time feedback while AI analyzes the text to rebuild the project structure.
- **World-building**: AI infers time period, location, and rules from the first 10 chapters.
- **Career System**: AI extracts power levels or professional systems.
- **Character Extraction**: AI identifies main characters and their relationships.
[backend/app/services/book_import_service.py:199-230](), [backend/app/api/book_import.py:113-187]()

---

## Project Statistics

Project statistics are primarily handled via the `ProjectResponse` schema, which includes calculated fields.

| Field | Source / Implementation |
| :--- | :--- |
| `current_words` | Sum of `word_count` from all chapters in the project. [frontend/src/types/index.ts:163]() |
| `chapter_count` | Count of `Chapter` records associated with the project ID. [frontend/src/types/index.ts:172]() |
| `character_count` | Count of `Character` records associated with the project ID. [frontend/src/types/index.ts:174]() |

The `ProjectList` component on the frontend provides a formatting utility `formatWordCount` to display these statistics in a human-readable format (e.g., "3.5W" for 35,000 words) [frontend/src/pages/ProjectList.tsx:30-43]().

**Sources**:
- `backend/app/api/projects.py` (CRUD & Export endpoints)
- `backend/app/api/book_import.py` (Import task endpoints)
- `backend/app/services/import_export_service.py` (JSON data handling)
- `backend/app/services/book_import_service.py` (TXT to Project pipeline)
- `backend/app/services/txt_parser_service.py` (Text processing logic)
- `backend/app/schemas/import_export.py` (Data transfer objects)
- `frontend/src/services/api.ts` (Frontend client methods)
- `frontend/src/types/index.ts` (Data structures)
- `frontend/src/pages/ProjectList.tsx` (UI display logic)

---

# Page: Settings and Configuration APIs

# Settings and Configuration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/settings.py
- backend/app/models/settings.py
- backend/app/schemas/settings.py
- frontend/src/pages/Settings.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This page documents the REST API endpoints for managing user settings, AI provider configurations, and system-level SMTP settings. The Settings APIs enable users to configure AI service credentials (OpenAI, Gemini, Claude), manage multiple API key presets for rapid switching, discover available models, and test connections. It also covers administrative configuration for email services and specific preferences like chapter analysis presets.

For backend implementation details of AI providers, see [AI Provider Configuration](#5.4). For the frontend implementation, see [Settings Interface](#6.8).

---

## Data Models

### Settings Model

The `Settings` model stores the active AI and image generation configuration for a user. Each user has one active settings record. If no record exists, the system dynamically generates one from `.env` defaults [backend/app/api/settings.py:168-179]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string (UUID) | Unique identifier [backend/app/models/settings.py:12]() |
| `user_id` | string | Owner user ID for multi-user isolation [backend/app/models/settings.py:13]() |
| `api_provider` | string | AI provider: `openai`, `gemini`, or `anthropic` [backend/app/models/settings.py:14]() |
| `api_key` | string | API key for the provider [backend/app/models/settings.py:15]() |
| `api_base_url` | string | Custom API base URL (optional) [backend/app/models/settings.py:16]() |
| `llm_model` | string | Model identifier (e.g., `gpt-4o`) [backend/app/models/settings.py:17]() |
| `temperature` | float | Sampling temperature (0.0-2.0) [backend/app/models/settings.py:18]() |
| `max_tokens` | int | Maximum tokens per generation [backend/app/models/settings.py:19]() |
| `system_prompt` | string | Global system prompt applied to all AI calls [backend/app/models/settings.py:20]() |
| `cover_enabled` | boolean | Whether AI cover generation is enabled [backend/app/models/settings.py:27]() |
| `cover_api_provider`| string | Provider for image generation (e.g., `dalle`) [backend/app/models/settings.py:23]() |
| `preferences` | string (JSON) | Additional user preferences (includes preset IDs) [backend/app/models/settings.py:44]() |

**Sources:** [frontend/src/types/index.ts:74-92](), [backend/app/schemas/settings.py:7-24](), [backend/app/models/settings.py:8-53]()

### API Key Preset Model

The `APIKeyPreset` model allows users to save named configurations for quick switching. These are stored within the `preferences` JSON field in the database and managed via specific preset logic in the API layer [backend/app/api/settings.py:56-72]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string (UUID) | Unique identifier [backend/app/schemas/settings.py:106]() |
| `name` | string | User-friendly preset name [backend/app/schemas/settings.py:107]() |
| `description` | string | Optional preset description [backend/app/schemas/settings.py:108]() |
| `is_active` | boolean | Whether this preset matches current active settings [backend/app/schemas/settings.py:109]() |
| `config` | APIKeyPresetConfig | Configuration object (Provider, Key, Model, etc.) [backend/app/schemas/settings.py:111]() |

**Sources:** [frontend/src/types/index.ts:111-146](), [backend/app/schemas/settings.py:89-112]()

---

## Settings CRUD Operations

### Get Current Settings
Retrieves active settings. If the user has never saved settings, the backend reads from `.env` via `read_env_defaults` [backend/app/api/settings.py:44-53]() and creates a record for the user [backend/app/api/settings.py:170-178]().

**Endpoint:** `GET /api/settings`
**Response:** `Settings` object [frontend/src/services/api.ts:223]()

### Save/Update Settings
Updates the user's active configuration.
**Endpoint:** `POST /api/settings` or `PUT /api/settings` [frontend/src/services/api.ts:225-230]()
**Note:** Saving settings triggers a check for MCP (Model Context Protocol) plugins. If the provider, base URL, or model changes, the frontend clears the `mcp_verified_config` cache to force re-validation [frontend/src/pages/Settings.tsx:135-180]().

### Delete Settings
Reverts the user to system defaults by deleting their specific settings record.
**Endpoint:** `DELETE /api/settings` [frontend/src/services/api.ts:231]()

**Sources:** [frontend/src/services/api.ts:222-231](), [backend/app/api/settings.py:162-192]()

---

## Model Discovery and Testing

### Get Available Models
Fetches a list of models supported by the provider using the provided credentials.
**Endpoint:** `GET /api/settings/models`
**Query Params:** `api_key`, `api_base_url`, `provider`
**Implementation:** Calls `AIService.get_available_models` to fetch real-time data from the LLM provider [frontend/src/services/api.ts:232-233]().

### Test API Connection
Validates credentials by performing a lightweight "ping" to the AI provider.
**Endpoint:** `POST /api/settings/test`
**Response:** Includes `success`, `response_time_ms`, and `response_preview` [frontend/src/pages/Settings.tsx:28-36]().

### Test Cover API
Validates image generation settings (e.g., DALL-E).
**Endpoint:** `POST /api/settings/cover/test`
**Implementation:** Routes through `cover_generation_service.test_cover_settings` [backend/app/api/settings.py:195-209]().

---

## API Key Preset Management

The system supports a workflow for managing multiple configurations stored within the user's `preferences` field.

### Preset Workflow Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant API as "settingsApi (frontend)"
    participant DB as "PostgreSQL (settings.preferences)"
    participant AI as "AI Provider"

    User->>API: "List Presets (GET /settings/presets)"
    API->>DB: "SELECT preferences FROM settings WHERE user_id = ?"
    DB-->>User: "Return Parsed JSON List"

    User->>API: "Test Preset (POST /presets/{id}/test)"
    API->>AI: "Validate config credentials"
    AI-->>User: "Success/Failure Result"

    User->>API: "Activate Preset (POST /presets/{id}/activate)"
    API->>DB: "UPDATE settings SET (api_key, model, etc) FROM preset.config"
    DB-->>User: "Settings Updated"
```

**Sources:** [frontend/src/services/api.ts:241-274](), [backend/app/api/settings.py:270-350]()

### Chapter Analysis Preset
A specialized setting allows users to designate a specific API preset for chapter content analysis (PlotAnalyzer), separate from the primary writing model [backend/app/api/settings.py:75-78]().
**Endpoint:** `POST /api/settings/presets/chapter-analysis` [frontend/src/services/api.ts:276-277]()

---

## Administrative & SMTP Configuration

System-level email settings are managed by administrators and stored on the admin's settings record [backend/app/api/settings.py:117-147]().

### SMTP Management
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/settings/smtp` | `GET` | Get system SMTP config (Admin only) [backend/app/api/settings.py:388]() |
| `/api/settings/smtp` | `PUT` | Update SMTP config (Admin only) [backend/app/api/settings.py:410]() |
| `/api/settings/smtp/test` | `POST` | Send test email via `email_service` [backend/app/api/settings.py:433]() |

**Sources:** [backend/app/api/settings.py:388-460](), [backend/app/schemas/settings.py:46-86]()

---

## Implementation Architecture

The following diagram bridges the frontend UI state to the backend service logic.

```mermaid
graph TD
    subgraph "Frontend: SettingsPage.tsx"
        UI_State["React State: presets, activePresetId"]
        Form_Hooks["AntD Form.useForm()"]
        Event_Bus["eventBus.emit(EventNames.SETTINGS_UPDATED)"]
    end

    subgraph "Backend: settings.py"
        Route_Get["get_settings()"]
        Route_Test["test_api_connection()"]
        Dep_User["get_user_ai_service()"]
    end

    subgraph "Service Layer"
        AIService["AIService (LLM Abstraction)"]
        CoverService["cover_generation_service"]
        EmailService["email_service (SMTP)"]
    end

    UI_State -->|settingsApi.getPresets()| Route_Get
    Form_Hooks -->|settingsApi.testApi()| Route_Test
    Route_Test --> AIService
    Dep_User -->|create_user_ai_service_with_mcp| AIService
    Route_Get -->|Read Defaults| read_env_defaults["read_env_defaults()"]
    Event_Bus -.->|Trigger Refresh| UI_State
```

**Key Code Entities:**
- `get_user_ai_service`: FastAPI dependency that retrieves the `Settings` model for the current user and instantiates an `AIService` [backend/app/api/settings.py:150-160]().
- `create_user_ai_service_with_mcp`: Factory function that checks for enabled `MCPPlugin` records in the database and injects them into the AI service if present [backend/app/api/settings.py:181-197]().
- `settingsApi`: Frontend axios wrapper located in `frontend/src/services/api.ts` [frontend/src/services/api.ts:222-278]().

**Sources:** [backend/app/api/settings.py:150-197](), [frontend/src/services/api.ts:222-278](), [frontend/src/pages/Settings.tsx:13-128]()

---

# Page: Inspiration APIs

# Inspiration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/inspiration.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This document describes the Inspiration Mode APIs, which provide step-by-step AI-guided project creation through conversational interaction. These endpoints generate contextual options at each stage of project setup (title, description, theme, genre) and support intelligent auto-completion of missing information.

For the frontend implementation of Inspiration Mode, see [6.4 Wizard and Inspiration Interfaces](). For the streaming wizard APIs that handle world-building and batch generation, see [8.1 Wizard Stream APIs]().

**Sources:** [backend/app/api/inspiration.py:1-16](), [backend/app/api/inspiration.py:70-76]()

---

## API Overview

The Inspiration API provides two primary endpoints for interactive project creation defined in the `inspiration` router:

| Endpoint | Method | Purpose | Retry Support |
|----------|--------|---------|---------------|
| `/api/inspiration/generate-options` | POST | Generate AI-suggested options for current step | Yes (3 attempts) |
| `/api/inspiration/quick-generate` | POST | Auto-complete all missing project fields | No |

Both endpoints use the user's configured AI service settings (via `get_user_ai_service` dependency) and support custom prompt templates through `PromptService`.

**Sources:** [backend/app/api/inspiration.py:14-15](), [backend/app/api/inspiration.py:70-76](), [backend/app/api/inspiration.py:225-230]()

---

## Endpoint: Generate Options

### Request Flow

The following diagram illustrates the interaction between the frontend `Inspiration.tsx` component and the backend `inspiration.py` logic.

```mermaid
sequenceDiagram
    participant Client as "frontend/src/pages/Inspiration.tsx"
    participant API as "backend/app/api/inspiration.py"
    participant Validator as "validate_options_response"
    participant AIService as "backend/app/services/ai_service.py"
    participant PromptService as "backend/app/services/prompt_service.py"
    
    Client->>API: POST /generate-options (step, context)
    
    loop "Retry up to 3 times (max_retries)"
        API->>PromptService: get_template(system_key/user_key, user_id, db)
        PromptService-->>API: Template string
        
        API->>API: Format with context (initial_idea, title, etc.)
        Note over API: Uses TEMPERATURE_SETTINGS[step]
        
        API->>AIService: generate_text_stream(prompt, system_prompt, temperature)
        AIService-->>API: accumulated_text (JSON string)
        
        API->>AIService: _clean_json_response(content)
        AIService-->>API: Sanitized JSON
        
        API->>API: json.loads() (via loads_json)
        
        API->>Validator: validate_options_response(result, step)
        
        alt "Validation Success"
            Validator-->>API: (True, "")
            API-->>Client: {"prompt": "...", "options": [...]}
        else "Validation Failed"
            Validator-->>API: (False, error_msg)
            Note over API: Continue retry loop with warning in prompt
        end
    end
    
    alt "All Retries Failed"
        API-->>Client: {"error": "...", "options": ["让AI重新生成", "我自己输入"]}
    end
```

**Sources:** [backend/app/api/inspiration.py:70-222](), [backend/app/api/inspiration.py:27-67](), [backend/app/services/json_helper.py:1-13]()

---

### Request Schema

The request is handled by the `generate_options` function.

```typescript
// frontend/src/services/api.ts
POST /api/inspiration/generate-options
{
    "step": "title" | "description" | "theme" | "genre",
    "context": {
        "initial_idea": "...",
        "title": "...",         
        "description": "...",   
        "theme": "...",         
        "genre": ["..."]        
    }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `step` | string | Yes | Current generation step: `title`, `description`, `theme`, or `genre`. |
| `context` | object | Yes | Previously collected information. `initial_idea` is mapped from user's first input. |

**Sources:** [backend/app/api/inspiration.py:70-95](), [backend/app/api/inspiration.py:132-137]()

---

### Response Schema

#### Success Response
Returned when `validate_options_response` passes.

```json
{
    "prompt": "请从以下书名中选择一个，或自己创作：",
    "options": [
        "星河尽头的守望者",
        "时空裂痕",
        "最后的机械师",
        "虚拟之城",
        "量子迷雾",
        "深空遗产"
    ]
}
```

#### Error Response (After Retries)
Returned if `max_retries` (3) is reached without a valid JSON response.

```json
{
    "error": "AI生成格式错误（缺少options字段），已自动重试3次，请手动重试或自己输入",
    "prompt": "请为【title】提供内容：",
    "options": ["让AI重新生成", "我自己输入"]
}
```

**Sources:** [backend/app/api/inspiration.py:182-203](), [backend/app/api/inspiration.py:27-67]()

---

### Template Mapping

The API uses distinct system and user templates for each step, retrieved via `PromptService.get_template`.

| Step | Template Keys (System, User) | Description |
|------|------------------------------|-------------|
| `title` | `INSPIRATION_TITLE_SYSTEM`, `_USER` | Creative title suggestions. |
| `description` | `INSPIRATION_DESCRIPTION_SYSTEM`, `_USER` | Detailed synopsis based on title. |
| `theme` | `INSPIRATION_THEME_SYSTEM`, `_USER` | Core thematic elements. |
| `genre` | `INSPIRATION_GENRE_SYSTEM`, `_USER` | Concise genre tags (2-10 characters). |

**Sources:** [backend/app/api/inspiration.py:110-115](), [backend/app/api/inspiration.py:128-129]()

---

### Temperature Configuration Strategy

The `TEMPERATURE_SETTINGS` constant defines a **progressive temperature decay** strategy to ensure consistency as the project structure solidifies.

```python
TEMPERATURE_SETTINGS = {
    "title": 0.8,        # High creativity for naming
    "description": 0.65, # Moderate constraints for plot
    "theme": 0.55,       # Higher consistency for themes
    "genre": 0.45        # Low randomness for classification
}
```

**Sources:** [backend/app/api/inspiration.py:19-24](), [backend/app/api/inspiration.py:149-157]()

---

## Validation and Retry Logic

### Validation Rules

The `validate_options_response` function enforces strict requirements to prevent frontend UI breakage.

```mermaid
graph TB
    Input["AI Response JSON"]
    
    Check1{"'options' field exists?"}
    Check2{"Is options a list?"}
    Check3{"3 to 10 items?"}
    Check4{"All items strings?"}
    Check5{"All non-empty?"}
    Check6{"Length < 500 chars?"}
    Check7{"Is 'genre' step?"}
    Check8{"Tags 2-10 chars?"}
    
    Pass["✅ Validation Pass"]
    Fail["❌ Validation Fail<br/>Trigger Retry"]
    
    Input --> Check1
    Check1 -- No --> Fail
    Check1 -- Yes --> Check2
    Check2 -- No --> Fail
    Check2 -- Yes --> Check3
    Check3 -- No --> Fail
    Check3 -- Yes --> Check4
    Check4 -- No --> Fail
    Check4 -- Yes --> Check5
    Check5 -- No --> Fail
    Check5 -- Yes --> Check6
    Check6 -- No --> Fail
    Check6 -- Yes --> Check7
    Check7 -- No --> Pass
    Check7 -- Yes --> Check8
    Check8 -- No --> Fail
    Check8 -- Yes --> Pass
```

**Sources:** [backend/app/api/inspiration.py:27-67]()

---

### JSON Sanitization and Parsing

The system uses `loads_json` from `json_helper.py`, which provides advanced sanitization beyond standard library functions:
*   **Context-aware fixing:** Distinguishes between structural JSON characters and content characters (e.g., Chinese quotes or commas).
*   **Quote Mapping:** Converts various Unicode quotes (`\u201c`, `\u300e`, etc.) to standard ASCII double quotes.
*   **Content Quote Escape:** Automatically escapes double quotes that appear inside string values rather than as delimiters.

**Sources:** [backend/app/services/json_helper.py:16-26](), [backend/app/services/json_helper.py:29-108](), [backend/app/services/json_helper.py:110-259]()

---

## Endpoint: Quick Generate

The `quick_generate` endpoint provides auto-completion for partially filled project data, used when a user wants the AI to "fill in the blanks".

### Field Precedence

The logic ensures that if a user has already provided a field, the AI's suggestion for that specific field is discarded in favor of the user's input.

```python
final_result = {
    "title": data.get("title") or result.get("title", ""),
    "description": data.get("description") or result.get("description", ""),
    "theme": data.get("theme") or result.get("theme", ""),
    "genre": data.get("genre") or result.get("genre", [])
}
```

**Sources:** [backend/app/api/inspiration.py:299-308]()

---

## Implementation Details

### AI Service Dependency
Both endpoints utilize the `get_user_ai_service` dependency, which ensures that the AI provider (OpenAI, Gemini, etc.) and model settings are scoped to the current user's configuration.

**Sources:** [backend/app/api/inspiration.py:10](), [backend/app/api/inspiration.py:75]()

### JSON Cleaning
The system uses `ai_service._clean_json_response` to strip markdown code blocks (e.g., ` ```json ... ``` `) that LLMs often include, followed by `loads_json` for structural repair.

**Sources:** [backend/app/api/inspiration.py:168-170](), [backend/app/api/inspiration.py:294-297]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- frontend/package.json
- frontend/src/components/AppFooter.tsx
- frontend/src/components/ChangelogModal.tsx
- frontend/src/config/version.ts
- frontend/src/services/changelogService.ts
- frontend/src/services/versionService.ts
- frontend/vite.config.ts

</details>



This page provides essential information for developers who want to contribute to, extend, or customize MuMuAINovel. It covers the development environment setup, codebase organization, and common development workflows.

For detailed information on specific development topics:
- Project file and directory organization: see [Project Structure](#9.1)
- Setting up local environment and testing: see [Development Workflow](#9.2)
- Extending AI provider support: see [Adding New AI Providers](#9.3)
- Modifying prompt templates: see [Creating Custom Prompts](#9.4)

## Prerequisites

MuMuAINovel requires the following tools for local development:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Backend runtime [README.md:6-6]() |
| Node.js | 18+ | Frontend build tooling |
| PostgreSQL | 15+ | Production-grade database [README.md:75-75]() |
| Docker | Latest | Containerized deployment and testing [README.md:173-173]() |

Additional requirements:
- At least one AI provider API key (OpenAI, Gemini, or Claude) [README.md:174-174]()
- Basic understanding of FastAPI (Python) and React (TypeScript)

Sources: [README.md:6-9](), [README.md:134-162](), [README.md:173-174]()

## Development Architecture Overview

### Local Development Server Configuration

The diagram below shows how the development servers interact during local development, bridging the user interface to the backend logic.

```mermaid
graph TB
    subgraph "Development_Host"
        subgraph "Frontend_Dev_Server_Vite"
            FrontDev["npm run dev<br/>Port 5173"]
            ViteProxy["Vite Proxy Config<br/>vite.config.ts"]
        end
        
        subgraph "Backend_Dev_Server_Uvicorn"
            BackDev["uvicorn app.main:app<br/>Port 8000"]
            MainApp["FastAPI Instance<br/>app.main:app"]
            APIRoutes["API Routers<br/>/api/*"]
        end
        
        subgraph "Infrastructure"
            Postgres["PostgreSQL DB<br/>mumuai_novel"]
            EnvFile[".env file<br/>API_KEY_PRESETS"]
            LogsDir["logs/app.log<br/>LOG_FILE_PATH"]
        end
        
        Browser["User Browser<br/>localhost:5173"]
    end
    
    Browser -->|"HTTP Requests"| FrontDev
    FrontDev -->|"API Proxy"| ViteProxy
    ViteProxy -->|"Forward to Port 8000"| BackDev
    
    BackDev --> MainApp
    MainApp --> APIRoutes
    MainApp --> Postgres
    
    BackDev -.->|"Reads"| EnvFile
    BackDev -->|"Writes"| LogsDir
```

**Key Points:**
- **Frontend:** Uses Vite for fast development and HMR [frontend/package.json:7-7]().
- **Backend:** Uses FastAPI with Uvicorn. The `.env` file contains critical configurations like `DATABASE_URL` and `OPENAI_API_KEY` [backend/.env.example:28-62]().
- **Proxy:** `vite.config.ts` handles proxying `/api` and `/generated-assets` to the backend to avoid CORS issues during development [frontend/vite.config.ts:42-53]().
- **Database:** Defaults to PostgreSQL for production parity [backend/.env.example:22-25](), though SQLite is supported for simple tests [backend/.env.example:34-34]().

Sources: [frontend/package.json:7-7](), [frontend/vite.config.ts:42-53](), [backend/.env.example:22-63]()

### Development Entry Points

This diagram maps system concepts to specific code entities within the repository.

```mermaid
graph LR
    subgraph "Backend_Code_Entities"
        MainPy["app/main.py<br/>FastAPI() app"]
        ConfigPy["app/core/config.py<br/>Settings"]
        DBPy["app/db/session.py<br/>get_db"]
    end
    
    subgraph "Frontend_Code_Entities"
        PackageJson["package.json<br/>Scripts"]
        MainTSX["src/main.tsx<br/>React DOM"]
        AppTSX["src/App.tsx<br/>Routes"]
        VersionTS["src/config/version.ts<br/>VERSION_INFO"]
    end
    
    MainPy -->|"Imports"| ConfigPy
    MainPy -->|"Depends"| DBPy
    
    PackageJson -->|"Entry"| MainTSX
    MainTSX -->|"Renders"| AppTSX
    AppTSX -->|"Displays"| VersionTS
```

Sources: [frontend/package.json:6-11](), [frontend/src/config/version.ts:8-29](), [frontend/vite.config.ts:1-20]()

## Quick Start for Development

### Backend Setup

1. **Clone repository and navigate to backend:**
```bash
git clone https://github.com/xiamuceer-j/MuMuAINovel.git
cd MuMuAINovel/backend
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env file with your API keys and database credentials
```

3. **Database Initialization:**
Ensure PostgreSQL is running and execute the initialization script to set up the `mumuai_novel` database [README.md:202-202]().
```bash
# Script location: backend/scripts/init_postgres.sql
```

4. **Start development server (Docker recommended):**
```bash
docker-compose up -d
```

Sources: [README.md:176-197](), [backend/.env.example:1-5]()

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start development server:**
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`, proxying requests to the backend at `http://localhost:8000` via the Vite proxy configuration [frontend/vite.config.ts:42-53]().

Sources: [frontend/package.json:7-7](), [frontend/vite.config.ts:42-53]()

## Core Technology Stack

### Backend Dependencies
The backend is built on **FastAPI** [README.md:7-7](). It uses **SQLAlchemy** for ORM and **Pydantic** for data validation. AI integrations are handled via the `AIService` abstraction layer which supports OpenAI, Gemini, and Claude [backend/.env.example:61-69]().

### Frontend Dependencies
The frontend is a **React** application [README.md:8-8]() using **TypeScript** [frontend/package.json:41-41]().

| Category | Library | Usage |
|----------|---------|-------|
| UI Components | `antd` | Main component library [frontend/package.json:20-20]() |
| State Management | `zustand` | Global application state [frontend/package.json:29-29]() |
| Routing | `react-router-dom` | Navigation and URL management [frontend/package.json:28-28]() |
| HTTP Client | `axios` | Backend API communication [frontend/package.json:21-21]() |
| Visualization | `@xyflow/react` | Relationship and logic graphs [frontend/package.json:19-19]() |

Sources: [frontend/package.json:12-45](), [README.md:5-9]()

## Versioning and Updates

The project follows semantic versioning [frontend/src/config/version.ts:3-5]().
- **Version Source:** The version is defined in `package.json` [frontend/package.json:4-4]() and injected into the app during build via Vite's `define` constant [frontend/vite.config.ts:15-16]().
- **Update Checks:** The `checkLatestVersion` function in `versionService.ts` checks against GitHub releases using the shields.io API [frontend/src/services/versionService.ts:32-40]().
- **Changelog:** The `ChangelogModal` displays updates by fetching and parsing GitHub commits via the `fetchChangelog` service [frontend/src/services/changelogService.ts:202-205]().

Sources: [frontend/src/config/version.ts:8-29](), [frontend/src/services/versionService.ts:32-40](), [frontend/src/services/changelogService.ts:153-174](), [frontend/src/components/ChangelogModal.tsx:53-79]()

## Next Steps

For more detailed information on development topics:

- **Understanding the codebase structure:** See [Project Structure](#9.1) for detailed directory layout and file responsibilities.
- **Setting up your local environment:** See [Development Workflow](#9.2) for step-by-step setup and testing procedures.
- **Extending AI capabilities:** See [Adding New AI Providers](#9.3) for integrating new LLM services.
- **Customizing content generation:** See [Creating Custom Prompts](#9.4) for modifying prompt templates.

Sources: [README.md:13-13]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/main.py
- frontend/package.json
- frontend/src/App.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx

</details>



## Purpose and Scope

This document describes the directory organization, file naming conventions, and module responsibilities within the MuMuAINovel codebase. It serves as a reference for developers who need to locate specific functionality or add new features to the project.

MuMuAINovel is a full-stack application utilizing a **FastAPI** backend and a **React (Vite)** frontend. The project is designed for containerized deployment using Docker and supports high-concurrency scenarios with optimized PostgreSQL connection pooling and semantic memory storage.

---

## Repository Root Organization

The repository follows a monorepo structure with clearly separated frontend and backend codebases, containerization configuration, and data persistence directories.

### Root Directory Structure

```text
MuMuAINovel/
├── backend/                 # FastAPI backend application
├── frontend/                # React TypeScript frontend
├── storage/                 # Generated assets (covers, etc.)
├── logs/                    # Application logs
├── docker-compose.yml       # Docker Compose configuration
├── Dockerfile              # Multi-stage build (frontend + backend)
├── README.md               # Project documentation
└── .env                    # Active environment configuration
```

**Directory Diagram: Repository Root**

```mermaid
graph TB
    Root["MuMuAINovel/"]
    
    Root --> Backend["backend/<br/>(FastAPI Server)"]
    Root --> Frontend["frontend/<br/>(React App)"]
    Root --> Storage["storage/<br/>(Generated Covers)"]
    Root --> Logs["logs/<br/>(App Logs)"]
    Root --> Docker["docker-compose.yml"]
    Root --> Env[".env"]
    
    Backend --> BackendApp["app/"]
    Backend --> BackendStatic["static/<br/>(Built Frontend)"]
    Backend --> BackendScripts["scripts/"]
    
    Frontend --> FrontendSrc["src/"]
    Frontend --> Package["package.json"]
    
    Storage --> Covers["generated_covers/"]
```

**Sources:** [README.md:179-197](), [README.md:218-280](), [backend/app/main.py:178-181]()

---

## Backend Directory Structure

The backend follows a layered architecture with clear separation between API routes, business logic, data models, and infrastructure concerns.

### Backend Application Layout

```text
backend/
├── app/
│   ├── main.py                  # FastAPI app entry point & route inclusion
│   ├── config.py                # Pydantic Settings & configuration logic
│   ├── database.py              # PostgreSQL connection & session stats
│   ├── logger.py                # Logging configuration
│   ├── mcp.py                   # Model Context Protocol integration
│   │
│   ├── api/                     # API route handlers
│   │   ├── auth.py              # Authentication endpoints
│   │   ├── projects.py          # Project CRUD
│   │   ├── chapters.py          # Chapter management & AI generation
│   │   ├── wizard_stream.py     # SSE generation endpoints
│   │   └── ...
│   │
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── background_task.py   # Task tracking
│   │   └── ...
│   │
│   ├── services/                # Business logic layer
│   │   ├── ai_service.py        # AI provider abstraction & HTTP pool
│   │   └── ...
│   │
│   └── middleware/              # Custom middleware
│       ├── auth_middleware.py   # Request authentication & user context
│       └── request_id.py        # Request tracking
│
├── scripts/                     # Database initialization scripts
│   └── init_postgres.sql        # PostgreSQL extensions setup
│
└── .env.example                 # Environment variable template
```

**Backend Module Hierarchy Diagram**

```mermaid
graph TB
    MainPy["main.py<br/>(FastAPI App)"]
    AuthMW["AuthMiddleware<br/>(auth_middleware.py)"]
    
    subgraph "API Layer"
        AuthAPI["api/auth.py<br/>(router)"]
        ProjAPI["api/projects.py<br/>(router)"]
        WizAPI["api/wizard_stream.py<br/>(SSE)"]
    end
    
    subgraph "Service Layer"
        AIService["AIService<br/>(ai_service.py)"]
        MCPClient["mcp_client<br/>(mcp.py)"]
    end
    
    subgraph "Data & Config"
        ConfigPy["Settings<br/>(config.py)"]
        DBPy["_session_stats<br/>(database.py)"]
    end
    
    MainPy --> AuthMW
    AuthMW --> AuthAPI
    AuthMW --> ProjAPI
    
    ProjAPI --> AIService
    WizAPI --> AIService
    MainPy --> MCPClient
    AIService --> ConfigPy
```

**Sources:** [backend/app/main.py:1-176](), [backend/app/main.py:122-141](), [backend/.env.example:1-127]()

---

## Frontend Directory Structure

The frontend uses a component-based React architecture with Vite as the build tool, Ant Design for the UI, and Zustand for state management.

### Frontend Application Layout

```text
frontend/
├── src/
│   ├── App.tsx                  # Root component & Protected Routes
│   ├── main.tsx                 # Entry point
│   │
│   ├── pages/                   # Page-level components
│   │   ├── ProjectList.tsx      # Dashboard
│   │   ├── ProjectDetail.tsx    # Project Sidebar & Layout
│   │   ├── Chapters.tsx         # Chapter Management
│   │   └── WritingStyles.tsx    # Style configuration
│   │
│   ├── components/              # Reusable UI Components
│   │   ├── ProtectedRoute.tsx   # Auth Guard
│   │   └── ThemeSwitch.tsx      # Dark/Light mode toggle
│   │
│   ├── services/                # Axios-based API clients
│   │   └── api.ts               # projectApi, writingStyleApi, etc.
│   │
│   ├── store/                   # Zustand stores
│   │   ├── index.ts             # useStore hook
│   │   └── hooks.ts             # useChapterSync, useOutlineSync
│   │
│   └── theme/                   # Theme & Mode management
│
└── package.json                 # Dependencies (AntD, Zustand, Axios)
```

**Frontend Navigation & Data Flow Diagram**

```mermaid
graph LR
    App["App.tsx<br/>(Routes)"]
    
    subgraph "Pages"
        Detail["ProjectDetail.tsx<br/>(Layout)"]
        Styles["WritingStyles.tsx<br/>(Styles)"]
    end
    
    subgraph "State & API"
        Store["useStore<br/>(Zustand)"]
        Hooks["useChapterSync<br/>(Hooks)"]
        API["writingStyleApi<br/>(Axios)"]
    end
    
    App --> Detail
    Detail --> Hooks
    Hooks --> Store
    Styles --> API
    API --> Store
```

**Sources:** [frontend/src/App.tsx:1-77](), [frontend/src/pages/ProjectDetail.tsx:67-111](), [frontend/src/pages/WritingStyles.tsx:25-27](), [frontend/package.json:12-29]()

---

## Key File Responsibilities

### Backend Infrastructure

| File | Path | Responsibility |
| :--- | :--- | :--- |
| **App Entry** | `backend/app/main.py` | Initializes FastAPI, mounts static files, and includes all routers from `app.api` [backend/app/main.py:64-176](). |
| **Lifespan** | `backend/app/main.py` | Manages startup (MCP sync, task table check) and shutdown (cleanup HTTP clients, close DB) [backend/app/main.py:27-62](). |
| **Monitoring** | `backend/app/main.py` | Provides `/health/db-sessions` endpoint to monitor `_session_stats` and detect connection leaks [backend/app/main.py:122-141](). |
| **Config** | `backend/.env.example` | Template for system variables including AI providers, OAuth, and Database pooling [backend/.env.example:1-127](). |

### Frontend Infrastructure

| File | Path | Responsibility |
| :--- | :--- | :--- |
| **Routing** | `frontend/src/App.tsx` | Defines the `BrowserRouter` tree, including `ProtectedRoute` wrappers and nested `ProjectDetail` routes [frontend/src/App.tsx:43-73](). |
| **Project Layout** | `frontend/src/pages/ProjectDetail.tsx` | Manages the project-specific sidebar, data synchronization via `useCharacterSync`, and responsive drawer [frontend/src/pages/ProjectDetail.tsx:36-111](). |
| **Style Management** | `frontend/src/pages/WritingStyles.tsx` | Interface for `writingStyleApi`, allowing users to create custom prompts or set default styles for a project [frontend/src/pages/WritingStyles.tsx:88-155](). |
| **Global Store** | `frontend/src/store/index.ts` | Centralized state for `currentProject`, `chapters`, and `loading` status used across the SPA [frontend/src/pages/ProjectDetail.tsx:67-76](). |

---

## Data Persistence and Configuration

### Database Organization
The project primarily uses **PostgreSQL**.
- **Relational Data**: Managed via SQLAlchemy ORM.
- **Initialization**: `init_postgres.sql` is executed on container startup to prepare the schema [README.md:230]().
- **Connection Management**: The `lifespan` handler in `main.py` ensures `close_db()` is called on exit [backend/app/main.py:59]().

### Configuration Flow
1. **Environment Variables**: Loaded from `.env` file [README.md:279]().
2. **FastAPI Settings**: Pydantic models in `app.config` parse variables for runtime use [backend/app/main.py:10]().
3. **CORS/Auth Middleware**: Configured based on `DEBUG` and `cors_origins` settings to secure API access [backend/app/main.py:95-113]().

**Sources:** [README.md:183-197](), [backend/app/main.py:27-62](), [backend/app/main.py:178-185]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/logger.py
- docker-compose.yml
- frontend/package.json
- frontend/src/components/AppFooter.tsx
- frontend/src/components/ChangelogModal.tsx
- frontend/src/config/version.ts
- frontend/src/services/changelogService.ts
- frontend/src/services/versionService.ts
- frontend/vite.config.ts

</details>



This page provides a comprehensive guide for developers who want to contribute to MuMuAINovel or extend its functionality. It covers setting up a local development environment, running development servers with hot reload, debugging techniques, and common development workflows.

---

## Prerequisites

Before starting development, ensure you have the following tools installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11 | Backend runtime [README.md:6]() |
| Node.js | 22+ | Frontend build tools [frontend/package.json:33-43]() |
| npm | Latest | Frontend package manager [frontend/package.json:6-11]() |
| PostgreSQL | 18+ | Production-grade database [README.md:220](), [docker-compose.yml:3]() |
| Git | Any | Version control |

Sources: [README.md:5-9](), [frontend/package.json:1-45](), [docker-compose.yml:1-10]()

---

## Environment Setup

### Initial Repository Setup

```bash
# Clone the repository
git clone https://github.com/xiamuceer-j/MuMuAINovel.git
cd MuMuAINovel

# Create a development branch
git checkout -b feature/your-feature-name
```

### Backend Development Setup

#### 1. Python Virtual Environment

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Linux/Mac:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Environment Configuration

The backend relies on a `.env` file for configuration. Use the provided example as a template.

```bash
# Copy example configuration
cp .env.example .env
```

**Key Development Settings in `.env`**:
- `DEBUG=true`: Enables detailed error messages and affects session cookie security [backend/.env.example:14,95]().
- `DATABASE_URL`: Connection string for PostgreSQL [backend/.env.example:28]().
- `LOCAL_AUTH_ENABLED=true`: Allows quick testing using the `LOCAL_AUTH_USERNAME` and `LOCAL_AUTH_PASSWORD` credentials [backend/.env.example:85-87]().
- `LOG_LEVEL=DEBUG`: Recommended for development to see detailed `Uvicorn` style logs [backend/.env.example:39]().

#### 3. Logging Configuration

MuMuAINovel uses a custom `UvicornFormatter` to provide color-coded logs in the console [backend/app/logger.py:9-19](). During development, the system suppresses noisy logs from third-party libraries like `sqlalchemy.engine` and `httpx` to focus on application logic [backend/app/logger.py:131-144]().

Sources: [backend/.env.example:1-127](), [backend/app/logger.py:1-165](), [README.md:183-191]()

---

### Frontend Development Setup

The frontend is built with React 18 and Vite [frontend/package.json:25,43]().

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend includes a version tracking system that injects `VITE_APP_VERSION` and `VITE_BUILD_TIME` during the build process [frontend/vite.config.ts:15-20]().

Sources: [frontend/package.json:1-45](), [frontend/vite.config.ts:1-54]()

---

### Database Setup

#### Option 1: Docker PostgreSQL (Recommended)

```bash
# Start PostgreSQL container
docker-compose up -d postgres

# Initialize extensions and schema
# The init_postgres.sql script runs automatically on first start
```

The `docker-compose.yml` is configured to run health checks using `pg_isready` to ensure the database is ready before the application starts [docker-compose.yml:18-22]().

#### Option 2: Local PostgreSQL Installation

If running locally, ensure the user has permissions and the database exists as defined in `.env` [backend/.env.example:22-25](). You must manually execute `backend/scripts/init_postgres.sql` to set up the environment [README.md:202]().

Sources: [docker-compose.yml:1-50](), [README.md:219-268](), [backend/.env.example:21-25]()

---

## Development Environment Diagram

The following diagram bridges the "Natural Language Space" of development tasks to the "Code Entity Space" of specific files and services.

```mermaid
graph TB
    subgraph "Developer_Machine"
        subgraph "Backend_Runtime"
            Main["app/main.py"]
            Env[".env"]
            DB_Pool["AsyncSession (get_db)"]
            Logger["app/logger.py (setup_logging)"]
        end
        
        subgraph "Frontend_Runtime"
            Vite["Vite Dev Server (Port 5173)"]
            Zustand["Zustand Store"]
            Axios["Axios (API Client)"]
            VersionSvc["versionService.ts"]
        end
        
        subgraph "Data_Storage"
            Postgres["PostgreSQL (Port 5432)"]
            Logs["logs/app.log"]
        end
    end

    Vite -- "Proxy /api" --> Main
    Main -- "Reads" --> Env
    Main -- "Dependency" --> DB_Pool
    DB_Pool -- "Connects" --> Postgres
    Main -- "Configures" --> Logger
    Logger -- "Writes" --> Logs
    Axios -- "Requests" --> Main
    Zustand -- "Manages" --> Axios
    VersionSvc -- "Checks" --> BadgeAPI["img.shields.io"]
```

Sources: [backend/app/logger.py:58-64](), [backend/.env.example:21-43](), [frontend/vite.config.ts:42-53](), [frontend/src/services/versionService.ts:32-35]()

---

## Running Development Servers

### Backend Server with Hot Reload

Start the FastAPI application using `uvicorn`. The `--reload` flag ensures the server restarts when code changes.

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- **Port**: Defaults to `8000` [backend/.env.example:13]().
- **Logging**: The `setup_logging` function configures a `RotatingFileHandler` for `logs/app.log` [backend/app/logger.py:102-107]().

### Frontend Development Server

Vite provides Hot Module Replacement (HMR) for a fast development loop.

```bash
cd frontend
npm run dev
```

- **Default URL**: `http://localhost:5173`
- **Proxy Configuration**: `vite.config.ts` is configured to proxy `/api` and `/generated-assets` requests to the backend at `http://localhost:8000` [frontend/vite.config.ts:43-52]().

Sources: [frontend/package.json:6-11](), [backend/.env.example:10-15](), [frontend/vite.config.ts:42-53]()

---

## Development Workflow Diagram

This diagram illustrates the data flow from code changes to browser updates.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant FS as "File System"
    participant BE as "FastAPI (Uvicorn)"
    participant FE as "React (Vite)"
    participant DB as "PostgreSQL"

    Dev->>FS: Edit backend/app/api/chapters.py
    FS->>BE: Watcher detects change
    BE->>BE: Reload Application (Hot Reload)
    Note over BE: Preserves DB Connection Pool

    Dev->>FS: Edit frontend/src/pages/Chapters.tsx
    FS->>FE: HMR Trigger
    FE->>Dev: Update UI in Browser (No Refresh)

    Dev->>FE: Click 'Generate Chapter'
    FE->>BE: POST /api/chapters/generate
    BE->>DB: get_db() -> AsyncSession
    DB-->>BE: Chapter Data
    BE-->>FE: SSE Stream (Text Chunks)
```

Sources: [frontend/package.json:7](), [README.md:193-197](), [frontend/vite.config.ts:42-53]()

---

## Debugging and Tools

### Backend Debugging

1.  **Swagger UI**: Accessible at `http://localhost:8000/docs`. Use this to test individual endpoints without the frontend.
2.  **Uvicorn Logging**: The custom `UvicornFormatter` includes `request_id` in logs if available, aiding in request tracing [backend/app/logger.py:44-52]().
3.  **Database Inspection**: The `docker-compose.yml` sets up a health check using `pg_isready` [docker-compose.yml:18](). You can use standard tools like `psql` or `pgAdmin` to connect to port `5432` [backend/.env.example:25]().

### Frontend Debugging

1.  **React DevTools**: Inspect the component hierarchy and props.
2.  **Network Tab**: Monitor Server-Sent Events (SSE) for real-time AI generation progress.
3.  **Vite Build Analysis**: The `vite.config.ts` uses `manualChunks` to split large libraries like `antd` and `vendor-react`, which helps in analyzing bundle sizes [frontend/vite.config.ts:27-38]().
4.  **Version Service**: Developers can check `checkLatestVersion` in `versionService.ts` to debug update notification logic [frontend/src/services/versionService.ts:32-69]().

Sources: [backend/app/logger.py:9-53](), [frontend/vite.config.ts:21-41](), [frontend/src/services/versionService.ts:32-80]()

---

## Common Development Tasks

### 1. Adding a New API Route
- Define the router in `backend/app/api/`.
- Include the router in `backend/app/main.py`.
- Create a corresponding service in `frontend/src/services/` (e.g., following the pattern in `changelogService.ts` [frontend/src/services/changelogService.ts:202-205]()).

### 2. Updating Frontend Dependencies
- Modify `frontend/package.json`.
- If adding a large library, consider adding it to `manualChunks` in `frontend/vite.config.ts` to maintain optimal loading performance [frontend/vite.config.ts:27-38]().

### 3. Testing AI Integration
- Configure a provider in `.env` (e.g., `OPENAI_API_KEY`) [backend/.env.example:62]().
- Use the `DEFAULT_AI_PROVIDER` setting to switch between models during local testing [backend/.env.example:66]().

Sources: [frontend/src/services/changelogService.ts:1-205](), [frontend/vite.config.ts:21-41](), [backend/.env.example:58-70]()

---

# Page: Adding New AI Providers

# Adding New AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_metrics.py
- backend/app/services/ai_providers/anthropic_provider.py
- backend/app/services/ai_providers/base_provider.py
- backend/app/services/ai_providers/gemini_provider.py
- backend/app/services/ai_providers/openai_provider.py
- backend/app/services/ai_service.py

</details>



## Purpose and Scope

This document provides a step-by-step guide for developers integrating new LLM providers into the `AIService` architecture. It covers implementing provider-specific clients, integrating them into the unified service layer, and supporting advanced features like Server-Sent Events (SSE) streaming and Model Context Protocol (MCP) tool calling.

---

## System Architecture

The `AIService` class acts as a central dispatcher. It abstracts the complexities of different provider APIs (OpenAI, Anthropic, Gemini) into a common interface used by the rest of the application.

### AI Provider Class Hierarchy

```mermaid
classDiagram
    class BaseAIProvider {
        <<interface>>
        +generate(prompt, model, ...) Dict
        +generate_stream(prompt, model, ...) AsyncGenerator
    }
    class OpenAIProvider {
        -client: OpenAIClient
        +generate()
        +generate_stream()
    }
    class AnthropicProvider {
        -client: AnthropicClient
        +generate()
        +generate_stream()
    }
    class GeminiProvider {
        -client: GeminiClient
        +generate()
        +generate_stream()
    }
    class AIService {
        -providers: Dict
        +generate_text()
        +generate_text_stream()
    }

    BaseAIProvider <|-- OpenAIProvider
    BaseAIProvider <|-- AnthropicProvider
    BaseAIProvider <|-- GeminiProvider
    AIService o-- BaseAIProvider : manages
```

**Sources**: [backend/app/services/ai_service.py:18-21](), [backend/app/services/ai_providers/base_provider.py:6-36]()

---

## Step 1: Implement the Low-Level Client

Each provider requires a client in `backend/app/services/ai_clients/` to handle raw HTTP requests, headers, and payload formatting.

### Implementation Requirements
1. **Initialization**: Accept `api_key`, `base_url`, and `AIClientConfig` [backend/app/services/ai_clients/openai_client.py:11-13]().
2. **Request Logic**: Use `httpx.AsyncClient` for non-blocking I/O [backend/app/services/ai_clients/gemini_client.py:13-25]() or provider-specific SDKs like `AsyncAnthropic` [backend/app/services/ai_clients/anthropic_client.py:15-20]().
3. **Payload Mapping**: Convert the system's internal message format to the provider's specific schema [backend/app/services/ai_clients/openai_client.py:20-51]().

### Example: Gemini Client Mapping
The Gemini client converts standard OpenAI-style messages to Google's `contents` format:
```python
# backend/app/services/ai_clients/gemini_client.py
contents = []
for msg in messages:
    role = "user" if msg["role"] == "user" else "model"
    contents.append({"role": role, "parts": [{"text": msg["content"]}]})
```
**Sources**: [backend/app/services/ai_clients/gemini_client.py:59-62]()

---

## Step 2: Implement the Provider Wrapper

The Provider class (located in `backend/app/services/ai_providers/`) wraps the client and implements the `BaseAIProvider` interface. This layer is responsible for high-level logic like MCP tool result injection.

### Data Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Write a story about a cat'"]
        SystemPrompt["'You are a novelist'"]
    end

    subgraph "Code Entity Space"
        AIService["AIService.generate_text()"]
        Provider["OpenAIProvider.generate()"]
        Client["OpenAIClient.chat_completion()"]
        Metrics["AICallMetrics"]
        
        AIService -- "dispatches to" --> Provider
        Provider -- "calls" --> Client
        Client -- "returns JSON" --> Provider
        Provider -- "records usage" --> Metrics
    end

    UserPrompt --> AIService
    SystemPrompt --> AIService
```

**Sources**: [backend/app/services/ai_service.py:156-165](), [backend/app/services/ai_providers/openai_provider.py:17-39]()

---

## Step 3: Integrate into AIService

To make the new provider available to the application, you must register it in the `AIService` constructor and dispatcher.

### 3.1 Registration in `__init__`
Initialize the provider instance if the API key is present.
```python
# backend/app/services/ai_service.py
if self.api_provider == "new_provider" and api_key:
    client = NewProviderClient(api_key, api_base_url, self.config)
    self._new_provider = NewProvider(client)
```
**Sources**: [backend/app/services/ai_service.py:107-125]()

### 3.2 Dispatcher Update
Update `_get_provider` to return the new instance based on the provider string.
```python
# backend/app/services/ai_service.py
def _get_provider(self, provider: Optional[str] = None) -> BaseAIProvider:
    p = normalize_provider(provider or self.api_provider)
    # ... existing checks ...
    if p == "new_provider" and self._new_provider:
        return self._new_provider
    raise ValueError(f"Provider {p} 未初始化")
```
**Sources**: [backend/app/services/ai_service.py:156-165]()

---

## Step 4: Supporting Advanced Features

### 4.1 SSE Streaming
Providers must implement `generate_stream` using an `AsyncGenerator`. This method should yield text chunks or usage dictionaries.

| Feature | Implementation Detail |
| :--- | :--- |
| **Text Chunks** | Yielded as raw strings [backend/app/services/ai_providers/openai_provider.py:108-109]() |
| **Usage Info** | Yielded as `{"usage": {...}}` for metrics tracking [backend/app/services/ai_providers/openai_provider.py:104-105]() |
| **Finish Reason** | Yielded as `{"finish_reason": "...", "done": True}` [backend/app/services/ai_providers/openai_provider.py:100-101]() |

### 4.2 MCP Tool Calling
If the provider supports tools, the `generate_stream` method should:
1. Buffer `tool_calls` from the stream [backend/app/services/ai_providers/anthropic_provider.py:55-69]().
2. Execute tools via `mcp_client.batch_call_tools` upon stream completion [backend/app/services/ai_providers/anthropic_provider.py:77-80]().
3. Inject tool results into a new prompt and recurse to get the final answer using `_generate_with_tools` [backend/app/services/ai_providers/anthropic_provider.py:82-92]().

### Metrics Integration
Every AI call must be wrapped with `AICallMetrics` to track latency, token usage, and success rates.

```mermaid
sequenceDiagram
    participant S as AIService
    participant M as AICallMetrics
    participant P as BaseAIProvider
    
    S->+M: init(model, provider, prompt_len)
    S->+P: generate()
    P-->>-S: result (content, usage)
    S->+M: finish(success, response_len, usage)
    S->+S: _log_call_metrics(metrics)
```

**Sources**: [backend/app/services/ai_service.py:167-191](), [backend/app/services/ai_metrics.py:72-102]()

---

## Step 5: Verification Checklist

1. **Connection Test**: Ensure the provider responds to a simple prompt.
2. **Streaming Test**: Verify that `generate_text_stream` yields chunks incrementally.
3. **JSON Extraction**: Verify that `call_with_json_retry` works with the new provider's output format [backend/app/services/ai_service.py:1090-1171]().
4. **Metrics Verification**: Check logs to ensure `TokenUsage` and `duration_ms` are correctly recorded [backend/app/services/ai_metrics.py:130-163]().

**Sources**: [backend/app/services/ai_service.py:1015-1088](), [backend/app/services/ai_metrics.py:130-163]()

---

# Page: Creating Custom Prompts

# Creating Custom Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/prompt_templates.py
- backend/app/api/prompt_workshop.py
- backend/app/schemas/prompt_template.py
- backend/app/services/chapter_context_service.py
- backend/app/services/prompt_service.py
- backend/app/services/workshop_client.py
- frontend/src/pages/PromptTemplates.tsx
- frontend/src/pages/PromptWorkshop.tsx

</details>



This document explains how to add new prompt templates and modify existing ones in the Prompt system. The system has evolved into a robust infrastructure supporting both static templates and dynamic, user-customizable templates managed via the database and a dedicated "Prompt Workshop" for community sharing.

## Purpose and Scope

This guide covers:
- The architecture of the `PromptService` and the database-driven template system.
- The **RTCO (Role-Task-Context-Output)** framework used for high-quality prompt engineering.
- Adding and modifying prompt templates via code and the UI.
- The **Prompt Workshop** system for importing/exporting and sharing templates.
- Intelligent context building for chapter generation using the RTCO framework.

---

## Prompt System Architecture

The prompt system consists of a multi-layer architecture that bridges static code-defined templates with user-defined overrides stored in the database.

### Logic Flow and Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Intent (e.g., 'Generate Chapter')"]
        StyleReq["Writing Style (e.g., 'Classical')"]
    end

    subgraph "Code Entity Space (Backend)"
        API["app.api.wizard_stream.py"]
        PS["app.services.prompt_service.PromptService"]
        WSM["app.services.prompt_service.WritingStyleManager"]
        DB_Model["app.models.prompt_template.PromptTemplate"]
        CCS["app.services.chapter_context_service.OneToManyContextBuilder"]
    end

    subgraph "Data Storage"
        SQLite["SQLite / DB"]
        SystemTemplates["Hardcoded Constants in PromptService"]
    end

    UserReq --> API
    API --> PS
    PS -- "1. Check DB for User Override" --> DB_Model
    DB_Model -- "2. Fallback if not found" --> SystemTemplates
    API --> CCS
    CCS -- "Build Smart Context" --> PS
    StyleReq --> WSM
    WSM --> PS
    PS -- "Final Formatted String" --> AIService["app.services.ai_service.AIService"]
```

**Sources:** [backend/app/services/prompt_service.py:28-76](), [backend/app/api/prompt_templates.py:98-131](), [backend/app/services/chapter_context_service.py:132-161]()

---

## RTCO Framework Implementation

MuMuAINovel uses the **RTCO (Role, Task, Context, Output)** framework for its V2 prompts to ensure maximum instruction following and structural integrity.

### Template Components
Most system templates (like `WORLD_BUILDING` or `CHARACTERS_BATCH_GENERATION`) are structured with XML-like tags for clear separation:

| Tag | Purpose | Example from Code |
| :--- | :--- | :--- |
| `<system>` | Defines the AI's persona/role. | `你是资深的世界观设计师...` [backend/app/services/prompt_service.py:81-83]() |
| `<task>` | Defines the specific mission. | `为小说《{title}》构建完整的世界观设定。` [backend/app/services/prompt_service.py:85-94]() |
| `<input>` / `<worldview>` | Contextual data (P0 priority). | `{title}`, `{theme}`, `{genre}`, `{description}` [backend/app/services/prompt_service.py:96-102]() |
| `<output>` | Strict JSON format and constraints. | `生成包含以下四个字段的JSON对象...` [backend/app/services/prompt_service.py:135-179]() |

**Sources:** [backend/app/services/prompt_service.py:81-194](), [backend/app/services/prompt_service.py:197-320]()

---

## Intelligent Context Building

For complex tasks like chapter generation, the system uses the `ChapterContextService` to assemble high-priority context (P0-P2) before feeding it into the prompt template.

### Context Hierarchy (RTCO Strategy)
The `OneToManyContext` and `OneToOneContext` classes define what data is injected into the prompt:

- **P0-Core:** Chapter outline, recent 10-chapter plan summaries, and continuation points (last 500 words). [backend/app/services/chapter_context_service.py:33-42]()
- **P1-Important:** Character details (including relationships/organizations) and emotional tone. [backend/app/services/chapter_context_service.py:53-57]()
- **P2-Reference:** Story memories (ChromaDB similarity > 0.6) and foreshadowing reminders. [backend/app/services/chapter_context_service.py:58-61]()

**Sources:** [backend/app/services/chapter_context_service.py:22-61](), [backend/app/services/chapter_context_service.py:78-116]()

---

## Managing Templates via UI

Users can customize prompts without touching code through the **Prompt Templates** and **Prompt Workshop** interfaces.

### Prompt Templates (Local Customization)
The `PromptTemplates.tsx` page allows users to edit the system templates. 
- **Path:** `/api/prompt-templates`
- **Logic:** When a user saves a template, it is stored in the `prompt_templates` table. The `PromptService.get_template_with_fallback` method prioritizes these database records over hardcoded constants. [backend/app/api/prompt_templates.py:204-230]()
- **Reset:** Users can revert to system defaults, which deletes the database record and triggers the fallback logic. [backend/app/api/prompt_templates.py:284-303]()

### Prompt Workshop (Community)
The Workshop allows users to download community-curated prompts or share their own.
- **Client/Server Mode:** Controlled by `settings.WORKSHOP_MODE`. In client mode, requests are proxied to a cloud service via `WorkshopClient`. [backend/app/services/workshop_client.py:15-38]()
- **Import Flow:** Downloading a workshop item can import content directly into the user's local configuration. [frontend/src/pages/PromptWorkshop.tsx:195-208]()

**Sources:** [frontend/src/pages/PromptTemplates.tsx:96-125](), [backend/app/api/prompt_workshop.py:150-177](), [backend/app/services/workshop_client.py:102-116]()

---

## Writing Style System

Writing styles are handled by the `WritingStyleManager`. Unlike the previous version, styles are now primarily injected via the `system_prompt` to avoid redundancy.

### Style Application
The `apply_style_to_prompt` method focuses on appending output format instructions rather than repeating style content that is already in the system prompt.

```python
@staticmethod
def apply_style_to_prompt(base_prompt: str, style_content: str) -> str:
    """将写作风格应用到基础提示词中"""
    # 写作风格已在 system_prompt 中注入，此处只追加输出格式指令
    return f"{base_prompt}\n\n请直接输出章节正文内容，不要包含章节标题和其他说明文字。"
```

**Sources:** [backend/app/services/prompt_service.py:9-25]()

---

## Adding a New System Prompt (Developer Guide)

### 1. Define the Constant
Add the RTCO-structured string to `PromptService` in `backend/app/services/prompt_service.py`.

### 2. Implement Builder Logic
Create a class method to handle variable formatting and database fallbacks.

```python
@classmethod
async def build_novel_cover_prompt(cls, project: Any, user_id: str = None, db = None) -> str:
    # 1. Fetch template with DB fallback
    template = await cls.get_template_with_fallback("NOVEL_COVER_PROMPT_TEMPLATE", user_id=user_id, db=db)
    
    # 2. Format with project data
    return template.format(
        title=getattr(project, "title", ""),
        genre=getattr(project, "genre", ""),
        theme=getattr(project, "theme", ""),
        description=getattr(project, "description", "")[:300],
    )
```

**Sources:** [backend/app/services/prompt_service.py:52-76]()

### 3. Handle JSON Outputs
Templates requiring JSON (like `WORLD_BUILDING`) must specify strict formatting in the `<output>` block. Ensure the API layer uses `_clean_json_response` (found in the AI Service) to handle markdown code blocks. [backend/app/services/prompt_service.py:165-178]()

---

## Summary of Key Entities

| Component | File Path | Role |
| :--- | :--- | :--- |
| **PromptService** | `backend/app/services/prompt_service.py` | Central logic for template retrieval, fallback, and formatting. |
| **OneToManyContextBuilder** | `backend/app/services/chapter_context_service.py` | Assembles multi-layer context for chapter generation. |
| **PromptWorkshop API** | `backend/app/api/prompt_workshop.py` | Endpoints for community sharing and cloud proxying. |
| **PromptTemplates UI** | `frontend/src/pages/PromptTemplates.tsx` | Frontend editor for local prompt customization. |
| **WorkshopClient** | `backend/app/services/workshop_client.py` | HTTP client for interacting with the cloud workshop. |

**Sources:** [backend/app/services/prompt_service.py:28-30](), [backend/app/services/chapter_context_service.py:132-134](), [backend/app/api/prompt_workshop.py:21-22](), [frontend/src/pages/PromptTemplates.tsx:57-59](), [backend/app/services/workshop_client.py:15-16]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/mcp_plugins.py
- backend/app/database.py
- backend/app/logger.py
- backend/app/mcp/facade.py
- backend/app/models/__init__.py
- backend/app/schemas/career.py
- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_service.py
- backend/app/utils/sse_response.py
- docker-compose.yml
- frontend/src/utils/sseClient.ts

</details>



This page documents common issues encountered when deploying, configuring, and using MuMuAINovel, along with their diagnostic steps and solutions. It covers problems related to deployment, database connections, AI provider integration, Model Context Protocol (MCP) plugins, and streaming operations.

---

## Deployment Issues

### Docker Container Won't Start

**Symptoms:**
- Container exits immediately after starting.
- `docker-compose up` shows error messages.
- Container status shows "Exited (1)".

**Diagnostic Steps:**
```bash
# Check container logs
docker-compose logs mumuainovel

# Check health status of dependencies
docker-compose ps
```

**Common Causes and Solutions:**

| Issue | Cause | Solution |
|-------|-------|----------|
| Database not ready | `mumuainovel` starts before `postgres` is healthy | Ensure `depends_on` with `condition: service_healthy` is in `docker-compose.yml` [docker-compose.yml:58-60](). |
| Missing `.env` file | Configuration file not found or not mounted | Verify `.env` exists in the root directory and is mounted as `:ro` [docker-compose.yml:66](). |
| Port conflict | Port 8000 or 5432 already in use | Change `APP_PORT` or `POSTGRES_PORT` in `.env` [docker-compose.yml:15,62](). |

**Sources:** [docker-compose.yml:1-144]()

---

## AI and SSE Streaming Issues

### Server-Sent Events (SSE) Timeouts

**Symptoms:**
- Generation progress bar freezes.
- Browser console shows "SSE connection failed" or "EventSource error".
- "GeneratorExit" warnings in backend logs.

**SSE Flow and Error Handling:**
The system uses `SSEPostClient` (frontend) and `WizardProgressTracker` (backend) to manage long-running AI tasks. Disconnections often occur due to reverse proxy timeouts (e.g., Nginx) or AI provider latency.

Title: SSE Connection Lifecycle and Failure Points
```mermaid
sequenceDiagram
    participant FE as "SSEPostClient<br/>[frontend/src/utils/sseClient.ts]"
    participant BE as "WizardProgressTracker<br/>[app/utils/sse_response.py]"
    participant DB as "Database Session<br/>[app/database.py]"
    
    FE->>BE: POST Request (JSON)
    BE->>DB: get_db() yield session
    Note over BE: ProgressStage.INIT [app/utils/sse_response.py:101]
    
    loop AI Generation
        BE->>FE: data: {"type": "chunk", "content": "..."}
    end

    alt Client Disconnect
        FE--xBE: Connection Closed
        BE->>DB: raise GeneratorExit
        DB->>DB: session.rollback() [app/database.py:176-185]
        Note over DB: Log "SSE连接断开"
    end
```

**Solutions:**
1. **Increase Proxy Timeouts:** If using Nginx, set `proxy_read_timeout` to at least `300s`.
2. **Check GeneratorExit Logs:** If you see "GeneratorExit回滚成功" [backend/app/database.py:183](), the backend handled the disconnect correctly, but the network path was interrupted.
3. **Retry Logic:** The `WizardProgressTracker` includes built-in retry messaging [backend/app/utils/sse_response.py:200-206]().

**Sources:** [backend/app/utils/sse_response.py:51-210](), [frontend/src/utils/sseClient.ts:125-215](), [backend/app/database.py:176-185]()

---

## Model Context Protocol (MCP) Issues

### MCP Plugin Registration Failures

**Symptoms:**
- Plugin status shows "error" in the UI.
- Backend logs show "后台注册MCP插件最终失败".
- AI generation ignores tools even when plugins are "active".

**MCP Architecture and Registration:**
The `MCPClientFacade` manages connections. Registration is often performed in the background to prevent blocking the UI.

Title: MCP Plugin Registration and Facade Interaction
```mermaid
graph TD
    subgraph "API Layer"
        C["create_plugin<br/>[app/api/mcp_plugins.py:191]"]
    end

    subgraph "Background Processing"
        R["_register_plugin_background<br/>[app/api/mcp_plugins.py:51]"]
    end

    subgraph "Code Entity: MCPClientFacade"
        F["mcp_client.register()<br/>[app/mcp/facade.py:146]"]
        S["_sessions Dict<br/>[app/mcp/facade.py:179]"]
    end

    C -->|"spawn task"| R
    R -->|"retry loop"| F
    F -->|"success"| S
    R -->|"update DB"| DB[("PostgreSQL<br/>MCPPlugin Table")]
```

**Common MCP Fixes:**
1. **URL Validation:** HTTP/SSE plugins must have a valid `server_url` [backend/app/api/mcp_plugins.py:36-41]().
2. **Auto-MCP Logic:** The `AIService` only loads tools if `enable_mcp` is True and plugins are "active" in the database [backend/app/services/ai_service.py:127-138]().
3. **Cache Invalidation:** Use `clear_mcp_cache()` if plugin tools have changed but the AI isn't seeing them [backend/app/services/ai_service.py:139-155]().

**Sources:** [backend/app/api/mcp_plugins.py:51-126](), [backend/app/mcp/facade.py:146-200](), [backend/app/services/ai_service.py:37-155]()

---

## Database and Session Issues

### Connection Pool Exhaustion

**Symptoms:**
- Backend logs show: `PostgreSQL 连接池配置: 核心连接: 30, 溢出连接: 20` [backend/app/database.py:112-118]().
- Error: `sqlalchemy.exc.TimeoutError: QueuePool limit of size 30 overflow 20 reached`.

**Diagnostic Table:**

| Metric | Code Reference | Description |
|--------|----------------|-------------|
| `active` | `_session_stats["active"]` | Current sessions created via `get_db` [backend/app/database.py:39](). |
| `generator_exits` | `_session_stats["generator_exits"]` | Tracks sessions closed due to SSE disconnects [backend/app/database.py:41](). |
| `pool_recycle` | `settings.database_pool_recycle` | Time (1800s) after which a connection is closed and recreated [backend/app/database.py:101](). |

**Solution:**
1. **Check for Leaks:** Ensure every `yield session` in `get_db` is followed by proper cleanup [backend/app/database.py:146-174]().
2. **Adjust Environment Variables:** Increase `DATABASE_POOL_SIZE` in `docker-compose.yml` if serving many concurrent users [docker-compose.yml:87-92]().

**Sources:** [backend/app/database.py:35-119](), [docker-compose.yml:87-92]()

---

## AI Provider Integration Issues

### Provider Specific Errors

**OpenAI / Anthropic / Gemini:**
The `AIService` standardizes these providers, but each has unique client logic.

- **Anthropic:** Uses `AsyncAnthropic` and requires `max_tokens` [backend/app/services/ai_clients/anthropic_client.py:12-47]().
- **Gemini:** Requires a specific `generateContent` URL format with an API key as a query parameter [backend/app/services/ai_clients/gemini_client.py:57]().
- **JSON Parsing:** If the AI returns malformed JSON, the `clean_json_response` and `parse_json` helpers are used to recover data [backend/app/services/ai_service.py:22]().

**Solution:**
- Verify the `DEFAULT_AI_PROVIDER` and `DEFAULT_MODEL` in your `.env` [docker-compose.yml:106-107]().
- If using a proxy, ensure `OPENAI_BASE_URL` or `ANTHROPIC_BASE_URL` is set correctly [docker-compose.yml:101-105]().

**Sources:** [backend/app/services/ai_service.py:74-125](), [backend/app/services/ai_clients/anthropic_client.py:12-47](), [backend/app/services/ai_clients/gemini_client.py:10-75](), [docker-compose.yml:99-110]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This document describes the software license governing the MuMuAINovel project, the rights granted to users and developers, and the obligations that must be followed when using, modifying, or distributing the software.

---

## Overview

MuMuAINovel is licensed under the **GNU General Public License version 3** (GPL-3.0). The complete license text is located in [LICENSE:1-675](). This is a strong copyleft license that ensures the software remains free and open source.

### License File Location

```
LICENSE                    # Full GNU GPL v3 text [LICENSE:1-675]
```

**Sources:** [LICENSE:1-675]()

---

## Key License Provisions

The GNU GPL v3 grants four essential freedoms to all users:

| Freedom | Description | GPL v3 Section |
|---------|-------------|----------------|
| **Freedom 0** | Run the program for any purpose | Section 2 [LICENSE:154-162]() |
| **Freedom 1** | Study and modify the source code | Sections 1, 2 [LICENSE:112-162]() |
| **Freedom 2** | Redistribute copies | Section 4 [LICENSE:195-207]() |
| **Freedom 3** | Distribute modified versions | Section 5 [LICENSE:208-244]() |

### Core Principles

The license is built on the following principles as stated in the Preamble [LICENSE:8-67]():

1. **Free Software**: "Free" refers to freedom, not price [LICENSE:22-27]()
2. **Copyleft**: Modifications must also be licensed under GPL v3 [LICENSE:222-228]()
3. **Source Availability**: "Corresponding Source" code must be accessible [LICENSE:134-152]()
4. **No Additional Restrictions**: Cannot impose further limitations on recipients [LICENSE:388-405]()

**Sources:** [LICENSE:1-70](), [LICENSE:112-162](), [LICENSE:195-244](), [LICENSE:388-405]()

---

## License Scope Diagram

The following diagram maps the logical components of the codebase to their licensing status under the GPL v3. It distinguishes between the "Covered Work" (the codebase) and external entities.

```mermaid
graph TB
    subgraph "GPL_v3_Covered_Work"
        [Backend_Service] --> [api_routers]
        [Backend_Service] --> [ai_services]
        [Frontend_App] --> [react_components]
        [Frontend_App] --> [api_client_layer]
        [Docker_Deployment_Scripts]
    end
    
    subgraph "User_Data_Space"
        [Novel_Database_Content]
        [Generated_Chapters]
        [User_Settings_Storage]
    end
    
    subgraph "External_Entity_Space"
        [FastAPI_Framework]
        [React_Library]
        [OpenAI_Gemini_Claude_APIs]
    end
    
    [Backend_Service] -. "Imports" .-> [FastAPI_Framework]
    [Frontend_App] -. "Imports" .-> [React_Library]
    [Backend_Service] -. "Network_Calls" .-> [OpenAI_Gemini_Claude_APIs]
    
    [Backend_Service] -. "Persists" .-> [Novel_Database_Content]
    [Backend_Service] -. "Outputs" .-> [Generated_Chapters]
```

**Sources:** [LICENSE:1-675](), [LICENSE:89-91](), [LICENSE:159-162]()

---

## User Rights

### What You Can Do

As a user of MuMuAINovel under GPL v3, you have the following rights as defined in [LICENSE:154-207]():

1. **Use the Software**: Run MuMuAINovel for any purpose, commercial or personal [LICENSE:154-158]().
2. **Access Source Code**: The "Corresponding Source" is the preferred form for making modifications [LICENSE:112-114]().
3. **Modify the Software**: Create "modified versions" based on the original [LICENSE:84-88]().
4. **Redistribute**: Convey verbatim copies or modified versions [LICENSE:195-244]().
5. **No Warranty**: The software is provided "AS IS" without warranty [LICENSE:591-599]().

### Content Ownership

**Important**: The GPL v3 only applies to the MuMuAINovel software itself. Content you create using the software (novels, characters, outlines, etc.) belongs to you and is not subject to GPL v3 licensing requirements as stated in [LICENSE:159-162]():

> "The output from running a covered work is covered by this License only if the output, given its content, constitutes a covered work."

User-generated novels are not "covered works" and remain under your copyright.

**Sources:** [LICENSE:84-114](), [LICENSE:154-207](), [LICENSE:591-599]()

---

## Developer Obligations

### Compliance Decision Tree

This diagram illustrates the requirements for developers interacting with the `MuMuAINovel` codebase, mapping actions to specific license sections.

```mermaid
flowchart TD
    [Start_Development] --> [Modifying_Codebase?]
    
    [Modifying_Codebase?] -->| "No - Pure Usage" | [No_Source_Obligations]
    [Modifying_Codebase?] -->| "Yes" | [Internal_Private_Use?]
    
    [Internal_Private_Use?] -->| "Yes" | [Section_2_Permission]
    [Internal_Private_Use?] -->| "No - Conveying_to_Others" | [Distribution_Mode]
    
    [Distribution_Mode] -->| "Object_Code_Binary" | [Section_6_Requirements]
    [Distribution_Mode] -->| "Source_Code" | [Section_5_Requirements]
    
    [Section_6_Requirements] --> [Include_Corresponding_Source]
    [Section_5_Requirements] --> [Apply_Copyleft_to_Work]
    
    [Apply_Copyleft_to_Work] --> [Check_Section_7_Permissions]
    [Check_Section_7_Permissions] --> [Final_Compliant_Package]
```

**Sources:** [LICENSE:154-177](), [LICENSE:195-207](), [LICENSE:208-244](), [LICENSE:245-296]()

---

## Modification and Distribution Requirements

### If You Modify the Code

When modifying MuMuAINovel, you must comply with Section 5 [LICENSE:208-234]():

| Requirement | Description | License Reference |
|-------------|-------------|---------|
| **Mark Changes** | Prominently notice modifications | [LICENSE:211-213]() |
| **License Notice** | State the code is GPL v3 licensed | [LICENSE:214-216]() |
| **Copyleft** | License entire work under GPL v3 | [LICENSE:222-228]() |
| **Copyright Notice** | Maintain existing copyright notices | [LICENSE:196-197]() |

### If You Distribute Modified Code

Distribution (conveying) triggers additional obligations per Section 4 [LICENSE:195-207]() and Section 6 [LICENSE:245-296]():

1. **Source Inclusion**: You must provide the "Corresponding Source" [LICENSE:245-250]().
2. **No Extra Restrictions**: You cannot impose further restrictions on the exercise of the rights granted or affirmed under this License [LICENSE:388-392]().
3. **Legal Notices**: You must keep intact all notices stating that this License and any non-permissive terms added in accord with section 7 apply to the code [LICENSE:196-198]().

**Sources:** [LICENSE:195-207](), [LICENSE:208-244](), [LICENSE:245-296]()

---

## Common Use Cases

### Case 1: Running MuMuAINovel for Personal Use

**Scenario**: You deploy MuMuAINovel using Docker and use it to write novels.

**Obligations**: None. You can use the software freely without any licensing obligations.

**Reference**: [LICENSE:159-162]()

---

### Case 2: Deploying as a Service

**Scenario**: You host MuMuAINovel on a server and let others access it via web interface.

**GPL v3 Position**: Mere interaction with a user through a computer network, with no transfer of a copy, is not conveying [LICENSE:100-101]().

**Important**: If you modify the code, you are not required to release your modifications unless you also distribute the software itself. However, consider AGPL compatibility mentioned in Section 13 [LICENSE:552-561]() if combining with AGPL code.

**Reference**: [LICENSE:99-101](), [LICENSE:552-561]()

---

### Case 3: Forking and Distributing Modified Version

**Scenario**: You fork MuMuAINovel, add custom features, and distribute your version.

**Obligations**:
1. License your entire work under GPL v3 [LICENSE:222-228]().
2. Provide complete source code to recipients [LICENSE:245-250]().
3. Include the GPL v3 license text [LICENSE:1-675]().
4. Document your modifications prominently [LICENSE:211-213]().
5. Maintain all copyright notices from the original [LICENSE:196-197]().

**Reference**: [LICENSE:208-234]()

---

### Case 4: Integrating into Proprietary Software

**Scenario**: You want to include MuMuAINovel code in a closed-source commercial product.

**Answer**: **Not permitted** under GPL v3. 

The copyleft nature of GPL v3 means any work that includes GPL-licensed code must also be licensed under GPL v3 [LICENSE:222-228]():

> "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy."

**Reference**: [LICENSE:222-228](), [LICENSE:669-674]()

---

## Component-Specific License Notes

### Third-Party Dependencies

MuMuAINovel uses libraries with compatible licenses. MIT-licensed dependencies can be combined with GPL v3 code per Section 7 [LICENSE:345-359]().

| Component | License Type | Compatibility |
|-----------|--------------|---------------|
| FastAPI | MIT | Compatible ✓ |
| SQLAlchemy | MIT | Compatible ✓ |
| React | MIT | Compatible ✓ |
| Ant Design | MIT | Compatible ✓ |

**Note**: External AI API services (OpenAI, Gemini, Claude) are accessed via network calls and are not included in the GPL licensing scope.

**Sources:** [LICENSE:345-405]()

---

## Warranty Disclaimer

MuMuAINovel is provided **without warranty** as explicitly stated in Sections 15 and 16 [LICENSE:589-619]():

### Key Points

1. **NO WARRANTY**: The software is provided "AS IS" [LICENSE:595-599]().
2. **NO LIABILITY**: Developers are not liable for damages [LICENSE:605-619]().
3. **NO GUARANTEE**: No guarantee of fitness for any purpose [LICENSE:595-599]().

**Sources:** [LICENSE:589-619]()

---

## How to Comply

### For End Users

1. No action required - use the software freely [LICENSE:154-158]().
2. Your generated content belongs to you [LICENSE:159-162]().

### For Distributors (Modified Versions)

**Checklist**:

- [ ] Include complete source code [LICENSE:245-250]()
- [ ] Include [LICENSE:1-675]() file
- [ ] Add copyright notices for your modifications [LICENSE:211-213]()
- [ ] Document all changes made [LICENSE:211-213]()
- [ ] License entire work under GPL v3 [LICENSE:222-228]()
- [ ] Do not add additional restrictions [LICENSE:388-405]()

**Sources:** [LICENSE:195-244](), [LICENSE:623-675]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/api/chapters.py
- backend/app/api/characters.py
- backend/app/api/inspiration.py
- backend/app/api/outlines.py
- backend/app/api/relationships.py
- backend/app/api/settings.py
- backend/app/api/wizard_stream.py
- backend/app/models/settings.py
- backend/app/schemas/chapter.py
- backend/app/schemas/outline.py
- backend/app/schemas/settings.py
- backend/app/services/chapter_context_service.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- backend/app/services/prompt_service.py
- frontend/package-lock.json
- frontend/package.json
- frontend/pnpm-lock.yaml
- frontend/src/pages/Chapters.tsx
- frontend/src/pages/Outline.tsx
- frontend/src/pages/RelationshipGraph.tsx
- frontend/src/pages/Relationships.tsx
- frontend/src/pages/Settings.tsx
- frontend/src/services/api.ts
- frontend/src/store/hooks.ts
- frontend/src/types/index.ts

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the MuMuAINovel codebase. It serves as a reference for onboarding engineers to understand the mapping between natural language features and their underlying code implementations.

## 1. Core Architectural Patterns

### Outline Modes (大纲模式)
The system supports two distinct workflows for transforming high-level plot points into chapter content, governed by the `outline_mode` field in the `Project` model [backend/app/models/project.py]().

| Term | Code Entity | Description |
|:---|:---|:---|
| **One-to-One** | `one-to-one` | A mode where one `Outline` entity maps directly to exactly one `Chapter`. Creating an outline automatically triggers chapter stub creation [backend/app/api/outlines.py:75-87](). |
| **One-to-Many** | `one-to-many` | The advanced workflow where one high-level `Outline` is expanded into multiple detailed `Chapters` via an intermediate `ExpansionPlan` [backend/app/services/chapter_context_service.py:15-16](). |

### Context Building (上下文构建)
To maintain narrative consistency, the system dynamically gathers project metadata, character details, and previous plot points before calling an LLM.

**Context Construction Flow**
```mermaid
graph TD
    A["Request: Generate Chapter"] --> B["ContextBuilder Selection"]
    B -- "Project.outline_mode == 'one-to-many'" --> C["OneToManyContextBuilder"]
    B -- "Project.outline_mode == 'one-to-one'" --> D["OneToOneContextBuilder"]
    C --> E["Fetch StoryMemory & PlotAnalysis"]
    D --> E
    E --> F["Format via PromptService"]
    F --> G["AIService.generate_text_stream"]
```
*Sources: [backend/app/services/chapter_context_service.py:14-17](), [backend/app/api/chapters.py:14-17]()*

---

## 2. AI & Prompt Subsystem

### RTCO Framework
A structured prompting framework used in `PromptService` [backend/app/services/prompt_service.py:78-80]() to ensure reliable LLM outputs.
*   **R (Role):** System role definition (e.g., "资深的世界观设计师" [backend/app/services/prompt_service.py:82]()).
*   **T (Task):** Specific creative objective (e.g., "构建完整的世界观设定" [backend/app/services/prompt_service.py:87]()).
*   **C (Constraints):** Formatting and content taboos (e.g., "禁止事项" [backend/app/services/prompt_service.py:189]()).
*   **O (Output):** Strict JSON schema requirements (e.g., "输出格式" [backend/app/services/prompt_service.py:135]()).

### SSE (Server-Sent Events)
The primary protocol for real-time AI interactions, allowing the backend to push incremental updates to the frontend [backend/app/utils/sse_response.py]().

*   **WizardProgressTracker:** A utility used in stream generators to send standardized progress updates like `preparing`, `generating`, and `parsing` [backend/app/api/wizard_stream.py:51-53]().
*   **ssePost:** The frontend utility in `sseClient.ts` that handles the stream over POST requests [frontend/src/services/api.ts:3]().

### MCP (Model Context Protocol)
An integration layer allowing the LLM to call external tools during generation.
*   **MCPPlugin:** Model for external tool server configurations [backend/app/api/settings.py]().
*   **Tool Discovery:** Dynamic querying of MCP servers for available functions [frontend/src/pages/Settings.tsx:4]().

---

## 3. Narrative Domain Terms

### Expansion Plan (章节规划)
In `one-to-many` mode, the `ExpansionPlan` acts as a bridge between an outline and concrete chapters. It contains `scenes`, `key_events`, and `characters_involved` [frontend/src/pages/Outline.tsx:68-83]().

### Plot Analyzer & Story Memory
The "Long-term Memory" system of the novel.
*   **PlotAnalyzer:** Extracts semantic meaning from written chapters [backend/app/services/plot_analyzer.py:55]().
*   **StoryMemory:** Stores extracted plot points and character states to prevent AI hallucinations [backend/app/models/memory.py:27]().

### Foreshadowing (伏笔管理)
A specialized service for tracking unresolved plot threads.
*   **ForeshadowService:** Analyzes text to detect when a narrative "hook" is introduced or resolved [backend/app/services/foreshadow_service.py:57]().

---

## 4. Technical Components Mapping

### From Feature to Code Entity

| Feature Name (CN) | Technical Term | Primary Code Files |
|:---|:---|:---|
| **项目向导** | Project Wizard | `wizard_stream.py`, `ProjectWizardNew.tsx` |
| **灵感模式** | Inspiration Mode | `Inspiration.tsx`, `inspiration.py` |
| **提示词工坊** | Prompt Workshop | `PromptWorkshop.tsx`, `prompt_service.py` |
| **拆书功能** | Book Import | `BookImport.tsx`, `book_import_service.py` |
| **写作风格** | Writing Styles | `WritingStyleManager`, `writing_style.py` |

### Data Flow: AI Generation to Database
This diagram illustrates how a "Generate" request moves through the system.

```mermaid
sequenceDiagram
    participant UI as "Chapters.tsx"
    participant API as "api/chapters.py"
    participant AS as "AIService"
    participant PS as "PromptService"
    participant DB as "PostgreSQL (AsyncSession)"

    UI->>API: POST /generate (SSE)
    API->>PS: build_prompt(context)
    PS-->>API: Formatted Prompt (RTCO)
    API->>AS: generate_text_stream()
    loop Token Streaming
        AS-->>API: text_chunk
        API-->>UI: data: {"content": "..."}
    end
    API->>DB: update Chapter(content, word_count)
    DB-->>API: Commit Transaction
    API-->>UI: event: finish
```
*Sources: [backend/app/api/chapters.py:78-103](), [backend/app/services/ai_service.py:53](), [frontend/src/pages/Chapters.tsx:97-115]()*

---

## 5. Database & State Terms

### Connection Pool (连接池)
The system uses `SQLAlchemy` with `asyncpg`. Configuration parameters like `DATABASE_POOL_SIZE` control concurrent connections [backend/.env.example:294]().

### User Isolation (多用户隔离)
The `user_id` is extracted from the session and used in queries (e.g., `Project.user_id == user_id`) to ensure data privacy [backend/app/api/wizard_stream.py:30-39]().

### Sync Hooks
Custom React hooks in `frontend/src/store/hooks.ts` that encapsulate logic for fetching data and updating the `Zustand` store.
*   **useChapterSync:** Handles fetching chapter lists and updating local state [frontend/src/pages/Chapters.tsx:6]().
*   **useOutlineSync:** Manages the state of the plot structure [frontend/src/pages/Outline.tsx:7]().

*Sources: [backend/app/database.py:12](), [backend/app/api/common.py:13](), [frontend/src/store/hooks.ts]() status.*