# Page: NovelWriter (NovWr) — Project Overview

# NovelWriter (NovWr) — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/config.py
- app/schemas.py
- docs/screenshot.png
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/lib/postcheckWarnings.ts
- web/src/lib/warningMessages.ts
- web/src/types/api.ts

</details>



NovelWriter (NovWr) is a specialized AI-powered writing engine designed for long-form fiction. Unlike generic chat interfaces, NovWr treats world-building as a first-class citizen, ensuring that AI-generated prose remains consistent with a complex, evolving "World Model" [README.md:11-13]().

The platform is built on the philosophy that the core challenge of long-form writing is not word count, but the management of world consistency and logical integrity [README.md:53-55]().

## System Philosophy: The World Model
The heart of NovWr is its **World Model**, which moves beyond simple context windows. It structures the narrative into **Entities**, **Relationships**, and **Systems** [README.md:71-73](). 
- **Entities**: Characters, locations, items, or factions.
- **Relationships**: Dynamic bonds between entities (e.g., "A is the mentor of B").
- **Systems**: Rules governing the world, such as power levels or political hierarchies.

When a writer requests a continuation, the system performs a "context injection" by identifying relevant entities in the current chapter and pulling their structured data into the LLM prompt [README.md:98]().

## Two-Mode Architecture
NovWr provides two distinct workspaces to balance creative flow with structural governance:

| Workspace | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Studio** | The writing front-line. Focuses on drafting, parallel version generation, and rapid iteration. | `NovelStudioPage.tsx`, `ChapterEditor`, `ContinuationResultsStage` |
| **Atlas** | The "God View" command center. Used for managing the structured World Model and auditing consistency. | `NovelAtlasPage.tsx`, `EntityNavigator`, `SystemsWorkspace` |

For more details on the technical implementation of these workspaces, see [Frontend — React Application](#5).

## High-Level Architecture
The system follows a modern decoupled architecture with a Python/FastAPI backend and a React 19 frontend [README.md:33-39]().

### System Component Interaction
The following diagram illustrates how the primary systems relate, bridging the user's natural language intent with the underlying code structures.

**Diagram: Request Flow from Studio to World Model**
```mermaid
graph TD
    subgraph "Frontend (React Space)"
        A["NovelStudioPage"] -- "POST /api/novels/{id}/continue" --> B["api.ts:streamContinuation"]
    end

    subgraph "Backend (FastAPI Space)"
        B -- "Invoke" --> C["app/core/continuation:continue_novel_stream"]
        C -- "Extract Keywords" --> D["app/core/lorebook:LoreManager"]
        D -- "Query DB" --> E["app/models:WorldEntity"]
        C -- "Assemble Prompt" --> F["app/core/context_assembly:assemble_writer_context"]
        F -- "Request" --> G["app/core/llm_client:AIClient"]
    end

    subgraph "Persistence"
        E --> H[("SQLAlchemy / SQLite")]
    end
```
**Sources:** [README.md:253-265](), [app/schemas.py:130-156](), [web/src/types/api.ts:63-70]()

## Key Subsystems

### 1. AI Generation & Quality Control
NovWr utilizes a multi-layered generation pipeline. Beyond the LLM call, it includes:
- **Prose Quality Checks**: Deterministic analysis of paragraph length and sentence patterns [app/schemas.py:187-193]().
- **Post-generation Validation**: Detecting "lore drift" where the AI might contradict established entity attributes [app/schemas.py:179-186]().

For details, see [AI Generation Engine](#2.4) and [Prose Quality Checks & Post-generation Validation](#2.5).

### 2. Background Processing (Bootstrap & Indexing)
To handle large novels, NovWr uses an asynchronous pipeline to extract world data:
- **Bootstrap**: Automatically extracts entities and relationships from existing text [app/schemas.py:269-296]().
- **Window Index**: A search artifact that tracks entity co-occurrence across the novel's timeline [app/schemas.py:42-46]().

For details, see [Window Index & Bootstrap Pipeline](#3).

### 3. Novel Copilot
The Copilot is a "read-only" research assistant that uses a "Find -> Open -> Read" workflow to provide suggestions without overwriting the author's work [README.md:80-82]().

For details, see [Novel Copilot](#4).

## Configuration & Deployment
NovWr is designed with a **Self-Host First** mentality [README.md:84-87](). It supports two deployment modes:
- **Self-host**: Default mode, local SQLite database, no usage quotas [app/config.py:29-30]().
- **Hosted**: Multi-user mode with GitHub OAuth and quota management [app/config.py:87-95]().

**Diagram: Configuration & Settings Hierarchy**
```mermaid
graph LR
    subgraph "Input Sources"
        ENV[".env file"]
        OS["OS Environment Variables"]
    end

    subgraph "Code Logic"
        SET["app/config:Settings"]
        GET["app/config:get_settings()"]
    end

    ENV --> SET
    OS --> SET
    SET --> GET
    GET --> API["app/main:FastAPI App"]
```
**Sources:** [app/config.py:24-129](), [app/config.py:163-168]()

For details, see [Getting Started & Configuration](#1.1) and [Application Architecture](#1.2).

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .python-version
- .uv-version
- alembic/versions/032_add_auth_identities.py
- app/api/auth.py
- app/cli.py
- app/config.py
- app/core/auth.py
- docs/banner.png
- install.sh
- scripts/setup_python_env.sh
- scripts/uv_run.sh
- tests/test_github_oauth_login.py
- tests/test_invite_quota.py

</details>



This page describes the installation, configuration, and runtime environment for NovelWriter (NovWr). The system is designed to run in two primary modes: `selfhost` (local/private use) and `hosted` (multi-user with quota management).

## Installation & CLI

The `novwr` CLI is the primary entry point for managing a local or containerized installation. It handles scaffolding the environment, managing Docker Compose services, and performing health checks.

### Quick Start via Shell Script
The `install.sh` script automates the installation of the `uv` package manager and the `novwr` tool [install.sh:1-110](). By default, it installs the CLI and initializes a project directory at `~/.novwr` [install.sh:8]().

### The `novwr` CLI Tool
The CLI is implemented in `app/cli.py` and provides several subcommands:
*   `init`: Creates the `docker-compose.yml` and `.env` files [app/cli.py:135-164]().
*   `run`: Starts the Docker containers using the detected compose command [app/cli.py:200-218]().
*   `doctor`: Performs a health check against the `/api/health` endpoint [app/cli.py:175-182, 219-230]().
*   `upgrade`: Pulls the latest Docker images and restarts services.

**Entity Interaction Diagram: CLI to Docker**

This diagram illustrates how the `novwr` CLI entities interact with the host filesystem and Docker daemon to establish the runtime environment.

```mermaid
graph TD
    subgraph "CLI Entity Space (app/cli.py)"
        CLI["novwr CLI"]
        Scaffold["ensure_install_scaffold"]
        EnvBuilder["build_env_file"]
        ComposeCmd["detect_compose_command"]
    end

    subgraph "Host Filesystem"
        DOTENV[".env"]
        DCOMP["docker-compose.yml"]
        DATADIR["/data (SCNGS_DATA_DIR)"]
    end

    subgraph "Docker Engine"
        CONT["novwr container"]
        IMG["ghcr.io/.../novelwriter"]
    end

    CLI --> Scaffold
    Scaffold --> EnvBuilder
    EnvBuilder --> DOTENV
    Scaffold --> DCOMP
    CLI --> ComposeCmd
    ComposeCmd -- "executes" --> CONT
    CONT -- "mounts" --> DATADIR
    CONT -- "uses" --> IMG
```
Sources: [app/cli.py:37-174](), [app/cli.py:199-218](), [install.sh:112-147]()

---

## Configuration & Environment Variables

NovWr uses a centralized `Settings` class in `app/config.py` powered by `pydantic-settings`. This class aggregates configuration from environment variables and `.env` files.

### Key Environment Variables
| Variable | Default | Description |
| :--- | :--- | :--- |
| `DEPLOY_MODE` | `selfhost` | `selfhost` (no auth/quota) or `hosted` (OAuth/Invite/Quota). |
| `OPENAI_API_KEY` | (empty) | API key for the primary LLM provider. |
| `DATABASE_URL` | `sqlite:///...` | SQLAlchemy connection string. |
| `JWT_SECRET_KEY` | `CHANGE-ME...` | Secret for signing session tokens. **Must be changed in prod.** |
| `SCNGS_DATA_DIR` | `data` | Directory for SQLite DBs and exported worldpacks. |

### The `Settings` Class
The `Settings` class [app/config.py:24-129]() defines all tunable parameters, including AI safety fuses, lorebook token budgets, and bootstrap window sizes. It implements a custom source priority: in production or hosted mode, system environment variables override `.env` files to prevent accidental security downgrades [app/config.py:139-157]().

Sources: [app/config.py:24-129](), [.env.example:1-41](), [app/config.py:139-157]()

---

## Deployment Modes

The system behavior changes significantly based on the `DEPLOY_MODE` setting.

### 1. Selfhost Mode (`selfhost`)
*   **Authentication**: Automatically logs in as a default "Admin" user.
*   **Quota**: No quota enforcement; users have unlimited AI generations.
*   **Database**: Typically uses SQLite.
*   **Purpose**: Private local usage or small-scale private servers.

### 2. Hosted Mode (`hosted`)
*   **Authentication**: Requires GitHub OAuth [app/api/auth.py:83-100]() or an `INVITE_CODE` [app/api/auth.py:47-50]().
*   **Quota System**: Enforces `INITIAL_QUOTA` and manages `QuotaReservation` objects to prevent over-spending [app/core/auth.py:51-68]().
*   **Safety Fuses**: Enables `AI_HARD_STOP_USD` and user capacity limits [app/config.py:95-101]().

**Data Flow: Configuration to Application Behavior**

This diagram shows how the `Settings` class influences the logic branching within the `auth` and `llm` subsystems.

```mermaid
graph LR
    subgraph "Config Entity Space (app/config.py)"
        S["Settings Class"]
        DM["Settings.deploy_mode"]
        JK["Settings.jwt_secret_key"]
    end

    subgraph "Auth Logic (app/core/auth.py)"
        GDCU["get_current_user_or_default"]
        AT["create_access_token"]
        QF["_raise_quota_http_error"]
    end

    subgraph "API Layer (app/api/auth.py)"
        INV["invite_endpoint"]
        GHA["github_oauth_callback"]
    end

    DM -- "if selfhost" --> GDCU
    DM -- "if hosted" --> INV
    DM -- "if hosted" --> GHA
    JK --> AT
    DM -- "if hosted" --> QF
```
Sources: [app/config.py:24-30](), [app/core/auth.py:87-91](), [app/api/auth.py:38-100](), [app/core/auth.py:51-68]()

---

## Database Initialization

On startup, the application ensures the database is ready via a bootstrap process.

1.  **Alembic Migrations**: The system runs migrations to ensure the schema is up-to-date.
2.  **Selfhost Provisioning**: If `DEPLOY_MODE` is `selfhost`, the system calls `ensure_selfhost_database_ready` (via `app/database.py`) to create the default user and initial workspace if they do not exist.
3.  **Auth Identities**: For `hosted` mode, the system uses the `AuthIdentity` model [app/models.py]() to map external provider IDs (GitHub, Invite Nicknames) to internal `User` records [alembic/versions/032_add_auth_identities.py:34-47]().

Sources: [alembic/versions/032_add_auth_identities.py:34-47](), [app/api/auth.py:35-36](), [app/core/auth.py:196-220]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/models.py
- app/selfhost_db_bootstrap.py
- docs/screenshot.png
- pyproject.toml
- tests/indexing/test_builder.py
- tests/test_chapter_crud.py
- tests/test_events_transaction.py
- tests/test_selfhost_db_bootstrap.py
- uv.lock

</details>



NovelWriter (NovWr) is built as a modern web application featuring a decoupled **FastAPI** backend and a **React 19** frontend. The architecture is designed to support two distinct operating modes: **Self-host** (local-first, single-user) and **Hosted** (multi-tenant, quota-managed) [README.md:181-188]().

## System Overview

The system follows a standard Single Page Application (SPA) pattern where the frontend is served by the backend in production, while maintaining a clear API boundary for development and extensibility.

### Component Diagram: Request Lifecycle

This diagram illustrates the flow of a request from the React frontend through the FastAPI middleware stack to the core business logic and persistence layer.

Title: Request Lifecycle and Middleware Stack
```mermaid
graph TD
    subgraph Client_Space ["Client Space (web/)"]
        "React_SPA"["React 19 SPA"]
        "Browser_Fetch"["authFetch / streamContinuation"]
    end

    subgraph Backend_Gateway ["Backend Gateway (app/main.py)"]
        "FastAPI_App"["FastAPI Instance"]
        "CORS"["CORSMiddleware"]
        "RateLimit"["SlowAPI RateLimiter"]
        "RequestLog"["Structlog Middleware"]
    end

    subgraph API_Layer ["API Layer (app/api/)"]
        "Auth_Dep"["get_current_user_or_default"]
        "Routers"["APIRouters (novels, world, auth)"]
    end

    subgraph Core_Logic ["Core Logic (app/core/)"]
        "AI_Engine"["AI Generation Engine"]
        "World_Model"["World Model Logic"]
        "Indexing"["Window Indexing"]
    end

    subgraph Persistence ["Persistence Layer"]
        "SQLAlchemy"["SQLAlchemy ORM"]
        "DB"["SQLite / PostgreSQL"]
    end

    "React_SPA" --> "Browser_Fetch"
    "Browser_Fetch" -- "HTTP Request" --> "CORS"
    "CORS" --> "RateLimit"
    "RateLimit" --> "RequestLog"
    "RequestLog" --> "FastAPI_App"
    "FastAPI_App" --> "Auth_Dep"
    "Auth_Dep" --> "Routers"
    "Routers" --> "Core_Logic"
    "Core_Logic" --> "SQLAlchemy"
    "SQLAlchemy" --> "DB"
```
Sources: [app/main.py:1-50](), [web/src/services/api.ts:1-100](), [pyproject.toml:11-28]()

---

## Backend Architecture (`app/`)

The backend is implemented in Python 3.13+ using **FastAPI** [pyproject.toml:10-13](). It manages the AI pipeline, world model consistency, and data persistence.

### Core Components
- **`app/main.py`**: The entry point that initializes the FastAPI application, mounts middleware, and includes all sub-routers [app/main.py:1-50]().
- **`app/models.py`**: Defines the system schema using **SQLAlchemy** ORM. Key entities include `Novel`, `Chapter`, `WorldEntity`, and `User` [app/models.py:24-170]().
- **`app/database.py`**: Manages the database engine and session factory, supporting both SQLite (default for self-hosting) and PostgreSQL [app/config.py:234-235]().
- **`app/api/`**: Contains the RESTful endpoint definitions, organized by domain (e.g., `novels.py`, `world.py`) [README.md:254-258]().

### Middleware and Security
1. **CORS**: Configured to allow cross-origin requests during development (e.g., from Vite's port 5173) [app/main.py:1-20]().
2. **Rate Limiting**: Implemented via `SlowAPI` to prevent brute-force attacks and API abuse [pyproject.toml:24]().
3. **Request Logging**: Uses `structlog` for structured, machine-readable telemetry [pyproject.toml:26]().
4. **Health Endpoint**: A `/api/health` endpoint is provided for container orchestration and `novwr doctor` diagnostic checks [README.md:152-155]().

Sources: [app/main.py:1-50](), [app/models.py:1-170](), [README.md:240-265]()

---

## Data Architecture & Migrations

NovWr uses **Alembic** for database schema migrations, ensuring that the underlying SQLite or PostgreSQL database stays in sync with the `SQLAlchemy` models.

### Self-Host Bootstrap Logic
For self-hosted deployments, the system includes a specialized bootstrap utility: `app/selfhost_db_bootstrap.py`. This script handles:
- **Automatic Initialization**: Creating the database schema if it doesn't exist [app/selfhost_db_bootstrap.py:202-209]().
- **Version Stamping**: Marking a fresh database with the current Alembic "head" revision [app/selfhost_db_bootstrap.py:216-217]().
- **Legacy Migration**: Detecting older, unversioned schemas and upgrading them to a versioned state [app/selfhost_db_bootstrap.py:219-223]().

Title: Database Entity Relationship (Core)
```mermaid
erDiagram
    "User" ||--o{ "Novel" : owns
    "Novel" ||--o{ "Chapter" : contains
    "Novel" ||--o{ "WorldEntity" : defines
    "Novel" ||--o{ "LoreEntry" : references
    "WorldEntity" ||--o{ "WorldEntityAttribute" : has
    "WorldEntity" ||--o{ "WorldRelationship" : participates
    "Chapter" ||--o{ "Continuation" : generates
    "Novel" ||--o| "BootstrapJob" : processes
```
Sources: [app/models.py:24-170](), [app/selfhost_db_bootstrap.py:13-32]()

---

## Frontend Architecture (`web/`)

The frontend is a **React 19** application built with **TypeScript** and **Tailwind CSS** [README.md:240-247]().

### Structure and State
- **Vite**: Used as the build tool and development server [README.md:222]().
- **React Query**: Handles server state management and caching for API requests [README.md:245]().
- **Workspaces**: The UI is divided into two primary workspaces:
    - **Studio**: The writing environment for chapter management and AI generation [README.md:77-78]().
    - **Atlas**: The world-building environment for managing entities and relationships [README.md:78-79]().

### SPA Serving
In production (Docker/Self-host), the FastAPI backend is configured to serve the static assets of the React application. This allows the entire platform to run as a single containerized process listening on a single port (default `8000`) [README.md:183-184]().

Sources: [README.md:36-38](), [README.md:214-222](), [README.md:259-261]()

---

## Request Execution Flow

When a user triggers an action (e.g., "Continue Writing"), the following data flow occurs:

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `web/src/services/api.ts` | Frontend sends a POST request with JWT/BYOK headers [web/src/services/api.ts:1-50](). |
| 2 | `app/main.py` | Middleware validates CORS and Rate Limits [app/main.py:1-50](). |
| 3 | `app/api/novels.py` | Router invokes the dependency `get_current_user_or_default` for auth [app/api/novels.py:1-20](). |
| 4 | `app/core/ai_engine.py` | Backend assembles context (World Model + Lore) and calls the LLM [README.md:71-74](). |
| 5 | `app/database.py` | SQLAlchemy persists the resulting `Continuation` to the DB [app/models.py:90-102](). |
| 6 | `web/src/pages/Studio` | Frontend receives the stream (SSE/NDJSON) and updates the UI [README.md:77-78](). |

Sources: [app/main.py:1-50](), [app/models.py:90-102](), [README.md:71-78]()

---

# Page: Backend — Core Systems

# Backend — Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/models.py
- app/schemas.py
- app/selfhost_db_bootstrap.py
- tests/test_chapter_crud.py
- tests/test_selfhost_db_bootstrap.py
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/lib/postcheckWarnings.ts
- web/src/lib/warningMessages.ts
- web/src/types/api.ts

</details>



The NovelWriter backend is a **FastAPI** application designed to manage the lifecycle of a novel, from initial draft ingestion to AI-assisted expansion. It coordinates a complex interplay between traditional relational data (SQLAlchemy), high-performance text matching (Aho-Corasick), and large language model (LLM) orchestration.

## System Architecture Overview

The backend is structured into several functional layers that separate data persistence, business logic, and the external API.

### Core Components and Code Mapping
The following diagram illustrates the relationship between logical backend systems and their primary implementation files.

**Backend System Map**
```mermaid
graph TD
    subgraph "API Layer"
        R_Nov["novels.py (Router)"]
        R_Wld["world.py (Router)"]
        R_Cop["copilot.py (Router)"]
    end

    subgraph "Core Logic"
        LLM["AI Generation Engine (llm.py)"]
        WM["World Model (world/)"]
        PQ["Prose Quality (prose_check.py)"]
        LM["Lore Manager (lorebook/)"]
    end

    subgraph "Data Persistence"
        ORM["SQLAlchemy Models (models.py)"]
        DB[("SQLite/PostgreSQL")]
    end

    R_Nov --> LLM
    R_Nov --> PQ
    R_Wld --> WM
    R_Cop --> WM
    LLM --> LM
    WM --> ORM
    ORM --> DB
```
Sources: [app/api/novels.py:1-50](), [app/models.py:24-100](), [app/schemas.py:17-40]()

---

## Subsystem Directories

### [Data Models & Database](#2.1)
The persistence layer uses **SQLAlchemy ORM**. The schema is centered around the `Novel` entity, which serves as the root for `Chapter`, `WorldEntity`, and `LoreEntry` records. A critical feature of the database layer is the **Self-host Bootstrap Logic**, which ensures that local SQLite databases are automatically migrated to the latest schema version on startup without manual CLI intervention.
*   **Key Entities**: `Novel`, `Chapter`, `WorldEntity`, `WorldRelationship`, `User`.
*   **Logic**: `ensure_selfhost_database_ready` handles unversioned schema upgrades for self-hosted users.
*   **For details, see [Data Models & Database](#2.1)**.

Sources: [app/models.py:24-160](), [app/selfhost_db_bootstrap.py:183-220]()

### [API Layer](#2.2)
The API is built with **FastAPI** and utilizes Pydantic schemas for strict request/response validation. It implements dependency injection for authentication and novel access control (`verify_novel_access`).
*   **Key Routers**: `/api/novels`, `/api/world`, `/api/copilot`, `/api/lorebook`.
*   **For details, see [API Layer](#2.2)**.

Sources: [app/schemas.py:17-130](), [app/api/novels.py:1-20]()

### [Authentication & Quota System](#2.3)
The system supports two deployment modes:
1.  **Self-hosted**: Single-user mode with no quotas.
2.  **Hosted**: Multi-tenant mode with GitHub OAuth, JWT-based sessions, and a three-step Quota Reservation lifecycle (`reserve` → `charge` → `finalize`) to prevent AI spend overruns.
*   **For details, see [Authentication & Quota System](#2.3)**.

Sources: [app/models.py:146-175](), [app/schemas.py:247-260]()

### [AI Generation Engine](#2.4)
This engine manages the `continue_novel` pipeline. It handles prompt assembly, context window management, and the actual LLM interaction. It supports **Bring Your Own Key (BYOK)** via custom headers and implements semaphores to limit concurrent AI generations.
*   **For details, see [AI Generation Engine](#2.4)**.

Sources: [app/schemas.py:130-157](), [app/schemas.py:207-210]()

### [Prose Quality Checks & Post-generation Validation](#2.5)
Post-generation, the backend runs two validation layers:
1.  **Prose Check**: Deterministic Python logic to detect repetitive n-grams or abnormal sentence lengths.
2.  **Continuation Postcheck**: Regex-based detection of "lore drift" (e.g., using a character name that hasn't been introduced or contradicts the world model).
*   **For details, see [Prose Quality Checks & Post-generation Validation](#2.5)**.

Sources: [app/schemas.py:172-193](), [web/src/lib/postcheckWarnings.ts:33-64]()

### [World Model — Backend Logic](#2.6)
The World Model is the "Source of Truth" for the novel's universe. It tracks entities and their relationships. The **Lorebook** is a performance-optimized subset of this data, using an **Aho-Corasick automaton** to perform keyword matching in `<10ms` for real-time context injection during AI generation.
*   **Logic**: `canonicalize_relationship_label` ensures consistency in how entities relate.
*   **For details, see [World Model — Backend Logic](#2.6) and [Lorebook & Context Injection](#2.7)**.

Sources: [app/models.py:104-144](), [app/schemas.py:218-246](), [web/src/types/api.ts:123-185]()

---

## Data Flow: From Request to Response

The following diagram bridges the **Natural Language Space** (User Input) to the **Code Entity Space** (Internal Models and Logic).

**Generation Request Lifecycle**
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant A as API (novels.py)
    participant C as Context (assemble_writer_context)
    participant L as Lore (LoreManager)
    participant G as LLM (AIClient)
    participant V as Validator (prose_check.py)

    U->>A: POST /api/novels/{id}/chapters/{num}/continue
    Note over A: verify_novel_access()
    A->>C: assemble_writer_context()
    C->>L: Match Keywords (Aho-Corasick)
    L-->>C: LoreEntry Fragments
    C->>G: Send Prompt + Context
    G-->>A: Raw Text Stream
    A->>V: prose_check(text)
    V-->>A: List[ProseWarning]
    A->>U: NDJSON (Content + Warnings)
```
Sources: [app/api/novels.py:1-50](), [app/schemas.py:194-210](), [web/src/types/api.ts:63-114]()

## Core Backend Entities (Summary Table)

| Entity | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Novel** | `app.models.Novel` | Root container; tracks `window_index` and language. |
| **Chapter** | `app.models.Chapter` | Individual story segments; used for context assembly. |
| **WorldEntity** | `app.models.WorldEntity` | Characters, locations, or items in the world model. |
| **LoreEntry** | `app.models.LoreEntry` | Injected snippets triggered by keywords (`LoreKey`). |
| **DerivedAssetJob** | `app.models.DerivedAssetJob` | Background tasks for building search indices. |

Sources: [app/models.py:24-144](), [app/selfhost_db_bootstrap.py:77-90]()

---

# Page: Data Models & Database

# Data Models & Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/030_add_derived_asset_jobs.py
- alembic/versions/031_add_chapter_source_metadata.py
- app/models.py
- app/selfhost_db_bootstrap.py
- tests/bootstrap/test_safety_fuses.py
- tests/conftest.py
- tests/test_chapter_crud.py
- tests/test_migration_031_chapter_source_metadata_preserves_titles.py
- tests/test_selfhost_db_bootstrap.py
- web/src/__tests__/chaptersPlainText.test.ts
- web/src/__tests__/useDeleteChapter.test.ts
- web/src/hooks/novel/useDeleteChapter.ts
- web/src/lib/chaptersPlainText.ts

</details>



This section provides a technical reference for the NovelWriter (NovWr) data layer. The system utilizes SQLAlchemy ORM for database interactions and Alembic for schema versioning. It supports both SQLite (default for self-hosting) and PostgreSQL (for hosted environments).

## Core Entity Relationship Diagram

The following diagram illustrates the primary data models and their relationships, bridging the "Natural Language Space" (Novels, Chapters, Lore) to the "Code Entity Space" (`Novel`, `Chapter`, `LoreEntry`).

### Model Relationships
```mermaid
erDiagram
    "User" ||--o{ "Novel" : owns
    "User" ||--o{ "AuthIdentity" : "has identities"
    "User" ||--o{ "TokenUsage" : consumes
    "Novel" ||--o{ "Chapter" : contains
    "Novel" ||--o{ "LoreEntry" : "defines lore"
    "Novel" ||--o{ "WorldEntity" : "contains entities"
    "Novel" ||--o{ "WorldRelationship" : "defines relations"
    "Novel" ||--o{ "WorldSystem" : "governs rules"
    "Novel" ||--o| "BootstrapJob" : "processed by"
    "Novel" ||--o{ "DerivedAssetJob" : "generates assets"
    "LoreEntry" ||--o{ "LoreKey" : "triggered by"
    "WorldEntity" ||--o{ "WorldEntityAttribute" : "described by"
    "CopilotSession" ||--o{ "CopilotRun" : "contains runs"
    "Novel" ||--o{ "CopilotSession" : "analyzed by"
```
Sources: [app/models.py:24-175](), [app/models.py:220-300]()

---

## SQLAlchemy Models Reference

### Novel & Narrative Structure
The `Novel` model serves as the root aggregate for all content and metadata.

| Class | Table Name | Key Attributes | Role |
| :--- | :--- | :--- | :--- |
| `Novel` | `novels` | `language`, `window_index`, `window_index_revision` | Root container. Tracks the "Window Index" binary used for AI context. [app/models.py:24-56]() |
| `Chapter` | `chapters` | `chapter_number`, `content`, `source_chapter_label` | Individual story segments. Stores both user-edited titles and raw source metadata. [app/models.py:58-75]() |
| `Outline` | `outlines` | `chapter_start`, `chapter_end`, `outline_text` | High-level plot summaries covering specific chapter ranges. [app/models.py:77-88]() |
| `Continuation` | `continuations` | `content`, `prompt_used`, `rating` | AI-generated prose fragments stored for variant selection or feedback. [app/models.py:90-102]() |

### World Model & Lorebook
These models represent the "World Model" state used to maintain consistency during AI generation.

| Class | Table Name | Key Attributes | Role |
| :--- | :--- | :--- | :--- |
| `WorldEntity` | `world_entities` | `name`, `entity_type`, `visibility`, `origin` | Characters, locations, or items. `origin` tracks if manual or AI-extracted. [app/models.py:220-244]() |
| `WorldEntityAttribute` | `world_entity_attributes` | `key`, `value_truth`, `surface` | Specific traits (e.g., "Hair Color"). `surface` is the prose-friendly version. [app/models.py:246-261]() |
| `WorldRelationship` | `world_relationships` | `source_id`, `target_id`, `label_canonical` | Directed links between entities (e.g., "A is the father of B"). [app/models.py:263-281]() |
| `LoreEntry` | `lore_entries` | `uid`, `content`, `priority`, `token_budget` | Injectable context fragments for the LLM. [app/models.py:104-128]() |
| `LoreKey` | `lore_keys` | `keyword`, `is_regex` | Triggers for `LoreEntry` injection via Aho-Corasick matching. [app/models.py:129-144]() |

### Background Jobs & Tasks
NovWr uses specialized tables to manage long-running AI and indexing tasks.

| Class | Table Name | Key Attributes | Role |
| :--- | :--- | :--- | :--- |
| `BootstrapJob` | `bootstrap_jobs` | `status`, `mode`, `draft_policy`, `progress` | Orchestrates initial entity extraction from a novel. [app/models.py:348-376]() |
| `DerivedAssetJob` | `derived_asset_jobs` | `asset_kind`, `target_revision`, `lease_owner` | Manages "Window Index" rebuilding and other derived artifacts. [app/models.py:381-412]() |

### User, Auth & Quota
Handles identity management and resource consumption, especially in "Hosted" mode.

| Class | Table Name | Key Attributes | Role |
| :--- | :--- | :--- | :--- |
| `User` | `users` | `username`, `role`, `generation_quota` | Primary user record. [app/models.py:146-162]() |
| `AuthIdentity` | `auth_identities` | `provider`, `provider_user_id` | Links external identities (e.g., GitHub) to a local `User`. [app/models.py:163-181]() |
| `TokenUsage` | `token_usage` | `model`, `total_tokens`, `cost_estimate` | Detailed audit log of AI spending per user. [app/models.py:441-464]() |

---

## Database Bootstrap Logic

In self-hosted environments, the application must ensure the database is initialized and migrated to the latest version without manual intervention. This is handled by `ensure_selfhost_database_ready` in `app/selfhost_db_bootstrap.py`.

### Self-Host Initialization Flow
```mermaid
graph TD
    START["Call ensure_selfhost_database_ready"] --> CHECK_CORE{"Core tables exist? (novels, chapters)"}
    CHECK_CORE -- "No" --> BOOTSTRAP["_reset_incomplete_bootstrap & metadata.create_all"]
    BOOTSTRAP --> STAMP_HEAD["alembic stamp head"]
    
    CHECK_CORE -- "Yes" --> CHECK_ALEMBIC{"'alembic_version' table exists?"}
    CHECK_ALEMBIC -- "No" --> CHECK_COLUMNS{"Missing required columns?"}
    
    CHECK_COLUMNS -- "None" --> STAMP_HEAD
    CHECK_COLUMNS -- "Partial" --> MATCH_BASELINE{"Match unversioned baseline?"}
    
    MATCH_BASELINE -- "Found" --> STAMP_BASE["alembic stamp baseline_rev"]
    STAMP_BASE --> UPGRADE_HEAD["alembic upgrade head"]
    
    MATCH_BASELINE -- "None" --> ERROR["Raise RuntimeError"]
    
    CHECK_ALEMBIC -- "Yes" --> UPGRADE_HEAD
    STAMP_HEAD --> END["Database Ready"]
    UPGRADE_HEAD --> END
```
Sources: [app/selfhost_db_bootstrap.py:183-222](), [tests/test_selfhost_db_bootstrap.py:28-141]()

### Key Functions
*   `ensure_selfhost_database_ready`: The main entry point that detects the database state and applies stamps or upgrades. [app/selfhost_db_bootstrap.py:183-191]()
*   `_missing_required_columns`: Inspects the schema to identify if the current database is "unversioned" but contains data. [app/selfhost_db_bootstrap.py:141-153]()
*   `_matching_unversioned_upgrade_baseline`: Compares missing columns against known historical snapshots (`_UNVERSIONED_AUTO_UPGRADE_BASELINES`) to find a safe starting point for migrations. [app/selfhost_db_bootstrap.py:169-180]()

---

## Migration History & Patterns

The codebase uses Alembic for incremental schema changes. A critical pattern in NovWr migrations is preserving user-edited data during schema shifts.

### Example: Migration 031 (Chapter Source Metadata)
Migration `031` introduced `source_chapter_label` and `source_chapter_number` to the `chapters` table.
*   **Purpose**: To stop overloading the `title` field with raw import labels (e.g., "Chapter 1"), allowing users to set a custom title while keeping the original reference. [alembic/versions/031_add_chapter_source_metadata.py:1-12]()
*   **Constraint**: The migration must not rewrite existing `title` values, as they may contain user edits. [tests/test_migration_031_chapter_source_metadata_preserves_titles.py:48-70]()

### Derived Asset Jobs (Migration 030)
This migration introduced the `derived_asset_jobs` table to replace transient locks with durable, row-based job tracking for assets like the `window_index`. [alembic/versions/030_add_derived_asset_jobs.py:1-9]()

Sources: [alembic/versions/031_add_chapter_source_metadata.py:23-50](), [alembic/versions/030_add_derived_asset_jobs.py:31-51]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- alembic/versions/032_add_auth_identities.py
- app/api/auth.py
- app/api/copilot.py
- app/api/novels.py
- app/core/auth.py
- app/core/copilot/run_store.py
- app/core/copilot/tool_loop.py
- app/core/prose_check.py
- app/schemas.py
- tests/test_continue_endpoint.py
- tests/test_github_oauth_login.py
- tests/test_invite_quota.py
- tests/test_prose_check.py
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/lib/generationResultsDebugStorage.ts
- web/src/lib/postcheckWarnings.ts
- web/src/lib/warningMessages.ts
- web/src/types/api.ts

</details>



The API layer serves as the entry point for all frontend interactions, providing a RESTful interface built on **FastAPI**. It manages the lifecycle of novel content, world-building data, AI generations, and authentication across two deployment modes: `selfhost` and `hosted`.

## Architecture Overview

The API is organized into functional routers located in `app/api/`. Each router handles a specific domain of the system. Data flow typically follows a pattern of:
1.  **Request Validation**: Using Pydantic schemas defined in `app/schemas.py`.
2.  **Dependency Injection**: Handling database sessions, user authentication, and access control.
3.  **Core Logic Invocation**: Calling services in `app/core/` (e.g., `generator.py`, `world/`).
4.  **Response Serialization**: Returning structured JSON or Streaming Responses for AI output.

### Request Data Flow
The following diagram illustrates the path of a continuation request through the API layer.

**Continuation Request Flow**
```mermaid
graph TD
    User["Client (React)"] -- "POST /api/novels/{id}/continue" --> Router["app/api/novels.py"]
    Router -- "Depends(get_current_user_or_default)" --> Auth["app/core/auth.py"]
    Router -- "Depends(get_db)" --> DB["app/database.py"]
    Router -- "verify_novel_access" --> Access["Access Check"]
    Access -- "Success" --> Context["app/core/context_assembly.py"]
    Context -- "Assemble Prompt" --> Gen["app/core/generator.py"]
    Gen -- "LLM Request" --> AI["AIClient"]
    AI -- "Prose Content" --> PostCheck["app/core/continuation_postcheck.py"]
    PostCheck -- "Warnings" --> Router
    Router -- "ContinueResponse (JSON/SSE)" --> User
```
Sources: [app/api/novels.py:75-75](), [app/api/novels.py:445-450](), [app/core/generator.py:1-20]()

---

## Core Routers

### 1. Novels Router (`/api/novels`)
The primary router for managing manuscript content and AI prose generation.

*   **Manuscript Management**: Handles CRUD for `Novel` and `Chapter` models.
*   **Uploads**: Supports file parsing via `parse_novel_file` [app/api/novels.py:42-42]().
*   **Continuation**: The `/continue` endpoint supports both synchronous JSON responses and Server-Sent Events (SSE) for streaming via `continue_novel_stream` [app/api/novels.py:53-53]().
*   **Window Indexing**: Manages the lifecycle of derived search artifacts used for context retrieval [app/api/novels.py:55-62]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/{id}/continue` | POST | Generates prose continuations with World Model context. |
| `/{id}/chapters` | GET/POST | Lists or creates chapters. |
| `/upload` | POST | Processes text files into novel entities. |
| `/{id}/window-index/rebuild` | POST | Enqueues a background job to update the search index. |

Sources: [app/api/novels.py:75-198](), [app/schemas.py:130-156]()

### 2. World Router (`/api/novels/{id}/world`)
Manages the **World Model**, including entities, relationships, and systems.

*   **CRUD Operations**: Fine-grained control over `WorldEntity`, `WorldRelationship`, and `WorldSystem`.
*   **World Generation**: The `/generate` endpoint accepts free-text descriptions and uses LLMs to extract structured world data [web/src/types/api.ts:187-190]().
*   **Visibility Control**: Supports `active`, `reference`, and `hidden` visibility levels to manage what the LLM "sees" during prose generation [app/schemas.py:9-9]().

Sources: [web/src/types/api.ts:117-185](), [app/api/novels.py:21-25]()

### 3. Auth Router (`/api/auth`)
Implements the dual-mode authentication system.

*   **Self-host Mode**: Automatically logs in a default admin user; registration is typically disabled.
*   **Hosted Mode**: Supports GitHub OAuth and Invite Code registration [app/api/auth.py:47-49]().
*   **Quota Management**: Tracks `generation_quota` and manages `QuotaReservation` records to prevent over-usage [app/core/auth.py:25-25]().

Sources: [app/api/auth.py:38-90](), [app/core/auth.py:116-121]()

---

## Dependency Injection & Security

The API utilizes FastAPI's dependency system to enforce security and data integrity.

### Key Dependencies
*   **`get_db`**: Provides a SQLAlchemy `Session` that is automatically closed after the request [app/database.py:19-19]().
*   **`get_current_user_or_default`**: In `selfhost` mode, returns the default user. In `hosted` mode, validates the JWT from the `novwr_session` cookie [app/core/auth.py:64-65]().
*   **`verify_novel_access`**: Ensures that in `hosted` mode, users can only access novels they own [app/api/novels.py:184-192]().
*   **`check_generation_quota`**: A fuse that blocks `/continue` requests if the user has exhausted their AI tokens [app/api/novels.py:66-66]().

**Code Entity Association**
```mermaid
classDiagram
    class APIRouter {
        +novels
        +world
        +auth
        +copilot
    }
    class Dependencies {
        +get_db()
        +get_current_user_or_default()
        +verify_novel_access()
    }
    class Schemas {
        +ContinueRequest
        +NovelResponse
        +WorldEntityDetail
    }
    APIRouter --> Dependencies : uses
    APIRouter --> Schemas : validates
```
Sources: [app/api/novels.py:184-194](), [app/schemas.py:17-41]()

---

## Error Handling & Validation

The API uses a standardized error response format defined by `ErrorResponse` [app/schemas.py:212-213]().

### Validation Patterns
1.  **Field Normalization**: Pydantic `@field_validator` decorators are used to normalize language codes and visibility strings before they reach the database [app/schemas.py:22-26]().
2.  **Business Logic Fuses**: Custom exceptions (e.g., `HTTP_429_TOO_MANY_REQUESTS` for quota exhaustion) provide clear feedback to the frontend [app/core/auth.py:51-68]().
3.  **Defensive Deletion**: The `_safe_delete_where` helper in the novels router prevents transaction poisoning during deletions in environments with schema drift [app/api/novels.py:86-136]().

### Post-Generation Warnings
The `/continue` endpoint returns non-blocking warnings within the `debug` field of the response:
*   **`drift_warnings`**: Detected lore inconsistencies (e.g., character name spelling drift) [app/schemas.py:179-186]().
*   **`prose_warnings`**: Quality issues like repeated n-grams or abnormal sentence lengths, calculated by `prose_check_continuation` [app/core/prose_check.py:10-10]().

Sources: [app/api/novels.py:45-46](), [app/schemas.py:194-206](), [app/core/prose_check.py:4-13]()

---

# Page: Authentication & Quota System

# Authentication & Quota System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- alembic/versions/032_add_auth_identities.py
- app/api/auth.py
- app/core/auth.py
- tests/test_continue_quota.py
- tests/test_github_oauth_login.py
- tests/test_hosted_byok_contract.py
- tests/test_invite_quota.py
- web/src/__tests__/Login.test.tsx
- web/src/pages/Login.tsx

</details>



NovelWriter implements a dual-mode authentication and resource management system designed to support both local-first privacy (Self-Host) and multi-user managed environments (Hosted). The system transitions between these modes based on the `DEPLOY_MODE` environment variable.

## Dual-Mode Architecture

The system's behavior is governed by the `Settings.deploy_mode` property `[app/config.py:117-120]()`.

| Feature | Self-Host Mode (`selfhost`) | Hosted Mode (`hosted`) |
| :--- | :--- | :--- |
| **Default User** | Automatically logs in as `default` user `[app/core/auth.py:228-231]()`. | Requires valid JWT session or OAuth flow. |
| **Registration** | Open `/api/auth/register` `[app/api/auth.py:42-45]()`. | Disabled (405 Method Not Allowed) `[tests/test_invite_quota.py:72-77]()`. |
| **Auth Providers** | Username/Password only. | GitHub OAuth and Invite Codes. |
| **Data Isolation** | No isolation; all users see all novels `[tests/test_hosted_byok_contract.py:111-157]()`. | Strict `owner_id` filtering on all resources `[tests/test_hosted_byok_contract.py:77-108]()`. |
| **Quota System** | Disabled; infinite generation. | Enabled; requires `generation_quota` balance. |

### Identity Resolution Flow
The following diagram illustrates how the system resolves a user identity across different deployment modes and providers.

**Identity Resolution Logic**
```mermaid
graph TD
    Start["Request to /api/auth/me"] --> Mode{"DEPLOY_MODE?"}
    Mode -- "selfhost" --> DefaultUser["Return 'default' User (ID: 111)"]
    Mode -- "hosted" --> JWT{"JWT in Cookie/Header?"}
    
    JWT -- "No" --> AuthErr["401 Unauthorized"]
    JWT -- "Yes" --> Verify["jwt.decode(token, secret)"]
    
    Verify -- "Success" --> GetUser["db.query(User).filter(username)"]
    GetUser --> Found{"Found?"}
    Found -- "Yes" --> ReturnUser["Return User Entity"]
    Found -- "No" --> AuthErr
    
    subgraph "Provisioning (OAuth/Invite)"
        Provider["GitHub/Invite"] --> Ident["Check AuthIdentity Table"]
        Ident -- "Exists" --> Update["Update last_login_at"]
        Ident -- "New" --> Provision["Create User + AuthIdentity"]
        Provision --> GrantQuota["Assign INITIAL_QUOTA"]
    end
    Update --> ReturnUser
    GrantQuota --> ReturnUser
```
**Sources:** `[app/core/auth.py:220-255]()`, `[app/api/auth.py:350-385]()`, `[tests/test_hosted_byok_contract.py:55-75]()`.

---

## Authentication Mechanisms

### 1. AuthIdentity & Migration
To support multiple login methods (GitHub, Invite) for a single user account, the system uses the `AuthIdentity` model `[app/models.py:55-70]()`. This decouples the authentication provider from the core `User` record.

*   **Migration 032:** Backfilled legacy invite-only users into the `auth_identities` table to ensure backward compatibility `[alembic/versions/032_add_auth_identities.py:33-84]()`.
*   **Provider Scoping:** Identities are unique per `(provider, provider_user_id)` `[app/models.py:69-69]()`.

### 2. GitHub OAuth Lifecycle
The GitHub flow uses PKCE (Proof Key for Code Exchange) for enhanced security `[app/api/auth.py:199-211]()`.

1.  **Start:** `GET /api/auth/github/start` generates a `state_token` (JWT) and `code_verifier` `[app/api/auth.py:257-285]()`.
2.  **Callback:** `GET /api/auth/github/callback` validates the state, exchanges the code for a GitHub token, and retrieves user info `[app/api/auth.py:288-347]()`.
3.  **Provisioning:** `resolve_or_provision_hosted_user_for_identity` either finds the existing `AuthIdentity` or creates a new `User` and links it `[app/core/auth.py:265-334]()`.

### 3. Invite System
In `hosted` mode, users can "register" via a pre-shared `INVITE_CODE`. This creates a user with a `nickname` and grants them the `INITIAL_QUOTA` (default: 5) `[app/api/auth.py:410-440]()`.

---

## Quota & Reservation System

The Quota System prevents AI resource exhaustion in hosted environments using a **Reserve → Charge → Finalize** lifecycle.

### The Quota Reservation Lifecycle
When a user requests a continuation (AI generation), the system follows this transactional flow:

1.  **Reserve:** `reserve_quota` creates a `QuotaReservation` row and decrements the user's `generation_quota` `[app/core/auth.py:393-424]()`.
2.  **Charge (Optional):** If the LLM call succeeds, the reservation remains active until finalized.
3.  **Finalize/Commit:** On successful completion of the request, the reservation is deleted, and the quota is permanently spent.
4.  **Reconcile (Rollback):** If the request fails before the LLM is called (e.g., safety fuse trip), `reconcile_abandoned_quota_reservations` restores the quota to the user `[app/core/auth.py:449-482]()`.

**Quota Transaction Flow**
```mermaid
sequenceDiagram
    participant U as User (API Client)
    participant R as Router (novels.py)
    participant Q as QuotaService (auth.py)
    participant DB as SQLite/Postgres
    participant L as AIClient (llm.py)

    U->>R: POST /continue
    R->>Q: reserve_quota(db, user, count=1)
    Q->>DB: UPDATE users SET generation_quota = quota - 1
    Q->>DB: INSERT INTO quota_reservations
    DB-->>Q: OK
    R->>L: generate_continuation()
    alt LLM Success
        L-->>R: Text Generated
        R->>Q: reconcile_abandoned_quota_reservations(db, user)
        Note over Q,DB: Deletes reservation; quota stays spent
    else LLM Failure / Timeout
        L-->>R: Error
        R->>Q: reconcile_abandoned_quota_reservations(db, user)
        Q->>DB: UPDATE users SET generation_quota = quota + 1
        Note over Q,DB: Restores quota from reservation
    end
    R-->>U: Response
```
**Sources:** `[app/core/auth.py:393-482]()`, `[app/api/novels.py:440-480]()`, `[tests/test_continue_quota.py:154-185]()`.

### Safety Fuses
The system implements multiple "hard-stop" mechanisms to protect the host:

*   **User Capacity:** `ensure_hosted_user_capacity` blocks new signups if `HOSTED_MAX_USERS` is reached `[app/core/safety_fuses.py:65-75]()`.
*   **AI Spend Hard-Stop:** `ensure_ai_available` blocks generation if the total `cost_estimate` in `TokenUsage` exceeds `AI_HARD_STOP_USD` `[app/core/safety_fuses.py:38-55]()`.
*   **BYOK Exception:** If a user provides their own API key via `x-llm-api-key` headers, the budget hard-stop is bypassed `[app/core/llm_request.py:45-65]()`.

---

## Key Functions & Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `get_current_user_or_default` | `[app/core/auth.py:196-255]()` | Primary dependency for route protection. Handles self-host auto-login. |
| `AuthIdentity` | `[app/models.py:55-70]()` | Links external provider IDs (GitHub UID, Invite Nickname) to internal Users. |
| `QuotaReservation` | `[app/models.py:115-125]()` | Tracks "in-flight" quota usage to prevent loss on server crashes. |
| `decrement_quota` | `[app/core/auth.py:365-385]()` | Atomically reduces user quota with check-constraint logic. |
| `issue_user_session` | `[app/core/auth.py:116-119]()` | Generates JWT and sets the `novwr_session` HTTP-only cookie. |

**Sources:** `[app/core/auth.py:1-482]()`, `[app/models.py:1-150]()`, `[app/api/auth.py:1-450]()`.

---

# Page: AI Generation Engine

# AI Generation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- app/api/llm.py
- app/api/novels.py
- app/core/ai_client.py
- app/core/context_assembly.py
- app/core/continuation_postcheck.py
- app/core/continuation_text.py
- app/core/generator.py
- app/core/llm_request.py
- app/core/prose_check.py
- app/core/safety_fuses.py
- app/core/text/__init__.py
- app/core/text/catalog.py
- app/core/text/zh.py
- app/utils/prompts.py
- tests/test_ai_client.py
- tests/test_continuation_postcheck.py
- tests/test_continuation_text.py
- tests/test_continue_endpoint.py
- tests/test_narrative_constraints.py
- tests/test_prompt_catalog.py
- tests/test_prose_check.py
- tests/test_safety_fuses.py
- web/src/lib/generationResultsDebugStorage.ts

</details>



The AI Generation Engine is the core pipeline responsible for transforming a user's novel state and world model into high-quality prose continuations. It handles context retrieval, token budgeting, prompt assembly, and interaction with Large Language Models (LLMs) while ensuring safety and prose quality.

## Generation Pipeline Overview

The pipeline is triggered by the `POST /api/novels/{novel_id}/continue` endpoint [app/api/novels.py:2281-2283](). It supports both synchronous block returns and Server-Sent Events (SSE) streaming [app/api/novels.py:2348-2351]().

### Data Flow: Request to Prose
The following diagram bridges the high-level generation concepts to the specific code entities involved in the pipeline.

**Prose Generation Sequence**
```mermaid
sequenceDiagram
    participant API as app.api.novels
    participant GEN as app.core.generator
    participant CTX as app.core.context_assembly
    participant AIC as app.core.ai_client.AIClient
    participant SEM as app.core.llm_semaphore

    API->>GEN: continue_novel_stream()
    GEN->>CTX: assemble_writer_context()
    Note over CTX: Aho-Corasick Matching
    CTX-->>GEN: WriterContext (Entities/Rel/Sys)
    GEN->>GEN: _build_continuation_prompt()
    GEN->>SEM: acquire_llm_slot()
    SEM-->>GEN: Slot Granted
    GEN->>AIC: generate_stream(prompt, system_prompt)
    AIC-->>API: AsyncGenerator[str]
    API->>SEM: release_llm_slot()
```
**Sources:** [app/api/novels.py:2348-2351](), [app/core/generator.py:246-248](), [app/core/context_assembly.py:53-55](), [app/core/llm_semaphore.py:20-22]().

---

## Context Assembly & Token Budgeting

Before calling the LLM, the engine must "assemble" the context. This process identifies which parts of the World Model are relevant to the current writing point.

### Entity Matching
The `assemble_writer_context` function uses the `LoreManager` (backed by an Aho-Corasick automaton) to scan the recent chapters for entity names and aliases [app/core/context_assembly.py:53-70](). 

### Budgeting Strategy
To prevent prompt overflow, the engine applies a strict token budget via `apply_writer_context_budget` [app/core/context_assembly.py:245-247]().
1.  **Priority 1: Active Systems**: Rules and world systems are injected first [app/core/context_assembly.py:270-272]().
2.  **Priority 2: Matched Entities**: Characters and items found in the text [app/core/context_assembly.py:285-287]().
3.  **Priority 3: Relationships**: Connections between matched entities [app/core/context_assembly.py:300-302]().

### Prompt Catalog & Localization
Prompts are managed in a central catalog using `PromptKey` [app/core/text/catalog.py:15-20](). The engine supports locale-based fallbacks (e.g., `zh` -> `en` -> `DEFAULT_LOCALE`) [app/core/text/catalog.py:65-70]().

| PromptKey | Purpose | File |
| :--- | :--- | :--- |
| `SYSTEM` | Core writer persona and perspective discipline | [app/core/text/zh.py:14-43]() |
| `CONTINUATION` | The main user message template | [app/core/text/zh.py:48-57]() |
| `OUTLINE` | Structure for chapter summaries | [app/core/text/zh.py:62-84]() |

**Sources:** [app/core/context_assembly.py:53-310](), [app/core/text/catalog.py:10-80](), [app/core/text/zh.py:10-168]().

---

## The LLM Client (`AIClient`)

The `AIClient` in `app/core/ai_client.py` is a wrapper around the OpenAI-compatible SDK. It handles the "Bring Your Own Key" (BYOK) flow by extracting configuration from request headers.

### BYOK Header Flow
If the application is in `hosted` mode or the user provides custom keys, the backend looks for specific `X-LLM-*` headers [app/core/llm_request.py:15-25]():
*   `X-LLM-Base-Url`: The API endpoint.
*   `X-LLM-Api-Key`: The provider API key.
*   `X-LLM-Model`: The specific model ID (e.g., `gpt-4o`, `deepseek-chat`).

### Concurrency Control
To prevent local resource exhaustion or API rate-limiting, the engine uses a `Semaphore` in `app/core/llm_semaphore.py` [app/core/llm_semaphore.py:10-15](). All generation calls must `acquire_llm_slot()` before proceeding [app/core/generator.py:260-262]().

### Safety Fuses
The engine implements several safety fuses in `app/core/safety_fuses.py`:
*   **LLM Spend Hard-Stop**: Prevents further calls if the global or user quota is exceeded [app/core/safety_fuses.py:45-50]().
*   **Availability Check**: `ensure_ai_available` verifies the service is healthy before starting generation [app/api/llm.py:100-101]().

**Sources:** [app/core/ai_client.py:15-50](), [app/core/llm_request.py:10-40](), [app/core/llm_semaphore.py:5-30](), [app/core/safety_fuses.py:10-60]().

---

## Post-Generation Pipeline

Once the LLM returns text, it passes through two validation layers before being presented to the user.

### 1. Prose Quality Checks (`prose_check.py`)
A deterministic, lightweight layer that flags stylistic issues [app/core/prose_check.py:11-13]().
*   **Repeated N-grams**: Detects loops (e.g., "The sun rose. The sun rose.") [app/core/prose_check.py:151-153]().
*   **Abnormal Sentence Length**: Flags run-on sentences [app/core/prose_check.py:265-267]().
*   **Summary Tone**: Detects if the LLM started writing a summary instead of prose [app/core/prose_check.py:310-312]().

### 2. Continuation Postcheck (`continuation_postcheck.py`)
This layer detects "Lore Drift"—when the LLM uses terms that contradict the World Model or invents new entities without permission [app/core/continuation_postcheck.py:10-15](). It uses regex-based pattern matching tailored to the novel's language family (CJK vs. Whitespace) [app/core/continuation_postcheck.py:30-35]().

**Prose Validation Logic**
```mermaid
graph TD
    subgraph "app.core.generator"
        RAW["Raw LLM Output"] --> SAN["_sanitize_continuation_content"]
    end
    
    SAN --> PC["app.core.prose_check.prose_check_continuation"]
    SAN --> CP["app.core.continuation_postcheck.postcheck_continuation"]
    
    PC --> PW["ProseWarning (e.g. repeated_ngram)"]
    CP --> DW["DriftWarning (e.g. unknown_term_quoted)"]
    
    PW --> RES["ContinueResponse.debug"]
    DW --> RES
```
**Sources:** [app/core/prose_check.py:10-350](), [app/core/continuation_postcheck.py:5-200](), [app/core/generator.py:37-49]().

---

## Key Classes and Functions

| Entity | Role | Location |
| :--- | :--- | :--- |
| `continue_novel_stream` | Async generator orchestrating the full pipeline. | [app/core/generator.py:246]() |
| `assemble_writer_context` | Logic for entity matching and relationship retrieval. | [app/core/context_assembly.py:53]() |
| `AIClient` | Wrapper for OpenAI SDK with usage tracking. | [app/core/ai_client.py:102]() |
| `get_llm_config` | Extracts BYOK settings from FastAPI `Request`. | [app/core/llm_request.py:15]() |
| `PromptKey` | Enum for all supported prompt types. | [app/core/text/catalog.py:15]() |
| `LoreManager` | High-performance Aho-Corasick matching engine. | [app/core/lore_manager.py:25]() |

**Sources:** [app/core/generator.py:240-250](), [app/core/context_assembly.py:50-60](), [app/core/ai_client.py:100-110](), [app/core/llm_request.py:10-20](), [app/core/text/catalog.py:10-20]().

---

# Page: Prose Quality Checks & Post-generation Validation

# Prose Quality Checks & Post-generation Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- app/api/novels.py
- app/core/context_assembly.py
- app/core/continuation_postcheck.py
- app/core/prose_check.py
- tests/test_continuation_postcheck.py
- tests/test_continue_endpoint.py
- tests/test_prose_check.py
- web/src/lib/generationResultsDebugStorage.ts

</details>



After the AI Generation Engine produces a continuation, the system executes two parallel validation layers to ensure the output meets quality standards and remains consistent with the established World Model. These checks are deterministic, lightweight, and designed to provide immediate feedback to the author without the latency or cost of additional LLM calls.

## Overview of Validation Layers

The validation process is triggered immediately after the LLM returns a full completion (or completes a stream) in the `continue_novel` and `continue_novel_stream` flows [app/api/novels.py:2074-2114]().

| Layer | Module | Responsibility | Methodology |
| :--- | :--- | :--- | :--- |
| **Prose Check** | `prose_check.py` | Detects structural prose issues (repetitions, length, tone). | N-gram analysis and regex-based structural heuristics. |
| **Continuation Postcheck** | `continuation_postcheck.py` | Detects "Lore Drift" (new entities/terms not in the World Model). | Language-specific regex patterns and Aho-Corasick matching. |

### Data Flow: Generation to Validation

The following diagram illustrates how generated text transitions from the LLM client through the validation filters before being returned to the `NovelStudioPage`.

**Validation Pipeline Integration**
```mermaid
graph TD
    subgraph "AI Generation Engine"
        A["continue_novel()"] --> B["AIClient.generate()"]
    end

    subgraph "Post-generation Validation"
        B --> C{"Validation Logic"}
        C --> D["prose_check_continuation()"]
        C --> E["postcheck_continuation()"]
    end

    subgraph "Code Entities"
        D --- F["app/core/prose_check.py"]
        E --- G["app/core/continuation_postcheck.py"]
    end

    D --> H["ProseWarning List"]
    E --> I["PostcheckWarning List"]

    H --> J["ContinueResponse.debug"]
    I --> J

    J --> K["Frontend: postcheckActiveWarningsStorage"]
```
**Sources:** [app/api/novels.py:2074-2114](), [app/core/prose_check.py:5-13](), [app/core/continuation_postcheck.py:5-12]().

---

## 1. Prose Quality Check (`prose_check.py`)

The `prose_check_continuation` function implements a set of non-blocking rules to catch common AI "hallucinations" related to prose structure [app/core/prose_check.py:10-13]().

### Deterministic Rules

| Rule Code | Description | Thresholds |
| :--- | :--- | :--- |
| `repeated_ngram` | Detects repetitive phrases that often indicate LLM "looping". | 3+ occurrences of 3-6 grams [app/core/prose_check.py:105-107](). |
| `long_paragraph` | Flags paragraphs that may be difficult for readers to parse. | CJK: >600 chars; EN: >250 words [app/core/prose_check.py:203-204](). |
| `abnormal_sentence_length` | Flags individual sentences that are excessively long. | CJK: >200 chars; EN: >60 words [app/core/prose_check.py:265-266](). |
| `summary_tone` | Detects if the AI transitioned from narrative to summary. | Matches cues like "总之" (In summary) or "Eventually..." [app/core/prose_check.py:330-345](). |

### Language Branching Logic
The system branches its analysis based on the `novel_language` to handle different tokenization requirements [app/core/prose_check.py:30-35]().

*   **CJK Family (zh, ja, ko):** Uses character-level n-gram extraction using specific script ranges `\u4e00-\u9fff`, `\u3040-\u30ff`, etc. [app/core/prose_check.py:60-62]().
*   **Whitespace Family (en, etc.):** Uses word-level tokenization and normalization (lowercase) before n-gram counting [app/core/prose_check.py:83-87]().

**Sources:** [app/core/prose_check.py:30-102](), [tests/test_prose_check.py:28-43]().

---

## 2. Continuation Postcheck (`continuation_postcheck.py`)

This layer focuses on **Lore Drift Detection**. It identifies proper nouns, names, or titles in the generated text that do not exist in the current `WorldModel` context [app/core/continuation_postcheck.py:7-9]().

### Implementation Mechanism

1.  **Context Extraction:** The function `_build_known_terms` extracts all confirmed entity names, aliases, and system labels from the `writer_ctx` [app/core/continuation_postcheck.py:139-168]().
2.  **Pattern Matching:** It applies language-specific regex to find "potential" terms (e.g., words in quotes, naming cues like "named X").
3.  **Filtering:** It removes any matches that are found in the "Known Terms" set or the "Stopwords" list (e.g., "Wait!", "Hello") [app/core/continuation_postcheck.py:198-200]().

### Language-Specific Regex Patterns

| Language | Pattern Type | Example Regex / Logic |
| :--- | :--- | :--- |
| **CJK** | Naming Cues | `(?:名为\|称为\|其名)[\u4e00-\u9fff]{2,20}` [app/core/continuation_postcheck.py:33-37](). |
| **English** | Quoted Terms | Capitalized words inside double quotes `[A-Z][a-z]+` [app/core/continuation_postcheck.py:57-59](). |
| **Japanese** | Suffix Cues | `([ぁ-ヿ\u4e00-\u9fff]{2,20})(?:と呼ばれる)` [app/core/continuation_postcheck.py:86-88](). |
| **Korean** | Particle Cues | `([가-힣]{2,20})(?:라고\s*불리는)` [app/core/continuation_postcheck.py:109-111](). |

**Sources:** [app/core/continuation_postcheck.py:22-123](), [tests/test_continuation_postcheck.py:4-102]().

---

## Technical Architecture & State Management

### Error Handling & Graceful Degradation
Validation is considered a "best-effort" auxiliary service. If a validation check fails due to an unexpected error, the system logs the error and returns the continuation without warnings rather than failing the generation request [app/api/novels.py:2116-2130]().

### Frontend Warning Lifecycle
The warnings are returned in the `ContinueResponse` debug field [app/api/novels.py:2104-2114](). The frontend manages these via:
1.  **Persistence:** `saveGenerationResultsDebug` stores warnings in `sessionStorage` keyed by the continuation ID [web/src/lib/generationResultsDebugStorage.ts:58-64]().
2.  **Display:** Warnings are categorized into `drift_warnings` (Lore) and `prose_warnings` (Structure) in the Studio UI [web/src/lib/generationResultsDebugStorage.ts:41-55]().

**Entity Relationship: Validation State**
```mermaid
classDiagram
    class ContinueResponse {
        +List~Continuation~ continuations
        +ContinueDebugSummary debug
    }
    class ContinueDebugSummary {
        +List~PostcheckWarning~ drift_warnings
        +List~ProseWarning~ prose_warnings
        +int context_chapters
    }
    class ProseWarning {
        +string code
        +string message
        +string evidence
        +dict message_params
    }
    class PostcheckWarning {
        +string code
        +string term
        +string evidence
    }

    ContinueResponse *-- ContinueDebugSummary
    ContinueDebugSummary *-- ProseWarning
    ContinueDebugSummary *-- PostcheckWarning
```
**Sources:** [app/schemas.py](), [web/src/lib/generationResultsDebugStorage.ts:35-56](), [tests/test_continue_endpoint.py:213-218]().

---

# Page: World Model — Backend Logic

# World Model — Backend Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/world.py
- data/worldpacks/journey-to-the-west.json
- tests/world/test_generation_quota.py

</details>



The World Model subsystem in `app/core/world/` serves as the centralized repository for a novel's fictional universe. It manages the lifecycle of **Entities**, **Relationships**, and **Systems**, providing the structural backbone for AI context injection and consistency checks.

## Data Model & Visibility

The backend tracks three primary types of world data, each with specific metadata regarding its origin and visibility.

### Entity, Relationship, and System Models
*   **WorldEntity**: Represents a character, location, or object. It contains a list of `WorldEntityAttribute` objects (key-value pairs) and `aliases` for matching in text [app/models.py:280-310]().
*   **WorldRelationship**: A directed edge between two entities (source to target) with a specific `label` [app/models.py:365-385]().
*   **WorldSystem**: Represents abstract concepts, power systems, or organizational hierarchies. It supports different `display_type` values (e.g., `list`, `hierarchy`, `graph`) [app/models.py:395-415]().

### Visibility Levels
The system uses `visibility` to control how data is used by the AI Generation Engine and displayed in the UI [app/world_visibility.py:5-15]():
*   **`active`**: Fully visible to the user and included in LLM prompts.
*   **`reference`**: Visible to the user but omitted from LLM prompts to save token budget.
*   **`hidden`**: Internal "truth" known only to the system/author, never shared with the LLM (useful for plot twists).

### Origin Tracking
Every entry tracks its `origin` [app/schemas.py:104-110]():
*   **`manual`**: Created or modified directly by the user.
*   **`bootstrap`**: Automatically extracted from existing chapters via the Bootstrap Job.
*   **`worldpack`**: Imported from a pre-defined universe file.

---

## Application Layer & CRUD Operations

The system follows a clean architecture pattern where `app/api/world.py` delegates to the `application.py` layer, which in turn utilizes `crud.py` for database interactions.

### Use Case Orchestration
The `app/core/world/application.py` file handles business logic that spans multiple models:
*   **Confirmation/Rejection**: Functions like `batch_confirm_entities` transition "draft" entities (from bootstrap) into "confirmed" status [app/api/world.py:21-27]().
*   **Attribute Management**: Handles reordering and updating entity attributes while maintaining audit trails [app/api/world.py:28-40]().

### Canonicalization
To ensure consistency across automated extraction and manual entry, the system uses `canonicalize_relationship_label`. This function normalizes relationship strings (e.g., "Teacher of" vs "Mentor") to prevent duplicate relationship types in the database.

**World Model Logic Flow**
```mermaid
graph TD
    subgraph "API Layer [app/api/world.py]"
        A["HTTP Request"] --> B["_run_world_operation"]
    end

    subgraph "Application Layer [app/core/world/application.py]"
        B --> C["Use Case Logic"]
        C --> D["Validation & Canonicalization"]
    end

    subgraph "CRUD Layer [app/core/world/crud.py]"
        D --> E["SQLAlchemy Session"]
        E --> F[("SQLite/Postgres")]
    end

    subgraph "Specialized Modules"
        C --> G["Worldpack Importer"]
        C --> H["Generation Engine"]
    end
```
Sources: [app/api/world.py:134-149](), [app/core/world/application.py:1-50](), [app/core/world/crud.py:1-60]()

---

## World Generation from Free Text

The `generate_world_from_text` use case allows users to paste a raw world-building document and have the AI decompose it into structured Entities and Relationships.

### Quota and Safety
In hosted mode, this operation is protected by a quota system. The `POST /api/novels/{id}/world/generate` endpoint checks `check_generation_quota` before execution [app/api/world.py:17-19](). If the LLM is unavailable (503), the quota is not deducted [tests/world/test_generation_quota.py:104-119]().

### Data Flow: Text to Entity
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant A as World API [app/api/world.py]
    participant G as Generation App [app/core/world/generation_application.py]
    participant L as LLM Client [app/core/ai_client.py]

    U->>A: POST /world/generate {text}
    A->>G: generate_world_from_text_use_case()
    G->>L: Request extraction (JSON Schema)
    L-->>G: Structured JSON (Entities/Rel)
    G->>G: Deduplicate against existing world
    G->>A: WorldGenerateResponse
    A-->>U: 200 OK (Drafts Created)
```
Sources: [app/api/world.py:55](), [app/core/world/generation_application.py:1-100](), [tests/world/test_generation_quota.py:138-159]()

---

## Worldpack Import/Export

Worldpacks are standardized JSON files (Schema v1) used to share or seed world models [data/worldpacks/journey-to-the-west.json:2-10]().

### Import Logic
The `import_worldpack_payload` function in `app/core/world/worldpack_import.py` handles:
1.  **Schema Validation**: Ensures the `schema_version` is supported [app/api/world.py:57-64]().
2.  **Conflict Resolution**: Detects if an entity with the same `key` already exists.
3.  **Deep Merge**: Imports entities along with their `aliases` and `attributes`, preserving `truth` and `surface` distinctions [data/worldpacks/journey-to-the-west.json:19-44]().

### Worldpack Structure Example
| Field | Description | Example |
| :--- | :--- | :--- |
| `key` | Unique identifier within the pack | `tang-seng` |
| `name` | Display name | `唐僧` |
| `aliases` | Alternative names for matching | `["三藏", "玄奘"]` |
| `attributes` | List of surface/truth pairs | `{"key": "性格", "surface": "善良"}` |

Sources: [data/worldpacks/journey-to-the-west.json:12-45](), [app/api/world.py:182-199](), [app/core/world/worldpack_import.py:1-100]()

---

# Page: Lorebook & Context Injection

# Lorebook & Context Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/copilot/messages.py
- app/core/generator.py
- app/core/text/__init__.py
- app/core/text/catalog.py
- app/core/text/zh.py
- app/language.py
- app/models.py
- app/selfhost_db_bootstrap.py
- app/utils/prompts.py
- tests/test_chapter_crud.py
- tests/test_prompt_catalog.py
- tests/test_selfhost_db_bootstrap.py

</details>



The Lorebook subsystem is a specialized retrieval-augmented generation (RAG) component designed to inject static world-building details into LLM prompts. Unlike the dynamic **Window Index**, which retrieves recent plot developments, the Lorebook manages explicit definitions of characters, locations, items, and systems. It utilizes an **Aho-Corasick automaton** for high-performance keyword matching to ensure context injection remains under a 10ms overhead.

## Data Models

The Lorebook is defined by two primary SQLAlchemy models in `app/models.py`.

### LoreEntry
The `LoreEntry` represents a single "card" or "article" in the lorebook. It contains the descriptive content to be injected and metadata for managing its lifecycle.
*   **Types**: Character, Location, Item, Faction, Event [app/models.py:108-110]().
*   **Priority**: An integer where lower values indicate higher priority (e.g., `1` for a protagonist). This is used for token budgeting [app/models.py:109-120]().
*   **Token Budget**: A per-entry limit (default 500) to prevent a single large entry from consuming the entire LLM context window [app/models.py:119]().

### LoreKey
The `LoreKey` model defines the triggers for a `LoreEntry`. A single entry can have multiple keys (e.g., "Gandalf", "Mithrandir", "The Grey Pilgrim").
*   **Matching Modes**: Supports plain string matching and is architected for future regex/case-sensitivity support [app/models.py:139-140]().

Sources: [app/models.py:104-144]()

## LoreManager & Performance Matching

The `LoreManager` is responsible for scanning the user's current draft or instruction for keywords and retrieving the corresponding lore. To meet the <10ms performance target, it utilizes the `pyahocorasick` library to build a Finite State Automaton.

### Matching Workflow
1.  **Automaton Construction**: For a given novel, the `LoreManager` fetches all enabled `LoreKey` records and builds an Aho-Corasick trie.
2.  **Scanning**: The text (e.g., the last 2000 characters of the novel) is scanned in a single pass ($O(M)$ complexity, where $M$ is the length of the text).
3.  **Deduplication**: If multiple keys trigger the same `LoreEntry`, it is only injected once.

### Cache Invalidation
The automaton is cached in memory. If a novel's language is changed, the `invalidate_novel_language_caches` helper must be called to refresh the automaton, as tokenization and keyword matching are language-dependent [app/models.py:33-37]().

| Entity | Role |
| :--- | :--- |
| `LoreManager` | High-level orchestrator for keyword matching and entry retrieval. |
| `pyahocorasick.Automaton` | The underlying engine used for $O(M)$ multi-pattern matching. |
| `cache_manager` | Handles the persistence of the compiled automaton for specific `novel_id`s. |

Sources: [app/models.py:129-133](), [app/core/generator.py:22-23]()

## Context Injection Pipeline

Lore is injected into the LLM prompt via the `_build_continuation_prompt` function during the generation lifecycle.

### Injection Logic
1.  **Keyword Extraction**: The system extracts keywords from the `recent_chapters` and the user's current `prompt` [app/core/generator.py:174-185]().
2.  **Priority-Based Budgeting**: If the total size of matched lore entries exceeds the global `world_context` limit, entries are sorted by `LoreEntry.priority`. Higher priority entries are included first until the token budget is exhausted.
3.  **Formatting**: Matched entries are wrapped in `<supplementary_lore>` tags and placed within the `{world_context}` placeholder of the prompt template [app/core/text/zh.py:48-57]().

### Prompt Structure (Chinese Locale Example)
The system uses the `PromptKey.SYSTEM` template to enforce "Perspective Discipline," ensuring the LLM understands that while it has access to lore, the characters might not share that knowledge [app/core/text/zh.py:23-28]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserText["User Draft: 'Gandalf entered the Shire...'"]
    end

    subgraph "Code Entity Space"
        LM["LoreManager.scan(text)"]
        AC["pyahocorasick.Automaton"]
        DB[("SQLAlchemy: LoreKey")]
        LE["LoreEntry (Content: 'A wizard...')"]
        Gen["generator._build_continuation_prompt"]
    end

    UserText --> LM
    DB --> AC
    AC --> LM
    LM --> LE
    LE --> Gen
    Gen --> Prompt["Final LLM Prompt with <supplementary_lore>"]
```

Sources: [app/core/generator.py:174-208](), [app/core/text/zh.py:14-57]()

## API Endpoints

The lorebook is managed via the `/api/novels/{id}/lorebook` router.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/novels/{id}/lorebook` | Lists all lore entries and their keys for a novel. |
| `POST` | `/api/novels/{id}/lorebook` | Creates a new `LoreEntry` with associated `LoreKey`s. |
| `PUT` | `/api/novels/{id}/lorebook/{uid}` | Updates a specific entry (e.g., changing content or priority). |
| `DELETE` | `/api/novels/{id}/lorebook/{uid}` | Removes an entry; cascades to associated keys. |

### Character Card Parsing
The backend supports importing lore from external formats (like Tavern/SillyTavern character cards). When a JSON payload is sent to the creation endpoint, the system parses fields like `description`, `personality`, and `mes_example` into the `LoreEntry.content` field.

## Data Flow Diagram

The following diagram illustrates how lore moves from the database into the AI's generation context.

```mermaid
sequenceDiagram
    participant API as /api/novels/{id}/lorebook
    participant DB as SQLAlchemy (LoreEntry/LoreKey)
    participant LM as LoreManager (Aho-Corasick)
    participant Gen as app.core.generator
    participant LLM as AIClient

    API->>DB: Save Entry (e.g., 'The One Ring')
    Note over Gen: User clicks 'Continue'
    Gen->>LM: Request context for 'Frodo held the ring'
    LM->>DB: Fetch enabled keys
    LM->>LM: Match 'ring' -> Entry ID 42
    LM-->>Gen: Return LoreEntry(42) content
    Gen->>Gen: Apply Priority & Token Budget
    Gen->>LLM: Send Prompt with <supplementary_lore>
```

Sources: [app/models.py:104-144](), [app/core/generator.py:174-208](), [app/selfhost_db_bootstrap.py:21-22]()

---

# Page: Window Index & Bootstrap Pipeline

# Window Index & Bootstrap Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/029_add_window_index_freshness_contract.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/derived_assets/__init__.py
- app/core/derived_assets/jobs.py
- app/core/indexing/__init__.py
- app/core/indexing/builder.py
- app/core/indexing/lifecycle.py
- app/core/indexing/rebuild.py
- tests/bootstrap/test_runtime.py
- tests/indexing/test_freshness_contract.py
- tests/test_upload_novel.py

</details>



The NovelWriter background processing system is a two-phase pipeline designed to maintain a consistent search index and extract structured world-building data from raw chapter text. This system ensures that the AI generation engine has access to high-quality, relevant context for every writing session.

## Overview of the Two-Phase System

The pipeline operates in two distinct stages:

1.  **Bootstrap Phase**: An automated entity and relationship extraction process. It uses a combination of deterministic NLP (tokenization, co-occurrence analysis) and LLM-based refinement to identify characters, locations, and their connections from the novel's chapters.
2.  **Window Index Phase**: The generation of a specialized search artifact (`NovelIndex`). This artifact maps entities to specific "windows" of text, allowing the system to retrieve precise evidence during the [AI Generation Engine](#2.4) and [Novel Copilot](#4) workflows.

### Pipeline Flow Diagram

The following diagram illustrates the transition from raw text to structured code entities and search artifacts.

**Title: Natural Language to Code Entity Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter.content"] -- "tokenize_text()" --> B["Tokens"]
        B -- "extract_candidates()" --> C["Candidate Entities"]
    end

    subgraph "Code Entity Space (Bootstrap)"
        C -- "refine_candidates_with_llm()" --> D["RefinedEntity / RefinedRelationship"]
        D -- "persist_bootstrap_output()" --> E[("WorldEntity / WorldRelationship (Status: Draft)")]
    end

    subgraph "Code Entity Space (Indexing)"
        B -- "build_window_index()" --> F["NovelIndex (msgpack bytes)"]
        F -- "mark_window_index_build_succeeded()" --> G["Novel.window_index"]
    end

    E -. "Context Retrieval" .-> H["AI Generation Engine"]
    G -. "Evidence Search" .-> H
```
**Sources:** [app/core/indexing/builder.py:115-123](), [app/core/bootstrap.py:228-235](), [app/core/indexing/rebuild.py:74-102](), [app/models.py:33-33]()

---

## 3.1 Bootstrap Job — Entity Extraction Pipeline

The **Bootstrap Job** is a state-machine-driven process defined in `app/core/bootstrap.py`. It automates the discovery of world-building elements, transforming a novel from a collection of chapters into a structured World Model.

### Key Lifecycle States
A `BootstrapJob` transitions through several phases defined in `BOOTSTRAP_STATUS_SEQUENCE`:
*   `pending` $\rightarrow$ `tokenizing`: The system prepares text using `JiebaTokenizer` (for CJK) or `WhitespaceTokenizer`.
*   `extracting` $\rightarrow$ `windowing`: Identification of candidate entities and their co-occurrence patterns.
*   `refining`: The LLM filters candidates and labels relationships via `refine_candidates_with_llm`.
*   `completed`: Results are persisted to the database as `WorldEntity` and `WorldRelationship` records with `origin='bootstrap'`.

For a detailed walkthrough of the state machine and LLM refinement logic, see **[Bootstrap Job — Entity Extraction Pipeline](#3.1)**.

**Sources:** [app/core/bootstrap.py:51-58](), [app/core/bootstrap.py:163-197](), [app/core/indexing/builder.py:58-89]()

---

## 3.2 Window Index — Lifecycle & Derived Asset Jobs

The **Window Index** is a derived search artifact stored in `Novel.window_index`. Its freshness is governed by a strict "Freshness Contract" to ensure that search results always reflect the latest chapter edits.

### The Freshness Contract
The system tracks index validity using three primary columns in the `Novel` model:
*   `window_index_revision`: The target version (increments on chapter updates).
*   `window_index_built_revision`: The version currently stored in the payload.
*   `window_index_status`: One of `missing`, `stale`, `fresh`, or `failed`.

### Derived Asset Job Framework
Index rebuilds are managed by the `DerivedAssetJob` framework. This provides:
*   **Concurrency Control**: A global lock `_window_index_build_lock` prevents multiple threads from crashing the tokenizer stack.
*   **Lease Management**: Jobs are claimed by workers with an expiration to prevent stalled processing.
*   **Superseded Handling**: If a new revision is requested while a job is running, the old job is marked as superseded upon completion.

For details on revision tracking and the job execution framework, see **[Window Index — Lifecycle & Derived Asset Jobs](#3.2)**.

**Sources:** [app/core/indexing/lifecycle.py:25-36](), [app/core/indexing/rebuild.py:25-25](), [app/core/derived_assets/jobs.py:23-32](), [alembic/versions/029_add_window_index_freshness_contract.py:36-62]()

---

## Technical Relationship Summary

| Concept | Implementation Entity | Purpose |
| :--- | :--- | :--- |
| **Extraction State** | `BootstrapJob` | Tracks the multi-step LLM extraction process. |
| **Search Artifact** | `NovelIndex` | A msgpack-encoded map of entity-to-text windows. |
| **Background Task** | `DerivedAssetJob` | Generic framework for rebuilding heavy assets like indices. |
| **Tokenization** | `Tokenizer` Protocol | Language-specific text splitting (Jieba, Whitespace). |
| **Invalidation** | `mark_window_index_inputs_changed` | Forces the index into a `stale` state when chapters change. |

**Sources:** [app/core/indexing/window_index.py:20-20](), [app/core/indexing/lifecycle.py:64-77](), [app/core/derived_assets/jobs.py:17-17](), [app/core/indexing/builder.py:54-55]()

---

# Page: Bootstrap Job — Entity Extraction Pipeline

# Bootstrap Job — Entity Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/029_add_window_index_freshness_contract.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/indexing/builder.py
- app/core/indexing/rebuild.py
- tests/bootstrap/test_runtime.py
- tests/indexing/test_freshness_contract.py
- web/src/__tests__/BootstrapPanel.invariants.test.tsx
- web/src/__tests__/BootstrapPanel.test.tsx
- web/src/__tests__/WorldBuildPanel.test.tsx
- web/src/components/world-model/shared/BootstrapPanel.tsx
- web/src/lib/windowIndexStatus.ts

</details>



The Bootstrap Job is a multi-stage background process responsible for analyzing a novel's chapters to automatically extract world entities (characters, locations, items) and their relationships. It also builds the `NovelIndex` (Window Index), which serves as the foundational search artifact for the Novel Copilot and Lorebook systems.

## Workflow Overview

The pipeline is implemented in `run_bootstrap_job` and follows a strict state machine to ensure data consistency and allow for UI progress tracking.

### State Machine Transitions
The job progresses through a predefined sequence of statuses. If an error occurs at any stage, the job transitions to `failed`.

| Status | Description |
| :--- | :--- |
| `pending` | Job is queued and waiting for a background worker. |
| `tokenizing` | Source text is being cleaned and broken into language-specific tokens. |
| `extracting` | High-frequency candidates are identified and filtered against stop-words. |
| `windowing` | The `NovelIndex` is built, and co-occurrence data is calculated. |
| `refining` | Candidate entities/relationships are sent to the LLM for validation and typing. |
| `completed` | Results are persisted to the database and the Window Index is marked fresh. |

**Sources:** `[app/core/bootstrap.py:51-69]()`, `[app/core/bootstrap.py:163-197]()`

### Execution Logic Diagram

This diagram maps the natural language phases to the specific code entities in the `app.core.bootstrap` and `app.core.indexing` modules.

Title: Bootstrap Job Logic Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User triggers 'Extract from Chapters'"]
    end

    subgraph "Code Entity Space"
        B["run_bootstrap_job()"]
        C["build_window_index_artifacts()"]
        D["refine_candidates_with_llm()"]
        E["persist_bootstrap_output()"]
        
        subgraph "Indexing Subsystem"
            C1["tokenize_text()"]
            C2["extract_candidates()"]
            C3["build_window_index()"]
            C4["compute_cooccurrence()"]
        end
    end

    A --> B
    B -->|"status: tokenizing"| C1
    C1 -->|"status: extracting"| C2
    C2 -->|"status: windowing"| C3
    C3 --> C4
    C4 -->|"status: refining"| D
    D -->|"status: completed"| E
```
**Sources:** `[app/core/bootstrap.py:228-265]()`, `[app/core/indexing/rebuild.py:52-102]()`

---

## Tokenization and Candidate Extraction

The pipeline uses a language-aware approach to process text. The system detects the novel's language (or uses the configured `Novel.language`) to select the appropriate `Tokenizer` implementation.

### Tokenizer Strategies
- **`JiebaTokenizer`**: Used for Chinese (`zh`). It utilizes the `jieba` library for morphological analysis. If `jieba` is missing, it falls back to a bigram approach.
- **`WhitespaceTokenizer`**: Used for English and other space-delimited languages.
- **`CharacterNgramTokenizer`**: A fallback mechanism for CJK languages that generates overlapping character sequences (default `n=2`).

**Sources:** `[app/core/indexing/builder.py:58-113]()`, `[app/core/indexing/builder.py:115-123]()`

### Candidate Filtering
Once tokens are generated, `extract_candidates` filters them to identify potential world entities:
1.  **Length Filter**: Tokens shorter than 2 characters are discarded.
2.  **Stop-word Filtering**: Tokens are matched against language-specific lists (e.g., `data/common_words/zh.txt`).
3.  **Frequency Counting**: The system tracks the occurrence count of each remaining token.

**Sources:** `[app/core/indexing/builder.py:186-202]()`, `[app/core/indexing/builder.py:159-183]()`

---

## Window Indexing and Co-occurrence

The `windowing` phase builds a search-optimized index and identifies relationships based on proximity.

1.  **Sliding Window**: The text is divided into overlapping windows (default size 500 tokens, step 250).
2.  **Aho-Corasick Matching**: The `ahocorasick.Automaton` is used to efficiently find all candidate occurrences across all windows.
3.  **Co-occurrence Calculation**: If two candidates appear in the same window, their co-occurrence score is incremented. This serves as the primary signal for potential `WorldRelationship` entries.

**Sources:** `[app/core/indexing/builder.py:205-227]()`, `[app/core/indexing/rebuild.py:85-94]()`

---

## LLM Refinement

Because frequency-based extraction produces noise (e.g., common nouns that aren't entities), the `refining` stage uses an LLM to validate the candidates.

### `refine_candidates_with_llm`
The system assembles a prompt containing:
- The top N most "important" candidates (based on frequency and window distribution).
- High-score co-occurrence pairs.

The LLM returns a `BootstrapRefinementResult` containing structured data:
- **Entities**: Validated names, types (Character, Location, etc.), and aliases.
- **Relationships**: Source, target, and a descriptive label (e.g., "ally", "enemy").

**Sources:** `[app/core/bootstrap.py:103-117]()`, `[app/core/bootstrap.py:198-225]()`, `[app/core/bootstrap.py:228-265]()`

---

## Data Persistence and Freshness

The final stage, `persist_bootstrap_output`, integrates the AI-generated findings into the existing World Model.

### Draft Policy and De-duplication
- **Origin Tracking**: All entities created by this pipeline are marked with `origin="bootstrap"`.
- **Status**: New entities and relationships are saved with `status="draft"`, requiring user approval in the Atlas workspace.
- **Relationship Signatures**: To prevent duplicate relationships, the system generates a unique signature using `build_relationship_signature(source_id, target_id, label)`.
- **Draft Policies**:
    - `replace_bootstrap_drafts`: Deletes previous bootstrap-generated drafts before saving new ones.
    - `merge`: Keeps existing drafts and only adds new unique findings.

**Sources:** `[app/core/bootstrap.py:47-48]()`, `[app/core/world/write.py:27-29]()`

### Freshness Contract
Upon completion, the novel's indexing metadata is updated:
- `window_index_status` is set to `fresh`.
- `window_index_built_revision` is synchronized with `window_index_revision`.
- The binary `NovelIndex` is serialized using `msgpack` and stored in `novels.window_index`.

**Sources:** `[app/core/indexing/lifecycle.py:18-22]()`, `[alembic/versions/029_add_window_index_freshness_contract.py:36-62]()`

### Data Flow Diagram

Title: Data Persistence and Model Mapping
```mermaid
graph LR
    subgraph "LLM Output"
        A["BootstrapRefinementResult"]
    end

    subgraph "Database Models"
        B["WorldEntity (origin='bootstrap')"]
        C["WorldRelationship (status='draft')"]
        D["Novel (window_index_status='fresh')"]
    end

    subgraph "Functions"
        F1["persist_bootstrap_output()"]
        F2["mark_window_index_build_succeeded()"]
    end

    A --> F1
    F1 --> B
    F1 --> C
    F1 --> F2
    F2 --> D
```
**Sources:** `[app/core/bootstrap.py:115-117]()`, `[app/core/indexing/lifecycle.py:73-86]()`

---

# Page: Window Index — Lifecycle & Derived Asset Jobs

# Window Index — Lifecycle & Derived Asset Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/029_add_window_index_freshness_contract.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/derived_assets/__init__.py
- app/core/derived_assets/jobs.py
- app/core/indexing/__init__.py
- app/core/indexing/builder.py
- app/core/indexing/lifecycle.py
- app/core/indexing/rebuild.py
- tests/bootstrap/test_runtime.py
- tests/indexing/test_freshness_contract.py
- tests/indexing/test_job_seam.py
- tests/test_upload_novel.py
- web/src/hooks/novel/useNovelWindowIndex.ts

</details>



The **Window Index** is a derived search artifact used by the AI Generation Engine to perform context retrieval (Aho-Corasick entity matching and token-budgeted context assembly). Because the index depends on the current state of a novel's chapters, the system implements a **Freshness Contract** to track whether the index is synchronized with the source text. This lifecycle is managed by the `DerivedAssetJob` framework, which handles background rebuilds, concurrency, and revision tracking.

## Window Index Freshness Contract

The freshness of a window index is determined by comparing two revision counters on the `Novel` model: `window_index_revision` (the target) and `window_index_built_revision` (the last successful build) [app/models.py:21-21]().

### Status States
The system defines four primary statuses for the index [app/core/indexing/lifecycle.py:25-28]():

| Status | Code Constant | Description |
| :--- | :--- | :--- |
| **Missing** | `WINDOW_INDEX_STATUS_MISSING` | No index has ever been built, or it was explicitly cleared. |
| **Stale** | `WINDOW_INDEX_STATUS_STALE` | The novel text has changed, incrementing the target revision beyond the built revision. |
| **Fresh** | `WINDOW_INDEX_STATUS_FRESH` | The built revision matches the target revision, and a payload exists. |
| **Failed** | `WINDOW_INDEX_STATUS_FAILED` | The last attempt to rebuild the index encountered a terminal error. |

### Revision Tracking Logic
When a novel's input (chapters) changes, `mark_window_index_inputs_changed` is called. This increments `window_index_revision` and sets the status to `stale` if a previous build exists, or `missing` otherwise [app/core/indexing/lifecycle.py:64-77]().

### Data Flow: Freshness Transitions
The following diagram illustrates how user actions and background jobs transition the index through various states.

**Window Index State Transitions**
```mermaid
graph TD
    subgraph "Novel Entity Space"
        N["Novel Model"]
    end

    subgraph "Lifecycle Logic"
        MIC["mark_window_index_inputs_changed()"]
        MBS["mark_window_index_build_succeeded()"]
        MBF["mark_window_index_build_failed()"]
    end

    START((Start)) -->|Upload/Edit| MIC
    MIC -->|Revision++| STALE["Status: STALE"]
    STALE -->|DerivedAssetJob| MBS
    MBS -->|BuiltRev = TargetRev| FRESH["Status: FRESH"]
    STALE -->|Exception| MBF
    MBF -->|Error Message| FAILED["Status: FAILED"]
    FAILED -->|Retry| MIC
```
**Sources:** [app/core/indexing/lifecycle.py:64-124](), [tests/indexing/test_freshness_contract.py:71-86]()

---

## Derived Asset Job Framework

The `DerivedAssetJob` model [app/models.py:17-17]() provides a generic state machine for background tasks that produce "derived assets" (like search indices). It ensures that only one worker processes a specific asset for a novel at a time using a lease mechanism.

### The Claim/Lease/Execute Cycle
The framework follows a strict lifecycle managed by `run_derived_asset_job_until_idle` [app/core/derived_assets/jobs.py:16-16]():

1.  **Claim**: A worker attempts to claim a `queued` or `stale` job. It sets `status = "running"`, assigns a `lease_owner` (UUID), and sets a `lease_expires_at` timestamp [app/core/derived_assets/jobs.py:240-250]().
2.  **Execute**: The `DerivedAssetJobAdapter.build()` method is invoked to perform the actual computation (e.g., tokenization and index construction) [app/core/derived_assets/jobs.py:86-93]().
3.  **Persist**: On success, `persist_success` updates the `Novel` model with the new binary payload and matches the revisions.
4.  **Idle Check**: The runner checks if the `target_revision` was incremented *during* the build. If so, it immediately starts a new build cycle to ensure the index reaches the latest state [app/core/derived_assets/jobs.py:67-72]().

### Concurrency and Locking
While the database handles job-level concurrency, the `build_window_index_artifacts` function uses a threading `Lock` named `_window_index_build_lock` [app/core/indexing/rebuild.py:25-25](). This is critical because the underlying tokenization stack (e.g., Jieba) and Aho-Corasick automaton construction can be memory-intensive and are not always thread-safe in high-concurrency environments [app/core/indexing/rebuild.py:71-74]().

**Job Execution & Locking Sequence**
```mermaid
sequenceDiagram
    participant W as Background Worker
    participant DB as DerivedAssetJob Table
    participant L as _window_index_build_lock
    participant B as build_window_index_artifacts

    W->>DB: Claim Job (Update status='running', lease_owner=UUID)
    W->>L: acquire()
    Note over L: Prevents concurrent builds in same process
    W->>B: Execute Build
    B-->>W: WindowIndexArtifacts
    W->>L: release()
    W->>DB: Persist Success (status='completed', completed_revision=N)
```
**Sources:** [app/core/derived_assets/jobs.py:240-300](), [app/core/indexing/rebuild.py:52-102]()

---

## Rebuild API and Implementation

The primary entry point for triggering a rebuild is `enqueue_window_index_rebuild_job` [app/core/indexing/lifecycle.py:236-248]().

### Implementation Detail: `_WindowIndexJobAdapter`
The `_WindowIndexJobAdapter` class [app/core/indexing/lifecycle.py:222-222]() bridges the generic job framework with window index logic:

*   **`build`**: Loads chapter texts via `load_chapter_texts` [app/core/indexing/rebuild.py:38-49]() and calls `build_window_index_artifacts`.
*   **`persist_success`**: Updates the `Novel` using `mark_window_index_build_succeeded`, which saves the binary msgpack payload into `novel.window_index` [app/core/indexing/lifecycle.py:92-107]().
*   **`persist_failure`**: Updates the `Novel` with a localized error message using `mark_window_index_build_failed` [app/core/indexing/lifecycle.py:110-124]().

### Handling Superseded Jobs
If `enqueue_window_index_rebuild_job` is called while a job is already `queued`, the system updates the `target_revision` of the existing row rather than creating a new one [app/core/derived_assets/jobs.py:240-270](). This "coalescing" behavior prevents a backlog of redundant build tasks for the same novel [tests/indexing/test_job_seam.py:59-88]().

### Stale Job Reclamation
Jobs that remain in `running` status beyond the `derived_asset_job_stale_timeout_seconds` (default 900s) are considered abandoned [app/core/derived_assets/jobs.py:189-211](). The framework automatically reclaims these jobs by allowing new workers to overwrite the lease [app/core/derived_assets/jobs.py:214-231]().

**Sources:** [app/core/indexing/lifecycle.py:222-320](), [app/core/derived_assets/jobs.py:189-231](), [app/core/indexing/rebuild.py:52-102]()

---

# Page: Novel Copilot

# Novel Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/copilot/__init__.py
- app/core/copilot/apply.py
- app/core/copilot/prompting.py
- app/core/copilot/research_tools.py
- app/core/copilot/scope.py
- app/core/copilot/suggestions.py
- app/core/copilot/tracing.py
- app/core/copilot/workspace.py
- tests/copilot/test_runtime.py
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/constants/labels.ts

</details>



The **Novel Copilot** is an AI-powered research and governance assistant designed to help authors maintain consistency across their work. Unlike generic chat interfaces, the Copilot is deeply integrated with the [World Model — Backend Logic](#2.6) and the [Window Index — Lifecycle & Derived Asset Jobs](#3.2). It operates within a strict "Research-to-Suggestion" loop, ensuring that every claim made by the AI is backed by verifiable evidence from the novel's text or existing world data.

### System Architecture

The Copilot architecture is designed around the principle of **backend-mediated agency**. The LLM does not directly edit the database; instead, it participates in a tool-loop to gather evidence, proposes "Claims," which the backend then compiles into "Suggestions" for the user to review and apply.

#### High-Level Workflow
1.  **Scope Initialization**: A `CopilotSession` is opened with a specific `CopilotRuntimeProfile` (e.g., `focused_research` or `draft_governance`) [app/core/copilot/scope.py:101-107]().
2.  **Research Tool Loop**: The agent uses tools like `find`, `open`, and `read` to query the [Window Index — Lifecycle & Derived Asset Jobs](#3.2) and [World Model — Backend Logic](#2.6) [app/core/copilot/research_tools.py:47-115]().
3.  **Evidence Assembly**: Discovered facts are stored in a `Workspace` as `EvidencePack` objects [app/core/copilot/workspace.py:17-25]().
4.  **Suggestion Compilation**: The agent proposes changes. The backend validates these against the live DB state to create `CompiledSuggestion` cards [app/core/copilot/suggestions.py:177-184]().
5.  **User Approval (Apply)**: The user reviews suggestions in the UI. Applying a suggestion executes a transactional write to the world model [app/core/copilot/apply.py:168-173]().

#### Natural Language to Code Entity Mapping

The following diagram bridges the user's intent in the "Natural Language Space" to the specific backend entities and state machines that manage the Copilot lifecycle.

**Copilot Lifecycle & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Help me fix consistency in Chapter 5'"] --> B["'What is Zhang San's cultivation level?'"]
    end

    subgraph "Code Entity Space (System State)"
        B -->|POST /sessions| CS["CopilotSession (app/models.py)"]
        CS -->|POST /runs| CR["CopilotRun (app/models.py)"]
        
        CR -->|executes| TL["run_tool_loop (app/core/copilot/tool_loop.py)"]
        TL -->|uses| RT["research_tools.py"]
        
        RT -->|finds| EP["EvidencePack (app/core/copilot/workspace.py)"]
        EP -->|compiled into| SG["CompiledSuggestion (app/core/copilot/suggestions.py)"]
        
        SG -->|Apply| AT["apply_suggestions (app/core/copilot/apply.py)"]
        AT -->|Updates| WM["WorldEntity / Relationship (app/models.py)"]
    end

    style CS stroke-width:2px
    style CR stroke-width:2px
    style WM stroke-width:2px
```
Sources: [app/models.py:93-97](), [app/core/copilot/tool_loop.py:78-81](), [app/core/copilot/suggestions.py:56-67](), [app/core/copilot/apply.py:168-173]()

### Integration with the World Model

The Copilot acts as the primary interface for **World Model Governance**. It uses a `ScopeSnapshot` to load a consistent view of the world before a research run begins.

| Component | Role in Copilot | Code Reference |
| :--- | :--- | :--- |
| **ScopeSnapshot** | Captures a point-in-time view of entities, relationships, and systems. | [app/core/copilot/scope.py:64-81]() |
| **EvidenceItem** | A verifiable snippet (chapter excerpt or world row) used to justify a suggestion. | [app/core/copilot/scope.py:84-98]() |
| **Runtime Profile** | Determines the "depth" of research (e.g., `broad_exploration` vs `focused_research`). | [app/core/copilot/scope.py:34-35]() |
| **Apply Boundary** | The transition where an AI "Draft" becomes a "Confirmed" manual entry. | [app/core/copilot/__init__.py:11-12]() |

### The Research Tool Loop

The Copilot does not rely on the LLM's internal memory. It uses a deterministic toolset to interact with the project's data.

**Research Tool Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as AI Agent
    participant RT as research_tools.py
    participant WI as WindowIndex (Search)
    participant DB as SQLAlchemy (World Model)

    LLM->>RT: find(query="Zhang San", scope="story_text")
    RT->>WI: query_index()
    WI-->>RT: match_segments[]
    RT-->>LLM: EvidencePack[ID: "pk_123", preview: "..."]

    LLM->>RT: open(pack_id="pk_123")
    RT-->>LLM: full_chapter_excerpt

    LLM->>RT: read(target_refs=[{"type": "entity", "id": 1}])
    RT->>DB: query(WorldEntity).get(1)
    DB-->>RT: Entity(name="Zhang San")
    RT-->>LLM: Live entity state
```
Sources: [app/core/copilot/research_tools.py:47-115](), [app/core/copilot/workspace.py:147-152]()

### Subsystem Details

The Copilot system is divided into three major areas:

1.  **Backend Research & Lifecycle**: Manages sessions, runs, and the execution of tools against the novel's data. Covers how the AI "thinks" and "searches."
    *   For details, see [Copilot Backend — Research Tools & Session Lifecycle](#4.1).
2.  **Suggestions & Application**: Handles the compilation of AI claims into actionable suggestions and the transactional logic required to update the World Model safely.
    *   For details, see [Copilot Backend — Suggestions & Apply](#4.2).
3.  **Frontend UI Components**: The React implementation of the Copilot drawer, research process visualization, and suggestion cards.
    *   For details, see [Copilot Frontend — UI Components](#4.3).

Sources: [app/core/copilot/__init__.py:4-15](), [app/core/copilot/scope.py:1-40](), [web/src/components/novel-copilot/NovelCopilotCard.tsx:19-40]()

---

# Page: Copilot Backend — Research Tools & Session Lifecycle

# Copilot Backend — Research Tools & Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/copilot.py
- app/core/copilot/__init__.py
- app/core/copilot/apply.py
- app/core/copilot/prompting.py
- app/core/copilot/research_tools.py
- app/core/copilot/run_store.py
- app/core/copilot/scope.py
- app/core/copilot/suggestions.py
- app/core/copilot/tool_loop.py
- app/core/copilot/tracing.py
- app/core/copilot/workspace.py
- tests/copilot/test_i18n.py
- tests/copilot/test_runtime.py
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/constants/labels.ts

</details>



The Novel Copilot backend is a research-oriented AI agent system designed to maintain consistency between the narrative prose (Chapters) and the structured World Model (Entities, Relationships, Systems). Unlike standard chat assistants, the Copilot operates within a strictly defined **Scope**, utilizes a deterministic **Tool Loop** to gather evidence, and produces **Suggestions** that must pass a backend validation boundary before being applied.

## 1. Session & Run Lifecycle

The Copilot state is partitioned into **Sessions** (long-lived containers for a specific research context) and **Runs** (individual execution units involving LLM interaction).

### 1.1 Session Management
Sessions are identified by a `signature`, which is a hash of the user ID, novel ID, and the research parameters (mode, scope, and interaction locale).
*   **Reuse Logic**: The `open_or_reuse_session` flow [app/api/copilot.py:73-108]() ensures that if a user re-opens the same research workbench (e.g., "Whole Book" research in Chinese), the existing session is returned to preserve continuity.
*   **Signature Conflict**: The system uses unique constraints `uq_copilot_sessions_lookup` to handle race conditions during session creation [app/core/copilot/__init__.py:220-225]().

### 1.2 Run Execution Flow
A `CopilotRun` represents a single turn of interaction. It follows a state machine: `queued` → `running` → `completed` / `failed`.

1.  **Creation**: `create_run` initializes the run and associates it with a `Workspace` [app/core/copilot/__init__.py:361-411]().
2.  **Admission Control**: The system enforces `MAX_ACTIVE_RUNS_PER_USER = 3` and a global `MAX_CONCURRENT_RUNS = 10` to prevent resource exhaustion [app/core/copilot/__init__.py:125-127]().
3.  **Lease Management**: Active runs are protected by a lease. The worker must call `renew_run_lease` periodically [app/core/copilot/run_store.py:65-98](). If a run is not updated within the timeout, it is considered stale and reclaimed.
4.  **Execution**: `execute_copilot_run` handles the transition from natural language input to structured output via the tool loop [app/core/copilot/__init__.py:475-585]().

### Run Lifecycle Diagram
The following diagram maps the API routes to the internal service logic and the database models.

```mermaid
graph TD
    subgraph "API Layer (app/api/copilot.py)"
        POST_Session["POST /sessions"]
        POST_Run["POST /runs"]
    end

    subgraph "Service Logic (app/core/copilot/__init__.py)"
        ORRS["open_or_reuse_session()"]
        CR["create_run()"]
        ECR["execute_copilot_run()"]
        RTL["run_tool_loop()"]
    end

    subgraph "Data Models (app/models.py)"
        CS["CopilotSession"]
        CRun["CopilotRun"]
    end

    POST_Session --> ORRS
    ORRS --> CS
    POST_Run --> CR
    CR --> CRun
    CRun --> ECR
    ECR --> RTL
```
**Sources:** [app/api/copilot.py:73-108](), [app/core/copilot/__init__.py:361-411](), [app/core/copilot/__init__.py:475-585]()

---

## 2. Runtime Profiles & Scope

Before execution, the system derives a `CopilotRuntimeProfile` to determine what data is pre-loaded and which constraints are applied to the LLM.

### 2.1 Profile Types
Defined in `app/core/copilot/scope.py`:
*   **`focused_research`**: Target-specific. Loads a focal entity and its immediate neighbors [app/core/copilot/scope.py:107-108]().
*   **`draft_governance`**: Optimized for cleaning up the "Atlas Review" tab. Focuses on rows with `status='draft'` [app/core/copilot/scope.py:103-104]().
*   **`broad_exploration`**: The "Whole Book" mode. Loads a high-level summary of all systems and top entities [app/core/copilot/scope.py:105-106]().

### 2.2 ScopeSnapshot
The `ScopeSnapshot` class is the primary data structure for backend-sourced world state. It includes:
*   `entities`, `relationships`, `systems`: The live world model rows [app/core/copilot/scope.py:64-80]().
*   `window_index_state`: Metadata about the freshness of the search index [app/core/copilot/scope.py:80]().
*   `attributes_by_entity`: Detailed properties (e.g., character height, weapon type) [app/core/copilot/scope.py:73]().

**Sources:** [app/core/copilot/scope.py:34-41](), [app/core/copilot/scope.py:64-81](), [app/core/copilot/scope.py:101-120]()

---

## 3. The Tool Loop & Research Tools

The Copilot uses a deterministic tool loop to interact with the database. This ensures that the LLM only makes claims based on verifiable evidence.

### 3.1 Research Tools
The system provides four primary tools to the LLM [app/core/copilot/research_tools.py:47-115]():

| Tool | Purpose | Implementation |
| :--- | :--- | :--- |
| `find` | Search across story text, world rows, or drafts. | `_tool_find` |
| `open` | Expand a specific `EvidencePack` to read full content. | `_tool_open` |
| `read` | Fetch the latest state of specific entities/relationships. | `_tool_read` |
| `load_scope_snapshot` | Re-sync the agent's view with the live database. | `tool_load_scope_snapshot` |

### 3.2 Evidence Architecture
*   **`EvidencePack`**: A container for search results. It contains `source_refs` (pointers to database IDs) and `anchor_terms` for UI highlighting [app/core/copilot/workspace.py:18-26]().
*   **`Workspace`**: Manages the ephemeral state of a run, including the `tool_journal` (trace of all actions) and `evidence_packs` discovered during research [app/core/copilot/workspace.py:70-80]().

### Research Tool Data Flow
This diagram shows how a natural language query is transformed into structured evidence through the tool loop.

```mermaid
graph TD
    subgraph "LLM Context"
        Intent["Turn Intent (classify_turn_intent)"]
        TC["ToolCall (find/open/read)"]
    end

    subgraph "Research Engine (app/core/copilot/research_tools.py)"
        DT["dispatch_tool()"]
        WI_Search["_find_from_window_index()"]
        WR_Search["_find_from_world_rows()"]
    end

    subgraph "Persistence"
        WS["Workspace (app/core/copilot/workspace.py)"]
        EP["EvidencePack"]
    end

    Intent --> TC
    TC --> DT
    DT --> WI_Search
    DT --> WR_Search
    WI_Search --> EP
    WR_Search --> EP
    EP --> WS
```
**Sources:** [app/core/copilot/research_tools.py:118-160](), [app/core/copilot/workspace.py:70-80](), [app/core/copilot/prompting.py:42-54]()

---

## 4. Admission Control & Safety

To maintain system stability, the Copilot implements several "safety fuses":

1.  **LLM Semaphore**: Every LLM call must acquire a slot from the `llm_semaphore` to prevent overwhelming the provider or exceeding rate limits [app/core/copilot/__init__.py:92]().
2.  **Quota Reservation**: For hosted deployments, runs require a `QuotaScope` reservation. If the run fails or is interrupted, the reservation is settled or released [app/core/copilot/__init__.py:33]().
3.  **Stale Run Reclamation**: The system identifies runs in `queued` or `running` state that haven't updated their lease and marks them as `failed` with an `interrupted` code [app/core/copilot/run_store.py:100-145]().
4.  **Max Runs**: 
    *   `MAX_ACTIVE_RUNS_PER_USER = 3` [app/core/copilot/__init__.py:125]().
    *   `MAX_EVIDENCE_PACKS = 12` per run to keep context windows manageable [app/core/copilot/research_tools.py:25]().

**Sources:** [app/core/copilot/__init__.py:125-127](), [app/core/copilot/run_store.py:65-145](), [app/core/copilot/research_tools.py:25]()

---

# Page: Copilot Backend — Suggestions & Apply

# Copilot Backend — Suggestions & Apply

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/copilot/__init__.py
- app/core/copilot/apply.py
- app/core/copilot/prompting.py
- app/core/copilot/research_tools.py
- app/core/copilot/scope.py
- app/core/copilot/suggestions.py
- app/core/copilot/tracing.py
- app/core/copilot/workspace.py
- tests/copilot/test_runtime.py
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/constants/labels.ts

</details>



This page documents the final stages of a **Copilot Run**: the compilation of AI-generated claims into actionable suggestions and the transactional application of those suggestions to the World Model. It covers the validation logic, dependency resolution between entities and relationships, and the tracing system that provides transparency into the Copilot's research process.

## Suggestion Compilation

After the LLM completes its research and reasoning, it proposes a set of "claims" or "deltas". The backend must transform these raw model outputs into **Compiled Suggestions** that are validated against the current database state.

### Validation and Synthesis
The `compile_suggestions` function in `app/core/copilot/suggestions.py` performs several critical tasks:
1.  **Deduplication**: It checks if a suggested entity already exists by name or alias to prevent redundant entries [app/core/copilot/suggestions.py:73-93]().
2.  **Dependency Synthesis**: If a model suggests creating a relationship between two entities that do not yet exist, the backend automatically synthesizes `create_entity` suggestions for those endpoints [app/core/copilot/suggestions.py:117-174]().
3.  **Actionability Check**: It determines if a suggestion can be applied directly (e.g., creating a new row) or if it is merely "advisory" (e.g., a complex modification that requires manual user intervention) [app/core/copilot/suggestions.py:236-255]().

### Data Flow: Claims to Suggestions
The following diagram illustrates how raw LLM output is processed into the structured `CompiledSuggestion` objects stored in the `CopilotRun.suggestions_json` field.

**Natural Language Claims to Code Entity Suggestions**
```mermaid
graph TD
    subgraph "LLM Output Space"
        A["Raw JSON Claims"] --> B["Delta Objects"]
        B --> C["Cited Evidence Indices"]
    end

    subgraph "compile_suggestions (app/core/copilot/suggestions.py)"
        D["_expand_relationship_entity_dependencies"] --> E["_compile_one"]
        E --> F["_validate_target_existence"]
        F --> G["_build_apply_action"]
    end

    subgraph "Database Space (app/models.py)"
        H[("CopilotRun.suggestions_json")]
    end

    B -- "Synthesize missing endpoints" --> D
    D --> E
    E -- "Check WorldEntity/WorldRelationship" --> F
    G -- "Store as Actionable JSON" --> H
```
**Sources:** [app/core/copilot/suggestions.py:177-220](), [app/models.py:94-97]()

---

## Applying Suggestions

The `apply_suggestions` function in `app/core/copilot/apply.py` represents the **approval boundary**. When a user clicks "Apply" in the UI, the backend executes the changes within a database transaction.

### Transactional Logic and Dependency Resolution
*   **Approval Boundary**: Applied rows are transitioned from `origin=bootstrap` or `status=draft` to `origin=manual` and `status=confirmed` [app/core/copilot/__init__.py:8-15]().
*   **Nested Resolution**: If a user applies a relationship that depends on a new entity (also suggested in the same run), the system uses `_ApplyTransactionState` to track staged successes and resolve the new entity's ID before creating the relationship [app/core/copilot/apply.py:69-72]().
*   **Atomic Rollback**: If a dependency fails to apply, the parent suggestion is aborted to maintain world model integrity [app/core/copilot/apply.py:74-78]().

### The Apply Lifecycle
| Phase | Function / Logic | Description |
| :--- | :--- | :--- |
| **Resolution** | `_resolve_relationship_endpoint_entity_id` | Finds the correct ID for source/target entities, even if they were just created in the same block. |
| **Execution** | `WorldCrud` (e.g., `create_entity`) | Calls the core CRUD layer to persist changes to `WorldEntity`, `WorldRelationship`, etc. |
| **Status Update** | `_mark_staged_successes_applied` | Updates the `suggestions_json` in the `CopilotRun` to mark the suggestion as `applied`. |

**Sources:** [app/core/copilot/apply.py:168-200](), [app/core/copilot/apply.py:145-166]()

---

## Tracing and Transparency

To ensure users trust the AI's research, the system maintains a **Tool Journal** within the `Workspace`. This journal is converted into a user-readable "trace" that explains every step the Copilot took.

### The Tracing Pipeline
1.  **Journaling**: Every tool call (e.g., `find`, `read`) is recorded in `Workspace.tool_journal` via `build_tool_journal_entry` [app/core/copilot/tracing.py:152-170]().
2.  **Localization**: Trace summaries are generated using `get_copilot_text` to support multiple interaction languages (e.g., `TRACE_FIND`, `TRACE_OPEN`) [app/core/copilot/tracing.py:41-46]().
3.  **Visualization**: The frontend renders these steps as a chronological list of research actions (e.g., "Searched for 'Cultivation Ranks' in Chapter 5") [app/core/copilot/tracing.py:173-196]().

**Trace Generation Data Flow**
```mermaid
graph LR
    subgraph "Execution (app/core/copilot/tool_loop.py)"
        T1["dispatch_tool"] --> T2["build_tool_journal_entry"]
    end

    subgraph "Persistence (app/core/copilot/workspace.py)"
        T2 --> T3["Workspace.tool_journal"]
    end

    subgraph "Presentation (app/core/copilot/tracing.py)"
        T3 --> T4["_build_trace_from_tool_journal"]
        T4 --> T5["Localized Trace Steps"]
    end

    T5 --> UI["NovelCopilotResearchProcess (Frontend)"]
```
**Sources:** [app/core/copilot/tracing.py:152-170](), [app/core/copilot/workspace.py:70-80]()

---

## CopilotRun Status Machine

The `CopilotRun` model tracks the lifecycle of a single research task.

| Status | Meaning |
| :--- | :--- |
| `queued` | Run is created and waiting for an LLM slot (semaphore) [app/core/copilot/__init__.py:127-127](). |
| `running` | The `run_tool_loop` is actively calling the LLM and research tools [app/core/copilot/__init__.py:127-127](). |
| `completed` | The loop finished, and `compile_suggestions` has been called. |
| `failed` | An error occurred (e.g., `RunLeaseLostError` or LLM timeout) [app/core/copilot/__init__.py:142-143](). |

### Lease Management
To prevent zombie processes in a distributed or multi-worker environment, runs use a **Lease** system. The worker must call `renew_run_lease` periodically. If the lease expires, the run is considered stale and can be reclaimed [app/core/copilot/__init__.py:72-73]().

**Sources:** [app/models.py:94-94](), [app/core/copilot/__init__.py:125-127]()

---

# Page: Copilot Frontend — UI Components

# Copilot Frontend — UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/__tests__/NovelCopilotDrawer.test.tsx
- web/src/components/novel-copilot/NovelCopilotComposer.tsx
- web/src/components/novel-copilot/NovelCopilotDrawer.tsx
- web/src/components/novel-copilot/NovelCopilotProvider.tsx
- web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx
- web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx
- web/src/hooks/novel-copilot/useNovelCopilotRuns.ts

</details>



The Copilot Frontend provides a React-based research assistant interface integrated directly into the NovelWriter Studio. It allows users to perform multi-step research, analyze world-building consistency, and apply AI-generated suggestions to the novel's database. The system follows a **Launcher/View/Helper** pattern, where specialized components handle the research process visualization, suggestion management, and prompt composition.

## Architecture Overview

The Copilot UI is anchored by the `NovelCopilotDrawer`, which is integrated into the `NovelStudioPage` [web/src/pages/NovelStudioPage.tsx](). It relies on a centralized context provider to manage state across multiple research sessions and background runs.

### Component Hierarchy

| Component | Responsibility |
| :--- | :--- |
| `NovelCopilotProvider` | High-level context provider managing sessions and run state [web/src/components/novel-copilot/NovelCopilotProvider.tsx:14-22](). |
| `NovelCopilotDrawer` | The primary container for the Copilot UI, handling layout, resizing, and session switching [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:38-43](). |
| `NovelCopilotComposer` | A specialized auto-resizing textarea for submitting research prompts [web/src/components/novel-copilot/NovelCopilotComposer.tsx:7-17](). |
| `NovelCopilotResearchProcess` | Visualizes the "Thought Chain," including tool calls and evidence retrieval [web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx:145-151](). |
| `NovelCopilotSuggestionCard` | Displays actionable suggestions (e.g., updating an entity) with diff previews [web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx:14-26](). |
| `NovelCopilotSessionStrip` | Navigation bar for switching between active research sessions [web/src/components/novel-copilot/NovelCopilotSessionStrip.tsx:12-21](). |

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how a user's natural language request flows through the frontend components and interacts with specific code entities and API services.

**Copilot Request Lifecycle**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> Composer["NovelCopilotComposer (web/src/components/novel-copilot/NovelCopilotComposer.tsx)"]
    Composer --> Controller["useNovelCopilotRuns (web/src/hooks/novel-copilot/useNovelCopilotRuns.ts)"]
    Controller --> API["copilotApi.createRun (web/src/services/api.ts)"]
    API --> Polling["pollRun Loop"]
    Polling --> StateUpdate["setRunsBySessionId (web/src/hooks/novel-copilot/useNovelCopilotRuns.ts)"]
    StateUpdate --> UI["NovelCopilotDrawer (web/src/components/novel-copilot/NovelCopilotDrawer.tsx)"]
    
    subgraph "Display Logic"
        UI --> TraceView["NovelCopilotResearchProcess (web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx)"]
        UI --> SuggestionView["NovelCopilotSuggestionCard (web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx)"]
    end
```
Sources: [web/src/components/novel-copilot/NovelCopilotComposer.tsx:7-17](), [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:74-89](), [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:188-210]()

---

## Key Components

### NovelCopilotDrawer
The `NovelCopilotDrawer` is a side-panel component that integrates with the `NovelShell`. It supports dynamic resizing and "cold-start" logic to prevent unnecessary data fetching until the drawer is opened [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:68-68]().

*   **Resizing Logic**: Uses a pointer-event-based dragging system to adjust width, capped at 50% of the parent container's width [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:162-171]().
*   **Session Management**: Displays a list of active sessions using `NovelCopilotSessionStrip` and handles session focus switching [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:213-222]().

### NovelCopilotResearchProcess
This component renders the `CopilotTraceStep` array returned by the backend. It categorizes steps into "Tools" (search, read, open) and "Evidence" (excerpts from the novel) [web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx:153-157]().

*   **Tool Normalization**: The `getToolSummaryText` function translates raw backend tool logs into user-friendly localized strings (e.g., "Tool-find" becomes "搜索" in Chinese) [web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx:81-99]().
*   **Evidence Visualization**: Displays snippets of text used by the AI to reach its conclusion, often linking back to specific chapter numbers [web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx:20-25]().

### NovelCopilotSuggestionCard
Suggestions are actionable items generated by a `CopilotRun`. This component handles the complex task of showing a "diff" between current world data and proposed changes [web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx:107-119]().

*   **Actionable vs. Reference**: Differentiates between suggestions that can be applied via the `applySuggestions` API and those that are purely advisory [web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx:55-57]().
*   **Target Navigation**: Includes an `onLocateTarget` callback to jump the user to the specific entity or relationship in the Atlas workspace [web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx:142-152]().

Sources: [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:1-31](), [web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx:1-15](), [web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx:1-13]()

---

## State Management & Polling

The Copilot frontend uses a sophisticated polling mechanism to track asynchronous AI research runs.

### The `useNovelCopilotRuns` Hook
This hook manages the lifecycle of `CopilotRun` objects [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:171-178]().

1.  **Submission**: `submitPrompt` calls `copilotApi.createRun` and adds the new run to the session's state [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:132-141]().
2.  **Polling Loop**: If a run is in a non-terminal state (`queued`, `running`), the hook schedules a poll using `setTimeout` [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:91-93]().
3.  **Backoff Strategy**: Implements exponential backoff on connection failures, up to a maximum of 12 seconds [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:103-106]().
4.  **Terminal States**: Polling stops when the run reaches `completed`, `failed`, or `interrupted` [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:95-101]().

**Run State Transition & UI Mapping**
```mermaid
graph LR
    subgraph "Backend Run Status"
        Queued["queued"]
        Running["running"]
        Completed["completed"]
        Failed["failed"]
    end

    subgraph "Frontend UI Component"
        Pill["AiStatusPill (web/src/components/novel-copilot/AiStatusPill.tsx)"]
        Trace["NovelCopilotResearchProcess (web/src/components/novel-copilot/NovelCopilotResearchProcess.tsx)"]
        Sugg["NovelCopilotSuggestionCard (web/src/components/novel-copilot/NovelCopilotSuggestionCard.tsx)"]
    end

    Queued --> Pill
    Running --> Pill
    Running --> Trace
    Completed --> Trace
    Completed --> Sugg
    Failed --> Pill
```
Sources: [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:74-89](), [web/src/hooks/novel-copilot/useNovelCopilotRuns.ts:91-106](), [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:188-210]()

---

## Workbench Configuration

The Copilot's behavior and UI labels are often driven by the "Workbench" configuration, which defines pre-filled prompts and display titles based on the current UI context (e.g., whether the user is in the "Entity" tab or "Chapter" editor) [web/src/components/novel-copilot/novelCopilotWorkbench.ts]().

*   **`getCopilotWorkbenchMeta`**: A helper function that returns localized metadata for the current session's scope [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:189-189]().
*   **Quick Actions**: Context-aware buttons that allow users to trigger common research tasks (e.g., "Analyze character consistency") with a single click [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:190-210]().

Sources: [web/src/components/novel-copilot/NovelCopilotDrawer.tsx:189-210](), [web/src/components/novel-copilot/novelCopilotWorkbench.ts]()

---

# Page: Frontend — React Application

# Frontend — React Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/index.html
- web/src/App.tsx
- web/src/__tests__/DraftReviewTab.test.tsx
- web/src/__tests__/LibraryPage.test.tsx
- web/src/__tests__/NovelAtlasPage.test.tsx
- web/src/__tests__/NovelShell.test.tsx
- web/src/components/library/EmptyState.tsx
- web/src/components/world-model/shared/DraftReviewTab.tsx
- web/src/components/world-model/shared/WorldBuildPanel.tsx
- web/src/components/world-model/shared/WorldGenerationDialog.tsx
- web/src/components/world-model/systems/SystemEditor.tsx
- web/src/lib/llmErrorMessages.ts
- web/src/pages/LibraryPage.tsx
- web/src/services/api.ts

</details>



The NovelWriter frontend is a Single Page Application (SPA) built with **React 19** and **Vite**. It provides a high-performance, responsive interface for prose writing and world-model management. The application is structured around two primary workspaces: the **Studio** (for writing and AI generation) and the **Atlas** (for managing the structured world model).

### Core Architecture & Routing

The application entry point is `App.tsx` [web/src/App.tsx:54-95](), which defines the routing structure using `react-router-dom`. The frontend employs a "Shell" architecture where core novel-related state (like the Copilot session) is preserved across navigation between the writing and world-building views.

#### Navigation & Routing Structure
The application uses a nested route structure to manage different operational contexts:
*   **Global Routes**: Library, Settings, and Auth pages are wrapped in a standard `Layout` [web/src/App.tsx:27-41]().
*   **Novel Context**: Routes starting with `/novel/:novelId` or `/world/:novelId` are wrapped in `NovelShell` [web/src/App.tsx:77-83](). This ensures that as a user switches between writing a chapter and checking a character's biography, the underlying AI agent and workspace state remain initialized.
*   **Authentication Gate**: The `RequireAuth` component [web/src/App.tsx:43-52]() protects sensitive routes, redirecting unauthenticated users to the `/login` page.

#### Component Hierarchy Diagram
The following diagram illustrates how the top-level React entities organize the user experience.

**Diagram: Frontend Routing and Shell Hierarchy**
```mermaid
graph TD
    subgraph "App.tsx (Root)"
        A["BrowserRouter"] --> B["QueryClientProvider"]
        B --> C["AuthProvider"]
        C --> D["Routes"]
    end

    subgraph "Global Layout"
        D --> E["/library (LibraryPage)"]
        D --> F["/settings (Settings)"]
    end

    subgraph "NovelShell (State Persistence)"
        D --> G["NovelShell"]
        G --> H["/novel/:id (NovelStudioPage)"]
        G --> I["/world/:id (NovelAtlasPage)"]
        G --> J["/novel/:id/chapter/:num/results (GenerationResults)"]
    end

    E -- "api.listNovels()" --> K["Backend API"]
    H -- "streamContinuation()" --> K
    I -- "useWorldEntities()" --> K
```
Sources: [web/src/App.tsx:54-95](), [web/src/pages/LibraryPage.tsx:24-28](), [web/src/services/api.ts:166-170]()

---

### Global Providers & Contexts

The frontend relies on several React Contexts to manage global state and cross-cutting concerns:

| Context | Purpose | File Reference |
| :--- | :--- | :--- |
| `AuthContext` | Manages user session, login state, and GitHub OAuth flows. | [web/src/App.tsx:7]() |
| `UiLocaleContext` | Handles i18n, providing the `t` function for localized strings. | [web/src/App.tsx:9]() |
| `PerformanceModeContext` | Toggles UI optimizations (e.g., reducing animations) for lower-end devices. | [web/src/App.tsx:8]() |
| `NovelShellContext` | Synchronizes layout state (like drawer widths) between Studio and Atlas. | [web/src/__tests__/NovelAtlasPage.test.tsx:10]() |

---

### Primary Workspaces

The application is split into two specialized environments that interact with the same underlying data but serve different stages of the creative process.

#### 1. Novel Studio — Writing Workspace
The **Studio** is the primary interface for prose creation. It manages the lifecycle of a chapter from initial drafting to AI-assisted continuation.
*   **Key Component**: `NovelStudioPage.tsx`.
*   **Features**: Stage-based navigation (Chapter, Write, Results), debounced autosave via `ChapterEditor`, and SSE-based streaming for AI generation.
*   **For details, see [Novel Studio — Writing Workspace](#5.1)**.

#### 2. Novel Atlas — World Model Workspace
The **Atlas** provides a structured view of the "World Model." It allows users to manage the entities, relationships, and systems that the AI uses for context.
*   **Key Component**: `NovelAtlasPage.tsx`.
*   **Features**: Entity navigators, relationship graphs, and a "Draft Review" system for vetting AI-extracted world data.
*   **For details, see [Novel Atlas — World Model Workspace](#5.2)**.

---

### Data Fetching & API Layer

The frontend communicates with the FastAPI backend through a centralized service layer in `api.ts`.

*   **Standard Requests**: Uses `fetchJson` and `request` wrappers to handle JSON payloads and error parsing [web/src/services/api.ts:48-157]().
*   **Streaming**: The `streamContinuation` function [web/src/services/api.ts:166-219]() implements an NDJSON (Newline Delimited JSON) parser to handle real-time AI prose generation.
*   **State Management**: `TanStack Query` (React Query) is used extensively for caching and synchronizing server state, with keys organized in patterns like `novelKeys.all` [web/src/pages/LibraryPage.tsx:25]().

**Diagram: API Request Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant API as "api.ts (Service)"
    participant BE as "FastAPI Backend"

    UI->>API: call api.getNovel(id)
    API->>BE: GET /api/novels/{id}
    BE-->>API: 200 OK (JSON)
    API-->>UI: Typed Novel Object

    Note over UI, BE: Streaming Continuation
    UI->>API: streamContinuation(data)
    API->>BE: POST /api/novels/{id}/continue/stream
    loop NDJSON Stream
        BE-->>API: {"event": "token", "text": "..."}
        API-->>UI: yield StreamEvent
    end
```
Sources: [web/src/services/api.ts:107](), [web/src/services/api.ts:166-219]()

---

### Supporting Pages

Beyond the workspaces, the frontend includes several utility pages:
*   **Library Page**: Displays a grid of novels using `WorkCard` [web/src/pages/LibraryPage.tsx:125-127](). It handles novel uploads via a hidden file input [web/src/pages/LibraryPage.tsx:76-83]().
*   **Settings Page**: Allows users to configure LLM parameters, manage "Bring Your Own Key" (BYOK) settings, and toggle performance modes.
*   **Auth Pages**: Includes the `Login` page which supports standard credentials and GitHub OAuth [web/src/services/api.ts:53-81]().

**For details on these pages and the API service, see [Library, Auth & Settings Pages](#5.3)**.
**For details on localization and client-side storage, see [Frontend Warnings, Storage & Localization](#5.4)**.

---
**Sources:**
*   Routing logic: [web/src/App.tsx:54-95]()
*   Library management: [web/src/pages/LibraryPage.tsx:18-133]()
*   API services: [web/src/services/api.ts:48-219]()
*   Atlas integration: [web/src/__tests__/NovelAtlasPage.test.tsx:159-215]()

---

# Page: Novel Studio — Writing Workspace

# Novel Studio — Writing Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/components/detail/ChapterContent.tsx
- web/src/components/detail/ChapterEditor.tsx
- web/src/components/generation/DriftWarningPopover.tsx
- web/src/components/generation/ProseWarningsPanel.tsx
- web/src/components/studio/StudioAssistantPanel.tsx
- web/src/components/studio/panels/InjectionSummaryPanel.tsx
- web/src/components/studio/rail/StudioChapterList.tsx
- web/src/components/studio/rail/StudioModeRailSection.tsx
- web/src/components/studio/rail/StudioNavigationRail.tsx
- web/src/components/studio/stages/ContinuationResultsStage.tsx
- web/src/components/studio/stages/ContinuationSetupStage.tsx
- web/src/components/ui/plain-text-content.tsx
- web/src/index.css
- web/src/lib/postcheckWhitelistStorage.ts
- web/src/lib/uiMessages.ts
- web/src/pages/NovelStudioPage.tsx

</details>



The **Novel Studio** is the primary writing environment within NovelWriter, designed for high-focus prose creation and AI-assisted continuation. It integrates a stage-based navigation system that allows writers to transition between drafting, configuring AI generations, reviewing results, and managing world model elements without leaving the context of their current chapter.

## Architecture & State Management

The Studio workspace is implemented in `NovelStudioPage.tsx` and utilizes a "Stage" architecture. The UI state is heavily driven by URL search parameters, ensuring that the workspace configuration (active chapter, current stage, and selected entities) is bookmarkable and persists through refreshes.

### Workspace Layout
The layout follows the `NovelShellLayout` pattern, consisting of three main vertical columns:
1.  **StudioNavigationRail**: Left-side navigation for chapter selection and stage switching [web/src/components/studio/rail/StudioNavigationRail.tsx:12-40]().
2.  **ArtifactStage**: The central workspace area that renders the active stage component (Editor, Setup, or Results) [web/src/pages/NovelStudioPage.tsx:44-53]().
3.  **StudioAssistantPanel / InjectionSummaryPanel**: Right-side utility panels providing world model status or AI context transparency [web/src/components/studio/StudioAssistantPanel.tsx:6-24]().

### Stage-Based Navigation
The `activeStage` is derived from `routeState.stage` [web/src/pages/NovelStudioPage.tsx:113-115](). The following stages are supported:

| Stage | Component | Purpose |
| :--- | :--- | :--- |
| `chapter` | `ChapterEditor` / `ChapterContent` | Primary writing and reading interface. |
| `write` | `ContinuationSetupStage` | Configuring parameters for AI prose generation. |
| `results` | `ContinuationResultsStage` | Streaming AI output and selecting variants. |
| `entity` | `StudioEntityStage` | Focused view of a specific World Entity. |
| `relationship`| `StudioRelationshipStage` | Managing connections between entities. |
| `system` | `StudioSystemStage` | Editing world systems (magic, tech, etc.). |
| `review` | `StudioDraftReviewStage` | Reviewing pending world model changes. |

### Data Flow: Workspace State
The following diagram illustrates how URL parameters synchronize with the React component tree.

**Studio State Synchronization**
```mermaid
graph TD
    URL["URL SearchParams"] -- "parse via useNovelShell" --> RS["routeState (NovelShellContext)"]
    RS -- "stage='write'" --> CSS["ContinuationSetupStage"]
    RS -- "chapterNum=5" --> CE["ChapterEditor (Ch. 5)"]
    RS -- "entityId=123" --> SES["StudioEntityStage"]
    
    CE -- "setStudioChapterSearchParams" --> URL
    CSS -- "setStudioStageSearchParams" --> URL
```
Sources: [web/src/pages/NovelStudioPage.tsx:54-71](), [web/src/components/novel-shell/NovelShellRouteState.ts]()

---

## Chapter Editor & Persistence

The `ChapterEditor` provides a distraction-free writing interface with integrated AI safety checks and automated persistence.

### Debounced Autosave
To prevent data loss, the Studio uses `useDebouncedAutoSave` [web/src/pages/NovelStudioPage.tsx:36-36](). When a user types in the `textarea`, the `editorContent` state is updated immediately. After a period of inactivity (`AUTO_SAVE_DELAY = 3000ms`), the `useUpdateChapter` hook is triggered to persist the content to the backend [web/src/pages/NovelStudioPage.tsx:92-92](), [web/src/pages/NovelStudioPage.tsx:18-18]().

### Prose & Drift Highlights
The editor supports `TextAnnotation` for real-time feedback:
*   **Drift Warnings**: If the AI detects terms that contradict the world model, they are highlighted using `AnnotatedSpan` [web/src/components/ui/plain-text-content.tsx:96-102]().
*   **Navigation**: The `handleJumpToTerm` function in the editor allows users to cycle through occurrences of problematic terms by calculating pixel offsets via a hidden mirror DOM element [web/src/components/detail/ChapterEditor.tsx:15-38]().

Sources: [web/src/components/detail/ChapterEditor.tsx:40-64](), [web/src/components/ui/plain-text-content.tsx:8-17]()

---

## Continuation Pipeline

The continuation process is split into two distinct stages: **Setup** and **Results**.

### ContinuationSetupStage
This stage captures the user's intent and generation parameters [web/src/components/studio/stages/ContinuationSetupStage.tsx:24-58]().
*   **Instruction**: A free-text area for guiding the AI [web/src/components/studio/stages/ContinuationSetupStage.tsx:99-109]().
*   **Context Control**: Users can specify how many previous chapters to include in the LLM context (1–5 chapters) [web/src/components/studio/stages/ContinuationSetupStage.tsx:165-165]().
*   **Parameters**: Configuration for `temperature` (0.0–2.0) and the number of variants to generate [web/src/components/studio/stages/ContinuationSetupStage.tsx:166-167]().

### ContinuationResultsStage (SSE Streaming)
The results stage manages the lifecycle of an AI generation request using Server-Sent Events (SSE).

1.  **Initiation**: Calls `streamContinuation` from the API service [web/src/components/studio/stages/ContinuationResultsStage.tsx:169-169]().
2.  **Streaming**: Consumes a `ReadableStream`, updating the `variants` state as chunks arrive for different continuation versions [web/src/components/studio/stages/ContinuationResultsStage.tsx:172-190]().
3.  **Variant Selection**: Users can compare multiple AI outputs. Adopting a variant triggers `useCreateChapter` to append the selected text as a new chapter [web/src/components/studio/stages/ContinuationResultsStage.tsx:110-110]().

**Continuation Generation Logic**
```mermaid
sequenceDiagram
    participant UI as ContinuationResultsStage
    participant API as streamContinuation (api.ts)
    participant BE as Backend (FastAPI)
    
    UI->>API: POST /api/novels/{id}/continue
    API->>BE: Establish SSE Connection
    BE-->>UI: event: start (total_variants)
    loop For each chunk
        BE-->>UI: event: delta (content_chunk)
        UI->>UI: Update VariantState[i].content
    end
    BE-->>UI: event: debug (drift_warnings)
    UI->>UI: setIsDone(true)
```
Sources: [web/src/components/studio/stages/ContinuationResultsStage.tsx:167-200](), [web/src/services/api.ts]()

---

## AI Transparency & Feedback

### InjectionSummaryPanel
The `InjectionSummaryPanel` provides visibility into what information the AI "saw" during generation. It categorizes injected context into:
*   **Lore**: Lorebook entries matched via Aho-Corasick.
*   **Entities**: Active world entities included in the prompt.
*   **Relationships**: Known connections between entities.
*   **Systems**: Rules of the world applied to the generation.

This panel helps writers understand why an AI might have made specific creative choices based on the structured World Model [web/src/components/studio/panels/InjectionSummaryPanel.tsx]().

### Prose Warnings Panel
The `ProseWarningsPanel` displays deterministic quality checks performed on the generated text [web/src/components/generation/ProseWarningsPanel.tsx:12-32](). It groups warnings by rule code:
*   `repeated_ngram`: Detects repetitive phrases.
*   `long_paragraph`: Flags walls of text.
*   `abnormal_sentence_length`: Identifies potential pacing issues.
*   `summary_tone`: Warns if the AI is "telling" instead of "showing".

Sources: [web/src/components/generation/ProseWarningsPanel.tsx:16-21](), [web/src/lib/warningMessages.ts]()

---

## Auxiliary UI Components

### StudioNavigationRail
The rail manages the global "Studio" context [web/src/components/studio/rail/StudioNavigationRail.tsx:12-40]().
*   **Search**: Filters the `chapters` list using `matchesChapterSearch` [web/src/components/studio/rail/StudioNavigationRail.tsx:57-64]().
*   **Mode Selection**: Contains `StudioModeRailSection` for switching between Writing and Atlas (World) views [web/src/components/studio/rail/StudioModeRailSection.tsx]().

### StudioAssistantPanel
A right-side companion that displays:
*   **Current Focus**: The chapter currently being edited [web/src/components/studio/StudioAssistantPanel.tsx:52-59]().
*   **World Status**: Integration with `WorldBuildPanel` to show the progress of background extraction jobs (Bootstrap) [web/src/components/studio/StudioAssistantPanel.tsx:97-97]().
*   **Contextual Actions**: Dynamic buttons that launch the **Copilot** for research based on the current stage (e.g., "Research this entity") [web/src/components/studio/StudioAssistantPanel.tsx:73-96]().

Sources: [web/src/components/studio/StudioAssistantPanel.tsx:33-49](), [web/src/pages/NovelStudioPage.tsx:72-78]()

---

# Page: Novel Atlas — World Model Workspace

# Novel Atlas — World Model Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/__tests__/SystemEditor.test.tsx
- web/src/__tests__/uiLocale.test.tsx
- web/src/components/atlas/entities/EntityNavigator.tsx
- web/src/components/atlas/relationships/RelationshipSidebarPanel.tsx
- web/src/components/atlas/review/DraftReviewNavigator.tsx
- web/src/components/atlas/review/DraftReviewSummaryCard.tsx
- web/src/components/atlas/systems/SystemNavigator.tsx
- web/src/components/atlas/systems/SystemsWorkspace.tsx
- web/src/components/world-model/entities/EntityDetail.tsx
- web/src/components/world-model/relationships/RelationshipsTab.tsx
- web/src/components/world-model/shared/WorldpackPanel.tsx
- web/src/components/world-model/systems/LegacyGraphReadonly.tsx
- web/src/lib/worldSystemDisplay.ts
- web/src/pages/CopyrightNotice.tsx
- web/src/pages/NovelAtlasPage.tsx
- web/src/pages/Privacy.tsx
- web/src/pages/Terms.tsx

</details>



The **Novel Atlas** is the specialized workspace for managing a novel's "World Model" — the structured repository of characters, locations, items, relationships, and higher-order systems. While the **Studio** focuses on prose generation and chapter management, the Atlas provides a dedicated interface for maintaining ontological consistency across the narrative.

Implemented primarily in `NovelAtlasPage.tsx` [web/src/pages/NovelAtlasPage.tsx:52](), it serves as the administrative hub for entities, relationships, and systems, supporting both manual curation and AI-assisted extraction.

---

## 1. Workspace Architecture & State Management

The Atlas follows a "Three-Zone" layout strategy [web/src/pages/NovelAtlasPage.tsx:80-99]():
1.  **Navigator (Left):** Context-specific lists (Entity list, System list, or Draft Review list).
2.  **Main Stage (Center):** The primary editor or visualization (Entity Details, Relationship Graph, or System Editor).
3.  **Copilot Drawer (Right):** AI research and cleanup tools.

### Route and Search Parameter Sync
The workspace state is heavily driven by URL search parameters via `useNovelShell` and `useSearchParams` [web/src/pages/NovelAtlasPage.tsx:56-57](). This allows for deep-linking into specific entities or systems.

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `tab` | `AtlasWorkbenchTab` | Switches between `entities`, `relationships`, `systems`, and `review`. |
| `entity` | `number` | ID of the currently selected WorldEntity. |
| `system` | `number` | ID of the currently selected WorldSystem. |
| `relationship` | `number` | ID of a relationship to highlight in the graph. |
| `reviewKind` | `DraftReviewKind` | Filters the review tab by `entities`, `relationships`, or `systems`. |

**Sources:** [web/src/pages/NovelAtlasPage.tsx:117-134](), [web/src/components/novel-shell/NovelShellRouteState.ts:23-33]()

---

## 2. Entity Management

Entities are managed via the `EntityNavigator` and `EntityDetail` components.

### EntityDetail & AttributeRow
The `EntityDetail` component [web/src/components/world-model/entities/EntityDetail.tsx:33]() provides a comprehensive editor for a `WorldEntity`. It supports:
*   **Inline Editing:** Direct modification of name and description [web/src/components/world-model/entities/EntityDetail.tsx:121-125]().
*   **Alias Management:** Adding/removing alternative names used by the Aho-Corasick matcher during prose generation [web/src/components/world-model/entities/EntityDetail.tsx:98-111]().
*   **Attributes:** Key-value pairs (e.g., "Age", "Motivation") managed via `AttributeRow`.
*   **Drag-and-Drop Reordering:** Attributes can be reordered using `@dnd-kit`, which triggers the `useReorderAttributes` hook [web/src/components/world-model/entities/EntityDetail.tsx:63-73]().

### Visual Identity Space to Code Mapping
The following diagram maps UI interactions to the underlying hooks and API calls.

**Entity Interaction Data Flow**
```mermaid
graph TD
    subgraph "UI: EntityDetail.tsx"
        A["InlineEdit (Name)"]
        B["Type Dropdown"]
        C["AttributeRow (Dnd)"]
        D["Delete Button"]
    end

    subgraph "Hooks: useEntities.ts"
        E["useUpdateEntity"]
        F["useReorderAttributes"]
        G["useDeleteEntity"]
    end

    subgraph "Backend: /api/world/entities"
        H["PATCH /{id}"]
        I["POST /{id}/reorder"]
        J["DELETE /{id}"]
    end

    A --> E
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
```
**Sources:** [web/src/components/world-model/entities/EntityDetail.tsx:48-53](), [web/src/hooks/world/useEntities.ts:10-10]()

---

## 3. Relationship Management

The `RelationshipsTab` [web/src/components/world-model/relationships/RelationshipsTab.tsx:68]() visualizes the connections between entities.

### StarGraph and Inspector
*   **StarGraph:** A force-directed or radial visualization centered on the `selectedEntityId`. It displays all `WorldRelationship` objects where the entity is either the source or target [web/src/components/world-model/relationships/RelationshipsTab.tsx:46-54]().
*   **RelationshipInspector:** Appears when an edge is selected, allowing for the modification of the relationship label, description, or visibility [web/src/components/world-model/relationships/RelationshipsTab.tsx:56-63]().

### Relationship Sidebar
The `RelationshipSidebarPanel` [web/src/components/atlas/relationships/RelationshipSidebarPanel.tsx:10]() provides a quick summary of the current entity's connections and access to AI-suggested relationships via the Copilot [web/src/components/atlas/relationships/RelationshipSidebarPanel.tsx:60-68]().

**Sources:** [web/src/components/world-model/relationships/RelationshipsTab.tsx:84-93](), [web/src/components/atlas/relationships/RelationshipSidebarPanel.tsx:26-31]()

---

## 4. Systems Workspace

Systems are higher-order structures (hierarchies, timelines, lists) that organize entities or events.

### SystemNavigator
The `SystemNavigator` [web/src/components/atlas/systems/SystemNavigator.tsx:22]() manages the list of `WorldSystem` objects. It supports filtering, searching, and bulk confirmation/rejection of AI-generated system drafts [web/src/components/atlas/systems/SystemNavigator.tsx:122-139]().

### System Display Types
Systems support multiple display formats [web/src/components/atlas/systems/SystemNavigator.tsx:14-20]():
1.  **Hierarchy:** Tree-like structures (e.g., family trees, military ranks).
2.  **Timeline:** Chronological event sequences.
3.  **List:** Flat collections of categorized data.
4.  **Graph (Legacy):** Read-only visualization for older data formats [web/src/components/world-model/systems/LegacyGraphReadonly.tsx:26]().

### Legacy Graph Handling
If a system has the `display_type: 'graph'`, the Atlas renders `LegacyGraphReadonly` [web/src/components/world-model/systems/LegacyGraphReadonly.tsx:48](). This component parses raw JSON nodes and edges to provide a fallback view for systems created in previous versions of the software [web/src/components/world-model/systems/LegacyGraphReadonly.tsx:31-45]().

**Sources:** [web/src/components/atlas/systems/SystemNavigator.tsx:75-81](), [web/src/__tests__/SystemEditor.test.tsx:23-46]()

---

## 5. Draft Review System

The `DraftReviewTab` and its associated components handle the lifecycle of entities and relationships extracted by the **Bootstrap Job** or **Copilot**.

### Review Workflow
Items extracted by AI are initially marked with `status: 'draft'`.
1.  **DraftReviewNavigator:** Displays a filtered list of all draft items across the novel [web/src/components/atlas/review/DraftReviewNavigator.tsx:14]().
2.  **DraftReviewSummaryCard:** Provides a high-level count of pending items [web/src/components/atlas/review/DraftReviewSummaryCard.tsx]().
3.  **AI Cleanup:** A specialized Copilot mode (`buildDraftCleanupCopilotLaunchArgs`) can be triggered to deduplicate or refine drafts in bulk [web/src/components/atlas/review/DraftReviewNavigator.tsx:129-134]().

**Draft Review UI-to-Code Mapping**
```mermaid
graph LR
    subgraph "DraftReviewNavigator.tsx"
        K["KindSelector (Entities/Rels/Systems)"]
        L["Search Input"]
        M["AI Cleanup Button"]
    end

    subgraph "Navigation Logic"
        N["setAtlasReviewKindSearchParams"]
        O["buildDraftCleanupCopilotLaunchArgs"]
    end

    subgraph "Hooks & Context"
        P["useWorldEntities(status='draft')"]
        Q["useWorldRelationships(status='draft')"]
        R["useNovelCopilot().openDrawer"]
    end

    K --> N
    L --> P
    M --> O
    O --> R
```
**Sources:** [web/src/components/atlas/review/DraftReviewNavigator.tsx:38-40](), [web/src/pages/NovelAtlasPage.tsx:29-31]()

---

## 6. World Generation from Free-Text

The Atlas includes a `WorldBuildPanel` [web/src/components/world-model/shared/WorldBuildPanel.tsx]() (referenced in `NovelAtlasPage`) that allows users to paste free-text descriptions. This triggers the backend world generation pipeline to extract entities and relationships automatically, which then appear in the **Draft Review** tab for user verification.

**Sources:** [web/src/pages/NovelAtlasPage.tsx:16](), [web/src/components/atlas/systems/SystemNavigator.tsx:8]()

---

# Page: Library, Auth & Settings Pages

# Library, Auth & Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/031_add_chapter_source_metadata.py
- tests/test_migration_031_chapter_source_metadata_preserves_titles.py
- web/src/__tests__/LibraryPage.test.tsx
- web/src/__tests__/Login.test.tsx
- web/src/__tests__/chaptersPlainText.test.ts
- web/src/__tests__/useDeleteChapter.test.ts
- web/src/components/library/EmptyState.tsx
- web/src/components/settings/LlmConfigCard.tsx
- web/src/hooks/novel/useDeleteChapter.ts
- web/src/lib/chaptersPlainText.ts
- web/src/pages/LibraryPage.tsx
- web/src/pages/Login.tsx
- web/src/services/api.ts

</details>



This section covers the peripheral but essential pages of the NovelWriter (NovWr) frontend: the **Library** for novel management, the **Login** system supporting multiple deployment modes, and the **Settings** for LLM configuration. It also details the `api.ts` service layer which handles specialized communication patterns like NDJSON streaming.

## 1. Library Page

The Library page serves as the entry point for users to manage their collection of novels. It provides a grid-based view of existing works and a mechanism for importing new content via `.txt` files.

### 1.1 Novel Upload & Consent
The upload process requires explicit user consent regarding data rights, which is enforced at the API level. When a user selects a file, the frontend automatically extracts a title from the filename and submits it to the backend.

*   **Implementation**: `handleFileSelected` triggers `api.uploadNovel` [web/src/pages/LibraryPage.tsx:48-60]().
*   **Consent Versioning**: The frontend sends a hardcoded `UPLOAD_CONSENT_VERSION` ('2026-03-06') and a `consent_acknowledged` flag in the `FormData` to satisfy backend validation [web/src/services/api.ts:50-124]().
*   **State Management**: Uses `@tanstack/react-query` with the `novelKeys.all` key to manage the novel list cache [web/src/pages/LibraryPage.tsx:24-28]().

### 1.2 Work Grid & Empty State
*   **WorkCard**: Displays individual novel metadata and provides a delete action [web/src/pages/LibraryPage.tsx:126]().
*   **EmptyState**: A specialized component rendered when the novel list is empty, prompting the user to create their first work [web/src/components/library/EmptyState.tsx:6-29]().
*   **Deletion Logic**: Deleting a novel triggers a mutation that also clears local storage flags related to world-building onboarding for that specific ID [web/src/pages/LibraryPage.tsx:30-36]().

**Sources:** [web/src/pages/LibraryPage.tsx](), [web/src/services/api.ts](), [web/src/components/library/EmptyState.tsx]()

---

## 2. Authentication System

NovWr implements a dual-mode authentication system depending on the `VITE_DEPLOY_MODE` environment variable.

### 2.1 Deployment Modes
| Mode | Mechanism | Key Code Entities |
| :--- | :--- | :--- |
| **Selfhost** | Simple Username/Password | `api.login` [web/src/services/api.ts:53-63]() |
| **Hosted** | GitHub OAuth + Invite Codes | `api.getGitHubLoginUrl`, `api.inviteRegister` [web/src/services/api.ts:65-81]() |

### 2.2 Login Flow & Redirect Security
The `Login.tsx` component handles the redirection logic to ensure users return to their intended page (e.g., a specific chapter) after authenticating.

*   **Safe Redirects**: The `resolveSafeClientRedirect` function prevents Open Redirect vulnerabilities by validating that the `redirect_to` parameter belongs to the same origin and does not point to sensitive paths like `/api` or `/login` [web/src/pages/Login.tsx:24-37]().
*   **OAuth Error Mapping**: `getOAuthErrorMessage` maps backend error codes (e.g., `github_oauth_signup_blocked`) to localized UI messages [web/src/pages/Login.tsx:51-68]().

### 2.3 Auth Logic Flow
The following diagram illustrates the interaction between the Login page and the Auth Service.

**Authentication Flow Diagram**
```mermaid
sequenceDiagram
    participant U as User
    participant L as Login Page (React)
    participant A as api.ts (Service)
    participant B as Backend (FastAPI)

    U->>L: Enters Credentials / Invite
    L->>A: login() or inviteRegister()
    A->>B: POST /api/auth/login (URLSearchParams)
    B-->>A: { access_token, token_type }
    A-->>L: JSON Response
    L->>L: navigate(postLoginDestination)
```
**Sources:** [web/src/pages/Login.tsx](), [web/src/services/api.ts](), [web/src/__tests__/Login.test.tsx]()

---

## 3. Settings & LLM Configuration

The Settings page primarily manages the connection to Large Language Models (LLMs), supporting both server-side global keys and client-side "Bring Your Own Key" (BYOK) configurations.

### 3.1 BYOK Management
Users can provide their own API keys which are stored in the browser and sent via specialized headers.
*   **Connection Testing**: The `testLlmConnection` function validates the current LLM configuration (model availability, latency, and capabilities) [web/src/services/api.ts:159-164]().
*   **Headers**: The `llmHeaders()` wrapper (from `apiClient.ts`) injects the necessary keys into outgoing requests for generation [web/src/services/api.ts:148]().

**Sources:** [web/src/services/api.ts](), [web/src/components/settings/LlmConfigCard.tsx]()

---

## 4. API Service Layer (`api.ts`)

The `api.ts` file is the central repository for frontend-backend communication, wrapping the low-level `apiClient.ts` utilities.

### 4.1 Continuation Streaming (NDJSON)
The `streamContinuation` function is a critical implementation for the AI writing experience. It handles asynchronous generator-based streaming of LLM output.

*   **Retry Logic**: Implements a retry mechanism for `503 Service Unavailable` errors, respecting the `Retry-After` header unless a non-retriable code is returned [web/src/services/api.ts:171-192]().
*   **NDJSON Parsing**: The stream consumes a `ReadableStream` and splits it by newlines. Each line is parsed as a `StreamEvent` [web/src/services/api.ts:199-219]().

### 4.2 Data Transformation Utilities
The frontend includes utilities to handle chapter titles and labels, ensuring consistency between raw source data and user-edited titles.
*   **Heading Stripping**: `stripLeadingChapterHeading` removes patterns like "Chapter 1" or "第一章" from titles to provide a clean display [web/src/lib/chaptersPlainText.ts:71-75]().
*   **Search Matching**: `matchesChapterSearch` allows users to search for chapters by their internal sequence number or their display title [web/src/lib/chaptersPlainText.ts:96-125]().

### 4.3 Code Entity Mapping
This diagram maps the high-level functional areas to the specific service functions in the codebase.

**Service Layer Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Auth"
        "Novel Mgmt"
        "AI Generation"
        "World Building"
    end

    subgraph "Code Entity Space (api.ts)"
        "User Auth" --> "api.login"
        "User Auth" --> "api.getGitHubLoginUrl"
        "Novel Mgmt" --> "api.uploadNovel"
        "Novel Mgmt" --> "api.listNovels"
        "AI Generation" --> "api.continueNovel"
        "AI Generation" --> "streamContinuation"
        "World Building" --> "api.testLlmConnection"
    end

    subgraph "Data Models (api.ts)"
        "api.uploadNovel" --> "Novel"
        "streamContinuation" --> "StreamEvent"
        "api.continueNovel" --> "ContinueResponse"
    end
```

**Sources:** [web/src/services/api.ts](), [web/src/lib/chaptersPlainText.ts](), [web/src/hooks/novel/useDeleteChapter.ts]()

---

# Page: Frontend Warnings, Storage & Localization

# Frontend Warnings, Storage & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/__tests__/postcheckStorage.test.ts
- web/src/__tests__/uiMessagePacks.test.ts
- web/src/components/generation/ProseWarningsPanel.tsx
- web/src/components/studio/stages/ContinuationResultsStage.tsx
- web/src/lib/postcheckActiveWarningsStorage.ts
- web/src/lib/uiLocale.ts
- web/src/lib/uiLocaleSchema.ts
- web/src/lib/uiMessagePacks/legal.ts
- web/src/lib/uiMessagePacks/novel.ts
- web/src/lib/uiMessages.ts
- web/src/pages/GenerationResults.tsx
- web/src/pages/NovelStudioPage.tsx

</details>



This page documents the client-side infrastructure for data persistence, prose validation feedback, and the internationalization (i18n) system. These utilities ensure that user preferences, generation metadata, and content warnings remain consistent across sessions and navigation states.

## Client-Side Storage Utilities

NovelWriter utilizes `localStorage` and `sessionStorage` to manage transient state that does not require backend persistence, such as dismissed warnings and debug information for AI generations.

### Postcheck & Drift Warnings
When the AI generates a continuation, the backend performs "postchecks" to detect lore drift (e.g., using a character name that hasn't been introduced or violating a world rule). These are persisted locally to maintain the UI state during a writing session.

*   **`postcheckActiveWarningsStorage`**: Stores active drift warnings associated with a specific chapter. It uses a key format `novwr_postcheck_active_{novelId}_{chapterNumber}` [web/src/lib/postcheckActiveWarningsStorage.ts:4-10]().
    *   **Freshness Validation**: To prevent warnings from a deleted chapter appearing on a new chapter with the same number, the storage includes a `createdAt` timestamp. If the provided `createdAt` does not match the stored value, the data is treated as stale and cleared [web/src/lib/postcheckActiveWarningsStorage.ts:30-35]().
*   **`postcheckWhitelistStorage`**: Stores terms that the user has explicitly dismissed (whitelisted) to prevent them from triggering further warnings for a specific novel [web/src/components/studio/stages/ContinuationResultsStage.tsx:112-115]().

### Debug & Session Storage
*   **`generationResultsDebugStorage`**: Used to store `ContinueDebugSummary` data. This is particularly important for "Reload Mode" in the `ContinuationResultsStage`, where the UI needs to reconstruct the generation context (like drift warnings and token usage) from a previous session [web/src/components/studio/stages/ContinuationResultsStage.tsx:16-17]().

### Data Flow: Generation to Warning UI
The following diagram illustrates how generation results and their associated warnings are processed and persisted.

**Generation Warning Data Flow**
```mermaid
graph TD
    subgraph "Backend"
        A["POST /api/llm/continue"] --> B["Postcheck Logic"]
        B --> C["PostcheckWarning[]"]
    end

    subgraph "Frontend Services"
        D["streamContinuation"] --> E["ContinuationResultsStage"]
    end

    subgraph "Local Storage"
        F["postcheckActiveWarningsStorage"]
        G["postcheckWhitelistStorage"]
        H["generationResultsDebugStorage"]
    end

    subgraph "UI Components"
        I["DriftWarningPopover"]
        J["ProseWarningsPanel"]
    end

    C -- "SSE Stream" --> D
    E -- "setActiveWarnings()" --> F
    E -- "saveGenerationResultsDebug()" --> H
    F -- "getActiveWarnings()" --> I
    G -- "getWhitelist()" --> I
    E -- "renderWarningMessage()" --> J
```
**Sources:** [web/src/components/studio/stages/ContinuationResultsStage.tsx:117-147](), [web/src/lib/postcheckActiveWarningsStorage.ts:17-50](), [web/src/components/generation/ProseWarningsPanel.tsx:8-10]().

---

## Internationalization (i18n) System

The i18n system manages multi-language support through a decentralized message registration pattern.

### Locale Management
*   **`uiLocale.ts`**: Handles the resolution and persistence of the user's preferred language.
    *   **Resolution Order**: It checks `localStorage` (`novwr_ui_locale`), then the `lang` attribute of the HTML document, falling back to `zh` (Simplified Chinese) [web/src/lib/uiLocale.ts:44-50]().
    *   **Application**: `applyUiLocaleToDocument` updates `document.documentElement.lang` and a `data-ui-locale` attribute for CSS targeting [web/src/lib/uiLocale.ts:61-66]().
*   **`uiLocaleSchema.ts`**: Defines supported locales (`zh`, `en`) and their fallback chains. For example, `en` falls back to `zh` if a specific key is missing [web/src/lib/uiLocaleSchema.ts:14-27]().

### Message Packs & Registration
Instead of a single massive JSON file, NovelWriter uses "Message Packs" that are registered dynamically. This allows for better code splitting.

*   **`uiMessages.ts`**: Provides the core `translateUiMessage` function and the `registerUiMessages` utility. It supports both static strings and functional messages that accept parameters [web/src/lib/uiMessages.ts:12-13]().
*   **Packs**:
    *   `novel.ts`: Contains UI strings for the Studio and Atlas (World Model) [web/src/lib/uiMessagePacks/novel.ts:3-34]().
    *   `copilot.ts`: Strings for the AI Research Assistant.
    *   `legal.ts`: Terms of Service and Privacy Policy, which are only imported when needed to reduce the initial bundle size [web/src/__tests__/uiMessagePacks.test.ts:4-18]().

### Warning Message Rendering
Prose warnings (e.g., `repeated_ngram`, `long_paragraph`) use a specialized fallback strategy. The `renderWarningMessage` function attempts to translate the warning using a `message_key` provided by the backend. If the key is missing or translation fails, it falls back to a hardcoded `message` string sent by the API [web/src/components/generation/ProseWarningsPanel.tsx:8-23]().

**i18n Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        L1["UiLocaleContext"]
        L2["translateUiMessage"]
        L3["getUiLocaleFallbackChain"]
    end

    subgraph "Data Space (Code Entities)"
        D1["SUPPORTED_UI_LOCALES"]
        D2["worldModelZhMessages"]
        D3["legalEnMessages"]
        D4["UI_LOCALE_STORAGE_KEY"]
    end

    L1 -- "uses" --> D1
    L2 -- "reads from" --> D2
    L2 -- "reads from" --> D3
    L1 -- "persists to" --> D4
    L3 -- "defines" --> D1
```
**Sources:** [web/src/lib/uiLocale.ts:21-28](), [web/src/lib/uiMessages.ts:1-13](), [web/src/lib/uiLocaleSchema.ts:1-5](), [web/src/lib/uiMessagePacks/novel.ts:1-10]().

---

## Key Functions & Implementation Details

### Warning Persistence
| Function | File | Description |
| :--- | :--- | :--- |
| `setActiveWarnings` | `postcheckActiveWarningsStorage.ts` | Serializes an array of `PostcheckWarning` objects to `localStorage` with a chapter timestamp [52-69](). |
| `getActiveWarnings` | `postcheckActiveWarningsStorage.ts` | Retrieves warnings and performs the `createdAt` identity check to ensure data freshness [17-50](). |
| `addToWhitelist` | `postcheckWhitelistStorage.ts` | Appends a term to the novel-specific ignore list to suppress future drift warnings [web/src/components/studio/stages/ContinuationResultsStage.tsx:112-115](). |

### Locale Resolution
| Function | File | Description |
| :--- | :--- | :--- |
| `resolveInitialUiLocale` | `uiLocale.ts` | Orchestrates the initial load of the locale from storage or browser settings [44-46](). |
| `parseUiLocale` | `uiLocaleSchema.ts` | Normalizes language tags (e.g., `zh-Hans` -> `zh`) and maps them to supported internal keys [46-56](). |
| `renderWarningMessage` | `warningMessages.ts` | Logic for displaying prose warnings, prioritizing i18n keys over backend-provided fallback text [web/src/components/generation/ProseWarningsPanel.tsx:8-23](). |

**Sources:** [web/src/lib/postcheckActiveWarningsStorage.ts:1-70](), [web/src/lib/uiLocale.ts:1-67](), [web/src/lib/uiLocaleSchema.ts:1-70](), [web/src/components/generation/ProseWarningsPanel.tsx:1-115]().

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/workflows/ci-selfhost-smoke.yml
- .github/workflows/ci.yml
- Dockerfile
- scripts/selfhost_smoke.sh
- tests/test_release_pipeline_contract.py

</details>



This section provides a high-level overview of how NovelWriter (NovWr) is packaged, deployed, and validated. The infrastructure is designed to support two primary modes: **Self-host** (the default for individual users) and **Hosted** (managed environments with multi-user features).

The codebase utilizes a modern Python toolchain centered around `uv` for dependency management and a multi-stage Docker build process to ensure consistent environments across local development and production.

## Deployment Options

NovelWriter supports two main deployment strategies, controlled primarily via the `DEPLOY_MODE` environment variable [Dockerfile:62-62]().

### 1. Self-Host (Docker Compose)
This is the recommended path for most users. It uses a single container image that bundles both the FastAPI backend and the React frontend (served as static files).
*   **Data Persistence**: Relies on a host volume mount (typically `./data`) mapped to `/data` in the container [deploy/selfhost/docker-compose.yml:142-142]().
*   **Initialization**: On startup, the container runs `app.selfhost_db_bootstrap` to ensure the SQLite database and migrations are ready before starting the `uvicorn` server [Dockerfile:67-67]().
*   **Tooling**: A convenience `install.sh` script is provided to automate the setup of the Docker environment and the `novwr` CLI [scripts/selfhost_smoke.sh:104-104]().

### 2. Hosted Managed Environment
Used for multi-user instances (e.g., the public demo). This mode enables GitHub OAuth and quota management.
*   **Build Override**: The frontend is built with `VITE_DEPLOY_MODE=hosted` to enable specific UI elements like invite codes [deploy/hosted/docker-compose.yml:134-134]().
*   **Process Management**: Often managed via `systemctl` on the host, utilizing `scripts/deploy_hosted.sh` for zero-downtime-style restarts and health checks [tests/test_release_pipeline_contract.py:63-63]().

For detailed setup instructions and configuration variables, see **[Docker & Self-Host Deployment](#6.1)**.

---

## CI/CD Pipeline

The project uses GitHub Actions to enforce code quality and deployment invariants. The pipeline is split into several functional workflows.

### Continuous Integration (CI)
The primary `ci.yml` workflow runs on every push and pull request [ .github/workflows/ci.yml:3-8](). It includes:
*   **Backend Validation**: Lints with `ruff` and runs the full `pytest` suite [ .github/workflows/ci.yml:29-36]().
*   **Frontend Validation**: Runs `npm run lint` and `vitest` unit tests [ .github/workflows/ci.yml:58-62]().
*   **Invariant Gates**: Specialized tests that ensure critical logic (like bootstrap extraction) hasn't regressed [ .github/workflows/ci.yml:32-34]().
*   **E2E Testing**: Executes Playwright tests in both `mock` and `integration` modes [ .github/workflows/ci.yml:70-158]().

### Release & Mirroring
*   **Docker Publish**: Automatically builds and pushes the official image to `ghcr.io/hurricane0698/novelwriter:latest` [deploy/selfhost/docker-compose.yml:140-140]().
*   **Public Mirroring**: A specialized workflow (`mirror-public.yml`) handles the synchronization of the internal codebase to the public repository, stripping out internal deployment scripts and sensitive configurations defined in `.github/public-mirror-exclude.txt` [tests/test_release_pipeline_contract.py:45-53]().

For a deep dive into workflow triggers and release gates, see **[CI/CD Pipeline](#6.2)**.

---

## Testing Strategy

NovelWriter employs a multi-layered testing architecture to ensure stability across its complex AI and data-processing features.

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Unit/Integration** | `pytest` | Validates backend logic, ORM models, and AI prompt assembly. |
| **Frontend Unit** | `Vitest` | Tests React components and state management hooks. |
| **E2E (Mock)** | `Playwright` | Tests UI flows using MSW to mock backend responses. |
| **E2E (Integration)** | `Playwright` | Tests the UI against a live FastAPI backend (skipping real LLM calls via `E2E_SKIP_LLM`) [ .github/workflows/ci.yml:114-114](). |
| **Smoke Tests** | `bash` | Validates the `install.sh` script and Docker Compose health in a clean environment [scripts/selfhost_smoke.sh:1-150](). |

For more information on writing and running tests, see **[Testing Strategy](#6.3)**.

---

## Infrastructure Visualized

### Deployment & Environment Bridge
This diagram illustrates how environment variables and build arguments bridge the high-level deployment modes to specific code behaviors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Self-Host Mode"
        "Hosted Mode"
    end

    subgraph "Code Entity Space"
        ENV_DEPLOY["DEPLOY_MODE (Env Var)"]
        VITE_MODE["VITE_DEPLOY_MODE (Build Arg)"]
        DB_BOOT["app.selfhost_db_bootstrap"]
        HEALTH["/api/health"]
        DOCKER["Dockerfile"]
    end

    "Self-Host Mode" -->|Sets| ENV_DEPLOY
    "Self-Host Mode" -->|Triggers| DB_BOOT
    ENV_DEPLOY -->|Used in| DOCKER
    VITE_MODE -->|Determines| "UI Features (Auth/Quota)"
    HEALTH -->|Validates| "Deployment Success"
```
**Sources:** [Dockerfile:19-22](), [Dockerfile:62-67](), [deploy/hosted/docker-compose.yml:134-134]()

### CI/CD Workflow & Artifacts
This diagram maps the CI/CD pipeline stages to the scripts and tools that execute them.

```mermaid
graph LR
    subgraph "Pipeline Stages"
        "Lint/Test"
        "Build Image"
        "Smoke Test"
        "Publish"
    end

    subgraph "Code & Tools"
        RUFF["ruff check"]
        PYTEST["pytest tests/"]
        UV_SYNC["scripts/setup_python_env.sh"]
        DOCKER_B["docker build"]
        SMOKE["scripts/selfhost_smoke.sh"]
        INSTALLER["install.sh"]
    end

    "Lint/Test" --> RUFF
    "Lint/Test" --> PYTEST
    PYTEST --> UV_SYNC
    "Build Image" --> DOCKER_B
    "Smoke Test" --> SMOKE
    SMOKE --> INSTALLER
    "Publish" --> "ghcr.io/novelwriter"
```
**Sources:** [ .github/workflows/ci.yml:26-36](), [scripts/selfhost_smoke.sh:78-104](), [tests/test_release_pipeline_contract.py:145-153]()

---

# Page: Docker & Self-Host Deployment

# Docker & Self-Host Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/ISSUE_TEMPLATE/bug_report.yml
- Dockerfile
- app/core/seed_demo.py
- app/models.py
- app/selfhost_db_bootstrap.py
- scripts/generate_demo_window_index_artifact.py
- scripts/selfhost_smoke.sh
- tests/test_chapter_crud.py
- tests/test_release_pipeline_contract.py
- tests/test_seed_demo.py
- tests/test_selfhost_db_bootstrap.py

</details>



This page provides a technical deep dive into the containerization and self-hosting infrastructure of NovelWriter (NovWr). The system is designed to be portable across environments using a multi-stage Docker architecture, automated database bootstrapping, and a health-check contract that ensures reliability during updates.

## Multi-Stage Docker Architecture

The `Dockerfile` employs a three-stage build process to minimize the final image size while ensuring all dependencies (Python and Node.js) are correctly isolated.

### 1. UV Installer Stage (`uv-installer`)
*   **Purpose**: Bootstraps the `uv` package manager.
*   **Implementation**: It reads the required version from `.uv-version` [Dockerfile:8-11]() and installs it to a specific binary directory. This ensures that the build environment uses the exact version of `uv` specified in the repository contract [tests/test_release_pipeline_contract.py:110-111]().

### 2. Frontend Build Stage (`frontend-build`)
*   **Purpose**: Compiles the React 19 SPA.
*   **Implementation**: Uses `node:20-slim`. It accepts build arguments like `VITE_DEPLOY_MODE` (defaulting to `selfhost`) [Dockerfile:20-22]() to configure the frontend behavior (e.g., hiding or showing hosted-only features like GitHub OAuth).

### 3. Backend Build Stage (`backend-build`)
*   **Purpose**: Prepares the Python virtual environment and application code.
*   **Implementation**: 
    *   Copies the `uv` binary from the first stage [Dockerfile:26]().
    *   Executes `scripts/setup_python_env.sh --no-dev` to create a frozen virtual environment in `/app/.venv` [Dockerfile:37]().
    *   Copies the backend source (`app/`), database migrations (`alembic/`), and essential static data assets like `common_words`, `demo`, and `worldpacks` [Dockerfile:39-44]().

### 4. Runtime Stage
*   **Purpose**: Final production-ready image.
*   **Implementation**: 
    *   Based on `python:3.13-slim`.
    *   Aggregates the `.venv` and source from `backend-build` and the compiled static assets from `frontend-build` [Dockerfile:50-55]().
    *   **Data Volume**: Creates `/data` as the primary persistence point [Dockerfile:60]().
    *   **Startup**: Executes `app.selfhost_db_bootstrap` before starting the `uvicorn` server [Dockerfile:67]().

**Sources:** [Dockerfile:1-68](), [tests/test_release_pipeline_contract.py:104-121]()

---

## Database Bootstrapping & Migration Logic

The `app/selfhost_db_bootstrap.py` script is responsible for ensuring the database schema is ready before the FastAPI application starts. This is critical for self-hosted environments where users might skip manual migration steps.

### Schema Initialization Flow
The function `ensure_selfhost_database_ready` performs the following checks:

1.  **Fresh Install**: If core tables like `novels` or `chapters` are missing, it calls `metadata.create_all()` and stamps the Alembic revision to `head` [app/selfhost_db_bootstrap.py:202-209]().
2.  **Unversioned Upgrade**: If tables exist but the `alembic_version` table is missing, it attempts to match the existing schema against known "baselines" (e.g., `022`, `029`, `030`) [app/selfhost_db_bootstrap.py:211-222](). This allows legacy self-hosted installations to be brought into the Alembic versioning system automatically.
3.  **Standard Upgrade**: If a version is found, it runs `alembic upgrade head` to apply any pending migrations [app/selfhost_db_bootstrap.py:193-197]().

### Entity Association Diagram: Bootstrap to Models

This diagram maps the bootstrap logic to the core SQLAlchemy models defined in `app/models.py`.

```mermaid
graph TD
    subgraph "Bootstrap Logic (selfhost_db_bootstrap.py)"
        B["ensure_selfhost_database_ready"]
        R["_reset_incomplete_bootstrap"]
        M["_missing_required_columns"]
    end

    subgraph "SQLAlchemy Models (app/models.py)"
        Novel["class Novel"]
        Chapter["class Chapter"]
        User["class User"]
        DAJ["class DerivedAssetJob"]
        WE["class WorldEntity"]
    end

    B -->|Checks| Novel
    B -->|Checks| Chapter
    B -->|Initializes| User
    M -->|Validates| DAJ
    M -->|Validates| WE
    R -->|Drops Partial| Novel
```
**Sources:** [app/selfhost_db_bootstrap.py:13-32](), [app/selfhost_db_bootstrap.py:183-222](), [app/models.py:24-171]()

---

## Docker Compose & Data Persistence

The standard self-host deployment uses `deploy/selfhost/docker-compose.yml`.

### Configuration Contract
*   **Volume Mount**: The host directory (default `./data`) is mounted to `/data` in the container [deploy/selfhost/docker-compose.yml](). This maps to the `SCNGS_DATA_DIR` environment variable [Dockerfile:63]().
*   **Database**: Defaults to `sqlite:////data/scngs.db` [scripts/selfhost_smoke.sh:136]().
*   **Network**: Binds to `127.0.0.1:8000` by default, configurable via `NOVWR_PORT` and `NOVWR_BIND_HOST` [deploy/selfhost/docker-compose.yml]().

### The `install.sh` Script
The `install.sh` script provides a "one-click" bootstrap experience. It:
1.  Detects or installs the `uv` version specified in `.uv-version`.
2.  Downloads the `docker-compose.yml` template.
3.  Generates a `.env` file with a secure `JWT_SECRET_KEY`.
4.  Optionally pulls the official image from `ghcr.io/hurricane0698/novelwriter:latest`.

**Sources:** [deploy/selfhost/docker-compose.yml](), [scripts/selfhost_smoke.sh:120-146](), [tests/test_release_pipeline_contract.py:137-143]()

---

## Health Checks & Diagnostics

NovelWriter implements a multi-layered health monitoring system to ensure the self-hosted instance is functional.

### 1. Health Endpoint (`/api/health`)
The backend provides a standard health check used by both Docker and the deployment scripts.
*   **Usage**: Deployment scripts wait for this endpoint to return a `"healthy"` status before concluding a successful start [scripts/selfhost_smoke.sh:22-36]().
*   **Hosted Context**: Used by `scripts/deploy_hosted.sh` to verify zero-downtime restarts [tests/test_release_pipeline_contract.py:59-60]().

### 2. `novwr doctor`
The CLI tool provides a diagnostic suite for self-hosters.
*   **Functionality**: It checks directory permissions for `SCNGS_DATA_DIR`, validates the SQLite database connection, and ensures that the `uv` environment is consistent with the expected lockfile.
*   **Integration**: The `selfhost_smoke.sh` CI script runs `novwr doctor --dir "$INSTALL_DIR"` to validate every release candidate [scripts/selfhost_smoke.sh:115]().

### System Data Flow: Deployment to Runtime

```mermaid
sequenceDiagram
    participant User
    participant Script as install.sh / novwr CLI
    participant Docker as Docker Engine
    participant Boot as selfhost_db_bootstrap.py
    participant App as FastAPI (app.main)

    User->>Script: Run install/start
    Script->>Docker: docker compose up -d
    Docker->>Boot: Entrypoint: run bootstrap
    Boot->>Boot: _missing_required_columns()
    alt Schema Missing
        Boot->>Boot: metadata.create_all()
    else Schema Stale
        Boot->>Boot: alembic upgrade head
    end
    Boot-->>App: Start Uvicorn
    App->>App: GET /api/health
    App-->>User: "healthy"
```
**Sources:** [scripts/selfhost_smoke.sh:104-115](), [Dockerfile:67](), [app/selfhost_db_bootstrap.py:141-153](), [tests/test_release_pipeline_contract.py:59-63]()

---

## Seed Assets & Demo Data

NovelWriter includes a pre-packaged demo novel (Journey to the West / 西游记) to provide immediate value upon first run.

*   **Assets**: Located in `data/demo/` and `data/worldpacks/` [Dockerfile:42-44]().
*   **Logic**: `app/core/seed_demo.py` handles the idempotent creation of the demo novel for new users.
*   **Window Index**: To avoid heavy LLM processing on first run, a pre-computed `window_index.v1.msgpack` is provided [app/core/seed_demo.py:49-51](). The `DemoWindowIndexArtifact` class materializes this into the database [app/core/seed_demo.py:175-199]().

**Sources:** [app/core/seed_demo.py:47-56](), [app/core/seed_demo.py:175-199](), [Dockerfile:43-44]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/workflows/ci-selfhost-smoke.yml
- .github/workflows/ci.yml
- Dockerfile
- scripts/selfhost_smoke.sh
- scripts/sync_uv_version.py
- tests/test_release_pipeline_contract.py

</details>



The NovelWriter CI/CD infrastructure provides automated validation for backend logic, frontend integrity, and deployment readiness. It ensures that the "World Model" consistency and "Bootstrap" extraction invariants are maintained across all changes. The pipeline is built primarily on GitHub Actions and leverages `uv` for high-performance Python environment management.

## Pipeline Architecture Overview

The CI/CD system is divided into three functional layers:
1.  **Validation Layer (`ci.yml`)**: Executes on every PR and push to `master`. It runs the full suite of unit, integration, and E2E tests.
2.  **Deployment Smoke Layer (`ci-selfhost-smoke.yml`)**: Validates the end-to-end installation flow for self-hosted users, including Docker Compose and the `install.sh` script.
3.  **Release & Mirroring Layer (`release-tag.yml`, `mirror-public.yml`)**: Handles version tagging, Docker image publishing, and syncing the internal repository to the public mirror while excluding sensitive internal deployment configurations.

### CI Workflow Data Flow

The following diagram illustrates how a code change moves through the primary `ci.yml` workflow.

**Primary CI Pipeline Flow**
```mermaid
graph TD
    subgraph "Triggers"
        "push:master"["push: master"]
        "pull_request"["pull_request"]
    end

    subgraph "ci.yml"
        "backend-tests"["backend-tests (pytest)"]
        "frontend-checks"["frontend-checks (Vitest/Lint)"]
        "frontend-e2e-mock"["frontend-e2e-mock (Playwright)"]
        "e2e-integration-smoke"["e2e-integration-smoke (Real Backend)"]
        "docker-build"["docker-build (Dockerfile)"]
    end

    "push:master" --> "backend-tests"
    "pull_request" --> "backend-tests"
    
    "backend-tests" --> "Bootstrap_Invariant_Gate"["Bootstrap Invariant Gate (tests/bootstrap/test_invariants.py)"]
    "frontend-checks" --> "Frontend_Invariant_Gate"["Frontend Invariant Gate (BootstrapPanel.invariants.test.tsx)"]
    
    "backend-tests" & "frontend-checks" --> "e2e-integration-smoke"
    "e2e-integration-smoke" --> "selfhost-install-smoke"["selfhost-install-smoke (Reusable Workflow)"]
```
**Sources:** [.github/workflows/ci.yml:1-179](), [tests/test_release_pipeline_contract.py:145-155]()

---

## Core Workflows

### 1. CI Validation (`ci.yml`)
This is the primary gatekeeper for the codebase.
*   **Backend (pytest)**: Uses `astral-sh/setup-uv@v7` to sync the environment via `scripts/setup_python_env.sh` [.github/workflows/ci.yml:19-27](). It executes `ruff` for linting and `pytest` for the full test suite [.github/workflows/ci.yml:29-37]().
*   **Bootstrap Invariant Gate**: A specific subset of tests (`tests/bootstrap/test_invariants.py`) is executed to ensure that entity extraction logic hasn't regressed [.github/workflows/ci.yml:32-34]().
*   **Frontend (Vitest/Lint)**: Runs in the `web/` directory using Node 20. It performs linting, Vitest unit tests, and a production build [.github/workflows/ci.yml:38-68]().
*   **E2E Integration**: Runs Playwright against a live backend. It uses `E2E_SKIP_LLM=1` to avoid costly AI calls while still verifying the API-to-UI contract [.github/workflows/ci.yml:107-150]().

### 2. Selfhost Smoke Test (`ci-selfhost-smoke.yml`)
This workflow ensures that the "one-click" installation experience for self-hosted users remains functional. It calls `scripts/selfhost_smoke.sh` which performs the following:
*   **Wheel Validation**: Builds a Python wheel and verifies the `novwr` CLI can run in an isolated environment [.scripts/selfhost_smoke.sh:81-94]().
*   **Installer Flow**: Simulates the `curl | bash` installation method using a temporary directory and verifies the resulting service passes a health check at `/api/health` [.scripts/selfhost_smoke.sh:96-114]().
*   **Compose Flow**: Deploys the application using `deploy/selfhost/docker-compose.yml` and validates the containerized environment [.scripts/selfhost_smoke.sh:120-145]().

**Sources:** [.github/workflows/ci-selfhost-smoke.yml:1-23](), [.scripts/selfhost_smoke.sh:1-151](), [tests/test_release_pipeline_contract.py:157-176]()

---

## Versioning & Environment Contracts

### The `uv` Version Contract
The project enforces a strict versioning contract for the `uv` package manager to ensure reproducible builds across CI, Docker, and local development.
*   **Source of Truth**: The `.uv-version` file [.scripts/sync_uv_version.py:11]().
*   **Sync Mechanism**: `scripts/sync_uv_version.py` propagates this version to `pyproject.toml` (under `tool.uv.required-version`) and `install.sh` [.scripts/sync_uv_version.py:12-15]().
*   **CI Enforcement**: The `test_uv_version_generated_targets_are_in_sync` test fails if these files diverge [.tests/test_release_pipeline_contract.py:92-102]().

### Docker Multi-Stage Build
The `Dockerfile` is optimized for speed and security:
*   **Stage 0 (uv-installer)**: Downloads the specific `uv` version defined in `.uv-version` [.Dockerfile:3-12]().
*   **Stage 1 (frontend-build)**: Builds the React SPA with `VITE_DEPLOY_MODE=selfhost` by default [.Dockerfile:14-23]().
*   **Stage 2 (backend-build)**: Uses `uv sync --no-dev` to create a production virtual environment [.Dockerfile:25-44]().
*   **Stage 3 (runtime)**: A `python:3.13-slim` image containing only the necessary `.venv`, `app/` code, and `static/` assets. It runs as root to handle host-mounted volume permissions for `/data` [.Dockerfile:47-67]().

**Sources:** [Dockerfile:1-68](), [tests/test_release_pipeline_contract.py:104-120](), [scripts/sync_uv_version.py:1-110]()

---

## Release & Public Mirroring

NovelWriter maintains a private-to-public release flow. The `release-tag.yml` workflow triggers when a new version tag is pushed.

### Mirroring Logic (`mirror-public.yml`)
This workflow synchronizes the codebase to a public repository while stripping internal infrastructure details.
*   **Exclude List**: The file `.github/public-mirror-exclude.txt` defines files that must never enter the public domain, such as `deploy-hosted.yml` and internal deployment scripts [.tests/test_release_pipeline_contract.py:45-53]().
*   **Automated Release Notes**: The mirror process automatically generates public GitHub Release notes and handles the `gh release create` logic [.tests/test_release_pipeline_contract.py:27-43]().

### Release Pipeline Contract
The `tests/test_release_pipeline_contract.py` file acts as a meta-test suite to ensure the CI/CD configuration itself doesn't break. It verifies:
*   The `release-tag` workflow correctly calls the public mirror [.tests/test_release_pipeline_contract.py:15-25]().
*   The Docker build context includes necessary seed assets like `data/worldpacks/` [.tests/test_release_pipeline_contract.py:122-129]().
*   The `install.sh` script correctly resolves the `uv` version [.tests/test_release_pipeline_contract.py:55-72]().

**Sources:** [tests/test_release_pipeline_contract.py:1-176](), [.github/workflows/mirror-public.yml:1-43]() (referenced via tests)

---

## Code Entity to Pipeline Mapping

The following table maps critical codebase scripts and files to their roles within the CI/CD pipeline.

| Entity | Path | Role in CI/CD |
| :--- | :--- | :--- |
| **UV Sync Script** | `scripts/setup_python_env.sh` | Standardizes environment creation across CI and Docker. |
| **Smoke Runner** | `scripts/selfhost_smoke.sh` | Executes the installation and Docker Compose validation. |
| **Version Syncer** | `scripts/sync_uv_version.py` | Ensures `.uv-version` is consistent across the repo. |
| **CLI Entry** | `app/cli.py` | Validated during smoke tests via `novwr doctor`. |
| **Bootstrap Invariants** | `tests/bootstrap/test_invariants.py` | Gated in CI to prevent regression in AI extraction logic. |
| **Health Endpoint** | `/api/health` | Used by `wait_for_health` in smoke scripts to signal readiness. |

**Sources:** [.scripts/selfhost_smoke.sh:22-36](), [.scripts/setup_python_env.sh:1-83](), [.tests/test_release_pipeline_contract.py:87-90]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/030_add_derived_asset_jobs.py
- tests/bootstrap/test_safety_fuses.py
- tests/conftest.py
- tests/copilot/test_api_responses.py
- tests/test_auth_default_user.py
- tests/test_novwr_cli.py
- web/e2e/integration/upload-workflow.spec.ts
- web/e2e/integration/world-model.spec.ts
- web/playwright.config.ts
- web/src/__tests__/GenerationResults.test.tsx
- web/src/__tests__/ProseWarningsPanel.test.tsx
- web/src/__tests__/WorldGenerationDialog.test.tsx
- web/src/components/legal/LegalPageFrame.tsx

</details>



NovelWriter employs a multi-layered testing architecture designed to ensure consistency across its complex World Model, maintain prose quality, and validate the safety fuses required for both self-hosted and managed deployments. The suite spans from low-level unit tests to full-system E2E integration tests.

## Backend Testing (Pytest)

The backend test suite is built on `pytest` and organized to validate core logic, database migrations, and the AI safety infrastructure.

### Global Configuration and Fixtures
The `tests/conftest.py` file provides the foundational environment for backend tests:
*   **Deterministic Settings**: The `_force_selfhost_settings` fixture ensures tests run in `selfhost` mode by default, ignoring local `.env` files that might set `DEPLOY_MODE=hosted` [tests/conftest.py:17-39]().
*   **Auth Bypass**: The `_bypass_auth` fixture globally overrides FastAPI dependencies like `get_current_user` and `check_generation_quota` with a `fake_user` (role: admin, quota: 999) to allow logic testing without JWT overhead [tests/conftest.py:42-67]().
*   **BYOK Resolution**: `allow_public_llm_url_resolution` mocks `socket.getaddrinfo` to allow testing of "Bring Your Own Key" (BYOK) endpoints that require external URL validation [tests/conftest.py:70-84]().

### Subdirectory Organization
*   `tests/bootstrap/`: Validates the entity extraction pipeline, including `run_bootstrap_job` invariants and AI safety fuses [tests/bootstrap/test_safety_fuses.py:1-77]().
*   `tests/copilot/`: Focuses on the Novel Copilot research loop, tool execution, and suggestion synthesis [tests/copilot/test_api_responses.py:1-123]().
*   `tests/indexing/`: Tests the Window Index lifecycle and `DerivedAssetJob` state machine.
*   `tests/world/`: Covers World Model CRUD operations and relationship canonicalization.

### Safety Fuses and Invariants
Safety fuses are tested to ensure that hosted deployments cannot exceed spend limits. For example, `test_bootstrap_rejects_when_ai_budget_hard_stop_is_reached` verifies that the system returns a `503 Service Unavailable` with code `ai_budget_hard_stop` when the global USD limit is hit [tests/bootstrap/test_safety_fuses.py:79-110]().

### Migration Testing
Database schema changes are validated through Alembic version scripts. Migration `030_add_derived_asset_jobs.py` demonstrates the transition from local locks to a durable `derived_asset_jobs` table for managing background tasks like window indexing [alembic/versions/030_add_derived_asset_jobs.py:1-51]().

## Frontend Testing (Vitest)

Frontend unit and component tests use `Vitest` and `@testing-library/react`. These tests focus on UI logic, state management, and internationalization (i18n).

*   **Component Logic**: `ProseWarningsPanel.test.tsx` validates that prose quality warnings (e.g., `repeated_ngram`) are correctly grouped, translated based on the `UiLocaleContext`, and displayed with the correct version badges [web/src/__tests__/ProseWarningsPanel.test.tsx:28-71]().
*   **Navigation & Compatibility**: `GenerationResults.test.tsx` ensures that legacy URL patterns (e.g., `/novel/:id/chapter/:num/results`) are correctly redirected to the modern Studio-hosted results stage without causing React hook-order crashes [web/src/__tests__/GenerationResults.test.tsx:81-100]().

## End-to-End (E2E) Testing (Playwright)

The E2E suite is split into two distinct modes defined in `web/playwright.config.ts` [web/playwright.config.ts:16-46]().

### 1. Mock Mode
Runs against the frontend dev server only. All API calls are intercepted and mocked. This is used for rapid UI iteration and testing complex edge cases in the Studio or Atlas interfaces.

### 2. Integration Mode
Runs a real FastAPI backend instance (typically on port 8000) and a frontend instance.
*   **World Model CRUD**: `world-model.spec.ts` performs full-cycle testing of entities and attributes, including creation, inline editing, visibility toggling, and deletion [web/e2e/integration/world-model.spec.ts:92-166]().
*   **Upload & Generation Workflow**: `upload-workflow.spec.ts` validates the critical path: uploading a `.txt` file (up to 30MB boundary), dismissing onboarding, triggering an LLM continuation (mocked via NDJSON streaming), and adopting the result [web/e2e/integration/upload-workflow.spec.ts:52-179]().

### E2E Data Flow and Entity Mapping

The following diagram illustrates how E2E tests interact with the system components during an integration run.

**E2E Integration Flow**
```mermaid
graph TD
    subgraph "Test Space"
        "playwright_runner"["Playwright Runner"]
        "api_helpers"["api-helpers.ts"]
    end

    subgraph "Frontend Space (Port 5173)"
        "vite_dev_server"["Vite Dev Server"]
        "api_service"["api.ts (authFetch)"]
    end

    subgraph "Backend Space (Port 8000)"
        "fastapi_app"["app/main.py"]
        "db_sqlite"["SQLite (SCNGS_DATA_DIR)"]
    end

    "playwright_runner" -- "page.goto()" --> "vite_dev_server"
    "playwright_runner" -- "apiPost/apiGet" --> "api_helpers"
    "api_helpers" -- "HTTP Request" --> "fastapi_app"
    "api_service" -- "Proxy Request" --> "fastapi_app"
    "fastapi_app" -- "SQLAlchemy" --> "db_sqlite"
```
Sources: [web/playwright.config.ts:29-46](), [web/e2e/integration/world-model.spec.ts:14-27](), [web/src/services/api.ts:1-50]() (referenced).

## Key Environment Variables

| Variable | Role in Testing |
| :--- | :--- |
| `DEPLOY_MODE` | Determines if auth is bypassed (`selfhost`) or strictly enforced (`hosted`). |
| `SCNGS_DATA_DIR` | Location where test databases and uploaded novel files are stored. |
| `E2E_SKIP_LLM` | (Implicit) Integration tests often mock the `continue/stream` endpoint to avoid cost [web/e2e/integration/upload-workflow.spec.ts:91-117](). |

## Infrastructure & CLI Testing

The `novwr` CLI is tested to ensure the self-hosting installation scaffold is robust.
*   **Install Scaffolding**: `test_novwr_cli.py` verifies that `ensure_install_scaffold` correctly generates `.env` files and `docker-compose.yml` templates while preserving existing user configurations [tests/test_novwr_cli.py:31-50]().
*   **Health Checks**: Validates that the CLI's `doctor` command can correctly resolve loopback addresses for wildcard binds [tests/test_novwr_cli.py:52-55]().

### Backend Logic to Code Entity Mapping

This diagram maps the high-level testing concepts to specific implementation files and classes.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Pytest (Backend)"
        "safety_fuses"["test_safety_fuses.py"] --> "settings_class"["app.config.Settings"]
        "auth_race"["test_auth_default_user.py"] --> "auth_logic"["app.core.auth._get_or_create_default_user"]
        "copilot_api"["test_api_responses.py"] --> "copilot_models"["app.models.CopilotRun"]
    end

    subgraph "Vitest (Frontend)"
        "prose_test"["ProseWarningsPanel.test.tsx"] --> "prose_comp"["ProseWarningsPanel.tsx"]
        "gen_results_test"["GenerationResults.test.tsx"] --> "gen_results_page"["pages/GenerationResults.tsx"]
    end
```
Sources: [tests/bootstrap/test_safety_fuses.py:79-86](), [tests/test_auth_default_user.py:8-21](), [tests/copilot/test_api_responses.py:4-23](), [web/src/__tests__/ProseWarningsPanel.test.tsx:5-11](), [web/src/__tests__/GenerationResults.test.tsx:6-7]().

---

# Page: Data Assets & Worldpacks

# Data Assets & Worldpacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- app/core/seed_demo.py
- data/worldpacks/journey-to-the-west.json
- scripts/generate_demo_window_index_artifact.py
- tests/test_seed_demo.py

</details>



This page documents the bundled data assets and the standardized formats used for initializing novel environments, tokenization, and demo experiences. These assets are critical for the "out-of-the-box" experience and provide the ground truth for the system's world-building capabilities.

## Worldpack v1 Schema

Worldpacks are JSON-based interchange formats used to define pre-constructed world models. They allow for the bulk import of entities, relationships, and systems into a novel's world model.

### Schema Structure
The `worldpack.v1` schema is designed to support both "surface" information (what is known by characters) and "truth" information (the actual underlying facts), which the AI uses to manage dramatic irony and plot consistency.

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema_version` | String | Must be `worldpack.v1`. |
| `pack_id` | String | Unique identifier for the pack. |
| `entities` | Array | List of entity objects containing `key`, `name`, `entity_type`, `aliases`, and `attributes`. |
| `attributes` | Array | Nested in entities. Includes `surface`, `truth`, and `visibility`. |

### Attribute Visibility Levels
Attributes within a Worldpack use a visibility system to control how they are injected into the LLM context:
*   **active**: The attribute is currently relevant and should be prioritized in context.
*   **reference**: The attribute is for background reference only.
*   **hidden**: The attribute is "secret" (e.g., a character's true identity) and is handled specifically by the backend logic.

**Sources:**
*   [data/worldpacks/journey-to-the-west.json:1-10]() (Schema metadata)
*   [data/worldpacks/journey-to-the-west.json:12-45]() (Entity and attribute structure)
*   [app/core/world/worldpack_import.py:37-37]() (Import logic reference)

---

## Bundled Assets & Data Flow

The codebase includes several static assets used for bootstrapping and demoing. These are explicitly preserved during Docker builds and deployment.

### 1. Tokenization Stop-words
Located in `data/common_words/`, these files (`en.txt`, `zh.txt`) contain newline-separated lists of common words (stop-words). The bootstrap pipeline uses these to filter out non-informative tokens during entity extraction and co-occurrence analysis.

### 2. Journey to the West Demo
The primary demo asset is a 27-chapter excerpt of *Journey to the West* (`西游记`).
*   **Text Source**: `data/demo/西游记_前27回.txt`
*   **Worldpack**: `data/worldpacks/journey-to-the-west.json`
*   **Window Index**: `data/demo/西游记_前27回.window_index.v1.msgpack`

### Data Flow: Seeding the Demo Novel
When a new user is registered or invited, the system executes `seed_demo_novel` to create a functional environment without requiring an immediate LLM-intensive bootstrap run.

**Seeding Process Diagram**
```mermaid
graph TD
    subgraph "Storage Space"
        TXT["西游记_前27回.txt"]
        WP["journey-to-the-west.json"]
        IDX["window_index.v1.msgpack"]
    end

    subgraph "Logic: app/core/seed_demo.py"
        SDN["seed_demo_novel()"]
        IWP["import_worldpack_payload()"]
        MAT["materialize()"]
    end

    subgraph "Database Entities (SQLAlchemy)"
        N["Novel Model"]
        C["Chapter Model"]
        WE["WorldEntity Model"]
        WR["WorldRelationship Model"]
    end

    TXT --> SDN
    SDN --> N
    SDN --> C
    
    WP --> IWP
    IWP --> WE
    IWP --> WR
    
    IDX --> MAT
    MAT --> N
    
    style N stroke-width:2px
    style SDN stroke-dasharray: 5 5
```

**Sources:**
*   [app/core/seed_demo.py:10-14]() (Asset requirements)
*   [app/core/seed_demo.py:47-52]() (File path definitions)
*   [.dockerignore:7-14]() (Persistence rules for data assets)

---

## Demo Window Index Artifact

The Window Index Artifact is a pre-computed search index. It allows the demo novel to support context-aware AI features (like the Copilot) immediately upon creation, bypassing the need for a background `DerivedAssetJob`.

### Implementation: `DemoWindowIndexArtifact`
The class `DemoWindowIndexArtifact` in `app/core/seed_demo.py` handles the serialization and materialization of this index.

*   **Format**: Msgpack (preferred) or JSON.
*   **Validation**: The artifact includes a `source_txt_sha256` and `settings_signature`. If the source text or the system's windowing settings change, the artifact is considered invalid and must be rebuilt using `scripts/generate_demo_window_index_artifact.py`.

### Artifact Mapping to Code Entities
This diagram illustrates how the static artifact is transformed into live database-linked objects.

```mermaid
graph LR
    subgraph "Static Artifact (PackagedWindowRef)"
        PWR["chapter_number: 5<br/>start_pos: 100<br/>end_pos: 500"]
    end

    subgraph "Materialization Logic"
        MAP["chapter_id_by_number Map"]
        MAT_FUNC["PackagedWindowRef.materialize()"]
    end

    subgraph "Runtime Entity (NovelIndex)"
        WREF["window_id: 1<br/>chapter_id: 882 (DB ID)<br/>entity_count: 3"]
    end

    PWR --> MAT_FUNC
    MAP --> MAT_FUNC
    MAT_FUNC --> WREF
```

**Sources:**
*   [app/core/seed_demo.py:60-93]() (`PackagedWindowRef` definition and materialization)
*   [app/core/seed_demo.py:97-155]() (`DemoWindowIndexArtifact` schema and loading)
*   [app/core/seed_demo.py:175-199]() (`materialize` method for `NovelIndex`)
*   [scripts/generate_demo_window_index_artifact.py:14-26]() (Generation script)

---

## Technical Maintenance

### Updating the Demo
If the text in `data/demo/` is modified, or if the logic in `app/core/indexing.py` changes, the window index must be refreshed:
1.  Run `python scripts/generate_demo_window_index_artifact.py`.
2.  The script calls `write_demo_window_index_artifact()` which performs a fresh bootstrap on the demo text.
3.  The resulting `.msgpack` file is committed to the repository.

### Idempotency
The seeding logic is idempotent per user. It checks if a novel with the title "西游记" already exists for the `owner_id` before attempting to create chapters or import the Worldpack.

**Sources:**
*   [app/core/seed_demo.py:4-8]() (Idempotency documentation)
*   [tests/test_seed_demo.py:129-144]() (Idempotency test case)
*   [tests/test_seed_demo.py:64-70]() (Validation test case)

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/ISSUE_TEMPLATE/bug_report.yml
- .gitignore
- Dockerfile
- README.md
- alembic/versions/029_add_window_index_freshness_contract.py
- alembic/versions/032_add_auth_identities.py
- app/api/auth.py
- app/core/auth.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/context_assembly.py
- app/core/continuation_postcheck.py
- app/core/copilot/research_tools.py
- app/core/copilot/scope.py
- app/core/derived_assets/__init__.py
- app/core/derived_assets/jobs.py
- app/core/generator.py
- app/core/indexing/__init__.py
- app/core/indexing/builder.py
- app/core/indexing/lifecycle.py
- app/core/indexing/rebuild.py
- app/core/text/__init__.py
- app/core/text/catalog.py
- app/core/text/zh.py
- app/schemas.py
- app/utils/prompts.py
- docs/screenshot.png
- scripts/selfhost_smoke.sh
- tests/bootstrap/test_runtime.py
- tests/copilot/test_runtime.py
- tests/indexing/test_freshness_contract.py
- tests/test_continuation_postcheck.py
- tests/test_github_oauth_login.py
- tests/test_invite_quota.py
- tests/test_prompt_catalog.py
- tests/test_release_pipeline_contract.py
- tests/test_upload_novel.py
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/components/generation/ProseWarningsPanel.tsx
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/components/studio/stages/ContinuationResultsStage.tsx
- web/src/constants/labels.ts
- web/src/lib/postcheckWarnings.ts
- web/src/lib/uiMessages.ts
- web/src/lib/warningMessages.ts
- web/src/pages/NovelStudioPage.tsx
- web/src/types/api.ts

</details>



This page provides technical definitions and code pointers for domain-specific terms, abbreviations, and architectural concepts used within the NovelWriter (NovWr) codebase.

## Core System Modes

### Studio (NovWr Studio)
The primary writing workspace designed for immersive drafting. It manages the lifecycle of a chapter from initial prompt to multi-variant generation and final adoption.
*   **Implementation**: `web/src/pages/NovelStudioPage.tsx` [web/src/pages/NovelStudioPage.tsx:1-50]()
*   **Key Logic**: Manages stage-based navigation (Chapter, Write, Results) and coordinates with the backend generation engine.

### Atlas (NovWr Atlas)
The world-building and governance workspace. It provides a structural view of the "World Model," allowing authors to manage entities, relationships, and systems.
*   **Implementation**: `web/src/src/pages/NovelAtlasPage.tsx` (referenced in [README.md:75-79]())
*   **Purpose**: Ensures "World Model consistency" by providing tools for manual entry and AI-assisted extraction.

### Selfhost vs. Hosted
*   **Selfhost**: A deployment mode intended for private use. It defaults to a single administrative user, local SQLite storage, and "Bring Your Own Key" (BYOK) for LLM access. [Dockerfile:62-67](), [app/config.py]()
*   **Hosted**: A multi-tenant environment supporting GitHub OAuth, invite codes, and centralized quota management. [deploy/hosted/docker-compose.yml:132-135]()

---

## World Model Concepts

### World Model
The underlying graph of structured knowledge that represents the novel's setting. It consists of three primary primitives: Entities, Relationships, and Systems.
*   **Source**: [app/models.py](), [app/core/world/]()
*   **Data Flow**: Extracted during **Bootstrap**, stored in the DB, and injected into the LLM context during **Continuation**.

### Entity (`WorldEntity`)
A discrete person, place, item, or faction within the story.
*   **Code**: `WorldEntity` class in `app/models.py`. [app/core/bootstrap.py:33]()
*   **Attributes**: Includes `name`, `entity_type`, `aliases`, and `visibility`.

### Relationship (`WorldRelationship`)
A typed link between two entities (e.g., "A is the father of B").
*   **Code**: `WorldRelationship` class in `app/models.py`. [app/core/bootstrap.py:33]()
*   **Signature**: A unique hash (`relationship_signature`) used to prevent duplicate extraction. [app/core/bootstrap.py:26-28]()

### System (`WorldSystem`)
High-level rules or frameworks governing the world, such as magic systems, power levels, or historical timelines.
*   **Code**: `WorldSystem` class in `app/models.py`. [app/core/copilot/research_tools.py:21]()

---

## AI & Generation Pipeline

### Continuation
The process of generating the next segment of prose based on the current chapter and user instructions.
*   **Entry Point**: `continue_novel` or `continue_novel_stream` in `app/core/generator.py`.
*   **Request Schema**: `ContinueRequest` defines `num_versions`, `prompt`, and `target_chars`. [app/schemas.py:130-155]()

### Context Assembly
The subsystem responsible for selecting which parts of the World Model and Lorebook to inject into the LLM prompt based on the current chapter's content.
*   **Logic**: `app/core/context_assembly.py`.
*   **Process**: Uses Aho-Corasick matching to find entity names in the recent text and pulls relevant metadata into `<supplementary_lore>` tags. [app/schemas.py:194-204]()

### Prose Check
A deterministic post-generation validation layer that flags quality issues like repeated n-grams or abnormal sentence lengths.
*   **Code**: `app/core/prose_check.py`.
*   **UI Component**: `ProseWarningsPanel`. [web/src/components/generation/ProseWarningsPanel.tsx:12-32]()

### Lore Drift (Continuation Postcheck)
AI-driven or regex-based detection of inconsistencies between the generated text and the established World Model.
*   **Code**: `app/core/continuation_postcheck.py`.
*   **Storage**: `postcheckActiveWarningsStorage` tracks these in the frontend. [web/src/components/studio/stages/ContinuationResultsStage.tsx:13-16]()

---

## Background Processing & Jobs

### Bootstrap
An automated pipeline that scans existing chapters to "seed" the World Model by extracting entities and relationships.
*   **States**: `pending` → `tokenizing` → `extracting` → `windowing` → `refining` → `completed`. [app/core/bootstrap.py:51-58]()
*   **Refinement**: Uses LLM to deduplicate and categorize candidates found during tokenization. [app/core/bootstrap.py:228-230]()

### Window Index
A derived search artifact (usually a serialized index) used for high-speed context retrieval.
*   **Status Contract**: `missing`, `stale`, `fresh`, or `failed`. [app/core/indexing/lifecycle.py:25-36]()
*   **Rebuild**: Triggered when chapter text changes, incrementing the `window_index_revision`. [app/core/indexing/lifecycle.py:64-77]()

### Derived Asset Job
A generic framework for managing long-running background tasks that produce data artifacts (like the Window Index).
*   **Code**: `app/core/derived_assets/`. [app/core/indexing/lifecycle.py:11-19]()

---

## Novel Copilot

### Tool Loop
The iterative process where the Copilot agent calls internal "tools" (find, open, read) to gather evidence before presenting a suggestion.
*   **Tools**: `load_scope_snapshot`, `find`, `open`, `read`. [app/core/copilot/research_tools.py:47-115]()
*   **Cognitive Flow**: Follows a strict "Find -> Open -> Read" flow to minimize hallucination. [README.md:81-82]()

### Evidence Pack
A discrete unit of information (e.g., a chapter snippet or an entity's history) retrieved by the Copilot during research.
*   **Implementation**: `EvidencePack` in `app/core/copilot/workspace.py`. [app/core/copilot/research_tools.py:19]()

---

## Technical Mapping Diagrams

### From Natural Language to Code Entities (Generation)
This diagram shows how a user's intent in the "Natural Language Space" is transformed into structured code objects during the generation process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'Write a fight scene'"]
        B["Chapter Content: 'Monkey King enters...'"]
    end

    subgraph "Code Entity Space (app/core/)"
        C["ContinueRequest (app/schemas.py)"]
        D["ContextAssembler (app/core/context_assembly.py)"]
        E["AhoCorasick (app/core/lorebook/)"]
        F["WorldEntity (app/models.py)"]
        G["AIClient (app/core/ai_client.py)"]
    end

    A --> C
    B --> E
    E --> F
    F --> D
    C --> D
    D --> G
    G --> H["ContinuationResponse (app/schemas.py)"]
```
**Sources**: [app/schemas.py:130-155](), [app/core/context_assembly.py](), [app/core/copilot/research_tools.py:205-212]()

### Bootstrap Pipeline Data Flow
This diagram maps the logical steps of world extraction to the specific functions and statuses in the codebase.

```mermaid
graph LR
    subgraph "Input"
        CH["Chapter Text"]
    end

    subgraph "Pipeline (app/core/bootstrap.py)"
        T["tokenize_text"]
        EX["extract_candidates"]
        REF["refine_candidates_with_llm"]
    end

    subgraph "Database (app/models.py)"
        JOB["BootstrapJob (Status: refining)"]
        ENT["WorldEntity (Origin: bootstrap)"]
    end

    CH --> T
    T --> EX
    EX --> JOB
    JOB --> REF
    REF --> ENT
```
**Sources**: [app/core/bootstrap.py:51-69](), [app/core/bootstrap.py:228-230](), [app/models.py]()

---

## Common Abbreviations
| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BYOK** | Bring Your Own Key | Users provide their own `OPENAI_API_KEY` in the UI. [README.md:87]() |
| **SSE** | Server-Sent Events | Used for streaming AI responses to the frontend. [web/src/services/api.ts]() |
| **SPA** | Single Page Application | The React frontend architecture. [web/src/App.tsx]() |
| **ORM** | Object-Relational Mapping | SQLAlchemy's role in mapping `app/models.py` to the DB. [app/models.py]() |
| **CJK** | Chinese, Japanese, Korean | Language-specific logic for tokenization and prose checks. [app/core/continuation_postcheck.py]() |

**Sources**: [README.md:87](), [app/schemas.py:130-155](), [app/core/bootstrap.py:51-69](), [app/core/indexing/lifecycle.py:25-36]()